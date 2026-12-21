#!/usr/bin/env python3
"""Regole didattiche sul registro delle evidenze: ogni problema è {regola, severita, posizione, messaggio, correzione}.

Errori (bloccano): ID consecutivi, verbi vietati, evidenze quasi uguali, tetto COM, tetto di un esercizio, soglia di sufficienza,
tetti per argomento. Avvisi: verbo fuori catalogo, lunghezza, più di due azioni. Valori in references/regole.json (`valori()`).
`controlla(righe)` non conosce le quote dei livelli: stanno in registro_evidenze.livelli_problemi.
"""
import difflib
import re

import regole
import schede

GLOBALE = "Intero elaborato"
GRAFICO = re.compile(r"grafic|tabell|schizz|disegn|figur|diagramm", re.I)
LIVELLI_BASE = ("1", "1A", "2", "2A")


def _p(regola, severita, posizione, messaggio, correzione):
    return {"regola": regola, "severita": severita, "posizione": posizione, "messaggio": messaggio, "correzione": correzione}


def _stile(righe, v):
    out = []
    ammessi, vietati = set(v["verbi_osservabili"]), set(v["verbi_vietati"])
    for i, r in enumerate(righe, 1):
        eid, d = r["ID evidenza"], r["Descrizione evidenza"].strip()
        if eid != f"E{i:02d}":
            out.append(_p("REGOLA-EVI-02", "errore", eid, f"ID atteso E{i:02d}", f"Rinumera con `update`: gli ID sono consecutivi."))
        verbo = d.split()[0] if d else ""
        if verbo in vietati:
            out.append(_p("REGOLA-EVI-03", "errore", eid, f"«{verbo}» non è osservabile", "Usa un verbo di ciò che lo studente scrive, calcola o rappresenta (Indica, Scrive, Imposta…)."))
        elif verbo not in ammessi:
            out.append(_p("REGOLA-EVI-03", "avviso", eid, f"verbo «{verbo}» fuori catalogo", "Usa un verbo di `verbi_osservabili` o aggiungilo al catalogo."))
        if len(d) > v["lunghezza_max"]:
            out.append(_p("REGOLA-EVI-05", "avviso", eid, f"descrizione di {len(d)} caratteri (massimo {v['lunghezza_max']})", "Accorcia o dividi l'evidenza."))
        azioni = sum(1 for w in re.findall(r"\b[A-Za-zàèéìòù]+\b", d) if w.capitalize() in ammessi or w in {x.lower() for x in ammessi})
        if azioni > v["azioni_max"]:
            out.append(_p("REGOLA-EVI-05", "avviso", eid, f"{azioni} azioni (massimo {v['azioni_max']})", "Dividi in evidenze distinte."))
    for e in sorted({str(r["Esercizio"]) for r in righe}):
        gruppo = [r for r in righe if str(r["Esercizio"]) == e]
        for i, a in enumerate(gruppo):
            for b in gruppo[i + 1:]:
                x = difflib.SequenceMatcher(None, a["Descrizione evidenza"].lower(), b["Descrizione evidenza"].lower()).ratio()
                if x >= v["similarita_max"]:
                    out.append(_p("REGOLA-EVI-04", "errore", f"{a['ID evidenza']},{b['ID evidenza']}", f"descrizioni simili al {x:.0%}", "Unisci le evidenze o distingui l'azione valutata."))
    return out


def _pesi(righe, v):
    out = []
    esercizi = sorted({str(r["Esercizio"]) for r in righe} - {GLOBALE})
    tot = lambda rs: sum(r["Max"] for r in rs)
    for e in esercizi:
        gruppo = [r for r in righe if str(r["Esercizio"]) == e]
        if len(esercizi) >= 3 and tot(gruppo) > v["tetto_esercizio"]:
            out.append(_p("REGOLA-PES-01", "errore", f"esercizio {e}", f"vale {tot(gruppo)} punti (massimo {v['tetto_esercizio']})", "Ridistribuisci i punti fra gli esercizi."))
        com = [r for r in gruppo if r["Indicatore"] == "COM"]
        if com and tot(com) * 100 > v["tetto_com_pct"] * tot(gruppo) and not any(GRAFICO.search(r["Descrizione evidenza"]) for r in com):
            out.append(_p("REGOLA-COM-01", "errore", f"esercizio {e}", f"COM vale {tot(com)} su {tot(gruppo)} ({tot(com) / tot(gruppo):.0%}, massimo {v['tetto_com_pct']}%)",
                          "Riduci COM o descrivi un grafico o una tabella costruiti dallo studente."))
    base = sum(r["Max"] for r in righe if r["Livello"] in LIVELLI_BASE)
    if base < v["soglia_sufficienza"]:
        out.append(_p("REGOLA-PES-02", "errore", "registro", f"livelli 1 e 2 sommano {base} (minimo {v['soglia_sufficienza']})", "Aumenta le evidenze di livello 1 e 2."))
    return out


def _argomenti(righe):
    out = []
    punti = {}
    for r in righe:
        if r["Sigla argomento"] != "TRASVERSALE":
            punti[r["Sigla argomento"]] = punti.get(r["Sigla argomento"], 0) + r["Max"]
    for vin in schede.vincoli():
        sigle = set(vin["sigle"])
        presenti = sigle & set(punti)
        if not presenti or (vin.get("se_presenti") and not set(vin["se_presenti"]) & set(punti)):
            continue
        if vin.get("solo_con_altri") and not set(punti) - sigle:
            continue
        conti = {s: punti[s] for s in presenti} if vin["per"] == "ciascuna" else {", ".join(sorted(presenti)): sum(punti[s] for s in presenti)}
        out += [_p("REGOLA-ARG-01", "errore", chiave, f"vale {x} punti (massimo {vin['max']})", "Riduci le evidenze di questi argomenti o aggiungi altri argomenti.")
                for chiave, x in conti.items() if x > vin["max"]]
    return out


def controlla(righe, recupero=False):
    """Problemi delle regole didattiche; per il recupero (NR/PR/R) solo quelle di stile."""
    v = regole.valori()
    righe = [r for r in righe]
    return _stile(righe, v) + ([] if recupero else _pesi(righe, v) + _argomenti(righe))
