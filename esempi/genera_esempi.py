#!/usr/bin/env python3
"""Rigenera tutti gli esempi della skill eseguendo gli script reali (registro, progetto, fascicolo, importazione dei punteggi,
quiz) e compilando i sorgenti LaTeX. Da lanciare dalla radice del repository dopo ogni modifica alla skill:

    python3 esempi/genera_esempi.py

I sorgenti scritti a mano (testi delle prove, evidenze, correttori, dati degli alunni fittizi) restano nelle
cartelle; i file generati (registri, PDF, Excel, scansioni simulate, esiti dei controlli) si riscrivono.
Se cambiano template, comandi o formati della skill, aggiorna prima i sorgenti dell'esempio interessato e README.md.
Richiede: openpyxl, opencv-python-headless, numpy, Pillow, sympy, pdflatex, latexmk, pdftoppm, pdfinfo, pdftotext, Inkscape."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI / "generatori"))
from comune import COMMENTO, PY, RADICE, SCRIPTS, SKILL, prepara, script, verifica  # noqa: E402
import recupero_blocchi  # noqa: E402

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


def soluzione(c, sorgente, *opzioni):
    dati = json.loads((c / "progetto.json").read_text(encoding="utf-8"))
    contenuto = json.loads((QUI / "generatori" / sorgente).read_text(encoding="utf-8"))
    revisione = dati["versioni"]["A"]["approvazioni"]["registro"]["revisione"]
    (c / "correttori/soluzione_A.json").write_text(
        json.dumps({"revisione_registro": revisione, **contenuto}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    script("correttore.py", c, "A", *opzioni)


def es01():
    r, k = E1 / "registri", E1 / "controlli"
    for f in r.glob("*.xlsx"):
        f.unlink()
    for f in k.glob("*"):
        f.unlink()
    shutil.copy(r / "evidenze_A.json", r / "evidenze_A_FLAT.json")  # lo stesso contenuto in layout flat
    script("calcoli.py", "esegui", E1)  # calcoli/esito.txt e calcoli/risultati.json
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
    soluzione(E1, "soluzione_rette.json", "--svolgimento")
    progetto("copertura", E1, "A", out=k / "copertura_A.txt")
    for v in ("A", "B", "A_TEMPO"):
        script("compila.py", "prova", E1, v)
    script("calcoli.py", "ricette", E1, "A")  # controlli/ricette_A.txt: ricetta per ogni argomento delle evidenze
    script("compila.py", "correttore", E1, "A", "--classe", "medio", "--svolgimento")
    run(PY, QUI / "generatori/build_correzione.py")
    verifica(E1)


def es02():
    c = prepara("02_RECUPERO_RETTE", "prova")
    versione(c, "REC", 50)
    compila(c / "prove/prova_REC.tex")
    verifica(c)


def es03():
    c = prepara("03_VERIFICA_FISICA_URTI", "prova")
    versione(c, "A", 100, "Palatino")
    run("inkscape", "carrelli_A.svg", "--export-area-drawing", "--export-filename=carrelli_A.pdf",
        cwd=c / "calcoli/figure")
    script("calcoli.py", "esegui", c)
    (c / "registri/registro_A.xlsx").unlink(missing_ok=True)
    registro("write", c, "A", "--classe", "medio")
    registro("check", c, "A", "--classe", "medio", out=c / "controlli/check_A.txt")
    progetto("approva", c, "A", "registro")
    soluzione(c, "soluzione_urti.json", "--livelli")
    script("calcoli.py", "lint", c, "A")
    compila(c / "prove/prova_A.tex"); compila(c / "correttori/correttore_A.tex")
    script("calcoli.py", "costanti", out=c / "controlli/costanti.txt")  # fonte unica delle costanti
    verifica(c)


def es04():
    c = prepara("04_LABORATORIO_PENDOLO", "prova")
    versione(c, "A", 100, "Palatino")
    script("calcoli.py", "esegui", c)
    script("calcoli.py", "applica", c, "A"); script("calcoli.py", "lint", c, "A")
    compila(c / "prove/prova_A.tex"); compila(c / "correttori/correttore_A.tex")
    verifica(c)


def es_registro():
    """analisi-registro e recupero-personalizzato: CSV anonimo di 3A_MAT -> _registro/3A_MAT/ e una versione REC<n> per gruppo di argomenti in 16_RECUPERO_3A_MAT."""
    d = RADICE / "_registro/3A_MAT"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    shutil.copy(QUI / "generatori/testi_3A_MAT.json", d / "testi.json")  # testi scritti dall'LLM dal digest.json (qui scritti a mano)
    reg = lambda *a: script("registro_online.py", *a, "--radice", RADICE)
    reg("analizza", "3A_MAT", QUI / "generatori/registro_3A_MAT.csv", "--nome", "diseq_sistemi=Disequazioni e sistemi di disequazioni")
    reg("gruppi", "3A_MAT")
    reg("fonti", "3A_MAT")
    (d / ".gitignore").write_text(COMMENTO, encoding="utf-8")
    c = prepara("16_RECUPERO_3A_MAT", "prova", pulisci=("prove",))
    base = (E2 / "prove/prova_REC.tex").read_text(encoding="utf-8")
    testa, resto = base.split("\\begin{questions}")
    coda = resto.split("\\end{questions}")[1].split("\\grigliarecupero{")[0]
    for g in json.loads((d / "gruppi_recupero.json").read_text(encoding="utf-8")):
        v = g["versione"]
        blocchi = recupero_blocchi.esercizi(g["argomenti"])
        domande = "".join(f"\\question {e}\n" for _, es in blocchi for e in es)
        griglia = "".join(f"\\linearecupero{{{recupero_blocchi.BLOCCHI[a][0]}}}\n" for a, _ in blocchi)
        versione(c, v, recupero_blocchi.TOTALE)
        (c / f"prove/prova_{v}.tex").write_text(f"{testa}\\begin{{questions}}\n{domande}\\end{{questions}}{coda}\\grigliarecupero{{\n{griglia}}}\n\\end{{document}}\n", encoding="utf-8")
        compila(c / f"prove/prova_{v}.tex")
    script("calcoli.py", "esegui", c)
    verifica(c)


def es_rette_parametriche():
    from openpyxl import load_workbook

    c = prepara("17_RETTE_PARAMETRICHE", "prova", pulisci=("scalette", "prove", "registri",
                                                        "correttori", "calcoli", "controlli"))
    metadati = c / "progetto.json"
    dati = json.loads(metadati.read_text(encoding="utf-8"))
    dati["versioni"] = {}
    metadati.write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    opzioni = ("--classe", "medio", "--griglia", "nessuna", "--senza-supporti")
    for v, variante in (("A", ()), ("B", ("--standard", "A", "--seme", "12")),
                        ("A_TEMPO", ("--standard", "A", "--ridotta"))):
        script("rette.py", "proponi", c, v, *opzioni, *variante)
        script("rette.py", "genera", c, v, ok=(1,))  # manca l'approvazione della scaletta
        progetto("approva", c, v, "scaletta")
        script("rette.py", "genera", c, v)
        progetto("approva", c, v, "registro")

    script("rette.py", "correttore", c, "A", "--svolgimento")
    base = (c / "calcoli/risultati_A.json").read_bytes()
    for v in ("B", "A_TEMPO"):
        script("rette.py", "correttore", c, v)
    if base != (c / "calcoli/risultati_A.json").read_bytes() or base == (c / "calcoli/risultati_B.json").read_bytes():
        raise ValueError("I risultati A e B devono essere distinti e indipendenti.")

    # Modifica fittizia del docente, poi nuova approvazione e rigenerazione.
    registro_a = c / "registri/registro_A.xlsx"
    wb = load_workbook(registro_a)
    ws = wb.active
    colonne = {cella.value: cella.column for cella in ws[1]}
    ws.cell(2, colonne["Note utente"]).value = "Accettare anche la verifica in forma implicita."
    wb.save(registro_a)
    wb.close()
    script("rette.py", "correttore", c, "A", ok=(1,))
    progetto("approva", c, "A", "registro")
    script("rette.py", "correttore", c, "A", "--svolgimento")
    if "Accettare anche la verifica" not in (c / "controlli/testo_correttore_A.txt").read_text(encoding="utf-8"):
        raise ValueError("La nota approvata manca dal correttore rigenerato.")
    for v in ("B", "A_TEMPO"):
        progetto("approva", c, v, "registro")
        script("rette.py", "correttore", c, v)
    progetto("copertura", c, "A", out=c / "controlli/copertura_A.txt")
    verifica(c)


def altri():
    run(PY, QUI / "generatori/genera_esami.py")
    run(PY, QUI / "generatori/genera_quiz.py")
    run(PY, QUI / "generatori/genera_a3.py")
    run(PY, QUI / "generatori/genera_organizzazione.py")  # usa il registro e le correzioni di 01
    compila(RADICE / "_sintesi/sintesi_flusso.tex")
    compila(RADICE / "_sintesi/piano_carrucola.tex")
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
    for f in (es01, es02, es03, es04, es_registro, es_rette_parametriche, altri, copertura_comandi):
        f(); print(f.__name__, "ok")
    for p in QUI.rglob("*"):  # file ausiliari LaTeX e cache
        if p.suffix in (".aux", ".log", ".out", ".toc") or p.name == "__pycache__":
            shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink()
