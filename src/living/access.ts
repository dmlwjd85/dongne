/** 광고 제거 구매와 예전 지역팩 구매 호환. 도시 개방 규칙은 points.ts 에 있다. */

export const CITY_PACK_PRODUCTS = [
  'city_chungnam',
  'city_pyeongtaek',
  'city_suncheon',
  'city_seosan',
  'city_daejeon',
  'city_seoul',
] as const;

export const REMOVE_ADS_PRODUCT = 'dongne_remove_ads';

/** 예전에 지역팩을 산 계정에는 그 도시를 포인트 없이 열어 준다 */
export function citiesFromOwned(owned: Iterable<string>): string[] {
  const set = owned instanceof Set ? owned : new Set(owned);
  return CITY_PACK_PRODUCTS.filter((id) => set.has(id)).map((id) => id.slice('city_'.length));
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
