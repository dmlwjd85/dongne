import { describe, expect, it } from 'vitest';
import { project, gridOf, tokenDir } from './board';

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
