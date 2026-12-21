#!/usr/bin/env python3
"""Test di regressione di registro_online.py (alunni fittizi, CSV sintetico)."""
import csv
import json
import tempfile
from pathlib import Path

import tabelle

import registro_online as ro

H = ["Tipo riga", "ID prova", "Prova", "Evidenza", "Indicatore", "Argomento", "Data", "Peso prova", "Peso evidenza (punti)", "Quota individuale", ""]
RIGHE = [
    ["Scritto", "T1", "Prova uno", "", "", "", "2026-01-10", "50,00%", "", "", "", "", ""],
    ["Evidenza", "T1", "Prova uno", "E01", "ANA", "fasci_rette", "2026-01-10", "50,00%", "100", "", "100", "50", "20"],
    ["Evidenza", "T1", "Prova uno", "E02", "SVI", "lavoro_energia_def", "2026-01-10", "50,00%", "100", "", "100", "100", "10"],
    ["Stato recupero", "T1", "Prova uno", "", "", "", "2026-01-10", "50,00%", "", "", "", "", "Ancora insufficiente"],
    ["Voto finale", "T1", "Prova uno", "", "", "", "2026-01-10", "50,00%", "", "", "6", "5,75", "4"],
    ["Orale", "O1", "", "", "", "", "2026-01-20", "50,00%", "", "", "", "", "70"],
    ["Scritto", "T2", "Prova uno", "", "", "", "2026-02-10", "50,00%", "", "", "", "", ""],  # recupero: sostituisce T1 per chi lo svolge
    ["Evidenza", "T2", "Prova uno", "E01", "ANA", "fasci_rette", "2026-02-10", "50,00%", "100", "", "", "", "100"],
    ["Voto finale", "T2", "Prova uno", "", "", "", "2026-02-10", "50,00%", "", "", "", "", "8"],
]


def prova():
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "r.csv"
        with open(f, "w", newline="", encoding="utf-8") as o:
            csv.writer(o).writerows([H] + RIGHE)
        ro.cmd_analizza("3A_MAT", f, t, [])
        d = Path(t) / "_registro/3A_MAT"
        al = tabelle.apri(d / "analisi.ods")["Alunni"]
        r = {row[0]: row for row in al.righe[1:]}
        assert [r[c][1] for c in ("S01", "S02", "S03")] == [6.0, 5.75, 7.5], r  # S03: (8*50 + 7*50)/100, il recupero T2 sostituisce T1
        assert r["S02"][5] == ro.PREFISSO + "Fasci di rette", r["S02"][5]  # 50% < 60, lavoro_energia_def 100%
        lb = tabelle.apri(d / "insufficienti.ods")
        ins = lb["Alunni"]
        assert [row[0] for row in ins.righe[1:]] == ["S02"], "soglia: 5,75 in giù, 6 escluso"
        ins.imposta(2, 6, ro.PREFISSO + "Lavoro, energia e potenza, Fasci di rette")  # modifica del docente
        lb.salva(d / "insufficienti.ods")
        ro.cmd_gruppi("3A_MAT", t)
        g = json.loads((d / "gruppi_recupero.json").read_text(encoding="utf-8"))
        assert g[0]["argomenti"] == ["Fasci di rette", "Lavoro, energia e potenza"], g  # la virgola nel nome non separa
        prima = (d / "registro.csv").read_bytes()
        f.write_text("CSV,non,valido\n", encoding="utf-8")
        try:
            ro.cmd_analizza("3A_MAT", f, t, [])
        except SystemExit as exc:
            assert "Quota individuale" in str(exc)
        else:
            raise AssertionError("CSV non valido accettato")
        assert (d / "registro.csv").read_bytes() == prima
        with f.open("w", newline="", encoding="utf-8") as o:
            csv.writer(o).writerows([H, RIGHE[0][:10]])
        ro.cmd_analizza("3A_MAT", f, t, [])
        wb = tabelle.apri(d / "analisi.ods")
        assert wb["Alunni"].valore(2, 1) == "S01" and wb["Alunni"].valore(2, 2) is None
        assert wb["Classe"].valore(3, 2) is None
        ro.cmd_analizza("3A_MAT", d / "registro.csv", t, [])
    assert ro.elenco("", set()) == []
    with tempfile.TemporaryDirectory() as t:
        fonte = Path(t) / "prova.csv"
        fonte.write_text(",".join(H + ["Nome_Fittizio"]) + "\n" + ",".join(RIGHE[0]))
        try:
            ro.leggi(fonte)
        except SystemExit as errore:
            assert "Nome_Fittizio" not in str(errore)
        else:
            raise AssertionError("Intestazione individuale accettata")
    print("test_registro_online: ok")


if __name__ == "__main__":
    prova()
