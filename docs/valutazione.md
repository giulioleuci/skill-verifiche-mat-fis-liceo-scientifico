# Valutazione: evidenze, indicatori, livelli e voto

Questo documento riassume le regole con cui la skill costruisce il **correttore** e il **registro delle evidenze** e come passa dal punteggio al voto. Le regole complete e vincolanti sono nelle guide: [registro_evidenze.md](../verifiche-mat-fis/references/registro_evidenze.md), [criteri_disciplinari.md](../verifiche-mat-fis/references/criteri_disciplinari.md), [griglia_valutazione.md](../verifiche-mat-fis/references/griglia_valutazione.md).

**Premessa.** L'assistente costruisce gli strumenti con cui il **docente** valuta. Non assegna né stima punteggi, percentuali, livelli o voti agli elaborati degli studenti ([privacy.md](privacy.md)). I totali e i voti vengono dai punteggi decisi dal docente o da quiz a risposta univoca, calcolati da software.

## 1. Punteggi, evidenze e indicatori

- Ogni prova ha da **1 a 50 evidenze** (mai un altro tetto). Ogni evidenza è un'azione osservabile, con un **massimo intero positivo**; il **totale è libero**. Il massimo segue l'impegno richiesto (multipli di 10, raramente di 5; esempi in [punteggi_esempi](../verifiche-mat-fis/references/punteggi_esempi.md)); un valore non multiplo di 5 è un avviso.
- Ogni evidenza ha **un solo indicatore** e **una sola sigla di argomento** (canonica o locale confermata). Un aspetto va a un solo indicatore, senza doppio conteggio.
- ID consecutivi `E01`, `E02`… nell'ordine delle righe; dopo inserimenti, eliminazioni o riordini si rinumera e si conserva la mappa fra revisioni (`registri/derivazioni_<V>.json`).
- Punti ottenuti = massimo × percentuale / 100. Percentuale aggregata = 100 × somma ottenuti / somma massimi, senza arrotondare prima di determinare il livello. I riepiloghi per esercizio, indicatore e argomento sono viste dello stesso totale e non si sommano.
- **Obiettivi minimi.** Ogni evidenza ha `Minimo` = «sì» solo se sono minimi (colonna Minimo delle schede) l'argomento principale dell'esercizio, la sigla argomento e l'eventuale sigla prerequisito (`matematica` esclusa: non conta). Le evidenze «sì» valgono almeno il **60% del totale** (soglia di sufficienza): [REGOLA-MIN-01](../verifiche-mat-fis/references/regole.md#regola-min-01--obiettivi-minimi-almeno-il-60-del-totale). Non vale per recupero, griglie d'esame e laboratorio.
- **Sigla argomento e prerequisito.** Ogni sigla argomento sta in una sola verifica per classe e materia (`check` avvisa); i passaggi su argomenti pregressi hanno anche la «Sigla prerequisito», che l'analisi segnala per studente e classe: [REGOLA-ARG-02](../verifiche-mat-fis/references/regole.md#regola-arg-02--una-sigla-argomento-in-una-sola-verifica), [REGOLA-PRE-01](../verifiche-mat-fis/references/regole.md#regola-pre-01--sigla-prerequisito).
- Evidenze complessive (`Intero elaborato`, sigla `TRASVERSALE`, nome «Competenze trasversali») in fondo al registro; COM complessiva solo dopo aver chiesto al docente.

| Indicatore | Colore | Che cosa osserva |
|---|---|---|
| **ANA** Analizzare | rosso | Dati, incognite, ipotesi e tesi; scelta di modello, strategia, formule dirette e condizioni; impostazione di equazioni e sistemi. |
| **SVI** Sviluppare e calcolare | blu | Passaggi, deduzioni, manipolazioni, risoluzione e risultati; ricavo delle incognite dalle formule dirette. |
| **ARG** Argomentare | giallo | Giustificazione di scelte e passaggi non banali, coerenza dei risultati, interpretazione. |
| **COM** Comunicare | verde | Forma, simbologia, operatori con argomenti, unità, grafici, figure, assi e scale. |

**Pesi orientativi** (mai vincolanti): ANA 35%, SVI 40%, ARG 10%, COM 15%. COM non supera il 10% del totale di un esercizio senza grafici o tabelle; con grafici il grafico pesa nettamente più di notazione e unità. Il peso di SVI cresce con la [difficoltà del calcolo](#8-difficoltà-del-calcolo).

**Fisica.** Le sostituzioni numeriche sono in un'unica evidenza SVI per esercizio, distinta dalle derivazioni letterali; l'errore numerico non toglie credito alla derivazione corretta, e viceversa.

## 2. Griglia ordinaria

Per ogni indicatore la percentuale ottenuta rispetto al suo massimo corrisponde a un livello:

| Livello | Non acquisita | Iniziale | Base | Intermedia | Avanzata |
|---|---|---|---|---|---|
| % del punteggio dell'indicatore | 0–39 | 40–58 | 59–68 | 69–86 | 87–100 |

Fasce decimali ed etichette del correttore: [griglia_valutazione.md](../verifiche-mat-fis/references/griglia_valutazione.md#applicazione-per-evidenze). I descrittori completi per ANA, SVI, ARG e COM sono in [griglia_valutazione.md](../verifiche-mat-fis/references/griglia_valutazione.md).

**Livelli osservabili per evidenza.** Da tre a cinque descrizioni concrete in terza persona: non raggiunto, base e avanzato obbligatori; iniziale e intermedio per azioni complesse. Il correttore li include solo su richiesta (`--livelli`).

**Errore trascinato e alternative.** L'errore si penalizza nell'evidenza in cui nasce; i passaggi successivi coerenti col dato errato possono ottenere il massimo se plausibili e di difficoltà equivalente. Con più strategie valide i criteri sono distribuiti perché percorsi corretti diversi ottengano punteggi analoghi.

## 3. Livelli cognitivi

Due fasi distinte:

1. **Scaletta**: ogni esercizio e punto ha un livello `1`, `2` o `3` (senza la A).
2. **Evidenze**: ogni evidenza ha `1`, `1A`, `2`, `2A`, `3` o `3A` (colonna `Livello`). La **A** indica l'evidenza di **accesso**: una sola azione di ingresso, con traccia scritta autonoma, valutabile senza che lo studente completi il calcolo né ottenga il risultato.

| Livello | Significato |
|---|---|
| 1 | Problemi semplici in situazioni note (riuscita attesa 90%). |
| 2 | Problemi complessi in situazioni note (riuscita attesa 80%). |
| 3 | Problemi complessi in situazioni nuove (riuscita attesa 20%). |

Le percentuali tarano le statistiche e non assegnano il livello. Tabella del livello di default per tipo di azione e regole sull'evidenza: [criteri](../verifiche-mat-fis/references/criteri_livelli.md#livelli-cognitivi-di-esercizi-e-punti).

**Pesi per livello della classe** (bersagli sulla scaletta; sommando `N` e `NA` valgono anche per il registro):

| Classe | L1 | L2 | L3 |
|---|---|---|---|
| basso | 25% | 65% | 10% |
| medio | 20% | 65% | 15% |
| alto | 20% | 60% | 20% |

**Quote verificate da `registro_evidenze.py check` (avvisi, non bloccanti):**
- L1 tra 20% e 25% del totale, L3 tra 10% e 20%, L2 il resto; scostamento dal bersaglio oltre 2,5 punti segnalato come avviso.
- Peso dell'accesso: [REGOLA-LIV-02](../verifiche-mat-fis/references/regole.md#regola-liv-02--peso-dellaccesso).
- Per ogni esercizio e per ogni livello N presente: almeno una evidenza `NA`; per N = 2 e 3 anche almeno una non A. Le evidenze `Intero elaborato` ne sono escluse.
- Il livello di un'evidenza già scritta non si cambia per raggiungere una soglia: si aggiunge o riscrive l'evidenza e si ripesa.

I quiz non usano il registro. Con `--finalita recupero` resta la griglia NR/PR/R. Il registro facoltativo mantiene 1–50 evidenze positive senza quote di difficoltà. Il prefisso REC non basta.

## 4. Granularità e costruzione delle evidenze

Il docente sceglie la granularità: **alta** (default; evidenze strette, al massimo due azioni simili), **media** o **bassa**, anche per singolo esercizio. Si accorpano solo azioni compatibili dello stesso esercizio, indicatore e argomento. La granularità governa l'ampiezza dell'evidenza, non le fasce della griglia. La calibrazione Base facoltativa simula una prestazione Base plausibile e confronta la somma ponderata con circa il 60% del totale.

## 5. Griglie d'esame e laboratorio

**Solo su richiesta esplicita** (`--griglia`): le quote per indicatore seguono i quadri ministeriali; `check` blocca uno scostamento oltre 2,5 punti percentuali.

| Griglia | Indicatori e quote del totale |
|---|---|
| Matematica | ANA 25% · IND 30% · SVI 25% · ARG 20% |
| Fisica | ANA 25% · SVI 30% · DAT 25% · ARG 20% |
| Prova mista (matematica e fisica) | ANA 25% · SVI 30% · DAT 25% · ARG 20% (la rappresentazione grafico-simbolica rientra in DAT, non in COM) |

Nelle griglie d'esame non c'è COM. IND (arancio) e DAT (teal) sono propri di queste griglie.

**Laboratorio di fisica (classi 1–5)**: griglia autonoma a cinque voci, senza conversione nei quattro indicatori: documentare le fasi preliminari, analizzare i dati, rappresentare i dati e le analisi, argomentare, comunicare. Pesi e livelli si concordano col docente prima del correttore. L'analisi usa software per propagare gli errori.

## 6. Dal totale al voto

Nelle prove scritte importate una cella vuota è un'evidenza non assegnata a quello studente: esce dalle statistiche e il totale si riporta al massimo della prova sulle evidenze assegnate.

`conversione_voto.py` è la sola sede della conversione, usata da `quiz.py`, `importa.py` e `statistiche.py`:

- il totale, riportato su 1000 (`punti * 1000 / massimo`), è arrotondato al multiplo di **25** più vicino, con **minimo 200** (voto 2);
- il voto in decimi è totale/100 con passo 0,25;
- etichette: 500 = 5, 525 = 5+, 550 = 5½, 575 = 6-, 600 = 6, e così via.

Esempio: 537,5 → 550 → «5½» (5,50). Un totale di 120 → 200 → voto 2.

Nelle statistiche delle prove la sufficienza è voto ≥ 6; anche nei quiz (conversione in decimi, 6 o 6−: [REGOLA-QUI-05](../verifiche-mat-fis/references/regole.md)).

## 7. Quiz a scelta multipla

- Punteggi per risposta corretta, non data ed errata (default 4, 1, 0) e per la risposta annullata (due cerchi, default come non data); punteggio minimo facoltativo.
- Con gli indicatori: `punti_ind = punti_ottenuti_ind / massimo_totale_della_variante × 1000`. Il totale è su 1000 e `correggi` verifica per ogni studente che il voto dagli indicatori e quello dai punti coincidano.
- Statistiche per domanda: difficoltà (1 − % corrette), discriminazione (gruppo alto e basso al 27%), distrattori mai scelti o più scelti della risposta corretta, affidabilità KR-20.

Dettagli in [quiz.md](../verifiche-mat-fis/references/quiz.md).

## 8. Difficoltà del calcolo

Scala 0–4 per argomento e anno (0 = non utilizzabile perché non noto; 1 banale; 2 facile; 3 richiede attenzione; 4 difficile), tabella in [criteri_disciplinari.md](../verifiche-mat-fis/references/criteri_livelli.md#difficoltà-del-calcolo-risolutivo). A difficoltà 1–2 il calcolo pesa poco e ANA può pesare quanto SVI o più; a 3 SVI pesa più della sola traduzione; a 4 riceve il peso maggiore. È distinta dal livello 1/2/3 della richiesta.
