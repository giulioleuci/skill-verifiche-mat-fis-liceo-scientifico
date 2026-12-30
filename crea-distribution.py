#!/usr/bin/env python3
"""Genera distribution/{claude,chatgpt,gemini}: zip della skill per i caricamenti web (cartella in .gitignore); ChatGPT anche in versione GPT personalizzato."""
import re
import shutil
import zipfile
from pathlib import Path

radice = Path(__file__).resolve().parent
skill = radice / "verifiche-mat-fis"
dist = radice / "distribution"

# gruppi di riferimenti uniti in un solo file di conoscenza (limite di file di GPT e Gem)
GRUPPI = {
    "1_generazione_prove.md": ["generatore", "adattate", "rette_parametriche", "criteri_disciplinari", "criteri_livelli", "criteri_fisica", "supporti_prova", "supporti_fisica", "supporti_inserimento", "latex", "figure", "regole", "glossario"],
    "2_correttore_valutazione.md": ["registro_evidenze", "registro_descrittori", "registro_ods", "soluzione", "correttore", "griglia_valutazione", "progetto", "calcoli"],
    "3_quiz_statistiche_cartelle.md": ["quiz", "quiz_scansioni", "quiz_esiti", "quiz_domande", "statistiche", "cartelle"],
    "4_correzione_registro.md": ["feedback_elaborati", "analisi_registro"],
    "5_schede_matematica.md": [f"schede/matematica_classe{n}" for n in range(1, 6)],
    "6_schede_fisica.md": [f"schede/fisica_classe{n}" for n in range(1, 6)],
    "7_schede_laboratorio.md": [f"schede/laboratorio_classe{n}" for n in range(1, 6)],
}

PREAMBOLO = """Ambiente: chat web, senza accesso al disco del docente.
- I rimandi `references/x.md` e `assets/x.tex` indicano le sezioni `FILE: references/x.md` / `FILE: assets/x.tex` dei file di conoscenza allegati: consultali prima di rispondere.
- Gli script `scripts/*.py` non sono eseguibili qui tranne con Code Interpreter, dove `scripts.zip` si decomprime in /mnt/data. Dove la guida dice di lanciare uno script, esegui i calcoli con lo strumento di codice se disponibile (altrimenti dichiaralo) e consegna sorgenti (.tex, .json, .py) come file o blocchi di codice, con il comando da lanciare in locale.
- Mantieni tutti i vincoli sotto (approvazioni, privacy, nessun punteggio né voto sugli elaborati).

"""


def sorgenti(nomi):
    return "\n\n".join(
        f"# ===== FILE: references/{n}.md =====\n\n" + (skill / "references" / f"{n}.md").read_text(encoding="utf-8")
        for n in nomi)


def zippa(cartella, destinazione, base, escludi=()):
    with zipfile.ZipFile(destinazione, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(cartella.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and f.suffix not in (".pyc", *escludi) \
                    and not f.name.startswith("test_"):
                z.write(f, base / f.relative_to(cartella))


shutil.rmtree(dist, ignore_errors=True)
LEGGIMI = {
    "claude": "# Claude (claude.ai)\n\n1. Piani Free, Pro, Max, Team, Enterprise; serve l'esecuzione di codice attiva (Impostazioni > Capacità).\n"
              "2. Barra laterale: Plugins > Add > Upload plugin (se vedi ancora Customize: Customize > Skills > + > Upload a skill).\n"
              "3. Carica `verifiche-mat-fis.zip` e attiva la skill; in chat scrivi ad es. «nuova-verifica».\n"
              "4. Se rifiuta la descrizione controlla il limite: la documentazione indica 1024 caratteri e la descrizione sta sotto.\n"
              "Condivisione: solo Team/Enterprise (menu ... > Share, sola lettura).\n",
    "chatgpt": "# ChatGPT\n\n## A. Skill (Business, Enterprise, Healthcare, Edu; secondo le impostazioni del workspace)\n"
               "Plugins > Plugin Directory > Skills > Add > Upload from your computer: `verifiche-mat-fis.zip`.\n"
               "Condivisione: ••• > Share. Non è documentato se gli script Python girino: verifica con un test.\n\n"
               "## B. Piani Plus/Pro: GPT personalizzato (cartella `gpt_personalizzato/`)\n"
               "1. Esplora GPT > Crea > Configura. Istruzioni: incolla `istruzioni.md` (limite 8000 caratteri).\n"
               "2. Conoscenza: tutti i file tranne `istruzioni.md` (max 20 file, 512 MB l'uno).\n"
               "3. Attiva «Code Interpreter e analisi dati» (serve per decomprimere `scripts.zip`).\n",
    "gemini": "# Gemini (skill; i Gem sono in dismissione)\n\n1. gemini.google.com > Customize (sotto More se non visibile) > Skills > Create > Upload.\n"
              "2. Scegli `verifiche-mat-fis.zip` (SKILL.md nella cartella principale) > Upload > Create.\n"
              "3. Invocala con `/` o `@` più il nome della skill.\n\n"
              "Limiti documentati: 100 file, 100 MB, descrizione 1024 caratteri; script senza accesso a internet.\n"
              "Nell'elenco Google dei file supportati non compaiono `.tex` e `.html`. Se l'upload fallisce usa `senza_tex_html.zip` "
              "(template `.tex` rinominati `.tex.txt`, niente `rivedi.html`): gli script che leggono i template andranno adattati.\n",
}
for d, t in LEGGIMI.items():
    (dist / d).mkdir(parents=True)
    (dist / d / "LEGGIMI.md").write_text(t, encoding="utf-8")
    zippa(skill, dist / d / "verifiche-mat-fis.zip", Path("verifiche-mat-fis"), escludi=(".ts",))

# Gemini, variante prudente: .tex -> .tex.txt, senza rivedi.html
with zipfile.ZipFile(dist / "gemini" / "verifiche-mat-fis.zip") as z, \
        zipfile.ZipFile(dist / "gemini" / "senza_tex_html.zip", "w", zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.filename.endswith(".html"):
            continue
        dati = z.read(i)
        nome = i.filename + ".txt" if i.filename.endswith(".tex") else i.filename
        o.writestr(nome, dati)

# ChatGPT Plus/Pro: GPT personalizzato con istruzioni + conoscenza unita (senza skill)
g = dist / "chatgpt" / "gpt_personalizzato"
g.mkdir()
corpo = re.sub(r"\A---.*?---\n", "", (skill / "SKILL.md").read_text(encoding="utf-8"), flags=re.S)
(g / "istruzioni.md").write_text(PREAMBOLO + corpo, encoding="utf-8")
for f, nomi in GRUPPI.items():
    (g / f).write_text(sorgenti(nomi), encoding="utf-8")
(g / "8_template_latex.tex.txt").write_text("\n\n".join(
    f"# ===== FILE: {f.relative_to(skill).as_posix()} =====\n\n" + f.read_text(encoding="utf-8")
    for f in sorted((skill / "assets").rglob("*.tex"))), encoding="utf-8")
zippa(skill / "scripts", g / "scripts.zip", Path("scripts"))
print(f"ok: {dist}")
