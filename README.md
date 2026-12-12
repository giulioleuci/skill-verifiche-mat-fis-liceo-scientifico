# verifiche-mat-fis

Skill per assistere docenti della scuola secondaria di secondo grado (in particolare del liceo scientifico) nella progettazione, stesura e correzione di verifiche scritte di matematica, fisica e laboratorio di fisica.

Supporta la creazione di verifiche standard, varianti di fila (Fila A/B), prove di recupero con griglia dedicata, prove adattate (BES/DSA e tempi ridotti), correttori con evidenze e punteggi su scala 1000, generazione di sorgenti LaTeX e registri Excel.

Per grafici, planimetrie e illustrazioni dei problemi di realtà, la [guida alle figure](verifiche-mat-fis/references/figure.md) usa TikZ e PGFPlots e prevede l'esportazione locale con Inkscape o Matplotlib.

## Requisiti

- **Sistema operativo**: il codice è scritto e testato solo su Linux. Usa `bash`, `pdflatex`, `pdfinfo`, `pdftoppm` e `pdfunite` (poppler-utils); su macOS e Windows non è verificato.
- Un ambiente compatibile con le skill di agenti (Claude, Codex, OpenCode, Antigravity, ecc.).
- Python 3.9+ con i moduli `openpyxl` e `sympy`:
  ```bash
  python3 -m pip install -r verifiche-mat-fis/requirements.txt
  ```
- Una distribuzione LaTeX (come TeX Live) con `pdflatex` (oppure `xelatex`/`lualatex` se si usa OpenDyslexic) e i pacchetti `exam`, `newpxtext`, `newpxmath`, `siunitx`, `physics`, `tcolorbox`, `tikz`, `pgfplots`.
- Per i comandi locali di compilazione servono anche `latexmk` e `pdftotext` (Poppler).

## Installazione

Esegui lo script dalla radice del repository:

```bash
./installa-verifiche-mat-fis.sh
```

Senza argomenti, lo script installa o aggiorna la skill nei percorsi standard dell'utente (`~/.claude/skills`, `~/.codex/skills`, `~/.config/opencode/skills`, `~/.agents/skills`).

Opzioni disponibili:
- `--dest <cartella>`: specifica una cartella di installazione personalizzata.
- `install`: installa solo se la cartella di destinazione e' vuota.
- `update`: aggiorna solo installazioni gia' presenti.
- `--plugin`: prepara il pacchetto plugin e l'archivio ZIP distributivo.

In alternativa puoi copiare la cartella `verifiche-mat-fis/` direttamente nella directory delle skill del tuo assistente.

## Verifiche e correttori da terminale

Per una verifica breve di terza sulla retta, `rette.py` genera scaletta, prova, varianti, evidenze e correttore in locale dopo le approvazioni del docente. `compila.py` compila le prove già scritte e genera i PDF dei correttori da registro approvato e soluzione strutturata. Vedi la [guida al flusso parametrico](verifiche-mat-fis/references/generatore.md#verifica-parametrica-sulle-rette) e l’[esempio completo](esempi/radice/17_RETTE_PARAMETRICHE).

## Comandi per l'assistente

I comandi seguenti vanno indicati nelle richieste all'assistente (non sono comandi da eseguire nel terminale):

| Comando | Descrizione | Riferimento |
|---|---|---|
| `nuova-verifica` | Prepara la scaletta da approvare e genera la prova dopo la conferma | [references/generatore.md](verifiche-mat-fis/references/generatore.md) |
| `varianti` | Crea varianti ordinarie equivalenti (Fila A, B, ecc.) | [references/generatore.md](verifiche-mat-fis/references/generatore.md) |
| `recupero` | Genera una prova mirata con griglia di recupero (NR/PR/R) | [references/generatore.md](verifiche-mat-fis/references/generatore.md) |
| `correttore` | Ricava evidenze e compila il registro Excel della prova | [references/correttore.md](verifiche-mat-fis/references/correttore.md) |
| `genera-correttore` | Compila il correttore dal registro approvato. Su richiesta produce anche lo svolgimento | [references/correttore.md](verifiche-mat-fis/references/correttore.md) |
| `rigenera-correttore`| Aggiorna il correttore recependo modifiche al registro Excel | [references/correttore.md](verifiche-mat-fis/references/correttore.md) |
| `stato`, `confronta`, `copertura` | Gestisce lo stato delle revisioni e la matrice di copertura | [references/progetto.md](verifiche-mat-fis/references/progetto.md) |
| `verifica-calcoli`, `risultati-correttore` | Script Python con ricette sympy per verificare ogni passaggio; numeri e grafici del correttore inseriti da `risultati.json` con `\ris{chiave}` e controllati dal lint | [references/calcoli.md](verifiche-mat-fis/references/calcoli.md) |
| `quiz` | Quiz a scelta multipla da Excel: varianti randomizzate, griglia sul foglio, chiavi | [references/quiz.md](verifiche-mat-fis/references/quiz.md) |
| `correggi` | Feedback sugli elaborati scansionati: scheda per alunno con cosa è giusto o sbagliato, punti di forza e deboli, strategie di miglioramento. **Nessun punteggio né voto** | [references/correzione.md](verifiche-mat-fis/references/correzione.md) |
| `correggi-quiz` | Corregge i quiz (risposta univoca, calcolo deterministico) e produce statistiche (studenti, domande, distrattori, classe, affidabilità) | [references/quiz.md](verifiche-mat-fis/references/quiz.md) |
| `quiz-domande` | Scaletta, `domande.xlsx` validato e anteprima PDF per l’approvazione | [references/quiz_domande.md](verifiche-mat-fis/references/quiz_domande.md) |
| `cartelle` | Cartella numerata `NN_NOME` per ogni prova o quiz, scelta dal docente | [references/cartelle.md](verifiche-mat-fis/references/cartelle.md) |
| `statistiche`, `importa-punteggi` | Statistiche oggettive per evidenza, domanda, indicatore, argomento; totali, voti e statistiche dai punteggi decisi dal docente (una colonna per alunno) | [references/statistiche.md](verifiche-mat-fis/references/statistiche.md) |
| `analisi-registro`, `recupero-personalizzato` | Analisi per alunno del CSV anonimo di un registro online (voto medio, forza, debolezza, consigli, argomenti da recuperare), file dei soli insufficienti (≤ 5,75) e recuperi di 90 minuti per gruppo di argomenti | [references/analisi_registro.md](verifiche-mat-fis/references/analisi_registro.md) |
| `chiudi-prova`, `report-classe` | Storico delle prove e sintesi anonima di classe | [references/statistiche.md](verifiche-mat-fis/references/statistiche.md#3-chiudi-prova-e-report-classe) |
| `banca-domande` | Banca delle domande con difficoltà misurata | [references/quiz_domande.md](verifiche-mat-fis/references/quiz_domande.md#5-banca-delle-domande) |
| `compila` | Compila i file LaTeX verificando pacchetti e testo estratto | [references/latex.md](verifiche-mat-fis/references/latex.md) |
| `aiuto` | Mostra i comandi pertinenti al contesto | [SKILL.md](verifiche-mat-fis/SKILL.md) |

## Struttura del repository

- `verifiche-mat-fis/SKILL.md`: definizione delle regole, dei vincoli e dei flussi della skill.
- `verifiche-mat-fis/scripts/registro_xlsx.py`: utility per la creazione e validazione del registro evidenze Excel (foglio .xlsx con sfondo scuro `#1C1C1C`, indicatori ANA/SVI/ARG/COM (o, su richiesta, le griglie d'esame con `--griglia`), punteggio totale 1000 e colonne con percentuali per esercizio e complessive).
- `verifiche-mat-fis/scripts/correttore.py`: compone il correttore dal registro approvato e riusa i passaggi nello svolgimento richiesto.
- `verifiche-mat-fis/scripts/fascicolo.py`: compila le schede da feedback descrittivo e unisce i PDF.
- `verifiche-mat-fis/scripts/registro_online.py`: analisi del registro online per alunno, file degli insufficienti e gruppi di recupero.
- `verifiche-mat-fis/scripts/progetto.py`: utility per il tracciamento del ciclo di vita del progetto, delle approvazioni e delle revisioni.
- `verifiche-mat-fis/scripts/quiz.py`: generazione (`genera`), lettura dei fogli scansionati (`leggi`), revisione nel browser delle letture (`rivedi`) e correzione con statistiche (`correggi`) dei quiz a scelta multipla; `test_quiz.py` ne verifica il flusso. Adattato da [multiple-choice-randomizer-latex](https://github.com/giulioleuci/multiple-choice-randomizer-latex) (GPL-3.0).
- `verifiche-mat-fis/assets/`: modelli LaTeX per le prove, i correttori docenti e gli svolgimenti studenti.
- `verifiche-mat-fis/references/`: criteri disciplinari, schede argomenti per classe (1ª–5ª) e guide operative.
- `esempi/`: flussi completi di esempio per ogni comando (prove, registri, correttori, quiz, scansioni di alunni fittizi scritte a mano e correzioni); si rigenerano con `python3 esempi/genera_esempi.py`, mappa in `esempi/README.md`.

## Privacy e uso dell'IA a scuola

La skill tiene conto del DM MIM n. 215 del 6 novembre 2026 e del relativo Allegato tecnico (parere favorevole del Garante n. 787 del 22 ottobre 2026): nei prompt non vanno mai dati personali degli studenti, nemmeno indiretti (nomi, iniziali, foto, diagnosi, BES/DSA/PDP/PEI, rendimento di un singolo alunno riconoscibile).

- **Oscura i nomi dalle scansioni prima di lanciare la skill.** Nel comando `correggi` l'assistente guarda gli elaborati scansionati o fotografati: le immagini sono inviate al modello come prompt. Per rispettare la normativa vigente, **oscura manualmente i nomi** (intestazione e ogni altro punto in cui compaiono) e rinomina i file con un codice (`S01.pdf`, `S01_1.jpg`). Conserva la tabella codice → alunno solo tu, fuori dalla cartella della prova, e riassocia i nomi a correzione finita. Un codice non rende anonimi i dati: resta un dato personale.
- **Nessun obbligo di oscurare per `quiz.py leggi`, `rivedi`, `correggi` e per gli script locali** (`fascicolo.py`, `importa.py`): le scansioni dei quiz sono lette con OpenCV sul tuo computer e l'editor funziona su `127.0.0.1`, senza inviare nulla all'esterno. I nomi sono ammessi solo se l'assistente non apre, non mostra e non stampa quei file; l'assistente lavora sulle statistiche anonime in `statistiche/`. Se gli serve vedere un foglio, oscura prima i nomi.
- **Prove adattate**: non indicare all'assistente per quale alunno è la versione né la diagnosi; descrivi i bisogni in modo generico.
- **Nessun punteggio né voto dall'assistente**: l'Allegato classifica come ad alto rischio i sistemi che valutano compiti validi per il voto finale. Nel comando `correggi` l'assistente descrive soltanto che cosa l'alunno ha fatto bene e male, i punti di forza e deboli e come migliorare; non assegna né stima punteggi, percentuali, livelli o voti. Punteggi e voti li decidi tu; i totali e il voto in decimi li calcola un software deterministico (`importa-punteggi` sul tuo file Excel; i quiz a risposta univoca con `quiz.py`). La skill non va usata per ammissioni, orientamento, comportamento né per dedurre emozioni o personalità.
- **Strumento IA**: la skill non rende conforme l'assistente che la esegue. Prima dell'uso verifica con il dirigente scolastico e il DPO che lo strumento sia autorizzato dalla scuola (dichiarazione di conformità del fornitore, nessun addestramento su prompt e risposte, dati nello Spazio economico europeo, cancellazione a fine anno, informativa agli utenti).

## Regole principali di progettazione

- **Approvazione dei file**. L’assistente mostra la scaletta o il registro completo, riepiloga le decisioni aperte e genera il sorgente LaTeX dopo la conferma esplicita della revisione.
- **Evidenze e punteggi**: ogni prova include da 1 a 50 evidenze. I punteggi sono numeri interi positivi con somma totale pari a 1000, con qualsiasi granularita' scelta dal docente (non c'e' alcun vincolo che siano multipli di 5).
- **Registro Excel**: include le colonne calcolate `% esercizio` e `% verifica` per mostrare il peso relativo di ciascuna evidenza.
- **Prove adattate**: derivano sempre dalla prova standard approvata, preservando livello di difficolta' e profondita' concettuale.
