import { describe, expect, it, vi } from 'vitest';
import { act, assets, createGame, diceControl, stackDeck, timeoutAction, toll } from './engine';
import type { Action, GameState } from './types';
import { getPack } from '../packs';
import { roundMan, wageTimes } from './money';

// 땅값은 시세를 따라 바뀐다. 규칙은 고정한 값으로 검사한다.
vi.mock('../packs/dangjin/market.json', () => import('./fixtures/dangjin-market.json'));

const MAN = 10_000;
// 칸 번호 (당진편)
const T = {
  start: 0, jeongmi: 1, anguk: 2, daehoji: 3, chance1: 4, ugang: 5, solmoe: 6, sunseong: 7,
  island: 9, myeoncheon: 10, eupseong: 11, godae: 12, steel: 13, songsan: 14, janggo: 15, seokmun: 16, waemok: 17,
  festival: 18, hapdeok: 19, sinri: 20, hapdeokje: 21, chance2: 22, sinpyeong: 23, sapgyo: 24, songak: 25,
  travel: 27, pilgyeong: 28, dj3: 29, chance3: 30, dj2: 31, tax: 32, chance4: 33, dj1: 34,
  ami: 8, hanjin: 26, samseon: 35,
};

function game(n = 2, turnLimit = 20): GameState {
  const seats = Array.from({ length: n }, (_, i) => ({ id: `p${i}`, name: `사람${i + 1}`, bot: false }));
  const s = createGame(seats, { seed: 7, turnLimit });
  // 규칙 시험은 시작 돈을 똑같이 맞춰 두고 본다 (뒤 순서 보너스는 아래 '뒤 순서 보너스' 시험에서 따로 확인)
  s.players.forEach((p) => (p.cash = 200 * MAN));
  return s;
}

function edit(s: GameState, fn: (s: GameState) => void): GameState {
  const c = structuredClone(s);
  fn(c);
  return c;
}

function go(s: GameState, seat: number, a: Action): GameState {
  const r = act(s, seat, a);
  if (!r.ok) throw new Error(r.error);
  return r.state;
}

function roll(s: GameState, dice: number[], seat = s.turn): GameState {
  return go(edit(s, (c) => (c.forced = [dice])), seat, { type: 'roll' });
}

describe('출발과 월급', () => {
  it('시작 돈 200만 원, 출발칸을 지나면 월급 20만 원', () => {
    let s = game();
    expect(s.players[0].cash).toBe(200 * MAN);
    s = edit(s, (c) => (c.players[0].pos = T.samseon));
    s = roll(s, [1, 2]); // 34 → 2 (안국사지)
    expect(s.players[0].pos).toBe(T.anguk);
    expect(s.players[0].cash).toBe(220 * MAN);
    expect(s.players[0].laps).toBe(1);
  });

  it.each(['dangjin','chungnam','pyeongtaek','suncheon','seosan','daejeon','seoul'])('%s 출발 도착은 월급만 두 배, 증축과 바퀴 수는 한 번', (pack) => {
    const base = createGame([0,1].map(i=>({id:String(i),name:String(i),bot:false})),{pack,seed:7});
    base.players[0].pos = 32;
    base.owners[1] = {owner:0,level:0};
    const s = go(roll(base, [1,3]), 0, { type: 'noSale' });
    const times = getPack(pack).inflation ?? 1;
    const pay = 2 * roundMan(20 * MAN * wageTimes(times));
    expect(s.players[0]).toMatchObject({pos:0,cash:base.players[0].cash + pay,laps:1});
    expect(roll(base, [1,3]).events.filter(e=>e.type==='salary')).toEqual([{type:'salary',seat:0,amount:pay,exact:true}]);
    expect(s.pending?.kind).toBe('salaryBuild');
    expect(go(s,0,{type:'salaryBuild',yes:false}).turn).toBe(1);
  });

  it('신사임당은 추가 월급을 포함해 50만 원, 여행은 여행비를 한 번만 낸다', () => {
    const s = game();
    s.players[0].pos = 33;
    s.players[0].char = 'saimdang';
    expect(roll(s,[1,2]).players[0].cash).toBe(250*MAN);
    s.players[0].pos = T.travel;
    s.pending = {kind:'travel',actor:0};
    expect(go(s,0,{type:'pick',tile:0}).players[0].cash).toBe(245*MAN);
  });
});

describe('땅 사기·짓기·통행료', () => {
  it('빈 땅: 땅만 또는 땅+주택을 한 번에', () => {
    let s = roll(game(), [2, 3]);
    expect(s.pending).toMatchObject({ kind: 'buy', tile: T.ugang });
    s = go(s, 0, { type: 'buy', option: 'house' });
    expect(s.owners[T.ugang]).toEqual({ owner: 0, level: 1 });
    expect(s.players[0].cash).toBe(200 * MAN - 24 * MAN);
  });

  it('통행료 표: 땅 0.2 · 한옥 0.6 · 아파트 1.5 · 신도시 3배', () => {
    const s = game();
    const want = [8, 23, 57, 114].map((m) => m * MAN);
    for (let level = 0; level <= 3; level += 1) {
      const c = edit(s, (x) => (x.owners[T.dj2] = { owner: 1, level: level as 0 }));
      expect(toll(c, T.dj2)).toBe(want[level]);
    }
  });

  it('통행료 표(보통 동네): 우강면 16만 원 땅은 0.2 · 0.6 · 1.5 · 3배를 만 원 단위로 반올림', () => {
    const s = game();
    const want = [3, 10, 24, 48].map((m) => m * MAN);
    for (let level = 0; level <= 3; level += 1) {
      const c = edit(s, (x) => (x.owners[T.ugang] = { owner: 1, level: level as 0 }));
      expect(toll(c, T.ugang)).toBe(want[level]);
    }
  });

  it('남의 땅에 멈추면 통행료를 낸다', () => {
    let s = edit(game(), (c) => (c.owners[T.ugang] = { owner: 1, level: 2 }));
    s = roll(s, [2, 3]);
    expect(s.players[0].cash).toBe(200 * MAN - 24 * MAN);
    expect(s.players[1].cash).toBe(224 * MAN);
  });

  it('같은 색 2칸을 다 가지면 통행료 2배', () => {
    const s = edit(game(), (c) => {
      c.owners[T.ugang] = { owner: 1, level: 0 };
      c.owners[T.sunseong] = { owner: 1, level: 0 };
    });
    expect(toll(s, T.ugang)).toBe(6 * MAN);
    const one = edit(s, (c) => (c.owners[T.sunseong] = { owner: 0, level: 0 }));
    expect(toll(one, T.ugang)).toBe(3 * MAN);
  });

  it('명소 통행료 = 가진 명소 수 × 6만 원, 주택은 못 짓는다', () => {
    let s = edit(game(), (c) => {
      c.owners[T.anguk] = { owner: 1, level: 0 };
      c.owners[T.solmoe] = { owner: 1, level: 0 };
      c.owners[T.waemok] = { owner: 1, level: 0 };
    });
    expect(toll(s, T.anguk)).toBe(18 * MAN);
    s = roll(game(), [1, 1]); // 안국사지 빈 명소
    expect(() => go(s, 0, { type: 'buy', option: 'house' })).toThrow();
  });

  it('내 땅에 다시 멈추면 한 단계 더, 첫 바퀴에는 신도시 불가', () => {
    let s = edit(game(), (c) => (c.owners[T.ugang] = { owner: 0, level: 2 }));
    s = roll(s, [2, 3]);
    expect(s.pending?.kind).not.toBe('build');
    s = edit(game(), (c) => {
      c.owners[T.ugang] = { owner: 0, level: 2 };
      c.players[0].laps = 1;
    });
    s = roll(s, [2, 3]);
    expect(s.pending).toMatchObject({ kind: 'build', tile: T.ugang });
    s = go(s, 0, { type: 'build', yes: true });
    expect(s.owners[T.ugang]?.level).toBe(3);
    expect(s.players[0].cash).toBe(200 * MAN - 32 * MAN);
  });
});

describe('더블과 무인도', () => {
  it('더블이면 한 번 더 굴린다', () => {
    const s = roll(stackDeck(game(), 2), [2, 2]); // 4번 찬스칸, 카드 2번(10만 원)
    expect(s.turn).toBe(0);
    expect(s.pending).toMatchObject({ kind: 'roll', actor: 0 });
  });

  it('더블 3번 연속이면 바로 무인도', () => {
    let s = roll(game(), [3, 3]); // 0 → 6 솔뫼성지
    s = go(s, 0, { type: 'buy', option: 'skip' });
    s = roll(s, [2, 2]); // 6 → 10 면천읍성
    s = go(s, 0, { type: 'buy', option: 'skip' });
    s = roll(s, [4, 4]); // 3번째 더블 → 움직이지 않고 무인도
    expect(s.players[0].pos).toBe(T.island);
    expect(s.players[0].island).toBe(3);
    expect(s.turn).toBe(1);
  });

  it('무인도: 최대 3차례, 더블이나 뱃삯 10만 원이면 바로 나간다, 갇혀도 통행료는 받는다', () => {
    let s = edit(game(), (c) => {
      c.players[0].pos = T.island;
      c.players[0].island = 3;
      c.pending = { kind: 'island', actor: 0 };
      c.owners[T.jeongmi] = { owner: 0, level: 0 };
    });
    // 쉬는 차례 3번
    for (let k = 3; k >= 1; k -= 1) {
      expect(s.pending?.kind).toBe('island');
      s = roll(s, [1, 2]);
      expect(s.players[0].island).toBe(k - 1);
      // 상대가 내 땅(정미면)에 멈춘다
      s = edit(s, (c) => (c.players[1].pos = T.start));
      const before = s.players[0].cash;
      s = roll(s, [0, 1]); // 한 칸만 (시험용 주사위)
      expect(s.players[0].cash).toBe(before + 2 * MAN);
      s = go(s, 1, { type: 'noTrade' });
    }
    expect(s.pending?.kind).toBe('roll'); // 3차례 쉬고 나면 그냥 굴린다

    const jailed = (c: GameState) => {
      c.players[0].pos = T.island;
      c.players[0].island = 3;
      c.pending = { kind: 'island', actor: 0 };
    };
    s = edit(game(), jailed);
    s = go(s, 0, { type: 'payIsland' });
    expect(s.players[0].cash).toBe(190 * MAN);
    expect(s.pending).toMatchObject({ kind: 'roll', actor: 0 });

    s = edit(game(), jailed);
    s = roll(s, [2, 2]);
    expect(s.players[0].island).toBe(0);
    expect(s.players[0].pos).toBe(T.steel); // 9 → 13
  });
});

describe('통행료 이체', () => {
  it('출발을 지난 월급과 반값 쿠폰을 반영한 금액을 기록한다', () => {
    const s = game();
    s.players[0].pos = 34;
    s.players[0].coupon = true;
    s.owners[T.ugang] = { owner: 1, level: 3 };
    const paid = roll(s, [3, 4]);
    expect(paid.events.find(e => e.type === 'toll')).toMatchObject({
      before: { payer: 220 * MAN, owner: 200 * MAN }, amount: 24 * MAN, coupon: true,
    });
    expect(paid.players.map(p => p.cash)).toEqual([196 * MAN, 224 * MAN]);
  });
  it('전액을 지불해도 잔액이 0원이고 파산으로 처리되지 않는다', () => {
    const s = game();
    s.players[0].cash = 48 * MAN;
    s.owners[T.ugang] = { owner: 1, level: 3 };
    const paid = roll(s, [2, 3]);
    expect(paid.players[0]).toMatchObject({ cash: 0, alive: true });
    expect(paid.events.find(e => e.type === 'toll')).toMatchObject({
      before: { payer: 48 * MAN, owner: 200 * MAN }, amount: 48 * MAN,
    });
  });
});

describe('파산·반값 매각', () => {
  it('돈이 모자라면 내 땅을 반값에 팔아서 낸다', () => {
    let s = edit(game(), (c) => {
      c.players[0].cash = 5 * MAN;
      c.owners[T.ugang] = { owner: 1, level: 3 };
      c.owners[T.dj1] = { owner: 0, level: 2 };
    });
    s = roll(s, [2, 3]);
    expect(s.pending).toMatchObject({ kind: 'raise', amount: 48 * MAN });
    s = go(s, 0, { type: 'sell', tile: T.dj1 });
    expect(s.owners[T.dj1]).toBeNull();
    expect(s.events.find(e => e.type === 'toll')).toMatchObject({
      before: { payer: 89 * MAN, owner: 200 * MAN }, amount: 48 * MAN,
    });
    expect(s.players[0].cash).toBe(5 * MAN + 84 * MAN - 48 * MAN);
    expect(s.players[1].cash).toBe(248 * MAN);
  });

  it('팔아도 모자라면 파산, 땅은 빈 땅으로', () => {
    let s = edit(game(3), (c) => {
      c.players[0].cash = 1 * MAN;
      c.owners[T.ugang] = { owner: 1, level: 3 };
      c.owners[T.jeongmi] = { owner: 0, level: 0 };
      c.festival = T.jeongmi;
    });
    s = roll(s, [2, 3]);
    expect(s.players[0].alive).toBe(false);
    expect(s.owners[T.jeongmi]).toBeNull();
    expect(s.festival).toBeNull();
    expect(s.turn).toBe(1);
    expect(s.events.some((e) => e.type === 'bankrupt')).toBe(true);
    expect(s.events.find(e => e.type === 'toll')).toMatchObject({
      before: { payer: 6 * MAN, owner: 200 * MAN }, amount: 6 * MAN, liquidation: 5 * MAN,
    });
    expect(s.players[1].cash).toBe(206 * MAN);
  });
});

describe('흥정', () => {
  function atToll(): GameState {
    let s = edit(game(), (c) => (c.owners[T.ugang] = { owner: 1, level: 1 }));
    s = roll(s, [2, 3]);
    expect(s.pending).toMatchObject({ kind: 'tradeOffer', tile: T.ugang });
    return s;
  }

  it('최소 금액은 땅+건물 값', () => {
    const s = atToll();
    expect(act(s, 0, { type: 'trade', price: 23 * MAN }).ok).toBe(false);
    expect(act(s, 0, { type: 'trade', price: 24 * MAN }).ok).toBe(true);
  });

  it('주인 수락이면 땅이 넘어간다', () => {
    let s = go(atToll(), 0, { type: 'trade', price: 30 * MAN });
    expect(s.pending).toMatchObject({ kind: 'tradeOwner', actor: 1, price: 30 * MAN });
    s = go(s, 1, { type: 'answer', reply: 'accept' });
    expect(s.owners[T.ugang]).toEqual({ owner: 0, level: 1 });
    expect(s.players[1].cash).toBe(200 * MAN + 10 * MAN + 30 * MAN);
  });

  it('주인이 한 번 되받아 제시하면 사는 사람은 수락·거절만 (최대 2번)', () => {
    let s = go(atToll(), 0, { type: 'trade', price: 24 * MAN });
    s = go(s, 1, { type: 'answer', reply: 'counter', price: 40 * MAN });
    expect(s.pending).toMatchObject({ kind: 'tradeBuyer', actor: 0, price: 40 * MAN });
    expect(act(s, 0, { type: 'answer', reply: 'counter', price: 30 * MAN }).ok).toBe(false);
    const yes = go(s, 0, { type: 'answer', reply: 'accept' });
    expect(yes.owners[T.ugang]?.owner).toBe(0);
    const no = go(s, 0, { type: 'answer', reply: 'reject' });
    expect(no.owners[T.ugang]?.owner).toBe(1);
    expect(no.turn).toBe(1);
  });

  it('답을 안 고르면 거절, 신도시는 흥정 불가, 한 차례에 한 번', () => {
    let s = go(atToll(), 0, { type: 'trade', price: 24 * MAN });
    expect(timeoutAction(s)).toEqual({ type: 'answer', reply: 'reject' });
    s = edit(game(), (c) => {
      c.owners[T.ugang] = { owner: 1, level: 3 };
      c.players[0].laps = 1;
    });
    s = roll(s, [2, 3]);
    expect(s.pending?.kind).not.toBe('tradeOffer');
    // 더블로 두 번 남의 땅에 멈춰도 흥정은 한 번
    s = edit(game(), (c) => {
      c.owners[T.jeongmi] = { owner: 1, level: 0 };
      c.owners[T.godae] = { owner: 1, level: 0 };
      c.players[0].pos = T.samseon;
    });
    s = roll(s, [1, 1]); // 34 → 1 정미면 (더블)
    s = go(s, 0, { type: 'trade', price: 9 * MAN });
    s = go(s, 1, { type: 'answer', reply: 'reject' });
    expect(s.pending).toMatchObject({ kind: 'roll', actor: 0 });
    s = roll(s, [5, 5]); // 1 → 11 고대면 (남의 땅)
    expect(s.pending?.kind).not.toBe('tradeOffer');
  });
});

describe('축제·세금·여행', () => {
  it('축제는 판 위에 항상 하나, 통행료 2배', () => {
    let s = edit(game(), (c) => {
      c.owners[T.jeongmi] = { owner: 0, level: 0 };
      c.owners[T.ugang] = { owner: 0, level: 0 };
      c.festival = T.jeongmi;
      c.players[0].pos = T.waemok;
    });
    s = roll(s, [0, 1]); // 15 → 16 축제칸
    expect(s.pending?.kind).toBe('festival');
    s = go(s, 0, { type: 'festival', tile: T.ugang });
    expect(s.festival).toBe(T.ugang);
    expect(toll(s, T.ugang)).toBe(6 * MAN);
    expect(toll(s, T.jeongmi)).toBe(2 * MAN);
  });

  it('세금: 가진 건물 값의 10%를 모아 두었다가 축제칸에 멈춘 사람이 모두 가져간다', () => {
    let s = edit(game(), (c) => {
      c.owners[T.dj1] = { owner: 0, level: 2 };
      c.players[0].pos = T.dj2;
    });
    s = roll(s, [0, 1]); // 31 → 32 세금
    expect(s.taxPool).toBe(10 * MAN);
    expect(s.players[0].cash).toBe(190 * MAN);
    s = edit(s, (c) => (c.players[1].pos = T.waemok));
    s = roll(s, [0, 1]);
    expect(s.players[1].cash).toBe(210 * MAN);
    expect(s.taxPool).toBe(0);
  });

  it.each([1,2,3,4,5,6])('더블 %i로 여행 칸에 서면 바로 이동하고 추가 굴림은 쓰인다', d => {
    const start = game();
    start.players[0].pos = T.travel - 2*d;
    const s = roll(start,[d,d]);
    expect(s.pending).toEqual({kind:'travel',actor:0,double:true});
    expect(s.players[0].travel).toBe(false);
    expect(s.again).toBe(false);
    expect(act(s,1,{type:'pick',tile:T.dj3}).ok).toBe(false);
    const next = go(s,0,{type:'pick',tile:T.dj3});
    expect(next.players[0].cash).toBe(195*MAN);
    expect(next.players[0].pos).toBe(T.dj3);
    expect(go(next,0,{type:'buy',option:'skip'}).turn).toBe(1);
  });

  it('더블 여행 대신 굴림을 고를 수 있고 세 번째 더블이면 무인도로 간다', () => {
    const start = game();
    start.players[0].pos=T.sinpyeong;
    start.players[0].doubles=1;
    start.players[0].cash=MAN;
    const s=roll(start,[2,2]);
    expect(act(s,0,{type:'pick',tile:T.ugang}).ok).toBe(false);
    expect(timeoutAction(s)).toEqual({type:'roll'});
    const next=roll(s,[3,3]);
    expect(next.players[0].pos).toBe(T.island);
    expect(next.players[0].travel).toBe(false);
    expect(next.turn).toBe(1);
  });

  it('김정호가 더블로 바로 여행할 때도 무료다', () => {
    const s = game();
    s.players[0].char='jeongho';
    s.players[0].pos=T.songak;
    const next=go(roll(s,[1,1]),0,{type:'pick',tile:T.dj3});
    expect(next.players[0].cash).toBe(200*MAN);
  });

  it('여행: 다음 차례에 원하는 칸으로 (5만 원), 출발칸을 지나면 월급', () => {
    let s = edit(game(), (c) => (c.players[0].pos = T.songak));
    s = roll(s, [0, 2]); // 24 → 26 여행
    expect(s.players[0].travel).toBe(true);
    expect(s.turn).toBe(1);
    s = roll(s, [1, 2]); // 상대 차례
    s = go(s, 1, { type: 'buy', option: 'skip' });
    expect(s.pending?.kind).toBe('travel');
    s = go(s, 0, { type: 'pick', tile: T.ugang });
    expect(s.players[0].pos).toBe(T.ugang);
    expect(s.players[0].cash).toBe(200 * MAN - 5 * MAN + 20 * MAN);
  });
});

describe('찬스 카드 16장', () => {
  function draw(card: number, setup?: (c: GameState) => void): GameState {
    let s = stackDeck(game(3), card);
    s = edit(s, (c) => {
      c.players[0].pos = T.start;
      setup?.(c);
    });
    return roll(s, [1, 3]); // 0 → 4 찬스칸
  }
  const p0 = (s: GameState) => s.players[0];

  it('1 출발칸으로 (월급)', () => {
    const s = draw(1);
    expect(p0(s).pos).toBe(0);
    expect(p0(s).cash).toBe(240 * MAN);
    expect(s.events).toContainEqual({type:'salary',seat:0,amount:40*MAN,exact:true});
  });
  it('2 은행에서 10만 원', () => expect(p0(draw(2)).cash).toBe(210 * MAN));
  it('3 다른 사람에게 3만 원씩', () => {
    const s = draw(3);
    expect(p0(s).cash).toBe(206 * MAN);
    expect(s.players[1].cash).toBe(197 * MAN);
  });
  it('4 원하는 명소로', () => {
    let s = draw(4);
    expect(s.pending?.kind).toBe('pickSpot');
    s = go(s, 0, { type: 'pick', tile: T.pilgyeong });
    expect(p0(s).pos).toBe(T.pilgyeong);
    expect(s.pending?.kind).toBe('buy');
  });
  it('5 내 땅 하나에 축제', () => {
    let s = draw(5, (c) => (c.owners[T.jeongmi] = { owner: 0, level: 0 }));
    s = go(s, 0, { type: 'festival', tile: T.jeongmi });
    expect(s.festival).toBe(T.jeongmi);
  });
  it('6 무인도 탈출권을 갖고 있다가 쓴다', () => {
    let s = draw(6);
    expect(p0(s).ticket).toBe(true);
    s = edit(s, (c) => {
      c.turn = 0;
      c.players[0].island = 3;
      c.pending = { kind: 'island', actor: 0 };
    });
    s = go(s, 0, { type: 'ticket' });
    expect(p0(s).island).toBe(0);
    expect(p0(s).ticket).toBe(false);
  });
  it('7 통행료 반값 쿠폰 한 번', () => {
    let s = draw(7);
    expect(p0(s).coupon).toBe(true);
    s = edit(s, (c) => {
      c.turn = 0;
      c.pending = { kind: 'roll', actor: 0 };
      c.owners[T.sunseong] = { owner: 1, level: 1 }; // 통행료 6만
    });
    s = roll(s, [1, 2]); // 4 → 7
    expect(p0(s).cash).toBe(200 * MAN - 3 * MAN);
    expect(p0(s).coupon).toBe(false);
  });
  it('8 삽교호로', () => expect(p0(draw(8)).pos).toBe(T.sapgyo));
  it('9 한 차례 쉬기', () => {
    let s = draw(9);
    expect(p0(s).skip).toBe(1);
    s = roll(s, [1, 2]);
    s = go(s, 1, { type: 'buy', option: 'skip' });
    s = roll(s, [1, 2]);
    s = go(s, 2, { type: 'buy', option: 'skip' });
    expect(s.turn).toBe(1); // 0번은 건너뜀
  });
  it('10 뒤로 3칸', () => expect(p0(draw(10)).pos).toBe(T.jeongmi));
  it('11 태풍: 건물 하나 한 단계 낮아짐, 신도시는 안전', () => {
    const s = draw(11, (c) => {
      c.owners[T.dj2] = { owner: 0, level: 3 };
      c.owners[T.ugang] = { owner: 0, level: 2 };
    });
    expect(s.owners[T.dj2]?.level).toBe(3);
    expect(s.owners[T.ugang]?.level).toBe(1);
  });
  it('12 과속 벌금 5만 원', () => expect(p0(draw(12)).cash).toBe(195 * MAN));
  it('13 무인도로', () => {
    const s = draw(13);
    expect(p0(s).pos).toBe(T.island);
    expect(p0(s).island).toBe(3);
  });
  it('14 건물 수리비: 한옥 5만, 아파트 10만, 신도시 15만', () => {
    const s = draw(14, (c) => {
      c.owners[T.jeongmi] = { owner: 0, level: 1 };
      c.owners[T.ugang] = { owner: 0, level: 2 };
      c.owners[T.dj2] = { owner: 0, level: 3 };
    });
    expect(p0(s).cash).toBe(170 * MAN);
  });
  it('15 다음 차례 주사위 1개만', () => {
    let s = draw(15);
    expect(p0(s).oneDie).toBe(true);
    s = edit(s, (c) => {
      c.turn = 0;
      c.pending = { kind: 'roll', actor: 0 };
    });
    s = go(s, 0, { type: 'roll' });
    expect(s.dice).toHaveLength(1);
  });
  it('16 축제칸으로, 월급·축제·세금 모은 돈 없음', () => {
    const s = draw(16, (c) => {
      c.taxPool = 9 * MAN;
      c.owners[T.jeongmi] = { owner: 0, level: 0 };
    });
    expect(p0(s).pos).toBe(T.festival);
    expect(p0(s).cash).toBe(200 * MAN);
    expect(s.taxPool).toBe(9 * MAN);
    expect(s.pending?.kind).not.toBe('festival');
  });
});

describe('승리 4가지', () => {
  it('① 나머지 모두 파산', () => {
    let s = edit(game(2), (c) => {
      c.players[0].cash = 0;
      c.owners[T.ugang] = { owner: 1, level: 3 };
    });
    s = roll(s, [2, 3]);
    expect(s.winner).toEqual({ seats: [1], reason: 'bankrupt' });
  });

  it('② 같은 색 땅 3묶음 독점 + 그 안에 신도시 1곳 (신도시가 없으면 안 끝난다)', () => {
    let s = edit(game(2), (c) => {
      for (const t of [T.jeongmi, T.daehoji, T.ugang, T.sunseong, T.myeoncheon]) c.owners[t] = { owner: 0, level: 0 };
      c.players[0].pos = T.eupseong;
    });
    s = roll(s, [0, 1]); // 10 → 11 고대면 사기
    s = go(s, 0, { type: 'buy', option: 'land' });
    expect(s.winner).toBeNull();

    let t = edit(game(2), (c) => {
      for (const k of [T.jeongmi, T.daehoji, T.ugang, T.sunseong, T.myeoncheon]) c.owners[k] = { owner: 0, level: 0 };
      c.owners[T.jeongmi] = { owner: 0, level: 3 };
      c.players[0].pos = T.eupseong;
    });
    t = roll(t, [0, 1]);
    t = go(t, 0, { type: 'buy', option: 'land' });
    expect(t.winner).toEqual({ seats: [0], reason: 'monopoly' });
  });

  it('③ 명소 12곳 중 9곳 (8곳으로는 안 끝난다)', () => {
    let s = edit(game(2), (c) => {
      for (const t of [T.anguk, T.solmoe, T.ami, T.eupseong, T.janggo, T.waemok, T.hanjin]) c.owners[t] = { owner: 0, level: 0 };
      c.players[0].pos = T.hapdeok;
    });
    s = roll(s, [0, 1]); // 18 → 19 신리성지: 8번째 명소
    s = go(s, 0, { type: 'buy', option: 'land' });
    expect(s.winner).toBeNull();

    let t = edit(game(2), (c) => {
      for (const k of [T.anguk, T.solmoe, T.ami, T.eupseong, T.janggo, T.waemok, T.hanjin, T.hapdeokje]) c.owners[k] = { owner: 0, level: 0 };
      c.players[0].pos = T.hapdeok;
    });
    t = roll(t, [0, 1]); // 9번째 명소
    t = go(t, 0, { type: 'buy', option: 'land' });
    expect(t.winner).toEqual({ seats: [0], reason: 'spots' });
  });

  it('④ 정한 턴 수가 끝나면 총재산(현금 + 땅값 + 건물값) 1등', () => {
    let s = edit(game(2, 15), (c) => {
      c.round = 15;
      c.turn = 1;
      c.pending = { kind: 'roll', actor: 1 };
      c.owners[T.dj2] = { owner: 0, level: 1 };
    });
    s = roll(s, [0, 2], 1); // 1번이 2칸 → 안국사지
    s = go(s, 1, { type: 'buy', option: 'skip' });
    expect(s.winner).toEqual({ seats: [0], reason: 'turns' });
    expect(assets(s, 0)).toBe(257 * MAN);
  });
});

describe('주사위 힘 게이지 (운 70%, 조절 30%)', () => {
  it('조절 확률은 장영실과 막판 꼴찌 보너스 중 큰 값을 적용한다', () => {
    const s = game();
    expect(diceControl(s, 0)).toBe(0.3);
    s.players[0].char = 'yeongsil';
    expect(diceControl(s, 0)).toBe(0.45);
    s.round = s.turnLimit;
    s.players[0].cash -= MAN;
    expect(diceControl(s, 0)).toBe(0.5);
    expect(diceControl(s, 1)).toBe(0.3);
  });
  it.each([0.25, 0.75])('게이지 %d에서 선택한 홀짝이 더 잘 나온다', (gauge) => {
    const s = game(1);
    let matched = 0;
    const N = 3000;
    for (let i = 0; i < N; i += 1) {
      const r = act(edit(s, (c) => (c.rng = (i * 2654435761) >>> 0)), 0, { type: 'roll', gauge });
      if (!r.ok) throw new Error(r.error);
      if ((r.state.dice as number[]).reduce((a, b) => a + b) % 2 === (gauge < 0.5 ? 1 : 0)) matched += 1;
    }
    // 기대값: 0.7 × 0.5 + 0.3 = 0.65
    expect(matched / N).toBeGreaterThan(0.6);
    expect(matched / N).toBeLessThan(0.7);
  });
});

describe('시간 제한', () => {
  it('넘으면 자동으로 굴리거나 안 사기', () => {
    let s = game();
    expect(timeoutAction(s)).toEqual({ type: 'roll' });
    s = roll(s, [2, 3]);
    expect(timeoutAction(s)).toEqual({ type: 'buy', option: 'skip' });
  });
});
