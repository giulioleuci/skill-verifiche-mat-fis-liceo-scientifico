# Scansioni dei quiz

Applica la [tabella privacy](cartelle.md#5-privacy) prima di aprire file.

## 4. Lettura dei fogli risposte scansionati (facoltativa)

Se il docente fornisce le scansioni o le foto dei fogli risposte (anche i PDF fronte-retro interi: i fogli sono riconosciuti dai quadrati agli angoli), le risposte si leggono con software libero (OpenCV, poppler) e non a occhio. Altrimenti `risposte_studenti.xlsx` lo compila il docente (§5).

```
python scripts/quiz.py leggi NN_NOME
```

Dipendenze: `pip install opencv-python-headless numpy`, `pdftoppm` (poppler). Scansioni a 150-300 dpi, pagina intera, anche storta o capovolta; le foto devono inquadrare i quattro quadrati.

1. Il docente deposita i file in `consegne/`. Esegui solo lo script. Lascia immagini, nomi, fogli e anomalie al docente.
2. **Lettura automatica**: per ogni foglio lo script raddrizza l'immagine con i quadrati, legge il codice dal QR (assegna la variante) e misura il riempimento di ogni cerchio. Con `m1` il riempimento maggiore e `m2` il secondo (soglie in `omr.py`, tarate su scansioni simulate):
   - `ok`: `m1 ≥ 50%` e `m2 < 15%`: risposta certa;
   - `proposta`: risposta probabile da confermare, quando il cerchio annerito supera di 2,5 volte il secondo segno (cancellatura più nuova risposta) oppure c'è un solo segno debole (15-50%);
   - `annullata`: due cerchi anneriti o segni confusi; si scrive `*`;
   - `vuota`: nessun segno (< 15%), cella vuota.
   Ogni domanda ha anche una **confidenza** (0-1): l'editor mostra prima i dubbi maggiori. Un `*` vale non data nella statistica, con i punti di `--annullata`.
3. **Output**: `risposte_scansioni.xlsx` (`ID` S01, S02..., `Nome`, `Codice`, una colonna per domanda; le proposte sono già scritte) con un foglio `Anomalie` (proposte e annullate ancora da rivedere, dal dubbio maggiore; fogli non riconosciuti, codici non letti), e in `letture/`: `Sxx.png` (foglio raddrizzato), `Sxx_nome.png` (ritaglio del nome) e `letture.json` (riempimenti, stati, confidenza: è la fonte da cui l'xlsx deriva). Rilanciato sulla stessa cartella (per esempio con le scansioni arrivate dopo dagli assenti), `leggi` aggiunge solo i file nuovi e rilegge quelli non riconosciuti: la revisione già fatta resta. Per rileggere un file già letto va rinominato.
4. **Revisione nel browser**: `python scripts/quiz.py rivedi NN_NOME` avvia un server locale (`127.0.0.1`, porta casuale, token, nessun dato esce dal PC) e apre l'editor (`assets/rivedi/`, TypeScript compilato in `rivedi.js`; il sorgente si ricompila con `npx -p typescript tsc -p assets/rivedi`, per usarlo non serve). A sinistra i fogli, per primi quelli con più dubbi; al centro la scansione con i cerchi sovrapposti (verde = risposta letta o confermata, ambra = proposta, tratteggio = segno rilevato); a destra il ritaglio del nome con il campo di testo e l'elenco delle domande da rivedere, dal dubbio maggiore (o tutte). Un clic su un cerchio, o le lettere `A`-`J`, imposta la risposta; `0` la svuota, `*` la annulla, `Invio` conferma la proposta; le frecce cambiano domanda e `[` `]` foglio. Le modifiche si salvano da sole in `letture.json` e `risposte_scansioni.xlsx` (via file temporaneo: Ctrl+C non tronca nulla). Il docente può chiudere con Ctrl+C. Se l'xlsx è aperto in Excel, l'editor lo segnala: si chiude Excel e si rifà l'ultima modifica. Le letture si correggono solo nell'editor: le righe già lette, se modificate a mano nell'xlsx, vengono riscritte al salvataggio successivo. Le righe aggiunte a mano (alunno senza scansione, ID nuovo) restano.
5. Il docente confronta nome e ritaglio in locale. Se manca il QR sceglie il codice stampato e verifica i cerchi. Se il codice resta incerto, fermati.
6. **Fermati** finché il docente non conferma la revisione delle anomalie. Se manca il browser lascia il controllo del foglio `Anomalie` al docente. Poi segui [esiti](quiz_esiti.md) con `--revisione-confermata --risposte NN_NOME/correzioni/risposte_scansioni.xlsx`.
