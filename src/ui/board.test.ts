import { describe, expect, it } from 'vitest';
import { project, gridOf, tileCenter, tileDiamond, tilePct, tokenDir } from './board';

describe('말 방향', () => {
  it('판의 네 변마다 가는 방향 그림이 다르다', () => {
    expect([0, 8, 16, 24].map(tokenDir)).toEqual(['back-right', 'back-left', 'front-left', 'front-right']);
  });
  it('방향 이름이 실제 화면에서 가는 쪽과 맞다', () => {
    const dir = (a: number, b: number) => {
      const [ax, ay] = project(...gridOf(a));
      const [bx, by] = project(...gridOf(b));
      return `${by < ay ? 'back' : 'front'}-${bx > ax ? 'right' : 'left'}`;
    };
    for (const i of [0, 3, 8, 12, 16, 20, 24, 28]) expect(tokenDir(i)).toBe(dir(i, i + 1));
  });
});

describe('입체 판 자리', () => {
  it('출발 칸이 화면에서 가장 앞(아래) 모서리다', () => {
    const ys = Array.from({ length: 32 }, (_, i) => tileCenter(i)[1]);
    expect(Math.max(...ys)).toBe(ys[0]);
  });
  it('32칸 모두 판(VIEW) 안에 있고 서로 겹치지 않는다', () => {
    const pts = Array.from({ length: 32 }, (_, i) => tilePct(i));
    for (const [x, y] of pts) {
      expect(x).toBeGreaterThan(0);
      expect(x).toBeLessThan(100);
      expect(y).toBeGreaterThan(0);
      expect(y).toBeLessThan(100);
    }
    for (let a = 0; a < 32; a++)
      for (let b = a + 1; b < 32; b++) {
        const d = Math.hypot(pts[a][0] - pts[b][0], pts[a][1] - pts[b][1]);
        expect(d).toBeGreaterThan(3);
      }
  });
  it('칸 테두리 점 4개가 칸 중심을 둘러싼다', () => {
    for (const i of [0, 5, 8, 13, 16, 21, 24, 29]) {
      const [cx, cy] = tileCenter(i);
      const q = tileDiamond(i).split(' ').map((p) => p.split(',').map(Number));
      expect(Math.min(...q.map((p) => p[0]))).toBeLessThan(cx);
      expect(Math.max(...q.map((p) => p[0]))).toBeGreaterThan(cx);
      expect(Math.min(...q.map((p) => p[1]))).toBeLessThan(cy);
      expect(Math.max(...q.map((p) => p[1]))).toBeGreaterThan(cy);
    }
  });
});
