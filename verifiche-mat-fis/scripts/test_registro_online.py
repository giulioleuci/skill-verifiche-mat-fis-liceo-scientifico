#!/usr/bin/env python3
"""Test di regressione di registro_online.py (alunni fittizi, CSV sintetico)."""
import csv
import json
import tempfile
from pathlib import Path

from openpyxl import load_workbook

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
        al = load_workbook(d / "analisi.xlsx")["Alunni"]
        r = {row[0]: row for row in al.iter_rows(min_row=2, values_only=True)}
        assert [r[c][1] for c in ("S01", "S02", "S03")] == [6.0, 5.75, 7.5], r  # S03: (8*50 + 7*50)/100, il recupero T2 sostituisce T1
        assert r["S02"][5] == ro.PREFISSO + "Fasci di rette", r["S02"][5]  # 50% < 60, lavoro_energia_def 100%
        ins = load_workbook(d / "insufficienti.xlsx")["Alunni"]
        assert [row[0] for row in ins.iter_rows(min_row=2, values_only=True)] == ["S02"], "soglia: 5,75 in giù, 6 escluso"
        ins.parent["Alunni"].cell(2, 6).value = ro.PREFISSO + "Lavoro, energia e potenza, Fasci di rette"  # modifica del docente
        ins.parent.save(d / "insufficienti.xlsx")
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
        wb = load_workbook(d / "analisi.xlsx")
        assert wb["Alunni"]["A2"].value == "S01" and wb["Alunni"]["B2"].value is None
        assert wb["Classe"]["B3"].value is None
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
