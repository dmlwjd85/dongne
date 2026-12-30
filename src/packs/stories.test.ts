import { describe, expect, it } from 'vitest';
import { PACKS } from '.';
import { NATION } from './nationList';
import { nationTour } from './nation';
import type { Story } from './dangjin/tour';

const tours = import.meta.glob<{ STORIES: Record<number, Story[]> }>('./*/tour.ts', { eager: true });
const storiesOf = (id: string) => (NATION[id] ? nationTour(NATION[id]!.city) : tours[`./${id}/tour.ts`])?.STORIES ?? {};

describe('명소 이야기', () => {
  it.each(Object.keys(PACKS))('%s: 모든 명소에 소개 글 말고 다른 이야기가 있다', id => {
    PACKS[id].tiles.forEach((tile, i) => {
      if (tile.kind !== 'spot') return;
      const others = (storiesOf(id)[i] ?? []).map(s => s?.t).filter(t => t && t !== tile.intro);
      expect(others.length, tile.name).toBeGreaterThan(0);
      for (const t of others) {
        expect(t.length, t).toBeLessThanOrEqual(74); // 엽서에서 넘치지 않는 것을 화면으로 확인한 길이
        expect(t, tile.name).toMatch(/[.!?]$/);
      }
    });
  });
  it('시티투어와 엽서가 도시마다 자기 이야기를 불러온다', async () => {
    const { readFileSync } = await import('node:fs');
    const dn = readFileSync('src/living/dn.ts', 'utf8');
    for (const path of Object.keys(tours)) {
      const id = path.split('/')[1];
      if (id !== 'dangjin') expect(dn, id).toMatch(new RegExp(`\\b${id}: ${id}Tour\\b`));
    }
  });
});
