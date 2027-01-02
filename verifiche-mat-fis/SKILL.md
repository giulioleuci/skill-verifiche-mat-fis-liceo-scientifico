---
name: verifiche-mat-fis
description: Prepara e corregge verifiche di matematica, fisica e laboratorio per le superiori (1ª–5ª). Da usare quando il docente chiede compiti in classe, versioni A/B, recuperi, prove BES/DSA, prove da immagini di esercizi, correttori, griglie, quiz, statistiche o analisi del registro.
---

# verifiche-mat-fis

Rispondi in italiano. Ricava comando e fase dal contesto e dal progetto. Chiedi in un solo turno i soli dati mancanti decidibili subito. Riusa scelte e approvazioni della stessa revisione. Percorsi relativi alla skill.

**Script.** `scripts/X.py` si lancia con `python3` e il percorso assoluto (cartella di questo file), restando nella cartella del docente. Servono le [dipendenze Python](requirements.txt); per i PDF `pdflatex`, `latexmk` ([pacchetti](references/latex.md#compilazione)), `pdfinfo` e `pdftotext`.

## Risposte

Ogni messaggio al docente:
1. Prima riga: la risposta o l'azione da fare. Poi solo ciò che serve.
2. Frammenti. Niente premesse, cortesie, riepiloghi, «se vuoi». Mai togliere «non», «solo», «tranne»; numeri e unità esatti. Niente frecce; sigle solo quelle della skill.
3. Domande `D1`, `D2`… numerate per tutta l'intervista, al massimo cinque per messaggio, frasi complete con alternative nominate, poi «Consiglio:». «sì D1, D3» accetta.
4. Stato in una riga a ogni turno (da `progetto.py stato`: fase, documento da approvare, comando successivo). Chiudi con una sola azione.
5. Errore: causa e rimedio, tono neutro.
6. Italiano pieno, frasi complete per: privacy, approvazioni, azioni irreversibili, ordine dei passi ambiguo, docente confuso, ogni file prodotto (prove, correttori, schede, commit).
7. Prima di inviare: cancella la prima frase se annuncia ciò che farai, l'ultima se riepiloga.

## Comandi

Apri solo le sezioni della fase corrente. Argomenti: leggi la sola scheda di materia e anno in **references/schede/** (`matematica_classe<N>.md`, `fisica_classe<N>.md`, `laboratorio_classe<N>.md`; per sigla: Minimo e Programma). Prove miste: solo le materie coinvolte. Proponi gli argomenti come modificabili, verifica quelli svolti nell'anno in corso, tieni le personalizzazioni nella singola prova. Anni precedenti: usa i contenuti disponibili salvo dubbi specifici.

| Comando | Prima lettura e passaggi successivi |
|---|---|
| `nuova-verifica` | [Scaletta e contesto](references/generatore.md#1-contesto-e-parametri), [livelli cognitivi 1/2/3 di esercizi e punti](references/criteri_livelli.md#livelli-cognitivi-di-esercizi-e-punti), scheda e [supporti](references/supporti_prova.md) (fisica: anche [catalogo](references/supporti_fisica.md)). Dopo la conferma: [generazione](references/generatore.md#3-generazione), [inserimento dei supporti](references/supporti_inserimento.md) e [compilazione](references/latex.md#compilazione). |
| `importa-esercizi` | [Da immagini di esercizi a prova](references/importa_esercizi.md): privacy, trascrizione, figure, scaletta. Poi generazione. |
| `versioni` | [Versioni parallele e per assenti](references/generatore.md#5-versioni-parallele) o [adattate](references/adattate.md#prove-adattate). Parti dalla versione di base. |
| `recupero` | [Prove da recuperare, gruppi, griglia NR/PR/R](references/generatore.md#6-recupero). Chiedi sempre quali prove della radice (`recupero.py nuovo NN_NOME` le elenca); prepara il foglio con argomenti e caselle per le crocette. Con una tabella argomenti × studenti (✓ ✗ ◐, file o incollata) `recupero.py tabella` forma i gruppi da sé. Poi scaletta e generazione pertinenti; nome del file e griglia dicono gli argomenti. |
| `prepara-registro` | [Evidenze e pesi](references/registro_evidenze.md), [livelli osservabili ed errori](references/registro_descrittori.md), poi [registro ODS e validazione](references/registro_ods.md); con `modalita_registro` = intervista anche [intervista in chat](references/registro_intervista.md). Sinonimo `correttore`. |
| `genera-correttore` | [Composizione e consegna](references/correttore.md); [soluzione](references/soluzione.md) solo se serve. Sinonimo `rigenera-correttore`. Svolgimento su richiesta. |
| `rivedi-prova` | [Modifica circoscritta](references/generatore.md#4-revisioni). Mostra prima la proposta. |
| `preferenze` | [Mostra, riprendi da una prova, ripristina](references/progetto.md#preferenze). |
| `stato` | [File di progetto](references/progetto.md#file-di-progetto). |
| `confronta` | [Confronto fra registri](references/progetto.md#confronto-fra-registri). |
| `copertura` | [Matrice di copertura](references/progetto.md#matrice-di-copertura). |
| `verifica-calcoli`, `risultati-correttore` | [Script, risultati e lint](references/calcoli.md). Carica solo le ricette pertinenti. |
| `cartelle` | [Creazione, verifica, elenco, migrazione](references/cartelle.md#1-regola); schema del tipo interessato. |
| `quiz-domande` | [Intervista e scaletta (§1–2)](references/quiz_domande.md#1-intervista) e scheda. Dopo l'approvazione: scrittura e anteprima (§3–4). |
| `quiz` | [Da ODS a varianti e PDF (§1–3)](references/quiz.md#1-domande). |
| `correggi-quiz` | [ODS compilato ed esiti](references/quiz_esiti.md). Con [scansioni](references/quiz_scansioni.md) attendi prima la revisione del docente. |
| `correggi` | [Feedback su elaborati e fascicolo](references/feedback_elaborati.md). |
| `statistiche` | [Lettura di statistiche anonime](references/statistiche.md#1-cosa-producono). |
| `importa-punteggi` | [Punteggi forniti dal docente](references/statistiche.md#2-importa-punteggi). |
| `chiudi-prova`, `report-classe` | [Storico e sintesi anonima](references/statistiche.md#3-chiudi-prova-e-report-classe). |
| `banca-domande` | [Banca e composizione da domande esistenti](references/quiz_domande.md#5-banca-delle-domande). |
| `analisi-registro` | [CSV anonimo del registro online, feedback, file degli insufficienti (§1–3)](references/analisi_registro.md#1-privacy). |
| `recupero-personalizzato` | [Gruppi, fonti e prove di 90 minuti (§4)](references/analisi_registro.md#4-recupero-personalizzato). |
| `compila` | [Comando locale, motori e controllo del PDF](references/latex.md#compilazione). |
| `aiuto` | Comandi pertinenti. Su richiesta, [sintesi stampabile](references/generatore.md#sintesi-stampabile). |

## Altri riferimenti

Aprili da qui quando serve:

- [criteri disciplinari](references/criteri_disciplinari.md): indicatori, confini e notazioni, per scrivere o controllare evidenze.
- [criteri di fisica](references/criteri_fisica.md): prove e correttori di fisica o laboratorio.
- [griglie](references/griglia_valutazione.md): fasce ANA/SVI/ARG/COM, griglie d'esame e di laboratorio.
- [giri](references/intervista_giri.md) e [dialogo](references/intervista_dialogo.md): con `modalita_registro` = intervista.
- [rette parametriche](references/rette_parametriche.md): verifica di 3ª sulle rette con `scripts/rette.py`.
- [verbi di comando](references/verbi_comando.json): scelta del verbo di una consegna.

## Vincoli comuni

- **Brief e approvazioni.** All'inizio di una prova: `progetto.py brief nuova NN_NOME`, poi `progetto.py brief verifica NN_NOME`, che elenca le decisioni pendenti (exit 3, JSON con le domande). Ponile al docente in un solo turno; per il resto usa i default. Non inventare parametri: stanno in [brief.json](references/brief.json); decisioni e default: `brief.py genera` (tabella stampata, non versionata). Le approvazioni (scaletta, registro) sono sempre necessarie: registrale con `approva --conferma` dopo consenso esplicito, o con `--delega` solo se il docente ha delegato proprio quella. `progetto.py stato`: fase, documento da approvare, decisioni pendenti, comando successivo.
- **Controlli.** Prima di mostrare un documento lancia i controlli, correggi gli errori, riporta gli avvisi: `progetto.py scaletta verifica` e `tempi` (scaletta), `registro_evidenze.py check` (registro), `storico_dati.py controlla` (versione per assenti). `compila.py` lancia il lint del TeX. Output JSON: regola, posizione, correzione suggerita.
- **Regole.** Valori e regole: [regole.md](references/regole.md) (ID `REGOLA-…`). Richiamale, non ripeterle.
- **Glossario.** Solo i termini del [glossario](references/glossario.md): esercizio, punto, domanda (quiz), livello cognitivo 1/2/3, versione + aggettivo (parallela, per assenti, ridotta, adattata).
- **Cartelle.** Una cartella `NN_NOME` per prova o quiz, sempre: non proporre altre strutture. Una cartella per giorno di somministrazione: A/B, ridotte sottoinsieme e varianti del quiz insieme. Versione per assenti, adattate, ridotte non sottoinsieme, recupero e prove di altri giorni: nuova cartella numerata. Prima di scrivere chiedi al docente la radice (default: cartella corrente) e apri [references/cartelle.md](references/cartelle.md) §2–3 (schema `prova` e `quiz`; `_<V>` = ID versione, es. `A`, `B`, `ASS`, `REC1_GON_FORMULE`). Crea con `scripts/cartelle.py nuova NOME --tipo prova|quiz`. Scrivi solo nei percorsi dello schema, fuori dalla skill. A fine lavoro: `cartelle.py verifica NN_NOME`.
- **Ordine delle approvazioni.** Mostra il file completo da approvare; in chat solo revisione, scelte aperte, modifiche. TeX della prova dopo l'approvazione esplicita della scaletta; TeX del correttore dopo quella del registro. Registra la revisione con [progetto.py approva](references/progetto.md#file-di-progetto). Versione di base e parallele precedono le adattate, che hanno approvazione distinta. Griglie d'esame solo su richiesta esplicita.
- **Evidenze.** Ogni registro ha **1–50 evidenze**, massimi interi positivi multipli di 10 (raramente di 5) secondo l'impegno, totale libero ([REGOLA-EVI-01](references/regole.md#regola-evi-01--numero-delle-evidenze-e-punteggi), [esempi](references/punteggi_esempi.md)); oltre 50 accorpa. Recupero: NR/PR/R senza registro ([REGOLA-REC-04](references/regole.md#regola-rec-04--nessun-registro-del-recupero)).
- **Calcoli e argomenti.** Verifica i passaggi quantitativi con Python. Correttore e svolgimento: [risultati e lint](references/calcoli.md). Usa coppie canoniche o locali confermate. Presenta i supporti [numerati](references/supporti_prova.md) e inserisci quelli confermati.
- **Figure.** Nei problemi di realtà prevedi una figura se aiuta a leggere contesto, dati o consegna. Prove, versioni, correttori: [guida alle figure](references/figure.md).
- **Privacy.** Nel contesto solo dati anonimi e codici. Dato identificativo o personale: fermati e chiedi input anonimizzato. Il docente oscura i nomi prima della lettura a vista. Gli script locali possono trattare file nominativi ([privacy](references/cartelle.md#5-privacy)) senza aprirli né riportarne il contenuto.
- **Valutazione degli elaborati.** Solo feedback descrittivo: nessun punteggio, percentuale, livello, voto o giudizio sintetico sugli elaborati. Punteggi decisi dal docente e quiz a risposta univoca passano da software deterministico; i file dei punteggi li compila il docente. [Divieto](references/feedback_elaborati.md#1-divieto-nessun-punteggio-nessun-voto).
- **Consegna.** Rivedi una volta la prosa dei file prodotti con `humanizer:humanizer` se disponibile, altrimenti a mano: frasi dirette, dati, unità, formule e criteri intatti. Verifica PDF e testo estratto. In chat: file, esiti dei controlli, limiti, decisioni aperte.
