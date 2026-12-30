# Matematica: classe 3

Età indicativa: 16–17 anni. Ambito: prove scritte e laboratorio. Si legge con i [criteri disciplinari](../criteri_disciplinari.md), validi sia per progettare la prova sia per il correttore; la difficoltà del calcolo per anno è nella tabella unica dei criteri.

## Argomenti predefiniti

Proposta precompilata: il docente conferma, seleziona, rimuove, aggiunge o rinomina; le personalizzazioni prevalgono e non modificano questo file salvo richiesta esplicita. Una riga per sigla, nell'ordine di svolgimento: «Minimo» vale per tutta la riga ([REGOLA-MIN-01](../regole.md#regola-min-01--obiettivi-minimi-almeno-il-60-del-totale)), «Programma» ne elenca i contenuti.

| Sigla | Argomento | Minimo | Programma |
|---|---|---|---|
| diseq_algebriche | Disequazioni algebriche | sì | disequazioni e proprietà; primo e secondo grado; grado superiore e fratte; sistemi di disequazioni |
| val_ass_irrazionali | Valore assoluto e irrazionali | sì | equazioni e disequazioni con valore assoluto; equazioni e disequazioni irrazionali |
| funzioni_proprieta | Proprietà delle funzioni | sì | funzioni e caratteristiche; proprietà delle funzioni; funzioni composte e inverse |
| successioni_progressioni | Successioni e progressioni | no | successioni numeriche; progressioni aritmetiche e geometriche; principio di induzione |
| piano_cart_segmento | Piano cartesiano | sì | coordinate di un punto; lunghezza e punto medio di un segmento; baricentro di un triangolo |
| retta_analitica | Retta | sì | equazione della retta e coefficiente angolare; rette parallele e perpendicolari; posizione reciproca; distanza punto-retta; luoghi geometrici |
| fasci_rette | Fasci di rette | no | fasci di rette |
| retta_param | Equazioni parametriche della retta | no | equazioni parametriche della retta |
| parabola_analitica | Parabola | sì | parabola e sua equazione; posizione di una retta; rette tangenti; determinazione dell'equazione |
| fasci_parabole | Fasci di parabole | no | fasci di parabole |
| circonferenza_analitica | Circonferenza | sì | circonferenza e sua equazione; retta e circonferenza; tangenti; determinazione dell'equazione; posizione di due circonferenze |
| fasci_circonferenze | Fasci di circonferenze | no | fasci di circonferenze |
| ellisse | Ellisse | sì | ellisse e sua equazione; posizioni di una retta; determinazione dell'equazione; ellisse e trasformazioni geometriche |
| iperbole | Iperbole | sì | iperbole e sua equazione; posizioni di una retta; determinazione dell'equazione; iperbole traslata ed equilatera |
| coniche | Coniche | no | sezioni coniche; equazione generale; eccentricità; disequazioni di secondo grado in due incognite; problemi geometrici |
| exp_funzione | Funzione esponenziale e grafico | sì | potenze con esponente reale; funzione esponenziale e grafico |
| exp_eq_elementari | Equazioni esponenziali elementari | sì | equazioni esponenziali elementari |
| exp_diseq_elementari | Disequazioni esponenziali elementari | sì | disequazioni esponenziali elementari |
| exp_eq_non_elementari | Equazioni esponenziali non elementari | sì | equazioni esponenziali riconducibili alle elementari |
| exp_diseq_non_elementari | Disequazioni esponenziali non elementari | sì | disequazioni esponenziali riconducibili alle elementari |
| log_funzione | Funzione logaritmica e grafico | sì | definizione e proprietà dei logaritmi; funzione logaritmica e grafico |
| log_eq_elementari | Equazioni logaritmiche elementari | sì | equazioni logaritmiche elementari |
| log_diseq_elementari | Disequazioni logaritmiche elementari | sì | disequazioni logaritmiche elementari |
| log_eq_non_elementari | Equazioni logaritmiche non elementari | sì | equazioni logaritmiche riconducibili alle elementari; logaritmi nelle equazioni esponenziali |
| log_diseq_non_elementari | Disequazioni logaritmiche non elementari | sì | disequazioni logaritmiche riconducibili alle elementari; logaritmi nelle disequazioni esponenziali |
| stat_distribuzioni | Distribuzioni statistiche | no | dati statistici; rappresentazione grafica dei dati; rapporti statistici |
| stat_indici_variabilita | Indici di posizione e variabilità | sì | indici di posizione centrale; indici di variabilità |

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
| Tangenti a parabola e circonferenza | ANA / SVI | Mette a sistema l'equazione della conica e quella del fascio di rette e impone delta uguale a zero. Non accetta la formula di sdoppiamento. Riconosce il legame fra numero di soluzioni dell'equazione risolvente e numero di tangenti; controlla separatamente l'eventuale tangente verticale esclusa dalla forma esplicita del fascio, anche quando la risolvente scende al primo grado. |
| Studio di funzione (dominio, segno, intersezioni) | ANA / SVI / COM | Valuta con priorità la coerenza interna tra risultati e grafici. Dominio: impostare TUTTE le condizioni (anche quelle ridondanti) è ANA, calcoli SVI, rappresentazione sul piano cartesiano COM (con disuguaglianze, senza parentesi di intervallo). Segno e intersezioni con gli assi: impostare equazioni, disequazioni e sistemi è ANA (con peso ridotto/vale poco), calcoli SVI, rappresentazione cartesiana COM. |
| Esponenziali e logaritmi | ARG | Per la motivazione legata alla monotonia è sufficiente specificare com'è la base: maggiore di uno oppure compresa fra zero e uno. |

## Tetti per argomento

Controllati da `registro_evidenze.py check` ([REGOLA-ARG-01](../regole.md#regola-arg-01--tetti-per-argomento)); valgono se la prova comprende anche altri argomenti.

- `fasci_rette`, `fasci_parabole`, `fasci_circonferenze`: al massimo il 10% del totale ciascuna, solo con altri argomenti
- `fasci_rette`, `fasci_parabole`, `fasci_circonferenze`, `retta_param`: al massimo il 20% del totale insieme, solo con altri argomenti
- `retta_param`: al massimo il 10% del totale, solo con altri argomenti, solo se è presente almeno una fra `fasci_rette`, `fasci_parabole`, `fasci_circonferenze`
