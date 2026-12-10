import { chromium } from 'playwright';
const b = await chromium.launch();
for (const [w,h] of [[1024,768],[1440,900],[1920,1080]]) {
  const p = await (await b.newContext({ viewport: { width: w, height: h } })).newPage();
  await p.goto('http://localhost:4181/dongne/');
  await p.click('[data-act="goSolo"]'); await p.fill('#soloName','시하'); await p.click('[data-act="soloGo"]'); await p.click('[data-act="start"]');
  await p.waitForSelector('.board');
  const r = await p.evaluate(() => {
    const q = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
    return { board: q('.board'), stage: q('.board-stage'), vb: q('.view-board'), me: q('.view-me'), info: q('.info'), game: q('.game') };
  });
  console.log(w, h, JSON.stringify(r));
  await p.screenshot({ path: `/tmp/layout-${w}.png` });
}
await b.close();
