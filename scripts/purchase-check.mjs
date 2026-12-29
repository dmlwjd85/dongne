// Exercise the real purchase UI and room acknowledgement, injecting failures only in optional art/audio.
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
const url=process.argv[2] || 'http://localhost:4181/dongne/';
async function purchase(fault,room){
  const page=await browser.newPage({serviceWorkers:'block',viewport:{width:1366,height:768}});
  const errors=[];
  page.on('pageerror',e=>{errors.push(e.message);console.log(fault,e.message)});
  page.setDefaultTimeout(17500);
  try{
    await page.addInitScript(fault=>{
      window.injected=0;
      const fetch=window.fetch;
      window.fetch=function(path,...rest){
        if(fault==='voice' && String(path).includes('-hanok.mp3')){
          injected++;return new Promise(()=>{});
        }
        return fetch.call(this,path,...rest);
      };
      const draw=CanvasRenderingContext2D.prototype.drawImage;
      CanvasRenderingContext2D.prototype.drawImage=function(...args){
        if(fault==='paint' && this.canvas.classList.contains('construction')){
          injected++;throw new DOMException('test: canvas lost');
        }
        return draw.apply(this,args);
      };
      const decode=HTMLImageElement.prototype.decode;
      HTMLImageElement.prototype.decode=function(){
        if(fault==='decode' && this.src.includes('land-1.webp')){
          injected++;return new Promise(()=>{});
        }
        return decode.call(this);
      };
    },fault);
    if(fault==='limited')await page.route('**/img/city/land-1.webp',async route=>{
      await page.evaluate(()=>window.injected++);
      await route.fulfill({status:429,body:'Limited'});
    });
    await page.goto(url+'?pack=dangjin&render=tablet&quality=full&res=fast&seed=7'+(room?'':'&mode=direct&speed=4'));
    if(room){
      await page.waitForSelector('#world.ready',{state:'attached'});
      await page.evaluate(()=>{
        const s=DN.E.createGame([{id:'a',name:'a',char:'sejong',bot:false},{id:'b',name:'b',char:'heojun',bot:true}],{seed:7,pack:'dangjin'});
        s.forced=[[1,2]];
        let state=DN.E.act(s,0,{type:'roll'}).state,cb;
        window.acks=[];window.submits=0;
        document.getElementById('home').hidden=true;
        __dn.startRoom({state:()=>state,mySeat:()=>0,away:()=>[],watch:f=>{cb=f;return ()=>{}},isGo:()=>true,deadline:()=>Date.now()+30000,
          ready:n=>acks.push(n),send:a=>{submits++;state=DN.E.act(state,0,a).state;cb();return null},leave:()=>{}});
      });
    }else{
      await page.waitForSelector('.aim-roll');
      await page.evaluate(()=>{__dn.state().forced=[[1,2]]});
      await page.click('.aim-roll');
    }
    const buy=page.locator('#act button').filter({hasText:'땅+한옥'});
    await buy.waitFor();
    const cash=await page.evaluate(()=>{
      __dn.setSpeed(1);
      const s=__dn.state();
      return s.players[0].cash-DN.E.houseCost(s,3);
    });
    await buy.click();
    if(fault==='pause'){
      await page.waitForSelector('canvas.construction');
      await page.evaluate(()=>{window.injected++;__dn.pause(true)});
      await page.waitForTimeout(4200);
      assert.equal(await page.evaluate(()=>acks.includes(2)),false);
      await page.evaluate(()=>__dn.pause(false));
    }
    await page.waitForFunction(room?()=>acks.includes(2):()=>__dn.state().seq>=3);
    const result=await page.evaluate(()=>({injected,cash:__dn.state().players[0].cash,submits:window.submits,
      owner:__dn.state().owners[3].owner,level:__dn.state().owners[3].level,
      stale:document.querySelectorAll('canvas.construction,.fx-layer.buy').length}));
    assert.ok(result.injected>0,fault);
    assert.equal(result.cash,cash);
    assert.equal(result.owner,0);
    assert.equal(result.level,1);
    if(room)assert.equal(result.submits,1);
    assert.equal(result.stale,0);
    assert.deepEqual(errors,[]);
    console.log('PASS',fault,room?'room':'AI',result);
  }catch(e){
    console.log('FAIL',fault,await page.evaluate(()=>[window.injected,window.__dn?.state?.()?.seq,window.acks,document.querySelector('#act')?.innerText]),e.message.slice(0,320));
    process.exitCode=1;
  }finally{await page.close()}
}
try{
  await Promise.all([purchase('voice',false),purchase('paint',true),purchase('decode',true)]);
  await Promise.all([purchase('limited',true),purchase('pause',true)]);
}
finally{await browser.close()}
