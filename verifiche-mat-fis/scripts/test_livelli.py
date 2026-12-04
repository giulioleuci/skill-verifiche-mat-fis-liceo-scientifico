"""Check di registro_xlsx.py sui livelli: python scripts/test_livelli.py"""
import json, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cartelle

R = Path(__file__).with_name("registro_xlsx.py")
run = lambda *a: subprocess.run([sys.executable, str(R), *a], capture_output=True, text=True)

def ev(i, es, mx, liv):
    return {"ID evidenza": f"E{i:02d}", "Esercizio": es, "Punto/gruppo": "intero", "Indicatore": "SVI",
            "Sigla argomento": "retta_analitica", "Max": mx, "Descrizione evidenza": "d", "Nome completo argomento": "Retta", "Livello": liv}

# classe medio: L1 200, L2 650 (di cui 2A 250 = 38%), L3 150
base = [ev(1, 1, 200, "1"), ev(2, 1, 250, "2A"), ev(3, 1, 400, "2"), ev(4, 2, 150, "3")]
with tempfile.TemporaryDirectory() as d:
    d = cartelle.nuova(d, "livelli", "prova")
    def scrivi(nome, rows):
        (d / f"registri/evidenze_{nome}.json").write_text(json.dumps(rows))
    def prova(nome, rows, classe="medio", *extra):
        scrivi(nome.upper(), rows)
        return run("write", str(d), nome.upper(), "--classe", classe, *extra)
    # esercizio 2 solo L3: manca 1/2A
    assert "esercizio 2" in prova("e", base).stderr
    ok = base[:3] + [ev(4, 2, 100, "3"), ev(5, 2, 50, "1")]
    r = prova("ok", ok); assert r.returncode == 0, r.stderr
    c = run("check", str(d), "OK", "--classe", "medio"); assert c.returncode == 0 and "L1=25%" in c.stdout, c
    # L1 oltre 25%
    assert "L1 deve valere" in prova("l1", [ev(1, 1, 300, "1"), ev(2, 1, 250, "2A"), ev(3, 2, 350, "2"), ev(4, 2, 100, "3")]).stderr
    # accessi < 30% di L2: 100 su 650
    assert "accesso" in prova("acc", [ev(1, 1, 200, "1"), ev(2, 1, 100, "2A"), ev(3, 1, 550, "2"), ev(4, 2, 150, "3")]).stderr
    # griglie d'esame: massimi per indicatore fissi (fisica 250/300/250/200)
    def es(i, ind, mx, liv):
        return {**ev(i, 1, mx, liv), "Indicatore": ind}
    fis = [es(1, "ANA", 250, "1"), es(2, "SVI", 300, "2A"), es(3, "DAT", 250, "2"), es(4, "ARG", 200, "3")]
    r = prova("f", fis, "medio", "--griglia", "fisica"); assert r.returncode == 0, r.stderr
    assert run("check", str(d), "F", "--classe", "medio").returncode == 0  # rilevata da DAT
    bad = [es(1, "ANA", 300, "1"), es(2, "SVI", 250, "2A"), es(3, "DAT", 250, "2"), es(4, "ARG", 200, "3")]
    assert "ANA deve sommare 250" in prova("b", bad, "medio", "--griglia", "mista").stderr
    assert "ammessi" in prova("g", fis, "medio", "--griglia", "matematica").stderr
    assert cartelle.verifica(d) == [] or all("non registrata" in e for e in cartelle.verifica(d))  # nomi registro_<ID>.xlsx secondo lo schema
print("ok")
