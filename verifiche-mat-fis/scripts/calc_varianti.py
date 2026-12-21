"""Varianti numeriche e distrattori calcolati: dati scelti da una ricerca deterministica (seed fisso), onere di calcolo confrontabile,
distrattori ottenuti applicando errori tipici alla formula. Uso: `import calc_varianti as var`.
"""
import math
import random
from fractions import Fraction

import sympy as sp

from calc_fis import ErroreCalcolo


def pulito(valore, den_max=10, decimali=2):
    """Risultato 'scolastico': frazione con denominatore <= den_max, oppure numero con al piu' `decimali` cifre decimali."""
    f = Fraction(valore).limit_denominator(1000)
    return f.denominator <= den_max or abs(float(valore) - round(float(valore), decimali)) < 1e-9


def _usa(d, numeri):
    return bool(numeri) and any(isinstance(x, (int, float, Fraction)) and abs(x) not in (0, 1, 2) and float(x) in numeri for x in d.values())


def cerca_dati(genera, vincolo, quanti=1, seed=0, tentativi=20000, esclusi=(), escludi_numeri=()):
    """Primi `quanti` insiemi di dati distinti prodotti da genera(rng) che soddisfano vincolo(dati); `esclusi`: dati della versione originale; `escludi_numeri`: numeri già usati nell'anno (storico_dati.dati_esclusi), banali 0, ±1, 2 ammessi.
    Deterministico: stesso seed, stessi dati. Solleva ErroreCalcolo se la ricerca fallisce."""
    rng, trovati = random.Random(seed), []
    for _ in range(tentativi):
        d = genera(rng)
        if d not in trovati and d not in esclusi and not _usa(d, escludi_numeri) and vincolo(d):
            trovati.append(d)
            if len(trovati) == quanti:
                return trovati
    raise ErroreCalcolo(f"nessun insieme di dati valido in {tentativi} tentativi: allenta il vincolo")


def onere(passi):
    """Carico di calcolo di una soluzione: `passi` = lista di espressioni sympy (risultati intermedi e finale).
    Ritorna passi, operazioni (count_ops totale) e cifre del numero razionale piu' grande."""
    cifre = 0
    for p in passi:
        for a in sp.preorder_traversal(sp.nsimplify(p)):
            if a.is_Rational:
                cifre = max(cifre, len(str(abs(a.p))), len(str(a.q)))
    return dict(passi=len(passi), operazioni=sum(sp.count_ops(p) for p in passi), cifre=cifre)


def confronta_onere(a, b, tolleranza=0.25):
    """Versioni parallele A e B: i passi devono coincidere e operazioni e cifre non scostarsi piu' della tolleranza relativa. Ritorna (ok, rapporti)."""
    r = {k: max(a[k], b[k]) / max(1, min(a[k], b[k])) - 1 for k in ("operazioni", "cifre")}
    return a["passi"] == b["passi"] and all(v <= tolleranza for v in r.values()), r


def errori_tipici(formula, dati, escludi=(), extra=None):
    """Distrattori da una formula sympy e dai dati: [(descrizione, valore)] diversi dal risultato corretto e fra loro.
    Errori: quadrato dimenticato o aggiunto, segno di un termine, fattore numerico dimenticato, moltiplica al posto di dividere e viceversa,
    somma al posto del prodotto, reciproco, ordine di grandezza (x1000). `escludi`: parti di descrizione da scartare (es. 'unità');
    `extra`: {descrizione: espressione sympy del risultato errato} scelti dal docente, messi per primi."""
    ok = float(formula.subs(dati))
    cand = dict(extra or {})
    for p in sorted(sp.preorder_traversal(formula), key=lambda n: not n.is_Pow):
        if p.is_Pow and p.exp == 2:
            cand[f"manca il quadrato di {sp.latex(p.base)}"] = formula.xreplace({p: p.base})
        if p.is_Pow and p.exp == -1:
            cand[f"moltiplica per {sp.latex(p.base)} invece di dividere"] = formula.xreplace({p: p.base})
        if p.is_Add:
            for t in p.args:
                cand[f"segno sbagliato del termine {sp.latex(t)}"] = formula.xreplace({p: p - 2 * t})
        if p.is_Mul:
            letterali = [f for f in p.args if not f.is_Number]
            for a in p.args:
                if a.is_Rational and a not in (1, -1):
                    cand[f"fattore {sp.latex(a)} dimenticato"] = formula.xreplace({p: p / a})
            if len(letterali) >= 2 and not any(f.is_Pow and f.exp == -1 for f in letterali):
                cand["somma al posto del prodotto"] = formula.xreplace({p: sp.Add(*letterali)})
            for f in letterali:
                if f.is_Symbol:
                    cand[f"divide per {sp.latex(f)} invece di moltiplicare"] = formula.xreplace({p: p / f**2})
                    cand[f"usa il quadrato di {sp.latex(f)}"] = formula.xreplace({p: p * f})
    cand["reciproco del risultato"] = 1 / formula
    cand["errore di unità (fattore 1000)"] = formula * 1000
    out = []
    for d, e in cand.items():
        if any(x in d for x in escludi):
            continue
        try:
            v = float(sp.sympify(e).subs(dati))
        except (TypeError, ZeroDivisionError):
            continue
        if math.isfinite(v) and not math.isclose(v, ok, rel_tol=1e-6) and all(not math.isclose(v, w, rel_tol=1e-6) for _, w in out):
            out.append((d, v))
    return out


def domanda(testo, formula, dati, quanti=3, cifre=3, colonne=2, argomento=None, indicatore=None, punti=None, formato=str, escludi=("unità",), extra=None):
    """Domanda nel formato di domande_foglio.py: risposta corretta e `quanti` distrattori da errori tipici, con `cifre` cifre significative.
    `formato`: funzione che trasforma il numero (stringa) nel testo dell'alternativa, per esempio con l'unita' in LaTeX.
    Ritorna (dict domanda, spiegazioni [(alternativa, errore)]). Alternative distinte anche dopo l'arrotondamento a `cifre` cifre, senza zeri finali; `extra` come in errori_tipici."""
    from calc_risultati import normalizza, sig
    corretta = normalizza(sig(float(formula.subs(dati)), cifre))
    errate, spieg = [], []
    for d, v in errori_tipici(formula, dati, escludi, extra):
        s = normalizza(sig(v, cifre))
        if s != corretta and s not in errate:
            errate.append(s)
            spieg.append((formato(s), d))
        if len(errate) == quanti:
            break
    if len(errate) < quanti:
        raise ErroreCalcolo(f"solo {len(errate)} distrattori distinti su {quanti}: aggiungi errori tipici")
    v = {"testo": testo, "corretta": formato(corretta), "errate": [formato(e) for e in errate], "colonne": colonne, **({"punti": punti} if punti else {})}
    q = {"versioni": [v], **({"argomento": argomento} if argomento else {}), **({"indicatore": indicatore} if indicatore else {})}
    return q, spieg
