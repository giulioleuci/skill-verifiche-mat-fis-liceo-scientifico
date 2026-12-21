"""Fonte unica delle regole: regole.md aggiornato, ID esistenti, niente frasi lunghe duplicate, AGENTS.md = CLAUDE.md. python scripts/test_regole.py"""
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import glossario
import regole

LUNGHEZZA = 100  # caratteri: sotto questa soglia una frase ripetuta non è una regola copiata
assert subprocess.run([sys.executable, str(Path(__file__).parent / "regole.py"), "verifica"]).returncode == 0

R = glossario.RADICE
ids = {r["id"] for r in regole.carica()["regole"]}
files = [f for f in glossario.file_predefiniti() if f.name not in ("AGENTS.md", "CLAUDE.md")] + sorted((R / "verifiche-mat-fis/references/schede").glob("*.md"))
visti = defaultdict(set)
for f in files:
    if f.name == "regole.md":
        continue
    t = f.read_text(encoding="utf-8")
    for citato in re.findall(r"REGOLA-[A-Z]+-\d+", t):
        assert citato in ids, f"{f.name}: {citato} non esiste in regole.json"
    if f.parent.name == "schede":  # le schede diventano dati YAML (Fase 1): duplicati fra schede ancora ammessi
        continue
    for riga in t.splitlines():
        if riga.lstrip().startswith(("python3 ", "```", "|---")):
            continue
        for frase in re.split(r"(?<=[.;:])\s+", riga):
            frase = re.sub(r"\s+", " ", frase.strip(" -*|"))
            if len(frase) >= LUNGHEZZA:
                visti[frase].add(f.name)
doppie = {k[:90]: sorted(v) for k, v in visti.items() if len(v) > 1}
assert not doppie, "\n".join(f"{v}: {k}…" for k, v in doppie.items())
assert (R / "AGENTS.md").read_bytes() == (R / "CLAUDE.md").read_bytes(), "AGENTS.md e CLAUDE.md differiscono"
print("ok")
