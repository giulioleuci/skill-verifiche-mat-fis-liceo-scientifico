# Stile compatto e lessico unico

Data: 2026-12-28. Stato: da approvare.

## 1. Intento

Meno token in ingresso (`SKILL.md` e `references/`: circa 84.000 stimati, 62.000 senza le schede) e in uscita (risposte dell'agente, interviste comprese). Lessico, voce e struttura uguali in tutta la skill. Scopo: costo e tempo per sessione più bassi senza perdere nessuna regola.

## 2. Che cosa insegnano caveman e i-have-adhd

Letti i testi ufficiali (`JuliusBrussee/caveman`, `ayghri/i-have-adhd`), clonati fuori dal repo e non attivati.

| Fonte | Principio | Uso qui |
|---|---|---|
| caveman | Chiarezza prima della compressione; mai togliere «non», «solo», «tranne», numeri, unità | Regola 1 delle risposte; il controllo dell'inventario (§5) la fa rispettare |
| caveman | Ultra: frammenti, una parola quando basta, ogni fatto una volta, niente frecce né sigle inventate | Risposte; le sole sigle ammesse sono quelle già nella skill (ANA, SVI, ARG, COM, NR, PR, R, ODS, ID) |
| caveman | Eccezioni: sicurezza, azioni irreversibili, ordine dei passi ambiguo, domande all'utente, tutto ciò che viene salvato fuori dalla chat | Prove, correttori, schede per gli studenti, messaggi di commit restano in italiano pieno |
| caveman-compress | Comprimere la sola prosa; intatti codice, link, percorsi, comandi, numeri, titoli; il verbo dell'istruzione resta («Fai X», «Mai Y») | Regole di riscrittura (§4); la riduzione dichiarata è 33% sul totale (23–49% per file) |
| caveman-compress | Controllo deterministico prima/dopo | `riferimenti.py confronta` (§5) |
| i-have-adhd | Prima riga = azione o risposta; passi numerati; chiusura con una sola azione concreta | Risposte; `progetto.py stato` fornisce già fase, documento da approvare e comando successivo |
| i-have-adhd | Riscrivi lo stato a ogni turno; liste di 5 voci al massimo; errori in tono neutro: causa e rimedio; niente premesse né riepiloghi | Risposte |
| i-have-adhd | Ambiguità vera: una domanda breve; azione distruttiva: conferma prima | Già nei vincoli della skill; resta |

Non uso `caveman-compress` come strumento: invia il testo a un provider, il controllo è scritto per l'inglese e non uniforma il lessico.

## 3. Obiettivi, non-obiettivi, anti-obiettivi

**Obiettivi.** Risposte compatte; riferimenti −30% di token sul totale (misurato, non assunto); un termine per concetto; una struttura per tipo di file; interviste più brevi.

**Non-obiettivi.** Nessun cambio ai nomi di comandi, file, script, opzioni, colonne CSV, chiavi JSON, ID `REGOLA-…`, ancore usate dai link. Nessuna modifica ai template LaTeX né alla logica degli script. `docs/`, `README.md`, `AGENTS.md`: solo lessico e struttura, prosa normale (li leggono persone; vedi §7).

**Anti-obiettivi (fallimento anche se i test passano).** Una regola persa o capovolta; un «non» perso; un testo consegnato (prova, correttore, scheda, feedback) in stile telegrafico; un docente che non capisce una domanda.

## 4. Approcci considerati

- **A. Solo regole di stile nel prompt.** Riduce l'uscita, non l'ingresso, non uniforma il lessico. Scartato.
- **B. Riscrittura a mano a ondate, con controllo deterministico.** Riduce ingresso e uscita, uniforma il lessico, ogni ondata è verificabile. **Scelto.**
- **C. `caveman-compress` su tutti i file.** Veloce, ma dati verso un provider, nessun lessico unico, rischio sulle regole sottili. Scartato.

## 5. Design

**5.1 Blocco «Risposte» in `SKILL.md` (≤15 righe).** Per ogni messaggio al docente:
1. Prima riga: risposta o azione richiesta.
2. Frammenti, senza cortesie, premesse, riepiloghi, «se vuoi». Mai togliere «non», «solo», «tranne»; numeri e unità esatti.
3. Domande numerate `D1…`, frasi complete e brevi, alternative nominate, riga «Consiglio:»; «sì D1, D3» accetta. Al massimo cinque per messaggio.
4. Stato a ogni turno in una riga, da `progetto.py stato` (fase, da approvare, prossimo comando). Chiusura: una sola azione.
5. Errori: causa e rimedio, tono neutro.
6. Eccezioni, italiano pieno: privacy, approvazioni, azioni irreversibili, ordine dei passi ambiguo, docente confuso, ogni file prodotto.
7. Restituzione dell'intervista: al massimo 100 parole più la tabella (oggi 200–300).

La riga «Consegna» che rinvia a `humanizer` vale solo per la prosa dei file prodotti.

**5.2 Regole di riscrittura dei riferimenti**, in una nuova sezione di `docs/sviluppo.md` (nessun file nuovo a runtime):
- Imperativo, un'istruzione per frase; il verbo resta; niente frase nominale al posto di una regola.
- Si tolgono: premesse, ripetizioni fra file (si rinvia per ID o link), «Ispirato a…» oltre una riga, esempi doppi (resta uno).
- Intatti: backtick, link, ID `REGOLA-…`, numeri, tabelle (si comprime il testo delle celle), blocchi di codice. Titoli intatti salvo ristrutturazione dichiarata (es. numerazione `## N.`): le ancore che cambiano si correggono nei link e `riferimenti.py verifica` le controlla.
- Struttura unica per file: titolo; una riga «Quando»; sezioni `## N. Titolo` numerate; tabella o elenco, mai paragrafo lungo con più regole.
- Voce: imperativo al docente-agente; mai «tu», mai «l'agente» in terza persona.
- Apostrofo dritto `'`; virgolette «».

**5.3 Lessico** (estensione di `glossario.md` e dei `VIETATI` di `glossario.py`; solo prosa, gli identificatori restano):
- **studente** (non «alunno» in prosa; restano `scheda_alunno_template.tex`, colonne e opzioni esistenti).
- **registro** = registro delle evidenze; **registro online** = CSV del registro elettronico. Mai «registro» da solo per il secondo.
- **livello cognitivo** (1/2/3), **livello della classe** (basso/medio/alto), **fascia** (livelli degli indicatori della griglia).
- **punto** = parte di un esercizio; **punteggio** = quantità; «punti» solo dopo un numero.
- **Minimo** = obiettivo minimo; una sola forma.

**5.4 Guardia.** Nuovo sottocomando `riferimenti.py confronta FILE [REV]` (default `16427e1`, il commit di partenza, così le perdite si sommano fra ondate): confronta con `git show REV:FILE` e segnala nel nuovo file ciò che manca rispetto al vecchio: span fra backtick, destinazioni dei link, ID `REGOLA-…`, numeri, titoli. Exit 1 se manca qualcosa; l'elenco delle perdite ammesse si dichiara a mano nel commit. Con `riferimenti.py verifica`, `glossario.py`, la suite dei test e la misura dei token per file: nessuna ondata si chiude senza i quattro esiti.

**5.5 Ondate.** Ogni ondata chiude con token prima/dopo, esiti della guardia, commit.
1. `SKILL.md`, `registro_intervista`, `intervista_giri`, `intervista_dialogo`, glossario e `glossario.py`.
2. `generatore`, `registro_evidenze`, `registro_ods`, `correttore`, `soluzione`, `progetto`.
3. Quiz, statistiche, analisi del registro online, feedback, cartelle, calcoli.
4. Il resto dei riferimenti (criteri, griglia, latex, figure, supporti, adattate, rette). `regole.md`: solo lessico, non compressa (fonte di valori).
5. Schede (15): solo struttura e lessico; i contenuti del programma non si toccano.
6. Messaggi degli script letti dall'agente (`stato`, `check`, `scaletta verifica`, `brief`): accorciati se ridondanti; test e `genera_esempi.py` aggiornati.
7. `docs/`, `README.md`, `AGENTS.md`: lessico e struttura; elenco di `AGENTS.md` e `docs/sviluppo.md` §6 allineato; `indice.md` rigenerato.

## 6. Misura e accettazione

- Baseline (2026-12-28): 84.092 token (62.302 senza schede), per file in `references/indice.md`.
- Traguardo: −30% sul totale dei riferimenti; ogni file sotto 4.000 token resta sotto.
- Uscita: tre scenari fissi (primo messaggio di `nuova-verifica`, un giro d'intervista, un errore di `check`) prima e dopo; si contano le parole delle risposte.
- Accettato quando: `riferimenti.py verifica`, `glossario.py` e tutti i `test_*.py` passano; `confronta` è pulito su ogni file; `genera_esempi.py` rigenera gli esempi; nessun testo prodotto cambia stile.

## 7. Scelte mie (da correggere)

- `docs/`, `README.md`, `AGENTS.md` in prosa normale: sono persone a leggerli; il costo a runtime è nullo.
- Niente frecce né sigle nuove nelle risposte: le fonti stesse le sconsigliano per la leggibilità.
- Niente nuovo file di riferimento: lo stile dei riferimenti sta in `docs/sviluppo.md`, quello delle risposte in `SKILL.md`.
- Traguardo −30%, non −75%: caveman-compress dichiara −33% sul testo reale; l'italiano perde meno degli articoli inglesi.
- Restituzione dell'intervista a 100 parole: cambia il comportamento, non il metodo dei giri.

## 8. Da decidere nel piano

Soglie esatte di `confronta` (quali numeri ignorare: numerazione dei titoli, anni), nome della sezione in `docs/sviluppo.md`, ordine fine dei file dentro ogni ondata.
