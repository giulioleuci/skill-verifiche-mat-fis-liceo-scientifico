#!/usr/bin/env python3
"""Organizzazione della radice: domande del quiz, importazione di punteggi anonimi, statistiche, storico, report di classe
e banca delle domande (cartelle 11-15 di esempi/radice, più `_storico`, `_banca`). Alunni fittizi e anonimi.
Eseguito da genera_esempi.py dopo 01_VERIFICA_RETTE, di cui usa il registro e le statistiche."""
import json
import random
import shutil
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import approva_domande, QUI, RADICE, prepara, script, verifica  # noqa: E402
import domande_cinematica  # noqa: E402

E1 = RADICE / "01_VERIFICA_RETTE"
TUTTO = ("domande", "varianti", "stampa", "consegne", "correzioni", "statistiche", "controlli")
IMPORTATO = ("domande", "consegne", "correzioni", "statistiche", "controlli")


def main():
    for x in ("_storico", "_banca"):
        shutil.rmtree(RADICE / x, ignore_errors=True)
    rng = random.Random(8)
    # 01 prova scritta: le statistiche anonime vengono da `importa-punteggi` sui punteggi del docente (statistiche/A e statistiche/B)
    # 11 quiz: intervista (qui il sorgente JSON) -> domande.xlsx controllato -> varianti -> punteggi importati
    q = prepara("11_QUIZ_CINEMATICA", "quiz", pulisci=TUTTO)
    shutil.copy(QUI / "scaletta_quiz_cinematica.md", q / "controlli/scaletta_domande.md")  # scaletta concordata
    domande_cinematica.scrivi(q)  # risposte e distrattori calcolati da calc_varianti; controlli/distrattori.txt spiega ogni errore
    script("domande_xlsx.py", "write", q, q / "domande/domande_cinematica.json", out=q / "controlli/controllo_domande.txt")
    approva_domande(q)  # il docente approva il contenuto mostrato
    script("quiz.py", "genera", q, "--varianti", 3)
    ch = json.loads((q / "varianti/quiz_chiavi.json").read_text(encoding="utf-8"))["varianti"]
    # 12 quiz già corretto dal docente: lettere + riga «Variante», una colonna per alunno (anonimo)
    q4 = prepara("12_QUIZ_CINEMATICA_IMPORTATO", "quiz", importata=True, pulisci=IMPORTATO)
    wb = Workbook(); ws = wb.active
    alunni = [(ch[i % 3], rng.random() * 0.5 + 0.4) for i in range(24)]
    ws.append(["Domanda"] + [None] * len(alunni))
    ws.append(["Variante"] + [v["codice"] for v, _ in alunni])
    for n in range(len(ch[0]["domande"])):
        ws.append([n + 1] + [(v["domande"][n]["corretta"] if rng.random() < abil - 0.1 * n / 6 else rng.choice("ABCD")) if rng.random() > 0.05 else None
                             for v, abil in alunni])
    wb.save(q4 / "consegne/punteggi_quiz.xlsx")
    script("importa.py", "quiz", q4, q4 / "consegne/punteggi_quiz.xlsx", "--chiavi", q / "varianti/quiz_chiavi.json")
    # 13 quiz con solo esiti 1/0 (nessuna chiave): niente distrattori
    q5 = prepara("13_QUIZ_ESITI_IMPORTATO", "quiz", importata=True, pulisci=IMPORTATO)
    wb = Workbook(); ws = wb.active
    ws.append(["Domanda", "x", "y", "z", "w", "v", "S06"])  # S06 ha consegnato in bianco
    ws.append(["Variante", "A", "B", "A", "B", "A", "B"])
    for n in range(1, 7):
        ws.append([n] + [int(rng.random() < 0.7) if rng.random() > 0.1 else None for _ in range(5)])
    wb.save(q5 / "consegne/esiti.xlsx")
    script("importa.py", "quiz", q5, q5 / "consegne/esiti.xlsx")
    # 14 prova scritta corretta a mano: colonne del registro, colonna vuota, una colonna per alunno (senza nomi, intestazione vuota o sigla)
    p3 = prepara("14_VERIFICA_RETTE_IMPORTATA", "prova", importata=True, pulisci=("registri", "consegne", "correzioni", "statistiche", "controlli"))
    shutil.copy(E1 / "registri/registro_A.xlsx", p3 / "registri/registro_A.xlsx")
    reg = load_workbook(E1 / "registri/registro_A.xlsx"); w = reg.active
    ncol = w.max_column
    w.insert_cols(ncol + 1)  # colonna vuota di separazione
    for k in range(18):
        for r in range(2, w.max_row + 1):
            if w.cell(r, 1).value:
                w.cell(r, ncol + 2 + k, rng.choice([100, 100, 100, 75, 50, 20, 10, 0]) if k % 5 else rng.choice([100, 100, 75]))
        w.cell(1, ncol + 2 + k, f"S{k + 1:02d}" if k % 2 else None)
    (p3 / "consegne/A").mkdir()
    reg.save(p3 / "consegne/A/punteggi_prova.xlsx")
    script("importa.py", "prova", p3, "A", p3 / "consegne/A/punteggi_prova.xlsx")
    # chiusura: storico, report, banca
    for c in (E1, q4, p3):
        script("statistiche.py", "chiudi", c, out=c / "controlli/chiusura.txt")
        script("statistiche.py", "report", c)
    shutil.copy(q / "domande/domande.xlsx", q4 / "domande/domande.xlsx")  # il docente fornisce anche le domande: servono alla banca
    script("banca.py", "aggiungi", q4)
    script("banca.py", "aggiungi", RADICE / "08_QUIZ_MATEMATICA_SCANSIONI")  # conserva anche l'alternativa fissa della D04
    q6 = prepara("15_QUIZ_DALLA_BANCA", "quiz", pulisci=TUTTO)
    script("banca.py", "componi", q6, "--indicatore", "SVI", "--n", 2)
    approva_domande(q6)
    (RADICE / "_sintesi/elenco_cartelle.json").write_text(script("cartelle.py", "elenco", "--radice", RADICE).stdout + "\n", encoding="utf-8")
    script("progetto.py", "stato", q, out=q / "controlli/stato.txt")
    for c in (q, q4, q5, p3, q6):
        verifica(c)
    print("organizzazione ok:", len(list(RADICE.glob("[0-9][0-9]_*"))), "cartelle")


if __name__ == "__main__":
    main()
