// Run against a production Vite preview. Inspect every selectable destination and the rendered north rail.
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { cityIds } from './city-packs.mjs';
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
  await page.goto(root+'?pack=seoul');
  const chart=page.locator('.chart');
  await chart.waitFor();
  await page.evaluate(()=>document.fonts.ready);
  assert.equal(await page.evaluate(()=>performance.getEntriesByType('resource').some(r=>r.name.includes('/tiles/'))),false);
  const ids=await chart.locator('button').evaluateAll(els=>els.map(e=>e.dataset.v));
  assert.deepEqual([...ids].sort(),cityIds);
  for(const [width,height] of [[320,640],[390,844],[740,360],[844,390],[1024,768],[1280,720],[1920,1080],[1366,768]]){
    await page.setViewportSize({width,height});
    await page.waitForTimeout(150);
    await snap('atlas-'+width);
    const issues=await chart.evaluate(el=>{
      const buttons=[...el.querySelectorAll('button')];
      return buttons.filter((e,i)=>{
        const a=e.getBoundingClientRect();
        const tap=document.elementFromPoint(a.x+a.width/2,a.y+a.height/2);
        return a.width<44 || a.height<38 || !e.contains(tap) || buttons.slice(i+1).some(b=>{
          const r=b.getBoundingClientRect();
          return a.left<r.right&&r.left<a.right&&a.top<r.bottom&&r.top<a.bottom;
        });
      }).map(e=>e.textContent);
    });
    assert.deepEqual(issues,[],String(width)+' · '+issues);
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
    const pin=chart.locator('[data-v='+id+']');
    if(await pin.getAttribute('aria-pressed')!=='true')
      await Promise.all([page.waitForEvent('load'),pin.tap()]);
    await chart.locator('[data-v='+id+'][aria-pressed=true]').waitFor();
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
  await chart.locator('[data-v=seoul]').click();
  await page.locator('[data-tab=make][aria-selected=true]').waitFor();
  await page.locator('[data-tab=join]').click();
  assert.equal(await chart.evaluate(el=>el.inert),true);
  assert.deepEqual(errors,[]);
}finally{await browser.close()}
