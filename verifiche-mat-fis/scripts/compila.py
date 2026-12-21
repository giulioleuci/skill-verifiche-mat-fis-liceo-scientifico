#!/usr/bin/env python3
"""Compila una prova oppure genera e compila il correttore da un registro approvato."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import calcoli
import cartelle
import correttore
import progetto
import prova_lint
import registro_evidenze


MOTORI = {"pdflatex": ("-pdf", "pdflatex"), "xelatex": ("-pdfxe", "pdfxelatex"),
          "lualatex": ("-pdflua", "pdflualatex")}


def esegui(*comando, cwd=None):
    p = subprocess.run(comando, cwd=cwd, capture_output=True, text=True, errors="replace")
    if p.returncode:
        raise ValueError(f"{comando[0]} (uscita {p.returncode})\n{p.stdout[-2500:]}{p.stderr[-1500:]}")
    return p.stdout


def compila(cartella, versione, ruoli, motore="pdflatex"):
    if "prova" in ruoli:
        progetto.controlla_traccia(cartella, progetto.carica(cartella), versione)
    for ruolo in ruoli:
        problemi, errori = prova_lint.lint(cartella, versione, ruolo)
        for x in problemi:
            print(f"{x['severita']} {x['regola']} {ruolo} {x['posizione']}: {x['messaggio']}. {x['correzione']}", file=sys.stderr)
        if errori:
            raise ValueError(f"{ruolo}: {len(errori)} errori di lint TeX (prova_lint.py)")
    controlli = cartelle.percorso(cartella, "controlli", crea=True)
    modo, opzione = MOTORI[motore]
    with tempfile.TemporaryDirectory(dir=controlli) as directory:
        temporanea = Path(directory).resolve()
        artefatti = []
        for ruolo in ruoli:
            tex = cartelle.percorso(cartella, ruolo, versione).resolve()
            if not tex.is_file():
                raise ValueError(f"Sorgente mancante: {tex}")
            esegui("latexmk", "-norc", modo, f"-{opzione}={motore} -no-shell-escape %O %S",
                   "-interaction=nonstopmode", "-halt-on-error", f"-outdir={temporanea}",
                   tex.name, cwd=tex.parent)
            pdf = temporanea / tex.with_suffix(".pdf").name
            nome = f"testo_{versione}.txt" if ruolo == "prova" else f"testo_{ruolo}_{versione}.txt"
            testo = temporanea / nome
            info = esegui("pdfinfo", str(pdf))
            esegui("pdftotext", "-layout", str(pdf), str(testo))
            if not testo.read_text(encoding="utf-8").strip():
                raise ValueError(f"{pdf.name}: nessun testo estraibile")
            pagine = next((riga.split(":", 1)[1].strip() for riga in info.splitlines()
                           if riga.startswith("Pages:")), None)
            if pagine is None:
                raise ValueError(f"{pdf.name}: conteggio delle pagine assente")
            artefatti.extend(((pdf, tex.with_suffix(".pdf")), (testo, controlli / nome)))
            print(f"{pdf.name}: {pagine} {'pagina' if pagine == '1' else 'pagine'}")
        for file, destinazione in artefatti:
            os.replace(file, destinazione)


def genera_correttore(cartella, versione, classe, svolgimento=False, livelli=False):
    correttore.genera(cartella, versione, svolgimento, livelli, classe)
    ruoli = ("correttore", "svolgimento") if svolgimento else ("correttore",)
    calcoli.lint(cartella, versione, ruoli=ruoli)
    compila(cartella, versione, ruoli)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandi = parser.add_subparsers(dest="comando", required=True)
    for nome in ("prova", "correttore"):
        comando = comandi.add_parser(nome)
        comando.add_argument("cartella", type=Path)
        comando.add_argument("versione")
    comandi.choices["prova"].add_argument("--motore", choices=MOTORI, default="pdflatex")
    docente = comandi.choices["correttore"]
    docente.add_argument("--classe", choices=registro_evidenze.BERSAGLIO, required=True)
    docente.add_argument("--svolgimento", action="store_true")
    docente.add_argument("--livelli", action="store_true")
    a = parser.parse_args()
    try:
        if a.comando == "prova":
            compila(a.cartella, a.versione, ("prova",), a.motore)
        else:
            genera_correttore(a.cartella, a.versione, a.classe, a.svolgimento, a.livelli)
    except (OSError, ValueError, KeyError) as errore:
        parser.exit(1, f"Errore: {errore}\n")


if __name__ == "__main__":
    main()
