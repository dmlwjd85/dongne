import { frameStats, TARGET_FPS } from './frame-rate';
/* 약한 기기에서 무거운 연출을 끄는 '화면 가볍게' 모드를 화면 코드보다 먼저 켠다 (app.js는 window.GFX로 읽는다) */
import { tablet, setGfx, cycleGfx, gfxLabel, initGfx, isLite, onGfxChange } from '../gfx';

(window as unknown as { GFX: unknown }).GFX = { tablet, isLite, cycleGfx, gfxLabel, onGfxChange };
initGfx();
const quality = new URLSearchParams(location.search).get('quality');
if (quality === 'full' || quality === 'lite') setGfx(quality);

// ?fps=1 전용. 실제로 전환이 끝나는 시점까지 집계하고 숨겨진 탭은 제외한다.
if (new URLSearchParams(location.search).has('fps')) {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;left:6px;bottom:6px;z-index:9999;padding:2px 7px;border-radius:4px;font:700 13px/1.4 ui-monospace,monospace;color:#fff;background:rgb(0 0 0 / .7);pointer-events:none;white-space:pre-line';
  document.body.appendChild(el);
  let last = 0, start = 0, best = 0, zoom = '';
  const gaps: number[] = [];
  let moving: number[] | null = null;
  document.addEventListener('visibilitychange', () => {
    last = start = gaps.length = 0;
    moving = null;
  });
  window.addEventListener('dongne-zoom', () => { moving = []; });
  window.addEventListener('dongne-zoom-end', () => {
    const stats = moving && frameStats(moving);
    if (stats) zoom = `\n직전 확대/축소 ${stats.fps} fps · P95 ${stats.p95.toFixed(1)} ms · 최장 ${stats.worst.toFixed(1)} ms`;
    moving = null;
  });
  const tick = (t: number) => {
    if (last && t > last) {
      gaps.push(t - last);
      moving?.push(t - last);
    }
    if (!start) start = t;
    last = t;
    if (t - start >= 1000) {
      const stats = frameStats(gaps);
      if (stats) {
        best = Math.max(best, stats.fps);
        el.textContent = `현재 ${stats.fps} fps · 1초 최고 ${best} fps · 목표 ${TARGET_FPS} fps${zoom}`;
      }
      gaps.length = 0;
      start = t;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
