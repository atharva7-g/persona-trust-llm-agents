// Screen recording of demo6/index.html with an animated cursor (Playwright + Chrome DevTools screencast).
// Usage: node record.mjs <url> <outdir>   -> <outdir>/frames/*.jpg, frames.txt (ffmpeg concat list), scenes.json
import { chromium } from 'playwright-core';
import fs from 'node:fs';
const [url, out] = process.argv.slice(2);
fs.mkdirSync(`${out}/frames`, { recursive: true });

const CURSOR = `(() => { const init = () => {
  if (document.getElementById('fake-cursor')) return;
  const c = document.createElement('div'); c.id = 'fake-cursor';
  c.innerHTML = '<svg width="30" height="30" viewBox="0 0 24 24"><path d="M3 2l7.5 19 2.6-7.9L21 10.5z" fill="#1d1d1f" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
  Object.assign(c.style, { position: 'fixed', left: '-50px', top: '-50px', zIndex: 99999, pointerEvents: 'none',
    transform: 'translate(-3px,-2px)', filter: 'drop-shadow(0 2px 3px rgba(0,0,0,.35))', transition: 'transform .12s' });
  document.documentElement.appendChild(c);
  addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
  addEventListener('mousedown', e => {
    c.style.transform = 'translate(-3px,-2px) scale(.82)';
    const r = document.createElement('div');
    Object.assign(r.style, { position: 'fixed', left: e.clientX - 22 + 'px', top: e.clientY - 22 + 'px', width: '44px', height: '44px',
      borderRadius: '50%', border: '3px solid #e8a33d', zIndex: 99998, pointerEvents: 'none', opacity: '1',
      transition: 'transform .5s ease-out, opacity .5s ease-out', transform: 'scale(.3)' });
    document.documentElement.appendChild(r);
    requestAnimationFrame(() => requestAnimationFrame(() => { r.style.transform = 'scale(1.4)'; r.style.opacity = '0'; }));
    setTimeout(() => r.remove(), 600);
  }, true);
  addEventListener('mouseup', () => { c.style.transform = 'translate(-3px,-2px)'; }, true);
};
if (document.readyState === 'loading') addEventListener('DOMContentLoaded', init); else init();
})();`;

const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
await page.addInitScript(CURSOR);
await page.goto(url);
await page.waitForTimeout(2500);

// --- screencast ---
const cdp = await page.context().newCDPSession(page);
const frames = []; let t0 = null;
cdp.on('Page.screencastFrame', async f => {
  const ts = f.metadata.timestamp; if (t0 === null) t0 = ts;
  const name = `frames/${String(frames.length).padStart(6, '0')}.jpg`;
  fs.writeFileSync(`${out}/${name}`, Buffer.from(f.data, 'base64'));
  frames.push([name, ts - t0]);
  await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
});
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
const start = Date.now(); const now = () => (Date.now() - start) / 1000;
const scenes = []; const scene = name => { scenes.push({ t: +now().toFixed(2), name }); console.log(now().toFixed(1), name); };

// --- cursor helpers ---
let pos = { x: 1100, y: 760 };
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
async function moveTo(x, y, ms = 900) {
  const n = Math.max(8, Math.round(ms / 16)), a = { ...pos };
  for (let i = 1; i <= n; i++) { const k = ease(i / n); await page.mouse.move(a.x + (x - a.x) * k, a.y + (y - a.y) * k); await page.waitForTimeout(16); }
  pos = { x, y };
}
async function center(sel) { const b = await page.locator(sel).first().boundingBox(); return { x: b.x + b.width / 2, y: b.y + b.height / 2 }; }
async function click(sel, ms = 900) { const c = await center(sel); await moveTo(c.x, c.y, ms); await page.waitForTimeout(180);
  await page.mouse.down(); await page.waitForTimeout(90); await page.mouse.up(); }
async function hover(sel, dx = 0, dy = 0, ms = 900) { const c = await center(sel); await moveTo(c.x + dx, c.y + dy, ms); }
const wait = s => page.waitForTimeout(s * 1000);
async function scrollTo(y, ms = 1200) { await page.evaluate(([y, ms]) => new Promise(res => {
  const a = scrollY, t0 = performance.now(), e = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const f = now => { const k = Math.min(1, (now - t0) / ms); scrollTo(0, a + (y - a) * e(k)); k < 1 ? requestAnimationFrame(f) : res(); };
  requestAnimationFrame(f); }), [y, ms]); }
const seg = (id, label) => `#${id} button:text-is("${label}")`;

// ================= the tour (voice-timed; V = time in the voice-over, recording starts at V0) =================
const V0 = 18.0;
const at = async v => { const w = (v - V0) - now(); if (w > 0) await page.waitForTimeout(w * 1000); };
async function clickAt(sel, v, ms = 600) { const c = await center(sel); await at(v - ms / 1000 - 0.2); await moveTo(c.x, c.y, ms); await page.waitForTimeout(150);
  await page.mouse.down(); await page.waitForTimeout(80); await page.mouse.up(); }
async function hoverAt(sel, v, dx = 0, dy = 0, ms = 600) { await at(v - ms / 1000); await hover(sel, dx, dy, ms); }
async function ensurePlaying(v) { if ((await page.textContent('#play')).trim() !== 'Pause') await clickAt('#play', v); }
await page.mouse.move(pos.x, pos.y);
scene('demo intro');
await hoverAt('h1', 18.6, -80, 0, 800);
await hoverAt('.lede p', 20.0, 100, 0, 900);
scene('controls');
await hoverAt(seg('arms', 'Fair sarpanch'), 24.0, 0, 0, 700);
await hoverAt(seg('arms', 'Partial sarpanch'), 25.2, 0, 0, 500);
await hoverAt(seg('models', 'Qwen3.6-35B'), 26.1, 40, 0, 600);
await hoverAt(seg('arms', 'Fair sarpanch'), 28.1, 0, 0, 600);
await clickAt('#play', 29.1, 500);
await clickAt(seg('speeds', '2×'), 30.0, 450);
scene('map');
await at(30.3); await scrollTo(300, 700);
await hoverAt('canvas', 32.4, -330, -40, 700);
await hoverAt('canvas', 33.3, 330, -40, 700);
await hoverAt('canvas', 34.9, 0, 40, 700);
await hoverAt('canvas', 37.6, -150, 40, 700);
await hoverAt('canvas', 38.2, 150, -60, 500);
await hoverAt('canvas', 40.3, 0, -135, 700);
scene('one day slowly');
await at(42.0); await scrollTo(0, 600);
await page.evaluate(() => { const s = document.getElementById('scrub'); s.value = 1.2; s.dispatchEvent(new Event('input')); });
await clickAt('#slow', 43.2, 600);
await hoverAt('#pcap', 45.5, 0, 0, 600);
const phaseIdx = () => page.evaluate(() => [...document.querySelectorAll('#plist li')].findIndex(li => li.classList.contains('on')));
for (const [v, k] of [[49.0, 1], [49.9, 2], [51.2, 3], [55.2, 4], [57.0, 5]]) {
  if ((await phaseIdx()) < k) { await clickAt('#next', v, 450); let n = 0; while ((await phaseIdx()) < k && n++ < 3) { await page.waitForTimeout(120); if ((await phaseIdx()) < k) { await page.mouse.down(); await page.waitForTimeout(60); await page.mouse.up(); } } }
  await hoverAt('#pcap', v + 0.9, 0, 4, 450); }
await at(59.3); await scrollTo(300, 600);
await hoverAt('canvas', 60.6, -200, -40, 600);
scene('cards');
await at(63.0); await scrollTo(0, 400);
await clickAt('#slow', 63.7, 450);
await at(64.0); await scrollTo(780, 900);
await hoverAt('#c1', 66.6, -30, 0, 450); await hoverAt('#c2', 67.2, -30, 0, 400);
await hoverAt('#c3', 68.1, -30, 0, 400); await hoverAt('#c4', 69.2, -30, 0, 450);
scene('partial');
await at(70.6); await scrollTo(0, 700);
await clickAt(seg('arms', 'Partial sarpanch'), 71.9, 600);
await ensurePlaying(73.2);
await at(74.0); await scrollTo(300, 700);
await hoverAt('canvas', 75.2, 0, -135, 700);
await at(77.6); await scrollTo(0, 500);
{ const b = await page.locator('#scrub').boundingBox(); const v = +(await page.inputValue('#scrub'));
  const x0 = b.x + 8 + (b.width - 16) * v / 11, xm = b.x + 8 + (b.width - 16) * 6.3 / 11, y = b.y + b.height / 2;
  await moveTo(x0, y, 400); await page.mouse.down(); await moveTo(xm, y, 900); await page.mouse.up(); }
await ensurePlaying(79.4);
await at(79.6); await scrollTo(300, 500);
await hoverAt('canvas', 80.4, -200, -40, 500);
scene('final vote');
await at(80.9); await scrollTo(0, 400);
await clickAt('#slow', 81.6, 450);
await clickAt('#daysel', 82.3, 450); await page.selectOption('#daysel', '11');
await hoverAt('#pcap', 83.4, 0, 0, 500);
scene('gemma');
await clickAt(seg('models', 'Gemma-4-31B'), 88.9, 700);
await clickAt('#slow', 90.0, 500);
scene('aggregate');
await at(90.4); await scrollTo(1300, 1100);
await hoverAt('#agg', 93.2, -260, -10, 700);
await hoverAt('#agg', 97.9, 300, -10, 800);
await at(100.6);
scene('end');
await cdp.send('Page.stopScreencast');
await page.waitForTimeout(300);
// ffmpeg concat list: each frame held until the next one
const lines = [];
for (let i = 0; i < frames.length; i++) {
  const d = i + 1 < frames.length ? frames[i + 1][1] - frames[i][1] : 1 / 30;
  lines.push(`file '${frames[i][0]}'`, `duration ${d.toFixed(4)}`);
}
lines.push(`file '${frames.at(-1)[0]}'`);
fs.writeFileSync(`${out}/frames.txt`, lines.join('\n'));
fs.writeFileSync(`${out}/scenes.json`, JSON.stringify(scenes, null, 1));
console.log('frames', frames.length, 'duration', frames.at(-1)[1].toFixed(1));
await browser.close();
