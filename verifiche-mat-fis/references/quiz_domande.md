# Domande del quiz: intervista e banca

Procedura per `quiz-domande`: produce `domande.ods` per `quiz.py genera` ([quiz](quiz.md)), con la stessa disciplina della prova scritta di base: scaletta, approvazione, contenuti, verifica. Per il comando `banca-domande` vedi §5.

## 1. Intervista

Acquisisci la [radice di lavoro](cartelle.md#1-regola). Raccogli insieme i dati mancanti che si possono decidere subito. Riepiloga i [parametri predefiniti del quiz](quiz.md#2-parametri-da-chiedere) e chiedi conferma solo delle scelte ancora aperte.
1. Materia, anno e **livello della classe** (basso, medio, alto); durata prevista del quiz.
2. **Argomenti**: proponi l'elenco della scheda (`schede/<materia>_classe<N>.md`) come precompilato; il docente seleziona, toglie, aggiunge o rinomina. Conferma di cosa è stato svolto.
3. **Numero di domande** e di **alternative** (default 4), numero di colonne per le alternative lunghe.
4. **Indicatori**: con o senza ANA/SVI/ARG/COM. Se sì, i pesi su 1000 (`--pesi` di `quiz.py genera`); con i pesi, ogni domanda ha un indicatore e le varianti conservano le stesse quote.
5. **Versioni**: quante versioni equivalenti per domanda, perché le varianti ne estraggano una diversa (default 2 per le domande centrali, 1 per le altre).
6. **Supporti**: formulario o costanti ammessi (numerati: attendi conferma), calcolatrice. Il quiz non riporta formule non concordate.
7. **Punteggi e soglia**: usa le impostazioni del docente e il [riepilogo dei valori predefiniti](quiz.md#2-parametri-da-chiedere).
7 bis. **Alternative da non mescolare**: «nessuna delle precedenti», «tutte le precedenti» (ammesse, [REGOLA-QUI-01](regole.md#regola-qui-01--nessuna-delle-precedenti-e-tutte-le-precedenti)) o alternative numeriche in ordine crescente: colonna `Alternative fisse` (vedi [quiz §1](quiz.md)); la corretta compare anche fra le colonne `Alternativa`.
8. Se esiste una banca (`_banca/banca.ods`), chiedi se riusare domande: `banca-domande` (§5).

## 2. Scaletta e approvazione

Salva `controlli/scaletta_domande.md` con una tabella: numero, argomento, indicatore (se usato), cosa chiede la domanda, livello cognitivo atteso (1/2/3), versioni. Controlla copertura e difficoltà. Collega il file al docente e indica in chat le scelte aperte e le modifiche della revisione. **Non scrivere le domande prima dell'approvazione esplicita** della scaletta; senza testo completo sospendi la stima. [Ristima](generatore.md#stima-dei-tempi) dopo la scrittura.

## 3. Scrittura

- Una sola risposta corretta, formulata in modo non ambiguo. Il testo non suggerisce la risposta e non riporta formule non concordate.
- **Distrattori plausibili**: ognuno corrisponde a un errore tipico (segno, unità, confusione fra grandezze, formula applicata male, risultato intermedio). «Nessuna delle precedenti» e «tutte le precedenti» solo come alternativa fissa ([REGOLA-QUI-01](regole.md#regola-qui-01--nessuna-delle-precedenti-e-tutte-le-precedenti)). Indicatore su ogni domanda ([QUI-02](regole.md#regola-qui-02--indicatore-su-ogni-domanda)), numero di alternative 4 di default ([QUI-03](regole.md#regola-qui-03--numero-di-alternative)) e checklist di qualità ([QUI-04](regole.md#regola-qui-04--qualità-delle-alternative)) con casi limite sulle domande qualitative.
- Le versioni della stessa domanda valutano la stessa abilità con dati diversi.
- Convalida ogni calcolo con uno script Python autonomo (`verifica-calcoli`) prima di inserirlo, e costruisci i distrattori numerici con `calc_varianti.domanda` (errori tipici applicati alla formula; `controlli/distrattori.txt` spiega ogni alternativa, vedi [calcoli](calcoli.md#3-moduli)).
- LaTeX in matematica con `$...$`, `\SI` per le grandezze fisiche (preambolo in [latex](latex.md)).

## 4. File e controllo

1. Scrivi `NN_NOME/domande/domande_<tema>.json` (schema in `scripts/domande_foglio.py`): per ogni domanda `argomento` (sigle canoniche o locali confermate, controllate da `domande_foglio.py check`), `indicatore` (facoltativo, ma se c'è serve ovunque), `versioni` con `testo`, `corretta`, `errate`, `colonne`, `punti`. Per un ordine fisso aggiungi `ordine` con tutte le alternative, compresa la corretta, e `fisse` con il numero di alternative da mantenere in coda o il valore `"tutte"`.
2. `python3 scripts/domande_foglio.py write NN_NOME NN_NOME/domande/domande_<tema>.json` controlla il file prima di scrivere `domande/domande.ods`, con un foglio per domanda (D01, D02...). Segnala gli errori (per esempio alternative ripetute o indicatori mancanti) e gli avvisi (meno di 4 alternative, versioni con numero diverso di alternative). Esce con 1 se trova errori. `domande_foglio.py check NN_NOME` controlla anche un ODS fornito dal docente nel percorso previsto.
3. Esegui `python3 scripts/domande_foglio.py anteprima NN_NOME` per ricavare `controlli/anteprima_domande.pdf` dall'ODS validato. Collega il file al docente: contiene testi, alternative e risposte corrette evidenziate. In chat riporta soltanto modifiche, configurazione e decisioni aperte. Attendi l'approvazione esplicita di quel contenuto prima di generare le varianti e usa `domande_foglio.py approva NN_NOME`. Dopo ogni modifica genera una nuova anteprima.
4. Solo allora `quiz.py genera NN_NOME --varianti N`.

## 5. Banca delle domande

La banca raccoglie le domande dei quiz con la difficoltà misurata sugli studenti, per comporre quiz bilanciati. Sta in `radice/_banca/banca.ods`.

```
python3 scripts/banca.py aggiungi NN_QUIZ     # dopo correggi-quiz: unisce domande/domande.ods e difficoltà misurata (banca nella radice, accanto a NN_QUIZ)
python3 scripts/banca.py componi NN_QUIZ [--argomento A] [--indicatore ANA] [--difficolta 0.3-0.7] [--n 10]
```

`aggiungi` vale una volta per quiz: se il quiz è già nella colonna `Quiz` della banca si ferma, perché conterebbe due volte gli stessi studenti. Nella colonna `Alternative errate` c'è un'alternativa per riga della cella. Difficoltà = 1 − quota di risposte corrette; con più quiz è la media pesata sugli studenti. Le domande mai somministrate non hanno difficoltà e non passano un filtro di difficoltà. `componi` estrae a caso fra le domande che rispettano i filtri e scrive un `domande.ods` pronto per `quiz.py genera` (una versione per domanda). Con classi sotto 20 studenti la difficoltà è indicativa: dillo al docente. Verifica le coppie locali. Applica [controllo, anteprima e conferma](quiz.md#3-generazione) anche alla banca.

La colonna `Dati della versione` conserva le alternative anche quando contengono più righe, l'ordine fisso e i punteggi specifici. Se l'estrazione include domande con e senza indicatore, `componi` crea un quiz senza pesi per indicatore e lo segnala.
