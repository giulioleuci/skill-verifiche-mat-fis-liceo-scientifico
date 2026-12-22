# Soluzione condivisa

Scrivi `correttori/soluzione_<V>.json` con i soli contenuti da redigere. Il registro approvato fornisce ordine, titoli delle azioni, indicatori, argomenti, punti, massimi e note del docente. La fonte della revisione è `versioni.<V>.approvazioni.registro.revisione` del progetto.

| Campo | Contenuto |
|---|---|
| `revisione_registro` | Oggetto `sha256` e `contesto` della revisione approvata. |
| `argomenti` | Facoltativo: sottotitolo del correttore, senza materia, classe o livello. |
| `materia`, `classe` | Intestazione del solo svolgimento studenti. |
| `esercizi` | Oggetto ordinato per numero. Per ciascun esercizio, `titolo`, `testo` della prova (frammento LaTeX) e `punti`. |
| `punti` | Oggetto con una chiave per punto (`a`, `b`, … oppure `intero`). Il valore associa gli ID univoci dei passaggi ai loro frammenti LaTeX, nell'ordine dello svolgimento. Usa `\ris{chiave}` per i risultati, formule e grafici verificati. |
| `evidenze` | Oggetto per ID del registro. Ogni voce contiene `passaggi` (ID dei passaggi che spiegano l'azione). Facoltativi `titolo` (frammento LaTeX che sostituisce la descrizione del registro in tabella e riquadro: usalo per la matematica nei titoli; il registro resta invariato e approvato), `passaggi_docente` (aggiunte al percorso o azioni trasversali), `criteri` (rimandi), `metodi` e `alternative` con `verifica_alternative` ([REGOLA-COR-01](regole.md#regola-cor-01--metodi-alternativi-verificati)), `dipende_da` (lista di `{evidenza, regola}`, [COR-02](regole.md#regola-cor-02--dipendenze-ed-errore-trascinato)), `errori_tipici` (facoltativi, [COR-03](regole.md#regola-cor-03--livelli-osservabili-e-errori-tipici-facoltativi)) e `livelli` ([descrittori](registro_evidenze.md#5-livelli-osservabili)). Per le evidenze trasversali, fornisci le azioni osservabili in `passaggi_docente` e collega i passaggi rappresentativi per la copertura. |
| `griglia` | Solo per esplicitare la griglia concordata, in particolare `mista` per la dicitura DAT propria della prova integrata. |

Usa un passaggio per azione. Descrivi una sola volta gli aspetti condivisi e richiama la scelta o l'errore nel punto pertinente. Le note del registro sono riportate automaticamente. Nel registro usa il testo per le descrizioni e le note, con formule in `$...$` ove necessario; se il registro deve restare testo semplice, metti la versione con matematica in `evidenze.<ID>.titolo`. Se una nota richiede un cambiamento didattico, applicalo anche ai passaggi o criteri pertinenti.

Su richiesta `--livelli` richiede cinque stringhe ordinate (non raggiunto, iniziale, base, intermedio, avanzato). Solo iniziale e intermedio possono essere vuote. `--svolgimento` produce anche [copertura](progetto.md#matrice-di-copertura).

[Composizione e consegna](correttore.md).
