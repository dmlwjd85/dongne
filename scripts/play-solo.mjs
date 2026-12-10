// 혼자 하기(1명+AI 3명) 한 판을 끝까지 자동으로 두고 화면을 찍는다.
// 쓰는 법: npm run build && npx vite preview --port 4181 & node scripts/play-solo.mjs
import { chromium } from 'playwright';

const BASE = process.env.BASE ?? 'http://localhost:4181/dongne/';
const OUT = process.env.OUT ?? '/workspace/dongne-shots';
const sizes = [
  { name: 'pc-1920', width: 1920, height: 1080 },
  { name: 'tablet-1180x820', width: 1180, height: 820 },
  { name: 'phone-390x844', width: 390, height: 844, mobile: true },
];
const only = process.env.SIZE;

const browser = await chromium.launch();
let failed = false;
for (const size of sizes.filter((s) => !only || s.name === only)) {
  const ctx = await browser.newContext({ viewport: { width: size.width, height: size.height }, isMobile: !!size.mobile, hasTouch: !!size.mobile, deviceScaleFactor: size.mobile ? 2 : 1 });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  await page.goto(`${BASE}?fast=1`);
  await page.screenshot({ path: `${OUT}/${size.name}-1-home.png` });
  await page.click('[data-act="goSolo"]');
  await page.fill('#soloName', '시하');
  await page.click('[data-act="soloGo"]');
  await page.screenshot({ path: `${OUT}/${size.name}-2-lobby.png` });
  await page.click('[data-act="start"]');
  let steps = 0, last = Date.now(), shotGame = false, shotAct = false, lastSig = '';
  const t0 = Date.now();
  while (true) {
    if (await page.locator('.result').count()) break;
    const sig = (await page.locator('.banner').textContent().catch(() => '')) + (await page.locator('.players').textContent().catch(() => ''));
    if (sig !== lastSig) { lastSig = sig; last = Date.now(); }
    if (Date.now() - last > 20000) { console.log(size.name, '멈춤!', sig.slice(0, 200)); failed = true; break; }
    if (!shotGame && steps > 25) { await page.screenshot({ path: `${OUT}/${size.name}-3-game.png` }); shotGame = true; }
    // 집 모드 좁은 화면이면 내 화면 탭으로
    const auto = page.locator('[data-auto]:visible:not([disabled])').first();
    if (await auto.count()) {
      const id = await auto.getAttribute('id');
      if (!shotAct && (await page.locator('.act.mine .card.intro').count())) { await page.screenshot({ path: `${OUT}/${size.name}-4-buy.png` }); shotAct = true; }
      try {
        if (id === 'roll') {
          const box = await auto.boundingBox();
          await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
          await page.mouse.down(); await page.waitForTimeout(150 + Math.random() * 500); await page.mouse.up();
        } else await auto.click({ timeout: 2000 });
        steps++;
      } catch { /* 다시 그려짐 */ }
    }
    await page.waitForTimeout(60);
    if (Date.now() - t0 > 600000) { console.log(size.name, '10분 초과'); failed = true; break; }
  }
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${OUT}/${size.name}-5-result.png` });
  const result = await page.locator('.result').textContent().catch(() => '');
  console.log(size.name, `내 행동 ${steps}번, ${Math.round((Date.now() - t0) / 1000)}초`, '| 결과:', (result || '').replace(/\s+/g, ' ').slice(0, 160));
  // 넘침 검사: 가로 스크롤이 생기는지
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  console.log(size.name, '가로 넘침(px):', overflow, '오류:', errors.length ? errors.slice(0, 3) : '없음');
  if (errors.length || overflow > 0) failed = true;
  await ctx.close();
}
await browser.close();
process.exit(failed ? 1 : 0);
