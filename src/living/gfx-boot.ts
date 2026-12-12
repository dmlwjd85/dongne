/* 약한 기기에서 무거운 연출을 끄는 '화면 가볍게' 모드를 화면 코드보다 먼저 켠다 (app.js는 window.GFX로 읽는다) */
import { tablet, setGfx, cycleGfx, gfxLabel, initGfx, isLite, onGfxChange } from '../gfx';

(window as unknown as { GFX: unknown }).GFX = { tablet, isLite, cycleGfx, gfxLabel, onGfxChange };
initGfx();
const quality = new URLSearchParams(location.search).get('quality');
if (quality === 'full' || quality === 'lite') setGfx(quality);

// 시험용 프레임 숫자: 주소 끝에 ?fps=1 (또는 &fps=1)을 붙이면 화면 왼쪽 아래에 1초마다 보여 준다.
// 숫자 = 지난 1초 동안 화면이 바뀐 횟수(60이 목표), 괄호 = 그중 가장 오래 걸린 한 장(ms, 33 넘으면 눈에 띄게 끊김)
if (new URLSearchParams(location.search).has('fps')) {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;left:6px;bottom:6px;z-index:9999;padding:2px 7px;border-radius:4px;font:700 13px/1.4 ui-monospace,monospace;color:#fff;background:rgb(0 0 0 / .7);pointer-events:none';
  document.body.appendChild(el);
  let n = 0, worst = 0, last = performance.now(), t0 = last;
  let start = 0, end = 0, count = 0, peak = 0, zoom = '';
  window.addEventListener('dongne-zoom', event => {
    start = performance.now();
    end = start + (event as CustomEvent<number>).detail;
    count = peak = 0;
  });
  const tick = (t: number) => {
    if (end && t > start) {
      count++;
      peak = Math.max(peak, t - Math.max(last, start));
      if (t >= end) {
        zoom = ` · 직전 확대/축소 ${Math.round(1000 * count / (t - start))} fps (${Math.round(peak)}ms)`;
        end = 0;
      }
    }
    n += 1;
    worst = Math.max(worst, t - last);
    last = t;
    if (t - t0 >= 1000) {
      const fps = Math.round((n * 1000) / (t - t0));
      el.textContent = `${fps} fps (${Math.round(worst)}ms)${zoom}`;
      el.style.background = fps >= 55 ? 'rgb(20 110 40 / .8)' : fps >= 40 ? 'rgb(150 110 0 / .85)' : 'rgb(160 30 20 / .85)';
      n = 0; worst = 0; t0 = t;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
