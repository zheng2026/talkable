// click_treasure.mjs — click every control of the 2026-12-07 treasure maps in headless Chrome and record what changed.
// usage: node scripts/click_treasure.mjs <variant> <base-url> <width> <height> <out.json> [shotdir]
// No packages (Node >= 22 WebSocket). Each step: run an action, wait, read the page state; optional screenshot.
import { spawn, execSync } from 'node:child_process';
import { writeFileSync, mkdtempSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [variant, base, w, h, out, shots] = process.argv.slice(2);
const W = +w, H = +h, port = 9400 + Math.floor(Math.random() * 400);
const profile = mkdtempSync(join(tmpdir(), 'clicktest-'));
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--disable-gpu', '--hide-scrollbars',
  `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, `--window-size=${W},${H}`, 'about:blank'], { stdio: 'ignore' });
const kill = () => { try { chrome.kill('SIGKILL'); } catch {} try { execSync(`pkill -9 -f -- '--user-data-dir=${profile}'`); } catch {} };
setTimeout(() => { console.error('deadline'); kill(); process.exit(2); }, 240000);
const sleep = ms => new Promise(r => setTimeout(r, ms));

let ws, id = 0; const pending = new Map(); const errors = [];
async function connect() {
  for (let i = 0; i < 50; i++) { try { const l = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); const p = l.find(t => t.type === 'page'); if (p) return p.webSocketDebuggerUrl; } catch {} await sleep(200); }
  throw new Error('no chrome');
}
const send = (method, params = {}) => new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); return r.result?.result?.value ?? r.result?.exceptionDetails?.exception?.description; };

// generic state: what a person would see
const STATE = `(() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
  const markers = [...document.querySelectorAll('.leaflet-marker-icon, .map-pin, .fallback-marker-btn')].filter(vis).length;
  const lines = document.querySelectorAll('.leaflet-overlay-pane path').length;
  const popup = document.querySelector('.leaflet-popup-content, #detail, .fallback-popup');
  const body = document.body.innerText;
  const prog = (body.match(/\\d+\\s*(of|\\/)\\s*\\d+[^\\n]{0,12}/) || [''])[0];
  const hint = (document.querySelector('#hint.open')||{}).textContent ? 'HINT OPEN' : '';
  const pressed = [...document.querySelectorAll('[aria-pressed="true"]')].filter(vis).map(b => b.textContent.trim().replace(/\\s+/g,' ').slice(0,18));
  const ls = Object.keys(localStorage).map(k => k + '=' + localStorage.getItem(k).slice(0, 80));
  const zoom = window.__map ? window.__map.getZoom() : (document.querySelector('.leaflet-container') ? 'leaflet' : '-');
  const center = (()=>{ const t = document.querySelector('.leaflet-map-pane'); return t ? t.style.transform : ''; })();
  const tz = (()=>{ const t=[...document.querySelectorAll('.leaflet-tile-loaded, .leaflet-tile')].map(i=>(i.src||'').match(/\\/(\\d+)\\/\\d+\\/\\d+\\.png/)).filter(Boolean).map(m=>+m[1]); return t.length? Math.max(...t):'-'; })();
  const dlg = (document.querySelector('dialog[open] h2')||{}).textContent || '';
  const err = (document.querySelector('dialog[open] #err')||{}).textContent || '';
  const notes = (document.getElementById('notesBtn')||{}).textContent || '';
  const qmarks = document.querySelectorAll('.qmark').length, picking = document.body.classList.contains('picking');
  const suggCards = document.querySelectorAll('[data-sugg]').length, noteCards = [...document.querySelectorAll('.card .unchecked')].length;
  return { dlg, err, notes, qmarks, picking, suggCards, noteCards, hint, url: location.href.slice(-40), tz, markers, lines, popup: popup && vis(popup) ? popup.innerText.replace(/\\s+/g,' ').slice(0,90) : '', progress: prog, pressed, ls, pane: center.slice(0,60) };
})()`;

const click = sel => `(() => { const els = [...document.querySelectorAll(${JSON.stringify(sel)})].filter(e => e.getBoundingClientRect().width > 0); if (!els.length) return 'NOT FOUND: ' + ${JSON.stringify(sel)}; els[0].scrollIntoView({block:'center'}); els[0].click(); return 'clicked ' + (els[0].textContent || els[0].getAttribute('aria-label') || '').trim().replace(/\\s+/g,' ').slice(0,40); })()`;
const clickNth = (sel, n) => `(() => { const els = [...document.querySelectorAll(${JSON.stringify(sel)})].filter(e => e.getBoundingClientRect().width > 0); const e = els[${n}]; if (!e) return 'NOT FOUND'; e.scrollIntoView({block:'center'}); e.click(); return 'clicked ' + (e.textContent||e.getAttribute('aria-label')||'').trim().replace(/\\s+/g,' ').slice(0,40); })()`;

const STEPS = {
  opus: [
    ['chip Talk rule off', click('.chip[data-f="policy"]')], ['chip Terrace off', click('.chip[data-f="terrace"]')],
    ['chip Café off (all off)', click('.chip[data-f="cafe"]')], ['chips all back on', `${click('.chip[data-f="policy"]')};${click('.chip[data-f="terrace"]')};${click('.chip[data-f="cafe"]')}`],
    ['Show route', click('#routeBtn')], ['Hide route', click('#routeBtn')],
    ['card 3 (fly + popup)', clickNth('.card', 2)], ['popup Stamp it', click('[data-stamp]')], ['popup Remove stamp', click('[data-stamp]')],
    ['marker 1 click', click('.leaflet-marker-icon')], ['popup Stamp it (marker 1)', click('[data-stamp]')],
    ['zoom in', click('.leaflet-control-zoom-in')], ['zoom out', click('.leaflet-control-zoom-out')],
    ['? help open', click('#qBtn')], ['? help close', click('#qBtn')], ['Reset stamps', click('#resetBtn')],
  ],
  astra: [
    ['filter Policy', click('.filter[data-filter="policy"]')], ['filter Terrace', click('.filter[data-filter="terrace"]')],
    ['filter Cafe', click('.filter[data-filter="cafe"]')], ['filter All', click('.filter[data-filter="all"]')],
    ['list place 3', clickNth('.place-button', 2)], ['Mark as found', click('#stamp')], ['Found · undo', click('#stamp')],
    ['map pin 5', clickNth('.map-pin', 4)], ['Mark as found (pin 5)', click('#stamp')],
    ['fit button', click('#fit')], ['zoom in', click('.leaflet-control-zoom-in')], ['zoom out', click('.leaflet-control-zoom-out')],
    ['Reset stamps', click('#reset')],
  ],
  opus_notes: [
    ['marker click', click('.leaflet-marker-icon')],
    ['I run this space', click('[data-owner]')],
    ['Save empty (expect error)', click('#dlgSave')],
    ['fill owner note', '(() => { const f=document.getElementById(\'dlgForm\'); const d={offer:["talk_policy","talk_space"], evidence:"Quiet calls are fine at the desks; long calls on the patio.", url:"https://example.com/rules", name:"Test Owner", role:"Manager"}; for (const [k,v] of Object.entries(d)) { const els=[...f.querySelectorAll(\'[name="\'+k+\'"]\')]; if (els[0] && els[0].type===\'checkbox\') els.forEach(e=>e.checked=[].concat(v).includes(e.value)); else if (els[0]) els[0].value=v; } return \'filled\'; })()'],
    ['Save owner note', click('#dlgSave')],
    ['Fix a fact', click('[data-fix]')],
    ['fill fix without link', '(() => { const f=document.getElementById(\'dlgForm\'); const d={claim:"terrace", value:"no", evidence:"Terrace closed for works", url:""}; for (const [k,v] of Object.entries(d)) { const els=[...f.querySelectorAll(\'[name="\'+k+\'"]\')]; if (els[0] && els[0].type===\'checkbox\') els.forEach(e=>e.checked=[].concat(v).includes(e.value)); else if (els[0]) els[0].value=v; } return \'filled\'; })()'],
    ['Save fix (expect error)', click('#dlgSave')],
    ['add link and save', '(() => { const f=document.getElementById(\'dlgForm\'); const d={url:"https://example.com/news"}; for (const [k,v] of Object.entries(d)) { const els=[...f.querySelectorAll(\'[name="\'+k+\'"]\')]; if (els[0] && els[0].type===\'checkbox\') els.forEach(e=>e.checked=[].concat(v).includes(e.value)); else if (els[0]) els[0].value=v; } return \'filled\'; })()'+';'+click('#dlgSave')],
    ['+ Add a place', click('#addBtn')],
    ['Cancel picking', click('#pickCancel')],
    ['+ Add a place again', click('#addBtn')],
    ['tap the map', "(() => { const c=document.querySelector('.leaflet-container').getBoundingClientRect(); const x=c.left+c.width*0.3, y=c.top+c.height*0.7; const t=document.elementFromPoint(x,y); ['mousedown','mouseup','click'].forEach(k=>t.dispatchEvent(new MouseEvent(k,{clientX:x,clientY:y,bubbles:true,button:0}))); return 'tapped '+t.className.slice(0,30); })()"],
    ['fill new place', '(() => { const f=document.getElementById(\'dlgForm\'); const d={name:"Test Talk Café", address:"Calle Prueba 1", reasons:["cafe","terrace"], evidence:"Cafetería propia y terraza", url:"https://example.com/place"}; for (const [k,v] of Object.entries(d)) { const els=[...f.querySelectorAll(\'[name="\'+k+\'"]\')]; if (els[0] && els[0].type===\'checkbox\') els.forEach(e=>e.checked=[].concat(v).includes(e.value)); else if (els[0]) els[0].value=v; } return \'filled\'; })()'],
    ['Save new place', click('#dlgSave')],
    ['suggested card click', click('[data-sugg]')],
    ['Your notes', click('#notesBtn')],
    ['Copy', click('#copyBtn')],
    ['Download file', click('#dlBtn')],
    ['export has 3 notes', "document.getElementById('exportBox').value"],
    ['Delete first note', click('[data-del]')],
    ['Done', click('#dlgSave')],
    ['reload (notes kept?)', "(location.reload(), 'reloaded')"],
  ],
  gemini: [
    ['filter Policy', click('.filter-btn[data-filter="policy"]')], ['filter Terrace', click('.filter-btn[data-filter="terrace"]')],
    ['filter Café', click('.filter-btn[data-filter="cafe"]')], ['filter All', click('.filter-btn[data-filter="all"]')],
    ['Show Trail', click('[data-action="toggle-trail"]')], ['Hide Trail', click('[data-action="toggle-trail"]')],
    ['Field Log (phone)', click('[data-action="open-log"]')],
    ['card select 3', clickNth('.card-select-btn', 2)], ['Press Seal (card 1)', clickNth('.seal-btn', 0)], ['Sealed undo (card 1)', clickNth('.seal-btn', 0)],
    ['Back to Chart (phone)', click('[data-action="close-log"]')],
    ['marker click', click('.leaflet-marker-icon')], ['popup Press Seal', click('.leaflet-popup [data-action="toggle-seal"]')],
    ['zoom in', click('.leaflet-control-zoom-in')], ['zoom out', click('.leaflet-control-zoom-out')],
    ['Reset', click('[data-action="reset-hunt"]')],
  ],
};

ws = new WebSocket(await connect());
await new Promise(r => ws.onopen = r);
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); }
  if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails?.exception?.description?.slice(0, 160)); };
await send('Runtime.enable'); await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: W < 640 ? 2 : 1, mobile: W < 640 });
await send('Page.navigate', { url: `${base}/${variant.split('_')[0]}.html` });
await sleep(4500);
await ev('localStorage.clear()'); await send('Page.reload'); await sleep(4500);
const log = [{ step: 'load', result: '', state: await ev(STATE) }];
let n = 0;
for (const [name, js] of STEPS[variant]) {
  const result = await ev(js); await sleep(name.startsWith('reload') ? 4500 : 1300);
  const state = await ev(STATE);
  log.push({ step: name, result, state });
  if (shots) { mkdirSync(shots, { recursive: true });
    const s = await send('Page.captureScreenshot', { format: 'png' }); writeFileSync(join(shots, `${variant}_${W}_${String(++n).padStart(2, '0')}.png`), Buffer.from(s.result.data, 'base64')); }
}
log.push({ step: 'page errors', result: errors.length ? errors : 'none' });
writeFileSync(out, JSON.stringify(log, null, 1));
for (const l of log) console.log(l.step.padEnd(28), '|', typeof l.result === 'string' ? (l.result.startsWith('{') ? 'export: ' + JSON.parse(l.result).notes.length + ' notes' : l.result.slice(0, 40)) : JSON.stringify(l.result), '|', l.state ? `markers=${l.state.markers} lines=${l.state.lines} prog="${l.state.progress}" ${l.state.hint} pressed=${JSON.stringify(l.state.pressed)} popup="${l.state.popup.slice(0,50)}" dlg="${l.state.dlg}" err="${l.state.err}" ${l.state.notes} q=${l.state.qmarks} pick=${l.state.picking} sugg=${l.state.suggCards} noted=${l.state.noteCards} ls=${l.state.ls.length} z=${l.state.tz} url=${l.state.url}` : '');
kill(); process.exit(0);
