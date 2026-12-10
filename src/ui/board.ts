import { LEVEL_NAMES } from '../engine/rules';
import type { GameState } from '../engine/types';
import type { RegionPack } from '../packs/types';
import { charById } from '../characters';
import { esc, seatColor } from './text';

/**
 * 입체 나무 판. 32칸(모서리 4 + 변마다 7)을 코드로 그려서 칸 수가 늘 정확하다.
 * 판 평면(2048×2048, 판 그림 픽셀과 같은 단위) 위에 나무 판·단청 띠·가운데 지도·칸을 놓고,
 * 옆으로 TILT_Z만큼 돌리고 앞으로 눕혀(세로를 FLAT배) 화면에 그린다.
 * 각도는 선생님이 고른 8번 입체 판 그림에 맞췄다.
 */
const S = 2048; // 판 평면 한 변
const RING0 = 200; // 판 가장자리에서 칸 줄이 시작하는 자리 (단청 띠 안쪽)
const U = (S - 2 * RING0) / 10; // 보통 칸 너비 (모서리 칸은 1.5배)
const TILT_Z = (14 * Math.PI) / 180; // 옆으로 돌린 각도
const FLAT = 0.77; // 앞으로 눕힌 정도 (세로 줄임)
const SC = 0.36; // 판 평면 → 화면 크기
const THICK = 26; // 나무 판 두께 (화면 단위)
const WOOD = 44; // 단청 띠 바깥 나무 테두리
const COS = Math.cos(TILT_Z);
const SIN = Math.sin(TILT_Z);

/** 판 평면 좌표 → 화면 좌표 */
export function toScreen(px: number, py: number): [number, number] {
  const dx = px - S / 2;
  const dy = py - S / 2;
  return [(COS * dx - SIN * dy) * SC, (SIN * dx + COS * dy) * FLAT * SC];
}

const MATRIX = (() => {
  const a = COS * SC;
  const c = -SIN * SC;
  const b = SIN * FLAT * SC;
  const d = COS * FLAT * SC;
  return `matrix(${a} ${b} ${c} ${d} ${-(a + c) * (S / 2)} ${-(b + d) * (S / 2)})`;
})();

function boardCorners(m: number): [number, number][] {
  return [toScreen(-m, -m), toScreen(S + m, -m), toScreen(S + m, S + m), toScreen(-m, S + m)];
}

export const VIEW = (() => {
  const pts = boardCorners(WOOD);
  const xs = pts.map((p) => p[0]);
  const ys = pts.map((p) => p[1]);
  const x = Math.floor(Math.min(...xs)) - 8;
  const y = Math.floor(Math.min(...ys)) - 70; // 위쪽 칸의 말이 서 있을 자리
  return { x, y, w: Math.ceil(Math.max(...xs)) + 8 - x, h: Math.ceil(Math.max(...ys)) + THICK + 12 - y };
})();
/** 판과 같은 좌표계로 연출을 겹칠 때 쓰는 viewBox */
export const VIEW_BOX = `${VIEW.x} ${VIEW.y} ${VIEW.w} ${VIEW.h}`;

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

/** 격자 좌표 → 화면 좌표 */
export function project(x: number, y: number): [number, number] {
  return toScreen(plane(x), plane(y));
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

/** 칸 사각형(판 평면) */
function tileRect(i: number): [number, number, number, number] {
  const [gx, gy] = gridOf(i);
  const [x0, x1] = span(gx);
  const [y0, y1] = span(gy);
  return [x0, y0, x1, y1];
}

/** 칸 윗면 네 꼭짓점을 판 좌표계(VIEW)로. grow는 화면 단위로 바깥으로 넓히는 양 */
export function tileDiamond(i: number, grow = 0): string {
  const g = grow / SC;
  const [x0, y0, x1, y1] = tileRect(i);
  return [toScreen(x0 - g, y0 - g), toScreen(x1 + g, y0 - g), toScreen(x1 + g, y1 + g), toScreen(x0 - g, y1 + g)]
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
  const pts = (list: [number, number][]) => list.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(' ');
  const outer = boardCorners(WOOD);
  const side = outer.map(([x, y]) => [x, y + THICK] as [number, number]);
  const inner0 = RING0 + 1.5 * U;
  const inner = 7 * U;
  const tiles: string[] = [];
  pack.tiles.forEach((t, i) => {
    const [x0, y0, x1, y1] = tileRect(i);
    const pad = 7;
    const w = x1 - x0 - pad * 2;
    const h = y1 - y0 - pad * 2;
    const hot = opts.highlight === i ? ' hot' : '';
    const fest = s?.festival === i ? ' fest' : '';
    const fill = t.kind === 'land' ? '#fbf6ea' : tileColor(pack, i);
    let strip = '';
    if (t.kind === 'land' && t.group !== undefined) {
      const c = pack.groups[t.group].color;
      const [gx, gy] = gridOf(i);
      const sw = 0.3 * U;
      const r =
        gx === 8 ? [x0 + pad, y0 + pad, sw, h] : gx === 0 ? [x1 - pad - sw, y0 + pad, sw, h] : gy === 0 ? [x0 + pad, y1 - pad - sw, w, sw] : [x0 + pad, y0 + pad, w, sw];
      strip = `<rect x="${r[0]}" y="${r[1]}" width="${r[2]}" height="${r[3]}" rx="10" fill="${c}"/>`;
    }
    tiles.push(
      `<g class="tile${hot}${fest}" data-tile="${i}"><rect x="${x0 + pad}" y="${y0 + pad + 12}" width="${w}" height="${h}" rx="22" fill="#a9773f"/><rect class="top" x="${x0 + pad}" y="${y0 + pad}" width="${w}" height="${h}" rx="22" fill="${fill}"/>${strip}</g>`,
    );
  });
  const frame = art
    ? `<image href="${base}${art.frame}" x="0" y="0" width="${S}" height="${S}" preserveAspectRatio="none"/>`
    : `<rect x="0" y="0" width="${S}" height="${S}" fill="#f6efdf"/>`;
  const map = art
    ? `<image href="${base}${art.map}" x="${inner0 + 10}" y="${inner0 + 10}" width="${inner - 20}" height="${inner - 20}" preserveAspectRatio="xMidYMid slice"/>`
    : `<rect class="plaza" x="${inner0 + 10}" y="${inner0 + 10}" width="${inner - 20}" height="${inner - 20}"/>`;
  const svg = `<svg viewBox="${VIEW_BOX}" aria-hidden="true">
    <ellipse cx="${(outer[0][0] + outer[2][0]) / 2 + 10}" cy="${outer[2][1] + THICK - 40}" rx="${VIEW.w * 0.42}" ry="26" fill="rgba(60,40,20,.10)"/>
    <polygon points="${pts(side)}" fill="#7a4e24"/>
    <polygon points="${pts([outer[2], outer[3], side[3], side[2]])}" fill="#8a5a2b"/>
    <polygon points="${pts([outer[1], outer[2], side[2], side[1]])}" fill="#6b431e"/>
    <g transform="${MATRIX}">
      <rect x="${-WOOD}" y="${-WOOD}" width="${S + WOOD * 2}" height="${S + WOOD * 2}" rx="26" fill="#b07a42" stroke="#7a4e24" stroke-width="6"/>
      ${frame}
      <rect x="${inner0 + 4}" y="${inner0 + 4}" width="${inner - 8}" height="${inner - 8}" fill="#2f4a5c"/>
      ${map}
      ${tiles.join('')}
    </g>
  </svg>`;
  const labels: string[] = [];
  pack.tiles.forEach((t, i) => {
    const [cx, cy] = tileCenter(i);
    const own = s?.owners[i];
    const price = t.price ? `<small>${t.price / 10_000}만</small>` : '';
    const ownTag = own
      ? `<b class="own" style="--c:${seatColor(s?.players[own.owner]?.char, own.owner)}">${t.kind === 'land' ? LEVEL_NAMES[own.level] : '명소'}</b>`
      : '';
    const fest = s?.festival === i ? '<b class="festtag">축제 ×2</b>' : '';
    labels.push(
      `<div class="tl k-${t.kind}${own ? ' owned' : ''}${own && own.level === 4 ? ' lm' : ''}" style="${pct(cx, cy)}" data-tile="${i}"><span>${esc(shortName(t.name))}</span>${price}${ownTag}${fest}</div>`,
    );
  });
  const tokens: string[] = [];
  if (s) {
    s.players.forEach((p, k) => {
      if (!p.alive) return;
      const [cx, cy] = tileCenter(p.pos);
      const dx = (k - (s.players.length - 1) / 2) * 11;
      const away = opts.away?.includes(k) ? ' away' : '';
      const cur = s.turn === k && !s.winner ? ' cur' : '';
      const ch = charById(p.char);
      const hop = opts.hop?.includes(k) ? ' hop' : '';
      tokens.push(
        `<div class="token${cur}${away}${hop}" data-dir="${tokenDir(p.pos)}" data-char="${esc(p.char ?? '')}" style="${pct(cx + dx, cy - 12)};--c:${seatColor(p.char, k)}" title="${esc(ch ? `${p.name} · ${ch.name}` : p.name)}">${esc(ch ? ch.short : p.name.slice(0, 1))}</div>`,
      );
    });
  }
  return `<div class="board" style="aspect-ratio:${VIEW.w} / ${VIEW.h};width:min(100%, calc((100dvh - var(--board-top, 120px)) * ${(VIEW.w / VIEW.h).toFixed(4)}));margin-inline:auto">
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
