"""Non riuso dei dati: storico per anno scolastico, prove per assenti, versioni derivate escluse. python scripts/test_storico_dati.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import calc_varianti as var
import cartelle
import progetto
import storico_dati as sd

assert sd.anno_scolastico("2026-12-21") == "2026/27" and sd.anno_scolastico("2027-03-01") == "2026/27" and sd.anno_scolastico("2027-09-01") == "2027/28"
assert sd.numeri("\\begin{document}Un carrello di \\um{0.50}{kg} a \\SI{4.0}{m/s}, $2x+1=7$ e % commento 99\n\\end{document}") == ["0.50", "4.0", "7"]
assert sd.numeri("\\begin{document}10 kg, 20 m, 100 s, 1.0, 2 e $v=2{,}5$") == ["10", "100", "2.5", "20"], "solo 0, 1 e 2 sono banali"

TESTO = lambda dati, frase: "\\begin{document}\n\\question " + frase + " " + dati + "\n\\end{document}\n"
A = TESTO("Massa \\um{0.50}{kg}, velocità \\um{4.0}{m/s}, massa \\um{1.5}{kg}.", "Un carrello urta un secondo carrello fermo e restano agganciati. Calcola la velocità finale.")
B_ass_stessi_dati = TESTO("Massa \\um{0.5}{kg}, velocità \\um{3.0}{m/s}.", "Una palla di gomma colpisce una parete verticale e rimbalza. Determina l'impulso.")
C_ass_testo_uguale = TESTO("Massa \\um{0.70}{kg}, velocità \\um{5.0}{m/s}, massa \\um{2.5}{kg}.", "Un carrello urta un secondo carrello fermo e restano agganciati. Calcola la velocità finale.")
D_ass_ok = TESTO("Massa \\um{0.70}{kg}, velocità \\um{5.0}{m/s}.", "Una palla di gomma colpisce una parete verticale e rimbalza. Determina l'impulso.")

with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "storico", "prova")
    for v, tipo, tex in (("A", None, A), ("R", "ridotta", A)):
        progetto.versione(c, v, 60, "Palatino", metadati={"tipo": tipo} if tipo else None)
        cartelle.percorso(c, "prova", v).write_text(tex, encoding="utf-8")
    try:
        progetto.versione(c, "B", 60, "Palatino", metadati={"tipo": "assenti"})
        raise SystemExit("assenti e prova ordinaria nella stessa cartella")
    except ValueError:
        pass
    ass = cartelle.nuova(t, "assenti", "prova")  # giorno diverso: cartella a parte
    for v, tex in (("B", B_ass_stessi_dati), ("C", C_ass_testo_uguale), ("D", D_ass_ok)):
        progetto.versione(ass, v, 60, "Palatino", metadati={"tipo": "assenti"})
        cartelle.percorso(ass, "prova", v).write_text(tex, encoding="utf-8")
    assert sd.registra(c, "R") is None, "le versioni ridotte non entrano nello storico"
    sd.registra(c, "A", "2026-12-21")
    s = json.loads(sd._file(c).read_text(encoding="utf-8"))
    assert list(s) == ["2026/27"] and list(s["2026/27"]) == [f"{c.name}/A"], s
    r = lambda v: {(x["regola"], x["severita"]) for x in sd.controlla(ass if v in "BCD" else c, v, "2026-12-22")}
    assert r("B") == {("REGOLA-STO-01", "errore")}, r("B")        # 0.5 = 0.50 già usato
    assert ("REGOLA-STO-02", "errore") in r("C"), r("C")           # stesso testo
    assert r("D") == set(), r("D")
    assert r("R") == set() and r("A") == set()
    assert sd.controlla(ass, "B", "2027-10-01") == [], "anno scolastico successivo: storico non pluriennale"
    assert sd.dati_esclusi(c, "2026-12-22") == {0.5, 4.0, 1.5}
    d = var.cerca_dati(lambda g: {"a": g.randint(1, 9)}, lambda d: True, 3, seed=1, escludi_numeri={3.0, 4.0})
    assert all(x["a"] not in (3, 4) for x in d)
print("ok")
