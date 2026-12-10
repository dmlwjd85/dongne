import { chromium } from 'playwright';
const b = await chromium.launch();
const OUT = '/tmp/fxchk';
import fs from 'fs'; fs.mkdirSync(OUT, { recursive: true });
for (const [name,w,h,mob] of [['tablet',1024,768,true],['phone',390,844,true],['pc',1440,900,false]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, isMobile: mob, hasTouch: mob, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  await page.goto('http://localhost:4181/dongne/?fast=1');
  await page.click('[data-act="goSolo"]'); await page.fill('#soloName','시하'); await page.click('[data-act="botsPick"][data-n="1"]'); await page.click('[data-act="soloGo"]'); await page.click('[data-act="start"]');
  await page.waitForSelector('.board');
  const t0 = Date.now(); let n = 0; const seen = new Set();
  while (Date.now() - t0 < 150000 && n < 6) {
    const buy = page.locator('[data-act="buy"]:visible:not([disabled])').first();
    if (await buy.count()) {
      const opt = await buy.getAttribute('data-opt');
      // 산 순간의 사건만 보고 싶다: 누르기
      await buy.click({ timeout: 2000 }).catch(() => {});
      await page.waitForTimeout(900);
      if (await page.locator('.fx-dock').count()) {
        const r = await page.evaluate(() => {
          const q = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]; };
          return { card: q('.fx-card'), bubble: q('.fx-bubble'), owner: document.querySelector('.fx-owner')?.textContent.trim(), banner: document.querySelector('.fx-banner')?.textContent.trim(), stamp: q('.fx-stamp') };
        });
        console.log(name, '구매 연출', JSON.stringify(r));
        await page.screenshot({ path: `${OUT}/${name}-buy-${n}.png` }); n++;
      }
      continue;
    }
    const auto = page.locator('[data-auto]:visible:not([disabled])').first();
    if (await auto.count()) {
      const id = await auto.getAttribute('id');
      try {
        if (id === 'roll') { const box = await auto.boundingBox(); await page.mouse.move(box.x + box.width/2, box.y + box.height/2); await page.mouse.down(); await page.waitForTimeout(200); await page.mouse.up(); }
        else await auto.click({ timeout: 2000 });
      } catch {}
    }
    if (await page.locator('.result').count()) break;
    await page.waitForTimeout(80);
  }
  await ctx.close();
}
await b.close();
