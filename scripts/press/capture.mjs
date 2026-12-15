import {chromium} from 'playwright';
import {mkdirSync,readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({channel:'chrome',headless:true});
mkdirSync('article',{recursive:true});
const page=await browser.newPage({viewport:{width:1600,height:900},deviceScaleFactor:1.25,serviceWorkers:'block'});
page.on('pageerror',e=>console.log(e.message));
const base='http://localhost:4288/dongne/?pack=dangjin&render=tablet&quality=full';
async function visit(extra){
  await page.goto(base+extra,{waitUntil:'domcontentloaded'});
  await page.waitForSelector('#world.ready',{state:'attached'});
  await page.evaluate(()=>document.fonts.ready);
  assert.equal(await page.evaluate(()=>DN.pack.id),'dangjin');
}
async function shot(name){
  await page.waitForTimeout(400);
  const path='article/'+name+'.jpg';
  await page.screenshot({path,quality:93,type:'jpeg'});
  assert.ok(readFileSync(path).length>80000);
}
try{
  await visit('');
  await page.waitForSelector('#home',{state:'visible'});
  await shot('01-choose');
  await visit('&mode=direct&seed=7');
  await page.waitForSelector('.aim-roll');
  await shot('02-board');
  await visit('&scene=ami&seed=7');
  await page.waitForFunction(()=>__dn.sceneDone==='ami');
  assert.equal(await page.evaluate(()=>__dn.state().owners[8].level),3);
  console.log(await page.evaluate(()=>DN.pack.tiles[8].name));
  await shot('03-ami');
}finally{await browser.close()}
