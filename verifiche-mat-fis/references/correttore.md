# Correttore

## 1. Generazione e consegna

Usa `genera-correttore` anche per aggiornare una soluzione esistente. `rigenera-correttore` è un sinonimo.

1. Leggi `stato` e il registro effettivo. Se manca o è cambiato, fermati ai [controlli del registro](registro_ods.md#1-registro-ods-prima-del-latex). Riallinea prima la versione di base e chiedi conferma per ogni revisione interessata.
2. Per la prima stesura o cambi di metodo genera lo scheletro con `python3 scripts/correttore.py NN_NOME V --scheletro` e riempi i `testo` dei passaggi nel [formato della soluzione](soluzione.md). Applica le note didattiche ai passaggi, aggiorna riferimenti, calcoli e copertura. Se cambiano solo i massimi, conserva i passaggi verificati. Aggiorna `revisione_registro` solo dopo questi controlli. Lo script riporta le note nel solo documento docente.
3. Con LaTeX e Poppler esegui una volta `python3 scripts/compila.py correttore NN_NOME V --classe medio` col livello della classe dichiarato. Aggiungi `--livelli` e `--svolgimento` solo su richiesta. Il comando valida, compone, controlla i numeri e pubblica insieme i PDF verificati.
4. Senza LaTeX usa `python3 scripts/correttore.py NN_NOME V` con le stesse opzioni facoltative, poi `python3 scripts/calcoli.py lint NN_NOME V`. Consegna solo i sorgenti. Per TeX preesistente senza soluzione strutturata usa [risultati-correttore](calcoli.md). Per il laboratorio segui la [griglia autonoma](criteri_fisica.md#laboratorio-di-fisica-classi-15).

### Documenti LaTeX

Il [template docente](../assets/correttore_template.tex) fornisce macro, box, colori e legenda. Riporta il testo effettivo della prova, il registro raggruppato per esercizio e argomento e i riepiloghi per esercizio, indicatore e argomento. Escludi riepiloghi per punto, tabelle di conversione e campi per percentuali o punti ottenuti. Ogni esercizio inizia su una nuova pagina. L'ultima pagina riassume i risultati attesi ([COR-08](regole.md#regola-cor-08--pagina-finale-dei-risultati-attesi)); nel TeX scritto a mano aggiungila tu. Ogni evidenza ha una sola intestazione con ID, sigla colorata e azione, poi passaggi, livelli confermati e criteri specifici. I colori sono riservati agli indicatori. Usa nero, grigi o viola per le figure. Nei riquadri centra i grafici con `\begin{center}\ris{chiave}\end{center}`. Per le figure fuori dai riquadri usa l'ambiente `grafico`. Controlla la posizione nel PDF e consulta l'asset per le macro.

Riporta nel testo dell'esercizio la figura della versione effettivamente assegnata. Genera con `calcoli/` ogni grafico o schema quantitativo aggiunto nello svolgimento e inseriscilo con `\ris{chiave}` ([figure](figure.md#versioni-e-correttori)).

### Svolgimento studenti

Il [template studenti](../assets/svolgimento_studenti_template.tex) usa i passaggi comuni per esercizio e punto. Copri dati, strategia, formule, condizioni, sviluppi, motivazioni essenziali, grafici, unità e risultati. Basta un percorso lecito completo, con gli eventuali secondi metodi chiesti dalla traccia. Escludi note docente, errori tipici, riferimenti, colori e metadati valutativi. Per un font concordato applica le [regole LaTeX](latex.md#compilazione).

Controlla PDF e testi estratti. Collega i file, indica totali per indicatore e scelte aperte.

## 2. Checklist di consegna

- Testo, contesto e argomenti del docente acquisiti; tutti i punti risolti e calcoli ripetibili conservati.
- Da 1 a 50 evidenze per versione, campi validi, ID consecutivi e mappa delle revisioni, un indicatore e una sigla argomento per evidenza, massimi interi positivi (totale libero).
- Nessuna duplicazione; riepiloghi per esercizio, indicatore e argomento coerenti; punti forniti o eliminati escluse dalle scelte autonome valutate.
- Livelli specifici (solo se richiesti, [REGOLA-COR-03](regole.md#regola-cor-03--livelli-osservabili-e-errori-tipici-facoltativi)), azioni in terza persona, errore trascinato ([COR-02](regole.md#regola-cor-02--dipendenze-ed-errore-trascinato)) e alternative verificate a due vie ([COR-01](regole.md#regola-cor-01--metodi-alternativi-verificati)) applicati. Nessuna pagina di istruzioni ([COR-04](regole.md#regola-cor-04--nessuna-pagina-di-istruzioni)).
- Se c'è lo svolgimento: matrice di copertura allineata a richieste, evidenze e passaggi; nessuna valutazione o spiegazione mancante.
- Registro della revisione approvata riletto e controllato, note conservate, derivati riallineati e approvazioni distinte rispettate.
- Documenti conformi ai vincoli LaTeX del §1 e di [latex](latex.md), prosa rivista secondo SKILL.md, compilazione e PDF controllati oppure limite dichiarato.
- Calibrazione concreta controllata solo se il docente la chiede.
