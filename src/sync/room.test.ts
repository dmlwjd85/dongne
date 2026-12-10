import { afterEach, describe, expect, it } from 'vitest';
import type { Net } from './net';
import { GuestRoom, HostRoom, SoloRoom } from './room';

/** 테스트용 메모리 데이터베이스 (여러 기기가 같이 쓴다) */
class MemDb {
  root: Record<string, unknown> = {};
  subs: { path: string; cb: (v: unknown) => void }[] = [];
  get(path: string): unknown {
    let cur: unknown = this.root;
    for (const k of path.split('/')) cur = cur && typeof cur === 'object' ? (cur as Record<string, unknown>)[k] : undefined;
    return cur === undefined ? null : JSON.parse(JSON.stringify(cur));
  }
  write(path: string, value: unknown) {
    const keys = path.split('/');
    let cur = this.root as Record<string, unknown>;
    for (const k of keys.slice(0, -1)) cur = (cur[k] ??= {}) as Record<string, unknown>;
    if (value === null) delete cur[keys[keys.length - 1]];
    else cur[keys[keys.length - 1]] = JSON.parse(JSON.stringify(value));
    for (const s of [...this.subs]) s.cb(this.get(s.path));
  }
  net(uid: string): Net {
    return {
      uid,
      set: async (p, v) => this.write(p, v),
      remove: async (p) => this.write(p, null),
      get: async (p) => this.get(p),
      on: (p, cb) => {
        const sub = { path: p, cb };
        this.subs.push(sub);
        cb(this.get(p));
        return () => (this.subs = this.subs.filter((x) => x !== sub));
      },
    };
  }
}

const rooms: { leave(): void }[] = [];
afterEach(() => {
  for (const r of rooms.splice(0)) r.leave();
  localStorage.clear?.();
});

// node에는 localStorage가 없어서 간단히 흉내 낸다
const mem: Record<string, string> = {};
(globalThis as unknown as { localStorage: Storage }).localStorage ??= {
  getItem: (k: string) => mem[k] ?? null,
  setItem: (k: string, v: string) => void (mem[k] = v),
  removeItem: (k: string) => void delete mem[k],
  clear: () => Object.keys(mem).forEach((k) => delete mem[k]),
} as unknown as Storage;

describe('혼자 하기: 캐릭터 고르기', () => {
  it('내가 고른 캐릭터로 시작하고, AI는 겹치지 않는 남은 캐릭터를 받는다', () => {
    const r = new SoloRoom('시하', 3);
    rooms.push(r);
    expect(r.setChar('kimgu')).toBeNull();
    expect(r.seats()[0].char).toBe('kimgu');
    r.start();
    const chars = r.state()!.players.map((p) => p.char);
    expect(chars[0]).toBe('kimgu');
    expect(new Set(chars).size).toBe(4);
    expect(chars.every(Boolean)).toBe(true);
  });
});

describe('온라인 방: 캐릭터 고르기', () => {
  it('집 모드: 고른 캐릭터가 모두에게 같게 보이고, 남이 고른 것은 못 고르고, 다시 들어와도 그대로다', async () => {
    const db = new MemDb();
    const host = await HostRoom.create(db.net('H'), 'home', '선생님', 20);
    rooms.push(host);
    expect(host.setChar('sejong')).toBeNull();
    const guest = await GuestRoom.join(db.net('G'), host.code, '시하');
    rooms.push(guest);
    expect(guest.seats().length).toBe(2);
    // 방장이 고른 세종대왕은 못 고른다
    expect(guest.setChar('sejong')).not.toBeNull();
    expect(guest.setChar('sunsin')).toBeNull();
    await Promise.resolve();
    expect(host.seats().find((s) => s.uid === 'G')?.char).toBe('sunsin');
    expect(guest.seats().find((s) => s.uid === 'G')?.char).toBe('sunsin');
    // 방장도 이제 이순신은 못 고른다
    expect(host.setChar('sunsin')).not.toBeNull();
    host.addBot();
    const chars = host.seats().map((s) => s.char);
    expect(new Set(chars).size).toBe(3);
    // 참가자가 나갔다가 다시 들어와도 캐릭터 그대로
    const again = await GuestRoom.join(db.net('G'), host.code, '시하');
    rooms.push(again);
    expect(again.seats().find((s) => s.uid === 'G')?.char).toBe('sunsin');
    // 시작하면 판에도 같은 캐릭터
    host.start();
    const players = host.state()!.players;
    expect(players.find((p) => p.id === 'H')?.char).toBe('sejong');
    expect(players.find((p) => p.id === 'G')?.char).toBe('sunsin');
    expect(again.state()?.players.find((p) => p.id === 'G')?.char).toBe('sunsin');
  });
});
