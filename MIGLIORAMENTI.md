# Piano di miglioramento della skill `verifiche-mat-fis`

Piano di lavoro per portare la skill a un funzionamento più riproducibile, controllabile da script e coerente dal punto di vista didattico. Il documento è autonomo: raccoglie obiettivi, interventi e decisioni già prese.

## Come leggere il piano

- **Etichette**
  - **[Domande: sì]**: durante l'uso della skill, l'agente o lo script deve chiedere qualcosa al docente. Le domande sono elencate nel punto.
  - **[Domande: no]**: nessuna domanda al docente. Valgono regole fisse o valori predefiniti, modificabili solo da chi sviluppa la skill.
- **Principi validi per ogni punto**
  - Le parti deterministiche (calcoli, controlli, generazione dei file, tempi, quote, similarità) sono script/CLI senza LLM. L'LLM interviene solo per i testi (consegne, descrizioni, commenti) e per le parti non deterministiche.
  - L'approvazione del docente (scaletta, registro) è sempre richiesta, salvo delega esplicita del docente, che va registrata.
  - Ogni intervento aggiorna nello stesso commit: test, esempi in `esempi/` (rigenerati con `genera_esempi.py`), `README.md`, `docs/`, `SKILL.md`, `CLAUDE.md` e `AGENTS.md` (che restano due file distinti con contenuto identico, mantenuti allineati a mano e verificati da un test).
  - La scaletta resta un documento Markdown, approvato dal docente in quella forma. Gli script la leggono da una tabella a struttura fissa; non esiste una versione JSON come fonte.
  - Nessun punteggio né voto è assegnato dall'agente (DM MIM 215/2026): i nuovi controlli riguardano la struttura delle prove, non gli elaborati degli alunni.
  - **Regola per l'agente che implementa il piano**: prima di prendere decisioni progettuali aperte, introdurre convenzioni non specificate o risolvere ambiguità tecniche o didattiche, **chiedi all'utente di fare brainstorming quando necessario**, presentando le opzioni e i relativi compromessi.

## Riepilogo: quali interventi richiedono domande al docente

- **Richiedono domande al docente**
  - Passaggio a ODS: nessuna domanda sul formato, ma conferma prima di rinominare i vecchi XLSX in `_DEPRECATO`.
  - Brief iniziale: livello della classe, programma svolto, durata, approvazione della scaletta, approvazione del registro (sempre obbligatorie).
  - Prove adattate: fattore di riscalatura del tempo per lettura e scrittura più lente (sempre chiesto).
  - Recupero: gruppi di argomenti per ciascuno studente, durata di ogni prova di gruppo (60, 90 o 120 minuti) e numero di esercizi per argomento (adattabile, preferibilmente più di uno).
  - Contesti di realtà: solo su richiesta del docente, ma l'agente può proporli.
  - Quiz: numero di alternative per item (4 di default, modificabile).
  - Schede di materia: revisione della bozza degli obiettivi minimi.
- **Non richiedono domande al docente**
  - Regole didattiche eseguibili, tempi e margini, livelli di difficoltà, qualità delle evidenze, non riuso dei dati, statistiche, privacy e ID neutri, laboratorio, correttore, glossario, fonte unica delle regole, struttura dei file, griglia stampata, banco di prova.

## Fase 0 – Migrazione da XLSX a ODS

- **Passare da XLSX a ODS** [Domande: sì, solo una conferma]
  - Obiettivo: tutti i file tabellari generati dalla skill diventano `.ods`, con i nomi dei file aggiornati.
  - Interventi
    - Scegliere la libreria di scrittura/lettura ODS (valutare `odfpy`, `pandas` con motore `odf` o conversione con `soffice` quando presente). Verificare di poter riprodurre: tema scuro `#1C1C1C`, validazioni dei dati, formattazione condizionale, formule di somma e controlli di `registro_xlsx.py`.
    - Rinominare i moduli e i comandi (`registro_xlsx.py`, `domande_xlsx.py`) con nomi neutri rispetto al formato, aggiornando richiami, documentazione e tabelle dei comandi.
    - Rigenerare in ODS registro evidenze, `domande.ods`, `analisi.ods`, `insufficienti.ods` e ogni altro file tabellare.
    - Lettura di compatibilità: gli script continuano a leggere gli XLSX già generati, in sola lettura, senza mai riscriverli.
    - Comando di migrazione che rigenera gli ODS dai dati esistenti e rinomina i vecchi XLSX aggiungendo il suffisso `_DEPRECATO` al nome, dopo conferma.
    - Estendere `cartelle.py migra` e `cartelle.py verifica` per riconoscere sia ODS sia XLSX `_DEPRECATO`.
    - Aggiornare i test (`test_livelli.py`, `test_statistiche.py` e gli altri che toccano Excel) e rigenerare gli esempi.
  - Domande al docente: una sola, prima di rinominare i vecchi XLSX nelle sue cartelle.

## Fase 1 – Fondamenta (dati strutturati, glossario, regole, brief)

- **Glossario e terminologia unica** [Domande: no]
  - Creare `references/glossario.md` con termini canonici e sinonimi vietati; un lint segnala i sinonimi vietati nei riferimenti e nei documenti generati.
  - Termini canonici
    - **profilo classe**: basso, medio, alto.
    - **livello cognitivo** (1, 2, 3): il livello della richiesta, definito sotto.
    - **accesso (A)**: evidenza di accesso al proprio livello (`1A`, `2A`, `3A`).
    - **fascia di prestazione**: non acquisita, iniziale, base, intermedia, avanzata.
    - **studente soglia**: sostituisce lo «studente Base» della calibrazione.
    - **difficoltà di calcolo** (0–4): resta solo per la tabella dei criteri di calcolo; il termine «difficoltà» non si usa più per i livelli 1/2/3.
  - Definire i sinonimi di esercizio/punto/richiesta/quesito/item e di versione/fila/variante/standard/derivata/ridotta/adattata, scegliendo un termine per concetto.
  - Migrazione netta (nessun alias retrocompatibile): rinominare riferimenti, campi JSON, script, esempi e test; se un nome di campo cambia, migrare i file esistenti con `cartelle.py migra`.

- **Livelli cognitivi: definizione unica e operativa** [Domande: no]
  - Definire in un solo punto i tre livelli
    - **Livello 1**: risolvere problemi semplici in situazioni note.
    - **Livello 2**: risolvere problemi complessi in situazioni note.
    - **Livello 3**: risolvere problemi complessi in situazioni nuove.
  - Percentuali di riuscita attese in media: livello 1 il 90%, livello 2 l'80%, livello 3 il 20%. Sono un riferimento per la taratura (vedi statistiche), non un criterio di assegnazione.
  - Tabella di assegnazione «tipo di azione → livello di default, eccezioni» come dato, usata da `check` per proporre o segnalare il livello di una richiesta.
  - Regole sui livelli dell'evidenza
    - Il livello di un'evidenza può essere qualsiasi (non vincolato a ±1 rispetto al punto della scaletta).
    - Una evidenza di accesso (A) può valere più dell'azione completa dello stesso punto.
    - Nessuna colonna «Motivo livello» nel foglio del registro.
    - Il vincolo «ogni A almeno il 30% del proprio livello» resta bloccante.
    - Quote vincolanti invariate: livello 1 tra 20 e 25%, livello 3 tra 10 e 20%; per ogni esercizio una A per livello presente e una non A per i livelli 2 e 3.

- **Fonte unica delle regole e fine delle duplicazioni** [Domande: no]
  - Un file dati separato contiene le regole (per esempio COM, tetti, quote, livelli, notazioni per classe). Le schede di materia e i riferimenti lo richiamano per ID invece di ripeterlo.
  - Le schede di materia diventano file generati da dati (vedi punto successivo), non più modificati a mano.
  - La sequenza vettoriale a sette passi e lo studio di funzione vivono in un solo punto, richiamati per sigla.
  - ID delle regole in italiano, per esempio `REGOLA-COM-01`.
  - Test che segnala frasi lunghe duplicate fra `references/`, `docs/` e `README.md`, e che verifica `diff AGENTS.md CLAUDE.md` vuoto.
  - Correggere le divergenze note: tetto COM 10% per esercizio ovunque (non più «5% sul totale» nelle schede di 1ª e 2ª), e la frase «CVD al termine di una dimostrazione» presente per errore nelle schede di fisica.

- **Schede di materia come dati e guida di contenuto** [Domande: sì, revisione della bozza]
  - Formato: YAML, un file per materia e classe. È leggibile da un LLM, modificabile a mano e parsabile da script; da ogni file si genera automaticamente la scheda Markdown di lettura. Gli script leggono lo YAML.
  - Campi per ogni argomento: sigla, nome, prerequisiti, obiettivi minimi (2–5 voci osservabili), richieste tipo per livello con esempio di consegna, errori tipici, tempo tipico, ricetta di calcolo, contesti di realtà, vincoli di peso (`max_punti`, `max_percentuale`, gruppo di tetto condiviso).
  - Rimuovere l'ID numerico dagli argomenti (non serve a nulla): la sigla è l'unico identificatore. Aggiornare `cartelle.sigle_schede` di conseguenza.
  - Gli **obiettivi minimi** sono quelli contrassegnati con asterisco alla fine nel file `PROGRAMMAZIONI.docx` presente nella radice del repository. Lo script di importazione li estrae; il docente rivede la bozza.
  - Ordine di lavoro: matematica 3ª, 4ª, 5ª; poi fisica (3ª, 4ª, 5ª); poi fisica 2ª; poi matematica 2ª; infine la classe 1ª (matematica e fisica).
  - Errori tipici: alimentano automaticamente i distrattori dei quiz (`calc_varianti.domanda`, `errori_tipici`) e i criteri del correttore.
  - Completare le ricette di calcolo mancanti (22 sigle) con ricette minime e test; correggere i criteri mancanti (ellisse, iperbole, parabola in 3ª, onde, condensatori).
  - Domande al docente: solo revisione della bozza degli obiettivi minimi ricavati dal file del programma, scheda per scheda.

- **Brief strutturato, valori predefiniti e approvazioni verificabili** [Domande: sì]
  - Input del brief: **foglio ODS** (`brief.ods`) con tutti i parametri, tipo, valori ammessi, default e stato (obbligatorio, da chiedere, non chiedere). L'agente non deve inventare i campi: li legge dal foglio.
  - `progetto.py brief verifica`: elenca in un solo messaggio i campi mancanti, con codice di uscita dedicato per «decisione pendente» e uscita JSON con le domande. Tutti gli script accettano `--batch` (nessuna domanda interattiva).
  - Estendere `stato`/`prossima_azione` per restituire in JSON fase, documento da approvare, decisioni pendenti e comando successivo.
  - `approvazioni.json`: registra revisione (sha256), data ed esito. `progetto.py approva` rifiuta se manca. L'approvazione è sempre richiesta; si può saltare solo con delega esplicita del docente, registrata nel file con il campo `delega`.
  - **Decisioni sempre obbligatorie (chieste al docente)**: livello classe, programma svolto, durata, approvazione della scaletta, approvazione del registro.
  - **Default delle altre decisioni (non chieste)**: granularità alta, nessun risultato intermedio, solo calcolatrice scientifica, ARG globale, COM globale separata solo quando serve, livelli osservabili esclusi, nessuno svolgimento per gli studenti, nessuna calibrazione dello studente soglia.
  - Tabella unica «decisione, default, quando chiedere» generata da un solo file dati e richiamata da `SKILL.md`.

- **Scaletta strutturata, completa e verificabile (in Markdown)** [Domande: no]
  - La scaletta resta Markdown, approvata dal docente così com'è, ma ha una tabella a struttura fissa per punto con: id del punto, consegna, obiettivo, sigla, livello (1/2/3), dipendenze, figura, supporti, tre tempi (vedi sotto).
  - `progetto.py scaletta verifica` legge la tabella e controlla
    - quote dei livelli 1/2/3 negli stessi intervalli del registro (livello 1 tra 20 e 25%, livello 3 tra 10 e 20%);
    - copertura degli argomenti confermati;
    - dipendenze senza dato fornito;
    - somma dei tempi con Python e margine.
  - Generare dalla scaletta uno scheletro del registro (un'evidenza candidata per azione, con indicatore suggerito) da completare.
  - Collegare id del punto e id delle evidenze per segnalare richieste senza evidenza prima del correttore.
  - Tre tempi per punto (sostituiscono le sei componenti): **comprensione della richiesta** (obbligatorio), **svolgimento fino alla soluzione** (obbligatorio), **riflessione sul risultato e controllo** (opzionale).

## Fase 2 – Controlli eseguibili, tempi, livelli, evidenze

- **Regole didattiche eseguibili** [Domande: no]
  - Estendere `check` con un gruppo «regole didattiche», con severità errore o avviso e output JSON (id regola, posizione, correzione suggerita).
  - **Bloccano (errori)**: quote di livello, tetti per argomento, somma 1000, ID consecutivi, verbi vietati, evidenze quasi uguali, limite COM per esercizio, tetti dei punti per esercizio (vedi tempi).
  - **Avvisano**: lunghezza delle descrizioni, leggibilità, notazioni, evidenze con più di due azioni.
  - **COM**: massimo 10% del punteggio dell'esercizio. «Senza grafici e tabelle» vale solo per i grafici e le tabelle costruiti dallo studente; figure e tabelle date dal testo non contano.
  - **Tetto per i fasci di rette**: vale solo se la prova comprende anche altri argomenti.
  - Tabella `vincoli_argomento` (letta dallo YAML delle schede) usata da `registro` al posto delle frasi in prosa.
  - `prova_lint.py` sul TeX di prova, correttore e svolgimento: notazioni per classe (niente `arc` prima della 4ª, niente versori, intervalli solo in 5ª, `\norma{F}`), virgola decimale, unità, scritte di fila o materia, soluzioni nei commenti.
  - Il lint è agganciato a `compila.py` e a `genera_esempi.py`: gli esempi non conformi fanno fallire la generazione. Correggere gli esempi esistenti che violano oggi le regole.

- **Stima dei tempi riproducibile e proporzionata ai punti** [Domande: sì, solo per le adattate]
  - `tempi_standard.json`: minuti per tipo di azione (lettura per 100 parole, scrittura, calcolo per difficoltà di calcolo 0–4, figura, controllo) per profilo classe.
  - `progetto.py tempi NN_NOME V`: calcola stima e margine dalla tabella della scaletta.
  - Tempo stimato riferito allo **studente medio**.
  - **Margine minimo**: 15% per classe media, 20% per classe bassa, 10% per classe alta; sotto soglia è un errore bloccante.
  - **Pesi**: un esercizio può valere al massimo il 40% dei punti. Controllo di coerenza peso/tempo per esercizio (scarto in punti percentuali, avviso).
  - **Soglia di sufficienza strutturale**: i punti delle richieste di livello 1 e 2 sommati devono dare almeno 600 su 1000 (controllo esplicito, anche se oggi le quote lo garantiscono, per proteggere da quote modificate).
  - Contatori di parole e di passaggi (con `sympy`) come stima di lettura e calcolo.
  - Campo facoltativo per il tempo reale osservato, usato per tarare i moltiplicatori (se il docente lo fornisce).
  - **Prove adattate**: il fattore di tempo per lettura e scrittura più lente non ha valore predefinito. Va sempre chiesto al docente per ogni prova adattata e registrato in `progetto.json`. [Domanda sì]

- **Livelli: coerenza con la scaletta e peso dell'accesso** [Domande: no]
  - Controllo di coerenza fra livello della richiesta nella scaletta e livello delle evidenze del punto: segnalazione come avviso delle inversioni per esercizio (non è bloccante, perché ogni livello è ammesso).
  - Calibrazione dello studente soglia automatica: punteggio simulato per tre profili (solo livello 1; livello 1 più metà del livello 2; livello 1 più livello 2) con confronto con 600.
  - Nessuna regola che impedisca a un'evidenza A di pesare più dell'azione completa; il peso dell'accesso è un dato che il docente decide.

- **Qualità delle evidenze** [Domande: no]
  - Catalogo di azioni osservabili per indicatore e argomento (verbo, oggetto, criterio di riuscita) da cui l'agente sceglie.
  - Lint sulle descrizioni: primo verbo ammesso, terza persona, al massimo due azioni, lunghezza, similarità elevata fra evidenze dello stesso esercizio, verbi vietati («Riconosce», «Individua» e simili, non osservabili).
  - **Doppio conteggio vietato**: ogni evidenza COM dichiara l'aspetto valutato (unità, operatori, grafico, figura); due COM sullo stesso aspetto nello stesso esercizio sono errore. Regola generale: una COM per esercizio; COM globale solo con conferma esplicita.
  - Divieto di descrizioni generiche («ordine e leggibilità») nelle COM: il controllo segnala le formule estetiche.
  - **Sequenza a sette passi** (disegno, riferimento, scomposizione, equazioni per asse, segni, ecc.): obbligatoria solo nei problemi con vettori 2D. Il controllo verifica che ogni passo abbia un'evidenza o una nota di esclusione.
  - Campo `alternative` nel JSON delle evidenze e controllo dell'esistenza dell'esito equivalente (due vie di calcolo con `calcoli`).

- **Non riuso dei dati e prove per assenti** [Domande: no]
  - Registro `_storico/dati_usati.json` per anno scolastico (non pluriennale) con numeri, punti e parametri di ogni versione somministrata.
  - Prova per assenti: sempre diversa da ogni versione già svolta, nei dati e nella struttura, in modo che non siano riconoscibili pattern (stessa sequenza di richieste, stessi segni o ordine, stessa figura). Nessuna sovrapposizione numerica sui dati di apertura, escluse costanti banali (0, ±1, 2). Controllo bloccante.
  - `cerca_dati --escludi-storico`, e confronto con tutte le versioni già somministrate, non solo con la prova originale.
  - Similarità lessicale (n-grammi) fra i testi, con soglia più severa per le prove per assenti.
  - File parallele A/B: nessun vincolo sul tipo di risultato (natura razionale o irrazionale, numero di casi); l'equivalenza resta misurata da `confronta_onere`.
  - Tabella obiettivo → punto originale → punto derivato generata dai dati.
  - Le versioni adattate non entrano nello storico.

## Fase 3 – Recupero, quiz, laboratorio, correttore, privacy, statistiche, consegne

- **Recupero: definizione di NR/PR/R, prove per gruppi e legame con le lacune** [Domande: sì, gruppi per studente, durata e numero di esercizi]
  - Definizioni in `griglia_valutazione.md`: **NR** non recuperato; **PR** parzialmente recuperato (voto 5); **R** recuperato (voto 6).
  - Il recupero è superato **per argomento** (nessuna soglia complessiva).
  - **Assegnazione per gruppi di argomenti**: il docente specifica i gruppi di argomenti che ciascuno studente deve recuperare (anche a partire dall'analisi del registro online). Gli studenti con lo stesso insieme di argomenti formano un gruppo a cui viene assegnata una prova specifica (`REC1`, `REC2`, ...).
  - **Esercizi in comune e personalizzati**: quando più gruppi condividono uno stesso argomento, le relative prove utilizzano esercizi in comune quando possibile, affiancati da esercizi personalizzati per gli argomenti specifici del gruppo.
  - **Durata delle prove personalizzate**: ogni prova di gruppo ha una durata dedicata di **60, 90 o 120 minuti**, con verifica dei tempi e del margine rispetto alla durata scelta.
  - Per ogni obiettivo minimo da 1 a 3 evidenze minime con descrittori NR/PR/R, ricavate dagli obiettivi minimi delle schede.
  - Numero di esercizi per argomento: nessuna regola fissa; preferibilmente più di uno, adattabile caso per caso. L'agente propone e chiede al docente.
  - Esercizi di recupero molto simili a quelli già assegnati (stesso tipo, stessa struttura) per facilitare il recupero, ma non identici: dati e contesto diversi, con controllo di non riuso dei dati.
  - Campo `lacuna` per ogni esercizio, derivato dall'analisi del registro online.
  - Il **registro del recupero non si genera mai**: nessun file di evidenze per le prove di recupero. Rimuovere dai riferimenti, dalle opzioni e dagli esempi ogni passaggio che lo prevede o lo suggerisce.
  - Report anonimo post-recupero con esiti per argomento.

- **Quiz: qualità degli item e coerenza delle regole** [Domande: sì, numero di alternative]
  - Indicatori ANA/SVI/ARG/COM obbligatori su ogni item, con mappa item → indicatore dichiarata.
  - «Nessuna delle precedenti» e «tutte le precedenti»: ammesse in base all'item; eliminare la contraddizione fra `Alternative fisse` e il divieto generale riscrivendo le due regole in una sola.
  - Alternative: 4 di default, con possibilità di modifica da parte del docente; 3 nei casi particolarmente complessi, 5 in quelli particolarmente semplici, 2 per vero/falso. Ogni item può avere un numero diverso di alternative. L'agente propone e chiede in caso di dubbio.
  - **Conversione del punteggio in decimi** con passo 0,25 (per esempio 7,25 è 7+); sufficienza a 6 (accettato anche 6−). Sostituisce la soglia 0,58 ereditata; `conversione_voto.py` resta l'unico punto di conversione.
  - Checklist automatica: una sola risposta corretta, lunghezza simile, assenza di assoluti, omogeneità dimensionale (`calc_fis.verifica_dimensioni`), distrattori distinti.
  - Distrattori da errori tipici delle schede (non da trasformazioni meccaniche), escludendo operazioni dimensionalmente incoerenti.
  - Controllo dei casi limite sulle domande qualitative (v=0, k=0, caso degenere) per segnalare item con due risposte difendibili.
  - Scala unica dei livelli (1/2/3) al posto della «difficoltà attesa» facile/media/difficile.

- **Laboratorio di fisica: registro e controlli** [Domande: no]
  - Nuova opzione `--griglia laboratorio`: cinque voci con massimi di default 200/300/200/200/100.
  - Evidenze da 1 a 50, come per lo scritto, collocate dentro le cinque voci; `check`, `update`, importazione e statistiche funzionano come per lo scritto.
  - Descrittori NR/PR/R per le cinque voci come dato.
  - Tre tipologie di prova: relazione su dati forniti, relazione su dati misurati, relazione su esperienze qualitative.
  - Strumenti di analisi ammessi in prova: tutti (software di regressione, foglio di calcolo, altro).
  - Dati sintetici con `calc_lab` (outlier, errore sistematico, strumenti diversi) per prove e soluzione di riferimento.
  - Collegamento tra sigle `lab*` delle schede e voci della griglia.

- **Correttore** [Domande: no]
  - Per ogni punto con più metodi validi, `alternative` obbligatorie e verificate con due vie di calcolo.
  - Livelli osservabili **esclusi di default**, inclusi su richiesta del docente.
  - Dipendenze esplicite fra evidenze (quale eredita l'errore di quale) con regola di errore trascinato associata.
  - Errori tipici facoltativi: nessuna evidenza deve averne almeno uno.
  - Nessuna pagina di istruzioni per colleghi.

- **Privacy: ID neutri per le prove adattate e soglia minima nelle statistiche** [Domande: no]
  - Le versioni adattate usano il suffisso `_ADATTATA`, eventualmente numerato (`A_ADATTATA`, `A_ADATTATA2`). `progetto.py versione` rifiuta sigle che contengono DSA, BES, PDP e simili. Migrare gli esempi esistenti.
  - La mappa «ID → tipo di adattamento» resta solo in locale, fuori da qualsiasi cartella condivisa e non versionata.
  - `n_min` = 15 alunni: sotto soglia le statistiche per versione si accorpano alla versione di origine o si omettono, con avviso esplicito in `report_classe.md`.
  - Le versioni adattate non compaiono nello storico (`chiudi-prova` non scrive righe per esse).
  - `cartelle.py verifica` segnala parole sensibili nei nomi dei file e nei JSON.

- **Statistiche e taratura** [Domande: no]
  - Sostituire «debole sotto il 60%» con lo scostamento dall'atteso per livello (90%, 80%, 20%).
  - Confronto tra le file A/B come versioni parallele (non come prove successive): differenza fra medie e dimensione dell'effetto. Con classi di circa 20 studenti e file di circa 10 alunni, il test è debole: la tolleranza è quindi indicativa. Avviso di non equivalenza se la dimensione dell'effetto standardizzata è almeno 0,8; nota fra 0,5 e 0,8; solo dati descrittivi se una fila ha meno di 8 alunni.
  - Le statistiche delle prove scritte non alimentano una banca (la banca resta solo per i quiz).
  - `chiudi-prova` può produrre una proposta di revisione delle evidenze segnalate.

- **Formulazione delle consegne** [Domande: sì, solo per i contesti]
  - Glossario minimo e **aperto** dei verbi di comando (verbo, output atteso, indicatore tipico), estendibile volta per volta; `prova_lint` segnala i verbi fuori elenco come avviso, non come errore.
  - Indice di leggibilità (Gulpease) calcolato sul testo senza formule, con soglie per anno in funzione dell'età (14–15 anni in 1ª, 18–19 in 5ª): 1ª ≥ 55, 2ª ≥ 52, 3ª ≥ 48, 4ª ≥ 45, 5ª ≥ 42. Violazione = avviso.
  - Contesti di realtà **su richiesta** del docente; l'agente può proporli. Checklist: dati plausibili (`calc_fis`), unità, informazioni sufficienti, nessun indizio sulla soluzione, nessun riferimento a persone o luoghi reali.
  - La richiesta ARG non deve essere sempre esplicita nella consegna.

- **Griglia stampata sulla prova** [Domande: no]
  - Nessuna modifica obbligatoria. Restano la griglia N/Q/S/D/B/O e la casella «Voto» in calce.
  - Gli studenti non vedono il peso dei quesiti.
  - Facoltativo: istruzioni iniziali (strumenti, formulario) generate dal brief; l'impostazione si deriva dal brief già esistente e non richiede domande ulteriori.

## Fase 4 – Verifica complessiva e riorganizzazione

- **Banco di prova automatico** [Domande: no]
  - Set di 3 brief diversi in totale, differenti per materia, classe, durata, profilo e argomenti, con asserzioni su lint, tempi, quote, copertura e non riuso dei dati.
  - Punteggio di conformità per esecuzione e conteggio delle violazioni per regola, per individuare le istruzioni che l'agente ignora.
  - Soglia di accettazione: 0 errori bloccanti, nessun limite agli avvisi.
  - Integrazione in `genera_esempi.py`: gli esempi falliscono se non conformi.
  - Casi di riferimento minimi (scelti volutamente diversi): matematica 1ª (equazioni), matematica 3ª (rette e circonferenza), matematica 5ª (limiti e derivate), fisica 2ª (cinematica), fisica 3ª (urti, con vettori 2D), laboratorio (pendolo).

- **Struttura dei file di riferimento e costo di contesto** [Domande: no]
  - Rinumerare le sezioni dei riferimenti (oggi con salti) e aggiornare i link e le ancore di `SKILL.md`; un test verifica che i link restino validi.
  - Limite di 4.000 token per file di riferimento; separare per fase (regole come dati, procedura come checklist, comandi come tabelle).
  - Indice generato «comando → sezioni da leggere → token» e test che segnala i file sopra soglia.
  - Celle lunghe delle tabelle trasformate in regole atomiche con ID in italiano, una per riga.

## Ordine di attuazione

- Fase 0: migrazione a ODS (tocca nomi e formati di tutto il resto, va fatta per prima).
- Fase 1: glossario, livelli, fonte unica delle regole, schede come dati, brief, scaletta.
- Fase 2: regole eseguibili, tempi, livelli, evidenze, non riuso dei dati.
- Fase 3: recupero, quiz, laboratorio, correttore, privacy, statistiche, consegne, griglia.
- Fase 4: banco di prova, riorganizzazione dei file.

## Punti da confermare e domande per l'agente che implementa il piano

Prima di avviare ciascuna fase o quando emergono scelte non univoche, l'agente deve confrontarsi con l'utente e **proporre un brainstorming quando necessario**. Di seguito le domande aperte da sottoporre all'utente:

- **Ordine di attuazione**: confermare l'ordine sopra o indicare eventuali anticipazioni.
- **Fase 0 – Libreria ODS e formattazione**: se nessuna libreria Python (`odfpy`, `pandas`) riproduce fedelmente il tema scuro `#1C1C1C`, le validazioni dei dati e la formattazione condizionale attuali, preferisci usare `soffice` in conversione o semplificare la formattazione nativa?
- **Fase 1 – Glossario e scelta dei termini canonici**:
  - Confermi che nel glossario il termine per 1/2/3 è «livello cognitivo» e che «difficoltà» resta solo per il calcolo (0–4)?
  - Tra i sinonimi oggi presenti (`esercizio`/`punto`/`richiesta`/`quesito`/`item` e `versione`/`fila`/`variante`/`standard`/`derivata`/`ridotta`/`adattata`), quali termini canonici vuoi adottare ufficialmente e quali vanno vietati?
- **Fase 1 – Schede YAML e obiettivi minimi**: quali eventuali modifiche o integrazioni vuoi apportare alle bozze degli obiettivi minimi estratti da `PROGRAMMAZIONI.docx` prima di generare le schede definitive?
- **Fase 2 – Regola dei 600 punti**: confermi l'interpretazione «le richieste di livello 1 e 2 sommate valgono almeno 600/1000», oppure intendi un altro criterio?
- **Fase 2 – Tempi standard (`tempi_standard.json`)**: confermi i valori iniziali di lettura, scrittura, calcolo, figura e controllo per profilo classe, o vuoi tararli insieme su qualche tua verifica passata?
- **Fase 3 – Recupero personalizzato per gruppi**:
  - In quale formato preferisci fornire l'abbinamento «studente (codice anonimo) → gruppo di argomenti da recuperare» (es. foglio ODS dedicato, tabella nel brief o integrazione diretta dell'output di `registro_online.py`)?
  - Quando due gruppi hanno durate diverse (es. 60 minuti e 120 minuti) ma condividono un argomento, gli esercizi in comune devono avere identico peso/tempo oppure è ammesso adattare il numero di esercizi personalizzati attorno al nucleo comune?
  - Come preferisci gestire la scelta della durata (60, 90 o 120 minuti) per ogni gruppo: proposta automatica dallo script in base al numero di argomenti/esercizi con tua conferma, oppure scelta manuale iniziale gruppo per gruppo?
- **Fase 3 – Laboratorio di fisica**: confermi i massimi di default `200/300/200/200/100` per le cinque voci della griglia di laboratorio e i relativi descrittori `NR/PR/R`?
- **Fase 3 – Soglie di leggibilità e tolleranze statistiche**: confermi i valori proposti per l'indice Gulpease e per le soglie campionarie (`n_min = 15`, `< 8` alunni per fila), da tarare poi sui primi risultati reali?
- **Fase 4 – Banco di prova automatico**: vuoi aggiungere altri casi di riferimento oltre ai sei elencati (es. prove di recupero multi-gruppo o classi/argomenti specifici)?
