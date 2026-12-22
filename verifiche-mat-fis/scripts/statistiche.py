#!/usr/bin/env python3
"""Statistiche comuni a prove scritte e quiz, storico e report di classe (nessun nome di alunno).

Uso: statistiche.py chiudi NN_NOME      aggiorna _storico/storico.csv/ods nella radice e segna la prova come chiusa
     statistiche.py report NN_NOME      scrive report_classe.md accanto alle statistiche (statistiche/ nei quiz, statistiche/<ID>/ nelle prove)
Le tabelle (statistiche_*.csv, statistiche.md) le scrivono quiz.py e importa.py con scrivi().
"""
import csv
import io
import json
import re
import statistics as st
import sys
from pathlib import Path

import cartelle
import grafici
import regole
import tabelle

N_MIN = 20       # sotto questo numero di alunni discriminazione e affidabilita' sono poco affidabili
DEBOLE = 60      # media % sotto la quale un indicatore o argomento e' segnalato come debole
FASCE = 10


def percentile(v, p):
    """Interpolazione lineare su una lista ordinata (come numpy)."""
    k = (len(v) - 1) * p / 100
    lo = int(k)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def descrittive(perc):
    p = sorted(perc)
    return [("Studenti", len(p)), ("Media %", round(st.fmean(p), 2)), ("Mediana %", round(st.median(p), 2)),
            ("Deviazione standard %", round(st.pstdev(p), 2)), ("Minimo %", round(p[0], 2)), ("Massimo %", round(p[-1], 2)),
            ("Q1 %", round(percentile(p, 25), 2)), ("Q3 %", round(percentile(p, 75), 2))]


def fasce(perc):
    return [[f"{i * FASCE}-{i * FASCE + FASCE - 1 if i < 9 else 100}",
             sum(i * FASCE <= max(x, 0) < i * FASCE + FASCE or (i == 9 and x >= 100) for x in perc)] for i in range(10)]  # % negative (errate negative): prima fascia


def discriminazione(frazioni, tot):
    """Media del gruppo alto meno gruppo basso (27% per totale); None con meno di 2 alunni."""
    n = len(tot)
    if n < 2:
        return None
    k = max(1, int(n * 0.27))
    ordine = sorted(range(n), key=lambda i: -tot[i])
    return round(st.fmean(frazioni[i] for i in ordine[:k]) - st.fmean(frazioni[i] for i in ordine[-k:]), 2)


def affidabilita(M):
    """Alpha di Cronbach (KR-20 se gli item valgono 0/1) ed errore standard di misura, in unita' del totale.
    M: una lista di punteggi per item. (None, None) se non calcolabili."""
    k, n = len(M), len(M[0]) if M else 0
    tot = [sum(c) for c in zip(*M)]
    if k < 2 or n < 2 or st.pvariance(tot) == 0:
        return None, None
    a = k / (k - 1) * (1 - sum(st.pvariance(i) for i in M) / st.pvariance(tot))
    return round(a, 2), round(st.pstdev(tot) * max(0, 1 - a) ** 0.5, 2)


def segnale(raggiunta, disc):
    """Nota «rivedere» di un item; raggiunta = quota (0-1) di alunni che l'hanno risolto."""
    note = []
    if disc is not None and disc < 0:
        note.append("rivedere: discriminazione negativa")
    if raggiunta < 0.10:
        note.append("rivedere: raggiunta da meno del 10%")
    elif raggiunta > 0.95:
        note.append("raggiunta da oltre il 95%: poco informativa")
    return "; ".join(note)


def affidabilita_righe(M, n, unita):
    a, sem = affidabilita(M)
    r = [("Affidabilità (alpha di Cronbach / KR-20)", a if a is not None else "n.d."),
         (f"Errore standard di misura ({unita})", sem if sem is not None else "n.d.")]
    if n < N_MIN:
        r.append(("Avviso", f"meno di {N_MIN} alunni: discriminazione e affidabilità poco attendibili"))
    return r


def in_bianco(punti, massimo):
    """Evidenza «al 10%»: 10% del massimo, arrotondato per difetto o per eccesso (REGOLA-PRE-01)."""
    return punti > 0 and abs(punti - massimo / 10) <= 0.5


def prerequisiti(rows, punti):
    """Prerequisiti non acquisiti (sotto il `DEBOLE`% del massimo), per la classe e per alunno, con l'argomento in cui emergono.
    Nessuna soglia sul numero di evidenze; fuori le evidenze non assegnate e quelle in bianco (10%)."""
    conti = {}  # (prerequisito, argomento) -> {alunno: [non acquisite, valutate]}
    for r in rows:
        pre = r.get("Sigla prerequisito")
        if not pre:
            continue
        for a, p in punti.items():
            x = p.get(r["ID evidenza"])
            if x is None or in_bianco(x, r["Max"]):
                continue
            c = conti.setdefault((pre, r["Sigla argomento"]), {}).setdefault(a, [0, 0])
            c[0] += 100 * x < DEBOLE * r["Max"]
            c[1] += 1
    classe, alunni = [], []
    for (pre, arg), per in sorted(conti.items()):
        deboli = sum(1 for n, _ in per.values() if n)
        if deboli:
            classe.append(["Classe", pre, arg, sum(n for n, _ in per.values()), sum(t for _, t in per.values()), f"{deboli} su {len(per)}"])
        alunni += [[a, pre, arg, n, t, ""] for a, (n, t) in per.items() if n]
    return (["Alunno", "Prerequisito", "Argomento", "Evidenze non acquisite", "Evidenze valutate", "Alunni"], classe + sorted(alunni))


def prova(rows, punti):
    """Tabelle di una prova scritta. rows: righe del registro; punti: {alunno: {ID evidenza: punti}}.
    Un'evidenza assente per un alunno non gli era assegnata: esce dalle statistiche e il totale si riporta su quelle assegnate."""
    import conversione_voto
    alunni = sorted(punti)
    M = [[punti[a].get(r["ID evidenza"]) for a in alunni] for r in rows]  # None = non assegnata
    mx = sum(r["Max"] for r in rows)
    tot = [sum(x for x in c if x is not None) * mx / sum(r["Max"] for r, x in zip(rows, c) if x is not None) for c in zip(*M)]
    perc = [100 * t / mx for t in tot]
    voti = [conversione_voto.voto(t * 1000 / mx)[1] for t in tot]
    classe = descrittive(perc) + [("Media voto (decimi)", round(st.fmean(voti), 2)),
                                  ("Sufficienti % (voto ≥ 6)", round(100 * sum(v >= 6 for v in voti) / len(voti), 2))]
    assegnate = [v for v in M if any(x is not None for x in v)]
    completi = [j for j in range(len(alunni)) if all(v[j] is not None for v in assegnate)]  # alpha vuole la matrice piena
    classe += affidabilita_righe([[v[j] for j in completi] for v in assegnate], len(completi), "punti su 1000" if mx == 1000 else "punti")
    attesa = regole.valori()["riuscita_attesa"]
    tol = regole.valori()["tolleranza_attesa_pp"]
    evid, gruppi = [], {k: {} for k in ("Indicatore", "Livello", "Sigla argomento")}
    for r, v in zip(rows, M):
        ha = [j for j, x in enumerate(v) if x is not None]
        if not ha:
            evid.append([r["ID evidenza"], r["Esercizio"], r["Indicatore"], r["Livello"], r["Sigla argomento"], r["Max"],
                         None, None, None, None, "non assegnata a nessuno"])
            continue
        v = [v[j] for j in ha]
        fr = [x / r["Max"] for x in v]
        att = st.fmean(f >= 0.5 for f in fr)
        disc = discriminazione(fr, [tot[j] for j in ha])
        evid.append([r["ID evidenza"], r["Esercizio"], r["Indicatore"], r["Livello"], r["Sigla argomento"], r["Max"],
                     round(100 * st.fmean(fr), 1), round(100 * att, 1), round(1 - st.fmean(fr), 2), disc, segnale(att, disc)])
        for k, g in gruppi.items():
            e = g.setdefault(r[k], [0, 0, 0, 0])
            e[0] += 1; e[1] += r["Max"]; e[2] += st.fmean(v); e[3] += r["Max"] * attesa[str(r["Livello"])[0]] / 100
    def tab(nome, g):
        return ([nome, "Evidenze", "Max", "Media punti", "Media %", "Atteso %", "Scostamento pp", "Nota"],
                [[k, e[0], e[1], round(e[2], 1), round(100 * e[2] / e[1], 1), round(100 * e[3] / e[1], 1), round(100 * (e[2] - e[3]) / e[1], 1),
                  "sotto l'atteso" if 100 * (e[2] - e[3]) / e[1] < -tol else ""] for k, e in sorted(g.items())])
    return {"classe": (["Misura", "Valore"], classe),
            "evidenze": (["ID", "Esercizio", "Indicatore", "Livello", "Argomento", "Max", "Media %", "% alunni ≥50% del max",
                           "Difficoltà (1-media)", "Discriminazione", "Nota"], evid),
            "indicatori": tab("Indicatore", gruppi["Indicatore"]), "livelli": tab("Livello", gruppi["Livello"]),
            "argomenti": tab("Argomento", {k: e for k, e in gruppi["Sigla argomento"].items() if k != "TRASVERSALE"}),
            "prerequisiti": prerequisiti(rows, punti),
            "distribuzione": (["Fascia %", "Studenti"], fasce(perc))}, tot


def scrivi(dest, tabelle, titolo="Statistiche"):
    """statistiche_<nome>.csv per ogni tabella e statistiche.md riassuntivo."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    md = [f"# {titolo}\n"]
    for nome, (head, righe) in tabelle.items():
        with open(dest / f"statistiche_{nome}.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([head] + [["" if c is None else c for c in r] for r in righe])
        md.append(f"\n## {nome.capitalize()}\n")
        if nome == "classe":
            md += [f"- {r[0]}: {r[1]}" for r in righe]
        else:
            md += ["| " + " | ".join(map(str, head)) + " |", "|" + "---|" * len(head)]
            md += ["| " + " | ".join("" if c is None else str(c) for c in r) + " |" for r in righe]
    (dest / "statistiche.md").write_text("\n".join(md) + "\n", encoding="utf-8")


# ------------------------------------------------------------ storico, report

def leggi_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cartella(arg):
    c = Path(arg).resolve()
    if not cartelle.unita_statistiche(c):
        sys.exit(f"{c}: nessuna statistiche_classe.csv in statistiche/ (esegui prima correggi, correggi-quiz o importa-punteggi)")
    return c


def da_rivedere(risultati):
    """[(item, nota)] dalle tabelle evidenze o domande."""
    for nome, col in (("evidenze", "ID"), ("domande", "Foglio")):
        f = risultati / f"statistiche_{nome}.csv"
        if f.exists():
            return [(r[col], r["Nota"]) for r in leggi_csv(f) if r["Nota"].startswith("rivedere")]
    return []


def chiudi(c):
    righe = []
    adattate = {v for v, d in (cartelle.progetto(c).get("versioni") or {}).items() if d.get("tipo") == "adattata"}
    for nome, ris in cartelle.unita_statistiche(c):
        v = nome.split("/")[-1]
        if v in adattate or re.search(r"_ADATTATA\d*$", v):
            continue  # REGOLA-PRI-02: le versioni adattate non entrano nello storico
        classe = {r["Misura"]: r["Valore"] for r in leggi_csv(ris / "statistiche_classe.csv")}
        if int(classe["Studenti"]) < regole.valori()["n_min_statistiche"]:
            print(f"{nome}: meno di {regole.valori()['n_min_statistiche']} alunni, non scritta nello storico (REGOLA-PRI-02)")
            continue
        righe.append([nome, "TOTALE", classe["Studenti"], classe["Media %"]])
        if (ris / "statistiche_indicatori.csv").exists():
            righe += [[nome, r["Indicatore"], classe["Studenti"], r["Media %"]] for r in leggi_csv(ris / "statistiche_indicatori.csv")]
    sd = c.parent / "_storico"
    sd.mkdir(exist_ok=True)
    f = sd / "storico.csv"
    storico = [r for r in (list(csv.reader(f.read_text(encoding="utf-8").splitlines()))[1:] if f.exists() else [])
               if r[0] != c.name and not r[0].startswith(c.name + "/")]
    storico = sorted(storico + righe)
    buf = io.StringIO()
    csv.writer(buf).writerows([["prova", "voce", "studenti", "media_perc"]] + storico)
    cartelle.scrivi_atomico(f, buf.getvalue())  # lo storico di tutte le prove: mai a metà
    prove = sorted({r[0] for r in storico})
    voci = sorted({r[1] for r in storico}, key=lambda v: (v != "TOTALE", v))
    wb = tabelle.Libro()
    wb.crea("Andamento", [["Prova"] + voci] + [[p] + [next((float(r[3]) for r in storico if r[0] == p and r[1] == v), None) for v in voci] for p in prove],
            stile="intestazione")
    wb.salva(sd / "storico.ods")
    try:
        grafici.andamento(prove, voci, [[next((float(r[3]) for r in storico if r[0] == p and r[1] == v), None) for v in voci] for p in prove], sd / "storico.png")
    except ImportError:
        print("matplotlib mancante: grafico non prodotto (pip install matplotlib)", file=sys.stderr)
    p = c / "progetto.json"
    if p.exists():
        import storico_dati
        for v in json.loads(p.read_text(encoding="utf-8")).get("versioni", {}):
            if cartelle.percorso(c, "prova", v).is_file():
                storico_dati.registra(c, v)  # dati usati nell'anno: per non riusarli nelle prove per assenti
        d = json.loads(p.read_text(encoding="utf-8"))
        d["fase"] = "chiusa"
        for v in (d.get("versioni") or {}).values():  # elenco e stato mostrano la fase delle versioni (fase non entra nelle approvazioni)
            v["fase"] = "chiusa"
        cartelle.scrivi_atomico(p, json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print(f"Storico aggiornato: {f.name} ({len(prove)} prove). Prova segnata come chiusa.")
    proposte = []
    for nome, ris in cartelle.unita_statistiche(c):
        for item, nota in da_rivedere(ris):
            print(f"Da rivedere: {item}: {nota}")
            proposte.append(f"- {nome} · {item}: {nota}. Valuta `rivedi-prova` (testo o peso) o `genera-correttore` (criteri); non cambiare i punteggi già assegnati.")
    if proposte and cartelle.progetto(c)["tipo"] == "prova":
        (cartelle.percorso(c, "controlli", crea=True) / "proposta_revisione.md").write_text("# Proposta di revisione delle evidenze segnalate\n\n" + "\n".join(proposte) + "\n", encoding="utf-8")


def effetto(m1, s1, n1, m2, s2, n2):
    """d di Cohen (differenza delle medie / deviazione standard combinata); None se manca la variabilità."""
    sp = (((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2)) ** 0.5 if n1 + n2 > 2 else 0
    return (m1 - m2) / sp if sp else None


def confronto_parallele(unita):
    """Righe di report sul confronto fra versioni parallele: {nome: classe} -> {nome: [righe]} (REGOLA-STA-02)."""
    v = regole.valori()
    out = {n: [] for n in unita}
    nomi = sorted(unita)
    for i, a in enumerate(nomi):
        for b in nomi[i + 1:]:
            A, B = unita[a], unita[b]
            n1, n2 = int(A["Studenti"]), int(B["Studenti"])
            m1, m2 = float(A["Media %"]), float(B["Media %"])
            testa = f"{a.split('/')[-1]} contro {b.split('/')[-1]}"
            if min(n1, n2) < v["n_min_statistiche"]:  # REGOLA-PRI-02: nessuna media di una versione sotto soglia
                riga = f"{testa}: una versione ha meno di {v['n_min_statistiche']} alunni, dati omessi per riservatezza."
            else:
                testa += f": medie {m1:g}% e {m2:g}%"
                d = effetto(m1, float(A["Deviazione standard %"]), n1, m2, float(B["Deviazione standard %"]), n2)
                if d is None:
                    riga = f"{testa}; deviazione standard nulla: solo dati descrittivi."
                else:
                    esito = ("**avviso: versioni non equivalenti**" if abs(d) >= v["effetto_avviso"] else "nota: differenza moderata" if abs(d) >= v["effetto_nota"] else "equivalenti")
                    riga = f"{testa}; effetto standardizzato d = {d:.2f}: {esito} (test debole con poche decine di alunni, tolleranza indicativa)."
            out[a].append(riga)
            out[b].append(riga)
    return out


def report(c):
    unita = cartelle.unita_statistiche(c)
    for nome, ris in unita:
        report_unita(c, nome, ris)
    versioni = (cartelle.progetto(c).get("versioni") or {}) if cartelle.progetto(c)["tipo"] == "prova" else {}
    par = {n: {r["Misura"]: r["Valore"] for r in leggi_csv(ris / "statistiche_classe.csv")} for n, ris in unita
           if versioni.get(n.split("/")[-1], {}).get("tipo", "parallela") == "parallela" and (n.split("/")[-1] in versioni)}
    if len(par) > 1:
        righe = confronto_parallele(par)
        for n, ris in unita:
            if n in righe and (ris / "report_classe.md").exists():
                t = (ris / "report_classe.md").read_text(encoding="utf-8")
                if "Avviso (REGOLA-PRI-02)" not in t:
                    (ris / "report_classe.md").write_text(t + "\n## Confronto fra versioni parallele\n\n" + "\n".join(f"- {r}" for r in righe[n]) + "\n", encoding="utf-8")


def report_unita(c, nome, ris):
    classe = {r["Misura"]: r["Valore"] for r in leggi_csv(ris / "statistiche_classe.csv")}
    n_min = regole.valori()["n_min_statistiche"]
    if int(classe["Studenti"]) < n_min:  # REGOLA-PRI-02: nessun aggregato sotto soglia
        (ris / "report_classe.md").write_text(f"# Report di classe: {nome}\n\nAvviso (REGOLA-PRI-02): meno di {n_min} alunni, statistiche omesse per non rendere riconoscibili le persone. Accorpa la versione alla sua versione di origine.\n", encoding="utf-8")
        print(f"Scritto {ris.relative_to(c.parent)}/report_classe.md (solo avviso: meno di {n_min} alunni)")
        return
    L = [f"# Report di classe: {nome}\n", "Dati aggregati e anonimi.\n",
         f"- Alunni: {classe['Studenti']} · media {classe['Media %']}% · mediana {classe['Mediana %']}% · deviazione standard {classe['Deviazione standard %']}%"]
    if "Sufficienti %" in classe or "Sufficienti % (voto ≥ 6)" in classe:
        L.append(f"- Sufficienti: {classe.get('Sufficienti %', classe.get('Sufficienti % (voto ≥ 6)'))}%")
    L += [f"- {k}: {v}" for k, v in classe.items() if k.startswith(("Affidabilità", "Avviso"))]
    for nome, titolo in (("indicatori", "Indicatori"), ("argomenti", "Argomenti"), ("livelli", "Livelli")):
        f = ris / f"statistiche_{nome}.csv"
        if f.exists():
            r = sorted(leggi_csv(f), key=lambda x: float(x["Scostamento pp"]))
            L += [f"\n## {titolo} (dallo scostamento minore)\n"] + [f"- {x[list(x)[0]]}: {x['Media %']}% (atteso {x['Atteso %']}%, scostamento {x['Scostamento pp']} pp)" + (" · **sotto l'atteso** (candidato al recupero)" if x["Nota"] else "") for x in r]
    f = ris / "statistiche_prerequisiti.csv"
    if f.exists():
        pre = [x for x in leggi_csv(f) if x["Alunno"] == "Classe"]
        if pre:
            L += ["\n## Prerequisiti non acquisiti (segnalazione, non misura di padronanza)\n"] + [
                f"- {x['Prerequisito']} dentro {x['Argomento']}: {x['Alunni']} alunni, {x['Evidenze non acquisite']} evidenze su {x['Evidenze valutate']}" for x in pre]
    rv = da_rivedere(ris)
    L += ["\n## Da rivedere in una prossima prova\n"] + ([f"- {i}: {n}" for i, n in rv] or ["- nessuna segnalazione"])
    s = c.parent / "_storico" / "storico.csv"
    if s.exists():
        t = [r for r in leggi_csv(s) if r["voce"] == "TOTALE"]
        if len(t) > 1:
            L += ["\n## Andamento (media % totale)\n"] + [f"- {r['prova']}: {r['media_perc']}%" for r in t]
    (ris / "report_classe.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"Scritto {ris.relative_to(c.parent)}/report_classe.md")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("chiudi", "report"):
        sys.exit(__doc__)
    {"chiudi": chiudi, "report": report}[sys.argv[1]](cartella(sys.argv[2]))
