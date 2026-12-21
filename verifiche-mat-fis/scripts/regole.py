#!/usr/bin/env python3
"""Fonte unica delle regole: references/regole.json (dati) -> references/regole.md (lettura, generato).

Uso: regole.py genera     riscrive references/regole.md
     regole.py verifica   exit 1 se regole.md non corrisponde al JSON
Gli script leggono i valori con `regole.valori()`; i riferimenti richiamano le regole per ID (REGOLA-COM-01).
"""
import json
import sys
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "references"


def carica():
    return json.loads((REF / "regole.json").read_text(encoding="utf-8"))


def valori():
    return carica()["valori"]


def markdown():
    righe = ["# Regole", "", "Generato da `regole.json` con `python3 scripts/regole.py genera`: non modificarlo a mano. Gli altri riferimenti richiamano le regole per ID.", ""]
    for r in carica()["regole"]:
        righe += [f"## {r['id']} · {r['titolo']}", "", r["testo"], ""]
    return "\n".join(righe)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "genera":
        (REF / "regole.md").write_text(markdown(), encoding="utf-8")
    elif cmd == "verifica":
        sys.exit(0 if (REF / "regole.md").read_text(encoding="utf-8") == markdown() else "regole.md non aggiornato: python3 scripts/regole.py genera")
    else:
        sys.exit(__doc__)
