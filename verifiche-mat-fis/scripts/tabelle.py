#!/usr/bin/env python3
"""Fogli di calcolo della skill: scrittura in ODS (odfpy), lettura di ODS e di XLSX storici (sola lettura, openpyxl).

Libro = elenco di Foglio. Foglio.righe è una lista di liste (None = cella vuota, indici 0-based nelle righe, 1-based in
valore()/cella). Tipi: str, int, float, bool. Le stringhe non sono mai formule (anche se iniziano per =, +, -, @).
Stile: `stile` del Foglio ("scuro" = tema #1C1C1C del registro, "intestazione" = prima riga scura, None = predefinito).
Grafici: non supportati in ODS (i dati restano nel foglio).
"""
import re
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from odf import teletype
from odf.config import ConfigItem, ConfigItemMapEntry, ConfigItemMapIndexed, ConfigItemMapNamed, ConfigItemSet
from odf.opendocument import OpenDocumentSpreadsheet, load
from odf.style import (FontFace, ParagraphProperties, Style, TableCellProperties, TableColumnProperties,
                       TableRowProperties, TextProperties)
from odf.table import CoveredTableCell, Table, TableCell, TableColumn, TableRow
from odf.text import P
from odf.number import Number, NumberStyle, Text as NText

ILLEGALI = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")  # caratteri non rappresentabili in XML
MIME_ODS = "application/vnd.oasis.opendocument.spreadsheet"


class Foglio:
    def __init__(self, titolo, righe=None, *, larghezze=None, altezze=None, unite=None, blocca=None,
                 stile=None, centrate=(), mono=(), percentuali=(), formule=(), separatori=()):
        self.titolo = titolo
        self.righe = [list(r) for r in (righe or [])]
        self.larghezze = larghezze or {}  # colonna 1-based -> larghezza in caratteri
        self.altezze = altezze or {}  # riga 1-based -> altezza in punti
        self.unite = set(unite or ())  # intervalli "D1:G1"
        self.blocca = blocca  # (righe, colonne) bloccate
        self.stile = stile
        self.separatori = set(separatori)  # righe 1-based con bordo inferiore chiaro (stile scuro)
        self.centrate, self.mono, self.percentuali = set(centrate), set(mono), set(percentuali)  # colonne 1-based
        self.formule = set(formule)  # (riga, colonna) con formula: solo in lettura

    def append(self, riga):
        self.righe.append(list(riga))

    @property
    def max_row(self):
        return len(self.righe)

    @property
    def max_column(self):
        return max((len(r) for r in self.righe), default=0)

    def valore(self, riga, colonna):
        r = self.righe[riga - 1] if 1 <= riga <= len(self.righe) else []
        return r[colonna - 1] if 1 <= colonna <= len(r) else None

    def imposta(self, riga, colonna, valore):
        while len(self.righe) < riga:
            self.righe.append([])
        r = self.righe[riga - 1]
        r += [None] * (colonna - len(r))
        r[colonna - 1] = valore

    def intestazione(self):
        return list(self.righe[0]) if self.righe else []


class Libro:
    def __init__(self, fogli=None):
        self.fogli = list(fogli or [])

    def crea(self, titolo, righe=None, **kw):
        f = Foglio(titolo, righe, **kw)
        self.fogli.append(f)
        return f

    @property
    def attivo(self):
        return self.fogli[0]

    @property
    def nomi(self):
        return [f.titolo for f in self.fogli]

    def __getitem__(self, titolo):
        return next(f for f in self.fogli if f.titolo == titolo)

    def salva(self, path):
        _scrivi(self, path)


# ---------------------------------------------------------------- scrittura

def _cm(caratteri):
    return f"{caratteri * 0.19 + 0.1:.2f}cm"


def _num(v):
    return repr(float(v)) if isinstance(v, float) else str(v)


class _Stili:
    def __init__(self, doc):
        self.doc, self.cache, self.n = doc, {}, 0

    def cella(self, f, intestazione, colonna, separatore=False):
        scuro = f.stile == "scuro"
        chiave = (f.stile, intestazione and f.stile is not None, colonna in f.centrate, colonna in f.mono,
                  colonna in f.percentuali, separatore and scuro)
        if chiave in self.cache:
            return self.cache[chiave]
        _, testata, centro, mono, pct, sep = chiave
        self.n += 1
        nome = f"ce{self.n}"
        fmt = None
        if pct and not testata:  # valore già moltiplicato per 100: '"%" letterale
            fmt = f"nf{self.n}"
            ns = NumberStyle(name=fmt)
            ns.addElement(Number(minintegerdigits=1))
            ns.addElement(NText(text="%"))
            self.doc.automaticstyles.addElement(ns)
        s = Style(name=nome, family="table-cell", **({"datastylename": fmt} if fmt else {}))
        cp = {"wrapoption": "wrap", "verticalalign": "middle" if (scuro or testata) else "top"}
        if f.stile is not None and (scuro or testata):
            cp["backgroundcolor"] = "#1C1C1C"
            if scuro:
                cp["border"] = "none"
                cp["borderbottom"] = "0.75pt solid #5A5A5A" if sep else "0.2pt solid #222222"
        s.addElement(TableCellProperties(**cp))
        tp = {"fontsize": "8pt" if scuro else "10pt"}
        if scuro:
            tp.update(fontname="Inconsolata" if mono and not testata else "Open Sans", fontfamily="Open Sans")
            tp["color"] = "#FFFFFF" if (testata or mono) else "#E0E0E0"
        elif testata:
            tp["color"] = "#FFFFFF"
        if testata:
            tp["fontweight"] = "bold"
        s.addElement(TextProperties(**tp))
        if centro:
            s.addElement(ParagraphProperties(textalign="center"))
        self.doc.automaticstyles.addElement(s)
        self.cache[chiave] = nome
        return nome


def _cella(v, stile):
    if v is None or v == "":
        return TableCell(stylename=stile)
    if isinstance(v, bool):
        c = TableCell(valuetype="boolean", booleanvalue="true" if v else "false", stylename=stile)
        c.addElement(P(text="TRUE" if v else "FALSE"))
    elif isinstance(v, (int, float)):
        c = TableCell(valuetype="float", value=_num(v), stylename=stile)
        c.addElement(P(text=str(v)))
    else:
        v = str(v)
        if ILLEGALI.search(v):
            raise ValueError("testo con caratteri di controllo non rappresentabili")
        c = TableCell(valuetype="string", stylename=stile)
        p = P()
        teletype.addTextToElement(p, v)
        c.addElement(p)
    return c


def _range(spec):
    m = re.fullmatch(r"([A-Z]+)(\d+):([A-Z]+)(\d+)", spec)
    col = lambda s: sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(s)))
    return int(m[2]), col(m[1]), int(m[4]), col(m[3])


def _blocca(doc, libro):
    """Riquadri bloccati (freeze panes) nelle impostazioni di visualizzazione di LibreOffice."""
    con = [f for f in libro.fogli if f.blocca]
    if not con:
        return
    insieme = ConfigItemSet(name="ooo:view-settings")
    viste = ConfigItemMapIndexed(name="Views")
    vista = ConfigItemMapEntry()
    tabelle = ConfigItemMapNamed(name="Tables")
    for f in libro.fogli:
        e = ConfigItemMapEntry(name=f.titolo)
        r, c = f.blocca or (0, 0)
        for nome, tipo, val in (("HorizontalSplitMode", "short", "2" if c else "0"), ("VerticalSplitMode", "short", "2" if r else "0"),
                                ("HorizontalSplitPosition", "int", str(c)), ("VerticalSplitPosition", "int", str(r)),
                                ("PositionRight", "int", str(c)), ("PositionBottom", "int", str(r))):
            e.addElement(ConfigItem(name=nome, type=tipo, text=val))
        tabelle.addElement(e)
    vista.addElement(tabelle)
    viste.addElement(vista)
    insieme.addElement(viste)
    doc.settings.addElement(insieme)


def _scrivi(libro, path):
    doc = OpenDocumentSpreadsheet()
    for nome in ("Open Sans", "Inconsolata"):
        doc.fontfacedecls.addElement(FontFace(name=nome, fontfamily=nome))
    stili = _Stili(doc)
    for k, f in enumerate(libro.fogli):
        t = Table(name=f.titolo)
        for c in range(1, f.max_column + 1):
            if c in f.larghezze:
                s = Style(name=f"co{k}_{c}", family="table-column")
                s.addElement(TableColumnProperties(columnwidth=_cm(f.larghezze[c])))
                doc.automaticstyles.addElement(s)
                t.addElement(TableColumn(stylename=s))
            else:
                t.addElement(TableColumn())
        unite = [_range(u) for u in f.unite]
        for i, riga in enumerate(f.righe, 1):
            kw = {}
            if i in f.altezze:
                s = Style(name=f"ro{k}_{i}", family="table-row")
                s.addElement(TableRowProperties(rowheight=f"{f.altezze[i] / 72 * 2.54:.2f}cm"))
                doc.automaticstyles.addElement(s)
                kw["stylename"] = s
            tr = TableRow(**kw)
            j = 1
            while j <= len(riga):
                st = stili.cella(f, i == 1, j, i in f.separatori)
                u = next(((r1, c1, r2, c2) for r1, c1, r2, c2 in unite if (r1, c1) == (i, j)), None)
                if u:
                    c = _cella(riga[j - 1], st)
                    c.setAttribute("numbercolumnsspanned", str(u[3] - u[1] + 1))
                    tr.addElement(c)
                    for k_c in range(j + 1, u[3] + 1):  # stile anche sulle coperte: il bordo resta continuo
                        tr.addElement(CoveredTableCell(stylename=stili.cella(f, i == 1, k_c, i in f.separatori)))
                    j = u[3] + 1
                    continue
                tr.addElement(_cella(riga[j - 1], st))
                j += 1
            t.addElement(tr)
        doc.spreadsheet.addElement(t)
    _blocca(doc, libro)
    doc.save(str(path), False)


# ---------------------------------------------------------------- lettura

def _testo(cella):
    return "\n".join(teletype.extractText(p) for p in cella.getElementsByType(P))


def _valore(c):
    tipo = c.getAttribute("valuetype")
    if tipo in ("float", "percentage", "currency"):
        v = float(c.getAttribute("value"))
        return int(v) if v.is_integer() else v
    if tipo == "boolean":
        return c.getAttribute("booleanvalue") == "true"
    if tipo == "string":
        v = c.getAttribute("stringvalue")
        return v if v is not None else _testo(c)
    return (_testo(c) or None) if tipo is None else _testo(c)


def colonna(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _leggi_ods(sorgente):
    doc = load(sorgente)
    libro = Libro()
    for t in doc.spreadsheet.getElementsByType(Table):
        f = Foglio(t.getAttribute("name"))
        riga_n = 0
        for tr in t.childNodes:
            if tr.qname[1] != "table-row":
                continue
            rip = int(tr.getAttribute("numberrowsrepeated") or 1)
            riga = []
            for c in tr.childNodes:
                nome = c.qname[1]
                if nome not in ("table-cell", "covered-table-cell"):
                    continue
                n = int(c.getAttribute("numbercolumnsrepeated") or 1)
                v = None if nome == "covered-table-cell" else _valore(c)
                if nome == "table-cell":
                    span, righe_span = int(c.getAttribute("numbercolumnsspanned") or 1), int(c.getAttribute("numberrowsspanned") or 1)
                    if span > 1 or righe_span > 1:
                        a = riga_n + 1
                        f.unite.add(f"{colonna(len(riga) + 1)}{a}:{colonna(len(riga) + span)}{a + righe_span - 1}")
                    if c.getAttribute("formula"):
                        f.formule.add((riga_n + 1, len(riga) + 1))
                riga.extend([v] * n if v is not None else [None] * min(n, 64))
            while riga and riga[-1] is None:
                riga.pop()
            vuota = not riga
            for _ in range(rip if not vuota or rip <= 1000 else 1):
                riga_n += 1
                f.righe.append(list(riga))
        while f.righe and not f.righe[-1]:
            f.righe.pop()
        libro.fogli.append(f)
    return libro


def _leggi_xlsx(sorgente):
    from openpyxl import load_workbook
    wb = load_workbook(sorgente, data_only=False)
    libro = Libro()
    try:
        for ws in wb.worksheets:
            f = Foglio(ws.title)
            f.unite = {str(r) for r in ws.merged_cells.ranges}
            for row in ws.iter_rows():
                f.righe.append([c.value for c in row])
                f.formule |= {(c.row, c.column) for c in row if c.data_type in ("f", "e")}
            while f.righe and all(v in (None, "") for v in f.righe[-1]):
                f.righe.pop()
            libro.fogli.append(f)
    finally:
        wb.close()
    return libro


def leggibile(p):
    p = Path(p)
    if p.suffix == ".ods" and not p.exists():
        for vecchio in (p.with_suffix(".xlsx"), p.with_name(p.stem + "_DEPRECATO.xlsx")):
            if vecchio.is_file():
                return vecchio
    return p


def apri(sorgente):
    """Legge un ODS (o un XLSX storico) da percorso o BytesIO; il formato si riconosce dal contenuto, non dall'estensione."""
    if isinstance(sorgente, (str, Path)):  # vecchi XLSX accanto all'ODS atteso: sola lettura
        sorgente = leggibile(sorgente)
    try:
        with ZipFile(sorgente) as z:
            ods = "mimetype" in z.namelist() and z.read("mimetype").decode("ascii", "ignore").strip() == MIME_ODS
        if hasattr(sorgente, "seek"):
            sorgente.seek(0)
        return _leggi_ods(sorgente) if ods else _leggi_xlsx(sorgente)
    except (BadZipFile, KeyError, SyntaxError) as e:
        raise ValueError(f"foglio di calcolo non valido: {e}") from e
