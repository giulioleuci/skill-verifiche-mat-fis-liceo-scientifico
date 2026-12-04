"""Domande del quiz di cinematica (esito dell'intervista di quiz-domande). Le tre domande numeriche hanno risposta e distrattori
calcolati da calc_varianti (formula e dati: gli errori tipici sono espressioni, non numeri scritti a mano); le altre sono testuali.
Scrive domande/domande_cinematica.json e controlli/distrattori.txt (quale errore produce ogni distrattore) nella cartella del quiz."""
import json
from pathlib import Path

import sympy as sp

import calc_varianti as var

s, t, a = sp.symbols("s t a", positive=True)
SI = lambda unita: lambda n: rf"$\SI{{{n}}}{{{unita}}}$"


def numerica(testo, formula, dati, unita, ind, extra, arg="cinematica_mru"):
    q, sp_ = var.domanda(testo, formula, dati, argomento=arg, indicatore=ind, formato=SI(unita), extra=extra)
    return q, sp_


def costruisci():
    spieg, domande = [], []
    q1, e1 = numerica(r"Un'auto percorre $\SI{120}{km}$ in $\SI{2}{h}$. La velocità media è:", s / t, {s: 120, t: 2}, "km/h", "ANA",
                      {"moltiplica spazio e tempo": s * t, "dimezza il risultato": s / t / 2, "somma spazio e tempo": s + t})
    q1b, e1b = numerica(r"Un treno percorre $\SI{150}{km}$ in $\SI{3}{h}$. La velocità media è:", s / t, {s: 150, t: 3}, "km/h", "ANA",
                        {"moltiplica spazio e tempo": s * t, "dimezza il risultato": s / t / 2, "somma spazio e tempo": s + t})
    q1["versioni"] += q1b["versioni"]
    domande.append(q1); spieg += e1 + e1b
    q2, e2 = numerica(r"Un corpo parte da fermo con accelerazione $\SI{2}{m/s^2}$. Dopo $\SI{5}{s}$ la velocità è:", a * t, {a: 2, t: 5}, "m/s", "SVI",
                      {"usa il quadrato del tempo": a * t**2, "divide il tempo per l'accelerazione": t / a, "somma accelerazione e tempo": a + t}, "cinematica_mrua")
    q3, e3 = numerica(r"Con la stessa accelerazione $\SI{2}{m/s^2}$ da fermo, lo spazio percorso in $\SI{5}{s}$ è:", a * t**2 / 2, {a: 2, t: 5}, "m", "SVI",
                      {"dimentica il fattore 1/2": a * t**2, "usa $at$ al posto di $at^2/2$": a * t, "dimentica l'accelerazione": t**2 / 2}, "cinematica_mrua")
    domande += [q2, q3]
    spieg += e2 + e3
    domande += [
        {"argomento": "cinematica_mru", "indicatore": "ARG", "versioni": [{"testo": "Nel moto rettilineo uniforme il grafico spazio-tempo è:", "corretta": "una retta inclinata", "errate": ["una parabola", "una retta orizzontale", "un'iperbole"]}]},
        {"argomento": "cinematica_mrua", "indicatore": "ANA", "versioni": [{"testo": r"Quale grandezza si misura in $\si{m/s^2}$?", "corretta": "l'accelerazione", "errate": ["la velocità", "lo spostamento", "la potenza"]}]},
        {"argomento": "cinematica_mrua", "indicatore": "COM", "versioni": [{"testo": "Un grafico velocità-tempo è una retta orizzontale: il moto è:", "corretta": "uniforme", "errate": ["uniformemente accelerato", "fermo", "circolare"]}]},
    ]
    return domande, spieg


def scrivi(quiz):
    domande, spieg = costruisci()
    (Path(quiz) / "domande/domande_cinematica.json").write_text(json.dumps(domande, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (Path(quiz) / "controlli/distrattori.txt").write_text("".join(f"{alt}\t{err}\n" for alt, err in spieg), encoding="utf-8")


if __name__ == "__main__":
    print(json.dumps(costruisci()[0], ensure_ascii=False)[:300])
