// 판 그림 만들기: node scripts/render-board.mjs [팩 이름=dangjin]
// 개발 서버를 잠깐 띄워 board-render.html 을 찍고, public/packs/<팩>/board.webp 로 저장한다.
// 판 모양(board.ts)이나 칸 이름·값(지역팩)을 바꾸면 다시 돌려야 한다.
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { chromium } from 'playwright';

const pack = process.argv[2] ?? 'dangjin';
const PORT = 4190;
const server = spawn('npx', ['vite', '--port', String(PORT), '--strictPort'], { stdio: 'ignore' });
const url = `http://localhost:${PORT}/dongne/board-render.html?pack=${pack}`;
try {
  let ok = false;
  for (let i = 0; i < 60 && !ok; i++) {
    await new Promise((r) => setTimeout(r, 500));
    ok = await fetch(url).then((r) => r.ok, () => false);
  }
  const launch = process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {};
  const browser = await chromium.launch(launch);
  const page = await browser.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 3 });
  await page.goto(url);
  await page.evaluate(() => window.boardReady);
  await page.waitForTimeout(800);
  const png = await page.locator('.ba-stage').screenshot({ omitBackground: true });
  // 크롬 캔버스로 webp 변환 (투명 유지)
  const webp = await page.evaluate(async (b64) => {
    const img = new Image();
    img.src = 'data:image/png;base64,' + b64;
    await img.decode();
    const c = document.createElement('canvas');
    c.width = img.width;
    c.height = img.height;
    c.getContext('2d').drawImage(img, 0, 0);
    return c.toDataURL('image/webp', 0.84).split(',')[1];
  }, png.toString('base64'));
  const out = `public/packs/${pack}/board.webp`;
  writeFileSync(out, Buffer.from(webp, 'base64'));
  console.log('저장:', out, Math.round(Buffer.from(webp, 'base64').length / 1024) + 'KB');
  await browser.close();
} finally {
  server.kill();
}
