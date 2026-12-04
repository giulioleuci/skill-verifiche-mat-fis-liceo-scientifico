"""verifica-calcoli: la fisica impone i valori attesi (conservazioni, dimensioni), i numeri del correttore vengono da risultati.json.
Esecuzione: python3 scripts/calcoli.py esegui 03_VERIFICA_FISICA_URTI  (dalla radice della skill; fallisce se un controllo non torna)"""
from pathlib import Path

import sympy as sp

import calc_fis as fis
from calc_risultati import Risultati

ris = Risultati(Path(__file__).resolve().parent.parent)
m1, m2, v1, V, u1, u2, m, M, h, g = sp.symbols("m1 m2 v1 V u1 u2 m M h g", positive=True)

# Es. 1: urto completamente anelastico (carrello 0,50 kg a 4,0 m/s contro 1,5 kg fermo)
Vl = fis.ricava(sp.Eq(m1 * v1, (m1 + m2) * V), V)                       # V in lettere dalla conservazione della q.d.m.
fis.verifica_dimensioni(Vl, {m1: "kg", v1: "m/s", m2: "kg"}, "m/s")
u = fis.urto_1d(0.50, 4.0, 1.5, 0.0, e=0)                                # controlla q.d.m. e K non aumentata
assert fis.uguali(fis.valuta(Vl, m1=0.50, v1=4.0, m2=1.5), u["u1"])       # lettere e numeri danno lo stesso valore
fis.verifica_dimensioni(m1 * v1**2 / 2, {m1: "kg", v1: "m/s"}, "J")
ris.expr("es1.V_lett", Vl)
ris.num("es1.Mtot", 0.50 + 1.5, "kg", 2)
ris.num("es1.V", u["u1"], "m/s", 2)
ris.num("es1.Ki", u["K_iniziale"], "J", 2)
ris.num("es1.Kf", u["K_finale"], "J", 2)
ris.num("es1.dK", u["dissipata"], "J", 2)
ris.num("es1.perc", u["dissipata"] / u["K_iniziale"] * 100, "", 2)

# Es. 2: urto elastico unidimensionale (2,0 kg a 4,0 m/s contro 3,0 kg fermo)
sol = sp.solve([sp.Eq(m1 * v1, m1 * u1 + m2 * u2), sp.Eq(m1 * v1**2, m1 * u1**2 + m2 * u2**2)], [u1, u2], dict=True)
sol = next(s for s in sol if s[u1] != v1)                                # esclude la soluzione banale «nessun urto»
assert fis.stessa_formula(sol[u1], (m1 - m2) / (m1 + m2) * v1) and fis.stessa_formula(sol[u2], 2 * m1 / (m1 + m2) * v1)
e = fis.urto_1d(2.0, 4.0, 3.0, 0.0, e=1)                                 # controlla q.d.m. e K conservata
assert e["u1"] < 0                                                       # il blocco leggero rimbalza: il commento ARG del correttore
for k_, val, un in (("u1", e["u1"], "m/s"), ("u2", e["u2"], "m/s"), ("Ki", e["K_iniziale"], "J"), ("Kf", e["K_finale"], "J")):
    ris.num(f"es2.{k_}", val, un, 2)
ris.num("es2.Mtot", 5.0, "kg", 2)
ris.num("es2.Ku1", 0.5 * 2.0 * e["u1"] ** 2, "J", 2)
ris.num("es2.Ku2", 0.5 * 3.0 * e["u2"] ** 2, "J", 4)

# Es. 3: pendolo balistico (20 g in un blocco di 1,98 kg, risalita di 10,0 cm; g = 9,81 m/s^2 dalle costanti della skill)
Vb = sp.sqrt(2 * g * h)
assert fis.stessa_formula(fis.ricava(sp.Eq((m + M) * V**2 / 2, (m + M) * g * h), V), Vb)
vl = fis.ricava(sp.Eq(m * sp.Symbol("v", positive=True), (m + M) * V), sp.Symbol("v", positive=True)).subs(V, Vb)
dati = dict(m=0.020, M=1.980, h=0.100)
Vn, vn = fis.valuta(Vb, **dati), fis.valuta(vl, **dati)                  # g da COSTANTI
fis.controlla("v = (m+M)/m V", vn, (0.020 + 1.980) / 0.020 * Vn)
fis.plausibile("velocita_proiettile", vn, 50, 1500)  # m/s: ordine di grandezza di un proiettile
ris.num("es3.m", dati["m"], "kg", 2)    # dati del testo convertiti in SI (20 g, 10,0 cm)
ris.num("es3.h", dati["h"], "m", 3)
ris.num("es3.V", Vn, "m/s", 3)
ris.num("es3.Mtot", 0.020 + 1.980, "kg", 3)
ris.num("es3.v", vn, "m/s", 2)
print(f"ok: V' = {u['u1']:.2f} m/s, dK = {u['dissipata']:.1f} J; u1 = {e['u1']:.2f}, u2 = {e['u2']:.2f} m/s; V = {Vn:.3f} m/s, v = {vn:.0f} m/s")
