/**
 * 화면 가볍게(lite) 모드. 기본으로 켜져 있다.
 * 휴대폰·오래된 태블릿·해상도만 높은 모니터에서도 돌아가는 것이 목표라, 그림자 번짐·날씨·확대 같은 무거운 연출은
 * 사람이 단추로 직접 켰을 때만 보여 준다. <html class="lite">가 붙어 있으면 CSS와 화면 코드가 가벼운 쪽을 고른다.
 */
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
export const gfxChoice = (): GfxChoice => choiceOf(read());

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
    if (choice === 'full') localStorage.setItem(KEY, 'full');
    else localStorage.removeItem(KEY);
  } catch {
    /* 저장 실패여도 이번 화면은 바뀐다 */
  }
  apply(choice !== 'full');
}

/** 단추 글자. */
export const gfxLabel = (): string => (lite ? '화면 연출: 가볍게' : '화면 연출: 화려하게');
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
  apply(gfxChoice() !== 'full');
}
