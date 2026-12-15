import { describe, expect, it } from 'vitest';
import { cardInfo } from '../ui/fx';
import { getPack } from '../packs';
import { payableToll, act, baseToll, buildCost, levelName, topLevel, createGame, houseCost, isFinale, lastPlace, salaryOffer, salaryOptions, sellValue, tileValue, timeoutAction, toll, tradeWorthPopup, won, winProgress } from './engine';
import { botAction } from './ai';
import { isWholeMan, roundMan } from './money';
import { Rng } from './rng';
import * as R from './rules';
import type { Action, GameState, Level } from './types';

const MAN = 10_000;
const T = {
  start: 0, daehoji: 1, anguk: 2, jeongmi: 3, ugang: 5, solmoe: 6, sunseong: 7, island: 9, myeoncheon: 10, eupseong: 11, godae: 12,
  songsan: 14, janggo: 15, seokmun: 16, waemok: 17, hapdeok: 19, sinri: 20, hapdeokje: 21, sinpyeong: 23, sapgyo: 24, songak: 25,
  pilgyeong: 28, dj3: 29, dj1: 31, dj2: 34, ami: 8, hanjin: 26, samseon: 35,
};

function game(n: number, human = true): GameState {
  const s = createGame(Array.from({ length: n }, (_, i) => ({ id: `p${i}`, name: `사람${i + 1}`, bot: !human })), { seed: 11, turnLimit: 20 });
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
function roll(s: GameState, dice: number[]): GameState {
  return go(edit(s, (c) => (c.forced = [dice])), s.turn, { type: 'roll' });
}

describe('뒤 순서 보너스', () => {
  it('2인: 둘째 +15만', () => {
    const s = game(2);
    expect(s.players.map((p) => p.cash / MAN)).toEqual([200, 215]);
  });
  it('3인: 둘째 +15만 · 셋째 +30만', () => {
    expect(game(3).players.map((p) => p.cash / MAN)).toEqual([200, 215, 230]);
  });
  it('4인: 둘째 +15만 · 셋째 +30만 · 넷째 +45만', () => {
    expect(game(4).players.map((p) => p.cash / MAN)).toEqual([200, 215, 230, 245]);
  });
  it('혼자 하면 보너스 없음, 시작 안내 글이 남는다', () => {
    expect(game(1).players[0].cash).toBe(200 * MAN);
    expect(game(4).log.join(' ')).toContain('뒤 순서 보너스');
  });
});

describe('당진1·2동 통행료 2배', () => {
  it('도심 배수 적용 후 고액 구간을 한 번만 조정하고 만 원 단위로 반올림', () => {
    const s = game(2);
    for (const [tile, price] of [[T.dj1, 45], [T.dj2, 60]] as const) {
      [0.2, 0.6, 1.5, 4].forEach((r, level) => {
        const c = edit(s, (x) => (x.owners[tile] = { owner: 1, level: level as Level }));
        expect(toll(c, tile)).toBe(payableToll(price * MAN * r * 2));
        expect(baseToll(c, tile, level as Level)).toBe(payableToll(price * MAN * r * 2));
      });
    }
  });
  it('다른 동네는 그대로 1배', () => {
    const c = edit(game(2), (x) => (x.owners[T.dj3] = { owner: 1, level: 2 }));
    expect(toll(c, T.dj3)).toBe(roundMan(32 * MAN * 1.5)); // 48만
  });
});

describe('월급날 증축은 도심을 빼고 싼 땅부터', () => {
  it('당진1동만 있으면 증축하지 않는다', () => {
    const c = edit(game(2), (x) => (x.owners[T.dj1] = { owner: 0, level: 0 }));
    expect(salaryOffer(c, 0)).toBeNull();
  });
});

describe('막판 대축제 (마지막 3턴)', () => {
  it('정한 턴의 마지막 3턴에는 통행료 1.5배, 그 전과 끝까지 모드는 그대로', () => {
    const base = edit(game(2), (x) => (x.owners[T.dj3] = { owner: 1, level: 2 }));
    expect(toll(edit(base, (x) => { x.turnLimit = 20; x.round = 17; }), T.dj3)).toBe(48 * MAN);
    expect(isFinale(edit(base, (x) => { x.turnLimit = 20; x.round = 18; }))).toBe(true);
    expect(toll(edit(base, (x) => { x.turnLimit = 20; x.round = 18; }), T.dj3)).toBe(70 * MAN); // 48 × 1.5 = 72 → 70
    expect(toll(edit(base, (x) => { x.turnLimit = 0; x.round = 40; }), T.dj3)).toBe(48 * MAN);
  });
  it('막판에 들어설 때 한 번 알리고 꼴찌를 짚는다', () => {
    let s = edit(game(2), (x) => { x.turnLimit = 20; x.round = 17; x.players[1].cash = 10 * MAN; });
    let seen = 0;
    for (let k = 0; k < 12 && !seen; k += 1) {
      const r = act(s, s.pending!.actor, botAction(s, s.pending!.actor));
      if (!r.ok) throw new Error(r.error);
      s = r.state;
      const ev = s.events.find((e) => e.type === 'finale');
      if (ev && ev.type === 'finale') { seen += 1; expect(s.round).toBe(18); }
    }
    expect(seen).toBe(1);
    expect(lastPlace(s)).toContain(1);
  });
  it('바로 승리 진행도', () => {
    const c = edit(game(2), (x) => { x.owners[T.anguk] = { owner: 0, level: 0 }; x.owners[T.ugang] = { owner: 0, level: 0 }; x.owners[T.sunseong] = { owner: 0, level: 3 }; });
    expect(winProgress(c, 0)).toEqual({ spots: 1, spotsNeed: 9, groups: 1, groupsNeed: 3, top: true });
  });
});

describe('월급날 증축', () => {
  const lap = (s: GameState) => roll(edit(s, (c) => (c.players[0].pos = T.samseon)), [1, 2]); // 34 → 2, 출발칸 통과
  it('사람: 낮은 단계 땅 한 곳을 반값에 올릴지 묻는다', () => {
    const base = edit(game(2), (c) => {
      c.owners[T.ugang] = { owner: 0, level: 0 };
      c.owners[T.dj3] = { owner: 0, level: 1 };
      c.players[0].cash = 200 * MAN;
    });
    let s = lap(base);
    expect(s.pending).toMatchObject({ kind: 'salaryBuild', actor: 0, tile: T.ugang, cost: 2 * MAN, next: 'land' }); // 주택 4만의 반값
    const cashBefore = s.players[0].cash;
    s = go(s, 0, { type: 'salaryBuild', yes: true });
    expect(s.owners[T.ugang]).toEqual({ owner: 0, level: 1 });
    expect(s.players[0].cash).toBe(cashBefore - 2 * MAN);
    expect(s.events.some((e) => e.type === 'build' && e.salary)).toBe(true);
    expect(s.pending).toMatchObject({ kind: 'buy', actor: 0 }); // 이어서 도착한 칸(안국사지) 일
  });
  it('사람이 안 키우기를 고르면 그대로, 시간이 지나면 안 키움', () => {
    const base = edit(game(2), (c) => (c.owners[T.ugang] = { owner: 0, level: 0 }));
    let s = lap(base);
    expect(timeoutAction(s)).toEqual({ type: 'salaryBuild', yes: false });
    s = go(s, 0, { type: 'salaryBuild', yes: false });
    expect(s.owners[T.ugang]?.level).toBe(0);
    expect(s.pending).toMatchObject({ kind: 'buy' });
  });
  it('AI는 자동으로 올린다 (같은 단계면 땅값이 싼 곳, 도심은 빼고)', () => {
    const base = edit(game(2, false), (c) => {
      c.owners[T.ugang] = { owner: 0, level: 0 };
      c.owners[T.songak] = { owner: 0, level: 0 };
    });
    const s = lap(base);
    expect(s.owners[T.ugang]?.level).toBe(1); // 우강면 8만 < 송악읍 30만
    expect(s.owners[T.songak]?.level).toBe(0);
    expect(s.pending?.kind).toBe('buy');
    expect(botAction(edit(s, (c) => (c.pending = { kind: 'salaryBuild', actor: 0, tile: T.ugang, cost: 2 * MAN, next: 'end' })), 0)).toEqual({ type: 'salaryBuild', yes: true });
  });
  it('현금이 30만 원 남지 않으면 하지 않고, 꼭대기 단계만 있으면 하지 않는다', () => {
    const poor = edit(game(2), (c) => (c.owners[T.ugang] = { owner: 0, level: 0 }));
    expect(salaryOffer(edit(poor, (c) => (c.players[0].cash = 32 * MAN)), 0)?.cost).toBe(2 * MAN); // 32 - 2 = 30만: 된다
    expect(salaryOffer(edit(poor, (c) => (c.players[0].cash = 31 * MAN)), 0)).toBeNull(); // 31 - 2 = 29만 < 30만
    const top = edit(game(2), (c) => {
      c.owners[T.ugang] = { owner: 0, level: 3 };
      c.owners[T.anguk] = { owner: 0, level: 3 };
      c.owners[T.dj1] = { owner: 0, level: 0 }; // 도심은 빼고
    });
    expect(salaryOffer(top, 0)).toBeNull();
  });
  it('신도시·랜드마크까지 올릴 수 있고(첫 바퀴 뒤), 사람은 다른 칸을 고를 수 있다', () => {
    const s = edit(game(2), (c) => {
      c.owners[T.ugang] = { owner: 0, level: 2 };
      c.owners[T.anguk] = { owner: 0, level: 2 };
      c.players[0].cash = 300 * MAN;
      c.players[0].laps = 1;
    });
    const opts = salaryOptions(s, 0);
    expect(opts.map((o) => [o.tile, o.next])).toEqual([[T.ugang, 3], [T.anguk, 3]]);
    expect(salaryOptions(edit(s, (c) => (c.players[0].laps = 0)), 0)).toEqual([]);
    const pend = edit(s, (c) => { c.pending = { kind: 'salaryBuild', actor: 0, tile: T.ugang, cost: opts[0].cost, next: 'end' }; c.turn = 0; });
    const after = go(pend, 0, { type: 'salaryBuild', yes: true, tile: T.anguk });
    expect(after.owners[T.anguk]?.level).toBe(3);
    expect(after.owners[T.ugang]?.level).toBe(2);
    expect(300 * MAN - after.players[0].cash).toBe(15 * MAN); // 랜드마크 30만의 반값
  });
  it('증축비는 만 원 단위 정수 (반값 반올림)', () => {
    const s = edit(game(2), (c) => (c.owners[T.daehoji] = { owner: 0, level: 0 })); // 5만 땅: 주택 2.5→3만, 반값 1.5→2만
    expect(buildCost(s, T.daehoji, 1)).toBe(3 * MAN);
    expect(salaryOffer(s, 0)?.cost).toBe(2 * MAN);
  });
});

describe('흥정 창 자동으로 띄울 때', () => {
  it('같은 색을 완성하면 띄운다', () => {
    const s = edit(game(2), (c) => {
      c.owners[T.sunseong] = { owner: 0, level: 0 };
      c.owners[T.ugang] = { owner: 1, level: 0 };
    });
    expect(tradeWorthPopup(s, 0, T.ugang)).toBe(true); // 우강+순성
    expect(tradeWorthPopup(s, 0, T.dj1)).toBe(false);
  });
  it('명소가 4곳 이상이 될 때만 띄운다', () => {
    const s = edit(game(2), (c) => {
      for (const k of [T.anguk, T.solmoe, T.eupseong]) c.owners[k] = { owner: 0, level: 0 };
      c.owners[T.janggo] = { owner: 1, level: 0 };
    });
    expect(tradeWorthPopup(s, 0, T.janggo)).toBe(true); // 3곳 + 1 = 4곳
    const two = edit(s, (c) => (c.owners[T.eupseong] = null));
    expect(tradeWorthPopup(two, 0, T.janggo)).toBe(false);
  });
});

describe('소수 없애기', () => {
  it('roundMan: 0.5는 올림', () => {
    expect(roundMan(25_000)).toBe(30_000);
    expect(roundMan(24_999)).toBe(20_000);
    expect(roundMan(12_000)).toBe(10_000);
    expect(roundMan(15_000)).toBe(20_000);
    expect(roundMan(0)).toBe(0);
  });
  it('모든 칸 × 모든 단계의 통행료·짓는 값·땅값·매각가가 만 원 정수', () => {
    const s = game(2);
    s.owners.forEach((_, i) => {
      const t = s.pack ? getPack(s.pack).tiles[i] : null;
      if (!t || !t.price) return;
      for (let level = 0; level <= (t.kind === 'spot' ? 0 : 3); level += 1) {
        for (const festival of [false, true]) {
          const c = edit(s, (x) => {
            x.owners[i] = { owner: 1, level: level as Level };
            x.festival = festival ? i : null;
          });
          for (const v of [toll(c, i), buildCost(c, i, level as Level), tileValue(c, i), sellValue(c, i), houseCost(c, i), baseToll(c, i, level as Level)]) {
            expect(isWholeMan(v), `${t.name} 단계${level} 값 ${v}`).toBe(true);
          }
          expect(won(toll(c, i))).not.toMatch(/\./);
        }
      }
    });
  });
  it('소개 카드에 나오는 땅값·통행료 글자에 소수점이 없다', () => {
    const s = game(2);
    const pack = getPack('dangjin');
    pack.tiles.forEach((t, i) => {
      if (!t.price) return;
      const info = cardInfo(pack, s, i);
      expect(won(info.price ?? 0)).not.toMatch(/\./);
      expect(won(info.toll ?? 0)).not.toMatch(/\./);
      expect(isWholeMan(info.toll ?? 0)).toBe(true);
    });
  });
  it('한 판을 끝까지 돌려도 돈·통행료·세금 모은 돈이 모두 만 원 정수 (사람 자리 포함, 300판)', () => {
    for (let g = 0; g < 300; g += 1) {
      const rng = new Rng(g + 5);
      const n = 2 + (g % 3);
      let s = createGame(Array.from({ length: n }, (_, i) => ({ id: `p${i}`, name: `p${i}`, bot: g % 2 === 0 || i > 0 })), { seed: g * 31 + 9, turnLimit: [15, 20, 30][g % 3] });
      let steps = 0;
      while (!s.winner) {
        const p = s.pending!;
        const seat = p.actor;
        const bot = s.players[seat].bot || rng.float() < 0.5;
        let a: Action = bot ? botAction(s, seat) : (timeoutAction(s) as Action);
        if (a.type === 'roll') a = { type: 'roll', gauge: rng.float() };
        if (p.kind === 'tradeOffer' && rng.float() < 0.3) a = { type: 'trade', price: tileValue(s, p.tile) + 3 * MAN + 4_321 }; // 소수 흥정값도 정리되는지
        let r = act(s, seat, a);
        if (!r.ok) r = act(s, seat, timeoutAction(s) as Action);
        if (!r.ok) throw new Error(r.error);
        s = r.state;
        for (const e of s.events) if ('amount' in e) expect(isWholeMan(e.amount), `${e.type} ${e.amount}`).toBe(true);
        for (const pl of s.players) expect(isWholeMan(pl.cash), `판${g} 돈 ${pl.cash}`).toBe(true);
        expect(isWholeMan(s.taxPool)).toBe(true);
        steps += 1;
        if (steps > 6000) throw new Error('끝나지 않아요');
      }
    }
  });
});

describe('명소 12곳 중 9곳', () => {
  it('승리 이유 글에 9곳이 들어간다', () => {
    let s = edit(game(2), (c) => {
      for (const k of [T.anguk, T.solmoe, T.ami, T.eupseong, T.janggo, T.waemok, T.hanjin, T.hapdeokje]) c.owners[k] = { owner: 0, level: 0 };
      c.players[0].pos = T.hapdeok;
    });
    s = roll(s, [0, 1]);
    s = go(s, 0, { type: 'buy', option: 'land' });
    expect(s.log.join(' ')).toContain('명소 9곳 보유');
    expect(R.WIN_SPOTS).toBe(9);
  });
});

describe('명소 키우기 (명소 → 이름난 명소 → 대표 명소 → 랜드마크)', () => {
  it('내 명소에 다시 서면 키울 수 있고, 값은 명소값의 0.5배·1배·1.5배', () => {
    let s = edit(game(2), (c) => { c.owners[T.janggo] = { owner: 0, level: 0 }; c.players[0].pos = T.janggo - 4; });
    s = roll(s, [1, 3]);
    expect(s.pending?.kind).toBe('build');
    const cash = s.players[0].cash;
    s = go(s, 0, { type: 'build', yes: true });
    expect(s.owners[T.janggo]?.level).toBe(1);
    expect(cash - s.players[0].cash).toBe(10 * MAN);
    expect(buildCost(s, T.janggo, 2)).toBe(20 * MAN);
    expect(buildCost(s, T.janggo, 3)).toBe(30 * MAN);
    expect(topLevel(s, T.janggo)).toBe(3);
    expect(levelName(s, T.janggo, 2)).toBe('대표 명소');
    expect(levelName(s, T.janggo, 3)).toBe('랜드마크');
  });
  it('통행료 = 가진 명소 수 × 5만 × 단계 배수(1 · 1.5 · 2.2 · 3.2)', () => {
    const s = edit(game(2), (c) => { c.owners[T.janggo] = { owner: 0, level: 0 }; c.owners[T.waemok] = { owner: 0, level: 0 }; });
    expect(toll(s, T.janggo)).toBe(10 * MAN);
    expect(toll(edit(s, (c) => (c.owners[T.janggo]!.level = 1)), T.janggo)).toBe(15 * MAN);
    expect(toll(edit(s, (c) => (c.owners[T.janggo]!.level = 2)), T.janggo)).toBe(22 * MAN);
    expect(toll(edit(s, (c) => (c.owners[T.janggo]!.level = 3)), T.janggo)).toBe(32 * MAN);
  });
  it('랜드마크는 더 키울 수 없고 흥정도 안 된다', () => {
    let s = edit(game(2), (c) => { c.owners[T.janggo] = { owner: 0, level: 3 }; c.players[0].pos = T.janggo - 4; });
    s = roll(s, [1, 3]);
    expect(s.pending?.kind).not.toBe('build');
    let t = edit(game(2), (c) => { c.owners[T.janggo] = { owner: 1, level: 3 }; c.players[0].pos = T.janggo - 4; c.players[0].cash = 500 * MAN; });
    t = roll(t, [1, 3]);
    expect(t.pending?.kind).not.toBe('tradeOffer');
  });
  it('랜드마크는 첫 바퀴에는 못 짓는다 (대표 명소까지는 된다)', () => {
    let s = edit(game(2), (c) => { c.owners[T.janggo] = { owner: 0, level: 2 }; c.players[0].pos = T.janggo - 4; c.players[0].laps = 0; });
    s = roll(s, [1, 3]);
    expect(s.pending?.kind).not.toBe('build');
  });
});

describe('고액 통행료 완화', () => {
  it('60만 원 이하는 그대로, 초과액만 완화하고 더 비싼 땅의 요금이 역전되지 않는다', () => {
    for (let m = 0; m <= 60; m++) expect(payableToll(m * MAN)).toBe(m * MAN);
    expect(payableToll(140 * MAN)).toBe(100 * MAN);
    for (let m = 61; m < 3000; m++) {
      const v = payableToll(m * MAN);
      expect(v).toBeGreaterThanOrEqual(payableToll((m - 1) * MAN));
      expect(v).toBeLessThanOrEqual(140 * MAN);
    }
  });
  it('독점, 축제, 막판을 모두 곱한 뒤 한 번 조정한다. 순위와 보유 현금은 무관하다', () => {
    const s = game(2);
    const g = getPack('dangjin').tiles[T.dj2].group;
    getPack('dangjin').tiles.forEach((t, i) => {
      if (t.kind === 'land' && t.group === g) s.owners[i] = { owner: 1, level: 3 };
    });
    s.round = 19;
    s.festival = T.dj2;
    expect(toll(s, T.dj2)).toBe(payableToll(2880 * MAN));
    s.players[0].cash = 9000 * MAN;
    expect(toll(s, T.dj2)).toBe(138 * MAN);
  });
});
