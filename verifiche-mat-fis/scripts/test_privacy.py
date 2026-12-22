"""Privacy: ID neutri per le versioni adattate, parole sensibili, soglia minima nelle statistiche. python scripts/test_privacy.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cartelle
import progetto
import statistiche


def rifiuta(f, *a, **k):
    try:
        f(*a, **k)
    except SystemExit:
        return True
    return False


with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(t, "privacy", "prova")
    progetto.versione(c, "A", 60, "Palatino")
    for brutto in ("A_DSA", "A_BES", "PDP", "A_PEI2", "ADHD"):
        assert rifiuta(progetto.versione, c, brutto, 60, "Palatino"), brutto
    assert rifiuta(progetto.versione, c, "A_TEMPO", 60, "Palatino", metadati={"tipo": "adattata"}), "una adattata si chiama <BASE>_ADATTATA"
    ad = cartelle.nuova(t, "adattate", "prova")  # le adattate hanno una cartella dedicata
    progetto.versione(ad, "A_ADATTATA", 60, "OpenDyslexic", metadati={"tipo": "adattata"})
    progetto.versione(ad, "A_ADATTATA2", 60, "OpenDyslexic", metadati={"tipo": "adattata"})
    for ID, meta in (("A_ADATTATA3", {"tipo": "adattata"}), ("A_TEMPO", {"tipo": "ridotta", "non_sottoinsieme": True})):
        try:
            progetto.versione(c if ID == "A_ADATTATA3" else ad, ID, 60, "Palatino", metadati=meta)
            raise SystemExit(f"{ID} nella cartella sbagliata")
        except ValueError:
            pass
    progetto.versione(c, "A_TEMPO", 40, "Palatino", metadati={"tipo": "ridotta"})  # sottoinsieme: resta con l'ordinaria
    assert cartelle.verifica(c) == [], cartelle.verifica(c)
    (c / "calcoli/nota_dsa.json").write_text("{}", encoding="utf-8")
    (c / "calcoli/dati.json").write_text(json.dumps({"nota": "studente con diagnosi di dislessia"}), encoding="utf-8")
    errori = " ".join(cartelle.verifica(c))
    assert "nota_dsa.json: il nome rivela" in errori and "dati.json: il contenuto cita" in errori, errori
    # statistiche con meno di n_min alunni: solo avviso nel report
    ris = c / "statistiche/A"
    ris.mkdir(parents=True)
    (ris / "statistiche_classe.csv").write_text("Misura,Valore\nStudenti,8\nMedia %,61\nMediana %,60\nDeviazione standard %,10\n", encoding="utf-8")
    statistiche.report_unita(c, f"{c.name}/A", ris)
    r = (ris / "report_classe.md").read_text(encoding="utf-8")
    assert "REGOLA-PRI-02" in r and "Indicatori" not in r, r
    (ris / "statistiche_classe.csv").write_text("Misura,Valore\nStudenti,20\nMedia %,61\nMediana %,60\nDeviazione standard %,10\n", encoding="utf-8")
    statistiche.report_unita(c, f"{c.name}/A", ris)
    assert "REGOLA-PRI-02" not in (ris / "report_classe.md").read_text(encoding="utf-8")
    (c / "calcoli/en.json").write_text(json.dumps({"student": "dyslexia profile"}), encoding="utf-8")
    (c / "calcoli/chiave.json").write_text(json.dumps({"dsa": 1}), encoding="utf-8")
    errori = " ".join(cartelle.verifica(c))
    assert "en.json: il contenuto" in errori and "chiave.json: il contenuto" in errori, errori
    # sotto soglia: nessun aggregato nel report
    (ris / "statistiche_classe.csv").write_text("Misura,Valore\nStudenti,8\nMedia %,61\nMediana %,60\nDeviazione standard %,10\n", encoding="utf-8")
    statistiche.report_unita(c, f"{c.name}/A", ris)
    assert "61" not in (ris / "report_classe.md").read_text(encoding="utf-8")
print("ok")
