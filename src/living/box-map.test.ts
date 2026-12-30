import { statSync } from 'node:fs';
import { beforeAll, describe, expect, it, vi } from 'vitest';
import { PACKS } from '../packs';
import { PACK_UI } from './packsel';

// 판 그림 모듈은 자바스크립트라 형을 여기서 적는다
type Point = [number, number];
type Sink = { k: number; x: number; y: number };
type Region = { c: Point; r: number; zone?: string; img?: string; box?: number[]; lift?: number; amb?: { pts?: Point[] } };
type Box = { rim: Point[]; floor: Point[]; map: Point[]; sink: Sink };
type BoxModule = {
  BOX_DEPTH: number;
  boxGeometry(tiles: unknown[], illustrated: boolean, depth?: number): Box;
  sinkPoint(sink: Sink, p: Point): Point;
  sinkRegions(regions: Record<string, Region>, sink: Sink, floor?: Point[]): Record<string, Region>;
  touches(spot: { l: number; t: number; r: number; b: number }, points: Point[]): boolean;
};
type Place = { left: number; top: number; w: number; h: number };
type PopModule = {
  popPlace(frame: { W: number; H: number; right?: number; above?: number; foot: Point; aspect: number }): Place;
  popAim(frame: { W: number; H: number; right?: number; above?: number; aspect: number }): Point;
};
type Layout = {
  layout36(geo: unknown, art: unknown, regions: unknown): { geo: { tiles: { q: Point[]; c: Point }[] }; regions: Record<string, Region> };
  wideButtons(tiles: unknown[]): unknown[];
  hasCityMap(id: string): boolean;
};
type Label = { k: string; label: string; size: number; x: number; y: number; width: number };
type LabelModule = { labelOf(k: string, region: Region, kind: string, text: string, mf: number): Label; spreadLabels(labels: Label[]): Label[] };
const modules = import.meta.glob(['./box-map.js', './pop-out.js', './dangjin36.js', './map-labels.js'], { eager: true });
const words = modules['./map-labels.js'] as LabelModule;
const box = modules['./box-map.js'] as BoxModule, pop = modules['./pop-out.js'] as PopModule, plan = modules['./dangjin36.js'] as Layout;
const boards = import.meta.glob(['./geo.js', './art.js', './regions.js', './cn/*.js']);
const maps = import.meta.glob<{ regions: Record<string, Region> }>('./*/map.json', { eager: true, import: 'default' });

type Page = { GEO: unknown; ART: unknown; REGIONS: unknown; PACKART: Record<string, { ART: unknown; REGIONS: unknown }> };
const page = {} as Page;
beforeAll(async () => {
  vi.stubGlobal('window', page);
  for (const load of Object.values(boards)) await load();
});
function board(id: string) {
  const dir = PACK_UI[id].img.split('/')[1];
  const art = page.PACKART.chungnam.ART;
  const regions = maps[`./${dir}/map.json`].regions;
  const copy = <T,>(value: T) => structuredClone(value);
  const made = plan.layout36(copy(page.GEO), copy(art), copy(regions));
  const tiles = plan.wideButtons(made.geo.tiles.map((t) => {
    const [tl, tr, br, bl] = t.q, half = (a: number, b: number) => (a - b) / 2;
    const u: Point = [half(tr[0] + br[0], tl[0] + bl[0]), half(tr[1] + br[1], tl[1] + bl[1])];
    const v: Point = [half(bl[0] + br[0], tl[0] + tr[0]), half(bl[1] + br[1], tl[1] + tr[1])];
    return { ...t, depth: 1, u, v, w: Math.hypot(...u), d: Math.hypot(...v) };
  }));
  return { tiles, regions: made.regions, illustrated: plan.hasCityMap(id) };
}
const inside = ([x, y]: Point, shape: Point[]) => shape.reduce((hit, [ax, ay], i) => {
  const [bx, by] = shape[(i + 1) % shape.length];
  return (ay > y) !== (by > y) && x < ((bx - ax) * (y - ay)) / (by - ay) + ax ? !hit : hit;
}, false);

describe('깊은 상자 판', () => {
  for (const id of Object.keys(PACKS)) it(`${id} 왼쪽 줄은 같은 경사를 유지하고 칸 사이 바닥이 드러나지 않는다`, () => {
    const {tiles} = board(id) as {tiles:{c:Point;v:Point;q:Point[]}[]};
    for (let i=19; i<26; i++) {
      const a=tiles[i], b=tiles[i+1];
      const dx=b.c[0]-a.c[0], dy=b.c[1]-a.c[1];
      expect(dx*a.v[1]-dy*a.v[0]).toBeCloseTo(0,6);
      expect(a.q[3][1]-b.q[0][1]).toBeGreaterThan(2);
      expect(a.q[2][1]-b.q[1][1]).toBeGreaterThan(2);
    }
  });

  it('시안의 절반 깊이로 들어간다', () => {
    expect(box.BOX_DEPTH).toBe(.5);
    const { tiles, illustrated } = board('dangjin');
    const wall = (depth: number) => { const g = box.boxGeometry(tiles, illustrated, depth); return g.floor[0][1] - g.rim[0][1]; };
    expect(wall(.5) / wall(1)).toBeGreaterThan(.44);
    expect(wall(.5) / wall(1)).toBeLessThan(.56);
  });

  for (const id of Object.keys(PACKS)) it(`${id} 지도와 도착 자리가 상자 바닥 안에 있다`, () => {
    const { tiles, regions, illustrated } = board(id);
    const g = box.boxGeometry(tiles, illustrated);
    expect(g.sink.k).toBeGreaterThan(.8);
    expect(g.sink.k).toBeLessThan(.92);
    // 위와 왼쪽 벽이 보여야 깊어 보인다
    expect(g.floor[0][1] - g.rim[0][1]).toBeGreaterThan(60);
    expect(g.floor[3][0] - g.rim[3][0]).toBeGreaterThan(30);
    const moved = box.sinkRegions(regions, g.sink, g.floor);
    expect(Object.keys(moved)).toEqual(Object.keys(regions));
    for (const [key, r] of Object.entries(moved)) {
      expect(inside(r.c, g.rim), `${id} ${key}`).toBe(true);
      expect(r.r).toBeLessThan(regions[key].r);
      if (r.zone) {
        expect(r.zone).toMatch(/^M.+Z$/);
        expect(r.zone.match(/[A-Z]/g)).toEqual(regions[key].zone?.match(/[A-Z]/g));
        // 점선이 상자 벽을 타고 오르지 않는다
        const points = r.zone.match(/-?[\d.]+,-?[\d.]+/g)?.map((p) => p.split(',').map(Number) as Point) ?? [];
        expect(points.every((p) => inside(p, g.floor)), `${id} ${key} 테두리`).toBe(true);
      }
      if (r.img && r.box) statSync(`public/${r.img}`);
    }
  });
});

describe('가운데 지도의 지명', () => {
  for (const [id, pack] of Object.entries(PACKS)) it(`${id} 지명 31개가 서로 겹치지 않고 제 그림 가까이에 있다`, () => {
    const { tiles, regions, illustrated } = board(id), ui = PACK_UI[id];
    const g = box.boxGeometry(tiles, illustrated), moved = box.sinkRegions(regions, g.sink, g.floor);
    const corners = ['start', 'island', 'festival', 'travel'];
    const made = Object.entries(moved).map(([k, r]) => {
      const tile = pack.tiles[Number(k)], n = corners.indexOf(tile.kind);
      const text = (n >= 0 && ui.mapNames[n]) || ui.shortNames?.[tile.name] || tile.name;
      return words.labelOf(k, r, tile.kind, text, 30);
    });
    const home = new Map(made.map((l) => [l.k, [l.x, l.y]]));
    const labels = words.spreadLabels(made);
    for (const [i, a] of labels.entries()) {
      for (const b of labels.slice(i + 1))
        expect(Math.abs(a.x - b.x) >= (a.width + b.width) / 2 || Math.abs(a.y - b.y) >= (a.size + b.size) * .55, `${a.label} ${b.label}`).toBe(true);
      const [x, y] = home.get(a.k)!;
      expect(Math.hypot(a.x - x, a.y - y), a.label).toBeLessThan(75);
    }
  });
});

describe('무인도 구덩이와 튀어나오는 인물 그림', () => {
  // 새 도시는 scripts/island-pit.py 를 돌린 뒤 여기에 넣는다. 그 전에는 예전 귀퉁이 그림이 나온다
  it('도시마다 구덩이 그림이 있다', () => {
    for (const id of Object.keys(PACK_UI))
      expect(statSync(`public/${PACK_UI[id].img}t/corner-9-pit.webp`).size, id).toBeGreaterThan(0);
  });

  it('아홉 인물 모두 그림과 그림자가 있다', () => {
    for (const who of ['sejong', 'sunsin', 'yeongsil', 'heojun', 'jeongho', 'kimgu', 'gwansun', 'saimdang', 'seondeok'])
      for (const tail of ['', '-s']) expect(statSync(`public/img/pop/${who}${tail}.webp`).size).toBeGreaterThan(0);
  });

  it('손끝만 옆 안내판에 걸치고, 어느 칸에서 나와도 화면 안에 선다', () => {
    for (const [W, H, right, above] of [[1540, 1000, 64, 60], [900, 560, 64, 34], [390, 390, 0, 24]]) {
      for (const aspect of [.407, .6, .742]) {
        for (const foot of [[20, 30], [W / 2, H / 2], [W - 10, H - 10]] as Point[]) {
          const p = pop.popPlace({ W, H, right, above, foot, aspect });
          expect(p.w / p.h).toBeCloseTo(aspect, 5);
          expect(p.left + p.w).toBeLessThanOrEqual(W + right + .01);
          expect(p.left).toBeGreaterThanOrEqual(-p.w * .04 - .01);
          expect(p.top).toBeGreaterThanOrEqual(-above - .01);
          expect(p.top + p.h).toBeLessThanOrEqual(H * 1.01);
        }
        const [x, y] = pop.popAim({ W, H, right, above, aspect });
        expect(x).toBeGreaterThanOrEqual(.4);
        expect(x).toBeLessThanOrEqual(.84);
        expect(y).toBe(.9);
      }
    }
  });
});

describe('칸 하나만 다시 칠할 때', () => {
  const diamond: Point[] = [[1000, 600], [1400, 1000], [1000, 1400], [600, 1000]];
  const spot = (x: number, y: number, size = 100) => ({ l: x, t: y, r: x + size, b: y + size });
  it('가운데 지도에 걸리는 네모만 지도까지 다시 그린다', () => {
    expect(box.touches(spot(950, 950), diamond)).toBe(true); // 지도 안
    expect(box.touches(spot(1190, 700), diamond)).toBe(true); // 비스듬한 변에 걸침
    expect(box.touches(spot(1300, 600), diamond)).toBe(false); // 둘러싼 네모 안이지만 모서리 밖
    expect(box.touches(spot(100, 100), diamond)).toBe(false);
  });
});
