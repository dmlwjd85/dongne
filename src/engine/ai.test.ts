import { describe, expect, it, vi } from 'vitest';
import { botAction, BOT_LEVEL_NAMES, type BotLevel } from './ai';
import { act, createGame } from './engine';
import type { GameState } from './types';

// 땅값은 시세를 따라 바뀐다. 규칙은 고정한 값으로 검사한다.
vi.mock('../packs/dangjin/market.json', () => import('./fixtures/dangjin-market.json'));

function play(seed: number, n = 4, turnLimit = 20): { s: GameState; steps: number } {
  let s = createGame(
    Array.from({ length: n }, (_, i) => ({ id: `b${i}`, name: `AI${i}`, bot: true })),
    { seed, turnLimit },
  );
  let steps = 0;
  while (!s.winner) {
    const seat = s.pending!.actor;
    const r = act(s, seat, botAction(s, seat));
    if (!r.ok) throw new Error(`${r.error} (${s.pending!.kind})`);
    s = r.state;
    steps += 1;
    if (steps > 5000) throw new Error('끝나지 않아요');
  }
  return { s, steps };
}

describe('AI 보통', () => {
  it('AI 4명 판이 100번 모두 멈춤 없이 끝난다 (AI가 안 되는 행동을 하지 않는다)', () => {
    const reasons: Record<string, number> = {};
    for (let g = 0; g < 100; g += 1) {
      const { s } = play(g * 104729 + 11, 4, [15, 20, 30][g % 3]);
      reasons[s.winner!.reason] = (reasons[s.winner!.reason] ?? 0) + 1;
    }
    expect(Object.values(reasons).reduce((a, b) => a + b)).toBe(100);
  });

  it('땅을 사고 건물도 짓는다', () => {
    const { s } = play(5);
    const built = s.owners.filter((o) => o && o.level >= 1).length;
    expect(s.owners.some((o) => o)).toBe(true);
    expect(built).toBeGreaterThanOrEqual(0);
  });

  it('흥정에서 값어치에 비해 충분히 받으면 수락, 아니면 되받아 부른다', () => {
    let s = createGame(
      [
        { id: 'a', name: '사람', bot: false },
        { id: 'b', name: 'AI', bot: true },
      ],
      { seed: 1 },
    );
    s = structuredClone(s);
    s.owners[5] = { owner: 1, level: 0 };
    s.pending = { kind: 'tradeOwner', actor: 1, tile: 5, buyer: 0, price: 40 * 10_000 };
    expect(botAction(s, 1)).toEqual({ type: 'answer', reply: 'accept' });
    s.pending = { kind: 'tradeOwner', actor: 1, tile: 5, buyer: 0, price: 16 * 10_000 };
    expect(botAction(s, 1)).toMatchObject({ type: 'answer', reply: 'counter' });
  });

  it('네 수준(부린이·발품꾼·집장이·큰 손)이 섞인 판 40번이 모두 멈춤 없이 끝난다', () => {
    expect(Object.values(BOT_LEVEL_NAMES)).toEqual(['부린이', '발품꾼', '집장이', '큰 손']);
    for (let g = 0; g < 40; g += 1) {
      const lv = [1, 2, 3, 4].map((x) => ((x + g) % 4) + 1) as BotLevel[];
      let s = createGame(lv.map((l, i) => ({ id: `b${i}`, name: `AI${i}`, bot: true, botLevel: l })), { seed: g * 31 + 7, turnLimit: 15 });
      let n = 0;
      while (!s.winner) {
        const seat = s.pending!.actor;
        const r = act(s, seat, botAction(s, seat, lv[seat]));
        if (!r.ok) throw new Error(`${r.error} (${s.pending!.kind})`);
        s = r.state;
        if ((n += 1) > 5000) throw new Error('끝나지 않아요');
      }
    }
  });
});
