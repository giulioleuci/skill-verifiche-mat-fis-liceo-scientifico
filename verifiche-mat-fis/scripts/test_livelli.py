"""Check di registro_evidenze.py sui livelli: python scripts/test_livelli.py"""
import json, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cartelle

R = Path(__file__).with_name("registro_evidenze.py")
run = lambda *a: subprocess.run([sys.executable, str(R), *a], capture_output=True, text=True)

DESCR = ["Calcola la velocità finale con l'unità", "Scrive la legge di conservazione adatta", "Ricava la tensione del filo in lettere",
         "Spiega perché il moto è uniforme", "Traccia il grafico dello spazio nel tempo", "Imposta il sistema delle due equazioni",
         "Sceglie il sistema di riferimento", "Verifica il risultato con un secondo metodo"]


def ev(i, es, mx, liv):
    return {"ID evidenza": f"E{i:02d}", "Esercizio": es, "Punto/gruppo": "intero", "Indicatore": "SVI",
            "Sigla argomento": "retta_analitica", "Max": mx, "Descrizione evidenza": DESCR[i % len(DESCR)], "Nome completo argomento": "Retta", "Livello": liv, "Minimo": "sì"}

# classe medio: L1 200 (solo 1A, ammesso), L2 650 (2A 250 = 38%), L3 150 (3A 60 = 40%)
base = [ev(1, 1, 120, "1A"), ev(2, 1, 250, "2A"), ev(3, 1, 400, "2"), ev(4, 2, 80, "1A"), ev(5, 2, 60, "3A"), ev(6, 2, 90, "3")]
with tempfile.TemporaryDirectory() as d:
    d = cartelle.nuova(d, "livelli", "prova")
    def scrivi(nome, rows):
        (d / f"registri/evidenze_{nome}.json").write_text(json.dumps(rows))
    def prova(nome, rows, classe="medio", *extra):
        scrivi(nome.upper(), rows)
        return run("write", str(d), nome.upper(), "--classe", classe, *extra)
    r = prova("ok", base); assert r.returncode == 0, r.stderr
    c = run("check", str(d), "OK", "--classe", "medio"); assert c.returncode == 0 and "L1=20%" in c.stdout, c
    import shutil
    altra = cartelle.nuova(d.parent, "altra", "prova")
    shutil.copy(d / "registri/registro_OK.ods", altra / "registri/registro_A.ods")
    c = run("check", str(altra), "A", "--classe", "medio"); assert c.returncode == 0 and "REGOLA-ARG-02" in c.stdout and d.name in c.stdout, c
    shutil.rmtree(altra)
    quiz = cartelle.nuova(d.parent, "ingresso", "quiz")  # accanto a un quiz (senza brief) il check non si ferma
    import brief
    brief.nuova(d); brief.imposta(d, {"anno_classe": "3"})
    c = run("check", str(d), "OK", "--classe", "medio"); assert c.returncode == 0, c
    shutil.rmtree(quiz); (d / "controlli/brief.ods").unlink()
    import tabelle
    intestazione = tabelle.apri(d / "registri/registro_OK.ods").attivo.intestazione()
    assert intestazione[:2] == ["ID evidenza", "Descrizione evidenza"], intestazione
    i = intestazione.index("Esercizio"); assert intestazione[i:i + 5] == ["Esercizio", "Indicatore", "Sigla argomento", "Max", "Sigla prerequisito"], intestazione
    # sigla prerequisito: facoltativa, sigla delle schede o «matematica», diversa dalla sigla argomento; si rilegge dal foglio
    import registro_evidenze
    r = prova("pre", [{**base[0], "Sigla prerequisito": "eq_2grado"}, {**base[1], "Sigla prerequisito": "matematica"}, *base[2:]]); assert r.returncode == 0, r.stderr
    assert [x["Sigla prerequisito"] for x in registro_evidenze.read(d / "registri/registro_PRE.ods")][:3] == ["eq_2grado", "matematica", ""]
    for nome, sigla in (("p1", "inesistente"), ("p2", "retta_analitica")):
        r = prova(nome, [{**base[0], "Sigla prerequisito": sigla}, *base[1:]]); assert r.returncode == 1 and "Sigla prerequisito" in r.stderr, r
    # esercizio 2 con livello 3 ma senza 3A
    r = prova("e", base[:4] + [ev(5, 2, 150, "3")]); assert r.returncode == 0 and "livello 3 senza evidenza 3A" in r.stdout, r
    # esercizio 1 con 2A ma senza evidenza 2 non di accesso
    r = prova("n", [ev(1, 1, 120, "1A"), ev(2, 1, 650, "2A")] + base[3:]); assert r.returncode == 0 and "livello 2 senza evidenza 2 non" in r.stdout, r
    # L1 oltre 25%
    r = prova("l1", [ev(1, 1, 220, "1A"), ev(2, 1, 250, "2A"), ev(3, 1, 300, "2")] + base[3:]); assert r.returncode == 0 and "L1 deve valere" in r.stdout, r
    # 2A < 30% di L2: 100 su 650
    r = prova("acc", [ev(1, 1, 120, "1A"), ev(2, 1, 100, "2A"), ev(3, 1, 550, "2")] + base[3:]); assert r.returncode == 0 and "2A devono valere" in r.stdout, r
    # 3A < 30% di L3: 30 su 150
    r = prova("a3", base[:4] + [ev(5, 2, 30, "3A"), ev(6, 2, 120, "3")]); assert r.returncode == 0 and "3A devono valere" in r.stdout, r
    # griglie d'esame: quote per indicatore (fisica 25/30/25/20%, tolleranza 2,5 punti)
    def es(i, ind, mx, liv):
        return {**ev(i, 1, mx, liv), "Indicatore": ind}
    fis = [es(1, "ANA", 250, "1A"), es(2, "SVI", 300, "2A"), es(3, "DAT", 250, "2"), es(4, "ARG", 80, "3A"), es(5, "ARG", 120, "3")]
    r = prova("f", fis, "medio", "--griglia", "fisica"); assert r.returncode == 0, r.stderr
    assert run("check", str(d), "F", "--classe", "medio").returncode == 0  # rilevata da DAT
    bad = [es(1, "ANA", 300, "1A"), es(2, "SVI", 250, "2A"), es(3, "DAT", 250, "2"), es(4, "ARG", 80, "3A"), es(5, "ARG", 120, "3")]
    assert "ANA vale 300 su 1000" in prova("b", bad, "medio", "--griglia", "mista").stderr
    # totale libero: 420 punti, quote entro la tolleranza (ANA 110/420 = 26,2%) e fuori (120/420 = 28,6%)
    libera = lambda ana, svi: [es(1, "ANA", ana, "1A"), es(2, "SVI", svi, "2A"), es(3, "DAT", 100, "2"), es(4, "ARG", 30, "3A"), es(5, "ARG", 50, "3")]
    r = prova("t420", libera(110, 130), "medio", "--griglia", "fisica"); assert r.returncode == 0, r.stderr
    c = run("check", str(d), "T420", "--classe", "medio"); assert "totale Max=420" in c.stdout, c
    assert "ANA vale 120 su 420" in prova("f420", libera(120, 120), "medio", "--griglia", "fisica").stderr
    assert "ammessi" in prova("g", fis, "medio", "--griglia", "matematica").stderr
    # evidenza complessiva: TRASVERSALE solo con Esercizio "Intero elaborato" e nome riservato
    tr = {**ev(7, "Intero elaborato", 50, "2A"), "Punto/gruppo": "Intero elaborato", "Indicatore": "COM",
          "Sigla argomento": "TRASVERSALE", "Nome completo argomento": "Competenze trasversali"}
    glob = [ev(1, 1, 120, "1A"), ev(2, 1, 250, "2A"), ev(3, 1, 350, "2"), ev(4, 2, 80, "1A"), ev(5, 2, 60, "3A"), ev(6, 2, 90, "3"), {**tr, "ID evidenza": "E07"}]
    r = prova("t", glob); assert r.returncode == 0, r.stderr
    assert "riservata" in prova("t2", glob[:6] + [{**tr, "Esercizio": 2}]).stderr
    assert "TRASVERSALE" in prova("t3", glob[:6] + [{**tr, "Nome completo argomento": "Altro"}]).stderr
    assert cartelle.verifica(d) == [] or all("non registrata" in e for e in cartelle.verifica(d))  # nomi registro_<ID>.ods secondo lo schema
print("ok")

# griglia del laboratorio: cinque voci DOC/ANL/RAP/ARG/COM, rilevata dagli indicatori (REGOLA-LAB-01)
import registro_evidenze as _re
_nomi = cartelle.argomenti({})
_lab = [{"ID evidenza": f"E0{i}", "Esercizio": 1, "Punto/gruppo": "intero", "Indicatore": ind, "Sigla argomento": "lab1_relazione", "Max": mx,
         "Descrizione evidenza": f"Scrive la parte {i} della relazione", "Nome completo argomento": _nomi["lab1_relazione"], "Livello": "1"}
        for i, (ind, mx) in enumerate([("DOC", 200), ("ANL", 300), ("RAP", 200), ("ARG", 200), ("COM", 100)], 1)]
assert len(_re.validate(_lab)) == 5 and _re.GRIGLIE["laboratorio"] == {"DOC": 20, "ANL": 30, "RAP": 20, "ARG": 20, "COM": 10}
try:
    _re.validate([{**_lab[0], "Max": 150}, {**_lab[1], "Max": 350}, *_lab[2:]])
    raise AssertionError("quote diverse da 20/30%")
except ValueError as e:
    assert "DOC vale 150 su 1000" in str(e), e
print("laboratorio ok")
