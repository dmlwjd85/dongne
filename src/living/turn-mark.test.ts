import { expect, it } from 'vitest';
import { holdSeat, turnSeat, TURN_ARROW_HTML, TURN_RING_HTML } from './turn-mark';

it('marks the player whose turn it is', () => {
  expect(turnSeat({ turn: 2 })).toBe(2);
  expect(turnSeat({ turn: 0, winner: null })).toBe(0);
});

it('marks nobody before a game starts or after it ends', () => {
  expect(turnSeat(null)).toBe(-1);
  expect(turnSeat(undefined)).toBe(-1);
  expect(turnSeat({ turn: 1, winner: { seats: [1] } })).toBe(-1);
});

it('keeps the mark on the acting player while their move is still being shown', () => {
  // 규칙 엔진은 이미 다음 사람(1)으로 넘겼지만, 화면에서는 0번 말이 아직 걷는 중이다
  const prev = { turn: 0 };
  const next = { turn: 1 };
  const hold = holdSeat(prev);
  expect(hold).toBe(0);
  expect(turnSeat(next, hold)).toBe(0);
  expect(turnSeat(next, null)).toBe(1);
});

it('keeps the mark on the winner-to-be until their last move has been shown', () => {
  const prev = { turn: 3 };
  const next = { turn: 3, winner: { seats: [3] } };
  expect(turnSeat(next, holdSeat(prev))).toBe(3);
  expect(turnSeat(next, null)).toBe(-1);
});

it('does not hold a seat once the game is already over', () => {
  expect(holdSeat({ turn: 2, winner: { seats: [0] } })).toBeNull();
  expect(holdSeat(null)).toBeNull();
});

it('draws the mark without filters, images or ids that could clash between the four pawns', () => {
  for (const html of [TURN_ARROW_HTML, TURN_RING_HTML]) {
    expect(html).not.toMatch(/filter|<img|\sid=/);
  }
  expect(TURN_ARROW_HTML).toContain('class="mk"');
  expect(TURN_RING_HTML).toContain('class="rg"');
});
