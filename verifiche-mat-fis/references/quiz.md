# Quiz a scelta multipla

Applica la [tabella privacy](cartelle.md#5-privacy) prima di aprire file.

Flusso per i comandi `quiz` e `correggi-quiz`. Il quiz è una prova a sé: non usa il registro delle evidenze. Gli indicatori ANA/SVI/ARG/COM sono facoltativi (vedi §1 bis). Le risposte possono arrivare da scansioni dei fogli risposte ([scansioni](quiz_scansioni.md)). Lo script è `scripts/quiz.py` (solo `openpyxl`), adattato da <https://github.com/giulioleuci/multiple-choice-randomizer-latex> (GPL-3.0).

## 1. Domande

Usa il file ODS definitivo del docente, della banca o di `quiz-domande`. Un foglio è una domanda; ogni riga valida del foglio è una sua versione alternativa, e ogni variante ne estrae una. Colonne:

- obbligatorie: `Testo della domanda`, `Risposta corretta`, almeno una `Alternativa N`;
- facoltative: `Numero Colonne Alternative`, `Punteggio corretta`, `Punteggio non data`, `Punteggio errata` (sovrascrivono i valori predefiniti per quella riga), `Indicatore` (ANA, SVI, ARG o COM), `Alternative fisse` (vuota = si mescola tutto; `tutte` = ordine come scritto nelle colonne; un numero N = le ultime N colonne restano in fondo nell'ordine scritto, le altre si mescolano: `1` per «nessuna delle precedenti», `2` per «tutte le precedenti» seguita da un'altra alternativa fissa). Con questa colonna la risposta corretta deve comparire anche fra le colonne `Alternativa`, altrimenti lo script si ferma.

Testi e alternative sono LaTeX (matematica tra `$...$`, `\um{valore}{unità}`, `\%`). Un `%` senza `\` cancellerebbe il resto della riga senza errori: lo script si ferma e indica foglio e riga. Al massimo 10 alternative per domanda (A–J).

## 1 bis. Indicatori

`Indicatore` è per riga: versioni diverse della stessa domanda possono avere indicatori diversi. Se la colonna è usata, ogni riga valida deve averlo (errore altrimenti). Senza la colonna il quiz funziona come prima.

- **Vincolo**: in ogni variante la quota di punti massimi per indicatore è identica (stesso peso su 1000). È ciò che fa coincidere sempre il voto dagli indicatori con quello dai punti: `Σ punti_ind / max × 1000` = `punti / max × 1000`. Con `--pesi ANA=250,SVI=400,ARG=200,COM=150` (somma 1000) la quota è imposta; senza, si usa il profilo più frequente tra i candidati della prima variante. Se nessuna combinazione lo rispetta, lo script si ferma e dice quale quota non è raggiungibile.
- **Scelta delle varianti**: tra le combinazioni valide si ruotano le versioni delle domande e si garantisce l'unicità. Solo se il vincolo sugli indicatori non è altrimenti raggiungibile la rotazione viene ignorata (con avviso). È campionamento (200 + 2000 tentativi), non ricerca esaustiva.
- **Punteggio**: `punti_ind = punti_ottenuti_ind / massimo_totale_della_variante × 1000`. Il totale è su 1000 e il voto in decimi usa `conversione_voto.voto` (passo 0,25). `correggi` verifica per ogni studente che il voto dagli indicatori e quello dai punti coincidano.

## 2. Parametri da chiedere

Riepiloga i valori predefiniti e chiedi insieme i soli parametri mancanti che richiedono una decisione. Numero di varianti (predefinito 2), eventuali pesi per indicatore, punti per risposta corretta, non data ed errata (predefiniti 4, 1, 0), punti per risposta **annullata** (due cerchi, `--annullata`; predefinito come non data) ed eventuale **punteggio minimo** del quiz (`--minimo`, predefinito nessuno: con `--errata` negativa evita totali negativi; con gli indicatori il totale è portato al minimo e i punti per indicatore scalano in proporzione, così il voto dagli indicatori coincide ancora con quello dai punti), soglia di sufficienza (predefinita 0,58, ereditata dal progetto originale: vale solo per il flag «sufficiente» delle statistiche; per i voti usa la [griglia ufficiale](griglia_valutazione.md)). Non chiedere dati personali.

## 3. Generazione

Per ODS del docente, banca e `quiz-domande` usa sempre `domande/domande.ods` definitivo. Esegui `domande_foglio.py check NN_NOME` e `domande_foglio.py anteprima NN_NOME`. Mostra il PDF e la [stima per versione](generatore.md#stima-dei-tempi). Attendi la conferma esplicita delle domande effettive, distinta dalla scaletta. Solo allora esegui `domande_foglio.py approva NN_NOME`. Registra così impronte del foglio e del PDF in `progetto.json`. Se cambia il file riparti dal controllo. Conserva le chiavi già prodotte.


```
python scripts/quiz.py genera NN_NOME --varianti 4 [--corretta 4 --non-data 1 --errata 0 --annullata 0 --minimo 0 --soglia 0.58]
```

Legge `domande/domande.ods` e scrive ([cartelle](cartelle.md#3-percorso-quiz-tipo-quiz)): in `varianti/` `quiz_<codice>.tex` e `.pdf` per variante (con foglio risposte), `quiz_<codice>_A3.pdf` (solo con 3 o più pagine: fascicolo A3 orizzontale, due pagine A4 per facciata, pagine bianche fino a multiplo di 4; stampa fronte-retro con ribaltamento sul lato corto, piega e pinzatura al centro), `quiz_chiavi.json` (usato dalla correzione) e `quiz_chiavi.ods` (chiavi, solo docente); in `stampa/` `quiz_stampa.pdf` (un solo file con tutte le varianti in ordine, A3 dove previsto, pronto per la stampa); in `correzioni/` `risposte_studenti.ods` (modello vuoto). Se `quiz_chiavi.json` esiste già, `genera` si ferma: codici nuovi renderebbero incorreggibili i quiz stampati; se le varianti non sono ancora state stampate, il docente può cancellare `varianti/` e `stampa/`. Lo script pubblica le varianti dopo aver compilato i PDF e preparato la stampa unica. In caso di errore LaTeX conserva il `.log` in `controlli/`. Correggi il testo e rilancia nella stessa cartella. Se il docente ha già compilato `risposte_studenti.ods`, il file viene conservato. Ordine delle domande e delle alternative cambia a ogni variante; il modello è [quiz_template.tex](../assets/quiz_template.tex), derivato dal modello canonico.

Regole del foglio studente:

- niente titolo, materia o versione; in intestazione, su ogni pagina, i punteggi per risposta corretta, non data ed errata;
- **deroga ai soli quiz**: la variante è identificata da un codice anonimo di 4 caratteri (per esempio `K7Q2`) in intestazione a destra e nel QR del foglio risposte. Non rivela l'ordine né la versione;
- **foglio risposte in ogni variante**, in coda all'ultima pagina delle domande se lo spazio basta (altrimenti su una pagina propria): per ogni domanda i cerchi A, B, C... (solo le alternative esistenti), quattro quadrati neri agli angoli (guide per il software), QR con il codice, casella per cognome e nome. Lo studente **annerisce** il cerchio scelto; per **annullare** una risposta ne annerisce due o più; **nessuna correzione**: cancellature, bianchetto o cerchi anneriti in parte possono rendere la domanda non data (la lettura propone una risposta quando il segno è chiaro, ma il docente la rivede); Con penna nera o blu;
- **pagine pari**: il PDF di ogni variante ha un numero pari di pagine per la stampa fronte-retro: se il foglio risposte entra in fondo all'ultima pagina delle domande non occupa pagine proprie, altrimenti va su una pagina nuova; se il totale è dispari si aggiunge una pagina bianca in fondo. Lo script lo verifica e segnala «DISPARI». Il foglio è alto quanto serve (circa 15 cm per 25 domande a 4 alternative); con più di 24 righe per colonna (circa 70 domande a 4 alternative) non basta e lo script si ferma. I quadrati di riferimento si trovano per geometria, quindi la lettura funziona anche se il foglio è a metà pagina; i quiz già stampati col foglio a pagina intera restano leggibili.
- la geometria dei cerchi è salvata in `quiz_chiavi.json`: stampa e lettura usano gli stessi numeri, quindi non rigenerare le varianti dopo la stampa;
- compilazione in due passate con `pdflatex` (la numerazione `Pagina x di y` lo richiede; pacchetto `qrcode`). Con `--no-pdf` scrive solo i `.tex`.

Prima della consegna controlla il testo estratto dal PDF e consegna i PDF più il file delle chiavi al docente.
