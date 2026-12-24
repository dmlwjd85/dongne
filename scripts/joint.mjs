// 팝업에서 시작한 진짜 판에서 상자 판, 구덩이, 필살기, 명소 컬렉션, 승리 화면이 함께 나오는지 본다
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
mkdirSync('shots',{recursive:true});
const b=await chromium.launch(), root='http://localhost:4181/dongne/';
for(const [name,home,opt] of [['pc','당진',{viewport:{width:1366,height:768}}],['tab','경주',{viewport:{width:1280,height:800},deviceScaleFactor:1.25,isMobile:true,hasTouch:true,userAgent:'Mozilla/5.0 (Linux; Android 16; RK3576D) AppleWebKit/537.36 Chrome/137.0.0.0 Safari/537.36'}],['phone','서울',{viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true}]]){
  const p=await (await b.newContext({serviceWorkers:'block',...opt})).newPage(), errs=[];
  p.on('pageerror',e=>errs.push(String(e)));p.on('response',r=>r.status()>=400&&errs.push(r.status()+' '+r.url()));
  const shot=n=>p.screenshot({path:`shots/joint-${name}-${n}.jpg`,type:'jpeg',quality:80});
  try{
    await p.goto(root);await p.locator('.hometown input').fill(home);await p.locator('.hometown [data-v]').first().click();await p.locator('.hometown [data-yes]').click();
    const go=p.locator('.ticket .primary');await go.waitFor();
    if(home!=='당진')await Promise.all([p.waitForEvent('load'),go.click()]);else await go.click();
    await p.locator('[data-do=play]').click();await p.locator('.aim-roll').waitFor({timeout:60000});await p.waitForTimeout(1200);await shot('1-start');
    // 진짜 필살기(세종대왕 4군 6진)를 규칙대로 쓴다
    const used=await p.evaluate(()=>{const s=__dn.state(),me=s.players[0];me.lap=me.laps=3;window.pop=0;new MutationObserver(()=>{if(document.querySelector('.popfig'))window.pop++}).observe(document.body,{childList:true,subtree:true});
      const lots=DN.pack.tiles.map((t,i)=>[t,i]).filter(([t])=>t.kind==='spot').slice(0,2).map(([,i])=>i);
      const btn=document.createElement('button');btn.dataset.a=JSON.stringify({type:'skill',tiles:lots});document.getElementById('act').append(btn);btn.click();return [me.char,Object.keys(me),lots]});
    console.log(name,JSON.stringify(used));
    await p.locator('.popfig').waitFor({timeout:8000}).then(async()=>{await p.waitForTimeout(700);await shot('2-ult')},()=>console.log(name,'no pop'));
    await p.waitForTimeout(5000);await shot('3-after');
    console.log(name,'collection',await p.evaluate(()=>localStorage['dongne-collection']),'owners',await p.evaluate(()=>JSON.stringify(__dn.state().owners)));
    await p.evaluate(()=>{const s=__dn.state();s.players.forEach((q,k)=>{if(k===1){q.pos=9;q.island=2;__dn.view.pos[1]=9}})});
    for(let i=0;i<40&&!await p.locator('#win .gain').first().isVisible();i++){
      await p.evaluate(()=>{const s=__dn.state();s.players[0].pos=26;s.players.forEach((q,k)=>{if(k)q.alive=false})});
      const act=p.locator('#choiceDialog button[data-a]:visible:enabled,#act button[data-a]:visible:enabled').first();
      if(await act.isVisible())await act.click({timeout:2000}).catch(()=>{});await p.waitForTimeout(600);
    }
    await p.waitForTimeout(600);await shot('4-win');
    console.log(name,'win',await p.locator('#win').textContent(),'wallet',await p.evaluate(()=>localStorage['dongne-wallet']));
  }catch(e){console.log(name,'STOP',e.message);await shot('stop');process.exitCode=1}
  console.log(name,'errors',JSON.stringify(errs),await p.evaluate(()=>JSON.stringify(__dn.errors)).catch(()=>''));
}
await b.close();
