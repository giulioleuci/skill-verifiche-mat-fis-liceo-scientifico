"""Pendolo semplice: T^2 = (4 pi^2 / g) L + b, g dalla regressione con incertezza e confronto con il valore noto.
Esecuzione: python3 scripts/calcoli.py esegui 04_LABORATORIO_PENDOLO  (dalla radice della skill; fallisce se un controllo non torna)"""
import csv
from pathlib import Path

import numpy as np

import calc_lab as lab
from calc_fis import COSTANTI
from calc_risultati import Risultati

cartella = Path(__file__).resolve().parent
ris = Risultati(cartella.parent)
righe = list(csv.DictReader(open(cartella / "dati_pendolo.csv")))
L = np.array([float(r["L_m"]) for r in righe])
T10 = np.array([float(r["t10_s"]) for r in righe])                # tempo di 10 oscillazioni

p = lab.pendolo(L, T10, sT10=0.2)                                 # sT = 0,2 s su 10 oscillazioni; s(T^2) = 2 T s(T)
r = p["regressione"]
assert p["compatibile"] and abs(r["b"]) < 3 * r["sb"], "g compatibile con il valore noto e intercetta compatibile con zero"
assert r["chi2_rid"] < 3, "il modello lineare descrive i dati"
ris.incertezza("lab.a", r["a"], r["sa"], "s^2/m")
ris.incertezza("lab.b", r["b"], r["sb"], "s^2")
ris.incertezza("lab.g", p["g"], p["sg"], "m/s^2")
ris.num("lab.z", p["z"], "", 2)
ris.num("lab.chi2", r["chi2_rid"], "", 2)   # < 1: incertezza sul tempo prudente
ris.num("lab.g_noto", COSTANTI["g"]["valore"], "m/s^2", 3)
ris.tex("lab.grafico", lab.tikz_dati(L, p["T2"], p["sT2"], (r["a"], r["b"]), "$L\\,(\\mathrm{m})$", "$T^2\\,(\\mathrm{s^2})$", altezza="6.5cm"))
print(f"T^2 = ({r['a']:.3f} ± {r['sa']:.3f}) s^2/m * L + ({r['b']:.3f} ± {r['sb']:.3f}) s^2; chi2 ridotto {r['chi2_rid']:.2f}")
print(f"g = {p['g']:.2f} ± {p['sg']:.2f} m/s^2 ({p['z']:.1f} incertezze da {COSTANTI['g']['valore']}); periodi: {np.round(T10 / 10, 3).tolist()}")
