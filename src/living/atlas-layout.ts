/* 전국 여행 지도의 확대와 이름표 자리 계산. 화면을 모르는 순수 함수라 시험할 수 있다.
 * 도시가 몰린 수도권에서도 이름표끼리 겹치지 않게 밀어내고, 제자리 점과는 선으로 잇는다. */

import { MAP_FIT } from './towns';

/** 지도의 (x,y)% 를 화면 가운데에 두고 k배로 본다 */
export interface Frame { x: number; y: number; k: number }
export const WHOLE: Frame = { x: 50, y: 50, k: 1 };

/** 점들이 모두 들어오는 확대. 그림이 너무 번지지 않게 배율에 끝을 둔다 */
export function frameOf(points: { x: number; y: number }[], max = 4): Frame {
  const xs = points.map((p) => p.x), ys = points.map((p) => p.y);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const k = Math.max(1, Math.min(max, 70 / Math.max(x1 - x0, y1 - y0, 1)));
  const edge = 50 / k; // 지도 바깥의 빈 곳이 보이지 않게 한다
  const keep = (v: number) => Math.min(100 - edge, Math.max(edge, v));
  return { x: keep((x0 + x1) / 2), y: keep((y0 + y1) / 2 - 3 / k), k };
}
export const project = (f: Frame, x: number, y: number): [number, number] => [(x - f.x) * f.k + 50, (y - f.y) * f.k + 50];

/** 사는 곳(경도, 위도)에서 km 만큼 떨어진 곳을 이은 선. 그림 지도는 실제와 조금 달라서, 가까운 도시들이 그림에서 옮겨진 만큼 함께 휜다 */
export function ringOf(lon: number, lat: number, km: number, cities: { x: number; y: number; lon: number; lat: number }[]): [number, number][] {
  const rad = Math.PI / 180, wide = Math.cos(lat * rad);
  const flat = ([[a, b, c], [d, e, f]]: number[][], u: number, v: number): [number, number] => [a * u + b * v + c, d * u + e * v + f];
  const pull = cities.map((p) => {
    const [x, y] = flat(MAP_FIT, p.lon, p.lat);
    return { ...p, dx: p.x - x, dy: p.y - y };
  });
  return Array.from({ length: 96 }, (_, i) => {
    const turn = (i / 96) * 2 * Math.PI;
    const u = lon + (km / 111.2 / wide) * Math.cos(turn), v = lat + (km / 111.2) * Math.sin(turn);
    const [x, y] = flat(MAP_FIT, u, v);
    let sum = 0, dx = 0, dy = 0;
    for (const p of pull) {
      const weight = 1 / (((p.lon - u) * wide * 111.2) ** 2 + ((p.lat - v) * 111.2) ** 2 + 100) ** 1.5;
      sum += weight;
      dx += weight * p.dx;
      dy += weight * p.dy;
    }
    return [x + dx / sum, y + dy / sum];
  });
}

export interface Tag { x: number; y: number; w: number; h: number }
export interface Room { left: number; top: number; right: number; bottom: number }

/** 점(x,y)마다 크기 w×h 이름표의 가운데 자리를 정한다. 모두 px */
export function placeTags(tags: Tag[], room: Room, gap = 4): [number, number][] {
  const home = tags.map((t) => [t.x, t.y - t.h * 0.95]);
  const at = home.map(([x, y]) => [x, y] as [number, number]);
  const ROUNDS = 900;
  for (let round = 0; round < ROUNDS; round += 1) {
    const pull = round < ROUNDS * 0.6 ? 0.06 * (1 - round / (ROUNDS * 0.6)) : 0;
    at.forEach((p, i) => {
      p[0] += (home[i][0] - p[0]) * pull;
      p[1] += (home[i][1] - p[1]) * pull;
    });
    let moved = false;
    for (let i = 0; i < tags.length; i += 1) for (let j = i + 1; j < tags.length; j += 1) {
      const a = at[i], b = at[j];
      const dx = b[0] - a[0], dy = b[1] - a[1];
      const ox = (tags[i].w + tags[j].w) / 2 + gap - Math.abs(dx);
      const oy = (tags[i].h + tags[j].h) / 2 + gap - Math.abs(dy);
      if (ox <= 0 || oy <= 0) continue;
      moved = true;
      // 덜 겹친 쪽으로 밀어낸다. 완전히 겹치면 제자리 점의 방향을 따른다
      const axis = ox * 0.8 < oy ? 0 : 1;
      const d = axis ? dy : dx;
      const side = Math.sign(Math.abs(d) > 0.5 ? d : (axis ? tags[j].y - tags[i].y : tags[j].x - tags[i].x)) || 1;
      const push = ((axis ? oy : ox) / 2) * 0.6 + 0.05;
      a[axis] -= side * push;
      b[axis] += side * push;
    }
    at.forEach((p, i) => {
      p[0] = Math.min(room.right - tags[i].w / 2, Math.max(room.left + tags[i].w / 2, p[0]));
      p[1] = Math.min(room.bottom - tags[i].h / 2, Math.max(room.top + tags[i].h / 2, p[1]));
    });
    if (!moved && !pull) break;
  }
  return at;
}
