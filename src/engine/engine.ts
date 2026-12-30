import { getPack } from '../packs';
import type { PackTile, RegionPack } from '../packs/types';
import { roundMan, wageTimes } from './money';
import { eul, iga, uro } from './josa';
import { Rng, randomBelow, throwDice } from './rng';
import * as R from './rules';
import * as K from './skills';
import type { Action, ActionResult, After, GameEvent, GameState, Level, Owned, Pending, Player, Seat, WinReason } from './types';

// ======================= 계산 도우미 =======================

export function packOf(state: GameState): RegionPack {
  return getPack(state.pack);
}

/** 땅값이 아닌 돈(월급·뱃삯·찬스·필살기 등)을 그 도시의 물가로 */
export function money(state: GameState, n: number): number {
  return roundMan(n * (packOf(state).inflation ?? 1));
}

export function tileOf(state: GameState, i: number): PackTile {
  return packOf(state).tiles[i];
}

export function tileCount(state: GameState): number {
  return packOf(state).tiles.length;
}

function indexOfKind(pack: RegionPack, kind: PackTile['kind']): number {
  return pack.tiles.findIndex((t) => t.kind === kind);
}

/** 단계(level)까지 지은 값: 땅값 + 건물 값 */
export function tileValue(state: GameState, i: number): number {
  const own = state.owners[i];
  const t = tileOf(state, i);
  if (!own || !t.price) return 0;
  let v = 0;
  for (let l = 0; l <= own.level; l += 1) v += buildCost(state, i, l as Level);
  return v;
}

/** 매입가를 제외한 건물 평가액 */
export function buildingValue(state: GameState, i: number): number {
  const own = state.owners[i];
  const t = tileOf(state, i);
  if (!own || !t.price) return 0;
  return tileValue(state, i) - t.price;
}

function discountedPrice(t: PackTile, rate: number): number {
  return roundMan((t.price ?? 0) * rate);
}

/** 세금 칸에 멈추면 낼 금액. 보유분을 합친 뒤 한 번만 반올림한다. */
export function taxDue(s: GameState, seat: number): number {
  if (isChar(s, seat, 'sejong')) return 0;
  const pack = packOf(s);
  const value = ownedBy(s, seat).reduce((sum, i) =>
    sum + (pack.taxLand && pack.tiles[i].kind === 'land' ? tileValue(s, i) : buildingValue(s, i)), 0);
  return roundMan(value * R.TAX_RATE);
}

/** 다음 단계 짓는 값 */
export function buildCost(state: GameState, i: number, level: Level): number {
  const t = tileOf(state, i);
  if (level === 0) return t.price ?? 0;
  const rate = t.kind === 'spot' ? (R.SPOT_BUILD_RATE[level] ?? 0) : R.BUILD_RATE[level];
  return roundMan((t.price ?? 0) * rate);
}

/** 땅과 명소의 최고 단계 */
export function topLevel(state: GameState, i: number): Level {
  return tileOf(state, i).kind === 'spot' ? (R.SPOT_TOP as Level) : R.TOP_LEVEL;
}

/** 같은 규칙으로 성장해도 장소마다 단계 이름을 달리 표시할 수 있다. */
export function levelName(state: GameState, i: number, level: Level): string {
  const tile = tileOf(state, i);
  return tile.kind === 'spot' ? (tile.stageNames ?? R.SPOT_LEVEL_NAMES)[level] : R.LEVEL_NAMES[level];
}

export function seondeokCost(state: GameState, i: number): number {
  return discountedPrice(tileOf(state, i), 0.5);
}

/** 매입가만 바꾼다. 건축비와 평가액은 정상가 기준이다. */
export function buyCost(state: GameState, i: number): number {
  return state.players[state.turn].foreseen === i ? seondeokCost(state, i) : buildCost(state, i, 0);
}

/** 땅+한옥을 한 번에 사는 값 */
export function houseCost(state: GameState, i: number): number {
  return buyCost(state, i) + buildCost(state, i, 1);
}

export function ownedBy(state: GameState, seat: number): number[] {
  const out: number[] = [];
  state.owners.forEach((o, i) => {
    if (o && o.owner === seat) out.push(i);
  });
  return out;
}

export function spotCount(state: GameState, seat: number): number {
  return ownedBy(state, seat).filter((i) => tileOf(state, i).kind === 'spot').length;
}

/** 같은 색 땅을 모두 가졌나 */
export function hasGroup(state: GameState, seat: number, group: number): boolean {
  const tiles = packOf(state).tiles;
  const members = tiles.map((t, i) => (t.kind === 'land' && t.group === group ? i : -1)).filter((i) => i >= 0);
  return members.length > 0 && members.every((i) => state.owners[i]?.owner === seat);
}

/** 바로 이기는 데 필요한 같은 색 묶음 수: 지역팩이 정하지 않으면 규칙 기본값 */
export function winGroups(state: GameState): number {
  return packOf(state).winGroups ?? R.WIN_GROUPS;
}

export function groupCount(state: GameState, seat: number): number {
  return packOf(state).groups.filter((_, g) => hasGroup(state, seat, g)).length;
}

/** 독점한 색 묶음 안의 신도시 수 */
export function topInGroups(state: GameState, seat: number): number {
  const tiles = packOf(state).tiles;
  return tiles.filter((t, i) => t.kind === 'land' && t.group !== undefined && hasGroup(state, seat, t.group) && state.owners[i]?.level === R.TOP_LEVEL).length;
}

/** 주인·같은 색·축제 배수를 빼고, 단계만 본 통행료 (소개 카드 '땅만 샀을 때' 같은 곳에 쓴다) */
export function baseToll(state: GameState, i: number, level: Level = 0): number {
  const t = tileOf(state, i);
  if (!t.price) return 0;
  if (t.kind === 'spot') return money(state, R.SPOT_TOLL * (R.SPOT_TOLL_RATE[level] ?? 1));
  return roundMan(t.price * R.TOLL_RATE[level]);
}

/** 통행료 (쿠폰 빼고). 마지막에 한 번만 만 원 단위로 반올림 */
export function toll(state: GameState, i: number): number {
  const own = state.owners[i];
  const t = tileOf(state, i);
  if (!own || !t.price) return 0;
  let v: number;
  if (t.kind === 'spot') v = spotCount(state, own.owner) * R.SPOT_TOLL * (packOf(state).inflation ?? 1) * (R.SPOT_TOLL_RATE[own.level] ?? 1);
  else {
    v = (t.price ?? 0) * R.TOLL_RATE[own.level];
    if (t.group !== undefined && hasGroup(state, own.owner, t.group)) v *= 2;
  }
  if (state.festival === i) v *= 2;
  if (isFinale(state)) v *= R.FINALE_TOLL;
  return roundMan(v);
}

/** 막판 대축제 중인가 (정한 턴의 마지막 3턴) */
export function isFinale(state: GameState): boolean {
  return state.turnLimit > 0 && state.round > state.turnLimit - R.FINALE_TURNS;
}

/** 살아 있는 사람 중 총재산이 가장 적은 사람들 (같으면 여럿) */
export function lastPlace(state: GameState): number[] {
  const live = alive(state);
  if (live.length < 2) return [];
  const low = Math.min(...live.map((i) => assets(state, i)));
  const lows = live.filter((i) => assets(state, i) === low);
  return lows.length === live.length ? [] : lows;
}

/** 바로 승리까지 얼마나 왔나: 명소 수, 독점한 색 수, 독점 안 신도시가 있나 */
export function winProgress(state: GameState, seat: number): { spots: number; spotsNeed: number; groups: number; groupsNeed: number; top: boolean } {
  return {
    spots: spotCount(state, seat),
    spotsNeed: R.WIN_SPOTS,
    groups: groupCount(state, seat),
    groupsNeed: winGroups(state),
    top: topInGroups(state, seat) >= R.WIN_GROUPS_NEED_TOP,
  };
}

/** 반값에 팔면 받는 돈 */
export function sellValue(state: GameState, i: number): number {
  return roundMan(tileValue(state, i) / 2);
}

export function totalSell(state: GameState, seat: number): number {
  return ownedBy(state, seat).reduce((s, i) => s + sellValue(state, i), 0);
}

/** 총재산: 현금 + 땅값 + 건물값 */
export function assets(state: GameState, seat: number): number {
  return state.players[seat].cash + ownedBy(state, seat).reduce((s, i) => s + tileValue(state, i), 0);
}

/** 신도시(마지막 단계)는 출발칸을 한 번 지난 뒤부터 */
export function canTop(state: GameState, seat: number): boolean {
  return state.players[seat].laps >= 1;
}

export function alive(state: GameState): number[] {
  return state.players.map((p, i) => (p.alive ? i : -1)).filter((i) => i >= 0);
}

// ======================= 캐릭터 기술 =======================

/** 이 자리가 그 캐릭터인가 */
export function isChar(state: GameState, seat: number, char: string): boolean {
  return state.players[seat]?.char === char;
}

/** 필살기를 지금 쓸 수 있나 (한 판 1번, 첫 바퀴 뒤) */
export function canUlt(state: GameState, seat: number): boolean {
  const p = state.players[seat];
  return !!p && p.alive && !p.ult && p.laps >= 1 && !!K.skillOf(p.char);
}

export function travelFee(state: GameState, seat: number): number {
  return isChar(state, seat, 'jeongho') ? 0 : money(state, R.TRAVEL_FEE);
}

/** 판에서 빈 땅·명소 */
export function emptyLots(state: GameState): number[] {
  return packOf(state)
    .tiles.map((t, i) => ((t.kind === 'land' || t.kind === 'spot') && !state.owners[i] ? i : -1))
    .filter((i) => i >= 0);
}

/** 세종 4군 6진: 20% 싸게 */
export function sejongCost(state: GameState, i: number): number {
  return discountedPrice(tileOf(state, i), K.SEJONG_DISCOUNT);
}

export function yeongsilCost(state: GameState, i: number): number {
  const next = (state.owners[i]!.level + 1) as Level;
  return roundMan(buildCost(state, i, next) * K.YEONGSIL_RATE);
}

/** 장영실 자격루로 올릴 수 있는 내 칸 */
export function yeongsilTiles(state: GameState, seat: number): number[] {
  return ownedBy(state, seat).filter((i) => {
    const k = tileOf(state, i).kind;
    return (k === 'land' || k === 'spot') && (state.owners[i] as Owned).level < topLevel(state, i)
      && yeongsilCost(state, i) <= state.players[seat].cash;
  });
}

/** 신사임당 초충도로 고를 수 있는 명소: 내 명소(랜드마크 아님) 또는 살 수 있는 빈 명소 */
export function saimdangTiles(state: GameState, seat: number): number[] {
  const p = state.players[seat];
  return packOf(state)
    .tiles.map((t, i) => {
      if (t.kind !== 'spot') return -1;
      const o = state.owners[i];
      if (o) return o.owner === seat && o.level < R.SPOT_TOP ? i : -1;
      return p.cash >= (t.price ?? 0) ? i : -1;
    })
    .filter((i) => i >= 0);
}

/** 허준 기사회생으로 돌려받을 돈 */
export function heojunRefund(state: GameState, seat: number): number {
  return Math.min(roundMan((state.players[seat].tollPaid ?? 0) * K.HEOJUN_REFUND_RATE), money(state, K.HEOJUN_REFUND_MAX));
}

/** 이순신 거북선: 이 칸은 흥정·태풍에서 안전한가 */
function seaGuarded(state: GameState, i: number): boolean {
  const o = state.owners[i];
  const tile = tileOf(state, i);
  return !!o && !!(tile.sea || tile.waterfront) && isChar(state, o.owner, 'sunsin');
}

/** 유관순 만세 행진: 지나가며 사는 값 */
export function marchCost(state: GameState, i: number): number {
  return discountedPrice(tileOf(state, i), K.GWANSUN_DISCOUNT);
}

/** 유관순 만세 행진: from에서 steps칸 갈 때 지나가는 빈 땅·명소 (도착 칸 빼고) */
export function marchTiles(state: GameState, from: number, steps: number): number[] {
  const n = tileCount(state);
  const out: number[] = [];
  for (let k = 1; k < steps; k += 1) {
    const i = (from + k) % n;
    const t = tileOf(state, i);
    if ((t.kind === 'land' || t.kind === 'spot') && !state.owners[i]) out.push(i);
  }
  return out;
}

// ======================= 판 만들기 =======================

export interface CreateOptions {
  pack?: string;
  seed: number;
  turnLimit?: number;
}

/** 첫 사람의 처음 돈 */
const startCash = (pack: RegionPack): number => pack.startCash ?? roundMan(R.START_CASH * (pack.inflation ?? 1));
/** 뒤 순서 보너스는 처음 돈에 비례한다 */
export const seatBonus = (pack: RegionPack, i: number): number => roundMan((startCash(pack) * R.SEAT_BONUS * i) / R.START_CASH);

export function createGame(seats: Seat[], opts: CreateOptions): GameState {
  if (seats.length < R.MIN_PLAYERS || seats.length > R.MAX_PLAYERS) throw new Error('1~4명만 할 수 있어요.');
  const pack = getPack(opts.pack ?? 'dangjin');
  const rng = new Rng(opts.seed >>> 0);
  const limit = opts.turnLimit !== undefined && (R.TURN_LIMITS as readonly number[]).includes(opts.turnLimit) ? opts.turnLimit : 20;
  const players: Player[] = seats.map((s, i) => ({
    id: s.id,
    name: s.name,
    bot: s.bot,
    ...(s.char ? { char: s.char } : {}),
    ...(s.bot && s.botLevel ? { botLevel: s.botLevel } : {}),
    cash: startCash(pack) + seatBonus(pack, i),
    pos: 0,
    alive: true,
    laps: 0,
    island: 0,
    skip: 0,
    oneDie: false,
    ticket: false,
    coupon: false,
    travel: false,
    doubles: 0,
    ult: false,
    tollPaid: 0,
    rescued: false,
    extraRoll: false,
  }));
  const deck = rng.shuffle(pack.chance.map((c) => c.id));
  const state: GameState = {
    pack: pack.id,
    rng: rng.seed,
    players,
    owners: pack.tiles.map(() => null),
    festival: null,
    taxPool: 0,
    turn: 0,
    round: 1,
    turnLimit: limit,
    pending: null,
    deck,
    discard: [],
    dice: null,
    again: false,
    traded: false,
    lastCard: null,
    log: [],
    seq: 0,
    events: [],
    winner: null,
  };
  if (players.length >= 2) {
    const names = ['둘째', '셋째', '넷째'];
    state.log.push(`뒤 순서 보너스: ${players.slice(1).map((_, k) => `${names[k]} +${won(seatBonus(pack, k + 1)).replace(' 원', '')}`).join(' · ')} 원으로 시작해요.`);
  }
  beginTurn(state);
  return state;
}

// ======================= 진행 =======================

class Ctx {
  rng: Rng;
  /** 방금 월급을 받은 사람 (월급날 증축 확인용) */
  salaryDue: number | null = null;
  constructor(public s: GameState, readonly draw?: (n: number) => number) {
    this.rng = new Rng(s.rng);
  }
  ev(e: GameEvent) {
    this.s.events.push(e);
  }
  log(text: string) {
    this.s.log.push(text);
    if (this.s.log.length > 60) this.s.log.splice(0, this.s.log.length - 60);
  }
}

function name(state: GameState, seat: number) {
  return state.players[seat].name;
}

export function won(n: number): string {
  return `${roundMan(n) / R.MAN}만 원`;
}

function setPending(s: GameState, p: Pending | null) {
  s.pending = p;
}

function beginTurn(s: GameState, c?: Ctx) {
  const ctx = c ?? new Ctx(s);
  if (s.winner) return;
  const p = s.players[s.turn];
  s.again = false;
  s.traded = false;
  p.doubles = 0;
  if (p.skip > 0) {
    p.skip -= 1;
    ctx.log(`${p.name}님은 안개 때문에 한 차례 쉬어요.`);
    nextTurn(s, ctx);
    return;
  }
  if (p.island > 0 && p.char === 'gwansun') {
    let got = 0;
    for (const o of alive(s)) {
      if (o === s.turn) continue;
      const pay = Math.min(s.players[o].cash, money(s, K.GWANSUN_ISLAND));
      s.players[o].cash -= pay;
      got += pay;
    }
    if (got > 0) {
      p.cash += got;
      skillEv(s, ctx, s.turn, false, `옥중 만세! 이번 차례에 받은 현금 총 +${won(got)}`);
    }
  }
  if (p.island > 0) setPending(s, { kind: 'island', actor: s.turn });
  else if (p.travel) setPending(s, { kind: 'travel', actor: s.turn });
  else setPending(s, { kind: 'roll', actor: s.turn });
}

function nextTurn(s: GameState, ctx: Ctx) {
  if (s.winner) return;
  const n = s.players.length;
  const cur = s.turn;
  s.players[cur].doubles = 0;
  s.players[cur].extraRoll = false;
  let next = cur;
  for (let k = 1; k <= n; k += 1) {
    const i = (cur + k) % n;
    if (s.players[i].alive) {
      next = i;
      break;
    }
  }
  if (next <= cur) s.round += 1;
  s.turn = next;
  if (s.turnLimit > 0 && s.round > s.turnLimit) {
    finishByAssets(s, ctx);
    return;
  }
  if (next <= cur && s.turnLimit > R.FINALE_TURNS && s.round === s.turnLimit - R.FINALE_TURNS + 1) {
    ctx.ev({ type: 'finale', seats: lastPlace(s) });
    ctx.log(`막판 대축제! 남은 ${R.FINALE_TURNS}턴 동안 통행료가 ${R.FINALE_TOLL}배, 꼴찌는 주사위를 더 잘 조절해요.`);
  }
  beginTurn(s, ctx);
}

/** 이동 끝: 더블이면 한 번 더, 아니면 다음 사람 */
function endMove(s: GameState, ctx: Ctx) {
  delete s.players[s.turn].foreseen;
  if (s.winner) return;
  if (checkWin(s, ctx)) return;
  const p = s.players[s.turn];
  if (p.alive && (s.again || p.extraRoll) && p.island === 0) {
    // 지기삼사도 again을 쓰므로 추가 굴림이 항상 더블인 것은 아니다.
    if (!s.again) p.extraRoll = false;
    ctx.log(`${p.name}님이 한 번 더 굴려요.`);
    s.again = false;
    setPending(s, { kind: 'roll', actor: s.turn });
    return;
  }
  setPending(s, null);
  nextTurn(s, ctx);
}

/** Probability of constraining the sum. The remaining fair throws are half odd. */
export function diceControl(s: GameState, seat: number): number {
  const base = isFinale(s) && lastPlace(s).includes(seat) ? R.FINALE_CONTROL : R.GAUGE_CONTROL;
  return s.players[seat]?.char === 'yeongsil' ? Math.max(base, K.YEONGSIL_CONTROL) : base;
}

function rollDice(ctx: Ctx, gauge: number | undefined, one: boolean): number[] {
  const forced = ctx.s.forced?.shift();
  if (forced) return one ? [forced[0]] : forced;
  return throwDice(ctx.draw ?? (n => ctx.rng.int(n)), gauge, diceControl(ctx.s, ctx.s.turn), one);
}

function sendToIsland(s: GameState, ctx: Ctx, seat: number) {
  const pack = packOf(s);
  const p = s.players[seat];
  const from = p.pos;
  p.pos = indexOfKind(pack, 'island');
  p.march = false; // 세 번째 더블로 이동이 취소돼도 만세 행진은 이번 주사위까지만
  p.island = p.char === 'heojun' ? R.ISLAND_TURNS - 1 : R.ISLAND_TURNS;
  p.doubles = 0;
  s.again = false;
  ctx.ev({ type: 'move', seat, from, to: p.pos, jump: true });
  ctx.ev({ type: 'island', seat });
  ctx.log(`${p.name}님이 무인도에 갇혔어요.`);
}

export function regularSalary(s: GameState, seat: number): number {
  return roundMan((R.SALARY + (isChar(s, seat, 'saimdang') ? K.SAIMDANG_SALARY : 0)) * wageTimes(packOf(s).inflation));
}

function paySalary(s: GameState, ctx: Ctx, seat: number) {
  const p = s.players[seat];
  // Only a paid forward crossing can earn this bonus. One lap, one build offer.
  const exact = tileOf(s, p.pos).kind === 'start';
  const usual = regularSalary(s, seat);
  const amount = exact ? usual * 2 : usual;
  p.cash += amount;
  p.laps += 1;
  ctx.salaryDue = seat;
  ctx.ev({ type: 'salary', seat, amount, ...(exact && {exact: true as const}) });
  ctx.log(`${p.name}님 ${exact ? '월급 두 배' : '월급'} ${won(amount)}!${isChar(s, seat, 'saimdang') ? ' (오만원권 포함)' : ''}`);
}

/** 앞으로 steps칸. 출발칸을 지나거나 멈추면 월급 */
function moveBy(s: GameState, ctx: Ctx, seat: number, steps: number) {
  const n = tileCount(s);
  const p = s.players[seat];
  const from = p.pos;
  const passed = from + steps >= n;
  p.pos = (from + steps) % n;
  ctx.ev({ type: 'move', seat, from, to: p.pos });
  if (passed) paySalary(s, ctx, seat);
}

/** 앞으로 target칸까지 (salary=false면 월급 없음) */
function moveForwardTo(s: GameState, ctx: Ctx, seat: number, target: number, salary: boolean) {
  const n = tileCount(s);
  const p = s.players[seat];
  const from = p.pos;
  const steps = (target - from + n) % n;
  const passed = steps > 0 && from + steps >= n;
  p.pos = target;
  ctx.ev({ type: 'move', seat, from, to: target, jump: true });
  if (passed && salary) paySalary(s, ctx, seat);
}

// ======================= 월급날 증축 =======================

/** 월급날 증축 후보: 내 땅 중 가장 낮은 단계(아파트 미만) 한 곳. 같으면 땅값이 큰 곳. 짓는 값의 반값, 현금이 30만 원 이상 남을 때만 */
/** 월급날 증축으로 키울 수 있는 칸들 (추천 순서: 낮은 단계 → 싼 곳). 돈이 SALARY_BUILD_KEEP 넘게 남는 칸만 */
export function salaryOptions(s: GameState, seat: number): { tile: number; cost: number; next: Level }[] {
  const p = s.players[seat];
  const lv = (i: number) => (s.owners[i] as Owned).level;
  // 신도시·랜드마크는 첫 바퀴 뒤에만
  return ownedBy(s, seat)
    .filter((i) => {
      const t = tileOf(s, i);
      if (t.kind !== 'land' && t.kind !== 'spot') return false;
      if (lv(i) >= topLevel(s, i)) return false;
      return lv(i) + 1 < topLevel(s, i) || canTop(s, seat);
    })
    .sort((a, b) => lv(a) - lv(b) || (tileOf(s, a).price ?? 0) - (tileOf(s, b).price ?? 0) || a - b)
    .map((tile) => ({ tile, next: (lv(tile) + 1) as Level, cost: roundMan(buildCost(s, tile, (lv(tile) + 1) as Level) * R.SALARY_BUILD_DISCOUNT) }))
    .filter((o) => p.cash - o.cost >= money(s, R.SALARY_BUILD_KEEP));
}

/** 월급날 증축 화면용: 내 땅·명소 모두와 각각 키울 수 있는지, 안 되면 까닭 */
export function salaryChoices(s: GameState, seat: number): { tile: number; ok: boolean; cost: number; next: Level; why: string }[] {
  const p = s.players[seat];
  const opts = new Map(salaryOptions(s, seat).map((o) => [o.tile, o]));
  return ownedBy(s, seat)
    .filter((i) => {
      const k = tileOf(s, i).kind;
      return k === 'land' || k === 'spot';
    })
    .map((tile) => {
      const lv = (s.owners[tile] as Owned).level;
      const top = topLevel(s, tile);
      const next = Math.min(lv + 1, top) as Level;
      const cost = roundMan(buildCost(s, tile, next) * R.SALARY_BUILD_DISCOUNT);
      const o = opts.get(tile);
      if (o) return { tile, ok: true, cost: o.cost, next: o.next, why: '' };
      let why = '';
      if (lv >= top) why = '이미 맨 위 단계';
      else if (lv + 1 >= top && !canTop(s, seat)) why = '한 바퀴 돈 뒤부터';
      else if (p.cash - cost < money(s, R.SALARY_BUILD_KEEP)) why = `${won(money(s, R.SALARY_BUILD_KEEP))} 남아야 해요`;
      return { tile, ok: false, cost, next, why };
    })
    .sort((a, b) => Number(b.ok) - Number(a.ok) || a.tile - b.tile);
}

/** 축제 칸 이름(괄호 안). 예: 축제(보령머드축제) → 보령머드축제 */
export function festivalName(s: GameState): string {
  const t = packOf(s).tiles.find((x) => x.kind === 'festival');
  const m = t ? /\(([^)]+)\)/.exec(t.name) : null;
  return m ? m[1] : '마을';
}

export function salaryOffer(s: GameState, seat: number): { tile: number; cost: number } | null {
  const o = salaryOptions(s, seat)[0];
  return o ? { tile: o.tile, cost: o.cost } : null;
}

function applySalaryBuild(s: GameState, ctx: Ctx, seat: number, tile: number, cost: number) {
  const p = s.players[seat];
  const own = s.owners[tile] as Owned;
  p.cash -= cost;
  own.level = (own.level + 1) as Level;
  ctx.ev({ type: 'build', seat, tile, level: own.level, salary: true });
  ctx.log(`${p.name}님이 월급날 ${eul(tileOf(s, tile).name)} ${uro(levelName(s, tile, own.level))} 키웠어요. (${won(cost)})`);
}

/** 이동이 끝난 뒤: 출발을 지났으면 땅 팔기 → 월급날 증축을 먼저 하고, 그다음 칸 일(land) 또는 차례 끝(end) */
function settle(s: GameState, ctx: Ctx, seat: number, next: 'land' | 'end') {
  if (ctx.salaryDue === seat) {
    ctx.salaryDue = null;
    if (s.players[seat].alive) {
      if (s.players[seat].bot) {
        const lot = botSale(s, seat);
        if (lot) return openSale(s, ctx, seat, lot.tile, lot.price, next);
      } else if (saleTiles(s, seat).length && alive(s).length > 1) return setPending(s, { kind: 'saleOffer', actor: seat, next });
      return salaryStep(s, ctx, seat, next);
    }
  }
  return resume(s, ctx, seat, next);
}

function resume(s: GameState, ctx: Ctx, seat: number, next: 'land' | 'end') {
  return next === 'land' ? land(s, ctx, seat) : endMove(s, ctx);
}

/** 월급날 증축: AI는 자동, 사람은 고르기 */
function salaryStep(s: GameState, ctx: Ctx, seat: number, next: 'land' | 'end') {
  const offer = salaryOffer(s, seat);
  if (offer) {
    if (!s.players[seat].bot) return setPending(s, { kind: 'salaryBuild', actor: seat, tile: offer.tile, cost: offer.cost, next });
    applySalaryBuild(s, ctx, seat, offer.tile, offer.cost);
  }
  return resume(s, ctx, seat, next);
}

// ======================= 출발선 땅 팔기 =======================

/** 내놓을 수 있는 내 땅·명소 */
export function saleTiles(s: GameState, seat: number): number[] {
  return ownedBy(s, seat).filter((i) => ['land', 'spot'].includes(tileOf(s, i).kind));
}

/** 은행에 파는 반값보다 싸게는 내놓지 못한다 */
export const saleFloor = (s: GameState, tile: number): number => sellValue(s, tile);

/** 그 값을 낼 수 있는 다른 사람들 */
export function saleBuyers(s: GameState, seat: number, price: number): number[] {
  return alive(s).filter((i) => i !== seat && s.players[i].cash >= price);
}

/** AI는 사람이 있는 판에서 돈이 모자랄 때만 내놓는다: 색을 채운 땅은 아끼고 비싼 것부터 */
function botSale(s: GameState, seat: number): { tile: number; price: number } | null {
  if (s.players[seat].cash >= money(s, R.SALE_BOT_CASH) || !alive(s).some((i) => !s.players[i].bot)) return null;
  const mine = saleTiles(s, seat).filter((i) => {
    const t = tileOf(s, i);
    return t.kind === 'spot' || t.group === undefined || !hasGroup(s, seat, t.group);
  });
  if (saleTiles(s, seat).length < 2) return null;
  for (const tile of mine.sort((a, b) => tileValue(s, b) - tileValue(s, a)))
    for (const rate of [1.2, 1]) {
      const price = roundMan(tileValue(s, tile) * rate);
      if (saleBuyers(s, seat, price).length) return { tile, price };
    }
  return null;
}

function openSale(s: GameState, ctx: Ctx, seat: number, tile: number, price: number, next: 'land' | 'end') {
  ctx.ev({ type: 'saleOpen', seat, tile, price });
  ctx.log(`${name(s, seat)}님이 ${eul(tileOf(s, tile).name)} ${won(price)}에 내놓았어요.`);
  return setPending(s, { kind: 'saleAsk', actor: seat, tile, price, buyers: saleBuyers(s, seat, price), next });
}

function closeSale(s: GameState, ctx: Ctx, pend: { actor: number; tile: number; next: 'land' | 'end' }, bids: { seat: number; price: number }[]): null {
  const best = bids[0];
  const lot = tileOf(s, pend.tile).name;
  if (best) {
    s.players[best.seat].cash -= best.price;
    s.players[pend.actor].cash += best.price;
    (s.owners[pend.tile] as Owned).owner = best.seat;
    ctx.ev({ type: 'tradeDone', seat: best.seat, owner: pend.actor, tile: pend.tile, price: best.price, sale: true, ...(bids.length > 1 && { bids }) });
    ctx.log(`${name(s, best.seat)}님이 ${eul(lot)} ${won(best.price)}에 샀어요.`);
  } else {
    ctx.ev({ type: 'saleNo', seat: pend.actor, tile: pend.tile });
    ctx.log(`${eul(lot)} 사겠다는 사람이 없어요.`);
  }
  if (checkWin(s, ctx)) return null;
  salaryStep(s, ctx, pend.actor, pend.next);
  return null;
}

/** 통행료를 낸 뒤 흥정 창을 저절로 띄울 만큼 중요한가: 사면 같은 색을 완성하거나, 명소가 4곳 이상이 될 때 */
export function tradeWorthPopup(s: GameState, buyer: number, tile: number): boolean {
  const t = tileOf(s, tile);
  if (t.kind === 'spot') return spotCount(s, buyer) + 1 >= R.TRADE_POPUP_SPOTS;
  if (t.kind !== 'land' || t.group === undefined) return false;
  const mates = packOf(s).tiles.map((x, k) => (x.kind === 'land' && x.group === t.group && k !== tile ? k : -1)).filter((k) => k >= 0);
  return mates.length > 0 && mates.every((k) => s.owners[k]?.owner === buyer);
}

/** 멈춘 칸의 일 */
function land(s: GameState, ctx: Ctx, seat: number) {
  const p = s.players[seat];
  const i = p.pos;
  const t = tileOf(s, i);
  const own = s.owners[i];
  switch (t.kind) {
    case 'start':
      return endMove(s, ctx);
    case 'land':
    case 'spot': {
      if (!own) {
        // 아주 비싼 땅은 사람에게 부족액과 예상 세금을 보여 주되, AI는 그대로 지나간다.
        if (p.cash >= buyCost(s, i) || ((t.price ?? 0) >= money(s, R.SAVING_PRICE) && !p.bot))
          return setPending(s, { kind: 'buy', actor: seat, tile: i });
        ctx.log(`${p.name}님은 돈이 모자라 ${eul(t.name)} 못 사요.`);
        return endMove(s, ctx);
      }
      if (own.owner === seat) {
        if (own.level < topLevel(s, i)) {
          const next = (own.level + 1) as Level;
          if (next === topLevel(s, i) && !canTop(s, seat)) {
            ctx.log(`첫 바퀴에는 ${eul(levelName(s, i, next))} 지을 수 없어요.`);
            return endMove(s, ctx);
          }
          if (p.cash >= buildCost(s, i, next)) return setPending(s, { kind: 'build', actor: seat, tile: i });
        }
        return endMove(s, ctx);
      }
      if (p.char === 'sunsin' && canUlt(s, seat) && toll(s, i) > 0) return setPending(s, { kind: 'skillToll', actor: seat, tile: i });
      return payToll(s, ctx, seat, i);
    }
    case 'chance':
      return drawChance(s, ctx, seat);
    case 'island':
      sendToIsland(s, ctx, seat);
      setPending(s, null);
      return nextTurn(s, ctx);
    case 'festival': {
      if (s.taxPool > 0) {
        const amount = s.taxPool;
        p.cash += amount;
        s.taxPool = 0;
        ctx.ev({ type: 'taxPool', seat, amount });
        ctx.log(`${p.name}님이 세금 모은 돈 ${won(amount)}을 가져가요!`);
      }
      if (ownedBy(s, seat).length > 0) return setPending(s, { kind: 'festival', actor: seat });
      return endMove(s, ctx);
    }
    case 'travel': {
      // 지기삼사의 추가 기회는 더블이 아니다. 만세 행진에서 중간 선택을 거친 경우도 포함한다.
      const double = s.again && p.doubles > 0 && !s.events.some(e => e.type === 'dice' && !e.double);
      s.again = false;
      if (double) {
        ctx.log(`${p.name}님 더블! 지금 여행하거나 한 번 더 굴릴 수 있어요.`);
        return setPending(s, { kind: 'travel', actor: seat, double: true });
      }
      if (p.char === 'jeongho') {
        skillEv(s, ctx, seat, false, '발로 그린 지도! 지금 여행비 없이 떠나거나 머물 수 있어요.');
        return setPending(s, { kind: 'travel', actor: seat, now: true });
      }
      p.travel = true;
      ctx.log(`${p.name}님은 다음 차례에 원하는 곳으로 여행해요.`);
      setPending(s, null);
      return nextTurn(s, ctx);
    }
    case 'tax': {
      if (p.char === 'sejong') {
        skillEv(s, ctx, seat, false, '공법! 세금을 내지 않아요.');
        return endMove(s, ctx);
      }
      const amount = taxDue(s, seat);
      if (amount <= 0) {
        ctx.log(`${p.name}님은 낼 세금이 없어요.`);
        return endMove(s, ctx);
      }
      return charge(s, ctx, seat, amount, 'pool', { kind: 'move' });
    }
  }
}

/** 명량을 보류할 때도 일반 결제와 같은 쿠폰·반올림 규칙을 미리 보여 준다. */
export function tollAfterCoupon(s: GameState, seat: number, i: number): number {
  const full = toll(s, i);
  return s.players[seat].coupon ? roundMan(full / 2) : full;
}

/** 남의 땅 통행료 내기 (반값 쿠폰 포함) */
function payToll(s: GameState, ctx: Ctx, seat: number, i: number) {
  const p = s.players[seat];
  const own = s.owners[i] as Owned;
  const amount = tollAfterCoupon(s, seat, i);
  const coupon = p.coupon && amount > 0;
  if (coupon) {
    p.coupon = false;
    s.discard.push(7);
    ctx.log(`${p.name}님이 통행료 반값 쿠폰을 썼어요.`);
  }
  return charge(s, ctx, seat, amount, own.owner, { kind: 'toll', tile: i, ...(coupon ? { coupon: true } : {}) });
}

function skillEv(s: GameState, ctx: Ctx, seat: number, ult: boolean, text: string) {
  const p = s.players[seat];
  ctx.ev({ type: 'skill', seat, char: p.char ?? '', ult, text });
  ctx.log(`${p.name}님 ${text}`);
}

/** 돈 내기. 모자라면 팔기, 그래도 모자라면 파산 */
function charge(s: GameState, ctx: Ctx, seat: number, amount: number, to: number | 'bank' | 'pool', after: After) {
  const p = s.players[seat];
  if (amount <= 0) return afterPay(s, ctx, after);
  if (p.cash >= amount) {
    transfer(s, ctx, seat, amount, to, after);
    return afterPay(s, ctx, after);
  }
  if (p.cash + totalSell(s, seat) >= amount) {
    ctx.log(`${p.name}님 돈이 모자라요. 땅을 반값에 팔아 ${won(amount)}을 내야 해요.`);
    return setPending(s, { kind: 'raise', actor: seat, amount, to, after });
  }
  if (p.char === 'kimgu' && !p.rescued) {
    p.rescued = true;
    let got = 0;
    for (const o of alive(s)) {
      if (o === seat) continue;
      const pay = Math.min(s.players[o].cash, money(s, K.KIMGU_RESCUE));
      s.players[o].cash -= pay;
      got += pay;
    }
    p.cash += got;
    skillEv(s, ctx, seat, false, `동포의 성금! 모인 돈 총 ${won(got)} · 낼 돈 ${won(amount)}`);
    return charge(s, ctx, seat, amount, to, after);
  }
  return bankrupt(s, ctx, seat, to);
}

function transfer(s: GameState, ctx: Ctx, seat: number, amount: number, to: number | 'bank' | 'pool', after: After) {
  const p = s.players[seat];
  if (typeof to === 'number') {
    const before = { payer: p.cash, owner: s.players[to].cash };
    p.cash -= amount;
    s.players[to].cash += amount;
    p.tollPaid = (p.tollPaid ?? 0) + amount;
    const tile = after.kind === 'toll' ? after.tile : p.pos;
    ctx.ev({ type: 'toll', seat, owner: to, tile, amount, before, ...(after.kind === 'toll' && after.coupon ? { coupon: true } : {}) });
    ctx.log(`${p.name}님이 ${name(s, to)}님에게 통행료 ${won(amount)}을 냈어요.`);
  } else {
    p.cash -= amount;
    if (to === 'pool') s.taxPool += amount;
    ctx.ev({ type: 'pay', seat, amount, to });
    ctx.log(`${p.name}님이 ${to === 'pool' ? '세금' : '은행에'} ${won(amount)}을 냈어요.`);
  }
}

function afterPay(s: GameState, ctx: Ctx, after: After) {
  if (s.winner) return;
  if (after.kind === 'toll') {
    const seat = s.turn;
    const i = after.tile;
    const own = s.owners[i];
    const p = s.players[seat];
    if (!s.traded && own && own.owner !== seat && !seaGuarded(s, i) && own.level < topLevel(s, i) && s.players[own.owner].alive && p.cash >= tileValue(s, i)) {
      return setPending(s, { kind: 'tradeOffer', actor: seat, tile: i });
    }
  }
  return endMove(s, ctx);
}

function releaseTile(s: GameState, i: number) {
  s.owners[i] = null;
  if (s.festival === i) s.festival = null;
}

function bankrupt(s: GameState, ctx: Ctx, seat: number, to: number | 'bank' | 'pool') {
  const p = s.players[seat];
  let cash = p.cash;
  for (const i of ownedBy(s, seat)) {
    cash += sellValue(s, i);
    releaseTile(s, i);
  }
  if (typeof to === 'number') {
    // 파산 시에도 땅 주인이 실제로 받은 현금만 표시한다.
    const before = { payer: cash, owner: s.players[to].cash };
    s.players[to].cash += cash;
    if (cash > 0) ctx.ev({ type: 'toll', seat, owner: to, tile: p.pos, amount: cash, before, liquidation: cash - p.cash });
  } else if (to === 'pool') s.taxPool += cash;
  p.cash = 0;
  p.alive = false;
  p.island = 0;
  p.travel = false;
  if (p.ticket) s.discard.push(6);
  if (p.coupon) s.discard.push(7);
  p.ticket = false;
  p.coupon = false;
  ctx.ev({ type: 'bankrupt', seat });
  ctx.log(`${p.name}님 파산! 땅은 모두 빈 땅이 돼요.`);
  setPending(s, null);
  if (checkWin(s, ctx)) return;
  if (s.turn === seat) nextTurn(s, ctx);
}

// ======================= 찬스 =======================

function takeCard(s: GameState, ctx: Ctx): number | undefined {
  if (s.deck.length === 0) {
    s.deck = ctx.rng.shuffle(s.discard);
    s.discard = [];
  }
  return s.deck.shift();
}

function drawChance(s: GameState, ctx: Ctx, seat: number) {
  const first = takeCard(s, ctx) as number;
  if (s.players[seat].char === 'seondeok') {
    const cards = [first];
    while (cards.length < K.SEONDEOK_CARDS) {
      const c = takeCard(s, ctx);
      if (c === undefined) break;
      cards.push(c);
    }
    if (cards.length > 1) {
      skillEv(s, ctx, seat, false, `첨성대! 찬스 카드 ${cards.length}장 중 1장을 골라요.`);
      return setPending(s, { kind: 'chancePick', actor: seat, cards });
    }
  }
  return useCard(s, ctx, seat, first);
}

function useCard(s: GameState, ctx: Ctx, seat: number, card: number) {
  s.lastCard = card;
  ctx.ev({ type: 'chance', seat, card });
  const info = packOf(s).chance.find((c) => c.id === card);
  ctx.log(`찬스! ${info?.title ?? ''} ${info?.effect ?? ''}`.trim());
  if (card !== 6 && card !== 7) s.discard.push(card);
  applyChance(s, ctx, seat, card);
}

/** 찬스 카드 효과 (번호는 기획안 8장 순서) */
function applyChance(s: GameState, ctx: Ctx, seat: number, card: number) {
  const pack = packOf(s);
  const p = s.players[seat];
  switch (card) {
    case 1:
      moveForwardTo(s, ctx, seat, indexOfKind(pack, 'start'), true);
      return settle(s, ctx, seat, 'end');
    case 2:
      p.cash += money(s, R.CARD_BONUS);
      return endMove(s, ctx);
    case 3:
      for (const o of alive(s)) {
        if (o === seat) continue;
        const pay = Math.min(s.players[o].cash, money(s, R.CARD_HARVEST));
        s.players[o].cash -= pay;
        p.cash += pay;
      }
      return endMove(s, ctx);
    case 4:
      return setPending(s, { kind: 'pickSpot', actor: seat });
    case 5:
      if (ownedBy(s, seat).length > 0) return setPending(s, { kind: 'festival', actor: seat });
      ctx.log('가진 땅이 없어 축제를 열 수 없어요.');
      return endMove(s, ctx);
    case 6:
      p.ticket = true;
      return endMove(s, ctx);
    case 7:
      p.coupon = true;
      return endMove(s, ctx);
    case 8: {
      const target = pack.chanceMoveTo[8];
      moveForwardTo(s, ctx, seat, target, true);
      return settle(s, ctx, seat, 'land');
    }
    case 9:
      if (p.char === 'heojun') skillEv(s, ctx, seat, false, '동의보감! 한 차례 쉬는 효과를 막았어요.');
      else p.skip += 1;
      return endMove(s, ctx);
    case 10: {
      const n = tileCount(s);
      const from = p.pos;
      p.pos = (p.pos - R.CARD_BACK + n) % n;
      ctx.ev({ type: 'move', seat, from, to: p.pos, back: true });
      return land(s, ctx, seat);
    }
    case 11: {
      const mine = ownedBy(s, seat).filter((i) => {
        const o = s.owners[i] as Owned;
        return o.level >= 1 && o.level < topLevel(s, i) && !seaGuarded(s, i); // 신도시·랜드마크·이순신 바닷가 땅은 안전
      });
      if (mine.length > 0) {
        mine.sort((a, b) => buildCost(s, b, (s.owners[b] as Owned).level) - buildCost(s, a, (s.owners[a] as Owned).level));
        const o = s.owners[mine[0]] as Owned;
        o.level = (o.level - 1) as Level;
        ctx.log(`태풍으로 ${iga(tileOf(s, mine[0]).name)} ${uro(levelName(s, mine[0], o.level))} 낮아졌어요.`);
      } else ctx.log('낮아질 건물이 없어요.');
      return endMove(s, ctx);
    }
    case 12:
      return charge(s, ctx, seat, money(s, R.CARD_FINE), 'bank', { kind: 'move' });
    case 13:
      sendToIsland(s, ctx, seat);
      setPending(s, null);
      return nextTurn(s, ctx);
    case 14: {
      const amount = ownedBy(s, seat).reduce((sum, i) => sum + money(s, R.CARD_REPAIR[(s.owners[i] as Owned).level]), 0);
      return charge(s, ctx, seat, amount, 'bank', { kind: 'move' });
    }
    case 15:
      if (p.char === 'heojun') skillEv(s, ctx, seat, false, '동의보감! 주사위가 1개로 줄어드는 효과를 막았어요.');
      else p.oneDie = true;
      return endMove(s, ctx);
    case 16:
      moveForwardTo(s, ctx, seat, indexOfKind(pack, 'festival'), false);
      return endMove(s, ctx);
    default:
      return endMove(s, ctx);
  }
}

// ======================= 승리 =======================

function finish(s: GameState, ctx: Ctx, seats: number[], reason: WinReason) {
  s.winner = { seats, reason };
  s.pending = null;
  ctx.ev({ type: 'win', seats, reason });
  const names = seats.map((i) => name(s, i)).join(', ');
  const why = { bankrupt: '나머지 모두 파산', monopoly: '같은 색 땅 3묶음 독점(신도시 포함)', spots: `명소 ${R.WIN_SPOTS}곳 보유`, turns: '총재산 1등' }[reason];
  ctx.log(`${names}님 승리! (${why})`);
}

function checkWin(s: GameState, ctx: Ctx): boolean {
  if (s.winner) return true;
  const live = alive(s);
  if (live.length === 1 && s.players.length > 1) {
    finish(s, ctx, live, 'bankrupt');
    return true;
  }
  if (live.length === 0) {
    finish(s, ctx, [], 'bankrupt');
    return true;
  }
  for (const i of live) {
    if (groupCount(s, i) >= winGroups(s) && topInGroups(s, i) >= R.WIN_GROUPS_NEED_TOP) {
      finish(s, ctx, [i], 'monopoly');
      return true;
    }
    if (spotCount(s, i) >= R.WIN_SPOTS) {
      finish(s, ctx, [i], 'spots');
      return true;
    }
  }
  return false;
}

function finishByAssets(s: GameState, ctx: Ctx) {
  if (s.turnLimit > 0) s.round = s.turnLimit;
  const live = alive(s);
  let best: number[] = [];
  let top = -1;
  let topCash = -1;
  for (const i of live) {
    const a = assets(s, i);
    const c = s.players[i].cash;
    if (a > top || (a === top && c > topCash)) {
      best = [i];
      top = a;
      topCash = c;
    } else if (a === top && c === topCash) best.push(i);
  }
  finish(s, ctx, best, 'turns');
}

// ======================= 행동 =======================

function fail(error: string): ActionResult {
  return { ok: false, error };
}

/** 시험용: 다음 찬스 카드를 정해 둔다 */
export function stackDeck(state: GameState, card: number): GameState {
  const s = structuredClone(state);
  s.deck = [card, ...s.deck.filter((c) => c !== card)];
  s.discard = s.discard.filter((c) => c !== card);
  return s;
}

/** Only the local game or the room referee rolls. Guests consume the resulting state. */
export function actLive(state: GameState, seat: number, action: Action): ActionResult {
  return act(state, seat, action, randomBelow);
}

export function act(state: GameState, seat: number, action: Action, draw?: (n: number) => number): ActionResult {
  if (state.winner) return fail('판이 끝났어요.');
  const pend = state.pending;
  if (!pend) return fail('지금은 할 일이 없어요.');
  if (pend.actor !== seat) return fail('지금은 내 차례가 아니에요.');
  const s = structuredClone(state);
  s.events = [];
  const ctx = new Ctx(s, draw);
  const p = s.players[seat];
  const err = handle(s, ctx, p, pend, action);
  if (err) return fail(err);
  s.rng = ctx.rng.seed;
  s.seq += 1;
  return { ok: true, state: s };
}

function handle(s: GameState, ctx: Ctx, p: Player, pend: Pending, a: Action): string | null {
  const seat = pend.actor;
  switch (pend.kind) {
    case 'roll': {
      if (a.type === 'skill') return useUlt(s, ctx, p, seat, a);
      if (a.type !== 'roll') return '주사위를 굴려 주세요.';
      const dice = rollDice(ctx, a.gauge, p.oneDie);
      p.oneDie = false;
      s.dice = dice;
      const double = dice.length === 2 && dice[0] === dice[1];
      ctx.ev({ type: 'dice', seat, dice, double });
      if (double) {
        p.doubles += 1;
        if (p.doubles >= 3) {
          ctx.log(`${p.name}님 더블 3번! 바로 무인도로 가요.`);
          sendToIsland(s, ctx, seat);
          setPending(s, null);
          nextTurn(s, ctx);
          return null;
        }
      }
      s.again = double;
      return stepAndSettle(s, ctx, p, seat, dice.reduce((x, y) => x + y, 0));
    }
    case 'island': {
      if (a.type === 'payIsland') {
        const fare = money(s, R.ISLAND_FARE);
        if (p.cash < fare) return '뱃삯이 모자라요.';
        p.cash -= fare;
        p.island = 0;
        ctx.ev({ type: 'pay', seat, amount: fare, to: 'bank' });
        ctx.ev({ type: 'leaveIsland', seat });
        ctx.log(`${p.name}님이 뱃삯 ${won(fare)}을 내고 무인도를 나왔어요.`);
        setPending(s, { kind: 'roll', actor: seat });
        return null;
      }
      if (a.type === 'ticket') {
        if (!p.ticket) return '탈출권이 없어요.';
        p.ticket = false;
        p.island = 0;
        s.discard.push(6);
        ctx.ev({ type: 'leaveIsland', seat });
        ctx.log(`${p.name}님이 탈출권으로 무인도를 나왔어요.`);
        setPending(s, { kind: 'roll', actor: seat });
        return null;
      }
      if (a.type !== 'roll') return '뱃삯을 내거나 주사위를 굴려 주세요.';
      const dice = rollDice(ctx, a.gauge, p.oneDie);
      p.oneDie = false;
      s.dice = dice;
      const double = dice.length === 2 && dice[0] === dice[1];
      ctx.ev({ type: 'dice', seat, dice, double });
      if (double) {
        p.island = 0;
        s.again = false;
        ctx.ev({ type: 'leaveIsland', seat });
        ctx.log(`더블! ${p.name}님이 무인도를 나왔어요.`);
        moveBy(s, ctx, seat, dice[0] + dice[1]);
        settle(s, ctx, seat, 'land');
        return null;
      }
      p.island -= 1;
      ctx.log(p.island > 0 ? `${p.name}님은 무인도에서 쉬어요. (남은 차례 ${p.island})` : `${p.name}님은 다음 차례에 무인도를 나가요.`);
      setPending(s, null);
      nextTurn(s, ctx);
      return null;
    }
    case 'salaryBuild':
    case 'saleOffer': {
      // 월급날 화면에서 증축·그대로 진행을 누르면 매물 선택 단계를 따로 거치지 않는다.
      if (a.type === 'salaryBuild') {
        if (a.yes) {
          const tile = a.tile ?? (pend.kind === 'salaryBuild' ? pend.tile : salaryOffer(s, seat)?.tile);
          const pick = salaryOptions(s, seat).find(o => o.tile === tile);
          if (!pick) return '지금은 그 칸을 증축할 수 없어요.';
          applySalaryBuild(s, ctx, seat, pick.tile, pick.cost);
        }
        resume(s, ctx, seat, pend.next);
        return null;
      }
      if (pend.kind !== 'saleOffer') return '증축할지 골라 주세요.';
      if (a.type === 'noSale') {
        salaryStep(s, ctx, seat, pend.next);
        return null;
      }
      if (a.type !== 'sale') return '팔 땅과 값을 정하거나 팔지 않기를 골라 주세요.';
      if (!saleTiles(s, seat).includes(a.tile)) return '내 땅·명소만 팔 수 있어요.';
      const price = roundMan(a.price);
      if (!(price >= saleFloor(s, a.tile))) return `${won(saleFloor(s, a.tile))}보다 싸게는 못 팔아요.`;
      if (price > R.SALE_MAX) return '값이 너무 높아요.';
      if (!saleBuyers(s, seat, price).length) return '지금 이 값을 낼 수 있는 사람이 없어요.';
      openSale(s, ctx, seat, a.tile, price, pend.next);
      return null;
    }
    case 'saleAsk': {
      if (a.type !== 'saleAnswers') return '다른 사람들이 고민하고 있어요.';
      const yes = [...new Set(a.yes)].filter((i) => pend.buyers.includes(i));
      if (yes.length < 2) return closeSale(s, ctx, pend, yes.map((i) => ({ seat: i, price: pend.price })));
      ctx.ev({ type: 'saleRace', seat, tile: pend.tile, price: pend.price, buyers: yes });
      ctx.log(`${yes.map((i) => name(s, i)).join('·')}님이 ${eul(tileOf(s, pend.tile).name)} 사려고 값을 써내요.`);
      setPending(s, { ...pend, kind: 'saleBid', buyers: yes });
      return null;
    }
    case 'saleBid': {
      if (a.type !== 'saleBids') return '값을 써내는 중이에요.';
      // 써내지 않았거나 잘못 쓴 사람은 처음 값으로 본다. 같은 값이면 매입을 먼저 누른 사람
      const bids = pend.buyers.map((i) => {
        const price = roundMan(a.bids.find((b) => b.seat === i)?.price ?? pend.price);
        return { seat: i, price: price >= pend.price ? Math.min(price, s.players[i].cash) : pend.price };
      });
      return closeSale(s, ctx, pend, bids.map((b, i) => ({ b, i })).sort((x, y) => y.b.price - x.b.price || x.i - y.i).map((x) => x.b));
    }
    case 'travel': {
      if (a.type === 'roll' && pend.now) {
        ctx.log(`${p.name}님은 여행을 떠나지 않았어요.`);
        endMove(s, ctx);
        return null;
      }
      if (a.type === 'roll') {
        p.travel = false;
        setPending(s, { kind: 'roll', actor: seat });
        return handle(s, ctx, p, { kind: 'roll', actor: seat }, a);
      }
      if (a.type !== 'pick') return '갈 칸을 고르거나 주사위를 굴려 주세요.';
      const t = tileOf(s, a.tile);
      if (!t || t.kind === 'travel') return '그 칸으로는 갈 수 없어요.';
      const fee = travelFee(s, seat);
      if (p.cash < fee) return '여행비가 모자라요.';
      p.cash -= fee;
      p.travel = false;
      if (fee > 0) ctx.ev({ type: 'pay', seat, amount: fee, to: 'bank' });
      ctx.log(`${p.name}님이 ${uro(t.name)} 여행해요.`);
      s.again = false;
      moveForwardTo(s, ctx, seat, a.tile, true);
      settle(s, ctx, seat, 'land');
      return null;
    }
    case 'buy': {
      if (a.type !== 'buy') return '살지 골라 주세요.';
      const t = tileOf(s, pend.tile);
      if (a.option === 'skip') {
        ctx.log(`${p.name}님은 ${eul(t.name)} 사지 않았어요.`);
        endMove(s, ctx);
        return null;
      }
      const level: Level = a.option === 'house' ? 1 : 0;
      if (level === 1 && t.kind !== 'land') return '명소에는 건물을 지을 수 없어요.';
      const cost = level === 1 ? houseCost(s, pend.tile) : buyCost(s, pend.tile);
      if (p.cash < cost) return '돈이 모자라요.';
      p.cash -= cost;
      s.owners[pend.tile] = { owner: seat, level };
      ctx.ev({ type: 'buy', seat, tile: pend.tile, level });
      ctx.log(`${p.name}님이 ${level ? `${t.name}에 땅과 한옥을` : eul(t.name)} 샀어요. (${won(cost)})`);
      endMove(s, ctx);
      return null;
    }
    case 'build': {
      if (a.type !== 'build') return '지을지 골라 주세요.';
      if (!a.yes) {
        endMove(s, ctx);
        return null;
      }
      const own = s.owners[pend.tile] as Owned;
      const next = (own.level + 1) as Level;
      const cost = buildCost(s, pend.tile, next);
      if (p.cash < cost) return '돈이 모자라요.';
      p.cash -= cost;
      own.level = next;
      ctx.ev({ type: 'build', seat, tile: pend.tile, level: next });
      ctx.log(`${p.name}님이 ${eul(tileOf(s, pend.tile).name)} ${uro(levelName(s, pend.tile, next))} 키웠어요. (${won(cost)})`);
      endMove(s, ctx);
      return null;
    }
    case 'tradeOffer': {
      if (a.type === 'noTrade') {
        endMove(s, ctx);
        return null;
      }
      if (a.type !== 'trade') return '흥정할지 골라 주세요.';
      const min = tileValue(s, pend.tile);
      const price = roundMan(a.price);
      if (!(price >= min)) return `최소 ${won(min)} 이상 불러야 해요.`;
      if (price > p.cash) return '가진 돈보다 많이 부를 수 없어요.';
      const owner = (s.owners[pend.tile] as Owned).owner;
      s.traded = true;
      ctx.ev({ type: 'tradeAsk', seat, owner, tile: pend.tile, price });
      ctx.log(`${p.name}님이 ${tileOf(s, pend.tile).name} 흥정 중! ${won(price)}`);
      setPending(s, { kind: 'tradeOwner', actor: owner, tile: pend.tile, buyer: seat, price });
      return null;
    }
    case 'tradeOwner': {
      if (a.type !== 'answer') return '팔기, 거절, 더 높은 가격 제시 중 하나를 골라 주세요.';
      if (a.reply === 'accept') return doTrade(s, ctx, pend.tile, pend.buyer, seat, pend.price);
      if (a.reply === 'reject') {
        ctx.ev({ type: 'tradeNo', seat, tile: pend.tile });
        ctx.log(`${p.name}님이 흥정을 거절했어요.`);
        endMove(s, ctx);
        return null;
      }
      const price = roundMan(a.price ?? NaN);
      if (a.reply !== 'counter' || !Number.isFinite(price) || !(price > pend.price)) return '처음 값보다 높게 불러야 해요.';
      ctx.ev({ type: 'tradeCounter', seat, buyer: pend.buyer, tile: pend.tile, price });
      ctx.log(`${p.name}님이 ${won(price)}에 팔겠다고 제안했어요.`);
      setPending(s, { kind: 'tradeBuyer', actor: pend.buyer, tile: pend.tile, owner: seat, price });
      return null;
    }
    case 'tradeBuyer': {
      if (a.type !== 'answer' || a.reply === 'counter') return '수락 또는 거절만 할 수 있어요.';
      if (a.reply === 'accept' && p.cash >= pend.price) return doTrade(s, ctx, pend.tile, seat, pend.owner, pend.price);
      ctx.ev({ type: 'tradeNo', seat, tile: pend.tile });
      ctx.log(a.reply === 'accept' ? '돈이 모자라 흥정이 깨졌어요.' : `${p.name}님이 흥정을 거절했어요.`);
      endMove(s, ctx);
      return null;
    }
    case 'festival': {
      if (a.type !== 'festival') return '축제를 열 땅을 골라 주세요.';
      if (a.tile === null) {
        endMove(s, ctx);
        return null;
      }
      if (s.owners[a.tile]?.owner !== seat) return '내 땅에만 축제를 열 수 있어요.';
      s.festival = a.tile;
      ctx.ev({ type: 'festival', seat, tile: a.tile });
      ctx.log(`${tileOf(s, a.tile).name}에서 ${festivalName(s)} 축제! 조정 전 통행료 2배`);
      endMove(s, ctx);
      return null;
    }
    case 'pickSpot': {
      if (a.type === 'skipChoice') {
        ctx.log(`${p.name}님이 명소를 고르지 않아 이동하지 않았어요.`);
        endMove(s, ctx);
        return null;
      }
      if (a.type !== 'pick') return '갈 명소를 골라 주세요.';
      if (tileOf(s, a.tile)?.kind !== 'spot') return '명소만 고를 수 있어요.';
      moveForwardTo(s, ctx, seat, a.tile, true);
      settle(s, ctx, seat, 'land');
      return null;
    }
    case 'skillToll': {
      if (a.type === 'noSkill') {
        payToll(s, ctx, seat, pend.tile);
        return null;
      }
      if (a.type !== 'skill' || p.char !== 'sunsin' || !canUlt(s,seat)) return '명량을 쓸지 골라 주세요.';
      const amount = toll(s, pend.tile);
      p.ult = true;
      p.cash += amount;
      skillEv(s, ctx, seat, true, `명량! 상대에게 낸 돈 0원 · 은행 지급액 +${won(amount)}`);
      ctx.ev({ type: 'salary', seat, amount });
      endMove(s, ctx);
      return null;
    }
    case 'march': {
      if (a.type !== 'march') return '살 땅을 골라 주세요.';
      const pick = [...new Set(a.tiles)].filter((i) => pend.tiles.includes(i) && !s.owners[i]);
      const cost = pick.reduce((sum, i) => sum + marchCost(s, i), 0);
      if (cost > p.cash) return '돈이 모자라요.';
      for (const i of pick) {
        p.cash -= marchCost(s, i);
        s.owners[i] = { owner: seat, level: 0 };
        ctx.ev({ type: 'buy', seat, tile: i, level: 0 });
      }
      if (pick.length) ctx.log(`${p.name}님이 만세 행진으로 ${eul(pick.map((i) => tileOf(s, i).name).join('·'))} 샀어요. (${won(cost)})`);
      if (checkWin(s, ctx)) return null;
      if (pend.salary) ctx.salaryDue = seat;
      settle(s, ctx, seat, 'land');
      return null;
    }
    case 'chancePick': {
      if (a.type === 'skipChoice') {
        s.discard.push(...pend.cards);
        ctx.log(`${p.name}님이 고르지 않은 찬스 카드는 모두 지나갔어요.`);
        endMove(s, ctx);
        return null;
      }
      if (a.type !== 'card' || !pend.cards.includes(a.card)) return '찬스 카드를 골라 주세요.';
      for (const c of pend.cards) if (c !== a.card) s.discard.push(c);
      useCard(s, ctx, seat, a.card);
      return null;
    }
    case 'raise': {
      if (a.type !== 'sell') return '팔 땅을 골라 주세요.';
      if (s.owners[a.tile]?.owner !== seat) return '내 땅만 팔 수 있어요.';
      const amount = sellValue(s, a.tile);
      p.cash += amount;
      ctx.ev({ type: 'sell', seat, tile: a.tile, amount });
      ctx.log(`${p.name}님이 ${eul(tileOf(s, a.tile).name)} 반값 ${won(amount)}에 팔았어요.`);
      releaseTile(s, a.tile);
      if (p.cash >= pend.amount) {
        transfer(s, ctx, seat, pend.amount, pend.to, pend.after);
        afterPay(s, ctx, pend.after);
      } else if (ownedBy(s, seat).length === 0) bankrupt(s, ctx, seat, pend.to);
      return null;
    }
  }
}

/** 주사위만큼 가고(유관순 만세 행진이면 지나온 빈 땅 고르기) 칸 일 하기 */
function stepAndSettle(s: GameState, ctx: Ctx, p: Player, seat: number, steps: number): null {
  const marching = p.march === true;
  const lots = marching ? marchTiles(s, p.pos, steps) : [];
  p.march = false;
  moveBy(s, ctx, seat, steps);
  if (lots.length > 0) {
    const salary = ctx.salaryDue === seat;
    ctx.salaryDue = null;
    setPending(s, { kind: 'march', actor: seat, tiles: lots, salary });
    return null;
  }
  settle(s, ctx, seat, 'land');
  return null;
}

function useUlt(s: GameState, ctx: Ctx, p: Player, seat: number, a: Extract<Action, { type: 'skill' }>): string | null {
  const sk = K.skillOf(p.char);
  if (!sk) return '이 캐릭터는 필살기가 없어요.';
  if (p.ult) return '필살기는 한 판에 한 번만 쓸 수 있어요.';
  if (p.laps < 1) return '필살기는 한 바퀴 돈 뒤부터 쓸 수 있어요.';
  const tiles = [...new Set(a.tiles ?? [])];
  if (tiles.some(i => !Number.isInteger(i) || i < 0 || i >= tileCount(s))) return '고른 칸을 확인해 주세요.';
  const name = (i: number) => tileOf(s, i).name;
  switch (p.char) {
    case 'jeongho': {
      if (tiles.length !== 1) return '갈 칸을 골라 주세요.';
      p.ult = true;
      s.again = false;
      skillEv(s, ctx, seat, true, `대동여지도! 주사위 대신 바로 이동 · ${name(tiles[0])}`);
      moveForwardTo(s, ctx, seat, tiles[0], true);
      settle(s, ctx, seat, 'land');
      return null;
    }
    case 'sejong': {
      if (tiles.length < 1 || tiles.length > K.SEJONG_TILES) return `빈 땅을 ${K.SEJONG_TILES}곳까지 골라 주세요.`;
      if (tiles.some((i) => s.owners[i] || !['land', 'spot'].includes(tileOf(s, i).kind))) return '빈 땅·명소만 고를 수 있어요.';
      const cost = tiles.reduce((sum, i) => sum + sejongCost(s, i), 0);
      if (cost > p.cash) return '돈이 모자라요.';
      p.ult = true;
      p.cash -= cost;
      skillEv(s, ctx, seat, true, `4군 6진 개척! ${tiles.map(name).join('·')} 매입 · 총 −${won(cost)}`);
      for (const i of tiles) {
        s.owners[i] = { owner: seat, level: 0 };
        ctx.ev({ type: 'buy', seat, tile: i, level: 0 });
      }
      checkWin(s, ctx);
      return null;
    }
    case 'yeongsil': {
      const ok = yeongsilTiles(s, seat);
      if (tiles.length < 1 || tiles.length > K.YEONGSIL_TILES || tiles.some((i) => !ok.includes(i))) return `올릴 내 땅·명소를 ${K.YEONGSIL_TILES}곳까지 골라 주세요.`;
      const total = tiles.reduce((sum, i) => sum + yeongsilCost(s, i), 0);
      if (total > p.cash) return '증축비가 모자라요.';
      p.cash -= total;
      p.ult = true;
      const done: string[] = [];
      for (const i of tiles) {
        const o = s.owners[i] as Owned;
        o.level = (o.level + 1) as Level;
        ctx.ev({ type: 'build', seat, tile: i, level: o.level });
        done.push(`${name(i)} ${levelName(s, i, o.level)}`);
      }
      skillEv(s, ctx, seat, true, `자격루! ${done.join(', ')} · 할인 후 총 −${won(total)}`);
      checkWin(s, ctx);
      return null;
    }
    case 'saimdang': {
      if (tiles.length !== 1 || !saimdangTiles(s, seat).includes(tiles[0])) return '랜드마크로 만들 명소를 골라 주세요.';
      const i = tiles[0];
      p.ult = true;
      const cost = s.owners[i] ? 0 : (tileOf(s, i).price ?? 0);
      if (!s.owners[i]) {
        p.cash -= cost;
        s.owners[i] = { owner: seat, level: 0 };
        ctx.ev({ type: 'buy', seat, tile: i, level: 0 });
      }
      (s.owners[i] as Owned).level = R.SPOT_TOP as Level;
      ctx.ev({ type: 'build', seat, tile: i, level: R.SPOT_TOP as Level });
      skillEv(s, ctx, seat, true, `초충도! ${name(i)} 랜드마크 완성 · ${cost ? `매입비 −${won(cost)}` : '내 명소'} · 건축비 0원`);
      checkWin(s, ctx);
      return null;
    }
    case 'kimgu': {
      p.ult = true;
      let got = 0;
      for (const o of alive(s)) {
        if (o === seat) continue;
        const pay = Math.min(s.players[o].cash, money(s, K.KIMGU_FUND));
        s.players[o].cash -= pay;
        got += pay;
      }
      p.cash += got;
      p.extraRoll = true;
      skillEv(s, ctx, seat, true, `독립자금! 모은 현금 총 +${won(got)} · 추가 굴림 기회 1회`);
      ctx.ev({ type: 'salary', seat, amount: got });
      return null;
    }
    case 'heojun': {
      const paid = p.tollPaid ?? 0;
      const back = heojunRefund(s, seat);
      if (back <= 0) return '아직 낸 통행료가 없어요.';
      p.ult = true;
      p.cash += back;
      p.tollPaid = 0;
      skillEv(s, ctx, seat, true, `기사회생! 낸 통행료 합계 ${won(paid)} · 은행 지급액 +${won(back)}`);
      ctx.ev({ type: 'salary', seat, amount: back });
      return null;
    }
    case 'gwansun': {
      p.ult = true;
      p.march = true;
      skillEv(s, ctx, seat, true, '만세 행진! 지나친 빈 땅·명소의 기본가 60% 할인 · 도착 칸 제외');
      return handle(s, ctx, p, { kind: 'roll', actor: seat }, { type: 'roll', gauge: a.gauge });
    }
    case 'seondeok': {
      const sum = a.sum ?? NaN;
      if (!Number.isInteger(sum) || !(sum >= 2 && sum <= 12)) return '2부터 12까지 숫자를 골라 주세요.';
      p.ult = true;
      const target = (p.pos + sum) % tileCount(s);
      if (emptyLots(s).includes(target)) p.foreseen = target;
      const d1 = Math.min(6, sum - 1);
      const dice = [d1, sum - d1];
      p.oneDie = false;
      s.dice = dice;
      skillEv(s, ctx, seat, true, `지기삼사! ${sum}칸 이동 · ${p.foreseen !== undefined ? '도착지 기본가 반값 · ' : ''}추가 굴림 기회 1회`);
      ctx.ev({ type: 'dice', seat, dice, double: false });
      s.again = true;
      return stepAndSettle(s, ctx, p, seat, sum);
    }
    default:
      return '이 필살기는 지금 쓸 수 없어요.';
  }
}

function doTrade(s: GameState, ctx: Ctx, tile: number, buyer: number, owner: number, price: number): null {
  const b = s.players[buyer];
  if (b.cash < price) {
    ctx.log('돈이 모자라 흥정이 깨졌어요.');
    endMove(s, ctx);
    return null;
  }
  b.cash -= price;
  s.players[owner].cash += price;
  (s.owners[tile] as Owned).owner = buyer;
  ctx.ev({ type: 'tradeDone', seat: buyer, owner, tile, price });
  ctx.log(`흥정 성사! ${b.name}님이 ${eul(tileOf(s, tile).name)} ${won(price)}에 샀어요.`);
  endMove(s, ctx);
  return null;
}

// ======================= 시간 제한 =======================

export function timeLimit(p: Pending | null): number {
  if (!p) return 0;
  // 땅이 나왔을 때 살지 말지는 5초, 나머지 선택은 모두 같은 시간이다
  return p.kind === 'saleAsk' ? R.SALE_ASK_MS : R.DECISION_MS;
}

/** 시간이 지나면 하는 행동: 자동으로 굴리기, 안 사기, 거절 */
export function timeoutAction(state: GameState): Action | null {
  const p = state.pending;
  if (!p) return null;
  switch (p.kind) {
    case 'roll':
    case 'island':
    case 'travel':
      return { type: 'roll' };
    case 'buy':
      return { type: 'buy', option: 'skip' };
    case 'build':
      return { type: 'build', yes: false };
    case 'salaryBuild':
    case 'saleOffer':
      return { type: 'salaryBuild', yes: false };
    case 'saleAsk':
      return { type: 'saleAnswers', yes: [] };
    case 'saleBid':
      return { type: 'saleBids', bids: [] };
    case 'tradeOffer':
      return { type: 'noTrade' };
    case 'tradeOwner':
    case 'tradeBuyer':
      return { type: 'answer', reply: 'reject' };
    case 'festival':
      return { type: 'festival', tile: null };
    case 'pickSpot':
    case 'chancePick':
      return { type: 'skipChoice' };
    case 'raise': {
      const mine = ownedBy(state, p.actor).sort((a, b) => sellValue(state, a) - sellValue(state, b));
      return mine.length ? { type: 'sell', tile: mine[0] } : null;
    }
    case 'skillToll':
      return { type: 'noSkill' };
    case 'march':
      return { type: 'march', tiles: [] };
  }
}
