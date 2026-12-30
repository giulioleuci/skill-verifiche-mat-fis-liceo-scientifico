#!/usr/bin/env python3
"""Schede di materia: references/schede/<materia>_classe<N>.md, unica fonte (tabelle e liste di markdown).

Uso: schede.py verifica             exit 1 se una scheda viola lo schema
     schede.py formatta             riscrive ogni scheda nella forma canonica (dopo modifiche a mano)
Quindici schede: matematica e fisica (prove scritte) e laboratorio di fisica (`laboratorio_classe<N>.md`), per le classi 1–5.
Una scheda ha: titolo «Materia: classe N», paragrafo «Età indicativa: …», eventuali premesse, tabella «Argomenti predefiniti» con sigla, nome,
Minimo (sì se l'argomento è un obiettivo minimo) e Programma (contenuti della sigla, separati da «;»), «Aspettative della classe», «Criteri per
contenuto» (non nel laboratorio, che usa la griglia a cinque voci) e «Tetti per argomento». La sigla è l'unico identificatore di un argomento.
Minimo vale per tutta la riga. Il registro delle evidenze segna con «sì» nella colonna Minimo le evidenze su obiettivi minimi (REGOLA-MIN-01).
"""
import re
import sys
from pathlib import Path

SCHEDE = Path(__file__).resolve().parent.parent / "references" / "schede"
LAB = "Laboratorio di fisica"
INTRO = ("Età indicativa: {eta}. Ambito: prove scritte{lab}. Si legge con i [criteri disciplinari](../criteri_disciplinari.md), "
         "validi sia per progettare la prova sia per il correttore; la difficoltà del calcolo per anno è nella tabella unica dei criteri.")
INTRO_LAB = ("Età indicativa: {eta}. Ambito: laboratorio di fisica. Si legge con i [criteri di fisica](../criteri_fisica.md) e applica la griglia autonoma "
             "a cinque voci ([REGOLA-LAB-01](../regole.md#regola-lab-01--griglia-del-laboratorio)).")
PROPOSTA = ("Proposta precompilata: il docente conferma, seleziona, rimuove, aggiunge o rinomina; "
            "le personalizzazioni prevalgono e non modificano questo file salvo richiesta esplicita. Una riga per sigla, nell'ordine di "
            "svolgimento: «Minimo» vale per tutta la riga ([REGOLA-MIN-01](../regole.md#regola-min-01--obiettivi-minimi-almeno-il-60-del-totale)), "
            "«Programma» ne elenca i contenuti.")
TETTI = ("Controllati da `registro_evidenze.py check` ([REGOLA-ARG-01](../regole.md#regola-arg-01--tetti-per-argomento)); "
         "valgono se la prova comprende anche altri argomenti.")
VINCOLO = re.compile(r"^- (`[^`]+`(?:, `[^`]+`)*): al massimo il (\d+)% del totale( ciascuna| insieme)?(, solo con altri argomenti)?"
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
    m = re.match(r"# ([\w ]+): classe (\d)\b", testa)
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
    righe = _tabella(sez.get("Argomenti predefiniti", ""))
    errori += [f"{nome}: riga senza le quattro celle Sigla, Argomento, Minimo (sì/no), Programma: {r[0]}" for r in righe
               if len(r) != 4 or not all(r) or r[2] not in ("sì", "no")]
    d["argomenti"] = [{"sigla": r[0], "nome": r[1], "minimo": r[2] == "sì", "programma": r[3]} for r in righe if len(r) == 4]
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
            vincoli.append({"sigle": _elenco(v[1]), "max": int(v[2]), "per": "insieme" if v[3] == " insieme" else "ciascuna",
                            **({"solo_con_altri": True} if v[4] else {}), **({"se_presenti": _elenco(v[5])} if v[5] else {})})
    if vincoli:
        d["vincoli_argomento"] = vincoli
    sigle = [a["sigla"] for a in d["argomenti"]]
    errori += [f"{nome}: sigla duplicata {s}" for s in {s for s in sigle if sigle.count(s) > 1}]
    for v in vincoli:
        errori += [f"{nome}: vincolo su sigla sconosciuta {s}" for s in [*v["sigle"], *v.get("se_presenti", [])] if s not in set(sigle)]
    if d["materia"] != LAB and (not d["aspettative"] or not d["criteri"]):
        errori.append(f"{nome}: tabelle «Aspettative della classe» e «Criteri per contenuto» obbligatorie")
    if errori:
        raise ValueError("\n".join(errori))
    return d


def con_minimi():
    """Sigle degli argomenti minimi (colonna Minimo): gli unici su cui un'evidenza può dirsi «minimo»."""
    return {a["sigla"] for f in sorted(SCHEDE.glob("*.md")) for a in carica(f)["argomenti"] if a["minimo"]}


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
    o = [f"# {mat}: classe {d['classe']}", "", (INTRO_LAB if mat == LAB else INTRO).format(eta=d["eta"], lab=" (il laboratorio ha la sua scheda)" if mat == "Fisica" else " e laboratorio"), ""]
    for p in d.get("premessa", []):
        o += [p, ""]
    o += ["## Argomenti predefiniti", "", PROPOSTA, ""]
    o += _tab([(a["sigla"], a["nome"], "sì" if a["minimo"] else "no", a["programma"]) for a in d["argomenti"]], ("Sigla", "Argomento", "Minimo", "Programma")) + [""]
    for titolo, chiave in (("Aspettative della classe", "aspettative"), ("Criteri per contenuto", "criteri")):
        if not d[chiave]:
            continue
        o += [f"## {titolo}", ""] + _tab([(a["ambito"], a["indicatore"], a["testo"]) for a in d[chiave]], ("Ambito", "Indicatore", "Cosa osserva e come valuta")) + [""]
        if d.get("nota_" + chiave):
            o += [d["nota_" + chiave], ""]
    if d.get("vincoli_argomento"):
        o += ["## Tetti per argomento", "", TETTI, ""]
        for v in d["vincoli_argomento"]:
            o += [f"- {', '.join(f'`{x}`' for x in v['sigle'])}: al massimo il {v['max']}% del totale" + (" insieme" if v["per"] == "insieme" else " ciascuna" if len(v["sigle"]) > 1 else "")
                  + (", solo con altri argomenti" if v.get("solo_con_altri") else "")
                  + (f", solo se è presente almeno una fra {', '.join(f'`{x}`' for x in v['se_presenti'])}" if v.get("se_presenti") else "")]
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


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "formatta":
        formatta()
    elif cmd == "verifica":
        verifica()
    else:
        sys.exit(__doc__)
