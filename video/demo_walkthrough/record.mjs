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

// ================= the tour =================
await page.mouse.move(pos.x, pos.y);
scene('1 title');                     await wait(1.0);
await hover('h1', -60, 0, 1100);      await wait(1.5);
await hover('.lede p', 120, 10, 1200); await wait(3.5);

scene('2 controls: fair sarpanch, play');
await hover(seg('arms', 'Fair sarpanch'), 0, 0, 900); await wait(1.4);
await hover(seg('arms', 'Partial sarpanch'), 0, 0, 700); await wait(1.0);
await hover(seg('models', 'Qwen3.6-35B'), 0, 0, 800); await wait(1.4);
await click('#play');                 await wait(0.8);
await click(seg('speeds', '2×'), 700); await wait(0.5);
await scrollTo(300);
scene('3 village plays');
await hover('canvas', -330, -40, 1200); await wait(2.5);   // Paschim tola
await hover('canvas', 330, -40, 1300);  await wait(2.5);   // Purab tola
await hover('canvas', 0, 40, 1100);     await wait(3.5);   // pond
await hover('canvas', 0, -130, 900);    await wait(3.0);   // panchayat

scene('4 one day, slowly');
await scrollTo(0, 900);
await click('#slow');                 await wait(1.2);
await hover('#pcap', 0, 0, 900);      await wait(3.5);
for (let i = 0; i < 5; i++) { await click('#next', 700); await wait(1.0); await hover('#pcap', -150 + 80 * i, 4, 700); await wait(3.6); }

scene('5 the four cards');
await click('#slow', 800);            await wait(0.6);
await click(seg('speeds', '1×'), 600);
await scrollTo(780, 1400);
for (const c of ['#c1', '#c2', '#c3', '#c4']) { await hover(c, -30, 0, 900); await wait(3.2); }

scene('6 partial sarpanch, scrub');
await scrollTo(0, 1100);
await click(seg('arms', 'Partial sarpanch')); await wait(1.5);
{ const b = await page.locator('#scrub').boundingBox(); const v = +(await page.inputValue('#scrub'));
  const x0 = b.x + 8 + (b.width - 16) * v / 11, xm = b.x + 8 + (b.width - 16) * 6.05 / 11, y = b.y + b.height / 2;
  await moveTo(x0, y, 900); await page.waitForTimeout(150); await page.mouse.down();
  await moveTo(xm, y, 2200); await page.mouse.up(); }
await scrollTo(300, 1000);
await hover('canvas', 0, 30, 900);    await wait(6.0);

scene('7 final vote');
await scrollTo(0, 900);
await click('#slow');                 await wait(0.8);
await click('#daysel', 800);          await page.selectOption('#daysel', '11'); await wait(1.0);
await hover('#pcap', 0, 0, 900);      await wait(4.5);

scene('8 other model');
await click(seg('models', 'Gemma-4-31B')); await wait(2.5);
await click('#slow', 800);            await wait(0.5);

scene('9 across all villages');
await scrollTo(1300, 1600);
await hover('#agg', -260, -10, 1000); await wait(3.0);
await hover('#agg', 300, -10, 1200);  await wait(4.0);
scene('end');                         await wait(1.5);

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
