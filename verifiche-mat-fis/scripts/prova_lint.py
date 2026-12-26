#!/usr/bin/env python3
"""Lint dei sorgenti TeX di prova, correttore e svolgimento (REGOLA-TEX-01..05) e titolo e griglia dei recuperi (REGOLA-REC-05).

Uso: prova_lint.py NN_NOME V [prova|correttore|svolgimento]   problemi in JSON, exit 1 con errori
Un problema è {regola, severita, posizione (riga), messaggio, correzione}. `compila.py` lo esegue prima di compilare.
L'anno di corso viene da `anno_classe` del brief; senza brief le regole per anno sono saltate.
"""
import json
import re
import sys
from pathlib import Path

import brief
import cartelle
import regole
import scaletta
from fascicolo import tex as _tex

ARC = re.compile(r"\\arc(?:sin|sen|cos|tan|tg|ctg|cot)\b|\\arc[a-z]+\b")
VERSORE = re.compile(r"\\(?:hat|vers|uvec|check)\s*\{?\s*\\?(?:[ijk]|imath|jmath)\b|\\vers\b|\\uvec\b|\\mathbf\{\\hat")
MODULO = re.compile(r"(?:\\left)?\|\s*\\(?:vec|overrightarrow|bm|mathbf)\b|\\lVert|\\norm\{\\vec")
ANALISI = re.compile(r"\\lim(?![a-zA-Z])|\\int(?![a-zA-Z])|\\infty(?![a-zA-Z])|\\oint(?![a-zA-Z])|\\frac\{\s*\\?d\s*\}\{|\\derivata|[a-zA-Z]\s*'\s*\(")
SI_SI = re.compile(r"\\SI\{[^}]*\}\{[^}]*\}\s*(?:\\cdot|\\times|\*)\s*\\SI\b")
INTESTAZIONE = re.compile(r"\\(?:title|subtitle|author|firstpageheader|runningheader|lhead|chead|rhead|fancyhead)\b[^\n]*", re.I)
FILA = re.compile(r"\b(?:fila|versione|gruppo)\s+[A-Z0-9]\b|\b(?:matematica|fisica)\b", re.I)
COMMENTO = re.compile(r"(?<!\\)%(.*)$")
SOLUZIONE = re.compile(r"soluzion|risposta|risultato|svolgiment|\bR\s*:|=\s*-?\d", re.I)
DECIMALE = re.compile(r"(?<![\w.\\])\d+\.\d+(?![\w.])")
ARGOMENTI_NUMERICI = re.compile(r"\\(?:um|SI|num|si|ang|qty|ris|SIrange|numrange|includegraphics|vspace\*?|hspace\*?|rule|fbox|parbox|setlength|addtolength|rowcolors|columnsep|rowsep)\b(?:\[[^\]]*\])?(?:\{[^{}]*\}){1,2}")
AMBIENTI_ESCLUSI = re.compile(r"\\begin\{(tikzpicture|axis|pgfpicture|lstlisting|verbatim)\}.*?\\end\{\1\}", re.S)
OPZIONI = re.compile(r"\\(?:begin\{[a-z*]+\}|documentclass|usepackage|geometry|usetikzlibrary|pgfplotsset|tikzset|definecolor|newcommand|renewcommand|setlength)\s*(?:\[[^\]]*\])?(?:\{[^{}]*\})*")


VERBI = json.loads((Path(__file__).parent.parent / "references" / "verbi_comando.json").read_text(encoding="utf-8"))
CONSEGNA = re.compile(r"\\(?:part|subpart|subsubpart)\b\s*(?:\[[^\]]*\])?\s*(?:\\textbf\{)?([^\W\d_]+)")


def gulpease(testo):
    """(indice, parole, frasi) del testo senza formule né comandi; None se il testo è troppo breve (meno di 50 parole)."""
    t = re.sub(r"\$[^$]*\$|\\\[.*?\\\]|\\(?:begin|end)\{[^}]*\}", " ", testo, flags=re.S)
    t = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", t)
    parole = re.findall(r"[^\W\d_]+", t)
    frasi = max(1, len(re.findall(r"[.!?]+(?:\s|$)", t)))
    if len(parole) < 50:
        return None
    return 89 + (300 * frasi - 10 * sum(map(len, parole))) / len(parole), len(parole), frasi


def _p(regola, severita, riga, messaggio, correzione):
    return regole.problema(regola, severita, f"riga {riga}", messaggio, correzione)


def _senza_commenti(testo):
    return "\n".join(COMMENTO.sub("", r) for r in testo.splitlines())


def _pulisci(testo):
    """Testo senza commenti, ambienti grafici e argomenti dei comandi numerici: le righe restano le stesse."""
    t = AMBIENTI_ESCLUSI.sub(lambda m: "\n" * m.group(0).count("\n"), _senza_commenti(testo))
    t = ARGOMENTI_NUMERICI.sub(lambda m: m.group(0).replace(".", "·"), t)
    return OPZIONI.sub(lambda m: m.group(0).replace(".", "·"), t)


def _corpo(testo):
    """Il testo dopo \\begin{document}, con le stesse righe: il preambolo del modello non si controlla."""
    i = testo.find("\\begin{document}")
    return testo if i < 0 else re.sub(r"[^\n]", "", testo[:i]) + testo[i:]


def controlla(testo, ruolo="prova", anno=None):
    out = []
    intero, testo = testo, _corpo(testo)
    pulito = _pulisci(testo)
    for n, r in enumerate(pulito.splitlines(), 1):
        for m in DECIMALE.finditer(r):
            out.append(_p("REGOLA-TEX-02", "errore", n, f"numero con il punto decimale: {m.group(0)}", "Usa la virgola: \\num{...}, \\um{...}{...} o 2{,}5 nelle formule."))
        if SI_SI.search(r):
            out.append(_p("REGOLA-TEX-02", "avviso", n, "unità ripetuta su ogni fattore", "Scrivi l'unità una volta, al termine dell'espressione."))
        if anno:
            if anno < regole.valori()["metodi_vietati"]["arc"] and ARC.search(r):
                out.append(_p("REGOLA-TEX-01", "errore", n, "funzione con arc prima della quarta", "Usa \\tg^{-1}, \\sen^{-1}, \\cos^{-1}."))
            if anno < regole.valori()["metodi_vietati"]["analisi"] and ANALISI.search(r):
                out.append(_p("REGOLA-TEX-01", "errore", n, "limite, integrale, derivata o infinito prima della quinta", "Esprimi con disuguaglianze e simboli logici."))
        if VERSORE.search(r):
            out.append(_p("REGOLA-TEX-01", "errore", n, "versore", "Mai versori: scomponi con componenti."))
        if MODULO.search(r):
            out.append(_p("REGOLA-TEX-01", "errore", n, "modulo con freccia o vettore", "Scrivi il modulo come \\norma{F}."))
    if ruolo == "prova":
        for n, r in enumerate(pulito.splitlines(), 1):
            for m in CONSEGNA.finditer(r):
                if m.group(1).capitalize() not in VERBI and m.group(1)[0].isupper():
                    out.append(_p("REGOLA-TEX-04", "avviso", n, f"verbo di comando fuori elenco: {m.group(1)}", "Usa un verbo di verbi_comando.json o aggiungilo al glossario."))
        g = gulpease(pulito)
        if anno and g and g[0] < regole.valori()["gulpease_min"][str(anno)]:
            out.append(_p("REGOLA-TEX-05", "avviso", 1, f"indice Gulpease {g[0]:.0f} sotto la soglia {regole.valori()['gulpease_min'][str(anno)]} per la classe {anno}ª", "Accorcia le frasi e semplifica le parole non tecniche."))
        for n, r in enumerate(intero.splitlines(), 1):
            h = INTESTAZIONE.search(_senza_commenti(r))
            if h and FILA.search(h.group(0)):
                out.append(_p("REGOLA-TEX-03", "errore", n, "materia o versione nell'intestazione", "La prova resta anonima: intestazione vuota."))
        for n, r in enumerate(testo.splitlines(), 1):
            sec = COMMENTO.search(r)
            if sec and SOLUZIONE.search(sec.group(1)):
                out.append(_p("REGOLA-TEX-03", "errore", n, "soluzione o risultato in un commento", "Togli il commento: la prova non contiene soluzioni."))
    return out


def anno_classe(cartella):
    if cartelle.percorso(cartella, "brief").is_file():
        v = brief.valori(cartella).get("anno_classe")
        return int(v) if v else None
    return None


def righe_recupero(cartella, versione):
    """Righe attese in \\grigliarecupero: una per argomento della scaletta, col nome esteso; vuoto se non è un recupero."""
    dati = cartelle.progetto(cartella)
    f = cartelle.percorso(cartella, "scaletta", versione)
    if dati.get("versioni", {}).get(versione, {}).get("finalita") != "recupero" or not f.is_file():
        return []
    nomi = cartelle.argomenti(dati.get("preferenze", {}))
    sigle = dict.fromkeys(r["Sigla"] for r in scaletta.leggi(f.read_text(encoding="utf-8"))[0] if r["Svolgimento"] != scaletta.VUOTO)  # solo i punti
    return [f"\\linearecupero{{{_tex(nomi.get(s, s))}}}" for s in sigle]


def lint(cartella, versione, ruolo="prova"):
    testo = cartelle.percorso(cartella, ruolo, versione).read_text(encoding="utf-8")
    problemi = controlla(testo, ruolo, anno_classe(cartella))
    righe = righe_recupero(cartella, versione) if ruolo == "prova" else []
    corpo = _senza_commenti(_corpo(testo))
    if righe and ("\\titolorecupero" not in corpo or corpo.count("\\linearecupero{") != len(righe) or any(x not in corpo for x in righe)):
        problemi.append(_p("REGOLA-REC-05", "errore", 1, "titolo del recupero assente o griglia con argomenti diversi dalla scaletta",
                           f"\\titolorecupero subito dopo \\begin{{document}}; griglia: \\grigliarecupero{{{''.join(righe)}}}"))
    errori = [x for x in problemi if x["severita"] == "errore"]
    return problemi, errori


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    try:
        problemi, errori = lint(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else "prova")
    except (ValueError, OSError, KeyError) as e:
        sys.exit(f"Errore: {e}")
    print(json.dumps(problemi, ensure_ascii=False, indent=1))
    sys.exit(1 if errori else 0)
