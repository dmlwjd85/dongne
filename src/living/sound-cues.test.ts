import {afterEach, describe, expect, it, vi} from 'vitest';
import {AudioMix} from '../voice/audio';
import {sceneCues} from './sound-cues';

function setup(){
  vi.useFakeTimers();
  vi.stubGlobal('document',{hidden:false});
  vi.stubGlobal('addEventListener',vi.fn());
  let index=0, game=1, paused=false;
  const work=new Map<number,FrameRequestCallback>();
  vi.stubGlobal('requestAnimationFrame',(fn:FrameRequestCallback)=>{work.set(++index,fn);return index});
  vi.stubGlobal('cancelAnimationFrame',(id:number)=>work.delete(id));
  const frame=()=>{
    const callbacks=[...work.values()];
    work.clear();
    callbacks.forEach(fn=>fn(performance.now()));
  };
  const audio=new AudioMix('/',[]);
  const screen={isConnected:true};
  const node=screen as Element;
  const cues=sceneCues(audio,()=>game,()=>paused);
  return {audio,screen,node,cues,frame,reset:()=>game++,pause:()=>{paused=true}};
}

afterEach(()=>{
  vi.restoreAllMocks();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe('화면에 맞춘 효과음과 대사',()=>{
  it('통행료는 시간이 지나도 첫 동전이 날아가는 프레임을 그려야 들린다',async()=>{
    const {audio,cues,node,frame}=setup();
    const fx=vi.spyOn(audio,'fx').mockImplementation(()=>{});
    const run={currentTime:0,playState:'running'};
    cues.fx(node,'coin',1,.8,{run:run as Animation,at:350});
    await vi.advanceTimersByTimeAsync(400);
    frame();frame();
    expect(fx).not.toHaveBeenCalled();
    run.currentTime=355;
    frame();
    expect(fx).toHaveBeenCalledTimes(1);
  });
  it('소리가 귀에 닿기까지 걸리는 만큼 먼저 낸다',()=>{
    const {audio,cues,node,frame}=setup();
    const fx=vi.spyOn(audio,'fx').mockImplementation(()=>{});
    vi.spyOn(audio,'lag','get').mockReturnValue(90);
    const run={currentTime:255,playState:'running'};
    cues.fx(node,'coin',1,.8,{run:run as Animation,at:350});
    frame();
    expect(fx).not.toHaveBeenCalled();
    run.currentTime=262;
    frame();
    expect(fx).toHaveBeenCalledTimes(1);
  });
  it('이미 그린 장면의 소리는 기다리지 않는다',()=>{
    const {audio,cues,node}=setup();
    const fx=vi.spyOn(audio,'fx').mockImplementation(()=>{});
    cues.fx(node,'hammer',1,1,{painted:true});
    expect(fx).toHaveBeenCalledTimes(1);
  });
  it.each(['pause','reset','mute','remove','hide'])('%s 이후 이전 장면을 재생하지 않는다',async reason=>{
    const {audio,cues,node,screen,frame,pause,reset}=setup();
    const fx=vi.spyOn(audio,'fx').mockImplementation(()=>{});
    const say=vi.spyOn(audio,'say').mockResolvedValue();
    cues.fx(node,'double');
    const voice=cues.say(node,'double');
    if(reason==='pause')pause();
    if(reason==='reset')reset();
    if(reason==='mute'){audio.toggleVoice();audio.toggleVoice()}
    if(reason==='remove')screen.isConnected=false;
    if(reason==='hide')vi.stubGlobal('document',{hidden:true});
    frame();frame();
    await voice;
    expect(say).not.toHaveBeenCalled();
    expect(fx).not.toHaveBeenCalled();
  });
  it('프레임이 끊기면 대사를 건너뛰고 차례를 돌려준다',async()=>{
    const {audio,cues,node,frame}=setup();
    const say=vi.spyOn(audio,'say').mockResolvedValue();
    const voice=cues.say(node,'double');
    await vi.advanceTimersByTimeAsync(800);
    await voice;
    frame();frame();
    expect(say).not.toHaveBeenCalled();
  });
});
