import { describe, expect, it } from 'vitest';
import { CHARACTERS } from '../characters';
import { act, createGame, tileCount } from '../engine/engine';
import { MAN, SALARY } from '../engine/rules';
import { climate, forecast, seasonLap, seasonOf, seasonNames } from '../engine/seasons';
import type { GameState } from '../engine/types';
import { SEASONS } from './season';

function game(laps: number[], char = 'sejong', pack = 'dangjin') {
  const s = createGame(laps.map((_,i) => ({ id: String(i), name: String(i), bot: false, char: i ? 'sunsin' : char })), { seed: 72, pack });
  s.round = 2;
  s.players.forEach((p,i) => p.laps = laps[i]);
  return s;
}
function roll(s: GameState, dice: number[]) {
  const result = act({ ...s, forced: [dice] }, 0, { type: 'roll' });
  if (!result.ok) throw Error(result.error);
  return result.state;
}
describe('두 명이 완주하면 계절이 바뀐다', () => {
  it('자리 순서와 턴 수에 관계없이 두 번째 기록을 기준으로 한 해를 반복한다', () => {
    expect(SEASONS.map(se => se.name)).toEqual(seasonNames);
    for (const n of [0,1,2,3,4,5,6,7,8]) {
      const s = game([0,n,n+2,0]);
      s.round = 13;
      expect(seasonOf(s)).toBe(n%4);
      s.players[1].alive = false;
      expect(seasonLap(s)).toBe(n);
    }
    expect(seasonLap(game([1,0]))).toBe(0);
    expect(seasonLap(game([3]))).toBe(3);
  });
  it.each(['dangjin','chungnam','pyeongtaek','seosan','suncheon'])('%s에서 황사로 조정한 도착 위치로 월급을 판정한다', pack => {
    const s = game([0,1], 'sejong', pack);
    s.players[0].pos = tileCount(s)-2;
    const r = roll(s, [1,2]);
    expect(r.events[0]).toMatchObject({ type: 'dice', dice:[1,2], weather:{ name:'황사', steps:-1 } });
    expect(r.players[0]).toMatchObject({ pos:0, cash:s.players[0].cash+SALARY*2, weatherLap:0 });
    expect(seasonOf(r)).toBe(1);
    expect(forecast(r,0,true)?.name).toBe('수해 복구비');
    expect(s.players[0].laps).toBe(0);
  });
  it('첫 턴, 연습, 시티투어, 무인도, 단일 주사위, 만세 행진은 제외한다', () => {
    const s = game([0,0]);
    expect(forecast({...s,round:1},0,true)).toBeNull();
    expect(roll({...s,seasonEvents:false},[1,2]).players[0].pos).toBe(3);
    for (const patch of [{island:1},{oneDie:true},{march:true},{doubles:2}]) {
      expect(forecast({...s,players:[{...s.players[0],...patch}]},0,true)).toBeNull();
    }
  });
  it('꽃가루 약값을 한 번만 내고 더블은 유지한다', () => {
    const s = game([0,0]);
    const r = roll(s,[1,1]);
    expect(r.players[0].cash).toBe(s.players[0].cash-3*MAN);
    expect(r.again).toBe(true);
    expect(forecast(r,0,false)).toBeNull();
    expect(forecast(r,1,false)?.cash).toBe(-5*MAN);
    r.players.forEach(p=>p.laps=4);
    expect(forecast(r,0,false)?.cash).toBe(-3*MAN);
  });
  it('여름 면역과 약점, 현금 한도, 둑 지킴 보상', () => {
    const s = game([1,1]);
    expect(forecast(s,1,true)).toMatchObject({cash:0,affinity:'강점'});
    expect(roll(s,[1,2]).players[0].cash).toBe(s.players[0].cash-9*MAN);
    s.players[0].cash = MAN;
    expect(roll(s,[1,2]).players[0].cash).toBe(0);
    expect(forecast(s,0,false)?.cash).toBe(2*MAN);
  });
  it('가을에는 양쪽 모두 수확하고 겨울에는 실제 이동만 조절한다', () => {
    const s = game([2,2],'saimdang');
    expect(forecast(s,0,true)?.cash).toBe(14*MAN);
    expect(forecast(s,0,false)?.cash).toBe(10*MAN);
    expect(forecast(game([2,2],'heojun'),0,false)?.cash).toBe(3*MAN);
    expect(roll(game([3,3],'saimdang'),[1,2]).players[0].pos).toBe(1);
    expect(roll(game([3,3],'jeongho'),[1,2]).players[0].pos).toBe(3);
    expect(roll(game([3,3]),[1,2]).players[0].pos).toBe(2);
  });
  it('모든 캐릭터는 강한 계절과 약한 계절이 하나씩 있다', () => {
    for (const {id} of CHARACTERS) {
      const [strong,weak] = climate[id];
      expect(strong).not.toBe(weak);
      expect(forecast(game([strong,strong],id),0,true)?.affinity).toBe('강점');
      expect(forecast(game([weak,weak],id),0,true)?.affinity).toBe('약점');
    }
  });
});
