// 하던 기기에 새 버전이 배포된 상황을 흉내 낸다. 빌드한 dist를 옛 판과 새 판으로 바꿔 가며 내보낸다.
//   npm run build && node scripts/update-check.mjs
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, statSync } from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { chromium } from 'playwright';

const dist = path.resolve('dist'), build = /const VERSION = "([^"]+)"/.exec(readFileSync(path.join(dist, 'sw.js'), 'utf8'))[1];
const OLD = '2020-01-01 00:00 KST', SHARED = ['land-1', 'land-2', 'land-3', 'land-0', 'land--1', 'chance', 'tax', 'foundation'];
let use = 'old';
// 옛 판: 버전이 다르고, 그림을 묻지 않고 받아 두던 서비스 워커를 쓰며, 함께 쓰는 집 그림이 모두 다르다.
function read(file) {
  let b = readFileSync(file);
  if (use === 'new') return b;
  if (/\.(js|html)$/.test(file)) {
    let s = b.toString().replaceAll(build, OLD);
    if (file.endsWith('sw.js')) s = s.replaceAll(", {cache:'no-cache'}", '');
    if (file.endsWith('index.html')) s = s.replace(/const art = fresh\([^)]*\);/, 'const art = 0;');
    b = Buffer.from(s);
  }
  if (SHARED.some((n) => file.endsWith(path.join('city', n + '.webp')))) b = readFileSync(path.join(dist, 'img/city/hit.webp'));
  return b;
}
const type = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.png': 'image/png', '.json': 'application/json', '.webmanifest': 'application/json', '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg' };
const server = http.createServer((q, r) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname).replace(/^\/dongne\//, '/');
  if (p.endsWith('/')) p += 'index.html';
  const f = path.join(dist, path.normalize(p));
  if (!f.startsWith(dist) || !existsSync(f) || statSync(f).isDirectory()) return r.writeHead(404).end();
  const b = read(f), etag = '"' + createHash('md5').update(b).digest('hex') + '"', head = { etag, 'cache-control': 'max-age=600' }; // GitHub Pages와 같다
  if (q.headers['if-none-match'] === etag) return r.writeHead(304, head).end();
  r.writeHead(200, { ...head, 'content-type': type[path.extname(f)] ?? 'application/octet-stream' }).end(b);
});
await new Promise((ok) => server.listen(0, ok));
const root = `http://localhost:${server.address().port}/dongne/`;
const want = (n) => createHash('sha1').update(readFileSync(path.join(dist, 'img/city', n + '.webp'))).digest('hex');
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM });
try {
  const device = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const visit = async () => {
    const page = await device.newPage(), errors = [];
    page.on('pageerror', (e) => errors.push(e.message));
    // 주소를 달리해 화면의 max-age(10분)가 지난 때로 만든다. 그림의 max-age는 그대로 남아 있다.
    await page.goto(root + '?mode=direct&seed=7&pack=cheonan&render=tablet&quality=full&at=' + use);
    await page.waitForSelector('#world.ready');
    await page.evaluate(() => { __dn.stop(); return __dn.ownAll(1, 0); });
    const got = await page.evaluate(async (names) => Promise.all(names.map(async (n) => {
      const d = await crypto.subtle.digest('SHA-1', await (await fetch('img/city/' + n + '.webp')).arrayBuffer());
      return [...new Uint8Array(d)].map((v) => v.toString(16).padStart(2, '0')).join('');
    })), SHARED);
    const keys = await page.evaluate(() => caches.keys());
    assert.deepEqual(errors, []);
    await page.close();
    return { stale: SHARED.filter((n, i) => got[i] !== want(n)), keys };
  };
  for (let i = 0; i < 2; i++) assert.equal((await visit()).stale.length, SHARED.length, '옛 판 흉내');
  use = 'new';
  for (let i = 1; i <= 3; i++) {
    const { stale, keys } = await visit();
    assert.deepEqual(stale, [], `배포 뒤 ${i}번째 접속에 남은 옛 그림`);
    assert.deepEqual(keys, ['dongne-' + build]);
  }
  console.log('PASS 배포 뒤 첫 접속부터 새 그림');
} finally {
  await browser.close();
  server.close();
}
