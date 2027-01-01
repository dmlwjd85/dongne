import * as Tour from './tour';
import {won} from '../engine/engine';
import {esc} from '../ui/text';
import {adsOffered,offerBonusStory,offerCheer} from './rewarded-ads';
import {onSoloFinished} from './ad-breaks';
import {noteReviewFinished} from './review-flow';
import './tour.css';

const $=id=>document.getElementById(id);
const routesSeen=new Map();
function route(pack) {
  const choices=Tour.routes(pack);
  const key='dongne-itinerary-'+pack;
  let i=routesSeen.get(key)??0;
  try { i=Number(sessionStorage.getItem(key))||i;sessionStorage.setItem(key,String((i+1)%choices.length)); } catch { /* private browsing */ }
  routesSeen.set(key,(i+1)%choices.length);
  return choices[i%choices.length];
}
function reply(p,yes,house){
  if(!yes)return p.char==='sejong'?'과인은 더 좋은 자리를 기다리겠소.':'비상금은 남겨 둬야지요.';
  if(p.char==='sunsin')return '이 자리를 놓칠 수는 없지!';
  if(p.char==='yeongsil' && house)return '한옥까지 한 번에 올려 보겠소!';
  if(p.char==='heojun')return '이 정도라면 살림에 무리가 없겠군요.';
  return '이곳은 꼭 갖고 싶구나!';
}

export function createTour({pack,region,promo,model,portrait,actSet,setHtml,say,sleep,fast,paused,diary,replay,play,playLabel,home}) {
  const visit=Tour.newVisit();
  const stage=$('stage');
  let disposed=false,tip='',place=null;
  let panel,questionCard,lock;
  async function keepAwake(){
    if(disposed || document.hidden || !navigator.wakeLock || (lock && !lock.released))return;
    try {
      lock=await navigator.wakeLock.request('screen');
      if(disposed)await lock.release();
    } catch { /* Device power policy can disable wake locks. */ }
  }
  document.body.classList.add('watch-tour');
  if(promo){
    document.body.classList.add('city-screen');
    panel=document.createElement('aside');
    panel.className='tour-poster';
    $('main').append(panel);
    document.addEventListener('visibilitychange',keepAwake);
    void keepAwake();
  }
  function stop(){
    disposed=true;
    document.removeEventListener('visibilitychange',keepAwake);
    if(lock && !lock.released)void lock.release().catch(()=>{});
    questionCard?.getAnimations({subtree:true}).forEach(a=>a.cancel());
    questionCard?.remove();
    panel?.remove();
    document.body.classList.remove('watch-tour','city-screen');
    $('win').classList.remove('tour-result');
    $('win').hidden=true;
  }
  function feature(s,i){
    if(!panel || disposed)return;
    if(i!=null && ['land','spot'].includes(pack.tiles[i].kind))place=i;
    const loc=place==null?null:pack.tiles[place];
    const img=loc && model(place,loc.kind==='spot'?3:1);
    const pic=img||'img/'+(s.players[s.turn].char)+'-cheer-body.webp';
    const name=loc?.name??region+' 한 바퀴';
    const note=loc?.intro||[...pack.tiles.filter(t=>t.kind==='spot')].slice(0,3).map(t=>t.name).join(' · ');
    setHtml(panel,`<header>동네방네 <i>◆</i> ${esc(region)} 여행</header>
      <div class="tour-photo"><img src="${pic}" alt=""></div>
      <section><small>${!loc?'시티투어':loc.kind==='spot'?'가 볼 만한 곳':'우리 고장'}</small>
      <h2>${esc(name)}</h2><p>${esc(note)}</p></section>
      <footer>${s.players.map((p,k)=>`<div class="${s.turn===k?'active':''}"><img src="${portrait(p.char)}" alt="">${esc(p.name)}${p.laps?' ✓':''}</div>`).join('')}</footer>`);
  }

  function hint(s){
    const msg=Tour.guide(visit,s);
    if(!msg && tip)return;
    tip=msg||'네 사람 모두 출발점을 돌아오면 총자산으로 순위를 정해요.';
    actSet(`<div class="tour-hint"><b>${msg?'한 수 배우기':'시티투어'}</b> ${esc(tip)}</div>`);
  }
  async function ask(s,q){
    const p=s.players[s.pending.actor], name=pack.tiles[q.tile].name;
    const el=document.createElement('section');
    questionCard=el;
    el.className='tour-question';
    el.setAttribute('aria-label','훈수 두기');
    const money=n=>n?won(n):'0원';
    el.innerHTML=`<div class="tour-talk"><img src="${portrait(p.char)}" alt="">
      <div><small>훈수 ${visit.asked} / 3 · ${esc(p.name)} · ${Tour.styles[p.char]}</small>
      <h3>${esc(name)}, 살까요?</h3>
      <p>보유 ${money(p.cash)} <i>·</i> 매입가 ${money(q.price)}</p></div></div>
      <div class="tour-vote"><button class="primary" data-vote="buy">산다</button><button data-vote="pass">넘긴다</button></div>
      <footer>AI가 결정해요 · 고르지 않아도 계속돼요</footer><div class="tour-timer"></div>`;
    stage.append(el);
    let vote=null;
    const duration=fast()?850:6200;
    const timer=el.querySelector('.tour-timer').animate([{transform:'scaleX(1)'},{transform:'scaleX(0)'}],{duration,fill:'forwards'});
    // The clock freezes with the rest of the game, including its remaining time.
    const picked=new Promise(resolve=>{
      el.onclick=e=>{
        const btn=e.target.closest('[data-vote]');
        if(!btn || paused() || disposed || vote!==null)return;
        vote=btn.dataset.vote==='buy';
        resolve();
      };
    });
    await Promise.race([timer.finished.catch(()=>{}),picked]);
    if(disposed)return;
    el.onclick=null;
    timer.cancel();
    if(vote!==null){visit.answered++;if(vote===q.buy)visit.agreed++}
    const outcome=vote===null?'AI의 결정':vote===q.buy?'같은 생각이에요!':'내 훈수와 다른 선택!';
    el.innerHTML=`<div class="tour-talk" role="status"><img src="${portrait(p.char)}" alt=""><div>
      <small>${outcome} · ${esc(p.name)}</small><h3>${esc(name)} · ${q.house?'한옥까지 구입':q.buy?'구입':'포기'}</h3>
      <p>“${reply(p,q.buy,q.house)}”</p></div></div>`;
    const line=!q.buy && p.char==='sejong' ? say({key:'tour-sejong-pass'},el) : null;
    await Promise.all([sleep(fast()?380:2350),line]);
    el.remove();
  }
  async function step(s){
    const a=Tour.choose(s,visit);
    if(promo)feature(s);
    if(!promo)hint(s);
    const q=Tour.question(s,visit,a);
    if(q && !promo){
      $('dock').replaceChildren();
      await ask(s,q);
    }else await sleep(fast()?50:220);
    return a;
  }
  function record(s){
    Tour.record(visit,s);

    if(!promo)hint(s);
  }
  async function finish(s){
    const win=$('win');
    const rows=Tour.standings(s);
    const head=promo?'다음 여행이 곧 시작돼요':'여러분이라면 1등 할 수 있을까요?';
    const result=rows.map(r=>{
      const p=s.players[r.seat];
      return `<li><b>${r.rank}위</b><img src="${portrait(p.char)}" alt=""><span>${esc(p.name)}</span><strong>${r.alive?won(r.total):'파산'}</strong></li>`;
    }).join('');
    const recap=visit.answered?` · 내 훈수와 같은 선택 ${visit.agreed}/${visit.answered}회`:'';
    win.classList.add('tour-result');
    win.classList.remove('withDiary');
    win.innerHTML=`<div class="box" role="dialog" aria-label="시티투어 결과">
      <small>${esc(region)} 시티투어 · 총자산 순위</small>
      <h2>${s.players.every(p=>p.laps)?'네 사람 모두 완주!':'여행을 마쳤어요'}</h2>
      <ol class="tour-ranks">${result}</ol>
      <p>${head}</p>${promo?'':`<button class="primary" id="tourPlay">${esc(playLabel())}</button>
      <div class="tour-vote"><button id="again">다시 관전</button><button id="tourHome">다른 도시</button></div>
      ${adsOffered()?'<div class="tour-vote"><button id="tourStory">광고 보고 숨은 이야기</button><button id="tourCheer">무료 플레이 응원</button></div>':''}
      <details><summary>여행 일기${recap}</summary>${diary()}</details>`}</div>`;
    win.hidden=false;
    if(!promo)onSoloFinished({ room: false, solo: true });
    if(!promo)noteReviewFinished();
    if(promo){
      await sleep(fast()?1200:6500);
      if(!disposed)replay();
    }else{
      $('again').onclick=replay;
      $('tourPlay').onclick=play;
      $('tourHome').onclick=home;
      if($('tourStory'))$('tourStory').onclick=()=>{void offerBonusStory()};
      if($('tourCheer'))$('tourCheer').onclick=()=>{void offerCheer()};
    }
  }
  return {seed:route(pack.id),promo,stop,step,record,feature,finish,season:()=>Math.min(3,Math.floor(visit.rolls/5))};
}
