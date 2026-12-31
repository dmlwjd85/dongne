/* 전면 광고 빈도와 하루 무료 판수 계산. 새 저장 키 dongne.ads.freq.v1 에만 쓴다.
 * 계산 함수는 시각(now)을 받아서 테스트할 수 있다. 날짜는 기기 현지 날짜 기준이다. */
import { dayKey } from './class-mode';

export const FREQ_KEY = 'dongne.ads.freq.v1';
export const INTERSTITIAL_COUNT_KEY = 'dongne.ads.interstitial-count.v1';
export const BREAK_EVERY = 2; // 광고가 나올 수 있는 판 두 판마다 1회
export const FREE_PER_DAY = 3; // 하루 무료 3판

export type FreqState = {
  day: string;
  finished: number; // 오늘 끝난 혼자 하기·시티투어 판 수
  extra: number; // 오늘 광고를 보고 얻은 추가 판 수
  sinceBreak: number; // 마지막 전면 광고 뒤 끝난 판 수
  breaks: number; // 오늘 보여 준 전면 광고 수
  lastBreakAt: number; // 마지막 전면 광고 시각
};

export function emptyState(now: number): FreqState {
  return { day: dayKey(now), finished: 0, extra: 0, sinceBreak: 0, breaks: 0, lastBreakAt: 0 };
}

const num = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) && v >= 0 ? Math.floor(v) : 0);

/** 저장된 값을 읽고, 날짜가 바뀌었으면 하루 단위 값을 0으로 돌린다 */
export function normalize(raw: unknown, now: number): FreqState {
  const base = emptyState(now);
  if (!raw || typeof raw !== 'object') return base;
  const r = raw as Partial<Record<keyof FreqState, unknown>>;
  const state: FreqState = {
    day: typeof r.day === 'string' ? r.day : base.day,
    finished: num(r.finished),
    extra: num(r.extra),
    sinceBreak: num(r.sinceBreak),
    breaks: num(r.breaks),
    lastBreakAt: num(r.lastBreakAt),
  };
  if (state.day !== base.day) return { ...base, sinceBreak: state.sinceBreak, lastBreakAt: state.lastBreakAt };
  return state;
}

function storage(): Storage | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}

export function loadFreq(now = Date.now()): FreqState {
  try {
    const text = storage()?.getItem(FREQ_KEY);
    return normalize(text ? JSON.parse(text) : null, now);
  } catch {
    return emptyState(now);
  }
}

export function saveFreq(state: FreqState): void {
  try {
    storage()?.setItem(FREQ_KEY, JSON.stringify(state));
  } catch {
    /* 저장 못 하면 이번 실행에서만 센다 */
  }
}

/** 판이 하나 끝났을 때 */
export function noteFinished(state: FreqState, now: number): FreqState {
  const s = normalize(state, now);
  return { ...s, finished: s.finished + 1, sinceBreak: s.sinceBreak + 1 };
}

// 전면 광고용 누적 판수. 하루 무료 판수와 별개인 새 키에 저장한다.
let interstitialMemoryCount = 0;
let interstitialMemoryOnly = false;

export function countInterstitialGame(): boolean {
  let previous = interstitialMemoryCount;
  try {
    const target = storage();
    if (target && !interstitialMemoryOnly) {
      const raw = target.getItem(INTERSTITIAL_COUNT_KEY);
      previous = raw && /^\d+$/.test(raw) && Number.isSafeInteger(Number(raw)) ? Number(raw) : 0;
    }
    interstitialMemoryCount = previous + 1;
    if (target && !interstitialMemoryOnly) target.setItem(INTERSTITIAL_COUNT_KEY, String(interstitialMemoryCount));
    else interstitialMemoryOnly = true;
  } catch {
    // 저장하지 못해도 게임은 계속한다.
    if (interstitialMemoryCount === previous) interstitialMemoryCount = previous + 1;
    interstitialMemoryOnly = true;
  }
  return interstitialMemoryCount % BREAK_EVERY === 0;
}

/** 전면 광고를 실제로 보여 준 뒤 */
export function noteBreakShown(state: FreqState, now: number): FreqState {
  const s = normalize(state, now);
  return { ...s, sinceBreak: 0, breaks: s.breaks + 1, lastBreakAt: now };
}

/** 오늘 남은 무료·추가 판이 없는지 */
export function gateNeeded(state: FreqState, now: number): boolean {
  const s = normalize(state, now);
  return s.finished >= FREE_PER_DAY + s.extra;
}

/** 광고를 보고 한 판 더 얻었을 때 */
export function grantExtra(state: FreqState, now: number): FreqState {
  const s = normalize(state, now);
  return { ...s, extra: s.extra + 1 };
}
