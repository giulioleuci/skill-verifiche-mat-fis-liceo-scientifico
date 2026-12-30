# Registro costruito con il docente

Modalità `intervista` di `prepara-registro`: il registro nasce in chat da una proposta, lavorata insieme. Metodo: [giri](intervista_giri.md); stile: [dialogo](intervista_dialogo.md). Evidenze, livelli e pesi: [registro_evidenze](registro_evidenze.md) §2–4 e [descrittori](registro_descrittori.md).

## 1. Quando si usa

- `modalita_registro` = `intervista` nel brief. Cambio: `progetto.py brief imposta NN_NOME modalita_registro=autonomia|intervista`.
- Tutto in chat. Nessun `registri/evidenze_<V>.json` né ODS prima della chiusura (§6). Le verifiche dei calcoli del giro 0 stanno in `calcoli/` come al solito; nessun altro file del registro.
- Prima del giro 0 leggi [intervista_giri](intervista_giri.md) e [intervista_dialogo](intervista_dialogo.md).
- Lo stato vive nella conversazione: ogni giro finisce con la tabella aggiornata delle evidenze (ID provvisorio, descrizione, indicatore, sigla, livello cognitivo, `Max` se deciso).
- «Vai tu» (o simile): completa in autonomia dallo stato concordato, senza ricominciare, come in `autonomia`. Non approva il registro: vale solo come via libera a scrivere l'ODS (§6).

## 2. Che cosa si chiede e per quali versioni

- **Solo ciò che non è già compreso.** Cerca prima nel materiale approvato (registri e scalette della cartella, preferenze, scelte fatte): non chiedere ciò che sai già. Se il registro riparte da zero, anche in `update`, puoi ripetere le domande, ma proponi come consigli i valori dedotti da quel materiale.
- **Versioni parallele (A/B).** Nessuna intervista: riusa le scelte della versione di base e mostra le sole differenze.
- **Per assenti, adattate, ridotte non sottoinsieme, prove di altri giorni.** Intervista approfondita sulle evidenze che cambiano rispetto alla versione di base; il resto riusa le scelte già approvate.

## 3. Regole fisse

Annunciale in una riga all'inizio, non chiederle: ID consecutivi ([REGOLA-EVI-02](regole.md#regola-evi-02--id-consecutivi)), punteggi multipli di 10 (raramente di 5) con totale libero, da 1 a 50 evidenze, verbi osservabili ([EVI-03](regole.md#regola-evi-03--verbi-non-osservabili)), tetti ([PES-01](regole.md#regola-pes-01--tetto-di-un-esercizio), [ARG-01](regole.md#regola-arg-01--tetti-per-argomento)), quote dei livelli cognitivi ([LIV-01](regole.md#regola-liv-01--quote-dei-livelli)).

## 4. Giri

1. **Giro 0.** Prepara una proposta interna completa secondo `registro_evidenze.md` §2–4 e `registro_descrittori.md`: ogni punto risolto con i metodi del docente, calcoli verificati. Non mostrarla per intero.
2. **Un giro per esercizio.** Mostra la tabella provvisoria delle evidenze dell'esercizio e le sole domande a margine (§5), con consiglio; poi restituzione e «manca o sbaglia qualcosa?».
3. **Giro globale.** Pesi (`Max`), obiettivi minimi (almeno il 60% del totale), quote dei livelli cognitivi, sigle prerequisito, ARG e COM globali. Se una regola non quadra, dillo e proponi la correzione.

## 5. Dove chiedere

Solo dove le regole lasciano margine:

- granularità e accorpamenti, anche per esercizio;
- presenza e peso di ANA, ARG globale o per esercizio, COM;
- strategie alternative valide e come equipararle;
- pesi relativi fra evidenze dello stesso esercizio;
- evidenze Minimo;
- sigle prerequisito.

Esempio: «D1 – Segno al punto 2b: lo valuto con il calcolo o come evidenza a sé? Consiglio: a sé, perché il segno è l'errore più frequente.»

## 6. Chiusura

A frontiera vuota il docente conferma in modo esplicito l'intesa: autorizza solo la scrittura dell'ODS e **non** approva il registro. Scrivi `registri/evidenze_<V>.json`, esegui `registro_evidenze.py write` e `check`, mostra i riepiloghi e prosegui come in [registro_ods](registro_ods.md#1-registro-ods-prima-del-latex). Il docente vede ODS e riepiloghi; l'approvazione si registra solo dopo sua conferma esplicita su quel file (`--conferma`), o con `--delega` solo se ha delegato proprio quella. Errori di `check`: correggili in chat con il docente, mai in silenzio.
