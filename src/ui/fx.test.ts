import { describe, expect, it, vi } from 'vitest';
import { CHARACTERS } from '../characters';
import { CHEERS, cheerFor } from '../cheers';
import { act, createGame } from '../engine/engine';
import type { Action, GameEvent, GameState, Level } from '../engine/types';
import { dangjin } from '../packs/dangjin';
import stages from '../packs/dangjin/stages.json';
import { eul } from './text';
import {
  BOT_CARD_MS,
  FOCUS_AT,
  PURCHASE_FOCUS_Y,
  ZOOM_SCALE,
  FxPrefs,
  HUMAN_CARD_MS,
  ZOOM_IN_S,
  ZOOM_OUT_S,
  arriveMs,
  cardHtml,
  cardInfo,
  holdsFor,
  intensity,
  layerHtml,
  planFx,
  purchaseBanner,
  purchaseMs,
  sparkSpecs,
  zoomCss,
  zoomFor,
} from './fx';
import { tilePct } from './board';

// 땅값은 시세를 따라 바뀐다. 규칙은 고정한 값으로 검사한다.
vi.mock('../packs/dangjin/market.json', () => import('../engine/fixtures/dangjin-market.json'));

const MAN = 10_000;
const T = { start: 0, jeongmi: 1, chance1: 4, ugang: 5, solmoe: 6, tax: 32, dj1: 34 };

function game(n = 2): GameState {
  const seats = Array.from({ length: n }, (_, i) => ({ id: `p${i}`, name: `사람${i + 1}`, bot: false }));
  return createGame(seats, { seed: 7, turnLimit: 20 });
}
const edit = (s: GameState, fn: (s: GameState) => void) => {
  const c = structuredClone(s);
  fn(c);
  return c;
};
function go(s: GameState, seat: number, a: Action): GameState {
  const r = act(s, seat, a);
  if (!r.ok) throw new Error(r.error);
  return r.state;
}
const roll = (s: GameState, dice: number[]) => go(edit(s, (c) => (c.forced = [dice])), s.turn, { type: 'roll' });

describe('도착 확대 자리', () => {
  it('32칸 모두 확대하면 그 칸이 같은 자리(가로 50%·세로 22%)에 온다', () => {
    for (let i = 0; i < 32; i += 1) {
      const z = zoomFor(i);
      const [px, py] = tilePct(i);
      expect(z.s * px + z.x).toBeCloseTo(FOCUS_AT.x, 5);
      expect(z.s * py + z.y).toBeCloseTo(FOCUS_AT.y, 5);
    }
  });
  it('원래 크기는 1배, 시간은 0.5~0.7초(확대)', () => {
    expect(zoomCss(null)).toContain('scale(1)');
    expect(zoomCss(zoomFor(5))).toContain('scale(2)');
    expect(ZOOM_IN_S).toBeGreaterThanOrEqual(0.5);
    expect(ZOOM_IN_S).toBeLessThanOrEqual(0.7);
    expect(ZOOM_OUT_S).toBeLessThanOrEqual(0.7);
  });
});

describe('어떤 연출을 할까 (planFx)', () => {
  it('땅에 도착하면 도착 연출, 고를 게 있으면 카드를 붙잡는다', () => {
    const s = roll(game(), [2, 3]); // 우강면
    expect(planFx(dangjin, s, s.events)).toMatchObject({ kind: 'arrive', tile: T.ugang, seat: 0, level: 0 });
    expect(holdsFor(s, T.ugang)).toBe(true);
    expect(holdsFor(s, T.solmoe)).toBe(false);
  });

  it('명소에 도착해도 도착 연출', () => {
    const s = roll(game(), [3, 3]); // 솔뫼성지
    expect(planFx(dangjin, s, s.events)).toMatchObject({ kind: 'arrive', tile: T.solmoe });
  });

  it('출발·세금 같은 규칙 칸과 찬스 카드가 나온 이동은 확대하지 않는다', () => {
    const toStart = roll(edit(game(), (c) => (c.players[0].pos = T.tax)), [1, 3]);
    expect(planFx(dangjin, toStart, toStart.events)).toBeNull();
    const toChance = roll(game(), [1, 3]);
    expect(toChance.events.some((e) => e.type === 'chance')).toBe(true);
    expect(planFx(dangjin, toChance, toChance.events)).toBeNull();
  });

  it('뒤로 가는 이동은 확대하지 않는다', () => {
    const s = roll(game(), [2, 3]);
    const ev: GameEvent[] = [{ type: 'move', seat: 0, from: 8, to: T.ugang, back: true }];
    expect(planFx(dangjin, s, ev)).toBeNull();
  });

  it('땅을 사면 구매 연출(단계 0), 땅+주택은 단계 1', () => {
    let s = roll(game(), [2, 3]);
    const bought = go(s, 0, { type: 'buy', option: 'land' });
    expect(planFx(dangjin, bought, bought.events)).toMatchObject({ kind: 'purchase', how: 'buy', tile: T.ugang, seat: 0, level: 0, seq: bought.seq });
    expect(holdsFor(bought, T.ugang)).toBe(false);
    s = roll(game(), [2, 3]);
    const house = go(s, 0, { type: 'buy', option: 'house' });
    expect(planFx(dangjin, house, house.events)).toMatchObject({ kind: 'purchase', level: 1 });
  });

  it('안 사고 넘기면 연출이 없고 붙잡던 카드는 풀린다', () => {
    const s = roll(game(), [2, 3]);
    const skipped = go(s, 0, { type: 'buy', option: 'skip' });
    expect(planFx(dangjin, skipped, skipped.events)).toBeNull();
    expect(holdsFor(skipped, T.ugang)).toBe(false);
  });

  it('건물을 지으면 구매 연출, 신도시는 단계 3', () => {
    const base = edit(game(), (c) => {
      c.owners[T.ugang] = { owner: 0, level: 2 };
      c.players[0].pos = 2;
      c.players[0].cash = 900 * MAN;
      c.players[0].laps = 1; // 한 바퀴를 돌아야 신도시를 지을 수 있다
    });
    const s = roll(base, [1, 2]); // 우강면(5)에 내 땅으로 도착 → 짓기 고르기
    expect(s.pending).toMatchObject({ kind: 'build', tile: T.ugang });
    const built = go(s, 0, { type: 'build', yes: true });
    expect(planFx(dangjin, built, built.events)).toMatchObject({ kind: 'purchase', how: 'build', level: 3 });
  });

  it('구매와 도착이 같이 오면 구매가 먼저', () => {
    const s = roll(game(), [2, 3]);
    const ev: GameEvent[] = [
      { type: 'move', seat: 0, from: 0, to: T.ugang },
      { type: 'buy', seat: 0, tile: T.ugang, level: 0 },
    ];
    expect(planFx(dangjin, s, ev)?.kind).toBe('purchase');
  });

  it('온라인: 보내고 받은 상태(JSON)로도 같은 연출이 정해진다', () => {
    const s = go(roll(game(), [2, 3]), 0, { type: 'buy', option: 'land' });
    const received = JSON.parse(JSON.stringify(s)) as GameState;
    expect(planFx(dangjin, received, received.events)).toEqual(planFx(dangjin, s, s.events));
  });
});

describe('시간과 크기', () => {
  it('AI는 약 1.2초, 사람은 조금 더', () => {
    expect(arriveMs(true)).toBe(BOT_CARD_MS);
    expect(BOT_CARD_MS).toBe(1200);
    expect(arriveMs(false)).toBe(HUMAN_CARD_MS);
  });

  it('건물 단계가 오를수록 연출이 커지고 길어진다', () => {
    const lv: Level[] = [0, 1, 2, 3];
    for (let i = 1; i < lv.length; i += 1) {
      const a = intensity(lv[i - 1]);
      const b = intensity(lv[i]);
      expect(b.sparks).toBeGreaterThanOrEqual(a.sparks);
      expect(b.bursts).toBeGreaterThanOrEqual(a.bursts);
      expect(b.shake).toBeGreaterThan(a.shake);
      expect(b.stampSize).toBeGreaterThan(a.stampSize);
      expect(b.confetti).toBeGreaterThanOrEqual(a.confetti);
      expect(purchaseMs(lv[i])).toBeGreaterThan(purchaseMs(lv[i - 1]));
    }
    expect(intensity(3).stamp).toBe('신도시!');
    expect(intensity(0).stamp).toBe('내 땅!');
  });

  it('명소를 키우면 도장에 한옥·아파트·신도시가 아니라 명소 단계 이름이 찍힌다', () => {
    expect(intensity(1, true).stamp).toBe('이름난 명소!');
    expect(intensity(2, true).stamp).toBe('대표 명소!');
    expect(intensity(3, true).stamp).toBe('랜드마크!');
    for (const lv of [1, 2, 3] as Level[]) expect(intensity(lv, true).stamp).not.toMatch(/한옥|아파트|신도시/);
    // 땅은 그대로, 연출 크기는 명소도 땅과 같다
    expect(intensity(1).stamp).toBe('한옥!');
    expect(intensity(2).stamp).toBe('아파트!');
    expect({ ...intensity(2, true), stamp: '' }).toEqual({ ...intensity(2), stamp: '' });
    expect(intensity(0, true).stamp).toBe(intensity(0).stamp);
  });

  it('빛 조각은 같은 사건이면 같은 모양, 단계가 오르면 더 많다', () => {
    const a = sparkSpecs(100, 0, '#c8322b');
    expect(sparkSpecs(100, 0, '#c8322b')).toEqual(a);
    expect(sparkSpecs(101, 0, '#c8322b')).not.toEqual(a);
    expect(a).toHaveLength(intensity(0).sparks);
    expect(sparkSpecs(100, 3, '#c8322b').length).toBeGreaterThan(a.length);
    expect(sparkSpecs(100, 2, '#c8322b').length).toBe(intensity(2).sparks + intensity(2).confetti);
  });

  it('연출 줄이기를 켜면 빛 조각과 도장 움직임이 없다', () => {
    const s = go(roll(game(), [2, 3]), 0, { type: 'buy', option: 'land' });
    const plan = planFx(dangjin, s, s.events)!;
    expect(layerHtml(plan, '#c8322b', false)).toContain('fx-spark');
    expect(layerHtml(plan, '#c8322b', false)).toContain('fx-stamp');
    const calm = layerHtml(plan, '#c8322b', true);
    expect(calm).not.toContain('fx-spark');
    expect(calm).not.toContain('fx-stamp');
    expect(calm).toContain('fx-gold');
  });
});

describe('연출 줄이기 설정', () => {
  it('직접 켜거나 기기가 움직임 줄이기를 쓰면 줄인다', () => {
    let sys = false;
    const p = new FxPrefs(() => sys);
    expect(p.reduced).toBe(false);
    sys = true;
    expect(p.reduced).toBe(true);
    sys = false;
    p.toggle();
    expect(p.reduced).toBe(true);
    p.toggle();
    expect(p.reduced).toBe(false);
  });
});

describe('소개 카드', () => {
  it('구매할 땅에 도착했을 때만 땅과 한옥 가격을 나란히 안내한다', () => {
    const s = game();
    s.pending = { kind: 'buy', actor: 0, tile: T.ugang };
    const html = cardHtml(cardInfo(dangjin, s, T.ugang));
    expect(html).toContain('땅+한옥');
    expect(html).toContain('땅만');
    expect(html).not.toContain('땅만 샀을 때');
    expect(cardInfo(dangjin, s, T.solmoe).purchase).toBeUndefined();
    s.pending = null;
    expect(cardInfo(dangjin, s, T.ugang).purchase).toBeUndefined();
  });

  it('빈 땅: 땅값·땅만 샀을 때 통행료·주인 없음', () => {
    const s = game();
    const c = cardInfo(dangjin, s, T.ugang);
    expect(c.name).toBe('우강면');
    expect(c.price).toBe(16 * MAN);
    expect(c.toll).toBe(3 * MAN);
    expect(c.owner).toBeNull();
    expect(c.intro.length).toBeGreaterThan(5);
  });

  it('명소 통행료는 명소 수 × 6만 원', () => {
    const s = edit(game(), (c) => (c.owners[T.solmoe] = { owner: 1, level: 0 }));
    const c = cardInfo(dangjin, s, T.solmoe);
    expect(c.toll).toBe(6 * MAN);
    expect(c.owner).toMatchObject({ seat: 1, name: '사람2', levelName: stages['솔뫼성지'][0] });
    expect(cardInfo(dangjin, game(), T.solmoe).toll).toBe(6 * MAN);
  });

  it('주인이 지은 건물에 따라 지금 통행료가 바뀐다', () => {
    const s = edit(game(), (c) => (c.owners[T.ugang] = { owner: 0, level: 2 }));
    const c = cardInfo(dangjin, s, T.ugang);
    expect(c.toll).toBe(16 * MAN * 1.5);
    expect(c.owner?.levelName).toBe('아파트');
  });

  it('카드 글에 지명·소개·땅값·통행료·주인이 모두 들어가고 닫기 단추가 있다', () => {
    const html = cardHtml(cardInfo(dangjin, game(), T.ugang), { arrivedName: '시하' });
    for (const w of ['우강면', '땅값', '통행료', '주인', '시하님이 도착', 'fxClose']) expect(html).toContain(w);
  });

  it('사람 이름의 꺾쇠가 글자로 그려진다 (스크립트 넣기 막기)', () => {
    const s = edit(game(), (c) => {
      c.players[0].name = '<b>x</b>';
      c.owners[T.ugang] = { owner: 0, level: 0 };
    });
    expect(cardHtml(cardInfo(dangjin, s, T.ugang))).not.toContain('<b>x</b>');
  });
});

describe('캐릭터 구매 멘트', () => {
  it('9명 모두 구매 멘트 4개 이상, 랜드마크 멘트 1개 이상', () => {
    for (const c of CHARACTERS) {
      expect(CHEERS[c.id], c.id).toBeTruthy();
      expect(CHEERS[c.id].buy.length, c.id).toBeGreaterThanOrEqual(4);
      expect(CHEERS[c.id].landmark.length, c.id).toBeGreaterThanOrEqual(1);
    }
    expect(Object.keys(CHEERS).sort()).toEqual(CHARACTERS.map((c) => c.id).sort());
  });

  it('같은 캐릭터 안에서 멘트가 겹치지 않고 너무 길지 않다', () => {
    for (const [id, set] of Object.entries(CHEERS)) {
      const all = [...set.buy, ...set.landmark];
      expect(new Set(all).size, id).toBe(all.length);
      for (const t of all) expect(t.length, t).toBeLessThanOrEqual(60);
    }
  });

  it('이순신의 대표 멘트가 있다', () => {
    expect(CHEERS.sunsin.buy).toContain('이 땅, 신에게는 아직 열두 척의 배가 있습니다… 아니, 이제 내 땅입니다!');
  });

  it('같은 씨앗이면 어느 화면에서나 같은 멘트', () => {
    expect(cheerFor('sunsin', 7)).toBe(cheerFor('sunsin', 7));
    expect(cheerFor('sunsin', -3)).toBeTruthy();
    expect(cheerFor('sunsin', 5, true)).toBe(CHEERS.sunsin.landmark[5 % CHEERS.sunsin.landmark.length]);
    expect(cheerFor(undefined, 2)).toBeTruthy();
  });
});

describe('구매 연출 글', () => {
  it('을/를이 받침에 맞게 붙는다', () => {
    expect(['땅', '주택', '아파트', '호텔', '랜드마크'].map(eul)).toEqual(['땅을', '주택을', '아파트를', '호텔을', '랜드마크를']);
  });
  it('샀을 때·지었을 때·신도시·흥정 문구', () => {
    const base = { kind: 'purchase' as const, tile: 5, seat: 0, seq: 1 };
    expect(purchaseBanner({ ...base, level: 0, how: 'buy' }, '시하')).toBe('🎉 시하님이 샀어요!');
    expect(purchaseBanner({ ...base, level: 1, how: 'buy' }, '시하')).toBe('🎉 시하님이 땅과 한옥을 샀어요!');
    expect(purchaseBanner({ ...base, level: 2, how: 'build' }, '시하')).toBe('🎉 시하님이 아파트를 지었어요!');
    expect(purchaseBanner({ ...base, level: 3, how: 'build' }, '시하')).toBe('🏙️ 시하님이 현대 신도시를 세웠어요!');
    expect(purchaseBanner({ ...base, level: 0, how: 'trade' }, '시하')).toContain('흥정');
  });
});

describe('고친 뒤: 확대 자리와 주인 표시', () => {
  it('구매·랜드마크 연출은 도착 확대보다 칸을 판 가운데 쪽에 둔다', () => {
    for (const i of [0, 8, 16, 24, 31]) {
      const arrive = zoomFor(i);
      const buy = zoomFor(i, ZOOM_SCALE, PURCHASE_FOCUS_Y);
      const [, py] = tilePct(i);
      expect(arrive.s * py + arrive.y).toBeCloseTo(FOCUS_AT.y, 5);
      expect(buy.s * py + buy.y).toBeCloseTo(PURCHASE_FOCUS_Y, 5);
      expect(PURCHASE_FOCUS_Y).toBeGreaterThan(FOCUS_AT.y);
    }
  });

  it('실제 게임: 땅·명소를 사면 카드에 산 사람이 주인으로 나온다', () => {
    let s = roll(game(), [2, 3]);
    s = go(s, 0, { type: 'buy', option: 'land' });
    const plan = planFx(dangjin, s, s.events)!;
    expect(plan.kind).toBe('purchase');
    expect(cardInfo(dangjin, s, plan.tile).owner).toMatchObject({ seat: 0, name: '사람1' });
  });

  it('실제 게임: 신도시를 세우면 주인은 그대로 그 사람이고 단계는 신도시', () => {
    const base = edit(game(), (c) => {
      c.owners[T.ugang] = { owner: 0, level: 2 };
      c.players[0].pos = 2;
      c.players[0].cash = 900 * MAN;
      c.players[0].laps = 1;
    });
    const s = go(roll(base, [1, 2]), 0, { type: 'build', yes: true });
    const plan = planFx(dangjin, s, s.events)!;
    expect(plan).toMatchObject({ kind: 'purchase', level: 3 });
    expect(cardInfo(dangjin, s, T.ugang).owner).toMatchObject({ seat: 0, levelName: '신도시' });
  });
});

describe('연출 칸과 소개 카드 칸이 같은가', () => {
  const attr = (html: string, sel: string) => {
    const m = html.match(new RegExp(`class="${sel}[^"]*"[^>]*data-tile="(\\d+)"|data-tile="(\\d+)"[^>]*class="${sel}`));
    return m ? Number(m[1] ?? m[2]) : null;
  };
  it('32칸 모두: 도장·금빛 테두리·도착 테두리의 칸 번호 = 소개 카드의 칸 번호, 카드 이름 = 그 칸 이름', () => {
    const s = game();
    for (let tile = 0; tile < 32; tile += 1) {
      const card = cardHtml(cardInfo(dangjin, s, tile));
      const cardTile = Number(card.match(/data-tile="(\d+)"/)![1]);
      expect(cardTile).toBe(tile);
      expect(card).toContain(`>${dangjin.tiles[tile].name}<`);
      for (const level of [0, 1, 2, 3] as const) {
        const buy = layerHtml({ kind: 'purchase', tile, seat: 0, level, seq: 1 }, '#f00', false);
        expect(attr(buy, 'fx-stamp')).toBe(tile);
        expect(attr(buy, 'fx-gold')).toBe(tile);
        const still = layerHtml({ kind: 'purchase', tile, seat: 0, level, seq: 1 }, '#f00', true);
        expect(attr(still, 'fx-gold')).toBe(tile);
      }
      const arrive = layerHtml({ kind: 'arrive', tile, seat: 0, level: 0, seq: 1 }, '#f00', false);
      expect(attr(arrive, 'fx-pulse')).toBe(tile);
    }
  });
  it('도장을 얹는 자리(.fx-at)는 그 칸 한가운데', () => {
    const s = game();
    void s;
    for (let tile = 0; tile < 32; tile += 1) {
      const buy = layerHtml({ kind: 'purchase', tile, seat: 0, level: 3, seq: 1 }, '#f00', false);
      const m = buy.match(/class="fx-at" style="left:([\d.]+)%;top:([\d.]+)%"/)!;
      const [px, py] = tilePct(tile);
      expect(Number(m[1])).toBeCloseTo(px, 2);
      expect(Number(m[2])).toBeCloseTo(py, 2);
    }
  });
});
