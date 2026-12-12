"""Fascicolo stampabile in correzioni/<ID>/fascicolo/: Schede_complete.pdf e Schede_complete_fronteretro.pdf.

python scripts/fascicolo.py NN_NOME ID

Unisce, in ordine di codice, le schede correzioni/<ID>/schede/<codice>.pdf; da correzioni.json prende "argomento",
"classe" e "data" per il piè di pagina. Nessun punteggio né voto. Richiede pdflatex (pdfpages) e pdfinfo.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cartelle

SPECIALI = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\~{}", "^": r"\^{}", "\\": r"\textbackslash{}"}
tex = lambda s: "".join(SPECIALI.get(c, c) for c in str(s))
MODELLO_SCHEDA = Path(__file__).resolve().parents[1] / "assets/scheda_alunno_template.tex"


def pdflatex(sorgente, cartella, nome):
    (cartella / f"{nome}.tex").write_text(sorgente, encoding="utf-8")
    r = subprocess.run(["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", f"{nome}.tex"],
                       cwd=cartella, capture_output=True, text=True, errors="replace")
    if r.returncode:
        sys.exit(f"pdflatex ha fallito su {nome}:\n" + "\n".join(l for l in r.stdout.splitlines() if l.startswith("!")))
    return cartella / f"{nome}.pdf"


def pagine(pdf):
    m = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout)
    if not m:
        sys.exit(f"pdfinfo non legge {Path(pdf).name}: PDF danneggiato?")
    return int(m[1])


def unisci(pezzi, dispari, piede, totale):
    """Sorgente LaTeX che unisce i PDF (nome, pagine) con piè di pagina; dispari: bianca dopo ogni pezzo con pagine dispari."""
    corpo = []
    for nome, p in pezzi:
        corpo.append(rf"\includepdf[pages=-,pagecommand={{\thispagestyle{{foot}}}}]{{{nome}}}")
        if dispari and p % 2:
            corpo.append(r"\thispagestyle{empty}\null\newpage")
    return rf"""\documentclass[a4paper]{{article}}
\usepackage[a4paper,top=1cm,bottom=1.4cm,footskip=0.7cm]{{geometry}}\usepackage{{pdfpages,fancyhdr,xcolor}}
\fancypagestyle{{foot}}{{\fancyhf{{}}\renewcommand{{\headrulewidth}}{{0pt}}\fancyfoot[C]{{\color{{gray}}\fontsize{{8}}{{10}}\selectfont {piede} --- pag.\ \thepage\ di {totale}}}}}
\begin{{document}}
{chr(10).join(corpo)}
\end{{document}}
"""


def fascicolo(correzioni, schede_dir, dst):
    dst = Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    dati = json.loads(Path(correzioni).read_text(encoding="utf-8"))
    schede = sorted(Path(schede_dir).glob("*.pdf"))
    if not schede:
        sys.exit(f"nessuna scheda in {schede_dir}")
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        pezzi = []
        for i, s in enumerate(schede):
            shutil.copy(s, t / f"s{i:03d}.pdf")  # nomi sicuri per LaTeX
            pezzi.append((f"s{i:03d}", pagine(s)))
        piede = tex(f"{dati['argomento']} — {dati['classe']} — {dati['data']}")
        for nome, dispari in (("Schede_complete", False), ("Schede_complete_fronteretro", True)):
            totale = sum(p + (dispari and p % 2) for _, p in pezzi)
            shutil.copy(pdflatex(unisci(pezzi, dispari, piede, totale), t, nome), dst / f"{nome}.pdf")


def elenco(voci, ambiente="itemize", opzioni=""):
    righe = "\n".join(rf"\item {{ {v} }}" for v in voci)
    return f"\\begin{{{ambiente}}}{opzioni}\n{righe}\n\\end{{{ambiente}}}\n"


def scheda(modello, dati, codice, feedback):
    preambolo = modello.split(r"\begin{document}", 1)[0]
    corpo = [
        r"\begin{document}",
        rf"{{\Large\bfseries Verifica \textsc{{{tex(dati['argomento'])}}} --- {codice}}}\\",
        rf"Classe {tex(dati['classe'])} \quad Data {tex(dati['data'])} \quad Feedback descrittivo: nessun punteggio né voto",
    ]
    for esercizio, (corretto, mancanze) in feedback["schede"].items():
        ok = "\n".join(rf"\ok {{ {v} }}" for v in corretto) or r"\ok ---"
        ko = "\n".join(rf"\ko {{ {v} }}" for v in mancanze) or r"\ko ---"
        corpo += [rf"\esercizio{{{tex(esercizio)}}}", rf"\esito{{{ok}}}{{{ko}}}"]
    sezioni = (("Punti di forza", "forza", "+"), ("Punti deboli", "deboli", "-"),
               ("Come migliorare", "migliora", r"\rightarrow"))
    for titolo, chiave, simbolo in sezioni:
        voci = feedback[chiave]
        if chiave == "migliora":
            voci = [rf"\textbf{{{tex(area)}}}: {strategia}" for area, strategia in voci]
        corpo += [rf"\medskip\textbf{{{titolo}}}", elenco(voci or ["---"], opzioni=f"[label=${simbolo}$]")]
    return preambolo + "\n".join(corpo + [r"\end{document}", ""])


def genera_schede(cor, codice=None):
    dati = json.loads((cor / "correzioni.json").read_text(encoding="utf-8"))
    feedback = json.loads((cor / "feedback.json").read_text(encoding="utf-8"))
    if not isinstance(feedback, dict) or not feedback or any(not re.fullmatch(r"S[0-9]+", k) for k in feedback):
        raise ValueError("feedback.json: attese schede indicizzate da codici S01, S02…")
    codici = [codice] if codice else sorted(feedback)
    destinazione = cor / "schede"
    if not codice and {p.stem for p in destinazione.glob("*.pdf")} - feedback.keys():
        raise ValueError("Schede già presenti senza voce in feedback.json. Verifica quali schede includere.")
    modello = MODELLO_SCHEDA.read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(dir=cor) as temporanea:
        cartella = Path(temporanea)
        for k in codici:
            contenuto = feedback[k]
            lista_testi = lambda voci: isinstance(voci, list) and all(isinstance(v, str) and v.strip() for v in voci)
            if (not isinstance(contenuto, dict) or set(contenuto) != {"schede", "forza", "deboli", "migliora"}
                    or not isinstance(contenuto["schede"], dict) or not contenuto["schede"]
                    or any(not isinstance(esiti, list) or len(esiti) != 2 or not all(map(lista_testi, esiti))
                           for esiti in contenuto["schede"].values())
                    or not all(lista_testi(contenuto[k]) for k in ("forza", "deboli"))
                    or not isinstance(contenuto["migliora"], list)
                    or any(not lista_testi(coppia) or len(coppia) != 2 for coppia in contenuto["migliora"])):
                raise ValueError(f"{k}: formato del feedback non valido")
            sorgente = scheda(modello, dati, k, contenuto)
            for _ in range(2):
                pdf = pdflatex(sorgente, cartella, k)
            if pagine(pdf) != 1:
                raise ValueError(f"{k}: la scheda supera una pagina. Accorcia il testo e riprova.")
        destinazione.mkdir(exist_ok=True)
        for k in codici:
            os.replace(cartella / f"{k}.pdf", destinazione / f"{k}.pdf")
    print(f"Schede compilate: {len(codici)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cartella")
    parser.add_argument("versione")
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--scheda", metavar="CODICE", help="compila la scheda di taratura o una singola scheda aggiornata")
    modo.add_argument("--genera-schede", action="store_true", help="compila il feedback e unisce le schede nel fascicolo")
    args = parser.parse_args()
    cor = cartelle.percorso(args.cartella, "correzioni", args.versione)
    try:
        if args.scheda or args.genera_schede:
            genera_schede(cor, args.scheda)
        if not args.scheda:
            fascicolo(cor / "correzioni.json", cor / "schede", cor / "fascicolo")
    except (OSError, ValueError, KeyError) as errore:
        sys.exit(str(errore))
