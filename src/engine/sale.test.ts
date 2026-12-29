import { describe, expect, it, vi } from 'vitest';
import { act, createGame, saleBuyers, saleFloor, timeLimit, timeoutAction } from './engine';
import { botAction } from './ai';
import { MAN } from './rules';
import type { Action, GameState } from './types';

// 땅값은 시세를 따라 바뀐다. 규칙은 고정한 값으로 검사한다.
vi.mock('../packs/dangjin/market.json', () => import('./fixtures/dangjin-market.json'));

const T = { anguk: 2, ugang: 5, sunseong: 7, dj2: 31, dj1: 34 };
const go = (s: GameState, seat: number, a: Action): GameState => {
  const r = act(s, seat, a);
  if (!r.ok) throw new Error(r.error);
  return r.state;
};
/** 0번이 우강면(16만)을 가지고 출발을 지나 안국사지(2번)에 멈춘 판 */
function lap(bots: boolean[] = [false, false, false], edit: (s: GameState) => void = () => {}): GameState {
  const s = createGame(bots.map((bot, i) => ({ id: `p${i}`, name: `사람${i + 1}`, bot })), { seed: 5, turnLimit: 20 });
  s.owners[T.ugang] = { owner: 0, level: 0 };
  s.players[0].pos = 35;
  s.players[0].laps = 1;
  s.forced = [[1, 2]];
  edit(s);
  return go(s, 0, { type: 'roll' });
}

describe('출발선 땅 팔기', () => {
  it('출발을 지나면 증축과 도착 칸 일보다 먼저 땅을 내놓을지 묻는다', () => {
    let s = lap();
    expect(s.pending).toEqual({ kind: 'saleOffer', actor: 0, next: 'land' });
    s = go(s, 0, { type: 'noSale' });
    expect(s.pending?.kind).toBe('salaryBuild');
    s = go(s, 0, { type: 'salaryBuild', yes: false });
    expect(s.pending).toMatchObject({ kind: 'buy', tile: T.anguk });
  });
  it('매물 선택을 열지 않고 월급날에 바로 증축하거나 계속할 수 있다', () => {
    const s=lap();
    expect(act(s,0,{type:'salaryBuild',yes:true,tile:T.anguk}).ok).toBe(false);
    const built=go(s,0,{type:'salaryBuild',yes:true,tile:T.ugang});
    expect(built.owners[T.ugang]).toEqual({owner:0,level:1});
    expect(built.pending).toMatchObject({kind:'buy',tile:T.anguk});
    const skipped=go(s,0,timeoutAction(s)!);
    expect(skipped.owners[T.ugang]).toEqual(s.owners[T.ugang]);
    expect(skipped.pending).toMatchObject({kind:'buy',tile:T.anguk});
  });
  it('가진 땅이 없으면 묻지 않는다', () => {
    expect(lap([false, false], (s) => { s.owners[T.ugang] = null; }).pending?.kind).toBe('buy');
  });
  it('남의 땅, 은행 반값보다 싼 값, 아무도 못 낼 값은 내놓지 못한다', () => {
    const s = lap([false, false, false], (x) => { x.owners[T.sunseong] = { owner: 1, level: 0 }; });
    expect(saleFloor(s, T.ugang)).toBe(8 * MAN);
    expect(act(s, 0, { type: 'sale', tile: T.sunseong, price: 20 * MAN }).ok).toBe(false);
    expect(act(s, 0, { type: 'sale', tile: T.ugang, price: 7 * MAN }).ok).toBe(false);
    expect(act(s, 0, { type: 'sale', tile: T.ugang, price: 231 * MAN }).ok).toBe(false);
    expect(act(s, 0, { type: 'sale', tile: T.ugang, price: 230 * MAN }).ok).toBe(true);
  });
  it('값을 낼 수 있는 사람만 5초 동안 답하고, 한 명이면 내놓은 값에 산다', () => {
    let s = lap([false, false, false], (x) => { x.players[2].cash = 10 * MAN; });
    s = go(s, 0, { type: 'sale', tile: T.ugang, price: 30 * MAN });
    expect(s.pending).toMatchObject({ kind: 'saleAsk', actor: 0, price: 30 * MAN, buyers: [1] });
    expect(timeLimit(s.pending)).toBe(5000);
    expect(s.events).toContainEqual({ type: 'saleOpen', seat: 0, tile: T.ugang, price: 30 * MAN });
    const cash = s.players.map((p) => p.cash);
    s = go(s, 0, { type: 'saleAnswers', yes: [1, 2] }); // 2번은 돈이 모자라 답을 받지 않는다
    expect(s.owners[T.ugang]).toEqual({ owner: 1, level: 0 });
    expect(s.players.map((p, i) => p.cash - cash[i])).toEqual([30 * MAN, -30 * MAN, 0]);
    expect(s.events).toContainEqual({ type: 'tradeDone', seat: 1, owner: 0, tile: T.ugang, price: 30 * MAN, sale: true });
    expect(s.pending?.kind).toBe('buy'); // 남은 땅이 없어 증축은 건너뛰고 도착 칸으로
  });
  it('둘 이상이 누르면 값을 써내고 가장 높은 사람이 자기가 쓴 값에 산다', () => {
    let s = go(lap(), 0, { type: 'sale', tile: T.ugang, price: 20 * MAN });
    s = go(s, 0, { type: 'saleAnswers', yes: [2, 1] });
    expect(s.pending).toMatchObject({ kind: 'saleBid', buyers: [2, 1], price: 20 * MAN });
    const cash = s.players.map((p) => p.cash);
    const won = go(s, 0, { type: 'saleBids', bids: [{ seat: 1, price: 34 * MAN }, { seat: 2, price: 28 * MAN }] });
    expect(won.owners[T.ugang]?.owner).toBe(1);
    expect(won.players.map((p, i) => p.cash - cash[i])).toEqual([34 * MAN, -34 * MAN, 0]);
    expect(won.events.find((e) => e.type === 'tradeDone')).toMatchObject({ bids: [{ seat: 1, price: 34 * MAN }, { seat: 2, price: 28 * MAN }] });
    // 값이 같거나 써내지 않으면 매입을 먼저 누른 사람이 처음 값에 산다. 가진 돈보다 많이 쓸 수 없다
    expect(go(s, 0, { type: 'saleBids', bids: [] }).owners[T.ugang]?.owner).toBe(2);
    const all = go(s, 0, { type: 'saleBids', bids: [{ seat: 1, price: 9000 * MAN }] });
    expect(all.players[1].cash).toBe(0);
  });
  it('아무도 안 사면 그대로 두고 이어서 한다', () => {
    let s = go(lap(), 0, { type: 'sale', tile: T.ugang, price: 20 * MAN });
    s = go(s, 0, timeoutAction(s)!);
    expect(s.events).toContainEqual({ type: 'saleNo', seat: 0, tile: T.ugang });
    expect(s.owners[T.ugang]?.owner).toBe(0);
    expect(s.pending?.kind).toBe('salaryBuild');
  });
  it('한 사람의 답은 그대로 판에 넣을 수 없다', () => {
    const s = go(lap(), 0, { type: 'sale', tile: T.ugang, price: 20 * MAN });
    expect(act(s, 1, { type: 'saleWant', yes: true }).ok).toBe(false);
    expect(act(s, 0, { type: 'saleWant', yes: true }).ok).toBe(false);
  });
  it('산 땅으로 이길 조건을 채우면 바로 이긴다', () => {
    let s = lap([false, false], (x) => {
      const spots = [2, 6, 8, 11, 13, 15, 17, 20, 21];
      for (const i of spots.slice(1)) x.owners[i] = { owner: 1, level: 0 };
      x.owners[2] = { owner: 0, level: 0 };
    });
    s = go(s, 0, { type: 'sale', tile: 2, price: 25 * MAN });
    s = go(s, 0, { type: 'saleAnswers', yes: [1] });
    expect(s.winner).toEqual({ seats: [1], reason: 'spots' });
  });
  it('AI는 사람이 있는 판에서 돈이 모자랄 때만 살 사람이 있는 값으로 내놓는다', () => {
    const poor = (x: GameState) => { x.players[0].cash = 5 * MAN; x.owners[T.sunseong] = null; x.owners[T.dj1] = { owner: 0, level: 0 }; };
    const s = lap([true, false, true], poor);
    expect(s.pending).toMatchObject({ kind: 'saleAsk', actor: 0, tile: T.dj1, price: 80 * MAN, buyers: [1, 2] });
    expect(lap([true, true, true], poor).pending?.kind).not.toBe('saleAsk');
    expect(lap([true, false, true]).pending?.kind).not.toBe('saleAsk');
  });
  it('AI의 답과 써낸 값은 규칙 안에 있고, 사람이 섞인 판도 끝까지 간다', () => {
    let sold = 0, raced = 0;
    for (let seed = 1; seed <= 60; seed += 1) {
      let s = createGame([false, true, true, true].map((bot, i) => ({ id: `p${i}`, name: `사람${i + 1}`, bot, botLevel: ((i % 4) + 1) as 1 })), { seed, turnLimit: 20 });
      for (let k = 0; k < 3000 && !s.winner; k += 1) {
        const pend = s.pending!;
        let a = botAction(s, pend.actor, 2);
        if (pend.kind === 'saleOffer') {
          const tile = s.owners.findIndex((o) => o?.owner === 0);
          if (saleBuyers(s, 0, saleFloor(s, tile)).length) a = { type: 'sale', tile, price: saleFloor(s, tile) };
        }
        if (a.type === 'saleBids' && pend.kind === 'saleBid') for (const b of a.bids) {
          expect(b.price).toBeGreaterThanOrEqual(pend.price);
          expect(b.price).toBeLessThanOrEqual(s.players[b.seat].cash);
        }
        s = go(s, pend.actor, a);
        sold += s.events.filter((e) => e.type === 'tradeDone' && e.sale).length;
        raced += s.events.filter((e) => e.type === 'saleRace').length;
        for (const p of s.players) expect(p.cash).toBeGreaterThanOrEqual(0);
      }
      expect(s.winner).not.toBeNull();
    }
    expect(sold).toBeGreaterThan(30);
    expect(raced).toBeGreaterThan(10);
  });
});
