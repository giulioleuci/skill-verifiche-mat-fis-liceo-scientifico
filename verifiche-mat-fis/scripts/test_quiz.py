"""Check end-to-end di quiz.py: python scripts/test_quiz.py (richiede pdflatex per la parte PDF)."""
import json, re, subprocess, sys, tempfile, urllib.error, urllib.request
from pathlib import Path
from openpyxl import Workbook, load_workbook

sys.path.insert(0, str(Path(__file__).parent))
import cartelle
import domande_xlsx


def approva(q):
    domande_xlsx.conferma(q, mostra=True)
    domande_xlsx.conferma(q)
    return q


Q = Path(__file__).with_name("quiz.py")
def nuovo(d, nome, xlsx):
    """Cartella quiz con domande/domande.xlsx copiata da xlsx."""
    q = cartelle.nuova(d, nome, "quiz")
    (q / "domande/domande.xlsx").write_bytes(Path(xlsx).read_bytes())
    return q
run = lambda *a: subprocess.run([sys.executable, str(Q), *a], check=True, capture_output=True, text=True)

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    wb = Workbook(); wb.remove(wb.active)
    for i in range(3):
        ws = wb.create_sheet(f"q{i}")
        ws.append(["Testo della domanda", "Risposta corretta", "Alternativa 1", "Alternativa 2", "Alternativa 3", "Punteggio corretta"])
        ws.append([f"Quanto fa $1+{i}$?", str(1 + i), "7", "8", "9", 6 if i == 2 else None])
    wb.save(d / "d.xlsx")
    q = nuovo(d, "q", d / "d.xlsx")
    approva(q)
    run("genera", str(q), "--varianti", "3")
    pdf = [f for f in (q / "varianti").glob("quiz_*.pdf") if f.stem != "quiz_stampa" and not f.stem.endswith("_A3")]
    assert len(pdf) == 3, "PDF mancanti"
    n = lambda f: int(next(l.split()[1] for l in subprocess.run(["pdfinfo", str(f)], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages:")))
    a3 = list((q / "varianti").glob("quiz_*_A3.pdf"))  # >=3 pagine A4: fascicolo A3 (2 pagine per facciata); sotto, solo A4
    assert len(a3) == (3 if n(pdf[0]) >= 3 else 0), a3
    assert n(q / "stampa/quiz_stampa.pdf") == sum(n(f) if n(f) < 3 else -(-n(f) // 4) * 2 for f in pdf)  # A3: 4 pagine A4 = 2 facciate
    r = subprocess.run([sys.executable, str(Q), "genera", str(q)], capture_output=True, text=True)
    assert r.returncode and "esiste già" in r.stderr, r  # codici nuovi renderebbero incorreggibili i quiz stampati
    k = json.loads((q / "varianti/quiz_chiavi.json").read_text())["varianti"]
    wb = load_workbook(q / "correzioni/risposte_studenti.xlsx"); ws = wb.active
    ws.append(["a", k[0]["codice"], *(q["corretta"] for q in k[0]["domande"])])  # tutte giuste: 4+4+6=14
    ws.append(["b", k[1]["codice"]])                                              # tutte non date: 3
    ws.append(["c", k[2]["codice"], *("Z" for _ in k[2]["domande"])])             # tutte errate: 0
    ws.append(["d", k[0]["codice"], *("AB" for _ in k[0]["domande"])])            # due lettere = due cerchi = annullata: non data, 3
    wb.save(q / "correzioni/risposte_studenti.xlsx")
    run("correggi", str(q))
    rows = {r[0]: r for r in load_workbook(q / "correzioni/quiz_risultati.xlsx")["Studenti"].iter_rows(min_row=2, values_only=True)}
    assert rows["a"][5] == 14 and rows["b"][5] == 3 and rows["c"][5] == 0, rows
    assert rows["d"][3] == 3 and rows["d"][5] == 3, rows["d"]
    assert rows["a"][6] == 14 and rows["a"][7] == 100, rows["a"]
    dis = list(load_workbook(q / "correzioni/quiz_risultati.xlsx")["Distrattori"].iter_rows(min_row=2, values_only=True))
    assert sum(r[4] for r in dis) == 12, "ogni risposta (anche non data) conta una volta"
    assert sum(r[4] for r in dis if r[3] == "sì") == 3, "solo lo studente 'a' ha scelto le corrette"
    assert all(r[2] != "Z" for r in dis), "lettere non valide non sono alternative"
    assert rows["a"][8] == "sì" and rows["a"][9] is not None  # voto sempre presente anche senza indicatori
    assert rows["a"][12:14] == (1000, "10"), rows["a"]
    # da scansioni: colonna Nome facoltativa, colonne lette per intestazione
    wb = load_workbook(q / "correzioni/risposte_studenti.xlsx"); ws = wb.active
    ws.delete_rows(2, ws.max_row)
    ws.insert_cols(2); ws["B1"] = "Nome"
    ws.append(["a", "Rossi Mario", k[0]["codice"], *(q["corretta"] for q in k[0]["domande"])])
    wb.save(q / "correzioni/scan.xlsx")
    run("correggi", str(q), "--risposte", str(q / "correzioni/scan.xlsx"))
    r = list(load_workbook(q / "correzioni/quiz_risultati.xlsx")["Studenti"].iter_rows(min_row=2, values_only=True))[0]
    assert r[:3] == ("a", "Rossi Mario", k[0]["codice"]) and r[6] == 14, r
    # foglio risposte: PDF reale con segni sintetici, scansione storta; pagine pari per il fronte-retro
    import cv2, omr
    for v in k:
        pg = omr.pagine(q / f"varianti/quiz_{v['codice']}.pdf")
        assert len(pg) % 2 == 0, f"pagine dispari: {len(pg)}"
    i, ox, oy = omr.foglio_in_pagine(pg, k[2]["foglio"]["h"])
    g, mm = pg[i], 200 / 25.4
    B = [[[x + ox / mm, y + oy / mm] for x, y in riga] for riga in k[2]["foglio"]["bolle"]]  # cerchi in mm della pagina
    k2 = k[2]
    for n, j in ((0, 1), (1, 0), (1, 2), (2, 2)):  # 1: B ok; 2: due cerchi = annullata; 3: C ok
        cv2.circle(g, (int(B[n][j][0] * mm), int(B[n][j][1] * mm)), int(omr.R * mm), 0, -1)
    cv2.circle(g, (int(B[2][0][0] * mm), int(B[2][0][1] * mm)), int(omr.R * mm * .35), 0, -1)  # + traccia: correzione
    g = cv2.warpAffine(g, cv2.getRotationMatrix2D((g.shape[1] / 2, g.shape[0] / 2), 1.5, .97), g.shape[::-1], borderValue=255)
    cv2.imwrite(str(q / "consegne/Verdi_Anna.png"), cv2.rotate(g, cv2.ROTATE_180))
    run("leggi", str(q))
    scansioni = str(q / "correzioni/risposte_scansioni.xlsx")
    r = subprocess.run([sys.executable, str(Q), "correggi", str(q), "--risposte", scansioni],
                       capture_output=True, text=True)
    assert r.returncode and "--revisione-confermata" in r.stderr
    xl = lambda: list(load_workbook(q / "correzioni/risposte_scansioni.xlsx").active.iter_rows(min_row=2, values_only=True))[0]
    anomalie = lambda: {x[2]: x[3] for x in load_workbook(q / "correzioni/risposte_scansioni.xlsx")["Anomalie"].iter_rows(min_row=2, values_only=True)}
    r = xl()
    assert r[:3] == ("S01", "Verdi Anna", k2["codice"]) and r[3:6] == ("B", "*", "C"), r  # B ok; due cerchi = annullata; C con traccia = proposta
    assert anomalie() == {2: "annullata", 3: "proposta"}, anomalie()
    # editor: server locale, solo con il token; modifiche validate; xlsx riscritto
    srv = subprocess.Popen([sys.executable, str(Q), "rivedi", str(q), "--no-browser"], stdout=subprocess.PIPE, text=True)
    try:
        url = re.search(r"http://\S+/", srv.stdout.readline())[0]
        web = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
        token = re.search(r'name="token" content="([^"]+)"', web(url).read().decode())[1]
        assert json.loads(web(url + "letture.json").read())["fogli"][0]["id"] == "S01" and web(url + "img/S01.png").status == 200
        for tok, risp, code in (("x", "C", 403), (token, "Z", 400), (token, "A", 204)):
            req = urllib.request.Request(url + "salva", json.dumps({"fogli": [{"id": "S01", "nome": "Verdi Anna", "domande": [{"n": 3, "risposta": risp, "rivista": True}]}]}).encode(), {"X-Token": tok})
            try:
                c = web(req).status
            except urllib.error.HTTPError as e:
                c = e.code
            assert c == code, (tok, risp, c)
    finally:
        srv.terminate()
    assert xl()[3:6] == ("B", "*", "A") and anomalie() == {2: "annullata"}, (xl(), anomalie())
    # QR coperto: foglio senza codice; `leggi` rilanciato aggiunge solo i file nuovi e conserva la revisione;
    # il docente sceglie il codice (come fa `rivedi`) e i cerchi si leggono da Sxx.png; le righe aggiunte a mano restano
    g2 = pg[i].copy()  # ha gia' i segni: cv2.circle lavora sul posto
    cv2.rectangle(g2, (int(ox + 148 * mm), int(oy + 16 * mm)), (int(ox + 188 * mm), int(oy + 56 * mm)), 255, -1)
    cv2.imwrite(str(q / "consegne/Neri_Luca.png"), g2)
    wb = load_workbook(q / "correzioni/risposte_scansioni.xlsx"); wb.active.append(["M01", "Bianchi Fittizio", k2["codice"], "A"]); wb.save(q / "correzioni/risposte_scansioni.xlsx")
    assert "1 file già letti" in run("leggi", str(q)).stdout
    L = json.loads((q / "correzioni/letture/letture.json").read_text())
    assert L["fogli"][0]["domande"][2]["risposta"] == "A" and L["fogli"][0]["domande"][2]["rivista"], "revisione persa"
    assert L["fogli"][1]["id"] == "S02" and not L["fogli"][1]["codice"] and L["errori"][0]["id"] == "S02", L["fogli"][1]
    import quiz
    prima = json.dumps(L)
    try:
        quiz.applica_modifiche(L, {"fogli": [{"id": "S01", "nome": "Modifica parziale", "domande": [{"n": 1, "risposta": "Z"}]}]}, q / "correzioni/letture")
    except ValueError:
        assert json.dumps(L) == prima
    else:
        raise AssertionError("Risposta non valida accettata")
    quiz.applica_modifiche(L, {"fogli": [{"id": "S02", "nome": "Neri Luca", "codice": k2["codice"], "domande": []}]}, q / "correzioni/letture")
    assert [x["risposta"] for x in L["fogli"][1]["domande"]] == ["B", "*", "C"] and not L["errori"], L["fogli"][1]
    quiz.scrivi_letture(q / "correzioni", L)
    assert cartelle.verifica(q) == [], cartelle.verifica(q)  # genera, leggi e rivedi scrivono solo dove lo schema prevede
    assert [r[0] for r in load_workbook(q / "correzioni/risposte_scansioni.xlsx").active.iter_rows(min_row=2, values_only=True)] == ["S01", "S02", "M01"]
    (q / "consegne/seconda").mkdir()
    scansione = q / "consegne/Verdi_Anna.png"
    (scansione.parent / "seconda" / scansione.name).write_bytes(scansione.read_bytes())
    run("leggi", str(q))
    letti = json.loads((q / "correzioni/letture/letture.json").read_text())["fogli"]
    assert {f["file"] for f in letti} == {"Verdi_Anna.png", "Neri_Luca.png", "seconda/Verdi_Anna.png"}
    assert "3 file già letti" in run("leggi", str(q)).stdout
    # classificazione dei riempimenti: gomma + nuova risposta e segno debole sono proposte, non risposte perse
    for fill, atteso in (([0, 0, 0], ("vuota", None)), ([.9, 0, 0], ("ok", 0)), ([.9, .25, 0], ("proposta", 0)), ([0, .3, 0], ("proposta", 1)),
                         ([.9, .8, 0], ("annullata", None)), ([.3, .2, 0], ("annullata", None)), ([.6, .3, 0], ("annullata", None))):
        assert omr.classifica(fill)[:2] == atteso, (fill, omr.classifica(fill))

# '*', --annullata, --minimo (anche con gli indicatori) e alternative fisse
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    wb = Workbook(); wb.remove(wb.active)
    for i in range(3):
        ws = wb.create_sheet(f"q{i}")
        ws.append(["Testo della domanda", "Risposta corretta", "Alternativa 1", "Alternativa 2", "Alternativa 3", "Alternative fisse", "Indicatore"])
        ws.append([f"Q{i}", "1", "1", "2", "Nessuna delle precedenti", 1 if i == 0 else None, "ANA" if i else "SVI"])
    wb.save(d / "d.xlsx")
    q = nuovo(d, "q", d / "d.xlsx")
    approva(q)
    run("genera", str(q), "--varianti", "6", "--errata", "-1", "--annullata", "0", "--minimo", "0", "--no-pdf")
    k = json.loads((q / "varianti/quiz_chiavi.json").read_text())["varianti"]
    assert all(v["domande"][[q["foglio"] for q in v["domande"]].index("q0")]["alternative"][-1] == "Nessuna delle precedenti" for v in k), "alternativa fissa spostata"
    assert len({tuple(q["alternative"]) for v in k for q in v["domande"] if q["foglio"] == "q1"}) > 1, "le altre non si mescolano"
    wb = load_workbook(q / "correzioni/risposte_studenti.xlsx"); ws = wb.active
    ws.append(["z", k[0]["codice"], *("Z" for _ in k[0]["domande"])])   # tutte errate: -3, minimo 0
    ws.append(["s", k[0]["codice"], *("*" for _ in k[0]["domande"])])   # tutte annullate: 0 punti
    ws.append(["b", k[0]["codice"]])                                     # tutte non date: 3
    wb.save(q / "correzioni/risposte_studenti.xlsx")
    run("correggi", str(q))
    rows = {r[0]: r for r in load_workbook(q / "correzioni/quiz_risultati.xlsx")["Studenti"].iter_rows(min_row=2, values_only=True)}
    assert rows["z"][5] == 0 and rows["s"][5] == 0 and rows["b"][5] == 3 and rows["s"][3] == 3, rows  # '*' conta non data, ma punti 0
    assert rows["z"][14] == 0 and rows["z"][15] == "2", rows["z"]                                   # indicatori scalati: totale 0
    wb = load_workbook(d / "d.xlsx"); wb["q0"]["B2"] = "9"; wb.save(d / "x.xlsx")
    r = subprocess.run([sys.executable, str(Q), "genera", str(nuovo(d, "x", d / "x.xlsx")), "--no-pdf"], capture_output=True, text=True)
    assert r.returncode and "Alternative fisse" in r.stderr, r  # corretta fuori dalle colonne con ordine fisso
    wb = load_workbook(d / "d.xlsx"); wb["q1"]["A2"] = "Il 20% di 5?"; wb.save(d / "p.xlsx")
    r = subprocess.run([sys.executable, str(Q), "genera", str(nuovo(d, "p", d / "p.xlsx")), "--no-pdf"], capture_output=True, text=True)
    assert r.returncode and "\\%" in r.stderr, r  # '%' non protetto: LaTeX taglierebbe la domanda senza errori

# errore LaTeX ('&' fuori da una tabella): niente «PDF ok», niente chiavi, si puo' rigenerare nella stessa cartella
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    wb = Workbook(); ws = wb.active
    ws.append(["Testo della domanda", "Risposta corretta", "Alternativa 1"]); ws.append(["Rossi & Verdi?", "1", "2"]); wb.save(d / "d.xlsx")
    q = nuovo(d, "q", d / "d.xlsx")
    r = subprocess.run([sys.executable, str(Q.with_name("domande_xlsx.py")), "anteprima", str(q)],
                       capture_output=True, text=True)
    assert r.returncode and "anteprima" not in cartelle.progetto(q) and not list((q / "varianti").iterdir())
    ws["A2"] = r"Rossi \& Verdi?"
    wb.save(q / "domande/domande.xlsx")
    approva(q)
    for arg, val in (("--varianti", "0"), ("--soglia", "nan"), ("--pesi", "ANA=1000")):
        r = subprocess.run([sys.executable, str(Q), "genera", str(q), arg, val, "--no-pdf"], capture_output=True, text=True)
        assert r.returncode and arg in r.stderr and not list((q / "varianti").iterdir()), r
    run("genera", str(q), "--varianti", "1")
    assert cartelle.verifica(q) == []

# indicatori per riga: quote uguali in ogni variante, voto da indicatori = voto da punti
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    wb = Workbook(); wb.remove(wb.active)
    for i, inds in enumerate([("ANA", "SVI"), ("SVI", "ANA"), ("ANA", "ANA"), ("SVI", "SVI")]):
        ws = wb.create_sheet(f"q{i}")
        ws.append(["Testo della domanda", "Risposta corretta", "Alternativa 1", "Alternativa 2", "Indicatore"])
        for k, ind in enumerate(inds):
            ws.append([f"Q{i}.{k}", "1", "2", "3", ind])
    wb.save(d / "d.xlsx")
    q = nuovo(d, "q", d / "d.xlsx")
    approva(q)
    run("genera", str(q), "--varianti", "4", "--pesi", "ANA=500,SVI=500", "--no-pdf")
    ch = json.loads((q / "varianti/quiz_chiavi.json").read_text())
    assert ch["pesi"] == {"ANA": 500, "SVI": 500}, ch["pesi"]
    k = ch["varianti"]
    wb = load_workbook(q / "correzioni/risposte_studenti.xlsx"); ws = wb.active
    ws.append(["a", k[0]["codice"], *(q["corretta"] for q in k[0]["domande"])])
    for n, v in enumerate(k[1:], 1):  # parziali diverse: il voto deve coincidere comunque
        ws.append([f"p{n}", v["codice"], *(q["corretta"] if (q["n"] + n) % 2 else "Z" for q in v["domande"])])
    ws.append(["b", k[0]["codice"]])
    wb.save(q / "correzioni/risposte_studenti.xlsx")
    run("correggi", str(q))
    rows = {r[0]: r for r in load_workbook(q / "correzioni/quiz_risultati.xlsx")["Studenti"].iter_rows(min_row=2, values_only=True)}
    assert rows["a"][12:15] == (500, 500, 1000) and rows["a"][15] == "10", rows["a"]
    assert rows["b"][12:15] == (125, 125, 250) and rows["b"][15] == "2½", rows["b"]
    for r in rows.values():  # voto dagli indicatori = voto dai punti (percentuale), sempre
        assert abs(r[14] - r[7] * 10) < 0.01, r
    wb = load_workbook(d / "d.xlsx"); wb["q1"]["E3"] = None; wb.save(d / "m.xlsx")
    r = subprocess.run([sys.executable, str(Q), "genera", str(nuovo(d, "m", d / "m.xlsx")), "--no-pdf"], capture_output=True, text=True)
    assert r.returncode and "Indicatore" in r.stderr, r
    r = subprocess.run([sys.executable, str(Q), "genera", str(approva(nuovo(d, "x", d / "d.xlsx"))), "--pesi", "ANA=600,SVI=400", "--no-pdf"], capture_output=True, text=True)
    assert r.returncode and "identiche" in r.stderr, r  # 4 quesiti non possono dare 60/40
print("ok")
