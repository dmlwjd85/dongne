/* 사계절: 5턴마다 한 계절 (1~5턴 봄 · 6~10 여름 · 11~15 가을 · 16~20 겨울, 그 뒤 다시 봄)
 * 규칙은 그대로이고 화면만 바뀐다: 판 색감(body[data-season]) + 날씨 알갱이(캔버스) + 바뀔 때 알림 카드. */

export const SEASON_TURNS = 5;

export interface Season {
  key: 'spring' | 'summer' | 'autumn' | 'winter';
  name: string;
  han: string;
  note: string;
}

export const SEASONS: Season[] = [
  { key: 'spring', name: '봄', han: '春', note: '면천 진달래가 피고 벚꽃이 흩날려요' },
  { key: 'summer', name: '여름', han: '夏', note: '장맛비가 시원하게 내려요' },
  { key: 'autumn', name: '가을', han: '秋', note: '해나루쌀 들판이 황금빛으로 물들어요' },
  { key: 'winter', name: '겨울', han: '冬', note: '하얀 눈이 소복이, 왜목 해돋이 보러 가요' },
];

/** 몇 번째 턴(1부터)이 어느 계절인가 */
export function seasonOf(round: number): number {
  return Math.floor((Math.max(1, round) - 1) / SEASON_TURNS) % SEASONS.length;
}

/** 그 계절이 이번 판에서 몇 턴부터 몇 턴까지인가 */
export function seasonSpan(round: number): [number, number] {
  const a = Math.floor((Math.max(1, round) - 1) / SEASON_TURNS) * SEASON_TURNS + 1;
  return [a, a + SEASON_TURNS - 1];
}

// ---------------------------------------------------------------- 날씨 알갱이
interface Bit {
  x: number;
  y: number;
  vx: number;
  vy: number;
  r: number;
  a: number;
  spin: number;
  ph: number;
  c: string;
}

const COUNT = { spring: 42, summer: 110, autumn: 34, winter: 95 } as const;
const LEAF = ['#d9682c', '#e89a2e', '#b8442a', '#c97a1e', '#e5b54a'];
const PETAL = ['#f7c6d6', '#fbd9e4', '#f2b3c8', '#fff0f4'];

export class Weather {
  private cv: HTMLCanvasElement;
  private g: CanvasRenderingContext2D | null;
  private bits: Bit[] = [];
  private kind: Season['key'] | null = null;
  private raf = 0;
  private last = 0;
  private w = 0;
  private h = 0;
  private held = false;
  private lite = false;

  constructor(host: HTMLElement) {
    this.cv = document.createElement('canvas');
    this.cv.id = 'weather';
    this.cv.setAttribute('aria-hidden', 'true');
    host.appendChild(this.cv);
    this.g = this.cv.getContext('2d');
    new ResizeObserver(() => this.size()).observe(host);
    document.addEventListener('visibilitychange', () => (document.hidden ? this.stop() : this.go()));
    this.size();
  }

  private size(): void {
    const r = this.cv.parentElement!.getBoundingClientRect();
    // 가볍게: 알갱이는 작고 부드러워서 낮은 해상도로 그려 늘여 써도 티가 안 난다 (캔버스 화소를 1/3 수준으로)
    const dpr = this.lite ? 0.6 : Math.min(1.5, devicePixelRatio || 1);
    this.w = r.width;
    this.h = r.height;
    this.cv.width = Math.max(1, Math.round(r.width * dpr));
    this.cv.height = Math.max(1, Math.round(r.height * dpr));
    this.g?.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  /** 잠시 멈춤 동안 날씨도 멈춘다 */
  hold(on: boolean): void {
    this.held = on;
    if (on) this.stop();
    else this.go();
  }

  /** 가벼운 화면 모드: 알갱이 수를 줄이고, 캔버스를 작게, 1초에 30번만 그린다 */
  setLite(on: boolean): void {
    if (on === this.lite) return;
    this.lite = on;
    this.size();
    if (this.kind) this.fill();
  }

  private fill(): void {
    const k = this.kind!;
    const n = Math.round(COUNT[k] * Math.min(1.3, Math.max(0.5, (this.w * this.h) / (1300 * 850))) * (this.lite ? 0.45 : 1));
    this.bits = Array.from({ length: n }, () => this.spawn(true));
  }

  set(kind: Season['key']): void {
    if (kind === this.kind) return;
    this.kind = kind;
    this.fill();
    this.go();
  }

  private spawn(anywhere: boolean): Bit {
    const k = this.kind!;
    const x = Math.random() * (this.w + 120) - 60;
    const y = anywhere ? Math.random() * this.h : -20 - Math.random() * 60;
    const rnd = (a: number, b: number) => a + Math.random() * (b - a);
    if (k === 'summer') return { x, y, vx: -60, vy: rnd(620, 820), r: rnd(10, 18), a: rnd(0.18, 0.38), spin: 0, ph: 0, c: '#cfe3f5' };
    if (k === 'winter') return { x, y, vx: rnd(-14, 14), vy: rnd(28, 70), r: rnd(1.4, 3.6), a: rnd(0.55, 0.95), spin: 0, ph: rnd(0, 6.28), c: '#ffffff' };
    if (k === 'autumn') return { x, y, vx: rnd(-30, 10), vy: rnd(40, 80), r: rnd(6, 10), a: rnd(0.75, 0.95), spin: rnd(-2, 2), ph: rnd(0, 6.28), c: LEAF[Math.floor(Math.random() * LEAF.length)] };
    return { x, y, vx: rnd(10, 40), vy: rnd(30, 60), r: rnd(4, 7), a: rnd(0.7, 0.95), spin: rnd(-2.5, 2.5), ph: rnd(0, 6.28), c: PETAL[Math.floor(Math.random() * PETAL.length)] };
  }

  private go(): void {
    if (this.raf || this.held || !this.kind || document.hidden || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    this.last = performance.now();
    const tick = (t: number) => {
      this.raf = requestAnimationFrame(tick);
      // 날씨는 1초에 30번만 그린다: 화면 전체 캔버스를 매 프레임 올리는 값이 휴대폰에서 컸다
      if (t - this.last < 30) return;
      const dt = Math.min(0.05, (t - this.last) / 1000);
      this.last = t;
      this.step(dt, t / 1000);
    };
    this.raf = requestAnimationFrame(tick);
  }

  private stop(): void {
    cancelAnimationFrame(this.raf);
    this.raf = 0;
  }

  private step(dt: number, t: number): void {
    const g = this.g;
    if (!g) return;
    g.clearRect(0, 0, this.w, this.h);
    const k = this.kind;
    for (let i = 0; i < this.bits.length; i += 1) {
      const b = this.bits[i];
      const sway = k === 'summer' ? 0 : Math.sin(t * 1.3 + b.ph) * (k === 'winter' ? 12 : 26);
      b.x += (b.vx + sway) * dt;
      b.y += b.vy * dt;
      b.ph += b.spin * dt;
      if (b.y > this.h + 24 || b.x < -80 || b.x > this.w + 80) {
        this.bits[i] = this.spawn(false);
        continue;
      }
      g.globalAlpha = b.a;
      if (k === 'summer') {
        g.strokeStyle = b.c;
        g.lineWidth = 1.2;
        g.beginPath();
        g.moveTo(b.x, b.y);
        g.lineTo(b.x + b.vx * 0.02, b.y + b.r);
        g.stroke();
      } else if (k === 'winter') {
        g.fillStyle = b.c;
        g.beginPath();
        g.arc(b.x, b.y, b.r, 0, Math.PI * 2);
        g.fill();
      } else {
        // 꽃잎·잎사귀: 빙글 도는 타원 (돌면서 얇아졌다 넓어졌다)
        g.save();
        g.translate(b.x, b.y);
        g.rotate(b.ph);
        g.scale(1, 0.45 + 0.4 * Math.abs(Math.sin(b.ph * 1.7)));
        g.fillStyle = b.c;
        g.beginPath();
        if (k === 'autumn') {
          g.moveTo(0, -b.r);
          g.quadraticCurveTo(b.r * 0.9, 0, 0, b.r);
          g.quadraticCurveTo(-b.r * 0.9, 0, 0, -b.r);
        } else g.ellipse(0, 0, b.r, b.r * 0.62, 0, 0, Math.PI * 2);
        g.fill();
        g.restore();
      }
    }
    g.globalAlpha = 1;
  }
}
