// 차례 표시: 지금 차례인 말 머리 위의 금빛 화살표와 발밑 금빛 고리 (선생님 "차례가 된 캐릭터는 잘 보이게 표시해줘", 2026-12-14).
//
// 표시가 붙을 자리만 여기서 정한다. 그리는 일은 app.js(makePawns)와 app.css(.pawn .mk, .pawn .rg)가 한다.
// 규칙 엔진은 차례를 끝내는 행동을 받는 순간 turn을 다음 사람으로 넘긴다. 하지만 화면은 그 행동의 연출
// (주사위, 걷기, 도착, 통행료)을 이제 막 보여 주는 중이다. 그동안 표시가 다음 사람에게 먼저 가 있으면
// 걷고 있는 말이 차례가 아닌 것처럼 보인다. 그래서 연출이 도는 동안에는 그 행동 직전 차례였던 사람에게 둔다.

export interface TurnLike {
  turn: number;
  winner?: unknown;
}

/** 표시를 붙일 자리 번호. 없으면 -1. hold는 연출이 도는 동안 붙잡아 둔 자리(없으면 null). */
export function turnSeat(s: TurnLike | null | undefined, hold: number | null = null): number {
  if (!s) return -1;
  if (hold !== null && hold >= 0) return hold;
  return s.winner ? -1 : s.turn;
}

/** 한 행동의 연출이 시작될 때 붙잡아 둘 자리: 그 행동 직전의 차례. 이미 끝난 판이면 붙잡지 않는다. */
export function holdSeat(prev: TurnLike | null | undefined): number | null {
  return prev && !prev.winner ? prev.turn : null;
}

/** 머리 위 화살표와 발밑 고리. 말 조각(.pawn) 안에 넣는다. 차례가 아닐 때는 CSS가 감춘다. */
export const TURN_RING_HTML = '<div class="rg"></div>';
export const TURN_ARROW_HTML =
  '<div class="mk" aria-hidden="true"><svg viewBox="-5 -5 54 50"><path class="o" d="M22 38 4 16h10V4h16v12h10z"/><path class="f" d="M22 38 4 16h10V4h16v12h10z"/></svg></div>';
