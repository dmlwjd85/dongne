import { describe, expect, it } from 'vitest';
import { act, createGame, timeLimit, timeoutAction } from './engine';
import { SKILLS } from './skills';
import type { GameState, Pending } from './types';

function game(char: string, pend: Pending) {
  const s = createGame([{name:'나',id:'me',bot:false,char},{name:'친구',id:'other',bot:false,char:'other'}],{seed:7,turnLimit:20});
  Object.assign(s.players[0],{laps:2,tollPaid:500000});
  s.forced=[[1,2]];
  s.owners[1]={owner:1,level:1};
  s.pending=pend;
  return s;
}
function timeout(s: GameState) {
  expect(timeLimit(s.pending)).toBe(30000);
  const r = act(s,s.pending!.actor,timeoutAction(s)!);
  if (!r.ok) throw Error(r.error);
  return r.state;
}

describe('사람이 선택하지 않은 행동', () => {
  it.each(Object.keys(SKILLS))('%s는 시간 만료로 필살기를 쓰지 않는다', char => {
    const s = game(char,{kind:'roll',actor:0});
    const next = timeout(s);
    expect(next.players[0].ult).toBe(false);
    expect(next.events.some(e=>e.type==='skill'&&e.ult)).toBe(false);
  });
  it('명량은 보류하고 통행료를 정상 지불한다', () => {
    const s = game('sunsin',{kind:'skillToll',actor:0,tile:1});
    const next = timeout(s);
    expect(next.events.some(e=>e.type==='toll')).toBe(true);
    expect(next.players[0].ult).toBe(false);
  });
  it('세종의 대상을 임의로 바꾸거나 선덕여왕의 칸 수를 반올림하지 않는다', () => {
    const s = game('sejong',{kind:'roll',actor:0});
    expect(act(s,0,{type:'skill',tiles:[3,1000]}).ok).toBe(false);
    const d = game('seondeok',{kind:'roll',actor:0});
    expect(act(d,0,{type:'skill',sum:3.1}).ok).toBe(false);
  });
  it('찬스 카드와 목적지를 대신 선택하지 않는다', () => {
    const cards = game('seondeok',{kind:'chancePick',actor:0,cards:[1,3,4]});
    const next = timeout(cards);
    expect(next.events.some(e=>e.type==='chance')).toBe(false);
    expect(next.discard.slice(-3)).toEqual([1,3,4]);
    const spot = game('sejong',{kind:'pickSpot',actor:0});
    expect(timeout(spot).players[0].pos).toBe(spot.players[0].pos);
  });
  it('흥정 시작·판매자 답변·구매자 최종 답변 모두 무응답이면 거래하지 않는다', () => {
    const stages: Pending[] = [
      {kind:'tradeOffer',actor:0,tile:1},
      {kind:'tradeOwner',actor:1,buyer:0,tile:1,price:1000000},
      {kind:'tradeBuyer',actor:0,owner:1,tile:1,price:1100000},
    ];
    for (const stage of stages) {
      const s=game('sejong',stage), next=timeout(s);
      expect(next.owners).toEqual(s.owners);
      expect(next.players.map(p=>p.cash)).toEqual(s.players.map(p=>p.cash));
      expect(next.events.some(e=>e.type==='tradeDone'||e.type==='tradeCounter')).toBe(false);
      expect(next.pending?.kind).toBe('roll');
    }
  });
  it('매입·증축·월급 증축·만세 행진의 미확정 매입을 건너뛴다', () => {
    const stages: Pending[] = [
      {kind:'buy',actor:0,tile:3},{kind:'build',actor:0,tile:5},
      {kind:'salaryBuild',actor:0,tile:5,cost:10000,next:'end'},
      {kind:'march',actor:0,tiles:[3],salary:false},
    ];
    for (const stage of stages) {
      const s=game('gwansun',stage);
      s.owners[5]={owner:0,level:0};
      const next=timeout(s);
      expect(next.owners).toEqual(s.owners);
      expect(next.players[0].cash).toBe(s.players[0].cash);
    }
  });
});
