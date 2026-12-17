import { describe, it, expect } from 'vitest';
import { MAN, SPOT_PRICE } from '../engine/rules';
import { PACKS } from '.';

describe('모든 도시의 거래 자료와 명소 가치', () => {
  for (const pack of Object.values(PACKS)) {
    it(pack.name+' 모든 일반 땅이 거래 자료와 일치하고 명소는 공통 가격을 쓴다', () => {
      const land = pack.tiles.filter(t=>t.kind==='land');
      expect(land.map(t=>t.name).sort()).toEqual(Object.keys(pack.market).sort());
      const basis = land.map(t=>pack.market[t.name]);
      const budget = basis.reduce((sum,m)=>sum+m.price,0);
      expect(budget).toBe(pack.id==='dangjin' ? 302 : pack.id==='chungnam' ? 338 : 333);
      const total = basis.reduce((sum,m)=>sum+m.median*(m.landFactor??1),0);
      for (const t of land) {
        const row = pack.market[t.name];
        expect(row.sales).toBeGreaterThan(0);
        if (row.sales<3 || row.landFactor!==undefined) expect(row.landFactor,t.name).toBeGreaterThan(0);
        if (pack.id!=='seoul') expect(t.price,t.name).toBe(row.price*MAN);
        expect(row.median).toBeGreaterThan(0);
        expect(t.basePrice??t.price,t.name).toBe(row.price*MAN);
        expect(row.price).toBeGreaterThanOrEqual(3);
        const expected = budget * row.median * (row.landFactor??1) / total;
        if(expected<3) expect(row.price).toBe(3);
        else expect(Math.abs(expected-row.price),t.name).toBeLessThan(1);
      }
      for(const t of pack.tiles.filter(t=>t.kind==='spot'))expect(t.price,t.name).toBe(SPOT_PRICE);
    });
  }
});
