import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { defineConfig, type Plugin } from 'vitest/config';

// GitHub Pages(켜면): https://dmlwjd85.github.io/dongne/
// Always show Korean local time, including builds on UTC GitHub runners.
const BUILD = new Intl.DateTimeFormat('sv-SE', {
  timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
}).format(new Date()) + ' KST';

/** index.html에 심을 옛 그림 비우기 (src/fresh.js) */
const FRESH = readFileSync(new URL('./src/fresh.js', import.meta.url), 'utf8').replace(/\/\*\*[\s\S]*?\*\/\s*/, '').replace('export ', '').trim();

/** 안내원 녹음(public/voice/g)의 이름을 이어 붙인 한 줄. 이천 개가 넘어 주소를 다 적지 않고 지문 7자씩만 넣는다 */
function guideClips(): string {
  try {
    return readdirSync('public/voice/g').filter((f) => /^\w{7}\.mp3$/.test(f)).map((f) => f.slice(0, 7)).sort().join('');
  } catch {
    return '';
  }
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
      // Install only the app shell. Artwork and audio are cached as each city is used.
      const files = ['./', ...Object.keys(bundle).filter((f) => f.endsWith('.css') || (bundle[f].type === 'chunk' && bundle[f].isEntry))];
      const source = `// 빌드할 때 vite.config.ts가 만든 파일입니다. 손으로 고치지 마세요.
const VERSION = ${JSON.stringify(BUILD)};
const CACHE = 'dongne-' + VERSION;
const FILES = ${JSON.stringify(files)};
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)));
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
  if (!url.href.startsWith(self.registration.scope) || req.headers.has('Range')) return;
  if (req.mode === 'navigate') {
    if (url.pathname !== new URL('./', location.href).pathname && url.pathname !== new URL('index.html', location.href).pathname) return;
    // A 429 is a normal HTTP response. Keep the installed shell available then, too.
    e.respondWith((async () => {
      // max-age가 남아 있어도 새 화면이 나왔는지 서버에 물어본다.
      const res = await fetch(req, {cache:'no-cache'}).catch(() => fetch(req)).catch(() => null);
      if (res && res.status !== 429 && res.status < 500) return res;
      return (await caches.match('./', {cacheName:CACHE}).catch(() => null)) || res || Response.error();
    })());
    return;
  }
  e.respondWith((async () => {
    const cache = await caches.open(CACHE).catch(() => null);
    const hit = await cache?.match(req).catch(() => null);
    if (hit) return hit;
    // 그림은 새로 그려도 이름이 같다. 브라우저가 쥔 옛 그림을 보관함에 넣지 않게 바뀌었는지 확인하고 받는다.
    const res = await fetch(req, {cache:'no-cache'});
    if (cache && res.ok && res.status !== 206) {
      e.waitUntil(cache.put(req, res.clone()).catch(() => {}));
    }
    return res;
  })());
});
`;
      this.emitFile({ type: 'asset', fileName: 'sw.js', source });
    },
  };
}

export default defineConfig(({mode})=>({
  base: '/dongne/',
  define: { __BUILD__: JSON.stringify(BUILD), __AUDIO__: JSON.stringify(audioFiles()), __GUIDE__: JSON.stringify(guideClips()) },
  plugins: mode==='play' ? [{
    name:'bundled-android',
    transformIndexHtml: html=>html.replace(/<link[^>]+(?:fonts\.googleapis|fonts\.gstatic|manifest\.webmanifest)[^>]*>/g,''),
  }] : [serviceWorker(), {
    name: 'playground-start',
    transformIndexHtml: {
      order: 'post' as const,
      handler(html: string) {
        if (!html.includes('bichum-trial.js')) return html;
        return html.replace(/<script\b(?=[^>]*\btype="module")[^>]*\bsrc="([^"]+)"[^>]*><\/script>/g,
        (_, url) => '<script type="module">' + FRESH + '\nconst art = fresh(' + JSON.stringify(BUILD) + ');\nif (window.bichumReady) await window.bichumReady;\nawait art;\nawait import(' + JSON.stringify(url) + ')</script>');
      },
    },
  }],
  server: { port: 5181 },
  preview: { port: 4181 },
  test: {
    environment: 'node',
    include: ['src/**/*.test.{ts,js}'],
    testTimeout: 60000,
  },
}));
