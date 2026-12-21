# LaTeX: regole comuni e compilazione

Leggi questo file solo quando generi o compili i documenti; i vincoli specifici stanno nel [generatore](generatore.md#vincoli-del-documento) per la prova e nel [correttore](correttore.md#documenti-latex) per correttore e svolgimento. Le fonti canoniche sono gli asset: [modello_verifica.tex](../assets/modello_verifica.tex), [correttore_template.tex](../assets/correttore_template.tex) e [svolgimento_studenti_template.tex](../assets/svolgimento_studenti_template.tex). Deriva sempre il codice da questi file, senza riprodurne qui il preambolo.

## Regole comuni

- Numeri e unità con `siunitx` e virgola decimale (`\SI`, `\si`, `\num`; nella prova anche `\um{valore}{unità}`); nelle formule una virgola letterale richiede graffe. Unità al termine dell’espressione, non su ogni fattore.
- Notazioni per classe (funzioni inverse, versori, modulo con `\norma{F}`, sistemi per componente) secondo i [criteri disciplinari](criteri_disciplinari.md#progressione-e-notazioni).
- Argomenti degli operatori sempre scritti; pedici testuali con `\pedice` o `\text`; simboli matematici in modalità matematica. Proteggi i caratteri speciali; un `\item` non inizia con una parentesi quadra non protetta. Formule lunghe in un ambiente su riga propria.
- Figure fisiche o geometriche con TikZ, grafici cartesiani con PGFPlots e illustrazioni complesse come PDF vettoriali inclusi con `graphicx`. Usa le [regole per le figure](figure.md) per dati, scale, esportazione e sorgenti.
- Codice completo di preambolo e `\end{document}`, compilabile con `pdflatex` senza dipendenze esterne non versione di base, salvo la scelta esplicita di OpenDyslexic (§Compilazione).

## Compilazione

Dopo il [controllo della traccia](progetto.md#traccia), per compilare una prova già preparata usa `python3 scripts/compila.py prova NN_NOME V`. Per generare e compilare un correttore da registro approvato e soluzione strutturata usa `python3 scripts/compila.py correttore NN_NOME V --classe medio`, con il livello della classe effettivo. Aggiungi `--svolgimento` e `--livelli` solo se richiesti. Il comando usa `latexmk`, `pdfinfo` e `pdftotext` in locale, riporta il numero di pagine e salva il testo estratto in `controlli/`. Pubblica i PDF soltanto quando i documenti richiesti nella stessa esecuzione sono stati compilati ed estratti.

`compila.py` esegue prima `prova_lint.py` ([REGOLA-TEX-01](regole.md#regola-tex-01--notazioni-per-anno-di-corso), [TEX-02](regole.md#regola-tex-02--numeri-e-unità), [TEX-03](regole.md#regola-tex-03--prova-anonima-e-senza-soluzioni)): gli errori bloccano la compilazione, gli avvisi si stampano. Verbi di comando fuori da [verbi_comando.json](verbi_comando.json) ([REGOLA-TEX-04](regole.md#regola-tex-04--verbi-di-comando)) e leggibilità sotto soglia Gulpease ([TEX-05](regole.md#regola-tex-05--leggibilità-delle-consegne)) sono avvisi; per i contesti di realtà vale la checklist [TEX-06](regole.md#regola-tex-06--contesti-di-realtà). Per l'anno di corso legge `anno_classe` del brief. Non ripetere composizione o lint. Senza LaTeX segui il percorso [soli sorgenti](correttore.md).

Per le prove con font concordato, verifica il font e scegli `--motore xelatex` o `--motore lualatex` quando applicabile. Per i correttori con sorgente preesistente o griglia autonoma si possono usare direttamente i comandi dei rispettivi motori.

- Motore ordinario `pdflatex`, con due passate per correttore e svolgimento e anche per la prova, perché la classe `exam` risolve `\numpages` e i totali dei punti solo alla seconda passata.
- OpenDyslexic solo dopo scelta esplicita, per il solo testo dei documenti concordati: dichiara font e motore richiesti, verifica che il font sia installato e usa `fontspec` con XeLaTeX o LuaLaTeX. Il correttore docente conserva la configurazione ordinaria. Nessuna sostituzione silenziosa del font.
- Conserva in una cartella temporanea gli intermedi della compilazione. In `prove/` e `correttori/` restano i documenti `.tex` e `.pdf`. I sorgenti e i PDF delle figure allegate stanno in `calcoli/figure/`, con riferimenti relativi al documento ([cartelle](cartelle.md)). Il testo estratto del PDF va in `controlli/testo_<V>.txt`.
- Dopo la compilazione controlla PDF e testo estratto: formule, accenti, simboli, riferimenti, numerazione, pagine, grafici e leggibilità delle figure; nella prova verifica che supporti e identificativi stiano insieme sul fondo dell’ultima pagina utile.
- Se mancano motore, pacchetti o font consegna i sorgenti e il comando effettivo, indicando il limite, senza dichiarare una compilazione non eseguita.
