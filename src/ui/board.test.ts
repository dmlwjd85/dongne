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

describe('미리 그린 판 그림과 겹치는 자리', () => {
  it('matrix3d 계산이 toScreen과 같은 자리에 찍힌다 (판 그림과 말·표시가 어긋나지 않음)', async () => {
    const { boardMatrix3d, toScreen, VIEW } = await import('./board');
    const m = boardMatrix3d().slice(9, -1).split(',').map(Number);
    for (const [px, py, z] of [[0, 0, 0], [2048, 2048, 0], [400, 1700, 34], [1800, 300, -90]]) {
      const X = m[0] * px + m[4] * py + m[8] * z + m[12];
      const Y = m[1] * px + m[5] * py + m[9] * z + m[13];
      const W = m[3] * px + m[7] * py + m[11] * z + m[15];
      const [sx, sy] = toScreen(px, py, z);
      expect(X / W).toBeCloseTo(sx - VIEW.x, 3);
      expect(Y / W).toBeCloseTo(sy - VIEW.y, 3);
    }
  });
  it('원근: 앞쪽 칸(출발 줄)이 뒤쪽 칸(무인도 줄)보다 크게 보인다', async () => {
    const { tileDiamond } = await import('./board');
    const width = (i: number) => {
      const q = tileDiamond(i).split(' ').map((p) => p.split(',').map(Number));
      return Math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]);
    };
    expect(width(28)).toBeGreaterThan(width(12) * 1.15);
  });
});
