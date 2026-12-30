import { frameStats, missedFrames, refreshHz, targetFps } from './frame-rate';
import { lossCount } from './canvas-care';
import { watchTouch } from './touch-meter';
/* 약한 기기에서 무거운 연출을 끄는 '화면 가볍게' 모드를 화면 코드보다 먼저 켠다 (app.js는 window.GFX로 읽는다) */
import { tablet, phone, setGfx, cycleGfx, gfxLabel, initGfx, isLite, onGfxChange, fastRes, resLabel, switchRes, motion, inMotion, motionTier, onTierChange } from '../gfx';

(window as unknown as { GFX: unknown }).GFX = { tablet: tablet || phone || fastRes, phone, isLite, cycleGfx, gfxLabel, onGfxChange, fastRes, resLabel, switchRes,
  motion, inMotion, tier: motionTier, onTierChange };
initGfx();
const quality = new URLSearchParams(location.search).get('quality');
if (quality === 'full' || quality === 'lite') setGfx(quality);

/** 그래픽 칩 이름 (알 수 있을 때만). 잠깐 만든 WebGL은 바로 돌려준다. */
function gpuName(): string {
  try {
    const gl = document.createElement('canvas').getContext('webgl');
    if (!gl) return '알 수 없음';
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const name = String(info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
    gl.getExtension('WEBGL_lose_context')?.loseContext();
    return name.slice(0, 40);
  } catch {
    return '알 수 없음';
  }
}

// ?fps=1 전용. 실제로 전환이 끝나는 시점까지 집계하고 숨겨진 탭은 제외한다.
// 선생님 기기 확인용: 지금 fps, 가장 낮았던 1초, 끊긴 장면 수, 터치한 뒤 화면과 소리가 나올 때까지, 화면 화소 수, 그리는 방식, 그래픽 칩.
if (new URLSearchParams(location.search).has('fps')) {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;left:6px;bottom:6px;z-index:9999;padding:2px 7px;border-radius:4px;font:700 13px/1.4 ui-monospace,monospace;color:#fff;background:rgb(0 0 0 / .7);pointer-events:none;white-space:pre-line';
  document.body.appendChild(el);
  let last = 0, start = 0, zoom = '', worstSecond = 0, missed = 0, hz = 0, settle = 0;
  const gaps: number[] = [];
  const rates: number[] = [];
  const touch = watchTouch();
  const gpu = gpuName();
  const dpr = devicePixelRatio || 1;
  const device = `${Math.round(screen.width * dpr)}×${Math.round(screen.height * dpr)} 화소 · 배율 ${dpr} · ${gpu}`;
  let moving: number[] | null = null;
  document.addEventListener('visibilitychange', () => {
    last = start = gaps.length = 0;
    settle = 0;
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
        // 화면 주사율은 처음 몇 초의 짧은 간격으로 정한다 (60Hz 화면이면 60).
        if (rates.length < 600) rates.push(...gaps);
        hz = refreshHz(rates) ?? hz;
        // 처음 3초(그림 불러오기)는 '가장 낮은 1초'와 끊김 수에 넣지 않는다.
        settle += 1;
        if (settle > 3 && hz) {
          worstSecond = worstSecond ? Math.min(worstSecond, stats.fps) : stats.fps;
          missed += missedFrames(gaps, hz);
        }
        const renderer = document.getElementById('stage')?.dataset.renderer ?? '-';
        el.textContent = `지금 ${stats.fps} fps · 가장 낮았던 1초 ${worstSecond || '-'} fps · 목표 ${targetFps(hz)} fps` +
          `\n끊긴 장면 ${missed}번 · 화면 ${hz || '?'}Hz · 이번 1초 최장 ${stats.worst.toFixed(1)} ms` +
          `\n${touch()}` +
          `\n${device} · 그리기 ${renderer}${tablet || phone ? ` · 덜 그리기 ${motionTier()}단계` : ''} · 그래픽 끊김 ${lossCount()}번${zoom}`;
      }
      gaps.length = 0;
      start = t;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
