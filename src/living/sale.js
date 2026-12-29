import './sale.css';
import {hasGroup, levelName, money, saleBuyers, saleFloor, saleTiles, tileOf, tileValue, toll, tradeWorthPopup, won} from '../engine/engine';
import {MAN, SALE_MAX} from '../engine/rules';
import {roundMan} from '../engine/money';
import {esc, eul} from '../ui/text';

/* 출발선 땅 팔기 화면. 규칙은 engine.ts의 saleOffer·saleAsk·saleBid가 정하고 여기서는 묻기만 한다. */
const man = n => Math.round(n/MAN);
const kindOf = (s,i) => tileOf(s,i).kind==='spot' ? '명소' : '땅';
/** 물가가 비싼 도시에서는 한 번에 더 크게 올리고 내린다 */
const steps = s => { const unit=Math.max(1,man(money(s,MAN))); return [10*unit,unit]; };

function stepper(s,price,name){
  const [big,small]=steps(s);
  const b=(n)=>`<button type="button" data-sale-add="${n}" aria-label="${Math.abs(n)}만 원 ${n<0?'내리기':'올리기'}">${n<0?'−':'+'}${Math.abs(n)}</button>`;
  return `<div class="sale-price" role="group" aria-label="${name}">${b(-big)}${b(-small)}<output>${won(price)}</output>${b(small)}${b(big)}</div>`;
}

export function clampPrice(s,price,least,most){
  return Math.max(least,Math.min(most,roundMan(price)));
}

/** 팔 사람: 칸과 값을 고른다. draft = {tile, price} */
export function offerHtml(s,draft){
  const seat=s.pending.actor, mine=saleTiles(s,seat);
  const cell=i=>{
    const t=tileOf(s,i), full=t.kind==='land' && t.group!==undefined && hasGroup(s,seat,t.group);
    return `<button type="button" data-sale-tile="${i}" aria-pressed="${draft?.tile===i}" class="${draft?.tile===i?'primary':''}"><b>${esc(t.name)}</b><small>${esc(levelName(s,i,s.owners[i].level))} · 값어치 ${won(tileValue(s,i))}${full?' · 독점 중':''}</small></button>`;
  };
  const skip=`<button type="button" class="ghost" data-sale-back>월급날로 돌아가기</button>`;
  if(!draft)return `<p>팔 땅이나 명소를 고른 뒤 가격을 정해요.</p>
    <div class="btns pick sale-lots">${mine.map(cell).join('')}</div><div class="btns">${skip}</div>`;
  const {tile,price}=draft, value=tileValue(s,tile), buyers=saleBuyers(s,seat,price);
  const quick=[['반값',.5],['제값',1],['1.5배',1.5],['2배',2]].map(([label,k])=>{
    const p=clampPrice(s,value*k,saleFloor(s,tile),SALE_MAX);
    return `<button type="button" data-sale-set="${p}" aria-pressed="${p===price}">${label}</button>`;
  }).join('');
  const who=buyers.length ? `이 값을 낼 수 있는 사람 <b>${buyers.map(i=>esc(s.players[i].name)).join(', ')}</b>` : '<b class="sale-none">이 값을 낼 수 있는 사람이 없어요. 값을 내려 보세요.</b>';
  const lot = tileOf(s,tile);
  const full = lot.group !== undefined && hasGroup(s,seat,lot.group);
  return `<p class="pay"><b>${esc(lot.name)}</b> · ${esc(levelName(s,tile,s.owners[tile].level))}
    <small>값어치 ${won(value)}${full?' · 팔면 독점이 풀려요':''}</small></p>
    <div class="btns"><button type="button" data-sale-reselect>지도에서 다시 고르기</button></div>
    <div class="sale-set">${stepper(s,price,'파는 값')}<div class="sale-quick">${quick}</div><p data-selection role="status">${who}</p></div>
    <div class="btns"><button type="button" class="primary" data-a='${JSON.stringify({type:'sale',tile,price})}' ${buyers.length?'':'disabled'}>${won(price)}에 내놓기</button>${skip}</div>`;
}

function lotCard(s,art){
  const {actor,tile,price}=s.pending, t=tileOf(s,tile);
  return `<div class="sale-lot">${art?`<img alt="" src="${art}">`:''}<div><strong>${esc(t.name)}</strong>
    <small>${esc(s.players[actor].name)}님의 ${kindOf(s,tile)} · ${esc(levelName(s,tile,s.owners[tile].level))} · 값어치 ${won(tileValue(s,tile))}</small><em>${won(price)}</em></div></div>`;
}
const clock='<div class="sale-clock" role="timer"><i></i><b></b></div>';

function gain(s,seat,tile){
  const owners=s.owners.slice(); owners[tile]={...owners[tile],owner:seat};
  const rent=won(toll({...s,owners},tile));
  return tradeWorthPopup(s,seat,tile) && tileOf(s,tile).kind==='land' ? `사면 <b>독점 완성</b> · 통행료 ${rent}` : `사면 통행료 ${rent}`;
}

/** 살 사람들: 이 기기에 앉은 사람마다 한 줄. answers = Map(자리 → 답) */
export function askHtml(s,seats,answers,art){
  const {tile,price}=s.pending;
  return lotCard(s,art)+clock+seats.map(k=>{
    const done=answers.get(k), p=s.players[k];
    const who=seats.length>1?`<b class="sale-who">${esc(p.name)}</b>`:'';
    return `<div class="sale-row">${who}<small>${gain(s,k,tile)} · 사고 나면 ${won(p.cash-price)}</small>
      <div class="btns"><button type="button" class="primary" data-sale-yes="${k}" ${done===undefined?'':'disabled'}>${done===true?'✓ 매입 눌렀어요':'매입'}</button>
      <button type="button" class="ghost" data-sale-no="${k}" ${done===undefined?'':'disabled'}>${done===false?'✓ 안 사요':'안 사기'}</button></div></div>`;
  }).join('');
}

/** 둘 이상이 눌렀을 때 한 사람씩 값을 써낸다 */
export function bidHtml(s,seat,price,crowd,art){
  const p=s.players[seat], names=s.pending.buyers.filter(k=>k!==seat).map(k=>esc(s.players[k].name)).join(', ');
  return lotCard(s,art)+clock+`<p>${crowd?`<b>${esc(p.name)}</b>님만 보고 써 주세요. `:''}${names}님도 사고 싶어 해요. 가장 높은 값을 쓴 사람이 사요.</p>
    <div class="sale-set">${stepper(s,price,'사는 값')}<p data-selection role="status">가진 돈 ${won(p.cash)} · 사고 나면 ${won(p.cash-price)}</p></div>
    <div class="btns"><button type="button" class="primary" data-sale-bid="${price}">${won(price)} 써내기</button></div>`;
}

/** 남은 시간 막대. 멈춤 중에는 시간도 멈춘다. 돌려준 함수를 부르면 끝난다 */
export function startClock(root,ms,paused,done,deadline,restored){
  let left=restored ?? ms, last=performance.now();
  const draw=()=>{
    const el=root.querySelector('.sale-clock');
    if(!el)return;
    el.style.setProperty('--left',Math.max(0,left/ms));
    const text=String(Math.max(0,Math.ceil(left/1000)))+'초', b=el.querySelector('b');
    if(b.textContent!==text)b.textContent=text;
  };
  const timer=setInterval(()=>{
    const now=performance.now();
    if(!paused()){
      const end=deadline?.();
      left=end ? end-Date.now() : left-(now-last);
    }
    last=now;
    draw();
    if(left<=0){clearInterval(timer);done()}
  },100);
  draw();
  const stop=()=>clearInterval(timer);
  stop.left=()=>left;
  return stop;
}

export function doneText(s,e){
  const name=tileOf(s,e.tile).name, who=k=>esc(s.players[k].name);
  if(!e.bids)return `${who(e.seat)}님이 <em>${esc(eul(name))}</em> ${won(e.price)}에 샀어요`;
  // 좁은 화면에서 뒤가 잘려도 누가 얼마에 샀는지는 남게 산 사람을 앞에 둔다
  const others=e.bids.filter(b=>b.seat!==e.seat).map(b=>`${who(b.seat)} ${won(b.price)}`).join(' · ');
  return `<em>${who(e.seat)}님이 ${esc(eul(name))} ${won(e.price)}에 매입!</em> ${others}`;
}
