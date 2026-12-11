/**
 * 화면 가볍게(lite) 모드.
 * 그림 힘이 약하거나 해상도만 높은 기기(오래된 태블릿·안드로이드 모니터 등)에서 그림자·번짐·날씨·확대 같은
 * 무거운 연출을 끈다. <html class="lite">가 붙으면 CSS와 화면 코드가 가벼운 쪽을 고른다.
 *
 * 고르는 순서: ① 사람이 직접 고른 값(켬/끔) → ② 기기 사양으로 짐작 → ③ 실제 화면이 버벅이는지 재 보고 자동으로 켬.
 */
export type GfxChoice = 'auto' | 'lite' | 'full';

const KEY = 'gfx-mode';
const AUTO_KEY = 'gfx-auto-lite';
const listeners = new Set<(lite: boolean) => void>();
let lite = false;
let started = false;

function read(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}
function write(key: string, value: string | null) {
  try {
    if (value == null) localStorage.removeItem(key);
    else localStorage.setItem(key, value);
  } catch {
    /* 저장 실패여도 이번 화면은 바뀐다 */
  }
}

export function gfxChoice(): GfxChoice {
  const saved = read(KEY);
  return saved === 'lite' || saved === 'full' ? saved : 'auto';
}

/** 사양만 보고 약한 기기로 짐작되는지. 틀려도 아래 측정이 바로잡는다. */
export function looksWeak(nav: { hardwareConcurrency?: number; deviceMemory?: number; userAgent?: string } = navigator): boolean {
  const cores = nav.hardwareConcurrency ?? 8;
  const mem = nav.deviceMemory ?? 8;
  const android = /Android/i.test(nav.userAgent ?? '');
  return mem <= 2 || (android && cores <= 4) || (android && mem <= 3);
}

function apply(next: boolean) {
  if (next === lite && document.documentElement.classList.contains('lite') === next) return;
  lite = next;
  document.documentElement.classList.toggle('lite', next);
  for (const fn of listeners) fn(next);
}

export const isLite = (): boolean => lite;
export function onGfxChange(fn: (lite: boolean) => void): () => void {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

/** 사람이 고른다. auto로 돌리면 자동으로 켜졌던 기억도 지우고 다시 잰다. */
export function setGfx(choice: GfxChoice) {
  write(KEY, choice === 'auto' ? null : choice);
  if (choice === 'auto') write(AUTO_KEY, null);
  apply(choice === 'lite' || (choice === 'auto' && looksWeak()));
}

/** 단추 글자. */
export function gfxLabel(): string {
  const choice = gfxChoice();
  if (choice === 'lite') return '화면 가볍게: 켬';
  if (choice === 'full') return '화면 가볍게: 끔';
  return lite ? '화면 가볍게: 자동(켜짐)' : '화면 가볍게: 자동';
}
/** 단추를 누를 때마다 자동 → 켬 → 끔 → 자동. */
export function cycleGfx(): GfxChoice {
  const order: GfxChoice[] = ['auto', 'lite', 'full'];
  const next = order[(order.indexOf(gfxChoice()) + 1) % order.length];
  setGfx(next);
  return next;
}

/**
 * 버벅임 판정: 최근 프레임 간격들 가운데 '느린 프레임(1초 30장 미만)'에 쓴 시간이 절반을 넘으면 버벅이는 것으로 본다.
 * 탭을 가렸다 돌아온 긴 공백(0.7초 이상)은 세지 않는다.
 */
export function isJanky(gaps: readonly number[]): boolean {
  let total = 0;
  let slow = 0;
  for (const g of gaps) {
    if (g > 700) continue;
    total += g;
    if (g > 34) slow += g;
  }
  return total >= 1500 && slow / total > 0.5;
}

/** 시작할 때 한 번 부른다. */
export function initGfx() {
  if (started || typeof document === 'undefined') return;
  started = true;
  const choice = gfxChoice();
  apply(choice === 'lite' || (choice === 'auto' && (read(AUTO_KEY) === '1' || looksWeak())));
  if (choice !== 'auto' || lite) return;
  // 실제로 재 본다: 2초 단위로 보다가, 연달아 두 번 버벅이면 가벼운 화면으로 바꾸고 다음부터는 처음부터 가볍게 연다.
  let gaps: number[] = [];
  let last = 0;
  let windowStart = 0;
  let strikes = 0;
  const tick = (t: number) => {
    if (lite || gfxChoice() !== 'auto') return;
    if (document.hidden) {
      last = 0;
      gaps = [];
      windowStart = 0;
      requestAnimationFrame(tick);
      return;
    }
    if (last) gaps.push(t - last);
    last = t;
    if (!windowStart) windowStart = t;
    if (t - windowStart >= 2000) {
      strikes = isJanky(gaps) ? strikes + 1 : 0;
      gaps = [];
      windowStart = t;
      if (strikes >= 2) {
        write(AUTO_KEY, '1');
        apply(true);
        return;
      }
    }
    requestAnimationFrame(tick);
  };
  // 처음 불러오는 동안의 끊김은 세지 않는다.
  setTimeout(() => requestAnimationFrame(tick), 2500);
}
