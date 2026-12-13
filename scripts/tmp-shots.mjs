// 임시: 첫 화면 팻말 배치 확인용 (PR에는 넣지 않는다)
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
mkdirSync('shots', { recursive: true });
const b = await chromium.launch();
const sizes = [[1920,945],[1920,1080],[2560,1300],[1536,730],[1366,650],[1280,720],[1024,768],[900,500],[390,844],[820,1180]];
const all = ['dangjin','chungnam','pyeongtaek','seosan','suncheon'];
for (const [w,h] of sizes) for (const pack of (w===1920&&h===945 ? all : ['dangjin','suncheon'])) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  await p.goto(`http://localhost:4181/dongne/?pack=${pack}`);
  await p.waitForSelector('#home:not([hidden]) .hpitch', { timeout: 30000 });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(1800);
  const r = await p.evaluate(() => {
    const q = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [b.left,b.top,b.right,b.bottom].map(Math.round); };
    const hide = (s) => { const e = document.querySelector(s); return e ? getComputedStyle(e).display : null; };
    return { board: q('#home .hboard'), pitch: q('#home .hpitch'), col: q('#home .hcol'), foot: q('#home .hfoot'), pp: hide('#home .hpitch .pp'), pc: hide('#home .hpitch .pc'), sh: document.querySelector('#home').scrollHeight };
  });
  console.log(w, h, pack, JSON.stringify(r));
  await p.screenshot({ path: `shots/${w}x${h}-${pack}.jpg`, type: 'jpeg', quality: 72 });
  if (w < 821) {
    await p.evaluate(() => document.querySelector('#home').scrollTo(0, 420));
    await p.waitForTimeout(300);
    await p.screenshot({ path: `shots/${w}x${h}-${pack}-scrolled.jpg`, type: 'jpeg', quality: 72 });
  }
  await ctx.close();
}
await b.close();
