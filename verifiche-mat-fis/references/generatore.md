# Generatore di verifiche

Usa §1–2 per progettare, §3 dopo l’approvazione, §4 per revisioni e §5–7 per derivati e recuperi.

## 1. Contesto e parametri

Il docente fornisce materia, anno, argomenti e vincoli già noti. Identifica comando, materia e anno, presenta subito gli argomenti predefiniti della scheda come proposta iniziale e recupera preferenze e fase raggiunta con `stato`. Non ripetere approvazioni della stessa revisione.

Raccogli insieme i parametri mancanti che si possono decidere subito: nuclei da verificare o escludere, programma dell’anno già svolto, durata effettiva, livello della classe (basso, medio o alto: obbligatorio, mai presunto), struttura e tipi di richieste, strumenti, griglia in calce (competenze, recupero o nessuna).

Chiedi se serviranno prove adattate (meno tempo, BES inclusi DSA, esigenze combinate) soltanto se non già chiarito. Annota il bisogno e approfondiscilo dopo l’approvazione dello standard (§7). Non chiedere dati identificativi, diagnosi documentate o nomi degli studenti.

## 2. Scaletta

Usa gli argomenti confermati o personalizzati e associa a ciascuno un ID stabile; non dedurre dall’elenco che il programma sia stato svolto. Adatta argomenti e difficoltà alla classe.

- **Formato di matematica in terza, quarta e quinta** (almeno 100 minuti): usa un problema in 3 o 4 punti e 3 o 4 quesiti singoli senza sottopunti, salvo esigenze diverse del docente.
- **Punti dipendenti**: chiedi se inserire risultati intermedi per permettere di proseguire e attendi la scelta, salvo preferenza già fornita. Registra quali risultati saranno forniti e in quali punti; non inserirli automaticamente.
- **Supporti**: proponi sempre costanti e formule secondo i [supporti della prova](supporti_prova.md) e attendi la scelta esplicita delle voci o il rifiuto; la sola approvazione generica della scaletta non vale come scelta. Registra contenuti, valori e versioni destinatarie; riusa una scelta già espressa per gli stessi contenuti e versioni.

- **Figure**: indica nella scaletta quelle che fanno parte della consegna e quali informazioni mostrano. Per un problema di realtà valuta se affiancare uno schema o un'illustrazione che renda riconoscibile la situazione. Usa la [guida alle figure](figure.md) per generarle e verificarle.

Salva la scaletta in `scalette/scaletta_<V>.md`: esercizio e punto, obiettivo e sigla, livello cognitivo, **livello di difficoltà `1`, `2` o `3` dell’esercizio e di ogni suo punto** (senza A, secondo la distribuzione per classe dei [criteri](criteri_disciplinari.md#livelli-di-difficoltà-della-richiesta)), tempi parziali e totale, dipendenze, risultati intermedi e supporti. Aggiungi le quote stimate per livello rispetto al bersaglio della classe. Gli accessi `A` e il livello delle singole evidenze non stanno nella scaletta: si classificano nel [correttore](correttore.md#2bis-livelli-delle-evidenze), dove un’evidenza può avere un livello diverso da quello del suo punto.

Mostra il file. In chat riporta la revisione, le modifiche e le scelte aperte. Se la scaletta riporta già contenuti esatti e versioni destinatarie dei supporti, chiedi nello stesso messaggio due conferme esplicite, per i supporti e per la revisione mostrata. Se la scelta cambia quella revisione, mostra la scaletta aggiornata. Registra la conferma della revisione nel [progetto](progetto.md#file-di-progetto). Presenta prima lo standard e le varianti ordinarie. Lo standard pronto può essere generato prima di progettare gli adattamenti.

## 3. Generazione

Deriva il sorgente dal [modello canonico](../assets/modello_verifica.tex), conservando struttura, macro e box delle consegne. Applica [LaTeX](latex.md#regole-comuni), [calcoli a due vie](calcoli.md#1-flusso) e revisione linguistica. [Compila](latex.md#compilazione), controlla PDF e testo estratto e consegna entrambi i formati. Registra nel progetto i supporti e i risultati intermedi concordati, anche per il passaggio al correttore.

Per una verifica breve di terza sulla retta puoi usare il [flusso parametrico locale](#verifica-parametrica-sulle-rette) per scaletta, prova, varianti, evidenze e correttore.

### Vincoli del documento

- Consegne pronte da fotocopiare, senza soluzioni, svolgimenti o risultati, anche nei commenti. Le eccezioni sono i supporti esplicitamente confermati e i risultati intermedi concordati per i punti dipendenti, riportati come dati disponibili.
- Bianco, nero e grigi. Nessuna materia, titolo o fila. Testate vuote e identificativi studente su riga aperta. Usa tipografia, numerazione, tabella e griglia concordata del template. Il box iniziale cambia su richiesta esplicita. OpenDyslexic segue le [regole di compilazione](latex.md#compilazione).
- Prove compatte su fogli protocollo a parte. Esercizi di seguito, senza righe, riquadri o spazi per rispondere. Fanno eccezione quiz e schede di laboratorio fornite a completamento. Usa il minor numero di pagine compatibile con grafici e figure leggibili.
- Per i grafici usa assi orientati, scale e simboli leggibili, griglia sottile `gray!30`, curve nere o tratteggiate in grigio scuro, di spessore `1.2pt`. Usa lo spazio risparmiato per ingrandire le figure. Affiancale al testo quando migliora l'impaginazione.
- [Supporti e identificativi](supporti_prova.md#inserimento-e-allineamento) insieme in fondo, dopo l'unico `\vfill` della prova.

## 4. Revisioni

Per le modifiche applica il [flusso di revisione del progetto](progetto.md#file-di-progetto). Se cambia la revisione approvata della scaletta o dei suoi supporti, mostra le modifiche e registra la conferma esplicita della nuova revisione prima del TeX interessato. Riusa le approvazioni delle revisioni invariate.

## 5. Varianti ordinarie

Valgono anche, per i criteri di derivazione, nel [correttore](correttore.md#7-standard-varianti-e-prove-adattate); le due approvazioni riguardano oggetti distinti: scaletta della prova e registro del correttore.

Se lo standard è stato creato con `rette.py`, usa il [flusso parametrico locale](#verifica-parametrica-sulle-rette) per la variante per assenti o a tempo ridotto.

Prima di proporre la variante, se la finalità non è già chiara, chiedi al docente quale obiettivo ha: per assenti, ridotta per esigenze di tempo, entrambe le cose o un'altra esigenza da specificare. Riusa quanto già esplicitato e chiarisci solo i vincoli mancanti. La finalità guida l'entità delle modifiche e la strategia, che va concordata con il docente.

- **Per assenti**: proponi la massima variazione compatibile con gli stessi obiettivi, argomenti, processi cognitivi, difficoltà e profondità, per rendere la prova distinta dall'originale. Cambia per quanto possibile impostazione, contesti, dati e formulazione dei quesiti, usando anche quesiti equivalenti; non limitarti a sostituire i numeri. Mantieni comparabile la durata, salvo esigenze diverse concordate. Conserva il livello di difficoltà di ogni richiesta.
- **Ridotta**: concorda il tempo disponibile e applica i criteri per le prove adattate (§7), limitando le modifiche a quelle necessarie per ridurre il carico e mantenere copertura e profondità.
- **Per assenti e ridotta**: combina la massima variazione didatticamente compatibile con la riduzione del carico e la durata concordata; applica anche il flusso e l'approvazione distinta delle prove adattate (§7).
- **Altra finalità**: concorda il grado di variazione e i vincoli pertinenti in funzione dello scopo.

Per le varianti ordinarie conserva tempi comparabili. Proponi, secondo la finalità, variazione numerica, contesto isomorfo, inversione di dati e incognite, quesiti equivalenti o una combinazione per esercizio. Non presumere che cambiare numeri garantisca equipollenza: risolvi i punti e confronta onere dei calcoli, dipendenze e tempi.

Verifica con Python dati, domini, unità e risultati di ogni versione e conserva gli script in `calcoli/`; proponi i dati della variante con `calc_varianti.cerca_dati` e confronta il carico di calcolo con `confronta_onere` ([calcoli](calcoli.md#3-moduli)). I file di ogni versione hanno il suffisso `_<V>` ([cartelle](cartelle.md#2-percorso-non-quiz-tipo-prova)): scalette in `scalette/`, prove in `prove/`; gli ID versione sono neutri; fila, materia e titolo non compaiono nelle prove stampate. I risultati intermedi seguono l’eccezione concordata. Riusa le scelte sui supporti già confermate per le versioni coperte; per aggiunte o modifiche mostra il nuovo elenco e attendi conferma. Aggiorna valori e risultati in tutte le versioni pertinenti e conserva le associazioni tra punti originari e derivati. Registra standard di riferimento, durata, font e revisione nel progetto.

Rigenera le figure che dipendono da dati o contesto modificati. Confronta le informazioni che lo studente può ricavare da ciascuna figura e il lavoro di lettura richiesto ([figure](figure.md#varianti-e-correttori)).

## 6. Recupero

Seleziona con il docente i nuclei da recuperare e isola i passaggi che rendono osservabili le lacune. Usa la macro canonica `\grigliarecupero` con una `\linearecupero` per argomento; esiti NR/PR/R secondo la griglia del modello. Nessuna griglia di contenuto precompilata nel template. Per i recuperi personalizzati da `insufficienti.xlsx` (una versione per gruppo di argomenti, 90 minuti) vedi [analisi_registro §4](analisi_registro.md#4-recupero-personalizzato).

## 7. Prove adattate

Chiama **prove adattate** le personalizzazioni per BES, inclusi DSA, e per esigenze di tempo. Prima completa revisione e approvazione degli standard; solo dopo approfondisci i bisogni mancanti e proponi le prove adattate dalla rispettiva versione approvata, ereditandone metodi, preferenze, stile, criteri e scelte pertinenti. La loro scaletta richiede una conferma distinta; lo standard può già essere generato.

- **Meno tempo**: acquisisci la durata effettiva. Se manca, proponi 15 minuti in meno; con durata ordinaria di 15 minuti o meno chiedi il tempo disponibile.
- **BES, inclusi DSA**: concorda durata, carico, bisogni operativi di lettura, scrittura e calcolo, strumenti e adattamenti indicati dal docente. Non applicare automaticamente la riduzione temporale.
- **Formulario e mappa**: chiedi esplicitamente se servono un formulario specifico, una mappa concettuale specifica, entrambi o nessuno; concorda contenuto e formato secondo i [supporti](supporti_prova.md#prove-adattate) e attendi la conferma esplicita.
- **Dislessia dichiarata**: chiedi esplicitamente se usare OpenDyslexic per il testo e attendi la scelta; applicalo solo al testo delle versioni concordate, con font e motore verificati, senza sostituzioni silenziose. Non dedurre diagnosi dal testo né richiedere documentazione personale.
- **Esigenze combinate**: chiarisci le versioni effettivamente necessarie e lo standard da cui derivarle, senza sommare automaticamente gli adattamenti.

Conserva sempre argomenti verificati, difficoltà, livelli delle richieste e profondità dello standard; dopo la ricalibrazione a 1000 gli intervalli per livello restano obbligatori: se non si rispettano, segnala il conflitto e concorda la soluzione con il docente, senza ricalibrare in automatico. Preferisci eliminare pochi sottopunti ripetitivi o ridurre lettura, scrittura e calcoli accessori, mantenendo testi e struttura dove possibile. Non rimuovere l’unica richiesta di un obiettivo. Controlla che i punti rimasti non dipendano da richieste eliminate e aggiorna numerazione e rimandi. Se tempo e obiettivi sono incompatibili, segnala il conflitto e concorda una soluzione prima di generare.

La scaletta della prova adattata specifica versione di origine, durata, richieste mantenute/modificate/eliminate, tempo risparmiato, copertura, font e supporti confermati. Conserva la corrispondenza dei punti e degli ID evidenza fra standard e derivati nel progetto. Usa `confronta` per verificare richieste e pesi e motiva l’equivalenza didattica con il docente: il confronto automatico non la certifica. Quando cambia lo standard segnala i derivati da riallineare e sottoponi di nuovo soltanto le revisioni sostanziali interessate. Non scrivere diagnosi o motivazioni personali nei file per gli studenti.

## Verifica parametrica sulle rette

`scripts/rette.py` propone una prova di 45 minuti sulla retta nel piano cartesiano. Comprende verifica di appartenenza, intersezione, punto medio ed equazione di una retta. Il docente conferma che questi contenuti sono stati svolti, indica il livello della classe e sceglie la griglia. Il modello prevede la calcolatrice scientifica e richiede la scelta esplicita di omettere supporti aggiuntivi e risultati intermedi. Per altre scelte si applica il flusso ordinario.

Nella radice delle prove, usa la cartella creata da `cartelle.py nuova RETTE --tipo prova`. Nei comandi seguenti sostituisci `scripts/` con il percorso alla skill e `01_RETTE` con il nome effettivo.

```sh
python3 scripts/rette.py proponi 01_RETTE A --classe medio --griglia nessuna --senza-supporti
# Dopo aver mostrato e confermato la scaletta, comprensiva delle consegne
python3 scripts/progetto.py approva 01_RETTE A scaletta
python3 scripts/rette.py genera 01_RETTE A
# Dopo aver mostrato e confermato il registro Excel
python3 scripts/progetto.py approva 01_RETTE A registro
python3 scripts/rette.py correttore 01_RETTE A
```

- Per gli assenti, proponi `B` con `--standard A --seme 12`. Lo script cambia dati e contesto, controlla il carico di calcolo e mantiene i 45 minuti. Il seme rende la proposta riproducibile.
- Per la prova ridotta, proponi `A_TEMPO` con `--standard A --ridotta`. La versione dura 35 minuti e omette l’ultima verifica di appartenenza, che ripete la prima. Conserva gli ID delle evidenze comuni e ricalibra le quote sui 1000 punti con aritmetica intera. Il docente conferma la durata e l’equivalenza didattica.
- Per ogni derivata usa il livello e la griglia dello standard, poi ripeti le approvazioni della singola versione. Approva gli adattamenti dopo standard e varianti ordinarie.
- `correttore` usa il registro approvato. Aggiungi `--svolgimento` solo su richiesta. Dopo modifiche ai massimi o note da riportare nel documento, ripeti l’approvazione del registro e rilancia lo stesso comando. Se la nota cambia il metodo risolutivo o sono cambiate le azioni valutate, aggiorna la soluzione con il [flusso ordinario](correttore.md#9-rigenerazione).

I risultati esatti da `rette.py` sono in `calcoli/risultati_<V>.json`, separati per versione. I dati scelti sono nel progetto.

## Sintesi stampabile

Se il docente chiede il flusso su carta, compila una sintesi LaTeX di una pagina (`article`, A4, 11 pt, `babel` italiano) con i passi: contesto e parametri; standard e formato; supporti numerati; approvazione della scaletta; generazione monocromatica dall’asset; prove adattate con approvazione distinta; calcoli Python, revisione e compilazione; revisioni e riallineamenti.
