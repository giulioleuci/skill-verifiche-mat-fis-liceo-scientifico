#!/usr/bin/env python3
"""Rigenera i tre esempi della skill eseguendo gli script reali (brief, scaletta, approvazioni, registro, calcoli,
compilazione). Dalla radice del repository:

    python3 esempi/genera_esempi.py

I sorgenti scritti a mano (scalette, corpo delle prove, evidenze, soluzioni, script dei calcoli) stanno in
`esempi/sorgenti/NN_NOME/`; `esempi/radice/` è interamente generata (si cancella e si riscrive).
Richiede: odfpy, numpy, sympy, pdflatex, latexmk, pdfinfo, pdftotext e i pacchetti LaTeX della skill."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
SORGENTI = QUI / "sorgenti"
RADICE = QUI / "radice"
SKILL = QUI.parent / "verifiche-mat-fis"
SCRIPTS = SKILL / "scripts"
PY = sys.executable


def script(nome, *a, out=None, ok=(0,)):
    """Esegue uno script della skill; `out` salva stdout e stderr."""
    r = subprocess.run([PY, str(SCRIPTS / nome), *map(str, a)], capture_output=True, text=True)
    if r.returncode not in ok:
        sys.exit(f"ERRORE {nome} {' '.join(map(str, a))}\n{r.stdout[-1500:]}{r.stderr[-2500:]}")
    if out:
        Path(out).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def progetto(*a, **k):
    return script("progetto.py", *a, **k)


def nuova(sorg):
    """Crea la cartella con lo schema della skill e ne ritorna il percorso."""
    shutil.rmtree(RADICE / sorg, ignore_errors=True)
    r = script("cartelle.py", "nuova", sorg.split("_", 1)[1], "--tipo", "prova", "--radice", RADICE)
    return Path(r.stdout.strip().splitlines()[-1]).rename(RADICE / sorg)  # una sola cartella rigenerata tiene il suo numero


def copia(sorgente, destinazione):
    destinazione.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(sorgente, destinazione)


MACRO_GRIGLIA = {"competenze": "grigliacompetenze", "esame_matematica": "grigliaesamematematica",
                 "esame_fisica": "grigliaesamefisica", "esame_mista": "grigliaesamemista", "laboratorio": "griglialaboratorio"}


def prova_da_modello(corpo, supporti=None, preambolo="", griglia="competenze"):
    """Prova dal modello canonico: consegne al posto del segnaposto, supporti confermati dopo l'unico \\vfill,
    griglia in calce scelta nel brief (macro del modello)."""
    t = (SKILL / "assets/modello_verifica.tex").read_text(encoding="utf-8")
    t = re.sub(r"% Inserire qui le consegne concordate[^\n]*\n", lambda _: corpo.strip() + "\n", t)
    t = re.sub(r"% Inserire qui \\supportiprova.*?% Identificativi studente su riga aperta\.\n",
               lambda _: (supporti.strip() + "\n\n" if supporti else ""), t, flags=re.S)
    t = re.sub(r"\n% Griglie disponibili[^\n]*\n% Sostituire o omettere[^\n]*\n\\grigliacompetenze\n", f"\n\\\\{MACRO_GRIGLIA[griglia]}\n", t)
    if preambolo:
        t = t.replace("\\begin{document}", preambolo.strip() + "\n\n\\begin{document}", 1)
    return t


def brief(c, **valori):
    """Brief della prova: decisioni pendenti (exit 3), risposte del docente, nessuna decisione pendente."""
    k = c / "controlli"
    progetto("brief", "nuova", c)
    progetto("brief", "verifica", c, ok=(3,))  # decisioni pendenti: l'agente le pone al docente in un turno (non salvate: citano le prove adattate)
    progetto("brief", "imposta", c, *(f"{a}={b}" for a, b in valori.items()))
    progetto("brief", "verifica", c, out=k / "brief_verifica.json")


def scaletta_e_prova(c, nome, durata, conferma, corpo, supporti=None, preambolo="", griglia="competenze"):
    """Scaletta controllata e approvata, poi prova dal modello, traccia e PDF."""
    k = c / "controlli"
    progetto("versione", c, "A", "--durata", durata, "--font", "Palatino")
    copia(SORGENTI / nome / "scaletta_A.md", c / "scalette/scaletta_A.md")
    progetto("scaletta", "verifica", c, "A", out=k / "scaletta_verifica_A.json")
    progetto("tempi", c, "A", out=k / "tempi_A.json")
    progetto("approva", c, "A", "scaletta", "--conferma", conferma)
    progetto("scaletta", "scheletro", c, "A")
    (c / "prove/prova_A.tex").write_text(prova_da_modello(corpo, supporti, preambolo, griglia), encoding="utf-8")
    progetto("traccia", c, "A")
    script("compila.py", "prova", c, "A")


def registro_approvato(c, sorg, classe, conferma, *opzioni):
    """Evidenze del docente -> registro ODS, controllo, approvazione."""
    copia(SORGENTI / sorg / "evidenze_A.json", c / "registri/evidenze_A.json")
    script("registro_evidenze.py", "write", c, "A", "--classe", classe, *opzioni)
    script("registro_evidenze.py", "check", c, "A", "--classe", classe, *opzioni, out=c / "controlli/check_A.txt")
    progetto("approva", c, "A", "registro", "--classe", classe, "--conferma", conferma)


def correttore(c, sorg, classe, *opzioni):
    """soluzione_A.json con la revisione approvata del registro, poi correttore compilato."""
    contenuto = json.loads((SORGENTI / sorg / "soluzione_A.json").read_text(encoding="utf-8"))
    revisione = json.loads((c / "approvazioni.json").read_text(encoding="utf-8"))["A"]["registro"]["revisione"]
    (c / "correttori/soluzione_A.json").write_text(
        json.dumps({"revisione_registro": revisione, **contenuto}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    script("compila.py", "correttore", c, "A", "--classe", classe, *opzioni)


def chiudi(c):
    progetto("stato", c, out=c / "controlli/stato.txt")
    script("cartelle.py", "verifica", c)


def esempio(sorg, durata, classe, griglia="competenze", opzioni=(), **valori):
    """Un esempio completo; `supporti_A.tex` e `preambolo_A.tex` si usano se esistono fra i sorgenti."""
    c, src = nuova(sorg), SORGENTI / sorg
    leggi = lambda nome: (src / nome).read_text(encoding="utf-8") if (src / nome).is_file() else ""
    brief(c, livello_classe=classe, durata_minuti=durata, griglia=griglia, prove_adattate="no", modalita_registro="autonomia", **valori)
    copia(src / "calcoli/verifica_calcoli_A.py", c / "calcoli/verifica_calcoli_A.py")
    script("calcoli.py", "esegui", c, "verifica_calcoli_A.py")
    scaletta_e_prova(c, sorg, durata, "Approvata dal docente (esempio)", leggi("corpo_prova_A.tex"),
                     leggi("supporti_A.tex"), leggi("preambolo_A.tex"), griglia)
    registro_approvato(c, sorg, classe, "Approvato dal docente (esempio)", *opzioni)
    correttore(c, sorg, classe)
    chiudi(c)


ESEMPI = {
    "01": lambda: esempio(  # fisica, terza: moto parabolico, moto circolare uniforme, composizione di velocità
        "01_CINEMATICA_2D", 100, "medio", anno_classe=3,
        programma_svolto="Vettori, moto parabolico, moto circolare uniforme e composizione delle velocità",
        argomenti="moto_parabolico, moto_circolare_uniforme, relativita_galileiana",
        struttura="Tre esercizi: un problema in 4 punti, uno in 3 punti, uno in 2 punti"),
    "02": lambda: esempio(  # prova mista di quinta (griglia d'esame ANA/SVI/DAT/ARG): un problema e tre quesiti in 120 minuti
        "02_ESAME_MISTA_MAT", 120, "alto", "esame_mista", ("--griglia", "mista"), anno_classe=5,
        programma_svolto="Equazioni differenziali, studio di funzione, volumi dei solidi, induzione elettromagnetica, circuiti RL, distribuzioni di probabilità",
        argomenti="eq_diff, studio_funzione, autoinduzione_energia, lab5_analisi_dati, volumi_solidi, induzione_elettromagnetica, var_casuali_discrete",
        struttura="Un problema in 4 punti e tre quesiti, senza scelte"),
    "03": lambda: esempio(  # laboratorio di prima: pendolo semplice, relazione su dati misurati (griglia DOC/ANL/RAP/ARG/COM)
        "03_LABORATORIO_PENDOLO", 100, "medio", "laboratorio", ("--griglia", "laboratorio"), anno_classe=1,
        programma_svolto="Misure ripetute, semidispersione, misure indirette e propagazione, tabelle e grafici con barre di errore, compatibilità",
        argomenti="lab1_pendolo_g, lab1_misure_ripetute, lab1_misure_indirette, lab1_tabelle_grafici, lab1_compatibilita",
        struttura="Due esercizi di laboratorio: misure ripetute di T10 e retta T^2-L"),
}


if __name__ == "__main__":
    scelti = sys.argv[1:] or list(ESEMPI)
    if not sys.argv[1:]:
        shutil.rmtree(RADICE, ignore_errors=True)
    RADICE.mkdir(exist_ok=True)
    for numero, funzione in ESEMPI.items():
        if numero in scelti:
            funzione()
            print(numero, "ok")
    for p in QUI.rglob("*"):  # cache Python e file ausiliari LaTeX
        if p.name == "__pycache__":
            shutil.rmtree(p, ignore_errors=True)
        elif p.suffix in (".aux", ".log", ".out", ".toc", ".fls", ".fdb_latexmk"):
            p.unlink()
