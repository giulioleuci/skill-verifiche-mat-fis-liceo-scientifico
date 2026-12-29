"""Compone il correttore e, su richiesta, lo svolgimento dagli stessi passaggi verificati."""
import argparse
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

import calc_risultati
import cartelle
import progetto
import prova_lint
import regole
from fascicolo import elenco, tex
from registro_evidenze import GLOBALE, _griglia, check

CAMPI = {"id", "tipo", "evidenza", "testo"}
TIPO_DA_INDICATORE = {"ANA": "strategia", "IND": "strategia", "SVI": "sviluppo", "COM": "schema", "ARG": "argomentazione", "DAT": "lettura"}

ASSET = Path(__file__).resolve().parents[1] / "assets"


def macro(nome, *argomenti):
    return "\\" + nome + "".join(f"{{{a}}}" for a in argomenti)


def testo_registro(valore):
    """Protegge il testo Excel e conserva le formule LaTeX delimitate da dollari."""
    parti = re.split(r"((?<!\\)\$(?:\\.|[^$\\])+\$)", str(valore))
    return "".join(p if i % 2 else tex(p.replace(r"\$", "$")) for i, p in enumerate(parti))


def documento(modello, soluzione, righe):
    preambolo = (ASSET / modello).read_text(encoding="utf-8").split(r"\begin{document}", 1)[0]
    if modello == "correttore_template.tex":  # niente materia, classe né livello
        stile, titolo, sotto = [], "Correttore", tex(soluzione.get("argomenti", ""))
    else:
        stile = [macro("renewcommand", r"\materia", tex(soluzione["materia"])),
                 macro("renewcommand", r"\classe", tex(soluzione["classe"]))]
        titolo, sotto = r"Svolgimento\ \materia", r"\classe"
    return "\n".join([preambolo, *stile, r"\begin{document}", r"\begin{center}",
                      rf"{{\LARGE\bfseries {titolo}}}\\[3pt]", sotto,
                      r"\end{center}", *righe, r"\end{document}", ""])


def tabella(colonne, righe):
    return "\n".join([r"\begin{tabular}{@{}l" + "r" * (len(colonne) - 1) + r"@{}}\toprule",
                      " & ".join(colonne) + r"\\\midrule",
                      *(" & ".join(map(str, riga)) + r"\\" for riga in righe[:-1]),
                      r"\midrule", " & ".join(map(str, righe[-1])) + r"\\\bottomrule", r"\end{tabular}"])


def titolo_evidenza(riga, evidenze):
    """`titolo` della soluzione (LaTeX, con matematica) se presente, altrimenti la descrizione del registro."""
    titolo = evidenze.get(riga["ID evidenza"], {}).get("titolo")
    return titolo or testo_registro(riga["Descrizione evidenza"])


def registro(righe, indicatori, evidenze):
    per_esercizio = defaultdict(Counter)
    per_argomento = Counter()
    totali = Counter()
    for riga in righe:
        esercizio = str(riga["Esercizio"])
        indicatore, argomento, massimo = (riga["Indicatore"], riga["Sigla argomento"], riga["Max"])
        per_esercizio[esercizio][indicatore] += massimo
        per_argomento[argomento] += massimo
        totali[indicatore] += massimo

    yield r"\sez{Registro delle evidenze}"
    for (esercizio, argomento), gruppo in groupby(righe, lambda r: (r["Esercizio"], r["Sigla argomento"])):
        tab = []
        for r in gruppo:
            celle = [r["ID evidenza"], titolo_evidenza(r, evidenze), tex(r["Punto/gruppo"]),
                     macro("sigla", r["Indicatore"]), str(r["Max"])]
            tab.append(" & ".join(celle) + r"\\")
        yield macro("registrogruppo", tex(esercizio), tex(argomento), "\n" + "\n".join(tab) + "\n")

    valori = []
    for esercizio, pesi in [*per_esercizio.items(), ("Totale", totali)]:
        nome = esercizio if esercizio in (GLOBALE, "Totale") else f"Esercizio {esercizio}"
        valori.append([tex(nome), *(pesi[i] for i in indicatori), sum(pesi.values())])
    yield macro("riepiloghi",
                tabella(["", *(rf"\h{i}" for i in indicatori), "Tot"], valori),
                tabella(["Argomento", "Max"], [(tex(s), m) for s, m in per_argomento.items()]
                        + [("Totale", sum(per_argomento.values()))]))


def passaggi_punto(numero, punto, lista, righe, per_id, visti):
    """Valida i passaggi `{id, tipo, evidenza, testo}` di un punto (REGOLA-COR-05); ritorna quelli ben formati."""
    dove = f"Esercizio {numero}, punto {punto}"
    if not isinstance(lista, list) or not lista:
        raise ValueError(f"{dove}: lista di passaggi {{id, tipo, evidenza, testo}} obbligatoria (REGOLA-COR-05).")
    tipi = regole.valori()["tipi_passaggio"]
    noti = {i for v in tipi.values() for i in v}
    for p in lista:
        if not isinstance(p, dict) or set(p) != CAMPI or any(not isinstance(p[k], str) or not p[k].strip() for k in CAMPI):
            raise ValueError(f"{dove}: ogni passaggio ha esattamente id, tipo, evidenza e testo non vuoti (REGOLA-COR-05).")
        if p["id"] in visti:
            raise ValueError(f"{dove}: ID passaggio duplicato {p['id']}.")
        visti.add(p["id"])
        if p["tipo"] not in tipi:
            raise ValueError(f"{p['id']}: tipo {p['tipo']!r} sconosciuto; ammessi: {', '.join(tipi)}.")
        r = per_id.get(p["evidenza"])
        if not r or str(r["Esercizio"]) != numero or punto not in [x.strip() for x in r["Punto/gruppo"].split(",")]:
            raise ValueError(f"{p['id']}: l'evidenza {p['evidenza']} non appartiene a esercizio {numero}, punto {punto} del registro.")
        indicatore = r.get("Indicatore")
        if indicatore in noti and indicatore not in tipi[p["tipo"]]:
            raise ValueError(f"{p['id']}: il tipo {p['tipo']} non è valutabile con l'indicatore {indicatore} di {p['evidenza']} (REGOLA-COR-05).")
    return lista


def struttura(soluzione, righe, anno=None):
    esercizi, evidenze = soluzione["esercizi"], soluzione["evidenze"]
    if not esercizi or GLOBALE in esercizi or set(evidenze) != {r["ID evidenza"] for r in righe}:
        raise ValueError("La soluzione deve identificare gli esercizi e tutte le evidenze del registro.")
    per_id = {r["ID evidenza"]: r for r in righe}
    passaggi, elenco, visti = {}, [], set()
    for numero, esercizio in esercizi.items():
        if not esercizio["testo"].strip() or not esercizio["punti"]:
            raise ValueError(f"Esercizio {numero}: testo e punti obbligatori.")
        if set(esercizio.get("risposte", {})) - set(esercizio["punti"]):
            raise ValueError(f"Esercizio {numero}: `risposte` ha punti assenti da `punti`.")
        propri = []
        for punto, lista in esercizio["punti"].items():
            propri += passaggi_punto(numero, punto, lista, righe, per_id, visti)
            passaggi.update({p["id"]: p for p in lista})
            elenco.append({"id": f"{numero}/{punto}", "esercizio": numero, "punto": punto,
                           "evidenze": [r["ID evidenza"] for r in righe if str(r["Esercizio"]) == numero
                                        and punto in [p.strip() for p in r["Punto/gruppo"].split(",")]]})
        if (anno in regole.valori()["anni_dati_incognite"] and esercizio.get("problema", True)
                and any(r.get("Indicatore") in ("ANA", "IND") for r in righe if str(r["Esercizio"]) == numero)
                and not any(p["tipo"] == "dati_incognite" for p in propri)):
            raise ValueError(f"Esercizio {numero}: in classe {anno}ª serve un passaggio `dati_incognite` con evidenza ANA; "
                             "se non è un problema dichiara `\"problema\": false` dopo aver chiesto al docente (REGOLA-COR-06).")
    for r in righe:
        numero = str(r["Esercizio"])
        if numero == GLOBALE:
            continue
        punti = {p.strip() for p in r["Punto/gruppo"].split(",")}
        if numero not in esercizi or punti - esercizi[numero]["punti"].keys():
            raise ValueError(f"{r['ID evidenza']}: esercizio o punto del registro assente dalla soluzione.")
    ordine = [r["ID evidenza"] for r in righe]
    copertura = {id_: [p["id"] for p in passaggi.values() if p["evidenza"] == id_] for id_ in evidenze}
    for id_, c in evidenze.items():
        if "passaggi" in c:
            raise ValueError(f"{id_}: `passaggi` non esiste più: l'evidenza sta in ogni passaggio del punto (REGOLA-COR-05).")
        if str(per_id[id_]["Esercizio"]) != GLOBALE and not copertura[id_]:
            raise ValueError(f"{id_}: nessun passaggio la valuta (REGOLA-COR-05).")
        if c.get("metodi", 1) > 1 and not c.get("alternative"):
            raise ValueError(f"{id_}: più metodi validi, `alternative` obbligatorie (REGOLA-COR-01).")
        if c.get("alternative") and not c.get("verifica_alternative"):
            raise ValueError(f"{id_}: `verifica_alternative` = chiave di risultati.json del controllo a due vie (REGOLA-COR-01).")
        for d in c.get("dipende_da", []):
            if d.get("evidenza") not in ordine[:ordine.index(id_)] or not str(d.get("regola", "")).strip():
                raise ValueError(f"{id_}: `dipende_da` = evidenza precedente + regola di errore trascinato (REGOLA-COR-02).")
    for riga in superfluo(soluzione, passaggi, righe):
        print("Avviso: " + riga, file=sys.stderr)
    return passaggi, {"punti": elenco, "passaggi": list(passaggi), "copertura_evidenze": copertura}


def norma(testo):
    return " ".join(str(testo).split())


def superfluo(soluzione, passaggi, righe):
    """Righe di avviso sul superfluo (REGOLA-COR-07): testi lunghi o identici, campi vuoti, criteri ripetuti o già nelle note."""
    massimo = regole.valori()["passaggio_max"]
    lunghi = [p["id"] for p in passaggi.values() if len(re.sub(r"\\ris\{[^}]*\}", "", p["testo"])) > massimo]
    identici = [k for k, n in Counter(norma(p["testo"]) for p in passaggi.values()).items() if n > 1]
    note = {r["ID evidenza"]: norma(r.get("Note utente") or "") for r in righe}
    vuoti, ripetuti, visti = [], [], set()
    for id_, c in soluzione["evidenze"].items():
        vuoti += [f"{id_}.{k}" for k in ("criteri", "passaggi_docente", "alternative", "errori_tipici", "dipende_da") if k in c and not c[k]]
        voci = [*c.get("criteri", []), *c.get("alternative", []), *c.get("errori_tipici", []),
                *(d.get("regola", "") for d in c.get("dipende_da", []))]
        for t in map(norma, voci):
            if t in visti or (note[id_] and note[id_] in t):
                ripetuti.append(f"{id_}: {t[:40]}…")
            visti.add(t)
    righe_avviso = []
    for n, cosa, esempi in ((len(lunghi), f"passaggi oltre {massimo} caratteri (spezza l'azione o togli la prosa)", lunghi),
                            (len(identici), "testi di passaggio identici (un'azione si descrive una volta)", [k[:40] + "…" for k in identici]),
                            (len(vuoti), "campi vuoti (omettili)", vuoti),
                            (len(ripetuti), "criteri ripetuti o già nelle note del docente (scrivili una volta)", ripetuti)):
        if n:
            righe_avviso.append(f"{n} {cosa}: {', '.join(map(str, esempi[:3]))}")
    return righe_avviso


def testi_ripetuti(soluzione, prova):
    """Numeri degli esercizi il cui `testo` esplicito ripete quello della prova (superfluo: lo script lo copia da sé)."""
    return [n for n, e in soluzione["esercizi"].items() if e.get("testo", "").strip() and norma(e["testo"]) == norma(prova.get(n, "\0"))]


def testi_prova(cartella, versione):
    """Testo di ogni esercizio dalla prova (`\\question` … `parts`), come frammento per il riquadro del correttore."""
    t = cartelle.percorso(cartella, "prova", versione).read_text(encoding="utf-8")
    m = re.search(r"\\begin\{questions\}(.*)\\end\{questions\}", t, re.S)
    blocchi = re.split(r"\\question(?![a-zA-Z])(?:\[[^\]]*\])?", m[1])[1:] if m else []
    out = {}
    for n, b in enumerate(blocchi, 1):
        b = re.sub(r"\\begin\{parts\}", r"\\begin{enumerate}[label=\\alph*),leftmargin=*,nosep]", b)
        b = re.sub(r"\\end\{parts\}", r"\\end{enumerate}", b)
        out[str(n)] = re.sub(r"\\part(?![a-zA-Z])(?:\[[^\]]*\])?", r"\\item", b).strip()
    return out


def completa_testi(soluzione, cartella, versione):
    """Dove `testo` manca lo copia dalla prova (stesso ordine degli esercizi)."""
    mancanti = [n for n, e in soluzione["esercizi"].items() if not e.get("testo", "").strip()]
    try:
        testi = testi_prova(cartella, versione)
    except OSError:
        if mancanti:
            raise
        return
    uguali = testi_ripetuti(soluzione, testi)
    if uguali:
        print(f"Avviso: `testo` ripetuto dalla prova negli esercizi {', '.join(uguali)}: omettilo, lo copia lo script (REGOLA-COR-07).", file=sys.stderr)
    if not mancanti:
        return
    if len(testi) != len(soluzione["esercizi"]):
        raise ValueError("Testi non ricavabili dalla prova: indica `testo` in ogni esercizio della soluzione.")
    for n in mancanti:
        soluzione["esercizi"][n]["testo"] = testi[n] if n in testi else ""


def attesi(lista):
    """Formule finali di un punto, ricavate dai passaggi: quelle con `\\ris`, più la forma letterale che precede una sostituzione."""
    out, riserva = [], []
    for p, dopo in zip(lista, [*lista[1:], {}]):
        if p["tipo"] in ("argomentazione", "controllo"):
            continue
        formule = calc_risultati.FORMULA.findall(p["testo"])
        letterale = formule[-1:] if dopo.get("tipo") == "sostituzione" else []
        out += [f for f in formule if "\\ris{" in f or f in letterale]
        if p["tipo"] in ("sviluppo", "calcolo_numerico", "lettura"):
            riserva = formule[-1:] or riserva
    return list(dict.fromkeys(out)) or riserva


def pagina_risultati(esercizi):
    """Ultima pagina del correttore: per ogni punto i risultati attesi e la risposta (REGOLA-COR-08)."""
    yield "\\clearpage\n\\sez{Risultati attesi}\\small"
    for numero, esercizio in esercizi.items():
        voci = []
        for punto, lista in esercizio["punti"].items():
            risposta = esercizio.get("risposte", {}).get(punto)
            parti = [";\\quad ".join(attesi(lista)),
                     *([risposta] if risposta else [p["testo"] for p in lista if p["tipo"] == "argomentazione"])]
            testo = " \\par ".join(x for x in parti if x)
            if testo:
                voci.append(testo if punto == "intero" else f"\\textbf{{{tex(punto)})}} {testo}")
        if voci:
            yield macro("punto", f"Esercizio {tex(numero)} — {esercizio['titolo']}")
            yield elenco(voci, "itemize")


def corpo_docente(soluzione, righe, passaggi, indicatori, livelli):
    griglia = soluzione.get("griglia")
    if set(indicatori) & {"DOC", "ANL", "RAP"}:  # laboratorio (REGOLA-LAB-01): cinque voci, legenda dedicata
        yield r"\legendalab"
    elif "COM" in indicatori:
        yield r"\legenda"
    else:
        if "IND" in indicatori:
            yield r"\renewcommand{\nomeANA}{Comprendere}"
        if "DAT" in indicatori:
            nome_dat = ("Interpretare, rappresentare, elaborare i dati" if griglia == "mista"
                        else "Interpretare criticamente i dati")
            yield macro("renewcommand", r"\nomeDAT", nome_dat)
        yield r"\renewcommand{\nomeSVI}{Sviluppare il processo risolutivo}"
        yield macro("legendaesame", *indicatori)
    yield from registro(righe, indicatori, soluzione["evidenze"])

    esercizi = dict(soluzione["esercizi"])
    if any(str(r["Esercizio"]) == GLOBALE for r in righe):
        esercizi[GLOBALE] = {}
    for numero, esercizio in esercizi.items():
        yield r"\inizioesercizi"
        titolo = rf"Esercizio {tex(numero)} — {esercizio['titolo']}" if esercizio else GLOBALE
        yield macro("esercizio", titolo, "", "", "", "", "")
        if esercizio:
            yield "\n".join([r"\begin{enun}", esercizio["testo"], r"\end{enun}"])
        punto_precedente = None
        for r in righe:
            if str(r["Esercizio"]) != numero:
                continue
            id_, indicatore, punto = (r["ID evidenza"], r["Indicatore"], r["Punto/gruppo"])
            if punto != punto_precedente and punto not in ("intero", GLOBALE):
                yield macro("punto", f"Punto {tex(punto)}")
            punto_precedente = punto
            contenuto = soluzione["evidenze"][id_]
            yield macro("evidenza", id_, tex(f"{numero}/{punto}" if esercizio else GLOBALE),
                        indicatore, tex(r["Sigla argomento"]), r["Max"])
            box = f"box{indicatore.lower()}"
            yield rf"\begin{{{box}}}[{{{titolo_evidenza(r, soluzione['evidenze'])}}}]"
            sviluppo = [p["testo"] for p in passaggi.values() if p["evidenza"] == id_]
            sviluppo += contenuto.get("passaggi_docente", [])
            if not sviluppo:
                raise ValueError(f"{id_}: servono passaggi risolutivi o azioni osservabili.")
            yield elenco(sviluppo, "enumerate")
            if livelli:
                descrittori = contenuto.get("livelli", [])
                if (not isinstance(descrittori, list) or len(descrittori) != 5
                        or not all(isinstance(d, str) for d in descrittori)
                        or not all(descrittori[i].strip() for i in (0, 2, 4))):
                    raise ValueError(f"{id_}: descrittori obbligatori per non raggiunto, base e avanzato.")
                yield macro("livelli", *descrittori)
            criteri = list(contenuto.get("criteri", []))
            criteri += ["Metodo alternativo valido. " + a for a in contenuto.get("alternative", [])]
            criteri += [f"Errore trascinato da {d['evidenza']}. {d['regola']}" for d in contenuto.get("dipende_da", [])]
            criteri += ["Errore tipico. " + e for e in contenuto.get("errori_tipici", [])]
            if r["Note utente"]:
                criteri.append("Nota del docente. " + testo_registro(r["Note utente"]))
            if criteri:
                yield macro("criteri", "\n".join(macro("item", c) for c in criteri))
            yield rf"\end{{{box}}}"
    yield from pagina_risultati(soluzione["esercizi"])


def corpo_studenti(esercizi):
    for numero, esercizio in esercizi.items():
        yield macro("esercizio", f"{tex(numero)} — {esercizio['titolo']}")
        for punto, lista in esercizio["punti"].items():
            if punto != "intero":
                yield macro("punto", f"{tex(punto)})")
            yield elenco([p["testo"] for p in lista], "enumerate")


def approvato(cartella, versione):
    """(dati, voce) della versione con registro approvato e allineato."""
    dati = progetto.carica(cartella)
    progetto.controlla_traccia(cartella, dati, versione)
    if versione not in dati["versioni"] or progetto.stato_versione(cartella, dati, versione, "registro") != "approvato":
        raise ValueError(f"{versione}: serve un registro approvato e allineato alla versione corrente.")
    return dati, progetto.approvazione(cartella, versione, "registro")


def scheletro(cartella, versione, griglia=None):
    """Scrive controlli/scheletro_soluzione_<V>.json: un passaggio vuoto per evidenza (tipo dall'indicatore); il modello riempie i testi."""
    _, voce = approvato(cartella, versione)
    righe = check(cartelle.percorso(cartella, "registro", versione), voce.get("classe"), griglia)
    anno = prova_lint.anno_classe(cartella)
    esercizi, evidenze = {}, {}
    for r in righe:
        n, id_ = str(r["Esercizio"]), r["ID evidenza"]
        if n == GLOBALE:
            evidenze[id_] = {"passaggi_docente": []}
            continue
        evidenze[id_] = {}
        punto = r["Punto/gruppo"].split(",")[0].strip()
        lista = esercizi.setdefault(n, {"titolo": "", "punti": {}})["punti"].setdefault(punto, [])
        dati = re.search(r"\bdati\b|incognit", r["Descrizione evidenza"], re.I)
        lista.append(("dati_incognite" if dati and r["Indicatore"] in ("ANA", "IND") else TIPO_DA_INDICATORE.get(r["Indicatore"], "sviluppo"), id_))
    for n, e in esercizi.items():
        anas = [r for r in righe if str(r["Esercizio"]) == n and r["Indicatore"] in ("ANA", "IND")]
        tutti = [t for lista in e["punti"].values() for t, _ in lista]
        if anno in regole.valori()["anni_dati_incognite"] and anas and "dati_incognite" not in tutti:
            punto = anas[0]["Punto/gruppo"].split(",")[0].strip()
            e["punti"][punto].insert(0, ("dati_incognite", anas[0]["ID evidenza"]))
        for punto, lista in e["punti"].items():
            e["punti"][punto] = [{"id": f"{n}{punto}.{k}", "tipo": t, "evidenza": i, "testo": ""} for k, (t, i) in enumerate(lista, 1)]
    out = {"revisione_registro": voce["revisione"], "argomenti": "", "esercizi": esercizi, "evidenze": evidenze}
    dst = cartelle.percorso(cartella, "controlli", crea=True) / f"scheletro_soluzione_{versione}.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return dst


def genera(cartella, versione, svolgimento, livelli, classe=None):
    dati, voce = approvato(cartella, versione)
    approvazione = voce["revisione"]
    soluzione = progetto.leggi_json(cartelle.percorso(cartella, "soluzione", versione))
    if soluzione["revisione_registro"] != approvazione:
        raise ValueError("La soluzione fa riferimento a un'altra revisione. Aggiorna i collegamenti alle evidenze.")
    completa_testi(soluzione, cartella, versione)
    griglia = soluzione.get("griglia")
    livello = voce.get("classe")
    if classe and classe != livello:
        raise ValueError("Livello classe diverso da quello approvato")
    righe = check(cartelle.percorso(cartella, "registro", versione), livello, griglia)
    passaggi, matrice = struttura(soluzione, righe, prova_lint.anno_classe(cartella))
    problemi = progetto.copertura(cartella, versione, matrice, righe)
    if problemi:
        raise ValueError("\n".join(problemi))
    sorgenti = {"correttore": documento("correttore_template.tex", soluzione,
                                       corpo_docente(soluzione, righe, passaggi, _griglia(righe, griglia), livelli))}
    if svolgimento:
        sorgenti["svolgimento"] = documento("svolgimento_studenti_template.tex", soluzione,
                                            corpo_studenti(soluzione["esercizi"]))
    risultati = calc_risultati.Risultati.leggi_versione(cartella, versione)
    for id_, c in soluzione["evidenze"].items():
        if c.get("verifica_alternative") and c["verifica_alternative"] not in risultati.d:
            raise ValueError(f"{id_}: la chiave {c['verifica_alternative']!r} di `verifica_alternative` manca in risultati.json: esegui il controllo a due vie.")
    destinazioni = {}
    for ruolo, sorgente in sorgenti.items():
        testo, mancanti, _ = calc_risultati.applica(sorgente, risultati)
        if mancanti:
            raise ValueError(f"{ruolo}: chiavi assenti da risultati.json: {', '.join(mancanti)}")
        destinazioni[cartelle.percorso(cartella, ruolo, versione)] = testo
    corrente = progetto.carica(cartella)
    if (progetto.revisione(cartella, corrente, versione, "registro") != approvazione
            or progetto.stato_versione(cartella, corrente, versione, "registro") != "approvato"):
        raise ValueError("Il registro o il contesto è cambiato durante la generazione.")
    with tempfile.TemporaryDirectory(dir=next(iter(destinazioni)).parent) as tmp:
        for path, testo in destinazioni.items():
            (Path(tmp) / path.name).write_text(testo, encoding="utf-8")
        for path in destinazioni:
            (Path(tmp) / path.name).replace(path)
            print(path)
    if svolgimento:
        progetto.scrivi(cartelle.percorso(cartella, "copertura", versione), matrice)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cartella", type=Path)
    parser.add_argument("versione")
    parser.add_argument("--svolgimento", action="store_true", help="compone anche lo svolgimento studenti")
    parser.add_argument("--scheletro", action="store_true", help="scrive lo scheletro della soluzione (passaggi vuoti per evidenza) e termina")
    parser.add_argument("--griglia", help="griglia concordata (con --scheletro)")
    parser.add_argument("--livelli", action="store_true", help="include i descrittori dei livelli nel correttore")
    args = parser.parse_args()
    try:
        if args.scheletro:
            print(scheletro(args.cartella, args.versione, args.griglia))
        else:
            genera(args.cartella, args.versione, args.svolgimento, args.livelli)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as errore:
        sys.exit(str(errore))
