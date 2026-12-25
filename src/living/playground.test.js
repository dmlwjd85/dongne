import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { expect, it } from 'vitest';

const source = readFileSync('public/bichum-trial.js', 'utf8');
const key = 'dongne-wallet';

function frame(slots = {}, pack = '', session = new Map()) {
  const events = {};
  const parent = { postMessage: message => { events.last = message; } };
  const window = {};
  runInNewContext(source, {
    URL, URLSearchParams, window, parent, top: parent, crypto: { randomUUID: () => 'test' },
    location: { hostname: 'dmlwjd85.github.io', search: '?pack=' + pack },
    document: { documentElement: { style: { removeProperty() {} } }, addEventListener() {} },
    addEventListener: (name, fn) => { events[name] = fn; },
    clearTimeout, setTimeout, queueMicrotask,
    sessionStorage: { getItem: k => session.get(k), setItem: (k, v) => session.set(k, v), removeItem: k => session.delete(k) },
  });
  events.message({ source: parent, origin: 'https://bichum.net', data: {
    ...events.last, type: 'bichum:enter', guest: true, slots, keys: [key, 'dongne-pack'],
  } });
  return { events, store: window.localStorage };
}

it('마친 판에서 포인트와 구매 도시는 남기고 거주지와 온라인 방 정보는 제외한다', async () => {
  const session = new Map();
  const { events, store } = frame({}, '', session);
  const wallet = { points: 57, home: '거주지', moved: 123, free: 'seoul', open: ['seoul','dangjin'], games: ['abcd-a1','7777:6:5'] };
  store.setItem(key, JSON.stringify(wallet));
  store.setItem('dongne-pack', 'seoul');
  events['bichum:finish']({});
  await Promise.resolve();
  expect(JSON.parse(events.last.slots[key])).toEqual({ points: 57, open: ['dangjin'], games: ['abcd-a1'] });
  expect(events.last.slots['dongne-pack']).toBeUndefined();
  expect(JSON.parse(store.getItem(key))).toEqual(wallet);
  events['dongne:change-board']();
  const next = frame(events.last.slots, 'seoul', session);
  expect(JSON.parse(next.store.getItem(key)).home).toBe('거주지');
  expect(session.size).toBe(0);
  expect(JSON.parse(frame(events.last.slots).store.getItem(key)).home).toBeUndefined();
});

it('잘못된 지갑 원문을 그대로 보내지 않는다', () => {
  const { events, store } = frame();
  store.setItem(key, 'invalid');
  events.pagehide();
  expect(events.last.slots[key]).toBeUndefined();
});
