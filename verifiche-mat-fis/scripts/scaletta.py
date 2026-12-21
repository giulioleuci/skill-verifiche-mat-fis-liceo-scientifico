#!/usr/bin/env python3
"""Scaletta strutturata: tabella a struttura fissa in scalette/scaletta_<V>.md.

Uso: scaletta.py verifica NN_NOME V     errori (exit 1) e avvisi: tabella, livelli, sigle, dipendenze, tempi, argomenti del brief
     scaletta.py scheletro NN_NOME V    scrive controlli/scheletro_<V>.json: un'evidenza candidata per punto, da completare (anche `progetto.py scaletta …`)
Tabella: | ID | Consegna | Obiettivo | Sigla | Livello | Minimo | Dipendenze | Figura | Supporti | Comprensione | Svolgimento | Controllo |
Una riga di esercizio senza tempi («—») introduce i suoi punti (1a, 1b…); ogni altra riga è un punto con tempi in minuti
(Controllo facoltativo). Dipendenze: ID separati da virgola, «(dato)» se il risultato è fornito. Ultima riga: «Stima N min. Disponibili D min. Margine M min.»
"""
import json
import re
import sys
from pathlib import Path

import brief
import cartelle
import progetto
import regole
import registro_evidenze
import schede

COLONNE = ["ID", "Consegna", "Obiettivo", "Sigla", "Livello", "Minimo", "Dipendenze", "Figura", "Supporti", "Comprensione", "Svolgimento", "Controllo"]
VUOTO = "—"
STIMA = re.compile(r"Stima (\d+) min\. Disponibili (\d+) min\. Margine (-?\d+) min\.")
INDICATORE = [("ARG", r"spiega|giustifica|motiva|dimostra|discuti|argomenta|interpreta|confronta"),
              ("COM", r"rappresenta|disegna|traccia|grafico|schizzo|tabella"),
              ("ANA", r"individua|imposta|scegli|riconosci|identifica|leggi")]


def _celle(riga):
    return [c.strip() for c in riga.strip().strip("|").split("|")]


def leggi(testo):
    """(righe come dict, riga di stima o None). Solleva ValueError se la tabella manca o ha altre colonne."""
    righe = testo.splitlines()
    inizio = next((i for i, r in enumerate(righe) if r.startswith("|") and _celle(r)[:2] == COLONNE[:2]), None)
    if inizio is None or _celle(righe[inizio]) != COLONNE:
        raise ValueError("tabella della scaletta assente o con colonne diverse da: " + " | ".join(COLONNE))
    out = []
    for r in righe[inizio + 2:]:
        if not r.startswith("|"):
            break
        c = _celle(r)
        if len(c) != len(COLONNE):
            raise ValueError(f"riga con {len(c)} celle invece di {len(COLONNE)}: {r[:60]}")
        out.append(dict(zip(COLONNE, c)))
    return out, next((STIMA.search(r) for r in righe if STIMA.search(r)), None)


def _minuti(x, obbligatorio):
    if x == VUOTO and not obbligatorio:
        return 0
    if not x.isdigit() or (obbligatorio and int(x) == 0):
        raise ValueError(f"minuti non validi: {x!r}")
    return int(x)


def analizza(c, v):
    """Struttura verificata: punti (con minuti), intestazioni, errori e avvisi."""
    c = Path(c)
    testo = cartelle.percorso(c, "scaletta", v).read_text(encoding="utf-8")
    dati = progetto.carica(c)
    nomi = cartelle.argomenti(dati.get("preferenze", {}))
    errori, avvisi, punti, viste = [], [], [], set()
    righe, stima = leggi(testo)
    ids = [r["ID"] for r in righe]
    for i, r in enumerate(righe):
        i_d = r["ID"]
        if not re.fullmatch(r"\d+[a-z]?", i_d) or i_d in viste:
            errori.append(f"{i_d}: ID non valido o duplicato (1, 1a, 1b…)")
        viste.add(i_d)
        if r["Livello"] not in ("1", "2", "3"):
            errori.append(f"{i_d}: livello {r['Livello']!r} non valido (1, 2 o 3, senza A)")
        if r["Sigla"] not in nomi:
            errori.append(f"{i_d}: sigla {r['Sigla']!r} non è una sigla delle schede né locale")
        if r["Minimo"] not in registro_evidenze.SI_NO:
            errori.append(f"{i_d}: Minimo è sì (il punto verifica un obiettivo minimo della scheda) o no")
        elif r["Minimo"] == "sì" and r["Sigla"] in nomi and r["Sigla"] not in schede.con_minimi():
            errori.append(f"{i_d}: l'argomento {r['Sigla']} non ha obiettivi minimi nella scheda: Minimo = no")
        if not r["Consegna"] or not r["Obiettivo"]:
            errori.append(f"{i_d}: consegna e obiettivo obbligatori")
        figli = any(x.startswith(i_d) and x != i_d for x in ids) and i_d.isdigit()
        if figli:
            if (r["Comprensione"], r["Svolgimento"]) != (VUOTO, VUOTO):
                errori.append(f"{i_d}: la riga dell'esercizio con punti non ha tempi")
            continue
        try:
            t = (_minuti(r["Comprensione"], True), _minuti(r["Svolgimento"], True), _minuti(r["Controllo"], False))
        except ValueError as e:
            errori.append(f"{i_d}: {e} (comprensione e svolgimento > 0, controllo facoltativo)")
            continue
        r["minuti"] = sum(t)
        punti.append(r)
        for d in [x for x in re.split(r"[,\s]+", r["Dipendenze"]) if x and x != VUOTO]:
            ref = re.sub(r"\(dato\)", "", d)
            if ref not in ids[:i]:
                errori.append(f"{i_d}: dipende da {ref}, che non precede il punto")
            elif "(dato)" not in d:
                avvisi.append(f"{i_d}: dipende dal risultato di {ref} senza dato fornito: errore trascinato, scelta da confermare col docente")
    totale = sum(p["minuti"] for p in punti)
    durata = dati["versioni"][v]["durata_minuti"]
    if stima is None:
        errori.append("manca la riga «Stima N min. Disponibili D min. Margine M min.»")
    elif tuple(map(int, stima.groups())) != (totale, durata, durata - totale):
        errori.append(f"stima dichiarata {stima[0]} diversa dalla somma dei tempi: {totale} min su {durata} min (margine {durata - totale})")
    if totale > durata:
        errori.append(f"sforamento: {totale} min su {durata} min disponibili")
    # quote dei livelli sui minuti (REGOLA-LIV-01); avvisi finché la Fase 2 non le rende bloccanti
    quote = {n: round(100 * sum(p["minuti"] for p in punti if p["Livello"] == n) / totale, 1) if totale else 0 for n in "123"}
    if totale and not (20 <= quote["1"] <= 25 and 10 <= quote["3"] <= 20):
        avvisi.append(f"quote dei livelli sui minuti L1 {quote['1']}% L2 {quote['2']}% L3 {quote['3']}%: attese L1 20–25%, L3 10–20% (REGOLA-LIV-01)")
    if totale:
        minimi = round(100 * sum(p["minuti"] for p in punti if p["Minimo"] == "sì") / totale)
        if minimi < 60:
            avvisi.append(f"punti su obiettivi minimi: {minimi}% dei minuti; nel registro valgono almeno 600 punti su 1000 (REGOLA-MIN-01)")
    if cartelle.percorso(c, "brief").is_file():
        confermati = {s for s in re.findall(r"[a-z0-9_]+", str(brief.valori(c).get("argomenti", ""))) if s in nomi}
        errori += [f"argomento confermato {s} assente dalla scaletta" for s in sorted(confermati - {r["Sigla"] for r in righe})]
    if cartelle.percorso(c, "registro", v).is_file():
        righe_reg = registro_evidenze.read(cartelle.percorso(c, "registro", v))
        ev = {(str(e["Esercizio"]), p.strip()) for e in righe_reg for p in e["Punto/gruppo"].split(",")}
        for p in punti:
            n, lettera = re.match(r"(\d+)(.*)", p["ID"]).groups()
            if not {(n, lettera), (n, "intero")} & ev:
                avvisi.append(f"punto {p['ID']} senza evidenze nel registro")
        media = {}
        for p in punti:
            n, lettera = re.match(r"(\d+)(.*)", p["ID"]).groups()
            rs = [e for e in righe_reg if lettera and str(e["Esercizio"]) == n and lettera in {x.strip() for x in e["Punto/gruppo"].split(",")}]
            if rs:
                media[p["ID"]] = (int(p["Livello"]), sum(int(e["Livello"][0]) * e["Max"] for e in rs) / sum(e["Max"] for e in rs))
        for i, (a_id, (la, ma)) in enumerate(media.items()):
            for b_id, (lb, mb) in list(media.items())[i + 1:]:
                if re.match(r"\d+", a_id)[0] == re.match(r"\d+", b_id)[0] and (la - lb) * (ma - mb) < 0:
                    avvisi.append(f"REGOLA-LIV-04: {a_id} (livello {la}) e {b_id} (livello {lb}) hanno evidenze in ordine inverso (medie {ma:.1f} e {mb:.1f})")
    return {"punti": punti, "righe": righe, "minuti": totale, "durata": durata, "quote": quote, "errori": errori, "avvisi": avvisi}


def verifica(c, v):
    r = analizza(c, v)
    return {k: r[k] for k in ("errori", "avvisi", "minuti", "durata", "quote")}


def scheletro(c, v):
    """Un'evidenza candidata per punto: indicatore suggerito dal verbo della consegna, Max da assegnare."""
    r = analizza(c, v)
    if r["errori"]:
        raise ValueError("scaletta non valida: " + "; ".join(r["errori"]))
    nomi = cartelle.argomenti(progetto.carica(c).get("preferenze", {}))
    out = []
    for n, p in enumerate(r["punti"], 1):
        esercizio, punto = re.match(r"(\d+)(.*)", p["ID"]).groups()
        ind = next((i for i, rx in INDICATORE if re.search(rx, p["Consegna"] + " " + p["Obiettivo"], re.I)), "SVI")
        out.append({"ID evidenza": f"E{n:02d}", "Esercizio": int(esercizio), "Punto/gruppo": punto or "intero", "Indicatore": ind,
                    "Sigla argomento": p["Sigla"], "Minimo": p["Minimo"], "Max": None, "Descrizione evidenza": p["Obiettivo"],
                    "Nome completo argomento": nomi[p["Sigla"]], "Livello": p["Livello"]})
    dst = cartelle.percorso(c, "controlli", crea=True) / f"scheletro_{v}.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dst


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("verifica", "scheletro"):
        sys.exit(__doc__)
    try:
        if sys.argv[1] == "scheletro":
            print(scheletro(sys.argv[2], sys.argv[3]))
        else:
            r = verifica(sys.argv[2], sys.argv[3])
            print(json.dumps(r, ensure_ascii=False, indent=2))
            sys.exit(1 if r["errori"] else 0)
    except (ValueError, OSError, KeyError) as e:
        sys.exit(f"Errore: {e}")
