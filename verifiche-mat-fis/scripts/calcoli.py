#!/usr/bin/env python3
"""Calcoli automatici delle prove: esecuzione degli script, numeri del correttore dai risultati, controllo dei numeri, ricette per argomento.

Uso: calcoli.py esegui NN_NOME [FILE] [--versione V]       esegue calcoli/FILE (default verifica_calcoli.py, che riparte da risultati.json vuoto) con le ricette della skill; salva calcoli/esito.txt (esito_<FILE>.txt se non il default)
     calcoli.py applica NN_NOME V           inserisce in correttore e svolgimento di V le definizioni \\ris{chiave} da calcoli/risultati.json (exit 1 se manca una chiave)
     calcoli.py lint NN_NOME V [--avviso]   numeri del correttore e dello svolgimento che non vengono dai calcoli, dalla prova o dalle costanti (exit 1; --avviso: solo elenco)
     calcoli.py ricette [NN_NOME V]         ricetta per ogni argomento delle schede; con cartella e versione, per gli argomenti delle evidenze (controlli/ricette_<V>.txt)
     calcoli.py costanti                    costanti della skill (fonte unica) con la fonte: «CODATA» va proposta e confermata dal docente prima di usarla in una prova
Moduli (import dagli script in calcoli/): calc_mat, calc_fis, calc_lab, calc_varianti, calc_risultati. Flusso e regole: references/calcoli.md.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cartelle
import calc_fis
import calc_risultati as cr

AQUI = Path(__file__).resolve().parent
RICETTE = """
grandezze_fisiche = fis.converti fis.verifica_dimensioni | grafici_proporzionalita = lab.regressione lab.tikz_dati | incertezza_misura = lab.misura lab.arrotonda
propagazione_errori = lab.propaga | vettori_scomposizione = fis.scomponi | vettori_somma = fis.scomponi | forze = fis.scomponi fis.piano_inclinato | equilibrio_punto_materiale = fis.scomponi
equilibrio_corpo_rigido = fis.equilibrio_momenti | leve_risultante = fis.equilibrio_momenti | pressione_fluidi = fis.stevino | statica_fluidi = fis.stevino fis.archimede
riflessione_rifrazione = fis.snell | specchi_lenti = fis.lente_sottile | cinematica_mru = fis.mua | cinematica_mrua = fis.mua | composizione_moti = fis.scomponi
moto_proiettile = fis.moto_parabolico | moto_circolare_uniforme = fis.circolare | moto_armonico = fis.molla fis.pendolo_semplice | leggi_dinamica = fis.piano_inclinato
applicazioni_dinamica = fis.piano_inclinato | lavoro = fis.lavoro_variabile | energia = fis.lavoro_variabile | conservazione_energia = fis.rotolamento_discesa fis.moto_parabolico
temperatura_calore = fis.calore_scambiato fis.temperatura_equilibrio | dilatazione_propagazione = fis.dilatazione | cambiamenti_stato = fis.calore_scambiato
moto_parabolico = fis.moto_parabolico | moto_circolare_accelerato = fis.circolare | principi_dinamica = fis.piano_inclinato | lavoro_traiettorie_generiche = fis.lavoro_variabile
conservazione_energia_mecc = fis.rotolamento_discesa fis.moto_parabolico | relativita_galileiana = fis.scomponi | sistemi_non_inerziali = fis.scomponi | quantita_moto = fis.urto_1d
momento_angolare = fis.momento_inerzia | teorema_impulso = fis.urto_1d | urti_anelastici = fis.urto_1d | urti_elastici = fis.urto_1d | urti_due_dimensioni = fis.urto_obliquo
centro_massa = fis.centro_massa | dinamica_rotazionale = fis.momento_inerzia | huygens_rotolamento = fis.huygens_steiner fis.rotolamento_discesa | gravitazione = fis.gravita
energia_gravitazionale = fis.gravita | dinamica_fluidi = fis.bernoulli | leggi_gas = fis.gas fis.trasformazione | primo_principio = fis.trasformazione | macchine_termiche = fis.ciclo
entropia = fis.entropia_scambio fis.trasformazione | teoria_cinetica = fis.teoria_cinetica | onde_interferenza = fis.young | onde_stazionarie = fis.onde_stazionarie
luce_interferenza_diffrazione = fis.young fis.reticolo | luce_approfondimenti = fis.reticolo | carica_coulomb = fis.coulomb | polarizzazione_isolanti = fis.coulomb
campo_elettrico = fis.campo_puntiforme | flusso_gauss = fis.campo_puntiforme | campi_distribuzioni_simm = fis.campo_puntiforme | potenziale_elettrico = fis.campo_puntiforme
conduttori_equilibrio = fis.campo_puntiforme | condensatori = fis.condensatore_piano | corrente_ohm = fis.resistenze fis.potenza_joule | circuiti_resistenze = fis.resistenze
circuiti_kirchhoff = fis.kirchhoff | circuiti_rc = fis.rc_carica | conduzione_altri_mezzi = fis.resistenze | campo_magnetico_lorentz = fis.lorentz_circolare fis.campo_filo
flusso_circuitazione_magn = fis.campo_solenoide fis.campo_filo | fenomeni_magnetici_applic = fis.lorentz_circolare fis.campo_filo | magnetismo_complementi = fis.campo_solenoide
induzione_elettromagnetica = fis.fem_indotta | autoinduzione_energia = fis.fem_indotta | corrente_alternata = fis.valore_efficace fis.trasformatore | circuiti_rlc_lc = fis.rlc_serie
onde_em = fis.onda_em | spettro_em = fis.onda_em fis.fotone | relativita_tempo_spazio = fis.gamma fis.lorentz | doppler_relativistico = fis.doppler_relativistico
spaziotempo_velocita = fis.composizione_velocita fis.lorentz | dinamica_relativistica = fis.energia_relativistica | corpo_nero_fotoni = fis.wien fis.stefan_boltzmann fis.fotone
modelli_atomici_bohr = fis.bohr_energia fis.rydberg_lunghezza_onda | esperimenti_atomici = lab.carica_elementare | dualismo_onda_corpuscolo = fis.de_broglie fis.effetto_fotoelettrico
atomo_quantistico_laser = fis.fotone | decadimento_fissione_fusione = fis.decadimento fis.difetto_massa_energia | nuclei_radioattivita = fis.decadimento
relativita_generale_cosmo = fis.gravita fis.gamma | lab1_strumenti_misura = lab.misura | lab1_misure_ripetute = lab.misura lab.arrotonda | lab1_misure_indirette = lab.propaga
lab1_tabelle_grafici = lab.tikz_dati | lab1_compatibilita = lab.compatibilita | lab1_densita = lab.propaga | lab1_pendolo_g = lab.pendolo | lab1_hooke = lab.regressione
lab1_archimede = fis.archimede | lab1_parallelogramma = fis.scomponi | lab1_piano_inclinato = fis.piano_inclinato | lab1_attrito_statico = fis.piano_inclinato
lab1_leve = fis.equilibrio_momenti | lab1_rifl_rifraz = fis.snell | lab1_lenti = fis.lente_sottile | lab2_grafici_andamenti = lab.regressione | lab2_propagazione_incertezze = lab.propaga
lab2_compatibilita_modello = lab.compatibilita | lab2_rotaia_moti = lab.regressione | lab2_secondo_principio = lab.regressione | lab2_cons_energia = lab.compatibilita
lab2_termoscopio = lab.regressione | lab2_dilatazione = lab.regressione fis.dilatazione | lab2_calore_specifico = fis.temperatura_equilibrio | lab2_passaggi_stato = lab.regressione
lab3_analisi_regressione = lab.regressione lab.regressione_xy | lab3_errori_sist_casuali = lab.misura | lab3_cons_qdm = lab.conservazione_qdm | lab3_leggi_gas = lab.boyle lab.zero_assoluto
lab3_calore_lavoro = lab.calore_lavoro | lab4_grafici_linearizzazione = lab.linearizza | lab4_compatibilita_modello = lab.compatibilita | lab4_multimetro = lab.misura lab.propaga
lab4_ohm = lab.regressione lab.regressione_xy | lab4_kirchhoff = fis.kirchhoff | lab4_joule = fis.potenza_joule | lab4_resistenze = fis.resistenze
lab4_campo_terrestre = fis.campo_solenoide | lab4_ondoscopio = fis.onde_stazionarie | lab4_young = fis.young | lab4_reticoli = fis.reticolo
lab5_analisi_dati = lab.regressione lab.regressione_xy | lab5_compatibilita_modello = lab.compatibilita | lab5_induzione = fis.fem_indotta | lab5_elettroni_qual = lab.carica_elementare
lab5_righe_spettrali = lab.balmer | lab5_carica_massa = lab.e_su_m | numeri_n_z_q = mat.semplifica | prop_percentuali = mat.percentuale | monomi = mat.semplifica mat.equivalenti
polinomi = mat.semplifica mat.equivalenti mat.scomponi | funzioni = mat.dominio | funzioni_composizione = mat.dominio | eq_lineari = mat.risolvi | diseq_lineari = mat.disequazione
div_polinomi = mat.dividi | scomp_raccoglimenti = mat.scomponi | scomp_prodotti_notevoli = mat.scomponi | scomp_trinomi = mat.scomponi | scomp_ruffini = mat.scomponi mat.dividi
frazioni_algebriche = mat.semplifica mat.dominio | eq_fratte = mat.risolvi | eq_letterali = mat.risolvi | diseq_fratte = mat.disequazione mat.tabella_segni
diseq_letterali = mat.disequazione | stat_descrittiva = mat.indici | triangoli = mat.triangolo | triangoli_complementi = mat.triangolo | isometrie = mat.trasforma
radicali_proprieta = mat.semplifica | radicali_operazioni = mat.semplifica | piano_cartesiano = mat.retta_per_punti | funzione_lineare = mat.retta_per_punti
sistemi_sostituzione = mat.sistema mat.sistema_lineare | sistemi_confronto = mat.sistema mat.sistema_lineare | sistemi_riduzione = mat.sistema mat.sistema_lineare
sistemi_cramer = mat.sistema_lineare | sistemi_lineari = mat.sistema mat.sistema_lineare | sistemi_letterali_matrici = mat.sistema_lineare
retta = mat.retta_per_punti mat.distanza_punto_retta mat.area_triangolo | eq_2grado = mat.risolvi | eq_parametriche_2grado = mat.risolvi mat.disequazione
parabola = mat.parabola_3p mat.tangenti_da_punto | sistemi_2grado = mat.sistema | diseq_2grado = mat.disequazione | eq_diseq_grado_sup = mat.risolvi mat.disequazione
eq_polinomiali_sistemi = mat.sistema | eq_diseq_irrazionali = mat.risolvi mat.disequazione | eq_diseq_val_assoluto = mat.risolvi mat.disequazione | probabilita = mat.combinatoria
poligoni_inscr_circoscr = mat.triangolo mat.poligono_regolare | poligoni_regolari_aree = mat.poligono_regolare mat.triangolo mat.area_triangolo | equiestensione_cerchio = mat.triangolo
pitagora_euclide = mat.triangolo | talete_similitudine = mat.triangolo | similitudine_trigonometria = mat.triangolo | diseq_algebriche = mat.disequazione
val_ass_irrazionali = mat.risolvi mat.disequazione | funzioni_proprieta = mat.dominio mat.studio_funzione | successioni_progressioni = mat.progressione_aritmetica mat.progressione_geometrica
piano_cart_segmento = mat.retta_per_punti mat.asse_segmento | retta_analitica = mat.retta_per_punti mat.distanza_punto_retta | fasci_rette = mat.fascio mat.k_per_punto
retta_param = mat.retta_per_punti | parabola_analitica = mat.parabola_3p mat.tangenti_da_punto | fasci_parabole = mat.fascio mat.k_per_punto
circonferenza_analitica = mat.circonferenza_3p mat.tangenti_da_punto | fasci_circonferenze = mat.fascio mat.k_per_punto | ellisse = mat.intersezioni mat.tangenti_da_punto
iperbole = mat.intersezioni mat.tangenti_da_punto | coniche = mat.intersezioni mat.tangenti_da_punto | exp_funzione = mat.tikz_funzione | exp_eq_elementari = mat.risolvi
exp_diseq_elementari = mat.disequazione | exp_eq_non_elementari = mat.risolvi | exp_diseq_non_elementari = mat.disequazione | log_funzione = mat.tikz_funzione
log_eq_elementari = mat.risolvi | log_diseq_elementari = mat.disequazione | log_eq_non_elementari = mat.risolvi | log_diseq_non_elementari = mat.disequazione
stat_distribuzioni = mat.indici | stat_indici_variabilita = mat.indici | gon_funzioni = mat.risolvi_gon | gon_grafici = mat.tikz_funzione | gon_formule = mat.equivalenti
gon_formule_avanzate = mat.equivalenti | eq_gon_elementari = mat.risolvi_gon | diseq_gon_elementari = mat.risolvi_gon mat.disequazione | eq_gon_non_elementari = mat.risolvi_gon
diseq_gon_non_elementari = mat.risolvi_gon mat.disequazione | eq_gon_avanzate = mat.risolvi_gon | trig_rettangoli = mat.triangolo | trig_qualunque = mat.triangolo
complessi_algebrica = mat.complesso | complessi_trig = mat.complesso mat.radici_complesse | geom_solida = mat.solido | spazio_analitica = mat.piano_3p mat.distanza_punto_piano
geom_solida_complementi = mat.solido | trasf_geometriche = mat.trasforma | trasf_avanzate = mat.trasforma | calcolo_combinatorio = mat.combinatoria
prob_eventi_somma_prod = mat.combinatoria | prob_condizionata_bayes = mat.bayes | prove_ripetute = mat.binomiale | funzioni_reali = mat.dominio | successioni_induzione = mat.limite
limiti = mat.limite | limiti_forme_indeterminate = mat.limite | limiti_notevoli = mat.limite | limiti_confronto = mat.limite | continuita_asintoti = mat.limite mat.asintoti
derivata_definizione = mat.derivata mat.limite | derivate_fondamentali = mat.derivata | derivate_regole = mat.derivata | differenziale = mat.derivata
teoremi_calcolo_diff = mat.derivata mat.risolvi | teorema_cauchy = mat.derivata mat.risolvi | max_min_flessi = mat.studio_funzione | max_min_derivate_succ = mat.studio_funzione
problemi_max_min = mat.derivata mat.studio_funzione | studio_funzione = mat.studio_funzione mat.tikz_funzione | integrali_immediati = mat.integrale | integrali_notevoli = mat.integrale
integrali_parti = mat.integrale | integrali_sostituzione = mat.integrale | integrali_fratte = mat.integrale | integrale_definito = mat.integrale_definito
volumi_solidi = mat.volume_rotazione | metodi_numerici = mat.bisezione mat.newton mat.integrazione_numerica | eq_diff = mat.ode
var_casuali_discrete = mat.distribuzione_discreta mat.binomiale mat.poisson | var_casuali_continue = mat.normale_cdf
"""


def ricette():
    """{sigla: [funzione, ...]} dalla tabella RICETTE."""
    r = {}
    for voce in re.split(r"\n|\|", RICETTE):
        if "=" in voce:
            s, f = voce.split("=")
            r[s.strip()] = f.split()
    return r


def esegui(c, file="verifica_calcoli.py", versione=None):
    d = cartelle.percorso(c, "calcoli", crea=True)
    variante = re.fullmatch(r"verifica_calcoli_(" + cartelle.V + r")\.py", file)
    if variante:
        if versione and versione != variante[1]:
            sys.exit("Versione incompatibile con il nome dello script")
        versione = variante[1]
    nome = f"risultati_{cartelle.valida_versione(versione)}.json" if versione else "risultati.json"
    if Path(file).name != file or not file.endswith(".py"):
        sys.exit("Indica un file Python di calcoli/")
    blocco = (d / nome).with_suffix(".incompleto")
    blocco.touch()
    if not (d / file).is_file():
        sys.exit(f"{d / file}: script dei calcoli inesistente")
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        destinazione = Path(tmp).resolve() / nome
        env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(AQUI), os.environ.get("PYTHONPATH", "")]),
               "CALCOLI_OUTPUT": str(destinazione), "PYTHONOPTIMIZE": "0"}
        r = subprocess.run([sys.executable, file], cwd=d, capture_output=True, text=True, env=env)
        out = r.stdout + r.stderr
        esito = "esito.txt" if file == "verifica_calcoli.py" else f"esito_{Path(file).stem}.txt"
        (d / esito).write_text(out, encoding="utf-8")
        print(out, end="")
        if r.returncode:
            sys.exit(f"{file}: un controllo non e' tornato (exit {r.returncode}): non usare i risultati")
        if not destinazione.exists():
            destinazione.write_text("{}\n")
        n = len(json.loads(destinazione.read_text(encoding="utf-8")))
        destinazione.replace(d / nome)
        blocco.unlink()
    print(f"ok: {file}, {n} risultati in {nome}")


def documenti(c, v):
    return [(ruolo, p) for ruolo in ("correttore", "svolgimento") if (p := cartelle.percorso(c, ruolo, v)).is_file()]


def applica(c, v):
    ris = cr.Risultati.leggi_versione(c, v)
    mancanti, inutili = [], set(ris.d)
    for ruolo, p in documenti(c, v):
        tex, manca, non_usate = cr.applica(p.read_text(encoding="utf-8"), ris)
        p.write_text(tex, encoding="utf-8")
        mancanti += [f"{p.name}: {k}" for k in manca]
        inutili &= set(non_usate)  # inutilizzata solo se nessun documento la usa
        print(f"{p.name}: {len(ris.d)} definizioni inserite")
    if inutili:
        print(f"chiavi di risultati.json mai usate: {', '.join(sorted(inutili))}")
    if mancanti:
        sys.exit("chiavi usate nel .tex e assenti da risultati.json:\n  " + "\n  ".join(mancanti))


def lint(c, v, avviso=False, ruoli=None):
    ris = cr.Risultati.leggi_versione(c, v)
    prova = cartelle.percorso(c, "prova", v)
    ok = cr.numeri_ammessi(ris, prova.read_text(encoding="utf-8") if prova.is_file() else "")
    righe = []
    for ruolo, p in documenti(c, v):
        if ruoli is not None and ruolo not in ruoli:
            continue
        testo = p.read_text(encoding="utf-8")
        aggiornato, assenti, _ = cr.applica(testo, ris)
        if assenti or (cr.INIZIO in testo and aggiornato != testo):
            sys.exit(f"{p.name}: risultati mancanti o superati, ricomponi il sorgente")
        orfani = cr.lint(testo, ok)
        righe.append(f"{p.name}: " + (f"{len(orfani)} numeri senza origine nei calcoli: {', '.join(orfani)}" if orfani else "ok"))
        righe += [f"  -> registra il valore in calcoli/ (Risultati.num) e scrivi \\ris{{chiave}}, oppure giustificalo con «% ok-numeri» sulla riga"] * bool(orfani)
    out = cartelle.percorso(c, "controlli", crea=True) / f"lint_{v}.txt"
    out.write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))
    if not avviso and any("senza origine" in r for r in righe):
        sys.exit(1)


def elenco_ricette(c=None, v=None):
    R, S = ricette(), cartelle.sigle_schede()
    if c is None:
        senza = sorted(s for s in S if s not in R)
        print(f"{len(R)} argomenti su {len(S)} con ricetta; senza ricetta (script ad hoc con sympy/stdlib): {', '.join(senza)}")
        return
    path = cartelle.percorso(c, "evidenze", v)
    ev = json.loads(path.read_text(encoding="utf-8"))
    ev = ev["evidenze"] if isinstance(ev, dict) else ev
    sigle = sorted({e.get("Sigla argomento", "") for e in ev} - {""})
    righe = [f"{s}: " + (" ".join(R[s]) if s in R else ("sigla delle schede senza ricetta: script ad hoc, con verifica a due vie" if s in S else "sigla non delle schede: scegli la ricetta con `calcoli.py ricette` (elenco per argomento)")) for s in sigle]
    (cartelle.percorso(c, "controlli", crea=True) / f"ricette_{v}.txt").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


def costanti():
    for k, c in calc_fis.COSTANTI.items():
        print(f"{k:10} {c['nome']:42} {c['valore']:<12.6g} {c['unita']:14} {'da confermare (CODATA)' if c['fonte'] == 'CODATA' else 'supporti_fisica.md'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n in ("esegui", "applica", "lint", "ricette", "costanti"):
        p = sub.add_parser(n)
        if n != "costanti":
            p.add_argument("cartella", nargs=None if n != "ricette" else "?")
        if n == "esegui":
            p.add_argument("--versione")
            p.add_argument("file", nargs="?", default="verifica_calcoli.py")
        if n in ("applica", "lint"):
            p.add_argument("versione")
        if n == "ricette":
            p.add_argument("versione", nargs="?")
        if n == "lint":
            p.add_argument("--avviso", action="store_true")
    a = ap.parse_args()
    {"esegui": lambda: esegui(a.cartella, a.file, a.versione), "applica": lambda: applica(a.cartella, a.versione),
     "lint": lambda: lint(a.cartella, a.versione, a.avviso), "ricette": lambda: elenco_ricette(a.cartella, a.versione),
     "costanti": costanti}[a.cmd]()
