# Statistiche, storico e report di classe

Applica la [tabella privacy](cartelle.md#5-privacy) prima di aprire file.

Le statistiche sono oggettive (calcolate, non commentate a occhio) e uguali per prove scritte e quiz. Si producono con `correggi-quiz` (`scripts/quiz.py correggi`) o `importa-punteggi` (`scripts/importa.py`: nelle prove scritte i punteggi li decide il docente, `correggi` non ne assegna), nella cartella `statistiche/` della prova (per versione nelle prove scritte: [cartelle](cartelle.md)). Il calcolo comune sta in `scripts/statistiche.py`. Dati sempre anonimi.

## 1. Cosa producono

`statistiche.md` (lettura) e un CSV per tabella (`statistiche_<tabella>.csv`):

| Tabella | Contenuto |
|---|---|
| `classe` | studenti, media, mediana, deviazione versione di base, minimo, massimo, quartili, % sufficienti (prove: voto ≥ 6; quiz: soglia), media dei voti, **affidabilità** (alpha di Cronbach, KR-20 nei quiz), **errore standard di misura**, avviso con meno di 20 studenti |
| `evidenze` (prove) | media % del massimo, % studenti con almeno metà del massimo, difficoltà (1 − media), discriminazione (gruppo alto e basso al 27%), nota |
| `domande`, `distrattori` (quiz) | esiti, difficoltà, discriminazione, scelte per alternativa, distrattori mai scelti o più scelti della corretta |
| `indicatori`, `livelli`, `argomenti` | media punti e media % di ogni gruppo di evidenze (nei quiz solo gli indicatori, se presenti; `TRASVERSALE` non è un argomento); scostamento dall'atteso (90% L1, 80% L2, 20% L3, [REGOLA-STA-01](regole.md#regola-sta-01--scostamento-dallatteso-per-livello)): «sotto l'atteso» oltre 10 punti percentuali |
| `distribuzione` | studenti per fascia di punteggio (10 fasce) |
| `prerequisiti` (prove importate) | prerequisiti non acquisiti della classe, con l'argomento in cui emergono e le evidenze ([REGOLA-PRE-01](regole.md#regola-pre-01--sigla-prerequisito)). Il dettaglio per studente è in `correzioni/<V>/prerequisiti_alunni.csv`, privato: l'agente non lo apre |

**Segnalazioni «rivedere»** nella colonna `Nota`: discriminazione negativa; domanda raggiunta da meno del 10% degli studenti; domanda raggiunta da oltre il 95% («poco informativa»). Nelle prove «raggiunta» significa almeno metà del massimo; nei quiz risposta corretta. Sotto 20 studenti discriminazione, affidabilità e «mai scelto» sono poco attendibili: dillo al docente.

Commenta i risultati con numeri (quali indicatori e argomenti sono deboli, quali domande rivedere); non dedurre cause didattiche senza il docente.

## 2. `importa-punteggi`

Per le prove scritte corrette dal docente (con il feedback di `correggi` come appoggio, se vuole) o con altri strumenti: è il solo modo di ottenere totali, voti e statistiche di una prova scritta. Il docente fornisce un file **anonimo**; l'intestazione degli studenti può essere vuota, una sigla o un nome (non viene mai scritta nei risultati: gli studenti diventano A01, A02...). Punti e voti per studente sono in `correzioni/<V>/punteggi_anonimi.csv`, privato (colonne `punti, massimo, voto`): l'agente non lo apre.

```
python3 scripts/importa.py prova NN_NOME V consegne/V/punteggi.ods [--formato percentuali|punti]   # registro in registri/registro_<V>.ods; scrive statistiche/<V>/ e, per studente, correzioni/<V>/
python3 scripts/importa.py quiz NN_NOME consegne/punteggi.ods [--chiavi quiz_chiavi.json] [--corretta 4 --non-data 1 --errata 0]   # scrive correzioni/ e statistiche/
```

**Prova scritta**: stesso schema del correttore ODS: le colonne del registro (prima intestazione `ID evidenza`), eventuali colonne vuote, poi **una colonna per studente**. Il docente parte da una copia del registro approvato e aggiunge le colonne. Celle: percentuale 0-100 per evidenza oppure punti. Il formato si riconosce dai massimi del registro; se i valori sono validi in entrambi i modi lo script si ferma e chiede `--formato`: chiedi al docente. Cella vuota = evidenza non assegnata a quello studente: esce dalle statistiche e il totale si riporta al massimo della prova sulle sole evidenze assegnate, con avviso. Il bianco di un'evidenza assegnata va scritto con il suo punteggio. Si ferma se mancano evidenze, se un valore non è un numero o se supera il massimo.

**Quiz**: una riga per domanda (numero nel primo campo), **una colonna per studente**, più una riga con «Variante» nel primo campo e il codice della variante di ciascuno. Con `--chiavi` (il `quiz_chiavi.json` della skill) le celle sono lettere e si hanno anche le statistiche sui distrattori. Senza chiavi le celle sono 1 (corretta), 0 (errata) o vuote (non data): niente distrattori.

In entrambi i formati usa un codice nell'intestazione o nella riga «Variante» per includere anche chi non ha risposto ad alcuna domanda. Senza chiavi, la riga «Variante» è facoltativa e i suoi codici servono solo a identificare le colonne da includere.

## 3. `chiudi-prova` e `report-classe`

```
python3 scripts/statistiche.py chiudi NN_NOME    # _storico/storico.csv/xlsx nella radice, fase = chiusa (anche per ogni versione), elenco «da rivedere»
python3 scripts/statistiche.py report NN_NOME    # report_classe.md accanto alle statistiche (statistiche/ nei quiz, statistiche/<V>/ nelle prove)
```

`_storico/storico.csv` ha una riga per prova (nelle prove `NN_NOME/<V>`, una per versione) e voce (`TOTALE` più gli indicatori ANA/SVI/ARG/COM): prova, voce, studenti, media %. `storico.ods` ha lo stesso andamento in tabella (nessun grafico). `chiudi` è idempotente: richiamarlo aggiorna le righe della stessa prova. Dopo `chiudi` proponi al docente le revisioni delle evidenze e delle domande segnalate (nuova revisione del registro con `update`, o domande da sostituire nella banca). `report-classe` elenca indicatori e argomenti dal più debole (candidati al recupero), i prerequisiti non acquisiti della classe, le segnalazioni e, con almeno due prove, l'andamento. Nessun nome.
