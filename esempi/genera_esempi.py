#!/usr/bin/env python3
"""Rigenera tutti gli esempi della skill eseguendo gli script reali (registro, progetto, correzione, fascicolo,
quiz) e compilando i sorgenti LaTeX. Da lanciare dalla radice del repository dopo ogni modifica alla skill:

    python3 esempi/genera_esempi.py

I sorgenti scritti a mano (testi delle prove, evidenze, correttori, dati degli alunni fittizi) restano nelle
cartelle; i file generati (registri, PDF, Excel, scansioni simulate, esiti dei controlli) si riscrivono.
Se cambiano template, comandi o formati della skill, aggiorna prima i sorgenti dell'esempio interessato e README.md.
Richiede: openpyxl, opencv-python-headless, numpy, Pillow, sympy, pdflatex, pdftoppm, pdfinfo."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI / "generatori"))
from comune import PY, RADICE, SCRIPTS, SKILL, prepara, script, verifica  # noqa: E402

E1, E2, E3, E4 = (RADICE / n for n in ("01_VERIFICA_RETTE", "02_RECUPERO_RETTE", "03_VERIFICA_FISICA_URTI", "04_LABORATORIO_PENDOLO"))


def run(*a, cwd=None, out=None, ok=(0,)):
    r = subprocess.run([str(x) for x in a], cwd=cwd, capture_output=True, text=True)
    if r.returncode not in ok:
        sys.exit(f"ERRORE: {' '.join(map(str, a))}\n{r.stdout[-800:]}{r.stderr[-1500:]}")
    if out:
        Path(out).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def compila(tex):
    """Due passate di pdflatex; pulizia dei file ausiliari."""
    tex = Path(tex)
    for _ in range(2):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=tex.parent, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"ERRORE LaTeX in {tex}\n{r.stdout[-1500:]}")
    for e in ("aux", "log", "out", "toc"):
        tex.with_suffix(f".{e}").unlink(missing_ok=True)


def registro(*args, out=None):
    return script("registro_xlsx.py", *args, out=out)


def progetto(*args, out=None, ok=(0,)):
    return script("progetto.py", *args, out=out, ok=ok)


def versione(c, v, durata=100, font="Palatino", standard=None, fase="nuova"):
    """Registra la versione in progetto.json (una volta: se c'e' gia' non tocca fase e approvazioni)."""
    if v not in json.loads((c / "progetto.json").read_text(encoding="utf-8")).get("versioni", {}):
        progetto("versione", c, v, "--durata", durata, "--font", font, "--fase", fase, *(["--standard", standard] if standard else []))


def nota(xlsx):
    """Modifica del docente: nota utente su E05 (in un file xlsx, come farebbe il docente in Excel)."""
    from openpyxl import load_workbook
    wb = load_workbook(xlsx); ws = wb.active
    col = {c.value: c.column for c in ws[1]}
    for riga in range(2, ws.max_row + 1):
        if ws.cell(riga, 1).value == "E05":
            ws.cell(riga, col["Note utente"]).value = "Ammesso anche il risultato approssimato 5,06 se compare la forma esatta."
    wb.save(xlsx)


def es01():
    r, k = E1 / "registri", E1 / "controlli"
    for f in r.glob("*.xlsx"):
        f.unlink()
    for f in k.glob("*"):
        f.unlink()
    shutil.copy(r / "evidenze_A.json", r / "evidenze_A_FLAT.json")  # lo stesso contenuto in layout flat
    run(PY, E1 / "calcoli/verifica_calcoli.py", out=E1 / "calcoli/esito.txt")
    # versione A: prima revisione (A_REV1), poi modifica del docente (nota + massimi) con `update`
    registro("write", E1, "A_REV1", "--classe", "medio")
    shutil.copy(r / "registro_A_REV1.xlsx", r / "registro_A.xlsx")
    nota(r / "registro_A.xlsx")
    registro("update", E1, "A", "--classe", "medio", out=k / "update_A.txt")
    registro("write", E1, "B", "--classe", "medio")
    registro("write", E1, "A_TEMPO", "--classe", "medio")
    registro("write", E1, "A_FLAT", "--classe", "medio", "--layout", "flat")  # solo su richiesta del docente
    nota(r / "registro_A_FLAT.xlsx")
    for v in ("A", "B", "A_TEMPO", "A_FLAT"):
        registro("check", E1, v, "--classe", "medio", out=k / f"check_{v}.txt")
    # stato prima dell'approvazione, approvazioni nell'ordine standard -> derivate, stato finale
    progetto("stato", E1, out=k / "stato_prima.txt")
    for v in ("A", "B", "A_TEMPO"):
        for d in ("scaletta", "registro"):
            progetto("approva", E1, v, d, out=k / "approvazioni.txt" if (v, d) == ("A", "scaletta") else None)
    progetto("stato", E1, out=k / "stato.txt")
    progetto("confronta", E1, "A_REV1", "A", out=k / "confronta_A_REV1_A.txt")
    progetto("confronta", E1, "A", "A_TEMPO", out=k / "confronta_A_A_TEMPO.txt")  # legge registri/derivazioni_A_TEMPO.json
    progetto("confronta", E1, "A", "A_FLAT", out=k / "confronta_A_A_FLAT.txt")  # legge entrambi i layout
    progetto("copertura", E1, "A", out=k / "copertura_A.txt")
    for t in sorted((E1 / "prove").glob("*.tex")):
        if t.stem == "prova_A_DSA":  # font non installato: solo sorgente (vedi LIMITI.md)
            continue
        compila(t)
    compila(E1 / "correttori/correttore_A.tex")
    compila(E1 / "correttori/svolgimento_A.tex")
    run("pdftotext", "-layout", E1 / "prove/prova_A.pdf", k / "testo_A.txt")
    run(PY, QUI / "generatori/build_correzione.py")
    verifica_riepiloghi()
    verifica(E1)


def verifica_riepiloghi():
    """Confronta i voti scritti nei riepiloghi (valori, nessuna formula) con correzione.voto()."""
    import correzione as C
    from openpyxl import load_workbook
    for v in ("A", "B"):
        d = E1 / "correzioni" / v
        ws = load_workbook(d / "riepilogo_voti.xlsx")["Voti"]
        atteso = {c["nome"]: c["voto"][0] for c in C.calcola(E1 / "registri" / f"registro_{v}.xlsx", d / "correzioni.json")[2]}
        cv = [c.value for c in ws[4]].index("Voto") + 1
        trovati = {ws.cell(r, 1).value: ws.cell(r, cv).value for r in range(5, 5 + len(atteso))}
        assert trovati == atteso, (v, trovati, atteso)


def es02():
    c = prepara("02_RECUPERO_RETTE", "prova")
    versione(c, "REC", 50)
    compila(c / "prove/prova_REC.tex")
    verifica(c)


def es03():
    c = prepara("03_VERIFICA_FISICA_URTI", "prova")
    versione(c, "A", 100, "Palatino")
    run(PY, c / "calcoli/verifica_calcoli.py", out=c / "calcoli/esito.txt")
    (c / "registri/registro_A.xlsx").unlink(missing_ok=True)
    registro("write", c, "A", "--classe", "medio")
    registro("check", c, "A", "--classe", "medio", out=c / "controlli/check_A.txt")
    compila(c / "prove/prova_A.tex"); compila(c / "correttori/correttore_A.tex")
    verifica(c)


def es04():
    c = prepara("04_LABORATORIO_PENDOLO", "prova")
    versione(c, "A", 100, "Palatino")
    run(PY, c / "calcoli/analisi_pendolo.py", out=c / "calcoli/esito.txt")
    compila(c / "prove/prova_A.tex"); compila(c / "correttori/correttore_A.tex")
    verifica(c)


def altri():
    run(PY, QUI / "generatori/genera_esami.py")
    run(PY, QUI / "generatori/genera_quiz.py")
    run(PY, QUI / "generatori/genera_a3.py")
    run(PY, QUI / "generatori/genera_organizzazione.py")  # usa il registro e le correzioni di 01
    compila(RADICE / "_sintesi/sintesi_flusso.tex")
    for c in sorted(RADICE.glob("[0-9][0-9]_*")):
        verifica(c)
    print("schema delle cartelle: ok")


def copertura_comandi():
    """Ogni comando della tabella di SKILL.md deve comparire nella tabella di copertura di esempi/README.md."""
    comandi = set()
    for riga in (SKILL / "SKILL.md").read_text(encoding="utf-8").splitlines():
        if riga.startswith("| `"):
            comandi |= set(re.findall(r"`([a-z-]+)`", riga.split("|")[1]))
    readme = (QUI / "README.md").read_text(encoding="utf-8")
    mancanti = sorted(c for c in comandi if f"`{c}`" not in readme)
    if mancanti:
        sys.exit(f"Comandi di SKILL.md senza esempio in esempi/README.md: {', '.join(mancanti)}.\n"
                 "Aggiungi un esempio (cartella, sorgenti, riga nella tabella) e rilancia.")
    print(f"copertura comandi: ok ({len(comandi)} comandi)")


if __name__ == "__main__":
    for f in (es01, es02, es03, es04, altri, copertura_comandi):
        f(); print(f.__name__, "ok")
    for p in QUI.rglob("*"):  # file ausiliari LaTeX e cache
        if p.suffix in (".aux", ".log", ".out", ".toc") or p.name == "__pycache__":
            shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink()
