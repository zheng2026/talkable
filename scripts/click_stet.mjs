// click_stet.mjs — press every control of a page by REAL input (mouse events and key presses sent through the Chrome DevTools
// Protocol at the element's on-screen centre, not element.click()) and record what the page shows after each step.
// usage: node scripts/click_stet.mjs <page-url> <width> <height> <plan.json> <out.json> [shotdir]
// plan.json: [{"say":"what this step is", "click":"css selector", "nth":0} | {"key":"Escape"} | {"type":"text", "into":"selector"}
//             | {"clickAt":[x,y]} , optional "shot":"name"]
// No packages (Node >= 22). Headless Chrome is started here and killed by its own process id and profile at the end or at the deadline.
import { spawn, execSync } from 'node:child_process';
import { writeFileSync, readFileSync, mkdtempSync, mkdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [url, w, h, planFile, out, shots] = process.argv.slice(2);
const W = +w, H = +h, port = 9600 + Math.floor(Math.random() * 300);
const plan = JSON.parse(readFileSync(planFile, 'utf8'));
const profile = mkdtempSync(join(tmpdir(), 'clickstet-'));
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--disable-gpu', '--hide-scrollbars',
  `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, `--window-size=${Math.max(W, 500)},${H}`, 'about:blank'], { stdio: 'ignore' });
const kill = () => { try { chrome.kill('SIGKILL'); } catch {} try { execSync(`pkill -9 -f -- '--user-data-dir=${profile}'`); } catch {} try { rmSync(profile, { recursive: true, force: true }); } catch {} };
setTimeout(() => { console.error('deadline hit'); kill(); process.exit(2); }, 240000);
const sleep = ms => new Promise(r => setTimeout(r, ms));

let ws, id = 0; const pending = new Map(); const errors = [];
async function connect() {
  for (let i = 0; i < 50; i++) { try { const l = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); const p = l.find(t => t.type === 'page'); if (p) return p.webSocketDebuggerUrl; } catch {} await sleep(200); }
  throw new Error('no chrome');
}
const send = (method, params = {}) => new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); return r.result?.result?.value ?? r.result?.exceptionDetails?.exception?.description; };

// what a person would see
const STATE = `(() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05 && !el.closest('[hidden]'); };
  const t = el => el ? el.innerText.replace(/\\s+/g,' ').trim().slice(0,110) : '';
  const off = [...document.querySelectorAll('[aria-pressed="false"]')].map(b => b.textContent.trim().replace(/\\s+/g,' ').slice(0,22));
  const signs = [...document.querySelectorAll('.sign')].filter(vis).length, dots = [...document.querySelectorAll('.q')].filter(vis).length;
  const pts = [...document.querySelectorAll('.pt')].filter(vis).length, ptsFaded = document.querySelectorAll('.pt.off').length;
  const lit = [...document.querySelectorAll('.sign.on, .q.on, .pt.on')].length;
  const card = document.getElementById('card'); const cardText = card && !card.hidden ? t(card) : '';
  const openLine = t(document.querySelector('.line.open'));
  const lines = [...document.querySelectorAll('.line')].filter(vis).length;
  const dlg = t(document.querySelector('dialog[open]'));
  const count = t(document.getElementById('count'));
  const notes = t(document.getElementById('notesBtn'));
  const picking = document.body.classList.contains('picking'), sugg = document.querySelectorAll('.pt.sugg').length;
  const placeNotes = [...document.querySelectorAll('.pnotes p')].filter(vis).map(p => p.innerText.slice(0,60));
  const allOpen = !!(document.querySelector('#all-places details')||{}).open, hash = location.hash;
  const vid = document.querySelector('.scene video'); const video = vid ? (vid.paused ? 'paused' : 'playing') + ' t=' + vid.currentTime.toFixed(1) : '';
  const popup = (document.querySelector('.leaflet-popup-content')||{}).innerText || '';
  const err = (document.querySelector('dialog[open] #err')||{}).textContent || '';
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const filmDom = vid ? {paused: vid.paused, t: +vid.currentTime.toFixed(2), poster: vid.getAttribute('poster'), autoplayAttr: vid.hasAttribute('autoplay')} : null;
  const quiet = [...document.querySelectorAll('.q')].filter(vis).length;
  const btns = [...document.querySelectorAll('#copyBtn, #dlBtn, #mailCopy, #sendAll')].map(b => b.textContent);
  const mailHref = [...document.querySelectorAll('.nlist li')].map(li => li.innerText.replace(/\\s+/g,' ').slice(0,50)).join(' | ');
  const mailBody = ((document.querySelector('dialog[open] #mailBox')||{}).value || '').length;
  const zoom = window.__map ? Math.round(window.__map.getZoom()*100)/100 : '-';
  // the "Out Loud" page (2026-12-14 afternoon): numbered markers, rows, the label over the selected marker
  const mk = [...document.querySelectorAll('.mk')].filter(vis).length, mkOff = document.querySelectorAll('.mk.off').length;
  const mkSel = t(document.querySelector('.mk.sel .lab')), openRow = t(document.querySelector('.row.open .rowhead'));
  const rows = [...document.querySelectorAll('#rows .row')].filter(vis).length, sy = Math.round(window.scrollY);
  return { lang: document.documentElement.lang, h1: t(document.querySelector('h1')), tagline: t(document.querySelector('.tagline')), mailHref, mailBody, zoom, mk, mkOff, mkSel, openRow, rows, scrollY: sy, off, signs, dots, pts, ptsFaded, lit, lines, count, cardText, openLine, dlg, notes, picking, sugg, placeNotes, allOpen, hash, video, btns, popup: popup.replace(/\\s+/g,' ').slice(0,140), err, reduced, filmDom, quiet };
})()`;

async function centre(sel, nth = 0) {
  return ev(`(() => { const els = [...document.querySelectorAll(${JSON.stringify(sel)})].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
    const e = els[${nth}]; if (!e) return null; e.scrollIntoView({block:'nearest'}); const r = e.getBoundingClientRect();
    return {x: r.left + r.width/2, y: r.top + r.height/2, label: (e.getAttribute('aria-label') || e.title || e.textContent || '').trim().replace(/\\s+/g,' ').slice(0,50), n: els.length}; })()`);
}
async function mouse(x, y) {
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
}
const KEYS = { Escape: { key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 }, Enter: { key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 }, Tab: { key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 } };

(async () => {
  ws = new WebSocket(await connect());
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id); }
    if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails?.exception?.description || d.params.exceptionDetails?.text); };
  await new Promise(r => ws.onopen = r);
  await send('Runtime.enable'); await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: W < 640 ? 2 : 1, mobile: W < 640 });
  if (process.env.REDUCED) await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  // ACCEPT_LANG="es-ES,es" makes the page see a Spanish-speaking browser (navigator.languages), for the language detection test
  if (process.env.ACCEPT_LANG) { const v = await send('Browser.getVersion'); await send('Emulation.setUserAgentOverride', { userAgent: v.result.userAgent, acceptLanguage: process.env.ACCEPT_LANG }); }
  await send('Page.navigate', { url }); await sleep(3500);
  if (shots) mkdirSync(shots, { recursive: true });
  const log = [{ step: 'loaded', state: await ev(STATE) }];
  for (const s of plan) {
    let did;
    if (s.click) { const c = await centre(s.click, s.nth || 0); await sleep(250);
      if (!c) did = 'NOT FOUND: ' + s.click; else { const c2 = await centre(s.click, s.nth || 0); await mouse(c2.x, c2.y); did = `mouse click at ${Math.round(c2.x)},${Math.round(c2.y)} on "${c2.label}" (${c2.n} such)`; } }
    else if (s.reload) { await send('Page.reload', { ignoreCache: false }); await sleep(2500); did = 'page reloaded'; }
    else if (s.clickAt) { await mouse(s.clickAt[0], s.clickAt[1]); did = `mouse click at ${s.clickAt}`; }
    else if (s.key) { const k = KEYS[s.key]; await send('Input.dispatchKeyEvent', { type: 'keyDown', ...k }); await send('Input.dispatchKeyEvent', { type: 'keyUp', ...k }); did = 'key ' + s.key; }
    else if (s.type) { const c = await centre(s.into); if (!c) did = 'NOT FOUND: ' + s.into; else { await mouse(c.x, c.y); await sleep(150); await send('Input.insertText', { text: s.type }); did = `typed "${s.type}" into "${c.label}"`; } }
    await sleep(s.wait || 1100);
    const state = await ev(STATE);
    if (shots && s.shot) { const r = await send('Page.captureScreenshot', { format: 'png' }); writeFileSync(join(shots, s.shot + '.png'), Buffer.from(r.result.data, 'base64')); }
    log.push({ step: s.say, did, state, ...(s.shot ? { shot: s.shot + '.png' } : {}) });
  }
  writeFileSync(out, JSON.stringify({ url, size: `${W}x${H}`, errors, log }, null, 1));
  console.log(`steps ${log.length - 1}, page errors ${errors.length}${errors.length ? ': ' + errors.join(' | ') : ''}`);
  kill(); process.exit(0);
})().catch(e => { console.error(e); kill(); process.exit(1); });
