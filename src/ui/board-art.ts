import type { RegionPack, PackTile } from '../packs/types';
import { boardMatrix3d, gridOf, RING0, S, SLAB, TILE_H, TILE_PAD, tileRect, TURN_DEG, U, VIEW, WOOD } from './board';
import { shortName } from './board';

/**
 * 판 그림을 미리 그리는 화면 (게임 중에는 쓰지 않는다).
 * board.ts와 같은 원근 계산(matrix3d)으로 나무 판·단청 띠·지도·도톰한 칸을 진짜 3D로 쌓고,
 * scripts/render-board.mjs가 이 화면을 찍어 public/packs/<팩>/board.webp 로 저장한다.
 */

const R = 24; // 칸 모서리 둥글기
const STEP = 2.5; // 칸 옆면을 쌓는 간격

/** 아이콘 (선 그림). 칸 윗면에 인쇄된 그림처럼 들어간다 */
const ICON: Record<string, string> = {
  spot: `<svg viewBox="0 0 64 44"><path d="M4 16 Q32 2 60 16 L54 18 Q32 9 10 18Z" fill="#2e4a5a"/><rect x="14" y="18" width="36" height="5" fill="#b33a2e"/><rect x="17" y="23" width="5" height="17" fill="#8c3b26"/><rect x="42" y="23" width="5" height="17" fill="#8c3b26"/><rect x="24" y="25" width="16" height="15" fill="#f4e3c0" stroke="#8c3b26" stroke-width="2"/><rect x="6" y="40" width="52" height="4" rx="2" fill="#9a8a6a"/></svg>`,
  historic: `<svg viewBox="0 0 64 44"><path d="M2 15 Q32 0 62 15 L55 17 Q32 7 9 17Z" fill="#3a3a48"/><path d="M12 22 Q32 13 52 22 L48 23 Q32 17 16 23Z" fill="#3a3a48"/><rect x="15" y="17" width="34" height="5" fill="#2f7a6e"/><rect x="18" y="23" width="4" height="17" fill="#8c3b26"/><rect x="42" y="23" width="4" height="17" fill="#8c3b26"/><rect x="24" y="25" width="16" height="15" fill="#efe0bf" stroke="#8c3b26" stroke-width="2"/><rect x="6" y="40" width="52" height="4" rx="2" fill="#7d7464"/></svg>`,
  chance: `<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="29" fill="#7c4dcc"/><circle cx="32" cy="32" r="24" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/><text x="32" y="45" text-anchor="middle" font-size="38" font-family="Jua" fill="#fff">?</text></svg>`,
  tax: `<svg viewBox="0 0 64 64"><ellipse cx="32" cy="44" rx="22" ry="8" fill="#b8862f"/><rect x="10" y="30" width="44" height="14" fill="#d9a840"/><ellipse cx="32" cy="30" rx="22" ry="8" fill="#f2c95a"/><ellipse cx="32" cy="22" rx="18" ry="7" fill="#b8862f"/><rect x="14" y="12" width="36" height="10" fill="#d9a840"/><ellipse cx="32" cy="12" rx="18" ry="7" fill="#f6d77a"/><text x="32" y="16" text-anchor="middle" font-size="11" font-family="Jua" fill="#8a5d14">₩</text></svg>`,
  start: `<svg viewBox="0 0 120 70" style="transform:rotate(-76deg)"><path d="M8 26 H72 V8 L114 35 L72 62 V44 H8Z" fill="#e8553d" stroke="#fff" stroke-width="4" stroke-linejoin="round"/></svg>`,
  island: `<svg viewBox="0 0 120 80"><ellipse cx="60" cy="66" rx="54" ry="12" fill="#6fc3df"/><ellipse cx="60" cy="60" rx="36" ry="10" fill="#f3dc9b"/><path d="M60 60 Q58 36 66 18" stroke="#8a5a2b" stroke-width="5" fill="none"/><path d="M66 18 Q48 10 36 22 Q52 16 66 20 Q60 4 44 4 Q62 8 66 18 Q80 6 94 12 Q78 12 66 20 Q86 20 92 34 Q78 22 66 20" fill="#3f9b4f"/></svg>`,
  festival: `<svg viewBox="0 0 120 80"><path d="M6 46 Q30 30 60 42 Q90 54 114 36" stroke="#c69a5a" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M6 46 Q30 30 60 42 Q90 54 114 36" stroke="#8a6232" stroke-width="12" fill="none" stroke-dasharray="4 8" stroke-linecap="round"/><path d="M30 6 V40" stroke="#5b3a1a" stroke-width="3"/><path d="M30 8 L52 14 L30 22Z" fill="#e2453c"/><path d="M90 10 V46" stroke="#5b3a1a" stroke-width="3"/><path d="M90 12 L112 18 L90 26Z" fill="#2c6fd1"/></svg>`,
  travel: `<svg viewBox="0 0 120 80"><path d="M14 50 H104 L92 66 H28Z" fill="#2c5f8a"/><rect x="40" y="36" width="40" height="14" rx="3" fill="#f6f1e4"/><rect x="46" y="40" width="6" height="6" fill="#6fb6dc"/><rect x="57" y="40" width="6" height="6" fill="#6fb6dc"/><rect x="68" y="40" width="6" height="6" fill="#6fb6dc"/><rect x="56" y="22" width="8" height="14" fill="#d9453a"/><path d="M8 70 Q20 64 32 70 T56 70 T80 70 T104 70 T116 70" stroke="#6fc3df" stroke-width="4" fill="none"/></svg>`,
};

const CORNER: Record<string, { bg: string; ink: string; sub?: string }> = {
  start: { bg: 'linear-gradient(150deg,#fff3c8,#ffd977)', ink: '#8a3a12' },
  island: { bg: 'linear-gradient(150deg,#e6f6fb,#b9e2f0)', ink: '#1f5873', sub: '난지도' },
  festival: { bg: 'linear-gradient(150deg,#ffe6e0,#ffbfae)', ink: '#8e2a1d', sub: '기지시줄다리기' },
  travel: { bg: 'linear-gradient(150deg,#e9f1ff,#c3d6fb)', ink: '#22407a' },
};

/** 칸 윗면 그림 (평면 위에 인쇄된 글·그림). 글은 화면에서 수평이 되게 판을 돌린 만큼 되돌린다 */
function tileFace(pack: RegionPack, t: PackTile, i: number, w: number, h: number): string {
  const [gx, gy] = gridOf(i);
  const name = shortName(t.name);
  const price = t.price ? `<em>${t.price / 10_000}만</em>` : '';
  const spin = `transform:rotate(${-TURN_DEG}deg)`;
  if (t.kind === 'start' || t.kind === 'island' || t.kind === 'festival' || t.kind === 'travel') {
    const c = CORNER[t.kind];
    return `<div class="ba-face corner" style="background:${c.bg};--ink:${c.ink}"><div class="ba-txt" style="${spin}">${ICON[t.kind]}<b>${name.replace('축제', '축제')}</b>${c.sub ? `<i>${c.sub}</i>` : ''}</div></div>`;
  }
  // 색 띠는 판 가운데 쪽에 (진짜 보드게임처럼)
  const band = 0.24 * Math.min(w, h);
  const side = gx === 8 ? 'left' : gx === 0 ? 'right' : gy === 0 ? 'bottom' : 'top';
  const bandBox =
    side === 'left' || side === 'right'
      ? `${side}:0;top:0;width:${band}px;height:100%`
      : `${side}:0;left:0;height:${band}px;width:100%`;
  const pad =
    side === 'left' ? `padding-left:${band}px` : side === 'right' ? `padding-right:${band}px` : side === 'top' ? `padding-top:${band}px` : `padding-bottom:${band}px`;
  if (t.kind === 'land' && t.group !== undefined) {
    const col = pack.groups[t.group].color;
    return `<div class="ba-face land" style="${pad}"><span class="ba-band" style="${bandBox};background:${col}"></span><div class="ba-txt" style="${spin}"><b>${name}</b>${price}</div></div>`;
  }
  if (t.kind === 'spot') {
    const col = t.historic ? '#8c3b26' : '#2f7a6e';
    return `<div class="ba-face spot" style="${pad}"><span class="ba-band" style="${bandBox};background:${col}"></span><div class="ba-txt" style="${spin}">${t.historic ? ICON.historic : ICON.spot}<b>${name}</b>${price}</div></div>`;
  }
  if (t.kind === 'chance') {
    return `<div class="ba-face chance"><div class="ba-txt" style="${spin}">${ICON.chance}<b>찬스</b></div></div>`;
  }
  return `<div class="ba-face tax"><div class="ba-txt" style="${spin}">${ICON.tax}<b>${name}</b></div></div>`;
}

export function renderBoardArt(pack: RegionPack, base: string): string {
  const art = pack.art;
  const o = -WOOD;
  const big = S + 2 * WOOD;
  const inner0 = RING0 + 1.5 * U;
  const inner = 7 * U;
  const parts: string[] = [];
  const at = (x: number, y: number, w: number, h: number, z: number, cls: string, style = '', inner = '') =>
    `<div class="${cls}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;transform:translateZ(${z}px);${style}">${inner}</div>`;

  // 바닥 그림자 (빛은 왼쪽 위에서)
  parts.push(at(o + 40, o + 70, big, big, -SLAB - 2, 'ba-floor'));
  // 나무 판 옆면: 화면에서 보이는 앞면(+y)과 오른쪽 면(+x)
  parts.push(`<div class="ba-side front" style="left:${o}px;top:${S + WOOD}px;width:${big}px;height:${SLAB}px"></div>`);
  parts.push(`<div class="ba-side right" style="left:${S + WOOD}px;top:${o}px;width:${SLAB}px;height:${big}px"></div>`);
  // 나무 판 윗면 + 단청 띠
  parts.push(at(o, o, big, big, 0, 'ba-wood'));
  parts.push(
    at(0, 0, S, S, 0.6, 'ba-frame', art ? `background-image:url(${base}${art.frame})` : 'background:#f6efdf'),
  );
  // 가운데 지도 (살짝 파인 자리)
  parts.push(at(inner0 + 2, inner0 + 2, inner - 4, inner - 4, 1, 'ba-well'));
  parts.push(
    at(
      inner0 + 14,
      inner0 + 14,
      inner - 28,
      inner - 28,
      1.4,
      'ba-map',
      art ? `background-image:url(${base}${art.map})` : 'background:#bfe3a6',
    ),
  );
  // 칸: 그림자 → 옆면 층 → 윗면
  pack.tiles.forEach((t, i) => {
    const [x0, y0, x1, y1] = tileRect(i);
    const x = x0 + TILE_PAD;
    const y = y0 + TILE_PAD;
    const w = x1 - x0 - 2 * TILE_PAD;
    const h = y1 - y0 - 2 * TILE_PAD;
    parts.push(at(x + 10, y + 16, w, h, 1.8, 'ba-shadow'));
    for (let z = 2; z < TILE_H; z += STEP) {
      const k = (z - 2) / (TILE_H - 2);
      const l = Math.round(150 + 60 * k);
      parts.push(at(x, y, w, h, z, 'ba-layer', `background:rgb(${l + 40},${l + 12},${Math.round(l * 0.72)})`));
    }
    parts.push(at(x, y, w, h, TILE_H, 'ba-top', '', tileFace(pack, t, i, w, h)));
  });

  return `<div class="ba-stage" style="width:${VIEW.w}px;height:${VIEW.h}px">
  <div class="ba-plane" style="width:${S}px;height:${S}px;transform:${boardMatrix3d()}">${parts.join('')}</div>
</div>`;
}

/** 미리 그리는 화면의 스타일 (게임 css와 따로) */
export const BOARD_ART_CSS = `
body { margin: 0; background: transparent; }
.ba-stage { position: relative; overflow: hidden; }
.ba-plane { position: absolute; left: 0; top: 0; transform-origin: 0 0 0; transform-style: preserve-3d; }
.ba-plane > div { position: absolute; box-sizing: border-box; }
.ba-floor { border-radius: 60px; background: rgba(70, 45, 20, .55); filter: blur(46px); }
.ba-side.front { transform-origin: 50% 0; transform: rotateX(-90deg);
  background: repeating-linear-gradient(0deg, rgba(0,0,0,.07) 0 2px, transparent 2px 11px), linear-gradient(180deg, #8d5a2b, #6a401c 70%, #4f2f14); border-radius: 0 0 10px 10px; }
.ba-side.right { transform-origin: 0 50%; transform: rotateY(90deg);
  background: repeating-linear-gradient(90deg, rgba(0,0,0,.08) 0 2px, transparent 2px 11px), linear-gradient(90deg, #6d431f, #4f2f14 70%, #3e2410); border-radius: 0 10px 10px 0; }
.ba-wood { border-radius: 16px;
  background: repeating-linear-gradient(92deg, rgba(255,255,255,.06) 0 3px, rgba(0,0,0,.05) 3px 8px, transparent 8px 27px), linear-gradient(135deg, #c8904f, #ad713a 55%, #94602f);
  box-shadow: inset 0 0 0 4px rgba(255,235,200,.35), inset 10px 10px 18px rgba(255,230,190,.25), inset -14px -14px 22px rgba(60,30,10,.35); }
.ba-frame { background-size: 100% 100%; }
.ba-well { background: #2c3e46; border-radius: 10px; box-shadow: 0 0 0 6px rgba(120,80,40,.35); }
.ba-map { background-size: cover; background-position: center; border-radius: 6px;
  box-shadow: inset 0 0 0 3px rgba(255,255,255,.55), inset 16px 18px 30px rgba(0,0,0,.35); }
.ba-shadow { border-radius: ${R}px; background: rgba(70, 40, 10, .5); filter: blur(9px); }
.ba-layer { border-radius: ${R}px; }
.ba-top { border-radius: ${R}px; overflow: hidden;
  background: linear-gradient(155deg, #fffdf7, #f6ecd6 70%, #efe1c3);
  box-shadow: inset 0 0 0 2.5px rgba(196,160,104,.9), inset 5px 6px 0 rgba(255,255,255,.75), inset -6px -8px 14px rgba(150,105,45,.2); }
.ba-face { position: absolute; inset: 0; display: grid; place-items: center; box-sizing: border-box; font-family: 'Jua', sans-serif; color: #2f2a22; }
.ba-band { position: absolute; box-shadow: inset 0 0 0 2px rgba(255,255,255,.35); }
.ba-txt { display: flex; flex-direction: column; align-items: center; line-height: 1.05; text-align: center; }
.ba-txt b { font-weight: 400; font-size: 37px; letter-spacing: -0.04em; white-space: nowrap; }
.ba-txt em { font-style: normal; font-size: 27px; color: #7a5a2e; margin-top: 4px; }
.ba-txt i { font-style: normal; font-size: 25px; opacity: .8; white-space: nowrap; }
.ba-face.spot .ba-txt svg { width: 70px; height: 48px; margin-bottom: 2px; }
.ba-face.spot b { font-size: 33px; }
.ba-face.chance { background: linear-gradient(155deg, #f6f0ff, #e6dbfb); }
.ba-face.chance svg { width: 74px; height: 74px; }
.ba-face.chance b { color: #5a33a6; }
.ba-face.tax { background: linear-gradient(155deg, #f7f4ec, #e8e2d2); }
.ba-face.tax svg { width: 70px; height: 70px; }
.ba-face.corner { color: var(--ink); }
.ba-face.corner svg { width: 150px; height: 96px; }
.ba-face.corner b { font-size: 58px; }
`;
