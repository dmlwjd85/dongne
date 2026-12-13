import { describe, expect, it } from 'vitest';
import { PACKS } from '../packs';
import { PACK_UI } from './packsel';
import { PITCH, pitchHtml } from './pitch';

describe('고장 소개 팻말', () => {
  it('고를 수 있는 판마다 소개가 한 벌씩 있다', () => {
    expect(Object.keys(PITCH).sort()).toEqual(Object.keys(PACK_UI).sort());
  });

  for (const [id, p] of Object.entries(PITCH)) {
    const names = PACKS[id].tiles.map((t) => t.name);

    it(`${id}: 꼭 들러 볼 곳은 그 판에 있는 칸이다`, () => {
      expect(p.picks).toHaveLength(3);
      for (const [name] of p.picks) expect(names).toContain(name);
    });

    it(`${id}: 좁은 팻말에 들어가는 길이다`, () => {
      expect(p.hook.length).toBeGreaterThan(0);
      expect(p.hook.length).toBeLessThanOrEqual(24);
      expect(p.body.length).toBeLessThanOrEqual(110);
      expect(p.call.length).toBeLessThanOrEqual(30);
      for (const [, say] of p.picks) expect(say.length).toBeLessThanOrEqual(16);
    });

    it(`${id}: 팻말에 고장 이름과 글이 모두 들어간다`, () => {
      const html = pitchHtml(PACK_UI[id].region, p);
      expect(html).toContain(`<h2>${PACK_UI[id].region}</h2>`);
      for (const s of [p.hook, p.body, p.call, ...p.picks.flat()]) expect(html).toContain(s);
    });
  }
});
