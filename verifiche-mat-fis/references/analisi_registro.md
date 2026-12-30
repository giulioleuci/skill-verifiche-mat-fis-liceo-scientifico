# Analisi del registro online e recuperi personalizzati

Due comandi in sequenza: `analisi-registro` (CSV del registro online → ODS per studente e ODS dei soli insufficienti) e `recupero-personalizzato` (ODS degli insufficienti → prove di recupero da 90 minuti, un gruppo di esercizi per studente). Lo script è `scripts/registro_online.py`; i file stanno in `_registro/<CM>/` nella radice ([cartelle §4](cartelle.md#4-radice)), con `CM` = classe_materia in maiuscolo (`3A_MAT`, `4B_FIS`). Un CSV per coppia classe-materia.

## 1. Privacy

Applica la [tabella privacy](cartelle.md#5-privacy) prima di aprire file. Solo il docente e gli script aprono CSV e fogli individuali. Usa il minimo necessario del digest. La corrispondenza fra colonne e codici resta al docente.

## 2. Formato del CSV

Colonne fisse fino a «Quota individuale» (tipo riga, ID prova, prova, evidenza, indicatore, argomento, data, peso prova, peso evidenza in punti), poi una colonna per studente senza intestazione. Righe: `Scritto` (intestazione della prova), `Evidenza` (quota 0-100 di ogni studente; vuoto = assente), `Stato recupero`, `Voto finale` (in decimi), `Orale` (voto in centesimi: 68 = 6,8). Decimali con la virgola, pesi in percentuale.

Regole di calcolo (software, nessun giudizio dell'agente; i dati sono i punteggi e i voti decisi dal docente):

- **Voto medio**: media dei voti degli scritti e degli orali pesata con «Peso prova». Fra prove con lo stesso titolo (un recupero dopo la prova) per ogni studente vale **la più recente svolta**, anche per gli argomenti e gli indicatori. Il docente può cambiare il voto medio nel file.
- **Argomento o indicatore**: percentuale dei punti delle evidenze valide, pesata con i punti di ogni evidenza. Debole sotto il 60%, punto di forza da 80%.
- **Insufficiente**: voto medio **≤ 5,75**.
- Nomi degli argomenti: dalle schede in `references/schede/` (colonna «Sigla»). Una sigla assente si segnala: dai il nome con `--nome sigla="Nome completo"` (conservato in `nomi.json`) e chiedilo al docente; una modifica non aggiorna la scheda.

## 3. `analisi-registro`

1. Chiedi radice e `CM` ([cartelle §1](cartelle.md#1-regola)); per la scuola e la classe non servono altri dati.
2. `python3 scripts/registro_online.py analizza CM FILE.csv [--nome sigla="Nome"] [--radice DIR]`: scrive `registro.csv`, `digest.json`, `analisi.ods`, `insufficienti.ods`.
3. **Fase LLM.** Solo feedback descrittivo: escludi voti, punteggi, percentuali, livelli e giudizi sintetici. Leggi `digest.json` e scrivi `_registro/<CM>/testi.json`: `{"S01": {"forza": "...", "debolezza": "...", "consigli": "..."}, ...}` per ogni codice (anche solo alcuni: gli altri restano con l'elenco automatico). Per ogni studente:
   - `forza`: argomenti e indicatori forti, il tratto positivo dell'andamento o dell'orale rispetto allo scritto;
   - `debolezza`: argomenti e indicatori deboli, cosa lascia pensare la combinazione (per esempio SVI debole con ANA forte: imposta ma sbaglia i calcoli); solo ipotesi sul metodo, non su carattere, impegno o situazione personale;
   - `consigli`: 2-3 azioni concrete e verificabili (esercizi da rifare, abitudini di controllo, cosa ripassare per primo), in frasi dirette.

4. Rilancia `analizza CM` senza CSV. Il docente controlla i fogli in locale e può condividere i soli aggregati anonimi.
5. Il docente può modificare `analisi.ods` e `insufficienti.ods` (voto, testi, elenco degli argomenti). Rilanciare `analizza` riscrive entrambi: dopo le modifiche a mano usa solo `gruppi`.

Colonne di «Studenti»: Codice, Voto medio, Punti di forza, Punti di debolezza, Consigli per migliorare, Conoscenze e competenze da recuperare (`CONOSCENZE E COMPETENZE DA RECUPERARE: ` seguito dai nomi completi separati da `, `), medie di scritti e orali, scritti svolti, mancati e insufficienti, interrogazioni, andamento, differenza dalla media di classe, posizione, ANA/SVI/ARG/COM in % dei punti. Il foglio «Classe» ha media, mediana, deviazione, quota di insufficienti e la tabella degli argomenti.

## 4. `recupero-personalizzato`

Obiettivo: prove sugli **obiettivi minimi** (argomenti con Minimo «sì» nella scheda) di **90 minuti**, con tutti gli argomenti insufficienti della classe, ma ogni studente svolge solo gli esercizi dei suoi argomenti, il più possibile simili a quelli già assegnati.

1. `python3 scripts/registro_online.py gruppi CM`: legge `insufficienti.ods` com'è (anche modificato), raggruppa gli studenti con gli stessi argomenti, assegna la colonna «Versione recupero» (`REC1_<ARGOMENTI>`, [REGOLA-REC-05](regole.md#regola-rec-05--nome-e-titolo-della-prova-di-recupero)) e scrive `gruppi_recupero.json` senza codici. L'ID dice solo gli argomenti: non dire quale studente ha quale versione né perché. Uno studente senza argomenti riceve un avviso: decidi con il docente.
2. `python3 scripts/registro_online.py fonti CM`: elenca in `fonti_recupero.json` le evidenze dei registri delle prove ordinarie nella radice (`NN_NOME/registri/registro_<V>.ods`, senza adattate né recuperi) per ogni argomento, per sigla o per nome completo. Per gli argomenti senza corrispondenza abbina a mano, con `argomenti_dei_registri`, quello più vicino e **conferma l'abbinamento col docente**. Senza esercizi già assegnati: chiedi al docente il materiale (non inventarlo).
3. Riprendi dalle fonti confermate i soli argomenti minimi della scheda. Riscrivi con dati nuovi. Mostra i blocchi e la [stima dal testo completo](generatore.md#stima-dei-tempi).
4. Per ogni gruppo considera 90 minuti disponibili. Somma i tempi con Python. Dichiara il margine. Se sfori non togliere argomenti: proponi meno esercizi per argomento o più tempo, di 30 in 30 minuti ([REGOLA-REC-02](regole.md#regola-rec-02--prove-di-gruppo)), ristima e chiedi conferma.
5. Registra ogni versione con `progetto.py versione NN_NOME REC1_<ARGOMENTI> --durata 90 --font Palatino --finalita recupero`. Applica [recupero](generatore.md#6-recupero) con `\titolorecupero` e la griglia NR/PR/R, senza registro.
6. Verifica con `verifica-calcoli` ([calcoli](calcoli.md)) ogni risultato numerico o algebrico dei nuovi esercizi. A fine flusso `cartelle.py verifica NN_NOME`.

Per rifare tutto dopo nuove prove: `analizza` con il nuovo CSV, poi di nuovo `gruppi`.
