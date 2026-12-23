/* 승리 포인트와 도시 개방.
 * 숫자는 POINT_RULES 한 곳만 바꾸면 안내 문구와 화면이 함께 바뀐다.
 * 지갑은 이 기기에만 저장한다(로그인이 없다). 브라우저 저장소를 지우거나 기기를 바꾸면 처음부터 모은다. */
import { built } from './places';

export const POINT_RULES = {
  /** 혼자 하기: 사람은 나 하나이고 나머지는 AI인 판에서 이겼을 때 */
  soloWin: 100,
  /** 친구와: 사람이 둘 넘게 앉은 판에서 이겼을 때 (한 기기로 돌아가며, 온라인 방 모두) */
  friendWin: 150,
  /** 도시 하나를 여는 값 */
  cityCost: 200,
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

export const costOf = (id: string): number => POINT_RULES.special[id] ?? POINT_RULES.cityCost;
export const winPoints = (people: number): number => (people > 1 ? POINT_RULES.friendWin : POINT_RULES.soloWin);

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
  if (w.first === null) return 'pick';
  return w.points >= costOf(id) ? 'ready' : 'locked';
}

/** 이긴 판의 포인트를 더한다. 이미 받은 판이면 null */
export function addWin(w: Wallet, game: string, people: number): Wallet | null {
  if (w.games.includes(game)) return null;
  return { ...w, points: w.points + winPoints(people), games: [...w.games, game].slice(-KEEP_GAMES) };
}

/** 도시 열기: 처음 하나는 무료, 그다음부터 포인트를 쓴다. 열 수 없으면 null */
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
