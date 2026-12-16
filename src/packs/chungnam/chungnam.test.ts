import { describe, expect, it } from 'vitest';
import { chungnam } from '.';
import { botAction } from '../../engine/ai';
import { act, createGame, timeoutAction } from '../../engine/engine';
import type { Action } from '../../engine/types';

const MAN = 10_000;

describe('충남 지역팩', () => {
  it('36칸: 모서리 4 + 땅 15 + 명소 12 + 찬스 4 + 세금 1', () => {
    const count = (k: string) => chungnam.tiles.filter((t) => t.kind === k).length;
    expect(chungnam.tiles).toHaveLength(36);
    expect(count('start') + count('island') + count('festival') + count('travel')).toBe(4);
    expect(count('land')).toBe(15);
    expect(count('spot')).toBe(12);
    expect(count('chance')).toBe(4);
    expect(count('tax')).toBe(1);
  });

  it('모서리는 당진편과 같은 0·9·18·27번 칸 (같은 판 모양을 쓴다)', () => {
    expect([0, 9, 18, 27].map((i) => chungnam.tiles[i].kind)).toEqual(['start', 'island', 'festival', 'travel']);
  });

  it('충청남도 15개 시·군(8시 7군)이 모두 땅 칸으로 있다', () => {
    const lands = chungnam.tiles.filter((t) => t.kind === 'land').map((t) => t.name);
    expect([...lands].sort()).toEqual(
      ['천안시', '공주시', '보령시', '아산시', '서산시', '논산시', '계룡시', '당진시', '금산군', '부여군', '서천군', '청양군', '홍성군', '예산군', '태안군'].sort(),
    );
    expect(lands.filter((n) => n.endsWith('시'))).toHaveLength(8);
    expect(lands.filter((n) => n.endsWith('군'))).toHaveLength(7);
  });

  it('권역 5색 × 3칸, 시·군별 아파트 매매가 비율로 땅값 결정', () => {
    const groups = chungnam.groups.map((_, g) => chungnam.tiles.filter((t) => t.group === g).map((t) => t.name));
    expect(groups).toEqual([
      ['계룡시', '금산군', '논산시'],
      ['서천군', '부여군', '공주시'],
      ['청양군', '예산군', '홍성군'],
      ['태안군', '보령시', '서산시'],
      ['당진시', '아산시', '천안시'],
    ]);
    const prices = chungnam.tiles.filter((t) => t.kind === 'land').map((t) => t.price ?? 0);
    expect(prices.map(p=>p/MAN)).toEqual([23,20,22,19,20,25,20,17,22,22,21,25,24,29,29]);
  });

  it('명소 12곳은 모두 25만 원', () => {
    const spots = chungnam.tiles.filter((t) => t.kind === 'spot');
    expect(spots.map((t) => t.name).sort()).toEqual(
      ['서해대교','독립기념관', '현충사', '마애여래삼존상', '꽃지해수욕장', '대천해수욕장', '수덕사', '무령왕릉', '공산성', '정림사지', '관촉사', '국립생태원'].sort(),
    );
    expect(spots.every((t) => t.price === 25 * MAN)).toBe(true);
  });

  it('찬스 16장: 좋은 일 8, 나쁜 일 8, 국립생태원 견학은 국립생태원으로', () => {
    expect(chungnam.chance).toHaveLength(16);
    expect(chungnam.chance.filter((c) => c.good)).toHaveLength(8);
    expect(chungnam.tiles[chungnam.chanceMoveTo[8]].name).toBe('국립생태원');
    expect(chungnam.chance.find((c) => c.id === 8)?.title).toContain('국립생태원');
  });
});

describe('충남편 소개글', () => {
  const cards = chungnam.tiles.filter((t) => t.kind === 'land' || t.kind === 'spot');

  it('땅과 명소에는 모두 소개글이 있고, 한두 문장으로 짧다', () => {
    for (const t of cards) {
      expect(t.intro, t.name).toBeTruthy();
      const sentences = (t.intro ?? '').split(/(?<=[.!?])\s+/).filter(Boolean);
      expect(sentences.length, t.name).toBeLessThanOrEqual(2);
      expect((t.intro ?? '').length, t.name).toBeLessThanOrEqual(90);
    }
  });

  it('출처 문서에 땅·명소 칸이 모두 적혀 있다', async () => {
    const { readFileSync } = await import('node:fs');
    const doc = readFileSync(new URL('../../../docs/소개글-출처-충남.md', import.meta.url), 'utf8');
    for (const t of cards) expect(doc, t.name).toContain(`| ${t.name} |`);
  });
});

describe('충남편으로 판이 끝까지 돈다 (3칸 묶음·명소 12곳)', () => {
  it('AI 넷이 30판을 두어도 막히지 않고 승자가 나온다', () => {
    for (let g = 0; g < 30; g += 1) {
      let s = createGame(
        [0, 1, 2, 3].map((i) => ({ id: `p${i}`, name: `p${i}`, bot: true })),
        { seed: g * 104729 + 11, turnLimit: [15, 20, 30][g % 3], pack: 'chungnam' },
      );
      let steps = 0;
      while (!s.winner) {
        const seat = s.pending!.actor;
        let r = act(s, seat, botAction(s, seat));
        if (!r.ok) r = act(s, seat, timeoutAction(s) as Action);
        if (!r.ok) throw new Error(`판 ${g}: ${r.error}`);
        s = r.state;
        steps += 1;
        if (steps > 8000) throw new Error(`판 ${g}가 끝나지 않아요`);
      }
      expect(s.winner).toBeTruthy();
    }
  });
});
