"""Recupero per gruppi: scelta delle prove, foglio ODS, gruppi REC<n>, durata, esercizi comuni, nessun registro, esiti. python scripts/test_recupero.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import brief
import cartelle
import compila
import progetto
import prova_lint
import recupero
import tabelle

R1, R2 = "REC1_RETTA_ANALITICA_CIRCONFERENZA_ANALITICA", "REC2_RETTA_ANALITICA"
assert recupero.id_versione(4, ["a", "b", "c", "d", "e"]) == "REC4_A_B_C_D_E"
tante = [f"argomento_molto_lungo_numero_{i}" for i in range(30)]  # nessun limite agli argomenti: tutti nel nome, che resta un nome di file valido
assert recupero.id_versione(1, tante).count("_ARG") == 30 and len(recupero.id_versione(1, tante)) <= 200
assert [recupero.proposta(n, 15) for n in (1, 2, 3, 5, 8, 20)] == [(60, 2), (90, 2), (120, 2), (90, 1), (150, 1), (360, 1)]
assert all(n * e * 15 <= d * (100 - m) / 100 for m in (10, 15, 20) for n in range(1, 41) for d, e in [recupero.proposta(n, m)])  # sempre accettata da tempi.verifica

TESTA = "| " + " | ".join(["ID", "Consegna", "Obiettivo", "Sigla", "Livello", "Minimo", "Dipendenze", "Figura", "Supporti", "Comprensione", "Svolgimento", "Controllo"]) + " |\n|" + "---|" * 12 + "\n"
riga = lambda i, testo, sigla: f"| {i} | {testo} | Obiettivo | {sigla} | 1 | no | — | — | — | 1 | 5 | — |"


def scaletta_rec(c, v, durata, righe):
    tot = 6 * sum("| 5 |" in r for r in righe)  # una riga introduttiva non ha tempi
    cartelle.percorso(c, "scaletta", v).write_text(f"# {v}\n\n" + TESTA + "\n".join(righe) + f"\n\nStima {tot} min. Disponibili {durata} min. Margine {durata - tot} min.\n", encoding="utf-8")


def scrivi_tabella(f, sigle):
    f.write_text(";".join(sigle) + "\n" + ";".join(["✗", "◐"] * (len(sigle) // 2)) + "\n", encoding="utf-8")
    return str(f)


def recupero_tex(modello, righe):
    """Il modello con titolo e griglia di un recupero."""
    inizio, fine = modello.replace("\\begin{document}\n", "\\begin{document}\n\\titolorecupero\n", 1).rsplit("\\grigliacompetenze", 1)
    return inizio + "\\grigliarecupero{" + "".join(righe) + "}" + fine


with tempfile.TemporaryDirectory() as t:
    # prove di origine: scaletta, registro con una sigla non più nelle schede, quiz; un recupero già fatto non si propone
    reg = lambda righe: tabelle.Libro([tabelle.Foglio("Registro", [["ID evidenza", "Sigla argomento", "Nome completo argomento"], *righe])])
    p1, p2, p3 = (cartelle.nuova(t, n, k) for n, k in (("rette", "prova"), ("cerchi", "prova"), ("quiz", "quiz")))
    scaletta_rec(p1, "A", 60, [riga("1", "Scrivi la retta.", "retta_analitica")])
    reg([["E01", "circonferenza_analitica", "Circonferenza"], ["E02", "sigla_vecchia", "Nome vecchio"], ["E03", "TRASVERSALE", "Competenze trasversali"]]).salva(p2 / "registri/registro_A.ods")
    tabelle.Libro([tabelle.Foglio("D01", [["Testo della domanda", "Risposta corretta", "Alternativa 1", "Argomento", "Indicatore"], ["Quanto?", "1", "2", "retta_analitica", "ANA"]])]).salva(p3 / "domande/domande.ods")
    fatto = cartelle.nuova(t, "vecchio recupero", "prova")
    progetto.versione(fatto, "REC1_RETTA_ANALITICA", 60, "Palatino", metadati={"finalita": "recupero"})
    scaletta_rec(fatto, "REC1_RETTA_ANALITICA", 60, [riga("1", "Scrivi la retta.", "retta_analitica")])
    c = cartelle.nuova(t, "recupero", "prova")
    r = subprocess.run([sys.executable, recupero.__file__, "nuovo", c], capture_output=True, text=True)
    assert r.returncode == brief.PENDENTE and [x["prova"] for x in json.loads(r.stdout)["prove"]] == [p1.name, p2.name, p3.name], r
    assert json.loads(r.stdout)["prove"][1]["argomenti"]["sigla_vecchia"] == "Nome vecchio" and not (c / "controlli/gruppi_recupero.ods").exists()
    for voci in (["99_ASSENTE"], ["non_esiste"]):
        try:
            recupero.nuovo(c, voci)
            raise AssertionError(voci)
        except (ValueError, SystemExit):
            pass
    ws_path = recupero.nuovo(c, [p1.name, p2.name, p3.name])
    ws = tabelle.apri(ws_path).attivo
    assert ws.righe[0] == ["Codice", "retta_analitica", "circonferenza_analitica", "sigla_vecchia"], ws.righe[0]
    assert ws.righe[2][1:] == [f"{p1.name}, {p3.name}", p2.name, p2.name] and [ws.valore(i, 1) for i in (3, 4, 33)] == [None, "S01", "S30"]
    try:
        recupero.gruppi(c)
        raise AssertionError("foglio senza crocette")
    except ValueError:
        pass
    assert (ws_path.parent / ".gitignore").read_text() == "*_recupero.ods\n", "righe per alunno fuori dal repository"
    libro = tabelle.apri(ws_path)
    ws = libro.attivo
    ws.righe[:] = [["Codice", "retta_analitica", "circonferenza_analitica"], ["S01", "x", "x"], ["S02", "x", "x"], ["S03", "x", None], ["S04", None, None]]
    ws.imposta(2, 2, "forse")
    libro.salva(ws_path)
    try:
        recupero.gruppi(c)
        raise AssertionError("cella diversa da x")
    except ValueError as e:
        assert "B2" in str(e), e
    ws.imposta(2, 2, "X")
    libro.salva(ws_path)
    g = recupero.gruppi(c)
    assert [(x["versione"], x["sigle"], x["alunni"]) for x in g] == [(R1, ["retta_analitica", "circonferenza_analitica"], 2), (R2, ["retta_analitica"], 1)], g
    assert g[0]["comuni"] == ["retta_analitica"] and g[1]["comuni"] == ["retta_analitica"] and g[1]["durata_proposta"] == 60
    assert "S0" not in (ws_path.parent / "gruppi_recupero.json").read_text(encoding="utf-8"), "nessun codice nel JSON"
    for v, d in ((R1, 90), (R2, 60)):
        progetto.versione(c, v, d, "Palatino", metadati={"finalita": "recupero"})
    assert recupero.verifica(c) == [], recupero.verifica(c)
    scaletta_rec(c, R1, 90, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $C$ e $D$.", "retta_analitica"), riga("2a", "Calcola la distanza di $P$ da $r$.", "circonferenza_analitica"), riga("2b", "Calcola la distanza di $Q$ da $s$.", "circonferenza_analitica")])
    scaletta_rec(c, R2, 60, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $C$ e $D$.", "retta_analitica")])
    assert [x for x in recupero.verifica(c) if x["severita"] == "errore"] == [], recupero.verifica(c)
    brief.nuova(c)
    brief.imposta(c, {"livello_classe": "medio"})  # col livello noto entrano anche i problemi di tempi.py
    assert [x for x in recupero.verifica(c) if x["severita"] == "errore"] == [], recupero.verifica(c)
    scaletta_rec(c, R2, 60, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $E$ e $F$.", "retta_analitica")])
    assert {x["regola"] for x in recupero.verifica(c) if x["severita"] == "errore"} == {"REGOLA-REC-03"}, "esercizi comuni diversi"
    scaletta_rec(c, R2, 60, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $C$ e $D$.", "retta_analitica"), riga("2a", "Calcola la distanza.", "circonferenza_analitica")])
    assert any("fuori dal gruppo" in x["messaggio"] for x in recupero.verifica(c)), "argomenti estranei al gruppo"
    scaletta_rec(c, R2, 60, [riga("1a", "Scrivi la retta per $A$ e $B$.", "retta_analitica"), riga("1b", "Scrivi la retta per $C$ e $D$.", "retta_analitica")])
    cartelle.percorso(c, "registro", R1).write_bytes(b"x")
    assert ("REGOLA-REC-04", "errore") in {(x["regola"], x["severita"]) for x in recupero.verifica(c)}
    cartelle.percorso(c, "registro", R1).unlink()
    # esiti anonimi per argomento
    e = tabelle.Libro()
    e.crea("Esiti", [["Codice", "Argomento", "Esito"], ["S01", "retta_analitica", "R"], ["S02", "retta_analitica", "PR"], ["S03", "retta_analitica", "NR"], ["S01", "circonferenza_analitica", "R"]])
    e.salva(ws_path.parent / "esiti_recupero.ods")
    r = recupero.esiti(c).read_text(encoding="utf-8")
    assert "| retta_analitica | 1 | 1 | 1 | 3 |" in r and "S0" not in r and "retta_analitica" in r.split("da riproporre):")[1], r
    assert cartelle.verifica(c) == [], cartelle.verifica(c)

# tabella del docente: argomenti in colonna, un alunno per riga, solo simboli
INCOLLATA = """Formule goniometriche    Equazioni e disequazioni goniometriche
✓    ✓
✗    ✗
✓    ✗
✗    ✗
✓    ✓
✓    ✗
✓    ✗
✗    ✓
✓    ✓
✓    ✗
✓    ✗
Legenda:    ✓    Acquisito        ✗    Da recuperare
"""
EQ = "equazioni_e_disequazioni_goniometriche"
with tempfile.TemporaryDirectory() as t:
    da_testo = lambda c, testo: subprocess.run([sys.executable, recupero.__file__, "tabella", c, "-"], input=testo, capture_output=True, text=True)
    c = cartelle.nuova(t, "recupero goniometria", "prova")
    recupero.nuovo(c, ["gon_formule"])  # foglio già pronto ma senza crocette: la tabella lo sostituisce
    r = da_testo(c, INCOLLATA)
    g = json.loads(r.stdout)
    assert [(x["versione"], x["sigle"], x["alunni"]) for x in g] == [
        (f"REC1_{EQ.upper()}", [EQ], 5), (f"REC2_GON_FORMULE_{EQ.upper()}", ["gon_formule", EQ], 2), ("REC3_GON_FORMULE", ["gon_formule"], 1)], r
    assert g[1]["argomenti"] == ["Formule goniometriche", "Equazioni e disequazioni goniometriche"]
    r = da_testo(c, INCOLLATA)
    assert r.returncode and "ha già delle crocette" in r.stderr, r
    # tutta la legenda: si recuperano solo ✗ e ◐, equivalenti fra loro; da CSV (nomi con la virgola) e da ODS
    simboli = ["✓", "✓R", "◐", "✗", "–", "✗NR", "✗NM"]
    f = Path(t) / "t.csv"
    f.write_text("\ufeffLavoro, energia;Formule goniometriche\n" + "".join(f"{x};✓\n" for x in simboli), encoding="utf-8")
    o = Path(t) / "t.ods"
    tabelle.Libro([tabelle.Foglio("T", [["Lavoro, energia", "Formule goniometriche"], *([x, "✓"] for x in simboli)])]).salva(o)
    for n, origine in enumerate((f, o)):
        d = cartelle.nuova(t, f"simboli {n}", "prova")
        assert [(x["sigle"], x["alunni"]) for x in recupero.tabella(d, str(origine))] == [(["lavoro_energia"], 2)]
    # un nome non passa e non viene ripetuto; celle vuote e nomi ambigui fermano lo script
    d = cartelle.nuova(t, "errori", "prova")
    for testo, atteso in (("Alunno\tRetta\nRossi Fittizio\t✗\n", "mai nomi"), ("Retta\tCirconferenza\n✗\t\n", "cella 2"), ("Parabola\n✗\n", "scrivi la sigla"), ("✗\n✓\n", "prima riga")):
        r = da_testo(d, testo)
        assert r.returncode and atteso in r.stderr and "Fittizio" not in r.stderr + r.stdout and not (d / "controlli/gruppi_recupero.ods").exists(), r
    # titolo, e in griglia gli argomenti della scaletta col nome esteso: controllati prima di ogni compilazione
    v = f"REC2_GON_FORMULE_{EQ.upper()}"
    progetto.versione(c, v, 60, "Palatino", metadati={"finalita": "recupero"})
    scaletta_rec(c, v, 60, [riga("1", "Calcola $\\cos 2x$.", "gon_formule"), riga("2", "Data la funzione $f$.", "gon_grafici").replace("| 1 | 5 | — |", "| — | — | — |"), riga("2a", "Risolvi l'equazione.", EQ)])
    modello = (Path(recupero.__file__).parents[1] / "assets/modello_verifica.tex").read_text(encoding="utf-8")
    tex = cartelle.percorso(c, "prova", v)
    righe = ["\\linearecupero{Formule goniometriche}", "\\linearecupero{Equazioni e disequazioni goniometriche}"]
    for sbagliato in (modello, recupero_tex(modello, righe[:1]), recupero_tex(modello, righe + ["\\linearecupero{Altro}"]), recupero_tex(modello, righe).replace("{document}\n\\titolorecupero", "{document}")):
        tex.write_text(sbagliato, encoding="utf-8")
        errori = prova_lint.lint(c, v)[1]
        assert [x["regola"] for x in errori] == ["REGOLA-REC-05"] and "".join(righe) in errori[0]["correzione"], errori
    tex.write_text(recupero_tex(modello, righe), encoding="utf-8")
    assert prova_lint.lint(c, v)[1] == []
    progetto.approva(c, v, "scaletta", conferma="ok (test)")
    progetto.traccia(c, v)
    compila.compila(c, v, ("prova",))
    testo = (c / f"controlli/testo_{v}.txt").read_text(encoding="utf-8")
    assert "Prova di recupero" in testo and testo.count("Formule goniometriche") == 1 and v not in testo, testo  # argomenti solo in griglia
    assert cartelle.verifica(c) == [], cartelle.verifica(c)
    # dodici argomenti in una sola prova: gruppi, controlli e compilazione senza limiti
    c = cartelle.nuova(t, "dodici", "prova")
    tutte = list(cartelle.argomenti({}))[:12]
    g, = recupero.tabella(c, scrivi_tabella(Path(t) / "dodici.csv", tutte))
    v = g["versione"]
    assert g["sigle"] == tutte and len(g["argomenti"]) == 12 and (g["durata_proposta"], g["esercizi_per_argomento"]) == (240, 1), g
    progetto.versione(c, v, 240, "Palatino", metadati={"finalita": "recupero"})
    brief.nuova(c); brief.imposta(c, {"livello_classe": "medio"})
    scaletta_rec(c, v, 240, [riga(str(i), f"Esercizio {i}.", s) for i, s in enumerate(tutte, 1)])
    errori = [x for x in recupero.verifica(c) if x["severita"] == "errore"]
    assert errori == [], errori
    cartelle.percorso(c, "prova", v).write_text(recupero_tex(modello, prova_lint.righe_recupero(c, v)), encoding="utf-8")
    progetto.approva(c, v, "scaletta", conferma="ok (test)")
    progetto.traccia(c, v)
    compila.compila(c, v, ("prova",))
    testo = " ".join((c / f"controlli/testo_{v}.txt").read_text(encoding="utf-8").split())
    assert g["argomenti"][0] in testo and g["argomenti"][-1] in testo, testo
    assert cartelle.verifica(c) == [], cartelle.verifica(c)
print("ok")
