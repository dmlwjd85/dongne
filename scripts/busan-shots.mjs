import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
const part = process.argv[2], root = 'http://localhost:4181/dongne/', out = 'shots/';
mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const UA = 'Mozilla/5.0 (Linux; Android 16; RK3576D) AppleWebKit/537.36 Chrome/137.0.0.0 Safari/537.36';
const log = [];
async function open(query, { w = 1280, h = 800, dpr = 1.5, tablet = true } = {}) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: dpr, serviceWorkers: 'block',
    ...(tablet ? { userAgent: UA, isMobile: true, hasTouch: true } : {}) });
  page.errs = [];
  page.on('pageerror', (e) => page.errs.push(String(e)));
  page.on('response', (r) => r.status() >= 400 && page.errs.push(r.status() + ' ' + r.url()));
  await page.goto(root + '?' + query);
  await page.waitForSelector('#world.ready', { timeout: 60000 });
  await page.waitForTimeout(1500);
  return page;
}
const shot = (page, name) => page.screenshot({ path: out + name + '.jpg', type: 'jpeg', quality: 82 });
async function done(page, name) {
  const info = await page.evaluate(() => ({ r: document.querySelector('#stage').dataset.renderer, e: window.__dn.errors }));
  log.push([name, JSON.stringify(info), page.errs.join(' | ')].join('  ')); await page.close();
}
const Q = (id, x = '') => `pack=${id}&mode=direct&seed=7&quality=full${x}`;
/** 섞어 가진 판: 칸마다 단계가 다르다 */
const mixed = (page, all) => page.evaluate(async (all) => { const dn = window.__dn; dn.stop(); DN.pack.tiles.forEach((t, i) => { if (t.price) dn.state().owners[i] = { owner: i % 4, level: all ?? [1, 3, 2, 0][(i * 5) % 4] }; }); await dn.ownAll(1, 36); }, all);
try {
  if (part === 'boards') {
    for (const id of ['busan', 'gyeongju']) {
      const p = await open(Q(id)); await p.evaluate(() => window.__dn.stop()); await p.waitForTimeout(3500); await shot(p, id + '-start');
      await mixed(p); await p.waitForTimeout(1500); await shot(p, id + '-mixed'); await done(p, id);
    }
  }
  if (part === 'levels') {
    const p = await open(Q('busan'), { dpr: 1.25 });
    for (const l of [0, 1, 2, 3]) { await mixed(p, l); await p.waitForTimeout(1200); await shot(p, 'level-' + l); }
    await done(p, 'levels');
  }
  if (part === 'zoom') {
    const p = await open(Q('busan'), { dpr: 1.25 }); await mixed(p, 3);
    for (const i of [35, 7, 13, 19, 28, 4, 5, 10, 12, 14, 22, 25, 32]) { await p.evaluate((i) => window.__dn.zoomTo(i, true), i); await p.waitForTimeout(700); await shot(p, 'zoom-' + i); await p.evaluate(() => window.__dn.zoomOut()); await p.waitForTimeout(300); }
    await done(p, 'zoom');
  }
  if (part === 'more') {
    const phone = await open(Q('busan'), { w: 844, h: 390, dpr: 2 }); await mixed(phone); await phone.waitForTimeout(1200); await shot(phone, 'phone-wide'); await done(phone, 'phone-wide');
    const tall = await open(Q('busan'), { w: 390, h: 844, dpr: 2 }); await mixed(tall); await tall.waitForTimeout(1200); await shot(tall, 'phone-tall'); await done(tall, 'phone-tall');
    const pc = await open(Q('busan'), { tablet: false, w: 1920, h: 1080, dpr: 1 }); await mixed(pc); await pc.waitForTimeout(1200); await shot(pc, 'pc'); await done(pc, 'pc');
    const pit = await open(Q('busan'), { dpr: 1.25 });
    await pit.evaluate(async () => { const dn = window.__dn; dn.stop(); const S = dn.state(); S.players.forEach((p, k) => { p.pos = dn.view.pos[k] = 9; p.island = k > 1 ? 2 : 0; }); await dn.ownAll(2); await dn.zoomTo(9, true); });
    await pit.waitForTimeout(700); await shot(pit, 'pit'); await done(pit, 'pit');
  }
  if (part === 'seasons') {
    for (const season of [0, 1, 2, 3]) {
      const p = await open(Q('busan'), { dpr: 1 }); await mixed(p);
      await p.evaluate((i) => window.__dn.season(i), season); await p.waitForTimeout(3500); await shot(p, 'season-' + season); await done(p, 'season-' + season);
    }
  }
  if (part === 'home') {
    const p = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1.25, serviceWorkers: 'block' });
    await p.addInitScript(() => { localStorage['dongne-pack'] = 'busan'; });
    await p.goto(root + '?pack=busan'); await p.waitForTimeout(3500); await p.getByText('나중에 고를게요').click().catch(() => {}); await p.waitForTimeout(1500); await shot(p, 'home');
    const g = await open('pack=busan&scene=workshop&quality=full', { dpr: 1.25 }).catch(() => null); if (g) { await g.waitForTimeout(2500); await shot(g, 'workshop'); await g.close(); }
  }
} catch (e) { log.push('STOP ' + (e.stack || e)); process.exitCode = 1; } finally { console.log(log.join('\n')); await browser.close(); }
