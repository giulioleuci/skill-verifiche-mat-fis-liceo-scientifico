// Editor delle letture del quiz. Compilare con: npx -p typescript tsc -p assets/rivedi  (rivedi.js e' versionato: non serve per usare la skill)
type Stato = "ok" | "proposta" | "annullata" | "vuota";
interface Domanda { n: number; stato: Stato; fill: number[]; conf: number; risposta: string; rivista: boolean }
interface Foglio { id: string; file: string; codice: string; nome: string; domande: Domanda[] }
interface Dati { nq: number; geom: Record<string, number[][][]>; fogli: Foglio[]; errori: { id: string; file: string; messaggio: string }[] }

const LETTERE = "ABCDEFGHIJ", R = 2.3, TRACCIA = 0.15; // come omr.py
const ETICHETTA: Record<Stato, string> = { ok: "Letta", proposta: "Da confermare", annullata: "Annullata", vuota: "Vuota" };
const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const token = document.querySelector<HTMLMetaElement>('meta[name="token"]')!.content;

let dati: Dati, ordine: Foglio[], corrente = 0, qn = 1, tenuta = 0, soloDubbi = true, timer = 0;

const dubbio = (d: Domanda) => (d.stato === "proposta" || d.stato === "annullata") && !d.rivista;
const nDubbi = (f: Foglio) => f.codice ? f.domande.filter(dubbio).length : 1; // senza codice (QR non letto) il foglio e' un dubbio
const stato = (t: string, errore = false) => { $("stato").textContent = t; $("stato").className = errore ? "errore" : ""; };
// con "da rivedere" resta in elenco anche l'ultima domanda toccata, per vedere (e disfare) la modifica
const righe = (f: Foglio) => soloDubbi ? f.domande.filter(d => dubbio(d) || d.n === tenuta).sort((a, b) => a.conf - b.conf || a.n - b.n) : f.domande;

function h<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", ...figli: (Node | string)[]) {
  const e = document.createElement(tag);
  e.className = cls;
  e.append(...figli);
  return e;
}
const svgEl = (tag: string, attr: Record<string, string | number>) => {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const k in attr) e.setAttribute(k, String(attr[k]));
  return e;
};

function apri(i: number) {
  corrente = i;
  tenuta = 0;
  qn = righe(ordine[i])[0]?.n ?? 1;
  render();
}

function imposta(d: Domanda, r: string) {
  d.risposta = r;
  d.rivista = true;
  tenuta = d.n;
  const l = righe(ordine[corrente]);
  qn = l[l.indexOf(d) + 1]?.n ?? d.n;
  render();
  salva();
}

function muovi(passo: number) {
  const l = righe(ordine[corrente]);
  const i = Math.max(0, Math.min(l.length - 1, l.findIndex(d => d.n === qn) + passo));
  qn = l[i]?.n ?? qn;
  render();
}

function render() {
  const f = ordine[corrente];
  $("conta").textContent = String(dati.fogli.reduce((s, x) => s + nDubbi(x), 0));
  $("coda").replaceChildren(...ordine.map((x, i) => {
    const b = h("button", i === corrente ? "attivo" : "", h("span", "", `${x.id} ${x.nome}`.trim()));
    if (nDubbi(x)) b.append(h("span", "badge", String(nDubbi(x))));
    b.onclick = () => apri(i);
    return b;
  }));
  const img = $<HTMLImageElement>("scan"), src = `/img/${f.id}.png`;
  img.onload = () => $("ov").setAttribute("viewBox", `0 0 210 ${210 * img.naturalHeight / img.naturalWidth}`);  // l'altezza del foglio dipende dal quiz
  if (!img.src.endsWith(src)) { img.src = src; $<HTMLImageElement>("nome-img").src = `/img/${f.id}_nome.png`; }
  const nome = $<HTMLInputElement>("nome");
  if (document.activeElement !== nome) nome.value = f.nome;

  const ov = $("ov");
  ov.replaceChildren();
  const bolle = dati.geom[f.codice];
  for (const d of f.domande) {
    const riga = bolle[d.n - 1];
    if (d.n === qn) ov.append(svgEl("rect", { class: "banda", x: riga[0][0] - 14, y: riga[0][1] - 4, width: riga[riga.length - 1][0] - riga[0][0] + 20, height: 8 }));
    riga.forEach(([x, y], k) => {
      const scelta = d.risposta === LETTERE[k];
      const c = svgEl("circle", { cx: x, cy: y, r: R + 0.9, role: "button", "aria-label": `Domanda ${d.n}, alternativa ${LETTERE[k]}` });
      c.setAttribute("class", "c" + (d.fill[k] >= TRACCIA ? " segno" : "") + (d.risposta === "*" && d.fill[k] >= TRACCIA ? " ann" : "")
        + (scelta ? (d.rivista || d.stato === "ok" ? " ok" : " prop") : ""));
      c.addEventListener("click", () => { qn = d.n; imposta(d, scelta ? "" : LETTERE[k]); });
      ov.append(c);
    });
  }

  $("filtri").replaceChildren(...([["Da rivedere", true], ["Tutte", false]] as const).map(([t, v]) => {
    const b = h("button", "", t);
    b.setAttribute("aria-pressed", String(soloDubbi === v));
    b.onclick = () => { soloDubbi = v; render(); };
    return b;
  }));
  if (!f.codice) { // QR non letto: il docente sceglie il codice stampato sul foglio, il server rilegge i cerchi
    const sel = h("select", "", h("option", "", "— scegli —"), ...Object.keys(dati.geom).map(c => h("option", "", c)));
    sel.options[0].value = "";
    sel.onchange = () => { if (sel.value) assegna(f, sel.value); };
    $("righe").replaceChildren(h("p", "vuoto", "Codice della variante non letto: leggilo sul foglio, accanto a «Codice:», e sceglilo qui."),
      h("label", "", "Codice della variante", sel));
    return;
  }
  const l = righe(f);
  $("righe").replaceChildren(...(l.length ? l.map(d => {
    const b = h("button", "riga" + (d.n === qn ? " attiva" : ""), h("span", "", String(d.n)), h("span", "chip", d.risposta || "—"),
      h("span", `s ${d.rivista ? "" : d.stato}`, d.rivista ? "Rivista" : ETICHETTA[d.stato]), h("span", "barre"));
    b.lastElementChild!.append(...d.fill.map((v, k) => { const i = h("i"); i.style.height = `${Math.max(1, v * 100)}%`; i.title = `${LETTERE[k]} ${v}`; return i; }));
    b.onclick = () => { qn = d.n; render(); };
    return b;
  }) : [h("p", "vuoto", "Nessuna lettura da rivedere in questo foglio.")]));
  $("righe").querySelector(".attiva")?.scrollIntoView({ block: "nearest" });
}

async function invia() {
  try {
    const r = await fetch("/salva", {
      method: "POST", headers: { "X-Token": token, "Content-Type": "application/json" },
      body: JSON.stringify({ fogli: dati.fogli.map(f => ({ id: f.id, nome: f.nome, codice: f.codice, domande: f.domande.map(({ n, risposta, rivista }) => ({ n, risposta, rivista })) })) }),
    });
    if (r.ok) stato("Salvato"); else stato(`Non salvato: ${await r.text()}`, true);
    return r.ok;
  } catch { stato("Non salvato: server non raggiungibile", true); return false; }
}

function salva() {
  stato("Salvataggio…");
  clearTimeout(timer);
  timer = window.setTimeout(invia, 400);
}

async function assegna(f: Foglio, codice: string) {
  clearTimeout(timer);
  f.codice = codice;
  stato("Lettura dei cerchi…");
  if (!(await invia())) { f.codice = ""; render(); return; }
  dati = await (await fetch("/letture.json")).json();
  ordine = ordine.map(o => dati.fogli.find(x => x.id === o.id)!); // stesso ordine, oggetti aggiornati dal server
  apri(corrente);
}

addEventListener("keydown", e => {
  if (!ordine.length || ["INPUT", "SELECT"].includes((e.target as HTMLElement).tagName) || e.ctrlKey || e.metaKey || e.altKey) return;
  const f = ordine[corrente], d = f.domande.find(x => x.n === qn), k = e.key, i = LETTERE.indexOf(k.toUpperCase());
  if (k === "]") apri(Math.min(corrente + 1, ordine.length - 1));
  else if (k === "[") apri(Math.max(corrente - 1, 0));
  else if (!d) return; // foglio senza codice: nessuna domanda
  else if (k === "ArrowDown") muovi(1);
  else if (k === "ArrowUp") muovi(-1);
  else if (k === "Enter") imposta(d, d.risposta);
  else if (k === "Backspace" || k === "Delete" || k === "0") imposta(d, "");
  else if (k === "*") imposta(d, "*");
  else if (k.length === 1 && i >= 0 && i < d.fill.length) imposta(d, LETTERE[i]);
  else return;
  e.preventDefault();
});

$<HTMLInputElement>("nome").addEventListener("input", e => { ordine[corrente].nome = (e.target as HTMLInputElement).value; salva(); });
$<HTMLInputElement>("nome").addEventListener("change", render);

(async () => {
  dati = await (await fetch("/letture.json")).json();
  const dub = (f: Foglio) => f.codice ? Math.min(2, ...f.domande.filter(dubbio).map(d => d.conf)) : -1; // prima i fogli senza codice, poi i piu' dubbi
  ordine = dati.fogli.slice().sort((a, b) => dub(a) - dub(b));
  const nonLetti = dati.errori.filter(e => !e.id).length; // file senza foglio risposte riconosciuto (gli altri errori si sistemano qui)
  if (nonLetti) $("avviso").textContent = `${nonLetti} file non letti: vedi il foglio Anomalie di risposte_scansioni.xlsx`;
  if (!ordine.length) { $("righe").replaceChildren(h("p", "vuoto", "Nessun foglio letto.")); return; }
  apri(0);
})();
