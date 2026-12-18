"""Check di conversione_voto.py (conversione in voto) e fascicolo.py: python scripts/test_correzione.py (nessun dato reale)"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import conversione_voto as c
from correzione import voto

assert voto is c.voto

# conversione: esempi del docente, minimo 2, arrotondamento a 25 per eccesso sul mezzo passo
for t, v in [(500, "5"), (525, "5+"), (550, "5½"), (575, "6-"), (600, "6"), (1000, "10"), (975, "10-"),
             (487, "5-"), (488, "5"), (200, "2"), (150, "2"), (0, "2"), (100, "2"), (110, "2"), (120, "2")]:
    assert c.voto(t)[0] == v, (t, v, c.voto(t))
assert c.voto(575)[1] == 5.75
assert c.voto(537.4999999999999)[0] == "5½"  # somma di float che vale 537,5: errore di arrotondamento, non mezzo voto in meno

if shutil.which("pdflatex") and shutil.which("pdfinfo"):  # fascicolo: schede fittizie da 1 pagina, in ordine di codice
    import fascicolo as f
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "ris/schede").mkdir(parents=True)
        for a in ("S02", "S01", "S03"):
            (d / "s.tex").write_text(r"\documentclass{article}\begin{document}" + a + r"\end{document}")
            subprocess.run(["pdflatex", "-interaction=nonstopmode", "-output-directory", str(d), str(d / "s.tex")], capture_output=True, check=True)
            shutil.copy(d / "s.pdf", d / "ris/schede" / f"{a}.pdf")
        (d / "c.json").write_text(json.dumps({"argomento": "Prova", "classe": "3X", "data": "01/01/2026"}))
        f.fascicolo(d / "c.json", d / "ris/schede", d / "ris/fascicolo")
        for nome, n in (("Schede_complete", 3), ("Schede_complete_fronteretro", 6)):
            assert f.pagine(d / "ris/fascicolo" / f"{nome}.pdf") == n, nome
        assert not (d / "ris/fascicolo/copertina.pdf").exists()  # nessuna tabella di punti o voti
print("ok")
