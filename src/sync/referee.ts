import { botAction } from '../engine/ai';
import { act, timeLimit, timeoutAction } from '../engine/engine';
import type { Action, ActionResult, GameState } from '../engine/types';

export interface RefereeOptions {
  /** AI가 한 번 움직이기 전 기다리는 시간 */
  botDelay: number;
  /** 사람 차례 시간 제한을 쓸지 */
  timers: boolean;
  /** 사람 차례 시간 제한을 이만큼 늘린다 (살아 있는 판은 연출이 길어서) */
  extraMs?: number;
}

/**
 * 판을 쥐고 있는 심판 (혼자 하기·방장 기기에서만 돈다).
 * - AI 차례, 끊긴 사람 차례는 AI가 대신 둔다.
 * - 사람이 시간 안에 안 고르면 자동으로 굴리거나 "안 사기"를 한다.
 */
export class Referee {
  deadline = 0;
  private timer: ReturnType<typeof setTimeout> | null = null;
  private stopped = false;

  constructor(
    public state: GameState,
    private onChange: (s: GameState) => void,
    private isAway: (seat: number) => boolean,
    private opts: RefereeOptions,
  ) {
    this.schedule();
  }

  apply(seat: number, action: Action): ActionResult {
    const r = act(this.state, seat, action);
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

  /** 끊긴 사람이 생기거나 돌아왔을 때 다시 계산 */
  refresh() {
    this.schedule();
  }

  stop() {
    this.stopped = true;
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
  }

  private schedule() {
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
    this.deadline = 0;
    if (this.stopped) return;
    const pend = this.state.pending;
    if (!pend || this.state.winner) return;
    const seat = pend.actor;
    const seq = this.state.seq;
    const p = this.state.players[seat];
    if (p.bot || this.isAway(seat)) {
      // 주사위·이동 연출을 볼 수 있게 조금 기다린다
      const extra = this.state.events.some((e) => e.type === 'dice' || e.type === 'chance' || e.type === 'move') ? 1.4 : 1;
      this.timer = setTimeout(() => {
        if (this.state.seq !== seq) return;
        this.apply(seat, botAction(this.state, seat, p.botLevel ?? 2));
      }, this.opts.botDelay * extra);
      return;
    }
    if (!this.opts.timers) return;
    const ms = timeLimit(pend) + (this.opts.extraMs ?? 0);
    this.deadline = Date.now() + ms;
    this.timer = setTimeout(() => {
      if (this.state.seq !== seq) return;
      const a = timeoutAction(this.state);
      if (a) this.apply(seat, a);
    }, ms);
  }
}
