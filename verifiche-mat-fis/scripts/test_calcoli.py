"""Check dei calcoli automatici: python scripts/test_calcoli.py (richiede sympy; pdflatex facoltativo; nessun dato reale)"""
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import sympy as sp

import calc_fis as fis
import calc_lab as lab
import calc_mat as mat
import calc_risultati as cr
import calc_varianti as var
import calcoli
import cartelle
from calc_mat import x, y

AQUI = Path(__file__).parent


def solleva(f, *a, **k):
    try:
        f(*a, **k)
    except fis.ErroreCalcolo:
        return True
    return False


# ---------- cifre significative e arrotondamento ----------
assert cr.sig(9.7342, 3) == "9.73" and cr.sig(140.07, 3) == "140" and cr.sig(9.996, 3) == "10.0" and cr.sig(1.5, 3) == "1.50"
assert cr.sig(6.67e-11, 3) == "6.67e-11" and cr.sig(1234567, 3) == "1.23e6" and cr.sig(0.00512, 2) == "0.0051"
assert lab.arrotonda(9.7342, 0.0614)[2] == "9.73 +- 0.06" and lab.arrotonda(9.7342, 0.0962)[2] == "9.7 +- 0.1" and lab.arrotonda(9.73, 0.19)[2] == "9.73 +- 0.19"
assert cr.normalizza("9{,}730") == "9.73" and cr.normalizza("1e-05") == "1e-5"

# ---------- costanti: coincidono con supporti_fisica.md ----------
md = (AQUI.parent / "references" / "supporti_fisica.md").read_text(encoding="utf-8")
for chiave in (r"9\{,\}81", r"8\{,\}99\\times10\^9", r"8\{,\}85\\times10\^\{-12\}", r"3\\times10\^8", r"4\\pi\\times10\^\{-7\}"):
    assert re.search(chiave, md), chiave
assert fis.COSTANTI["g"]["valore"] == 9.81 and fis.COSTANTI["k_coulomb"]["valore"] == 8.99e9 and fis.COSTANTI["eps0"]["valore"] == 8.85e-12
assert fis.COSTANTI["c"]["valore"] == 3e8 and fis.uguali(fis.COSTANTI["mu0"]["valore"], 4 * math.pi * 1e-7)

# ---------- ricette: ogni funzione citata esiste, ogni sigla e' in una scheda ----------
R, S = calcoli.ricette(), cartelle.sigle_schede()
moduli = dict(mat=mat, fis=fis, lab=lab)
for sigla, fs in R.items():
    assert sigla in S, f"sigla {sigla} assente dalle schede"
    for f in fs:
        m, n = f.split(".")
        assert callable(getattr(moduli[m], n, None)), f"ricetta {f} inesistente"
assert len(R) > 230

# ---------- matematica: risultati noti e controlli che scattano ----------
assert mat.risolvi(x**2 - 5 * x + 6) == sp.FiniteSet(2, 3)
assert mat.disequazione((x - 1) / (x + 2) > 0) == sp.Union(sp.Interval.open(-sp.oo, -2), sp.Interval.open(1, sp.oo))
assert mat.dominio(sp.sqrt(x - 1) / (x - 3)) == sp.Union(sp.Interval.Ropen(1, 3), sp.Interval.open(3, sp.oo))
assert mat.derivata(x**3 * sp.exp(-x)) == 3 * x**2 * sp.exp(-x) - x**3 * sp.exp(-x)
assert mat.integrale(x * sp.sin(x)) == sp.sin(x) - x * sp.cos(x)
assert mat.integrale_definito(sp.exp(-x**2), -sp.oo, sp.oo)[0] == sp.sqrt(sp.pi)
assert mat.limite(sp.sin(x) / x, 0) == 1 and mat.limite((1 + 1 / x)**x, sp.oo) == sp.E and mat.limite(1 / x, 0, "-") == -sp.oo
st = mat.studio_funzione(x**3 - 3 * x)
assert st["parita"] == "dispari" and st["estremi"] == [(-1, 2, "massimo"), (1, -2, "minimo")] and st["flessi"] == [(0, 0)]
assert mat.asintoti((x**2 + 1) / (x - 1)) == {"verticali": [1], "orizzontali_obliqui": [(sp.oo, 1, 1), (-sp.oo, 1, 1)]}
assert mat.retta_per_punti((1, 2), (3, 8)) == (3, -1, -1) and mat.area_triangolo((0, 0), (4, 0), (1, 3)) == 6
assert mat.distanza_punto_retta((0, 0), (3, -1, 5)) == sp.sqrt(10) / 2
assert sorted(mat.tangenti_da_punto(y - x**2, (1, -3)), key=str) == sorted([2 * x + y + 1, -6 * x + y + 9], key=str)
assert len(mat.tangenti_da_punto(x**2 + y**2 - 4, (2, 5))) == 2  # una verticale e una obliqua
assert mat.k_per_punto(mat.fascio(x + y - 1, x - y), (2, 3)) == [4]
assert mat.circonferenza_3p((0, 0), (4, 0), (0, 2))[2] == sp.sqrt(5)
f_ = sp.Function("f")
assert mat.ode(f_(x).diff(x) - f_(x), f_(x), x, ics={f_(0): 2}) == sp.Eq(f_(x), 2 * sp.exp(x))
assert abs(mat.bisezione(lambda z: z * z - 2, 1, 2)[0] - math.sqrt(2)) < 1e-9 and mat.newton(lambda z: z * z - 2, lambda z: 2 * z, 1)[1] < 8
assert mat.volume_rotazione(sp.sqrt(x), 0, 4) == 8 * sp.pi and mat.triangolo(3, 4, 5)["area"] == 6
assert mat.solido("sfera", r=2)["V"] == 32 * sp.pi / 3 and mat.bayes([0.3, 0.7], [0.9, 0.2])["posteriori"][0] == mat.Fraction(27, 41)
assert mat.indici([2, 4, 4, 4, 5, 5, 7, 9])["sigma_popolazione"] == 2.0 and abs(mat.binomiale(5, 0.3, 2)["P"] - 0.3087) < 1e-12
assert mat.trasforma((1, 2), "simmetria_assiale", a=1, b=-1, c=0) == (2, 1) and mat.radici_complesse(8, 3)[0] == 2
# controlli che devono scattare: un errore non passa in silenzio
assert mat.dominio(1 / x + sp.sqrt(x)) == sp.Interval.open(0, sp.oo)
assert solleva(mat.retta_per_punti, (0, 0), (0, 0))  # punti coincidenti: nessuna retta
assert solleva(mat.distribuzione_discreta, {0: 0.5, 1: 0.6}) and solleva(mat.sistema_lineare, [[1, 2], [2, 4]], [1, 2])
assert solleva(mat.triangolo, 1, 2, 5) and solleva(mat.bisezione, lambda z: z * z + 1, 0, 1)
assert not mat.equivalenti(x + 1, x + 2) and mat.equivalenti((x + 1) ** 2, x**2 + 2 * x + 1)

# ---------- fisica: modelli con invarianti, unita' e derivazione ----------
m_, v_, E_, h_, g_ = sp.symbols("m v E h g", positive=True)
assert fis.verifica_dimensioni(m_ * v_**2 / 2, {m_: "kg", v_: "m/s"}, "J") and solleva(fis.verifica_dimensioni, m_ * v_, {m_: "kg", v_: "m/s"}, "J")
assert fis.verifica_dimensioni(2 * sp.pi * sp.sqrt(m_ / g_), {m_: "m", g_: "m/s^2"}, "s")
assert fis.converti(5, "kg*m/s^2", "N") == 5 and solleva(fis.converti, 1, "kg", "m")
assert fis.ricava(sp.Eq(E_, m_ * g_ * h_), h_) == E_ / (g_ * m_) and abs(fis.valuta(E_ / (g_ * m_), E=10, m=2) - 10 / (2 * 9.81)) < 1e-12
assert fis.stessa_formula(m_ * v_**2 / 2, v_ * v_ * m_ / 2) and not fis.stessa_formula(m_ * v_, m_ * v_**2)
u = fis.urto_1d(0.5, 4, 1.5, 0, 0)
assert fis.uguali(u["u1"], 1) and fis.uguali(u["dissipata"], 3) and fis.uguali(fis.urto_1d(2, 4, 3, 0)["u1"], -0.8)
assert fis.uguali(fis.urto_obliquo(1, [2, 0], 1, [0, 0], [1, 1])["u1"], [1, -1])
mp_ = fis.moto_parabolico(20, math.radians(30), 5)
assert abs(mp_["t_volo"] - 2.4541) < 1e-3 and abs(mp_["hmax"] - 10.0968) < 1e-3
s0 = fis.gas(1, 1e5, 0.0224)
a_ = fis.trasformazione(s0, "isobara", V=0.0448); b_ = fis.trasformazione(a_, "isocora", T=s0["T"]); c_ = fis.trasformazione(b_, "isoterma", V=0.0224)
assert fis.uguali(c_["T"], s0["T"]) and solleva(fis.ciclo, [a_, b_])  # ciclo non chiuso: dS != 0
assert fis.uguali(fis.rotolamento_discesa("sfera", 1.0), math.sqrt(2 * 9.81 / 1.4))
assert abs(fis.gravita(5.97e24, 6.78e6)["T"] - 5559) < 2 and fis.uguali(fis.energia_relativistica(9.11e-31, 1.8e8)["gamma"], 1.25)
assert solleva(fis.composizione_velocita, 3e8, 1) and solleva(fis.plausibile, "velocita_pedone", 30)
assert abs(fis.rydberg_lunghezza_onda(3, 2) - 656.3e-9) < 1e-9 and fis.uguali(fis.decadimento(1000, 5, 5)["N"], 500)
assert fis.uguali(fis.lente_sottile(0.3, 0.1)["q"], 0.15) and fis.uguali(fis.kirchhoff([[10, -5], [-5, 15]], [10, 0]), [1.2, 0.4])
assert fis.uguali(fis.trasformatore(230, 1000, 100, 0.5)["I2"], 5) and solleva(fis.entropia_scambio, 100, 300, 400)
assert fis.fem_indotta(sp.Symbol("B") * sp.Symbol("t")**2, sp.Symbol("t")) == -2 * sp.Symbol("B") * sp.Symbol("t")

# ---------- laboratorio ----------
L = np.array([0.2, 0.4, 0.6, 0.8, 1.0])
T10 = lab.simula(lambda l: 10 * 2 * np.pi * np.sqrt(l / 9.81), L, 0.15)
assert (T10 == lab.simula(lambda l: 10 * 2 * np.pi * np.sqrt(l / 9.81), L, 0.15)).all()  # riproducibile
r = lab.pendolo(L, T10)
assert abs(r["g"] - 9.81) < 3 * r["sg"] and r["compatibile"]
retta = lab.regressione([1, 2, 3, 4], [2.1, 3.9, 6.2, 7.8], [0.1] * 4)
assert abs(retta["a"] - 1.94) < 1e-9 and retta["dof"] == 2 and retta["chi2_rid"] is not None
assert abs(lab.regressione([0, 1, 2, 3], [1, 3, 5, 7])["a"] - 2) < 1e-12
assert lab.misura([9.81, 9.79, 9.84, 9.80], 0.01)["n"] == 4
xy = lab.regressione_xy([1, 2, 3, 4], [2.1, 3.9, 6.2, 7.8], 0.1, 0.1)  # sigma costanti: stessa pendenza, incertezza per sqrt(1 + a^2)
assert abs(xy["a"] - retta["a"]) < 1e-9 and abs(xy["sa"] / retta["sa"] - np.hypot(1, retta["a"])) < 1e-9
em = lab.e_su_m(250, 0.05, 1.37, 130, 0.15, 0, 0, 0, sR=0.0015)  # solo l'1% sul raggio delle bobine: 2% su e/m
assert abs(em[0] - 1.759e11) < 2e9 and abs(em[1] / em[0] - 0.02) < 1e-9
Vs, Ys = sp.symbols("V Y", positive=True)
v0, s0_ = lab.propaga(Vs * Ys**2, [Vs, Ys], [2, 3], [0.05, 0.1])
assert v0 == 18 and abs(s0_ - 1.2816) < 1e-3
T = np.array([0, 20, 40, 60, 80.])
assert lab.zero_assoluto(T, lab.simula(lambda t: 100 * (1 + t / 273.15), T, 0.3))["compatibile"]
ce = lab.carica_elementare([3.2e-19, 4.8e-19, 8.0e-19, 8.0e-19 + 3.2e-19 * 2, 1.6e-19 * 5])
assert abs(ce["e"] - 1.6e-19) < 1e-21 and ce["n"] == [2, 3, 5, 9, 5]
n_ = np.array([3, 4, 5, 6])
assert lab.balmer(lab.simula(lambda n: 1 / (1.097e7 * (0.25 - 1 / n**2)), n_, 3e-9), n_)["compatibile"]
assert lab.compatibilita(9.7, 0.1, 9.81, 0.0)[1] is True and lab.compatibilita(9.2, 0.1, 9.81)[1] is False
g1 = lab.tikz_dati([1, 2, 3], [2, 4.1, 6], [0.1] * 3, (2, 0), "$x$", "$y$")
assert "error bars" in g1 and "\n\n" not in g1 and "#" not in g1

# ---------- varianti e distrattori ----------
d1 = var.cerca_dati(lambda rng: dict(a=rng.randint(1, 9), b=rng.randint(1, 9)), lambda d: var.pulito(sp.Rational(d["a"] + d["b"], 4)), 3, seed=1)
assert d1 == var.cerca_dati(lambda rng: dict(a=rng.randint(1, 9), b=rng.randint(1, 9)), lambda d: var.pulito(sp.Rational(d["a"] + d["b"], 4)), 3, seed=1) and len(d1) == 3
assert solleva(var.cerca_dati, lambda rng: {"a": 1}, lambda d: False, tentativi=50)
o1, o2 = var.onere([x**2 - 4 * x + 3, sp.Rational(1, 2)]), var.onere([x**2 - 6 * x + 5, sp.Rational(1, 2)])
assert var.confronta_onere(o1, o2)[0] and not var.confronta_onere(o1, var.onere([x**5 + x**4 + x**3 + 1234567 * x, sp.Rational(1, 2)]))[0]
M_, V_ = sp.symbols("m v", positive=True)
q, sp_ = var.domanda("Energia cinetica?", M_ * V_**2 / 2, {M_: 2, V_: 3})
assert q["versioni"][0]["corretta"] == "9" and len(set(q["versioni"][0]["errate"]) | {"9"}) == 4 and len(sp_) == 3
q2, _ = var.domanda("v?", M_ * V_, {M_: 2, V_: 5}, extra={"somma": M_ + V_})
assert "7" in q2["versioni"][0]["errate"] and q2["versioni"][0]["corretta"] == "10"

# ---------- giro completo: risultati -> applica -> lint -> compilazione ----------
with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "calcoli", "prova")
    import json
    progetto = c / "progetto.json"
    progetto.write_text(json.dumps({**cartelle.progetto(c), "risultati_condivisi": True}))
    ris = cr.Risultati(c)
    ris.num("es1.V", u["u1"], "m/s", 3)
    ris.incertezza("lab.g", r["g"], r["sg"], "m/s^2")
    ris.expr("es2.f", sp.Rational(1, 2) * M_ * V_**2)
    ris.tex("grafico", g1)
    assert ris.d["es1.V"]["tex"] == r"\SI{1.00}{m/s}" and r"\SI{" in ris.d["lab.g"]["tex"] and "\\frac" in ris.d["es2.f"]["tex"]
    try:
        ris.num("chiave sbagliata", 1)
        raise SystemExit("chiave non valida accettata")
    except ValueError:
        pass
    try:
        ris.tex("k", "riga\n\nvuota")
        raise SystemExit("codice con riga vuota accettato")
    except ValueError:
        pass
    (c / "prove/prova_A.tex").write_text(r"\begin{document} Una massa di \SI{4.7}{kg} urta... \end{document}")
    base = (r"\documentclass{article}\usepackage{siunitx,tikz,pgfplots,amsmath}\pgfplotsset{compat=1.16}\sisetup{output-decimal-marker={,},separate-uncertainty}" "\n"
            r"\begin{document}Velocita' $v=\ris{es1.V}$, $g=\ris{lab.g}$, $\ris{es2.f}$. \ris{grafico}" "\n"
            r"Giusto: $4{,}7$ e $2$. Errato: $9{,}73$ e $\SI{7.77}{m}$." "\n" r"Esente: $5{,}55$ % ok-numeri" "\n" r"\end{document}")
    p = cartelle.percorso(c, "correttore", "A", crea=True)
    p.write_text(base, encoding="utf-8")
    tex, manca, inutili = cr.applica(base, ris)
    assert not manca and not inutili and cr.INIZIO in tex and tex.count("\\expandafter\\gdef") == 4
    tex2, _, _ = cr.applica(tex, ris)
    assert tex2 == tex  # idempotente: il blocco si sostituisce, non si accumula
    assert cr.applica(base.replace("es1.V", "es9.X"), ris)[1] == ["es9.X"]
    ok = cr.numeri_ammessi(ris, "una massa di \\SI{4.7}{kg}")
    orfani = cr.lint(tex, ok)
    assert "4.7" not in orfani  # dato del testo della prova
    assert "7.77" in orfani, orfani  # numero scritto a mano e assente dai calcoli
    assert "5.55" not in orfani and "2" not in orfani  # '% ok-numeri' e interi piccoli
    if shutil.which("pdflatex"):
        p.write_text(tex, encoding="utf-8")
        rr = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", p.name], cwd=p.parent, capture_output=True, text=True)
        assert rr.returncode == 0, rr.stdout[-800:]
        p.write_text(tex.replace(r"\ris{es1.V}", r"\ris{inesistente}"), encoding="utf-8")
        rr = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", p.name], cwd=p.parent, capture_output=True, text=True)
        assert rr.returncode != 0 and "Risultato mancante" in rr.stdout  # chiave inesistente: errore LaTeX, non testo vuoto
        for e in ("aux", "log", "pdf"):
            p.with_suffix(f".{e}").unlink(missing_ok=True)
    # CLI: esegui, applica, lint, ricette
    cli = lambda *a: subprocess.run([sys.executable, str(AQUI / "calcoli.py"), *map(str, a)], capture_output=True, text=True)
    (c / "calcoli/verifica_calcoli.py").write_text("import calc_fis\ncalc_fis.controlla('x', 1, 2)\n", encoding="utf-8")
    assert cli("esegui", c).returncode != 0  # un controllo fallito blocca il flusso
    (c / "calcoli/verifica_calcoli.py").write_text(
        "from pathlib import Path\nimport sympy as sp\nfrom calc_risultati import Risultati\nr = Risultati(Path(__file__).resolve().parent.parent)\n"
        "r.num('es1.V', 1.0, 'm/s', 3)\nr.incertezza('lab.g', 9.73, 0.06, 'm/s^2')\nr.expr('es2.f', sp.Symbol('m') * sp.Symbol('v')**2 / 2)\n"
        "r.tex('grafico', '\\\\fbox{g}')\nr.num('stale', 1)\nprint('ok')\n", encoding="utf-8")
    assert cli("esegui", c).returncode == 0 and (c / "calcoli/esito.txt").read_text().strip().startswith("ok")
    (c / "calcoli/verifica_calcoli.py").write_text(
        (c / "calcoli/verifica_calcoli.py").read_text().replace("r.num('stale', 1)\n", ""), encoding="utf-8")
    assert cli("esegui", c).returncode == 0 and "stale" not in (c / "calcoli/risultati.json").read_text()  # niente chiavi vecchie
    p.write_text(base, encoding="utf-8")
    assert cli("applica", c, "A").returncode == 0 and cr.INIZIO in p.read_text()
    assert cli("lint", c, "A").returncode == 1 and cli("lint", c, "A", "--avviso").returncode == 0 and (c / "controlli/lint_A.txt").is_file()
    (c / "registri/evidenze_A.json").write_text('[{"Sigla argomento": "eq_2grado"}, {"Sigla argomento": "logica"}, {"Sigla argomento": "xx"}]')
    out = cli("ricette", c, "A").stdout
    assert "eq_2grado: mat.risolvi" in out and "logica: sigla delle schede senza ricetta" in out and "xx: sigla non delle schede" in out
    script_b = c / "calcoli/verifica_calcoli_B.py"
    programma = (c / "calcoli/verifica_calcoli.py").read_text()
    script_b.write_text(programma)
    assert cli("esegui", c, script_b.name, "--versione", "B").returncode == 0
    script_b.write_text(programma.replace("r.num('es1.V', 1.0, 'm/s', 3)", ""))
    assert cli("esegui", c, script_b.name).returncode == 0
    assert "es1.V" not in cr.Risultati.leggi_versione(c, "B").d
    script_b.write_text(programma + "assert False\n")
    assert cli("esegui", c, script_b.name).returncode
    assert cli("lint", c, "B").returncode and cli("applica", c, "B").returncode
    assert "es1.V" in cr.Risultati.leggi_versione(c, "A").d
    assert not cartelle.verifica(c), cartelle.verifica(c)  # lo schema resta in regola: calcoli/ e controlli/ sono liberi
print("ok")
