// Serve android/app/build/game after npm run build:play. Mock only the Play reply channel.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
try {
  const page=await browser.newPage({viewport:{width:1366,height:768}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.addInitScript(()=>{
    window.ops=[];
    let fullscreen=false;
    window.DongneScreen={postMessage:op=>{
      if(op==='toggle')fullscreen=!fullscreen;
      window.DongneScreen.onmessage({data:fullscreen?'on':'off'});
    }};
    window.DongnePlay={postMessage:raw=>{
      const request=JSON.parse(raw);
      window.ops.push(request);
      if(request.op==='sync')setTimeout(()=>window.DongnePlay.onmessage({data:JSON.stringify({
        owned:[],price:'₩2,900',status:'ok'})}),30);
    }};
  });
  const url=process.argv[2]||'http://127.0.0.1:3045/dongne/';
  await page.goto(url+'index.html?pack=seoul');
  await page.waitForSelector('[data-city-access]');
  assert.equal(await page.locator('[data-do=play]').count(),0);
  await page.locator('#home [data-fullscreen]').click();
  assert.equal(await page.locator('#top [data-fullscreen]').getAttribute('aria-pressed'),'true');
  await page.locator('#home [data-fullscreen]').click();
  assert.equal(await page.locator('#home [data-fullscreen]').getAttribute('aria-pressed'),'false');
  await page.goto(url+'index.html?pack=seosan');
  await page.waitForSelector('[data-city-access]');
  assert.equal(await page.locator('[data-do=play],[data-do=tutorial],#scene:visible').count(),0);
  assert.equal(await page.locator('[data-do=watch]').count(),1);
  await page.click('[data-tab=make]');
  assert.equal(await page.locator('[data-do=make]').count(),0);
  await page.click('[data-tab=join]');
  assert.equal(await page.locator('[data-do=join]').count(),1);
  await page.click('[data-tab=here]');
  await page.click('[data-city-access]');
  await page.waitForSelector('.play-shop .primary:enabled');
  await page.click('.play-shop .primary');
  assert.deepEqual(await page.evaluate(()=>ops.at(-1)),{op:'buy',product:'city_seosan'});
  const reply=(owned,status)=>page.evaluate(data=>DongnePlay.onmessage({data:JSON.stringify(data)}),{owned,status,price:'₩2,900'});
  await reply([],'pending');
  assert.equal(await page.locator('[data-do=play]').count(),0);
  await page.click('[data-redeem]');
  assert.equal(await page.evaluate(()=>ops.at(-1).op),'redeem');
  await page.click('[data-restore]');
  await page.waitForTimeout(100);
  await reply(['city_chungnam'],'ok');
  assert.equal(await page.locator('[data-do=play]').count(),0);
  await reply(['city_seosan'],'ok');
  await page.click('.play-shop .primary');
  await page.waitForSelector('[data-do=play]');
  await reply([],'ok');
  await page.waitForSelector('[data-city-access]');
  await page.click('[data-v=dangjin]');
  await page.waitForSelector('[data-do=play]');
  await page.click('[data-do=play]');
  await page.waitForSelector('.aim-roll');
  assert.equal(await page.evaluate(()=>DN.pack.id),'dangjin');
  assert.deepEqual(errors,[]);
  console.log('Free city, locked host, free guest, purchase, pending, code, owned city and revocation OK');
}finally{await browser.close()}
