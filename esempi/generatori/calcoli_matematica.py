"""verifica-calcoli della prova di matematica (f(x) = x e^{-x}): studio completo con controllo a due vie, area, localizzazione delle soluzioni.
Esecuzione: python3 scripts/calcoli.py esegui 05_ESAME_MATEMATICA (dalla radice della skill)"""
from pathlib import Path

import sympy as sp

import calc_mat as mat
from calc_mat import x
from calc_risultati import Risultati

ris = Risultati(Path(__file__).resolve().parent.parent)
f = x * sp.exp(-x)
st = mat.studio_funzione(f)
assert st["dominio"] == sp.S.Reals and st["parita"] == "né pari né dispari"
assert mat.limite(f, -sp.oo) == -sp.oo and mat.limite(f, sp.oo) == 0
assert mat.equivalenti(st["d1"], (1 - x) * sp.exp(-x)) and mat.equivalenti(st["d2"], (x - 2) * sp.exp(-x))
assert st["estremi"] == [(1, 1 / sp.E, "massimo")] and st["flessi"] == [(2, 2 / sp.E**2)]
assert mat.equivalenti(mat.integrale(f), -x * sp.exp(-x) - sp.exp(-x))
area, area_n = mat.integrale_definito(f, 0, 1)
assert sp.simplify(area - (1 - 2 / sp.E)) == 0
ris.num("m.area", area_n, "", 3)
ris.num("m.max", 1 / sp.E, "", 2)
# f(x) = 1/4: una soluzione in (0, 1), crescente, e una in (2, 3), decrescente (monotonia dalla derivata prima)
q = sp.Rational(1, 4)
assert f.subs(x, 0) < q < f.subs(x, 1) and f.subs(x, 2) > q > f.subs(x, 3)
r1, r2 = (mat.bisezione(lambda z: float(f.subs(x, z) - q), a, b)[0] for a, b in ((0, 1), (2, 3)))
assert 0 < r1 < 1 < 2 < r2 < 3
ris.num("m.f2", f.subs(x, 2), "", 3)
ris.num("m.f3", f.subs(x, 3), "", 3)
ris.tex("m.grafico", mat.tikz_funzione(f, -1, 6, ylim=(-1.2, 0.7), punti=[(1, 1 / sp.E, "massimo"), (2, 2 / sp.E**2, "flesso")],
                                       larghezza="0.7\\linewidth", altezza="5cm"))  # grafico dalle stesse espressioni dello studio
print(f"matematica: area = {area_n:.4f}; soluzioni di f = 1/4: {r1:.4f} e {r2:.4f}")
