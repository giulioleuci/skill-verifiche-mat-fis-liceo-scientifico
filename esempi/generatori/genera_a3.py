"""Quiz di 6 pagine A4 (30 domande lunghe): `quiz.py genera` produce il fascicolo A3 e stampa/quiz_stampa.pdf."""
import sys
from pathlib import Path

from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import approva_domande, prepara, script, verifica  # noqa: E402

d = prepara("10_QUIZ_A3_FASCICOLO", "quiz", pulisci=("domande", "varianti", "stampa", "correzioni"))
wb = Workbook(); wb.remove(wb.active)
for i in range(30):
    ws = wb.create_sheet(f"q{i + 1}")
    ws.append(["Testo della domanda", "Risposta corretta", "Alternativa 1", "Alternativa 2", "Alternativa 3"])
    ws.append([f"Un corpo si muove di moto rettilineo uniforme con velocità $v={i + 2}$ m/s. " + "Calcola la distanza percorsa dopo 3 secondi, tenendo conto del sistema di riferimento scelto e dell'istante iniziale. " * 3,
               f"${(i + 2) * 3}$ m", f"${(i + 2) * 2}$ m", f"${(i + 2) * 5}$ m", f"${i + 3}$ m"])
wb.save(d / "domande/domande.xlsx")
approva_domande(d)
script("quiz.py", "genera", d, "--varianti", "2")
verifica(d)
