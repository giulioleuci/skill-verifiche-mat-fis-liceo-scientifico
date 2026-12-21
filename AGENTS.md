# Repository Guidelines

## Panoramica del Progetto

Questo repository sviluppa e distribuisce la skill educativa **`verifiche-mat-fis`**, progettata per supportare docenti della scuola secondaria di secondo grado (in particolare del liceo scientifico) nella progettazione, stesura, compilazione e correzione di:
- Verifiche scritte di matematica, fisica e laboratorio di fisica (classi 1ª–5ª);
- Versioni parallele (A/B) e prove per assenti;
- Prove di recupero mirate con griglia di recupero (NR/PR/R);
- Prove adattate per studenti con BES/DSA e tempi ridotti (stessa difficoltà concettuale, supporti concordati);
- Correttori per docenti con evidenze, punteggi su scala 1000 e indicatori ANA/SVI/ARG/COM;
- Quiz a scelta multipla randomizzati con fogli di risposta e correttore statistico (fogli ODS).

## Generalità e Obiettivo

`verifiche-mat-fis` è una skill per assistenti IA (Claude, Codex, OpenCode e compatibili). **Obiettivo**: ridurre il tempo di preparazione e correzione delle verifiche di matematica, fisica e laboratorio (classi 1ª–5ª) mantenendo il controllo didattico al docente. Prove coerenti con programma, livello della classe e difficoltà attese; correttori con evidenze osservabili e punteggi su 1000; calcoli verificati da script e non scritti dal modello; feedback agli alunni e statistiche oggettive per la classe; rispetto del DM MIM 215/2026.

**Come lavora.** L'agente riceve un comando (`nuova-verifica`, `versioni`, `recupero`, `rivedi-prova`, `preferenze`, `prepara-registro` (alias `correttore`), `genera-correttore` (alias `rigenera-correttore`), `stato`, `confronta`, `copertura`, `verifica-calcoli`, `risultati-correttore`, `cartelle`, `compila`, `quiz-domande`, `banca-domande`, `quiz`, `correggi-quiz`, `correggi`, `importa-punteggi`, `statistiche`, `chiudi-prova`, `report-classe`, `analisi-registro`, `recupero-personalizzato`, `aiuto`), apre solo le sezioni di `SKILL.md` e `references/` della fase corrente, raccoglie in un turno i dati mancanti, mostra scaletta o registro da approvare e solo dopo l'approvazione esplicita genera i file in una cartella numerata `NN_NOME` fuori dalla skill. Gli script Python in `scripts/` sono deterministici (registro, correttore, compilazione, quiz, statistiche, calcoli) e non valutano elaborati.

**Vincoli che non si aggirano.** Approvazione prima del TeX (scaletta → prova, registro → correttore); da 1 a 50 evidenze con somma 1000; livello della classe sempre chiesto; calcoli convalidati con Python; prove studenti anonime e monocromatiche; nessun punteggio né voto dall'agente; nessun dato personale degli studenti nel contesto.

**Documentazione di dettaglio.** [README.md](README.md) (panoramica e comandi) e `docs/`: [architettura](docs/architettura.md), [comandi](docs/comandi.md), [flussi](docs/flussi.md), [script](docs/script.md), [valutazione](docs/valutazione.md), [privacy](docs/privacy.md), [sviluppo](docs/sviluppo.md).

Distingui versioni parallele e nuove prove per assenti. Stima ogni versione sul testo completo. Usa `durata_minuti` solo per il confronto finale. Registra la finalità del recupero con `--finalita recupero`. Mantieni la griglia NR/PR/R senza registro del recupero. Prima di aprire scansioni di scritti esegui `controlla-consegne` e richiedi l'oscuramento. Per i quiz attendi la revisione locale del docente.

## Manutenzione di questi file (obbligatoria)

**`AGENTS.md` e `CLAUDE.md` hanno lo stesso contenuto e vanno modificati insieme, nello stesso commit, a ogni modifica della struttura della skill**: file o cartelle aggiunti, rinominati o rimossi; nuovi comandi, sottocomandi, opzioni o formati; cambi allo schema delle cartelle `NN_NOME`, a `progetto.json`, al registro, alle chiavi dei quiz; nuove regole di valutazione o di privacy. Nello stesso commit aggiorna anche `README.md`, i file di `docs/` interessati ([elenco](docs/sviluppo.md#6-documentazione-da-tenere-allineata)), la tabella dei comandi di `verifiche-mat-fis/SKILL.md` ed `esempi/README.md`. Prima di chiudere il lavoro verifica che l'elenco della sezione «Struttura della Directory» corrisponda ai file effettivi (`git ls-files`) e che `diff AGENTS.md CLAUDE.md` sia vuoto.

## Struttura della Directory

- `docs/`: documentazione di dettaglio (`architettura.md`, `comandi.md`, `flussi.md`, `script.md`, `valutazione.md`, `privacy.md`, `sviluppo.md`).
- `esempio.csv`: tracciato di esempio del CSV di un registro online.
- `verifiche-mat-fis/`: sorgente unica e modificabile della skill.
  - `SKILL.md`: punto di ingresso della skill, vincoli operativi, flussi e tabella comandi per l'agente.
  - `references/`: guide operative e criteri disciplinari:
    - `criteri_disciplinari.md`: criteri comuni, confini degli indicatori, progressione e notazioni; `criteri_livelli.md`: livelli cognitivi (1/2/3), pesi per anno e difficoltà del calcolo 0–4; `criteri_fisica.md`: riferimenti di fisica e laboratorio.
    - `griglia_valutazione.md`: indicatori ANA/SVI/ARG/COM con fasce di livello e, solo su richiesta, griglie d'esame di matematica, fisica e prova mista (ANA/IND/SVI/ARG, ANA/SVI/DAT/ARG) su 1000.
    - `generatore.md`: flusso di generazione prove, scaletta, versioni e recuperi; `adattate.md`: prove adattate; `rette_parametriche.md`: verifica parametrica sulle rette.
    - `cartelle.md`: schema unico dei percorsi (non-quiz e quiz) di ogni cartella numerata `NN_NOME`, tabelle comando → cartella e privacy; `statistiche.md`: statistiche, importazione, storico, report; `quiz_domande.md`: intervista per `domande.ods` e banca.
    - `registro_evidenze.md` per evidenze, pesi e livelli, `registro_ods.md` per il registro ODS e i controlli, `soluzione.md` per i passaggi strutturati, `correttore.md` per composizione e consegna.
    - `analisi_registro.md`: analisi per alunno del CSV di un registro online (`_registro/<CM>/`, forza, debolezza, consigli, argomenti da recuperare, insufficienti) e recuperi personalizzati di 90 minuti.
    - `progetto.md`: ciclo di vita del progetto, tracciamento versioni e matrici di copertura.
    - `calcoli.md`: flusso `calcoli/` → `risultati.json` → `\ris{chiave}`, moduli e regole.
    - `figure.md`: grafici e figure per prove e correttori (TikZ, PGFPlots, Inkscape, Matplotlib, schemi di meccanica).
    - `feedback_elaborati.md`: feedback sugli elaborati scansionati, schede qualitative per alunno e fascicolo; nessun punteggio né voto assegnato dall'agente.
    - `quiz.md` per preparazione e stampa, `quiz_scansioni.md` per letture e revisione locale, `quiz_esiti.md` per correzione e distrattori.
    - `verbi_comando.json`: glossario aperto dei verbi di comando (verbo, output atteso, indicatore tipico), controllato da `prova_lint.py` come avviso.
    - `indice.md`: indice generato comando → sezioni da leggere → token (`scripts/riferimenti.py indice`); ogni file di riferimento resta sotto 4.000 token (`regole.md`, valori e regole, escluso).
    - `glossario.md`: termini canonici (esercizio, punto, domanda, livello cognitivo, versione + aggettivo) e sinonimi vietati; `scripts/glossario.py` li controlla.
    - `brief.json`: parametri del brief (tipo, valori, default, stato obbligatorio/da_chiedere/non_chiedere) e approvazioni; `scripts/brief.py genera` ne stampa la tabella decisione/default/quando chiedere (non versionata).
    - `regole.md`: fonte unica dei valori (blocco JSON) e delle regole (sezioni con ID `REGOLA-<AREA>-NN`), modificata a mano. Gli altri riferimenti richiamano le regole per ID.
    - `latex.md`: preambolo canonico, convenzioni tipografiche e regole di compilazione.
    - `supporti_prova.md`: formule, costanti e formulari ammessi.
    - `schede/`: schede tematiche per materia e classe. Un solo `.md` per scheda (`matematica_classe*.md`, `fisica_classe*.md`), unica fonte: argomenti con sigla come unico identificatore e `unita`, aspettative, criteri, tetti per argomento e Programma (contenuti e abilità, minimi e non minimi, per unità). `scripts/schede.py formatta` li riporta alla forma canonica.
  - `assets/`: template LaTeX canonici:
    - `modello_verifica.tex`: layout della prova per lo studente (senza soluzioni né intestazioni di versione).
    - `correttore_template.tex`: layout del correttore docente (a colori, con riquadri evidenze).
    - `svolgimento_studenti_template.tex`: risoluzione per gli studenti (solo su richiesta esplicita).
    - `scheda_alunno_template.tex`: scheda di feedback per l'alunno, una pagina, senza punteggi né voti (✓ verde e ✗ rosso accesi ammessi solo qui).
    - `quiz_template.tex`: foglio quiz anonimo con griglia risposte.
    - `figure/piano_carrucola.tex`: frammento TikZ riutilizzabile (piano inclinato scabro con molla, carrucola e massetta).
    - `rivedi/`: editor delle letture dei quiz nel browser (`tsconfig.json`, `rivedi.html`, `rivedi.ts` e `rivedi.js` compilato: dopo ogni modifica al `.ts` esegui `npx -p typescript tsc -p verifiche-mat-fis/assets/rivedi` e versiona anche il `.js`; nessuna dipendenza a runtime).
  - `scripts/`: utility Python a supporto:
    - `brief.py`: `nuova`, `imposta`, `verifica` (decisioni pendenti in JSON, exit 3) e `genera` per il brief `controlli/brief.ods` (anche `progetto.py brief …`).
    - `regole_didattiche.py`: regole didattiche di `registro_evidenze.py check` (errori e avvisi in JSON); i tetti per argomento stanno nella sezione «Tetti per argomento» delle schede.
    - `prova_lint.py`: lint del TeX di prova, correttore e svolgimento (notazioni per anno, virgola decimale, prova anonima), eseguito da `compila.py`.
    - `storico_dati.py`: storico dei dati usati per anno scolastico (`_storico/dati_usati.json`), controllo delle prove per assenti, tabella obiettivo → punto originale → punto derivato.
    - `riferimenti.py`: verifica link e ancore dei `.md`, limite di 4.000 token per file di riferimento e generazione di `references/indice.md`.
    - `tempi.py` e `references/tempi_standard.json`: stima dei minuti per profilo di classe, margine minimo, fattore di tempo delle versioni ridotte o adattate (anche `progetto.py tempi …`).
    - `scaletta.py`: scaletta a tabella fissa (`ID | Consegna | Obiettivo | Sigla | Livello | Minimo | Dipendenze | Figura | Supporti | Comprensione | Svolgimento | Controllo`): `verifica` (errori, avvisi) e `scheletro` delle evidenze (anche `progetto.py scaletta …`).
    - `regole.py`: legge `regole.md` (`valori()`, `carica()`) e ne verifica ID e blocco dei valori.
    - `glossario.py`: lint dei sinonimi vietati nei riferimenti, nelle docs e nel README (exit 1).
    - `schede.py`: lettura e schema delle schede `.md`, `verifica`, `formatta` e `importa DOCX` (sezione Programma: tutti i contenuti e le abilità del programma del dipartimento, «minimo» se con asterisco; `con_minimi()` elenca gli argomenti con voci minime).
    - `registro_evidenze.py`: generazione, formattazione dark `#1C1C1C`, validazione (`check`) e aggiornamento (`update` con `--nota` per trasferimenti espliciti) del registro evidenze.
    - `correttore.py`: compone il correttore (e, su richiesta, lo svolgimento studenti) da registro approvato e `soluzione_<V>.json`.
    - `compila.py`: `prova` e `correttore`: compilazione locale con `latexmk`, controllo delle pagine e testo estratto in `controlli/`.
    - `rette.py`: `proponi`, `genera`, `correttore` per la verifica parametrica di 45 minuti sulle rette (3ª), con versioni parallele (`--base --seme`) e ridotta (`--ridotta`).
    - `progetto.py`: versioni, `stato` (JSON con documento da approvare, decisioni pendenti, comando successivo), `approva` con `--conferma` o `--delega` (registra in `approvazioni.json`) e `--classe` per il registro, `brief`, `traccia` con impronte di TeX e figure (`--tipografia` per refusi motivati), `preferenze`, `argomento` (`--locale` per nuove coppie), confronto e copertura.
    - `correzione.py` mantiene gli import storici. `conversione_voto.py` contiene la sola conversione deterministica del totale su 1000 in voto in decimi (passo 0,25, minimo 2), usata da `quiz.py`, `importa.py` e `statistiche.py`.
    - `fascicolo.py`: schede di feedback unite in `Schede_complete*.pdf` (anche fronte-retro) con pdflatex e pdfpages.
    - `quiz.py`: creazione varianti con foglio risposte a cerchi (`genera`, con `--annullata`, `--minimo` e colonna `Alternative fisse`; non sovrascrive `quiz_chiavi.json`), lettura delle scansioni con risposte proposte e confidenza (`leggi`, rilanciabile: aggiunge solo i file nuovi), editor nel browser (`rivedi`, server locale con `assets/rivedi/`, anche scelta del codice se il QR non si legge) e reportistica statistica (`correggi` con `--revisione-confermata` per scansioni).
    - `statistiche.py`: statistiche comuni (descrittive, difficoltà, discriminazione, affidabilità, segnalazioni), storico (`chiudi`) e report di classe (`report`).
    - `registro_online.py`: `analizza` (CSV anonimo → `analisi.ods` e `insufficienti.ods` con voto medio ≤ 5,75, testi da `testi.json` scritto dall'LLM), `gruppi` (una versione `REC<n>` per gruppo di argomenti), `fonti` (esercizi già assegnati per argomento).
    - `recupero.py`: `nuovo`, `gruppi`, `verifica`, `esiti` per il recupero per gruppi (foglio ODS codici → argomenti, `REC<n>` di 60/90/120 minuti, esercizi comuni identici, nessun registro, report anonimo NR/PR/R per argomento).
    - `importa.py`: punteggi anonimi del docente (una colonna per alunno) per prove scritte e quiz.
    - `cartelle.py`: schema unico dei percorsi (`SCHEMA`, `RUOLI`, `percorso()`) e cartelle numerate `NN_NOME` (`nuova`, `elenco`, `verifica`, `migra`; `migra DIR --ods [--applica]` rigenera in ODS i vecchi XLSX e li rinomina `_DEPRECATO`, dopo conferma del docente; `migra DIR --approvazioni [--applica]` sposta le approvazioni in `approvazioni.json`; `migra DIR --glossario [--applica]` rinomina `standard` → `base` e `richieste` → `punti` nei JSON); tutti gli script prendono `NN_NOME` (e l'ID versione) e non accettano percorsi liberi. `banca.py`: banca delle domande. `domande_foglio.py` controlla `domande.ods` e lega `anteprima` e `approva` alle impronte del foglio e del PDF prima della stampa.
    - `test_statistiche.py`: test di regressione di cartelle, statistiche, importazione, banca e domande.
    - `omr.py`: geometria del foglio risposte, TikZ e lettura OpenCV (quadrati di riferimento, QR, riempimento dei cerchi).
    - `tabelle.py`: lettura e scrittura dei fogli di calcolo (`Libro`, `Foglio`): ODS con tema scuro, celle unite e riquadri bloccati; i vecchi XLSX si leggono soltanto (formato riconosciuto dal contenuto; se manca un `.ods` si apre l'`.xlsx` o `_DEPRECATO.xlsx` omonimo). Grafici non supportati.
    - `test_progetto.py`, `test_quiz.py`, `test_livelli.py`, `test_correzione.py`, `test_registro_online.py`, `test_tabelle.py`, `test_glossario.py`, `test_regole.py`, `test_schede.py`, `test_brief.py`, `test_scaletta.py`, `test_regole_didattiche.py`, `test_prova_lint.py`, `test_tempi.py`, `test_storico_dati.py`, `test_privacy.py`, `test_recupero.py`, `test_correttore.py`, `test_riferimenti.py`: test di regressione delle utility.
    - `calcoli.py`: `esegui` (script di `calcoli/`, `--versione` per risultati isolati, `risultati_condivisi` esplicito per il file comune), `applica` (`\ris{chiave}` → valori da `risultati.json`), `lint` (numeri senza origine), `ricette`, `costanti`.
    - `calc_risultati.py`, `calc_mat.py`, `calc_fis.py`, `calc_lab.py`, `calc_varianti.py`: moduli di calcolo (sympy esatto, controlli a due vie) importati dagli script di `calcoli/`; guida in `references/calcoli.md`. `test_calcoli.py`: test di regressione.
  - `requirements.txt`: dipendenze Python (`odfpy`, `openpyxl` solo per leggere i vecchi XLSX, `opencv-python-headless`, `numpy`, `sympy`).
- `esempi/`: flussi completi di esempio per ogni comando e opzione della skill, con alunni fittizi (non fa parte della skill né del pacchetto plugin).
  - `README.md`: mappa comando → cartella/file e opzione → esempio; `LIMITI.md`: limiti noti (requisiti dei font, scansioni simulate).
  - `genera_esempi.py`: rigenera tutto eseguendo gli script reali della skill e compilando i sorgenti; si ferma se un comando di `SKILL.md` manca nel README degli esempi.
  - `radice/`: una sola radice con le cartelle `NN_NOME` degli esempi, nello schema della skill: `01_VERIFICA_RETTE` (verifica versione di base, Versione B parallela e prova nuova ASS per assenti, prova adattata, registri, revisione, stato/confronta/copertura, correttore, svolgimento, correzione `correggi` con scansioni scritte a mano), `02_RECUPERO_RETTE`, `03_VERIFICA_FISICA_URTI`, `04_LABORATORIO_PENDOLO`, `05_ESAME_MATEMATICA`, `06_ESAME_FISICA`, `07_ESAME_MISTA` (griglie d'esame), `08_QUIZ_MATEMATICA_SCANSIONI`, `09_QUIZ_FISICA_INDICATORI`, `10_QUIZ_A3_FASCICOLO`, `11`-`15` (domande del quiz, importazione di punteggi anonimi, quiz dalla banca), `16_RECUPERO_3A_MAT` (recupero personalizzato di 90 minuti), `17_RETTE_PARAMETRICHE` (verifica parametrica con `rette.py`), più `_storico/`, `_banca/`, `_registro/3A_MAT` (analisi del registro online) e `_sintesi/` (sintesi del flusso).
  - `generatori/`: script degli esempi (non fanno parte dello schema): `comune.py`, `genera_*.py`, `calcoli_*.py`, `domande_*.py`, `recupero_blocchi.py`, dati `*.csv`, `*.md` e `*.json`, `build_correzione.py`, `elaborati.py` (dati fittizi), `manoscritto.py` (simulazione di scrittura a mano, solo per gli esempi).
- `installa-verifiche-mat-fis.sh`: script bash/python per installare o aggiornare la skill nei path utente standard (`~/.claude/skills`, `~/.codex/skills`, `~/.config/opencode/skills`, `~/.agents/skills`) o creare il pacchetto `--plugin`.
- `crea-distribution.py`: genera `distribution/{claude,chatgpt,gemini}` (in `.gitignore`): zip della skill (senza test) per i caricamenti web delle skill, più `chatgpt/gpt_personalizzato/` (istruzioni e conoscenza unita) per i piani senza skill.
- `README.md`: documentazione utente e panoramica della skill.

## Ambiente e Comandi di Sviluppo

- **Installazione dipendenze Python**:
  ```bash
  python3 -m pip install -r verifiche-mat-fis/requirements.txt
  ```
- **Esecuzione test**:
  ```bash
  python3 verifiche-mat-fis/scripts/test_progetto.py
  python3 verifiche-mat-fis/scripts/test_livelli.py
  python3 verifiche-mat-fis/scripts/test_quiz.py
  python3 verifiche-mat-fis/scripts/test_correzione.py
  python3 verifiche-mat-fis/scripts/test_statistiche.py
  python3 verifiche-mat-fis/scripts/test_registro_online.py
  python3 verifiche-mat-fis/scripts/test_calcoli.py
  python3 verifiche-mat-fis/scripts/test_tabelle.py
  python3 verifiche-mat-fis/scripts/test_glossario.py
  python3 verifiche-mat-fis/scripts/test_regole.py
  python3 verifiche-mat-fis/scripts/test_schede.py
  python3 verifiche-mat-fis/scripts/test_brief.py
  python3 verifiche-mat-fis/scripts/test_scaletta.py
  python3 verifiche-mat-fis/scripts/test_regole_didattiche.py
  python3 verifiche-mat-fis/scripts/test_prova_lint.py
  python3 verifiche-mat-fis/scripts/test_tempi.py
  python3 verifiche-mat-fis/scripts/test_storico_dati.py
  python3 verifiche-mat-fis/scripts/test_privacy.py
  python3 verifiche-mat-fis/scripts/test_recupero.py
  python3 verifiche-mat-fis/scripts/test_correttore.py
  python3 verifiche-mat-fis/scripts/test_riferimenti.py
  ```
- **Rigenerazione degli esempi** (dalla radice, richiede anche `Pillow`, `sympy`, `pdflatex`, `pdftoppm`, `pdfinfo` e, per il PDF adattato, XeLaTeX, fontconfig e OpenDyslexic. `soffice` facoltativo):
  ```bash
  python3 esempi/genera_esempi.py
  ```
- **Validazione registri ODS**:
  ```bash
  python3 verifiche-mat-fis/scripts/registro_evidenze.py check NN_NOME A --classe medio
  ```
- **Compilazione LaTeX**:
  - Motore predefinito: `pdflatex` (due passate per riferimenti e paginazione).
  - OpenDyslexic / font dedicati: `xelatex` o `lualatex` con `fontspec`.
  - Pacchetti richiesti: `exam`, `newpxtext`, `newpxmath`, `siunitx`, `physics`, `tcolorbox`, `tikz`.

## Convenzioni di Codice e Contenuto

- **Lingua**: la documentazione, i messaggi di commit, le guide e le interazioni con i docenti sono rigorosamente in lingua italiana, chiari, diretti e privi di riempitivi.
- **Python**: conformità a PEP 8, rientri a 4 spazi, nomi in `snake_case`, commenti essenziali. Dipendenze minime: privilegiare la libreria standard e `odfpy` (ODS).
- **LaTeX**: seguire il layout definito nei template in `assets/`. Prove studenti rigorosamente anonime (nessuna indicazione di versione o soluzioni), monocromatiche; evidenze colorate e barre punteggio riservate esclusivamente al correttore docente.
- **Evidenze e punteggi**:
  - Tra 1 e 50 evidenze positive con somma totale esattamente uguale a 1000.
  - Livelli: scaletta con `1/2/3` (esercizi e punti); evidenze `1, 1A, 2, 2A, 3, 3A`. L1 20–25%, L3 10–20%; ogni A almeno 30% del proprio livello; per esercizio una A per livello presente e una non A per i livelli 2 e 3.
- **Calcoli quantitativi**: ogni passaggio numerico o algebrico deve essere convalidato tramite script Python autonomo prima di essere integrato in tracce o correttori.

## Esempi (da aggiornare a ogni modifica della skill)

`esempi/` deve coprire **tutte** le operazioni possibili della skill, comprese quelle del docente (modifiche del registro, approvazioni, note) e le scansioni degli alunni (scritte a mano simulate, con errori). Ogni modifica a `verifiche-mat-fis/` richiede, nello stesso commit:

1. **Nuovo comando, opzione o formato** (SKILL.md, script, template): aggiungi o estendi un esempio in `esempi/`, con sorgenti, file generati e riga nelle tabelle di `esempi/README.md`. `genera_esempi.py` fallisce se un comando della tabella di `SKILL.md` non compare nel README degli esempi.
2. **Modifica di template, preambolo LaTeX, schemi (registro, `progetto.json`, `correzioni.json`, chiavi quiz) o regole di valutazione**: aggiorna i sorgenti degli esempi interessati (prove, correttori, evidenze, dati in `esempi/generatori/elaborati.py`) perché seguano i nuovi template e le nuove regole.
3. Esegui `python3 esempi/genera_esempi.py` (esegue anche `cartelle.py verifica` su ogni cartella degli esempi) e fai commit anche dei file rigenerati; controlla a vista almeno un PDF e una scheda per le parti toccate.
4. Rimozione o rinomina di un comando: elimina o rinomina il relativo esempio e la riga del README.
5. Solo dati fittizi: nessun nome reale di alunni negli esempi.

## Gestione Git e Privacy

- **Messaggi di commit**: in italiano, in forma imperativa breve (es. `Aggiungi supporto a ...`, `Correggi validazione ...`).
- **Nessun punteggio né voto dall'agente** (DM MIM 215/2026): l'agente non assegna né stima punteggi, percentuali, livelli o voti agli elaborati degli alunni; `correggi` produce solo feedback descrittivo. I totali e i voti vengono da software deterministico (`quiz.py`, `importa.py`) a partire da risposte univoche o da punteggi decisi dal docente. Non reintrodurre in script, template o guide campi di punteggio compilati dall'agente.
- **Privacy e Dati Personali**: mai versionare né registrare dati sensibili o nomi reali di studenti; la correzione di elaborati letti a vista usa solo codici (`S01`): il docente oscura i nomi dalle scansioni prima di lanciare la skill (DM MIM 215/2026, vedi `cartelle.md` §5 e README); i nomi sono ammessi solo nelle cartelle locali del docente e in flussi solo locali (`quiz.py`), senza che l'agente apra quei file. I test usano alunni fittizi.
- **Sorgente unica**: modificare sempre i file all'interno di `verifiche-mat-fis/`. Eventuali pacchetti plugin o zip distributivi devono essere generati solo tramite `installa-verifiche-mat-fis.sh --plugin`.
