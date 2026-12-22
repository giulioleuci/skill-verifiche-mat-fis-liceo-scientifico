"""Schede (markdown): schema, forma canonica, sigle uniche, importazione degli obiettivi minimi. python scripts/test_schede.py"""
import subprocess
import sys
import tempfile
import zipfile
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
assert len(sigle) == sum(len(schede.carica(f)["argomenti"]) for f in files), "sigle duplicate fra schede"
for f in files:
    d = schede.carica(f)
    lab = d["materia"] == schede.LAB
    assert all(a["sigla"] and a["nome"] for a in d["argomenti"]) and (lab or (d["aspettative"] and d["criteri"])), f.name
    assert all(a["sigla"].startswith("lab") == lab for a in d["argomenti"]), f.name
    assert "### Unità" not in f.read_text(encoding="utf-8") and "| Unità |" not in f.read_text(encoding="utf-8"), f.name  # niente «Unità X.X»

# programma: ogni scheda elenca tutte le voci (il laboratorio solo non minimi) e gli argomenti con minimi stanno nelle schede con voci minime
for f in files:
    d = schede.carica(f)
    voci = [v for u in d["programma"] for v in u["voci"]]
    assert voci and any(not v["minimo"] for v in voci) and (d["materia"] == schede.LAB or any(v["minimo"] for v in voci)), f.name
    assert all(a["minimo"] for a in d["argomenti"]) <= any(v["minimo"] for v in voci) and not (d["materia"] == schede.LAB and any(a["minimo"] for a in d["argomenti"])), f.name
assert "retta_analitica" in schede.con_minimi() and "lab3_relazione" not in schede.con_minimi()

# importazione: tutte le voci, con (*) = minimo
with tempfile.TemporaryDirectory() as t:
    corpo = "".join(f'<w:p><w:pPr><w:pStyle w:val="{s}"/></w:pPr><w:r><w:t>{x}</w:t></w:r></w:p>' for s, x in [
        ("Heading2", "Matematica TERZO ANNO"), ("", "Unità 2.1 - Piano cartesiano e retta"), ("", "Contenuti"),
        ("", "La retta (*)"), ("", "La parabola"), ("", "Esiti formativi in termini di abilità e capacità"), ("", "Scrivere l&#8217;equazione di una retta (*)")])
    z = Path(t) / "p.docx"
    with zipfile.ZipFile(z, "w") as w:
        w.writestr("word/document.xml", f"<w:document><w:body>{corpo}</w:body></w:document>")
    assert schede.programma(z) == {("Matematica", 3): {"2.1": {"titolo": "Piano cartesiano e retta", "contenuti": [("La retta", True), ("La parabola", False)],
                                                                 "abilità": [("Scrivere l’equazione di una retta", True)]}}}, schede.programma(z)
print("ok")
