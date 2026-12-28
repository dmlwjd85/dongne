import { afterEach, describe, expect, it, vi } from 'vitest';
import { fresh } from './fresh.js';

/** 옛 서비스 워커가 맡고 있는 기기를 흉내 낸다. */
function device({ keys, controller = {}, next = 'installed', takesOver = true }) {
  const have = new Set(keys), wait = [];
  const worker = next && {
    state: next, on: [], posted: [],
    addEventListener(_, f) { this.on.push(f); },
    postMessage(m) {
      this.posted.push(m);
      if (takesOver) queueMicrotask(() => { this.state = 'activated'; wait.splice(0).forEach((f) => f()); });
    },
  };
  const reg = { waiting: next === 'installed' ? worker : null, installing: next === 'installing' ? worker : null, update: vi.fn(async () => {}) };
  vi.stubGlobal('navigator', { serviceWorker: controller && { controller, getRegistration: async () => reg, addEventListener: (_, f) => wait.push(f) } });
  vi.stubGlobal('caches', { keys: async () => [...have], delete: async (k) => have.delete(k) });
  return { have, worker, reg };
}
afterEach(() => vi.unstubAllGlobals());
const V = '2026-12-28 19:00 KST', OLD = 'dongne-2026-12-28 14:44 KST', MINE = 'dongne-' + V;

describe('배포 뒤 첫 접속', () => {
  it('새 서비스 워커로 바꾼 다음 옛 그림을 지운다', async () => {
    const d = device({ keys: [OLD, MINE, 'other-app'] });
    await fresh(V);
    expect(d.worker.posted).toEqual(['skipWaiting']);
    expect([...d.have]).toEqual([MINE, 'other-app']);
  });
  it('받는 중이면 다 받을 때까지 기다린다', async () => {
    const d = device({ keys: [OLD], next: 'installing' });
    const done = fresh(V);
    await new Promise((r) => setTimeout(r, 5));
    expect(d.worker.posted).toEqual([]);
    d.worker.state = 'installed';
    d.worker.on.forEach((f) => f());
    await done;
    expect(d.worker.posted).toEqual(['skipWaiting']);
    expect(d.have.size).toBe(0);
  });
  it('이미 새 버전이거나 더 새 버전이 맡고 있으면 건드리지 않는다', async () => {
    const newer = 'dongne-2026-12-29 09:00 KST';
    const d = device({ keys: [MINE, newer] });
    await fresh(V);
    expect(d.worker.posted).toEqual([]);
    expect([...d.have]).toEqual([MINE, newer]);
  });
  it('새 서비스 워커가 끝내 맡지 못해도 정한 시간 뒤에는 옛 그림을 지우고 시작한다', async () => {
    const d = device({ keys: [OLD], takesOver: false });
    await fresh(V, 20);
    expect(d.have.size).toBe(0);
  });
  it('처음 온 기기와 서비스 워커가 없는 브라우저는 바로 시작한다', async () => {
    device({ keys: [OLD], controller: null });
    await expect(fresh(V)).resolves.toBeUndefined();
    vi.stubGlobal('navigator', {});
    await expect(fresh(V)).resolves.toBeUndefined();
  });
});
