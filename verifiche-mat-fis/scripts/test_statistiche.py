"""Check di cartelle, statistiche, importa, banca e domande_foglio: python scripts/test_statistiche.py (alunni fittizi)"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cartelle, conversione_voto, domande_foglio, statistiche
import tabelle

S = Path(__file__).parent
def py(*a, ok=True):
    r = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
    assert r.returncode == 0 or not ok, r.stderr[-1500:]
    return r

# statistiche pure
assert statistiche.affidabilita([[1, 0, 1, 0], [1, 0, 1, 0]])[0] == 1.0
assert statistiche.discriminazione([1, 1, 0, 0], [10, 9, 2, 1]) == 1.0 and statistiche.discriminazione([0, 0, 1, 1], [10, 9, 2, 1]) == -1.0
assert "negativa" in statistiche.segnale(0.5, -0.2) and statistiche.segnale(0.5, 0.3) == ""
assert sum(n for _, n in statistiche.fasce([-25, 50, 100])) == 3  # quiz con errate negative: nessun alunno fuori dall'istogramma

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    # cartelle: numerazione unica per prove e quiz, mai rinumerata; schema creato per intero
    a, b = cartelle.nuova(d, "Verifica rette", "prova"), cartelle.nuova(d, "Quiz cinematica", "quiz")
    assert (a.name, b.name) == ("01_VERIFICA_RETTE", "02_QUIZ_CINEMATICA") and (b / "varianti").is_dir() and (a / "controlli").is_dir()
    assert cartelle.verifica(a) == [] == cartelle.verifica(b)
    (d / "01_VERIFICA_RETTE").rename(d / "01_X"); (d / "05_ALTRA").mkdir()
    t6 = cartelle.nuova(d, "terza", "prova", importata=True)
    assert t6.name == "06_TERZA" and len(cartelle.elenco(d)) == 4 and not (t6 / "prove").exists() and cartelle.verifica(t6) == []
    assert "statistiche" in py(S / "progetto.py", "stato", b).stdout
    # lo schema e' rigido: file e cartelle fuori posto, versioni non valide, cartelle senza progetto.json
    x = d / "01_X"
    (x / "prove/prova_A.tex").write_text("x"); (x / "prove/prova_a.tex").write_text("x"); (x / "risultati").mkdir(); (x / "note.txt").write_text("x")
    (x / "consegne/A").mkdir(); (x / "consegne/scan.pdf").write_text("x")
    e = " ".join(cartelle.verifica(x))
    assert all(k in e for k in ("prova_a.tex", "risultati/", "note.txt", "consegne/scan.pdf")) and "prova_A.tex" not in e.replace("prova_a.tex", ""), e
    assert py(S / "cartelle.py", "verifica", x, ok=False).returncode == 1 and "Struttura in regola" in py(S / "cartelle.py", "verifica", b).stdout
    assert py(S / "progetto.py", "stato", d / "05_ALTRA", ok=False).returncode != 0  # cartella senza progetto.json: gli script non scrivono
    py(S / "progetto.py", "versione", x, "A", "--durata", "100", "--font", "pdflatex")
    assert py(S / "progetto.py", "versione", x, "a", "--durata", "100", "--font", "pdflatex", ok=False).returncode != 0
    assert "versione B non registrata" not in " ".join(cartelle.verifica(x))
    (x / "scalette/scaletta_B.md").write_text("x")
    assert "versione B non registrata" in " ".join(cartelle.verifica(x))

    # prova scritta importata dal correttore ODS con una colonna per alunno (anche con colonna vuota e senza nomi)
    ev = lambda i, mx, liv, ind: {"ID evidenza": f"E{i:02d}", "Esercizio": 1 if i < 4 else 2, "Punto/gruppo": "x", "Indicatore": ind, "Sigla argomento": "retta_analitica",
                                  "Max": mx, "Descrizione evidenza": ["Calcola la velocità finale", "Scrive la legge adatta", "Ricava la tensione del filo", "Spiega il moto", "Traccia il grafico"][i - 1], "Nome completo argomento": "Retta", "Livello": liv, "Minimo": "sì"}
    (d / "r.json").write_text(json.dumps([ev(1, 200, "1A", "ANA"), {**ev(2, 250, "2A", "SVI"), "Sigla prerequisito": "eq_2grado"}, ev(3, 450, "2", "SVI"), ev(4, 50, "3A", "ARG"), ev(5, 50, "3", "ARG")]))
    (t6 / "registri/evidenze_A.json").write_bytes((d / "r.json").read_bytes())
    py(S / "registro_evidenze.py", "write", t6, "A", "--classe", "medio")
    assert (t6 / "registri/registro_A.ods").exists() and "evidenze=5" in py(S / "registro_evidenze.py", "check", t6, "A", "--classe", "medio").stdout
    ca = t6 / "consegne/A/ca.ods"; ca.parent.mkdir(parents=True); shutil.copy(t6 / "registri/registro_A.ods", ca)  # punteggi del docente: registro + una colonna per alunno
    w = tabelle.apri(ca); ws = w.attivo; k0 = ws.max_column
    for k, pct in enumerate(({"E01": 100, "E02": 100, "E03": 100, "E04": 100, "E05": 100}, {"E01": 100, "E02": 0}, {}), 1):
        ws.imposta(1, k0 + k, f"Alunno{k} Fittizio")
        for r in range(2, ws.max_row + 1):
            ws.imposta(r, k0 + k, pct.get(ws.valore(r, 1), 0) if ws.valore(r, 1) else None)
    w.salva(ca)
    w = tabelle.apri(ca)
    for r in w.attivo.righe:
        r.insert(k0, None)
    w.salva(ca)  # colonna vuota prima degli alunni
    r = py(S / "importa.py", "prova", t6, "A", ca)
    assert "sembrano nomi" in r.stderr and "Fittizio" not in r.stdout + r.stderr
    ris = t6 / "statistiche/A"
    classe = {x["Misura"]: x["Valore"] for x in statistiche.leggi_csv(ris / "statistiche_classe.csv")}
    assert classe["Studenti"] == "3" and "meno di 20" in classe["Avviso"]
    assert "Fittizio" not in "".join(p.read_text() for p in ris.glob("*")), "nessun nome nelle statistiche"
    assert [x["Alunno"] for x in statistiche.leggi_csv(ris / "statistiche_prerequisiti.csv")] == ["Classe"], "nessuna riga per alunno in statistiche/"
    assert [x["Alunno"] for x in statistiche.leggi_csv(t6 / "correzioni/A/prerequisiti_alunni.csv")] == ["A02", "A03"]
    assert not (ris / "punteggi_anonimi.csv").exists(), "punti e voti per alunno solo in correzioni/"
    assert len(statistiche.leggi_csv(t6 / "correzioni/A/punteggi_anonimi.csv")) == 3
    assert {x["Indicatore"] for x in statistiche.leggi_csv(ris / "statistiche_indicatori.csv")} == {"ANA", "SVI", "ARG"}
    # totale libero (480): stesso voto della stessa percentuale su 1000
    t480 = cartelle.nuova(d, "libera", "prova", importata=True)
    (t480 / "registri/evidenze_A.json").write_text(json.dumps([ev(1, 100, "1A", "ANA"), ev(2, 380, "2A", "SVI")]))
    py(S / "registro_evidenze.py", "write", t480, "A", "--classe", "medio")
    w = tabelle.apri(t480 / "registri/registro_A.ods")
    ws, k = w.attivo, w.attivo.max_column + 1
    for r in range(2, ws.max_row + 1):
        ws.imposta(r, k, 57.5)
    cb = t480 / "consegne/A/p.ods"; cb.parent.mkdir(parents=True); w.salva(cb)
    py(S / "importa.py", "prova", t480, "A", cb, "--formato", "percentuali")
    [x] = statistiche.leggi_csv(t480 / "correzioni/A/punteggi_anonimi.csv")
    assert (x["punti"], x["massimo"], x["voto"]) == ("276.0", "480", conversione_voto.voto(575)[0]), x
    import shutil as _sh; _sh.rmtree(t480)

    # cella vuota = evidenza non assegnata: fuori dall'analisi, totale riportato sulle assegnate
    righe = json.loads((d / "r.json").read_text())
    tab, tot = statistiche.prova(righe, {"A01": {"E01": 200, "E02": 0}, "A02": {r["ID evidenza"]: r["Max"] for r in righe[:4]}})
    assert [round(t, 1) for t in tot] == [444.4, 1000], tot
    evid = {r[0]: r for r in tab["evidenze"][1]}
    assert evid["E03"][6] == 100 and evid["E05"][10] == "non assegnata a nessuno"
    assert [r[1] for r in tab["indicatori"][1]] == [1, 1, 2], "E05 esce anche dai raggruppamenti"
    # prerequisiti: per classe e alunno; in bianco (10%) e non assegnate fuori; TRASVERSALE non è un argomento
    base = {"Esercizio": 1, "Indicatore": "SVI", "Livello": "2", "Max": 100}
    righe = [{**base, "ID evidenza": "E01", "Sigla argomento": "exp_eq_elementari", "Sigla prerequisito": "eq_2grado"},
             {**base, "ID evidenza": "E02", "Sigla argomento": "exp_eq_elementari", "Sigla prerequisito": "eq_2grado"},
             {**base, "ID evidenza": "E03", "Sigla argomento": "TRASVERSALE", "Indicatore": "COM"}]
    tab, _ = statistiche.prova(righe, {"A01": {"E01": 20, "E02": 10, "E03": 50}, "A02": {"E01": 100, "E03": 100}, "A03": {"E01": 10, "E02": 10}})
    assert tab["prerequisiti"][1] == [["Classe", "eq_2grado", "exp_eq_elementari", 1, 2, "1 su 2"], ["A01", "eq_2grado", "exp_eq_elementari", 1, 1, ""]], tab["prerequisiti"]
    assert [r[0] for r in tab["argomenti"][1]] == ["exp_eq_elementari"] and {r[0] for r in tab["indicatori"][1]} == {"SVI", "COM"}
    # chiudi, report, storico
    p = json.loads((t6 / "progetto.json").read_text()); p["versioni"] = {"A": {"fase": "correttore approvato"}}
    (t6 / "progetto.json").write_text(json.dumps(p))
    py(S / "statistiche.py", "chiudi", t6)
    assert not (d / "_storico/storico.csv").exists() or "06_TERZA/A" not in (d / "_storico/storico.csv").read_text(), "sotto n_min niente storico (REGOLA-PRI-02)"
    csv_classe = ris / "statistiche_classe.csv"
    piccola = csv_classe.read_text(encoding="utf-8")
    csv_classe.write_text(piccola.replace("Studenti,3", "Studenti,20"), encoding="utf-8")  # classe di 20: sopra la soglia
    py(S / "statistiche.py", "chiudi", t6); py(S / "statistiche.py", "report", t6)
    assert (d / "_storico/storico.csv").exists() and (d / "_storico/storico.ods").exists() and (d / "_storico/storico.png").stat().st_size > 1000 and (ris / "report_classe.md").exists()
    assert {r["prova"] for r in statistiche.leggi_csv(d / "_storico/storico.csv")} == {"06_TERZA/A"}
    p = json.loads((t6 / "progetto.json").read_text())
    assert p["fase"] == "chiusa" and p["versioni"]["A"]["fase"] == "chiusa"  # anche con versioni: elenco e stato la mostrano
    assert next(x["fase"] for x in cartelle.elenco(d) if x["cartella"] == "06_TERZA") == "chiusa"
    assert abs(statistiche.effetto(70, 10, 20, 60, 10, 20) - 1) < 1e-9 and statistiche.effetto(1, 0, 5, 2, 0, 5) is None
    u = {"c/A": {"Studenti": "20", "Media %": "70", "Deviazione standard %": "10"}, "c/B": {"Studenti": "20", "Media %": "60", "Deviazione standard %": "10"}, "c/C": {"Studenti": "5", "Media %": "60", "Deviazione standard %": "10"}}
    rr = statistiche.confronto_parallele(u)["c/A"]
    assert "non equivalenti" in rr[0] and "omessi per riservatezza" in rr[1] and "60%" not in rr[1], rr
    assert (t6 / ".gitignore").read_text().split() == ["consegne/", "correzioni/"]  # nomi, schede e letture fuori dal repository; statistiche/ no
    assert cartelle.verifica(t6) == [], cartelle.verifica(t6)

    # domande: write + check, poi quiz generato e importato (con chiavi e lettere; senza chiavi 1/0), banca
    dom = [{"argomento": "retta_analitica", "indicatore": "ANA", "versioni": [{"testo": f"Quanto fa $1+{i}$?", "corretta": str(1 + i), "errate": ["7", "8", "9"]}]} for i in range(3)]
    q = b
    (q / "domande/domande_rette.json").write_text(json.dumps(dom))
    assert py(S / "domande_foglio.py", "write", q, q / "domande/domande_rette.json").returncode == 0 and (q / "domande/domande.ods").exists()
    dom[0]["versioni"][0]["errate"] = ["7", "7", "9"]; (d / "d.json").write_text(json.dumps(dom))
    domande_foglio_prima = (q / "domande/domande.ods").read_bytes()
    assert py(S / "domande_foglio.py", "write", q, d / "d.json", ok=False).returncode == 1  # alternativa ripetuta
    assert (q / "domande/domande.ods").read_bytes() == domande_foglio_prima
    wb = tabelle.Libro(); ws = wb.crea("D01")  # colonne in un altro ordine; con 'Alternative fisse' la corretta sta fra le alternative
    ws.append(["Argomento", "Risposta corretta", "Testo della domanda", "Alternativa 1", "Alternativa 2", "Alternative fisse", "Indicatore"])
    ws.append(["retta_analitica", "2", "Quanto fa $1+1$?", "2", "Nessuna delle precedenti", 1, "ANA"]); wb.salva(d / "fisse.ods")
    assert domande_foglio.controlla(d / "fisse.ods")[0] == []
    domande_foglio.conferma(q, mostra=True)
    domande_foglio.conferma(q)
    py(S / "quiz.py", "genera", q, "--varianti", "2", "--no-pdf")
    k = json.loads((q / "varianti/quiz_chiavi.json").read_text())["varianti"]
    wb = tabelle.Libro(); ws = wb.crea("Punteggi")
    ws.append(["Domanda", "x", "y", "z"]); ws.append(["Variante", k[0]["codice"], k[0]["codice"], k[1]["codice"]])
    for n in range(3):
        ws.append([n + 1, k[0]["domande"][n]["corretta"], "Z", None])
    wb.salva(q / "consegne/p.ods")
    import shutil as _sh; _sh.rmtree(q / "correzioni"); (q / "correzioni").mkdir()  # il modello vuoto di genera: l'importazione scrive il suo
    py(S / "importa.py", "quiz", q, q / "consegne/p.ods", "--chiavi", q / "varianti/quiz_chiavi.json")
    dist = statistiche.leggi_csv(q / "statistiche/statistiche_domande.csv")
    assert len(dist) == 3 and (q / "statistiche/statistiche_distrattori.csv").exists() and (q / "correzioni/quiz_risultati.ods").exists()
    assert all((q / "statistiche" / f).stat().st_size > 1000 for f in ("distribuzione.png", "esiti_domande.png"))
    studenti = tabelle.apri(q / "correzioni/quiz_risultati.ods")["Studenti"]
    assert [(r[0], r[3]) for r in studenti.righe[1:]] == [("A01", 0), ("A02", 0), ("A03", 3)]
    prima = (q / "correzioni/risposte_studenti.ods").read_bytes()
    del ws.righe[4]
    wb.salva(q / "consegne/p.ods")
    r = py(S / "importa.py", "quiz", q, q / "consegne/p.ods", "--chiavi", q / "varianti/quiz_chiavi.json", ok=False)
    assert r.returncode and "mancanti" in r.stderr and (q / "correzioni/risposte_studenti.ods").read_bytes() == prima
    assert cartelle.verifica(q) == [], cartelle.verifica(q)
    py(S / "banca.py", "aggiungi", q)
    b = tabelle.apri(d / "_banca/banca.ods").attivo
    assert b.max_row == 4 and b.valore(2, 7) is not None and b.valore(2, 9) == q.name and b.valore(2, 3).splitlines() == ["7", "8", "9"]
    assert "già nella banca" in py(S / "banca.py", "aggiungi", q, ok=False).stderr  # due volte = alunni contati due volte
    assert tabelle.apri(d / "_banca/banca.ods").attivo.valore(2, 8) == b.valore(2, 8)
    q2 = cartelle.nuova(d, "dalla banca", "quiz")
    py(S / "banca.py", "componi", q2, "--n", "2", "--indicatore", "ANA")
    assert len(tabelle.apri(q2 / "domande/domande.ods").nomi) == 2
    # quiz senza chiavi: 1/0
    q3 = cartelle.nuova(d, "esiti", "quiz", importata=True)
    wb = tabelle.Libro(); ws = wb.crea("Punteggi")
    ws.append(["Domanda", "x", "y", "z"])
    ws.append(["Variante", "A", "B", "A"])
    for n in (1, 2):
        ws.append([n, 1, 0])
    wb.salva(q3 / "consegne/u.ods")
    (q3 / "statistiche/statistiche_distrattori.csv").write_text("vecchio risultato")
    py(S / "importa.py", "quiz", q3, q3 / "consegne/u.ods")
    assert not (q3 / "statistiche/statistiche_distrattori.csv").exists() and (q3 / "statistiche/statistiche_domande.csv").exists()
    assert tabelle.apri(q3 / "correzioni/quiz_risultati.ods")["Studenti"].max_row == 4

    # La banca conserva l'ordine fisso e i punteggi per domanda.
    fissa = cartelle.nuova(d, "storia", "quiz")
    wb = tabelle.apri(d / "fisse.ods")
    wb.attivo.imposta(2, 3, "Una domanda distinta")
    wb.attivo.append(["retta_analitica", "1", "Altra domanda", "1", "Un'alternativa\nsu due righe", "tutte", "ANA"])
    wb.attivo.imposta(1, 8, "Punteggio corretta")
    wb.attivo.imposta(3, 8, 6)
    wb.salva(fissa / "domande/domande.ods")
    py(S / "banca.py", "aggiungi", fissa)
    py(S / "banca.py", "componi", q2, "--n", 5, "--argomento", "retta_analitica")
    import quiz
    riprese = {v[0]["testo"]: v[0] for v in quiz.leggi_domande(q2 / "domande/domande.ods").values()}
    assert riprese["Altra domanda"]["fisse"] == 2 and riprese["Altra domanda"]["punti"][0] == 6
    assert riprese["Altra domanda"]["errate"] == ["Un'alternativa\nsu due righe"]

    # migrazione dal vecchio layout (risultati/, scansioni/, quiz_out/): elenco senza --applica, poi spostamento
    old = d / "07_VECCHIO"
    for f in ("domande.ods", "quiz_stampa.pdf", "quiz_out/quiz_AB12.pdf", "quiz_out/quiz_chiavi.json", "quiz_out/risposte_studenti.ods",
              "quiz_out/letture/letture.json", "scansioni/Rossi_Fittizio.pdf", "risultati/statistiche_classe.csv", "risultati/quiz_risultati.ods", "progetto_stato.txt"):
        (old / f).parent.mkdir(parents=True, exist_ok=True); (old / f).write_text("x")
    (old / "progetto.json").write_text(json.dumps({"tipo": "quiz", "nome": "VECCHIO"}))
    assert len(cartelle.migra(old)) == 10 and (old / "quiz_out").exists()
    conflitto = old / "statistiche/statistiche_classe.csv"
    conflitto.parent.mkdir()
    conflitto.write_text("già presente")
    (old / ".gitignore").write_text("dati_privati/\n")
    r = py(S / "cartelle.py", "migra", old, "--applica", ok=False)
    assert r.returncode and (old / "domande.ods").exists() and (old / "scansioni/Rossi_Fittizio.pdf").exists()
    conflitto.unlink()
    cartelle.migra(old, applica=True)
    assert (old / ".gitignore").read_text() == "dati_privati/\nconsegne/\ncorrezioni/\n"
    assert cartelle.verifica(old) == [] and (old / "correzioni/letture/letture.json").exists() and (old / "statistiche/statistiche_classe.csv").exists() \
        and (old / "consegne/Rossi_Fittizio.pdf").exists() and not (old / "quiz_out").exists(), cartelle.verifica(old)
    assert cartelle.migra(old, applica=True) == []
    assert (old / ".gitignore").read_text().count("correzioni/") == 1
print("ok")
