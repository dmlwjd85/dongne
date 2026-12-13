import {packId,packUi} from './packsel';

export const playBuild=import.meta.env.MODE==='play';
type Reply={owned:string[],price?:string,status:string};
type Port={postMessage:(message:string)=>void,onmessage:(event:MessageEvent<string>)=>void};
const bridge=(window as Window & {DongnePlay?:Port}).DongnePlay;
const product='city_'+packId;
let owned=new Set<string>();
let price='',status='Google Play에서 구매 내역을 확인하고 있어요.';
export const unlocked=()=>!playBuild || packId==='dangjin' || owned.has(product);
export const purchaseLabel=()=>unlocked()?'직접 플레이':packUi.region+'편 영구 소장'+(price?' · '+price:'');
let dialog:HTMLDialogElement|undefined;
let buying=false;
const notices:Record<string,string>={
  ok:'같은 Google Play 계정의 구매 내역을 확인했어요.',
  pending:'결제가 대기 중이에요. 승인 후 구매 복원을 눌러 주세요.',
  cancelled:'구매를 취소했어요.', error:'Google Play에 연결하지 못했어요. 잠시 뒤 구매 복원을 눌러 주세요.',
  unavailable:'아직 이 상품을 구매할 수 없어요. Google Play에서 설치한 버전인지 확인해 주세요.',
  opening:'Google Play에서 구매를 확인해 주세요.',
};
function update(){
  if(dialog){
    dialog.querySelector('p')!.textContent=status;
    const buy=dialog.querySelector('button.primary') as HTMLButtonElement;
    buy.textContent=unlocked()?'확인':purchaseLabel();
    buy.disabled=!unlocked()&&(!price||buying||status===notices.pending);
  }
  document.querySelectorAll<HTMLElement>('[data-city-access]').forEach(el=>el.textContent=purchaseLabel());
  const cta=document.getElementById('tourPlay');
  if(cta)cta.textContent=unlocked()?'내가 직접 해볼래!':purchaseLabel();
}
function request(op:'sync'|'buy'|'redeem'){
  if(!bridge){status=notices.error;update();return}
  if(op==='buy'){
    if(!price||buying||unlocked())return;
    buying=true;status=notices.opening;update();
  }
  bridge.postMessage(JSON.stringify({op,product}));
}
export function openStore(){
  if(!playBuild)return;
  if(!dialog){
    const d=dialog=document.createElement('dialog');
    d.className='play-shop';
    d.innerHTML='<h2>도시 이용권</h2><div></div><p role="status"></p><button class="primary"></button><button data-restore>구매 복원</button> <button data-redeem>코드 사용</button> <button data-close>닫기</button>';
    d.querySelector('div')!.textContent=packUi.region+'편 · '+(packId==='dangjin'?'무료': '한 번 구매하면 직접 플레이와 방 만들기가 열려요. 시티투어와 다른 사람의 방 참가는 무료예요.');
    d.querySelector('button.primary')!.addEventListener('click',()=>unlocked()?d.close():request('buy'));
    d.querySelector('[data-restore]')!.addEventListener('click',()=>request('sync'));
    d.querySelector('[data-redeem]')!.addEventListener('click',()=>request('redeem'));
    d.querySelector('[data-close]')!.addEventListener('click',()=>d.close());
    document.body.append(d);
  }
  update();
  if(!dialog.open)dialog.showModal();
  request('sync');
}
if(playBuild){
  document.documentElement.classList.add('play-build');
  if(bridge){
    bridge.onmessage=e=>{
      const r:Reply=JSON.parse(e.data);
      const before=unlocked();
      if(Array.isArray(r.owned))owned=new Set(r.owned);
      price=r.price||'';
      status=unlocked()?'이 기기에서 '+packUi.region+'편을 플레이할 수 있어요.':notices[r.status]??notices.error;
      if(before!==unlocked())document.dispatchEvent(new Event('city-owned'));
      buying=false;
      update();
    };
    request('sync');
  }else status=notices.error;
}
