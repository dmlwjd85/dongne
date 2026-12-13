import { readdirSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';
import { defineConfig, type Plugin } from 'vitest/config';

// GitHub Pages(켜면): https://dmlwjd85.github.io/dongne/
// Always show Korean local time, including builds on UTC GitHub runners.
const BUILD = new Intl.DateTimeFormat('sv-SE', {
  timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
}).format(new Date()) + ' KST';

/** public 폴더 파일 목록 (오프라인에서도 열리게 미리 받아 둘 것) */
function publicFiles(dir = 'public'): string[] {
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? publicFiles(p) : [relative('public', p).split('\\').join('/')];
  });
}

/** 넣어 둔 음성·음악 파일 (public/voice, public/bgm). 게임은 이 목록에 있는 것만 불러서 없는 파일 404가 안 난다 */
function audioFiles(): string[] {
  return ['voice', 'bgm', 'sfx'].flatMap((d) => {
    try {
      return readdirSync(join('public', d)).filter((f) => f.endsWith('.mp3')).map((f) => `${d}/${f}`);
    } catch {
      return [];
    }
  });
}

/**
 * 서비스 워커(sw.js)를 빌드할 때마다 새 버전 번호로 만든다.
 * 버전이 바뀌면 브라우저가 새 버전을 받아 두고, 홈 화면의 업데이트 버튼으로 바꾼다.
 */
function serviceWorker(): Plugin {
  return {
    name: 'dongne-sw',
    apply: 'build',
    generateBundle(_opts, bundle) {
      const files = ['./', ...Object.keys(bundle).filter((f) => !f.endsWith('.map')), ...publicFiles().filter((f) => !/^(voice|bgm)\//.test(f) && !/base-(spring|summer|autumn|winter)(-\d\d)?\.webp$/.test(f))]; // 음성·음악·계절 판 그림(화려하게에서만 씀)은 처음 쓸 때 받아 둔다
      const source = `// 빌드할 때 vite.config.ts가 만든 파일입니다. 손으로 고치지 마세요.
const VERSION = ${JSON.stringify(BUILD)};
const CACHE = 'dongne-' + VERSION;
const FILES = ${JSON.stringify(files)};
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).catch(() => {}));
});
self.addEventListener('message', (e) => {
  if (e.data === 'skipWaiting') self.skipWaiting();
});
self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k.startsWith('dongne-') && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()),
  );
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // 파이어베이스(온라인 방)는 건드리지 않음
  if (req.mode === 'navigate') {
    // 화면(HTML)은 늘 새로 받아 보고, 인터넷이 끊기면 받아 둔 것을 씀
    e.respondWith(fetch(req).catch(() => caches.match('./')));
    return;
  }
  e.respondWith(
    caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
      return res;
    })),
  );
});
`;
      this.emitFile({ type: 'asset', fileName: 'sw.js', source });
    },
  };
}

export default defineConfig(({mode})=>({
  base: '/dongne/',
  define: { __BUILD__: JSON.stringify(BUILD), __AUDIO__: JSON.stringify(audioFiles()) },
  plugins: mode==='play' ? [{
    name:'bundled-android',
    transformIndexHtml: html=>html.replace(/<link[^>]+(?:fonts\.googleapis|fonts\.gstatic|manifest\.webmanifest)[^>]*>/g,''),
  }] : [serviceWorker()],
  server: { port: 5181 },
  preview: { port: 4181 },
  test: {
    environment: 'node',
    include: ['src/**/*.test.ts'],
    testTimeout: 60000,
  },
}));
