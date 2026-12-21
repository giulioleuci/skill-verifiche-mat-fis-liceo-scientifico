"""Cinematica bidimensionale (3ª): lancio dal terrazzo, giostra, nuotatore nel canale.
Ogni risultato è controllato per due vie; i dati sono quelli scritti in prove/prova_A.tex.
Esecuzione: python3 scripts/calcoli.py esegui NN_NOME verifica_calcoli_A.py"""
import math
from pathlib import Path

import numpy as np
import sympy as sp

import calc_fis as fis
from calc_fis import controlla, g
from calc_risultati import Risultati

ris = Risultati(Path(__file__).resolve().parent.parent, "A")

# ---------- esercizio 1: lancio da un terrazzo (h = 8,0 m, v0 = 14 m/s, 35° sopra l'orizzontale) ----------
h, v0, alfa = 8.0, 14.0, math.radians(35)
v0x, v0y = fis.scomponi(v0, alfa)
t_sal = v0y / g                                    # la componente verticale si annulla
hmax = h + v0y**2 / (2 * g)
p = fis.moto_parabolico(v0, alfa, y0=h)            # via 1: ricetta della skill (controlla y(t_volo) = 0 e l'energia)
t = sp.symbols("t")
t_volo = max(sp.solve(sp.Eq(h + v0y * t - g * t**2 / 2, 0), t), key=float)   # via 2: radice positiva dell'equazione verticale
controlla("t_volo", p["t_volo"], float(t_volo))
controlla("hmax", p["hmax"], hmax)
vy_imp = v0y - g * p["t_volo"]
v_imp = math.hypot(v0x, vy_imp)
controlla("v_imp", v_imp, p["v_arrivo"])
ang_imp = math.degrees(math.atan2(-vy_imp, v0x))   # sotto l'orizzontale
assert abs(math.tan(math.radians(ang_imp)) - (-vy_imp) / v0x) < 1e-12
ris.num("es1.v0x", v0x, "m/s")
ris.num("es1.v0y", v0y, "m/s")
ris.num("es1.t_sal", t_sal, "s")
ris.num("es1.hmax", hmax, "m")
ris.num("es1.t_volo", p["t_volo"], "s")
ris.num("es1.gittata", p["gittata"], "m")
ris.num("es1.vy_imp", -vy_imp, "m/s")              # modulo della componente verso il basso
ris.num("es1.v_imp", v_imp, "m/s")
ris.num("es1.tan_imp", -vy_imp / v0x, "")
ris.num("es1.ang_imp", ang_imp, r"\degree", cifre=3)
t_alt = t_sal + math.sqrt(2 * hmax / g)            # secondo metodo: salita fino al vertice più caduta libera da hmax
controlla("t_volo (salita e discesa)", t_alt, p["t_volo"])
ris.num("es1.t_alt", t_alt, "s")
ris.num("es1.dv", v_imp - v0, "m/s", cifre=2)      # il modulo cresce: la pallina scende di 8,0 m
assert v_imp > v0 and hmax > h
x = np.linspace(0, p["gittata"], 40)
y = h + x * math.tan(alfa) - g * x**2 / (2 * (v0 * math.cos(alfa)) ** 2)
assert abs(y[-1]) < 1e-9 and abs(y.max() - hmax) < 0.01
punti = " ".join(f"({a:.3f},{b:.3f})" for a, b in zip(x, y))
ris.tex("es1.grafico", "\n".join([
    "\\begin{tikzpicture}\\begin{axis}[width=0.8\\linewidth,height=5.2cm,axis equal image,grid=both,grid style={gray!30},"
    "xlabel={$x\\,(\\mathrm{m})$},ylabel={$y\\,(\\mathrm{m})$},ymin=0,ymax=12.5,/pgf/number format/use comma]",
    f"\\addplot[black,thick,smooth] coordinates {{{punti}}};",
    f"\\addplot[gray,dashed] coordinates {{(0,{hmax:.3f}) ({x[np.argmax(y)]:.3f},{hmax:.3f})}};",
    "\\end{axis}\\end{tikzpicture}"]))

# ---------- esercizio 2: seggiolino su una circonferenza (R = 5,0 m, T = 6,0 s), istante t = 1,0 s ----------
R, T, tt = 5.0, 6.0, 1.0
c = fis.circolare(R, T)
f = 1 / T
fase = c["omega"] * tt                             # angolo percorso
vx, vy = -c["v"] * math.sin(fase), c["v"] * math.cos(fase)
ax, ay = -c["a_c"] * math.cos(fase), -c["a_c"] * math.sin(fase)
posizione = np.array([R * math.cos(fase), R * math.sin(fase)])
# seconda via: derivata numerica della posizione
d = 1e-6
numerica = (np.array([R * math.cos(c["omega"] * (tt + d)), R * math.sin(c["omega"] * (tt + d))]) - posizione) / d
controlla("velocità numerica", numerica, [vx, vy], 1e-5, 1e-5)
controlla("modulo v", math.hypot(vx, vy), c["v"])
controlla("modulo a", math.hypot(ax, ay), c["a_c"])
controlla("a ⟂ v", vx * ax + vy * ay, 0, ass=1e-9)
ris.num("es2.f", f, "Hz")
ris.num("es2.omega", c["omega"], "rad/s")
ris.num("es2.v", c["v"], "m/s")
ris.num("es2.ac", c["a_c"], "m/s^2")
ris.num("es2.fase", math.degrees(fase), r"\degree", cifre=2)
ris.num("es2.vx", vx, "m/s")
ris.num("es2.vy", vy, "m/s")
ris.num("es2.ax", ax, "m/s^2")
ris.num("es2.ay", ay, "m/s^2")
ris.num("es2.v_ver", math.hypot(vx, vy), "m/s")
ris.num("es2.a_ver", math.hypot(ax, ay), "m/s^2")

px, py = R * math.cos(fase) / R * 1.6, R * math.sin(fase) / R * 1.6      # figura in scala: raggio 1,6 cm
ris.tex("es2.schema", "\n".join([
    "\\begin{tikzpicture}[>=stealth]",
    "\\draw[gray!50] (0,0) circle (1.6);",
    "\\draw[->,thin] (-2,0)--(2.4,0) node[right]{$x$};",
    "\\draw[->,thin] (0,-2)--(0,2.2) node[above]{$y$};",
    "\\fill (1.6,0) circle (1.5pt) node[below right]{$t=0$};",
    "\\draw[->,thick] (1.6,0)--(1.6,1.0) node[right]{$\\vec v$};",
    "\\draw[->,thick] (1.6,0)--(0.6,0) node[below]{$\\vec a$};",
    f"\\fill ({px:.3f},{py:.3f}) circle (1.5pt) node[above right]{{$t=\\um{{1.0}}{{s}}$}};",
    f"\\draw[->,thick] ({px:.3f},{py:.3f})--({px - math.sin(fase):.3f},{py + math.cos(fase):.3f}) node[left]{{$\\vec v$}};",
    f"\\draw[->,thick] ({px:.3f},{py:.3f})--({px - math.cos(fase):.3f},{py - math.sin(fase):.3f}) node[left]{{$\\vec a$}};",
    "\\end{tikzpicture}"]))

# ---------- esercizio 3: nuotatore in un canale (larghezza 60 m, corrente 0,80 m/s, nuoto 1,5 m/s) ----------
W, u, vn = 60.0, 0.80, 1.5
s, th, tp = sp.symbols("s th tp", positive=True)
sol = sp.solve([vn * sp.sin(th) - u, W / (vn * sp.cos(th)) - tp], [th, tp], dict=True)[0]   # via 1: sistema simbolico
theta = float(sol[th])
v_trasv = math.sqrt(vn**2 - u**2)                  # via 2: Pitagora sulle componenti
controlla("theta", math.sin(theta), u / vn)
controlla("tempo", float(sol[tp]), W / v_trasv)
t_att, t_perp = W / v_trasv, W / vn
deriva = u * t_perp
assert t_att > t_perp
ris.num("es3.sin", u / vn, "", 2)
ris.num("es3.theta", math.degrees(theta), r"\degree", cifre=3)
ris.num("es3.v_trasv", v_trasv, "m/s")
ris.num("es3.t_att", t_att, "s")
ris.num("es3.t_perp", t_perp, "s", cifre=2)
ris.num("es3.deriva", deriva, "m", cifre=2)
ris.num("es3.dt", t_att - t_perp, "s")
print(f"lancio: t_volo {p['t_volo']:.3f} s, gittata {p['gittata']:.2f} m, hmax {hmax:.2f} m, v_imp {v_imp:.2f} m/s a {ang_imp:.1f}°")
print(f"giostra: v {c['v']:.3f} m/s, a {c['a_c']:.3f} m/s², dopo 1,0 s v=({vx:.3f}; {vy:.3f}) a=({ax:.3f}; {ay:.3f})")
print(f"nuotatore: θ {math.degrees(theta):.1f}°, t {t_att:.1f} s (perpendicolare {t_perp:.1f} s, deriva {deriva:.1f} m)")
