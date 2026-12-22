#!/usr/bin/env python3
"""Cartelle numerate delle prove (NN_NOME) e schema unico dei percorsi: tutti gli script ricavano i file da qui.

Uso: cartelle.py nuova NOME --tipo prova|quiz [--importata] [--radice DIR]   crea la cartella successiva e stampa il percorso
     cartelle.py elenco [--radice DIR]                                       tipo, fase e file di statistiche di ogni cartella
     cartelle.py verifica NN_NOME                                            controlla lo schema (exit 1 se ci sono difformita')
     cartelle.py migra NN_NOME [--versione V] [--applica]                    porta il vecchio layout a quello attuale (senza --applica: elenca soltanto)
     cartelle.py migra DIR --ods [--applica]                                 rigenera in ODS i vecchi XLSX (.xlsx -> _DEPRECATO.xlsx); chiedi conferma al docente
     cartelle.py migra DIR --approvazioni [--applica]                        sposta le approvazioni da progetto.json ad approvazioni.json
     cartelle.py migra DIR --glossario [--applica]                           rinomina i campi del glossario (standard -> base, richieste -> punti)
Tipo prova (verifiche, varianti, recuperi, laboratorio, griglie d'esame): file con suffisso _<V> (A, B, ASS, REC, A_ADATTATA...).
Tipo quiz: un solo quiz per cartella. --importata: solo punteggi anonimi del docente (nessun file generato dalla skill).
Struttura e privacy: references/cartelle.md. La radice (default: cartella corrente) la sceglie il docente; non si rinumera mai.
"""
import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

SCHEDE = Path(__file__).resolve().parent.parent / "references" / "schede"


def sigle_schede():
    """sigla -> (nome, scheda) da tutte le schede (markdown): le uniche sigle ammesse per gli argomenti."""
    import schede
    r = {}
    for f in sorted(SCHEDE.glob("*.md")):
        for a in schede.carica(f)["argomenti"]:
            if r.setdefault(a["sigla"], (a["nome"], f.stem))[0] != a["nome"]:
                raise ValueError(f"Sigla ambigua nelle schede: {a['sigla']}")
    return r


def argomenti(preferenze):
    """Le rinomine cambiano solo la dicitura mostrata, mai la coppia negli scambi."""
    nomi = {s: n for s, (n, _) in sigle_schede().items()}
    usati = {n.casefold(): s for s, n in nomi.items()}
    for campo in ("diciture", "locali"):
        for sigla, nome in preferenze.get(campo, {}).items():
            if (not re.fullmatch(r"[a-z0-9_]+", sigla) or sigla == "trasversale"
                    or not isinstance(nome, str) or not nome.strip() or nome != nome.strip()
                    or (sigla in nomi) != (campo == "diciture")
                    or usati.get(nome.casefold(), sigla) != sigla):
                raise ValueError(f"Argomento ambiguo o non valido: {sigla} = {nome}")
            usati[nome.casefold()] = sigla
            if campo == "locali":
                nomi[sigla] = nome
    return nomi


def nomi_file(path):
    c = Path(path).parent.parent
    return argomenti(progetto(c).get("preferenze", {}) if (c / "progetto.json").is_file() else {})


V = r"[A-Z0-9]+(?:_[A-Z0-9]+)*"  # ID versione: A, B, ASS, REC, A_ADATTATA, A_TEMPO...
NN = re.compile(r"^(\d{2,})_")
LIBERA, PER_VERSIONE = "libera", "versione"

# cartella -> nomi consentiti ({V} = ID versione), "libera" (qualunque file) o "versione" (sottocartelle <V>/ con contenuto libero)
SCHEMA = {
    "prova": {"scalette": ["scaletta_{V}.md"],
              "prove": ["prova_{V}.tex", "prova_{V}.pdf"],
              "registri": ["registro_{V}.ods", "registro_{V}_DEPRECATO.xlsx", "evidenze_{V}.json", "derivazioni_{V}.json", "copertura_{V}.json"],
              "correttori": ["soluzione_{V}.json", "correttore_{V}.tex", "correttore_{V}.pdf", "svolgimento_{V}.tex", "svolgimento_{V}.pdf"],
              "calcoli": LIBERA, "controlli": LIBERA,
              "consegne": PER_VERSIONE, "correzioni": PER_VERSIONE, "statistiche": PER_VERSIONE},
    "quiz": {"domande": [r"domande\.ods", r"domande_DEPRECATO\.xlsx", r"domande_[a-z0-9_]+\.json"],
             "varianti": [r"quiz_[A-Z0-9]{4}\.(?:tex|pdf)", r"quiz_[A-Z0-9]{4}_A3\.(?:tex|pdf)", r"quiz_chiavi\.(?:json|ods)", r"quiz_chiavi_DEPRECATO\.xlsx"],
             "stampa": [r"quiz_stampa\.pdf"],
             "controlli": LIBERA, "consegne": LIBERA, "correzioni": LIBERA, "statistiche": LIBERA},
}
# cartelle assenti nelle cartelle importate: nessun file generato dalla skill
NON_IMPORTATA = {"prova": {"scalette", "prove", "correttori", "calcoli"}, "quiz": {"varianti", "stampa"}}

# ruolo -> percorso relativo alla cartella ({V} = ID versione; nei quiz non c'e')
RUOLI = {
    "prova": {"scaletta": "scalette/scaletta_{V}.md", "prova": "prove/prova_{V}.tex", "prova_pdf": "prove/prova_{V}.pdf",
              "registro": "registri/registro_{V}.ods", "evidenze": "registri/evidenze_{V}.json",
              "derivazioni": "registri/derivazioni_{V}.json", "copertura": "registri/copertura_{V}.json",
              "soluzione": "correttori/soluzione_{V}.json", "correttore": "correttori/correttore_{V}.tex", "svolgimento": "correttori/svolgimento_{V}.tex",
              "calcoli": "calcoli", "controlli": "controlli", "brief": "controlli/brief.ods",
              "consegne": "consegne/{V}", "correzioni": "correzioni/{V}", "statistiche": "statistiche/{V}"},
    "quiz": {"domande": "domande/domande.ods", "varianti": "varianti", "chiavi": "varianti/quiz_chiavi.json",
             "stampa": "stampa/quiz_stampa.pdf", "controlli": "controlli", "consegne": "consegne",
             "correzioni": "correzioni", "statistiche": "statistiche"},
}
# un solo percorso di file/cartella per ruolo e tipo; le cartelle per versione si creano alla prima scrittura
RISERVATE = "consegne/\ncorrezioni/\n"  # nomi, scansioni, letture, voti: mai nel repository. statistiche/ e controlli/ sono anonimi


def scrivi_atomico(path, testo):
    """File temporaneo poi sostituito in un colpo: un'interruzione (Ctrl+C) non lascia mai il file a metà."""
    path = Path(path)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        provvisorio = Path(tmp) / path.name
        provvisorio.write_text(testo, encoding="utf-8", newline="")
        provvisorio.replace(path)


def progetto(c):
    c = Path(c)
    p = c / "progetto.json"
    if not NN.match(c.resolve().name) or not p.is_file():
        sys.exit(f"{c}: non è una cartella NN_NOME della skill (manca progetto.json): crea la cartella con cartelle.py nuova")
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("schema") != 2 or d.get("tipo") not in SCHEMA:
        sys.exit(f"{c}: progetto.json senza schema 2 o con tipo sconosciuto: usa cartelle.py migra")
    return d


SENSIBILE = re.compile(r"(?<![A-Za-z])(dsa|bes|pdp|pei|adhd|iep|sld|dislessi\w*|disgrafi\w*|discalculi\w*|dyslexi\w*|dysgraph\w*|dyscalcul\w*|diagnosi|diagnos\w*|certificazion\w*|legge[ _]?104|l104)(?![A-Za-z])", re.I)


def _sensibile_json(f):
    """Chiavi e valori di un JSON con parole sensibili; il campo `font` di progetto.json e' escluso (serve alla compilazione)."""
    def scorri(x, chiave=""):
        if isinstance(x, dict):
            return any(SENSIBILE.search(k) or scorri(v, k) for k, v in x.items())
        if isinstance(x, list):
            return any(scorri(v, chiave) for v in x)
        return chiave != "font" and isinstance(x, str) and bool(SENSIBILE.search(x))
    try:
        return scorri(json.loads(f.read_text(encoding="utf-8")))
    except ValueError:
        return bool(SENSIBILE.search(f.read_text(encoding="utf-8", errors="replace")))


def valida_versione(versione, tipo=None):
    if not versione or not re.fullmatch(V, versione):
        sys.exit(f"ID versione {versione!r} non valido: maiuscole, cifre e underscore (A, B, ASS, REC, A_ADATTATA, A_TEMPO)")
    if SENSIBILE.search(versione):
        sys.exit(f"ID versione {versione!r} rivela un bisogno (REGOLA-PRI-01): usa <BASE>_ADATTATA, per esempio A_ADATTATA o A_ADATTATA2")
    if tipo == "adattata" and not re.fullmatch(r"[A-Z0-9]+(?:_[A-Z0-9]+)*_ADATTATA\d*", versione):
        sys.exit(f"Una versione adattata si chiama <BASE>_ADATTATA, eventualmente numerata (REGOLA-PRI-01): {versione!r}")
    return versione


def percorso(c, ruolo, versione=None, crea=False):
    """Percorso del ruolo nella cartella c. crea=True: crea la cartella (o quella che contiene il file)."""
    tipo = progetto(c)["tipo"]
    if ruolo not in RUOLI[tipo]:
        sys.exit(f"Ruolo {ruolo!r} inesistente nelle cartelle di tipo {tipo}: {', '.join(RUOLI[tipo])}")
    modello = RUOLI[tipo][ruolo]
    if "{V}" in modello:
        modello = modello.replace("{V}", valida_versione(versione))
    p = Path(c) / modello
    if crea:
        (p if "." not in p.name else p.parent).mkdir(parents=True, exist_ok=True)
    return p


def controlla_consegne(c, versione):
    """Controlla i soli percorsi senza riportare nomi potenzialmente identificativi."""
    if progetto(c)["tipo"] != "prova":
        sys.exit("Scansioni quiz riservate al docente")
    base = percorso(c, "consegne", versione)
    codice = rf"(?:{versione}_)?S[0-9]{{2,}}"
    pagina = r"\.(?:pdf|jpe?g|png|heic)"
    try:
        if base.is_symlink() or base.parent.is_symlink() or not base.is_dir():
            raise ValueError
        for p in base.rglob("*"):
            if p.is_symlink():
                raise ValueError
            nome = p.relative_to(base).as_posix()
            if re.fullmatch(r"punteggi\.(?:ods|xlsx)", nome) and p.is_file():
                continue
            formato = codice if p.is_dir() else codice + r"(?:_[0-9]+|/[0-9]+)?" + pagina
            if not re.fullmatch(formato, nome, re.I):
                raise ValueError
    except (OSError, ValueError):
        sys.exit("Controllo interrotto. Verifica cartella e codifica delle scansioni prima della lettura.")


def unita_statistiche(c):
    """[(etichetta, cartella)] delle statistiche presenti: una per versione nelle prove, una sola nei quiz."""
    c = Path(c)
    if progetto(c)["tipo"] == "quiz":
        return [(c.name, c / "statistiche")] if (c / "statistiche" / "statistiche_classe.csv").is_file() else []
    return [(f"{c.name}/{d.name}", d) for d in sorted((c / "statistiche").glob("*")) if (d / "statistiche_classe.csv").is_file()]


def prossima(radice):
    return max((int(m[1]) for d in Path(radice).iterdir() if d.is_dir() and (m := NN.match(d.name))), default=0) + 1


def nuova(radice, nome, tipo, importata=False):
    slug = re.sub(r"[^A-Z0-9]+", "_", nome.upper()).strip("_")
    if not slug:
        raise SystemExit("Nome vuoto")
    c = Path(radice) / f"{prossima(radice):02d}_{slug}"
    for s in SCHEMA[tipo]:
        if not (importata and s in NON_IMPORTATA[tipo]):
            (c / s).mkdir(parents=True)
    (c / ".gitignore").write_text(RISERVATE, encoding="utf-8")
    (c / "progetto.json").write_text(json.dumps({"schema": 2, "tipo": tipo, "origine": "importata" if importata else "generata", "nome": slug,
                                                "fase": "nuova", "preferenze": {}, "versioni": {}}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return c


def elenco(radice):
    r = []
    for d in sorted(p for p in Path(radice).iterdir() if p.is_dir() and NN.match(p.name)):
        p = json.loads((d / "progetto.json").read_text(encoding="utf-8")) if (d / "progetto.json").exists() else {}
        fasi = sorted({v["fase"] for v in p.get("versioni", {}).values() if "fase" in v}) or [p.get("fase", "?")]
        st = sorted(f for f in (d / "statistiche").rglob("*") if f.is_file()) if (d / "statistiche").is_dir() else []
        r.append({"cartella": d.name, "tipo": p.get("tipo", "prova"), "fase": ", ".join(fasi), "statistiche": len(st)})
    return r


def verifica(c):
    """Elenco di difformita' dallo schema (vuoto = cartella in regola)."""
    c = Path(c)
    d = progetto(c)
    tipo, importata = d["tipo"], d.get("origine") == "importata"
    schema = {k: v for k, v in SCHEMA[tipo].items() if not (importata and k in NON_IMPORTATA[tipo])}
    versioni = set(d.get("versioni") or {})
    errori = [f"versione {v}: ID non valido" for v in versioni if not re.fullmatch(V, v)]
    errori += [f"versione {v}: l'ID rivela un bisogno (REGOLA-PRI-01): usa <BASE>_ADATTATA" for v in versioni if SENSIBILE.search(v)]
    for f in sorted(c.rglob("*")):
        if f.is_file() and ".git" not in f.parts and "consegne" not in f.relative_to(c).parts[:1]:
            if SENSIBILE.search(f.name):
                errori.append(f"{f.relative_to(c)}: il nome rivela un bisogno (REGOLA-PRI-01)")
            elif f.suffix == ".json" and _sensibile_json(f):
                errori.append(f"{f.relative_to(c)}: il contenuto cita un bisogno o una diagnosi (REGOLA-PRI-01)")
    for f in c.iterdir():
        if f.is_file() and f.name not in ("progetto.json", "approvazioni.json", ".gitignore"):
            errori.append(f"{f.name}: file fuori schema nella radice della cartella")
        elif f.is_dir() and f.name not in schema:
            errori.append(f"{f.name}/: cartella fuori schema per il tipo {tipo}{' importato' if importata else ''}")
    for nome, regola in schema.items():
        cartella = c / nome
        if not cartella.is_dir():
            errori.append(f"{nome}/: cartella mancante")
        elif regola == PER_VERSIONE:
            for f in cartella.iterdir():
                if not f.is_dir() or not re.fullmatch(V, f.name):
                    errori.append(f"{nome}/{f.name}: atteso una sottocartella con ID versione")
                elif versioni and f.name not in versioni:
                    errori.append(f"{nome}/{f.name}/: versione non registrata in progetto.json")
        elif regola != LIBERA:
            for f in cartella.iterdir():
                m = next((m for pat in regola if (m := re.fullmatch(pat.replace("{V}", f"(?P<v>{V})"), f.name))), None)
                if not f.is_file() or not m:
                    errori.append(f"{nome}/{f.name}: nome fuori schema")
                elif "v" in m.groupdict() and versioni and m["v"] not in versioni:
                    errori.append(f"{nome}/{f.name}: versione {m['v']} non registrata in progetto.json")
    return errori


def destinazione(rel, tipo, v):
    """Dove va un file del vecchio layout (percorso relativo alla cartella); None se resta dov'e'."""
    p, n = rel.parts, rel.name
    if len(p) == 1 and n in ("progetto.json", "approvazioni.json", ".gitignore"):
        return None
    top = p[0]
    if tipo == "quiz":
        if len(p) == 1:
            if n.startswith("statistiche") or n == "report_classe.md":
                return Path("statistiche") / n
            if any(re.fullmatch(pat, n) for pat in SCHEMA["quiz"]["varianti"]):
                return Path("varianti") / n
            return Path("domande" if n in ("domande.xlsx", "domande.ods") or re.fullmatch(r"domande_.*\.json", n) else "stampa" if n == "quiz_stampa.pdf"
                        else "controlli" if n.endswith(".txt") and not n.startswith(("anomalie", "leggi_", "risposte_", "quiz_risultati", "valutazioni")) else "correzioni") / n
        if top in ("varianti", "quiz_out"):
            sub = rel.relative_to(top)
            if n == "quiz_stampa.pdf":
                return Path("stampa") / n
            if sub.parts[0] == "letture" or n.startswith(("risposte_", "quiz_risultati", "valutazioni", "anomalie", "leggi_")):
                return Path("correzioni") / sub
            if n.startswith("statistiche") or n == "report_classe.md":
                return Path("statistiche") / sub
            return Path("controlli" if n.endswith(".txt") else "varianti") / sub
        if top in ("scansioni", "dati"):
            return Path("consegne") / rel.relative_to(top)
        if top == "risultati":
            return Path("statistiche" if n.startswith("statistiche") or n == "report_classe.md" else "correzioni") / rel.relative_to(top)
        if n == "quiz_stampa.pdf":
            return Path("stampa") / n
        return None
    if top in ("scansioni", "dati"):
        return Path("consegne") / v / rel.relative_to(top)
    if top == "consegne" and len(p) > 1 and not re.fullmatch(V, p[1]):
        return Path("consegne") / v / rel.relative_to(top)
    if top == "risultati":
        sotto = rel.relative_to(top)
        stat = n.startswith("statistiche") or n in ("report_classe.md", "punteggi_anonimi.csv")
        if stat:
            return Path("statistiche") / v / sotto
        if n in ("copertina.pdf", "Schede_complete.pdf", "Schede_complete_fronteretro.pdf"):
            return Path("correzioni") / v / "fascicolo" / n
        if n.endswith(".pdf"):  # schede degli alunni: `<Argomento>_<Cognome Nome>.pdf` diventa `<Cognome Nome>.pdf`
            return Path("correzioni") / v / "schede" / n.split("_", 1)[-1]
        return Path("correzioni") / v / sotto  # ignoto = riservato: nessun file dei voti finisce in controlli/
    if len(p) == 1:
        return Path("controlli") / n if n.endswith(".txt") else Path("correzioni") / v / n
    return None


DEPRECATO = "_DEPRECATO"


def migra_ods(c, applica=False):
    """Rigenera in ODS i vecchi XLSX della cartella e li rinomina con il suffisso _DEPRECATO (solo con applica). Restituisce [(xlsx, ods)]."""
    import registro_evidenze
    import tabelle
    c = Path(c)
    mosse = [(f, f.with_suffix(".ods")) for f in sorted(c.rglob("*.xlsx")) if not f.stem.endswith(DEPRECATO) and not f.is_symlink()]
    for da, a in mosse:
        if a.exists():
            sys.exit(f"{a}: esiste già, non sovrascrivo")
    if applica:
        for da, a in mosse:
            if da.name.startswith("registro_") and da.parent.name == "registri":
                registro_evidenze._save(registro_evidenze._read(da)[0], a)
            else:
                tabelle.apri(da).salva(a)
            da.rename(da.with_name(da.stem + DEPRECATO + da.suffix))
    return mosse


def _rinomina(o, vecchio, nuovo):
    if isinstance(o, dict):
        return {(nuovo if k == vecchio else k): _rinomina(v, vecchio, nuovo) for k, v in o.items()}
    return [_rinomina(x, vecchio, nuovo) for x in o] if isinstance(o, list) else o


def migra_glossario(c, applica=False):
    """Glossario: `standard` -> `base` in progetto.json (versioni e approvazioni), `richieste` -> `punti` nelle matrici copertura_*.json. Restituisce [file]."""
    c = Path(c)
    mosse = []
    for f, vecchio, nuovo in [(c / "progetto.json", "standard", "base"), *((m, "richieste", "punti") for m in sorted(c.glob("registri/copertura_*.json")))]:
        if not f.is_file():
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        n = {**d, "versioni": _rinomina(d["versioni"], vecchio, nuovo)} if f.name == "progetto.json" and "versioni" in d else _rinomina(d, vecchio, nuovo)
        if n != d:
            mosse.append(f)
            if applica:
                f.write_text(json.dumps(n, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return mosse


def migra_approvazioni(c, applica=False):
    """Sposta `versioni.<V>.approvazioni` da progetto.json ad approvazioni.json (data ignota, conferma «migrata»). Restituisce [(V, tipo)]."""
    c = Path(c)
    p = c / "progetto.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    tutte = json.loads((c / "approvazioni.json").read_text(encoding="utf-8")) if (c / "approvazioni.json").is_file() else {}
    mosse = [(v, k) for v, dati in (d.get("versioni") or {}).items() for k in dati.get("approvazioni", {})]
    if applica and mosse:
        for v, dati in d["versioni"].items():
            for k, voce in dati.pop("approvazioni", {}).items():
                tutte.setdefault(v, {})[k] = {**voce, "data": None, "esito": "approvato", "conferma": "migrata da progetto.json"}
        (c / "approvazioni.json").write_text(json.dumps(tutte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return mosse


def migra(c, versione=None, applica=False):
    """Sposta i file del vecchio layout (risultati/, scansioni/, quiz_out/...) in quello nuovo. Restituisce [(da, a)]."""
    c = Path(c)
    if not c.is_dir():
        sys.exit(f"{c}: serve una cartella esistente")
    d = json.loads((c / "progetto.json").read_text(encoding="utf-8")) if (c / "progetto.json").is_file() else {}
    tipo = d.get("tipo", "prova")
    if tipo not in SCHEMA:
        sys.exit(f"{c}: tipo di progetto sconosciuto: {tipo!r}")
    v = valida_versione(versione or ("A" if tipo == "prova" else None)) if tipo == "prova" else None
    mosse = []
    for f in sorted(p for p in c.rglob("*") if p.is_file()):
        rel = f.relative_to(c)
        nuovo = destinazione(rel, tipo, v)
        if nuovo and nuovo != rel:
            mosse.append((rel, nuovo))
    if applica:
        protetti = c / ".gitignore"
        if protetti.is_symlink():
            sys.exit(f"{protetti}: collegamento simbolico non ammesso")
        regole = protetti.read_text(encoding="utf-8") if protetti.exists() else ""
        cartelle = [c / s for s in SCHEMA[tipo] if d.get("origine") != "importata" or s not in NON_IMPORTATA[tipo]]
        destinazioni = set()
        for _, nuovo in mosse:
            target = c / nuovo
            if target in destinazioni or target.exists() or target.is_symlink():
                sys.exit(f"{nuovo}: destinazione già occupata o duplicata")
            destinazioni.add(target)
        directory = {p for target in destinazioni for p in target.parents if c in p.parents} | set(cartelle)
        for s in sorted(directory):
            if s in destinazioni or s.is_symlink() or (s.exists() and not s.is_dir()):
                sys.exit(f"{s.relative_to(c)}: serve una cartella per la migrazione")
        if regole.splitlines()[-2:] != RISERVATE.splitlines():
            protetti.write_text(regole.rstrip("\n") + ("\n" if regole else "") + RISERVATE, encoding="utf-8")
        for rel, nuovo in mosse:
            (c / nuovo).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(c / rel, c / nuovo)
        sorgenti = {c / p for rel, _ in mosse for p in rel.parents if p != Path(".")}
        for s in sorted(sorgenti, key=lambda p: -len(p.parts)):
            if s.is_dir() and not any(s.iterdir()):
                s.rmdir()
        d.update({"schema": 2, "tipo": tipo, "origine": d.get("origine", "generata")})
        (c / "progetto.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for s in cartelle:
            s.mkdir(exist_ok=True)
    return mosse


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="cmd", required=True)
    n = s.add_parser("nuova")
    n.add_argument("nome"); n.add_argument("--tipo", choices=SCHEMA, required=True); n.add_argument("--importata", action="store_true")
    s.add_parser("elenco")
    for x in s.choices.values():
        x.add_argument("--radice", default=".")
    s.add_parser("verifica").add_argument("cartella")
    privacy = s.add_parser("controlla-consegne")
    privacy.add_argument("cartella")
    privacy.add_argument("versione")
    m = s.add_parser("migra")
    m.add_argument("cartella"); m.add_argument("--versione"); m.add_argument("--applica", action="store_true")
    m.add_argument("--ods", action="store_true", help="rigenera in ODS i vecchi XLSX e li rinomina _DEPRECATO (chiedi conferma al docente prima di --applica)")
    m.add_argument("--approvazioni", action="store_true", help="sposta le approvazioni da progetto.json ad approvazioni.json")
    m.add_argument("--glossario", action="store_true", help="rinomina i campi dei JSON secondo il glossario (standard -> base, richieste -> punti)")
    x = a.parse_args()
    if x.cmd == "nuova":
        print(nuova(x.radice, x.nome, x.tipo, x.importata))
    elif x.cmd == "elenco":
        print(json.dumps(elenco(x.radice), ensure_ascii=False, indent=2))
    elif x.cmd == "controlla-consegne":
        controlla_consegne(x.cartella, x.versione)
    elif x.cmd == "verifica":
        e = verifica(x.cartella)
        print("\n".join(e) if e else "Struttura in regola")
        sys.exit(1 if e else 0)
    else:
        mosse = (migra_ods(x.cartella, x.applica) if x.ods else migra_glossario(x.cartella, x.applica) if x.glossario
                 else migra_approvazioni(x.cartella, x.applica) if x.approvazioni else migra(x.cartella, x.versione, x.applica))
        print("\n".join(f"{da} -> {a}" for da, a in mosse) or "Nulla da spostare", *(["(solo elenco: usa --applica per spostare)"] if mosse and not x.applica else []), sep="\n")
