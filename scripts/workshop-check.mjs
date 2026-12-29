// Exercise the real game, including roll input and all six construction stages.
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
try{
  const pc=process.argv.includes('--pc');
  const page=await browser.newPage({hasTouch:!pc,reducedMotion:pc?'reduce':'no-preference',serviceWorkers:'block',viewport:{width:1366,height:768}});
  const url=new URL(process.argv[2]||'http://localhost:4181/dongne/');
  url.search='?scene=workshop&pack=suncheon&render=tablet&quality=full&res=fast&seed=7';
  if(process.env.PACK)url.searchParams.set('pack',process.env.PACK);
  const errors=[];
  page.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});
  page.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
  const capture=async name=>{
    if(process.env.CAPTURE)await page.screenshot({path:process.env.CAPTURE+'/'+name+'.jpg',quality:90});
  };
  await page.goto(url.href);
  await page.waitForSelector('.workshop-play',{timeout:18000});
  await page.evaluate(()=>{
    const original=DN.audio.fx.bind(DN.audio);
    window.sounds=[];
    DN.audio.fx=(name,...rest)=>{
      if(['hammer','sweep','build','landmark','drum'].includes(name))sounds.push(name);
      return original(name,...rest);
    }
  });
  await capture('city-start');
  if(pc)await page.click('.workshop-play');
  else await page.tap('.workshop-play');
  await page.waitForSelector('.construction',{timeout:6500});
  await page.waitForTimeout(372);
  await capture('city-work');
  await page.waitForFunction(()=>sounds.length>=3);
  await page.waitForTimeout(540);
  await capture('city-hanok');
  await page.waitForFunction(()=>sounds.length>=9);
  await page.waitForTimeout(540);
  await capture('city-urban');
  await page.waitForFunction(()=>sounds.length>=21);
  await page.waitForTimeout(540);
  await capture('city-temple');
  await page.waitForFunction(()=>__dn.sceneDone==='workshop');
  assert.equal(await page.locator('.construction').count(),0);
  // 집은 망치질 끝에 완성음이 나고, 명소는 자라며 화음이 울린 뒤 북소리와 함께 내려앉는다.
  assert.deepEqual(await page.evaluate(()=>sounds),[...Array(3).fill(['sweep','hammer','build']),...Array(3).fill(['sweep','hammer','landmark','drum'])].flat());
  console.log('All six stages and audio cues complete.');
  if(pc)await page.click('#tryRoll');
  else await page.tap('#tryRoll');
  await page.waitForSelector('.aim-roll');
  await page.waitForTimeout(650);
  await capture('city-roll');
  assert.equal(new URL(page.url()).searchParams.get('construction'),'on');
  if(pc) {
    assert.equal(await page.evaluate(()=>matchMedia('(prefers-reduced-motion: reduce)').matches),true);
    assert.deepEqual(errors,[]);
    console.log('PC mouse and reduced motion OK');
  } else {
    const cdp=await page.context().newCDPSession(page);
    for(const [target,gauge] of [['odd','0.25'],['even','0.75'],['tap',null]]){
      if(target!=='odd'){await page.reload();await page.waitForSelector('.aim-roll')}
      await page.evaluate(()=>{
        window.rolls=[];
        document.addEventListener('click',e=>{
          if(e.target.matches('.aim-roll') && !e.detail)rolls.push(e.target.dataset.gauge||null);
        },true);
      });
      const {x,y}=await page.locator('.aim-roll').boundingBox();
      const touch=(type,dx=20)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:x+dx,y:y+12}]});
      if(target==='odd'){
        await touch('touchStart');await touch('touchMove',-40);await touch('touchEnd');
        assert.deepEqual(await page.evaluate(()=>rolls),[]);
      }
      await touch('touchStart');
      if(gauge)await page.waitForSelector('[data-aim='+target+']',{timeout:2600});
      if(gauge){
        assert.equal(await page.locator('#rollStops.'+target+' .'+target).count(),target==='odd'?5:6);
        if(target==='even')await capture('city-aim');
      }
      await touch('touchEnd');
      await page.waitForTimeout(250);
      assert.equal(await page.locator('#rollStops').count(),0);
      assert.deepEqual(await page.evaluate(()=>rolls),[gauge]);
      console.log(target,'ok');
    }
    assert.deepEqual(errors,[]);
  }
}finally{await browser.close()}
