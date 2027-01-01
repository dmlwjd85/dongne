/* 전면 광고와 "한 판 더" 안내. 혼자 하기·시티투어 결과 화면 뒤에서만 전면 광고를 띄우고,
 * 하루 무료 판을 다 쓰면 새 판을 시작할 때 고를 수 있는 안내를 보여 준다. 광고는 강제하지 않는다.
 * 광고 브리지(DongneAds)는 addEventListener('message')로만 받아 기존 보상형 광고의 onmessage 를 덮어쓰지 않는다. */
import { adsRemoved, openStore, playBuild } from './play-store';
import { adsSupported, watchRewardedAd } from './rewarded-ads';
import { bichumLinked, checkGate, classModeOn, makeGate, setClassMode } from './class-mode';
import { countInterstitialGame, gateNeeded, grantExtra, loadFreq, noteBreakShown, noteFinished, saveFreq } from './ad-frequency';

export type PlayContext = {
  room: boolean; // 온라인 방(교실 TV 방 포함)
  solo: boolean; // 혼자 하기(사람 1명) 또는 시티투어
  practice?: boolean; // 튜토리얼·검수용 씨앗 판·홍보 화면
};

type AdsReply = { status?: string; ready?: boolean };
type Port = {
  postMessage: (message: string) => void;
  addEventListener?: (type: 'message', listener: (event: MessageEvent<string>) => void) => void;
};

const bridge = (): Port | undefined => {
  try {
    if (typeof window === 'undefined') return undefined;
    return (window as Window & { DongneAds?: Port }).DongneAds;
  } catch {
    return undefined;
  }
};

let interstitialReady = false;
let listening = false;
let waiting: ((shown: boolean) => void) | null = null;
let breakShowing = false;
let pendingBreak: ReturnType<typeof setTimeout> | null = null;
let interstitialDue = false; // 방금 끝난 판 뒤에 전면 광고가 나올 차례인지(평점 요청을 미루는 데 쓴다)

/** 이 판이 광고를 끌 상황인지 (구매 기록은 매번 새로 읽는다) */
export function adsBlocked(ctx: PlayContext): boolean {
  if (!playBuild || !adsSupported()) return true;
  if (adsRemoved()) return true;
  if (ctx.room || !ctx.solo || ctx.practice) return true;
  if (classModeOn() || bichumLinked()) return true;
  return false;
}

function listen() {
  const port = bridge();
  if (!port || listening || typeof port.addEventListener !== 'function') return;
  listening = true;
  port.addEventListener('message', (event) => {
    let reply: AdsReply;
    try {
      reply = JSON.parse(event.data) as AdsReply;
    } catch {
      return;
    }
    const status = reply?.status ?? '';
    if (!status.startsWith('interstitial-')) return;
    if (status === 'interstitial-ready') interstitialReady = true;
    else if (status === 'interstitial-loading') interstitialReady = false;
    else if (status === 'interstitial-unavailable') interstitialReady = false;
    if (waiting && ['interstitial-closed', 'interstitial-unavailable', 'interstitial-error', 'interstitial-removed'].includes(status)) {
      const done = waiting;
      waiting = null;
      done(status === 'interstitial-closed');
    }
  });
}

function post(op: string) {
  try {
    bridge()?.postMessage(JSON.stringify({ op }));
  } catch {
    /* 브리지가 없으면 광고 없이 지나간다 */
  }
}

/** 전면 광고를 미리 불러 둔다 */
export function preloadInterstitial() {
  if (!playBuild || !adsSupported() || adsRemoved()) return;
  listen();
  post('interstitial-preload');
}

function showInterstitial(): Promise<boolean> {
  const port = bridge();
  if (!port || !interstitialReady) return Promise.resolve(false);
  listen();
  return new Promise((resolve) => {
    let settled = false;
    const finish = (shown: boolean) => {
      if (settled) return;
      settled = true;
      breakShowing = false;
      resolve(shown);
    };
    waiting = finish;
    breakShowing = true;
    interstitialReady = false;
    post('interstitial-show');
    setTimeout(() => {
      if (waiting === finish) waiting = null;
      finish(false);
    }, 120000);
  });
}

function cancelPendingBreak() {
  if (pendingBreak) clearTimeout(pendingBreak);
  pendingBreak = null;
}

/** 처음 화면으로 나가면 예약된 전면 광고를 취소한다 */
/** 방금 끝난 혼자 하기·시티투어 판 뒤에 전면 광고가 나올 차례인지 */
export function interstitialDueAfterFinish(): boolean {
  return interstitialDue;
}

/** 새 판이 시작되면 지난 판의 전면 광고 차례 표시를 지운다 */
export function clearInterstitialDue(): void {
  interstitialDue = false;
}


export function cancelBreakIfLeftResult() {
  cancelPendingBreak();
}

/** 혼자 하기·시티투어 결과 화면이 뜬 뒤 부른다 */
export function onSoloFinished(ctx: PlayContext, now = Date.now()) {
  if (adsBlocked(ctx)) { interstitialDue = false; return; }
  const state = noteFinished(loadFreq(now), now);
  saveFreq(state);
  cancelPendingBreak();
  interstitialDue = countInterstitialGame();
  if (!interstitialDue) {
    preloadInterstitial();
    return;
  }
  cancelPendingBreak();
  // 결과 화면을 먼저 보여 준 뒤 띄운다
  pendingBreak = setTimeout(() => {
    pendingBreak = null;
    const win = document.getElementById('win');
    if (adsBlocked(ctx) || breakShowing || !win || win.hidden || document.querySelector('dialog[open]')) return;
    void showInterstitial().then((shown) => {
      if (shown) saveFreq(noteBreakShown(loadFreq(), Date.now()));
      preloadInterstitial();
    });
  }, 1500);
}

function dialog(html: string): HTMLDialogElement {
  const d = document.createElement('dialog');
  d.className = 'play-shop ad-gate';
  d.innerHTML = html;
  document.body.append(d);
  d.showModal();
  return d;
}

/** 새 판을 시작해도 되는지 묻는다. true 면 시작, false 면 시작하지 않는다 */
export function askGate(): Promise<boolean> {
  if (typeof document === 'undefined') return Promise.resolve(true);
  return new Promise((resolve) => {
    const d = dialog(
      '<h2>오늘 무료 3판을 다 했어요</h2><p>광고를 보면 한 판 더 할 수 있어요. 광고는 보지 않아도 돼요.</p>' +
        '<button class="primary" data-gate="ad">광고 보고 한 판 더</button>' +
        '<button data-gate="stop">오늘은 그만하기</button> ' +
        '<button data-gate="buy">광고 제거 구매</button><p role="status" data-gate-note></p>',
    );
    let done = false;
    const close = (ok: boolean) => {
      if (done) return;
      done = true;
      d.close();
      d.remove();
      resolve(ok);
    };
    d.addEventListener('cancel', (e) => {
      e.preventDefault();
      close(false);
    });
    d.querySelector('[data-gate="stop"]')!.addEventListener('click', () => close(false));
    d.querySelector('[data-gate="buy"]')!.addEventListener('click', () => {
      close(false);
      openStore();
    });
    d.querySelector('[data-gate="ad"]')!.addEventListener('click', async () => {
      const note = d.querySelector('[data-gate-note]')!;
      note.textContent = '광고를 불러오고 있어요…';
      const ok = await watchRewardedAd();
      if (done) return;
      if (ok) {
        saveFreq(grantExtra(loadFreq(), Date.now()));
        close(true);
      } else note.textContent = '광고를 열지 못했어요. 잠시 뒤 다시 누르거나 오늘은 그만해도 돼요.';
    });
  });
}

/** 새 판 시작 전에 부른다. 시작할 수 있으면 true */
export async function beforeNewGame(ctx: PlayContext, now = Date.now()): Promise<boolean> {
  cancelPendingBreak();
  if (adsBlocked(ctx)) return true;
  if (!gateNeeded(loadFreq(now), now)) return true;
  return askGate();
}

/** 보호자 확인: 곱셈 문제를 맞히면 true */
function askGuardian(): Promise<boolean> {
  return new Promise((resolve) => {
    const gate = makeGate();
    const d = dialog(
      `<h2>보호자 확인</h2><p>수업 모드는 어른이 켜고 끄는 기능이에요. 아래 곱셈의 답을 적어 주세요.</p><p><b>${gate.question}</b></p>` +
        '<input data-guardian-answer inputmode="numeric" autocomplete="off" aria-label="곱셈 답" style="font-size:20px;width:6em;text-align:center">' +
        '<p role="status" data-guardian-note></p><button class="primary" data-guardian="ok">확인</button> <button data-guardian="cancel">취소</button>',
    );
    const input = d.querySelector<HTMLInputElement>('[data-guardian-answer]')!;
    const close = (ok: boolean) => {
      d.close();
      d.remove();
      resolve(ok);
    };
    d.addEventListener('cancel', (e) => {
      e.preventDefault();
      close(false);
    });
    d.querySelector('[data-guardian="cancel"]')!.addEventListener('click', () => close(false));
    d.querySelector('[data-guardian="ok"]')!.addEventListener('click', () => {
      if (checkGate(gate, input.value)) close(true);
      else d.querySelector('[data-guardian-note]')!.textContent = '답이 맞지 않아요. 다시 적어 주세요.';
    });
    input.focus();
  });
}

export function classModeLabel(): string {
  return classModeOn() ? '수업 모드 켜짐 · 오늘 광고 없음' : '수업 모드 · 오늘 하루 광고 끄기';
}

/** 수업 모드 단추: 보호자 확인 뒤 켜거나 끈다. 바뀌었으면 true */
export async function toggleClassMode(): Promise<boolean> {
  if (typeof document === 'undefined') return false;
  if (!(await askGuardian())) return false;
  setClassMode(!classModeOn());
  document.dispatchEvent(new Event('ads-changed'));
  return true;
}

if (playBuild && typeof document !== 'undefined') {
  // 앱을 켜면 전면 광고를 미리 불러 둔다
  setTimeout(preloadInterstitial, 3000);
}
