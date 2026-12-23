import {
  CITY_PACK_PRODUCTS,
  REMOVE_ADS_PRODUCT,
  adsRemovedFromOwned,
  regionUnlocked,
} from './access';

export const playBuild = import.meta.env.MODE === 'play';
type Reply = {owned: string[]; price?: string; status: string; adsRemoved?: boolean};
type Port = {postMessage: (message: string) => void; onmessage: (event: MessageEvent<string>) => void};
const bridge = typeof window === 'undefined' ? undefined : (window as Window & {DongnePlay?: Port}).DongnePlay;
const product = REMOVE_ADS_PRODUCT;
let owned = new Set<string>();
let price = '';
let status = 'Google Play에서 구매 내역을 확인하고 있어요.';
export const unlocked = () => regionUnlocked();
export const adsRemoved = () => !playBuild || adsRemovedFromOwned(owned);
export const purchaseLabel = () => '직접 플레이';
export const removeAdsLabel = () =>
  adsRemoved() ? '광고 제거됨' : '광고 제거 (1회 결제)' + (price ? ' · ' + price : '');
let dialog: HTMLDialogElement | undefined;
let buying = false;
const notices: Record<string, string> = {
  ok: '같은 Google Play 계정의 구매 내역을 확인했어요.',
  pending: '결제가 대기 중이에요. 승인 후 구매 복원을 눌러 주세요.',
  cancelled: '구매를 취소했어요.',
  error: 'Google Play에 연결하지 못했어요. 잠시 뒤 구매 복원을 눌러 주세요.',
  unavailable: '아직 이 상품을 구매할 수 없어요. Google Play에서 설치한 버전인지 확인해 주세요.',
  opening: 'Google Play에서 구매를 확인해 주세요.',
};
function ownedNote(): string {
  if (owned.has(REMOVE_ADS_PRODUCT)) return '이 기기에서 광고가 제거되어 있어요.';
  if (CITY_PACK_PRODUCTS.some((id) => owned.has(id)))
    return '예전에 지역팩을 구매하셔서 광고 제거 혜택이 적용되어 있어요.';
  return '모든 고장을 무료로 여행할 수 있어요. 광고는 원할 때만 보는 선택형이에요.';
}
function update() {
  if (typeof document === 'undefined') return;
  if (dialog) {
    dialog.querySelector('p')!.textContent = status;
    const buy = dialog.querySelector('button.primary') as HTMLButtonElement;
    buy.textContent = adsRemoved() ? '확인' : removeAdsLabel();
    buy.disabled = !adsRemoved() && (!price || buying || status === notices.pending);
  }
  document.querySelectorAll<HTMLElement>('[data-city-access]').forEach((el) => {
    el.textContent = removeAdsLabel();
  });
  const cta = document.getElementById('tourPlay');
  if (cta) cta.textContent = '내가 직접 해볼래!';
}
function request(op: 'sync' | 'buy' | 'redeem') {
  if (!bridge) {
    status = notices.error;
    update();
    return;
  }
  if (op === 'buy') {
    if (!price || buying || adsRemoved()) return;
    buying = true;
    status = notices.opening;
    update();
  }
  bridge.postMessage(JSON.stringify({op, product}));
}
export function openStore() {
  if (!playBuild || typeof document === 'undefined') return;
  if (!dialog) {
    const d = (dialog = document.createElement('dialog'));
    d.className = 'play-shop';
    d.innerHTML =
      '<h2>광고 제거</h2><div></div><p role="status"></p><button class="primary"></button><button data-restore>구매 복원</button> <button data-redeem>코드 사용</button> <button data-close>닫기</button>';
    d.querySelector('div')!.textContent =
      '한 번 구매하면 선택형 응원 광고가 더 이상 나오지 않아요. 예전 지역팩을 구매한 계정은 구매 복원만으로 같은 혜택을 받아요. 승부는 주사위와 판단으로만 정해져요.';
    d.querySelector('button.primary')!.addEventListener('click', () => (adsRemoved() ? d.close() : request('buy')));
    d.querySelector('[data-restore]')!.addEventListener('click', () => request('sync'));
    d.querySelector('[data-redeem]')!.addEventListener('click', () => request('redeem'));
    d.querySelector('[data-close]')!.addEventListener('click', () => d.close());
    document.body.append(d);
  }
  update();
  if (!dialog.open) dialog.showModal();
  request('sync');
}
if (playBuild && typeof document !== 'undefined') {
  document.documentElement.classList.add('play-build');
  if (bridge) {
    bridge.onmessage = (e) => {
      const r: Reply = JSON.parse(e.data);
      const beforeAds = adsRemoved();
      if (Array.isArray(r.owned)) owned = new Set(r.owned);
      price = r.price || '';
      status = adsRemoved() ? ownedNote() : notices[r.status] ?? notices.error;
      if (beforeAds !== adsRemoved()) document.dispatchEvent(new Event('ads-changed'));
      buying = false;
      update();
    };
    request('sync');
  } else status = notices.error;
}
