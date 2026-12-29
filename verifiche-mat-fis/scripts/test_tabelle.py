"""Check di tabelle.py (ODS) e della migrazione dai vecchi XLSX: python scripts/test_tabelle.py"""
import io, json, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cartelle
import registro_evidenze
import tabelle
from openpyxl import Workbook

with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    # andata e ritorno: tipi, formule come testo, a capo, spazi, unite, caratteri di controllo rifiutati
    lb = tabelle.Libro()
    f = lb.crea("A", stile="scuro", unite={"B1:E1"}, blocca=(1, 0))
    f.append(["ID", "d", None, None, None, "x"])
    f.append(["E01", "=1+2\nriga  due", 42, 3.5, True, ""])
    f.append([])
    f.append(["z", None, None, None, None, "fine"])
    lb.crea("B").append(["solo"])
    lb.salva(t / "a.ods")
    r = tabelle.apri(t / "a.ods")
    assert r.nomi == ["A", "B"] and r["A"].unite == {"B1:E1"} and not r["A"].formule
    assert r["A"].righe == [["ID", "d", None, None, None, "x"], ["E01", "=1+2\nriga  due", 42, 3.5, True], [], ["z", None, None, None, None, "fine"]], r["A"].righe
    assert tabelle.apri(io.BytesIO((t / "a.ods").read_bytes())).nomi == ["A", "B"]
    try:
        tabelle.Libro([tabelle.Foglio("X", [["a\x01"]])]).salva(t / "x.ods")
        raise AssertionError("carattere di controllo accettato")
    except ValueError:
        pass
    # lettura di un vecchio XLSX (formule segnalate) e fallback .ods -> .xlsx
    wb = Workbook(); ws = wb.active; ws.append(["a", "b"]); ws.append([1, "=A2+1"]); wb.save(t / "v.xlsx")
    v = tabelle.apri(t / "v.ods")
    assert v.attivo.righe[0] == ["a", "b"] and v.attivo.formule == {(2, 2)}
    try:
        tabelle.apri(t / "inesistente.ods")
        raise AssertionError
    except (ValueError, FileNotFoundError):
        pass

    # migrazione di una cartella con registro e altri fogli in XLSX
    c = cartelle.nuova(t, "migra", "prova")
    ev = lambda i, mx, liv: {"ID evidenza": f"E{i:02d}", "Esercizio": 1, "Punto/gruppo": "x", "Indicatore": "SVI", "Sigla argomento": "retta_analitica",
                             "Max": mx, "Descrizione evidenza": "d", "Nome completo argomento": "Retta", "Livello": liv, "Minimo": "sì"}
    rows = [ev(1, 200, "1A"), ev(2, 250, "2A"), ev(3, 400, "2"), ev(4, 50, "3A"), ev(5, 100, "3")]
    rows[2]["Note utente"] = "nota"
    (c / "registri/evidenze_A.json").write_text(json.dumps(rows))
    registro_evidenze.write(c / "registri/evidenze_A.json", c / "registri/registro_A.ods", "medio")
    ods = c / "registri/registro_A.ods"
    # bordo chiaro solo sull'ultima riga di ogni esercizio, celle unite comprese
    due = registro_evidenze._foglio(["ID evidenza", "Esercizio", "Max", "% esercizio", "% verifica", "Descrizione evidenza", None, None, None],
                                    [["E01", 1, 1, 1, 1, "d"], ["E02", 1, 1, 1, 1, "d"], ["E03", 2, 1, 1, 1, "d"], ["E04", "Intero elaborato", 1, 1, 1, "d"]])
    assert due.separatori == {3, 4, 5}, due.separatori
    tabelle.Libro([due]).salva(t / "s.ods")
    from zipfile import ZipFile
    assert b"#5A5A5A" in ZipFile(t / "s.ods").read("content.xml")
    layout = tabelle.apri(ods).attivo
    registro_evidenze._save(registro_evidenze.validate(rows, nomi=cartelle.nomi_file(ods)), c / "registri/registro_B.ods")
    # vecchio registro senza celle unite: non si scrive più, si legge ancora
    piatto, colonne = tabelle.Libro(), [i for i, h in enumerate(layout.righe[0]) if h]
    piatto.crea("Registro", [[r[i] if i < len(r) else None for i in colonne] for r in layout.righe])
    piatto.salva(t / "piatto.ods")
    assert registro_evidenze.read(t / "piatto.ods") == registro_evidenze.read(ods)
    # il vecchio registro XLSX: stesso foglio scritto da openpyxl
    x = Workbook(); xs = x.active
    for riga in layout.righe:
        xs.append(riga)
    for u in layout.unite:
        xs.merge_cells(u)
    x.save(c / "registri/registro_C.xlsx")
    ods.unlink(); (c / "registri/registro_B.ods").unlink()
    (c / "controlli").joinpath("storico.xlsx").write_bytes((t / "v.xlsx").read_bytes())
    assert registro_evidenze.read(c / "registri/registro_C.xlsx")  # ancora leggibile
    mosse = cartelle.migra_ods(c)
    assert len(mosse) == 2 and (c / "registri/registro_C.xlsx").exists(), mosse  # solo elenco
    cartelle.migra_ods(c, applica=True)
    assert (c / "registri/registro_C.ods").is_file() and (c / "registri/registro_C_DEPRECATO.xlsx").is_file()
    assert (c / "controlli/storico.ods").is_file() and (c / "controlli/storico_DEPRECATO.xlsx").is_file()
    nuovo = registro_evidenze.read(c / "registri/registro_C.ods")
    assert [r["Note utente"] for r in nuovo] == ["", "", "nota", "", ""] and sum(r["Max"] for r in nuovo) == 1000
    assert not [e for e in cartelle.verifica(c) if "DEPRECATO" in e or ".ods" in e], cartelle.verifica(c)
    assert cartelle.migra_ods(c) == []  # niente da fare una seconda volta

# migrazione dei campi del glossario: standard -> base, richieste -> punti
with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(Path(t), "glossario", "prova")
    (c / "progetto.json").write_text(json.dumps({"versioni": {"A": {}, "B": {"standard": "A", "approvazioni": {"scaletta": {"standard": "x"}}}}}))
    (c / "registri/copertura_B.json").write_text(json.dumps({"richieste": [], "passaggi": []}))
    assert len(cartelle.migra_glossario(c)) == 2 and '"standard"' in (c / "progetto.json").read_text()
    cartelle.migra_glossario(c, applica=True)
    assert '"standard"' not in (c / "progetto.json").read_text() and json.loads((c / "registri/copertura_B.json").read_text()) == {"punti": [], "passaggi": []}
    assert not cartelle.migra_glossario(c)
# migrazione delle approvazioni da progetto.json ad approvazioni.json
with tempfile.TemporaryDirectory() as t:
    c = cartelle.nuova(Path(t), "appr", "prova")
    (c / "progetto.json").write_text(json.dumps({"schema": 2, "tipo": "prova", "origine": "generata", "versioni": {"A": {"approvazioni": {"scaletta": {"revisione": {"sha256": "x"}}}}}}))
    assert cartelle.migra_approvazioni(c) == [("A", "scaletta")] and not (c / "approvazioni.json").exists()
    cartelle.migra_approvazioni(c, applica=True)
    voce = json.loads((c / "approvazioni.json").read_text())["A"]["scaletta"]
    assert voce["revisione"] == {"sha256": "x"} and voce["esito"] == "approvato" and "approvazioni" not in (c / "progetto.json").read_text()
    assert not cartelle.migra_approvazioni(c)
print("ok")
