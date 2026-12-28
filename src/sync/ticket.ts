import type { RoomPublic } from './room';

export interface Checkpoint {
  mode: 'solo' | 'room'; pack: string; turn: number; until: number; body: string;
}
declare global {
  interface Window {
    dongneCheckpoint?: { value: Checkpoint | null; write(value: Checkpoint | null): Promise<void> };
  }
}

// Each match has independent, per-seat signing keys. Only the public part goes
// to the room. No Firebase sessions, account IDs or passwords travel with a save.
interface Badge { badge: string; key: string }
export interface Ticket extends Badge { code: string; stamp: number }
export interface Claim { badge: string; sig: string; stamp: number }
const keys = new Map<string, string>();
const curve = { name: 'ECDSA', namedCurve: 'P-256' };
const sign = { name: 'ECDSA', hash: 'SHA-256' };
const encode = (b: ArrayBuffer) => btoa(String.fromCharCode(...new Uint8Array(b)));
const bytes = (s: string) => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const msg = (code: string, uid: string, stamp: number) =>
  new TextEncoder().encode(JSON.stringify(['dongne-seat-v1',code,uid,stamp]));

function keyName() { return 'dongne-match-key-' + window.dongneRoomScope; }
export function rememberKey({badge, key}: Badge) {
  keys.set(badge, key);
  try { window.dongneRoomStorage?.setItem(keyName(), JSON.stringify({badge,key})); } catch { /* in-memory only */ }
}
export async function newBadge(): Promise<{ badge?: string }> {
  if (typeof window === 'undefined' || !window.dongneCheckpoint || !crypto.subtle) return {};
  const pair = await crypto.subtle.generateKey(curve, true, ['sign','verify']);
  const badge = encode(await crypto.subtle.exportKey('raw',pair.publicKey));
  rememberKey({ badge, key:encode(await crypto.subtle.exportKey('pkcs8',pair.privateKey)) });
  return { badge };
}

export function ticketFor(pub: RoomPublic | null, uid: string, code: string): Ticket | null {
  if (!pub?.pause) return null;
  const badge = pub.displayUid === uid ? pub.displayBadge : pub.seats.find(s => s.uid === uid)?.badge;
  if (!badge) return null;
  let key = keys.get(badge);
  if (!key) {
    try {
      const cached = JSON.parse(window.dongneRoomStorage?.getItem(keyName()) || 'null');
      if (cached?.badge === badge) key = cached.key;
    } catch { /* unavailable */ }
  }
  return key ? {badge,key,code,stamp:pub.pause.until} : null;
}

export async function claimFor(t: Ticket, code: string, uid: string): Promise<Claim> {
  const key = await crypto.subtle.importKey('pkcs8',bytes(t.key),curve,false,['sign']);
  return {badge:t.badge, stamp:t.stamp,
    sig:encode(await crypto.subtle.sign(sign,key,msg(code,uid,t.stamp)))};
}
export function badgeOwner(pub: RoomPublic, badge?: string) {
  if (!badge || typeof badge !== 'string' || badge.length !== 88) return;
  return badge === pub.displayBadge ? pub.displayUid : pub.seats.find(s => !s.bot && s.badge === badge)?.uid;
}
export async function validClaim(pub: RoomPublic, c: Claim, code: string, uid: string) {
  if (!badgeOwner(pub,c?.badge) || c.stamp !== pub.returnUntil || c.sig?.length !== 88) return false;
  try {
    const key = await crypto.subtle.importKey('raw',bytes(c.badge),curve,false,['verify']);
    return await crypto.subtle.verify(sign,key,bytes(c.sig),msg(code,uid,c.stamp));
  } catch { return false; }
}
export function moveSeat(pub: RoomPublic, old: string, uid: string) {
  if (pub.displayUid === old) pub.displayUid = uid;
  if (pub.pause?.uid === old) pub.pause.uid = uid;
  for (const s of pub.seats) if (s.uid === old) s.uid = uid;
}
