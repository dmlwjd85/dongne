// Run against the built preview. DPR 2 tests 4K compositing, not physical tablet performance.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import { cityIds } from './city-packs.mjs';
const url=new URL(process.argv[2]||'http://localhost:4181/dongne/');
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
try {
  const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2,
    isMobile:true,hasTouch:true,serviceWorkers:'block'});
  const errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('response',res=>{if(res.status()>=400)errors.push(res.url())});
  for(const pack of cityIds){
    url.search='?pack='+pack+'&mode=direct&quality=full&res=fast&seed=7';
    await page.goto(url.href);
    await page.waitForSelector('#world.ready');
    assert.equal(await page.getAttribute('#stage','data-renderer'),'tablet-fast');
    const stats=await page.evaluate(async()=>{
      const dn=window.__dn;
      dn.stop();
      const t=dn.TILES;
      const area=i=>Math.abs(t[i].u[0]*t[i].v[1]-t[i].u[1]*t[i].v[0]);
      const gaps=t.flatMap((tile,i)=>{
        if(i%9===0||i%9===8)return [];
        const next=t[i+1],axis=Math.floor(i/9)%2?'w':'d';
        return [Math.hypot(...tile.c.map((c,k)=>c-next.c[k]))-(tile[axis]+next[axis])/2];
      });
      await dn.ownAll(3);
      await document.fonts.ready;
      await new Promise(requestAnimationFrame);
      const zoom=dn.zoomTo(35,true);
      const board=document.querySelector('.zooming .zoom-board'),texture=board && board.width*board.height;
      await zoom;
      await dn.zoomOut();
      return {texture,near:area(32)/area(13),min:Math.min(...gaps),max:Math.max(...gaps),
        count:t.filter(tile=>tile.wide).length,errors:dn.errors};
    });
    console.log(pack,stats);
    assert.equal(stats.count,32);
    assert.ok(stats.texture>1e6 && stats.texture<=2048*2048*1.01,'움직이는 판의 화소 '+stats.texture);
    assert.ok(stats.near>1.30 && stats.min>=0 && stats.max<=9);
    assert.deepEqual(stats.errors,[]);
    assert.equal(await page.evaluate(()=>DN.pack.id),pack);
    const arrival=await page.evaluate(()=>DN.arriveLine(9)?.key);
    assert.ok(arrival,pack+' 무인도 도착 안내');
    await page.mouse.click(16,130);
    const cues=await page.evaluate(async()=>{
      const calls=[],audio=window.DN.audio,say=audio.say.bind(audio);
      audio.say=(key,...args)=>{calls.push(key);return say(key,...args)};
      await window.__dn.runScene('island');
      return calls;
    });
    console.log(pack,cues);
    assert.deepEqual(cues.filter(k=>k.startsWith('island-') || k.endsWith('arrive-9')),
      [arrival,'island-wait','island-double']);
  }
  assert.deepEqual(errors,[]);
}finally{
  await browser.close();
}
