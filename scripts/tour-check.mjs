import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {openAllCities} from './city-packs.mjs';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
const origin=process.argv[2]||'http://localhost:4181/dongne/';
try{
 await Promise.all([false,true].map(async promo=>{
  const page=await browser.newPage({viewport:{width:1366,height:768},serviceWorkers:'block'});
  const errors=[];
  page.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});
  page.on('response',r=>{if(r.status()>=400){console.log(r.url());errors.push(r.url())}});
  await page.route('https://fonts.googleapis.com/**',r=>r.abort());
  const snap=async name=>{if(process.env.CAPTURE)await page.screenshot({path:process.env.CAPTURE+'/'+name+'.jpg',quality:90})};
  await openAllCities(page);
  await page.goto(origin+'?pack=seosan&render=tablet&quality=full&res=fast&speed=4&mode=auto'+(promo?'&promo=1':''));
  await page.waitForSelector('#world.ready');
  if(!promo){
    await page.waitForSelector('[data-vote=buy]');
    await page.click('#pauseBtn');
    await page.waitForTimeout(1200);
    assert.equal(await page.locator('[data-vote=buy]').count(),1);
    await page.click('#pauseBtn');
    await snap('tour-prompt');
    await page.click('[data-vote=buy]');
    await page.waitForSelector('.tour-talk[role=status]');
    console.log(await page.innerText('.tour-talk'));
  }else{
    await page.waitForFunction(()=>document.querySelector('.tour-poster h2')?.textContent.includes('삼길포항'));
    await snap('tour-display');
    assert.equal(await page.locator('.tour-question').count(),0);
  }
  await page.waitForSelector('.tour-ranks',{timeout:210000});
  assert.equal(await page.locator('.tour-ranks li').count(),4);
  console.log(promo,await page.innerText('.tour-ranks'));
  assert.deepEqual(await page.evaluate(()=>__dn.state().players.map(x=>x.laps)),[1,1,1,1]);
  assert.deepEqual(await page.evaluate(()=>__dn.errors),[]);
  if(promo){
    assert.equal(await page.locator('#win button').count(),0);
    await page.waitForFunction(()=>__dn.state().seq<4 && !__dn.finished);
    assert.equal(await page.locator('.tour-poster').count(),1);
  }else{
    await snap('tour-end');
    await page.click('#tourPlay');
    await page.waitForSelector('.aim-roll');
    assert.equal(await page.locator('.watch-tour,.tour-question').count(),0);
    assert.equal(await page.evaluate(()=>__dn.state().players[0].bot),false);
  }
  assert.deepEqual(errors,[]);
  console.log(promo?'display loop OK':'advice and play OK');
 }));
}finally{await browser.close()}
