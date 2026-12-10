import { LEVEL_NAMES } from '../engine/rules';
import type { GameState } from '../engine/types';
import type { RegionPack } from '../packs/types';
import { charById } from '../characters';
import { esc, seatColor } from './text';

/**
 * 쿼터뷰(비스듬히 내려다보는) 판.
 * 지금은 그림이 없어 단색 칸 + 칸 이름 글자만 쓰는 **임시** 판이다.
 * 그림이 오면 같은 자리(칸 중심 좌표)에 판·명소·건물 그림을 올린다.
 */
const W = 100; // 칸 마름모 너비
const H = 50; // 칸 마름모 높이
const D = 10; // 칸 두께
export const VIEW = { x: -470, y: -70, w: 940, h: 520 };

/** 칸 번호 → 9×9 둘레 격자 (출발이 아래 꼭짓점, 시계 반대 방향) */
export function gridOf(i: number): [number, number] {
  const side = Math.floor(i / 8);
  const k = i % 8;
  if (side === 0) return [8, 8 - k];
  if (side === 1) return [8 - k, 0];
  if (side === 2) return [0, k];
  return [k, 8];
}

export function project(x: number, y: number): [number, number] {
  return [((x - y) * W) / 2, ((x + y) * H) / 2];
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

/** 칸 윗면(마름모) 네 꼭짓점을 판 좌표계(VIEW)로 */
export function tileDiamond(i: number, grow = 0): string {
  const [cx, cy] = tileCenter(i);
  const w = W / 2 + grow;
  const h = H / 2 + grow / 2;
  return `${cx},${cy - h} ${cx + w},${cy} ${cx},${cy + h} ${cx - w},${cy}`;
}

function pct(px: number, py: number): string {
  return `left:${(((px - VIEW.x) / VIEW.w) * 100).toFixed(3)}%;top:${(((py - VIEW.y) / VIEW.h) * 100).toFixed(3)}%`;
}

function shade(hex: string, f: number): string {
  const n = parseInt(hex.slice(1), 16);
  const ch = (v: number) => Math.max(0, Math.min(255, Math.round(v * f)));
  return `rgb(${ch(n >> 16)},${ch((n >> 8) & 255)},${ch(n & 255)})`;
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
  const order = pack.tiles.map((_, i) => i).sort((a, b) => {
    const [ax, ay] = gridOf(a);
    const [bx, by] = gridOf(b);
    return ax + ay - (bx + by);
  });
  const polys: string[] = [];
  // 가운데 마당
  const corner = (x: number, y: number) => project(x, y).join(',');
  polys.push(
    `<polygon class="plaza" points="${corner(0.5, 0.5)} ${corner(7.5, 0.5)} ${corner(7.5, 7.5)} ${corner(0.5, 7.5)}" />`,
  );
  for (const i of order) {
    const [cx, cy] = tileCenter(i);
    const color = tileColor(pack, i);
    const top = `${cx},${cy - H / 2} ${cx + W / 2},${cy} ${cx},${cy + H / 2} ${cx - W / 2},${cy}`;
    const left = `${cx - W / 2},${cy} ${cx},${cy + H / 2} ${cx},${cy + H / 2 + D} ${cx - W / 2},${cy + D}`;
    const right = `${cx},${cy + H / 2} ${cx + W / 2},${cy} ${cx + W / 2},${cy + D} ${cx},${cy + H / 2 + D}`;
    const hot = opts.highlight === i ? ' hot' : '';
    const fest = s?.festival === i ? ' fest' : '';
    polys.push(
      `<g class="tile${hot}${fest}" data-tile="${i}"><polygon points="${left}" fill="${shade(color, 0.72)}"/><polygon points="${right}" fill="${shade(color, 0.85)}"/><polygon class="top" points="${top}" fill="${color}"/></g>`,
    );
  }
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
      const dx = (k - (s.players.length - 1) / 2) * 15;
      const away = opts.away?.includes(k) ? ' away' : '';
      const cur = s.turn === k && !s.winner ? ' cur' : '';
      const ch = charById(p.char);
      const hop = opts.hop?.includes(k) ? ' hop' : '';
      tokens.push(
        `<div class="token${cur}${away}${hop}" data-dir="${tokenDir(p.pos)}" data-char="${esc(p.char ?? '')}" style="${pct(cx + dx, cy - 30)};--c:${seatColor(p.char, k)}" title="${esc(ch ? `${p.name} · ${ch.name}` : p.name)}">${esc(ch ? ch.short : p.name.slice(0, 1))}</div>`,
      );
    });
  }
  const [mx, my] = project(4, 4);
  return `<div class="board">
    <svg viewBox="${VIEW.x} ${VIEW.y} ${VIEW.w} ${VIEW.h}" aria-hidden="true">${polys.join('')}</svg>
    <div class="board-title" style="${pct(mx, my - 18)}"><strong>동네방네</strong><span>${esc(pack.name)}</span><em>임시 판 (그림 준비 중)</em></div>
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
