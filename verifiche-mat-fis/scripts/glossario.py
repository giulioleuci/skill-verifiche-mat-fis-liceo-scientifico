#!/usr/bin/env python3
"""Lint del glossario (references/glossario.md): segnala nei documenti i sinonimi vietati. Exit 1 se ce ne sono.

Uso: glossario.py [FILE...]   (default: SKILL.md, references/, docs/, README.md, AGENTS.md ed esempi/README.md)
"""
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
# (espressione, termine canonico). Il lint non gira sul glossario stesso.
VIETATI = [
    (r"\bfila\b", "versione"),
    (r"\bfile (?:parallele|A/B)\b", "versioni parallele"),
    (r"\bquesit[oi]\b", "punto (o domanda, nei quiz)"),
    (r"(?<!\\)\bitem\b", "punto (o domanda, nei quiz)"),
    (r"\bstudente base\b", "studente soglia"),
    (r"livell[oi] di difficoltà|difficoltà (?:1/2/3|attesa)|colonna `Difficoltà`", "livello cognitivo"),
    (r"(?<!su )(?<!a )(?<!dietro )(?<!-)\brichiest[ae]\b(?! (?:esplicita|del docente|dell))", "punto (o esercizio)"),
    (r"\b(?:lo|dello|allo|dallo|uno|gli|degli|agli|dagli|nello|sullo|verifica|prova|versione|riferimento a) standard\b|\bstandard (?:di riferimento|e derivat\w+|e formato|successivamente)|\bstandard,", "versione di base"),
    (r"\b(?:prova|prove|versione|versioni) deriva\w+", "versione parallela / per assenti / ridotta / adattata"),
    (r"\bvariant[ei]\b", "versione (nei quiz: variante col suo codice)"),
]
# Vietati solo nella prosa: i backtick (file, colonne, opzioni) restano com'erano.
VIETATI_PROSA = [
    (r"\balunn[oaie]\b", "studente"),
    (r"\bprov[ae] per assenti\b", "versione per assenti"),
]
BACKTICK = re.compile(r"`[^`\n]*`")
QUIZ = re.compile(r"quiz|codice|QR|fascicolo|A3|foglio risposte|domand|`--varianti`|alternativ", re.I)


def controlla(path):
    errori = []
    for n, riga in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if "migra" in riga or riga.startswith(("- minimo · ", "- non minimo · ")):  # vecchi nomi dei campi migrati; voci del programma del dipartimento
            continue
        for pat, canonico in VIETATI:
            if re.search(pat, riga, re.I) and not (canonico.startswith("versione (nei quiz") and (QUIZ.search(riga) or Path(path).name.startswith("quiz"))):
                errori.append(f"{path}:{n}: «{re.search(pat, riga, re.I)[0]}» → {canonico}")
        prosa = BACKTICK.sub("", riga)
        for pat, canonico in VIETATI_PROSA:
            if m := re.search(pat, prosa, re.I):
                errori.append(f"{path}:{n}: «{m[0]}» → {canonico}")
    return errori


def file_predefiniti():
    skill = RADICE / "verifiche-mat-fis"
    return [skill / "SKILL.md", *sorted((skill / "references").rglob("*.md")), *sorted((RADICE / "docs").glob("*.md")),
            RADICE / "README.md", RADICE / "AGENTS.md", RADICE / "esempi/README.md"]


if __name__ == "__main__":
    elenco = [Path(a).resolve() for a in sys.argv[1:]] or [f for f in file_predefiniti() if f.name != "glossario.md"]
    e = [x for f in elenco for x in controlla(f)]
    print("\n".join(e) if e else "Glossario rispettato")
    sys.exit(1 if e else 0)
