"""Soluzione del correttore: alternative verificate, dipendenze, errori tipici. python scripts/test_correttore.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import correttore

righe = [{"ID evidenza": "E01", "Esercizio": 1, "Punto/gruppo": "a"}, {"ID evidenza": "E02", "Esercizio": 1, "Punto/gruppo": "b"}]


def sol(e1=None, e2=None):
    return {"esercizi": {"1": {"titolo": "T", "testo": "x", "punti": {"a": {"p1": "uno"}, "b": {"p2": "due"}}}},
            "evidenze": {"E01": {"passaggi": ["p1"], **(e1 or {})}, "E02": {"passaggi": ["p2"], **(e2 or {})}}}


def rifiuta(s, parte):
    try:
        correttore.struttura(s, righe)
    except ValueError as e:
        assert parte in str(e), e
        return
    raise AssertionError(parte)


correttore.struttura(sol(), righe)  # errori tipici e livelli osservabili facoltativi
correttore.struttura(sol(e2={"dipende_da": [{"evidenza": "E01", "regola": "Accetta se coerente col dato di E01."}], "errori_tipici": ["Segno errato."]}), righe)
rifiuta(sol(e1={"metodi": 2}), "alternative")
rifiuta(sol(e1={"metodi": 2, "alternative": ["Per sostituzione."]}), "verifica_alternative")
correttore.struttura(sol(e1={"metodi": 2, "alternative": ["Per sostituzione."], "verifica_alternative": "r1"}), righe)
rifiuta(sol(e1={"dipende_da": [{"evidenza": "E02", "regola": "x"}]}), "dipende_da")
rifiuta(sol(e2={"dipende_da": [{"evidenza": "E01", "regola": ""}]}), "dipende_da")
# laboratorio (REGOLA-LAB-01): il correttore ha cinque voci e la legenda dedicata
lab = [dict(r, Indicatore=i, **{"Sigla argomento": "lab1_pendolo_g", "Descrizione evidenza": "d", "Max": 500, "Note utente": ""})
       for r, i in zip(righe, ("DOC", "ANL"))]
passaggi, _ = correttore.struttura(sol(), lab)
corpo = "\n".join(correttore.corpo_docente(sol(), lab, passaggi, ["DOC", "ANL", "RAP", "ARG", "COM"], False))
assert r"\legendalab" in corpo and r"\begin{boxdoc}" in corpo and r"\begin{boxanl}" in corpo
# `titolo` della soluzione: matematica in tabella e riquadro, il registro resta invariato
corpo = "\n".join(correttore.corpo_docente(sol(e1={"titolo": r"Calcola $m_1$"}), lab, passaggi, ["DOC", "ANL"], False))
assert corpo.count(r"Calcola $m_1$") == 2 and r"\begin{boxanl}[{d}]" in corpo
print("ok")
