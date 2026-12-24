"""명소에 쓰는 공들인 부품: 잎이 하나하나 살아 있는 나무, 사람, 기와지붕과 공포, 벽돌·돌·널, 바다.

공구함(kit.py)의 좌표를 그대로 쓴다. 많은 조각은 한 덩어리 그물로 모아 렌더를 가볍게 한다.
"""
from kit import *
import kit, os

pi = math.pi
SAND = dict(rough=.95, vary=.14, scale=7, bump=.5, bscale=60)
GRASS = dict(rough=.95, vary=.28, scale=3, bump=.6, bscale=40)
STONE = dict(rough=.9, vary=.2, scale=3, bump=.5, bscale=14)


# ------------------------------------------------------------------ 한 덩어리로 모으는 그물
def mesh(verts, faces, m, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new('g')
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    return link(me, m, loc, rot, smooth)


class Bits:
    """with Bits() as b: b.box(...), b.cyl(...) 처럼 쌓으면 재질마다 한 덩어리가 된다. group() 안에서도 쓸 수 있다."""

    def __init__(self, bevel=.014):
        self.d = {}
        self.bev = bevel

    def __enter__(self):
        return self

    def put(self, m, vs, fs):
        v, f = self.d.setdefault(m, ([], []))
        n = len(v)
        v.extend(vs)
        f.extend(tuple(i+n for i in q) for q in fs)

    def box(self, x, y, z, w, d, h, m, rz=0.0, rx=0.0, ry=0.0, taper=1.0):
        """바닥 한가운데가 (x,y,z). taper는 윗면의 크기 비율."""
        R = Matrix.Translation((x, y, z))
        if rz or rx or ry:
            R = R @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y')
        vs = [R @ Vector((sx*w/2*k, sy*d/2*k, zz)) for zz, k in ((0, 1), (h, taper)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.put(m, vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def cyl(self, a, b, r, m, r2=None, n=8):
        """점 a에서 b까지의 둥근 막대."""
        a, b = Vector(a), Vector(b)
        q = (b-a).to_track_quat('Z', 'Y')
        r2 = r if r2 is None else r2
        vs = [p+q @ Vector((rr*math.cos(2*pi*i/n), rr*math.sin(2*pi*i/n), 0)) for p, rr in ((a, r), (b, r2)) for i in range(n)]
        self.put(m, vs, [(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]+[tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))])

    def quad(self, pts, m):
        self.put(m, [Vector(p) for p in pts], [tuple(range(len(pts)))])

    def __exit__(self, *a):
        for m, (v, f) in self.d.items():
            ob = mesh(v, f, m)
            if self.bev:
                bevel(ob, self.bev, 1)


# ------------------------------------------------------------------ 재질
def wall_uv(nt):
    """곧은 벽에 가로로 눕는 무늬의 자리: 앞벽은 (x,z), 옆벽은 (y,z)."""
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(coords(nt), sp.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath')
    nt.links.new(sp.outputs[0], ad.inputs[0])
    nt.links.new(sp.outputs[1], ad.inputs[1])
    cb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(ad.outputs[0], cb.inputs[0])
    nt.links.new(sp.outputs[2], cb.inputs[1])
    return cb.outputs[0], sp


def brick(c1='#b2553b', c2='#8f3f2b', mortar='#d8c4ae', w=.34, h=.115, gap=.016, flat=False, bump=.5, rough=.85, off=.5, dirt=.6):
    """쌓은 벽돌·돌. flat이면 바닥에 깐다."""
    key = ('brick', c1, c2, mortar, w, h, gap, flat, off)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat('brick', rough, .25)
    uv, _ = wall_uv(nt)
    if flat:
        uv = coords(nt)
    t = nt.nodes.new('ShaderNodeTexBrick')
    t.offset = off
    t.inputs['Scale'].default_value = 1
    t.inputs['Brick Width'].default_value = w
    t.inputs['Row Height'].default_value = h
    t.inputs['Mortar Size'].default_value = gap
    t.inputs['Mortar Smooth'].default_value = .25
    t.inputs['Bias'].default_value = 0
    t.inputs['Color1'].default_value = hexc(c1)
    t.inputs['Color2'].default_value = hexc(c2)
    t.inputs['Mortar'].default_value = hexc(mortar)
    nt.links.new(uv, t.inputs['Vector'])
    n = noise_node(nt, coords(nt), 1.7, 6)
    col = mixc(nt, 1.0, t.outputs['Color'], ramp(nt, n, (.3, (.72, .70, .68)), (.7, (1.12, 1.1, 1.06))), 'MULTIPLY')
    nt.links.new(aged(nt, col, .22, dirt), b.inputs['Base Color'])
    inv = nt.nodes.new('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1
    nt.links.new(t.outputs['Fac'], inv.inputs[1])
    bumped(nt, b, inv.outputs[0], bump, .03)
    MATS[key] = m
    return m


def plaster(c='#f3e7cd', stain='#8d7f6a', amt=.35, rough=.85):
    """비 자국이 흘러내린 칠벽."""
    key = ('plaster', c, stain, amt)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat('plaster', rough, .25)
    uv, _ = wall_uv(nt)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (5.5, .8, 1)
    nt.links.new(uv, mp.inputs['Vector'])
    s = ramp(nt, noise_node(nt, mp.outputs[0], 1.3, 6), (.46, (0, 0, 0)), (.72, (amt, amt, amt)))
    base = tuple(min(k, .8) for k in hexc(c)[:3])
    col = mixc(nt, s, (*base, 1), stain)
    col = mixc(nt, 1.0, col, ramp(nt, noise_node(nt, coords(nt), 2.4, 4), (.3, (.9, .9, .9)), (.7, (1.06, 1.06, 1.06))), 'MULTIPLY')
    nt.links.new(aged(nt, col, .3, .6), b.inputs['Base Color'])
    bumped(nt, b, noise_node(nt, coords(nt), 26, 3), .18, .03)
    MATS[key] = m
    return m


def planks(c='#a9713f', dark='#6c4324', w=.16, run='x', rough=.75):
    """널. run은 널이 뻗는 쪽(x, y, z)."""
    key = ('planks', c, dark, w, run)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat('planks', rough, .3)
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(coords(nt), sp.inputs[0])
    cross = {'x': 1, 'y': 0, 'z': 0}[run]
    d = nt.nodes.new('ShaderNodeMath')
    d.operation = 'DIVIDE'
    d.inputs[1].default_value = w
    if run == 'z':
        ad = nt.nodes.new('ShaderNodeMath')
        nt.links.new(sp.outputs[0], ad.inputs[0])
        nt.links.new(sp.outputs[1], ad.inputs[1])
        nt.links.new(ad.outputs[0], d.inputs[0])
    else:
        nt.links.new(sp.outputs[cross], d.inputs[0])
    fl = nt.nodes.new('ShaderNodeMath')
    fl.operation = 'FLOOR'
    nt.links.new(d.outputs[0], fl.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath')
    fr.operation = 'FRACT'
    nt.links.new(d.outputs[0], fr.inputs[0])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '1D'
    nt.links.new(fl.outputs[0], wn.inputs['W'])
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = {'x': (1.2, 14, 14), 'y': (14, 1.2, 14), 'z': (14, 14, 1.2)}[run]
    nt.links.new(coords(nt), mp.inputs['Vector'])
    col = ramp(nt, wn.outputs['Value'], (0, tuple(k*.74 for k in hexc(c)[:3])), (1, tuple(min(1, k*1.18) for k in hexc(c)[:3])))
    col = mixc(nt, ramp(nt, noise_node(nt, mp.outputs[0], 1.5, 5), (.5, (0, 0, 0)), (.75, (.5, .5, .5))), col, dark)
    gap = ramp(nt, fr.outputs[0], (0, (.25, .22, .2)), (.1, (1, 1, 1)))
    col = mixc(nt, 1.0, col, gap, 'MULTIPLY')
    nt.links.new(aged(nt, col, .3, .55), b.inputs['Base Color'])
    MATS[key] = m
    return m


def glass(top='#a9d4e6', low='#2d6886', rough=.08, z0=0.0, z1=3.0, glow=0.0):
    """하늘이 비친 유리: 위로 갈수록 밝고, 판마다 조금씩 다르게 비친다."""
    key = ('glass', top, low, z0, z1, glow)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat('glass', rough, .6, .5)
    _, sp = wall_uv(nt)
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = z0
    mr.inputs['From Max'].default_value = z1
    nt.links.new(sp.outputs[2], mr.inputs['Value'])
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    ad = nt.nodes.new('ShaderNodeMath')
    ad.operation = 'MULTIPLY_ADD'
    ad.inputs[1].default_value = .42
    nt.links.new(geo.outputs['Random Per Island'], ad.inputs[0])
    sb = nt.nodes.new('ShaderNodeMath')
    sb.operation = 'SUBTRACT'
    sb.inputs[1].default_value = .21
    nt.links.new(mr.outputs[0], sb.inputs[0])
    nt.links.new(sb.outputs[0], ad.inputs[2])
    col = ramp(nt, ad.outputs[0], (0, low), (.55, tuple((p+q)/2 for p, q in zip(hexc(low)[:3], hexc(top)[:3]))), (1, top))
    nt.links.new(col, b.inputs['Base Color'])
    if glow:
        nt.links.new(col, b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = glow
    MATS[key] = m
    return m


def isles(cols, rough=.6, spec=.3, trans=.0, name='leaf'):
    """그물 속 조각마다 색이 다른 재질(잎, 풀, 꽃)."""
    key = ('isles', tuple(cols), rough, spec, trans)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat(name, rough, spec)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    n = len(cols)
    col = ramp(nt, geo.outputs['Random Per Island'], *[(i/max(1, n-1), c) for i, c in enumerate(cols)])
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.samples = 5
    ao.inputs['Distance'].default_value = .5
    k = ramp(nt, ao.outputs['AO'], (.08, (.46, .48, .47)), (.72, (1.1, 1.1, 1.06)))
    col = mixc(nt, 1.0, col, k, 'MULTIPLY')
    nt.links.new(col, b.inputs['Base Color'])
    if trans:
        nt.links.new(col, b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = trans
    MATS[key] = m
    return m


def sea(deep='#0a4f86', mid='#1789ae', shallow='#5fd0cc', scale=1.0, foam=1.0, bump=.5, reach=1.5, name='sea', crest=.55):
    """물속 바닥과 물가를 알아보는 바다. 바위·배·벼랑 둘레가 저절로 옅어지고 흰 포말이 감긴다."""
    key = ('sea2', deep, mid, shallow, scale, foam, bump, reach, crest)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat(name, .12, .5)
    L = nt.links.new
    P = coords(nt)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.55*scale, 1.25*scale, scale)
    mp.inputs['Rotation'].default_value = (0, 0, .18)
    L(P, mp.inputs['Vector'])
    big = noise_node(nt, mp.outputs[0], .7, 4, .4)
    wav = noise_node(nt, mp.outputs[0], 2.6, 6, .9)
    base = ramp(nt, big, (.3, deep), (.72, mid))

    def near(dist, lo, hi):
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
        ao.samples = 10
        ao.inputs['Distance'].default_value = dist
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = hi
        mr.inputs['From Max'].default_value = lo
        L(ao.outputs['AO'], mr.inputs['Value'])
        return mr.outputs[0]
    col = mixc(nt, near(reach, .55, .99), base, shallow)
    # 물마루: 굵은 물결의 앞쪽만 밝게
    ridge = ramp(nt, wav, (.57, (0, 0, 0)), (.64, (crest*.55,)*3), (.69, (crest,)*3))
    col = mixc(nt, ridge, col, '#c9f3ee')
    if foam:
        n = noise_node(nt, P, 5.5, 5, .6)
        ad = nt.nodes.new('ShaderNodeMath')
        ad.operation = 'MULTIPLY_ADD'
        ad.inputs[1].default_value = 1.15*foam
        L(near(.42, .52, .97), ad.inputs[0])
        sb = nt.nodes.new('ShaderNodeMath')
        sb.operation = 'SUBTRACT'
        sb.inputs[1].default_value = .62
        L(n, sb.inputs[0])
        L(sb.outputs[0], ad.inputs[2])
        f = ramp(nt, ad.outputs[0], (.22, (0, 0, 0)), (.42, (1, 1, 1)))
        col = mixc(nt, f, col, '#f6fffd')
    L(col, b.inputs['Base Color'])
    bumped(nt, b, wav, bump, .3)
    MATS[key] = m
    return m


# ------------------------------------------------------------------ 잎과 풀
LEAF = {
    'broad': ('#2f6b2f', '#3f8237', '#5a9b41', '#78b04c'),
    'dark': ('#2f6e3c', '#438545', '#5c9c4c', '#7bb258'),
    'pine': ('#3a7a45', '#569650', '#79b159', '#a3cc6c'),
    'light': ('#5d9a3c', '#7bb047', '#97c257', '#b5d26d'),
    'cherry': ('#fbb9cd', '#ffd0de', '#ffe8ef', '#f7a5c0'),
    'maple': ('#b93325', '#d24a2a', '#e06a34', '#c23a2a'),
}


def leaves(blobs, cols='broad', size=.13, per=170, seed=1, flowers=None, fsize=None, core=True):
    """blobs: (x,y,z,rx,ry,rz) 타원 덩어리들의 겉을 잎으로 덮는다. per는 반지름 1일 때 넓이 1당 잎 수."""
    rr = random.Random(seed)
    m = isles(LEAF.get(cols, cols), .62, .25)
    vs, fs, v2, f2 = [], [], [], []
    for bx, by, bz, rx, ry, rz in blobs:
        area = 4*pi*((rx*ry)**1.6/3+(rx*rz)**1.6/3+(ry*rz)**1.6/3)**(1/1.6)
        for _ in range(max(12, int(area*per*(.13/size)**2*.62))):
            u, t = rr.uniform(-.55, 1), rr.uniform(0, 2*pi)
            s = math.sqrt(1-u*u)
            nrm = Vector((s*math.cos(t), s*math.sin(t), u))
            k = rr.uniform(.86, 1.08)
            p = Vector((bx+rx*k*nrm.x, by+ry*k*nrm.y, bz+rz*k*nrm.z))
            nrm = (nrm+Vector((rr.gauss(0, .38), rr.gauss(0, .38), rr.gauss(.15, .38)))).normalized()
            ax = nrm.cross(Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1)))).normalized()
            ay = nrm.cross(ax)
            q = size*rr.uniform(.7, 1.25)
            fl = flowers and rr.random() < .22
            V, F = (v2, f2) if fl else (vs, fs)
            if fl:
                q *= .8 if fsize is None else fsize/size
            n = len(V)
            V.extend((p-ax*q*.62, p-ay*q*.36+nrm*q*.12, p+ax*q*.62, p+ay*q*.36+nrm*q*.12))
            F.append((n, n+1, n+2, n+3))
        if core:
            ball(bx, by, bz, 1, mat(LEAF.get(cols, cols)[0], .9, vary=.2, edge=0), rx*.86, ry*.86, rz*.86, sub=3, rough=.12, seed=seed)
    mesh(vs, fs, m)
    if v2:
        mesh(v2, f2, isles(flowers if isinstance(flowers, (tuple, list)) else (flowers, flowers), .6, .2))


def shrub(x, y, z, r, seed=1, cols='broad', flowers=None, size=.1):
    rr = random.Random(seed)
    leaves([(x, y, z+r*.45, r, r, r*.72)]+[(x+rr.uniform(-.5, .5)*r, y+rr.uniform(-.5, .5)*r, z+r*rr.uniform(.4, .75), r*.6, r*.6, r*.5) for _ in range(3)], cols, size, 190, seed, flowers)


def leafy(x, y, z, h, seed=1, cols='broad', flowers=None, spread=1.0, size=.14):
    """잎넓은나무: 갈라진 가지 위에 잎 덩어리 여럿."""
    rr = random.Random(seed)
    bark = mat('#7a5a3e', .95, vary=.35, scale=6, bump=.9, bscale=16)
    top = (x+rr.uniform(-.06, .06)*h, y, z+h*.42)
    tube([(x, y, z-.05), (x+.02*h, y, z+h*.2), top], h*.05, bark)
    for k in range(5):
        a = k*1.257+rr.random()
        beam((x, y, z), (x+h*.07*math.cos(a), y+h*.07*math.sin(a), z-.02), h*.02, bark, r2=h*.01)
    bl = [(top[0], top[1], z+h*.8, h*.24*spread, h*.24*spread, h*.2)]
    for k in range(6):
        a = k*1.047+rr.uniform(-.25, .25)
        d = h*.23*spread*rr.uniform(.85, 1.15)
        r = h*rr.uniform(.15, .2)*spread
        zz = z+h*rr.uniform(.55, .72)
        bl.append((top[0]+d*math.cos(a), top[1]+d*math.sin(a)*.95, zz, r, r, r*.82))
        beam(top, (top[0]+d*.8*math.cos(a), top[1]+d*.8*math.sin(a), zz-.02*h), h*.024, bark, r2=h*.012)
    leaves(bl, cols, size, 150, seed, flowers)


def needles(pads, cols='pine', size=.17, per=95, seed=1):
    """솔잎 다발. pads: (x,y,z,rx,ry,rz)"""
    rr = random.Random(seed)
    vs, fs = [], []
    for bx, by, bz, rx, ry, rz in pads:
        for _ in range(int(per*(rx*ry*3.4+.25*rz))+10):
            a, d = rr.uniform(0, 2*pi), math.sqrt(rr.random())
            u = math.sqrt(max(0, 1-d*d))
            p = Vector((bx+rx*d*math.cos(a), by+ry*d*math.sin(a), bz+rz*u*rr.uniform(.45, 1.05)))
            out = Vector((d*math.cos(a)*.95, d*math.sin(a)*.95, .55+.5*u))
            for _ in range(6):
                v = (out+Vector((rr.gauss(0, .5), rr.gauss(0, .5), rr.gauss(0, .3)))).normalized()*size*rr.uniform(.75, 1.2)
                s = v.cross(Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1)))).normalized()*size*.15
                n = len(vs)
                vs.extend((p-s, p+s, p+v))
                fs.append((n, n+1, n+2))
        ball(bx, by, bz+rz*.12, 1, mat(LEAF[cols][1], .9, vary=.25, edge=0, dirt=.35), rx*.86, ry*.86, rz*.62, sub=3, rough=.2, seed=seed)
    mesh(vs, fs, isles(LEAF[cols], .6, .25))


def haesong(x, y, z, h, seed=1, lean=.2, pads=6, cols='pine'):
    """바닷바람에 굽은 소나무: 붉은 줄기, 층층이 퍼진 솔잎."""
    rr = random.Random(seed)
    bark = mat('#8e5b3f', .95, vary=.45, scale=5, bump=1, bscale=14)
    s = 1 if seed % 2 else -1
    pts = [(x, y, z-.05), (x+s*lean*h*.45, y+.02*h, z+h*.26), (x+s*lean*h*.15, y+.03*h, z+h*.5), (x+s*lean*h*.75, y+.04*h, z+h*.74), (x+s*lean*h*.95, y+.05*h, z+h*.93)]
    tube(pts, h*.042, bark)
    P = []
    for k in range(pads):
        t = k/(pads-1)
        zz = z+h*(.42+.5*t)
        a = k*2.4+rr.uniform(-.4, .4)
        d = h*(.3-.24*t)*rr.uniform(.85, 1.15)
        i = min(3, int((.4+.55*t)*4))
        q = Vector(pts[i]).lerp(Vector(pts[i+1]), .4)
        px, py = q.x+d*math.cos(a), q.y+d*math.sin(a)*.8
        r = h*(.23-.07*t)*rr.uniform(.9, 1.1)
        beam((q.x, q.y, zz-.07*h), (px, py, zz-.01*h), h*.022, bark, r2=h*.01)
        P.append((px, py, zz, r, r*.86, r*.34))
    needles(P, cols, min(.2, .05+h*.032), 150, seed)


def clipped(x, y, z, h, seed=1, cols='dark'):
    """구름 모양으로 다듬은 정원수."""
    rr = random.Random(seed)
    bark = mat('#7a5a3e', .95, vary=.35, scale=6, bump=.9, bscale=16)
    s = 1 if seed % 2 else -1
    pts = [(x, y, z), (x+s*.13*h, y, z+h*.3), (x-s*.06*h, y, z+h*.6), (x+s*.03*h, y, z+h*.86)]
    tube(pts, h*.035, bark)
    bl = []
    for (dx, dy, dz, r) in ((.03*s, 0, .9, .24), (-.27*s, -.04, .66, .19), (.28*s, .03, .6, .2), (-.2*s, -.1, .38, .16), (.18*s, -.12, .33, .15)):
        beam((x, y, z+h*(dz-.1)), (x+dx*h, y+dy*h, z+h*dz), h*.018, bark)
        bl.append((x+dx*h, y+dy*h, z+dz*h, r*h, r*h*.92, r*h*.52))
    leaves(bl, cols, .085, 200, seed)


def tufts(spots, h=.2, cols=('#5f9238', '#7bab45', '#96c054', '#4f8034'), seed=1, n=5, w=.022):
    """풀포기. spots: (x,y,z) 목록"""
    rr = random.Random(seed)
    vs, fs = [], []
    for x, y, z in spots:
        for _ in range(n):
            a = rr.uniform(0, 2*pi)
            v = Vector((math.cos(a)*rr.uniform(.1, .6), math.sin(a)*rr.uniform(.1, .6), 1)).normalized()*h*rr.uniform(.6, 1.2)
            s = Vector((-math.sin(a), math.cos(a), 0))*w*(1 if w > .05 else h/.2)
            p = Vector((x+rr.uniform(-.05, .05), y+rr.uniform(-.05, .05), z))
            k = len(vs)
            vs.extend((p-s, p+s, p+v))
            fs.append((k, k+1, k+2))
    mesh(vs, fs, isles(cols, .7, .2))


def lawn(inside, zf=lambda x, y: 0.0, n=900, h=.13, seed=1, cols=None, flowers=None, box_=(-4.7, 4.7, -4.75, 4.75)):
    """inside(x,y)가 참인 자리에 풀을 심는다. flowers는 들꽃 색들."""
    rr = random.Random(seed)
    P, F = [], []
    for _ in range(n):
        x, y = rr.uniform(*box_[:2]), rr.uniform(*box_[2:])
        if clip_xy(x, y, .42) and inside(x, y):
            (F if flowers and rr.random() < .07 else P).append((x, y, zf(x, y)))
    tufts(P, h, cols or ('#6d9f3f', '#8abb4c', '#a8d05f', '#5d8f3a'), seed, 5, .02)
    if F:
        blossoms([(x, y, z+h*.9) for x, y, z in F], flowers, .05, seed)
        tufts(F, h, cols or ('#5f9238', '#7bab45'), seed+1, 3, .02)


def blossoms(pts, cols, r=.06, seed=1):
    """다섯 꽃잎의 작은 꽃."""
    rr = random.Random(seed)
    by = {}
    for p in pts:
        by.setdefault(rr.choice(cols), []).append(p)
    c, cf = [], []
    for col, ps in by.items():
        vs, fs = [], []
        for x, y, z in ps:
            a0, q = rr.uniform(0, 6), r*rr.uniform(.8, 1.25)
            tx, ty = rr.uniform(-.35, .35), rr.uniform(-.6, .1)
            for k in range(5):
                a = a0+k*2*pi/5
                n = len(vs)
                pt = lambda d, b: (x+d*math.cos(b), y+d*math.sin(b), z+d*(tx*math.cos(b)+ty*math.sin(b)))
                vs.extend(((x, y, z), pt(q*.75, a-.5), pt(q*1.25, a), pt(q*.75, a+.5)))
                fs.append((n, n+1, n+2, n+3))
            n = len(c)
            c.extend((x+q*.3*math.cos(k*2.1), y+q*.3*math.sin(k*2.1), z+.012) for k in range(3))
            cf.append((n, n+1, n+2))
        mesh(vs, fs, mat(col, .6, vary=.06, edge=0, dirt=.3))
    mesh(c, cf, mat('#f5c242', .6, vary=0, edge=0, dirt=0))


def flowerbed(x, y, z, r, cols, seed=1, n=None):
    rr = random.Random(seed)
    P = []
    for _ in range(n or int(150*r*r)+10):
        a, d = rr.uniform(0, 2*pi), r*math.sqrt(rr.random())
        P.append((x+d*math.cos(a), y+d*math.sin(a), z))
    tufts(P, .12, seed=seed, n=4)
    blossoms([(a, b, c+rr.uniform(.08, .14)) for a, b, c in P], cols, .055, seed)


# ------------------------------------------------------------------ 바위와 땅
def crag(x, y, z, r, seed=1, cols=('#7c7469', '#a3917a', '#5f584f'), sz=.75, sx=1.0, sy=.85, tilt=.25):
    """층이 진 갯바위: 깎인 면이 살아 있다."""
    rr = random.Random(seed*17)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    planes = [(Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(.1, .7))).normalized(), rr.uniform(.58, .9)) for _ in range(13)]
    off = Vector((seed*3.1, seed*1.7, seed*.9))
    for v in bm.verts:
        for n, d in planes:
            k = v.co.dot(n)-d
            if k > 0:
                v.co -= n*k
        q = v.co.z*5.5+v.co.x*tilt*4
        v.co *= 1+.055*(q-math.floor(q)-.5)+.07*noise.noise(v.co*2.6+off)+.03*noise.noise(v.co*7+off)
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((r*sx, r*sy, r*sz, 1)), verts=bm.verts)
    return from_bm(bm, rockmat(cols), (x, y, z), (0, 0, rr.uniform(0, 6)))


def rockmat(cols=('#7c7469', '#a3917a', '#5f584f'), layer=7.0, wet=True):
    """물에 젖은 아랫도리는 짙고, 결이 가로로 난 바위."""
    key = ('rock', cols, layer, wet)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat('rock', .92, .3)
    P = coords(nt)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.7, .7, layer)
    nt.links.new(P, mp.inputs['Vector'])
    a = noise_node(nt, mp.outputs[0], 1.0, 6, .5)
    g = noise_node(nt, P, 2.1, 6)
    col = ramp(nt, a, (.33, cols[2]), (.5, cols[0]), (.66, cols[1]))
    col = mixc(nt, 1.0, col, ramp(nt, g, (.3, (.72, .72, .74)), (.7, (1.2, 1.17, 1.1))), 'MULTIPLY')
    if wet:
        sp = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(P, sp.inputs[0])
        col = mixc(nt, 1.0, col, ramp(nt, sp.outputs[2], (.05, (.42, .46, .46)), (.22, (1, 1, 1))), 'MULTIPLY')
    nt.links.new(aged(nt, col, .4, .7, .5), b.inputs['Base Color'])
    bumped(nt, b, a, .8, .12)
    MATS[key] = m
    return m


def bluff(outline, z0, z1, seed=1, cols=('#8a7c68', '#b99a72', '#61594e'), step=.17, rough=.16, slope=.12, top=None, cut=.34):
    """층층이 갈라진 바위 벼랑. outline은 (x,y) 윤곽(뒤쪽은 칸 밖으로 나가지 않게 자른다). 윗면은 top 재질."""
    n = len(outline)
    L = [0]
    for i in range(n):
        L.append(L[-1]+(Vector(outline[(i+1) % n])-Vector(outline[i])).length)
    N = int(L[-1]/.11)
    cx, cy = sum(p[0] for p in outline)/n, sum(p[1] for p in outline)/n
    ring_ = []
    for k in range(N):
        s = L[-1]*k/N
        i = max(j for j in range(n) if L[j] <= s)
        t = (s-L[i])/(L[i+1]-L[i])
        ring_.append((outline[i][0]+(outline[(i+1) % n][0]-outline[i][0])*t, outline[i][1]+(outline[(i+1) % n][1]-outline[i][1])*t, s))
    M = max(3, int((z1-z0)/step))
    zs = []
    rr = random.Random(seed)
    for j in range(M+1):
        z = z0+(z1-z0)*j/M
        zs += [z, z+.6*(z1-z0)/M] if j < M else [z]
    led = [rr.uniform(-1, 1)*rough*.7 for _ in range(M+1)]
    vs = []
    for j, z in enumerate(zs):
        lv = j//2
        for x, y, s in ring_:
            d = Vector((x-cx, y-cy)).normalized()
            nn = noise.noise(Vector((s*.9, lv*.35, seed)))
            crack = noise.noise(Vector((s*2.3, seed*2.0, 0)))
            c = -cut*max(0, .18-abs(crack))*2.2
            blk = noise.noise(Vector((math.floor(s*1.6+lv*.37), lv, seed)))*rough*.8
            o = nn*rough*1.4+led[lv]+blk+c-slope*(z-z0)
            X, Y = x+d.x*o, y+d.y*o
            vs.append((max(-4.72, min(4.72, X)), min(4.66, Y), z))
    m = len(zs)
    fs = [(j*N+k, j*N+(k+1) % N, (j+1)*N+(k+1) % N, (j+1)*N+k) for j in range(m-1) for k in range(N)]
    ob = mesh(vs, fs, rockmat(cols))
    rim = vs[(m-1)*N:]
    mesh(rim, [tuple(range(N))], top or rockmat(cols, wet=False))
    return [(p[0], p[1]) for p in rim]


# ------------------------------------------------------------------ 사람
SKIN = ('#f2c39b', '#eab489', '#f7d2b0')
HAIR = ('#2b211c', '#3a2a22', '#54382a', '#1f1c1f')


def folk(x, y, z, h=.82, top='#ef6a4e', low='#2f4f86', seed=1, face=-pi/2, pose='stand', hat=None, dress=False, bag=None, apron=None, skin=None, hair=None, long=False):
    """팔다리와 옷이 있는 사람. h는 키, face는 바라보는 쪽(-pi/2가 앞), pose: stand walk wave sit work"""
    rr = random.Random(seed*31+7)
    s = h/1.6
    sk = mat(skin or rr.choice(SKIN), .6, vary=.03, edge=.12, dirt=.4)
    hm = mat(hair or rr.choice(HAIR), .6, vary=.1, edge=.15)
    tp, lw = mat(top, .75, vary=.08, edge=.2), mat(low, .75, vary=.08, edge=.2)
    shoe = mat('#3a332f', .6, vary=.05)
    with group(at(x, y, z, face+pi/2, s)):
        step = .16 if pose == 'walk' else .0
        up = .3 if pose == 'sit' else 0
        hip = .62 if not up else .34
        with Bits(0) as b:
            for k in (-1, 1):
                if up:
                    b.cyl((k*.1, 0, hip+.03), (k*.11, -.36, hip+.02), .085, lw, .075)
                    b.cyl((k*.11, -.36, hip+.04), (k*.11, -.38, .03), .07, lw, .06)
                    b.box(k*.11, -.44, 0, .1, .2, .08, shoe)
                else:
                    if not dress:
                        b.cyl((k*.09, 0, hip+.04), (k*.1, -k*step, .06), .095, lw, .07)
                    else:
                        b.cyl((k*.08, 0, hip), (k*.09, -k*step, .06), .05, sk, .045)
                    b.box(k*.1, -k*step-.04, 0, .11, .22, .08, shoe)
            if dress:
                b.cyl((0, 0, .3), (0, 0, hip+.12), .27, lw if low != top else tp, .16, 14)
            b.cyl((0, 0, hip-.03), (0, 0, hip+.5), .17, tp, .2, 12)
            b.cyl((0, 0, hip+.5), (0, 0, hip+.58), .2, tp, .09, 12)
            b.cyl((0, 0, hip+.55), (0, 0, hip+.68), .06, sk, .06, 8)
            arms = {'stand': ((.29, -.02, hip+.08), (-.29, -.02, hip+.08)), 'walk': ((.27, -.2, hip+.16), (-.27, .18, hip+.14)),
                    'wave': ((.38, -.06, hip+.92), (-.29, -.02, hip+.08)), 'sit': ((.2, -.27, hip+.12), (-.2, -.27, hip+.12)),
                    'work': ((.17, -.36, hip+.2), (-.17, -.36, hip+.2))}[pose]
            for k, hand in zip((1, -1), arms):
                sh = Vector((k*.21, 0, hip+.47))
                hd = Vector(hand)
                el = (sh+hd)/2+Vector((k*.06, .05, -.02))
                b.cyl(sh, el, .062, tp, .055)
                b.cyl(el, hd, .052, tp if rr.random() < .5 else sk, .042)
                b.cyl(hd-Vector((0, 0, .03)), hd+Vector((0, 0, .04)), .05, sk, .045)
            if apron:
                b.box(0, -.185, .2, .3, .05, hip+.18, mat(apron, .5, vary=.05), rx=.02)
            if bag:
                b.box(0, .23, hip+.08, .26, .14, .36, mat(bag, .7, vary=.06))
        H = hip+.84
        ball(0, 0, hip+.47, .2, tp, 1.12, .8, .5, sub=2)
        ball(0, -.01, H, .19, sk, .94, .92, 1.04, sub=3)
        ball(0, .035, H+.045, .205, hm, .98, .95, 1.0, sub=3)
        if long:
            ball(0, .1, H-.13, .17, hm, 1, .6, 1.25, sub=3)
        for k in (-1, 1):
            ball(k*.075, -.178, H-.01, .022, mat('#241d1b', .4, vary=0, edge=0, dirt=0), sub=1)
        if hat:
            hh = mat(hat, .7, vary=.06)
            if hat == 'gat':
                pass
            cyl(0, 0, H+.09, .29, .025, hh, n=20)
            cyl(0, 0, H+.1, .185, .14, hh, r2=.16, n=16)


# ------------------------------------------------------------------ 기와지붕
TILE = '#565c66'


def tiled(fn, us, nv, r=.05, col=TILE, gap='#3b4048', disc='#ddd9cf', vmax=None, ends=True, joints=7):
    """fn(u,v)->점: v=0 처마, 1 용마루. us 자리마다 둥근 기와 한 줄을 놓고 처마 끝에 막새를 단다."""
    m = mat(col, .72, vary=.3, scale=2.2, bump=.3, bscale=20, edge=.45, dirt=.7)
    dk = mat(disc, .7, vary=.08, edge=.2)
    vs, fs, ve, fe = [], [], [], []
    for u in us:
        top = 1 if vmax is None else vmax(u)
        if top < .04:
            continue
        pts = [Vector(fn(u, top*k/nv)) for k in range(nv+1)]
        prev = None
        for k, p in enumerate(pts):
            a, b = pts[max(0, k-1)], pts[min(nv, k+1)]
            t = (b-a).normalized()
            side = Vector((0, 0, 1)).cross(t).normalized()
            up = t.cross(side).normalized()
            for sub, rad in ((0, r*1.16), (1, r*.94)) if k < nv else ((0, r),):
                q = p if sub == 0 else p.lerp(pts[k+1], .93)
                base = len(vs)
                vs.extend(q+side*rad*math.cos(pi*i/5)+up*rad*1.05*math.sin(pi*i/5) for i in range(6))
                if prev is not None:
                    fs.extend((prev+i, prev+i+1, base+i+1, base+i) for i in range(5))
                prev = base
            if k == 0 and ends:
                n = len(ve)
                c = p-t*.015+up*r*.2
                ve.extend([c-t*.02+(side*math.cos(2*pi*i/9)+up*math.sin(2*pi*i/9))*r*1.12 for i in range(9)])
                ve.extend([c+t*.03+(side*math.cos(2*pi*i/9)+up*math.sin(2*pi*i/9))*r*1.12 for i in range(9)])
                fe.append(tuple(n+i for i in range(9)))
                fe.extend((n+i, n+(i+1) % 9, n+9+(i+1) % 9, n+9+i) for i in range(9))
    mesh(vs, fs, m, smooth=False)
    if ve:
        mesh(ve, fe, dk)


def ridge_line(pts, r=.09, plaster_='#ece8dd', tile=TILE, cap=True, ends=True):
    """용마루·내림마루: 회벽 띠 위에 기와를 겹겹이 얹은 켜."""
    w = mat(plaster_, .8, vary=.1, edge=.15)
    d = mat(tile, .72, vary=.25, edge=.45)
    P = [Vector(p) for p in pts]

    def band(z0, z1, half, m):
        vs, fs = [], []
        n = len(P)
        for i, p in enumerate(P):
            t = (P[min(n-1, i+1)]-P[max(0, i-1)])
            s = Vector((-t.y, t.x, 0)).normalized()*half
            vs.extend((p-s+Vector((0, 0, z0)), p+s+Vector((0, 0, z0)), p+s+Vector((0, 0, z1)), p-s+Vector((0, 0, z1))))
        for i in range(n-1):
            a, b = i*4, i*4+4
            fs.extend(((a+k, a+(k+1) % 4, b+(k+1) % 4, b+k) for k in range(4)))
        fs.extend(((3, 2, 1, 0), tuple(len(vs)-4+k for k in range(4))))
        mesh(vs, fs, m)
    band(-r*.7, r*.75, r*.62, w)
    band(r*.75, r*1.05, r*.92, d)
    band(r*1.05, r*1.4, r*.62, w)
    band(r*1.4, r*1.68, r*.86, d)
    if cap:
        tube([tuple(p+Vector((0, 0, r*1.72))) for p in P], r*.52, d, res=2)
    if ends:
        for p, q in ((P[0], P[1]), (P[-1], P[-2])):
            t = (p-q).normalized()
            c = p+t*.02+Vector((0, 0, r*1.0))
            b = c+t*.05
            beam(tuple(c-t*.03), tuple(b), r*1.25, d, n=12)
            beam(tuple(b-t*.01), tuple(b+t*.012), r*.85, w, n=12)


def gable_roof(x, y, z, w, d, h, over=.5, lift=.16, sag=.14, rows=None, tile=TILE, board='#a8392a', r=.05, side=.5, chuk=True, belly=.3, under=True):
    """맞배지붕. w·d는 벽 크기. 용마루와 처마가 가운데로 가며 부드럽게 처지고, 양옆에 붉은 풍판이 달린다."""
    W2, D2 = w/2+side, d/2+over

    def fn(s):
        def f(u, v):
            e = abs(u)**2.4
            return (x+u*W2, y-s*(D2+.10*e)*(1-v), z+h*((1-belly)*v+belly*v*v)+lift*e*(1-v)+sag*e*v)
        return f
    base = mat('#3f444c', .8, vary=.25, edge=.1, bump=.3)
    n = rows or int(2*W2/(r*3.7))
    for s in (1, -1):
        surface(lambda u, v, s=s: fn(s)(u, v), 28, 8, base, .05, uv=(-1, 1, 0, 1))
        tiled(fn(s), [-1+2*(i+.5)/n for i in range(n)], 8, r, tile, ends=s > 0)
        for u in (-1, 1):
            ridge_line([Vector(fn(s)(u*.995, v))+Vector((0, 0, .05)) for v in (.02, .25, .5, .75, .97)], .055, ends=False)
    f = fn(1)
    ridge_line([Vector(f(u, 1))+Vector((0, 0, .1)) for u in [-1.01+2.02*i/14 for i in range(15)]], .105, tile=tile)
    if chuk:
        eave_ends(lambda u: f(u, 0), W2, under)
    # 풍판: 널을 세로로 이은 붉은 바람막이. 아래 끝이 둥글다
    bd = mat(board, .7, vary=.14, edge=.25)
    bat = mat('#7f2a20', .7, vary=.1)
    for k in (-1, 1):
        X = x+k*(W2-.07)
        prof = [(y-D2*.9*(1-2*i/16), 0) for i in range(17)]
        vs, fs = [], []
        for i, (yy, _) in enumerate(prof):
            v = 1-abs(yy-y)/D2
            zt = z+h*((1-belly)*v+belly*v*v)+sag*v+lift*(1-v)-.04
            zb = z-.12-h*.42*max(0, 1-((yy-y)/(D2*.9))**2)**.6
            vs.extend(((X, yy, zb), (X, yy, zt), (X-k*.06, yy, zb), (X-k*.06, yy, zt)))
        for i in range(16):
            a, b = i*4, i*4+4
            fs.extend(((a, b, b+1, a+1), (a+2, a+3, b+3, b+2), (a, a+2, b+2, b)))
        mesh(vs, fs, bd)
        with Bits(0) as b:
            for i in range(1, 16):
                yy = prof[i][0]
                b.cyl(vs[i*4], vs[i*4+1], .018, bat, n=4)
    return fn


def eave_ends(line, half, under=True, step=.17):
    """처마 끝에 나란한 서까래와 부연의 마구리. line(u)는 처마 끝선."""
    red, grn, wht, yel = mat('#8e2f24', .7, vary=.1), mat('#2f7a62', .65, vary=.1, edge=.35), mat('#f4efdf', .6, vary=0, edge=0, dirt=.2), mat('#e0a63c', .6, vary=0)
    n = int(2*half/step)
    with Bits(0) as b:
        for i in range(n+1):
            u = -.985+1.97*i/n
            p = Vector(line(u))
            b.box(p.x, p.y+.14, p.z-.13, .085, .36, .085, grn)
            b.box(p.x, p.y-.045, p.z-.12, .05, .012, .05, wht)
            if under:
                b.cyl((p.x, p.y+.02, p.z-.235), (p.x, p.y+.45, p.z-.2), .05, grn, n=8)
                b.cyl((p.x, p.y+.006, p.z-.236), (p.x, p.y+.03, p.z-.234), .036, wht, n=8)
        for i in range(24):
            a, c = Vector(line(-1+2*i/24)), Vector(line(-1+2*(i+1)/24))
            m = (a+c)/2
            L = (c-a).length
            b.box(m.x, m.y+.02, m.z-.045, L*1.02, .05, .05, red, ry=-math.asin((c.z-a.z)/L))


def hip_roof(x, y, z, w, d, h, over=.5, lift=.3, sag=.12, tile=TILE, r=.05, gable=.5, board='#a8392a', plan=.16, ridge='#ece8dd', under=True, belly=.32, chuk=True):
    """팔작지붕: 네 귀가 들리고, 위쪽 옆구리에 세모난 합각이 선다."""
    W2, D2 = w/2+over, d/2+over
    vt = gable                                     # 옆지붕이 끝나는 높이 비율
    gx = W2-D2*vt*1.0                              # 합각의 자리
    prof = lambda v: h*((1-belly)*v+belly*v*v)
    crv = lambda u: abs(u)**2.6

    def half(v):
        return W2+(gx-W2)*min(1, v/vt)

    def front(s):
        def f(u, v):
            k = max(0, 1-v/vt)
            return (x+u*half(v)*(1+.0*k), y-s*((D2+plan*crv(u))*(1-v)), z+prof(v)+lift*crv(u)*k**1.4+sag*abs(u)**2.2*max(0, (v-vt)/(1-vt)))
        return f

    def side(s):
        def f(u, v):                               # u: 앞뒤, v: 0..1 → 0..vt
            t = v*vt
            k = 1-v
            return (x+s*(W2+plan*crv(u)*k+(gx-W2)*v), y+u*D2*(1-t), z+prof(t)+lift*crv(u)*k**1.4)
        return f
    base = mat('#3f444c', .8, vary=.25, edge=.1, bump=.3)
    n = int(2*W2/(r*3.7))
    for s in (1, -1):
        f = front(s)
        surface(f, 30, 12, base, .04, uv=(-1, 1, 0, 1))

        def row(X, f=f):                            # 처마에 곧게 내린 기와 줄: x가 일정하다
            def g(u, v):
                hv = half(v)
                return f(max(-1, min(1, X/hv)), v)
            return g
        for i in range(n):
            pass
        us = [(-1+2*(i+.5)/n)*W2 for i in range(n)]

        def fx(X, v, f=f):
            return f(max(-1, min(1, X/half(v))), v)

        def vm(X):
            return 1 if abs(X) < gx else max(0, vt*(W2-abs(X))/(W2-gx))
        tiled(fx, us, 9, r, tile, vmax=vm, ends=s > 0)
        g = side(s)
        surface(g, 16, 6, base, .04, uv=(-1, 1, 0, 1))
        m = int(2*D2/(r*3.7))

        def gy(Y, v, g=g):
            return g(max(-1, min(1, Y/(D2*(1-v*vt)))), v)
        tiled(gy, [(-1+2*(i+.5)/m)*D2 for i in range(m)], 6, r, tile, vmax=lambda Y: min(1, (1-abs(Y)/D2)/vt), ends=True)
        # 합각
        X = x+s*(gx-.10)
        yb, zb, zt = D2*(1-vt)*.92, z+prof(vt)+.02, z+h+sag-.02
        bd = mat(board, .75, vary=.12)
        mesh([(X, y-yb, zb), (X, y+yb, zb), (X, y, zt)], [(0, 1, 2)], bd)
        wm = mat('#f0e6cf', .7, vary=.05)
        beam((X+s*.03, y, zb+(zt-zb)*.36), (X+s*.05, y, zb+(zt-zb)*.36), min(.16, yb*.3), wm, n=14)
        for t in (1, -1):
            ff = front(t)
            ridge_line([Vector(ff(s, v))+Vector((s*-.02, 0, .06)) for v in [vt*k/5 for k in range(6)]], .058, ridge, tile, ends=False)
            e = Vector(ff(s, 0))+Vector((0, 0, .15))
            ball(e.x, e.y, e.z, .085, mat(tile, .7, vary=.2, edge=.45), 1, 1, 1.1, sub=2)
            ridge_line([Vector(ff(s, v))+Vector((s*.0, 0, .07)) for v in [vt+(1-vt)*k/4 for k in range(5)]], .062, ridge, tile, ends=False)
    f = front(1)
    ridge_line([Vector(f(u, 1))+Vector((0, 0, .1)) for u in [-1.02+2.04*i/12 for i in range(13)]], .105, ridge, tile)
    for s in (-1, 1):                               # 치미
        p = Vector(f(s, 1))
        with Bits(.01) as b:
            b.box(p.x-s*.02, p.y, p.z+.2, .16, .13, .16, mat(tile, .7, vary=.2, edge=.45))
            b.box(p.x-s*.05, p.y, p.z+.34, .1, .1, .1, mat(tile, .7, vary=.2, edge=.45), ry=s*.4)
    if chuk:
        eave_ends(lambda u: f(u, 0), W2, under)
        g = side(1)
        with Bits(0) as b:
            grn, wht = mat('#2f7a62', .65, vary=.1, edge=.35), mat('#f4efdf', .6, vary=0, edge=0, dirt=.2)
            for i in range(int(2*D2/.17)+1):
                p = Vector(g(-.97+1.94*i/int(2*D2/.17), 0))
                b.box(p.x-.14, p.y, p.z-.13, .36, .085, .085, grn)
                b.box(p.x+.045, p.y, p.z-.12, .012, .05, .05, wht)
    return front


# ------------------------------------------------------------------ 단청과 공포
DAN = dict(green='#3a9276', teal='#56b39c', red='#c03a2c', blue='#3a72b4', ochre='#eab04a', white='#fbf6e6', dark='#1d3f38')


def dcol(k):
    return mat(DAN[k], .6, vary=.07, edge=.32 if k != 'white' else .1, dirt=.6 if k != 'white' else .3)


def beam_paint(x, y, z, w, d, h, ends=True, seed=0):
    """단청을 칠한 가로 부재: 초록 바탕, 양 끝 머리초의 색동 띠, 아래위 흰 줄."""
    f = y-d/2
    with Bits(.008) as b:
        b.box(x, y, z, w, d, h, dcol('green'))
        b.box(x, f-.004, z+h*.86, w, .012, h*.1, dcol('ochre'))
        b.box(x, f-.004, z+h*.04, w, .012, h*.1, dcol('white'))
        if ends:
            for s in (-1, 1):
                for i, c in enumerate(('red', 'ochre', 'blue', 'white', 'red')):
                    b.box(x+s*(w/2-.06-i*.085), f-.007, z+h*.16, .07, .016, h*.68, dcol(c))
        k = max(1, int(w/.55))
        for i in range(k):
            b.box(x-w/2+(i+.5)*w/k, f-.007, z+h*.33, .16, .014, h*.34, dcol('teal' if i % 2 else 'red'), ry=0)


def gongpo(x, y, z, w, n, tiers=3, out=.17, rise=.2, back=.3, s=1.0, wall='#7d2a20', both=False):
    """다포: 기둥 사이까지 빽빽한 공포. 단마다 앞으로 내밀고 끝이 붓끝처럼 들린다. y는 벽 앞면."""
    H = tiers*rise
    with Bits(.008) as b:
        b.box(x, y+back/2, z, w, back, H+.05, mat(wall, .75, vary=.1))
        for i in range(n):
            cx = x-w/2+(i+.5)*w/n
            u = w/n
            b.box(cx+u/2, y-.01, z+H*.18, u*.42, .02, H*.6, mat('#e4c48a', .75, vary=.08))      # 포벽
            for k in range(tiers):
                yy = y-out*k
                zz = z+k*rise
                aw = u*(.40+.17*k) if k < tiers-1 else u*.92
                b.box(cx, yy-.05*s, zz+rise*.32, aw, .10*s, rise*.42, dcol('green' if k % 2 == 0 else 'teal'))
                b.box(cx, yy-.108*s, zz+rise*.34, aw*.94, .012, rise*.1, dcol('white'))
                for q in (-1, 0, 1):                                                            # 소로
                    b.box(cx+q*aw*.42, yy-.05*s, zz+rise*.74, .09*s, .115*s, rise*.26, dcol('ochre' if q else 'red'))
                # 쇠서: 앞으로 뻗은 혀
                yy2 = yy-out*1.15
                b.box(cx, (yy+yy2)/2+.03, zz+rise*.1, .075*s, abs(yy2-yy)+.06, rise*.36, dcol('green'), rx=-.0)
                b.box(cx, yy2-.03, zz+rise*.16, .07*s, .1, rise*.3, dcol('red'), rx=-.5)
                b.box(cx, yy2-.075, zz+rise*.25, .06*s, .035, rise*.2, dcol('white'), rx=-.5)
    return z+H


def letters(txt, x, y, z, size, m, depth=.012, rz=0.0, lean=pi/2, font='/usr/share/fonts/truetype/fonts-japanese-gothic.ttf', spacing=1.0, bold=.0):
    """세운 글씨. 글자꼴이 없는 컴퓨터에서는 건너뛴다."""
    if not os.path.exists(font):
        return None
    cu = bpy.data.curves.new('txt', 'FONT')
    cu.body = txt
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = depth
    cu.offset = bold
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.space_character = spacing
    ob = bpy.data.objects.new('txt', cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(m)
    ob.location = (x, y, z)
    ob.rotation_euler = (lean, 0, rz)
    return ob


def signboard(txt, x, y, z, w, h, ground='#17191c', ink='#f6f2e6', frame='#2b2320', size=None, tilt=.22, spacing=1.0, t=.05):
    """앞으로 살짝 숙인 현판."""
    with group(Matrix.Translation((x, y, z)) @ Matrix.Rotation(-tilt, 4, 'X')):
        with Bits(.008) as b:
            b.box(0, 0, -h/2, w, t, h, mat(frame, .5, vary=.08, edge=.4))
            b.box(0, -t/2-.005, -h/2+.035, w-.07, .012, h-.07, mat(ground, .5, vary=.05, edge=0))
        letters(txt, 0, -t/2-.018, 0, size or h*.72, mat(ink, .6, vary=0, edge=0, dirt=0), spacing=spacing, bold=.006)


# ------------------------------------------------------------------ 창과 문
def window(b, x, y, z, w, h, frame, pane, nx=2, ny=2, t=.05, face='y', sill=None, sign=1):
    """b는 Bits. face 'y'면 앞벽(-Y쪽), 'x'면 옆벽. 유리는 들어가고 틀과 살은 나온다."""
    def bx(a, d, zz, ww, dd, hh, m):
        if face == 'y':
            b.box(x+a, y-d, zz, ww, dd, hh, m)
        else:
            b.box(x+sign*d, y+a, zz, dd, ww, hh, m)
    bx(0, 0, z, w, .03, h, pane)
    f = min(.055, w*.12)
    for s in (-1, 1):
        bx(s*(w/2), .02, z-f/2, f, t, h+f, frame)
        bx(0, .02, z+(h if s > 0 else 0)-f/2, w+f, t, f, frame)
    for i in range(1, nx):
        bx(-w/2+w*i/nx, .015, z, f*.55, t*.7, h, frame)
    for j in range(1, ny):
        bx(0, .015, z+h*j/ny-f*.25, w, t*.7, f*.55, frame)
    if sill:
        bx(0, .05, z-f*1.6, w+f*3, .1, f*1.1, sill)


# ------------------------------------------------------------------ 작은 소품
def lamp_post(x, y, z, h=1.2, globes=1, lit=True, pole='#2b3d46'):
    p = mat(pole, .45, metal=.35, vary=.05, edge=.4)
    g = mat('#ffeec0' if lit else '#f3f1e8', .3, vary=0, glow=4 if lit else 0)
    cyl(x, y, z, .075, .09, p, r2=.045, n=12)
    cyl(x, y, z+.08, .028, h, p, r2=.02, n=8)
    for k in range(globes):
        dx = 0 if globes == 1 else (k-.5)*.34
        if globes > 1:
            beam((x, y, z+h*.92), (x+dx, y, z+h+.02), .015, p)
        ball(x+dx, y, z+h+.12, .095, g, sub=3)
        cyl(x+dx, y, z+h+.02, .05, .03, p, n=10)
        cyl(x+dx, y, z+h+.19, .055, .03, p, r2=.02, n=10)


def bunting(a, b, n=12, sag=.35, cols=('#e4572e', '#ffd166', '#3aa7c9', '#6ab04c', '#f58a93'), size=.16):
    A, B = Vector(a), Vector(b)
    P = lambda t: A.lerp(B, t)-Vector((0, 0, sag*4*t*(1-t)))
    tube([tuple(P(k/16)) for k in range(17)], .012, mat('#e8e2d2', .7, vary=0), smooth=False)
    with Bits(0) as bt:
        for i in range(n):
            p, q = P((i+.12)/n), P((i+.88)/n)
            c = (p+q)/2-Vector((0, .01, size*1.2))
            m = mat(cols[i % len(cols)], .7, vary=.04, edge=0, dirt=.2)
            bt.quad((p, q, c), m)


def paper_lamps(a, b, n=9, sag=.3, cols=('#ff6f91', '#ffd34d', '#6fd3ff', '#9cf0b8', '#ff9d5c'), r=.12, glow=2.0):
    """연등 줄: 꽃잎 주름이 있는 둥근 등과 술."""
    A, B = Vector(a), Vector(b)
    P = lambda t: A.lerp(B, t)-Vector((0, 0, sag*4*t*(1-t)))
    tube([tuple(P(k/16)) for k in range(17)], .012, mat('#5b4a3a', .7, vary=0), smooth=False)
    for i in range(n):
        p = P((i+.5)/n)
        c = cols[i % len(cols)]
        m = mat(c, .55, vary=0, glow=glow)
        cy = p.z-r*1.15
        for k in range(8):
            a_ = k*pi/4
            ball(p.x+r*.42*math.cos(a_), p.y+r*.42*math.sin(a_), cy, r*.62, m, .8, .8, 1.25, sub=2)
        cyl(p.x, p.y, cy+r*.72, r*.35, r*.16, mat('#3f9b5f', .6, vary=0), n=8)
        cyl(p.x, p.y, cy-r*1.7, r*.09, r*.9, mat('#e9c46a', .6, vary=0), r2=r*.02, n=6)


def seabird(x, y, z, s=.5, rz=0.0, fly=True):
    """날개깃이 갈라진 괭이갈매기."""
    if not fly:
        return gull(x, y, z, s, rz, False)
    rz = -1.25+.3*rz
    w, g, k = mat('#fbfcfa', .6, vary=.03, edge=.1, dirt=.35), mat('#8f9eab', .6, vary=.08, edge=.3), mat('#23292f', .6, vary=0)
    with group(at(x, y, z, rz, s)):
        ball(0, 0, 0, .19, w, 2.2, .95, .9, sub=3)
        ball(.42, 0, .09, .14, w, 1.15, .95, 1, sub=3)
        beam((.53, 0, .07), (.72, 0, .03), .045, mat('#f0a02e', .5, vary=0), r2=.012)
        ball(.7, 0, .03, .02, mat('#c93a2b', .5, vary=0), sub=1)
        for q in (-1, 1):
            ball(.49, q*.09, .13, .02, k, sub=1)
        vs, fs = [], []
        for q in range(5):                          # 꼬리깃
            a = (q-2)*.17
            n = len(vs)
            vs.extend(((-.3, .03*(q-2), .02), (-.62, .32*math.sin(a)-.035, .0), (-.64, .32*math.sin(a)+.035, .0)))
            fs.append((n, n+1, n+2))
        mesh(vs, fs, w)
        for side in (-1, 1):
            def P(u, v, side=side):                 # u 어깨→끝, v 앞→뒤
                b = side*u*1.32
                lead = .20-.10*u+.34*u*(1-u)-.42*u*u
                a = lead-v*(.40-.24*u)
                return Vector((a, b, .06+.5*math.sin(u*pi*.62)))
            surface(lambda u, v: P(u, v*.62), 12, 3, g, .03)
            vs, fs, vk, fk = [], [], [], []
            for i in range(13):                     # 뒤로 갈라진 깃
                u = .05+.93*i/12
                p, q = P(u-.035, .55), P(u+.04, .55)
                e = P(min(1.04, u+.02+.04*u), 1.05+.25*u)
                V, F = (vk, fk) if u > .82 else (vs, fs)
                n = len(V)
                V.extend((p, q, e+Vector((0, side*.02, 0)), e-Vector((0, side*.04, 0))))
                F.append((n, n+1, n+2, n+3))
            mesh(vs, fs, w)
            mesh(vk, fk, k)


def railing(pts, z=0, h=.42, m=None, posts=.45, r=.022, rails=2):
    """난간. pts는 (x,y) 또는 (x,y,z)."""
    m = m or mat('#e9ecec', .45, vary=.04, edge=.3)
    P = [Vector((*p, z)) if len(p) == 2 else Vector(p) for p in pts]
    with Bits(0) as b:
        for p, q in zip(P, P[1:]):
            n = max(1, round((q-p).length/posts))
            for i in range(n+1):
                c = p.lerp(q, i/n)
                b.cyl(c, c+Vector((0, 0, h)), r*1.15, m, n=6)
            for k in range(rails):
                zz = Vector((0, 0, h*(1-k*.45)))
                b.cyl(p+zz, q+zz, r*(1.2 if not k else .8), m, n=6)


def stairs(x, y, z, w, n, rise, run, m, side=None, nose=None):
    """앞(-Y)에서 뒤로 오르는 계단. side 옆막이 돌, nose 디딤돌 앞줄."""
    with Bits(.012) as b:
        for i in range(n):
            b.box(x, y+(i+.5)*run+.02, z, w, run+.04, (i+1)*rise, m)
            if nose:
                b.box(x, y+i*run+.02, z+(i+1)*rise-.03, w*.99, .05, .04, nose)
        if side:
            for s in (-1, 1):
                L = math.hypot(n*run, n*rise)
                b.box(x+s*(w/2+.09), y+n*run/2, z+n*rise/2-.02, .16, L, .14, side, rx=math.atan2(rise, run))


def pave(x0, x1, y0, y1, z=0.0, cols=('#d9cdb6', '#c9b99d', '#e4dac6'), s=.5, joint='#8f8168', seed=5, jitter=.0):
    """줄눈 있는 판석."""
    rr = random.Random(seed)
    box((x0+x1)/2, (y0+y1)/2, z-.05, x1-x0, y1-y0, .055, mat(joint, .9, vary=.1), 0)
    ny = max(1, round((y1-y0)/s))
    with Bits(.01) as b:
        for j in range(ny):
            y = y0+(j+.5)*(y1-y0)/ny
            x = x0-(s*.5 if j % 2 else 0)
            while x < x1-.02:
                w = s*rr.uniform(1-jitter, 1+jitter)
                a, c = max(x, x0), min(x+w, x1)
                x += w
                if c-a > .06 and clip_xy((a+c)/2, y, .3):
                    b.box((a+c)/2, y, z, c-a-.03, (y1-y0)/ny-.03, .03+rr.uniform(0, .012), mat(rr.choice(cols), .85, vary=.12, scale=4))
