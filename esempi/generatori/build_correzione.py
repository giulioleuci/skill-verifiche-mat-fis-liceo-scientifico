#!/usr/bin/env python3
"""Flusso `correggi` di 01_VERIFICA_RETTE: scansioni simulate (a mano) in consegne/<V>/ -> correzioni/<V>/correzioni.json
-> schede PDF -> riepilogo Excel, correttore per alunno, fascicolo. Alunni fittizi. Esecuzione: python3 build_correzione.py"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from comune import RADICE, SKILL, script  # noqa: E402
import correzione as C  # noqa: E402
import manoscritto as M  # noqa: E402
from elaborati import ELAB  # noqa: E402

E1 = RADICE / "01_VERIFICA_RETTE"

ARGOMENTO, CLASSE, DATA = "Rette e fasci", "3X", "27/11/2026"
NOTE = {
    "A": "- S01, S02, S05, S04 e S03: versione A confermata da intestazione e dati (A(-2,1), B(4,3)).\n"
         "- S03: cancellatura al punto 1c non valutata; asterisco del punto 3 seguito a pagina 2.\n"
         "- S05: foto in 2 file (`_1`, `_2`); il secondo metodo dell'area ha un errore di segno non individuato dall'alunna.\n"
         "- S02: risultato di 1b coerente con l'errore di segno (non trascinato oltre).\n"
         "- S04: elaborato quasi in bianco; un solo tentativo errato = voto 2.\n"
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


def pt(x):
    return f"{x:.1f}".replace(".", ",").removesuffix(",0")


def scheda(v, nome, e, calc, rows, risultati):
    es = [x for x in calc["per_es"] if x != "Intero elaborato"]
    mx = {k: sum(r["Max"] for r in rows if str(r["Esercizio"]) == k) for k in calc["per_es"]}
    etic = calc["voto"][0].replace("½", r"\ensuremath{\tfrac12}")
    t = (SKILL / "assets" / "scheda_alunno_template.tex").read_text(encoding="utf-8")
    pre, _ = t.split(r"\begin{document}")
    tab = "".join(f"Esercizio {k} & {pt(calc['per_es'][k])} & {mx[k]} \\\\\n" for k in es)
    tab += f"Intero elaborato & {pt(calc['per_es']['Intero elaborato'])} & {mx['Intero elaborato']} \\\\\n"
    body = rf"""\begin{{document}}
{{\Large\bfseries Verifica \textsc{{{ARGOMENTO}}} --- {nome.upper()}}}\\
Classe {CLASSE} \quad Data {DATA} \quad Punteggio massimo 1000

\medskip
\begin{{tabular}}{{@{{}}lrr@{{}}}}\toprule
 & Punti & Massimo\\\midrule
{tab} \midrule \textbf{{Totale}} & \textbf{{{pt(calc['totale'])}}} & 1000\\\bottomrule
\end{{tabular}}
\hfill {{\Large\bfseries Voto: {etic}}}
"""
    for k in es:
        ok, ko = e["schede"][k]
        okt = "".join(f"\\ok {x}\n" for x in ok) or "\\ok ---\n"
        kot = "".join(f"\\ko {x}\n" for x in ko) or "\\ko ---\n"
        body += f"\n\\esercizio{{{k}}}{{{pt(calc['per_es'][k])} / {mx[k]}}}\n\\esito{{{okt}}}{{{kot}}}\n"
    body += "\n\\medskip\\textbf{Aree di miglioramento}\n\\begin{itemize}[label=$\\rightarrow$]\n" + "".join(f" \\item {x}\n" for x in e["aree"]) + "\\end{itemize}\n"
    body += (rf"\medskip{{\small Calcolo: punti {pt(calc['totale'])}, dopo la divisione per 100, arrotondati a 0,25 \(\Rightarrow\) {etic}.}}" "\n\\end{document}\n")
    tex = risultati / f"{nome}.tex"
    tex.write_text(pre + body, encoding="utf-8")
    pdflatex(tex, risultati)
    tex.unlink()


def versione(v):
    reg = E1 / "registri" / f"registro_{v}.xlsx"  # approvato, invariato
    shutil.rmtree(E1 / "statistiche" / v, ignore_errors=True)
    scansioni(v, E1 / "consegne" / v)
    ris = E1 / "correzioni" / v
    shutil.rmtree(ris, ignore_errors=True); (ris / "schede").mkdir(parents=True)
    corr = {"argomento": ARGOMENTO, "classe": CLASSE, "data": DATA, "alunni": {n: e["pct"] for n, e in ELAB[v].items()}}
    (ris / "correzioni.json").write_text(json.dumps(corr, ensure_ascii=False, indent=1), encoding="utf-8")
    dati, es, calcs = C.calcola(reg, ris / "correzioni.json")
    rows = C.registro_xlsx.read(reg)
    for c in calcs:
        scheda(v, c["nome"], ELAB[v][c["nome"]], c, rows, ris / "schede")
    script("correzione.py", E1, v)
    script("fascicolo.py", E1, v)
    (ris / "note_correzione.md").write_text(f"# Note di correzione, versione {v}\n\n" + NOTE[v], encoding="utf-8")
    print(v, [(c["nome"], c["totale"], c["voto"][0]) for c in calcs])


if __name__ == "__main__":
    for v in ELAB:
        versione(v)
