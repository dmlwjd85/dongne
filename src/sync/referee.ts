import { botAction, saleBidOf, saleWant } from '../engine/ai';
import { actLive, timeLimit, timeoutAction } from '../engine/engine';
import type { Action, ActionResult, GameState } from '../engine/types';

/** 온라인에서 마감 직전에 누른 답이 도착할 틈 */
const SALE_LATE_MS = 600;

export interface RefereeOptions {
  /** AI가 한 번 움직이기 전 기다리는 시간 */
  botDelay: number;
  /** 사람 차례 시간 제한을 쓸지 */
  timers: boolean;
  /**
   * 턴 맞추기: 이 판(seq)의 연출이 모든 화면에서 끝났는지. 끝나기 전에는 AI도 두지 않고 시간 제한도 세지 않는다.
   * 끝났다고 알게 되면 방이 refresh()를 부른다.
   */
  gate?: (seq: number) => boolean;
  /** 턴 맞추기를 쓸 때 AI가 두기 전 기다리는 시간 (연출은 이미 다 끝났으니 짧게) */
  gatedBotDelay?: number;
  /** 일시적으로 접속이 끊긴 사람. 일반 AI의 전략은 쓰지 않는다. */
  away?: (seat: number) => boolean;
}

/**
 * 판을 쥐고 있는 심판 (혼자 하기·방장 기기에서만 돈다).
 * - 연결이 끊긴 사람은 기본 이동만 한다. 매매 제안에 대한 답변은 마감까지 기다린다.
 * - 사람이 시간 안에 안 고르면 자동으로 굴리거나 "안 사기"를 한다.
 * - 출발선 땅 팔기는 여러 사람이 동시에 답한다. 답을 모았다가 모두 답하거나 시간이 다 되면 한 번에 처리한다.
 */
export class Referee {
  deadline = 0;
  private timer: ReturnType<typeof setTimeout> | null = null;
  private stopped = false;
  private frozen = false;
  private substitute: ReturnType<typeof setTimeout> | null = null;
  /** 땅 팔기에서 지금 판에 모인 답 (먼저 누른 차례)과 마감 시각 */
  private sale: { seq: number; end: number; replies: Map<number, number> } = { seq: -1, end: 0, replies: new Map() };

  constructor(
    public state: GameState,
    private onChange: (s: GameState) => void,
    private opts: RefereeOptions,
    resumeDeadline = 0,
  ) {
    this.schedule(resumeDeadline);
  }

  apply(seat: number, action: Action): ActionResult {
    if (action.type === 'saleAnswers' || action.type === 'saleBids') return { ok: false, error: '한 사람씩 답해 주세요.' };
    if (this.frozen || this.stopped || (this.opts.gate && !this.opts.gate(this.state.seq)))
      return { ok: false, error: '아직 선택할 수 없어요.' };
    const pend = this.state.pending;
    if (pend?.kind === 'saleAsk' || pend?.kind === 'saleBid') return this.reply(seat, action);
    if (this.deadline && Date.now() >= this.deadline)
      return { ok: false, error: '선택 시간이 끝났어요.' };
    return this.commit(seat, action);
  }

  private commit(seat: number, action: Action): ActionResult {
    const r = actLive(this.state, seat, action);
    if (r.ok) {
      this.state = r.state;
      this.schedule();
      this.onChange(r.state);
    }
    return r;
  }

  private reply(seat: number, action: Action): ActionResult {
    const pend = this.state.pending;
    if (pend?.kind !== 'saleAsk' && pend?.kind !== 'saleBid') return { ok: false, error: '땅 팔기가 끝났어요.' };
    if (!pend.buyers.includes(seat)) return { ok: false, error: '이번 땅은 살 수 없어요.' };
    if (action.type !== (pend.kind === 'saleAsk' ? 'saleWant' : 'saleBid')) return { ok: false, error: '매입할지 골라 주세요.' };
    if (this.sale.seq !== this.state.seq) this.sale = { seq: this.state.seq, end: 0, replies: new Map() };
    if (!this.sale.replies.has(seat)) this.sale.replies.set(seat, action.type === 'saleWant' ? Number(action.yes) : action.type === 'saleBid' ? action.price : 0);
    if (this.salePeople().every((i) => this.sale.replies.has(i))) this.closeSale();
    return { ok: true, state: this.state };
  }

  /** 답을 기다릴 사람 자리. 연결이 끊긴 사람도 마감까지 기다리고 대신 사지 않는다 */
  private salePeople(): number[] {
    const pend = this.state.pending;
    if (pend?.kind !== 'saleAsk' && pend?.kind !== 'saleBid') return [];
    return pend.buyers.filter((i) => !this.state.players[i].bot);
  }

  private closeSale() {
    const pend = this.state.pending;
    if (pend?.kind !== 'saleAsk' && pend?.kind !== 'saleBid') return;
    const replies = this.sale.seq === this.state.seq ? this.sale.replies : new Map<number, number>();
    const people = this.salePeople();
    if (pend.kind === 'saleAsk') {
      const yes = [...replies].filter(([, v]) => v > 0).map(([i]) => i);
      for (const i of pend.buyers) if (!replies.has(i) && !people.includes(i) && saleWant(this.state, i)) yes.push(i);
      this.commit(pend.actor, { type: 'saleAnswers', yes });
      return;
    }
    const bids = pend.buyers.map((i) => ({ seat: i, price: replies.get(i) ?? (people.includes(i) ? pend.price : saleBidOf(this.state, i)) }));
    this.commit(pend.actor, { type: 'saleBids', bids });
  }

  reset(state: GameState) {
    this.state = state;
    this.schedule();
    this.onChange(state);
  }

  /** 같은 선택에서 접속 신호가 와도 진행 중인 30초 시계를 재시작하지 않는다. */
  refresh() {
    if (this.frozen) return;
    if (this.timer === null && this.substitute === null) this.schedule();
    else this.updateSubstitute();
  }

  private cancelSubstitute() {
    if (this.substitute !== null) clearTimeout(this.substitute);
    this.substitute = null;
  }

  private updateSubstitute() {
    const p = this.state.pending;
    if (this.stopped || !p || this.state.winner || this.state.players[p.actor].bot
        || !this.opts.away?.(p.actor) || p.kind === 'tradeOwner' || p.kind === 'tradeBuyer'
        || p.kind === 'saleAsk' || p.kind === 'saleBid'
        || (this.opts.gate && !this.opts.gate(this.state.seq))) {
      this.cancelSubstitute();
      return;
    }
    if (this.substitute !== null) return;
    const seq = this.state.seq;
    // A short grace period absorbs tab reloads. A returning player keeps the original clock.
    this.substitute = setTimeout(() => {
      this.substitute = null;
      if (this.stopped || this.state.seq !== seq || !this.opts.away?.(p.actor)) return;
      const a = timeoutAction(this.state);
      if (a) this.apply(p.actor, a);
    }, 2500);
  }

  /** Pause the current decision without discarding bids or changing its seq. */
  freeze() {
    const left = this.deadline ? Math.max(1, this.deadline - Date.now()) : 0;
    this.frozen = true;
    this.cancelSubstitute();
    if (this.timer !== null) clearTimeout(this.timer);
    this.timer = null;
    this.deadline = 0;
    return left;
  }

  thaw(left: number) {
    if (!this.frozen || this.stopped) return;
    this.frozen = false;
    this.sale.end = 0;
    this.schedule(left ? Date.now() + left : 0);
  }

  stop() {
    this.cancelSubstitute();
    this.stopped = true;
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
  }

  private schedule(resumeDeadline = 0) {
    this.cancelSubstitute();
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
    this.deadline = 0;
    if (this.stopped || this.frozen) return;
    const pend = this.state.pending;
    if (!pend || this.state.winner) return;
    const seat = pend.actor;
    const seq = this.state.seq;
    const p = this.state.players[seat];
    const gate = this.opts.gate;
    if (gate && !gate(seq)) return; // 아직 연출 중인 화면이 있다
    const botDelay = gate ? (this.opts.gatedBotDelay ?? this.opts.botDelay) : this.opts.botDelay;
    if (pend.kind === 'saleAsk' || pend.kind === 'saleBid') {
      // 접속 신호가 올 때마다 다시 불려도 마감은 처음 정한 때 그대로다
      if (this.sale.seq !== seq) this.sale = { seq, end: 0, replies: new Map() };
      const people = this.salePeople().filter((i) => !this.sale.replies.has(i));
      if (people.length && !this.opts.timers) return;
      if (!this.sale.end) this.sale.end = people.length && resumeDeadline > 0 ? Math.min(resumeDeadline, Date.now() + timeLimit(pend)) : Date.now() + (people.length ? timeLimit(pend) : botDelay * 1.6);
      this.deadline = people.length ? this.sale.end : 0;
      this.timer = setTimeout(() => {
        if (this.state.seq === seq) this.closeSale();
      }, Math.max(0, this.sale.end - Date.now()) + (gate && people.length ? SALE_LATE_MS : 0));
      return;
    }
    if (p.bot) {
      // 주사위·이동 연출을 볼 수 있게 조금 기다린다
      const extra = this.state.events.some((e) => e.type === 'dice' || e.type === 'chance' || e.type === 'move') ? 1.4 : 1;
      this.timer = setTimeout(() => {
        if (this.state.seq !== seq) return;
        this.apply(seat, botAction(this.state, seat, p.botLevel ?? 2));
      }, botDelay * extra);
      return;
    }
    this.updateSubstitute();
    if (!this.opts.timers) return;
    // 방장이 새로고침해도 이미 공개한 마감 시각을 유지한다.
    const now = Date.now();
    const limit = now + timeLimit(pend);
    this.deadline = resumeDeadline > 0 ? Math.min(resumeDeadline, limit) : limit;
    this.timer = setTimeout(() => {
      if (this.state.seq !== seq) return;
      const a = timeoutAction(this.state);
      if (a) this.commit(seat, a);
    }, Math.max(0, this.deadline - now));
  }
}
