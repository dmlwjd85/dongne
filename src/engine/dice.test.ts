import { afterEach, expect, it, vi } from 'vitest';
import { randomBelow, throwDice } from './rng';
import { actLive, createGame } from './engine';

afterEach(() => { vi.restoreAllMocks(); });

it('일반 굴림은 36가지 순서쌍을 모두 쓰고 합계 7은 여섯 가지다', () => {
  const counts=Array<number>(13).fill(0);
  for (let a=0;a<6;a++) for(let b=0;b<6;b++) {
    const draws=[a,b];
    const pair=throwDice(n=>{expect(n).toBe(6);return draws.shift()!;},undefined,.5,false);
    expect(pair).toEqual([a+1,b+1]);
    counts[pair[0]+pair[1]]++;
  }
  expect(counts.slice(2)).toEqual([1,2,3,4,5,6,5,4,3,2,1]);
});

it.each([0,1])('홀짝 조준 %i 성공 시 원하는 18가지 조합을 한 번씩만 쓴다',gauge=>{
  const pairs=new Set<string>();
  for(let i=0;i<18;i++){
    const pair=throwDice(n=>n===100?29:i,gauge,.3,false);
    expect(pair.every(d=>d>=1&&d<=6)).toBe(true);
    expect((pair[0]+pair[1])%2).toBe(1-gauge);
    pairs.add(pair.join());
  }
  expect(pairs.size).toBe(18);
  expect(throwDice(n=>n===100?30:2,gauge,.3,false)).toEqual([3,3]);
  expect(throwDice(()=>5,gauge,.3,true)).toEqual([6]);
});

it('6으로 나눠 떨어지지 않는 마지막 네 값은 버리고 새로 뽑는다',()=>{
  const words=[0xffffffff,0xfffffffc,5];
  vi.spyOn(crypto,'getRandomValues').mockImplementation(a=>{(a as Uint32Array)[0]=words.shift()!;return a;});
  expect(randomBelow(6)).toBe(5);
  expect(words).toHaveLength(0);
});

it('실제 판은 같은 상태에서도 매번 새 난수를 쓰며 연속된 7도 강제로 바꾸지 않는다',()=>{
  const state=createGame([{id:'a',name:'a',bot:false},{id:'b',name:'b',bot:true}],{pack:'seoul',seed:7});
  const words=Array.from({length:6},(_,i)=>[i,5-i]).flat();
  const random=vi.spyOn(crypto,'getRandomValues').mockImplementation(a=>{(a as Uint32Array)[0]=words.shift()!;return a;});
  for(let i=0;i<6;i++){
    const result=actLive(state,state.turn,{type:'roll'});
    if(!result.ok) throw Error(result.error);
    expect(result.state.events).toContainEqual(expect.objectContaining({dice:[i+1,6-i]}));
  }
  expect(random).toHaveBeenCalledTimes(12);
});
