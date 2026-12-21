"""verifica-calcoli: ogni passaggio quantitativo delle Versioni A e B con le ricette della skill (sympy esatto, controlli a due vie).
Esecuzione: python3 scripts/calcoli.py esegui 01_VERIFICA_RETTE  (dalla radice della skill; fallisce se un controllo non torna)
I risultati della Versione A vanno in risultati.json: il correttore e lo svolgimento li usano con \\ris{chiave}."""
from pathlib import Path

import sympy as sp

import calc_mat as mat
import calc_varianti as var
from calc_mat import k, x, y
from calc_risultati import Risultati

ris = Risultati(Path(__file__).resolve().parent.parent)
R = sp.Rational


def versione(A, B, C, r_m, s_coef, P, Q, F1, F2, K_pt, X=None):
    """Tutti i punti di una versione; restituisce i risultati in un dizionario."""
    AB = mat.retta_per_punti(A, B)
    a, b, c = AB
    AB2 = (B[0] - A[0]) ** 2 + (B[1] - A[1]) ** 2
    h = mat.distanza_punto_retta(C, AB)
    area = mat.area_triangolo(A, B, C)                                # controlla con base x altezza
    assert sp.simplify(sp.sqrt(AB2) * h / 2 - area) == 0
    par = a * x + b * y - (a * C[0] + b * C[1])                       # parallela ad AB per C
    x_int = sp.solve(par.subs(y, 0), x)[0]
    (pa, qa), (pb, qb) = s_coef                                       # s: a(k) x + b(k) y + c = 0, a = pa k + qa, b = pb k + qb
    s_m = -(pa * k + qa) / (pb * k + qb)
    k_perp = mat.risolvi(sp.Eq(s_m, -1 / R(r_m)), k)
    asse = mat.asse_segmento(P, Q)
    M = ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
    asse_n = sp.expand(asse / sp.gcd_list(sp.Poly(asse, x, y).coeffs()))  # coefficienti interi minimi
    if asse_n.coeff(x) < 0:
        asse_n = -asse_n
    fasc = mat.fascio(F2, F1, k)                                      # k r1 + r2 = 0, come nella prova
    (centro,) = mat.intersezioni(F1, F2)
    k_pt = mat.k_per_punto(fasc, K_pt)
    k_par = sp.solve(sp.Poly(fasc, x, y).coeff_monomial(x), k)
    retta_pt = sp.expand(fasc.subs(k, k_pt[0]))
    retta_pt = sp.expand(retta_pt / sp.gcd_list(sp.Poly(retta_pt, x, y).coeffs()))
    out = dict(AB=AB, m=R(B[1] - A[1], B[0] - A[0]), AB2=AB2, h=h, area=area, par=par, x_int=x_int, k_perp=k_perp, asse=asse_n, M=M,
               m_asse=sp.solve(asse_n, y)[0].coeff(x), centro=centro, k_pt=k_pt[0], retta_pt=retta_pt, k_par=k_par[0])
    if X:                                                             # verifica dell'equidistanza di X dall'asse
        out["XP2"], out["XQ2"] = (X[0] - P[0]) ** 2 + (X[1] - P[1]) ** 2, (X[0] - Q[0]) ** 2 + (X[1] - Q[1]) ** 2
        assert asse_n.subs({x: X[0], y: X[1]}) == 0 and out["XP2"] == out["XQ2"]
    return out


punti_a = ((-2, 1), (4, 3), (2, -3))
punti_b = ((-1, -2), (5, 2), (3, -4))
a = versione(*punti_a, 3, ((1, 0), (1, 1)), (-1, 4), (5, 0), 2 * x + y + 1, -x + 2 * y - 3, (3, 0), X=(0, -1))
assert a["AB"] == (1, -3, 5) and a["m"] == R(1, 3) and a["AB2"] == 40 and a["h"] == 8 * sp.sqrt(10) / 5 and a["area"] == 16
assert sp.simplify(a["par"] - (x - 3 * y - 11)) == 0 and a["x_int"] == 11 and a["k_perp"] == sp.FiniteSet(R(1, 2))
assert sp.simplify(a["asse"] - (3 * x - 2 * y - 2)) == 0 and a["M"] == (2, 2) and a["m_asse"] == R(3, 2) and a["XP2"] == 26
assert a["centro"] == (-1, 1) and a["k_pt"] == R(6, 7) and sp.simplify(a["retta_pt"] - (x + 4 * y - 3)) == 0 and a["k_par"] == R(1, 2)
b = versione(*punti_b, -2, ((1, 0), (1, -1)), (0, 5), (6, -1), 2 * x - y - 5, x + 3 * y + 1, (0, 4))
assert b["AB"] == (2, -3, -4) and b["AB2"] == 52 and b["area"] == 14 and b["x_int"] == 9 and b["k_perp"] == sp.FiniteSet(R(1, 3))
# ASS inverte dati e incognite. Stazione, bordo passante per D, soglia e posizioni della guida.
assert sp.Point(1, 0).distance(sp.Point(0, 5))**2 == sp.Point(1, 0).distance(sp.Point(6, -1))**2 == 26
assert sp.solve(b["par"].subs(x, 3), y) == [-4] and b["area"] > 13
assert sp.solve(b["par"].subs(x, 9), y) == [0]
assert sp.solve((k-1), k) == [1] and sp.solve((k+1), k) == [-1]
assert sp.det(sp.Matrix([[2, -1], [1, 3]])) != 0  # generatrici indipendenti
print("ASS: stazione equidistante, distanze al quadrato 26. C=(3,-4). Area superiore a 13. "
      "Generatrici indipendenti, prima esclusa. Verticale per k=1. Altri risultati:", b)
assert b["M"] == (3, 2) and sp.simplify(b["asse"] - (x - y - 1)) == 0
assert b["centro"] == (2, -1) and b["k_pt"] == R(13, 9) and b["k_par"] == R(-1, 2)

eq = lambda e: sp.Eq(e, 0)
ris.expr("a.m", a["m"])
ris.expr("a.AB", eq(a["AB"][0] * x + a["AB"][1] * y + a["AB"][2]))
ris.expr("a.len", sp.sqrt(a["AB2"]))
ris.expr("a.h", a["h"])
ris.expr("a.area", a["area"])
ris.num("a.dist", float(a["h"]), "", 3)                                # forma approssimata ammessa dal docente (nota su E05)
ris.expr("a.par", eq(a["par"]))
ris.expr("a.xint", a["x_int"])
ris.expr("a.k_perp", a["k_perp"].args[0])
ris.expr("a.asse", eq(a["asse"]))
ris.expr("a.k_pt", a["k_pt"])
ris.expr("a.retta_pt", eq(a["retta_pt"]))
ris.expr("a.k_par", a["k_par"])

# Versione B equipollente alla A: stessi passi, onere di calcolo confrontabile (operazioni e cifre dei numeri razionali)
passi = lambda f: [f["AB2"], f["h"], f["area"], f["k_perp"].args[0], f["k_pt"], f["x_int"]]
oA, oB = var.onere(passi(a)), var.onere(passi(b))
equipollenti, scarti = var.confronta_onere(oA, oB, tolleranza=0.5)
assert equipollenti, (oA, oB, scarti)


# Proposta di dati per una terza versione parallela: ricerca deterministica di punti a coordinate intere con area intera (almeno 4)
# e intersezione con l'asse x della parallela per C intera; mai gli stessi punti della A e della B
def punti(rng):
    return tuple(rng.randint(-6, 6) for _ in range(6))


def valido(d):
    A, B, C = (d[0], d[1]), (d[2], d[3]), (d[4], d[5])
    det = (B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])
    if A[0] == B[0] or A[1] == B[1] or det == 0:             # retta AB né verticale né orizzontale; punti non allineati
        return False
    ab = mat.retta_per_punti(A, B)
    return abs(det) % 2 == 0 and abs(det) >= 8 and (C[0] + sp.Rational(ab[1], ab[0]) * C[1]).is_integer


nuovi = var.cerca_dati(punti, valido, quanti=2, seed=2026, esclusi=[(-2, 1, 4, 3, 2, -3), (-1, -2, 5, 2, 3, -4)])
print("ok: Versioni A e B verificate; onere A", oA, "onere B", oB, "scarti", {k: round(v, 2) for k, v in scarti.items()})
print("dati proposti per la versione C (xA, yA, xB, yB, xC, yC):", nuovi)

figure = Path(__file__).parent / "figure"
figure.mkdir(exist_ok=True)
for versione, coordinate in (("A", punti_a), ("B", punti_b)):
    punti_mappa = "\n".join(
        rf"\fill (axis cs:{px},{py}) circle[radius=1.6pt] node[above left] {{\small \({nome}\)}};"
        for nome, (px, py) in zip("ABC", coordinate)
    )
    (figure / f"planimetria_{versione}.tex").write_text(
        r"""\begin{tikzpicture}
\begin{axis}[
  axis lines=middle, axis equal image, width=6cm, height=5cm, scale only axis,
  xmin=-3, xmax=6, ymin=-5, ymax=4, xlabel={$x$}, ylabel={$y$},
  xtick distance=1, ytick distance=1, tick label style={font=\scriptsize},
  grid=major, grid style={gray!30}, clip=false
]
""" + punti_mappa + "\n" + r"""\end{axis}
\end{tikzpicture}
""",
        encoding="utf-8",
    )
