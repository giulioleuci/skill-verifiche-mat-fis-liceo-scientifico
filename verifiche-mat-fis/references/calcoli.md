# Calcoli automatici

Ogni numero, formula e grafico del correttore e dello svolgimento viene da uno script, mai dal testo scritto dall'agente. Gli script stanno in `calcoli/` della cartella `NN_NOME` e usano i moduli di `scripts/` (sympy esatto; mpmath e numpy per i controlli numerici).

## 1. Flusso

1. Scrivi `calcoli/verifica_calcoli.py` (uno per prova; per le varianti un file per versione, `verifica_calcoli_<V>.py`). Il file importa i moduli, calcola ogni passaggio, verifica a due vie e registra i risultati con `Risultati(Path(__file__).resolve().parent.parent)`.
2. `python3 scripts/calcoli.py esegui NN_NOME [FILE]` lo esegue con i moduli nel percorso, riparte da `risultati.json` vuoto e scrive `calcoli/esito.txt` (`esito_<FILE>.txt` per gli altri file). Un controllo che non torna interrompe tutto (exit 1): non usare i risultati.
3. Nel correttore e nello svolgimento scrivi `\ris{chiave}` al posto del valore. `calcoli.py applica NN_NOME V` inserisce nel preambolo il blocco `% RISULTATI-INIZIO … % RISULTATI-FINE` (rigenerabile); una chiave assente dà un errore LaTeX, non un valore vuoto.
4. `calcoli.py lint NN_NOME V` elenca i numeri scritti a mano che non vengono da `risultati.json`, dalla prova o dalle costanti (`controlli/lint_<V>.txt`, exit 1). Correggi i numeri orfani con `\ris` o, se sono dati del testo, nella prova. Una riga con il commento `% ok-numeri` è esclusa.
5. `calcoli.py ricette [NN_NOME V]` indica per ogni argomento delle schede (o delle evidenze di V, in `controlli/ricette_<V>.txt`) la ricetta da usare; gli argomenti concettuali o testuali non ne hanno.
6. `calcoli.py costanti` stampa le costanti con la fonte: quelle «CODATA» vanno proposte e confermate dal docente prima di entrare in una prova; `g`, `k`, `ε₀`, `c`, `μ₀` sono quelle dei supporti ([supporti_prova](supporti_prova.md)).

Il lint guarda solo decimali, notazioni scientifiche e interi ≥ 100 dentro formule o argomenti di `\SI`/`\num`; nelle formule il decimale è `{,}` o `.` (la virgola semplice separa).

## 2. Registrare i risultati

`Risultati(cartella, versione)` scrive in `calcoli/risultati_<V>.json`. La composizione, `applica` e `lint` leggono quel file se presente e altrimenti usano il consueto `calcoli/risultati.json`.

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
- **`calc_lab`**: `misura`, `arrotonda`, `propaga` (formula e Monte Carlo con seme fisso), `compatibilita`, `regressione` pesata e con errori su x e y, `linearizza`, `simula`, esperimenti già modellati (`pendolo`, `boyle`, `zero_assoluto`, `calore_lavoro`, `balmer`, `e_su_m`, `carica_elementare`, `conservazione_qdm`), grafici `tikz_dati` (barre d'errore e retta) e `tikz_istogramma`.
- **`calc_varianti`**: `cerca_dati` (ricerca deterministica di dati che soddisfano un vincolo, escludendo quelli della versione originale), `onere` e `confronta_onere` (Fila A/B con stesso numero di passi e carico di calcolo confrontabile), `errori_tipici` e `domanda` (risposta e distrattori da formula e dati, nel formato di `domande_xlsx.py`).

## 4. Regole

- Ogni risultato si verifica per due vie diverse (sostituzione, numerico con mpmath, conservazione, Monte Carlo): una sola via non basta.
- Lo script non contiene numeri del correttore copiati a mano: i dati del testo si leggono dalla prova o si dichiarano una volta.
- Il quiz usa `calc_varianti.domanda` per le domande numeriche: i distrattori derivano da errori tipici della formula, non da numeri scelti a occhio; `controlli/distrattori.txt` dice quale errore produce ogni alternativa.
- Le varianti (Fila B, assenti) si cercano con `cerca_dati` e si confrontano con `confronta_onere`; i dati restano da approvare dal docente.
- L'agente non assegna punteggi né voti: i calcoli riguardano la soluzione di riferimento, non gli elaborati degli alunni.
