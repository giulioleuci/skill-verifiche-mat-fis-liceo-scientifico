# Grafici e figure per prove e correttori

Usa una figura per fornire dati, mostrare la relazione tra elementi del problema o rendere riconoscibile una situazione concreta. Collocala accanto alla consegna a cui serve. Ripeti nel testo i dati essenziali, salvo quelli che la consegna chiede di ricavare dalla figura.

| Contenuto | Strumento | Indicazioni |
|---|---|---|
| Campanile, ombra o figure geometriche | TikZ | Disegna terreno, oggetti e riferimenti. Per triangoli, poligoni, cerchi e solidi, costruisci i punti a partire dai dati. Segna angoli, congruenze, parallelismi e perpendicolarità già forniti dalla consegna. |
| Piantina o planimetria | TikZ oppure Inkscape per l'illustrazione | Usa la stessa scala sui due assi quando le distanze devono essere confrontabili. Indica la scala se lo studente deve misurare sul disegno. |
| Bicicletta, ruota, puleggia o carrello | Inkscape per la sagoma, TikZ per lo schema geometrico | Mostra i componenti pertinenti. Aggiungi centro, raggio, punto di contatto, verso o vettori solo se sono dati della consegna. |
| Funzione, serie di misure o grafico di laboratorio | PGFPlots oppure Matplotlib per grafici prodotti da Python | Indica grandezze, unità, scale e serie. Spezza le curve in intervalli in corrispondenza delle discontinuità. Mostra le barre d'incertezza quando sono pertinenti ai dati. |

Per la stampa usa nero, grigi leggibili, tratteggi e marcatori distinguibili. Nei grafici indica il verso degli assi quando serve e usa la virgola decimale nelle etichette. Per uno schema con proporzioni illustrative scrivi «schema non in scala» se le proporzioni potrebbero essere interpretate come dati. Quando si deve misurare sulla carta, controlla la scala del PDF e la stampa al 100%. Verifica a dimensione finale che etichette, frecce e quote siano leggibili e che nessun elemento riveli il risultato da determinare.

## Schemi di meccanica

- **Piani orizzontali e inclinati.** Fai aderire blocchi e palline alla superficie. Indica se il piano è liscio o scabro; usa un tratteggio sulla superficie di contatto quando aiuta a distinguere tratti in cui cambia l'attrito. Per un piano inclinato, disegna l'angolo tra la superficie e l'orizzontale.
- **Molle, carrucole e fili.** Mostra i punti di ancoraggio, disegna la molla a zig zag lungo il proprio asse e traccia il filo teso lungo tratti rettilinei e archi tangenti alle gole delle carrucole. Nelle combinazioni con carrucole mobili segui il filo da un estremo all'altro: numero di rami e attacchi devono corrispondere al testo.
- **Palline, blocchi e massette.** Distingui gli oggetti per forma o etichetta. Rendi visibili i punti di contatto e di sospensione. Se conta la posizione del centro, per esempio nel rotolamento, segnala il centro e tienilo alla distanza corretta dal piano.
- **Diagrammi delle forze.** Nel correttore mostra un corpo isolato per volta quando serve alla soluzione. Applica le frecce ai punti pertinenti e verifica versi e componenti. Nella verifica includi le forze e gli assi solo se sono dati o supporti previsti: se trovare il verso dell'attrito è parte del compito, lo schema iniziale mostra soltanto corpo, superficie e dati.

Il [frammento TikZ del piano scabro](../assets/figure/piano_carrucola.tex) combina piano inclinato, blocco, molla, filo, carrucola e massetta appesa. Carica le librerie TikZ `angles`, `quotes`, `patterns` e `decorations.pathmorphing` nel preambolo del documento che lo include.

## Sorgenti e compilazione

- **TikZ e PGFPlots.** Usa TikZ per disegni da modificare insieme alla traccia. Se usi PGFPlots nella prova, aggiungi nel preambolo `\usepackage{pgfplots}` e `\pgfplotsset{compat=1.16}`, già presenti nei template di correttore e svolgimento. Usa `axis equal image` quando ti serve la stessa scala sui due assi. Per le misure riusa `calc_lab.tikz_dati`, per le funzioni `calc_mat.tikz_funzione`. [Manuale PGFPlots](https://tikz.dev/pgfplots/).
- **Inkscape.** Conserva il disegno modificabile in SVG e produci il PDF prima di compilare. Dalla cartella `calcoli/figure/` esegui `inkscape carrelli_A.svg --export-area-drawing --export-filename=carrelli_A.pdf`. [Inkscape da riga di comando](https://wiki.inkscape.org/wiki/Using_the_Command_Line).
- **Matplotlib.** Usa i dati già verificati e salva il grafico con `fig.savefig(percorso_pdf, bbox_inches="tight")`, con estensione `.pdf`. Imposta etichette e unità nello script e mantieni il sorgente in `calcoli/`. [Matplotlib savefig](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html).

Tieni gli allegati in `calcoli/figure/`, con nomi che identificano esercizio e versione quando il contenuto dipende dalla versione. Da un sorgente in `prove/` o `correttori/` includi il PDF con `\includegraphics[width=.55\linewidth]{../calcoli/figure/carrelli_A.pdf}`. Puoi includere un frammento TikZ con `\input{../calcoli/figure/planimetria_A.tex}`. Usa `\linewidth` per dimensionare nel riquadro effettivo e colloca la figura vicino alla consegna con `\begin{center}…\end{center}`. Consegna insieme al TeX le dipendenze che esso include, mantenendo i percorsi relativi. La compilazione usa il PDF già esportato. Se il programma locale scelto manca, usa un disegno TikZ quando la figura si può riprodurre fedelmente.

## Versioni e correttori

1. Prepara la figura dopo la scaletta approvata. Se contiene punti, misure o curve, genera le coordinate dagli stessi dati che lo script usa per verificare la versione. Controlla la corrispondenza tra traccia, figura e dati.
2. Nella versione riusa solo le figure compatibili con i nuovi dati. Rigenera quelle che cambiano e controlla che scale, etichette e dettagli visivi richiedano un lavoro di lettura comparabile.
3. Riusa nel testo del correttore la figura assegnata. Se lo svolgimento ha bisogno di mostrare costruzioni, curve o quote calcolate, genera da `calcoli/` un frammento LaTeX o un PDF distinto. Registra il frammento o la chiamata a `\includegraphics` con `ris.tex` e inseriscilo con `\ris{chiave}`. Applica i [controlli dei calcoli](calcoli.md#1-flusso) e controlla il PDF anche nei riquadri più stretti.
