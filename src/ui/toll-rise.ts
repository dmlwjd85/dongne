/* 증축 통행료 알림: 건물(또는 명소)을 올리면 통행료가 얼마에서 얼마로 오르는지 알려 준다.
 * 숫자는 모두 규칙 엔진의 toll()에서 받는다. 이 파일에는 통행료 규칙을 따로 두지 않는다
 * (같은 색 2배·축제 2배·막판 대축제 1.5배·명소 수까지 지금 판 그대로 들어간다). */
import { levelName, tileOf, toll, won } from '../engine/engine';
import type { GameEvent, GameState, Level } from '../engine/types';
import { esc } from './text';

export interface TollRise {
  tile: number;
  seat: number;
  /** 칸 이름 */
  name: string;
  /** 올리기 전·후 단계 이름 (예: 한옥 → 아파트) */
  fromName: string;
  toName: string;
  /** 올리기 전·후 통행료와 오른 만큼 (원) */
  before: number;
  after: number;
  diff: number;
}

/** 이 칸이 level 단계라면 지금 판에서 받는 통행료. 주인이 없으면 0 */
export function tollAtLevel(s: GameState, tile: number, level: Level): number {
  const own = s.owners[tile];
  if (!own) return 0;
  if (own.level === level) return toll(s, tile);
  const owners = s.owners.slice();
  owners[tile] = { ...own, level };
  return toll({ ...s, owners }, tile);
}

/** 고르기 전에 보여 줄 값: 지금 통행료와, level 단계로 올렸을 때 통행료 */
export function tollPreview(s: GameState, tile: number, level: Level): { before: number; after: number; diff: number } {
  const before = toll(s, tile);
  const after = tollAtLevel(s, tile, level);
  return { before, after, diff: after - before };
}

/**
 * 방금 행동(events)으로 증축된 칸마다 통행료가 얼마나 올랐나.
 * - 이미 내 것이던 칸의 단계가 오른 것만 센다. 새로 산 칸(땅+한옥 포함)은 증축이 아니다.
 * - 전·후 값은 둘 다 '행동이 끝난 판'에서 단계만 바꿔 계산한다. 그래야 같은 행동에서 턴이 넘어가
 *   막판 대축제가 시작돼도 증축으로 오른 만큼만 보인다.
 */
export function tollRises(prev: GameState, next: GameState, events: GameEvent[]): TollRise[] {
  const out: TollRise[] = [];
  const seen = new Set<number>();
  for (const e of events) {
    if (e.type !== 'build' || seen.has(e.tile)) continue;
    const was = prev.owners[e.tile];
    const now = next.owners[e.tile];
    if (!was || !now || was.owner !== e.seat || now.owner !== e.seat || now.level <= was.level) continue;
    seen.add(e.tile);
    const before = tollAtLevel(next, e.tile, was.level);
    const after = toll(next, e.tile);
    if (after <= before) continue;
    out.push({
      tile: e.tile,
      seat: e.seat,
      name: tileOf(next, e.tile).name,
      fromName: levelName(next, e.tile, was.level),
      toName: levelName(next, e.tile, now.level),
      before,
      after,
      diff: after - before,
    });
  }
  return out;
}

export interface GrowthInfo {
  /** 작은 금빛 글: 누가 무엇을 했나 */
  title: string;
  /** 땅과 한옥을 함께 샀으면 전 단계가 없다(fromName이 빈 글) */
  rows: TollRise[];
  face: string;
  color: string;
  /** 캐릭터의 한마디 */
  say?: string;
}

/**
 * 땅에 건물을 올린 순간의 얇은 띠(HTML): 칸 이름 · 단계 → 단계 · 통행료 전 → 후 · 오른 만큼 · 한마디.
 * 통행료 알림, 대사, 소개 카드를 따로 쌓으면 방금 지은 건물을 덮으므로 한 장으로 합쳤다.
 */
export function growthHtml({ title, rows, face, color, say }: GrowthInfo): string {
  const row = (r: TollRise) => {
    const step = r.fromName ? `${esc(r.fromName)} → ${esc(r.toName)}` : esc(r.toName);
    const num = r.fromName ? `<i>${won(r.before)}</i> → <strong>${won(r.after)}</strong> <em>+${won(r.diff)}</em>` : `<strong>${won(r.after)}</strong>`;
    return `<p><span class="tu-where"><b>${esc(r.name)}</b> ${step}</span><span class="tu-num"><small>통행료</small> ${num}</span></p>`;
  };
  return `<div class="growth" role="status" style="--c:${color}"><img src="${esc(face)}" alt=""><div><h4>${esc(title)}</h4>${rows.map(row).join('')}${say ? `<p class="tu-say">“${esc(say)}”</p>` : ''}</div></div>`;
}
