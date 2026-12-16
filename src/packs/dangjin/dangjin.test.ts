import { describe, expect, it } from 'vitest';
import { dangjin } from '.';

const MAN = 10_000;

describe('당진 지역팩', () => {
  it('36칸: 모서리 4 + 땅 14 + 명소 13 + 찬스 4 + 세금 1', () => {
    const count = (k: string) => dangjin.tiles.filter((t) => t.kind === k).length;
    expect(dangjin.tiles).toHaveLength(36);
    expect(count('start') + count('island') + count('festival') + count('travel')).toBe(4);
    expect(count('land')).toBe(14);
    expect(count('spot')).toBe(13);
    expect(count('chance')).toBe(4);
    expect(count('tax')).toBe(1);
  });

  it('모서리는 0·9·18·27번 칸 (판 그림 36칸 그대로)', () => {
    expect([0, 9, 18, 27].map((i) => dangjin.tiles[i].kind)).toEqual(['start', 'island', 'festival', 'travel']);
  });

  it('판 순서와 실거래가 비율에 따른 땅값', () => {
    const line = dangjin.tiles.map((t) => (t.kind === 'land' ? `${t.name}(${(t.price ?? 0) / MAN})` : t.name)).join(' · ');
    expect(line).toBe(
      [
        '출발 · 대호지면(9) · 안국사지 · 정미면(5) · 찬스 · 우강면(16) · 솔뫼성지 · 순성면(9) · 아미미술관',
        '무인도(난지도) · 면천면(8) · 면천읍성 · 고대면(13) · 당진제철소 · 송산면(24) · 장고항 · 석문면(15) · 왜목마을',
        '축제(기지시줄다리기) · 합덕읍(16) · 신리성지 · 합덕제 · 찬스 · 신평면(21) · 삽교호 · 송악읍(30) · 한진포구',
        '여행 · 필경사 · 당진3동(31) · 찬스 · 당진1동(67) · 세금 · 찬스 · 당진2동(38) · 삼선산수목원',
      ].join(' · '),
    );
  });

  it('색 묶음 7색 × 2칸', () => {
    const groups = dangjin.groups.map((_, g) => dangjin.tiles.filter((t) => t.group === g).map((t) => t.name.replace(/[면읍]$/, '')));
    expect(groups).toEqual([
      ['대호지', '정미'],
      ['우강', '순성'],
      ['면천', '고대'],
      ['송산', '석문'],
      ['합덕', '신평'],
      ['송악', '당진3동'],
      ['당진1동', '당진2동'],
    ]);
  });

  it('명소 13곳은 모두 25만 원', () => {
    const spots = dangjin.tiles.filter((t) => t.kind === 'spot');
    expect(spots.map((t) => t.name).sort()).toEqual(['당진제철소', '왜목마을', '장고항', '솔뫼성지', '합덕제', '면천읍성', '삽교호', '필경사', '신리성지', '안국사지', '아미미술관', '한진포구', '삼선산수목원'].sort());
    expect(spots.every((t) => t.price === 25 * MAN)).toBe(true);
  });

  it('장고항 · 석문면 · 왜목마을은 나란히', () => {
    const i = dangjin.tiles.findIndex((t) => t.name === '장고항');
    expect(dangjin.tiles.slice(i, i + 3).map((t) => t.name)).toEqual(['장고항', '석문면', '왜목마을']);
  });

  it('찬스 16장: 좋은 일 8, 나쁜 일 8, 삽교호 견학은 삽교호로', () => {
    expect(dangjin.chance).toHaveLength(16);
    expect(dangjin.chance.filter((c) => c.good)).toHaveLength(8);
    expect(dangjin.tiles[dangjin.chanceMoveTo[8]].name).toBe('삽교호');
  });

  it('땅과 명소에는 모두 소개글이 있다', () => {
    for (const t of dangjin.tiles) if (t.kind === 'land' || t.kind === 'spot') expect(t.intro, t.name).toBeTruthy();
  });
});

describe('소개글 (카드에 뜨는 글)', () => {
  const cards = dangjin.tiles.filter((t) => t.kind === 'land' || t.kind === 'spot');

  it('초등 6학년이 읽기 쉽게 한두 문장, 너무 길지 않다', () => {
    for (const t of cards) {
      const sentences = (t.intro ?? '').split(/(?<=[.!?])\s+/).filter(Boolean);
      expect(sentences.length, t.name).toBeLessThanOrEqual(2);
      expect((t.intro ?? '').length, t.name).toBeLessThanOrEqual(90);
    }
  });

  it('출처 문서에 땅·명소 칸이 모두 적혀 있다', async () => {
    const { readFileSync } = await import('node:fs');
    const doc = readFileSync(new URL('../../../docs/소개글-출처.md', import.meta.url), 'utf8');
    for (const t of cards) expect(doc, t.name).toContain(`| ${t.name} |`);
  });
});
