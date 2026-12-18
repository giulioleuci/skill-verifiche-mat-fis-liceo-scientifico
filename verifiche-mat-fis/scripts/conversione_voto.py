"""Conversione deterministica del totale su 1000 in voto decimale (usata da quiz.py, importa.py e statistiche.py).

L'agente non assegna punteggi né voti agli elaborati: i totali vengono da software (quiz a risposta univoca) o dai
punteggi decisi dal docente e importati con importa.py. Qui non c'è altro che la conversione.
"""
import math

PASSO, VOTO_MIN = 25, 200  # arrotondamento del totale e voto minimo (2), in punti su 1000


def voto(totale):
    """(etichetta, decimale) dal totale su 1000: 500=5, 525=5+, 550=5½, 575=6-."""
    t = round(totale, 6)  # i float sbagliano di poco: 537,4999999999999 deve valere 537,5 (5½)
    r = max(VOTO_MIN, math.floor(t / PASSO + 0.5) * PASSO)
    v, resto = divmod(r, 100)
    return {0: f"{v}", 25: f"{v}+", 50: f"{v}½", 75: f"{v + 1}-"}[resto], r / 100
