import { describe, expect, it } from 'vitest';
import { createGame, toll, baseToll } from '../engine/engine';
import { PACKS } from '../packs';
import { priceRows, tileAt } from './prices';

const game = (pack:string) => createGame([0,1].map(i=>({id:String(i),name:'<손님>'+i,bot:false})),{pack,seed:7,turnLimit:20});

describe('땅값 조회', () => {
  it.each(Object.keys(PACKS))('%s 전체 판의 주인 없는 땅·내 땅·다른 사람 땅·명소를 모두 조회한다', pack => {
    const s = game(pack);
    const ids = PACKS[pack].tiles.flatMap((t,i) => t.kind==='land'||t.kind==='spot' ? [i] : []);
    ids.forEach((i,n)=>{ if (n%3) s.owners[i]={owner:n%2,level:2}; });
    const saved = structuredClone(s);
    const rows = priceRows(s,'','index');
    expect(rows.map(r=>r.i)).toEqual(ids);
    for (const { i,price,fee,html } of rows) {
      expect(price).toBe(PACKS[pack].tiles[i].price);
      expect(fee).toBe(s.owners[i]?toll(s,i):baseToll(s,i));
      expect(html).not.toContain('<손님>');
    }
    expect(s).toEqual(saved);
  });
  it('서울 정가와 땅값에 비례한 통행료를 보여 주고 이름으로 찾는다', () => {
    const s = game('seoul');
    expect(priceRows(s,'','price').slice(0,3).map(r=>r.price)).toEqual([3310000,2370000,2280000]);
    expect(priceRows(s,'강 남','fee')).toMatchObject([{i:34,price:3310000,fee:660000}]);
    s.owners[29] = {owner:1,level:2};
    expect(priceRows(s,'','fee')[0].i).toBe(29);
  });
  it('비스듬한 칸의 꼭짓점으로 판정하고 주변의 빈 곳은 선택하지 않는다', () => {
    const tiles = [{q:[[1,0],[5,1],[4,5],[0,4]] as [number, number][]}];
    expect(tileAt(tiles,2,2)).toBe(0);
    expect(tileAt(tiles,0,0)).toBe(-1);
  });
});
