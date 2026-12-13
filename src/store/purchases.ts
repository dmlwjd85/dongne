/**
 * 인앱결제 자리 (구글 플레이 결제, 나중에 앱스토어 결제도 같은 코드).
 * - 상품 목록은 store.config.json의 products. 플레이 콘솔에 같은 ID로 등록하면 값이 붙어서 상점에 나온다.
 *   등록 전에는 상점이 "준비 중"으로 보인다.
 * - 구매는 기기의 플레이스토어 계정에 묶인다. 따로 로그인하지 않아도 기기를 바꾸거나 다시 깔면 되살아난다.
 * - 가진 상품은 앱을 켤 때마다 스토어에 다시 물어서 맞춘다(환불되면 사라진다). 인터넷이 없을 때는 지난번 값을 쓴다.
 */
import { STORE } from './config';
import { isNativeApp, platform } from './native';
import { grantsNoAds, ownedProductIds } from './rules';

type Lib = typeof import('@capgo/native-purchases');

export interface ShopItem {
  id: string;
  name: string;
  note: string;
  /** 스토어가 알려 준 값 (예: ₩1,200) */
  price: string;
  owned: boolean;
}
export type BuyResult = 'ok' | 'cancel' | 'pending' | 'fail';

const KEY = 'dongne-store-owned';
let lib: Lib | null = null;
const owned = new Set<string>(readCache());
const listeners = new Set<() => void>();

function readCache(): string[] {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? '[]') as unknown;
    return Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : [];
  } catch {
    return [];
  }
}
function setOwned(ids: string[]): void {
  owned.clear();
  ids.forEach((id) => owned.add(id));
  try {
    localStorage.setItem(KEY, JSON.stringify(ids));
  } catch {
    /* 저장이 막힌 기기 */
  }
  listeners.forEach((fn) => fn());
}

async function load(): Promise<Lib | null> {
  if (!isNativeApp()) return null;
  lib ??= await import('@capgo/native-purchases');
  return lib;
}

/** 가진 상품이 바뀌면 부른다 */
export function onOwnedChange(fn: () => void): void {
  listeners.add(fn);
}

/** 광고 없애기를 가졌는지 */
export function hasNoAds(): boolean {
  return grantsNoAds(owned, STORE.products);
}

/** 스토어에 물어서 가진 상품을 맞춘다 */
export async function refreshOwned(): Promise<void> {
  const L = await load();
  if (!L || !STORE.products.length) return;
  try {
    const { purchases } = await L.NativePurchases.getPurchases({ productType: L.PURCHASE_TYPE.INAPP });
    setOwned(ownedProductIds(purchases, STORE.products, platform()));
  } catch {
    /* 인터넷이 없거나 스토어가 응답하지 않음: 지난번 값을 그대로 쓴다 */
  }
}

/** 상점에 보여 줄 상품 (스토어에 등록되어 값을 받아 온 것만) */
export async function shopItems(): Promise<ShopItem[]> {
  const L = await load();
  if (!L || !STORE.products.length) return [];
  try {
    const { isBillingSupported } = await L.NativePurchases.isBillingSupported();
    if (!isBillingSupported) return [];
    const { products } = await L.NativePurchases.getProducts({ productIdentifiers: STORE.products.map((p) => p.id), productType: L.PURCHASE_TYPE.INAPP });
    return STORE.products.flatMap((p) => {
      const s = products.find((x) => x.identifier === p.id);
      return s ? [{ id: p.id, name: p.name, note: p.note, price: s.priceString, owned: owned.has(p.id) }] : [];
    });
  } catch {
    return [];
  }
}

/** 상품 사기. 스토어의 결제 창이 뜨고, 결과를 돌려준다 */
export async function buy(id: string): Promise<BuyResult> {
  const L = await load();
  const p = STORE.products.find((x) => x.id === id);
  if (!L || !p) return 'fail';
  try {
    const t = await L.NativePurchases.purchaseProduct({ productIdentifier: id, productType: L.PURCHASE_TYPE.INAPP, quantity: 1, isConsumable: p.kind === 'consumable' });
    if (platform() === 'android' && t.purchaseState !== '1') return 'pending';
    if (p.kind === 'permanent') setOwned([...new Set([...owned, id])]);
    else window.dispatchEvent(new CustomEvent('dongne:purchased', { detail: { id } }));
    return 'ok';
  } catch (e) {
    const err = e as { code?: string; message?: string };
    if (err.code === 'USER_CANCELED' || /cancel/i.test(err.message ?? '')) return 'cancel';
    if (err.code === 'PURCHASE_PENDING') return 'pending';
    if (err.code === 'ITEM_ALREADY_OWNED') {
      await refreshOwned();
      return owned.has(id) ? 'ok' : 'fail';
    }
    return 'fail';
  }
}

/** 구매 복원 (기기를 바꿨거나 다시 깔았을 때) */
export async function restore(): Promise<void> {
  const L = await load();
  if (!L) return;
  try {
    await L.NativePurchases.restorePurchases();
  } catch {
    /* 아래에서 다시 물어본다 */
  }
  await refreshOwned();
}
