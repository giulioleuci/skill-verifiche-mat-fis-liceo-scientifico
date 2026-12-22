#!/usr/bin/env python3
"""Importa punteggi anonimi del docente e produce le stesse statistiche di una correzione fatta dalla skill.

Uso: importa.py prova NN_NOME ID PUNTEGGI.ods (o XLSX) [--formato percentuali|punti]   registro in registri/registro_<ID>.ods; scrive statistiche/<ID>/ e,
                                                                              per alunno, correzioni/<ID>/ (privata)
     importa.py quiz NN_NOME PUNTEGGI.ods (o XLSX) [--chiavi quiz_chiavi.json] [--corretta 4 --non-data 1 --errata 0]
                                                                              scrive correzioni/ (risposte e risultati) e statistiche/
PUNTEGGI.ods (o XLSX): il file del docente, da tenere in consegne/ (con nomi o no: i nomi non vengono mai letti).

prova: PUNTEGGI.ods (o XLSX) ha le colonne del registro (ID evidenza in colonna A, riga 1 intestazioni), eventuali colonne
vuote, poi una colonna per alunno (intestazione libera o vuota) con la percentuale 0-100 o i punti di ogni evidenza.
Cella vuota = evidenza non assegnata a quell'alunno: esclusa dall'analisi, totale riportato sulle evidenze assegnate.
quiz: una riga per domanda (colonna A = numero), una colonna per alunno; una riga con A = "Variante" con il codice
della variante di ciascuno. Celle = lettera scelta (con --chiavi) oppure 1/0 (senza chiavi); vuoto = non data.
I nomi delle intestazioni non vengono mai scritti: gli alunni diventano A01, A02...
"""
import argparse
import csv
import json
from math import isfinite
import re
import sys
import tempfile
from pathlib import Path


import cartelle
import conversione_voto
import quiz
import registro_evidenze
import tabelle
import statistiche

SIGLA = re.compile(r"^[A-Za-z]{0,3}\d{1,3}$")


def alunni_colonne(ws, prima, righe):
    """Colonne (dopo `prima`) con almeno un valore nelle righe indicate; le intestazioni sospette si contano senza stamparle."""
    cols = [c for c in range(prima + 1, ws.max_column + 1) if any(ws.valore(r, c) not in (None, "") for r in righe)]
    nomi = sum(1 for c in cols if ws.valore(1, c) not in (None, "") and not SIGLA.match(str(ws.valore(1, c)).strip()))
    if nomi:
        print(f"Attenzione: {nomi} intestazioni sembrano nomi: ignorate, gli alunni sono rinominati A01, A02...", file=sys.stderr)
    return cols


def prova(registro, punteggi, dest, privata, formato=None):
    rows = registro_evidenze.read(registro)
    ids = {r["ID evidenza"]: r for r in rows}
    ncol = tabelle.apri(registro).attivo.max_column
    ws = tabelle.apri(punteggi).attivo
    riga = {}
    for r in range(2, ws.max_row + 1):
        id_ = ws.valore(r, 1)
        if id_ in ids:
            if id_ in riga:
                sys.exit(f"Riga {r}: evidenza {id_} duplicata")
            riga[id_] = r
    if len(riga) != len(ids):
        sys.exit(f"Evidenze del registro assenti nel file (colonna A): {', '.join(sorted(set(ids) - set(riga)))}")
    cols = alunni_colonne(ws, ncol, list(riga.values()))
    if not cols:
        sys.exit(f"Nessuna colonna alunno dopo la colonna {ncol} (ultima del registro)")
    val = {}
    for k, c in enumerate(cols, 1):
        for i, r in riga.items():
            v = ws.valore(r, c)
            if v is not None and (type(v) not in (int, float) or not isfinite(v) or v < 0):
                sys.exit(f"Cella {tabelle.colonna(c)}{r}: serve un numero finito ≥ 0")
            val[(f"A{k:02d}", i)] = v
    vuote = sum(v is None for v in val.values())
    if vuote:
        print(f"Attenzione: {vuote} celle vuote: evidenze non assegnate a quell'alunno, escluse dall'analisi.", file=sys.stderr)
    dati = [(i, v) for (_, i), v in val.items() if v is not None]
    pct_ok = all(v <= 100 for _, v in dati)
    pt_ok = all(v <= ids[i]["Max"] for i, v in dati)
    if formato is None:
        if pct_ok and pt_ok:
            sys.exit("Formato ambiguo (valori validi sia come percentuali sia come punti): indica --formato percentuali|punti")
        if not (pct_ok or pt_ok):
            sys.exit("Valori incompatibili sia con percentuali (≤ 100) sia con punti (≤ massimo dell'evidenza)")
        formato = "percentuali" if pct_ok else "punti"
    elif not (pct_ok if formato == "percentuali" else pt_ok):
        sys.exit(f"Valori fuori scala per --formato {formato}")
    punti = {a: {} for a, _ in val}
    for (a, i), v in val.items():
        if v is not None:  # vuota = evidenza non assegnata
            punti[a][i] = v / 100 * ids[i]["Max"] if formato == "percentuali" else v
    tab, tot = statistiche.prova(rows, punti)
    # le righe per alunno restano private (correzioni/): in statistiche/ solo la classe, un codice non rende anonimi i dati
    head, righe = tab["prerequisiti"]
    tab["prerequisiti"] = (head, [r for r in righe if r[0] == "Classe"])
    statistiche.scrivi(dest, tab, "Statistiche della prova importata")
    with open(Path(privata) / "prerequisiti_alunni.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([head[:-1]] + [r[:-1] for r in righe if r[0] != "Classe"])
    with open(Path(privata) / "punteggi_anonimi.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["alunno", "punti", "voto"])
        for a, t in zip(sorted(punti), tot):  # il registro somma sempre 1000
            w.writerow([a, round(t, 2), conversione_voto.voto(t)[0]])
    print(f"{len(punti)} alunni importati (formato {formato}). Statistiche in {dest}, punteggi e voti in {privata}")


def quiz_import(punteggi, dest, stat, chiavi, base):
    ws = tabelle.apri(punteggi).attivo
    varianti = [r for r in range(1, ws.max_row + 1) if quiz.s(ws.valore(r, 1)).lower() == "variante"]
    if len(varianti) > 1:
        sys.exit("Il file contiene più righe «Variante»")
    var = varianti[0] if varianti else None
    dom = {}
    for r in range(1, ws.max_row + 1):
        n = ws.valore(r, 1)
        if isinstance(n, (int, float)):
            if isinstance(n, bool) or not isfinite(n) or n < 1 or n != int(n) or int(n) in dom:
                sys.exit(f"Riga {r}: numero di domanda non valido o duplicato")
            dom[int(n)] = r
    if not dom:
        sys.exit("Nessuna riga di domanda (colonna A = numero della domanda)")
    if chiavi is not None and var is None:
        sys.exit("Con --chiavi serve una riga con A = «Variante»")
    cols = alunni_colonne(ws, 1, [1, *dom.values(), *varianti])
    if not cols:
        sys.exit("Nessuna colonna alunno dopo la colonna delle domande")
    con_chiavi = chiavi is not None
    if chiavi is None:  # chiavi sintetiche: 1 = alternativa A (corretta), 0 = B; i distrattori non sono disponibili
        if any(not isfinite(p) for p in base) or base[0] <= 0:
            sys.exit("Servono punteggi finiti e un punteggio positivo per la risposta corretta")
        chiavi = {"base": base, "pesi": None, "senza_distrattori": True, "varianti": [{"codice": "IMPR", "domande": [
            {"n": n, "foglio": f"D{n:02d}", "riga": 2, "alternative": ["corretta", "errata"],
             "corretta": "A", "punti": base, "ind": None} for n in dom]}]}
    wb = tabelle.Libro()
    out = wb.crea("Risposte", stile="intestazione")
    out.append(["ID", "Codice", *dom])
    for k, c in enumerate(cols, 1):
        cod = quiz.s(ws.valore(var, c)).upper() if con_chiavi else "IMPR"
        risposte = []
        for r in dom.values():
            v = ws.valore(r, c)
            if con_chiavi:
                risposte.append(quiz.s(v).upper())
            elif isinstance(v, bool) or v not in (None, "", 0, 1):
                sys.exit(f"Cella {tabelle.colonna(c)}{r}: senza chiavi servono 1, 0 o vuoto")
            else:
                risposte.append({1: "A", 0: "B"}.get(v, ""))
        out.append([f"A{k:02d}", cod, *risposte])
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        risposte = Path(tmp) / "risposte_studenti.ods"
        wb.salva(risposte)
        quiz.correggi(chiavi, risposte, dest, stat)
        risposte.replace(dest / risposte.name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("prova")
    a.add_argument("cartella"); a.add_argument("versione"); a.add_argument("punteggi")
    a.add_argument("--formato", choices=("percentuali", "punti"))
    b = s.add_parser("quiz")
    b.add_argument("cartella"); b.add_argument("punteggi"); b.add_argument("--chiavi")
    for k, d in (("corretta", 4), ("non-data", 1), ("errata", 0)):
        b.add_argument(f"--{k}", type=float, default=d)
    x = p.parse_args()
    if x.cmd == "prova":
        prova(cartelle.percorso(x.cartella, "registro", x.versione), x.punteggi, cartelle.percorso(x.cartella, "statistiche", x.versione, crea=True),
              cartelle.percorso(x.cartella, "correzioni", x.versione, crea=True), x.formato)
    else:
        quiz_import(x.punteggi, cartelle.percorso(x.cartella, "correzioni", crea=True), cartelle.percorso(x.cartella, "statistiche", crea=True),
                    json.loads(Path(x.chiavi).read_text(encoding="utf-8")) if x.chiavi else None, [x.corretta, x.non_data, x.errata])
