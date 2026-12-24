import { describe, expect, it, vi } from 'vitest';
vi.mock('./packsel', () => ({ PACK_UI: {}, packId: 'dangjin' }));
import { PACKS } from '../packs';
import { SPOT_TOTAL, addSpot, cleanCollection, countOf, spotsOf } from './collection';

describe('전국 명소 컬렉션', () => {
  const [first, second] = spotsOf('dangjin');
  it('모든 판의 명소를 센다', () => {
    for (const id of Object.keys(PACKS)) expect(spotsOf(id).length, id).toBeGreaterThanOrEqual(12);
    expect(SPOT_TOTAL).toBe(Object.keys(PACKS).reduce((n, id) => n + new Set(spotsOf(id)).size, 0));
  });
  it('명소마다 한 번만 모은다', () => {
    const one = addSpot({}, 'dangjin', first)!;
    expect(one).toEqual({ dangjin: [first] });
    expect(addSpot(one, 'dangjin', first)).toBeNull();
    expect(countOf(addSpot(one, 'dangjin', second)!)).toBe(2);
  });
  it('명소가 아닌 칸과 없는 도시는 모으지 않는다', () => {
    const land = PACKS.dangjin.tiles.find((t) => t.kind === 'land')!.name;
    expect(addSpot({}, 'dangjin', land)).toBeNull();
    expect(addSpot({}, 'nowhere', first)).toBeNull();
    expect(cleanCollection({ dangjin: [first, land, 3], nowhere: ['x'], seoul: 'x' })).toEqual({ dangjin: [first] });
    expect(cleanCollection(null)).toEqual({});
  });
});
