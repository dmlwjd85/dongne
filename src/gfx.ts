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

/** 시작할 때 한 번 부른다. */
export function initGfx() {
  if (started) return;
  started = true;
  document.documentElement.classList.toggle('tablet', tablet);
  apply(gfxChoice() !== 'full');
}
