import './scorebook.css';
import {packOf, assets, alive, winProgress, won, canUlt, emptyLots, sejongCost, saimdangTiles, yeongsilTiles, heojunRefund} from '../engine/engine';
import {skillOf, HEOJUN_REFUND_MAX, HEOJUN_REFUND_RATE} from '../engine/skills';
import {charById} from '../characters';
import {esc} from '../ui/text';
import {TOLL_THRESHOLD,TOLL_SPREAD} from '../engine/rules';

// Use the same tie-break as finishByAssets. Joint winners keep the same rank.
export function standings(s,k) {
  const p=s.players[k], total=assets(s,k);
  const live=alive(s).map(i=>({i,total:assets(s,i),cash:s.players[i].cash}));
  live.sort((a,b)=>b.total-a.total || b.cash-a.cash);
  const place=live.findIndex(x=>x.total===total && x.cash===p.cash)+1;
  const tied=live.filter(x=>x.total===total && x.cash===p.cash).length>1;
  const rank=p.alive?(tied?'공동 ':'')+place+'위':'파산';
  let gap='생존 중';
  if(!p.alive)gap='파산';
  else if(live.length>1){
    const other=live.find(x=>x.i!==k);
    const diff=total-other.total;
    gap=diff===0?(tied?'동점':p.cash>other.cash?'현금 우세':'현금 열세'):
      diff>0?'2위보다 '+won(diff)+' 앞섬':'1위까지 '+won(-diff);
  }
  return {rank,gap,total};
}
export function ultDescription(s,character) {
  const text = skillOf(character)?.ultText || '';
  return ['sejong','gwansun','seondeok'].includes(character) && packOf(s).tiles.some(t=>t.basePrice)
    ? text + ' 송파·서초·강남은 기본가만 할인하고 할증액은 그대로예요.' : text;
}
export function heojunPreview(s,k){
  const paid=s.players[k].tollPaid ?? 0, amount=heojunRefund(s,k);
  if(!amount)return '<p>아직 낸 통행료가 없어 쓸 수 없어요.</p>';
  const raw=paid*HEOJUN_REFUND_RATE;
  const limit=raw>HEOJUN_REFUND_MAX?' (한도 적용)':amount===HEOJUN_REFUND_MAX?' (한도 도달)':'';
  return `<p class="pay">낸 통행료 합계 ${won(paid)} × ${HEOJUN_REFUND_RATE}${raw>HEOJUN_REFUND_MAX?' = '+won(raw):''}<br><b>예상 지급액 +${won(amount)}</b>${limit}</p>`;
}
export function ultReady(s,k){
  return canUlt(s,k) && (s.players[k].char!=='heojun'||heojunRefund(s,k)>0);
}
export function ultBlock(s,k){
  const p=s.players[k];
  if(!p.alive)return '파산';
  if(!skillOf(p.char))return '기술 없음';
  if(p.ult)return '사용 완료';
  if(!canUlt(s,k))return '첫 바퀴 뒤';
  if(p.char==='sunsin')return '통행료 낼 때';
  if(p.char==='sejong'&&!emptyLots(s).some(i=>sejongCost(s,i)<=p.cash))return '살 곳 없음';
  if(p.char==='yeongsil'&&!yeongsilTiles(s,k).length)return '증축할 곳 없음';
  if(p.char==='saimdang'&&!saimdangTiles(s,k).length)return '대상 없음';
  if(p.char==='heojun'&&!ultReady(s,k))return '낸 통행료 없음';
  return null;
}
export function ultState(s,k){
  return ultBlock(s,k) ?? (s.pending?.kind==='roll' && s.pending.actor===k?'지금 가능':'굴리기 전');
}
const advice={
  sejong:'독점에 필요한 빈 땅이 남았다면 먼저 확보하세요.',
  sunsin:'명량을 쓰면 통행료 수입이 없어요. 받을 돈을 미리 쓰지 마세요.',
  yeongsil:'두 곳을 한꺼번에 키울 수 있어요. 지나갈 길의 통행료를 살펴보세요.',
  heojun:'허준이 기사회생을 써도 내가 받은 통행료는 그대로예요.',
  jeongho:'멀리 있는 명소에도 한 번에 갈 수 있어요. 빈 명소 수를 확인하세요.',
  kimgu:'독립자금에 대비해 현금 25만 원을 남겨 두세요.',
  gwansun:'이 인물 앞에 빈 땅이 이어지면 한 번에 여러 곳을 살 수 있어요.',
  saimdang:'빈 명소가 바로 랜드마크가 될 수 있어요. 필요한 곳부터 챙기세요.',
  seondeok:'도착할 빈 땅을 직접 골라 반값에 살 수 있어요. 완성 직전인 색 묶음을 살펴보세요.'
};
function route(label,n,goal){
  return '<span class="sb-track"><span>'+label+' <b>'+n+'/'+goal+'</b></span><i style="--pct:'+Math.min(100,100*n/goal)+'%"></i></span>';
}
export function summary(s,k,mine){
  const w=winProgress(s,k),p=s.players[k],{rank,total}=standings(s,k);
  const title=mine?'내 현황':esc(p.name)+' 현황';
  return '<span class="sb-line"><strong>'+title+'</strong><span>현금 '+won(p.cash)+'</span><span>재산 '+won(total)+' <b>'+rank+'</b></span></span>'+
    '<span class="sb-goals">'+route('명소',w.spots,w.spotsNeed)+'<small>또는</small>'+route('독점',w.groups,w.groupsNeed)+
    '<span class="sb-top'+(w.top?' achieved':'')+'">'+(w.top?'✓ 신도시':'+ 신도시')+'</span></span>'+
    '<span class="sb-more">'+(s.turnLimit?s.turnLimit+'턴 끝 재산 1위도 승리':'끝까지 살아남아도 승리')+'<b>승리 조건과 능력  ›</b></span>';
}
function detail(s,k,me,chars,img){
  const p=s.players[k],sk=skillOf(p.char),w=winProgress(s,k);
  const {rank,total,gap}=standings(s,k);
  const status=ultState(s,k);
  const tips=sk && k!==me && p.alive && !p.ult ? advice[p.char] : '';
  const finish=s.turnLimit?'<p><b>'+s.turnLimit+'턴 종료</b> 총재산 1위가 이겨요. 동점이면 현금이 많은 쪽이, 현금도 같으면 함께 이겨요.</p>':'<p>턴 제한이 없어 재산 순위로 끝나지 않아요.</p>';
  const left=Math.max(0,w.groupsNeed-w.groups);
  const remaining=[left?left+'묶음 더':'',!w.top?'독점한 땅에 신도시 1곳':''].filter(Boolean).join(' + ');
  const active=ultReady(s,k);
  return `<div class="sb-profile">
    <img src="${img(chars[k],'front')}" alt="">
    <div><small>${k===me?'내 캐릭터':esc(p.name)} · ${p.laps}바퀴</small>
    <h2 id="sb-name">${esc(charById(p.char||chars[k])?.name||p.name)}</h2></div>
    <strong>재산 ${rank}<small>${gap}</small></strong>
    </div>
    <div class="sb-assets"><span>현금<b>${won(p.cash)}</b></span><span>땅과 건물<b>${won(total-p.cash)}</b></span><span>총재산<b>${won(total)}</b></span></div>
    ${sk?`<section><p><b>기본 능력 · ${esc(sk.passive)}</b>${p.rescued?' (사용 완료)':''}</p>
      <p>${esc(sk.passiveText)}</p>
      <p><b>필살기 · ${esc(sk.ult)}</b> <em class="${active?'available':''}">${status}</em></p>
      <p>${esc(ultDescription(s,p.char))}</p>
      ${p.char==='heojun'&&!p.ult&&p.alive ? heojunPreview(s,k)+'<p>쿠폰을 쓰면 할인 후 낸 금액만 더해요. 받은 통행료와 세금·땅값·건축비는 제외해요. 파산할 때 자동으로 발동하지 않아요.</p>' : ''}
      <small>첫 바퀴를 마친 뒤 한 판에 한 번 · ${sk.pick==='toll'?'통행료를 낼 때':'자기 차례에 주사위를 굴리기 전'}</small>
      ${tips?'<p class="sb-tip"><b>대비하기</b> '+tips+'</p>':''}</section>`:''}
    <section><h3>승리 조건</h3>
    <p>둘 중 하나만 달성하면 바로 이겨요.</p>
    <div class="sb-way">${route('명소',w.spots,w.spotsNeed)}<span>${Math.max(0,w.spotsNeed-w.spots)}곳 더</span></div>
    <div class="sb-way">${route('색 독점',w.groups,w.groupsNeed)}<span>${remaining||'달성'}</span></div>
    ${finish}${s.players.length>1?'<p>다른 사람이 모두 파산해도 이겨요.</p>':''}</section>
    <small>모두 같은 통행료 규칙을 써요. 배수를 곱한 뒤 ${won(TOLL_THRESHOLD)}을 넘는 부분은 적게 올라요. 한 번에 최대 ${won(TOLL_THRESHOLD+TOLL_SPREAD)}이에요.</small>`;
}
export function setupScorebook({state,me,chars,img,paused}){
  const dlg=document.createElement('dialog');
  dlg.id='scorebook';
  dlg.setAttribute('aria-labelledby','sb-name');
  dlg.innerHTML='<button type="button" aria-label="상세 정보 닫기" autofocus>닫기 ×</button><div class="sb-content"></div>';
  document.body.append(dlg);
  const content=dlg.querySelector('.sb-content');
  let seat=-1,opened;
  const close=()=>{if(dlg.open)dlg.close()};
  dlg.querySelector('button').onclick=close;
  dlg.addEventListener('click',e=>{
    const r=dlg.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close();
  });
  const trigger='#players .pc, #chips .chip, #ents .pawn, #standings';
  function inspect(el){
    const s=state(),k=Number(el.dataset.seat);
    if(!s?.players[k]||s.winner||paused()||dlg.open)return;
    seat=k;opened=s.seq;
    content.innerHTML=detail(s,k,me(),chars(),img);
    dlg.showModal();dlg.scrollTop=0;
  }
  document.addEventListener('click',e=>{
    const el=e.target.closest?.(trigger);
    if(el)inspect(el);
  });
  document.addEventListener('keydown',e=>{
    if(dlg.open){if(e.key===' '||e.key.toLowerCase()==='p')e.stopPropagation();return}
    const el=e.target.closest?.(trigger);
    if(!el||el.tagName==='BUTTON'||!['Enter',' '].includes(e.key))return;
    e.stopPropagation();e.preventDefault();if(!e.repeat)inspect(el);
  });
  // A player must never lose a timed choice to an old inspection panel.
  return {close,update(s){
    if(dlg.open && (s.winner || s.seq!==opened || !s.players[seat]))close();
  }};
}
