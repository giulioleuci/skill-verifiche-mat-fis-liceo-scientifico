#!/usr/bin/env python3
"""Schede di materia: references/schede/<materia>_classe<N>.md, unica fonte (tabelle e liste di markdown).

Uso: schede.py verifica             exit 1 se una scheda viola lo schema
     schede.py formatta             riscrive ogni scheda nella forma canonica (dopo modifiche a mano)
     schede.py importa DOCX         riscrive `obiettivi_minimi` degli argomenti dal programma del dipartimento (voci con (*))
Una scheda ha: titolo «Materia: classe N», paragrafo «Età indicativa: …», eventuali premesse, tabelle «Argomenti predefiniti» (e «Laboratorio»)
con sigla, nome e unità del programma (codici come «2.1») da cui l'argomento prende gli obiettivi minimi, «Aspettative della classe»,
«Criteri per contenuto», «Tetti per argomento» e «Obiettivi minimi». La sigla è l'unico identificatore di un argomento.
"""
import re
import sys
import zipfile
from pathlib import Path

SCHEDE = Path(__file__).resolve().parent.parent / "references" / "schede"
CHIAVI_ARGOMENTO = {"sigla", "nome", "laboratorio", "unita", "obiettivi_minimi"}
INTRO = ("Età indicativa: {eta}. Ambito: prove scritte e laboratorio. Si legge con i [criteri disciplinari](../criteri_disciplinari.md), "
         "validi sia per progettare la prova sia per il correttore; la difficoltà del calcolo per anno è nella tabella unica dei criteri.")
LAB = " Per il laboratorio di fisica applica la griglia autonoma a cinque voci dei criteri."
PROPOSTA = ("Proposta precompilata: il docente conferma, seleziona, rimuove, aggiunge o rinomina; "
            "le personalizzazioni prevalgono e non modificano questo file salvo richiesta esplicita.")
TETTI = ("Controllati da `registro_evidenze.py check` ([REGOLA-ARG-01](../regole.md#regola-arg-01--tetti-per-argomento)); "
         "valgono se la prova comprende anche altri argomenti.")
OBIETTIVI = "Dal programma del dipartimento (voci contrassegnate con asterisco); da rivedere con il docente."
VINCOLO = re.compile(r"^- (`[^`]+`(?:, `[^`]+`)*): al massimo (\d+) punti su 1000( ciascuna| in totale)?(, solo con altri argomenti)?"
                     r"(?:, solo se è presente almeno una fra (`[^`]+`(?:, `[^`]+`)*))?$")


def _sezioni(testo):
    """{titolo di '## ': corpo} e il testo prima del primo '##'."""
    pezzi = re.split(r"(?m)^## (.+)$", testo)
    return pezzi[0], dict(zip(pezzi[1::2], pezzi[2::2]))


def _tabella(corpo):
    righe = [r for r in corpo.splitlines() if r.startswith("|")][2:]
    return [[c.strip() for c in r.strip().strip("|").split("|")] for r in righe]


def _testi(corpo):
    return [p.strip() for p in re.split(r"\n\s*\n", corpo) if p.strip() and not p.lstrip().startswith(("|", "-", "###"))]


def _elenco(t):
    return [x.strip("` ") for x in t.split(", ")]


def carica(path):
    """Dati della scheda dal markdown, nella forma {materia, classe, eta, premessa, argomenti, aspettative, criteri, …}."""
    nome = Path(path).name
    testo = Path(path).read_text(encoding="utf-8")
    testa, sez = _sezioni(testo)
    errori = []
    m = re.match(r"# (\w+): classe (\d)\b", testa)
    if not m:
        raise ValueError(f"{nome}: titolo «Materia: classe N» mancante")
    d = {"materia": m[1], "classe": int(m[2])}
    par = _testi(testa[m.end():])
    eta = re.match(r"Età indicativa: (.+?)\. Ambito", par[0]) if par else None
    if not eta:
        raise ValueError(f"{nome}: manca «Età indicativa: …»")
    d["eta"] = eta[1]
    if par[1:]:
        d["premessa"] = par[1:]
    arg_corpo, _, lab_corpo = sez.get("Argomenti predefiniti", "").partition("### Laboratorio")
    d["argomenti"] = [{"sigla": r[0], "nome": r[1], **({"laboratorio": True} if lab else {}), "unita": [] if r[2] == "—" else _elenco(r[2]), "obiettivi_minimi": []}
                      for lab, corpo in ((False, arg_corpo), (True, lab_corpo)) for r in _tabella(corpo)]
    for chiave in ("Aspettative della classe", "Criteri per contenuto"):
        c = chiave.split()[0].lower()
        d["aspettative" if c == "aspettative" else "criteri"] = [{"ambito": r[0], "indicatore": r[1], "testo": r[2]} for r in _tabella(sez.get(chiave, ""))]
        nota = _testi(sez.get(chiave, ""))
        if nota:
            d["nota_aspettative" if c == "aspettative" else "nota_criteri"] = nota[0]
    vincoli = []
    for riga in sez.get("Tetti per argomento", "").splitlines():
        if riga.startswith("- "):
            v = VINCOLO.match(riga)
            if not v:
                errori.append(f"{nome}: tetto non valido: {riga}")
                continue
            vincoli.append({"sigle": _elenco(v[1]), "max": int(v[2]), "per": "insieme" if v[3] == " in totale" else "ciascuna",
                            **({"solo_con_altri": True} if v[4] else {}), **({"se_presenti": _elenco(v[5])} if v[5] else {})})
    if vincoli:
        d["vincoli_argomento"] = vincoli
    per_sigla = {a["sigla"]: a for a in d["argomenti"]}
    corrente = None
    for riga in sez.get("Obiettivi minimi", "").splitlines():
        if (a := re.match(r"- \*\*.+\*\* \(`([^`]+)`\)$", riga)):
            corrente = per_sigla.get(a[1])
            if corrente is None:
                errori.append(f"{nome}: obiettivi minimi di una sigla sconosciuta {a[1]}")
        elif riga.startswith("  - ") and corrente is not None:
            corrente["obiettivi_minimi"].append(riga[4:])
    sigle = [a["sigla"] for a in d["argomenti"]]
    errori += [f"{nome}: sigla duplicata {s}" for s in {s for s in sigle if sigle.count(s) > 1}]
    for a in d["argomenti"]:
        if not 0 <= len(a["obiettivi_minimi"]) <= 5:
            errori.append(f"{nome}: {a['sigla']}: obiettivi_minimi da 2 a 5 voci (0 se ancora da importare)")
    for v in vincoli:
        errori += [f"{nome}: vincolo su sigla sconosciuta {s}" for s in [*v["sigle"], *v.get("se_presenti", [])] if s not in set(sigle)]
    if not d["aspettative"] or not d["criteri"]:
        errori.append(f"{nome}: tabelle «Aspettative della classe» e «Criteri per contenuto» obbligatorie")
    if errori:
        raise ValueError("\n".join(errori))
    return d


def vincoli():
    """Tetti per argomento di tutte le schede (REGOLA-ARG-01), senza doppioni."""
    r = []
    for f in sorted(SCHEDE.glob("*.md")):
        r += [v for v in carica(f).get("vincoli_argomento", []) if v not in r]
    return r


def _tab(righe, intestazione):
    return [f"| {' | '.join(intestazione)} |", "|" + "|".join("---" for _ in intestazione) + "|", *(f"| {' | '.join(r)} |" for r in righe)]


def markdown(d):
    """Forma canonica della scheda."""
    mat = d["materia"]
    o = [f"# {mat}: classe {d['classe']}", "", INTRO.format(eta=d["eta"]) + (LAB if mat == "Fisica" else ""), ""]
    for p in d.get("premessa", []):
        o += [p, ""]
    o += ["## Argomenti predefiniti", "", PROPOSTA, ""]
    riga = lambda a: (a["sigla"], a["nome"], ", ".join(a.get("unita", [])) or "—")
    arg = [a for a in d["argomenti"] if not a.get("laboratorio")]
    lab = [a for a in d["argomenti"] if a.get("laboratorio")]
    o += _tab([riga(a) for a in arg], ("Sigla", "Argomento", "Unità")) + [""]
    if lab:
        o += ["### Laboratorio", ""] + _tab([riga(a) for a in lab], ("Sigla", "Argomento", "Unità")) + [""]
    for titolo, chiave in (("Aspettative della classe", "aspettative"), ("Criteri per contenuto", "criteri")):
        o += [f"## {titolo}", ""] + _tab([(a["ambito"], a["indicatore"], a["testo"]) for a in d[chiave]], ("Ambito", "Indicatore", "Cosa osserva e come valuta")) + [""]
        if d.get("nota_" + chiave):
            o += [d["nota_" + chiave], ""]
    if d.get("vincoli_argomento"):
        o += ["## Tetti per argomento", "", TETTI, ""]
        for v in d["vincoli_argomento"]:
            o += [f"- {', '.join(f'`{x}`' for x in v['sigle'])}: al massimo {v['max']} punti su 1000" + (" in totale" if v["per"] == "insieme" else " ciascuna" if len(v["sigle"]) > 1 else "")
                  + (", solo con altri argomenti" if v.get("solo_con_altri") else "")
                  + (f", solo se è presente almeno una fra {', '.join(f'`{x}`' for x in v['se_presenti'])}" if v.get("se_presenti") else "")]
        o += [""]
    minimi = [a for a in d["argomenti"] if a.get("obiettivi_minimi")]
    if minimi:
        o += ["## Obiettivi minimi", "", OBIETTIVI, ""]
        for a in minimi:
            o += [f"- **{a['nome']}** (`{a['sigla']}`)"] + [f"  - {v}" for v in a["obiettivi_minimi"]]
        o += [""]
    return "\n".join(o)


def scrivi(d, path):
    Path(path).write_text(markdown(d), encoding="utf-8")


def formatta():
    for f in sorted(SCHEDE.glob("*.md")):
        scrivi(carica(f), f)


def verifica():
    errori = []
    for f in sorted(SCHEDE.glob("*.md")):
        try:
            carica(f)
        except ValueError as e:
            errori.append(str(e))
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
    for f in sorted(SCHEDE.glob("*.md")):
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
        scrivi(d, f)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "formatta":
        formatta()
    elif cmd == "verifica":
        verifica()
    elif cmd == "importa" and len(sys.argv) == 3:
        importa(sys.argv[2])
    else:
        sys.exit(__doc__)
