"""python scripts/towns.py HangJeongDong_ver20261001.geojson > src/living/towns.ts  (Shapely 2)
Source: SGIS via https://github.com/vuski/admdongkor, CC BY 4.0.
행정동 경계를 시·군으로 합쳐, 사는 도시와 다른 도시의 거리를 잴 자리를 뽑는다.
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

# 도시들의 경위도와 그림 지도 위 위치를 잇는 1차식을 최소제곱으로 구해 군의 자리와 거리 동그라미를 놓는다
import numpy as np
point = {n: area[n].representative_point() for n in area}
point[CHUNGNAM] = s.union_all([area[n] for n in area if where[n].startswith('충청남')]).centroid
known = [n for n in area if n in city]
A = np.array([[point[n].x, point[n].y, 1] for n in known])
fit = np.linalg.lstsq(A, np.array([city[n][1:] for n in known]), rcond=None)[0]
at = lambda n: f"{point[n].x:.3f}, {point[n].y:.3f}"
towns = sorted((n for n in area if n not in city), key=lambda n: (where[n], n))
inside = sorted("'" + (city[n][0] if n in city else n) + "'" for n in area if where[n].startswith('충청남'))

print("""/* 도시와 군의 실제 자리. scripts/towns.py 가 만든 파일이라 손으로 고치지 않는다.
 * 경계: 통계청 SGIS, vuski/admdongkor 가공(CC BY 4.0), 2026년 10월 1일 행정구역 */
import type { RegionId } from './places';

/** 도시 안쪽 한 점의 경도와 위도. 충남은 도 전체의 가운데다 */
export const CITY_AT: Record<string, [lon: number, lat: number]> = {""")
for n, (id, *_) in city.items(): print(f'  {id}: [{at(n)}],')
print("""};

/** 지도에 놓이지 않은 군. 사는 곳을 고를 때와 거리를 잴 때만 쓴다 */
export const TOWNS: [name: string, region: RegionId, x: number, y: number, lon: number, lat: number][] = [""")
for n in towns:
    region = next(r for key, r in REGION.items() if where[n].startswith(key))
    x, y = np.array([point[n].x, point[n].y, 1]) @ fit
    print(f"  ['{n}', '{region}', {x:.1f}, {y:.1f}, {at(n)}],")
print(f"""];

/** 충남에 속한 시와 군 */
export const IN_CHUNGNAM = [{', '.join(inside)}];

/** 경도·위도를 그림 지도의 가로·세로(백분율)로 옮기는 1차식 [경도, 위도, 상수] */
export const MAP_FIT = [[{', '.join(f'{v:.4f}' for v in fit[:, 0])}], [{', '.join(f'{v:.4f}' for v in fit[:, 1])}]];""")
