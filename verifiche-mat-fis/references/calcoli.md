# Calcoli automatici

Ogni numero, formula e grafico del correttore e dello svolgimento viene da uno script, mai dal testo scritto dall'agente. Gli script stanno in `calcoli/` della cartella `NN_NOME` e usano i moduli di `scripts/` (sympy esatto; mpmath e numpy per i controlli numerici).

## 1. Flusso

1. Scrivi `calcoli/verifica_calcoli_<V>.py`. Calcola e verifica a due vie. Registra con `Risultati(Path(__file__).resolve().parent.parent, "V")` sostituendo V.
2. Esegui `python3 scripts/calcoli.py esegui NN_NOME verifica_calcoli_<V>.py`. Per altri nomi indica `--versione V`. Ogni esecuzione riparte vuota. Se fallisce, correggi e riesegui. Il marcatore `.incompleto` blocca anche i risultati precedenti.
3. Usa `\ris{chiave}` in [soluzione](soluzione.md). Per PDF esegui solo `python3 scripts/compila.py correttore NN_NOME V --classe medio` col livello dichiarato. Senza LaTeX segui [soli sorgenti](correttore.md). Riserva `risultati-correttore` ai TeX preesistenti senza soluzione strutturata. In quel caso usa `calcoli.py applica NN_NOME V` e poi `lint`.
4. `calcoli.py lint NN_NOME V` elenca i numeri scritti a mano che non vengono da `risultati.json`, dalla prova o dalle costanti (`controlli/lint_<V>.txt`, exit 1). Correggi i numeri orfani con `\ris` o, se sono dati del testo, nella prova. Una riga con il commento `% ok-numeri` è esclusa.
5. `calcoli.py ricette [NN_NOME V]` indica per ogni argomento delle schede (o delle evidenze di V, in `controlli/ricette_<V>.txt`) la ricetta da usare; gli argomenti concettuali o testuali non ne hanno.
6. `calcoli.py costanti` stampa le costanti con la fonte: quelle «CODATA» vanno proposte e confermate dal docente prima di entrare in una prova; `g`, `k`, `ε₀`, `c`, `μ₀` sono quelle dei supporti ([supporti_prova](supporti_prova.md)).

Il lint guarda solo decimali, notazioni scientifiche e interi ≥ 100 dentro formule o argomenti di `\SI`/`\num`; nelle formule il decimale è `{,}` o `.` (la virgola semplice separa).

## 2. Registrare i risultati

`Risultati(cartella, versione)` usa `calcoli/risultati_<V>.json`. Solo per risultati condivisi dichiara `"risultati_condivisi": true` nel progetto ed esegui `calcoli.py esegui NN_NOME` con `verifica_calcoli.py` e `Risultati(cartella)`. Una versione con risultati propri o calcoli interrotti non ripiega sul file comune.

| Metodo | Uso |
|---|---|
| `ris.num(chiave, valore, unità, cifre=3, decimali=None)` | numero con cifre significative (arrotondamento al mezzo per eccesso, notazione scientifica se gli zeri finali sarebbero ambigui); ritorna il valore |
| `ris.incertezza(chiave, valore, errore, unità)` | `\SI{v +- e}{u}` con la regola scolastica (una cifra, due se la prima è 1) |
| `ris.expr(chiave, espressione)` | formula sympy in LaTeX (`\ensuremath`) |
| `ris.tex(chiave, codice)` | codice grezzo, per esempio un grafico (niente righe vuote né `#`) |

Chiavi: lettere, cifre, punto, trattino, underscore (`es1.V`, `lab.g`). Lo svolgimento per gli studenti usa le stesse chiavi: niente punteggi né voti.

## 3. Moduli

- **`calc_mat`**: equazioni, sistemi, disequazioni, domini, tabelle dei segni, derivate, integrali, limiti, asintoti, `studio_funzione`, equazioni differenziali (con `checkodesol`), bisezione, Newton, trapezi, Simpson, volumi, progressioni; geometria analitica (retta per due punti, distanza, area, intersezioni, fasci, tangenti, circonferenza e parabola per tre punti, asse); statistica e probabilità (indici, binomiale, Poisson, normale, Bayes, combinatoria); algebra (`equivalenti`, `scomponi`, `dividi`, `semplifica`); geometria e solidi, trigonometria, complessi, trasformazioni, geometria nello spazio; `tikz_funzione` (grafico pgfplots dalla stessa espressione).
- **`calc_fis`**: `COSTANTI` (fonte unica), unità e dimensioni (`verifica_dimensioni`, `converti`), formule letterali (`ricava`, `valuta`, `stessa_formula`), plausibilità, modelli per le classi 1–5 (cinematica, dinamica, urti, rotazioni, fluidi, termodinamica, ottica, onde, elettromagnetismo, relatività, quantistica, nucleare). `controlla` e `uguali` sollevano `ErroreCalcolo` se i due valori non concordano.
- **`calc_lab`**: `misura`, `arrotonda`, `propaga` (formula e Monte Carlo con seme fisso), `compatibilita`, `regressione` pesata, `regressione_xy` (incertezza anche su x), `linearizza`, `simula`, esperimenti già modellati (`pendolo`, `boyle`, `zero_assoluto`, `calore_lavoro`, `balmer`, `e_su_m`, `carica_elementare`, `conservazione_qdm`), grafici `tikz_dati` (barre d'errore e retta) e `tikz_istogramma`.
- **`calc_varianti`**: `cerca_dati` (ricerca deterministica di dati che soddisfano un vincolo, escludendo quelli della versione originale), `onere` e `confronta_onere` (Versione A/B con stesso numero di passi e carico di calcolo confrontabile), `errori_tipici` e `domanda` (risposta e distrattori da formula e dati, nel formato di `domande_foglio.py`).

## 4. Regole

- Ogni risultato si verifica per due vie diverse (sostituzione, numerico con mpmath, conservazione, Monte Carlo): una sola via non basta.
- Lo script non contiene numeri del correttore copiati a mano: i dati del testo si leggono dalla prova o si dichiarano una volta.
- Il quiz usa `calc_varianti.domanda` per le domande numeriche: i distrattori derivano da errori tipici della formula, non da numeri scelti a occhio; `controlli/distrattori.txt` dice quale errore produce ogni alternativa.
- Usa `cerca_dati` e `confronta_onere` per versioni parallele. Per assenti applica il [controllo didattico](generatore.md#5-versioni-parallele).
- L'agente non assegna punteggi né voti: i calcoli riguardano la soluzione di riferimento, non gli elaborati degli studenti.
