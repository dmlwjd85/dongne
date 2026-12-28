import type { City } from '../packs/nation';
import { NATION } from '../packs/nationList';
import { botAction } from '../engine/ai';
import { money, assets, buyCost, houseCost, tileOf } from '../engine/engine';
import type { GameState, Action } from '../engine/types';
import { MAN } from '../engine/rules';

export const cast = ['sejong','sunsin','yeongsil','heojun'];
export const styles:Record<string,string> = {
  sejong:'알뜰한 임금', sunsin:'과감한 매입', yeongsil:'건축에 진심', heojun:'안전 우선',
};

// A lap is recorded by the engine when the salary line is crossed.
// Let the last arrival, debt, trade and construction finish before ranking.
export function complete(s:GameState) {
  return !!s.winner || (s.players.every(p=>!p.alive || p.laps>0) &&
    ['roll','travel','island'].includes(s.pending?.kind ?? ''));
}

export function standings(s:GameState) {
  const rows=s.players.map((p,k)=>({seat:k,total:assets(s,k),cash:p.cash,alive:p.alive,rank:0}));
  rows.sort((a,b)=>Number(b.alive)-Number(a.alive)||b.total-a.total||b.cash-a.cash);
  rows.forEach((r,i)=>{
    const prev=rows[i-1];
    r.rank=prev && prev.alive===r.alive && prev.total===r.total && prev.cash===r.cash ? prev.rank : i+1;
  });
  return rows;
}

export function newVisit(){
  return {offers:0,rolls:0,asked:0,answered:0,agreed:0,seen:new Set<string>()};
}
export type Visit=ReturnType<typeof newVisit>;

// The advice never changes the simulation. Only watching uses these personalities.
export function choose(s:GameState,v:Visit):Action {
  const q=s.pending!, p=s.players[q.actor];
  const a=botAction(s,q.actor,4);
  if(a.type==='roll' && q.kind==='travel')return {type:'roll',gauge:.75};
  if(q.kind!=='buy')return a;
  const t=tileOf(s,q.tile), price=buyCost(s,q.tile);
  if(p.cash<price)return {type:'buy',option:'skip'};
  const house=t.kind==='land' && houseCost(s,q.tile)<=p.cash;
  switch(p.char){
    case 'sejong':
      if(!v.offers || p.cash-price<money(s,65*MAN))return {type:'buy',option:'skip'};
      return {type:'buy',option:'land'};
    case 'sunsin':
      return {type:'buy',option:house?'house':'land'};
    case 'yeongsil':
      if(house)return {type:'buy',option:'house'};
      if(t.kind==='spot' && p.cash-price<money(s,60*MAN))return {type:'buy',option:'skip'};
      break;
    case 'heojun':
      if(price>=money(s,38*MAN) || p.cash-price<money(s,75*MAN))return {type:'buy',option:'skip'};
      return {type:'buy',option:house && p.cash-houseCost(s,q.tile)>=money(s,120*MAN)?'house':'land'};
  }
  return a;
}

export function record(v:Visit,s:GameState) {
  for(const e of s.events)if(e.type==='dice')v.rolls++;
}

export function question(s:GameState,v:Visit,a:Action) {
  const q=s.pending;
  if(q?.kind!=='buy'||a.type!=='buy')return null;
  const index=v.offers++;
  const price=buyCost(s,q.tile);
  if(s.players[q.actor].cash<price || ![0,4,8].includes(index))return null;
  v.asked++;
  return {tile:q.tile,price,buy:a.option!=='skip',house:a.option==='house'};
}

// Reproducible games chosen for varied stops. Rolls, costs and the winner
// all come from the normal engine. The four tours cover every landmark.
export function routes(pack:string) {
  if(pack==='dangjin')return [275,445,593,187];
  if(pack==='gyeongju')return [126,76,88,450];
  if(pack==='gyeryong')return [20196,21621,11146,12018];
  if(pack==='gongju')return [9626,15482,14838,21621];
  if(pack==='nonsan')return [8521,9626,14838,485];
  if(pack==='boryeong')return [9626,15482,14838,21621];
  if(pack==='asan')return [7608,9626,14838,16367];
  if(pack==='pyeongtaek')return [3785,3518,20196,4618];
  if(pack==='chungnam')return [20196,25095,6649,11146];
  if(pack==='suncheon')return [11375,14838,20196,21621];
  if(pack==='seosan')return [29423,9626,14838,20196];
  if(pack==='daejeon')return [15482,20196,1016,1353];
  if(pack==='cheonan')return [9626,11375,14838,11996];
  if(pack==='busan')return [14838,15482,20196,28946];
  if(pack==='samcheok')return [9626,20196,799,3907];
  if(pack==='seoul')return [268,244,76,272];
  const nation=NATION[pack]?.city as City|undefined;
  if(nation)return nation.routes;
  return [95,90,28,46];
}

export function guide(v:Visit,s:GameState) {
  const events=s.events;
  const tips:[string,boolean,string][]=[
    ['payday',events.some(e=>e.type==='salary') && s.players.some(p=>p.laps>0),
      '출발을 지나면 월급을 받아요. 증축 기회가 오면 반값으로 한 단계 올릴 수 있어요.'],
    ['toll',events.some(e=>e.type==='toll'),'남의 땅에 서면 주인에게 통행료를 내요. 건물이 높을수록 더 비싸요.'],
    ['double',events.some(e=>e.type==='dice' && e.double),'같은 눈은 한 번 더! 더블이 세 번 연속 나오면 무인도로 가요.'],
    ['chance',events.some(e=>e.type==='chance'),'찬스 카드는 돈을 주기도 하고, 다른 곳으로 보내기도 해요.'],
    ['skill',s.players.some(p=>p.laps>0),'한 바퀴 돌면 캐릭터마다 다른 필살기를 한 번 쓸 수 있어요.'],
    ['aim',s.pending?.kind==='roll','주사위 버튼을 길게 누르고 홀수나 짝수 쪽에서 놓으면 원하는 쪽이 나올 확률이 높아져요.'],
    ['group',events.some(e=>e.type==='buy' && tileOf(s,e.tile).kind==='land'),'같은 색 땅을 모아 보세요. 세 곳 모두 가지면 한 묶음을 독점해요.'],
    ['spot',events.some(e=>e.type==='buy' && tileOf(s,e.tile).kind==='spot'),'명소도 통행료를 받아요. 증축하면 더 높은 단계의 명소로 바뀌어요.'],
  ];
  const tip=tips.find(([key,ok])=>ok&&!v.seen.has(key));
  if(tip){v.seen.add(tip[0]);return tip[2]}
  return '';
}
