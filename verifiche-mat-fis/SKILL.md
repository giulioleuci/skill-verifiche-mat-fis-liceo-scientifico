---
name: verifiche-mat-fis
description: Progetta verifiche, varianti anche per assenti, prove adattate e recuperi di matematica, fisica e laboratorio per la secondaria di secondo grado (1ª–5ª). Prepara correttori, registri Excel, griglie ordinarie e d'esame, svolgimenti e PDF LaTeX. Gestisce quiz, banca di domande, feedback su scansioni senza voti, statistiche, punteggi anonimi, analisi del registro online, recuperi personalizzati, stato, confronto e copertura delle prove.
---

# verifiche-mat-fis

Rispondi in italiano. Ricava comando, contesto e fase dalla richiesta e dal progetto. Raccogli insieme i soli dati mancanti che si possono decidere subito. Riusa le scelte e le approvazioni della stessa revisione. Usa i percorsi relativi alla skill e le [dipendenze](requirements.txt) degli script.

## Comandi

Apri soltanto le sezioni della fase corrente. Per gli argomenti leggi la tabella della sola scheda di materia e anno in **references/schede/**. Usa la scheda di fisica per il laboratorio e le sole materie coinvolte per le prove miste. Leggi i criteri delle richieste selezionate quando progetti o costruisci evidenze. Presenta gli argomenti come proposta modificabile, verifica quelli svolti nell'anno in corso e conserva le personalizzazioni nella singola prova. Per gli anni precedenti usa i contenuti disponibili salvo dubbi specifici.

| Comando | Prima lettura e passaggi successivi |
|---|---|
| `nuova-verifica` | [Scaletta e contesto](references/generatore.md#1-contesto-e-parametri), [livelli 1/2/3 di esercizi e punti](references/criteri_disciplinari.md#livelli-di-difficoltà-della-richiesta), scheda e [supporti](references/supporti_prova.md). Dopo la conferma, [generazione](references/generatore.md#3-generazione) e [compilazione](references/latex.md#compilazione). |
| `varianti` | [Varianti e assenti](references/generatore.md#5-varianti-ordinarie) o [adattate](references/generatore.md#7-prove-adattate). Riprendi la versione di origine. |
| `recupero` | [Obiettivi e griglia NR/PR/R](references/generatore.md#6-recupero), poi scaletta e generazione pertinenti. |
| `correttore` | [Risoluzione, evidenze, livelli delle evidenze, pesi e registro (§1–3, §2bis e §6)](references/correttore.md#1-contesto-e-risoluzione). Leggi i [criteri](references/criteri_disciplinari.md) e la [griglia](references/griglia_valutazione.md) pertinenti. |
| `genera-correttore` | [Composizione da registro approvato (§8)](references/correttore.md#8-generazione-e-consegna). Svolgimento studenti su richiesta. |
| `rigenera-correttore` | [Modifiche del docente e dipendenze (§9)](references/correttore.md#9-rigenerazione), poi §8. |
| `stato`, `confronta`, `copertura` | [Progetto](references/progetto.md), sola sezione del comando. |
| `verifica-calcoli`, `risultati-correttore` | [Script, risultati e lint](references/calcoli.md). Carica le sole ricette pertinenti. |
| `cartelle` | [Creazione, verifica, elenco e migrazione](references/cartelle.md#1-regola), schema del tipo interessato. |
| `quiz-domande` | [Intervista e scaletta (§1–2)](references/quiz_domande.md#1-intervista) e scheda. Dopo l'approvazione, scrittura e anteprima (§3–4). |
| `quiz` | [Da Excel a varianti e PDF (§1–3)](references/quiz.md#1-domande). |
| `correggi-quiz` | [Risposte e statistiche (§5)](references/quiz.md#5-correzione-e-statistiche). Con scansioni, prima [lettura e revisione (§4)](references/quiz.md#4-lettura-dei-fogli-risposte-scansionati-facoltativa). |
| `correggi` | [Feedback su elaborati e fascicolo](references/correzione.md). |
| `statistiche` | [Lettura di statistiche anonime](references/statistiche.md#1-cosa-producono). |
| `importa-punteggi` | [Punteggi forniti dal docente](references/statistiche.md#2-importa-punteggi). |
| `chiudi-prova`, `report-classe` | [Storico e sintesi anonima](references/statistiche.md#3-chiudi-prova-e-report-classe). |
| `banca-domande` | [Banca e composizione da domande esistenti](references/quiz_domande.md#5-banca-delle-domande). |
| `analisi-registro` | [CSV anonimo, feedback e file degli insufficienti (§1–3)](references/analisi_registro.md#1-privacy). |
| `recupero-personalizzato` | [Gruppi, fonti e prove di 90 minuti (§4)](references/analisi_registro.md#4-recupero-personalizzato). |
| `compila` | [Comando locale, motori e controllo del PDF](references/latex.md#compilazione). |
| `aiuto` | Comandi pertinenti. Su richiesta, [sintesi stampabile](references/generatore.md#sintesi-stampabile). |

## Vincoli comuni

- **Cartelle.** Prima di scrivere, acquisisci la radice dal docente (default cartella corrente). Per una nuova prova o quiz crea `NN_NOME` con `cartelle.py nuova`. Scrivi nei percorsi dello [schema](references/cartelle.md), fuori dalla skill. Alla fine esegui `cartelle.py verifica NN_NOME`.
- **Approvazioni.** Mostra il file completo da approvare. In chat indica revisione, scelte aperte e modifiche. Genera il TeX della prova dopo l'approvazione esplicita della scaletta e il TeX del correttore dopo quella del registro. Registra la revisione con [progetto.py approva](references/progetto.md#file-di-progetto). Standard e varianti ordinarie precedono le adattate, che richiedono approvazione distinta. Le griglie d'esame si usano su richiesta esplicita.
- **Evidenze.** Ogni versione ha da 1 a **50 evidenze al massimo** (mai 40 né altri tetti), massimi interi positivi, somma 1000. Il tetto è controllato da `registro_xlsx.py check` e dal template del correttore. Sopra 50 accorpa le evidenze; non raggiungerlo se la prova non lo giustifica.
- **Calcoli e argomenti.** Verifica i passaggi quantitativi con Python. Nel correttore e nello svolgimento usa [risultati e lint](references/calcoli.md). Registro e quiz usano le sigle delle schede con i relativi nomi. Presenta i supporti [numerati](references/supporti_prova.md) e inserisci quelli confermati.
- **Figure.** Nei problemi di realtà prevedi una figura quando aiuta a leggere il contesto, interpretare i dati o svolgere la consegna. Per prove, varianti e correttori applica la [guida alle figure](references/figure.md).
- **Privacy.** Nel contesto usa dati anonimi e codici. Se compare un dato identificativo o personale, fermati e chiedi un input anonimizzato. Il docente oscura i nomi prima della lettura a vista. Gli script locali possono trattare file nominativi secondo le [regole di privacy](references/cartelle.md#5-privacy), senza aprirli o riportarne i contenuti nel contesto.
- **Valutazione degli elaborati.** L'agente produce solo feedback descrittivo. Punteggi, percentuali, livelli, voti e giudizi sintetici sugli elaborati sono esclusi. I punteggi decisi dal docente e i quiz a risposta univoca passano da software deterministico. I file dei punteggi sono compilati dal docente. Vedi [correzione](references/correzione.md#0-divieto-nessun-punteggio-nessun-voto).
- **Consegna.** Rivedi la prosa una volta con `humanizer:humanizer` se disponibile, altrimenti manualmente. Usa frasi dirette e conserva dati, unità, formule e criteri. Verifica PDF e testo estratto. In chat indica file, esiti dei controlli, limiti e decisioni aperte.
