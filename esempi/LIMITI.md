# Limiti noti degli esempi

- **OpenDyslexic**: il font non è installato in questo ambiente. `radice/01_VERIFICA_RETTE/prove/prova_A_DSA.tex` è consegnato solo come sorgente (XeLaTeX o LuaLaTeX con `fontspec`, solo il testo; formule in Palatino). Comando effettivo: `xelatex prova_A_DSA.tex` due volte, dopo aver installato il font. Nessun PDF è dichiarato compilato.
- **Scansioni e scrittura a mano**: sono simulate (font corsivo, disturbi, rotazioni, ombre, foto con prospettiva). Servono a esercitare i flussi di lettura e correzione, non a misurare l'accuratezza su grafie reali.
- **Alunni fittizi**: tutti i nomi sono inventati; nessun dato reale entra nel repository.
- **Punteggi del docente** (`generatori/elaborati.py`, chiave `pct`): simulano il file che compila il docente, mai l'agente, e servono solo a esercitare `importa-punteggi`; sono scelti per mostrare errori, errore trascinato, parti in bianco e cancellature, non sono una taratura didattica. Le schede di `correggi` non contengono punteggi né voti.
