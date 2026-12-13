/**
 * 광고 자리 (구글 애드몹).
 * - 전면 광고: 판이 끝나고 승리 화면을 닫을 때 한 번 (간격·처음 몇 판 면제는 store.config.json)
 * - 보상형 광고: showRewarded()만 준비해 둠. 아직 부르는 화면은 없다
 * 설정에 든 ID는 구글 시험용이라 계정이 없어도 '시험 광고'가 나온다.
 * 광고를 못 불러오거나 인터넷이 없으면 조용히 넘어가서 게임은 그대로 이어진다.
 */
import { STORE } from './config';
import { platform } from './native';
import { adTags, interstitialDue, type AdClock, type AdUnits } from './rules';

type Lib = typeof import('@capacitor-community/admob');

const tags = adTags(STORE.audience);
const clock: AdClock = { lastShownAt: 0, gamesFinished: 0 };
let lib: Lib | null = null;
let ready: Promise<boolean> | null = null;
let interstitialLoaded = false;

function units(): AdUnits | null {
  const p = platform();
  const u = p === 'android' ? STORE.ads.android : p === 'ios' ? STORE.ads.ios : null;
  return u && u.appId ? u : null;
}

async function start(): Promise<boolean> {
  if (!STORE.ads.enabled || !units()) return false;
  try {
    const L = await import('@capacitor-community/admob');
    // 개인정보 동의(유럽 등): 필요하면 구글 동의 창을 띄운다. 어린이 대상이면 창 없이 비맞춤 광고만 요청한다
    let canRequest = tags.nonPersonalized;
    try {
      let consent = await L.AdMob.requestConsentInfo({ tagForUnderAgeOfConsent: tags.underAgeOfConsent });
      if (consent.isConsentFormAvailable && consent.status === L.AdmobConsentStatus.REQUIRED) consent = await L.AdMob.showConsentForm();
      canRequest = consent.canRequestAds;
    } catch {
      /* 동의 정보를 못 받으면 비맞춤 광고일 때만 계속한다 */
    }
    if (!canRequest) return false;
    await L.AdMob.initialize({
      tagForChildDirectedTreatment: tags.childDirected,
      tagForUnderAgeOfConsent: tags.underAgeOfConsent,
      maxAdContentRating: L.MaxAdContentRating[tags.maxRating],
    });
    lib = L;
    return true;
  } catch {
    return false;
  }
}

async function prepareInterstitial(): Promise<void> {
  const u = units();
  if (!lib || !u || interstitialLoaded) return;
  try {
    await lib.AdMob.prepareInterstitial({ adId: u.interstitial, isTesting: STORE.ads.testAds, npa: tags.nonPersonalized });
    interstitialLoaded = true;
  } catch {
    interstitialLoaded = false;
  }
}

/** 앱을 켤 때 한 번: 광고를 준비해 둔다 (광고 없애기를 샀으면 부르지 않는다) */
export function startAds(): void {
  ready ??= start();
  void ready.then((ok) => (ok ? prepareInterstitial() : undefined));
}

/**
 * 판이 끝났을 때 부른다. 보여 줄 차례이고 준비된 광고가 있으면 전면 광고를 띄우고, 닫히면 돌아온다.
 * 차례가 아니거나 준비가 안 됐으면 바로 돌아온다.
 */
export async function showInterstitialIfDue(noAds: boolean): Promise<void> {
  clock.gamesFinished += 1;
  if (!interstitialDue(Date.now(), clock, STORE.ads, noAds)) return;
  ready ??= start();
  if (!(await ready) || !lib) return;
  if (!interstitialLoaded) {
    void prepareInterstitial();
    return;
  }
  const L = lib;
  interstitialLoaded = false;
  await new Promise<void>((resolve) => {
    let done = false;
    const handles: Promise<{ remove: () => Promise<void> }>[] = [];
    const finish = (): void => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      handles.forEach((h) => void h.then((x) => x.remove()).catch(() => {}));
      resolve();
    };
    // 닫힘 신호가 끝내 안 오더라도 게임이 멈춰 있지 않게
    const timer = setTimeout(finish, 120_000);
    handles.push(L.AdMob.addListener(L.InterstitialAdPluginEvents.Dismissed, finish));
    handles.push(L.AdMob.addListener(L.InterstitialAdPluginEvents.FailedToShow, finish));
    L.AdMob.showInterstitial().then(() => {
      clock.lastShownAt = Date.now();
    }, finish);
  });
  void prepareInterstitial();
}

/**
 * 보상형 광고 자리: 끝까지 보면 true. (예: "광고 보고 찬스 카드 한 장 더" 같은 곳에서 부르면 된다)
 * 아직 이 함수를 부르는 화면은 없다.
 */
export async function showRewarded(): Promise<boolean> {
  const u = units();
  ready ??= start();
  if (!u || !(await ready) || !lib) return false;
  try {
    await lib.AdMob.prepareRewardVideoAd({ adId: u.rewarded, isTesting: STORE.ads.testAds, npa: tags.nonPersonalized });
    const reward = await lib.AdMob.showRewardVideoAd();
    return reward.amount > 0;
  } catch {
    return false;
  }
}
