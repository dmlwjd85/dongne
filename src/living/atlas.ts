import { PACK_LIST, PACK_UI, packId, packUi } from './packsel';
import { PITCH, pitchHtml } from './pitch';
import { browseLandmarks } from './landmarks';

// Percentages on the illustrated atlas, then the centres of the separate touch labels.
// Keep dense west-coast locations at their pins, move only their labels out to sea.
export const stops: Record<string,[number,number,number,number]> = {
  seoul:[38.4,17,17,12], pyeongtaek:[40.5,28.4,67,16],
  dangjin:[33,31.5,15,26], seosan:[30,34.5,13,40],
  chungnam:[34,38.5,16,54], daejeon:[44.5,42,69,46],
  cheonan:[42,32.5,68,31],
  gyeongju:[71,54,84,61],
  suncheon:[46,68.7,69,77],
};
const url = import.meta.env.BASE_URL;
function preview() {
  const box = document.createElement('dialog');
  box.className = 'atlas-preview';
  box.setAttribute('aria-label', packUi.region+'편 게임판');
  const name = ['dangjin','chungnam'].includes(packId) ? 'base' : 'home';
  box.innerHTML = `<img alt="${packUi.region}편 게임판" src="${url}${packUi.img}${name}.webp"><button>닫기 ×</button>`;
  document.body.append(box);
  box.onclick = () => box.close();
  box.onclose = () => box.remove();
  box.showModal();
}

export function setupAtlas(select: (id:string)=>void, go:()=>void) {
  const atlas = document.querySelector<HTMLElement>('#atlas')!;
  const pins:string[] = [], labels:string[] = [];
  for (const {id,name} of PACK_LIST) {
    const [x,y,lx,ly] = stops[id];
    const active = id===packId;
    pins.push(`<g data-pin="${id}" class="${active?'chosen':''}">
      <path d="M${lx} ${ly} L${x} ${y}"/><circle cx="${x}" cy="${y}" r="1.15"/>
      <circle cx="${x}" cy="${y}" r=".55"/><circle class="hit" cx="${x}" cy="${y}" r="2.2"/></g>`);
    labels.push(`<button data-v="${id}" style="left:${lx}%;top:${ly}%" aria-label="${name}" aria-pressed="${active}">
      <img src="${url}img/destinations/${id}.webp" alt=""><b>${PACK_UI[id].region}</b></button>`);
  }
  atlas.innerHTML = `<div class="travel">
    <div class="cartouche"><strong>전국 여행 지도</strong><span>여행지 ${PACK_LIST.length}곳</span></div>
    <div class="chart" data-seg="pack" role="group" aria-label="여행지 선택">
      <img class="korea" src="${url}img/korea.webp" alt="" fetchpriority="high" draggable="false">
      <svg viewBox="0 0 100 100" aria-hidden="true">${pins.join('')}</svg>${labels.join('')}
    </div></div>
    <aside class="journey" aria-label="${packUi.region} 소개">
      ${pitchHtml(packUi.region,PITCH[packId])}
      <div class="trip-actions"><button class="browse">명소 구경</button><button class="view-board">게임판 보기</button>
      <button class="depart primary"></button></div>
    </aside>`;
  const chart = atlas.querySelector<HTMLElement>('.chart')!;
  chart.onclick = event => {
    const el = (event.target as Element).closest<HTMLElement>('[data-pin],[data-v]');
    const id = el?.dataset.pin ?? el?.dataset.v;
    if (id && !chart.inert) select(id);
  };
  atlas.querySelector<HTMLButtonElement>('.browse')!.onclick = browseLandmarks;
  atlas.querySelector<HTMLButtonElement>('.view-board')!.onclick = preview;
  const depart = atlas.querySelector<HTMLButtonElement>('.depart')!;
  depart.onclick = go;
  return (locked:boolean, action:string) => {
    chart.inert = locked;
    chart.setAttribute('aria-disabled', String(locked));
    depart.hidden = !action;
    depart.textContent = action;
  };
}

export function setupFullscreen() {
  type ScreenPort = {postMessage(op:string):void; onmessage:(e:MessageEvent<string>)=>void};
  const native = import.meta.env.MODE==='play' ? (window as Window & {DongneScreen?:ScreenPort}).DongneScreen : undefined;
  let immersive = false;
  const buttons = document.querySelectorAll<HTMLButtonElement>('[data-fullscreen]');
  const update = () => {
    for (const button of buttons) {
      const on = native ? immersive : !!document.fullscreenElement;
      button.hidden = !native && !document.fullscreenEnabled;
      button.setAttribute('aria-pressed',String(on));
      button.textContent = on ? '전체화면 해제' : '전체화면';
    }
  };
  for (const button of buttons) button.onclick = async () => {
    try {
      if (native) return native.postMessage('toggle');
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen({navigationUI:'hide'});
    } catch {
      button.textContent = '전체화면 불가';
      setTimeout(update,1800);
    }
  };
  if(native){
    native.onmessage = e => { immersive = e.data==='on'; update(); };
    native.postMessage('sync');
  } else document.addEventListener('fullscreenchange',update);
  update();
}
