#!/usr/bin/env python3
"""Regole didattiche sul registro delle evidenze: ogni problema è {regola, severita, posizione, messaggio, correzione}.

Errori (bloccano): ID consecutivi, verbi vietati, evidenze quasi uguali, tetto COM, tetto di un esercizio, soglia di sufficienza,
tetti per argomento, obiettivi minimi (quote sul totale effettivo). Avvisi: verbo fuori catalogo, lunghezza, più di due azioni, massimo non multiplo di 5. Valori in references/regole.md (`valori()`).
`controlla(righe)` non conosce le quote dei livelli: stanno in registro_evidenze.livelli_problemi.
"""
import difflib
import re

import regole
from regole import problema as _p
import schede

GLOBALE = "Intero elaborato"
GRAFICO = re.compile(r"grafic|tabell|schizz|disegn|figur|diagramm", re.I)
LIVELLI_BASE = ("1", "1A", "2", "2A")
ASPETTI = {"unità": r"unit|cifre", "notazione": r"notazion|simbol|operator|pedic", "grafico": r"grafic|\bassi\b|scala",
           "figura": r"figur|schizz|disegn|diagramm", "formule": r"formul|lettere|sostituzion|passagg|sequenz"}
PASSI = [("rappresenta la situazione", r"situazione|schema|disegn|figur"), ("rappresenta i vettori", r"vettor|forz"),
         ("sceglie il sistema di riferimento", r"sistema di riferimento|\bassi\b"), ("scompone i vettori", r"scompon|component"),
         ("scrive le equazioni per asse", r"equazion\w* (?:per|lungo|di) (?:ogni )?(?:asse|assi|component)|per ogni asse"),
         ("risolve le equazioni", r"risolv|ricav"), ("interpreta il risultato", r"interpret|commenta|spiega|significat")]


def _quota(punti, totale):
    return f"{punti} su {totale} ({round(100 * punti / totale, 1):g}%"


def _stile(righe, v):
    out = []
    ammessi, vietati = set(v["verbi_osservabili"]), set(v["verbi_vietati"])
    for i, r in enumerate(righe, 1):
        eid, d = r["ID evidenza"], r["Descrizione evidenza"].strip()
        if eid != f"E{i:02d}":
            out.append(_p("REGOLA-EVI-02", "errore", eid, f"ID atteso E{i:02d}", "Rinumera con `update`: gli ID sono consecutivi."))
        if r["Max"] % 5:
            out.append(_p("REGOLA-EVI-01", "avviso", eid, f"massimo {r['Max']} non multiplo di 5", "Usa multipli di 10, raramente di 5."))
        verbo = d.split()[0] if d else ""
        if verbo in vietati:
            out.append(_p("REGOLA-EVI-03", "errore", eid, f"«{verbo}» non è osservabile", "Usa un verbo osservabile (Indica, Scrive, Imposta, Calcola…)."))
        elif verbo not in ammessi:
            out.append(_p("REGOLA-EVI-03", "avviso", eid, f"verbo «{verbo}» fuori catalogo", "Usa un verbo di `verbi_osservabili` o aggiungilo al catalogo."))
        if len(d) > v["lunghezza_max"]:
            out.append(_p("REGOLA-EVI-05", "avviso", eid, f"descrizione di {len(d)} caratteri (massimo {v['lunghezza_max']})", "Accorcia o dividi l'evidenza."))
        azioni = sum(1 for w in re.findall(r"\b[A-Za-zàèéìòù]+\b", d) if w.capitalize() in ammessi)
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
    totale = tot(righe)
    for e in esercizi:
        gruppo = [r for r in righe if str(r["Esercizio"]) == e]
        if len(esercizi) >= 3 and tot(gruppo) * 100 > v["tetto_esercizio_pct"] * totale:
            out.append(_p("REGOLA-PES-01", "errore", f"esercizio {e}", f"vale {_quota(tot(gruppo), totale)}, massimo {v['tetto_esercizio_pct']}%)", "Ridistribuisci i punti fra gli esercizi."))
        com = [r for r in gruppo if r["Indicatore"] == "COM"]
        if com and tot(com) * 100 > v["tetto_com_pct"] * tot(gruppo) and not any(GRAFICO.search(r["Descrizione evidenza"]) for r in com):
            out.append(_p("REGOLA-COM-01", "errore", f"esercizio {e}", f"COM vale {tot(com)} su {tot(gruppo)} ({tot(com) / tot(gruppo):.0%}, massimo {v['tetto_com_pct']}%)",
                          "Riduci COM o descrivi un grafico o una tabella costruiti dallo studente."))
    base = sum(r["Max"] for r in righe if r["Livello"] in LIVELLI_BASE)
    if base * 100 < v["soglia_sufficienza_pct"] * totale:
        out.append(_p("REGOLA-PES-02", "errore", "registro", f"livelli 1 e 2 sommano {_quota(base, totale)}, minimo {v['soglia_sufficienza_pct']}%)", "Aumenta le evidenze di livello 1 e 2."))
    return out


def _com(righe, contesto):
    out = []
    com = [r for r in righe if r["Indicatore"] == "COM"]
    for r in com:
        aspetti = {a for a, rx in ASPETTI.items() if re.search(rx, r["Descrizione evidenza"], re.I)}
        r["_aspetti"] = aspetti
        if not aspetti:
            out.append(_p("REGOLA-COM-04", "errore", r["ID evidenza"], "descrizione COM generica: nessun aspetto concreto", "Indica che cosa si osserva: unità, notazione, grafico, figura, formule in lettere."))
        if str(r["Esercizio"]) == GLOBALE and contesto and contesto.get("com") != "globale separata":
            out.append(_p("REGOLA-COM-05", "errore", r["ID evidenza"], "COM globale senza conferma del docente", "Includi la COM negli esercizi o chiedi la conferma: brief com = globale separata."))
    for e in sorted({str(r["Esercizio"]) for r in com} - {GLOBALE}):
        gruppo = [r for r in com if str(r["Esercizio"]) == e]
        for i, a in enumerate(gruppo):
            for b in gruppo[i + 1:]:
                comuni = a["_aspetti"] & b["_aspetti"]
                if comuni:
                    out.append(_p("REGOLA-COM-03", "errore", f"{a['ID evidenza']},{b['ID evidenza']}", f"due COM sullo stesso aspetto: {', '.join(sorted(comuni))}", "Unisci le evidenze COM dell'esercizio."))
                else:
                    out.append(_p("REGOLA-COM-03", "avviso", f"{a['ID evidenza']},{b['ID evidenza']}", "più COM nello stesso esercizio", "La regola generale è una COM per esercizio."))
    for r in com:
        del r["_aspetti"]
    return out


def _sequenza(righe):
    out = []
    for e in sorted({str(r["Esercizio"]) for r in righe} - {GLOBALE}):
        gruppo = [r for r in righe if str(r["Esercizio"]) == e]
        if not any(re.search(r"vettor|scompon", r["Descrizione evidenza"], re.I) for r in gruppo):
            continue
        testo = " ".join(r["Descrizione evidenza"] for r in gruppo)
        esclusi = {int(n) for r in gruppo for n in re.findall(r"passo\s*(\d)\s*escluso", r.get("Note utente", ""), re.I)}
        mancanti = [f"{n}. {nome}" for n, (nome, rx) in enumerate(PASSI, 1) if n not in esclusi and not re.search(rx, testo, re.I)]
        if mancanti:
            out.append(_p("REGOLA-SEQ-02", "avviso", f"esercizio {e}", "passi senza evidenza: " + "; ".join(mancanti), "Aggiungi l'evidenza o scrivi «passo N escluso» nelle note."))
    return out


def calibrazione(righe):
    """Punti dei tre profili dello studente soglia: solo L1, L1 più metà di L2, L1 e L2."""
    somma = lambda *ls: sum(r["Max"] for r in righe if r["Livello"] in ls)
    l1, l2 = somma("1", "1A"), somma("2", "2A")
    return {"solo_L1": l1, "L1_meta_L2": l1 + l2 / 2, "L1_L2": l1 + l2}


def _soglia(righe):
    c, soglia = calibrazione(righe), regole.valori()["soglia_sufficienza_pct"]
    totale = sum(r["Max"] for r in righe)
    out = []
    if c["L1_meta_L2"] * 100 >= soglia * totale:
        out.append(_p("REGOLA-LIV-05", "avviso", "registro", f"livello 1 più metà del 2 vale {c['L1_meta_L2']:g} su {totale} (≥ {soglia}%)", "La prova è facile: già sufficiente chi completa metà del livello 2."))
    if c["L1_L2"] * 100 < soglia * totale:
        out.append(_p("REGOLA-LIV-05", "avviso", "registro", f"livelli 1 e 2 valgono {c['L1_L2']:g} su {totale} (< {soglia}%)", "Chi completa i livelli 1 e 2 non raggiunge la sufficienza."))
    return out


def _argomenti(righe):
    out = []
    totale = sum(r["Max"] for r in righe)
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
        out += [_p("REGOLA-ARG-01", "errore", chiave, f"vale {_quota(x, totale)}, massimo {vin['max']}%)", "Riduci le evidenze di questi argomenti o aggiungi altri argomenti.")
                for chiave, x in conti.items() if x * 100 > vin["max"] * totale]
    return out


def _minimi(righe, v):
    """REGOLA-MIN-01: un'evidenza è «Minimo = sì» solo se sono minimi l'argomento principale dell'esercizio (quello con più punti),
    la sigla argomento e l'eventuale prerequisito; la somma è almeno `minimi_min_pct`% del totale; esclusi laboratorio e griglie d'esame."""
    if {r["Indicatore"] for r in righe} & {"IND", "DAT", "DOC", "ANL", "RAP"}:
        return []
    ammessi = schede.con_minimi()
    minimi = [r for r in righe if r.get("Minimo") == "sì"]
    punti = {}
    for r in righe:
        e = punti.setdefault(str(r["Esercizio"]), {})
        e[r["Sigla argomento"]] = e.get(r["Sigla argomento"], 0) + r["Max"]
    # a parità di punti basta che uno degli argomenti principali sia minimo
    principali = {e: [s for s, x in per.items() if x == max(per.values())] for e, per in punti.items() if e != GLOBALE}
    out = []
    for r in minimi:
        pre, motivi = r.get("Sigla prerequisito", ""), []
        if r["Sigla argomento"] not in ammessi:
            motivi.append(f"l'argomento {r['Sigla argomento']} non è minimo")
        if pre and pre != "matematica" and pre not in ammessi:  # «matematica» non pesa sul Minimo
            motivi.append(f"il prerequisito {pre} non è minimo")
        main = principali.get(str(r["Esercizio"]), [])
        if main and not ammessi.intersection(main):
            motivi.append(f"l'argomento principale dell'esercizio ({', '.join(main)}) non è minimo")
        if motivi:
            out.append(_p("REGOLA-MIN-01", "errore", r["ID evidenza"], "Minimo = sì, ma " + "; ".join(motivi), "Metti no."))
    somma, totale = sum(r["Max"] for r in minimi), sum(r["Max"] for r in righe)
    if somma * 100 < v["minimi_min_pct"] * totale:
        out.append(_p("REGOLA-MIN-01", "errore", "registro", f"le evidenze su obiettivi minimi valgono {_quota(somma, totale)}, almeno {v['minimi_min_pct']}%)",
                      "Segna Minimo = sì sulle voci minime, o sposta punti / aggiungi evidenze minime."))
    return out


def controlla(righe, recupero=False, contesto=None):
    """Problemi delle regole didattiche; per il recupero (NR/PR/R) solo quelle di stile.
    `contesto`: valori del brief (`com`, `calibrazione_soglia`); senza brief niente controlli che ne dipendono."""
    v = regole.valori()
    righe = [dict(r) for r in righe]
    if recupero:
        return _stile(righe, v)
    return (_stile(righe, v) + _pesi(righe, v) + _argomenti(righe) + _minimi(righe, v) + _com(righe, contesto) + _sequenza(righe)
            + (_soglia(righe) if contesto and contesto.get("calibrazione_soglia") == "si" else []))
