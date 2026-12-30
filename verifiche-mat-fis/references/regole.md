# Regole

Fonte unica di valori e regole, letta dagli script con `regole.valori()` e `regole.carica()`. I valori stanno nel blocco JSON; ogni regola è una sezione con ID `REGOLA-<AREA>-NN`. Gli altri riferimenti richiamano le regole per ID.

**Indice.** Valori, poi le regole `REGOLA-<ID>`:
- LIV-01 Quote dei livelli
- LIV-02 Peso dell'accesso
- LIV-03 Livelli per esercizio
- EVI-01 Numero delle evidenze e punteggi
- STA-01 Scostamento dall'atteso per livello
- STA-02 Confronto fra versioni parallele
- LAB-01 Griglia del laboratorio
- LAB-02 Tipologie di prova di laboratorio
- LAB-03 Sigle del laboratorio e voci della griglia
- COR-01 Metodi alternativi verificati
- COR-02 Dipendenze ed errore trascinato
- COR-03 Livelli osservabili e errori tipici facoltativi
- COR-04 Nessuna pagina di istruzioni
- COR-05 Passaggi sequenziali tipizzati
- COR-06 Dati e incognite in prima e seconda
- COR-07 Niente superfluo nella soluzione
- COR-08 Pagina finale dei risultati attesi
- QUI-01 «Nessuna delle precedenti» e «tutte le precedenti»
- QUI-02 Indicatore su ogni domanda
- QUI-03 Numero di alternative
- QUI-04 Qualità delle alternative
- QUI-05 Voto del quiz
- REC-01 Esiti NR/PR/R e superamento per argomento
- REC-02 Prove di gruppo
- REC-03 Esercizi comuni fra gruppi
- REC-04 Nessun registro del recupero
- REC-05 Nome e titolo della prova di recupero
- PRI-01 ID neutri per le versioni adattate
- PRI-02 Soglia minima nelle statistiche
- STO-01 Dati non riusati nelle versioni per assenti
- STO-02 Testo diverso nelle versioni per assenti
- STO-03 Riuso di dati in altre prove
- TEM-01 Margine minimo
- TEM-02 Fattore di tempo delle prove adattate
- TEM-03 Coerenza fra peso e tempo
- TEX-01 Notazioni per anno di corso
- TEX-02 Numeri e unità
- TEX-03 Prova anonima e senza soluzioni
- TEX-04 Verbi di comando
- TEX-05 Leggibilità delle consegne
- TEX-06 Contesti di realtà
- EVI-02 ID consecutivi
- EVI-03 Verbi non osservabili
- EVI-04 Evidenze quasi uguali
- EVI-05 Lunghezza e azioni
- PES-01 Tetto di un esercizio
- PES-02 Soglia di sufficienza
- ARG-01 Tetti per argomento
- MIN-01 Obiettivi minimi: almeno il 60% del totale
- ARG-02 Una sigla argomento in una sola verifica
- PRE-01 Sigla prerequisito
- COM-03 Un aspetto COM una sola volta
- COM-04 COM non generica
- COM-05 COM globale
- SEQ-02 Passi della sequenza vettoriale
- LIV-04 Livello della scaletta e delle evidenze
- LIV-05 Studente soglia
- COM-01 Tetto COM per esercizio
- COM-02 COM con grafici
- SEQ-01 Sequenza vettoriale
- NOT-01 Notazione degli insiemi soluzione

## Valori

```json
{
 "bersaglio": {"basso": [25, 65, 10], "medio": [20, 65, 15], "alto": [20, 60, 20]},
 "margine_minimo_pct": {"basso": 20, "medio": 15, "alto": 10},
 "scarto_peso_tempo_pp": 15,
 "similarita_testo": 0.6,
 "similarita_testo_assenti": 0.35,
 "n_min_statistiche": 15,
 "gulpease_min": {"1": 55, "2": 52, "3": 48, "4": 45, "5": 42},
 "recupero_durate": [60, 90, 120],
 "recupero_minuti_per_esercizio": 15,
 "recupero_esercizi_per_argomento": 2,
 "riuscita_attesa": {"1": 90, "2": 80, "3": 20},
 "tolleranza_attesa_pp": 10,
 "effetto_nota": 0.5,
 "effetto_avviso": 0.8,
 "soglia_sufficienza_pct": 60,
 "minimi_min_pct": 60,
 "tetto_esercizio_pct": 40,
 "tetto_com_pct": 10,
 "similarita_max": 0.85,
 "lunghezza_max": 100,
 "azioni_max": 2,
 "passaggio_max": 300,
 "tipi_passaggio": {
  "dati_incognite": ["ANA", "IND", "DAT"], "strategia": ["ANA", "IND", "DAT"], "lettura": ["ANA", "IND", "DAT"],
  "sviluppo": ["SVI", "DAT"], "sostituzione": ["SVI", "DAT"], "calcolo_numerico": ["SVI", "DAT"],
  "grafico": ["COM", "DAT"], "schema": ["COM", "DAT"], "argomentazione": ["ARG", "DAT"], "controllo": ["ARG", "DAT"]
 },
 "metodi_vietati": {"arc": 4, "analisi": 5},
 "anni_dati_incognite": [1, 2],
 "verbi_vietati": ["Comprende", "Conosce", "Capisce", "Sa", "Ricorda", "Coglie", "Padroneggia", "Apprezza"],
 "verbi_osservabili": ["Calcola", "Ricava", "Scrive", "Imposta", "Verifica", "Traduce", "Risolve", "Spiega", "Usa", "Determina", "Sceglie", "Giustifica", "Conferma", "Rappresenta", "Commenta", "Valuta", "Confronta", "Separa", "Organizza", "Motiva", "Esegue", "Riporta", "Collega", "Integra", "Indica", "Disegna", "Traccia", "Applica", "Deriva", "Dimostra", "Discute", "Interpreta", "Esprime", "Trasforma", "Semplifica", "Costruisce", "Elenca", "Nomina", "Legge", "Misura", "Stima", "Esamina", "Stabilisce", "Seleziona", "Distingue", "Cita", "Dichiara", "Riscrive", "Sostituisce", "Isola", "Quantifica", "Scompone", "Proietta", "Studia", "Analizza", "Argomenta", "Completa", "Annota", "Mette", "Applica", "Formula", "Associa", "Riconosce", "Individua"]
}
```

## REGOLA-LIV-01 · Quote dei livelli

Su tutta la verifica L1 vale tra il 20% e il 25% del totale e L3 tra il 10% e il 20%; L2 è il resto. I bersagli per livello della classe sono nella tabella dei criteri. Uno scostamento dal bersaglio oltre 2,5 punti è un avviso; anche la violazione degli intervalli è un avviso. REGOLA-LIV-01, LIV-02 e LIV-03 non bloccano: riportale al docente.

## REGOLA-LIV-02 · Peso dell'accesso

`1A`, `2A` e `3A` valgono ciascuno almeno il 30% del totale del proprio livello (L1 = `1` + `1A`, e analogamente per L2 e L3), anche in evidenze «tutto o niente».

## REGOLA-LIV-03 · Livelli per esercizio

Per ogni esercizio, per ogni livello N presente c'è almeno un'evidenza `NA`; per N = 2 e 3 c'è anche almeno un'evidenza di livello N non A. Per il livello 1 le evidenze non A sono facoltative. Le evidenze `Intero elaborato` ne sono escluse.

## REGOLA-EVI-01 · Numero delle evidenze e punteggi

Ogni registro ha da 1 a 50 evidenze con massimi interi positivi; il totale è libero ed è la somma dei massimi. Ogni massimo misura l'impegno richiesto (complessità, lunghezza, quantità e difficoltà dei calcoli, approfondimento), rapportato all'anno di corso: l'indicatore non lo fissa. Usa multipli di 10, raramente di 5 (un valore non multiplo di 5 è un avviso di `check`). Nella stessa prova, azioni di pari impegno hanno pari punti. Gli esempi per materia e anno in [punteggi_esempi](punteggi_esempi.md) sono ancore, non un listino. Le quote delle altre regole si calcolano sul totale effettivo, senza arrotondare.

## REGOLA-STA-01 · Scostamento dall'atteso per livello

Un livello, un indicatore o un argomento è sotto l'atteso se la media supera in difetto di più di `tolleranza_attesa_pp` punti percentuali la riuscita attesa dei livelli delle sue evidenze (`riuscita_attesa`: 90% per L1, 80% per L2, 20% per L3, pesata sui massimi). Sostituisce la soglia fissa al 60%.

## REGOLA-STA-02 · Confronto fra versioni parallele

Le versioni parallele si confrontano con la dimensione dell'effetto standardizzata (d di Cohen) sulla differenza delle medie: nota da `effetto_nota`, avviso di non equivalenza da `effetto_avviso`. Se una versione ha meno di `n_min_statistiche` studenti il confronto non riporta alcun dato (REGOLA-PRI-02). Con classi di circa 20 studenti il test è debole: la tolleranza è indicativa.

## REGOLA-LAB-01 · Griglia del laboratorio

`registro_evidenze.py … --griglia laboratorio` usa cinque voci con quote sul totale: `DOC` Documentare le fasi preliminari 20%, `ANL` Analizzare i dati 30%, `RAP` Rappresentare i dati e le analisi 20%, `ARG` Argomentare 20%, `COM` Comunicare 10% (tolleranza 2,5 punti percentuali). Le evidenze (da 1 a 50) stanno dentro le cinque voci; `check`, `update`, importazione e statistiche funzionano come per lo scritto. Descrittori NR/PR/R delle voci in [griglia_valutazione](griglia_valutazione.md#laboratorio).

## REGOLA-LAB-02 · Tipologie di prova di laboratorio

Tre tipologie: relazione su dati forniti, relazione su dati misurati, relazione su esperienze qualitative (senza propagazione numerica). In prova sono ammessi tutti gli strumenti di analisi (software di regressione, foglio di calcolo, altro). I dati sintetici di prove e soluzione di riferimento si generano con `calc_lab` (outlier, errore sistematico, strumenti diversi).

## REGOLA-LAB-03 · Sigle del laboratorio e voci della griglia

Le sigle `lab*` delle schede si collegano alle voci così: `lab*_strumenti_*`, `lab*_misure_*`, `lab*_calibro_*` e le esperienze alimentano DOC (apparato, presa dati); `lab*_propagazione_*`, `lab*_analisi_*`, `lab*_errori_*` e `lab*_compatibilita*` ANL; `lab*_tabelle_grafici`, `lab*_grafici_*` RAP; `lab*_relazione` ARG e COM. Il docente può cambiare il collegamento nel brief.

## REGOLA-COR-01 · Metodi alternativi verificati

Per ogni evidenza con più metodi validi (`metodi` > 1) la soluzione ha `alternative` non vuote e `verifica_alternative`, la chiave di `risultati.json` con il controllo a due vie del risultato; `correttore.py` rifiuta la composizione senza.

## REGOLA-COR-02 · Dipendenze ed errore trascinato

`dipende_da` elenca le evidenze precedenti da cui l'evidenza eredita l'errore, ciascuna con la regola di errore trascinato (cosa si accetta se il dato di partenza è sbagliato ma il procedimento coerente).

## REGOLA-COR-03 · Livelli osservabili e errori tipici facoltativi

I livelli osservabili sono esclusi di default e si includono solo su richiesta del docente (`--livelli`). Gli `errori_tipici` sono facoltativi: nessuna evidenza ne richiede almeno uno.

## REGOLA-COR-04 · Nessuna pagina di istruzioni

Il correttore non contiene pagine di istruzioni per colleghi: solo legenda, registro, evidenze, criteri e pagina dei risultati attesi.

## REGOLA-COR-05 · Passaggi sequenziali tipizzati

In `soluzione_<V>.json` ogni punto è una lista ordinata di passaggi `{id, tipo, evidenza, testo}`. Ogni passaggio ha una sola evidenza (un'azione si valuta in una sola evidenza); un'evidenza può averne più d'uno. Il tipo è uno di quelli di `tipi_passaggio` e l'indicatore dell'evidenza deve essere tra quelli ammessi per il tipo; le voci del laboratorio (DOC, ANL, RAP) non sono tipizzate. Schema: `strategia` (ANA), poi `sviluppo` in lettere (SVI), poi `sostituzione` numerica (SVI) come passaggio a sé se il risultato è trovato in lettere, oppure un solo `calcolo_numerico`. `lettura` (ANA) si usa se un grafico o uno schema va letto, `grafico` e `schema` (COM) se va disegnato. Le evidenze complessive non hanno passaggi: restano `passaggi_docente`.

## REGOLA-COR-06 · Dati e incognite in prima e seconda

Negli anni di `anni_dati_incognite` ogni esercizio con evidenze ANA o IND ha almeno un passaggio `dati_incognite`. Se l'esercizio non è un problema (calcolo puro, dimostrazione) si dichiara `"problema": false`; nel dubbio si chiede al docente.

## REGOLA-COR-07 · Niente superfluo nella soluzione

Il modello scrive solo ciò che lo script non ricava. Si omettono: `testo` degli esercizi (copiato dalla prova), campi vuoti (`criteri`, `passaggi_docente`, `alternative`, `errori_tipici`, `dipende_da`), criteri già scritti per un'altra evidenza o già nella nota del docente (lo script la riporta da sé), passaggi di oltre `passaggio_max` caratteri (esclusi i `\ris{}`). Il superamento è un avviso: `correttore.py` stampa il conteggio e i primi casi.

## REGOLA-COR-08 · Pagina finale dei risultati attesi

Il correttore si chiude con una pagina che riassume per ogni esercizio e punto i risultati attesi. `correttore.py` la ricava dai passaggi: formule con `\ris{}`, forma letterale che precede una `sostituzione` (senza `\ris{}`, l'ultima formula dello sviluppo) e testo delle argomentazioni. Scrivi quindi ogni risultato come `$incognita=forma\ letterale=\ris{chiave}$`. La risposta facoltativa `risposte.<punto>` sostituisce le argomentazioni.

## REGOLA-QUI-01 · «Nessuna delle precedenti» e «tutte le precedenti»

Ammesse in base alla domanda, solo come ultima alternativa fissa (colonna `Alternative fisse`): con l'ordine mescolato perdono senso, e `domande_foglio.py check` lo segnala.

## REGOLA-QUI-02 · Indicatore su ogni domanda

Ogni domanda ha un indicatore ANA, SVI, ARG o COM (colonna `Indicatore`) e la mappa domanda → indicatore compare nella scaletta delle domande. La domanda senza indicatore è un errore. Il livello cognitivo atteso è sulla scala 1/2/3, non facile/media/difficile.

## REGOLA-QUI-03 · Numero di alternative

Di default 4 alternative; 3 per le domande particolarmente complesse, 5 per quelle particolarmente semplici, 2 per vero/falso. Ogni domanda può averne un numero diverso, da 2 a 5; fuori da 4 il docente conferma. L'agente propone e chiede in caso di dubbio.

## REGOLA-QUI-04 · Qualità delle alternative

Checklist: una sola risposta corretta; alternative di lunghezza simile; nessun assoluto (sempre, mai, tutti, nessuno) nei distrattori; omogeneità dimensionale (`calc_fis.verifica_dimensioni`); distrattori distinti, ognuno da un errore tipico delle schede e non da una trasformazione meccanica, escluse operazioni dimensionalmente incoerenti. Nelle domande qualitative controlla i casi limite (v = 0, k = 0, caso degenere) per escludere due risposte difendibili.

## REGOLA-QUI-05 · Voto del quiz

Il totale su 1000 si converte in decimi con passo 0,25 (7,25 è 7+); la sufficienza è 6, accettato anche 6−. La conversione sta solo in `conversione_voto.py`; non esiste una soglia percentuale separata.

## REGOLA-REC-01 · Esiti NR/PR/R e superamento per argomento

**NR** non recuperato; **PR** parzialmente recuperato (voto 5); **R** recuperato (voto 6). Il recupero è superato per argomento, senza soglia complessiva. Il voto lo decide il docente. Per ogni obiettivo minimo da 1 a 3 evidenze minime con descrittori NR/PR/R, ricavate dagli obiettivi minimi delle schede.

## REGOLA-REC-02 · Prove di gruppo

Chi recupera che cosa lo decide il docente, in uno di due modi: sceglie le prove della radice e mette le crocette (`recupero.py nuovo`), oppure fornisce la tabella argomenti × studenti, senza nomi (`recupero.py tabella`). Nella tabella si recuperano solo ✗ (da recuperare) e ◐ (parziale), equivalenti; ✓, ✓R, –, ✗NR e ✗NM no. Gli studenti con lo stesso insieme di argomenti formano un gruppo con una prova di 60, 90 o 120 minuti, proposta da `recupero.py gruppi` e confermata dal docente, con il margine minimo per classe (REGOLA-TEM-01). Il numero di argomenti non ha limite: se 120 minuti non bastano con un esercizio ciascuno, la durata cresce di 30 in 30. Non togliere né accorpare argomenti per rientrare nei tempi. Ogni argomento del gruppo ha almeno un esercizio, preferibilmente più di uno; la prova non contiene altri argomenti. Gli esercizi sono simili ma non identici a quelli già assegnati: dati e contesto diversi (REGOLA-STO-03).

## REGOLA-REC-03 · Esercizi comuni fra gruppi

Quando più gruppi condividono un argomento, gli esercizi su quell'argomento sono gli stessi (testo, dati e tempi) in tutte le loro prove; si personalizzano solo gli esercizi sugli argomenti specifici del gruppo.

## REGOLA-REC-04 · Nessun registro del recupero

Per le prove di recupero non si generano registro delle evidenze né correttore a evidenze: la valutazione usa la griglia NR/PR/R per argomento. Il report post-recupero (`recupero.py esiti`) è anonimo e per argomento.

## REGOLA-REC-05 · Nome e titolo della prova di recupero

Ogni prova di recupero, comunque generata, si riconosce dagli argomenti. ID e file: `REC<n>_<SIGLE>` con tutte le sigle, accorciate solo se il nome supera 200 caratteri (`prova_REC1_GON_FORMULE.pdf`), proposto dai gruppi e preteso da `progetto.py versione`. Sul foglio: `\titolorecupero` in testa («Prova di recupero») e tutti gli argomenti col nome esteso solo in `\grigliarecupero`, una `\linearecupero` ciascuno; non ripeterli sotto il titolo. `prova_lint.py` blocca la compilazione se mancano o non coincidono con la scaletta. L'ID non compare sul foglio.

## REGOLA-PRI-01 · ID neutri per le versioni adattate

Una versione adattata ha ID `<BASE>_ADATTATA`, eventualmente numerato (`A_ADATTATA`, `A_ADATTATA2`). Gli ID, i nomi dei file e i JSON non contengono sigle o parole che rivelano il bisogno (DSA, BES, PDP, PEI, ADHD, diagnosi…): `progetto.py versione` rifiuta gli ID e `cartelle.py verifica` segnala nomi e contenuti. La mappa «ID → tipo di adattamento» resta solo in locale, fuori da ogni cartella condivisa e non versionata.

## REGOLA-PRI-02 · Soglia minima nelle statistiche

Con meno di `n_min_statistiche` studenti la versione non produce statistiche di dettaglio nel report di classe, con avviso esplicito. Le versioni adattate non compaiono nello storico.

## REGOLA-STO-01 · Dati non riusati nelle versioni per assenti

La versione per assenti non ha numeri non banali (esclusi 0, ±1 e 2) in comune con alcuna versione somministrata nell'anno scolastico, compresa quella originale: blocca. Lo storico `_storico/dati_usati.json` non è pluriennale e non contiene le versioni ridotte o adattate.

## REGOLA-STO-02 · Testo diverso nelle versioni per assenti

Il testo della versione per assenti ha similarità fra trigrammi di parole sotto `similarita_testo_assenti` rispetto a ogni versione dell'anno, così che non si riconoscano la stessa sequenza di punti o lo stesso contesto: blocca.

## REGOLA-STO-03 · Riuso di dati in altre prove

Per le altre prove, numeri o testo molto simili a una prova di un'altra cartella dello stesso anno (`similarita_testo`) sono un avviso.

## REGOLA-TEM-01 · Margine minimo

La stima del tempo di uno studente medio, sommata con Python, lascia un margine sulla durata: almeno 20% per la classe di livello basso, 15% per la media e 10% per la alta (`margine_minimo_pct`). Sotto soglia blocca. I minuti per tipo di azione partono da `tempi_standard.json`.

## REGOLA-TEM-02 · Fattore di tempo delle prove adattate

Una versione ridotta o adattata da un'altra (ridotta o adattata) non ha un fattore di tempo predefinito: va chiesto al docente per ogni prova e registrato in `progetto.json` (`--fattore-tempo`). Il fattore moltiplica i minuti di tutte le attività.

## REGOLA-TEM-03 · Coerenza fra peso e tempo

Per esercizio, la quota dei punti e la quota dei minuti non si scostano oltre `scarto_peso_tempo_pp` punti percentuali. Il controllo avvisa.

## REGOLA-TEX-01 · Notazioni per anno di corso

Nei TeX di prova, correttore e svolgimento: in prima, seconda e terza niente funzioni con `arc` (`\tg^{-1}`, `\sen^{-1}`); mai versori; il modulo di un vettore è `\norma{F}`, senza frecce; prima della quinta niente intervalli con infiniti, limiti, derivate e integrali. Il controllo usa `anno_classe` del brief e viene saltato se manca.

## REGOLA-TEX-02 · Numeri e unità

Il separatore decimale è la virgola (`\num`, `\SI`, `\um`, oppure `2{,}5`): un numero con il punto fuori da questi comandi blocca. Le unità si scrivono una volta al termine dell'espressione: due `\SI` moltiplicati sono un avviso.

## REGOLA-TEX-03 · Prova anonima e senza soluzioni

Nel TeX della prova non compaiono titolo, materia o indicazioni di versione nelle intestazioni, né soluzioni o risultati nei commenti. Unica eccezione: il titolo dei recuperi (REGOLA-REC-05).

## REGOLA-TEX-04 · Verbi di comando

Ogni consegna comincia con un verbo del glossario aperto [verbi_comando.json](verbi_comando.json) (verbo, output atteso, indicatore tipico); si estende volta per volta. Un verbo fuori elenco è un avviso, non un errore.

## REGOLA-TEX-05 · Leggibilità delle consegne

L'indice Gulpease del testo senza formule (89 + (300·frasi − 10·lettere)/parole) è almeno `gulpease_min` per anno (1ª 55, 2ª 52, 3ª 48, 4ª 45, 5ª 42): sotto soglia è un avviso. La richiesta ARG non deve essere sempre esplicita nella consegna.

## REGOLA-TEX-06 · Contesti di realtà

I contesti di realtà si usano su richiesta del docente; puoi proporli. Checklist: dati plausibili (`calc_fis`), unità, informazioni sufficienti, nessun indizio sulla soluzione, nessun riferimento a persone o luoghi reali.

## REGOLA-EVI-02 · ID consecutivi

Gli ID delle evidenze sono `E01`, `E02`… consecutivi, nell'ordine delle righe del registro, senza salti. Eliminare o aggiungere un'evidenza rinumera quelle successive solo con `update`.

## REGOLA-EVI-03 · Verbi non osservabili

Una descrizione comincia con un verbo alla terza persona singolare che dice ciò che lo studente scrive, calcola, rappresenta o giustifica. I verbi che indicano uno stato interno (vedi `verbi_vietati` in `regole.md`, per esempio «Riconosce» e «Individua») bloccano. Un verbo fuori dal catalogo `verbi_osservabili` è un avviso.

## REGOLA-EVI-04 · Evidenze quasi uguali

Due evidenze dello stesso esercizio con descrizioni simili oltre `similarita_max` (rapporto fra testi) contano due volte la stessa azione: blocca. Unisci le evidenze o distingui l'azione.

## REGOLA-EVI-05 · Lunghezza e azioni

Una descrizione non supera `lunghezza_max` caratteri e contiene al massimo `azioni_max` azioni (verbi del catalogo). Il controllo avvisa, non blocca.

## REGOLA-PES-01 · Tetto di un esercizio

Con almeno tre esercizi, un esercizio vale al massimo il 40% del totale (`tetto_esercizio_pct`), escluse le evidenze `Intero elaborato`.

## REGOLA-PES-02 · Soglia di sufficienza

Le evidenze di livello 1 e 2 (comprese `1A` e `2A`) sommano almeno il 60% del totale (`soglia_sufficienza_pct`). Il controllo protegge da quote modificate.

## REGOLA-ARG-01 · Tetti per argomento

I tetti per argomento stanno nella sezione «Tetti per argomento» della scheda (`vincoli_argomento`: sigle, massimo, `per` ciascuna o insieme, `solo_con_altri`, `se_presenti`). Si applicano alle evidenze secondo la sigla, anche se distribuite in più esercizi, e solo se la prova comprende anche altri argomenti.

## REGOLA-MIN-01 · Obiettivi minimi: almeno il 60% del totale

Nel registro di una prova scritta le evidenze con colonna Minimo = «sì» valgono almeno il 60% del totale (`minimi_min_pct`), la soglia di sufficienza: chi svolge solo i minimi raggiunge il 6. Un'evidenza è «sì» solo se sono minimi (colonna Minimo delle schede) l'argomento principale dell'esercizio (la sigla con più punti; a parità ne basta uno), la sigla argomento dell'evidenza e l'eventuale sigla prerequisito; le altre hanno «no». Il prerequisito `matematica` non conta: non rende l'evidenza «no». Errore bloccante di `registro_evidenze.py check`. Non vale per recupero, griglie d'esame e laboratorio, che non ha argomenti minimi. Se la somma non basta, riassegna punti o aggiungi evidenze su argomenti minimi; se non è possibile, cambia argomento o rivedi la scheda con il docente. Nella scaletta la colonna Minimo prepara il controllo.

## REGOLA-ARG-02 · Una sigla argomento in una sola verifica

Ogni sigla argomento sta in una sola verifica per classe e materia; versioni A e B, per assenti, ridotte, adattate e recuperi sono la stessa verifica. `check` avvisa se trova la sigla nel registro di un'altra cartella della stessa classe non agganciata con `--base`. Eccezione: `TRASVERSALE` (evidenze sull'intero elaborato) si può ripetere; non è un argomento: non misura padronanza, non entra nel recupero, ha Minimo «no» e nessun prerequisito, si legge per indicatore. In 3ª il ripasso ripete sigle di anni precedenti: sono sigle argomento a tutti gli effetti.

## REGOLA-PRE-01 · Sigla prerequisito

Colonna facoltativa del registro, subito a destra di `Max`. Si compila quando un passaggio si appoggia a un argomento pregresso, di una verifica o di un anno precedente (con la sigla dell'anno originale); il passaggio conserva la sigla argomento dell'esercizio. I calcoli correnti non si segnano: serve un metodo riconoscibile, come una scomposizione o un'operazione con radicali. Scrivere una condizione di esistenza non è un prerequisito; risolverla sì, se l'equazione o disequazione è pregressa. In fisica: calcoli solo matematici `matematica`; componenti o modulo di un vettore `vettori_scomposizione`; la fisica già studiata ha la sua sigla. Vuota nelle evidenze `TRASVERSALE`.

Nell'analisi è una segnalazione, non una misura di padronanza: non si somma ai risultati dell'argomento. Prerequisito non acquisito: evidenza sotto il 60% del massimo, senza soglia sul numero di evidenze. Le evidenze al 10% (in bianco, 10% del massimo arrotondato) sono escluse dal solo calcolo dei prerequisiti e restano nel risultato dell'argomento e nel voto. Cella vuota: studente non valutato in quell'evidenza.

## REGOLA-COM-03 · Un aspetto COM una sola volta

Ogni evidenza COM dichiara nella descrizione l'aspetto valutato: unità o cifre, notazione, grafico, figura, formule in lettere e passaggi. Due COM sullo stesso aspetto nello stesso esercizio contano due volte la stessa cosa: blocca. Più COM su aspetti distinti nello stesso esercizio sono un avviso: la regola generale è una COM per esercizio.

## REGOLA-COM-04 · COM non generica

Una descrizione COM senza aspetto concreto («ordine e leggibilità», «chiarezza», «precisione») blocca: indica che cosa si osserva (unità, notazione, grafico, figura, formule in lettere).

## REGOLA-COM-05 · COM globale

Un'evidenza COM con `Intero elaborato` è ammessa solo se il brief dice `com` = `globale separata`, cioè con la conferma esplicita del docente.

## REGOLA-SEQ-02 · Passi della sequenza vettoriale

Negli esercizi con vettori ogni passo di [REGOLA-SEQ-01](#regola-seq-01--sequenza-vettoriale) ha un'evidenza oppure una nota di esclusione («passo N escluso» in `Note utente`). Il controllo avvisa e riconosce i passi dalle parole della descrizione.

## REGOLA-LIV-04 · Livello della scaletta e delle evidenze

Il livello di un punto in scaletta e quello delle sue evidenze non si invertono nell'esercizio: se un punto di livello maggiore ha evidenze in media di livello minore di un punto di livello minore, il controllo avvisa. Ogni livello resta ammesso.

## REGOLA-LIV-05 · Studente soglia

Se il brief chiede la calibrazione (`calibrazione_soglia` = `si`), il controllo simula i punti di tre profili: solo livello 1, livello 1 più metà del livello 2, livelli 1 e 2. Avvisa se il secondo profilo raggiunge già la soglia di sufficienza o se il terzo non la raggiunge. Il peso di un'evidenza A, anche maggiore dell'azione completa, lo decide il docente.

## REGOLA-COM-01 · Tetto COM per esercizio

Per ogni esercizio, COM non supera il 10% del totale dell'esercizio (`tetto_com_pct`). «Senza grafici e tabelle» vale solo per i grafici e le tabelle costruiti dallo studente: se una COM dell'esercizio li descrive (grafico, tabella, schizzo, disegno, figura) il tetto non si applica; figure e tabelle date dal testo non contano. Deroghe solo per accordo esplicito con il docente.

## REGOLA-COM-02 · COM con grafici

Con grafici, distingui le evidenze grafiche da quelle di sola forma: il grafico pesa nettamente più di notazione, unità e sequenza delle formule dello stesso esercizio; alle sole questioni di forma riserva orientativamente il 20% del COM dell'esercizio.

## REGOLA-SEQ-01 · Sequenza vettoriale

Nei problemi con vettori (cinematica, dinamica, statica, campi) la sequenza è: 1. rappresenta la situazione problematica (COM), se non fornita; 2. rappresenta tutti i vettori (COM), con punteggio proporzionale agli elementi da disegnare; 3. sceglie il sistema di riferimento (ANA); 4. scompone i vettori lungo gli assi (COM); 5. scrive le equazioni per ogni asse: ANA per i vettori corretti lungo gli assi, SVI per i segni algebrici giusti rispetto agli assi; 6. risolve le equazioni (SVI); 7. se richiesto, interpreta il risultato (ARG). La scheda dell'argomento dice quali passi si applicano.

## REGOLA-NOT-01 · Notazione degli insiemi soluzione

Le soluzioni si scrivono con disuguaglianze e simboli logici. Sono ammesse sempre le scritture equivalenti con disuguaglianze; se è attesa la notazione a intervalli con parentesi e infiniti (solo in quinta), la scrittura equivalente conserva la correttezza del contenuto ma non ottiene il punteggio pieno COM.
