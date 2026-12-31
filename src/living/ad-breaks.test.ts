import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const mock = vi.hoisted(() => ({ removed: false }));
vi.mock('./play-store', () => ({
  adsRemoved: () => mock.removed,
  openStore: () => {},
  playBuild: true,
}));
vi.mock('./rewarded-ads', () => ({
  adsSupported: () => true,
  watchRewardedAd: async () => false,
}));

let store: Storage;
let shows: number;
let ready: boolean;

function memoryStorage(): Storage {
  const map = new Map<string, string>();
  return {
    get length() { return map.size; },
    clear: () => map.clear(),
    getItem: (k: string) => (map.has(k) ? map.get(k)! : null),
    key: (i: number) => [...map.keys()][i] ?? null,
    removeItem: (k: string) => { map.delete(k); },
    setItem: (k: string, v: string) => { map.set(k, String(v)); },
  };
}

type Listener = (event: MessageEvent<string>) => void;

async function start() {
  vi.resetModules();
  const listeners: Listener[] = [];
  const emit = (status: string) => {
    for (const listener of listeners) listener({ data: JSON.stringify({ status }) } as MessageEvent<string>);
  };
  vi.stubGlobal('window', {
    DongneAds: {
      addEventListener: (_: string, listener: Listener) => { listeners.push(listener); },
      postMessage: (message: string) => {
        const { op } = JSON.parse(message) as { op: string };
        if (op === 'interstitial-preload') emit(ready ? 'interstitial-ready' : 'interstitial-unavailable');
        if (op === 'interstitial-show') {
          shows += 1;
          emit('interstitial-closed');
        }
      },
    },
  });
  vi.stubGlobal('document', {
    getElementById: (id: string) => (id === 'win' ? { hidden: false } : null),
    querySelector: () => null,
  });
  const ads = await import('./ad-breaks');
  ads.preloadInterstitial();
  return ads;
}

const solo = { room: false, solo: true };
const key = 'dongne.ads.interstitial-count.v1';

async function finish(ads: Awaited<ReturnType<typeof start>>, ctx = solo): Promise<boolean> {
  const before = shows;
  ads.onSoloFinished(ctx);
  await vi.advanceTimersByTimeAsync(1500);
  return shows > before;
}

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date(2026, 11, 31, 17, 0, 0));
  store = memoryStorage();
  vi.stubGlobal('localStorage', store);
  mock.removed = false;
  shows = 0;
  ready = true;
});

afterEach(() => {
  vi.clearAllTimers();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe('두 판마다 전면 광고', () => {
  it('1판 없음, 2판 광고, 3판 없음, 4판 광고이며 하루 무료 3판은 유지한다', async () => {
    store.setItem('dongne-tour-v2-36', 'keep');
    const ads = await start();
    const results: boolean[] = [];
    for (let i = 0; i < 4; i++) results.push(await finish(ads));
    expect(results).toEqual([false, true, false, true]);
    expect(store.getItem(key)).toBe('4');
    expect(JSON.parse(store.getItem('dongne.ads.freq.v1')!)).toMatchObject({ finished: 4, extra: 0, breaks: 2 });
    const freq = await import('./ad-frequency');
    expect(freq.gateNeeded(freq.loadFreq(), Date.now())).toBe(true);
    expect(store.getItem('dongne-tour-v2-36')).toBe('keep');
  });

  it('수업 모드, 광고 제거, 멀티플레이, 연습 판은 광고를 띄우지 않고 세지 않는다', async () => {
    const ads = await start();
    const { setClassMode } = await import('./class-mode');
    expect(await finish(ads)).toBe(false);
    setClassMode(true);
    expect(await finish(ads)).toBe(false);
    expect(await finish(ads)).toBe(false);
    setClassMode(false);
    mock.removed = true;
    expect(await finish(ads)).toBe(false);
    expect(await finish(ads)).toBe(false);
    mock.removed = false;
    expect(await finish(ads, { room: true, solo: false })).toBe(false);
    ads.onSoloFinished({ room: false, solo: true, practice: true });
    await vi.advanceTimersByTimeAsync(1500);
    expect(shows).toBe(0);
    expect(store.getItem(key)).toBe('1');
    expect(await finish(ads)).toBe(true);
  });

  it('앱을 다시 켜도 저장된 카운터에서 이어 센다', async () => {
    let ads = await start();
    expect(await finish(ads)).toBe(false);
    ads = await start();
    expect(store.getItem(key)).toBe('1');
    expect(await finish(ads)).toBe(true);
    ads = await start();
    expect(await finish(ads)).toBe(false);
    expect(store.getItem(key)).toBe('3');
  });

  it('광고를 불러오지 못하면 기다리지 않고 넘어간다', async () => {
    ready = false;
    const ads = await start();
    expect(await finish(ads)).toBe(false);
    expect(await finish(ads)).toBe(false);
    expect(await ads.beforeNewGame(solo)).toBe(true);
    ready = true;
    expect(await finish(ads)).toBe(false);
    expect(await finish(ads)).toBe(true);
  });
});
