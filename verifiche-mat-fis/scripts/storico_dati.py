#!/usr/bin/env python3
"""Non riuso dei dati: registro dei dati usati nell'anno scolastico e controllo delle prove per assenti.

Uso: storico_dati.py registra NN_NOME V      aggiunge numeri e testo della prova a _storico/dati_usati.json (anche da `statistiche.py chiudi`)
     storico_dati.py controlla NN_NOME V     problemi in JSON; exit 1 con errori (REGOLA-STO-01..03)
     storico_dati.py tabella NN_NOME V       controlli/derivazione_<V>.md: obiettivo, punto originale, punto derivato (da derivazioni e registri)
Le versioni ridotte e adattate non entrano nello storico. La prova per assenti (`--tipo assenti`) deve differire da ogni versione dell'anno
nei numeri (esclusi 0, ±1, 2) e nel testo; per le altre prove sovrapposizioni con altre cartelle sono avvisi.
L'anno scolastico va da settembre ad agosto: lo storico non è pluriennale.
"""
import datetime
import json
import re
import sys
from pathlib import Path

import cartelle
import progetto
import regole

BANALI = {"0", "1", "2"}
NUMERO = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?![\w])")
DERIVATE = ("ridotta", "adattata")


def anno_scolastico(data):
    d = datetime.date.fromisoformat(data) if isinstance(data, str) else data
    return f"{d.year}/{(d.year + 1) % 100:02d}" if d.month >= 9 else f"{d.year - 1}/{d.year % 100:02d}"


def _corpo(tex):
    i = tex.find("\\begin{document}")
    return re.sub(r"(?<!\\)%.*", "", tex[i:] if i >= 0 else tex)


def numeri(tex):
    """Numeri non banali dei dati della prova (argomenti di \\um, \\SI, \\num e numeri nel testo e nelle formule)."""
    t = re.sub(r"\\(?:includegraphics|vspace|hspace|setlength)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", _corpo(tex))
    t = re.sub(r"\\begin\{(?:tikzpicture|axis)\}.*?\\end\{(?:tikzpicture|axis)\}", " ", t, flags=re.S)
    trovati = {n.replace(",", ".") for n in NUMERO.findall(t)}
    return sorted(n for n in trovati if n.rstrip("0").rstrip(".") not in BANALI and float(n) not in (0, 1, 2, -1))


def parole(tex):
    t = re.sub(r"\$[^$]*\$|\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", _corpo(tex))
    return re.findall(r"[^\W\d_]+", t.lower())


def similarita(a, b, n=3):
    """Jaccard sugli n-grammi di parole."""
    g = lambda p: {tuple(p[i:i + n]) for i in range(max(0, len(p) - n + 1))}
    x, y = g(a), g(b)
    return len(x & y) / len(x | y) if x | y else 0.0


def _file(c):
    return Path(c).resolve().parent / "_storico" / "dati_usati.json"


def _carica(c):
    f = _file(c)
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def registra(c, v, oggi=None):
    c = Path(c)
    dati = progetto.carica(c)["versioni"][v]
    if dati.get("tipo") in DERIVATE:
        return None
    tex = cartelle.percorso(c, "prova", v).read_text(encoding="utf-8")
    oggi = oggi or datetime.date.today().isoformat()
    s = _carica(c)
    s.setdefault(anno_scolastico(oggi), {})[f"{c.name}/{v}"] = {"data": oggi, "tipo": dati.get("tipo", "ordinaria"), "numeri": numeri(tex), "parole": parole(tex)}
    f = _file(c)
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return f


def _p(regola, severita, posizione, messaggio, correzione):
    return {"regola": regola, "severita": severita, "posizione": posizione, "messaggio": messaggio, "correzione": correzione}


def controlla(c, v, oggi=None):
    c = Path(c)
    dati = progetto.carica(c)["versioni"][v]
    if dati.get("tipo") in DERIVATE:
        return []
    tex = cartelle.percorso(c, "prova", v).read_text(encoding="utf-8")
    mie, mie_parole = set(numeri(tex)), parole(tex)
    assenti = dati.get("tipo") == "assenti"
    out = []
    anno = anno_scolastico(oggi or datetime.date.today())
    for chiave, e in _carica(c).get(anno, {}).items():
        stessa = chiave.split("/")[0] == c.name
        if chiave == f"{c.name}/{v}" or (stessa and not assenti):
            continue
        comuni = mie & set(e["numeri"])
        sim = similarita(mie_parole, e["parole"])
        if assenti:
            if comuni:
                out.append(_p("REGOLA-STO-01", "errore", chiave, f"numeri già usati: {', '.join(sorted(comuni, key=float))}", "Cambia i dati con calc_varianti.cerca_dati(..., escludi_numeri=storico)."))
            if sim >= regole.valori()["similarita_testo_assenti"]:
                out.append(_p("REGOLA-STO-02", "errore", chiave, f"testo simile al {sim:.0%}", "Riscrivi richieste, ordine e contesto: nessun pattern riconoscibile."))
        else:
            if len(comuni) >= max(3, len(mie) // 2):
                out.append(_p("REGOLA-STO-03", "avviso", chiave, f"{len(comuni)} numeri già usati", "Conferma il riuso o cambia i dati."))
            if sim >= regole.valori()["similarita_testo"]:
                out.append(_p("REGOLA-STO-03", "avviso", chiave, f"testo simile al {sim:.0%}", "Conferma il riuso o riscrivi."))
    return out


def dati_esclusi(c, oggi=None):
    """Numeri non banali già usati nell'anno scolastico: per `calc_varianti.cerca_dati(escludi_numeri=...)`."""
    anno = anno_scolastico(oggi or datetime.date.today())
    return {float(n) for e in _carica(c).get(anno, {}).values() for n in e["numeri"]}


def tabella(c, v):
    c = Path(c)
    import registro_evidenze
    base = progetto.carica(c)["versioni"][v].get("base")
    deriv = cartelle.percorso(c, "derivazioni", v)
    mappa = json.loads(deriv.read_text(encoding="utf-8")) if deriv.is_file() else {}
    if not base:
        raise ValueError(f"{v}: versione senza base: nessuna derivazione")
    bc, bv = progetto.dove(c, base)
    orig = {e["ID evidenza"]: e for e in registro_evidenze.read(cartelle.percorso(bc, "registro", bv))}
    righe = ["| Obiettivo | Punto originale | Punto derivato |", "|---|---|---|"]
    for e in registro_evidenze.read(cartelle.percorso(c, "registro", v)):
        fonti = mappa.get(e["ID evidenza"]) or ([e["ID evidenza"]] if e["ID evidenza"] in orig else [])
        righe.append(f"| {e['Descrizione evidenza']} | {', '.join(f'{orig[f]['Esercizio']}{orig[f]['Punto/gruppo'] if orig[f]['Punto/gruppo'] != 'intero' else ''} ({f})' for f in fonti if f in orig) or '—'} | {e['Esercizio']}{e['Punto/gruppo'] if e['Punto/gruppo'] != 'intero' else ''} ({e['ID evidenza']}) |")
    dst = cartelle.percorso(c, "controlli", crea=True) / f"derivazione_{v}.md"
    dst.write_text("\n".join(righe) + "\n", encoding="utf-8")
    return dst


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("registra", "controlla", "tabella"):
        sys.exit(__doc__)
    try:
        if sys.argv[1] == "controlla":
            r = controlla(sys.argv[2], sys.argv[3])
            print(json.dumps(r, ensure_ascii=False, indent=1))
            sys.exit(1 if any(x["severita"] == "errore" for x in r) else 0)
        print((registra if sys.argv[1] == "registra" else tabella)(sys.argv[2], sys.argv[3]))
    except (ValueError, OSError, KeyError) as e:
        sys.exit(f"Errore: {e}")
