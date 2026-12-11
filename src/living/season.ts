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
  { key: 'summer', name: '여름', han: '夏', note: '쨍쨍한 햇살에 바다가 반짝여요' },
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

// '화면 연출: 화려하게'에서만 보인다(가볍게에서는 캔버스를 숨김). "살짝씩 흩날리게"(2026-12-11) → 알갱이는 적게
const COUNT = { spring: 24, summer: 12, autumn: 18, winter: 46 } as const;
const LEAF = ['#d23b1f', '#e4572e', '#c4321c', '#ef7d2d', '#e8a33a'];
const PETAL = ['#f7c6d6', '#fbd9e4', '#f2b3c8', '#fff0f4'];

/** 단풍잎 모양(반지름 1): 잎 다섯 갈래에 작은 톱니, 아래에 잎자루 */
const MAPLE = (() => {
  const pt = (deg: number, r: number) => [Math.sin((deg * Math.PI) / 180) * r, -Math.cos((deg * Math.PI) / 180) * r];
  const lobes: [number, number][] = [[-118, 0.62], [-58, 0.92], [0, 1], [58, 0.92], [118, 0.62]];
  const pts: number[][] = [pt(-160, 0.22)];
  lobes.forEach(([a, len], k) => {
    pts.push(pt(a - 16, len * 0.55), pt(a - 7, len * 0.72), pt(a, len), pt(a + 7, len * 0.72), pt(a + 16, len * 0.55));
    if (k < lobes.length - 1) pts.push(pt((a + lobes[k + 1][0]) / 2, 0.3));
  });
  pts.push(pt(160, 0.22), [0.05, 0.25], [0.05, 0.62], [-0.05, 0.62], [-0.05, 0.25]);
  return pts;
})();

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
    const dpr = Math.min(1.5, devicePixelRatio || 1);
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

  set(kind: Season['key']): void {
    if (kind === this.kind) return;
    this.kind = kind;
    const n = Math.round(COUNT[kind] * Math.min(1.3, Math.max(0.5, (this.w * this.h) / (1300 * 850))));
    this.bits = Array.from({ length: n }, () => this.spawn(true));
    this.go();
  }

  private spawn(anywhere: boolean): Bit {
    const k = this.kind!;
    const x = Math.random() * (this.w + 120) - 60;
    const y = anywhere ? Math.random() * this.h : -20 - Math.random() * 60;
    const rnd = (a: number, b: number) => a + Math.random() * (b - a);
    // 여름: 비 대신 햇살 속에 반짝이는 빛 알갱이가 천천히 떠다닌다(해는 화면 위 귀퉁이에 따로 그림)
    if (k === 'summer') return { x, y: anywhere ? y : this.h + 20, vx: rnd(-8, 8), vy: -rnd(10, 22), r: rnd(2, 4.5), a: rnd(0.35, 0.7), spin: 0, ph: rnd(0, 6.28), c: '#fff6c8' };
    if (k === 'winter') return { x, y, vx: rnd(-14, 14), vy: rnd(28, 70), r: rnd(1.4, 3.6), a: rnd(0.55, 0.95), spin: 0, ph: rnd(0, 6.28), c: '#ffffff' };
    if (k === 'autumn') return { x, y, vx: rnd(-30, 10), vy: rnd(40, 80), r: rnd(9, 14), a: rnd(0.75, 0.95), spin: rnd(-2, 2), ph: rnd(0, 6.28), c: LEAF[Math.floor(Math.random() * LEAF.length)] };
    return { x, y, vx: rnd(10, 40), vy: rnd(30, 60), r: rnd(4, 7), a: rnd(0.7, 0.95), spin: rnd(-2.5, 2.5), ph: rnd(0, 6.28), c: PETAL[Math.floor(Math.random() * PETAL.length)] };
  }

  private go(): void {
    // 화면 가볍게: 화면 전체 캔버스를 매번 올리는 날씨는 그리지 않는다
    if (document.documentElement.classList.contains('lite')) { this.g?.clearRect(0, 0, this.w, this.h); return; }
    if (this.raf || this.held || !this.kind || document.hidden || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    this.last = performance.now();
    const tick = (t: number) => {
      if (document.documentElement.classList.contains('lite')) { this.stop(); this.g?.clearRect(0, 0, this.w, this.h); return; }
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
    if (k === 'summer') this.sun(g, t);
    for (let i = 0; i < this.bits.length; i += 1) {
      const b = this.bits[i];
      const sway = Math.sin(t * 1.3 + b.ph) * (k === 'winter' ? 12 : k === 'summer' ? 6 : 26);
      b.x += (b.vx + sway) * dt;
      b.y += b.vy * dt;
      b.ph += b.spin * dt;
      if (b.y > this.h + 24 || b.y < -40 || b.x < -80 || b.x > this.w + 80) {
        this.bits[i] = this.spawn(false);
        continue;
      }
      g.globalAlpha = b.a;
      if (k === 'summer') {
        // 반짝임: 밝기가 천천히 오르내리는 작은 십자 빛
        g.globalAlpha = b.a * (0.45 + 0.55 * Math.abs(Math.sin(t * 1.6 + b.ph)));
        g.fillStyle = b.c;
        g.beginPath();
        g.arc(b.x, b.y, b.r * 0.55, 0, Math.PI * 2);
        g.fill();
        g.fillRect(b.x - b.r * 1.6, b.y - 0.6, b.r * 3.2, 1.2);
        g.fillRect(b.x - 0.6, b.y - b.r * 1.6, 1.2, b.r * 3.2);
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
        if (k === 'autumn') MAPLE.forEach(([px, py], j) => (j ? g.lineTo(px * b.r, py * b.r) : g.moveTo(px * b.r, py * b.r)));
        else g.ellipse(0, 0, b.r, b.r * 0.62, 0, 0, Math.PI * 2);
        g.fill();
        g.restore();
      }
    }
    g.globalAlpha = 1;
  }

  /** 여름 해: 화면 오른쪽 위 귀퉁이에 쨍쨍한 해와 천천히 도는 햇살 (미리 그려 둔 그림을 돌려서 얹기만 한다) */
  private sunImg: HTMLCanvasElement | null = null;
  private sun(g: CanvasRenderingContext2D, t: number): void {
    const R = Math.round(Math.min(260, Math.max(150, Math.min(this.w, this.h) * 0.32)));
    if (!this.sunImg || this.sunImg.width !== R * 2) {
      const c = document.createElement('canvas');
      c.width = c.height = R * 2;
      const s = c.getContext('2d')!;
      s.translate(R, R);
      for (let i = 0; i < 12; i += 1) {
        s.rotate(Math.PI / 6);
        const gr = s.createLinearGradient(0, 0, R, 0);
        gr.addColorStop(0, 'rgba(255,236,160,.55)');
        gr.addColorStop(1, 'rgba(255,236,160,0)');
        s.fillStyle = gr;
        s.beginPath();
        s.moveTo(0, 0);
        s.lineTo(R, -R * (i % 2 ? 0.07 : 0.11));
        s.lineTo(R, R * (i % 2 ? 0.07 : 0.11));
        s.fill();
      }
      const glow = s.createRadialGradient(0, 0, 0, 0, 0, R);
      glow.addColorStop(0, 'rgba(255,250,220,.95)');
      glow.addColorStop(0.16, 'rgba(255,226,120,.9)');
      glow.addColorStop(0.34, 'rgba(255,205,90,.32)');
      glow.addColorStop(1, 'rgba(255,200,90,0)');
      s.fillStyle = glow;
      s.beginPath();
      s.arc(0, 0, R, 0, Math.PI * 2);
      s.fill();
      this.sunImg = c;
    }
    // 오른쪽 위 귀퉁이의 상대 정보 칸을 가리지 않게 그 왼쪽, 화면 위 끝에 걸친다
    const cx = this.w - Math.min(270, this.w * 0.3), cy = R * 0.1;
    g.save();
    g.translate(cx, cy);
    g.rotate(t * 0.05);
    g.globalAlpha = 0.78 + 0.12 * Math.sin(t * 0.9);
    g.drawImage(this.sunImg, -R, -R);
    g.restore();
  }
}
