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

## Obiettivi minimi

Dal programma del dipartimento (voci contrassegnate con asterisco); da rivedere con il docente.

- **Disequazioni algebriche** (`diseq_algebriche`)
  - Risolvere disequazioni di primo e secondo grado
  - Risolvere disequazioni di grado superiore al secondo e disequazioni fratte
  - Risolvere sistemi di disequazioni
  - Le disequazioni e le loro proprietà
  - Le disequazioni di primo grado
- **Valore assoluto e irrazionali** (`val_ass_irrazionali`)
  - Risolvere equazioni e disequazioni con valore assoluto e irrazionali
  - Le equazioni e le disequazioni con valore assoluto
  - Le equazioni e le disequazioni irrazionali
- **Proprietà delle funzioni** (`funzioni_proprieta`)
  - Individuare dominio, iniettività, suriettività, biettività, simmetrie, monotonia, funzione inversa di una funzione
  - Comporre due o più funzioni
  - Le funzioni e le loro caratteristiche
  - Le proprietà delle funzioni e le funzioni composte
- **Piano cartesiano** (`piano_cart_segmento`)
  - Determinare punto medio di un segmento, baricentro di un triangolo, asse di un segmento, bisettrice di un angolo
  - Le coordinate di un punto su piano
  - La lunghezza ed il punto medio di un segmento. Il baricentro di un triangolo
- **Retta** (`retta_analitica`)
  - Passare dal grafico di una retta alla sua equazione e viceversa
  - Calcolare la distanza fra due punti e la distanza punto-retta
  - La distanza di un punto da una retta
  - I luoghi geometrici e la retta
- **Fasci di rette** (`fasci_rette`)
  - Determinare se due rette sono incidenti, parallele o perpendicolari
  - Operare con i fasci di rette
  - Le rette parallele e perpendicolari
  - La posizione reciproca di due rette
  - I fasci di rette
- **Retta nel piano in forma parametrica** (`retta_param`)
  - Determinare l’equazione di una retta dati alcuni elementi
  - L’equazione di una retta
  - La forma esplicita ed il coefficiente angolare
- **Parabola** (`parabola_analitica`)
  - Tracciare il grafico di una parabola di data equazione
  - Stabilire la posizione reciproca di rette e parabole
  - La parabola e la sua equazione
  - Le rette tangenti ad una parabola
- **Fasci di parabole** (`fasci_parabole`)
  - Determinare l’equazione di una parabola dati alcuni elementi
  - Trovare le rette tangenti a una parabola
  - La posizione di una retta rispetto ad una parabola
  - Come determinare l’equazione di una parabola
- **Circonferenza** (`circonferenza_analitica`)
  - Tracciare il grafico di una circonferenza di data equazione
  - Stabilire la posizione reciproca di rette e circonferenze
  - La circonferenza e la sua equazione
  - Le rette tangenti
  - La posizione di due circonferenze
- **Fasci di circonferenze** (`fasci_circonferenze`)
  - Determinare l’equazione di una circonferenza dati alcuni elementi
  - Operare con i fasci di circonferenze
  - Retta e circonferenza
  - Determinare l’equazione di una circonferenza
- **Ellisse e iperbole** (`ellisse_iperbole`)
  - Tracciare il grafico di un’ellisse e di un’iperbole di data equazione
  - Determinare l’equazione di una ellisse e di un’iperbole dati alcuni elementi
  - Stabilire la posizione reciproca di retta ed ellisse, retta ed iperbole
  - Trovare le rette tangenti a un’ellisse e ad un’iperbole
  - L’ellisse e l'iperbole e la loro equazione
- **Esponenziali** (`esponenziali`)
  - Applicare le proprietà delle potenze a esponente reale e le proprietà dei logaritmi
  - Risolvere equazioni e disequazioni esponenziali
  - Le potenze con esponente reale
  - La funzione esponenziale
  - Le equazioni esponenziali
- **Logaritmi** (`logaritmi`)
  - Rappresentare il grafico di funzioni esponenziali e logaritmiche
  - Risolvere equazioni e disequazioni logaritmiche
  - La definizione di logaritmo
  - Le proprietà dei logaritmi
  - La funzione logaritmica
- **Indici di posizione e variabilità** (`stat_indici_variabilita`)
  - Calcolare gli indici di posizione centrale di una serie di dati
  - Calcolare gli indici di variabilità di una distribuzione
  - Gli indici di posizione centrale
  - Gli indici di variabilità
