import { describe, expect, it } from 'vitest';
import { PACKS } from '../packs';
import { PLACES, PROVINCE, TOWN_LIST, built, findPlaces, findTowns, placeOf, placesIn, REGIONS } from './places';
import { POINT_RULES, addWin, cleanWallet, costOf, moveAfter, nearCount, offOf, openCity, priceList, priceOf, setHome, settleHome, stateOf, visitedBefore, winPoints } from './points';
import { NEAR, TOWNS } from './neighbors';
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

const NOW = Date.UTC(2026, 11, 24), DAY = 86_400_000;
const live = (home: string) => setHome(fresh, home, NOW)!;

describe('사는 도시', () => {
  it('크기와 상관없이 무료로 열린다', () => {
    for (const id of ['dangjin', 'seoul', 'daejeon']) expect(live(id)).toMatchObject({ home: id, free: id, open: [id], points: 0 });
  });
  it('85개 시와 76개 군 어디에 살아도 지금 할 수 있는 판이 하나 열린다', () => {
    expect(TOWN_LIST).toHaveLength(PLACES.length - 1 + TOWNS.length);
    expect(TOWN_LIST.some((t) => t.id === PROVINCE)).toBe(false);
    expect(new Set(TOWN_LIST.map((t) => t.id)).size).toBe(TOWN_LIST.length);
    for (const t of TOWN_LIST) {
      const w = live(t.id);
      expect(w.open, t.name).toHaveLength(1);
      expect(built(w.open[0]), t.name).toBe(true);
    }
  });
  it('판이 나오면 저절로 열리고, 그동안 열려 있던 도시도 남는다', () => {
    const waiting = { ...fresh, home: 'seoul', free: 'dangjin', open: ['dangjin'] };
    expect(settleHome(waiting)).toMatchObject({ free: 'seoul', open: ['dangjin', 'seoul'] });
    expect(settleHome(live('태안군'))).toEqual(live('태안군'));
  });
  it('바꾸면 무료 도시만 옮겨 가고, 포인트로 연 도시는 남는다', () => {
    const w = { ...live('dangjin'), open: ['dangjin', 'seosan'] };
    const moved = setHome(w, 'seoul', NOW)!;
    expect(moved).toMatchObject({ home: 'seoul', free: 'seoul', open: ['seosan', 'seoul'], moved: NOW });
    expect(setHome(moved, 'daejeon', NOW + DAY)).toBeNull();
    expect(moveAfter(moved, NOW)).toBe(NOW + POINT_RULES.moveDays * DAY);
    const again = setHome(moved, 'seosan', NOW + POINT_RULES.moveDays * DAY)!;
    expect(again).toMatchObject({ home: 'seosan', free: null, open: ['seosan'] }); // 이미 산 도시는 무료 도시로 바뀌지 않는다
    expect(setHome(w, 'dangjin', NOW)).toBeNull();
    expect(setHome(w, '없는곳', NOW)).toBeNull();
  });
  it('하던 사람이 골라도 열려 있던 도시를 잃지 않는다', () => {
    const w = setHome({ ...fresh, open: ['dangjin', 'daejeon'] }, 'dangjin', NOW)!;
    expect(w).toMatchObject({ free: null, open: ['dangjin', 'daejeon'], moved: null });
    expect(setHome(w, 'seoul', NOW)!.open).toEqual(['dangjin', 'daejeon', 'seoul']);
  });
  it('이름, 첫소리, 시를 붙인 이름, 광역시의 군으로 찾는다', () => {
    const names = (q: string) => findTowns(q).map((t) => t.name);
    expect(names('성남시')).toEqual(['성남']);
    expect(names('서울특별시')).toEqual(['서울']);
    expect(names('태안')).toEqual(['태안군']);
    expect(names('울주군')).toEqual(['울산']);
    expect(names('ㅌㅇ')).toEqual(expect.arrayContaining(['통영', '태안군']));
    expect(names('고성')).toEqual(['고성군(강원)', '고성군(경남)']);
    expect(names('충남')).toEqual([]);
  });
});

describe('이웃 도시 할인', () => {
  it('이웃은 서로 이웃이고 모두 지도에 있는 도시다', () => {
    const ids = PLACES.map((p) => p.id);
    expect(Object.keys(NEAR).sort()).toEqual([...ids].sort());
    for (const [id, near] of Object.entries(NEAR)) {
      expect(near.length, id).toBeGreaterThan(0);
      for (const n of near) expect(NEAR[n], `${id} · ${n}`).toContain(id);
    }
    for (const [name, , , , near] of TOWNS) {
      expect(near.length, name).toBeGreaterThan(0);
      for (const n of near) expect(ids, name).toContain(n);
    }
  });
  it('이웃이 하나면 30%, 둘 이상이면 50%까지만 깎는다', () => {
    const one = live('dangjin');
    expect([nearCount(one, 'seosan'), offOf(one, 'seosan'), costOf('seosan'), priceOf(one, 'seosan')]).toEqual([1, 0.3, 6, 4]);
    expect(offOf(one, 'gyeongju')).toBe(0);
    const three = { ...one, open: ['dangjin', 'cheonan', 'chungnam'] };
    expect([nearCount(three, 'pyeongtaek'), offOf(three, 'pyeongtaek')]).toEqual([3, 0.5]);
    for (const p of PLACES) expect(priceOf(three, p.id), p.id).toBeGreaterThanOrEqual(1);
  });
  it('판이 없는 사는 곳의 이웃도 깎아 준다', () => {
    expect(offOf(live('태안군'), 'seosan')).toBe(0.5); // 사는 태안군과 먼저 열린 충남
  });
  it('깎인 값만큼만 쓴다', () => {
    const w = { ...live('dangjin'), points: 4 };
    expect(stateOf({ ...w, points: 3 }, 'seosan')).toBe('locked');
    expect(openCity(w, 'seosan')).toMatchObject({ points: 0, free: 'dangjin', open: ['dangjin', 'seosan'] });
  });
});

describe('도시 열기', () => {
  it('포인트가 값만큼 있어야 열고, 연 도시는 다시 사지 않는다', () => {
    const w = { ...live('dangjin'), points: costOf('seoul') };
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
    expect(openCity({ ...live('dangjin'), points: 9999 }, soon.id)).toBeNull();
  });
  it('망가진 기록은 버리고 처음부터 쓴다', () => {
    expect(cleanWallet({ points: -5, open: 'x', home: 'atlantis', free: 3, moved: 'x', games: [1, 'a'] })).toEqual({ points: 0, home: null, free: null, moved: null, open: [], games: ['a'] });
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
