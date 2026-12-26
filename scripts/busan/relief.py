"""python scripts/busan/relief.py <행정동 경계> <나오는 그림.png> [크기]

가운데 지도: 바다가 감싼 부산을 입체 모형으로 그린다 (블렌더). 1170 네모 좌표 하나가 .1 단위다.
산은 실제 자리에 두고, 강·모래밭·다리·항구를 얹는다. 명소 그림은 bake.py가 나중에 올린다.
"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, cv2, bpy
import shapely as s
import geo
from geo import SEA

N = 1170
OUT, SIZE = sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else N * 2
wards, areas, city, loc, _ = geo.regions(sys.argv[1])
rng = np.random.default_rng(36)

def px(lon, lat):
    x, y = geo.project(lon, lat)
    return np.array([x - 448, y - 393], float)
def mask(geom):
    m = np.zeros((N, N), np.uint8)
    for p in s.get_parts(geom):
        if p.is_empty: continue
        cv2.fillPoly(m, [np.array([[x - 448, y - 393] for x, y in p.exterior.coords], np.int32)], 1)
        for r in p.interiors:
            cv2.fillPoly(m, [np.array([[x - 448, y - 393] for x, y in r.coords], np.int32)], 0)
    return m
def noise(cell, octaves=4, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((N, N)); amp = 1; tot = 0
    for o in range(octaves):
        n = max(2, int(N / cell) + 3)
        g = cv2.resize(r.random((n, n)).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC)
        out += g * amp; tot += amp; amp *= .5; cell /= 2
    return out / tot
def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def dist(m):
    return cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
def line(points, width, base=None):
    m = np.zeros((N, N), np.uint8) if base is None else base
    cv2.polylines(m, [np.array(points, np.int32)], False, 1, int(width), cv2.LINE_8)
    return m
def curve(pts, n=40):
    pts = np.array(pts, float); t = np.linspace(0, len(pts) - 1, n); i = np.arange(len(pts))
    from scipy.interpolate import PchipInterpolator
    return np.stack([PchipInterpolator(i, pts[:, k])(t) for k in (0, 1)], 1)

land = mask(city)
# ---- 물길: 낙동강은 강서구와 맞닿은 경계, 나머지는 실제 물길을 따라
river = np.zeros((N, N), np.uint8)
edge = areas[4].buffer(3).intersection(s.union_all([areas[3], areas[1]]).buffer(3))
river |= mask(edge.buffer(9))
for path, w in [([(128.985, 35.222), (128.94, 35.205), (128.90, 35.175), (128.876, 35.14), (128.866, 35.11), (128.884, 35.085), (128.89, 35.06)], 11),
                ([(129.118, 35.262), (129.112, 35.245), (129.116, 35.225), (129.118, 35.205), (129.122, 35.188), (129.129, 35.172), (129.131, 35.158)], 7),
                ([(129.086, 35.27), (129.088, 35.24), (129.082, 35.215), (129.09, 35.197), (129.118, 35.189)], 4)]:
    line(curve([px(*p) for p in path]), w, river)
for lon, lat, a, b in [(129.113, 35.252, 17, 24), (129.075, 35.18, 0, 0)]:
    if a: cv2.ellipse(river, tuple(int(v) for v in px(lon, lat)), (a // 2, b), 15, 0, 360, 1, -1)
ulsuk = np.zeros((N, N), np.uint8)
cv2.ellipse(ulsuk, tuple(int(v) for v in (loc[5] - [448, 393])), (15, 44), 8, 0, 360, 1, -1)
river &= 1 - ulsuk
dry = ((land == 1) | (ulsuk == 1)) & (river == 0)
# 이웃 고장(김해·양산·울산)은 색 없이 낮게
other = np.zeros((N, N), np.uint8)
cv2.fillPoly(other, [np.array([(-10, -10), (1180, -10), (1180, 62), (1125, 80), (1000, 160), (760, 260), (450, 380), (200, 520), (120, 700), (100, 905), (40, 925), (-10, 935)], np.int32)], 1)
other = (other == 1) & (cv2.dilate(land, np.ones((3, 3), np.uint8)) == 0)
ground = dry | other

# ---- 높이
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
H = np.zeros((N, N))
# 산줄기: 금정산에서 승학산까지, 장산에서 달음산까지 실제로 이어진 순서대로
RANGES = [
    (30, [(129.058, 35.305, 560), (129.052, 35.283, 801), (129.043, 35.255, 700), (129.032, 35.225, 600), (129.014, 35.19, 642), (129.003, 35.168, 430), (129.021, 35.148, 504), (129.0, 35.13, 505), (128.984, 35.113, 490)]),
    (27, [(129.143, 35.197, 634), (129.162, 35.222, 540), (129.178, 35.255, 420), (129.20, 35.292, 460), (129.216, 35.322, 588), (129.225, 35.36, 480)]),
    (27, [(129.118, 35.292, 460), (129.142, 35.283, 560), (129.158, 35.315, 605), (129.166, 35.355, 540)]),
    (19, [(129.068, 35.168, 330), (129.08, 35.157, 427), (129.093, 35.145, 390)]),
    (22, [(129.057, 35.083, 330), (129.066, 35.073, 395)]),
    (24, [(128.838, 35.045, 330), (128.835, 35.015, 459), (128.83, 34.998, 300)]),
    (25, [(128.80, 35.125, 420), (128.823, 35.15, 478), (128.845, 35.165, 330)]),
    (14, [(129.10, 35.122, 225), (129.106, 35.113, 225)]), (9, [(129.083, 35.201, 200)]), (12, [(128.975, 35.08, 234)]),
    (12, [(129.014, 35.066, 190)]), (15, [(129.262, 35.35, 300)]), (12, [(129.10, 35.225, 210)]),
]
for r, pts in RANGES:
    path = np.array([[*px(a, b), m / 800] for a, b, m in pts])
    if len(path) > 1:
        path = np.concatenate([np.linspace(p, q, 14) for p, q in zip(path, path[1:])])
    best = np.zeros((N, N))
    for x, y, m in path:
        best = np.maximum(best, m * np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (r * 1.45) ** 2)))
    H = np.maximum(H, best) + np.minimum(H, best) * .3
rough = noise(46, 5, 3)
ridge = 1 - np.abs(noise(70, 5, 8) - .5) * 3.2
H = H * (.55 + .5 * ridge + .35 * rough)
low = noise(120, 4, 5)
H = np.where(other, (.10 + .42 * smooth(low, .42, .75)) * (.7 + .6 * rough), H)
shore = np.minimum(dist(ground), 60)
Z = np.where(ground, .22 * smooth(shore, 0, 5) + 3.0 * H * smooth(shore, 2, 24), -.25)
Z = cv2.GaussianBlur(Z.astype(np.float32), (0, 0), 1.1)
park = noise(34, 3, 51)
forest = dry & ((park > .60) & (H > .03) | False) | dry & (H > .15 + .10 * (rough - .5))

# ---- 색
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
off = dist(~ground)
col = np.zeros((N, N, 3))
t = off + 12 * (noise(38, 4, 11) - .5)
stops = [(0, '#8fe3dc'), (9, '#54cfd2'), (26, '#25aec6'), (62, '#1289b4'), (150, '#0b66a0'), (300, '#0a4d87')]
for k in range(3):
    col[..., k] = np.interp(t, [a for a, _ in stops], [rgb(h)[k] for _, h in stops])
col[river == 1] = col[river == 1] * .35 + rgb('#3fb3cf') * .65
grass = rgb('#7fae4e'); wood_a, wood_b = rgb('#2f7a45'), rgb('#5c9c48')
n1 = noise(20, 3, 21)[..., None]
plain = rgb('#c9c79a') * (.95 + .12 * n1)
col = np.where(dry[..., None], plain, col)
# 강서 들판: 논과 밭 조각
u, v = (xx + yy * .22) / 15, (yy - xx * .22) / 11
patch = np.random.default_rng(4).random((200, 200))
idx = patch[(np.floor(u).astype(int) % 200), (np.floor(v).astype(int) % 200)]
fields = np.stack([np.interp(idx, [0, .4, .7, 1], [c[k] for c in (rgb('#9cc25a'), rgb('#c9d46a'), rgb('#e2cf7a'), rgb('#7fb25a'))]) for k in range(3)], -1)
edge_f = ((u % 1) < .07) | ((v % 1) < .09)
farm = (mask(areas[4]) == 1) & dry & ~forest
farm |= (mask(areas[29]) == 1) & dry & ~forest & (noise(60, 3, 31) > .52)
gimhae = np.zeros((N, N), np.uint8)
air = px(128.944, 35.172)
cv2.ellipse(gimhae, tuple(int(q) for q in air), (24, 62), 6, 0, 360, 1, -1)
col = np.where(farm[..., None], np.where(edge_f[..., None], rgb('#e6dfb8'), fields), col)
col = np.where((gimhae == 1)[..., None] & dry[..., None], rgb('#a9c97b'), col)
mix = smooth(H + .1 * (n1[..., 0] - .5), .10, .24)[..., None] * dry[..., None]
wood = wood_a * (1 - n1) + wood_b * n1
col = col * (1 - mix) + wood * mix
rock = smooth(H, .74, .95)[..., None] * dry[..., None] * .5
col = col * (1 - rock) + rgb('#b9ae97') * rock
col = np.where((ulsuk == 1)[..., None], rgb('#d8bf6c') * (.9 + .2 * n1), col)
pale = rgb('#c3c8a6') * (.96 + .08 * n1)
col = np.where(other[..., None], pale, col)
# 모래밭
sand = np.zeros((N, N))
for lon, lat, r in [(128.966, 35.047, 26), (129.017, 35.076, 17), (129.119, 35.152, 26), (129.160, 35.157, 34), (129.20, 35.178, 22), (129.232, 35.262, 20), (129.264, 35.318, 18)]:
    x, y = px(lon, lat); sand = np.maximum(sand, np.hypot(xx - x, yy - y) < r)
beach = (sand > 0) & (dist(~(ground)) < 6) & (off >= 0) & (cv2.dilate((~ground & (river == 0)).astype(np.uint8), np.ones((19, 19), np.uint8)) == 1)
inshore = beach & dry; outshore = beach & ~ground
col = np.where((beach & (off < 5))[..., None], rgb('#f3e2b3'), col)
# 물가의 흰 물결
foam = (~ground) & (river == 0) & (np.abs(off - 7 - 3 * np.sin(xx / 9) * noise(30, 2, 2)) < 1.15) & (noise(16, 2, 9) > .42)
col = np.where(foam[..., None], col * .25 + .75, col)
spark = (~ground) & (noise(7, 2, 77) > .80)
col = np.where(spark[..., None], col * .75 + .25, col)
for a in (1,):
    cv2.line(tmp := np.zeros((N, N), np.uint8), tuple(int(q) for q in air + [6, -52]), tuple(int(q) for q in air + [-4, 54]), 1, 6)
    col = np.where((tmp == 1)[..., None] & dry[..., None], rgb('#6d747b'), col)
    cv2.line(tmp := np.zeros((N, N), np.uint8), tuple(int(q) for q in air + [6, -50]), tuple(int(q) for q in air + [-4, 52]), 1, 1)
    col = np.where((tmp == 1)[..., None] & dry[..., None], 1., col)

# ---- 블렌더
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
def lin(c): c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
W = lambda x, y: ((x - N / 2) / 10, (N / 2 - y) / 10)
LEAN = .95     # 높이 한 칸이 화면 위로 올라가는 양
def material(name, rough=.8, attr=None, image=None, spec=.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if attr:
        a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = attr; t.links.new(a.outputs[0], b.inputs[0])
    if image:
        a = t.nodes.new('ShaderNodeTexImage'); a.image = image; t.links.new(a.outputs[0], b.inputs[0])
    return m
def mesh(name, verts, faces, mat, colors=None, smooth_=False):
    verts = np.asarray(verts, float).copy(); verts[:, 1] += verts[:, 2] * LEAN
    faces = np.asarray(faces, np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.astype(np.float32).ravel())
    k = faces.shape[1]
    me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', np.arange(0, faces.size, k))
    if colors is not None:
        a = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER')
        cc = np.repeat(np.c_[lin(colors), np.ones(len(colors))], k, 0)
        a.data.foreach_set('color', cc.astype(np.float32).ravel())
    me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set('use_smooth', np.full(len(faces), smooth_))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

step = 2
g = np.arange(0, N, step)
G = len(g)
X, Y = np.meshgrid(g + .5, g + .5)
V = np.stack([(X - N / 2) / 10, (N / 2 - Y) / 10, Z[::step, ::step]], -1).reshape(-1, 3)
I = np.arange(G * G).reshape(G, G)
F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
img = bpy.data.images.new('col', N, N, float_buffer=False)
img.colorspace_settings.name = 'sRGB'
img.pixels.foreach_set(np.concatenate([np.clip(col, 0, 1), np.ones((N, N, 1))], -1)[::-1].astype(np.float32).ravel()); img.pack()
ter = mesh('land', V, F, material('land', .85, image=img, spec=.1), smooth_=True)
uv = ter.data.uv_layers.new()
uvc = np.stack([(X) / N, 1 - Y / N], -1).reshape(-1, 2)[F.ravel()]
uv.data.foreach_set('uv', uvc.astype(np.float32).ravel())
# 바다: 반짝이는 얇은 막
wm = material('sea', .12, spec=.55); t = wm.node_tree; b = t.nodes['Principled BSDF']
tx = t.nodes.new('ShaderNodeTexImage'); tx.image = img; t.links.new(tx.outputs[0], b.inputs[0])
nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5; nz.inputs['Detail'].default_value = 5
mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord'); mp.inputs['Scale'].default_value = (.7, 1.9, 1)
t.links.new(tc.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], nz.inputs['Vector'])
bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22; bp.inputs['Distance'].default_value = .5
t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
h = N / 20
sea = mesh('sea', [(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [(0, 1, 2, 3)], wm)
uv = sea.data.uv_layers.new(); uv.data.foreach_set('uv', np.array([(0, 0), (1, 0), (1, 1), (0, 1)], np.float32).ravel())

# ---- 건물
def zat(x, y): return Z[np.clip(np.asarray(y).astype(int), 0, N - 1), np.clip(np.asarray(x).astype(int), 0, N - 1)]
def boxes(items):
    """[(x,y,w,d,h,angle,(r,g,b) 벽,(r,g,b) 지붕)] → 한 덩어리"""
    vs, fs, cs = [], [], []
    base = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) / 2
    for x, y, w, d, hh, a, wall, roof in items:
        c, q = math.cos(a), math.sin(a)
        cx, cy = W(x, y); z = float(zat(x, y))
        n = len(vs)
        for k, zz in ((0, z - .3), (1, z + hh)):
            for bx, by in base * [w / 10, d / 10]:
                vs.append((cx + bx * c - by * q, cy + bx * q + by * c, zz))
        for i in range(4):
            j = (i + 1) % 4
            fs.append((n + i, n + j, n + 4 + j, n + 4 + i)); cs.append(wall if i % 2 == 0 else [v * .94 for v in wall])
        fs.append((n + 4, n + 5, n + 6, n + 7)); cs.append(roof)
    return vs, fs, cs
ward_at = np.zeros((N, N), int)
names = list(wards)
for i, k in enumerate(names):
    ward_at[mask(wards[k]) == 1] = i + 1
WHITE = [rgb(c) for c in ('#f6f5ef', '#eef1f2', '#f7efe0', '#e6ebee')]
PASTEL = [rgb(c) for c in ('#f7b7a3', '#ffd98e', '#9fd6dd', '#f4f0e4', '#b6dcae', '#f39c86', '#a9c6ee', '#fbe6c0')]
ROOF = [rgb(c) for c in ('#d9d5cb', '#6fa7c9', '#e2ded2', '#7fc0ab', '#e07b52')]
hill = {'서구', '사하구', '영도구', '동구', '중구'}
busy = {}
for lon, lat, r, hh in [(129.143, 35.157, 26, 3.6), (129.131, 35.172, 24, 2.9), (129.06, 35.157, 34, 2.4), (129.05, 35.115, 20, 2.2), (129.072, 35.14, 20, 2.3),
                        (129.165, 35.162, 18, 3.0), (128.905, 35.09, 30, 1.9), (129.108, 35.14, 18, 2.0), (129.075, 35.19, 26, 1.8), (129.01, 35.225, 20, 1.6), (129.17, 35.17, 30, 1.7), (129.21, 35.32, 16, 1.2)]:
    x, y = px(lon, lat); busy[(x, y)] = (r * 1.25, hh)
no = np.zeros((N, N), np.uint8)
for i, p in loc.items():     # 명소 그림이 설 자리는 조금 비운다
    cv2.circle(no, tuple(int(q) for q in p - [448, 393]), (40 if i not in SEA else 24) if i not in areas else 0, 1, -1)
no |= gimhae
shoreland = dist(dry)
items = []
ang = -.18
cell = 9.0
for r in range(-10, 160):
    for q in range(-40, 160):
        if r % 5 == 0 or q % 6 == 0: continue
        gx, gy = q * cell, r * cell
        x = gx * math.cos(ang) - gy * math.sin(ang) + rng.normal(0, .5); y = gx * math.sin(ang) + gy * math.cos(ang) + rng.normal(0, .5)
        xi, yi = int(x), int(y)
        if not (4 < xi < N - 4 and 4 < yi < N - 4) or not dry[yi, xi] or no[yi, xi] or shoreland[yi, xi] < 5 or beach[yi, xi] or ulsuk[yi, xi]: continue
        w = ward_at[yi, xi]; name = names[w - 1] if w else ''
        hh = H[yi, xi]
        if hh > (.44 if name in hill else .20): continue
        dens = {'강서구': .20, '기장군': .30, '금정구': .55}.get(name, .68)
        near = 0; soft = rgb('#e3d9bd')
        for (bx, by), (br, bh) in busy.items():
            k = 1 - math.hypot(x - bx, y - by) / br
            if k > 0: near = max(near, bh * k ** .6)
        if rng.random() > max(dens, .95 if near else 0): continue
        if hh > .14 and name in hill:
            wall = PASTEL[rng.integers(8)]; roof = PASTEL[rng.integers(8)] * .92
            items.append((x, y, 6.6, 6.2, .28 + rng.random() * .22, ang, wall, roof))
        elif near and rng.random() < .55:
            top = near * (.45 + .55 * rng.random())
            wall = rgb(['#9cc8dc', '#c9dfe8', '#7fb2cf', '#eef4f5'][rng.integers(4)])
            items.append((x, y, 5.6, 5.4, top, ang, wall, wall * .9))
        elif rng.random() < .34:
            wall = WHITE[rng.integers(4)] * .72 + soft * .28
            items.append((x, y, 7.6, 3.8, .75 + rng.random() * .75, ang + (math.pi / 2 if rng.random() < .3 else 0), wall, rgb('#cfd6d8')))
        else:
            wall = (WHITE + PASTEL)[rng.integers(12)] * .55 + soft * .45
            items.append((x, y, 6.4, 6.0, .25 + rng.random() * .35, ang, wall, ROOF[rng.integers(5)]))
# 부산항의 컨테이너
BRIGHT = [rgb(c) for c in ('#e2543c', '#2f7fc4', '#f0b63a', '#3a9f86', '#f3f3ee')]
for lon, lat, n in [(129.088, 35.112, 22), (129.07, 35.125, 16), (128.822, 35.076, 26)]:
    x0, y0 = px(lon, lat)
    for i in range(n):
        x, y = x0 + (i % 6) * 6.4 - 16, y0 + (i // 6) * 4.6 - 6
        if 0 < x < N and 0 < y < N and ground[int(y), int(x)] and not no[int(y), int(x)]:
            c = BRIGHT[rng.integers(5)]; items.append((x, y, 5.4, 2.4, .3 + .25 * rng.integers(3), 0, c, c * .95))
print('buildings', len(items))
vs, fs, cs = boxes(items)
paint = material('paint', .6, attr='c')
mesh('town', vs, fs, paint, cs)

# ---- 숲: 작은 나무 뿔
pts = []
for _ in range(150000):
    x, y = rng.random(2) * N
    if forest[int(y), int(x)] and not no[int(y), int(x)] and shoreland[int(y), int(x)] > 4: pts.append((x, y))
pts = np.array(pts)
print('trees', len(pts))
r = .17 + rng.random(len(pts)) * .13
K = 6
a = np.arange(K) * 2 * math.pi / K
px_, py_ = W(pts[:, 0], pts[:, 1]); pz = zat(pts[:, 0], pts[:, 1])
rings = []
for rad, up in ((1, -.05), (.72, .55), (0, 1.25)):
    rings.append(np.stack([px_[:, None] + np.cos(a) * rad * r[:, None], py_[:, None] + np.sin(a) * rad * r[:, None], np.repeat(pz[:, None] + up * r[:, None], K, 1)], -1))
V = np.concatenate(rings, 1).reshape(-1, 3)
f = []
for lv in (0, K):
    for i in range(K): f.append((lv + i, lv + (i + 1) % K, lv + K + (i + 1) % K, lv + K + i))
F = (np.array(f)[None] + (np.arange(len(pts)) * 3 * K)[:, None, None]).reshape(-1, 4)
tone = rng.random(len(pts))[:, None]
tc_ = rgb('#2c7443') * (1 - tone) + rgb('#79b255') * tone
blossom = rng.random(len(pts)) < .035
tc_[blossom] = rgb('#f3a9bd')
mesh('trees', V, F, material('leaf', .9, attr='c', spec=.1), np.repeat(tc_, len(f), 0), smooth_=True)

# ---- 다리와 배
def tube(points, rad, color, z=.75):
    cu = bpy.data.curves.new('b', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = rad; cu.bevel_resolution = 1
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for i, p in enumerate(points):
        zz = p[2] if len(p) > 2 else z
        x, y = W(p[0], p[1]); sp.points[i].co = (x, y + zz * LEAN, zz, 1)
    m = bpy.data.materials.new('w'); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*lin(rgb(color)), 1); cu.materials.append(m)
    o = bpy.data.objects.new('b', cu); S.collection.objects.link(o)
def bridge(pts, towers=(.36, .64), high=2.6, rad=.17, color='#f4f5f2'):
    c = curve(pts, 41)
    tube(c, rad, color)
    for i in range(2, 40, 4): tube([(c[i][0], c[i][1], 0), (c[i][0], c[i][1], .75)], .08, '#c9d3d8')
    for q in towers:
        k = int(q * 40); p = c[k]
        tube([(p[0], p[1], 0), (p[0], p[1], high)], .16, color)
        for d in range(2, 9, 2):
            for g_ in (-d, d):
                if 0 <= k + g_ <= 40: tube([(p[0], p[1], high), (*c[k + g_], .8)], .035, color)
gw = loc[32] - [448, 393]
bridge([px(129.100, 35.134) + [6, 0], gw + [-18, 26], gw + [26, 8], px(129.133, 35.157) + [0, 4]], (.3, .7))
bridge([px(129.076, 35.088), px(129.086, 35.108) + [2, 8]], (.32, .68), 3.2)
bridge([px(129.021, 35.079), px(129.046, 35.082)], (), 0)
bridge([loc[5] - [448, 393] + [-34, 62], loc[5] - [448, 393] + [40, 50]], (), 0, .13)
bridge([px(128.835, 35.058), px(128.84, 35.075)], (), 0, .13)
hulls = []
for x, y, a, L, c in [(690, 1040, .3, 17, '#f5f5f0'), (560, 1010, -.5, 13, '#f5f5f0'), (1010, 700, .5, 13, '#f5f5f0'), (1070, 640, -.3, 12, '#f5f5f0'), (980, 1050, .1, 30, '#24415f'),
                      (720, 770, .9, 26, '#a33a2c'), (380, 1070, .2, 12, '#f5f5f0'), (1120, 520, .7, 12, '#f5f5f0'), (240, 1080, -.2, 24, '#24415f'), (850, 960, .4, 13, '#f0b63a'), (1060, 860, -.4, 12, '#f5f5f0'), (470, 1100, .15, 26, '#a33a2c')]:
    hulls.append((x, y, L, L * .3, .42, a, rgb(c), rgb(c) * .5 + .45))
    dx, dy = math.cos(a), -math.sin(a)
    if L > 20:
        for i in range(-2, 2): hulls.append((x + dx * i * L * .19, y + dy * i * L * .19, L * .16, L * .24, .42 + .55 * (1 + i % 2 * .4), a, BRIGHT[i % 5], BRIGHT[i % 5]))
        hulls.append((x + dx * L * .4, y + dy * L * .4, L * .1, L * .24, 1.4, a, rgb('#f7f7f2'), rgb('#f7f7f2')))
    else: hulls.append((x, y, L * .4, L * .2, .8, a, rgb('#ffffff'), rgb('#dfe9ee')))
Z_keep = Z; Z = np.where(ground, Z, 0)
vs, fs, cs = boxes(hulls); mesh('ships', vs, fs, paint, cs)
# 오륙도: 바위 섬 여섯
def rock(x, y, r_, hh, seed):
    rr = np.random.default_rng(seed); k = 9
    vs, fs = [], []
    for lv, (q, zz) in enumerate(((1, -.1), (.86, .4), (.55, .85), (.0, 1.0))):
        for i in range(k):
            e = r_ * q * (.8 + .4 * rr.random()) / 10; aa = i * 2 * math.pi / k
            cx, cy = W(x, y); vs.append((cx + math.cos(aa) * e, cy + math.sin(aa) * e * .8, zz * hh * (.85 + .3 * rr.random())))
    for lv in range(3):
        for i in range(k): fs.append((lv * k + i, lv * k + (i + 1) % k, (lv + 1) * k + (i + 1) % k, (lv + 1) * k + i))
    cs = [rgb('#8f8676') if j < 2 * k else rgb('#6f9c58') for j in range(len(fs))]
    mesh('rock', vs, fs, paint, cs)
o6 = loc[9] - [448, 393]
for i, (dx, dy, r_, hh) in enumerate([(-34, 14, 9, 1.0), (30, 20, 10, 1.2), (-22, -26, 7, .9), (38, -12, 6, .8)]): rock(o6[0] + dx, o6[1] + dy, r_, hh, i)
rock(*(px(128.957, 35.032)), 9, .8, 9); rock(*(px(129.013, 35.045)), 7, .7, 12)

# ---- 빛과 카메라
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.4; sun.angle = .09; sun.color = (1, .95, .87)
o = bpy.data.objects.new('sun', sun); S.collection.objects.link(o); o.rotation_euler = (math.radians(38), math.radians(-34), 0)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = N / 10
o = bpy.data.objects.new('c', cam); S.collection.objects.link(o); o.location = (0, 0, 60); S.camera = o
S.render.engine = 'CYCLES'; S.cycles.samples = 48 if SIZE > N else 16; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
S.render.resolution_x = S.render.resolution_y = SIZE; S.render.image_settings.file_format = 'PNG'
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'Medium High Contrast'; S.view_settings.exposure = -.25
S.render.filepath = str(Path(OUT).resolve()); bpy.ops.render.render(write_still=True)
