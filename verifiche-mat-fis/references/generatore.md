# Generatore di verifiche

Usa §1–2 per progettare, §3 dopo l’approvazione, §4 per revisioni e §5–7 per derivati e recuperi.

## 1. Contesto e parametri

Il docente fornisce materia, anno, argomenti e vincoli già noti. Identifica comando, materia e anno, presenta subito gli argomenti predefiniti della scheda come proposta iniziale e recupera preferenze e fase raggiunta con `stato`. Non ripetere approvazioni della stessa revisione.

Raccogli insieme i parametri mancanti che si possono decidere subito: nuclei da verificare o escludere, programma dell’anno già svolto, durata effettiva, livello della classe (basso, medio o alto: obbligatorio, mai presunto), struttura e tipo di punti, strumenti, griglia in calce (competenze, recupero o nessuna).

Chiedi se serviranno prove adattate (meno tempo, BES inclusi DSA, esigenze combinate) soltanto se non già chiarito. Annota il bisogno e approfondiscilo dopo l’approvazione della versione di base (§7). Non chiedere dati identificativi, diagnosi documentate o nomi degli studenti.

## 2. Scaletta

Usa gli argomenti confermati o personalizzati e associa a ciascuno un ID stabile; non dedurre dall’elenco che il programma sia stato svolto. Adatta argomenti e difficoltà alla classe.

- **Formato di matematica in terza, quarta e quinta** (almeno 100 minuti): usa un problema in 3 o 4 punti e 3 o 4 punti singoli senza sottopunti, salvo esigenze diverse del docente.
- **Punti dipendenti**: chiedi se inserire risultati intermedi per permettere di proseguire e attendi la scelta, salvo preferenza già fornita. Registra quali risultati saranno forniti e in quali punti; non inserirli automaticamente.
- **Supporti**: proponi sempre costanti e formule secondo i [supporti della prova](supporti_prova.md) e attendi la scelta esplicita delle voci o il rifiuto; la sola approvazione generica della scaletta non vale come scelta. Registra contenuti, valori e versioni destinatarie; riusa una scelta già espressa per gli stessi contenuti e versioni.

- **Figure**: indica nella scaletta quelle che fanno parte della consegna e quali informazioni mostrano. Per un problema di realtà valuta se affiancare uno schema o un'illustrazione che renda riconoscibile la situazione. Usa la [guida alle figure](figure.md) per generarle e verificarle.

Salva `scalette/scaletta_<V>.md` con una tabella a struttura fissa, una riga per esercizio e per punto: `ID | Consegna | Obiettivo | Sigla | Livello | Dipendenze | Figura | Supporti | Comprensione | Svolgimento | Controllo`. La riga di un esercizio con punti non ha tempi. `Livello` ha un solo valore 1, 2 o 3. `Dipendenze` elenca gli ID da cui il punto dipende, con «(dato)» se il risultato è fornito: senza dato il `verifica` avvisa che l'errore si trascina. I tre tempi sono minuti: comprensione e svolgimento obbligatori, controllo facoltativo. Chiudi con «Stima N min. Disponibili D min. Margine M min.». Lancia `progetto.py scaletta verifica NN_NOME V`: errori (exit 1) su tabella, livelli, sigle, dipendenze, somma dei tempi e argomenti confermati nel brief; avvisi su quote dei livelli (REGOLA-LIV-01) e punti senza evidenze. Dopo l'approvazione `progetto.py scaletta scheletro NN_NOME V` scrive `controlli/scheletro_<V>.json`: un'evidenza candidata per punto (id punto ↔ `Esercizio` e `Punto/gruppo` dell'evidenza) da completare con `Max`. Riserva 1A, 2A, 3A al [registro](registro_evidenze.md#2bis-livelli-delle-evidenze). Uno stesso punto può comprendere evidenze di livelli diversi. Usa in scaletta le [diciture concordate](progetto.md#preferenze).

### Stima dei tempi

Per ogni versione, inclusi quiz, parametriche, adattamenti e recuperi, distingui disponibilità (`durata_minuti`) e stima. Senza consegne complete scrivi «stima in sospeso». Risolvi il testo con metodi, strumenti e supporti della classe. Per punto motiva i minuti di comprensione, svolgimento e controllo. Conta una volta le attività comuni. Somma con Python. Solo ora confronta con la disponibilità e dichiara il margine. Per la prova per assenti registra `--tipo assenti` e lancia `python3 scripts/storico_dati.py controlla NN_NOME V` ([REGOLA-STO-01](regole.md#regola-sto-01--dati-non-riusati-nelle-prove-per-assenti), [STO-02](regole.md#regola-sto-02--testo-diverso-nelle-prove-per-assenti)): blocca numeri o testo già usati nell'anno. Lancia `progetto.py tempi NN_NOME V`: stima per lo studente medio, margine minimo per classe ([REGOLA-TEM-01](regole.md#regola-tem-01--margine-minimo)), fattore di tempo delle versioni ridotte o adattate da chiedere al docente e registrare con `progetto.py versione … --fattore-tempo` ([TEM-02](regole.md#regola-tem-02--fattore-di-tempo-delle-prove-adattate)), coerenza fra peso e tempo ([TEM-03](regole.md#regola-tem-03--coerenza-fra-peso-e-tempo)). I minuti per tipo di azione sono in `references/tempi_standard.json`; il tempo realmente impiegato si registra con `--tempo-osservato` per tararli.

Dopo ogni modifica rileggi tutto, inclusi dati, figure, dipendenze e supporti. Ristima da zero senza consultare i vecchi tempi. Puoi conservare solo attività identiche e indipendenti dalla modifica. Vietati proporzioni, distribuzione del residuo e sottrazioni dal totale precedente. Cambiare solo la disponibilità cambia solo il margine. Una seconda dimostrazione impone il riesame completo. Ripeti sul testo definitivo. Se sfori, proponi tagli concreti, ristima e chiedi approvazione della nuova scaletta prima di proseguire.

Mostra il file. In chat riporta la revisione, le modifiche e le scelte aperte. Se la scaletta riporta già contenuti esatti e versioni destinatarie dei supporti, chiedi nello stesso messaggio due conferme esplicite, per i supporti e per la revisione mostrata. Se la scelta cambia quella revisione, mostra la scaletta aggiornata. Registra la conferma della revisione nel [progetto](progetto.md#file-di-progetto). Presenta prima la versione di base e le versioni parallele. La versione di base pronto può essere generato prima di progettare gli adattamenti.

## 3. Generazione

Deriva il sorgente dal [modello canonico](../assets/modello_verifica.tex), conservando struttura, macro e box delle consegne. Applica [LaTeX](latex.md#regole-comuni), [calcoli a due vie](calcoli.md#1-flusso) e revisione linguistica. Ristima dal testo finale. Registra [traccia e figure](progetto.md#traccia). [Compila](latex.md#compilazione), controlla PDF e testo estratto e consegna entrambi i formati. Registra nel progetto i supporti e i risultati intermedi concordati, anche per il passaggio al correttore.

Per una verifica breve di terza sulla retta puoi usare il [flusso parametrico locale](#verifica-parametrica-sulle-rette) per scaletta, prova, versioni, evidenze e correttore.

### Vincoli del documento

- Consegne pronte da fotocopiare, senza soluzioni, svolgimenti o risultati, anche nei commenti. Le eccezioni sono i supporti esplicitamente confermati e i risultati intermedi concordati per i punti dipendenti, riportati come dati disponibili.
- Bianco, nero e grigi. Nessuna materia, titolo o versione. Testate vuote e identificativi studente su riga aperta. Usa tipografia, numerazione, tabella e griglia concordata del template. Il box iniziale cambia su richiesta esplicita. OpenDyslexic segue le [regole di compilazione](latex.md#compilazione).
- Prove compatte su fogli protocollo a parte. Esercizi di seguito, senza righe, riquadri o spazi per rispondere. Fanno eccezione quiz e schede di laboratorio fornite a completamento. Usa il minor numero di pagine compatibile con grafici e figure leggibili.
- Per i grafici usa assi orientati, scale e simboli leggibili, griglia sottile `gray!30`, curve nere o tratteggiate in grigio scuro, di spessore `1.2pt`. Usa lo spazio risparmiato per ingrandire le figure. Affiancale al testo quando migliora l'impaginazione.
- [Supporti e identificativi](supporti_prova.md#inserimento-e-allineamento) insieme in fondo, dopo l'unico `\vfill` della prova.

## 4. Revisioni

Con `rivedi-prova` leggi `stato`, identifica versione e revisione. Riprendi le scelte note senza nuova intervista. Mostra in chat il solo cambiamento prima e dopo. Riesamina l’intero testo (§2), segnala impatto su dipendenze, tempi, figure, calcoli, registro e derivate. Conserva intatti scaletta e TeX approvati mentre il docente esamina la proposta. Dopo conferma della nuova scaletta completa salvala, registra l’approvazione e rigenera solo i prodotti interessati. Per modifiche manuali segui [traccia](progetto.md#traccia).

## 5. Versioni parallele

Chiarisci solo la finalità mancante. Per versioni parallele usa anche dati o contesti isomorfi. Per riduzioni applica §7.

**Assenti, anche con adattamenti.** Presumi noti traccia e svolgimento. Estrai per obiettivo conoscenze, abilità, competenze, autonomia, difficoltà e profondità. Parti dalla sintesi senza seguire la sequenza originale. Cambia situazione, informazioni disponibili, incognite e legami fra punti. Scegli contesti familiari. Per esempio, parti dalla ricezione simultanea presso una stazione e ricava il luogo delle posizioni ammissibili.

Risolvi entrambe le prove. Mostra al docente per obiettivo dove è verificato e quale decisione richiede ora. Confronta carico e durata (§2). Togli nomi e numeri. Se parole, figura o ordine dei punti rivelano ancora i passaggi, riscrivi prima dell’approvazione. Il confronto numerico da solo non basta. Usa il flusso generale anche se A proviene da `rette.py`.

Verifica con Python dati, domini, unità e risultati di ogni versione e conserva gli script in `calcoli/`; proponi i dati della variante con `calc_varianti.cerca_dati` e confronta il carico di calcolo con `confronta_onere` ([calcoli](calcoli.md#3-moduli)). I file di ogni versione hanno il suffisso `_<V>` ([cartelle](cartelle.md#2-percorso-non-quiz-tipo-prova)): scalette in `scalette/`, prove in `prove/`; gli ID versione sono neutri; versione, materia e titolo non compaiono nelle prove stampate. I risultati intermedi seguono l’eccezione concordata. Riusa le scelte sui supporti già confermate per le versioni coperte; per aggiunte o modifiche mostra il nuovo elenco e attendi conferma. Aggiorna valori e risultati in tutte le versioni pertinenti e conserva le associazioni tra punti originari e derivati. Registra versione di base, durata, font e revisione nel progetto.

Rigenera le figure che dipendono da dati o contesto modificati. Confronta le informazioni che lo studente può ricavare da ciascuna figura e il lavoro di lettura richiesto ([figure](figure.md#versioni-e-correttori)).

## 6. Recupero

Registra `--finalita recupero`. Esiti NR/PR/R e superamento per argomento: [REGOLA-REC-01](regole.md#regola-rec-01--esiti-nrprr-e-superamento-per-argomento). **Il registro del recupero non si genera mai** ([REGOLA-REC-04](regole.md#regola-rec-04--nessun-registro-del-recupero)): la valutazione usa la griglia NR/PR/R per argomento.
Seleziona con il docente i nuclei da recuperare e isola i passaggi che rendono osservabili le lacune. Usa la macro canonica `\grigliarecupero` con una `\linearecupero` per argomento; esiti NR/PR/R secondo la griglia del modello. Nessuna griglia di contenuto precompilata nel template. Per gruppi di studenti con argomenti diversi usa `recupero.py`: `nuovo NN_NOME sigle` crea il foglio `controlli/gruppi_recupero.ods` (codici anonimi, una colonna per argomento, «x» = da recuperare); `gruppi` forma `REC1…` e propone durata (60, 90 o 120 minuti) ed esercizi per argomento, che il docente conferma; `verifica` controlla durata, argomenti, esercizi comuni identici e assenza del registro ([REGOLA-REC-02](regole.md#regola-rec-02--prove-di-gruppo), [REC-03](regole.md#regola-rec-03--esercizi-comuni-fra-gruppi)); `esiti` produce il report anonimo per argomento da `controlli/esiti_recupero.ods` (codice, argomento, NR/PR/R, decisi dal docente). Per i recuperi personalizzati da `insufficienti.ods` (una versione per gruppo di argomenti, 90 minuti) vedi [analisi_registro §4](analisi_registro.md#4-recupero-personalizzato).

## 7. Prove adattate

Chiama **prove adattate** le personalizzazioni per BES, inclusi DSA, e per esigenze di tempo. Prima completa revisione e approvazione delle versioni di base; solo dopo approfondisci i bisogni mancanti e proponi le prove adattate dalla rispettiva versione approvata, ereditandone metodi, preferenze, stile, criteri e scelte pertinenti. La loro scaletta richiede una conferma distinta; la versione di base può già essere generato.

- **Meno tempo**: acquisisci la durata effettiva. Ristima l’intera prova secondo §2.
- **BES, inclusi DSA**: concorda durata, carico, bisogni operativi di lettura, scrittura e calcolo, strumenti e adattamenti indicati dal docente. Non applicare automaticamente la riduzione temporale.
- **Formulario e mappa**: chiedi esplicitamente se servono un formulario specifico, una mappa concettuale specifica, entrambi o nessuno; concorda contenuto e formato secondo i [supporti](supporti_prova.md#prove-adattate) e attendi la conferma esplicita.
- **Dislessia dichiarata**: chiedi esplicitamente se usare OpenDyslexic per il testo e attendi la scelta; applicalo solo al testo delle versioni concordate, con font e motore verificati, senza sostituzioni silenziose. Non dedurre diagnosi dal testo né richiedere documentazione personale.
- **Esigenze combinate**: chiarisci le versioni effettivamente necessarie e la versione di base da cui derivarle, senza sommare automaticamente gli adattamenti.

Conserva sempre argomenti verificati, difficoltà, livelli dei punti e profondità della versione di base; dopo la ricalibrazione a 1000 gli intervalli per livello restano obbligatori: se non si rispettano, segnala il conflitto e concorda la soluzione con il docente, senza ricalibrare in automatico. Preferisci eliminare pochi sottopunti ripetitivi o ridurre lettura, scrittura e calcoli accessori, mantenendo testi e struttura dove possibile. Non rimuovere l’unico punto di un obiettivo. Controlla che i punti rimasti non dipendano da punti eliminati e aggiorna numerazione e rimandi. Se tempo e obiettivi sono incompatibili, segnala il conflitto e concorda una soluzione prima di generare.

La scaletta della prova adattata specifica versione di origine, durata, punti mantenuti/modificati/eliminati, stima e margine, copertura, font e supporti confermati. Conserva la corrispondenza dei punti e degli ID evidenza fra versione di base e derivate nel progetto. Usa `confronta` per verificare punti e pesi e motiva l’equivalenza didattica con il docente: il confronto automatico non la certifica. Quando cambia la versione di base segnala i derivati da riallineare e sottoponi di nuovo soltanto le revisioni sostanziali interessate. Non scrivere diagnosi o motivazioni personali nei file per gli studenti.

## Verifica parametrica sulle rette

`scripts/rette.py` propone una prova di 45 minuti sulla retta nel piano cartesiano. Comprende verifica di appartenenza, intersezione, punto medio ed equazione di una retta. Il docente conferma che questi contenuti sono stati svolti, indica il livello della classe e sceglie la griglia. Il modello prevede la calcolatrice scientifica e richiede la scelta esplicita di omettere supporti aggiuntivi e risultati intermedi. Per altre scelte si applica il flusso ordinario.

Nella radice delle prove, usa la cartella creata da `cartelle.py nuova RETTE --tipo prova`. Nei comandi seguenti sostituisci `scripts/` con il percorso alla skill e `01_RETTE` con il nome effettivo.

```sh
python3 scripts/rette.py proponi 01_RETTE A --classe medio --griglia nessuna --senza-supporti
# Dopo aver mostrato e confermato la scaletta, comprensiva delle consegne
python3 scripts/progetto.py approva 01_RETTE A scaletta --conferma "<parole del docente>"
python3 scripts/rette.py genera 01_RETTE A
# Dopo aver mostrato e confermato il registro ODS
python3 scripts/progetto.py approva 01_RETTE A registro --conferma "<parole del docente>"
python3 scripts/rette.py correttore 01_RETTE A
```

- Solo per versioni parallele usa `--base A --seme 12`. Verifica il carico e ristima dalla proposta. I 45 minuti indicano la disponibilità.
- Per la prova ridotta, proponi `A_TEMPO` con `--base A --ridotta`. La versione prevede 35 minuti disponibili e omette l’ultima verifica di appartenenza, che ripete la prima. Conserva gli ID delle evidenze comuni e ricalibra le quote sui 1000 punti con aritmetica intera. Il docente conferma la durata e l’equivalenza didattica.
- Per ogni derivata usa il livello e la griglia della versione di base, poi ripeti le approvazioni della singola versione. Approva gli adattamenti dopo versione di base e versioni parallele.
- `correttore` usa il registro approvato. Aggiungi `--svolgimento` solo su richiesta. Dopo modifiche ai massimi o note da riportare nel documento, ripeti l’approvazione del registro e rilancia lo stesso comando. Se la nota cambia il metodo risolutivo o sono cambiate le azioni valutate, aggiorna la soluzione con il [flusso ordinario](correttore.md).

I risultati esatti da `rette.py` sono in `calcoli/risultati_<V>.json`, separati per versione. I dati scelti sono nel progetto.

## Sintesi stampabile

Se il docente chiede il flusso su carta, compila una sintesi LaTeX di una pagina (`article`, A4, 11 pt, `babel` italiano) con i passi: contesto e parametri; versione di base e formato; supporti numerati; approvazione della scaletta; generazione monocromatica dall’asset; prove adattate con approvazione distinta; calcoli Python, revisione e compilazione; revisioni e riallineamenti.
