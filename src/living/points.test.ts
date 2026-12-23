import { describe, expect, it } from 'vitest';
import { PACKS } from '../packs';
import { PLACES, built, findPlaces, isSi, placeOf, placesIn, REGIONS } from './places';
import { POINT_RULES, addWin, canBeFirst, cleanWallet, costOf, openCity, priceList, stateOf, visitedBefore, winPoints } from './points';
import { frameOf, placeTags, project } from './atlas-layout';

const fresh = cleanWallet(null);

describe('승리 포인트', () => {
  it('혼자 이기면 5, 친구와 이기면 친구 한 명마다 5를 준다', () => {
    expect([1, 2, 3, 4].map(winPoints)).toEqual([5, 5, 10, 15]);
  });
  it('같은 판은 한 번만 준다', () => {
    const once = addWin(fresh, '1234:88:5', 2)!;
    expect(once.points).toBe(POINT_RULES.friendWin);
    expect(addWin(once, '1234:88:5', 2)).toBeNull();
    expect(addWin(once, '1234:90:7', 1)!.points).toBe(POINT_RULES.friendWin + POINT_RULES.soloWin);
  });
});

describe('도시 열기', () => {
  it('처음 하나는 무료이고 한 번뿐이다', () => {
    expect(stateOf(fresh, 'dangjin')).toBe('pick');
    const first = openCity(fresh, 'dangjin')!;
    expect(first).toMatchObject({ first: 'dangjin', open: ['dangjin'], points: 0 });
    expect(stateOf(first, 'seosan')).toBe('locked');
    expect(openCity(first, 'seosan')).toBeNull();
  });
  it('처음에는 10포인트 이하인 시만 고를 수 있다', () => {
    for (const { id, name } of PLACES) {
      expect(canBeFirst(id), name).toBe(isSi(id) && costOf(id) <= POINT_RULES.firstMax);
      if (built(id)) expect(stateOf(fresh, id), name).toBe(canBeFirst(id) ? 'pick' : 'locked');
    }
    for (const id of ['seoul', 'busan', 'daejeon', 'sejong', 'chungnam']) {
      expect(isSi(id), id).toBe(false);
      expect(openCity(fresh, id), id).toBeNull();
    }
    expect(PLACES.some((p) => built(p.id) && canBeFirst(p.id))).toBe(true); // 고를 곳이 하나도 없으면 시작할 수 없다
    // 첫 도시를 고르기 전이라도 포인트가 넉넉하면 큰 도시는 값을 치르고 연다
    expect(openCity({ ...fresh, points: costOf('seoul') }, 'seoul')).toMatchObject({ first: null, open: ['seoul'], points: 0 });
  });
  it('포인트가 값만큼 있어야 열고, 연 도시는 다시 사지 않는다', () => {
    const w = { ...openCity(fresh, 'dangjin')!, points: costOf('seoul') };
    expect(stateOf({ ...w, points: w.points - 1 }, 'seoul')).toBe('locked');
    expect(stateOf(w, 'seoul')).toBe('ready');
    const next = openCity(w, 'seoul')!;
    expect(next.points).toBe(0);
    expect(openCity(next, 'seoul')).toBeNull();
  });
  it('판이 없는 도시는 고르거나 열 수 없다', () => {
    const soon = PLACES.find((p) => !built(p.id));
    if (!soon) return; // 모든 도시의 판이 만들어진 뒤
    expect(stateOf(fresh, soon.id)).toBe('soon');
    expect(openCity({ ...fresh, first: 'dangjin', points: 9999 }, soon.id)).toBeNull();
  });
  it('망가진 기록은 버리고 처음부터 쓴다', () => {
    expect(cleanWallet({ points: -5, open: 'x', first: 3, games: [1, 'a'] })).toEqual({ points: 0, first: null, open: [], games: ['a'] });
    expect(cleanWallet({ points: 'NaN' }).points).toBe(0);
  });
  it('예전에 고른 도시와 시티투어로 다녀온 도시는 열어 둔다', () => {
    expect(visitedBefore(['dongne-home-conf'], null)).toEqual([]);
    expect(visitedBefore(['dongne-tour-v2-36', 'dongne-tour-v2-36-seoul', 'dongne-tour-v2-36-nowhere'], 'seosan').sort())
      .toEqual(['dangjin', 'seosan', 'seoul']);
  });
});

describe('인구에 비례한 값', () => {
  it('평균이 20이고, 인구에 비례한다', () => {
    for (const curve of [1, 0.5]) {
      const prices = priceList(curve), all = PLACES.map((p) => prices[p.id]);
      expect(Math.abs(all.reduce((a, b) => a + b, 0) / all.length - POINT_RULES.averageCost)).toBeLessThan(0.3);
      const byPeople = [...PLACES].sort((a, b) => a.population - b.population).map((p) => prices[p.id]);
      expect(byPeople).toEqual([...byPeople].sort((a, b) => a - b));
      expect(byPeople[0]).toBeGreaterThanOrEqual(1);
    }
    const unit = placeOf('seoul')!.population / costOf('seoul');
    for (const p of PLACES) expect(Math.abs(p.population / unit - costOf(p.id)), p.name).toBeLessThan(0.6);
  });
});

describe('전국 86곳', () => {
  it('겹치는 도시 없이 86곳이고, 만든 판은 모두 지도에 있다', () => {
    expect(PLACES.length).toBeGreaterThanOrEqual(86);
    expect(new Set(PLACES.map((p) => p.id)).size).toBe(PLACES.length);
    const ids = PLACES.map((p) => p.id);
    for (const id of Object.keys(PACKS)) expect(ids, `places.ts 에 ${id} 한 줄을 더해 주세요`).toContain(id);
    for (const p of PLACES) expect(p.x > 0 && p.x < 100 && p.y > 0 && p.y < 100 && p.spot.length > 0 && p.population > 10_000, p.id).toBe(true);
  });
  it('이름과 첫소리로 찾는다', () => {
    expect(findPlaces('수원').map((p) => p.id)).toEqual(['suwon']);
    expect(findPlaces('ㅅㅇ').map((p) => p.name)).toEqual(expect.arrayContaining(['수원', '서울']));
    expect(findPlaces('없는곳')).toEqual([]);
    expect(findPlaces(' ')).toHaveLength(PLACES.length);
  });
  for (const size of [294, 331, 480, 900, 1900]) for (const region of REGIONS) {
    it(`${region.name} 이름표가 ${size}px 지도에서 겹치지 않는다`, () => {
      const list = placesIn(region.id), frame = frameOf(list);
      const fs = Math.max(13, size * 0.024), h = Math.max(38, fs * 2.1);
      const tags = list.map((p) => {
        const [x, y] = project(frame, p.x, p.y);
        expect(x > 0 && x < 100 && y > 0 && y < 100, p.id).toBe(true);
        return { x: x * size / 100, y: y * size / 100, h, w: Math.max(44, p.name.length * fs + fs * 0.9 + (built(p.id) ? fs * 1.1 : 0)) };
      });
      const at = placeTags(tags, { left: 3, top: Math.max(44, fs * 2.4) + 4, right: size - 3, bottom: size - 3 });
      at.forEach(([x, y], i) => {
        expect(x - tags[i].w / 2 >= 0 && x + tags[i].w / 2 <= size && y + h / 2 <= size).toBe(true);
        for (let j = i + 1; j < at.length; j += 1) {
          const apart = Math.abs(x - at[j][0]) >= (tags[i].w + tags[j].w) / 2 - 1 || Math.abs(y - at[j][1]) >= h - 1;
          expect(apart, `${list[i].name} · ${list[j].name}`).toBe(true);
        }
      });
    });
  }
});
