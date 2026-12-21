"""Laboratorio di fisica (1ª): pendolo semplice, relazione su dati misurati dagli studenti.
Soluzione di riferimento: misure ripetute di T10 a L = 0,800 m e retta T^2 = a L + b con incertezze pesate.
I dati sono quelli della tabella in prove/prova_A.tex (generati con calc_lab.simula, seme 119, sistematico: lunghezza sottostimata di 1 cm).
Esecuzione: python3 scripts/calcoli.py esegui NN_NOME verifica_calcoli_A.py"""
import math
from pathlib import Path

import numpy as np

import calc_lab as lab
from calc_fis import controlla, COSTANTI
from calc_risultati import Risultati

ris = Risultati(Path(__file__).resolve().parent.parent, "A")
g0 = COSTANTI["g"]["valore"]
sT10 = 0.2                                                    # s, tempo di reazione sul tempo di 10 oscillazioni

# ---------- esercizio 1: otto misure di T10 con L = 0,800 m ----------
rip = np.array([17.94, 18.32, 17.94, 18.02, 18.08, 18.09, 18.17, 18.03])
m = lab.misura(rip)
media, semi = m["media"], m["semidispersione"]
controlla("semidispersione", semi, (rip.max() - rip.min()) / 2, 1e-12)
vT10, eT10, tT10 = lab.arrotonda(media, semi)
T, sT = media / 10, semi / 10
vT, eT, tT = lab.arrotonda(T, sT)
ris.num("media_T10", media, "s", cifre=4)
ris.num("semi_T10", semi, "s", cifre=2)
ris.incertezza("T10_ris", media, semi, "s")
ris.incertezza("T_ris", T, sT, "s")
ris.num("n_rip", len(rip), "", cifre=1)
ris.num("somma_rip", rip.sum(), "s", cifre=5)
ris.num("min_rip", rip.min(), "s", cifre=4)
ris.num("max_rip", rip.max(), "s", cifre=4)
ris.num("s_rip", m["s"], "s", cifre=2)
ris.num("sigma_media", m["incertezza_A"], "s", cifre=2)       # secondo metodo: deviazione standard della media
assert abs(m["incertezza_A"] - np.std(rip, ddof=1) / math.sqrt(len(rip))) < 1e-12
ris.num("eps10", 100 * sT10 / media, r"\percent", cifre=2)    # incertezza relativa con 10 oscillazioni
ris.num("eps1", 100 * sT10 / T, r"\percent", cifre=2)         # stessa incertezza sul tempo di una sola oscillazione
ris.num("sT10", sT10, "s", cifre=2)
ris.num("rapp_semi", semi / sT10, "", cifre=2)
assert semi < sT10

# ---------- esercizio 2: T^2 in funzione di L ----------
L = np.array([0.200, 0.400, 0.600, 0.800, 1.000])
T10 = np.array([9.15, 12.96, 15.72, 17.98, 20.24])
p = lab.pendolo(L, T10, sT10)                                 # via 1: ricetta della skill (regressione pesata, g con incertezza)
Tm = T10 / 10
sTm = np.full(5, sT10 / 10)
T2 = Tm**2
sT2 = 2 * Tm * sTm
controlla("T2", T2, p["T2"], 1e-12)
controlla("sT2", sT2, p["sT2"], 1e-12)
r = lab.regressione(L, T2, sT2)                               # via 2: regressione pesata diretta in L, T^2
a, b, sa, sb = r["a"], r["b"], r["sa"], r["sb"]
g, sg = 4 * math.pi**2 / a, 4 * math.pi**2 * sa / a**2
controlla("g", g, p["g"], 1e-9)
controlla("sg", sg, p["sg"], 1e-9)
z, compat = lab.compatibilita(g, sg, g0)
assert compat and abs(b) > 2 * sb * 0 and 0.02 < b < 0.06
rn = lab.regressione(L, T2)                                   # secondo metodo: regressione senza pesi (foglio di calcolo)
g_np = 4 * math.pi**2 / rn["a"]
z_np, compat_np = lab.compatibilita(g_np, 4 * math.pi**2 * rn["sa"] / rn["a"] ** 2, g0)
assert compat_np and abs(g_np - g) < sg
ris.tex("tabella", "\n".join([
    "\\begin{tabular}{@{}ccccc@{}}\\toprule",
    "$L\\,(\\mathrm{m})$ & $T\\,(\\mathrm{s})$ & $\\sigma_T\\,(\\mathrm{s})$ & $T^2\\,(\\mathrm{s^2})$ & $\\sigma_{T^2}\\,(\\mathrm{s^2})$\\\\\\midrule",
    *(f"\\num{{{l:.3f}}} & \\num{{{t:.3f}}} & \\num{{{s:.3f}}} & \\num{{{q:.3f}}} & \\num{{{e:.3f}}}\\\\"
      for l, t, s, q, e in zip(L, Tm, sTm, T2, sT2)),
    "\\bottomrule\\end{tabular}"]))
ris.tex("grafico", lab.tikz_dati(L, T2, sT2, retta=(a, b), xlabel=r"$L\,(\mathrm{m})$", ylabel=r"$T^2\,(\mathrm{s^2})$",
                                 larghezza="0.62\\linewidth", altezza="6cm"))
ris.num("sT", sT10 / 10, "s", cifre=2)
ris.num("T_08", Tm[3], "s", cifre=4)
ris.num("sT2_08", sT2[3], r"\second\squared", cifre=2)
ris.incertezza("a", a, sa, "s^2/m")
ris.incertezza("b", b, sb, "s^2")
ris.num("a_valore", a, "s^2/m", cifre=3)
ris.num("b_valore", b, "s^2", cifre=2)
ris.incertezza("g", g, sg, "m/s^2")
ris.num("g_valore", g, "m/s^2", cifre=3)
ris.num("g_noto", g0, "m/s^2", cifre=3)
ris.num("diff_g", abs(g - g0), "m/s^2", cifre=2)
ris.num("z", z, "", cifre=2)
ris.num("chi2_rid", r["chi2"] / r["dof"], "", cifre=2)
ris.num("g_np", g_np, "m/s^2", cifre=3)
ris.num("z_np", z_np, "", cifre=2)
ris.num("z_b", abs(b) / sb, "", cifre=2)
delta = b * g / (4 * math.pi**2)                              # b = 4 pi^2 delta / g: lunghezza misurata in difetto di delta
ris.num("delta_L", 100 * delta, "cm", cifre=2)
ris.num("quattro_pi2", 4 * math.pi**2, "", cifre=4)
ris.num("L_max", L.max(), "m", cifre=3)
ris.num("T_max", Tm[-1], "s", cifre=4)
print(f"T = {tT} s; g = {g:.2f} ± {sg:.2f} m/s^2 (z = {z:.2f}); a = {a:.3f}, b = {b:.3f}; g senza pesi {g_np:.2f}; delta = {100 * delta:.2f} cm")
