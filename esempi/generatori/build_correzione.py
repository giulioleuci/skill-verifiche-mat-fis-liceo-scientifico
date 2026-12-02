#!/usr/bin/env python3
"""Flusso `correggi` di 01_VERIFICA_RETTE: scansioni simulate (a mano) in consegne/<V>/ -> schede di feedback PDF (senza punteggi
né voti) -> fascicolo. Poi il DOCENTE (simulato) compila i punteggi e `importa-punteggi` calcola voti e statistiche anonime.
Alunni fittizi. Esecuzione: python3 build_correzione.py"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from openpyxl import load_workbook  # noqa: E402

from comune import RADICE, SKILL, script  # noqa: E402
import manoscritto as M  # noqa: E402
from elaborati import ELAB  # noqa: E402

E1 = RADICE / "01_VERIFICA_RETTE"

ARGOMENTO, CLASSE, DATA = "Rette e fasci", "3X", "27/11/2026"
NOTE = {
    "A": "- S01, S02, S05, S04 e S03: versione A confermata da intestazione e dati (A(-2,1), B(4,3)).\n"
         "- S03: cancellatura al punto 1c non valutata; asterisco del punto 3 seguito a pagina 2.\n"
         "- S05: foto in 2 file (`_1`, `_2`); il secondo metodo dell'area ha un errore di segno non individuato dall'alunna.\n"
         "- S02: risultato di 1b coerente con l'errore di segno (non trascinato oltre): da decidere al docente.\n"
         "- S04: elaborato quasi in bianco; un solo tentativo, errato.\n"
         "- Nessuna risposta identica o quasi tra alunni diversi.\n",
    "B": "- S06: file con prefisso `B_` nella consegna del docente. S07: file senza prefisso, assegnata alla versione B dai dati (A(-1,-2), B(5,2)); confermato dal docente.\n"
         "- S07: nessun risultato giusto con passaggi sbagliati; la foto ha ombra a sinistra ma è leggibile.\n"
         "- Nessuna risposta identica o quasi tra alunni diversi.\n",
}


def pdflatex(tex, cartella):
    for _ in range(2):
        subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-output-directory", str(cartella), str(tex)],
                       check=True, capture_output=True)
    for e in ("aux", "log", "out"):
        (cartella / f"{tex.stem}.{e}").unlink(missing_ok=True)


def scansioni(v, dst):
    """Un formato diverso per alunno: PDF scanner, PDF da foto, sottocartella di foto, JPG singolo, JPG numerati."""
    shutil.rmtree(dst, ignore_errors=True); dst.mkdir(parents=True)
    for n, (nome, e) in enumerate(ELAB[v].items()):
        base = nome.replace(" ", "_")
        pag = [M.pagina(r, 1000 * ord(v) + 10 * n + k, titolo=f"{nome}   {CLASSE}   {DATA}" if k == 0 else None,
                        col=M.BLU if n % 2 == 0 else M.NERO) for k, r in enumerate(e["pagine"])]
        eff = (lambda im, s: M.scanner(im, s, (-1) ** n * 0.8)) if e["effetto"] == "scanner" else M.foto
        img = [eff(p, 7 * n + k) for k, p in enumerate(pag)]
        if e["formato"] == "pdf":
            M.salva_pdf(img, dst / f"{base}.pdf")
        elif e["formato"] == "cartella":
            (dst / base).mkdir()
            for k, i in enumerate(img, 1):
                M.salva_jpg(i, dst / base / f"{k}.jpg")
        elif e["formato"] == "jpg":
            M.salva_jpg(img[0], dst / f"{base}.jpg")
        else:
            for k, i in enumerate(img, 1):
                M.salva_jpg(i, dst / f"{base}_{k}.jpg")


def scheda(nome, e, risultati):
    """Scheda di feedback dal template: giusto/sbagliato per esercizio, punti di forza e deboli, strategie. Nessun numero di punteggio."""
    es = sorted(e["schede"])
    t = (SKILL / "assets" / "scheda_alunno_template.tex").read_text(encoding="utf-8")
    pre, _ = t.split(r"\begin{document}")
    body = rf"""\begin{{document}}
{{\Large\bfseries Verifica \textsc{{{ARGOMENTO}}} --- {nome}}}\\
Classe {CLASSE} \quad Data {DATA} \quad Feedback descrittivo: nessun punteggio né voto
"""
    for k in es:
        ok, ko = e["schede"][k]
        okt = "".join(f"\\ok {x}\n" for x in ok) or "\\ok ---\n"
        kot = "".join(f"\\ko {x}\n" for x in ko) or "\\ko ---\n"
        body += f"\n\\esercizio{{{k}}}\n\\esito{{{okt}}}{{{kot}}}\n"
    elenco = lambda titolo, voci, simbolo, extra="": (
        f"\n\\medskip\\textbf{{{titolo}}}{extra}\n\\begin{{itemize}}[label={simbolo}]\n" + "".join(f" \\item {x}\n" for x in voci) + "\\end{itemize}\n")
    body += elenco("Punti di forza", e["forza"], "$+$") + elenco("Punti deboli", e["deboli"], "$-$")
    body += elenco("Come migliorare", [f"\\textbf{{{a}}}: {st}" for a, st in e["migliora"]], "$\\rightarrow$", " (su cosa lavorare e con quale strategia)")
    tex = risultati / f"{nome}.tex"
    tex.write_text(pre + body + "\\end{document}\n", encoding="utf-8")
    pdflatex(tex, risultati)
    tex.unlink()


def punteggi_docente(v, reg):
    """Simula il file che il docente compila da sé (mai l'agente): registro + una colonna per alunno con le percentuali.
    Poi `importa.py` calcola in modo deterministico totali, voti e statistiche anonime."""
    wb = load_workbook(reg)
    ws = wb.active
    k0 = ws.max_column
    for k, (nome, e) in enumerate(ELAB[v].items(), 1):
        ws.cell(1, k0 + k, nome)  # codice dell'alunno
        for r in range(2, ws.max_row + 1):
            if ws.cell(r, 1).value:
                ws.cell(r, k0 + k, e["pct"][ws.cell(r, 1).value])
    dst = E1 / "consegne" / v / "punteggi.xlsx"
    wb.save(dst)
    script("importa.py", "prova", E1, v, dst, "--formato", "percentuali")


def versione(v):
    reg = E1 / "registri" / f"registro_{v}.xlsx"  # approvato, invariato: riferimento delle azioni attese
    shutil.rmtree(E1 / "statistiche" / v, ignore_errors=True)
    scansioni(v, E1 / "consegne" / v)
    ris = E1 / "correzioni" / v
    shutil.rmtree(ris, ignore_errors=True); (ris / "schede").mkdir(parents=True)
    (ris / "correzioni.json").write_text(json.dumps({"argomento": ARGOMENTO, "classe": CLASSE, "data": DATA}, ensure_ascii=False, indent=1), encoding="utf-8")
    for nome, e in ELAB[v].items():
        scheda(nome, e, ris / "schede")
    script("fascicolo.py", E1, v)
    (ris / "note_correzione.md").write_text(f"# Note di correzione, versione {v}\n\n" + NOTE[v], encoding="utf-8")
    punteggi_docente(v, reg)
    print(v, list(ELAB[v]))


if __name__ == "__main__":
    for v in ELAB:
        versione(v)
