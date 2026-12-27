# Registro costruito con il docente: piano di implementazione

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `prepara-registro` offre due modalità: `autonomia` (flusso attuale) o `intervista` (registro costruito in chat con il docente, ODS scritto solo a intervista conclusa).

**Architecture:** parametro `modalita_registro` nel brief (`da_chiedere`); tre riferimenti nuovi letti solo in modalità `intervista`: `intervista_giri.md` (metodo dei giri, ispirato a `grilling`/`grill-me` di Pocock), `intervista_dialogo.md` (stile del dialogo, ispirato a `brainstorming` di superpowers, `domain-modeling` e `wait-what` di Pocock) e `registro_intervista.md` (flusso specifico del registro); rinvio da `registro_evidenze.md` §1. Nessuna modifica a `registro_evidenze.py`, `check`, `write`, approvazioni.

**Tech Stack:** Markdown, JSON, Python (`brief.py`, `tabelle.py`, test a script).

**Spec:** `docs/superpowers/specs/2026-12-27-registro-intervista-design.md`

## Global Constraints

- Lingua italiana; commit in italiano, forma imperativa breve, con la riga `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- Un solo commit finale (Task 4): `AGENTS.md` raccomanda file, docs ed esempi nello stesso commit della modifica strutturale.
- Ogni file di riferimento sotto 4.000 token (`riferimenti.py verifica`); termini canonici del glossario (`glossario.py`): niente «problema, quesito, item, richiesta, derivata, standard».
- Le idee di Pocock e superpowers sono **rielaborate in italiano e adattate al docente**, non copiate né tradotte alla lettera; ogni file ispirato ha in testa una riga «Ispirato a …» con skill e autore. Fuori contesto restano codice, tracker, ADR, glossario del progetto, specifiche, piani, compagno visivo.
- Il registro ODS si scrive solo a intervista conclusa e con conferma del docente; nessun file in `NN_NOME` prima.
- Resta valido: nessun punteggio né voto dall'agente; approvazione registro con `--conferma` o `--delega`.
- Modifica solo sotto `verifiche-mat-fis/`, `docs/`, `esempi/`, `README.md`, `AGENTS.md` (`CLAUDE.md` è un collegamento simbolico).

## Review Focus

- Brief già esistente senza la riga `modalita_registro`: `brief imposta` non deve perdere il valore in silenzio (Task 1).
- Valore diverso da `autonomia|intervista`: errore chiaro (Task 1, già coperto da `_controlla`).
- Docente che dice «vai tu» a metà intervista: il testo deve dire di completare dallo stato concordato, senza ricominciare (Task 3).
- Docente che scrive «non ho capito» a una domanda: l'agente riformula con più contesto e frasi semplici, senza cambiare la domanda (Task 2).
- Modalità `autonomia` dopo la modifica: stessi comandi e stessi file di prima, esempi rigenerati identici salvo il brief (Task 5).
- Riferimento troppo lungo o link rotti: `riferimenti.py verifica` e `indice.md` aggiornato (Task 3).

---

### Task 1: Parametro `modalita_registro` nel brief

**Files:**
- Modify: `verifiche-mat-fis/references/brief.json`
- Modify: `verifiche-mat-fis/scripts/brief.py` (`imposta`)
- Modify: `esempi/genera_esempi.py` (funzione `brief`)
- Test: `verifiche-mat-fis/scripts/test_brief.py`

**Interfaces:**
- Produces: parametro `{"id": "modalita_registro", "domanda": "Il registro delle evidenze lo scrivo io o lo costruiamo insieme con un'intervista?", "tipo": "scelta", "valori": ["autonomia", "intervista"], "default": null, "stato": "da_chiedere"}`, dopo `prove_adattate`. `brief.imposta(c, coppie)` aggiunge in coda al foglio la riga di un parametro valido assente dal `brief.ods` già esistente.

- [ ] **Step 1: Scrivi i test che falliscono in `test_brief.py`**
  - Dopo il blocco `d = brief.definizione()`: `assert` che il parametro `modalita_registro` esista con `stato == "da_chiedere"` e `valori == ["autonomia", "intervista"]`.
  - Nel blocco `tempfile`, dopo `brief.nuova(c)`: toglie la riga `modalita_registro` dal foglio (apri con `tabelle.apri(brief._percorso(c))`, ricrea il foglio senza quella riga, salva), poi `brief.imposta(c, {"modalita_registro": "intervista"})` e `assert brief.valori(c)["modalita_registro"] == "intervista"`; infine ripristina lo stato con una nuova cartella o continua il test con quel brief (il resto del test usa `brief.imposta` e `verifica`, che devono continuare a passare).
  - `brief.imposta(c, {"modalita_registro": "altro"})` solleva `ValueError`.
- [ ] **Step 2: Esegui `python3 verifiche-mat-fis/scripts/test_brief.py`**. Atteso: FAIL (parametro inesistente).
- [ ] **Step 3: Aggiungi il parametro in `brief.json`** con i valori sopra, subito dopo `prove_adattate`.
- [ ] **Step 4: In `brief.imposta`**, per ogni id di `nuovi` non trovato fra le righe del foglio, fai `ws.append([x["id"], x["domanda"], x["tipo"], ", ".join(x.get("valori", [])), x["default"], x["stato"], valore])` con lo stesso ordine di colonne di `nuova`; riusa la costruzione della riga di `nuova` in una piccola funzione `_riga(x, valore=None)` per evitare duplicati.
- [ ] **Step 5: In `esempi/genera_esempi.py`**, nella funzione `brief(c, **valori)` aggiungi `modalita_registro="autonomia"` fra i valori impostati (come `prove_adattate="no"`).
- [ ] **Step 6: Esegui `python3 verifiche-mat-fis/scripts/test_brief.py`**. Atteso: stampa `ok`.

---

### Task 2: Metodo e stile dell'intervista (da Pocock e superpowers)

**Files:**
- Create: `verifiche-mat-fis/references/intervista_giri.md`
- Create: `verifiche-mat-fis/references/intervista_dialogo.md`
- Fonti da rileggere (solo ispirazione): `~/.claude/skills/grilling/SKILL.md`, `~/.claude/skills/grill-me/SKILL.md`, `~/.claude/skills/domain-modeling/SKILL.md`; `wait-what` e `to-questionnaire` in `https://github.com/mattpocock/skills` (`skills/productivity/`); `brainstorming` in `~/.claude/plugins/synced/*/6ba53849-2ee0-4cf0-957e-31c122ea1dd1~g2/skills/brainstorming/SKILL.md`.
- Test: `scripts/test_glossario.py`, `scripts/riferimenti.py verifica`

**Interfaces:**
- Produces: `intervista_giri.md` con titoli `## 1. Albero delle decisioni e frontiera`, `## 2. Il giro`, `## 3. Formato della domanda`, `## 4. Fatti e decisioni`, `## 5. Quando finisce`; `intervista_dialogo.md` con `## 1. Prima di chiedere`, `## 2. Come si chiede`, `## 3. Restituzione a blocchi`, `## 4. Scenari e confronto con la prova`, `## 5. «Non ho capito»`, `## 6. Segnali di errore`. Ogni file inizia con una riga «Ispirato a …» e resta sotto 4.000 token.

- [ ] **Step 1: Scrivi `intervista_giri.md`** rielaborando in italiano e per il docente `grilling` e `grill-me` (che rinvia a `grilling`): le decisioni del registro formano un albero (ogni scelta apre altre scelte); la **frontiera** è l'insieme delle decisioni i cui presupposti sono già risolti; a ogni **giro** si pongono tutte e sole le domande della frontiera, numerate, ciascuna con il consiglio, poi si attende; le risposte spostano la frontiera e sbloccano le domande dipendenti, che vanno nel giro successivo; **fatti** (scaletta, scheda, prova, `check`) li cerca l'agente, **decisioni** sono del docente e l'agente non risponde mai al suo posto; si finisce quando la frontiera è vuota, nulla è presunto in silenzio e il docente conferma l'intesa. Decisioni mie: massimo cinque domande per giro (se la frontiera è più larga, la si spezza in due giri); formato `D1 – titolo`, testo, riga «Consiglio:» formulata in modo che «sì» la accetti.
- [ ] **Step 2: Scrivi `intervista_dialogo.md`** rielaborando `brainstorming` (cerca prima di chiedere; chiedi solo se la risposta cambia ciò che si costruisce, altrimenti proponi con il motivo; domande specifiche e socratiche costruite sull'ultima risposta; quando il perché non è chiaro, domanda aperta prima delle opzioni; restituzione di 200–300 parole a blocchi con «cosa manca o è sbagliato?» e distinzione fra ciò che ha detto il docente e ciò che propone l'agente; confronto di due o tre modi di spezzare un esercizio in evidenze con pro e contro e un consiglio; tabelle invece di prosa; segnali di errore: elenco di opzioni al posto di una domanda aperta, valori presunti non dichiarati, scrivere l'ODS prima della conferma), `domain-modeling` (smaschera termini vaghi e proponi il termine del [glossario](glossario.md); scenari concreti di studente che mettono alla prova i confini fra evidenze, per esempio uno studente che sbaglia il segno al secondo passaggio; confronto con prova e scaletta e segnalazione delle contraddizioni) e `wait-what` («non ho capito»: l'agente riformula con un po' di contesto, frasi semplici, termini del glossario).
- [ ] **Step 3: Esegui** `python3 verifiche-mat-fis/scripts/glossario.py`. Atteso: nessun sinonimo vietato (evita problema, quesito, item, richiesta, derivata, standard); correggi finché esce 0.

---

### Task 3: Flusso del registro, rinvii e indice

**Files:**
- Create: `verifiche-mat-fis/references/registro_intervista.md`
- Modify: `verifiche-mat-fis/references/registro_evidenze.md` (§1)
- Modify: `verifiche-mat-fis/SKILL.md` (riga `prepara-registro`)
- Regenerate: `verifiche-mat-fis/references/indice.md`
- Test: `scripts/test_riferimenti.py`, `scripts/test_glossario.py`

**Interfaces:**
- Consumes: parametro `modalita_registro` (Task 1); `intervista_giri.md` e `intervista_dialogo.md` (Task 2).
- Produces: `registro_intervista.md` con titoli `# Registro costruito con il docente`, `## 1. Quando si usa`, `## 2. Regole fisse`, `## 3. Giri`, `## 4. Dove chiedere`, `## 5. Chiusura`.

- [ ] **Step 1: Aggiungi i rinvii (test che fallisce)**. In `registro_evidenze.md` §1, nuovo punto 6 dopo il punto 5: «Leggi `modalita_registro` dal brief (`progetto.py brief verifica`). Con `intervista` segui [registro_intervista](registro_intervista.md) al posto del §2 e del §4 e torna qui solo per il §3 e il §5; con `autonomia` prosegui. Il docente può cambiarla con `brief imposta` quando vuole.» Nella riga `prepara-registro` di `SKILL.md` aggiungi dopo `registro_ods.md` il link «[intervista in chat, solo con `modalita_registro` = intervista](references/registro_intervista.md)».
- [ ] **Step 2: Esegui `python3 verifiche-mat-fis/scripts/riferimenti.py verifica`**. Atteso: errore di link rotto su `registro_intervista.md`.
- [ ] **Step 3: Scrivi `registro_intervista.md`** (sotto 4.000 token), che rinvia a [giri](intervista_giri.md) e [dialogo](intervista_dialogo.md) per metodo e stile e fissa:
  - §1: si usa con `modalita_registro` = `intervista`; tutto in chat e **nessun file** in `NN_NOME` fino alla chiusura; ogni giro finisce con la tabella aggiornata delle evidenze, perché lo stato vive nella conversazione; «vai tu» (o simile) del docente: l'agente completa in autonomia dallo stato concordato, senza ricominciare.
  - §2: regole fisse, annunciate in una riga e mai chieste: ID consecutivi ([REGOLA-EVI-02](regole.md#regola-evi-02--id-consecutivi)), totale 1000, 1–50 evidenze, verbi osservabili ([EVI-03](regole.md#regola-evi-03--verbi-non-osservabili)), tetti ([PES-01](regole.md#regola-pes-01--tetto-di-un-esercizio), [ARG-01](regole.md#regola-arg-01--tetti-per-argomento)), quote dei livelli ([LIV-01](regole.md#regola-liv-01--quote-dei-livelli)).
  - §3: **giro 0** proposta interna completa secondo `registro_evidenze.md` §2–5, non mostrata per intero; **un giro per esercizio** (tabella provvisoria: ID provvisorio, descrizione, indicatore, sigla, livello, e le sole domande a margine); **giro globale** (pesi, minimi ≥ 600, quote, sigle prerequisito); a ogni giro sintesi e «manca o sbaglia qualcosa?».
  - §4: i margini da chiedere (scelta **a** della spec): granularità e accorpamenti, presenza e peso di ANA, ARG globale o per esercizio, COM, strategie alternative, pesi relativi, evidenze Minimo, sigle prerequisito. Un esempio concreto di domanda ben formata per ciascuno dei primi tre.
  - §5: chiusura a frontiera vuota con conferma esplicita del docente: scrive `registri/evidenze_<V>.json`, `registro_evidenze.py write` e `check`, mostra i riepiloghi, poi approvazione come in [registro_ods](registro_ods.md#1-registro-ods-prima-del-latex). Gli errori di `check` si correggono in chat con il docente, non in silenzio.
- [ ] **Step 4: Rigenera l'indice**: `python3 verifiche-mat-fis/scripts/riferimenti.py indice`.
- [ ] **Step 5: Esegui** `python3 verifiche-mat-fis/scripts/riferimenti.py verifica`, `python3 verifiche-mat-fis/scripts/glossario.py`, `python3 verifiche-mat-fis/scripts/test_riferimenti.py`, `python3 verifiche-mat-fis/scripts/test_glossario.py`. Atteso: nessun errore, `ok`.

---

### Task 4: Documentazione allineata

**Files:**
- Modify: `AGENTS.md` (elenco `references/`: voci `registro_intervista.md`, `intervista_giri.md`, `intervista_dialogo.md`; riga `brief.json`)
- Modify: `README.md` (riga `prepara-registro`)
- Modify: `docs/comandi.md` (`prepara-registro`: «Che cosa chiede» e «Che cosa fa»)
- Modify: `docs/flussi.md` (flusso A, punti 7–8)
- Modify: `docs/sviluppo.md` (§6, solo se elenca i riferimenti)
- Modify: `esempi/README.md`, `esempi/LIMITI.md` (gli esempi usano `autonomia`)

- [ ] **Step 1: `AGENTS.md`**: nella riga dei riferimenti sul registro aggiungi «`registro_intervista.md` per la costruzione del registro in chat con il docente (modalità `intervista`), con `intervista_giri.md` (metodo dei giri) e `intervista_dialogo.md` (stile del dialogo)»; nella riga di `brief.json` cita `modalita_registro`.
- [ ] **Step 2: `docs/comandi.md`** `prepara-registro`: «Che cosa chiede» aggiunge la modalità (`autonomia` o `intervista`, dal brief); «Che cosa fa» descrive in due righe l'intervista (proposta, giri per esercizio, giro globale, ODS solo a fine intervista) con link a `registro_intervista.md`. `docs/flussi.md` punto 7: scegli anche la modalità; aggiungi una nota per il percorso con intervista. `README.md`: aggiungi il link nella colonna guida. `esempi/LIMITI.md`: «gli esempi usano la modalità `autonomia`; l'intervista non è esemplificata».
- [ ] **Step 3: Esegui** `python3 verifiche-mat-fis/scripts/riferimenti.py verifica` e `python3 verifiche-mat-fis/scripts/glossario.py`. Atteso: nessun errore.

---

### Task 5: Verifica complessiva e commit

**Files:**
- Regenerate: `esempi/radice/*` (brief con la nuova riga)

- [ ] **Step 1: Test**: `ls verifiche-mat-fis/scripts/test_*.py | xargs -n1 -P4 python3`. Atteso: nessun fallimento (exit 123 = fallimento).
- [ ] **Step 2: Esempi**: `python3 esempi/genera_esempi.py`. Atteso: nessun errore, `cartelle.py verifica` pulito su ogni cartella; `git diff --stat esempi/` mostra solo i `brief.ods` (e derivati) cambiati; apri a vista un PDF per esempio.
- [ ] **Step 3: Struttura**: confronta la sezione «Struttura della Directory» di `AGENTS.md` con `git ls-files` (tre file nuovi elencati, nessun file inesistente).
- [ ] **Step 4: Commit**: `git add -A verifiche-mat-fis esempi README.md AGENTS.md docs/*.md` (non `docs/superpowers/`, che ha altri file non tracciati) e `git commit -m "Aggiungi la costruzione del registro in chat con il docente"` (corpo: modalità `intervista`, parametro del brief, tre riferimenti nuovi, docs ed esempi).
