"""python nation_map.py <도시> <구운 폴더> [geo.json]   자료만으로 가운데 그림 지도와 판을 만든다.

  도시 자료      nation/map.json(권역으로 묶을 행정동, 명소와 귀퉁이의 자리)
  땅             표고 korea.npz(AWS Terrain Tiles 배율 10)와 거기서 셈한 물길
  마을과 나무    cities/towns.py, cities/props.py를 도트로 줄여 놓는다
atlas.py의 relief는 한 곳에 몇 분이 걸린다. 여기서는 같은 색과 같은 배치로 C가 빛을 셈해 십여 초에 끝낸다.
"""
import sys, os, json, math, random, ctypes, zlib
from pathlib import Path
from types import SimpleNamespace
import numpy as np, cv2
import atlas
from atlas import Map, onto, paths, rings, SPOT_IDS
from atlas_relief import N, SX, SY, px, mask, noise, step, dist, pillow, ribbon, route, ribbon_near, line_ext
import press, dots
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = Path(os.environ.get('NATION', '/tmp/nation'))
OLD = Path(os.environ.get('OLD', WORK/'old'))           # 먼저 나온 도시의 모형
LIB = ctypes.CDLL(str(HERE/'relief2d.so'))
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
F = ctypes.c_float


_K, _P = {}, {}


def people():
    """읍면동의 주민등록 인구와 땅 모양: [(시군구 코드, 이름, 사람 수, 도형)]. 행정안전부 주민등록 인구통계 2026년 7월"""
    if 'pop' not in _P:
        import pickle, shapely as s
        _P['pop'] = [(a, b, c, s.from_wkb(g)) for a, b, c, g in pickle.load(open(WORK/'pop.pkl', 'rb'))]
    return _P['pop']


def heads(m):
    """권역마다 사는 사람 수. 읍면동이 걸친 만큼 나누어 담는다."""
    import shapely as s
    if 'tree' not in _P:
        _P['tree'] = s.STRtree([g for *_, g in people()])
    part = {}
    for i, a in m.raw.items():
        a = a.buffer(0)
        for k in _P['tree'].query(a):
            g = people()[k][3]
            f = g.intersection(a).area/g.area
            if f > .08:                                          # 경계를 다듬으며 스친 조각은 뺀다
                part.setdefault(int(k), {})[i] = f**.35          # 좁은 시내 쪽에 사람이 더 모여 산다
    out = dict.fromkeys(m.raw, 0)
    for k, w in part.items():
        for i, f in w.items():
            out[i] += people()[k][2]*f/sum(w.values())
    return out


PLAIN = set()                                                     # 지도에 세우지 않을 귀퉁이 (도시, 번호)
TALL = {'lotte': 1.75}               # 우리나라에서 가장 높은 건물은 신도시보다 우뚝하게
# 뒤집으면 틀리는 것: 태극기, 글씨, 방향이 정해진 것
FACING = ('memorial', 'campus', 'mod(', 'kyore', 'yugwan', 'independence', 'imsi', 'assembly', 'donghaebi', 'provincial', 'port(')


class NMap(Map):
    def __init__(self, city):
        import shapely as s
        from shapely import wkb
        new, old = (json.loads((HERE/f'nation/{n}.json').read_text()) for n in ('map', 'old'))
        D = new.get(city) or old[city]
        self.city, self.work, self.D, self.old = city, WORK, D, city in old
        if self.old:                                             # 먼저 나온 도시: 읍면동 이름으로 권역을 묶는다
            dong, zone = {}, {}
            for sgg, name, _, g in people():
                if sgg in D['sgg']:
                    if 'clip' in D:                              # 먼 섬은 접는다
                        g = g.intersection(s.box(*D['clip']))
                    dong[name] = dong[name].union(g) if name in dong else g
                    zone[f'@{sgg}'] = zone[f'@{sgg}'].union(g) if f'@{sgg}' in zone else g
            words = [n for v in D['groups'].values() for n in v.split()]
            for ward in {n.split(':')[0] for n in words if ':' in n}:      # 한 읍면동을 마을 자리로 나눈다
                seed = [(n, p) for n in words if n.startswith(ward+':') for p in D['seeds'][n.split(':')[1]]]
                flat = lambda q: s.transform(q, lambda x, y: (x*.8, y), interleaved=False)
                cell = s.voronoi_polygons(s.MultiPoint([(x*.8, y) for _, (x, y) in seed]), extend_to=flat(dong[ward]).buffer(.1))
                for c_ in cell.geoms:
                    n = next(k for k, (x, y) in seed if c_.covers(s.Point(x*.8, y)))
                    q = s.transform(c_, lambda x, y: (x/.8, y), interleaved=False).intersection(dong[ward])
                    zone[n] = zone[n].union(q) if n in zone else q
            zone.update(dong)
            self.raw = {int(i): s.union_all([zone[n] for n in v.split()]) for i, v in D['groups'].items()}
            left = set(dong)-{n.split(':')[0] for n in words}
            if left and not any(n[0] == '@' for n in words):
                raise SystemExit(f'{city} 빠진 읍면동 {left}')
        else:
            self.raw = {int(i): wkb.loads(bytes.fromhex(h)) for i, h in json.loads((WORK/'area'/f'{city}.json').read_text()).items()}
        num = lambda d: {int(k): tuple(v) for k, v in d.items()}
        self.scenes = {}
        if not self.old:
            import nation
            self.scenes = {i: v[0] for i, v in nation.table()[city]['spots'].items()}
        c = self.cfg = SimpleNamespace(CODE=D.get('code', city), SPOTS=num(D['spots']), CORNERS=num(D['corners']), SEA=tuple(D['sea']), GROUPS={i: '' for i in self.raw}, NUDGE={}, UP=())
        self.models = {str(i): f'{city}{i}' for i in c.SPOTS}
        P = [*c.SPOTS.values(), *c.CORNERS.values()]
        for g in self.raw.values():
            q = max(s.get_parts(g), key=lambda p: p.area).representative_point()
            P.append((q.x, q.y))
        x0, y0, x1, y1 = s.union_all(list(self.raw.values())).bounds
        k, box = 2.6, (488, 1566, 432, 1474)            # 아래 끝은 앞줄 건물에 가려지므로 비워 둔다

        def scale(v, a, b, lo, hi, w=.045):
            t = np.linspace(a, b, 400)
            d = 1+k*sum(np.exp(-((t-p)/((b-a)*w))**2) for p in v)/len(v)/w/1.77
            f = np.cumsum(d)
            f = (f-f[0])/(f[-1]-f[0])
            i = np.linspace(0, 399, 25).astype(int)
            return t[i].tolist(), (lo+(hi-lo)*f[i]).tolist()
        c.LON, c.XS = scale([p[0] for p in P], x0, x1, box[0], box[1])
        c.LAT, y = scale([p[1] for p in P], y0, y1, 0, box[3]-box[2])
        c.YS = [box[3]-v for v in y]

    def turn(self, q, i):
        """절반쯤은 반대쪽을 보게 뒤집고 빛을 다시 셈한다. 태극기나 글씨가 있는 곳은 그대로 둔다."""
        e = self.key(i) if self.old and i in self.cfg.SPOTS else self.scenes.get(i, '')
        if i == 0 or zlib.crc32(f'{self.city}{i}'.encode()) % 2 or e.startswith(FACING) or 'taegeuk' in e:
            return q
        import oven
        q = {k: (v if k == 'ground' else np.ascontiguousarray(v[:, ::-1])) for k, v in q.items()}
        q['n'] = q['n']*np.array([-1, 1, 1], np.float32)
        q['rgb'] = np.clip(oven.shade(q), 0, 1).astype(np.float32)
        return q

    def key(self, i):
        """명소 그림의 이름."""
        if not self.old:
            return f'{self.city}{i}'
        return json.loads((ROOT/f'src/packs/{self.city}/models.json').read_text())[self.D['names'][str(i)]]

    def model(self, baked, i, corner=None):
        """명소와 귀퉁이의 물체만 담은 판. 칸에 쓰는 것과 같은 모형이다."""
        if corner is not None:
            return (OLD if self.old else baked)/f'corners/{self.city}_{corner}-2-bare.panel.npz'
        if not self.old:
            return baked/self.city/f'{self.city}{i}-bare.panel.npz'
        return OLD/self.city/f'{self.key(i)}-bare.panel.npz'

    up = None                                                    # 높이만큼 위로 옮길 양(화소). 땅을 다 쌓은 뒤 붙인다

    def project(self, lon, lat, z=None):
        x, y = Map.project(self, lon, lat)
        if self.up is None:
            return x, y
        a, b = np.atleast_1d(np.asarray(x, np.float32)-SX), np.atleast_1d(np.asarray(y, np.float32)-SY)
        d = np.concatenate([cv2.remap(self.up, a[i:i+30000, None], b[i:i+30000, None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[:, 0] for i in range(0, len(a), 30000)])
        return x, y-(d if np.ndim(y) else float(d[0]))

    def solve(self, area, city):
        """실제 자리에서 조금씩 밀어 명소끼리, 마을끼리 겹치지 않게 한다."""
        import shapely as s
        from shapely.ops import nearest_points
        c = self.cfg
        loc = {i: np.array(self.project(*p), float) for i, p in {**c.SPOTS, **c.CORNERS}.items()}
        for i, a in area.items():
            q = s.maximum_inscribed_circle(max(s.get_parts(a), key=lambda p: p.area), 2).interpolate(0)
            loc[i] = np.array([q.x, q.y])
        inner = s.Polygon(INNER)
        limit = {i: a.buffer(-10) for i, a in area.items()}
        limit.update({i: inner if i in c.SEA else city.buffer(-20) for i in (*c.SPOTS, *c.CORNERS)})
        keys = list(loc)
        P = np.array([loc[i] for i in keys])
        home, n = P.copy(), len(keys)
        big = np.array([i not in area for i in keys])
        gap = np.where(big[:, None] & big[None], 140, np.where(big[:, None] | big[None], 112, 92)).astype(float)
        for step_ in range(900):
            d = P[:, None]-P[None]
            r = np.hypot(d[..., 0], d[..., 1]*1.12)+np.eye(n)*1e6
            f = np.clip(gap/r-1, 0, .5)
            P = P+(d*f[..., None]).sum(1)*.32
            if step_ < 620:
                P += (home-P)*np.where(big, .035, .02)[:, None]
            if step_ % 6 == 0 or step_ > 860:
                for k, i in enumerate(keys):
                    if not limit[i].is_empty and not limit[i].covers(s.Point(*P[k])):
                        P[k] = nearest_points(limit[i], s.Point(*P[k]))[0].coords[0]
        return {i: P[k] for k, i in enumerate(keys)}

    def build(self):
        import shapely as s
        area = [s.transform(g.segmentize(.002), self.project, interleaved=False).buffer(0) for g in self.raw.values()]
        area = [s.union_all([p for p in s.get_parts(a) if p.area > 160] or [a]) for a in area]
        area = s.coverage_simplify([a.buffer(1.5).buffer(-1.5) for a in area], 3.0)
        city = s.union_all([a.buffer(3) for a in area]).buffer(-3).simplify(1.4).buffer(0)
        city = s.MultiPolygon([s.Polygon(p.exterior) for p in s.get_parts(city) if p.area > 160])
        return dict(zip(self.raw, area)), city


def sample(m, a, order=cv2.INTER_LINEAR, K=None):
    """표고 격자의 값을 지도 화소로 옮긴다."""
    K = K or korea()
    lon = line_ext(np.arange(N)+SX+.5, m.cfg.XS, m.cfg.LON)
    lat = line_ext(np.arange(N)+SY+.5, m.cfg.YS[::-1], m.cfg.LAT[::-1]) if m.cfg.YS[0] > m.cfg.YS[-1] else line_ext(np.arange(N)+SY+.5, m.cfg.YS, m.cfg.LAT)
    n = 2**K['z']
    u = ((lon+180)/360*n-K['x0'])*256-.5
    v = ((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-K['y0'])*256-.5
    U, V = np.meshgrid(u.astype(np.float32), v.astype(np.float32))
    return cv2.remap(a, U, V, order, borderMode=cv2.BORDER_REPLICATE), u, v


def korea():
    if not _K:
        q = np.load(WORK/'korea.npz')
        _K.update(h=q['h'].astype(np.float32), land=q['land'], acc=q['acc'], z=int(q['z']), x0=int(q['x0']), y0=int(q['y0']))
    return _K


def lonlat(K, r, c):
    n = 2**K['z']
    lon = ((c+.5)/256+K['x0'])/n*360-180
    lat = np.degrees(np.arctan(np.sinh(math.pi*(1-2*((r+.5)/256+K['y0'])/n))))
    return lon, lat


def streams(m, u, v):
    """물이 모이는 넓이가 큰 칸을 하류 쪽 이웃과 잇는다."""
    K = korea()
    a, b = max(1, int(u[0])-3), min(K['h'].shape[1]-2, int(u[-1])+4)
    c, d = max(1, int(v[0])-3), min(K['h'].shape[0]-2, int(v[-1])+4)
    A = K['acc'][c-1:d+1, a-1:b+1]
    core, best, at = A[1:-1, 1:-1], np.zeros((d-c, b-a), np.float32), np.zeros((d-c, b-a, 2), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                q = A[1+dy:A.shape[0]-1+dy, 1+dx:A.shape[1]-1+dx]
                w = (q > core) & ((best == 0) | (q < best))
                best = np.where(w, q, best)
                at[w] = (dy, dx)
    span = (b-a)*(d-c)
    lo = max(1800, min(9000, span*.018))                          # 넓은 도시는 큰 강만, 좁은 도시는 냇물도
    ys, xs = np.nonzero((core > lo) & (best > 0) & (K['land'][c:d, a:b] > 0))
    segs = []
    for y, x in zip(ys, xs):
        p = [px(m, *lonlat(K, y+c+j, x+a+i)) for j, i in ((0, 0), at[y, x])]
        w = 2.6+1.75*math.log2(core[y, x]/lo+1)
        segs.append((p[0], p[1], min(w, 17)))
    k = np.zeros((N, N), np.uint8)
    for p, q, w in segs:
        cv2.line(k, tuple(np.round(p*16).astype(int).tolist()), tuple(np.round(q*16).astype(int).tolist()), 255, max(1, int(round(w))), cv2.LINE_AA, 4)
    k = cv2.GaussianBlur(k, (0, 0), 2.6).astype(np.float32)/255
    return step(k, .30, .62), step(cv2.GaussianBlur(k, (0, 0), 3), .10, .40)


def lakes(m):
    """표고가 똑같이 평평한 곳은 물이다."""
    K = korea()
    h = K['h']
    if 'wet' not in K:                                           # 전국 격자에서 한 번만 셈한다
        f = np.round(h, 1)
        flat = (cv2.dilate(f, np.ones((3, 3))) == cv2.erode(f, np.ones((3, 3)))) & (K['land'] > 0) & (h > 6)
        q, lab, st, _ = cv2.connectedComponentsWithStats(flat.astype(np.uint8), connectivity=8)
        K['wet'] = cv2.dilate((flat & (st[lab, 4] >= 6)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    a, _, _ = sample(m, K['wet'])
    return step(cv2.GaussianBlur(a, (0, 0), 1.6), .42, .60)


NICE = (5, 10, 20, 25, 50, 100, 150, 200)                        # 등고선 간격 후보(m)


def dem(m):
    """도시 둘레의 표고. 지도 한 눈금보다 촘촘한 배율로 받아 둔다(원자료는 약 30m 간격)."""
    import urllib.request
    from concurrent.futures import ThreadPoolExecutor
    p = WORK/'dem'/f'{m.city}.npz'
    lon = line_ext(np.array([0, N])+SX, m.cfg.XS, m.cfg.LON)
    y = np.array([N, -100])+SY                                   # 산을 앉히려고 지도를 조금 내려도 북쪽 표고가 모자라지 않게
    lat = line_ext(y, m.cfg.YS[::-1], m.cfg.LAT[::-1])
    if not p.exists():
        fine = min((b-a)/max(d-c, 1e-6) for a, b, c, d in zip(m.cfg.LON, m.cfg.LON[1:], m.cfg.XS, m.cfg.XS[1:]))   # 가장 넓힌 곳의 한 눈금
        z = int(np.clip(math.ceil(math.log2(360/256/max(fine, 1e-6)))-1, 10, 12))
        while True:
            n = 2**z
            tx = lambda v: (v+180)/360*n
            ty = lambda v: (1-math.asinh(math.tan(math.radians(v)))/math.pi)/2*n
            x0, x1, y0, y1 = int(tx(lon[0])), int(tx(lon[1])), int(ty(max(lat))), int(ty(min(lat)))
            if (x1-x0+1)*(y1-y0+1) <= 110 or z == 9:
                break
            z -= 1
        h = np.zeros(((y1-y0+1)*256, (x1-x0+1)*256), np.float32)

        def get(a):
            for k in range(4):
                try:
                    b = urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{a[0]}/{a[1]}.png', timeout=40).read()
                    break
                except Exception as e:
                    err = e
            else:
                raise err
            q = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
            h[(a[1]-y0)*256:(a[1]-y0+1)*256, (a[0]-x0)*256:(a[0]-x0+1)*256] = q[..., 2]*256+q[..., 1]+q[..., 0]/256-32768
        with ThreadPoolExecutor(12) as ex:
            list(ex.map(get, [(x, y) for x in range(x0, x1+1) for y in range(y0, y1+1)]))
        p.parent.mkdir(exist_ok=True)
        np.savez(p, h=h.astype(np.float16), z=z, x0=x0, y0=y0)
    q = np.load(p)
    return dict(h=q['h'].astype(np.float32), z=int(q['z']), x0=int(q['x0']), y0=int(q['y0']))


def contours(E, land):
    """실제 표고에서 등고선 높이와 층 번호를 정한다. 간격은 도시의 높낮이에 맞추고, 낮은 두 구간에는 사이 선을 더 넣는다."""
    v = E[land]
    lo, hi = float(np.percentile(v, 2)), float(np.percentile(v, 99.7))
    gap = next((g for g in NICE if (hi-lo)/g <= 12), 200)
    base = math.floor(max(lo, 0)/gap)*gap
    cuts = [base+gap*k for k in (.2, .5, 1, 1.5)]+[base+gap*k for k in range(2, 22)]
    cuts = [c for n, c in enumerate(cuts) if c-base >= 5 and (n == 0 or c-cuts[n-1] >= 5) and c > lo*.98]
    lev, few = np.zeros(E.shape, np.int32), 150*(E.shape[0]/N)**2
    for c in cuts:                                               # 자료의 잡티로 생긴 작은 섬과 구멍은 지운다
        on = (E >= c).astype(np.uint8)
        if not on.any():
            break
        for flip in (0, 1):
            lab, st = cv2.connectedComponentsWithStats(on ^ flip, connectivity=4)[1:3]
            on[(st[lab, 4] < few) & ((on ^ flip) > 0)] = flip
        lev += on
    return lev, gap, cuts, max(1, sum(c <= hi for c in cuts)), lo, hi


# 높이마다 바뀌는 땅빛. 칸 그림의 잔디와 숲, 흙과 바위에서 고른 빛이라 판과 칸이 한 재료로 보인다
TINT = [(0, '#9cb458'), (.10, '#86a54c'), (.22, '#6f9443'), (.36, '#5b823c'), (.50, '#6f8445'), (.62, '#8f8a50'), (.74, '#a0885c'), (.86, '#9c7f62'), (1.0, '#d3c8b4')]
WALLC = '#93704a'


INNER = [(592, 496), (1536, 488), (1552, 1440), (520, 1440)]      # 명소와 마을이 틀을 넘지 않는 범위


def place(m):
    """올라간 자리에서 명소와 마을의 간격을 벌리고 구역 모양을 정한다."""
    import shapely as s
    from atlas import onto
    area, city = m.build()
    inner = s.Polygon(INNER)
    near = {i: a.intersection(inner) for i, a in area.items()}
    near = {i: a if a.area > 900 else area[i] for i, a in near.items()}
    town = city.intersection(inner)
    loc = m.solve(near, town)
    for i in loc:                                                # 바다에 선 명소도 틀 안에 둔다
        q = s.Point(*loc[i])
        if not inner.covers(q):
            loc[i] = np.array(s.ops.nearest_points(inner, q)[0].coords[0])
    out, marks = {}, []
    for i in (*m.cfg.SPOTS, *m.cfg.CORNERS):
        x, y = loc[i]
        r = 58 if i in m.cfg.SPOTS else 50
        shape = s.affinity.scale(s.Point(x, y-2).buffer(r, quad_segs=8), 1, .80)
        marks.append(shape)
        out[i] = dict(c=onto(x, y), zone=paths(shape), r=r+4)
    for i, a in area.items():
        out[i] = dict(c=onto(*loc[i]), r=42, zone=paths(a.difference(s.union_all(marks))))
    return area, city, loc, out


def drape(Z):
    """높이만큼 위로 올라간 양. 앞산에 가린 뒷비탈은 능선 바로 위로 접어 경계선이 꼬이지 않게 한다."""
    i = np.arange(N, dtype=np.float32)[:, None]
    a = .85*i-cv2.GaussianBlur(Z, (0, 0), 4)
    return (i-(np.minimum.accumulate(a[::-1], 0)[::-1]+.15*i)).astype(np.float32)


H = 2                                                            # 판 한 눈금에 찍는 도트 수. 명소 그림과 같다
HN = N*H
up2 = lambda a: cv2.resize(np.asarray(a, np.float32), (HN, HN), interpolation=cv2.INTER_CUBIC)


def far(k):
    """안쪽으로 떨어진 거리(판 눈금). 촘촘한 격자에서도 같은 단위다."""
    return cv2.distanceTransform(k.astype(np.uint8), cv2.DIST_L2, 5)*(N/k.shape[0])


def stack(E, sea, land):
    """등고선마다 한 층씩 쌓는다. 층은 가장자리에서 두세 눈금 안에 올라선다."""
    lev, gap, cuts, top, lo, hi = contours(E, land)
    rise = float(np.clip(28+(hi-lo)*.056, 28, 84))/top           # 한 층이 올라가는 눈금 수
    Z, wall, lip = (np.zeros(E.shape, np.float32) for _ in range(3))
    w = 3.2 if E.shape[0] == N else 2.5
    for k in range(1, int(lev.max())+1):
        on = lev >= k
        if not on.any():
            break
        d = far(on)
        Z += rise*step(d, 0, w)
        wall[(d > 0) & (d < w*.92)] = 1
        lip[(d >= w*.92) & (d < w*.92+1.6)] = 1
    Z = np.where(sea, 0, Z+3.0*step(far(~sea), 0, 3))            # 바닷가의 낮은 턱
    n = E.shape[0]
    back = np.arange(n, dtype=np.float32)*N/n-(BACK[0][1]-SY)
    Z = np.minimum(Z, np.maximum(back, 0)[:, None]+38)           # 뒷벽 앞의 산은 벽 높이까지만 솟는다
    Z = (Z*step(np.arange(n, 0, -1, dtype=np.float32)*N/n, 34, 130)[:, None]).astype(np.float32)   # 앞줄 끝은 바닥까지 낮춘다
    return Z, lev, gap, cuts, top, wall, lip*(1-wall)


def ground(m, city):
    """실제 표고를 지도 화소로 옮겨 바다와 층을 정한다."""
    K = korea()
    land = mask(city)
    E = sample(m, (Q := dem(m))['h'], K=Q)[0]
    _, u, v_ = sample(m, K['land'].astype(np.float32))
    dry = sample(m, K['land'].astype(np.float32))[0] > .5
    sea = ~dry & ~land
    lab, st = cv2.connectedComponentsWithStats(sea.astype(np.uint8))[1:3]      # 틈으로 생긴 작은 물은 뺀다
    sea &= st[lab, 4] > 900
    far = np.ones((N, N), bool)
    far[3:-3, 3:-3] = False
    lab, st = cv2.connectedComponentsWithStats((~land & ~sea).astype(np.uint8))[1:3]    # 이웃 고장과 이어지지 않은 부두와 갯벌은 이 도시 땅이다
    keep = np.isin(np.arange(len(st)), np.unique(lab[far])) | (st[:, 4] > 60000)
    land = land | ((lab > 0) & ~keep[lab])
    E = np.maximum(np.where(land & ~dry, np.maximum(E, 2), E), 0)
    E = cv2.GaussianBlur(E, (0, 0), 3.3)                         # 잔주름을 펴서 층을 도톰하게
    Z, *_ = stack(E, sea, land)
    return SimpleNamespace(E=E, land=land, sea=sea, u=u, v=v_, Z=Z)


def raise_(m):
    """땅을 쌓고, 이제부터 자리와 경계를 높이만큼 올라간 화면 자리로 읽게 한다. 북쪽 끝 산이 틀에 잘리지 않게 먼저 그만큼 내려 놓는다."""
    G = ground(m, m.build()[1])
    up = drape(G.Z)
    rows = np.where(G.land.any(1))[0]
    head = up[rows[0]:rows[0]+190][G.land[rows[0]:rows[0]+190]]
    y0, y1 = min(m.cfg.YS), max(m.cfg.YS)
    down = float(np.clip(np.percentile(head, 80)*.9, 0, 72))
    m.cfg.YS = [y1-(y1-y)*(y1-y0-down)/(y1-y0) for y in m.cfg.YS]
    G = ground(m, m.build()[1])
    m.up = drape(G.Z)
    return G


def canopy(cell=11, seed=7):
    """위에서 내려다본 나무 우듬지: 자리마다 둥글게 솟은 높이(0~1)와 나무마다 다른 빛."""
    n = HN//cell+4
    r = np.random.default_rng(seed)
    ox, oy, rad, hue = (r.uniform(a, b, (n, n)).astype(np.float32) for a, b in ((.12, .88), (.12, .88), (.58, .95), (0, 1)))
    g = (np.arange(HN, dtype=np.float32)+.5)/cell
    i = np.floor(g).astype(int)
    best, tone = np.zeros((HN, HN), np.float32), np.zeros((HN, HN), np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            J = np.ix_(i+dy+1, i+dx+1)
            d = ((g[None]-(i+dx)[None]-ox[J])**2+(g[:, None]-(i+dy)[:, None]-oy[J])**2)/rad[J]**2
            h = (np.sqrt(np.clip(1-d, 0, 1))*rad[J]).astype(np.float32)
            on = h > best
            best[on], tone[on] = h[on], hue[J][on]
    return best, tone


def band(P, w):
    """길과 물의 띠를 촘촘한 격자에 긋는다."""
    k = np.zeros((HN, HN), np.uint8)
    Q = np.round((np.array(P)*H+.5)*16).astype(np.int32)
    cv2.polylines(k, [Q], False, 255, int(round(w*H)), cv2.LINE_AA, 4)
    return k.astype(np.float32)/255


def terrain(m, G, area, loc):
    """자리와 물길은 판 눈금(N)에서 정하고, 층과 색은 그 두 배 격자(HN)에 찍는다."""
    from toys import lin as L
    c, D = m.cfg, m.D
    land, sea, E, u, v_ = G.land, G.sea, G.E, G.u, G.v
    out = ~land & ~sea
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    top_ = {i: p-[SX, SY] for i, p in loc.items()}               # 화면에 보이는 자리
    row = np.arange(N, dtype=np.float32)
    at_ = {i: np.array([p[0], float(np.interp(p[1], row-m.up[:, int(np.clip(p[0], 0, N-1))], row))]) for i, p in top_.items()}   # 그 아래 땅의 자리
    inside, coast, off = dist(land), dist(~sea), dist(sea)
    n1, n2 = noise(26, 3), noise(90, 5)
    water, bank = streams(m, u, v_)
    water, bank = water*~sea, bank*~sea
    lake = lakes(m)
    for lon, lat, rx, ry, a in D.get('lakes', ()):
        x, y = at_[9] if lon == 0 else px(m, lon, lat)
        cv2.ellipse(k := np.zeros((N, N), np.uint8), (int(x), int(y)), (int(rx), int(ry)), a, 0, 360, 255, -1, cv2.LINE_AA)
        k = cv2.GaussianBlur(k, (0, 0), 7).astype(np.float32)/255+.55*(noise(18, 21)-.5)
        lake = np.maximum(lake, step(k, .46, .54))
    water = np.maximum(water, lake)
    bank = np.maximum(bank, cv2.dilate(lake, np.ones((9, 9), np.uint8)))
    lab, st = cv2.connectedComponentsWithStats((lake > .5).astype(np.uint8))[1:3]
    for k in range(1, len(st)):                                  # 호수는 한 높이로 평평하다
        if st[k, 4] > 60:
            E[lab == k] = np.percentile(E[lab == k], 12)
    # ---- 촘촘한 격자로
    side = np.stack([up2(dist(k)-dist(~k)) if k.any() else np.full((HN, HN), -1e4, np.float32) for k in (sea, land, out)]).argmax(0)
    sea2, land2, out2 = side == 0, side == 1, side == 2
    Z, lev, gap, cuts, top, wall, lip = stack(up2(E), sea2, land2)
    Y, X = np.mgrid[0:HN, 0:HN].astype(np.float32)
    Y, X = (Y+.5)/H, (X+.5)/H
    for i, (x, y) in at_.items():                                # 마을과 명소가 앉을 자리는 그 높이로 고른다
        r0, r1 = (20, 38) if i in area else (26, 46)
        X0, X1, Y0, Y1 = (int(np.clip(v, 0, N))*H for v in (x-r1, x+r1+1, y-r1, y+r1+1))
        if X1 > X0 and Y1 > Y0 and i not in c.SEA:
            w = 1-step(np.hypot(X[Y0:Y1, X0:X1]-x, (Y[Y0:Y1, X0:X1]-y-6)*1.2), r0, r1)
            Z[Y0:Y1, X0:X1] = Z[Y0:Y1, X0:X1]*(1-w)+float(y-top_[i][1])*w
            wall[Y0:Y1, X0:X1] *= 1-w
            lip[Y0:Y1, X0:X1] *= 1-w
    W = step(up2(water), .36, .60)
    B = step(up2(bank), .30, .55)
    Z = Z-2.4*cv2.GaussianBlur(W, (0, 0), 1.6)*~sea2
    # 길: 마을을 잇는 가장 짧은 나무
    lo_, wl = lev[::H, ::H], cv2.resize(wall, (N, N), interpolation=cv2.INTER_AREA)
    rc = 1+np.where(sea, 900, 0)+wl*5+np.where(water > .2, 14, 0)+np.where(coast < 9, 30, 0)+(lo_/max(top, 1)*3)**2
    hubs = [at_[0], at_[27]]+[at_[i] for i in area]
    hubs = [p for p in hubs if 4 < p[0] < N-4 and 4 < p[1] < N-4]
    links, seen = [], {0}
    while len(seen) < len(hubs):
        d, a, b = min((math.hypot(*(hubs[a]-hubs[b])), a, b) for a in seen for b in range(len(hubs)) if b not in seen)
        links.append((a, b)); seen.add(b)
    roads = [route5(rc, hubs[a], hubs[b]) for a, b in links if math.hypot(*(hubs[a]-hubs[b])) < 330]
    road = np.max([band(P, 4.4) for P in roads], 0) if roads else np.zeros((HN, HN), np.float32)
    kerb = np.max([band(P, 6.6) for P in roads], 0) if roads else road
    town = np.zeros((N, N), np.float32)
    for i in area:
        x, y = at_[i]
        town = np.maximum(town, 1-step(np.hypot(xx-x, (yy-y)*1.1)+22*(n1-.5), 24, 38))
    for i in (*c.SPOTS, *c.CORNERS):
        x, y = at_[i]
        town = np.maximum(town, .60*(1-step(np.hypot(xx-x, yy-y), 24, 46)))
    # ---- 칠: 높이마다 물감을 바꾼다
    ramp_ = lambda v, S_: np.stack([np.interp(v, [a for a, _ in S_], [float(L(h)[k]) for _, h in S_]) for k in range(3)], -1).astype(np.float32)
    one = lambda h: np.array([float(q) for q in L(h)], np.float32)

    def mix(a, b, k):
        """칠할 곳만 골라 덧칠한다."""
        on = k > .004
        w = k[on][:, None]
        a[on] = a[on]*(1-w)+(b[on] if getattr(b, 'ndim', 1) == 3 else b)*w
        return a
    N1, N2, TW = up2(n1), up2(n2), up2(town)
    tint = ramp_(np.clip(np.arange(26)/max(top, 6), 0, 1), TINT)*np.where(np.arange(26) % 2, .95, 1.03)[:, None].astype(np.float32)
    col = tint[np.clip(lev, 0, 25)]                              # 낮은 도시는 풀빛에서 끝난다
    r = np.random.default_rng(4)
    fleck = cv2.GaussianBlur(r.random((HN, HN)).astype(np.float32), (0, 0), .8)
    fleck = (fleck > .74).astype(np.float32)-(fleck < .27)       # 풀포기
    col *= (1+.12*(N1-.5)+.14*(N2-.5)+.11*fleck)[..., None]
    fu, fv = (X+Y*.25)/17, (Y-X*.25)/12
    idx = r.random((200, 200))[np.floor(fu).astype(int) % 200, np.floor(fv).astype(int) % 200]
    field = ramp_(idx, [(0, '#a8b95c'), (.4, '#c4bb68'), (.7, '#cdb576'), (1, '#8fab54')])
    furrow = ((fv*12) % 2.0) < .55                               # 논밭의 고랑
    field *= np.where(furrow, .90, 1.02)[..., None].astype(np.float32)
    field[((fu % 1) < .075) | ((fv % 1) < .10)] = one('#7c9a4a')
    low = np.exp(-(dist(water < .5)/34)**2) if (water > .5).any() else 0*water
    farm = step(up2(low), .15, .30)*(lev <= 1)*(N2 > .40)*(TW < .2)
    col = mix(col, field, farm.astype(np.float32))
    col = mix(col, one('#d2c4a4'), np.clip(TW*.92, 0, 1)*(lev < max(3, top*.6)))
    # 숲: 산으로 갈수록 나무 우듬지가 빽빽하다. 우듬지만큼 땅을 돋워 빛과 그늘이 스스로 진다
    crown_, hue = canopy()
    rise = lev/max(top, 5)
    wood = step(rise+.34*(N1-.5)+.30*(N2-.5), .07, .17)*(1-step(rise+.2*(N1-.5), .80, .95))
    wood = (wood*(1-np.clip(farm*2., 0, 1))*(1-np.clip(TW*2.2, 0, 1))*(1-np.clip(W+B, 0, 1))*(1-np.clip(kerb*1.5, 0, 1))*(1-.85*wall)*~sea2).astype(np.float32)
    leafy = ramp_(hue, [(0, '#4a6a30'), (.45, '#5c7f38'), (.8, '#728f40'), (1, '#8a9a48')])*(.66+.48*crown_)[..., None]
    col = mix(col, leafy*.62+col*.38, wood*.86)
    Z = Z+(wood*crown_*1.9*(1-.45*out2)).astype(np.float32)
    C2 = far(~sea2)
    beach = land2 & (C2 < 7+5*(N1-.5)) & (lev < 1)
    col = mix(col, one('#dfcc9f'), cv2.GaussianBlur(beach.astype(np.float32), (0, 0), 1))
    k = wall*(1-W)*(1-.6*road)
    strata = 1+.16*np.sin(Y*2.2+N1*9)                            # 층 옆면의 흙결
    col = mix(col, col*.30+one(WALLC)*1.05*strata[..., None], k)
    col *= (1+.20*lip*(1-W)*(1-road))[..., None]
    col = mix(col, one('#b9a87c'), np.clip(B-W, 0, 1)*.55)
    col = mix(col, one('#a4947a'), np.clip(kerb-road, 0, 1)*.7)
    col = mix(col, one('#e9e0ca'), road)
    col = mix(col, ramp_(N1, [(.3, '#2f8098'), (.7, '#52a0ae')]), W)
    p = col[out2]                                                # 이웃 고장은 같은 층에 바랜 물감
    p = (p*.35+(p @ np.array([.3, .59, .11], np.float32))[:, None]*.65)*.50+one('#b9b89a')*.50
    w = (W[out2]*.8)[:, None]
    col[out2] = p*(1-w)+one('#8fb2b6')*w
    wob = up2(off+7*(noise(40, 8)-.5))[sea2]
    bed = np.digitize(wob, [9, 24, 48, 84, 130, 190])            # 바다도 깊이마다 층을 둔다
    deep = np.stack([one(h) for h in ('#93d2c6', '#66bcc0', '#419fb4', '#2e86a4', '#257396', '#206488', '#1c587a')])[bed]
    w = np.clip(1.4-np.abs(wob-4)/2.2, 0, 1)[:, None]*.95
    col[sea2] = deep*(1-w)+.97*w
    ids = np.where(land2, 100+lev, 200+lev).astype(np.uint8)
    ids[W > .5] = np.where(land2, 140, 240)[W > .5]
    ids[sea2] = 40+bed
    m.gap, m.cuts, m.top = gap, cuts, top
    small = lambda a: cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA)
    return SimpleNamespace(Z=Z, z=small(Z), col=col, sea=sea, land=land, out=out, hill=lo_/max(top, 1)*3.2, wet=sea2 | (W > .5), water=water, kerb=small(kerb), town=town,
                           inside=inside, coast=coast, off=off, n1=n1, at=at_, top=top_, ids=ids)


def route5(cost, a, b):
    from skimage.graph import route_through_array
    q = 5
    n = N//q
    c = cv2.resize(cost.astype(np.float32), (n, n), interpolation=cv2.INTER_AREA)
    A, B = [tuple(int(np.clip(v/q, 0, n-1)) for v in p[::-1]) for p in (a, b)]
    w, _ = route_through_array(c, A, B, fully_connected=True, geometric=True)
    P = np.array(w, float)[:, ::-1]*q+q/2
    P[0], P[-1] = a, b
    if len(P) > 4:
        k = np.ones(5)/5
        e = np.pad(P, ((2, 2), (0, 0)), 'edge')
        P = np.stack([np.convolve(e[:, i], k, 'valid') for i in (0, 1)], 1)
        P[0], P[-1] = a, b
    return [p for p in P]


HEAD = 64*H                                                      # 뒷벽 위로 솟는 산을 담을 줄 수
BACK = (521, 420), (1607, 411)                                   # 상자 뒷벽과 바닥이 만나는 선


def paint(T):
    """빛을 셈하고 높이만큼 위로 올려 그린다. sRGB와 상자 안에서 솟은 땅인지, 그 화소에 온 땅의 줄 번호를 돌려준다."""
    n = HN
    z = np.ascontiguousarray(T.Z.astype(np.float32)*H)
    o = np.empty((n, n, 2), np.float32)
    LIB.lit(_p(z), n, n, F(-.70), F(-.35), F(.80), 180, H, _p(o))
    lit_ = np.where(T.wet, .80, o[..., 0])[..., None]
    ao = np.maximum(o[..., 1:], .05)
    e = T.col*(np.array([1.16, 1.05, .86], np.float32)*lit_+np.array([.22, .31, .42], np.float32)*ao)
    rgb = np.clip(dots.srgb(np.clip(e*1.02, 1e-5, None)), 0, 1).astype(np.float32)
    (x0, y0), (x1, y1) = BACK
    x = (np.arange(n)+.5)/H+SX
    line = ((y0+(x-x0)*(y1-y0)/(x1-x0))-SY)*H
    inbox = (np.arange(n)[:, None] >= line[None]).astype(np.float32)
    top = lambda v: np.ascontiguousarray(np.pad(v, ((HEAD, 0),)+((0, 0),)*(v.ndim-1)).astype(np.float32))
    src = top(np.dstack([rgb, inbox]))
    dst, row = np.empty_like(src), np.empty((n+HEAD, n), np.int16)
    LIB.lean(_p(top(np.maximum(z, 0))), _p(src), 4, n, n+HEAD, F(1.0), _p(dst), _p(row))
    return dst, row


BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32)/16+1/32


def grain(rgb, step_=.062, mix=.80):
    """밝기를 단으로 끊고 경계를 도트로 흩뿌린다."""
    h, w = rgb.shape[:2]
    y = rgb @ np.array([.299, .587, .114], np.float32)
    b = np.tile(BAY, (h//4+1, w//4+1))[:h, :w]
    q = np.floor(y/step_+(b-.5)*mix+.5)*step_
    return np.clip(rgb*(np.clip(q, .04, 1)/np.maximum(y, .02))[..., None], 0, 1)


def things(p):
    """물체만 담은 판. 솟은 바닥은 지도 위에서 판자처럼 보이므로 뺀다."""
    q = press.panel(p)
    g = np.append(q['ground'], False)[np.where(q['key'] >= 0, q['key']//dots.PARTS, -1)]
    k = np.where(g, -1, q['key'])
    if (k >= 0).sum() > 4000:
        q['key'] = k
    return q


_S = {}
def sprite(kind, name, w, h):
    k = (kind, name, w, h)
    if k not in _S:
        p = WORK/f'bake/{kind}/{name}-0-bare.panel.npz' if kind == 'props' else HOMES/name
        _S[k] = press.mini(things(p), w, h)
    return _S[k]


# 집은 게임에서 짓는 한옥, 아파트, 신도시 그대로다. 하나가 뜻하는 사람 수와 지도에서의 크기(판 눈금)
HOMES = Path(os.environ.get('HOMES', WORK/'homes'))                 # maphouse.py가 여러 방향으로 돌려 구운 집
HOME = dict(hanok=(5, 34, 30), apart=(4, 50, 50), town=(6, 108, 122))     # 방향 수, 가로, 세로. 신도시가 가장 크고 한옥이 가장 작다. 모두 명소보다 작다


def plan(P):
    """권역의 사람 수 → 집의 목록. 큰 도시는 신도시·아파트·한옥, 작은 도시는 붐비는 동네에 아파트, 한적한 동네에 한옥."""
    top, total = max(P.values()), sum(P.values())
    out = {}
    for i, n in P.items():
        r = n/top                                                # 이 도시에서 가장 붐비는 동네에 견준 정도
        if total >= 380000:
            k = [('town', 2), ('apart', 1)] if r > .80 else [('town', 1), ('apart', 3)] if r > .50 else [('town', 1), ('apart', 1), ('hanok', 1)] if r > .34 else [('apart', 3), ('hanok', 1)] if r > .20 else [('apart', 2), ('hanok', 2)] if r > .12 else [('apart', 1), ('hanok', 3)] if r > .06 else [('hanok', 3)] if r > .025 else [('hanok', 2)]
        else:
            k = [('apart', 5), ('hanok', 1)] if r > .72 else [('apart', 4), ('hanok', 1)] if r > .48 else [('apart', 2), ('hanok', 3)] if r > .28 else [('apart', 1), ('hanok', 4)] if r > .17 else [('hanok', 5)] if r > .10 else [('hanok', 3)] if r > .05 else [('hanok', 2)]
        out[i] = [a for a, n_ in k for _ in range(n_)]
    return out


def homes(m, T, area, row):
    """권역 안의 낮고 평평한 자리에 가운데부터 집을 채운다. (x, y, 종류, 그림, 크기)"""
    import shapely as s
    P = heads(m)
    todo, out = plan(P), []
    m.heads = {i: round(v) for i, v in P.items()}
    pins = [T.top[i] for i in (*m.cfg.SPOTS, *m.cfg.CORNERS) if (m.city, i) not in PLAIN]
    rng = np.random.default_rng(zlib.crc32(m.city.encode())+7)
    steep = cv2.blur(np.hypot(cv2.Sobel(T.z, cv2.CV_32F, 1, 0), cv2.Sobel(T.z, cv2.CV_32F, 0, 1)), (31, 31))
    for i in sorted(area, key=lambda i: -P[i]):
        c, poly = T.top[i], area[i].buffer(-9)
        x0, y0, x1, y1 = area[i].bounds
        pts = [(c[0], c[1])]+[(x-SX, y-SY) for x, y in rng.uniform((x0, y0), (x1, y1), (700, 2))]
        for n, kind in enumerate(todo[i]):
            w, h = HOME[kind][1:]
            best, cost = None, 1e9
            for x, y in pts:
                X, Y = int(np.clip(x, 0, N-1)), int(np.clip(y, 0, N-1))
                g = int(row[Y*H, X*H])//H                        # 화면 자리 아래의 땅
                g = min(max(g, 0), N-1)
                d = math.hypot(x-c[0], y-c[1])
                if n and (not poly.covers(s.Point(x+SX, y+SY)) or T.water[g, X] > .1 or T.sea[g, X]):
                    continue
                near = min((math.hypot(x-a, (y-b)*1.25)-(w*.40+HOME[k][1]*.40) for a, b, k, *_ in out), default=99)
                pin = min(math.hypot(x-a, (y-b)*1.1)-(66+w*.34) for a, b in pins)
                hide = 0                                         # 높은 신도시가 뒤의 명소와 집을 가리지 않게
                if kind == 'town':
                    hide = sum(110 for a, b in pins if abs(x-a) < 104 and 0 < y-b < 160)
                else:
                    hide = sum(70 for a, b, k, *_ in out if k == 'town' and abs(x-a) < 62 and 0 < b-y < 125)
                q = d*(.55 if kind != 'town' else .40)+float(steep[g, X])*3.2+max(0, -near)*14+max(0, -pin)*9+hide+(0 if 30 < y < N-70 else 60)
                if q < cost:
                    best, cost = (x, y), q
            if best and (n == 0 or cost < 260):
                out.append((*best, kind, f'{kind}{rng.integers(HOME[kind][0])}.npz', (1.12 if P[i] > .8*max(P.values()) else 1.0) if kind == 'town' else 1.0))
    return out


def draw(m, G, baked, area, loc, regs):
    S, Zc = 2, 4096
    seed = zlib.crc32(m.city.encode())
    rr = random.Random(seed)
    T = terrain(m, G, area, loc)
    pic, over_ = paint(T)
    row = np.maximum(over_[HEAD:].astype(np.int32)-HEAD, 0)
    pre = lambda o: np.dstack([o[..., :3]*o[..., 3:], o[..., 3:]]).astype(np.float32)
    A = np.array([[1, -.2, 200], [.2, 1, -204.8], [0, 0, 1.]])
    side = m.D.get('frame', 'public/img/cn/base.webp')           # 단청 테두리
    if side not in _S:
        _S[side] = (np.clip(cv2.resize(press.read(ROOT/side), (Zc, Zc), interpolation=cv2.INTER_CUBIC), 0, 1)*255+.5).astype(np.uint8)
    out = _S[side].astype(np.float32)/255

    def poly(P):
        k = np.zeros((Zc, Zc), np.uint8)
        P = np.array(P, float) @ A[:2, :2].T+A[:2, 2]
        cv2.fillPoly(k, [np.round(P*S*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return (k/255.).astype(np.float32)[..., None]
    wood = poly([(412, 319), (1730, 307), (1760, 1662), (304, 1643)])
    if not m.old or m.D.get('wood'):                             # 겉모습이 따로 있는 판은 지도 둘레를 그대로 둔다
        for ch, v in enumerate((0xef/255, 0xd4/255, 0xa6/255, 1)):
            out[..., ch] += (v-out[..., ch])*wood[..., 0]
    del wood
    M = (np.diag([S, S, 1.]) @ A @ np.array([[1/H, 0, SX+.5/H], [0, 1/H, SY+.5/H], [0, 0, 1.]]))[:2]
    M = M @ np.array([[1, 0, 0], [0, 1, -HEAD], [0, 0, 1.]])
    warp = lambda a, how, edge=cv2.BORDER_REPLICATE: cv2.warpAffine(a, M, (Zc, Zc), flags=how, borderMode=edge)
    img = grain(warp(pic[..., :3], cv2.INTER_LINEAR))
    ids = warp(np.take_along_axis(np.pad(T.ids, ((HEAD, 0), (0, 0))), over_.astype(np.int64), 0), cv2.INTER_NEAREST)
    line, shore = np.zeros((Zc, Zc), bool), np.zeros((Zc, Zc), bool)
    kind = np.where(ids < 100, 0, np.where(ids < 200, 1, 2)).astype(np.uint8)
    wet = (ids == 140) | (ids == 240)
    for dy, dx in ((0, 1), (1, 0)):
        p, q = (slice(None, Zc-dy), slice(None, Zc-dx)), (slice(dy, None), slice(dx, None))
        line[p] |= (ids[p] != ids[q]) & (kind[p] == kind[q]) & (kind[p] > 0) & ~wet[p] & ~wet[q]
        shore[p] |= kind[p] != kind[q]
    img[line & (kind == 1)] *= np.array([.66, .60, .55], np.float32)    # 등고선
    img[line & (kind == 2)] *= .84
    shore = cv2.dilate(shore.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    img[shore] = img[shore]*.45                                  # 물가와 시 경계
    ridge = warp(pic[..., 3], cv2.INTER_NEAREST, cv2.BORDER_CONSTANT)                 # 뒷벽 위로 솟는 산
    clip = poly([(521, 420), (1607, 411), (1625, 1522), (447, 1503)])
    clip = (clip > .5).astype(np.float32)
    bx, by = np.arange(Zc, dtype=np.float32)[None]/S, np.arange(Zc, dtype=np.float32)[:, None]/S
    (qx, qy), (rx, ry) = (np.array(p) @ A[:2, :2].T+A[:2, 2] for p in BACK)
    wall_ = qy+(bx-qx)*(ry-qy)/(rx-qx)                           # 뒷벽과 바닥이 만나는 선
    peak = ((ridge > .5) & (by > wall_-150) & (by < wall_+3) & (bx > qx-20) & (bx < rx+6)).astype(np.float32)[..., None]
    full = (clip[..., 0]+peak[..., 0]) > .5                      # 뒷벽 위로 솟는 산도 함께 칠해 둔다
    out[full, :3] = img[full]
    out[full, 3] = 1
    del img, pic, line, shore, kind, wet, full, ridge
    T.col = T.Z = None
    pins = [*m.cfg.SPOTS, *m.cfg.CORNERS]
    seam = np.zeros((Zc, Zc), np.uint8)
    for i, r in regs.items():
        if int(i) not in pins:
            for q in rings(r['zone']):
                cv2.polylines(seam, [np.round(q*S*16).astype(np.int32)], True, 255, 3, cv2.LINE_AA, 4)
    for i in pins:
        for q in rings(regs[str(i)]['zone']):
            cv2.fillPoly(seam, [np.round(q*S).astype(np.int32)], 0)
            cv2.polylines(seam, [np.round(q*S).astype(np.int32)], True, 0, 9)
    seam = cv2.GaussianBlur(seam, (0, 0), .8).astype(np.float32)[..., None]/255*.55*clip
    for ch, v in enumerate((1, .99, .90)):
        out[..., ch] += (v-out[..., ch])*seam[..., 0]
    del seam
    # ---- 마을, 나무, 배, 명소. 자리는 모두 높이만큼 올라간 화면 자리다
    board = lambda x, y: (x+SX-.2*(y+SY-1000), y+SY+.2*(x+SX-1024))
    art, busy = [], [(*T.top[i], 62) for i in pins]

    def stand(a, x, y, soft=False):
        bx, by = board(x, y)
        w, h = round(a.shape[1]/S), round(a.shape[0]/S)
        art.append(([round(bx-w/2), round(by-h), w, h], pre(a), by, soft, False))
    lots, spread = homes(m, T, area, row), 0
    for x, y, kind, k, big in lots:
        w, h = HOME[kind][1:]
        stand(sprite(kind, k, round(w*big), round(h*big)), x, y+h*.36)
        busy.append((x, y, w*.42))
        spread += 1
    free = lambda x, y, r_: all((x-a)**2+(y-b)**2 > (r_+d)**2 for a, b, d in busy)
    R = np.random.default_rng(seed)
    cand = R.random((9000, 3))
    cand[:, :2] *= N
    n = 0
    for x, y, p0 in cand:
        X_, Y_ = int(x), int(y)
        if not (T.land[Y_, X_] or T.out[Y_, X_]) or T.water[Y_, X_] > .02 or T.kerb[Y_, X_] > .02 or T.town[Y_, X_] > .45:
            continue
        hh = T.hill[Y_, X_]
        t_ = np.clip((T.n1[Y_, X_]+.10*np.clip(hh-.5, 0, 1)-.56)/.14, 0, 1)*np.clip((hh-.2)/.6, 0, 1)
        p = (.03+.60*t_*(1-.5*(hh > 2.2)))*(.22 if T.out[Y_, X_] else .8)
        if p0 > p or (T.land[Y_, X_] and T.inside[Y_, X_] < 8) or T.coast[Y_, X_] < 10:
            continue
        yt = y-float(T.z[Y_, X_])
        if yt < 4 or abs(int(row[int(yt)*H, X_*H])-Y_*H) > 5*H or not free(x, yt, 3):      # 산 뒤에 가린 나무는 그리지 않는다
            continue
        busy.append((x, yt, 8.5))
        name = ('bloom0' if rr.random() < .05 and hh < 1.2 else ('grove0', 'grove4', 'solo0', 'grove1')[rr.randrange(4)] if hh < 1.6 else ('grove2', 'grove3', 'grove1', 'solo1')[rr.randrange(4)])
        stand(sprite('props', name, 24 if name[0] != 's' else 15, 24), x, yt+7, True)
        n += 1
        if n > 260:
            break
    if T.sea.any():
        k = 0
        for x, y, p0 in R.random((3000, 3))*[N, N, 1]:
            if T.off[int(y), int(x)] < 30 or abs(int(row[int(y)*H, int(x)*H])-int(y)*H) > 1 or not free(x, y, 34):
                continue
            busy.append((x, y, 60))
            name = ('boat0', 'boat1', 'boat2', 'boat3')[rr.randrange(4)]
            stand(sprite('props', name, 40, 34), x, y+12, True)
            k += 1
            if k > 11:
                break
    dest = ROOT/'public/img'/m.cfg.CODE
    for i in m.cfg.SPOTS:
        key = m.key(i)
        a = press.mini(m.turn(things(m.model(baked, i)), i), 158*TALL.get(key, 1), 140*TALL.get(key, 1), 2)
        press.put(a, dest/f'r/{key}.webp')
        a = pre(press.half(a))
        w, h = round(a.shape[1]/S), round(a.shape[0]/S)
        x, y = regs[str(i)]['c']
        regs[str(i)].update(img=f'img/{m.cfg.CODE}/r/{key}.webp', box=[x-w//2, y+50-h, w, h], lift=12)
        art.append((regs[str(i)]['box'], a, y+50, False, True))
    for i, f in zip(m.cfg.CORNERS, (0, 9, 17, 26)):
        if (m.city, i) in PLAIN:
            continue
        a = pre(press.mini(m.turn(things(m.model(baked, i, f)), i), 140, 122))
        w, h = round(a.shape[1]/S), round(a.shape[0]/S)
        x, y = regs[str(i)]['c']
        art.append(([x-w//2, y+44-h, w, h], a, y+44, False, False))
    over = peak[..., 0].copy()                       # 뒷벽을 가리는 산과 집. 솟은 명소는 게임이 따로 그린다
    for (x, y, w, h), a, _, soft, raised in sorted(art, key=lambda d: d[2]):
        P = 8 if soft else 24
        g = cv2.copyMakeBorder(a, P, P, P, P, cv2.BORDER_CONSTANT)
        X, Y = x*S-P, y*S-P
        if X < 0 or Y < 0 or X+g.shape[1] > Zc or Y+g.shape[0] > Zc:
            continue
        if soft and min(clip[Y+v_, X+u_, 0] for u_ in (0, g.shape[1]-1) for v_ in (0, g.shape[0]-1)) < .5:
            continue
        v = out[Y:Y+g.shape[0], X:X+g.shape[1]]
        if not soft:
            halo = np.clip(cv2.GaussianBlur(g[..., 3], (0, 0), 5)*1.5, 0, 1)[..., None]*(.85 if h > 50 else .5)
            v[:] = v*(1-halo)+np.array([1, .98, .88, 1], np.float32)*halo
        sh = np.roll(cv2.GaussianBlur(g[..., 3], (0, 0), 2 if soft else 3), (3 if soft else 5, 3 if soft else 4), (0, 1))[..., None]*(.38 if soft else .5)
        v[:] = v*(1-sh)+np.array([.20, .14, .08, 1], np.float32)*sh
        v[:] = v*(1-g[..., 3:4])+g
        if not raised:
            o = over[Y:Y+g.shape[0], X:X+g.shape[1]]
            o[:] = np.maximum(o, g[..., 3])
    print(m.city, '나무', n, '집', spread, flush=True)
    return out, over


def save(a, p, q=84):
    from PIL import Image
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    o = np.dstack([np.clip(a[..., :3]/np.maximum(a[..., 3:4], 1e-4), 0, 1), np.clip(a[..., 3], 0, 1)])
    o[a[..., 3] < .004] = 0
    Image.fromarray((o*255+.5).astype(np.uint8)).save(p, quality=q, method=4)


def main(city, baked, geo=None):
    m = NMap(city)
    G = raise_(m)
    area, town, loc, out = place(m)
    regs = {str(k): v for k, v in out.items()}
    for i, n in m.D.get('district', {}).items():                 # 구 이름을 함께 적어 검사에서 판과 맞대 본다
        regs[i]['district'] = n
    for i in loc:                                                # 앞줄 건물에 걸리는 이름은 그림 위에 쓴다
        if loc[i][1] > 1432:
            regs[str(i)]['up'] = 1
    ks = list(loc)
    near = sorted((round(float(np.hypot(*(loc[a]-loc[b])))), a, b) for n, a in enumerate(ks) for b in ks[:n])[:3]
    big, over = draw(m, G, Path(baked), area, loc, regs)
    a = cv2.resize(big, (2048, 2048), interpolation=cv2.INTER_AREA)
    a[..., :3] = np.clip(a[..., :3]+.55*(a[..., :3]-cv2.GaussianBlur(a[..., :3], (0, 0), 1.0)), 0, a[..., 3:4])     # 판에 줄여 앉힐 때 무뎌지는 만큼 미리 또렷하게
    data = dict(regions=regs, outline=paths(town), fine=1)
    code = m.cfg.CODE
    p = ROOT/'src/living'/code/'map.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n')
    dest = ROOT/'public/img'/code
    save(a, dest/'base.webp', 76)
    save(cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_AREA), dest/'base-s.webp', 82)
    for r in range(4):                                           # 계절과 빈 땅의 색은 게임이 입힌다 (box-map.js의 TONES)
        for c in range(4):
            x, y = max(0, c*512-2), max(0, r*512-2)
            save(a[y:(r+1)*512+2, x:(c+1)*512+2], dest/f'tiles/base-{r}{c}.webp', 82)
    # 다가가서 볼 때 쓰는 두 배 그림. 상자 안에 보이는 만큼만 담는다
    quad = np.array([[637, 319.4], [1724.8, 527.6], [1520.6, 1642.2], [346.4, 1387.6]])
    mid = quad.mean(0)
    k = np.zeros((4096, 4096), np.uint8)
    cv2.fillPoly(k, [np.round((mid+(quad-mid)*1.012)*2).astype(np.int32)], 1)
    for r in range(4):
        for c in range(4):
            q = k[r*1024:(r+1)*1024, c*1024:(c+1)*1024]
            if q.any():
                x, y = max(0, c*1024-2), max(0, r*1024-2)
                t = big[y:(r+1)*1024+2, x:(c+1)*1024+2]*k[y:(r+1)*1024+2, x:(c+1)*1024+2, None]
                save(t, dest/f'map/{r}{c}.webp', 78)
    # 상자 뒷벽 앞으로 솟는 산과 집: 바닥 윗변보다 위에 있는 것만
    e = quad[1]-quad[0]
    yy = np.arange(4096)[:, None]/2
    line = quad[0][1]+(np.arange(4096)[None]/2-quad[0][0])*e[1]/e[0]
    up = over*np.clip(line+1-yy, 0, 1)*((yy > line-150) & (np.arange(4096)[None]/2 > quad[0][0]-20) & (np.arange(4096)[None]/2 < quad[1][0]+6))
    x0, y0, x1, y1 = 600, 160, 1740, 540
    t = (big[..., :3]*up[..., None])[y0*2:y1*2, x0*2:x1*2]
    save(np.dstack([t, up[y0*2:y1*2, x0*2:x1*2]]), dest/'ridge.webp', 82)
    print(city, '가까운 짝', near, '등고선', m.gap, [round(v) for v in m.cuts[:m.top]], flush=True)
    return m


if __name__ == '__main__':
    main(*sys.argv[1:4])
