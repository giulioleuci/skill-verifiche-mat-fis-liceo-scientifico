"""Scaletta strutturata: tabella, livelli, sigle, dipendenze, tempi, argomenti del brief, scheletro. python scripts/test_scaletta.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import brief
import cartelle
import progetto
import scaletta

TESTA = "| " + " | ".join(scaletta.COLONNE) + " |\n|" + "---|" * len(scaletta.COLONNE) + "\n"
BUONA = [
    "| 1 | Date $A$ e $B$. | Situazione comune | retta_analitica | 2 | sì | — | — | — | — | — | — |",
    "| 1a | Scrivi la retta $AB$. | Equazione della retta | retta_analitica | 1 | sì | — | — | — | 2 | 6 | 1 |",
    "| 1b | Calcola la distanza di $C$ da $AB$. | Distanza | circonferenza_analitica | 2 | sì | 1a(dato) | — | formulario | 3 | 10 | — |",
    "| 2 | Spiega perché il fascio non contiene $r$. | Spiegazione | fasci_rette | 3 | no | 1b(dato) | schizzo | — | 4 | 8 | 2 |",
]
STIMA = "\nStima {} min. Disponibili {} min. Margine {} min.\n"


def prova(righe, stima=(36, 40, 4), brief_argomenti=None, durata=40):
    with tempfile.TemporaryDirectory() as t:
        c = cartelle.nuova(t, "prova", "prova")
        progetto.versione(c, "A", durata, "Palatino")
        cartelle.percorso(c, "scaletta", "A").write_text("# A\n\n" + TESTA + "\n".join(righe) + "\n" + STIMA.format(*stima), encoding="utf-8")
        if brief_argomenti:
            brief.nuova(c)
            brief.imposta(c, {"argomenti": brief_argomenti})
        return scaletta.analizza(c, "A")


r = prova(BUONA)
assert not r["errori"] and r["minuti"] == 36 and len(r["punti"]) == 3, r["errori"]
assert not any("dipende" in a for a in r["avvisi"]), "il dato fornito toglie l'avviso"
assert any("1b" in a for a in prova([*BUONA[:2], BUONA[2].replace("1a(dato)", "1a"), BUONA[3]])["avvisi"]), "dipendenza senza dato"

cattive = {
    "livello": [BUONA[0], BUONA[1].replace("| 1 | sì |", "| 4 | sì |"), *BUONA[2:]],
    "sigla": [*BUONA[:3], BUONA[3].replace("fasci_rette", "inventata")],
    "dipendenza": [BUONA[0], BUONA[1].replace("| — | — | — | 2 | 6 |", "| 2 | — | — | 2 | 6 |"), *BUONA[2:]],
    "tempo": [*BUONA[:1], BUONA[1].replace("| 2 | 6 |", "| 0 | 6 |"), *BUONA[2:]],
    "ID": [*BUONA[:3], BUONA[2]],
    "minimo": [BUONA[0].replace("| 2 | sì |", "| 2 | forse |"), *BUONA[1:]],
    "minimo senza voci minime": [BUONA[0].replace("retta_analitica | 2 | sì", "lab1_relazione | 2 | sì"), *BUONA[1:]],
}
for nome, righe in cattive.items():
    assert prova(righe)["errori"], nome
assert any("stima" in e for e in prova(BUONA, (30, 40, 10))["errori"]), "stima diversa dalla somma"
assert any("obiettivi minimi" in a for a in prova([r.replace("| sì |", "| no |") for r in BUONA])["avvisi"]), "pochi minuti su obiettivi minimi"
assert any("sforamento" in e for e in prova(BUONA, (36, 30, -6), durata=30)["errori"]), "sforamento"
assert any("argomento confermato fasci_circonferenze" in e for e in prova(BUONA, brief_argomenti="retta_analitica, fasci_circonferenze")["errori"])

# livelli invertiti: 1a è di livello 3 ma le sue evidenze sono di livello 1; 1b è di livello 1 con evidenze di livello 3
inv = [BUONA[0].replace("| 2 |", "| 2 |"), BUONA[1].replace("| 1 |", "| 3 |", 1), BUONA[2].replace("| 2 |", "| 1 |", 1), BUONA[3]]
with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "prova", "prova")
    progetto.versione(c, "A", 40, "Palatino")
    cartelle.percorso(c, "scaletta", "A").write_text("# A\n\n" + TESTA + "\n".join(inv) + "\n" + STIMA.format(36, 40, 4), encoding="utf-8")
    ev = lambda i, es, pt, liv, mx: {"ID evidenza": f"E{i:02d}", "Esercizio": es, "Punto/gruppo": pt, "Indicatore": "SVI", "Sigla argomento": "retta_analitica", "Max": mx,
                                     "Descrizione evidenza": "Calcola il valore", "Nome completo argomento": "Retta", "Livello": liv, "Note utente": ""}
    import registro_evidenze
    righe = [ev(1, 1, "a", "1A", 300), ev(2, 1, "b", "3A", 300), ev(3, 2, "intero", "2A", 400)]
    registro_evidenze._save(registro_evidenze.validate(righe, griglia=None), cartelle.percorso(c, "registro", "A", crea=True))
    assert any("REGOLA-LIV-04" in a for a in scaletta.analizza(c, "A")["avvisi"]), scaletta.analizza(c, "A")["avvisi"]
with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "prova", "prova")
    progetto.versione(c, "A", 40, "Palatino")
    cartelle.percorso(c, "scaletta", "A").write_text("# A\n\n" + TESTA + "\n".join(BUONA) + "\n" + STIMA.format(36, 40, 4), encoding="utf-8")
    sk = json.loads(scaletta.scheletro(c, "A").read_text(encoding="utf-8"))
    assert [(e["Esercizio"], e["Punto/gruppo"], e["Livello"]) for e in sk] == [(1, "a", "1"), (1, "b", "2"), (2, "intero", "3")]
    assert sk[2]["Indicatore"] == "ARG" and all(e["Max"] is None for e in sk)
print("ok")
