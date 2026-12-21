"""Prova mista di quinta (120 min): circuito RL con dati misurati, volume di rotazione, f.e.m. indotta, distribuzione binomiale.
Ogni risultato è controllato per due vie (simbolica e numerica); i dati sono quelli scritti in prove/prova_A.tex.
Esecuzione: python3 scripts/calcoli.py esegui NN_NOME verifica_calcoli_A.py"""
import math
from pathlib import Path

import numpy as np
import sympy as sp

import calc_lab as lab
import calc_mat as mat
from calc_fis import controlla
from calc_risultati import Risultati

ris = Risultati(Path(__file__).resolve().parent.parent, "A")
t, x = sp.symbols("t x", positive=True)

# ---------- problema: circuito RL (ε = 12,0 V, R = 40 Ω, L = 0,80 H, tolleranza di L 10%) ----------
eps, R, L = 12.0, 40.0, 0.80
tau = L / R                                                   # s
Iinf = eps / R                                                # A
i = sp.Function("i")
eq = sp.Eq(L * i(t).diff(t) + R * i(t), eps)                  # legge delle maglie: ε − L di/dt = R i
sol = mat.ode(eq, i(t), t, ics={i(0): 0})                     # via 1: dsolve verificata con checkodesol
it = Iinf * (1 - sp.exp(-t / tau))                            # via 2: funzione della consegna
assert sp.simplify(sol.rhs - it) == 0 and sp.simplify(L * it.diff(t) + R * it - eps) == 0 and it.subs(t, 0) == 0
ris.num("tau", tau * 1e3, "ms", cifre=3)
ris.num("Iinf", Iinf * 1e3, "mA", cifre=3)
ris.num("i_tau", float(it.subs(t, tau)) * 1e3, "mA", cifre=3)
ris.num("i_tau_perc", 100 * (1 - math.exp(-1)), r"\percent", cifre=3)
ris.num("di0", eps / L, "A/s", cifre=3)                       # i'(0) = ε/L
ris.num("rapp_tau", L / R, "s", cifre=2)
controlla("i'(0)", float(it.diff(t).subs(t, 0)), eps / L, 1e-9)
controlla("limite", float(sp.limit(it, t, sp.oo)), Iinf, 1e-12)
assert mat.derivata(it, t, 2).subs(t, 1) < 0 and mat.derivata(it, t, 1).subs(t, 1) > 0
ris.tex("grafico_i", mat.tikz_funzione(Iinf * (1 - sp.exp(-x / 20)), 0, 100, x, ylim=(0, 0.33), xlabel=r"$t\,(\mathrm{ms})$",
                                       ylabel=r"$i\,(\mathrm{A})$", punti=[(20, float(it.subs(t, tau)), r"$i(\tau)$")],
                                       larghezza="0.62\\linewidth", altezza="5.4cm"))
# energie fra 0 e 2τ
t2 = 2 * tau
E_gen, E_gen_n = mat.integrale_definito(eps * it, 0, t2, t)
E_res, E_res_n = mat.integrale_definito(R * it**2, 0, t2, t)
E_ind = L * it.subs(t, t2) ** 2 / 2
controlla("bilancio energetico", float(E_gen), float(E_res + E_ind), 1e-9)
controlla("E_gen numerica", float(E_gen), E_gen_n, 1e-8)
ris.num("E_gen", float(E_gen) * 1e3, "mJ", cifre=3)
ris.num("E_res", float(E_res) * 1e3, "mJ", cifre=3)
ris.num("E_ind", float(E_ind) * 1e3, "mJ", cifre=3)
ris.num("i_2tau", float(it.subs(t, t2)) * 1e3, "mA", cifre=3)
ris.num("quota_ind", 100 * float(E_ind / E_gen), r"\percent", cifre=3)

# dati misurati (tempi in ms, correnti in mA), I∞ = 300 mA: i valori sono scritti in prove/prova_A.tex
tm = np.array([5, 10, 15, 20, 30, 40, 50.])
im = np.array([64, 113, 152, 179, 232, 258, 272.])
Iinf_m = 300.0
_, Y, _ = lab.linearizza(tm, 1 - im / Iinf_m, "log")
r = lab.regressione(tm, Y)
tau_m = -1 / r["a"]
s_tau = r["sa"] / r["a"] ** 2
tau_lsq = np.polyfit(tm, Y, 1)                                # seconda via: polyfit
controlla("pendenza", r["a"], tau_lsq[0], 1e-9)
L_m, s_L = tau_m * 1e-3 * R, s_tau * 1e-3 * R
assert abs(L_m - 0.826) < 5e-4 and abs(r["b"]) < 0.05
ris.tex("tabella_lin", "\n".join([
    "\\begin{tabular}{@{}c" + "c" * len(tm) + "@{}}\\toprule",
    "$t\\,(\\mathrm{ms})$ & " + " & ".join(f"\\num{{{a:g}}}" for a in tm) + "\\\\",
    "$y=\\ln(1-i/I_\\infty)$ & " + " & ".join(f"\\num{{{b:.3f}}}" for b in Y) + "\\\\\\bottomrule\\end{tabular}"]))
ris.tex("grafico_lin", lab.tikz_dati(tm, Y, retta=(r["a"], r["b"]), xlabel=r"$t\,(\mathrm{ms})$", ylabel=r"$\ln(1-i/I_\infty)$",
                                     larghezza="0.62\\linewidth", altezza="5.4cm"))
ris.num("pendenza", r["a"] * 1e3, r"\per\second", cifre=3)    # 1/ms -> 1/s
ris.num("intercetta", r["b"], "", cifre=2)
ris.incertezza("tau_m", tau_m, s_tau, "ms")
ris.incertezza("L_m", L_m, s_L, "H")
ris.num("L_scost", 100 * (L_m - L) / L, r"\percent", cifre=2)
ris.num("L_min", 0.9 * L, "H", cifre=2)
ris.num("L_max", 1.1 * L, "H", cifre=2)
assert 0.9 * L < L_m < 1.1 * L
ris.num("r2", r["r2"], "", cifre=4)

# ---------- quesito 1: volume del solido generato da f(x) = 1/sqrt(1+x^2) su [0, 2] attorno all'asse x ----------
f = 1 / sp.sqrt(1 + x**2)
V = mat.volume_rotazione(f, 0, 2, x)                          # via 1: ricetta della skill
assert sp.simplify(V - sp.pi * sp.atan(2)) == 0               # via 2: primitiva arctan x
Vcil = sp.pi * 1**2 * 2
ris.num("V", float(V), "", cifre=3)
ris.expr("V_exact", sp.pi * sp.atan(2))
ris.num("V_cil", float(Vcil), "", cifre=3)
ris.num("V_rapp", 100 * float(V / Vcil), r"\percent", cifre=3)
ris.num("f2", float(f.subs(x, 2)), "", cifre=3)
ris.tex("grafico_solido", mat.tikz_funzione(f, 0, 2, x, ylim=(0, 1.2), larghezza="0.62\\linewidth", altezza="5.4cm"))

# ---------- quesito 2: f.e.m. indotta in una bobina (N = 200, S = 50 cm², B(t) = B0 (t/T) e^{-t/T}, B0 = 0,40 T, T = 0,50 s) ----------
N, S, B0, T = 200.0, 50e-4, 0.40, 0.50
B = B0 * (t / T) * sp.exp(-t / T)
fi = B * S
fem = sp.simplify(-N * mat.derivata(fi, t))
assert sp.simplify(fem - N * S * B0 / T * (t / T - 1) * sp.exp(-t / T)) == 0
k = N * S * B0 / T
assert k == 0.8
t_zero = [float(s) for s in mat.risolvi(sp.Eq(fem, 0), t)]
t_staz = [float(s) for s in mat.risolvi(sp.Eq(fem.diff(t), 0), t)]
assert t_zero == [T] and abs(t_staz[0] - 2 * T) < 1e-12
e0, e_stazionario = float(fem.subs(t, 0)), float(fem.subs(t, 2 * T))
assert abs(e0) > abs(e_stazionario) and e_stazionario > 0 and sp.limit(fem, t, sp.oo) == 0
ris.num("fem0", abs(e0), "V", cifre=3)
ris.num("fem_T", T, "s", cifre=2)
ris.num("t_staz", 2 * T, "s", cifre=2)
ris.num("fem_staz", e_stazionario, "V", cifre=3)
ris.num("fem_rapp", abs(e_stazionario / e0), "", cifre=3)
ris.num("k_fem", k, "V", cifre=3)
ris.num("phi_max", float(fi.subs(t, T)) * 1e3, "mWb", cifre=3)
ris.num("N", N, "", cifre=3)

# ---------- quesito 3: distribuzione binomiale (n = 10, p = 0,70) ----------
n, p = 10, 0.70
b = mat.binomiale(n, p)
pk = b["P"]
p7 = sum(pk[7:])
controlla("P(X>=7)", p7, 1 - sum(pk[:7]), 1e-12)
mu, sigma = b["media"], math.sqrt(b["varianza"])
controlla("sigma", sigma, math.sqrt(n * p * (1 - p)), 1e-12)
ris.num("p7", p7, "", cifre=3)
ris.num("p7_compl", 1 - sum(pk[:7]), "", cifre=3)         # secondo metodo: evento complementare
ris.num("p7_perc", 100 * p7, r"\percent", cifre=3)
ris.num("mu", mu, "", cifre=2)
ris.num("sigma", sigma, "", cifre=3)
ris.num("p_k7", pk[7], "", cifre=3)
ris.num("p_max", max(pk), "", cifre=3)
ris.tex("tabella_binomiale", "\n".join([
    "\\begin{tabular}{@{}l" + "c" * (n + 1) + "@{}}\\toprule",
    "$k$ & " + " & ".join(str(a) for a in range(n + 1)) + "\\\\",
    "$P(X=k)$ & " + " & ".join(f"\\num{{{q:.4f}}}" for q in pk) + "\\\\\\bottomrule\\end{tabular}"]))
ris.tex("grafico_binomiale", "\n".join([
    "\\begin{tikzpicture}\\begin{axis}[ybar,bar width=0.55,width=0.62\\linewidth,height=5.4cm,xlabel={$k$},ylabel={$P(X=k)$},xmin=-0.7,xmax=10.7,ymin=0,"
    "xtick={0,1,2,3,4,5,6,7,8,9,10},grid=major,/pgf/number format/use comma]",
    "\\addplot[fill=gray!40] coordinates {" + " ".join(f"({a},{q:.4f})" for a, q in enumerate(pk)) + "};",
    "\\end{axis}\\end{tikzpicture}"]))
print(f"RL: tau {tau * 1e3:.1f} ms, tau_m {tau_m:.2f}±{s_tau:.2f} ms, L_m {L_m:.3f}±{s_L:.3f} H; V {float(V):.3f}; fem0 {abs(e0):.3f} V; P(X>=7) {p7:.4f}")
