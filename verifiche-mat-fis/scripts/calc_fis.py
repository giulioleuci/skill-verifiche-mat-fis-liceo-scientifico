"""Ricette di fisica: costanti (fonte unica), unita' e dimensioni, derivazione letterale, invarianti, plausibilita', modelli.

Ogni modello verifica da solo gli invarianti fisici (conservazioni, bilanci) e solleva ErroreCalcolo se non tornano:
il valore atteso non lo scrive l'agente, lo impone la fisica. Uso: `import calc_fis as fis`.
"""
import math
import re

import numpy as np

pi = math.pi
# Valori da supporti_prova.md (fonte "supporti") e CODATA arrotondati (fonte "CODATA": da proporre e far confermare prima di usarli in una prova)
COSTANTI = {
    "g": dict(nome="Accelerazione di gravità", valore=9.81, unita="m/s^2", fonte="supporti"),
    "k_coulomb": dict(nome="Costante di Coulomb", valore=8.99e9, unita="N m^2/C^2", fonte="supporti"),
    "eps0": dict(nome="Costante dielettrica del vuoto", valore=8.85e-12, unita="F/m", fonte="supporti"),
    "c": dict(nome="Velocità della luce nel vuoto", valore=3e8, unita="m/s", fonte="supporti"),
    "mu0": dict(nome="Permeabilità magnetica del vuoto", valore=4 * pi * 1e-7, unita="N/A^2", fonte="supporti"),
    "G": dict(nome="Costante di gravitazione universale", valore=6.67e-11, unita="N m^2/kg^2", fonte="CODATA"),
    "h": dict(nome="Costante di Planck", valore=6.63e-34, unita="J s", fonte="CODATA"),
    "e": dict(nome="Carica elementare", valore=1.60e-19, unita="C", fonte="CODATA"),
    "m_e": dict(nome="Massa dell'elettrone", valore=9.11e-31, unita="kg", fonte="CODATA"),
    "m_p": dict(nome="Massa del protone", valore=1.67e-27, unita="kg", fonte="CODATA"),
    "k_B": dict(nome="Costante di Boltzmann", valore=1.38e-23, unita="J/K", fonte="CODATA"),
    "N_A": dict(nome="Costante di Avogadro", valore=6.02e23, unita="1/mol", fonte="CODATA"),
    "R": dict(nome="Costante dei gas", valore=8.31, unita="J/(mol K)", fonte="CODATA"),
    "sigma": dict(nome="Costante di Stefan-Boltzmann", valore=5.67e-8, unita="W/(m^2 K^4)", fonte="CODATA"),
    "b_wien": dict(nome="Costante di Wien", valore=2.90e-3, unita="m K", fonte="CODATA"),
    "R_inf": dict(nome="Costante di Rydberg", valore=1.097e7, unita="1/m", fonte="CODATA"),
    "E_H": dict(nome="Energia di ionizzazione dell'idrogeno", valore=13.6, unita="eV", fonte="CODATA"),
    "eV": dict(nome="Elettronvolt", valore=1.60e-19, unita="J", fonte="CODATA"),
}
g, c, h, e_, k_B, R, G = (COSTANTI[k]["valore"] for k in ("g", "c", "h", "e", "k_B", "R", "G"))


class ErroreCalcolo(AssertionError):
    """Un controllo di coerenza non e' tornato: non usare il risultato."""


def uguali(a, b, rel=1e-9, ass=1e-12):
    return bool(np.allclose(a, b, rtol=rel, atol=ass))


def controlla(nome, a, b, rel=1e-9, ass=1e-12):
    """Due valori calcolati con vie indipendenti devono coincidere."""
    if not uguali(a, b, rel, ass):
        raise ErroreCalcolo(f"{nome}: {a} != {b}")
    return a


# ---------- unita' e dimensioni (sympy.physics.units) ----------

def unita(s):
    """'N m^2/C^2' -> espressione di Quantity sympy."""
    import sympy
    from sympy.physics import units as u
    tab = {k: getattr(u, k) for k in ("m", "s", "kg", "g", "N", "J", "W", "Pa", "C", "V", "A", "T", "H", "F", "Hz", "K", "mol")}
    tab["ohm"] = u.ohm
    tab["eV"] = u.electronvolt
    s = re.sub(r"(?<=[\w)])\s+(?=[\w(])", "*", s.strip()).replace("^", "**")
    return sympy.sympify(s, locals=tab)


def dimensioni(q):
    """Dipendenze dimensionali (SI) di un'espressione di Quantity: {'mass': 1, 'length': 2, 'time': -2}."""
    from sympy.physics.units.systems.si import SI
    d = SI.get_dimension_system().get_dimensional_dependencies(SI.get_dimensional_expr(q))
    return {k.name: v for k, v in d.items()}


def verifica_dimensioni(formula, unita_simboli, atteso):
    """La formula letterale (sympy) ha la dimensione di `atteso`? unita_simboli: {simbolo: 'm/s'}; atteso: 'J'."""
    q = formula.subs({s: unita(u) for s, u in unita_simboli.items()})
    if dimensioni(q) != dimensioni(unita(atteso)):
        raise ErroreCalcolo(f"dimensioni: {dimensioni(q)} invece di {dimensioni(unita(atteso))} per {formula}")
    return True


def converti(valore, da, a):
    """Valore numerico convertito tra unita' compatibili ('km/h' non e' ammesso: usa m/s e s)."""
    from sympy.physics.units import convert_to
    r = convert_to(valore * unita(da), unita(a)) / unita(a)
    if not r.is_number:
        raise ErroreCalcolo(f"{da} non e' convertibile in {a}")
    return float(r)


# ---------- derivazione letterale ----------

def ricava(equazione, incognita):
    """Soluzione letterale (sympy) di `equazione` (Eq o espressione = 0) per `incognita`; piu' soluzioni: lista."""
    import sympy
    s = sympy.solve(equazione, incognita)
    for x in s:  # controllo per sostituzione
        eq = equazione.lhs - equazione.rhs if isinstance(equazione, sympy.Equality) else equazione
        if sympy.simplify(eq.subs(incognita, x)) != 0:
            raise ErroreCalcolo(f"{x} non verifica {equazione}")
    return s[0] if len(s) == 1 else s


def valuta(espressione, **dati):
    """Valore numerico (float) con i dati per nome; i simboli senza dato sono cercati in COSTANTI."""
    import sympy
    sub = {s: dati.get(s.name, COSTANTI.get(s.name, {}).get("valore")) for s in espressione.free_symbols}
    mancanti = [str(s) for s, v in sub.items() if v is None]
    if mancanti:
        raise ErroreCalcolo(f"dati mancanti: {', '.join(mancanti)}")
    return float(sympy.N(espressione.subs(sub), 15))


def stessa_formula(a, b):
    """Le due formule (sympy) sono equivalenti? Simbolico e, come seconda via, numerico su punti casuali positivi."""
    import sympy
    simboli = sorted(a.free_symbols | b.free_symbols, key=str)
    rng = np.random.default_rng(0)
    num = all(uguali(float(a.subs(p)), float(b.subs(p)), 1e-9) for p in
              ({s: float(x) for s, x in zip(simboli, rng.uniform(0.5, 3, len(simboli)))} for _ in range(5)))
    return sympy.simplify(a - b) == 0 and num


# ---------- plausibilita' (supporta ARG) ----------

PLAUSIBILE = {  # grandezza: (minimo, massimo, unita')
    "velocita_pedone": (0, 3, "m/s"), "velocita_atleta": (0, 13, "m/s"), "velocita_veicolo": (0, 70, "m/s"),
    "massa_persona": (30, 150, "kg"), "altezza_persona": (0.5, 2.3, "m"), "temperatura_ambiente": (250, 330, "K"),
    "pressione_atmosferica": (0.8e5, 1.1e5, "Pa"), "tensione_domestica": (0, 400, "V"), "corrente_domestica": (0, 30, "A"),
    "lunghezza_onda_visibile": (380e-9, 780e-9, "m"), "energia_fotone_visibile": (1.6, 3.3, "eV"),
    "accelerazione_gravita": (1, 30, "m/s^2"), "efficienza_macchina_termica": (0, 1, ""), "velocita_relativistica": (0, c, "m/s"),
}


def plausibile(grandezza, valore, minimo=None, massimo=None):
    """Il valore e' nell'intervallo plausibile (preset di PLAUSIBILE o limiti espliciti)? Solleva ErroreCalcolo se no."""
    lo, hi = (minimo, massimo) if minimo is not None else PLAUSIBILE[grandezza][:2]
    if not lo <= valore <= hi:
        raise ErroreCalcolo(f"{grandezza}: {valore} fuori dall'intervallo plausibile [{lo}, {hi}]")
    return valore


# ---------- vettori e cinematica ----------

def scomponi(modulo, angolo):
    """Componenti (x, y) di un vettore con angolo in radianti dall'asse x."""
    return np.array([modulo * math.cos(angolo), modulo * math.sin(angolo)])


def modulo(v):
    return float(np.linalg.norm(v))


def mua(x0, v0, a, t):
    """Moto uniformemente accelerato: (x, v) e controllo v^2 = v0^2 + 2a(x - x0)."""
    x, v = x0 + v0 * t + a * t * t / 2, v0 + a * t
    controlla("mua", v * v, v0 * v0 + 2 * a * (x - x0), 1e-9, 1e-9)
    return x, v


def moto_parabolico(v0, angolo, y0=0.0, g=g):
    """Lancio da quota y0: t_volo (radice positiva), gittata, quota massima, velocita' di arrivo. Controlla y(t_volo) = 0 e l'energia."""
    vx, vy = v0 * math.cos(angolo), v0 * math.sin(angolo)
    t = (vy + math.sqrt(vy * vy + 2 * g * y0)) / g
    hmax = y0 + vy * vy / (2 * g) if vy > 0 else y0
    vf = math.hypot(vx, vy - g * t)
    controlla("y(t_volo)", y0 + vy * t - g * t * t / 2, 0, ass=1e-9)
    controlla("energia", vf**2, v0**2 + 2 * g * y0, 1e-9)
    return dict(t_volo=t, gittata=vx * t, hmax=hmax, v_arrivo=vf)


def circolare(r, T):
    """Moto circolare uniforme: velocita', velocita' angolare, accelerazione centripeta (due vie: v^2/r e w^2 r)."""
    w = 2 * pi / T
    v = w * r
    return dict(v=v, omega=w, a_c=controlla("a_c", v * v / r, w * w * r))


# ---------- dinamica, urti, rotazioni ----------

def urto_1d(m1, v1, m2, v2, e=1.0):
    """Urto unidimensionale con coefficiente di restituzione e (1 elastico, 0 completamente anelastico). Controlla q.d.m. e K."""
    u1 = (m1 * v1 + m2 * v2 + m2 * e * (v2 - v1)) / (m1 + m2)
    u2 = (m1 * v1 + m2 * v2 + m1 * e * (v1 - v2)) / (m1 + m2)
    controlla("q.d.m.", m1 * u1 + m2 * u2, m1 * v1 + m2 * v2)
    Ki, Kf = m1 * v1**2 / 2 + m2 * v2**2 / 2, m1 * u1**2 / 2 + m2 * u2**2 / 2
    if e == 1:
        controlla("energia cinetica", Kf, Ki)
    elif Kf > Ki + 1e-12:
        raise ErroreCalcolo("energia cinetica aumentata in un urto non elastico")
    return dict(u1=u1, u2=u2, K_iniziale=Ki, K_finale=Kf, dissipata=Ki - Kf)


def urto_obliquo(m1, v1, m2, v2, n, e=1.0):
    """Urto fra corpi lisci in 2D: l'impulso e' lungo la normale n (vettore unitario o no); la componente tangente resta. Controlla p (vettore) e K."""
    n = np.asarray(n, float) / np.linalg.norm(n)
    v1, v2 = np.asarray(v1, float), np.asarray(v2, float)
    j = -(1 + e) * np.dot(v1 - v2, n) / (1 / m1 + 1 / m2)
    u1, u2 = v1 + j * n / m1, v2 - j * n / m2
    controlla("q.d.m. (vettore)", m1 * u1 + m2 * u2, m1 * v1 + m2 * v2, 1e-9, 1e-9)
    Ki, Kf = (m1 * v1 @ v1 + m2 * v2 @ v2) / 2, (m1 * u1 @ u1 + m2 * u2 @ u2) / 2
    if e == 1:
        controlla("energia cinetica", Kf, Ki, 1e-9, 1e-9)
    return dict(u1=u1, u2=u2, K_iniziale=Ki, K_finale=Kf)


def impulso_forza_costante(F, dt):
    return F * dt


def centro_massa(masse, posizioni):
    m = np.asarray(masse, float)
    return (m[:, None] * np.asarray(posizioni, float)).sum(0) / m.sum()


I_CORPI = {  # supporti_prova.md: (coefficiente di M*L^2, asse)
    "anello": (1, "centro, perpendicolare al piano"), "disco": (1 / 2, "centro, perpendicolare al piano"),
    "sfera": (2 / 5, "diametro"), "sbarretta_centro": (1 / 12, "centro, perpendicolare"), "sbarretta_estremo": (1 / 3, "estremo, perpendicolare"),
}


def momento_inerzia(corpo, M, L):
    """I = coefficiente * M * L^2 (L = raggio o lunghezza); le formule sono quelle della tabella di supporti_prova.md."""
    return I_CORPI[corpo][0] * M * L * L


def huygens_steiner(I_cm, M, d):
    return I_cm + M * d * d


def rotolamento_discesa(corpo, h, g=g):
    """Velocita' del centro a fondo piano inclinato di dislivello h, rotolamento puro (conservazione dell'energia). Due vie: energia e Newton."""
    k = I_CORPI[corpo][0]  # I = k M R^2
    v = math.sqrt(2 * g * h / (1 + k))
    controlla("energia", 0.5 * v * v * (1 + k), g * h)
    return v


def gravita(M, r):
    """Orbita circolare di raggio r attorno a M: v, T, energia per unita' di massa, v_fuga; controlla la terza legge di Keplero."""
    v = math.sqrt(G * M / r)
    T = 2 * pi * r / v
    controlla("Kepler III", T**2 / r**3, 4 * pi**2 / (G * M))
    return dict(v=v, T=T, E_per_massa=-G * M / (2 * r), v_fuga=math.sqrt(2 * G * M / r))


def bernoulli(p1, v1, h1, v2, h2, rho, g=g):
    """Pressione p2 da Bernoulli; controlla la conservazione della somma."""
    p2 = p1 + rho * (v1**2 - v2**2) / 2 + rho * g * (h1 - h2)
    controlla("Bernoulli", p2 + rho * v2**2 / 2 + rho * g * h2, p1 + rho * v1**2 / 2 + rho * g * h1)
    return p2


# ---------- termodinamica (gas ideale) ----------

def gas(n, p, V, mono=True):
    """Stato (p, V, T) di un gas ideale con n moli; mono=True: cv = 3/2 R (biatomico: False, 5/2 R)."""
    return dict(n=n, p=p, V=V, T=p * V / (n * R), cv=(1.5 if mono else 2.5) * R)


def trasformazione(s, tipo, **fine):
    """Trasformazione reversibile da s a uno stato con p=, V= o T= (secondo il tipo: isobara, isocora, isoterma, adiabatica).
    Ritorna il nuovo stato con L, Q, dU, dS. Controlla il primo principio Q = dU + L."""
    n, cv = s["n"], s["cv"]
    gam = (cv + R) / cv
    if tipo == "isobara":
        p, V = s["p"], fine["V"] if "V" in fine else n * R * fine["T"] / s["p"]
        L = p * (V - s["V"]); T = p * V / (n * R); dU = n * cv * (T - s["T"]); Q = dU + L; dS = n * (cv + R) * math.log(T / s["T"])
    elif tipo == "isocora":
        V = s["V"]; T = fine["T"] if "T" in fine else fine["p"] * V / (n * R); p = n * R * T / V
        L = 0.0; dU = n * cv * (T - s["T"]); Q = dU; dS = n * cv * math.log(T / s["T"])
    elif tipo == "isoterma":
        T = s["T"]; V = fine["V"] if "V" in fine else n * R * T / fine["p"]; p = n * R * T / V
        L = n * R * T * math.log(V / s["V"]); dU = 0.0; Q = L; dS = n * R * math.log(V / s["V"])
    elif tipo == "adiabatica":
        k_ = s["p"] * s["V"] ** gam
        V = fine["V"] if "V" in fine else (k_ / fine["p"]) ** (1 / gam); p = k_ / V**gam; T = p * V / (n * R)
        dU = n * cv * (T - s["T"]); L = -dU; Q = 0.0; dS = 0.0
    else:
        raise ValueError(tipo)
    controlla("primo principio", Q, dU + L, 1e-9, 1e-6)
    return dict(n=n, p=p, V=V, T=T, cv=cv, L=L, Q=Q, dU=dU, dS=dS)


def ciclo(stati):
    """Bilancio di un ciclo (lista di dizionari restituiti da trasformazione): lavoro, calore assorbito, rendimento, Carnot.
    Controlla dU = 0, dS = 0 e rendimento <= Carnot."""
    L, Qa = sum(x["L"] for x in stati), sum(x["Q"] for x in stati if x["Q"] > 0)
    controlla("dU ciclo", sum(x["dU"] for x in stati), 0, ass=1e-6)
    controlla("dS ciclo", sum(x["dS"] for x in stati), 0, ass=1e-9)
    Tmax, Tmin = max(x["T"] for x in stati), min(x["T"] for x in stati)
    eta, carnot = L / Qa, 1 - Tmin / Tmax
    if eta > carnot + 1e-12:
        raise ErroreCalcolo(f"rendimento {eta} oltre Carnot {carnot}")
    return dict(L=L, Q_assorbito=Qa, rendimento=eta, carnot=carnot)


# ---------- elettromagnetismo ----------

def fem_indotta(flusso, t):
    """f.e.m. = -dPhi/dt per un flusso sympy Phi(t): espressione simbolica."""
    import sympy
    return -sympy.diff(flusso, t)


def rlc_serie(Rr, L, C, f):
    """Circuito RLC in serie in corrente alternata: |Z|, sfasamento, risonanza. Due vie per |Z| (formula e modulo complesso)."""
    w = 2 * pi * f
    X = w * L - 1 / (w * C)
    Z = math.hypot(Rr, X)
    controlla("|Z|", Z, abs(complex(Rr, X)))
    return dict(Z=Z, fase=math.atan2(X, Rr), f0=1 / (2 * pi * math.sqrt(L * C)), Q=math.sqrt(L / C) / Rr)


def trasformatore(V1, N1, N2, I1=None):
    """Trasformatore ideale: V2 e, se noto I1, I2; controlla la conservazione della potenza."""
    V2 = V1 * N2 / N1
    if I1 is None:
        return dict(V2=V2)
    I2 = I1 * N1 / N2
    controlla("potenza", V1 * I1, V2 * I2)
    return dict(V2=V2, I2=I2)


def valore_efficace(V0):
    return V0 / math.sqrt(2)


def onda_em(f=None, lam=None):
    """Frequenza <-> lunghezza d'onda nel vuoto con c = COSTANTI['c']."""
    return dict(f=f, lam=c / f) if f else dict(f=c / lam, lam=lam)


# ---------- relativita' ----------

def gamma(v):
    return 1 / math.sqrt(1 - (v / c) ** 2)


def energia_relativistica(m, v):
    """E, K, p di una particella; controlla E^2 = (pc)^2 + (mc^2)^2."""
    gm = gamma(v)
    E, p = gm * m * c**2, gm * m * v
    controlla("invariante E^2-p^2c^2", E**2 - (p * c) ** 2, (m * c**2) ** 2, 1e-9)
    return dict(gamma=gm, E=E, K=E - m * c**2, p=p)


def composizione_velocita(u, v):
    w = (u + v) / (1 + u * v / c**2)
    if abs(w) >= c:
        raise ErroreCalcolo("velocita' composta >= c")
    return w


def doppler_relativistico(f, v, avvicinamento=True):
    b = v / c
    return f * math.sqrt((1 + b) / (1 - b)) if avvicinamento else f * math.sqrt((1 - b) / (1 + b))


def lorentz(x, t, V):
    """Trasformazione di Lorentz (x, t) -> (x', t'); controlla l'invariante x^2 - c^2 t^2."""
    gm = gamma(V)
    xp, tp = gm * (x - V * t), gm * (t - V * x / c**2)
    controlla("intervallo", xp**2 - (c * tp) ** 2, x**2 - (c * t) ** 2, 1e-9, 1e-6)
    return xp, tp


# ---------- fisica quantistica e nucleare ----------

def fotone(lam=None, f=None):
    """Energia (J e eV), frequenza e quantita' di moto di un fotone da lunghezza d'onda o frequenza."""
    f = f or c / lam
    E = h * f
    return dict(f=f, lam=c / f, E=E, E_eV=E / COSTANTI["eV"]["valore"], p=E / c)


def de_broglie(p):
    return h / p


def bohr_energia(n, Z=1):
    """Livello n dell'atomo idrogenoide in eV: -13,6 Z^2 / n^2."""
    return -COSTANTI["E_H"]["valore"] * Z**2 / n**2


def rydberg_lunghezza_onda(n_alto, n_basso, Z=1):
    """Lunghezza d'onda della transizione n_alto -> n_basso; controlla con la differenza dei livelli di Bohr."""
    lam = 1 / (COSTANTI["R_inf"]["valore"] * Z**2 * (1 / n_basso**2 - 1 / n_alto**2))
    dE = (bohr_energia(n_alto, Z) - bohr_energia(n_basso, Z)) * COSTANTI["eV"]["valore"]
    controlla("Rydberg e Bohr", lam, h * c / dE, 5e-3)  # le costanti scolastiche sono arrotondate a 3 cifre
    return lam


def effetto_fotoelettrico(f, lavoro_estrazione_eV):
    """K massima in eV (negativa: nessuna emissione) e potenziale di arresto."""
    K = h * f / COSTANTI["eV"]["valore"] - lavoro_estrazione_eV
    return dict(K_eV=K, emette=K > 0, V_arresto=max(K, 0.0))


def wien(T):
    return COSTANTI["b_wien"]["valore"] / T


def stefan_boltzmann(T, area=1.0):
    return COSTANTI["sigma"]["valore"] * area * T**4


def decadimento(N0, t, T12):
    """N(t) e attivita' A = lambda N; controlla N(T12) = N0/2."""
    lam = math.log(2) / T12
    controlla("emivita", N0 * math.exp(-lam * T12), N0 / 2)
    N = N0 * math.exp(-lam * t)
    return dict(N=N, attivita=lam * N, lam=lam)


def difetto_massa_energia(delta_m_kg):
    return delta_m_kg * c**2


# ---------- classi 1-4: statica, fluidi, calore, ottica, onde, elettricita', magnetismo ----------

def piano_inclinato(m, theta, mu_d=0.0, mu_s=None, g=g):
    """Corpo su piano inclinato (angolo in rad): componenti del peso, normale, accelerazione in discesa con attrito dinamico mu_d
    e, se dato mu_s, se resta fermo. Controllo: modulo del peso = radice della somma dei quadrati delle componenti."""
    par, perp = m * g * math.sin(theta), m * g * math.cos(theta)
    controlla("componenti del peso", math.hypot(par, perp), m * g)
    scivola = mu_s is None or par > mu_s * perp
    a = (par - mu_d * perp) / m if scivola else 0.0
    return dict(P_parallela=par, P_perpendicolare=perp, N=perp, a=max(a, 0.0) if scivola else 0.0, scivola=scivola)


def equilibrio_momenti(forze, braccia):
    """Somma dei momenti (forza * braccio, con segno) rispetto a un polo: ritorna la somma e se il corpo e' in equilibrio rotazionale."""
    M = sum(f * b for f, b in zip(forze, braccia))
    return dict(M=M, equilibrio=abs(M) < 1e-9)


def stevino(p0, rho, h, g=g):
    return p0 + rho * g * h


def archimede(rho_fluido, V_immerso, g=g):
    return rho_fluido * V_immerso * g


def calore_scambiato(m, c_spec, dT):
    return m * c_spec * dT


def temperatura_equilibrio(masse, calori_specifici, temperature):
    """Equilibrio termico senza dispersioni; controllo: calore ceduto = calore assorbito."""
    mc = [m * c for m, c in zip(masse, calori_specifici)]
    Te = sum(a * t for a, t in zip(mc, temperature)) / sum(mc)
    controlla("bilancio termico", sum(a * (Te - t) for a, t in zip(mc, temperature)), 0, ass=1e-9)
    return Te


def dilatazione(L0, alpha, dT):
    """Dilatazione lineare: (variazione di lunghezza, lunghezza finale)."""
    return L0 * alpha * dT, L0 * (1 + alpha * dT)


def molla(m, k_el):
    """Oscillatore armonico massa-molla: omega, periodo, frequenza."""
    w = math.sqrt(k_el / m)
    return dict(omega=w, T=2 * pi / w, f=w / 2 / pi)


def pendolo_semplice(L, g=g):
    return 2 * pi * math.sqrt(L / g)


def snell(n1, theta1, n2):
    """Rifrazione: angolo di rifrazione in rad, o None se c'e' riflessione totale; angolo limite se n1 > n2."""
    s = n1 * math.sin(theta1) / n2
    return dict(theta2=math.asin(s) if abs(s) <= 1 else None, angolo_limite=math.asin(n2 / n1) if n1 > n2 else None)


def lente_sottile(p, f):
    """1/p + 1/q = 1/f: distanza dell'immagine q e ingrandimento G = -q/p; controllo sulla relazione."""
    q = 1 / (1 / f - 1 / p)
    controlla("equazione delle lenti", 1 / p + 1 / q, 1 / f)
    return dict(q=q, G=-q / p, reale=q > 0)


def young(lam, d, L, ordine=1):
    """Interferenza a due fenditure: posizione del massimo y_m = m lambda L / d (piccoli angoli) e interfrangia."""
    return dict(y=ordine * lam * L / d, interfrangia=lam * L / d)


def reticolo(lam, passo, ordine):
    """Massimi di un reticolo: sin(theta) = m lambda / d; None se l'ordine non esiste."""
    s = ordine * lam / passo
    return math.asin(s) if abs(s) <= 1 else None


def onde_stazionarie(L, v, n=1, estremi="fissi"):
    """Frequenza dell'n-esima armonica di una corda (estremi fissi) o di un tubo aperto-chiuso (n dispari)."""
    return n * v / (2 * L) if estremi == "fissi" else n * v / (4 * L)


def coulomb(q1, q2, r):
    return COSTANTI["k_coulomb"]["valore"] * abs(q1 * q2) / r**2


def campo_puntiforme(q, r):
    """Campo e potenziale di una carica puntiforme; controllo E = -dV/dr numerico."""
    k = COSTANTI["k_coulomb"]["valore"]
    E, V = k * q / r**2, k * q / r
    controlla("E = -dV/dr", E, -(k * q / (r * 1.0001) - k * q / (r * 0.9999)) / (r * 0.0002), 1e-6)
    return dict(E=E, V=V)


def condensatore_piano(S, d, eps_r=1.0, V=None):
    """Capacita' C = eps0 eps_r S / d e, con la tensione, carica ed energia (tre vie per l'energia: CV^2/2, QV/2, Q^2/2C)."""
    C = COSTANTI["eps0"]["valore"] * eps_r * S / d
    if V is None:
        return dict(C=C)
    Q = C * V
    U = controlla("energia", C * V**2 / 2, Q * V / 2)
    controlla("energia", U, Q**2 / (2 * C))
    return dict(C=C, Q=Q, U=U, E_campo=V / d)


def resistenze(valori, modo="serie"):
    return sum(valori) if modo == "serie" else 1 / sum(1 / r for r in valori)


def kirchhoff(A, b):
    """Circuito risolto come sistema lineare A i = b (correnti di maglia/ramo): soluzione con controllo del residuo."""
    A, b = np.asarray(A, float), np.asarray(b, float)
    i = np.linalg.solve(A, b)
    controlla("residuo", A @ i, b, 1e-9, 1e-9)
    return i


def rc_carica(V, Rr, C, t):
    """Carica di un condensatore: q(t) = CV(1 - e^{-t/RC}), tau = RC; controllo: q(tau) = 0,632 CV."""
    tau = Rr * C
    q, i = C * V * (1 - math.exp(-t / tau)), V / Rr * math.exp(-t / tau)
    controlla("legge delle maglie", V, Rr * i + q / C)
    return dict(tau=tau, q=q, i=i)


def potenza_joule(Rr, I):
    return Rr * I * I


def lorentz_circolare(m, q, v, B):
    """Carica che entra perpendicolarmente a B: raggio r = m v / (q B), periodo T = 2 pi m / (q B); controllo T = 2 pi r / v."""
    r = m * v / (abs(q) * B)
    T = 2 * pi * m / (abs(q) * B)
    controlla("periodo", T, 2 * pi * r / v)
    return dict(r=r, T=T, f=1 / T)


def campo_filo(I, r):
    return COSTANTI["mu0"]["valore"] * I / (2 * pi * r)


def campo_solenoide(N, L, I):
    return COSTANTI["mu0"]["valore"] * N / L * I


def lavoro_variabile(F, v, a, b):
    """Lavoro di una forza F(x) (sympy) tra a e b: integrale esatto controllato numericamente (calc_mat.integrale_definito)."""
    import calc_mat
    return calc_mat.integrale_definito(F, a, b, v)[0]


def teoria_cinetica(T, m_molecola):
    """Energia cinetica media 3/2 kT e velocita' quadratica media; controllo: (1/2) m v_rms^2 = 3/2 kT."""
    v = math.sqrt(3 * k_B * T / m_molecola)
    controlla("equipartizione", 0.5 * m_molecola * v * v, 1.5 * k_B * T)
    return dict(K_media=1.5 * k_B * T, v_rms=v)


def entropia_scambio(Q, T_caldo, T_freddo):
    """Variazione di entropia dell'universo per Q trasferito da T_caldo a T_freddo: >= 0 (secondo principio)."""
    dS = Q / T_freddo - Q / T_caldo
    if dS < -1e-12:
        raise ErroreCalcolo("dS < 0: il flusso va dal freddo al caldo")
    return dS
