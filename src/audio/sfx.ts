import type { GameEvent } from '../engine/types';

/** 효과음 이름 (public/sfx/*.mp3, 모두 CC0 실제 녹음·짧은 소리) */
export type SfxName =
  | 'dice' | 'step' | 'coin' | 'pay' | 'buy' | 'build' | 'landmark' | 'card'
  | 'drum' | 'island' | 'bankrupt' | 'ask' | 'deal' | 'click' | 'tick' | 'win';

export const SFX_NAMES: SfxName[] = ['dice', 'step', 'coin', 'pay', 'buy', 'build', 'landmark', 'card', 'drum', 'island', 'bankrupt', 'ask', 'deal', 'click', 'tick', 'win'];

/** 사건 → 소리 (말소리 없음) */
export function soundsFor(events: GameEvent[]): SfxName[] {
  const out: SfxName[] = [];
  for (const e of events) {
    switch (e.type) {
      case 'dice': out.push('dice'); break;
      case 'move': out.push('step'); break;
      case 'salary': case 'taxPool': out.push('coin'); break;
      case 'buy': out.push('buy'); break;
      case 'build': out.push(e.level === 3 ? 'landmark' : 'build'); break; // 3 = 신도시(마지막 단계)
      case 'toll': case 'pay': case 'sell': out.push('pay'); break;
      case 'chance': out.push('card'); break;
      case 'festival': out.push('drum'); break;
      case 'island': out.push('island'); break;
      case 'bankrupt': out.push('bankrupt'); break;
      case 'tradeAsk': case 'tradeCounter': case 'saleOpen': case 'saleRace': out.push('ask'); break;
      case 'tradeDone': out.push('deal'); break;
      case 'win': out.push('win'); break;
      default: break;
    }
  }
  // 같은 소리가 한꺼번에 여러 번 나지 않게
  return [...new Set(out)];
}

const KEY = 'dongne-sound';

export class Sfx {
  private cache = new Map<SfxName, HTMLAudioElement>();
  private lastSeq = -1;
  on: boolean;

  constructor(private base: string) {
    let v: string | null = null;
    try {
      v = localStorage.getItem(KEY);
    } catch {
      /* */
    }
    this.on = v !== 'off';
  }

  toggle() {
    this.on = !this.on;
    try {
      localStorage.setItem(KEY, this.on ? 'on' : 'off');
    } catch {
      /* */
    }
  }

  play(name: SfxName, delay = 0) {
    if (!this.on || typeof Audio === 'undefined') return;
    let a = this.cache.get(name);
    if (!a) {
      a = new Audio(`${this.base}sfx/${name}.mp3`);
      a.preload = 'auto';
      this.cache.set(name, a);
    }
    const node = a.cloneNode() as HTMLAudioElement;
    node.volume = name === 'tick' ? 0.4 : 0.8;
    const go = () => void node.play().catch(() => {});
    if (delay) setTimeout(go, delay);
    else go();
  }

  /**
   * 도착 연출 효과음 자리 (아직 소리 파일이 없어 비워 둠).
   * 소리가 생기면 여기서 this.play(...) 만 부르면 된다.
   */
  arrive(): void {
    /* 소리 자리 */
  }

  /**
   * 구매 연출(도장 쾅·폭죽) 효과음 자리. level 0 땅 · 1 한옥 · 2 아파트 · 3 신도시.
   * 단계가 높을수록 더 큰 소리를 붙일 수 있게 level 을 받는다.
   */
  stamp(_level: number): void {
    /* 소리 자리 */
  }

  /** 새 판 상태가 오면 그 사이 사건 소리를 낸다 (같은 사건은 한 번만) */
  events(seq: number, events: GameEvent[]) {
    if (seq === this.lastSeq) return;
    const first = this.lastSeq < 0;
    this.lastSeq = seq;
    if (first) return;
    soundsFor(events).forEach((n, i) => {
      if (n === 'drum') [0, 260, 520].forEach((d) => this.play('drum', i * 120 + d));
      else this.play(n, i * 140);
    });
  }
}
