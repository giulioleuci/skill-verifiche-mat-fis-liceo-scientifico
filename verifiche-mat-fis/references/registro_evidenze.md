# Registro delle evidenze

Usa `prepara-registro` (sinonimo `correttore`). Per modifiche ai soli massimi passa al [registro ODS](registro_ods.md#1-registro-ods-prima-del-latex).

## 1. Contesto e risoluzione

Usa i [criteri disciplinari](criteri_disciplinari.md), la sola scheda pertinente e la [griglia](griglia_valutazione.md). Recupera le preferenze già confermate.

1. Identifica materia, anno, indirizzo e tipo di prova: scritto o laboratorio.
2. Acquisisci il testo completo della verifica (testo, PDF o foto) e gli argomenti con nomi sintetici forniti o confermati dal docente, partendo dall’elenco predefinito della scheda come proposta. Chiarisci subito parti illeggibili, dati incoerenti o punti ambigui.
3. Conferma sempre quali contenuti dell’anno in corso sono stati svolti; per gli anni precedenti usali senza nuova conferma, salvo dubbi specifici. L’elenco predefinito non attesta il programma svolto: non inventare argomenti né attribuire al docente contenuti non confermati.
4. Acquisisci versione di base, eventuali pesi imposti, soluzione del docente, metodi richiesti o esclusi, adattamenti concordati pertinenti e preferenze mancanti. Riusa metodi e soluzioni del docente.
5. Chiedi soltanto se necessari durata, livello della classe (basso, medio o alto, sempre da chiedere se non noto), strumenti ulteriori rispetto alla calcolatrice sempre disponibile e vincoli della singola prova.
6. Leggi `modalita_registro` dal brief (`progetto.py brief verifica`). Con `intervista` segui [registro_intervista](registro_intervista.md) per il dialogo con il docente: le regole dei §2–5 restano valide e il giro 0 le applica; con `autonomia` prosegui da solo. Se il valore manca (cartella o brief precedente alla modalità), chiedilo al docente e salvalo con `brief imposta` prima di procedere. Il docente può cambiarla quando vuole.

Non fissare durata, livello, programma svolto o percentuali come valori automatici. Riassumi il contesto e prosegui soltanto sulle parti che non dipendono da informazioni ancora da chiarire.

Risolvi con i metodi consentiti. Verifica i [calcoli](calcoli.md) in Python. Escludi dalle azioni autonome formule, dati e risultati forniti. Valuta le scelte ancora richieste.

## 2. Costruzione delle evidenze

Applica la griglia ordinaria alla soluzione concreta (le [griglie d'esame](griglia_valutazione.md#griglie-dellesame-di-stato-solo-su-richiesta-esplicita) solo se il docente le chiede: matematica, fisica o mista, con i loro indicatori ANA/IND/SVI/ARG o ANA/SVI/DAT/ARG e massimi fissi per indicatore, senza COM), con i confini degli indicatori dei criteri disciplinari. Non imporre i quattro indicatori in ogni punto. Prevedi ANA per scelte autonome osservabili; non assegnarla a formule o risultati intermedi già forniti, né a procedure abituali prive di scelta distinta: il loro uso successivo può essere valutato secondo ciò che lo studente deve effettivamente fare. Motiva l’assenza di ANA quando altrimenti attesa.

Risolvi integralmente ogni punto con il programma confermato e i metodi del docente. Ricava passaggi osservabili specifici per ogni punto/gruppo, senza aggiungere punti.

**Granularità.** Chiedi alta (predefinita), media o bassa. Accetta scelte per esercizio. Accorpa solo azioni dello stesso esercizio, indicatore e argomento con completamento osservabile. Elenca i punti del gruppo. Nel dubbio separa. Se la scelta è impraticabile proponi la più vicina e motiva.

| Granularità | Costruzione e obiettivo descrittivo |
|---|---|
| Alta (default) | Evidenze strette; accoppia al massimo due azioni e soltanto calcoli simili. Descrivi soprattutto se l’azione è stata svolta o non svolta. |
| Media | Accorpa più azioni simili o dello stesso dominio, se omogenee. Descrivi se sono state svolte tutte, parzialmente o non svolte. |
| Bassa | Accorpa più azioni, anche numerose, solo se sufficientemente simili e omogenee. Descrivi se sono state svolte tutte, abbastanza, poco o non svolte. |

Esempi: ad alta granularità si possono accoppiare la risoluzione di due equazioni dello stesso tipo, non la scelta del modello e l’interpretazione del risultato; a media granularità si possono valutare insieme tre calcoli omogenei di cinematica, distinguendo riuscita completa, parziale e assente; a bassa granularità si possono riunire cinque applicazioni dello stesso procedimento, distinguendo tutte, abbastanza (per esempio 3–4), poco (1–2) e nessuna. Adatta le soglie al numero di azioni e alla loro importanza, senza intervalli meccanici. La granularità governa ampiezza e descrizione dell’evidenza, non fasce e percentuali della griglia.

**Strategie alternative.** Quando esistono più strategie valide, individua azioni e risultati equivalenti prima di pesare. Distribuisci criteri e massimi in modo che percorsi diversi, se corretti, ottengano punteggi analoghi; esplicita nel correttore le alternative ammesse e non imporre una sequenza esclusiva.

Per indicatori, eccezioni ed esempi consulta i [criteri per azione](criteri_disciplinari.md#criteri-comuni-classi-15).

**Numero, campi e ordine.** Usa 1–50 evidenze per registro, massimi interi positivi, totale 1000. Metti prima gli esercizi. Per le evidenze globali scrivi `Intero elaborato` in `Esercizio` e `Punto/gruppo`, `TRASVERSALE` e `Competenze trasversali` nei campi argomento. Chiedi conferma per COM globale. Proponi ARG globale solo con motivo specifico.

Usa ID consecutivi da E01. Dopo riordini rinumera e conserva le [derivazioni](progetto.md#confronto-fra-registri). Riporta sigla e nome canonici o la coppia locale confermata.

## 3. Livelli delle evidenze

Fase distinta dalla scaletta: la scaletta fissa solo i livelli `1/2/3` di esercizi e punti. Qui classifichi **ogni evidenza** con `1`, `1A`, `2`, `2A`, `3` o `3A` secondo i [criteri](criteri_livelli.md#livelli-cognitivi-di-esercizi-e-punti), con il motivo (cosa fa di una evidenza un accesso, cosa rende avanzata una `3`). Il livello dell’evidenza può differire da quello del punto della scaletta.
Per recuperi espliciti conserva livelli descrittivi e totale, salta i vincoli seguenti.
- Obblighi per esercizio: [REGOLA-LIV-03](regole.md#regola-liv-03--livelli-per-esercizio).
- Quote su tutta la verifica: [REGOLA-LIV-01](regole.md#regola-liv-01--quote-dei-livelli) e [REGOLA-LIV-02](regole.md#regola-liv-02--peso-dellaccesso).

Costruisci le evidenze già con il livello giusto, non promuoverle dopo. Mostra la classificazione al docente insieme al [registro](registro_ods.md#1-registro-ods-prima-del-latex), senza seconda approvazione dedicata. Se cambia la scaletta o l’evidenza, riclassifica.

## 4. Pesi

Segna `Minimo` = «sì» secondo [REGOLA-MIN-01](regole.md#regola-min-01--obiettivi-minimi-almeno-600-su-1000) (parti dal valore della scaletta): insieme valgono almeno 600 su 1000. Pesa importanza, difficoltà e tempo delle azioni. Rispetta le soglie applicabili del [§3](#3-livelli-delle-evidenze) e i limiti per argomento della scheda. Se manca una quota, rivedi le azioni e i pesi. Mantieni il livello coerente con la richiesta. Evita evidenze artificiali.

**Sigla prerequisito** ([REGOLA-PRE-01](regole.md#regola-pre-01--sigla-prerequisito)): proponila nel registro per i passaggi che usano argomenti pregressi; il docente la corregge prima di approvare. Tipici: irrazionali e valore assoluto → equazioni e disequazioni di primo e secondo grado; fratte → scomposizioni e disequazioni dei fattori; grado superiore → scomposizioni ed equazioni di primo e secondo grado; geometria analitica → sistemi ed equazioni di secondo grado; integrali → integrali immediati e derivate; derivate → derivate fondamentali e calcolo algebrico; limiti → scomposizioni; studio di funzione → disequazioni, limiti, derivate; massimi e minimi → derivate e studio del segno; probabilità → calcolo combinatorio; geometria sintetica → similitudine, Pitagora ed Euclide, equazioni. Se l'abilità interna fa parte della stessa verifica va invece nella sigla argomento (per esempio `exp_eq_non_elementari` e `exp_eq_elementari`).

- Regole controllate da `check` (JSON con regola, severità, posizione, correzione suggerita; exit 1 se ci sono errori): [REGOLA-EVI-02](regole.md#regola-evi-02--id-consecutivi), [EVI-03](regole.md#regola-evi-03--verbi-non-osservabili), [EVI-04](regole.md#regola-evi-04--evidenze-quasi-uguali), [EVI-05](regole.md#regola-evi-05--lunghezza-e-azioni) (avviso), [PES-01](regole.md#regola-pes-01--tetto-di-un-esercizio), [PES-02](regole.md#regola-pes-02--soglia-di-sufficienza), [ARG-01](regole.md#regola-arg-01--tetti-per-argomento), [COM-03](regole.md#regola-com-03--un-aspetto-com-una-sola-volta), [COM-04](regole.md#regola-com-04--com-non-generica), [COM-05](regole.md#regola-com-05--com-globale) e le quote dei livelli; avvisi [SEQ-02](regole.md#regola-seq-02--passi-della-sequenza-vettoriale) e [LIV-05](regole.md#regola-liv-05--studente-soglia). [LIV-04](regole.md#regola-liv-04--livello-della-scaletta-e-delle-evidenze) è un avviso di `progetto.py scaletta verifica`. I controlli che dipendono dal brief (`com`, `calibrazione_soglia`) si attivano se `controlli/brief.ods` esiste. Le quote dei livelli (LIV-01, LIV-02, LIV-03) sono avvisi: non bloccano `write`, `update` né `check`.
- Tetto COM: [REGOLA-COM-01](regole.md#regola-com-01--tetto-com-per-esercizio).
- Con grafici: [REGOLA-COM-02](regole.md#regola-com-02--com-con-grafici). Ogni grafico riceve un peso motivato dal suo punto; non imporre confronti fra i COM di esercizi diversi.
- Riduci o rimuovi ARG quando le argomentazioni sono poche, assenti o estremamente banali.
- Il peso di SVI rispetto alla sola traduzione ANA cresce con la difficoltà del calcolo nell’anno (tabella nei criteri disciplinari) e con la complessità del problema. A difficoltà 1–2 il calcolo pesa poco e ANA può pesare quanto SVI, più o molto di più; a 3 SVI pesa più della sola traduzione; a 4 riceve il peso maggiore; a 0 il contenuto non è utilizzabile senza averne chiarito il programma. Considera il metodo realmente svolto: può rendere il calcolo più semplice.

## 5. Livelli osservabili

Titoli, svolgimenti e livelli descrivono ciò che lo studente scrive, calcola, rappresenta o giustifica, con verbi alla terza persona singolare. Lo svolgimento docente è completo: dati, impostazione, formule, passaggi letterali e numerici, condizioni, unità, deduzioni e risultati; un passaggio per voce numerata.

Ogni evidenza ha da tre a cinque descrizioni concrete: **non raggiunto, base e avanzato obbligatori**; iniziale e intermedio solo per azioni complesse, articolate o composte da più parti, anche separatamente. Mantieni fasce e percentuali assegnabili della griglia: la descrizione binaria o graduata orienta la lettura delle prestazioni, non elimina fasce né impone percentuali; i livelli omessi non modificano fasce o percentuali. Nelle evidenze composte nomina la parte specifica solo quando essenziale, altrimenti descrivi quante parti sono riuscite. I livelli possono richiamare i numeri dei propri passaggi, indicando riuscita ed errori osservati.

Ogni livello è autonomo, senza confronti con il precedente. Sotto l’avanzato descrivi nella stessa frase anche ciò che ancora manca, senza etichette aggiuntive; nell’avanzato soltanto le azioni svolte. Non dedurre aiuti dalla prestazione: citali solo se documentati. La piena riuscita di una consegna semplice vale 100%, senza originalità o prestazioni fuori consegna.

## 6. Valutazione ed errori

Riserva le percentuali al docente. Nel [feedback](feedback_elaborati.md#1-divieto-nessun-punteggio-nessun-voto) segnala a parole errori trascinati e alternative. Escludi punteggi e voti.

Punti ottenuti = massimo × percentuale / 100. Le percentuali delle evidenze sono indipendenti, restano 0–100 e non devono sommare a 100. Aggrega con somma ottenuti / somma massimi, conservando i decimali fino all’arrotondamento finale della griglia. Nessuna quota interna agli indicatori, percentuale negativa o detrazione duplicata.

Penalizza l’errore nell’evidenza in cui nasce. I passaggi successivi coerenti con il dato errato possono ottenere il massimo se plausibili e di difficoltà equivalente. Valuta separatamente nuovi errori indipendenti e controlli richiesti omessi. Se l’errore semplifica il seguito, motiva quale sviluppo resta osservabile. Le disposizioni generali della griglia restano separate.

ARG valuta giustificazioni indispensabili e non banali, senza numero fisso per esercizio o frasi finali di routine. Accetta una frase breve, formula commentata, freccia annotata o disegno con didascalia equivalente. Giustificazione assente: zero nella relativa evidenza ARG, senza ridurre di nuovo ANA/SVI. Controlli di plausibilità soltanto se evidenti e significativi.

COM valuta lo stesso errore ripetuto una volta per evidenza; nessuna detrazione per occorrenza. Richiedi gli argomenti degli operatori anche nei passaggi intermedi. Se un simbolo ambiguo esprime un errore concettuale, assegnalo al contenuto pertinente senza duplicarlo in COM. Formula diretta, derivazione letterale, sostituzione finale e unità seguono i criteri disciplinari.

## 7. Calibrazione Base facoltativa

Solo su richiesta, mai come passaggio obbligatorio che blocca il flusso. Simula una prestazione Base concreta e plausibile: quali parti completa, quali errori commette, quali passaggi omette, con percentuali per evidenza coerenti con i descrittori. Uno studente soglia completa L1 e circa metà di L2; chi ha solo le basi ottiene L1 più gli accessi di L2. Calcola la somma ponderata e confrontala con circa 600/1000; annota ipotesi e conseguenze sui pesi e sui livelli. Il 60% uniforme su ogni evidenza produce 600 per costruzione e non dimostra la taratura. La marcatura delle punti essenziali non impone che i loro massimi sommino al 60%.
