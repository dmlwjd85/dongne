import {describe,expect,it} from 'vitest';
import {act,createGame} from '../engine/engine';
import {PACKS} from '../packs';
import {NATION} from '../packs/nationList';
import * as T from './tour';

const seats=T.cast.map((char,i)=>({id:'p'+i,name:char,bot:true,char,botLevel:4 as const}));
describe('관전 시티투어',()=>{
 for(const pack of Object.values(PACKS)){
  it(pack.name+' 네 코스에서 명소 전체를 방문하고, 매번 네 사람 모두 월급 정산까지 마친다',()=>{
    const places=new Set<number>();
    const routes=T.routes(pack.id);
    expect(routes).toHaveLength(4);
    expect(new Set(routes).size).toBe(4);
    for(const seed of routes){
      let s=createGame(seats,{pack:pack.id,seed,turnLimit:20});
      const v=T.newVisit(),questions=[],tips=new Set<string>(),seen=new Set<string>();
      while(!T.complete(s) && s.seq<100){
        const actor=s.pending!.actor;
        const a=T.choose(s,v),q=T.question(s,v,a);
        if(q)questions.push(q.buy);
        const tip=T.guide(v,s);
        if(tip){expect(tips.has(tip)).toBe(false);tips.add(tip)}
        const r=act(s,actor,a);
        if(!r.ok)throw Error(r.error);
        s=r.state;
        T.record(v,s);
        for(const e of s.events){
          seen.add(e.type);
          if(e.type==='move')places.add(e.to);
          if(e.type==='build' && e.salary)seen.add('upgrade');
          if(e.type==='dice' && e.double)seen.add('double');
        }
      }
      expect(T.complete(s)).toBe(true);
      expect(s.players.map(p=>p.laps)).toEqual([1,1,1,1]);
      expect(s.winner).toBeFalsy();
      expect(v.rolls).toBeLessThanOrEqual(25);
      expect(questions).toHaveLength(3);
      expect(questions).toContain(false);
      expect(questions).toContain(true);
      expect([...seen]).toEqual(expect.arrayContaining(['toll','chance','double','upgrade']));
      const rows=T.standings(s);
      expect(rows).toHaveLength(4);
      expect(rows[0].total).toBe(Math.max(...rows.map(r=>r.total)));
    }
    pack.tiles.forEach((t,i)=>{
      if(t.kind==='spot'||((pack.id in NATION || ['seoul','cheonan','gyeongju','busan','samcheok','gyeryong','nonsan','asan','boryeong','gongju'].includes(pack.id)) && t.kind==='land'))expect(places.has(i),t.name).toBe(true);
    });
  });
 }
 it('마지막 월급을 받아도 거래를 끝내기 전에는 종료하지 않는다',()=>{
   const s=createGame(seats,{seed:1,pack:'seosan'});
   for(const p of s.players){p.laps=1;p.cash=1000000}
   s.pending={kind:'buy',actor:0,tile:5};
   expect(T.complete(s)).toBe(false);
   s.pending={kind:'roll',actor:1};
   expect(T.complete(s)).toBe(true);
   expect(T.standings(s).map(r=>r.rank)).toEqual([1,1,1,1]);
 });
});
