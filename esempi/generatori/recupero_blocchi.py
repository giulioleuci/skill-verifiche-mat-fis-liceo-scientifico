"""Sei punti sui minimi, da verificare nei 90 minuti disponibili."""
BLOCCHI = {  # nome completo dell'argomento (come nelle schede) -> (voce della griglia, [esercizi])
    "Disequazioni e sistemi di disequazioni": ("Disequazioni e sistemi: studio del segno e insieme delle soluzioni", [
        r"Risolvi la disequazione $2x-5>3x+1$ e rappresenta l'insieme delle soluzioni sulla retta reale.",
        r"Risolvi la disequazione $(x-1)(x+4)\le 0$ studiando il segno dei due fattori.",
        r"Risolvi il sistema $\begin{cases}2x-1>3\\ x+4\le 9\end{cases}$ e scrivi la soluzione con la notazione degli intervalli.",
    ]),
    "Retta": ("Retta: equazione, parallele, perpendicolari e distanze", [
        r"Sono dati i punti $A(1,-1)$ e $B(5,7)$. Scrivi l'equazione della retta $AB$ e calcola la lunghezza del segmento $AB$.",
        r"Scrivi l'equazione della retta per $C(0,5)$ parallela a $r:\ y=-3x+1$ e di quella per $C$ perpendicolare a $r$.",
        r"Calcola la distanza del punto $P(2,-3)$ dalla retta $3x-4y+2=0$.",
    ]),
    "Fasci di rette": ("Fasci di rette: centro e rette particolari", [
        r"Dato il fascio di rette $k\,(x+y-1)+(x-y+3)=0$, determina il centro del fascio.",
        r"Nel fascio $k\,(x+y-1)+(x-y+3)=0$ determina la retta che passa per il punto $(2,0)$.",
        r"Nel fascio $k\,(x+y-1)+(x-y+3)=0$ determina la retta parallela all'asse $x$ e verifica che passa per il centro.",
    ]),
    "Retta nel piano in forma parametrica": ("Retta in forma parametrica: vettore direttore e passaggio alla forma cartesiana", [
        r"Scrivi le equazioni parametriche della retta per $A(1,2)$ e $B(4,6)$, indicando un vettore direttore.",
        r"Data la retta $x=2-t,\ y=1+3t$, scrivine l'equazione in forma cartesiana e trova il punto che si ottiene per $t=2$.",
        r"Verifica se il punto $P(5,-5)$ appartiene alla retta $x=2-t,\ y=1+3t$.",
    ]),
}

SIGLE = {"Disequazioni e sistemi di disequazioni": "diseq_algebriche", "Retta": "retta_analitica", "Fasci di rette": "fasci_rette",
         "Retta nel piano in forma parametrica": "retta_param"}


def esercizi(argomenti):
    """[(argomento, [esercizi])] per una versione: sei esercizi in tutto, a turno fra gli argomenti (primi argomenti con un esercizio in più)."""
    n, k = 6, len(argomenti)
    return [(a, BLOCCHI[a][1][:n // k + (i < n % k)]) for i, a in enumerate(argomenti)]


def tempi(testo):
    if "rappresenta" in testo:
        return (2, 2, 3, 2, 2, 1)
    if "segno" in testo or "sistema" in testo:
        return (2, 2, 4, 2, 2, 2)
    if "Verifica" in testo or "distanza" in testo:
        return (2, 2, 3, 0, 2, 2)
    if "lunghezza" in testo or "perpendicolare" in testo or "cartesiana" in testo:
        return (2, 3, 5, 0, 3, 2)
    return (2, 3, 4, 0, 3, 2)
