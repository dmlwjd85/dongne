/** 대형 안드로이드 화면은 태블릿용 연출로 시작하고 사용자가 저장한 설정을 우선한다. */
export type GfxChoice = 'lite' | 'full';

const KEY = 'gfx-mode';
const listeners = new Set<(lite: boolean) => void>();
let lite = true;
let started = false;

function read(): string | null {
  try {
    return localStorage.getItem(KEY);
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
export const tablet = typeof window !== 'undefined' && (() => {
  const render = new URLSearchParams(location.search).get('render');
  if (render) return render === 'tablet';
  return tabletScreen(/Android/i.test(navigator.userAgent), Math.min(screen.width, screen.height),
    Math.max(screen.width, screen.height), devicePixelRatio || 1, navigator.maxTouchPoints > 0);
})();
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
  return next;
}

/**
 * 화질: 고화질(sharp) / 빠른 반응(fast).
 * - 고화질: 지금까지의 그리기 그대로. 판 그림을 기기 화소 그대로 쌓아 그린다.
 * - 빠른 반응: 거실·판 그림을 화면 크기 캔버스 한 장에 최대 1920×1080으로 그려 늘려 보인다(WebGL).
 *   글자·말·단추는 그대로 HTML이라 선명하다. 4K 화면에서 그래픽 칩이 그릴 화소가 크게 준다.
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
  document.documentElement.classList.toggle('tablet', tablet);
  document.documentElement.classList.toggle('fast-res', fastRes);
  apply(gfxChoice() !== 'full');
}
