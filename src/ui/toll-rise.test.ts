import { describe, expect, it, vi } from 'vitest';
import { act, createGame, toll } from '../engine/engine';
import type { Action, GameState, Level } from '../engine/types';
import { tollAtLevel, tollPreview, growthHtml, tollRises } from './toll-rise';
import stages from '../packs/dangjin/stages.json';

// 땅값은 시세를 따라 바뀐다. 규칙은 고정한 값으로 검사한다.
vi.mock('../packs/dangjin/market.json', () => import('../engine/fixtures/dangjin-market.json'));

const MAN = 10_000;
// 당진편 칸 번호
const T = { anguk: 2, solmoe: 6, myeoncheon: 10, godae: 12, dj1: 34 };

function game(turnLimit = 20): GameState {
  const seats = [0, 1].map((i) => ({ id: `p${i}`, name: `사람${i + 1}`, bot: false }));
  return createGame(seats, { seed: 7, turnLimit });
}
const edit = (s: GameState, fn: (s: GameState) => void) => {
  const c = structuredClone(s);
  fn(c);
  return c;
};
function go(s: GameState, seat: number, a: Action): GameState {
  const r = act(s, seat, a);
  if (!r.ok) throw new Error(r.error);
  return r.state;
}
/** 0번 사람이 자기 칸(tile, level 단계)에 다시 서서 지을지 고르는 판 */
function onMyLot(tile: number, level: Level, more: (s: GameState) => void = () => {}): GameState {
  return edit(game(), (s) => {
    s.owners[tile] = { owner: 0, level };
    s.players[0].pos = tile;
    s.players[0].laps = 1;
    s.pending = { kind: 'build', actor: 0, tile };
    more(s);
  });
}

describe('증축 통행료 알림', () => {
  it('한옥 → 아파트: 고대면(13만 원)은 통행료 8만 → 20만, 12만 원 오른다', () => {
    const prev = onMyLot(T.godae, 1);
    const next = go(prev, 0, { type: 'build', yes: true });
    const rows = tollRises(prev, next, next.events);
    expect(rows).toHaveLength(1);
    expect(rows[0]).toMatchObject({ tile: T.godae, seat: 0, name: '고대면', fromName: '한옥', toName: '아파트', before: 8 * MAN, after: 20 * MAN, diff: 12 * MAN });
    // 규칙 엔진 값과 같다
    expect(rows[0].before).toBe(toll(prev, T.godae));
    expect(rows[0].after).toBe(toll(next, T.godae));
  });

  it('단계마다 엔진 통행료 그대로: 땅 3만 → 한옥 8만 → 아파트 20만 → 신도시 39만', () => {
    const want = [3, 8, 20, 39];
    for (const lv of [0, 1, 2] as Level[]) {
      const prev = onMyLot(T.godae, lv);
      const next = go(prev, 0, { type: 'build', yes: true });
      const [r] = tollRises(prev, next, next.events);
      expect(r.before).toBe(want[lv] * MAN);
      expect(r.after).toBe(want[lv + 1] * MAN);
    }
  });

  it('같은 색을 다 가졌으면 2배가 들어간 값으로 보여 준다', () => {
    const prev = onMyLot(T.godae, 1, (s) => (s.owners[T.myeoncheon] = { owner: 0, level: 0 }));
    const next = go(prev, 0, { type: 'build', yes: true });
    const [r] = tollRises(prev, next, next.events);
    expect(r.before).toBe(16 * MAN);
    expect(r.after).toBe(39 * MAN);
    expect(r.after).toBe(toll(next, T.godae));
  });

  it('비싼 땅(당진1동 67만 원)도 땅값에 비례한다', () => {
    const prev = onMyLot(T.dj1, 0);
    const next = go(prev, 0, { type: 'build', yes: true });
    const [r] = tollRises(prev, next, next.events);
    expect(r.before).toBe(13 * MAN);
    expect(r.after).toBe(40 * MAN);
  });

  it('명소: 가진 명소 수 × 6만 원에 단계 배수 (2곳일 때 12만 → 18만)', () => {
    const prev = onMyLot(T.anguk, 0, (s) => (s.owners[T.solmoe] = { owner: 0, level: 0 }));
    const next = go(prev, 0, { type: 'build', yes: true });
    const [r] = tollRises(prev, next, next.events);
    expect(r).toMatchObject({ name: '안국사지', fromName: stages['안국사지'][0], toName: stages['안국사지'][1], before: 12 * MAN, after: 18 * MAN, diff: 6 * MAN });
  });

  it('월급날 증축도 알린다', () => {
    const prev = edit(game(), (s) => {
      s.owners[T.godae] = { owner: 0, level: 1 };
      s.players[0].laps = 1;
      s.pending = { kind: 'salaryBuild', actor: 0, tile: T.godae, cost: 7 * MAN, next: 'end' };
    });
    const next = go(prev, 0, { type: 'salaryBuild', yes: true, tile: T.godae });
    const rows = tollRises(prev, next, next.events);
    expect(rows).toHaveLength(1);
    expect(rows[0]).toMatchObject({ before: 8 * MAN, after: 20 * MAN, diff: 12 * MAN });
  });

  it('새로 산 칸(땅+한옥)은 증축이 아니라 알리지 않는다', () => {
    const prev = edit(game(), (s) => {
      s.players[0].pos = T.godae;
      s.pending = { kind: 'buy', actor: 0, tile: T.godae };
    });
    const next = go(prev, 0, { type: 'buy', option: 'house' });
    expect(next.owners[T.godae]).toEqual({ owner: 0, level: 1 });
    expect(tollRises(prev, next, next.events)).toEqual([]);
    // 지은 사건이 있어도 전에 내 칸이 아니었으면 뺀다
    expect(tollRises(prev, next, [{ type: 'build', seat: 0, tile: T.godae, level: 1 }])).toEqual([]);
  });

  it('짓지 않으면 아무것도 없다', () => {
    const prev = onMyLot(T.godae, 1);
    const next = go(prev, 0, { type: 'build', yes: false });
    expect(tollRises(prev, next, next.events)).toEqual([]);
  });

  it('같은 행동에서 막판 대축제가 시작돼도 증축으로 오른 만큼만 센다', () => {
    const prev = onMyLot(T.godae, 1);
    const built = go(prev, 0, { type: 'build', yes: true });
    // 행동이 끝난 판이 막판 대축제(통행료 1.5배)인 경우
    const next = edit(built, (s) => {
      s.turnLimit = 15;
      s.round = 15;
    });
    const [r] = tollRises(prev, next, built.events);
    expect(r.after).toBe(toll(next, T.godae));
    expect(r.before).toBe(tollAtLevel(next, T.godae, 1));
    expect(r.before).toBe(12 * MAN);
    expect(r.after).toBe(29 * MAN);
  });
});

describe('고르기 전 미리 보기 (tollPreview)', () => {
  it('미리 본 값이 실제로 지은 뒤 통행료와 같고, 판은 건드리지 않는다', () => {
    for (const lv of [0, 1, 2] as Level[]) {
      const prev = onMyLot(T.godae, lv);
      const frozen = JSON.stringify(prev);
      const p = tollPreview(prev, T.godae, (lv + 1) as Level);
      expect(JSON.stringify(prev)).toBe(frozen);
      const next = go(prev, 0, { type: 'build', yes: true });
      expect(p.before).toBe(toll(prev, T.godae));
      expect(p.after).toBe(toll(next, T.godae));
      expect(p.diff).toBe(p.after - p.before);
      expect(p.diff).toBeGreaterThan(0);
    }
  });

  it('주인 없는 칸은 0', () => {
    expect(tollAtLevel(game(), T.godae, 2)).toBe(0);
  });
});

describe('건물을 올린 순간의 띠 (growthHtml)', () => {
  const look = { title: '하준님이 아파트를 지었어요!', face: 'img/sejong-cheer.webp', color: '#c00' };
  it('칸 이름·단계·전·후·오른 만큼·한마디가 한 장에 모두 들어간다', () => {
    const prev = onMyLot(T.godae, 1);
    const next = go(prev, 0, { type: 'build', yes: true });
    const html = growthHtml({ ...look, rows: tollRises(prev, next, next.events), say: '높이 지었도다!' });
    for (const part of [look.title, '고대면', '한옥 → 아파트', '통행료', '8만 원', '20만 원', '+12만 원', '높이 지었도다!', 'role="status"']) expect(html).toContain(part);
  });

  it('땅과 한옥을 함께 사면 전 단계와 오른 만큼 없이 지금 통행료만 적는다', () => {
    const html = growthHtml({ ...look, rows: [{ tile: 1, seat: 0, name: '고대면', fromName: '', toName: '한옥', before: 0, after: 8 * MAN, diff: 8 * MAN }] });
    expect(html).toContain('8만 원');
    expect(html).not.toMatch(/→|\+8만/);
  });

  it('이름의 꺾쇠는 글자로 바꾼다', () => {
    const html = growthHtml({ ...look, title: '<b>님', rows: [{ tile: 1, seat: 0, name: '<b>동', fromName: '땅', toName: '한옥', before: MAN, after: 3 * MAN, diff: 2 * MAN }], say: '<b>말' });
    for (const part of ['&lt;b&gt;동', '&lt;b&gt;님', '&lt;b&gt;말']) expect(html).toContain(part);
    expect(html).not.toContain('<b><b>');
  });
});
