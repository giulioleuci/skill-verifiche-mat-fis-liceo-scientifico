"""verifica-calcoli della prova di fisica (molla): regressione con incertezza su F e su x, oscillatore armonico, bilancio energetico.
Esecuzione: python3 scripts/calcoli.py esegui 06_ESAME_FISICA (dalla radice della skill)"""
from pathlib import Path

import numpy as np

import calc_fis as fis
import calc_lab as lab
import calc_mat as mat
from calc_risultati import Risultati, sig

ris = Risultati(Path(__file__).resolve().parent.parent)
F = np.array([0.5, 1.0, 1.5, 2.0, 2.5])
X = np.array([21, 40, 62, 81, 101]) / 1000
r = lab.regressione_xy(X, F, 0.001, 0.01)                     # errore 1 mm su x e 0,01 N su F: varianza efficace
assert abs(r["b"]) < 3 * r["sb"], "intercetta compatibile con zero"
assert r["chi2_rid"] < 2, "i punti stanno entro le barre di errore"
ris.incertezza("f.k", r["a"], r["sa"], "N/m")
k = float(sig(r["a"], 3))                                    # k arrotondata come la usa lo studente nei punti successivi
ris.num("f.k3", k, "N/m", 3)
m, A = 0.500, 0.050
o = fis.molla(m, k)
vmax, E = A * o["omega"], 0.5 * k * A**2
fis.controlla("energia meccanica = energia cinetica massima", E, 0.5 * m * vmax**2)
lavoro = float(mat.integrale_definito(k * mat.x, 0, A)[1])   # lavoro per allungare la molla di A: integrale di k x dx
fis.controlla("lavoro = energia", lavoro, E)
ris.num("f.omega", o["omega"], "rad/s", 3)
ris.num("f.T", o["T"], "s", 3)
ris.num("f.vmax", vmax, "m/s", 3)
ris.num("f.E", E, "J", 3)
print(f"fisica: k = {r['a']:.1f} ± {r['sa']:.1f} N/m (chi2 ridotto {r['chi2_rid']:.2f}), T = {o['T']:.3f} s, w = {o['omega']:.2f} rad/s, vmax = {vmax:.3f} m/s, E = {E:.4f} J")
