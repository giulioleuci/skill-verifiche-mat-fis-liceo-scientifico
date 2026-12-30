#!/usr/bin/env python3
"""Genera localmente una verifica breve sulle rette per la terza e le sue varianti."""
import argparse
import os
from pathlib import Path
import re
import tempfile

import sympy as sp

import calc_mat
from calc_risultati import Risultati
from calc_varianti import cerca_dati, confronta_onere, onere
import cartelle
import compila
import progetto
import registro_evidenze
import scaletta as scaletta_mod


MODELLO = Path(__file__).resolve().parents[1] / "assets" / "modello_verifica.tex"
SIGLA = "retta_analitica"
UNITA = 80  # totale 400 in passi da 5: le quote di livello cadono su interi per ogni classe
x, y = sp.symbols("x y")


def esercizio(dati, contesto, ridotta):
    h, q, d = dati
    r, s = 2 * x + q, 3 * x + q - h
    i = sp.Tuple(h, r.subs(x, h))
    p = sp.Tuple(1, 2 + q)
    u = sp.Tuple(1, 3 + q - h)
    k = sp.Tuple(2 * h, i[1] + d)
    n = sp.Tuple(*(2 * a - b for a, b in zip(i, k)))
    t = n[1] + sp.Rational(k[1] - n[1], k[0]) * x
    a, b, c = calc_mat.retta_per_punti(n, k)
    if (calc_mat.intersezioni(y - r, y - s, (x, y)) != [tuple(i)]
            or n[0] != 0 or sp.expand(a * x + b * t + c) != 0
            or tuple((a + b) / 2 for a, b in zip(n, k)) != tuple(i)
            or any(f.subs(x, a) != b for f, (a, b) in ((r, p), (s, u), (t, n), (t, k)))):
        raise ValueError("I calcoli dell'esercizio sulle rette non concordano.")

    def eq(rhs):
        return sp.Eq(y, rhs)

    def tex(valore):
        return "$" + sp.latex(valore) + "$"

    def sostituzione(nome, retta, punto):
        coefficiente, intercetta = retta.coeff(x), retta.subs(x, 0)
        return rf"\ensuremath{{y_{nome}={coefficiente}\cdot {punto[0]}+{intercetta}={punto[1]}}}"

    introduzione = ("Su una carta, due percorsi rettilinei sono rappresentati dalle rette "
                    if contesto else "Nel piano cartesiano considera le rette ")
    introduzione += f"$r$ di equazione {tex(eq(r))} e $s$ di equazione {tex(eq(s))}."
    punti = [
        ((1, 1, 1, 0, 1, 1), "1", f"Verifica se il punto $P$ di coordinate {tex(p)} appartiene a $r$.",
         [("SVI", 1, "Verifica per sostituzione l’appartenenza di P a r.", r"Con l’ascissa di $P$ si ottiene \ris{a.verifica}; è la sua ordinata, quindi $P$ appartiene a $r$.", "1A")]),
        ((1, 2, 0, 0, 3, 1), "2", "Spiega perché un sistema permette di trovare l’intersezione. Scrivilo.",
         [("ARG", 2, "Spiega che il punto comune soddisfa entrambe le equazioni e associa ciascuna alla propria retta.",
           "Un punto comune appartiene sia a $r$ sia a $s$: le sue coordinate soddisfano insieme l’equazione di $r$ e quella di $s$.", "2A"),
          ("ANA", 3, "Imposta il sistema con le equazioni di r e s.", r"Imposta il sistema: \ris{b.sistema}.", "2A")]),
        ((1, 1, 3, 0, 1, 1), "2", "Risolvi il sistema e determina il punto di intersezione $I$.",
         [("SVI", 1, "Risolve il sistema e determina entrambe le coordinate di I.",
           r"Uguaglia le ordinate: \ris{c.uguaglianza}. Si ottiene \ris{c.ascissa}. Sostituendo nell’equazione di $r$ si ha \ris{c.ordinata}, quindi $I$ ha coordinate \ris{c.punto}.", "2")]),
        ((2, 3, 4, 1, 3, 1), "3", f"Trova l’equazione della retta $t$ che passa per $K$ di coordinate {tex(k)} e intercetta "
         "l’asse delle ordinate in un punto $N$ tale che $I$ sia il punto medio di $KN$. Giustifica l’unicità di $t$.",
         [("ANA", 1, "Traduce la condizione di punto medio in una relazione fra I, K e N.",
           r"Poiché $I$ è il punto medio di $KN$, vale \ris{d.riflessione}.", "3A"),
          ("SVI", 2, "Ricava N dalla relazione di punto medio e determina l’equazione di t.",
           r"Ricava $N$, ottenendo \ris{d.punto}. Calcola la pendenza da $N$ a $K$: \ris{d.pendenza}. L’ordinata di $N$ è l’intercetta, quindi \ris{d.retta}.", "3"),
          ("ARG", 1, "Giustifica l’unicità di t usando la relazione di punto medio e i due punti distinti.",
           "La relazione di punto medio determina un solo $N$. I punti $K$ e $N$ hanno ascisse diverse e determinano una sola retta.", "3")]),
    ]
    if not ridotta:
        punti.append(((1, 1, 1, 0, 1, 1), "1", f"Verifica se il punto $U$ di coordinate {tex(u)} appartiene a $s$.",
                      [("SVI", 1, "Sostituisce l’ascissa di U in s e confronta il risultato con l’ordinata.", r"Con l’ascissa di $U$ si ottiene \ris{e.verifica}; è la sua ordinata, quindi $U$ appartiene a $s$.", "1A")]))
    risultati = {
        "a.verifica": sostituzione("P", r, p),
        "b.sistema": r"\ensuremath{\begin{cases}" + sp.latex(eq(r)) + r"\\" + sp.latex(eq(s)) + r"\end{cases}}",
        "c.uguaglianza": sp.Eq(r, s), "c.ascissa": sp.Eq(x, i[0]), "c.ordinata": eq(i[1]), "c.punto": i,
        "d.riflessione": r"\ensuremath{N=2I-K}", "d.punto": n,
        "d.pendenza": (rf"\ensuremath{{m_t=\frac{{{k[1]}-{n[1]}}}{{{k[0]}-{n[0]}}}"
                       + f"={sp.latex(sp.diff(t, x))}" + "}"),
        "d.retta": eq(t),
    }
    if not ridotta:
        risultati["e.verifica"] = sostituzione("U", s, u)
    carico = onere([r, s, *p, *i, *k, *n, t, *u])
    return introduzione, punti, risultati, carico


def traccia(testo, punti, prova=True):
    if prova:
        return "\n".join([testo, r"\begin{parts}", *(r"\part " + p[2] for p in punti), r"\end{parts}"])
    voci = [rf"\item[({punto})] {p[2]}" for punto, p in zip("abcde", punti)]
    return "\n".join([testo, r"\begin{enumerate}", *voci, r"\end{enumerate}"])


def scaletta(config):
    testo, punti, _, _ = esercizio(config["dati"], config["contesto"], config["ridotta"])
    durata = 35 if config["ridotta"] else 45
    righe = ["# Retta · terza · " + config["classe"],
             "Calcolatrice scientifica. Nessun supporto o risultato intermedio. Griglia " + config["griglia"] + ".",
             "Versione parallela, inadatta agli assenti." if config["contesto"] else "",
             "", testo, "", "Minuti per comprensione della consegna, svolgimento fino alla soluzione e controllo del risultato.",
             "Un solo schizzo al punto d. La lettura comune è inclusa in a.",
             "", "| " + " | ".join(scaletta_mod.COLONNE) + " |", "|" + "---|" * len(scaletta_mod.COLONNE),
             "| 1 | Rette e punto medio | Situazione comune ai punti | retta_analitica | 3 | sì | — | — | — | — | — | — |"]
    stima = 0
    dipende = {"c": "1b", "d": "1c"}  # c usa il sistema di b, d usa I di c
    for punto, (tempi, livello, consegna, azioni) in zip("abcde", punti):
        minuti = list(tempi)
        if punto == "a" and config["contesto"]:
            minuti[0] += 1
        if punto in "bcd" and config["classe"] != "medio":
            minuti[1] += 1 if config["classe"] == "basso" else -1
        stima += sum(minuti)
        figura = "schizzo" if punto == "d" else "—"
        righe.append(f"| 1{punto} | {consegna} | {consegna.split('.')[0][:110]} | retta_analitica | {livello} | sì | {dipende.get(punto, '—')} | {figura} | — | "
                     f"{minuti[0] + minuti[1]} | {minuti[2] + minuti[3] + minuti[4]} | {minuti[5] or '—'} |")
    righe.extend(["", "La ridotta omette la seconda sostituzione.",
                  f"Stima {stima} min. Disponibili {durata} min. Margine {durata - stima} min.", ""])
    if stima > durata:
        raise ValueError(f"Stima {stima} min su {durata}: concorda una revisione nel flusso generale")
    return "\n".join(righe), durata


TIPO = {"ANA": "strategia", "SVI": "sviluppo", "ARG": "argomentazione", "COM": "schema"}


def contenuti(config):
    testo, punti, risultati, _ = esercizio(config["dati"], config["contesto"], config["ridotta"])
    base, intermedio, avanzato = registro_evidenze.BERSAGLIO[config["classe"]]
    livelli = {"1": base * UNITA // 100, "2": intermedio * UNITA // 100, "3": avanzato * UNITA // 100}  # in passi da 5
    presenti = {liv for _, _, _, azioni in punti for *_, liv in azioni}
    quote = {}  # le evidenze di accesso valgono il 40% del livello, se il livello ha anche evidenze non di accesso
    for n, totale in livelli.items():
        if {n, n + "A"} <= presenti:
            quote[n + "A"], quote[n] = totale * 2 // 5, totale - totale * 2 // 5
        else:
            quote[n + "A" if n + "A" in presenti else n] = totale
    totali = {liv: sum(peso for _, _, _, azioni in punti for _, peso, _, _, l in azioni if l == liv) for liv in quote}
    registro, svolgimenti, evidenze = [], {}, {}
    progressivi = dict.fromkeys(quote, 0)
    for punto, (_, _, _, azioni) in zip("abcde", punti):
        svolgimenti[punto] = []
        for indicatore, peso, descrizione, svolgimento, livello in azioni:
            eid = f"E{len(registro) + 1:02d}"
            prima = quote[livello] * progressivi[livello] // totali[livello]
            progressivi[livello] += peso
            massimo = 5 * (quote[livello] * progressivi[livello] // totali[livello] - prima)
            valori = (eid, 1, punto, indicatore, SIGLA, massimo, descrizione, "Retta", livello, "", "sì", "")  # la verifica sulle rette è tutta su voci minime della 3ª
            registro.append(dict(zip(registro_evidenze.COLS, valori)))
            svolgimenti[punto].append({"id": f"{punto}.{len(svolgimenti[punto]) + 1}", "tipo": TIPO[indicatore], "evidenza": eid, "testo": svolgimento})
            evidenze[eid] = {}
    soluzione = {"materia": "Matematica", "classe": "Classe terza", "argomenti": "Retta nel piano cartesiano",
                 "esercizi": {"1": {"titolo": "Rette nel piano cartesiano",
                                    "testo": traccia(testo, punti, prova=False), "punti": svolgimenti}},
                 "evidenze": evidenze}
    return registro, soluzione, risultati


def salva_testo(path, testo):
    if not path.exists():
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent) as file:
            file.write(testo)
            file.flush()
            try:
                os.link(file.name, path)
                return
            except FileExistsError:
                pass
    if path.read_text(encoding="utf-8") != testo:
        raise ValueError(f"{path}: il file esistente contiene modifiche.")


def proponi(a):
    dati_progetto = cartelle.progetto(a.cartella)
    if dati_progetto["tipo"] != "prova" or dati_progetto.get("origine") == "importata":
        raise ValueError("Serve una cartella per una prova generata.")
    if a.ridotta and not a.base:
        raise ValueError("Per una versione ridotta indica la versione di base.")
    if a.base == a.versione:
        raise ValueError("Gli ID della versione di base e di quella nuova devono essere distinti.")
    config = {"classe": a.classe, "griglia": a.griglia, "contesto": bool(a.base) and not a.ridotta,
              "ridotta": a.ridotta}

    def genera(rng):
        h = rng.randint(2, 6)
        return h, rng.randint(9, 14), h + rng.choice((-1, 1))

    if a.base:
        riferimento = dati_progetto["versioni"][a.base]
        originale = riferimento.get("rette")
        if not originale or riferimento.get("base"):
            raise ValueError("Indica una versione di base generata da rette.py.")
        if progetto.stato_versione(a.cartella, dati_progetto, a.base, "scaletta") != "approvato":
            raise ValueError("Serve prima l’approvazione della scaletta della versione di base.")
        if (a.classe, a.griglia) != (originale["classe"], originale["griglia"]):
            raise ValueError("Usa il livello classe e la griglia scelti per la versione di base.")
        dati = tuple(originale["dati"])
        if not a.ridotta:
            carico = esercizio(dati, False, False)[-1]
            dati = cerca_dati(genera, lambda nuovi: confronta_onere(
                carico, esercizio(nuovi, True, False)[-1])[0], seed=a.seme, esclusi=(dati,))[0]
    else:
        dati = cerca_dati(genera, lambda _: True, seed=a.seme)[0]
    config["dati"] = list(dati)
    testo, durata = scaletta(config)
    corrente = dati_progetto["versioni"].get(a.versione)
    if corrente is not None and (corrente.get("rette"), corrente.get("base")) != (config, a.base):
        raise ValueError(f"La versione {a.versione} esiste già con altre impostazioni.")
    path = cartelle.percorso(a.cartella, "scaletta", a.versione)
    salva_testo(path, testo)
    if corrente is None:
        progetto.versione(a.cartella, a.versione, durata, "Palatino", a.base, metadati={"rette": config, **({"tipo": "ridotta"} if a.ridotta else {})})
    print(path)


def versione_approvata(cartella, versione, artefatto):
    progetto_corrente = progetto.carica(cartella)
    corrente = progetto_corrente["versioni"][versione]
    if progetto.stato_versione(cartella, progetto_corrente, versione, artefatto) != "approvato":
        raise ValueError(f"Serve l’approvazione della revisione corrente di {artefatto}_{versione}.")
    config = corrente.get("rette")
    if not config:
        raise ValueError("Versione priva della configurazione di rette.py.")
    testo, _ = scaletta(config)
    if cartelle.percorso(cartella, "scaletta", versione).read_text(encoding="utf-8") != testo:
        raise ValueError("La scaletta è diversa dalle consegne del generatore parametrico.")
    return corrente, config


def blocco_prova(config):
    testo, punti, _, _ = esercizio(config["dati"], config["contesto"], config["ridotta"])
    return "\n".join([r"\begin{questions}", r"\question " + traccia(testo, punti), r"\end{questions}"])


def genera(cartella, versione):
    _, config = versione_approvata(cartella, versione, "scaletta")
    righe, _, _ = contenuti(config)
    template = MODELLO.read_text(encoding="utf-8")
    blocco = blocco_prova(config)
    latex, sostituzioni = re.subn(r"^% Inserire qui le consegne concordate[^\n]*", lambda _: blocco,
                                  template, flags=re.MULTILINE)
    if sostituzioni != 1:
        raise ValueError("Il modello deve contenere un solo punto d’inserimento delle consegne.")
    if config["griglia"] == "nessuna":
        latex = latex.replace("\n\\grigliacompetenze\n", "\n")
    prova = cartelle.percorso(cartella, "prova", versione)
    evidenze = cartelle.percorso(cartella, "evidenze", versione)
    registro = cartelle.percorso(cartella, "registro", versione)
    salva_testo(prova, latex)
    progetto.traccia(cartella, versione)
    if not evidenze.exists():
        progetto.scrivi(evidenze, righe)
    if not registro.exists():
        registro_evidenze.write(evidenze, registro, config["classe"])
    print(registro)
    compila.compila(cartella, versione, ("prova",))


def correttore(cartella, versione, svolgimento):
    _, config = versione_approvata(cartella, versione, "scaletta")
    versione_approvata(cartella, versione, "registro")
    prova = cartelle.percorso(cartella, "prova", versione)
    if blocco_prova(config) not in prova.read_text(encoding="utf-8"):
        raise ValueError("Le consegne sono cambiate: aggiorna la soluzione prima di generare il correttore.")
    righe, soluzione, valori = contenuti(config)
    lette = registro_evidenze.read(cartelle.percorso(cartella, "registro", versione))
    campi = set(registro_evidenze.COLS) - {"Max", "Note utente", registro_evidenze.PREREQUISITO}
    if [{k: r[k] for k in campi} for r in lette] != [{k: r[k] for k in campi} for r in righe]:
        raise ValueError("Sono cambiate le azioni del registro: aggiorna la soluzione prima di generare il correttore.")
    soluzione["revisione_registro"] = progetto.approvazione(cartella, versione, "registro")["revisione"]
    path = cartelle.percorso(cartella, "soluzione", versione)
    if path.exists():
        precedente = progetto.leggi_json(path)
        precedente["revisione_registro"] = soluzione["revisione_registro"]
        if precedente != soluzione:
            raise ValueError(f"{path}: la soluzione contiene modifiche del docente.")
    risultati = Risultati(cartella, versione)
    risultati.d.clear()
    for chiave, valore in valori.items():
        if isinstance(valore, str):
            risultati.tex(chiave, valore)
        else:
            risultati.expr(chiave, valore)
    progetto.scrivi(path, soluzione)
    compila.genera_correttore(cartella, versione, config["classe"], svolgimento)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandi = parser.add_subparsers(dest="comando", required=True)
    for nome in ("proponi", "genera", "correttore"):
        comando = comandi.add_parser(nome)
        comando.add_argument("cartella", type=Path)
        comando.add_argument("versione", type=cartelle.valida_versione)
    proposta = comandi.choices["proponi"]
    proposta.add_argument("--classe", choices=registro_evidenze.BERSAGLIO, required=True)
    proposta.add_argument("--griglia", choices=("competenze", "nessuna"), required=True)
    proposta.add_argument("--senza-supporti", action="store_true", required=True,
                          help="Conferma la scelta di omettere supporti e risultati intermedi")
    proposta.add_argument("--seme", type=int, default=0)
    proposta.add_argument("--base", type=cartelle.valida_versione)
    proposta.add_argument("--ridotta", action="store_true")
    comandi.choices["correttore"].add_argument("--svolgimento", action="store_true")
    a = parser.parse_args()
    try:
        if a.comando == "proponi":
            proponi(a)
        elif a.comando == "genera":
            genera(a.cartella, a.versione)
        else:
            correttore(a.cartella, a.versione, a.svolgimento)
    except (ValueError, KeyError, OSError, calc_mat.ErroreCalcolo) as errore:
        parser.exit(1, f"Errore: {errore}\n")


if __name__ == "__main__":
    main()
