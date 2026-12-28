// When the browser blocks a cross-site frame's IndexedDB, Firebase can only
// keep its anonymous user in memory. Keep a short-lived sealed copy for this
// game on this device. The outer page cannot read it. Neither the identity nor
// the room number belongs in the player's cloud progress or in a cookie.
const encode = (v: Uint8Array) => btoa(String.fromCharCode(...v));
const decode = (v: string) => Uint8Array.from(atob(v), c => c.charCodeAt(0));
const utf = new TextEncoder();
const cookie = '__Host-dongne-device';
let revision = 0;
declare global {
  interface Window {
    dongneResume?: { data?: string; save: (value: string | null) => void };
  }
}
async function deviceKey() {
  let value = document.cookie.split('; ').find(v => v.startsWith(cookie + '='))?.slice(cookie.length + 1);
  if (!value) value = encode(crypto.getRandomValues(new Uint8Array(32)));
  document.cookie = cookie + '=' + value + '; Path=/; Secure; SameSite=None; Partitioned; Max-Age=10800';
  if (!document.cookie.split('; ').includes(cookie + '=' + value)) throw Error('storage unavailable');
  return crypto.subtle.importKey('raw', decode(value), 'AES-GCM', false, ['encrypt','decrypt']);
}

function anonymous(key: string, raw: string) {
  return key.startsWith('firebase:authUser:') && key.endsWith(':dongne-' + window.dongneRoomScope)
    && JSON.parse(raw)?.isAnonymous === true;
}

export async function restoreSession() {
  const scope = window.dongneRoomScope, saved = window.dongneResume?.data;
  if (!scope || !saved) return;
  try {
    const bytes = decode(saved);
    const clear = await crypto.subtle.decrypt({ name:'AES-GCM', iv:bytes.slice(0,12), additionalData:utf.encode(scope) },
      await deviceKey(), bytes.slice(12));
    const [key, raw, hint] = JSON.parse(new TextDecoder().decode(clear));
    const at = JSON.parse(hint)?.at;
    if (!Number.isFinite(at) || Date.now() - at > 10800_000 || !anonymous(key, raw)) return;
    localStorage.setItem(key, raw);
    localStorage.setItem('dongne-reconnect-' + scope, hint);
  } catch { /* Another device, expired key, or blocked storage. */ }
}

export async function saveSession(hint: string | null) {
  const scope = window.dongneRoomScope, vault = window.dongneResume;
  const mark = ++revision;
  if (!scope || !vault) return;
  if (!hint) return vault.save(null);
  try {
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i)!;
      const raw = localStorage.getItem(key)!;
      if (!anonymous(key, raw)) continue;
      const iv = crypto.getRandomValues(new Uint8Array(12));
      const sealed = await crypto.subtle.encrypt({ name:'AES-GCM', iv, additionalData:utf.encode(scope) },
        await deviceKey(), utf.encode(JSON.stringify([key, raw, hint])));
      if (revision === mark) vault.save(encode(new Uint8Array([...iv, ...new Uint8Array(sealed)])));
      return;
    }
  } catch { /* The live session remains usable. */ }
}
