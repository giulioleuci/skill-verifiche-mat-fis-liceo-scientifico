# Registro evidenze costruito con il docente: progetto

Data: 2026-12-27. Stato: approvato dal docente (risposta «a»), da pianificare.

## Intento

Oggi `prepara-registro` scrive le evidenze da solo e il docente le vede solo nell'ODS già pronto. Il docente vuole poter scegliere: l'agente scrive in autonomia secondo le regole della skill, oppure costruisce il registro insieme al docente, partendo da una proposta iniziale e discutendola in chat, e scrive l'ODS solo a accordo raggiunto.

## Obiettivi

1. All'avvio di `prepara-registro` l'agente chiede la modalità: `autonomia` (flusso attuale, invariato) o `intervista`.
2. In `intervista` l'agente prepara una proposta completa applicando le regole, poi la discute in giri di domande numerate, ciascuna con la risposta consigliata formulata in modo che «sì» la accetti.
3. L'agente chiede soltanto dove le regole lasciano margine (scelta **a**): granularità e accorpamenti, presenza e peso di ANA, ARG globale o per esercizio, COM, strategie alternative, pesi relativi, evidenze Minimo, sigle prerequisito. Ciò che le regole fissano (ID consecutivi, totale 1000, tetti, livelli, verbi osservabili) lo annuncia in una riga senza chiedere.
4. Ciò che l'agente può ricavare da scaletta, scheda, prova o script lo cerca da sé, non lo chiede.
5. Nessun file nella cartella `NN_NOME` prima della fine dell'intervista: lo stato vive in chat, con una tabella riepilogativa a ogni giro.
6. Il docente può dire «vai tu» in ogni momento: l'agente completa in autonomia dallo stato concordato.

## Non obiettivi

- Nessun cambio a `registro_evidenze.py`, `check`, `write`, `update`, schema ODS o approvazione (`approva --conferma|--delega`).
- Nessuna intervista per scaletta, recuperi (che non hanno registro) o correttore.
- Nessun nuovo script.

## Anti-obiettivi

- Un'intervista che chiede ciò che le regole già decidono e stanca con 20–40 evidenze.
- Un registro che esce dall'intervista e viola le regole: dopo l'accordo valgono gli stessi `check` e le stesse approvazioni.

## Approcci considerati

1. **File di riferimento nuovo + parametro del brief** (scelto): `registro_intervista.md` e `modalita_registro` in `brief.json`, chiesto con le altre decisioni.
2. Sezione aggiuntiva dentro `registro_evidenze.md`: sconsigliata, il file è già a 13 kB e il limite è 4.000 token per riferimento.
3. Sottocomando separato `intervista-registro`: sconsigliato, duplica `prepara-registro` e spezza il flusso.

## Flusso dell'intervista (file `registro_intervista.md`)

Adatta le idee di `grilling` (albero delle decisioni, giri sulla frontiera, domande numerate con risposta consigliata, fatti cercati dall'agente, fine a frontiera vuota) e di `brainstorming` di superpowers (restituzione in sintesi a blocchi, «cosa manca?»).

- **Giro 0.** Proposta interna completa secondo `registro_evidenze.md` §1–5; elenco delle regole fisse annunciate in una riga.
- **Giri per esercizio.** Tabella provvisoria delle evidenze dell'esercizio (descrizione, indicatore, sigla, livello) e le sole domande a margine, numerate, con risposta consigliata. Sintesi e «manca qualcosa?».
- **Giro globale.** Pesi (`Max`), obiettivi minimi ≥ 600/1000, quote dei livelli, sigle prerequisito, ARG e COM globali. Se una regola non quadra, l'agente lo dice e propone la correzione.
- **Chiusura.** Tabella completa; con la conferma del docente scrive `evidenze_<V>.json`, esegue `write` e `check`, e prosegue come oggi (mostra, approvazione).

## Parti toccate

- `verifiche-mat-fis/references/registro_intervista.md` (nuovo), sotto 4.000 token.
- `references/brief.json`: parametro `modalita_registro` (`da_chiedere`, default nullo); `scripts/brief.py` e `esempi/genera_esempi.py` se lo schema lo richiede.
- `references/registro_evidenze.md` §1: passo di scelta modalità e rinvio.
- `SKILL.md` (riga `prepara-registro`), `references/indice.md` (rigenerato con `riferimenti.py indice`), `AGENTS.md`, `README.md`, `docs/comandi.md`, `docs/flussi.md`, `docs/sviluppo.md` se elenca i riferimenti, `esempi/README.md`.
- Test: `riferimenti.py`, `glossario.py` e i test di brief devono passare.

## Lasciato al costruttore

Testo preciso delle domande tipo, formato della tabella di giro, eventuale suggerimento di scrivere la bozza in chat prima di passare a `modalita_registro` nella preferenze (`progetto.py preferenze`).
