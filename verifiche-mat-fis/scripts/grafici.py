#!/usr/bin/env python3
"""Grafici anonimi (PNG, matplotlib) dei dati già scritti negli ODS: file separati, mai dentro il foglio."""
from pathlib import Path


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _salva(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    _plt().close(fig)
    return Path(path)


def istogramma(fasce, path, titolo="Distribuzione dei punteggi"):
    """fasce: [[etichetta, n], ...]."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.bar([str(f[0]) for f in fasce], [f[1] for f in fasce], color="#4C78A8")
    ax.set(title=titolo, xlabel="Fascia %", ylabel="Studenti")
    ax.tick_params(axis="x", rotation=45)
    return _salva(fig, path)


def esiti_domande(domande, path, titolo="Esiti per domanda"):
    """domande: [[foglio, corrette, errate, non date, ...], ...] (colonne del foglio «Domande»)."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(max(5, 0.5 * len(domande) + 2), 3.5))
    base = [0] * len(domande)
    for k, (nome, colore) in enumerate((("Corrette", "#54A24B"), ("Errate", "#E45756"), ("Non date", "#BAB0AC")), 1):
        v = [d[k] for d in domande]
        ax.bar([d[0] for d in domande], v, bottom=base, label=nome, color=colore)
        base = [b + x for b, x in zip(base, v)]
    ax.set(title=titolo, ylabel="Studenti")
    ax.legend()
    return _salva(fig, path)


def andamento(prove, voci, valori, path, titolo="Media % per prova"):
    """valori[i][j] = media % della prova i per la voce j (None = assente)."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(7, 3.5))
    for j, voce in enumerate(voci):
        ax.plot(prove, [v[j] for v in valori], marker="o", label=voce)
    ax.set(title=titolo, ylabel="%")
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    return _salva(fig, path)
