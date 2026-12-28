import { describe, it, expect } from 'vitest';
import { CARD_BONUS, MAN, SPOT_PRICE } from '../engine/rules';
import { roundMan } from '../engine/money';
import { createGame } from '../engine/engine';
import { PACKS } from '.';
import { PLACES } from '../living/places';
import estate from '../living/estate.json';

/** 1만 원이 되는 ㎡당 단가(만 원)와 가장 싼 땅값. scripts/level-prices.py */
const UNIT = 10.534, LEAST = 3;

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
      for(const t of pack.tiles.filter(t=>t.kind==='spot'))expect(t.price,t.name).toBe(roundMan(SPOT_PRICE*(pack.inflation??1)));
    });
    it(pack.name+' 땅값은 전국 같은 눈금으로 실제 단가에 정비례한다', () => {
      for (const t of land) {
        const exact = unit(t.name)/UNIT;
        if (exact < LEAST) expect(t.price,t.name).toBe(LEAST*MAN);
        else expect(Math.abs(t.price!/MAN-exact),t.name).toBeLessThanOrEqual(.5);
      }
    });
    it(pack.name+' 처음 돈과 명소 값은 땅값 평균에 맞춘 물가를 따른다', () => {
      const mean = land.reduce((sum,t)=>sum+t.price!,0)/land.length/MAN;
      expect(pack.inflation ?? 1).toBe(Math.max(1, Math.round(mean/21*5)/5));
      const s = createGame([0,1].map(i=>({id:String(i),name:String(i),bot:false})),{pack:pack.id,seed:1});
      expect(s.players.map(p=>p.cash)).toEqual(pack.id==='seoul' ? [1000*MAN,1075*MAN] : [200,215].map(n=>roundMan(n*MAN*(pack.inflation??1))));
      for (const c of pack.chance) if (c.id===2) expect(c.effect).toContain(roundMan(CARD_BONUS*(pack.inflation??1))/MAN+'만 원');
    });
    it(pack.name+' 가장 싼 땅은 출발하고 처음 만나는 1번이다', () => {
      expect(pack.tiles[1].kind).toBe('land');
      expect(unit(pack.tiles[1].name)).toBe(Math.min(...land.map(t=>unit(t.name))));
    });
    it(pack.name+' 가장 비싼 땅은 출발 바로 앞 34번이다', () => {
      expect(pack.tiles[34].kind).toBe('land');
      expect(unit(pack.tiles[34].name)).toBe(Math.max(...land.map(t=>unit(t.name))));
    });
  }
  it('도시가 달라도 실제로 더 비싼 동네가 더 비싸다', () => {
    const price = (id: string, name: string) => PACKS[id].tiles.find(t => t.name===name)!.price!/MAN;
    expect([price('seoul','강남구'), price('cheonan','불당동'), price('busan','수영구'), price('samcheok','갈천동')])
      .toEqual([331, 61, 79, 45]);
  });
  it('전국 지도의 모든 도시에 실거래 시세가 있다', () => {
    for (const p of PLACES) {
      const row = estate[p.id as keyof typeof estate];
      expect(row?.home, p.name).toBeGreaterThan(5000);
      expect(row.sales, p.name).toBeGreaterThan(20);
    }
  });
});
