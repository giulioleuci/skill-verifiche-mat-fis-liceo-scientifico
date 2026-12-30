"""Link, ancore, limite di token e indice dei riferimenti. python scripts/test_riferimenti.py"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import riferimenti as R

assert R.slug("REGOLA-TEX-01 · Notazioni per anno") == "regola-tex-01--notazioni-per-anno" and R.slug("1. Contesto e parametri") == "1-contesto-e-parametri"
t = "# A\n\n## B\ntesto\n```\n## non un titolo\n```\n### C\n## D\n"
assert [(l, x) for l, x, _ in R.titoli(t)] == [(1, "A"), (2, "B"), (3, "C"), (2, "D")] and "### C" in R.titoli(t)[1][2] and "## D" not in R.titoli(t)[1][2]
v = "# T\n## 1. A\nUsa `x --y` e [l](a.md#b), REGOLA-LIV-01: da 1 a 50.\n"
assert R.perdite(v, v + "altro 7") == [] and R.perdite(v, "# T\n## 1. A\nUsa `x`") == [f"{k}: {x}" for k, x in [("backtick", "x --y"), ("link", "a.md#b"), ("regola", "LIV-01"), ("numero", "01"), ("numero", "50")]]
cli = subprocess.run([sys.executable, R.__file__, "confronta", "--rev", "HEAD", "SKILL.md"], cwd=R.SKILL, capture_output=True, text=True)
assert cli.stdout.startswith(f"SKILL.md: {R.confronta(R.SKILL / 'SKILL.md', 'HEAD')[1]} → "), cli.stdout + cli.stderr
problemi = R.verifica()
assert not problemi, "\n".join(problemi)
assert (R.SKILL / "references" / "indice.md").read_text(encoding="utf-8") == R.indice(), "indice.md non aggiornato: python scripts/riferimenti.py indice"
# guida Anthropic: riferimenti a un solo livello da SKILL.md (le schede si aprono per nome); indice oltre le 100 righe
skill = (R.SKILL / "SKILL.md").read_text(encoding="utf-8")
for f in sorted((R.SKILL / "references").iterdir()):
    if f.is_file() and f.name != "indice.md" and f.suffix == ".md":
        assert f"](references/{f.name}" in skill, f"{f.name}: nessun link diretto da SKILL.md"
        testo = f.read_text(encoding="utf-8")
        if len(testo.splitlines()) > 100:
            indice = next((p for p in testo.split("\n\n") if p.startswith("**Indice.**")), "")
            for livello, titolo, _ in R.titoli(testo):
                if livello == 2:
                    voce = re.split(r" [·(—]", re.sub(r"^(\d+\. |REGOLA-)", "", titolo))[0]
                    assert voce in indice, f"{f.name}: «{voce}» manca dall'indice"
print("ok")
