#!/usr/bin/env python3
"""Link, ancore e costo di contesto dei riferimenti della skill.

Uso: riferimenti.py verifica   link e ancore dei .md (skill, docs, README) e file di riferimento sopra il limite di token (exit 1)
     riferimenti.py indice     scrive references/indice.md: comando -> sezioni da leggere -> token (da SKILL.md)
     riferimenti.py confronta [--rev REV] FILE...   cosa manca rispetto a REV (default: commit di partenza dello stile compatto): backtick, link, ID regola, numeri, titoli (exit 1)
Token stimati a 3,6 caratteri ciascuno. regole.md (valori e regole) è escluso dal limite.
"""
import re
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
SKILL = RADICE / "verifiche-mat-fis"
LIMITE = 4000  # token per file di riferimento
ESCLUSI = {"regole.md"}
BASE = "16427e1"  # commit prima della riscrittura compatta: le perdite si sommano fra le ondate
LINK = re.compile(r"\[[^\]]*\]\(([^)\s#]*)(?:#([^)\s]*))?\)")


def token(testo):
    return round(len(testo) / 3.6)


def slug(titolo):
    return re.sub(r"[^\w\- ]", "", titolo.strip().lower()).replace(" ", "-")


def titoli(testo):
    """[(livello, titolo, testo della sezione)]: ogni sezione va fino al titolo successivo dello stesso livello o superiore. Ignora i blocchi di codice."""
    righe, fuori, out = testo.splitlines(), True, []
    for i, r in enumerate(righe):
        if r.startswith("```"):
            fuori = not fuori
        elif fuori and (m := re.match(r"(#{1,6}) (.+)", r)):
            out.append((i, len(m[1]), m[2]))
    risultato = []
    for k, (i, liv, t) in enumerate(out):
        fine = next((j for j, l, _ in out[k + 1:] if l <= liv), len(righe))
        risultato.append((liv, t, "\n".join(righe[i:fine])))
    return risultato


def documenti():
    ext = [RADICE / "README.md", RADICE / "AGENTS.md"]
    return sorted([*SKILL.rglob("*.md"), *(RADICE / "docs").glob("*.md"), *ext])


def verifica():
    problemi, ancore = [], {}
    for f in documenti():
        ancore[f] = {slug(t) for _, t, _ in titoli(f.read_text(encoding="utf-8"))}
    for f in documenti():
        for m in LINK.finditer(f.read_text(encoding="utf-8")):
            dest, ancora = m[1], m[2]
            if dest.startswith(("http", "mailto:")):
                continue
            bersaglio = (f.parent / dest).resolve() if dest else f
            if dest and not bersaglio.exists():
                problemi.append(f"{f.relative_to(RADICE)}: file mancante {dest}")
            elif ancora and bersaglio.suffix == ".md" and ancora not in ancore.get(bersaglio, set()):
                problemi.append(f"{f.relative_to(RADICE)}: ancora mancante {dest}#{ancora}")
    for f in sorted((SKILL / "references").glob("*.md")) + [SKILL / "SKILL.md"]:
        n = token(f.read_text(encoding="utf-8"))
        if n > LIMITE and f.name not in ESCLUSI:
            problemi.append(f"{f.relative_to(RADICE)}: {n} token, oltre il limite di {LIMITE}")
    return problemi


def indice():
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    righe = ["# Indice dei riferimenti", "", "Generato da `scripts/riferimenti.py indice`: non modificarlo a mano. Token stimati.", "",
             "## Comando → sezioni da leggere", "", "| Comando | Sezioni | Token |", "|---|---|---|"]
    for r in skill.splitlines():
        if not r.startswith("| `"):
            continue
        comando = r.strip("| ").split("|", 1)[0].strip()
        voci, totale = [], 0
        for m in LINK.finditer(r):
            if not m[1].startswith("references/"):
                continue
            f = SKILL / m[1]
            testo = f.read_text(encoding="utf-8")
            if m[2]:
                sez = next((s for _, t, s in titoli(testo) if slug(t) == m[2]), "")
                voci.append(f"{f.name}#{m[2]}")
            else:
                sez = testo
                voci.append(f.name)
            totale += token(sez)
        righe.append(f"| {comando} | {', '.join(voci)} | {totale} |")
    righe += ["", "## File di riferimento", "", "| File | Token |", "|---|---|"]
    righe += [f"| {f.name} | {token(f.read_text(encoding='utf-8'))} |" for f in sorted((SKILL / "references").glob("*.md")) if f.name != "indice.md"]
    return "\n".join(righe) + "\n"


def elementi(testo):
    return {"backtick": set(re.findall(r"`([^`\n]+)`", testo)),
            "link": {m[1] + (f"#{m[2]}" if m[2] else "") for m in LINK.finditer(testo)},
            "regola": set(re.findall(r"\b[A-Z]{2,4}-\d{2}\b", testo)),
            "numero": set(re.findall(r"\d+(?:[.,]\d+)?", testo)),
            "titolo": {t for _, t, _ in titoli(testo)}}


def perdite(vecchio, nuovo):
    """Elementi del vecchio testo che il nuovo non ha più, come «tipo: valore»."""
    a, b = elementi(vecchio), elementi(nuovo)
    return [f"{k}: {x}" for k in a for x in sorted(a[k] - b[k])]


def confronta(file, rev=BASE):
    f = Path(file).resolve()
    r = subprocess.run(["git", "-C", str(RADICE), "show", f"{rev}:{f.relative_to(RADICE)}"], capture_output=True, text=True)
    nuovo = f.read_text(encoding="utf-8")
    if r.returncode:
        return [], 0, token(nuovo)
    return perdite(r.stdout, nuovo), token(r.stdout), token(nuovo)


if __name__ == "__main__":
    if sys.argv[1:2] == ["confronta"]:
        args = sys.argv[2:]
        rev, args = (args[1], args[2:]) if args[:1] == ["--rev"] else (BASE, args)
        persi = 0
        for f in args:
            p, prima, dopo = confronta(f, rev)
            persi += len(p)
            print(f"{Path(f).name}: {prima} → {dopo} token ({(dopo - prima) * 100 // max(prima, 1):+d}%)" + "".join(f"\n  manca {x}" for x in p))
        sys.exit(1 if persi else 0)
    if len(sys.argv) != 2 or sys.argv[1] not in ("verifica", "indice"):
        sys.exit(__doc__)
    if sys.argv[1] == "indice":
        (SKILL / "references" / "indice.md").write_text(indice(), encoding="utf-8")
    else:
        p = verifica()
        print("\n".join(p) or "ok")
        sys.exit(1 if p else 0)
