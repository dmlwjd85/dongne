/**
 * 스토어 앱(구글 플레이, 나중에 앱스토어)에서만 켜지는 것들을 한곳에서 시작한다.
 * 브라우저(깃허브 페이지)에서는 아무 일도 하지 않는다.
 *  - 상점 단추와 인앱결제 (purchases.ts, shop.ts)
 *  - 광고 (ads.ts): 판이 끝나고 승리 화면을 닫을 때 전면 광고 한 번
 *  - 로그인 자리 (account.ts): 지금은 꺼져 있음
 *  - 안드로이드 뒤로 가기 단추
 */
import { STORE } from './config';
import { showInterstitialIfDue, startAds } from './ads';
import { isNativeApp } from './native';
import { hasNoAds, refreshOwned } from './purchases';
import { configProblems, usesTestIds } from './rules';
import { mountShop } from './shop';

declare global {
  interface Window {
    /** 판 화면(app.js)이 승리 화면을 닫을 때 부른다. go는 다음 할 일(새 게임·처음 화면) */
    __dnAfterGame?: (go: () => void) => void;
  }
}

/** 안드로이드 뒤로 가기: 상점 창이 열려 있으면 닫고, 홈 화면이면 앱을 내리고, 판 중에는 두 번 눌러야 처음 화면으로 간다 */
async function backButton(): Promise<void> {
  const { App } = await import('@capacitor/app');
  let armedAt = 0;
  await App.addListener('backButton', () => {
    const shop = document.querySelector<HTMLDialogElement>('#shop[open]');
    if (shop) return shop.close();
    const home = document.getElementById('home');
    if (home && !home.hidden) return void App.minimizeApp();
    if (Date.now() - armedAt < 2500) {
      armedAt = 0;
      document.getElementById('backTip')?.remove();
      document.getElementById('homeBtn')?.click();
      return;
    }
    armedAt = Date.now();
    document.getElementById('backTip')?.remove();
    const tip = document.createElement('div');
    tip.id = 'backTip';
    tip.setAttribute('role', 'status');
    tip.textContent = '한 번 더 누르면 처음 화면으로 가요';
    document.body.append(tip);
    setTimeout(() => tip.remove(), 2500);
  });
}

export async function startStore(): Promise<void> {
  if (!isNativeApp()) return;
  document.documentElement.classList.add('native-app');
  const problems = configProblems(STORE);
  if (problems.length) console.warn('[스토어 설정]', problems.join(' '));
  if (STORE.ads.enabled && usesTestIds(STORE.ads)) console.info('[스토어 설정] 광고가 구글 시험용 ID로 돌고 있어요. 출시 전에 실제 ID로 바꿔 주세요.');
  mountShop();
  void backButton().catch(() => {});
  // 판이 끝나고 승리 화면을 닫을 때: 차례가 되면 전면 광고를 보여 주고, 닫히면(또는 안 나오면 바로) 다음으로 넘어간다
  window.__dnAfterGame = (go) => {
    void showInterstitialIfDue(hasNoAds()).then(go, go);
  };
  await refreshOwned();
  if (!hasNoAds()) startAds();
}
