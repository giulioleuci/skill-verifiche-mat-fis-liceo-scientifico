# Correttore

Procedura unica per `correttore` (evidenze e registro Excel della prova fornita), `genera-correttore` (documenti delle sole revisioni approvate) e `rigenera-correttore` (modifiche del registro e note del docente). Leggi questo file, i [criteri disciplinari](criteri_disciplinari.md) e la sola scheda di classe in `schede/`. Gli altri riferimenti servono solo nella fase indicata: [griglia ufficiale](griglia_valutazione.md) per fasce e conversioni, [latex](latex.md) per regole comuni e compilazione, [progetto](progetto.md) per revisioni, ID, note, approvazioni e collegamenti fra materiali, [supporti della prova](supporti_prova.md) per costanti, formule, formulari e mappe.

## 1. Contesto e risoluzione

Identifica comando, materia e anno dal contesto prima di caricare riferimenti; per prove miste usa soltanto le schede delle materie coinvolte. Riusa preferenze e programma già confermati, senza riproporre il questionario completo delle preferenze.

1. Identifica materia, anno, indirizzo e tipo di prova: scritto o laboratorio.
2. Acquisisci il testo completo della verifica (testo, PDF o foto) e gli argomenti con nomi sintetici forniti o confermati dal docente, partendo dall’elenco predefinito della scheda come proposta. Chiarisci subito parti illeggibili, dati incoerenti o richieste ambigue.
3. Conferma sempre quali contenuti dell’anno in corso sono stati svolti; per gli anni precedenti usali senza nuova conferma, salvo dubbi specifici. L’elenco predefinito non attesta il programma svolto: non inventare argomenti né attribuire al docente contenuti non confermati.
4. Acquisisci standard di riferimento, eventuali pesi imposti, soluzione del docente, metodi richiesti o esclusi, adattamenti concordati pertinenti e preferenze mancanti. Riusa metodi e soluzioni del docente.
5. Chiedi soltanto se necessari durata, livello della classe (basso, medio o alto, sempre da chiedere se non noto), strumenti ulteriori rispetto alla calcolatrice sempre disponibile e vincoli della singola prova.

Non fissare durata, livello, programma svolto o percentuali come valori automatici. Riassumi il contesto e prosegui soltanto sulle parti che non dipendono da informazioni ancora da chiarire.

Risolvi ogni punto con metodi consentiti per quella classe. Riproduci tutti i passaggi quantitativi con gli script di `calcoli/` ([calcoli](calcoli.md)): nel correttore e nello svolgimento ogni valore, formula e grafico è `\ris{chiave}` (`calcoli.py applica`), mai digitato dall'agente; prima di compilare esegui `calcoli.py lint` e correggi i numeri orfani. Acquisisci costanti, formule, formulari e mappe concettuali effettivamente disponibili: non premiare il richiamo autonomo di ciò che è già fornito e non penalizzare l’uso dei supporti consentiti; valuta le azioni ancora richieste. I risultati intermedi già forniti nel testo sono dati disponibili: non valutarli come scelte autonome.

## 2. Costruzione delle evidenze

Applica la griglia ordinaria alla soluzione concreta (le [griglie d'esame](griglia_valutazione.md#griglie-dellesame-di-stato-solo-su-richiesta-esplicita) solo se il docente le chiede: matematica, fisica o mista, con i loro indicatori ANA/IND/SVI/ARG o ANA/SVI/DAT/ARG e massimi fissi per indicatore, senza COM), con i confini degli indicatori dei criteri disciplinari. Non imporre i quattro indicatori in ogni punto. Prevedi ANA per scelte autonome osservabili; non assegnarla a formule o risultati intermedi già forniti, né a procedure abituali prive di scelta distinta: il loro uso successivo può essere valutato secondo ciò che lo studente deve effettivamente fare. Motiva l’assenza di ANA quando altrimenti attesa.

Risolvi integralmente ogni richiesta con il programma confermato e i metodi del docente. Ricava passaggi osservabili specifici per ogni punto/gruppo, senza aggiungere richieste.

**Granularità.** Prima di costruire le evidenze chiedi al docente la granularità: alta (default per tutta la prova), media o bassa; accetta personalizzazioni per singolo esercizio. Accorpa solo azioni compatibili dello stesso esercizio, indicatore e argomento, e solo quando la percentuale di completamento del passaggio è facilmente identificabile; nel dubbio lascia separato. Un gruppo specifica esattamente quali punti comprende. Se le azioni osservabili non bastano per applicare la scelta in un esercizio, non inventare azioni né accorpare azioni eterogenee: usa la granularità più vicina applicabile e spiega al docente dove e perché hai derogato.

| Granularità | Costruzione e obiettivo descrittivo |
|---|---|
| Alta (default) | Evidenze strette; accoppia al massimo due azioni e soltanto calcoli simili. Descrivi soprattutto se l’azione è stata svolta o non svolta. |
| Media | Accorpa più azioni simili o dello stesso dominio, se omogenee. Descrivi se sono state svolte tutte, parzialmente o non svolte. |
| Bassa | Accorpa più azioni, anche numerose, solo se sufficientemente simili e omogenee. Descrivi se sono state svolte tutte, abbastanza, poco o non svolte. |

Esempi: ad alta granularità si possono accoppiare la risoluzione di due equazioni dello stesso tipo, non la scelta del modello e l’interpretazione del risultato; a media granularità si possono valutare insieme tre calcoli omogenei di cinematica, distinguendo riuscita completa, parziale e assente; a bassa granularità si possono riunire cinque applicazioni dello stesso procedimento, distinguendo tutte, abbastanza (per esempio 3–4), poco (1–2) e nessuna. Adatta le soglie al numero di azioni e alla loro importanza, senza intervalli meccanici. La granularità governa ampiezza e descrizione dell’evidenza, non fasce e percentuali della griglia.

**Strategie alternative.** Quando esistono più strategie valide, individua azioni e risultati equivalenti prima di pesare. Distribuisci criteri e massimi in modo che percorsi diversi, se corretti, ottengano punteggi analoghi; esplicita nel correttore le alternative ammesse e non imporre una sequenza esclusiva.

**Criteri per contenuto.** Consulta le voci pertinenti dei [criteri disciplinari](criteri_disciplinari.md#criteri-comuni-classi-15) e della scheda di classe. Per le intersezioni in geometria analitica, valuta in ARG la spiegazione «intersezione = sistema» con l'associazione di ogni equazione al suo luogo. Per lo studio di funzione usa la ripartizione degli indicatori dei criteri comuni. Per i problemi con vettori usa la [sequenza di fisica](criteri_disciplinari.md#fisica-riferimenti-validi-in-ogni-classe).

**Numero, campi e ordine.** Ogni versione ha da 1 a 50 evidenze complessive, massimi interi positivi (qualsiasi granularità), totale 1000. **Il massimo assoluto è 50 evidenze**: non superarlo e accorpa se serve. Usa il numero che la prova giustifica, senza riempire il tetto. Le evidenze riferite agli esercizi conservano l’associazione a esercizio e argomento e vengono prima; le eventuali evidenze complessive vanno in fondo, con `Intero elaborato` in `Esercizio` e `Punto/gruppo`, sigla riservata `TRASVERSALE` e nome `Competenze trasversali`, senza associarle a un punto della prova. Proponi COM complessiva solo dopo aver chiesto al docente se la desidera; ARG complessiva non è proposta di default, ma può esserlo per una ragione specifica da spiegare e sottoporre al docente.

**ID e sigle.** ID consecutivi da `E01` nell’ordine delle righe. Dopo inserimenti, eliminazioni o riordini rinumera l’intero registro; conserva nel [progetto](progetto.md) la mappa dalla revisione precedente alla nuova, comprese le derivazioni di accorpamenti e separazioni. Associa note, riferimenti e varianti alle azioni tramite questa mappa, non al numero riutilizzato. Le sigle sono **solo quelle delle schede** (`references/schede/*.md`, colonna sigla) e il nome è quello della scheda; `registro_xlsx.py check` rifiuta le altre. Riporta sigla e nome in colonne distinte; nel LaTeX le sigle hanno `\_`.

## 2bis. Livelli delle evidenze

Fase distinta dalla scaletta: la scaletta fissa solo i livelli `1/2/3` di esercizi e punti. Qui classifichi **ogni evidenza** con `1`, `1A`, `2`, `2A`, `3` o `3A` secondo i [criteri](criteri_disciplinari.md#livelli-di-difficoltà-della-richiesta), con il motivo (cosa fa di una evidenza un accesso, cosa rende avanzata una `3`). Il livello dell’evidenza può differire da quello del punto della scaletta.

- Per ogni esercizio e per ogni livello N presente: almeno una `NA`; per N = 2 e 3 anche almeno una evidenza non A.
- Evidenze di livello 1 non A: facoltative.
- Quote su tutta la verifica: L1 20–25%, L3 10–20%, e `1A`, `2A`, `3A` ciascuna almeno il 30% del proprio livello.
- Le evidenze `Intero elaborato` non sono soggette agli obblighi per esercizio.

Costruisci le evidenze già con il livello giusto, non promuoverle dopo. Mostra la classificazione al docente insieme al registro (§6), senza seconda approvazione dedicata. Se cambia la scaletta o l’evidenza, riclassifica.

## 3. Pesi

Distribuisci i massimi per importanza, difficoltà e tempo delle azioni effettivamente osservabili, entro i vincoli per livello dei [criteri](criteri_disciplinari.md#livelli-di-difficoltà-della-richiesta): ogni evidenza eredita il livello dalla classificazione di [§2bis](#2bis-livelli-delle-evidenze) (`1`, `1A`, `2`, `2A`, `3`, `3A`). Non cambiare il livello di un’evidenza già scritta per raggiungere una soglia (30% di accessi in L2, quote di L1 e L3): se manca una quota, aggiungi o riscrivi l’evidenza e ripesa. I pesi orientativi dei criteri disciplinari e le priorità della scheda non impongono evidenze mancanti; rispetta i limiti per argomento indicati dalle schede.

- Per ogni esercizio o argomento senza grafici e tabelle, COM non supera il 10% del relativo totale, salvo brainstorming e accordo esplicito con il docente.
- Con grafici, distingui le evidenze grafiche da quelle di sola forma: il grafico pesa nettamente più di notazione, unità e sequenza delle formule dello stesso esercizio; se serve riserva a questi aspetti una piccola parte del COM dell’esercizio, orientativamente il 20%. Ogni grafico riceve un peso motivato dalla sua richiesta; non imporre confronti fra i COM di esercizi diversi, così più esercizi grafici possono coesistere.
- Riduci o rimuovi ARG quando le argomentazioni sono poche, assenti o estremamente banali.
- Il peso di SVI rispetto alla sola traduzione ANA cresce con la difficoltà del calcolo nell’anno (tabella nei criteri disciplinari) e con la complessità del problema. A difficoltà 1–2 il calcolo pesa poco e ANA può pesare quanto SVI, più o molto di più; a 3 SVI pesa più della sola traduzione; a 4 riceve il peso maggiore; a 0 il contenuto non è utilizzabile senza averne chiarito il programma. Considera il metodo realmente svolto: può rendere il calcolo più semplice.
- **Fisica: sostituzioni numeriche sempre separate dai calcoli letterali**, salvo casi eccezionali da motivare al docente. Le evidenze di derivazione (SVI) descrivono soltanto il procedimento in lettere e non nominano numeri, calcoli o unità dei risultati. I valori numerici (sostituzione dei dati, calcolo, unità, risultati intermedi e finali) stanno in un'unica evidenza SVI per esercizio, con `Punto/gruppo` che elenca i punti coinvolti separati da virgole e collocata dopo le derivazioni; il suo peso segue numero e difficoltà dei calcoli. Il risultato di una derivazione letterale corretta non perde credito per un errore numerico, e viceversa. In matematica una sostituzione numerica in formule già valutate ha peso basso; accorpala alla derivazione quando compatibile. Accorpa derivazioni consecutive della stessa catena, con stesso esercizio, indicatore e argomento; non premiare due volte una derivazione già svolta. Le sole sostituzioni restano con i calcoli del medesimo tipo, distinte dalla soluzione di condizioni nuove.

## 4. Livelli osservabili

Titoli, svolgimenti e livelli descrivono ciò che lo studente scrive, calcola, rappresenta o giustifica, con verbi alla terza persona singolare. Lo svolgimento docente è completo: dati, impostazione, formule, passaggi letterali e numerici, condizioni, unità, deduzioni e risultati; un passaggio per voce numerata.

Ogni evidenza ha da tre a cinque descrizioni concrete: **non raggiunto, base e avanzato obbligatori**; iniziale e intermedio solo per azioni complesse, articolate o composte da più parti, anche separatamente. Mantieni fasce e percentuali assegnabili della griglia: la descrizione binaria o graduata orienta la lettura delle prestazioni, non elimina fasce né impone percentuali; i livelli omessi non modificano fasce o percentuali. Nelle evidenze composte nomina la parte specifica solo quando essenziale, altrimenti descrivi quante parti sono riuscite. I livelli possono richiamare i numeri dei propri passaggi, indicando riuscita ed errori osservati.

Ogni livello è autonomo, senza confronti con il precedente. Sotto l’avanzato descrivi nella stessa frase anche ciò che ancora manca, senza etichette aggiuntive; nell’avanzato soltanto le azioni svolte. Non dedurre aiuti dalla prestazione: citali solo se documentati. La piena riuscita di una consegna semplice vale 100%, senza originalità o prestazioni fuori consegna.

## 5. Valutazione ed errori

Questa sezione descrive come il **docente** assegna le percentuali con il correttore. L'agente non la applica agli elaborati degli alunni (nessun punteggio né voto, [correzione](correzione.md#0-divieto-nessun-punteggio-nessun-voto)); gli serve per riconoscere errore trascinato e alternative e segnalarli al docente a parole.

Punti ottenuti = massimo × percentuale / 100. Le percentuali delle evidenze sono indipendenti, restano 0–100 e non devono sommare a 100. Aggrega con somma ottenuti / somma massimi, conservando i decimali fino all’arrotondamento finale della griglia. Nessuna quota interna agli indicatori, percentuale negativa o detrazione duplicata.

Penalizza l’errore nell’evidenza in cui nasce. I passaggi successivi coerenti con il dato errato possono ottenere il massimo se plausibili e di difficoltà equivalente. Valuta separatamente nuovi errori indipendenti e controlli richiesti omessi. Se l’errore semplifica il seguito, motiva quale sviluppo resta osservabile. Le disposizioni generali della griglia restano separate.

ARG valuta giustificazioni indispensabili e non banali, senza numero fisso per esercizio o frasi finali di routine. Accetta una frase breve, formula commentata, freccia annotata o disegno con didascalia equivalente. Giustificazione assente: zero nella relativa evidenza ARG, senza ridurre di nuovo ANA/SVI. Controlli di plausibilità soltanto se evidenti e significativi.

COM valuta lo stesso errore ripetuto una volta per evidenza; nessuna detrazione per occorrenza. Richiedi gli argomenti degli operatori anche nei passaggi intermedi. Se un simbolo ambiguo esprime un errore concettuale, assegnalo al contenuto pertinente senza duplicarlo in COM. Formula diretta, derivazione letterale, sostituzione finale e unità seguono i criteri disciplinari.

## 6. Registro Excel prima del LaTeX

Prepara e mostra al docente `registri/registro_<V>.xlsx` (partendo da `registri/evidenze_<V>.json`), una riga per evidenza. In chat collega il file, mostra i riepiloghi di `check` per esercizio, indicatore e sigla, le modifiche e le scelte aperte. Offri la calibrazione Base come controllo facoltativo (§10). Campi:

`ID evidenza`, `Esercizio`, `Indicatore`, `Sigla argomento`, `Max`, `% esercizio`, `% verifica`, `Punto/gruppo`, `Descrizione evidenza`, `Nome completo argomento`, `Livello`, `Note utente`. Nel foglio `Esercizio`, `Indicatore`, `Sigla argomento` (l'id dell'argomento) e `Max` sono adiacenti e in quest'ordine. Il JSON conserva l'ordine dei campi dello schema (`Punto/gruppo` dopo `Esercizio`): l'ordine delle colonne vale solo per il foglio Excel, e `check` e `update` leggono ancora i fogli con il vecchio ordine.

Le colonne `% esercizio` e `% verifica` sono calcolate dallo script e non fanno parte dello schema JSON: mostrano, per ogni evidenza, la percentuale del suo `Max` rispetto al totale dell'esercizio e rispetto al totale della verifica (1000), arrotondate all'intero più vicino. Sono puramente indicative: la somma delle percentuali può non fare 100.

`Livello` vale `1`, `1A`, `2`, `2A`, `3` o `3A`. `Note utente` è inizialmente vuota. Le due colonne percentuale (`% esercizio`, `% verifica`) sono inserite dallo script subito dopo `Max` e non vanno incluse nel JSON. Il formato predefinito (`merged`) unisce la cella `Descrizione evidenza` su quattro colonne contigue (I:L, dopo lo spostamento delle percentuali) e sposta a destra i campi successivi; non chiedere se applicarlo. Usa `--layout flat` soltanto se il docente chiede esplicitamente un foglio senza celle unite, senza proporgli di scegliere. `check`, `update` e `progetto.py` leggono sia i registri nuovi (con colonne percentuale) sia quelli vecchi (senza) e quelli senza `Livello`, che `check` rifiuta finché non si aggiorna; `update` salva nel layout indicato, `merged` per default. Lo script applica lo stile scuro del registro.

Dalla radice della skill (richiede `openpyxl`):

| Comando | Effetto |
|---|---|
| `python scripts/registro_xlsx.py write NN_NOME V --classe medio` | Crea `registri/registro_<V>.xlsx` da `registri/evidenze_<V>.json`; rifiuta destinazioni esistenti. |
| `python scripts/registro_xlsx.py check NN_NOME V --classe medio` | Valida schema, campi, totale e livelli e stampa i riepiloghi per esercizio, indicatore, sigla argomento e livello. |
| `python scripts/registro_xlsx.py write NN_NOME V --classe medio --griglia fisica` | Solo per le griglie d'esame su richiesta (`matematica`, `fisica`, `mista`): impone i massimi per indicatore: matematica ANA 250, IND 300, SVI 250, ARG 200; fisica e mista ANA 250, SVI 300, DAT 250, ARG 200. `check` e `update` accettano la stessa opzione; senza, IND o DAT rilevano la griglia. |
| `python scripts/registro_xlsx.py update NN_NOME V --classe medio` | Solo per aggiornamenti espliciti: conserva le note per ID e rifiuta eliminazioni di evidenze annotate o note in conflitto. |

Gli input sono validati prima della sostituzione atomica del file; i formati non riconosciuti sono rifiutati. Non aggirare gli errori riscrivendo il registro a mano. Se una rinumerazione cambia il significato di un ID annotato, non usare `update`: conserva il registro precedente, associa le note alle azioni tramite la mappa delle revisioni, crea un nuovo registro con `write` e controlla a mano note e riferimenti.

Attendi revisione e conferma esplicita del docente sulla revisione precisa. Il docente può modificare campi e `Note utente`; dopo la conferma rileggi il file e usa `check`, non la proposta originaria. Errori, campi mancanti, associazioni incoerenti, massimi non interi o non positivi, totale diverso da 1000, conteggio fuori 1–50 o livelli fuori dagli intervalli (L1 20–25%, L3 10–20%, accessi `1A`/`2A`/`3A` sotto il 30% del proprio livello, esercizio senza `NA` per un livello presente o senza evidenza non A per i livelli 2 e 3) impediscono il LaTeX: proponi correzioni, aggiorna esplicitamente conservando le note, chiedi l’approvazione della nuova revisione, poi rileggi e controlla. Non chiedere una seconda approvazione di un registro invariato già approvato. Registra l’approvazione con l’impronta del file tramite `progetto.py approva` ([progetto](progetto.md)).

Chiedi nello stesso turno, se ancora da decidere, se il docente vuole nel correttore la descrizione scritta dei livelli osservabili. Per impostazione predefinita non inserirla; aggiungila solo su richiesta e registra la scelta per la versione. La scelta riguarda la presenza dei livelli nel documento, non i criteri interni usati per costruire le evidenze.

## 7. Standard, varianti e prove adattate

Anche se ricevi tutte le versioni insieme, fai revisionare e approvare prima i registri standard e delle varianti ordinarie. Solo dopo approfondisci gli adattamenti e prepara i registri delle prove adattate dalla revisione approvata, ereditando metodi, criteri, preferenze e stile pertinenti; richiedono una conferma successiva distinta. Una conferma può coprire più registri identificati della stessa fase, mai standard e prove adattate insieme. Lo standard può già essere generato senza attendere le prove adattate.

Applica i criteri comuni per [varianti e prove adattate](generatore.md#5-varianti-ordinarie). Segui il testo ricevuto senza riscriverlo: se non mantiene gli stessi argomenti verificati, difficoltà e profondità dello standard, segnala il conflitto e chiedi come riallinearlo prima di procedere. Confronta punti mantenuti, modificati e assenti, escludi le evidenze delle richieste eliminate e ricalibra a 1000 ogni versione. Non penalizzare misure dispensative o attività non richieste; segnala l’effetto degli strumenti compensativi sulle azioni osservabili. Il confronto automatico non certifica l’equivalenza didattica.

Ogni versione ha i propri file con suffisso `_<V>` ([cartelle](cartelle.md#2-percorso-non-quiz-tipo-prova)): registro in `registri/`, correttore ed eventuale svolgimento in `correttori/`, senza sovrascrivere altre versioni; gli aggiornamenti sono espliciti e non sovrascrivono silenziosamente dati precedenti. Mantieni gli ID delle evidenze corrispondenti, registra accorpamenti e separazioni e conserva l’associazione fra punti. Per BES, inclusi DSA, usa la denominazione prove adattate, acquisisci insieme al testo formulario o mappa concettuale concordati e chiedi se ne servono di specifici, senza modificare difficoltà, argomenti e profondità. Per dislessia dichiarata chiedi, se non già deciso, se usare OpenDyslexic per il solo testo dello svolgimento studenti; attendi la risposta e verifica motore e font. Il correttore docente conserva il motore ordinario.

## 8. Generazione e consegna

Rileggi e valida il registro approvato. Usa `scripts/correttore.py` per le griglie ordinarie e d'esame. Il laboratorio usa la griglia autonoma [concordata](criteri_disciplinari.md#laboratorio-di-fisica-classi-15). Per i sorgenti preesistenti senza soluzione strutturata puoi mantenere il TeX e applicare i controlli abituali, oppure migrare i passaggi nel formato seguente.

### Soluzione condivisa

Scrivi `correttori/soluzione_<V>.json` con i soli contenuti da redigere. Il registro approvato fornisce ordine, titoli delle azioni, indicatori, argomenti, punti, massimi e note del docente. La fonte della revisione è `versioni.<V>.approvazioni.registro.revisione` del progetto.

| Campo | Contenuto |
|---|---|
| `revisione_registro` | Oggetto `sha256` e `contesto` della revisione approvata. |
| `materia`, `classe` | Testo dell'intestazione. |
| `esercizi` | Oggetto ordinato per numero. Per ciascun esercizio, `titolo`, `testo` della prova (frammento LaTeX) e `punti`. |
| `punti` | Oggetto con una chiave per richiesta (`a`, `b`, … oppure `intero`). Il valore associa gli ID univoci dei passaggi ai loro frammenti LaTeX, nell'ordine dello svolgimento. Usa `\ris{chiave}` per i risultati, formule e grafici verificati. |
| `evidenze` | Oggetto per ID del registro. Ogni voce contiene `passaggi` (ID dei passaggi che spiegano l'azione). Facoltativi `passaggi_docente` (aggiunte al percorso o azioni trasversali), `criteri` (alternative, errori, rimandi) e `livelli` (§4). Per le evidenze trasversali, fornisci le azioni osservabili in `passaggi_docente` e collega i passaggi rappresentativi per la copertura. |
| `griglia` | Solo per esplicitare la griglia concordata, in particolare `mista` per la dicitura DAT propria della prova integrata. |

Usa un passaggio per azione. Descrivi una sola volta gli aspetti condivisi e richiama la scelta o l'errore nel punto pertinente. Le note del registro sono riportate automaticamente. Nel registro usa il testo per le descrizioni e le note, con formule in `$...$` ove necessario. Se una nota richiede un cambiamento didattico, applicalo anche ai passaggi o criteri pertinenti.

```sh
python scripts/correttore.py NN_NOME V [--svolgimento] [--livelli]
python scripts/calcoli.py lint NN_NOME V
```

Usa `--livelli` solo se richiesti. In quel caso ogni `livelli` è una lista di cinque stringhe nell'ordine non raggiunto, iniziale, base, intermedio e avanzato. Lascia vuote le due facoltative ove opportuno. Usa `--svolgimento` solo su richiesta esplicita. Produce anche `registri/copertura_<V>.json`, che si verifica con [progetto.py copertura](progetto.md#matrice-di-copertura). Il controllo dei riferimenti accompagna la verifica didattica.

Con `latexmk` e Poppler disponibili, il [comando di compilazione locale](latex.md#compilazione) riunisce validazione del registro, composizione dei sorgenti, controllo dei calcoli, PDF e testo estratto.

### Documenti LaTeX

Il [template docente](../assets/correttore_template.tex) fornisce macro, box, colori e legenda. Riporta il testo effettivo della prova, il registro raggruppato per esercizio e argomento e i riepiloghi per esercizio, indicatore e argomento. Escludi riepiloghi per punto, tabelle di conversione e campi per percentuali o punti ottenuti. Ogni esercizio inizia su una nuova pagina. Ogni evidenza ha una sola intestazione con ID, sigla colorata e azione, poi passaggi, livelli confermati e criteri specifici. I colori sono riservati agli indicatori. Usa nero, grigi o viola per le figure. Nei riquadri centra i grafici con `\begin{center}\ris{chiave}\end{center}`. Per le figure fuori dai riquadri usa l’ambiente `grafico`. Controlla la posizione nel PDF e consulta l’asset per le macro.

Parti dalle formule dirette, ricava l'incognita letteralmente e sostituisci i dati a fine derivazione. Quando una grandezza dipende ormai solo dai dati noti, calcolala con unità e riusala. Usa formule composte quando richieste o più convenienti. Dichiara la convenzione angolare.

Riporta nel testo dell'esercizio la figura della versione effettivamente assegnata. Genera con `calcoli/` ogni grafico o schema quantitativo aggiunto nello svolgimento e inseriscilo con `\ris{chiave}` ([figure](figure.md#varianti-e-correttori)).

### Svolgimento studenti

Il [template studenti](../assets/svolgimento_studenti_template.tex) usa i passaggi comuni per esercizio e richiesta. Copri dati, strategia, formule, condizioni, sviluppi, motivazioni essenziali, grafici, unità e risultati. Basta un percorso lecito completo, con gli eventuali secondi metodi chiesti dalla traccia. Escludi note docente, errori tipici, riferimenti, colori e metadati valutativi. Per un font concordato applica le [regole LaTeX](latex.md#compilazione).

Applica la checklist (§11), compila in due passate e controlla i PDF e i testi estratti. In chat collega i file con totali per indicatore, preferenze applicate ed eventuali punti aperti.

## 9. Rigenerazione

Rileggi il registro aggiornato dal docente, controlla la revisione e applica le note. Aggiorna i passaggi e i collegamenti interessati nella soluzione condivisa, poi la sua revisione di riferimento. Se esiste già uno svolgimento richiesto, ricomponilo con `--svolgimento`. Ricalcola le quadrature e applica i controlli pertinenti alle modifiche. Se cambia lo standard, `stato` segnala i derivati da riallineare: propaga le modifiche pertinenti e fai approvare i cambiamenti sostanziali dei loro registri prima dei rispettivi documenti. Non riusare un’approvazione riferita a un’impronta precedente.

## 10. Calibrazione Base facoltativa

Solo su richiesta, mai come passaggio obbligatorio che blocca il flusso. Simula una prestazione Base concreta e plausibile: quali parti completa, quali errori commette, quali passaggi omette, con percentuali per evidenza coerenti con i descrittori. Uno studente Base completa L1 e circa metà di L2; chi ha solo le basi ottiene L1 più gli accessi di L2. Calcola la somma ponderata e confrontala con circa 600/1000; annota ipotesi e conseguenze sui pesi e sui livelli. Il 60% uniforme su ogni evidenza produce 600 per costruzione e non dimostra la taratura. La marcatura delle richieste essenziali non impone che i loro massimi sommino al 60%.

## 11. Checklist di consegna

- Testo, contesto e argomenti del docente acquisiti; tutti i punti risolti e calcoli ripetibili conservati.
- Da 1 a 50 evidenze per versione, campi validi, ID consecutivi e mappa delle revisioni, un indicatore e una sigla argomento per evidenza, massimi interi positivi e totale 1000.
- Nessuna duplicazione; riepiloghi per esercizio, indicatore e argomento coerenti; richieste fornite o eliminate escluse dalle scelte autonome valutate.
- Livelli specifici, azioni in terza persona, errore trascinato e alternative pertinenti applicati.
- Se c’è lo svolgimento: matrice di copertura allineata a richieste, evidenze e passaggi; nessuna valutazione o spiegazione mancante.
- Registro della revisione approvata riletto e controllato, note conservate, derivati riallineati e approvazioni distinte rispettate.
- Documenti conformi ai vincoli LaTeX del §8 e di [latex](latex.md), prosa rivista secondo SKILL.md, compilazione e PDF controllati oppure limite dichiarato.
- Calibrazione concreta controllata solo se richiesta.
