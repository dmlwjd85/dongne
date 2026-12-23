import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
const part = process.argv[2], root = 'http://localhost:4181/dongne/', out = 'shots/';
mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const UA = 'Mozilla/5.0 (Linux; Android 16; RK3576D) AppleWebKit/537.36 Chrome/137.0.0.0 Safari/537.36';
const log = [];
async function open(query, { w = 1280, h = 800, dpr = 1.25, tablet = true, reduce = false } = {}) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: dpr, serviceWorkers: 'block',
    reducedMotion: reduce ? 'reduce' : 'no-preference', ...(tablet ? { userAgent: UA, isMobile: true, hasTouch: true } : {}) });
  page.errs = [];
  page.on('pageerror', (e) => page.errs.push(String(e)));
  page.on('response', (r) => r.status() >= 400 && page.errs.push(r.status() + ' ' + r.url()));
  await page.goto(root + '?' + query);
  await page.waitForSelector('#world.ready', { timeout: 60000 });
  await page.waitForTimeout(900);
  return page;
}
const shot = (page, name) => page.screenshot({ path: out + name + '.jpg', type: 'jpeg', quality: 78 });
async function done(page, name) {
  const info = await page.evaluate(() => ({ r: document.querySelector('#stage').dataset.renderer, e: window.__dn.errors, left: document.querySelectorAll('.popout').length }));
  log.push([name, JSON.stringify(info), page.errs.join(' | ')].join('  '));
  await page.close();
}
const packs = ['dangjin', 'chungnam', 'pyeongtaek', 'suncheon', 'seosan', 'daejeon', 'seoul', 'cheonan', 'gyeongju'];
async function boards(list, name, opt, extra = '') {
  for (const id of list) {
    const page = await open(`pack=${id}&mode=direct&seed=7&quality=full${extra}`, opt);
    await page.evaluate(() => window.__dn.stop());
    await shot(page, `${name}-${id}-start`);
    await page.evaluate(() => window.__dn.ownAll(2));
    await page.waitForTimeout(1500);
    await shot(page, `${name}-${id}-own`);
    await done(page, `${name}-${id}`);
  }
}
/** 튀어나온 순간을 찍는다: 연출을 가장 큰 때에 세운다 */
async function pop(page, seat, who, name, tile, own) {
  await page.evaluate(({ seat, tile, own }) => { window.__dn.stop(); const S = window.__dn.state(); S.players[seat].pos = window.__dn.view.pos[seat] = tile; return window.__dn.ownAll(2, own); }, { seat, tile, own: own ?? 1 });
  await page.waitForTimeout(1200);
  await page.evaluate(({ seat, who }) => { window.leap = window.__dn.leapOut(seat, who); }, { seat, who });
  await page.waitForSelector('.popfig', { timeout: 8000 });
  const box = await page.evaluate(() => { const fig = document.querySelector('.popfig'); for (const a of document.querySelectorAll('.popout *')) for (const an of a.getAnimations()) { an.pause(); an.currentTime = an.effect.getComputedTiming().duration * .5; }
    const r = fig.getBoundingClientRect(), s = document.querySelector('#stage').getBoundingClientRect(), d = document.querySelector('#side').getBoundingClientRect(); return { fig: [r.left, r.top, r.right, r.bottom].map(Math.round), stage: [s.left, s.top, s.right, s.bottom].map(Math.round), side: Math.round(d.left) }; });
  await page.waitForTimeout(400);
  await shot(page, name);
  log.push(name + ' ' + JSON.stringify(box));
  await page.evaluate(async () => { for (const a of document.querySelectorAll('.popout *')) for (const an of a.getAnimations()) an.finish(); await window.leap; });
  await page.waitForTimeout(300);
}
try {
  if (part === 'boards') await boards(['dangjin','gyeongju'], 'tab', {});
  if (part === 'modes') {
    await boards(['dangjin', 'seoul'], 'pc', { tablet: false, w: 1440, h: 900, dpr: 1 });
    await boards(['cheonan'], 'gpu', { tablet: false, w: 1440, h: 900, dpr: 1 }, '&render=gpu');
    await boards(['daejeon'], 'phone', { w: 390, h: 844, dpr: 2 });
    await boards(['dangjin'], 'wide', { w: 844, h: 390, dpr: 2 });
    for (const season of [1, 2, 3]) {
      const page = await open('pack=dangjin&mode=direct&seed=7&quality=full');
      await page.evaluate((i) => { window.__dn.stop(); window.__dn.season(i); }, season);
      await page.waitForTimeout(3500);
      await shot(page, 'season-' + season);
      await done(page, 'season-' + season);
    }
    const lite = await open('pack=dangjin&mode=direct&seed=7&quality=lite');
    await shot(lite, 'lite'); await pop(lite, 0, 'sejong', 'lite-pop', 0); await done(lite, 'lite');
  }
  if (part === 'pop') {
    const cast = ['sejong', 'sunsin', 'yeongsil', 'heojun', 'jeongho', 'kimgu', 'gwansun', 'saimdang', 'seondeok'];
    const page = await open('pack=dangjin&mode=direct&seed=7&quality=full');
    for (const [i, who] of cast.entries()) await pop(page, 0, who, 'pop-' + who, [0, 33, 5, 9, 13, 18, 22, 27, 30][i]);
    await done(page, 'pop');
    const big = await open('pack=seoul&mode=direct&seed=7&quality=full', { w: 1536, h: 960, dpr: 2.5 });
    await pop(big, 0, 'sejong', 'pop4k-sejong', 35); await pop(big, 1, 'heojun', 'pop4k-heojun', 33);
    await done(big, 'pop4k');
    const phone = await open('pack=dangjin&mode=direct&seed=7&quality=full', { w: 390, h: 844, dpr: 2 });
    await pop(phone, 0, 'sejong', 'phone-pop', 33); await done(phone, 'phone-pop');
    const still = await open('pack=dangjin&mode=direct&seed=7&quality=full', { reduce: true });
    await pop(still, 0, 'kimgu', 'still-pop', 20); await done(still, 'still-pop');
    const pc = await open('pack=pyeongtaek&mode=direct&seed=7&quality=full', { tablet: false, w: 1440, h: 900, dpr: 1 });
    await pop(pc, 0, 'gwansun', 'pc-pop', 25); await done(pc, 'pc-pop');
  }
  if (part === 'scenes') {
    for (const [pack, scene, n, every] of [['dangjin', 'ult', 14, 900], ['dangjin', 'island', 26, 800], ['seoul', 'island', 26, 800], ['chungnam', 'corners', 9, 900], ['cheonan', 'arrival', 9, 900]]) {
      const page = await open(`pack=${pack}&scene=${scene}&quality=full`, { dpr: 1 });
      for (let i = 0; i < n; i += 1) { await shot(page, `scene-${pack}-${scene}-${String(i).padStart(2, '0')}`); await page.waitForTimeout(every); }
      await done(page, `scene-${pack}-${scene}`);
    }
    for (const pack of packs) {
      const page = await open(`pack=${pack}&mode=direct&seed=7&quality=full`);
      await page.evaluate(async () => { const dn = window.__dn; dn.stop(); const S = dn.state(); S.players.forEach((p, k) => { p.pos = dn.view.pos[k] = 9; p.island = k > 1 ? 2 : 0; }); await dn.ownAll(2); await dn.zoomTo(9, true); });
      await page.waitForTimeout(500);
      await shot(page, 'pit-' + pack);
      await done(page, 'pit-' + pack);
    }
  }
} catch (e) { log.push('STOP ' + (e.stack || e)); process.exitCode = 1; } finally { console.log(log.join('\n')); await browser.close(); }
