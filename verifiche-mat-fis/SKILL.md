---
name: verifiche-mat-fis
description: Verifiche, versioni, recuperi, correttori, quiz e feedback di matematica e fisica per le superiori (1ª–5ª). Prove LaTeX, registri ODS, statistiche, analisi del registro online.
---

# verifiche-mat-fis

Rispondi in italiano. Ricava comando, contesto e fase dal punto e dal progetto. Raccogli insieme i soli dati mancanti che si possono decidere subito. Riusa le scelte e le approvazioni della stessa revisione. Usa i percorsi relativi alla skill e le [dipendenze](requirements.txt) degli script.

## Comandi

Apri soltanto le sezioni della fase corrente. Per gli argomenti leggi la tabella della sola scheda di materia e anno in **references/schede/**; per ogni sigla dà Minimo e Programma (contenuti). Nel registro le evidenze su obiettivi minimi valgono almeno 600 su 1000. Ogni sigla argomento sta in una sola verifica per classe e materia (tranne `TRASVERSALE`); i passaggi su argomenti pregressi hanno anche la «Sigla prerequisito» ([REGOLA-PRE-01](references/regole.md#regola-pre-01--sigla-prerequisito)): proponila nel registro. Usa la scheda di laboratorio (`laboratorio_classe<N>.md`) per il laboratorio di fisica e le sole materie coinvolte per le prove miste. Leggi i criteri dei punti selezionati quando progetti o costruisci evidenze. Presenta gli argomenti come proposta modificabile, verifica quelli svolti nell'anno in corso e conserva le personalizzazioni nella singola prova. Per gli anni precedenti usa i contenuti disponibili salvo dubbi specifici.

| Comando | Prima lettura e passaggi successivi |
|---|---|
| `nuova-verifica` | [Scaletta e contesto](references/generatore.md#1-contesto-e-parametri), [livelli 1/2/3 di esercizi e punti](references/criteri_livelli.md#livelli-cognitivi-di-esercizi-e-punti), scheda e [supporti](references/supporti_prova.md). Dopo la conferma, [generazione](references/generatore.md#3-generazione) e [compilazione](references/latex.md#compilazione). |
| `versioni` | [Versioni parallele e assenti](references/generatore.md#5-versioni-parallele) o [adattate](references/adattate.md#prove-adattate). Riprendi la versione di origine. |
| `recupero` | [Prove da recuperare, gruppi e griglia NR/PR/R](references/generatore.md#6-recupero). Chiedi sempre di quali prove della radice farlo (`recupero.py nuovo NN_NOME` le elenca) e prepara il foglio con gli argomenti e le caselle per le crocette. Se il docente dà una tabella argomenti × alunni con ✓ ✗ ◐ (file o incollata), `recupero.py tabella` forma i gruppi da solo. Poi scaletta e generazione pertinenti; nome del file e griglia dicono gli argomenti. |
| `prepara-registro` | [Evidenze e pesi](references/registro_evidenze.md), poi [registro ODS e validazione](references/registro_ods.md), con `modalita_registro` = intervista anche [intervista in chat](references/registro_intervista.md). Sinonimo `correttore`. |
| `genera-correttore` | [Composizione e consegna](references/correttore.md), [soluzione](references/soluzione.md) solo se serve. Sinonimo `rigenera-correttore`. Svolgimento su richiesta. |
| `rivedi-prova` | [Modifica circoscritta](references/generatore.md#4-revisioni). Prima mostra la proposta. |
| `preferenze` | [Mostra, riprendi da una prova, ripristina](references/progetto.md#preferenze). |
| `stato`, `confronta`, `copertura` | [Progetto](references/progetto.md), sola sezione del comando. |
| `verifica-calcoli`, `risultati-correttore` | [Script, risultati e lint](references/calcoli.md). Carica le sole ricette pertinenti. |
| `cartelle` | [Creazione, verifica, elenco e migrazione](references/cartelle.md#1-regola), schema del tipo interessato. |
| `quiz-domande` | [Intervista e scaletta (§1–2)](references/quiz_domande.md#1-intervista) e scheda. Dopo l'approvazione, scrittura e anteprima (§3–4). |
| `quiz` | [Da ODS a varianti e PDF (§1–3)](references/quiz.md#1-domande). |
| `correggi-quiz` | [ODS compilato ed esiti](references/quiz_esiti.md). Se arrivano [scansioni](references/quiz_scansioni.md), attendi prima la revisione del docente. |
| `correggi` | [Feedback su elaborati e fascicolo](references/feedback_elaborati.md). |
| `statistiche` | [Lettura di statistiche anonime](references/statistiche.md#1-cosa-producono). |
| `importa-punteggi` | [Punteggi forniti dal docente](references/statistiche.md#2-importa-punteggi). |
| `chiudi-prova`, `report-classe` | [Storico e sintesi anonima](references/statistiche.md#3-chiudi-prova-e-report-classe). |
| `banca-domande` | [Banca e composizione da domande esistenti](references/quiz_domande.md#5-banca-delle-domande). |
| `analisi-registro` | [CSV anonimo, feedback e file degli insufficienti (§1–3)](references/analisi_registro.md#1-privacy). |
| `recupero-personalizzato` | [Gruppi, fonti e prove di 90 minuti (§4)](references/analisi_registro.md#4-recupero-personalizzato). |
| `compila` | [Comando locale, motori e controllo del PDF](references/latex.md#compilazione). |
| `aiuto` | Comandi pertinenti. Su richiesta, [sintesi stampabile](references/generatore.md#sintesi-stampabile). |

## Vincoli comuni

- **Brief e approvazioni.** All'inizio di una prova crea il brief (`progetto.py brief nuova NN_NOME`), poi `progetto.py brief verifica NN_NOME`: pone al docente, in un solo turno, le sole decisioni pendenti (exit 3, JSON con le domande); per le altre usa i default. Non inventare parametri: stanno in [brief.json](references/brief.json); decisioni e default con `brief.py genera` (tabella stampata, non versionata). Le approvazioni (scaletta, registro) sono sempre necessarie: registrale con `approva --conferma` dopo il consenso esplicito, oppure con `--delega` solo se il docente ha delegato proprio quell'approvazione. `progetto.py stato` indica fase, documento da approvare, decisioni pendenti e comando successivo.
- **Controlli eseguibili.** Prima di mostrare un documento lancia i controlli, correggi gli errori e riporta gli avvisi: `progetto.py scaletta verifica` e `tempi` (scaletta), `registro_evidenze.py check` (registro), `storico_dati.py controlla` (prova per assenti); `compila.py` esegue il lint del TeX. Output JSON con regola, posizione e correzione suggerita.
- **Scaletta.** Tabella a struttura fissa, controllata da `progetto.py scaletta verifica`: non passare all'approvazione con errori ([generatore.md](references/generatore.md)).
- **Regole.** Valori e regole stanno in [regole.md](references/regole.md) (ID `REGOLA-…`): richiamali, non ripeterli.
- **Glossario.** Usa solo i termini del [glossario](references/glossario.md): esercizio, punto, domanda (quiz), livello cognitivo 1/2/3, versione + aggettivo (parallela, per assenti, ridotta, adattata).
- **Cartelle.** La skill **prevede** una cartella per prova o quiz, `NN_NOME`: non proporre strutture alternative. Una cartella per giorno di somministrazione: A/B, ridotte che sono un sottoinsieme e varianti del quiz insieme; prova per assenti, adattate, ridotte non sottoinsieme, recupero e ogni prova di un altro giorno in una nuova cartella numerata. Prima di scrivere, acquisisci la radice dal docente (default cartella corrente) e apri [references/cartelle.md](references/cartelle.md) §2–3. Crea la cartella con `python <percorso skill>/scripts/cartelle.py nuova NOME --tipo prova|quiz` (percorso assoluto dello script installato). Scrivi solo nei percorsi dello schema, fuori dalla skill. Alla fine esegui `cartelle.py verifica NN_NOME`. Schema `prova` (il `_<V>` è l'ID versione, es. `A`, `B`, `ASS`, `REC1_GON_FORMULE`):
  ```
  NN_NOME/  progetto.json
    scalette/scaletta_<V>.md   prove/prova_<V>.tex|pdf   registri/registro_<V>.ods
    correttori/soluzione_<V>.json, correttore_<V>.tex|pdf   calcoli/   controlli/
    consegne/<V>/  correzioni/<V>/  statistiche/<V>/
  ```
  Il quiz ha `domande/ varianti/ stampa/ controlli/ consegne/ correzioni/ statistiche/`.
- **Approvazioni.** Mostra il file completo da approvare. In chat indica revisione, scelte aperte e modifiche. Genera il TeX della prova dopo l'approvazione esplicita della scaletta e il TeX del correttore dopo quella del registro. Registra la revisione con [progetto.py approva](references/progetto.md#file-di-progetto). Versione di base e versioni parallele precedono le adattate, che richiedono approvazione distinta. Le griglie d'esame si usano su richiesta esplicita.
- **Evidenze.** Ogni registro ha **1–50 evidenze**, massimi interi positivi e totale 1000. Accorpa se superi 50. Per il recupero usa NR/PR/R, senza registro ([REGOLA-REC-04](references/regole.md#regola-rec-04--nessun-registro-del-recupero)).
- **Calcoli e argomenti.** Verifica i passaggi quantitativi con Python. Nel correttore e nello svolgimento usa [risultati e lint](references/calcoli.md). Usa coppie canoniche o locali confermate. Presenta i supporti [numerati](references/supporti_prova.md) e inserisci quelli confermati.
- **Figure.** Nei problemi di realtà prevedi una figura quando aiuta a leggere il contesto, interpretare i dati o svolgere la consegna. Per prove, versioni e correttori applica la [guida alle figure](references/figure.md).
- **Privacy.** Nel contesto usa dati anonimi e codici. Se compare un dato identificativo o personale, fermati e chiedi un input anonimizzato. Il docente oscura i nomi prima della lettura a vista. Gli script locali possono trattare file nominativi secondo le [regole di privacy](references/cartelle.md#5-privacy), senza aprirli o riportarne i contenuti nel contesto.
- **Valutazione degli elaborati.** L'agente produce solo feedback descrittivo. Punteggi, percentuali, livelli, voti e giudizi sintetici sugli elaborati sono esclusi. I punteggi decisi dal docente e i quiz a risposta univoca passano da software deterministico. I file dei punteggi sono compilati dal docente. Vedi [correzione](references/feedback_elaborati.md#1-divieto-nessun-punteggio-nessun-voto).
- **Consegna.** Rivedi la prosa una volta con `humanizer:humanizer` se disponibile, altrimenti manualmente. Usa frasi dirette e conserva dati, unità, formule e criteri. Verifica PDF e testo estratto. In chat indica file, esiti dei controlli, limiti e decisioni aperte.
