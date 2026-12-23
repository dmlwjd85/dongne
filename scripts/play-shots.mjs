import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
mkdirSync('shots', { recursive: true });
const seed = process.argv[2], pack = process.argv[3], fast = process.argv[4] === 'fast';
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, serviceWorkers: 'block', isMobile: true, hasTouch: true,
  userAgent: 'Mozilla/5.0 (Linux; Android 16; RK3576D) AppleWebKit/537.36 Chrome/137.0.0.0 Safari/537.36' });
const errs = []; page.on('pageerror', (e) => errs.push(String(e)));
await page.addInitScript(() => {
  window.pops = []; window.pits = 0; let was = false;
  let cur = null, last = 0;
  (function tick(now) {
    const on = !!document.querySelector('.popout');
    if (on && !cur) cur = { at: Math.round(now), cap: document.querySelector('#cap')?.textContent, frames: [] };
    else if (on) cur.frames.push(now - last);
    else if (cur) { const f = cur.frames.sort((a, b) => a - b); window.pops.push({ at: cur.at, ms: Math.round(now) - cur.at, cap: cur.cap, fps: Math.round(1000 * f.length / f.reduce((a, b) => a + b, 0)), p95: Math.round(f[Math.floor(f.length * .95)]), worst: Math.round(f.at(-1)) }); cur = null; }
    const pit = !!document.querySelector('.inpit'); if (pit && !was) window.pits += 1; was = pit;
    last = now; requestAnimationFrame(tick);
  })(0);
});
await page.goto(`http://localhost:4181/dongne/?pack=${pack}&mode=auto&seed=${seed}&quality=full${fast ? '&speed=4' : ''}`);
await page.waitForSelector('#world.ready', { timeout: 60000 });
const home = await page.evaluate(() => !document.querySelector('#home')?.hidden);
if (home) await page.evaluate(() => { document.querySelector('#home').hidden = true; window.__dn.start('auto'); });
const end = Date.now() + 7 * 60e3; let shots = 0, state;
while (Date.now() < end) {
  await page.waitForTimeout(500);
  state = await page.evaluate(() => ({ on: !!document.querySelector('.popout'), pops: window.pops.length, pits: window.pits, inpit: !!document.querySelector('.inpit'), round: window.__dn.state().round, seq: window.__dn.state().seq, done: window.__dn.finished || window.__dn.state().phase === 'over', e: window.__dn.errors.length }));
  if (state.on && shots < 4) { await page.waitForTimeout(500); await page.screenshot({ path: `shots/play-${seed}-${shots++}.jpg`, type: 'jpeg', quality: 78 }); }
  if (state.done || (!fast && state.pops >= 5)) break;
}
await page.waitForTimeout(6000);
console.log(JSON.stringify({ seed, pack, home, state, later: await page.evaluate(() => window.__dn.state().seq), pops: await page.evaluate(() => window.pops), errs, inner: await page.evaluate(() => window.__dn.errors) }, null, 1));
await browser.close();
