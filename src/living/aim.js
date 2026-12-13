// One opportunity or risk per parity. These are possible stops, never a promise.
export function aimPanel(s,seat,DN) {
  const {pack,E,esc}=DN, p=s.players[seat], best=[null,null];
  const weather=[DN.Seasons.forecast(s,seat,false),DN.Seasons.forecast(s,seat,true)];
  const probability=Number((50+50*E.diceControl(s,seat)).toFixed(1));
  for(let d=2;d<=12;d++){
    const effect=weather[d%2],steps=d+(effect?.steps??0);
    const i=(p.pos+steps)%pack.tiles.length,t=pack.tiles[i],o=s.owners[i];
    let priority=0,hint='';
    if(o && o.owner!==seat){
      const fee=E.toll(s,i);
      priority=fee>=300000?8:3;
      hint='통행료 '+E.won(fee);
    }else if(!o && t.price && t.price<=p.cash+(effect?.cash??0)){
      if(t.kind==='spot'){
        priority=E.spotCount(s,seat)>=DN.R.WIN_SPOTS-1?12:5;
        hint='명소 확보';
      }else{
        const other=pack.tiles.flatMap((a,k)=>a.kind==='land'&&k!==i&&a.group===t.group?[s.owners[k]?.owner]:[]);
        if(other.length && other.every(k=>k===seat)){priority=11;hint='독점 완성'}
        else if(other.length && other[0]!=null && other.every(k=>k===other[0])){priority=10;hint='독점 견제'}
        else {priority=4;hint='빈 땅'}
      }
    }else if(t.kind==='island'){priority=6;hint='무인도 주의'}
    else if(t.kind==='start'){priority=9;hint='월급 두 배'}
    else if(t.kind==='travel'){priority=5;hint='여행'}
    else if(t.kind==='chance'){priority=2;hint='찬스'}
    const score=priority*10+6-Math.abs(7-d);
    if(priority && score>(best[d%2]?.score??0)){
      best[d%2]={score,text:steps+'칸 · '+(t.price?t.name+' ':'')+hint};
    }
  }
  const choice=k=>{
    const effect=weather[k];
    const stops=(k?[3,5,7,9,11]:[2,4,6,8,10,12]).map(n=>n+(effect?.steps??0));
    const loss=effect && (effect.steps<0 || effect.cash<0);
    const info=effect?`<strong class="forecast${loss?' loss':''}">${esc(effect.text)}</strong>`:'';
    return `<div><b>${k?'홀수':'짝수'}</b>${info}<small>${esc(best[k]?.text??stops.join(' · '))}</small></div>`;
  };
  return `<div class="aim"><div class="aim-track">${[1,0].map(choice).join('')}</div>
    <span class="aim-tip">${weather[1]?.affinity?weather[1].affinity+' · ':''}꾹 눌러 홀짝 선택 · ${probability}%</span></div>`;
}

// Preserve click/keyboard activation. A quick tap never sends a gauge.
// Only change the highlight at a boundary, not on every animation frame.
export function aimControl(host,active,audio,showStops){
  let held=null, timer=0;
  function cancel(){
    clearTimeout(timer);
    if(!held)return;
    showStops(null);
    held.panel.removeAttribute('data-aim');
    held.button.classList.remove('pressed');
    held=null;
  }
  function tick(){
    if(!held || !active() || !held.button.isConnected)return cancel();
    held.odd=held.odd==null?true:!held.odd;
    held.panel.dataset.aim=held.odd?'odd':'even';
    showStops(held.odd);
    audio.fx('tick',held.odd?1:1.23,.31);
    timer=setTimeout(tick,680);
  }
  function down(button,id){
    if(!button || !active() || held || button.disabled)return;
    const panel=host.querySelector('.aim');
    if(!panel)return;
    held={button,panel,id};
    button.classList.add('pressed');
    timer=setTimeout(tick,225);
  }
  function release(id,valid){
    if(!held || id!==held.id)return;
    const {button,odd,panel}=held;
    cancel();
    if(!valid || !active() || !button.isConnected)return;
    if(odd!=null){
      panel.dataset.aim=odd?'odd':'even';
      button.dataset.gauge=odd?'0.25':'0.75';
    }
    button.click();
    delete button.dataset.gauge;
  }
  host.addEventListener('pointerdown',e=>{
    const b=e.target.closest('button.aim-roll');
    if(!e.isPrimary || e.button!==0 || !b)return;
    b.setPointerCapture(e.pointerId);
    down(b,e.pointerId);
  });
  host.addEventListener('pointerup',e=>{
    if(held && held.id===e.pointerId)
      release(e.pointerId,held.button.contains(document.elementFromPoint(e.clientX,e.clientY)));
  });
  // The captured pointer also generates a native click, including after a drag out.
  host.addEventListener('click',e=>{
    if(e.detail && e.target.closest('.aim-roll'))e.stopImmediatePropagation();
  },true);
  for(const type of ['lostpointercapture','pointercancel'])
    host.addEventListener(type,e=>{if(held?.id===e.pointerId)cancel()});
  host.addEventListener('keydown',e=>{
    if(e.code==='Space' && e.target.matches('.aim-roll')){
      e.stopPropagation();e.preventDefault();
      if(!e.repeat)down(e.target,'key');
    }
  });
  host.addEventListener('keyup',e=>{if(e.code==='Space' && held?.id==='key'){e.preventDefault();release('key',true)}});
  host.addEventListener('focusout',()=>{if(held?.id==='key')cancel()});
  window.addEventListener('blur',cancel);
  return cancel;
}
