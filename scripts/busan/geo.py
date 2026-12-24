"""python scripts/busan/geo.py <행정동 경계 geojson> [미리보기.jpg]

행정동 경계(통계청 SGIS, vuski/admdongkor 가공, 2026-10-01판)를 부산 판의 15개 권역으로 묶어
src/living/bs/map.json 을 만든다. 좁은 원도심을 넓히고 강서구와 기장군을 줄인 그림 지도 좌표다.
"""
import sys, json, math
from pathlib import Path
import numpy as np
import shapely as s
from shapely.ops import transform, nearest_points

ROOT = Path(__file__).resolve().parents[2]
LON = [128.79, 128.90, 128.955, 128.99, 129.018, 129.047, 129.07, 129.10, 129.135, 129.17, 129.21, 129.305]
XS  = [505,    622,    722,     822,    942,     1132,    1212,   1300,   1392,    1466,   1528,   1588]
LAT = [34.985, 35.045, 35.075, 35.094, 35.118, 35.15, 35.18, 35.205, 35.24, 35.29, 35.39]
YS  = [1496,   1412,   1338,   1262,   1078,   960,   858,   770,    672,   575,   448]

def project(lon, lat, z=None):
    return np.interp(lon, LON, XS), np.interp(lat, LAT, YS)

def board(x, y):
    """그림 지도(기울지 않은 네모) → 판 좌표. pt-board.mjs의 transform과 같다"""
    return round(x - .2 * (y - 1000)), round(y + .2 * (x - 1024))

GROUPS = {1: '사하구', 3: '북구 사상구', 4: '강서구', 6: '영도구', 8: '중구', 11: '서구', 16: '부산진구', 17: '동구',
          20: '남구', 21: '금정구', 24: '동래구', 26: '연제구', 29: '기장군', 31: '해운대구', 34: '수영구'}
# 실제 경위도. 겹치는 곳은 아래 풀이가 서로 밀어낸다
SPOTS = {5: (128.945, 35.105), 7: (129.006, 35.096), 10: (129.087, 35.053), 12: (129.030, 35.094), 13: (129.033, 35.106),
         14: (129.017, 35.108), 19: (129.056, 35.112), 22: (129.068, 35.284), 25: (129.092, 35.212), 28: (129.223, 35.188),
         32: (129.128, 35.136), 35: (129.160, 35.156)}
CORNERS = {0: (129.075, 35.180), 9: (129.138, 35.085), 18: (129.127, 35.172), 27: (129.040, 35.118)}
WARD = {5: '사하구', 7: '사하구', 10: '영도구', 12: '중구', 13: '중구', 14: '서구', 19: '남구', 22: '금정구', 25: '동래구',
        28: '기장군', 35: '해운대구', 0: '연제구', 18: '해운대구', 27: '동구'}
SEA = (9, 32)   # 바다 위에 두는 곳: 오륙도, 광안대교

def load(path):
    feats = json.load(open(path))
    feats = feats['features'] if isinstance(feats, dict) else feats
    parts = {}
    for a in feats:
        name = a['properties']['adm_nm'].split()
        if name[0] == '부산광역시':
            parts.setdefault(name[1], []).append(s.geometry.shape(a['geometry']))
    assert len(parts) == 16, len(parts)
    # 바다 위 다리와 방파제처럼 가는 조각은 걷어 낸다
    def solid(g):
        g = s.union_all(g)
        return g.buffer(-.0012).buffer(.0012)
    return {k: transform(project, solid(v).segmentize(.004)).buffer(0) for k, v in parts.items()}

def build(path):
    wards = load(path)
    assert set(' '.join(GROUPS.values()).split()) == set(wards)
    areas = [s.union_all([wards[n] for n in names.split()]) for names in GROUPS.values()]
    areas = s.coverage_simplify([a.buffer(1.5).buffer(-1.5) for a in areas], 3.0)
    # 가는 조각을 걷어 낸 자리의 틈을 이웃에 붙인다
    city = s.union_all([a.buffer(3) for a in areas]).buffer(-3).simplify(1.6).buffer(0)
    city = s.MultiPolygon([s.Polygon(p.exterior) for p in s.get_parts(city) if p.area > 260])
    return wards, dict(zip(GROUPS, areas)), city

def solve(areas, city, wards):
    loc = {i: np.array(project(*p), float) for i, p in {**SPOTS, **CORNERS}.items()}
    for i, a in areas.items():
        big = max(s.get_parts(a), key=lambda p: p.area)
        c = big.representative_point() if not big.covers(big.centroid) else big.centroid
        loc[i] = np.array([c.x, c.y])
    limits = {i: a.buffer(-10) for i, a in areas.items()}
    limits.update({i: wards[w].buffer(-8).intersection(city.buffer(-14)) for i, w in WARD.items()})
    home = {i: p.copy() for i, p in loc.items()}
    keys = list(loc)
    for step in range(900):
        for n, i in enumerate(keys):
            for j in keys[:n]:
                d = loc[i] - loc[j]
                dist = math.hypot(*d) or 1
                gap = 88 if i in areas and j in areas else 97
                if dist < gap:
                    push = d * .5 * (gap / dist - 1)
                    loc[i] = loc[i] + push
                    loc[j] = loc[j] - push
        for i in keys:
            if step < 700:
                loc[i] = loc[i] + (home[i] - loc[i]) * (.03 if i in areas else .05)
            if i in limits and not limits[i].covers(s.Point(*loc[i])):
                loc[i] = np.array(nearest_points(limits[i], s.Point(*loc[i]))[0].coords[0])
    return loc

def paths(geom):
    out = ''
    for poly in s.get_parts(geom):
        if poly.area < 30:
            continue
        for ring in [poly.exterior, *poly.interiors]:
            pts = [board(x, y) for x, y in ring.coords[:-1]]
            out += 'M' + 'L'.join('%d,%d' % p for p in pts) + 'Z'
    return out

def regions(path):
    wards, areas, city = build(path)
    loc = solve(areas, city, wards)
    regs, markers = {}, []
    for i in (*SPOTS, *CORNERS):
        x, y = loc[i]
        r = 46 if i in SPOTS else 42
        shape = s.affinity.scale(s.Point(x, y - 3).buffer(r, quad_segs=8), 1, .93)
        markers.append(shape)
        c = board(x, y)
        regs[i] = dict(c=c, zone=paths(shape), r=r + 4)
        if i in SPOTS:
            regs[i]['box'] = [c[0] - 44, c[1] - 44, 88, 79]
    for i, a in areas.items():
        regs[i] = dict(c=board(*loc[i]), r=42, zone=paths(a.difference(s.union_all(markers))))
    # 바다를 오가는 배: 부산항, 영도 앞, 해운대 앞
    return wards, areas, city, loc, regs

if __name__ == '__main__':
    wards, areas, city, loc, regs = regions(sys.argv[1])
    dest = ROOT / 'src/living/bs'
    dest.mkdir(exist_ok=True)
    (dest / 'map.json').write_text(json.dumps(dict(regions=regs, outline=paths(city)), ensure_ascii=False, separators=(',', ':')) + '\n')
    if len(sys.argv) > 2:
        import cv2
        im = np.full((1170, 1170, 3), (225, 190, 120), np.uint8)
        P = lambda g: np.array([[x - 448, y - 393] for x, y in g.coords], np.int32)
        for n, a in enumerate(areas.values()):
            for p in s.get_parts(a):
                cv2.fillPoly(im, [P(p.exterior)], [int(150 + 90 * ((n * k) % 7) / 7) for k in (2, 3, 5)])
                cv2.polylines(im, [P(p.exterior)], True, (60, 60, 60), 1)
        for p in s.get_parts(city):
            cv2.polylines(im, [P(p.exterior)], True, (0, 0, 160), 2)
        for i, (x, y) in loc.items():
            q = (int(x - 448), int(y - 393))
            cv2.circle(im, q, 46 if i in SPOTS else 42 if i in CORNERS else 14, (40, 40, 220) if i in SPOTS else (200, 60, 30), 2)
            cv2.putText(im, str(i), (q[0] - 14, q[1] + 8), 0, .8, (0, 0, 0), 2)
            if i not in areas and i not in SEA:
                assert city.contains(s.Point(x, y)), i
        cv2.imwrite(sys.argv[2], im)
