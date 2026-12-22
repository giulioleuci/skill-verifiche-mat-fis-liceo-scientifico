#!/usr/bin/env python3
"""Fonte unica delle regole: references/regole.md (valori in un blocco JSON, regole in sezioni `## REGOLA-AREA-NN · Titolo`).

Uso: regole.py verifica   exit 1 se il blocco dei valori o gli ID non sono validi
Gli script leggono i valori con `regole.valori()`; i riferimenti richiamano le regole per ID (REGOLA-COM-01). Si modifica regole.md a mano.
"""
import json
import re
import sys
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "references"
INTESTAZIONE = re.compile(r"^## (REGOLA-[A-Z]+-\d{2}) · (.+)$", re.M)


def carica(path=None):
    """{'valori': dict, 'regole': [{id, titolo, testo}]} dal markdown."""
    t = Path(path or REF / "regole.md").read_text(encoding="utf-8")
    blocco = re.search(r"^## Valori\s+```json\n(.*?)\n```", t, re.S | re.M)
    if not blocco:
        raise ValueError("regole.md: manca il blocco JSON sotto «## Valori»")
    voci = list(INTESTAZIONE.finditer(t))
    regole = [{"id": m[1], "titolo": m[2], "testo": t[m.end():voci[i + 1].start() if i + 1 < len(voci) else len(t)].strip()} for i, m in enumerate(voci)]
    return {"valori": json.loads(blocco[1]), "regole": regole}


def valori():
    return carica()["valori"]


def problema(regola, severita, posizione, messaggio, correzione):
    """Formato comune dei problemi segnalati dai controlli."""
    return {"regola": regola, "severita": severita, "posizione": posizione, "messaggio": messaggio, "correzione": correzione}


def verifica():
    d = carica()
    ids = [r["id"] for r in d["regole"]]
    errori = [f"ID duplicato {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    errori += [f"{r['id']}: testo vuoto" for r in d["regole"] if not r["testo"]]
    return errori


if __name__ == "__main__":
    if sys.argv[1:] != ["verifica"]:
        sys.exit(__doc__)
    e = verifica()
    sys.exit("\n".join(e) if e else 0)
