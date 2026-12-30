// 그래픽 장치가 끊겼다 돌아와도 책상, 지도, 판, 건물이 그대로인지 본다.
//   node scripts/gpu-loss-check.mjs http://localhost:4173/dongne/ seoul,gangneung
// 2026-12-30 교실 태블릿에서 화면이 깜박인 뒤 책상과 지도가 까맣게 남은 일을 되풀이하지 않기 위한 검사다.
// 크롬의 그래픽 프로세스를 일부러 끝낸다. 판 전체, 다가간 화면, 건물을 올리는 중을 태블릿 그리기와 보통 그리기에서 본다.
import { writeFileSync } from 'node:fs';
import { chromium } from 'playwright';
import { openAllCities } from './city-packs.mjs';

const url = process.argv[2] ?? 'http://localhost:4173/dongne/';
const packs = (process.argv[3] ?? 'seoul').split(',');
// 거듭 끊으면 크롬이 그래픽 장치를 아예 포기한다. 그래서 볼 때마다 새로 띄운다
const launch = () => chromium.launch({
  executablePath: process.env.CHROMIUM || undefined,
  env: { ...process.env, CHROMIUM_FULL_AS_SHIPPED: '1' },
  args: ['--headless=new', '--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--enable-accelerated-2d-canvas',
    '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-process-crash-limit'],
});
// 두 화면이 얼마나 다른가: 밝기가 40 넘게 달라진 화소의 비율. 그림 비교는 빈 페이지에서 한다
const judge = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined });
const bench = await judge.newPage();
const differ = (a, b) => bench.evaluate(async ([a, b]) => {
  const read = async data => {
    const image = new Image();
    image.src = 'data:image/png;base64,' + data;
    await image.decode();
    const canvas = Object.assign(document.createElement('canvas'), { width: image.width, height: image.height });
    const pen = canvas.getContext('2d', { willReadFrequently: true });
    pen.drawImage(image, 0, 0);
    return pen.getImageData(0, 0, canvas.width, canvas.height).data;
  };
  const [x, y] = [await read(a), await read(b)];
  let far = 0;
  for (let i = 0; i < x.length; i += 4) if (Math.abs(x[i] - y[i]) + Math.abs(x[i + 1] - y[i + 1]) + Math.abs(x[i + 2] - y[i + 2]) > 120) far += 1;
  return far / (x.length / 4);
}, [a.toString('base64'), b.toString('base64')]);

let failed = 0;
for (const pack of packs) for (const render of ['tablet', 'dom']) {
  const browser = await launch();
  const device = await browser.newBrowserCDPSession();
  const cut = () => device.send('Browser.crashGpuProcess').catch(() => {});
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1.5, serviceWorkers: 'block' });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.addInitScript(() => {
    window.lostCanvases = 0;
    addEventListener('contextlost', () => { window.lostCanvases += 1; }, true);
  });
  await openAllCities(page);
  await page.goto(`${url}?mode=direct&seed=7&render=${render}&pack=${pack}&quality=full`);
  await page.waitForSelector('#world.ready', { timeout: 60000 });
  await page.evaluate(() => { window.__dn.stop(); return document.fonts.ready; });
  await page.waitForSelector('#seasonCard', { state: 'hidden' });
  // 날리는 꽃잎, 배, 불빛은 볼 때마다 다르니 뺀다
  await page.addStyleTag({ content: '#weather,#amb,#pulse,.tile-life,.turn-arrow{display:none!important}' });
  const shot = async () => { await page.waitForTimeout(1600); return page.locator('#stage').screenshot({ animations: 'disabled' }); };
  async function check(name, before) {
    const lost = await page.evaluate(() => window.lostCanvases);
    const now = await shot(), gap = await differ(before, now);
    const heard = lost > 0;
    const ok = gap < .012 && heard;
    if (!ok) failed += 1;
    if (!ok && process.env.SHOTS) { writeFileSync(`${process.env.SHOTS}-${pack}-${render}-전.png`, before); writeFileSync(`${process.env.SHOTS}-${pack}-${render}-후.png`, now); }
    console.log(`${ok ? '통과' : '실패'} ${pack} ${render} ${name}: 달라진 화소 ${(gap * 100).toFixed(2)}%${heard ? '' : ' (끊긴 신호가 오지 않음)'}`);
  }
  await page.evaluate(() => window.__dn.ownAll(2, 3));
  let before = await shot();
  await cut(); await page.waitForTimeout(2600); await check('판 전체', before);
  await page.evaluate(() => window.__dn.season(2));
  before = await shot();
  await cut(); await page.waitForTimeout(2600);
  await page.evaluate(() => window.__dn.season(0)); await page.evaluate(() => window.__dn.season(2)); // 되살린 뒤 다시 칠해도 비지 않는다
  await check('되살린 뒤 다시 칠하기', before);
  await page.evaluate(() => window.__dn.zoomTo(12, true));
  before = await shot();
  await cut(); await page.waitForTimeout(3000); await check('다가간 화면', before);
  await page.evaluate(() => window.__dn.zoomOut());
  await page.evaluate(() => { void window.__dn.runScene('gallery'); });
  await page.waitForTimeout(3300);
  await cut(); await page.waitForTimeout(2600);
  // 짓던 것이 끝나고 카메라가 멈출 때까지 기다린 뒤, 같은 화면에서 한 번 더 온전히 칠한 것과 견준다
  await page.evaluate(() => window.__dn.stop());
  await page.waitForTimeout(4500);
  await page.evaluate(() => window.__dn.zoomOut());
  await page.waitForTimeout(1500);
  before = await shot();
  await page.evaluate(() => window.__dn.season(0)); await page.evaluate(() => window.__dn.season(2));
  await check('건물을 올리는 중', before);
  if (errors.length) { failed += 1; console.log(`실패 ${pack} ${render} 오류`, errors.slice(0, 3)); }
  await browser.close();
}
await judge.close();
console.log(failed ? `실패 ${failed}` : '모두 통과');
process.exitCode = failed ? 1 : 0;
