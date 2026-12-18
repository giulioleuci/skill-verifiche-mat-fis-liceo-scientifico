# Limiti noti degli esempi

- **OpenDyslexic**. [La prova adattata](radice/01_VERIFICA_RETTE/prove/prova_A_DSA.pdf) incorpora il font per il testo. Le formule usano New PX. Per rigenerarla servono XeLaTeX, fontconfig e OpenDyslexic (su Ubuntu, pacchetto `fonts-opendyslexic`). Se manca un requisito il generatore avvisa e salta il PDF adattato. Per compilarlo dalla radice usa `python3 verifiche-mat-fis/scripts/compila.py prova esempi/radice/01_VERIFICA_RETTE A_DSA --motore xelatex`.
- **Scansioni e scrittura a mano**: sono simulate (font corsivo, disturbi, rotazioni, ombre, foto con prospettiva). Servono a esercitare i flussi di lettura e correzione, non a misurare l'accuratezza su grafie reali.
- **Alunni fittizi**: tutti i nomi sono inventati; nessun dato reale entra nel repository.
- **Punteggi del docente** (`generatori/elaborati.py`, chiave `pct`): simulano il file che compila il docente, mai l'agente, e servono solo a esercitare `importa-punteggi`; sono scelti per mostrare errori, errore trascinato, parti in bianco e cancellature, non sono una taratura didattica. Le schede di `correggi` non contengono punteggi né voti.
