# Glossario

Un termine, un significato. Nei riferimenti, nelle guide, nei documenti generati e nei messaggi degli script usa solo i termini canonici. `python3 scripts/glossario.py` segnala i sinonimi vietati (exit 1) ed è eseguito da `test_glossario.py`.

## Termini canonici

| Termine | Significato | Da non usare |
|---|---|---|
| **esercizio** | Parte numerata della prova (1, 2, 3…). | problema, quesito, item |
| **punto** | Sotto-parte di un esercizio (a, b, c). | richiesta, quesito, item, sottopunto |
| **domanda** | Unità di un quiz a scelta multipla. | item, quesito |
| **punti** (punteggio) | Peso in punti di un esercizio, di un punto o di una evidenza. | — |
| **livello cognitivo** | 1, 2, 3 di esercizi, punti ed evidenze (con A di accesso): vedi [criteri](criteri_livelli.md#livelli-cognitivi-di-esercizi-e-punti). | difficoltà, livello di difficoltà |
| **difficoltà di calcolo** | 0–4 del calcolo risolutivo ([criteri](criteri_disciplinari.md)). | livello |
| **difficoltà misurata** | Nei quiz e nelle statistiche: 1 − quota di risposte corrette. | difficoltà attesa |
| **versione** | Ogni testo della prova, con un ID (`A`, `B`, `ASS`, `REC1_GON_FORMULE`…). Si qualifica con un aggettivo. | fila, variante (nelle prove) |
| **versione di base** | Versione da cui altre dipendono (campo `base` di `progetto.json`, opzione `--base`). | standard, originale |
| **versione parallela** | Versione equivalente per chi sostiene la prova nella stessa data (A/B). | fila B, variante ordinaria |
| **versione per assenti** | Prova nuova per chi era assente, stessi obiettivi, problemi e decisioni diversi. | variante assenti |
| **versione ridotta** | Stessa prova con meno punti e tempi più brevi. | derivata |
| **versione adattata** | Prova con supporti concordati per BES/DSA, stessa difficoltà concettuale. | derivata, semplificata |
| **variante** | Solo nei quiz: copia con ordine casuale e codice di 4 caratteri. | versione (nei quiz) |
| **studente soglia** | Studente che raggiunge il livello minimo atteso. | studente base |

## Ammesse

«standard» solo nel senso statistico (deviazione standard, errore standard di misura) o comune («path utente standard»). «richiesta» solo in «su richiesta» e simili («richiesta del docente»).
