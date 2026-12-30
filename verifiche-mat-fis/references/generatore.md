# Generatore di verifiche

Progetta con §1–2; genera con §3 dopo l'approvazione; §4 revisioni; §5–6 versioni e recuperi; [adattate](adattate.md) per le prove adattate.

## 1. Contesto e parametri

Il docente dà materia, anno, argomenti e vincoli noti. Identifica comando, materia e anno; proponi subito gli argomenti predefiniti della scheda; recupera preferenze e fase con `stato`. Non ripetere approvazioni della stessa revisione.

Chiedi insieme i parametri mancanti decidibili subito: nuclei da verificare o escludere, programma dell'anno già svolto, durata effettiva, livello della classe (basso, medio o alto: obbligatorio, mai presunto), struttura e tipo di punti, strumenti, griglia in calce (competenze, esame di matematica, esame di fisica, esame misto, laboratorio, recupero o nessuna).

Chiedi se servono prove adattate (meno tempo, BES inclusi DSA, esigenze combinate) solo se non già chiarito. Annota il bisogno e approfondiscilo dopo l'approvazione della versione di base ([adattate](adattate.md)). Mai chiedere dati identificativi, diagnosi documentate o nomi.

## 2. Scaletta

Usa gli argomenti confermati o personalizzati, ciascuno con un ID stabile; non dedurre dall'elenco che il programma sia stato svolto. Una sigla sta in una sola verifica per classe e materia ([REGOLA-ARG-02](regole.md#regola-arg-02--una-sigla-argomento-in-una-sola-verifica)). Adatta argomenti e difficoltà alla classe.

- **Formato di matematica in 3ª, 4ª e 5ª** (almeno 100 minuti): un esercizio in 3 o 4 punti e 3 o 4 esercizi a domanda singola, senza sottopunti, salvo esigenze diverse del docente.
- **Punti dipendenti**: chiedi se fornire risultati intermedi per permettere di proseguire e attendi la scelta, salvo preferenza già data. Registra quali risultati fornire e in quali punti; non inserirli in automatico.
- **Supporti**: proponi sempre costanti e formule dai [supporti della prova](supporti_prova.md) e attendi la scelta esplicita delle voci o il rifiuto: l'approvazione generica della scaletta non vale. Registra contenuti, valori e versioni destinatarie; riusa una scelta già espressa per gli stessi contenuti e versioni.
- **Figure**: indica nella scaletta quelle che fanno parte della consegna e che informazioni mostrano. Per un problema di realtà valuta uno schema o un'illustrazione che renda riconoscibile la situazione. Generazione e verifica: [guida alle figure](figure.md).

Salva `scalette/scaletta_<V>.md`: tabella a struttura fissa, una riga per esercizio e per punto: `ID | Consegna | Obiettivo | Sigla | Livello | Minimo | Dipendenze | Figura | Supporti | Comprensione | Svolgimento | Controllo`.
- Riga di un esercizio con punti: senza tempi.
- `Livello`: un solo valore, 1, 2 o 3.
- `Minimo`: «sì» se sono minimi (colonna Minimo della scheda) sia l'argomento del punto sia quello principale dell'esercizio, altrimenti «no». Pianifica perché nel registro le evidenze «sì» valgano almeno il 60% del totale ([REGOLA-MIN-01](regole.md#regola-min-01--obiettivi-minimi-almeno-il-60-del-totale)); `verifica` avvisa sotto il 60% dei minuti su minimi.
- `Dipendenze`: ID da cui il punto dipende; «(dato)» se il risultato è fornito. Senza dato, `verifica` avvisa che l'errore si trascina.
- Tempi in minuti: comprensione e svolgimento obbligatori, controllo facoltativo.
- Chiusura: «Stima N min. Disponibili D min. Margine M min.».
- Un punto può comprendere evidenze di livelli diversi. 1A, 2A, 3A sono riservati al [registro](registro_evidenze.md#3-livelli-delle-evidenze). Usa le [diciture concordate](progetto.md#preferenze).

Lancia `progetto.py scaletta verifica NN_NOME V`: errori (exit 1) su tabella, livelli, sigle, dipendenze, somma dei tempi e argomenti confermati nel brief; avvisi su quote dei livelli (REGOLA-LIV-01) e punti senza evidenze. Dopo l'approvazione `progetto.py scaletta scheletro NN_NOME V` scrive `controlli/scheletro_<V>.json`: un'evidenza candidata per punto (id punto ↔ `Esercizio` e `Punto/gruppo` dell'evidenza), da completare con `Max`; `Minimo` è già copiato dalla scaletta.

### Stima dei tempi

Per ogni versione (anche quiz, parametriche, adattate, recuperi) distingui disponibilità (`durata_minuti`) e stima. Senza consegne complete scrivi «stima in sospeso». Risolvi il testo con metodi, strumenti e supporti della classe; per punto motiva i minuti di comprensione, svolgimento e controllo; conta una volta le attività comuni; somma con Python. Solo dopo confronta con la disponibilità e dichiara il margine.

Versione per assenti: registra `--tipo assenti` e lancia `python3 scripts/storico_dati.py controlla NN_NOME V` ([REGOLA-STO-01](regole.md#regola-sto-01--dati-non-riusati-nelle-versioni-per-assenti), [STO-02](regole.md#regola-sto-02--testo-diverso-nelle-versioni-per-assenti)): blocca numeri o testo già usati nell'anno.

`progetto.py tempi NN_NOME V` dà: stima per lo studente medio; margine minimo per classe ([REGOLA-TEM-01](regole.md#regola-tem-01--margine-minimo)); fattore di tempo delle versioni ridotte o adattate, da chiedere al docente e registrare con `progetto.py versione … --fattore-tempo` ([TEM-02](regole.md#regola-tem-02--fattore-di-tempo-delle-prove-adattate)); coerenza fra peso e tempo ([TEM-03](regole.md#regola-tem-03--coerenza-fra-peso-e-tempo)). I minuti per tipo di azione sono in `references/tempi_standard.json`; il tempo realmente impiegato si registra con `--tempo-osservato` per tararli.

Dopo ogni modifica rileggi tutto (dati, figure, dipendenze, supporti) e ristima da zero senza consultare i vecchi tempi. Conserva solo attività identiche e indipendenti dalla modifica. Vietati proporzioni, distribuzione del residuo, sottrazioni dal totale precedente. Cambiare solo la disponibilità cambia solo il margine. Una seconda dimostrazione impone il riesame completo. Ripeti sul testo definitivo. Se sfori: proponi tagli concreti, ristima, chiedi l'approvazione della nuova scaletta prima di proseguire.

Mostra il file. In chat: revisione, modifiche, scelte aperte. Se la scaletta riporta già contenuti esatti e versioni destinatarie dei supporti, chiedi nello stesso messaggio due conferme esplicite: supporti e revisione mostrata. Se la scelta cambia la revisione, mostra la scaletta aggiornata. Registra la conferma nel [progetto](progetto.md#file-di-progetto). Presenta prima versione di base e versioni parallele. La versione di base approvata può essere generata prima di progettare gli adattamenti.

## 3. Generazione

Parti dal [modello canonico](../assets/modello_verifica.tex): struttura, macro e box delle consegne invariati. Applica [LaTeX](latex.md#regole-comuni), [calcoli a due vie](calcoli.md#1-flusso) e revisione linguistica. Ristima dal testo finale. Registra [traccia e figure](progetto.md#traccia). [Compila](latex.md#compilazione), controlla PDF e testo estratto, consegna entrambi i formati. Registra nel progetto supporti e risultati intermedi concordati, anche per il passaggio al correttore.

Verifica breve di 3ª sulla retta: puoi usare il [flusso parametrico locale](rette_parametriche.md) per scaletta, prova, versioni, evidenze e correttore.

### Vincoli del documento

- Consegne pronte da fotocopiare, senza soluzioni, svolgimenti o risultati, neanche nei commenti. Eccezioni: supporti confermati e risultati intermedi concordati per i punti dipendenti, dati come disponibili.
- Bianco, nero e grigi. Nessuna materia, titolo o versione (solo i recuperi hanno `\titolorecupero`). Testate vuote e identificativi dello studente su riga aperta. Tipografia, numerazione, tabella e griglia concordata del template. Il box iniziale cambia solo su richiesta esplicita. OpenDyslexic: [regole di compilazione](latex.md#compilazione).
- Prove compatte su fogli protocollo a parte: esercizi di seguito, senza righe, riquadri o spazi per rispondere (eccezioni: quiz e schede di laboratorio da completare). Minor numero di pagine compatibile con grafici e figure leggibili.
- Grafici: assi orientati, scale e simboli leggibili, griglia sottile `gray!30`, curve nere o tratteggiate in grigio scuro, spessore `1.2pt`. Ingrandisci le figure con lo spazio risparmiato; affiancale al testo se migliora l'impaginazione.
- [Supporti e identificativi](supporti_inserimento.md#inserimento-e-allineamento) insieme in fondo, dopo l'unico `\vfill` della prova.

## 4. Revisioni

Con `rivedi-prova` leggi `stato`, identifica versione e revisione. Riprendi le scelte note senza nuova intervista. Mostra in chat solo il cambiamento, prima e dopo. Riesamina l'intero testo (§2); segnala l'impatto su dipendenze, tempi, figure, calcoli, registro e versioni ridotte o adattate. Scaletta e TeX approvati restano intatti finché il docente esamina la proposta. Dopo la conferma della nuova scaletta completa: salvala, registra l'approvazione, rigenera solo i prodotti interessati. Modifiche manuali: segui [traccia](progetto.md#traccia).

## 5. Versioni parallele

Chiarisci solo la finalità mancante. Versioni parallele e ridotte sottoinsieme restano nella cartella della prova; **versione per assenti, adattate, ridotte non sottoinsieme (`--non-sottoinsieme`) e prove di altri giorni vanno in una nuova cartella numerata** ([cartelle §1](cartelle.md#1-regola)). Versioni parallele: dati o contesti isomorfi. Riduzioni: [adattate](adattate.md).

**Versione per assenti, anche con adattamenti.** Presumi noti traccia e svolgimento. Estrai per obiettivo conoscenze, abilità, competenze, autonomia, difficoltà e profondità. Parti dalla sintesi, non dalla sequenza originale. Cambia situazione, informazioni disponibili, incognite e legami fra punti; scegli contesti familiari. Esempio: dalla ricezione simultanea presso una stazione ricava il luogo delle posizioni ammissibili.

Risolvi entrambe le prove. Mostra al docente, per obiettivo, dove è verificato e quale decisione richiede ora. Confronta carico e durata (§2). Togli nomi e numeri: se parole, figura o ordine dei punti rivelano ancora i passaggi, riscrivi prima dell'approvazione. Il solo confronto numerico non basta. Il flusso generale vale anche se A viene da `rette.py`.

Verifica con Python dati, domini, unità e risultati di ogni versione; script in `calcoli/`. Proponi i dati della variante con `calc_varianti.cerca_dati` e confronta il carico di calcolo con `confronta_onere` ([calcoli](calcoli.md#3-moduli)). I file di ogni versione hanno suffisso `_<V>` ([cartelle](cartelle.md#2-percorso-non-quiz-tipo-prova)): scalette in `scalette/`, prove in `prove/`; ID versione neutri; versione, materia e titolo non compaiono nelle prove stampate. I risultati intermedi seguono l'eccezione concordata. Riusa le scelte sui supporti già confermate per le versioni coperte; per aggiunte o modifiche mostra il nuovo elenco e attendi conferma. Aggiorna valori e risultati in tutte le versioni pertinenti; conserva le associazioni fra punti originari e derivati. Registra nel progetto versione di base, durata, font e revisione.

Rigenera le figure che dipendono da dati o contesto modificati. Confronta le informazioni ricavabili da ciascuna figura e il lavoro di lettura richiesto ([figure](figure.md#versioni-e-correttori)).

## 6. Recupero

Registra `--finalita recupero` in una cartella nuova, distinta da quella della prova. Esiti NR/PR/R e superamento per argomento: [REGOLA-REC-01](regole.md#regola-rec-01--esiti-nrprr-e-superamento-per-argomento). **Il registro del recupero non si genera mai** ([REGOLA-REC-04](regole.md#regola-rec-04--nessun-registro-del-recupero)): valuta con la griglia NR/PR/R per argomento.

**Con una tabella argomenti × studenti** (file o testo in chat; simboli ✓ ✗ ◐…; mai nomi) salta i passi 1–4: crea la cartella ed esegui `recupero.py tabella NN_NOME FILE` senza aprire il file, o `tabella NN_NOME -` col testo incollato identico su stdin. Forma i gruppi da sé ([REGOLA-REC-02](regole.md#regola-rec-02--prove-di-gruppo)): fai confermare durata, esercizi e nomi segnalati. Cella rifiutata: chiedi una tabella corretta, senza trascriverla. Altrimenti, anche se il recupero è uguale per tutti:

1. Crea la cartella ed esegui `recupero.py nuovo NN_NOME`: elenca prove e quiz della radice con i loro argomenti (exit 3). **Chiedi al docente di quali prove fare il recupero**, anche più d'una; non sceglierle.
2. Con la risposta esegui `recupero.py nuovo NN_NOME NN_PROVA1,NN_PROVA2`: prepara `controlli/gruppi_recupero.ods` con una colonna per argomento e 30 righe `S01…` (escluso da git). Una sigla nell'elenco aggiunge un argomento. Sigle non più nelle schede: concorda quelle attuali.
3. Fermati: il docente mette «x» sugli argomenti da recuperare per ogni codice. Non proporre crocette, non aprire il foglio.
4. Quando il docente dice che è pronto, `recupero.py gruppi NN_NOME` forma i gruppi (uno solo se le crocette sono uguali) e propone durata (60, 90, 120 minuti o più) ed esercizi per argomento; il docente conferma.

Usa l'ID proposto dai gruppi e, subito dopo `\begin{document}`, `\titolorecupero` ([REGOLA-REC-05](regole.md#regola-rec-05--nome-e-titolo-della-prova-di-recupero)). Isola i passaggi che rendono osservabili le lacune. Usa la macro `\grigliarecupero` con una `\linearecupero{Nome esteso}` per argomento. `recupero.py verifica` controlla durata, argomenti, esercizi comuni identici e assenza del registro (REGOLA-REC-02, [REC-03](regole.md#regola-rec-03--esercizi-comuni-fra-gruppi)); `esiti` produce il report anonimo per argomento da `controlli/esiti_recupero.ods` (codice, argomento, NR/PR/R, decisi dal docente). Recuperi personalizzati da `insufficienti.ods`: gruppi già pronti, salta i passi 1–4 ([analisi_registro §4](analisi_registro.md#4-recupero-personalizzato)).

## Sintesi stampabile

Se il docente chiede il flusso su carta: sintesi LaTeX di una pagina (`article`, A4, 11 pt, `babel` italiano) con i passi: contesto e parametri; versione di base e formato; supporti numerati; approvazione della scaletta; generazione monocromatica dall'asset; prove adattate con approvazione distinta; calcoli Python, revisione e compilazione; revisioni e riallineamenti.
