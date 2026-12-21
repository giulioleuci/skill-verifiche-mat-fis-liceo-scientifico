#!/usr/bin/env python3
"""Foglio ODS delle domande del quiz: scrittura da JSON e controllo.

Uso: domande_foglio.py write NN_QUIZ domande/domande_<tema>.json    scrive NN_QUIZ/domande/domande.ods e lo controlla
     domande_foglio.py check NN_QUIZ                               controlla NN_QUIZ/domande/domande.ods
     domande_foglio.py approva NN_QUIZ                             conferma dopo consenso del docente
     domande_foglio.py anteprima NN_QUIZ                           scrive controlli/anteprima_domande.pdf per il docente
domande.json: [{"argomento": "retta_analitica", "indicatore": "ANA", "versioni": [
    {"testo": "...", "corretta": "...", "errate": ["...", "...", "..."], "colonne": 2, "punti": [4, 1, 0]}]}]
Una domanda = un foglio (D01, D02...); ogni versione e' una riga, quiz.py ne sceglie una per variante.
"indicatore", "argomento", "colonne" e "punti" (corretta, non data, errata) sono facoltativi.
Per un ordine fisso, "ordine" elenca tutte le alternative e "fisse" indica quante restano in coda.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

import cartelle
import progetto
import quiz
import tabelle
from fascicolo import elenco, pdflatex, tex


def scrivi(domande, dst):
    if not domande or any(not d.get("versioni") for d in domande):
        return ["Serve almeno una domanda con almeno una versione per foglio"], [], ""
    libro = tabelle.Libro()
    for n, d in enumerate(domande, 1):
        versioni = d["versioni"]
        alternative = [v.get("ordine", v["errate"]) for v in versioni]
        k = max(map(len, alternative))
        ws = libro.crea(f"D{n:02d}", stile="intestazione")
        head = ["Testo della domanda", "Risposta corretta"] + [f"Alternativa {i}" for i in range(1, k + 1)] + ["Numero Colonne Alternative"]
        punti = any(v.get("punti") for v in versioni)
        fisse = any(v.get("fisse") is not None for v in versioni)
        head += ["Punteggio corretta", "Punteggio non data", "Punteggio errata"] * punti + ["Indicatore"] * ("indicatore" in d) + ["Argomento"] * ("argomento" in d)
        if fisse:
            head.append("Alternative fisse")
        ws.append(head)
        for v, opzioni in zip(versioni, alternative):
            riga = [v["testo"], v["corretta"], *opzioni, *([None] * (k - len(opzioni))), v.get("colonne", 1)]
            riga += list(v.get("punti") or [None] * 3) * punti + [d.get("indicatore")] * ("indicatore" in d) + [d.get("argomento")] * ("argomento" in d)
            if fisse:
                riga.append(v.get("fisse"))
            ws.append(riga)
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        provvisorio = Path(tmp) / dst.name
        libro.salva(provvisorio)
        esito = controlla(provvisorio, dst)
        if not esito[0]:
            provvisorio.replace(dst)
    return esito


ASSOLUTI = re.compile(r"\b(sempre|mai|tutti|tutte|nessuno|nessuna|soltanto|esclusivamente|ovunque)\b", re.I)
NESSUNA = re.compile(r"\b(nessuna|nessuno|tutte|tutti)\b.*\bprecedent", re.I)


def controlla(path, origine=None):
    """Ritorna (errori, avvisi, riepilogo)."""
    try:
        fogli = quiz.leggi_domande(path)
    except SystemExit as e:  # leggi_domande segnala gli errori di formato con sys.exit
        return [str(e)], [], ""
    err, avv = [], []
    nomi = cartelle.nomi_file(origine or path)
    for f, qs in fogli.items():
        if len({len(q["errate"]) for q in qs}) > 1:
            avv.append(f"{f}: le versioni hanno un numero diverso di alternative")
        for q in qs:
            if q["fisse"] is None and q["corretta"] in q["ordine"]:
                avv.append(f"{f} riga {q['riga']}: la risposta corretta compare anche fra le alternative")
            if q["arg"] and q["arg"] not in nomi:
                err.append(f"{f} riga {q['riga']}: argomento {q['arg']!r} non è una sigla delle schede (references/schede)")
            dove, alt = f"{f} riga {q['riga']}", [q["corretta"], *q["errate"]]
            if not q["ind"]:
                err.append(f"{dove}: indicatore mancante (REGOLA-QUI-02): ANA, SVI, ARG o COM")
            if len(alt) not in range(2, 6):
                err.append(f"{dove}: {len(alt)} alternative: da 2 a 5 (REGOLA-QUI-03)")
            elif len(alt) != 4:
                avv.append(f"{dove}: {len(alt)} alternative: 4 di default, 3 per domande complesse, 5 per semplici, 2 per vero/falso; conferma col docente (REGOLA-QUI-03)")
            if len(alt) == 2 and {str(a).strip().lower() for a in alt} != {"vero", "falso"}:
                avv.append(f"{dove}: due alternative che non sono vero/falso (REGOLA-QUI-03)")
            if any(NESSUNA.search(str(a)) for a in alt) and q["fisse"] is None:
                avv.append(f"{dove}: «nessuna/tutte le precedenti» senza `Alternative fisse`: l'ordine mescolato la rende priva di senso (REGOLA-QUI-01)")
            if any(ASSOLUTI.search(str(a)) for a in q["errate"]):
                avv.append(f"{dove}: assoluto (sempre, mai, tutti, nessuno…) in un distrattore: lo rende riconoscibile (REGOLA-QUI-04)")
            lung = [len(str(a)) for a in alt]
            if len(alt) > 1 and max(lung) > 2 * min(lung) + 10:
                avv.append(f"{dove}: lunghezze molto diverse ({min(lung)}–{max(lung)} caratteri) (REGOLA-QUI-04)")
    n_v = sum(len(q) for q in fogli.values())
    ind = {}
    for q in (q for qs in fogli.values() for q in qs):
        ind[q["ind"] or "-"] = ind.get(q["ind"] or "-", 0) + 1
    return err, avv, f"{len(fogli)} domande, {n_v} versioni; indicatori: " + ", ".join(f"{k} {v}" for k, v in sorted(ind.items()))


def anteprima(path, dst):
    preambolo = quiz.TEMPLATE.read_text(encoding="utf-8").split(r"\begin{document}", 1)[0]
    preambolo = preambolo.replace("%%PUNTEGGI%%", "").replace("%%CODICE%%", "")
    righe = [preambolo, r"\firstpageheader{}{}{}", r"\runningheader{}{}{}", r"\begin{document}",
             r"\section*{Domande del quiz per l'approvazione}"]
    for foglio, domande in quiz.leggi_domande(path).items():
        righe.append(rf"\subsection*{{{tex(foglio)}}}")
        for n, domanda in enumerate(domande, 1):
            metadati = [x for x in (domanda["arg"], domanda["ind"]) if x]
            if any(p is not None for p in domanda["punti"]):
                punti = " / ".join("predefinito" if p is None else quiz.fmt(p) for p in domanda["punti"])
                metadati.append(f"Punti corretta / non data / errata ({punti})")
            righe += [rf"\paragraph{{Versione {n}}} {tex(' · '.join(metadati))}", r"\par", domanda["testo"]]
            corretta = domanda["corretta"]
            ordine = domanda["ordine"] if corretta in domanda["ordine"] else [corretta, *domanda["ordine"]]
            fisse = ordine[-domanda["fisse"]:] if domanda["fisse"] else ()
            voci = []
            for alternativa in ordine:
                etichette = []
                if alternativa == corretta:
                    etichette.append(r"\textbf{Corretta}")
                if alternativa in fisse:
                    etichette.append("posizione fissa")
                voci.append(alternativa + (f" ({', '.join(etichette)})" if etichette else ""))
            righe.append(elenco(voci, "enumerate"))
    sorgente = "\n".join([*righe, r"\end{document}", ""])
    with tempfile.TemporaryDirectory(dir=dst.parent) as tmp:
        for _ in range(2):
            pdf = pdflatex(sorgente, Path(tmp), dst.stem)
        pdf.replace(dst)


def conferma(c, mostra=False):
    xlsx = cartelle.leggibile(cartelle.percorso(c, "domande"))
    dst = cartelle.percorso(c, "controlli", crea=True) / "anteprima_domande.pdf"
    data = cartelle.progetto(c)
    impronta = progetto.digest(xlsx.read_bytes())
    errori, avvisi, riepilogo = controlla(xlsx)
    if errori:
        sys.exit("\n".join(errori))
    print(riepilogo, *avvisi, sep="\n")
    if mostra:
        anteprima(xlsx, dst)
        print(dst)
    if not dst.is_file() or impronta != progetto.digest(xlsx.read_bytes()):
        sys.exit("Serve una nuova anteprima")
    revisione = {"foglio": impronta, "pdf": progetto.digest(dst.read_bytes())}
    if not mostra:
        precedente = data.get("anteprima", {})
        if any(precedente.get(k) != v for k, v in revisione.items()):
            sys.exit("File cambiato: serve una nuova anteprima")
    data["anteprima"] = {**revisione, "approvata": not mostra}
    progetto.scrivi(Path(c) / "progetto.json", data)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("write", "check", "anteprima", "approva") or len(sys.argv) != 3 + (sys.argv[1] == "write"):
        sys.exit(__doc__)
    if sys.argv[1] in ("anteprima", "approva"):
        conferma(sys.argv[2], sys.argv[1] == "anteprima")
        sys.exit(0)
    xlsx = cartelle.percorso(sys.argv[2], "domande", crea=True)
    if sys.argv[1] == "write":
        e, a, riepilogo = scrivi(json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")), xlsx)
    else:
        e, a, riepilogo = controlla(xlsx)
    print("\n".join(["Errore: " + x for x in e] + ["Avviso: " + x for x in a] + ([riepilogo] if riepilogo else [])))
    sys.exit(1 if e else 0)
