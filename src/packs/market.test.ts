import { describe, it, expect } from 'vitest';
import { MAN, SPOT_PRICE } from '../engine/rules';
import { PACKS } from '.';
import { PLACES } from '../living/places';
import estate from '../living/estate.json';

/** 판의 땅값 합계: 기준 합계 × √(그 도시 국민평형 시세 ÷ 당진 시세). scripts/level-prices.py */
const budgetOf = (id: string) => Math.round((({ dangjin: 302, chungnam: 338 } as Record<string, number>)[id] ?? 333)
  * Math.sqrt(estate[id as keyof typeof estate].home / estate.dangjin.home));

describe('모든 도시의 거래 자료와 명소 가치', () => {
  for (const pack of Object.values(PACKS)) {
    it(pack.name+' 모든 일반 땅이 거래 자료와 일치하고 명소는 공통 가격을 쓴다', () => {
      const land = pack.tiles.filter(t=>t.kind==='land');
      expect(land.map(t=>t.name).sort()).toEqual(Object.keys(pack.market).sort());
      const basis = land.map(t=>pack.market[t.name]);
      const budget = basis.reduce((sum,m)=>sum+m.price,0);
      expect(budget).toBe(budgetOf(pack.id));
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
  it('실제로 비싼 도시일수록 땅값이 비싸다', () => {
    const level = (id: string) => estate[id as keyof typeof estate].home;
    const budget = (id: string) => Object.values(PACKS[id].market).reduce((sum, m) => sum+m.price, 0);
    const same = Object.keys(PACKS).filter(id => id!=='dangjin' && id!=='chungnam');
    const byReal = [...same].sort((a, b) => level(a)-level(b)).map(budget);
    expect(byReal).toEqual([...byReal].sort((a, b) => a-b));
    expect(budget('seoul')).toBeGreaterThan(budget('boryeong')*2);
  });
  it('전국 지도의 모든 도시에 실거래 시세가 있다', () => {
    for (const p of PLACES) {
      const row = estate[p.id as keyof typeof estate];
      expect(row?.home, p.name).toBeGreaterThan(5000);
      expect(row.sales, p.name).toBeGreaterThan(20);
    }
  });
});
