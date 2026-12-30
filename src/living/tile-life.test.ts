import { describe, expect, it } from 'vitest';

type Home = { door: number[]; flat: number[][]; tops: number[][] };
type Life = {
  places: Record<string, unknown[]>;
  reach(key: string, level: number, north: boolean, home?: Home): [number, number, number, number];
  paint(pen: Pen, key: string, level: number, north: boolean, time: number, home?: Home): void;
};
type Skins = { citySkin(id: string): { lights?: Home[] } | undefined };
const modules = import.meta.glob(['./tile-life.js', './city-skin.js'], { eager: true });
const { places, reach, paint } = modules['./tile-life.js'] as Life, { citySkin } = modules['./city-skin.js'] as Skins;

type Pen = Record<string, unknown> & { globalAlpha: number };
/** 그린 것이 닿은 네모를 재는 가짜 붓. 번진 가장자리 한 화소까지 센다 */
function ruler() {
  let at = [1, 0, 0, 1, 0, 0];
  const kept: number[][] = [], box = [Infinity, Infinity, -Infinity, -Infinity];
  const mark = (x: number, y: number, r = 0) => {
    const [a, b, c, d, e, f] = at, u = a * x + c * y + e, v = b * x + d * y + f;
    box[0] = Math.min(box[0], u - r); box[1] = Math.min(box[1], v - r);
    box[2] = Math.max(box[2], u + r); box[3] = Math.max(box[3], v + r);
  };
  const pen: Pen = {
    globalAlpha: 1,
    save: () => kept.push([...at]),
    restore: () => { at = kept.pop()!; },
    translate: (x: number, y: number) => { const [a, b, c, d, e, f] = at; at = [a, b, c, d, a * x + c * y + e, b * x + d * y + f]; },
    rotate: (n: number) => {
      const [a, b, c, d, e, f] = at, p = Math.cos(n), q = Math.sin(n);
      at = [a * p + c * q, b * p + d * q, c * p - a * q, d * p - b * q, e, f];
    },
    beginPath() {}, fill() {},
    arc: (x: number, y: number, r: number) => { if (pen.globalAlpha > .002) mark(x, y, r); },
    fillRect: (x: number, y: number, w: number, h: number) => { if (pen.globalAlpha > .002) for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) mark(x + w * i, y + h * j); },
  };
  return { pen, box };
}
function drawn(key: string, level: number, north: boolean, home?: Home) {
  const { pen, box } = ruler();
  for (let t = 0; t < 60; t += .11) paint(pen, key, level, north, t, home);
  return box;
}

describe('칸 위의 작은 움직임을 담는 종이', () => {
  it('어느 명소에서나 불빛이 종이 밖으로 잘리지 않는다', () => {
    const cut: string[] = [];
    for (const key of Object.keys(places)) for (const level of [0, 1, 2, 3]) {
      const [l, t, r, b] = reach(key, level, false), [x0, y0, x1, y1] = drawn(key, level, false);
      // 칸 그림(117×144) 밖으로 나간 것은 예전에도 잘렸다
      if (Math.max(0, x0) < l || Math.max(0, y0) < t || Math.min(117, x1) > r || Math.min(144, y1) > b) cut.push(`${key} ${level} ${[x0, y0, x1, y1].map(Math.round)} / ${[l, t, r, b]}`);
    }
    expect(cut).toEqual([]);
  });

  it('고장마다 다른 집의 불빛도 잘리지 않는다', () => {
    const homes = [undefined, ...['jeju', 'seoul', 'gangneung', 'andong', 'dangjin'].flatMap(id => citySkin(id)?.lights ?? [])];
    for (const home of homes) for (const north of [false, true]) for (const level of [0, 1, 2, 3]) {
      const [l, t, r, b] = reach('land', level, north, home), [x0, y0, x1, y1] = drawn('land', level, north, home);
      expect(l).toBeLessThanOrEqual(x0); expect(t).toBeLessThanOrEqual(y0);
      expect(r).toBeGreaterThanOrEqual(x1); expect(b).toBeGreaterThanOrEqual(y1);
    }
  });

  it('종이가 칸 그림보다 훨씬 작다', () => {
    const sizes = Object.keys(places).map(key => { const [l, t, r, b] = reach(key, 2, false); return (r - l) * (b - t) / (117 * 144); });
    expect(sizes.reduce((a, n) => a + n) / sizes.length).toBeLessThan(.2);
  });
});
