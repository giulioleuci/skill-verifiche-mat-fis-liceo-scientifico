#!/usr/bin/env python3
"""Registro da 1 a 50 evidenze, totale Max 1000; JSON: lista di oggetti COLS.

Sigla argomento: sigle locali confermate o delle schede (references/schede), con il nome della scheda in
Nome completo argomento. ID evidenza: stringa non vuota senza spazi esterni. ID evidenza
è assegnato dall'autore; nelle revisioni rinumerate serve una mappa delle azioni.
Esercizio: testo non vuoto o intero positivo; Punto/gruppo: testo non vuoto
("intero" per quesiti singoli). Max: intero positivo. Gli altri campi sono
testi non vuoti; Note utente è una stringa opzionale. 

Livello: 1, 1A, 2, 2A, 3, 3A (A = accesso); --classe basso|medio|alto verifica
L1 20-25%, L3 10-20%, ogni A >= 30% del proprio livello; per esercizio (esclusa
"Intero elaborato"): per ogni livello presente una A, e una non A per i livelli 2 e 3.

Griglie d'esame (solo su richiesta del docente), --griglia matematica|fisica|mista:
indicatori e massimi per indicatore fissi, uguali in proporzione al quadro
ministeriale (5/6/5/4 su 20, qui x50). Senza --griglia: IND => matematica,
DAT => fisica/mista, altrimenti ordinaria (ANA/SVI/ARG/COM, massimi liberi).

write crea senza sovrascrivere; update conserva note per ID e blocca eliminazioni
di ID annotati o note in conflitto: archiviare e gestire esplicitamente le note
nel registro prima di riprovare. Accorpamenti/separazioni richiedono nuovi ID e
tracciamento esplicito della derivazione nella revisione.

Uso: registro_xlsx.py write|update NN_NOME ID --classe basso|medio|alto   registri/evidenze_<ID>.json -> registri/registro_<ID>.xlsx
     registro_xlsx.py check NN_NOME ID --classe basso|medio|alto
"""
import argparse
from collections import Counter
from io import BytesIO
import json
import os
from pathlib import Path
import sys
import tempfile
from zipfile import BadZipFile

from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.utils.exceptions import InvalidFileException

import cartelle

# Evidenze complessive: riga "Intero elaborato" (come progetto.EVIDENZA_GLOBALE, non importabile: import circolare).
GLOBALE, TRASVERSALE = "Intero elaborato", ("TRASVERSALE", "Competenze trasversali")


COLS = ["ID evidenza", "Esercizio", "Punto/gruppo", "Indicatore", "Sigla argomento", "Max",
        "Descrizione evidenza", "Nome completo argomento", "Livello", "Note utente"]
COLS_OLD = [c for c in COLS if c != "Livello"]  # registri precedenti ai livelli: leggibili, da aggiornare
# Ordine delle colonne nel foglio Excel: ID, Descrizione, Esercizio, Indicatore, Sigla argomento e Max adiacenti in quest'ordine;
# le percentuali seguono Max, poi Punto/gruppo e il resto.
# COLS resta l'ordine dei campi del JSON; i fogli con l'ordine di COLS si leggono ancora.
FOGLIO = ["ID evidenza", "Descrizione evidenza", "Esercizio", "Indicatore", "Sigla argomento", "Max",
          "Punto/gruppo", "Nome completo argomento", "Livello", "Note utente"]

# Livello 1/2/3 di difficoltà dell'evidenza; "A" = di accesso (svolgibile anche da chi non completa la richiesta).
LIVELLI = ("1", "1A", "2", "2A", "3", "3A")
# Percentuali bersaglio L1-L2-L3 per livello classe. Intervalli duri: L1 20-25%, L3 10-20%.
BERSAGLIO = {"basso": (25, 65, 10), "medio": (20, 65, 15), "alto": (20, 60, 20)}

# Indicatori ammessi e massimo totale per indicatore (None = libero). Mista = fisica.
GRIGLIE = {
    "ordinaria": dict.fromkeys(("ANA", "SVI", "ARG", "COM")),
    "matematica": {"ANA": 250, "IND": 300, "SVI": 250, "ARG": 200},
    "fisica": {"ANA": 250, "SVI": 300, "DAT": 250, "ARG": 200},
}
GRIGLIE["mista"] = GRIGLIE["fisica"]


def _griglia(rows, griglia):
    if griglia:
        return GRIGLIE[griglia]
    ind = {r.get("Indicatore") for r in rows if isinstance(r, dict)}
    return GRIGLIE["matematica" if "IND" in ind else "fisica" if "DAT" in ind else "ordinaria"]


# Colonne calcolate inserite dopo Max nel foglio Excel (non fanno parte dello schema JSON).
PCT_COLS = ["% esercizio", "% verifica"]
N_PCT = len(PCT_COLS)

CARBON = "1C1C1C"
TEXT = "FFFFFF"
MUTED = "E0E0E0"
GRID = "222222"

# Intestazioni attese per tutti i formati supportati in lettura: (has_pct, span, colonne logiche, intestazione).
# Le percentuali stanno dopo Max; «Descrizione evidenza» occupa `span` celle (4 se unite).
def _intestazione(cols, has_pct, span):
    h = []
    for c in cols:
        h.append(c)
        if c == "Max" and has_pct:
            h += PCT_COLS
        if c == "Descrizione evidenza":
            h += [None] * (span - 1)
    return h


_HEADERS = [(pct, span, cols, _intestazione(cols, pct, span))
            for base in (FOGLIO, COLS) for cols in (base, [c for c in base if c != "Livello"])
            for pct in (True, False) for span in (4, 1)]


def _format_sheet(ws, layout):
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"
    # Colonne: ID, Desc(x4 merged/x1 flat), Esercizio, Indicatore, Sigla, Max, %Es, %Ver, Punto, Nome, Livello, Note
    if layout == "merged":
        widths = [12, 15, 15, 15, 15, 12, 12, 16, 8, 8, 8, 20, 20, 8, 18]
    else:
        widths = [12, 20, 12, 12, 16, 8, 8, 8, 20, 20, 8, 18]
    for column, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(column)].width = width
    edge = Side(style="hair", color=GRID)
    intestazione = [cell.value for cell in ws[1]]
    max_col, desc_col = intestazione.index("Max") + 1, intestazione.index("Descrizione evidenza") + 1
    pct_col_set = set(range(max_col + 1, max_col + 1 + N_PCT))  # le colonne percentuali seguono Max
    CENTRATE = {"ID evidenza", "Esercizio", "Indicatore", "Max", "Livello", *PCT_COLS}
    for row in ws.iter_rows():
        is_header = row[0].row == 1
        for cell in row:
            cell.fill = PatternFill(fill_type="solid", fgColor=CARBON)
            cell.font = Font(name="Open Sans", size=8, bold=is_header,
                             color=TEXT if is_header else MUTED)
            cell.alignment = Alignment(
                horizontal="center" if ws.cell(1, cell.column).value in CENTRATE else "left",
                vertical="center",
                wrap_text=True,
            )
            cell.border = Border(bottom=edge)
            if cell.column == max_col and not is_header:
                cell.font = Font(name="Inconsolata", size=8, color=TEXT)
            if cell.column in pct_col_set and not is_header:
                # Valore già moltiplicato per 100; '"%" letterale per non ri-moltiplicare.
                cell.number_format = '0"%"'
        if is_header:
            ws.row_dimensions[1].height = 28
        else:
            desc_width = sum(widths[desc_col - 1: desc_col + 2]) if layout == "merged" else widths[desc_col - 1]
            description = ws.cell(row[0].row, desc_col).value
            lines = max(1, (len(str(description or "")) + desc_width - 1) // desc_width)
            ws.row_dimensions[row[0].row].height = min(60, max(18, lines * 12))


def _error(row, column, problem):
    raise ValueError(f"riga {row}, colonna '{column}': {problem}")


def validate(rows, row_numbers=None, livelli=True, griglia=None, nomi=None):
    """Valida il JSON o righe Excel; restituisce copie con Note utente presente."""
    if not isinstance(rows, list):
        _error(1, "registro", "attesa una lista di oggetti")
    if not 1 <= len(rows) <= 50:
        _error(1, "ID evidenza", "servono da 1 a 50 evidenze")
    ids, topics, names, result = set(), {}, {}, []
    if nomi is None:
        nomi = cartelle.argomenti({})
    ammessi = _griglia(rows, griglia)
    for number, row in zip(row_numbers or range(2, len(rows) + 2), rows):
        if not isinstance(row, dict):
            _error(number, "registro", "atteso un oggetto con le colonne del registro")
        for column in row.keys() - COLS:
            _error(number, column, "colonna sconosciuta")
        for column in COLS:
            if column == "Livello" and not livelli:
                continue
            value = row.get(column, "" if column == "Note utente" else None)
            if column == "Livello":
                if value not in LIVELLI:
                    _error(number, column, "ammessi 1, 1A, 2, 2A, 3, 3A (A = accesso)")
                continue
            if column == "Max":
                if type(value) is not int or value <= 0:
                    _error(number, column, "deve essere un intero positivo")
            elif column == "Esercizio" and type(value) is int and value > 0:
                continue
            elif not isinstance(value, str) or (column != "Note utente" and not value.strip()):
                _error(number, column, "testo obbligatorio non vuoto" if column != "Note utente" else "attesa una stringa")
            elif len(value) > 32767 or ILLEGAL_CHARACTERS_RE.search(value):
                _error(number, column, "testo non rappresentabile in una cella Excel")
            if column in ("ID evidenza", "Sigla argomento") and value != value.strip():
                _error(number, column, "ID senza spazi iniziali o finali")
        if row["Indicatore"] not in ammessi:
            _error(number, "Indicatore", f"ammessi {', '.join(ammessi)}")
        eid, tid, name = row["ID evidenza"], row["Sigla argomento"], row["Nome completo argomento"].strip()
        if eid in ids:
            _error(number, "ID evidenza", f"ID duplicato: {eid}")
        if tid == TRASVERSALE[0]:
            if str(row["Esercizio"]) != GLOBALE:
                _error(number, "Sigla argomento", f"{tid} è riservata alle evidenze con Esercizio {GLOBALE!r}")
            if name != TRASVERSALE[1]:
                _error(number, "Nome completo argomento", f"per la sigla {tid} il nome è {TRASVERSALE[1]!r}")
        elif tid not in nomi:
            _error(number, "Sigla argomento", f"{tid!r} non è una sigla delle schede (references/schede): `calcoli.py ricette` le elenca")
        elif name != nomi[tid]:
            _error(number, "Nome completo argomento", f"per la sigla {tid} il nome atteso è: {nomi[tid]!r}")
        if tid in topics and topics[tid] != name:
            _error(number, "Nome completo argomento", f"Sigla argomento {tid} associata a nomi diversi")
        if name in names and names[name] != tid:
            _error(number, "Sigla argomento", f"nome argomento già associato a {names[name]}")
        ids.add(eid)
        topics[tid], names[name] = name, tid
        result.append({**row, "Note utente": row.get("Note utente", ""), "Livello": row.get("Livello")})
    if sum(row["Max"] for row in result) != 1000:
        _error(1, "Max", "la somma deve essere 1000")
    for ind, massimo in ammessi.items():
        punti = sum(row["Max"] for row in result if row["Indicatore"] == ind)
        if massimo is not None and punti != massimo:
            _error(1, "Max", f"griglia d'esame: {ind} deve sommare {massimo} (ora {punti})")
    return result


def read(path, griglia=None):
    """Legge e valida il registro; restituisce list[dict] senza stampare."""
    return _read(path, griglia)[0]


def _read(path, griglia=None, origine=None):
    try:
        wb = load_workbook(path, data_only=False)
    except (BadZipFile, InvalidFileException, KeyError, SyntaxError) as error:
        raise ValueError(f"registro Excel non valido: {error}") from error
    try:
        ws = wb.active
        header = [ws.cell(1, column).value for column in range(1, ws.max_column + 1)]
        # Rileva formato: colonne percentuale presenti e ampiezza merge di Descrizione evidenza.
        match = next(((hp, sp, cols, h) for hp, sp, cols, h in _HEADERS if header == h), None)
        if match is None:
            _error(1, "intestazioni", f"schema non valido; colonne richieste: {', '.join(FOGLIO)}. Nessuna migrazione automatica")
        has_pct, span, cols, _ = match
        desc_col = header.index("Descrizione evidenza") + 1  # 1-based
        last = get_column_letter(desc_col - 1 + span)
        desc_letter = get_column_letter(desc_col)
        rows, numbers = [], []
        expected_merges = {f"{desc_letter}1:{last}1"} if span > 1 else set()
        for number in range(2, ws.max_row + 1):
            cells = [ws.cell(number, column) for column in range(1, ws.max_column + 1)]
            if all(cell.value in (None, "") for cell in cells):
                continue
            if span > 1:
                expected_merges.add(f"{desc_letter}{number}:{last}{number}")
            row = {}
            # Legge per nome di colonna: salta le colonne percentuale e le celle unite di Descrizione.
            for column, cell in ((h, c) for h, c in zip(header, cells) if h in cols):
                if cell.data_type in ("f", "e"):
                    _error(cell.row, column, "formule ed errori Excel non ammessi")
                row[column] = "" if column == "Note utente" and cell.value is None else cell.value
            rows.append(row)
            numbers.append(number)
        actual_merges = {str(merged_range) for merged_range in ws.merged_cells.ranges}
        if actual_merges != expected_merges:
            _error(1, "celle unite", "le celle unite non corrispondono al formato previsto")
        return validate(rows, numbers, livelli="Livello" in cols, griglia=griglia,
                        nomi=cartelle.nomi_file(origine or path)), numbers
    finally:
        wb.close()


def _source(src, griglia=None):
    with open(src, encoding="utf-8") as source:
        return validate(json.load(source), griglia=griglia, nomi=cartelle.nomi_file(src))


def _save(rows, dst, previous=None, layout="merged", griglia=None):
    if layout not in ("merged", "flat"):
        raise ValueError(f"layout non supportato: {layout}")
    dst = Path(dst)

    # Totali per esercizio usati per le percentuali indicative.
    exercise_totals: dict = {}
    for row in rows:
        ex = str(row["Esercizio"])
        exercise_totals[ex] = exercise_totals.get(ex, 0) + row["Max"]

    span = 4 if layout == "merged" else 1
    header = _intestazione(FOGLIO, True, span)
    desc_col = header.index("Descrizione evidenza") + 1  # 1-based
    desc_letter = get_column_letter(desc_col)

    wb = Workbook()
    ws = wb.active
    ws.append(header)
    if layout == "merged":
        ws.merge_cells(f"{desc_letter}1:{get_column_letter(desc_col + span - 1)}1")
    for row in rows:
        calcolate = {"% esercizio": round(row["Max"] / exercise_totals[str(row["Esercizio"])] * 100),
                     "% verifica": round(row["Max"] / 1000 * 100)}
        ws.append([calcolate[h] if h in calcolate else row[h] if h else None for h in header])
        number = ws.max_row
        for cell in ws[number]:
            if isinstance(cell.value, str):
                cell.data_type = "s"
        if layout == "merged":
            ws.merge_cells(start_row=number, start_column=desc_col, end_row=number, end_column=desc_col + span - 1)
    _format_sheet(ws, layout)
    fd, temporary = tempfile.mkstemp(prefix=f".{dst.name}.", suffix=".xlsx", dir=dst.parent)
    os.close(fd)
    try:
        wb.save(temporary)
        read(temporary, griglia)
        if previous is None:
            os.link(temporary, dst)  # Pubblicazione atomica senza sovrascrivere, anche in caso di concorrenza.
        else:
            if dst.is_symlink() or dst.read_bytes() != previous:
                raise ValueError("registro cambiato durante l'aggiornamento; rileggere e riprovare")
            os.replace(temporary, dst)
    finally:
        wb.close()
        Path(temporary).unlink(missing_ok=True)


def livelli(rows, classe):
    """Stampa la distribuzione per livello; solleva ValueError se viola gli intervalli duri."""
    if any(row["Livello"] is None for row in rows):
        raise ValueError("registro senza colonna Livello: aggiungerla con update")
    punti = lambda *ls: sum(row["Max"] for row in rows if row["Livello"] in ls)
    tot = {n: punti(n, n + "A") for n in "123"}
    acc = {n: punti(n + "A") for n in "123"}
    print(f"classe {classe}: " + ", ".join(
        f"L{n}={tot[n] / 10:g}% (bersaglio {t}%)" + (" AVVISO scostamento > 2,5 punti" if abs(tot[n] / 10 - t) > 2.5 else "")
        for n, t in zip("123", BERSAGLIO[classe])))
    print("accesso: " + ", ".join(f"{n}A={acc[n] / tot[n] * 100 if tot[n] else 0:.0f}% di L{n}" for n in "123"))
    errori = []
    if not 200 <= tot["1"] <= 250:
        errori.append(f"L1 deve valere 20-25% del totale (ora {tot['1'] / 10:g}%): non cambiare il livello di evidenze già scritte, aggiungi o riscrivi l'evidenza di L1")
    if not 100 <= tot["3"] <= 200:
        errori.append(f"L3 deve valere 10-20% del totale (ora {tot['3'] / 10:g}%): non cambiare il livello di evidenze già scritte, aggiungi o riscrivi l'evidenza di L3")
    for n in "123":
        if tot[n] and acc[n] * 10 < tot[n] * 3:
            errori.append(f"le evidenze di accesso {n}A devono valere almeno il 30% di L{n} (ora {acc[n] / tot[n] * 100:.0f}%): non promuovere evidenze già scritte, aggiungi o riscrivi l'evidenza di accesso")
    for es in sorted({str(row["Esercizio"]) for row in rows} - {GLOBALE}):
        liv = {row["Livello"] for row in rows if str(row["Esercizio"]) == es}
        for n in "123":
            if liv & {n, n + "A"} and n + "A" not in liv:
                errori.append(f"esercizio {es}: livello {n} senza evidenza {n}A di accesso")
            if n in "23" and n + "A" in liv and n not in liv:
                errori.append(f"esercizio {es}: livello {n} senza evidenza {n} non di accesso")
    if errori:
        raise ValueError("; ".join(errori))


def verifica_livelli(path, rows, classe):
    if classe not in BERSAGLIO:
        raise ValueError("Chiedi il livello della classe e indica --classe basso|medio|alto")
    c = Path(path).parent.parent
    if (c / "progetto.json").is_file():
        versione = Path(path).stem.removeprefix("registro_")
        dati = cartelle.progetto(c).get("versioni", {}).get(versione, {})
        if dati.get("finalita") == "recupero":
            print("Recupero NR/PR/R: quote ordinarie escluse")
            return
    livelli(rows, classe)


def write(src, dst, classe, layout="merged", griglia=None):
    """Crea un nuovo registro; una destinazione esistente è sempre rifiutata."""
    if os.path.lexists(dst):
        raise FileExistsError(f"destinazione già esistente: {dst}; usare update per aggiornarla")
    rows = _source(src, griglia)
    verifica_livelli(dst, rows, classe)
    _save(rows, dst, layout=layout, griglia=griglia)


def update(src, dst, classe, layout="merged", griglia=None, note=None):
    """Aggiorna esplicitamente conservando tutte le note per ID evidenza."""
    dst = Path(dst)
    if dst.is_symlink():
        raise ValueError("update richiede un registro regolare, non un collegamento simbolico")
    previous = dst.read_bytes()
    old_rows, numbers = _read(BytesIO(previous), origine=dst)
    rows = _source(src, griglia)
    verifica_livelli(dst, rows, classe)
    by_id = {row["ID evidenza"]: row for row in rows}
    mappa_note = note or {}
    annotati = {r["ID evidenza"] for r in old_rows if r["Note utente"]}
    if mappa_note.keys() - annotati or set(mappa_note.values()) - by_id.keys():
        raise ValueError("--nota richiede un ID annotato e una destinazione esistente")
    azione = ("Esercizio", "Punto/gruppo", "Indicatore", "Sigla argomento",
              "Nome completo argomento", "Descrizione evidenza")
    destinazioni = set()
    for number, old in zip(numbers, old_rows):
        nota, eid = old["Note utente"], old["ID evidenza"]
        if not nota:
            continue
        target = mappa_note.get(eid, eid)
        nuova = by_id.get(target)
        if eid not in mappa_note and (not nuova or any(old[k] != nuova[k] for k in azione)):
            mappa = dst.with_name(dst.stem.replace("registro_", "derivazioni_", 1) + ".json")
            legami = json.loads(mappa.read_text(encoding="utf-8")) if mappa.exists() else {}
            proposte = [k for k, ids in legami.items() if eid in ids and k in by_id]
            _error(number, "Note utente", f"{eid}: azione cambiata. Prima: {old}. Dopo: {nuova}. "
                   f"Proposte: {proposte}. Chiedi la destinazione e usa --nota {eid}=ID")
        if target in destinazioni or nuova["Note utente"] not in ("", nota):
            _error(number, "Note utente", f"nota in conflitto per ID {target}")
        destinazioni.add(target)
        nuova["Note utente"] = nota
    _save(rows, dst, previous, layout, griglia)


def check(path, classe, griglia=None):
    rows = read(path, griglia)
    print(f"evidenze={len(rows)} (1-50) somma Max=1000 (1000)")
    for field in ("Esercizio", "Indicatore", "Sigla argomento"):
        totals = Counter()
        for row in rows:
            totals[str(row[field])] += row["Max"]
        print(f"{field}: " + ", ".join(f"{key}={value}" for key, value in totals.items()))
    verifica_livelli(path, rows, classe)
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (("write", "crea un nuovo registro senza sovrascrivere"),
                              ("update", "aggiorna esplicitamente e conserva le note per ID")):
        command = commands.add_parser(name, help=description)
        command.add_argument("cartella", help="NN_NOME: legge registri/evidenze_<V>.json, scrive registri/registro_<V>.xlsx")
        command.add_argument("versione", help="ID versione (A, B, A_DSA...)")
        command.add_argument("--classe", choices=sorted(BERSAGLIO), required=True, help="livello della classe")
        command.add_argument("--layout", choices=("merged", "flat"), default="merged",
                             help="formato Excel (default: merged; flat solo se richiesto)")
    commands.choices["update"].add_argument("--nota", action="append", default=[], metavar="ID=DEST")
    command = commands.add_parser("check", help="valida schema, campi, evidenze, totale e livelli; stampa i riepiloghi per esercizio, indicatore, argomento e livello")
    command.add_argument("cartella", help="NN_NOME: controlla registri/registro_<V>.xlsx")
    command.add_argument("versione", help="ID versione (A, B, A_DSA...)")
    command.add_argument("--classe", choices=sorted(BERSAGLIO), required=True, help="livello della classe")
    for command in commands.choices.values():
        command.add_argument("--griglia", choices=sorted(GRIGLIE), help="griglia d'esame o ordinaria (default: rilevata dagli indicatori)")
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            check(cartelle.percorso(args.cartella, "registro", args.versione), args.classe, args.griglia)
        else:
            src, dst = (cartelle.percorso(args.cartella, r, args.versione, crea=True) for r in ("evidenze", "registro"))
            if args.command == "write":
                write(src, dst, args.classe, args.layout, args.griglia)
            else:
                note = dict(x.split("=", 1) for x in args.nota)
                if len(note) != len(args.nota):
                    raise ValueError("--nota: destinazione duplicata")
                update(src, dst, args.classe, args.layout, args.griglia, note)
    except (ValueError, OSError, BadZipFile, InvalidFileException, KeyError) as error:
        print(f"Errore: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
