// 도착 확대·소개 카드·구매 연출 화면을 휴대폰·태블릿 크기로 찍는다.
// 쓰는 법: npm run build && npx vite preview --port 4181 & node scripts/fx-shots.mjs
import { chromium } from 'playwright';

const BASE = process.env.BASE ?? 'http://localhost:4181/dongne/';
const OUT = process.env.OUT ?? '/workspace/dongne-shots/fx';
const sizes = [
  { name: 'phone-390x844', width: 390, height: 844, mobile: true },
  { name: 'tablet-1024x768', width: 1024, height: 768, mobile: true },
];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

async function startSolo(page, url) {
  await page.goto(url);
  await page.click('[data-act="goSolo"]');
  await page.fill('#soloName', '시하');
  await page.click('[data-act="botsPick"][data-n="1"]');
  await page.click('[data-act="soloGo"]');
  await page.click('[data-act="start"]');
}

async function holdRoll(page) {
  const btn = page.locator('#roll');
  const box = await btn.boundingBox();
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(150 + Math.random() * 500);
  await page.mouse.up();
}

async function report(page, label, size) {
  const r = await page.evaluate(() => {
    const card = document.querySelector('.fx-card');
    const board = document.querySelector('.board');
    const rect = card?.getBoundingClientRect();
    return {
      card: rect ? { l: Math.round(rect.left), t: Math.round(rect.top), r: Math.round(rect.right), b: Math.round(rect.bottom) } : null,
      vw: window.innerWidth,
      vh: window.innerHeight,
      scale: board ? getComputedStyle(board).transform : null,
      scrollW: document.documentElement.scrollWidth,
    };
  });
  const inside = r.card && r.card.l >= 0 && r.card.t >= 0 && r.card.r <= r.vw && r.card.b <= r.vh;
  console.log(size.name, label, '카드', r.card, '화면', `${r.vw}x${r.vh}`, inside ? '→ 잘리지 않음' : '→ 확인 필요', '| 판 변환', r.scale, '| 가로 넘침', r.scrollW - r.vw);
}

const browser = await chromium.launch();
for (const size of sizes) {
  const ctx = await browser.newContext({ viewport: { width: size.width, height: size.height }, isMobile: size.mobile, hasTouch: size.mobile, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));

  // ---- 1) 실제 판: 내 도착 → 소개 카드 → 사기 → 구매 연출, AI 도착
  await startSolo(page, BASE);
  let gotArrive = false, gotBuy = false, gotAi = false;
  const t0 = Date.now();
  while (Date.now() - t0 < 240000 && !(gotArrive && gotBuy && gotAi)) {
    if (await page.locator('#roll:visible').count()) {
      await holdRoll(page).catch(() => {});
      await wait(300);
    }
    const who = page.locator('.fx-card .fx-who');
    if (await who.count()) {
      const text = (await who.first().textContent()) ?? '';
      if (text.startsWith('시하') && !gotArrive) {
        gotArrive = true;
        await wait(250);
        await page.screenshot({ path: `${OUT}/${size.name}-1-arrive-zooming.png` });
        await wait(700);
        await page.screenshot({ path: `${OUT}/${size.name}-2-arrive-card.png` });
        await report(page, '내 도착', size);
      } else if (!text.startsWith('시하') && !gotAi) {
        gotAi = true;
        await wait(600);
        await page.screenshot({ path: `${OUT}/${size.name}-3-ai-arrive.png` });
        await report(page, 'AI 도착', size);
      }
    }
    const buy = page.locator('[data-act="buy"][data-opt="land"]:visible');
    if (!gotBuy && gotArrive && (await buy.count())) {
      await page.screenshot({ path: `${OUT}/${size.name}-2b-choose.png` });
      await buy.first().click({ timeout: 3000 }).catch(() => {});
      gotBuy = true;
      for (const [ms, tag] of [[120, 'a'], [350, 'b'], [900, 'c']]) {
        await wait(ms === 120 ? 120 : ms === 350 ? 230 : 550);
        await page.screenshot({ path: `${OUT}/${size.name}-4-buy-${tag}.png` });
        if (tag === 'b') await report(page, '구매 연출', size);
      }
    }
    await wait(120);
  }
  console.log(size.name, '실제 판 장면:', { gotArrive, gotBuy, gotAi });

  // ---- 2) 시연(?fxdemo=1): 건물 단계별 구매 연출, 연출 줄이기
  const demo = await ctx.newPage();
  demo.on('pageerror', (e) => errors.push(String(e)));
  await startSolo(demo, `${BASE}?fxdemo=1`);
  await demo.waitForSelector('.board');
  await demo.evaluate(() => window.dongneFx(31, 4));
  await wait(220);
  await demo.screenshot({ path: `${OUT}/${size.name}-5-landmark-a.png` });
  await wait(700);
  await demo.screenshot({ path: `${OUT}/${size.name}-5-landmark-b.png` });
  await report(demo, '랜드마크', size);
  await wait(4600);
  await demo.evaluate(() => window.dongneFx(17, 2));
  await wait(500);
  await demo.screenshot({ path: `${OUT}/${size.name}-6-apartment.png` });
  await wait(3500);
  await demo.evaluate(() => window.dongneFx(1, 0, 'arrive'));
  await wait(1100);
  await demo.screenshot({ path: `${OUT}/${size.name}-7-corner-tile-arrive.png` });
  await report(demo, '가장자리 칸 도착', size);
  await wait(2500);
  await demo.click('[data-act="fxReduce"]').catch(() => {});
  await demo.evaluate(() => window.dongneFx(31, 3));
  await wait(700);
  await demo.screenshot({ path: `${OUT}/${size.name}-8-reduced.png` });
  await report(demo, '연출 줄임', size);
  console.log(size.name, '오류:', errors.length ? errors.slice(0, 3) : '없음');
  await ctx.close();
}
await browser.close();
