# Glossario

Un termine, un significato. Nei riferimenti, nelle guide, nei documenti generati e nei messaggi degli script usa solo i termini canonici. `python3 scripts/glossario.py` segnala i sinonimi vietati (exit 1); lo esegue `test_glossario.py`. Nomi di file, colonne, opzioni e chiavi JSON restano com'erano, fra backtick.

## Termini canonici

| Termine | Significato | Da non usare |
|---|---|---|
| **esercizio** | Parte numerata della prova (1, 2, 3…). | problema, quesito, item |
| **punto** | Sotto-parte di un esercizio (a, b, c). | richiesta, quesito, item, sottopunto |
| **domanda** | Unità di un quiz a scelta multipla. | item, quesito |
| **punteggio** | Peso in punti di un esercizio, di un punto o di un'evidenza («N punti» è l'unità). | — |
| **livello cognitivo** | 1, 2, 3 di esercizi, punti ed evidenze (con A di accesso): [criteri](criteri_livelli.md#livelli-cognitivi-di-esercizi-e-punti). | difficoltà, livello di difficoltà |
| **livello della classe** | Basso, medio o alto; si chiede sempre al docente. | livello (da solo) |
| **fascia** | Livello di un indicatore nella griglia di valutazione. | livello (da solo) |
| **verifica** | Valutazione di una classe; le sue versioni (A/B, per assenti, ridotte, adattate, recuperi) ne sono la stessa verifica. Nome fisso nei comandi (`nuova-verifica`). | — |
| **difficoltà di calcolo** | 0–4 del calcolo risolutivo ([criteri](criteri_disciplinari.md)). | livello |
| **difficoltà misurata** | Nei quiz e nelle statistiche: 1 − quota di risposte corrette. | difficoltà attesa |
| **registro** | Registro delle evidenze (ODS) di una versione. | — |
| **registro online** | Registro elettronico della scuola e suo CSV anonimo. | registro (da solo) |
| **studente** | Chi sostiene la prova; nei file solo codici (`S01`…). | alunno, allievo |
| **studente soglia** | Studente che raggiunge il livello minimo atteso. | studente base |
| **obiettivo minimo** | Argomento con «sì» nella colonna Minimo della scheda; evidenza «Minimo». | obiettivo base, essenziale |
| **versione** | Ogni testo della prova, con un ID (`A`, `B`, `ASS`, `REC1_GON_FORMULE`…). Si qualifica con un aggettivo. | fila, variante (nelle prove) |
| **versione di base** | Versione da cui altre dipendono (campo `base` di `progetto.json`, opzione `--base`). | standard, originale |
| **versione parallela** | Equivalente, per chi sostiene la prova nella stessa data (A/B). | fila B, variante ordinaria |
| **versione per assenti** | Prova nuova per chi era assente: stessi obiettivi, problemi e decisioni diversi. | prova per assenti, variante assenti |
| **versione ridotta** | Stessa prova con meno punti e tempi più brevi. | derivata |
| **versione adattata** | Prova con supporti concordati per BES/DSA, stessa difficoltà concettuale. | derivata, semplificata |
| **variante** | Solo nei quiz: copia con ordine casuale e codice di 4 caratteri. | versione (nei quiz) |

## Ammesse

«standard» solo nel senso statistico (deviazione standard, errore standard di misura) o comune («path utente standard»). «richiesta» solo in «su richiesta» e simili («richiesta del docente»).
