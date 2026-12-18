# Stato, confronto e copertura del progetto

Comandi `versione`, `stato`, `approva`, `confronta` e `copertura` di `scripts/progetto.py`, da eseguire dalla radice della skill. Prendono la cartella `NN_NOME` della prova e ricavano i file dallo schema fisso di [cartelle](cartelle.md#2-percorso-non-quiz-tipo-prova): lavorano sui materiali della prova, fuori dalla cartella installata della skill. Non sostituiscono la revisione didattica né il consenso del docente. Dipendenza Python: `openpyxl`, dichiarata in [requirements.txt](../requirements.txt). Installarla con `python -m pip install -r requirements.txt` dalla cartella della skill.

## File di progetto

`progetto.json` sta nella radice di `NN_NOME` (lo crea `cartelle.py nuova`). Registra ogni versione con `python scripts/progetto.py versione NN_NOME ID --durata MINUTI --font FONT [--standard ID]`; ID: maiuscole, cifre e underscore (`A`, `B`, `ASS`, `REC`, `A_DSA`). Aggiornarlo con le preferenze effettivamente concordate, senza inventare parametri. Schema JSON:

| Campo | Tipo e significato |
|---|---|
| `schema`, `tipo`, `origine`, `nome`, `fase` | Scritti da `cartelle.py nuova`: `schema` è 2, `tipo` è `prova` o `quiz`, `origine` è `generata` o `importata`. `fase` indica lo stato della cartella (`chiusa` dopo `chiudi-prova`). |
| `preferenze` | Oggetto con materia, classe, argomenti, impostazioni concordate, eventuali risultati intermedi, adattamenti e supporti comuni esplicitamente confermati. Non inserire dati personali. |
| `versioni` | Oggetto indicizzato dagli identificativi delle versioni. |
| `versioni.<ID>.standard` | ID della versione da cui deriva; assente o null per uno standard indipendente. Niente cicli. |
| `versioni.<ID>.durata_minuti` | Intero positivo: durata effettiva concordata. |
| `versioni.<ID>.font` | Stringa non vuota: font concordato. |
| `versioni.<ID>.fase` | Stringa non vuota: fase di lavoro raggiunta. |
| `versioni.<ID>.approvazioni` | Oggetto scritto dal comando `approva`: revisione SHA-256 del file, contesto e riferimento standard al momento dell'approvazione. Non compilarlo a mano. |

Lascia allo script i percorsi relativi delle impronte. Per i documenti usa lo schema fisso. Scaletta e registro di `<ID>` sono `scalette/scaletta_<ID>.md` e `registri/registro_<ID>.xlsx`. Registrare nelle preferenze anche standard di riferimento, criteri particolari e scelta del font quando coinvolgono più versioni. Le proprietà aggiuntive della singola versione vengono conservate: usare `revisioni` per annotare motivo, accorpamenti e separazioni di evidenze, con ID precedenti e successivi. Se cambiano le preferenze o i metadati della versione, l'approvazione precedente non copre il nuovo contesto. Conservare in `versioni.<ID>.supporti` i contenuti e le conferme specifici di formulario, mappa, costanti o formule della singola prova adattata, senza dati personali. Le scelte condivise stanno nelle preferenze comuni. La sola fase di lavoro può avanzare senza invalidarla; aggiungere il percorso del registro non invalida la scaletta già approvata. L’approvazione del registro dipende anche dal contenuto della scaletta, quando presente.

`python scripts/progetto.py stato NN_NOME` mostra per ogni versione standard, durata, font, fase e stato distinto di scaletta e registro:

- `mancante`: documento non indicato o non trovato;
- `da revisionare`: nessuna approvazione oppure file o contesto cambiati;
- `approvato`: revisione corrente uguale a quella confermata;
- `da riallineare`: derivata approvata rispetto a uno standard successivamente cambiato o non più approvato.

Dopo la conferma esplicita del docente, registrarla con `python scripts/progetto.py approva NN_NOME ID scaletta` oppure `... ID registro --classe medio` (usa il livello dichiarato). Il comando non chiede il consenso e non può ricavarlo dal contenuto del file: l'agente lo esegue soltanto dopo averlo ricevuto per la revisione precisa mostrata. Per il registro esegue anche la validazione completa. Per una derivata richiede prima l'approvazione del documento corrispondente dello standard. Salvare in modo atomico il piccolo file di progetto; non sovrascrivere manualmente le impronte delle approvazioni.

Prima di generare o rigenerare, usare `stato`, rileggere il documento confermato e controllare che sia ancora approvato. Dopo un aggiornamento sostanziale ripetere revisione e consenso; non approvare automaticamente le derivate. Riepilogare l'impatto su calcoli, registro, livelli, correttore, svolgimento e versioni derivate. Conservare gli script quantitativi accanto alla prova e rieseguire quelli interessati.

## Traccia

`durata_minuti` indica il tempo disponibile. Registra la stima nella scaletta. Per recuperi indica `--finalita recupero` su `versione`. Ogni altro caso segue le quote ordinarie, anche con ID REC.

Dopo aver generato il TeX dalla scaletta approvata usa `python3 scripts/progetto.py traccia NN_NOME V`. Il progetto salva in `tracce` la revisione e le impronte del TeX e delle figure locali. Usa percorsi relativi letterali tra graffe con `\input`, `\include` o `\includegraphics` in `prove/` e `calcoli/`. Se il percorso è dinamico, esplicitalo prima di registrare la traccia. Il confronto usa anche `controlli/traccia_<V>.tex`. Per prove esistenti verifica prima la corrispondenza col docente.

Prima della consegna leggi `stato` e `prossima_azione`. Se cambia la traccia mostra le differenze e sospendi i documenti coinvolti. Per modifiche sostanziali usa [rivedi-prova](generatore.md#4-revisioni), approva la nuova scaletta e registra la nuova traccia. Per soli refusi verificati documenta il controllo con `traccia NN_NOME V --tipografia "motivo"` e ricompila. Controlla le derivate. `stato` legge senza scrivere né confermare.

## Preferenze

Solo su richiesta usa `python3 scripts/progetto.py preferenze NN_NOME` con una delle azioni seguenti.

- `mostra` elenca le scelte riusabili.
- `riprendi struttura strumenti --da NN_ORIGINE` confronta le sole voci selezionate. Ammesse anche `formato`, `granularita`, `notazione`, `stile_consegne`. Salva prima la richiesta attuale, che prevale.
- `ripristina struttura strumenti` rimuove le sole scelte indicate.

Mostra insieme le differenze. Controlla che i testi siano puramente didattici. Escludi dati personali, livello classe, programma svolto, approvazioni, conferme di supporti e adattamenti individuali. Solo dopo scelta esplicita ripeti con `--applica`.

Per rinominare usa `progetto.py argomento NN_NOME retta_analitica "Retta nel piano"`. Salva la dicitura in `preferenze.diciture` per la scaletta. Usa la coppia canonica negli scambi. Solo dopo conferma di un nuovo argomento aggiungi `--locale` con sigla nuova e nome univoco (`preferenze.locali`). Conferma la stessa coppia nel progetto di destinazione prima di comporre dalla banca. In caso di collisione fermati. Non modificare le schede.

## Confronto fra registri

`python scripts/progetto.py confronta NN_NOME ID_PRIMA ID_DOPO` (registri `registro_<ID>.xlsx`; salva l'esito in `controlli/confronta_<ID_PRIMA>_<ID_DOPO>.txt`) valida entrambi i registri e confronta le evidenze tramite `ID evidenza`, indipendentemente dall'ordine. Se gli ID sono stati rinumerati, il confronto per ID non identifica da solo le azioni corrispondenti: usa la mappa delle revisioni e verifica manualmente i risultati. Restituisce evidenze mantenute, modificate (campi prima/dopo), eliminate e aggiunte; copertura degli argomenti con sigla e nome; pesi per indicatore e argomento nelle due versioni. Le differenze di `Punto/gruppo` sono visibili nelle evidenze modificate.

Legge entrambi i layout del registro (`merged` e `flat`), descritti nel [correttore](registro_evidenze.md#6-registro-excel-prima-del-latex).

Per accorpamenti o separazioni, scrivere `registri/derivazioni_<ID_DOPO>.json` (il confronto lo legge da solo): oggetto con ID del registro successivo come chiavi e liste di ID del registro precedente come valori. Ogni riferimento viene controllato. Conservare questa mappa e la motivazione nelle revisioni di progetto. Rinumera gli ID in ordine di riga dopo inserimenti, eliminazioni o riordini. Registra una mappa completa tra gli ID delle revisioni e le derivazioni, conserva le note sulle azioni corrispondenti e riallinea i riferimenti; un ID può riferirsi ad azioni diverse in revisioni diverse.

Integrare il confronto con un giudizio motivato su richieste, difficoltà, tempi, profondità e obiettivi concordati. Un argomento presente e un totale di 1000 non dimostrano da soli l'equivalenza didattica. Il programma non la certifica.

## Matrice di copertura

Preparare `registri/copertura_<ID>.json` per ogni versione di cui si genera lo svolgimento studenti, perché i passaggi verificati sono quelli dello svolgimento. Schema:

| Campo | Tipo e significato |
|---|---|
| `richieste` | Lista completa dei sottopunti e dei quesiti singoli della prova. |
| `richieste[].id` | Identificativo univoco del punto della prova. |
| `richieste[].esercizio` | Riferimento all'esercizio nel registro. |
| `richieste[].punto` | Riferimento al sottopunto; `intero` per un quesito singolo. |
| `richieste[].evidenze` | Lista degli ID delle evidenze che valutano la richiesta. |
| `passaggi` | Lista degli ID univoci dei passaggi effettivamente presenti nello svolgimento studenti. |
| `copertura_evidenze` | Oggetto: ogni ID evidenza è associato alla lista dei passaggi che ne spiegano gli elementi valutati. |

Per evidenze comuni a più punti, usare nella colonna `Punto/gruppo` i riferimenti separati da virgole. La corrispondenza deve essere esplicita e limitata allo stesso esercizio. Le evidenze complessive usano `Intero elaborato` nelle colonne `Esercizio` e `Punto/gruppo`, la sigla argomento riservata `TRASVERSALE` e il nome `Competenze trasversali`; si collocano in fondo al registro e non si associano alle singole richieste. Nella matrice non inserirle in `richieste[].evidenze`, ma includerle in `copertura_evidenze` con i passaggi dello svolgimento che permettono di valutarle. Il controllo di copertura non richiede loro una richiesta specifica, ma verifica che i passaggi esistano. I passaggi possono essere condivisi da più evidenze, senza ripeterne il contenuto nello svolgimento.

`python scripts/progetto.py copertura NN_NOME ID` (usa `registri/registro_<ID>.xlsx`) segnala richieste prive di valutazione, evidenze senza richiesta, passaggi mancanti e riferimenti inesistenti. Esce con codice 1 se rileva problemi, 0 se la matrice è coerente. La matrice è uno strumento interno: non inserire ID valutativi nello svolgimento studenti. Controllare a mano che l'elenco delle richieste sia completo e che i passaggi indicati spieghino davvero gli aspetti valutati: i collegamenti corretti non verificano il contenuto matematico.

La calibrazione Base facoltativa è descritta nel [correttore](registro_evidenze.md#10-calibrazione-base-facoltativa).
