// Run against a production build served at the given URL.
import assert from 'node:assert/strict';
import {chromium} from 'playwright';
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
try {
  const page=await browser.newPage({viewport:{width:1366,height:768},serviceWorkers:'block'});
  const errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  await page.route('https://fonts.googleapis.com/**',route=>route.abort());
  const url=new URL(process.argv[2]||'http://localhost:4181/dongne/');
  for(const [pack,width,height] of [['dangjin',1366,768],['chungnam',1920,1080],['pyeongtaek',390,844],['suncheon',854,393],['seosan',1280,720]]){
    await page.setViewportSize({width,height});
    url.search='?pack='+pack+'&scene=toll&quality=full&render=tablet&res=fast';
    await page.goto(url.href,{waitUntil:'domcontentloaded'});
    await page.waitForSelector('#tollPop',{timeout:14000});
    await page.waitForTimeout(1300);
    const receipt=await page.evaluate(()=>{
      const s=__dn.state(),fee=s.events.find(e=>e.type==='toll');
      const amount=n=>n===0?'0원':DN.E.won(n);
      const container=document.querySelector('#tollPop .tbox');
      const {left,right,top,bottom}=container.getBoundingClientRect();
      const fits=left>=0 && right<=innerWidth && top>=0 && bottom<=innerHeight &&
        [...container.querySelectorAll('.tledger,.tmid,.tafter,.tbefore')].every(el=>el.scrollWidth<=el.clientWidth+1);
      const rows=[...container.querySelectorAll('.tp')].map(r=>['.tbefore span','.tchange','.tafter strong'].map(k=>r.querySelector(k).textContent));
      return {fits,rows,expected:[[amount(fee.before.payer),'− '+amount(fee.amount),amount(s.players[fee.seat].cash)],
        [amount(fee.before.owner),'+ '+amount(fee.amount),amount(s.players[fee.owner].cash)]]};
    });
    console.log(pack,width,receipt.fits,receipt.rows);
    if(process.env.CAPTURE)await page.locator('.tbox').screenshot({path:process.env.CAPTURE+'/toll-'+pack+'.png'});
    assert.deepEqual(receipt.rows,receipt.expected);
    assert.ok(receipt.fits);
    await page.click('#tollReplay');
    await page.waitForSelector('#tollPop');
    assert.equal(await page.locator('#tollPop').count(),1);
  }
  assert.deepEqual(errors,[]);
}finally{await browser.close()}
