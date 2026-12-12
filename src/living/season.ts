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
// '화면 연출: 화려하게'에서만 보인다. "살짝씩 흩날리게"(2026-12-11) → 알갱이는 적게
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

const MAPLE_CLIP = `polygon(${MAPLE.map(([x, y]) => `${(((x + 1) / 2) * 100).toFixed(1)}% ${(((y + 1) / 2) * 100).toFixed(1)}%`).join(',')})`;

const rnd = (a: number, b: number) => a + Math.random() * (b - a);
const pick = <T,>(a: readonly T[]) => a[Math.floor(Math.random() * a.length)];
const isLite = () => document.documentElement.classList.contains('lite');

/**
 * 날씨 알갱이(꽃잎·햇살 반짝임·단풍잎·눈).
 * 예전에는 화면 전체 캔버스를 1초에 30번 새로 그려 올렸는데, 휴대폰에서 화면 갱신 일이 3.7배로 늘었다(2026-12-12 측정).
 * 이제 알갱이마다 작은 조각을 한 번 만들고 움직임은 브라우저 애니메이션(transform·opacity)에 맡긴다:
 * 그리는 일은 처음 한 번뿐이고, 매 프레임 움직이는 일은 화면 합성 쪽에서 해서 판·게임 코드가 쉬는 동안에도 끊기지 않는다.
 * 움직임(떨어지는 빠르기·좌우 흔들림·빙글 돌기·납작해졌다 넓어지기)은 예전 캔버스 값 그대로.
 */
export class Weather {
  private box: HTMLDivElement;
  private kind: Season['key'] | null = null;
  private w = 0;
  private h = 0;
  private held = false;
  private built = '';
  private resizeT = 0;

  constructor(host: HTMLElement) {
    this.box = document.createElement('div');
    this.box.id = 'weather';
    this.box.setAttribute('aria-hidden', 'true');
    host.appendChild(this.box);
    new ResizeObserver(() => {
      clearTimeout(this.resizeT);
      this.resizeT = window.setTimeout(() => this.build(), 250);
    }).observe(host);
    // 화면 연출을 바꾸면 바로 켜고 끈다
    new MutationObserver(() => this.build()).observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
  }

  set(kind: Season['key']): void {
    if (kind === this.kind) return;
    this.kind = kind;
    this.build(true);
  }

  /** 잠시 멈춤 동안 날씨도 멈춘다 */
  hold(on: boolean): void {
    this.held = on;
    for (const a of this.box.getAnimations({ subtree: true })) {
      if (on) a.pause();
      else a.play();
    }
  }

  private clear(): void {
    this.box.replaceChildren();
    this.built = '';
  }

  private build(force = false): void {
    const off = !this.kind || isLite() || matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (off) {
      if (this.built) this.clear();
      return;
    }
    const r = this.box.parentElement!.getBoundingClientRect();
    const key = `${this.kind}`;
    // 크기가 조금 바뀐 것(주소창 접힘 등)으로는 다시 만들지 않는다
    if (!force && this.built === key && Math.abs(r.width - this.w) < 60 && Math.abs(r.height - this.h) < 60) return;
    this.w = r.width;
    this.h = r.height;
    this.clear();
    this.built = key;
    const k = this.kind!;
    const n = Math.round(COUNT[k] * Math.min(1.3, Math.max(0.5, (this.w * this.h) / (1300 * 850))));
    const frag = document.createDocumentFragment();
    if (k === 'summer') frag.appendChild(this.sun());
    for (let i = 0; i < n; i += 1) frag.appendChild(this.bit(k));
    this.box.appendChild(frag);
    if (this.held) this.hold(true);
  }

  /** 알갱이 하나: 바깥(떨어지기/떠오르기) > 흔들림 > 돌기 > 모양(납작해졌다 넓어지기·반짝임) */
  private bit(k: Season['key']): HTMLElement {
    const W = this.w, H = this.h;
    const fall = document.createElement('i');
    const sway = document.createElement('b');
    const spin = document.createElement('s');
    const shape = document.createElement('u');
    fall.className = `wb ${k}`;
    fall.append(sway);
    sway.append(spin);
    spin.append(shape);
    let vx: number, vy: number, r: number, a: number, sp: number, amp: number;
    if (k === 'summer') [vx, vy, r, a, sp, amp] = [rnd(-8, 8), -rnd(10, 22), rnd(2, 4.5), rnd(0.35, 0.7), 0, 6];
    else if (k === 'winter') [vx, vy, r, a, sp, amp] = [rnd(-14, 14), rnd(28, 70), rnd(1.4, 3.6), rnd(0.55, 0.95), 0, 12];
    else if (k === 'autumn') [vx, vy, r, a, sp, amp] = [rnd(-30, 10), rnd(40, 80), rnd(9, 14), rnd(0.75, 0.95), rnd(-2, 2), 26];
    else [vx, vy, r, a, sp, amp] = [rnd(10, 40), rnd(30, 60), rnd(4, 7), rnd(0.7, 0.95), rnd(-2.5, 2.5), 26];
    const x0 = rnd(-60, W + 60);
    const [y0, y1] = vy > 0 ? [-30, H + 30] : [H + 20, -30];
    const T = Math.abs(y1 - y0) / Math.abs(vy); // 초
    const x1 = x0 + vx * T;
    fall.style.opacity = String(a);
    const sz = k === 'summer' ? r * 3.2 : r * 2;
    shape.style.cssText = `width:${sz.toFixed(1)}px;height:${(k === 'spring' ? sz * 0.62 : sz).toFixed(1)}px;margin:${(-sz / 2).toFixed(1)}px 0 0 ${(-sz / 2).toFixed(1)}px`;
    if (k === 'spring' || k === 'autumn') shape.style.background = pick(k === 'spring' ? PETAL : LEAF);
    if (k === 'autumn') shape.style.clipPath = MAPLE_CLIP;
    const inf = { iterations: Infinity };
    fall.animate([{ transform: `translate(${x0.toFixed(0)}px,${y0}px)` }, { transform: `translate(${x1.toFixed(0)}px,${y1}px)` }], { ...inf, duration: T * 1000, delay: -Math.random() * T * 1000, easing: 'linear' });
    // 좌우 흔들림: sin(1.3t) → 한 번 왕복 2π/1.3 ≈ 4.8초
    const half = (Math.PI / 1.3) * 1000;
    sway.animate([{ transform: `translateX(${-amp}px)` }, { transform: `translateX(${amp}px)` }], { ...inf, duration: half, direction: 'alternate', easing: 'ease-in-out', delay: -Math.random() * half * 2 });
    if (sp) {
      const turn = ((Math.PI * 2) / Math.abs(sp)) * 1000;
      const d0 = Math.random() * 360, d1 = d0 + (sp > 0 ? 360 : -360);
      spin.animate([{ transform: `rotate(${d0.toFixed(0)}deg)` }, { transform: `rotate(${d1.toFixed(0)}deg)` }], { ...inf, duration: turn, easing: 'linear' });
      // 돌면서 얇아졌다 넓어졌다 (0.45 ~ 0.85)
      const fl = turn / 3.4;
      shape.animate([{ transform: 'scaleY(.85)' }, { transform: 'scaleY(.45)' }], { ...inf, duration: fl, direction: 'alternate', easing: 'ease-in-out', delay: -Math.random() * fl * 2 });
    }
    if (k === 'summer') {
      const tw = (Math.PI / 1.6) * 1000;
      shape.animate([{ opacity: 0.45 }, { opacity: 1 }], { ...inf, duration: tw, direction: 'alternate', easing: 'ease-in-out', delay: -Math.random() * tw * 2 });
    }
    return fall;
  }

  /** 여름 해: 화면 오른쪽 위 귀퉁이에 쨍쨍한 해와 천천히 도는 햇살 (한 번 그린 그림을 돌리기만 한다) */
  private sun(): HTMLElement {
    const R = Math.round(Math.min(260, Math.max(150, Math.min(this.w, this.h) * 0.32)));
    const c = document.createElement('canvas');
    c.width = c.height = R * 2;
    const s = c.getContext('2d');
    if (s) {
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
    }
    // 오른쪽 위 귀퉁이의 상대 정보 칸을 가리지 않게 그 왼쪽, 화면 위 끝에 걸친다
    const cx = this.w - Math.min(270, this.w * 0.3), cy = R * 0.1;
    const el = document.createElement('i');
    el.className = 'wsun';
    el.style.cssText = `left:${(cx - R).toFixed(0)}px;top:${(cy - R).toFixed(0)}px;width:${R * 2}px;height:${R * 2}px`;
    el.append(c);
    // 0.05 라디안/초 → 한 바퀴 약 126초, 밝기 0.66~0.90 (약 7초 주기)
    el.animate([{ transform: 'rotate(0deg)' }, { transform: 'rotate(360deg)' }], { duration: 125664, iterations: Infinity, easing: 'linear' });
    c.animate([{ opacity: 0.66 }, { opacity: 0.9 }], { duration: 3491, iterations: Infinity, direction: 'alternate', easing: 'ease-in-out' });
    return el;
  }
}
