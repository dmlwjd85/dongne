import { describe, expect, it } from 'vitest';
import { createGame } from '../engine/engine';
import { PACKS } from '../packs';
import { PLACES, PROVINCE, TOWN_LIST, built, findPlaces, findTowns, placeOf, placesIn, REGIONS } from './places';
import { POINT_RULES, addFinish, finishRanks, finishPoints, roomReceipt, cleanWallet, costOf, awayKm, bonusOf, moveAfter, offOf, openCity, priceList, priceOf, setHome, settleHome, stateOf, visitedBefore, winPoints } from './points';
import { CITY_AT, TOWNS } from './towns';
import { frameOf, placeTags, project, ringOf } from './atlas-layout';

const fresh = cleanWallet(null);

describe('완주 포인트', () => {
  it('혼자 이기면 5, 친구와 이기면 친구 한 명마다 5를 준다', () => {
    expect([1, 2, 3, 4].map((n) => winPoints(n))).toEqual([5, 5, 10, 15]);
  });
  it('완주 순위와 사람 수에 따라 지급하고 지역 보너스는 마지막에 더한다', () => {
    const table = (n:number) => [1,2,3,4].map(rank=>finishPoints(n,rank));
    expect(table(1)).toEqual([5,3,2,1]);
    expect(table(2)).toEqual(table(1));
    expect(table(3)).toEqual([10,6,4,2]);
    expect(table(4)).toEqual([15,9,6,3]);
    expect(finishPoints(4,4,'taebaek')).toBe(5);
    expect(addFinish(fresh,'a',0,1)).toBeNull();
    expect(addFinish(fresh,'a',2,0)).toBeNull();
    const once=addFinish(fresh,'a',2,3)!;
    expect(once.points).toBe(2);
    expect(addFinish(once,'a',2,1)).toBeNull();
  });
  it('승리 조건을 먼저 반영하고 나머지는 총재산·현금으로 동순위를 매긴다',()=>{
    const s=createGame([0,1,2,3].map(i=>({id:String(i),name:'친구'+i,bot:i===3})),{seed:71,pack:'dangjin'});
    expect(finishRanks(s)).toEqual([]);
    s.winner={seats:[2],reason:'spots'};
    s.players.forEach((p,i)=>{p.cash=[400000,400000,100000,200000][i]});
    expect(finishRanks(s)).toEqual([2,2,1,4]);
    s.owners[1]={owner:0,level:0};
    s.players[0].cash-=PACKS.dangjin.tiles[1].price!;
    expect(finishRanks(s)).toEqual([3,2,1,4]);
    s.winner={seats:[0,1],reason:'turns'};
    s.players[3].alive=false;
    expect(finishRanks(s)).toEqual([1,1,3,4]);
    expect(roomReceipt(s)).toMatch(/^[a-z0-9]+-[a-z0-9]+$/);
    expect(roomReceipt({...s})).toBe(roomReceipt(s));
  });
  it('같은 판은 한 번만 준다', () => {
    const once = addFinish(fresh, '1234:88:5', 2, 1)!;
    expect(once.points).toBe(POINT_RULES.friendWin);
    expect(addFinish(once, '1234:88:5', 2, 1)).toBeNull();
    expect(addFinish(once, '1234:90:7', 1, 1)!.points).toBe(POINT_RULES.friendWin + POINT_RULES.soloWin);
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

describe('먼 도시 할인', () => {
  it('사는 도시에서 100km 멀어질 때마다 20%씩, 60%까지 싸진다', () => {
    const w = live('dangjin');
    const row = (id: string) => [offOf(w, id), costOf(id), priceOf(w, id)];
    expect(row('seosan')).toEqual([0, 6, 6]);
    expect(row('seoul')).toEqual([0, 320, 320]);
    expect(row('gyeongju')).toEqual([0.4, 8, 5]);
    expect(row('suncheon')).toEqual([0.4, 9, 5]);
    expect(offOf(w, 'jeju')).toBe(0.6);
    expect(Math.abs(awayKm(live('seoul'), 'busan')! - 325)).toBeLessThan(10);
  });
  it('멀수록 값이 비싸지는 일은 없고, 최소 1포인트다', () => {
    for (const t of TOWN_LIST) {
      const w = live(t.id), far = [...PLACES].sort((a, b) => awayKm(w, a.id)! - awayKm(w, b.id)!).map((p) => offOf(w, p.id));
      expect(far, t.name).toEqual([...far].sort((a, b) => a - b));
      for (const p of PLACES) expect(priceOf(w, p.id), p.id).toBeGreaterThanOrEqual(1);
    }
  });
  it('판이 없는 곳에 살아도 실제 사는 곳에서 재고, 사는 곳을 바꾸면 새 도시에서 다시 잰다', () => {
    const w = live('울릉군');
    expect(w.open).toEqual(['samcheok']);
    expect(offOf(w, 'seoul')).toBe(0.6);
    const moved = setHome({ ...w, open: [...w.open, 'suncheon'] }, 'dangjin', NOW)!;
    expect(moved.open).toEqual(['suncheon', 'dangjin']);
    expect(offOf(moved, 'seoul')).toBe(0);
  });
  it('사는 곳을 고르지 않았으면 할인이 없다', () => {
    expect(awayKm(fresh, 'jeju')).toBeNull();
    expect(priceOf(fresh, 'jeju')).toBe(costOf('jeju'));
  });
  it('깎인 값만큼만 쓴다', () => {
    const w = { ...live('dangjin'), points: 5 };
    expect(stateOf({ ...w, points: 4 }, 'gyeongju')).toBe('locked');
    expect(openCity(w, 'gyeongju')).toMatchObject({ points: 0, free: 'dangjin', open: ['dangjin', 'gyeongju'] });
  });
  it('지도의 거리 선이 도시를 실제 거리와 같은 쪽에 둔다', () => {
    expect(Object.keys(CITY_AT).sort()).toEqual(PLACES.map((p) => p.id).sort());
    const cities = TOWN_LIST.filter((t) => placeOf(t.id));
    for (const home of cities) for (const [km] of POINT_RULES.farOff) {
      const line = ringOf(home.lon, home.lat, km, cities);
      for (const c of cities) {
        const away = awayKm(live(home.id), c.id)!;
        if (Math.abs(away - km) < 15) continue; // 선에 걸친 도시
        const inside = line.reduce((odd, [x, y], i) => {
          const [u, v] = line[(i + 1) % line.length];
          return (y > c.y) !== (v > c.y) && c.x < ((u - x) * (c.y - y)) / (v - y) + x ? !odd : odd;
        }, false);
        expect(inside, `${home.name} ${km}km ${c.name} ${away.toFixed(0)}km`).toBe(away < km);
      }
    }
  });
});

describe('작은 도시 보너스', () => {
  it('인구 10만 명이 안 되면 2, 30만 명이 안 되면 1을 이길 때마다 더 준다', () => {
    expect(['taebaek', '태안군', 'dangjin', '양평군', '칠곡군', 'seoul', 'cheonan', null].map(bonusOf)).toEqual([2, 2, 1, 1, 1, 0, 0, 0]);
    expect([1, 2, 4].map((n) => winPoints(n, 'taebaek'))).toEqual([7, 7, 17]);
    expect(winPoints(4, 'seoul')).toBe(15);
    expect(addFinish(live('dangjin'), 'a', 1, 1)!.points).toBe(6);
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
