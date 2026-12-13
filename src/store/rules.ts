/**
 * 스토어 앱의 판단 규칙 (화면·기기와 상관없는 계산만).
 * 광고를 언제 보여 줄지, 어떤 구매가 유효한지, 로그인을 켜도 되는지를 여기서 정한다.
 * 구글 플레이 가족 정책(어린이 대상 앱)에 맞춘 기본값은 docs/스토어-출시.md 참고.
 */

/** 대상 연령: children(어린이만) · mixed(어린이와 그 위 연령 함께) · general(만 13세 이상만) */
export type Audience = 'children' | 'mixed' | 'general';

export interface AdUnits {
  /** 애드몹 앱 ID (ca-app-pub-…~…). 비어 있으면 그 기기에서는 광고를 끈다 */
  appId: string;
  /** 전면 광고 단위 ID */
  interstitial: string;
  /** 보상형 광고 단위 ID */
  rewarded: string;
}

export interface AdsConfig {
  enabled: boolean;
  /** true면 구글 시험 광고만 나온다. 실제 광고 ID를 넣은 뒤 출시 빌드에서만 false로 바꾼다 */
  testAds: boolean;
  /** 전면 광고 사이 최소 간격(분) */
  minMinutesBetween: number;
  /** 앱을 켜고 처음 몇 판은 광고 없이 */
  freeGamesFirst: number;
  android: AdUnits;
  ios: AdUnits;
}

export interface ProductConfig {
  /** 플레이 콘솔(나중에 앱스토어 커넥트)에 등록한 상품 ID와 똑같이 */
  id: string;
  /** permanent: 한 번 사면 계속(광고 없애기 등) · consumable: 쓰면 없어지는 것(다시 살 수 있음) */
  kind: 'permanent' | 'consumable';
  /** 사면 생기는 효과. noAds = 전면 광고를 끈다 */
  grants?: 'noAds';
  /** 상점에 보이는 이름과 설명 (값은 스토어에서 받아 온다) */
  name: string;
  note: string;
}

export interface StoreConfig {
  audience: Audience;
  ads: AdsConfig;
  products: ProductConfig[];
  signIn: { enabled: boolean };
}

export interface AdTags {
  /** 어린이 대상 콘텐츠로 표시 */
  childDirected: boolean;
  /** 동의 연령 미만으로 표시 (동의 창을 띄우지 않는다) */
  underAgeOfConsent: boolean;
  /** 맞춤 광고가 아닌 광고만 */
  nonPersonalized: boolean;
  /** 광고 내용 등급 상한 */
  maxRating: 'General' | 'ParentalGuidance';
}

/**
 * 대상 연령에 맞는 광고 요청 표시.
 * 어린이가 볼 수 있으면(children, 그리고 나이를 확인하는 화면이 아직 없는 mixed) 모든 요청을
 * 어린이 대상·전체 이용가·비맞춤 광고로 보낸다.
 */
export function adTags(audience: Audience, confirmedAdult = false): AdTags {
  const child = audience === 'children' || (audience === 'mixed' && !confirmedAdult);
  return child
    ? { childDirected: true, underAgeOfConsent: true, nonPersonalized: true, maxRating: 'General' }
    : { childDirected: false, underAgeOfConsent: false, nonPersonalized: false, maxRating: 'ParentalGuidance' };
}

export interface AdClock {
  /** 마지막으로 전면 광고를 보여 준 때 (ms, 없으면 0) */
  lastShownAt: number;
  /** 앱을 켠 뒤 끝난 판 수 (지금 끝난 판 포함) */
  gamesFinished: number;
}

/** 판이 끝났을 때 전면 광고를 보여 줄 차례인지 */
export function interstitialDue(now: number, clock: AdClock, ads: Pick<AdsConfig, 'enabled' | 'minMinutesBetween' | 'freeGamesFirst'>, noAds: boolean): boolean {
  if (!ads.enabled || noAds) return false;
  if (clock.gamesFinished <= ads.freeGamesFirst) return false;
  if (clock.lastShownAt && now - clock.lastShownAt < ads.minMinutesBetween * 60_000) return false;
  return true;
}

export interface PurchaseLike {
  productIdentifier: string;
  /** 안드로이드: '1'이면 결제 완료, '0'이면 결제 대기. 아이폰은 값이 없다 */
  purchaseState?: string;
}

/** 스토어가 알려 준 구매 목록에서, 지금 가진 것으로 쳐도 되는 상품 ID만 고른다 (결제 대기·모르는 상품·소모품은 뺀다) */
export function ownedProductIds(purchases: PurchaseLike[], products: ProductConfig[], platform: string): string[] {
  const keep = new Set(products.filter((p) => p.kind === 'permanent').map((p) => p.id));
  const out = new Set<string>();
  for (const t of purchases) {
    if (!keep.has(t.productIdentifier)) continue;
    if (platform === 'android' && t.purchaseState !== '1') continue;
    out.add(t.productIdentifier);
  }
  return [...out];
}

/** 가진 상품 가운데 광고를 없애는 것이 있는지 */
export function grantsNoAds(owned: Iterable<string>, products: ProductConfig[]): boolean {
  const ids = new Set(owned);
  return products.some((p) => p.grants === 'noAds' && ids.has(p.id));
}

/**
 * 구글 로그인을 보여 줘도 되는지.
 * 구글 플레이 가족 정책: 어린이만 대상인 앱에는 구글 계정 로그인을 넣을 수 없고,
 * 어린이와 그 위 연령이 함께 쓰는 앱은 나이를 확인하는 화면을 지나 어른으로 확인된 사람에게만 보여 줄 수 있다.
 */
export function signInAllowed(cfg: Pick<StoreConfig, 'audience' | 'signIn'>, confirmedAdult = false): boolean {
  if (!cfg.signIn.enabled) return false;
  if (cfg.audience === 'children') return false;
  if (cfg.audience === 'mixed') return confirmedAdult;
  return true;
}

/** 설정에서 출시 전에 고쳐야 할 것을 찾아 쉬운 말로 돌려준다 (빈 배열이면 문제없음) */
export function configProblems(cfg: StoreConfig): string[] {
  const out: string[] = [];
  const idOk = (v: string, sep: string) => new RegExp(`^ca-app-pub-\\d{16}${sep}\\d{10}$`).test(v);
  if (cfg.ads.enabled) {
    const a = cfg.ads.android;
    if (!idOk(a.appId, '~')) out.push('안드로이드 광고 앱 ID 모양이 맞지 않아요.');
    if (!idOk(a.interstitial, '/')) out.push('안드로이드 전면 광고 ID 모양이 맞지 않아요.');
    if (!idOk(a.rewarded, '/')) out.push('안드로이드 보상형 광고 ID 모양이 맞지 않아요.');
    if (cfg.ads.minMinutesBetween < 1) out.push('전면 광고 간격은 1분 이상이어야 해요.');
  }
  const ids = cfg.products.map((p) => p.id);
  if (new Set(ids).size !== ids.length) out.push('상품 ID가 겹쳐요.');
  if (ids.some((id) => !/^[a-z0-9][a-z0-9_.]*$/.test(id))) out.push('상품 ID는 영어 소문자·숫자·밑줄·마침표만 쓸 수 있어요.');
  if (cfg.signIn.enabled && cfg.audience === 'children') out.push('어린이만 대상인 앱에는 구글 로그인을 켤 수 없어요.');
  return out;
}

/** 구글이 누구나 쓰라고 공개한 시험용 광고 계정 번호. 이 번호가 남아 있으면 아직 실제 광고 계정을 넣지 않은 것 */
export const GOOGLE_TEST_PUBLISHER = 'ca-app-pub-3940256099942544';
export function usesTestIds(ads: AdsConfig): boolean {
  return [ads.android.appId, ads.android.interstitial, ads.android.rewarded].some((v) => v.startsWith(GOOGLE_TEST_PUBLISHER));
}
