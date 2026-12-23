/** 전국 고장 개방과 광고 제거 구매 호환. 저장 키는 건드리지 않는다. */

export const CITY_PACK_PRODUCTS = [
  'city_chungnam',
  'city_pyeongtaek',
  'city_suncheon',
  'city_seosan',
  'city_daejeon',
  'city_seoul',
] as const;

export const REMOVE_ADS_PRODUCT = 'dongne_remove_ads';

/** 앱이든 웹이든 일곱 고장을 모두 직접 플레이하고 방을 만들 수 있다. */
export function regionUnlocked(): boolean {
  return true;
}

export function ownsLegacyCityPack(owned: Iterable<string>): boolean {
  const set = owned instanceof Set ? owned : new Set(owned);
  return CITY_PACK_PRODUCTS.some((id) => set.has(id));
}

/** 광고 제거 상품이거나, 예전 지역팩을 하나라도 가지고 있으면 광고를 끈다. */
export function adsRemovedFromOwned(owned: Iterable<string>): boolean {
  const set = owned instanceof Set ? owned : new Set(owned);
  return set.has(REMOVE_ADS_PRODUCT) || ownsLegacyCityPack(set);
}
