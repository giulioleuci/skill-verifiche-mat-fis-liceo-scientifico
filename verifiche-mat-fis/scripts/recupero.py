#!/usr/bin/env python3
"""Recupero per gruppi di argomenti: abbinamento in un foglio ODS, gruppi REC<n>, controlli e report degli esiti.

Uso: recupero.py nuovo NN_NOME SIGLA[,SIGLA…]   crea controlli/gruppi_recupero.ods: una riga per codice anonimo (S01…), una colonna per argomento («x» = da recuperare)
     recupero.py gruppi NN_NOME                  raggruppa i codici con gli stessi argomenti, scrive controlli/gruppi_recupero.json con ID REC<n>, durata proposta (60, 90 o 120) ed esercizi
     recupero.py verifica NN_NOME                JSON; exit 1 con errori: durata, argomenti, esercizi comuni identici, nessun registro (REGOLA-REC-01..04)
     recupero.py esiti NN_NOME                   dal foglio controlli/esiti_recupero.ods (codice, argomento, NR|PR|R) scrive controlli/report_recupero.md, anonimo, per argomento
Il recupero è superato per argomento. Il registro del recupero non si genera mai. Non assegna esiti: li decide il docente.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import brief
import cartelle
import progetto
import regole
from regole import problema as _p
import scaletta
import tabelle
import tempi

ESITI = ("NR", "PR", "R")
FOGLIO, ESITI_FOGLIO, GRUPPI = "gruppi_recupero.ods", "esiti_recupero.ods", "gruppi_recupero.json"


def _cartella(c):
    d = cartelle.percorso(c, "controlli", crea=True)
    if not (d / ".gitignore").exists():
        (d / ".gitignore").write_text("*_recupero.ods\n", encoding="utf-8")  # una riga per alunno: privata anche se anonima
    return d


def nuovo(c, sigle):
    dst = _cartella(c) / FOGLIO
    if dst.exists():
        raise ValueError(f"{dst.name} esiste già: modificalo a mano")
    libro = tabelle.Libro()
    libro.crea("Alunni", [["Codice", *sigle], *([f"S{i:02d}"] + [None] * len(sigle) for i in range(1, 4))], larghezze={1: 10}, blocca=(1, 1))
    libro.salva(dst)
    return dst


def proposta(n_argomenti, margine_pct):
    """(durata, esercizi per argomento) con il margine minimo; sopra 120 minuti un solo esercizio per argomento e avviso."""
    v = regole.valori()
    for esercizi in (v["recupero_esercizi_per_argomento"], 1):
        for durata in v["recupero_durate"]:
            if n_argomenti * esercizi * v["recupero_minuti_per_esercizio"] * (1 + margine_pct / 100) <= durata:
                return durata, esercizi
    return v["recupero_durate"][-1], 1


def _margine(c):
    classe = brief.valori(c).get("livello_classe") if cartelle.percorso(c, "brief").is_file() else None
    return regole.valori()["margine_minimo_pct"].get(classe, regole.valori()["margine_minimo_pct"]["medio"])


def gruppi(c):
    c = Path(c)
    ws = tabelle.apri(_cartella(c) / FOGLIO).attivo
    sigle = [ws.valore(1, k) for k in range(2, len(ws.righe[0]) + 1)]
    per = Counter()
    for r in range(2, ws.max_row + 1):
        if not ws.valore(r, 1):
            continue
        g = tuple(s for k, s in enumerate(sigle, 2) if str(ws.valore(r, k) or "").strip().lower() == "x")
        if g:
            per[g] += 1
        else:
            print(f"Attenzione: {ws.valore(r, 1)} senza argomenti: nessuna versione", file=sys.stderr)
    out = []
    for k, (g, n) in enumerate(sorted(per.items(), key=lambda x: (-x[1], x[0])), 1):
        durata, esercizi = proposta(len(g), _margine(c))
        out.append({"versione": f"REC{k}", "sigle": list(g), "alunni": n, "durata_proposta": durata, "esercizi_per_argomento": esercizi,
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
        if versioni[v]["durata_minuti"] not in regole.valori()["recupero_durate"]:
            out.append(_p("REGOLA-REC-02", "errore", v, f"durata {versioni[v]['durata_minuti']} min: ammesse {regole.valori()['recupero_durate']}", "Scegli 60, 90 o 120 minuti e confermala col docente."))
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
        if len(a) == 3 and a[0] == "nuovo":
            print(nuovo(a[1], a[2].split(",")))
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
