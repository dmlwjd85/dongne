// 명소의 순간. 사거나 키우면 그림엽서 한 장, 랜드마크가 되면 명소만 남은 무대를 판 위에 올린다.
// 한 순간의 주인공은 하나다. 예전에는 도장, 통행료 알림, 말풍선, 소개 카드가 한꺼번에 떠서 다 지은 명소를 덮었다
// (1280×800 태블릿에서는 거의 다, 1024×600에서는 전부). 짓는 동안에는 아무것도 덮지 않고, 다 지은 뒤 여기서 크게 보인다.
import './moment.css';
import {esc} from '../ui/text';

interface Say { face: string; name: string; text: string }
export interface MomentInfo {
  art: string; name: string; stage: string; story: string; level: number;
  /** 엽서 맨 위 작은 글: 누구의 몇 번째 명소인지 */
  who: string;
  /** 값이 들어간 HTML. 사람이 적은 글은 넣지 않는다 */
  toll: string;
  region?: string; hero?: string; mark?: string; say?: Say | null;
  /** 사는 순간이면 계약 완료 도장이 찍힌다 */
  deal?: boolean;
}
interface MomentOptions {
  grand?: boolean; label?: string; color?: string; still?: boolean;
  /** 이 화면의 빠르기로 바꾼 시간 */
  ms?: (t: number) => number;
  /** 명소가 선 자리(화면 좌표). 엽서와 무대의 그림이 그 자리에서 나온다 */
  from?: { x: number; y: number };
  /** 미리 풀어 둔 그림 */
  art?: HTMLImageElement;
  /** 무대에서만: 이 명소의 앞 세 단계 그림(미리 풀어 둔 것). 있으면 처음 모습부터 자라난다 */
  earlier?: HTMLImageElement[];
}

/** 판 하나 동안 자리마다 명소 앞에서 몇 번 말했나. 같은 대사를 살 때마다 되풀이하지 않는다 */
export function onceEach() {
  const told=new Set<string>();
  return {
    /** 이 사람이 이 대사를 처음 하면 true */
    first(seat: number,key: string){const id=seat+'/'+key;if(told.has(id))return false;told.add(id);return true},
    reset(){told.clear()},
  };
}
/** 들려줄 이야기. 살 때는 구매 창에서 이미 읽은 소개 글 말고 다른 이야기를, 키울 때는 단계마다 번갈아 들려준다.
 * 랜드마크 무대에서는 그림이 주인공이라 가장 짧은 것으로 한다 */
export function storyFor(stories: { t: string }[] | undefined,intro='',level=0): string {
  const all=(stories ?? []).map(s=>s.t).filter(t=>t && t!==intro);
  if(intro)all.push(intro);
  return level===3 ? all.reduce((a,b)=>b.length<a.length?b:a,all[0] ?? '') : all[level%all.length] ?? '';
}
const NTH=['첫','두','세','네','다섯','여섯','일곱','여덟','아홉','열','열한','열두'];
/** 3 → '세 번째' */
export const nth=(n: number)=>NTH[n-1] ? `${NTH[n-1]} 번째` : `${n}번째`;

const pips=(level: number)=>'<span class="mo-pips" aria-hidden="true">'+[0,1,2,3].map(n=>`<i class="${n<=level?'on':''}"></i>`).join('')+'</span>';
const line=(say?: Say | null)=>say ? `<div class="mo-say"><img src="${say.face}" alt=""><p><b>${esc(say.name)}</b>${esc(say.text)}</p></div>` : '';

/** 그림엽서 */
export function landmarkCard({art,name,stage,who,story,level,toll,deal,mark='',say}: MomentInfo): string {
  return `<div class="mo-card">
    <div class="mo-art"><img src="${art}" alt="${esc(name)}, ${esc(stage)}"></div>
    <div class="mo-text"><small>${esc(who)}</small><h2${name.length>8?' class="long"':''}>${esc(name)}</h2><h3>${esc(stage)}</h3><p${story.length>40?' class="long"':''}>${esc(story)}</p>
      <footer>${pips(level)}<span>통행료 ${toll}</span></footer></div>
    ${deal ? '<img class="mo-seal" src="img/stamp.webp" alt="계약 완료">' : `<b class="mo-mark">${esc(mark)}</b>`}
  </div>${line(say)}`;
}
/**
 * 무대에서 명소가 처음 모습부터 자라나는 때(ms): 이름난 명소, 대표 명소, 랜드마크.
 * 그림은 이미 있는 네 단계 그림이다. 전국 1,033곳 모두 크기와 밑단 자리가 같아서 그대로 겹치면 위로 자란다.
 */
export const GROW_STEPS = [520,860,1220] as const;

/** 랜드마크 완성. 명소와 이름만 남기고 셈은 맨 끝에 작게 둔다 */
export function landmarkStage({art,hero,name,region='',stage,who,story,toll}: MomentInfo): string {
  return `<div class="mo-back"></div>
    <div class="mo-hero"><img src="${art}" alt="${esc(name)}, ${esc(stage)}"></div>
    ${hero ? `<img class="mo-host" src="${hero}" alt="">` : ''}
    <div class="mo-title"><small>${esc(region)} · ${esc(name)}</small><strong>${esc(stage)}</strong><p>${esc(story)}</p><em>${esc(who)} · 통행료 ${toll}</em></div>`;
}

/** 판 위에 올린다. 화면을 누르면 skipped가 풀린다 */
export function openMoment(host: Element,html: string,{grand=false,label='',color='',still=false,ms=t=>t,from,art,earlier=[]}: MomentOptions={}) {
  const el=document.createElement('div');
  el.className='moment'+(grand?' grand':'');
  el.setAttribute('role','status');
  el.setAttribute('aria-label',label);
  el.style.setProperty('--c',color);
  el.innerHTML=html;
  const shown=el.querySelector<HTMLImageElement>('.mo-hero img,.mo-art img')!;
  if(art?.naturalWidth){art.className=shown.className;art.alt=shown.alt;shown.replaceWith(art)}
  let skip=()=>{};
  const skipped=new Promise<void>(resolve=>{skip=resolve});
  // 올라오는 동안 눌린 손가락에 넘어가지 않게, 다 올라온 뒤부터 받는다
  const ready=performance.now()+ms(320);
  el.addEventListener('click',()=>{if(performance.now()>=ready)skip()});
  // 휴대폰에서는 화면 전체를 덮는데(position:fixed), 판이 흔들리는 동안에는 판 안에 갇혔다가 튄다. 남은 흔들림을 먼저 거둔다
  host.getAnimations().forEach(a=>{if((a.effect as KeyframeEffect | null)?.getKeyframes().some(k=>'transform' in k))a.cancel()});
  host.append(el);
  const play=(q: string,frames: Keyframe[],duration: number,rest: KeyframeAnimationOptions={})=>{
    const node=el.querySelector(q);
    return node && node.animate(still ? [{opacity:0},{opacity:1}] : frames,{duration:ms(still?120:duration),fill:'backwards',easing:'cubic-bezier(.2,.8,.3,1)',...(still?{}:rest)});
  };
  const story=el.querySelector<HTMLElement>('.mo-title p'); // 이야기가 두 줄이면 명소를 조금 올려 자리를 낸다
  if(story && story.offsetHeight>2.2*parseFloat(getComputedStyle(story).fontSize))el.classList.add('long');
  const stages=grand && !still && earlier.length===GROW_STEPS.length ? [...earlier,el.querySelector<HTMLImageElement>('.mo-hero img')!] : [];
  if(stages.length){
    earlier.forEach(img=>{img.alt=''});
    el.querySelector('.mo-hero')!.prepend(...earlier);
  }
  const box=el.getBoundingClientRect();
  const away=from && !still ? `translate(${(from.x-box.x-box.width/2).toFixed(0)}px,${(from.y-box.y-box.height/2).toFixed(0)}px) ` : '';
  if(grand){
    play('.mo-back',[{opacity:0},{opacity:1}],360,{easing:'ease-out'});
    play('.mo-hero',[{opacity:0,transform:away+'scale(.3)'},{opacity:1,offset:.25},{transform:'scale(1.07)',offset:.72},{transform:'none'}],620);
    play('.mo-host',[{opacity:0,transform:'translateY(40%)'},{opacity:1,transform:'none'}],340,{delay:ms(380)});
    play('.mo-title',[{opacity:0,transform:'translateY(16px)'},{opacity:1,transform:'none'}],380,{delay:ms(430)});
    if(stages.length)play('.mo-title strong',[{opacity:0,transform:'scale(1.3)'},{opacity:1,transform:'none'}],260,{delay:ms(GROW_STEPS[2]+180)});
  }else{
    play('.mo-card',[{opacity:0,transform:away+'scale(.34)'},{opacity:1,offset:.4},{transform:'none'}],360);
    play('.mo-say',[{opacity:0,transform:'translateY(12px)'},{opacity:1,transform:'none'}],240,{delay:ms(260)});
  }
  // 새 모습이 밑단부터 차올라 앞 모습을 덮고, 다 덮으면 앞 모습은 바로 치운다.
  // 창틀(.mo-rise)은 올라오고 그 안의 그림은 같은 만큼 내려와 제자리에 있다. 움직이는 것은 위치와 크기뿐이라 다시 그리지 않는다
  const grown=stages.slice(1).map((img,i)=>{
    const top=i===GROW_STEPS.length-1, timing={duration:ms(top?380:250),delay:ms(GROW_STEPS[i]),fill:'backwards',easing:'cubic-bezier(.4,.1,.5,1)'} as const;
    const rise=document.createElement('div');
    rise.className='mo-rise';
    img.replaceWith(rise);
    rise.append(img,document.createElement('i'));
    const run=rise.animate([{transform:'translateY(100%)'},{transform:'none'}],timing);
    img.animate([{transform:'translateY(-100%)'},{transform:'none'}],timing);
    rise.lastElementChild!.animate([{opacity:0},{opacity:1,offset:.04},{opacity:1,offset:.7},{opacity:0}],{...timing,fill:'both'});
    run.finished.then(()=>{(i ? stages[i].parentElement! : stages[i]).remove()},()=>{});
    el.querySelector('.mo-hero')!.animate(top
      ? [{scale:'1'},{scale:'1.04 .94',offset:.14},{scale:'.98 1.06',offset:.5},{scale:'1.01 .99',offset:.78},{scale:'1'}]
      : [{scale:'1'},{scale:'1.025 .965',offset:.22},{scale:'.99 1.025',offset:.65},{scale:'1'}],
      {duration:ms(top?560:300),delay:timing.delay,easing:'ease-out'});
    return {run,at:timing.delay};
  });
  const seal=el.querySelector('.mo-seal,.mo-mark');
  const pressed=seal && !still && seal.animate([
    {opacity:0,transform:'rotate(-14deg) translateY(-90%) scale(2)'},
    {opacity:1,transform:'rotate(-8deg) scale(.92)',offset:.8},
    {opacity:1,transform:'rotate(-8deg)'},
  ],{duration:ms(230),delay:ms(330),fill:'backwards',easing:'cubic-bezier(.6,0,.9,.6)'});
  return {
    el, skipped, seal, pressed,
    /** 자라나는 순간들. 효과음을 맞출 때 쓴다 */
    grown,
    async close(){
      el.style.pointerEvents='none';
      await Promise.race([
        el.animate([{opacity:1},{opacity:0}],{duration:ms(200),fill:'forwards'}).finished.catch(()=>{}),
        new Promise(resolve=>setTimeout(resolve,ms(200)+300)), // 화면을 끈 WebView는 끝났다고 알려 주지 않는다
      ]);
      el.remove();
    },
  };
}
