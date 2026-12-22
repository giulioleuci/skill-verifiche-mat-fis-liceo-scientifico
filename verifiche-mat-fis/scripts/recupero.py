#!/usr/bin/env python3
"""Recupero per gruppi di argomenti: abbinamento in un foglio ODS, gruppi REC<n>_<ARGOMENTI>, controlli e report degli esiti.

Uso: recupero.py nuovo NN_NOME                   elenca in JSON le prove e i quiz della radice con i loro argomenti: chiedi al docente di quali fare il recupero (exit 3)
     recupero.py nuovo NN_NOME NN_PROVA[,NN_PROVA…]   crea controlli/gruppi_recupero.ods con gli argomenti di quelle prove (anche SIGLA per aggiungerne uno):
                                                 una colonna per argomento, una riga per codice anonimo (S01…); il docente mette «x» = da recuperare
     recupero.py tabella NN_NOME FILE|-          dalla tabella del docente (ODS, XLSX, CSV o testo; «-» = incollata su stdin): argomenti in colonna, un alunno per riga,
                                                 solo i simboli della legenda, mai nomi. Riempie lo stesso foglio (da recuperare = ✗ e ◐) e forma subito i gruppi
     recupero.py gruppi NN_NOME                  raggruppa i codici con gli stessi argomenti, scrive controlli/gruppi_recupero.json con ID REC<n>_<ARGOMENTI>, durata proposta (60, 90, 120 o più) ed esercizi
     recupero.py verifica NN_NOME                JSON; exit 1 con errori: durata, argomenti, esercizi comuni identici, nessun registro (REGOLA-REC-01..04)
     recupero.py esiti NN_NOME                   dal foglio controlli/esiti_recupero.ods (codice, argomento, NR|PR|R) scrive controlli/report_recupero.md, anonimo, per argomento
Il recupero è superato per argomento. Il registro del recupero non si genera mai. Non assegna esiti: li decide il docente.
"""
import csv
import itertools
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import brief
import cartelle
import progetto
import quiz
import regole
from regole import problema as _p
import scaletta
import tabelle
import tempi

ESITI = ("NR", "PR", "R")
RIGHE_ALUNNI = 30  # righe S01… già pronte: il docente ne aggiunge o toglie
# legenda del docente -> da recuperare? («✗» e «◐» sono equivalenti: stessa prova)
SIMBOLI = {"✗": True, "◐": True, "✓": False, "✓R": False, "–": False, "-": False, "—": False, "✗NR": False, "✗NM": False}
FOGLIO, ESITI_FOGLIO, GRUPPI = "gruppi_recupero.ods", "esiti_recupero.ods", "gruppi_recupero.json"


def _cartella(c):
    d = cartelle.percorso(c, "controlli", crea=True)
    if not (d / ".gitignore").exists():
        (d / ".gitignore").write_text("*_recupero.ods\n", encoding="utf-8")  # una riga per alunno: privata anche se anonima
    return d


def _slug(nome):
    """Sigla da un nome esteso: minuscole senza accenti, al più 40 caratteri senza spezzare le parole."""
    s = re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()).strip("_")
    return s if len(s) <= 40 else s[:41].rsplit("_", 1)[0][:40]


def id_versione(k, sigle):
    """REC<k>_<ARGOMENTI> (REGOLA-REC-05): tutti gli argomenti. Un nome di file ha al più 255 byte: oltre 200 caratteri si accorciano le sigle più lunghe."""
    for largo in range(40, 0, -1):
        nome = "_".join([f"REC{k}", *(_slug(s)[:largo].rstrip("_").upper() for s in sigle)])
        if len(nome) <= 200:
            break
    return nome


def argomenti_prova(d):
    """{sigla: nome} di una prova (registri, altrimenti scalette) o di un quiz (domande), in ordine di comparsa.
    Dei registri legge solo le due colonne dell'argomento: valgono anche quelli con sigle o schema precedenti."""
    dati = cartelle.progetto(d)
    if dati["tipo"] == "quiz":
        coppie = [(q["arg"], None) for qs in quiz.leggi_domande(cartelle.percorso(d, "domande")).values() for q in qs]
    else:
        coppie = []
        for f in sorted({f.with_suffix(".ods") for f in (d / "registri").glob("registro_*") if "_DEPRECATO" not in f.name}):
            ws = tabelle.apri(f).attivo
            s, n = (ws.intestazione().index(k) + 1 for k in ("Sigla argomento", "Nome completo argomento"))
            coppie += [(ws.valore(i, s), ws.valore(i, n)) for i in range(2, ws.max_row + 1)]
        coppie = coppie or [(x["Sigla"], None) for f in sorted((d / "scalette").glob("scaletta_*.md")) for x in scaletta.leggi(f.read_text(encoding="utf-8"))[0]]
    nomi = cartelle.argomenti(dati.get("preferenze", {}))
    return {s: nomi.get(s) or n or s for s, n in coppie if s and s != "TRASVERSALE"}


def prove(c):
    """Prove e quiz della stessa radice fra cui il docente sceglie; esclusi i recuperi."""
    c, out = Path(c).resolve(), []
    for d in sorted(d for d in c.parent.iterdir() if d != c and cartelle.NN.match(d.name) and (d / "progetto.json").is_file()):
        try:
            if any(v.get("finalita") == "recupero" for v in (cartelle.progetto(d).get("versioni") or {}).values()):
                continue
            arg = argomenti_prova(d)
        except (ValueError, OSError, SystemExit) as e:
            print(f"Attenzione: {d.name} non leggibile ({e})", file=sys.stderr)
            continue
        if arg:
            out.append({"prova": d.name, "argomenti": arg})
    return out


def _foglio(c, colonne, alunni):
    """Scrive gruppi_recupero.ods. colonne: {sigla: (nome, [origini])}; alunni: un insieme di sigle da recuperare per riga."""
    dst = _cartella(c) / FOGLIO
    libro = tabelle.Libro()  # righe 2 e 3 senza codice: `gruppi` le salta
    libro.crea("Alunni", [["Codice", *colonne], [None, *(n for n, _ in colonne.values())], [None, *(", ".join(p) for _, p in colonne.values())],
                          *([f"S{i:02d}", *("x" if s in da else None for s in colonne)] for i, da in enumerate(alunni, 1))],
               larghezze={1: 10, **dict.fromkeys(range(2, len(colonne) + 2), 26)}, blocca=(3, 1), stile="intestazione", centrate=range(2, len(colonne) + 2))
    libro.salva(dst)
    return dst


def leggi_tabella(origine):
    """(nomi degli argomenti, righe di celle) della tabella del docente. Gli errori non ripetono il contenuto: potrebbe essere un nome."""
    if origine != "-" and Path(origine).suffix.lower() in (".ods", ".xlsx"):
        righe = tabelle.apri(origine).attivo.righe
    else:
        testo = sys.stdin.read() if origine == "-" else Path(origine).read_text(encoding="utf-8-sig")
        linee = [x for x in testo.splitlines() if x.strip() and not x.strip().lower().startswith("legenda")]
        # il separatore si legge da una riga di simboli: i nomi degli argomenti possono contenere virgole
        sep = next((s for s in "\t;," if len(linee) > 1 and s in linee[1]), None)
        righe = csv.reader(linee, delimiter=sep) if sep else (re.split(r"\s{2,}", x.strip()) for x in linee)
    righe = [[" ".join(str(x if x is not None else "").split()) for x in r] for r in righe]
    righe = [r for r in righe if any(r) and not next(filter(None, r)).lower().startswith("legenda")]
    if len(righe) < 2:
        raise ValueError("tabella vuota: servono una riga con gli argomenti e una riga per alunno")
    nomi = righe[0]
    while not nomi[-1]:
        nomi.pop()
    if any(not n or n.upper() in SIMBOLI for n in nomi):
        raise ValueError("la prima riga deve contenere il nome di ogni argomento")
    dati = []
    for i, r in enumerate(righe[1:], 2):
        celle = [re.sub(r"[\s\ufe0e\ufe0f]", "", x).upper() for x in r]
        celle += [""] * (len(nomi) - len(celle))
        for j, x in enumerate(celle, 1):
            if (x not in SIMBOLI) if j <= len(nomi) else x:
                raise ValueError(f"tabella, riga {i}, cella {j}: vuota o fuori legenda ({' '.join(SIMBOLI)}). Solo argomenti e simboli, mai nomi o codici degli alunni")
        dati.append(celle[:len(nomi)])
    return nomi, dati


def tabella(c, origine):
    """Dalla tabella del docente al foglio dei gruppi. Un nome fuori dalle schede diventa argomento locale: l'ha scritto il docente."""
    dst = _cartella(c) / FOGLIO
    if dst.exists() and any(x not in (None, "") for r in tabelle.apri(dst).attivo.righe[1:] if r and r[0] for x in r[1:]):
        raise ValueError(f"{dst.name} ha già delle crocette: modificalo a mano o eliminalo")
    nomi, dati = leggi_tabella(origine)
    noti, sigle = cartelle.argomenti(cartelle.progetto(c).get("preferenze", {})), []
    for nome in nomi:
        trovate = [nome] if nome in noti else [s for s, n in noti.items() if n.casefold() == nome.casefold()]
        if len(trovate) > 1:
            raise ValueError(f"«{nome}» è il nome di più argomenti ({', '.join(trovate)}): nella prima riga scrivi la sigla giusta per l'anno")
        sigle.append(trovate[0] if trovate else _slug(nome))
    for s, nome in zip(sigle, nomi):
        if s != nome and noti.get(s, "").casefold() != nome.casefold():
            progetto.argomento(c, s, nome, locale=s not in noti)
            print(f"Avviso: «{nome}» non è un nome delle schede: {'usato per la sigla' if s in noti else 'nuovo argomento locale'} {s}", file=sys.stderr)
    noti = cartelle.argomenti(cartelle.progetto(c).get("preferenze", {}))
    _foglio(c, {s: (noti[s], ["tabella del docente"]) for s in sigle}, [{s for s, x in zip(sigle, r) if SIMBOLI[x]} for r in dati])
    return gruppi(c)


def nuovo(c, voci):
    if (_cartella(c) / FOGLIO).exists():
        raise ValueError(f"{FOGLIO} esiste già: modificalo a mano")
    attuali = cartelle.argomenti(cartelle.progetto(c).get("preferenze", {}))
    colonne = {}  # sigla -> (nome, prove di origine)
    for voce in dict.fromkeys(voci):
        if cartelle.NN.match(voce):
            trovati, origine = argomenti_prova(Path(c).resolve().parent / voce), voce
            if not trovati:
                raise ValueError(f"{voce}: nessun argomento in registri, scalette o domande")
        elif voce in attuali:
            trovati, origine = {voce: attuali[voce]}, "aggiunto dal docente"
        else:
            raise ValueError(f"{voce}: né una cartella NN_NOME né una sigla delle schede")
        for s, n in trovati.items():
            colonne.setdefault(s, (n, []))[1].append(origine)
    if vecchie := [s for s in colonne if s not in attuali]:
        print(f"Attenzione: sigle non più nelle schede: {', '.join(vecchie)}. Concorda col docente quelle attuali e correggi la riga 1.", file=sys.stderr)
    return _foglio(c, colonne, [()] * RIGHE_ALUNNI)


def proposta(n_argomenti, margine_pct):
    """(durata, esercizi per argomento) con il margine minimo di tempi.verifica. Nessun limite agli argomenti:
    se non bastano 120 minuti con un esercizio ciascuno, la durata cresce di 30 in 30."""
    v = regole.valori()
    basta = lambda esercizi, durata: n_argomenti * esercizi * v["recupero_minuti_per_esercizio"] * 100 <= durata * (100 - margine_pct)
    for esercizi in (v["recupero_esercizi_per_argomento"], 1):
        for durata in v["recupero_durate"]:
            if basta(esercizi, durata):
                return durata, esercizi
    return next(d for d in itertools.count(v["recupero_durate"][-1] + 30, 30) if basta(1, d)), 1


def _margine(c):
    classe = brief.valori(c).get("livello_classe") if cartelle.percorso(c, "brief").is_file() else None
    return regole.valori()["margine_minimo_pct"].get(classe, regole.valori()["margine_minimo_pct"]["medio"])


def gruppi(c):
    c = Path(c)
    ws = tabelle.apri(_cartella(c) / FOGLIO).attivo
    sigle = [ws.valore(1, k) for k in range(2, len(ws.righe[0]) + 1)]
    per, vuoti = Counter(), 0
    for r in range(2, ws.max_row + 1):
        if not ws.valore(r, 1):
            continue
        celle = [str(ws.valore(r, k) or "").strip().lower() for k in range(2, len(sigle) + 2)]
        if estranee := [k for k, x in enumerate(celle, 2) if x not in ("", "x")]:
            raise ValueError(f"cella {tabelle.colonna(estranee[0])}{r}: solo «x» oppure vuoto")
        g = tuple(dict.fromkeys(s for s, x in zip(sigle, celle) if x))  # due sigle vecchie possono diventare la stessa
        if g:
            per[g] += 1
        else:
            vuoti += 1
    if not per:
        raise ValueError(f"nessun argomento da recuperare in {FOGLIO}: il docente segna «x» o fornisce la tabella con ✗ e ◐")
    if vuoti:
        print(f"Attenzione: {vuoti} alunni senza argomenti da recuperare: nessuna versione", file=sys.stderr)
    out, nomi = [], cartelle.argomenti(cartelle.progetto(c).get("preferenze", {}))
    for k, (g, n) in enumerate(sorted(per.items(), key=lambda x: (-x[1], x[0])), 1):
        durata, esercizi = proposta(len(g), _margine(c))
        out.append({"versione": id_versione(k, g), "argomenti": [nomi.get(s, s) for s in g], "sigle": list(g), "alunni": n, "durata_proposta": durata, "esercizi_per_argomento": esercizi,
                    "comuni": sorted(s for s in g if sum(s in h for h in per) > 1)})
    (_cartella(c) / GRUPPI).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def verifica(c):
    c = Path(c)
    f = _cartella(c) / GRUPPI
    if not f.is_file():
        raise ValueError("manca controlli/gruppi_recupero.json: lancia `recupero.py gruppi`")
    versioni = progetto.carica(c).get("versioni", {})
    out, per_sigla = [], {}
    for g in json.loads(f.read_text(encoding="utf-8")):
        v = g["versione"]
        if v not in versioni:
            continue
        if versioni[v].get("finalita") != "recupero":
            out.append(_p("REGOLA-REC-01", "errore", v, "versione di gruppo senza finalità recupero", f"progetto.py versione … {v} --finalita recupero"))
        if versioni[v]["durata_minuti"] < regole.valori()["recupero_durate"][0] or versioni[v]["durata_minuti"] % 30:
            out.append(_p("REGOLA-REC-02", "errore", v, f"durata {versioni[v]['durata_minuti']} min: servono multipli di 30, da 60 in su", "Scegli la durata proposta dai gruppi e confermala col docente."))
        if cartelle.percorso(c, "registro", v).exists():
            out.append(_p("REGOLA-REC-04", "errore", v, "registro di una prova di recupero", "Elimina il registro: per il recupero non si genera."))
            continue
        if not cartelle.percorso(c, "scaletta", v).is_file():
            continue
        r = scaletta.analizza(c, v)
        out += [_p("REGOLA-REC-02", "errore", v, e, "Correggi la scaletta.") for e in r["errori"]]
        try:
            out += tempi.verifica(c, v)["problemi"]
        except ValueError as e:
            out.append(_p("REGOLA-TEM-01", "avviso", v, str(e), "Imposta il livello della classe."))
        for s in g["sigle"]:
            righe = [x for x in r["righe"] if x["Sigla"] == s and x["Svolgimento"] != scaletta.VUOTO]  # solo i punti, non la riga dell'esercizio
            if not righe:
                out.append(_p("REGOLA-REC-02", "errore", v, f"argomento {s} senza esercizi", "Aggiungi almeno un esercizio per argomento."))
            elif len(righe) < 2:
                out.append(_p("REGOLA-REC-02", "avviso", v, f"argomento {s} con un solo punto", "Preferisci più di un esercizio per argomento."))
            per_sigla.setdefault(s, {})[v] = sorted(re.sub(r"\s+", " ", x["Consegna"]) for x in righe)
        out += [_p("REGOLA-REC-02", "errore", v, f"argomenti della scaletta {sorted(extra)} fuori dal gruppo", "Un gruppo svolge solo i suoi argomenti.")
                for extra in [{x["Sigla"] for x in r["righe"] if x["Svolgimento"] != scaletta.VUOTO} - set(g["sigle"])] if extra]
    for s, vs in per_sigla.items():
        if len({tuple(x) for x in vs.values()}) > 1:
            out.append(_p("REGOLA-REC-03", "errore", s, f"esercizi diversi su un argomento condiviso: {', '.join(sorted(vs))}", "Usa gli stessi esercizi, stessi dati e peso, in tutte le versioni che condividono l'argomento."))
    return out


def esiti(c):
    c = Path(c)
    ws = tabelle.apri(_cartella(c) / ESITI_FOGLIO).attivo
    conta = {}
    for r in range(2, ws.max_row + 1):
        cod, arg, e = (str(ws.valore(r, k) or "").strip() for k in (1, 2, 3))
        if not cod:
            continue
        if e.upper() not in ESITI:
            raise ValueError(f"riga {r}: esito {e!r} non valido (NR, PR, R)")
        conta.setdefault(arg, Counter())[e.upper()] += 1
    L = ["# Esiti del recupero per argomento", "", "Dati aggregati e anonimi; il recupero è superato per argomento (nessuna soglia complessiva).", "",
         "| Argomento | NR | PR | R | Alunni |", "|---|---|---|---|---|"]
    L += [f"| {a} | {n['NR']} | {n['PR']} | {n['R']} | {sum(n.values())} |" for a, n in sorted(conta.items())]
    nr = [a for a, n in sorted(conta.items()) if n["NR"]]
    L += ["", "Argomenti con almeno un NR (da riproporre): " + (", ".join(nr) or "nessuno")]
    dst = _cartella(c) / "report_recupero.md"
    dst.write_text("\n".join(L) + "\n", encoding="utf-8")
    return dst


if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if len(a) == 2 and a[0] == "nuovo":
            print(json.dumps({"domanda": "Di quali prove fai il recupero (una o più cartelle)? In alternativa dammi la tabella argomenti × alunni, senza nomi: file o incollata in chat.", "prove": prove(a[1])}, ensure_ascii=False, indent=1))
            sys.exit(brief.PENDENTE)
        elif len(a) == 3 and a[0] == "nuovo":
            print(nuovo(a[1], a[2].split(",")))
        elif len(a) == 3 and a[0] == "tabella":
            print(json.dumps(tabella(a[1], a[2]), ensure_ascii=False, indent=1))
        elif len(a) == 2 and a[0] == "gruppi":
            print(json.dumps(gruppi(a[1]), ensure_ascii=False, indent=1))
        elif len(a) == 2 and a[0] == "verifica":
            r = verifica(a[1])
            print(json.dumps(r, ensure_ascii=False, indent=1))
            sys.exit(1 if any(x["severita"] == "errore" for x in r) else 0)
        elif len(a) == 2 and a[0] == "esiti":
            print(esiti(a[1]))
        else:
            sys.exit(__doc__)
    except (ValueError, OSError, KeyError) as e:
        sys.exit(f"Errore: {e}")
