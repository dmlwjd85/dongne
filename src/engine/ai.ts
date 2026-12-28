import { money, regularSalary, buyCost, houseCost, seondeokCost, yeongsilCost, travelFee, buildCost, canUlt, marchCost, emptyLots, heojunRefund, saimdangTiles, sejongCost, topLevel, groupCount, hasGroup, ownedBy, packOf, sellValue, spotCount, tileOf, tileValue, timeoutAction, toll, yeongsilTiles } from './engine';
import * as R from './rules';
import type { Action, GameState, Level, Owned } from './types';

/**
 * AI. 사람처럼 간단한 기준으로 고른다. 수준은 부린이·발품꾼·집장이·큰 손 4단계.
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
  return Math.max(money(s, 30 * R.MAN), Math.min(worst, money(s, 80 * R.MAN)));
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

/** 큰 손: 홀·짝 중 도착 칸이 더 좋은 쪽으로 힘 게이지를 맞춘다 (빈 땅·내 땅은 좋고, 남의 비싼 땅은 피한다) */
function aimGauge(s: GameState, seat: number, keep: number): number {
  const me = s.players[seat];
  const n = packOf(s).tiles.length;
  const side = [0, 0];
  for (let a = 1; a <= 6; a += 1)
    for (let b = 1; b <= 6; b += 1) {
      const i = (me.pos + a + b) % n;
      const t = tileOf(s, i);
      const o = s.owners[i];
      let v = 0;
      if (o && o.owner !== seat) v = -toll(s, i);
      else if (o) v = o.level < topLevel(s, i) ? money(s, 5 * R.MAN) : 0;
      else if ((t.kind === 'land' || t.kind === 'spot') && me.cash - (t.price ?? 0) >= keep * 0.5) v = wantScore(s, seat, i) * (t.price ?? 0) * 0.6;
      side[(a + b) % 2] += v;
    }
  return side[1] > side[0] ? 0.25 : 0.75;
}

/** 마지막 2턴인가 (필살기를 아끼지 말고 쓴다) */
function late(s: GameState): boolean {
  return s.turnLimit > 0 && s.round >= s.turnLimit - 2;
}

/** 빈 땅 하나를 가지는 값어치 (돈으로 어림) */
function lotValue(s: GameState, seat: number, i: number): number {
  return wantScore(s, seat, i) * (tileOf(s, i).price ?? 0);
}

/** 선덕여왕 첨성대: 찬스 카드 고르는 순서 (좋은 카드 먼저, 나쁜 카드는 덜 아픈 것부터) */
const CARD_RANK = [5, 4, 1, 2, 3, 8, 6, 7, 12, 10, 15, 9, 16, 11, 14, 13];
/** 이순신 명량: 통행료가 이만큼은 돼야 쓴다 */
const ULT_TOLL = 25 * R.MAN;

/** 필살기를 지금 쓸지, 쓰면 무엇을 고를지 (안 쓰면 null) */
function ultChoice(s: GameState, seat: number, keep: number, gauge: number): Action | null {
  const me = s.players[seat];
  const cash = me.cash;
  const end = late(s);
  const lots = emptyLots(s).sort((a, b) => lotValue(s, seat, b) - lotValue(s, seat, a));
  switch (me.char) {
    case 'jeongho': {
      const best = lots.find((i) => cash - (tileOf(s, i).price ?? 0) >= keep * 0.5);
      if (best !== undefined && (wantScore(s, seat, best) >= 2 || end || s.round * 2 >= s.turnLimit)) return { type: 'skill', tiles: [best] };
      return null;
    }
    case 'sejong': {
      const pick: number[] = [];
      let left = cash;
      for (const i of lots) {
        if (pick.length >= 2) break;
        if (left - sejongCost(s, i) >= keep * 0.5) {
          pick.push(i);
          left -= sejongCost(s, i);
        }
      }
      return pick.length >= 2 || (end && pick.length) ? { type: 'skill', tiles: pick } : null;
    }
    case 'yeongsil': {
      const mine = yeongsilTiles(s, seat).sort((a, b) => buildCost(s, b, nextLevel(s, b)) - buildCost(s, a, nextLevel(s, a)));
      const pick: number[] = [];
      let left = cash;
      for (const i of mine) {
        const cost = yeongsilCost(s, i);
        if (cost > left) continue;
        pick.push(i);
        left -= cost;
        if (pick.length === 2) break;
      }
      return pick.length >= 2 || (end && pick.length) ? { type: 'skill', tiles: pick } : null;
    }
    case 'saimdang': {
      const ok = saimdangTiles(s, seat);
      const own = ok.filter((i) => s.owners[i]);
      if (own.length) return { type: 'skill', tiles: [own[0]] };
      const free = ok.find((i) => cash - (tileOf(s, i).price ?? 0) >= keep);
      return free !== undefined ? { type: 'skill', tiles: [free] } : null;
    }
    case 'kimgu':
      return cash < keep * 2 || end ? { type: 'skill' } : null;
    case 'heojun': {
      const back = heojunRefund(s, seat);
      return back >= money(s, 60 * R.MAN) || (end && back > 0) ? { type: 'skill' } : null;
    }
    case 'gwansun': {
      const n = packOf(s).tiles.length;
      let ahead = 0;
      for (let k = 1; k <= 11; k += 1) if (lots.includes((me.pos + k) % n)) ahead += 1;
      return (ahead >= 3 && cash >= keep + money(s, 20 * R.MAN)) || (end && ahead >= 1) ? { type: 'skill', gauge } : null;
    }
    case 'seondeok': {
      const n = packOf(s).tiles.length;
      let best = -1;
      let bestV = 0;
      for (let sum = 2; sum <= 12; sum += 1) {
        const i = (me.pos + sum) % n;
        const o = s.owners[i];
        let v = 0;
        if (!o && lots.includes(i) && cash - seondeokCost(s, i) >= keep * 0.5) v = wantScore(s, seat, i) >= 2 || end || s.round * 2 >= s.turnLimit ? lotValue(s, seat, i) : 0;
        if (v > bestV) {
          bestV = v;
          best = sum;
        }
      }
      return best > 0 ? { type: 'skill', sum: best } : null;
    }
    default:
      return null;
  }
}

function nextLevel(s: GameState, i: number): Level {
  return ((s.owners[i] as Owned).level + 1) as Level;
}

function nextBuildCost(s: GameState, i: number): number {
  const o = s.owners[i] as Owned;
  return buildCost(s, i, (o.level + 1) as Level);
}

/** AI 수준: 1 부린이(가끔 망설이고 흥정을 안 함) · 2 발품꾼 · 3 집장이(비상금을 덜 남기고 독점·신도시를 노림)
 *  · 4 큰 손(비상금을 더 줄이고, 색 묶음을 채우는 땅은 웃돈을 얹어서라도 흥정으로 사 온다) */
export type BotLevel = 1 | 2 | 3 | 4;
export const BOT_LEVELS = [1, 2, 3, 4] as const;
export const BOT_LEVEL_NAMES: Record<BotLevel, string> = { 1: '부린이', 2: '발품꾼', 3: '집장이', 4: '큰 손' };
/** 큰 손 손잡이 (AI 800판 시뮬로 맞춤: 큰 손 1 + 발품꾼 3이면 큰 손이 약 42% 이김) */
const KEEP4 = 0.3, T_LAND = 1.5, T_SPOT = 2, OFFER4 = 1.4, BUY4 = 0.4, MONO4 = 0.3;
/** 비상금 비율 */
const KEEP: Record<BotLevel, number> = { 1: 1, 2: 1, 3: 0.7, 4: KEEP4 };

/** 내놓은 땅·명소를 사는 데 쓸 수 있는 가장 큰 돈. 색을 채우거나 명소를 모으는 칸이면 웃돈까지 */
function saleWorth(s: GameState, seat: number, tile: number, level: BotLevel): number {
  const score = wantScore(s, seat, tile);
  const worth = tileValue(s, tile) * (score >= 4 ? 2 : score >= 2 ? 1.5 : 1.1);
  return Math.min(worth, s.players[seat].cash - reserve(s, seat) * KEEP[level] * (score >= 2 ? 0.4 : 0.8));
}

/** AI가 그 값에 매입을 누를지 */
export function saleWant(s: GameState, seat: number): boolean {
  const pend = s.pending;
  if (pend?.kind !== 'saleAsk') return false;
  const level = s.players[seat].botLevel ?? 2;
  if (level === 1 && Math.random() < 0.4) return false;
  return saleWorth(s, seat, pend.tile, level) >= pend.price;
}

/** AI가 써내는 값: 처음 값과 낼 수 있는 가장 큰 값 사이 */
export function saleBidOf(s: GameState, seat: number): number {
  const pend = s.pending;
  if (pend?.kind !== 'saleBid') return 0;
  const most = Math.max(pend.price, saleWorth(s, seat, pend.tile, s.players[seat].botLevel ?? 2));
  return Math.max(pend.price, Math.floor((pend.price + (most - pend.price) * (0.3 + Math.random() * 0.6)) / R.MAN) * R.MAN);
}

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
  const keep = reserve(s, seat) * KEEP[level];
  const big = level === 4;
  switch (pend.kind) {
    case 'roll': {
      const gauge = big ? aimGauge(s, seat, keep) : Math.random();
      const u = canUlt(s, seat) && (level > 1 || Math.random() < 0.5) ? ultChoice(s, seat, keep, gauge) : null;
      return u ?? { type: 'roll', gauge };
    }
    case 'skillToll': {
      const amount = toll(s, pend.tile);
      return amount >= money(s, ULT_TOLL) || late(s) ? { type: 'skill' } : { type: 'noSkill' };
    }
    case 'march': {
      const pick: number[] = [];
      let left = cash;
      for (const i of [...pend.tiles].sort((a, b) => lotValue(s, seat, b) - lotValue(s, seat, a))) {
        const price = marchCost(s, i);
        if (left - price >= keep * 0.5) {
          pick.push(i);
          left -= price;
        }
      }
      return { type: 'march', tiles: pick };
    }
    case 'chancePick': {
      const rank = (c: number) => CARD_RANK.indexOf(c) < 0 ? 99 : CARD_RANK.indexOf(c);
      return { type: 'card', card: [...pend.cards].sort((a, b) => rank(a) - rank(b))[0] };
    }
    case 'island':
      if (me.ticket) return { type: 'ticket' };
      if (cash - money(s, R.ISLAND_FARE) >= keep * 1.5 && (s.turnLimit === 0 || s.round <= s.turnLimit - 2)) return { type: 'payIsland' };
      return { type: 'roll', gauge: 0.9 };
    case 'travel': {
      const fee = travelFee(s, seat);
      if (!pend.now && cash < fee + keep) return { type: 'roll', gauge: Math.random() };
      let best = -1;
      let bestScore = 0;
      packOf(s).tiles.forEach((t, i) => {
        if ((t.kind !== 'land' && t.kind !== 'spot') || s.owners[i]) return;
        const salary = pend.now && i < me.pos ? regularSalary(s, seat) : 0;
        if ((t.price ?? 0) + fee + keep > cash + salary) return;
        const sc = wantScore(s, seat, i) + (t.price ?? 0) / money(s, 100 * R.MAN);
        if (sc > bestScore) {
          bestScore = sc;
          best = i;
        }
      });
      if (best >= 0) return { type: 'pick', tile: best };
      // ‘여기 머물기’는 즉시 차례를 마친다. 무료 여행이라면 출발로 가서 월급을 받는다.
      if (pend.now) return { type: 'pick', tile: 0 };
      return { type: 'roll', gauge: Math.random() };
    }
    case 'buy': {
      const t = tileOf(s, pend.tile);
      const price = buyCost(s, pend.tile);
      const score = wantScore(s, seat, pend.tile);
      const room = cash - keep * (score >= 2 ? (big ? BUY4 * 0.6 : 0.5) : big ? BUY4 * 1.4 : 1);
      if (t.kind === 'land' && room >= houseCost(s, pend.tile) + money(s, 20 * R.MAN)) return { type: 'buy', option: 'house' };
      if (room >= price) return { type: 'buy', option: 'land' };
      return { type: 'buy', option: 'skip' };
    }
    case 'build': {
      const cost = nextBuildCost(s, pend.tile);
      // 어려움: 독점한 색의 땅이면 비상금을 더 줄여서라도 신도시까지 올린다
      const t = tileOf(s, pend.tile);
      const mono = level >= 3 && t.kind === 'land' && t.group !== undefined && hasGroup(s, seat, t.group);
      return { type: 'build', yes: cash - cost >= keep * (mono ? (big ? MONO4 : 0.5) : 1) };
    }
    case 'salaryBuild':
      return { type: 'salaryBuild', yes: true };
    case 'saleOffer':
      return { type: 'noSale' };
    case 'saleAsk':
      return { type: 'saleAnswers', yes: pend.buyers.filter((i) => saleWant(s, i)) };
    case 'saleBid':
      return { type: 'saleBids', bids: pend.buyers.map((i) => ({ seat: i, price: saleBidOf(s, i) })) };
    case 'tradeOffer': {
      const value = tileValue(s, pend.tile);
      const t = tileOf(s, pend.tile);
      const score = wantScore(s, seat, pend.tile);
      // 같은 색을 채우거나 명소 독점에 가까워질 때만 (어려움은 더 적극적으로)
      const useful = (t.kind === 'land' && score >= (big ? T_LAND : level === 3 ? 2 : 2.5)) || (t.kind === 'spot' && spotCount(s, seat) >= (big ? T_SPOT : level === 3 ? 2 : 3));
      const offer = Math.round((value * (big ? OFFER4 : 1.2)) / 10_000) * 10_000;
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
      const free = spots.find((i) => !s.owners[i] && cash >= money(s, R.SPOT_PRICE) + keep);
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
    default:
      return timeoutAction(s) ?? { type: 'roll' };
  }
}
