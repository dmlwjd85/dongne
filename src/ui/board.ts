import { LEVEL_NAMES } from '../engine/rules';
import type { GameState } from '../engine/types';
import type { RegionPack } from '../packs/types';
import { charById } from '../characters';
import { esc, seatColor } from './text';

/**
 * 입체 나무 판. 32칸(모서리 4 + 변마다 7)을 코드로 자리 잡아 칸 수가 늘 정확하다.
 * 판 평면(2048×2048, 판 그림 픽셀과 같은 단위)을 옆으로 TURN만큼 돌리고 앞으로 TILT만큼 눕힌 뒤
 * 원근(앞은 크게, 뒤는 작게)을 넣어 화면에 그린다. 각도는 선생님이 고른 8번 입체 판 그림에 맞췄다.
 * 판 그림(나무 판·단청 띠·지도·도톰한 칸)은 같은 계산으로 미리 그려 둔 그림(art.board)을 깔고,
 * 그 위에 소유·강조·말을 같은 계산으로 겹친다. 그림은 scripts/render-board.mjs로 다시 만든다.
 */
export const S = 2048; // 판 평면 한 변
export const RING0 = 200; // 판 가장자리에서 칸 줄이 시작하는 자리 (단청 띠 안쪽)
export const U = (S - 2 * RING0) / 10; // 보통 칸 너비 (모서리 칸은 1.5배)
export const TURN_DEG = 14; // 옆으로 돌린 각도
const TILT = (40 * Math.PI) / 180; // 위에서 내려다보다 앞으로 눕힌 각도
const DIST = 2.6 * S; // 눈과 판 사이 거리 (작을수록 원근이 세다)
const SC = 0.36; // 판 평면 → 화면 크기
export const TILE_H = 34; // 칸 두께 (판 평면 단위)
export const SLAB = 90; // 나무 판 두께 (판 평면 단위)
export const WOOD = 44; // 단청 띠 바깥 나무 테두리
export const TILE_PAD = 9; // 칸 사이 틈 절반
const COS = Math.cos((TURN_DEG * Math.PI) / 180);
const SIN = Math.sin((TURN_DEG * Math.PI) / 180);
const CT = Math.cos(TILT);
const ST = Math.sin(TILT);

/** 판 평면 좌표(+높이 z) → 화면 좌표 */
export function toScreen(px: number, py: number, z = 0): [number, number] {
  const x = px - S / 2;
  const y = py - S / 2;
  const x1 = COS * x - SIN * y;
  const y1 = SIN * x + COS * y;
  const w = 1 - (y1 * ST + z * CT) / DIST;
  return [(SC * x1) / w, (SC * (y1 * CT - z * ST)) / w];
}

function boardCorners(m: number, z = 0): [number, number][] {
  return [toScreen(-m, -m, z), toScreen(S + m, -m, z), toScreen(S + m, S + m, z), toScreen(-m, S + m, z)];
}

export const VIEW = (() => {
  const pts = [...boardCorners(WOOD), ...boardCorners(WOOD, -SLAB)];
  const xs = pts.map((p) => p[0]);
  const ys = pts.map((p) => p[1]);
  const x = Math.floor(Math.min(...xs)) - 14;
  const y = Math.floor(Math.min(...ys)) - 40; // 위쪽 칸의 말이 서 있을 자리
  return { x, y, w: Math.ceil(Math.max(...xs)) + 14 - x, h: Math.ceil(Math.max(...ys)) + 22 - y };
})();
/** 판과 같은 좌표계로 연출을 겹칠 때 쓰는 viewBox */
export const VIEW_BOX = `${VIEW.x} ${VIEW.y} ${VIEW.w} ${VIEW.h}`;

/**
 * 판 평면(px, py, z) → VIEW 왼쪽 위를 0으로 한 화면 좌표. toScreen과 똑같은 계산을 CSS matrix3d로.
 * 판 그림을 미리 그릴 때 쓴다. Z 줄은 앞뒤 순서(가까울수록 큼)만 정한다.
 */
export function boardMatrix3d(): string {
  const cx0 = -COS * (S / 2) + SIN * (S / 2);
  const cy0 = -SIN * (S / 2) - COS * (S / 2);
  const x1 = [COS, -SIN, 0, cx0];
  const y1 = [SIN, COS, 0, cy0];
  const z = [0, 0, 1, 0];
  const one = [0, 0, 0, 1];
  const d = y1.map((v, j) => v * ST + z[j] * CT);
  const W = one.map((v, j) => v - d[j] / DIST);
  const X = x1.map((v, j) => SC * v - VIEW.x * W[j]);
  const Y = y1.map((v, j) => SC * (v * CT - z[j] * ST) - VIEW.y * W[j]);
  const Z = d.map((v) => SC * v);
  const cols: number[] = [];
  for (let j = 0; j < 4; j++) cols.push(X[j], Y[j], Z[j], W[j]);
  return `matrix3d(${cols.map((v) => +v.toFixed(9)).join(',')})`;
}

/** 칸 번호 → 9×9 둘레 격자 (출발이 화면 가장 앞 모서리, 화면 기준 시계 반대 방향) */
export function gridOf(i: number): [number, number] {
  const side = Math.floor(i / 8);
  const k = i % 8;
  if (side === 0) return [8, 8 - k];
  if (side === 1) return [8 - k, 0];
  if (side === 2) return [0, k];
  return [k, 8];
}

/** 격자 한 줄(0~8)이 판 평면에서 차지하는 구간. 0과 8은 1.5배 넓은 모서리 */
function span(g: number): [number, number] {
  if (g <= 0) return [RING0, RING0 + 1.5 * U];
  if (g >= 8) return [RING0 + 8.5 * U, RING0 + 10 * U];
  const a = RING0 + 1.5 * U + (g - 1) * U;
  return [a, a + U];
}

/** 격자 좌표(소수 가능) → 판 평면 좌표 */
function plane(g: number): number {
  const knots = [0, 1, 7, 8].map((k) => {
    const [a, b] = span(k);
    return [k, (a + b) / 2];
  });
  const gg = Math.max(0, Math.min(8, g));
  for (let j = 0; j < knots.length - 1; j++) {
    const [g0, p0] = knots[j];
    const [g1, p1] = knots[j + 1];
    if (gg <= g1) return p0 + ((gg - g0) / (g1 - g0)) * (p1 - p0);
  }
  return knots[3][1];
}

/** 격자 좌표 → 화면 좌표 (칸 윗면 높이) */
export function project(x: number, y: number): [number, number] {
  return toScreen(plane(x), plane(y), TILE_H);
}

export function tileCenter(i: number): [number, number] {
  const [x, y] = gridOf(i);
  return project(x, y);
}

/** 칸 중심이 판 안에서 놓인 자리 (왼쪽·위쪽 %). 칸 위에 연출을 얹을 때 쓴다 */
export function tilePct(i: number): [number, number] {
  const [cx, cy] = tileCenter(i);
  return [((cx - VIEW.x) / VIEW.w) * 100, ((cy - VIEW.y) / VIEW.h) * 100];
}

/** 칸 안쪽(색 띠 쪽) 가장자리 가운데. 판 그림에 인쇄된 이름을 가리지 않게 소유 표시를 놓는 자리 */
export function tileEdge(i: number): [number, number] {
  const [gx, gy] = gridOf(i);
  const [x0, y0, x1, y1] = tileRect(i);
  const cx = (x0 + x1) / 2;
  const cy = (y0 + y1) / 2;
  const k = 0.42 * U;
  const [px, py] = gx === 8 ? [cx - k, cy] : gx === 0 ? [cx + k, cy] : gy === 0 ? [cx, cy + k] : [cx, cy - k];
  return toScreen(px, py, TILE_H);
}

/** 판 가운데(지도)가 칸의 어느 쪽에 있나: 화면 기준 l·r·t·b */
export function innerSide(i: number): 'l' | 'r' | 't' | 'b' {
  const [gx, gy] = gridOf(i);
  return gx === 8 ? 'l' : gx === 0 ? 'r' : gy === 0 ? 'b' : 't';
}

/** 칸 사각형(판 평면, 틈 포함) */
export function tileRect(i: number): [number, number, number, number] {
  const [gx, gy] = gridOf(i);
  const [x0, x1] = span(gx);
  const [y0, y1] = span(gy);
  return [x0, y0, x1, y1];
}

/** 칸 윗면 네 꼭짓점을 판 좌표계(VIEW)로. grow는 화면 단위로 바깥으로 넓히는 양 */
export function tileDiamond(i: number, grow = 0): string {
  const g = grow / SC - TILE_PAD;
  const [x0, y0, x1, y1] = tileRect(i);
  return [
    toScreen(x0 - g, y0 - g, TILE_H),
    toScreen(x1 + g, y0 - g, TILE_H),
    toScreen(x1 + g, y1 + g, TILE_H),
    toScreen(x0 - g, y1 + g, TILE_H),
  ]
    .map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`)
    .join(' ');
}

function pct(px: number, py: number): string {
  return `left:${(((px - VIEW.x) / VIEW.w) * 100).toFixed(3)}%;top:${(((py - VIEW.y) / VIEW.h) * 100).toFixed(3)}%`;
}

const KIND_COLOR: Record<string, string> = {
  start: '#fff1b8',
  island: '#fff1b8',
  festival: '#fff1b8',
  travel: '#fff1b8',
  spot: '#efe6d6',
  chance: '#e6ddf7',
  tax: '#e9e2d6',
};

export function tileColor(pack: RegionPack, i: number): string {
  const t = pack.tiles[i];
  if (t.kind === 'land' && t.group !== undefined) return pack.groups[t.group].color;
  return KIND_COLOR[t.kind] ?? '#eee';
}

export interface BoardOptions {
  highlight?: number | null;
  /** 방금 칸을 옮긴 자리 (통통 튀는 움직임) */
  hop?: number[];
  /** 끊겨서 AI가 대신 두는 자리 */
  away?: number[];
  /** 판 위(칸·말 위)에 얹는 연출 조각. 판과 같이 확대된다 */
  extra?: string;
}

export function renderBoard(pack: RegionPack, s: GameState | null, opts: BoardOptions = {}): string {
  const base = import.meta.env.BASE_URL ?? '/';
  const art = pack.art;
  const baked = !!art?.board;
  const tiles: string[] = [];
  pack.tiles.forEach((t, i) => {
    const hot = opts.highlight === i ? ' hot' : '';
    const fest = s?.festival === i ? ' fest' : '';
    const own = s?.owners[i];
    const c = own ? seatColor(s?.players[own.owner]?.char, own.owner) : '';
    const fill = baked ? '' : ` fill="${t.kind === 'land' ? '#fbf6ea' : tileColor(pack, i)}"`;
    tiles.push(
      `<g class="tile${hot}${fest}${own ? ' owned' : ''}" data-tile="${i}"${own ? ` style="--c:${c}"` : ''}><polygon class="top" points="${tileDiamond(i)}"${fill}/></g>`,
    );
  });
  const pts = (list: [number, number][]) => list.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(' ');
  const plain = baked
    ? ''
    : `<polygon points="${pts(boardCorners(WOOD, -SLAB))}" fill="#6b431e"/><polygon points="${pts(boardCorners(WOOD))}" fill="#f3e9d2" stroke="#8a5a2b" stroke-width="6"/>`;
  const img = baked ? `<img class="board-art" src="${base}${art!.board}" alt="" draggable="false"/>` : '';
  const svg = `<svg viewBox="${VIEW_BOX}" aria-hidden="true">${plain}${tiles.join('')}</svg>`;
  const labels: string[] = [];
  pack.tiles.forEach((t, i) => {
    const [cx, cy] = baked ? tileEdge(i) : tileCenter(i);
    const own = s?.owners[i];
    const price = t.price ? `<small>${t.price / 10_000}만</small>` : '';
    const ownTag = own
      ? `<b class="own" style="--c:${seatColor(s?.players[own.owner]?.char, own.owner)}">${t.kind === 'land' ? LEVEL_NAMES[own.level] : '명소'}</b>`
      : '';
    const fest = s?.festival === i ? '<b class="festtag">축제 ×2</b>' : '';
    const name = baked ? '' : `<span>${esc(shortName(t.name))}</span>${price}`;
    if (baked && !ownTag && !fest) return;
    labels.push(
      `<div class="tl k-${t.kind}${own ? ' owned' : ''}${own && own.level === 4 ? ' lm' : ''}"${baked ? ` data-in="${innerSide(i)}"` : ''} style="${pct(cx, cy)}" data-tile="${i}">${name}${ownTag}${fest}</div>`,
    );
  });
  const tokens: string[] = [];
  if (s) {
    s.players.forEach((p, k) => {
      if (!p.alive) return;
      const [cx, cy] = tileCenter(p.pos);
      const dx = (k - (s.players.length - 1) / 2) * 13;
      const away = opts.away?.includes(k) ? ' away' : '';
      const cur = s.turn === k && !s.winner ? ' cur' : '';
      const ch = charById(p.char);
      const hop = opts.hop?.includes(k) ? ' hop' : '';
      tokens.push(
        `<div class="token${cur}${away}${hop}" data-dir="${tokenDir(p.pos)}" data-char="${esc(p.char ?? '')}" style="${pct(cx + dx, cy - 4)};--c:${seatColor(p.char, k)}" title="${esc(ch ? `${p.name} · ${ch.name}` : p.name)}">${esc(ch ? ch.short : p.name.slice(0, 1))}</div>`,
      );
    });
  }
  return `<div class="board${baked ? ' baked' : ''}" style="aspect-ratio:${VIEW.w} / ${VIEW.h};width:min(100%, calc((100dvh - var(--board-top, 120px)) * ${(VIEW.w / VIEW.h).toFixed(4)}));margin-inline:auto">
    ${img}
    ${svg}
    ${labels.join('')}
    ${tokens.join('')}
    ${opts.extra ?? ''}
  </div>`;
}

/**
 * 말이 바라보는 방향 (쿼터뷰 네 방향). 출발에서 시계 반대 방향으로 판을 돈다.
 * 1변(0~7) 오른쪽 뒤로 · 2변(8~15) 왼쪽 뒤로 · 3변(16~23) 왼쪽 앞으로 · 4변(24~31) 오른쪽 앞으로
 */
export type TokenDir = 'back-left' | 'back-right' | 'front-right' | 'front-left';
export function tokenDir(pos: number): TokenDir {
  return (['back-right', 'back-left', 'front-left', 'front-right'] as const)[Math.floor((((pos % 32) + 32) % 32) / 8)];
}

export function shortName(name: string): string {
  return name.replace('(기지시줄다리기)', '').replace('(난지도)', '');
}
