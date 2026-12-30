#!/usr/bin/env python3
"""Registro da 1 a 50 evidenze, totale libero (REGOLA-EVI-01); JSON: lista di oggetti COLS.

Sigla argomento: sigle locali confermate o delle schede (references/schede), con il nome della scheda in
Nome completo argomento. ID evidenza: stringa non vuota senza spazi esterni. ID evidenza
è assegnato dall'autore; nelle revisioni rinumerate serve una mappa delle azioni.
Esercizio: testo non vuoto o intero positivo; Punto/gruppo: testo non vuoto
("intero" per quesiti singoli). Max: intero positivo. Gli altri campi sono
testi non vuoti; Note utente è una stringa opzionale.
Sigla prerequisito (facoltativa, a destra di Max): argomento pregresso su cui si appoggia il passaggio (REGOLA-PRE-01): sigla delle
schede o locale, oppure «matematica» per i calcoli matematici in fisica; diversa dalla sigla argomento, vuota nelle TRASVERSALE.
Una sigla argomento già presente in un'altra verifica della stessa classe è un avviso (REGOLA-ARG-02).

Livello: 1, 1A, 2, 2A, 3, 3A (A = accesso); --classe basso|medio|alto verifica
L1 20-25%, L3 10-20%, ogni A >= 30% del proprio livello; per esercizio (esclusa
"Intero elaborato"): per ogni livello presente una A, e una non A per i livelli 2 e 3.

Griglie d'esame (solo su richiesta del docente), --griglia matematica|fisica|mista|laboratorio:
quota di ogni indicatore sul totale come nel quadro
ministeriale (5/6/5/4 su 20), tolleranza 2,5 punti percentuali. Senza --griglia: IND => matematica,
DAT => fisica/mista, DOC/ANL/RAP => laboratorio (20/30/20/20/10%), altrimenti ordinaria (ANA/SVI/ARG/COM, quote libere).

write crea senza sovrascrivere; update conserva note per ID e blocca eliminazioni
di ID annotati o note in conflitto: archiviare e gestire esplicitamente le note
nel registro prima di riprovare. Accorpamenti/separazioni richiedono nuovi ID e
tracciamento esplicito della derivazione nella revisione.

Uso: registro_evidenze.py write|update NN_NOME ID --classe basso|medio|alto   registri/evidenze_<ID>.json -> registri/registro_<ID>.ods
     registro_evidenze.py check NN_NOME ID --classe basso|medio|alto
"""
import argparse
from collections import Counter
from io import BytesIO
from itertools import combinations
import json
import os
from pathlib import Path
import sys
import tempfile

import brief
import cartelle
import regole
import regole_didattiche
import tabelle
from regole_didattiche import GLOBALE

TRASVERSALE = ("TRASVERSALE", "Competenze trasversali")
PREREQUISITO = "Sigla prerequisito"
MATEMATICA = "matematica"  # sigla ammessa solo come prerequisito

COLS = ["ID evidenza", "Esercizio", "Punto/gruppo", "Indicatore", "Sigla argomento", "Max",
        "Descrizione evidenza", "Nome completo argomento", "Livello", "Note utente", "Minimo", PREREQUISITO]
OPZIONALI = ("Livello", "Minimo", PREREQUISITO)  # colonne assenti nei registri precedenti: leggibili, «Minimo» vale «no»
SI_NO = ("sì", "no")
# Ordine delle colonne nel foglio: ID, Descrizione, Esercizio, Indicatore, Sigla argomento, Max e Sigla prerequisito adiacenti
# in quest'ordine; poi le percentuali, Punto/gruppo e il resto.
# COLS resta l'ordine dei campi del JSON; i fogli con l'ordine di COLS si leggono ancora.
FOGLIO = ["ID evidenza", "Descrizione evidenza", "Esercizio", "Indicatore", "Sigla argomento", "Max", PREREQUISITO,
          "Punto/gruppo", "Nome completo argomento", "Livello", "Minimo", "Note utente"]

# Livello 1/2/3 di difficoltà dell'evidenza; "A" = di accesso (svolgibile anche da chi non completa la richiesta).
LIVELLI = ("1", "1A", "2", "2A", "3", "3A")
# Percentuali bersaglio L1-L2-L3 per livello classe. Intervalli duri: L1 20-25%, L3 10-20%.
BERSAGLIO = {k: tuple(v) for k, v in regole.valori()["bersaglio"].items()}  # references/regole.md

# Indicatori ammessi e quota % sul totale (None = libero). Mista = fisica.
GRIGLIE = {
    "ordinaria": dict.fromkeys(("ANA", "SVI", "ARG", "COM")),
    "matematica": {"ANA": 25, "IND": 30, "SVI": 25, "ARG": 20},
    "fisica": {"ANA": 25, "SVI": 30, "DAT": 25, "ARG": 20},
}
GRIGLIE["mista"] = GRIGLIE["fisica"]
# Laboratorio di fisica (REGOLA-LAB-01): cinque voci, quote di default
GRIGLIE["laboratorio"] = {"DOC": 20, "ANL": 30, "RAP": 20, "ARG": 20, "COM": 10}
TOLLERANZA = 2.5  # punti percentuali: con numeri tondi e totale libero la quota esatta è spesso irraggiungibile


def _griglia(rows, griglia):
    if griglia:
        return GRIGLIE[griglia]
    ind = {r.get("Indicatore") for r in rows if isinstance(r, dict)}
    return GRIGLIE["matematica" if "IND" in ind else "fisica" if "DAT" in ind else "laboratorio" if ind & {"DOC", "ANL", "RAP"} else "ordinaria"]


# Colonne calcolate inserite dopo Max (o dopo Sigla prerequisito) nel foglio (non fanno parte dello schema JSON).
PCT_COLS = ["% esercizio", "% verifica"]

# Intestazioni attese per tutti i formati supportati in lettura: (has_pct, span, colonne logiche, intestazione).
# Le percentuali stanno dopo Max o Sigla prerequisito; «Descrizione evidenza» occupa `span` celle (4 se unite).
def _intestazione(cols, has_pct, span):
    h, prima_pct = [], PREREQUISITO if PREREQUISITO in cols and cols.index(PREREQUISITO) == cols.index("Max") + 1 else "Max"
    for c in cols:
        h.append(c)
        if c == prima_pct and has_pct:
            h += PCT_COLS
        if c == "Descrizione evidenza":
            h += [None] * (span - 1)
    return h


_HEADERS = [(pct, span, cols, _intestazione(cols, pct, span))
            for base in (FOGLIO, COLS) for n in range(len(OPZIONALI) + 1) for omessi in combinations(OPZIONALI, n)
            for cols in ([c for c in base if c not in omessi],)
            for pct in (True, False) for span in (4, 1)]


def _foglio(header, righe):
    """Foglio ODS del registro: tema scuro, descrizione unita su 4 celle, percentuali dopo Max."""
    larghezze = [12, 15, 15, 15, 15, 12, 12, 16, 8, 18, 8, 8, 20, 20, 8, 8, 18]
    max_col, desc_col = header.index("Max") + 1, header.index("Descrizione evidenza") + 1
    es = header.index("Esercizio")
    separatori = {n for n, (riga, dopo) in enumerate(zip(righe, [*righe[1:], None]), 2)
                  if dopo is None or str(dopo[es]) != str(riga[es])}  # ultima riga di ogni esercizio
    centrate = {"ID evidenza", "Esercizio", "Indicatore", "Max", "Livello", "Minimo", *PCT_COLS}
    f = tabelle.Foglio("Registro", [header, *righe], stile="scuro", blocca=(1, 0),
                       larghezze=dict(enumerate(larghezze, 1)),
                       centrate={i for i, h in enumerate(header, 1) if h in centrate},
                       mono={max_col}, percentuali={header.index(c) + 1 for c in PCT_COLS},
                       altezze={1: 28}, separatori=separatori)
    f.unite = {f"{tabelle.colonna(desc_col)}{n}:{tabelle.colonna(desc_col + 3)}{n}" for n in range(1, len(righe) + 2)}
    larghezza = sum(larghezze[desc_col - 1: desc_col + 2])
    for n, riga in enumerate(righe, 2):
        righe_testo = max(1, (len(str(riga[desc_col - 1] or "")) + larghezza - 1) // larghezza)
        f.altezze[n] = min(60, max(18, righe_testo * 12))
    return f


def _error(row, column, problem):
    raise ValueError(f"riga {row}, colonna '{column}': {problem}")


def validate(rows, row_numbers=None, livelli=True, griglia=None, nomi=None):
    """Valida il JSON o le righe del foglio; restituisce copie con Note utente presente."""
    if not isinstance(rows, list):
        _error(1, "registro", "attesa una lista di oggetti")
    if not 1 <= len(rows) <= 50:
        _error(1, "ID evidenza", "servono da 1 a 50 evidenze")
    ids, topics, names, result = set(), {}, {}, []
    if nomi is None:
        nomi = cartelle.argomenti({})
    ammessi = _griglia(rows, griglia)
    for number, row in zip(row_numbers or range(2, len(rows) + 2), rows):
        if not isinstance(row, dict):
            _error(number, "registro", "atteso un oggetto con le colonne del registro")
        for column in row.keys() - COLS:
            _error(number, column, "colonna sconosciuta")
        for column in COLS:
            if column == PREREQUISITO:  # facoltativa: controllata più sotto
                continue
            if column == "Livello" and not livelli:
                continue
            if column == "Minimo":
                if row.get(column, "no") not in SI_NO:
                    _error(number, column, "ammessi sì o no (sì = verifica un obiettivo minimo della scheda)")
                continue
            value = row.get(column, "" if column == "Note utente" else None)
            if column == "Livello":
                if value not in LIVELLI:
                    _error(number, column, "ammessi 1, 1A, 2, 2A, 3, 3A (A = accesso)")
                continue
            if column == "Max":
                if type(value) is not int or value <= 0:
                    _error(number, column, "deve essere un intero positivo")
            elif column == "Esercizio" and type(value) is int and value > 0:
                continue
            elif not isinstance(value, str) or (column != "Note utente" and not value.strip()):
                _error(number, column, "testo obbligatorio non vuoto" if column != "Note utente" else "attesa una stringa")
            elif len(value) > 32767 or tabelle.ILLEGALI.search(value):
                _error(number, column, "testo non rappresentabile in una cella del foglio")
            if column in ("ID evidenza", "Sigla argomento") and value != value.strip():
                _error(number, column, "ID senza spazi iniziali o finali")
        if row["Indicatore"] not in ammessi:
            _error(number, "Indicatore", f"ammessi {', '.join(ammessi)}")
        eid, tid, name = row["ID evidenza"], row["Sigla argomento"], row["Nome completo argomento"].strip()
        if eid in ids:
            _error(number, "ID evidenza", f"ID duplicato: {eid}")
        if tid == TRASVERSALE[0]:
            if str(row["Esercizio"]) != GLOBALE:
                _error(number, "Sigla argomento", f"{tid} è riservata alle evidenze con Esercizio {GLOBALE!r}")
            if name != TRASVERSALE[1]:
                _error(number, "Nome completo argomento", f"per la sigla {tid} il nome è {TRASVERSALE[1]!r}")
        elif tid not in nomi:
            _error(number, "Sigla argomento", f"{tid!r} non è una sigla delle schede (references/schede): `calcoli.py ricette` le elenca")
        elif name != nomi[tid]:
            _error(number, "Nome completo argomento", f"per la sigla {tid} il nome atteso è: {nomi[tid]!r}")
        if tid in topics and topics[tid] != name:
            _error(number, "Nome completo argomento", f"Sigla argomento {tid} associata a nomi diversi")
        if name in names and names[name] != tid:
            _error(number, "Sigla argomento", f"nome argomento già associato a {names[name]}")
        pre = row.get(PREREQUISITO) or ""
        if not isinstance(pre, str) or pre != pre.strip():
            _error(number, PREREQUISITO, "attesa una sigla senza spazi, oppure vuoto")
        if pre:
            if tid == TRASVERSALE[0]:
                _error(number, PREREQUISITO, f"le evidenze {tid} non hanno prerequisito")
            if pre == tid:
                _error(number, PREREQUISITO, "il prerequisito è un argomento pregresso, diverso dalla sigla argomento")
            if pre != MATEMATICA and pre not in nomi:
                _error(number, PREREQUISITO, f"{pre!r} non è una sigla delle schede né {MATEMATICA!r}")
        ids.add(eid)
        topics[tid], names[name] = name, tid
        result.append({**row, "Note utente": row.get("Note utente", ""), "Livello": row.get("Livello"), "Minimo": row.get("Minimo", "no"),
                       PREREQUISITO: pre})
    totale = sum(row["Max"] for row in result)
    for ind, quota in ammessi.items():
        punti = sum(row["Max"] for row in result if row["Indicatore"] == ind)
        if quota is not None and abs(punti * 100 - quota * totale) > TOLLERANZA * totale:
            _error(1, "Max", f"griglia d'esame: {ind} vale {punti} su {totale} ({100 * punti / totale:.1f}%, atteso {quota}% ± 2,5)")
    return result


def read(path, griglia=None):
    """Legge e valida il registro; restituisce list[dict] senza stampare."""
    return _read(path, griglia)[0]


def _read(path, griglia=None, origine=None):
    try:
        ws = tabelle.apri(path).attivo
    except (ValueError, IndexError) as error:
        raise ValueError(f"registro non valido: {error}") from error
    header = ws.intestazione()
    # Rileva formato: colonne percentuale presenti e ampiezza merge di Descrizione evidenza.
    match = next(((hp, sp, cols, h) for hp, sp, cols, h in _HEADERS if header == h), None)
    if match is None:
        _error(1, "intestazioni", f"schema non valido; colonne richieste: {', '.join(FOGLIO)}. Nessuna migrazione automatica")
    has_pct, span, cols, _ = match
    desc_col = header.index("Descrizione evidenza") + 1  # 1-based
    last = tabelle.colonna(desc_col - 1 + span)
    desc_letter = tabelle.colonna(desc_col)
    rows, numbers = [], []
    expected_merges = {f"{desc_letter}1:{last}1"} if span > 1 else set()
    for number in range(2, ws.max_row + 1):
        cells = ws.righe[number - 1] + [None] * (len(header) - len(ws.righe[number - 1]))
        if all(cell in (None, "") for cell in cells):
            continue
        if span > 1:
            expected_merges.add(f"{desc_letter}{number}:{last}{number}")
        row = {}
        # Legge per nome di colonna: salta le colonne percentuale e le celle unite di Descrizione.
        for column, (index, cell) in ((h, ic) for h, ic in zip(header, enumerate(cells, 1)) if h in cols):
            if (number, index) in ws.formule:
                _error(number, column, "formule ed errori del foglio non ammessi")
            row[column] = "" if column in ("Note utente", PREREQUISITO) and cell is None else cell
        rows.append(row)
        numbers.append(number)
    if ws.unite != expected_merges:
        _error(1, "celle unite", "le celle unite non corrispondono al formato previsto")
    return validate(rows, numbers, livelli="Livello" in cols, griglia=griglia,
                    nomi=cartelle.nomi_file(origine or path)), numbers


def _source(src, griglia=None):
    with open(src, encoding="utf-8") as source:
        return validate(json.load(source), griglia=griglia, nomi=cartelle.nomi_file(src))


def _save(rows, dst, previous=None, griglia=None):
    dst = Path(dst)

    # Totali per esercizio usati per le percentuali indicative.
    exercise_totals: dict = {}
    for row in rows:
        ex = str(row["Esercizio"])
        exercise_totals[ex] = exercise_totals.get(ex, 0) + row["Max"]

    header = _intestazione(FOGLIO, True, 4)
    totale = sum(exercise_totals.values())
    righe = []
    for row in rows:
        calcolate = {"% esercizio": round(row["Max"] / exercise_totals[str(row["Esercizio"])] * 100),
                     "% verifica": round(row["Max"] / totale * 100)}
        righe.append([calcolate[h] if h in calcolate else row[h] if h else None for h in header])
    libro = tabelle.Libro([_foglio(header, righe)])
    fd, temporary = tempfile.mkstemp(prefix=f".{dst.name}.", suffix=".ods", dir=dst.parent)
    os.close(fd)
    try:
        libro.salva(temporary)
        read(temporary, griglia)
        if previous is None:
            os.link(temporary, dst)  # Pubblicazione atomica senza sovrascrivere, anche in caso di concorrenza.
        else:
            if dst.is_symlink() or dst.read_bytes() != previous:
                raise ValueError("registro cambiato durante l'aggiornamento; rileggere e riprovare")
            os.replace(temporary, dst)
    finally:
        Path(temporary).unlink(missing_ok=True)


def livelli_problemi(rows, classe):
    """Quote, accesso e livelli per esercizio (REGOLA-LIV-01..03): (riepilogo, problemi come in regole_didattiche)."""
    if any(row["Livello"] is None for row in rows):
        raise ValueError("registro senza colonna Livello: aggiungerla con update")
    punti = lambda *ls: sum(row["Max"] for row in rows if row["Livello"] in ls)
    tot = {n: punti(n, n + "A") for n in "123"}
    acc = {n: punti(n + "A") for n in "123"}
    totale = sum(row["Max"] for row in rows)
    pct = {n: 100 * tot[n] / totale for n in "123"}
    riepilogo = [f"classe {classe}: " + ", ".join(
        f"L{n}={round(pct[n], 1):g}% (bersaglio {t}%)" + (" AVVISO scostamento > 2,5 punti" if abs(pct[n] - t) > 2.5 else "")
        for n, t in zip("123", BERSAGLIO[classe])),
        "accesso: " + ", ".join(f"{n}A={acc[n] / tot[n] * 100 if tot[n] else 0:.0f}% di L{n}" for n in "123")]
    p = regole.problema
    avvisi = []
    if not 20 * totale <= tot["1"] * 100 <= 25 * totale:
        avvisi.append(p("REGOLA-LIV-01", "avviso", "registro", f"L1 deve valere 20-25% del totale (ora {round(pct['1'], 1):g}%)", "Non cambiare il livello di evidenze già scritte: aggiungi o riscrivi l'evidenza di L1."))
    if not 10 * totale <= tot["3"] * 100 <= 20 * totale:
        avvisi.append(p("REGOLA-LIV-01", "avviso", "registro", f"L3 deve valere 10-20% del totale (ora {round(pct['3'], 1):g}%)", "Non cambiare il livello di evidenze già scritte: aggiungi o riscrivi l'evidenza di L3."))
    for n in "123":
        if tot[n] and acc[n] * 10 < tot[n] * 3:
            avvisi.append(p("REGOLA-LIV-02", "avviso", f"livello {n}", f"le evidenze di accesso {n}A devono valere almeno il 30% di L{n} (ora {acc[n] / tot[n] * 100:.0f}%)", "Non promuovere evidenze già scritte: aggiungi o riscrivi l'evidenza di accesso."))
    for es in sorted({str(row["Esercizio"]) for row in rows} - {GLOBALE}):
        liv = {row["Livello"] for row in rows if str(row["Esercizio"]) == es}
        for n in "123":
            if liv & {n, n + "A"} and n + "A" not in liv:
                avvisi.append(p("REGOLA-LIV-03", "avviso", f"esercizio {es}", f"livello {n} senza evidenza {n}A di accesso", f"Aggiungi un'evidenza {n}A."))
            if n in "23" and n + "A" in liv and n not in liv:
                avvisi.append(p("REGOLA-LIV-03", "avviso", f"esercizio {es}", f"livello {n} senza evidenza {n} non di accesso", f"Aggiungi un'evidenza {n}."))
    return riepilogo, avvisi


def doppioni(c, rows):
    """REGOLA-ARG-02 (avviso): sigle argomento già presenti nel registro di un'altra verifica della stessa classe.
    Le cartelle agganciate con `--base` (assenti, adattate, recuperi) sono la stessa verifica."""
    sigle = {r["Sigla argomento"] for r in rows} - {TRASVERSALE[0]}

    def radici(d):
        basi = (v.get("base") for v in cartelle.progetto(d).get("versioni", {}).values())
        return {d.name} | {b.split("/")[0] for b in basi if b and "/" in b}

    def anno(d):
        return str(brief.valori(d).get("anno_classe", "")) if cartelle.percorso(d, "brief").is_file() else ""

    mie, mio_anno, out = radici(c), anno(c), []
    for d in sorted(c.resolve().parent.iterdir()):
        registri = sorted(d.glob("registri/registro_*.ods"))
        if d.name == c.resolve().name or not cartelle.NN.match(d.name) or not registri or not (d / "progetto.json").is_file() or mie & radici(d):
            continue
        if mio_anno and anno(d) and anno(d) != mio_anno:
            continue
        for f in registri:
            try:
                altre = {r["Sigla argomento"] for r in _read(f)[0]}
            except (ValueError, OSError):
                continue  # registro di uno schema superato: non confrontabile
            out += [regole.problema("REGOLA-ARG-02", "avviso", s, f"sigla argomento già verificata in {d.name}",
                                    "Stessa verifica: --base. Altrimenti altra sigla o, per ripasso, il prerequisito.")
                    for s in sorted(sigle & altre)]
    return [x for i, x in enumerate(out) if x not in out[:i]]


def verifica_regole(path, rows, classe, didattiche=True):
    """Quote dei livelli e regole didattiche: stampa il riepilogo e i problemi in JSON; ValueError se ci sono errori."""
    if classe not in BERSAGLIO:
        raise ValueError("Chiedi il livello della classe e indica --classe basso|medio|alto")
    c = Path(path).parent.parent
    recupero = False
    if (c / "progetto.json").is_file():
        versione = Path(path).stem.removeprefix("registro_")
        recupero = cartelle.progetto(c).get("versioni", {}).get(versione, {}).get("finalita") == "recupero"
    contesto = brief.verifica(c)["valori"] if cartelle.percorso(c, "brief").is_file() else None
    problemi = regole_didattiche.controlla(rows, recupero, contesto) if didattiche else []
    if didattiche and not recupero and (c / "progetto.json").is_file():
        problemi += doppioni(c, rows)
    if recupero:
        print("Recupero NR/PR/R: quote ordinarie escluse")
    else:
        riepilogo, quote = livelli_problemi(rows, classe)
        print(*riepilogo, sep="\n")
        problemi = quote + problemi
    if problemi:
        print("regole didattiche: " + json.dumps(problemi, ensure_ascii=False, indent=1))
    errori = [x for x in problemi if x["severita"] == "errore"]
    if errori:
        raise ValueError("; ".join(f"{x['regola']} {x['posizione']}: {x['messaggio']}" for x in errori))
    return problemi


def write(src, dst, classe, griglia=None):
    """Crea un nuovo registro; una destinazione esistente è sempre rifiutata."""
    if os.path.lexists(dst):
        raise FileExistsError(f"destinazione già esistente: {dst}; usare update per aggiornarla")
    c = Path(dst).parent.parent
    if (c / "progetto.json").is_file() and cartelle.progetto(c).get("versioni", {}).get(Path(dst).stem.removeprefix("registro_"), {}).get("finalita") == "recupero":
        raise ValueError("il registro del recupero non si genera (REGOLA-REC-04): usa la griglia NR/PR/R")
    rows = _source(src, griglia)
    verifica_regole(dst, rows, classe, didattiche=False)
    _save(rows, dst, griglia=griglia)


def update(src, dst, classe, griglia=None, note=None):
    """Aggiorna esplicitamente conservando tutte le note per ID evidenza."""
    dst = Path(dst)
    if dst.is_symlink():
        raise ValueError("update richiede un registro regolare, non un collegamento simbolico")
    previous = dst.read_bytes()
    old_rows, numbers = _read(BytesIO(previous), origine=dst)
    rows = _source(src, griglia)
    verifica_regole(dst, rows, classe, didattiche=False)
    by_id = {row["ID evidenza"]: row for row in rows}
    mappa_note = note or {}
    annotati = {r["ID evidenza"] for r in old_rows if r["Note utente"]}
    if mappa_note.keys() - annotati or set(mappa_note.values()) - by_id.keys():
        raise ValueError("--nota richiede un ID annotato e una destinazione esistente")
    azione = ("Esercizio", "Punto/gruppo", "Indicatore", "Sigla argomento",
              "Nome completo argomento", "Descrizione evidenza")
    destinazioni = set()
    for number, old in zip(numbers, old_rows):
        nota, eid = old["Note utente"], old["ID evidenza"]
        if not nota:
            continue
        target = mappa_note.get(eid, eid)
        nuova = by_id.get(target)
        if eid not in mappa_note and (not nuova or any(old[k] != nuova[k] for k in azione)):
            mappa = dst.with_name(dst.stem.replace("registro_", "derivazioni_", 1) + ".json")
            legami = json.loads(mappa.read_text(encoding="utf-8")) if mappa.exists() else {}
            proposte = [k for k, ids in legami.items() if eid in ids and k in by_id]
            _error(number, "Note utente", f"{eid}: azione cambiata. Prima: {old}. Dopo: {nuova}. "
                   f"Proposte: {proposte}. Chiedi la destinazione e usa --nota {eid}=ID")
        if target in destinazioni or nuova["Note utente"] not in ("", nota):
            _error(number, "Note utente", f"nota in conflitto per ID {target}")
        destinazioni.add(target)
        nuova["Note utente"] = nota
    _save(rows, dst, previous, griglia)


def check(path, classe, griglia=None):
    rows = read(path, griglia)
    totale = sum(r["Max"] for r in rows)
    print(f"evidenze={len(rows)} (1-50) totale Max={totale}")
    for field in ("Esercizio", "Indicatore", "Sigla argomento"):
        totals = Counter()
        for row in rows:
            totals[str(row[field])] += row["Max"]
        print(f"{field}: " + ", ".join(f"{key}={value}" for key, value in totals.items()))
    minimi = sum(r["Max"] for r in rows if r["Minimo"] == "sì")
    print(f"Minimo: sì={minimi} ({round(100 * minimi / totale, 1):g}%; REGOLA-MIN-01: almeno {regole.valori()['minimi_min_pct']}%)")
    verifica_regole(path, rows, classe)
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (("write", "crea un nuovo registro senza sovrascrivere"),
                              ("update", "aggiorna esplicitamente e conserva le note per ID")):
        command = commands.add_parser(name, help=description)
        command.add_argument("cartella", help="NN_NOME: legge registri/evidenze_<V>.json, scrive registri/registro_<V>.ods")
        command.add_argument("versione", help="ID versione (A, B, A_ADATTATA...)")
        command.add_argument("--classe", choices=sorted(BERSAGLIO), required=True, help="livello della classe")
    commands.choices["update"].add_argument("--nota", action="append", default=[], metavar="ID=DEST")
    command = commands.add_parser("check", help="valida schema, campi, evidenze, totale e livelli; stampa i riepiloghi per esercizio, indicatore, argomento e livello")
    command.add_argument("cartella", help="NN_NOME: controlla registri/registro_<V>.ods")
    command.add_argument("versione", help="ID versione (A, B, A_ADATTATA...)")
    command.add_argument("--classe", choices=sorted(BERSAGLIO), required=True, help="livello della classe")
    for command in commands.choices.values():
        command.add_argument("--griglia", choices=sorted(GRIGLIE), help="griglia d'esame o ordinaria (default: rilevata dagli indicatori)")
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            check(cartelle.percorso(args.cartella, "registro", args.versione), args.classe, args.griglia)
        else:
            src, dst = (cartelle.percorso(args.cartella, r, args.versione, crea=True) for r in ("evidenze", "registro"))
            if args.command == "write":
                write(src, dst, args.classe, args.griglia)
            else:
                note = dict(x.split("=", 1) for x in args.nota)
                if len(note) != len(args.nota):
                    raise ValueError("--nota: destinazione duplicata")
                update(src, dst, args.classe, args.griglia, note)
    except (ValueError, OSError, KeyError) as error:
        print(f"Errore: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
