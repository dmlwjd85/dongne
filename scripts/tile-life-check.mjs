// Exercise the actual baked assets and check dormant states on a local tablet board.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import { cityIds, modelsFor } from './city-packs.mjs';
import { places } from '../src/living/tile-life.js';
import { citySkin } from '../src/living/city-skin.js';
import { hasCityMap } from '../src/living/dangjin36.js';
const root = process.argv[2] || 'http://localhost:4181/dongne/';
const only = process.argv[3]?.split(',');   // 도시를 쉼표로 적으면 그 도시만 본다
const browser = await chromium.launch({executablePath:process.env.CHROMIUM});
try {
  for (const id of cityIds.filter(c => !only || only.includes(c))) {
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
    const result=await p.evaluate(async capture=>{
      const wait=ms=>new Promise(r=>setTimeout(r,ms));
      const dn=__dn;
      const lots=DN.pack.tiles.flatMap((t,i)=>t.price?[i]:[]);
      const surfaces=()=>[...document.querySelectorAll('.tile-life')];
      const before=surfaces().length;
      // Check the decoded alpha, not the CSS box (which also holds the roof
      // of a purchased tile). Invert the two measured axes of the top face.
      const ink=document.createElement('canvas');
      ink.width=468;ink.height=576;
      const ctx=ink.getContext('2d',{willReadFrequently:true});
      const seen=new Set();
      for(const i of lots){
        const img=document.querySelector('.city-caps [data-cap="'+i+'"]');
        if(!img||img.hidden||img.getAnimations().length)throw Error('Missing flat tile '+i);
        await img.decode();
        if(seen.has(img.src))continue;
        seen.add(img.src);
        ctx.clearRect(0,0,468,576);
        ctx.drawImage(img,0,0,468,576);
        const data=ctx.getImageData(0,0,468,576).data;
        let printed=0;
        const det=9.25*7.55+1.74*1.94;
        for(let px=0;px<data.length;px+=4){
          if(data[px+3]<128)continue;
          const x=((px/4)%468+.5)/36-6.5,y=(Math.floor(px/4/468)+.5)/36-9.528;
          if(Math.abs(7.55*x+1.74*y)>.5*det || Math.abs(9.25*y-1.94*x)>.5*det)
            throw Error('구매 전 그림이 칸 경계를 벗어남 '+img.src);
          if(Math.max(data[px],data[px+1],data[px+2])-Math.min(data[px],data[px+1],data[px+2])>5)
            throw Error('구매 전 색상 '+img.src);
          printed++;
        }
        if(printed<87000)throw Error('빈 그림 '+img.src);
      }
      const levels=[];
      for(const level of [0,1,2,3]){
        for(const i of lots)dn.state().owners[i]={owner:i%4,level};
        await dn.ownAll(1,36);
        const list=surfaces();
        const check=document.querySelectorAll('.city-caps [hidden]').length===lots.length && list.every(el=>{
          const img=el.parentElement.querySelector('.city-model');
          // 종이는 빛이 닿는 만큼만 잘라 쓴다(tile-life.js reach). 기울기와 방향은 칸 그림과 같아야 한다
          const a=new DOMMatrix(img?.style.transform),b=new DOMMatrix(el.style.transform);
          return img?.naturalWidth===624 && Math.abs(a.a*b.b-a.b*b.a)<1e-3 && Math.abs(a.c*b.d-a.d*b.c)<1e-3;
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
      const full=surfaces().length;
      const released=lots.find(i=>DN.pack.tiles[i].kind==='spot');
      const previous=dn.state().owners[released];
      dn.state().owners[released]=null;
      await dn.ownAll(1,36);
      const reverted=!document.querySelector('.city-caps [data-cap="'+released+'"]').hidden &&
        !document.querySelector('.tile-life[data-tile="'+released+'"],.city-piece[data-tile="'+released+'"]');
      if(capture){
        dn.state().owners[released]=previous;
        await dn.ownAll(1,36);
      }
      return {before,prints:seen.size,reverted,count:lots.length,levels,still,paused,hidden,low,full};
    },Boolean(process.env.CAPTURE));
    console.log(id,JSON.stringify(result));
    assert.deepEqual(errors,[]);
    assert.equal(result.prints,Object.keys(modelsFor(id)).length+(citySkin(id)?.land?5:1));
    assert.ok(result.reverted,'소유권 해제 후 평면으로 복귀');
    assert.equal(result.before,0,'구매 전에는 움직이는 오브젝트가 없어야 합니다');
    for(const [count,aligned] of result.levels){assert.equal(count,result.count);assert.ok(aligned)}
    assert.deepEqual(result.still,[]);
    assert.ok(result.paused && result.hidden);
    assert.equal(result.low,0);assert.equal(result.full,result.count);
    if(process.env.CAPTURE)await p.screenshot({path:process.env.CAPTURE+'/'+id+'-all.jpg',quality:89});
    await p.close();
  }
}finally{await browser.close()}
