"""Ricette per il laboratorio di fisica: misure e incertezze, propagazione, regressione, compatibilita', esperienze delle schede, grafici pgfplots.

Tutto e' deterministico (nessun generatore casuale senza seed). Le incertezze sono quelle del livello scolastico: tipo A (s/sqrt n), tipo B
(risoluzione/sqrt 12), semidispersione. Uso: `import calc_lab as lab`.
"""
import math

import numpy as np

from calc_fis import COSTANTI, ErroreCalcolo, controlla, pi

# ---------- misure e incertezze ----------


def misura(valori, risoluzione=None):
    """Media, deviazione standard campionaria, incertezza di tipo A (s/sqrt n), semidispersione e, se data la risoluzione, tipo B e combinata."""
    v = np.asarray(valori, float)
    n = len(v)
    r = dict(n=n, media=float(v.mean()), s=float(v.std(ddof=1)) if n > 1 else 0.0, semidispersione=float((v.max() - v.min()) / 2))
    r["incertezza_A"] = r["s"] / math.sqrt(n)
    if risoluzione is not None:
        r["incertezza_B"] = risoluzione / math.sqrt(12)
        r["incertezza"] = math.hypot(r["incertezza_A"], r["incertezza_B"])
    return r


def arrotonda(valore, errore):
    """Regola scolastica: incertezza con 1 cifra significativa (2 se la prima e' 1), valore alla stessa cifra decimale.
    Ritorna (valore, incertezza) come stringhe e il testo siunitx 'v +- e'."""
    from decimal import ROUND_HALF_UP, Decimal
    if errore <= 0:
        raise ErroreCalcolo("incertezza non positiva")
    d = Decimal(repr(float(errore)))
    e = d.adjusted()
    q = Decimal(1).scaleb(e - (1 if str(d.scaleb(-e))[0] == "1" else 0))
    E = d.quantize(q, rounding=ROUND_HALF_UP)
    if E.adjusted() > e:  # 0,096 -> 0,10: si passa a una cifra
        q = Decimal(1).scaleb(E.adjusted())
        E = d.quantize(q, rounding=ROUND_HALF_UP)
    V = Decimal(repr(float(valore))).quantize(q, rounding=ROUND_HALF_UP)
    return f"{V:f}", f"{E:f}", f"{V:f} +- {E:f}"


def propaga(formula, simboli, valori, sigme, mc=True, massima=False):
    """Incertezza di f(x1..xn) (sympy). Quadratica: sqrt(sum (df/dxi * si)^2); massima=True: somma dei valori assoluti.
    Controllo Monte Carlo (seed fisso, 200000 estrazioni gaussiane): scarto < 3% della incertezza quadratica. Ritorna (valore, incertezza)."""
    import sympy as sp
    sub = dict(zip(simboli, valori))
    f0 = float(formula.subs(sub))
    parz = [abs(float(sp.diff(formula, s).subs(sub))) * sg for s, sg in zip(simboli, sigme)]
    quad = math.sqrt(sum(p * p for p in parz))
    if mc and not massima:
        rng = np.random.default_rng(12345)
        campioni = [rng.normal(v, sg, 200000) for v, sg in zip(valori, sigme)]
        mcs = float(np.std(sp.lambdify(simboli, formula, "numpy")(*campioni)))
        if abs(mcs - quad) > 0.03 * quad:
            raise ErroreCalcolo(f"propagazione: quadratica {quad} e Monte Carlo {mcs} divergono (non linearita' forte?)")
    return f0, sum(parz) if massima else quad


def compatibilita(a, sa, b, sb=0.0, soglia=2.0):
    """z = |a - b| / sqrt(sa^2 + sb^2): compatibili se z < soglia (default 2). Ritorna (z, compatibile)."""
    z = abs(a - b) / math.hypot(sa, sb)
    return z, bool(z < soglia)


# ---------- regressione ----------


def regressione(x, y, sy=None):
    """Retta y = a x + b. Senza sy: minimi quadrati con errori da residui; con sy (incertezze su y): minimi quadrati pesati, errori dalla matrice di covarianza.
    Ritorna a, b, sa, sb, cov_ab, chi2, chi2_rid, dof, r2, residui. Controllo con np.polyfit (seconda via)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    w = np.ones(n) if sy is None else 1 / np.asarray(sy, float) ** 2
    S, Sx, Sy, Sxx, Sxy = w.sum(), (w * x).sum(), (w * y).sum(), (w * x * x).sum(), (w * x * y).sum()
    D = S * Sxx - Sx**2
    a, b = (S * Sxy - Sx * Sy) / D, (Sxx * Sy - Sx * Sxy) / D
    controlla("pendenza (polyfit)", a, np.polyfit(x, y, 1, w=np.sqrt(w))[0], 1e-9, 1e-12)
    res = y - (a * x + b)
    chi2 = float((w * res**2).sum())
    dof = n - 2
    scala = 1.0 if sy is not None else chi2 / dof  # senza incertezze: varianza stimata dai residui
    sa, sb, cov = math.sqrt(scala * S / D), math.sqrt(scala * Sxx / D), -scala * Sx / D
    r2 = 1 - float((res**2).sum()) / float(((y - y.mean()) ** 2).sum())
    return dict(a=float(a), b=float(b), sa=sa, sb=sb, cov_ab=float(cov), chi2=chi2, chi2_rid=chi2 / dof if sy is not None else None,
                dof=dof, r2=r2, residui=res)


def regressione_xy(x, y, sx, sy, iterazioni=20):
    """Retta con incertezza su entrambe le variabili (varianza efficace): sy_eff^2 = sy^2 + (a sx)^2, iterata fino a convergenza di a.
    Ritorna il dizionario di regressione() con le incertezze efficaci in 'sy_eff'."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    sx, sy = np.broadcast_to(np.asarray(sx, float), x.shape), np.broadcast_to(np.asarray(sy, float), x.shape)
    a, eff = regressione(x, y)["a"], sy
    for _ in range(iterazioni):
        eff = np.hypot(sy, a * sx)
        r = regressione(x, y, eff)
        if abs(r["a"] - a) < 1e-12 * max(1, abs(a)):
            break
        a = r["a"]
    r["sy_eff"] = eff
    return r


def linearizza(x, y, tipo, sy=None):
    """Trasformazioni per linearizzare: 'quadrato' (y^2), 'log' (ln y), 'loglog', 'reciproco' (1/x). Ritorna (X, Y, sY)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    sy = None if sy is None else np.asarray(sy, float)
    if tipo == "quadrato":
        return x, y**2, None if sy is None else 2 * y * sy
    if tipo == "log":
        return x, np.log(y), None if sy is None else sy / y
    if tipo == "loglog":
        return np.log(x), np.log(y), None if sy is None else sy / y
    if tipo == "reciproco":
        return 1 / x, y, sy
    raise ValueError(tipo)


def simula(modello, x, sigma, seed=2026):
    """Dati fittizi riproducibili: modello(x) + rumore gaussiano di deviazione sigma (scalare o per punto)."""
    x = np.asarray(x, float)
    return modello(x) + np.random.default_rng(seed).normal(0, sigma, len(x))


# ---------- esperienze delle schede ----------


def pendolo(L, T10, sT10=0.2):
    """Pendolo semplice: T = T10/10 con incertezza sT10/10, T^2 = (4 pi^2/g) L + b. Ritorna regressione e g con incertezza e compatibilita' con g di riferimento."""
    L, T = np.asarray(L, float), np.asarray(T10, float) / 10
    sT = sT10 / 10
    X, Y, sY = linearizza(L, T, "quadrato", np.full(len(T), sT))
    r = regressione(X, Y, sY)
    g, sg = 4 * pi**2 / r["a"], 4 * pi**2 * r["sa"] / r["a"] ** 2
    z, ok = compatibilita(g, sg, COSTANTI["g"]["valore"])
    return dict(regressione=r, g=g, sg=sg, z=z, compatibile=ok, T2=Y, sT2=sY)


def boyle(p, V):
    """Boyle-Mariotte: V = nRT/p, quindi V in funzione di 1/p e' una retta per l'origine; ritorna regressione e prodotti pV (media e scarto relativo)."""
    p, V = np.asarray(p, float), np.asarray(V, float)
    r = regressione(1 / p, V)
    pv = p * V
    return dict(regressione=r, pV=float(pv.mean()), dispersione_relativa=float(pv.std(ddof=1) / pv.mean()))


def zero_assoluto(T_celsius, y):
    """Charles (V) o Gay-Lussac (p): y = a T + b, zero assoluto T0 = -b/a con incertezza propagata includendo la covarianza di a e b."""
    r = regressione(T_celsius, y)
    a, b = r["a"], r["b"]
    T0 = -b / a
    sT0 = math.sqrt((r["sb"] / a) ** 2 + (b * r["sa"] / a**2) ** 2 - 2 * b * r["cov_ab"] / a**3)
    z, ok = compatibilita(T0, sT0, -273.15)
    return dict(regressione=r, T0=T0, sT0=sT0, z=z, compatibile=ok)


def calore_lavoro(lavoro_J, calore_cal):
    """Equivalente meccanico della caloria: calore (cal) = a * lavoro (J); J/cal = 1/a, riferimento 4,186 J/cal."""
    r = regressione(lavoro_J, calore_cal)
    eq, seq = 1 / r["a"], r["sa"] / r["a"] ** 2
    z, ok = compatibilita(eq, seq, 4.186)
    return dict(regressione=r, J_per_cal=eq, s=seq, z=z, compatibile=ok)


def balmer(lam_m, n):
    """Righe di Balmer: 1/lambda = R (1/4 - 1/n^2); R dalla regressione e compatibilita' con la costante di Rydberg."""
    lam, n = np.asarray(lam_m, float), np.asarray(n, float)
    r = regressione(1 / 4 - 1 / n**2, 1 / lam)
    z, ok = compatibilita(r["a"], r["sa"], COSTANTI["R_inf"]["valore"])
    return dict(regressione=r, R=r["a"], sR=r["sa"], z=z, compatibile=ok)


def e_su_m(V, r, I, N, Rb, sV, sr, sI, sR=0.0):
    """Rapporto carica/massa dell'elettrone con le bobine di Helmholtz: B = (4/5)^(3/2) mu0 N I / Rb, e/m = 2 V / (B r)^2.
    Incertezza propagata; sR: incertezza sul raggio Rb delle bobine."""
    import sympy as sp
    Vs, rs, Is, Rs = sp.symbols("V r I R", positive=True)
    B = (sp.Rational(4, 5)) ** sp.Rational(3, 2) * COSTANTI["mu0"]["valore"] * N * Is / Rs
    return propaga(2 * Vs / (B * rs) ** 2, [Vs, rs, Is, Rs], [V, r, I, Rb], [sV, sr, sI, sR])


def carica_elementare(q, tolleranza=0.1):
    """Millikan: valore massimo di e per cui tutte le cariche sono multipli interi entro `tolleranza` (in unita' di e), poi minimi quadrati.
    La scansione parte dalla carica minima e scende: un sottomultiplo di e non puo' essere scelto al posto di e."""
    q = np.asarray(q, float)
    prova = np.linspace(q.min(), q.min() / 10, 6000)
    scarto = [float(np.abs(q / e - np.round(q / e)).max()) for e in prova]
    i = next((j for j, sc in enumerate(scarto) if sc <= tolleranza), int(np.argmin(scarto)))
    n = np.round(q / prova[i])
    e = float((n * q).sum() / (n * n).sum())
    return dict(e=e, n=n.astype(int).tolist(), residuo_rel=float(np.abs(q - n * e).max() / e))


def conservazione_qdm(m1, v1, m2, v2, u1, u2, sm=0.0, sv=0.0):
    """Rotaia a cuscino d'aria in una dimensione: q.d.m. totale prima e dopo con incertezze propagate e compatibilita'."""
    import sympy as sp
    a, b, c, d = sp.symbols("m1 v1 m2 v2", positive=True)
    pi_, spi = propaga(a * b + c * d, [a, b, c, d], [m1, v1, m2, v2], [sm, sv, sm, sv], mc=False)
    pf, spf = propaga(a * b + c * d, [a, b, c, d], [m1, u1, m2, u2], [sm, sv, sm, sv], mc=False)
    z, ok = compatibilita(pi_, spi, pf, spf)
    return dict(p_iniziale=pi_, s_iniziale=spi, p_finale=pf, s_finale=spf, z=z, compatibile=ok)


# ---------- grafici pgfplots (codice senza righe vuote, da registrare con Risultati.tex) ----------

def _g(v):
    return f"{v:.6g}"


def tikz_dati(x, y, sy=None, retta=None, xlabel="", ylabel="", larghezza="0.9\\linewidth", altezza="7cm"):
    """Grafico dei dati con barre di errore su y e, se data, retta (a, b) di regressione. Il separatore decimale segue la lingua del documento."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    righe = [f"\\begin{{tikzpicture}}\\begin{{axis}}[width={larghezza},height={altezza},grid=both,xlabel={{{xlabel}}},ylabel={{{ylabel}}},",
             "scaled ticks=false,/pgf/number format/use comma,/pgf/number format/1000 sep={}]"]
    if sy is None:
        righe.append("\\addplot+[only marks] coordinates {" + " ".join(f"({_g(a)},{_g(b)})" for a, b in zip(x, y)) + "};")
    else:
        righe.append("\\addplot+[only marks,error bars/.cd,y dir=both,y explicit] coordinates {"
                     + " ".join(f"({_g(a)},{_g(b)}) +- (0,{_g(e)})" for a, b, e in zip(x, y, np.asarray(sy, float))) + "};")
    if retta:
        a, b = retta
        pad = 0.05 * (x.max() - x.min())
        righe.append(f"\\addplot[no marks,thick,domain={_g(x.min() - pad)}:{_g(x.max() + pad)}] {{{_g(a)}*x+({_g(b)})}};")
    return "\n".join(righe + ["\\end{axis}\\end{tikzpicture}"])


def tikz_istogramma(dati, intervalli, xlabel="", ylabel="conteggi"):
    """Istogramma (pgfplots ybar interval) con `intervalli` classi uguali."""
    n, bordi = np.histogram(np.asarray(dati, float), bins=intervalli)
    coord = " ".join(f"({_g(b)},{int(c)})" for b, c in zip(bordi[:-1], n)) + f" ({_g(bordi[-1])},0)"
    return (f"\\begin{{tikzpicture}}\\begin{{axis}}[ybar interval,xlabel={{{xlabel}}},ylabel={{{ylabel}}},ymin=0,/pgf/number format/use comma]\n"
            f"\\addplot coordinates {{{coord}}};\n\\end{{axis}}\\end{{tikzpicture}}")
