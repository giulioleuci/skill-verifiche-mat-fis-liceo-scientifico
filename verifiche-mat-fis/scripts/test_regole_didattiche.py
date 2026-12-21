"""Regole didattiche del registro: ID, verbi, similarità, tetti, soglia, vincoli per argomento. python scripts/test_regole_didattiche.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cartelle
import regole_didattiche as rd

D = ["Calcola la velocità finale con l'unità", "Scrive la legge di conservazione adatta", "Ricava la tensione del filo in lettere",
     "Spiega perché il moto è uniforme", "Traccia il grafico dello spazio nel tempo", "Imposta il sistema delle due equazioni",
     "Sceglie il sistema di riferimento", "Verifica il risultato con un secondo metodo", "Giustifica la scelta del modello",
     "Confronta i due risultati ottenuti", "Rappresenta le forze sul corpo", "Determina il periodo dall'andamento"]


def ev(i, es, mx, liv, ind="SVI", d=None, sigla="retta_analitica", nome="Retta"):
    return {"ID evidenza": f"E{i:02d}", "Esercizio": es, "Punto/gruppo": "intero", "Indicatore": ind, "Sigla argomento": sigla,
            "Max": mx, "Descrizione evidenza": d or D[i - 1], "Nome completo argomento": nome, "Livello": liv}


def regole(rows):
    return {(x["regola"], x["severita"]) for x in rd.controlla(rows)}


# registro conforme: 4 esercizi, nessun tetto superato
buono = [ev(1, 1, 120, "1A"), ev(2, 2, 100, "1A"), ev(3, 1, 130, "2A"), ev(4, 2, 140, "2A"), ev(5, 3, 150, "2A"), ev(6, 3, 100, "2"),
         ev(7, 4, 90, "3A"), ev(8, 4, 70, "3"), ev(9, 1, 60, "2"), ev(10, 2, 40, "2")]
assert not [x for x in rd.controlla(buono) if x["severita"] == "errore"], rd.controlla(buono)

assert ("REGOLA-EVI-02", "errore") in regole([*buono[:2], {**buono[2], "ID evidenza": "E04"}, *buono[3:]]), "ID con salto"
assert ("REGOLA-EVI-03", "errore") in regole([{**buono[0], "Descrizione evidenza": "Riconosce la legge adatta"}, *buono[1:]]), "verbo vietato"
assert ("REGOLA-EVI-03", "avviso") in regole([{**buono[0], "Descrizione evidenza": "Ammira la legge adatta"}, *buono[1:]]), "verbo fuori catalogo"
simili = [dict(r) for r in buono]
simili[2]["Descrizione evidenza"] = simili[0]["Descrizione evidenza"] + "."  # E01 ed E03 sono nell'esercizio 1
assert ("REGOLA-EVI-04", "errore") in regole(simili), "evidenze quasi uguali"
lunga = [dict(r) for r in buono]
lunga[0]["Descrizione evidenza"] = "Calcola " + "molto " * 30 + "bene"
assert ("REGOLA-EVI-05", "avviso") in regole(lunga), "lunghezza"
assert ("REGOLA-EVI-05", "avviso") in regole([{**buono[0], "Descrizione evidenza": "Calcola, scrive e spiega la velocità"}, *buono[1:]]), "tre azioni"

# tetto di un esercizio (almeno tre esercizi) e COM
pesante = [ev(1, 1, 500, "1A"), ev(2, 2, 100, "2A"), ev(3, 3, 400, "2")]
assert ("REGOLA-PES-01", "errore") in regole(pesante)
assert ("REGOLA-PES-01", "errore") not in regole([ev(1, 1, 600, "1A"), ev(2, 2, 400, "2")]), "con due esercizi il tetto non vale"
com = [*buono[:8], buono[8], ev(11, 1, 40, "2", "COM", "Organizza formule e unità con ordine")]
assert ("REGOLA-COM-01", "errore") in regole(com), "COM oltre il 10% senza grafici"
com[-1]["Descrizione evidenza"] = "Traccia il grafico dello spazio con gli assi"
assert ("REGOLA-COM-01", "errore") not in regole(com), "COM con grafico costruito dallo studente"
assert ("REGOLA-PES-02", "errore") in regole([ev(1, 1, 300, "1A"), ev(2, 2, 400, "3A"), ev(3, 3, 300, "3")]), "soglia 600"
assert ("REGOLA-PES-02", "errore") not in regole(buono)

# vincoli per argomento (classe 3): fasci_rette massimo 100 se la prova ha altri argomenti
fasci = lambda mx, altri: [ev(1, 1, mx, "3A", sigla="fasci_rette", nome="Fasci di rette"), ev(2, 2, 1000 - mx, "2A", sigla=altri[0], nome=altri[1])]
assert ("REGOLA-ARG-01", "errore") in regole(fasci(160, ("retta_analitica", "Retta")))
assert ("REGOLA-ARG-01", "errore") not in regole(fasci(100, ("retta_analitica", "Retta")))
assert ("REGOLA-ARG-01", "errore") not in regole([ev(1, 1, 1000, "3A", sigla="fasci_rette", nome="Fasci di rette")]), "unico argomento: nessun tetto"

# check da riga di comando: JSON dei problemi, exit 1 con errori; recupero ignora quote e tetti
with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "regole", "prova")
    R = Path(__file__).with_name("registro_evidenze.py")
    cli = lambda *a: subprocess.run([sys.executable, str(R), a[0], str(c), *a[1:]], capture_output=True, text=True)
    (c / "registri/evidenze_A.json").write_text(json.dumps([{**buono[0], "Descrizione evidenza": "Riconosce la legge adatta"}, *buono[1:]]))
    assert cli("write", "A", "--classe", "medio").returncode == 0, "write controlla solo le quote"
    r = cli("check", "A", "--classe", "medio")
    assert r.returncode == 1 and "REGOLA-EVI-03" in r.stderr and '"correzione"' in r.stdout, r
    (c / "registri/evidenze_B.json").write_text(json.dumps(buono))
    assert cli("write", "B", "--classe", "medio").returncode == 0
    assert cli("check", "B", "--classe", "medio").returncode == 0
print("ok")
