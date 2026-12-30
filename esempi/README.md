# Esempi

Tre prove complete, generate dagli script reali della skill con dati fittizi. Non fanno parte della skill né del pacchetto plugin.

| Cartella (`radice/`) | Prova | Cosa mostra |
|---|---|---|
| `01_CINEMATICA_2D` | Fisica, 3ª, livello medio, 100 minuti: lancio da un terrazzo, moto circolare uniforme, nuotatore in un canale | Prova ordinaria con tre esercizi e figure nella consegna, supporto `g`, registro a quattro indicatori (ANA, SVI, ARG, COM), correttore con alternative verificate, dipendenze ed errori tipici |
| `02_ESAME_MISTA_MAT` | Matematica e fisica, 5ª, livello alto, 120 minuti, ispirata alla seconda prova dell'esame di Stato: un esercizio con quattro punti (circuito RL con dati misurati) e tre esercizi a domanda singola (volume di rotazione, f.e.m. indotta, distribuzione binomiale), senza scelte | Griglia d'esame mista (ANA, SVI, DAT, ARG come quote del totale, nessun COM) stampata in calce con `\grigliaesamemista`, derivate e integrali anche in fisica su richiesta del docente, grafici e tabelle generati dai calcoli |
| `03_LABORATORIO_PENDOLO` | Laboratorio di fisica, 1ª, livello medio, 100 minuti: pendolo semplice, relazione su dati misurati dagli studenti | Griglia di laboratorio (DOC, ANL, RAP, ARG, COM) stampata in calce con `\griglialaboratorio`, dati sintetici con `calc_lab`, correttore con legenda e riquadri a cinque voci |

## Contenuto di ogni cartella

Le cartelle seguono lo schema `NN_NOME` della skill ([cartelle](../verifiche-mat-fis/references/cartelle.md)):

| File | Origine |
|---|---|
| `progetto.json`, `approvazioni.json`, `controlli/brief.ods` | `cartelle.py nuova` e `progetto.py` (brief, versione, approvazioni di scaletta e registro) |
| `scalette/scaletta_A.md` | scritta a mano, controllata con `progetto.py scaletta verifica` e `progetto.py tempi` |
| `calcoli/verifica_calcoli_A.py`, `risultati_A.json`, `esito_*.txt` | `calcoli.py esegui`: controlli a due vie, valori scritti nei documenti con `\ris{chiave}` |
| `prove/prova_A.tex` e `.pdf` | modello `assets/modello_verifica.tex` con le consegne di `sorgenti/`; `compila.py prova` esegue il lint e salva il testo in `controlli/` |
| `registri/evidenze_A.json` e `registro_A.ods` | `registro_evidenze.py write` e `check`; `progetto.py approva … registro` |
| `correttori/soluzione_A.json`, `correttore_A.tex` e `.pdf` | `compila.py correttore` |
| `controlli/stato.txt` | `progetto.py stato`: nessuna decisione pendente |

Le cartelle `consegne/`, `correzioni/` e `statistiche/` restano vuote: gli esempi non contengono elaborati né punteggi (nessun punteggio dall'assistente).

## Rigenerare

```bash
python3 esempi/genera_esempi.py        # tutte e tre
python3 esempi/genera_esempi.py 02     # solo una
```

Servono `odfpy`, `numpy`, `sympy`, `pdflatex`, `latexmk`, `pdfinfo` e `pdftotext`. Lo script cancella `radice/` (o la sola cartella richiesta), la ricrea con i comandi della skill e termina con `cartelle.py verifica` su ogni cartella. I testi scritti a mano stanno in `sorgenti/NN_NOME/` (scaletta, corpo della prova, evidenze, soluzione, script dei calcoli); `radice/` non si modifica.

Dopo ogni modifica di template, regole o schemi rigenera gli esempi e controlla a vista almeno un PDF per esempio. Limiti noti: [LIMITI.md](LIMITI.md).
