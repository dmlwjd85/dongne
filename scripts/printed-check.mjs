// Exercise the real offer, including the landing animations before it appears.
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const root=process.argv[2]||'http://localhost:4181/dongne/';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
async function play(tile,option,tablet){
  const page=await browser.newPage({viewport:{width:1366,height:768},hasTouch:tablet,serviceWorkers:'block'});
  const errors=[];
  try{
    page.on('pageerror',e=>errors.push(e.message));
    page.setDefaultTimeout(40000);
    await page.goto(root+'?pack=gyeongju&mode=direct&seed=7&quality=full'+(tablet?'&render=tablet&res=fast':'&render=cached'));
    await page.waitForSelector('.aim-roll');
    await page.evaluate(index=>{
      __dn.state().forced=[[1,index-1]];
      window.capAnimations=[];
      const animate=Element.prototype.animate;
      Element.prototype.animate=function(...args){
        if(this.hasAttribute('data-cap'))window.capAnimations.push(this.dataset.cap);
        return animate.apply(this,args);
      };
    },tile);
    const cap=page.locator('.city-caps [data-cap="'+tile+'"]');
    const model=page.locator('.city-piece[data-tile="'+tile+'"] .city-model');
    const life=page.locator('.tile-life[data-tile="'+tile+'"]');
    const checkPrint=async()=>{
      assert.equal(await cap.evaluate(el=>el.hidden),false);
      assert.equal(await model.count(),0);
      assert.equal(await life.count(),0);
      assert.deepEqual(await page.evaluate(()=>window.capAnimations),[]);
    };
    await checkPrint();
    await page.locator('.aim-roll').click();
    const button=page.locator('#act button[data-a*="'+option+'"]');
    await button.waitFor();
    await checkPrint();
    await button.click();
    await page.waitForFunction(()=>__dn.state().seq>=3);
    if(option==='skip')await checkPrint();
    else{
      assert.equal(await cap.evaluate(el=>el.hidden),true);
      assert.equal(await model.count(),1);
      assert.equal(await model.evaluate(el=>el.naturalWidth),468);
      assert.equal(await life.count(),1);
    }
    assert.deepEqual(errors,[]);
    console.log('PASS',await page.locator('#stage').getAttribute('data-renderer'),tile,option);
  }finally{await page.close()}
}
try{
  await play(5,'skip',true);
  await play(5,'land',false);
  await play(3,'house',true);
}finally{await browser.close()}
