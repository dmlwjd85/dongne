import { describe, expect, it } from 'vitest';
import { botAction } from './ai';
import { Rng } from './rng';
import { act, canUlt, createGame, diceControl, heojunRefund, stackDeck, toll, tollAfterCoupon } from './engine';
import { aimPercent, SKILLS, skillDescription, skillTiming } from './skills';
import { CHARACTERS } from '../characters';
import { PACKS } from '../packs';
import { roundMan } from './money';
import * as R from './rules';
import type { Action, GameState } from './types';

const MAN = 10_000;
// 당진편 칸 번호
const T = { daehoji: 1, anguk: 2, jeongmi: 3, chance1: 4, ugang: 5, solmoe: 6, sunseong: 7, ami: 8, island: 9, janggo: 15, travel: 27, tax: 32, dj1: 31 };

/** chars[0]이 내 캐릭터, 나머지는 상대. 첫 바퀴는 지난 상태로 시작 */
function game(chars: string[], laps = 1): GameState {
  const s = createGame(chars.map((c, i) => ({ id: `p${i}`, name: c, bot: false, char: c })), { seed: 7, turnLimit: 20 });
  s.players.forEach((p) => {
    p.cash = 200 * MAN;
    p.laps = laps;
  });
  return s;
}
const edit = (s: GameState, fn: (c: GameState) => void) => {
  const c = structuredClone(s);
  fn(c);
  return c;
};
function go(s: GameState, seat: number, a: Action): GameState {
  const r = act(s, seat, a);
  if (!r.ok) throw new Error(r.error);
  return r.state;
}
const roll = (s: GameState, seat: number, dice: number[]) => go(edit(s, (c) => (c.forced = [dice])), seat, { type: 'roll' });

describe('인물 안내와 실제 규칙', () => {
  it('모든 인물과 판에서 예시, 발동 시점과 할증 예외를 표시한다', () => {
    expect(Object.keys(SKILLS).sort()).toEqual(CHARACTERS.map(c => c.id).sort());
    for (const { id } of CHARACTERS) {
      const sk = SKILLS[id];
      expect(sk.passiveText && sk.ultText && sk.note && sk.example).toBeTruthy();
      expect(skillTiming(sk)).toContain(id === 'sunsin' ? '통행료를 내기 직전' : '굴리기 전');
      for (const pack of Object.values(PACKS)) {
        const discount = ['sejong', 'gwansun', 'seondeok'].includes(id);
        const marked = pack.tiles.filter(t => t.basePrice);
        const text = skillDescription(sk, pack);
        expect(text.includes('할증액')).toBe(discount && !!marked.length);
        if (discount) for (const t of marked) expect(text).toContain(t.name);
      }
    }
  });
  it('세종은 한 곳만 골라도 필살기를 쓰고 건물 없이 소유한다', () => {
    const s = go(game(['sejong','kimgu']), 0, { type: 'skill', tiles: [T.anguk] });
    expect(s.players[0]).toMatchObject({ cash: 180 * MAN, ult: true });
    expect(s.owners[T.anguk]).toEqual({ owner: 0, level: 0 });
    expect(s.pending).toMatchObject({ kind: 'roll', actor: 0 });
  });
  it('명량은 쿠폰을 남기고 전액을 받으며 보류하면 표시한 쿠폰 적용액을 낸다', () => {
    const s = game(['sunsin','sejong']);
    s.players[0].coupon = true;
    s.owners[T.jeongmi] = { owner: 1, level: 2 };
    const offered = roll(s, 0, [1,2]);
    const full = toll(offered,T.jeongmi), due = tollAfterCoupon(offered,0,T.jeongmi);
    expect(due).toBe(roundMan(full / 2));
    const used = go(offered,0,{type:'skill'});
    expect(used.players[0]).toMatchObject({cash:200*MAN + full, coupon:true, ult:true});
    expect(used.players[1].cash).toBe(200*MAN);
    const saved = go(offered,0,{type:'noSkill'});
    expect(saved.players[0]).toMatchObject({cash:200*MAN - due, coupon:false, ult:false});
    expect(saved.players[1].cash).toBe(200*MAN + due);
  });
  it('장영실 홀짝 성공률과 막판 최하위 보정은 중복되지 않는다', () => {
    const s = game(['yeongsil','sejong']);
    expect(aimPercent(diceControl(s,1))).toBe(65);
    expect(aimPercent(diceControl(s,0))).toBe(72.5);
    s.round = 19;
    s.players[0].cash -= MAN;
    expect(aimPercent(diceControl(s,0))).toBe(75);
  });
  it('김정호가 이동한 상대 땅에서는 통행료를 낸다', () => {
    const s = game(['jeongho','sejong']);
    s.owners[T.jeongmi] = {owner:1,level:2};
    const after = go(s,0,{type:'skill',tiles:[T.jeongmi]});
    expect(after.players[0].cash).toBe(200*MAN - toll(s,T.jeongmi));
  });
  it('김구의 성금은 부족하면 파산을 막지 못한다', () => {
    const s = game(['kimgu','sejong']);
    s.players[0].cash = MAN;
    s.owners[T.jeongmi] = { owner: 1, level: 2 };
    expect(roll(s,0,[1,2]).players[0]).toMatchObject({rescued:true, alive:false});
  });
  it('신사임당은 이미 가진 명소를 무료로 완성하고 출발 도착 시 총 50만 원을 받는다', () => {
    const s = game(['saimdang','sejong']);
    s.owners[T.anguk] = {owner:0,level:1};
    s.players[0].pos = 33;
    const used = go(s,0,{type:'skill',tiles:[T.anguk]});
    expect(used.players[0].cash).toBe(200*MAN);
    expect(used.owners[T.anguk]?.level).toBe(R.SPOT_TOP);
    expect(roll(used,0,[1,2]).players[0].cash).toBe(250*MAN);
  });
  it.each([T.island,T.travel])('선덕여왕이 %i번 칸에서 차례를 넘기면 추가 굴림도 끝난다', tile => {
    const s = game(['seondeok','sejong']);
    s.players[0].pos = tile - 3;
    const used = go(s,0,{type:'skill',sum:3});
    expect(used.pending?.actor).toBe(1);
    expect(used.again).toBe(false);
  });
});

describe('필살기 공통', () => {
  it('첫 바퀴에는 못 쓰고, 한 판에 한 번만', () => {
    const s0 = game(['kimgu', 'sejong'], 0);
    expect(canUlt(s0, 0)).toBe(false);
    expect(act(s0, 0, { type: 'skill' }).ok).toBe(false);
    const s1 = go(game(['kimgu', 'sejong']), 0, { type: 'skill' });
    expect(s1.players[0].ult).toBe(true);
    expect(act(s1, 0, { type: 'skill' }).ok).toBe(false);
  });
});

describe('필살기', () => {
  it('김정호 대동여지도: 아무 칸으로 바로 가서 살 수 있다', () => {
    const s = go(game(['jeongho', 'sejong']), 0, { type: 'skill', tiles: [T.ugang] });
    expect(s.players[0].pos).toBe(T.ugang);
    expect(s.pending?.kind).toBe('buy');
  });
  it('세종 4군 6진: 빈 땅 2곳을 싸게 사고 그대로 굴린다', () => {
    const s = go(game(['sejong', 'kimgu']), 0, { type: 'skill', tiles: [T.daehoji, T.jeongmi] });
    expect(s.owners[T.daehoji]?.owner).toBe(0);
    expect(s.owners[T.jeongmi]?.owner).toBe(0);
    expect(s.players[0].cash).toBe(200 * MAN - 7 * MAN - 4 * MAN);
    expect(s.pending?.kind).toBe('roll');
  });
  it('장영실 자격루 70% 할인으로 두 곳 증축', () => {
    const s0 = edit(game(['yeongsil', 'kimgu']), (c) => {
      c.owners[T.daehoji] = { owner: 0, level: 1 };
      c.owners[T.anguk] = { owner: 0, level: 0 };
    });
    const s = go(s0, 0, { type: 'skill', tiles: [T.daehoji, T.anguk] });
    expect(s.owners[T.daehoji]?.level).toBe(2);
    expect(s.owners[T.anguk]?.level).toBe(1);
    expect(s.players[0].cash).toBe(193 * MAN);
    s0.players[0].cash=5*MAN;
    expect(act(s0,0,{type:'skill',tiles:[T.daehoji,T.anguk]}).ok).toBe(false);
    expect(go(s0,0,{type:'skill',tiles:[T.anguk]}).players[0].cash).toBe(MAN);
    expect(act(s0, 0, { type: 'skill', tiles: [T.daehoji, T.anguk, T.jeongmi] }).ok).toBe(false);
  });
  it('신사임당 초충도: 빈 명소를 사면서 바로 랜드마크', () => {
    const s = go(game(['saimdang', 'kimgu']), 0, { type: 'skill', tiles: [T.anguk] });
    expect(s.owners[T.anguk]).toEqual({ owner: 0, level: R.SPOT_TOP });
    expect(s.players[0].cash).toBe(175 * MAN);
  });
  it('김구 독립자금: 모두에게 25만 원씩, 이번 차례 한 번 더', () => {
    let s = go(game(['kimgu', 'sejong', 'heojun']), 0, { type: 'skill' });
    expect(s.players[0].cash).toBe(250 * MAN);
    expect(s.players[1].cash).toBe(175 * MAN);
    s = roll(s, 0, [1, 2]);
    s = s.pending?.kind === 'buy' ? go(s, 0, { type: 'buy', option: 'skip' }) : s;
    expect(s.turn).toBe(0);
    expect(s.pending?.kind).toBe('roll');
  });
  it.each([[30, 60], [100, 200], [120, 200]])('허준 기사회생: 누적 %i만 원을 내면 총 %i만 원을 받고 주사위 굴리기 단계가 유지된다', (paid, amount) => {
    const s0 = game(['heojun', 'kimgu']);
    s0.players[0].tollPaid = paid * MAN;
    expect(heojunRefund(s0, 0)).toBe(amount * MAN);
    const s = go(s0, 0, { type: 'skill' });
    expect(s.players.map(p => p.cash)).toEqual([(200 + amount) * MAN, 200 * MAN]);
    expect(s.events).toContainEqual(expect.objectContaining({
      type: 'skill', text: `기사회생! 낸 통행료 합계 ${paid}만 원 · 은행 지급액 +${amount}만 원`,
    }));
    expect(s.pending).toMatchObject({ kind: 'roll', actor: 0 });
    expect(s.players[0].ult).toBe(true);
    expect(act(s, 0, { type: 'skill' }).ok).toBe(false);
  });
  it('허준은 아직 낸 통행료가 없으면 기사회생을 쓸 수 없다', () => {
    const s = game(['heojun', 'kimgu']);
    expect(act(s, 0, { type: 'skill' })).toMatchObject({ ok: false, error: '아직 낸 통행료가 없어요.' });
  });
  it('첫 바퀴에 반값 쿠폰으로 실제 낸 통행료만 기존 합계에 더한다', () => {
    const s = game(['heojun', 'kimgu'], 0);
    s.owners[T.jeongmi] = { owner: 1, level: 2 };
    s.players[0].coupon = true;
    s.players[0].tollPaid = 10 * MAN;
    expect(act(s, 0, { type: 'skill' }).ok).toBe(false);
    const paid = roundMan(toll(s, T.jeongmi) / 2);
    const after = roll(s, 0, [1, 2]);
    expect(after.players[0].cash).toBe(200 * MAN - paid);
    expect(after.players[0].tollPaid).toBe(10 * MAN + paid);
    expect(heojunRefund(after, 0)).toBe(2 * (10 * MAN + paid));
    expect(heojunRefund(after, 1)).toBe(0);
  });
  it('이순신 명량: 통행료 대신 그만큼 받는다', () => {
    let s = edit(game(['sunsin', 'kimgu']), (c) => (c.owners[T.jeongmi] = { owner: 1, level: 2 }));
    s = roll(s, 0, [1, 2]);
    expect(s.pending?.kind).toBe('skillToll');
    const t = toll(s, T.jeongmi);
    s = go(s, 0, { type: 'skill' });
    expect(s.players[0].cash).toBe(200 * MAN + t);
    expect(s.players[1].cash).toBe(200 * MAN);
  });
  it('유관순 만세 행진: 지나온 빈 땅에 60% 할인 적용', () => {
    let s = go(edit(game(['gwansun', 'kimgu']), (c) => (c.forced = [[3, 2]])), 0, { type: 'skill' });
    expect(s.pending?.kind).toBe('march');
    if (s.pending?.kind !== 'march') return;
    expect(s.pending.tiles).toEqual([T.daehoji, T.anguk, T.jeongmi]);
    s = go(s, 0, { type: 'march', tiles: [T.daehoji, T.anguk] });
    expect(s.owners[T.anguk]?.owner).toBe(0);
    expect(s.players[0].cash).toBe(200 * MAN - 4 * MAN - 10 * MAN);
    expect(s.pending?.kind).toBe('buy'); // 도착 칸(우강면)은 보통대로
  });
  it('지기삼사로 고른 명소만 반값에 사고 다음 굴림에는 혜택이 남지 않는다', () => {
    let s = game(['seondeok','kimgu']);
    s.players[0].cash=13*MAN;
    s=go(s,0,{type:'skill',sum:2});
    expect(s.pending).toMatchObject({kind:'buy',tile:T.anguk});
    s=go(s,0,{type:'buy',option:'land'});
    expect(s.players[0].cash).toBe(0);
    expect(s.players[0].foreseen).toBeUndefined();
    expect(s.pending).toMatchObject({kind:'roll',actor:0});
  });
  it('지기삼사의 반값은 땅에만 적용하고 한옥은 정상가로 짓는다', () => {
    let s = game(['seondeok', 'kimgu']);
    s=go(s,0,{type:'skill',sum:3});
    s=go(s,0,{type:'buy',option:'house'});
    expect(s.owners[T.jeongmi]).toEqual({owner:0,level:1});
    expect(s.players[0].cash).toBe(194*MAN); // 매입 6→3, 한옥 3
    expect(s.players[0].foreseen).toBeUndefined();
  });
  it('독립자금은 상대 보유액을 초과하거나 음수 잔고를 만들지 않는다', () => {
    const s = game(['kimgu','sejong','heojun']);
    s.players[1].cash=2*MAN;
    s.players[2].cash=0;
    expect(go(s,0,{type:'skill'}).players.map(p=>p.cash)).toEqual([202*MAN,0,0]);
  });
  it('선덕여왕 지기삼사: 주사위 합을 정하고 한 번 더', () => {
    let s = go(game(['seondeok', 'kimgu']), 0, { type: 'skill', sum: 5 });
    expect(s.players[0].pos).toBe(T.ugang);
    s = go(s, 0, { type: 'buy', option: 'skip' });
    expect(s.turn).toBe(0);
    expect(s.pending?.kind).toBe('roll');
  });
});

describe('늘 켜진 기술', () => {
  it('선덕여왕 첨성대: 찬스 카드 3장 중 고른다', () => {
    let s = roll(stackDeck(game(['seondeok', 'kimgu']), 2), 0, [1, 3]);
    expect(s.pending?.kind).toBe('chancePick');
    if (s.pending?.kind !== 'chancePick') return;
    expect(s.pending.cards).toHaveLength(3);
    s = go(s, 0, { type: 'card', card: 2 });
    expect(s.players[0].cash).toBe(210 * MAN);
  });
  it('김정호: 여행 칸에서 공짜로 바로 떠난다', () => {
    let s = edit(game(['jeongho', 'kimgu']), (c) => (c.players[0].pos = T.travel - 3));
    s = roll(s, 0, [1, 2]);
    expect(s.pending).toMatchObject({ kind: 'travel', actor: 0, now: true });
    s = go(s, 0, { type: 'pick', tile: T.ugang });
    expect(s.players[0].cash).toBe(220 * MAN); // 출발 지나 월급, 여행비 없음
  });
  it('세종: 세금 칸에서 세금을 내지 않는다', () => {
    let s = edit(game(['sejong', 'kimgu']), (c) => {
      c.players[0].pos = T.tax - 3;
      c.owners[T.dj1] = { owner: 0, level: 3 };
    });
    s = roll(s, 0, [1, 2]);
    expect(s.players[0].cash).toBe(200 * MAN);
  });
  it('신사임당: 월급 5만 원 더', () => {
    const s = roll(edit(game(['saimdang', 'kimgu']), (c) => (c.players[0].pos = 34)), 0, [1, 2]);
    expect(s.players[0].cash).toBe(225 * MAN);
  });
  it('김구: 파산할 처지면 한 번 성금을 받는다', () => {
    let s = edit(game(['kimgu', 'sejong']), (c) => {
      c.players[0].cash = 7 * MAN;
      c.owners[T.jeongmi] = { owner: 1, level: 2 };
    });
    s = roll(s, 0, [1, 2]);
    expect(s.players[0].alive).toBe(true);
    expect(s.players[0].rescued).toBe(true);
    expect(s.players[0].cash).toBe(2 * MAN);
  });
  it('이순신: 바닷가 땅은 흥정 창이 안 뜬다', () => {
    let s = edit(game(['kimgu', 'sunsin']), (c) => {
      c.players[0].pos = T.janggo - 3;
      c.owners[T.janggo] = { owner: 1, level: 0 };
      c.players[0].ult = true;
    });
    s = roll(s, 0, [1, 2]);
    expect(s.pending?.kind).not.toBe('tradeOffer');
  });
});

describe('기술 발동 경계', () => {
  it('장영실의 홀짝 조절이 기본 30%와 45% 사이에서만 더 적용된다', () => {
    // 게이지를 반대로 바꿔도 주사위가 같으면 조절이 발동하지 않은 것이다.
    for (const char of ['yeongsil','sejong']) {
      const s = game([char,'kimgu']);
      for (let seed=0;seed<100;seed++) {
        s.rng = seed;
        const odd = go(s,0,{type:'roll',gauge:.1}).dice!;
        const even = go(s,0,{type:'roll',gauge:.9}).dice!;
        if (new Rng(seed).float() < (char === 'yeongsil' ? .45 : .30)) {
          expect((odd[0]+odd[1])%2).toBe(1);
          expect((even[0]+even[1])%2).toBe(0);
        } else expect(odd).toEqual(even);
      }
    }
  });
  it('김정호 AI는 무료 여행에 여행비를 떼지 않고 출발 통과 월급도 고려한다', () => {
    const s = game(['jeongho','kimgu']);
    s.players[0].pos = T.travel - 3;
    s.players[0].cash = 15 * MAN;
    const landed = roll(s, 0, [1,2]);
    const choice = botAction(landed, 0);
    expect(choice).toEqual({type:'pick',tile:T.jeongmi});
    const next = go(landed, 0, choice);
    expect(next.players[0].cash).toBe(35 * MAN);
    expect(next.pending?.kind).toBe('buy');
    landed.players[0].cash = 0;
    expect(botAction(landed,0)).toEqual({type:'pick',tile:0});
  });
  it('세 번째 더블로 무인도에 가면 유관순의 행진이 다음 차례로 넘어가지 않는다', () => {
    const s = game(['gwansun','kimgu']);
    s.players[0].doubles = 2;
    s.forced = [[2,2]];
    const next = go(s,0,{type:'skill'});
    expect(next.players[0]).toMatchObject({ult:true,march:false,island:R.ISLAND_TURNS});
  });
  it('유관순은 무인도에서 자기 차례마다 남은 플레이어별로 3만 원씩 받는다', () => {
    const s = game(['sejong','gwansun','kimgu']);
    s.players[1].island = 1;
    s.players[1].pos = T.island;
    const next = go(roll(s,0,[1,2]),0,{type:'buy',option:'skip'});
    expect(next.players.map(p=>p.cash)).toEqual([197*MAN,206*MAN,197*MAN]);
  });
  it('허준은 무인도에서 한 차례 덜 쉬고 안개와 매운 고추를 무시한다', () => {
    const s = game(['heojun','sejong']);
    expect(roll(s,0,[4,5]).players[0].island).toBe(R.ISLAND_TURNS-1);
    for (const card of [9,15]) {
      const next = roll(stackDeck(s,card),0,[1,3]);
      expect(next.players[0]).toMatchObject({oneDie:false,skip:0});
      expect(next.events.some(e=>e.type==='skill' && e.char==='heojun' && !e.ult)).toBe(true);
    }
  });
  it('이순신의 바닷가 건물은 태풍에도 유지된다', () => {
    const s = game(['sunsin','kimgu']);
    s.owners[T.janggo] = {owner:0,level:2};
    expect(roll(stackDeck(s,11),0,[1,3]).owners[T.janggo]?.level).toBe(2);
  });
});

describe('AI', () => {
  it('9명 모두 AI가 끝까지 막힘 없이 둔다 (수준 1~4)', () => {
    const ids = ['sejong', 'sunsin', 'yeongsil', 'heojun', 'jeongho', 'kimgu', 'gwansun', 'saimdang', 'seondeok'];
    for (let g = 0; g < 36; g += 1) {
      const chars = [0, 1, 2, 3].map((k) => ids[(g + k * 2) % 9]);
      let s = createGame(chars.map((c, i) => ({ id: `p${i}`, name: c, bot: true, char: c })), { seed: g + 1, turnLimit: 20 });
      let steps = 0;
      while (!s.winner) {
        const seat = s.pending!.actor;
        const r = act(s, seat, botAction(s, seat, ((g % 4) + 1) as 1 | 2 | 3 | 4));
        if (!r.ok) throw new Error(`${r.error} (${s.pending!.kind}, ${s.players[seat].char})`);
        s = r.state;
        if (++steps > 20000) throw new Error('끝나지 않아요');
      }
      expect(s.deck.length + s.discard.length + s.players.filter((p) => p.ticket).length + s.players.filter((p) => p.coupon).length).toBe(16);
    }
  });
});
