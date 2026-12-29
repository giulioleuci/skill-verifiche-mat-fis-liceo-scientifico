"""Soluzione del correttore: alternative verificate, dipendenze, errori tipici. python scripts/test_correttore.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import correttore

righe = [{"ID evidenza": "E01", "Esercizio": 1, "Punto/gruppo": "a", "Indicatore": "ANA"},
         {"ID evidenza": "E02", "Esercizio": 1, "Punto/gruppo": "b", "Indicatore": "SVI"}]


def sol(e1=None, e2=None, punti=None, **esercizio):
    return {"esercizi": {"1": {"titolo": "T", "testo": "x", **esercizio, "punti": punti or {
        "a": [{"id": "p1", "tipo": "dati_incognite", "evidenza": "E01", "testo": "uno"}],
        "b": [{"id": "p2", "tipo": "sviluppo", "evidenza": "E02", "testo": "due"}]}}},
            "evidenze": {"E01": e1 or {}, "E02": e2 or {}}}


def rifiuta(s, parte, anno=None):
    try:
        correttore.struttura(s, righe, anno)
    except ValueError as e:
        assert parte in str(e), e
        return
    raise AssertionError(parte)


correttore.struttura(sol(), righe)  # errori tipici e livelli osservabili facoltativi
correttore.struttura(sol(e2={"dipende_da": [{"evidenza": "E01", "regola": "Accetta se coerente col dato di E01."}], "errori_tipici": ["Segno errato."]}), righe)
rifiuta(sol(e1={"metodi": 2}), "alternative")
rifiuta(sol(e1={"metodi": 2, "alternative": ["Per sostituzione."]}), "verifica_alternative")
correttore.struttura(sol(e1={"metodi": 2, "alternative": ["Per sostituzione."], "verifica_alternative": "r1"}), righe)
rifiuta(sol(e1={"dipende_da": [{"evidenza": "E02", "regola": "x"}]}), "dipende_da")
rifiuta(sol(e2={"dipende_da": [{"evidenza": "E01", "regola": ""}]}), "dipende_da")
# passaggi tipizzati (REGOLA-COR-05): una evidenza per passaggio, tipo compatibile, ID unici
def passo(i, tipo, ev, testo="t"):
    return {"id": i, "tipo": tipo, "evidenza": ev, "testo": testo}


rifiuta(sol(punti={"a": [passo("p1", "strategia", "E01")], "b": {"p2": "vecchio"}}), "lista di passaggi")
rifiuta(sol(punti={"a": [passo("p1", "strategia", "E01"), passo("p1", "strategia", "E01")], "b": [passo("p2", "sviluppo", "E02")]}), "duplicato")
rifiuta(sol(punti={"a": [passo("p1", "inventato", "E01")], "b": [passo("p2", "sviluppo", "E02")]}), "sconosciuto")
rifiuta(sol(punti={"a": [passo("p1", "sviluppo", "E01")], "b": [passo("p2", "sviluppo", "E02")]}), "non è valutabile")
rifiuta(sol(punti={"a": [passo("p1", "strategia", "E02")], "b": [passo("p2", "sviluppo", "E02")]}), "non appartiene")
rifiuta(sol(punti={"a": [passo("p1", "strategia", "E01")], "b": [{"id": "p2", "tipo": "sviluppo", "evidenza": "E02"}]}), "esattamente")
rifiuta(sol(punti={"a": [passo("p1", "strategia", "E01")], "b": [passo("p2", "sviluppo", "E02")]}, e1={"passaggi": ["p1"]}), "non esiste più")
# più passaggi per una evidenza; i passaggi sono ordinati e la copertura si ricava da loro
_, m = correttore.struttura(sol(punti={"a": [passo("p1", "dati_incognite", "E01"), passo("p3", "strategia", "E01")], "b": [passo("p2", "sviluppo", "E02")]}), righe)
assert m["copertura_evidenze"] == {"E01": ["p1", "p3"], "E02": ["p2"]}
# prima e seconda: serve dati_incognite per gli esercizi con evidenza ANA (REGOLA-COR-06), salvo `problema: false`
senza = {"a": [passo("p1", "strategia", "E01")], "b": [passo("p2", "sviluppo", "E02")]}
rifiuta(sol(punti=senza), "dati_incognite", anno=2)
correttore.struttura(sol(punti=senza, problema=False), righe, 2)
correttore.struttura(sol(punti=senza), righe, 3)
correttore.struttura(sol(), righe, 1)
# laboratorio (REGOLA-LAB-01): il correttore ha cinque voci e la legenda dedicata
lab = [dict(r, Indicatore=i, **{"Sigla argomento": "lab1_pendolo_g", "Descrizione evidenza": "d", "Max": 500, "Note utente": ""})
       for r, i in zip(righe, ("DOC", "ANL"))]
passaggi, _ = correttore.struttura(sol(), lab)  # DOC/ANL/RAP non sono tipizzati
corpo = "\n".join(correttore.corpo_docente(sol(), lab, passaggi, ["DOC", "ANL", "RAP", "ARG", "COM"], False))
assert r"\legendalab" in corpo and r"\begin{boxdoc}" in corpo and r"\begin{boxanl}" in corpo
# `titolo` della soluzione: matematica in tabella e riquadro, il registro resta invariato
corpo = "\n".join(correttore.corpo_docente(sol(e1={"titolo": r"Calcola $m_1$"}), lab, passaggi, ["DOC", "ANL"], False))
assert corpo.count(r"Calcola $m_1$") == 2 and r"\begin{boxanl}[{d}]" in corpo
# niente superfluo (REGOLA-COR-07): avvisi su lunghezza, identici, vuoti, criteri ripetuti o già nelle note
lungo = {"a": [passo("p1", "dati_incognite", "E01", "x" * 250 + r"\ris{" + "k" * 80 + "}")], "b": [passo("p2", "sviluppo", "E02", "x" * 301)]}
ps, _ = correttore.struttura(sol(punti=lungo), righe)
assert correttore.superfluo(sol(punti=lungo), ps, righe)[0].startswith("1 passaggi oltre 300")  # `\ris{}` non conta
ps, _ = correttore.struttura(sol(punti={"a": [passo("p1", "dati_incognite", "E01", "uguale")], "b": [passo("p2", "sviluppo", "E02", "uguale")]}), righe)
s2 = sol(e1={"criteri": ["Segno.", "Segno."], "errori_tipici": []}, e2={"criteri": ["Segno."]})
avvisi = correttore.superfluo(s2, ps, righe)
assert [a.split()[0] for a in avvisi] == ["1", "1", "2"] and "identici" in avvisi[0] and "vuoti" in avvisi[1] and "ripetuti" in avvisi[2], avvisi
nota = [dict(righe[0], **{"Note utente": "Usa i vettori."}), righe[1]]
assert any("già nelle note" in a for a in correttore.superfluo(sol(e1={"criteri": ["Usa i vettori."]}), ps, nota))
assert correttore.superfluo(sol(), correttore.struttura(sol(), righe)[0], righe) == []
assert correttore.testi_ripetuti(sol(), {"1": " x "}) == ["1"] and correttore.testi_ripetuti(sol(), {"1": "y"}) == []
# pagina dei risultati attesi (REGOLA-COR-08): lettere prima della sostituzione, `\ris`, argomentazione o `risposte`
lista = [passo("a", "strategia", "E01", "$F=ma$"), passo("b", "sviluppo", "E02", "$a=F/m$"),
         passo("c", "sostituzione", "E02", r"$a=\ris{a}$"), passo("d", "argomentazione", "E02", "Cresce.")]
assert correttore.attesi(lista) == ["$a=F/m$", r"$a=\ris{a}$"]
assert correttore.attesi(lista[:2]) == ["$a=F/m$"]
es = {"1": {"titolo": "T", "punti": {"a": lista}}}
assert "Cresce." in "\n".join(correttore.pagina_risultati(es))
es["1"]["risposte"] = {"a": "Sì."}
pagina = "\n".join(correttore.pagina_risultati(es))
assert "Sì." in pagina and "Cresce." not in pagina
print("ok")
