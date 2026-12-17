// Display code only. All game rules are in Python (silk_road.py and app.py).
// Written by Rizvon Navruzov.
{
const ALT = [800, 850, 420, 1960, 2200, 3650];            // metres, for the map only
const TOWNS = ["Dushanbe","Hisor","Vakhsh","Rushan","Khorog","Murghab"];
const GOODS = ["apples","yak_meat","cotton","qurut"];    // order of the cards
const X = [80, 250, 420, 590, 760, 920];
const Y = ALT.map(a => Math.round(292 - a / 3650 * 190));
const KIND = {danger:"bad", success:"win", gold:"win", info:"info"};   // journal colours

let S = null;           // last snapshot from the server
let trade = "buy";
let note = null;        // error or market line shown on top of the journal
let busy = false;       // true while waiting for the server
let evQueue = [];       // road events still to show
let ending = null;      // final result, shown after the events

// Short way to find an element. Rizvon Navruzov.
const $ = id => document.getElementById(id);
// Makes text safe to put into HTML. Rizvon Navruzov.
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
// Shows yak_meat as "yak meat". Rizvon Navruzov.
const nm = s => s.replaceAll("yak_meat", "yak meat");
// Same, with a capital first letter. Rizvon Navruzov.
const cap = s => { s = nm(s); return s[0].toUpperCase() + s.slice(1); };

// Sends a request to Flask and returns the answer. Rizvon Navruzov.
async function api(path, body){
  try {
    const options = body === undefined ? {} : {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)};
    const response = await fetch(path, options);
    return await response.json();
  } catch {
    return {error:"Cannot reach the server. Is app.py still running?"};
  }
}
// Shows a short message at the bottom of the screen. Rizvon Navruzov.
function toast(text){
  $("toast").textContent = text; $("toast").style.opacity = 1;
  setTimeout(() => $("toast").style.opacity = 0, 4000);
}
// Does one game action and redraws the page. Rizvon Navruzov.
async function act(path, body){
  if (busy) return null;
  busy = true;
  const data = await api(path, body);
  busy = false;
  if (data.error) { note = {text:data.error, kind:"bad"}; render(); return null; }
  note = null; S = data; render();
  return data;
}

// Fills a Top 5 list. Rizvon Navruzov.
async function showHighScores(el){
  const scores = await api("/api/high_scores");
  if (!Array.isArray(scores)) return toast(scores.error);
  el.innerHTML = scores.length ? scores.map(s => `<li><span>${esc(s.name)}</span><b>${esc(s.score)} TJS</b></li>`).join("") : `<li class="none">No high scores yet.</li>`;
}
// Shows the end screen with the score breakdown. Rizvon Navruzov.
async function showEnd(data){
  const p = data.player;
  $("eH").textContent = `The journey is over, ${p.name}!`;
  $("eBody").innerHTML = `<div class="big">${data.score} TJS</div>
    <div class="row"><span>Coins</span><b>${p.coins}</b></div>
    <div class="row"><span>Cargo at ${esc(p.town)} prices</span><b>+${data.cargo_value}</b></div>
    <div class="row"><span>Unpaid debt</span><b>${p.debt ? "−" + p.debt : 0}</b></div>`;
  await showHighScores($("hsEnd"));
  $("ovEnd").hidden = false; $("again").focus();
}

/* ---------- Rendering ---------- */
const ICON = {
  apples:`<svg viewBox="0 0 40 40"><path d="M20 12c-4-3-12-2-12 8 0 8 6 14 9 14 2 0 2-1 3-1s1 1 3 1c3 0 9-6 9-14 0-10-8-11-12-8z" fill="#d9363e"/><path d="M14 16c-2 2-2 6-1 8" stroke="#ff8a8f" stroke-width="2" fill="none" stroke-linecap="round"/><path d="M20 12c0-3 1-5 3-6" stroke="#6b4423" stroke-width="2" fill="none"/><path d="M22 9c3-3 7-2 8 0-3 2-6 2-8 0z" fill="#5fae5a"/></svg>`,
  cotton:`<svg viewBox="0 0 40 40"><path d="M20 34v-8" stroke="#7a5a3a" stroke-width="2"/><circle cx="14" cy="20" r="7" fill="#f4f6fa"/><circle cx="26" cy="20" r="7" fill="#f4f6fa"/><circle cx="20" cy="13" r="7" fill="#fff"/><circle cx="20" cy="22" r="6" fill="#e3e9f2"/><path d="M12 27l8-2 8 2" stroke="#6b4b2f" stroke-width="2" fill="none"/></svg>`,
  qurut:`<svg viewBox="0 0 40 40"><circle cx="13" cy="24" r="7" fill="#efe7d4"/><circle cx="27" cy="24" r="7" fill="#e6dcc3"/><circle cx="20" cy="14" r="7" fill="#f7f1e2"/><circle cx="18" cy="12" r="2" fill="#fff"/><circle cx="11" cy="22" r="1.6" fill="#fff"/></svg>`,
  yak_meat:`<svg viewBox="0 0 40 40"><path d="M8 20c0-8 10-12 18-9 6 2 8 8 5 13-3 6-12 8-17 5-4-2-6-5-6-9z" fill="#b8443f"/><path d="M12 20c2-4 8-6 13-4" stroke="#f0b6b0" stroke-width="2.5" fill="none" stroke-linecap="round"/><circle cx="27" cy="22" r="3" fill="#f6e7da"/></svg>`
};
// Moves the yak cart to a town. Rizvon Navruzov.
function moveCart(i, instant){
  const c = $("cart");
  if (instant) { c.style.transition = "none"; requestAnimationFrame(() => c.style.transition = ""); }
  c.style.transform = `translate(${X[i]}px, ${Y[i] - 26}px)`;
}
// Draws the road and the towns. Rizvon Navruzov.
function renderMap(){
  const p = S.player, here = TOWNS.indexOf(p.town);
  $("road").setAttribute("points", X.map((x, i) => `${x},${Y[i]}`).join(" "));
  $("towns").innerHTML = TOWNS.map((t, i) => {
    const d = Math.abs(i - here);
    return `<g class="town" tabindex="0" role="button" data-t="${t}" aria-label="${t}${i === here ? ", you are here" : `, ${d} day${d > 1 ? "s" : ""} away`}">
      <circle class="dot" cx="${X[i]}" cy="${Y[i]}" r="${i === here ? 11 : 8}" fill="${i === here ? "#f4a640" : "#142744"}" stroke="#ffd08a" stroke-width="3"/>
      <text x="${X[i]}" y="${Y[i] + 30}" text-anchor="middle" fill="#eef2f7" font-family="Philosopher,serif" font-size="19" font-weight="700">${t}</text>
      <text x="${X[i]}" y="${Y[i] + 47}" text-anchor="middle" fill="#a7b6cc" font-size="13">${ALT[i]} m${i === here ? "" : ` · ${d}d`}</text>
    </g>`;
  }).join("");
}
// Redraws the game screen from the last snapshot. Rizvon Navruzov.
function render(){
  if (!S || !S.started) return;
  const p = S.player;
  $("sName").textContent = p.name;
  $("sDay").textContent = `${Math.min(p.day, S.max_days)} / ${S.max_days}`;
  $("dayBar").firstElementChild.style.width = Math.min(100, p.day / S.max_days * 100) + "%";
  $("sCoins").textContent = `${p.coins} TJS`;
  $("sTown").textContent = p.town;
  renderMap();
  moveCart(TOWNS.indexOf(p.town));
  $("mTitle").textContent = `Market in ${p.town}`;
  [...$("tradeSeg").children].forEach(b => b.setAttribute("aria-pressed", b.dataset.v === trade));
  const space = S.cargo_limit - p.cargo_used;
  $("goods").innerHTML = GOODS.map(g => {
    const pr = S.prices[g], base = S.base_prices[p.town][g];
    const avgAll = S.towns.reduce((s, t) => s + S.base_prices[t][g], 0) / S.towns.length;
    const tag = pr < avgAll * 0.85 ? `<span class="tag lo">Cheap here</span>` : pr > avgAll * 1.15 ? `<span class="tag hi">Sells high</span>` : `<span class="tag mid">Fair price</span>`;
    const max = trade === "buy" ? Math.max(0, Math.min(space, Math.floor(p.coins / pr))) : p.cargo[g];
    return `<div class="good" data-g="${g}">
      <div class="top">${ICON[g]}<h3>${cap(g)}</h3></div>
      <div class="pr">${pr} <small>TJS / kg · ${pr > base ? "▲" : pr < base ? "▼" : "="} usual ${base}</small></div>
      ${tag}
      <div class="own">You have <b>${p.cargo[g]}</b></div>
      <div class="qty"><button type="button" data-a="dec" aria-label="Less">−</button><input id="q-${g}" type="number" inputmode="numeric" min="0" value="${Math.min(max, 1)}" aria-label="How many kg of ${nm(g)}"><button type="button" data-a="inc" aria-label="More">+</button><button type="button" class="mx" data-a="max" data-max="${max}">Max ${max}</button></div>
      <button class="act ${trade === "sell" ? "s" : "pri"}" data-a="go" ${max ? "" : "disabled"}>${trade === "buy" ? "Buy" : "Sell"}</button>
    </div>`;
  }).join("");
  $("cLoad").textContent = `${p.cargo_used} / ${S.cargo_limit}`;
  $("cMeter").style.width = p.cargo_used / S.cargo_limit * 100 + "%";
  $("cList").innerHTML = GOODS.map(g => `<div class="row"><span>${cap(g)}</span><b>${p.cargo[g]} kg</b></div>`).join("");
  $("debt").textContent = `${p.debt} TJS`;
  $("repay").disabled = !p.debt;
  $("borrow").disabled = p.debt + S.loan_payback > S.max_debt;
  // newest message first
  const lines = S.messages.map(m => ({day:`Day ${m.day}`, text:m.text, kind:KIND[m.kind]})).reverse();
  if (note) lines.unshift({day:`Day ${Math.min(p.day, S.max_days)}`, text:note.text, kind:note.kind});
  $("log").innerHTML = lines.map(l => `<li class="${l.kind}"><small>${esc(l.day)}</small><span>${esc(nm(l.text))}</span></li>`).join("");
}

/* ---------- Event art ---------- */
const ART = {
  bandits:`<rect width="480" height="120" fill="#2a1520"/><path d="M0 120 L120 50 L220 100 L340 40 L480 110 V120Z" fill="#40202c"/><g fill="#0d0a10"><circle cx="200" cy="60" r="12"/><path d="M186 72 h28 l6 40 h-40z"/><circle cx="280" cy="64" r="11"/><path d="M267 75 h26 l5 37 h-36z"/></g><rect x="190" y="56" width="20" height="5" fill="#ef5b5b"/><rect x="271" y="60" width="18" height="5" fill="#ef5b5b"/>`,
  storm:`<rect width="480" height="120" fill="#1c2a40"/><path d="M0 120 L140 30 L240 90 L360 20 L480 100 V120Z" fill="#dfe8f5"/><g stroke="#fff" stroke-width="2" opacity=".7">${Array.from({length:30}, (_, i) => `<line x1="${i * 17}" y1="${(i * 37) % 100}" x2="${i * 17 - 6}" y2="${(i * 37) % 100 + 10}"/>`).join("")}</g>`,
  traveller:`<rect width="480" height="120" fill="#24406b"/><circle cx="400" cy="30" r="16" fill="#fff3d6"/><path d="M0 120 Q240 70 480 120Z" fill="#142744"/><circle cx="240" cy="62" r="9" fill="#f0c9a0"/><path d="M228 72 h24 l4 34 h-32z" fill="#6d4bd1"/><path d="M252 76 l18 26" stroke="#8a5a2b" stroke-width="4"/>`,
  found:`<rect width="480" height="120" fill="#24406b"/><path d="M0 120 Q240 80 480 120Z" fill="#142744"/><path d="M0 112 H480" stroke="#f4a640" stroke-width="3" stroke-dasharray="9 8"/><rect x="200" y="70" width="44" height="34" rx="4" fill="#8a5a2b"/><rect x="200" y="70" width="44" height="9" fill="#b07a40"/><circle cx="262" cy="96" r="9" fill="#d9363e"/><circle cx="276" cy="100" r="7" fill="#efe7d4"/>`,
  skies:`<rect width="480" height="120" fill="#3d7bd1"/><circle cx="380" cy="34" r="20" fill="#ffe7a3"/><path d="M0 120 L120 40 L220 100 L330 30 L480 110 V120Z" fill="#eef4fb"/><g stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".8"><path d="M40 40 H120"/><path d="M60 56 H150"/><path d="M30 72 H100"/></g>`
};
// word in the server message -> picture and title of the pop-up
const EVENTS = [
  ["Bandits", "bandits", "Bandits on the mountain pass!"],
  ["storm", "storm", "A mountain storm!"],
  ["traveller", "traveller", "A stranded traveller"],
  ["abandoned", "found", "Goods by the roadside!"],
  ["Clear Pamir", "skies", "Clear Pamir skies!"],
];
// Shows the next road event, then the end screen if the game is over. Rizvon Navruzov.
function showNextEvent(){
  const text = evQueue.shift();
  if (!text) {
    $("ovEvent").hidden = true;
    if (ending) { showEnd(ending); ending = null; }
    return;
  }
  const ev = EVENTS.find(e => text.includes(e[0]));
  if (!ev) return showNextEvent();
  $("evArt").innerHTML = ART[ev[1]]; $("evH").textContent = ev[2]; $("evP").textContent = nm(text);
  $("ovEvent").hidden = false; $("evOk").focus();
}

/* ---------- UI actions ---------- */
// Opens the travel dialog. Rizvon Navruzov.
function openTravel(pre){
  const p = S.player, here = TOWNS.indexOf(p.town);
  $("tList").innerHTML = TOWNS.map((t, i) => {
    const d = Math.abs(i - here), late = p.day + d > S.max_days;
    return `<li><button data-t="${t}" ${i === here ? "disabled" : ""} ${t === pre ? 'class="pri"' : ""}><span>${i + 1}. ${t}</span><small>${i === here ? "you are here" : `${d} day${d > 1 ? "s" : ""}${late ? " · ends the journey" : ""}`}</small></button></li>`;
  }).join("");
  $("ovTravel").hidden = false;
  ($("tList").querySelector(".pri") || $("tList").querySelector("button:not(:disabled)")).focus();
}
// Travels, then shows what happened on the road. Rizvon Navruzov.
async function doTravel(t){
  $("ovTravel").hidden = true;
  const data = await act("/api/travel", {town:t});
  if (!data) return;
  evQueue = data.events;
  ending = data.game_over ? data : null;
  showNextEvent();
}
// Ends the journey early. Rizvon Navruzov.
async function doQuit(){
  $("ovQuit").hidden = true;
  const data = await act("/api/quit", {});
  if (data) showEnd(data);
}
// Handles menu choices 1 to 5. Rizvon Navruzov.
function menu(k){
  if (!S || !S.started || S.game_over || busy) return;
  if (!$("ovTravel").hidden || !$("ovEvent").hidden || !$("ovQuit").hidden) return;
  if (k === "1") note = {text:`Market in ${S.player.town}: ` + GOODS.map(g => `${nm(g)} ${S.prices[g]}`).join(" · ") + " TJS", kind:""};
  if (k === "2" || k === "3") trade = k === "2" ? "buy" : "sell";
  if (k === "4") return openTravel();
  if (k === "5") { $("ovQuit").hidden = false; $("qNo").focus(); return; }
  render();
  $("market").scrollIntoView({behavior:"smooth", block:"start"});
}
// Switches from the start screen to the game screen. Rizvon Navruzov.
function showGame(){
  $("start").hidden = true; $("game").hidden = false;
  moveCart(TOWNS.indexOf(S.player.town), true); render(); window.scrollTo(0, 0);
}

$("tradeSeg").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { trade = b.dataset.v; render(); } });
$("setupForm").addEventListener("submit", async e => {
  e.preventDefault();
  const data = await api("/api/start", {name:$("n1").value});
  if (data.error) return toast(data.error);
  S = data; note = null; trade = "buy"; showGame();
});
$("menu").addEventListener("click", e => { const b = e.target.closest("button"); if (b) menu(b.dataset.k); });
document.addEventListener("keydown", e => {
  if (e.key === "Escape") { $("ovTravel").hidden = true; $("ovQuit").hidden = true; return; }
  if (e.target.tagName === "INPUT" || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key.length === 1 && "12345".includes(e.key)) menu(e.key);
});
$("goods").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  const card = b.closest(".good"), g = card.dataset.g, inp = card.querySelector("input");
  const max = +card.querySelector(".mx").dataset.max;
  if (b.dataset.a === "inc") inp.value = Math.min(max, (+inp.value || 0) + 1);
  if (b.dataset.a === "dec") inp.value = Math.max(0, (+inp.value || 0) - 1);
  if (b.dataset.a === "max") inp.value = max;
  if (b.dataset.a === "go") act(`/api/${trade}`, {item:g, amount:Number(inp.value)});
});
$("towns").addEventListener("click", e => { const t = e.target.closest(".town"); if (t && t.dataset.t !== S.player.town) openTravel(t.dataset.t); });
$("towns").addEventListener("keydown", e => { const t = e.target.closest(".town"); if (t && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); if (t.dataset.t !== S.player.town) openTravel(t.dataset.t); } });
$("tList").addEventListener("click", e => { const b = e.target.closest("button"); if (b) doTravel(b.dataset.t); });
$("tvCancel").addEventListener("click", () => $("ovTravel").hidden = true);
$("evOk").addEventListener("click", showNextEvent);
$("qNo").addEventListener("click", () => $("ovQuit").hidden = true);
$("qYes").addEventListener("click", doQuit);
$("borrow").addEventListener("click", () => act("/api/bank", {action:"borrow"}));
$("repay").addEventListener("click", () => act("/api/bank", {action:"repay"}));
$("again").addEventListener("click", () => {
  $("ovEnd").hidden = true; $("game").hidden = true; $("start").hidden = false; showHighScores($("hsStart")); window.scrollTo(0, 0);
});

// Loads the page: continues a running game and shows the Top 5. Rizvon Navruzov.
async function boot(){
  const data = await api("/api/state");
  if (data.error) toast(data.error);
  if (data.started && !data.game_over) { S = data; showGame(); }
  showHighScores($("hsStart"));
}
boot();
}
