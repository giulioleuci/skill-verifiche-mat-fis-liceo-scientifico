# Decisioni del brief

Generato da `brief.json` con `python3 scripts/brief.py genera`: non modificarlo a mano.

| Decisione | Default | Quando chiedere |
|---|---|---|
| Livello della classe? (`livello_classe`) | — | Si chiede sempre, mai presunto. |
| Anno di corso della classe? (`anno_classe`) | — | Si chiede sempre, mai presunto. |
| Quale programma dell'anno è già stato svolto? (`programma_svolto`) | — | Si chiede sempre, mai presunto. |
| Durata effettiva della prova, in minuti? (`durata_minuti`) | — | Si chiede sempre, mai presunto. |
| Quali argomenti confermi, aggiungi o togli rispetto alla scheda? (`argomenti`) | — | Si chiede se non già chiarito dal docente o da una cartella precedente. |
| Struttura e tipo di punti? (`struttura`) | — | Si chiede se non già chiarito dal docente o da una cartella precedente. |
| Griglia in calce? (`griglia`) | — | Si chiede se non già chiarito dal docente o da una cartella precedente. |
| Serviranno prove adattate (tempo ridotto, BES, DSA)? (`prove_adattate`) | — | Si chiede se non già chiarito dal docente o da una cartella precedente. |
| Granularità delle evidenze? (`granularita`) | alta | Si applica il default; si chiede solo se il docente lo solleva. |
| Si forniscono risultati intermedi per proseguire? (`risultati_intermedi`) | no | Si applica il default; si chiede solo se il docente lo solleva. |
| Strumenti ammessi? (`strumenti`) | calcolatrice scientifica | Si applica il default; si chiede solo se il docente lo solleva. |
| Come si valuta ARG? (`arg`) | globale | Si applica il default; si chiede solo se il docente lo solleva. |
| Come si valuta COM? (`com`) | con gli esercizi | Si applica il default; si chiede solo se il docente lo solleva. |
| Il correttore include i livelli osservabili? (`livelli_osservabili`) | no | Si applica il default; si chiede solo se il docente lo solleva. |
| Serve lo svolgimento per gli studenti? (`svolgimento_studenti`) | no | Si applica il default; si chiede solo se il docente lo solleva. |
| Si calibra la prova sullo studente soglia? (`calibrazione_soglia`) | no | Si applica il default; si chiede solo se il docente lo solleva. |
| Approvazione della scaletta | — | Prima di scrivere il TeX della prova: sempre, con la conferma del docente (`approva --conferma`) o una sua delega esplicita per quell'approvazione (`--delega`). |
| Approvazione della registro | — | Prima di generare il correttore: sempre, con la conferma del docente o una sua delega esplicita per quell'approvazione. |
