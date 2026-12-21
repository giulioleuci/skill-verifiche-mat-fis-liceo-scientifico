# Matematica: classe 3

Età indicativa: 16–17 anni. Ambito: prove scritte e laboratorio. Si legge con i [criteri disciplinari](../criteri_disciplinari.md), validi sia per progettare la prova sia per il correttore; la difficoltà del calcolo per anno è nella tabella unica dei criteri.

## Argomenti predefiniti

Proposta precompilata: il docente conferma, seleziona, rimuove, aggiunge o rinomina; le personalizzazioni prevalgono e non modificano questo file salvo richiesta esplicita.

| Sigla | Argomento | Unità |
|---|---|---|
| diseq_algebriche | Disequazioni algebriche | 1.1 |
| val_ass_irrazionali | Valore assoluto e irrazionali | 1.1 |
| funzioni_proprieta | Proprietà delle funzioni | 1.2 |
| successioni_progressioni | Successioni e progressioni | 1.2 |
| piano_cart_segmento | Piano cartesiano | 2.1 |
| retta_analitica | Retta | 2.1 |
| fasci_rette | Fasci di rette | 2.1 |
| retta_param | Retta nel piano in forma parametrica | 2.1 |
| parabola_analitica | Parabola | 2.2 |
| fasci_parabole | Fasci di parabole | 2.2 |
| circonferenza_analitica | Circonferenza | 2.3 |
| fasci_circonferenze | Fasci di circonferenze | 2.3 |
| ellisse_iperbole | Ellisse e iperbole | 2.4 |
| coniche | Coniche | 2.5 |
| esponenziali | Esponenziali | 3.1 |
| logaritmi | Logaritmi | 3.1 |
| stat_distribuzioni | Distribuzioni statistiche | 4.1 |
| stat_indici_variabilita | Indici di posizione e variabilità | 4.1 |

## Aspettative della classe

| Ambito | Indicatore | Cosa osserva e come valuta |
|---|---|---|
| Plausibilità | ARG | Dà maggiore rilievo alla plausibilità della grandezza ricavata quando il confronto nel contesto è evidente. |
| Grafici di disequazioni fratte e sistemi | COM | In terza dà molto più peso a punti pieni e vuoti e ai simboli di “non esiste” e “per ogni”. |

Usa uguaglianza e implicazione, lettere dei punti, unità intermedie, assi, scale e vettori in modo comprensibile. Esprime le soluzioni con disuguaglianze e simboli logici.

## Criteri per contenuto

| Ambito | Indicatore | Cosa osserva e come valuta |
|---|---|---|
| Equazioni e disequazioni | SVI / COM | Non abbrevia i passaggi. Dà maggiore peso a punti pieni e vuoti, zeri e indicazioni di non esistenza nei grafici. |
| Fasci e rette parametriche | ANA / SVI | Tetti per argomento in `vincoli_argomento` (REGOLA-ARG-01). |
| Tangenti a parabola e circonferenza | ANA / SVI | Mette a sistema l’equazione della conica e quella del fascio di rette e impone delta uguale a zero. Non accetta la formula di sdoppiamento. Riconosce il legame fra numero di soluzioni dell’equazione risolvente e numero di tangenti; controlla separatamente l’eventuale tangente verticale esclusa dalla forma esplicita del fascio, anche quando la risolvente scende al primo grado. |
| Studio di funzione (dominio, segno, intersezioni) | ANA / SVI / COM | Valuta con priorità la coerenza interna tra risultati e grafici. Dominio: impostare TUTTE le condizioni (anche quelle ridondanti) è ANA, calcoli SVI, rappresentazione sul piano cartesiano COM (con disuguaglianze, senza parentesi di intervallo). Segno e intersezioni con gli assi: impostare equazioni, disequazioni e sistemi è ANA (con peso ridotto/vale poco), calcoli SVI, rappresentazione cartesiana COM. |
| Esponenziali e logaritmi | ARG | Per la motivazione legata alla monotonia è sufficiente specificare com’è la base: maggiore di uno oppure compresa fra zero e uno. |

## Tetti per argomento

Controllati da `registro_evidenze.py check` ([REGOLA-ARG-01](../regole.md#regola-arg-01--tetti-per-argomento)); valgono se la prova comprende anche altri argomenti.

- `fasci_rette`, `fasci_parabole`, `fasci_circonferenze`: al massimo 100 punti su 1000 ciascuna, solo con altri argomenti
- `fasci_rette`, `fasci_parabole`, `fasci_circonferenze`, `retta_param`: al massimo 200 punti su 1000 in totale, solo con altri argomenti
- `retta_param`: al massimo 100 punti su 1000, solo con altri argomenti, solo se è presente almeno una fra `fasci_rette`, `fasci_parabole`, `fasci_circonferenze`

## Programma

Contenuti e abilità del programma del dipartimento. «minimo» = obiettivo minimo (asterisco del programma), «non minimo» = obiettivo non minimo. Il registro segna con «sì» nella colonna Minimo le evidenze su obiettivi minimi ([REGOLA-MIN-01](../regole.md#regola-min-01--obiettivi-minimi-almeno-600-su-1000)).

### Unità 1.1 · Equazioni e disequazioni

**Contenuti**

- minimo · Le disequazioni e le loro proprietà
- minimo · Le disequazioni di primo grado
- minimo · Le disequazioni di secondo grado
- minimo · Le disequazioni di grado superiore al secondo e le disequazioni fratte
- minimo · I sistemi di disequazioni
- minimo · Le equazioni e le disequazioni con valore assoluto
- minimo · Le equazioni e le disequazioni irrazionali

**Abilità**

- minimo · Risolvere disequazioni di primo e secondo grado
- minimo · Risolvere disequazioni di grado superiore al secondo e disequazioni fratte
- minimo · Risolvere sistemi di disequazioni
- minimo · Risolvere equazioni e disequazioni con valore assoluto e irrazionali

### Unità 1.2 · Funzioni, successioni, progressioni

**Contenuti**

- minimo · Le funzioni e le loro caratteristiche
- minimo · Le proprietà delle funzioni e le funzioni composte
- non minimo · Le successioni numeriche
- non minimo · Le progressioni aritmetiche e geometriche

**Abilità**

- minimo · Individuare dominio, iniettività, suriettività, biettività, simmetrie, monotonia, funzione inversa di una funzione
- minimo · Comporre due o più funzioni
- non minimo · Applicare il principio di induzione
- non minimo · Determinare i termini di una progressione noti alcuni elementi
- non minimo · Determinare la somma dei primi n termini di una progressione

### Unità 2.1 · Piano cartesiano e retta

**Contenuti**

- minimo · Le coordinate di un punto su piano
- minimo · La lunghezza ed il punto medio di un segmento. Il baricentro di un triangolo
- minimo · L’equazione di una retta
- minimo · La forma esplicita ed il coefficiente angolare
- minimo · Le rette parallele e perpendicolari
- minimo · La posizione reciproca di due rette
- minimo · La distanza di un punto da una retta
- minimo · I luoghi geometrici e la retta
- minimo · I fasci di rette

**Abilità**

- minimo · Passare dal grafico di una retta alla sua equazione e viceversa
- minimo · Determinare l’equazione di una retta dati alcuni elementi
- minimo · Determinare se due rette sono incidenti, parallele o perpendicolari
- minimo · Calcolare la distanza fra due punti e la distanza punto-retta
- minimo · Determinare punto medio di un segmento, baricentro di un triangolo, asse di un segmento, bisettrice di un angolo
- minimo · Operare con i fasci di rette

### Unità 2.2 · Parabola

**Contenuti**

- minimo · La parabola e la sua equazione
- minimo · La posizione di una retta rispetto ad una parabola
- minimo · Le rette tangenti ad una parabola
- minimo · Come determinare l’equazione di una parabola
- non minimo · I fasci di parabole

**Abilità**

- minimo · Tracciare il grafico di una parabola di data equazione
- minimo · Determinare l’equazione di una parabola dati alcuni elementi
- minimo · Stabilire la posizione reciproca di rette e parabole
- minimo · Trovare le rette tangenti a una parabola
- non minimo · Operare con i fasci di parabole
- non minimo · Risolvere particolari equazioni e disequazioni mediante la rappresentazione grafica di archi di parabole

### Unità 2.3 · Circonferenza

**Contenuti**

- minimo · La circonferenza e la sua equazione
- minimo · Retta e circonferenza
- minimo · Le rette tangenti
- minimo · Determinare l’equazione di una circonferenza
- minimo · La posizione di due circonferenze
- non minimo · I fasci di circonferenze

**Abilità**

- minimo · Tracciare il grafico di una circonferenza di data equazione
- minimo · Determinare l’equazione di una circonferenza dati alcuni elementi
- minimo · Stabilire la posizione reciproca di rette e circonferenze
- minimo · Operare con i fasci di circonferenze
- non minimo · Risolvere particolari equazioni e disequazioni mediante la rappresentazione grafica di archi di circonferenze

### Unità 2.4 · Ellisse e iperbole

**Contenuti**

- minimo · L’ellisse e l'iperbole e la loro equazione
- minimo · Le posizioni di una retta rispetto all’ellisse ed all'iperbole
- minimo · Come determinare l’equazione di un’ellisse o di un'iperbole
- non minimo · L’ellisse e le trasformazioni geometriche
- minimo · L’iperbole traslata ed equilatera

**Abilità**

- minimo · Tracciare il grafico di un’ellisse e di un’iperbole di data equazione
- minimo · Determinare l’equazione di una ellisse e di un’iperbole dati alcuni elementi
- minimo · Stabilire la posizione reciproca di retta ed ellisse, retta ed iperbole
- minimo · Trovare le rette tangenti a un’ellisse e ad un’iperbole
- non minimo · Determinare le equazioni di ellissi traslate ed iperboli equilatere e traslate
- non minimo · Risolvere particolari equazioni e disequazioni mediante la rappresentazione grafica di archi di ellissi e di iperboli

### Unità 2.5 · Coniche

**Contenuti**

- non minimo · Le sezioni coniche
- non minimo · L’equazione generale di una conica
- non minimo · La definizione di una conica mediante l’eccentricità
- non minimo · Le disequazioni di secondo grado in due incognite
- non minimo · Le coniche ed i problemi geometrici

**Abilità**

- non minimo · Studiare le coniche di equazione generica
- non minimo · Determinare le equazioni di luoghi geometrici
- non minimo · Determinare le soluzioni di sistemi parametrici con metodo grafico
- non minimo · Risolvere particolari equazioni e disequazioni mediante la rappresentazione grafica di archi di coniche
- non minimo · Risolvere problemi geometrici con l’utilizzo delle coniche

### Unità 3.1 · Esponenziali e logaritmi

**Contenuti**

- minimo · Le potenze con esponente reale
- minimo · La funzione esponenziale
- minimo · Le equazioni esponenziali
- minimo · Le disequazioni esponenziali
- minimo · La definizione di logaritmo
- minimo · Le proprietà dei logaritmi
- minimo · La funzione logaritmica
- minimo · Le equazioni logaritmiche
- minimo · Le disequazioni logaritmiche
- minimo · I logaritmi e le equazioni e disequazioni esponenziali

**Abilità**

- minimo · Applicare le proprietà delle potenze a esponente reale e le proprietà dei logaritmi
- minimo · Rappresentare il grafico di funzioni esponenziali e logaritmiche
- non minimo · Trasformare geometricamente il grafico di una funzione
- minimo · Risolvere equazioni e disequazioni esponenziali
- minimo · Risolvere equazioni e disequazioni logaritmiche

### Unità 4.1 · Statistica

**Contenuti**

- non minimo · I dati statistici
- non minimo · La rappresentazione grafica dei dati
- minimo · Gli indici di posizione centrale
- minimo · Gli indici di variabilità
- non minimo · I rapporti statistici

**Abilità**

- non minimo · Analizzare, classificare e interpretare distribuzioni singole e doppie di frequenze
- non minimo · Rappresentare graficamente dati statistici
- minimo · Calcolare gli indici di posizione centrale di una serie di dati
- minimo · Calcolare gli indici di variabilità di una distribuzione
- non minimo · Calcolare i rapporti statistici fra due serie di dati
