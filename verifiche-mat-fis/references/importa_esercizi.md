# Importa esercizi da immagini

`importa-esercizi`: da foto, scansioni o schermate di esercizi a prova `.tex` e PDF. Leggi tu le immagini. Cambia solo l'origine delle consegne: scaletta, approvazione, calcoli e generazione sono quelli di ogni prova.

## 1. Prima di aprire le immagini

Chiedi al docente i percorsi e la conferma che le immagini non contengono nomi né altri dati di studenti ([privacy](cartelle.md#5-privacy)). Dato identificativo: fermati senza trascriverlo e chiedi un'immagine oscurata.

Poi crea la cartella (`cartelle.py nuova NOME --tipo prova`) e il brief (`progetto.py brief nuova NN_NOME`, `brief verifica`): livello della classe, durata e le altre decisioni pendenti in un solo turno. Le immagini restano dove sono.

## 2. Trascrizione

- Fedele: testo, dati, unità, numerazione dei punti, formule in LaTeX.
- Parte illeggibile o tagliata: scrivi `[illeggibile]` e chiedila al docente.
- Dato che sembra sbagliato o incoerente: lascialo com'è e segnalalo con la correzione proposta.
- Modifiche per notazione o convenzioni (virgola decimale, unità): elencale, prima e dopo.
- Punteggi, soluzioni e intestazioni presenti nell'immagine restano fuori dalle consegne.
- Esercizi da un libro di testo: ricorda una volta al docente i limiti di riuso.

## 3. Figure

Ridisegna in TikZ quando la figura si riproduce fedelmente ([figure](figure.md)). Altrimenti ritaglia l'immagine in scala di grigi e salvala in `calcoli/figure/` (OpenCV: `cv2.imread(p, 0)[y0:y1, x0:x1]`, `cv2.imwrite`). Controlla il ritaglio aprendolo: leggibile e senza altro testo.

## 4. Scaletta

Segui la [scaletta](generatore.md#2-scaletta): la colonna `Consegna` porta la trascrizione. Obiettivo, sigla, livello, minimo e tempi sono tue proposte. Argomenti ricavati dalle immagini: falli confermare e registrali nel brief. Risolvi ogni esercizio con [script](calcoli.md#1-flusso) prima di mostrare la scaletta.

Sotto il file elenca: parti illeggibili, errori sospetti, modifiche, figure da confrontare con l'originale. Il docente approva dopo il confronto con le immagini. Parti `[illeggibile]` aperte: la scaletta non si approva.

## 5. Generazione

Dopo l'approvazione: [generazione](generatore.md#3-generazione). Poi `prepara-registro` e `genera-correttore` come per ogni prova.
