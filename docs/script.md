# Riferimento degli script

Tutti gli script stanno in `verifiche-mat-fis/scripts/`. Si lanciano dalla radice della skill (o dal percorso in cui è installata) con `python3 scripts/<nome>.py`. Prendono la cartella `NN_NOME` (e, per le prove, l'ID versione) e ricavano i percorsi da `cartelle.py`: non esistono `--out` o percorsi liberi. Di solito li lancia l'assistente; puoi lanciarli anche tu. Per i comandi della skill che li usano vedi [comandi.md](comandi.md).

Dipendenze: `python3 -m pip install -r verifiche-mat-fis/requirements.txt` (`odfpy`, `openpyxl` per leggere i vecchi XLSX, `opencv-python-headless`, `numpy`, `sympy`). Programmi esterni: `pdflatex` (o `xelatex`/`lualatex`), `latexmk`, `pdfinfo`, `pdftotext`, `pdftoppm`, `pdfunite` (Poppler). Solo su Linux è verificato.

## Indice

[Cartelle e progetto](#cartelle-e-progetto) · [Registro e correttore](#registro-e-correttore) · [Compilazione e verifica parametrica](#compilazione-e-verifica-parametrica) · [Calcoli](#calcoli) · [Quiz](#quiz) · [Correzione, importazione e statistiche](#correzione-importazione-e-statistiche) · [Registro online](#registro-online) · [Test](#test)

## Cartelle e progetto

### `cartelle.py`

Schema unico dei percorsi (`SCHEMA`, `RUOLI`, `percorso()`) e gestione delle cartelle numerate.

| Sottocomando | Effetto |
|---|---|
| `nuova NOME --tipo prova\|quiz [--importata] [--radice DIR]` | Crea la cartella successiva (`NN_NOME`) con `progetto.json` e `.gitignore`; stampa il percorso. |
| `elenco [--radice DIR]` | Tipo, fase e file di statistiche di ogni cartella. |
| `verifica NN_NOME` | Elenca le difformità dallo schema (exit 1). |
| `migra NN_NOME [--versione V] [--applica]` | Porta il vecchio layout a quello attuale; senza `--applica` elenca soltanto. |
| `migra DIR --approvazioni [--applica]` | Sposta le approvazioni da `progetto.json` ad `approvazioni.json` (conferma «migrata», data ignota). |
| `migra DIR --glossario [--applica]` | Rinomina i campi dei JSON secondo il [glossario](../verifiche-mat-fis/references/glossario.md): `standard` → `base` in `progetto.json`, `richieste` → `punti` in `registri/copertura_<V>.json`. Senza `--applica` elenca i file. |
| `migra DIR --ods [--applica]` | Rigenera in ODS i vecchi XLSX di `DIR` (registri con note comprese) e li rinomina `nome_DEPRECATO.xlsx`. Senza `--applica` elenca soltanto: chiedi conferma al docente prima. I grafici non si migrano; dopo la migrazione dei quiz rifai anteprima e approvazione delle domande. |

`controlla-consegne NN_NOME V` verifica i nomi codificati delle scansioni scritte senza mostrarli.

### `progetto.py`

Su `versione` usa `--finalita recupero`: il registro del recupero non si genera (`registro_evidenze.py write` lo rifiuta, [REGOLA-REC-04](../verifiche-mat-fis/references/regole.md)).

Versioni, stati, approvazioni, confronto e copertura ([progetto.md](../verifiche-mat-fis/references/progetto.md)).

| Sottocomando | Effetto |
|---|---|
| `versione NN_NOME ID --durata MIN --font FONT [--base ID] [--fase FASE] [--tipo T] [--non-sottoinsieme]` | Registra una versione in `progetto.json`. Rifiuta tipi che non stanno insieme (assenti, adattate, ridotte non sottoinsieme, recupero): una cartella ciascuno. `--base NN_ORIGINE/ID` aggancia una prova di un'altra cartella. |
| `stato NN_NOME` | Stato di scaletta e registro per versione. |
| `approva NN_NOME ID scaletta\|registro (--conferma TESTO \| --delega TESTO) [--classe medio]` | Valida prima di salvare in `approvazioni.json`, con data ed esito. Serve la conferma del docente o la sua delega per quell'approvazione. Chiedi il livello mancante. |
| `brief nuova\|imposta\|verifica NN_NOME [id=valore …]` | Brief della prova in `controlli/brief.ods` ([brief.py](#briefpy)). `verifica` stampa le decisioni pendenti in JSON ed esce con 3 se ce ne sono. |
| `scaletta verifica\|scheletro NN_NOME V` | `verifica`: errori e avvisi della scaletta (exit 1 se ci sono errori). `scheletro`: evidenze candidate in `controlli/scheletro_<V>.json`. |
| `tempi NN_NOME V` | Stima e margine dalla scaletta, margine minimo per classe, fattore di tempo delle versioni ridotte o adattate, coerenza peso/tempo (JSON, exit 1 con errori). `versione` accetta `--fattore-tempo` e `--tempo-osservato`. |
| `traccia NN_NOME V [--tipografia MOTIVO]` | Registra la traccia e le figure dalla scaletta approvata. Documenta solo refusi a parità di revisione. |
| `preferenze NN_NOME mostra`, `riprendi CAMPI --da NN_ORIGINE`, `ripristina CAMPI` | Confronta le sole scelte selezionate. Scrivi solo con `--applica`. |
| `argomento NN_NOME SIGLA NOME [--locale]` | Dicitura didattica per una sigla canonica o nuova coppia locale confermata. |
| `confronta NN_NOME ID_PRIMA ID_DOPO` | Confronto fra registri; legge `registri/derivazioni_<ID_DOPO>.json`; scrive `controlli/confronta_*.txt`. |
| `copertura NN_NOME ID` | Controlla `registri/copertura_<ID>.json` (exit 1 se incoerente). |

## Registro e correttore

### `schede.py`

| Sottocomando | Effetto |
|---|---|
| `formatta` | Riscrive ogni scheda di `references/schede/` nella forma canonica. |
| `verifica` | Exit 1 se una scheda viola lo schema (sigle duplicate, righe senza Minimo o Programma, tetti non validi, criteri mancanti fuori dal laboratorio). |

### `brief.py`

I primi tre si lanciano con `progetto.py brief …`; `genera` con `brief.py genera`.

| Sottocomando | Effetto |
|---|---|
| `nuova NN_NOME` | Crea `controlli/brief.ods`: una riga per parametro di `references/brief.json` (tipo, valori ammessi, default, stato) con `Valore` vuoto. |
| `imposta NN_NOME id=valore …` | Scrive i valori scelti dal docente, validati per tipo e valori ammessi; se il parametro manca nel `brief.ods` (creato prima che esistesse) aggiunge la riga in coda. |
| `verifica NN_NOME` | JSON con `pendenti` (parametri obbligatori o da chiedere senza valore, con le domande) e `valori` (scelti o di default). Exit 3 se ci sono decisioni pendenti. |
| `genera` | Stampa la tabella decisione, default, quando chiedere, da `brief.json` (non versionata). |

Gli script non fanno mai domande interattive: le domande le pone l'agente, tutte insieme, dall'uscita di `verifica`.

### `storico_dati.py`

`registra`, `controlla` e `tabella` per il non riuso dei dati ([REGOLA-STO-01..03](../verifiche-mat-fis/references/regole.md)): `_storico/dati_usati.json` per anno scolastico (settembre–agosto), versione per assenti (`progetto.py versione --tipo assenti`) diversa per numeri e testo da ogni versione dell'anno, tabella obiettivo, punto originale e derivato in `controlli/derivazione_<V>.md`. Le versioni ridotte e adattate non entrano nello storico. `statistiche.py chiudi` registra le versioni; `calc_varianti.cerca_dati` accetta `escludi_numeri=storico_dati.dati_esclusi(c)`.

### `prova_lint.py`

`prova_lint.py NN_NOME V [prova|correttore|svolgimento]` stampa in JSON i problemi del TeX (regola, severità, riga, correzione) ed esce con 1 se ci sono errori. `compila.py` lo esegue prima di compilare.

### `registro_evidenze.py`

Generazione, formattazione scura (`#1C1C1C`, bordo chiaro sotto l'ultima riga di ogni esercizio), validazione e aggiornamento del registro delle evidenze.

| Sottocomando | Effetto |
|---|---|
| `write NN_NOME V --classe basso\|medio\|alto [--griglia matematica\|fisica\|mista]` | Crea `registri/registro_<V>.ods` da `registri/evidenze_<V>.json`; rifiuta destinazioni esistenti.  |
| `check NN_NOME V --classe …` | Valida schema, campi, totale 1000, 1–50 evidenze, livelli, quote e regole didattiche (errori e avvisi in JSON, exit 1 con errori); stampa i riepiloghi per esercizio, indicatore, sigla e livello. |
| `update NN_NOME V --classe … [--nota E05=E07]` | Se cambia una riga annotata, mostra le azioni e chiede la destinazione. Mantiene il file finché il docente decide. |

Trova i [campi ODS](../verifiche-mat-fis/references/registro_ods.md#1-registro-ods-prima-del-latex) per intestazione, anche nei vecchi registri senza celle unite. Usa sigle canoniche o locali confermate.

### `correttore.py`

```sh
python3 scripts/correttore.py NN_NOME V [--svolgimento] [--livelli]
python3 scripts/correttore.py NN_NOME V --scheletro [--griglia G]
```
`--scheletro` scrive `controlli/scheletro_soluzione_<V>.json`: un passaggio vuoto `{id, tipo, evidenza, testo}` per evidenza (tipo proposto dall'indicatore; in 1ª e 2ª anche `dati_incognite`); il modello riempie solo i `testo`. Se `esercizi.<n>.testo` manca, lo script lo copia dalla prova ([REGOLA-COR-05](../verifiche-mat-fis/references/regole.md#regola-cor-05--passaggi-sequenziali-tipizzati), [COR-06](../verifiche-mat-fis/references/regole.md#regola-cor-06--dati-e-incognite-in-prima-e-seconda)).
Compone il correttore (e, su richiesta, lo svolgimento studenti) dal registro approvato e da `correttori/soluzione_<V>.json`. Con `--svolgimento` scrive anche `registri/copertura_<V>.json`. Usa `correttore_template.tex` e `svolgimento_studenti_template.tex`. L'ultima pagina «Risultati attesi» riassume per punto formule, valori e risposte, ricavati dai passaggi; `esercizi.<n>.risposte.<punto>` è la risposta facoltativa ([REGOLA-COR-08](../verifiche-mat-fis/references/regole.md#regola-cor-08--pagina-finale-dei-risultati-attesi)). Il campo facoltativo `evidenze.<ID>.titolo` (LaTeX, con matematica) sostituisce nel correttore la descrizione del registro. Avvisa sul superfluo ([REGOLA-COR-07](../verifiche-mat-fis/references/regole.md#regola-cor-07--niente-superfluo-nella-soluzione)): passaggi oltre `passaggio_max` caratteri, testi identici, campi vuoti, criteri ripetuti o già nelle note, `testo` degli esercizi ripetuto dalla prova.

## Compilazione e verifica parametrica

### `compila.py`

```sh
python3 scripts/compila.py prova NN_NOME V [--motore pdflatex|xelatex|lualatex]
python3 scripts/compila.py correttore NN_NOME V --classe medio [--svolgimento] [--livelli]
```
Compila con `latexmk`, controlla le pagine con `pdfinfo`, estrae il testo con `pdftotext` in `controlli/testo_<V>.txt`; per il correttore esegue prima validazione del registro, composizione e lint dei calcoli. Pubblica i PDF solo se tutti i documenti richiesti sono compilati.

### `rette.py`

Verifica breve di 3ª sulla retta nel piano cartesiano (45 minuti): appartenenza, intersezione, punto medio, equazione di una retta.

```sh
python3 scripts/rette.py proponi NN_NOME V --classe medio --griglia competenze|nessuna --senza-supporti [--seme N] [--base A] [--ridotta]
python3 scripts/rette.py genera NN_NOME V
python3 scripts/rette.py correttore NN_NOME V [--svolgimento]
```
`proponi` scrive la scaletta e i dati; `genera` produce la prova dopo l'approvazione; `correttore` compone il correttore dal registro approvato. Per le sole versioni parallele: `--base A --seme 12` (dati e contesto diversi, stesso carico, 45 minuti). Per la prova ridotta: `A_TEMPO` con `--base A --ridotta` (35 minuti, omette l'ultima verifica di appartenenza, quote ricalibrate a 1000 con aritmetica intera). I risultati esatti sono in `calcoli/risultati_<V>.json`.

## Calcoli

### `calcoli.py`

| Sottocomando | Effetto |
|---|---|
| `esegui NN_NOME [FILE] [--versione V]` | Riparte da zero, pubblica il JSON a controlli superati. Se fallisce blocca i risultati precedenti. File comune solo con `risultati_condivisi` esplicito. |
| `applica NN_NOME V` | Inserisce nel preambolo di correttore e svolgimento il blocco `% RISULTATI-INIZIO … % RISULTATI-FINE` con le definizioni `\ris{chiave}`. Una chiave assente è un errore. |
| `lint NN_NOME V [--avviso]` | Elenca i numeri che non vengono dai calcoli, dalla prova o dalle costanti (`controlli/lint_<V>.txt`, exit 1). Una riga con `% ok-numeri` è esclusa. |
| `ricette [NN_NOME V]` | Ricetta di calcolo per ogni argomento delle schede (o delle evidenze di `V`). |
| `costanti` | Costanti della skill con la fonte; quelle «CODATA» vanno proposte e confermate. |

### Moduli di calcolo (importati dagli script di `calcoli/`)

| Modulo | Contenuto |
|---|---|
| `calc_risultati.py` | Classe `Risultati`: `num` (cifre significative), `incertezza`, `expr` (sympy → LaTeX), `tex` (codice grezzo, per i grafici). Scrive `calcoli/risultati[_<V>].json`. |
| `calc_mat.py` | Equazioni, sistemi, disequazioni, domini, tabelle dei segni, derivate, integrali, limiti, asintoti, `studio_funzione`, equazioni differenziali, metodi numerici, geometria analitica, statistica e probabilità, algebra, solidi, trigonometria, complessi, `tikz_funzione`. |
| `calc_fis.py` | `COSTANTI` (fonte unica), unità e dimensioni, formule letterali, plausibilità, modelli per le classi 1–5 (cinematica, dinamica, urti, rotazioni, fluidi, termodinamica, ottica, onde, elettromagnetismo, relatività, quantistica, nucleare). |
| `calc_lab.py` | `misura`, `propaga` (formula e Monte Carlo con seme fisso), `compatibilita`, `regressione` pesata, `regressione_xy` (incertezza anche su x), `linearizza`, esperimenti modellati (`pendolo`, `boyle`, `zero_assoluto`, `calore_lavoro`, `balmer`, `e_su_m`, `carica_elementare`, `conservazione_qdm`), `tikz_dati`, `tikz_istogramma`. |
| `calc_varianti.py` | `cerca_dati`, `onere`, `confronta_onere`, `errori_tipici`, `domanda` (risposta e distrattori da formula e dati). |

Regole: ogni risultato si verifica per due vie diverse; nessun numero del correttore copiato a mano; i dati delle versioni restano da approvare dal docente.

## Quiz

### `quiz.py`

Adattato da [multiple-choice-randomizer-latex](https://github.com/giulioleuci/multiple-choice-randomizer-latex) (GPL-3.0).

| Sottocomando | Effetto |
|---|---|
| `genera NN_NOME [--varianti 2] [--corretta 4] [--non-data 1] [--errata 0] [--annullata P] [--minimo P] [--pesi ANA=250,…] [--no-pdf]` | `domande/domande.ods` → `varianti/`, `stampa/quiz_stampa.pdf`, `correzioni/risposte_studenti.ods`. Non sovrascrive `quiz_chiavi.json`. |
| `leggi NN_NOME` | Legge `consegne/` con OpenCV e scrive `correzioni/risposte_scansioni.ods` e `letture/`. Rilanciabile: aggiunge solo i file nuovi. |
| `rivedi NN_NOME [--no-browser]` | Server locale (`127.0.0.1`, porta casuale, token) con l'editor di `assets/rivedi/`. Tasti: `A`–`J` imposta, `0` svuota, `*` annulla, `Invio` conferma, frecce e `[` `]` navigano. Salvataggio automatico. |
| `correggi NN_NOME [--risposte FILE] [--revisione-confermata] [--soglia S]` | `quiz_risultati.ods` (Studenti, Domande, Distrattori, Classe) e `statistiche/`. Per le scansioni esige la conferma del docente. Si ferma per ID duplicati o codici sconosciuti. |

Colonne di `domande.ods`: obbligatorie `Testo della domanda`, `Risposta corretta`, almeno una `Alternativa N`; facoltative `Numero Colonne Alternative`, `Punteggio corretta/non data/errata`, `Indicatore` (ANA, SVI, ARG, COM), `Alternative fisse` (vuota = tutto mescolato; `tutte` = ordine scritto; `N` = ultime N in fondo). Al massimo 10 alternative (A–J). Un `%` senza `\` ferma lo script.

### `omr.py`

Modulo (non da terminale): geometria del foglio risposte, TikZ del foglio e lettura OpenCV (quadrati di riferimento, QR, riempimento dei cerchi). La geometria è salvata in `quiz_chiavi.json`, quindi stampa e lettura usano gli stessi numeri.

### `domande_foglio.py`

| Sottocomando | Effetto |
|---|---|
| `write NN_QUIZ domande/domande_<tema>.json` | Controlla e scrive `domande/domande.ods`, un foglio per domanda (D01, D02…). Exit 1 se trova errori; segnala avvisi. |
| `check NN_QUIZ` | Controlla un `domande.ods` fornito dal docente. |
| `anteprima NN_QUIZ` | Scrive `controlli/anteprima_domande.pdf` con testi, alternative e risposte corrette evidenziate. |
| `approva NN_QUIZ` | Registra il consenso esplicito sull'anteprima. `quiz.py genera` verifica l'impronta dell'ODS prima dell'estrazione. |

### `banca.py`

`aggiungi NN_QUIZ` e `componi NN_QUIZ [--argomento A] [--indicatore ANA] [--difficolta 0.3-0.7] [--n 10]` sulla banca `_banca/banca.ods` ([comandi.md](comandi.md#banca-domande)).

## Correzione, importazione e statistiche

### `conversione_voto.py`

Solo conversione deterministica del totale su 1000 in voto in decimi, usata da `quiz.py`, `importa.py` e `statistiche.py`. Vedi [valutazione.md §6](valutazione.md#6-dal-totale-al-voto).

### `fascicolo.py`

```sh
python3 scripts/fascicolo.py NN_NOME V --scheda S01       # compila una scheda (taratura o aggiornamento)
python3 scripts/fascicolo.py NN_NOME V --genera-schede    # tutte le schede e il fascicolo
python3 scripts/fascicolo.py NN_NOME V                    # unisce i PDF già disponibili
```
Usa `scheda_alunno_template.tex`, compila due volte e richiede una pagina A4 per scheda. Scrive `schede/<codice>.pdf`, `fascicolo/Schede_complete.pdf` e `Schede_complete_fronteretro.pdf`. Richiede `pdflatex`, `pdfpages`, `pdfinfo`.

### `importa.py`

`prova NN_NOME V PUNTEGGI.ods [--formato percentuali|punti]` e `quiz NN_NOME PUNTEGGI.ods [--chiavi quiz_chiavi.json] [--corretta 4 --non-data 1 --errata 0]`. Si ferma se mancano evidenze, se un valore non è numerico o supera il massimo.

### `statistiche.py`

`chiudi NN_NOME` (storico nella radice, fase chiusa) e `report NN_NOME` (`report_classe.md`). Nelle prove importate produce anche la tabella `prerequisiti` (solo classe); il dettaglio per studente va in `correzioni/<V>/prerequisiti_alunni.csv`, privato. Il calcolo comune (descrittive, difficoltà, discriminazione al 27%, affidabilità, errore standard di misura, segnalazioni) è usato anche da `quiz.py` e `importa.py`.

### `grafici.py`

Modulo di sola libreria (nessun comando): `istogramma`, `esiti_domande` e `andamento` scrivono grafici anonimi in PNG (matplotlib) dai dati già presenti negli ODS, in file separati, mai dentro il foglio.

## Registro online

### `riferimenti.py`

`verifica` controlla link e ancore dei `.md` (skill, docs, README) e il limite di 4.000 token per file di riferimento (`regole.md`, valori e regole, escluso); `indice` scrive `references/indice.md` (comando → sezioni da leggere → token); `confronta [--rev REV] FILE…` elenca ciò che un `.md` ha perso rispetto a `REV` (default `16427e1`, il commit prima della riscrittura compatta): span fra backtick, destinazioni dei link, ID di regola, numeri, titoli (exit 1; un taglio voluto si dichiara nel commit). Dopo ogni modifica ai riferimenti o alla tabella dei comandi di `SKILL.md` rigenera l'indice.

### `recupero.py`

`nuovo NN_NOME` elenca in JSON prove e quiz della radice con i loro argomenti, da registri, scalette o domande (exit 3: decisione del docente). `nuovo NN_NOME NN_PROVA[,NN_PROVA…]` crea `controlli/gruppi_recupero.ods` (escluso da git) con quegli argomenti in colonna e 30 righe `S01…` da segnare con «x»; una sigla nell'elenco aggiunge un argomento. Legge anche registri con sigle precedenti e le segnala. `tabella NN_NOME FILE|-` legge la tabella argomenti × studenti del docente (ODS, XLSX, CSV, testo o stdin; ✗ e ◐ da recuperare, gli altri simboli della legenda no; ogni altro contenuto è un errore che non lo ripete), riempie lo stesso foglio e forma i gruppi. `gruppi`, `verifica`, `esiti`: gruppi `REC<n>_<ARGOMENTI>` con durata proposta (60, 90 o 120 minuti, poi di 30 in 30: gli argomenti non hanno limite) ed esercizi per argomento, controlli ([REGOLA-REC-01..05](../verifiche-mat-fis/references/regole.md)) e report anonimo degli esiti NR/PR/R per argomento.

### `registro_online.py`

| Sottocomando | Effetto |
|---|---|
| `analizza CM [FILE.csv] [--nome sigla="Nome completo"]… [--radice DIR]` | CSV anonimo → `_registro/<CM>/{registro.csv, digest.json, analisi.ods, insufficienti.ods}`. Usa `testi.json` se presente. Senza `FILE.csv` rilegge `registro.csv`. |
| `gruppi CM` | Legge `insufficienti.ods` (anche modificato), assegna `REC1_<ARGOMENTI>` e scrive `gruppi_recupero.json`. |
| `fonti CM` | Esercizi già assegnati per argomento → `fonti_recupero.json`. |

`CM` è classe_materia in maiuscolo (`3A_MAT`, `4B_FIS`). Il CSV ha colonne fisse fino a «Quota individuale», poi una colonna per studente; righe `Scritto`, `Evidenza`, `Stato recupero`, `Voto finale`, `Orale` (in centesimi). Vedi [analisi_registro.md](../verifiche-mat-fis/references/analisi_registro.md). `esempio.csv` nella radice del repository mostra il tracciato.

## Test

Tutti con dati fittizi e senza dipendenze di test esterne.

| File | Verifica |
|---|---|
| `test_progetto.py` | Revisioni, approvazioni, note, privacy, quiz e pubblicazione dei PDF. |
| `test_livelli.py` | Livelli delle evidenze, quote e obblighi del registro. |
| `test_quiz.py` | Generazione, compilazione PDF, lettura e correzione dei quiz; controlla i punteggi. |
| `test_correzione.py` | Conversione totale → voto. |
| `test_statistiche.py` | Cartelle, statistiche, importazione, banca e domande, migrazione. |
| `test_correttore.py` | Soluzione del correttore: alternative verificate, dipendenze, errori tipici. |
| `test_riferimenti.py` | Link e ancore dei `.md`, limite di token, indice dei riferimenti aggiornato, perdite di `confronta`, link diretto da `SKILL.md` a ogni riferimento, indice nei file oltre 100 righe. |
| `test_recupero.py` | Recupero per gruppi: scelta delle prove, foglio, gruppi, durata, esercizi comuni, esiti. |
| `test_registro_online.py` | Analisi del registro online e gruppi di recupero. |
| `test_calcoli.py` | Moduli di calcolo, `risultati.json`, lint. |
| `test_tabelle.py` | Lettura e scrittura ODS, lettura dei vecchi XLSX, migrazioni `migra --ods` e `migra --glossario`. |
| `test_privacy.py` | Privacy: ID neutri, parole sensibili, soglia minima nelle statistiche. |
| `test_storico_dati.py` | Storico dei dati: anno scolastico, versioni per assenti, versioni ridotte o adattate escluse. |
| `test_tempi.py` | Tempi: stima per punto, margine minimo, fattore delle versioni ridotte o adattate. |
| `test_prova_lint.py` | Lint TeX: notazioni per anno, virgola decimale, unità, prova anonima, soluzioni nei commenti, verbi di comando, Gulpease (titolo e griglia dei recuperi sono in `test_recupero.py`). |
| `test_regole_didattiche.py` | Regole didattiche del registro: ID, verbi, similarità, tetti, soglia, vincoli per argomento. |
| `test_scaletta.py` | Scaletta: tabella, livelli, sigle, dipendenze, tempi, argomenti del brief, scheletro. |
| `test_brief.py` | Brief: definizione, foglio, validazione dei valori, decisioni pendenti, tabella delle decisioni. |
| `test_schede.py` | Schede markdown: schema, forma canonica, sigle, colonne Minimo e Programma. |
| `test_regole.py` | `regole.md` valido, ID delle regole esistenti, nessuna frase lunga duplicata fra riferimenti, docs e README, `AGENTS.md` = `CLAUDE.md`. |
| `test_glossario.py` | Lint dei sinonimi vietati su riferimenti, docs e README (`glossario.py`). |

```sh
for t in progetto livelli quiz correzione statistiche registro_online calcoli; do python3 verifiche-mat-fis/scripts/test_$t.py; done
```
