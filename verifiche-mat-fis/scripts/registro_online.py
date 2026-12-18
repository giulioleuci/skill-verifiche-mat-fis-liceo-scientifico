#!/usr/bin/env python3
"""Analisi per alunno della scheda di un registro online (un CSV per coppia classe-materia) e base dei recuperi personalizzati.

Uso: registro_online.py analizza CM [FILE.csv] [--nome sigla="Nome completo"]... [--radice DIR]
         CSV anonimo (una colonna per alunno, nessun nome) -> _registro/<CM>/{registro.csv, digest.json, analisi.xlsx, insufficienti.xlsx}
         Gli alunni sono S01, S02... nell'ordine delle colonne. Se esiste testi.json (scritto dall'LLM dal digest) lo usa per forza,
         debolezza e consigli; senza, punti di forza e debolezza sono elenchi automatici e i consigli restano vuoti. Senza FILE.csv rilegge registro.csv.
     registro_online.py gruppi CM       legge insufficienti.xlsx (anche modificato dal docente): un gruppo di argomenti = una versione REC1, REC2...
                                        -> colonna «Versione recupero» e gruppi_recupero.json (senza codici)
     registro_online.py fonti CM        esercizi già assegnati (registri delle prove della radice) per gli argomenti dei gruppi -> fonti_recupero.json
CM = classe_materia (es. 3A_MAT). Privacy e flusso: references/analisi_registro.md.
"""
import argparse
import csv
import json
from math import isfinite
import re
import shutil
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

import cartelle
import registro_xlsx
import statistiche

SOGLIA = 5.75   # voto medio insufficiente: da 5,75 in giù
FORTE = 80      # % di un argomento o indicatore sopra la quale è punto di forza (sotto statistiche.DEBOLE è debole)
PREFISSO = "CONOSCENZE E COMPETENZE DA RECUPERARE: "
INDICATORI = ("ANA", "SVI", "ARG", "COM")
COL_ARG, COL_VER = "Conoscenze e competenze da recuperare", "Versione recupero"


def nomi_argomenti():
    """sigla -> nome completo dalle schede della skill (ID | sigla | argomento)."""
    return {sigla: nome for sigla, (nome, _) in cartelle.sigle_schede().items()}


def num(x):
    x = x.strip().replace("%", "").replace(",", ".")
    if not x:
        return None
    v = float(x)
    if not isfinite(v):
        raise ValueError("valore numerico non finito")
    return v


def nomi_cm(d, extra=()):
    """Nomi delle schede più quelli dati con --nome, conservati in nomi.json per i comandi successivi."""
    f = d / "nomi.json"
    mio = (json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {})
    canonici = nomi_argomenti()
    for voce in extra:
        sigla, _, nome = voce.partition("=")
        if (not sigla or not nome.strip() or mio.get(sigla, nome) != nome
                or any(s != sigla and n.casefold() == nome.casefold() for s, n in (canonici | mio).items())):
            raise ValueError(f"--nome: associazione ambigua per {sigla}")
        if sigla in canonici and canonici[sigla] != nome:
            print(f"Avviso: {sigla} usa la dicitura locale al posto di {canonici[sigla]}", file=sys.stderr)
        mio[sigla] = nome
    if mio:
        f.write_text(json.dumps(mio, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return canonici | mio


def cartella(radice, cm):
    if not re.fullmatch(r"[A-Z0-9]+(?:_[A-Z0-9]+)*", cm):
        sys.exit(f"{cm!r}: serve classe_materia in maiuscolo (es. 3A_MAT)")
    return Path(radice) / "_registro" / cm


def leggi(path):
    """CSV -> (prove, evidenze, orali, n alunni). Le colonne degli alunni iniziano dopo «Quota individuale»."""
    with open(path, encoding="utf-8-sig", newline="") as fonte:
        lettore = csv.reader(fonte)
        h = next(lettore, [])
        righe = [(lettore.line_num, r) for r in lettore if any(c.strip() for c in r)]
    if "Quota individuale" not in h or h.index("Quota individuale") < 9 or not righe:
        sys.exit("CSV: servono l'intestazione con «Quota individuale» e almeno una riga di dati")
    p = h.index("Quota individuale") + 1
    if any(c.strip() for c in h[p:]):
        sys.exit("CSV: rimuovere le intestazioni individuali prima di procedere")
    n = max(len(h), max(len(r) for _, r in righe)) - p
    if not n:
        sys.exit("CSV: nessuna colonna alunno dopo «Quota individuale»")
    prove, evid, orali = {}, [], []
    for linea, r in righe:
        r = r + [""] * (p + n - len(r))
        t, i = r[0], r[1]
        try:
            v = [num(c) for c in r[p:]] if t in ("Evidenza", "Voto finale", "Orale") else None
            peso = num(r[8 if t == "Evidenza" else 7]) if t in ("Scritto", "Evidenza", "Orale") else None
        except ValueError:
            sys.exit(f"CSV riga {linea}: attesi valori numerici finiti")
        if t in ("Scritto", "Evidenza", "Orale") and (peso is None or peso < 0):
            sys.exit(f"CSV riga {linea}: serve un peso non negativo")
        if t == "Scritto":
            prove[i] = {"titolo": r[2], "data": r[6], "peso": peso, "voto": [None] * n}
        elif t == "Evidenza":
            if r[5] and not re.fullmatch(r"[A-Za-z0-9_]+", r[5]):
                sys.exit(f"CSV riga {linea}: argomento non valido: solo la sigla della scheda (lettere, cifre, underscore)")
            evid.append({"prova": i, "ind": r[4], "arg": r[5], "peso": peso, "q": v})
        elif t == "Voto finale":
            if i not in prove:
                sys.exit(f"CSV riga {linea}: manca la riga «Scritto» prima del voto finale")
            prove[i]["voto"] = v
        elif t == "Orale":
            orali.append({"peso": peso, "voto": [x / 10 if x is not None else None for x in v]})  # orale in centesimi: 68 = 6,8
    return prove, evid, orali, n


def valide(prove, s):
    """Prove considerate per l'alunno s: nelle prove con lo stesso titolo (recupero) vale solo la più recente svolta."""
    gruppi = defaultdict(list)
    for i, t in prove.items():
        gruppi[t["titolo"]].append(i)
    return {max((i for i in g if prove[i]["voto"][s] is not None), key=lambda i: prove[i]["data"], default=None) for g in gruppi.values()} - {None}, len(gruppi)


def pct(parti):
    """Percentuale pesata di [(peso, quota)]; None se vuoto."""
    tot = sum(p for p, _ in parti)
    return sum(p * q for p, q in parti) / tot if tot else None


def analizza(prove, evid, orali, n, nomi):
    alunni = []
    for s in range(n):
        ok, ngruppi = valide(prove, s)
        scritti = sorted(ok, key=lambda i: prove[i]["data"])
        voti = [(prove[i]["peso"], prove[i]["voto"][s]) for i in scritti]
        vo = [(o["peso"], o["voto"][s]) for o in orali if o["voto"][s] is not None]
        ms, mo = pct(voti), pct(vo)
        vm = pct(voti + vo)
        arg, ind = defaultdict(list), defaultdict(list)
        for e in evid:
            q = e["q"][s]
            if e["prova"] in ok and q is not None and e["peso"]:
                if e["arg"]:
                    arg[e["arg"]].append((e["peso"], q))
                ind[e["ind"]].append((e["peso"], q))
        alunni.append({"codice": f"S{s + 1:02d}", "voto": vm and round(vm, 2), "scritti": ms and round(ms, 2), "orali": mo and round(mo, 2),
                       "n_scritti": len(scritti), "mancati": ngruppi - len(scritti), "insuff_scritti": sum(v <= SOGLIA for _, v in voti),
                       "n_orali": len(vo), "andamento": round(voti[-1][1] - voti[0][1], 2) if len(voti) > 1 else None,
                       "arg": {a: round(pct(x), 1) for a, x in arg.items()}, "ind": {i: round(pct(x), 1) for i, x in ind.items()}})
    voti = [a["voto"] for a in alunni if a["voto"] is not None]
    media = st.fmean(voti) if voti else None
    for a in alunni:
        a["vs_classe"] = None if a["voto"] is None else round(a["voto"] - media, 2)
        a["posizione"] = None if a["voto"] is None else 1 + sum(b["voto"] is not None and b["voto"] > a["voto"] for b in alunni)
        a["deboli"] = sorted((x for x, v in a["arg"].items() if v < statistiche.DEBOLE), key=a["arg"].get)
        a["forti"] = sorted((x for x, v in a["arg"].items() if v >= FORTE), key=lambda x: -a["arg"][x])
        a["ind_deboli"] = [i for i in INDICATORI if a["ind"].get(i, 100) < statistiche.DEBOLE]
        a["ind_forti"] = [i for i in INDICATORI if a["ind"].get(i, 0) >= FORTE]
    return alunni


def nome(sigla, nomi):
    if sigla not in nomi:
        print(f"Attenzione: argomento {sigla!r} non nelle schede: usa --nome {sigla}=\"Nome completo\"", file=sys.stderr)
    return nomi.get(sigla, sigla)


def testo_auto(a, nomi, chiave):
    arg, ind = (a["forti"], a["ind_forti"]) if chiave == "forza" else (a["deboli"], a["ind_deboli"])
    return " · ".join(x for x in (arg and "Argomenti: " + ", ".join(nome(g, nomi) for g in arg), ind and "Indicatori: " + ", ".join(ind)) if x)


COLONNE = [("Codice", "codice"), ("Voto medio", "voto"), ("Punti di forza", "forza"), ("Punti di debolezza", "debolezza"),
           ("Consigli per migliorare", "consigli"), (COL_ARG, "recupero"), ("Media scritti", "scritti"), ("Media orali", "orali"),
           ("Scritti svolti", "n_scritti"), ("Scritti mancati", "mancati"), ("Scritti insufficienti", "insuff_scritti"),
           ("Interrogazioni orali", "n_orali"), ("Andamento scritti (ultimo − primo)", "andamento"), ("Differenza dalla media di classe", "vs_classe"),
           ("Posizione in classe", "posizione")] + [(f"{i} % (punti)", i) for i in INDICATORI]
LARGHE = {"Punti di forza": 45, "Punti di debolezza": 45, "Consigli per migliorare": 60, COL_ARG: 70}


def foglio(wb, titolo, righe, intest):
    ws = wb.create_sheet(titolo)
    ws.append(intest)
    for r in righe:
        ws.append(r)
    for row in ws.iter_rows(min_row=2):  # testi del CSV: niente formule (=, +, -, @) nelle celle
        for c in row:
            if isinstance(c.value, str) and c.value[:1] in "=+-@\t\r":
                c.data_type = "s"
    for c in ws[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1C1C1C")
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[c.column_letter].width = LARGHE.get(c.value, 16)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"
    return ws


def scrivi(path, alunni, righe_classe, extra=()):
    wb = Workbook()
    wb.remove(wb.active)
    foglio(wb, "Alunni", [[a.get(k) if k not in INDICATORI else a["ind"].get(k) for _, k in COLONNE] + [""] * len(extra) for a in alunni],
           [c for c, _ in COLONNE] + list(extra))
    foglio(wb, "Classe", righe_classe[1:], righe_classe[0])
    wb.save(path)


def classe(alunni, nomi):
    v = sorted(a["voto"] for a in alunni if a["voto"] is not None)
    r = [["Dato", "Valore"], ["Alunni", len(alunni)], ["Voto medio di classe", round(st.fmean(v), 2) if v else None],
         ["Mediana", round(st.median(v), 2) if v else None], ["Deviazione standard", round(st.pstdev(v), 2) if v else None],
         ["Minimo", v[0] if v else None], ["Massimo", v[-1] if v else None],
         [f"Alunni con voto medio ≤ {SOGLIA}".replace(".", ","), sum(x <= SOGLIA for x in v)],
         ["% alunni insufficienti", round(100 * sum(x <= SOGLIA for x in v) / len(v), 1) if v else None],
         [], ["Argomento", "Alunni valutati", "Media %", "Alunni deboli", "% deboli"]]
    tutti = {g for a in alunni for g in a["arg"]}
    for g in sorted(tutti, key=lambda g: -sum(g in a["deboli"] for a in alunni)):
        val = [a["arg"][g] for a in alunni if g in a["arg"]]
        d = sum(g in a["deboli"] for a in alunni)
        r.append([nome(g, nomi), len(val), round(st.fmean(val), 1), d, round(100 * d / len(val), 1)])
    return r


def cmd_analizza(cm, csv_path, radice, extra_nomi):
    d = cartella(radice, cm)
    d.mkdir(parents=True, exist_ok=True)
    (d / ".gitignore").write_text("*\n", encoding="utf-8")  # una riga per alunno: privata anche se anonima
    archivio = d / "registro.csv"
    fonte = Path(csv_path) if csv_path else archivio
    if not fonte.is_file():
        sys.exit(f"{d / 'registro.csv'} manca: indica FILE.csv")
    dati = leggi(fonte)
    nomi = nomi_cm(d, extra_nomi)
    alunni = analizza(*dati, nomi)
    testi = json.loads((d / "testi.json").read_text(encoding="utf-8")) if (d / "testi.json").is_file() else {}
    codici = {a["codice"] for a in alunni}
    if set(testi) - codici or any(set(t) - {"forza", "debolezza", "consigli"} for t in testi.values()):
        sys.exit("testi.json: codici sconosciuti o chiavi diverse da forza, debolezza, consigli")
    if fonte.resolve() != archivio.resolve():
        shutil.copyfile(fonte, archivio)
    for a in alunni:
        t = testi.get(a["codice"], {})
        a["forza"] = t.get("forza") or testo_auto(a, nomi, "forza")
        a["debolezza"] = t.get("debolezza") or testo_auto(a, nomi, "debolezza")
        a["consigli"] = t.get("consigli", "")
        a["recupero"] = PREFISSO + ", ".join(nome(g, nomi) for g in a["deboli"]) if a["deboli"] else ""
    (d / "digest.json").write_text(json.dumps({"classe_materia": cm, "alunni": [{
        "codice": a["codice"], "andamento": None if a["andamento"] is None else "in crescita" if a["andamento"] >= 1 else "in calo" if a["andamento"] <= -1 else "stabile",
        "argomenti_forti": [nome(g, nomi) for g in a["forti"]], "argomenti_deboli": [nome(g, nomi) for g in a["deboli"]],
        "indicatori_forti": a["ind_forti"], "indicatori_deboli": a["ind_deboli"], "confronto_orale": None if a["orali"] is None or a["scritti"] is None else (
            "superiore" if a["orali"] > a["scritti"] else "inferiore" if a["orali"] < a["scritti"] else "pari")}
        for a in alunni]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    rc = classe(alunni, nomi)
    scrivi(d / "analisi.xlsx", alunni, rc)
    ins = [a for a in alunni if a["voto"] is not None and round(a["voto"], 2) <= SOGLIA]
    scrivi(d / "insufficienti.xlsx", ins, rc, extra=[COL_VER])
    print(f"{len(alunni)} alunni, {len(ins)} con voto medio ≤ {SOGLIA}. File in {d}" + ("" if testi else "\nManca testi.json: forza, debolezza e consigli vanno scritti dal digest (analisi_registro.md §3)"))


def elenco(testo, noti):
    """«CONOSCENZE...: a, b, c» -> nomi; le virgole dentro i nomi noti («Lavoro, energia e potenza») non separano."""
    tk = (testo[len(PREFISSO):] if testo.startswith(PREFISSO) else testo).split(", ")
    out, i = [], 0
    while tk != [""] and i < len(tk):
        j = next(j for j in range(len(tk), i, -1) if ", ".join(tk[i:j]) in noti or j == i + 1)
        out.append(", ".join(tk[i:j]))
        i = j
    return out


def cmd_gruppi(cm, radice):
    d = cartella(radice, cm)
    wb = load_workbook(d / "insufficienti.xlsx")
    ws = wb["Alunni"]
    col = {c.value: c.column for c in ws[1]}
    nomi = nomi_cm(d)
    sigle = {v: k for k, v in nomi.items()}
    ins = {r: tuple(sorted(elenco(ws.cell(r, col[COL_ARG]).value or "", set(sigle)))) for r in range(2, ws.max_row + 1)}
    gruppi = sorted({g for g in ins.values() if g}, key=lambda g: (-sum(x == g for x in ins.values()), g))
    for r, g in ins.items():
        ws.cell(r, col[COL_VER]).value = f"REC{gruppi.index(g) + 1}" if g else None
        if not g:
            print(f"Attenzione: {ws.cell(r, col['Codice']).value} senza argomenti da recuperare: nessuna versione", file=sys.stderr)
    wb.save(d / "insufficienti.xlsx")
    out = [{"versione": f"REC{k}", "argomenti": list(g), "sigle": [sigle.get(x) for x in g], "alunni": sum(x == g for x in ins.values())} for k, g in enumerate(gruppi, 1)]
    (d / "gruppi_recupero.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(out)} versioni di recupero per {sum(o['alunni'] for o in out)} alunni:")
    for o in out:
        print(f"  {o['versione']} ({o['alunni']}): {', '.join(o['argomenti'])}")


def cmd_fonti(cm, radice):
    d = cartella(radice, cm)
    gruppi = json.loads((d / "gruppi_recupero.json").read_text(encoding="utf-8"))
    cerca = {n: s for g in gruppi for n, s in zip(g["argomenti"], g["sigle"])}  # corrispondenza per sigla o nome completo: il resto lo abbina l'agente
    out, registri = defaultdict(list), set()
    for c in sorted(Path(radice).glob("[0-9][0-9]_*/registri/registro_*.xlsx")):
        v = c.stem.removeprefix("registro_")
        info = cartelle.progetto(c.parent.parent).get("versioni", {}).get(v, {})
        if "_" in v or info.get("finalita") == "recupero":  # solo prove ordinarie: niente adattate né recuperi
            continue
        try:
            righe = registro_xlsx.read(c)
        except (ValueError, SystemExit) as e:
            print(f"Attenzione: {c.relative_to(radice)} non letto ({e})", file=sys.stderr)
            continue
        for r in righe:
            registri.add((c.parent.parent.name, v, r["Sigla argomento"], r["Nome completo argomento"]))
            for n, s in cerca.items():
                if r["Sigla argomento"] == s or r["Nome completo argomento"] == n:
                    out[n].append({"cartella": c.parent.parent.name, "versione": v, **{k: r.get(k) for k in (
                        "ID evidenza", "Esercizio", "Punto/gruppo", "Indicatore", "Livello", "Max", "Descrizione evidenza")}})
    senza = [n for n in cerca if n not in out]
    (d / "fonti_recupero.json").write_text(json.dumps({"per_argomento": out, "senza_corrispondenza": senza, "argomenti_dei_registri": [
        dict(zip(("cartella", "versione", "sigla", "nome"), x)) for x in sorted(registri)]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{sum(map(len, out.values()))} evidenze in {len(out)} argomenti. Da abbinare a mano ai registri: {', '.join(senza) or 'nessuno'}")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="cmd", required=True)
    z = s.add_parser("analizza")
    z.add_argument("cm"); z.add_argument("csv", nargs="?"); z.add_argument("--nome", action="append", default=[])
    s.add_parser("gruppi").add_argument("cm")
    s.add_parser("fonti").add_argument("cm")
    for x in s.choices.values():
        x.add_argument("--radice", default=".")
    x = a.parse_args()
    if x.cmd == "analizza":
        cmd_analizza(x.cm, x.csv, x.radice, x.nome)
    else:
        {"gruppi": cmd_gruppi, "fonti": cmd_fonti}[x.cmd](x.cm, x.radice)
