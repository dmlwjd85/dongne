/* 가벼운 화면 모드: 화소가 많거나 느린 기기(큰 태블릿 등)에서 흐림·반짝임·주변 움직임을 줄인다.
 * 규칙·판 진행은 그대로이고 화면 연출만 가벼워진다.
 * 켜는 길 셋: ① 선생님이 단추로 직접(이 기기에만 저장) ② 기기 사양으로 자동 ③ 처음 몇 초 동안 잰 초당 화면 수(FPS)로 자동 */

const KEY = 'dongne-lite-v1'; // 'on' | 'off' (없으면 자동)
const AUTO_KEY = 'dongne-lite-auto-v1'; // '1' = 지난번에 느려서 자동으로 켰음

type Pref = 'on' | 'off' | null;
type Sub = (on: boolean) => void;

function read(k: string): string | null {
  try { return localStorage.getItem(k); } catch (e) { return null; }
}
function write(k: string, v: string | null): void {
  try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { /* 사생활 보호 모드 */ }
}

/** 기기 사양만 보고 무거울 것 같은가: 코어 4개 이하 · 메모리 4GB 이하 · 터치 기기의 아주 큰 화면(4K급) */
export function heavyDevice(): boolean {
  const nav = navigator as Navigator & { deviceMemory?: number };
  const cores = nav.hardwareConcurrency || 8;
  const mem = nav.deviceMemory || 8;
  const dpr = window.devicePixelRatio || 1;
  const px = screen.width * screen.height * dpr * dpr;
  return cores <= 4 || mem <= 4 || (nav.maxTouchPoints > 0 && px >= 7e6);
}

let pref: Pref = ((): Pref => { const v = read(KEY); return v === 'on' || v === 'off' ? v : null; })();
let auto = read(AUTO_KEY) === '1' || heavyDevice();
const subs = new Set<Sub>();

export const isLite = (): boolean => (pref === 'on' ? true : pref === 'off' ? false : auto);
/** 'on'|'off'는 선생님이 고른 값, 'auto'는 기기가 알아서 */
export const litePref = (): 'on' | 'off' | 'auto' => pref ?? 'auto';

function apply(): void {
  const on = isLite();
  document.documentElement.classList.toggle('lite', on);
  for (const b of document.querySelectorAll<HTMLElement>('[data-lite-btn]')) {
    b.textContent = on ? '가볍게 켬' : '가볍게 끔';
    b.classList.toggle('on', on);
    b.title = pref === null ? (on ? '기기에 맞춰 자동으로 켜졌어요. 누르면 끕니다' : '자동(느리면 알아서 켭니다). 누르면 켭니다') : '직접 고른 값이에요 (이 기기에만 저장)';
  }
  for (const f of subs) f(on);
}

/** 선생님이 단추로 직접 켜고 끈다 (이 기기에만 저장) */
export function toggleLite(): boolean {
  pref = isLite() ? 'off' : 'on';
  write(KEY, pref);
  apply();
  return isLite();
}

/** 켜짐·꺼짐이 바뀔 때마다(그리고 등록 즉시 한 번) 알려 준다 */
export function onLite(fn: Sub): void {
  subs.add(fn);
  fn(isLite());
}

/** 판이 나타난 처음 몇 초 동안 초당 화면 수를 재서, 45장 아래면 자동으로 켠다 (직접 고른 값이 있으면 건드리지 않음) */
let probing = false;
function probe(): void {
  if (probing || pref !== null || auto) return;
  probing = true;
  const frames: number[] = [];
  let last = 0;
  let t0 = 0;
  const tick = (t: number): void => {
    if (!t0) t0 = t;
    if (last) frames.push(t - last);
    last = t;
    if (t - t0 < 4000 && !document.hidden) { requestAnimationFrame(tick); return; }
    probing = false;
    if (frames.length < 20) return;
    const fps = (frames.length * 1000) / frames.reduce((a, b) => a + b, 0);
    (window as unknown as { __dnFps?: number }).__dnFps = fps;
    if (fps < 45 && pref === null && !auto) { auto = true; write(AUTO_KEY, '1'); apply(); }
  };
  requestAnimationFrame(tick);
}

// app.js(일반 스크립트)가 쓰는 창구
(window as unknown as { DNLITE: { isLite: () => boolean; onLite: (fn: Sub) => void } }).DNLITE = { isLite, onLite };

export function initLite(): void {
  document.addEventListener('click', (e) => {
    if ((e.target as HTMLElement | null)?.closest('[data-lite-btn]')) toggleLite();
  });
  apply();
  // 첫 화면이 닫히고 판이 보이기 시작하면 1.5초 뒤부터 4초 동안 잰다
  const home = document.getElementById('home');
  if (home) {
    new MutationObserver(() => { if (home.hidden) setTimeout(probe, 1500); }).observe(home, { attributes: true, attributeFilter: ['hidden'] });
  }
}
