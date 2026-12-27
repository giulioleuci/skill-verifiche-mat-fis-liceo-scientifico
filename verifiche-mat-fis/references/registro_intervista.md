# Registro costruito con il docente

Modalità `intervista` di `prepara-registro`: il registro si costruisce in chat, partendo da una proposta e lavorandoci insieme. Metodo: [giri](intervista_giri.md); stile: [dialogo](intervista_dialogo.md). Per evidenze, livelli e pesi valgono comunque [registro_evidenze](registro_evidenze.md) §2–5.

## 1. Quando si usa

- Con `modalita_registro` = `intervista` nel brief. Il docente può cambiarla con `progetto.py brief imposta NN_NOME modalita_registro=autonomia|intervista`.
- Tutto avviene in chat. Nessun `registri/evidenze_<V>.json` né ODS prima della chiusura (§6). Le verifiche dei calcoli del giro 0 si fanno come di consueto in `calcoli/`; nessun altro file del registro.
- Prima del giro 0 leggi [intervista_giri](intervista_giri.md) e [intervista_dialogo](intervista_dialogo.md).
- Lo stato vive nella conversazione: ogni giro finisce con la tabella aggiornata delle evidenze (ID provvisorio, descrizione, indicatore, sigla, livello, `Max` quando deciso).
- Se il docente dice «vai tu» (o simile), l'agente completa in autonomia dallo stato concordato, senza ricominciare, e prosegue come in `autonomia`. «Vai tu» non è un'approvazione del registro: vale solo come via libera a scrivere l'ODS (§6).

## 2. Che cosa si chiede e per quali versioni

- **Solo ciò che non è già compreso.** Prima di chiedere, cerca nel materiale già approvato (registri e scalette della cartella, preferenze, scelte già fatte): non chiedere ciò che già sai. Se il registro riparte da zero, anche in un aggiornamento (`update`), l'intervista può ripetere le domande, ma propone come consigli i valori dedotti da quel materiale.
- **Versioni parallele (A/B).** Nessuna intervista: riusa le scelte concordate per la versione di base e mostra le sole differenze.
- **Assenti, adattate, ridotte non sottoinsieme e prove di altri giorni.** Intervista approfondita sulle evidenze che cambiano rispetto alla versione di base; per il resto riusa le scelte già approvate.

## 3. Regole fisse

Le annuncia in una riga all'inizio e non le chiede: ID consecutivi ([REGOLA-EVI-02](regole.md#regola-evi-02--id-consecutivi)), totale 1000 e da 1 a 50 evidenze, verbi osservabili ([EVI-03](regole.md#regola-evi-03--verbi-non-osservabili)), tetti ([PES-01](regole.md#regola-pes-01--tetto-di-un-esercizio), [ARG-01](regole.md#regola-arg-01--tetti-per-argomento)), quote dei livelli ([LIV-01](regole.md#regola-liv-01--quote-dei-livelli)).

## 4. Giri

1. **Giro 0.** Prepara una proposta interna completa secondo `registro_evidenze.md` §2–5, risolvendo ogni punto con i metodi del docente e verificando i calcoli. Non la mostra per intero.
2. **Un giro per esercizio.** Mostra la tabella provvisoria delle evidenze dell'esercizio e le sole domande a margine (§5), con consiglio. Poi restituzione e «manca o sbaglia qualcosa?».
3. **Giro globale.** Pesi (`Max`), obiettivi minimi (almeno 600 su 1000), quote dei livelli, sigle prerequisito, ARG e COM globali. Se una regola non quadra lo dice e propone la correzione.

## 5. Dove chiedere

Solo dove le regole lasciano margine:

- granularità e accorpamenti, anche per esercizio;
- presenza e peso di ANA, ARG globale o per esercizio, COM;
- strategie alternative valide e come equipararle;
- pesi relativi fra evidenze dello stesso esercizio;
- evidenze Minimo;
- sigle prerequisito.

Esempi: «D1 – Segno al punto 2b: lo valuto con il calcolo o come evidenza a sé? Consiglio: a sé, perché il segno è l'errore più frequente.» · «D2 – ARG: una sola evidenza globale o una per esercizio? Consiglio: globale, le giustificazioni sono poche.» · «D3 – Metodo per sostituzione o per confronto al punto 3: accetto entrambi con lo stesso peso? Consiglio: sì.»

## 6. Chiusura

A frontiera vuota il docente conferma in modo esplicito l'intesa; questa conferma autorizza solo la scrittura dell'ODS e **non** è l'approvazione del registro. L'agente scrive `registri/evidenze_<V>.json`, esegue `registro_evidenze.py write` e `check`, mostra i riepiloghi e prosegue come in [registro_ods](registro_ods.md#1-registro-ods-prima-del-latex): il docente vede l'ODS e i riepiloghi, e l'approvazione si registra solo dopo una sua conferma esplicita su quel file (`--conferma`), o con `--delega` solo se ha delegato proprio quell'approvazione. Gli errori di `check` si correggono in chat con il docente, non in silenzio.
