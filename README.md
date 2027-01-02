# verifiche-mat-fis

Skill per assistenti IA (Claude, Codex, OpenCode e compatibili) che aiuta i docenti della scuola secondaria di secondo grado, in particolare del liceo scientifico, a **progettare, scrivere, compilare e correggere** le verifiche di **matematica, fisica e laboratorio di fisica** (classi 1ª–5ª).

La skill non sostituisce il docente: propone, calcola e compone, ma ogni documento nasce da una scaletta o da un registro che il docente approva esplicitamente, e **punteggi e voti degli studenti restano sempre al docente**.

## Obiettivo

Ridurre il tempo di preparazione e correzione senza perdere controllo didattico:

- prove coerenti con il programma svolto, il livello della classe e le difficoltà attese;
- correttori con evidenze osservabili e punteggi secondo l'impegno, già pronti per la correzione;
- calcoli verificati da script, non scritti a mano dal modello;
- feedback utile agli studenti e statistiche oggettive per la classe;
- rispetto della normativa sull'uso dell'IA a scuola (DM MIM n. 215/2026).

## Che cosa produce

| Prodotto | Formato |
|---|---|
| Verifiche scritte di matematica, fisica, laboratorio e prove miste | PDF e sorgente LaTeX, monocromatico, anonimo, pronto da fotocopiare; griglia in calce a scelta (competenze, esame di matematica, fisica o mista, laboratorio) |
| Versioni parallele (A/B), versioni per assenti | PDF e LaTeX |
| Prove adattate (BES/DSA, tempi ridotti) con formulario o mappa | PDF e LaTeX, anche OpenDyslexic |
| Prove di recupero con griglia NR/PR/R e recuperi personalizzati da 90 minuti | PDF e LaTeX |
| Registro delle evidenze (1–50 evidenze, totale libero, indicatori ANA/SVI/ARG/COM, livelli 1/2/3 e accessi) | ODS (`.ods`) |
| Correttore del docente e svolgimento per gli studenti (su richiesta) | PDF e LaTeX |
| Quiz a scelta multipla randomizzati con foglio risposte a cerchi, chiavi e correzione da scansione | PDF, ODS |
| Feedback descrittivo per studente sugli elaborati scansionati, senza punteggi né voti | Schede PDF e fascicolo |
| Statistiche anonime (difficoltà, discriminazione, affidabilità, distrattori), storico e report di classe | Markdown, CSV, ODS |
| Analisi per studente del registro online e file degli insufficienti | ODS |

## Come funziona in breve

1. **Dai un comando** all'assistente in linguaggio naturale, per esempio *«nuova-verifica di fisica per la 4ª, urti e quantità di moto, 90 minuti»*.
2. L'assistente **raccoglie in un turno** i dati mancanti (argomenti svolti, livello della classe, supporti, struttura).
3. Ti mostra la **scaletta**; tu la approvi; l'assistente genera il PDF dopo averne verificato i calcoli con Python.
4. Per il **correttore** costruisce il registro delle evidenze in ODS; tu lo rivedi e lo approvi; poi viene composto il correttore.
5. Tutti i file stanno in una **cartella numerata** `NN_NOME` nella radice che scegli tu, mai dentro la skill. Una cartella per giorno di somministrazione: A/B, ridotte sottoinsieme e varianti del quiz insieme; assenti, adattate, ridotte non sottoinsieme e recuperi in cartelle nuove, agganciate alla prova con `--base NN_ORIGINE/ID`.

Esempi di comandi:

> *«Fammi una verifica di matematica per la 3ª sulle disequazioni, 100 minuti, livello medio.»*
> *«versioni: nuova versione per assenti sugli obiettivi della verifica 01.»*
> *«prepara-registro per la versione A.»*
> *«quiz-domande sulla cinematica per la 1ª, 20 domande, 4 alternative.»*
> *«analisi-registro del file 3A_MAT.»*

## Comandi

Si danno all'assistente (non sono comandi da terminale). Dettagli, input, output e guide in [docs/comandi.md](docs/comandi.md).

| Comando | Scopo | Guida |
|---|---|---|
| `nuova-verifica` | Scaletta da approvare e prova | [generatore.md](verifiche-mat-fis/references/generatore.md) |
| `importa-esercizi` | Da immagini di esercizi a scaletta da approvare e prova | [importa_esercizi.md](verifiche-mat-fis/references/importa_esercizi.md) |
| `versioni` | Versioni parallele (stessa cartella); per assenti, ridotte e adattate (cartelle nuove) | [generatore.md](verifiche-mat-fis/references/generatore.md) |
| `recupero` | Chiede di quali prove e prepara il foglio per le crocette, oppure legge la tua tabella ✓ ✗ ◐ (file o incollata, senza nomi); poi una prova per gruppo, con gli argomenti nel nome del file e nella griglia NR/PR/R | [generatore.md](verifiche-mat-fis/references/generatore.md) |
| `rivedi-prova` | Proposta circoscritta, tempi e dipendenze prima di modificare la traccia | [Revisioni](verifiche-mat-fis/references/generatore.md#4-revisioni) |
| `preferenze` | Mostra, riprendi da una prova o ripristina le scelte selezionate | [Preferenze](verifiche-mat-fis/references/progetto.md#preferenze) |
| `prepara-registro` (alias `correttore`) | Evidenze e registro ODS, scritti dall'agente o costruiti con te in un'intervista in chat (modalità scelta nel brief; non per le versioni A/B, chiede solo ciò che non è già nel materiale approvato) | [Registro](verifiche-mat-fis/references/registro_evidenze.md) · [Intervista](verifiche-mat-fis/references/registro_intervista.md) |
| `genera-correttore` (alias `rigenera-correttore`) | Prima stesura e aggiornamenti. Svolgimento facoltativo | [Composizione](verifiche-mat-fis/references/correttore.md) e [soluzione](verifiche-mat-fis/references/soluzione.md) |
| `stato`, `confronta`, `copertura` | Approvazioni, confronto fra registri, matrice di copertura | [progetto.md](verifiche-mat-fis/references/progetto.md) |
| `verifica-calcoli`, `risultati-correttore` | Script sympy a due vie; numeri e grafici con `\ris{chiave}` | [calcoli.md](verifiche-mat-fis/references/calcoli.md) |
| `cartelle` | Cartelle `NN_NOME`: creazione, elenco, verifica, migrazione | [cartelle.md](verifiche-mat-fis/references/cartelle.md) |
| `compila` | Compilazione LaTeX in locale con controllo del PDF | [latex.md](verifiche-mat-fis/references/latex.md) |
| `quiz-domande` | Intervista, scaletta e `domande.ods` con anteprima | [quiz_domande.md](verifiche-mat-fis/references/quiz_domande.md) |
| `banca-domande` | Banca con difficoltà misurata e composizione di quiz | [quiz_domande.md](verifiche-mat-fis/references/quiz_domande.md#5-banca-delle-domande) |
| `quiz` | Varianti randomizzate, foglio risposte, chiavi | [quiz.md](verifiche-mat-fis/references/quiz.md) |
| `correggi-quiz` | Revisione locale delle scansioni oppure ODS già compilato | [Scansioni](verifiche-mat-fis/references/quiz_scansioni.md) e [esiti](verifiche-mat-fis/references/quiz_esiti.md) |
| `correggi` | Feedback descrittivo per studente, **nessun punteggio né voto** | [feedback_elaborati.md](verifiche-mat-fis/references/feedback_elaborati.md) |
| `importa-punteggi` | Totali, voti e statistiche dai punteggi decisi dal docente | [statistiche.md](verifiche-mat-fis/references/statistiche.md#2-importa-punteggi) |
| `statistiche` | Lettura delle statistiche anonime | [statistiche.md](verifiche-mat-fis/references/statistiche.md) |
| `chiudi-prova`, `report-classe` | Storico e sintesi anonima di classe | [statistiche.md](verifiche-mat-fis/references/statistiche.md#3-chiudi-prova-e-report-classe) |
| `analisi-registro` | Analisi per studente del CSV anonimo del registro online | [analisi_registro.md](verifiche-mat-fis/references/analisi_registro.md) |
| `recupero-personalizzato` | Prove di recupero da 90 minuti per gruppo di argomenti | [analisi_registro.md](verifiche-mat-fis/references/analisi_registro.md#4-recupero-personalizzato) |
| `aiuto` | Comandi pertinenti; sintesi stampabile su richiesta | [SKILL.md](verifiche-mat-fis/SKILL.md) |

## Regole di progetto

- `stato` indica cosa aprire e dove riprendere. Verifica le impronte del TeX e delle figure prima della consegna. Per migrare un progetto esistente controlla la [traccia](verifiche-mat-fis/references/progetto.md#traccia) e riapprova il registro col livello della classe.
- Stima i tempi dal testo completo. Per assenti cambia problemi e decisioni conservando gli obiettivi. Riserva `rette.py --base` alle versioni parallele e alle riduzioni.
- Per i quiz approva l'anteprima del file ODS definitivo. Una modifica richiede nuova anteprima. I risultati di calcolo comuni richiedono `risultati_condivisi` esplicito.

- **Approvazione prima del TeX.** La scaletta approvata precede la prova; il registro approvato precede il correttore. Le prove adattate hanno un'approvazione distinta, dopo la versione di base e le versioni parallele. Le approvazioni sono legate all'impronta del file: se il file cambia, serve una nuova conferma.
- **Evidenze e punteggi.** Da 1 a 50 evidenze per versione, massimi interi positivi, totale libero; i punteggi seguono l'impegno (multipli di 10, raramente di 5). Ogni evidenza ha un indicatore (ANA, SVI, ARG, COM), una sigla di argomento delle schede e un livello (`1`, `1A`, `2`, `2A`, `3`, `3A`); le evidenze su obiettivi minimi (colonna `Minimo`) valgono almeno il 60% del totale; quelle che usano argomenti pregressi hanno anche una sigla prerequisito. Regole in [docs/valutazione.md](docs/valutazione.md).
- **Livello della classe.** Basso, medio o alto: sempre chiesto, mai presunto. Fissa le quote dei livelli cognitivi.
- **Calcoli verificati.** Ogni numero di una traccia, di un correttore o di un quiz viene da uno script Python con controllo a due vie.
- **Prove anonime.** Le prove degli studenti sono monocromatiche, senza soluzioni, versione o titolo; solo i recuperi hanno il titolo «Prova di recupero». Colori e barre dei punteggi stanno solo nel correttore del docente.
- **Nessun punteggio dall'assistente.** L'assistente non assegna né stima punteggi, percentuali, livelli o voti agli elaborati. I voti vengono da software deterministico (`quiz.py`, `importa.py`) a partire da risposte univoche o da punteggi decisi dal docente.

## Privacy e uso dell'IA a scuola

La skill tiene conto del DM MIM n. 215 del 6 novembre 2026 e del relativo Allegato tecnico. In sintesi: nei prompt non vanno dati personali degli studenti; per `correggi` il docente **oscura i nomi** dalle scansioni e usa codici (`S01`); le prove adattate non indicano studente né diagnosi; gli script locali (`quiz.py`, `fascicolo.py`, `importa.py`) lavorano sul tuo computer senza inviare nulla all'esterno. Prima dell'uso verifica con il dirigente scolastico e il DPO che lo strumento IA sia autorizzato dalla scuola. Regole complete in [docs/privacy.md](docs/privacy.md).

## Requisiti

- **Sistema operativo**: il codice è scritto e testato solo su Linux (`bash`, `pdflatex`, `pdfinfo`, `pdftoppm`, `pdfunite`, `pdftotext`, `latexmk`). Su macOS e Windows non è verificato.
- Un assistente compatibile con le skill (Claude, Codex, OpenCode, Antigravity, …).
- **Python 3.10+** con `odfpy` (`openpyxl` solo per leggere i vecchi XLSX), `opencv-python-headless`, `numpy`, `sympy`:
  ```bash
  python3 -m pip install -r verifiche-mat-fis/requirements.txt
  ```
- **LaTeX** (per esempio TeX Live) con `pdflatex` (oppure `xelatex`/`lualatex` per OpenDyslexic) e i pacchetti `exam`, `newpxtext`, `newpxmath`, `siunitx`, `physics`, `tcolorbox`, `tikz`, `pgfplots`; per i quiz anche `qrcode`; per i fascicoli `pdfpages`.

## Installazione

Dalla radice del repository:

```bash
./installa-verifiche-mat-fis.sh
```
Senza argomenti installa o aggiorna la skill in `~/.claude/skills`, `~/.codex/skills`, `~/.config/opencode/skills`, `~/.agents/skills`. Opzioni: `--dest <cartella>`, `install` (solo se la destinazione è vuota), `update` (solo installazioni presenti), `--plugin` (pacchetto plugin e ZIP). In alternativa copia la cartella `verifiche-mat-fis/` nella directory delle skill del tuo assistente. Dettagli in [docs/sviluppo.md](docs/sviluppo.md#5-installazione-e-pacchetto-plugin).

Per preparare i file da caricare nelle chat web, esegui `python3 crea-distribution.py`. Il comando ricrea `distribution/` con una cartella per Claude, ChatGPT e Gemini. Conserva altrove eventuali file personali.

## Struttura del repository

```
README.md  AGENTS.md  CLAUDE.md   panoramica, regole per gli agenti (CLAUDE.md è un collegamento ad AGENTS.md)
docs/                             documentazione di dettaglio
installa-verifiche-mat-fis.sh     installatore
crea-distribution.py              genera distribution/ (file per le chat web di Claude, ChatGPT, Gemini; in .gitignore)
esempio.csv                       tracciato di esempio del CSV del registro online
verifiche-mat-fis/                sorgente unico della skill
  SKILL.md                        ingresso per l'agente: risposte, comandi, vincoli, flussi
  references/                     guide operative, criteri, griglie, schede per materia e anno
  assets/                         template LaTeX, figure, editor del browser per i quiz
  scripts/                        utility Python e test
evals/                            tre valutazioni del comportamento dell'agente
esempi/                           tre prove complete di esempio con dati fittizi
```

## Documentazione di supporto

| Documento | Contenuto |
|---|---|
| [docs/architettura.md](docs/architettura.md) | Livelli della skill, albero dei file, guide, script, template, schema delle cartelle `NN_NOME`, progetto e approvazioni. |
| [docs/comandi.md](docs/comandi.md) | Ogni comando: scopo, domande, passaggi, output, guida di riferimento. |
| [docs/flussi.md](docs/flussi.md) | Percorsi completi (verifica, varianti, recupero, quiz, correzione, registro online, rette parametriche) con i punti di approvazione. |
| [docs/script.md](docs/script.md) | Riferimento degli script e dei moduli di calcolo, opzioni e test. |
| [docs/valutazione.md](docs/valutazione.md) | Evidenze, indicatori, livelli 1/2/3 e accessi, griglie, conversione in voto, quiz. |
| [docs/privacy.md](docs/privacy.md) | Privacy, DM MIM 215/2026, divieto di punteggi dall'assistente. |
| [docs/sviluppo.md](docs/sviluppo.md) | Ambiente, test, esempi, installazione, documentazione da tenere allineata, convenzioni. |
| [esempi/README.md](esempi/README.md) | I tre esempi (fisica 3ª, prova mista 5ª, laboratorio 1ª), come rigenerarli; [limiti noti](esempi/LIMITI.md). |

Le guide operative per l'agente sono in [`verifiche-mat-fis/references/`](verifiche-mat-fis/references); le schede degli argomenti in [`references/schede/`](verifiche-mat-fis/references/schede).

## Esempi

La cartella [`esempi/`](esempi/README.md) contiene tre prove complete con i relativi correttori, generate dagli script reali con dati fittizi: [fisica in 3ª](esempi/radice/01_CINEMATICA_2D) (cinematica bidimensionale), [prova d'esame mista in 5ª](esempi/radice/02_ESAME_MISTA_MAT) (120 minuti, senza scelte) e [laboratorio in 1ª](esempi/radice/03_LABORATORIO_PENDOLO) (pendolo semplice con dati misurati). Non coprono tutti i comandi ([limiti](esempi/LIMITI.md)). Si rigenerano con:

```bash
python3 esempi/genera_esempi.py
```

## Verifiche automatiche

```bash
ls verifiche-mat-fis/scripts/test_*.py | xargs -n1 -P4 python3    # in parallelo; exit 123 se un test fallisce
```

## Manutenzione della documentazione

README, `docs/`, `AGENTS.md`, `CLAUDE.md`, `SKILL.md` ed `esempi/README.md` vanno aggiornati a ogni modifica della struttura della skill (file, comandi, opzioni, schemi, regole). Elenco e criteri in [docs/sviluppo.md §6](docs/sviluppo.md#6-documentazione-da-tenere-allineata).

## Licenza e provenienza

`verifiche-mat-fis/scripts/quiz.py` è adattato da [multiple-choice-randomizer-latex](https://github.com/giulioleuci/multiple-choice-randomizer-latex) (GPL-3.0).
