#!/usr/bin/env python3
"""Quiz a scelta multipla: varianti randomizzate (genera) e correzione con statistiche (correggi).

Adattato da https://github.com/giulioleuci/multiple-choice-randomizer-latex (GPL-3.0).
Tutto lavora in una cartella NN_NOME di tipo quiz (cartelle.py nuova NOME --tipo quiz):
  genera NN_NOME        domande/domande.xlsx -> varianti/, stampa/quiz_stampa.pdf, correzioni/risposte_studenti.xlsx (modello)
  leggi NN_NOME         consegne/ (scansioni) -> correzioni/risposte_scansioni.xlsx e letture/
  rivedi NN_NOME        editor nel browser delle letture
  correggi NN_NOME      correzioni/risposte_*.xlsx -> correzioni/quiz_risultati.xlsx e statistiche/
Esempio: python scripts/quiz.py genera 02_QUIZ_CINEMATICA --varianti 4
"""
import argparse
from collections import Counter
from copy import deepcopy
from itertools import count
import json
from math import isfinite
import os
import random
import re
import statistics as st
import subprocess
import sys
import tempfile
from bisect import bisect_right
from pathlib import Path

import cartelle
import progetto
import omr
import statistiche
from conversione_voto import voto  # voto in decimi dalla scala 1000, come le altre verifiche
from fascicolo import pagine
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "quiz_template.tex"
CODICE_ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
INDICATORI = ("ANA", "SVI", "ARG", "COM")


def s(v):
    if v is None:
        return ""
    return str(int(v)) if isinstance(v, float) and v.is_integer() else str(v).strip()


def num(v, dove):
    if not s(v):
        return None
    try:
        n = float(s(v).replace(",", "."))
    except ValueError:
        n = float("nan")
    if not isfinite(n):
        sys.exit(f"{dove}: atteso un numero finito, trovato {v!r}")
    return n


def fmt(x):
    return (str(int(x)) if float(x).is_integer() else f"{x:g}").replace(".", ",")


def salva_xlsx(wb, path):
    for ws in wb.worksheets:
        for riga in ws.iter_rows():
            for cella in riga:
                if cella.data_type == "f":
                    cella.data_type = "s"
    wb.save(path)


# ---------------------------------------------------------------- genera

def mx_ind(domande):
    """Punti massimi per indicatore di una variante."""
    r = {}
    for q in domande:
        if q.get("ind"):
            r[q["ind"]] = r.get(q["ind"], 0) + q["punti"][0]
    return r


def quote(mx):
    tot = sum(mx.values())
    return tuple(round(mx.get(i, 0) / tot, 9) for i in INDICATORI)


def parse_pesi(txt):
    try:
        coppie = [(k.strip().upper(), float(v)) for k, v in (x.split("=") for x in txt.split(","))]
    except ValueError:
        sys.exit("--pesi: formato ANA=250,SVI=400,ARG=200,COM=150")
    pesi = dict(coppie)
    if (len(pesi) != len(coppie) or not set(pesi) <= set(INDICATORI)
            or any(not isfinite(p) or p < 0 for p in pesi.values()) or abs(sum(pesi.values()) - 1000) > 1e-9):
        sys.exit(f"--pesi: indicatori ammessi {', '.join(INDICATORI)} senza duplicati, pesi non negativi, somma 1000")
    return {k: v for k, v in pesi.items() if v > 0}


def fisse_alternative(v, ordine, ok, dove):
    """Quante alternative, contate dalla fine, restano nell'ordine scritto (None = mescola tutto)."""
    v = s(v).lower()
    if not v:
        return None
    n = len(ordine) if v == "tutte" else num(v, f"{dove}: 'Alternative fisse'")
    if n != int(n) or not 1 <= n <= len(ordine) or ok not in ordine:
        sys.exit(f"{dove}: 'Alternative fisse' vuota, 'tutte' o un numero da 1 a {len(ordine)}; la risposta corretta deve comparire fra le colonne 'Alternativa'")
    return int(n)


def leggi_domande(path):
    """Un foglio = una domanda; ogni riga valida del foglio e' una sua versione."""
    fogli = {}
    for ws in load_workbook(path, data_only=True).worksheets:
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        col = {s(h).lower(): i for i, h in enumerate(rows[0]) if s(h)}
        if "testo della domanda" not in col or "risposta corretta" not in col:
            continue
        alt = [i for i, h in enumerate(rows[0]) if s(h).lower().startswith("alternativa")]
        for n, r in enumerate(rows[1:], start=2):
            get = lambda k: r[col[k]] if k in col and col[k] < len(r) else None
            testo, ok = s(get("testo della domanda")), s(get("risposta corretta"))
            if not any(s(cell) for cell in r):
                continue
            dove = f"Foglio {ws.title!r} riga {n}"
            if not testo or not ok:
                sys.exit(f"{dove}: testo e risposta corretta obbligatori")
            ordine = [s(r[i]) for i in alt if i < len(r) and s(r[i])]
            if len(set(ordine)) != len(ordine):
                sys.exit(f"{dove}: alternative ripetute")
            errate = [x for x in ordine if x != ok]  # testi distinti: chiave dei distrattori
            if not errate:
                sys.exit(f"Foglio {ws.title!r} riga {n}: nessuna alternativa errata")
            if len(errate) + 1 > len(omr.LETTERE):
                sys.exit(f"Foglio {ws.title!r} riga {n}: al massimo {len(omr.LETTERE)} alternative")
            if any(re.search(r"(?<!\\)%", x) for x in [testo, ok, *ordine]):  # compila senza errori ma taglia la domanda
                sys.exit(f"Foglio {ws.title!r} riga {n}: in LaTeX '%' cancella il resto della riga: scrivi \\%")
            fisse = fisse_alternative(get("alternative fisse"), ordine, ok, dove)
            colonne = num(get("numero colonne alternative"), f"{dove}: 'Numero Colonne Alternative'")
            if colonne is not None and (colonne != int(colonne) or not 1 <= colonne <= len(errate) + 1):
                sys.exit(f"{dove}: 'Numero Colonne Alternative' deve essere un intero da 1 a {len(errate) + 1}")
            punti = [num(get(f"punteggio {tipo}"), f"{dove}: 'Punteggio {tipo}'") for tipo in ("corretta", "non data", "errata")]
            if punti[0] is not None and punti[0] <= 0:
                sys.exit(f"{dove}: il punteggio della risposta corretta deve essere positivo")
            fogli.setdefault(ws.title, []).append({
                "foglio": ws.title, "riga": n, "testo": testo, "corretta": ok, "errate": errate, "ordine": ordine, "fisse": fisse,
                "colonne": int(colonne) if colonne is not None else 1, "punti": punti,
                "ind": s(get("indicatore")).upper() or None, "arg": s(get("argomento")),
            })
    if not fogli:
        sys.exit("Nessun foglio valido: servono le colonne 'Testo della domanda' e 'Risposta corretta'")
    righe = [q for qs in fogli.values() for q in qs]
    if any(q["ind"] for q in righe):
        for q in righe:
            if q["ind"] not in INDICATORI:
                sys.exit(f"Foglio {q['foglio']!r} riga {q['riga']}: 'Indicatore' deve essere {'/'.join(INDICATORI)} "
                         f"(trovato {q['ind']!r}); se la colonna e' usata serve in ogni riga")
    return fogli


def crea_varianti(fogli, n, base, rng, pesi=None):
    if pesi and not any(q["ind"] for qs in fogli.values() for q in qs):
        sys.exit("--pesi richiede la colonna 'Indicatore' nelle domande")
    uso = {(f, q["riga"]): 0 for f, qs in fogli.items() for q in qs}
    visti, varianti, codici = set(), [], set()
    rif = tuple(round(pesi.get(i, 0) / 1000, 9) for i in INDICATORI) if pesi else None
    for _ in range(n):
        cand = []
        # fase 1: rotazione delle versioni; fase 2 (solo con indicatori e nessun candidato valido): qualunque riga
        for libero, tentativi in ((False, 200), (True, 2000)):
            for _t in range(tentativi):
                scelte = []
                for f, qs in fogli.items():
                    minimo = min(uso[(f, q["riga"])] for q in qs)
                    q = rng.choice([q for q in qs if libero or uso[(f, q["riga"])] == minimo])
                    alt = [q["corretta"]] + q["errate"]
                    if q["fisse"]:  # le ultime N restano in coda nell'ordine scritto, le altre si mescolano
                        alt = q["ordine"][:len(q["ordine"]) - q["fisse"]]
                        rng.shuffle(alt)
                        alt += q["ordine"][len(q["ordine"]) - q["fisse"]:]
                    else:
                        rng.shuffle(alt)
                    scelte.append({**q, "alternative": alt, "corretta": omr.LETTERE[alt.index(q["corretta"])],
                                   "punti": [p if p is not None else b for p, b in zip(q["punti"], base)]})
                    for k in ("errate", "ordine", "fisse"):
                        del scelte[-1][k]
                rng.shuffle(scelte)
                firma = tuple((q["foglio"], q["riga"], tuple(q["alternative"])) for q in scelte)
                if firma in visti:
                    continue
                mx = mx_ind(scelte)
                cand.append((quote(mx) if mx else None, firma, scelte))
                if not mx:
                    break  # senza indicatori basta la prima combinazione distinta
            if rif is None and cand and cand[0][0]:  # prima variante senza --pesi: profilo piu' frequente tra i candidati
                rif = Counter(c[0] for c in cand).most_common(1)[0][0]
            cand = [c for c in cand if c[0] == rif] if rif else cand
            if cand:
                if libero:
                    print("Attenzione: per mantenere i profili per indicatore uguali ho ignorato la rotazione delle versioni", file=sys.stderr)
                break
            if not any(q["ind"] for qs in fogli.values() for q in qs):
                break
        if cand:
            _, firma, scelte = rng.choice(cand)
        elif rif:
            sys.exit("Nessuna variante con quote di punti per indicatore identiche a "
                     + ", ".join(f"{i} {100 * r:.1f}%" for i, r in zip(INDICATORI, rif) if r)
                     + ": cambia --pesi, gli indicatori o i punteggi delle righe")
        else:
            print("Attenzione: varianti non tutte distinte (poche domande o alternative)", file=sys.stderr)
        visti.add(firma)
        for q in scelte:
            uso[(q["foglio"], q["riga"])] += 1
        while (codice := "".join(rng.choices(CODICE_ALFABETO, k=4))) in codici:
            pass
        codici.add(codice)
        varianti.append({"codice": codice, "domande": [{"n": i, **q} for i, q in enumerate(scelte, 1)]})
    return varianti


def latex_variante(v, base, nota=""):
    c, nd, e = base
    punteggi = f"Punti per risposta corretta: {fmt(c)} $\\cdot$ non data: {fmt(nd)} $\\cdot$ errata: {fmt(e)}"
    if any(q["punti"] != list(base) for q in v["domande"]):
        punteggi += " (salvo diversa indicazione)"
    punteggi += nota
    corpo = []
    for q in v["domande"]:
        extra = ""
        if q["punti"] != list(base):
            extra = f" \\hfill{{\\footnotesize (corretta {fmt(q['punti'][0])}, non data {fmt(q['punti'][1])}, errata {fmt(q['punti'][2])})}}"
        scelte = "\n".join("\\choice " + a for a in q["alternative"])
        k = q["colonne"]
        blocco = f"\\begin{{choices}}\n{scelte}\n\\end{{choices}}"
        if k > 1:
            blocco = f"\\begin{{multicols}}{{{k}}}\n{blocco}\n\\end{{multicols}}"
        corpo.append(f"\\question {q['testo']}{extra}\n\\vspace{{0.2em}}\n{blocco}\n")
    return (TEMPLATE.read_text(encoding="utf-8").replace("%%PUNTEGGI%%", punteggi).replace("%%CODICE%%", v["codice"])
            .replace("%%DOMANDE%%", "\n".join(corpo)).replace("%%FOGLIO%%", omr.tikz(v)))


def compila(tex):
    """True solo se pdflatex finisce senza errori; altrimenti niente PDF e resta il .log."""
    for _ in range(2):  # due passate: \numpages
        try:
            r = subprocess.run(["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", tex.name],
                               cwd=tex.parent, capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            r = None
        if r is None or r.returncode:
            tex.with_suffix(".pdf").unlink(missing_ok=True)  # un PDF parziale sembrerebbe buono
            return False
    for ext in ("aux", "out", "log"):
        tex.with_suffix("." + ext).unlink(missing_ok=True)
    return True


def a3(pdf, pag):
    """Da 3 pagine A4 in su: fascicolo A3 orizzontale (2 pagine per facciata, a cavallo, pagine bianche fino a multiplo di 4); sotto, l'A4."""
    if pag < 3:
        return pdf
    tex = pdf.with_name(pdf.stem + "_A3.tex")
    tex.write_text("\\documentclass{article}\\usepackage[a3paper,landscape]{geometry}\\usepackage{pdfpages}\\begin{document}\n"
                   f"\\includepdf[pages=-,signature={-(-pag // 4) * 4}]{{{pdf.name}}}\n\\end{{document}}\n")
    return tex.with_suffix(".pdf") if compila(tex) else None


def cmd_genera(a):
    base = [a.corretta, a.non_data, a.errata]
    if not 1 <= a.varianti <= len(CODICE_ALFABETO) ** 4:
        sys.exit("--varianti: serve un numero positivo entro il numero di codici disponibili")
    if any(not isfinite(p) for p in (*base, a.annullata, a.minimo) if p is not None) or base[0] <= 0:
        sys.exit("Servono punteggi finiti e un punteggio positivo per la risposta corretta")
    if not 0 <= a.soglia <= 1:
        sys.exit("--soglia: serve una frazione da 0 a 1")
    nota = (f" $\\cdot$ risposta annullata: {fmt(a.annullata)}" if a.annullata is not None else "") \
        + (f" $\\cdot$ punteggio minimo: {fmt(a.minimo)}" if a.minimo is not None else "")
    c = a.cartella
    if cartelle.progetto(c).get("origine") == "importata":
        sys.exit("Questa cartella è riservata all'importazione dei risultati")
    out = cartelle.percorso(c, "varianti", crea=True)
    if (out / "quiz_chiavi.json").exists():  # codici nuovi: i quiz gia' stampati non si potrebbero piu' correggere
        sys.exit(f"{out / 'quiz_chiavi.json'} esiste già. Se le varianti non sono ancora state stampate, "
                 "il docente può cancellare varianti/ e stampa/ e rigenerare.")
    pesi = parse_pesi(a.pesi) if a.pesi else None
    domande = cartelle.percorso(c, "domande")
    if not domande.is_file():
        sys.exit(f"Manca {domande}: scrivi le domande con domande_xlsx.py (quiz-domande) o con banca.py componi")
    impronta = progetto.digest(domande.read_bytes())
    fogli = leggi_domande(domande)
    anteprima = cartelle.progetto(c).get("anteprima", {})
    if (not anteprima.get("approvata") or anteprima.get("excel") != impronta
            or progetto.digest(domande.read_bytes()) != impronta):
        sys.exit("Esegui check e anteprima dell’Excel corrente, poi chiedi conferma e usa domande_xlsx.py approva")
    varianti = crea_varianti(fogli, a.varianti, base, random.SystemRandom(), pesi)
    for v in varianti:
        v["foglio"] = omr.layout([len(q["alternative"]) for q in v["domande"]])
    altezza = max(v["foglio"]["h"] for v in varianti)
    for v in varianti:  # stessa altezza in tutte: i quadrati si cercano prima di leggere il codice
        v["foglio"]["h"] = altezza
    if mx_ind(varianti[0]["domande"]):
        pesi = {i: round(1000 * q, 4) for i, q in zip(INDICATORI, quote(mx_ind(varianti[0]["domande"]))) if q}
        for v in varianti:
            print(f"{v['codice']}: " + ", ".join(f"{i} {fmt(m)} pt" for i, m in mx_ind(v["domande"]).items()))
        print("Pesi su 1000 (uguali in ogni variante): " + ", ".join(f"{i} {fmt(p)}" for i, p in pesi.items()))
    else:
        pesi = None
    with tempfile.TemporaryDirectory(prefix=".quiz-", dir=c) as tmp:
        chiavi = {"base": base, "annullata": a.annullata, "minimo": a.minimo, "soglia": a.soglia, "pesi": pesi, "varianti": varianti}
        pubblica_quiz(a, Path(tmp), out, chiavi, nota)
    print(f"Codici variante: {', '.join(v['codice'] for v in varianti)}\nOutput in {out}/")


def pubblica_quiz(a, stage, out, chiavi, nota):
    varianti = chiavi["varianti"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Chiavi"
    ws.append(["Codice", "N", "Foglio", "Riga Excel", "Corretta", "Indicatore"])
    for v in varianti:
        for q in v["domande"]:
            ws.append([v["codice"], q["n"], q["foglio"], q["riga"], q["corretta"], q["ind"]])
    salva_xlsx(wb, stage / "quiz_chiavi.xlsx")
    wb = Workbook()
    wb.active.append(["ID", "Codice"] + list(range(1, len(varianti[0]["domande"]) + 1)))
    modello = stage / "risposte_studenti.xlsx"
    wb.save(modello)
    stampe = []
    for v in varianti:
        tex = stage / f"quiz_{v['codice']}.tex"
        tex.write_text(latex_variante(v, chiavi["base"], nota), encoding="utf-8")
        if not a.no_pdf:
            pdf = tex.with_suffix(".pdf")
            if compila(tex):
                pag = pagine(pdf)
                stampa = a3(pdf, pag)
                if stampa is not None:
                    stampe.append(stampa)
                    print(f"{tex.stem}: PDF ok, {pag} pagine" + (" (DISPARI: controllare)" if pag % 2 else ""))
                    continue
            controlli = cartelle.percorso(a.cartella, "controlli", crea=True)
            for log in stage.glob("*.log"):
                log.replace(controlli / log.name)
            print(f"{tex.stem}: compilazione fallita")
            sys.exit(f"Compilazione fallita ({tex.name}): controlla i .log in {controlli} e rilancia genera")
    file_stampa = stage / "quiz_stampa.pdf"
    if stampe:
        subprocess.run(["pdfunite", *map(str, stampe), str(file_stampa)], check=True)
    file_chiavi = stage / "quiz_chiavi.json"
    file_chiavi.write_text(json.dumps(chiavi, ensure_ascii=False, indent=1), encoding="utf-8")
    # Il collegamento esclusivo impedisce a due generazioni di pubblicare codici diversi.
    try:
        os.link(file_chiavi, out / file_chiavi.name)
    except FileExistsError:
        sys.exit(f"{out / file_chiavi.name} esiste già")
    try:
        risposte = cartelle.percorso(a.cartella, "correzioni", crea=True) / modello.name
        try:
            os.link(modello, risposte)
        except FileExistsError:
            pass  # conserva le risposte già inserite dal docente
        for file in stage.glob("quiz_*"):
            if file not in (file_chiavi, file_stampa):
                file.replace(out / file.name)
        if stampe:
            stampa = cartelle.percorso(a.cartella, "stampa", crea=True)
            file_stampa.replace(stampa)
    except OSError:
        (out / file_chiavi.name).unlink()
        raise
    if stampe:
        print(f"Stampa unica: {stampa}" + (" (fascicoli A3: fronte-retro, ribaltamento sul lato corto)" if any(s.stem.endswith("_A3") for s in stampe) else ""))


# -------------------------------------------------------------- correggi

def correggi_studenti(chiavi, path, revisione_confermata=False):
    per_codice = {v["codice"]: v for v in chiavi["varianti"]}
    wb = load_workbook(path, data_only=True)
    if not revisione_confermata and ("Anomalie" in wb.sheetnames or Path(path).name == "risposte_scansioni.xlsx"):
        sys.exit("Scansioni: dopo la revisione del docente aggiungi --revisione-confermata")
    righe = list(wb.active.iter_rows(values_only=True))
    head = [(s(h).lower(), i) for i, h in enumerate(righe[0] if righe else ()) if s(h)]
    col = dict(head)  # colonne per intestazione: 'Nome' e' facoltativa
    if len(col) != len(head):
        sys.exit("Il file risposte contiene intestazioni duplicate")
    if not {"id", "codice"} <= col.keys():
        sys.exit("Intestazione senza 'ID' e 'Codice'")
    numeri = {str(q["n"]) for v in per_codice.values() for q in v["domande"]}
    if numeri - col.keys():
        sys.exit(f"Colonne delle domande mancanti: {', '.join(sorted(numeri - col.keys(), key=int))}")
    cella = lambda r, k: r[col[k]] if k in col and col[k] < len(r) else None
    studenti, visti = [], set()
    for n, r in enumerate(righe[1:], start=2):
        if not any(s(x) for x in r):
            continue
        sid, codice, nome = s(cella(r, "id")), s(cella(r, "codice")).upper(), s(cella(r, "nome"))
        if not sid or sid in visti:
            sys.exit(f"Riga {n}: ID mancante o duplicato ({sid!r})")
        visti.add(sid)
        if codice not in per_codice:
            sys.exit(f"Riga {n}: codice variante {codice!r} sconosciuto")
        esiti, scelte, pt, mx = [], [], 0.0, 0.0
        pi, mi = {}, {}
        for q in per_codice[codice]["domande"]:
            risp = s(cella(r, str(q["n"]))).upper()
            valide = list(omr.LETTERE[:len(q["alternative"])])
            if len(set(risp)) > 1 and set(risp) <= set(valide):  # 'AB' = due cerchi anneriti = annullata, come sul foglio
                risp = "*"
            c, nd, e = q["punti"]
            mx += c
            if not risp or risp == "*":  # '*' = annullata (due cerchi, o confermata dal docente): non data, punti --annullata
                stato, p = "n", nd if not risp or chiavi.get("annullata") is None else chiavi["annullata"]
            elif risp == q["corretta"]:
                stato, p = "c", c
            else:
                stato, p = "e", e
                if risp not in valide:
                    print(f"Riga {n}, domanda {q['n']}: risposta {risp!r} non valida, contata errata", file=sys.stderr)
            pt += p
            if q.get("ind"):
                pi[q["ind"]], mi[q["ind"]] = pi.get(q["ind"], 0) + p, mi.get(q["ind"], 0) + c
            esiti.append((q["foglio"], stato))
            scelte.append((q["foglio"], q["riga"], q["alternative"][valide.index(risp)] if risp in valide else None))
        if not isfinite(mx) or mx <= 0:
            sys.exit(f"Variante {codice}: il punteggio massimo deve essere finito e positivo")
        if chiavi.get("minimo") is not None and pt < chiavi["minimo"]:  # minimo sul totale; gli indicatori scalano in proporzione
            pt, pi = chiavi["minimo"], {i: chiavi["minimo"] * m / mx for i, m in mi.items()}
        studenti.append({"id": sid, "nome": nome, "codice": codice, "esiti": esiti, "scelte": scelte, "punti": pt, "max": mx,
                         "perc": round(pt / mx * 100, 2) if mx else 0.0,
                         "ind": {i: pi[i] / mx * 1000 for i in pi} if chiavi.get("pesi") and mx else None})
    if not studenti:
        sys.exit("Nessuno studente nel file risposte")
    return studenti


def calcola_statistiche(studenti, soglia):
    perc = sorted(x["perc"] for x in studenti)
    media, dev = st.fmean(perc), st.pstdev(perc)
    bounds = [statistiche.percentile(perc, p) for p in (4, 11, 23, 40, 60, 77, 89, 96)]
    for x in studenti:
        x["z"] = round((x["perc"] - media) / dev, 2) if dev else 0.0
        x["percentile"] = round((sum(p < x["perc"] for p in perc) + sum(p <= x["perc"] for p in perc)) / 2 / len(perc) * 100, 2)
        x["stanine"] = bisect_right(bounds, x["perc"]) + 1
        x["sufficiente"] = x["perc"] >= soglia * 100
    perc_ordine = [x["perc"] for x in studenti]
    esiti = [dict(x["esiti"]) for x in studenti]
    domande = {}
    for x in studenti:
        for f, stato in x["esiti"]:
            domande.setdefault(f, {"c": 0, "e": 0, "n": 0})[stato] += 1
    M = [[r[f] == "c" for r in esiti] for f in domande]  # item 0/1: alpha = KR-20
    for d, corretta in zip(domande.values(), M):
        tot = d["c"] + d["e"] + d["n"]
        d.update({"tot": tot, "difficolta": round(1 - d["c"] / tot, 2),
                  "discriminazione": statistiche.discriminazione(corretta, perc_ordine)})
    classe = statistiche.descrittive(perc) + [("Soglia sufficienza %", soglia * 100),
                                              ("Sufficienti %", round(100 * sum(x["sufficiente"] for x in studenti) / len(studenti), 2))]
    classe += statistiche.affidabilita_righe(M, len(studenti), "domande corrette")
    return domande, classe, perc


def distrattori(chiavi, studenti):
    """Per ogni versione di domanda (foglio, riga): quante volte e' stata scelta ciascuna alternativa.
    La chiave e' il testo, perche' quiz_chiavi.json salva gia' le alternative nell'ordine stampato."""
    d = {}
    for v in chiavi["varianti"]:
        for q in v["domande"]:
            giusta = q["alternative"][omr.LETTERE.index(q["corretta"])]
            d.setdefault((q["foglio"], q["riga"]), {"giusta": giusta, "tot": 0, "non_data": 0, "conta": {a: 0 for a in q["alternative"]}})
    for x in studenti:
        for f, riga, testo in x["scelte"]:
            ris = d[(f, riga)]
            ris["tot"] += 1
            if testo is None:
                ris["non_data"] += 1
            else:
                ris["conta"][testo] += 1
    return {k: v for k, v in d.items() if v["tot"]}


def cmd_correggi(a):
    chiavi = json.loads(cartelle.percorso(a.cartella, "chiavi").read_text(encoding="utf-8"))
    dest = cartelle.percorso(a.cartella, "correzioni", crea=True)
    correggi(chiavi, a.risposte or dest / "risposte_studenti.xlsx", a.soglia, dest,
             cartelle.percorso(a.cartella, "statistiche", crea=True), a.revisione_confermata)


def correggi(chiavi, risposte, soglia, dest, stat=None, revisione_confermata=False):
    """Scrive quiz_risultati.xlsx in dest, statistiche_*.csv e statistiche.md in stat (default: dest)."""
    dest.mkdir(parents=True, exist_ok=True)
    soglia = soglia if soglia is not None else chiavi["soglia"]
    if not 0 <= soglia <= 1:
        sys.exit("--soglia: serve una frazione da 0 a 1")
    studenti = correggi_studenti(chiavi, risposte, revisione_confermata)
    domande, classe, perc = calcola_statistiche(studenti, soglia)
    wb = Workbook()
    ws = wb.active
    ws.title = "Studenti"
    pesi = chiavi.get("pesi") or {}
    nomi = any(x["nome"] for x in studenti)  # la colonna Nome compare solo se compilata (scansioni)
    ws.append((["ID", "Nome"] if nomi else ["ID"]) + ["Codice", "Corrette", "Non date", "Errate", "Punteggio", "Massimo", "%", "Sufficiente", "z", "Percentile", "Stanine"]
              + [f"{i} (max {fmt(p)})" for i, p in pesi.items()] + ["Totale su 1000", "Voto"])
    for x in studenti:
        cnt = [sum(s_ == k for _, s_ in x["esiti"]) for k in "cne"]
        tot = sum(x["ind"].values()) if pesi else x["punti"] / x["max"] * 1000
        if pesi:  # per costruzione (quote uguali in ogni variante) il voto dagli indicatori e dai punti coincide
            assert voto(tot) == voto(x["punti"] / x["max"] * 1000), f"{x['id']}: voti diversi, chiavi non coerenti"
        ws.append([x["id"]] + ([x["nome"]] if nomi else []) + [x["codice"], *cnt, x["punti"], x["max"], x["perc"], "sì" if x["sufficiente"] else "no",
                   x["z"], x["percentile"], x["stanine"]] + [round(x["ind"].get(i, 0), 2) for i in pesi] + [round(tot, 2), voto(tot)[0]])
    wd = wb.create_sheet("Domande")
    wd.append(["Foglio", "Corrette", "Errate", "Non date", "% corrette", "% errate", "% non date", "Difficoltà (1-%corrette)", "Discriminazione", "Nota"])
    for f, d in domande.items():
        wd.append([f, d["c"], d["e"], d["n"], *(round(100 * d[k] / d["tot"], 2) for k in "cen"), d["difficolta"], d["discriminazione"],
                   statistiche.segnale(d["c"] / d["tot"], d["discriminazione"])])
    wx = wb.create_sheet("Distrattori")
    wx.append(["Foglio", "Riga Excel", "Alternativa", "Corretta", "Scelte", "% sugli studenti", "Nota", "Indicatore"])
    ind_riga = {(q["foglio"], q["riga"]): q["ind"] for v in chiavi["varianti"] for q in v["domande"]}
    for (f, riga), d in ({} if chiavi.get("senza_distrattori") else distrattori(chiavi, studenti)).items():
        for alt, n in d["conta"].items():
            ok = alt == d["giusta"]
            nota = "" if ok else ("mai scelto: poco plausibile" if n == 0 else "più scelto della corretta" if n > d["conta"][d["giusta"]] else "")
            wx.append([f, riga, alt, "sì" if ok else "", n, round(100 * n / d["tot"], 2), nota, ind_riga[(f, riga)]])
        wx.append([f, riga, "(non data)", "", d["non_data"], round(100 * d["non_data"] / d["tot"], 2), "", ind_riga[(f, riga)]])
    wc = wb.create_sheet("Classe")
    ind_tab = []
    if pesi:
        medie = {i: st.fmean(x["ind"].get(i, 0) for x in studenti) for i in pesi}
        classe += [(f"Media {i} su {fmt(p)}", round(medie[i], 2)) for i, p in pesi.items()]
        classe.append(("Media totale su 1000", round(st.fmean(sum(x["ind"].values()) for x in studenti), 2)))
        ind_tab = [[i, "", p, round(medie[i], 2), round(100 * medie[i] / p, 1), "debole" if 100 * medie[i] / p < statistiche.DEBOLE else ""] for i, p in pesi.items()]
    for r in classe:
        wc.append(list(r))
    wc.append([])
    wc.append(["Fascia %", "Studenti"])
    base = wc.max_row
    for r in statistiche.fasce(perc):
        wc.append(r)
    ist = BarChart()
    ist.title, ist.legend = "Distribuzione dei punteggi", None
    ist.add_data(Reference(wc, min_col=2, min_row=base, max_row=base + 10), titles_from_data=True)
    ist.set_categories(Reference(wc, min_col=1, min_row=base + 1, max_row=base + 10))
    wc.add_chart(ist, "D2")
    imp = BarChart()
    imp.type, imp.grouping, imp.overlap, imp.title = "col", "stacked", 100, "Esiti per domanda"
    imp.add_data(Reference(wd, min_col=2, max_col=4, min_row=1, max_row=wd.max_row), titles_from_data=True)
    imp.set_categories(Reference(wd, min_col=1, min_row=2, max_row=wd.max_row))
    wd.add_chart(imp, "L2")
    salva_xlsx(wb, dest / "quiz_risultati.xlsx")
    tab = {"classe": (["Misura", "Valore"], classe),
           "domande": ([c.value for c in wd[1]], [list(r) for r in wd.iter_rows(min_row=2, values_only=True)])}
    if wx.max_row > 1:
        tab["distrattori"] = ([c.value for c in wx[1]], [list(r) for r in wx.iter_rows(min_row=2, values_only=True)])
    if ind_tab:
        tab["indicatori"] = (["Indicatore", "Evidenze", "Max", "Media punti", "Media %", "Nota"], ind_tab)
    tab["distribuzione"] = (["Fascia %", "Studenti"], statistiche.fasce(perc))
    statistiche.scrivi(stat or dest, tab, "Statistiche del quiz")
    for nome in {"distrattori", "indicatori"} - tab.keys():
        (Path(stat or dest) / f"statistiche_{nome}.csv").unlink(missing_ok=True)
    print(f"{len(studenti)} studenti corretti, media {classe[1][1]}%. Risultati in {dest / 'quiz_risultati.xlsx'}")


def righe_a_mano(dest, L):
    """Righe di risposte_scansioni.xlsx aggiunte dal docente (ID senza scansione): ogni riscrittura le conserva."""
    x = dest / "risposte_scansioni.xlsx"
    ids = {f["id"] for f in L["fogli"]}
    return [r for r in load_workbook(x).active.iter_rows(min_row=2, values_only=True) if s(r[0]) and s(r[0]) not in ids] if x.exists() else []


def scrivi_letture(dest, L):
    """letture.json e' la fonte; risposte_scansioni.xlsx (risposte + Anomalie ancora da rivedere) ne e' derivato.
    Entrambi via file temporaneo: un Ctrl+C durante il salvataggio non tronca la revisione."""
    a_mano = righe_a_mano(dest, L)
    statistiche.scrivi_atomico(dest / "letture" / "letture.json", json.dumps(L, ensure_ascii=False))
    wb = Workbook()
    ws, wa = wb.active, wb.create_sheet("Anomalie")
    ws.append(["ID", "Nome", "Codice"] + list(range(1, L["nq"] + 1)))
    wa.append(["ID", "File", "Domanda", "Stato", "Riempimento per alternativa"])
    for f in L["fogli"]:
        r = {d["n"]: d["risposta"] or None for d in f["domande"]}
        ws.append([f["id"], f["nome"], f["codice"]] + [r.get(i) for i in range(1, L["nq"] + 1)])
        for d in sorted(f["domande"], key=lambda d: d["conf"]):  # prima i dubbi maggiori
            if d["stato"] in ("proposta", "annullata") and not d["rivista"]:
                wa.append([f["id"], f["file"], d["n"], d["stato"], " ".join(f"{l}={v}" for l, v in zip(omr.LETTERE, d["fill"]))])
    for r in a_mano:
        ws.append(list(r))
    for e in L["errori"]:
        wa.append([e["id"], e["file"], "", e["messaggio"], ""])
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        dati = Path(tmp) / "risposte_scansioni.xlsx"
        salva_xlsx(wb, dati)
        dati.replace(dest / dati.name)  # PermissionError se il file e' aperto in Excel (Windows)


def cmd_leggi(a):
    """Legge i fogli risposte scansionati: risposte_scansioni.xlsx + letture/ (immagini e letture.json per `rivedi`).
    Se le letture esistono gia' aggiunge solo i file nuovi (e rilegge quelli non riconosciuti): la revisione fatta resta."""
    chiavi = json.loads(cartelle.percorso(a.cartella, "chiavi").read_text(encoding="utf-8"))
    per_codice = {v["codice"]: v for v in chiavi["varianti"]}
    dest = cartelle.percorso(a.cartella, "correzioni", crea=True)
    (dest / "letture").mkdir(parents=True, exist_ok=True)
    import cv2
    fonte = dest / "letture" / "letture.json"
    L = json.loads(fonte.read_text(encoding="utf-8")) if fonte.exists() else \
        {"nq": len(chiavi["varianti"][0]["domande"]), "geom": {c: v["foglio"]["bolle"] for c, v in per_codice.items()}, "fogli": [], "errori": []}
    consegne = cartelle.percorso(a.cartella, "consegne")
    file = {p.relative_to(consegne).as_posix(): p for p in sorted(consegne.rglob("*"))
            if p.is_file() and p.suffix.lower() in (".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff")}
    per_stesso_nome = Counter(p.name for p in file.values())
    nomi_legacy = {p.name: r for r, p in file.items() if per_stesso_nome[p.name] == 1}
    for f in [*L["fogli"], *L["errori"]]:
        f["file"] = nomi_legacy.get(f["file"], f["file"])
    letti = {f["file"] for f in L["fogli"]}
    L["errori"] = [e for e in L["errori"] if e["file"] in letti]
    usati = {f["id"] for f in L["fogli"]} | {s(r[0]) for r in righe_a_mano(dest, L)}
    if letti:
        print(f"{len(letti & file.keys())} file già letti: saltati (la revisione resta; per rileggerne uno, rinominalo)")
    for relativo, f in file.items():
        if relativo in letti:
            continue
        fogli = [r for r in (omr.leggi_pagina(g, per_codice) for g in omr.pagine(f)) if r]
        if not fogli:
            L["errori"].append({"id": "", "file": relativo, "messaggio": "nessun foglio risposte riconosciuto (4 quadrati agli angoli)"})
        for r in fogli:
            sid = next(x for x in (f"S{k:02d}" for k in count(1)) if x not in usati)
            usati.add(sid)
            cv2.imwrite(str(dest / "letture" / f"{sid}_nome.png"), r["nome"])
            cv2.imwrite(str(dest / "letture" / f"{sid}.png"), r["img"])
            if r.get("errore"):
                L["errori"].append({"id": sid, "file": relativo, "messaggio": r["errore"]})
            L["fogli"].append({"id": sid, "file": relativo, "codice": r["codice"], "domande": r["domande"],
                               "nome": f.stem.replace("_", " ") if len(fogli) == 1 else ""})
    scrivi_letture(dest, L)
    da_rivedere = sum(d["stato"] in ("proposta", "annullata") for f in L["fogli"] for d in f["domande"])
    print(f"{len(L['fogli'])} fogli letti, {da_rivedere} domande da rivedere. Controlla e correggi con: quiz.py rivedi {a.cartella}"
          + f"\nDopo la revisione del docente: quiz.py correggi {a.cartella} --revisione-confermata --risposte {dest}/risposte_scansioni.xlsx")


def applica_modifiche(L, m, lett):
    """Riporta in L solo i campi modificabili (nome, codice se il QR non e' stato letto, risposta, rivista) validandoli:
    la richiesta arriva dal browser. lett = cartella letture/ con le immagini raddrizzate Sxx.png."""
    aggiornate = deepcopy(L)
    per_id = {f["id"]: f for f in aggiornate["fogli"]}
    for fm in m["fogli"]:
        f = per_id[fm["id"]]
        f["nome"] = str(fm["nome"])[:80]
        if not f["codice"] and fm.get("codice"):  # il docente legge il codice stampato sul foglio; i cerchi si leggono ora
            if fm["codice"] not in L["geom"]:
                raise ValueError(f"codice {fm['codice']!r} sconosciuto")
            import cv2
            img = cv2.imread(str(lett / f"{f['id']}.png"), cv2.IMREAD_GRAYSCALE)
            if img is None:
                raise ValueError(f"{f['id']}: immagine del foglio assente o illeggibile")
            f["domande"] = omr.leggi_bolle(img, L["geom"][fm["codice"]])
            f["codice"] = fm["codice"]
            aggiornate["errori"] = [e for e in aggiornate["errori"] if e["id"] != f["id"]]
        dom = {d["n"]: d for d in f["domande"]}
        for dm in fm["domande"]:
            d, r = dom[dm["n"]], str(dm["risposta"])
            if r not in ("", "*", *omr.LETTERE[:len(d["fill"])]):
                raise ValueError(f"risposta {r!r} non valida")
            d["risposta"], d["rivista"] = r, bool(dm["rivista"])
    L.update(aggiornate)


def cmd_rivedi(a):
    """Editor delle letture nel browser: server locale (127.0.0.1) con pagina in assets/rivedi/, nessun dato esce dal PC."""
    import secrets
    import webbrowser
    from http.server import BaseHTTPRequestHandler, HTTPServer
    dest = cartelle.percorso(a.cartella, "correzioni", crea=True)
    lett = dest / "letture"
    if not (lett / "letture.json").exists():
        sys.exit(f"Manca {lett}/letture.json: esegui prima quiz.py leggi")
    L = json.loads((lett / "letture.json").read_text(encoding="utf-8"))
    token, pagina = secrets.token_urlsafe(16), TEMPLATE.parent / "rivedi"

    class H(BaseHTTPRequestHandler):
        def invia(self, code, body=b"", tipo="text/plain"):
            self.send_response(code)
            self.send_header("Content-Type", tipo + "; charset=utf-8" if tipo.startswith("text") else tipo)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def host_ok(self):  # contro il DNS rebinding: la pagina vale solo sul nome locale
            return self.headers.get("Host") in (f"127.0.0.1:{srv.server_port}", f"localhost:{srv.server_port}")

        def do_GET(self):
            if not self.host_ok():
                return self.invia(403)
            if self.path == "/":
                return self.invia(200, (pagina / "rivedi.html").read_text(encoding="utf-8").replace("%%TOKEN%%", token).encode(), "text/html")
            if self.path == "/rivedi.js":
                return self.invia(200, (pagina / "rivedi.js").read_bytes(), "text/javascript")
            if self.path == "/letture.json":
                return self.invia(200, json.dumps(L, ensure_ascii=False).encode(), "application/json")
            m = re.fullmatch(r"/img/(S\d+(?:_nome)?\.png)", self.path)
            if m and (lett / m[1]).exists():
                return self.invia(200, (lett / m[1]).read_bytes(), "image/png")
            self.invia(404)

        def do_POST(self):
            if self.path != "/salva" or not self.host_ok() or self.headers.get("X-Token") != token:
                return self.invia(403)
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if n <= 0:
                    return self.invia(400)
                if n > 5_000_000:
                    return self.invia(413)
                applica_modifiche(L, json.loads(self.rfile.read(n)), lett)
            except (ValueError, KeyError, TypeError) as e:
                return self.invia(400, str(e).encode())
            try:
                scrivi_letture(dest, L)
            except PermissionError:  # letture.json e' gia' salvato; l'xlsx si riscrive alla prossima modifica
                return self.invia(409, "risposte_scansioni.xlsx è aperto in un altro programma (Excel?): chiudilo e rifai l'ultima modifica".encode())
            self.invia(204)

        def log_message(self, *_):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    url = f"http://127.0.0.1:{srv.server_port}/"
    print(f"Editor delle letture su {url} (Ctrl+C per chiudere). Le modifiche si salvano da sole in {dest}/risposte_scansioni.xlsx", flush=True)
    if not a.no_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("genera", help="crea PDF delle varianti, chiavi e template risposte")
    g.add_argument("cartella", help="NN_NOME del quiz: legge domande/domande.xlsx (un foglio per domanda; colonne 'Testo della domanda', 'Risposta corretta', "
                   "'Alternativa 1..'; facoltative 'Numero Colonne Alternative', 'Alternative fisse' (tutte, o N = le ultime N restano in coda), "
                   "'Punteggio corretta', 'Punteggio non data', 'Punteggio errata', 'Indicatore' (ANA/SVI/ARG/COM), 'Argomento')")
    g.add_argument("--varianti", type=int, default=2)
    g.add_argument("--corretta", type=float, default=4, help="punti risposta corretta (default 4)")
    g.add_argument("--non-data", type=float, default=1, help="punti risposta non data (default 1)")
    g.add_argument("--errata", type=float, default=0, help="punti risposta errata (default 0)")
    g.add_argument("--annullata", type=float, help="punti risposta annullata (due cerchi; default: come non data)")
    g.add_argument("--minimo", type=float, help="punteggio minimo del quiz (default: nessuno; con --errata negativa evita totali negativi)")
    g.add_argument("--soglia", type=float, default=0.58, help="soglia di sufficienza, frazione (default 0.58)")
    g.add_argument("--pesi", help="con colonna 'Indicatore': pesi su 1000, es. ANA=250,SVI=400,ARG=200,COM=150 (default: il profilo piu' frequente)")
    g.add_argument("--no-pdf", action="store_true", help="scrive solo i .tex")
    g.set_defaults(f=cmd_genera)
    l = sub.add_parser("leggi", help="legge i fogli risposte in consegne/ (OpenCV) e produce correzioni/risposte_scansioni.xlsx")
    l.add_argument("cartella")
    l.set_defaults(f=cmd_leggi)
    r = sub.add_parser("rivedi", help="editor nel browser delle letture: conferma le risposte proposte, correggi o segna a mano")
    r.add_argument("cartella")
    r.add_argument("--no-browser", action="store_true", help="non aprire il browser")
    r.set_defaults(f=cmd_rivedi)
    c = sub.add_parser("correggi", help="corregge correzioni/risposte_studenti.xlsx e produce quiz_risultati.xlsx e statistiche/")
    c.add_argument("cartella")
    c.add_argument("--revisione-confermata", action="store_true", help="il docente ha rivisto le scansioni")
    c.add_argument("--risposte", help="default: correzioni/risposte_studenti.xlsx")
    c.add_argument("--soglia", type=float, help="sovrascrive la soglia salvata da genera")
    c.set_defaults(f=cmd_correggi)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
