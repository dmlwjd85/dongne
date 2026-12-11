"""당진편 가운데 지도를 실제 지도(행정동 경계 dj-geo.json + 명소 실제 좌표) 기준으로 다시 그린다.
판 그림(옛 base.webp)의 판·칸·단청 띠는 그대로 두고, 지도 테두리(짙은 선) 안쪽만 새로 그려 넣는다.
건물·명소 그림은 옛 지도에서 오려 둔 조각(public/img/r/N.webp 등)을 실제 자리에 옮겨 얹는다.

쓰는 법: python3 build_dj_map.py <옛 base.webp> <결과 폴더> <옛 조각 폴더 r/>
  옛 그림은 git 기록에서 꺼낸다: git show 37be631:public/img/base.webp > old-base.webp, 조각도 같은 커밋의 public/img/r/
  dj-regions-old.json = 옛 regions.js (이름·r·움직임 종류를 이어 받음)
결과: base.webp · base-s.webp · base-gray.webp · r/<칸>.webp · regions.json (src/living/regions.js 로 옮김)
"""
import json, math, os, sys, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, Point, Polygon, MultiPolygon, LineString, box
from shapely.ops import unary_union, polylabel
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
OLD, OUT = sys.argv[1], sys.argv[2]
SPR = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '../../public/img/r')
os.makedirs(OUT + '/r', exist_ok=True)
rng = np.random.default_rng(7); random.seed(7)

# ---------------------------------------------------------------- 좌표: 위도·경도 → 평평한 지도(S×S) → 판 그림(2048, 원근)
S = 2048
LON0, LAT0, SPAN = 126.642, 36.906, 43.0          # 가운데, 한 변 km
KX = 111.32 * math.cos(math.radians(36.9))
def fxy(lon, lat):
    return (((lon - LON0) * KX + SPAN / 2) / SPAN * S, ((LAT0 - lat) * 111.0 + SPAN / 2) / SPAN * S)
def fgeom(g):
    return affinity.affine_transform(affinity.translate(g, -LON0, -LAT0),
                                     [KX / SPAN * S, 0, 0, -111.0 / SPAN * S, S / 2, S / 2])
# 지도 테두리(짙은 선)의 네 꼭짓점: 위왼·위오·아래오·아래왼 (옛 판 그림에서 잰 값)
FRAME = np.float32([[655.1, 345.1], [1710.8, 546.3], [1513.6, 1630.2], [355.4, 1387.3]])
HM = cv2.getPerspectiveTransform(np.float32([[0, 0], [S, 0], [S, S], [0, S]]), FRAME)
def bxy(x, y):
    p = HM @ np.array([x, y, 1.0]); return float(p[0] / p[2]), float(p[1] / p[2])
def board_of(lon, lat):
    return bxy(*fxy(lon, lat))

# ---------------------------------------------------------------- 자료
G = json.load(open(os.path.join(HERE, 'dj-geo.json')))
DONG = {}; OTHER = []
for f in G['features']:
    g = fgeom(shape(f['geometry'])).buffer(0)
    if f['properties']['dj']: DONG[f['properties']['name']] = g
    else: OTHER.append((f['properties']['sgg'], g))
DJ = unary_union(list(DONG.values())).buffer(4).buffer(-4)
OTH = unary_union([g for _, g in OTHER]).buffer(4).buffer(-4).difference(DJ)
# 동끼리 틈(단순화 자국)은 가까운 동이 메운다
DONG = {n: g.buffer(3).intersection(DJ) for n, g in DONG.items()}
SGG = {}
for n, g in OTHER: SGG.setdefault(n, []).append(g)
SGG = {k: unary_union(v) for k, v in SGG.items()}

def mask_of(g, val=1, img=None, shrink=0):
    m = np.zeros((S, S), np.uint8) if img is None else img
    if shrink: g = g.buffer(-shrink)
    gs = getattr(g, 'geoms', [g])
    for p in gs:
        if p.is_empty: continue
        cv2.fillPoly(m, [np.round(np.array(p.exterior.coords)).astype(np.int32)], val, cv2.LINE_AA)
        for h in p.interiors:
            cv2.fillPoly(m, [np.round(np.array(h.coords)).astype(np.int32)], 0, cv2.LINE_AA)
    return m

def noise(scale, amp, seed):
    r = np.random.default_rng(seed)
    n = r.standard_normal((S // scale + 2, S // scale + 2)).astype(np.float32)
    n = cv2.resize(n, (S, S), interpolation=cv2.INTER_CUBIC)
    return n / (n.std() + 1e-6) * amp

def mix(img, color, a):
    a = np.clip(a, 0, 1)[..., None]
    img[:] = img * (1 - a) + np.array(color, np.float32) * a

# ---------------------------------------------------------------- 1) 바다
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
land_dj = mask_of(DJ).astype(np.float32)
land_ot = mask_of(OTH).astype(np.float32)
land = np.clip(land_dj + land_ot, 0, 1)
t = (xx + yy) / (2 * S)
img = np.zeros((S, S, 3), np.float32)
for c in range(3):
    img[..., c] = (1 - t) * [134, 202, 230][c] + t * [100, 178, 218][c]
img += noise(180, 4, 1)[..., None]
sea = (land < 0.5).astype(np.uint8)
sea = 1 - cv2.morphologyEx(1 - sea, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
dsea = cv2.distanceTransform(sea, cv2.DIST_L2, 5)
mix(img, (168, 224, 236), np.clip(1 - dsea / 34, 0, 1) * 0.85 * sea)          # 얕은 물
mix(img, (232, 246, 248), ((dsea > 1.5) & (dsea < 5.5)).astype(np.float32) * 0.55)  # 물거품 선
# 물결 무늬
wave = Image.new('L', (S, S), 0); wd = ImageDraw.Draw(wave)
for _ in range(220):
    x, y = rng.uniform(0, S), rng.uniform(0, S)
    if dsea[int(min(y, S - 1)), int(min(x, S - 1))] < 46: continue
    w = rng.uniform(16, 26)
    for k in range(2 if rng.random() < .6 else 1):
        ox = x + k * w * 1.05
        wd.arc([ox - w / 2, y - w / 3, ox + w / 2, y + w / 3], 200, 340, fill=255, width=4)
wave = cv2.GaussianBlur(np.asarray(wave, np.float32) / 255, (3, 3), 0.8)
mix(img, (240, 250, 252), wave * 0.75)

# ---------------------------------------------------------------- 2) 이웃 땅(당진 밖): 한지색, 옅은 산
ot = land_ot
oc = np.zeros_like(img)
oc[:] = (238, 230, 207)
oc += noise(90, 3, 2)[..., None]
hills = np.zeros((S, S), np.float32)
for _ in range(70):
    x, y = rng.uniform(0, S), rng.uniform(0, S)
    if ot[int(y), int(x)] < .5: continue
    cv2.ellipse(hills, (int(x), int(y)), (int(rng.uniform(30, 70)), int(rng.uniform(14, 26))), 0, 180, 360, 1, -1, cv2.LINE_AA)
hills = cv2.GaussianBlur(hills, (0, 0), 6) * ot
mix(oc, (212, 222, 184), hills * 0.8)
img = img * (1 - ot[..., None]) + oc * ot[..., None]
# 시·군 경계 (옅은 점선)
bl = Image.new('L', (S, S), 0); bd = ImageDraw.Draw(bl)
for n, g in SGG.items():
    for p in getattr(g, 'geoms', [g]):
        cs = list(p.exterior.coords)
        for i in range(0, len(cs) - 1):
            if i % 3 == 2: continue
            bd.line([cs[i], cs[i + 1]], fill=255, width=3)
bl = np.asarray(bl, np.float32) / 255 * ot * (dsea > 6)
mix(img, (196, 180, 150), bl * 0.6)

# ---------------------------------------------------------------- 3) 당진 땅: 두께(벼랑) → 동마다 풀밭 색 → 모래사장
DONG_ORDER = sorted(DONG)
LAB = np.full((S, S), -1, np.int16)
for i, n in enumerate(DONG_ORDER):
    m = mask_of(DONG[n])
    LAB[m > 0] = i
djm = (land_dj > .5).astype(np.uint8)
shift = 11
edge = np.zeros((S, S), np.float32); edge[shift:] = land_dj[:-shift]
edge = cv2.GaussianBlur(edge * (1 - land_dj) * (1 - land_ot), (3, 3), 0.8)
mix(img, (172, 136, 92), edge)
mix(img, (128, 98, 66), edge * np.clip((dsea - 0) / 30, 0, 1) * 0)
PAL = [(166, 210, 116), (156, 204, 110), (176, 214, 126), (160, 202, 108), (170, 208, 120), (152, 198, 104), (180, 214, 130)]
grass = np.zeros_like(img)
for i in range(len(DONG_ORDER)):
    grass[LAB == i] = PAL[i % len(PAL)]
grass[LAB < 0] = PAL[0]
grass += noise(150, 7, 3)[..., None] + noise(36, 3, 4)[..., None]
img = img * (1 - land_dj[..., None]) + grass * land_dj[..., None]
dcoast = cv2.distanceTransform(djm, cv2.DIST_L2, 5)
near_sea = cv2.dilate(sea, np.ones((11, 11), np.uint8)) * djm
mix(img, (238, 222, 170), ((dcoast < 7) & (near_sea > 0)).astype(np.float32) * 0.92)
mix(img, (124, 166, 88), ((dcoast >= 7) & (dcoast < 9.5) & (near_sea > 0)).astype(np.float32) * 0.4)

# ---------------------------------------------------------------- 4) 삽교호·삽교천: 당진 동쪽 경계를 따라 흐르는 물 (북쪽이 넓은 호수)
def lonlat_y(lat): return fxy(LON0, lat)[1]
border = DJ.boundary.intersection(OTH.buffer(8))
wl = Image.new('L', (S, S), 0); wdr = ImageDraw.Draw(wl)
x_min = fxy(126.765, 0)[0]
for seg in getattr(border, 'geoms', [border]):
    if seg.length < 4 or seg.geom_type != 'LineString': continue
    cs = list(seg.coords)
    for a, b in zip(cs, cs[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if mx < x_min or my < lonlat_y(36.905) or my > lonlat_y(36.775): continue
        # 위도에 따라 폭: 방조제 쪽(북) 넓고 남쪽으로 갈수록 좁은 내
        k = (my - lonlat_y(36.905)) / (lonlat_y(36.775) - lonlat_y(36.905))
        w = int(round(44 * (1 - k) ** 1.6 + 10))
        wdr.line([a, b], fill=255, width=w, joint='curve')
        wdr.ellipse([mx - w / 2, my - w / 2, mx + w / 2, my + w / 2], fill=255)
water = cv2.GaussianBlur(np.asarray(wl, np.float32) / 255, (5, 5), 1.2)
wmask = (water > .5).astype(np.uint8)
mix(img, (138, 204, 228), water)
dw = cv2.distanceTransform(1 - wmask, cv2.DIST_L2, 5)
mix(img, (236, 220, 170), ((dw > 0) & (dw < 4)).astype(np.float32) * 0.9 * djm)
img_water = np.maximum(sea, wmask)

# ---------------------------------------------------------------- 5) 길(동 경계) · 논밭 · 숲 · 마을 · 시내
CITY = {'당진1동', '당진2동', '당진3동'}
lay = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
ld = ImageDraw.Draw(lay, 'RGBA')
def poly_rings(g):
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        yield list(p.exterior.coords)
# 시내: 밝은 바닥 + 바둑판 길 + 작은 지붕들
_dc = Point(*fxy(126.6458, 36.8897))
DOWNTOWN = unary_union([_dc.buffer(92)] + [Point(_dc.x + 80 * math.cos(a), _dc.y + 62 * math.sin(a)).buffer(rng.uniform(28, 46)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]).simplify(2)
for n in CITY:
    g = DONG[n].intersection(DOWNTOWN)
    if g.is_empty: continue
    cm = mask_of(g.buffer(-3)).astype(bool)
    city = Image.new('RGBA', (S, S), (0, 0, 0, 0)); cd = ImageDraw.Draw(city)
    for r in poly_rings(g.buffer(-3)): cd.polygon(r, fill=(226, 226, 204, 255))
    x0, y0, x1, y1 = g.bounds; ang = math.radians(12)
    for k in np.arange(-400, 600, 30):
        for (ax, ay), (bx, by) in [((x0 - 300, y0 + k), (x1 + 300, y0 + k + (x1 - x0 + 600) * math.tan(ang))), ((x0 + k, y0 - 300), (x0 + k - (y1 - y0 + 600) * math.tan(ang), y1 + 300))]:
            cd.line([(ax, ay), (bx, by)], fill=(248, 244, 228, 255), width=5)
    roofs = [(214, 120, 104), (120, 150, 196), (232, 196, 120), (150, 176, 150), (206, 206, 214), (232, 150, 140)]
    for _ in range(int(g.area / 260)):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if not (0 <= int(x) < S and 0 <= int(y) < S and cm[int(y), int(x)]): continue
        w, h = rng.uniform(7, 13), rng.uniform(6, 11)
        c = roofs[rng.integers(len(roofs))]
        cd.rectangle([x, y, x + w, y + h], fill=c + (255,), outline=(120, 110, 100, 200))
    ca = np.asarray(city).copy(); ca[..., 3] = (ca[..., 3] * cm)
    lay.alpha_composite(Image.fromarray(ca))
ld = ImageDraw.Draw(lay, 'RGBA')

def inside(m, x, y, pad=0):
    xi, yi = int(x), int(y)
    return 0 <= xi < S and 0 <= yi < S and m[yi, xi]
RURAL = list(DONG_ORDER)
dtm = mask_of(DOWNTOWN.buffer(14)).astype(bool)
ero = {n: cv2.erode(mask_of(DONG[n]), np.ones((25, 25), np.uint8)).astype(bool) & ~dtm for n in RURAL}
ero = {n: m & ~wmask.astype(bool) for n, m in ero.items()}
# 숲 자리(산): 동마다 몇 군데. 논밭은 숲과 겹치지 않게
FIELD = [(190, 224, 112), (128, 188, 80), (236, 206, 92), (190, 158, 102), (128, 196, 190), (166, 214, 96), (222, 216, 98)]
forest_pts = []
for n in RURAL:
    m = ero[n]; ys, xs = np.nonzero(m)
    if len(xs) == 0: continue
    k = max(1, int(DONG[n].area / 52000))
    for _ in range(k):
        j = rng.integers(len(xs)); forest_pts.append((xs[j], ys[j], rng.uniform(34, 60)))
occupied = np.zeros((S, S), bool)
def near_forest(x, y, pad=0):
    return any((x - fx) ** 2 + (y - fy) ** 2 < (fr + pad) ** 2 for fx, fy, fr in forest_pts)
# 논밭 묶음
for n in RURAL:
    m = ero[n]; ys, xs = np.nonzero(m)
    if len(xs) == 0: continue
    cnt = int(DONG[n].area / 3500)
    for _ in range(cnt):
        j = rng.integers(len(xs)); cx, cy = xs[j], ys[j]
        if near_forest(cx, cy, 30) or occupied[cy, cx]: continue
        a = math.radians(rng.uniform(-25, 25)); ca, sa = math.cos(a), math.sin(a)
        rows, cols = rng.integers(2, 4), rng.integers(2, 5)
        cw, ch, gap = rng.uniform(30, 42), rng.uniform(22, 30), 5
        for r_ in range(rows):
            for c_ in range(cols):
                ox = (c_ - cols / 2) * (cw + gap); oy = (r_ - rows / 2) * (ch + gap)
                pts = [(ox, oy), (ox + cw, oy), (ox + cw, oy + ch), (ox, oy + ch)]
                pts = [(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in pts]
                if not all(inside(m, x, y) for x, y in pts): continue
                if any(occupied[int(y), int(x)] for x, y in pts): continue
                col = FIELD[rng.integers(len(FIELD))]
                ld.polygon(pts, fill=col + (255,), outline=tuple(int(v * .78) for v in col) + (255,), width=2)
                if col == (190, 158, 102):  # 갈아 놓은 밭: 고랑
                    for q in np.linspace(.2, .8, 4):
                        p0 = (pts[0][0] + (pts[3][0] - pts[0][0]) * q, pts[0][1] + (pts[3][1] - pts[0][1]) * q)
                        p1 = (pts[1][0] + (pts[2][0] - pts[1][0]) * q, pts[1][1] + (pts[2][1] - pts[1][1]) * q)
                        ld.line([p0, p1], fill=(150, 126, 84, 255), width=2)
                if col == (128, 196, 190):  # 물 댄 논: 모 줄
                    for q in np.linspace(.25, .75, 3):
                        p0 = (pts[0][0] + (pts[1][0] - pts[0][0]) * q, pts[0][1] + (pts[1][1] - pts[0][1]) * q)
                        p1 = (pts[3][0] + (pts[2][0] - pts[3][0]) * q, pts[3][1] + (pts[2][1] - pts[3][1]) * q)
                        ld.line([p0, p1], fill=(110, 170, 110, 255), width=2)
        rr = int(max(rows * (ch + gap), cols * (cw + gap)) * .6)
        cv2.circle(occupied.view(np.uint8), (int(cx), int(cy)), rr, 1, -1)
# 산(둥근 언덕) + 숲
TREE = [(92, 152, 76), (78, 140, 70), (108, 166, 82), (70, 128, 64)]
trees = []
for fx, fy, fr in forest_pts:
    owner = DONG_ORDER[LAB[int(fy), int(fx)]] if LAB[int(fy), int(fx)] >= 0 else None
    m = ero.get(owner)
    if m is None: continue
    hill = [(fx + fr * 1.15 * math.cos(t), fy + fr * .62 * math.sin(t) + fr * .15) for t in np.linspace(math.pi, 2 * math.pi, 24)]
    hl = Image.new('L', (S, S), 0); hd = ImageDraw.Draw(hl)
    hd.ellipse([fx - fr * 1.15, fy - fr * .5, fx + fr * 1.15, fy + fr * .75], fill=200)
    ha = np.asarray(hl).copy(); ha[~m] = 0
    lay.paste(Image.new('RGBA', (S, S), (138, 186, 96, 255)), (0, 0), Image.fromarray(ha))
    ld = ImageDraw.Draw(lay, 'RGBA')
    for _ in range(int(fr * .45)):
        a = rng.uniform(0, 2 * math.pi); d = math.sqrt(rng.uniform(0, 1)) * fr
        x, y = fx + d * math.cos(a) * 1.1, fy + d * math.sin(a) * .7
        if inside(m, x, y): trees.append((x, y, rng.uniform(7, 11.5)))
# 길가·들판 외딴 나무
for n in RURAL:
    m = ero[n]; ys, xs = np.nonzero(m)
    if len(xs) == 0: continue
    for _ in range(int(DONG[n].area / 6000)):
        j = rng.integers(len(xs)); x, y = xs[j], ys[j]
        if not occupied[y, x]: trees.append((x, y, rng.uniform(6, 9)))
for x, y, r in sorted(trees, key=lambda t: t[1]):
    c = TREE[rng.integers(len(TREE))]
    ld.ellipse([x - r * 1.05 + 3, y - r * .45 + r * .75, x + r * 1.05 + 3, y + r * .45 + r * .75], fill=(60, 100, 50, 70))
    ld.ellipse([x - r, y - r, x + r, y + r], fill=c + (255,), outline=tuple(int(v * .7) for v in c) + (255,), width=2)
    ld.ellipse([x - r * .55, y - r * .7, x + r * .05, y - r * .1], fill=tuple(min(255, int(v * 1.25)) for v in c) + (255,))
# 길: 동 경계를 따라 크림색 길
roads = Image.new('RGBA', (S, S), (0, 0, 0, 0)); rd = ImageDraw.Draw(roads)
lines = []
for n in DONG_ORDER:
    for r in poly_rings(DONG[n].buffer(-1.5).simplify(1.2)):
        lines.append(r)
for r in lines: rd.line(r, fill=(196, 176, 132, 255), width=11, joint='curve')
for r in lines: rd.line(r, fill=(250, 244, 222, 255), width=7, joint='curve')
ra = np.asarray(roads).copy()
keep = (djm.astype(bool) & ~cv2.dilate(sea, np.ones((9, 9), np.uint8)).astype(bool) & ~wmask.astype(bool))
ra[..., 3] = ra[..., 3] * keep
lay.alpha_composite(Image.fromarray(ra))

# 이웃 고장·바다 이름 (흐린 붓글씨 느낌)
FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
ld = ImageDraw.Draw(lay, 'RGBA')
def label(text, lon, lat, size, col):
    f = ImageFont.truetype(FONT, size); x, y = fxy(lon, lat)
    w = ld.textlength(text, font=f)
    ld.text((x - w / 2, y - size / 2), text, font=f, fill=col, stroke_width=3, stroke_fill=(250, 246, 232, 200))
for t_, lo, la in [('서산시', 126.43, 36.80), ('예산군', 126.70, 36.73), ('아산시', 126.86, 36.75), ('평택시', 126.855, 37.06)]:
    label(t_, lo, la, 46, (150, 128, 96, 220))
label('아 산 만', 126.80, 37.04, 44, (70, 130, 170, 200))
label('서  해', 126.62, 37.075, 52, (70, 130, 170, 200))

flat = np.asarray(lay.convert('RGB')).astype(np.float32)
cv2.imwrite('/tmp/map/flat.png', cv2.cvtColor(np.clip(flat, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print('flat ok')

# ================================================================ 판 그림에 얹기
old = cv2.imread(OLD, cv2.IMREAD_UNCHANGED).astype(np.float32)   # BGRA
SM = 1200
small = cv2.resize(cv2.cvtColor(flat, cv2.COLOR_RGB2BGR), (SM, SM), interpolation=cv2.INTER_AREA)
HS = HM @ np.diag([S / SM, S / SM, 1.0])
warp = cv2.warpPerspective(small, HS, (2048, 2048), flags=cv2.INTER_LINEAR)
inner = cv2.warpPerspective(np.ones((SM, SM), np.float32), HS, (2048, 2048), flags=cv2.INTER_LINEAR)
inner = cv2.erode(inner, np.ones((3, 3), np.uint8))
board = old.copy()
board[..., :3] = old[..., :3] * (1 - inner[..., None]) + warp * inner[..., None]
cv2.polylines(board, [np.round(FRAME * 4).astype(np.int32)], True, (40, 42, 22, 255), 5, cv2.LINE_AA, 2)
djb = cv2.warpPerspective(cv2.resize(djm.astype(np.float32), (SM, SM), interpolation=cv2.INTER_AREA), HS, (2048, 2048))

def bpoly(g):
    """평평한 지도 도형 → 판 그림 좌표 도형"""
    def tr(x, y, z=None):
        x = np.asarray(x); y = np.asarray(y)
        P = HM @ np.vstack([x, y, np.ones_like(x)])
        return P[0] / P[2], P[1] / P[2]
    from shapely.ops import transform
    return transform(tr, g)

# ---------------------------------------------------------------- 건물·명소 조각
def load_spr(name):
    p = os.path.join(SPR, name)
    return cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32)
def cut_old(x, y, w, h, fg_inset=0.12):
    """옛 지도에서 네모 안의 그림을 그랩컷으로 오린다 (둘레는 배경)"""
    src = old[..., :3].astype(np.uint8)
    pad = 14
    X0, Y0 = x - pad, y - pad
    roi = src[Y0:y + h + pad, X0:x + w + pad].copy()
    mask = np.zeros(roi.shape[:2], np.uint8)
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(roi, mask, (pad, pad, w, h), bg, fg, 6, cv2.GC_INIT_WITH_RECT)
    m = ((mask == 1) | (mask == 3)).astype(np.uint8)
    if m.sum() < w * h * .15:  # 그랩컷이 못 잡으면 네모 안 둥근 모양
        m = np.zeros_like(m); cv2.ellipse(m, (pad + w // 2, pad + h // 2), (w // 2, h // 2), 0, 0, 360, 1, -1)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1: m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    a = cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0.8)
    ys, xs = np.nonzero(a > 0.05)
    out = np.dstack([roi.astype(np.float32), a * 255])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out
CUTS = {
    'ami': (1195, 995, 125, 95),      # 담쟁이 미술관
    'dome': (813, 1046, 70, 56),      # 온실
    'ship': (1486, 920, 100, 92),     # 함상공원 배
    'harbor': (936, 556, 118, 84),    # 고깃배 선착장
    'rest': (1448, 776, 110, 82),     # 섬 휴게소(행담도)
}
cut = {k: cut_old(*v) for k, v in CUTS.items()}

def P(lat, lon): return board_of(lon, lat)
def dong_pt(n):
    c = polylabel(DONG[n], tolerance=1.0); return bxy(c.x, c.y)
# 칸 번호 → (이름, 자리, 조각, 크기, 설명)
ITEMS = {
    '0': ('출발', P(36.8897, 126.6458), 'r:0', .80, '당진시청(수청동) 36.890, 126.646'),
    '1': ('대호지면', dong_pt('대호지면'), 'r:1', .9, '대호지면 가운데'),
    '2': ('안국사지', P(36.838, 126.583), 'r:2', .55, '정미면 수당리(안국사지 터) 약 36.838, 126.583'),
    '3': ('정미면', dong_pt('정미면'), 'r:1', .8, '정미면 가운데'),
    '5': ('우강면', dong_pt('우강면'), 'r:5', .55, '우강면 가운데'),
    '6': ('솔뫼성지', P(36.8200, 126.7859), 'r:6', .62, '우강면 송산리 36.820, 126.786'),
    '7': ('순성면', dong_pt('순성면'), 'r:1', .85, '순성면 가운데'),
    '8': ('아미미술관', P(36.862, 126.680), 'c:ami', .62, '순성면 성북리 36.862, 126.680'),
    '9': ('무인도(난지도)', None, 'r:9', .75, '석문면 난지도(대난지도)'),
    '10': ('면천면', dong_pt('면천면'), 'r:1', .8, '면천면 가운데'),
    '11': ('면천읍성', P(36.8185, 126.668), 'r:11', .55, '면천면 성상리(골정지 옆) 36.819, 126.668'),
    '12': ('고대면', dong_pt('고대면'), 'r:12', .55, '고대면 가운데'),
    '13': ('송산면', dong_pt('송산면'), 'r:13', .9, '송산면 가운데'),
    '14': ('장고항', P(37.0213, 126.5547), 'r:14', .9, '석문면 장고항리 37.021, 126.555'),
    '15': ('석문면', dong_pt('석문면'), 'r:15', .7, '석문면 가운데'),
    '16': ('왜목마을', P(37.0445, 126.5261), 'r:16', .55, '석문면 교로리 37.045, 126.526'),
    '17': ('축제(기지시줄다리기)', P(36.8985, 126.733), 'r:17', .7, '송악읍 기지시리 약 36.899, 126.733'),
    '18': ('합덕읍', dong_pt('합덕읍'), 'r:1', .85, '합덕읍 가운데'),
    '19': ('신리성지', P(36.7626, 126.7711), 'r:19', .62, '합덕읍 신리 36.763, 126.771'),
    '20': ('합덕제', P(36.8099, 126.7640), 'r:20', .5, '합덕읍 성동리 36.810, 126.764'),
    '22': ('신평면', dong_pt('신평면'), 'r:22', .55, '신평면 가운데'),
    '23': ('삽교호', P(36.889, 126.825), 'r:23', .55, '신평면 운정리 삽교호관광지 36.889, 126.825'),
    '24': ('송악읍', P(36.968, 126.742), 'r:24', .52, '송악읍 북쪽 바닷가(제철소)'),
    '25': ('한진포구', P(36.9708, 126.7826), 'c:harbor', .6, '송악읍 한진리 36.971, 126.783'),
    '26': ('여행', None, None, 1, '서해대교(송악 ↔ 행담도 ↔ 평택)'),
    '27': ('필경사', P(36.952, 126.772), 'r:27', .55, '송악읍 부곡리 36.952, 126.772'),
    '28': ('당진3동', None, 'r:28', .7, '시내 서쪽'),
    '30': ('당진1동', None, 'r:30', .62, '시내 가운데(읍내동)'),
    '33': ('당진2동', None, 'r:33', .62, '시내 동쪽(수청동)'),
    '34': ('삼선산수목원', P(36.907, 126.590), 'c:dome', .8, '고대면 36.907, 126.590'),
}
# 시내 세 동은 시청 둘레에 모아 둔다(동 경계 안 쪽으로 조금씩)
cx0, cy0 = P(36.8897, 126.6458)
ITEMS['30'] = ITEMS['30'][:1] + ((cx0 - 52, cy0 + 26),) + ITEMS['30'][2:]
ITEMS['33'] = ITEMS['33'][:1] + ((cx0 + 58, cy0 + 4),) + ITEMS['33'][2:]
ITEMS['28'] = ITEMS['28'][:1] + ((cx0 - 40, cy0 - 30),) + ITEMS['28'][2:]
# 난지도: 가장 큰 섬
isl = max([g for g in getattr(DJ, 'geoms', [DJ]) if g.area < DJ.area * 0.2 and g.centroid.x < S * 0.2], key=lambda g: g.area)
ITEMS['9'] = ITEMS['9'][:1] + (bxy(isl.centroid.x, isl.centroid.y + 10),) + ITEMS['9'][2:]

spr = {}
for k, (name, at, src, sc, why) in ITEMS.items():
    if not src: continue
    im = load_spr(src[2:] + '.webp') if src.startswith('r:') else cut[src[2:]]
    h, w = im.shape[:2]
    sc *= 1.12
    im = cv2.resize(im, (max(1, round(w * sc)), max(1, round(h * sc))), interpolation=cv2.INTER_AREA)
    spr[k] = im
# 자리: 조각 아래 가운데가 그 장소. 겹치면 조금씩 비켜 놓는다(멀리 가지는 않게)
place = {}
for k, im in spr.items():
    x, y = ITEMS[k][1]; h, w = im.shape[:2]
    place[k] = [x - w / 2, y - h * .78, w, h]
home = {k: v[:2] for k, v in place.items()}
for it in range(120):
    moved = False
    ks = list(place)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = place[ks[i]], place[ks[j]]
            ox = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]); oy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
            if ox > 6 and oy > 6:
                ax, ay = a[0] + a[2] / 2, a[1] + a[3] / 2; bx_, by_ = b[0] + b[2] / 2, b[1] + b[3] / 2
                dx, dy = bx_ - ax, by_ - ay; d = math.hypot(dx, dy) or 1
                st = min(ox, oy) * .25
                for kk, sgn in ((ks[i], -1), (ks[j], 1)):
                    if kk in ('30', '33', '28', '0'): continue  # 시내는 겹쳐도 된다
                    place[kk][0] += sgn * dx / d * st; place[kk][1] += sgn * dy / d * st
                moved = True
    for k in place:
        hx, hy = home[k]; dx, dy = place[k][0] - hx, place[k][1] - hy; d = math.hypot(dx, dy)
        if d > 40: place[k][0] = hx + dx / d * 40; place[k][1] = hy + dy / d * 40
    if not moved: break

def paste(dst, im, x, y, shadow=True):
    h, w = im.shape[:2]; x, y = int(round(x)), int(round(y))
    a = im[..., 3:4] / 255
    if shadow:
        sh = cv2.GaussianBlur(im[..., 3], (0, 0), 3.0) / 255 * .30
        sx, sy = x + 5, y + 4
        r = dst[sy:sy + h, sx:sx + w, :3]; r[:] = r * (1 - sh[..., None]) + np.array([30, 50, 40], np.float32) * sh[..., None]
    r = dst[y:y + h, x:x + w, :3]; r[:] = r * (1 - a) + im[..., :3] * a
# 서해대교: 송악 바닷가 → 행담도 → 평택 바닷가 (판 그림 위에 직접 그린다)
hd = min([g for g in getattr(DJ, 'geoms', [DJ])], key=lambda g: g.centroid.distance(Point(*fxy(126.8316, 36.9472))))
main = max(getattr(DJ, 'geoms', [DJ]), key=lambda g: g.area)
from shapely.ops import nearest_points
hc = hd.centroid
p_s = nearest_points(main, hc)[0]
p_n = nearest_points(OTH, Point(*fxy(126.846, 36.988)))[0]
bpts = [bxy(p_s.x, p_s.y), bxy(hc.x, hc.y), bxy(p_n.x, p_n.y)]
def bridge(dst):
    pts = np.array(bpts)
    cv2.polylines(dst, [np.round(pts * 4).astype(np.int32)], False, (110, 104, 98, 255), 12, cv2.LINE_AA, 2)
    cv2.polylines(dst, [np.round(pts * 4).astype(np.int32)], False, (214, 212, 208, 255), 8, cv2.LINE_AA, 2)
    cv2.polylines(dst, [np.round(pts * 4).astype(np.int32)], False, (180, 178, 176, 255), 1, cv2.LINE_AA, 2)
    a, b = pts[1], pts[2]
    for t in (.35, .72):
        q = a + (b - a) * t; top = (q[0], q[1] - 58)
        for s_ in (-1, 1):
            for k in range(1, 6):
                e = q + (b - a) * (s_ * k * .045)
                cv2.line(dst, (int(top[0] * 4), int(top[1] * 4)), (int(e[0] * 4), int(e[1] * 4)), (200, 200, 205, 255), 1, cv2.LINE_AA, 2)
        for dx in (-5, 5):
            cv2.line(dst, (int((q[0] + dx) * 4), int((q[1] + 2) * 4)), (int((top[0] + dx * .35) * 4), int(top[1] * 4)), (90, 90, 96, 255), 6, cv2.LINE_AA, 2)
            cv2.line(dst, (int((q[0] + dx) * 4), int((q[1] + 2) * 4)), (int((top[0] + dx * .35) * 4), int(top[1] * 4)), (232, 232, 236, 255), 4, cv2.LINE_AA, 2)
        cv2.line(dst, (int((q[0] - 4) * 4), int((q[1] - 30) * 4)), (int((q[0] + 4) * 4), int((q[1] - 30) * 4)), (232, 232, 236, 255), 3, cv2.LINE_AA, 2)
bridge(board)
# 행담도 휴게소, 함상공원 배, 마을 조각들
extra = []
rest = cv2.resize(cut['rest'], None, fx=.55, fy=.55, interpolation=cv2.INTER_AREA)
hx, hy = bpts[1]; extra.append((rest, hx - rest.shape[1] / 2 + 8, hy - rest.shape[0] * .6))
ship = cv2.resize(cut['ship'], None, fx=.55, fy=.55, interpolation=cv2.INTER_AREA)
# 배는 삽교호 둘레 물 위 (평평한 지도에서 가까운 물)
wx, wy = fxy(126.8355, 36.8975)
ys_, xs_ = np.nonzero(img_water.astype(bool))
j = np.argmin((xs_ - wx) ** 2 + (ys_ - wy) ** 2); sx_, sy_ = bxy(xs_[j] + 6, ys_[j] + 4)
extra.append((ship, sx_ - ship.shape[1] / 2, sy_ - ship.shape[0] * .7))
order = sorted([(place[k][1] + place[k][3], 'k', k) for k in place] + [(e[2] + e[0].shape[0], 'e', i) for i, e in enumerate(extra)])
landspr = np.zeros((2048, 2048), np.float32)
for _, t_, k in order:
    if t_ == 'k':
        x, y, w, h = place[k]; paste(board, spr[k], x, y)
        ax_, ay_ = x + w / 2, y + h * .8
        if djb[int(ay_), int(ax_)] > .5:
            landspr[int(round(y)):int(round(y)) + h, int(round(x)):int(round(x)) + w] = np.maximum(landspr[int(round(y)):int(round(y)) + h, int(round(x)):int(round(x)) + w], spr[k][..., 3] / 255)
    else:
        im, x, y = extra[k]; paste(board, im, x, y)

out_rgba = np.clip(board, 0, 255).astype(np.uint8)
cv2.imwrite(OUT + '/base.webp', out_rgba, [cv2.IMWRITE_WEBP_QUALITY, 90])
cv2.imwrite(OUT + '/base-s.webp', cv2.resize(out_rgba, (1024, 1024), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 88])
# 흑백 층: 당진 땅(과 땅 위 건물)만 흑백, 바다·이웃 고장은 투명 → 처음부터 컬러
lum = board[..., 0] * .114 + board[..., 1] * .587 + board[..., 2] * .299
g_ = np.clip(lum * .98, 0, 255)
landa = np.maximum(cv2.dilate(djb, np.ones((3, 3), np.uint8)), landspr)
amask = 1 - inner * (1 - landa)
cv2.imwrite(OUT + '/base-gray.webp', np.dstack([g_, g_, g_, board[..., 3] * amask]).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
print('board ok')
import pickle
pickle.dump(dict(place=place, ITEMS=ITEMS, bpts=bpts, spr={k: v for k, v in spr.items()}), open('/tmp/map/stage.pkl', 'wb'))

# ================================================================ 칸 → 지도 구역(REGIONS)
OLDREG = json.load(open(os.path.join(HERE, 'dj-regions-old.json')))
Hinv = np.linalg.inv(HM)
def fl(x, y):
    p = Hinv @ np.array([x, y, 1.0]); return p[0] / p[2], p[1] / p[2]
water_f = img_water.astype(bool)
def is_water(x, y):
    fx_, fy_ = fl(x, y); return 0 <= fx_ < S and 0 <= fy_ < S and water_f[int(fy_), int(fx_)]
def boat_path(x, y):
    """그 장소 가까운 물 위에 배가 오갈 짧은 뱃길(판 좌표)"""
    best = None
    for r in range(20, 260, 12):
        for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
            px, py = x + r * math.cos(a), y + r * math.sin(a) * .8
            ax_, ay_, bx_, by_ = px - 45, py - 14, px + 45, py + 14
            if all(is_water(*q) for q in [(ax_, ay_), (bx_, by_), (px, py), ((ax_ + px) / 2, (ay_ + py) / 2), ((bx_ + px) / 2, (by_ + py) / 2)]):
                best = [[round(ax_), round(ay_)], [round(bx_), round(by_)], [round(px - 20), round(py + 2)]]; break
        if best: break
    return best
road_lines = [LineString(r) for n in DONG_ORDER for r in poly_rings(DONG[n].buffer(-1.5).simplify(1.2))]
def road_path(x, y):
    fx_, fy_ = fl(x, y); p = Point(fx_, fy_)
    ln = min(road_lines, key=lambda l: l.distance(p))
    t = ln.project(p); L = 150
    a = ln.interpolate(max(0, t - L / 2)); b = ln.interpolate(min(ln.length, t + L / 2))
    A, B = bxy(a.x, a.y), bxy(b.x, b.y)
    return [round(A[0]), round(A[1])], [round(B[0]), round(B[1])]

def path_d(g):
    parts = []
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty or p.area < 20: continue
        for ring in [p.exterior, *p.interiors]:
            cs = list(ring.coords)[:-1]
            parts.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in cs) + 'Z')
    return ''.join(parts)

landb = bpoly(DJ).buffer(0)
spot_zone = {}
REG = {}
for k, (name, at, src, sc, why) in ITEMS.items():
    o = OLDREG.get(k, {})
    reg = {'name': o.get('name', name)}
    if k in place:
        x, y, w, h = place[k]
        reg['box'] = [round(x), round(y), w, h]
        reg['img'] = f'img/r/{k}.webp'
        cx_, cy_ = x + w / 2, y + h * .7
    elif k == '26':
        xs_ = [p[0] for p in bpts]; ys_ = [p[1] for p in bpts]
        cx_, cy_ = (bpts[1][0] + bpts[2][0]) / 2, (bpts[1][1] + bpts[2][1]) / 2 - 20
        reg['box'] = [round(min(xs_)), round(min(ys_) - 58), round(max(xs_) - min(xs_)), round(max(ys_) - min(ys_) + 58)]
    lab_pt = at if k in [kk for kk in ITEMS if ITEMS[kk][0] in DONG] else (cx_, cy_)
    reg['c'] = [round(lab_pt[0]), round(lab_pt[1])] if ITEMS[k][0] in DONG else [round(cx_), round(cy_)]
    reg['r'] = o.get('r', 55)
    reg['why'] = why
    a = o.get('amb')
    if a:
        a = dict(a)
        if a['t'] == 'boat' or a.get('t') == 'boat':
            bp = boat_path(*reg['c'])
            if bp: a['a'], a['b'], a['fish'] = bp
            else: a = None
        elif a['t'] == 'car':
            a['a'], a['b'] = road_path(*reg['c'])
        if a and a.get('base') == 'smoke' and k in place:
            ob = o['box']; x, y, w, h = place[k]; s_ = w / ob[2]
            a['pts'] = [[round(x + (px - ob[0]) * s_), round(y + (py - ob[1]) * s_)] for px, py in [[1231, 648], [1243, 655]]]
        if a: reg['amb'] = a
    REG[k] = reg
# 구역: 땅 칸 = 실제 행정동 경계, 명소·귀퉁이 = 그림 둘레 작은 땅 조각(동에서 오려 냄). 바다·이웃 고장은 넣지 않는다
for k, reg in REG.items():
    if reg['name'] in DONG: continue
    if 'box' not in reg: continue
    x, y, w, h = reg['box']
    cx_, cy_ = x + w / 2, y + h * .62
    z = Point(cx_, cy_).buffer(max(w, h) * .5)
    z = affinity.scale(z, 1, .8).intersection(landb)
    if z.area > 50: spot_zone[k] = z
for k, reg in REG.items():
    if reg['name'] in DONG:
        z = bpoly(DONG[reg['name']]).buffer(0)
        for sk, sz in spot_zone.items(): z = z.difference(sz)
        reg['zone'] = path_d(z.simplify(.8))
    elif k in spot_zone:
        reg['zone'] = path_d(spot_zone[k].simplify(.8))
# 조각 그림 저장
for f in os.listdir(OUT + '/r'): os.remove(os.path.join(OUT + '/r', f))
for k, im in spr.items():
    cv2.imwrite(f'{OUT}/r/{k}.webp', np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
json.dump(REG, open(OUT + '/regions.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('regions', len(REG), sorted(k for k in REG if 'zone' not in REG[k]))
