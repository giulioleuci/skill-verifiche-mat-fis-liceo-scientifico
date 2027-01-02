# Repository Guidelines

## Panoramica del Progetto

Questo repository sviluppa e distribuisce la skill educativa **`verifiche-mat-fis`**, progettata per supportare docenti della scuola secondaria di secondo grado (in particolare del liceo scientifico) nella progettazione, stesura, compilazione e correzione di:
- Verifiche scritte di matematica, fisica e laboratorio di fisica (classi 1ª–5ª);
- Versioni parallele (A/B) e versioni per assenti;
- Prove di recupero mirate con griglia di recupero (NR/PR/R);
- Prove adattate per studenti con BES/DSA e tempi ridotti (stessa difficoltà concettuale, supporti concordati);
- Correttori per docenti con evidenze, punteggi per impegno e indicatori ANA/SVI/ARG/COM;
- Quiz a scelta multipla randomizzati con fogli di risposta e correttore statistico (fogli ODS).

## Generalità e Obiettivo

`verifiche-mat-fis` è una skill per assistenti IA (Claude, Codex, OpenCode e compatibili). **Obiettivo**: ridurre il tempo di preparazione e correzione delle verifiche di matematica, fisica e laboratorio (classi 1ª–5ª) mantenendo il controllo didattico al docente. Prove coerenti con programma, livello della classe e difficoltà attese; correttori con evidenze osservabili e punteggi per impegno; calcoli verificati da script e non scritti dal modello; feedback agli studenti e statistiche oggettive per la classe; rispetto del DM MIM 215/2026.

**Come lavora.** L'agente riceve un comando (`nuova-verifica`, `importa-esercizi`, `versioni`, `recupero`, `rivedi-prova`, `preferenze`, `prepara-registro` (alias `correttore`), `genera-correttore` (alias `rigenera-correttore`), `stato`, `confronta`, `copertura`, `verifica-calcoli`, `risultati-correttore`, `cartelle`, `compila`, `quiz-domande`, `banca-domande`, `quiz`, `correggi-quiz`, `correggi`, `importa-punteggi`, `statistiche`, `chiudi-prova`, `report-classe`, `analisi-registro`, `recupero-personalizzato`, `aiuto`), apre solo le sezioni di `SKILL.md` e `references/` della fase corrente, raccoglie in un turno i dati mancanti, mostra scaletta o registro da approvare e solo dopo l'approvazione esplicita genera i file in una cartella numerata `NN_NOME` fuori dalla skill. Gli script Python in `scripts/` sono deterministici (registro, correttore, compilazione, quiz, statistiche, calcoli) e non valutano elaborati.

**Vincoli che non si aggirano.** Approvazione prima del TeX (scaletta → prova, registro → correttore); da 1 a 50 evidenze con punteggi multipli di 10 (raramente di 5) e totale libero; livello della classe sempre chiesto; calcoli convalidati con Python; prove studenti anonime e monocromatiche; nessun punteggio né voto dall'agente; nessun dato personale degli studenti nel contesto.

**Documentazione di dettaglio.** [README.md](README.md) (panoramica e comandi) e `docs/`: [architettura](docs/architettura.md), [comandi](docs/comandi.md), [flussi](docs/flussi.md), [script](docs/script.md), [valutazione](docs/valutazione.md), [privacy](docs/privacy.md), [sviluppo](docs/sviluppo.md).

Distingui versioni parallele e nuove versioni per assenti. Una cartella `NN_NOME` per giorno di somministrazione: A/B, ridotte sottoinsieme e varianti del quiz insieme; assenti, adattate, ridotte non sottoinsieme e recuperi in cartelle nuove, agganciate alla prova con `--base NN_ORIGINE/ID`. Stima ogni versione sul testo completo. Usa `durata_minuti` solo per il confronto finale. Registra la finalità del recupero con `--finalita recupero`; ID e griglia del recupero dicono sempre gli argomenti (REGOLA-REC-05). Mantieni la griglia NR/PR/R senza registro del recupero. Prima di aprire scansioni di scritti esegui `controlla-consegne` e richiedi l'oscuramento. Per i quiz attendi la revisione locale del docente.

## Manutenzione di questi file (obbligatoria)

**`CLAUDE.md` è un collegamento simbolico ad `AGENTS.md`: modifica solo `AGENTS.md`, nello stesso commit di ogni modifica della struttura della skill**: file o cartelle aggiunti, rinominati o rimossi; nuovi comandi, sottocomandi, opzioni o formati; cambi allo schema delle cartelle `NN_NOME`, a `progetto.json`, al registro, alle chiavi dei quiz; nuove regole di valutazione o di privacy. Nello stesso commit aggiorna anche `README.md`, i file di `docs/` interessati ([elenco](docs/sviluppo.md#6-documentazione-da-tenere-allineata)), la tabella dei comandi di `verifiche-mat-fis/SKILL.md` ed `esempi/README.md`. Prima di chiudere il lavoro verifica che l'elenco della sezione «Struttura della Directory» corrisponda ai file effettivi (`git ls-files`).

## Struttura della Directory

- `docs/`: documentazione di dettaglio (`architettura.md`, `comandi.md`, `flussi.md`, `script.md`, `valutazione.md`, `privacy.md`, `sviluppo.md`).
- `evals/`: tre valutazioni del comportamento dell'agente con dati fittizi (non fa parte della skill né del pacchetto): `README.md` (come eseguirle), `scenari.json` (query, file, comportamento atteso), `file/` (`elaborato_S01.tex`, `tabella_recupero.csv`). Eseguile a mano dopo modifiche a `SKILL.md` o ai riferimenti.
- `esempio.csv`: tracciato di esempio del CSV di un registro online.
- `verifiche-mat-fis/`: sorgente unica e modificabile della skill.
  - `SKILL.md`: punto di ingresso della skill: blocco «Risposte» (forma dei messaggi al docente, ispirata a `caveman` e `i-have-adhd`), vincoli operativi, flussi, tabella comandi e link diretto a ogni riferimento (un solo livello).
  - `references/`: guide operative e criteri disciplinari:
    - `criteri_disciplinari.md`: criteri comuni, confini degli indicatori, progressione e notazioni; `criteri_livelli.md`: livelli cognitivi (1/2/3), pesi per anno e difficoltà del calcolo 0–4; `criteri_fisica.md`: riferimenti di fisica e laboratorio.
    - `griglia_valutazione.md`: indicatori ANA/SVI/ARG/COM con fasce di livello e, solo su richiesta, griglie d'esame di matematica, fisica e prova mista (ANA/IND/SVI/ARG, ANA/SVI/DAT/ARG) come quote del totale.
    - `punteggi_esempi.md`: esempi di punteggio per evidenza, per materia e anno (ancore, non un listino).
    - `importa_esercizi.md`: da immagini di esercizi (foto, scansioni, schermate) a scaletta e prova.
    - `generatore.md`: flusso di generazione prove, scaletta, versioni e recuperi; `adattate.md`: prove adattate; `rette_parametriche.md`: verifica parametrica sulle rette.
    - `cartelle.md`: schema unico dei percorsi (non-quiz e quiz) di ogni cartella numerata `NN_NOME`, tabelle comando → cartella e privacy; `statistiche.md`: statistiche, importazione, storico, report; `quiz_domande.md`: intervista per `domande.ods` e banca.
    - `registro_evidenze.md` per evidenze, pesi e livelli, `registro_descrittori.md` per livelli osservabili, errori trascinati e calibrazione, `registro_intervista.md` per costruire il registro in chat con il docente (modalità `intervista`, con `intervista_giri.md` per il metodo dei giri e `intervista_dialogo.md` per lo stile, ispirati a `grilling` di Pocock e a `brainstorming` di superpowers), `registro_ods.md` per il registro ODS e i controlli, `soluzione.md` per i passaggi strutturati, `correttore.md` per composizione e consegna.
    - `analisi_registro.md`: analisi per studente del CSV di un registro online (`_registro/<CM>/`, forza, debolezza, consigli, argomenti da recuperare, insufficienti) e recuperi personalizzati di 90 minuti.
    - `progetto.md`: ciclo di vita del progetto, tracciamento versioni e matrici di copertura.
    - `calcoli.md`: flusso `calcoli/` → `risultati.json` → `\ris{chiave}`, moduli e regole.
    - `figure.md`: grafici e figure per prove e correttori (TikZ, PGFPlots, Inkscape, Matplotlib, schemi di meccanica).
    - `feedback_elaborati.md`: feedback sugli elaborati scansionati, schede qualitative per studente e fascicolo; nessun punteggio né voto assegnato dall'agente.
    - `quiz.md` per preparazione e stampa, `quiz_scansioni.md` per letture e revisione locale, `quiz_esiti.md` per correzione e distrattori.
    - `verbi_comando.json`: glossario aperto dei verbi di comando (verbo, output atteso, indicatore tipico), controllato da `prova_lint.py` come avviso.
    - `indice.md`: indice generato comando → sezioni da leggere → token (`scripts/riferimenti.py indice`); ogni file di riferimento resta sotto 4.000 token (`regole.md`, valori e regole, escluso).
    - `glossario.md`: termini canonici (esercizio, punto, domanda, livello cognitivo, livello della classe, fascia, studente, registro e registro online, versione + aggettivo) e sinonimi vietati; `scripts/glossario.py` li controlla (anche `alunno` e `prova per assenti`, solo fuori dai backtick).
    - `brief.json`: parametri del brief, tra cui `modalita_registro` autonomia/intervista (tipo, valori, default, stato obbligatorio/da_chiedere/non_chiedere) e approvazioni; `scripts/brief.py genera` ne stampa la tabella decisione/default/quando chiedere (non versionata).
    - `regole.md`: fonte unica dei valori (blocco JSON) e delle regole (sezioni con ID `REGOLA-<AREA>-NN`), modificata a mano. Gli altri riferimenti richiamano le regole per ID.
    - `latex.md`: preambolo canonico, convenzioni tipografiche e regole di compilazione.
    - `supporti_prova.md`: regole comuni per proporre formule e costanti (con matematica di 4ª); `supporti_fisica.md`: catalogo di fisica; `supporti_inserimento.md`: inserimento nel documento.
    - `schede/`: quindici schede tematiche per materia e classe. Un solo `.md` per scheda (`matematica_classe*.md`, `fisica_classe*.md`, `laboratorio_classe*.md`), unica fonte: argomenti con sigla come unico identificatore e colonna Minimo, aspettative e criteri (non nel laboratorio, che usa la griglia a cinque voci), tetti per argomento. La tabella degli argomenti ha quattro colonne: Sigla, Argomento, Minimo, Programma (contenuti). `scripts/schede.py formatta` li riporta alla forma canonica.
  - `assets/`: template LaTeX canonici:
    - `modello_verifica.tex`: layout della prova per lo studente (senza soluzioni né intestazioni di versione), con le griglie in calce `\grigliacompetenze`, `\grigliaesamematematica`, `\grigliaesamefisica`, `\grigliaesamemista`, `\griglialaboratorio` (tutte su `\grigliaindicatori`) e `\grigliarecupero`; `\titolorecupero` per il titolo dei recuperi.
    - `correttore_template.tex`: layout del correttore docente (a colori, con riquadri evidenze; indicatori ANA/SVI/ARG/COM, IND e DAT delle griglie d'esame, DOC/ANL/RAP del laboratorio).
    - `svolgimento_studenti_template.tex`: risoluzione per gli studenti (solo su richiesta esplicita).
    - `scheda_alunno_template.tex`: scheda di feedback per lo studente, una pagina, senza punteggi né voti (✓ verde e ✗ rosso accesi ammessi solo qui).
    - `quiz_template.tex`: foglio quiz anonimo con griglia risposte.
    - `figure/piano_carrucola.tex`: frammento TikZ riutilizzabile (piano inclinato scabro con molla, carrucola e massetta).
    - `rivedi/`: editor delle letture dei quiz nel browser (`tsconfig.json`, `rivedi.html`, `rivedi.ts` e `rivedi.js` compilato: dopo ogni modifica al `.ts` esegui `npx -p typescript tsc -p verifiche-mat-fis/assets/rivedi` e versiona anche il `.js`; nessuna dipendenza a runtime).
  - `scripts/`: utility Python a supporto:
    - `brief.py`: `nuova`, `imposta`, `verifica` (decisioni pendenti in JSON, exit 3) per il brief `controlli/brief.ods` (comandi `progetto.py brief …`); `brief.py genera` stampa la tabella delle decisioni.
    - `regole_didattiche.py`: regole didattiche di `registro_evidenze.py check` (errori e avvisi in JSON); i tetti per argomento stanno nella sezione «Tetti per argomento» delle schede.
    - `prova_lint.py`: lint del TeX di prova, correttore e svolgimento (notazioni per anno, virgola decimale, prova anonima, titolo e griglia dei recuperi), eseguito da `compila.py`.
    - `storico_dati.py`: storico dei dati usati per anno scolastico (`_storico/dati_usati.json`), controllo delle versioni per assenti, tabella obiettivo → punto originale → punto derivato.
    - `riferimenti.py`: `verifica` link e ancore dei `.md` e limite di 4.000 token per file di riferimento, `indice` genera `references/indice.md`, `confronta` elenca ciò che un `.md` ha perso rispetto a un commit (backtick, link, ID di regola, numeri, titoli).
    - `tempi.py` e `references/tempi_standard.json`: stima dei minuti per profilo di classe, margine minimo, fattore di tempo delle versioni ridotte o adattate (comando `progetto.py tempi …`).
    - `scaletta.py`: scaletta a tabella fissa (`ID | Consegna | Obiettivo | Sigla | Livello | Minimo | Dipendenze | Figura | Supporti | Comprensione | Svolgimento | Controllo`): `verifica` (errori, avvisi) e `scheletro` delle evidenze (comandi `progetto.py scaletta …`).
    - `regole.py`: legge `regole.md` (`valori()`, `carica()`) e ne verifica ID e blocco dei valori.
    - `glossario.py`: lint dei sinonimi vietati nei riferimenti, nelle docs e nel README (exit 1).
    - `schede.py`: lettura e schema delle schede `.md`, `verifica` e `formatta`; `con_minimi()` elenca gli argomenti con Minimo «sì».
    - `registro_evidenze.py`: generazione, formattazione dark `#1C1C1C`, validazione (`check`) e aggiornamento (`update` con `--nota` per trasferimenti espliciti) del registro evidenze, con colonna «Sigla prerequisito» a destra di `Max` e avviso sulle sigle argomento già usate in un'altra verifica della classe.
    - `correttore.py`: compone il correttore (e, su richiesta, lo svolgimento studenti) da registro approvato e `soluzione_<V>.json` (punti = liste di passaggi `{id, tipo, evidenza, testo}`, una sola evidenza per passaggio, tipi in `regole.md`); `--scheletro` genera i passaggi vuoti, `testo` degli esercizi copiato dalla prova se manca; chiude il correttore con la pagina «Risultati attesi» ricavata dai passaggi (`risposte` facoltative).
    - `compila.py`: `prova` e `correttore`: compilazione locale con `latexmk`, controllo delle pagine e testo estratto in `controlli/`.
    - `rette.py`: `proponi`, `genera`, `correttore` per la verifica parametrica di 45 minuti sulle rette (3ª), con versioni parallele (`--base --seme`) e ridotta (`--ridotta`).
    - `progetto.py`: versioni, `stato` (JSON con documento da approvare, decisioni pendenti, comando successivo), `approva` con `--conferma` o `--delega` (registra in `approvazioni.json`) e `--classe` per il registro, `brief`, `traccia` con impronte di TeX e figure (`--tipografia` per refusi motivati), `preferenze`, `argomento` (`--locale` per nuove coppie), confronto e copertura.
    - `conversione_voto.py`: sola conversione deterministica del totale su 1000 in voto in decimi (passo 0,25, minimo 2), usata da `quiz.py`, `importa.py` e `statistiche.py`.
    - `fascicolo.py`: schede di feedback unite in `Schede_complete*.pdf` (anche fronte-retro) con pdflatex e pdfpages.
    - `quiz.py`: creazione varianti con foglio risposte a cerchi (`genera`, con `--annullata`, `--minimo` e colonna `Alternative fisse`; non sovrascrive `quiz_chiavi.json`), lettura delle scansioni con risposte proposte e confidenza (`leggi`, rilanciabile: aggiunge solo i file nuovi), editor nel browser (`rivedi`, server locale con `assets/rivedi/`, anche scelta del codice se il QR non si legge) e reportistica statistica (`correggi` con `--revisione-confermata` per scansioni).
    - `grafici.py`: grafici anonimi in PNG (matplotlib) dei dati già scritti negli ODS (`istogramma`, `esiti_domande`, `andamento`), sempre file separati, mai dentro il foglio.
    - `statistiche.py`: statistiche comuni (descrittive, difficoltà, discriminazione, affidabilità, segnalazioni, prerequisiti non acquisiti), storico (`chiudi`) e report di classe (`report`).
    - `registro_online.py`: `analizza` (CSV anonimo → `analisi.ods` e `insufficienti.ods` con voto medio ≤ 5,75, testi da `testi.json` scritto dall'LLM), `gruppi` (una versione `REC<n>_<ARGOMENTI>` per gruppo di argomenti), `fonti` (esercizi già assegnati per argomento).
    - `recupero.py`: `nuovo`, `tabella`, `gruppi`, `verifica`, `esiti` per il recupero per gruppi (`nuovo` elenca le prove della radice da chiedere al docente, exit 3, e con quelle scelte prepara il foglio ODS codici → argomenti per le crocette, escluso da git; `tabella` legge invece la tabella argomenti × studenti del docente, file o stdin, con ✗ e ◐ da recuperare, e forma da sola i gruppi; `REC<n>_<ARGOMENTI>` di 60/90/120 minuti o più, senza limite di argomenti, esercizi comuni identici, nessun registro, report anonimo NR/PR/R per argomento).
    - `importa.py`: punteggi anonimi del docente (una colonna per studente) per prove scritte e quiz; ciò che è per studente (punti, voti, prerequisiti) va in `correzioni/`, in `statistiche/` solo la classe; nelle scritte una cella vuota è un'evidenza non assegnata, esclusa dall'analisi.
    - `cartelle.py`: schema unico dei percorsi (`SCHEMA`, `RUOLI`, `percorso()`) e cartelle numerate `NN_NOME` (`nuova`, `elenco`, `verifica`, `migra`; `migra DIR --ods [--applica]` rigenera in ODS i vecchi XLSX e li rinomina `_DEPRECATO`, dopo conferma del docente; `migra DIR --approvazioni [--applica]` sposta le approvazioni in `approvazioni.json`; `migra DIR --glossario [--applica]` rinomina `standard` → `base` e `richieste` → `punti` nei JSON); tutti gli script prendono `NN_NOME` (e l'ID versione) e non accettano percorsi liberi. `banca.py`: banca delle domande. `domande_foglio.py` controlla `domande.ods` e lega `anteprima` e `approva` alle impronte del foglio e del PDF prima della stampa.
    - `test_statistiche.py`: test di regressione di cartelle, statistiche, importazione, banca e domande.
    - `omr.py`: geometria del foglio risposte, TikZ e lettura OpenCV (quadrati di riferimento, QR, riempimento dei cerchi).
    - `tabelle.py`: lettura e scrittura dei fogli di calcolo (`Libro`, `Foglio`): ODS con tema scuro, celle unite e riquadri bloccati; i vecchi XLSX si leggono soltanto (formato riconosciuto dal contenuto; se manca un `.ods` si apre l'`.xlsx` o `_DEPRECATO.xlsx` omonimo). Grafici non supportati.
    - `test_*.py`: test di regressione delle utility, uno per script o tema.
    - `calcoli.py`: `esegui` (script di `calcoli/`, `--versione` per risultati isolati, `risultati_condivisi` esplicito per il file comune), `applica` (`\ris{chiave}` → valori da `risultati.json`), `lint` (numeri senza origine), `ricette`, `costanti`.
    - `calc_risultati.py`, `calc_mat.py`, `calc_fis.py`, `calc_lab.py`, `calc_varianti.py`: moduli di calcolo (sympy esatto, controlli a due vie) importati dagli script di `calcoli/`; guida in `references/calcoli.md`. `test_calcoli.py`: test di regressione.
  - `requirements.txt`: dipendenze Python (`odfpy`, `openpyxl` solo per leggere i vecchi XLSX, `opencv-python-headless`, `numpy`, `sympy`).
- `esempi/`: tre prove complete generate con gli script reali della skill, con dati fittizi (non fa parte della skill né del pacchetto plugin).
  - `README.md`: mappa dei tre esempi, contenuto di ogni cartella, come rigenerarli; `LIMITI.md`: limiti noti (tre prove e non tutti i comandi, nessun elaborato, dati sintetici).
  - `genera_esempi.py`: rigenera `radice/` (o una sola cartella: `genera_esempi.py 02`) eseguendo brief, versione, calcoli, scaletta, approvazioni, prova dal modello, registro, correttore e `cartelle.py verifica`.
  - `sorgenti/NN_NOME/`: testi scritti a mano di ogni esempio (`scaletta_A.md`, `corpo_prova_A.tex`, `supporti_A.tex` o `preambolo_A.tex`, `evidenze_A.json`, `soluzione_A.json`, `calcoli/verifica_calcoli_A.py`).
  - `radice/`: cartelle `NN_NOME` generate nello schema della skill (da non modificare a mano): `01_CINEMATICA_2D` (fisica, 3ª: lancio da un terrazzo, moto circolare uniforme, nuotatore nel canale), `02_ESAME_MISTA_MAT` (matematica e fisica, 5ª, 120 minuti, griglia d'esame mista: circuito RL con dati misurati e tre esercizi a domanda singola), `03_LABORATORIO_PENDOLO` (laboratorio, 1ª: pendolo semplice con dati misurati dagli studenti, griglia DOC/ANL/RAP/ARG/COM).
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
  ls verifiche-mat-fis/scripts/test_*.py | xargs -n1 -P4 python3    # in parallelo; exit 123 se un test fallisce
  ```
- **Rigenerazione degli esempi** (dalla radice; richiede `sympy`, `pdflatex`, `latexmk`, `pdfinfo` e `pdftotext`):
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
  - Tra 1 e 50 evidenze positive; punteggi secondo l'impegno (multipli di 10, raramente di 5), totale libero; quote, tetti e voto proporzionali al totale effettivo.
  - Livelli: scaletta con `1/2/3` (esercizi e punti); evidenze `1, 1A, 2, 2A, 3, 3A`. L1 20–25%, L3 10–20%; ogni A almeno 30% del proprio livello; per esercizio una A per livello presente e una non A per i livelli 2 e 3.
- **Calcoli quantitativi**: ogni passaggio numerico o algebrico deve essere convalidato tramite script Python autonomo prima di essere integrato in tracce o correttori.

## Esempi (da aggiornare a ogni modifica della skill)

`esempi/` contiene solo tre prove: fisica in 3ª (cinematica bidimensionale), prova d'esame mista in 5ª (120 minuti, un esercizio con quattro punti e tre a domanda singola, senza scelte) e laboratorio di fisica in 1ª (pendolo semplice con dati misurati). Non copre tutti i comandi: i limiti sono in `esempi/LIMITI.md`. Dopo una modifica a `verifiche-mat-fis/`:

1. **Template, preambolo LaTeX, schemi (registro, `progetto.json`, `soluzione_<V>.json`) o regole di valutazione**: aggiorna i sorgenti in `esempi/sorgenti/` interessati, perché seguano i nuovi template e le nuove regole.
2. Esegui `python3 esempi/genera_esempi.py` (esegue anche `cartelle.py verifica` su ogni cartella) e fai commit anche dei file rigenerati; controlla a vista almeno un PDF per esempio.
3. Un cambio che rende un esempio non più generabile (comando o opzione rimossi o rinominati) si corregge nello stesso commit.
4. Solo dati fittizi: nessun nome reale di studenti negli esempi.

## Gestione Git e Privacy

- **Messaggi di commit**: in italiano, in forma imperativa breve (es. `Aggiungi supporto a ...`, `Correggi validazione ...`).
- **Nessun punteggio né voto dall'agente** (DM MIM 215/2026): l'agente non assegna né stima punteggi, percentuali, livelli o voti agli elaborati degli studenti; `correggi` produce solo feedback descrittivo. I totali e i voti vengono da software deterministico (`quiz.py`, `importa.py`) a partire da risposte univoche o da punteggi decisi dal docente. Non reintrodurre in script, template o guide campi di punteggio compilati dall'agente.
- **Privacy e Dati Personali**: mai versionare né registrare dati sensibili o nomi reali di studenti; la correzione di elaborati letti a vista usa solo codici (`S01`): il docente oscura i nomi dalle scansioni prima di lanciare la skill (DM MIM 215/2026, vedi `cartelle.md` §5 e README); i nomi sono ammessi solo nelle cartelle locali del docente e in flussi solo locali (`quiz.py`), senza che l'agente apra quei file. I test usano studenti fittizi.
- **Sorgente unica**: modificare sempre i file all'interno di `verifiche-mat-fis/`. Eventuali pacchetti plugin o zip distributivi devono essere generati solo tramite `installa-verifiche-mat-fis.sh --plugin`.
