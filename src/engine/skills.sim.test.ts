import { it } from 'vitest';
import { botAction } from './ai';
import { act, createGame } from './engine';
import { Rng } from './rng';
import { CHARACTERS } from '../characters';

// SIM=600 npx vitest run src/engine/skills.sim.test.ts : 캐릭터별 승률
const N = Number(process.env.SIM ?? 0);
it.skipIf(!N)('캐릭터별 승률', () => {
  const ids = CHARACTERS.map((c) => c.id);
  const win: Record<string, number> = {}, play: Record<string, number> = {}, ult: Record<string, number> = {};
  const reasons: Record<string, number> = {};
  for (let g = 0; g < N; g += 1) {
    const rng = new Rng(g * 31 + 7 + Number(process.env.SEED ?? 0));
    const pick = rng.shuffle([...ids]).slice(0, 4);
    let s = createGame(pick.map((c, i) => ({ id: `p${i}`, name: c, bot: true, char: c, botLevel: 2 as const })), { seed: g * 7919 + 1 + Number(process.env.SEED ?? 0), turnLimit: Number(process.env.TURNS ?? 20) });
    let steps = 0;
    while (!s.winner) {
      const seat = s.pending!.actor;
      const r = act(s, seat, botAction(s, seat, 2));
      if (!r.ok) throw new Error(`${r.error} ${s.pending!.kind} ${s.players[seat].char}`);
      s = r.state;
      if (++steps > 20000) throw new Error('stuck');
    }
    reasons[s.winner.reason] = (reasons[s.winner.reason] ?? 0) + 1;
    s.players.forEach((p) => {
      play[p.char!] = (play[p.char!] ?? 0) + 1;
      if (p.ult) ult[p.char!] = (ult[p.char!] ?? 0) + 1;
    });
    for (const w of s.winner.seats) win[s.players[w].char!] = (win[s.players[w].char!] ?? 0) + 1 / s.winner.seats.length;
  }
  const rows = ids.map((c) => `${c.padEnd(9)} 승률 ${((100 * (win[c] ?? 0)) / play[c]).toFixed(1)}%  필살기 ${((100 * (ult[c] ?? 0)) / play[c]).toFixed(0)}%  (${play[c]}판)`);
  console.log(rows.join('\n'), reasons);
});
