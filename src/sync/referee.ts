import { botAction } from '../engine/ai';
import { actLive, timeLimit, timeoutAction } from '../engine/engine';
import type { Action, ActionResult, GameState } from '../engine/types';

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
 */
export class Referee {
  deadline = 0;
  private timer: ReturnType<typeof setTimeout> | null = null;
  private stopped = false;
  private substitute: ReturnType<typeof setTimeout> | null = null;

  constructor(
    public state: GameState,
    private onChange: (s: GameState) => void,
    private opts: RefereeOptions,
    resumeDeadline = 0,
  ) {
    this.schedule(resumeDeadline);
  }

  apply(seat: number, action: Action): ActionResult {
    if (this.stopped || (this.opts.gate && !this.opts.gate(this.state.seq)))
      return { ok: false, error: '아직 선택할 수 없어요.' };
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

  reset(state: GameState) {
    this.state = state;
    this.schedule();
    this.onChange(state);
  }

  /** 같은 선택에서 접속 신호가 와도 진행 중인 30초 시계를 재시작하지 않는다. */
  refresh() {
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
    if (this.stopped) return;
    const pend = this.state.pending;
    if (!pend || this.state.winner) return;
    const seat = pend.actor;
    const seq = this.state.seq;
    const p = this.state.players[seat];
    const gate = this.opts.gate;
    if (gate && !gate(seq)) return; // 아직 연출 중인 화면이 있다
    const botDelay = gate ? (this.opts.gatedBotDelay ?? this.opts.botDelay) : this.opts.botDelay;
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
