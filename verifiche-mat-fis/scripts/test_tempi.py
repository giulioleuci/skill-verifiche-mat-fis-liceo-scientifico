"""Tempi: stima per punto, margine minimo, fattore delle versioni ridotte o adattate, coerenza peso/tempo. python scripts/test_tempi.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import brief
import cartelle
import progetto
import tempi

assert tempi.contatore_parole("Calcola $x^2+1$ e \\textbf{scrivi} la retta per due punti.") == 7
assert tempi.operazioni("x**2 + 3*x + 1") >= 4
s = tempi.stima_punto(30, 3, 2, True, "medio")
assert s == {"comprensione": 3, "svolgimento": 14, "controllo": 3}, s
assert tempi.stima_punto(30, 3, 2, True, "basso")["svolgimento"] > s["svolgimento"] > tempi.stima_punto(30, 3, 2, True, "alto")["svolgimento"]

TESTA = "| " + " | ".join(["ID", "Consegna", "Obiettivo", "Sigla", "Livello", "Minimo", "Dipendenze", "Figura", "Supporti", "Comprensione", "Svolgimento", "Controllo"]) + " |\n|" + "---|" * 12 + "\n"


def prova(minuti, durata, classe="medio", **meta):
    with tempfile.TemporaryDirectory() as t:
        c = cartelle.nuova(t, "tempi", "prova")
        progetto.versione(c, "A", durata, "Palatino")
        if meta:
            progetto.versione(c, "B", durata, "Palatino", riferimento="A", metadati=meta)
        brief.nuova(c)
        brief.imposta(c, {"livello_classe": classe})
        riga = lambda i, m: f"| {i} | Scrivi la retta. | Retta | retta_analitica | 1 | sì | — | — | — | {m[0]} | {m[1]} | {m[2]} |"
        testo = "# A\n\n" + TESTA + "\n".join(riga(i, m) for i, m in enumerate(minuti, 1)) + f"\n\nStima {sum(map(sum, minuti))} min. Disponibili {durata} min. Margine {durata - sum(map(sum, minuti))} min.\n"
        for v in ("A", "B") if meta else ("A",):
            cartelle.percorso(c, "scaletta", v).write_text(testo, encoding="utf-8")
        return tempi.verifica(c, "B" if meta else "A")


r = prova([(5, 20, 5)] * 2, 100)           # 60 su 100: margine 40%
assert not r["problemi"] and r["margine_pct"] == 40
r = prova([(5, 30, 5)] * 2, 100)           # 80 su 100: margine 20% >= 15% (medio)
assert not r["problemi"]
r = prova([(5, 35, 5)] * 2, 100)           # 90 su 100: margine 10% < 15%
assert [x["regola"] for x in r["problemi"]] == ["REGOLA-TEM-01"], r
assert not prova([(5, 35, 5)] * 2, 100, "alto")["problemi"], "alto: margine minimo 10%"
assert prova([(5, 30, 5)] * 2, 100, "basso")["problemi"] == [], "basso: 20% esatto"
r = prova([(5, 20, 5)] * 2, 100, base="A", tipo="ridotta")
assert [x["regola"] for x in r["problemi"]] == ["REGOLA-TEM-02"], "versione ridotta o adattata senza fattore"
assert not prova([(5, 20, 5)] * 2, 100, base="A", tipo="parallela")["problemi"], "parallela: nessun fattore"
r = prova([(5, 20, 5)] * 2, 100, base="A", tipo="ridotta", fattore_tempo=1.5)  # 60 x 1,5 = 90: margine 10% < 15%
assert [x["regola"] for x in r["problemi"]] == ["REGOLA-TEM-01"] and r["stima_minuti"] == 90, r
assert not prova([(5, 20, 5)] * 2, 100, base="A", tipo="ridotta", fattore_tempo=1.2)["problemi"]
print("ok")
