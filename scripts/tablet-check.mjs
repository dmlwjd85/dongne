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
    for (const i of [13,8,24,35]) {
      await dn.zoomTo(i,true);
      await dn.zoomOut();
    }
    running = false;
    const frameTimes = times.slice(1).map((t,i) => t-times[i]).sort((a,b)=>a-b);
    return {
      animations, fps: 1000*frameTimes.length/(times.at(-1)-times[0]),
      p95: frameTimes[Math.floor(frameTimes.length*.95)], worst: frameTimes.at(-1),
      cached: document.querySelectorAll('.city-piece img[style*="visibility: hidden"]').length,
      caps: document.querySelectorAll('.city-caps img[hidden]').length,
      errors:dn.errors
    };
  });
  console.log(check);
  assert.equal(check.cached,27);
  assert.equal(check.caps,27);
  assert.deepEqual(check.errors,[]);
  await page.evaluate(() => { window.__dn.newGame(); window.__dn.stop(); });
  assert.equal(await page.locator('.city-caps img[hidden]').count(),0);
  assert.equal(await page.locator('.city-piece').count(),0);
  assert.deepEqual(errors,[]);
} finally {
  await browser.close();
}
