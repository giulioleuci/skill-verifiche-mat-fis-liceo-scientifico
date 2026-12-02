# Esempi della skill `verifiche-mat-fis`

Un flusso completo per ogni comando e opzione della skill, con i file che la skill produce, quelli che il docente fornisce o modifica e le scansioni (scritte a mano, simulate) degli alunni. Tutti i dati sono fittizi (vedi [LIMITI.md](LIMITI.md)).

Gli esempi sono **una sola radice** (`radice/`) con le cartelle `NN_NOME` create secondo lo schema della skill ([cartelle](../verifiche-mat-fis/references/cartelle.md)): percorso non-quiz (`tipo: prova`, cartelle 01–07, 14) e percorso quiz (`tipo: quiz`, cartelle 08–13, 15), più `_storico/`, `_banca/` e `_sintesi/`. `genera_esempi.py` esegue `cartelle.py verifica` su ognuna e fallisce se qualcosa è fuori schema.

**Rigenerare**: dalla radice del repository, `python3 esempi/genera_esempi.py`. Esegue gli script reali della skill e ricompila i sorgenti; si ferma se un comando di `verifiche-mat-fis/SKILL.md` non compare in questa pagina. **Aggiornare** (obbligatorio a ogni modifica della skill): vedi la sezione omonima in `CLAUDE.md`.

## Mappa comando → esempio

Percorsi relativi a `radice/`.

| Comando | Cartella e file |
|---|---|
| `nuova-verifica` | `01_VERIFICA_RETTE/`: `scalette/scaletta_A.md`, `prove/prova_A.tex/.pdf`, `controlli/testo_A.txt`, `calcoli/`; fisica in `03_VERIFICA_FISICA_URTI/prove/prova_A.*` (con supporto concordato); laboratorio in `04_LABORATORIO_PENDOLO/prove/prova_A.*` |
| `varianti` | `01_VERIFICA_RETTE/prove/prova_B.*` (assenti, `scalette/scaletta_B.md`); `prove/prova_A_TEMPO.*` (tempo ridotto + formulario); `prove/prova_A_DSA.tex` (solo sorgente, vedi LIMITI) |
| `recupero` | `02_RECUPERO_RETTE/prove/prova_REC.*` (`\grigliarecupero`) |
| `correttore` | `01_VERIFICA_RETTE/registri/` (`evidenze_<V>.json` → `registro_<V>.xlsx`, `controlli/check_<V>.txt`, nota del docente su E05, `registro_A_FLAT.xlsx` con `--layout flat`, `controlli/update_A.txt`); `03_VERIFICA_FISICA_URTI/registri/`; griglie d'esame in `05_ESAME_MATEMATICA/`, `06_ESAME_FISICA/`, `07_ESAME_MISTA/` (`registri/registro_A.xlsx`) |
| `genera-correttore` | `01_VERIFICA_RETTE/correttori/correttore_A.*`; `03_VERIFICA_FISICA_URTI/correttori/correttore_A.*` (con descrizione dei livelli su richiesta); `05_ESAME_*`, `06_ESAME_*`, `07_ESAME_*` `/correttori/correttore_A.*` (`boxind`/`boxdat`, `\tabpuntiesame`); `04_LABORATORIO_PENDOLO/correttori/correttore_A.*` (griglia autonoma a cinque voci); `01_VERIFICA_RETTE/correttori/svolgimento_A.*` (solo su richiesta) |
| `rigenera-correttore` | `01_VERIFICA_RETTE/registri/evidenze_A_REV1.json` → `evidenze_A.json` (revisione 2: E07 e E18, nota su E05) e `correttori/correttore_A.tex` aggiornato; esito in `controlli/confronta_A_REV1_A.txt` |
| `stato`, `confronta`, `copertura` | `01_VERIFICA_RETTE/progetto.json` (versioni registrate con `progetto.py versione`), `controlli/stato_prima.txt`, `controlli/stato.txt`, `controlli/approvazioni.txt` (approvazioni con `approva`), `controlli/confronta_*.txt` (inclusa `registri/derivazioni_A_TEMPO.json` e lettura dei due layout), `registri/copertura_A.json`, `controlli/copertura_A.txt` |
| `verifica-calcoli` | `01_VERIFICA_RETTE/calcoli/`, `03_VERIFICA_FISICA_URTI/calcoli/`, `04_LABORATORIO_PENDOLO/calcoli/` (`analisi_pendolo.py`), `05_ESAME_*/calcoli/calcoli_esami.py` (ognuno con il proprio `esito.txt`) |
| `quiz` | `08_QUIZ_MATEMATICA_SCANSIONI/` (4 varianti, righe alternative, punteggio personalizzato, `stampa/quiz_stampa.pdf` unico per la stampa; il fascicolo A3 compare solo con 3 o più pagine); `10_QUIZ_A3_FASCICOLO/` (30 domande, 6 pagine A4: `varianti/quiz_<codice>_A3.pdf` e `stampa/quiz_stampa.pdf`); `09_QUIZ_FISICA_INDICATORI/` (colonna `Indicatore` e `--pesi`, con scansioni) |
| `correggi-quiz` | `08_QUIZ_MATEMATICA_SCANSIONI/`: `consegne/` simulate (PDF singoli, PDF fronte-retro, JPG da foto, foglio capovolto, foto ritagliata, QR coperto con codice scelto nell'editor), seconda lettura con il foglio arrivato dopo (`correzioni/leggi_seconda_volta.txt`: solo i file nuovi, revisione conservata), letture da rivedere (`proposta` per gomma più nuova risposta e per segno debole, `annullata` con `*`), `correzioni/risposte_scansioni.xlsx`, `correzioni/letture/` (immagini raddrizzate e `letture.json`; la revisione fatta in `quiz.py rivedi` è simulata dallo script con le stesse funzioni del server), `correzioni/anomalie_lettura.txt` (prima della revisione), `--errata -1 --annullata 0 --minimo 0`, colonna `Alternative fisse` (domanda D04), `correzioni/quiz_risultati.xlsx`, `correzioni/valutazioni.md` (risposta letta, chiave ed esito per ogni foglio), `statistiche/` (scritte da `quiz.py correggi`: classe con affidabilità, domande, distrattori); `09_QUIZ_FISICA_INDICATORI/`: fogli a mano in `consegne/`, riga aggiunta a mano per un alunno senza scansione, `--soglia`, `correzioni/valutazioni.md`, `statistiche/` (con `statistiche_indicatori.csv`) |
| `correggi` | `01_VERIFICA_RETTE/`: `consegne/{A,B}/` (scritte a mano, PDF, foto, cartella di foto, JPG numerati), `correzioni/{A,B}/` (`correzioni.json` con argomento, classe e data, `schede/*.pdf` di feedback: giusto, sbagliato, punti di forza e deboli, strategie, **senza punteggi né voti**, `fascicolo/Schede_complete*.pdf`, `note_correzione.md`). `consegne/{A,B}/punteggi.xlsx` simula il file compilato dal docente: `importa.py prova` ne ricava `statistiche/{A,B}/` |
| `cartelle` | `radice/`: cartelle `NN_NOME` create da `cartelle.py nuova` (tipi prova e quiz, importate, sequenza unica), `_sintesi/elenco_cartelle.json` (`elenco`), `cartelle.py verifica` su ogni cartella (lanciato da `genera_esempi.py`), `11_QUIZ_CINEMATICA/controlli/stato.txt` (`stato` di un quiz); `migra` è provato in `scripts/test_statistiche.py` |
| `quiz-domande` | `generatori/domande_cinematica.json` (esito dell'intervista) → `11_QUIZ_CINEMATICA/domande/domande_cinematica.json`, `domande/domande.xlsx` e `controlli/controllo_domande.txt` (`domande_xlsx.py`), varianti in `11_QUIZ_CINEMATICA/varianti/` |
| `statistiche` | `01_VERIFICA_RETTE/statistiche/{A,B}/` (prova scritta: evidenze, indicatori, livelli, argomenti, affidabilità), `12_QUIZ_CINEMATICA_IMPORTATO/statistiche/` (quiz con distrattori), `14_VERIFICA_RETTE_IMPORTATA/statistiche/A/`; anche `08_QUIZ_*/statistiche/` e `09_QUIZ_*/statistiche/` |
| `importa-punteggi` | `01_VERIFICA_RETTE/consegne/{A,B}/punteggi.xlsx` (punteggi del docente per le schede di `correggi`), `14_VERIFICA_RETTE_IMPORTATA/consegne/A/punteggi_prova.xlsx` (colonne del registro, colonna vuota, una colonna per alunno senza nomi), `12_QUIZ_CINEMATICA_IMPORTATO/consegne/` (lettere + riga «Variante» con `--chiavi`), `13_QUIZ_ESITI_IMPORTATO/consegne/` (solo 1/0, senza chiavi: nessun distrattore) |
| `chiudi-prova`, `report-classe` | `_storico/storico.csv`, `_storico/storico.xlsx` (con grafico), `01_VERIFICA_RETTE/`, `12_*` e `14_*`: `controlli/chiusura.txt` e `statistiche/**/report_classe.md` |
| `banca-domande` | `_banca/banca.xlsx` (difficoltà misurata) e `15_QUIZ_DALLA_BANCA/domande/domande.xlsx` (`banca.py componi`) |
| `compila` | `genera_esempi.py` (`compila()`: due passate di `pdflatex`, pulizia, testo estratto in `controlli/`); sorgente non compilabile e comando effettivo in `LIMITI.md` |
| `aiuto` | `_sintesi/sintesi_flusso.*` (sintesi stampabile di una pagina) |

## Mappa opzione → esempio

| Opzione | Dove |
|---|---|
| Livelli 1/2/2A/3 e `--classe` | tutti i registri; `controlli/check_*.txt` mostra il controllo |
| Griglie d'esame `--griglia matematica\|fisica\|mista` | `05_ESAME_MATEMATICA/`, `06_ESAME_FISICA/`, `07_ESAME_MISTA/` |
| Laboratorio di fisica (cinque voci) | `04_LABORATORIO_PENDOLO/` |
| Prove adattate: tempo, formulario, derivazioni | `01_VERIFICA_RETTE/` (`scalette/scaletta_A_TEMPO.md`, `registri/derivazioni_A_TEMPO.json`) |
| Quiz con indicatori, `--pesi`, `--soglia` | `09_QUIZ_FISICA_INDICATORI/` |
| Cartelle numerate, scelta della radice, importate | `radice/`, `12_*`, `13_*`, `14_*` |
| Importazione dei punteggi: prova (`--formato`), quiz con chiavi, quiz 1/0 | `14_VERIFICA_RETTE_IMPORTATA/`, `12_QUIZ_CINEMATICA_IMPORTATO/`, `13_QUIZ_ESITI_IMPORTATO/` |
| Più versioni nel feedback | `01_VERIFICA_RETTE/correzioni/A/` e `correzioni/B/` (assegnazione descritta in `note_correzione.md`) |

## Ciclo di lavoro dei file

I generatori sono in `generatori/` (non fanno parte dello schema delle cartelle): `manoscritto.py` simula la scrittura a mano, `elaborati.py` ha i dati degli alunni fittizi, `build_correzione.py`, `genera_esami.py`, `genera_quiz.py`, `genera_a3.py` e `genera_organizzazione.py` eseguono i flussi, `comune.py` crea le cartelle con lo schema della skill. I testi delle prove, le evidenze, i correttori e i dati degli alunni fittizi sono sorgenti da mantenere; registri, PDF, Excel, scansioni ed esiti dei controlli si riscrivono con `genera_esempi.py`.
