/* 완주 포인트와 도시 개방. 지갑은 저장소에 기록하고 비춤 놀이터는 계정 진행 상황에 반영한다. */
import { assets } from '../engine/engine';
import type { GameState } from '../engine/types';
import { PLACES, PROVINCE, built, kmFrom, townOf } from './places';
import { IN_CHUNGNAM } from './towns';

export const POINT_RULES = {
  /** 혼자 하기: 사람은 나 하나이고 나머지는 AI인 판에서 이겼을 때 */
  soloWin: 5,
  /** 친구와: 함께 앉은 친구 한 명마다. 둘이면 5, 셋이면 10, 넷이면 15 (AI는 세지 않는다) */
  friendWin: 5,
  /** 1~4위의 기본 지급률. 작은 도시 보너스는 순위와 무관하게 더한다. */
  placeRates: [1, .6, .4, .2],
  /** 도시를 여는 값의 전국 평균. 도시마다 인구에 비례해 나눈다 */
  averageCost: 20,
  /** 값이 인구를 따라가는 정도. 1이면 인구에 그대로 비례하고, 0.5면 큰 도시와 작은 도시의 차이가 줄어든다(평균은 같다) */
  curve: 1,
  /** 작은 도시 보너스: 사는 곳의 인구가 [이보다 적으면, 완주할 때마다 더 받는 포인트]. 먼저 맞는 줄 하나만 쓴다 */
  smallHome: [[100_000, 2], [300_000, 1]] as [under: number, bonus: number][],
  /** 먼 도시 할인: 사는 도시에서 [이 거리(km) 이상이면, 이만큼 싸다]. 가까운 단계부터 적는다 */
  farOff: [[100, 0.2], [200, 0.4], [300, 0.6]] as [km: number, off: number][],
  /** 사는 도시를 한 번 바꾼 뒤 다시 바꿀 수 있을 때까지 걸리는 날. 처음 한 번은 바로 바꿀 수 있다 */
  moveDays: 30,
  /** 값을 달리할 도시만 적는다. 예: { seoul: 300 } */
  special: {} as Record<string, number>,
};

export interface Wallet {
  points: number;
  /** 시작 지역(도시 id 또는 군 이름). 온라인 방에는 보내지 않는다. 아직 안 골랐으면 null */
  home: string | null;
  /** 사는 곳 덕분에 무료로 열린 도시. 사는 곳을 바꾸면 닫힌다 */
  free: string | null;
  /** 사는 곳을 마지막으로 바꾼 때. 처음 고른 것은 세지 않는다 */
  moved: number | null;
  open: string[];
  /** 이미 포인트를 준 판. 새로고침이나 다시 들어오기로 두 번 받지 않게 한다 */
  games: string[];
}
/** open 열림 · ready 지금 열 수 있음 · locked 포인트가 모자람 · soon 판이 아직 없음 */
export type CityState = 'open' | 'ready' | 'locked' | 'soon';

const KEY = 'dongne-wallet';
const KEEP_GAMES = 60;

/** 전국의 값 표. 인구를 curve 만큼 반영해 평균이 averageCost 가 되게 나눈다(최소 1) */
export function priceList(curve = POINT_RULES.curve): Record<string, number> {
  const weight = PLACES.map((p) => p.population ** curve);
  const unit = POINT_RULES.averageCost * PLACES.length / weight.reduce((a, b) => a + b, 0);
  return Object.fromEntries(PLACES.map((p, i) => [p.id, Math.max(1, Math.round(weight[i] * unit))]));
}
const PRICES = priceList();
export const costOf = (id: string): number => POINT_RULES.special[id] ?? PRICES[id] ?? POINT_RULES.averageCost;
/** 인구가 적은 곳에 살면 완주할 때마다 더 받는 포인트 */
export function bonusOf(home: string | null): number {
  const town = home ? townOf(home) : undefined;
  return (town && POINT_RULES.smallHome.find(([under]) => town.population < under)?.[1]) || 0;
}
/** 한 판을 이기면 받는 포인트. people 은 함께 앉은 사람 수(나 포함), home 은 이 기기에 적힌 사는 곳 */
export const winPoints = (people: number, home: string | null = null): number =>
  (people > 1 ? POINT_RULES.friendWin * (people - 1) : POINT_RULES.soloWin) + bonusOf(home);

export function finishPoints(people: number, place: number, home: string | null = null): number {
  const rate = POINT_RULES.placeRates[place - 1];
  if (!rate || people < 1) return 0;
  return Math.max(1, Math.round(winPoints(people) * rate)) + bonusOf(home);
}

/** Explicit winners precede everyone else, even on an early landmark win.
 * The rest use the game's asset/cash tie-break. Eliminated seats share last. */
export function finishRanks(s: GameState): number[] {
  if (!s.winner?.seats.length) return [];
  const winners = new Set(s.winner.seats);
  const rows = s.players.map((p,k) => ({
    winner:winners.has(k), alive:p.alive, total:assets(s,k), cash:p.cash,
  }));
  return rows.map(p => {
    if (p.winner) return 1;
    if (!p.alive) return rows.length;
    return 1 + rows.filter(q => q.winner || (q.alive && (q.total > p.total ||
      (q.total === p.total && q.cash > p.cash)))).length;
  });
}

// The account bridge strips room codes. Use only the common final game
// state so a reconnect sees the same receipt without sending any room identity.
export const roomReceipt = (s: GameState): string =>
  `m${s.seq.toString(36)}-${(s.rng >>> 0).toString(36)}`;

// ---------------------------------------------------------------- 먼 도시 할인
/** 사는 곳에서 이 도시까지의 거리(km). 사는 곳을 아직 안 골랐으면 null. 판이 없는 곳이나 군에 살아도 실제 사는 곳에서 잰다 */
export function awayKm(w: Wallet, id: string): number | null {
  const town = w.home ? townOf(w.home) : undefined;
  return town ? kmFrom(town, id) : null;
}
export const offOf = (w: Wallet, id: string): number => {
  const km = awayKm(w, id) ?? 0;
  return POINT_RULES.farOff.reduce((off, [from, cut]) => (km >= from ? cut : off), 0);
};
/** 지금 내가 치를 값: 먼 도시 할인을 뺀 값(최소 1) */
export const priceOf = (w: Wallet, id: string): number => Math.max(1, Math.round(costOf(id) * (1 - offOf(w, id))));

// ---------------------------------------------------------------- 규칙 (저장소를 모르는 순수 함수)
export function cleanWallet(raw: unknown): Wallet {
  const v = (raw && typeof raw === 'object' ? raw : {}) as Partial<Wallet> & { startRegion?: unknown };
  const region = v.startRegion ?? v.home;
  const list = (x: unknown): string[] => (Array.isArray(x) ? [...new Set(x.filter((i): i is string => typeof i === 'string'))] : []);
  const points = Number(v.points);
  return {
    points: Number.isFinite(points) ? Math.max(0, Math.floor(points)) : 0,
    home: typeof region === 'string' && townOf(region) ? region : null,
    free: typeof v.free === 'string' ? v.free : null,
    moved: typeof v.moved === 'number' && Number.isFinite(v.moved) ? v.moved : null,
    open: list(v.open),
    games: list(v.games).slice(-KEEP_GAMES),
  };
}

export function stateOf(w: Wallet, id: string): CityState {
  if (!built(id)) return 'soon';
  if (w.open.includes(id)) return 'open';
  return w.points >= priceOf(w, id) ? 'ready' : 'locked';
}

/** 한 지갑에는 한 판당 한 번만 지급한다. */
export function addFinish(w: Wallet, game: string, people: number, place: number): Wallet | null {
  const gained = finishPoints(people,place,w.home);
  if (!game || !gained || w.games.includes(game)) return null;
  return { ...w, points: w.points + gained, games: [...w.games, game].slice(-KEEP_GAMES) };
}

/** 포인트를 쓰고 도시를 연다. 열 수 없으면 null */
export function openCity(w: Wallet, id: string): Wallet | null {
  return stateOf(w, id) === 'ready' ? { ...w, points: w.points - priceOf(w, id), open: [...w.open, id] } : null;
}

/** 사는 곳으로 무료로 열릴 도시. 그 도시의 판이 아직 없으면 가장 가까운 판이다(충남에 있는 곳은 도 전체를 담은 충남편) */
export function freeCityFor(home: string): string {
  if (built(home)) return home;
  if (IN_CHUNGNAM.includes(home) && built(PROVINCE)) return PROVINCE;
  const from = townOf(home)!;
  return PLACES.filter((p) => built(p.id) && p.id !== PROVINCE)
    .reduce((a, b) => (kmFrom(from, a.id) <= kmFrom(from, b.id) ? a : b)).id;
}

const DAY = 86_400_000;
/** 사는 곳을 다시 바꿀 수 있는 때. 지금 바꿀 수 있으면 null */
export function moveAfter(w: Wallet, now: number): number | null {
  const at = w.moved === null ? 0 : w.moved + POINT_RULES.moveDays * DAY;
  return w.home !== null && at > now ? at : null;
}
/** 사는 곳을 정하거나 바꾼다. 무료로 열린 도시는 언제나 하나뿐이다: 바꾸면 앞의 것이 닫히고 새 도시가 열린다 */
export function setHome(w: Wallet, home: string, now: number): Wallet | null {
  if (!townOf(home) || home === w.home || moveAfter(w, now) !== null) return null;
  const open = w.open.filter((id) => id !== w.free);
  const id = freeCityFor(home), mine = open.includes(id); // 이미 포인트로 연 도시면 그대로 내 것이다
  return { ...w, home, free: mine ? null : id, open: mine ? open : [...open, id], moved: w.home === null ? null : now };
}
/** 사는 도시의 판이 새로 나왔으면 저절로 연다. 그동안 대신 열려 있던 도시는 그대로 둔다 */
export function settleHome(w: Wallet): Wallet {
  return w.home && built(w.home) && !w.open.includes(w.home) ? { ...w, free: w.home, open: [...w.open, w.home] } : w;
}

/** 이 기능이 없던 때의 기록에서, 마지막에 고른 도시와 시티투어로 다녀온 도시를 찾는다 */
export function visitedBefore(keys: string[], lastPack: string | null): string[] {
  const TOUR = 'dongne-tour-v2-36';
  const toured = keys.flatMap((k) => (k === TOUR ? ['dangjin'] : k.startsWith(TOUR + '-') ? [k.slice(TOUR.length + 1)] : []));
  return [...new Set([...(lastPack ? [lastPack] : []), ...toured])].filter(built);
}

// ---------------------------------------------------------------- 이 기기의 지갑
let memory: Wallet | null = null; // 저장이 막힌 사생활 보호 모드에서도 이번에 켠 동안은 쓴다

function write(w: Wallet): void {
  memory = w;
  try {
    const selection = typeof window !== 'undefined' && 'bichumReady' in window && w.home && townOf(w.home);
    localStorage.setItem(KEY, JSON.stringify(selection ? { ...w, startRegion: w.home } : w));
  } catch { /* 사생활 보호 모드 */ }
}

/** 다른 탭에서 바뀌었을 수 있으니 쓸 때마다 저장소에서 다시 읽는다 */
export function wallet(): Wallet {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      try { return settleHome(cleanWallet(JSON.parse(raw))); } catch { return memory ?? cleanWallet(null); }
    }
    if (!memory) {
      const w = { ...cleanWallet(null), open: visitedBefore(Object.keys(localStorage), localStorage.getItem('dongne-pack')) };
      write(w);
      return w;
    }
  } catch { /* 사생활 보호 모드 */ }
  return (memory ??= cleanWallet(null));
}

export const cityState = (id: string): CityState => stateOf(wallet(), id);
export const isOpen = (id: string): boolean => cityState(id) === 'open';

export function unlock(id: string): boolean {
  const next = openCity(wallet(), id);
  if (next) write(next);
  return !!next;
}

/** 사는 곳 고르기. 무료로 열린 도시의 id 를 돌려준다(바꿀 수 없으면 null) */
export function chooseHome(home: string): string | null {
  const next = setHome(wallet(), home, Date.now());
  if (!next) return null;
  const id = freeCityFor(home);
  write(next);
  try {
    localStorage.setItem('dongne-pack', id);
    window.dispatchEvent(new Event('dongne:region-selected'));
  } catch { /* 저장이 막혀도 이번 판에는 적용한다. */ }
  return id;
}

/** 예전에 지역팩을 산 사람의 도시는 포인트 없이 열어 둔다 */
export function grant(ids: string[]): void {
  const w = wallet();
  const fresh = ids.filter((id) => built(id) && !w.open.includes(id));
  if (fresh.length) write({ ...w, open: [...w.open, ...fresh] });
}

/** 완주한 판 하나를 적는다. 받은 포인트(이미 받은 판이면 0)와 지금 포인트를 돌려준다 */
export function claimFinish(game: string, people: number, place: number): { gained: number; points: number } {
  const w = wallet();
  const next = addFinish(w, game, people, place);
  if (next) write(next);
  return { gained: next ? next.points - w.points : 0, points: (next ?? w).points };
}
