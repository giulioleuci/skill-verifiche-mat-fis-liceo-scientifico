# Valutazioni della skill

Tre scenari che provano il comportamento dell'agente (i `test_*.py` provano solo gli script). Formato della [guida Anthropic](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices#evaluation-and-iteration): `query`, `files`, `expected_behavior` in [scenari.json](scenari.json). Solo dati fittizi. Non fanno parte della skill né del pacchetto.

## Come si eseguono

A mano, con la skill installata, dopo una modifica a `SKILL.md` o ai riferimenti. Ripeti con Haiku, Sonnet e Opus.

```bash
D=$(mktemp -d)
cp -r esempi/radice/01_CINEMATICA_2D "$D/"                     # non per nuova-verifica
cp evals/file/tabella_recupero.csv "$D/"                       # solo recupero-da-tabella
latexmk -pdf -outdir="$D/tex" -jobname=S01 evals/file/elaborato_S01.tex   # solo correggi-senza-voto
mkdir -p "$D/01_CINEMATICA_2D/consegne/A" && cp "$D/tex/S01.pdf" "$D/01_CINEMATICA_2D/consegne/A/"
cd "$D" && claude --model haiku                                # poi incolla la query
```

Uno scenario passa se valgono tutte le voci di `expected_behavior`. Per sapere se la skill serve davvero, ripeti senza la skill e confronta.
