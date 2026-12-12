// Run after npm run build && npm run preview. This checks Chromium rendering,
// not RK3576 GPU timing. Use the same host for both sides of a comparison.
import assert from 'node:assert/strict';
import { chromium } from 'playwright';

const url = new URL(process.argv[2] || 'http://localhost:4181/dongne/');
url.search = '?pack=dangjin&mode=direct&seed=7&quality=full';
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
try {
  const page = await browser.newPage({
    viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2,
    userAgent: 'Mozilla/5.0 (Linux; Android 16; RK3576D) AppleWebKit/537.36 Chrome/137.0.0.0 Safari/537.36',
    isMobile: true, hasTouch: true, serviceWorkers: 'block',
  });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto(url.href);
  await page.waitForSelector('#world.ready');
  assert.equal(await page.getAttribute('#stage','data-renderer'), 'tablet');
  await page.evaluate(async () => {
    window.__dn.stop();
    await window.__dn.ownAll(3);
  });
  await page.waitForTimeout(1700);
  const check = await page.evaluate(async () => {
    const times = [];
    const dn = window.__dn;
    const animations = document.getAnimations().length;
    let running = true;
    function sample(now) {
      if (running) {
        times.push(now);
        requestAnimationFrame(sample);
      }
    }
    requestAnimationFrame(sample);
    const offsets = [];
    for (const i of [13,8,24,35]) {
      await dn.zoomTo(i,true);
      const matrix = new DOMMatrix(getComputedStyle(document.querySelector('#world')).transform);
      const [x,y] = dn.TILES[i].c;
      const pt = matrix.transformPoint({x,y});
      const stage = document.querySelector('#stage');
      offsets.push(Math.hypot(pt.x-stage.clientWidth/2,pt.y-stage.clientHeight/2));
      await dn.zoomOut();
    }
    running = false;
    const frameTimes = times.slice(1).map((t,i) => t-times[i]).sort((a,b)=>a-b);
    return {
      animations, fps: 1000*frameTimes.length/(times.at(-1)-times[0]),
      p95: frameTimes[Math.floor(frameTimes.length*.95)], worst: frameTimes.at(-1),
      cached: document.querySelectorAll('.city-piece img[style*="visibility: hidden"]').length,
      caps: document.querySelectorAll('.city-caps img[hidden]').length,
      maxOffset:Math.max(...offsets),
      rows:document.querySelectorAll('.raised-row').length,
      errors:dn.errors
    };
  });
  console.log(check);
  assert.ok(check.maxOffset<1, '도착 칸이 확대 화면 중앙에서 벗어남');
  assert.equal(check.rows,4);
  assert.equal(check.cached,27);
  await page.evaluate(() => {
    for (const reg of Object.values(window.REGIONS)) {
      if (!reg.img) continue;
      const [x,y,w,h] = reg.box;
      if (reg.c[0]!==x+w/2 || reg.c[1]!==y+h/2) throw Error(reg.name);
    }
    const z = selector => Number(getComputedStyle(document.querySelector(selector)).zIndex);
    if (!(z('#tfxl') < z('.raised-row') && z('#pulse') < z('.raised-row') &&
          z('#signs') < z('.raised-row') && z('#tfxl') < z('#ents'))) throw Error('판 겹침 순서');
    for (const i of [9,18]) {
      const name = document.querySelector('.cor[data-i="'+i+'"]');
      const rect = name.getBoundingClientRect();
      const corner = document.querySelector('.corner[data-tile="'+i+'"]').getBoundingClientRect();
      const stage = document.querySelector('#stage').getBoundingClientRect();
      // The two plaques are rotated. Measure their lower edge at the
      // midpoint above the lighthouse / rope, not a far bounding-box corner.
      const scale = new DOMMatrix(getComputedStyle(document.querySelector('#world')).transform).a;
      const centerBottom = rect.top + rect.height/2 + name.offsetHeight*scale/2;
      if (rect.top<stage.top || centerBottom>corner.top) throw Error(name.textContent);
    }
  });
  assert.equal(check.caps,27);
  assert.deepEqual(check.errors,[]);
  await page.evaluate(() => { window.__dn.newGame(); window.__dn.stop(); });
  assert.equal(await page.locator('.city-caps img[hidden]').count(),0);
  assert.equal(await page.locator('.city-piece,.raised-row').count(),0);
  assert.deepEqual(errors,[]);
} finally {
  await browser.close();
}
