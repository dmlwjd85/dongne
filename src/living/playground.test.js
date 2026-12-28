import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { expect, it } from 'vitest';
import { cleanWallet, setHome, freeCityFor } from './points';
import { TOWN_LIST } from './places';

const source = readFileSync('public/bichum-trial.js', 'utf8');
const key = 'dongne-wallet';

function frame(slots = {}, pack = '', nav = {}, fullscreen) {
  const events = {};
  const parent = { postMessage: message => { events.last = message; } };
  const window = {};
  runInNewContext(source, {
    URL, URLSearchParams, window, parent, top: parent, crypto: { randomUUID: () => 'test' },
    location: { hostname: 'dmlwjd85.github.io', search: '?pack=' + pack },
    document: { documentElement: { style: { removeProperty() {} } }, addEventListener() {} },
    addEventListener: (name, fn) => { events[name] = fn; },
    clearTimeout, setTimeout, queueMicrotask,
    history: { get state() { return nav.state; }, replaceState(value) { nav.state = value; } },
  });
  events.message({ source: parent, origin: 'https://bichum.net', data: {
    ...events.last, type: 'bichum:enter', guest: true, slots, keys: [key, 'dongne-pack'], fullscreen,
  } });
  return { events, store: window.localStorage, parent, port: window.DongnePlaygroundScreen };
}

it('전체화면은 같은 놀이터 창의 현재 판에서 보낸 응답만 반영한다', () => {
  expect(frame().port).toBeUndefined();
  const { events, parent, port } = frame({}, 'seoul', {}, true);
  const states = [];
  port.onmessage = ({data}) => states.push(data);
  port.postMessage('sync');
  port.postMessage('toggle');
  expect(events.last).toMatchObject({type: 'bichum:screen', op: 'toggle', channel: 'test'});
  const reply = {source: parent, origin:'https://bichum.net', data: {...events.last, fullscreen:false}};
  events.message({...reply, data: {...reply.data, channel: 'previous'}});
  events.message({...reply, source: {}});
  events.message({...reply, origin:'https://example.org'});
  expect(states).toEqual(['on']);
  events.message(reply);
  expect(states).toEqual(['on', 'off']);
  port.postMessage('start');
  expect(events.last.op).toBe('start');
  events.pagehide();
  port.postMessage('toggle');
  expect(events.last.op).toBe('start');
});

it('마친 판에서 포인트와 구매 도시는 남기고 거주지와 온라인 방 정보는 제외한다', async () => {
  const nav = {};
  const { events, store } = frame();
  const wallet = { points: 57, home: '거주지', moved: 123, free: 'seoul', open: ['seoul','dangjin'], games: ['abcd-a1','7777:6:5'] };
  store.setItem(key, JSON.stringify(wallet));
  store.setItem('dongne-pack', 'seoul');
  events['bichum:finish']({});
  await Promise.resolve();
  expect(JSON.parse(events.last.slots[key])).toEqual({ points: 57, open: ['dangjin'], games: ['abcd-a1'] });
  expect(events.last.slots['dongne-pack']).toBeUndefined();
  expect(JSON.parse(store.getItem(key))).toEqual(wallet);
  nav.state = {};
  events['dongne:change-board']({ detail: nav.state });
  const next = frame(events.last.slots, 'seoul', nav);
  expect(JSON.parse(next.store.getItem(key)).home).toBeUndefined();
  expect(JSON.parse(frame(events.last.slots).store.getItem(key)).home).toBeUndefined();
});

it('잘못된 지갑 원문을 그대로 보내지 않는다', () => {
  const { events, store } = frame();
  store.setItem(key, 'invalid');
  events.pagehide();
  expect(events.last.slots[key]).toBeUndefined();
});

it('시작 지역과 포인트 도시를 보존하고 지역 변경 시 무료 지역만 닫는다', () => {
  const { events, store } = frame()
  const wallet = { points: 57, startRegion: '태안군', home:'태안군', moved: null, free:'chungnam', open:['seoul','chungnam'], games:['abcd-a1','7777:6:5'] }
  store.setItem(key, JSON.stringify(wallet))
  store.setItem('dongne-pack','chungnam')
  store.setItem('dongne-host','7777')
  events['dongne:region-selected']()
  const slots = events.last.slots
  expect(Object.keys(slots).sort()).toEqual(['dongne-pack',key])
  expect(JSON.parse(slots[key])).toEqual({points:57,startRegion:'태안군',free:'chungnam',moved:null,open:['seoul','chungnam'],games:['abcd-a1']})
  const next = frame(slots)
  const loaded = cleanWallet(JSON.parse(next.store.getItem(key)))
  const moved = setHome(loaded, 'seoul', Date.now())
  expect(moved).toMatchObject({home:'seoul',open:['seoul'],free:null,points:57})
  next.store.setItem(key, JSON.stringify({...moved,startRegion:'seoul'}))
  next.events.pagehide()
  const again = cleanWallet(JSON.parse(next.events.last.slots[key]))
  expect(again).toEqual(moved)
  expect(setHome(again,'dangjin',Date.now())).toBeNull()
})

it('모든 시·군을 새 프로필로 복원할 때 시작 지역과 가까운 무료 판이 일치한다', () => {
  for (const {id} of TOWN_LIST) {
    const free=freeCityFor(id)
    const saved=frame({[key]: JSON.stringify({startRegion:id, free, open:[free]})})
    expect(cleanWallet(JSON.parse(saved.store.getItem(key)))).toMatchObject({home:id,free,open:[free]})
  }
})
