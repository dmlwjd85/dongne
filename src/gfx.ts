/** 대형 안드로이드 화면은 태블릿용 연출로 시작하고 사용자가 저장한 설정을 우선한다. */
import { FrameGovernor, devicePixels, startTier, tierOf, type Tier } from './living/frame-governor';

export type GfxChoice = 'lite' | 'full';

/** 램이 4GB 이하인 기기. 다시 만들 수 있는 그림은 들고 있지 않는다. 크롬만 알려 준다 */
export const lowMemory = typeof navigator !== 'undefined' && ((navigator as { deviceMemory?: number }).deviceMemory ?? 8) <= 4;

const KEY = 'gfx-mode';
const listeners = new Set<(lite: boolean) => void>();
let lite = true;
let started = false;

function read(key = KEY): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

/** 저장된 값이 '화려하게(full)'일 때만 무거운 연출을 켠다. 그 밖에는 모두 가볍게. */
export function choiceOf(saved: string | null): GfxChoice {
  return saved === 'full' ? 'full' : 'lite';
}
export function tabletScreen(android: boolean, shortSide: number, longSide: number, ratio: number, touch = false) {
  return (android && shortSide >= 600) || ((android || touch) && longSide * ratio >= 3200);
}
const render = typeof window === 'undefined' ? null : new URLSearchParams(location.search).get('render');
export const tablet = typeof window !== 'undefined' && (() => {
  if (render) return render === 'tablet';
  return tabletScreen(/Android/i.test(navigator.userAgent), Math.min(screen.width, screen.height),
    Math.max(screen.width, screen.height), devicePixelRatio || 1, navigator.maxTouchPoints > 0);
})();
/**
 * 안드로이드 휴대폰. 태블릿처럼 판을 한 장으로 구워 그린다 (living/tablet.js). 다가갈 때마다 판을 새 크기로 다시 그리지 않아
 * 램 4GB 기기에서도 멈칫하지 않는다. 연출의 가짓수와 '가볍게'로 시작하는 것은 그대로다. ?render=dom 이면 예전 방식으로 그린다.
 */
export const phone = typeof window !== 'undefined' && !tablet && !render && /Android/i.test(navigator.userAgent);
export const gfxChoice = (): GfxChoice => {
  const saved = read();
  return tablet && saved === null ? 'full' : choiceOf(saved);
};

function apply(next: boolean) {
  const changed = next !== lite;
  lite = next;
  if (typeof document !== 'undefined') document.documentElement.classList.toggle('lite', next);
  if (changed) for (const fn of listeners) fn(next);
}

export const isLite = (): boolean => lite;
export function onGfxChange(fn: (lite: boolean) => void): () => void {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

export function setGfx(choice: GfxChoice) {
  try {
    localStorage.setItem(KEY, choice);
  } catch {
    /* 저장 실패여도 이번 화면은 바뀐다 */
  }
  apply(choice !== 'full');
}

/** 단추 글자. */
export const gfxLabel = (): string => (lite ? '화면 연출: 가볍게' : tablet ? '화면 연출: 화려하게 · 태블릿' : '화면 연출: 화려하게');
/** 단추를 누를 때마다 가볍게 ↔ 화려하게. */
export function cycleGfx(): GfxChoice {
  const next: GfxChoice = lite ? 'full' : 'lite';
  setGfx(next);
  resetTier();
  return next;
}

/**
 * 덜 그리기 단계 (frame-governor.ts). 약한 칩에 4K 화면처럼 화소가 많은 기기에서,
 * 움직이는 동안 장면을 건너뛰면 게임이 스스로 한 단계 덜 그린다. 연출은 그대로다. 태블릿 그리기에서만 쓴다.
 * - 내려간 단계는 기기에 저장한다. '화면 연출' 단추를 누르면 저장을 지우고 처음 단계부터 다시 잰다.
 * - 주소 끝 ?tier=0|1 은 그 단계로 고정한다(기기에서 비교해 볼 때). 저장하지 않는다.
 */
const TIER_KEY = 'gfx-tier-2'; // 예전 단계(gfx-tier)는 연출까지 빼던 것이라 이어 쓰지 않는다
const tierListeners = new Set<(tier: Tier) => void>();
const forcedTier = typeof window === 'undefined' ? null : tierOf(new URLSearchParams(location.search).get('tier'));
const screenPixels = () => devicePixels(screen.width, screen.height, devicePixelRatio || 1);
const governor = new FrameGovernor(0);
let moving = 0;
let probe = 0;
let lastTick = 0;

export const motionTier = (): Tier => governor.tier;
/** 말 걷기·화면 이동·주사위가 진행 중인가. */
export const inMotion = (): boolean => moving > 0;
export function onTierChange(fn: (tier: Tier) => void): () => void {
  tierListeners.add(fn);
  return () => tierListeners.delete(fn);
}
/** 단계를 html[data-tier]에 적어 CSS도 따라오게 하고, 듣는 쪽에 알린다. */
function announceTier() {
  if (typeof document !== 'undefined') document.documentElement.dataset.tier = String(governor.tier);
  for (const fn of tierListeners) fn(governor.tier);
}
function resetTier() {
  if (!(tablet || phone) || forcedTier !== null) return;
  try {
    localStorage.removeItem(TIER_KEY);
  } catch {
    /* 저장소를 못 써도 이번 화면은 되돌린다 */
  }
  const before = governor.tier;
  governor.reset(startTier(tablet || phone, screenPixels(), null));
  if (governor.tier !== before) announceTier();
}
function probeTick(now: number) {
  if (!moving) {
    probe = 0;
    return;
  }
  const next = lastTick && !lite && !document.hidden ? governor.sample(now - lastTick) : null;
  lastTick = now;
  if (next !== null) {
    try {
      localStorage.setItem(TIER_KEY, String(next));
    } catch {
      /* 저장이 안 되면 이번 화면에서만 */
    }
    announceTier();
  }
  probe = requestAnimationFrame(probeTick);
}
/**
 * 움직임 하나가 시작될 때 부르고, 끝나면 돌려받은 함수를 부른다.
 * 그동안만 장면 간격을 잰다(가만히 있을 때는 재지 않아 기기를 깨우지 않는다).
 */
export function motion(): () => void {
  moving += 1;
  if ((tablet || phone) && forcedTier === null && !probe && typeof requestAnimationFrame === 'function') {
    lastTick = 0;
    probe = requestAnimationFrame(probeTick);
  }
  let ended = false;
  return () => {
    if (ended) return;
    ended = true;
    moving = Math.max(0, moving - 1);
  };
}

/**
 * 화질: 고화질(sharp) / 빠른 반응(fast).
 * - 고화질: 판을 화면 화소 그대로 한 장으로 굽는다. 지도와 책상은 또렷한 그림을 따로 받는다.
 * - 빠른 반응: 판 한 장을 2048×2048 넓이까지만 굽고, 지도와 책상도 작은 그림을 쓴다.
 * 그리는 방식이 처음 불러올 때 정해지므로, 바꾸면 화면을 다시 불러온다.
 * 주소 끝 ?res=fast 또는 ?res=sharp 가 저장된 값보다 먼저다(기기에서 비교해 볼 때).
 */
export type ResChoice = 'sharp' | 'fast';
const RES_KEY = 'res-mode';
export function resOf(query: string | null, saved: string | null): ResChoice {
  if (query === 'fast' || query === 'sharp') return query;
  return saved === 'fast' ? 'fast' : 'sharp';
}
export const resChoice: ResChoice = typeof window === 'undefined' ? 'sharp' : (() => {
  let saved: string | null = null;
  try {
    saved = localStorage.getItem(RES_KEY);
  } catch {
    /* 저장소를 못 쓰면 고화질 */
  }
  return resOf(new URLSearchParams(location.search).get('res'), saved);
})();
export const fastRes = resChoice === 'fast';
export const resLabel = (): string => (fastRes ? '화질: 빠른 반응' : '화질: 고화질');
/** 다른 화질로 저장하고 화면을 다시 불러온다. 주소의 ?res= 는 지워서 저장한 값이 쓰이게 한다. */
export function switchRes() {
  try {
    localStorage.setItem(RES_KEY, fastRes ? 'sharp' : 'fast');
  } catch {
    /* 저장이 안 되면 주소로 넘긴다 */
  }
  const url = new URL(location.href);
  url.searchParams.set('res', fastRes ? 'sharp' : 'fast');
  try {
    if (localStorage.getItem(RES_KEY)) url.searchParams.delete('res');
  } catch {
    /* 주소에 남긴다 */
  }
  location.replace(url.toString());
}

/** 시작할 때 한 번 부른다. */
export function initGfx() {
  if (started) return;
  started = true;
  document.documentElement.classList.toggle('tablet', tablet || phone || fastRes);
  document.documentElement.classList.toggle('phone', phone);
  document.documentElement.classList.toggle('fast-res', fastRes);
  governor.reset(forcedTier ?? startTier(tablet || phone, screenPixels(), read(TIER_KEY)));
  announceTier();
  apply(gfxChoice() !== 'full');
}
