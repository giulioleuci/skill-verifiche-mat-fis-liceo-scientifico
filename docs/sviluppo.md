# Sviluppo e manutenzione

Per chi modifica la skill. Il sorgente unico è `verifiche-mat-fis/`; tutto il resto (README, `docs/`, `esempi/`, `AGENTS.md`, `CLAUDE.md`) lo descrive o lo illustra.

## 1. Ambiente

```sh
python3 -m pip install -r verifiche-mat-fis/requirements.txt    # odfpy, openpyxl (lettura XLSX), opencv-python-headless, numpy, sympy
```

Per gli esempi servono `pdflatex`, `latexmk`, `pdfinfo` e `pdftotext`. Per compilare i correttori e le prove in locale: `latexmk`, `pdftotext`. Pacchetti LaTeX: `exam`, `newpxtext`, `newpxmath`, `siunitx`, `physics`, `tcolorbox`, `tikz`, `pgfplots`, `qrcode`, `pdfpages`. Il codice è scritto e testato solo su Linux.

## 2. Test

```sh
ls verifiche-mat-fis/scripts/test_*.py | xargs -n1 -P4 python3    # in parallelo; exit 123 se un test fallisce
```
Cosa verifica ciascuno: [script.md §Test](script.md#test). I test usano studenti fittizi.

Il comportamento dell'agente si prova a mano con gli scenari di [`evals/`](../evals/README.md), su Haiku, Sonnet e Opus.

## 3. Editor `rivedi`

Dopo ogni modifica a `assets/rivedi/rivedi.ts` ricompila e versiona anche il `.js`:
```sh
npx -p typescript tsc -p verifiche-mat-fis/assets/rivedi
```
A runtime l'editor non ha dipendenze.

## 4. Esempi

`esempi/` contiene solo tre prove: fisica in 3ª (cinematica bidimensionale), prova d'esame mista in 5ª (120 minuti, un esercizio con quattro punti e tre a domanda singola, senza scelte) e laboratorio di fisica in 1ª (pendolo semplice con dati misurati). Non copre tutti i comandi: i limiti sono in `esempi/LIMITI.md`. Dopo una modifica a `verifiche-mat-fis/`:

1. **Template, preambolo LaTeX, schemi** (registro, `progetto.json`, `soluzione_<V>.json`) **o regole di valutazione**: aggiorna i sorgenti interessati in `esempi/sorgenti/` (scaletta, corpo della prova, evidenze, soluzione, script dei calcoli).
2. Esegui `python3 esempi/genera_esempi.py` (anche una cartella sola: `genera_esempi.py 02`; termina con `cartelle.py verifica`) e fai commit anche dei file rigenerati in `esempi/radice/`; controlla a vista almeno un PDF per esempio.
3. Un cambio che rende un esempio non più generabile (comando o opzione rimossi o rinominati) si corregge nello stesso commit.
4. Solo dati fittizi: nessun nome reale di studenti.

La struttura di `esempi/` è in [architettura.md §8](architettura.md#8-esempi-esempi). I limiti noti sono in `esempi/LIMITI.md`.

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
| `AGENTS.md` e `CLAUDE.md` | Generalità, obiettivo, struttura e convenzioni per gli agenti; `CLAUDE.md` è un collegamento simbolico ad `AGENTS.md`. |
| `verifiche-mat-fis/SKILL.md` | Tabella dei comandi e vincoli comuni per l'agente. |
| `esempi/README.md` | Descrizione dei tre esempi e come rigenerarli. |

Si considera «modifica della struttura»: file o cartelle aggiunti, rinominati o rimossi; nuovi comandi, sottocomandi, opzioni o formati; cambi allo schema delle cartelle `NN_NOME`, a `progetto.json`, al registro o alle chiavi dei quiz; nuove regole di valutazione o di privacy.

## 7. Convenzioni

- **Lingua**: documentazione, messaggi di commit, guide e interazioni con i docenti in italiano, chiari, diretti, senza riempitivi.
- **Commit**: forma imperativa breve in italiano (`Aggiungi supporto a …`, `Correggi validazione …`).
- **Python**: PEP 8, 4 spazi, `snake_case`, commenti essenziali, dipendenze minime (standard library e `odfpy`).
- **LaTeX**: segui i template in `assets/`; prove studenti anonime e monocromatiche; colori e barre dei punteggi solo nel correttore del docente; ✓ verde e ✗ rosso solo nella scheda dello studente.
- **Calcoli**: ogni passaggio numerico o algebrico è convalidato con uno script Python prima di entrare in tracce o correttori.
- **Valutazione**: nessun punteggio né voto dall'agente; i totali vengono da software deterministico.
- **Privacy**: mai versionare dati sensibili né nomi reali di studenti; i test usano studenti fittizi.

### Stile dei riferimenti e delle risposte

Ispirato a `caveman` (JuliusBrussee) e `i-have-adhd` (ayghri), riscritto per questa skill.

- **Risposte dell'agente.** Il blocco «Risposte» di `SKILL.md` fissa forma e limiti dei messaggi al docente. Cambia lì, non nei singoli riferimenti. Ciò che si salva (prove, correttori, schede per gli studenti, commit) resta in italiano pieno.
- **Riferimenti.** Imperativo, un'istruzione per frase, il verbo resta («Chiedi», «Mai»). Mai «tu» né «l'agente»: il soggetto è implicito. Una regola sta in `regole.md` (ID `REGOLA-…`) e altrove si richiama per ID o link. Un solo esempio per formato. Tabella al posto di un paragrafo con più regole.
- **Struttura.** I file procedurali hanno una riga iniziale che dice quando usarli e sezioni `## N. Titolo` numerate; i file di consultazione (criteri, griglie, schede, regole) hanno titoli non numerati. Rinominare un titolo cambia l'ancora: correggi i link e lancia `riferimenti.py verifica`. Ogni riferimento `.md` ha un link diretto in `SKILL.md`; sopra le 100 righe ha un paragrafo «Indice.» con le sue sezioni (lo controlla `test_riferimenti.py`).
- **Lessico.** Un termine per concetto, come in `glossario.md`; apostrofo dritto `'`, virgolette «».
- **Taglio sicuro.** Dopo ogni riscrittura: `riferimenti.py confronta FILE` (nulla di ciò che manca va perso per caso), `riferimenti.py verifica`, `glossario.py` e i test. Togliere gli articoli vale solo il 3–5% di token: i risparmi veri vengono dalle ripetizioni fra file.

## 8. Licenza e provenienza

`scripts/quiz.py` è adattato da [multiple-choice-randomizer-latex](https://github.com/giulioleuci/multiple-choice-randomizer-latex) (GPL-3.0).
