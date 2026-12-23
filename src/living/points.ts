/* 승리 포인트와 도시 개방.
 * 숫자는 POINT_RULES 한 곳만 바꾸면 안내 문구와 화면이 함께 바뀐다.
 * 지갑은 이 기기에만 저장한다(로그인이 없다). 브라우저 저장소를 지우거나 기기를 바꾸면 처음부터 모은다. */
import { PLACES, built, isSi } from './places';

export const POINT_RULES = {
  /** 혼자 하기: 사람은 나 하나이고 나머지는 AI인 판에서 이겼을 때 */
  soloWin: 5,
  /** 친구와: 함께 앉은 친구 한 명마다. 둘이면 5, 셋이면 10, 넷이면 15 (AI는 세지 않는다) */
  friendWin: 5,
  /** 도시를 여는 값의 전국 평균. 도시마다 인구에 비례해 나눈다 */
  averageCost: 20,
  /** 값이 인구를 따라가는 정도. 1이면 인구에 그대로 비례하고, 0.5면 큰 도시와 작은 도시의 차이가 줄어든다(평균은 같다) */
  curve: 1,
  /** 처음에 무료로 고를 수 있는 가장 비싼 값. 특별시·광역시·특별자치시·도는 값과 상관없이 처음에 고를 수 없다 */
  firstMax: 10,
  /** 값을 달리할 도시만 적는다. 예: { seoul: 300 } */
  special: {} as Record<string, number>,
};

export interface Wallet {
  points: number;
  /** 처음에 무료로 고른 도시. 아직 안 골랐으면 null */
  first: string | null;
  open: string[];
  /** 이미 포인트를 준 판. 새로고침이나 다시 들어오기로 두 번 받지 않게 한다 */
  games: string[];
}
/** open 열림 · pick 처음 도시로 고를 수 있음 · ready 지금 열 수 있음 · locked 포인트가 모자람 · soon 판이 아직 없음 */
export type CityState = 'open' | 'pick' | 'ready' | 'locked' | 'soon';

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
export const winPoints = (people: number): number => (people > 1 ? POINT_RULES.friendWin * (people - 1) : POINT_RULES.soloWin);
/** 처음 도시로 무료로 고를 수 있는 곳인가: 값이 firstMax 이하인 시 */
export const canBeFirst = (id: string): boolean => isSi(id) && costOf(id) <= POINT_RULES.firstMax;

// ---------------------------------------------------------------- 규칙 (저장소를 모르는 순수 함수)
export function cleanWallet(raw: unknown): Wallet {
  const v = (raw && typeof raw === 'object' ? raw : {}) as Partial<Wallet>;
  const list = (x: unknown): string[] => (Array.isArray(x) ? [...new Set(x.filter((i): i is string => typeof i === 'string'))] : []);
  const points = Number(v.points);
  return {
    points: Number.isFinite(points) ? Math.max(0, Math.floor(points)) : 0,
    first: typeof v.first === 'string' ? v.first : null,
    open: list(v.open),
    games: list(v.games).slice(-KEEP_GAMES),
  };
}

export function stateOf(w: Wallet, id: string): CityState {
  if (!built(id)) return 'soon';
  if (w.open.includes(id)) return 'open';
  if (w.first === null && canBeFirst(id)) return 'pick';
  return w.points >= costOf(id) ? 'ready' : 'locked';
}

/** 이긴 판의 포인트를 더한다. 이미 받은 판이면 null */
export function addWin(w: Wallet, game: string, people: number): Wallet | null {
  if (w.games.includes(game)) return null;
  return { ...w, points: w.points + winPoints(people), games: [...w.games, game].slice(-KEEP_GAMES) };
}

/** 도시 열기: 처음 하나(작은 시)는 무료, 그다음부터 포인트를 쓴다. 열 수 없으면 null */
export function openCity(w: Wallet, id: string): Wallet | null {
  const state = stateOf(w, id);
  if (state === 'pick') return { ...w, first: id, open: [...w.open, id] };
  if (state === 'ready') return { ...w, points: w.points - costOf(id), open: [...w.open, id] };
  return null;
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
  try { localStorage.setItem(KEY, JSON.stringify(w)); } catch { /* 사생활 보호 모드 */ }
}

/** 다른 탭에서 바뀌었을 수 있으니 쓸 때마다 저장소에서 다시 읽는다 */
export function wallet(): Wallet {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      try { return cleanWallet(JSON.parse(raw)); } catch { return memory ?? cleanWallet(null); }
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

/** 예전에 지역팩을 산 사람의 도시는 포인트 없이 열어 둔다 */
export function grant(ids: string[]): void {
  const w = wallet();
  const fresh = ids.filter((id) => built(id) && !w.open.includes(id));
  if (fresh.length) write({ ...w, open: [...w.open, ...fresh] });
}

/** 이긴 판 하나를 적는다. 받은 포인트(이미 받은 판이면 0)와 지금 포인트를 돌려준다 */
export function claimWin(game: string, people: number): { gained: number; points: number } {
  const w = wallet();
  const next = addWin(w, game, people);
  if (next) write(next);
  return { gained: next ? next.points - w.points : 0, points: (next ?? w).points };
}
