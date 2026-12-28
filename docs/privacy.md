# Privacy e uso dell'IA a scuola

La skill tiene conto del **DM MIM n. 215 del 6 novembre 2026** e del relativo Allegato tecnico (parere favorevole del Garante n. 787 del 22 ottobre 2026). Questo documento riassume le regole operative; la fonte vincolante per l'assistente è [cartelle.md §5](../verifiche-mat-fis/references/cartelle.md#5-privacy) e [feedback_elaborati.md §0](../verifiche-mat-fis/references/feedback_elaborati.md#1-divieto-nessun-punteggio-nessun-voto).

**Principio.** Tutto ciò che l'assistente legge, scrive o riceve in chat è un prompt a un sistema di IA. Nel prompt non entrano dati personali degli studenti.

## 1. Che cosa non entra mai nel prompt

- nomi, iniziali, foto, indirizzi, codici fiscali, email;
- salute, disabilità, BES, DSA, PDP, PEI, famiglia, religione, rendimento di un singolo studente riconoscibile;
- episodi, date, luoghi o classi che rendano riconoscibile uno studente.

Cosa è ammesso e cosa no: [cartelle.md §5](../verifiche-mat-fis/references/cartelle.md). Un codice (`S01`) **non** rende anonimi i dati: la tabella codice → studente resta solo al docente, fuori dalla cartella della prova e fuori dal contesto dell'assistente.

Se compare un dato identificativo, l'assistente si ferma, non lo trascrive e chiede un input anonimizzato.

## 2. Che cosa fa il docente

| Situazione | Azione del docente |
|---|---|
| `correggi` (elaborati letti a vista) | **Oscura a mano i nomi** dalle scansioni (intestazione e ogni altro punto) e rinomina i file con un codice: `consegne/<V>/S01.pdf`, `S01/` con foto, `S01_1.jpg`. Conserva la tabella codice → studente fuori dalla cartella e riassocia i nomi in locale a correzione finita. |
| Prove adattate | Non indica per quale studente è la versione né la diagnosi; descrive i bisogni in modo generico. L'ID versione è neutro (`A_TEMPO`, `A_ADATTATA`, `A_ADATTATA2`) e `cartelle.py verifica` segnala sigle e parole che rivelano il bisogno nei nomi dei file e nei JSON ([REGOLA-PRI-01](../verifiche-mat-fis/references/regole.md)). La mappa «ID → tipo di adattamento» resta solo in locale, fuori da ogni cartella condivisa e non versionata. Con meno di 15 studenti il report di classe omette il dettaglio ([REGOLA-PRI-02](../verifiche-mat-fis/references/regole.md)); le versioni adattate non entrano nello storico. |
| `analisi-registro` | Fornisce un CSV **anonimo** (una colonna per studente, nessun nome). Gli studenti diventano `S01`… nell'ordine delle colonne. |
| `recupero` con tabella argomenti × studenti | Fornisce solo argomenti e simboli, senza nomi né codici. Se incollata in chat la legge l'assistente; da file la legge solo lo script. Le righe diventano `S01`… nell'ordine della tabella: la corrispondenza con gli studenti resta al docente. |
| Strumento IA | Verifica con il dirigente scolastico e il DPO che lo strumento sia autorizzato dalla scuola: dichiarazione di conformità del fornitore, nessun addestramento su prompt e risposte, dati nello Spazio economico europeo, cancellazione a fine anno, informativa agli utenti. La skill non rende conforme l'assistente che la esegue. |

## 3. Elaborazione solo locale

`quiz.py leggi`, `rivedi`, `correggi`, `fascicolo.py` e `importa.py` lavorano sul computer del docente: le scansioni dei quiz sono lette con OpenCV, l'editor di revisione gira su `127.0.0.1` con token, nessun dato esce dal PC. Per questi comandi i **nomi sono ammessi** nei file di `consegne/` e `correzioni/` a condizione che l'assistente lanci i comandi **senza aprire, mostrare o stampare** quei file e quelle immagini (`letture/*_nome.png`, `risposte_*.ods`, `quiz_risultati.ods`, `valutazioni.md`, foglio `Anomalie`). Gli script non scrivono nomi su stdout. All'assistente servono solo i file anonimi di `statistiche/`. Se deve vedere un foglio, il docente oscura prima i nomi.

## 4. Nessun punteggio né voto dall'assistente

L'Allegato classifica come **ad alto rischio** i sistemi che valutano compiti validi per il voto finale. Perciò l'assistente:

- non assegna, non stima, non anticipa né lascia intuire punteggi, percentuali, livelli, voti, giudizi sintetici («sufficiente», «ottimo»), graduatorie o confronti fra studenti, nemmeno in chat o nelle note, e anche se il docente lo chiede;
- non compila né modifica i file dei punteggi;
- descrive soltanto che cosa lo studente ha fatto bene e male, punti di forza e deboli e come migliorare (`correggi`);
- non si usa per ammissioni, orientamento, comportamento né per dedurre emozioni o personalità.

I punteggi e i voti vengono da due sole fonti: **punteggi decisi dal docente** e importati con `importa.py`, oppure **quiz a risposta univoca** corretti da `quiz.py`. La conversione in voto è deterministica ([valutazione.md §6](valutazione.md#6-dal-totale-al-voto)).

## 5. Che cosa è privato e che cosa è versionabile

| Cartella o file | Stato |
|---|---|
| `consegne/`, `correzioni/` | Privati; esclusi dal `.gitignore` di ogni cartella `NN_NOME`. |
| `statistiche/`, `controlli/` | Dati della classe, mai nomi né punteggi per studente (`punteggi_anonimi.csv` è in `correzioni/<V>/`); versionabili. Fanno eccezione i fogli per studente `controlli/*_recupero.ods`, esclusi da `controlli/.gitignore`. |
| `_registro/<CM>/` | Una riga per studente è un dato personale anche senza nome: `.gitignore` esclude tutto. Nel contesto dell'assistente entrano solo `digest.json` e i gruppi di argomenti (senza codici). |
| Repository della skill e `esempi/` | Solo studenti fittizi; nessun nome reale in file, log o test. |

## 6. Per chi mantiene la skill

Non reintrodurre in script, template o guide campi di punteggio compilati dall'assistente. I test e gli esempi usano solo dati fittizi. Vedi [sviluppo.md](sviluppo.md).
