# Flussi di lavoro

Percorsi completi che combinano più [comandi](comandi.md), con i punti in cui serve la tua approvazione. La preparazione di una prova ha tre esempi funzionanti in [`esempi/`](../esempi/README.md); gli altri flussi sono descritti qui. Nei comandi di shell `scripts/` è il percorso della skill e `NN_NOME` la cartella della prova.

Legenda: **▶ Tu** = decisione o conferma del docente; **⚙ Skill** = lavoro dell'assistente o di uno script.

| Flusso | Quando |
|---|---|
| [A. Verifica scritta con correttore](#a-verifica-scritta-con-correttore) | Nuova prova di matematica, fisica o laboratorio |
| [B. Versioni, assenti e prove adattate](#b-versioni-assenti-e-prove-adattate) | Versione B, recupero assenti, tempo ridotto, BES/DSA |
| [C. Recupero di classe](#c-recupero-di-classe) | Prova mirata con griglia NR/PR/R |
| [D. Quiz a scelta multipla](#d-quiz-a-scelta-multipla) | Domande, varianti, correzione, statistiche |
| [E. Feedback sugli elaborati e punteggi](#e-feedback-sugli-elaborati-e-punteggi) | Dopo la prova |
| [F. Chiusura, storico e banca](#f-chiusura-storico-e-banca) | Fine ciclo |
| [G. Registro online e recuperi personalizzati](#g-registro-online-e-recuperi-personalizzati) | Studenti insufficienti |
| [H. Verifica parametrica sulle rette](#h-verifica-parametrica-sulle-rette) | Verifica breve di 3ª, generazione locale |

---

## A. Verifica scritta con correttore

Esempi: `esempi/radice/01_CINEMATICA_2D` (fisica), `02_ESAME_MISTA_MAT` (griglia d'esame mista), `03_LABORATORIO_PENDOLO` (laboratorio).

1. **▶ Tu** Chiedi: «nuova-verifica di matematica per la 3ª, disequazioni e sistemi, 100 minuti».
2. **⚙ Skill** Crea la cartella (`cartelle.py nuova VERIFICA_RETTE --tipo prova`), registra la versione (`progetto.py versione NN_NOME A --durata 100 --font Palatino`), crea il brief (`progetto.py brief nuova NN_NOME`).
3. **▶ Tu** Rispondi alle domande pendenti di `progetto.py brief verifica NN_NOME`, raccolte in un turno (`brief imposta` le registra): argomenti svolti, livello della classe, se il registro lo scrive l'agente o lo costruite insieme (`modalita_registro`), struttura, strumenti, griglia in calce (competenze, esame di matematica, fisica o mista, laboratorio, recupero, nessuna), supporti numerati (costanti, formule), risultati intermedi forniti o no.
4. **Skill** Scrive le consegne complete, un livello cognitivo 1/2/3 per esercizio e punto, tempi stimati per attività e margine rispetto alla disponibilità.
5. **▶ Tu** Approvi la scaletta. **⚙ Skill** `progetto.py approva NN_NOME A scaletta --conferma "<parole del docente>"`.
6. **⚙ Skill** Verifica i calcoli (`calcoli/verifica_calcoli.py`, `calcoli.py esegui`), scrive `prove/prova_A.tex`, registra `progetto.py traccia NN_NOME A`, compila (`compila.py prova NN_NOME A`), controlla il PDF e il testo estratto. Consegna il PDF.
7. **▶ Tu** Chiedi `prepara-registro`. Se vuoi, cambia la modalità scelta nel brief (`autonomia` o `intervista`); scegli la granularità (alta di default), l'eventuale COM complessiva e se vuoi i livelli osservabili. Con `intervista` l'agente discute con te le evidenze in chat, esercizio per esercizio, e scrive l'ODS solo dopo la tua conferma ([guida](../verifiche-mat-fis/references/registro_intervista.md)); poi il flusso prosegue come al punto 8.
8. **⚙ Skill** Scrive `registri/evidenze_A.json`, crea `registri/registro_A.ods` (`registro_evidenze.py write … --classe medio`), valida con `check` e mostra i riepiloghi per esercizio, indicatore, sigla e livello.
9. **▶ Tu** Apri il registro, modifichi campi e `Note utente` se vuoi, approvi. **⚙ Skill** rilegge il file, rilancia `check`, `progetto.py approva NN_NOME A registro --classe medio --conferma "<parole del docente>"`.
10. **▶ Tu** Chiedi `genera-correttore` (con `--svolgimento` solo se ti serve).
11. **Skill** Prepara la soluzione e usa `compila.py correttore NN_NOME A --classe medio`. Specifica il livello dichiarato. Con `--svolgimento` produce anche la matrice di copertura.
12. **⚙ Skill** `cartelle.py verifica NN_NOME`. In chat: file prodotti, esiti dei controlli, punti aperti.

Se modifichi il registro dopo la consegna: `genera-correttore`. Per il laboratorio e per le griglie d'esame valgono le regole specifiche di [valutazione.md §5](valutazione.md#5-griglie-desame-e-laboratorio).

## B. Versioni, assenti e prove adattate

1. Completa e approva **prima** la versione di base (scaletta e registro del flusso A).
2. **▶ Tu** Chiedi `versioni` e indica la finalità: assenti, tempo ridotto, entrambe o altro.
3. **Skill** Per gli assenti riprogetta dagli obiettivi. Confronta soluzioni, decisioni e durata per versione. Riserva la variazione numerica alle versioni parallele. Registra `--base A`; assenti, adattate e ridotte non sottoinsieme vanno in una nuova cartella `NN_NOME`, agganciata alla prova con `--base NN_ORIGINE/A`.
4. **▶ Tu** Approvi la scaletta della versione (approvazioni distinte per versione).
5. **⚙ Skill** Registro e correttore della versione come nel flusso A; `progetto.py confronta NN_NOME A B` verifica punti e pesi (con `registri/derivazioni_B.json` per accorpamenti). L'equivalenza didattica la motivi tu: il confronto non la certifica.
6. **Adattate** (solo dopo la versione di base): **▶ Tu** indichi in modo generico i bisogni (meno tempo, lettura, scrittura, calcolo), se servono formulario o mappa, se usare OpenDyslexic. **⚙ Skill** deriva dalla versione di base, conserva argomenti, livelli e profondità, mantiene gli intervalli percentuali per livello e segnala conflitti con gli intervalli dei livelli. L'ID versione è neutro.

OpenDyslexic richiede `xelatex` o `lualatex` e il font installato (`compila.py prova NN_NOME V --motore xelatex`).

## C. Recupero di classe

Con una tabella argomenti × studenti già pronta (simboli ✓ ✗ ◐…, senza nomi, file o incollata in chat) i passi 1–3 si saltano: **⚙ Skill** `recupero.py tabella NN_NOME FILE` forma subito i gruppi.

1. **▶ Tu** Chiedi `recupero`. **⚙ Skill** Elenca le prove e i quiz della radice e ti chiede di quali fare il recupero.
2. **▶ Tu** Scegli una o più prove. **⚙ Skill** Prepara `controlli/gruppi_recupero.ods` con i loro argomenti (`recupero.py nuovo NN_NOME NN_PROVA1,NN_PROVA2`).
3. **▶ Tu** Metti «x» sugli argomenti che ogni codice (`S01`…) deve recuperare e salvi.
4. **⚙ Skill** `recupero.py gruppi NN_NOME`: una versione `REC1_<ARGOMENTI>` per ogni insieme di argomenti, con durata proposta. **▶ Tu** confermi.
5. **⚙ Skill** Isola i passaggi osservabili, scrive la scaletta (una `\linearecupero` per argomento, esiti NR/PR/R). **▶ Tu** approvi; **⚙ Skill** genera e compila `prove/prova_REC<n>_<ARGOMENTI>.*` con titolo e argomenti in `\grigliarecupero`.

Per un recupero diverso per ogni studente insufficiente vedi il [flusso G](#g-registro-online-e-recuperi-personalizzati).

## D. Quiz a scelta multipla

1. **⚙ Skill** `cartelle.py nuova QUIZ_CINEMATICA --tipo quiz`.
2. **▶ Tu** `quiz-domande`: intervista (materia, anno, livello, argomenti, numero di domande e alternative, indicatori e pesi, versioni per domanda, supporti, punteggi). Oppure `banca-domande` per comporre da domande esistenti (`banca.py componi`).
3. **⚙ Skill** Salva `controlli/scaletta_domande.md`. **▶ Tu** Approvi la scaletta.
4. **Skill** Verifica le domande effettive dal file ODS finale con `check` e `anteprima` anche per banca o ODS fornito. Dopo conferma del PDF esegue `domande_foglio.py approva NN_NOME`.
5. **▶ Tu** `quiz`: indichi numero di varianti e punteggi. **⚙ Skill** `quiz.py genera NN_NOME --varianti 4 …`. Consegna `stampa/quiz_stampa.pdf` e `varianti/quiz_chiavi.ods` (solo docente). **Non rigenerare dopo la stampa.**
6. Dopo la prova, con le scansioni:
   - **▶ Tu** Metti i fogli in `consegne/` (PDF anche fronte-retro, o foto che inquadrano i quattro quadrati).
   - **⚙ Skill** `quiz.py leggi NN_NOME`. **▶ Tu** `quiz.py rivedi NN_NOME`: nell'editor confermi le proposte, correggi le letture dubbie, scegli il codice se il QR non si legge.
   - **⚙ Skill** `quiz.py correggi NN_NOME --revisione-confermata --risposte NN_NOME/correzioni/risposte_scansioni.ods`.
   Senza scansioni compili tu `correzioni/risposte_studenti.ods` (ID, Nome facoltativo, Codice, una colonna per domanda; vuoto = non data; `*` = annullata).
7. **⚙ Skill** Produce `quiz_risultati.ods` (con i nomi, solo per te) e `statistiche/` (anonimo). L'assistente lavora solo sulle statistiche. `banca.py aggiungi NN_NOME` accumula le domande con la difficoltà misurata.

Per un quiz già corretto con altri strumenti: cartella `--importata` e `importa.py quiz` ([flusso E](#e-feedback-sugli-elaborati-e-punteggi)).

## E. Feedback sugli elaborati e punteggi

1. **▶ Tu** Scansiona gli elaborati, **oscura i nomi**, rinomina i file con un codice in `consegne/<V>/` (`S01.pdf`, `S02/`…). Conserva la tabella codice → studente fuori dalla cartella.
2. **▶ Tu** Chiedi `correggi`. **⚙ Skill** verifica che il registro sia approvato, elenca i codici e chiede conferma dell'assegnazione alle versioni.
3. **⚙ Skill** Legge le scansioni, confronta con le evidenze e produce la scheda di **un solo** studente (`fascicolo.py NN_NOME A --scheda S01`). **▶ Tu** confermi tono e dettaglio.
4. **⚙ Skill** Scrive `feedback.json` per gli altri, lancia `fascicolo.py NN_NOME A --genera-schede`; schede in `schede/`, fascicolo in `fascicolo/`, casi da decidere in `note_correzione.md`.
5. **▶ Tu** Decidi i punteggi con il correttore, leggendo schede e note come appoggio. Parti da una copia del registro approvato e aggiungi **una colonna per studente** (percentuale 0–100 o punti). Salva in `consegne/<V>/punteggi.ods`. L'assistente non lo apre né lo compila.
6. **▶ Tu** Chiedi `importa-punteggi`. **⚙ Skill** `importa.py prova NN_NOME A consegne/A/punteggi.ods` → `statistiche/A/`: statistiche della classe; `correzioni/A/`, privata: totali e voti in decimi (passo 0,25) per studente.

## F. Chiusura, storico e banca

1. **⚙ Skill** `cartelle.py verifica NN_NOME`.
2. **▶ Tu** `statistiche`: leggi le tabelle (evidenze, indicatori, livelli, argomenti, distrattori) e le segnalazioni «rivedere».
3. **▶ Tu** `chiudi-prova`. **⚙ Skill** `statistiche.py chiudi NN_NOME` aggiorna `_storico/storico.csv` e `storico.ods` e imposta la fase `chiusa`; poi `statistiche.py report NN_NOME` scrive `report_classe.md` (indicatori e argomenti dal più debole; con due o più prove, l'andamento).
4. **⚙ Skill** Propone di rivedere evidenze e domande segnalate (nuova revisione del registro con `update`, o sostituzione nella banca).

## G. Registro online e recuperi personalizzati

1. **▶ Tu** Esporta dal registro online un **CSV anonimo** (una colonna per studente, nessun nome). Indichi la coppia classe-materia `CM` (`3A_MAT`).
2. **⚙ Skill** `registro_online.py analizza 3A_MAT registro.csv` → `_registro/3A_MAT/` con `digest.json`, `analisi.ods`, `insufficienti.ods`.
3. **⚙ Skill** Legge **solo** `digest.json` e scrive `testi.json` (forza, debolezza, consigli per codice, senza voti né percentuali). Rilancia `analizza 3A_MAT` per inserirli.
4. **▶ Tu** Rivedi `analisi.ods` e `insufficienti.ods` (voto medio ≤ 5,75), puoi modificarli.
5. **▶ Tu** `recupero-personalizzato`. **⚙ Skill** `registro_online.py gruppi 3A_MAT` (versioni `REC1_<ARGOMENTI>`), `registro_online.py fonti 3A_MAT` (esercizi già assegnati per argomento).
6. **▶ Tu** Confermi gli abbinamenti incerti e la tabella argomento → blocchi → minuti.
7. **⚙ Skill** Crea `NN_RECUPERO_3A_MAT`, registra le versioni (`--durata 90 --finalita recupero`), scrive scalette e prove con 90 minuti disponibili (di più se gli argomenti non ci stanno) e tempi stimati separatamente sugli obiettivi minimi. **▶ Tu** approvi; **⚙ Skill** compila.

Per rifare tutto dopo nuove prove: `analizza` con il nuovo CSV, poi di nuovo `gruppi`.

## H. Verifica parametrica sulle rette

Genera in locale una prova di 45 minuti sulla retta nel piano cartesiano (3ª): appartenenza, intersezione, punto medio, equazione di una retta. **▶ Tu** confermi che i contenuti sono stati svolti, il livello della classe, la griglia e la rinuncia a supporti e risultati intermedi (per altre scelte vale il flusso A).

```sh
python3 scripts/cartelle.py nuova RETTE --tipo prova
python3 scripts/rette.py proponi 01_RETTE A --classe medio --griglia nessuna --senza-supporti
# ▶ conferma della scaletta con le consegne
python3 scripts/progetto.py approva 01_RETTE A scaletta --conferma "<parole del docente>"
python3 scripts/rette.py genera 01_RETTE A
# ▶ conferma del registro ODS
python3 scripts/progetto.py approva 01_RETTE A registro --conferma "<parole del docente>"
python3 scripts/rette.py correttore 01_RETTE A            # --svolgimento solo su richiesta
```

- **Versione parallela**. Usa `--base A --seme 12`. Per assenti usa il flusso B, anche in caso di tempo ridotto.
- **Ridotta**: `rette.py proponi 01_RETTE A_TEMPO --base A --ridotta …` (35 minuti, omette l'ultima verifica di appartenenza, 400 punti ripartiti in multipli di 5).
- Dopo modifiche ai massimi o alle note del registro, ripeti l'approvazione del registro e rilancia `rette.py correttore`. Se la nota cambia il metodo risolutivo, aggiorna la soluzione con il [flusso ordinario](../verifiche-mat-fis/references/correttore.md#1-generazione-e-consegna).
