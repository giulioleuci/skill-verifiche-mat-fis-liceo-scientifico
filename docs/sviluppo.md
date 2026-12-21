# Sviluppo e manutenzione

Per chi modifica la skill. Il sorgente unico è `verifiche-mat-fis/`; tutto il resto (README, `docs/`, `esempi/`, `AGENTS.md`, `CLAUDE.md`) lo descrive o lo illustra.

## 1. Ambiente

```sh
python3 -m pip install -r verifiche-mat-fis/requirements.txt    # pyyaml, odfpy, openpyxl (lettura XLSX), opencv-python-headless, numpy, sympy
```

Per gli esempi servono anche `Pillow`, `pdflatex`, `pdftoppm`, `pdfinfo`; `soffice` è facoltativo, Inkscape serve per l'illustrazione vettoriale dell'esempio di fisica. Per compilare i correttori e le prove in locale: `latexmk`, `pdftotext`. Pacchetti LaTeX: `exam`, `newpxtext`, `newpxmath`, `siunitx`, `physics`, `tcolorbox`, `tikz`, `pgfplots`, `qrcode`, `pdfpages`. Il codice è scritto e testato solo su Linux.

## 2. Test

```sh
python3 verifiche-mat-fis/scripts/test_progetto.py
python3 verifiche-mat-fis/scripts/test_livelli.py
python3 verifiche-mat-fis/scripts/test_quiz.py
python3 verifiche-mat-fis/scripts/test_correzione.py
python3 verifiche-mat-fis/scripts/test_statistiche.py
python3 verifiche-mat-fis/scripts/test_registro_online.py
python3 verifiche-mat-fis/scripts/test_calcoli.py
python3 verifiche-mat-fis/scripts/test_tabelle.py
python3 verifiche-mat-fis/scripts/test_glossario.py
python3 verifiche-mat-fis/scripts/test_regole.py
python3 verifiche-mat-fis/scripts/test_schede.py
python3 verifiche-mat-fis/scripts/test_brief.py
python3 verifiche-mat-fis/scripts/test_scaletta.py
python3 verifiche-mat-fis/scripts/test_regole_didattiche.py
python3 verifiche-mat-fis/scripts/test_prova_lint.py
python3 verifiche-mat-fis/scripts/test_tempi.py
python3 verifiche-mat-fis/scripts/test_storico_dati.py
python3 verifiche-mat-fis/scripts/test_privacy.py
python3 verifiche-mat-fis/scripts/test_recupero.py
python3 verifiche-mat-fis/scripts/test_correttore.py
python3 verifiche-mat-fis/scripts/test_riferimenti.py
```
Cosa verifica ciascuno: [script.md §Test](script.md#test). I test usano alunni fittizi.

## 3. Editor `rivedi`

Dopo ogni modifica a `assets/rivedi/rivedi.ts` ricompila e versiona anche il `.js`:
```sh
npx -p typescript tsc -p verifiche-mat-fis/assets/rivedi
```
A runtime l'editor non ha dipendenze.

## 4. Esempi

`esempi/` deve coprire tutte le operazioni della skill, comprese quelle del docente (modifiche del registro, approvazioni, note) e le scansioni simulate degli alunni. Ogni modifica a `verifiche-mat-fis/` richiede, **nello stesso commit**:

1. **Nuovo comando, opzione o formato** (SKILL.md, script, template): aggiungi o estendi un esempio, con sorgenti, file generati e riga nelle tabelle di `esempi/README.md`. `genera_esempi.py` fallisce se un comando della tabella di `SKILL.md` non compare nel README degli esempi.
2. **Modifica di template, preambolo LaTeX, schemi** (registro, `progetto.json`, `correzioni.json`, chiavi quiz) **o regole di valutazione**: aggiorna i sorgenti degli esempi interessati (prove, correttori, evidenze, dati in `esempi/generatori/elaborati.py`).
3. Esegui `python3 esempi/genera_esempi.py` (esegue anche `cartelle.py verifica` su ogni cartella) e fai commit anche dei file rigenerati; controlla a vista almeno un PDF e una scheda per le parti toccate.
4. Rimozione o rinomina di un comando: elimina o rinomina l'esempio e la riga del README.
5. Solo dati fittizi: nessun nome reale di alunni.

La struttura di `esempi/` è in [architettura.md §8](architettura.md#8-esempi-esempi). I limiti noti (requisiti per OpenDyslexic, scansioni simulate) sono in `esempi/LIMITI.md`.

## 5. Installazione e pacchetto plugin

```sh
./installa-verifiche-mat-fis.sh                     # installa o aggiorna in ~/.claude/skills, ~/.codex/skills, ~/.config/opencode/skills, ~/.agents/skills
./installa-verifiche-mat-fis.sh install|update      # solo se la destinazione è vuota | solo installazioni già presenti
./installa-verifiche-mat-fis.sh --dest CARTELLA     # destinazione personalizzata (ripetibile)
./installa-verifiche-mat-fis.sh --plugin            # genera plugin-verifiche-mat-fis/ e plugin-verifiche-mat-fis.zip
```
L'aggiornamento sostituisce l'intero contenuto della skill. Per il plugin e il relativo ZIP usa solo `--plugin`. Le cache `__pycache__`, `*.pyc` e `*.pyo` sono escluse.

Per i caricamenti web esegui `python3 crea-distribution.py` dalla radice. Il comando ricrea `distribution/` per Claude, ChatGPT e Gemini. Sposta prima eventuali file personali fuori da quella cartella. Versiona lo script e lascia fuori da Git gli archivi generati. Se aggiungi o rinomini guide, aggiorna `GRUPPI` per includerle anche nella conoscenza del GPT personalizzato.

## 6. Documentazione da tenere allineata

Questi file descrivono la struttura della skill e **vanno aggiornati a ogni modifica della struttura**:

| File | Che cosa deve riflettere |
|---|---|
| `README.md` | Obiettivo, comandi, requisiti, installazione, indice dei file di supporto. |
| `docs/architettura.md` | Albero dei file, guide, script, template, schema delle cartelle, progetto e approvazioni. |
| `docs/comandi.md` | Elenco e comportamento di ogni comando. |
| `docs/script.md` | Sottocomandi e opzioni degli script, moduli, test. |
| `docs/flussi.md` | Sequenze di lavoro e punti di approvazione. |
| `docs/valutazione.md` | Evidenze, indicatori, livelli, griglie, conversione in voto. |
| `docs/privacy.md` | Regole di privacy e divieto di punteggi dall'assistente. |
| `AGENTS.md` e `CLAUDE.md` | Generalità, obiettivo, struttura e convenzioni per gli agenti; i due file sono identici nel contenuto. |
| `verifiche-mat-fis/SKILL.md` | Tabella dei comandi e vincoli comuni per l'agente. |
| `esempi/README.md` | Mappa comando → esempio e opzione → esempio. |

Si considera «modifica della struttura»: file o cartelle aggiunti, rinominati o rimossi; nuovi comandi, sottocomandi, opzioni o formati; cambi allo schema delle cartelle `NN_NOME`, a `progetto.json`, al registro o alle chiavi dei quiz; nuove regole di valutazione o di privacy.

## 7. Convenzioni

- **Lingua**: documentazione, messaggi di commit, guide e interazioni con i docenti in italiano, chiari, diretti, senza riempitivi.
- **Commit**: forma imperativa breve in italiano (`Aggiungi supporto a …`, `Correggi validazione …`).
- **Python**: PEP 8, 4 spazi, `snake_case`, commenti essenziali, dipendenze minime (standard library e `odfpy`).
- **LaTeX**: segui i template in `assets/`; prove studenti anonime e monocromatiche; colori e barre dei punteggi solo nel correttore del docente; ✓ verde e ✗ rosso solo nella scheda dell'alunno.
- **Calcoli**: ogni passaggio numerico o algebrico è convalidato con uno script Python prima di entrare in tracce o correttori.
- **Valutazione**: nessun punteggio né voto dall'agente; i totali vengono da software deterministico.
- **Privacy**: mai versionare dati sensibili né nomi reali di studenti; i test usano alunni fittizi.

## 8. Licenza e provenienza

`scripts/quiz.py` è adattato da [multiple-choice-randomizer-latex](https://github.com/giulioleuci/multiple-choice-randomizer-latex) (GPL-3.0).
