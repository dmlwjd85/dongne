import { describe, it, expect } from 'vitest';
import { MAN, SPOT_PRICE } from '../engine/rules';
import { PACKS } from '.';
import { PLACES } from '../living/places';
import estate from '../living/estate.json';

/** 어느 도시나 같은 1번 칸 값(만 원)과, ㎡당 1만 원 비쌀 때 오르는 값. scripts/level-prices.py */
const FIRST = 10, RISE = .08;

describe('모든 도시의 거래 자료와 명소 가치', () => {
  for (const pack of Object.values(PACKS)) {
    const land = pack.tiles.filter(t=>t.kind==='land');
    const unit = (name: string) => pack.market[name].median * (pack.market[name].landFactor ?? 1);
    it(pack.name+' 모든 일반 땅이 거래 자료와 일치하고 명소는 공통 가격을 쓴다', () => {
      expect(land.map(t=>t.name).sort()).toEqual(Object.keys(pack.market).sort());
      for (const t of land) {
        const row = pack.market[t.name];
        expect(row.sales).toBeGreaterThan(0);
        expect(row.median).toBeGreaterThan(0);
        if (row.sales<3 || row.landFactor!==undefined) expect(row.landFactor,t.name).toBeGreaterThan(0);
        expect(t.price,t.name).toBe(row.price*MAN);
      }
      for(const t of pack.tiles.filter(t=>t.kind==='spot'))expect(t.price,t.name).toBe(SPOT_PRICE);
    });
    it(pack.name+' 출발하고 처음 만나는 땅은 10만 원이고 나머지는 단가 차이에 정비례한다', () => {
      const first = pack.tiles[1];
      expect(first.kind).toBe('land');
      expect(first.price).toBe(FIRST*MAN);
      for (const t of land) {
        const exact = FIRST+RISE*(unit(t.name)-unit(first.name));
        expect(exact,t.name).toBeGreaterThanOrEqual(FIRST);
        expect(Math.abs(t.price!/MAN-exact),t.name).toBeLessThanOrEqual(.5);
      }
    });
    it(pack.name+' 가장 비싼 땅은 출발 바로 앞 34번이다', () => {
      expect(pack.tiles[34].kind).toBe('land');
      expect(unit(pack.tiles[34].name)).toBe(Math.max(...land.map(t=>unit(t.name))));
    });
  }
  it('도시가 달라도 실제로 더 비싼 동네가 더 비싸다', () => {
    const price = (id: string, name: string) => PACKS[id].tiles.find(t => t.name===name)!.price!/MAN;
    expect([price('seoul','강남구'), price('cheonan','불당동'), price('busan','수영구'), price('samcheok','갈천동')])
      .toEqual([208, 58, 55, 47]);
  });
  it('전국 지도의 모든 도시에 실거래 시세가 있다', () => {
    for (const p of PLACES) {
      const row = estate[p.id as keyof typeof estate];
      expect(row?.home, p.name).toBeGreaterThan(5000);
      expect(row.sales, p.name).toBeGreaterThan(20);
    }
  });
});
