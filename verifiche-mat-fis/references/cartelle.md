# Cartelle di lavoro

Valgono per ogni comando che scrive file. Questo è l'**unico** documento dei percorsi: gli altri rimandano qui. Lo schema è in `scripts/cartelle.py` (`SCHEMA`, `RUOLI`, `percorso()`): tutti gli script derivano da lì i percorsi e rifiutano una cartella senza `progetto.json`.

## 1. Regola

- Una cartella per prova o quiz, chiamata `NN_NOME` (`01_VERIFICA_RETTE`, `02_QUIZ_CINEMATICA`). La numerazione è unica e progressiva per tutti i tipi. Il numero successivo è il massimo esistente più uno: non riusa i buchi e non rinumera.
- **Prima di scrivere acquisisci la radice dal docente** (default: la cartella corrente). Riusa quella già indicata. Per una nuova prova o quiz crea la cartella con `python scripts/cartelle.py nuova NOME --tipo prova|quiz [--importata] [--radice DIR]`. Non scrivere mai nella cartella della skill né fuori dallo schema.
- Due tipi, due percorsi:
  - `prova`: verifica, varianti, assenti, adattate, recupero, laboratorio, griglie d'esame (varia solo il contenuto);
  - `quiz`: un solo quiz per cartella.
- `--importata`: punteggi anonimi forniti dal docente, nessun file generato dalla skill. Crea solo le cartelle che servono (§2 e §3).
- Ogni script prende la cartella (`NN_NOME`) e, per le prove, l'ID della versione. Non esistono `--out` o `--risultati`.
- `cartelle.py verifica NN_NOME` elenca le difformità dallo schema (exit 1): lancialo alla fine di ogni flusso e prima di `chiudi-prova`. `cartelle.py elenco [--radice DIR]` mostra tipo, fase e file di statistiche di ogni cartella. `cartelle.py migra NN_NOME [--versione V] [--applica]` porta una cartella del vecchio layout (`risultati/`, `scansioni/`, `quiz_out/`...) a quello attuale: senza `--applica` elenca soltanto gli spostamenti.

## 2. Percorso non-quiz (`tipo: prova`)

ID versione `<V>`: maiuscole, cifre e underscore. `A`, `B` (file), `ASS` (assenti), `REC` (recupero), `<base>_<ADT>` per le adattate (`A_DSA`, `A_TEMPO`, `A_BES`). Si registra con `progetto.py versione NN_NOME V --durata MIN --font FONT [--standard V0]`.

```
NN_NOME/
  progetto.json  .gitignore
  scalette/    scaletta_<V>.md
  prove/       prova_<V>.tex|pdf
  registri/    registro_<V>.xlsx  evidenze_<V>.json  derivazioni_<V>.json  copertura_<V>.json
  correttori/  soluzione_<V>.json  correttore_<V>.tex|pdf  svolgimento_<V>.tex|pdf
  calcoli/     verifica_calcoli.py  esito.txt  risultati.json  (laboratorio: dati e analisi)
               figure/  sorgenti e file da includere nei documenti, se presenti
  controlli/   check_<V>.txt  lint_<V>.txt  ricette_<V>.txt  confronta_<V1>_<V2>.txt  stato.txt  testo_<V>.txt  chiusura.txt
  consegne/<V>/        S01.pdf o cartella S01/                          (codici, nomi oscurati)
  correzioni/<V>/      correzioni.json (argomento, classe, data)  feedback.json  schede/S01.pdf  fascicolo/  note_correzione.md
                       (feedback senza punteggi né voti, solo codici)
  statistiche/<V>/     statistiche.md  statistiche_<tabella>.csv  report_classe.md   (anonimo)
```

- Le prove importate hanno solo `registri/`, `controlli/`, `consegne/`, `correzioni/`, `statistiche/`.
- Il suffisso `_<V>` identifica la versione in ogni file; il prefisso è il ruolo. Niente `registro_evidenze.xlsx` o `correttore.tex` senza suffisso.
- `progetto.json` contiene solo gli ID delle versioni, le preferenze e le approvazioni; i percorsi non si scrivono mai a mano.
- Compila in una cartella temporanea: in `prove/` e `correttori/` restano solo `.tex` e `.pdf` (niente `.aux`, `.log`, `.out`). Il testo estratto del PDF va in `controlli/testo_<V>.txt`.
- `fascicolo/` contiene `Schede_complete.pdf` e `Schede_complete_fronteretro.pdf`.
- `consegne/<V>/punteggi.xlsx` (facoltativo) è il file dei punteggi che il docente compila da sé: registro più una colonna per alunno ([statistiche §2](statistiche.md#2-importa-punteggi)).

| Comando | Scrive in |
|---|---|
| `nuova-verifica`, `varianti`, `recupero` | `scalette/`, `prove/`, `progetto.json` |
| `correttore` | `registri/`, `controlli/check_<V>.txt` |
| `genera-correttore`, `rigenera-correttore` | `correttori/`, `registri/copertura_<V>.json` se richiesto lo svolgimento |
| `stato`, `confronta`, `copertura` | `controlli/`, `registri/copertura_<V>.json` |
| `verifica-calcoli`, `risultati-correttore` | `calcoli/`, `controlli/lint_<V>.txt`, `controlli/ricette_<V>.txt` |
| `compila` | `prove/` o `correttori/`, `controlli/testo_<V>.txt` |
| `correggi` | `correzioni/<V>/` |
| `importa-punteggi` (prova) | `statistiche/<V>/` |
| `statistiche`, `report-classe` | `statistiche/<V>/` |
| `chiudi-prova` | `_storico/`, `controlli/chiusura.txt` |
| `analisi-registro` | `_registro/<CM>/` (radice, non una cartella `NN_NOME`) |
| `recupero-personalizzato` | `_registro/<CM>/` (gruppi, fonti); le prove in una cartella `NN_RECUPERO_<CM>` (`recupero`, versioni `REC1`...) |

## 3. Percorso quiz (`tipo: quiz`)

```
NN_NOME/
  progetto.json  .gitignore
  domande/     domande.xlsx  domande_<tema>.json
  varianti/    quiz_<COD>.tex|pdf  quiz_<COD>_A3.tex|pdf  quiz_chiavi.json|xlsx    (anonima)
  stampa/      quiz_stampa.pdf
  controlli/   scaletta_domande.md  controllo_domande.txt  anteprima_domande.pdf  chiusura.txt
  consegne/    Cognome_Nome.pdf|jpg (o S01.pdf): fogli risposte scansionati; con nomi solo se l'agente non li apre
  correzioni/  risposte_studenti.xlsx  risposte_scansioni.xlsx  letture/  anomalie_lettura.txt  quiz_risultati.xlsx  valutazioni.md   (con nomi)
  statistiche/ statistiche.md  statistiche_{classe,domande,distrattori,indicatori,distribuzione}.csv  report_classe.md   (anonimo)
```

- Il quiz importato ha solo `domande/`, `controlli/`, `consegne/`, `correzioni/`, `statistiche/`.
- `varianti/` contiene solo PDF, sorgenti e chiavi: nessun nome e nessun file che cambia dopo la stampa. `quiz_chiavi.json` va conservato e `genera` non lo sovrascrive: per rigenerare, il docente cancella `varianti/` e `stampa/` (solo se non ha ancora stampato).
- `genera` scrive anche il modello vuoto `correzioni/risposte_studenti.xlsx`.

| Comando | Scrive in |
|---|---|
| `quiz-domande` | `domande/`, `controlli/` (scaletta, validazione e anteprima PDF) |
| `banca-domande` | `_banca/`, `domande/` |
| `quiz` (`genera`) | `varianti/`, `stampa/`, `correzioni/risposte_studenti.xlsx` |
| `correggi-quiz` (`leggi`, `rivedi`, `correggi`) | `correzioni/`, `statistiche/` |
| `importa-punteggi` (quiz) | `correzioni/`, `statistiche/` |
| `statistiche`, `report-classe`, `chiudi-prova` | `statistiche/`, `_storico/` |

## 4. Radice

```
radice/
  01_VERIFICA_RETTE/  02_QUIZ_CINEMATICA/  ...      cartelle NN_NOME
  _banca/banca.xlsx                                  banca delle domande dei quiz
  _storico/storico.csv  storico.xlsx                 aggiornati da `chiudi-prova`
  _sintesi/                                          sintesi stampabile del flusso (`aiuto`)
  _registro/<CM>/                                    analisi del registro online di una classe-materia (`analisi-registro`): registro.csv  digest.json  testi.json  analisi.xlsx  insufficienti.xlsx  gruppi_recupero.json  fonti_recupero.json  nomi.json  (una riga per alunno: .gitignore esclude tutto)
```

Nella radice ci sono solo cartelle `NN_NOME` e cartelle che iniziano con `_`. Una prova già esistente, chiamata diversamente, resta com'è finché il docente non chiede `migra`: proponi la numerazione solo per le nuove.

## 5. Privacy

Tre cartelle di ruolo, con lo stesso significato nei due percorsi:

- `consegne/`: input del docente. Privata.
- `correzioni/`: output per alunno (schede di feedback, letture, risposte, risultati dei quiz). Privata.
- `statistiche/`: output anonimo (alunni indicati come A01, A02...). Versionabile.

Il `.gitignore` della cartella esclude `consegne/` e `correzioni/` per intero; `statistiche/` e `controlli/` non contengono mai nomi. Non copiare nomi in altri file.

### Uso dell'IA a scuola (DM MIM n. 215 del 6 novembre 2026 e Allegato tecnico)

Tutto ciò che l'agente legge, scrive o riceve in chat è un prompt a un sistema di IA. Nel prompt **non entrano mai**: nomi, iniziali, foto, indirizzi, codici fiscali, email; salute, disabilità, BES, DSA, PDP, PEI, famiglia, religione o rendimento di un singolo alunno riconoscibile; episodi, date, luoghi o classi che lo rendano riconoscibile. Sono ammessi argomenti, livelli generici, categorie ampie («alunni con difficoltà di lettura»), esempi inventati e documenti già anonimizzati. Un codice (`S01`) non rende anonimi i dati: la tabella codice → alunno resta solo al docente, fuori dalla cartella della prova e fuori dal contesto dell'agente.

- **Prove da leggere a vista** (`correggi`): l'agente guarda le scansioni e scrive il feedback nelle schede. Prima il docente **oscura a mano i nomi** (intestazione e ogni altro punto) e rinomina i file con un codice: `consegne/<V>/S01.pdf`, `S01/` con foto o `S01_1.jpg`. Nome del file e schede usano solo il codice. Se trovi un nome in una scansione, in un nome di file o in chat: fermati, non trascriverlo e chiedi di oscurarlo.
- **Prove adattate**: non dire per quale alunno è una versione adattata né perché; dai alla versione un ID neutro e non collegare codice e adattamento.
- **Elaborazione solo locale** (`quiz.py leggi`, `rivedi`, `correggi`, `fascicolo.py`, `importa.py`): i nomi sono ammessi nei file in `consegne/` e `correzioni/` solo se l'agente lancia i comandi senza aprire né stampare quei file e quelle immagini (`letture/*_nome.png`, `risposte_*.xlsx`, `quiz_risultati.xlsx`). Gli script non scrivono nomi su stdout; all'agente servono solo i file di `statistiche/`. Il foglio `Anomalie` e l'editor `rivedi` li guarda il docente, non l'agente.
- **Supervisione umana**: valutare elaborati che valgono per il voto è un uso ad alto rischio (AI Act). L'agente **non assegna punteggi né voti** agli elaborati: dà solo un feedback descrittivo ([correzione §0](correzione.md#0-divieto-nessun-punteggio-nessun-voto)). Punteggi e voti li decide il docente e li calcola software deterministico (`importa.py`, `quiz.py`). Non usare la skill per ammissioni, orientamento, comportamento, né per dedurre emozioni o personalità.
- **Strumento**: la skill non rende conforme l'IA che la esegue. Prima di caricare materiali, il docente verifica con il dirigente che lo strumento sia autorizzato dalla scuola (scopo, dichiarazione di conformità del fornitore, nessun addestramento su prompt e risposte, dati nello SEE, cancellazione a fine anno).
