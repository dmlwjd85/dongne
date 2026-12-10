import { buildCost, groupCount, hasGroup, ownedBy, packOf, sellValue, spotCount, tileOf, tileValue, timeoutAction, toll } from './engine';
import * as R from './rules';
import type { Action, GameState, Level, Owned } from './types';

/**
 * AI 보통 1단계. 사람처럼 간단한 기준으로 고른다.
 * - 돈을 조금 남겨 두고(비상금) 살 수 있으면 산다.
 * - 같은 색을 채우거나 명소를 모으는 쪽을 더 좋아한다.
 * - 흥정은 값어치에 비해 충분히 받으면 수락, 아니면 한 번 되받아 부른다.
 */

/** 남겨 둘 돈: 판 위에서 가장 비싼 남의 통행료와 30만 원 중 큰 쪽 */
function reserve(s: GameState, seat: number): number {
  let worst = 0;
  s.owners.forEach((o, i) => {
    if (o && o.owner !== seat) worst = Math.max(worst, toll(s, i));
  });
  return Math.max(30 * R.MAN, Math.min(worst, 80 * R.MAN));
}

/** 이 칸을 가지면 좋은 정도 (색 채우기·명소 모으기) */
function wantScore(s: GameState, seat: number, i: number): number {
  const t = tileOf(s, i);
  if (t.kind === 'spot') return 1 + spotCount(s, seat) * 0.4;
  if (t.kind !== 'land' || t.group === undefined) return 0;
  const tiles = packOf(s).tiles;
  const mates = tiles.map((x, k) => (x.kind === 'land' && x.group === t.group && k !== i ? k : -1)).filter((k) => k >= 0);
  const mine = mates.filter((k) => s.owners[k]?.owner === seat).length;
  const theirs = mates.filter((k) => s.owners[k] && s.owners[k]!.owner !== seat).length;
  return 1 + mine * 1.5 - theirs * 0.3;
}

function nextBuildCost(s: GameState, i: number): number {
  const o = s.owners[i] as Owned;
  return buildCost(s, i, (o.level + 1) as Level);
}

/** AI 수준: 1 쉬움(가끔 망설이고 흥정을 안 함) · 2 보통 · 3 어려움(비상금을 덜 남기고 독점·신도시를 노림) */
export type BotLevel = 1 | 2 | 3;

export function botAction(s: GameState, seat: number, level: BotLevel = 2): Action {
  const a = baseAction(s, seat, level);
  if (level !== 1) return a;
  // 쉬움: 사고 짓는 걸 가끔 망설이고, 먼저 흥정을 걸지 않는다
  if (a.type === 'buy' && a.option !== 'skip' && Math.random() < 0.3) return { type: 'buy', option: 'skip' };
  if (a.type === 'buy' && a.option === 'house' && Math.random() < 0.5) return { type: 'buy', option: 'land' };
  if (a.type === 'build' && a.yes && Math.random() < 0.4) return { type: 'build', yes: false };
  if (a.type === 'trade') return { type: 'noTrade' };
  return a;
}

function baseAction(s: GameState, seat: number, level: BotLevel): Action {
  const pend = s.pending;
  if (!pend) return { type: 'roll' };
  const me = s.players[seat];
  const cash = me.cash;
  const keep = reserve(s, seat) * (level === 3 ? 0.7 : 1);
  switch (pend.kind) {
    case 'roll':
      return { type: 'roll', gauge: Math.random() };
    case 'island':
      if (me.ticket) return { type: 'ticket' };
      if (cash - R.ISLAND_FARE >= keep * 1.5 && (s.turnLimit === 0 || s.round <= s.turnLimit - 2)) return { type: 'payIsland' };
      return { type: 'roll', gauge: 0.9 };
    case 'travel': {
      if (cash < R.TRAVEL_FEE + keep) return { type: 'roll', gauge: Math.random() };
      let best = -1;
      let bestScore = 0;
      packOf(s).tiles.forEach((t, i) => {
        if ((t.kind !== 'land' && t.kind !== 'spot') || s.owners[i]) return;
        if ((t.price ?? 0) + R.TRAVEL_FEE + keep > cash) return;
        const sc = wantScore(s, seat, i) + (t.price ?? 0) / (100 * R.MAN);
        if (sc > bestScore) {
          bestScore = sc;
          best = i;
        }
      });
      return best >= 0 ? { type: 'pick', tile: best } : { type: 'roll', gauge: Math.random() };
    }
    case 'buy': {
      const t = tileOf(s, pend.tile);
      const price = t.price ?? 0;
      const score = wantScore(s, seat, pend.tile);
      const room = cash - keep * (score >= 2 ? 0.5 : 1);
      if (t.kind === 'land' && room >= price * 1.5 + 20 * R.MAN) return { type: 'buy', option: 'house' };
      if (room >= price) return { type: 'buy', option: 'land' };
      return { type: 'buy', option: 'skip' };
    }
    case 'build': {
      const cost = nextBuildCost(s, pend.tile);
      // 어려움: 독점한 색의 땅이면 비상금을 더 줄여서라도 신도시까지 올린다
      const t = tileOf(s, pend.tile);
      const mono = level === 3 && t.kind === 'land' && t.group !== undefined && hasGroup(s, seat, t.group);
      return { type: 'build', yes: cash - cost >= keep * (mono ? 0.5 : 1) };
    }
    case 'salaryBuild':
      return { type: 'salaryBuild', yes: true };
    case 'tradeOffer': {
      const value = tileValue(s, pend.tile);
      const t = tileOf(s, pend.tile);
      const score = wantScore(s, seat, pend.tile);
      // 같은 색을 채우거나 명소 독점에 가까워질 때만 (어려움은 더 적극적으로)
      const useful = (t.kind === 'land' && score >= (level === 3 ? 2 : 2.5)) || (t.kind === 'spot' && spotCount(s, seat) >= (level === 3 ? 2 : 3));
      const offer = Math.round((value * 1.2) / 10_000) * 10_000;
      if (useful && cash - offer >= keep) return { type: 'trade', price: Math.max(offer, value) };
      return { type: 'noTrade' };
    }
    case 'tradeOwner': {
      const value = tileValue(s, pend.tile);
      const t = tileOf(s, pend.tile);
      const breaks = t.kind === 'land' && t.group !== undefined && hasGroup(s, seat, t.group);
      const nearWin = (t.kind === 'spot' && spotCount(s, seat) >= 4) || (breaks && groupCount(s, seat) >= 2);
      const want = value * (nearWin ? 3 : breaks ? 2 : 1.4);
      if (pend.price >= want) return { type: 'answer', reply: 'accept' };
      const counter = Math.round((want * 1.1) / 10_000) * 10_000;
      if (counter > pend.price) return { type: 'answer', reply: 'counter', price: counter };
      return { type: 'answer', reply: 'reject' };
    }
    case 'tradeBuyer': {
      const value = tileValue(s, pend.tile);
      const ok = pend.price <= value * 1.8 && cash - pend.price >= keep * 0.5;
      return { type: 'answer', reply: ok ? 'accept' : 'reject' };
    }
    case 'festival': {
      const mine = ownedBy(s, seat);
      if (mine.length === 0) return { type: 'festival', tile: null };
      mine.sort((a, b) => toll(s, b) - toll(s, a));
      return { type: 'festival', tile: mine[0] };
    }
    case 'pickSpot': {
      const spots = packOf(s)
        .tiles.map((t, i) => (t.kind === 'spot' ? i : -1))
        .filter((i) => i >= 0);
      const free = spots.find((i) => !s.owners[i] && cash >= 20 * R.MAN + keep);
      const mine = spots.find((i) => s.owners[i]?.owner === seat);
      const pick = free ?? mine;
      return pick !== undefined ? { type: 'pick', tile: pick } : (timeoutAction(s) as Action);
    }
    case 'raise': {
      const mine = ownedBy(s, seat);
      // 색을 채운 땅은 아끼고, 싼 것부터 판다
      const keepSet = (i: number) => {
        const t = tileOf(s, i);
        return t.kind === 'land' && t.group !== undefined && hasGroup(s, seat, t.group) ? 1 : 0;
      };
      mine.sort((a, b) => keepSet(a) - keepSet(b) || sellValue(s, a) - sellValue(s, b));
      return { type: 'sell', tile: mine[0] };
    }
  }
}
