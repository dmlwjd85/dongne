// Run against npm run preview. No players or live rooms are contacted.
import assert from 'node:assert/strict';
import { chromium } from 'playwright';
const browser=await chromium.launch(process.env.CHROMIUM?{executablePath:process.env.CHROMIUM}:{channel:'chrome'});
try{
  for(const [width,height] of [[1366,768],[960,600],[390,844]]){
    const page=await browser.newPage({viewport:{width,height},hasTouch:true,serviceWorkers:'block'});
    const errors=[];
    page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
    page.setDefaultTimeout(14000);
    await page.goto((process.argv[2]||'http://localhost:4181/dongne/')+'?mode=direct&pack=dangjin&speed=4&seed=7&render=tablet&quality=full');
    await page.waitForSelector('.aim-roll');
    const summary=page.locator('#standings');
    assert.match(await summary.innerText(),/내 현황/);
    const seq=await page.evaluate(()=>__dn.state().seq);
    await summary.tap();
    const dialog=page.locator('#scorebook[open]');
    assert.match(await dialog.innerText(),/독점/);
    assert.match(await dialog.innerText(),/총재산/);
    await page.keyboard.press('Escape');
    await page.locator('#chips [data-seat="1"]').tap();
    const inspect=await dialog.innerText();
    const sk=await page.evaluate(()=>DN.SK.skillOf(__dn.state().players[1].char));
    assert.ok(inspect.includes(sk.passive) && inspect.includes(sk.ult));
    assert.ok(inspect.includes('첫 바퀴 뒤') && inspect.includes('대비하기'));
    assert.equal(await dialog.evaluate(el=>el.scrollWidth<=el.clientWidth+1),true);
    await dialog.locator('button').tap();
    assert.equal(await page.evaluate(()=>__dn.state().seq),seq);
    if(width>820){
      await page.locator('#players [data-seat="2"]').focus();
      await page.keyboard.press('Enter');
      await dialog.waitFor();
      await page.keyboard.press('Escape');
    }
    await page.evaluate(()=>{const p=__dn.state().players[1];p.laps=1;p.ult=true});
    await page.locator('#chips [data-seat="1"]').tap();
    assert.match(await dialog.innerText(),/사용 완료/);
    await page.keyboard.press('Escape');
    await page.evaluate(()=>{__dn.state().forced=[[1,2]]});
    await page.locator('.aim-roll').click();
    await page.locator('#act button').filter({hasText:'땅+한옥'}).click();
    await page.waitForFunction(()=>__dn.state().seq>=3);
    assert.deepEqual(errors,[]);
    console.log('scorebook PASS',width,height);
    await page.close();
  }
}finally{await browser.close()}
