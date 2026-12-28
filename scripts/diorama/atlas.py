"""python atlas.py <도시> dem|geo|relief|board <작업 폴더> [더 필요한 값]

  dem     늘이고 줄인 범위를 덮는 표고를 받는다
  geo     구역과 명소 자리를 계산해 src/living/<머리글>/map.json에 쓴다
  relief  표고를 따라 찰흙 지도를 빚어 찍는다 (atlas_relief.py)
  board   단청 테두리 안에 지도와 명소 그림을 놓고 게임이 읽는 조각과 계절판을 만든다

가운데 그림 지도를 만든다. 작업 폴더에는 다음이 있어야 한다.
  dong.geojson   행정동 경계(통계청 SGIS, vuski/admdongkor 가공)
  dem.npz        표고(AWS Terrain Tiles). `atlas.py <도시> dem <작업 폴더>`로 받는다
도시마다 다른 값(늘이고 줄일 곳, 권역, 명소 자리, 물길과 바닷가)은 maps/<도시>.py에 적는다.
"""
import sys, json, math, importlib
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SPOT_IDS = (5, 7, 10, 12, 13, 14, 19, 22, 25, 28, 32, 35)


def onto(x, y):
    """기울지 않은 네모 지도 → 판 좌표. pt-board.mjs의 transform과 같다"""
    return round(x-.2*(y-1000)), round(y+.2*(x-1024))


class Map:
    def __init__(self, city, work):
        self.city, self.work = city, Path(work)
        self.cfg = importlib.import_module('maps.'+city)
        self.models = json.loads((ROOT/f'src/packs/{city}/models.json').read_text())
        if not hasattr(self.cfg, 'XS'):
            self.spread()

    def spread(self):
        """칸이 몰린 곳은 넓히고 빈 곳은 줄이는 가로·세로 눈금을 정한다. 한 줄 안에서는 앞뒤 순서가 바뀌지 않는다."""
        import shapely as s
        c = self.cfg
        clip = s.box(*c.CLIP) if hasattr(c, 'CLIP') else None     # 멀리 떨어진 섬은 그림 지도에 담지 않는다
        cut = lambda g: g.buffer(0).intersection(clip) if clip else g
        raw = {f['properties']['adm_nm'].split()[-1]: cut(s.geometry.shape(f['geometry'])) for f in json.load(open(self.work/'dong.geojson'))['features'] if f['properties']['sgg'] in c.SGG}
        pts = [*c.SPOTS.values(), *c.CORNERS.values()]
        for g in c.GROUPS.values():
            for n in g.split():
                if ':' in n:
                    pts += [tuple(np.mean(c.SEEDS[n.split(':')[1]], 0))]
            q = s.union_all([raw[n] for n in g.split() if ':' not in n] or [s.Point(pts[-1])]).representative_point()
            pts.append((q.x, q.y))
        x0, y0, x1, y1 = s.union_all(list(raw.values())).bounds
        k = getattr(c, 'PULL', 2.2)
        box = getattr(c, 'BOX', (488, 1566, 432, 1508))

        def scale(v, a, b, lo, hi, w=.045):
            t = np.linspace(a, b, 400)
            d = 1+k*sum(np.exp(-((t-p)/((b-a)*w))**2) for p in v)/len(v)/w/1.77
            f = np.cumsum(d)
            f = (f-f[0])/(f[-1]-f[0])
            i = np.linspace(0, 399, 25).astype(int)
            return t[i].tolist(), (lo+(hi-lo)*f[i]).tolist()
        c.LON, c.XS = scale([p[0] for p in pts], x0, x1, box[0], box[1])
        c.LAT, y = scale([p[1] for p in pts], y0, y1, 0, box[3]-box[2])
        c.YS = [box[3]-v for v in y]

    def project(self, lon, lat, z=None):
        c = self.cfg
        def ext(v, a, b):                                        # 눈금 밖은 끝의 기울기로 잇는다
            v = np.asarray(v, float)
            r = np.interp(v, a, b)
            r = np.where(v < a[0], b[0]+(v-a[0])*(b[1]-b[0])/(a[1]-a[0]), r)
            return np.where(v > a[-1], b[-1]+(v-a[-1])*(b[-1]-b[-2])/(a[-1]-a[-2]), r)
        return ext(lon, c.LON, c.XS), ext(lat, c.LAT, c.YS)

    def build(self):
        import shapely as s
        c = self.cfg
        raw = {}
        clip = (lambda g: g.buffer(0).intersection(s.box(*c.CLIP))) if hasattr(c, 'CLIP') else (lambda g: g)
        for f in json.load(open(self.work/'dong.geojson'))['features']:
            if f['properties']['sgg'] in c.SGG:
                g = s.transform(clip(s.geometry.shape(f['geometry'])).segmentize(.002), self.project, interleaved=False).buffer(0)
                name = f['properties']['adm_nm'].split()[-1]
                raw[name] = raw[name].union(g) if name in raw else g
        names = [n for g in c.GROUPS.values() for n in g.split()]
        assert {n.split(':')[0] for n in names} == set(raw), set(raw) ^ {n.split(':')[0] for n in names}
        cells = {}
        for ward in {n.split(':')[0] for n in names if ':' in n}:
            seeds = [(n.split(':')[1], self.project(*p)) for n in names if n.startswith(ward+':') for p in c.SEEDS[n.split(':')[1]]]
            vor = s.voronoi_polygons(s.MultiPoint([p for _, p in seeds]), extend_to=raw[ward].buffer(200))
            for poly in vor.geoms:
                key = next(k for k, p in seeds if poly.covers(s.Point(p)))
                part = poly.intersection(raw[ward])
                cells[f'{ward}:{key}'] = cells.get(f'{ward}:{key}', part).union(part)
        area = [s.union_all([cells.get(n) or raw[n] for n in g.split()]) for g in c.GROUPS.values()]
        area = s.coverage_simplify([a.buffer(1.5).buffer(-1.5) for a in area], 3.0)
        city = s.union_all([a.buffer(3) for a in area]).buffer(-3).simplify(1.4).buffer(0)
        city = s.MultiPolygon([s.Polygon(p.exterior) for p in s.get_parts(city) if p.area > 260])
        return dict(zip(c.GROUPS, area)), city

    def solve(self, area, city):
        import shapely as s
        from shapely.ops import nearest_points
        c = self.cfg
        loc = {i: np.array(self.project(*p), float) for i, p in {**c.SPOTS, **c.CORNERS}.items()}
        for i, a in area.items():
            big = max(s.get_parts(a), key=lambda p: p.area)
            q = s.maximum_inscribed_circle(big, 2).interpolate(0)
            loc[i] = np.array([q.x, q.y])
        for i, p in getattr(c, 'NUDGE', {}).items():
            loc[i] = np.array(p, float)
        limit = {i: a.buffer(-10) for i, a in area.items()}
        limit.update({i: city.buffer(-20) for i in (*c.SPOTS, *c.CORNERS) if i not in c.SEA})
        home = {i: p.copy() for i, p in loc.items()}
        keys = list(loc)
        for step in range(1200):
            for n, i in enumerate(keys):
                for j in keys[:n]:
                    d = loc[i]-loc[j]
                    dist = math.hypot(*d) or 1
                    gap = 84 if i in area and j in area else 95
                    if dist < gap:
                        push = d*.5*(gap/dist-1)
                        loc[i], loc[j] = loc[i]+push, loc[j]-push
            for i in keys:
                if step < 800:
                    loc[i] = loc[i]+(home[i]-loc[i])*(.02 if i in area else .05)
                if i in limit and not limit[i].covers(s.Point(*loc[i])):
                    loc[i] = np.array(nearest_points(limit[i], s.Point(*loc[i]))[0].coords[0])
        return loc

    def regions(self):
        import shapely as s
        area, city = self.build()
        loc = self.solve(area, city)
        out, marks = {}, []
        for i in (*self.cfg.SPOTS, *self.cfg.CORNERS):
            x, y = loc[i]
            r = 46 if i in self.cfg.SPOTS else 42
            shape = s.affinity.scale(s.Point(x, y-3).buffer(r, quad_segs=8), 1, .93)
            marks.append(shape)
            out[i] = dict(c=onto(x, y), zone=paths(shape), r=r+4)
        for i, a in area.items():
            out[i] = dict(c=onto(*loc[i]), r=42, zone=paths(a.difference(s.union_all(marks))))
        for i in getattr(self.cfg, 'UP', ()):                  # 판 아래 끝에 걸리는 이름은 그림 위에 쓴다
            out[i]['up'] = 1
        return area, city, loc, out


def dem(m, z=12):
    """AWS Terrain Tiles(terrarium)를 이어 붙여 dem.npz로 둔다."""
    import cv2, urllib.request
    c, n = m.cfg, 2**z
    t = lambda lon, lat: ((lon+180)/360*n, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
    (x0, y0), (x1, y1) = [tuple(map(int, t(*p))) for p in ((min(c.LON)-.08, max(c.LAT)+.08), (max(c.LON)+.10, min(c.LAT)-.06))]
    h = np.zeros(((y1-y0+1)*256, (x1-x0+1)*256), np.float32)
    for x in range(x0, x1+1):
        for y in range(y0, y1+1):
            b = urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', timeout=60).read()
            a = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
            h[(y-y0)*256:(y-y0+1)*256, (x-x0)*256:(x-x0+1)*256] = a[..., 2]*256+a[..., 1]+a[..., 0]/256-32768
    np.savez_compressed(m.work/'dem.npz', h=h, z=z, x0=x0, y0=y0)
    print(h.shape, h.min(), h.max())


def paths(geom):
    import shapely as s
    out = ''
    for poly in s.get_parts(geom):
        if poly.area < 30:
            continue
        for ring in [poly.exterior, *poly.interiors]:
            out += 'M'+'L'.join('%d,%d' % onto(x, y) for x, y in ring.coords[:-1])+'Z'
    return out


def geo(m):
    import cv2, shapely as s
    area, city, loc, out = m.regions()
    dest = ROOT/'src/living'/m.cfg.CODE
    dest.mkdir(exist_ok=True)
    (dest/'map.json').write_text(json.dumps(dict(regions=out, outline=paths(city)), ensure_ascii=False, separators=(',', ':'))+'\n')
    im = np.full((1170, 1170, 3), (225, 190, 120), np.uint8)
    P = lambda g: np.array([[x-448, y-393] for x, y in g.coords], np.int32)
    for n, a in enumerate(area.values()):
        for p in s.get_parts(a):
            cv2.fillPoly(im, [P(p.exterior)], [int(150+90*((n*k) % 7)/7) for k in (2, 3, 5)])
    for i, p in {**m.cfg.SPOTS, **m.cfg.CORNERS}.items():
        a = np.array(m.project(*p))-[448, 393]
        cv2.line(im, a.astype(int).tolist(), (loc[i]-[448, 393]).astype(int).tolist(), (255, 255, 255), 2)
    for i, (x, y) in loc.items():
        q = (int(x-448), int(y-393))
        cv2.circle(im, q, 46 if i in m.cfg.SPOTS else 42 if i in m.cfg.CORNERS else 14, (40, 40, 220) if i in m.cfg.SPOTS else (200, 60, 30), 2)
        cv2.putText(im, str(i), (q[0]-14, q[1]+8), 0, .8, (0, 0, 0), 2)
        if i not in area and i not in m.cfg.SEA and not city.contains(s.Point(x, y)):
            print('도시 밖', i)
        if i in area and not area[i].contains(s.Point(x, y)):
            print('권역 밖', i)
    ks = list(loc)
    print('가까운 짝', sorted((round(float(np.hypot(*(loc[a]-loc[b])))), a, b) for n, a in enumerate(ks) for b in ks[:n])[:6])
    cv2.imwrite(str(m.work/'geo.png'), im)


def relief(m):
    sys.path.insert(0, str(Path(__file__).parent))
    import atlas_relief
    atlas_relief.relief(m, *(int(v) for v in sys.argv[4:]))


# ------------------------------------------------------------------ 판
def rings(d):
    return [np.array([[float(v) for v in p.split(',')] for p in r.split('L')]) for r in d.strip('M').rstrip('Z').split('ZM')]


def css(rgb, steps):
    """CSS filter와 같은 계산. 계절 값은 pt-board.mjs와 같다."""
    for kind, v in steps:
        if kind == 'bright':
            rgb = rgb*v
        elif kind == 'contrast':
            rgb = (rgb-.5)*v+.5
        else:
            if kind == 'sat':
                M = [[.213+.787*v, .715-.715*v, .072-.072*v], [.213-.213*v, .715+.285*v, .072-.072*v], [.213-.213*v, .715-.715*v, .072+.928*v]]
            elif kind == 'gray':
                g = 1-v
                M = [[.2126+.7874*g, .7152-.7152*g, .0722-.0722*g], [.2126-.2126*g, .7152+.2848*g, .0722-.0722*g], [.2126-.2126*g, .7152-.7152*g, .0722+.9278*g]]
            elif kind == 'sepia':
                g = 1-v
                M = [[.393+.607*g, .769-.769*g, .189-.189*g], [.349-.349*g, .686+.314*g, .168-.168*g], [.272-.272*g, .534-.534*g, .131+.869*g]]
            else:
                c, s = math.cos(math.radians(v)), math.sin(math.radians(v))
                M = [[.213+c*.787-s*.213, .715-c*.715-s*.715, .072-c*.072+s*.928], [.213-c*.213+s*.143, .715+c*.285+s*.140, .072-c*.072-s*.283], [.213-c*.213-s*.787, .715-c*.715+s*.715, .072+c*.928+s*.072]]
            rgb = rgb @ np.array(M, np.float32).T
        rgb = np.clip(rgb, 0, 1)
    return rgb


SEASONS = {'base': [], 'gray': [('gray', .95), ('contrast', .86), ('bright', 1.20)],
           'base-spring': [('sat', 1.08), ('bright', 1.04)], 'base-summer': [('sat', 1.16), ('contrast', 1.05)],
           'base-autumn': [('sepia', .26), ('sat', 1.22), ('hue', -12)], 'base-winter': [('sat', .55), ('bright', 1.12), ('contrast', .93), ('hue', 6)]}


def draw(m, baked):
    """단청 테두리는 충남편 원화에서 가져온다. 테두리 안 나무판과 지도는 새로 놓는다."""
    import cv2
    from press import read, save, trim
    S, Z = 2, 4096
    A = np.array([[1, -.2, 200], [.2, 1, -204.8], [0, 0, 1.]])
    out = cv2.resize(read(ROOT/'public/img/cn/base.webp'), (Z, Z), interpolation=cv2.INTER_CUBIC)

    def poly(P):
        k = np.zeros((Z, Z), np.uint8)
        P = np.array(P, float) @ A[:2, :2].T+A[:2, 2]
        cv2.fillPoly(k, [np.round(P*S*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return (k/255.).astype(np.float32)[..., None]
    wood = poly([(412, 319), (1730, 307), (1760, 1662), (304, 1643)])
    out = out*(1-wood)+wood*np.array([0xef/255, 0xd4/255, 0xa6/255, 1], np.float32)
    pic = read(max(m.work.glob('relief-*.png'), key=lambda p: int(p.stem.split('-')[1])))
    k = 1170/pic.shape[0]
    M = np.diag([S, S, 1.]) @ A @ np.array([[k, 0, 448], [0, k, 393], [0, 0, 1.]])
    img = cv2.warpAffine(pic, M[:2], (Z, Z), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    clip = poly([(521, 420), (1607, 411), (1625, 1522), (447, 1503)])
    out = out*(1-clip)+img*clip
    p = ROOT/'src/living'/m.cfg.CODE/'map.json'
    data = json.loads(p.read_text())
    regs = data['regions']
    seam = np.zeros((Z, Z), np.uint8)                            # 구역 사이의 옅은 흰 금
    pins = [*m.cfg.SPOTS, *m.cfg.CORNERS]
    for i, r in regs.items():
        if int(i) not in pins:
            for q in rings(r['zone']):
                cv2.polylines(seam, [np.round(q*S*16).astype(np.int32)], True, 255, 3, cv2.LINE_AA, 4)
    for i in pins:
        for q in rings(regs[str(i)]['zone']):
            cv2.fillPoly(seam, [np.round(q*S).astype(np.int32)], 0)
            cv2.polylines(seam, [np.round(q*S).astype(np.int32)], True, 0, 9)
    seam = cv2.GaussianBlur(seam, (0, 0), .8).astype(np.float32)[..., None]/255*.60*clip
    out[..., :3] = out[..., :3]*(1-seam)+np.array([1, .99, .90], np.float32)*seam
    art = []
    dest = ROOT/'public/img'/m.cfg.CODE
    for i, key in zip(m.cfg.SPOTS, m.models.values()):
        a = trim(read(baked/m.city/f'{key}-bare0.npy'), 2)
        q = min(252/a.shape[1], 224/a.shape[0])
        a = cv2.resize(a, (round(a.shape[1]*q), round(a.shape[0]*q)), interpolation=cv2.INTER_AREA)
        save(a, dest/f'r/{key}.webp', 92)
        q = min(108/a.shape[1], 98/a.shape[0])
        w, h = round(a.shape[1]*q), round(a.shape[0]*q)
        x, y = regs[str(i)]['c']
        regs[str(i)].update(img=f'img/{m.cfg.CODE}/r/{key}.webp', box=[x-w//2, y+38-h, w, h], lift=12)
        art.append((regs[str(i)]['box'], a))
    p.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n')
    for i, f in zip(m.cfg.CORNERS, (0, 9, 17, 26)):
        a = trim(read(baked/f'corners/{m.city}_{f}-2-bare0.npy'), 2)
        q = min(96/a.shape[1], 84/a.shape[0])
        w, h = round(a.shape[1]*q), round(a.shape[0]*q)
        x, y = regs[str(i)]['c']
        art.append(([x-w//2, y+32-h, w, h], a))
    for (x, y, w, h), a in sorted(art, key=lambda d: d[0][1]+d[0][3]):
        P = 24
        g = cv2.copyMakeBorder(cv2.resize(a, (w*S, h*S), interpolation=cv2.INTER_AREA), P, P, P, P, cv2.BORDER_CONSTANT)
        v = out[y*S-P:y*S-P+g.shape[0], x*S-P:x*S-P+g.shape[1]]
        halo = np.clip(cv2.GaussianBlur(g[..., 3], (0, 0), 5)*1.5, 0, 1)[..., None]*.85
        v[:] = v*(1-halo)+np.array([1, .98, .88, 1], np.float32)*halo
        sh = np.roll(cv2.GaussianBlur(g[..., 3], (0, 0), 3), (5, 4), (0, 1))[..., None]*.5
        v[:] = v*(1-sh)+np.array([.20, .14, .08, 1], np.float32)*sh
        v[:] = v*(1-g[..., 3:4])+g
    return cv2.resize(out, (2048, 2048), interpolation=cv2.INTER_AREA)


def home(m, out):
    """첫 화면에 쓰는 꾸며 놓은 판."""
    import cv2
    from press import read
    G = json.loads(Path(sys.argv[5]).read_text())[m.city]
    items = []
    IMG = ROOT/'public/img'
    names = dict(zip(m.cfg.SPOTS, m.models.values()))
    for i, f in ((0, 0), (9, 9), (18, 17), (27, 26)):
        x, y, w, h = G['corners'][str(i)][:4]
        items.append((y+100, IMG/f'{m.cfg.CODE}/t/corner-{f}.webp', (x, y, w, h)))
    for i, t in enumerate(G['tiles']):
        if i in (0, 9, 18, 27):
            continue
        x, y = t['c']
        w = 148 if 9 < i < 18 else 157
        key = f'city/{m.city}/{names[i]}-2' if i in names else 'city/chance' if i in (2, 15, 23, 33) else 'city/tax' if i == 30 else f'city/land-{"north-" if 9 < i < 18 else ""}{1+i % 3}'
        items.append((y, IMG/f'{key}.webp', (x-w/2, y-w*.73, w, w*16/13)))
    for _, p, (x, y, w, h) in sorted(items, key=lambda q: q[0]):
        a = cv2.resize(read(p), (round(w), round(h)), interpolation=cv2.INTER_AREA)
        x, y = round(x), round(y)
        v = out[y:y+a.shape[0], x:x+a.shape[1]]
        v[:] = v*(1-a[..., 3:4])+a
    return out


def tileset(a, path, q=88):
    from press import save
    for r in range(4):
        for c in range(4):
            x, y = max(0, c*512-2), max(0, r*512-2)
            save(a[y:(r+1)*512+2, x:(c+1)*512+2], f'{path}-{r}{c}.webp', q)


def board(m):
    import cv2
    from press import save
    dest = ROOT/'public/img'/m.cfg.CODE
    a = draw(m, Path(sys.argv[4]))
    save(a, dest/'base.webp', 88)
    save(cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_AREA), dest/'base-s.webp', 86)
    for name, steps in SEASONS.items():
        al = a[..., 3:4]
        tileset(np.concatenate([css(a[..., :3]/np.maximum(al, 1e-4), steps)*al, al], -1).astype(np.float32) if steps else a, dest/'tiles'/name)
    if len(sys.argv) > 5:
        save(home(m, a.copy()), dest/'home.webp', 88)


if __name__ == '__main__':
    globals()[sys.argv[2]](Map(sys.argv[1], sys.argv[3]))
