"""Percorsi e funzioni comuni dei generatori degli esempi: tutti scrivono in esempi/radice/NN_NOME secondo lo schema della skill."""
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
