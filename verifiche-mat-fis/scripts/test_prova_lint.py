"""Lint TeX di prova e correttore (REGOLA-TEX-01..03). python scripts/test_prova_lint.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import prova_lint as pl

PRE = "\\documentclass{exam}\n\\setlength{\\parindent}{0.5pt}\n\\begin{document}\n"
FINE = "\n\\end{document}\n"


def regole(corpo, ruolo="prova", anno=None):
    return {(x["regola"], x["severita"]) for x in pl.controlla(PRE + corpo + FINE, ruolo, anno)}


assert not regole("Un carrello di massa \\um{0.50}{kg} a \\SI{4.0}{m/s}. Con $x=2{,}5$ e \\includegraphics[width=.5\\linewidth]{f.pdf}.")
assert ("REGOLA-TEX-02", "errore") in regole("Il valore è $x=2.5$."), "punto decimale"
assert ("REGOLA-TEX-02", "errore") not in regole("\\begin{tikzpicture}\\draw (0.5,1.2) -- (2.0,3.1);\\end{tikzpicture}"), "TikZ escluso"
assert ("REGOLA-TEX-02", "avviso") in regole("$\\SI{2}{m}\\cdot\\SI{3}{m}$"), "unità su ogni fattore"
assert ("REGOLA-TEX-01", "errore") in regole("$\\arctan x$", anno=3) and ("REGOLA-TEX-01", "errore") not in regole("$\\arctan x$", anno=4)
assert ("REGOLA-TEX-01", "errore") not in regole("$\\arctan x$"), "senza anno le regole per anno sono saltate"
assert ("REGOLA-TEX-01", "errore") in regole("$\\lim_{x\\to 0} f(x)$", anno=4) and ("REGOLA-TEX-01", "errore") not in regole("$\\lim_{x\\to 0} f(x)$", anno=5)
assert ("REGOLA-TEX-01", "errore") in regole("$\\hat{i}$ e $\\vers$") and ("REGOLA-TEX-01", "errore") in regole("$|\\vec F|$")
assert ("REGOLA-TEX-01", "errore") not in regole("$\\norma{F}$ e $\\tg^{-1} x$", anno=2)
assert ("REGOLA-TEX-03", "errore") in regole("testo\n% soluzione: x = 3"), "soluzione nel commento"
assert ("REGOLA-TEX-03", "errore") not in regole("testo\n% soluzione: x = 3", ruolo="correttore")
assert ("REGOLA-TEX-03", "errore") in {(x["regola"], x["severita"]) for x in pl.controlla("\\firstpageheader{Fisica}{Fila A}{}\n" + PRE + FINE)}, "intestazione con fila"
assert not [x for x in pl.controlla("\\firstpageheader{}{}{}\n% INTESTAZIONE VUOTA: Divieto di titolo\n" + PRE + FINE) if x["severita"] == "errore"]

# verbi di comando e leggibilità (REGOLA-TEX-04/05): solo avvisi
t = "\\begin{document}\\begin{parts}\\part Calcola la velocità.\\part Ammira il grafico.\\end{parts}\\end{document}"
r = {(x["regola"], x["severita"], x["messaggio"]) for x in pl.controlla(t, "prova", 3)}
assert r == {("REGOLA-TEX-04", "avviso", "verbo di comando fuori elenco: Ammira")}, r
lungo = "\\begin{document}\\part " + "Il carrello di massa elevata percorre un tratto particolarmente complicato; l'accelerazione dipende dall'inclinazione sufficientemente variabile. " * 8
assert any(x["regola"] == "REGOLA-TEX-05" and x["severita"] == "avviso" for x in pl.controlla(lungo, "prova", 3))
assert not any(x["regola"] == "REGOLA-TEX-05" for x in pl.controlla(lungo, "prova", None)), "senza anno nessun controllo"
corto = "\\begin{document}\\part " + "Calcola la velocità. Il carrello parte da fermo. La massa è nota. " * 6
assert not any(x["regola"] == "REGOLA-TEX-05" for x in pl.controlla(corto, "prova", 3))
print("ok")

