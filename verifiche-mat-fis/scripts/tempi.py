#!/usr/bin/env python3
"""Tempi: stima riproducibile e margine (REGOLA-TEM-01..03) dalla tabella della scaletta.

Uso: tempi.py NN_NOME V     problemi in JSON {regola, severita, posizione, messaggio, correzione}; exit 1 con errori (anche `progetto.py tempi …`)
Moduli: `stima_punto(parole, passaggi, difficolta, figura, profilo)` e `contatore_parole(testo)` per proporre i minuti di un punto
dai valori di references/tempi_standard.json; `operazioni(espressione)` conta le operazioni con sympy (proxy dei passaggi di calcolo).
Il tempo è quello dello studente medio. Il fattore di tempo delle versioni ridotte o adattate si chiede sempre al docente.
"""
import json
import math
import re
import sys
from pathlib import Path

import brief
import cartelle
import progetto
import regole
import scaletta

STANDARD = Path(__file__).resolve().parent.parent / "references" / "tempi_standard.json"


def standard(profilo):
    return json.loads(STANDARD.read_text(encoding="utf-8"))["profili"][profilo]


def contatore_parole(testo):
    """Parole del testo senza formule ($…$) né comandi LaTeX."""
    t = re.sub(r"\$[^$]*\$|\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})*", " ", testo)
    return len(re.findall(r"[^\W\d_]+", t))


def operazioni(espressione):
    """Numero di operazioni di un'espressione (sympy.count_ops): stima dei passaggi di calcolo."""
    import sympy
    return int(sympy.count_ops(sympy.sympify(espressione)))


def stima_punto(parole, passaggi, difficolta, figura, profilo):
    """Minuti interi (comprensione, svolgimento, controllo) di un punto per lo studente medio del profilo."""
    s = standard(profilo)
    comprensione = s["comprensione_base"] + parole * s["lettura_per_100_parole"] / 100
    svolgimento = passaggi * (s["scrittura_per_passaggio"] + s["calcolo_per_passaggio"][difficolta]) + (s["figura"] if figura else 0)
    controllo = svolgimento * s["controllo_pct"] / 100
    return {"comprensione": math.ceil(comprensione), "svolgimento": math.ceil(svolgimento), "controllo": math.ceil(controllo)}


def _p(regola, severita, posizione, messaggio, correzione):
    return {"regola": regola, "severita": severita, "posizione": posizione, "messaggio": messaggio, "correzione": correzione}


def verifica(c, v):
    r = scaletta.analizza(c, v)
    dati = progetto.carica(c)["versioni"][v]
    classe = brief.valori(c).get("livello_classe") if cartelle.percorso(c, "brief").is_file() else None
    classe = classe or progetto.carica(c).get("preferenze", {}).get("livello_classe")
    if classe not in regole.valori()["margine_minimo_pct"]:
        raise ValueError("livello della classe sconosciuto: chiedilo al docente (brief livello_classe)")
    out = []
    fattore = dati.get("fattore_tempo")
    if dati.get("base") and not fattore:
        out.append(_p("REGOLA-TEM-02", "errore", v, "versione ridotta o adattata senza fattore di tempo", "Chiedi al docente il fattore e registralo: progetto.py versione … --fattore-tempo X."))
    stima = r["minuti"] * (fattore or 1)
    durata = r["durata"]
    margine = (durata - stima) / durata * 100
    minimo = regole.valori()["margine_minimo_pct"][classe]
    if margine < minimo:
        out.append(_p("REGOLA-TEM-01", "errore", v, f"stima {stima:g} min su {durata}: margine {margine:.0f}% (minimo {minimo}% per classe {classe})", "Riduci i punti o rivedi i tempi."))
    if dati.get("tempo_osservato_minuti"):
        out.append(_p("REGOLA-TEM-01", "avviso", v, f"tempo osservato {dati['tempo_osservato_minuti']} min contro stima {stima:g}", "Tara tempi_standard.json."))
    por_esercizio = {}
    for p in r["punti"]:
        e = re.match(r"\d+", p["ID"])[0]
        por_esercizio[e] = por_esercizio.get(e, 0) + p["minuti"]
    if cartelle.percorso(c, "registro", v).is_file() and r["minuti"]:
        import registro_evidenze
        righe = registro_evidenze.read(cartelle.percorso(c, "registro", v))
        punti = {}
        for x in righe:
            punti[str(x["Esercizio"])] = punti.get(str(x["Esercizio"]), 0) + x["Max"]
        soglia = regole.valori()["scarto_peso_tempo_pp"]
        for e, m in por_esercizio.items():
            scarto = abs(punti.get(e, 0) / 10 - m / r["minuti"] * 100)
            if scarto > soglia:
                out.append(_p("REGOLA-TEM-03", "avviso", f"esercizio {e}", f"{punti.get(e, 0) / 10:g}% dei punti e {m / r['minuti'] * 100:.0f}% dei minuti", "Ribilancia punti o tempi."))
    return {"stima_minuti": stima, "durata_minuti": durata, "margine_pct": round(margine, 1), "classe": classe, "problemi": out + [_p("SCALETTA", "errore", v, e, "Correggi la scaletta.") for e in r["errori"]]}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        r = verifica(sys.argv[1], sys.argv[2])
    except (ValueError, OSError, KeyError) as e:
        sys.exit(f"Errore: {e}")
    print(json.dumps(r, ensure_ascii=False, indent=1))
    sys.exit(1 if any(x["severita"] == "errore" for x in r["problemi"]) else 0)
