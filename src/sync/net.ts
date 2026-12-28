import { freshImport } from '../stale';
/**
 * 아주 작은 실시간 저장소 껍데기 (조선의 거상과 같은 방식).
 * 실제로는 Firebase, 시험(?local=1)에는 같은 브라우저 탭끼리 나눠 쓰는 저장소.
 */
export interface Net {
  readonly uid: string;
  /** Firebase server time minus this device's wall clock, in ms. */
  serverOffset?(): number;
  set(path: string, value: unknown): Promise<void>;
  remove(path: string): Promise<void>;
  /** 경로의 값이 바뀔 때마다(처음 한 번 포함) 부른다 */
  on(path: string, cb: (value: unknown) => void): () => void;
  get(path: string): Promise<unknown>;
  connection?(cb: (online: boolean) => void): () => void;
  whenOffline?(path: string, value: unknown): Promise<void>;
  cancelOffline?(path: string): Promise<void>;
}

export function wantsLocal(): boolean {
  if (typeof location === 'undefined') return false;
  return import.meta.env.MODE === 'tablet' || new URLSearchParams(location.search).get('local') === '1';
}

const STORE = 'dongne-localnet';
const CHANNEL = 'dongne-localnet';

function parts(path: string): string[] {
  return path.split('/').filter(Boolean);
}

function readAt(root: unknown, path: string): unknown {
  let cur: unknown = root;
  for (const key of parts(path)) {
    if (!cur || typeof cur !== 'object') return null;
    cur = (cur as Record<string, unknown>)[key];
  }
  return cur ?? null;
}

function writeAt(root: Record<string, unknown>, path: string, value: unknown) {
  const keys = parts(path);
  let cur = root;
  for (const key of keys.slice(0, -1)) {
    if (!cur[key] || typeof cur[key] !== 'object') cur[key] = {};
    cur = cur[key] as Record<string, unknown>;
  }
  const last = keys[keys.length - 1];
  if (value === null || value === undefined) delete cur[last];
  else cur[last] = JSON.parse(JSON.stringify(value));
}

export class LocalNet implements Net {
  readonly uid: string;
  private channel = new BroadcastChannel(CHANNEL);
  private listeners = new Set<() => void>();

  constructor() {
    let id = '';
    try {
      id = sessionStorage.getItem('dongne-local-uid') ?? '';
      if (!id) {
        id = `u${Math.random().toString(36).slice(2, 10)}`;
        sessionStorage.setItem('dongne-local-uid', id);
      }
    } catch {
      id = `u${Math.random().toString(36).slice(2, 10)}`;
    }
    this.uid = id;
    this.channel.onmessage = () => this.notify();
  }

  private load(): Record<string, unknown> {
    try {
      return JSON.parse(localStorage.getItem(STORE) ?? '{}') as Record<string, unknown>;
    } catch {
      return {};
    }
  }

  private notify() {
    for (const fn of this.listeners) fn();
  }

  async set(path: string, value: unknown) {
    const write = () => {
      const root = this.load();
      writeAt(root, path, value);
      localStorage.setItem(STORE, JSON.stringify(root));
    };
    // 두 탭이 동시에 쓰면 나중 것이 앞의 것을 통째로 지운다. 한 탭씩 쓴다
    if (typeof navigator !== 'undefined' && navigator.locks) await navigator.locks.request(STORE, write);
    else write();
    this.channel.postMessage(path);
    queueMicrotask(() => this.notify());
  }

  async remove(path: string) {
    await this.set(path, null);
  }

  async get(path: string) {
    return readAt(this.load(), path);
  }

  on(path: string, cb: (value: unknown) => void) {
    let last = '\u0000';
    const check = () => {
      const value = readAt(this.load(), path);
      const sig = JSON.stringify(value);
      if (sig === last) return;
      last = sig;
      cb(value);
    };
    this.listeners.add(check);
    queueMicrotask(check);
    return () => {
      this.listeners.delete(check);
    };
  }
}

declare global {
  interface Window {
    dongneRoomScope?: string;
    dongneRoomStorage?: Storage;
  }
}

export async function connectFirebase(): Promise<Net> {
  const { firebaseConfig } = await freshImport(() => import('../firebase-config'));
  const { initializeApp } = await freshImport(() => import('firebase/app'));
  const { getAuth, initializeAuth, browserLocalPersistence, indexedDBLocalPersistence, inMemoryPersistence, signInAnonymously } = await freshImport(() => import('firebase/auth'));
  const { getDatabase, ref, set, remove, onValue, onDisconnect, get } = await freshImport(() => import('firebase/database'));

  const timeout = <T>(work: Promise<T>, ms: number) =>
    new Promise<T>((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error('timeout')), ms);
      work.then(
        (v) => {
          clearTimeout(timer);
          resolve(v);
        },
        (e: unknown) => {
          clearTimeout(timer);
          reject(e);
        },
      );
    });

  const scope = window.dongneRoomScope;
  let app = initializeApp(firebaseConfig, scope ? 'dongne-' + scope : 'dongne');
  let uid: string;
  try {
    const auth = scope ? initializeAuth(app, { persistence: window.dongneResume ? browserLocalPersistence : indexedDBLocalPersistence }) : getAuth(app);
    await timeout(auth.authStateReady(), 7000);
    uid = auth.currentUser?.isAnonymous ? auth.currentUser.uid : (await timeout(signInAnonymously(auth), 7000)).user.uid;
  } catch {
    app = initializeApp(firebaseConfig, `dongne-mem-${Date.now().toString(36)}`);
    const auth = initializeAuth(app, { persistence: inMemoryPersistence });
    uid = (await timeout(signInAnonymously(auth), 10000)).user.uid;
  }
  const db = getDatabase(app);
  let offset = 0;
  onValue(ref(db, '.info/serverTimeOffset'), snap => {
    const value = snap.val();
    if (Number.isFinite(value)) offset = value;
  });
  return {
    serverOffset: () => offset,
    uid,
    connection: cb => onValue(ref(db, '.info/connected'), snap => cb(snap.val() === true)),
    whenOffline: (path, value) => onDisconnect(ref(db, path)).set(value),
    cancelOffline: path => onDisconnect(ref(db, path)).cancel(),
    set: (path, value) => set(ref(db, path), value ?? null),
    remove: (path) => remove(ref(db, path)),
    get: async (path) => (await get(ref(db, path))).val(),
    on: (path, cb) =>
      onValue(
        ref(db, path),
        (snap) => cb(snap.val()),
        () => cb(null),
      ),
  };
}

let shared: Promise<Net> | null = null;

export function getNet(): Promise<Net> {
  if (!shared) {
    shared = wantsLocal() ? Promise.resolve(new LocalNet()) : connectFirebase();
    shared.catch(() => {
      shared = null;
    });
  }
  return shared;
}
