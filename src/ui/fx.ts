import { landQuotes } from './land-offer';
import { cheerFor } from '../cheers';
import { charById } from '../characters';
import { baseToll, groupTollRate, hasGroup, levelName, toll, won, money } from '../engine/engine';
import * as R from '../engine/rules';
import type { GameEvent, GameState, Level } from '../engine/types';
import type { RegionPack } from '../packs/types';
import { tileDiamond, tilePct, VIEW_BOX } from './board';
import { esc, seatColor } from './text';

/**
 * 도착·구매 연출 (규칙은 건드리지 않고, 이미 동기화되는 판 상태의 `events` 만 보고 만든다).
 * 이 파일의 앞부분은 화면과 상관없는 계산이라 시험할 수 있다.
 */

// ---------------------------------------------------------------- 시간·크기 약속
export const ZOOM_SCALE = 2;
/** 확대되는 동안(초) */
export const ZOOM_IN_S = 0.6;
export const ZOOM_OUT_S = 0.45;
/** 말이 칸으로 통통 들어간 뒤 확대를 시작하는 시간(ms) */
export const ZOOM_DELAY_MS = 380;
/** 자동으로 넘어가는 소개 카드 시간(ms): AI 차례 / 사람이 고를 게 없을 때 */
export const BOT_CARD_MS = 1200;
export const HUMAN_CARD_MS = 1800;
/** 고르는 중에 소개 카드를 붙잡아 두는 최대 시간(ms). 이 안에 안 골라도 풀어 준다 */
export const HOLD_MAX_MS = 60_000;

// ---------------------------------------------------------------- 판 확대 자리
export interface Zoom {
  x: number;
  y: number;
  s: number;
}

/** 확대한 뒤 도착한 칸이 놓이는 자리 (판 가로 가운데, 세로 위쪽 22%). 소개 카드는 그 아래에 뜬다 */
/** 도착 확대: 위쪽 22% (소개 카드는 판 아래) · 구매·랜드마크 연출: 판 한가운데(48%) */
export const FOCUS_AT = { x: 50, y: 32 } as const;
export const PURCHASE_FOCUS_Y = 48;

/** 칸이 FOCUS_AT 자리에 오도록 판을 scale배 확대·이동 (transform-origin: 왼쪽 위 기준, % 단위) */
export function zoomFor(tile: number, scale = ZOOM_SCALE, focusY: number = FOCUS_AT.y): Zoom {
  const [px, py] = tilePct(tile);
  return { s: scale, x: FOCUS_AT.x - scale * px, y: focusY - scale * py };
}

export function zoomCss(z: Zoom | null): string {
  return z ? `translate(${z.x.toFixed(3)}%, ${z.y.toFixed(3)}%) scale(${z.s})` : 'translate(0%, 0%) scale(1)';
}

// ---------------------------------------------------------------- 무엇을 보여 줄까
export type FxKind = 'arrive' | 'purchase';
export type PurchaseHow = 'buy' | 'build' | 'trade';

export interface FxPlan {
  kind: FxKind;
  tile: number;
  /** 움직인 사람 / 산 사람 */
  seat: number;
  /** 샀거나 지은 단계 (도착이면 지금 단계, 주인 없으면 0) */
  level: Level;
  how?: PurchaseHow;
  /** 판 상태 번호 (모든 화면에서 같은 멘트·흩어짐을 고르는 씨앗) */
  seq: number;
}

/** 소개 카드를 보여 줄 칸인가 (땅과 명소만) */
export function hasCard(pack: RegionPack, tile: number): boolean {
  const k = pack.tiles[tile]?.kind;
  return k === 'land' || k === 'spot';
}

/**
 * 방금 행동의 사건에서 연출을 정한다.
 * - 샀거나 지었거나 흥정이 끝났으면 구매 연출 (도착보다 먼저)
 * - 찬스 카드가 같이 나온 이동은 카드 화면에 양보하고 도착 확대는 건너뛴다
 * - 뒤로 가기는 확대하지 않는다
 */
export function planFx(pack: RegionPack, s: GameState, events: GameEvent[]): FxPlan | null {
  for (let k = events.length - 1; k >= 0; k -= 1) {
    const e = events[k];
    if (e.type === 'buy' || e.type === 'build') {
      if (!hasCard(pack, e.tile)) continue;
      return { kind: 'purchase', tile: e.tile, seat: e.seat, level: e.level, how: e.type, seq: s.seq };
    }
    if (e.type === 'tradeDone') {
      if (!hasCard(pack, e.tile)) continue;
      return { kind: 'purchase', tile: e.tile, seat: e.seat, level: s.owners[e.tile]?.level ?? 0, how: 'trade', seq: s.seq };
    }
  }
  if (events.some((e) => e.type === 'chance')) return null;
  for (let k = events.length - 1; k >= 0; k -= 1) {
    const e = events[k];
    if (e.type !== 'move') continue;
    if (e.back || !hasCard(pack, e.to)) return null;
    return { kind: 'arrive', tile: e.to, seat: e.seat, level: s.owners[e.to]?.level ?? 0, seq: s.seq };
  }
  return null;
}

/** 그 칸에 대한 고르기(사기·짓기·흥정)가 아직 열려 있나 → 소개 카드를 붙잡아 둔다 */
export function holdsFor(s: GameState, tile: number): boolean {
  const p = s.pending;
  if (!p || s.winner) return false;
  switch (p.kind) {
    case 'buy':
    case 'build':
    case 'tradeOffer':
    case 'tradeOwner':
    case 'tradeBuyer':
      return p.tile === tile;
    default:
      return false;
  }
}

/** 자동으로 넘어가는 시간(ms) */
export function arriveMs(bot: boolean): number {
  return bot ? BOT_CARD_MS : HUMAN_CARD_MS;
}

/** 구매 연출이 보이는 시간(ms): 건물 단계가 오를수록 길게 */
export function purchaseMs(level: Level): number {
  return [2300, 2600, 3000, 4200][level];
}

// ---------------------------------------------------------------- 구매 연출 크기
export interface Intensity {
  /** 터지는 빛 조각 수 (한 번에) */
  sparks: number;
  /** 터지는 횟수 (폭죽이 연달아) */
  bursts: number;
  /** 화면 흔들림 세기(px). 0이면 안 흔들린다 */
  shake: number;
  confetti: number;
  /** 도장 글자 */
  stamp: string;
  /** 도장 크기(칸 너비 대비 배) */
  stampSize: number;
}

const STAMP = ['내 땅!', '한옥!', '아파트!', '신도시!'] as const;

/**
 * 도장 글자. 명소를 키웠을 때는 명소 단계 이름을 쓴다(이름난 명소·대표 명소·랜드마크).
 * 땅 이름(한옥·아파트·신도시)이 명소에 찍히지 않게 한다. 처음 살 때(0단계) 글자는 그대로다.
 */
export function stampText(level: Level, spot = false): string {
  return spot && level > 0 ? `${R.SPOT_LEVEL_NAMES[level]}!` : STAMP[level];
}

/** spot: 명소 칸이면 true (도장 글자만 달라지고 연출 크기는 같다) */
export function intensity(level: Level, spot = false): Intensity {
  return [
    { sparks: 14, bursts: 1, shake: 3, confetti: 0, stampSize: 1.0 },
    { sparks: 20, bursts: 1, shake: 4, confetti: 0, stampSize: 1.05 },
    { sparks: 32, bursts: 2, shake: 7, confetti: 12, stampSize: 1.25 },
    { sparks: 54, bursts: 3, shake: 11, confetti: 28, stampSize: 1.55 },
  ].map((v, i) => ({ ...v, stamp: stampText(i as Level, spot) }))[level];
}

/** 매번 같은 숫자열 (모든 화면에서 같은 모양으로 터지게) */
export function seeded(seed: number): () => number {
  let a = (Math.floor(seed) * 2654435761) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export interface Spark {
  /** 퍼져 나가는 거리(칸 너비 %가 아니라 판 너비의 cqw) */
  dx: number;
  dy: number;
  size: number;
  rot: number;
  delay: number;
  color: string;
  shape: 'star' | 'dot' | 'bar';
}

const GOLDS = ['#ffd54a', '#fff2a8', '#ffb300', '#ffffff', '#ff8a3d'];

export function sparkSpecs(seed: number, level: Level, accent: string): Spark[] {
  const it = intensity(level);
  const rnd = seeded(seed * 31 + level);
  const out: Spark[] = [];
  const per = Math.ceil(it.sparks / it.bursts);
  for (let b = 0; b < it.bursts; b += 1) {
    for (let k = 0; k < per; k += 1) {
      const a = ((k + rnd() * 0.8) / per) * Math.PI * 2;
      const d = 3.5 + rnd() * (5 + level * 1.6);
      out.push({
        dx: Math.cos(a) * d,
        dy: Math.sin(a) * d * 0.62 - 1.2,
        size: 0.9 + rnd() * (0.9 + level * 0.15),
        rot: Math.round(rnd() * 360),
        delay: b * 0.28 + rnd() * 0.08,
        color: rnd() < 0.2 ? accent : GOLDS[Math.floor(rnd() * GOLDS.length)],
        shape: rnd() < 0.55 ? 'star' : 'dot',
      });
    }
  }
  for (let k = 0; k < it.confetti; k += 1) {
    out.push({
      dx: (rnd() - 0.5) * 16,
      dy: 5 + rnd() * 9,
      size: 0.9 + rnd() * 0.8,
      rot: Math.round(rnd() * 720),
      delay: 0.2 + rnd() * 0.7,
      color: [accent, '#ffd54a', '#ff6b8b', '#5ec8ff', '#7be07b'][Math.floor(rnd() * 5)],
      shape: 'bar',
    });
  }
  return out;
}

/** 칸에 마침표를 찍는 멘트가 나갈 캐릭터와 글 */
export function cheerOf(s: GameState, plan: FxPlan): { char: string | undefined; name: string; text: string } {
  const p = s.players[plan.seat];
  const ch = charById(p?.char);
  return { char: p?.char, name: ch?.name ?? p?.name ?? '', text: cheerFor(p?.char, plan.seq + plan.tile, plan.level === R.TOP_LEVEL) };
}

// ---------------------------------------------------------------- 소개 카드 내용
export interface CardInfo {
  /** 칸 번호 (연출 칸과 카드 칸이 같은지 확인할 때 쓴다) */
  tile: number;
  name: string;
  kindLabel: string;
  intro: string;
  color: string;
  historic: boolean;
  price: number | null;
  /** 지금 이 칸 통행료 (주인이 있으면 지금 값, 없으면 땅만 샀을 때 값) */
  toll: number | null;
  tollNote: string;
  purchase?: ReturnType<typeof landQuotes>;
  owner: { seat: number; name: string; charName: string; levelName: string; color: string } | null;
}

export function cardInfo(pack: RegionPack, s: GameState, tile: number): CardInfo {
  const t = pack.tiles[tile];
  const own = s.owners[tile];
  const color = t.group !== undefined ? pack.groups[t.group].color : '#efe6d6';
  const price = t.price ?? null;
  let tollNow: number | null = null;
  let tollNote = '';
  if (price !== null) {
    if (own) {
      tollNow = toll(s, tile);
      tollNote = s.festival === tile ? '축제 중이라 2배' : t.kind === 'spot' ? `내 명소 수 × ${won(money(s, R.SPOT_TOLL))}${own.level ? ` × ${R.SPOT_TOLL_RATE[own.level]}배(${R.SPOT_LEVEL_NAMES[own.level]})` : ''}` : groupTollRate(s, tile) !== 1 ? `도심 ${groupTollRate(s, tile)}배` : '';
      if (!tollNote && t.group !== undefined && hasGroup(s, own.owner, t.group)) tollNote = '같은 색 독점 2배';
    } else {
      tollNow = baseToll(s, tile);
      tollNote = t.kind === 'spot' ? `산 사람의 명소 수 × ${won(money(s, R.SPOT_TOLL))}` : groupTollRate(s, tile) !== 1 ? `땅만 샀을 때 · 도심 ${groupTollRate(s, tile)}배` : '땅만 샀을 때';
    }
  }
  let owner: CardInfo['owner'] = null;
  if (own) {
    const pl = s.players[own.owner];
    owner = {
      seat: own.owner,
      name: pl?.name ?? '',
      charName: charById(pl?.char)?.name ?? '',
      levelName: levelName(s, tile, own.level),
      color: seatColor(pl?.char, own.owner),
    };
  }
  return {
    tile,
    name: t.name,
    kindLabel: t.kind === 'spot' ? '명소' : `땅 · ${t.group !== undefined ? pack.groups[t.group].name : ''}`,
    intro: t.intro ?? '',
    color,
    historic: !!t.historic,
    price,
    toll: tollNow,
    tollNote,
    purchase: !own && t.kind === 'land' && s.pending?.kind === 'buy' && s.pending.tile === tile
      ? landQuotes(s, tile) : undefined,
    owner,
  };
}

// ---------------------------------------------------------------- 화면 조각 (HTML 글)
export interface CardOpts {
  /** 구매 연출이면 산 사람 안내 줄 */
  banner?: string;
  /** 도착한 사람 */
  arrivedName?: string;
  /** 닫기 단추 */
  closable?: boolean;
  /** 고르는 중이라는 안내 */
  note?: string;
  /** 구매 연출이면 금빛 테두리가 반짝인다 */
  gold?: boolean;
}

export function cardHtml(info: CardInfo, o: CardOpts = {}): string {
  const row = (k: string, v: string, sub = '') => `<div><dt>${k}</dt><dd>${v}${sub ? `<small>${esc(sub)}</small>` : ''}</dd></div>`;
  const ownerLine = info.owner
    ? `<span class="fx-owner" style="--c:${info.owner.color}"><i></i>${esc(info.owner.name)}${info.owner.charName ? ` · ${esc(info.owner.charName)}` : ''} <em>${esc(info.owner.levelName)}</em></span>`
    : '<span class="fx-owner none">아직 주인이 없어요</span>';
  return `<div class="fx-card${info.historic ? ' old' : ''}${o.gold ? ' gold' : ''}" style="--c:${info.color}" role="dialog" aria-label="${esc(info.name)} 소개" data-act="fxClose" data-tile="${info.tile}">
    ${o.closable === false ? '' : '<button class="fx-x" data-act="fxClose" aria-label="소개 닫기">✕</button>'}
    ${o.arrivedName ? `<p class="fx-who">${esc(o.arrivedName)}님이 도착!</p>` : ''}
    ${o.banner ? `<p class="fx-banner">${o.banner}</p>` : ''}
    <div class="fx-head">
      <span class="fx-kind">${esc(info.kindLabel)}</span>
      <h4>${esc(info.name)}</h4>
      ${info.intro ? `<p class="fx-intro">${esc(info.intro)}</p>` : ''}
    </div>
    ${info.purchase ? `<dl class="fx-quotes">${info.purchase.map(q =>
      row(q.level ? '땅+한옥' : '땅만', won(q.price), '통행료 ' + won(q.rent))).join('')}</dl>` : `<dl>
      ${info.price !== null ? row('땅값', won(info.price)) : ''}
      ${info.toll !== null ? row('통행료', won(info.toll), info.tollNote) : ''}
      <div class="owner"><dt>주인</dt><dd>${ownerLine}</dd></div>
    </dl>`}
    ${o.note ? `<p class="fx-note">${esc(o.note)}</p>` : ''}
  </div>`;
}

export function bubbleHtml(char: string | undefined, name: string, text: string, color: string): string {
  const ch = charById(char);
  return `<div class="fx-bubble" style="--c:${color}" role="status"><b class="fx-face">${esc(ch?.short ?? name.slice(0, 1))}</b><p><strong>${esc(name)}</strong>${esc(text)}</p></div>`;
}

/** 판 위에 얹는 연출: 금빛 테두리, 반짝이, 도장 */
export function layerHtml(plan: FxPlan, color: string, reduced: boolean, elapsed = 0): string {
  // 연출이 이미 시작된 뒤에 화면을 다시 그려도 끊기지 않게, 지난 시간만큼 건너뛴 자리에서 이어서 움직인다
  const el = `--el:${Math.max(0, elapsed).toFixed(2)}s`;
  const [l, t] = tilePct(plan.tile);
  const at = `left:${l.toFixed(3)}%;top:${t.toFixed(3)}%`;
  if (plan.kind === 'arrive') {
    return `<div class="fx-layer arrive" style="${el}" data-tile="${plan.tile}" aria-hidden="true"><svg viewBox="${VIEW_BOX}"><polygon class="fx-pulse" points="${tileDiamond(plan.tile, 5)}" data-tile="${plan.tile}"/></svg></div>`;
  }
  const it = intensity(plan.level);
  const gold = `<svg viewBox="${VIEW_BOX}"><polygon class="fx-ring" points="${tileDiamond(plan.tile, 4)}"/><polygon class="fx-gold" points="${tileDiamond(plan.tile, 4)}" data-tile="${plan.tile}"/><polygon class="fx-gold2" points="${tileDiamond(plan.tile, 9)}"/></svg>`;
  if (reduced) return `<div class="fx-layer buy still" style="${el}" data-tile="${plan.tile}" aria-hidden="true">${gold}</div>`;
  const sparks = sparkSpecs(plan.seq + plan.tile, plan.level, color)
    .map(
      (p) =>
        `<i class="fx-spark ${p.shape}" style="--dx:${p.dx.toFixed(2)}cqw;--dy:${p.dy.toFixed(2)}cqw;--sz:${p.size.toFixed(2)}cqw;--r:${p.rot}deg;--t:${p.delay.toFixed(2)}s;--k:${p.color}"></i>`,
    )
    .join('');
  return `<div class="fx-layer buy lv${plan.level}" style="${el}" data-tile="${plan.tile}" aria-hidden="true">${gold}<div class="fx-at" style="${at}">${sparks}<span class="fx-stamp" style="--c:${color};--z:${it.stampSize}" data-tile="${plan.tile}">${esc(it.stamp)}</span></div></div>`;
}

/** 받침에 따라 을/를 (건물 이름 뒤에 붙인다) */
export function eulReul(word: string): string {
  const c = word.charCodeAt(word.length - 1);
  if (c < 0xac00 || c > 0xd7a3) return `${word}을(를)`;
  return `${word}${(c - 0xac00) % 28 === 0 ? '를' : '을'}`;
}

/** 구매 연출 카드 위쪽 한 줄 */
export function purchaseBanner(plan: FxPlan, who: string, spot = false): string {
  const lvName = R.LEVEL_NAMES[plan.level];
  let what: string;
  if (plan.how === 'trade') what = '흥정으로 땅을 샀어요';
  else if (spot && plan.how === 'build') what = `명소를 ${R.SPOT_LEVEL_NAMES[plan.level]}로 키웠어요`;
  else if (plan.how === 'build') what = plan.level === R.TOP_LEVEL ? '현대 신도시를 세웠어요' : `${eulReul(lvName)} 지었어요`;
  else what = plan.level > 0 ? '땅과 한옥을 샀어요' : '샀어요';
  return `${plan.level === R.TOP_LEVEL ? '🏙️' : '🎉'} ${who}님이 ${what}!`;
}

// ---------------------------------------------------------------- 연출 줄이기 설정
const KEY = 'dongne-reduce-fx';

export class FxPrefs {
  /** 선생님·학생이 설정에서 직접 켠 '연출 줄이기' */
  user: boolean;

  constructor(private media: () => boolean = systemReduces) {
    let v: string | null = null;
    try {
      v = localStorage.getItem(KEY);
    } catch {
      /* */
    }
    this.user = v === 'on';
  }

  /** 기기의 '움직임 줄이기' 설정을 따르거나 직접 켰으면 true */
  get reduced(): boolean {
    return this.user || this.media();
  }

  toggle() {
    this.user = !this.user;
    try {
      localStorage.setItem(KEY, this.user ? 'on' : 'off');
    } catch {
      /* */
    }
  }
}

export function systemReduces(): boolean {
  return typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
}
