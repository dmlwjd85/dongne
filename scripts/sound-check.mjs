// Real MP3 playback against the built board, including a stalled first dice frame.
// The timestamps are browser events, not measurements at a physical speaker.
import {chromium} from 'playwright';
import { openAllCities } from './city-packs.mjs';
import assert from 'node:assert/strict';

const url=new URL(process.argv[2]||'http://localhost:4181/dongne/');
url.search='?pack=dangjin&render=tablet&quality=full&res=fast';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
try{
  const page=await browser.newPage({viewport:{width:1366,height:768},hasTouch:true,serviceWorkers:'block'});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route('https://fonts.googleapis.com/**',route=>route.abort());
  await page.addInitScript(()=>{
    const names=new WeakMap();
    const read=Response.prototype.arrayBuffer;
    Response.prototype.arrayBuffer=async function(){
      const data=await read.call(this);
      names.set(data,this.url.split('/').slice(-2).join('/').replace('.mp3',''));
      return data;
    };
    const decode=AudioContext.prototype.decodeAudioData;
    AudioContext.prototype.decodeAudioData=async function(data,...args){
      const buffer=await decode.call(this,data,...args);
      names.set(buffer,names.get(data));
      return buffer;
    };
    const select={
      'voice/season-spring':'#seasonCard','sfx/myturn':'#choiceDialog','sfx/roll':'.dt .dw',
      'sfx/double':'.dban','voice/double':'.dban','sfx/hop':'.pawn.go',
      'voice/salary-double':'.payday','sfx/coin':'#tollPop .coin',
      'sfx/sweep':'.construction','sfx/hammer':'.construction','sfx/build':'.construction'
    };
    const since=new Map();
    let frame=0;
    function sample(){
      frame++;
      for(const selector of new Set(Object.values(select))){
        const el=document.querySelector(selector);
        if(!el || !el.getClientRects().length || Number(getComputedStyle(el).opacity)<.01)since.delete(selector);
        else if(!since.has(selector))since.set(selector,{frame,t:performance.now()});
      }
      requestAnimationFrame(sample);
    }
    requestAnimationFrame(sample);
    window.log=[];
    const start=AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start=function(...args){
      const file=names.get(this.buffer);
      // Guide clips are named after their text, so look the cue up by its key.
      const name=['season-spring','double','salary-double'].map(k=>'voice/'+k).find(k=>DN.audio.clip(k.slice(6))==='voice/'+file+'.mp3') ?? file;
      const first=since.get(select[name]);
      if(select[name]) log.push({name,frames:first?frame-first.frame:-1,ms:first?Math.round(performance.now()-first.t):-1});
      return start.apply(this,args);
    };
    addEventListener('DOMContentLoaded',()=>{
      const observer=new MutationObserver(()=>{
        if(!document.querySelector('#dicefx .dt'))return;
        observer.disconnect();
        const until=performance.now()+160;
        while(performance.now()<until){ /* simulate a long paint */ }
      });
      observer.observe(document.querySelector('#dicefx'),{childList:true});
    });
  });
  await openAllCities(page);
  await page.goto(url.href);
  await page.locator('.depart').tap();
  const heard=name=>page.waitForFunction(n=>log.some(e=>e.name===n),name,{timeout:18000});
  await heard('sfx/myturn');
  await page.evaluate(()=>{void __dn.runScene('salary')});
  await heard('sfx/build');
  await page.waitForFunction(()=>__dn.sceneDone==='salary');
  await page.evaluate(()=>{void __dn.runScene('toll')});
  await heard('sfx/coin');
  const log=await page.evaluate(()=>window.log);
  console.table(log);
  assert.deepEqual(errors,[]);
  for(const name of ['voice/season-spring','sfx/myturn','sfx/roll','sfx/double','voice/double','sfx/hop',
      'voice/salary-double','sfx/sweep','sfx/hammer','sfx/build','sfx/coin']){
    const events=log.filter(e=>e.name===name);
    assert.equal(events.length,name==='sfx/hop'?2:1,name);
    assert.ok(events.every(e=>e.frames>=1),name+' before visible frame');
  }
}finally{await browser.close()}
