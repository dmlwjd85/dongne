// Exercise the actual baked assets and check dormant states on a local tablet board.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import { cityIds, modelsFor } from './city-packs.mjs';
import { places } from '../src/living/tile-life.js';
import { hasCityMap } from '../src/living/dangjin36.js';
const root = process.argv[2] || 'http://localhost:4181/dongne/';
const browser = await chromium.launch({executablePath:process.env.CHROMIUM});
try {
  for (const id of cityIds) {
    if (!['dangjin','chungnam'].includes(id)) assert.ok(hasCityMap(id),id+' 지도 연결');
    for(const [name,key] of Object.entries(modelsFor(id))) {
      assert.ok(Object.hasOwn(places,key),id+' '+name+' 움직임 누락');
    }
    const p = await browser.newPage({viewport:{width:1440,height:900},hasTouch:true,serviceWorkers:'block'});
    const errors=[];
    p.on('pageerror',e=>errors.push(e.message));
    await p.goto(root+'?mode=direct&pack='+id+'&quality=full&render=tablet&seed=7&speed=4');
    await p.waitForSelector('.aim-roll');
    assert.equal(await p.evaluate(()=>DN.pack.id),id);
    await p.evaluate(()=>__dn.stop());
    await p.waitForTimeout(420);
    const result=await p.evaluate(async()=>{
      const wait=ms=>new Promise(r=>setTimeout(r,ms));
      const dn=__dn;
      const lots=DN.pack.tiles.flatMap((t,i)=>t.price?[i]:[]);
      const surfaces=()=>[...document.querySelectorAll('.tile-life')];
      const before=surfaces().length;
      const levels=[];
      for(const level of [0,1,2,3]){
        for(const i of lots)dn.state().owners[i]={owner:i%4,level};
        await dn.ownAll(1,36);
        const list=surfaces();
        const check=list.every(el=>{
          const img=el.parentElement.querySelector('.city-model');
          return img?.naturalWidth===468 && img.style.transform===el.style.transform;
        });
        levels.push([list.length,check]);
      }
      const initial=surfaces().map(c=>c.toDataURL());
      const moving=new Set();
      for(let sample=0;sample<12;sample++){
        await wait(240);
        surfaces().forEach((c,i)=>{if(initial[i]!==c.toDataURL())moving.add(i)});
      }
      const still=surfaces().filter((_,i)=>!moving.has(i)).map(c=>+c.dataset.tile);
      dn.pause(true);
      const snapshot=surfaces().map(el=>el.toDataURL());
      await wait(290);
      const paused=surfaces().every((c,i)=>snapshot[i]===c.toDataURL());
      dn.pause(false);
      const inbound=dn.zoomTo(12,true);
      const hidden=!document.querySelector('#world.zooming')||surfaces().every(c=>getComputedStyle(c).visibility==='hidden');
      await inbound;await dn.zoomOut();
      GFX.cycleGfx();
      const low=surfaces().length;
      GFX.cycleGfx();
      await wait(490);
      return {before,count:lots.length,levels,still,paused,hidden,low,full:surfaces().length};
    });
    console.log(id,JSON.stringify(result));
    assert.deepEqual(errors,[]);
    assert.equal(result.before,result.count);
    for(const [count,aligned] of result.levels){assert.equal(count,result.count);assert.ok(aligned)}
    assert.deepEqual(result.still,[]);
    assert.ok(result.paused && result.hidden);
    assert.equal(result.low,0);assert.equal(result.full,result.count);
    if(process.env.CAPTURE)await p.screenshot({path:process.env.CAPTURE+'/'+id+'-all.jpg',quality:89});
    await p.close();
  }
}finally{await browser.close()}
