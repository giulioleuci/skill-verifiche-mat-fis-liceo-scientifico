"""Brief: definizione, foglio per cartella, validazione dei valori, decisioni pendenti. python scripts/test_brief.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import brief
import cartelle
import tabelle

d = brief.definizione()
ids = [x["id"] for x in d["parametri"]]
assert len(set(ids)) == len(ids) and all(x["stato"] in d["stati"] for x in d["parametri"])
assert all((x["default"] is None) == (x["stato"] != "non_chiedere") for x in d["parametri"]), "default solo per i non_chiedere"
assert all(x["default"] in x["valori"] for x in d["parametri"] if x["tipo"] == "scelta" and x["default"])
assert {"livello_classe", "anno_classe", "programma_svolto", "durata_minuti"} <= {x["id"] for x in d["parametri"] if x["stato"] == "obbligatorio"}

m = next(x for x in d["parametri"] if x["id"] == "modalita_registro")
assert m["stato"] == "da_chiedere" and m["valori"] == ["autonomia", "intervista"]

with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "prova", "prova")
    brief.nuova(c)
    try:
        brief.nuova(c)
        raise AssertionError("brief sovrascritto")
    except ValueError:
        pass
    # brief creato prima del parametro: imposta aggiunge la riga mancante invece di perdere il valore
    lib = tabelle.apri(brief._percorso(c))
    lib.attivo.righe = [r for r in lib.attivo.righe if r[0] != "modalita_registro"]
    lib.salva(brief._percorso(c))
    try:
        brief.imposta(c, {"modalita_registro": "altro"})
        raise AssertionError("valore non ammesso accettato")
    except ValueError:
        pass
    brief.imposta(c, {"modalita_registro": "intervista"})
    assert brief.valori(c) == {"modalita_registro": "intervista"}
    brief.imposta(c, {"modalita_registro": "autonomia"})
    # più parametri mancanti: le righe si aggiungono nell'ordine dato, non in ordine casuale
    lib = tabelle.apri(brief._percorso(c))
    lib.attivo.righe = [r for r in lib.attivo.righe if r[0] not in ("modalita_registro", "prove_adattate", "griglia")]
    lib.salva(brief._percorso(c))
    brief.imposta(c, {"prove_adattate": "no", "modalita_registro": "autonomia", "griglia": "nessuna"})
    assert [r[0] for r in tabelle.apri(brief._percorso(c)).attivo.righe[-3:]] == ["prove_adattate", "modalita_registro", "griglia"]
    r = brief.verifica(c)
    assert {p["id"] for p in r["pendenti"]} == {x["id"] for x in d["parametri"] if x["stato"] != "non_chiedere"} - {"modalita_registro", "prove_adattate", "griglia"}
    assert r["valori"]["granularita"] == "alta" and r["valori"]["strumenti"] == "calcolatrice scientifica"
    for k, v in (("livello_classe=ottimo", 0), ("durata_minuti=cento", 0), ("nome=x", 0)):
        try:
            brief.imposta(c, dict([k.split("=")]))
            raise AssertionError(k)
        except ValueError:
            pass
    brief.imposta(c, {"livello_classe": "medio", "anno_classe": "3", "durata_minuti": "100", "programma_svolto": "Rette", "granularita": "media"})
    assert brief.valori(c) == {"prove_adattate": "no", "modalita_registro": "autonomia", "griglia": "nessuna", "livello_classe": "medio", "anno_classe": "3", "durata_minuti": 100, "programma_svolto": "Rette", "granularita": "media"}
    r = brief.verifica(c)
    assert "livello_classe" not in {p["id"] for p in r["pendenti"]} and r["valori"]["granularita"] == "media"
    cli = lambda *a: subprocess.run([sys.executable, str(Path(__file__).parent / "progetto.py"), *a], capture_output=True, text=True)
    assert cli("brief", "verifica", str(c)).returncode == brief.PENDENTE
    brief.imposta(c, {x["id"]: ("x" if x["tipo"] == "testo" else x["valori"][0]) for x in d["parametri"] if x["stato"] == "da_chiedere"})
    assert cli("brief", "verifica", str(c)).returncode == 0 and not cartelle.verifica(c)
assert "| Approvazione della scaletta |" in brief.tabella()
print("ok")
