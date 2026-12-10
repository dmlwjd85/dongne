import { describe, expect, it } from 'vitest';
import { act, createGame, timeoutAction } from './engine';
import { Rng } from './rng';
import type { Action, GameState } from './types';

/** 아무렇게나 골라도 판이 멈추지 않고 끝나는지 (사는 것은 반반) */
function randomAction(s: GameState, rng: Rng): Action {
  const p = s.pending!;
  if (p.kind === 'buy') return { type: 'buy', option: rng.float() < 0.5 ? 'skip' : 'land' };
  if (p.kind === 'build') return { type: 'build', yes: rng.float() < 0.7 };
  return timeoutAction(s)!;
}

describe('막힘 없이 끝까지', () => {
  it('4명 200판을 아무렇게나 해도 모두 끝난다', () => {
    for (let g = 0; g < 200; g += 1) {
      const rng = new Rng(g + 1);
      let s = createGame(
        [0, 1, 2, 3].map((i) => ({ id: `p${i}`, name: `p${i}`, bot: true })),
        { seed: g * 7919 + 3, turnLimit: [15, 20, 30][g % 3] },
      );
      let steps = 0;
      while (!s.winner) {
        expect(s.pending, `판 ${g} 걸음 ${steps}`).not.toBeNull();
        const r = act(s, s.pending!.actor, randomAction(s, rng));
        if (!r.ok) throw new Error(`판 ${g}: ${r.error} (${s.pending!.kind})`);
        s = r.state;
        for (const p of s.players) expect(p.cash).toBeGreaterThanOrEqual(0);
        steps += 1;
        if (steps > 5000) throw new Error(`판 ${g}가 끝나지 않아요`);
      }
      expect(s.round).toBeLessThanOrEqual(s.turnLimit);
      expect(s.deck.length + s.discard.length + s.players.filter((p) => p.ticket).length + s.players.filter((p) => p.coupon).length).toBe(16);
    }
  });
});

describe("'끝까지' (턴 제한 없음)", () => {
  it('AI 넷이 두면 바로 승리나 한 명만 남을 때까지 가서 끝난다', async () => {
    const { botAction } = await import('./ai');
    const reasons: Record<string, number> = {};
    let maxRound = 0;
    for (let g = 0; g < 60; g += 1) {
      let s = createGame(
        [0, 1, 2, 3].map((i) => ({ id: `p${i}`, name: `p${i}`, bot: true })),
        { seed: g * 104729 + 11, turnLimit: 0 },
      );
      let steps = 0;
      while (!s.winner) {
        const seat = s.pending!.actor;
        const r = act(s, seat, botAction(s, seat, ([1, 2, 3] as const)[g % 3]));
        if (!r.ok) throw new Error(r.error);
        s = r.state;
        steps += 1;
        if (steps > 40000) throw new Error(`판 ${g}가 끝나지 않아요 (${s.round}턴)`);
      }
      expect(s.winner.reason).not.toBe('turns');
      reasons[s.winner.reason] = (reasons[s.winner.reason] ?? 0) + 1;
      maxRound = Math.max(maxRound, s.round);
    }
    console.log('끝까지 모드 결과', reasons, '가장 긴 판', maxRound, '턴');
  });
});
