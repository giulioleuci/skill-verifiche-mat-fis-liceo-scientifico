# Analisi del registro online e recuperi personalizzati

Due comandi in sequenza: `analisi-registro` (CSV del registro → Excel per alunno e Excel dei soli insufficienti) e `recupero-personalizzato` (Excel degli insufficienti → prove di recupero da 90 minuti, un gruppo di esercizi per alunno). Lo script è `scripts/registro_online.py`; i file stanno in `_registro/<CM>/` nella radice ([cartelle §4](cartelle.md#4-radice)), con `CM` = classe_materia in maiuscolo (`3A_MAT`, `4B_FIS`). Un CSV per coppia classe-materia.

## 1. Privacy

Il CSV è **anonimo**: una colonna per alunno, nessuna intestazione con nomi (come `esempi/generatori/registro_3A_MAT.csv`). Gli alunni diventano `S01`, `S02`... **nell'ordine delle colonne**: la tabella codice → alunno resta al docente, fuori dal contesto. Se vedi un nome nel CSV, in un file o in chat: fermati, non trascriverlo e chiedi di rimuoverlo. Nel contesto entrano solo `digest.json` (codici, argomenti, indicatori) e i gruppi di argomenti (senza codici): non aprire `analisi.xlsx` né `insufficienti.xlsx` oltre al necessario. `_registro/<CM>/` ha un `.gitignore` che esclude tutto: una riga per alunno è un dato personale anche senza nome ([cartelle §5](cartelle.md#5-privacy)).

## 2. Formato del CSV

Colonne fisse fino a «Quota individuale» (tipo riga, ID prova, prova, evidenza, indicatore, argomento, data, peso prova, peso evidenza in punti), poi una colonna per alunno. Righe: `Scritto` (intestazione della prova), `Evidenza` (quota 0-100 di ogni alunno; vuoto = assente), `Stato recupero`, `Voto finale` (in decimi), `Orale` (voto in centesimi: 68 = 6,8). Decimali con la virgola, pesi in percentuale.

Regole di calcolo (software, nessun giudizio dell'agente; i dati sono i punteggi e i voti decisi dal docente):

- **Voto medio**: media dei voti degli scritti e degli orali pesata con «Peso prova». Fra prove con lo stesso titolo (un recupero dopo la prova) per ogni alunno vale **la più recente svolta**, anche per gli argomenti e gli indicatori. Il docente può cambiare il voto medio nel file.
- **Argomento o indicatore**: percentuale dei punti delle evidenze valide, pesata con i punti di ogni evidenza. Debole sotto il 60%, punto di forza da 80%.
- **Insufficiente**: voto medio **≤ 5,75**.
- Nomi degli argomenti: dalle schede in `references/schede/` (colonna «Sigla»). Una sigla assente si segnala: dai il nome con `--nome sigla="Nome completo"` (conservato in `nomi.json`) e chiedilo al docente; una modifica non aggiorna la scheda.

## 3. `analisi-registro`

1. Chiedi radice e `CM` ([cartelle §1](cartelle.md#1-regola)); per la scuola e la classe non servono altri dati.
2. `python scripts/registro_online.py analizza CM FILE.csv [--nome sigla="Nome"] [--radice DIR]`: scrive `registro.csv`, `digest.json`, `analisi.xlsx`, `insufficienti.xlsx`.
3. **Fase LLM.** Leggi `digest.json` e scrivi `_registro/<CM>/testi.json`: `{"S01": {"forza": "...", "debolezza": "...", "consigli": "..."}, ...}` per ogni codice (anche solo alcuni: gli altri restano con l'elenco automatico). Per ogni alunno:
   - `forza`: argomenti e indicatori forti, il tratto positivo dell'andamento o dell'orale rispetto allo scritto;
   - `debolezza`: argomenti e indicatori deboli, cosa lascia pensare la combinazione (per esempio SVI debole con ANA forte: imposta ma sbaglia i calcoli); solo ipotesi sul metodo, non su carattere, impegno o situazione personale;
   - `consigli`: 2-3 azioni concrete e verificabili (esercizi da rifare, abitudini di controllo, cosa ripassare per primo), in frasi dirette.

   Nei testi niente voti, punteggi, percentuali, livelli o giudizi sintetici («insufficiente», «bravo»): sono nel foglio, calcolati da software. Nomi degli argomenti identici a `digest.json`. Dopo la scrittura applica `humanizer:humanizer` se disponibile.
4. Rilancia `analizza CM` (senza `FILE.csv`): l'Excel usa `testi.json`. Controlla che nessuna cella sia vuota per errore e commenta con il docente il foglio «Classe» (argomenti più deboli).
5. Il docente può modificare `analisi.xlsx` e `insufficienti.xlsx` (voto, testi, elenco degli argomenti). Rilanciare `analizza` riscrive entrambi: dopo le modifiche a mano usa solo `gruppi`.

Colonne di «Alunni»: Codice, Voto medio, Punti di forza, Punti di debolezza, Consigli per migliorare, Conoscenze e competenze da recuperare (`CONOSCENZE E COMPETENZE DA RECUPERARE: ` seguito dai nomi completi separati da `, `), medie di scritti e orali, scritti svolti, mancati e insufficienti, interrogazioni, andamento, differenza dalla media di classe, posizione, ANA/SVI/ARG/COM in % dei punti. Il foglio «Classe» ha media, mediana, deviazione, quota di insufficienti e la tabella degli argomenti.

## 4. `recupero-personalizzato`

Obiettivo: prove sugli **obiettivi minimi** di **90 minuti**, con tutti gli argomenti insufficienti della classe, ma ogni alunno svolge solo gli esercizi dei suoi argomenti, il più possibile simili a quelli già assegnati.

1. `python scripts/registro_online.py gruppi CM`: legge `insufficienti.xlsx` com'è (anche modificato), raggruppa gli alunni con gli stessi argomenti, assegna la colonna «Versione recupero» (`REC1`, `REC2`...) e scrive `gruppi_recupero.json` senza codici. Le versioni sono ID neutri: non dire quale alunno ha quale versione né perché. Un alunno senza argomenti riceve un avviso: decidi con il docente.
2. `python scripts/registro_online.py fonti CM`: elenca in `fonti_recupero.json` le evidenze dei registri delle prove ordinarie nella radice (`NN_NOME/registri/registro_<V>.xlsx`, senza adattate né recuperi) per ogni argomento, per sigla o per nome completo. Per gli argomenti senza corrispondenza abbina a mano, con `argomenti_dei_registri`, quello più vicino e **conferma l'abbinamento col docente**. Senza esercizi già assegnati: chiedi al docente il materiale (non inventarlo).
3. Per ogni argomento scegli, fra le prove già assegnate (leggi `prove/prova_<V>.tex` della cartella citata), uno o due **blocchi** di esercizi su obiettivi minimi (livello 1 e accessi `1A`, `2A`), riscritti con dati nuovi e stessa struttura e difficoltà, con un tempo stimato per blocco. Presenta al docente la tabella argomento → blocchi → minuti e attendi la conferma.
4. Componi ogni versione `RECn` con i blocchi dei suoi argomenti per un totale di **90 minuti**: con molti argomenti un blocco ridotto ciascuno (un solo punto minimo), con pochi due blocchi. Se la somma non entra in 90 minuti, dillo e concorda cosa togliere; non superare mai i 90.
5. Flusso di `recupero` ([generatore §6](generatore.md#6-recupero)) per ciascuna versione, in una nuova cartella `NN_RECUPERO_<CM>` (`cartelle.py nuova`, tipo `prova`), `progetto.py versione NN_NOME RECn --durata 90 --font Palatino`: scaletta con tempi per blocco, approvazione, poi LaTeX. Il registro delle evidenze e il correttore (somma 1000) si fanno solo se il docente li chiede; i livelli di difficoltà non valgono per il recupero.
6. Verifica con `verifica-calcoli` ([calcoli](calcoli.md)) ogni risultato numerico o algebrico dei nuovi esercizi. A fine flusso `cartelle.py verifica NN_NOME`.

Per rifare tutto dopo nuove prove: `analizza` con il nuovo CSV, poi di nuovo `gruppi`.
