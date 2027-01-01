/* 인앱 평점 요청. 혼자 하기·시티투어·온라인 방을 끝까지 마친 판을 세고,
 * 결과 화면이 닫힌 뒤(처음 화면으로 돌아왔을 때) 조건이 맞으면 Google Play 인앱 리뷰 창을 한 번 요청한다.
 * 새 판을 바로 시작해 게임 중이거나, 결과 화면이 아직 열려 있거나, 이번 판 뒤에 전면 광고가 나올 차례면 요청하지 않는다.
 * 수업 모드에서는 요청하지 않는다. 미리 묻는 질문이나 보상은 없고, 브리지가 없거나 실패하면 조용히 넘어간다.
 * 네이티브 브리지(DongneReview)는 광고 브리지(DongneAds)와 같은 WebView 메시지 방식이다. */
import { playBuild } from './play-store';
import { classModeOn } from './class-mode';
import { interstitialDueAfterFinish } from './ad-breaks';
import { loadReview, noteReviewGame, noteReviewRequested, reviewReady, saveReview } from './review-prompt';

type Port = { postMessage: (message: string) => void };

const bridge = (): Port | undefined => {
  try {
    if (typeof window === 'undefined') return undefined;
    return (window as Window & { DongneReview?: Port }).DongneReview;
  } catch {
    return undefined;
  }
};

/** 안드로이드 Play 앱이고 리뷰 브리지가 있을 때만 */
export function reviewSupported(): boolean {
  return playBuild && !!bridge();
}

let watching = false;
let wasResultOpen = false;

const el = (id: string): HTMLElement | null => {
  try {
    return typeof document === 'undefined' ? null : document.getElementById(id);
  } catch {
    return null;
  }
};

const resultOpen = () => {
  const win = el('win');
  return !!win && !win.hidden;
};

/** 처음 화면에 있을 때만 '게임 중이 아님'으로 본다 */
const onHome = () => {
  const home = el('home');
  return !!home && !home.hidden;
};

function watch() {
  if (watching || typeof MutationObserver === 'undefined' || typeof document === 'undefined') return;
  const win = el('win');
  const home = el('home');
  if (!win || !home) return;
  watching = true;
  wasResultOpen = resultOpen();
  const observer = new MutationObserver(() => {
    try {
      const open = resultOpen();
      const closed = wasResultOpen && !open;
      wasResultOpen = open;
      if (closed || (!open && onHome())) maybeRequestReview();
    } catch {
      /* 평점 요청 때문에 게임이 멈추지 않게 한다 */
    }
  });
  observer.observe(win, { attributes: true, attributeFilter: ['hidden'] });
  observer.observe(home, { attributes: true, attributeFilter: ['hidden'] });
}

/** 끝까지 마친 판 하나를 기록한다. 결과 화면이 뜬 뒤 부른다 */
export function noteReviewFinished(now = Date.now()): void {
  try {
    if (!reviewSupported()) return;
    let adTurn = false;
    try {
      adTurn = interstitialDueAfterFinish();
    } catch {
      adTurn = false;
    }
    saveReview(noteReviewGame(loadReview(), adTurn, now));
    watch();
  } catch {
    /* 저장하지 못해도 게임은 계속한다 */
  }
}

/** 결과 화면이 닫힌 뒤 조건이 맞으면 한 번 요청한다 */
export function maybeRequestReview(now = Date.now()): boolean {
  try {
    if (!reviewSupported()) return false;
    if (resultOpen() || !onHome()) return false; // 결과 화면이 열려 있거나 게임 중
    if (classModeOn(now)) return false;
    if (typeof document !== 'undefined' && document.querySelector('dialog[open]')) return false;
    const state = loadReview();
    if (!reviewReady(state, now)) return false;
    const port = bridge();
    if (!port) return false;
    // 창이 실제로 뜨는지는 알 수 없으므로 보내기 전에 요청한 것으로 기록한다
    saveReview(noteReviewRequested(state, now));
    port.postMessage(JSON.stringify({ op: 'review-request' }));
    return true;
  } catch {
    return false;
  }
}
