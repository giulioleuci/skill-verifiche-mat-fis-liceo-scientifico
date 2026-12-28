# Passaggi tipizzati del correttore: progetto

Data: 2026-12-26. Stato: approvato e implementato.

## Intento

Rendere deterministica la costruzione dei passaggi del correttore e ridurre i token scritti dal modello. Oggi il modello redige a mano `correttori/soluzione_<V>.json` (circa 15.000 caratteri per una prova mista di 5ª): ripete il testo degli esercizi già presente in `prova_A.tex` e sceglie da solo forma, granularità e metodi. Le regole attuali (`soluzione.md`, `criteri_disciplinari.md`) sono in prosa e nessuno script le fa rispettare.

## Obiettivi

1. Ogni punto è risolto in **passaggi sequenziali**, ciascuno con un `tipo` e **una sola evidenza**; un'evidenza può avere più passaggi.
2. Schema universale (stesso in ogni classe e materia): strategia (ANA) → sviluppo letterale fino alla forma finale (SVI) → sostituzione numerica come passaggio a sé quando il risultato è stato trovato in lettere (SVI). Se il calcolo è direttamente numerico, un solo passaggio `calcolo_numerico`.
3. La differenza per classe sta in due regole: **metodi ammessi per anno e materia**; in **1ª e 2ª** almeno un'evidenza ANA con passaggio `dati_incognite` per ogni esercizio-problema.
4. Meno output: lo script genera lo scheletro (slot dei passaggi per evidenza) e copia i testi degli esercizi dalla prova; il modello scrive solo strategia e forma letterale. I numeri vengono da `\ris{}`.

## Non obiettivi

- Nessun cambio di punteggi, indicatori, livelli, griglie o registro ODS.
- Nessun controllo semantico della «stessa azione» in due evidenze: è controllabile solo la struttura (un passaggio, una evidenza) più un avviso su testi identici.
- Nessun migratore automatico dei vecchi `soluzione_<V>.json`.
- Nessuna tabella dei metodi per argomento (eventuale affinamento futuro nelle schede).

## Anti-obiettivi

- Un correttore che passa i controlli ma nasconde passaggi mancanti.
- Aumentare i campi che il modello deve compilare.
- Cambiare ciò che vede lo studente (la prova resta anonima e monocromatica).

## Decisioni del docente

- Approccio **B + C**: scheletro generato dallo script (C) più controlli automatici (B).
- Un passaggio ↔ una sola evidenza; un'evidenza ↔ più passaggi.
- Evidenze **trasversali** (esercizio «globale», ad esempio COM sulle unità): nessun passaggio collegato; restano solo le azioni in `passaggi_docente`.
- Tipi (un tipo → un indicatore):

| Tipo | Contenuto | Indicatore |
|---|---|---|
| `dati_incognite` | raccolta esplicita di dati, incognite, ipotesi, tesi | ANA |
| `strategia` | legge o modello, equazioni, sistema, piano di studio | ANA |
| `lettura` | lettura di grafico, schema dei segni o tabella per ricavarne il risultato | ANA |
| `sviluppo` | calcoli letterali fino alla forma finale | SVI |
| `sostituzione` | sostituzione numerica e risultato con unità (`\ris{}`) | SVI |
| `calcolo_numerico` | calcolo diretto con numeri | SVI |
| `grafico` | costruzione di un grafico | COM |
| `schema` | schema dei segni, tabella, diagramma di corpo libero, figura costruiti dallo studente | COM |
| `argomentazione` | motivazione, dimostrazione, interpretazione | ARG |
| `controllo` | plausibilità, dimensioni, casi limite | ARG |

Esempio, disequazione fratta: `strategia` (ANA) → `sviluppo` (SVI) → `schema` (COM, segni) → `lettura` (ANA) → `schema` (COM, soluzione sulla retta). L'ordine tipico non è imposto.

## Approcci considerati

- **A. Solo regole scritte** in `regole.md`: minimo lavoro, ma non deterministico. Scartato.
- **B. Controlli automatici** su tabella dei metodi, dati e incognite, unicità: segnala gli errori ma non riduce i token.
- **C. Scheletro generato**: riduce i token e fissa la forma. Da solo non impedisce metodi non ammessi.
- **Scelto: B + C**, in due fasi. Fase 1: formato e scheletro. Fase 2: controlli didattici.

## Progetto

**Formato.** In `soluzione_<V>.json`, `esercizi.<n>.punti.<p>` diventa una lista ordinata di oggetti `{"id", "tipo", "evidenza", "testo"}`. `evidenze.<ID>` perde `passaggi` (si ricava dai passaggi); restano `passaggi_docente`, `criteri`, `metodi`, `alternative`, `dipende_da`, `errori_tipici`, `titolo`, `livelli`. `esercizi.<n>.testo` diventa facoltativo: se manca, lo script lo estrae dalla prova.

**Scheletro.** Nuova opzione `python3 scripts/correttore.py NN_NOME V --scheletro`: dal registro approvato scrive `controlli/scheletro_soluzione_<V>.json` con, per ogni evidenza non trasversale, un passaggio vuoto con `evidenza` e `tipo` proposto dall'indicatore (ANA→`strategia`, SVI→`sviluppo`, COM→`schema`, ARG→`argomentazione`). Il modello può cambiare il tipo entro quelli compatibili, aggiungere passaggi (ad esempio `sostituzione`) e riempire `testo`. In 1ª e 2ª, per gli esercizi-problema, lo scheletro aggiunge uno slot `dati_incognite`.

**Controlli** (in `correttore.py struttura` e `regole_didattiche.py`, regole con ID nuovi `REGOLA-COR-05…` in `regole.md`):
1. ogni passaggio ha `tipo` valido ed esattamente una `evidenza` esistente, non trasversale;
2. il tipo è compatibile con l'indicatore della evidenza (tabella in `regole.md`, blocco dei valori);
3. ogni evidenza non trasversale ha almeno un passaggio; le trasversali ne hanno zero;
4. in 1ª e 2ª, ogni esercizio-problema ha un passaggio `dati_incognite` con evidenza ANA;
5. i testi dei passaggi non usano metodi non ammessi per l'anno (tabella per anno e materia in `regole.md`; si parte dalle espressioni regolari già in `prova_lint.py`: `arc` fino alla 3ª, analisi prima della 5ª);
6. avviso su due passaggi con testo identico.

**Compatibilità.** Nessuna: il vecchio formato è rifiutato con un messaggio che indica `REGOLA-COR-05` (decisione del docente).

**Documenti da aggiornare:** `AGENTS.md`, `README.md`, `docs/script.md`, `docs/flussi.md`, `docs/valutazione.md`, `references/soluzione.md`, `correttore.md`, `regole.md`, `criteri_disciplinari.md`, `esempi/` (sorgenti `soluzione_A.json` dei tre esempi da riscrivere e da rigenerare), test in `scripts/test_*.py`.

## Rimesso al costruttore

- Estrazione affidabile del testo degli esercizi dal TeX della prova: se non è robusta, il campo `testo` resta e si segnala il limite.
- Euristica per riconoscere un «esercizio-problema» nelle classi 1ª e 2ª (proposta: esercizi con almeno un punto la cui consegna del registro non è puramente procedurale; altrimenti flag esplicito nella scaletta).
- Elenco concreto dei metodi non ammessi per anno e materia, da riempire con il docente, a partire dalle schede.
- Frase fissa per il passaggio `sostituzione` generata dallo script da `\ris{}` (opzionale).
