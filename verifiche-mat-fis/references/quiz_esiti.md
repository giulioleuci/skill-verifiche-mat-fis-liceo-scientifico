# Esiti dei quiz

Applica la [tabella privacy](cartelle.md#5-privacy) prima di aprire file.

Con ODS compilato procedi direttamente. Con scansioni attendi prima la [revisione locale del docente](quiz_scansioni.md).

## 5. Correzione e statistiche

Il docente compila `correzioni/risposte_studenti.ods`. Per le scansioni usa `--risposte NN_NOME/correzioni/risposte_scansioni.ods --revisione-confermata` dopo la revisione. Entrambi i file contengono `ID` (anonimo, deciso dal docente), `Nome` (facoltativa), `Codice` (quello sul foglio) e una colonna per domanda (1, 2, ...) con la lettera segnata. Cella vuota = non data; `*` = annullata (non data, punti `--annullata`); più lettere valide (`AB`, due cerchi anneriti) valgono `*`. Poi:

```
python scripts/quiz.py correggi NN_NOME [--risposte file.ods] [--revisione-confermata] [--soglia 0.58]
```

Produce in `correzioni/` `quiz_risultati.ods` (con i nomi) e in `statistiche/` `statistiche.md` e `statistiche_{classe,domande,distrattori,indicatori,distribuzione}.csv` ([statistiche](statistiche.md): affidabilità KR-20, errore standard di misura, segnalazioni «rivedere»). In `quiz_risultati.ods`:

- `Studenti`: ID e nome (se presenti), codice, corrette, non date, errate, punteggio, massimo, %, sufficienza, z-score, percentile e stanine (1-9) calcolati sulla percentuale, totale su 1000 e **voto in decimi** (`conversione_voto.voto`, passo 0,25, minimo 2); con gli indicatori anche un punteggio per indicatore;
- `Domande`: esiti, % corrette/errate/non date, difficoltà (1 − % corrette), discriminazione (gruppo alto e basso al 27%) e nota «rivedere» se negativa;
- `Distrattori`: per ogni versione di domanda (foglio e riga del foglio) quante volte è stata scelta ciascuna alternativa e la non data; segnala i distrattori mai scelti (poco plausibili) e quelli più scelti della risposta corretta (possibile ambiguità o chiave da controllare). Le alternative sono identificate per testo, letto da `quiz_chiavi.json` che le salva già nell'ordine stampato in ogni variante: non serve una mappa separata. Alternative con testo identico nella stessa riga sono unificate; con gli indicatori c'è anche una colonna `Indicatore`;
- `Classe` (con gli indicatori anche la media per indicatore e del totale): media, mediana, deviazione versione di base, quartili, minimo, massimo, % sufficienti e distribuzione dei punteggi per fascia (senza grafici: l'ODS non li contiene).

Lo script si ferma se un ID è duplicato o un codice è sconosciuto, e avvisa se una lettera non esiste tra le alternative (contata errata). Con meno di 2 studenti la discriminazione non è calcolata; con classi piccole (meno di 20-30 studenti) discriminazione e «mai scelto» sono poco affidabili. Non rigenerare le varianti dopo aver stampato i quiz: il file delle chiavi va conservato.

Quiz già corretti con altri strumenti: `importa-punteggi` ([statistiche](statistiche.md#2-importa-punteggi)). Le domande si scrivono con `quiz-domande` ([quiz_domande](quiz_domande.md)).

## 6. Verifica

`python scripts/test_quiz.py` esegue generazione, compilazione PDF e correzione su dati di prova e controlla i punteggi.
