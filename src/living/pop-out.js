// 필살기: 그 인물이 판 액자를 뚫고 화면 앞으로 튀어나온다.
// 그림(img/pop/<인물>.webp)은 머리 쪽이 크고 발 쪽이 작게 미리 구워 둔 것이라(scripts/pop-out.py),
// 화면에서는 발끝을 축으로 크기만 바꾼다. 번짐이나 필터를 쓰지 않아 약한 태블릿에서도 그림 두 장 값이면 된다.

export const popArt = char => `img/pop/${char}.webp`;
const shade = char => `img/pop/${char}-s.webp`;
/** 그림에서 발끝의 자리 (너비·높이에 대한 비율) */
const TOE = [.49,.982];
/** 그림자 그림이 사방에 더 두른 여백 (그림 높이에 대한 비율) */
const PAD = .12;

const cache = new Map();
function load(src) {
  let entry=cache.get(src);
  if(!entry){
    const image=new Image();
    image.src=src;
    entry={image,ready:image.decode().then(()=>true,()=>{cache.delete(src);return false})};
    cache.set(src,entry);
  }
  return entry;
}
/** 이 판에 나오는 인물의 그림을 미리 받아 둔다 */
export function preloadPop(chars) {
  for(const char of new Set(chars)){load(popArt(char));load(shade(char))}
}
/** 그림이 준비될 때까지 조금만 기다린다. 늦거나 없으면 null (차례를 붙잡지 않는다) */
export async function popImages(char,wait=700) {
  const list=[load(popArt(char)),load(shade(char))];
  const done=await Promise.race([Promise.all(list.map(e=>e.ready)),new Promise(r=>setTimeout(r,wait,[false]))]);
  if(!done[0])return null;
  return {body:list[0].image,shadow:done[1]?list[1].image:null,aspect:list[0].image.naturalWidth/list[0].image.naturalHeight};
}

const clamp=(n,a,b)=>Math.min(Math.max(n,a),Math.max(a,b));
/**
 * 인물이 설 자리 (판 화면 왼쪽 위가 0,0). foot은 말의 발밑.
 * right·above는 액자 밖으로 나가도 되는 만큼: 옆 안내판의 돈과 이름이 읽히게 손끝만 걸친다.
 */
export function popPlace({W,H,right=0,above=0,foot,aspect}) {
  const y=clamp(foot[1],H*.78,H*.97);
  const h=Math.min((y+above)/TOE[1],W*.86/aspect);
  const w=h*aspect;
  const left=clamp(foot[0]-w*TOE[0],-w*.04,W+right-w);
  return {left,top:y-h*TOE[1],w,h};
}
/** 확대 화면에서 발밑을 둘 자리 (화면 너비·높이에 대한 비율): 손끝이 오른쪽 액자를 넘게 */
export function popAim({W,H,right=0,above=0,aspect}) {
  const y=.9,h=Math.min((H*y+above)/TOE[1],W*.86/aspect),w=h*aspect;
  return [clamp((W+right-w*(1-TOE[0]))/W,.4,.84),y];
}

let current=null;
export function clearPop() { current?.remove();current=null }

/** from: 말의 발밑과 키(화면 픽셀). dim: 뒤를 살짝 눌러 줄 판 화면의 크기 [너비,높이]. 튀어나왔다가 제자리로 돌아가면 끝난다. 새 판이 시작되면 바로 끝난다 */
export async function popOut(host,{art,place,origin,from,ms,fade=false,dim=null}) {
  clearPop();
  const {left,top,w,h}=place;
  const layer=current=document.createElement('div');
  layer.className='popout';
  layer.setAttribute('aria-hidden','true');
  layer.style.transform=`translate(${origin[0]}px,${origin[1]}px)`;
  const veil=dim && document.createElement('i');
  if(veil){
    veil.className='popdim';
    veil.style.cssText=`width:${dim[0]}px;height:${dim[1]}px`;
  }
  const figure=document.createElement('div');
  figure.className='popfig';
  figure.style.cssText=`left:${left}px;top:${top}px;width:${w}px;height:${h}px;transform-origin:${TOE[0]*100}% ${TOE[1]*100}%`;
  if(art.shadow){
    const s=art.shadow.cloneNode();
    s.alt='';s.className='popshade';
    s.style.cssText=`left:${-PAD*h}px;top:${-PAD*h}px;width:${w+2*PAD*h}px;height:${h*(1+2*PAD)}px`;
    figure.append(s);
  }
  const spot=document.createElement('i');
  spot.className='popfoot';
  const body=art.body.cloneNode();
  body.alt='';body.className='popbody';
  figure.append(spot,body);
  if(veil)layer.append(veil);
  layer.append(figure);
  host.append(layer);
  const start=`translate(${from.x-left-w*TOE[0]}px,${from.y-top-h*TOE[1]}px) scale(${from.h/h})`;
  const timing={duration:ms,fill:'both'};
  const frames=fade ? [{opacity:0},{opacity:1,offset:.14},{opacity:1,offset:.86},{opacity:0}] : [
    {transform:start,easing:'cubic-bezier(.2,.75,.3,1)'},
    {transform:'translate(0,0) scale(1.06)',offset:.2,easing:'ease-in-out'},
    {transform:'translate(0,0) scale(1)',offset:.29,easing:'ease-in-out'},
    {transform:'translate(0,0) scale(1.025)',offset:.86,easing:'cubic-bezier(.6,0,.8,.4)'},
    {transform:start}];
  const run=figure.animate(frames,timing);
  veil && veil.animate([{opacity:0},{opacity:1,offset:.16},{opacity:1,offset:.84},{opacity:0}],timing);
  // 판이 새로 시작되면 층이 지워지는데, 떼어 낸 요소의 연출은 끝을 알리지 않을 수 있어 스스로 확인한다
  const gone=new Promise(resolve=>{
    const timer=setInterval(()=>{if(!layer.isConnected || run.playState==='finished'){clearInterval(timer);resolve()}},120);
  });
  await Promise.race([run.finished.catch(()=>{}),gone]);
  layer.remove();
  if(current===layer)current=null;
}
