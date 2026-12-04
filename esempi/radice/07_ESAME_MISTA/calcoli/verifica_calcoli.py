"""verifica-calcoli della prova mista (caduta con resistenza viscosa): equazione differenziale risolta e verificata, dati, spazio, confronto con la caduta libera.
Esecuzione: python3 scripts/calcoli.py esegui 07_ESAME_MISTA (dalla radice della skill)"""
from pathlib import Path

import sympy as sp

import calc_fis as fis
import calc_mat as mat
from calc_risultati import Risultati

ris = Risultati(Path(__file__).resolve().parent.parent)
t = sp.Symbol("t", positive=True)
m, b, g = 0.50, 2.0, fis.g
v = sp.Function("v")
sol = mat.ode(sp.Eq(m * v(t).diff(t), m * g - b * v(t)), v(t), t, ics={v(0): 0})   # m dv/dt = m g - b v, con dsolve e checkodesol
vt, tau = m * g / b, m / b
vm = sol.rhs
assert mat.equivalenti(vm, vt * (1 - sp.exp(-t / tau)))
a_t = mat.derivata(vm, t)
assert mat.equivalenti(a_t, g * sp.exp(-t / tau)) and fis.uguali(float(a_t.subs(t, 0)), g)
dati = [(0.1, 0.81), (0.2, 1.35), (0.4, 1.95), (0.6, 2.23), (0.8, 2.35)]
scarto = max(abs(float(vm.subs(t, ti)) - y) for ti, y in dati)
assert scarto < 0.01, scarto                                  # modello e dati coincidono entro la lettura di 0,01 m/s
for i, (ti, _) in enumerate(dati, 1):
    ris.num(f"m.v{i}", float(vm.subs(t, ti)), "", decimali=2)
ris.num("m.tol", 0.01, "m/s", 1)
s_t = mat.integrale(vm, t)
s1 = float(mat.integrale_definito(vm, 0, 1, t)[1])
fis.controlla("s(1) dalla formula", s1, vt * (1 - tau * (1 - float(sp.exp(-1 / tau)))))
libera = 0.5 * g * 1.0**2
assert s1 < libera and vt < 2.5 and float(vm.limit(t, sp.oo)) == vt   # meno della caduta libera; v tende a v_limite
ris.num("m.vl", vt, "m/s", 3)
ris.num("m.tau", tau, "s", 2)
ris.num("m.g", g, "m/s^2", 3)
ris.num("m.s1", s1, "m", 3)
ris.num("m.libera", libera, "m", 2)
print(f"mista: vt = {vt:.4f} m/s, tau = {tau} s, s(1 s) = {s1:.4f} m (caduta libera {libera:.3f} m)")
