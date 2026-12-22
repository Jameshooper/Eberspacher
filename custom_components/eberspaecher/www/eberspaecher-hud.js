/* Eberspächer EasyStart Web - control panel.
 *
 * Runs inside Home Assistant's own page, so it uses the normal Home Assistant login and
 * can only touch the entities listed in the panel config (see panel.py). */

const TEXT = {
  en: {
    connecting: "Connecting…", parked: "Parked", offline: "Not available",
    start: "Start heat", heating: "Heating", stop: "Stop", off: "Heater off",
    left: "min left", runfor: "Run for", min: "min", car: "Car", live: "Live", justnow: "Just now",
    ago: "ago", h: "h", m: "min", ask: "Ask the car for its temperature", asked: "Asked, wait a moment",
    schedule: "Schedule on", starts: "Starts", ready: "Ready by", readyonce: "Be ready by (one-off)",
    cancel: "Cancel", next: "Next", learnedword: "learned", learn: "Learn my times", nodays: "No days chosen", pick: "Tap to choose a time", lastheated: "Last heated", paused: "Paused until", ev: "Electric", fuel: "Fuel",
    evrange: "Electric range", fuelrange: "Petrol range", odo: "Odometer", v12: "12 V", none: "None",
    failed: "Could not do that: ", never: "Never", lastev: "Electric · last",
    cw: "Car wash", cwplan: "Plan", cwlast: "Last wash", cwopen: "Open", cwclosed: "Closed", cwtemp: "Temporarily closed", cwperm: "Permanently closed", cwportal: "Open Boss Gloss", cwpick: "Choose a wash program", cwprog: "Wash program", cwhome: "Home wash",
  },
  de: {
    connecting: "Verbinde…", parked: "Geparkt", offline: "Nicht verfügbar",
    start: "Heizen", heating: "Heizt", stop: "Stopp", off: "Heizung aus",
    left: "Min übrig", runfor: "Laufzeit", min: "Min", car: "Auto", live: "Live", justnow: "Gerade eben",
    ago: "her", h: "Std", m: "Min", ask: "Temperatur vom Auto abfragen", asked: "Angefragt, kurz warten",
    schedule: "Zeitplan an", starts: "Startet", ready: "Bereit um", readyonce: "Einmalig bereit um",
    cancel: "Abbrechen", next: "Nächste", learnedword: "gelernt", learn: "Zeiten lernen", nodays: "Keine Tage gewählt", pick: "Zeit wählen", lastheated: "Zuletzt geheizt", paused: "Pausiert bis", ev: "Elektrisch", fuel: "Tank",
    evrange: "E-Reichweite", fuelrange: "Benzin-Reichweite", odo: "Kilometerstand", v12: "12 V", none: "Keine",
    failed: "Das hat nicht geklappt: ", never: "Nie", lastev: "Elektrisch · zuletzt",
    cw: "Autowäsche", cwplan: "Plan", cwlast: "Letzte Wäsche", cwopen: "Geöffnet", cwclosed: "Geschlossen", cwtemp: "Vorübergehend geschlossen", cwperm: "Dauerhaft geschlossen", cwportal: "Boss Gloss öffnen", cwpick: "Waschprogramm wählen", cwprog: "Waschprogramm", cwhome: "Heimanlage",
  },
  sv: {
    connecting: "Ansluter…", parked: "Parkerad", offline: "Inte tillgänglig",
    start: "Starta värme", heating: "Värmer", stop: "Stopp", off: "Värmaren av",
    left: "min kvar", runfor: "Körtid", min: "min", car: "Bil", live: "Live", justnow: "Nyss",
    ago: "sedan", h: "t", m: "min", ask: "Fråga bilen om temperatur", asked: "Frågad, vänta lite",
    schedule: "Schema på", starts: "Startar", ready: "Klar kl", readyonce: "Klar kl (engång)",
    cancel: "Avbryt", next: "Nästa", learnedword: "inlärd", learn: "Lär in mina tider", nodays: "Inga dagar valda", pick: "Välj tid", lastheated: "Senast värmd", paused: "Pausad till", ev: "El", fuel: "Bränsle",
    evrange: "Elräckvidd", fuelrange: "Bensinräckvidd", odo: "Mätare", v12: "12 V", none: "Inga",
    failed: "Det gick inte: ", never: "Aldrig", lastev: "El · senast",
    cw: "Biltvätt", cwplan: "Plan", cwlast: "Senaste tvätt", cwopen: "Öppen", cwclosed: "Stängd", cwtemp: "Tillfälligt stängd", cwperm: "Permanent stängd", cwportal: "Öppna Boss Gloss", cwpick: "Välj tvättprogram", cwprog: "Tvättprogram", cwhome: "Hemmatvätt",
  },
  fi: {
    connecting: "Yhdistetään…", parked: "Pysäköity", offline: "Ei saatavilla",
    start: "Käynnistä lämmitys", heating: "Lämmittää", stop: "Pysäytä", off: "Lämmitin pois",
    left: "min jäljellä", runfor: "Kesto", min: "min", car: "Auto", live: "Reaaliaika", justnow: "Juuri nyt",
    ago: "sitten", h: "t", m: "min", ask: "Kysy auton lämpötilaa", asked: "Kysytty, odota hetki",
    schedule: "Aikataulu päällä", starts: "Käynnistyy", ready: "Valmis klo", readyonce: "Valmis klo (kerran)",
    cancel: "Peruuta", next: "Seuraava", learnedword: "opittu", learn: "Opi aikani", nodays: "Ei päiviä valittu", pick: "Valitse aika", lastheated: "Viimeksi lämmitetty", paused: "Tauolla asti", ev: "Sähkö", fuel: "Polttoaine",
    evrange: "Sähkökantama", fuelrange: "Bensiinikantama", odo: "Matkamittari", v12: "12 V", none: "Ei mitään",
    failed: "Se ei onnistunut: ", never: "Ei koskaan", lastev: "Sähkö · viimeksi",
    cw: "Autopesu", cwplan: "Sopimus", cwlast: "Viimeisin pesu", cwopen: "Auki", cwclosed: "Suljettu", cwtemp: "Tilapäisesti suljettu", cwperm: "Pysyvästi suljettu", cwportal: "Avaa Boss Gloss", cwpick: "Valitse pesuohjelma", cwprog: "Pesuohjelma", cwhome: "Kotipesula",
  },
};

const HL = ["34.3,112.3 100.5,120.0 137.1,154.8 131.2,167.8 76.8,169.0 42.5,157.2 30.7,134.7",
  "472.7,112.3 395.9,124.1 379.4,158.4 401.8,167.8 437.3,167.2 473.9,152.5 481.6,133.0"];
const BP = ["28.4,213.9 89.8,223.4 87.5,237.5 29.5,234.0", "483.4,213.9 421.9,224.5 424.3,238.7 482.2,235.2"];
const PJ = [[56.1, 135.9], [88.6, 140.0], [428.4, 138.9], [459.7, 133.5]];
const FL = [[72.1, 137.7], [444.4, 135.9]];
const svg = (cls, inner) =>
  `<svg class="lights ${cls}" viewBox="0 0 520 342" preserveAspectRatio="none">${inner}</svg>`;
const DAY = svg("", HL.map(p => `<polygon points="${p}" fill="#000" opacity=".38" filter="url(#b3)"/>`).join("")) +
  svg("glow", BP.map(p => `<polygon points="${p}" fill="#7fdcff" opacity=".55" filter="url(#b12)"/><polygon points="${p}" fill="#d8f7ff" opacity=".75" filter="url(#b3)"/>`).join("") +
    `<line x1="33.1" y1="224.5" x2="86.3" y2="231" stroke="#fff" stroke-width="5" stroke-linecap="round" filter="url(#b1)"/>` +
    `<line x1="478.6" y1="224.5" x2="426.6" y2="232.2" stroke="#fff" stroke-width="5" stroke-linecap="round" filter="url(#b1)"/>`);
const NIGHT = svg("glow glow-night",
  ["72.1", "444.4"].map(x => `<ellipse cx="${x}" cy="342" rx="120" ry="110" fill="#6fa8d6" opacity=".35" filter="url(#b25)"/>`).join("") +
  HL.map(p => `<polygon points="${p}" fill="#9fe6ff" opacity=".35" filter="url(#b3)"/>`).join("") +
  PJ.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="34" fill="#6fd3ff" opacity=".5" filter="url(#b25)"/><circle cx="${x}" cy="${y}" r="15" fill="#c8f3ff" opacity=".9" filter="url(#b6)"/><circle cx="${x}" cy="${y}" r="7" fill="#fff" filter="url(#b1)"/>`).join("") +
  FL.map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="46" ry="1.3" fill="#fff" filter="url(#b1)"/><ellipse cx="${x}" cy="${y}" rx="60" ry="4" fill="#7fdcff" opacity=".6" filter="url(#b3)"/>`).join("") +
  BP.map(p => `<polygon points="${p}" fill="#d8f7ff" opacity=".4" filter="url(#b3)"/>`).join(""));

/* The look shared with Koti and the other home apps, loaded with this file's own ?v= suffix so a new version
 * reaches phones. Never wait for them at the top of this file: Home Assistant opens the page as soon
 * as the file has loaded, and a page that is not registered by then stays blank. */
const local = (file, n) => new URL(`./${file}${new URL(import.meta.url).search || "?v="}${n ? `&try=${n}` : ""}`, import.meta.url);
const pause = (ms) => new Promise((done) => setTimeout(done, ms));
const waiting = new Set();
let HOME_CSS = "";
const wait = (page, text = "Loading…") => {
  const note = document.createElement("p");
  note.setAttribute("role", "status");
  note.style.cssText = "margin:0;padding:40vh 24px 0;text-align:center;font:16px -apple-system,system-ui,sans-serif;color:var(--secondary-text-color,#777)";
  note.textContent = text;
  page.shadowRoot.replaceChildren(note);
};
(async () => {
  for (let n = 0; !HOME_CSS; n++) {
    try {
      const css = await Promise.race([
        fetch(local("home.css", n)),
        pause(10000).then(() => { throw new Error("timeout"); }),
      ]);
      if (!css.ok) throw new Error(`home.css: ${css.status}`);
      HOME_CSS = await css.text();
    } catch (_) {  // a phone waking up often has no connection for a moment
      if (n > 1) waiting.forEach((page) => wait(page, "No connection to Home Assistant. Trying again…"));
      await pause(Math.min(500 * 2 ** n, 8000));
    }
  }
  waiting.forEach((page) => { page.shadowRoot.replaceChildren(); if (page._hass) page.hass = page._hass; });
  waiting.clear();
})();

const STYLE = `
  * { box-sizing: border-box; min-width: 0; }
  button { font: inherit; color: inherit; cursor: pointer; }
  .page { position: relative; z-index: 1; padding: max(16px, env(safe-area-inset-top)) 16px max(28px, env(safe-area-inset-bottom)); }
  :host([embedded]) .page { padding-top: 16px; }
  .wrap { max-width: 1040px; margin: 0 auto; display: grid; grid-template-columns: minmax(0, 1fr); gap: 14px; align-items: start; }
  .col { display: grid; gap: 14px; }
  .panel { padding: 18px; }
  .sub { margin-top: 4px; font-size: 15px; color: var(--k-muted); display: flex; align-items: center; gap: 8px; }
  .dot { width: 9px; height: 9px; border-radius: 50%; background: var(--k-green); }
  .dot.on { background: var(--k-heat); }
  .label { font-size: 13px; color: var(--k-muted); }
  .title { font-size: 16px; font-weight: 650; }
  /* The photo keeps its own dark edges in light mode too, so the labels on it stay light */
  .frame { position: relative; margin: 14px 0 0; border-radius: 18px; overflow: hidden; background: #0a1430; }
  .frame img { width: 100%; display: block; transition: filter .8s; }
  .frame.night img { filter: brightness(.68) saturate(1.1); }
  .lights { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 2; }
  .glow { mix-blend-mode: screen; }
  .frame.night .glow-night { animation: breathe 3s ease-in-out infinite; }
  .heat { position: absolute; left: 0; right: 0; bottom: 0; height: 65%; z-index: 3; pointer-events: none; mix-blend-mode: screen;
    background: radial-gradient(ellipse 75% 100% at 50% 100%, rgba(255,150,50,.6), rgba(255,95,25,.3) 40%, transparent 75%); animation: heat 3.2s ease-in-out infinite; display: none; }
  .frame.heating .heat { display: block; }
  .temp { position: absolute; top: 10px; right: 10px; z-index: 5; display: flex; flex-direction: column; align-items: flex-end; padding: 8px 12px;
    border-radius: 14px; background: rgba(8,14,30,.72); color: #fff; backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); line-height: 1.15; }
  .temp .label, .temp .age { font-size: 12px; color: rgba(255,255,255,.82); }
  .temp b { font-size: 24px; font-weight: 650; }
  .temp b small { font-size: 13px; margin-left: 2px; font-weight: 500; }
  .temp.warm b { color: #ffb380; } .temp.cold b { color: #bfe3ff; } .temp.stale b { opacity: .6; }
  .frame.warn-amber { box-shadow: 0 0 0 3px var(--k-price); }
  .frame.warn-red { box-shadow: 0 0 0 3px var(--k-red); }
  @keyframes breathe { 0%,100% { opacity: .9 } 50% { opacity: 1 } }
  @keyframes heat { 0%,100% { opacity: .55; transform: translateY(8%) } 50% { opacity: 1; transform: translateY(0) } }
  .head { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
  .rings { display: flex; gap: 12px; flex: none; }
  .level { display: grid; justify-items: center; gap: 4px; font-size: 12px; color: var(--k-muted); }
  .ring { width: 58px; height: 58px; border-radius: 50%; display: grid; place-items: center; position: relative; }
  .ring::before { content: ""; position: absolute; inset: 6px; border-radius: 50%; background: var(--k-card); }
  .ring b { position: relative; font-size: 15px; font-weight: 650; color: var(--k-ink); font-variant-numeric: tabular-nums; }
  .row { display: flex; gap: 8px; margin-top: 8px; }
  .cell, .mini { flex: 1; padding: 10px 14px; border-radius: 16px; background: var(--k-fill); }
  .cell .v { font-size: 22px; font-weight: 600; margin-top: 2px; font-variant-numeric: tabular-nums; } .u { font-size: 13px; font-weight: 400; color: var(--k-muted); }
  .mini { display: flex; justify-content: space-between; align-items: baseline; gap: 6px; font-size: 15px; }
  .btns { display: flex; gap: 10px; }
  button.big { flex: 1; min-height: 76px; border: 0; border-radius: 20px; font-size: 15px; font-weight: 600; display: flex; flex-direction: column;
    align-items: center; justify-content: center; gap: 4px; background: var(--k-fill); }
  button.big:active { transform: scale(.97); }
  button.big svg { width: 26px; height: 26px; fill: currentColor; }
  #start { background: var(--k-heat); color: #fff; }
  #start.on { background: var(--k-heat-bg); color: var(--k-heat); }
  #stop { opacity: .6; } #stop.on { opacity: 1; background: var(--k-red-bg); color: var(--k-red); }
  .small { display: block; width: 100%; min-height: 44px; margin-top: 12px; padding: 11px 14px; border: 0; border-radius: 22px; font-size: 14px; font-weight: 600;
    text-align: center; text-decoration: none; color: var(--k-ink); background: var(--k-fill); }
  .small[disabled] { opacity: .5; cursor: default; }
  .status { margin-top: 12px; font-size: 14px; color: var(--k-muted); text-align: center; min-height: 20px; }
  .setting { margin-top: 16px; }
  .setting .top { display: flex; justify-content: space-between; align-items: baseline; }
  .setting .val { font-size: 18px; font-weight: 600; }
  .line { border-top: 1px solid var(--k-line); }
  .note { margin-top: 6px; font-size: 13px; color: var(--k-muted); line-height: 1.4; }
  input[type=range] { width: 100%; margin-top: 6px; accent-color: var(--k-heat); height: 44px; }
  input[type=datetime-local], input[type=time], select.cw { -webkit-appearance: none; appearance: none; min-height: 44px; border-radius: 14px; border: 1px solid var(--k-line);
    font: inherit; font-size: 16px; color: var(--k-ink); background: var(--k-card); color-scheme: light; }
  :host([dark]) input, :host([dark]) select { color-scheme: dark; }
  input[type=datetime-local], select.cw { display: block; width: 100%; max-width: 100%; text-align: left; margin-top: 8px; padding: 10px 12px; }
  .kv { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 12px 0; border-top: 1px solid var(--k-line); }
  .kv:first-of-type { border-top: 0; }
  .kv .k { font-size: 14px; color: var(--k-muted); flex: none; }
  .kv .v { font-size: 16px; text-align: right; }
  .pair { display: flex; align-items: center; gap: 12px; }
  .pair.off input { opacity: .45; }
  input[type=time] { text-align: center; min-width: 110px; padding: 8px 10px; }
  .pickwrap { position: relative; margin-top: 8px; }
  .pickwrap .ph { position: absolute; left: 13px; top: 0; bottom: 0; display: flex; align-items: center; font-size: 16px; color: var(--k-muted); pointer-events: none; }
  .pickwrap:not(.empty) .ph { display: none; }
  .pickwrap.empty input { color: transparent; }
  .toggle { display: flex; justify-content: space-between; align-items: center; min-height: 44px; font-size: 16px; }
  .cwstate { display: inline-block; margin-left: 6px; vertical-align: middle; font-size: 13px; font-weight: 600; padding: 3px 10px; border-radius: 999px; background: var(--k-green-bg); color: var(--k-green-ink); }
  .cwstate.closed { background: var(--k-red-bg); color: var(--k-red); }
  .hidden { display: none !important; }
  @media (min-width: 900px) { .wrap { grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 18px; } .page { padding: 28px 32px 40px; } :host([embedded]) .page { padding-top: 28px; } }
`;

const HTML = `
<div class="page"><div class="wrap">
  <div class="panel k-glass">
    <div class="head">
      <div>
        <h1 class="k-title">Optima</h1>
        <div class="sub"><span class="dot" id="dot"></span><span id="sub"></span></div>
      </div>
      <div class="rings">
        <div class="level" id="evRing" role="img"><div class="ring"><b id="ev">–</b></div><span id="evLabel"></span></div>
        <div class="level" id="fuelRing" role="img"><div class="ring"><b id="fuel">–</b></div><span id="fuelLabel"></span></div>
      </div>
    </div>
    <div class="frame" id="frame">
      <img src="/eberspaecher_static/car.webp" alt="">
      <svg width="0" height="0" style="position:absolute"><defs>
        <filter id="b1" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1"/></filter>
        <filter id="b3" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
        <filter id="b6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
        <filter id="b12" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter>
        <filter id="b25" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="25"/></filter>
      </defs></svg>
      <div id="lights"></div><div class="heat"></div>
      <div class="temp" id="temp"><span class="label" id="tempLabel"></span><b><span id="tempv">–</span><small>°C</small></b><span class="age" id="tempage"></span></div>
    </div>
    <div id="car" class="hidden">
      <div class="row">
        <div class="cell" id="evrCell"><div class="label" id="evrLabel"></div><div class="v"><span id="evr">–</span> <span class="u">km</span></div></div>
        <div class="cell" id="frCell"><div class="label" id="frLabel"></div><div class="v"><span id="fr">–</span> <span class="u">km</span></div></div>
      </div>
      <div class="row">
        <div class="mini" id="odoCell"><span class="label" id="odoLabel"></span><span><span id="odo">–</span> <span class="u">km</span></span></div>
        <div class="mini" id="v12Cell"><span class="label" id="v12Label"></span><span><span id="v12">–</span> <span class="u">V</span></span></div>
      </div>
    </div>
  </div>

  <div class="col">
  <div class="panel k-glass">
    <div class="btns">
      <button class="big" id="start"><svg viewBox="0 0 24 24"><path d="M17.66 11.2c-.23-.3-.51-.56-.77-.82-.67-.6-1.43-1.03-2.07-1.66C13.33 7.26 13 4.85 13.95 3c-.95.23-1.78.75-2.49 1.32-2.59 2.08-3.61 5.75-2.39 8.9.04.1.08.2.08.33 0 .22-.15.42-.35.5-.23.1-.47.04-.66-.12a.6.6 0 0 1-.14-.17c-1.13-1.43-1.31-3.48-.55-5.12C5.78 10 4.87 12.3 5 14.47c.06.5.12 1 .29 1.5.14.6.41 1.2.71 1.73 1.08 1.73 2.95 2.97 4.96 3.22 2.14.27 4.43-.12 6.07-1.6 1.83-1.66 2.47-4.32 1.53-6.6l-.13-.26c-.21-.46-.77-1.26-.77-1.26z"/></svg><span id="startLabel"></span></button>
      <button class="big" id="stop"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 18a8 8 0 1 1 0-16 8 8 0 0 1 0 16zM9 9h6v6H9z"/></svg><span id="stopLabel"></span></button>
    </div>
    <div class="status" id="hstatus"></div>
    <div class="setting" id="runSetting"><div class="top"><span class="label" id="runLabel"></span><span class="val"><span id="minsVal">–</span> <span class="u" id="minUnit"></span></span></div>
      <input type="range" id="mins" aria-labelledby="runLabel"></div>
    <button class="small" id="ask"></button>
  </div>

  <div class="panel k-glass" id="plan">
    <div class="toggle"><span id="schedLabel"></span><button class="k-switch" role="switch" aria-labelledby="schedLabel" id="sched"></button></div>
    <div id="schedInfo" style="margin-top:8px">
      <div class="kv" id="rbRow"><span class="k" id="rbK"></span><input type="time" id="rb" aria-labelledby="rbK"></div>
      <div class="kv" id="altRow"><span class="k" id="altK"></span><span class="pair"><button class="k-switch" role="switch" aria-labelledby="altK" id="altOn"></button><input type="time" id="alt" aria-labelledby="altK"></span></div>
    </div>
    <div class="note" id="nextNote" style="margin:2px 0 4px"></div>
    <div class="toggle line" id="learnRow" style="padding:10px 0"><span id="learnLabel"></span><button class="k-switch" role="switch" aria-labelledby="learnLabel" id="learn"></button></div>
    <div class="setting line" style="padding-top:14px;margin-top:0"><div class="label" id="onceLabel"></div>
      <div class="pickwrap empty" id="pickwrap"><input type="datetime-local" id="once" aria-labelledby="onceLabel"><span class="ph" id="ph"></span></div></div>
    <div class="note" id="onceNote"></div>
    <div class="note" id="onceNext"></div>
    <button class="small hidden" id="cancelOnce"></button>
    <div id="infoRows" style="margin-top:10px">
      <div class="kv" id="heatedRow"><span class="k" id="heatedK"></span><span class="v" id="heatedV"></span></div>
      <div class="kv" id="pausedRow"><span class="k" id="pausedK"></span><span class="v" id="pausedV"></span></div>
    </div>
  </div>

  <div class="panel k-glass hidden" id="wash">
    <div class="title" id="cwLabel"></div>
    <div class="setting" id="cwProgRow" style="margin-top:12px"><div class="label" id="cwProgK"></div>
      <select class="cw" id="cwSel" aria-labelledby="cwProgK"></select>
      <div class="note" id="cwDesc"></div></div>
    <div style="margin-top:6px">
      <div class="kv" id="cwHomeRow"><span class="k" id="cwHomeK"></span><span class="v"><span id="cwHomeV"></span> <span class="cwstate hidden" id="cwState"></span></span></div>
      <div class="note" id="cwHours" style="margin-top:-6px;padding-bottom:8px"></div>
      <div class="kv" id="cwPlanRow"><span class="k" id="cwPlanK"></span><span class="v" id="cwPlanV"></span></div>
      <div class="kv" id="cwLastRow"><span class="k" id="cwLastK"></span><span class="v" id="cwLastV"></span></div>
    </div>
    <a class="small hidden" id="cwPortal" target="_blank" rel="noopener noreferrer"></a>
  </div>
  </div>
</div></div>
<div class="k-toast hidden" id="toast" role="alert"></div>
`;

class EberspaecherHud extends HTMLElement {
  constructor() {
    super();
    this._root = this.attachShadow({ mode: "open" });
    if (!HOME_CSS) { waiting.add(this); wait(this); }
    this._built = false;
    this._busyUntil = 0;
    this._askedUntil = 0;
    this._lastNight = null;
  }

  connectedCallback() {
    this._tick = setInterval(() => this._render(), 30000);  // keeps "x min ago" current
    // Inside Koti the page is Koti's: only this page's own address carries the Optima name and icon
    if (window.location.pathname.startsWith("/eberspaecher")) this._brand();
  }
  disconnectedCallback() { clearInterval(this._tick); this._unbrand(); }

  // Safari reads the home-screen icon, name and start page when "Add to Home Screen" is used, so while
  // this page is open they are the Optima ones instead of Home Assistant's.
  _brand() {
    this._saved = [];
    const set = (selector, make, attr, value) => {
      let el = document.head.querySelector(selector);
      const created = !el;
      if (created) { el = make(); document.head.appendChild(el); }
      this._saved.push({ el, created, attr, old: el.getAttribute(attr) });
      el.setAttribute(attr, value);
    };
    const tag = (name, attrs) => () => { const e = document.createElement(name); Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v)); return e; };
    set('link[rel="apple-touch-icon"]', tag("link", { rel: "apple-touch-icon" }), "href", "/eberspaecher_static/apple-touch-icon.png");
    // Home Assistant's own manifest says to start at "/", which is the default dashboard;
    // newer iOS opens the shortcut there. This one starts at this page.
    set('link[rel="manifest"]', tag("link", { rel: "manifest" }), "href", "/eberspaecher_static/manifest.json");
    set('meta[name="apple-mobile-web-app-title"]', tag("meta", { name: "apple-mobile-web-app-title" }), "content", "Optima");
    this._title = document.title;
    document.title = "Optima";
  }

  _unbrand() {
    (this._saved || []).forEach(({ el, created, attr, old }) => {
      if (created) el.remove(); else if (old === null) el.removeAttribute(attr); else el.setAttribute(attr, old);
    });
    this._saved = [];
    if (this._title !== undefined) document.title = this._title;
    this._title = undefined;
  }

  set panel(p) { this._cfg = (p && p.config) || {}; this._render(); }
  set hass(h) {
    this._hass = h;
    this.toggleAttribute("dark", !!(h && h.themes && h.themes.darkMode));
    this._render();
  }
  set narrow(_) { /* the page is the same either way */ }
  set route(_) { }

  get _t() { return TEXT[(this._hass && this._hass.language || "en").slice(0, 2)] || TEXT.en; }
  // "Mon–Fri", "Sat–Sun", "Mon, Wed" from a list like ["mon","tue","wed"].
  _days(list) {
    const order = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];
    const idx = (list || []).map(d => order.indexOf(d)).filter(i => i >= 0).sort((a, b) => a - b);
    const lang = (this._hass && this._hass.language) || "en";
    const name = i => new Date(2024, 0, 1 + i).toLocaleDateString(lang, { weekday: "short" });
    const parts = [];
    for (let i = 0; i < idx.length;) {
      let j = i;
      while (j + 1 < idx.length && idx[j + 1] === idx[j] + 1) j++;
      parts.push(j - i >= 2 ? `${name(idx[i])}–${name(idx[j])}` : idx.slice(i, j + 1).map(name).join(", "));
      i = j + 1;
    }
    return parts.join(", ") || this._t.nodays;
  }
  // "Sat 7 Nov", or "Today" / "Tomorrow" in words, for a date and optional time.
  _when(date) {
    const lang = (this._hass && this._hass.language) || "en";
    const day = new Date(date.getFullYear(), date.getMonth(), date.getDate());
    const now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const diff = Math.round((day - today) / 864e5);
    if (diff === 0 || diff === 1) {
      const rtf = new Intl.RelativeTimeFormat(lang, { numeric: "auto" });
      const w = rtf.format(diff, "day");
      return w.charAt(0).toUpperCase() + w.slice(1);
    }
    return date.toLocaleDateString(lang, { weekday: "short", day: "numeric", month: "short" });
  }
  _id(name) { return (this._cfg.entities || {})[name]; }
  _car(name) { return (this._cfg.car || {})[name]; }
  _s(id) { return id && this._hass ? this._hass.states[id] : undefined; }
  _own(name) { return this._s(this._id(name)); }
  _num(s) { const v = s ? parseFloat(s.state) : NaN; return isNaN(v) ? null : v; }
  $(id) { return this._root.getElementById(id); }

  _build() {
    this._root.innerHTML = `<style>${HOME_CSS}${STYLE}</style>${HTML}`;
    this._built = true;
    const call = (domain, service, data) => this._call(domain, service, data);
    this.$("start").onclick = () => call("switch", "turn_on", { entity_id: this._id("heating") });
    this.$("stop").onclick = () => call("switch", "turn_off", { entity_id: this._id("heating") });
    this.$("mins").oninput = e => { this._busyUntil = Date.now() + 4000; this.$("minsVal").textContent = e.target.value; };
    this.$("mins").onchange = e => call("number", "set_value", { entity_id: this._id("run_time"), value: Number(e.target.value) });
    this.$("ask").onclick = () => {
      this._askedUntil = Date.now() + 20000; this._render();
      call("button", "press", { entity_id: this._id("request_temperature") });
    };
    this.$("sched").onclick = e => {
      const on = e.currentTarget.getAttribute("aria-checked") !== "true";
      e.currentTarget.setAttribute("aria-checked", String(on));
      this._busyUntil = Date.now() + 4000;
      call("switch", on ? "turn_on" : "turn_off", { entity_id: this._id("schedule") });
    };
    const setTime = (key, el) => { el.onchange = e => {
      if (!e.target.value) return;
      this._busyUntil = Date.now() + 4000;
      call("time", "set_value", { entity_id: this._id(key), time: e.target.value + ":00" });
    }; };
    setTime("ready_by", this.$("rb")); setTime("alt_ready_by", this.$("alt"));
    this.$("altOn").onclick = e => {
      const on = e.currentTarget.getAttribute("aria-checked") !== "true";
      e.currentTarget.setAttribute("aria-checked", String(on));
      this._busyUntil = Date.now() + 4000;
      call("switch", on ? "turn_on" : "turn_off", { entity_id: this._id("alt_on") });
    };
    this.$("learn").onclick = e => {
      const on = e.currentTarget.getAttribute("aria-checked") !== "true";
      e.currentTarget.setAttribute("aria-checked", String(on));
      this._busyUntil = Date.now() + 4000;
      call("switch", on ? "turn_on" : "turn_off", { entity_id: this._id("learn") });
    };
    this.$("once").onchange = e => {
      this.$("pickwrap").classList.toggle("empty", !e.target.value);
      if (!e.target.value) return;
      this._busyUntil = Date.now() + 4000;
      call("datetime", "set_value", { entity_id: this._id("ready_once"), datetime: e.target.value.replace("T", " ") + ":00" });
    };
    this.$("cancelOnce").onclick = () => call("button", "press", { entity_id: this._id("cancel_ready_once") });
    this.$("cwSel").onchange = e => {
      if (!e.target.value) return;
      this._busyUntil = Date.now() + 4000;
      call("select", "select_option", { entity_id: this._wash("program"), option: e.target.value });
    };
  }

  async _call(domain, service, data) {
    try {
      await this._hass.callService(domain, service, data);
    } catch (err) {
      const t = this.$("toast");
      t.textContent = this._t.failed + ((err && err.message) || err);
      t.classList.remove("hidden");
      clearTimeout(t._h);
      t._h = setTimeout(() => t.classList.add("hidden"), 6000);
    }
  }

  // A level beside the name: the circle is full at 100 % and empty at 0 %.
  _level(name, v, label, color) {
    const n = Math.max(0, Math.min(100, v || 0)), text = v === null ? "–" : `${Math.round(v)}%`;
    this.$(name).textContent = text;
    this.$(`${name}Label`).textContent = label;
    this.$(`${name}Ring`).setAttribute("aria-label", `${label} ${text}`);
    this.$(`${name}Ring`).firstElementChild.style.background = `conic-gradient(${color} ${n * 3.6}deg, var(--k-fill) 0)`;
  }

  _local(iso) {
    // "YYYY-MM-DDTHH:MM" in Home Assistant's time zone, for the date and time box.
    const parts = new Intl.DateTimeFormat("sv-SE", {
      timeZone: this._hass.config.time_zone, year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", hourCycle: "h23",
    }).format(new Date(iso));
    return parts.replace(" ", "T");
  }

  _ago(since) {
    const t = this._t;
    const mins = Math.max(0, Math.round((Date.now() - new Date(since)) / 60000));
    const text = mins < 60 ? `${mins} ${t.m}` : `${Math.floor(mins / 60)} ${t.h} ${mins % 60} ${t.m}`;
    return { mins, text: `${text} ${t.ago}` };
  }

  _render() {
    if (!this._hass || !this._cfg || !HOME_CSS) return;
    if (!this._built) this._build();
    const t = this._t;
    const sun = this._s("sun.sun");
    const night = !!sun && sun.state === "below_horizon";
    if (night !== this._lastNight) { this.$("lights").innerHTML = night ? NIGHT : DAY; this._lastNight = night; }

    const heatSwitch = this._own("heating");
    const available = !!heatSwitch && heatSwitch.state !== "unavailable";
    const heating = !!heatSwitch && heatSwitch.state === "on";
    const f = this.$("frame");
    f.classList.toggle("night", night);
    f.classList.toggle("heating", heating);

    // Optional car data, shown only for the sensors chosen in the options.
    const ev = this._num(this._s(this._car("ev"))), fuel = this._num(this._s(this._car("fuel")));
    const anyCar = ["ev_range", "fuel_range", "odometer", "battery_12v"].some(n => this._car(n));
    this.$("car").classList.toggle("hidden", !anyCar);
    const show = (id, on) => this.$(id).classList.toggle("hidden", !on);
    show("evRing", !!this._car("ev")); show("fuelRing", !!this._car("fuel"));
    show("evrCell", !!this._car("ev_range")); show("frCell", !!this._car("fuel_range"));
    show("odoCell", !!this._car("odometer")); show("v12Cell", !!this._car("battery_12v"));
    f.classList.toggle("warn-red", ev !== null && ev < 10);
    f.classList.toggle("warn-amber", !(ev !== null && ev < 10) && fuel !== null && fuel < 15);
    this.$("evrLabel").textContent = t.evrange; this.$("frLabel").textContent = t.fuelrange;
    this.$("odoLabel").textContent = t.odo; this.$("v12Label").textContent = t.v12;
    const val = (name, digits = 0) => { const v = this._num(this._s(this._car(name))); return v === null ? "–" : v.toFixed(digits); };
    this._level("ev", ev, t.ev, "var(--k-blue)");
    this._level("fuel", fuel, t.fuel, "var(--k-price)");
    this.$("evr").textContent = val("ev_range"); this.$("fr").textContent = val("fuel_range");
    this.$("odo").textContent = val("odometer"); this.$("v12").textContent = val("battery_12v", 1);

    // Heater.
    const remaining = this._num(this._own("remaining"));
    this.$("dot").classList.toggle("on", heating);
    this.$("sub").textContent = !available ? t.offline : heating ? t.heating : t.parked;
    this.$("start").classList.toggle("on", heating);
    this.$("stop").classList.toggle("on", heating);
    this.$("startLabel").textContent = heating ? t.heating : t.start;
    this.$("stopLabel").textContent = t.stop;
    let status = heating ? t.heating : t.off;
    if (heating && remaining) status += ` · ${remaining} ${t.left}`;
    const hs = heatSwitch && heatSwitch.attributes.heater_state;
    if (heating && hs && hs !== "ON") status += ` · ${String(hs).replace(/_/g, " ")}`;

    // The heater's own last temperature reading.
    const tempState = this._own("temperature");
    const tv = this._num(tempState);
    this.$("tempLabel").textContent = t.car;
    this.$("tempv").textContent = tv === null ? "–" : tv.toFixed(0);
    let age = null;
    if (tv !== null && tempState.last_changed) age = this._ago(tempState.last_changed);
    const asking = Date.now() < this._askedUntil;
    this.$("tempage").textContent = asking ? t.asked : age ? age.text : "";
    const te = this.$("temp");
    te.classList.toggle("warm", heating);
    te.classList.toggle("cold", !heating && tv !== null && tv < 5);
    te.classList.toggle("stale", !!age && age.mins > 90);
    if (tv !== null) status += ` · ${t.car} ${tv.toFixed(0)} °C`;
    this.$("hstatus").textContent = status;

    this.$("ask").textContent = t.ask;
    this.$("ask").disabled = !this._id("request_temperature") || asking;
    this.$("runLabel").textContent = t.runfor; this.$("minUnit").textContent = t.min;
    const run = this._own("run_time");
    show("runSetting", !!run);

    // Plan: schedule and the one-off ready-by time.
    const sched = this._own("schedule"), once = this._own("ready_once");
    show("plan", !!sched || !!once);
    this.$("schedLabel").textContent = t.schedule;
    show("sched", !!sched);
    const a = (sched && sched.attributes) || {};
    const rb = this._own("ready_by"), alt = this._own("alt_ready_by");
    show("schedInfo", !!sched);
    show("rbRow", !!rb); show("altRow", !!alt);
    const altOn = this._own("alt_on");
    show("altOn", !!altOn);
    this.$("rbK").textContent = rb ? this._days(rb.attributes.weekdays) : "";
    this.$("altK").textContent = alt ? this._days(alt.attributes.weekdays) : "";
    const nd = sched && sched.attributes && sched.attributes.next_day, nr = sched && sched.attributes && sched.attributes.next_ready_by;
    this.$("nextNote").textContent = nd && nr && sched.state === "on"
      ? `${t.next}: ${this._when(new Date(nd + "T12:00:00"))} · ${t.ready.toLowerCase()} ${nr}${sched.attributes.next_learned ? " (" + t.learnedword + ")" : ""}` : "";
    const learn = this._own("learn");
    show("learnRow", !!learn);
    this.$("learnLabel").textContent = t.learn;
    this.$("onceLabel").textContent = t.readyonce;
    show("pickwrap", !!once);
    const oa = (once && once.attributes) || {};
    const hasOnce = !!once && !["unknown", "unavailable"].includes(once.state);
    this.$("onceNote").textContent = hasOnce ? "" : (oa.last_result || "");
    const od = hasOnce ? new Date(once.state) : null;
    this.$("onceNext").textContent = od && !isNaN(od)
      ? `${t.next}: ${this._when(od)} · ${t.ready.toLowerCase()} ${od.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hour12: false })}` : "";
    show("cancelOnce", hasOnce && !!this._id("cancel_ready_once"));
    this.$("cancelOnce").textContent = t.cancel;
    const heated = this._own("last_heated");
    const pause = this._own("pause_until");
    const okState = e => !!e && e.state && !["unknown", "unavailable"].includes(e.state);
    show("heatedRow", !!heated); show("pausedRow", okState(pause));
    this.$("heatedK").textContent = t.lastheated;
    this.$("heatedV").textContent = okState(heated) ? this._ago(heated.state).text : t.never;
    this.$("pausedK").textContent = t.paused;
    this.$("pausedV").textContent = okState(pause) ? pause.state : "";
    this.$("ph").textContent = t.pick;

    this._renderWash(okState);

    // Do not move a control while it is being used.
    if (Date.now() > this._busyUntil) {
      this._fillWash();
      if (run) {
        const r = this.$("mins");
        r.min = run.attributes.min; r.max = run.attributes.max; r.step = run.attributes.step || 1;
        r.value = parseFloat(run.state); this.$("minsVal").textContent = Math.round(parseFloat(run.state));
      }
      this.$("sched").setAttribute("aria-checked", String(!!sched && sched.state === "on"));
      this.$("learn").setAttribute("aria-checked", String(!!learn && learn.state === "on"));
      const tv = e => (e && /^\d\d:\d\d/.test(e.state)) ? e.state.slice(0, 5) : "";
      this.$("rb").value = tv(rb); this.$("alt").value = tv(alt);
      this.$("altOn").setAttribute("aria-checked", String(!!altOn && altOn.state === "on"));
      this.$("alt").parentNode.classList.toggle("off", (!!altOn && altOn.state !== "on") || (!!alt && !(alt.attributes.weekdays || []).length));
      this.$("once").value = hasOnce ? this._local(once.state) : "";
      this.$("pickwrap").classList.toggle("empty", !this.$("once").value);
    }
  }

  // Boss Gloss car wash: shown only when the Boss Gloss integration is installed.
  _wash(name) { return (this._cfg.wash || {})[name]; }
  _renderWash(okState) {
    const t = this._t;
    const w = n => this._s(this._wash(n));
    const sel = w("program"), plan = w("plan"), last = w("last"), home = w("home"), open = w("open");
    const show = (id, on) => this.$(id).classList.toggle("hidden", !on);
    show("wash", !!(sel || plan || last || home || open));
    this.$("cwLabel").textContent = t.cw;
    show("cwProgRow", !!sel);
    this.$("cwProgK").textContent = t.cwprog;
    this.$("cwSel").disabled = !okState(sel);
    this.$("cwDesc").textContent = (okState(sel) && sel.attributes.description) || "";
    show("cwHomeRow", okState(home));
    this.$("cwHomeK").textContent = t.cwhome;
    this.$("cwHomeV").textContent = okState(home) ? home.state : "";
    const st = okState(open) ? open.state : null;
    const word = { open: t.cwopen, closed: t.cwclosed, temporarily_closed: t.cwtemp, permanently_closed: t.cwperm }[st];
    show("cwState", !!word);
    this.$("cwState").textContent = word || "";
    this.$("cwState").classList.toggle("closed", !!st && st !== "open");
    const oa = (open && open.attributes) || {};
    const hm = v => (typeof v === "string" && /^\d\d:\d\d/.test(v)) ? v.slice(0, 5) : null;
    const from = hm(oa.opening_time), to = hm(oa.closing_time);
    this.$("cwHours").textContent = okState(home) ? [from && to ? `${from}–${to}` : "", oa.store_event || ""].filter(Boolean).join(" · ") : "";
    show("cwPlanRow", okState(plan));
    this.$("cwPlanK").textContent = t.cwplan;
    if (okState(plan)) {
      const pa = plan.attributes, price = typeof pa.price === "number" ? ` · ${pa.price.toLocaleString(this._hass.language, { style: "currency", currency: "EUR" })}` : "";
      this.$("cwPlanV").textContent = `${plan.state}${price}`;
    }
    show("cwLastRow", !!last);
    this.$("cwLastK").textContent = t.cwlast;
    const where = last && last.attributes.car_wash;
    this.$("cwLastV").textContent = okState(last) ? `${this._when(new Date(last.state))}${where ? " · " + where : ""}` : t.never;
    const url = plan && plan.attributes.portal_url;
    const okUrl = typeof url === "string" && /^https:\/\/oma\.bossgloss\.fi(\/\d+)?$/.test(url);
    show("cwPortal", okUrl);
    if (okUrl) this.$("cwPortal").href = url;
    this.$("cwPortal").textContent = t.cwportal;
  }

  _fillWash() {
    const sel = this._s(this._wash("program")), box = this.$("cwSel");
    if (!sel) return;
    const opts = sel.attributes.options || [];
    const current = sel.state;
    const want = [""].concat(opts).join("\n");
    if (box._opts !== want) {
      box.replaceChildren();
      const ph = document.createElement("option");
      ph.value = ""; ph.textContent = this._t.cwpick; ph.disabled = true;
      box.appendChild(ph);
      opts.forEach(o => { const el = document.createElement("option"); el.value = o; el.textContent = o; box.appendChild(el); });
      box._opts = want;
    }
    box.value = opts.includes(current) ? current : "";
  }
}

if (!customElements.get("eberspaecher-hud")) customElements.define("eberspaecher-hud", EberspaecherHud);
