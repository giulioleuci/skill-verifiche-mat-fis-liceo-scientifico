# Verifica parametrica sulle rette

Prova di 45 minuti con `scripts/rette.py`; per le altre prove vale il [generatore](generatore.md).

## Verifica parametrica sulle rette

`scripts/rette.py` propone una prova di 45 minuti sulla retta nel piano cartesiano. Comprende verifica di appartenenza, intersezione, punto medio ed equazione di una retta. Il docente conferma che questi contenuti sono stati svolti, indica il livello della classe e sceglie la griglia. Il modello prevede la calcolatrice scientifica e richiede la scelta esplicita di omettere supporti aggiuntivi e risultati intermedi. Per altre scelte si applica il flusso ordinario.

Nella radice delle prove, usa la cartella creata da `cartelle.py nuova RETTE --tipo prova`. Nei comandi seguenti sostituisci `scripts/` con il percorso alla skill e `01_RETTE` con il nome effettivo.

```sh
python3 scripts/rette.py proponi 01_RETTE A --classe medio --griglia nessuna --senza-supporti
# Dopo aver mostrato e confermato la scaletta, comprensiva delle consegne
python3 scripts/progetto.py approva 01_RETTE A scaletta --conferma "<parole del docente>"
python3 scripts/rette.py genera 01_RETTE A
# Dopo aver mostrato e confermato il registro ODS
python3 scripts/progetto.py approva 01_RETTE A registro --conferma "<parole del docente>"
python3 scripts/rette.py correttore 01_RETTE A
```

- Solo per versioni parallele usa `--base A --seme 12`. Verifica il carico e ristima dalla proposta. I 45 minuti indicano la disponibilità.
- Per la prova ridotta, proponi `A_TEMPO` con `--base A --ridotta`. La versione prevede 35 minuti disponibili e omette l’ultima verifica di appartenenza, che ripete la prima. Conserva gli ID delle evidenze comuni e ricalibra le quote sui 1000 punti con aritmetica intera. Il docente conferma la durata e l’equivalenza didattica.
- Per ogni derivata usa il livello e la griglia della versione di base, poi ripeti le approvazioni della singola versione. Approva gli adattamenti dopo versione di base e versioni parallele.
- `correttore` usa il registro approvato. Aggiungi `--svolgimento` solo su richiesta. Dopo modifiche ai massimi o note da riportare nel documento, ripeti l’approvazione del registro e rilancia lo stesso comando. Se la nota cambia il metodo risolutivo o sono cambiate le azioni valutate, aggiorna la soluzione con il [flusso ordinario](correttore.md).

I risultati esatti da `rette.py` sono in `calcoli/risultati_<V>.json`, separati per versione. I dati scelti sono nel progetto.
