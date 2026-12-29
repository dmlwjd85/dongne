/* 선택형 보상형 광고. 웹에는 SDK가 없어도 실패 없이 지나간다.
 * 보상은 숨은 이야기·응원 문구뿐이고, 돈·주사위·승패는 바꾸지 않는다. */
import {adsRemoved, playBuild} from './play-store';
import {PACKS} from '../packs';
import {optionalAdsOff} from './class-mode';
import {packId, packUi} from './packsel';

type AdsReply = {status: string; ready?: boolean};
type Port = {postMessage: (message: string) => void; onmessage: (event: MessageEvent<string>) => void};

const bridge = (): Port | undefined => {
  try {
    if (typeof window === 'undefined') return undefined;
    return (window as Window & {DongneAds?: Port}).DongneAds;
  } catch {
    return undefined;
  }
};

export function adsSupported(): boolean {
  return playBuild && !!bridge();
}

export function adsOffered(): boolean {
  return adsSupported() && !adsRemoved() && !optionalAdsOff();
}

let pending: ((ok: boolean) => void) | null = null;
let listening = false;

function listen() {
  const port = bridge();
  if (!port || listening) return;
  listening = true;
  port.onmessage = (event) => {
    let reply: AdsReply;
    try {
      reply = JSON.parse(event.data) as AdsReply;
    } catch {
      pending?.(false);
      pending = null;
      return;
    }
    if (!pending) return;
    if (reply.status === 'rewarded') {
      pending(true);
      pending = null;
    } else if (['dismissed', 'unavailable', 'error', 'removed', 'busy'].includes(reply.status)) {
      pending(false);
      pending = null;
    }
  };
}

export function watchRewardedAd(): Promise<boolean> {
  if (!adsOffered()) return Promise.resolve(false);
  const port = bridge();
  if (!port) return Promise.resolve(false);
  listen();
  if (pending) return Promise.resolve(false);
  return new Promise((resolve) => {
    pending = resolve;
    try {
      port.postMessage(JSON.stringify({op: 'show'}));
    } catch {
      pending = null;
      resolve(false);
    }
    if (typeof window !== 'undefined') {
      window.setTimeout(() => {
        if (pending === resolve) {
          pending = null;
          resolve(false);
        }
      }, 120000);
    }
  });
}

export function bonusStory(): string {
  const pack = PACKS[packId];
  const spots = pack.tiles.filter((tile) => tile.kind === 'spot' && tile.intro);
  const pick = spots[Math.floor(Math.random() * spots.length)] ?? pack.tiles.find((tile) => tile.intro);
  if (pick?.intro) return `${pick.name}: ${pick.intro}`;
  return `${packUi.region}의 골목과 명소를 천천히 둘러보면 우리 고장이 더 잘 보여요.`;
}

export function cheerLine(): string {
  return `${packUi.region} 여행을 응원해 주셔서 고마워요. 승부는 그대로 주사위와 판단으로 이어가요.`;
}

let note: HTMLDialogElement | undefined;
export function showAdNote(title: string, body: string) {
  if (typeof document === 'undefined') return;
  if (!note) {
    note = document.createElement('dialog');
    note.className = 'play-shop';
    note.innerHTML = '<h2></h2><p></p><button class="primary">확인</button>';
    note.querySelector('button')!.addEventListener('click', () => note!.close());
    document.body.append(note);
  }
  note.querySelector('h2')!.textContent = title;
  note.querySelector('p')!.textContent = body;
  if (!note.open) note.showModal();
}

export async function offerBonusStory(): Promise<boolean> {
  const ok = await watchRewardedAd();
  if (ok) showAdNote('숨은 이야기', bonusStory());
  else if (adsOffered()) showAdNote('광고를 열지 못했어요', '잠시 뒤 다시 보거나, 그냥 여행을 이어 가면 돼요.');
  return ok;
}

export async function offerCheer(): Promise<boolean> {
  const ok = await watchRewardedAd();
  if (ok) showAdNote('고마워요', cheerLine());
  else if (adsOffered()) showAdNote('광고를 열지 못했어요', '응원하지 않아도 게임은 그대로 할 수 있어요.');
  return ok;
}
