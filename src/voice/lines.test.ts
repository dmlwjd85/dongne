import { describe, expect, it } from 'vitest';
import L from './lines.json';
import { arriveLine, buyLine, gradeOf, guideLine } from './audio';
import { dangjin } from '../packs/dangjin';
import { CHARACTERS } from '../characters';

const syllables = (t: string) => t.replace(/[^가-힣0-9A-Za-z]/g, '').length;

describe('더빙 대본', () => {
  it('35칸 모두 도착 안내가 있고 5초 안에 읽힐 길이다', () => {
    dangjin.tiles.forEach((_, i) => {
      const l = arriveLine(i);
      expect(l, `arrive-${i}`).not.toBeNull();
      expect(syllables(l!.text)).toBeLessThanOrEqual(24);
    });
  });
  it('안내 멘트에 그 칸 이름이 들어간다 (땅·명소)', () => {
    dangjin.tiles.forEach((t, i) => {
      if (t.kind !== 'land' && t.kind !== 'spot') return;
      expect(arriveLine(i)!.text).toContain(t.name);
    });
  });
  it('캐릭터 6명 모두 등급별 구매 대사 6개가 있다', () => {
    for (const c of CHARACTERS) {
      for (const g of ['land', 'spot', 'hanok', 'apt', 'newtown', 'trade'] as const) {
        const l = buyLine(c.id, g);
        expect(l, `${c.id}-${g}`).not.toBeNull();
        expect(syllables(l!.text)).toBeLessThanOrEqual(24);
      }
    }
    expect(Object.keys(L.chars).sort()).toEqual(CHARACTERS.map((c) => c.id).sort());
  });
  it('막판 대축제·승리 경고 멘트가 있다', () => {
    for (const k of ['finale', 'threat-spots', 'threat-mono', 'threat-top', 'season-spring', 'season-summer', 'season-autumn', 'season-winter']) {
      const l = guideLine(k);
      expect(l, k).not.toBeNull();
      expect(syllables(l!.text)).toBeLessThanOrEqual(24);
    }
  });
  it('구매 연출을 대사 등급으로 바꾼다', () => {
    expect(gradeOf('buy', 'land', 0)).toBe('land');
    expect(gradeOf('buy', 'land', 1)).toBe('hanok');
    expect(gradeOf('build', 'land', 3)).toBe('newtown');
    expect(gradeOf('buy', 'spot', 0)).toBe('spot');
    expect(gradeOf('trade', 'land', 2)).toBe('trade');
  });
});
