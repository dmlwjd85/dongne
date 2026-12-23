"""python scripts/neighbors.py HangJeongDong_ver20261001.geojson > src/living/neighbors.ts  (Shapely 2)
Source: SGIS via https://github.com/vuski/admdongkor, CC BY 4.0.
행정동 경계를 시·군으로 합쳐, 지도에 놓인 도시끼리 맞닿은 곳과 군의 자리를 뽑는다.
도시 목록은 src/living/places.ts 에서 읽는다. 도시를 더하거나 행정구역이 바뀌면 다시 돌린다.
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
import shapely as s
from shapely.geometry import shape

src = Path(__file__).parents[1].joinpath('src/living/places.ts').read_text(encoding='utf8')
city = {name: (id, float(x), float(y)) for id, name, x, y in
        re.findall(r"\['(\w+)', '([^']+)', ([\d.]+), ([\d.]+), [\d_]+, '", src)}
WIDE = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천',
        '대전광역시': '대전', '울산광역시': '울산', '세종특별자치시': '세종'}
REGION = {'경기': 'north', '강원': 'gangwon', '충청': 'chungcheong', '경상북': 'gyeongbuk',
          '경상남': 'gyeongnam', '전북': 'jeolla', '전남': 'jeolla'}
GWANGJU = {'동구', '서구', '남구', '북구', '광산구'}  # 전남광주통합특별시의 다섯 구
CHUNGNAM = '충남'
# 다리로 이어져 이웃처럼 오가는 곳: 거가대교, 거제대교, 서해대교
BRIDGES = [('거제', '부산'), ('거제', '통영'), ('당진', '평택')]

parts, where = defaultdict(list), {}
for f in json.load(open(sys.argv[1], encoding='utf8'))['features']:
    sido, sgg = f['properties']['sidonm'], f['properties']['sggnm']
    if sido in WIDE: name = WIDE[sido]
    elif sgg in GWANGJU: name = '광주'
    else:
        name = re.match(r'.+?[시군]', sgg)[0].removesuffix('시')
        if name == '광주': name = '광주(경기)'
        if name == '고성군': name += '(강원)' if sido.startswith('강원') else '(경남)'
    parts[name].append(shape(f['geometry']).buffer(0))
    where[name] = sido
area = {name: s.union_all(p) for name, p in parts.items()}
assert set(city) - {CHUNGNAM} <= set(area), set(city) - set(area)

near = defaultdict(set)
names = list(area)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        if s.dwithin(area[a], area[b], 0.0005):  # 약 50 m. 강 가운데가 경계인 곳까지 맞닿은 것으로 본다
            near[a].add(b); near[b].add(a)
direct = {a: {b for b in near[a] if b in city} for a in names}
# 군으로만 둘러싸인 곳은 군 하나를 건너 있는 도시를 이웃으로 삼는다
for a in names:
    if not direct[a]:
        far = {b for gun in near[a] for b in near[gun] if b in city and b != a}
        direct[a] = far
        if a in city:
            for b in far: direct[b].add(a)
for a, b in BRIDGES: direct[a].add(b); direct[b].add(a)
# 충남 판은 도 전체다: 안에 있는 시와 도 바깥에 맞닿은 시가 모두 이웃이다
inside = {n for n in names if where[n].startswith('충청남')}
direct[CHUNGNAM] = {b for a in inside for b in near[a] | {a} if b in city}
for b in direct[CHUNGNAM] | (inside - set(city)): direct[b].add(CHUNGNAM)

# 군의 지도 위 자리: 도시들의 경위도와 그림 지도 위 위치를 잇는 1차식을 최소제곱으로 구한다
import numpy as np
point = {n: area[n].representative_point() for n in names}
known = [n for n in names if n in city]
A = np.array([[point[n].x, point[n].y, 1] for n in known])
fit = np.linalg.lstsq(A, np.array([city[n][1:] for n in known]), rcond=None)[0]
xy = {n: [round(float(v), 1) for v in np.array([point[n].x, point[n].y, 1]) @ fit] for n in names}
towns = sorted((n for n in names if n not in city), key=lambda n: (where[n], n))
for n in towns:
    if not direct[n]:
        direct[n] = {min(known, key=lambda c: s.distance(area[c], area[n]))}

q = lambda v: "'" + v + "'"
ids = lambda group: '[' + ', '.join(sorted(q(city[n][0]) for n in group)) + ']'
print("""/* 이웃 도시와 군 목록. scripts/neighbors.py 가 만든 파일이라 손으로 고치지 않는다.
 * 경계: 통계청 SGIS, vuski/admdongkor 가공(CC BY 4.0), 2026년 10월 1일 행정구역 */
import type { RegionId } from './places';

/** 맞닿은 도시. 군으로만 둘러싸인 도시는 군 하나를 건너 있는 도시, 다리로 이어진 곳도 넣었다 */
export const NEAR: Record<string, string[]> = {""")
for n, (id, *_) in city.items(): print(f'  {id}: {ids(direct[n])},')
print("""};

/** 지도에 놓이지 않은 군. 사는 곳을 고를 때와 가까운 도시를 찾을 때만 쓴다 */
export const TOWNS: [name: string, region: RegionId, x: number, y: number, near: string[]][] = [""")
for n in towns:
    region = next(r for key, r in REGION.items() if where[n].startswith(key))
    print(f"  [{q(n)}, {q(region)}, {xy[n][0]}, {xy[n][1]}, {ids(direct[n])}],")
print('];')
