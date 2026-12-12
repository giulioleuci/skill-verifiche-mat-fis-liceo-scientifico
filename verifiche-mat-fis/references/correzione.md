# Correzione di elaborati scansionati: feedback senza punteggi

Procedura per `correggi`: l'agente legge gli elaborati degli alunni (scansioni o foto) con il **registro evidenze approvato** come riferimento di ciò che era atteso e produce una scheda di feedback per alunno. Per i quiz vale `correggi-quiz` ([quiz](quiz.md#4-lettura-dei-fogli-risposte-scansionati-facoltativa)). Leggi questo file e [correttore §5](correttore.md#5-valutazione-ed-errori) per errore trascinato e alternative.

## 0. Divieto: nessun punteggio, nessun voto

Per il DM MIM 215/2026 l'agente **non assegna mai** punteggi, percentuali, livelli, voti, giudizi sintetici («sufficiente», «ottimo»), graduatorie o confronti tra alunni, né li stima, li anticipa o li lascia intuire (nemmeno come «quasi tutto giusto» riferito a una quota, o «voto probabile» in chat, nelle note o nei file). Vale per ogni versione, anche adattata, e anche se il docente lo chiede: rispondi che punteggi e voti li decide il docente e indica il percorso del §7. L'agente **non compila né modifica** i file di punteggi.

Può invece: dire che cosa l'alunno ha fatto bene e che cosa ha sbagliato, indicare punti di forza e punti deboli, segnalare dove lavorare e con quali strategie. Descrivi i fatti (formula giusta, segno sbagliato nel passaggio 2, caso non discusso), senza quantificare.

## 1. Cartelle e privacy

Il docente sceglie la cartella `NN_NOME` della prova ([cartelle](cartelle.md#2-percorso-non-quiz-tipo-prova)). Per ogni versione `<V>` (la fila è la versione):

```
registri/registro_<V>.xlsx   approvato, invariato (riferimento delle azioni attese)
consegne/<V>/                S01.pdf, oppure sottocartella S01/ con foto, oppure S01_1.jpg… (nomi oscurati dal docente)
correzioni/<V>/              qui scrivi: correzioni.json (argomento, classe, data), feedback.json, schede/, fascicolo/, note_correzione.md
```

- Scrivi solo in `correzioni/<V>/`. Non modificare, spostare o cancellare altri file; non cancellare nulla senza richiesta esplicita.
- L'alunno è identificato dal codice nel nome del file o della sottocartella (`S01`), che diventa il nome della scheda.
- **Privacy (DM MIM 215/2026)**: leggendo le scansioni a vista, l'agente le riceve come prompt. **Prima di lanciare `correggi` il docente oscura a mano i nomi** dalle scansioni (intestazione e ogni altro punto) e rinomina i file con un codice; la tabella codice → alunno resta solo a lui, fuori dalla cartella della prova. Se nella scansione, in un nome di file o in chat compare un nome, fermati senza trascriverlo e chiedi di oscurarlo. Il docente riassocia i nomi in locale a correzione finita. Nomi e schede non entrano mai nel repository, nei log, negli esempi o nei test (alunni fittizi). Regole complete: [cartelle §5](cartelle.md#5-privacy).

## 2. Controllo iniziale

1. Verifica che il registro della versione esista e sia approvato ([progetto](progetto.md)). Se manca, prima `correttore` con testo e soluzioni: serve per sapere che cosa era atteso, non per assegnare punti.
2. Conferma con il docente che i nomi siano oscurati. Elenca i codici trovati, le pagine di ciascuno, file vuoti, nomi di file non standard e formati illeggibili.
3. Più versioni: assegna ogni codice alla sua, in ordine, con la lettera iniziale del file (`A_S01.pdf`), l'intestazione del compito, i dati numerici usati nelle risposte confrontati con i testi. Con indizi mancanti o in contrasto non indovinare: chiedi al docente e annota il caso. Mostra il conteggio per versione e attendi conferma.

## 3. Lettura delle scansioni

- PDF: rasterizza con `pdftoppm -r 150` e guarda le pagine. HEIC: converti in JPG con `pillow-heif` applicando `ImageOps.exif_transpose`.
- Ruota le immagini ruotate o capovolte; ritaglia e ingrandisci le righe piccole; non aumentare il contrasto se peggiora la lettura.
- Le parti cancellate dall'alunno non si commentano; segui asterischi e rimandi nel resto del foglio.
- Parti illeggibili: dillo, non inventare il contenuto.

## 4. Analisi qualitativa

Per ogni esercizio confronta l'elaborato con le evidenze del registro (azioni attese, soluzioni, controlli richiesti) e con gli script conservati accanto alla prova. Annota, senza cifre:

- **Corretto**: che cosa è giusto, con la formula o il valore;
- **Errori e mancanze**: dove e perché sbaglia, con la formula o il valore giusto; parti non svolte («non svolto»); controlli richiesti omessi;
- **Casi da decidere al docente** (solo nelle note, §6): errore trascinato nei passaggi successivi coerenti, metodo alternativo valido, risultato giusto con passaggi sbagliati, cancellature, risposte identiche o quasi tra alunni. Descrivili e basta: la loro incidenza sul punteggio è del docente.

Sintetizza poi, per alunno: **punti di forza** (abilità o argomenti in cui è solido), **punti deboli** (errori ricorrenti, argomenti o abilità fragili) e **come migliorare**: per ogni debolezza una strategia concreta e fattibile (esercizio tipo da rifare, controllo da inserire come verifica del dominio o delle unità, ripasso di un argomento preciso, metodo di controllo con un secondo procedimento). Stessa severità descrittiva su errori uguali, anche tra versioni. Con prove adattate usa il registro adattato e non rilevare come mancanza le misure dispensative.

## 5. Taratura sul primo alunno

1. Produci la scheda di **un solo alunno** (il primo per codice, salvo indicazione diversa; uno per versione se sono più di una).
2. Mostra la scheda e fermati: il docente conferma tono, livello di dettaglio e formato.
3. Solo dopo prepara le altre con gli stessi criteri. Non fermarti a ogni alunno: raccogli i dubbi nelle note.

## 6. Scheda PDF dell'alunno

Scrivi una sola volta i contenuti in `correzioni/<V>/feedback.json`, oggetto indicizzato da codice anonimo (`S01`, `S02`…). Ogni voce contiene:

- `schede`, oggetto per esercizio con due liste di stringhe nell'ordine «Corretto», «Errori e mancanze».
- `forza` e `deboli`, liste di stringhe.
- `migliora`, lista di coppie [area, strategia concreta].

Usa frammenti LaTeX nei testi, con formule e unità quando chiariscono l'errore. Usa testo semplice per area, argomento, classe e data. Escludi punteggi, percentuali, voti, livelli, indicatori e ID evidenza. Rivedi la prosa prima della composizione.

In `correzioni/<V>/correzioni.json` registra `argomento`, `classe` e `data`. Per la taratura, compila il campione con `python scripts/fascicolo.py NN_NOME V --scheda S01`, mostra il PDF e attendi la conferma (§5). Poi completa il feedback e lancia:

```sh
python scripts/fascicolo.py NN_NOME V --genera-schede
```

Lo script usa il [template](../assets/scheda_alunno_template.tex) con ✓ verde e ✗ rosso, compila due volte e richiede una pagina A4 per scheda. Se segnala una scheda troppo lunga, accorcia le frasi conservando le osservazioni e riprova. Controlla l'anteprima e il testo estratto. I PDF sono in `schede/<codice>.pdf` e, in ordine di codice con piè di pagina, in `fascicolo/Schede_complete.pdf` e `fascicolo/Schede_complete_fronteretro.pdf` (ogni scheda inizia sul fronte). Richiede `pdflatex`, `pdfpages` e `pdfinfo`. Il comando senza opzioni unisce PDF già disponibili.

## 7. Note e resoconto

In `correzioni/<V>/note_correzione.md` annota: esercizi non trovati (foglio mancante), asterischi senza seguito, parti illeggibili, i casi da decidere del §4, **risposte identiche o quasi tra alunni diversi** (chi e quali esercizi). Niente cifre.

In chat basta: schede prodotte, casi da controllare, punti deboli ricorrenti della classe (a parole). Nessun voto, nessuna media, nessun elenco dei passaggi.

**Punteggi e voti, solo del docente.** Il docente assegna le percentuali con il correttore (leggendo le schede e le note come appoggio) e le scrive in un file Excel: copia del registro approvato con una colonna per alunno ([statistiche §2](statistiche.md#2-importa-punteggi)). Il calcolo dei totali, del voto in decimi (`correzione.voto`) e delle statistiche è di software deterministico: `python scripts/importa.py prova NN_NOME V consegne/V/punteggi.xlsx`. L'agente lancia il comando soltanto su richiesta del docente, non apre il file dei punteggi e non lo compila.

## 8. Aggiornamenti

Per pagine mancanti o correzioni, aggiorna la voce del codice in `feedback.json`, ricompila con `--scheda CODICE`, rigenera il fascicolo e aggiorna le note.
