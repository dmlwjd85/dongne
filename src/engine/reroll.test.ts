import { expect, it } from 'vitest';
import { PACKS } from '../packs';
import { act, createGame, timeoutAction } from './engine';
import type { Action, GameState } from './types';

const seats = [{ id: 'a', name: '가', bot: false, char: 'sejong' }, { id: 'b', name: '나', bot: false, char: 'kimgu' }];

function advance(s: GameState, action: Action | null) {
  if (!action || !s.pending) throw Error('선택이 없음');
  const result = act(s, s.pending.actor, action);
  if (!result.ok) throw Error(s.pending.kind + ': ' + result.error);
  if (result.state.seq !== s.seq + 1) throw Error('판 번호 오류');
  return result.state;
}

// No timers. Manually submit the safe default for intermediate choices, then
// actually roll on the resulting prompt, even when it belongs to the same seat.
it.each(Object.keys(PACKS))('%s 모든 출발 위치와 주사위 조합에서 다음 굴림까지 진행', pack => {
  const base = createGame(seats, { seed: 7, pack });
  const tiles = PACKS[pack].tiles;
  base.owners[tiles.findIndex(t => t.kind === 'land')] = { owner: 0, level: 0 };
  let extra = 0, passed = 0;
  for (let from = 0; from < tiles.length; from++) {
    for (let a = 1; a <= 6; a++) for (let b = 1; b <= 6; b++) {
      base.players[0].pos = from;
      base.forced = [[a,b]];
      let s = advance(base, { type: 'roll' });
      if (from + a + b >= tiles.length) passed++;
      for (let i = 0; i < 12 && s.pending?.kind !== 'roll'; i++) s = advance(s, timeoutAction(s));
      if (s.pending?.kind !== 'roll') throw Error([from,a,b,s.pending?.kind].join('/'));
      const target = tiles[(from + a + b) % tiles.length];
      if (target.kind !== 'chance' && target.kind !== 'island' && target.kind !== 'travel'
          && s.pending.actor !== (a === b ? 0 : 1)) throw Error([from,a,b,target.name].join('/'));
      if (s.pending.actor === 0) extra++;
      const after = advance(s, { type: 'roll' });
      if (after.events.filter(e => e.type === 'dice').length !== 1) throw Error('굴림 누락 또는 중복');
    }
  }
  expect(extra).toBeGreaterThan(0);
  expect(passed).toBe(252);
});
