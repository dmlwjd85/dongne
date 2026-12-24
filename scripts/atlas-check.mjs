// Run against a production Vite preview. Inspect every selectable destination and the rendered north rail.
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { cityIds, openAllCities } from './city-packs.mjs';
import { mkdirSync } from 'node:fs';
const [root='http://localhost:4181/dongne/',out]=process.argv.slice(2);
if(out)mkdirSync(out,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
try{
  const page=await browser.newPage({viewport:{width:1366,height:768},serviceWorkers:'block',hasTouch:true});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('response',r=>{if(r.status()>=400&&r.url().startsWith(root))errors.push(r.url())});
  const snap=async name=>{if(out)await page.screenshot({path:out+'/'+name+'.png'})};
  await openAllCities(page);
  await page.goto(root+'?pack=seoul');
  const chart=page.locator('.chart');
  await chart.waitFor();
  await page.evaluate(()=>document.fonts.ready);
  assert.equal(await page.evaluate(()=>performance.getEntriesByType('resource').some(r=>r.name.includes('/tiles/'))),false);
  const regions=await chart.locator('[data-region]').evaluateAll(els=>els.map(e=>e.dataset.region));
  const ids=cityIds;
  // 권역을 열어 도시를 찾는다. 전국 → 권역 → 도시 순서로 누른다.
  const pinOf=async id=>{
    for(const region of regions){
      const whole=chart.locator('.whole');
      if(await whole.isVisible())await whole.click();
      await chart.locator('[data-region='+region+']').click();
      const pin=chart.locator('[data-v='+id+']');
      if(await pin.count())return pin;
    }
    throw Error('지도에 없는 도시 '+id);
  };
  for(const [width,height] of [[320,640],[390,844],[740,360],[844,390],[1024,768],[1280,720],[1920,1080],[1366,768]]){
    await page.setViewportSize({width,height});
    await page.waitForTimeout(150);
    let seen=0;
    for(const region of [null,...regions]){
    if(await chart.locator('.whole').isVisible())await chart.locator('.whole').click();
    if(region)await chart.locator('[data-region='+region+']').click();
    await page.waitForTimeout(380);
    seen+=await chart.locator('[data-v]').count();
    await snap('atlas-'+width+'-'+(region??'whole'));
    const issues=await chart.evaluate(el=>{
      el.scrollIntoView({block:'nearest'});
      const buttons=[...el.querySelectorAll('button:not([hidden])')];
      return buttons.filter((e,i)=>{
        const a=e.getBoundingClientRect();
        const tap=document.elementFromPoint(a.x+a.width/2,a.y+a.height/2);
        return a.width<44 || a.height<38 || !e.contains(tap) || buttons.slice(i+1).some(b=>{
          const r=b.getBoundingClientRect();
          return a.left<r.right-1&&r.left<a.right-1&&a.top<r.bottom-1&&r.top<a.bottom-1;
        });
      }).map(e=>e.textContent);
    });
    assert.deepEqual(issues,[],width+' '+(region??'전국')+' · '+issues);
    }
    assert.ok(seen>=86,width+' · 도시 '+seen);
    await chart.locator('.whole').click();
  }
  await page.locator('#home [data-fullscreen]').click();
  await page.waitForFunction(()=>document.fullscreenElement);
  await page.locator('.view-board').click();
  await page.locator('.atlas-preview img').evaluate(el=>el.decode());
  await page.keyboard.press('Escape');
  await page.locator('.depart').click();
  await page.locator('.aim-roll').waitFor();
  await page.locator('#top [data-fullscreen]').click();
  await page.waitForFunction(()=>!document.fullscreenElement);
  await page.locator('#turnBanner').waitFor({state:'hidden'});
  await snap('turn');
  const scale=await page.evaluate(()=>{
    const height=s=>document.querySelector(s).getBoundingClientRect().height;
    return height('.pawn.turn img')/height('.pawn:not(.turn) img');
  });
  assert.ok(scale>1.4&&scale<1.8);
  await page.locator('#homeBtn').click();
  for(const id of ids){
    if(await page.evaluate(()=>DN.pack.id)!==id){
      const pin=await pinOf(id);
      await pin.tap();
      assert.equal(await pin.getAttribute('aria-pressed'),'true');
      await Promise.all([page.waitForEvent('load'),page.locator('.depart').click()]);
    }
    await page.locator('.depart').waitFor();
    assert.equal(await page.evaluate(()=>DN.pack.id),id);
    assert.ok(await page.evaluate(()=>performance.getEntriesByType('resource').filter(r=>r.name.includes('/assets/map-')).length<=1));
    await page.locator('.depart').click();
    await page.waitForSelector('#world.ready');
    await page.waitForSelector('#seasonCard',{state:'hidden'});
    await page.locator('#turnBanner').waitFor({state:'hidden'});
    await page.evaluate(()=>__dn.stop());
    await page.evaluate(()=>__dn.ownAll(3));
    await page.waitForTimeout(500);
    await snap('board-'+id);
    const labels=await page.evaluate(()=>{
      const names=[...document.querySelectorAll('.bp.tp')];
      const regions=[...document.querySelectorAll('#nms .mn')].map(e=>e.getBoundingClientRect());
      const overlaps=[];
      for(const el of names){
        const a=el.getBoundingClientRect();
        if(regions.some(b=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>2&&
          Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>2))overlaps.push(el.textContent);
      }
      return [names.length,overlaps];
    });
    console.log(id,labels);
    assert.deepEqual(labels,[8,[]]);
    await page.locator('#homeBtn').click();
  }
  await page.locator('[data-tab=make]').click();
  await (await pinOf('dangjin')).click();
  await page.locator('.depart').click();
  await page.locator('[data-tab=make][aria-selected=true]').waitFor();
  await page.locator('[data-tab=join]').click();
  assert.equal(await chart.evaluate(el=>el.inert),true);
  assert.deepEqual(errors,[]);
}finally{await browser.close()}
