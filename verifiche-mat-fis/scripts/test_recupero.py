"""Recupero per gruppi: foglio ODS, gruppi REC<n>, durata, esercizi comuni, nessun registro, esiti. python scripts/test_recupero.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import brief
import cartelle
import progetto
import recupero
import tabelle

assert [recupero.proposta(n, 15) for n in (1, 2, 3, 5, 8)] == [(60, 2), (90, 2), (120, 2), (90, 1), (120, 1)]

TESTA = "| " + " | ".join(["ID", "Consegna", "Obiettivo", "Sigla", "Livello", "Minimo", "Dipendenze", "Figura", "Supporti", "Comprensione", "Svolgimento", "Controllo"]) + " |\n|" + "---|" * 12 + "\n"
riga = lambda i, testo, sigla: f"| {i} | {testo} | Obiettivo | {sigla} | 1 | no | — | — | — | 1 | 5 | — |"


def scaletta_rec(c, v, durata, righe):
    tot = 6 * len(righe)
    cartelle.percorso(c, "scaletta", v).write_text(f"# {v}\n\n" + TESTA + "\n".join(righe) + f"\n\nStima {tot} min. Disponibili {durata} min. Margine {durata - tot} min.\n", encoding="utf-8")


with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "recupero", "prova")
    recupero.nuovo(c, ["retta_analitica", "circonferenza_analitica"])
    ws_path = Path(cartelle.percorso(c, "controlli")) / "gruppi_recupero.ods"
    assert (ws_path.parent / ".gitignore").read_text() == "*_recupero.ods\n", "righe per alunno fuori dal repository"
    libro = tabelle.apri(ws_path)
    ws = libro.attivo
    ws.righe[:] = [["Codice", "retta_analitica", "circonferenza_analitica"], ["S01", "x", "x"], ["S02", "x", "x"], ["S03", "x", None], ["S04", None, None]]
    libro.salva(ws_path)
    g = recupero.gruppi(c)
    assert [(x["versione"], x["sigle"], x["alunni"]) for x in g] == [("REC1", ["retta_analitica", "circonferenza_analitica"], 2), ("REC2", ["retta_analitica"], 1)], g
    assert g[0]["comuni"] == ["retta_analitica"] and g[1]["comuni"] == ["retta_analitica"] and g[1]["durata_proposta"] == 60
    assert "S0" not in (ws_path.parent / "gruppi_recupero.json").read_text(encoding="utf-8"), "nessun codice nel JSON"
    for v, d in (("REC1", 90), ("REC2", 60)):
        progetto.versione(c, v, d, "Palatino", metadati={"finalita": "recupero"})
    assert recupero.verifica(c) == [], recupero.verifica(c)
    scaletta_rec(c, "REC1", 90, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $C$ e $D$.", "retta_analitica"), riga("2a", "Calcola la distanza di $P$ da $r$.", "circonferenza_analitica"), riga("2b", "Calcola la distanza di $Q$ da $s$.", "circonferenza_analitica")])
    scaletta_rec(c, "REC2", 60, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $C$ e $D$.", "retta_analitica")])
    assert [x for x in recupero.verifica(c) if x["severita"] == "errore"] == [], recupero.verifica(c)
    brief.nuova(c)
    brief.imposta(c, {"livello_classe": "medio"})  # col livello noto entrano anche i problemi di tempi.py
    assert [x for x in recupero.verifica(c) if x["severita"] == "errore"] == [], recupero.verifica(c)
    scaletta_rec(c, "REC2", 60, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $E$ e $F$.", "retta_analitica")])
    assert {x["regola"] for x in recupero.verifica(c) if x["severita"] == "errore"} == {"REGOLA-REC-03"}, "esercizi comuni diversi"
    scaletta_rec(c, "REC2", 60, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $C$ e $D$.", "retta_analitica"), riga("2a", "Calcola la distanza.", "circonferenza_analitica")])
    assert any("fuori dal gruppo" in x["messaggio"] for x in recupero.verifica(c)), "argomenti estranei al gruppo"
    scaletta_rec(c, "REC2", 60, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $C$ e $D$.", "retta_analitica")])
    cartelle.percorso(c, "registro", "REC1").write_bytes(b"x")
    assert ("REGOLA-REC-04", "errore") in {(x["regola"], x["severita"]) for x in recupero.verifica(c)}
    cartelle.percorso(c, "registro", "REC1").unlink()
    # esiti anonimi per argomento
    e = tabelle.Libro()
    e.crea("Esiti", [["Codice", "Argomento", "Esito"], ["S01", "retta_analitica", "R"], ["S02", "retta_analitica", "PR"], ["S03", "retta_analitica", "NR"], ["S01", "circonferenza_analitica", "R"]])
    e.salva(ws_path.parent / "esiti_recupero.ods")
    r = recupero.esiti(c).read_text(encoding="utf-8")
    assert "| retta_analitica | 1 | 1 | 1 | 3 |" in r and "S0" not in r and "retta_analitica" in r.split("da riproporre):")[1], r
    assert cartelle.verifica(c) == [], cartelle.verifica(c)
print("ok")
