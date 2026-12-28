import { describe, expect, it } from 'vitest';
import { act, buyCost, createGame, houseCost, taxDue, toll, won } from '../engine/engine';
import { MAN } from '../engine/rules';
import { PACKS } from '../packs';
import { landOffer, landQuotes } from './land-offer';

function game(pack = 'dangjin') {
  const seats = [0, 1].map(i => ({ id: 'p' + i, name: '사람' + i, bot: false }));
  return createGame(seats, { pack, seed: 7, turnLimit: 20 });
}

describe('빈 땅 구매 선택', () => {
  it('강남구가 비싸면 월급과 부족분을 알리고 건너뛰는 선택만 열어 둔다', () => {
    const s = game('seoul');
    s.players[0].cash = 131 * MAN;
    const html = landOffer(s,34,'living');
    expect(html).toContain('200만 원 부족');
    expect(html).toContain('2번');
    expect(html.match(/disabled/g)).toHaveLength(2);
    expect(html).toContain('확인하고 지나가기');
    s.players[0].char='saimdang';
    expect(landOffer(s,34,'living')).toContain('1번');
    s.players[0].char='sejong';
    expect(landOffer(s,34,'living')).toContain('공법 면제');
  });

  it.each(Object.keys(PACKS))('%s의 모든 땅에서 두 견적이 실제 매입 후의 잔액과 통행료에 맞는다', pack => {
    const { tiles } = PACKS[pack];
    tiles.forEach((t, tile) => {
      if (t.kind !== 'land') return;
      const s = game(pack);
      s.players[0].pos = tile;
      s.players[0].cash = houseCost(s, tile) + 100000;
      s.pending = { kind: 'buy', tile, actor: 0 };
      // Include the final lot of a group, a festival and a discounted purchase.
      tiles.forEach((other, i) => {
        if (i !== tile && other.group === t.group) s.owners[i] = { owner: 0, level: 0 };
      });
      s.players[0].foreseen = tile;
      s.festival = tile;
      s.round = 19;
      const original = structuredClone(s);
      const quotes = landQuotes(s, tile);
      expect(s).toEqual(original);
      expect(quotes.map(q => q.price)).toEqual([buyCost(s,tile), houseCost(s,tile)]);
      for (const q of quotes) {
        const result = act(s, 0, { type: 'buy', option: q.level === 1 ? 'house' : 'land' });
        if (!result.ok) throw Error(result.error);
        expect(result.state.players[0].cash).toEqual(q.balance);
        expect(toll(result.state, tile)).toEqual(q.rent);
        if (PACKS[pack].taxLand) expect(taxDue(result.state,0)).toBe(q.tax);
      }
    });
  });

  it('한옥을 지을 돈이 모자라도 가격과 부족액을 알리고, 잔액이 딱 맞으면 둘 다 선택할 수 있다', () => {
    const s = game();
    const tile = 3;
    for (const ui of ['living', 'classic'] as const) {
      s.players[0].cash = houseCost(s, tile) - 10000;
      const html = landOffer(s, tile, ui);
      expect(html.match(/disabled/g)).toHaveLength(1);
      expect(html).toMatch(/house[^>]+disabled/);
      expect(html).toContain('1만 원 부족');
      expect(html).toContain(won(houseCost(s,tile)));
      s.players[0].cash += 10000;
      expect(landOffer(s, tile, ui)).not.toContain('disabled');
    }
  });
});
