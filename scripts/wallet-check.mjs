// Run against a production Vite preview. Home town popup, distance discount, small town bonus, points for a win, landmark collection, online guests.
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
  // 1. 새 플레이어: 사는 도시를 묻고, 고르기 전에는 시작 단추 대신 안내가 나온다
  const page=await open();
  await page.goto(root);
  const ask=page.locator('.hometown');
  await ask.waitFor();
  assert.equal(await ask.locator('h2').textContent(),'시작 지역을 고르세요');
  assert.equal(await ask.locator('[data-v]').count(),161);
  await snap(page,'home-ask');
  await ask.locator('.shut').click();
  assert.equal(await page.locator('[data-do=play]').count(),0);
  assert.equal(await page.locator('[data-do=tutorial],[data-do=watch]').count(),2);
  await page.reload(); // 나중에 고르기로 하면 이번에 켠 동안은 다시 묻지 않는다
  await page.locator('[data-do=hometown]').waitFor();
  assert.equal(await ask.count(),0);
  await snap(page,'home-later');
  await page.locator('[data-do=hometown]').click();
  await ask.locator('[data-region=chungcheong]').click();
  await snap(page,'home-ask-region');
  await ask.locator('input').fill('없는곳');
  await ask.locator('.found p').waitFor();
  await ask.locator('input').fill('태안');
  await ask.locator('[data-v]').click();
  assert.match(await ask.textContent(),/태안군은 아직 게임판이 없어서 가까운 충남편/);
  await snap(page,'home-sure-gun');
  await ask.locator('[data-no]').click();
  await ask.locator('input').fill('성남시');
  await ask.locator('[data-v]').click();
  assert.match(await ask.textContent(),/성남편을 무료로 열어 드려요/); // 시는 모두 자기 판이 있다
  await snap(page,'home-sure-city');
  await ask.locator('[data-no]').click();
  await ask.locator('input').fill('서울');
  await ask.locator('[data-v]').click();
  assert.deepEqual((await wallet(page)).open,[]);
  await snap(page,'home-sure');
  await ask.locator('[data-yes]').click(); // 큰 도시도 무료다
  await page.locator('.ticket h2',{hasText:'서울편이 열렸어요'}).waitFor();
  await snap(page,'opened');
  await Promise.all([page.waitForEvent('load'),page.locator('.ticket .primary').click()]);
  await page.locator('[data-do=play]').waitFor();
  assert.equal(await ask.count(),0);
  assert.equal(await page.evaluate(()=>DN.pack.id),'seoul');

  // 2. 잘못 골랐으면 한 번 바로 바꾼다. 무료 도시는 옮겨 갈 뿐 늘지 않고, 그다음은 30일 뒤다
  await page.locator('.my-home').click();
  await ask.locator('input').fill('ㄷㅈ');
  await ask.locator('[data-v=dangjin]').click();
  assert.match(await ask.textContent(),/서울편은 닫혀요/);
  await snap(page,'home-move');
  await ask.locator('[data-yes]').click();
  await Promise.all([page.waitForEvent('load'),page.locator('.ticket .primary').click()]);
  await page.locator('[data-do=play]').waitFor();
  assert.deepEqual((({home,free,open,points})=>({home,free,open,points}))(await wallet(page)),{home:'dangjin',free:'dangjin',open:['dangjin'],points:0});
  await page.locator('.my-home').click();
  assert.match(await ask.textContent(),/다시 바꿀 수 있어요/);
  await snap(page,'home-wait');
  await ask.locator('.shut').click();
  await snap(page,'home-open');

  // 3. 먼 도시 할인: 당진에서 약 257km 떨어진 경주는 8에서 5로. 가까운 서산은 그대로다
  await city(page,'목포');
  assert.ok(await page.locator('.depart').isDisabled());
  await snap(page,'far');
  await city(page,'서산');
  assert.ok(await page.locator('.depart').isDisabled());
  assert.equal(await page.locator('.journey .sale,.tags [data-v=seosan] .off').count(),0);
  assert.match(await page.locator('.journey .away').textContent(),/당진에서 약 \d+km · 100km부터 싸져요/);
  assert.match(await page.locator('.journey .goal').textContent(),/충청 1 \/ \d+ 다 모으면 새 인물이 와요 \(예정\)/);
  await snap(page,'near');
  await city(page,'경주');
  assert.match(await page.locator('.journey .fare').textContent(),/8 5멀어서 40% 할인/);
  assert.match(await page.locator('.journey .away').textContent(),/당진에서 약 25\dkm$/);
  assert.equal(await page.locator('.tags [data-v=gyeongju] .off').textContent(),'-40%');
  await snap(page,'discount-map');
  await page.locator('.whole').click();
  assert.equal(await page.locator('.chart .ring').count(),3);
  assert.deepEqual((await page.locator('.tags .cut b').allTextContents()).sort(),['-20%','-40%','-60%']);
  await snap(page,'discount-rings');

  // 4. 혼자 이긴 판: 명소를 하나 사고, 상대를 모두 파산시킨 뒤 실제 진행으로 승리 화면까지 간다
  await page.goto(root+'?speed=4');
  await page.locator('[data-do=play]').click();
  await page.locator('.aim-roll').waitFor();
  const spot=await page.evaluate(()=>{ // 명소에 서서 살지 고르는 차례로 만들고, 사기 단추와 같은 단추를 눌러 실제 진행으로 산다
    const s=__dn.state(), tile=DN.pack.tiles.findIndex(t=>t.kind==='spot'), b=document.createElement('button');
    s.players[0].pos=tile; s.pending={kind:'buy',actor:0,tile};
    b.dataset.a='{"type":"buy","option":"land"}';
    document.getElementById('act').append(b); b.click();
    return DN.pack.tiles[tile].name;
  });
  await page.waitForFunction(()=>localStorage['dongne-collection'],null,{timeout:30000});
  assert.deepEqual(await page.evaluate(()=>JSON.parse(localStorage['dongne-collection'])),{dangjin:[spot]});
  await playOut(page,page.locator('#win .gain:not(.found)'),0);
  assert.match(await page.locator('#win .found').textContent(),new RegExp(spot));
  assert.match(await page.locator('#win .gain:not(.found)').textContent(),/\+6 포인트작은 도시 보너스 1 포함/); // 혼자 5 + 당진 1
  await snap(page,'win-solo');
  assert.equal((await wallet(page)).points,6);
  await page.locator('#homeBtn').evaluate(b=>{document.getElementById('win').hidden=true;b.click()});
  assert.match(await page.locator('.my-spots').textContent(),/[1-9]\d* \/ \d{3}/);
  await page.locator('.my-spots').click();
  await page.locator('.spot-book .got b',{hasText:spot}).waitFor();
  await snap(page,'collection');
  await page.locator('.spot-book .shut').click();

  // 5. 할인된 값으로 도시 열기
  await city(page,'경주');
  await snap(page,'ready');
  await page.locator('.depart').click();
  await snap(page,'ready-ask');
  await page.locator('.ticket .primary').click();
  await page.locator('.ticket h2',{hasText:'열렸어요'}).waitFor();
  const paid=await wallet(page);
  assert.equal(paid.points,1);
  assert.deepEqual(paid.open.sort(),['dangjin','gyeongju']);
  await page.locator('.ticket button[value=""]').click();
  await page.locator('.find').click();
  await snap(page,'find');
  await page.context().close();

  // 6. 이 기능이 없던 때부터 하던 기기: 열려 있던 도시를 그대로 두고 사는 도시만 한 번 묻는다
  const old=await open();
  await old.addInitScript(()=>{if(!localStorage['dongne-wallet']){localStorage['dongne-pack']='seosan';localStorage['dongne-tour-v2-36-daejeon']='{}'}});
  await old.goto(root);
  await old.locator('.hometown .shut').click();
  await old.locator('[data-do=play]').waitFor();
  assert.deepEqual((await wallet(old)).open.sort(),['daejeon','seosan']);
  await old.reload();
  await old.locator('[data-do=play]').waitFor();
  assert.equal(await old.locator('.hometown').count(),0);
  await old.locator('.my-home').click();
  await old.locator('.hometown input').fill('서울');
  await old.locator('.hometown [data-v]').click();
  await old.locator('.hometown [data-yes]').click();
  await old.locator('.ticket h2',{hasText:'열렸어요'}).waitFor();
  assert.deepEqual((await wallet(old)).open.sort(),['daejeon','seosan','seoul']);
  await old.context().close();

  // 7. 온라인 방: 열지 않은 도시의 방에도 들어가고, 이긴 기기만 포인트를 받는다
  const context=await browser.newContext({viewport:{width:1280,height:720},serviceWorkers:'block'});
  const host=await context.newPage();
  host.on('pageerror',e=>errors.push(e.message));
  await host.addInitScript(()=>{localStorage['dongne-wallet']??=JSON.stringify({points:0,home:'울릉군',free:'daejeon',open:['daejeon'],games:[]});localStorage['dongne-pack']??='daejeon'});
  await host.goto(root+'?local=1&fast=1&speed=4');
  await host.locator('[data-tab=make]').click();
  await host.locator('[data-seg=roomMode] [data-v=home]').click();
  await host.locator('[data-do=make]').click();
  const code=await host.locator('.hcode b').textContent();
  await host.evaluate(()=>{ // 같은 브라우저의 두 번째 탭을 다른 기기처럼 쓰려고 지갑을 바꿔 둔다
    localStorage['dongne-wallet']=JSON.stringify({points:0,home:'영양군',free:'seoul',open:['seoul'],games:[]});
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
  await playOut(host,host.locator('#win .gain:not(.found)'),1,guest);
  await guest.locator('#win .gain:not(.found)').waitFor({timeout:60000});
  await snap(guest,'win-friend');
  await snap(host,'win-friend-host');
  assert.match(await host.locator('#win .gain:not(.found)').textContent(),/포인트가 없어요/);
  assert.equal((await wallet(guest)).points,7); // 친구 한 명 5 + 영양군 2
  assert.ok(!/울릉|영양군/.test(await host.evaluate(()=>JSON.stringify([__dn.room.pub,__dn.room.seats()])))); // 사는 도시는 방에 보내지 않는다
  // 끝난 방에 다시 들어와도 한 번만 받는다
  await guest.reload();
  await guest.locator('[data-tab=join]').click();
  await guest.locator('#hCode').fill(code);
  await guest.locator('#hJoinName').fill('친구');
  await guest.locator('[data-do=join]').click();
  await guest.locator('#win .gain:not(.found)').waitFor({timeout:60000});
  assert.equal((await wallet(guest)).points,7);
  await context.close();

  // 8. 교실 방: 자리에 앉지 않는 큰 화면에도 학생이 이기면 반 포인트가 쌓인다
  const school=await browser.newContext({viewport:{width:1280,height:720},serviceWorkers:'block'});
  const screen=await school.newPage(), pupil=await school.newPage();
  for(const p of [screen,pupil])p.on('pageerror',e=>errors.push(e.message));
  await screen.addInitScript(()=>{localStorage['dongne-wallet']??=JSON.stringify({points:0,home:'dangjin',free:'dangjin',open:['dangjin'],games:[]})});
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
  await pupil.close(); // 두 탭이 지갑을 함께 쓰므로 큰 화면만 남긴다
  await screen.evaluate(()=>{ // 나간 학생의 차례는 AI가 대신하지 않으므로, 시간이 다 됐을 때의 행동으로 끝까지 넘긴다
    const ref=__dn.room.ref;
    ref.state.players.forEach((p,k)=>{if(k)p.alive=false});
    for(let n=0;n<40 && !ref.state.winner;n++)ref.commit(0,DN.E.timeoutAction(ref.state));
  });
  await screen.locator('#win .gain:not(.found)').waitFor({timeout:120000});
  await snap(screen,'win-class');
  assert.match(await screen.locator('#win .gain:not(.found)').textContent(),/우리 반/);
  assert.equal((await wallet(screen)).points,6); // 학생 한 명이라 5 + 당진 1
  assert.deepEqual(errors,[]);
  console.log('PASS home town, move, distance discount, small town bonus, landmark collection, solo win, earlier players, guest in a locked city, classroom');
}finally{await browser.close()}
