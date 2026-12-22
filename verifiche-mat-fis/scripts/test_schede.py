"""Schede (markdown): schema, forma canonica, sigle, colonna Programma. python scripts/test_schede.py"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cartelle
import schede

assert subprocess.run([sys.executable, str(Path(__file__).parent / "schede.py"), "verifica"]).returncode == 0
files = sorted(schede.SCHEDE.glob("*.md"))
assert len(files) == 15 and len(list(schede.SCHEDE.glob("laboratorio_classe*.md"))) == 5
for f in files:
    assert schede.markdown(schede.carica(f)) == f.read_text(encoding="utf-8"), f"{f.name} non in forma canonica: python3 scripts/schede.py formatta"
sigle = cartelle.sigle_schede()  # solleva se una sigla è ambigua
# una sigla sta in una sola scheda; fa eccezione il ripasso di 3ª di fisica, con la riga identica a quella dell'anno originale
righe = {}
for f in files:
    for a in schede.carica(f)["argomenti"]:
        righe.setdefault(a["sigla"], []).append((f.stem, a["nome"], a["minimo"]))
for sigla, r in righe.items():
    assert len(r) == 1 or (len(r) == 2 and r[1][0] == "fisica_classe3" and r[0][1:] == r[1][1:]), (sigla, r)
assert len(sigle) == len(righe)
for f in files:
    d = schede.carica(f)
    lab = d["materia"] == schede.LAB
    assert all(a["sigla"] and a["nome"] for a in d["argomenti"]) and (lab or (d["aspettative"] and d["criteri"])), f.name
    assert all(a["sigla"].startswith("lab") == lab for a in d["argomenti"]), f.name
    assert "### Unità" not in f.read_text(encoding="utf-8") and "| Unità |" not in f.read_text(encoding="utf-8"), f.name  # niente «Unità X.X»

# minimi: ogni scheda di materia ne ha, il laboratorio no
for f in files:
    d = schede.carica(f)
    assert any(a["minimo"] for a in d["argomenti"]) != (d["materia"] == schede.LAB), f.name
assert "retta_analitica" in schede.con_minimi() and not {"lab3_relazione", "fasci_rette", "sistemi_cramer"} & schede.con_minimi()
print("ok")
