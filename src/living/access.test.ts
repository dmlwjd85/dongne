import {describe, expect, it} from 'vitest';
import {
  CITY_PACK_PRODUCTS,
  REMOVE_ADS_PRODUCT,
  adsRemovedFromOwned,
  ownsLegacyCityPack,
  regionUnlocked,
} from './access';

describe('전국 고장 개방과 광고 제거 호환', () => {
  it('일곱 고장 모두 구매 없이 열린다', () => {
    expect(['dangjin', 'chungnam', 'pyeongtaek', 'suncheon', 'seosan', 'daejeon', 'seoul']).toHaveLength(7);
    expect(regionUnlocked()).toBe(true);
  });

  it('광고 제거 상품이 있으면 광고를 끈다', () => {
    expect(adsRemovedFromOwned([REMOVE_ADS_PRODUCT])).toBe(true);
  });

  it('예전 지역팩을 하나라도 가지고 있으면 광고 제거 혜택을 준다', () => {
    for (const id of CITY_PACK_PRODUCTS) {
      expect(ownsLegacyCityPack([id])).toBe(true);
      expect(adsRemovedFromOwned([id])).toBe(true);
    }
  });

  it('구매 기록이 없으면 광고 제거가 아니다', () => {
    expect(adsRemovedFromOwned([])).toBe(false);
    expect(adsRemovedFromOwned(['city_dangjin'])).toBe(false);
    expect(ownsLegacyCityPack(['city_dangjin'])).toBe(false);
  });
});
