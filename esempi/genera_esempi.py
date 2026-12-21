#!/usr/bin/env python3
"""Rigenera tutti gli esempi della skill eseguendo gli script reali (registro, progetto, fascicolo, importazione dei punteggi,
quiz) e compilando i sorgenti LaTeX. Da lanciare dalla radice del repository dopo ogni modifica alla skill:

    python3 esempi/genera_esempi.py

I sorgenti scritti a mano (testi delle prove, evidenze, correttori, dati degli alunni fittizi) restano nelle
cartelle; i file generati (registri, PDF, fogli ODS, scansioni simulate, esiti dei controlli) si riscrivono.
Se cambiano template, comandi o formati della skill, aggiorna prima i sorgenti dell'esempio interessato e README.md.
Richiede: odfpy, openpyxl, opencv-python-headless, numpy, Pillow, sympy, pdflatex, latexmk, pdftoppm, pdfinfo, pdftotext, Inkscape.
Per il PDF adattato servono anche XeLaTeX e OpenDyslexic."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI / "generatori"))
from comune import COMMENTO, PY, RADICE, SCRIPTS, SKILL, prepara, scaletta, script, verifica  # noqa: E402
import recupero_blocchi  # noqa: E402

E1, E2, E3, E4 = (RADICE / n for n in ("01_VERIFICA_RETTE", "02_RECUPERO_RETTE", "03_VERIFICA_FISICA_URTI", "04_LABORATORIO_PENDOLO"))


def run(*a, cwd=None, out=None, ok=(0,)):
    r = subprocess.run([str(x) for x in a], cwd=cwd, capture_output=True, text=True)
    if r.returncode not in ok:
        sys.exit(f"ERRORE: {' '.join(map(str, a))}\n{r.stdout[-800:]}{r.stderr[-1500:]}")
    if out:
        Path(out).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def compila(tex):
    """Due passate di pdflatex; pulizia dei file ausiliari."""
    tex = Path(tex)
    for _ in range(2):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=tex.parent, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"ERRORE LaTeX in {tex}\n{r.stdout[-1500:]}")
    for e in ("aux", "log", "out", "toc"):
        tex.with_suffix(f".{e}").unlink(missing_ok=True)


def registro(*args, out=None):
    return script("registro_evidenze.py", *args, out=out)


def progetto(*args, out=None, ok=(0,)):
    if args[0] == "approva" and "--delega" not in args:  # il docente (simulato) conferma a parole la revisione
        args += ("--conferma", "Approvata dal docente (esempio)")
    return script("progetto.py", *args, out=out, ok=ok)


def versione(c, v, durata=100, font="Palatino", riferimento=None, fase="nuova"):
    """Registra la versione in progetto.json (una volta: se c'e' gia' non tocca fase e approvazioni)."""
    if v not in json.loads((c / "progetto.json").read_text(encoding="utf-8")).get("versioni", {}):
        progetto("versione", c, v, "--durata", durata, "--font", font, "--fase", fase, *(["--base", riferimento] if riferimento else []))


def nota(ods):
    """Modifica del docente: nota utente su E05 (in un file ODS, come farebbe il docente in LibreOffice)."""
    import tabelle
    wb = tabelle.apri(ods); ws = wb.attivo
    col = {v: i for i, v in enumerate(ws.righe[0], 1)}
    for riga in range(2, ws.max_row + 1):
        if ws.valore(riga, 1) == "E05":
            ws.imposta(riga, col["Note utente"], "Ammesso anche il risultato approssimato 5,06 se compare la forma esatta.")
    wb.salva(ods)


def soluzione(c, sorgente, *opzioni):
    dati = json.loads((c / "progetto.json").read_text(encoding="utf-8"))
    contenuto = json.loads((QUI / "generatori" / sorgente).read_text(encoding="utf-8"))
    revisione = json.loads((c / "approvazioni.json").read_text(encoding="utf-8"))["A"]["registro"]["revisione"]
    (c / "correttori/soluzione_A.json").write_text(
        json.dumps({"revisione_registro": revisione, **contenuto}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    script("compila.py", "correttore", c, "A", "--classe", "medio", *opzioni)


def scalette_rette():
    for v in ("A", "B", "A_TEMPO", "A_DSA"):
        ridotta = v in ("A_TEMPO", "A_DSA")
        testo = (E1 / f"prove/prova_{v}.tex").read_text().split(r"\begin{questions}")[1].split(r"\end{questions}")[0]
        consegne = re.findall(r"^\\(?:question|part) (.*)", testo, re.M)
        tempi = [(2, 2, 4, 1, 2, 1), (1, 3, 8, 1, 3, 2), (1, 2, 4, 0, 2, 1),
                 (2, 3, 5, 0, 3, 2), (2, 3, 6, 1, 3, 2), (3, 4, 9, 0, 5, 2)]
        if ridotta:
            tempi = [(2, 1, 4, 1, 2, 1), (1, 2, 5, 0, 2, 1), (1, 2, 4, 0, 2, 1),
                     (2, 3, 5, 0, 3, 2), (2, 3, 6, 1, 3, 2), (2, 3, 8, 0, 3, 2)]
        if v == "B":
            tempi[1] = (1, 3, 9, 1, 3, 2)
        note = ("Retta nel piano e fasci già svolti. La piantina mostra solo i dati. b e c possono riusare AB. "
                "Nessun risultato fornito. Argomenti retta_analitica, distanza_punto_retta, fasci_rette. ")
        note += ("Da A. Formulario confermato per distanze, punto medio, parallelismo, perpendicolarità e fascio. "
                 "Restano applicazioni e discussione. Omessi secondo metodo in 1b e giustificazione finale in 4. "
                 "Vedi registri/derivazioni_A_TEMPO.json." if ridotta else "Nessun supporto aggiuntivo.")
        if v == "B":
            note += " Versione parallela. Sequenza riconoscibile, esclusa per assenti."
        punti = [("1", 2, consegne[0], None)]
        punti.extend(zip(("1a", "1b", "1c", "2", "3", "4"), (1, 2, 2, 2, 2, 3), consegne[1:], tempi, strict=True))
        if v == "A_DSA":
            note += " Testo e supporti della ridotta, font OpenDyslexic. Tempo pieno."
        stima = scaletta(E1, v, 85 if v == "A_TEMPO" else 100, punti, note, sigle={"1": "retta_analitica", "1b": "distanza_punto_retta", "4": "fasci_rette"})
        if v == "A":
            # Riletta l'intera prova, cambia solo 3: seconda dimostrazione con il punto medio.
            nuova = [*tempi[:4], (2, 5, 10, 1, 6, 3), tempi[5]]
            estesa = sum(map(sum, nuova))
            (E1 / "controlli/tempi.md").write_text(
                f"Testo A invariato. Stima {stima} min. Con 100 o 110 min il margine è "
                f"{100-stima} o {110-stima} min.\n\n"
                "Proposta per 3. Dimostra anche con punto medio e perpendicolare che il luogo è lo stesso. "
                "Riletti tutti i punti, invariati dati, supporti e dipendenze. Scelta dei due metodi, "
                "confronto delle equazioni e giustificazione richiedono 2+5+10+1+6+3 min. "
                f"Stima {estesa} min su 100. Sforamento {estesa-100} min. "
                "Mantenere la sola dimostrazione originale.\n")
        if v == "B":
            (E1 / "controlli/rivedi_B.md").write_text(
                f"# rivedi-prova · B · proposta senza scrittura sul TeX\n\nPrima, quesito 3. {consegne[5]}\n\n"
                "Dopo. Verifica prima se (1,0) è equidistante da P e Q. Ricava poi il luogo dei punti equidistanti.\n\n"
                "Nessuna dipendenza o figura. Verifica con distanze al quadrato in verifica_calcoli.py. "
                "Rivedere E12–E14, soluzione e copertura. Nessuna derivata di B. "
                "Tutti gli altri punti invariati dopo rilettura. Il punto 3 richiede 2+3+5+0+3+2 min. "
                f"Totale ristimato {sum(map(sum, tempi[:4])) + 15 + sum(tempi[-1])} min (prima {stima}). "
                "Attendere conferma della nuova scaletta.\n", encoding="utf-8")

    progetto("stato", E1, out=E1 / "controlli/stato_prima.txt")
    progetto("approva", E1, "A", "scaletta")
    versione(E1, "ASS", riferimento="A")
    domande = [
        ("1", 2, "Due antenne $P(0,5)$ e $Q(6,-1)$ emettono insieme segnali alla stessa velocità. "
         "La stazione in $(1,0)$ li riceve insieme? Descrivi con un'equazione tutte le posizioni adatte.", (2, 4, 6, 1, 3, 2)),
        ("2", 2, "Una striscia di terreno ha un bordo per $A(-1,-2)$ e $B(5,2)$ e l'altro parallelo per $D(9,0)$. "
         "Il vertice $C$ sul secondo bordo ha ascissa 3.", None),
        ("2a", 1, "Per tracciare il primo bordo servono la sua equazione e la lunghezza di $AB$. Ricavale.", (2, 2, 4, 1, 2, 1)),
        ("2b", 2, "Ricostruisci la posizione di $C$ e determina la larghezza della striscia.", (1, 3, 6, 1, 2, 2)),
        ("2c", 2, "Il lotto triangolare $ABC$ supera 13 unità quadrate? Verifica con due metodi.", (1, 2, 5, 1, 2, 2)),
        ("3", 3, "Un dispositivo traccia le rette $k(2x-y-5)+(x+3y+1)=0$. Un tecnico sostiene che possa "
         "tracciare sia $2x-y-5=0$ sia una retta orizzontale. Valuta le due affermazioni. "
         "Dove si trova il perno comune? Come regoleresti $k$ per mirare a $(0,4)$?", (3, 4, 9, 0, 5, 2)),
        ("4", 2, "La guida $kx+(k-1)y+4=0$ deve formare un angolo retto con $2x+y-1=0$. "
         "Un operatore propone la posizione verticale. Trova la regolazione verticale, valuta la proposta "
         "e determina il valore corretto di $k$.", (2, 3, 5, 0, 3, 2))]
    note = """Assenti. Classe abituata a modelli geometrici. Nessun supporto. 2b usa il bordo di 2a, 2c usa C.
Confronto con A risolta in correttori/soluzione_A.json. Calcoli in calcoli/verifica_calcoli.py.
Autonomia invariata, scelta del metodo senza suggerimenti. Nessuna piantina da riconoscere.
- A3, asse e distanze. In 1 tradurre simultaneità in equidistanza e generalizzare il controllo puntuale.
- A1a, direzione e misura. In 2a scegliere come ricostruire il bordo dai due capisaldi.
- A1c e altezza di A1b. In 2b usare il punto sull'asse come dato, ricavare il vertice e scegliere la normale.
- A1b, area. In 2c decidere se la soglia è superata e controllare il prodotto base-altezza con il determinante.
- A4, fascio. In 3 distinguere direzione esclusa e raggiungibile, ricostruire il centro e imporre il passaggio.
- A2, parametro. In 4 confutare il caso singolare prima di usare le pendenze.
Stesse applicazioni, controllo indipendente e discussione dei casi limite. Carico simile, con una lettura in più."""
    scaletta(E1, "ASS", 100, domande, note, sigle={"1": "retta_analitica", "2": "distanza_punto_retta", "3": "retta_analitica", "4": "fasci_rette"})
    progetto("approva", E1, "ASS", "scaletta", "--delega", "Approva tu la scaletta per assenti, mi fido (esempio di delega)")
    assert "delega" in (E1 / "approvazioni.json").read_text(encoding="utf-8")
    base = (E1 / "prove/prova_A.tex").read_text()
    corpo = [r"\question " + domande[0][2], r"\question " + domande[1][2], r"\begin{parts}",
             *(r"\part " + p[2] for p in domande[2:5]), r"\end{parts}", *(r"\question " + p[2] for p in domande[5:])]
    (E1 / "prove/prova_ASS.tex").write_text(base.split(r"\question ")[0] + "\n".join(corpo)
                                           + "\n" + base[base.index(r"\end{questions}"):])
    progetto("traccia", E1, "A")
    progetto("traccia", E1, "ASS")
    progetto("approva", E1, "A_DSA", "scaletta")
    progetto("traccia", E1, "A_DSA")
    script("compila.py", "prova", E1, "ASS")
    if (shutil.which("xelatex") and shutil.which("fc-match")
            and run("fc-match", "-f", "%{family}", "OpenDyslexic").stdout.strip() == "OpenDyslexic"):
        script("compila.py", "prova", E1, "A_DSA", "--motore", "xelatex")
    else:
        print("PDF A_DSA non rigenerato. Servono XeLaTeX, fontconfig e OpenDyslexic.")


def controlla_livello(path):
    colonna = None
    punti = 0
    for riga in path.read_text().splitlines():
        if not riga.startswith("|"):
            colonna = None
            continue
        celle = [c.strip() for c in riga.strip("|").split("|")]
        if colonna is None:
            if "Livello" not in celle or sum("livello" in c.lower() for c in celle) != 1:
                raise ValueError(f"{path}: manca la colonna Livello univoca")
            colonna = celle.index("Livello")
        elif colonna >= len(celle):
            raise ValueError(f"{path}: riga incompleta in {riga}")
        elif not re.fullmatch(r":?-+:?", celle[colonna]):
            if celle[colonna] not in ("1", "2", "3"):
                raise ValueError(f"{path}: livello non valido in {riga}")
            punti += 1
    if not punti:
        raise ValueError(f"{path}: tabella dei livelli assente o vuota")


def es01():
    r, k = E1 / "registri", E1 / "controlli"
    for f in (*r.glob("*.xlsx"), *r.glob("*.ods")):
        f.unlink()
    for f in k.glob("*"):
        f.unlink()
    shutil.copy(r / "evidenze_A.json", r / "evidenze_A_FLAT.json")  # lo stesso contenuto in layout flat
    script("calcoli.py", "esegui", E1)  # calcoli/esito.txt e calcoli/risultati.json
    # brief: decisioni pendenti (exit 3), risposte del docente, nessuna decisione pendente
    progetto("brief", "nuova", E1)
    progetto("brief", "verifica", E1, out=k / "brief_pendenti.json", ok=(3,))
    progetto("brief", "imposta", E1, "livello_classe=medio", "programma_svolto=Retta nel piano e fasci", "durata_minuti=100", "argomenti=retta_analitica, distanza_punto_retta, fasci_rette",
             "struttura=Un problema in 4 punti e 3 punti singoli", "griglia=nessuna", "prove_adattate=si")
    progetto("brief", "verifica", E1, out=k / "brief_verifica.json")
    scalette_rette()
    progetto("scaletta", "verifica", E1, "A", out=k / "scaletta_verifica_A.json")
    progetto("scaletta", "scheletro", E1, "A")
    # versione A: prima revisione (A_REV1), poi modifica del docente (nota + massimi) con `update`
    registro("write", E1, "A_REV1", "--classe", "medio")
    shutil.copy(r / "registro_A_REV1.ods", r / "registro_A.ods")
    nota(r / "registro_A.ods")
    registro("update", E1, "A", "--classe", "medio", out=k / "update_A.txt")
    registro("write", E1, "B", "--classe", "medio")
    registro("write", E1, "A_TEMPO", "--classe", "medio")
    registro("write", E1, "A_FLAT", "--classe", "medio", "--layout", "flat")  # solo su richiesta del docente
    nota(r / "registro_A_FLAT.ods")
    for v in ("A", "B", "A_TEMPO", "A_FLAT"):
        registro("check", E1, v, "--classe", "medio", out=k / f"check_{v}.txt")
    # stato prima dell'approvazione, approvazioni nell'ordine versione di base -> parallele, stato finale
    for v in ("A", "B", "A_TEMPO"):
        for d in ("scaletta", "registro"):
            if d == "registro":
                progetto("traccia", E1, v)
            progetto("approva", E1, v, d, out=k / "approvazioni.txt" if (v, d) == ("A", "scaletta") else None)
    revisione = json.loads((E1 / "progetto.json").read_text())["tracce"]["B"]["scaletta"]["sha256"]
    proposta = k / "rivedi_B.md"
    proposta.write_text(proposta.read_text() + f"\nRevisione della scaletta B esaminata (SHA-256) `{revisione}`.\n")
    progetto("stato", E1, out=k / "stato.txt")
    progetto("confronta", E1, "A_REV1", "A", out=k / "confronta_A_REV1_A.txt")
    progetto("confronta", E1, "A", "A_TEMPO", out=k / "confronta_A_A_TEMPO.txt")  # legge registri/derivazioni_A_TEMPO.json
    progetto("confronta", E1, "A", "A_FLAT", out=k / "confronta_A_A_FLAT.txt")  # legge entrambi i layout
    soluzione(E1, "soluzione_rette.json", "--svolgimento")
    progetto("copertura", E1, "A", out=k / "copertura_A.txt")
    for v in ("A", "B", "A_TEMPO"):
        script("compila.py", "prova", E1, v)
    script("calcoli.py", "ricette", E1, "A")  # controlli/ricette_A.txt: ricetta per ogni argomento delle evidenze
    run(PY, QUI / "generatori/build_correzione.py")
    verifica(E1)


def es02():
    c = prepara("02_RECUPERO_RETTE", "prova")
    progetto("versione", c, "REC", "--durata", 50, "--font", "Palatino", "--finalita", "recupero")
    progetto("preferenze", c, "riprendi", "formato", "--da", E1, out=c / "controlli/preferenze.txt")
    progetto("preferenze", c, "riprendi", "formato", "--da", E1, "--applica")
    progetto("preferenze", c, "mostra", out=c / "controlli/scelte.txt")
    progetto("preferenze", c, "ripristina", "formato", "--applica")
    punti_prova = re.findall(r"^\\(?:question|part) (.*)", (c / "prove/prova_REC.tex").read_text(), re.M)
    scaletta(c, "REC", 50, zip(("1", "1a", "1b", "2", "3"), (1, 1, 1, 1, 1), punti_prova,
             (None, (2, 2, 4, 0, 2, 1), (1, 1, 3, 0, 1, 1), (2, 3, 5, 0, 3, 2), (1, 2, 4, 0, 2, 1))),
             "Obiettivi minimi, senza supporti. Griglia NR/PR/R.")
    progetto("approva", c, "REC", "scaletta")
    progetto("traccia", c, "REC")
    base = json.loads((E1 / "registri/evidenze_A.json").read_text())
    righe = []
    for i, (es, punto, j, azione) in enumerate([(1, "a", 1, "Ricava la retta AB"), (1, "b", 2, "Calcola AB"),
            (2, "intero", 1, "Ricava parallela e perpendicolare per P"), (3, "intero", 4, "Calcola la distanza di Q")], 1):
        righe.append({**base[j], "ID evidenza": f"E{i:02}", "Esercizio": es, "Punto/gruppo": punto,
                      "Descrizione evidenza": azione, "Max": 250, "Livello": "1"})
    (c / "registri/evidenze_REC.json").write_text(json.dumps(righe, ensure_ascii=False, indent=2))
    (c / "registri/registro_REC.ods").unlink(missing_ok=True)
    registro("write", c, "REC", "--classe", "medio")
    progetto("approva", c, "REC", "registro", "--classe", "medio")
    compila(c / "prove/prova_REC.tex")
    verifica(c)


def es03():
    c = prepara("03_VERIFICA_FISICA_URTI", "prova")
    versione(c, "A", 100, "Palatino")
    run("inkscape", "carrelli_A.svg", "--export-area-drawing", "--export-filename=carrelli_A.pdf",
        cwd=c / "calcoli/figure")
    script("calcoli.py", "esegui", c)
    (c / "registri/registro_A.ods").unlink(missing_ok=True)
    registro("write", c, "A", "--classe", "medio")
    registro("check", c, "A", "--classe", "medio", out=c / "controlli/check_A.txt")
    testi = re.findall(r"^\\question (.*)", (c / "prove/prova_A.tex").read_text(), re.M)
    scaletta(c, "A", 100, zip("123", (1, 2, 3), testi,
             ((3, 4, 9, 1, 5, 2), (3, 5, 12, 1, 6, 4), (4, 7, 11, 3, 8, 4))),
             "Urti. Schema dei due carrelli prima dell’impatto. 1. Solo g = 9,81 m/s² per il pendolo. "
             "Il valore è fornito, resta da scegliere in quale fase usarlo. Confermato per A.")
    progetto("approva", c, "A", "scaletta")
    progetto("traccia", c, "A")
    progetto("approva", c, "A", "registro", "--classe", "medio")
    soluzione(c, "soluzione_urti.json", "--livelli")
    script("compila.py", "prova", c, "A")
    script("calcoli.py", "costanti", out=c / "controlli/costanti.txt")  # fonte unica delle costanti
    verifica(c)


def es04():
    c = prepara("04_LABORATORIO_PENDOLO", "prova")
    versione(c, "A", 100, "Palatino")
    script("calcoli.py", "esegui", c)
    testo = (c / "prove/prova_A.tex").read_text().split(r"\begin{questions}")[1].split(r"\end{questions}")[0]
    intro, parti = testo.split(r"\begin{parts}")
    punti = [("1", 3, intro.splitlines()[1].removeprefix(r"\question "), None)]
    punti.extend(zip(("1a", "1b", "1c"), (1, 2, 3), re.findall(r"^\\part (.*)", parti, re.M),
                     ((4, 3, 0, 2, 8, 2), (3, 5, 14, 11, 6, 4), (2, 5, 8, 0, 12, 4)), strict=True))
    scaletta(c, "A", 100, punti, "Dati L in m 0,2 / 0,4 / 0,6 / 0,8 / 1. Tempi in s 9,0 / 12,6 / 15,6 / 18,0 / 20,1. Software di regressione.",
             sigle={"1": "lab1_pendolo_g"})
    progetto("approva", c, "A", "scaletta")
    progetto("traccia", c, "A")
    script("calcoli.py", "applica", c, "A"); script("calcoli.py", "lint", c, "A")
    compila(c / "prove/prova_A.tex"); compila(c / "correttori/correttore_A.tex")
    verifica(c)


def es_registro():
    """analisi-registro e recupero-personalizzato: CSV anonimo di 3A_MAT -> _registro/3A_MAT/ e una versione REC<n> per gruppo di argomenti in 16_RECUPERO_3A_MAT."""
    d = RADICE / "_registro/3A_MAT"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    shutil.copy(QUI / "generatori/testi_3A_MAT.json", d / "testi.json")  # testi scritti dall'LLM dal digest.json (qui scritti a mano)
    reg = lambda *a: script("registro_online.py", *a, "--radice", RADICE)
    reg("analizza", "3A_MAT", QUI / "generatori/registro_3A_MAT.csv", "--nome", "diseq_sistemi=Disequazioni e sistemi di disequazioni")
    reg("gruppi", "3A_MAT")
    reg("fonti", "3A_MAT")
    (d / ".gitignore").write_text(COMMENTO, encoding="utf-8")
    c = prepara("16_RECUPERO_3A_MAT", "prova", pulisci=("prove",))
    base = (E2 / "prove/prova_REC.tex").read_text(encoding="utf-8")
    testa, resto = base.split("\\begin{questions}")
    coda = resto.split("\\end{questions}")[1].split("\\grigliarecupero{")[0]
    for g in json.loads((d / "gruppi_recupero.json").read_text(encoding="utf-8")):
        v = g["versione"]
        blocchi = recupero_blocchi.esercizi(g["argomenti"])
        domande = "".join(f"\\question {e}\n" for _, es in blocchi for e in es)
        griglia = "".join(f"\\linearecupero{{{recupero_blocchi.BLOCCHI[a][0]}}}\n" for a, _ in blocchi)
        progetto("versione", c, v, "--durata", 90, "--font", "Palatino", "--finalita", "recupero")
        punti = [(i, 1, testo, recupero_blocchi.tempi(testo))
                 for i, testo in enumerate((t for _, es in blocchi for t in es), 1)]
        sigle = {str(i): recupero_blocchi.SIGLE[a] for i, (a, _) in enumerate(((a, t) for a, es in blocchi for t in es), 1)}
        scaletta(c, v, 90, punti, "Recupero dei minimi NR/PR/R. Nessun supporto.", sigle=sigle)
        progetto("approva", c, v, "scaletta")
        (c / f"prove/prova_{v}.tex").write_text(f"{testa}\\begin{{questions}}\n{domande}\\end{{questions}}{coda}\\grigliarecupero{{\n{griglia}}}\n\\end{{document}}\n", encoding="utf-8")
        progetto("traccia", c, v)
        compila(c / f"prove/prova_{v}.tex")
    script("calcoli.py", "esegui", c)
    verifica(c)


def es_rette_parametriche():
    import tabelle

    c = prepara("17_RETTE_PARAMETRICHE", "prova", pulisci=("scalette", "prove", "registri",
                                                        "correttori", "calcoli", "controlli"))
    metadati = c / "progetto.json"
    dati = json.loads(metadati.read_text(encoding="utf-8"))
    dati["versioni"] = {}
    metadati.write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    opzioni = ("--classe", "medio", "--griglia", "nessuna", "--senza-supporti")
    for v, variante in (("A", ()), ("B", ("--base", "A", "--seme", "12")),
                        ("A_TEMPO", ("--base", "A", "--ridotta"))):
        script("rette.py", "proponi", c, v, *opzioni, *variante)
        script("rette.py", "genera", c, v, ok=(1,))  # manca l'approvazione della scaletta
        progetto("approva", c, v, "scaletta")
        script("rette.py", "genera", c, v)
        progetto("approva", c, v, "registro")

    script("rette.py", "correttore", c, "A", "--svolgimento")
    base = (c / "calcoli/risultati_A.json").read_bytes()
    for v in ("B", "A_TEMPO"):
        script("rette.py", "correttore", c, v)
    if base != (c / "calcoli/risultati_A.json").read_bytes() or base == (c / "calcoli/risultati_B.json").read_bytes():
        raise ValueError("I risultati A e B devono essere distinti e indipendenti.")

    # Modifica fittizia del docente, poi nuova approvazione e rigenerazione.
    registro_a = c / "registri/registro_A.ods"
    wb = tabelle.apri(registro_a)
    ws = wb.attivo
    colonne = {v: i for i, v in enumerate(ws.righe[0], 1)}
    ws.imposta(2, colonne["Note utente"], "Accettare anche la verifica in forma implicita.")
    wb.salva(registro_a)
    script("rette.py", "correttore", c, "A", ok=(1,))
    progetto("approva", c, "A", "registro")
    script("rette.py", "correttore", c, "A", "--svolgimento")
    if "Accettare anche la verifica" not in (c / "controlli/testo_correttore_A.txt").read_text(encoding="utf-8"):
        raise ValueError("La nota approvata manca dal correttore rigenerato.")
    if "Accettare anche la verifica" in (c / "controlli/testo_svolgimento_A.txt").read_text():
        raise ValueError("Nota docente nello svolgimento studenti")
    for v in ("B", "A_TEMPO"):
        progetto("approva", c, v, "registro")
        script("rette.py", "correttore", c, v)
    progetto("copertura", c, "A", out=c / "controlli/copertura_A.txt")
    verifica(c)


def migrazione_ods():
    """`cartelle.py migra --ods` su una copia in XLSX del registro A di 01: elenco, conferma (--applica), registro riletto uguale."""
    import tempfile
    from openpyxl import Workbook
    import registro_evidenze
    import tabelle
    ods = E1 / "registri/registro_A.ods"
    foglio = tabelle.apri(ods).attivo
    with tempfile.TemporaryDirectory() as t:
        c = Path(t) / "01_VERIFICA_RETTE"
        (c / "registri").mkdir(parents=True)
        shutil.copy(E1 / "progetto.json", c / "progetto.json")
        x = Workbook()
        for riga in foglio.righe:
            x.active.append(riga)
        for u in foglio.unite:
            x.active.merge_cells(u)
        x.save(c / "registri/registro_A.xlsx")
        elenco = run(PY, SCRIPTS / "cartelle.py", "migra", c, "--ods").stdout
        run(PY, SCRIPTS / "cartelle.py", "migra", c, "--ods", "--applica")
        assert (c / "registri/registro_A_DEPRECATO.xlsx").is_file()
        assert registro_evidenze.read(c / "registri/registro_A.ods") == registro_evidenze.read(ods), "migrazione non fedele"
        (RADICE / "_sintesi/migrazione_ods.txt").write_text(elenco.replace(f"{t}/", "") + "(applicato con --applica dopo la conferma del docente: registro_A.ods riletto identico)\n", encoding="utf-8")


def migrazione_approvazioni():
    """`cartelle.py migra --approvazioni` su una copia di 01 con le approvazioni nel vecchio posto (progetto.json)."""
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        c = Path(t) / "01_VERIFICA_RETTE"
        c.mkdir()
        dati = json.loads((E1 / "progetto.json").read_text(encoding="utf-8"))
        for v, voci in json.loads((E1 / "approvazioni.json").read_text(encoding="utf-8")).items():
            dati["versioni"][v]["approvazioni"] = voci
        (c / "progetto.json").write_text(json.dumps(dati), encoding="utf-8")
        elenco = run(PY, SCRIPTS / "cartelle.py", "migra", c, "--approvazioni").stdout
        run(PY, SCRIPTS / "cartelle.py", "migra", c, "--approvazioni", "--applica")
        assert json.loads((c / "approvazioni.json").read_text(encoding="utf-8")).keys() == json.loads((E1 / "approvazioni.json").read_text(encoding="utf-8")).keys()
        (RADICE / "_sintesi/migrazione_approvazioni.txt").write_text(elenco + "(applicato con --applica: approvazioni.json riletto con le stesse versioni)\n", encoding="utf-8")


def altri():
    run(PY, QUI / "generatori/genera_esami.py")
    run(PY, QUI / "generatori/genera_quiz.py")
    run(PY, QUI / "generatori/genera_a3.py")
    run(PY, QUI / "generatori/genera_organizzazione.py")  # usa il registro e le correzioni di 01
    compila(RADICE / "_sintesi/sintesi_flusso.tex")
    compila(RADICE / "_sintesi/piano_carrucola.tex")
    for c in sorted(RADICE.glob("[0-9][0-9]_*")):
        verifica(c)
    for path in RADICE.glob("*/scalette/scaletta_*.md"):
        controlla_livello(path)
    migrazione_ods()
    migrazione_approvazioni()
    print("schema delle cartelle: ok")


def copertura_comandi():
    """Ogni comando della tabella di SKILL.md deve comparire nella tabella di copertura di esempi/README.md."""
    comandi = set()
    for riga in (SKILL / "SKILL.md").read_text(encoding="utf-8").splitlines():
        if riga.startswith("| `"):
            comandi |= set(re.findall(r"`([a-z-]+)`", riga.split("|")[1]))
    readme = (QUI / "README.md").read_text(encoding="utf-8")
    mancanti = sorted(c for c in comandi if f"`{c}`" not in readme)
    if mancanti:
        sys.exit(f"Comandi di SKILL.md senza esempio in esempi/README.md: {', '.join(mancanti)}.\n"
                 "Aggiungi un esempio (cartella, sorgenti, riga nella tabella) e rilancia.")
    print(f"copertura comandi: ok ({len(comandi)} comandi)")


if __name__ == "__main__":
    # Ricostruisci i consensi simulati dai sorgenti della nuova esecuzione.
    for c in RADICE.glob("[0-9][0-9]_*"):
        progetto_json = c / "progetto.json"
        if progetto_json.exists():
            dati = json.loads(progetto_json.read_text())
            if dati["tipo"] == "prova" and dati["origine"] == "generata":
                dati.pop("tracce", None)
                (c / "approvazioni.json").unlink(missing_ok=True)
                for v in dati["versioni"].values():
                    v.pop("approvazioni", None)  # progetti committati prima di approvazioni.json
                progetto_json.write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n")
    for f in (es01, es02, es03, es04, es_registro, es_rette_parametriche, altri, copertura_comandi):
        f(); print(f.__name__, "ok")
    for csv in [*RADICE.rglob("statistiche_*.csv"), RADICE / "_storico/storico.csv"]:
        csv.write_text(csv.read_text())
    for p in QUI.rglob("*"):  # file ausiliari LaTeX e cache
        if p.suffix in (".aux", ".log", ".out", ".toc") or p.name == "__pycache__":
            shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink()
