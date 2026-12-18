#!/usr/bin/env python3
"""Stato, approvazioni esplicite, confronto registri e matrice di copertura.

Uso: progetto.py versione NN_NOME ID --durata MINUTI --font FONT [--standard ID] [--fase FASE]
     progetto.py stato NN_NOME
     progetto.py approva NN_NOME ID scaletta|registro [--classe LIVELLO]
     progetto.py traccia NN_NOME ID [--tipografia MOTIVO]
     progetto.py confronta NN_NOME ID_PRIMA ID_DOPO      (registri/derivazioni_<ID_DOPO>.json se esiste)
     progetto.py copertura NN_NOME ID                    (registri/copertura_<ID>.json)
I file stanno nelle cartelle fissate da cartelle.py. Gli schemi sono descritti in references/progetto.md.
"""
import argparse
from contextlib import redirect_stdout
import difflib
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from zipfile import BadZipFile

from openpyxl.utils.exceptions import InvalidFileException

import cartelle
from registro_xlsx import BERSAGLIO, check, read


EVIDENZA_GLOBALE = "Intero elaborato"


def leggi_json(path):
    with open(path, encoding='utf-8') as source:
        return json.load(source)


def scrivi(path, data):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.progetto-', suffix='.json', delete=False) as output:
            temporary = Path(output.name)
            json.dump(data, output, ensure_ascii=False, indent=2)
            output.write('\n')
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def carica(cartella):
    return valida(cartelle.progetto(cartella))


def valida(data):
    if not isinstance(data, dict) or not isinstance(data.get('versioni'), dict) or not data['versioni']:
        raise ValueError('progetto: versioni deve essere un oggetto non vuoto')
    if not isinstance(data.get('preferenze', {}), dict):
        raise ValueError('progetto: preferenze deve essere un oggetto')
    for name, version in data['versioni'].items():
        if not re.fullmatch(cartelle.V, name) or not isinstance(version, dict):
            raise ValueError(f'versione {name}: metadati non validi')
        if type(version.get('durata_minuti')) is not int or version['durata_minuti'] <= 0:
            raise ValueError(f'versione {name}: durata_minuti deve essere un intero positivo')
        for field in ('font', 'fase'):
            if not isinstance(version.get(field), str) or not version[field].strip():
                raise ValueError(f'versione {name}: {field} obbligatorio')
        if not isinstance(version.get('approvazioni', {}), dict) or any(
                not isinstance(value, dict) for value in version.get('approvazioni', {}).values()):
            raise ValueError(f'versione {name}: approvazioni non valide')
        if version.get("finalita", "ordinaria") not in ("ordinaria", "recupero"):
            raise ValueError(f"{name}: finalità non valida")
        standard = version.get('standard')
        if standard is not None and (not isinstance(standard, str) or standard not in data['versioni'] or standard == name):
            raise ValueError(f'versione {name}: standard di riferimento non valido')
    for name in data['versioni']:
        seen = set()
        current = name
        while current is not None:
            if current in seen:
                raise ValueError(f'versione {name}: ciclo nei riferimenti standard')
            seen.add(current)
            current = data['versioni'][current].get('standard')
    return data


def digest(content):
    return hashlib.sha256(content).hexdigest()


RIUSABILI = ("struttura", "formato", "granularita", "notazione", "strumenti", "stile_consegne")


def preferenze(path, azione, campi=(), origine=None, applica=False):
    data = cartelle.progetto(path)
    attuali = data.setdefault("preferenze", {})
    if azione == "mostra":
        return {k: v for k, v in attuali.items() if k in RIUSABILI}
    if not campi or set(campi) - set(RIUSABILI):
        raise ValueError("Seleziona solo campi didattici riusabili")
    prima = {k: attuali.get(k) for k in campi}
    if azione == "riprendi":
        if not origine:
            raise ValueError("Indica --da NN_NOME")
        proposte = preferenze(origine, "mostra")
        for k in campi:
            if not isinstance(proposte.get(k), str):
                raise ValueError(f"{k}: serve una scelta testuale senza dati personali")
            attuali.setdefault(k, proposte[k])
    else:
        proposte = {}
        for k in campi:
            attuali.pop(k, None)
    if applica:
        scrivi(Path(path) / "progetto.json", data)
    return {k: {"prima": prima[k], "proposta": proposte.get(k), "risultato": attuali.get(k)} for k in campi}


def argomento(path, sigla, nome, locale=False):
    data = cartelle.progetto(path)
    pref = data.setdefault("preferenze", {})
    tabella = pref.setdefault("locali" if locale else "diciture", {})
    if locale and tabella.get(sigla, nome) != nome:
        raise ValueError("Sigla locale già assegnata")
    tabella[sigla] = nome
    cartelle.argomenti(pref)
    scrivi(Path(path) / "progetto.json", data)
    return tabella


def impronte(path, name):
    base = Path(path).resolve()
    tex = cartelle.percorso(base, "prova", name)
    files = [tex]
    result = {}
    while files:
        file = files.pop().resolve()
        if not file.is_relative_to(base / "prove") and not file.is_relative_to(base / "calcoli"):
            raise ValueError("Percorso esterno a prove/ e calcoli/. Controlla la traccia in locale.")
        key = str(file.relative_to(base))
        if key in result:
            continue
        if not file.is_file():
            raise ValueError(f"{key} mancante")
        content = file.read_bytes()
        result[key] = digest(content)
        if file.suffix == ".tex":
            testo = re.sub(r"(?<!\\)%.*", "", content.decode())
            for cmd, nome in re.findall(r"\\(input|include|includegraphics\*?)\s*(?:\[[^]]*\]\s*)?\{([^{}]+)\}", testo):
                fig = tex.parent / nome
                if not fig.suffix:
                    est = (".pdf", ".png", ".jpg", ".jpeg") if cmd.startswith("includegraphics") else (".tex",)
                    fig = next((fig.with_suffix(e) for e in est if fig.with_suffix(e).is_file()), fig)
                files.append(fig)
    return result


def traccia(path, name, tipografia=None):
    data = carica(path)
    if stato_versione(path, data, name, "scaletta") != "approvato":
        raise ValueError(f"Serve scaletta_{name}.md approvata")
    tracce = data.setdefault("tracce", {})
    old = tracce.get(name, {})
    rev = revisione(path, data, name, "scaletta")
    files = impronte(path, name)
    if old.get("scaletta") == rev and old["file"] != files and not tipografia:
        raise ValueError("Traccia modificata: riallinea e approva la scaletta o documenta --tipografia")
    if tipografia is not None and (not tipografia.strip() or old.get("scaletta") != rev):
        raise ValueError("Per --tipografia servono scaletta invariata e motivo del controllo")
    if old.get("scaletta") != rev:
        tracce[name] = {"scaletta": rev}
    if tipografia:
        tracce[name].setdefault("controlli", []).append({"motivo": tipografia, "prima": old["file"]})
    tracce[name]["file"] = files
    copia = cartelle.percorso(path, "controlli", crea=True) / f"traccia_{name}.tex"
    copia.write_bytes(cartelle.percorso(path, "prova", name).read_bytes())
    scrivi(Path(path) / "progetto.json", data)
    return files


def controlla_traccia(path, data, name):
    standard = data["versioni"][name].get("standard")
    if standard:
        controlla_traccia(path, data, standard)
    old = data.get("tracce", {}).get(name)
    if not old:
        # Un registro può riguardare un testo esterno fornito dal docente.
        if (not cartelle.percorso(path, "prova", name).exists()
                and not cartelle.percorso(path, "scaletta", name).exists()
                and "scaletta" not in data["versioni"][name].get("approvazioni", {})):
            return
        raise ValueError(f"prova_{name}.tex: verifica la scaletta e registra con progetto.py traccia")
    if (stato_versione(path, data, name, "scaletta") != "approvato"
            or old["scaletta"] != revisione(path, data, name, "scaletta")):
        raise ValueError(f"scaletta_{name}.md: riallinea la traccia alla revisione approvata")
    files = impronte(path, name)
    if old["file"] != files:
        diff = [f"{k}: {old['file'].get(k)} / {files.get(k)}" for k in sorted(files.keys() | old["file"].keys())
                if files.get(k) != old["file"].get(k)]
        copia = cartelle.percorso(path, "controlli") / f"traccia_{name}.tex"
        if copia.is_file():
            tex = cartelle.percorso(path, "prova", name)
            diff.extend(difflib.unified_diff(copia.read_text().splitlines(), tex.read_text().splitlines(), lineterm=""))
        raise ValueError(f"{name} da riallineare con rivedi-prova:\n" + "\n".join(diff))


def revisione(path, data, name, kind):
    version = data['versioni'][name]
    artifact = cartelle.percorso(path, kind, name)
    if not artifact.is_file():
        return None
    context = {'preferenze': data.get('preferenze', {}),
               'versione': {k: v for k, v in version.items() if k not in ('approvazioni', 'fase')}}
    if kind == 'registro':
        context["traccia"] = data.get("tracce", {}).get(name, {}).get("scaletta")
        outline = cartelle.percorso(path, 'scaletta', name)
        context['scaletta_sha256'] = digest(outline.read_bytes()) if outline.is_file() else None
    return {'sha256': digest(artifact.read_bytes()),
            'contesto': digest(json.dumps(context, sort_keys=True, ensure_ascii=False).encode())}


def stato_versione(path, data, name, kind):
    version = data['versioni'][name]
    current = revisione(path, data, name, kind)
    if current is None:
        return 'mancante'
    approval = version.get('approvazioni', {}).get(kind)
    if kind == "registro" and approval and approval.get("classe") not in BERSAGLIO:
        return "da revisionare"
    if kind == "registro" and approval:
        try:
            controlla_traccia(path, data, name)
        except (OSError, ValueError):
            return "da riallineare"
    standard = version.get('standard')
    if standard and approval:
        if (stato_versione(path, data, standard, kind) != 'approvato'
                or approval.get('standard') != revisione(path, data, standard, kind)):
            return 'da riallineare'
    if not isinstance(approval, dict) or approval.get('revisione') != current:
        return 'da revisionare'
    return 'approvato'


def stato(path):
    grezzo = cartelle.progetto(path)
    if grezzo['tipo'] != 'prova' or grezzo.get('origine') == 'importata' or not grezzo.get('versioni'):  # quiz, prove importate, cartella appena creata
        return {'tipo': grezzo['tipo'], 'fase': grezzo.get('fase', 'nuova'),
                'statistiche': [str(f.relative_to(Path(path) / 'statistiche')) for f in sorted((Path(path) / 'statistiche').rglob('*')) if f.is_file()]}
    data = carica(path)
    result = {}
    for name, v in data["versioni"].items():
        standard = v.get("standard")
        info = result[name] = {"standard": standard, "durata_minuti": v["durata_minuti"],
                               "font": v["font"], "fase": v["fase"], "finalita": v.get("finalita", "ordinaria")}
        for kind in ("scaletta", "registro"):
            info[kind] = stato_versione(path, data, name, kind)
        esterna = (info["scaletta"] == "mancante" and info["registro"] != "mancante"
                   and name not in data.get("tracce", {}) and not cartelle.percorso(path, "prova", name).exists())
        if not esterna and info["scaletta"] != "approvato":
            target = standard if info["scaletta"] == "da riallineare" else name
            azione = f"scaletta_{target}.md {info['scaletta']}: prepara o rivedi la scaletta e chiedi conferma"
        else:
            try:
                controlla_traccia(path, data, name)
                if info["registro"] == "mancante":
                    azione = f"prova_{name}.tex: registro assente, usa prepara-registro se richiesto"
                elif info["registro"] != "approvato":
                    target = standard if info["registro"] == "da riallineare" else name
                    azione = f"registro_{target}.xlsx {info['registro']}: confronta, valida e chiedi conferma"
                else:
                    azione = f"registro_{name}.xlsx: rileggi le note e usa genera-correttore"
            except (OSError, ValueError) as error:
                azione = str(error)
        info["prossima_azione"] = azione
    return result


def approva(path, name, kind, classe=None):
    """Registrare soltanto dopo il consenso esplicito del docente alla revisione."""
    path = Path(path)
    data = carica(path)
    if name not in data['versioni'] or kind not in ('scaletta', 'registro'):
        raise ValueError('versione o tipo di approvazione non valido')
    current = revisione(path, data, name, kind)
    if current is None:
        raise ValueError(f'{name}: {kind} mancante')
    version = data['versioni'][name]
    if kind == 'registro':
        dichiarata = version.get("rette", {}).get("classe") or data.get("preferenze", {}).get("livello_classe")
        if classe and dichiarata and classe != dichiarata:
            raise ValueError("Livello classe diverso dal progetto: riallinea prima le preferenze")
        classe = classe or dichiarata
        with redirect_stdout(sys.stderr):
            check(cartelle.percorso(path, kind, name), classe)
        controlla_traccia(path, data, name)
    approval = {'revisione': current}
    if kind == 'registro':
        approval['classe'] = classe
    standard = version.get('standard')
    if standard:
        if stato_versione(path, data, standard, kind) != 'approvato':
            raise ValueError(f'{name}: approvare prima {kind} dello standard {standard}')
        approval['standard'] = revisione(path, data, standard, kind)
    if revisione(path, data, name, kind) != current:
        raise ValueError("Revisione cambiata durante i controlli")
    version.setdefault('approvazioni', {})[kind] = approval
    scrivi(path / 'progetto.json', data)
    return approval


def versione(path, name, durata, font, standard=None, fase='nuova', metadati=None):
    """Registra una versione (ID valido, durata e font concordati) in progetto.json."""
    path = Path(path)
    cartelle.progetto(path)
    cartelle.valida_versione(name)
    data = cartelle.progetto(path)
    data.setdefault('versioni', {})[name] = {**data['versioni'].get(name, {}), **(metadati or {}),
                                             'durata_minuti': durata, 'font': font, 'fase': fase,
                                             **({'standard': standard} if standard else {})}
    valida(data)
    scrivi(path / 'progetto.json', data)
    return data['versioni'][name]


def confronta(path, before, after, derivazioni=None):
    left = {row['ID evidenza']: row for row in read(cartelle.percorso(path, 'registro', before))}
    right = {row['ID evidenza']: row for row in read(cartelle.percorso(path, 'registro', after))}
    changes = {}
    kept = []
    for evidence in sorted(left.keys() & right.keys()):
        diff = {field: {'prima': left[evidence][field], 'dopo': right[evidence][field]}
                for field in left[evidence] if left[evidence][field] != right[evidence][field]}
        if diff:
            changes[evidence] = diff
        else:
            kept.append(evidence)
    derivazioni = {} if derivazioni is None else derivazioni
    if not isinstance(derivazioni, dict):
        raise ValueError('derivazioni: atteso oggetto ID nuovo -> lista ID precedenti')
    for target, sources in derivazioni.items():
        if target not in right or not isinstance(sources, list) or not sources or any(not isinstance(source, str) or source not in left for source in sources):
            raise ValueError(f'derivazione non valida: {target}')
    result = {'mantenuti': kept, 'modificati': changes,
              'eliminati': sorted(left.keys() - right.keys()), 'aggiunti': sorted(right.keys() - left.keys()),
              'derivazioni': derivazioni}
    for key, field in (('pesi_argomenti', 'Sigla argomento'), ('pesi_indicatori', 'Indicatore'), ('pesi_livelli', 'Livello')):
        totals = []
        for rows in (left.values(), right.values()):
            tally = defaultdict(int)
            for row in rows:
                tally[str(row[field])] += row['Max']
            totals.append(tally)
        result[key] = {item: {'prima': totals[0][item], 'dopo': totals[1][item]}
                       for item in sorted(totals[0].keys() | totals[1].keys())}
    result['obiettivi'] = {
        label: {row['Sigla argomento']: row['Nome completo argomento'] for row in rows.values()}
        for label, rows in (('prima', left), ('dopo', right))}
    result['valutazione'] = 'Il confronto non certifica l’equivalenza didattica: motivarla con il docente.'
    return result


def copertura(path, name, data=None, righe=None):
    if data is None:
        data = leggi_json(cartelle.percorso(path, 'copertura', name))
    if not isinstance(data, dict):
        raise ValueError('matrice: oggetto atteso')
    requests = data.get('richieste')
    steps = data.get('passaggi')
    coverage = data.get('copertura_evidenze')
    if not isinstance(requests, list) or not requests or not isinstance(steps, list) or not isinstance(coverage, dict):
        raise ValueError('matrice: richieste, passaggi e copertura_evidenze obbligatori')
    if any(not isinstance(step, str) or not step.strip() for step in steps) or len(set(steps)) != len(steps):
        raise ValueError('matrice: ID passaggio vuoto o duplicato')
    if righe is None:
        righe = read(cartelle.percorso(path, 'registro', name))
    rows = {row['ID evidenza']: row for row in righe}
    issues = []
    linked = set()
    request_ids = set()
    for request in requests:
        if (not isinstance(request, dict) or not isinstance(request.get('id'), str) or not request['id'].strip()
                or request['id'] in request_ids or not isinstance(request.get('evidenze'), list)
                or not isinstance(request.get('esercizio'), (str, int)) or not str(request['esercizio']).strip()
                or not isinstance(request.get('punto'), str) or not request['punto'].strip()):
            raise ValueError('matrice: richiesta non valida o ID duplicato')
        request_ids.add(request['id'])
        if not request['evidenze']:
            issues.append(f"richiesta {request['id']}: priva di valutazione")
        for evidence in request['evidenze']:
            if not isinstance(evidence, str) or evidence not in rows:
                issues.append(f"richiesta {request['id']}: evidenza sconosciuta {evidence}")
                continue
            if str(rows[evidence]['Esercizio']) == EVIDENZA_GLOBALE:
                issues.append(f"richiesta {request['id']}: evidenza complessiva non associabile a una richiesta specifica {evidence}")
                continue
            linked.add(evidence)
            if str(rows[evidence]['Esercizio']) != str(request['esercizio']):
                issues.append(f"richiesta {request['id']}: esercizio diverso per {evidence}")
            points = [point.strip() for point in rows[evidence]['Punto/gruppo'].split(',')]
            if request['punto'] not in points:
                issues.append(f"richiesta {request['id']}: punto diverso per {evidence}")
    for evidence in rows:
        row = rows[evidence]
        is_global = str(row['Esercizio']) == EVIDENZA_GLOBALE
        if is_global and row['Punto/gruppo'] != EVIDENZA_GLOBALE:
            issues.append(f'evidenza {evidence}: punto/gruppo deve essere {EVIDENZA_GLOBALE}')
        if not is_global and evidence not in linked:
            issues.append(f'evidenza {evidence}: priva di richiesta corrispondente')
        links = coverage.get(evidence, [])
        if not isinstance(links, list) or not links:
            issues.append(f'evidenza {evidence}: priva di passaggi nello svolgimento')
        else:
            for step in links:
                if not isinstance(step, str) or step not in steps:
                    issues.append(f'evidenza {evidence}: passaggio sconosciuto {step}')
    for evidence in coverage.keys() - rows.keys():
        issues.append(f'copertura: evidenza sconosciuta {evidence}')
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('stato').add_argument('cartella')
    add = commands.add_parser('versione')
    add.add_argument('cartella')
    add.add_argument('id')
    add.add_argument('--durata', type=int, required=True)
    add.add_argument('--font', required=True)
    add.add_argument('--standard')
    add.add_argument('--fase', default='nuova')
    approve = commands.add_parser('approva')
    approve.add_argument('cartella')
    approve.add_argument('versione')
    approve.add_argument('tipo', choices=['scaletta', 'registro'])
    approve.add_argument("--classe", choices=BERSAGLIO)
    add.add_argument("--finalita", choices=["ordinaria", "recupero"])
    trace = commands.add_parser("traccia")
    trace.add_argument("cartella")
    trace.add_argument("versione")
    trace.add_argument("--tipografia")
    pref = commands.add_parser("preferenze")
    pref.add_argument("cartella")
    pref.add_argument("azione", choices=["mostra", "riprendi", "ripristina"])
    pref.add_argument("campi", nargs="*")
    pref.add_argument("--da")
    pref.add_argument("--applica", action="store_true")
    topic = commands.add_parser("argomento")
    topic.add_argument("cartella")
    topic.add_argument("sigla")
    topic.add_argument("nome")
    topic.add_argument("--locale", action="store_true")
    compare = commands.add_parser('confronta')
    compare.add_argument('cartella')
    compare.add_argument('prima')
    compare.add_argument('dopo')
    cover = commands.add_parser('copertura')
    cover.add_argument('cartella')
    cover.add_argument('versione')
    args = parser.parse_args()
    try:
        if args.command == 'stato':
            result = stato(args.cartella)
        elif args.command == 'versione':
            result = versione(args.cartella, args.id, args.durata, args.font, args.standard, args.fase,
                              {"finalita": args.finalita} if args.finalita else None)
        elif args.command == "traccia":
            result = traccia(args.cartella, args.versione, args.tipografia)
        elif args.command == "preferenze":
            result = preferenze(args.cartella, args.azione, args.campi, args.da, args.applica)
        elif args.command == "argomento":
            result = argomento(args.cartella, args.sigla, args.nome, args.locale)
        elif args.command == 'approva':
            result = approva(args.cartella, args.versione, args.tipo, args.classe)
        elif args.command == 'confronta':
            derivazioni = cartelle.percorso(args.cartella, 'derivazioni', args.dopo)
            result = confronta(args.cartella, args.prima, args.dopo, leggi_json(derivazioni) if derivazioni.is_file() else None)
        else:
            result = copertura(args.cartella, args.versione)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return int(bool(result))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, BadZipFile, InvalidFileException, KeyError, TypeError) as error:
        print(f'Errore: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
