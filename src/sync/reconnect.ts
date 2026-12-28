import { claimFor, validClaim, badgeOwner, moveSeat, rememberKey, type Ticket } from './ticket';
import { saveSession } from './room-session';
import { getNet, wantsLocal, type Net } from './net';
import { GuestRoom, HostRoom, ROOT, isRoomCode, type Room, type RoomPublic } from './room';
import type { GameState } from '../engine/types';

// A room number is only a hint. Firebase's authenticated seat and the original
// game must still match before a single heartbeat or move is sent.
interface Hint { code: string; at: number; pack: string }
function hintStore() {
  const scope = window.dongneRoomScope;
  if ('bichumReady' in window && !scope) return null;
  const store = wantsLocal() ? sessionStorage : window.dongneRoomStorage ?? localStorage;
  return { store, key: 'dongne-reconnect-' + (scope ?? 'device') };
}

export function interruptedRoom(): Hint | null {
  try {
    const target = hintStore();
    if (!target) return null;
    const v = JSON.parse(target.store.getItem(target.key) || 'null');
    if (typeof v?.code === 'string' && isRoomCode(v.code) && typeof v.pack === 'string'
        && Number.isFinite(v.at) && Date.now() - v.at < 3 * 3600_000) return v;
  } catch { /* Private browsing. */ }
  return null;
}
export function forgetRoom(code: string) {
  try {
    const target = hintStore();
    if (target && interruptedRoom()?.code === code) {
      target.store.removeItem(target.key);
      void saveSession(null);
    }
  } catch { /* No local storage. */ }
}

const delay = (ms: number) => new Promise(resolve => setTimeout(resolve,ms));

function member(pub: RoomPublic, uid: string) {
  return pub.displayUid === uid || pub.seats.some(s => !s.bot && s.uid === uid);
}

// A parked board is immutable and still owned by the disconnected device.
// Use the existing create-if-unowned Firebase rule to converge on ONE
// successor even if the whole class reconnects at the same time.
async function successor(net: Net, code: string, pub: RoomPublic, ticket?: Ticket) {
  const stamp = pub.pause!.until;
  const id = code + '/' + stamp;
  for (let i=0; i<24; i++) {
    const next = String(1000 + ((stamp + Number(code) + 137*i) % 9000));
    if (next === code) continue;
    const path = ROOT + '/' + next;
    let owner = await net.get(path + '/hostUid');
    if (!owner) {
      try {
        await net.set(path + '/hostUid', net.uid);
        owner = net.uid;
      } catch { owner = await net.get(path + '/hostUid'); }
      if (owner === net.uid) {
        const claim = ticket && await claimFor(ticket,next,net.uid);
        const copy: RoomPublic = { ...pub, parked:false, origin:{id,uid:net.uid,...(claim ? {claim} : {})} };
        if (claim) moveSeat(copy,badgeOwner(pub,claim.badge)!,net.uid);
        await net.set(path + '/public',copy);
        return next;
      }
    }
    if (!owner) throw Error('방을 준비하고 있어요. 잠시 후 다시 눌러 주세요.');
    let board = await net.get(path + '/public') as RoomPublic | null;
    for (let n=0; !board && n<12; n++) {
      await delay(250);
      board = await net.get(path + '/public') as RoomPublic | null;
    }
    const origin = board?.origin;
    if (!origin || origin.id !== id) continue;
    if (member(pub,origin.uid) || (origin.claim && await validClaim(pub,origin.claim,next,origin.uid))) return next;
  }
  throw Error('방 연결이 지연되고 있어요. 잠시 후 다시 눌러 주세요.');
}

async function reclaim(net: Net, code: string, ticket: Ticket) {
  const path = ROOT + '/' + code;
  const key = path + '/joinRequests/' + net.uid;
  const claim = await claimFor(ticket,code,net.uid);
  await net.set(key,{ name:'이어서 하기', at:Date.now(), claim });
  try {
    return await new Promise<RoomPublic>((resolve,reject) => {
      let stop = () => {};
      const timer = setTimeout(() => {
        stop();
        reject(Error('기존 방에 연결 중이에요. 이전 기기에서 창을 닫고 다시 눌러 주세요.'));
      },10000);
      stop = net.on(path + '/public', raw => {
        const v = raw as RoomPublic;
        if (v && (v.parked || v.status !== 'play' || member(v,net.uid))) {
          clearTimeout(timer);
          stop();
          resolve(v);
        }
      });
    });
  } finally { await net.remove(key).catch(() => {}); }
}

export async function resumeRoom(net: Net, code: string, ticket?: Ticket): Promise<Room | null> {
  if (ticket && (ticket.code !== code || !Number.isSafeInteger(ticket.stamp))) return null;
  const seen = new Set<string>();
  while (isRoomCode(code) && !seen.has(code) && seen.size < 24) {
    seen.add(code);
    const path = ROOT + '/' + code;
    const pub = await net.get(path + '/public') as RoomPublic | null;
    if (!pub || pub.status !== 'play' || !pub.view || (JSON.parse(pub.view) as GameState).winner) return null;
    const now = Date.now() + (net.serverOffset?.() ?? 0);
    if (ticket) {
      if (ticket.stamp <= now || !await validClaim(pub,await claimFor(ticket,code,net.uid),code,net.uid)) return null;
      rememberKey(ticket);
    } else if (!member(pub,net.uid)) return null;
    if (pub.parked && pub.pause) {
      if (pub.pause.until <= now) return null;
      code = await successor(net,code,pub,ticket);
      continue;
    }
    const owner = await net.get(path + '/hostUid');
    if (owner === net.uid) return HostRoom.resume(net, code);
    let live = pub;
    if (!member(pub,net.uid) && ticket) {
      live = await reclaim(net,code,ticket);
      if (live.parked && live.pause) {
        code = await successor(net,code,live,ticket);
        continue;
      }
    }
    if (live.status !== 'play' || !member(live,net.uid)) return null;
    const seat = live.seats.find(s => s.uid === net.uid);
    return GuestRoom.join(net, code, seat?.name ?? '교실');
  }
  return null;
}

/** Bound to one board generation. Disconnect freezes the local referee. Only
 * the server's current host runs it after reconnect or promotion. */
export function monitorRoom(room: Room, swap: (r: Room) => void, closed: () => void) {
  if (!room.code) return () => {};
  const code = room.code;
  let disposed = false, suspended = false, online = true, restoring = false;
  const stops: (() => void)[] = [];
  let retry: ReturnType<typeof setTimeout> | undefined;
  const notice = document.createElement('dialog');
  notice.className = 'reconnecting';
  notice.setAttribute('aria-label', '멀티플레이 재연결');
  notice.oncancel = e => e.preventDefault();
  function remember() {
    try {
      const target = hintStore();
      const hint = JSON.stringify({ code, at: Date.now(), pack: room.pack() });
      target?.store.setItem(target.key, hint);
      void saveSession(hint);
    } catch { /* Manual rejoin by room number is still possible. */ }
  }
  function stop() {
    disposed = true;
    clearTimeout(retry);
    for (const off of stops) off();
    notice.remove();
  }
  remember();
  const renewal = setInterval(remember, 30 * 60_000);
  stops.push(() => clearInterval(renewal));
  function suspend() {
    if (disposed || suspended) return;
    suspended = true;
    room.detach?.();
    notice.textContent = '다시 연결하고 있어요. 자리는 그대로예요.';
    const exit = document.createElement('button');
    exit.type = 'button';
    exit.textContent = '처음 화면으로';
    exit.onclick = () => { stop(); forgetRoom(code); closed(); };
    notice.append(exit);
    document.body.append(notice);
    notice.showModal();
  }
  async function restore(net: Net) {
    if (disposed || restoring || !online) return;
    restoring = true;
    try {
      const next = await resumeRoom(net, code);
      if (disposed || !online) { next?.detach?.(); return; }
      stop();
      if (next) swap(next);
      else { forgetRoom(code); closed(); }
    } catch {
      if (!disposed) retry = setTimeout(() => void restore(net), 2500);
    } finally { restoring = false; }
  }
  stops.push(room.watch(() => {
    if (disposed || suspended) return;
    if (room.state()?.winner || room.status() === 'closed') {
      stop();
      forgetRoom(code);
      if (!room.state()?.winner) closed();
    }
  }));
  void getNet().then(net => {
    if (disposed || !net.connection) return;
    stops.push(net.connection(connected => {
      online = connected;
      if (!online) suspend();
      else if (suspended) void restore(net);
    }));
    stops.push(net.on(ROOT + '/' + code + '/public/parked', parked => {
      if (disposed || suspended || parked !== true) return;
      suspend();
      void restore(net);
    }));
    stops.push(net.on(ROOT + '/' + code + '/hostUid', owner => {
      if (disposed || !owner || suspended || (room.kind === 'host') === (owner === net.uid)) return;
      suspend();
      void restore(net);
    }));
  });
  return stop;
}
