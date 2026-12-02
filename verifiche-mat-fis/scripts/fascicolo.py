"""Fascicolo stampabile in correzioni/<ID>/fascicolo/: Schede_complete.pdf e Schede_complete_fronteretro.pdf.

python scripts/fascicolo.py NN_NOME ID

Unisce, in ordine di codice, le schede correzioni/<ID>/schede/<codice>.pdf; da correzioni.json prende "argomento",
"classe" e "data" per il piè di pagina. Nessun punteggio né voto. Richiede pdflatex (pdfpages) e pdfinfo.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cartelle

SPECIALI = {"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\~{}", "^": r"\^{}", "\\": r"\textbackslash{}"}
tex = lambda s: "".join(SPECIALI.get(c, c) for c in str(s))


def pdflatex(sorgente, cartella, nome):
    (cartella / f"{nome}.tex").write_text(sorgente, encoding="utf-8")
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{nome}.tex"],
                       cwd=cartella, capture_output=True, text=True)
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


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cor = cartelle.percorso(sys.argv[1], "correzioni", sys.argv[2])
    fascicolo(cor / "correzioni.json", cor / "schede", cor / "fascicolo")
