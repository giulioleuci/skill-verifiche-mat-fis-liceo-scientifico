#!/usr/bin/env python3
"""Griglie d'esame (matematica, fisica, mista), solo su richiesta del docente: evidenze -> registro con --griglia ->
check -> correttore LaTeX (boxind/boxdat, \\tabpuntiesame) -> PDF, più la prova dello studente.
Esecuzione: python3 genera_esami.py. I testi stanno in questo file; i template si leggono da verifiche-mat-fis/assets."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import PY, RADICE, SKILL, prepara, scaletta, script, verifica  # noqa: E402

CARTELLE = {"matematica": "05_ESAME_MATEMATICA", "fisica": "06_ESAME_FISICA", "mista": "07_ESAME_MISTA"}
QUI = Path(__file__).resolve().parent
NOMI_IND = {"ANA": "ANA", "IND": "IND", "SVI": "SVI", "ARG": "ARG", "DAT": "DAT"}

ESAMI = {
 "matematica": dict(
  classe="Classe quinta, liceo scientifico \\textperiodcentered\\ Prova modellata sulla seconda prova di matematica",
  ordine=("ANA", "IND", "SVI", "ARG"), rinomina=r"\renewcommand{\nomeANA}{Comprendere}\renewcommand{\nomeSVI}{Sviluppare il processo risolutivo}",
  sigle={"studio_funzione": "Studio di funzione", "integrale_definito": "Integrale definito e impropri", "continuita_asintoti": "Continuità e asintoti"},
  esercizi={"1": ("Problema", r"Sia $f(x)=x\,e^{-x}$. (a) Determina dominio, limiti agli estremi e asintoti. (b) Studia monotonia ed estremi. (c) Studia concavità e flessi. (d) Calcola l'area della regione fra il grafico, l'asse $x$ e le rette $x=0$ e $x=1$. (e) Commenta la coerenza dei risultati con l'andamento del grafico."),
            "2": ("Quesito", r"Dimostra che l'equazione $x\,e^{-x}=\tfrac14$ ha esattamente due soluzioni reali e localizzale in intervalli di ampiezza $1$.")},
  ev=[
   ("1", "ANA", "studio_funzione", 70, "1A", "Individua dominio e limiti da calcolare", [r"La funzione è definita e continua su $\mathbb R$: nessuna condizione di esistenza.", r"I limiti rilevanti sono per $x\to-\infty$ e $x\to+\infty$."]),
   ("1", "SVI", "studio_funzione", 40, "1", "Calcola limiti e asintoto", [r"$\lim_{x\to-\infty}xe^{-x}=-\infty$.", r"$\lim_{x\to+\infty}xe^{-x}=0$ (l'esponenziale prevale): asintoto orizzontale $y=0$."]),
   ("1", "IND", "studio_funzione", 100, "2A", "Sceglie il segno della derivata prima", [r"Monotonia ed estremi si studiano con il segno di $f'$.", r"I punti stazionari si trovano con $f'(x)=0$."]),
   ("1", "SVI", "studio_funzione", 50, "1", "Calcola $f'$ e individua il massimo", [r"$f'(x)=(1-x)e^{-x}$.", r"$f'>0$ per $x<1$ e $f'<0$ per $x>1$.", r"Massimo assoluto in $\left(1,\frac1e\right)$."]),
   ("1", "IND", "studio_funzione", 70, "2", "Sceglie la derivata seconda", [r"Concavità e flessi si studiano con il segno di $f''$."]),
   ("1", "SVI", "studio_funzione", 40, "1", "Calcola $f''$ e il flesso", [r"$f''(x)=(x-2)e^{-x}$.", r"Flesso in $\left(2,\frac2{e^2}\right)$: concavità verso il basso per $x<2$, verso l'alto per $x>2$."]),
   ("1", "ANA", "integrale_definito", 130, "2A", "Traduce l'area in un integrale", [r"Su $[0,1]$ è $f\ge0$: l'area è $\int_0^1 xe^{-x}\,dx$."]),
   ("1", "IND", "integrale_definito", 80, "2", "Sceglie l'integrazione per parti", [r"Il prodotto $x\cdot e^{-x}$ si integra per parti con $u=x$ e $dv=e^{-x}dx$."]),
   ("1", "SVI", "integrale_definito", 120, "2", "Calcola l'integrale", [r"$\int xe^{-x}dx=-xe^{-x}-e^{-x}+c$.", r"$\int_0^1xe^{-x}dx=1-\frac2e\approx\ris{m.area}$."]),
   ("1", "ARG", "studio_funzione", 150, "2", "Commenta la coerenza con il grafico", [r"Il massimo vale $\frac1e\approx\ris{m.max}$: su $[0,1]$ l'area è minore di $\ris{m.max}$, coerente con $\ris{m.area}$.", r"Crescita fino a $x=1$, flesso in $x=2$ e tendenza a $0$ concordano con i segni di $f'$, $f''$ e con l'asintoto.", r"[]\begin{center}\ris{m.grafico}\end{center}"]),
   ("2", "ANA", "continuita_asintoti", 50, "3A", "Individua le proprietà utili", [r"$f$ cresce su $(-\infty,1]$ da $-\infty$ a $\frac1e$ e decresce su $[1,+\infty)$ da $\frac1e$ a $0$.", r"Per $x\le0$ è $f\le0<\frac14$: le soluzioni sono in $x>0$."]),
   ("2", "IND", "continuita_asintoti", 50, "3", "Sceglie valori intermedi e monotonia", [r"Su ogni tratto monotono la continuità assicura l'esistenza e la monotonia l'unicità."]),
   ("2", "ARG", "continuita_asintoti", 50, "3", "Motiva e localizza le due soluzioni", [r"$f(0)=0<\frac14<f(1)=\frac1e$: una soluzione in $(0,1)$, unica per la crescita.", r"$f(2)=\frac2{e^2}\approx\ris{m.f2}>\frac14>f(3)=\frac3{e^3}\approx\ris{m.f3}$: una soluzione in $(2,3)$, unica per la decrescita.", r"Non ce ne sono altre."]),
  ]),
 "fisica": dict(
  classe="Classe quarta, liceo scientifico \\textperiodcentered\\ Prova modellata sulla seconda prova di fisica",
  ordine=("ANA", "SVI", "DAT", "ARG"), rinomina=r"\renewcommand{\nomeSVI}{Sviluppare il processo risolutivo}\renewcommand{\nomeDAT}{Interpretare criticamente i dati}",
  sigle={"lab1_hooke": "Verifica della legge di Hooke", "moto_armonico": "Moto armonico"},
  esercizi={"1": ("Problema, parte sperimentale", r"Una molla è allungata da forze $F=0{,}5;\,1{,}0;\,1{,}5;\,2{,}0;\,2{,}5\ \si{N}$ (errore $\SI{0.01}{N}$) e si misurano gli allungamenti $x=21;\,40;\,62;\,81;\,101\ \si{mm}$ (errore $\SI{1}{mm}$). (a) Rappresenta i dati $F$--$x$ con le barre di errore. (b) Determina la costante elastica con una regressione lineare e la sua incertezza. (c) Discuti se la legge di Hooke è pertinente ai dati."),
            "2": ("Problema, parte teorica", r"Alla molla è appesa una massa di $\SI{0.500}{kg}$ che oscilla verticalmente con ampiezza $\SI{5.0}{cm}$; trascura gli attriti e usa la costante trovata. Scrivi la legge oraria, determina periodo, velocità massima ed energia meccanica, e verifica la coerenza fra l'energia e il lavoro necessario per allungare la molla di $\SI{5.0}{cm}$.")},
  ev=[
   ("1", "ANA", "lab1_hooke", 70, "1A", "Riconosce la legge di Hooke come modello", [r"La forza elastica è proporzionale all'allungamento: $F=kx$.", r"I dati vanno confrontati con una retta per l'origine."]),
   ("1", "DAT", "lab1_hooke", 80, "1", "Rappresenta i dati con barre di errore", [r"Grafico $F$--$x$ con assi etichettati, unità e scala.", r"Barre di errore $\pm\SI{0.01}{N}$ e $\pm\SI{1}{mm}$."]),
   ("1", "DAT", "lab1_hooke", 100, "2A", "Esegue la regressione e ricava $k$ con incertezza", [r"Regressione lineare $F=kx+b$ con il software.", r"$k=\ris{f.k}$; $b$ compatibile con zero."]),
   ("1", "SVI", "lab1_hooke", 60, "1", "Riporta $k$ con unità e cifre corrette", [r"$k$ ha l'unità $\si{N/m}$ e due cifre dopo la virgola dell'incertezza coerenti."]),
   ("1", "ARG", "lab1_hooke", 100, "2", "Valuta la pertinenza del modello", [r"L'intercetta è compatibile con zero e i punti stanno entro le barre di errore.", r"Il modello è pertinente nell'intervallo misurato; oltre il limite elastico potrebbe non valere."]),
   ("2", "ANA", "moto_armonico", 120, "2A", "Riconosce il moto armonico", [r"La forza di richiamo $F=-kx$ proporzionale all'allungamento dà un moto armonico semplice."]),
   ("2", "SVI", "moto_armonico", 120, "2", "Calcola pulsazione e periodo", [r"$\omega=\sqrt{k/m}=\sqrt{\dfrac{\ris{f.k3}}{\SI{0.500}{kg}}}=\ris{f.omega}$.", r"$T=2\pi/\omega=\ris{f.T}$."]),
   ("2", "SVI", "moto_armonico", 120, "2", "Calcola velocità massima ed energia", [r"$v_{\max}=A\omega=\ris{f.vmax}$.", r"$E=\tfrac12kA^2=\ris{f.E}$."]),
   ("2", "DAT", "moto_armonico", 70, "2", "Confronta energia e lavoro", [r"Il lavoro per allungare la molla di $A$ è $\tfrac12kA^2=\ris{f.E}$, uguale all'energia $E$."]),
   ("2", "ARG", "moto_armonico", 100, "3", "Giustifica la coerenza dei risultati", [r"In assenza di attriti l'energia meccanica si conserva: l'energia cinetica massima $\tfrac12mv_{\max}^2$ è uguale a $E$.", r"Il valore di $T$ è compatibile con quello atteso per $k$ e $m$ di questo ordine di grandezza."]),
   ("2", "ANA", "moto_armonico", 60, "3A", "Imposta la legge oraria", [r"$x(t)=A\cos(\omega t+\varphi)$ con $A=\SI{5.0}{cm}$ e fase iniziale scelta dalle condizioni iniziali."]),
  ]),
 "mista": dict(
  classe="Classe quarta, liceo scientifico \\textperiodcentered\\ Prova mista di matematica e fisica",
  ordine=("ANA", "SVI", "DAT", "ARG"), rinomina=r"\renewcommand{\nomeSVI}{Sviluppare il processo risolutivo}\renewcommand{\nomeDAT}{Interpretare, rappresentare, elaborare i dati}",
  sigle={"eq_diff": "Equazioni differenziali", "integrale_definito": "Integrale definito e impropri"},
  esercizi={"1": ("Problema, parte sperimentale", r"Una sfera di massa $\SI{0.50}{kg}$ cade in un fluido con resistenza $-bv$, $b=\SI{2.0}{kg/s}$. Sono misurate le velocità $v=0{,}81;\,1{,}35;\,1{,}95;\,2{,}23;\,2{,}35\ \si{m/s}$ agli istanti $t=0{,}1;\,0{,}2;\,0{,}4;\,0{,}6;\,0{,}8\ \si{s}$. (a) Determina la velocità limite. (b) Rappresenta i dati $v$--$t$ e individua l'andamento. (c) Confronta i dati con $v(t)=\frac{mg}{b}\left(1-e^{-bt/m}\right)$ e stima la costante di tempo. (d) Discuti la compatibilità fra dati e modello."),
            "2": ("Problema, parte teorica", r"Con $v(t)=\frac{mg}{b}\left(1-e^{-bt/m}\right)$: (a) ricava l'accelerazione $a(t)$ e interpreta $a(0)$; (b) imposta e calcola lo spazio percorso nel primo secondo; (c) rappresenta $s(t)$ e confrontalo con la caduta libera; (d) giustifica il comportamento per $t\to\infty$ e la coerenza fisica.")},
  ev=[
   ("1", "ANA", "eq_diff", 70, "1A", "Riconosce la condizione di velocità limite", [r"A velocità limite l'accelerazione è nulla: la forza peso uguaglia la resistenza, $mg=bv_\ell$."]),
   ("1", "SVI", "eq_diff", 60, "1", "Calcola la velocità limite", [r"$v_\ell=\dfrac{mg}{b}=\dfrac{\SI{0.50}{kg}\cdot\SI{9.81}{m/s^2}}{\SI{2.0}{kg/s}}=\ris{m.vl}$."]),
   ("1", "DAT", "eq_diff", 80, "1", "Rappresenta i dati e individua la saturazione", [r"Grafico $v$--$t$ con assi, unità e scala.", r"I dati crescono sempre più lentamente e tendono a $\ris{m.vl}$."]),
   ("1", "DAT", "eq_diff", 100, "2A", "Confronta i dati con il modello e stima $\\tau$", [r"$\tau=m/b=\ris{m.tau}$.", r"Per ogni $t$ misurato il modello dà $\ris{m.v1};\,\ris{m.v2};\,\ris{m.v3};\,\ris{m.v4};\,\ris{m.v5}\ \si{m/s}$, uguali ai dati entro $\ris{m.tol}$."]),
   ("1", "ARG", "eq_diff", 100, "2", "Valuta la compatibilità fra dati e modello", [r"Le differenze sono entro l'incertezza di lettura: dati e modello sono compatibili.", r"Cause di discrepanza: tempo di reazione, resistenza non esattamente lineare."]),
   ("2", "ANA", "integrale_definito", 120, "2A", "Collega accelerazione e derivata di $v$", [r"$a(t)=\dfrac{dv}{dt}$; $a(0)$ è l'accelerazione iniziale quando la resistenza è nulla."]),
   ("2", "SVI", "integrale_definito", 120, "2", "Calcola $a(t)$ e $a(0)$", [r"$a(t)=g\,e^{-bt/m}$.", r"$a(0)=g=\ris{m.g}$."]),
   ("2", "SVI", "integrale_definito", 120, "2", "Integra $v(t)$ per lo spazio", [r"$s(t)=\dfrac{mg}{b}\left[t-\tau\left(1-e^{-t/\tau}\right)\right]$.", r"$s(\SI{1}{s})=\ris{m.vl}\cdot\left[\SI{1}{s}-\ris{m.tau}\cdot(1-e^{-4})\right]=\ris{m.s1}$."]),
   ("2", "DAT", "integrale_definito", 70, "2", "Rappresenta $s(t)$ e confronta con la caduta libera", [r"Grafico di $s(t)$ crescente e quasi lineare per $t\gg\tau$.", r"In caduta libera si avrebbe $\tfrac12gt^2=\ris{m.libera}$: la resistenza riduce molto lo spazio."]),
   ("2", "ARG", "integrale_definito", 100, "3", "Giustifica il limite e la coerenza fisica", [r"Per $t\to\infty$ è $a\to0$ e $v\to v_\ell$: la velocità non supera $\frac{mg}{b}$.", r"Lo spazio nel primo secondo è minore di quello in caduta libera, come atteso."]),
   ("2", "ANA", "integrale_definito", 60, "3A", "Imposta lo spazio come integrale", [r"$s(t)=\int_0^tv(t')\,dt'$ con $s(0)=0$."]),
  ]),
}


def run(*a, **k):
    return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True, **k)


def pdflatex(tex):
    for _ in range(2):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=tex.parent, capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stdout[-1500:])
    for e in ("aux", "log", "out"):
        tex.with_suffix(f".{e}").unlink(missing_ok=True)


def prova(c, nome, d):
    T = (SKILL / "assets/modello_verifica.tex").read_text(encoding="utf-8")
    head, rest = T.split("% Inserire qui le consegne concordate", 1)
    tail = "\\null" + rest.split("\\null", 1)[1]
    tail = re.sub(r"\n% Inserire qui \\supportiprova.*?% Identificativi studente su riga aperta\.\n", "\n", tail, flags=re.S)
    tail = re.sub(r"\n% Sostituire o omettere questa griglia[^\n]*\n\\grigliacompetenze", "\n", tail)
    q = "".join(f"\\question {t}\n" for _, t in d["esercizi"].values())
    f = c / "prove/prova_A.tex"
    f.write_text(head + "\n\\begin{questions}\n" + q + "\\end{questions}\n" + tail, encoding="utf-8")
    pdflatex(f)


def correttore(c, nome, d, rows):
    T = (SKILL / "assets/correttore_template.tex").read_text(encoding="utf-8")
    ordine = d["ordine"]
    g = {i: sum(r["Max"] for r in rows if r["Indicatore"] == i) for i in ordine}
    chiave = lambda i: f"\\h{i}"
    es = list(d["esercizi"])
    b = [f"\\renewcommand{{\\materia}}{{{nome.capitalize()}}}\n\\renewcommand{{\\classe}}{{{d['classe']}}}\n{d['rinomina']}\n\\begin{{document}}\n"
         "\\begin{center}\n{\\LARGE\\bfseries Correttore\\ \\materia}\\\\[3pt]\n\\classe\n\\end{center}\n\n"
         f"\\legendaesame{{{ordine[0]}}}{{{ordine[1]}}}{{{ordine[2]}}}{{{ordine[3]}}}\n\\sez{{Registro delle evidenze}}\n"]
    for e in es:
        righe = "".join(f"{r['ID evidenza']} & {r['Descrizione evidenza']} & intero & \\sigla{{{r['Indicatore']}}} & {r['Max']}\\\\\n" for r in rows if str(r["Esercizio"]) == e)
        sig = ", ".join(sorted({r['Sigla argomento'] for r in rows if str(r['Esercizio']) == e})).replace("_", "\\_")
        b.append(f"\\registrogruppo{{{e}}}{{{sig}}}{{\n{righe}}}\n")
    tr = "".join(f"Esercizio {e} & " + " & ".join(str(sum(r['Max'] for r in rows if str(r['Esercizio']) == e and r['Indicatore'] == i)) for i in ordine)
                 + f" & {sum(r['Max'] for r in rows if str(r['Esercizio']) == e)}\\\\\n" for e in es)
    arg = "".join(f"{s.replace('_', chr(92) + '_')} & {sum(r['Max'] for r in rows if r['Sigla argomento'] == s)}\\\\\n" for s, n in d["sigle"].items())
    b.append("\\riepiloghi{%\n\\begin{tabular}{@{}lrrrrr@{}}\\toprule\n & " + " & ".join(chiave(i) for i in ordine) + " & Tot\\\\\\midrule\n" + tr
             + "\\midrule\nTotale & " + " & ".join(str(g[i]) for i in ordine) + " & 1000\\\\\\bottomrule\n\\end{tabular}}{%\n\\begin{tabular}{@{}lr@{}}\\toprule\nArgomento & Max\\\\\\midrule\n"
             + arg + "\\midrule\nTotale & 1000\\\\\\bottomrule\n\\end{tabular}}\n\n\\inizioesercizi\n")
    for e in es:
        tit, testo = d["esercizi"][e]
        b.append(f"\\esercizio{{Esercizio {e} -- {tit}}}{{}}{{}}{{}}{{}}{{}}\n\\begin{{enun}}\n{testo}\n\\end{{enun}}\n")
        tot = {i: sum(r['Max'] for r in rows if str(r['Esercizio']) == e and r['Indicatore'] == i) for i in ordine}
        b.append("\\tabpuntiesame{%s}{%s}{%s}{%s}{%s}{%s}{%s}{%s}{%d}\n" % (*ordine, *[tot[i] for i in ordine], sum(tot.values())))
        for r in (r for r in rows if str(r["Esercizio"]) == e):
            ind = r["Indicatore"]
            passi = "\n".join(f"\\item {p}" for p in d["_passi"][r["ID evidenza"]])
            b.append(f"\\evidenza{{{r['ID evidenza']}}}{{{e}}}{{{ind}}}{{{r['Sigla argomento'].replace('_', chr(92) + '_')}}}{{{r['Max']}}}\n"
                     f"\\begin{{box{ind.lower()}}}[{r['Descrizione evidenza']}]\n\\begin{{enumerate}}\n{passi}\n\\end{{enumerate}}\n\\end{{box{ind.lower()}}}\n")
    b.append("\\end{document}\n")
    f = c / "correttori/correttore_A.tex"
    f.write_text(T.split("\\begin{document}")[0] + "".join(b), encoding="utf-8")
    script("calcoli.py", "applica", c, "A")  # \\ris{chiave} -> valori da calcoli/risultati.json
    script("calcoli.py", "lint", c, "A", out=c / "controlli/lint_A.txt")  # nessun numero senza origine nei calcoli
    pdflatex(f)


def main():
    for nome, d in ESAMI.items():
        c = prepara(CARTELLE[nome], "prova", pulisci=("prove", "registri", "correttori", "controlli", "calcoli"))
        if not json.loads((c / "progetto.json").read_text(encoding="utf-8")).get("versioni"):
            script("progetto.py", "versione", c, "A", "--durata", 120, "--font", "Palatino", "--fase", "correttore generato")
        nomi = {s: n for s, n in d["sigle"].items()}
        rows, d["_passi"] = [], {}
        for i, (es, ind, sig, mx, liv, tit, passi) in enumerate(d["ev"], 1):
            rid = f"E{i:02d}"
            rows.append({"ID evidenza": rid, "Esercizio": es, "Punto/gruppo": "intero", "Indicatore": ind, "Sigla argomento": sig, "Max": mx,
                         "Descrizione evidenza": tit, "Nome completo argomento": nomi[sig], "Livello": liv})
            d["_passi"][rid] = passi
        (c / "registri/evidenze_A.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        script("registro_evidenze.py", "write", c, "A", "--classe", "medio", "--griglia", nome)
        script("registro_evidenze.py", "check", c, "A", "--classe", "medio", "--griglia", nome, out=c / "controlli/check_A.txt")
        shutil.copy(QUI / f"calcoli_{nome}.py", c / "calcoli/verifica_calcoli.py")  # verifica-calcoli: scrive calcoli/risultati.json
        script("calcoli.py", "esegui", c)
        tempi = {
            "matematica": [(3, 2, 6, 0, 3, 1), (1, 2, 6, 2, 2, 2), (1, 2, 6, 2, 3, 2),
                           (2, 3, 8, 1, 3, 2), (1, 2, 0, 3, 4, 1), (3, 6, 8, 2, 9, 3)],
            "fisica": [(5, 3, 5, 11, 3, 3), (2, 4, 9, 0, 4, 3), (1, 3, 1, 0, 6, 2), (4, 7, 17, 2, 10, 5)],
            "mista": [(4, 2, 3, 0, 2, 1), (1, 2, 2, 7, 2, 1), (2, 3, 6, 0, 3, 2), (1, 2, 2, 0, 4, 1),
                      (2, 2, 4, 0, 3, 2), (1, 3, 6, 0, 4, 2), (1, 3, 4, 5, 3, 2), (1, 3, 3, 0, 5, 2)]
        }
        stime = iter(tempi[nome])
        punti = []
        for n, (_, testo) in d["esercizi"].items():
            intro, *parti = re.split(r" \([a-e]\) ", testo)
            punti.append((n, 2 if n == "1" else 3, intro, None if parti else next(stime)))
            for i, t in enumerate(parti):
                punti.append((n + "abcde"[i], 1 if not i else 2, t, next(stime)))
        scaletta(c, "A", 120, punti, f"Griglia di esame {nome}. Nessun formulario.")
        script("progetto.py", "approva", c, "A", "scaletta", "--conferma", "Approvata dal docente (esempio)")
        prova(c, nome, d)
        script("progetto.py", "traccia", c, "A")
        script("progetto.py", "approva", c, "A", "registro", "--classe", "medio", "--conferma", "Approvato dal docente (esempio)")
        correttore(c, nome, d, rows)
        verifica(c)
        print(nome, "ok")


if __name__ == "__main__":
    main()
