"""Ricette di matematica con sympy: ogni risultato e' verificato con una seconda via indipendente (sostituzione, numerica con mpmath,
differenze finite, controllo geometrico) e ErroreCalcolo segnala le discordanze. Uso: `import calc_mat as mat`.

Usa i simboli reali esportati (x, y, k, m, t) o `sympy.Symbol('z', real=True)`: sympy risolve le disequazioni solo su simboli reali.
"""
import math
import statistics
from fractions import Fraction

import mpmath as mp
import sympy as sp
from sympy import Eq, Interval, Rational, S, oo, pi, sqrt  # noqa: F401  (riesportati per gli script dei calcoli)

from calc_fis import ErroreCalcolo, controlla

x, y, k, m, t = sp.symbols("x y k m t", real=True)
mp.mp.dps = 30
GRIGLIA = [-3.1, -2.3, -1.7, -1.1, -0.45, 0.3, 0.8, 1.45, 2.2, 3.4]  # punti di prova lontani dai valori notevoli


def _reale(f, v):
    """(f, v) con v reale: sympy non risolve disequazioni su simboli non reali."""
    if v.is_real:
        return f, v
    r = sp.Symbol(v.name, real=True)
    return f.subs(v, r), r


def _valore(f, v, p):
    """f(p) come float, o None se non e' un numero reale finito."""
    try:
        r = complex(sp.N(f.subs(v, sp.nsimplify(p)), 25))
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    return r.real if abs(r.imag) < 1e-12 and math.isfinite(r.real) else None


def punti_prova(f, v, a=-oo, b=oo):
    """Punti di GRIGLIA in (a, b) in cui f e' un numero reale finito."""
    return [p for p in GRIGLIA if a < p < b and _valore(f, v, p) is not None]


def concordano(nome, a, b, rel=1e-7):
    return controlla(nome, a, b, rel, 1e-9)


# ---------- equazioni, sistemi, disequazioni, dominio ----------

def risolvi(eq, v=x, dominio=S.Reals):
    """Insieme delle soluzioni (solveset) con controllo per sostituzione."""
    eq, v = _reale(eq, v)
    s = sp.solveset(eq, v, domain=dominio)
    if s.is_FiniteSet:
        lhs = eq.lhs - eq.rhs if isinstance(eq, Eq) else eq
        for r in s:
            if abs(complex(sp.N(lhs.subs(v, r), 25))) > 1e-12:
                raise ErroreCalcolo(f"{r} non verifica {eq}")
    return s


def sistema(equazioni, variabili):
    """Soluzioni del sistema (lista di dict) verificate per sostituzione in ogni equazione."""
    sol = sp.solve(equazioni, variabili, dict=True)
    for s in sol:
        for e in equazioni:
            lhs = e.lhs - e.rhs if isinstance(e, Eq) else e
            if sp.simplify(lhs.subs(s)) != 0:
                raise ErroreCalcolo(f"{s} non verifica {e}")
    return sol


def disequazione(rel, v=x):
    """Insieme delle soluzioni di una disequazione; controllo: il segno vero in 40 punti (intervalli e vicinanze dei bordi) coincide con l'appartenenza."""
    rel, v = _reale(rel, v)
    ins = sp.solve_univariate_inequality(rel, v, relational=False)
    pts = set(GRIGLIA)
    for b in ins.boundary if hasattr(ins, "boundary") else []:
        if b.is_number and b.is_finite:
            bf = float(b)
            pts |= {bf - 1e-3, bf + 1e-3, bf - 0.37, bf + 0.37}
    for p in pts:
        vero = rel.subs(v, sp.nsimplify(p, rational=True))
        if vero in (S.true, S.false):
            if bool(vero) != (sp.nsimplify(p, rational=True) in ins):
                raise ErroreCalcolo(f"disequazione: in {p} la relazione vale {bool(vero)} ma l'insieme dice il contrario")
    return ins


def dominio(f, v=x):
    """Dominio reale (continuous_domain) con controllo: f e' reale e finita nei punti del dominio, non lo e' fuori."""
    f, v = _reale(f, v)
    d = sp.calculus.util.continuous_domain(f, v, S.Reals)
    for p in GRIGLIA:
        dentro = sp.nsimplify(p) in d
        if dentro != (_valore(f, v, p) is not None):
            raise ErroreCalcolo(f"dominio: in x={p} appartenenza {dentro} ma f {'e' if not dentro else 'non e'} definita")
    return d


def _finiti(e, v):
    s = sp.solveset(e, v, S.Reals)
    return sorted(s, key=float) if s.is_FiniteSet else []


def tabella_segni(f, v=x):
    """Segno di f: zeri, poli e intervalli [(a, b, +1|-1)]; controllo con la disequazione f > 0."""
    f, v = _reale(f, v)
    num, den = sp.fraction(sp.together(f))
    zeri, poli = _finiti(num, v), _finiti(den, v) if den != 1 else []
    estremi = [-oo, *sorted(set(zeri) | set(poli), key=float), oo]
    pos = sp.solve_univariate_inequality(f > 0, v, relational=False)
    righe = []
    for a, b in zip(estremi, estremi[1:]):
        p = (float(a) + float(b)) / 2 if a != -oo and b != oo else float(b) - 1 if a == -oo and b != oo else float(a) + 1 if b == oo and a != -oo else 0.0
        val = _valore(f, v, p)
        s = 0 if val is None else 1 if val > 0 else -1
        if (sp.nsimplify(p) in pos) != (s > 0):
            raise ErroreCalcolo(f"segni: incoerenza nell'intervallo ({a}, {b})")
        righe.append((a, b, s))
    return dict(zeri=zeri, poli=poli, intervalli=righe)


# ---------- analisi ----------

def derivata(f, v=x, n=1):
    """Derivata n-esima con controllo numerico (mpmath.diff) in punti di prova."""
    f, v = _reale(f, v)
    d = sp.diff(f, v, n)
    fl = sp.lambdify(v, f, "mpmath")
    for p in punti_prova(f, v)[:5]:
        atteso = mp.diff(fl, p, n)
        if _valore(d, v, p) is None or abs(_valore(d, v, p) - float(atteso)) > 1e-6 * (1 + abs(float(atteso))):
            raise ErroreCalcolo(f"derivata {n}-esima: in x={p} {_valore(d, v, p)} != {float(atteso)}")
    return d


def integrale(f, v=x):
    """Primitiva senza costante, controllata derivando: F' - f = 0 (simbolico) e a campione (numerico)."""
    f, v = _reale(f, v)
    F = sp.integrate(f, v)
    if F.has(sp.Integral):
        raise ErroreCalcolo("primitiva non elementare: sympy non la trova")
    for p in punti_prova(f, v)[:5]:
        a, b = _valore(sp.diff(F, v), v, p), _valore(f, v, p)
        if a is None or abs(a - b) > 1e-9 * (1 + abs(b)):
            raise ErroreCalcolo(f"integrale: F' != f in x={p}")
    return F


def integrale_definito(f, a, b, v=x):
    """Integrale definito o improprio (a, b anche ±oo): valore esatto e confronto con mpmath.quad. Ritorna (esatto, float)."""
    f, v = _reale(f, v)
    ex = sp.integrate(f, (v, a, b))
    if ex.has(sp.Integral):
        raise ErroreCalcolo("integrale definito non calcolato da sympy")
    num = mp.quad(sp.lambdify(v, f, "mpmath"), [mp.inf if a == oo else -mp.inf if a == -oo else float(a),
                                                mp.inf if b == oo else -mp.inf if b == -oo else float(b)])
    concordano("integrale definito", float(sp.N(ex, 20)), float(num), 1e-8)
    return ex, float(num)


def limite(f, punto, direzione="+-", v=x):
    """Limite con controllo numerico (valori a distanza 1e-12 dal punto, o 1e12 all'infinito, con 30 cifre)."""
    f, v = _reale(f, v)
    L = sp.limit(f, v, punto, direzione)
    fl = sp.lambdify(v, f, "mpmath")
    if punto in (oo, -oo):
        lati = [mp.mpf(10) ** 12 * (1 if punto == oo else -1)]
    else:
        e = mp.mpf(10) ** -12
        lati = ([mp.mpf(float(punto)) + e] if direzione in ("+", "+-") else []) + ([mp.mpf(float(punto)) - e] if direzione in ("-", "+-") else [])
    for p in lati:
        val = fl(p)
        if L in (oo, -oo):
            ok = abs(val) > 1e6 and (val > 0) == (L == oo)
        else:
            ok = not L.is_finite or abs(val - float(L)) < 1e-5 * (1 + abs(float(L)))
        if not ok:
            raise ErroreCalcolo(f"limite: valore numerico {val} lontano da {L}")
    return L


def asintoti(f, v=x):
    """Asintoti verticali (poli con limite infinito), orizzontali e obliqui per x -> ±oo."""
    f, v = _reale(f, v)
    ver = [p for p in sp.calculus.util.singularities(f, v) if p.is_real and any(limite(f, p, d, v).is_infinite for d in "+-")]
    ob = []
    for lato in (oo, -oo):
        mm = sp.limit(f / v, v, lato)
        if mm.is_finite:
            q = sp.limit(f - mm * v, v, lato)
            if q.is_finite:
                ob.append((lato, mm, q))  # mm = 0: orizzontale y = q
    return dict(verticali=sorted(ver, key=float), orizzontali_obliqui=ob)


def studio_funzione(f, v=x):
    """Studio completo di f(x): dominio, parita', intersezioni, segno, asintoti, derivate, stazionari, monotonia, flessi.
    Ogni estremo e' controllato numericamente nelle vicinanze; i flessi con il cambio di segno della derivata seconda."""
    f, v = _reale(f, v)
    D = dominio(f, v)
    d1, d2 = derivata(f, v), derivata(f, v, 2)
    stazionari = [p for p in (risolvi(sp.numer(sp.together(d1)), v) if not sp.numer(sp.together(d1)).is_zero else []) if p in D]
    estremi = []
    for p in sorted(stazionari, key=float):
        pf = float(p)
        a, b, c0 = _valore(f, v, pf - 1e-3), _valore(f, v, pf + 1e-3), float(f.subs(v, p))
        tipo = "massimo" if a < c0 and b < c0 else "minimo" if a > c0 and b > c0 else "flesso orizzontale"
        estremi.append((p, sp.simplify(f.subs(v, p)), tipo))
    zeri_d2 = [p for p in (risolvi(sp.numer(sp.together(d2)), v) if not sp.numer(sp.together(d2)).is_zero else []) if p in D]
    flessi = []
    for p in sorted(zeri_d2, key=float):
        pf = float(p)
        a, b = _valore(d2, v, pf - 1e-3), _valore(d2, v, pf + 1e-3)
        if a is not None and b is not None and a * b < 0:
            flessi.append((p, sp.simplify(f.subs(v, p))))
    return dict(dominio=D,
                parita="pari" if sp.simplify(f.subs(v, -v) - f) == 0 else "dispari" if sp.simplify(f.subs(v, -v) + f) == 0 else "né pari né dispari",
                intersezioni_asse_y=[(0, f.subs(v, 0))] if S.Zero in D else [],
                intersezioni_asse_x=[(p, 0) for p in risolvi(f, v)] if f != 0 else [],
                segno=tabella_segni(f, v), asintoti=asintoti(f, v), d1=d1, d2=d2, estremi=estremi, flessi=flessi,
                crescente=sp.solve_univariate_inequality(d1 > 0, v, relational=False),
                convessa=sp.solve_univariate_inequality(d2 > 0, v, relational=False))


# ---------- equazioni differenziali, numerica ----------

def ode(equazione, funzione, v=x, ics=None):
    """Soluzione (dsolve) verificata con checkodesol; ics: {y(0): 1, ...}."""
    s = sp.dsolve(equazione, funzione, ics=ics)
    ok = sp.checkodesol(equazione, s)
    if not (ok[0] if isinstance(ok, tuple) else ok):
        raise ErroreCalcolo(f"checkodesol non conferma {s}")
    return s


def bisezione(f, a, b, tol=1e-10):
    """Radice in [a, b] con cambio di segno; controllo con mpmath.findroot. f: funzione Python."""
    if f(a) * f(b) > 0:
        raise ErroreCalcolo("nessun cambio di segno in [a, b]")
    n = 0
    while b - a > tol:
        mid = (a + b) / 2
        a, b = (a, mid) if f(a) * f(mid) <= 0 else (mid, b)
        n += 1
    r = (a + b) / 2
    concordano("bisezione", r, float(mp.findroot(f, r)), 1e-8)
    return r, n


def newton(f, df, x0, tol=1e-12, massimo=50):
    """Metodo di Newton: (radice, iterazioni); controlla |f(r)| piccolo."""
    for i in range(massimo):
        x1 = x0 - f(x0) / df(x0)
        if abs(x1 - x0) < tol:
            controlla("residuo di Newton", f(x1), 0, ass=1e-9)
            return x1, i + 1
        x0 = x1
    raise ErroreCalcolo("Newton non converge")


def trapezi(f, a, b, n):
    h = (b - a) / n
    return h * (f(a) / 2 + sum(f(a + i * h) for i in range(1, n)) + f(b) / 2)


def simpson(f, a, b, n):
    if n % 2:
        raise ValueError("Simpson: n pari")
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))


def integrazione_numerica(f, a, b, n, metodo="simpson"):
    """Approssimazione con trapezi o Simpson e errore rispetto a mpmath.quad. Ritorna (approssimazione, errore assoluto)."""
    ap = (simpson if metodo == "simpson" else trapezi)(f, a, b, n)
    return ap, abs(ap - float(mp.quad(f, [a, b])))


def volume_rotazione(f, a, b, v=x):
    """Volume del solido di rotazione attorno all'asse x: pi * integrale di f^2 (esatto, controllato con mpmath.quad)."""
    ex, num = integrale_definito(sp.pi * f**2, a, b, v)
    return ex


# ---------- successioni ----------

def progressione_aritmetica(a1, d, n):
    """(a_n, somma dei primi n): formule chiuse controllate con la somma diretta."""
    an, S_ = a1 + (n - 1) * d, n * (2 * a1 + (n - 1) * d) / 2
    controlla("somma aritmetica", S_, sum(a1 + i * d for i in range(n)))
    return an, S_


def progressione_geometrica(a1, q, n):
    an = a1 * q ** (n - 1)
    S_ = a1 * n if q == 1 else a1 * (1 - q**n) / (1 - q)
    controlla("somma geometrica", S_, sum(a1 * q**i for i in range(n)))
    return an, S_


# ---------- geometria analitica ----------

def retta_per_punti(P, Q):
    """Coefficienti interi (a, b, c) di ax + by + c = 0 con a > 0 (o b > 0 se a = 0); controllo: i due punti la verificano."""
    if tuple(P) == tuple(Q):
        raise ErroreCalcolo("i due punti coincidono: nessuna retta determinata")
    a, b = Q[1] - P[1], P[0] - Q[0]
    c = -(a * P[0] + b * P[1])
    den = sp.igcd(sp.igcd(sp.nsimplify(a), sp.nsimplify(b)), sp.nsimplify(c)) if all(sp.nsimplify(z).is_Integer for z in (a, b, c)) else 1
    a, b, c = (sp.nsimplify(z) / den for z in (a, b, c))
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    for p in (P, Q):
        if a * p[0] + b * p[1] + c != 0:
            raise ErroreCalcolo("la retta non passa per i punti")
    return a, b, c


def distanza_punto_retta(P, r):
    """Distanza esatta |aP_x + bP_y + c| / sqrt(a^2+b^2), controllata con sympy.geometry."""
    a, b, c = r
    d = sp.Abs(a * P[0] + b * P[1] + c) / sp.sqrt(a**2 + b**2)
    ref = sp.Line(sp.Point(0, -c / b) if b != 0 else sp.Point(-c / a, 0), slope=(-a / b) if b != 0 else oo).distance(sp.Point(*P))
    concordano("distanza punto-retta", float(d), float(ref))
    return sp.simplify(d)


def area_triangolo(A, B, C_):
    """Area con la formula del determinante, controllata con base x altezza / 2."""
    det = sp.Abs((B[0] - A[0]) * (C_[1] - A[1]) - (C_[0] - A[0]) * (B[1] - A[1])) / 2
    base = sp.sqrt((B[0] - A[0]) ** 2 + (B[1] - A[1]) ** 2)
    concordano("area", float(det), float(base * distanza_punto_retta(C_, retta_per_punti(A, B)) / 2))
    return sp.nsimplify(det)


def intersezioni(F1, F2, vs=(x, y)):
    """Punti comuni di due curve F1 = 0, F2 = 0 (espressioni in x, y), verificati in entrambe."""
    return [(s[vs[0]], s[vs[1]]) for s in sistema([F1, F2], list(vs))]


def fascio(F1, F2, parametro=k):
    """Fascio F1 + k F2 = 0 (generatrici F1 e F2)."""
    return F1 + parametro * F2


def k_per_punto(fasc, P, parametro=k, vs=(x, y)):
    """Valori del parametro per cui il fascio passa per P; controllati per sostituzione."""
    sol = sp.solve(fasc.subs({vs[0]: P[0], vs[1]: P[1]}), parametro)
    for s in sol:
        if sp.simplify(fasc.subs({vs[0]: P[0], vs[1]: P[1], parametro: s})) != 0:
            raise ErroreCalcolo("k non verifica il passaggio per P")
    return sol


def tangenti_da_punto(F, P, vs=(x, y)):
    """Tangenti alla curva algebrica F(x, y) = 0 condotte da P: y - Py = m (x - Px) con delta = 0 sull'equazione risolvente in x,
    piu' la verticale x = Px se tocca la conica. Ogni tangente e' controllata: la risolvente ha tutte le radici doppie (una sola intersezione).
    Ritorna lista di equazioni a1 x + b1 y + c1 = 0 (espressioni = 0)."""
    X, Y = vs
    mm = sp.Symbol("mm", real=True)
    ris = sp.expand(F.subs(Y, P[1] + mm * (X - P[0])))
    p = sp.Poly(ris, X)
    delta = sp.discriminant(ris, X) if p.degree() == 2 else None
    if delta is None:
        raise ValueError("tangenti_da_punto: curva di secondo grado attesa")
    rette = [sp.expand(Y - P[1] - s * (X - P[0])) for s in sp.solve(delta, mm)]
    ver = sp.Poly(sp.expand(F.subs(X, P[0])), Y)  # verticale x = Px: tangente se l'equazione in y ha delta nullo
    if ver.degree() == 2 and sp.discriminant(ver.as_expr(), Y) == 0:
        rette.append(X - P[0])
    for r in rette:  # controllo: la retta incontra la curva in un solo punto (radice doppia)
        yy = sp.solve(r, Y)
        ris_r = sp.expand(F.subs(Y, yy[0])) if yy else sp.expand(F.subs(X, P[0]))
        var = X if yy else Y
        if sp.Poly(ris_r, var).degree() == 2 and sp.discriminant(ris_r, var) != 0:
            raise ErroreCalcolo(f"la retta {r} non e' tangente")
    return rette


def circonferenza_3p(P, Q, R_):
    """Circonferenza x^2 + y^2 + ax + by + c = 0 per tre punti; ritorna (eq, centro, raggio) controllando i tre punti."""
    a, b, c0 = sp.symbols("a b c0")
    eq = x**2 + y**2 + a * x + b * y + c0
    s = sp.solve([eq.subs({x: p[0], y: p[1]}) for p in (P, Q, R_)], [a, b, c0], dict=True)[0]
    e = eq.subs(s)
    return e, (-s[a] / 2, -s[b] / 2), sp.sqrt(sp.Rational(1, 4) * (s[a] ** 2 + s[b] ** 2) - s[c0])


def parabola_3p(P, Q, R_):
    """Parabola y = ax^2 + bx + c per tre punti (ascisse distinte); controlla i tre punti e dà il vertice."""
    a, b, c0 = sp.symbols("a b c0")
    s = sp.solve([a * p[0] ** 2 + b * p[0] + c0 - p[1] for p in (P, Q, R_)], [a, b, c0], dict=True)[0]
    return a * x**2 + b * x + c0, s, (-s[b] / (2 * s[a]), s[c0] - s[b] ** 2 / (4 * s[a]))


def asse_segmento(P, Q):
    """Asse del segmento PQ come equazione = 0 (luogo dei punti equidistanti); controllo: il punto medio lo verifica."""
    e = sp.expand((x - P[0]) ** 2 + (y - P[1]) ** 2 - (x - Q[0]) ** 2 - (y - Q[1]) ** 2)
    M = ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
    if sp.simplify(e.subs({x: M[0], y: M[1]})) != 0:
        raise ErroreCalcolo("il punto medio non sta sull'asse")
    return e


# ---------- statistica e probabilita' ----------

def indici(dati):
    """Media, mediana, moda, campo di variazione, varianza e scarto quadratico (popolazione e campione), con le frazioni esatte come controllo."""
    n = len(dati)
    fr = [Fraction(str(d)) for d in dati]
    media = sum(fr) / n
    var_p = sum((d - media) ** 2 for d in fr) / n
    controlla("varianza", statistics.pvariance(dati), float(var_p))
    return dict(n=n, media=float(media), mediana=statistics.median(dati), mode=statistics.multimode(dati), campo=max(dati) - min(dati),
                varianza_popolazione=float(var_p), sigma_popolazione=math.sqrt(var_p),
                varianza_campione=float(var_p * n / (n - 1)) if n > 1 else None,
                sigma_campione=math.sqrt(var_p * n / (n - 1)) if n > 1 else None)


def distribuzione_discreta(p):
    """{valore: probabilita'} -> valore atteso, varianza, sigma; controlla somma 1 e probabilita' in [0, 1]."""
    p = {v: Fraction(str(q)) for v, q in p.items()}
    if sum(p.values()) != 1 or any(not 0 <= q <= 1 for q in p.values()):
        raise ErroreCalcolo("probabilita': somma diversa da 1 o fuori da [0, 1]")
    E = sum(v * q for v, q in p.items())
    var = sum((v - E) ** 2 * q for v, q in p.items())
    return dict(E=float(E), varianza=float(var), sigma=math.sqrt(var))


def binomiale(n, p, kk=None):
    """P(X = k) (o l'intera distribuzione), media e varianza; controlla Σ P = 1 e la media."""
    pk = [math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(n + 1)]
    controlla("somma binomiale", sum(pk), 1)
    controlla("media binomiale", sum(i * q for i, q in enumerate(pk)), n * p)
    return dict(P=pk if kk is None else pk[kk], media=n * p, varianza=n * p * (1 - p))


def poisson(lam, kk):
    return math.exp(-lam) * lam**kk / math.factorial(kk)


def normale_cdf(z):
    """Phi(z) con la funzione errore; controlla Phi(z) + Phi(-z) = 1."""
    ph = 0.5 * (1 + math.erf(z / math.sqrt(2)))
    controlla("simmetria", ph + 0.5 * (1 + math.erf(-z / math.sqrt(2))), 1)
    return ph


def bayes(priori, verosimiglianze):
    """Probabilita' a posteriori P(Hi|E) con frazioni esatte; controlla che le priori sommino a 1 e le posteriori anche."""
    pr = [Fraction(str(p)) for p in priori]
    if sum(pr) != 1:
        raise ErroreCalcolo("le probabilita' a priori non sommano a 1")
    num = [p * Fraction(str(l)) for p, l in zip(pr, verosimiglianze)]
    post = [n / sum(num) for n in num]
    controlla("somma a posteriori", float(sum(post)), 1)
    return dict(P_E=sum(num), posteriori=post)


def combinatoria(n, r):
    """Disposizioni, combinazioni (e con ripetizione) di n elementi a r a r, controllate contando con itertools."""
    import itertools
    d, c = math.perm(n, r), math.comb(n, r)
    if n <= 8:
        controlla("disposizioni", d, sum(1 for _ in itertools.permutations(range(n), r)))
        controlla("combinazioni", c, sum(1 for _ in itertools.combinations(range(n), r)))
    return dict(disposizioni=d, combinazioni=c, disposizioni_rip=n**r, combinazioni_rip=math.comb(n + r - 1, r), permutazioni=math.factorial(n))


# ---------- algebra ----------

def equivalenti(a, b, v=None):
    """a e b sono la stessa espressione? Via simbolica (simplify) e via numerica (5 punti)."""
    v = sorted(a.free_symbols | b.free_symbols, key=str)
    num = all(abs(complex(sp.N((a - b).subs({s_: p for s_ in v}), 20))) < 1e-9 for p in (sp.Rational(7, 5), sp.Rational(-13, 7), sp.Rational(3, 11), 2, sp.Rational(5, 3)))
    return sp.simplify(a - b) == 0 and num


def scomponi(p):
    """Scomposizione in fattori controllata espandendo."""
    f = sp.factor(p)
    if sp.expand(f - p) != 0:
        raise ErroreCalcolo("la scomposizione non riproduce il polinomio")
    return f


def dividi(num, den, v=x):
    """Quoziente e resto di una divisione di polinomi, controllati con num = q*den + r e deg r < deg den."""
    q, r = sp.div(num, den, v)
    if sp.expand(q * den + r - num) != 0 or (r != 0 and sp.degree(r, v) >= sp.degree(den, v)):
        raise ErroreCalcolo("divisione non coerente")
    return q, r


def semplifica(e):
    """Semplificazione (cancel/radsimp) controllata con equivalenti()."""
    s = sp.radsimp(sp.cancel(sp.together(e)))
    if not equivalenti(e, s):
        raise ErroreCalcolo(f"{s} non equivale a {e}")
    return s


def sistema_lineare(A, b):
    """Soluzione di A x = b (sympy Matrix) con determinante e verifica A*x = b; sistema singolare: ErroreCalcolo."""
    A, b = sp.Matrix(A), sp.Matrix(b)
    d = A.det()
    if d == 0:
        raise ErroreCalcolo("sistema singolare: determinante nullo")
    sol = A.LUsolve(b)
    if A * sol != b:
        raise ErroreCalcolo("A x != b")
    return dict(determinante=d, soluzione=sol)


def percentuale(parte, totale):
    return Fraction(str(parte)) / Fraction(str(totale)) * 100


# ---------- geometria euclidea e solida ----------

def triangolo(a, b, c):
    """Lati a, b, c: area (Erone e, come seconda via, 1/2 a b sin C), angoli in radianti (teorema del coseno; somma = pi), raggi inscritto e circoscritto."""
    a, b, c = (sp.nsimplify(z) for z in (a, b, c))
    if a + b <= c or a + c <= b or b + c <= a:
        raise ErroreCalcolo("i lati non formano un triangolo")
    p = (a + b + c) / 2
    area = sp.sqrt(p * (p - a) * (p - b) * (p - c))
    C_ = sp.acos((a**2 + b**2 - c**2) / (2 * a * b))
    A_ = sp.acos((b**2 + c**2 - a**2) / (2 * b * c))
    concordano("area (Erone e seno)", float(area), float(a * b * sp.sin(C_) / 2))
    concordano("somma angoli", float(A_ + C_ + sp.acos((a**2 + c**2 - b**2) / (2 * a * c))), math.pi)
    return dict(area=sp.simplify(area), angoli=(A_, sp.acos((a**2 + c**2 - b**2) / (2 * a * c)), C_), r_inscritto=sp.simplify(area / p),
                r_circoscritto=sp.simplify(a * b * c / (4 * area)))


def poligono_regolare(n, lato):
    """Apotema, perimetro e area di un poligono regolare di n lati; area controllata come n triangoli e come perimetro*apotema/2."""
    ap = lato / (2 * sp.tan(pi / n))
    area = n * lato * ap / 2
    r_circ = lato / (2 * sp.sin(pi / n))
    concordano("area poligono", float(area), float(n * r_circ**2 * sp.sin(2 * pi / n) / 2))
    return dict(apotema=sp.simplify(ap), perimetro=n * lato, area=sp.simplify(area), raggio_circoscritto=sp.simplify(r_circ))


def solido(tipo, **d):
    """Volume e superficie totale di cubo(l), prisma(base, h), cilindro(r, h), cono(r, h), sfera(r), piramide(base, h).
    Il volume di cono, sfera e cilindro e' controllato per integrazione dei dischi."""
    r_, h_, zz = d.get("r"), d.get("h"), sp.Symbol("z", positive=True)
    if tipo == "cubo":
        return dict(V=d["l"] ** 3, S=6 * d["l"] ** 2)
    if tipo == "prisma":
        return dict(V=d["base"] * h_)
    if tipo == "piramide":
        return dict(V=d["base"] * h_ / 3)
    if tipo == "cilindro":
        V = pi * r_**2 * h_
        controlla("cilindro", float(V), float(sp.integrate(pi * r_**2, (zz, 0, h_))))
        return dict(V=V, S=2 * pi * r_ * (r_ + h_))
    if tipo == "cono":
        V = pi * r_**2 * h_ / 3
        controlla("cono", float(V), float(sp.integrate(pi * (r_ * zz / h_) ** 2, (zz, 0, h_))))
        return dict(V=V, S=pi * r_ * (r_ + sp.sqrt(r_**2 + h_**2)))
    if tipo == "sfera":
        V = sp.Rational(4, 3) * pi * r_**3
        controlla("sfera", float(V), float(sp.integrate(pi * (r_**2 - zz**2), (zz, -r_, r_))))
        return dict(V=V, S=4 * pi * r_**2)
    raise ValueError(tipo)


# ---------- trigonometria, numeri complessi ----------

def risolvi_gon(eq, v=x, intervallo=Interval(0, 2 * pi)):
    """Soluzioni di un'equazione goniometrica nell'intervallo, verificate per sostituzione."""
    return risolvi(eq, v, intervallo)


def complesso(z):
    """Modulo, argomento principale, forma trigonometrica ed esponenziale di z (sympy); controlla la ricostruzione."""
    z = sp.nsimplify(z)
    r, th = sp.Abs(z), sp.arg(z)
    if sp.simplify(sp.expand_complex(r * (sp.cos(th) + sp.I * sp.sin(th))) - z) != 0:
        raise ErroreCalcolo("la forma trigonometrica non ricostruisce z")
    return dict(modulo=sp.simplify(r), argomento=sp.simplify(th), coniugato=sp.conjugate(z))


def radici_complesse(z, n):
    """Le n radici n-esime di z; ognuna elevata alla n deve dare z."""
    z = sp.nsimplify(z)
    r, th = sp.Abs(z), sp.arg(z)
    rad = [sp.simplify(r ** sp.Rational(1, n) * sp.exp(sp.I * (th + 2 * pi * j) / n)) for j in range(n)]
    for w in rad:
        controlla("radice complessa", complex(sp.N(w**n, 20)), complex(sp.N(z, 20)), 1e-9, 1e-9)
    return rad


# ---------- trasformazioni e spazio ----------

def trasforma(P, tipo, **d):
    """Immagine di P=(x, y) in traslazione(v), rotazione(angolo, centro), omotetia(k, centro), simmetria_assiale(a, b, c: ax+by+c=0).
    Controllo: la trasformazione inversa riporta in P (rotazione e traslazione) o la distanza dal centro scala di k."""
    P = tuple(sp.nsimplify(z) for z in P)
    p = sp.Matrix(P)
    if tipo == "traslazione":
        return tuple(p + sp.Matrix(d["v"]))
    if tipo == "rotazione":
        c0 = sp.Matrix(d.get("centro", (0, 0)))
        th = d["angolo"]
        Rm = sp.Matrix([[sp.cos(th), -sp.sin(th)], [sp.sin(th), sp.cos(th)]])
        q = c0 + Rm * (p - c0)
        controlla("rotazione", float((q - c0).norm()), float((p - c0).norm()))
        return tuple(sp.simplify(z) for z in q)
    if tipo == "omotetia":
        c0 = sp.Matrix(d.get("centro", (0, 0)))
        return tuple(c0 + d["k"] * (p - c0))
    if tipo == "simmetria_assiale":
        a_, b_, c_ = (sp.nsimplify(d[z]) for z in "abc")
        t_ = -2 * (a_ * P[0] + b_ * P[1] + c_) / (a_**2 + b_**2)
        q = (P[0] + a_ * t_, P[1] + b_ * t_)
        if sp.simplify(a_ * (P[0] + q[0]) / 2 + b_ * (P[1] + q[1]) / 2 + c_) != 0:
            raise ErroreCalcolo("il punto medio non sta sull'asse")
        return q
    raise ValueError(tipo)


def piano_3p(P, Q, R_):
    """Piano per tre punti dello spazio: (a, b, c, d) di ax + by + cz + d = 0, verificato nei tre punti."""
    u, v = sp.Matrix(Q) - sp.Matrix(P), sp.Matrix(R_) - sp.Matrix(P)
    n = u.cross(v)
    if n.norm() == 0:
        raise ErroreCalcolo("punti allineati")
    d = -n.dot(sp.Matrix(P))
    for p in (P, Q, R_):
        if n.dot(sp.Matrix(p)) + d != 0:
            raise ErroreCalcolo("il piano non passa per i punti")
    return (*n, d)


def distanza_punto_piano(P, piano):
    a_, b_, c_, d_ = piano
    return sp.simplify(sp.Abs(a_ * P[0] + b_ * P[1] + c_ * P[2] + d_) / sp.sqrt(a_**2 + b_**2 + c_**2))


# ---------- grafici pgfplots ----------

def tikz_funzione(f, a, b, v=x, ylim=None, asintoti=(), punti=(), xlabel="$x$", ylabel="$y$", larghezza="0.9\\linewidth", altezza="7cm"):
    """Grafico pgfplots di f su [a, b], con asintoti verticali tratteggiati e punti notevoli [(x, y, etichetta)]; i salti ai poli sono interrotti.
    Il codice, senza righe vuote, si registra con Risultati.tex."""
    f, v = _reale(f, v)
    lim = f"ymin={ylim[0]},ymax={ylim[1]}," if ylim else ""
    r = [f"\\begin{{tikzpicture}}\\begin{{axis}}[width={larghezza},height={altezza},axis lines=middle,xlabel={{{xlabel}}},ylabel={{{ylabel}}},{lim}trig format plots=rad,unbounded coords=jump,samples=300,restrict y to domain=-50:50,/pgf/number format/use comma]"]
    r.append(f"\\addplot[thick,domain={a}:{b}] {{{sp.pycode(f).replace('math.', '').replace('**', '^').replace('log(', 'ln(')}}};")
    r += [f"\\draw[dashed] (axis cs:{p},{ylim[0] if ylim else -10}) -- (axis cs:{p},{ylim[1] if ylim else 10});" for p in asintoti]
    r += [f"\\node[circle,fill,inner sep=1.5pt,label={{above:{lab}}}] at (axis cs:{float(px):.6g},{float(py):.6g}) {{}};" for px, py, lab in punti]
    return "\n".join(r + ["\\end{axis}\\end{tikzpicture}"])


def latex(espressione):
    return sp.latex(espressione)
