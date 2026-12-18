"""Risultati dei calcoli: gli script li scrivono in calcoli/risultati.json, il correttore li legge con la macro \\ris{chiave}.

L'agente non digita mai un valore calcolato nel .tex: scrive \\ris{es1.V} e `calcoli.py applica` inserisce nel preambolo
le definizioni generate (blocco marcato, rigenerabile). `lint` segnala i numeri del correttore che non vengono dai calcoli.
"""
import json
import os
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

INIZIO, FINE = "% RISULTATI-INIZIO (generato da calcoli.py applica: non modificare)", "% RISULTATI-FINE"
CHIAVE = re.compile(r"[A-Za-z0-9._-]+")
RIS = re.compile(r"\\ris\{([^}]*)\}")
NUM = re.compile(r"(?<![\w.])\d+(?:(?:\{,\}|[.,])\d+)?(?:e[+-]?\d+)?")
NUM_FORMULA = re.compile(r"(?<![\w.])\d+(?:(?:\{,\}|\.)\d+)?(?:e[+-]?\d+)?")  # nelle formule la virgola semplice separa (intervalli, elenchi): decimale solo {,}


def sig(x, cifre):
    """Stringa con `cifre` cifre significative (arrotondamento al mezzo per eccesso, zeri finali mantenuti); notazione scientifica se serve a non perdere le cifre."""
    d = Decimal(repr(float(x)))
    if d == 0:
        return "0"
    e = d.adjusted()
    q = d.quantize(Decimal(1).scaleb(e - cifre + 1), rounding=ROUND_HALF_UP)
    if q.adjusted() > e:  # l'arrotondamento alza l'esponente (9,996 -> 10,0): una cifra decimale in meno
        e = q.adjusted()
        q = q.quantize(Decimal(1).scaleb(e - cifre + 1), rounding=ROUND_HALF_UP)
    if -3 <= e < 6 and e - cifre + 1 <= 0:  # altrimenti gli zeri finali sarebbero ambigui (140 con 2 cifre: 1,4e2)
        return f"{q:f}"
    m = q.scaleb(-e).quantize(Decimal(1).scaleb(1 - cifre), rounding=ROUND_HALF_UP)
    return f"{m:f}e{e}"


class Risultati:
    """Contenitore dei risultati di una prova: num (numero con unita'), expr (formula sympy), tex (codice grezzo, per esempio un grafico)."""

    def __init__(self, cartella, versione=None):
        import cartelle
        nome = f"risultati_{cartelle.valida_versione(versione)}.json" if versione is not None else "risultati.json"
        self.file = cartelle.percorso(cartella, "calcoli", crea=True) / nome
        if output := os.environ.get("CALCOLI_OUTPUT"):
            if versione and Path(output).name != nome:
                raise ValueError(f"{nome}: specifica la versione corretta in calcoli.py esegui")
            self.file = Path(output)
        self.d = json.loads(self.file.read_text(encoding="utf-8")) if self.file.is_file() else {}

    @classmethod
    def leggi_versione(cls, cartella, versione):
        import cartelle
        d = cartelle.percorso(cartella, "calcoli")
        file = d / f"risultati_{cartelle.valida_versione(versione)}.json"
        if not file.exists() and not file.with_suffix(".incompleto").exists():
            if cartelle.progetto(cartella).get("risultati_condivisi") is True:
                versione = None
                file = d / "risultati.json"
        if file.with_suffix(".incompleto").exists():
            raise ValueError(f"{file.name}: calcoli incompleti, riesegui i controlli")
        return cls(cartella, versione)

    def _scrivi(self, chiave, **kw):
        if not CHIAVE.fullmatch(chiave):
            raise ValueError(f"chiave {chiave!r}: solo lettere, cifre, punto, trattino e underscore")
        self.d[chiave] = kw
        self.file.write_text(json.dumps(self.d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")

    def num(self, chiave, valore, unita="", cifre=3, decimali=None):
        """Numero con `cifre` cifre significative (o, con `decimali`, a quel numero di decimali fissi) e unita' siunitx (es. "m/s");
        ritorna il valore invariato per proseguire il calcolo."""
        s = sig(valore, cifre) if decimali is None else f"{Decimal(repr(float(valore))).quantize(Decimal(1).scaleb(-decimali), rounding=ROUND_HALF_UP):f}"
        self._scrivi(chiave, tipo="num", valore=float(valore), tex=f"\\SI{{{s}}}{{{unita}}}" if unita else f"\\num{{{s}}}")
        return valore

    def incertezza(self, chiave, valore, errore, unita=""):
        """Misura con incertezza, arrotondata con la regola scolastica (1 cifra, 2 se la prima e' 1): \\SI{v +- e}{u}."""
        import calc_lab
        v, e, testo = calc_lab.arrotonda(valore, errore)
        self._scrivi(chiave, tipo="num", valore=float(valore), tex=f"\\SI{{{testo}}}{{{unita}}}" if unita else f"\\num{{{testo}}}")
        return valore, errore

    def expr(self, chiave, espressione):
        """Formula sympy -> LaTeX in \\ensuremath (usabile nel testo e in math)."""
        import sympy
        self._scrivi(chiave, tipo="expr", valore=str(espressione), tex=f"\\ensuremath{{{sympy.latex(espressione)}}}")
        return espressione

    def tex(self, chiave, codice):
        """Codice LaTeX grezzo (grafico TikZ, tabella): senza righe vuote."""
        if re.search(r"\n\s*\n", codice) or "#" in codice:
            raise ValueError(f"{chiave}: il codice non deve contenere righe vuote né '#'")
        self._scrivi(chiave, tipo="tex", valore="", tex=codice)

    def blocco(self):
        r = [INIZIO, "\\makeatletter",
             "\\newcommand{\\ris}[1]{\\ifcsname ris@#1\\endcsname\\csname ris@#1\\endcsname\\else\\PackageError{calcoli}{Risultato mancante: #1}{Esegui calcoli.py esegui}\\fi}"]
        r += [f"\\expandafter\\gdef\\csname ris@{k}\\endcsname{{{v['tex']}}}" for k, v in sorted(self.d.items())]
        return "\n".join(r + ["\\makeatother", FINE])


def applica(tex, risultati):
    """Inserisce (o sostituisce) il blocco generato prima di \\begin{document}. Ritorna (testo, chiavi usate e mancanti, chiavi inutilizzate)."""
    blocco = risultati.blocco()
    if INIZIO in tex:
        tex = re.sub(re.escape(INIZIO) + r".*?" + re.escape(FINE), lambda _: blocco, tex, flags=re.S)
    else:
        tex = tex.replace("\\begin{document}", blocco + "\n\\begin{document}", 1)
    usate = set(RIS.findall(tex.split(FINE, 1)[-1]))
    return tex, sorted(usate - set(risultati.d)), sorted(set(risultati.d) - usate)


def normalizza(s):
    """'9{,}73', '9,73' e '9.730' -> '9.73'."""
    s = s.replace("{,}", ".").replace(",", ".")
    m = re.fullmatch(r"(\d+)(?:\.(\d+))?(?:e([+-]?\d+))?", s)
    if not m:
        return s
    i, f, e = m[1], (m[2] or "").rstrip("0"), m[3]
    return i + ("." + f if f else "") + (f"e{int(e)}" if e else "")


def numeri_ammessi(risultati, *testi):
    """Numeri leciti: quelli dei risultati calcolati, quelli scritti nella prova (dati del testo) e le costanti della skill."""
    import calc_fis
    ok = set()
    for v in risultati.d.values():
        ok |= {normalizza(n) for n in NUM.findall(v["tex"])}
        if v["tipo"] == "num":
            ok.add(normalizza(repr(v["valore"])))
    for c in calc_fis.COSTANTI.values():
        ok |= {normalizza(n) for n in NUM.findall(f"{c['valore']:g}")}
    for t in testi:
        ok |= {normalizza(n) for n in NUM.findall(t)}
    return ok


def segmenti_numerici(tex):
    """Parti di corpo in cui i numeri sono risultati: formule ($..$, \\(..\\), \\[..\\], ambienti math) e argomenti di \\SI e \\num."""
    corpo = tex.split("\\begin{document}", 1)[-1]
    corpo = re.sub(r"(?<!\\)%.*", "", corpo)
    corpo = RIS.sub("R", corpo)  # segnaposto: un valore calcolato non e' un numero da controllare, e le formule restano ben formate
    formule = re.finditer(r"\$\$.*?\$\$|\$[^$\n]+\$|\\\(.*?\\\)|\\\[.*?\\\]|\\begin\{(?:equation|align|gather)\*?\}.*?\\end\{(?:equation|align|gather)\*?\}", corpo, flags=re.S)
    return [m.group(0) for m in formule] + re.findall(r"\\(?:SI|num)\{[^}]*\}", corpo)


def lint(tex, ammessi):
    """Numeri del correttore non giustificati: decimali, scientifici e interi >= 100 in formule o \\SI/\\num, assenti da calcoli, prova e costanti.
    Una riga con il commento `% ok-numeri` e' esclusa."""
    tex = "\n".join(r for r in tex.splitlines() if "ok-numeri" not in r)
    orfani = []
    for s in segmenti_numerici(tex):
        for n in NUM_FORMULA.findall(s):
            n = normalizza(n)
            if n in ammessi or ("." not in n and "e" not in n and int(n) < 100):
                continue
            if n not in orfani:
                orfani.append(n)
    return orfani
