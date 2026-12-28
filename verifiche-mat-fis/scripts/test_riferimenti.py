"""Link, ancore, limite di token e indice dei riferimenti. python scripts/test_riferimenti.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import riferimenti as R

assert R.slug("REGOLA-TEX-01 · Notazioni per anno") == "regola-tex-01--notazioni-per-anno" and R.slug("1. Contesto e parametri") == "1-contesto-e-parametri"
t = "# A\n\n## B\ntesto\n```\n## non un titolo\n```\n### C\n## D\n"
assert [(l, x) for l, x, _ in R.titoli(t)] == [(1, "A"), (2, "B"), (3, "C"), (2, "D")] and "### C" in R.titoli(t)[1][2] and "## D" not in R.titoli(t)[1][2]
v = "# T\n## 1. A\nUsa `x --y` e [l](a.md#b), REGOLA-LIV-01: da 1 a 50.\n"
assert R.perdite(v, v + "altro 7") == [] and R.perdite(v, "# T\n## 1. A\nUsa `x`") == [f"{k}: {x}" for k, x in [("backtick", "x --y"), ("link", "a.md#b"), ("regola", "LIV-01"), ("numero", "01"), ("numero", "50")]]
problemi = R.verifica()
assert not problemi, "\n".join(problemi)
assert (R.SKILL / "references" / "indice.md").read_text(encoding="utf-8") == R.indice(), "indice.md non aggiornato: python scripts/riferimenti.py indice"
print("ok")
