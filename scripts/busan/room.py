"""python scripts/busan/room.py <나오는 그림.png> [배율]

판이 놓이는 자리: 거실 탁자 대신 해운대 앞바다. 원래 거실 그림과 같은 2720×1530 이다.
판은 가운데 비스듬한 네모(1064,259)-(1895,417)-(1752,1276)-(823,1074)를 가린다.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, spots
import numpy as np, cv2

W, H, P = 2720, 1530, 34.0
OUT, SC = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1
reset(11)
studio(sun=3.5, sky=1.0)


def R(px, py):
    return ((px - W/2)/P, -(py - H/2)/(P*SE))


def noise2(cell, seed, octaves=4):
    r = np.random.default_rng(seed); out = np.zeros((H, W)); amp = 1; tot = 0
    for _ in range(octaves):
        g = r.random((max(3, int(H/cell)+3), max(3, int(W/cell)+3))).astype(np.float32)
        out += cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)*amp; tot += amp; amp *= .5; cell /= 2
    return out/tot


def rgb(h):
    return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255


# ---- 모래밭과 뭍
def spline(pts, n=90):
    from scipy.interpolate import PchipInterpolator
    p = np.array(pts, float); t = np.arange(len(p)); u = np.linspace(0, len(p)-1, n)
    return np.stack([PchipInterpolator(t, p[:, k])(u) for k in (0, 1)], 1)


beach = spline([(2760, 452), (2420, 500), (2140, 585), (1985, 700), (1888, 860), (1842, 1040), (1822, 1210), (1868, 1380), (1960, 1570)])
sandpoly = np.vstack([beach, [(2760, 1570)]])
city_edge = spline([(1385, -40), (1470, 90), (1560, 190), (1660, 262), (1790, 318), (1960, 352), (2150, 340), (2350, 300), (2560, 262), (2760, 250)])
citypoly = np.vstack([city_edge, [(2760, -40)]])
west_edge = spline([(-40, 420), (120, 372), (300, 300), (430, 215), (520, 120), (560, -40)])
westpoly = np.vstack([west_edge, [(-40, -40)]])
land = np.zeros((H, W), np.uint8)
for q in (sandpoly, citypoly, westpoly):
    cv2.fillPoly(land, [q.astype(np.int32)], 1)
sandm = np.zeros((H, W), np.uint8); cv2.fillPoly(sandm, [sandpoly.astype(np.int32)], 1)
cv2.fillPoly(sandm, [westpoly.astype(np.int32)], 1)
ds = cv2.distanceTransform(1-sandm, cv2.DIST_L2, 5); dl = cv2.distanceTransform(1-land, cv2.DIST_L2, 5)
d = np.minimum(ds, dl*2.2)+46*(noise2(170, 5)-.5)
stops = [(0, '#b9f0e2'), (24, '#7fe0d6'), (70, '#3cc6cb'), (160, '#1ea9bf'), (330, '#1387ae'), (600, '#0f6b9c'), (1100, '#0d5a8d')]
col = np.stack([np.interp(d, [a for a, _ in stops], [rgb(h)[k] for _, h in stops]) for k in range(3)], -1)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# 햇빛이 만든 그물 무늬: 얕을수록 또렷하다
w1, w2 = noise2(74, 21, 3), noise2(60, 22, 3)
net = np.exp(-(np.abs(w1-.5)/.022)**1.2)+np.exp(-(np.abs(w2-.5)/.020)**1.2)
k = (np.clip(net, 0, 1)*(.12+.30*np.exp(-d/260)))[..., None]
col = col*(1-k)+rgb('#d9fbf2')*k
# 잔물결 마루
for seed, a in ((31, .16), (32, .12)):
    g = np.random.default_rng(seed).random((int(H/9)+2, int(W/46)+2)).astype(np.float32)
    s = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    m = np.clip((s-.80)/.12, 0, 1)[..., None]*a
    col = col*(1-m)+m
# 모래밭으로 밀려오는 흰 파도 세 줄
for off, wid, amp, a in ((9, 5.5, 7, .95), (44, 4.0, 12, .72), (92, 3.0, 17, .5)):
    line = off+amp*np.sin((xx+yy*1.4)/61)+26*(noise2(120, int(off), 3)-.5)
    e = np.exp(-((ds-line)/wid)**2)*a+np.where((ds > line) & (ds < line+wid*5), np.exp(-(ds-line)/(wid*3))*a*.45*(noise2(9, 40+int(off), 2) > .5), 0)
    e = (np.clip(e, 0, 1)*(noise2(150, 60+int(off), 2) > (.30 if off < 20 else .44)))
    e = cv2.GaussianBlur(e.astype(np.float32), (0, 0), .8)[..., None]
    col = col*(1-e)+e
def image_mat(name, arr, rough, spec, bump=0):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h); img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(np.concatenate([np.clip(arr, 0, 1), np.ones((h, w, 1))], -1)[::-1].astype(np.float32).ravel()); img.pack()
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    tx = t.nodes.new('ShaderNodeTexImage'); tx.image = img; t.links.new(tx.outputs[0], b.inputs[0])
    if bump:
        n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 5; n.inputs['Distortion'].default_value = .8
        mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.6, 1.5, 1); co = t.nodes.new('ShaderNodeTexCoord')
        t.links.new(co.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs['Vector'])
        bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .35
        t.links.new(n.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


bm = bmesh.new(); uv = bm.loops.layers.uv.new()
vs = [bm.verts.new((*R(x, y), 0)) for x, y in ((0, H), (W, H), (W, 0), (0, 0))]
f = bm.faces.new(vs)
for lp, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    lp[uv].uv = q
from_bm(bm, image_mat('sea', col, .22, .45, .16))


def slab(poly, z, m, b=.05):
    prism([R(*p) for p in poly][::-1], -.2, .2+z, m, b)


sand = mat('#f2dba6', .92, vary=.10, scale=1.3, bump=.35, bscale=9)
slab(sandpoly, .10, sand)
wet = np.vstack([beach+[-9, -6], (beach+[16, 12])[::-1]])
slab(wet, .05, mat('#d8b982', .5, vary=.08))
slab(westpoly, .12, sand)
quay = mat('#cfd2cd', .85, vary=.10, scale=2)
slab(citypoly, .34, quay)
road = mat('#6d747c', .9, vary=.05)

# ---- 오른쪽 위: 마린시티와 동백섬
park = mat('#6fa653', .9, vary=.2, scale=3, bump=.5, bscale=40)
slab(np.vstack([city_edge[8:60]+[6, -14], (city_edge[8:60]+[14, -34])[::-1]]), .40, park)
rr = random.Random(5)
for px_, py_, r_, h_, c in ((1655, 205, 1.15, 4.4, '#4f9fc6'), (1752, 262, 1.25, 5.6, '#3f8fbd'), (1850, 292, 1.05, 4.6, '#62b1d2'), (1962, 300, 1.2, 6.2, '#4a98c2')):
    x, y = R(px_, py_); spots.glass_tower(x, y, .3, r_, h_, c=c, seed=int(px_))
for i, (px_, py_, w_, h_) in enumerate(((1560, 130, 1.9, 4.6), (1625, 100, 1.7, 6.0), (1720, 140, 2.0, 5.2), (1815, 160, 1.9, 6.6), (1915, 170, 2.0, 5.4), (2030, 215, 2.0, 5.0), (2060, 120, 2.1, 6.4),
                                        (2140, 230, 2.0, 4.2), (2230, 170, 2.2, 5.6), (2320, 215, 2.0, 4.4), (2420, 160, 2.1, 5.8), (2530, 190, 2.2, 4.6), (2640, 140, 2.2, 5.4), (1500, 50, 1.8, 3.6), (2150, 100, 2, 5))):
    x, y = R(px_, py_)
    tower(x, y, .3, w_, w_*.8, h_, ('#eef2f3', '#dfe9ee', '#f4ead9')[i % 3], ('#3d7fa6', '#5aa7c9')[i % 2], 4, int(h_*2.4), 3, .22, seed=i)
for i in range(9, 78, 3):
    p = city_edge[i]
    x, y = R(p[0]+10, p[1]-24)
    (palm if i % 2 else tree)(x, y, .4, .9+.2*(i % 3), i)
for p in city_edge[10:80:4]:
    x, y = R(p[0]+3, p[1]-6); lamp(x, y, .34, .8)

# ---- 왼쪽 위: 광안리 동네
for i, (px_, py_) in enumerate([(40, 60), (120, 90), (210, 60), (300, 40), (60, 170), (150, 190), (250, 150), (350, 110), (430, 40), (40, 270), (140, 280)]):
    x, y = R(px_, py_)
    tower(x, y, .1, 2.0, 1.6, 1.6+rr.random()*2.4, ('#f7efe0', '#f3c9b6', '#e6eef1', '#fbe3b0')[i % 4], '#4f8fb4', 4, 5, 3, .25, seed=i+40)
for i in range(6, 84, 5):
    p = west_edge[i]; x, y = R(p[0]-30, p[1]-34); palm(x, y, .1, 1.1, i)

# ---- 광안대교: 왼쪽 앞에서 판 뒤로 돌아 마린시티까지
deck = spline([(-60, 800), (200, 772), (430, 712), (640, 622), (830, 505), (1010, 382), (1190, 285), (1390, 212), (1600, 160)], 161)
white, steel = mat('#f7f8f5', .45, vary=.03), mat('#dfe6ea', .5, vary=.03)
D = [R(*p) for p in deck]
def perp(i):
    a, b = Vector(D[max(0, i-1)]), Vector(D[min(len(D)-1, i+1)]); t = (b-a).normalized(); return Vector((-t.y, t.x))
dz = 1.55
for lv, w_ in ((dz, .62), (dz-.62, .58)):
    for i in range(len(D)-1):
        n0, n1 = perp(i)*w_, perp(i+1)*w_
        a, b = Vector(D[i]), Vector(D[i+1])
        prism([tuple(a-n0), tuple(b-n1), tuple(b+n1), tuple(a+n0)], lv, .14, white, 0)
        prism([tuple(a-n0*.86), tuple(b-n1*.86), tuple(b+n1*.86), tuple(a+n0*.86)], lv+.14, .02, road, 0)
for s in (-1, 1):
    side = [Vector(D[i])+perp(i)*.63*s for i in range(len(D))]
    for i in range(len(D)-1):
        a, b = side[i], side[i+1]
        beam((a.x, a.y, dz-.5+(.5 if i % 2 else 0)), (b.x, b.y, dz-(0 if i % 2 else .5)), .035, white, n=4)
    tube([(p.x, p.y, dz+.34) for p in side], .025, white, smooth=False)
towers = (82, 122)
TOPZ = 5.4
for i in towers:
    for s in (-.72, .72):
        q = Vector(D[i])+perp(i)*s
        box(q.x, q.y, -.2, .42, .32, TOPZ, white, .04)
        box(q.x, q.y, -.2, 1.1, .9, .7, mat('#cfcabc', .8, vary=.1), .06)
    a, b = Vector(D[i])+perp(i)*.72, Vector(D[i])-perp(i)*.72
    for z in (dz+1.0, TOPZ-.6):
        beam((a.x, a.y, z), (b.x, b.y, z), .15, white, n=6)
def cable(i):
    a, b = towers
    if a <= i <= b:
        u = (i-(a+b)/2)/((b-a)/2); return dz+.45+(TOPZ-.35-dz-.45)*u*u
    e = (a-i if i < a else i-b)/21
    return TOPZ-.35+(dz+.2-TOPZ+.35)*min(1, e)**.8
for s in (-.72, .72):
    pts = []
    for i in range(towers[0]-21, towers[1]+22):
        q = Vector(D[i])+perp(i)*s; pts.append((q.x, q.y, cable(i)))
        if i % 2 and i not in towers:
            beam((q.x, q.y, dz+.1), (q.x, q.y, cable(i)), .018, steel, n=4)
    tube(pts, .07, white, smooth=False)
for i in range(6, 60, 9):
    q = Vector(D[i]); box(q.x, q.y, -.2, .5, 1.2, dz-.4, mat('#d8d4c8', .8, vary=.1), .05)
for i, c in zip(range(20, 156, 9), ('#ef5d4c', '#ffffff', '#f2c230', '#2f8fd0')*5):
    q = Vector(D[i])+perp(i)*(.26 if i % 2 else -.26); t = Vector(D[i+1])-Vector(D[i])
    box(q.x, q.y, dz+.16, .5, .24, .2, mat(c, .35, vary=0, coat=.4), .05, rz=math.atan2(t.y, t.x))

# ---- 등대 두 개와 방파제 (청사포 쌍둥이 등대)
def mole(a, b, body, roof, seed):
    pts = spline([a, ((a[0]+b[0])/2, (a[1]+b[1])/2+14), b], 30)
    n = np.array([-(pts[-1]-pts[0])[1], (pts[-1]-pts[0])[0]]); n = n/np.linalg.norm(n)*15
    slab(np.vstack([pts+n, (pts-n)[::-1]]), .5, mat('#d9d4c6', .85, vary=.12), .06)
    r = random.Random(seed)
    for q in pts[1:]:
        for s in (-1, 1):
            x, y = R(q[0]+n[0]*1.45*s+r.uniform(-4, 4), q[1]+n[1]*1.45*s+r.uniform(-3, 3))
            rock(x, y, 0, r.uniform(.28, .46), r.randrange(999), mat('#b8b3a5', .9, vary=.2, bump=.4))
    x, y = R(*pts[-2]); spots.lighthouse(x, y, .5, 2.5, body=body, roof=roof, trim='#ffffff')
mole((330, 985), (800, 852), '#e2473a', '#c73328', 1)
mole((300, 1270), (742, 1112), '#fbfaf3', '#f3efe2', 2)

# ---- 배와 갈매기
def b(px_, py_, L, rz, **k):
    x, y = R(px_, py_); boat(x, y, .1, L, rz, **k)
b(842, 720, 2.4, .35, mast=True, sail='#ffffff')
b(945, 1165, 2.9, .25, mast=True, sail='#ff8f5c', stripe='#e4572e')
b(1110, 1222, 2.3, -.2, mast=True, sail='#ffd34d', stripe='#1f6fc0')
b(1330, 1262, 2.0, .15, stripe='#e4572e')
b(520, 830, 2.4, .5, mast=True, sail='#ffffff', stripe='#0f8fae')
b(560, 1060, 2.2, -.3, mast=True, sail='#ffd34d')
b(230, 940, 2.6, .2, stripe='#e4572e')
b(480, 1330, 3.0, .1, mast=True, sail='#ff8f5c')
b(1000, 1400, 2.7, .3, mast=True, sail='#ffffff')
b(1640, 1345, 2.4, -.15, mast=True, sail='#58c8d8')
b(1985, 470, 2.0, .5, mast=True, sail='#ffd34d')
b(2230, 430, 2.2, .1, mast=True, sail='#ffffff')
x, y = R(1330, 1440); spots.ship(x, y, .1, 9, .06, 3, 3)
x, y = R(120, 1110); spots.ship(x, y, .1, 8, -.25, 3, 8, hull='#a33a2c')
for px_, py_, s, a in ((845, 545, 1.1, .3), (905, 700, .9, .1), (980, 1090, 1.1, .4), (1210, 1180, 1.0, .2), (700, 620, 1.1, .5), (1935, 560, 1.0, .1), (430, 1080, 1.2, .3), (760, 900, 1.0, .2)):
    x, y = R(px_, py_+60); gull(x, y, 2.2, s, a)
for px_, py_ in ((1790, 1020), (1775, 1120), (1770, 1225), (1800, 1330), (1845, 890), (1935, 730)):
    x, y = R(px_, py_); buoy(x, y, .05, .2, '#ff8a3c')

# ---- 해운대 모래밭
sets = ((None, '#ef5d4c'), (None, '#2f8fd0'), (None, '#f2b83f'), (None, '#26a58f'))
n = 0
for row in range(7):
    for j in range(4, 86, 4):
        p, q = beach[j], beach[j+1]; t = (q-p)/np.linalg.norm(q-p); nn = np.array([-t[1], t[0]])
        c = p-nn*(52+row*54) if (np.array([2760, 1200])-p) @ -nn > 0 else p+nn*(52+row*54)
        c = c+[rr.uniform(-5, 5), rr.uniform(-5, 5)]
        if not (1830 < c[0] < 2300 and 470 < c[1] < 1560) or rr.random() < .12:
            continue
        x, y = R(*c); n += 1
        parasol(x, y, .1, .78, c2=sets[row % 4][1])
        if n % 3 == 0:
            box(x+.55, y-.55, .12, .34, .9, .05, mat(('#58c8d8', '#ffffff', '#ffb14d')[n % 9//3], .7, vary=.05), .02, rz=.2)
        if n % 4 == 0:
            person(x-.75, y-.5, .1, .5, ('#ef6a4e', '#f2c230', '#2f8fd0')[n % 3])
walk = np.vstack([spline([(2360, 600), (2300, 900), (2310, 1200), (2400, 1570)], 40), [(2760, 1570), (2760, 560)]])
slab(walk, .22, mat('#d9cdb6', .85, vary=.12, scale=4))
for i in range(12):
    x, y = R(2350+10*math.sin(i), 640+i*78); palm(x, y, .2, 1.7, i+60)
for i, (px_, py_) in enumerate(((2560, 700), (2540, 900), (2600, 1080), (2560, 1260), (2620, 1440))):
    x, y = R(px_, py_); tower(x, y, .2, 3.4, 2.6, 4+i % 3, ('#f4f1e6', '#dfe9ee', '#fbe3c8')[i % 3], '#4f9fc6', 6, 9, 4, .25, seed=i+80, balcony='#ffffff')
print('objects', len(bpy.data.objects))
finish(Matrix.Diagonal((1, 1, UP, 1)))
shoot(OUT, w=W, h=H, cx=W/2, cy=H/2, px=P, scale=SC, samples=20 if SC < 1 else 56, transparent=False)
