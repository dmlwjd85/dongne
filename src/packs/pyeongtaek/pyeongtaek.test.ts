import { describe, expect, it } from 'vitest';
import { act, createGame } from '../../engine/engine';
import { botAction } from '../../engine/ai';
import { pyeongtaek as pack } from '.';
import map from '../../living/pt/map.json';

describe('평택편',()=>{
  it('36칸과 권역, 그림 지도',()=>{
    expect(pack.tiles).toHaveLength(36);
    expect([0,9,18,27].map(i=>pack.tiles[i].kind)).toEqual(['start','island','festival','travel']);
    for(const [kind,n] of Object.entries({land:15,spot:12,chance:4,tax:1})){
      expect(pack.tiles.filter(t=>t.kind===kind)).toHaveLength(n);
    }
    for(const g of pack.groups.keys())expect(pack.tiles.filter(t=>t.group===g)).toHaveLength(3);
    for(const [i,tile] of pack.tiles.entries()){
      if(tile.kind==='tax'||tile.kind==='chance')continue;
      const r=map.regions[String(i) as keyof typeof map.regions];
      expect(r.zone,tile.name).toMatch(/^M[\d,LMZ]+Z$/);
      if(tile.kind==='land'||tile.kind==='spot')expect(tile.intro).toBeTruthy();
    }
    expect(pack.tiles[pack.chanceMoveTo[8]].name).toBe('농업생태원');
    expect(pack.chance.find(c=>c.id===8)?.effect).toContain('농업생태원');
  });
  it('15·20·30턴 게임을 각각 10판씩 끝낸다',()=>{
    for(let seed=1;seed<=30;seed++){
      let s=createGame([0,1,2,3].map(i=>({id:'p'+i,name:'p'+i,bot:true})),
        {pack:pack.id,seed,turnLimit:[15,20,30][seed%3]});
      for(let k=0;k<8000&&!s.winner;k++){
        const seat=s.pending!.actor;
        const r=act(s,seat,botAction(s,seat));
        if(!r.ok)throw Error(r.error);
        s=r.state;
      }
      expect(s.winner).toBeTruthy();
    }
  });
});
