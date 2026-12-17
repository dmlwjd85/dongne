import { describe, expect, it } from 'vitest';
import { PACKS } from '.';
import type { TileKind } from './types';

// The illustration generator, voice lines and tour stops all use these board indices.
const standardSpots = [5,7,10,12,13,14,19,22,25,28,32,35];
const standardChances = [2,15,23,33];

describe('새 지역판의 공통 규칙', () => {
  const files = import.meta.glob('./*/{index.ts,market.json,models.json}');
  it('폴더를 만들고 등록을 빼먹거나 필수 자료가 없는 판을 찾는다', () => {
    const ids = Object.keys(PACKS).sort();
    for (const file of ['index.ts','market.json','models.json']) {
      const found = Object.keys(files).filter(f => f.endsWith('/'+file)).map(f => f.split('/')[1]);
      expect(found.sort(), file).toEqual(ids);
    }
  });

  for (const [id,pack] of Object.entries(PACKS)) {
    const {tiles,groups} = pack;
    const dangjin = id === 'dangjin';
    const indices = (kind: TileKind) => tiles.flatMap((t,i) => t.kind===kind ? [i] : []);

    it(id+' 36칸, 네 모서리, 일반 땅의 색 묶음과 승리 조건', () => {
      expect(pack.id).toBe(id);
      expect(tiles).toHaveLength(36);
      expect([0,9,18,27].map(i => tiles[i].kind)).toEqual(['start','island','festival','travel']);
      expect(indices('chance')).toEqual(dangjin ? [4,22,30,33] : standardChances);
      expect(indices('tax')).toEqual([dangjin ? 32 : 30]);
      if (!dangjin) expect(indices('spot')).toEqual(standardSpots);
      expect(indices('spot')).toHaveLength(dangjin ? 13 : 12);
      const lots = tiles.filter(t => t.kind==='land');
      expect(lots).toHaveLength(dangjin ? 14 : 15);
      expect(groups).toHaveLength(dangjin ? 7 : 5);
      for (const g of groups.keys()) {
        expect(lots.filter(t => t.group===g), groups[g].name).toHaveLength(dangjin ? 2 : 3);
      }
      expect(pack.winGroups ?? 3).toBe(dangjin ? 3 : 2);
    });

    it(id+' 소개글과 단계 이름, 찬스 16장과 이동 목적지', () => {
      const lots = tiles.filter(t => t.kind==='land' || t.kind==='spot');
      expect(new Set(lots.map(t => t.name)).size).toBe(27);
      for (const t of lots) {
        expect(t.intro?.trim(),t.name).toBeTruthy();
        if (t.stageNames) {
          expect(t.stageNames).toHaveLength(4);
          expect(new Set(t.stageNames.map(s => s.trim()).filter(Boolean)).size,t.name).toBe(4);
        }
      }
      expect(pack.chance.map(c => c.id).sort((a,b)=>a-b)).toEqual(Array.from({length:16},(_,i)=>i+1));
      expect(tiles[pack.chanceMoveTo[8]]?.kind).toBe('spot');
    });
  }
});
