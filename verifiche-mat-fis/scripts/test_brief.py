"""Brief: definizione, foglio per cartella, validazione dei valori, decisioni pendenti. python scripts/test_brief.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import brief
import cartelle

d = brief.definizione()
ids = [x["id"] for x in d["parametri"]]
assert len(set(ids)) == len(ids) and all(x["stato"] in d["stati"] for x in d["parametri"])
assert all((x["default"] is None) == (x["stato"] != "non_chiedere") for x in d["parametri"]), "default solo per i non_chiedere"
assert all(x["default"] in x["valori"] for x in d["parametri"] if x["tipo"] == "scelta" and x["default"])
assert {"livello_classe", "anno_classe", "programma_svolto", "durata_minuti"} <= {x["id"] for x in d["parametri"] if x["stato"] == "obbligatorio"}

with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "prova", "prova")
    brief.nuova(c)
    try:
        brief.nuova(c)
        raise AssertionError("brief sovrascritto")
    except ValueError:
        pass
    r = brief.verifica(c)
    assert {p["id"] for p in r["pendenti"]} == {x["id"] for x in d["parametri"] if x["stato"] != "non_chiedere"}
    assert r["valori"]["granularita"] == "alta" and r["valori"]["strumenti"] == "calcolatrice scientifica"
    for k, v in (("livello_classe=ottimo", 0), ("durata_minuti=cento", 0), ("nome=x", 0)):
        try:
            brief.imposta(c, dict([k.split("=")]))
            raise AssertionError(k)
        except ValueError:
            pass
    brief.imposta(c, {"livello_classe": "medio", "anno_classe": "3", "durata_minuti": "100", "programma_svolto": "Rette", "granularita": "media"})
    assert brief.valori(c) == {"livello_classe": "medio", "anno_classe": "3", "durata_minuti": 100, "programma_svolto": "Rette", "granularita": "media"}
    r = brief.verifica(c)
    assert "livello_classe" not in {p["id"] for p in r["pendenti"]} and r["valori"]["granularita"] == "media"
    cli = lambda *a: subprocess.run([sys.executable, str(Path(__file__).parent / "progetto.py"), *a], capture_output=True, text=True)
    assert cli("brief", "verifica", str(c)).returncode == brief.PENDENTE
    brief.imposta(c, {x["id"]: ("x" if x["tipo"] == "testo" else x["valori"][0]) for x in d["parametri"] if x["stato"] == "da_chiedere"})
    assert cli("brief", "verifica", str(c)).returncode == 0 and not cartelle.verifica(c)
assert "| Approvazione della scaletta |" in brief.tabella()
assert brief.TABELLA.read_text(encoding="utf-8") == brief.tabella() + "\n", "decisioni.md non aggiornato: python3 scripts/brief.py genera"
print("ok")
