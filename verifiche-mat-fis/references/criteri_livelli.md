# Livelli, pesi e difficoltà del calcolo

Livelli cognitivi 1/2/3, pesi per anno e difficoltà 0–4. Criteri generali: [criteri disciplinari](criteri_disciplinari.md).

## Livelli cognitivi di esercizi e punti

Per i recuperi registra `--finalita recupero`. Usa la griglia NR/PR/R per argomento ([REGOLA-REC-01](regole.md#regola-rec-01--esiti-nrprr-e-superamento-per-argomento)); nessun registro delle evidenze ([REGOLA-REC-04](regole.md#regola-rec-04--nessun-registro-del-recupero)). Il prefisso REC da solo non basta.

Il livello cognitivo è distinto dalla difficoltà del calcolo 0–4 e compare in due fasi diverse.

1. **Scaletta (nuova verifica o versione).** Ogni esercizio e ogni suo punto ha un livello generale `1`, `2` o `3`, **senza la A**, secondo la distribuzione per classe della tabella sotto.
2. **Evidenze e correttore.** Ogni singola evidenza è classificata `1`, `1A`, `2`, `2A`, `3` o `3A` (colonna `Livello` del registro). Il livello dell'evidenza può essere diverso da quello del punto: dentro un esercizio convivono evidenze di livelli differenti. La `A` si aggiunge quando l'evidenza è di accesso.

Livelli, definiti qui e solo qui:

- **1:** risolvere problemi semplici in situazioni note. Riuscita attesa in media: 90%.
- **2:** risolvere problemi complessi in situazioni note. Riuscita attesa in media: 80%.
- **3:** risolvere problemi complessi in situazioni nuove. Riuscita attesa in media: 20%.

Le percentuali sono un riferimento per la taratura (si confrontano con le [statistiche](statistiche.md)), non un criterio di assegnazione: il livello si assegna dal tipo di problema e di situazione.

**Livello di default per tipo di azione** (punto di partenza da proporre; ogni eccezione si motiva al docente):

| Tipo di azione | Livello | Eccezione |
|---|---|---|
| Applicazione diretta di una formula o di una procedura già vista | 1 | — |
| Lettura di un dato da testo, grafico o tabella; conversione di unità | 1 | 2 se i dati vanno ricavati o combinati |
| Sviluppo con più passaggi di un metodo noto (sistemi, formule inverse, composizione di più formule) | 2 | 1 se i passaggi sono pochi e guidati |
| Impostazione del modello o scelta del metodo in un problema già visto | 2 | — |
| Interpretazione o giustificazione di un risultato in una situazione nota | 2 | 3 se richiede collegare più concetti |
| Scelta non guidata della strategia in una situazione non vista | 3 | — |
| Collegamento fra più concetti, caso limite o atipico, dimostrazione | 3 | — |

**Livello dell'evidenza.** Può essere qualsiasi: non è vincolato a ±1 rispetto al livello del punto della scaletta. Un'evidenza di accesso (`A`) può valere più dell'azione completa dello stesso punto. Il registro non ha una colonna «Motivo livello»: il motivo si mostra al docente in chat con la classificazione.

**Accesso (`A`).** Vale per tutti e tre i livelli: `1A`, `2A`, `3A` sono l'azione di ingresso nella richiesta di quel livello, svolgibile anche da chi non riesce a completarla (scelta e scrittura della formula, impostazione della strategia, schema o equazione). Le evidenze non A dello stesso livello sono le azioni successive: sviluppo, calcolo, interpretazione, giustificazione. Un'evidenza è `A` quando:
1. descrive **una sola azione** di accesso, con una traccia scritta autonoma;
2. si valuta **senza che lo studente completi il calcolo** né ottenga il risultato;
3. preferibilmente **non dipende dal risultato di un altro punto**: è una preferenza, non un vincolo. Se dipende da un risultato fornito o da un punto precedente, resta `A` purché l'azione sia valutabile da sola.

La sola lettura dei dati e il primo passaggio guidato non sono accesso.

**Obblighi** (segnalati come avvisi da `registro_evidenze.py check`): [REGOLA-LIV-03](regole.md#regola-liv-03--livelli-per-esercizio) per ogni esercizio e [REGOLA-LIV-02](regole.md#regola-liv-02--peso-dellaccesso) su tutta la verifica.

**Ogni livello si progetta, non si ottiene cambiando evidenze già scritte.** Classifica le evidenze mentre le costruisci ([registro_evidenze](registro_evidenze.md#3-livelli-delle-evidenze)), con il motivo: ciò che rende un'azione di accesso, ciò che rende un'azione `3` avanzata (per esempio scelta non guidata, collegamento fra più concetti, giustificazione, caso non standard: non solo più calcoli). Non cambiare il livello di un'evidenza già scritta per raggiungere una soglia: se manca una quota, aggiungi o riscrivi l'evidenza del livello mancante e ripesa gli altri massimi.

**Pesi per livello della classe** (il livello classe va sempre chiesto, mai presunto). Valgono per la scaletta e, sommando `N` e `NA`, per il registro:

| Classe | L1 | L2 | L3 |
|---|---|---|---|
| basso | 25% | 65% | 10% |
| medio | 20% | 65% | 15% |
| alto | 20% | 60% | 20% |

Sono bersagli; intervalli e avvisi: [REGOLA-LIV-01](regole.md#regola-liv-01--quote-dei-livelli). `registro_evidenze.py` segnala come avvisi anche le violazioni dell'accesso e dell'esercizio. Recupero e quiz sono esclusi.

## Pesi orientativi

Riferimento sul totale per tutte le classi, salvo indicazioni diverse della scheda: **ANA 35%, SVI 40%, ARG 10%, COM 15%**. È un suggerimento generico, mai vincolante: i massimi derivano dalle evidenze effettive, hanno totale libero ([REGOLA-EVI-01](regole.md#regola-evi-01--numero-delle-evidenze-e-punteggi)) e rispettano le priorità del singolo contenuto indicate nelle schede. Usa da 1 a 50 evidenze nell'intera verifica; il docente assegna a ciascuna una percentuale indipendente 0–100. Conserva le fasce della [griglia](griglia_valutazione.md); le indicazioni di livello distinguono le prestazioni ma non fissano percentuali uniche.

Ritara sempre sulla verifica: se grafici (e, in fisica, tabelle) sono pochi o assenti riduci molto COM; quando sono presenti attribuisci ai grafici in COM un peso nettamente maggiore di notazione, unità e altri aspetti. Se le argomentazioni da fornire sono poche o assenti riduci ARG, anche fino a zero. Le regole di dettaglio sono nella [guida ai pesi](registro_evidenze.md#4-pesi).

## Difficoltà del calcolo risolutivo

Scala: 0 = non utilizzabile perché non noto agli studenti; 1 = banale; 2 = facile; 3 = richiede attenzione ma fattibile; 4 = difficile. Vale per matematica e fisica. Quando lo studente risolve un'equazione, una disequazione o un sistema per giungere al risultato (SVI), il peso di SVI rispetto alla sola scrittura della relazione (ANA) cresce con la difficoltà indicata e con la complessità del problema.

| Argomento | Prima | Seconda | Terza | Quarta | Quinta |
|---|---|---|---|---|---|
| Proprietà delle potenze | 2 | 1 | 1 | 1 | 1 |
| Proporzionalità diretta e inversa | 3 | 2 | 1 | 1 | 1 |
| Seno, coseno, sen^{-1}, cos^{-1} | 4 | 4 | 3 | 2 | 1 |
| Tangente e tg^{-1} | 4 | 4 | 4 | 3 | 2 |
| Equazioni di primo grado | 2 | 2 | 1 | 1 | 1 |
| Equazioni riconducibili al primo grado mediante scomposizione | 3 | 2 | 2 | 1 | 1 |
| Disequazioni di primo grado | 3 | 3 | 2 | 1 | 1 |
| Disequazioni riconducibili al primo grado mediante scomposizione | 4 | 4 | 3 | 2 | 2 |
| Equazioni e disequazioni irrazionali e con valori assoluti | 0 | 4 | 4 | 3 | 2 |
| Equazioni di secondo grado da risolvere con il delta | 0 | 2 | 1 | 1 | 1 |
| Disequazioni di secondo grado da risolvere con il delta dell'equazione associata | 0 | 4 | 3 | 2 | 2 |
| Disequazioni fratte e disequazioni prodotto | 4 | 4 | 3 | 2 | 2 |
| Sistemi di equazioni | 0 | 3 | 2 | 2 | 1 |
| Sistemi di disequazioni | 4 | 4 | 3 | 2 | 2 |
| Equazioni di terzo grado o superiore | 0 | 0 | 4 | 3 | 3 |
| Disequazioni di terzo grado o superiore | 0 | 0 | 4 | 4 | 4 |
| Equazioni e disequazioni esponenziali e logaritmiche | 0 | 0 | 4 | 4 | 4 |
| Equazioni e disequazioni goniometriche | 0 | 0 | 0 | 4 | 4 |
| Limiti | 0 | 0 | 0 | 0 | 4 |
| Derivate | 0 | 0 | 0 | 0 | 3 |
| Integrali | 0 | 0 | 0 | 0 | 4 |
