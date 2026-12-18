#!/usr/bin/env python3
"""Banca delle domande dei quiz, con la difficolta' misurata sulle classi.

Uso: banca.py aggiungi NN_QUIZ      domande/domande.xlsx + statistiche/statistiche_distrattori.csv -> _banca/banca.xlsx (nella radice)
     banca.py componi NN_QUIZ [--argomento A] [--indicatore ANA] [--difficolta 0.3-0.7] [--n 10]   scrive NN_QUIZ/domande/domande.xlsx
Difficolta' = 1 - quota di risposte corrette; con piu' quiz e' la media pesata sugli alunni. Domande mai somministrate: nessun dato.
"""
import argparse
import csv
import json
import random
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment

import cartelle
import domande_xlsx
import quiz

HEAD = ["Testo della domanda", "Risposta corretta", "Alternative errate", "Numero Colonne Alternative", "Indicatore", "Argomento",
        "Difficoltà", "Alunni", "Quiz", "Dati della versione"]


def leggi(banca):
    return [list(r) for r in load_workbook(banca).active.iter_rows(min_row=2, max_col=len(HEAD), values_only=True)] if banca.exists() else []


def verifica_argomenti(righe, nomi):
    for r in righe:
        if not r[5]:
            continue
        salvato = json.loads(r[9] or "{}").get("nome_argomento")
        if r[5] not in nomi or (salvato and salvato != nomi[r[5]]):
            sys.exit(f"Argomento della banca assente o ambiguo: {r[5]}")


def aggiungi(quiz_dir):
    q = Path(quiz_dir).resolve()
    radice = q.parent
    dif = {}  # (foglio, riga) -> (alunni, % corrette)
    f = cartelle.percorso(q, "statistiche") / "statistiche_distrattori.csv"
    if f.exists():
        tot = {}
        for r in csv.DictReader(f.read_text(encoding="utf-8").splitlines()):
            k = (r["Foglio"], int(r["Riga Excel"]))
            tot[k] = tot.get(k, 0) + int(r["Scelte"])
            if r["Corretta"] == "sì":
                dif[k] = [0, int(r["Scelte"])]
        for k, v in dif.items():
            v[0] = tot[k]
    banca = Path(radice) / "_banca" / "banca.xlsx"
    righe = {(r[0], r[1]): r for r in leggi(banca)}
    if any(q.name in (r[8] or "").split(", ") for r in righe.values()):
        sys.exit(f"{q.name} è già nella banca: aggiungerlo di nuovo conterebbe due volte gli stessi alunni")
    nomi = cartelle.nomi_file(cartelle.percorso(q, "domande"))
    for foglio, qs in quiz.leggi_domande(cartelle.percorso(q, "domande")).items():
        for d in qs:
            n, ok = dif.get((foglio, d["riga"]), (0, 0))
            vecchia = righe.get((d["testo"], d["corretta"]))
            n0, k0 = (vecchia[7], vecchia[7] * (1 - vecchia[6])) if vecchia and vecchia[7] else (0, 0)
            if vecchia and vecchia[9]:
                k0 = json.loads(vecchia[9])["corrette"]
            alunni = n0 + n
            dati = {"errate": d["errate"], "corrette": k0 + ok}
            if d["arg"]:
                if d["arg"] not in nomi:
                    sys.exit(f"Argomento sconosciuto: {d['arg']}")
                dati["nome_argomento"] = nomi[d["arg"]]
                if any(r[5] and r[5] != d["arg"] and json.loads(r[9] or "{}").get("nome_argomento") == nomi[d["arg"]]
                       for r in righe.values()):
                    sys.exit(f"Nome ambiguo nella banca: {nomi[d['arg']]}")
                verifica_argomenti((r for r in righe.values() if r[5] == d["arg"]), nomi)
            if vecchia and vecchia[5] != (d["arg"] or None):
                sys.exit("Stessa domanda con argomenti diversi")
            if any(p is not None for p in d["punti"]):
                dati["punti"] = d["punti"]
            if d["fisse"] is not None:
                dati.update(ordine=d["ordine"], fisse=d["fisse"])
            righe[(d["testo"], d["corretta"])] = [d["testo"], d["corretta"], "\n".join(d["errate"]), d["colonne"], d["ind"], d["arg"] or None,
                                                  round(1 - (k0 + ok) / alunni, 2) if alunni else None, alunni,
                                                  ", ".join(sorted({*((vecchia[8] or "").split(", ") if vecchia else []), q.name} - {""})),
                                                  json.dumps(dati, ensure_ascii=False)]
    banca.parent.mkdir(exist_ok=True)
    wb = Workbook()
    wb.active.title = "Banca"
    wb.active.append(HEAD)
    for r in righe.values():
        wb.active.append(r)
        for cella in wb.active[wb.active.max_row]:
            if isinstance(cella.value, str):
                cella.data_type = "s"
    for c in wb.active["C"]:  # un'alternativa errata per riga della cella: " | " compare anche nei testi, es. P(A | B)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(banca)
    print(f"{len(righe)} domande in {banca}")


def componi(quiz_dir, argomento, indicatore, difficolta, n):
    out = cartelle.percorso(quiz_dir, "domande", crea=True)
    lo, hi = (float(x) for x in difficolta.split("-")) if difficolta else (0, 1)
    ok = [r for r in leggi(Path(quiz_dir).resolve().parent / "_banca" / "banca.xlsx")
          if (not argomento or (r[5] or "").lower() == argomento.lower()) and (not indicatore or r[4] == indicatore.upper())
          and (not difficolta or (r[6] is not None and lo <= r[6] <= hi))]
    if n < 1:
        sys.exit("--n: serve un numero positivo di domande")
    if len(ok) < n:
        sys.exit(f"Nella banca ci sono solo {len(ok)} domande con questi filtri (richieste {n})")
    verifica_argomenti(ok, cartelle.nomi_file(out))
    scelte = random.SystemRandom().sample(ok, n)
    con_indicatori = all(r[4] for r in scelte)
    errori, _, _ = domande_xlsx.scrivi([{"versioni": [{"testo": r[0], "corretta": r[1], "colonne": r[3] or 1,
                                                      **(json.loads(r[9]) if r[9] else {"errate": r[2].splitlines()})}],
                          **({"indicatore": r[4]} if con_indicatori else {}), **({"argomento": r[5]} if r[5] else {})} for r in scelte], out)
    if errori:
        sys.exit("\n".join(errori))
    if not con_indicatori and any(r[4] for r in scelte):
        print("Alcune domande non hanno indicatore. Il quiz è stato composto senza pesi per indicatore.")
    print(f"{n} domande in {out}: " + ", ".join(f"{r[6]}" if r[6] is not None else "n.d." for r in scelte) + " (difficoltà)")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="cmd", required=True)
    s.add_parser("aggiungi").add_argument("quiz")
    c = s.add_parser("componi")
    c.add_argument("quiz"); c.add_argument("--argomento"); c.add_argument("--indicatore")
    c.add_argument("--difficolta"); c.add_argument("--n", type=int, default=10)
    x = a.parse_args()
    aggiungi(x.quiz) if x.cmd == "aggiungi" else componi(x.quiz, x.argomento, x.indicatore, x.difficolta, x.n)
