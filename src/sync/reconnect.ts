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

export async function resumeRoom(net: Net, code: string): Promise<Room | null> {
  if (!isRoomCode(code)) return null;
  const path = ROOT + '/' + code;
  const pub = await net.get(path + '/public') as RoomPublic | null;
  if (!pub || pub.status !== 'play' || !pub.view || (JSON.parse(pub.view) as GameState).winner) return null;
  const seat = pub.seats?.find(s => !s.bot && s.uid === net.uid);
  const owner = await net.get(path + '/hostUid');
  if (owner === net.uid) return HostRoom.resume(net, code);
  if (!seat && pub.displayUid !== net.uid) return null;
  return GuestRoom.join(net, code, seat?.name ?? '교실');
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
    stops.push(net.on(ROOT + '/' + code + '/hostUid', owner => {
      if (disposed || !owner || suspended || (room.kind === 'host') === (owner === net.uid)) return;
      suspend();
      void restore(net);
    }));
  });
  return stop;
}
