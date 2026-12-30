# Punteggi liberi per evidenza (progetto)

Data: 2026-12-30. Stato: da approvare.

## Intento

Togliere il vincolo «somma dei massimi = 1000». L'agente dà a ogni evidenza un punteggio assoluto secondo l'impegno richiesto, e il totale della prova è la somma che ne risulta. Scopo: aderire all'uso reale e far leggere al docente il peso di un'evidenza dal numero stesso, confrontabile fra prove.

Con il totale a 1000 lo stesso tipo di azione vale numeri diversi secondo quante altre evidenze ci sono. Con punteggi liberi un'azione di pari impegno vale circa lo stesso in ogni prova.

## Obiettivi

- Qualsiasi totale è valido.
- Punteggi scelti in base a complessità, lunghezza, quantità e difficoltà dei calcoli, approfondimento della richiesta. L'indicatore non fissa il punteggio.
- Numeri tondi: multipli di 10, raramente di 5.
- Voto, sufficienza, quote e tetti restano proporzionali al totale effettivo.

## Non obiettivi

- Nessuna formula o script che calcoli il punteggio dai fattori.
- Nessun listino chiuso di valori.
- Nessun cambio a quiz (`quiz.py`, `--pesi`), recupero NR/PR/R, intervallo di 1–50 evidenze, scala delle percentuali 0–100, conversione del voto in `conversione_voto.py`.
- Nessuna migrazione: i registri esistenti a 1000 restano validi così come sono.

## Anti-obiettivo

Fallisce se i punteggi diventano arbitrari (37, 63) o se due azioni di pari impegno nella stessa prova ricevono numeri diversi.

## Approcci considerati

| Approccio | Pro | Contro |
|---|---|---|
| **a. Intero libero con esempi di riferimento** (scelto) | massima libertà, nessuna colonna nuova, numeri leggibili | la scala può scivolare un poco fra prove |
| b. Gradini fissi con descrizione | più uniforme fra prove | meno sfumato |
| c. Voto per fattore, somma da script | ripetibile e spiegabile | colonne in più, rigidità |

Scelta del docente: **a**, con esempi multipli di 10 e raramente di 5.

## Regola dei punteggi

Sostituisce `REGOLA-EVI-01`: da 1 a 50 evidenze, massimi interi positivi, totale libero. Va in `regole.md`; gli esempi sono divisi per materia e anno.

Gli esempi stanno in un file nuovo, `references/punteggi_esempi.md`, richiamato da `registro_evidenze.md` §4. Si legge solo la tabella della materia e, al suo interno, le righe dell'anno.

I punti si riferiscono all'anno di corso: un'azione nuova per la classe pesa più della stessa azione diventata routine in un anno successivo (risolvere un'equazione lineare: 30 in 1ª, 10 in 4ª).

#### Matematica

| Anno | Ind. | Evidenza di esempio | Punti |
|---|---|---|---|
| 1ª | COM | Scrive il risultato in forma ridotta e ordinata | 5 |
| 1ª | ANA | Traduce il testo del problema in un'equazione lineare | 30 |
| 1ª | SVI | Risolve un'equazione lineare a coefficienti frazionari | 30 |
| 1ª | SVI | Scompone un polinomio combinando raccoglimento e Ruffini | 50 |
| 2ª | SVI | Scrive le condizioni di esistenza di un radicale | 30 |
| 2ª | SVI | Risolve un sistema lineare 2×2 per riduzione | 30 |
| 2ª | ANA | Imposta il sistema di secondo grado che modella il problema | 40 |
| 2ª | SVI | Risolve una disequazione fratta di secondo grado con lo schema dei segni | 60 |
| 3ª | SVI | Determina centro e raggio di una circonferenza dall'equazione | 20 |
| 3ª | SVI | Risolve un'equazione irrazionale e controlla l'accettabilità delle soluzioni | 50 |
| 3ª | ANA | Traduce le condizioni geometriche nel sistema che individua la parabola | 50 |
| 3ª | SVI | Discute le intersezioni di un fascio di rette con una conica al variare del parametro | 50 |
| 4ª | SVI | Risolve un'equazione goniometrica elementare | 20 |
| 4ª | SVI | Applica il teorema del coseno e ricava il lato incognito | 30 |
| 4ª | ANA | Imposta il problema trigonometrico con l'angolo come incognita | 50 |
| 4ª | SVI | Risolve una disequazione goniometrica lineare in seno e coseno | 60 |
| 5ª | SVI | Calcola la derivata di una funzione composta | 30 |
| 5ª | SVI | Calcola un limite in forma indeterminata con i limiti notevoli | 40 |
| 5ª | COM | Disegna il grafico probabile coerente con lo studio svolto | 60 |
| 5ª | ANA | Imposta la funzione da ottimizzare con il suo dominio | 60 |

#### Fisica

| Anno | Ind. | Evidenza di esempio | Punti |
|---|---|---|---|
| 1ª | COM | Scrive il risultato con unità e cifre significative | 10 |
| 1ª | SVI | Calcola la pressione con la formula diretta | 20 |
| 1ª | COM | Disegna il diagramma delle forze sul corpo | 30 |
| 1ª | SVI | Scrive e risolve le equazioni di equilibrio sul piano inclinato | 50 |
| 2ª | SVI | Applica la legge oraria del moto uniforme | 20 |
| 2ª | ANA | Sceglie il sistema di riferimento e separa i moti del proiettile | 30 |
| 2ª | SVI | Applica la conservazione dell'energia e ricava la velocità in lettere | 40 |
| 2ª | SVI | Scrive il secondo principio per due corpi collegati e risolve il sistema | 60 |
| 3ª | SVI | Calcola la quantità di moto totale prima dell'urto | 20 |
| 3ª | ANA | Motiva la scelta delle grandezze che si conservano nell'urto | 40 |
| 3ª | SVI | Ricava la traiettoria del moto parabolico in forma letterale | 50 |
| 3ª | ARG | Interpreta il risultato discutendo il moto nel sistema non inerziale | 50 |
| 4ª | SVI | Calcola la resistenza equivalente di un circuito misto | 30 |
| 4ª | COM | Disegna le linee di campo di due cariche | 30 |
| 4ª | SVI | Ricava il campo di un filo con il teorema di Gauss | 60 |
| 4ª | SVI | Risolve un circuito a due maglie con le leggi di Kirchhoff | 70 |
| 5ª | SVI | Calcola la forza elettromotrice indotta con la legge di Faraday-Neumann | 30 |
| 5ª | ARG | Giustifica il verso della corrente indotta con la legge di Lenz | 30 |
| 5ª | SVI | Deriva il flusso variabile nel tempo e ricava la corrente indotta | 50 |
| 5ª | SVI | Risolve un urto relativistico conservando energia e quantità di moto | 80 |

#### Laboratorio di fisica

| Anno | Ind. | Evidenza di esempio | Punti |
|---|---|---|---|
| 1ª | DOC | Elenca gli strumenti con sensibilità e portata | 10 |
| 1ª | ANL | Calcola media e semidispersione delle misure ripetute | 30 |
| 1ª | RAP | Traccia il grafico dei dati con scale, unità e barre di errore | 50 |
| 2ª | DOC | Riporta la procedura in modo da poterla ripetere | 20 |
| 2ª | ANL | Calcola l'incertezza di una misura indiretta per propagazione | 40 |
| 2ª | ARG | Valuta la compatibilità fra valore sperimentale e modello | 40 |
| 3ª | RAP | Traccia la retta di regressione sul grafico dei dati | 40 |
| 3ª | ANL | Ricava dalla pendenza la grandezza cercata con la sua incertezza | 50 |
| 3ª | ARG | Distingue errori sistematici e casuali e ne spiega l'effetto | 40 |
| 4ª | DOC | Disegna lo schema del circuito con gli strumenti inseriti | 30 |
| 4ª | RAP | Traccia la caratteristica tensione-corrente del componente | 40 |
| 4ª | ARG | Discute le discrepanze collegandole alle resistenze degli strumenti | 50 |
| 5ª | ANL | Trasforma la relazione fra le grandezze in forma lineare e stima i parametri | 60 |
| 5ª | ARG | Argomenta la compatibilità del rapporto carica/massa con il valore atteso | 50 |
| 5ª | COM | Organizza la relazione usando linguaggio e notazioni corretti | 30 |

Gli esempi sono ancore, non un listino: sono ammessi altri valori, anche oltre 80. Unica regola di coerenza: nella stessa prova, azioni di pari impegno hanno pari punti.

`check` dà un **avviso** (non un errore) per un massimo che non è multiplo di 5. La coerenza di impegno resta un giudizio dell'agente e del docente: nessun controllo automatico.

## Regole espresse in percentuale del totale

| Regola | Prima | Dopo |
|---|---|---|
| MIN-01 obiettivi minimi | almeno 600 punti | almeno 60% del totale |
| PES-01 tetto di un esercizio | 400 punti | 40% del totale |
| PES-02 e LIV-05 soglia | 600 punti | 60% del totale |
| ARG-01 tetti per argomento | 100 o 200 punti | 10% o 20% del totale |
| Pesi orientativi degli indicatori | 350/400/100/150 | 35/40/10/15% |
| LIV-01..03, COM-01 | già percentuali | invariate |

I confronti si fanno senza arrotondare (per esempio `punti * 100 >= soglia * totale`). I messaggi riportano punti e percentuale: «vale 180 su 420 (43%, massimo 40%)». I valori in `regole.md` diventano percentuali.

Cambiano di conseguenza: il titolo e l'ancora di MIN-01 (citata nell'intestazione di tutte le schede, generata da `schede.py`), il formato «al massimo N punti su 1000» dei tetti (`schede.py`, schede di matematica 2ª, 3ª e 5ª).

## Griglie d'esame e laboratorio

Le quote per indicatore restano quelle di oggi, espresse in percentuale: matematica 25/30/25/20, fisica e mista 25/30/25/20, laboratorio 20/30/20/20/10. `check` blocca se una quota si scosta di oltre 2,5 punti percentuali dal valore previsto. La tolleranza serve perché con numeri tondi e totale libero la proporzione esatta è spesso irraggiungibile.

Le griglie in `griglia_valutazione.md` mostrano la colonna su 20 e la percentuale; la colonna «Max /1000» sparisce.

## Script

| File | Cambiamento |
|---|---|
| `registro_evidenze.py` | via l'errore sulla somma; quote delle griglie in percentuale; `% verifica` e riepilogo dei livelli sul totale effettivo; avviso multiplo di 5 |
| `regole_didattiche.py` | PES-01, PES-02, LIV-05, ARG-01, MIN-01 sul totale effettivo |
| `importa.py` | voto da `totale * 1000 / massimo`; `punteggi_anonimi.csv` riporta `punti, massimo, voto` |
| `statistiche.py` | già normalizza sul massimo: solo verifica con un totale diverso da 1000 |
| `rette.py` | punteggi generati in multipli di 5, senza forzare il totale a 1000, rispettando le quote di livello |
| `schede.py`, `scaletta.py` | formato dei tetti e testo degli avvisi in percentuale |

`correttore.py` mostra già il massimo per evidenza e i totali: nessun cambio di logica.

## Documentazione

`SKILL.md` (vincolo «Evidenze»), `punteggi_esempi.md` (nuovo, con `indice.md` rigenerato), `regole.md`, `registro_evidenze.md`, `registro_intervista.md` e file collegati, `registro_ods.md`, `registro_descrittori.md`, `criteri_livelli.md`, `griglia_valutazione.md`, `generatore.md`, `adattate.md`, `correttore.md`, `statistiche.md`, le schede citate sopra, `AGENTS.md`, `README.md`, `docs/` (valutazione, flussi, script, comandi), `evals/` se cita il totale. Spec e piani precedenti restano come sono.

In `adattate.md` la «ricalibrazione a 1000» diventa: stessi intervalli percentuali per livello della versione di base.

## Verifica

- Test aggiornati, più questi casi: registro con totale diverso da 1000 accettato; massimo 37 dà avviso; MIN-01 e PES-01 al limite esatto della percentuale; griglia d'esame dentro e fuori tolleranza; `importa.py` con totale 480 produce lo stesso voto della stessa percentuale su 1000.
- Un registro a 1000 esistente supera `check` come prima.
- `python3 esempi/genera_esempi.py` dopo aver aggiornato le evidenze dei tre esempi con la nuova scala; controllo a vista di un PDF per esempio.
- `riferimenti.py verifica` per ancore e limite di token.

## Scelte mie, da controllare

1. Multiplo di 5 non rispettato: avviso, non errore.
2. Anche i punteggi assegnati, non solo gli esempi, seguono «multipli di 10, raramente di 5».
3. Evidenze e valori degli esempi, e il fatto che il punteggio si riferisca all'anno di corso.
4. Tolleranza di 2,5 punti percentuali nelle griglie d'esame e di laboratorio.

## Lasciato a chi implementa

Ordine dei passi, nomi delle chiavi in `regole.md`, algoritmo di ripartizione in `rette.py`.
