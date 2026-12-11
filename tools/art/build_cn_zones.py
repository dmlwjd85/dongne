"""충남편 지도 구역을 실제 시·군 경계로 만든다 (그림 위 시·군 자리에 맞춰 경계를 옮겨 얹고, 그림의 충남 땅 안만 남김).
쓰는 법: python3 build_cn_zones.py  → src/living/cn/art.js 의 REGIONS 에 zone(SVG 길) 을 채운다"""
import json, math, os, re
import numpy as np, cv2
from shapely.geometry import shape, Point
from shapely.ops import unary_union, polylabel
from scipy.interpolate import RBFInterpolator
HERE = os.path.dirname(os.path.abspath(__file__))
ARTJS = os.path.join(HERE, '../../src/living/cn/art.js')
src = open(ARTJS).read()
reg_m = re.search(r'"REGIONS":(\{.*?\})\};', src) or re.search(r'REGIONS:(\{.*?\})\};', src)
REG = json.loads(reg_m.group(1))
LAND = json.loads(re.search(r'\.LAND=(\[.*?\]);', src).group(1))
S = 2048
land = np.zeros((S, S), np.uint8)
for p in LAND: cv2.fillPoly(land, [np.array(p, np.int32)], 1)
# 시·군 실제 경계 (천안 두 구는 합침)
G = json.load(open(os.path.join(HERE, 'cn-geo.json')))
SG = {}
for f in G['features']:
    n = f['properties']['name'].replace('동남구', '').replace('서북구', '')
    SG.setdefault(n, []).append(shape(f['geometry']))
SG = {k: unary_union(v) for k, v in SG.items()}
KX = 111.32 * math.cos(math.radians(36.5))
km = lambda lon, lat: (lon * KX, lat * 111.0)
names = {k: v['name'] for k, v in REG.items()}
ctrl = [(k, n) for k, n in names.items() if n in SG]
A = np.array([km(*polylabel(SG[n], 0.001).coords[0]) for _, n in ctrl])
B = np.array([REG[k]['c'] for k, _ in ctrl], float)
# 1차 맞춤(아핀) + 남은 어긋남은 매끈한 휨(얇은 판 스플라인)
X = np.hstack([A, np.ones((len(A), 1))]); M, *_ = np.linalg.lstsq(X, B, rcond=None)
res = B - X @ M
rbf = RBFInterpolator(A, res, kernel='thin_plate_spline', smoothing=2.0)
def tr(pts):
    pts = np.asarray(pts, float); P = np.array([km(x, y) for x, y in pts])
    return np.hstack([P, np.ones((len(P), 1))]) @ M + rbf(P)
print('맞춤 오차(px)', np.round(np.abs(res).mean(0), 1))
lab = np.full((S, S), -1, np.int32)
keys = [k for k, _ in ctrl]
for j, (k, n) in enumerate(ctrl):
    for p in getattr(SG[n], 'geoms', [SG[n]]):
        cv2.fillPoly(lab, [np.round(tr(p.exterior.coords)).astype(np.int32)], j)
# 그림의 땅인데 어느 시·군에도 안 든 곳은 가장 가까운 시·군으로
has = (lab >= 0).astype(np.uint8)
_, nearest = cv2.distanceTransformWithLabels(1 - has, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.nonzero(has); idx = np.zeros(nearest.max() + 1, np.int32); idx[nearest[ys, xs]] = lab[ys, xs]
lab = np.where(has > 0, lab, idx[nearest])
lab[land == 0] = -1
# 명소·귀퉁이: 그 자리 둘레 작은 땅 조각을 오려 낸다
spots = [k for k in REG if k not in keys]
for i, k in enumerate(spots):
    m = np.zeros((S, S), np.uint8); x, y = REG[k]['c']; r = max(30, REG[k].get('r', 30) * 1.25)
    cv2.ellipse(m, (int(x), int(y)), (int(r), int(r * .85)), 0, 0, 360, 1, -1)
    lab[(m > 0) & (land > 0)] = 1000 + i
def path(mask):
    cnts, hier = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in cnts:
        if cv2.contourArea(c) < 12: continue
        c = cv2.approxPolyDP(c, 1.2, True).reshape(-1, 2)
        out.append('M' + 'L'.join(f'{x},{y}' for x, y in c) + 'Z')
    return ''.join(out)
for j, k in enumerate(keys): REG[k]['zone'] = path(lab == j)
for i, k in enumerate(spots):
    d = path(lab == 1000 + i)
    if d: REG[k]['zone'] = d
new = json.dumps(REG, ensure_ascii=False, separators=(',', ':'))
src = src[:reg_m.start(1)] + new + src[reg_m.end(1):]
open(ARTJS, 'w').write(src)
vis = np.zeros((S, S, 3), np.uint8); rng = np.random.default_rng(1)
cols = rng.integers(60, 255, (2000, 3))
vis[lab >= 0] = cols[lab[lab >= 0] % 2000]
cv2.imwrite('/tmp/cnzones.png', cv2.resize(vis, (1024, 1024)))
print('zones', sum(1 for v in REG.values() if 'zone' in v), '/', len(REG))
