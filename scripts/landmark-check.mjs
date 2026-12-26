// Run against a built tablet preview. Write review frames outside the shipping assets.
import {citySkin} from '../src/living/city-skin.js';
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';

const [root='http://localhost:4181/dongne/',pack='seosan',out='test-results/landmarks']=process.argv.slice(2);
const models=JSON.parse(readFileSync(`src/packs/${pack}/models.json`,'utf8'));
mkdirSync(out,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
try{
  const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2,
    isMobile:true,hasTouch:true,serviceWorkers:'block'});
  const errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('response',res=>{if(res.status()>=400) errors.push(res.url())});
  await page.goto(root+'?mode=direct&quality=full&res=fast&seed=7&pack='+pack);
  await page.waitForSelector('#world.ready');
  await page.evaluate(()=>{__dn.stop();return document.fonts.ready});
  await page.waitForSelector('#seasonCard',{state:'hidden'});
  const packName=await page.evaluate(()=>DN.pack.name);
  for(let level=-1;level<=3;level++){
    const result=await page.evaluate(async({level,models,pack,lands})=>{
      const dn=window.__dn;
      if(DN.pack.id!==pack)throw Error(DN.pack.id);
      const spots=DN.pack.tiles.flatMap((t,i)=>t.kind==='spot'?[i]:[]);
      const homes=DN.pack.tiles.flatMap((t,i)=>t.kind==='land'?[i]:[]);
      const lots=spots.concat(homes);
      if(level>=0){
        for(const i of lots)dn.state().owners[i]={owner:i%4,level};
        // The stride skips every purchasable lot. Only repaint the test state.
        await dn.ownAll(1,DN.pack.tiles.length);
      }
      await new Promise(requestAnimationFrame);
      for(const i of lots){
        const home=homes.includes(i), north=DN.pack.tiles.length===36&&i>=10&&i<=17;
        const own=home&&lands?.[DN.pack.tiles[i].group]; // 고장만의 동네 그림(city-skin.js)
        const key=own?own:home?(north&&level>0?'land-north':'land'):models[DN.pack.tiles[i].name];
        const prefix=home?'/city/':'/city/'+pack+'/';
        const cap=document.querySelector('.city-caps [data-cap="'+i+'"]');
        const owned=document.querySelectorAll('.city-piece[data-tile="'+i+'"] img.city-model');
        if(!key||!cap||cap.hidden!==(level>=0)||owned.length!==Number(level>=0))throw Error('Layer count '+i);
        const img=level<0?cap:owned[0];
        await img.decode();
        if(level>=0&&(!img.src.endsWith(prefix+key+'-'+level+'.webp')||img.naturalWidth!==468||img.naturalHeight!==576))throw Error(img.src);
      }
      return {spots:spots.length,homes:homes.length,errors:dn.errors};
    },{level,models,pack,lands:citySkin(pack)?.land&&[0,1,2,3,4].map(group=>citySkin(pack).land({group}))});
    assert.equal(result.spots,Object.keys(models).length);
    assert.deepEqual(result.errors,[]);
    await page.screenshot({path:join(out,`${pack}-${level}.jpg`),quality:95,scale:'css'});
    console.log(pack,level,result);
  }
  const focus=await page.evaluate(()=>DN.pack.tiles.findIndex(t=>t.kind==='spot'));
  await page.evaluate(i=>__dn.zoomTo(i,true),focus);
  await page.screenshot({path:join(out,pack+'-focus.jpg'),quality:95,scale:'css'});
  await page.evaluate(()=>__dn.zoomOut());
  assert.deepEqual(errors,[]);
  // Inspect all of the actual served sprites side-by-side, without board motion,
  // labels or weather hiding duplicates. Also produce a larger final tier sheet.
  const sheet=await browser.newPage();
  await sheet.goto(new URL('img/city/land-0.webp',root).href);
  for(const final of [false,true]){
    const art=await sheet.evaluate(async({models,pack,root,final,packName})=>{
      const names=Object.entries(models),canvas=document.createElement('canvas');
      const levels=final?[3]:[-1,0,1,2,3], size=final?402:224;
      const row=final?522:264;
      canvas.width=final?1744:1480;
      canvas.height=156+row*(final?Math.ceil(names.length/4):names.length);
      const c=canvas.getContext('2d');
      c.fillStyle='#f7edd8';c.fillRect(0,0,canvas.width,canvas.height);
      c.fillStyle='#173b3c';c.fillRect(0,0,canvas.width,132);
      c.textBaseline='middle';c.font='bold 32px "Noto Serif CJK KR",serif';
      c.fillStyle='#ffdf98';c.fillText(final?'동네방네   /   '+packName+' 명소':packName+'   /   명소 검수',42,65);
      c.font='bold 27px "Noto Sans CJK KR", sans-serif';c.textAlign='center';
      if(!final)['구매 전','명소','이름난 명소','대표 명소','랜드마크'].forEach((t,j)=>c.fillText(t,400+j*235,68));
      else{c.textAlign='right';c.fillText('랜드마크   ·   '+names.length+'곳',canvas.width-51,65)}
      const unique=new Set();
      for(const [i,[name,key]] of names.entries()){
        const x=final?230+(i%4)*428:145,y=140+(final?Math.floor(i/4):i)*row;
        c.textAlign='center';c.fillStyle='#183738';
        c.font='bold '+(final?31:26)+'px "Noto Serif CJK KR",serif';
        c.fillText(name,x,y+(final?487:row/2));
        c.fillStyle='#dcc9a3';c.fillRect(final?x-189:30,y+row-1,final?378:canvas.width-60,2);
        for(const [j,l] of levels.entries()){
          const src=new URL('img/city/'+pack+'/'+key+'-'+l+'.webp',root).href;
          const data=await (await fetch(src)).arrayBuffer();
          const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data))).join('.');
          if(unique.has(digest))throw Error('Repeated artwork '+src);
          unique.add(digest);
          const image=await createImageBitmap(new Blob([data],{type:'image/webp'}));
          c.drawImage(image,(final?x:400+235*j)-size/2,y-(final?18:10),size,size*16/13);
          image.close();
        }
      }
      return canvas.toDataURL('image/webp',.945);
    },{models,pack,root,final,packName});
    writeFileSync(join(out,pack+(final?'-landmarks':'-levels')+'.webp'),Buffer.from(art.split(',')[1],'base64'));
  }
}finally{
  await browser.close();
}
