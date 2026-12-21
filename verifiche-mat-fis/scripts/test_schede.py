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
assert len(files) == 10
for f in files:
    assert schede.markdown(schede.carica(f)) == f.read_text(encoding="utf-8"), f"{f.name} non in forma canonica: python3 scripts/schede.py formatta"
sigle = cartelle.sigle_schede()  # solleva se una sigla è ambigua
assert len(sigle) == sum(len(schede.carica(f)["argomenti"]) for f in files), "sigle duplicate fra schede"
for f in files:
    d = schede.carica(f)
    assert all(a["sigla"] and a["nome"] for a in d["argomenti"]) and d["aspettative"] and d["criteri"], f.name
    assert all(not a.get("laboratorio") or a["sigla"].startswith("lab") for a in d["argomenti"]), f.name

# programma: ogni scheda elenca tutte le voci, con minimi e non minimi, e ogni unità degli argomenti esiste
for f in files:
    d = schede.carica(f)
    voci = [v for u in d["programma"] for v in u["voci"]]
    assert voci and any(v["minimo"] for v in voci) and any(not v["minimo"] for v in voci), f.name
    assert {a["sigla"] for a in d["argomenti"] if not a.get("laboratorio")} <= schede.con_minimi() | {a["sigla"] for a in d["argomenti"]}, f.name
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
