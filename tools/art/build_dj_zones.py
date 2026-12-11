"""당진편 지도 구역(REGIONS.zone)을 땅만으로 만든다.
장소(c)마다 가장 가까운 곳끼리 나눈 조각(보로노이)을 지도 그림의 땅(base-gray.webp에서 바다가 투명한 곳 빼고) 안에서만 남긴다.
쓰는 법: python3 build_dj_zones.py  → src/living/regions.js 의 zone 을 채운다"""
import json, os, re
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '../..')
RJ = os.path.join(ROOT, 'src/living/regions.js')
src = open(RJ).read()
m = re.search(r'window\.REGIONS=(\{.*\});', src)
REG = json.loads(m.group(1))
G = json.loads(re.search(r'window.GEO=(\{.*?\});', open(os.path.join(ROOT, 'src/living/geo.js')).read()).group(1))
T = G['tiles']; S = 2048
cen = np.mean([t['c'] for t in T], 0)
corners = [i for i in (0, 9, 17, 26)]
inner = np.array([min(T[i]['q'], key=lambda p: (p[0] - cen[0]) ** 2 + (p[1] - cen[1]) ** 2) for i in corners], np.float32)
quad = np.zeros((S, S), np.uint8); cv2.fillPoly(quad, [np.round(inner).astype(np.int32)], 1)
gray = cv2.imread(os.path.join(ROOT, 'public/img/base-gray.webp'), cv2.IMREAD_UNCHANGED)
land = ((gray[..., 3] > 128) & (quad > 0)).astype(np.uint8)
land = cv2.morphologyEx(land, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
keys = [k for k in REG if REG[k].get('c')]
C = np.array([REG[k]['c'] for k in keys], np.float32)
yy, xx = np.mgrid[0:S, 0:S]
best = np.full((S, S), np.inf, np.float32); lab = np.full((S, S), -1, np.int32)
for j, (x, y) in enumerate(C):
    d = (xx - x) ** 2 + (yy - y) ** 2
    sel = d < best; best[sel] = d[sel]; lab[sel] = j
lab[land == 0] = -1
def path(mask):
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in cnts:
        if cv2.contourArea(c) < 12: continue
        c = cv2.approxPolyDP(c, 1.2, True).reshape(-1, 2)
        out.append('M' + 'L'.join(f'{x},{y}' for x, y in c) + 'Z')
    return ''.join(out)
for j, k in enumerate(keys):
    d = path(lab == j)
    if d: REG[k]['zone'] = d
    else: REG[k].pop('zone', None)
open(RJ, 'w').write(src[:m.start(1)] + json.dumps(REG, ensure_ascii=False, separators=(',', ':')) + src[m.end(1):])
print('zones', sum('zone' in v for v in REG.values()), '/', len(REG))
