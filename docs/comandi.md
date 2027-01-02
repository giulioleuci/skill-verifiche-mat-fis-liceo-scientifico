# Comandi della skill

I comandi si danno **all'assistente** in linguaggio naturale, nominando il comando o descrivendo l'obiettivo («fammi una nuova verifica di fisica per la 4ª»). Non sono comandi da terminale: l'assistente li traduce in passaggi e, quando serve, lancia gli [script](script.md). Per ogni comando questo documento indica a che cosa serve, che cosa l'assistente chiede, che cosa produce e dove, e quale guida regola il flusso.

Convenzioni: `NN_NOME` è la cartella numerata della prova o del quiz ([architettura §6](architettura.md#6-cartelle-di-lavoro-del-docente)); `<V>` è l'ID della versione (`A`, `B`, `ASS`, `REC1_GON_FORMULE`, `A_TEMPO`…). I flussi completi che combinano più comandi sono in [flussi.md](flussi.md).

## Indice

| Famiglia | Comandi |
|---|---|
| Progettare la prova | [`nuova-verifica`](#nuova-verifica) · [`importa-esercizi`](#importa-esercizi) · [`versioni`](#versioni) · [`recupero`](#recupero) · [`rivedi-prova`](#rivedi-prova) · [`preferenze`](#preferenze) |
| Correttore e registro | [`prepara-registro`](#prepara-registro) · [`genera-correttore`](#genera-correttore) |
| Controllo del progetto | [`stato`, `confronta`, `copertura`](#stato-confronta-copertura) · [`verifica-calcoli`, `risultati-correttore`](#verifica-calcoli-risultati-correttore) · [`compila`](#compila) · [`cartelle`](#cartelle) |
| Quiz | [`quiz-domande`](#quiz-domande) · [`banca-domande`](#banca-domande) · [`quiz`](#quiz) · [`correggi-quiz`](#correggi-quiz) |
| Elaborati e statistiche | [`correggi`](#correggi) · [`importa-punteggi`](#importa-punteggi) · [`statistiche`](#statistiche) · [`chiudi-prova`, `report-classe`](#chiudi-prova-report-classe) |
| Registro online | [`analisi-registro`](#analisi-registro) · [`recupero-personalizzato`](#recupero-personalizzato) |
| Aiuto | [`aiuto`](#aiuto) |

## Regole valide per tutti i comandi

- **Radice e cartelle.** Prima di scrivere l'assistente chiede la radice di lavoro (default: cartella corrente) e crea la cartella con `cartelle.py nuova`. Non scrive mai dentro la skill. Alla fine esegue `cartelle.py verifica NN_NOME`.
- **Approvazioni.** L'assistente mostra il file completo da approvare e riepiloga in chat revisione, scelte aperte e modifiche. Il TeX della prova si genera dopo l'approvazione esplicita della scaletta, quello del correttore dopo l'approvazione del registro. Il silenzio non approva.
- **Domande raccolte insieme.** L'assistente raccoglie in un solo turno i dati mancanti che si possono decidere subito e riusa le scelte già fatte nella stessa revisione.
- **Livello della classe.** `basso`, `medio` o `alto`: è sempre chiesto, mai presunto.
- **Argomenti.** Le schede in `references/schede/` forniscono una proposta modificabile. L'assistente chiede quali argomenti dell'anno in corso sono stati svolti; per gli anni precedenti usa i contenuti disponibili.
- **Calcoli.** Ogni numero di una traccia, di un correttore o di un quiz è verificato con uno script Python ([calcoli.md](../verifiche-mat-fis/references/calcoli.md)).
- **Nessun punteggio dall'assistente.** Nessun comando assegna o stima punteggi, livelli o voti agli elaborati degli studenti. Vedi [privacy.md](privacy.md).
- **Consegna.** L'assistente rivede la prosa, controlla PDF e testo estratto e in chat indica file, esiti dei controlli, limiti e decisioni aperte.

---

## Progettare la prova

### `rivedi-prova`

Leggi `stato` e confronta il prima e il dopo per la sola modifica richiesta. Ristima tutto dal testo aggiornato. Segnala effetti su figure, calcoli, registro e derivate. Attendi conferma prima di sostituire i file. Vedi [revisioni](../verifiche-mat-fis/references/generatore.md#4-revisioni).

### `preferenze`

Mostra, riprendi da una prova o ripristina le scelte selezionate. La richiesta attuale prevale. Escludi livello, programma, supporti confermati, approvazioni e dati individuali. Vedi [preferenze](../verifiche-mat-fis/references/progetto.md#preferenze).


### `importa-esercizi`

Da foto, scansioni o schermate di esercizi a prova `.tex` e PDF. Confermi che le immagini non contengono dati di studenti; l'assistente trascrive, segnala parti illeggibili e dati sospetti, ridisegna o ritaglia le figure e scrive la scaletta. La confronti con gli originali e la approvi, poi la prova si genera come con `nuova-verifica`. Vedi [guida](../verifiche-mat-fis/references/importa_esercizi.md).

### `nuova-verifica`

**Scopo.** Prepara una verifica scritta di matematica, fisica, laboratorio o una prova mista (classi 1ª–5ª) e genera il PDF dopo la tua conferma.

**Che cosa chiede.** Materia, anno, argomenti da verificare o escludere, programma svolto, durata effettiva, livello della classe, struttura e tipo di punti, strumenti, griglia in calce (competenze, esame di matematica, esame di fisica, esame misto, laboratorio, recupero o nessuna), supporti (costanti e formule, uno per uno, in elenco numerato), eventuali risultati intermedi forniti per i punti dipendenti, bisogno di prove adattate o versioni. Non chiede dati identificativi degli studenti.

**Che cosa fa.**
1. Propone una scaletta con ID stabili per argomento, livelli `1/2/3` di esercizi e punti (distribuzione per classe in [valutazione.md §3](valutazione.md#3-livelli-cognitivi)), tempi e supporti.
2. Attende l'approvazione esplicita della scaletta (`progetto.py approva NN_NOME V scaletta --conferma "<parole del docente>"`).
3. Verifica i calcoli con Python. Deriva il TeX dal modello, registra con `progetto.py traccia NN_NOME V`, compila e controlla il testo estratto.

**Output.** `scalette/scaletta_<V>.md`, `prove/prova_<V>.tex` e `.pdf`, `controlli/testo_<V>.txt`, `calcoli/`.

**Formato di matematica in 3ª–5ª** (almeno 100 minuti): un problema in 3 o 4 punti e 3 o 4 punti singoli, salvo esigenze diverse.

**Caratteristiche della prova.** Monocromatica, senza soluzioni, risultati, versione o titolo (i recuperi hanno il titolo «Prova di recupero»); testata vuota e identificativi su riga aperta; esercizi di seguito, senza righe di risposta; supporti e identificativi insieme in fondo dopo l'unico `\vfill`. Per i problemi di realtà si prevede una figura quando aiuta ([figure.md](../verifiche-mat-fis/references/figure.md)).

**Versione locale.** Per una verifica breve di 3ª sulla retta (45 minuti) esiste il flusso parametrico `rette.py` ([flussi.md §H](flussi.md#h-verifica-parametrica-sulle-rette)).

**Guida.** [generatore.md §1–4](../verifiche-mat-fis/references/generatore.md), [criteri_disciplinari.md](../verifiche-mat-fis/references/criteri_disciplinari.md), [supporti_prova.md](../verifiche-mat-fis/references/supporti_prova.md), [supporti_fisica.md](../verifiche-mat-fis/references/supporti_fisica.md), [supporti_inserimento.md](../verifiche-mat-fis/references/supporti_inserimento.md), scheda di materia e anno.

### `versioni`

**Scopo.** Crea versioni equivalenti della prova approvata.

**Tipi.**
- **Assenti**. Presumi già nota la soluzione. Cambia decisioni, dati, incognite, figura e dipendenze. Confronta le due soluzioni per obiettivo e [ristima i tempi](../verifiche-mat-fis/references/generatore.md#stima-dei-tempi). Anche per adattamenti.
- **Ridotta** (meno tempo) e **adattate** (BES inclusi DSA, esigenze combinate): derivano dalla versione di base approvato; si eliminano pochi sottopunti ripetitivi o si riduce il carico accessorio, mantenendo copertura, livelli e profondità. Formulario e mappa, OpenDyslexic e durata sono chiesti esplicitamente. La scaletta adattata richiede un'**approvazione distinta**, dopo quella delle versioni di base.

**Cartelle.** A/B e ridotte sottoinsieme restano nella cartella della prova. Assenti, adattate (tutte insieme), ridotte non sottoinsieme (`--non-sottoinsieme`) e recuperi vanno in una nuova cartella `NN_NOME`, agganciata alla prova con `--base NN_ORIGINE/ID` ([cartelle §1](../verifiche-mat-fis/references/cartelle.md#1-regola)).

**Output.** File con suffisso `_<V>` in `scalette/` e `prove/`; ID versione neutri (nessun riferimento a diagnosi o studente); corrispondenza dei punti con la versione di base conservata nel progetto.

**Guida.** [generatore.md §5 e §7](../verifiche-mat-fis/references/generatore.md).

### `recupero`

**Scopo.** Genera una prova mirata sui nuclei da recuperare con griglia NR/PR/R.

**Che cosa chiede.** Di quali prove fare il recupero: elenca prove e quiz della radice con i loro argomenti, puoi sceglierne più d'uno. In alternativa dai tu la tabella.

**Tabella pronta.** File (ODS, XLSX, CSV, testo) o copia-incolla in chat: prima riga con gli argomenti, poi una riga per studente, **senza nomi né codici**. Con questa non servono crocette: i gruppi si formano da soli.

| Simbolo | Significato | Si recupera |
|---|---|---|
| ✗ | Da recuperare | sì |
| ◐ | Parziale | sì, come ✗ |
| ✓ | Acquisito | no |
| ✓R | Recuperato | no |
| – | Non valutato | no |
| ✗NR | Insufficiente da non recuperare | no |
| ✗NM | Non obiettivo minimo | no |

Una cella vuota, un altro simbolo o un nome fermano lo script. Un argomento che non è nelle schede diventa locale alla cartella; se il nome vale per più anni, scrivi la sigla. Le righe diventano `S01`, `S02`… nell'ordine della tabella.

**Che cosa fa.** Senza tabella prepara da sé `controlli/gruppi_recupero.ods`: una colonna per argomento delle prove scelte (sigla, nome, prova di origine) e 30 righe `S01…`. Tu metti «x» sugli argomenti da recuperare e salvi; aggiungi o togli righe se serve. Chi ha le stesse crocette svolge la stessa prova, con durata proposta da confermare. Gli argomenti di una prova non hanno limite: se 120 minuti non bastano, la durata cresce di 30 in 30. Il foglio è escluso da git e l'assistente non lo apre. Poi isola i passaggi che rendono osservabili le lacune. Usa la macro `\grigliarecupero` con una `\linearecupero` per argomento. I livelli cognitivi 1/2/3 non valgono per il recupero. Per i recuperi personalizzati per studente vedi [`recupero-personalizzato`](#recupero-personalizzato).

**Nome e titolo.** Ogni prova si riconosce dagli argomenti, comunque sia stata generata: file `prova_REC1_GON_FORMULE.pdf` (tutti gli argomenti; le sigle si accorciano solo se il nome supera 200 caratteri), titolo «Prova di recupero» e tutti gli argomenti col nome esteso nella griglia NR/PR/R. Se il titolo manca o la griglia non coincide con la scaletta la prova non si compila.

**Output.** `controlli/gruppi_recupero.ods`, `scalette/`, `prove/prova_REC<n>_<ARGOMENTI>.*`, in una nuova cartella `NN_NOME` distinta da quella della prova.

**Guida.** [generatore.md §6](../verifiche-mat-fis/references/generatore.md).

---

## Correttore e registro

### `prepara-registro`

Sinonimo accettato `correttore`.

**Scopo.** Costruisce le **evidenze** e il **registro ODS** della prova: l'elenco delle azioni osservabili, ciascuna con indicatore, argomento, livello e massimo; il totale è la somma dei massimi.

**Che cosa chiede.** La modalità (`modalita_registro` nel brief: `autonomia`, l'agente scrive le evidenze secondo le regole, oppure `intervista`, le costruiamo insieme in chat), testo completo della prova, argomenti confermati, versione di base, pesi imposti, soluzione e metodi del docente, adattamenti, granularità (alta di default, media o bassa, anche per esercizio), se vuoi una COM complessiva, se vuoi nel correttore la descrizione dei livelli osservabili.

**Regole principali.**
- 1–50 evidenze per versione, massimi interi positivi (multipli di 10, raramente di 5), totale libero; ID consecutivi `E01…`.
- Una sola sigla di indicatore (ANA, SVI, ARG, COM) e una sigla di argomento (canonica o locale confermata) per evidenza.
- Livello `1`, `1A`, `2`, `2A`, `3`, `3A` con quote e obblighi per esercizio ([valutazione.md §3](valutazione.md#3-livelli-cognitivi)).
- In fisica le sostituzioni numeriche sono separate dai calcoli letterali.

**Che cosa fa.** Risolve ogni punto, scrive `registri/evidenze_<V>.json`, lo converte in ODS con `registro_evidenze.py write`, valida con `check`, mostra i riepiloghi per esercizio, indicatore, sigla e livello. Attende la conferma del docente, che può modificare campi e `Note utente`; poi rilegge il file e registra l'approvazione.

**Intervista.** Con `modalita_registro` = `intervista` l'agente parte da una proposta e la discute con te in giri di domande numerate, ciascuna con il suo consiglio (un «sì» lo accetta): un giro per esercizio, poi un giro globale su pesi, minimi, quote dei livelli e sigle prerequisito. Chiede solo dove le regole lasciano margine e solo ciò che non è già nel materiale approvato. Per le versioni parallele (A/B) non c'è intervista; per assenti, adattate e ridotte non sottoinsieme l'intervista verte sulle evidenze che cambiano. Non scrive alcun file finché non confermi l'intesa; puoi dire «vai tu» in ogni momento. Dopo la conferma scrive l'ODS e prosegue come sopra: [intervista sul registro](../verifiche-mat-fis/references/registro_intervista.md).

**Opzioni.** `--griglia matematica|fisica|mista|laboratorio` per le griglie d'esame (solo su richiesta) e per il laboratorio a cinque voci DOC/ANL/RAP/ARG/COM da 200/300/200/200/100 ([REGOLA-LAB-01](../verifiche-mat-fis/references/regole.md)); calibrazione Base facoltativa.

**Output.** `registri/registro_<V>.ods`, `controlli/check_<V>.txt`.

**Guida.** [Registro ed evidenze](../verifiche-mat-fis/references/registro_evidenze.md), [descrittori ed errori](../verifiche-mat-fis/references/registro_descrittori.md).

### `genera-correttore`

**Scopo.** Compone il **correttore del docente** (PDF a colori) dal registro approvato e dalla soluzione strutturata. Su richiesta produce anche lo **svolgimento per gli studenti**.

**Procedura.** Rileggi il registro approvato. Genera lo scheletro (`correttore.py NN_NOME V --scheletro`), riempi i testi dei passaggi tipizzati e aggiorna note e riferimenti nella [soluzione](../verifiche-mat-fis/references/soluzione.md). Usa `compila.py correttore` per i PDF. Il correttore si chiude con la pagina dei risultati attesi per esercizio e punto. Il sinonimo `rigenera-correttore` segue gli stessi controlli.

**Opzioni.** `--svolgimento` (solo su richiesta), `--livelli` (solo se richiesti), griglia di laboratorio a cinque voci (`--griglia laboratorio` nel registro e `"griglia": "laboratorio"` in `soluzione_<V>.json`: il correttore usa DOC/ANL/RAP/ARG/COM).

**Output.** `correttori/correttore_<V>.tex/.pdf`, `correttori/svolgimento_<V>.tex/.pdf`, `registri/copertura_<V>.json` (con lo svolgimento).

**Guida.** [correttore.md §8](../verifiche-mat-fis/references/correttore.md#1-generazione-e-consegna).

---

## Controllo del progetto

### `stato`, `confronta`, `copertura`

- **`stato`**: per ogni versione, versione di base, durata, font, fase e stato di scaletta e registro (`mancante`, `da revisionare`, `approvato`, `da riallineare`). Scrive `controlli/stato.txt`.
- **`confronta V1 V2`**: valida e confronta due registri per ID evidenza (mantenute, modificate, eliminate, aggiunte), copertura degli argomenti e pesi per indicatore e argomento. Legge `registri/derivazioni_<V2>.json` per accorpamenti e separazioni. Scrive `controlli/confronta_<V1>_<V2>.txt`. Non certifica l'equivalenza didattica.
- **`copertura V`**: controlla la matrice `registri/copertura_<V>.json` (punti senza valutazione, evidenze senza punto, passaggi mancanti). Exit 1 se rileva problemi.

**Guida.** [progetto.md](../verifiche-mat-fis/references/progetto.md).

### `verifica-calcoli`, `risultati-correttore`

- **`verifica-calcoli`**: scrive in `calcoli/verifica_calcoli.py` (un file per versione se serve) ogni passaggio quantitativo con i moduli sympy esatti e il controllo a **due vie** (sostituzione, numerico, conservazione, Monte Carlo). `calcoli.py esegui` lo lancia e scrive `calcoli/esito.txt`; un controllo che non torna interrompe tutto. `calcoli.py ricette` indica la ricetta per ogni argomento; `calcoli.py costanti` stampa le costanti con la fonte (quelle CODATA vanno confermate dal docente).
- **`risultati-correttore`** aggiorna e controlla solo sorgenti preesistenti. Usa risultati della versione o il file esplicitamente condiviso.

**Guida.** [calcoli.md](../verifiche-mat-fis/references/calcoli.md). Moduli: [script.md §Calcoli](script.md#calcoli).

### `compila`

**Scopo.** Compila i file LaTeX in locale verificando pacchetti e testo estratto.

**Comandi.**
```sh
python3 scripts/compila.py prova NN_NOME V [--motore pdflatex|xelatex|lualatex]
python3 scripts/compila.py correttore NN_NOME V --classe medio [--svolgimento] [--livelli]
```
Usa `latexmk`, `pdfinfo` e `pdftotext`; due passate; riporta il numero di pagine; salva il testo estratto in `controlli/`. OpenDyslexic richiede `xelatex` o `lualatex` e il font installato, solo dopo scelta esplicita. Nessuna sostituzione silenziosa del font.

**Guida.** [latex.md](../verifiche-mat-fis/references/latex.md).

### `cartelle`

**Scopo.** Gestisce le cartelle numerate `NN_NOME`.

```sh
python3 scripts/cartelle.py nuova NOME --tipo prova|quiz [--importata] [--radice DIR]
python3 scripts/cartelle.py elenco [--radice DIR]
python3 scripts/cartelle.py verifica NN_NOME
python3 scripts/cartelle.py migra NN_NOME [--versione V] [--applica]
python3 scripts/cartelle.py migra DIR --ods [--applica]
python3 scripts/cartelle.py migra DIR --glossario [--applica]
```
`migra` senza `--applica` elenca soltanto gli spostamenti dal vecchio layout (`risultati/`, `scansioni/`, `quiz_out/`…). `migra DIR --ods` rigenera in ODS i vecchi XLSX e li rinomina `_DEPRECATO`, solo dopo la conferma del docente (`--applica`); gli script continuano a leggere i vecchi XLSX senza riscriverli. `migra DIR --glossario` rinomina i campi dei JSON secondo il glossario (`standard` → `base`, `richieste` → `punti`).

**Guida.** [cartelle.md](../verifiche-mat-fis/references/cartelle.md).

---

## Quiz

### `quiz-domande`

**Scopo.** Guida la scrittura di `domande.ods` per un quiz a scelta multipla, con la stessa disciplina della prova scritta.

**Che cosa fa.**
1. **Intervista**: materia, anno, livello classe, durata, argomenti (da scheda), numero di domande e alternative (default 4), indicatori ANA/SVI/ARG/COM con pesi su 1000, versioni equivalenti per domanda, supporti, punteggi, alternative da non mescolare.
2. **Scaletta** in `controlli/scaletta_domande.md` (numero, argomento, indicatore, punto, livello cognitivo atteso, versioni). Le domande non si scrivono prima dell'approvazione.
3. **Scrittura**: una sola risposta corretta; distrattori plausibili che corrispondono a errori tipici (generati con `calc_varianti.domanda` per le domande numeriche); versioni che valutano la stessa abilità con dati diversi.
4. **File**: `domande/domande_<tema>.json` → `domande_foglio.py write` → `domande/domande.ods` (un foglio per domanda); `domande_foglio.py anteprima` produce `controlli/anteprima_domande.pdf` da approvare prima di generare le varianti.

**Guida.** [quiz_domande.md §1–4](../verifiche-mat-fis/references/quiz_domande.md).

### `banca-domande`

**Scopo.** Raccoglie le domande dei quiz con la difficoltà misurata sugli studenti e compone quiz bilanciati.

```sh
python3 scripts/banca.py aggiungi NN_QUIZ     # dopo correggi-quiz: unisce domande e difficoltà misurata in _banca/banca.ods
python3 scripts/banca.py componi NN_QUIZ [--argomento A] [--indicatore ANA] [--difficolta 0.3-0.7] [--n 10]
```
Difficoltà = 1 − quota di risposte corrette; con più quiz è la media pesata sugli studenti. `aggiungi` vale una volta per quiz. `componi` estrae a caso fra le domande che rispettano i filtri e scrive un `domande.ods` pronto per `quiz.py genera`; l'elenco va confermato prima di generare. Sotto 20 studenti la difficoltà è indicativa.

**Guida.** [quiz_domande.md §5](../verifiche-mat-fis/references/quiz_domande.md#5-banca-delle-domande).

### `quiz`

**Scopo.** Da `domande.ods` produce varianti randomizzate con foglio risposte a cerchi, chiavi e file di stampa.

Per qualunque provenienza verifica `domande.ods` con `check` e `anteprima`. Dopo conferma del PDF esegui `domande_foglio.py approva NN_NOME`. Se cambia il file ripeti i controlli.
```sh
python3 scripts/quiz.py genera NN_NOME --varianti 4 [--corretta 4 --non-data 1 --errata 0 --annullata 0 --minimo 0 --pesi ANA=250,SVI=400,ARG=200,COM=150 --no-pdf]
```

**Parametri chiesti.** Numero di versioni (default 2), pesi per indicatore, punti per risposta corretta/non data/errata (default 4, 1, 0), punti per risposta annullata (due cerchi), punteggio minimo. Voto: conversione in decimi del totale su 1000, sufficienza 6 o 6−.

**Il foglio.** Anonimo: nessun titolo, materia o versione; codice di 4 caratteri della variante (per esempio `K7Q2`) in intestazione e nel QR; foglio risposte con cerchi A…J, quattro quadrati neri di riferimento e casella per cognome e nome. Lo studente annerisce un cerchio; per annullare ne annerisce due o più; nessuna correzione. Numero pari di pagine per la stampa fronte-retro; fascicolo A3 con 3 o più pagine.

**Output.** `varianti/quiz_<COD>.tex/.pdf`, `varianti/quiz_<COD>_A3.pdf`, `varianti/quiz_chiavi.json/.ods`, `stampa/quiz_stampa.pdf`, `correzioni/risposte_studenti.ods` (modello vuoto).

**Attenzione.** Se `quiz_chiavi.json` esiste, `genera` si ferma: codici nuovi renderebbero incorreggibili i quiz stampati. Si rigenera solo cancellando `varianti/` e `stampa/` prima della stampa.

**Guida.** [quiz.md §1–3](../verifiche-mat-fis/references/quiz.md).

### `correggi-quiz`

**Scopo.** Corregge i quiz con calcolo deterministico e produce le statistiche.

**Con scansioni** (facoltativo): `quiz.py leggi` legge i fogli con OpenCV in locale, `quiz.py rivedi` apre l'editor nel browser (`127.0.0.1`), attendi la conferma del docente e usa `quiz.py correggi` con `--revisione-confermata`.

```sh
python3 scripts/quiz.py leggi NN_NOME
python3 scripts/quiz.py rivedi NN_NOME [--no-browser]
python3 scripts/quiz.py correggi NN_NOME [--risposte file.ods] [--revisione-confermata]
```

**Lettura.** Ogni risposta riceve uno stato: `ok` (riempimento ≥ 50% e secondo segno < 15%), `proposta` (probabile, da confermare), `annullata` (due cerchi, scritto `*`), `vuota`. Ogni domanda ha una confidenza 0–1; l'editor mostra prima i dubbi maggiori. Rilanciare `leggi` aggiunge solo i file nuovi.

**Output.** `correzioni/risposte_scansioni.ods` (con foglio `Anomalie`), `correzioni/letture/`, `correzioni/quiz_risultati.ods` (Studenti, Domande, Distrattori, Classe), `statistiche/`.

**Voto.** Totale su 1000 e voto in decimi con passo 0,25 e minimo 2, da software ([valutazione.md §6](valutazione.md#6-dal-totale-al-voto)).

**Guide.** [Scansioni](../verifiche-mat-fis/references/quiz_scansioni.md) solo se servono. Con ODS compilato passa agli [esiti](../verifiche-mat-fis/references/quiz_esiti.md).

---

## Elaborati e statistiche

### `correggi`

**Scopo.** Produce **feedback qualitativo** sugli elaborati scansionati: una scheda per studente con che cosa è giusto, che cosa è sbagliato, punti di forza, punti deboli e strategie di miglioramento. **Nessun punteggio, percentuale, livello o voto**, nemmeno in chat o nelle note. Punteggi e voti li decide il docente.

**Prerequisiti.** Registro della versione approvato (serve per sapere che cosa era atteso). Nomi **oscurati** dal docente nelle scansioni e file rinominati con un codice (`S01.pdf`, `S01/` con foto, `S01_1.jpg`) in `consegne/<V>/`.

**Flusso.**
1. Controllo iniziale: codici, pagine, file illeggibili; assegnazione dei codici alle versioni.
2. Lettura delle scansioni (`pdftoppm -r 150`, HEIC → JPG) e analisi per esercizio rispetto alle evidenze del registro.
3. **Taratura** sul primo studente: `fascicolo.py NN_NOME V --scheda S01`; il docente conferma tono e dettaglio.
4. Feedback degli altri in `correzioni/<V>/feedback.json`; `fascicolo.py NN_NOME V --genera-schede` produce le schede PDF di una pagina A4 e il fascicolo.
5. Note in `correzioni/<V>/note_correzione.md`: parti illeggibili, casi da decidere (errore trascinato, metodo alternativo), risposte identiche tra studenti.

**Output.** `correzioni/<V>/`: `correzioni.json`, `feedback.json`, `schede/<codice>.pdf`, `fascicolo/Schede_complete.pdf` e `Schede_complete_fronteretro.pdf`, `note_correzione.md`.

**Guida.** [feedback_elaborati.md](../verifiche-mat-fis/references/feedback_elaborati.md).

### `importa-punteggi`

**Scopo.** Ottiene totali, voti e statistiche a partire dai **punteggi decisi dal docente**, anche per prove corrette con altri strumenti.

```sh
python3 scripts/importa.py prova NN_NOME V consegne/V/punteggi.ods [--formato percentuali|punti]
python3 scripts/importa.py quiz NN_NOME consegne/punteggi.ods [--chiavi quiz_chiavi.json] [--corretta 4 --non-data 1 --errata 0]
```

**Prova scritta.** Il file è una copia del registro approvato (ID evidenza in colonna A, riga 1 intestazioni) con **una colonna per studente** (percentuale 0–100 o punti). Il formato è riconosciuto dai massimi; se ambiguo serve `--formato`. Cella vuota = evidenza non assegnata a quello studente: esclusa dalle statistiche, totale riportato al massimo della prova sulle evidenze assegnate, con avviso.

**Quiz.** Una riga per domanda, una colonna per studente, più una riga «Variante». Con `--chiavi` le celle sono lettere (e si hanno i distrattori), senza chiavi 1/0/vuoto.

Gli studenti diventano A01, A02… e i nomi non sono mai scritti nei risultati. Nelle prove scritte punti, voti e prerequisiti per studente vanno in `correzioni/<V>/`, privata; `statistiche/<V>/` ha solo dati della classe. L'assistente non apre né compila il file dei punteggi.

**Guida.** [statistiche.md §2](../verifiche-mat-fis/references/statistiche.md#2-importa-punteggi).

### `statistiche`

**Scopo.** Lettura delle statistiche anonime di una prova o di un quiz.

**Tabelle** (`statistiche/<tabella>.csv` e `statistiche.md`): `classe` (media, mediana, deviazione, quartili, % sufficienti, affidabilità alpha di Cronbach o KR-20, errore standard di misura), `evidenze` (prove: difficoltà, discriminazione), `domande` e `distrattori` (quiz), `indicatori`, `livelli`, `argomenti`, `distribuzione`. Segnalazioni «rivedere»: discriminazione negativa; domanda raggiunta da meno del 10% o da oltre il 95%. Sotto 20 studenti i dati sono poco attendibili: l'assistente lo dice.

**Guida.** [statistiche.md §1](../verifiche-mat-fis/references/statistiche.md#1-cosa-producono).

### `chiudi-prova`, `report-classe`

```sh
python3 scripts/statistiche.py chiudi NN_NOME    # _storico/storico.csv e storico.ods, fase = chiusa
python3 scripts/statistiche.py report NN_NOME    # report_classe.md accanto alle statistiche
```
`chiudi` è idempotente: richiamarlo aggiorna le righe della stessa prova. `report` elenca livelli, indicatori e argomenti dallo scostamento dall'atteso minore (candidati al recupero, [REGOLA-STA-01](../verifiche-mat-fis/references/regole.md)), le segnalazioni, il confronto fra versioni parallele con la dimensione dell'effetto ([REGOLA-STA-02](../verifiche-mat-fis/references/regole.md)) e, con almeno due prove, l'andamento. Sotto 15 studenti scrive solo un avviso e `chiudi` non registra la versione nello storico. `chiudi` scrive anche `controlli/proposta_revisione.md` per le evidenze segnalate. Nessun nome. Dopo `chiudi` l'assistente propone revisioni di evidenze e domande segnalate.

**Guida.** [statistiche.md §3](../verifiche-mat-fis/references/statistiche.md#3-chiudi-prova-e-report-classe).

---

## Registro online

### `analisi-registro`

**Scopo.** Analizza per studente il CSV **anonimo** di un registro online e produce due ODS: `analisi.ods` (tutti gli studenti più foglio «Classe») e `insufficienti.ods` (solo voto medio ≤ 5,75).

**Che cosa fa.**
1. `registro_online.py analizza CM FILE.csv [--nome sigla="Nome completo"] [--radice DIR]` scrive `registro.csv`, `digest.json`, `analisi.ods`, `insufficienti.ods` in `_registro/<CM>/`. Gli studenti diventano `S01`, `S02`… nell'ordine delle colonne.
2. L'assistente legge **solo** `digest.json` e scrive `testi.json` con forza, debolezza e consigli per codice (senza voti, percentuali o giudizi sintetici).
3. Rilancia `analizza CM` per inserire i testi.

**Regole di calcolo (software).** Voto medio pesato su peso prova; fra prove con lo stesso titolo vale la più recente; argomento/indicatore debole sotto il 60%, forte da 80%; insufficiente con voto medio ≤ 5,75.

**Guida.** [analisi_registro.md §1–3](../verifiche-mat-fis/references/analisi_registro.md).

### `recupero-personalizzato`

**Scopo.** Prove di recupero da **90 minuti** sugli obiettivi minimi: ogni studente svolge solo gli esercizi dei suoi argomenti insufficienti, simili a quelli già assegnati.

**Che cosa fa.**
1. `registro_online.py gruppi CM`: raggruppa gli studenti con gli stessi argomenti, assegna una versione `REC1_<ARGOMENTI>` e scrive `gruppi_recupero.json` (senza codici).
2. `registro_online.py fonti CM`: elenca in `fonti_recupero.json` le evidenze delle prove già assegnate per ogni argomento; gli abbinamenti incerti si confermano col docente.
3. L'assistente propone blocchi di esercizi di livello 1 e accessi `1A`/`2A`, riscritti con dati nuovi, con tempi stimati; il docente conferma.
4. Si compone ogni versione con **90 minuti disponibili**, di più se gli argomenti non ci stanno, e stima indipendente in una nuova cartella `NN_RECUPERO_<CM>`; scaletta, approvazione, TeX come per `recupero`. Registro e correttore solo su richiesta.

L'ID dice solo gli argomenti: l'assistente non dice quale studente ha quale versione.

**Guida.** [analisi_registro.md §4](../verifiche-mat-fis/references/analisi_registro.md#4-recupero-personalizzato).

---

## Aiuto

### `aiuto`

Mostra i comandi pertinenti al contesto. Su richiesta compila una **sintesi stampabile** di una pagina (`article`, A4, 11 pt) del flusso: contesto, versione di base, supporti, approvazioni, generazione, prove adattate, calcoli, revisioni. File in `_sintesi/`. Guida: [generatore.md](../verifiche-mat-fis/references/generatore.md#sintesi-stampabile).
