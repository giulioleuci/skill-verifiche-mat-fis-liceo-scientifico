#!/usr/bin/env python3
"""Brief della prova: decisioni e default da references/brief.json, valori in controlli/brief.ods.

Uso: brief.py nuova NN_NOME                      crea controlli/brief.ods (una riga per parametro, Valore vuoto)
     brief.py imposta NN_NOME id=valore ...      scrive i valori scelti dal docente (validati)
     brief.py verifica NN_NOME                   JSON delle decisioni pendenti; exit 3 se ce ne sono
     brief.py genera                             riscrive references/decisioni.md (tabella decisione/default/quando chiedere)
Nessuno script chiede nulla in modo interattivo: le domande le fa l'agente, tutte insieme, dall'uscita di `verifica`.
"""
import json
import sys
from pathlib import Path

import cartelle
import tabelle

DEFINIZIONE = Path(__file__).resolve().parent.parent / "references" / "brief.json"
INTESTAZIONE = ["Parametro", "Domanda", "Tipo", "Valori ammessi", "Default", "Stato", "Valore"]
PENDENTE = 3
TABELLA = DEFINIZIONE.with_name("decisioni.md")


def definizione():
    return json.loads(DEFINIZIONE.read_text(encoding="utf-8"))


def _percorso(c):
    return cartelle.percorso(c, "brief", crea=True)


def nuova(c):
    p = _percorso(c)
    if p.exists():
        raise ValueError(f"{p.name}: esiste già")
    righe = [[x["id"], x["domanda"], x["tipo"], ", ".join(x.get("valori", [])), x["default"], x["stato"], None] for x in definizione()["parametri"]]
    f = tabelle.Foglio("Brief", [INTESTAZIONE, *righe], larghezze=[22, 54, 10, 28, 24, 14, 40], stile="intestazione", blocca=(1, 0))
    tabelle.Libro([f]).salva(p)
    return p


def valori(c):
    """{id: valore scelto} dalle sole celle compilate."""
    ws = tabelle.apri(_percorso(c)).attivo
    return {r[0]: r[6] for r in ws.righe[1:] if len(r) > 6 and r[6] not in (None, "")}


def _controlla(x, v):
    if x["tipo"] == "intero":
        if not (isinstance(v, (int, float)) and float(v).is_integer() and v > 0):
            raise ValueError(f"{x['id']}: serve un intero positivo")
        return int(v)
    if x["tipo"] == "scelta" and v not in x["valori"]:
        raise ValueError(f"{x['id']}: valori ammessi {', '.join(x['valori'])}")
    if not isinstance(v, (str, int)) or not str(v).strip():
        raise ValueError(f"{x['id']}: valore vuoto")
    return v


def imposta(c, coppie):
    par = {x["id"]: x for x in definizione()["parametri"]}
    nuovi = {}
    for k, v in coppie.items():
        if k not in par:
            raise ValueError(f"{k}: parametro inesistente ({', '.join(par)})")
        nuovi[k] = _controlla(par[k], int(v) if par[k]["tipo"] == "intero" and str(v).isdigit() else v)
    lib = tabelle.apri(_percorso(c))
    ws = lib.attivo
    for i, r in enumerate(ws.righe[1:], start=2):
        if r[0] in nuovi:
            ws.imposta(i, 7, nuovi[r[0]])
    lib.salva(_percorso(c))
    return nuovi


def verifica(c):
    """Decisioni pendenti: obbligatorie o da chiedere senza valore. I `non_chiedere` usano il default."""
    dati = valori(c)
    pendenti = [{k: x[k] for k in ("id", "domanda", "tipo", "stato")} | ({"valori": x["valori"]} if "valori" in x else {})
                for x in definizione()["parametri"] if x["stato"] != "non_chiedere" and x["id"] not in dati]
    return {"pendenti": pendenti, "valori": {x["id"]: dati.get(x["id"], x["default"]) for x in definizione()["parametri"]}}


def tabella():
    d = definizione()
    r = ["# Decisioni del brief", "", "Generato da `brief.json` con `python3 scripts/brief.py genera`: non modificarlo a mano.", "",
         "| Decisione | Default | Quando chiedere |", "|---|---|---|"]
    r += [f"| {x['domanda']} (`{x['id']}`) | {x['default'] if x['default'] is not None else '—'} | {d['stati'][x['stato']]} |" for x in d["parametri"]]
    r += [f"| Approvazione della {x['id']} | — | {x['quando']} |" for x in d["approvazioni"]]
    return "\n".join(r)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if cmd == "genera":
            TABELLA.write_text(tabella() + "\n", encoding="utf-8")
        elif cmd == "nuova" and len(sys.argv) == 3:
            print(nuova(sys.argv[2]))
        elif cmd == "imposta" and len(sys.argv) > 3:
            print(json.dumps(imposta(sys.argv[2], dict(a.split("=", 1) for a in sys.argv[3:])), ensure_ascii=False, indent=2))
        elif cmd == "verifica" and len(sys.argv) == 3:
            r = verifica(sys.argv[2])
            print(json.dumps(r, ensure_ascii=False, indent=2))
            sys.exit(PENDENTE if r["pendenti"] else 0)
        else:
            sys.exit(__doc__)
    except (ValueError, OSError) as e:
        sys.exit(f"Errore: {e}")
