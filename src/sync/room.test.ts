import { afterEach, describe, expect, it, vi } from 'vitest';
import { timeoutAction } from '../engine/engine';
import type { Net } from './net';
import { resumeRoom } from './reconnect';
import { GuestRoom, HostRoom, SoloRoom, SYNC_GRACE_MS, SYNC_MAX_MS } from './room';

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

describe('온라인 방: 턴 맞추기', () => {
  it('모든 화면의 연출이 끝나야 다음 차례가 열리고, AI도 그때 둔다', async () => {
    const db = new MemDb();
    const host = await HostRoom.create(db.net('H'), 'home', '선생님', 20);
    rooms.push(host);
    const guest = await GuestRoom.join(db.net('G'), host.code, '시하');
    rooms.push(guest);
    host.start();
    const seq = host.state()!.seq;
    expect(host.isGo(seq)).toBe(false);
    expect(guest.isGo(seq)).toBe(false);
    host.ready(seq); // 빠른 기기(방장)가 먼저 끝남
    expect(host.isGo(seq)).toBe(false);
    guest.ready(seq); // 가장 늦은 기기까지 끝남
    await Promise.resolve();
    expect(host.isGo(seq)).toBe(true);
    expect(guest.isGo(seq)).toBe(true);
  });

  it('한 화면이 끝나면 늦는 화면은 잠깐만 더 기다리고 다음 차례를 연다', async () => {
    vi.useFakeTimers();
    try {
      const db = new MemDb();
      const host = await HostRoom.create(db.net('H'), 'home', '선생님', 20);
      rooms.push(host);
      const guest = await GuestRoom.join(db.net('G'), host.code, '시하');
      rooms.push(guest);
      host.start();
      const seq = host.state()!.seq;
      vi.advanceTimersByTime(3000);
      host.ready(seq); // 빠른 기기가 끝남: 이때부터 잰다
      vi.advanceTimersByTime(SYNC_GRACE_MS - 500);
      expect(host.isGo(seq)).toBe(false);
      vi.advanceTimersByTime(600);
      expect(host.isGo(seq)).toBe(true);
    } finally {
      vi.useRealTimers();
    }
  });

  it('아무 화면도 끝났다고 알리지 않으면 25초까지만 기다린다', async () => {
    vi.useFakeTimers();
    try {
      const db = new MemDb();
      const host = await HostRoom.create(db.net('H'), 'home', '선생님', 20);
      rooms.push(host);
      const guest = await GuestRoom.join(db.net('G'), host.code, '시하');
      rooms.push(guest);
      host.start();
      const seq = host.state()!.seq;
      vi.advanceTimersByTime(SYNC_MAX_MS - 1000);
      expect(host.isGo(seq)).toBe(false);
      vi.advanceTimersByTime(1100);
      expect(host.isGo(seq)).toBe(true);
    } finally {
      vi.useRealTimers();
    }
  });

  it('AI 차례는 모든 화면이 끝나기 전에는 두지 않는다', async () => {
    vi.useFakeTimers();
    try {
      const db = new MemDb();
      const host = await HostRoom.create(db.net('H'), 'tv', '선생님', 20);
      rooms.push(host);
      host.addBot();
      host.addBot();
      host.start();
      const seq = host.state()!.seq;
      vi.advanceTimersByTime(5000);
      expect(host.state()!.seq).toBe(seq); // 방장 화면이 아직 연출 중
      host.ready(seq);
      vi.advanceTimersByTime(3000);
      expect(host.state()!.seq).toBeGreaterThan(seq);
    } finally {
      vi.useRealTimers();
    }
  });
});

describe('온라인 방: 방장이 고른 판', () => {
  it('방장이 고른 판으로 판이 열리고, 참가자도 그 판을 안다 (옛 방은 당진편)', async () => {
    const db = new MemDb();
    const host = await HostRoom.create(db.net('H'), 'home', '선생님', 20, 2, 'chungnam');
    rooms.push(host);
    const guest = await GuestRoom.join(db.net('G'), host.code, '시하');
    rooms.push(guest);
    expect(host.pack()).toBe('chungnam');
    expect(guest.pack()).toBe('chungnam');
    host.start();
    expect(host.state()!.pack).toBe('chungnam');
    await Promise.resolve();
    expect(guest.state()?.pack).toBe('chungnam');
    const old = await HostRoom.create(db.net('H2'), 'home', '선생님', 20);
    rooms.push(old);
    expect(old.pack()).toBe('dangjin');
  });
});

describe('온라인 방: 출발선 땅 팔기', () => {
  /** 방장(0)이 5번 땅을 20만 원에 내놓고 참가자 둘(1·2)이 답하는 판. 모든 화면의 연출은 끝났다 */
  async function sale() {
    const db = new MemDb();
    const host = await HostRoom.create(db.net('H'), 'home', '선생님', 20);
    const a = await GuestRoom.join(db.net('A'), host.code, '가람');
    const b = await GuestRoom.join(db.net('B'), host.code, '나래');
    rooms.push(host, a, b);
    host.start();
    const s = structuredClone(host.state()!);
    s.owners[5] = { owner: 0, level: 0 };
    s.pending = { kind: 'saleOffer', actor: 0, next: 'end' };
    s.seq += 1;
    (host as unknown as { ref: { reset(s: unknown): void } }).ref.reset(s);
    const ready = async () => {
      const seq = host.state()!.seq;
      for (const r of [host, a, b]) r.ready(seq);
      await Promise.resolve();
    };
    await ready();
    expect(host.send({ type: 'sale', tile: 5, price: 200_000 })).toBeNull();
    await ready();
    expect(host.state()!.pending).toMatchObject({ kind: 'saleAsk', buyers: [1, 2] });
    return { host, a, b, ready, cash: host.state()!.players.map((p) => p.cash) };
  }
  const change = (host: HostRoom, cash: number[]) => host.state()!.players.map((p, i) => p.cash - cash[i]);

  it('매입 대기 중 정지해도 이미 누른 답과 남은 3초를 보존한다', async () => {
    vi.useFakeTimers();
    try {
      const {host, a, b} = await sale();
      b.send({type:'saleWant', yes:true});
      vi.advanceTimersByTime(2000);
      a.setPause(true);
      vi.advanceTimersByTime(120000);
      expect(host.state()!.pending?.kind).toBe('saleAsk');
      host.setPause(false);
      expect(a.deadline()).toBe(Date.now()+3000);
      a.send({type:'saleWant', yes:true});
      expect(host.state()!.pending).toMatchObject({kind:'saleBid',buyers:[2,1]});
    } finally { vi.useRealTimers(); }
  });
  it('한 명만 누르면 5초를 다 기다리지 않고 모두 답한 때 팔린다', async () => {
    const { host, a, b, cash } = await sale();
    const seq = host.state()!.seq;
    a.send({ type: 'saleWant', yes: true });
    expect(host.state()!.seq).toBe(seq); // 아직 한 명이 고민 중
    b.send({ type: 'saleWant', yes: false });
    expect(host.state()!.owners[5]?.owner).toBe(1);
    expect(change(host, cash)).toEqual([200_000, -200_000, 0]);
  });
  it('둘 다 누르면 값을 써내고 높은 사람이 산다. 남의 답을 대신 보내거나 두 번 답할 수 없다', async () => {
    const { host, a, b, ready, cash } = await sale();
    expect(host.send({ type: 'saleWant', yes: true })).toBe('이번 땅은 살 수 없어요.');
    b.send({ type: 'saleAnswers', yes: [2] });
    expect(host.state()!.pending?.kind).toBe('saleAsk');
    b.send({ type: 'saleWant', yes: true });
    b.send({ type: 'saleWant', yes: false }); // 처음 답이 남는다
    a.send({ type: 'saleWant', yes: true });
    expect(host.state()!.pending).toMatchObject({ kind: 'saleBid', buyers: [2, 1] });
    await ready();
    a.send({ type: 'saleBid', price: 330_000 });
    b.send({ type: 'saleBid', price: 310_000 });
    expect(host.state()!.owners[5]?.owner).toBe(1);
    expect(change(host, cash)).toEqual([330_000, -330_000, 0]);
  });
  it('답이 없으면 5초 뒤 마감하고, 접속 신호가 와도 마감이 미뤄지지 않는다', async () => {
    vi.useFakeTimers();
    try {
      const { host, a } = await sale();
      const end = host.deadline();
      expect(end - Date.now()).toBe(5000);
      vi.advanceTimersByTime(3000);
      (host as unknown as { ref: { refresh(): void } }).ref.refresh();
      expect(host.deadline()).toBe(end);
      a.send({ type: 'saleWant', yes: true });
      vi.advanceTimersByTime(2700);
      expect(host.state()!.owners[5]?.owner).toBe(1);
    } finally {
      vi.useRealTimers();
    }
  });
});

describe('온라인 사람 자리의 선택 보호', () => {
  it('연출 후 30초를 한 번만 세고, 접속 신호와 연결 끊김에도 거래를 대신 수락하지 않는다', async () => {
    vi.useFakeTimers();
    try {
      const db = new MemDb();
      const host = await HostRoom.create(db.net('H'), 'tv', '선생님', 20);
      const guest = await GuestRoom.join(db.net('G'), host.code, '시하', 'kimgu');
      rooms.push(host,guest);
      host.start();
      const s = host.state()!;
      expect(s.players[0].bot).toBe(false);
      s.owners[1] = {owner:0,level:0};
      s.pending = {kind:'tradeOwner',actor:0,tile:1,buyer:1,price:1500000};
      s.turn = 1;
      vi.advanceTimersByTime(6000);
      expect(host.deadline()).toBe(0);
      guest.ready(s.seq);
      host.ready(s.seq);
      const end = Date.now()+30000;
      expect(host.deadline()).toBe(end);
      expect(guest.deadline()).toBe(end);
      vi.advanceTimersByTime(16500);
      guest.leave();
      expect(host.away()).toContain(0);
      vi.advanceTimersByTime(13499);
      expect(host.deadline()).toBe(end);
      expect(host.state()?.seq).toBe(s.seq);
      vi.advanceTimersByTime(1);
      expect(host.state()?.seq).toBe(s.seq+1);
      expect(host.state()?.owners[1]?.owner).toBe(0);
      expect(host.state()?.events).toContainEqual({type:'tradeNo',seat:0,tile:1});
    } finally { vi.useRealTimers(); }
  });

  it('이미 지난 차례의 필살기 입력은 버리고 현재 차례의 명시적 입력만 받는다', async () => {
    const db = new MemDb();
    const host = await HostRoom.create(db.net('H'),'tv','선생님',20);
    const guest = await GuestRoom.join(db.net('G'),host.code,'시하','kimgu');
    rooms.push(host,guest);
    host.start();
    const s = host.state()!;
    s.players[0].laps=2;
    guest.ready(s.seq);
    host.ready(s.seq);
    db.write('dongneRooms/'+host.code+'/actions/G',{n:1,seq:s.seq-1,a:JSON.stringify({type:'skill'})});
    expect(host.state()!.players[0].ult).toBe(false);
    // 재접속 후 새 입력 번호를 이어서 제출한다.
    guest.leave();
    const again=await GuestRoom.join(db.net('G'),host.code,'시하');
    rooms.push(again);
    expect(again.send({type:'skill'})).toBeNull();
    expect(host.state()!.players[0].ult).toBe(true);
    expect(host.state()!.seq).toBe(s.seq+1);
  });

  it('접속이 끊겨도 필살기를 쓰지 않고 주사위만 굴린다', async () => {
    vi.useFakeTimers();
    try {
      const db = new MemDb();
      const host = await HostRoom.create(db.net('H'), 'tv', '선생님', 20);
      const guest = await GuestRoom.join(db.net('G'), host.code, '시하', 'kimgu');
      rooms.push(host,guest);
      host.start();
      const s = host.state()!;
      Object.assign(s.players[0], {laps:2,cash:10000});
      guest.leave();
      host.ready(s.seq);
      vi.advanceTimersByTime(2499);
      expect(host.state()!.seq).toBe(s.seq);
      vi.advanceTimersByTime(1);
      expect(host.state()!.seq).toBe(s.seq+1);
      expect(host.state()!.players[0].ult).toBe(false);
      expect(host.state()!.events.some(e=>e.type==='dice')).toBe(true);
    } finally { vi.useRealTimers(); }
  });
});

describe('온라인 자리 복귀', () => {
  it('재접속하면 대리 이동을 취소하고 원래 마감과 선택권을 유지한다', async () => {
    vi.useFakeTimers()
    try {
      const db = new MemDb()
      const host = await HostRoom.create(db.net('H'),'tv','선생님',20)
      const guest = await GuestRoom.join(db.net('G'),host.code,'시하','kimgu')
      rooms.push(host,guest)
      host.start()
      const seq = host.state()!.seq
      guest.ready(seq)
      host.ready(seq)
      const deadline = host.deadline()
      db.write('dongneRooms/'+host.code+'/joinRequests/G',{name:'시하',at:Date.now()-90000})
      expect(host.away()).toEqual([])
      vi.advanceTimersByTime(8000)
      guest.leave()
      vi.advanceTimersByTime(1900)
      expect(await resumeRoom(db.net('X'),host.code)).toBeNull()
      const back = (await resumeRoom(db.net('G'),host.code))!
      rooms.push(back)
      vi.advanceTimersByTime(6000)
      expect(back.mySeat()).toBe(0)
      expect(back.state()?.players[0].char).toBe('kimgu')
      expect(host.away()).toEqual([])
      expect(back.deadline()).toBe(deadline)
      expect(host.state()?.seq).toBe(seq)
      expect(back.send({type:'roll'})).toBeNull()
      expect(host.state()?.seq).toBe(seq+1)
    } finally { vi.useRealTimers() }
  })

  it('방장이 끊기면 서버가 지목한 참가자만 진행하고 원 방장은 원래 자리로 돌아온다', async () => {
    vi.useFakeTimers()
    try {
      const db = new MemDb()
      const hostNet = db.net('H')
      const whenOffline = vi.fn(async (_key: string, _uid: unknown) => {})
      hostNet.whenOffline = whenOffline
      const host = await HostRoom.create(hostNet,'home','처음',20)
      const guest = await GuestRoom.join(db.net('G'),host.code,'둘째')
      rooms.push(host,guest)
      host.start()
      const path='dongneRooms/'+host.code+'/hostUid'
      expect(whenOffline).toHaveBeenCalledWith(path,'G')
      const seq=host.state()!.seq
      host.ready(seq)
      guest.ready(seq)
      const deadline=host.deadline()
      host.detach()
      guest.detach()
      db.write(path,'G')
      const relay=(await resumeRoom(db.net('G'),host.code))!
      rooms.push(relay)
      expect(relay.kind).toBe('host')
      expect(relay.deadline()).toBe(deadline)
      expect(relay.away()).toEqual([0])
      vi.advanceTimersByTime(2501)
      expect(relay.state()?.seq).toBe(seq+1)
      expect(relay.state()?.players[0].ult).toBe(false)
      const back=(await resumeRoom(db.net('H'),host.code))!
      rooms.push(back)
      expect(back.kind).toBe('guest')
      expect(back.mySeat()).toBe(0)
      expect(back.state()).toEqual(relay.state())
      expect(relay.away()).toEqual([])
    } finally { vi.useRealTimers() }
  })
})

describe('멀티 연속 행동', () => {
  it.each([15,20,30])('%i턴 방에서 방장과 참가자가 시간 만료 없이 결승까지 직접 선택한다', async limit => {
    vi.useFakeTimers();
    try {
      const db = new MemDb();
      const host = await HostRoom.create(db.net('H'), 'home', '가', limit);
      const guest = await GuestRoom.join(db.net('G'), host.code, '나');
      rooms.push(host, guest);
      host.start();
      const seats = [host, guest];
      const rolls = [0,0];
      const choices = new Set<string>();
      for (let step = 0; step < 500 && !host.state()!.winner; step++) {
        const s = host.state()!, { seq } = s;
        const p = s.pending!;
        const actor = seats[p.actor];
        // Vary animation completion order. Neither a fast host nor a fast
        // participant should be able to spend a roll before the new gate.
        seats[seq%2].ready(seq);
        expect(actor.isGo(seq)).toBe(false);
        seats[1-seq%2].ready(seq);
        expect(actor.isGo(seq)).toBe(true);
        expect(actor.deadline()).toBe(Date.now()+30000);
        // 한쪽은 이전 화면에서 '안 팔기'를, 다른 쪽은 월급날 화면에서 바로 '계속'을 선택한다.
        const action = p.kind === 'saleOffer' && p.actor === 1 ? {type:'noSale'} as const : timeoutAction(s)!;
        choices.add(p.kind);
        if (action.type === 'roll') {
          const n = rolls[p.actor]++;
          if (n === 0) {
            s.players[p.actor].pos = p.actor ? 32 : 34;
            s.owners[p.actor ? 3 : 1] = { owner:p.actor, level:0 };
          }
          s.forced = [n === 0 ? [2,2] : n === 1 ? [3,3] : n === 2 ? [1,1] : [2,5]];
        }
        expect(actor.send(action)).toBeNull();
        const next = host.state()!;
        expect(next.seq).toBe(seq+1);
        expect(guest.state()!.seq).toBe(seq+1);
        if (action.type === 'roll') {
          expect(next.events.filter(e => e.type === 'dice')).toHaveLength(1);
          if (rolls[p.actor] === 3) expect(next.players[p.actor].island).toBeGreaterThan(0);
        }
      }
      for (const k of ['saleOffer','salaryBuild','buy','island']) expect(choices.has(k)).toBe(true);
      expect(host.state()!.winner).toBeTruthy();
      expect(guest.state()!.winner).toEqual(host.state()!.winner);
    } finally { vi.useRealTimers(); }
  });

  it('방장과 참가자가 65초 어긋나도 각 기기에서 같은 시점에 마감한다', async () => {
    vi.useFakeTimers();
    try {
      const db = new MemDb();
      const host = await HostRoom.create({ ...db.net('H'), serverOffset: () => 20000 }, 'home', '가', 15);
      const guest = await GuestRoom.join({ ...db.net('G'), serverOffset: () => -45000 }, host.code, '나');
      rooms.push(host,guest);
      host.start();
      const seq = host.state()!.seq;
      expect(guest.deadline()).toBe(0);
      host.ready(seq);
      guest.ready(seq);
      expect(guest.deadline() - (Date.now() + 65000)).toBe(30000);
      expect(host.deadline() - Date.now()).toBe(30000);
      vi.advanceTimersByTime(29999);
      expect(host.state()!.seq).toBe(seq);
      vi.advanceTimersByTime(1);
      expect(guest.state()!.seq).toBe(seq+1);
    } finally { vi.useRealTimers(); }
  });
});

describe('함께 잠시 멈춤', () => {
  async function game() {
    const db = new MemDb();
    const host = await HostRoom.create(db.net('H'), 'home', '가', 15);
    const guest = await GuestRoom.join(db.net('G'), host.code, '나');
    rooms.push(host,guest);
    host.start();
    const seq = host.state()!.seq;
    host.ready(seq);
    guest.ready(seq);
    return { host, guest, db, seq };
  }

  it('참가자가 멈추면 1시간 후 남은 23초로 재개하고 그때도 무응답이면 한 번만 자동 진행한다', async () => {
    vi.useFakeTimers();
    try {
      const { host, guest, seq } = await game();
      vi.advanceTimersByTime(7000);
      guest.setPause(true);
      const until = Date.now() + 3600000;
      expect(host.pauseInfo()).toEqual({ until, left: 23000, uid: 'G' });
      expect(guest.pauseInfo()).toEqual(host.pauseInfo());
      expect(host.send({type:'roll'})).not.toBeNull();
      vi.advanceTimersByTime(3599999);
      expect(host.state()!.seq).toBe(seq);
      expect(guest.pauseInfo()!.until).toBe(until);
      vi.advanceTimersByTime(1);
      expect(guest.pauseInfo()).toBeUndefined();
      expect(guest.deadline()).toBe(Date.now()+23000);
      vi.advanceTimersByTime(22999);
      expect(guest.state()!.seq).toBe(seq);
      vi.advanceTimersByTime(1);
      expect(guest.state()!.seq).toBe(seq+1);
    } finally { vi.useRealTimers(); }
  });

  it('방장 재접속과 접속 신호에 정지 시간이 늘어나지 않고 직접 재개 직후에도 한 번만 굴린다', async () => {
    vi.useFakeTimers();
    try {
      const { db, host, guest, seq } = await game();
      vi.advanceTimersByTime(5000);
      host.setPause(true);
      const pause = guest.pauseInfo();
      guest.setPause(false);
      host.detach();
      vi.advanceTimersByTime(1200000);
      const back = (await HostRoom.resume(db.net('H'),host.code))!;
      rooms.push(back);
      expect(back.pauseInfo()).toEqual(pause);
      expect(back.state()!.seq).toBe(seq);
      back.setPause(false);
      expect(guest.deadline()).toBe(Date.now()+25000);
      expect(back.send({ type:'roll' })).toBeNull();
      expect(guest.state()!.seq).toBe(seq+1);
    } finally { vi.useRealTimers(); }
  });

  it('연출 중 정지하면 준비 신호가 와도 재개 후에 첫 30초를 센다', async () => {
    vi.useFakeTimers();
    try {
      const { host, guest, seq } = await game();
      host.state()!.forced = [[2,2]];
      host.send({ type:'roll' });
      host.setPause(true);
      for (const r of [host,guest]) r.ready(seq+1);
      vi.advanceTimersByTime(300000);
      expect(guest.isGo(seq+1)).toBe(false);
      expect(guest.deadline()).toBe(0);
      host.setPause(false);
      expect(guest.isGo(seq+1)).toBe(true);
      expect(guest.deadline()).toBe(Date.now()+30000);
    } finally { vi.useRealTimers(); }
  });

  it('끊긴 참가자 대신 굴리는 AI도 정지하며 재개하면 필살기 없이 진행한다', async () => {
    vi.useFakeTimers();
    try {
      const db = new MemDb();
      const host = await HostRoom.create(db.net('H'), 'tv', '선생님', 15);
      const guest = await GuestRoom.join(db.net('G'), host.code, '나');
      rooms.push(host,guest);
      host.start();
      const seq = host.state()!.seq;
      for (const r of [host,guest]) r.ready(seq);
      host.setPause(true);
      guest.leave();
      vi.advanceTimersByTime(1800000);
      expect(host.state()!.seq).toBe(seq);
      host.setPause(false);
      vi.advanceTimersByTime(2600);
      expect(host.state()!.seq).toBe(seq+1);
      expect(host.state()!.players[0].ult).toBe(false);
    } finally { vi.useRealTimers(); }
  });
});

describe('로그인한 기기에서 다시 열기', () => {
  it('전원이 나간 뒤 새 기기의 참가자가 먼저 와도 같은 판, 자리, 시각으로 복귀한다', async () => {
    vi.stubGlobal('window', {dongneCheckpoint:{}});
    try {
      const db = new MemDb();
      const host = await HostRoom.create(db.net('old-H'), 'home', '가', 15);
      const guest = await GuestRoom.join(db.net('old-G'), host.code, '나');
      rooms.push(host,guest);
      host.start();
      const seq = host.state()!.seq;
      host.ready(seq);
      guest.ready(seq);
      host.setPause(true);
      const first = (await host.checkpoint())!, second = (await guest.checkpoint())!;
      const path = 'dongneRooms/'+host.code+'/public';
      const original = host.state();
      const until = host.pauseInfo()!.until;
      expect(first.key).not.toBe(second.key);
      expect(JSON.stringify(db.root)).not.toContain(first.key);
      host.detach();
      guest.detach();
      db.write(path+'/parked',true);
      expect(await resumeRoom(db.net('unknown'),host.code)).toBeNull();
      expect(await resumeRoom(db.net('new-H'),host.code,{...first, key:second.key})).toBeNull();
      expect(await resumeRoom(db.net('new-H'),host.code,{...first, stamp:until+1})).toBeNull();
      const backG = (await resumeRoom(db.net('new-G'),host.code,second))!;
      const backH = (await resumeRoom(db.net('new-H'),host.code,first))!;
      rooms.push(backG,backH);
      expect(backG.code).toBe(backH.code);
      expect(backG.mySeat()).toBe(1);
      expect(backH.mySeat()).toBe(0);
      expect(backG.state()).toEqual(original);
      expect(backH.state()).toEqual(original);
      expect(backH.pauseInfo?.()?.until).toBe(until);
      expect(backH.pauseInfo?.()?.uid).toBe('new-H');
      expect(backH.send({type:'roll'})).not.toBeNull();
      backH.setPause?.(false);
      expect(backG.pauseInfo?.()).toBeUndefined();
      expect(backH.send({type:'roll'})).toBeNull();
      expect(backG.state()?.seq).toBe(seq+1);
      expect(await resumeRoom(db.net('old-H'),host.code)).toBeNull();
      expect(await resumeRoom({...db.net('late-H'),serverOffset:()=>3600001},host.code,first)).toBeNull();
    } finally { vi.unstubAllGlobals(); }
  });
});
