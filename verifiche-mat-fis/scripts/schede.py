#!/usr/bin/env python3
"""Schede di materia: references/schede/<materia>_classe<N>.yaml (dati) -> .md (lettura, generato).

Uso: schede.py genera               riscrive i .md da tutti gli YAML
     schede.py verifica             exit 1 se un .md non corrisponde al suo YAML o lo schema è violato
     schede.py importa DOCX         riscrive `obiettivi_minimi` degli argomenti dal programma del dipartimento (voci con (*))
`unita` elenca i codici delle unità del programma (es. "2.1") da cui l'argomento prende gli obiettivi minimi. La sigla è l'unico identificatore di un argomento. Le schede si modificano nello YAML, mai nel .md.
"""
import re
import sys
import zipfile
from pathlib import Path

import yaml

SCHEDE = Path(__file__).resolve().parent.parent / "references" / "schede"
CHIAVI = {"materia", "classe", "eta", "premessa", "argomenti", "aspettative", "nota_aspettative", "nota_criteri", "criteri", "vincoli_argomento"}
CHIAVI_ARGOMENTO = {"sigla", "nome", "laboratorio", "unita", "obiettivi_minimi"}
INTRO = ("Età indicativa: {eta}. Ambito: prove scritte e laboratorio. Si legge con i [criteri disciplinari](../criteri_disciplinari.md), "
         "validi sia per progettare la prova sia per il correttore; la difficoltà del calcolo per anno è nella tabella unica dei criteri.")
LAB = " Per il laboratorio di fisica applica la griglia autonoma a cinque voci dei criteri."
PROPOSTA = ("Proposta precompilata: il docente conferma, seleziona, rimuove, aggiunge o rinomina; "
            "le personalizzazioni prevalgono e non modificano questo file salvo richiesta esplicita.")


def carica(path):
    d = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    errori = [f"{Path(path).name}: chiave sconosciuta {k}" for k in set(d) - CHIAVI]
    sigle = [a["sigla"] for a in d["argomenti"]]
    errori += [f"{Path(path).name}: sigla duplicata {s}" for s in {s for s in sigle if sigle.count(s) > 1}]
    for a in d["argomenti"]:
        errori += [f"{Path(path).name}: {a.get('sigla')}: campo sconosciuto {k}" for k in set(a) - CHIAVI_ARGOMENTO]
        if not 0 <= len(a.get("obiettivi_minimi") or []) <= 5:
            errori.append(f"{Path(path).name}: {a['sigla']}: obiettivi_minimi da 2 a 5 voci (0 se ancora da importare)")
    sigle_ok = set(sigle)
    for v in d.get("vincoli_argomento", []):
        if not set(v) <= {"sigle", "max", "per", "solo_con_altri", "se_presenti"} or v.get("per") not in ("ciascuna", "insieme") or not isinstance(v.get("max"), int):
            errori.append(f"{Path(path).name}: vincolo_argomento non valido: {v}")
        errori += [f"{Path(path).name}: vincolo su sigla sconosciuta {s}" for s in [*v.get("sigle", []), *v.get("se_presenti", [])] if s not in sigle_ok]
    if errori:
        raise ValueError("\n".join(errori))
    return d


def vincoli():
    """Tetti per argomento di tutte le schede (REGOLA-ARG-01), senza doppioni."""
    r = []
    for f in sorted(SCHEDE.glob("*.yaml")):
        r += [v for v in carica(f).get("vincoli_argomento", []) if v not in r]
    return r


def _tabella(righe, intestazione):
    return [f"| {' | '.join(intestazione)} |", "|" + "|".join("---" for _ in intestazione) + "|", *(f"| {' | '.join(r)} |" for r in righe)]


def markdown(d):
    mat = d["materia"]
    o = [f"# {mat}: classe {d['classe']}", "", f"<!-- Generato da scripts/schede.py dallo YAML omonimo: non modificare a mano. -->", "", INTRO.format(eta=d["eta"]) + (LAB if mat == "Fisica" else ""), ""]
    for p in d.get("premessa", []):
        o += [p, ""]
    o += ["## Argomenti predefiniti", "", PROPOSTA, ""]
    arg = [a for a in d["argomenti"] if not a.get("laboratorio")]
    lab = [a for a in d["argomenti"] if a.get("laboratorio")]
    o += _tabella([(a["sigla"], a["nome"]) for a in arg], ("Sigla", "Argomento")) + [""]
    if lab:
        o += ["### Laboratorio", ""] + _tabella([(a["sigla"], a["nome"]) for a in lab], ("Sigla", "Argomento")) + [""]
    o += ["## Aspettative della classe", ""] + _tabella([(a["ambito"], a["indicatore"], a["testo"]) for a in d["aspettative"]], ("Ambito", "Indicatore", "Cosa osserva e come valuta")) + [""]
    if d.get("nota_aspettative"):
        o += [d["nota_aspettative"], ""]
    o += ["## Criteri per contenuto", ""] + _tabella([(a["ambito"], a["indicatore"], a["testo"]) for a in d["criteri"]], ("Ambito", "Indicatore", "Cosa osserva e come valuta")) + [""]
    if d.get("nota_criteri"):
        o += [d["nota_criteri"], ""]
    if d.get("vincoli_argomento"):
        o += ["## Tetti per argomento", "", "Controllati da `registro_evidenze.py check` ([REGOLA-ARG-01](../regole.md#regola-arg-01--tetti-per-argomento)); valgono se la prova comprende anche altri argomenti.", ""]
        for v in d["vincoli_argomento"]:
            o += [f"- {', '.join(f'`{x}`' for x in v['sigle'])}: al massimo {v['max']} punti su 1000" + (" ciascuna" if v["per"] == "ciascuna" and len(v["sigle"]) > 1 else " in totale" if v["per"] == "insieme" else "") + (f", solo se è presente almeno una fra {', '.join(f'`{x}`' for x in v['se_presenti'])}" if v.get("se_presenti") else "")]
        o += [""]
    minimi = [a for a in d["argomenti"] if a.get("obiettivi_minimi")]
    if minimi:
        o += ["## Obiettivi minimi", "", "Dal programma del dipartimento (voci contrassegnate con asterisco); da rivedere con il docente.", ""]
        for a in minimi:
            o += [f"- **{a['nome']}** (`{a['sigla']}`)"] + [f"  - {v}" for v in a["obiettivi_minimi"]]
        o += [""]
    return "\n".join(o)


def dump(d, path):
    Path(path).write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=10000), encoding="utf-8")


def genera():
    for f in sorted(SCHEDE.glob("*.yaml")):
        f.with_suffix(".md").write_text(markdown(carica(f)), encoding="utf-8")


def verifica():
    errori = []
    for f in sorted(SCHEDE.glob("*.yaml")):
        if f.with_suffix(".md").read_text(encoding="utf-8") != markdown(carica(f)):
            errori.append(f"{f.stem}.md non aggiornato: python3 scripts/schede.py genera")
    sys.exit("\n".join(errori) if errori else 0)


# ---------- importazione degli obiettivi minimi dal programma (.docx) ----------

def _paragrafi(docx):
    x = zipfile.ZipFile(docx).read("word/document.xml").decode("utf-8")
    for p in re.findall(r"<w:p[ >].*?</w:p>", x, flags=re.S):
        t = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, flags=re.S))
        st = re.search(r'<w:pStyle w:val="([^"]+)"', p)
        if t.strip() and not t.lstrip().startswith("<"):
            yield (st[1] if st else ""), re.sub(r"\s+", " ", t.replace("&amp;", "&").replace("&#8217;", "’")).strip()


def programma(docx):
    """{(materia, classe): {codice unità: [voci (*) con le abilità per prime]}}."""
    r, chiave, unita, sezione = {}, None, None, "contenuti"
    for stile, t in _paragrafi(docx):
        m = re.match(r"(Matematica|Fisica) (PRIMO|SECONDO|TERZO|QUARTO|QUINTO) ANNO", t) if stile.startswith("Heading") else None
        u = re.match(r"Unità (\d+(?:\.[0-9A-Z]+)?)", t)
        if m:
            chiave = (m[1], ["PRIMO", "SECONDO", "TERZO", "QUARTO", "QUINTO"].index(m[2]) + 1)
            r[chiave], unita = {}, None
        elif stile == "Heading1" and chiave:
            chiave = unita = None
        elif chiave and u:
            unita, sezione = u[1], "contenuti"
            r[chiave].setdefault(unita, {"contenuti": [], "abilità": []})
        elif chiave and t.startswith("Esiti formativi"):
            sezione = "abilità"
        elif chiave and t == "Contenuti":
            sezione = "contenuti"
        elif chiave and unita and t.endswith("(*)"):
            r[chiave][unita][sezione].append(t[:-3].strip())
    return {k: {u: v["abilità"] + v["contenuti"] for u, v in us.items()} for k, us in r.items()}


def _radici(t):
    return {w[:5] for w in re.findall(r"[a-zà-ù]{4,}", t.lower())}


def importa(docx):
    """Ogni voce (*) di un'unità va all'argomento che la condivide con più parole del nome (a parità, a quello con meno voci)."""
    prog = programma(docx)
    for f in sorted(SCHEDE.glob("*.yaml")):
        d = carica(f)
        unita = prog.get((d["materia"], d["classe"]), {})
        for a in d["argomenti"]:
            a["obiettivi_minimi"] = []
        for u, voci in unita.items():
            args = [a for a in d["argomenti"] if u in a.get("unita", [])]
            for v in voci if args else []:
                best = max(args, key=lambda a: (len(_radici(v) & _radici(a["nome"] + " " + a["sigla"].replace("_", " "))), -len(a["obiettivi_minimi"])))
                best["obiettivi_minimi"].append(v)
        for a in d["argomenti"]:
            a["obiettivi_minimi"] = a["obiettivi_minimi"][:5]
        dump(d, f)
    genera()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "genera":
        genera()
    elif cmd == "verifica":
        verifica()
    elif cmd == "importa" and len(sys.argv) == 3:
        importa(sys.argv[2])
    else:
        sys.exit(__doc__)
