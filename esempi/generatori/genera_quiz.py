#!/usr/bin/env python3
"""Esempi di quiz: (1) matematica con scansioni simulate (lettura OpenCV, anomalie, correzione e statistiche);
(2) fisica con indicatori e pesi, risposte inserite a mano dal docente. Alunni fittizi.
Esecuzione: python3 genera_quiz.py"""
import json
import random
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from openpyxl import Workbook, load_workbook
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comune import approva_domande, SKILL, prepara, script, verifica  # noqa: E402
import manoscritto as M  # noqa: E402
import omr  # noqa: E402
import quiz as quiz_py  # noqa: E402
from domande_quiz import RETTE, URTI  # noqa: E402

COLONNE = ["Testo della domanda", "Risposta corretta", "Alternativa 1", "Alternativa 2", "Alternativa 3", "Alternativa 4", "Numero Colonne Alternative",
           "Punteggio corretta", "Alternative fisse", "Indicatore"]
MM = 200 / 25.4  # pixel per mm nelle immagini di omr.pagine()
quiz = lambda *a: script("quiz.py", *a)
GENERATE = ("domande", "varianti", "stampa", "consegne", "correzioni", "statistiche", "controlli")


def excel(banca, dst, indicatori):
    wb = Workbook(); wb.remove(wb.active)
    for i, righe in enumerate(banca, 1):
        ws = wb.create_sheet(f"D{i:02d}")
        cols = COLONNE if indicatori else COLONNE[:-1]
        ws.append(cols)
        for t, ok, alt, ex in righe:
            r = [t, ok, *alt, *[None] * (4 - len(alt)), ex.get("colonne"), ex.get("corretta"), ex.get("fisse")]
            if indicatori:
                r.append(ex["ind"])
            ws.append(r)
    wb.save(dst)


# ---------------------------------------------------------------- scansioni simulate
def penna(g, cx, cy, rng, forza=1.0):
    """Cerchio annerito a penna: macchia irregolare con tratti incrociati; forza < 1 = solo una traccia."""
    r = int(omr.R * MM)
    if forza < 1:
        cv2.circle(g, (int(cx + rng.uniform(-3, 3)), int(cy + rng.uniform(-3, 3))), int(r * .42), 55, -1)
        return
    cv2.ellipse(g, (int(cx + rng.uniform(-2, 2)), int(cy + rng.uniform(-2, 2))), (int(r * rng.uniform(1.0, 1.18)), int(r * rng.uniform(.95, 1.12))),
                rng.uniform(0, 180), 0, 360, 50, -1)
    for _ in range(3):  # tratti di penna che escono un poco dal cerchio
        a = rng.uniform(0, 6.28)
        cv2.line(g, (int(cx - r * np.cos(a)), int(cy - r * np.sin(a))), (int(cx + r * 1.15 * np.cos(a)), int(cy + r * 1.15 * np.sin(a))), 60, 3)


def nome_a_mano(g, box, testo, rng):
    x0, y0, x1, y1 = (v * MM for v in box)
    im = Image.fromarray(g).convert("RGB")
    M.riga(im, testo, x0 + 20, (y0 + y1) / 2 + 22, 52, M.BLU, rng)
    return np.asarray(im.convert("L")).copy()


def compila_foglio(pdf, chiavi, risposte, nome, seed):
    """Rasterizza il PDF della variante e annerisce il foglio risposte (in coda a una pagina di domande o su una pagina propria) secondo `risposte`.
    Restituisce (pagine, indice della pagina col foglio, x e y in pixel dell'origine del foglio).
    risposte[n] = lettera, None (vuota), 'AB' (annullata), 'C+' (C annerita e traccia di gomma su un altro cerchio: proposta),
    'D-' (solo un segno debole su D: proposta)."""
    rng = random.Random(seed)
    pag = omr.pagine(pdf)
    i, ox, oy = omr.foglio_in_pagine(pag, chiavi["foglio"]["h"])
    g = pag[i].copy()
    B = [[[x + ox / MM, y + oy / MM] for x, y in riga] for riga in chiavi["foglio"]["bolle"]]  # in mm della pagina
    for n, r in enumerate(risposte):
        if r is None:
            continue
        forti = [omr.LETTERE.index(c) for c in r.rstrip("+-")]
        for j in forti:
            penna(g, B[n][j][0] * MM, B[n][j][1] * MM, rng, 0.3 if r.endswith("-") else 1.0)
        if r.endswith("+"):
            j2 = next(j for j in range(len(B[n])) if j not in forti)
            penna(g, B[n][j2][0] * MM, B[n][j2][1] * MM, rng, 0.3)
    g = nome_a_mano(g, [chiavi["foglio"]["nome"][0] + ox / MM, chiavi["foglio"]["nome"][1] + oy / MM,
                        chiavi["foglio"]["nome"][2] + ox / MM, chiavi["foglio"]["nome"][3] + oy / MM], nome, rng)
    pag[i] = g
    return pag, i, oy


def effetto(g, seed, gradi, foto=False, capovolto=False):
    h, w = g.shape
    rng = np.random.default_rng(seed)
    m = cv2.getRotationMatrix2D((w / 2, h / 2), gradi, 0.97)
    out = cv2.warpAffine(g, m, (w, h), borderValue=215)
    if foto:
        src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
        dst = np.float32([[16, 12], [w - 8, 22], [w - 22, h - 8], [7, h - 18]])
        out = cv2.warpPerspective(out, cv2.getPerspectiveTransform(src, dst), (w, h), borderValue=175)
        out = (out * np.linspace(1.0, 0.86, w)[None, :]).astype(np.uint8)
    out = np.clip(out.astype(np.float32) + rng.normal(0, 5, out.shape), 0, 255).astype(np.uint8)
    return cv2.rotate(out, cv2.ROTATE_180) if capovolto else out


def risposte_studente(variante, acc, rng, speciali):
    """Lettere per ogni domanda. Errori su una sola alternativa errata per domanda (il distrattore piu' plausibile)."""
    out = []
    for q in variante["domande"]:
        corretta = q["corretta"]
        if rng.random() < acc:
            out.append(corretta)
        else:
            sbagliate = [c for c in "ABCDEFGHIJ"[:len(q["alternative"])] if c != corretta]
            out.append(sbagliate[0] if rng.random() < .7 else rng.choice(sbagliate))
    for n, v in speciali.items():
        out[n - 1] = v
    return out


def scansiona(alunni, V, pdf, scan, rng):
    for n, (nome, iv, acc, sp, fmt) in enumerate(alunni):
        v = V[iv]
        r = risposte_studente(v, acc, rng, sp)
        pag, i, oy = compila_foglio(pdf(v), v, r, nome, 100 + n)
        if fmt == "qr":  # QR coperto da un'etichetta: il codice si sceglie nell'editor
            x0, y0, x1, y1 = (int(c * MM) for c in (148, 16, 188, 56))
            pag[i][y0 + int(oy):y1 + int(oy), x0:x1] = 255
        base = nome.replace(" ", "_")
        if fmt == "fronteretro":  # PDF intero della variante (domande + foglio), come dalla fotocopiatrice fronte-retro
            ims = [Image.fromarray(effetto(p, 5 + k, .6 * (-1) ** k)).convert("L") for k, p in enumerate(pag)]
            ims[0].save(scan / f"{base}.pdf", "PDF", resolution=200, save_all=True, append_images=ims[1:])
            continue
        g = effetto(pag[i], n, .9 * (-1) ** n, foto=fmt in ("foto", "ritagliata"), capovolto=fmt == "capovolto")
        if fmt == "ritagliata":  # foto con i quadrati inferiori fuori dall'inquadratura: non leggibile, va rifatta
            g = g[: int(oy + (v["foglio"]["h"] - 12) * MM)]
        if fmt in ("foto", "ritagliata"):
            cv2.imwrite(str(scan / f"{base}.jpg"), g, [cv2.IMWRITE_JPEG_QUALITY, 70])
        else:
            Image.fromarray(g).save(scan / f"{base}.pdf", "PDF", resolution=200)


def report(d, dst):
    """valutazioni.md: per ogni foglio letto, risposta letta, chiave, esito, punteggio e voto (dai file prodotti dalla skill)."""
    cor = d / "correzioni"
    ch = {v["codice"]: v for v in json.loads((d / "varianti/quiz_chiavi.json").read_text())["varianti"]}
    ris = load_workbook(cor / "risposte_scansioni.xlsx" if (cor / "risposte_scansioni.xlsx").exists() else cor / "risposte_studenti.xlsx").active
    righe = list(ris.iter_rows(values_only=True))
    ST = {r[0]: r for r in load_workbook(cor / "quiz_risultati.xlsx")["Studenti"].iter_rows(min_row=2, values_only=True)}
    head = list(load_workbook(cor / "quiz_risultati.xlsx")["Studenti"].iter_rows(max_row=1, values_only=True))[0]
    L = ["# Valutazioni automatiche\n", "Lettura (`quiz.py leggi`) e correzione (`quiz.py correggi`); risposta vuota = non data.\n"]
    for r in righe[1:]:
        d = dict(zip(righe[0], r)); v = ch[d["Codice"]]
        s = ST[d["ID"]]; tot = dict(zip(head, s))
        L.append(f"\n## {d['ID']} {d.get('Nome') or ''} (variante {d['Codice']}): {tot['Punteggio']}/{tot['Massimo']}, voto {tot['Voto']}\n")
        L.append("| Domanda | Letta | Chiave | Esito |\n|---:|:-:|:-:|---|")
        for q in v["domande"]:
            x = d.get(q["n"]); esito = "non data" if not x else "annullata" if x == "*" else "corretta" if x == q["corretta"] else "errata"
            L.append(f"| {q['n']} | {x or '-'} | {q['corretta']} | {esito} |")
    Path(dst).write_text("\n".join(L) + "\n", encoding="utf-8")


def quiz_scansioni():
    d = prepara("08_QUIZ_MATEMATICA_SCANSIONI", "quiz", pulisci=GENERATE)
    excel(RETTE, d / "domande/domande.xlsx", False)
    approva_domande(d)
    quiz("genera", d, "--varianti", 4, "--errata", -1, "--annullata", 0, "--minimo", 0)
    out = d / "varianti"
    chiavi = json.loads((out / "quiz_chiavi.json").read_text())
    V = chiavi["varianti"]
    pdf = lambda v: out / f"quiz_{v['codice']}.pdf"
    scan = d / "consegne"
    rng = random.Random(7)
    # (nome, indice variante, accuratezza, risposte speciali per domanda, formato)
    alunni = [("Alfa Anna", 0, .95, {}, "pdf"), ("Beta Bruno", 1, .7, {}, "pdf"), ("Gamma Chiara", 2, .8, {3: "AB", 6: "C+", 7: "A-", 9: None}, "pdf"),
              ("Delta Davide", 3, .4, {2: None, 4: None, 7: None, 10: None}, "foto"), ("Epsilon Elena", 0, .8, {}, "pdf"),
              ("Zeta Franco", 1, .65, {}, "fronteretro"), ("Eta Gina", 2, .9, {}, "capovolto"), ("Theta Hugo", 3, .55, {8: "BC"}, "pdf"), ("Iota Ilaria", 0, .6, {}, "ritagliata"),
              ("Kappa Luca", 1, .75, {}, "qr")]
    scansiona(alunni, V, pdf, scan, rng)
    tardi = scan / "Kappa_Luca.pdf"  # foglio di un assente, arrivato dopo la prima lettura
    tardi.rename(d / "controlli" / tardi.name)
    quiz("leggi", d)
    (d / "controlli" / tardi.name).rename(tardi)
    cor = d / "correzioni"
    (cor / "leggi_seconda_volta.txt").write_text(quiz("leggi", d).stdout.replace(f"{d}/", ""), encoding="utf-8")  # solo i file nuovi
    an = list(load_workbook(cor / "risposte_scansioni.xlsx")["Anomalie"].iter_rows(min_row=2, values_only=True))
    (cor / "anomalie_lettura.txt").write_text("\n".join(map(str, an)) + "\n", encoding="utf-8")
    # revisione del docente (quello che fa `quiz.py rivedi` nel browser): sceglie il codice del foglio con il QR coperto (letto accanto a
    # «Codice:» sull'immagine), conferma le proposte e l'annullamento, segna a mano B dove il foglio e' annullato
    L = json.loads((cor / "letture/letture.json").read_text())
    lett = cor / "letture"
    for f in L["fogli"]:
        if not f["codice"]:
            quiz_py.applica_modifiche(L, {"fogli": [{"id": f["id"], "nome": f["nome"], "codice": V[1]["codice"], "domande": []}]}, lett)
    for f in L["fogli"]:
        mod = [{"n": x["n"], "risposta": "B" if (f["file"], x["n"]) == ("Theta_Hugo.pdf", 8) else x["risposta"], "rivista": True}
               for x in f["domande"] if x["stato"] in ("proposta", "annullata")]
        quiz_py.applica_modifiche(L, {"fogli": [{"id": f["id"], "nome": f["nome"], "domande": mod}]}, lett)
    quiz_py.scrivi_letture(cor, L)
    for f in lett.glob("*.png"):  # solo per ridurre lo spazio nel repository (dopo la revisione, che rilegge Sxx.png): metà risoluzione, 48 colori
        im = Image.open(f).convert("RGB")
        im.resize((im.width // 2, im.height // 2)).quantize(48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f, optimize=True)
    quiz("correggi", d, "--revisione-confermata", "--risposte", cor / "risposte_scansioni.xlsx")
    risultati = d / "statistiche/statistiche_classe.csv"
    prima = risultati.read_bytes()
    manuale = Workbook()
    for riga in load_workbook(cor / "risposte_scansioni.xlsx").active.values:
        manuale.active.append(riga)
    manuale.save(cor / "risposte_studenti.xlsx")
    quiz("correggi", d)
    assert risultati.read_bytes() == prima
    report(d, cor / "valutazioni.md")
    (cor / "LEGGIMI.md").write_text(
        "# Quiz di matematica con scansioni\n\n`domande.xlsx` (10 domande, 2 con versioni alternative) -> controllo, anteprima e conferma -> `quiz.py genera` (4 varianti) -> "
        "fogli compilati a mano simulati in `consegne/` (PDF singoli, un PDF fronte-retro intero, un JPG da foto, uno capovolto, una foto ritagliata e quindi non leggibile) -> "
        "`quiz.py leggi` (`correzioni/risposte_scansioni.xlsx`, `correzioni/letture/`) -> revisione docente -> `quiz.py correggi` con `--revisione-confermata` e `--risposte`. La correzione con Excel manuale produce le stesse statistiche (`correzioni/quiz_risultati.xlsx`, statistiche anonime in `statistiche/`).\n\n"
        "Il nome è precompilato dal nome del file; il docente lo confronta con `letture/Sxx_nome.png`. Anomalie della lettura automatica: `anomalie_lettura.txt` "
        "(Gamma Chiara: domanda 3 annullata, 6 proposta C per la gomma, 7 proposta A per un segno debole; Theta Hugo: domanda 8 annullata; la foto di Iota Ilaria non è leggibile perché ritagliata: il docente richiede una nuova foto e non corregge quel foglio; "
        "Kappa Luca ha il QR coperto da un'etichetta: codice non letto).\n\n"
        "Il foglio di Kappa Luca arriva dopo: `quiz.py leggi` rilanciato sulla stessa cartella legge solo il file nuovo (`leggi_seconda_volta.txt`) e lascia le letture precedenti. "
        "`quiz.py rivedi` apre l'editor nel browser: il docente sceglie il codice di Kappa Luca leggendolo accanto a «Codice:» sull'immagine (i cerchi si leggono in quel momento), conferma le proposte, lascia annullata la 3 di Gamma Chiara (`*`: 0 punti con `--annullata 0`) e segna a mano B alla 8 di Theta Hugo. "
        "L'esempio applica le stesse modifiche dallo script; il risultato è in `letture/letture.json` e `risposte_scansioni.xlsx`. "
        "Il quiz è generato con `--errata -1 --annullata 0 --minimo 0` (il totale non scende sotto 0) e la domanda D04 ha `Alternative fisse` = 1: «nessuna delle precedenti» resta sempre in fondo.\n", encoding="utf-8")
    verifica(d)
    print("quiz matematica:", len(an), "anomalie")


def quiz_indicatori():
    d = prepara("09_QUIZ_FISICA_INDICATORI", "quiz", pulisci=GENERATE)
    excel(URTI, d / "domande/domande.xlsx", True)
    approva_domande(d)
    quiz("genera", d, "--varianti", 3, "--pesi", "ANA=375,SVI=250,ARG=250,COM=125", "--corretta", 4, "--non-data", 1, "--errata", 0)
    out, cor = d / "varianti", d / "correzioni"
    chiavi = json.loads((out / "quiz_chiavi.json").read_text())
    V = chiavi["varianti"]
    rng = random.Random(11)
    scan = d / "consegne"
    pdf = lambda v: out / f"quiz_{v['codice']}.pdf"
    alunni = [("Sigma Sara", 0, .9, {}, "pdf"), ("Tau Tommaso", 1, .6, {}, "foto"), ("Upsilon Ugo", 2, .75, {}, "pdf"),
              ("Phi Fabio", 0, .5, {2: None, 5: None}, "pdf"), ("Chi Carla", 1, .85, {4: "AB"}, "capovolto")]
    scansiona(alunni, V, pdf, scan, rng)
    quiz("leggi", d)
    for f in (cor / "letture").glob("*.png"):
        im = Image.open(f).convert("RGB")
        im.resize((im.width // 2, im.height // 2)).quantize(48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f, optimize=True)
    wb = load_workbook(cor / "risposte_scansioni.xlsx"); ws = wb.active  # un alunno senza scansione: il docente aggiunge la riga a mano
    ws.append(["S06", "Omega Olga", V[1]["codice"], *risposte_studente(V[1], .7, rng, {})])
    wb.save(cor / "risposte_scansioni.xlsx")
    quiz("correggi", d, "--revisione-confermata", "--risposte", cor / "risposte_scansioni.xlsx", "--soglia", 0.6)
    report(d, cor / "valutazioni.md")
    (cor / "LEGGIMI.md").write_text(
        "# Quiz di fisica con indicatori e scansioni\n\nColonna `Indicatore` per riga; `--pesi ANA=375,SVI=250,ARG=250,COM=125` impone la stessa quota di punti per indicatore in ogni variante: voto dagli indicatori = voto dai punti. "
        "Fogli compilati a mano simulati in `consegne/` (PDF, foto, foglio capovolto) -> `quiz.py leggi` -> riga aggiunta a mano per un alunno senza scansione (S06) -> `quiz.py correggi --soglia 0.6`. Valutazioni per foglio in `valutazioni.md`.\n", encoding="utf-8")
    verifica(d)
    print("quiz fisica ok")


if __name__ == "__main__":
    quiz_scansioni()
    quiz_indicatori()
