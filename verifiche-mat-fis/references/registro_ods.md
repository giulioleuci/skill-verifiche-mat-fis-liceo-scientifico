# Registro ODS delle evidenze

Costruzione, controlli e aggiornamento del registro ODS; vedi [registro_evidenze](registro_evidenze.md) per evidenze, pesi e livelli.

## 1. Registro ODS prima del LaTeX

Prepara e mostra al docente `registri/registro_<V>.ods` (partendo da `registri/evidenze_<V>.json`), una riga per evidenza. In chat collega il file, mostra i riepiloghi di `check` per esercizio, indicatore e sigla, le modifiche e le scelte aperte. Offri la calibrazione Base come controllo facoltativo (§10). Campi:

`ID evidenza`, `Descrizione evidenza`, `Esercizio`, `Indicatore`, `Sigla argomento`, `Max`, `Sigla prerequisito`, `% esercizio`, `% verifica`, `Punto/gruppo`, `Nome completo argomento`, `Livello`, `Minimo`, `Note utente`. `Minimo` è «sì» o «no» ([REGOLA-MIN-01](regole.md#regola-min-01--obiettivi-minimi-almeno-il-60-del-totale)); manca nei registri precedenti e vale «no». `Sigla prerequisito` è facoltativa ([REGOLA-PRE-01](regole.md#regola-pre-01--sigla-prerequisito)). Trova i campi per intestazione, anche nei vecchi registri senza celle unite.

Lo script calcola `% esercizio` e `% verifica` dal `Max` sul totale corrispondente. Escludile dal JSON. Gli arrotondamenti all'intero possono dare somme diverse da 100.

Lascia vuota `Note utente` per il docente. Delega ordine, celle unite e compatibilità storica a `registro_evidenze.py`.

Dalla radice della skill (richiede `odfpy`):

| Comando | Effetto |
|---|---|
| `python3 scripts/registro_evidenze.py write NN_NOME V --classe medio` | Crea `registri/registro_<V>.ods` da `registri/evidenze_<V>.json`; rifiuta destinazioni esistenti. |
| `python3 scripts/registro_evidenze.py check NN_NOME V --classe medio` | Valida schema, campi, totale, livelli e regole didattiche e stampa i riepiloghi per esercizio, indicatore, sigla argomento e livello. |
| `python3 scripts/registro_evidenze.py write NN_NOME V --classe medio --griglia fisica` | Solo per le griglie d'esame su richiesta (`matematica`, `fisica`, `mista`): impone i massimi per indicatore: matematica ANA 250, IND 300, SVI 250, ARG 200; fisica e mista ANA 250, SVI 300, DAT 250, ARG 200. `check` e `update` accettano la stessa opzione; senza, IND o DAT rilevano la griglia. |
| `python3 scripts/registro_evidenze.py update NN_NOME V --classe medio` | Conserva la nota se cambia solo il massimo. Blocca conflitti, eliminazioni e cambi di azione. |

Se cambiano esercizio, punto, indicatore, argomento o descrizione di una riga annotata, mostra prima e dopo. Proponi la destinazione da `derivazioni_<V>.json`. Lascia intatto ODS. Dopo decisione esplicita ripeti `update` con `--nota E05=E07` per ogni spostamento. Controlla la corrispondenza.

Mostra il file validato. Dopo consenso esplicito esegui `progetto.py approva NN_NOME V registro --classe medio --conferma "<parole del docente>"` con il livello dichiarato. Gli avvisi sul bersaglio consentono di proseguire. Errori di schema, massimi, totale bloccano; le quote dei livelli sono avvisi. Correggi e chiedi conferma della revisione. Per la sola composizione passa a [genera-correttore](correttore.md).

Chiedi nello stesso turno se mostrare i livelli osservabili nel correttore. Registralo per versione. Includili solo su richiesta. Mantieni i criteri interni.

## 2. Versione di base, versioni parallele e adattate

Fai approvare prima i registri standard e delle file ordinarie. Poi riprendi metodi, criteri e preferenze per gli adattamenti. Richiedi una conferma distinta. Accetta conferme comuni solo per registri identificati della stessa fase. Puoi generare la versione di base appena approvato.

Applica i criteri comuni per [versioni e prove adattate](generatore.md#5-versioni-parallele). Segui il testo ricevuto senza riscriverlo: se non mantiene gli stessi argomenti verificati, difficoltà e profondità della versione di base, segnala il conflitto e chiedi come riallinearlo prima di procedere. Confronta punti mantenuti, modificati e assenti, escludi le evidenze delle punti eliminati e ricontrolla le quote di ogni versione (il totale è libero; le azioni mantenute conservano i punti). Non penalizzare misure dispensative o attività non necessarie; segnala l'effetto degli strumenti compensativi sulle azioni osservabili. Il confronto automatico non certifica l'equivalenza didattica.

Ogni versione ha i propri file con suffisso `_<V>` ([cartelle](cartelle.md#2-percorso-non-quiz-tipo-prova)): registro in `registri/`, correttore ed eventuale svolgimento in `correttori/`, senza sovrascrivere altre versioni; gli aggiornamenti sono espliciti e non sovrascrivono silenziosamente dati precedenti. Mantieni gli ID delle evidenze corrispondenti, registra accorpamenti e separazioni e conserva l'associazione fra punti. Per BES, inclusi DSA, usa la denominazione prove adattate, acquisisci insieme al testo formulario o mappa concettuale concordati e chiedi se ne servono di specifici, senza modificare difficoltà, argomenti e profondità. Per dislessia dichiarata chiedi, se non già deciso, se usare OpenDyslexic per il solo testo dello svolgimento studenti; attendi la risposta e verifica motore e font. Il correttore docente conserva il motore ordinario.
