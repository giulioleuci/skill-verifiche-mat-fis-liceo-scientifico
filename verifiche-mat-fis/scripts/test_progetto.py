"""Revisione, consensi, privacy e argomenti. Solo materiali fittizi."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import tabelle

import banca
import cartelle
import compila
import domande_foglio
import progetto
import registro_online
import registro_evidenze
import rette

error = TestCase().assertRaisesRegex
scripts = Path(__file__).parent


def esegui(file, *args):
    return subprocess.run([sys.executable, scripts / file, *args], capture_output=True, text=True)


with tempfile.TemporaryDirectory() as tmp:
    c = cartelle.nuova(tmp, "prova", "prova")
    conf = dict(dati=[3, 10, 4], contesto=False, ridotta=False, classe="medio", griglia="nessuna")
    righe, _, _ = rette.contenuti(conf)
    for v in ("A", "B"):
        progetto.versione(c, v, 45, "Palatino", "A" if v == "B" else None)
        cartelle.percorso(c, "scaletta", v).write_text("Quesito sul segno")
        progetto.approva(c, v, "scaletta", conferma="ok")
        prova = cartelle.percorso(c, "prova", v)
        figura = c / f"calcoli/grafico_{v}.tex"
        figura.write_text("x")
        testo = rf"$x+1$ \input{{../calcoli/grafico_{v}.tex}}"
        prova.write_text(testo)
        progetto.traccia(c, v)
        src = cartelle.percorso(c, "evidenze", v)
        dst = cartelle.percorso(c, "registro", v)
        src.write_text(json.dumps(righe))
        registro_evidenze.write(src, dst, "medio")
        with error(ValueError, "--classe"):
            progetto.approva(c, v, "registro", conferma="ok")
        progetto.approva(c, v, "registro", "medio", conferma="ok")

    # approvazioni.json: serve conferma o delega (una sola), con data ed esito; la delega vale per quell'approvazione
    with error(ValueError, "conferma"):
        progetto.approva(c, "A", "scaletta")
    with error(ValueError, "conferma"):
        progetto.approva(c, "A", "scaletta", conferma="ok", delega="d")
    voce = progetto.approvazione(c, "A", "registro")
    assert voce["esito"] == "approvato" and voce["conferma"] == "ok" and voce["data"] and "delega" not in voce
    assert "approvazioni" not in (c / "progetto.json").read_text()
    progetto.approva(c, "A", "scaletta", delega="Approva tu per me")
    assert progetto.approvazione(c, "A", "scaletta")["delega"] == "Approva tu per me" and "conferma" not in progetto.approvazione(c, "A", "scaletta")
    assert progetto.approvazione(c, "B", "scaletta")["conferma"] == "ok"

    prima = (c / "progetto.json").read_bytes()
    prova.write_text(testo.replace("+", "-"))
    stato = progetto.stato(c)
    assert stato["A"]["registro"] == "approvato" and stato["B"]["registro"] == "da riallineare"
    assert "x-1" in stato["B"]["prossima_azione"]
    assert stato["B"]["comando_successivo"].startswith("rivedi-prova") and stato["B"]["documento_da_approvare"] is None
    assert stato["A"]["comando_successivo"] == "genera-correttore A" and stato["A"]["decisioni_pendenti"] is None
    with error(ValueError, "prova_B"):
        compila.compila(c, "B", ("prova",))
    with error(ValueError, "prova_B"):
        compila.genera_correttore(c, "B", "medio")
    with error(ValueError, "riallinea"):
        progetto.traccia(c, "B")
    prova.write_text(testo)
    figura.write_text("y")
    assert "grafico_B" in progetto.stato(c)["B"]["prossima_azione"]
    figura.write_text("x")
    assert (c / "progetto.json").read_bytes() == prima
    prova.write_text(testo + "\n")
    progetto.traccia(c, "B", "A capo finale verificato")
    assert progetto.stato(c)["B"]["registro"] == "approvato"

    wb = tabelle.apri(dst)
    ws = wb.attivo
    col = {v: i for i, v in enumerate(ws.righe[0], 1)}
    for i, r in enumerate(righe, 2):
        if r["Livello"].startswith("3"):
            ws.imposta(i, col["Livello"], "2")
    wb.salva(dst)
    prima = (c / "progetto.json").read_bytes()
    with error(ValueError, "L3 deve"):
        progetto.approva(c, "B", "registro", "medio", conferma="ok")
    assert (c / "progetto.json").read_bytes() == prima
    for i, r in enumerate(righe, 2):
        ws.imposta(i, col["Livello"], r["Livello"])
    ws.imposta(6, col["Note utente"], "Nota didattica")
    wb.salva(dst)
    righe[4]["Max"] += 1
    righe[5]["Max"] -= 1
    src.write_text(json.dumps(righe))
    registro_evidenze.update(src, dst, "medio")
    assert registro_evidenze.read(dst)[4]["Note utente"] == "Nota didattica"
    righe[4]["ID evidenza"], righe[5]["ID evidenza"] = "E06", "E05"
    src.write_text(json.dumps(righe))
    cartelle.percorso(c, "derivazioni", "B").write_text('{"E06":["E05"]}')
    prima = dst.read_bytes()
    with error(ValueError, "Prima: .*Dopo: .*Proposte: .*E06"):
        registro_evidenze.update(src, dst, "medio")
    assert dst.read_bytes() == prima
    registro_evidenze.update(src, dst, "medio", note={"E05": "E06"})
    assert [r["ID evidenza"] for r in registro_evidenze.read(dst) if r["Note utente"]] == ["E06"]

    cartelle.percorso(c, "scaletta", "A").write_text("Seconda dimostrazione")
    assert "scaletta_A.md" in progetto.stato(c)["B"]["prossima_azione"]
    consegne = cartelle.percorso(c, "consegne", "A", crea=True)
    (consegne / "S01.pdf").touch()
    cartelle.controlla_consegne(c, "A")
    (consegne / "Nome_Fittizio.pdf").touch()
    r = esegui("cartelle.py", "controlla-consegne", c, "A")
    assert r.returncode and "Fittizio" not in r.stdout + r.stderr

    rc = cartelle.nuova(tmp, "rec", "prova")  # il recupero ha un'altra cartella
    with error(ValueError, "stessa cartella"):
        progetto.versione(c, "REC1_RETTA", 90, "Palatino", metadati={"finalita": "recupero"})
    with error(ValueError, "REGOLA-REC-05"):  # l'ID di un recupero dice gli argomenti
        progetto.versione(rc, "REC1", 90, "Palatino", metadati={"finalita": "recupero"})
    progetto.versione(rc, "REC1_RETTA", 90, "Palatino")
    src = cartelle.percorso(rc, "evidenze", "REC1_RETTA")
    dst = cartelle.percorso(rc, "registro", "REC1_RETTA")
    src.write_text(json.dumps([{**righe[0], "Max": 1000, "Livello": "1"}]))
    with error(ValueError, "L3 deve"):
        registro_evidenze.write(src, dst, "medio")
    progetto.versione(rc, "REC1_RETTA", 90, "Palatino", metadati={"finalita": "recupero"})
    with error(ValueError, "REGOLA-REC-04"):
        registro_evidenze.write(src, dst, "medio")  # il registro del recupero non si genera

    for ruolo in ("correttore", "svolgimento"):
        tex = cartelle.percorso(c, ruolo, "A")
        tex.write_text(r"\documentclass{article}\begin{document}" +
                       ("Ok" if ruolo == "correttore" else r"\inesistente") + r"\end{document}")
        tex.with_suffix(".pdf").write_bytes(b"precedente")
    with error(ValueError, "latexmk"):
        compila.compila(c, "A", ("correttore", "svolgimento"))
    assert all(f.read_bytes() == b"precedente" for f in (c / "correttori").glob("*.pdf"))

    dest = cartelle.nuova(tmp, "altra", "prova")
    for folder, pref in [(c, dict(struttura="problema", classe="terza", programma="rette",
                                  strumenti="righello", livello_classe="medio", supporti="approvati")),
                         (dest, dict(strumenti="compasso"))]:
        progetto.scrivi(folder / "progetto.json", {**cartelle.progetto(folder), "preferenze": pref})
    progetto.preferenze(dest, "riprendi", ["struttura", "strumenti"], c, True)
    assert cartelle.progetto(dest)["preferenze"] == dict(strumenti="compasso", struttura="problema")
    with error(ValueError, "riusabili"):
        progetto.preferenze(dest, "riprendi", ["programma"], c, True)

    q = cartelle.nuova(tmp, "quiz", "quiz")
    for folder in (q, dest):
        progetto.argomento(folder, "retta_param", "Percorsi")
        progetto.argomento(folder, "locale", "Percorsi locali", True)
    nomi = cartelle.nomi_file(cartelle.percorso(q, "domande"))
    assert nomi["retta_param"] == cartelle.argomenti({})["retta_param"] == "Equazioni parametriche della retta"
    assert registro_online.nomi_cm(dest / "controlli", ["esterna=Tema esterno"])["esterna"] == "Tema esterno"
    with error(ValueError, "ambiguo"):
        progetto.argomento(q, "nuova", "Percorsi", True)
    src = cartelle.percorso(dest, "evidenze", "A")
    dst = cartelle.percorso(dest, "registro", "A")
    for r in righe:
        sigla = "locale" if r["ID evidenza"] == "E01" else "retta_param"
        r.update({"Sigla argomento": sigla, "Nome completo argomento": nomi[sigla], "Minimo": "no" if sigla == "locale" else "sì"})
    src.write_text(json.dumps(righe))
    registro_evidenze.write(src, dst, "medio")
    xlsx = cartelle.percorso(q, "domande")
    domande = [dict(argomento=s, indicatore="ANA", versioni=[dict(testo=s, corretta="1", errate=["2", "3"])])
               for s in ("locale", "retta_param")]
    assert not domande_foglio.scrivi(domande, xlsx)[0]
    banca.aggiungi(q)
    q2 = cartelle.nuova(tmp, "banca", "quiz")
    progetto.argomento(q2, "locale", "Altro", True)
    with error(SystemExit, "ambiguo"):
        banca.componi(q2, "locale", None, None, 1)
    with patch.object(domande_foglio, "anteprima", lambda _, pdf: pdf.write_bytes(b"PDF")):
        domande_foglio.conferma(q, mostra=True)
    assert esegui("quiz.py", "genera", q, "--no-pdf").returncode
    domande_foglio.conferma(q)
    wb = tabelle.apri(xlsx)
    wb.attivo.imposta(2, 2, "5")
    wb.salva(xlsx)
    assert "anteprima" in esegui("quiz.py", "genera", q, "--no-pdf").stderr
    assert not cartelle.percorso(q, "chiavi").exists()
    wb.attivo.imposta(2, 4, "2")
    wb.salva(xlsx)
    for file, cmd in [("domande_foglio.py", "check"), ("domande_foglio.py", "anteprima"), ("quiz.py", "genera")]:
        r = esegui(file, cmd, q)
        assert r.returncode and "Foglio 'D01' riga 2: alternative ripetute" in r.stdout + r.stderr

    # base in un'altra cartella: NN_NOME/ID
    ad = cartelle.nuova(tmp, "adattate", "prova")
    rif = f"{c.name}/A"
    with error(ValueError, "non trovata"):
        progetto.versione(ad, "A_ADATTATA", 45, "Palatino", "99_ALTRA/A", metadati={"tipo": "adattata"})
    progetto.versione(ad, "A_ADATTATA", 45, "Palatino", rif, metadati={"tipo": "adattata"})
    cartelle.percorso(ad, "scaletta", "A_ADATTATA").write_text("Quesito sul segno, ridotto")
    assert progetto.stato(ad)["A_ADATTATA"]["scaletta"] == "da revisionare"
    with error(ValueError, "approvare prima"):
        progetto.approva(ad, "A_ADATTATA", "scaletta", conferma="ok")
    progetto.approva(c, "A", "scaletta", conferma="ok")
    testo_base = cartelle.percorso(c, "scaletta", "A").read_text()
    progetto.approva(ad, "A_ADATTATA", "scaletta", conferma="ok")
    assert progetto.stato(ad)["A_ADATTATA"]["scaletta"] == "approvato"
    cartelle.percorso(c, "scaletta", "A").write_text("Quesito sul segno, cambiato")  # la base cambia
    st = progetto.stato(ad)["A_ADATTATA"]
    assert st["scaletta"] == "da riallineare" and st["documento_da_approvare"] == f"{c.name}/scalette/scaletta_A.md" and c.name in st["comando_successivo"], st
    cartelle.percorso(c, "scaletta", "A").write_text(testo_base)  # ripristinata
    assert progetto.stato(ad)["A_ADATTATA"]["scaletta"] == "approvato"
    with error(ValueError, "ciclo"):
        progetto.versione(c, "A", 45, "Palatino", f"{ad.name}/A_ADATTATA")
    cartelle.percorso(ad, "registro", "A_ADATTATA").write_bytes(cartelle.percorso(c, "registro", "A").read_bytes())
    assert progetto.confronta(ad, rif, "A_ADATTATA")["eliminati"] == []

print("ok")
