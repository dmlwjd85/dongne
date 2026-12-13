import { existsSync } from 'node:fs';
import models from './models.json';
import { describe, expect, it } from 'vitest';
import { act, createGame } from '../../engine/engine';
import { botAction } from '../../engine/ai';
import { seosan as pack } from '.';
import map from '../../living/ss/map.json';

describe('서산편',()=>{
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
    expect(pack.tiles[pack.chanceMoveTo[8]].name).toBe('해미읍성');
    expect(pack.chance.find(c=>c.id===8)?.effect).toContain('해미읍성');
  });
  it('명소마다 지도 그림과 각 단계의 입체 모형이 있고 귀퉁이 네 곳도 모두 있다',()=>{
    expect(Object.keys(models)).toEqual(pack.tiles.filter(t=>t.kind==='spot').map(t=>t.name));
    const images=[0,9,17,26].map(id=>'ss/t/corner-'+id);
    for(const key of Object.values(models)){
      images.push('ss/r/'+key);
      for(let level=-1;level<=3;level++)images.push('city/seosan/'+key+'-'+level);
    }
    for(const path of images)expect(existsSync('public/img/'+path+'.webp'),path).toBe(true);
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
