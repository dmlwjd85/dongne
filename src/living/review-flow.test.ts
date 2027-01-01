import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('./play-store', () => ({
  adsRemoved: () => false,
  openStore: () => {},
  playBuild: true,
}));
vi.mock('./rewarded-ads', () => ({
  adsSupported: () => true,
  watchRewardedAd: async () => false,
}));

type Listener = (event: MessageEvent<string>) => void;
type AttrListener = () => void;

let store: Storage;
let requests: string[];
let elements: Record<string, { hidden: boolean }>;
let observers: AttrListener[];
let dialogOpen: boolean;
let bridgeThrows: boolean;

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

const KEY = 'dongne.review.v1';
const DAY = 24 * 60 * 60 * 1000;
const solo = { room: false, solo: true };

async function start(withBridge = true) {
  vi.resetModules();
  observers = [];
  const listeners: Listener[] = [];
  vi.stubGlobal('window', {
    DongneAds: {
      addEventListener: (_: string, listener: Listener) => { listeners.push(listener); },
      postMessage: (message: string) => {
        const { op } = JSON.parse(message) as { op: string };
        const status = op === 'interstitial-show' ? 'interstitial-closed' : 'interstitial-ready';
        for (const listener of listeners) listener({ data: JSON.stringify({ status }) } as MessageEvent<string>);
      },
    },
    ...(withBridge ? { DongneReview: { postMessage: (m: string) => { if (bridgeThrows) throw new Error('bridge'); requests.push(m); } } } : {}),
  });
  vi.stubGlobal('document', {
    getElementById: (id: string) => elements[id] ?? null,
    querySelector: () => (dialogOpen ? {} : null),
  });
  vi.stubGlobal('MutationObserver', class {
    constructor(cb: AttrListener) { observers.push(cb); }
    observe() {}
  });
  const ads = await import('./ad-breaks');
  const review = await import('./review-flow');
  ads.preloadInterstitial();
  return { ads, review };
}

function notify() { for (const cb of observers) cb(); }

/** 혼자 하기 한 판을 끝내고 결과 화면을 띄운다 */
async function finishSolo(mods: Awaited<ReturnType<typeof start>>) {
  mods.ads.clearInterstitialDue();
  elements.home.hidden = true;
  elements.win.hidden = false;
  notify();
  mods.ads.onSoloFinished(solo);
  mods.review.noteReviewFinished();
  await vi.advanceTimersByTimeAsync(1500);
}

/** 온라인 방 한 판을 끝내고 결과 화면을 띄운다 */
function finishOnline(mods: Awaited<ReturnType<typeof start>>) {
  mods.ads.clearInterstitialDue();
  elements.home.hidden = true;
  elements.win.hidden = false;
  notify();
  mods.review.noteReviewFinished();
}

/** 결과 화면을 닫고 처음 화면으로 간다 */
function closeToHome() {
  elements.win.hidden = true;
  elements.home.hidden = false;
  notify();
}

/** 결과 화면을 닫고 바로 새 판을 시작한다 */
function closeToNewGame() {
  elements.win.hidden = true;
  notify();
}

const state = () => JSON.parse(store.getItem(KEY) ?? 'null');

beforeEach(() => {
  vi.useFakeTimers();
  vi.setSystemTime(new Date(2027, 0, 1, 10, 0, 0));
  store = memoryStorage();
  vi.stubGlobal('localStorage', store);
  requests = [];
  elements = { win: { hidden: true }, home: { hidden: false } };
  dialogOpen = false;
  bridgeThrows = false;
});

afterEach(() => {
  vi.clearAllTimers();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe('인앱 평점 요청', () => {
  it('1·2판 뒤에는 요청하지 않고, 3판 뒤 결과 화면이 닫히면 한 번 요청한다', async () => {
    store.setItem('dongne-tour-v2-36', 'keep');
    const mods = await start();
    await finishSolo(mods); closeToHome();
    finishOnline(mods); closeToHome();
    expect(requests).toHaveLength(0);
    expect(state()).toMatchObject({ finished: 2, requests: 0 });
    finishOnline(mods);
    expect(requests).toHaveLength(0); // 결과 화면이 열려 있는 동안은 요청하지 않는다
    closeToHome();
    expect(requests).toHaveLength(1);
    expect(JSON.parse(requests[0])).toEqual({ op: 'review-request' });
    closeToHome();
    expect(requests).toHaveLength(1);
    expect(state()).toMatchObject({ finished: 3, requests: 1, pending: false });
    expect(store.getItem('dongne-tour-v2-36')).toBe('keep');
    expect(store.getItem('dongne.ads.interstitial-count.v1')).toBe('1');
  });

  it('같은 날에는 다시 요청하지 않는다', async () => {
    const mods = await start();
    for (let i = 0; i < 3; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(1);
    for (let i = 0; i < 6; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(1);
    expect(state().requests).toBe(1);
  });

  it('30일이 지나도 추가 5판 전에는 요청하지 않고, 30일 뒤 추가 5판이면 다시 요청한다', async () => {
    let mods = await start();
    for (let i = 0; i < 3; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(1);
    vi.setSystemTime(Date.now() + 31 * DAY);
    mods = await start(); // 앱을 다시 켜도 이어진다
    for (let i = 0; i < 4; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(1);
    finishOnline(mods); closeToHome();
    expect(requests).toHaveLength(2);

    // 추가 5판을 했어도 30일이 지나지 않았으면 요청하지 않는다
    for (let i = 0; i < 5; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(2);
  });

  it('기기당 최대 3번만 요청한다', async () => {
    const mods = await start();
    for (let i = 0; i < 3; i++) { finishOnline(mods); closeToHome(); }
    for (let round = 0; round < 3; round++) {
      vi.setSystemTime(Date.now() + 31 * DAY);
      for (let i = 0; i < 5; i++) { finishOnline(mods); closeToHome(); }
    }
    expect(requests).toHaveLength(3);
    expect(state().requests).toBe(3);
  });

  it('전면 광고가 나올 차례면 요청하지 않고 그다음 판이 끝난 뒤로 미룬다', async () => {
    const mods = await start();
    finishOnline(mods); closeToHome(); // 1판
    await finishSolo(mods); closeToHome(); // 2판, 혼자 하기 1번째: 광고 없음
    expect(store.getItem('dongne.ads.interstitial-count.v1')).toBe('1');
    await finishSolo(mods); // 3판, 혼자 하기 2번째: 전면 광고 차례
    closeToHome();
    expect(requests).toHaveLength(0);
    expect(state()).toMatchObject({ finished: 3, pending: true, hold: true });
    finishOnline(mods); closeToHome(); // 4판
    expect(requests).toHaveLength(1);
  });

  it('새 판을 바로 시작해 게임 중이면 요청하지 않고, 그 판의 결과 화면이 닫힌 뒤 요청한다', async () => {
    const mods = await start();
    finishOnline(mods); closeToHome();
    finishOnline(mods); closeToHome();
    finishOnline(mods);
    closeToNewGame();
    expect(requests).toHaveLength(0);
    finishOnline(mods);
    expect(requests).toHaveLength(0);
    closeToHome();
    expect(requests).toHaveLength(1);
  });

  it('수업 모드에서는 요청하지 않는다', async () => {
    const mods = await start();
    const { setClassMode } = await import('./class-mode');
    setClassMode(true);
    for (let i = 0; i < 4; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(0);
    setClassMode(false);
    finishOnline(mods); closeToHome();
    expect(requests).toHaveLength(1);
  });

  it('리뷰 브리지가 없거나 브리지가 실패해도 예외 없이 지나가고 요청으로 세지 않거나 조용히 넘어간다', async () => {
    let mods = await start(false);
    for (let i = 0; i < 3; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(0);
    expect(store.getItem(KEY)).toBeNull();

    mods = await start(true);
    bridgeThrows = true;
    for (let i = 0; i < 3; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(0);
    expect(state()).toMatchObject({ requests: 1 }); // 호출했으면 결과와 상관없이 요청함으로 기록
  });

  it('저장소를 쓸 수 없어도 예외 없이 진행한다', async () => {
    vi.stubGlobal('localStorage', {
      getItem: () => { throw new Error('blocked'); },
      setItem: () => { throw new Error('blocked'); },
    });
    const mods = await start();
    for (let i = 0; i < 3; i++) { finishOnline(mods); closeToHome(); }
    expect(requests).toHaveLength(1);
  });
});
