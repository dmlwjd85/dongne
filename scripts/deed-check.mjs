// CHROMIUM=/usr/bin/chromium node scripts/deed-check.mjs http://127.0.0.1:4181/dongne/
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { cityIds } from './city-packs.mjs';

const only=process.argv[3]?.split(',');   // 도시를 쉼표로 적으면 그 도시만 본다
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
const sizes=[[1920,1080],[3840,2160],[1280,720],[1024,600],[900,460],[844,390],[740,360],[390,844],[320,568]];
try {
  for(const pack of cityIds.filter(c=>!only||only.includes(c))){
    const page=await browser.newPage({serviceWorkers:'block'});
    const url=new URL(process.argv[2]||'http://127.0.0.1:4181/dongne/');
    url.search=new URLSearchParams({pack,mode:'direct',render:'tablet',quality:'full',seed:7});
    await page.goto(url.href);
    await page.waitForSelector('#world.ready');
    assert.equal(await page.evaluate(()=>DN.pack.id),pack);
    await page.evaluate(async()=>{
      const dn=window.__dn;
      dn.stop();
      await document.fonts.ready;
      const state=dn.state();
      state.players.forEach(p=>p.name='대한민국만세');
      const lots=DN.pack.tiles.flatMap((t,i)=>t.price?[i]:[]);
      for(const i of lots){
        state.owners[i]={owner:0,level:3};
        const doc=dn.deedPaper(DN.pack.tiles[i].name,'대한민국만세','세종대왕',12340000,100);
        doc.style.visibility='hidden';
        document.querySelector('#stage').appendChild(doc);
      }
      document.querySelector('#mine [data-mine="0"]').click();
    });
    for(const [width,height] of sizes){
      await page.setViewportSize({width,height});
      const result=await page.evaluate(()=>{
        const bad=[];
        const rect=e=>e.getBoundingClientRect();
        function inside(el,outer){
          const a=rect(el),b=rect(outer);
          if(!a.width||!a.height||a.left<b.left-1||a.right>b.right+1||a.top<b.top-1||a.bottom>b.bottom+1||
             el.scrollWidth>el.clientWidth+1||el.scrollHeight>el.clientHeight+1)
            bad.push([el.tagName,el.className,el.textContent.slice(0,20),a.width,a.height,el.scrollWidth,el.scrollHeight]);
        }
        const papers=document.querySelectorAll('.deed .paper');
        for(const p of papers){
          inside(p,document.querySelector('#stage'));
          for(const el of p.querySelectorAll('.hd,h3,dt,dd,.foot,.seal'))inside(el,p);
          const title=p.querySelector('h3');
          if(rect(title).height>parseFloat(getComputedStyle(title).lineHeight)+1)bad.push(title.textContent);
          const seal=rect(p.querySelector('.seal'));
          if(seal.left<rect(p.querySelector('.foot')).right||seal.top<rect(p.querySelector('dl')).bottom)bad.push('도장 겹침');
        }
        const counts=[];
        for(const mode of ['mine','win']){
          document.querySelector('#mine [data-view="'+mode+'"]')?.click();
          const cards=document.querySelectorAll('#mine .mc');
          counts.push(cards.length);
          for(const card of cards){
            inside(card,document.querySelector('#mine'));
            for(const e of card.querySelectorAll('b,small'))inside(e,card);
          }
        }
        return {papers:papers.length,counts,bad:bad.slice(0,3)};
      });
      assert.equal(result.papers,27);
      assert.deepEqual(result.counts,[27,27]);
      if(result.bad.length)console.log(pack,width,height,result.bad);
      if(result.bad.length)process.exitCode=1;
    }
    console.log(pack,sizes.length,'sizes tested');
    await page.close();
  }
} finally { await browser.close(); }
