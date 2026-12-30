# Architettura della skill

Questo documento descrive come è fatta la skill `verifiche-mat-fis`: che cosa contiene ogni cartella, come l'agente la legge, dove scrive i file di lavoro e come tiene traccia di versioni e approvazioni. Per l'uso dei comandi vedi [comandi.md](comandi.md); per gli script [script.md](script.md).

## 1. Livelli della skill

La skill è organizzata a livelli. L'agente carica solo quello che serve alla fase corrente, per ridurre le letture e i dati nel contesto.

| Livello | Dove | Ruolo |
|---|---|---|
| Ingresso | `verifiche-mat-fis/SKILL.md` | Descrizione per l'agente, forma delle risposte al docente, tabella comando → prima lettura, vincoli comuni (cartelle, approvazioni, evidenze, calcoli, figure, privacy, valutazione, consegna). |
| Guide operative | `verifiche-mat-fis/references/*.md` | Procedure per fase: generazione, correttore, quiz, correzione, statistiche, registro online, calcoli, LaTeX, figure, supporti, progetto, cartelle. Si aprono solo le sezioni del comando in corso. |
| Criteri e schede | `references/criteri_disciplinari.md`, `references/griglia_valutazione.md`, `references/schede/` (un `.md` per materia e classe, unica fonte) | Contenuto disciplinare: indicatori, livelli, difficoltà del calcolo, griglie, argomenti per materia e anno. |
| Script | `verifiche-mat-fis/scripts/` | Utility Python deterministiche: registro, correttore, compilazione, quiz, statistiche, calcoli, cartelle, progetto. Nessuna valutazione di elaborati. |
| Template | `verifiche-mat-fis/assets/` | Modelli LaTeX canonici, frammenti di figure, editor del browser per i quiz. |
| Valutazioni | `evals/` | Tre scenari sul comportamento dell'agente, da eseguire a mano. Non fanno parte della skill installata. |
| Esempi | `esempi/` | Tre prove complete con dati fittizi, rigenerate dagli script reali. Non fanno parte della skill installata. |

Le guide, gli script e i template si rimandano a vicenda con link relativi. Ogni informazione ha una sola sede: lo schema dei percorsi è solo in [cartelle.md](../verifiche-mat-fis/references/cartelle.md), le regole del registro solo in [registro_evidenze.md](../verifiche-mat-fis/references/registro_evidenze.md), la privacy solo in cartelle.md §5.

## 2. Albero del repository

```
README.md  AGENTS.md  CLAUDE.md             documentazione di progetto (vedi sviluppo.md §6)
docs/                                       questa documentazione di dettaglio
installa-verifiche-mat-fis.sh               installatore della skill e del pacchetto plugin
crea-distribution.py                        distribuzioni web per Claude, ChatGPT e Gemini
esempio.csv                                 esempio del CSV di un registro online (dati fittizi)
verifiche-mat-fis/                          sorgente unico della skill
  SKILL.md
  requirements.txt                          odfpy, openpyxl, opencv-python-headless, numpy, sympy
  references/                               guide operative (sezione 3)
    schede/                                 argomenti per materia e anno: matematica_classe1-5.md, fisica_classe1-5.md, laboratorio_classe1-5.md
  assets/                                   template e frammenti (sezione 5)
  scripts/                                  utility Python e test (sezione 4)
evals/                                       valutazioni del comportamento dell'agente
esempi/                                     flussi di esempio (sezione 7)
```

## 3. Guide operative (`references/`)

| File | Contenuto |
|---|---|
| `generatore.md` | Contesto e parametri, scaletta, generazione, revisioni, versioni parallele e per assenti, recupero, prove adattate, flusso parametrico sulle rette, sintesi stampabile. |
| `registro_evidenze.md`, `punteggi_esempi.md`, `registro_descrittori.md`, `soluzione.md`, `correttore.md` | Evidenze e ODS, passaggi strutturati, composizione e consegna. |
| `criteri_disciplinari.md` | Confini degli indicatori, criteri comuni per classi 1–5, livelli cognitivi 1/2/3 e accesso A, pesi orientativi, difficoltà del calcolo per anno, fisica, laboratorio. |
| `griglia_valutazione.md` | Griglia ordinaria ANA/SVI/ARG/COM con cinque livelli e, solo su richiesta, griglie d'esame di matematica, fisica e prova mista. |
| `schede/` | Quindici schede (matematica, fisica, laboratorio di fisica; classi 1–5): argomenti predefiniti per materia e anno, con sigla stabile, Minimo e programma (contenuti), in un'unica tabella. L'elenco è una proposta, non attesta il programma svolto. |
| `supporti_prova.md`, `supporti_fisica.md`, `supporti_inserimento.md` | Costanti, formule, formulari e mappe ammessi nelle prove; proposta numerata e conferma esplicita. |
| `progetto.md` | `progetto.json`, versioni, approvazioni a impronta, stato, confronto fra registri, matrice di copertura. |
| `cartelle.md` | Schema unico dei percorsi `NN_NOME`, radice, tabelle comando → cartella, privacy e uso dell'IA a scuola. |
| `calcoli.md` | Flusso `calcoli/` → `risultati.json` → `\ris{chiave}`, moduli di calcolo e regole. |
| `figure.md` | Grafici e figure per prove e correttori: TikZ, PGFPlots, Inkscape, Matplotlib, schemi di meccanica. |
| `brief.json` | Parametri e default del brief; `brief.py genera` ne stampa la tabella delle decisioni. |
| `regole.md` | Fonte unica di valori (blocco JSON) e regole con ID `REGOLA-<AREA>-NN`, modificata a mano. |
| `glossario.md` | Termini canonici e sinonimi vietati; `glossario.py` li controlla. |
| `latex.md` | Regole comuni e compilazione. |
| `quiz.md`, `quiz_scansioni.md`, `quiz_esiti.md` | Preparazione e stampa, revisione locale, correzione e statistiche. |
| `quiz_domande.md` | Intervista, scaletta, scrittura di `domande.ods`, banca delle domande. |
| `feedback_elaborati.md` | Feedback qualitativo su elaborati scansionati, scheda dello studente, fascicolo. Nessun punteggio. |
| `statistiche.md` | Statistiche comuni, importazione dei punteggi del docente, storico, report di classe. |
| `analisi_registro.md` | Analisi per studente del CSV di un registro online e recuperi personalizzati di 90 minuti. |

## 4. Script (`scripts/`)

Gli script prendono sempre la cartella `NN_NOME` (e l'ID versione) e ricavano i percorsi da `cartelle.py`: non accettano percorsi liberi. Riferimento completo dei comandi in [script.md](script.md).

| Gruppo | File |
|---|---|
| Percorsi e progetto | `cartelle.py`, `progetto.py` |
| Registro e correttore | `registro_evidenze.py`, `correttore.py`, `compila.py`, `rette.py` |
| Calcoli | `calcoli.py`, `calc_risultati.py`, `calc_mat.py`, `calc_fis.py`, `calc_lab.py`, `calc_varianti.py` |
| Quiz | `quiz.py`, `omr.py`, `domande_foglio.py`, `banca.py` |
| Correzione e statistiche | `conversione_voto.py`, `fascicolo.py`, `importa.py`, `statistiche.py`, `grafici.py` |
| Registro online | `registro_online.py` |
| Test | `test_*.py` |

## 5. Template (`assets/`)

| File | Uso |
|---|---|
| `modello_verifica.tex` | Prova per lo studente: monocromatica, senza soluzioni, versione o titolo. Macro `\titolorecupero` (solo recuperi, obbligatoria), `\supportiprova`, `\grigliacompetenze` (ANA/SVI/ARG/COM), `\grigliaesamematematica` (ANA/IND/SVI/ARG), `\grigliaesamefisica` (ANA/SVI/DAT/ARG), `\grigliaesamemista` (ANA/SVI/DAT/ARG con rappresentazione dei dati), `\griglialaboratorio` (DOC/ANL/RAP/ARG/COM), tutte su `\grigliaindicatori`, `\grigliarecupero` e `\linearecupero`, `\um`. |
| `correttore_template.tex` | Correttore del docente: a colori per indicatore, riquadri delle evidenze, riepiloghi per esercizio, indicatore e argomento, pagina finale dei risultati attesi, macro `\evidenza`, `\livelli`, `\tabpunti`, `\tabpuntiesame`. |
| `svolgimento_studenti_template.tex` | Risoluzione per gli studenti, solo su richiesta esplicita, senza note docente né metadati valutativi. |
| `scheda_alunno_template.tex` | Scheda di feedback di una pagina A4, senza punteggi né voti (✓ verde e ✗ rosso ammessi solo qui). |
| `quiz_template.tex` | Foglio del quiz anonimo con intestazione dei punteggi e foglio risposte a cerchi con QR e quadrati di riferimento. |
| `figure/piano_carrucola.tex` | Frammento TikZ riutilizzabile: piano inclinato scabro con molla, carrucola e massetta. |
| `rivedi/` | Editor nel browser per la revisione delle letture dei quiz: `rivedi.html`, `rivedi.ts`, `rivedi.js` compilato, `tsconfig.json`. Nessuna dipendenza a runtime. |

## 6. Cartelle di lavoro del docente

I materiali del docente non stanno mai dentro la skill. Il docente indica una **radice** (default: cartella corrente) e la skill crea al suo interno una cartella numerata `NN_NOME` per ogni prova o quiz (`01_VERIFICA_RETTE`, `02_QUIZ_CINEMATICA`). La numerazione è progressiva e unica per tutti i tipi: il numero successivo è il massimo esistente più uno, senza riusare i buchi né rinumerare.

```
radice/
  01_VERIFICA_RETTE/  02_QUIZ_CINEMATICA/  ...      cartelle NN_NOME
  _banca/banca.ods                                  banca delle domande dei quiz
  _storico/storico.csv  storico.ods                 aggiornati da chiudi-prova
  _sintesi/                                          sintesi stampabile del flusso (aiuto)
  _registro/<CM>/                                    analisi del registro online di una classe-materia
```

Nella radice ci sono solo cartelle `NN_NOME` e cartelle che iniziano con `_`. `cartelle.py verifica NN_NOME` controlla lo schema (exit 1 se ci sono difformità) e va lanciato alla fine di ogni flusso. `cartelle.py migra` porta una cartella del vecchio layout a quello attuale.

### Percorso delle prove (`tipo: prova`)

Una cartella per giorno di somministrazione e per tipo (assenti, adattate, ridotte non sottoinsieme e recuperi in cartelle a parte). Copre verifiche, versioni, assenti, adattate, recuperi, laboratorio e griglie d'esame. Ogni file porta il suffisso `_<V>` dell'ID versione.

| Cartella | Contenuto | Privacy |
|---|---|---|
| `scalette/` | `scaletta_<V>.md` | locale |
| `prove/` | `prova_<V>.tex` e `.pdf` | consegnabile |
| `registri/` | `registro_<V>.ods`, `evidenze_<V>.json`, `derivazioni_<V>.json`, `copertura_<V>.json` | locale |
| `correttori/` | `soluzione_<V>.json`, `correttore_<V>.tex/.pdf`, `svolgimento_<V>.tex/.pdf` | locale |
| `calcoli/` | `verifica_calcoli.py`, `esito.txt`, `risultati.json`, `figure/` | locale |
| `controlli/` | `check_<V>.txt`, `lint_<V>.txt`, `ricette_<V>.txt`, `confronta_<V1>_<V2>.txt`, `stato.txt`, `testo_<V>.txt`, `chiusura.txt` | senza nomi |
| `consegne/<V>/` | scansioni degli elaborati con codici (`S01.pdf`), `punteggi.ods` del docente | **privata** |
| `correzioni/<V>/` | `correzioni.json`, `feedback.json`, `schede/`, `fascicolo/`, `note_correzione.md`, `punteggi_anonimi.csv`, `prerequisiti_alunni.csv` | **privata** |
| `statistiche/<V>/` | `statistiche.md`, `statistiche_<tabella>.csv`, `report_classe.md` | anonima |

### Percorso dei quiz (`tipo: quiz`)

Un solo quiz per cartella.

| Cartella | Contenuto | Privacy |
|---|---|---|
| `domande/` | `domande.ods`, `domande_<tema>.json` | locale |
| `varianti/` | `quiz_<COD>.tex/.pdf`, `quiz_<COD>_A3.pdf`, `quiz_chiavi.json/.ods` | anonima |
| `stampa/` | `quiz_stampa.pdf` (tutte le varianti in un file) | anonima |
| `controlli/` | `scaletta_domande.md`, `controllo_domande.txt`, `anteprima_domande.pdf`, `chiusura.txt` | senza nomi |
| `consegne/` | fogli risposte scansionati | **privata** |
| `correzioni/` | `risposte_studenti.ods`, `risposte_scansioni.ods`, `letture/`, `anomalie_lettura.txt`, `quiz_risultati.ods`, `valutazioni.md` | **privata** |
| `statistiche/` | `statistiche.md`, `statistiche_{classe,domande,distrattori,indicatori,distribuzione}.csv`, `report_classe.md` | anonima |

Le cartelle importate (`cartelle.py nuova NOME --tipo prova|quiz --importata`) contengono solo i punteggi anonimi del docente: `registri/`, `controlli/`, `consegne/`, `correzioni/`, `statistiche/` (prove) oppure `domande/`, `controlli/`, `consegne/`, `correzioni/`, `statistiche/` (quiz).

Il `.gitignore` di ogni cartella `NN_NOME` esclude `consegne/` e `correzioni/`; `controlli/.gitignore` esclude i fogli per studente del recupero. La cartella `_registro/<CM>/` ha un `.gitignore` che esclude tutto.

## 7. Progetto, versioni e approvazioni

`progetto.json` è nella radice di ogni cartella `NN_NOME` e contiene metadati e preferenze; accanto, `approvazioni.json` registra le approvazioni (revisione, data, esito, conferma o delega) e `controlli/brief.ods` le decisioni del brief ([brief.json](../verifiche-mat-fis/references/brief.json)). Le impronte delle tracce usano percorsi relativi allo schema.

- **Versioni**: ID in maiuscole, cifre e underscore. `A`, `B` (parallela), `ASS` (assenti), `REC<n>_<ARGOMENTI>` (recupero), `A_TEMPO` per la ridotta e `<base>_ADATTATA`, eventualmente numerata, per le adattate. Si registrano con `progetto.py versione NN_NOME V --durata MIN --font FONT [--base V0]`. Le derivate indicano la versione di base da cui provengono.
- `finalita` distingue i recuperi. `tracce` conserva le impronte di TeX e figure per versione. Per i quiz `anteprima` conserva impronte del foglio e del PDF e consenso. In `preferenze`, `diciture` e `locali` separano rinomine e nuove coppie. Vedi [progetto](../verifiche-mat-fis/references/progetto.md).
- **Approvazioni**: `progetto.py approva NN_NOME V scaletta|registro --conferma TESTO [--classe medio]` salva in `approvazioni.json` l'impronta SHA-256 del file approvato, con contesto, versione di base, data ed esito. L'agente lo esegue solo dopo la conferma esplicita del docente sulla revisione precisa mostrata; con `--delega TESTO` solo se il docente ha delegato quella singola approvazione. `progetto.py stato` restituisce per versione fase, documento da approvare, decisioni pendenti del brief e comando successivo.
- **Stato** (`progetto.py stato`), distinto per scaletta e registro: `mancante`, `da revisionare` (nessuna approvazione, oppure file o contesto cambiati), `approvato`, `da riallineare` (derivata approvata rispetto a una versione di base cambiato dopo).
- **Ordine delle approvazioni**: scaletta → TeX della prova → registro → TeX del correttore. Versione di base e versioni parallele prima delle adattate, che richiedono un'approvazione distinta.
- **Confronto e copertura**: `confronta` mette a confronto due registri per ID evidenza; `copertura` controlla la matrice punti → evidenze → passaggi dello svolgimento. Non certificano l'equivalenza didattica. Vedi [progetto.md](../verifiche-mat-fis/references/progetto.md).

## 8. Esempi (`esempi/`)

`esempi/sorgenti/NN_NOME/` contiene i testi scritti a mano di tre prove (scaletta, corpo della prova, evidenze, soluzione, script dei calcoli); `esempi/genera_esempi.py` li passa agli script reali (`cartelle.py`, `progetto.py`, `calcoli.py`, `registro_evidenze.py`, `compila.py`) e riscrive `esempi/radice/` con `01_CINEMATICA_2D`, `02_ESAME_MISTA_MAT` e `03_LABORATORIO_PENDOLO`. `esempi/README.md` descrive le cartelle; `esempi/LIMITI.md` elenca i limiti noti. Dettagli in [sviluppo.md](sviluppo.md).
