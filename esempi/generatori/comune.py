"""Percorsi e funzioni comuni dei generatori degli esempi: tutti scrivono in esempi/radice/NN_NOME secondo lo schema della skill."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

QUI = Path(__file__).resolve().parent
ESEMPI = QUI.parent
RADICE = ESEMPI / "radice"
SKILL = ESEMPI.parent / "verifiche-mat-fis"
SCRIPTS = SKILL / "scripts"
PY = sys.executable
sys.path[:0] = [str(SCRIPTS), str(QUI)]
import cartelle  # noqa: E402

COMMENTO = "# esempio con alunni fittizi: consegne/ e correzioni/ restano versionate (nelle cartelle reali sono escluse)\n"


def prepara(nome, tipo, importata=False, pulisci=()):
    """Cartella NN_NOME dell'esempio: la crea con lo schema della skill se manca, poi svuota le sottocartelle generate indicate."""
    c = RADICE / nome
    if not (c / "progetto.json").exists():  # schema completo; i sorgenti scritti a mano già presenti restano
        with tempfile.TemporaryDirectory() as t:
            shutil.copytree(cartelle.nuova(t, nome.split("_", 1)[1], tipo, importata), c, dirs_exist_ok=True)
    attese = set(cartelle.SCHEMA[tipo]) - (cartelle.NON_IMPORTATA[tipo] if importata else set())
    for x in c.iterdir():  # niente cartelle fuori schema lasciate da esecuzioni precedenti
        if x.is_dir() and x.name not in attese:
            shutil.rmtree(x)
    for s in attese:  # le cartelle vuote non stanno in git
        (c / s).mkdir(exist_ok=True)
    (c / ".gitignore").write_text(COMMENTO, encoding="utf-8")
    for s in pulisci:
        shutil.rmtree(c / s, ignore_errors=True)
        (c / s).mkdir(parents=True)
    return c


def script(nome, *a, out=None, ok=(0,), cwd=None):
    """Esegue uno script della skill (scripts/<nome>); out = file dove salvare stdout e stderr."""
    r = subprocess.run([PY, str(SCRIPTS / nome), *map(str, a)], capture_output=True, text=True, cwd=cwd)
    if r.returncode not in ok:
        sys.exit(f"ERRORE {nome} {' '.join(map(str, a))}\n{r.stdout[-800:]}{r.stderr[-1500:]}")
    if out:
        Path(out).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def verifica(c):
    """Lo schema della skill vale anche per gli esempi: nessuna difformita'."""
    e = cartelle.verifica(c)
    if e:
        sys.exit(f"{c.name} fuori schema:\n" + "\n".join(e))


def approva_domande(c):
    import quiz

    # Stime dei testi fittizi, in secondi. Nessun grafico da costruire.
    fogli = quiz.leggi_domande(c / "domande/domande.ods")
    righe = ["# Quiz · livello medio, calcolatrice, nessun formulario",
             "Secondi per lettura, metodo, calcolo, figura, marcatura e controllo. "
             "Contare una sola volta 60 secondi per le istruzioni. Per foglio usare la versione più lunga."]
    totale = 60
    for foglio, domande in fogli.items():
        durate = []
        for domanda in domande:
            testo = domanda["testo"]
            if c.name.startswith("10"):
                tempi = (50, 15, 20, 0, 10, 10)
            elif c.name.startswith(("11", "15")):
                tempi = (25, 30, 65, 0, 10, 25) if "SI{" in testo else (20, 30, 0, 0, 10, 15)
            else:
                # Pendenze, distanze, condizioni, intercetta, punto medio, fascio, asse.
                calcoli = (45, 30, 50, 0, 45, 30, 60, 0, 85, 40)
                if c.name.startswith("09"):  # carrelli, conversione di unità nel quesito sul proiettile
                    calcoli = (0, 45, 0, 70, 0, 0, 0, 0)
                secondi = calcoli[int(foglio[1:]) - 1]
                tempi = (25, 30, secondi, 0, 10, 20) if secondi else (20, 35, 0, 0, 10, 20)
            durate.append(sum(tempi))
            righe.append(f"- {foglio}, riga {domanda['riga']}. {testo} {tempi} = {sum(tempi)} s")
        totale += max(durate)
    disponibili = {"08": 30, "09": 25, "10": 60, "11": 20, "15": 10}[c.name[:2]]
    assert totale <= disponibili * 60
    righe.append(f"Disponibili {disponibili} min. Stima massima {totale} s. Margine {disponibili * 60 - totale} s.")
    (c / "controlli/tempi.md").write_text("\n".join(righe) + "\n")
    for azione in ("check", "anteprima", "approva"):
        script("domande_foglio.py", azione, c)


COLONNE_SCALETTA = ["ID", "Consegna", "Obiettivo", "Sigla", "Livello", "Dipendenze", "Figura", "Supporti", "Comprensione", "Svolgimento", "Controllo"]


def scaletta(c, v, durata, punti, note, sigle=None, dip=None, fig=None, sup=None):
    """Scaletta strutturata (tabella di scaletta.py). `punti`: (ID, livello, consegna, sei tempi o None per l'esercizio);
    i sei tempi di lettura, scelta, calcolo, figura, scrittura e controllo diventano comprensione, svolgimento e controllo.
    `sigle`: esercizio o punto -> sigla (default: la prima sigla di registri/evidenze_*.json per esercizio); dip, fig, sup: ID -> testo."""
    punti = [(str(p), *r) for p, *r in punti]
    predefinite = {}
    for f in sorted((c / "registri").glob("evidenze_*.json")):
        for e in json.loads(f.read_text(encoding="utf-8")):
            predefinite.setdefault(str(e["Esercizio"]), e["Sigla argomento"])
    sigle = {**predefinite, **(sigle or {})}
    dip, fig, sup = dip or {}, fig or {}, sup or {}
    righe = [f"# Versione {v} · classe di livello medio · calcolatrice scientifica", "", note, "",
             "Minuti per comprensione della consegna, svolgimento fino alla soluzione e controllo del risultato. "
             "Lettura comune inclusa nel primo punto. Una riga di esercizio senza minuti introduce i suoi punti.",
             "", "| " + " | ".join(COLONNE_SCALETTA) + " |", "|" + "---|" * len(COLONNE_SCALETTA)]
    totale = 0
    for punto, livello, testo, tempi in punti:
        sigla = sigle.get(punto) or sigle[re.match(r"\d+", punto)[0]]
        obiettivo = "Situazione comune ai punti" if tempi is None else re.split(r"(?<=[.?])\s", testo.strip())[0][:110]
        minuti = ["—", "—", "—"]
        if tempi:
            assert len(tempi) == 6
            totale += sum(tempi)
            minuti = [tempi[0] + tempi[1], tempi[2] + tempi[3] + tempi[4], tempi[5] or "—"]
        righe.append("| " + " | ".join(map(str, [punto, testo, obiettivo, sigla, livello, dip.get(punto, "—"), fig.get(punto, "—"), sup.get(punto, "—"), *minuti])) + " |")
    if totale > durata:
        raise ValueError(f"{v}: carico eccessivo")
    righe.extend(["", f"Stima {totale} min. Disponibili {durata} min. Margine {durata - totale} min.", ""])
    (c / f"scalette/scaletta_{v}.md").write_text("\n".join(righe), encoding="utf-8")
    return totale
