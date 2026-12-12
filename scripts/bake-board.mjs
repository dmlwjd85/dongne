// 화려하게 모드의 실시간 필터를 그림에 미리 입혀 둔다 (휴대폰 60프레임용, 2026-12-12)
//  - img/(판)/base-{spring,summer,autumn,winter}.webp : 계절 판 색감 (app.css 의 예전 body[data-season] img.base 필터와 같은 값)
//  - img/(판)/base-gray.webp : #grayl 흑백 층 필터(grayscale(.95) brightness(.98))를 입힌 그림 — 원본(필터 전)은 tools/art/base-gray-src-(판).webp
//  - img/bshadow.webp : 판 밑 그림자(번짐 18px)
// 실행: npm run build && npx vite preview --port 4173 & node scripts/bake-board.mjs && python3 scripts/tile-board.py
//  (tile-board.py가 계절·흑백 그림을 조각 그림 img/(판)/tiles 로 나누고 통째 그림은 지운다)
import { createRequire } from 'module';
import fs from 'fs';
const req = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = req('playwright')); } catch { ({ chromium } = createRequire('/usr/lib/')('playwright')); }

export const SEASON_FILTER = {
  spring: 'saturate(1.1) brightness(1.05) hue-rotate(-8deg)',
  summer: 'saturate(1.3) contrast(1.06) brightness(1.02)',
  autumn: 'sepia(.32) saturate(1.35) hue-rotate(-16deg)',
  winter: 'saturate(.55) brightness(1.12) contrast(.93) hue-rotate(6deg)',
};
const GRAY = 'grayscale(.95) brightness(.98)';
const ORIGIN = process.env.ORIGIN ?? 'http://localhost:4173/dongne';
const b = await chromium.launch(fs.existsSync('/opt/pw-browsers/chromium') ? { executablePath: '/opt/pw-browsers/chromium' } : {});
const p = await b.newPage();
await p.goto(`${ORIGIN}/favicon.png`);
const bake = (src, filter, size = 2048, q = 0.9) => p.evaluate(async ({ src, filter, size, q }) => {
  const im = new Image(); im.src = src; await im.decode();
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d'); g.filter = filter; g.drawImage(im, 0, 0, size, size);
  return c.toDataURL('image/webp', q).split(',')[1];
}, { src, filter, size, q });
const out = (f, b64) => { fs.writeFileSync(f, Buffer.from(b64, 'base64')); console.log(f, fs.statSync(f).size); };
const toUrl = (f) => `data:image/webp;base64,${fs.readFileSync(f).toString('base64')}`;
for (const [dir, id] of [['public/img/', 'dangjin'], ['public/img/cn/', 'cn']]) {
  const web = dir.replace('public', '');
  for (const [k, f] of Object.entries(SEASON_FILTER)) out(`${dir}base-${k}.webp`, await bake(`${ORIGIN}${web}base.webp`, f, 2048, 0.88));
  out(`${dir}base-gray.webp`, await bake(toUrl(`tools/art/base-gray-src-${id}.webp`), GRAY, 2048, 0.9));
}
// 판 밑 그림자: 512 크기로 그려 2048로 늘려 쓴다(번진 그림이라 작게 그려도 같다). 둘레 여유 1/8씩.
const sh = await p.evaluate(() => {
  const S = 512, k = S / 2560, pad = 256; // 2560 = 2048 + 여유 256×2
  const c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d'); g.filter = `blur(${18 * k}px)`; g.fillStyle = 'rgb(38 18 6 / .62)';
  const pts = [[504, 138], [1946, 412], [1690, 1900], [86, 1547]];
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo : g.moveTo).call(g, (x + pad) * k, (y + pad) * k)); g.fill();
  return c.toDataURL('image/webp', 0.9).split(',')[1];
});
out('public/img/bshadow.webp', sh);
await b.close();
