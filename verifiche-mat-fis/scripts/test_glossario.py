"""Lint dei sinonimi vietati sui riferimenti e sulle docs: python scripts/test_glossario.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import glossario

# il lint riconosce i casi vietati e lascia passare quelli ammessi
prova = Path(__file__).with_name("_glossario_prova.md")
try:
    prova.write_text("Fila B, quesiti, variante, lo standard.\nSu richiesta; deviazione standard; versione parallela.\nL'alunno e la prova per assenti; `alunno` resta.\n", encoding="utf-8")
    e = glossario.controlla(prova)
finally:
    prova.unlink()
assert [x.split(":")[1] for x in e].count("3") == 2 and len(e) >= 6, e
errori = [x for f in glossario.file_predefiniti() if f.name != "glossario.md" for x in glossario.controlla(f)]
assert not errori, "\n".join(errori)
print("ok")
