"""verifica-calcoli: riproduce con sympy ogni risultato dei blocchi di recupero (generatori/recupero_blocchi.py).
Esecuzione: python3 verifica_calcoli.py (fallisce se un controllo non torna)"""
from sympy import Interval, Line, Point, Rational, S, expand, oo, solve, solve_univariate_inequality, symbols

x, y, k, t = symbols("x y k t")
ok = lambda nome, cond: print(("ok   " if cond else "ERRORE ") + nome) or (cond or exit(1))

# Equazioni e disequazioni
ok("2x-5>3x+1 -> x<-6", solve_univariate_inequality(2*x - 5 > 3*x + 1, x, relational=False) == Interval.open(-oo, -6))
ok("(x-1)(x+4)<=0 -> [-4,1]", solve_univariate_inequality((x - 1)*(x + 4) <= 0, x, relational=False) == Interval(-4, 1))
ok("sistema 2x-1>3, x+4<=9 -> (2,5]", solve_univariate_inequality(2*x - 1 > 3, x, relational=False).intersect(solve_univariate_inequality(x + 4 <= 9, x, relational=False)) == Interval.Lopen(2, 5))
# Retta
A, B = Point(1, -1), Point(5, 7)
ok("retta AB: 2x-y-3=0", expand(Line(A, B).equation(x, y) + 4*(2*x - y - 3)) == 0)
ok("AB = 4*sqrt(5)", A.distance(B) == 4*S(5)**Rational(1, 2))
ok("parallela y=-3x+5, perpendicolare y=x/3+5", Line((0, 5), slope=-3).equation(x, y) == 3*x + y - 5 and Line((0, 5), slope=Rational(1, 3)).equation(x, y) == -x/3 + y - 5)
ok("distanza (2,-3) da 3x-4y+2=0 = 4", Rational(abs(3*2 - 4*(-3) + 2), 5) == 4)
# Fasci di rette
ok("centro (-1,2)", solve([x + y - 1, x - y + 3], [x, y]) == {x: -1, y: 2})
ok("per (2,0): k=-5, 2x+3y-4=0", solve(k*(2 - 1) + (2 + 3), k) == [-5] and expand(-5*(x + y - 1) + (x - y + 3)) == -4*x - 6*y + 8)
ok("parallela all'asse x: k=-1, y=2, passa per il centro", solve(k + 1, k) == [-1] and expand(-(x + y - 1) + (x - y + 3)) == 4 - 2*y and 4 - 2*2 == 0)
# Forma parametrica
ok("A(1,2) B(4,6): v=(3,4)", (4 - 1, 6 - 2) == (3, 4))
ok("x=2-t,y=1+3t: 3x+y-7=0, t=2 -> (0,7)", expand(3*(2 - t) + (1 + 3*t) - 7) == 0 and (2 - 2, 1 + 3*2) == (0, 7))
ok("P(5,-5) non appartiene (t=-3 -> y=-8)", 1 + 3*solve(2 - t - 5, t)[0] == -8 != -5)
