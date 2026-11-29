"""Quiz di 6 pagine A4 (30 domande lunghe): `quiz.py genera` produce il fascicolo A3 e quiz_stampa.pdf."""
import subprocess, sys, shutil
from pathlib import Path
from openpyxl import Workbook

QUI = Path(__file__).parent
wb = Workbook(); wb.remove(wb.active)
for i in range(30):
    ws = wb.create_sheet(f"q{i + 1}")
    ws.append(["Testo della domanda", "Risposta corretta", "Alternativa 1", "Alternativa 2", "Alternativa 3"])
    ws.append([f"Un corpo si muove di moto rettilineo uniforme con velocità $v={i + 2}$ m/s. " + "Calcola la distanza percorsa dopo il tempo indicato, tenendo conto del sistema di riferimento scelto e dell'istante iniziale. " * 3,
               f"${(i + 2) * 3}$ m", f"${(i + 2) * 2}$ m", f"${(i + 2) * 5}$ m", f"${i + 5}$ m"])
wb.save(QUI / "domande.xlsx")
shutil.rmtree(QUI / "quiz_out", ignore_errors=True)
subprocess.run([sys.executable, QUI.parents[2] / "verifiche-mat-fis/scripts/quiz.py", "genera", QUI / "domande.xlsx", "--varianti", "2", "--out", QUI / "quiz_out"], check=True)
