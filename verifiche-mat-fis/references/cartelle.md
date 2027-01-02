# Cartelle di lavoro

Valgono per ogni comando che scrive file. Questo è l'**unico** documento dei percorsi: gli altri rimandano qui. Lo schema è in `scripts/cartelle.py` (`SCHEMA`, `RUOLI`, `percorso()`): tutti gli script derivano da lì i percorsi e rifiutano una cartella senza `progetto.json`.

**Indice.** 1 Regola · 2 Percorso non-quiz · 3 Percorso quiz · 4 Radice · 5 Privacy.

## 1. Regola

- Una cartella per prova o quiz, chiamata `NN_NOME` (`01_VERIFICA_RETTE`, `02_QUIZ_CINEMATICA`). La numerazione è unica e progressiva per tutti i tipi. Il numero successivo è il massimo esistente più uno: non riusa i buchi e non rinumera.
- **Prima di scrivere acquisisci la radice dal docente** (default: la cartella corrente). Riusa quella già indicata. Per una nuova prova o quiz crea la cartella con `python3 scripts/cartelle.py nuova NOME --tipo prova|quiz [--importata] [--radice DIR]`. Non scrivere mai nella cartella della skill né fuori dallo schema.
- **Una cartella per giorno di somministrazione e per tipo di prova.** Nella stessa cartella stanno solo versioni date insieme e che derivano dalla stessa prova: A/B su file, versioni ridotte che sono un sottoinsieme dell'ordinaria (stessi punti, meno punti), le varianti di un quiz. Hanno una cartella nuova, col numero successivo: la versione per assenti (`NN_ASSENTI_<NOME>`), le prove adattate (tutte insieme, `NN_ADATTATE_<NOME>`), le versioni ridotte il cui testo non è un sottoinsieme dell'ordinaria (`--non-sottoinsieme`), il recupero, ogni prova di un altro giorno. `progetto.py versione` rifiuta una versione di tipo diverso da quelle già presenti nella cartella.
- **Aggancio fra cartelle.** Una versione (adattata, ridotta non sottoinsieme, per assenti) che deriva da una prova di un'altra cartella si registra con `--base NN_ORIGINE/ID` (es. `--base 01_VERIFICA_RETTE/A`; la cartella è accanto, nella stessa radice). `stato`, `approva` (richiede prima la base approvata), il riallineamento, `confronta NN_NOME NN_ORIGINE/ID ID` e `storico_dati.py tabella` leggono la base nell'altra cartella. `stato` indica anche il documento da approvare nell'altra cartella. Il nome della cartella di origine compare in `progetto.json`: non scriverci dati personali.
- Due tipi, due percorsi:
  - `prova`: verifica, versioni, assenti, adattate, recupero, laboratorio, griglie d'esame (varia solo il contenuto);
  - `quiz`: un solo quiz per cartella.
- `--importata`: punteggi anonimi forniti dal docente, nessun file generato dalla skill. Crea solo le cartelle che servono (§2 e §3).
- Ogni script prende la cartella (`NN_NOME`) e, per le prove, l'ID della versione. Non esistono `--out` o `--risultati`.
- `cartelle.py verifica NN_NOME` elenca le difformità dallo schema (exit 1): lancialo alla fine di ogni flusso e prima di `chiudi-prova`. `cartelle.py elenco [--radice DIR]` mostra tipo, fase e file di statistiche di ogni cartella. `cartelle.py migra NN_NOME [--versione V] [--applica]` porta una cartella del vecchio layout (`risultati/`, `scansioni/`, `quiz_out/`...) a quello attuale: senza `--applica` elenca soltanto gli spostamenti. `cartelle.py migra DIR --ods [--applica]` rigenera in ODS i vecchi XLSX (registri con le note) e li rinomina `_DEPRECATO.xlsx`: chiedi sempre conferma al docente prima di `--applica`. I vecchi XLSX restano leggibili (sola lettura).

## 2. Percorso non-quiz (`tipo: prova`)

ID versione `<V>`: maiuscole, cifre e underscore. `A`, `B` (file), `ASS` (assenti, in una cartella a parte), `REC1_GON_FORMULE` (recupero, con gli argomenti, in una cartella a parte), `A_TEMPO` per la ridotta (in una cartella a parte se non è un sottoinsieme) e `<base>_ADATTATA`, eventualmente numerata (`A_ADATTATA`, `A_ADATTATA2`), per le adattate ([REGOLA-PRI-01](regole.md#regola-pri-01--id-neutri-per-le-versioni-adattate)): niente sigle che rivelano il bisogno. Si registra con `progetto.py versione NN_NOME V --durata MIN --font FONT [--base V0] [--tipo adattata]`.

```
NN_NOME/
  progetto.json  approvazioni.json  .gitignore
  scalette/    scaletta_<V>.md
  prove/       prova_<V>.tex|pdf
  registri/    registro_<V>.ods  evidenze_<V>.json  derivazioni_<V>.json  copertura_<V>.json
  correttori/  soluzione_<V>.json  correttore_<V>.tex|pdf  svolgimento_<V>.tex|pdf
  calcoli/     verifica_calcoli_<V>.py  esito*.txt  risultati_<V>.json (risultati.json se condivisi)  (laboratorio: dati e analisi)
               figure/  sorgenti e file da includere nei documenti, se presenti
  controlli/   brief.ods  check_<V>.txt  lint_<V>.txt  ricette_<V>.txt  confronta_<V1>_<V2>.txt  stato.txt  testo_<V>.txt  chiusura.txt
  consegne/<V>/        S01.pdf o cartella S01/                          (codici, nomi oscurati)
  correzioni/<V>/      correzioni.json (argomento, classe, data)  feedback.json  schede/S01.pdf  fascicolo/  note_feedback_elaborati.md
                       (feedback senza punteggi né voti, solo codici)  punteggi_anonimi.csv  prerequisiti_alunni.csv  (da `importa-punteggi`)
  statistiche/<V>/     statistiche.md  statistiche_<tabella>.csv  report_classe.md   (anonimo)
```

- Le prove importate hanno solo `registri/`, `controlli/`, `consegne/`, `correzioni/`, `statistiche/`.
- Il suffisso `_<V>` identifica la versione in ogni file; il prefisso è il ruolo. Niente `registro.ods` o `correttore.tex` senza suffisso.
- `progetto.json` registra versioni, preferenze e [impronte dei sorgenti](progetto.md#traccia); `approvazioni.json` le approvazioni; `controlli/brief.ods` il brief della prova.
- Compila in una cartella temporanea: in `prove/` e `correttori/` restano solo `.tex` e `.pdf` (niente `.aux`, `.log`, `.out`). Il testo estratto del PDF va in `controlli/testo_<V>.txt`.
- `fascicolo/` contiene `Schede_complete.pdf` e `Schede_complete_fronteretro.pdf`.
- `consegne/<V>/punteggi.ods` (facoltativo) è il file dei punteggi che il docente compila da sé: registro più una colonna per studente ([statistiche §2](statistiche.md#2-importa-punteggi)).

| Comando | Scrive in |
|---|---|
| `nuova-verifica`, `importa-esercizi`, `versioni`, `recupero` | `scalette/`, `prove/`, `progetto.json`; `recupero` anche `controlli/gruppi_recupero.ods`. Assenti, adattate, ridotte non sottoinsieme e recupero in una nuova cartella `NN_NOME` |
| `prepara-registro` (alias `correttore`) | `registri/`, `controlli/check_<V>.txt` |
| `genera-correttore` (alias `rigenera-correttore`) | `correttori/`, `registri/copertura_<V>.json` se richiesto lo svolgimento |
| `stato`, `confronta`, `copertura` | Sola lettura. Eventuali resoconti in `controlli/`. |
| `rivedi-prova`, `preferenze` | Proposta senza sovrascrittura. Solo dopo conferma aggiorna il progetto e i prodotti interessati. |
| `verifica-calcoli`, `risultati-correttore` | `calcoli/`, `controlli/lint_<V>.txt`, `controlli/ricette_<V>.txt` |
| `compila` | `prove/` o `correttori/`, `controlli/testo_<V>.txt` |
| `correggi` | `correzioni/<V>/` |
| `importa-punteggi` (prova) | `statistiche/<V>/` (classe), `correzioni/<V>/` (punteggi, voti e prerequisiti per studente) |
| `statistiche`, `report-classe` | `statistiche/<V>/` |
| `chiudi-prova` | `_storico/`, `controlli/chiusura.txt` |
| `analisi-registro` | `_registro/<CM>/` (radice, non una cartella `NN_NOME`) |
| `recupero-personalizzato` | `_registro/<CM>/` (gruppi, fonti); le prove in una cartella `NN_RECUPERO_<CM>` (`recupero`, versioni `REC1_<ARGOMENTI>`...) |

## 3. Percorso quiz (`tipo: quiz`)

```
NN_NOME/
  progetto.json  .gitignore
  domande/     domande.ods  domande_<tema>.json
  varianti/    quiz_<COD>.tex|pdf  quiz_<COD>_A3.tex|pdf  quiz_chiavi.json|xlsx    (anonima)
  stampa/      quiz_stampa.pdf
  controlli/   scaletta_domande.md  controllo_domande.txt  anteprima_domande.pdf  chiusura.txt
  consegne/    Cognome_Nome.pdf|jpg (o S01.pdf): fogli risposte scansionati; con nomi solo se l'agente non li apre
  correzioni/  risposte_studenti.ods  risposte_scansioni.ods  letture/  anomalie_lettura.txt  quiz_risultati.ods  valutazioni.md   (con nomi)
  statistiche/ statistiche.md  statistiche_{classe,domande,distrattori,indicatori,distribuzione}.csv  report_classe.md   (anonimo)
```

- Il quiz importato ha solo `domande/`, `controlli/`, `consegne/`, `correzioni/`, `statistiche/`.
- `varianti/` contiene solo PDF, sorgenti e chiavi: nessun nome e nessun file che cambia dopo la stampa. `quiz_chiavi.json` va conservato e `genera` non lo sovrascrive: per rigenerare, il docente cancella `varianti/` e `stampa/` (solo se non ha ancora stampato).
- `genera` scrive anche il modello vuoto `correzioni/risposte_studenti.ods`.

| Comando | Scrive in |
|---|---|
| `quiz-domande` | `domande/`, `controlli/` (scaletta, validazione e anteprima PDF) |
| `banca-domande` | `_banca/`, `domande/` |
| `quiz` (`genera`) | `varianti/`, `stampa/`, `correzioni/risposte_studenti.ods` |
| `correggi-quiz` (`leggi`, `rivedi`, `correggi`) | `correzioni/`, `statistiche/` |
| `importa-punteggi` (quiz) | `correzioni/`, `statistiche/` |
| `statistiche`, `report-classe`, `chiudi-prova` | `statistiche/`, `_storico/` |

## 4. Radice

```
radice/
  01_VERIFICA_RETTE/  02_QUIZ_CINEMATICA/  ...      cartelle NN_NOME
  _banca/banca.ods                                  banca delle domande dei quiz
  _storico/storico.csv  storico.ods                 aggiornati da `chiudi-prova`
  _sintesi/                                          sintesi stampabile del flusso (`aiuto`)
  _registro/<CM>/                                    analisi del registro online di una classe-materia (`analisi-registro`): registro.csv  digest.json  testi.json  analisi.ods  insufficienti.ods  gruppi_recupero.json  fonti_recupero.json  nomi.json  (una riga per studente: .gitignore esclude tutto)
```

Nella radice ci sono solo cartelle `NN_NOME` e cartelle che iniziano con `_`. Una prova già esistente, chiamata diversamente, resta com'è finché il docente non chiede `migra`: proponi la numerazione solo per le nuove.

## 5. Privacy

Tre cartelle di ruolo, con lo stesso significato nei due percorsi:

- `consegne/`: input del docente. Privata.
- `correzioni/`: output per studente (schede di feedback, letture, risposte, risultati dei quiz). Privata.
- `statistiche/`: solo dati della classe, nessuna riga per studente. Versionabile.

Il `.gitignore` della cartella esclude `consegne/` e `correzioni/` per intero; `controlli/.gitignore` esclude i fogli per studente del recupero (`*_recupero.ods`); `statistiche/` e `controlli/` non contengono mai nomi. Non copiare nomi in altri file.

### Uso dell'IA a scuola (DM MIM n. 215 del 6 novembre 2026 e Allegato tecnico)

Tutto ciò che l'agente legge, scrive o riceve in chat è un prompt a un sistema di IA. Nel prompt **non entrano mai**: nomi, iniziali, foto, indirizzi, codici fiscali, email; salute, disabilità, BES, DSA, PDP, PEI, famiglia, religione o rendimento di un singolo studente riconoscibile; episodi, date, luoghi o classi che lo rendano riconoscibile. Sono ammessi argomenti, livelli generici, categorie ampie («studenti con difficoltà di lettura»), esempi inventati e documenti già anonimizzati. Un codice (`S01`) non rende anonimi i dati: la tabella codice → studente resta solo al docente, fuori dalla cartella della prova e fuori dal contesto dell'agente.

Per gli scritti usa `cartelle.py controlla-consegne NN_NOME V`. Controlla solo la codifica dei percorsi (anche `S01/1.jpg`), senza leggere le immagini né mostrare i nomi. Prima di aprire un file richiedi conferma di anonimizzazione per gli input destinati al contesto. Se compare un identificativo, anche solo nel percorso, **fermati senza trascriverlo**. Chiedi materiale oscurato e rinominato. Evita elenchi e log di cartelle private.

| Comando | Chi apre l'input | Ammesso nel contesto | Quando fermarsi |
|---|---|---|---|
| Progettazione, `preferenze`, `rivedi-prova`, registro, correttore e compilazione | Docente e agente | Tracce, revisioni e scelte didattiche anonime | Collegamento tra adattamento e persona |
| `correggi` | Docente oscura intestazioni e ogni identificativo, codifica file e cartelle. Agente legge solo dopo conferma | Scansioni oscurate, codici S01, registro e feedback descrittivo | File non codificato, dato visibile o revisione assente |
| `quiz-domande`, `banca-domande`, `quiz` | Agente e script | Domande anonime, anteprima, parametri e chiavi | Presenza di dati di studenti |
| `correggi-quiz` | Solo docente e software locale per immagini, letture, anomalie, fogli nominativi ed esiti individuali | Esito tecnico e statistiche anonime | Manca conferma della revisione delle scansioni |
| `importa-punteggi`, fascicolo | Script locale e docente | Esito tecnico e statistiche anonime | Dati identificativi in input destinati all'agente |
| `analisi-registro` | Docente verifica il CSV anonimo, script lo elabora in locale | Solo codici, argomenti, indicatori e tendenze qualitative necessarie dal digest | CSV non anonimizzato o rischio di riconoscimento |
| `recupero` | Script locale per i file; agente solo per la tabella incollata in chat | Argomenti e simboli, senza nomi né codici; gruppi | Nome o codice in tabella: non trascriverlo |
| `recupero-personalizzato` | Docente e script aprono gli ODS | Gruppi senza codici e fonti didattiche anonime | Collegamento versione-persona |
| `statistiche`, `chiudi-prova`, `report-classe` | Script e agente su risultati anonimi | Solo aggregati necessari | Possibile reidentificazione |
- **Prove adattate**: non dire per quale studente è una versione adattata né perché; dai alla versione un ID neutro e non collegare codice e adattamento.
- **Supervisione umana**: valutare elaborati che valgono per il voto è un uso ad alto rischio (AI Act). L'agente **non assegna punteggi né voti** agli elaborati: dà solo un feedback descrittivo ([correzione §1](feedback_elaborati.md#1-divieto-nessun-punteggio-nessun-voto)). Punteggi e voti li decide il docente e li calcola software deterministico (`importa.py`, `quiz.py`). Non usare la skill per ammissioni, orientamento, comportamento, né per dedurre emozioni o personalità.
- **Strumento**: la skill non rende conforme l'IA che la esegue. Prima di caricare materiali, il docente verifica con il dirigente che lo strumento sia autorizzato dalla scuola (scopo, dichiarazione di conformità del fornitore, nessun addestramento su prompt e risposte, dati nello SEE, cancellazione a fine anno).
