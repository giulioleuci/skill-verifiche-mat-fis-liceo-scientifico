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


def nuova(nome):
    """Crea la cartella NN_NOME successiva con lo schema della skill e ne ritorna il percorso."""
    for vecchia in RADICE.glob(f"[0-9][0-9]_{nome}"):  # rigenera una sola cartella senza spostare la numerazione
        shutil.rmtree(vecchia)
    r = script("cartelle.py", "nuova", nome, "--tipo", "prova", "--radice", RADICE)
    return Path(r.stdout.strip().splitlines()[-1])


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


def es01(sorg="01_CINEMATICA_2D"):
    """Fisica, terza: cinematica bidimensionale (moto parabolico, moto circolare uniforme, composizione di velocità)."""
    c = nuova("CINEMATICA_2D")
    brief(c, livello_classe="medio", anno_classe=3, durata_minuti=100,
          programma_svolto="Vettori, cinematica unidimensionale, moto parabolico e moti circolari",
          argomenti="moto_parabolico, moti_circolari, vettori_cinematica_1d",
          struttura="Tre esercizi: un problema in 4 punti, uno in 3 punti, uno in 2 punti", griglia="competenze", prove_adattate="no")
    copia(SORGENTI / sorg / "calcoli/verifica_calcoli_A.py", c / "calcoli/verifica_calcoli_A.py")
    script("calcoli.py", "esegui", c, "verifica_calcoli_A.py")
    scaletta_e_prova(c, sorg, 100, "Approvata dal docente (esempio)",
                     (SORGENTI / sorg / "corpo_prova_A.tex").read_text(encoding="utf-8"),
                     (SORGENTI / sorg / "supporti_A.tex").read_text(encoding="utf-8"))
    registro_approvato(c, sorg, "medio", "Approvato dal docente (esempio)")
    correttore(c, sorg, "medio")
    chiudi(c)


def es02(sorg="02_ESAME_MISTA_MAT"):
    """Prova mista di quinta (griglia d'esame ANA/SVI/DAT/ARG): un problema e tre quesiti in 120 minuti."""
    c = nuova("ESAME_MISTA_MAT")
    src = SORGENTI / sorg
    brief(c, livello_classe="alto", anno_classe=5, durata_minuti=120,
          programma_svolto="Equazioni differenziali, studio di funzione, volumi dei solidi, induzione elettromagnetica, circuiti RL, distribuzioni di probabilità",
          argomenti="eq_diff, studio_funzione, autoinduzione_energia, lab5_analisi_dati, volumi_solidi, induzione_elettromagnetica, distribuzioni_notevoli",
          struttura="Un problema in 4 punti e tre quesiti, senza scelte", griglia="esame_mista", prove_adattate="no")
    copia(src / "calcoli/verifica_calcoli_A.py", c / "calcoli/verifica_calcoli_A.py")
    script("calcoli.py", "esegui", c, "verifica_calcoli_A.py")
    scaletta_e_prova(c, sorg, 120, "Approvata dal docente (esempio)", (src / "corpo_prova_A.tex").read_text(encoding="utf-8"),
                     preambolo=(src / "preambolo_A.tex").read_text(encoding="utf-8"), griglia="esame_mista")
    registro_approvato(c, sorg, "alto", "Approvato dal docente (esempio)", "--griglia", "mista")
    correttore(c, sorg, "alto")
    chiudi(c)


def es03(sorg="03_LABORATORIO_PENDOLO"):
    """Laboratorio di prima: pendolo semplice, relazione su dati misurati (griglia DOC/ANL/RAP/ARG/COM)."""
    c = nuova("LABORATORIO_PENDOLO")
    src = SORGENTI / sorg
    brief(c, livello_classe="medio", anno_classe=1, durata_minuti=100,
          programma_svolto="Misure ripetute, semidispersione, misure indirette e propagazione, tabelle e grafici con barre di errore, compatibilità",
          argomenti="lab1_pendolo_g, lab1_misure_ripetute, lab1_misure_indirette, lab1_tabelle_grafici, lab1_compatibilita",
          struttura="Due esercizi di laboratorio: misure ripetute di T10 e retta T^2-L", griglia="laboratorio", prove_adattate="no")
    copia(src / "calcoli/verifica_calcoli_A.py", c / "calcoli/verifica_calcoli_A.py")
    script("calcoli.py", "esegui", c, "verifica_calcoli_A.py")
    scaletta_e_prova(c, sorg, 100, "Approvata dal docente (esempio)", (src / "corpo_prova_A.tex").read_text(encoding="utf-8"),
                     (src / "supporti_A.tex").read_text(encoding="utf-8"), griglia="laboratorio")
    registro_approvato(c, sorg, "medio", "Approvato dal docente (esempio)", "--griglia", "laboratorio")
    correttore(c, sorg, "medio")
    chiudi(c)


if __name__ == "__main__":
    scelti = sys.argv[1:] or ["01", "02", "03"]
    if not sys.argv[1:]:
        shutil.rmtree(RADICE, ignore_errors=True)
    RADICE.mkdir(exist_ok=True)
    for numero, funzione in (("01", es01), ("02", es02), ("03", es03)):
        if numero in scelti:
            funzione()
            print(numero, "ok")
    for p in QUI.rglob("*"):  # cache Python e file ausiliari LaTeX
        if p.name == "__pycache__":
            shutil.rmtree(p, ignore_errors=True)
        elif p.suffix in (".aux", ".log", ".out", ".toc", ".fls", ".fdb_latexmk"):
            p.unlink()
