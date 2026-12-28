"""가운데 그림 지도를 명소와 같은 찰흙 기념품으로 빚는다. atlas.py의 relief가 부른다.

지도 1170 네모 하나가 .1 단위다. 카메라가 명소와 같은 각도로 내려다보므로 땅은 남북으로 미리 늘여 둔다.
"""
import math, random
import numpy as np, cv2
from parts import *

N = 1170
SX, SY = 448, 393
LEAN = 1/SE                                                      # 땅의 남북 늘임
W_ = lambda x, y: ((x-N/2)/10, (N/2-y)/10*LEAN)


def px(m, lon, lat):
    x, y = m.project(lon, lat)
    return np.array([float(x)-SX, float(y)-SY])


def line_ext(v, a, b):
    """np.interp과 같되 끝은 기울기대로 잇는다."""
    v, a, b = np.asarray(v, float), np.asarray(a, float), np.asarray(b, float)
    if a[0] > a[-1]:
        a, b = a[::-1], b[::-1]
    r = np.interp(v, a, b)
    r = np.where(v < a[0], b[0]+(v-a[0])*(b[1]-b[0])/(a[1]-a[0]), r)
    return np.where(v > a[-1], b[-1]+(v-a[-1])*(b[-1]-b[-2])/(a[-1]-a[-2]), r)


def heights(m):
    d = np.load(m.work/'dem.npz')
    h, z, x0, y0 = d['h'], int(d['z']), int(d['x0']), int(d['y0'])
    lon = line_ext(np.arange(N)+SX+.5, m.cfg.XS, m.cfg.LON)
    lat = line_ext(np.arange(N)+SY+.5, m.cfg.YS, m.cfg.LAT)
    n = 2**z
    u = ((lon+180)/360*n-x0)*256
    v = ((1-np.arcsinh(np.tan(np.radians(lat)))/pi)/2*n-y0)*256
    U, V = np.meshgrid(u.astype(np.float32), v.astype(np.float32))
    return cv2.remap(h, U, V, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def mask(geom):
    import shapely as s
    k = np.zeros((N, N), np.uint8)
    for p in s.get_parts(geom):
        cv2.fillPoly(k, [np.round((np.array(p.exterior.coords)-[SX, SY])*16).astype(np.int32)], 1, cv2.LINE_8, 4)
    return k > 0


def noise(cell, seed=0, o=3):
    r = np.random.default_rng(seed)
    out, amp, tot = np.zeros((N, N), np.float32), 1., 0.
    for _ in range(o):
        n = max(2, int(N/cell)+3)
        out += cv2.resize(r.random((n, n)).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC)*amp
        tot += amp
        amp *= .5
        cell /= 2
    return out/tot


def step(a, lo, hi):
    t = np.clip((a-lo)/(hi-lo), 0, 1)
    return t*t*(3-2*t)


def dist(k):
    return cv2.distanceTransform(k.astype(np.uint8), cv2.DIST_L2, 5)


def pillow(z, R, q=3):
    """봉우리마다 공을 얹은 듯 둥글게 부풀린다."""
    s = cv2.resize(z, (N//q, N//q), interpolation=cv2.INTER_AREA)
    k = int(R*10/q)
    out = s.copy()
    for i in range(-k, k+1):
        for j in range(-k, k+1):
            r = math.hypot(i, j)*q/10
            if 0 < r < R:
                M = np.float32([[1, 0, i], [0, 1, j]])
                np.maximum(out, cv2.warpAffine(s, M, s.shape[::-1], borderMode=cv2.BORDER_REPLICATE)-(R-math.sqrt(R*R-r*r)), out)
    return cv2.GaussianBlur(cv2.resize(out, (N, N), interpolation=cv2.INTER_CUBIC), (0, 0), 2.0)


def route(cost, P):
    from skimage.graph import route_through_array
    q = 3
    c = cv2.resize(cost.astype(np.float32), (N//q, N//q), interpolation=cv2.INTER_AREA)
    out = []
    for a, b in zip(P, P[1:]):
        A, B_ = [tuple(int(np.clip(v/q, 0, N//q-1)) for v in p[::-1]) for p in (a, b)]
        w, _ = route_through_array(c, A, B_, fully_connected=True, geometric=True)
        out += [(x*q+1, y*q+1) for y, x in w]
    p = np.array(out, np.float32)
    k = np.hanning(15)
    k /= k.sum()
    e = np.pad(p, ((7, 7), (0, 0)), 'edge')
    return np.stack([np.convolve(e[:, i], k, 'valid') for i in (0, 1)], 1)


def ribbon(P, w, w1=None):
    k = np.zeros((N, N), np.uint8)
    n = len(P)
    for i in range(n-1):
        t = i/n
        cv2.line(k, tuple(np.round(P[i]*16).astype(int).tolist()), tuple(np.round(P[i+1]*16).astype(int).tolist()), 255, max(1, int(round(w+(w1-w)*t if w1 else w))), cv2.LINE_AA, 4)
    return k.astype(np.float32)/255


# ------------------------------------------------------------------ 작은 부품
def proto(fn):
    """한 번 빚어 여러 번 찍는다. 원점에 빚은 물체들의 껍질만 남긴다."""
    old = {o.name for o in bpy.data.objects}
    fn()
    bpy.context.view_layer.update()
    out = []
    for o in [o for o in bpy.data.objects if o.name not in old]:
        me = o.data
        me.transform(o.matrix_world)
        co = np.empty(len(me.vertices)*3, np.float32)
        me.vertices.foreach_get('co', co)
        me.attributes.new('P0', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
        out.append(me)
        bpy.data.objects.remove(o)
    return out


def stamp(meshes, x, y, z, s=1.0, rz=0.0):
    M = Matrix.Translation((*W_(x, y), z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    for me in meshes:
        o = bpy.data.objects.new('i', me)
        o.matrix_world = M
        bpy.context.scene.collection.objects.link(o)


ROOFS = ('#d9573f', '#3f8fb0', '#e8a23c', '#4f9a78', '#b8674a', '#5f78b0')
WALLS = ('#fff3dc', '#ffe3bd', '#f7f0e4', '#ffd9c2')


def cottage(k):
    def f():
        g = C(.05, .008, k)
        w = (.62, .52, .72)[k % 3]
        g.add(C.brick((0, 0, .38), (w, .46, .40), .14), WALLS[k % 4])
        g.dab(C.brick((.18, -.46, .28), (.12, .12, .24), .05), '#a8653f', .015)
        g.dab(C.brick((-.24, -.46, .42), (.12, .12, .13), .05), '#7fc4de', .015)
        g.bake(.045, TOY())
        r = C(.05, .008, k+3)
        for t in LIN(0, 1, 6):
            r.add(C.cap((-w-.13, -.60+.60*t, .74+.44*t), (w+.13, -.60+.60*t, .74+.44*t), .12), ROOFS[k % 6], .04)
            r.add(C.cap((-w-.13, .60-.60*t, .74+.44*t), (w+.13, .60-.60*t, .74+.44*t), .12), ROOFS[k % 6], .04)
        r.add(C.cap((-w-.17, 0, 1.22), (w+.17, 0, 1.22), .11), '#fff3dc', .02)
        r.bake(.045, TOY())
    return f


def flats(k):
    """둥글둥글한 아파트."""
    def f():
        h = (1.5, 1.15, 1.9)[k % 3]
        g = C(.04, .006, k)
        g.add(C.brick((0, 0, h), (.62, .40, h), .20), ('#fff6e6', '#f2ecdf', '#ffe9cf')[k % 3])
        g.dab(C.brick((0, 0, 0), (1, 1, .30), .05), ('#5fa8b8', '#e8906a', '#7fae7a')[k % 3], .02)
        g.add(C.brick((0, 0, 2*h+.05), (.50, .30, .10), .09), ('#5fa8b8', '#e8906a', '#7fae7a')[k % 3], .03)
        for i in range(int(h*2/.52)):
            for u in (-.36, 0, .36):
                g.dab(C.brick((u, -.40, .62+.52*i), (.12, .12, .13), .05), ('#7fc4de', '#ffdf8a')[(i*3+int(u*3)+k) % 4 == 0], .015)
        g.bake(.048, TOY())
    return f


def puff(cols, k):
    def f():
        rr = random.Random(k)
        t = C(.05, .01, k)
        t.add(C.cap((0, 0, -.2), (0, 0, .6), .13), '#8a5a3c')
        t.bake(.07, WOOD())
        g = C(.08, .02, k)
        g.add(C.ell((0, 0, 1.0), (.58, .54, .54)), cols[0])
        for i in range(5):
            a = 2*pi*i/5+k
            g.add(C.ell((.36*math.cos(a), .34*math.sin(a), .90+.22*rr.random()), (.34, .32, .32)), cols[(i+1) % len(cols)])
        g.add(C.ell((.05, 0, 1.42), (.34, .32, .30)), cols[-1])
        g.bake(.065, LEAF())
    return f


def spruce(cols, k):
    def f():
        g = C(.07, .02, k)
        for i, (z, r) in enumerate(((.50, .56), (.92, .44), (1.32, .28))):
            g.add(C.cap((0, 0, z), (0, 0, z+.42), r, r*.30), cols[i % len(cols)])
        g.bake(.065, LEAF())
    return f


def dinghy(c):
    def f():
        g = C(.04, .005, 2)
        g.add(C.ell((0, 0, .16), (.90, .36, .30)), c)
        g.cut(C.ell((-.10, 0, .44), (.62, .25, .24)), None, .04)
        g.add(C.brick((.12, 0, .46), (.20, .20, .24), .08), '#fff6e6', .02)
        g.add(C.brick((.12, 0, .74), (.26, .25, .06), .05), '#3f8fb0', .02)
        g.bake(.04, TOY())
    return f


# ------------------------------------------------------------------ 땅
def relief(m, size=2340, samples=40):
    c = m.cfg
    areas, city, loc, _ = m.regions()
    at_ = {i: p-[SX, SY] for i, p in loc.items()}
    land = mask(city)
    E = heights(m)
    lab = cv2.connectedComponents(((~land) & (E < 1.5)).astype(np.uint8))[1]
    side = getattr(c, 'SEASIDE', '')                             # 바다가 닿는 가장자리: W E N S
    rims = dict(E=lab[:, -30:], W=lab[:, :30], N=lab[:30], S=lab[-30:])
    sea = np.isin(lab, [i for q in side for i in np.unique(rims[q]) if i])
    sea &= ~land
    for lon, lat, r in getattr(c, 'WATER', ()):                  # 표고 자료에 메워진 항구
        x, y = px(m, lon, lat)
        cv2.circle(k := np.zeros((N, N), np.uint8), (int(x), int(y)), int(r), 1, -1)
        sea |= k > 0
        land &= k == 0
    for lon, lat, r in getattr(c, 'DRY', ()):                    # 바다로 잘못 잡힌 낮은 들
        x, y = px(m, lon, lat)
        cv2.circle(k := np.zeros((N, N), np.uint8), (int(x), int(y)), int(r), 1, -1)
        sea &= k == 0
    land &= ~sea
    out = ~land & ~sea
    E = np.maximum(E, 0)
    hill = cv2.GaussianBlur(E, (0, 0), 5)
    loc_ = hill-cv2.GaussianBlur(E, (0, 0), 26)                  # 골짜기를 깊게, 봉우리를 도드라지게
    hill = 6.0*(np.maximum(hill+.9*loc_, 0)/1000)**.80
    inside = dist(land)
    coast = dist(~sea)
    n1, n2 = noise(26, 3), noise(90, 5)
    cost = 1+np.where(sea, 400, 0)+np.where(land, 0, getattr(c, 'STAY', 0))+(cv2.GaussianBlur(E, (0, 0), 1.5)/18)**1.15
    rivers = [(route(cost, [px(m, *p) for p in P]), w0, w1) for P, w0, w1 in c.RIVERS]
    water = np.max([ribbon(P, w0, w1) for P, w0, w1 in rivers], 0)
    for lon, lat, rx, ry, a in getattr(c, 'LAKES', ()):          # 호수와 저수지
        x, y = px(m, lon, lat)
        cv2.ellipse(k := np.zeros((N, N), np.uint8), (int(x), int(y)), (int(rx), int(ry)), a, 0, 360, 255, -1, cv2.LINE_AA)
        k = cv2.GaussianBlur(k, (0, 0), 7).astype(np.float32)/255+.55*(noise(18, 21)-.5)
        water = np.maximum(water, step(k, .46, .54))
    lake = cv2.dilate(water, np.ones((9, 9), np.uint8))
    bank = np.max([ribbon(P, w0+7, w1+9) for P, w0, w1 in rivers], 0)
    bank = np.maximum(bank, lake)
    slope = cv2.GaussianBlur(np.hypot(cv2.Sobel(hill, cv2.CV_32F, 1, 0), cv2.Sobel(hill, cv2.CV_32F, 0, 1)), (0, 0), 3)
    rc = 1+np.where(sea, 900, 0)+(hill*3)**2+slope*6+np.where(water > .2, 14, 0)+np.where(coast < 9, 30, 0)
    roads = [route(rc, [px(m, *p) for p in P]) for P in c.ROADS]
    road = np.max([ribbon(P, 5) for P in roads], 0)
    kerb = np.max([ribbon(P, 8) for P in roads], 0)
    town = np.zeros((N, N), np.float32)
    for i, (kind, n, r) in c.TOWNS.items():
        x, y = at_[i]
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
        town = np.maximum(town, 1-step(np.hypot(xx-x, (yy-y)*1.1)+22*(n1-.5), r*.92, r*1.22))
    for i in (*c.SPOTS, *c.CORNERS):
        x, y = at_[i]
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
        town = np.maximum(town, .72*(1-step(np.hypot(xx-x, yy-y), 24, 48)))
    valley = np.maximum(ribbon_near(rivers, 20), .85*ribbon_near([(P, 0, 0) for P in roads], 15))
    flat_ = np.maximum.reduce([town, bank, kerb, valley])
    hill = pillow(hill*(1-.86*flat_), 1.5)
    hill *= step(inside, 2, 22)*land+step(dist(out), 1, 14)*out*.55
    edge = lambda d, w: np.sqrt(np.clip(1-(1-np.minimum(d, w)/w)**2, 0, 1))
    Z = np.where(land, .75*edge(inside, 7)+hill, np.where(out, .30*edge(np.minimum(dist(out), coast), 6)+hill*.8, -.30))
    Z = cv2.GaussianBlur(Z.astype(np.float32), (0, 0), 1.0)
    Z -= .16*cv2.GaussianBlur(water, (0, 0), 1.2)*land
    Z += .05*road*land*(1-water)

    # ---- 칠
    L = lambda h: lin(h)
    ramp_ = lambda v, S_: np.stack([np.interp(v, [a for a, _ in S_], [float(L(h)[k]) for _, h in S_]) for k in range(3)], -1).astype(np.float32)
    mix = lambda a, b, k: a*(1-k[..., None])+b*k[..., None]
    v = hill*(.85+.5*(n1-.5))+.9*(n2-.5)
    col = ramp_(v, [(-.4, '#a9cf62'), (.15, '#90c454'), (.9, '#6fb54e'), (2.0, '#5ba64b'), (3.4, '#5a9f4e'), (4.8, '#94b56a'), (5.8, '#bcbf86')])
    r = np.random.default_rng(4)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)               # 골짜기 들판
    fu, fv = (xx+yy*.25)/17, (yy-xx*.25)/12
    idx = r.random((200, 200))[np.floor(fu).astype(int) % 200, np.floor(fv).astype(int) % 200]
    field = ramp_(idx, [(0, '#b5d25c'), (.4, '#d9d56a'), (.7, '#e8cd74'), (1, '#97c456')])
    rim_ = ((fu % 1) < .10) | ((fv % 1) < .13)
    farm = step(ribbon_near(rivers), .15, .6)*(hill < .55)*(n2 > .40)*(town < .2)
    col = mix(col, np.where(rim_[..., None], L('#7fb04c'), field), farm.astype(np.float32))
    col = mix(col, np.broadcast_to(L('#ecd7a8'), col.shape), np.clip(town*1.05, 0, 1)*(hill < 1.1))
    col = mix(col, np.broadcast_to(L('#d3e58a'), col.shape), (1-step(inside, 3, 6))*land*(coast > 12))
    beach = land & (coast < 7+5*(n1-.5))
    col = mix(col, np.broadcast_to(L('#f0d69c'), col.shape), cv2.GaussianBlur(beach.astype(np.float32), (0, 0), 1))
    col = mix(col, np.broadcast_to(L('#d9c48c'), col.shape), np.clip(bank-water, 0, 1)*.55)
    col = mix(col, np.broadcast_to(L('#cbb48a'), col.shape), np.clip(kerb-road, 0, 1)*.7)
    col = mix(col, np.broadcast_to(L('#fff0cc'), col.shape), road)
    col = mix(col, ramp_(n1, [(.3, '#2f94b8'), (.7, '#4fb6cc')]), water)
    pale = ramp_(hill+.5*(n2-.5), [(-.2, '#d8cfa2'), (.5, '#c2c692'), (1.6, '#a5b584'), (3, '#94a87c')])
    col = np.where(out[..., None], pale, col)
    off = dist(sea)
    wob = off+7*(noise(40, 8)-.5)+2.2*np.abs(np.sin((xx+yy)/11))
    deep = ramp_(wob, [(0, '#8fe0d6'), (8, '#5fcbd0'), (22, '#34a9c4'), (60, '#2089b4'), (150, '#1b78aa'), (320, '#1a6c9e')])
    for a, w, k in ((5, 2.6, .95), (15, 1.5, .55)):
        deep = mix(deep, np.ones_like(deep)*.97, np.clip(1.4-np.abs(wob-a)/w, 0, 1)*k)
    col = np.where(sea[..., None], deep, col).astype(np.float32)

    # ---- 모형
    reset(7)
    studio(sun=2.75, sky=.60, warm='#fff0d8', sundir=(-.62, -.42, .82), skycol=('#c3e0f4', '#fff1e0'))
    q = 1.5
    g_ = np.arange(0, N+.1, q)
    G = len(g_)
    X, Y = np.meshgrid(g_, g_)
    samp = lambda a: cv2.remap(a.astype(np.float32), X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wx, wy = W_(X, Y)
    V = np.stack([wx, wy, samp(Z)], -1).reshape(-1, 3)
    I = np.arange(G*G).reshape(G, G)
    F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
    T = samp(col).reshape(-1, 3)
    wet = (samp(sea.astype(np.float32)) > .5).reshape(-1)[F].all(1)
    for sel, mat in ((~wet, glaze('turf', .66, .04, .18, felt=.45, bump=.35, bscale=13)), (wet, glaze('sea', .14, .9, .10, bump=.10, bscale=2.2, dirt=.15))):
        if not sel.any():
            continue
        ob = shell(V, F[sel], T, mat)
        ob.data.attributes.new('P0', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', V.astype(np.float32).ravel())

    zat = lambda x, y: float(Z[int(np.clip(y, 0, N-1)), int(np.clip(x, 0, N-1))])
    GR = (('#4f9d48', '#69b552', '#7fc65c'), ('#3f8a46', '#57a34c', '#6fb655'), ('#7dbb4e', '#98cf5c', '#b0dc6a'))
    trees = [proto(puff(cs, i)) for i, cs in enumerate(GR)]+[proto(spruce(('#35794a', '#418c4e', '#55a056'), 5)), proto(spruce(('#2f6f48', '#3d8450', '#4b955a'), 6))]
    bloom = proto(puff(('#f58fb4', '#ffb3cc', '#ffd0de'), 9))
    homes, tall = [proto(cottage(k)) for k in range(6)], [proto(flats(k)) for k in range(3)]
    rr = random.Random(36)
    busy = [(at_[i][0], at_[i][1], 40) for i in (*c.SPOTS, *c.CORNERS)]
    free = lambda x, y, r_: all(math.hypot(x-a, y-b) > r_+d for a, b, d in busy)
    line_ok = lambda x, y, k: 0 <= x < N and 0 <= y < N and land[int(y), int(x)] and water[int(y), int(x)] < .05 and road[int(y), int(x)] < .05 and inside[int(y), int(x)] > k
    put_ = 0
    for i, (kind, n, R) in c.TOWNS.items():                      # 동네마다 옹기종기
        x0, y0 = at_[i]
        done = []
        for t in range(n*60):
            if len(done) >= n:
                break
            a, d = rr.random()*2*pi, R*math.sqrt(rr.random())
            x, y = x0+d*math.cos(a), y0+d*math.sin(a)*.92
            big = kind == 'city' and rr.random() < .45
            s_ = 1.08 if big else .98
            if not line_ok(x, y, 9) or not free(x, y, -4) or any(abs(x-u) < 15 and abs(y-w) < 15 for u, w in done):
                continue
            done.append((x, y))
            stamp((tall if big else homes)[rr.randrange(3 if big else 6)], x, y, zat(x, y)-.05, s_, rr.uniform(-.25, .25))
            busy.append((x, y, 6))
        put_ += len(done)
    grow = 0
    for _ in range(60000):                                       # 산에는 숲, 들에는 드문드문
        x, y = rr.random()*N, rr.random()*N
        X_, Y_ = int(x), int(y)
        if not (land[Y_, X_] or out[Y_, X_]):
            continue
        hh = hill[Y_, X_]
        p = (.012+.95*step(n1[Y_, X_]+.10*step(hh, .5, 1.5), .60, .70)*step(hh, .25, .9))*(.16 if out[Y_, X_] else .55)
        if rr.random() > p or town[Y_, X_] > .45 or water[Y_, X_] > .02 or kerb[Y_, X_] > .02 or not free(x, y, -8):
            continue
        if land[Y_, X_] and inside[Y_, X_] < 7 or coast[Y_, X_] < 9:
            continue
        busy.append((x, y, 7.5))
        k = rr.randrange(3) if hh < 1.6 else rr.choice((0, 1, 3, 3, 4))
        stamp(bloom if rr.random() < .035 and hh < 1.2 else trees[k], x, y, zat(x, y)-.08, rr.uniform(.72, 1.0)*(1.0 if land[Y_, X_] else .72), rr.random()*6)
        grow += 1
    print('집', put_, '나무', grow, flush=True)
    boats = [proto(dinghy(k)) for k in ('#e8604c', '#fff6e6', '#ffb53d')]
    for i, (lon, lat) in enumerate(c.BOATS):
        x, y = px(m, lon, lat)
        stamp(boats[i % 3], x, y, -.22, 1.25, (.3, -.5, .8, -.2)[i % 4])
    for lon, lat, h in getattr(c, 'LIGHTS', ()):
        x, y = px(m, lon, lat)
        stamp(proto(lambda: lighthouse(0, 0, 0, 3.0, .42)), x, y, max(zat(x, y), -.1), h)
    w, seen = C(.02, .004, 5), 0                                 # 흰 물결
    for _ in range(4000 if sea.any() else 0):
        x, y = rr.random()*N, rr.random()*N
        if off[int(y), int(x)] < 34 or not free(x, y, 26):
            continue
        busy.append((x, y, 26))
        seen += 1
        a, b = W_(x, y)
        s_ = rr.uniform(.7, 1.05)
        w.add(C.rope([(a-.62*s_, b-.10, -.28), (a-.2*s_, b+.12, -.20), (a+.2*s_, b+.12, -.20), (a+.62*s_, b-.10, -.28)], [.03, .10, .10, .03]), '#ffffff')
    if seen:
        w.bake(.05, glaze('cream', .32, .6, .3, bump=.05))

    # ---- 찍기
    sc = bpy.context.scene
    cam = bpy.data.cameras.new('c')
    cam.type, cam.ortho_scale, cam.clip_end = 'ORTHO', N/10, 900
    o = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(o)
    sc.camera = o
    el = kit.EL
    o.rotation_euler = (pi/2-el, 0, 0)
    o.location = Vector((0, -math.cos(el), math.sin(el)))*300
    rd = sc.render
    rd.engine, rd.resolution_x, rd.resolution_y = 'CYCLES', size, size
    y = sc.cycles
    y.samples, y.use_denoising, y.denoiser, y.max_bounces = samples, True, 'OPENIMAGEDENOISE', 3
    y.use_adaptive_sampling, y.adaptive_threshold = True, .05
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = 'Standard', 'Medium High Contrast', -.34
    rd.image_settings.file_format, rd.image_settings.color_mode, rd.image_settings.compression = 'PNG', 'RGB', 15
    rd.filepath = str((m.work/f'relief-{size}.png').resolve())
    bpy.ops.render.render(write_still=True)


def ribbon_near(rivers, w=34):
    k = np.zeros((N, N), np.uint8)
    for P, w0, w1 in rivers:
        cv2.polylines(k, [np.round(P).astype(np.int32)], False, 1, 1)
    return np.exp(-(dist(k == 0)/w)**2)
