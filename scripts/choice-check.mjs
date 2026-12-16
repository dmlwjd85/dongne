// Local room double, no shared rooms or user data. The engine owns legal actions.
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
const b = await chromium.launch({executablePath:process.env.CHROMIUM});
try {
  const p = await b.newPage({viewport:{width:1024,height:600},hasTouch:true,serviceWorkers:'block'});
  const errors = [];
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto((process.argv[2] || 'http://localhost:4181/dongne/')+'?pack=seoul&speed=4&seed=7&render=tablet&quality=full');
  await p.waitForSelector('#world.ready',{state:'attached'});
  await p.evaluate(()=>{
    document.querySelector('#home').hidden=true;
    window.sent=[];
    window.ask=(kind,extra={},seat=0)=>{
      let s=DN.E.createGame([{id:'a',name:'하준',char:'sejong',bot:false},{id:'b',name:'다연',char:'sunsin',bot:false}],{seed:7,pack:'seoul'});
      s.players[0].laps=1;
      s.players[0].island=kind==='island'?2:0;
      s.owners[3]={owner:kind==='tradeOffer'||kind==='skillToll'?1:0,level:0};
      s.pending={kind,actor:0,...extra};
      let cb;
      window.expire=()=>{
        s={...s,turn:1,pending:{kind:'roll',actor:1},events:[],seq:s.seq+1};
        cb();
      };
      __dn.startRoom({state:()=>s,mySeat:()=>seat,watch:f=>{cb=f;return ()=>{}},isGo:()=>true,
        ready:()=>{},send:a=>{sent.push(a);return null},leave:()=>{}});
    };
    ask('roll');
  });
  const dialog=p.locator('#choiceDialog');
  await dialog.locator('[data-open-ult]').tap();
  await dialog.locator('[data-tog]').first().tap();
  await p.locator('#choiceHide').tap();
  assert.ok(!await dialog.isVisible());
  await p.locator('#choiceBack').tap();
  assert.equal(await dialog.locator('.tog.on').count(),1);
  await p.evaluate(()=>__dn.pause(true));
  assert.ok(!await dialog.isVisible());
  await p.evaluate(()=>__dn.pause(false));
  await dialog.locator('[data-multi-go]').tap();
  assert.equal(await p.evaluate(()=>sent.length),1);
  assert.ok(!await dialog.isVisible());
  await p.setViewportSize({width:390,height:844});
  for(const [kind,extra] of Object.entries({
    island:{},travel:{},buy:{tile:1},build:{tile:3},tradeOwner:{buyer:1,price:300000,tile:3},
    tradeBuyer:{owner:1,price:300000,tile:3},salaryBuild:{tile:3},festival:{},pickSpot:{},
    raise:{amount:2500000},skillToll:{tile:3},march:{tiles:[4,5]},chancePick:{cards:[1,2,3]},
  })){
    await p.evaluate(([kind,extra])=>ask(kind,extra),[kind,extra]);
    await dialog.locator('button[data-a]:enabled').first().waitFor({timeout:3000});
    assert.equal(await dialog.getAttribute('data-action'),kind);
  }
  await p.evaluate(()=>ask('tradeOwner',{tile:3,buyer:1,price:300000}));
  await dialog.locator('#tradePrice').fill('41');
  await dialog.locator('button[data-a*="counter"]').tap();
  assert.deepEqual(await p.evaluate(()=>sent.pop()),{type:'answer',reply:'counter',price:410000});
  await p.evaluate(()=>ask('buy',{tile:5}));
  await dialog.locator('.choice-spot img').evaluate(i=>i.decode());
  await p.evaluate(()=>ask('tradeOffer',{tile:3}));
  const more=dialog.locator('[data-open-trade]');
  if (await more.count()) await more.tap();
  await dialog.locator('#tradePrice').fill('37');
  await p.keyboard.press('Escape');
  await p.locator('#choiceBack').tap();
  assert.equal(await dialog.locator('#tradePrice').inputValue(),'37');
  await p.evaluate(()=>expire());
  assert.ok(!await dialog.isVisible());
  await p.evaluate(()=>ask('roll',{},1));
  assert.ok(!await dialog.isVisible());
  await p.evaluate(()=>ask('roll'));
  await dialog.locator('[data-open-ult]').tap();
  await dialog.locator('[data-close-ult]').tap();
  await dialog.locator('.aim-roll').tap();
  assert.deepEqual(await p.evaluate(()=>sent.map(a=>a.type)),['skill','roll']);
  assert.deepEqual(errors,[]);
  console.log('PASS human choices, skill, folding, pause, trade, timeout and opponent');
}finally{await b.close()}
