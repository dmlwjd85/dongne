// Run against a production Vite preview. First free city, points for a win, opening a city, online guests.
import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { mkdirSync } from 'node:fs';
const [root='http://localhost:4181/dongne/',out]=process.argv.slice(2);
if(out)mkdirSync(out,{recursive:true});
const browser=await chromium.launch({executablePath:process.env.CHROMIUM});
const errors=[];
async function open(options={}){
  const context=await browser.newContext({viewport:{width:1366,height:768},serviceWorkers:'block',...options});
  const page=await context.newPage();
  page.on('pageerror',e=>errors.push(e.message));
  return page;
}
const snap=async(page,name)=>{if(out)await page.screenshot({path:out+'/'+name+'.png'})};
const wallet=page=>page.evaluate(()=>JSON.parse(localStorage['dongne-wallet']));
const city=async(page,name)=>{ // 찾기 창으로 도시를 고른다
  await page.locator('.find').click();
  await page.locator('.city-find input').fill(name);
  await page.locator('.city-find [data-v]').first().click();
};
/** 차례가 온 기기의 선택 단추를 눌러 승리 화면까지 간다. 무인도에 서면 승리를 따지지 않고 차례가 넘어가므로 무인도에 닿지 않는 26번 칸에서 굴린다 */
async function playOut(page,done,winner,...others){
  await page.evaluate(()=>(__dn.room?.ref?.state??__dn.state()).players.forEach(p=>{p.pos=26}));
  for(let i=0;i<40;i++){
    if(await done.isVisible())return;
    await page.evaluate(w=>(__dn.room?.ref?.state??__dn.state()).players.forEach((p,k)=>{if(k!==w)p.alive=false}),winner);
    for(const p of [page,...others]){
      const act=p.locator('#choiceDialog button[data-a]:visible:enabled,#act button[data-a]:visible:enabled').first();
      if(await act.isVisible())await act.click({timeout:2000}).catch(()=>{});
    }
    await page.waitForTimeout(500);
  }
  await done.waitFor({timeout:30000});
}
try{
  // 1. 새 플레이어: 도시를 고르기 전에는 시작 단추 대신 지도 안내가 나온다
  const page=await open();
  await page.goto(root);
  await page.locator('.first-pick').waitFor();
  assert.equal(await page.locator('[data-do=play]').count(),0);
  assert.equal(await page.locator('[data-do=tutorial],[data-do=watch]').count(),2);
  await snap(page,'first-pick');
  await city(page,'ㅅㅇ');
  await snap(page,'first-pick-city');
  await city(page,'서울');
  assert.match(await page.locator('.journey h2').textContent(),/서울/);
  assert.ok(await page.locator('.depart').isHidden()); // 큰 고장은 처음에 고를 수 없고 까닭을 알려 준다
  assert.match(await page.locator('.journey .fare p').textContent(),/처음에 고를 수 없어요/);
  await snap(page,'first-pick-big');
  await page.locator('.whole').click();
  // 권역 이름표의 초록 숫자는 처음에 고를 수 있는 도시 수다(당진·서산, 경주, 순천)
  assert.equal(await page.locator('.tags [data-region] .fresh').allTextContents().then(n=>n.reduce((a,b)=>a+Number(b),0)),4);
  await snap(page,'first-pick-map');
  await city(page,'순천');
  await page.locator('.depart').click();
  await snap(page,'first-pick-ask');
  await page.locator('.ticket button[value=""]').click();
  assert.deepEqual((await wallet(page)).open,[]);
  await page.locator('.depart').click();
  await page.locator('.ticket .primary').click();
  await page.locator('.ticket h2',{hasText:'열렸어요'}).waitFor();
  await snap(page,'opened');
  await Promise.all([page.waitForEvent('load'),page.locator('.ticket .primary').click()]);
  await page.locator('[data-do=play]').waitFor();
  assert.deepEqual((({first,open,points})=>({first,open,points}))(await wallet(page)),{first:'suncheon',open:['suncheon'],points:0});
  assert.equal(await page.evaluate(()=>DN.pack.id),'suncheon');
  await snap(page,'home-open');

  // 2. 판이 없는 도시와 포인트가 모자란 도시는 시작할 수 없다
  await city(page,'수원');
  assert.ok(await page.locator('.depart').isHidden());
  await snap(page,'soon');
  await city(page,'당진');
  assert.ok(await page.locator('.depart').isDisabled());
  await snap(page,'locked');

  // 3. 혼자 이긴 판: 상대를 모두 파산시킨 뒤 실제 진행으로 승리 화면까지 간다
  await page.goto(root+'?speed=4');
  await page.locator('[data-do=play]').click();
  await page.locator('.aim-roll').waitFor();
  await playOut(page,page.locator('#win .gain'),0);
  await snap(page,'win-solo');
  assert.equal((await wallet(page)).points,5);

  // 4. 포인트로 도시 열기
  await page.evaluate(()=>{const w=JSON.parse(localStorage['dongne-wallet']);w.points=10;localStorage['dongne-wallet']=JSON.stringify(w)});
  await page.locator('#homeBtn').evaluate(b=>{document.getElementById('win').hidden=true;b.click()});
  await city(page,'당진');
  await snap(page,'ready');
  await page.locator('.depart').click();
  await snap(page,'ready-ask');
  await page.locator('.ticket .primary').click();
  await page.locator('.ticket h2',{hasText:'열렸어요'}).waitFor();
  const paid=await wallet(page);
  assert.equal(paid.points,4); // 당진은 6포인트
  assert.deepEqual(paid.open.sort(),['dangjin','suncheon']);
  await page.locator('.ticket button[value=""]').click();
  await page.locator('.find').click();
  await snap(page,'find');
  await page.context().close();

  // 5. 이 기능이 없던 때부터 하던 기기: 고른 도시와 시티투어한 도시가 열려 있다
  const old=await open();
  await old.addInitScript(()=>{if(!localStorage['dongne-wallet']){localStorage['dongne-pack']='seosan';localStorage['dongne-tour-v2-36-daejeon']='{}'}});
  await old.goto(root);
  await old.locator('[data-do=play]').waitFor();
  assert.deepEqual((await wallet(old)).open.sort(),['daejeon','seosan']);
  await old.context().close();

  // 6. 온라인 방: 열지 않은 도시의 방에도 들어가고, 이긴 기기만 포인트를 받는다
  const context=await browser.newContext({viewport:{width:1280,height:720},serviceWorkers:'block'});
  const host=await context.newPage();
  host.on('pageerror',e=>errors.push(e.message));
  await host.addInitScript(()=>{localStorage['dongne-wallet']??=JSON.stringify({points:0,first:'daejeon',open:['daejeon'],games:[]});localStorage['dongne-pack']??='daejeon'});
  await host.goto(root+'?local=1&fast=1&speed=4');
  await host.locator('[data-tab=make]').click();
  await host.locator('[data-seg=roomMode] [data-v=home]').click();
  await host.locator('[data-do=make]').click();
  const code=await host.locator('.hcode b').textContent();
  await host.evaluate(()=>{ // 같은 브라우저의 두 번째 탭을 다른 기기처럼 쓰려고 지갑을 바꿔 둔다
    localStorage['dongne-wallet']=JSON.stringify({points:0,first:'seoul',open:['seoul'],games:[]});
  });
  const guest=await context.newPage();
  guest.on('pageerror',e=>errors.push(e.message));
  await guest.goto(root+'?local=1&fast=1&speed=4&pack=daejeon');
  await guest.locator('[data-tab=join]').click();
  await guest.locator('#hCode').fill(code);
  await guest.locator('#hJoinName').fill('친구');
  await guest.locator('[data-do=join]').click();
  await host.locator('.hlist li',{hasText:'친구'}).waitFor();
  await snap(guest,'room-guest');
  await host.locator('[data-do=start]').click();
  await guest.waitForSelector('#world.ready');
  assert.equal(await guest.evaluate(()=>DN.pack.id),'daejeon');
  await host.locator('.aim-roll').waitFor({timeout:60000});
  await playOut(host,host.locator('#win .gain'),1,guest);
  await guest.locator('#win .gain').waitFor({timeout:60000});
  await snap(guest,'win-friend');
  await snap(host,'win-friend-host');
  assert.match(await host.locator('#win .gain').textContent(),/포인트가 없어요/);
  assert.equal((await wallet(guest)).points,5); // 친구 한 명
  // 끝난 방에 다시 들어와도 한 번만 받는다
  await guest.reload();
  await guest.locator('[data-tab=join]').click();
  await guest.locator('#hCode').fill(code);
  await guest.locator('#hJoinName').fill('친구');
  await guest.locator('[data-do=join]').click();
  await guest.locator('#win .gain').waitFor({timeout:60000});
  assert.equal((await wallet(guest)).points,5);
  await context.close();

  // 7. 교실 방: 자리에 앉지 않는 큰 화면에도 학생이 이기면 반 포인트가 쌓인다
  const school=await browser.newContext({viewport:{width:1280,height:720},serviceWorkers:'block'});
  const screen=await school.newPage(), pupil=await school.newPage();
  for(const p of [screen,pupil])p.on('pageerror',e=>errors.push(e.message));
  await screen.addInitScript(()=>{localStorage['dongne-wallet']??=JSON.stringify({points:0,first:'dangjin',open:['dangjin'],games:[]})});
  await screen.goto(root+'?local=1&fast=1&speed=4');
  await screen.locator('[data-tab=make]').click();
  await screen.locator('[data-seg=roomMode] [data-v=tv]').click();
  await snap(screen,'room-class');
  await screen.locator('[data-do=make]').click();
  const number=await screen.locator('.hcode b').textContent();
  await pupil.goto(root+'?local=1&fast=1&speed=4');
  await pupil.locator('[data-tab=join]').click();
  await pupil.locator('#hCode').fill(number);
  await pupil.locator('#hJoinName').fill('학생');
  await pupil.locator('[data-do=join]').click();
  await screen.locator('.hlist li',{hasText:'학생'}).waitFor();
  await screen.locator('[data-do=start]').click();
  await pupil.locator('.aim-roll').waitFor({timeout:60000});
  await pupil.close(); // 두 탭이 지갑을 함께 쓰므로 큰 화면만 남겨 AI가 이어 두게 한다
  await screen.evaluate(()=>__dn.room.ref.state.players.forEach((p,k)=>{if(k)p.alive=false}));
  await screen.locator('#win .gain').waitFor({timeout:120000});
  await snap(screen,'win-class');
  assert.match(await screen.locator('#win .gain').textContent(),/우리 반/);
  assert.equal((await wallet(screen)).points,5);
  assert.deepEqual(errors,[]);
  console.log('PASS first city, solo win, open with points, earlier players, guest in a locked city, classroom');
}finally{await browser.close()}
