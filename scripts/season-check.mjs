// Check the parity forecast, highlighted destinations and the actual dice overlay together.
import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {mkdirSync} from 'node:fs';
const [root='http://localhost:4181/dongne/',out='test-results/seasons']=process.argv.slice(2);
mkdirSync(out,{recursive:true});
const b=await chromium.launch({executablePath:process.env.CHROMIUM});
try{
  const p=await b.newPage({viewport:{width:1366,height:768},hasTouch:true,serviceWorkers:'block'});
  const errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  p.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
  for(const [lap,char,label,delta] of [[0,'sejong','황사',-1],[1,'sunsin','수해 복구비',0],[2,'saimdang','대풍',0],[3,'saimdang','혹한',-2]]){
    await p.goto(root+'?pack=dangjin&mode=direct&seed=7&speed=4&render=tablet',{waitUntil:'domcontentloaded'});
    await p.waitForSelector('.aim-roll');
    await p.evaluate(({lap,char})=>{
      __dn.start('direct',{chars:[char,'heojun'],seats:['human','human','off','off']});
      const s=__dn.state();
      s.round=2;
      for(const player of s.players)player.laps=lap;
      __dn.season(lap);
    },{lap,char});
    await p.waitForSelector('#act .forecast',{timeout:8000});
    const forecast=await p.locator('#act .forecast').allTextContents();
    console.log(lap,forecast);
    assert.ok(forecast[0].includes(label));
    await p.screenshot({path:out+'/'+lap+'-aim.jpg',quality:93});
    const btn=p.locator('.aim-roll');
    const {x,y,width,height}=await btn.boundingBox();
    await p.mouse.move(x+width/2,y+height/2);
    await p.mouse.down();
    await p.waitForSelector('#rollStops.odd');
    const stops=await p.locator('#rollStops span').allTextContents();
    assert.deepEqual(stops,[3,5,7,9,11].map(d=>String(d+delta)));
    await p.evaluate(()=>{__dn.state().forced=[[3,4]];__dn.setSpeed(1)});
    await p.mouse.up();
    await p.waitForSelector('.weather-result');
    assert.ok((await p.locator('.weather-result').textContent()).includes(label));
    await p.waitForTimeout(390);
    await p.screenshot({path:out+'/'+lap+'-dice.jpg',quality:93});
    await p.waitForFunction(()=>__dn.state().seq>0);
    const result=await p.evaluate(()=>[__dn.state().events.find(e=>e.type==='move')?.to,__dn.errors]);
    assert.deepEqual(result,[7+delta,[]]);
  }
  assert.deepEqual(errors,[]);
}finally{await b.close()}
