import { describe, expect, it } from 'vitest';
import raw from './store.config.json';
import { adTags, configProblems, grantsNoAds, interstitialDue, ownedProductIds, signInAllowed, usesTestIds, type ProductConfig, type StoreConfig } from './rules';

const cfg = raw as unknown as StoreConfig;
const MIN = 60_000;
const ads = { enabled: true, minMinutesBetween: 5, freeGamesFirst: 1 };
const products: ProductConfig[] = [
  { id: 'remove_ads', kind: 'permanent', grants: 'noAds', name: '광고 없애기', note: '' },
  { id: 'coins_100', kind: 'consumable', name: '엽전 100냥', note: '' },
];

describe('스토어 설정 파일', () => {
  it('고칠 곳이 없고, 값이 정해진 묶음 안에 있다', () => {
    expect(configProblems(cfg)).toEqual([]);
    expect(['children', 'mixed', 'general']).toContain(cfg.audience);
    cfg.products.forEach((p) => expect(['permanent', 'consumable']).toContain(p.kind));
  });
  it('계정을 넣기 전에는 구글 시험용 광고 ID와 시험 광고로 돈다', () => {
    expect(usesTestIds(cfg.ads)).toBe(true);
    expect(cfg.ads.testAds).toBe(true);
  });
  it('기본값은 가장 조심스러운 쪽: 어린이 대상, 로그인 꺼짐', () => {
    expect(cfg.audience).toBe('children');
    expect(cfg.signIn.enabled).toBe(false);
  });
  it('잘못된 설정을 쉬운 말로 알려 준다', () => {
    const bad: StoreConfig = { ...cfg, ads: { ...cfg.ads, android: { ...cfg.ads.android, appId: 'abc' } }, products: [products[0], products[0]], signIn: { enabled: true } };
    const out = configProblems(bad);
    expect(out).toHaveLength(3);
    expect(out.join(' ')).toContain('광고 앱 ID');
    expect(out.join(' ')).toContain('겹쳐요');
    expect(out.join(' ')).toContain('로그인');
  });
});

describe('광고', () => {
  it('어린이가 볼 수 있으면 어린이 대상·전체 이용가·비맞춤 광고만 요청한다', () => {
    const child = { childDirected: true, underAgeOfConsent: true, nonPersonalized: true, maxRating: 'General' };
    expect(adTags('children')).toEqual(child);
    expect(adTags('mixed')).toEqual(child); // 나이를 확인하지 못했으면 어린이로 본다
    expect(adTags('mixed', true).childDirected).toBe(false);
    expect(adTags('general').childDirected).toBe(false);
  });
  it('처음 판은 광고 없이, 그다음부터는 간격을 두고 보여 준다', () => {
    const t = 1_000_000_000;
    expect(interstitialDue(t, { lastShownAt: 0, gamesFinished: 1 }, ads, false)).toBe(false);
    expect(interstitialDue(t, { lastShownAt: 0, gamesFinished: 2 }, ads, false)).toBe(true);
    expect(interstitialDue(t, { lastShownAt: t - 4 * MIN, gamesFinished: 3 }, ads, false)).toBe(false);
    expect(interstitialDue(t, { lastShownAt: t - 5 * MIN, gamesFinished: 3 }, ads, false)).toBe(true);
  });
  it('광고를 껐거나 광고 없애기를 샀으면 보여 주지 않는다', () => {
    const clock = { lastShownAt: 0, gamesFinished: 9 };
    expect(interstitialDue(0, clock, { ...ads, enabled: false }, false)).toBe(false);
    expect(interstitialDue(0, clock, ads, true)).toBe(false);
  });
});

describe('인앱결제', () => {
  it('결제가 끝난 영구 상품만 가진 것으로 친다', () => {
    const list = [
      { productIdentifier: 'remove_ads', purchaseState: '1' },
      { productIdentifier: 'coins_100', purchaseState: '1' }, // 소모품
      { productIdentifier: 'unknown', purchaseState: '1' }, // 설정에 없는 상품
    ];
    expect(ownedProductIds(list, products, 'android')).toEqual(['remove_ads']);
  });
  it('안드로이드에서 결제 대기 중인 것은 아직 주지 않는다', () => {
    expect(ownedProductIds([{ productIdentifier: 'remove_ads', purchaseState: '0' }], products, 'android')).toEqual([]);
    expect(ownedProductIds([{ productIdentifier: 'remove_ads' }], products, 'android')).toEqual([]);
  });
  it('아이폰은 결제 상태 값이 없어도 가진 것으로 친다', () => {
    expect(ownedProductIds([{ productIdentifier: 'remove_ads' }], products, 'ios')).toEqual(['remove_ads']);
  });
  it('광고 없애기를 가졌는지 안다', () => {
    expect(grantsNoAds(['remove_ads'], products)).toBe(true);
    expect(grantsNoAds(['coins_100'], products)).toBe(false);
    expect(grantsNoAds([], products)).toBe(false);
  });
});

describe('구글 로그인', () => {
  it('설정에서 꺼 두면 어떤 대상에도 보이지 않는다', () => {
    expect(signInAllowed({ audience: 'general', signIn: { enabled: false } })).toBe(false);
  });
  it('어린이만 대상이면 켜도 보이지 않는다', () => {
    expect(signInAllowed({ audience: 'children', signIn: { enabled: true } }, true)).toBe(false);
  });
  it('어린이와 그 위 연령이 함께면 어른으로 확인된 사람에게만 보인다', () => {
    expect(signInAllowed({ audience: 'mixed', signIn: { enabled: true } })).toBe(false);
    expect(signInAllowed({ audience: 'mixed', signIn: { enabled: true } }, true)).toBe(true);
  });
  it('만 13세 이상만 대상이면 보인다', () => {
    expect(signInAllowed({ audience: 'general', signIn: { enabled: true } })).toBe(true);
  });
});
