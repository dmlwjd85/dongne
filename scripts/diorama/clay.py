"""손으로 빚은 기념품 디오라마 공구함.

상자와 원기둥을 쌓지 않는다. 모든 덩어리를 거리장(SDF)으로 정의해 서로 녹여 붙이고,
한 겹 껍질로 떠서 찰흙이나 도자기 인형처럼 이음매 없이 둥글게 만든다. 색은 붓칠처럼 점마다 칠한다.

좌표는 부산편 공구함과 같다. 한 칸은 X -5~5, Y -5.18~5.18, 윗면이 Z 0, 앞은 -Y.
"""
import os, sys, math, random
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'busan'))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes
import kit
from kit import reset, hexc, studio, shoot, ramp, mixc, noise_node, blank_mat, MATS, W, D, PX, SE, CE, TH

pi = math.pi
STAGE = [0]                                                      # 지금 빚는 것이 몇 단계부터 보이는가
ONLY0 = [False]                                                  # 첫 단계만 필요할 때 나머지 소품은 빚지 않는다
FINE = [1.0]                                                     # 껍질 눈금 배율. 크면 거칠고 빠르다
# 실제 재질의 이름. real.c의 표와 차례가 같다
KINDS = 'resin stone wood leaf water glass snow tile straw gold bronze grass soil pave skin cloth glow glaze bead hair iron plaster granite fur'.split()
# 인형이 위로 길쭉해 보이지 않게, 높이는 늘이지 않고 판의 기울기만 맞춘다.
SKEW = Matrix(((math.cos(TH), SE*math.sin(TH), 0, 0), (-math.sin(TH)/SE, math.cos(TH), 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))


ALOFT = [False]                                                 # 다음에 굽는 것이 하늘에 뜬 것인가


def sky(x, y, z, up=0.0):
    """하늘에 뜬 것이 그림 위로 잘리지 않도록 높이를 낮춘다. up은 가운데에서 위로 뻗는 길이.
    명소 받침이 가장 높이 올라갔을 때(48)를 기준으로 삼는다. 주인공이 자랄 때 함께 딸려 올라가지 않게 표시도 한다."""
    ALOFT[0] = True
    y_ = -math.sin(TH)/SE*x+math.cos(TH)*y
    return min(z, ((343-48-11)/kit.PX-up-y_*math.sin(kit.EL))/math.cos(kit.EL))
ZP = PX*CE


def lin(c):
    return np.array(hexc(c)[:3], np.float32) if isinstance(c, str) else np.array(c[:3], np.float32)


# ------------------------------------------------------------------ 유약
DEEP = [1.32, 1.06]


def glaze(name='glaze', rough=.36, coat=.45, sss=.16, felt=0.0, bump=.10, bscale=5.0, glow=0.0, dirt=.42, metal=0.0):
    """점마다 칠한 색(tint)을 쓰는 도자기 재질. 틈은 살짝 짙고, 불룩한 곳은 유약이 반짝인다."""
    key = (name, rough, coat, sss, felt, bump, bscale, glow, dirt, metal)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat(name, rough, .45, coat, metal)
    L = nt.links.new
    a = nt.nodes.new('ShaderNodeAttribute')
    a.attribute_name = 'tint'
    P = nt.nodes.new('ShaderNodeAttribute')
    P.attribute_name = 'P0'
    P = P.outputs['Vector']
    deep = nt.nodes.new('ShaderNodeGamma')
    deep.inputs['Gamma'].default_value = DEEP[0]
    L(a.outputs['Color'], deep.inputs['Color'])
    sat = nt.nodes.new('ShaderNodeHueSaturation')
    sat.inputs['Saturation'].default_value = DEEP[1]
    L(deep.outputs['Color'], sat.inputs['Color'])
    big = noise_node(nt, P, 1.7, 3)
    col = mixc(nt, 1.0, sat.outputs['Color'], ramp(nt, big, (.3, (.90, .89, .93)), (.7, (1.07, 1.06, 1.02))), 'MULTIPLY')
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.samples = 2
    ao.inputs['Distance'].default_value = .55
    col = mixc(nt, 1.0, col, ramp(nt, ao.outputs['AO'], (.25, (1-dirt, 1-dirt*1.12, 1-dirt*.92)), (.9, (1, 1, 1))), 'MULTIPLY')
    L(col, b.inputs['Base Color'])
    b.inputs['Coat Roughness'].default_value = .16
    b.inputs['Subsurface Weight'].default_value = 0
    b.inputs['Subsurface Radius'].default_value = (.30, .20, .14)
    b.inputs['Subsurface Scale'].default_value = .35
    if felt:
        b.inputs['Sheen Weight'].default_value = felt
        b.inputs['Sheen Roughness'].default_value = .45
    if glow:
        L(col, b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = glow
    if bump:
        kit.bumped(nt, b, noise_node(nt, P, bscale, 4 if felt else 2), bump, .10)
    MATS[key] = m
    return m


GROUND = {'grass', 'plaza', 'street', 'sea', 'sand', 'base', 'icing', 'floor'}


def shell(co, faces, tint, m, part=None, kind=None, nrm=None):
    me = bpy.data.meshes.new('clay')
    n, f = len(co), len(faces)
    k = faces.shape[1]
    me.vertices.add(n)
    me.vertices.foreach_set('co', np.asarray(co, np.float32).ravel())
    me.loops.add(f*k)
    me.loops.foreach_set('vertex_index', np.asarray(faces, np.int32).ravel())
    me.polygons.add(f)
    me.polygons.foreach_set('loop_start', np.arange(0, f*k, k, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(f, bool))
    me.update(calc_edges=True)
    at = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.concatenate([np.clip(tint, 0, 1), np.ones((n, 1), np.float32)], 1).astype(np.float32).ravel())
    if part is not None:                                         # 몇 번째 부품인가. 도트로 옮길 때 부품 사이에 선을 긋는다
        me.attributes.new('part', 'INT', 'POINT').data.foreach_set('value', np.asarray(part, np.int32))
    if kind is not None:                                         # 점마다의 재질(KINDS의 차례)
        me.attributes.new('kind', 'INT', 'POINT').data.foreach_set('value', np.asarray(kind, np.int32))
    if nrm is not None:                                          # 직접 적은 면의 방향
        me.attributes.new('nrm', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(nrm, np.float32).ravel())
    ob = bpy.data.objects.new('clay', me)
    ob['st'] = STAGE[0]
    ob['ground'] = m.name.split('.')[0] in GROUND
    if ALOFT[0]:
        ob['sky'], ALOFT[0] = 1, False
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(m)
    return ob


# ------------------------------------------------------------------ 거리장
def _rot(p, r):
    """r = (rx, ry, rz)만큼 돌린 물체의 안쪽 좌표."""
    if not r or not any(r):
        return p
    R = np.array(Matrix.Rotation(r[2], 3, 'Z') @ Matrix.Rotation(r[1], 3, 'Y') @ Matrix.Rotation(r[0], 3, 'X'), np.float32)
    return p @ R


def _len(v):
    return np.sqrt((v*v).sum(-1))


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(k-np.abs(a-b), 0, None)/k
    return np.minimum(a, b)-h*h*h*k/6


class Clay:
    """찰흙 한 덩이. 붙이고(add) 파내고(cut) 칠한다(dab)."""

    def __init__(self, k=.12, wob=.012, seed=1):
        self.k, self.wob, self.seed = k, wob, seed
        self.ops, self.dabs, self.box = [], [], []
        self.kind, self.kinds, self.dkinds = -1, [], []          # 지금 붙이는 부품의 재질. -1이면 물체의 재질을 따른다
        self.fx = []                                             # 다 칠한 뒤 무늬를 넣는 함수들: (점, 색, 부품 번호) -> 색

    def _add(self, f, lo, hi, color, k=None, cut=False):
        k = self.k if k is None else k
        self.ops.append((f, None if color is None else lin(color), k, cut, np.array(lo, np.float32), np.array(hi, np.float32)))
        self.kinds.append(self.kind)
        if not cut:
            self.box.append((np.array(lo, np.float32), np.array(hi, np.float32)))
        return self

    def of(self, kind):
        """이제부터 붙이고 칠하는 것의 재질(KINDS의 이름). None이면 물체의 재질을 따른다."""
        self.kind = -1 if kind is None else KINDS.index(kind)
        return self

    # 모양: 모두 (함수, 아래 구석, 위 구석)을 돌려준다
    @staticmethod
    def ell(c, r, rot=None):
        c = np.array(c, np.float32)
        r = np.array((r, r, r) if np.isscalar(r) else r, np.float32)

        def f(p):
            q = _rot(p-c, rot)
            a = _len(q/r)
            return a*(a-1)/np.maximum(_len(q/(r*r)), 1e-5)
        m = r.max()
        return f, c-m, c+m

    @staticmethod
    def cap(a, b, r1, r2=None):
        a, b = np.array(a, np.float32), np.array(b, np.float32)
        r2 = r1 if r2 is None else r2
        ab = b-a
        L = float((ab*ab).sum()) or 1e-6

        def f(p):
            t = np.clip(((p-a)@ab)/L, 0, 1)
            return _len(p-a-t[..., None]*ab)-(r1+(r2-r1)*t)
        m = max(r1, r2)
        return f, np.minimum(a, b)-m, np.maximum(a, b)+m

    @staticmethod
    def rope(pts, rs):
        """점들을 잇는 통통한 끈."""
        pts = [np.array(p, np.float32) for p in pts]
        rs = [rs]*len(pts) if np.isscalar(rs) else rs
        cs = [Clay.cap(pts[i], pts[i+1], rs[i], rs[i+1]) for i in range(len(pts)-1)]

        def f(p):
            d = cs[0][0](p)
            for c in cs[1:]:
                d = np.minimum(d, c[0](p))
            return d
        return f, np.min([c[1] for c in cs], 0), np.max([c[2] for c in cs], 0)

    @staticmethod
    def brick(c, h, r, rot=None):
        """모서리가 r만큼 둥근 덩이. h는 반 크기."""
        c, h = np.array(c, np.float32), np.array(h, np.float32)

        def f(p):
            q = np.abs(_rot(p-c, rot))-(h-r)
            return _len(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
        m = _len(h)
        return f, c-m, c+m

    @staticmethod
    def spun(c, prof, sides=0, soft=.35, turn=0.0, lean=(0, 0)):
        """물레로 돌린 모양. prof: (높이, 반지름)들. sides가 있으면 그만큼의 면을 부드럽게 준다."""
        c = np.array(c, np.float32)
        z = np.array([q[0] for q in prof], np.float32)
        r = np.array([q[1] for q in prof], np.float32)
        zs = np.linspace(z[0], z[-1], 200)
        rs = np.interp(zs, z, r)
        ker = np.hanning(13)
        rs = np.convolve(np.pad(rs, 6, 'edge'), ker/ker.sum(), 'valid')

        def f(p):
            q = p-c
            t = q[..., 2]
            x, y = q[..., 0]-lean[0]*t*t, q[..., 1]-lean[1]*t*t
            rho = np.sqrt(x*x+y*y)
            if sides:
                a = np.arctan2(y, x)-turn
                w = 2*pi/sides
                a = np.mod(a+w/2, w)-w/2
                rho = rho*(soft+(1-soft)*np.cos(a)/np.cos(w/4))
            e = rho-np.interp(t, zs, rs)
            v = np.maximum(z[0]-t, t-z[-1])
            rr = .06
            return np.sqrt(np.maximum(e+rr, 0)**2+np.maximum(v+rr, 0)**2)+np.minimum(np.maximum(e, v)+rr, 0)-rr
        m = r.max()+abs(lean[0]*z[-1]**2)+abs(lean[1]*z[-1]**2)+.1
        return f, c+np.array((-m, -m, z[0]), np.float32), c+np.array((m, m, z[-1]), np.float32)

    @staticmethod
    def disc(c, R, h, r=.06, axis=1):
        """가장자리만 둥근 납작한 원판. axis 방향으로 두께가 2h."""
        c = np.array(c, np.float32)
        o = [i for i in range(3) if i != axis]
        r = min(r, h, R)

        def f(p):
            q = p-c
            e = np.sqrt(q[..., o[0]]**2+q[..., o[1]]**2)-R+r
            v = np.abs(q[..., axis])-h+r
            return np.sqrt(np.maximum(e, 0)**2+np.maximum(v, 0)**2)+np.minimum(np.maximum(e, v), 0)-r
        m = np.full(3, R, np.float32)
        m[axis] = h
        return f, c-m, c+m

    @staticmethod
    def hoop(c, R, r, rot=None, squash=1.0):
        c = np.array(c, np.float32)

        def f(p):
            q = _rot(p-c, rot)
            a = np.sqrt(q[..., 0]**2+(q[..., 1]/squash)**2)-R
            return np.sqrt(a*a+q[..., 2]**2)-r
        return f, c-R-r, c+R+r

    def add(self, shape, color, k=None):
        return self._add(*shape, color, k)

    def cut(self, shape, color=None, k=.04):
        return self._add(*shape, color, k, True)

    def dab(self, shape, color, soft=.02):
        """모양은 그대로 두고 그 자리만 칠한다."""
        self.dabs.append((shape[0], lin(color), soft))
        self.dkinds.append(self.kind)
        return self

    def bake(self, step=.035, m=None, edge=.018, warp=None):
        """껍질을 뜬다. warp(p)는 다 빚은 뒤 통째로 휘거나 부풀리는 함수."""
        if ONLY0[0] and STAGE[0] > 0:
            return shell(np.zeros((3, 3), np.float32), np.array([[0, 1, 2]]), np.zeros((3, 3), np.float32), glaze())
        step = step*FINE[0]
        lo = np.min([b[0] for b in self.box], 0)-.12
        hi = np.max([b[1] for b in self.box], 0)+.12
        n = np.maximum(((hi-lo)/step).astype(int)+2, 4)
        ax = [lo[i]+step*np.arange(n[i], dtype=np.float32) for i in range(3)]
        vol = np.full(n, 1.0, np.float32)
        for f, _, k, cut, a, b in self.ops:
            pad = max(k, 0)+step*2.5+self.wob*2
            I = [slice(int(np.searchsorted(ax[i], a[i]-pad)), int(np.searchsorted(ax[i], b[i]+pad))) for i in range(3)]
            X, Y, Z = np.meshgrid(ax[0][I[0]], ax[1][I[1]], ax[2][I[2]], indexing='ij', copy=False)
            if not X.size:
                continue
            e = f(np.stack([X, Y, Z], -1)).astype(np.float32)
            v = vol[I[0], I[1], I[2]]
            vol[I[0], I[1], I[2]] = -smin(-v, e, k) if cut else smin(v, e, k)
        if self.wob:
            q = [a*2.6 for a in ax]
            t = self.seed*1.7
            for i in range(n[0]):
                y, z = q[1][:, None], q[2][None, :]
                vol[i] += self.wob*(np.sin(q[0][i]+1.3*np.sin(y*1.1+t)+t)*np.sin(y*1.2+t*2)+.6*np.sin(z*1.9+q[0][i]*.8+t))
        lo_, hi_ = float(vol.min()), float(vol.max())             # 칸보다 가는 살은 가장 깊은 곳을 겉으로 삼는다
        v, f, _, _ = marching_cubes(vol, 0.0 if lo_ < 0 < hi_ else lo_+.08*(hi_-lo_), spacing=(step,)*3)
        v = (v+lo).astype(np.float32)
        best = np.full(len(v), 9.0, np.float32)                  # 가장 가까운 두 부품의 색을 붓 폭만큼 섞는다
        tint = np.zeros((len(v), 3), np.float32)
        wsum = np.zeros(len(v), np.float32)
        part = np.zeros(len(v), np.int32)
        for i, (g, c, k, cut, a, b) in enumerate(self.ops):
            if cut:
                continue
            on = np.nonzero(((v > a-.12) & (v < b+.12)).all(1))[0]
            if not len(on):
                continue
            e = g(v[on])
            old = best[on]
            new = np.minimum(old, e)
            part[on[e < old]] = i
            keep = np.exp((new-old)/edge)
            w = np.exp(-(e-new)/edge)
            tint[on] = tint[on]*keep[:, None]+c*w[:, None]
            wsum[on] = wsum[on]*keep+w
            best[on] = new
        tint /= np.maximum(wsum, 1e-6)[:, None]
        kinds = list(self.kinds)
        if m is not None and m.name.split('.')[0] == 'toy':      # 재질을 적지 않은 갈색 부품은 나무로 본다
            wood = KINDS.index('wood')
            kinds = [wood if q < 0 and o[1] is not None and woody(o[1]) else q for q, o in zip(kinds, self.ops)]
        kind = np.array(kinds, np.int32)[part] if len(set(kinds+self.dkinds)-{-1}) else None
        for (g, c, s), dk in zip(self.dabs, self.dkinds):
            a = np.clip(.5-g(v)/(2*s), 0, 1)[:, None]
            if kind is not None and dk >= 0:
                kind[a[:, 0] > .5] = dk
            a = a*a*(3-2*a)
            tint = tint*(1-a)+c*a
        for f_ in self.fx:
            tint = np.asarray(f_(v, tint, part), np.float32)
        if warp:
            v = np.asarray(warp(v), np.float32)
        return shell(v, f[:, ::-1], tint, m or glaze(), part, kind)


def woody(c):
    """나무 빛깔인가(선형 색)."""
    r, g, b = (float(q) for q in c)
    return r > g > b and r < .66 and (r-b)/r > .55 and .165 < (g-b)/max(r-b, 1e-6) < .66


# ------------------------------------------------------------------ 땅과 물: 높이로 빚는 판
def inside(x, y, inset=.36):
    """둥근 칸 안쪽이면 음수."""
    a, b, r = W/2-inset, D/2-inset*1.28, 1.0-inset*.5
    qx, qy = np.abs(x)-(a-r), np.abs(y)-(b-r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))+np.minimum(np.maximum(qx, qy), 0)-r


def poly(x, y, pts):
    """닫힌 윤곽까지의 거리. 안쪽이 음수."""
    d = np.full(x.shape, 1e9, np.float32)
    s = np.ones(x.shape, np.float32)
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i-1]
        ex, ey, wx, wy = bx-ax, by-ay, x-ax, y-ay
        t = np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey), 0, 1)
        d = np.minimum(d, (wx-ex*t)**2+(wy-ey*t)**2)
        c1, c2, c3 = y >= ay, y < by, ex*wy > ey*wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s*np.sqrt(d)


def rounded_line(pts, n=10, closed=True):
    """꺾인 점들을 부드러운 곡선으로(캣멀롬)."""
    P = [np.array(p, float) for p in pts]
    out = []
    m = len(P)
    for i in range(m if closed else m-1):
        g = (lambda j: P[j % m]) if closed else (lambda j: P[max(0, min(m-1, j))])
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed:
        out.append(P[-1])
    return [tuple(q) for q in out]


def near(x, y, line, closed=False):
    """선까지의 거리와, 그 자리가 선의 어디쯤인지(0~길이)."""
    d, at, L = np.full(x.shape, 1e9), np.zeros(x.shape), 0.0
    n = len(line)
    for i in range(n if closed else n-1):
        (ax, ay), (bx, by) = line[i], line[(i+1) % n]
        ex, ey = bx-ax, by-ay
        ln = math.hypot(ex, ey) or 1e-6
        t = np.clip(((x-ax)*ex+(y-ay)*ey)/(ln*ln), 0, 1)
        e = np.hypot(x-ax-ex*t, y-ay-ey*t)
        k = e < d
        d = np.where(k, e, d)
        at = np.where(k, L+t*ln, at)
        L += ln
    return d, at


def field(fz, fc, m, step=.045, inset=.3, keep=None):
    """칸 안쪽을 덮는 높이판. fz(x,y)는 높이, fc(x,y,z)는 색."""
    xs = np.arange(-W/2+.1, W/2-.1, step, dtype=np.float32)
    ys = np.arange(-D/2+.1, D/2-.1, step, dtype=np.float32)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    e = inside(X, Y, inset)
    # 테두리 밖의 점은 안쪽 선으로 끌어당긴다
    for _ in range(3):
        gx, gy = (inside(X+.01, Y, inset)-e)/.01, (inside(X, Y+.01, inset)-e)/.01
        X, Y = X-gx*np.maximum(e, 0), Y-gy*np.maximum(e, 0)
        e = inside(X, Y, inset)
    Zv = fz(X, Y)-.10*np.clip((.03+inside(X, Y, .30))/.10, 0, 1)      # 가장자리는 테두리 밑으로 묻는다
    ok = np.ones(X.shape, bool) if keep is None else keep(X, Y)
    idx = np.arange(X.size).reshape(X.shape)
    q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)
    kk = ok[:-1, :-1] | ok[1:, :-1] | ok[1:, 1:] | ok[:-1, 1:]
    q = q[kk]
    co = np.stack([X, Y, Zv], -1).reshape(-1, 3)
    return shell(co, q.reshape(-1, 4), fc(X, Y, Zv).reshape(-1, 3), m)


def nod(ob, z0, a, w=.10):
    """목 위쪽만 뒤로 젖혀 얼굴이 내려다보는 사람을 향하게 한다."""
    me = ob.data
    n = len(me.vertices)
    p = np.empty(n*3, np.float32)
    me.vertices.foreach_get('co', p)
    p = p.reshape(-1, 3)
    t = np.clip((p[:, 2]-z0+w)/(2*w), 0, 1)
    t = a*t*t*(3-2*t)
    y, z = p[:, 1].copy(), p[:, 2]-z0
    p[:, 1], p[:, 2] = y*np.cos(t)+z*np.sin(t), z0-y*np.sin(t)+z*np.cos(t)
    me.vertices.foreach_set('co', p.ravel())
    me.update()
    return ob


def blend(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a*(1-t)+b*t


def waves2(x, y, s=1.0, seed=0.0):
    """결이 되풀이되지 않는 부드러운 얼룩, -1~1."""
    return (np.sin(x*1.3*s+seed+1.7*np.sin(y*.9*s+seed*1.3))+np.sin(y*1.7*s-seed+1.4*np.sin(x*.8*s+2+seed)))/2


# ------------------------------------------------------------------ 받침: 해돋이빛 도자기
def base(depth_px, crown=False, side=('#f9825f', '#ffb27a'), lip='#fff6e6', wave='#fff6e6', name=None, deco='wave'):
    """마카롱처럼 볼록한 받침. 앞면에 흰 물결을 도드라지게 짜 올렸다."""
    H = depth_px/ZP
    n = 220
    prof = []                                                    # (높이, 안으로 들어간 만큼, 색)
    c0, c1, cl = lin(side[0]), lin(side[1]), lin('#d9a62e' if crown else lip)
    dark = c0*.62
    for t in np.linspace(0, 1, 26):                              # 볼록한 옆면
        z = -H+(H-.34)*t
        prof.append((z, .30*(1-math.sin(pi*(.06+.88*t))**.45)-.02, c0*(1-t)+c1*t if t > .03 else dark))
    prof.append((-.33, .10, dark*.8))
    for a in np.linspace(-pi/2, pi/2+.5, 16):                    # 도톰한 입술
        prof.append((-.14+.17*math.sin(a), .10-.13*math.cos(a), cl))
    prof += [(-.04, .30, cl), (-.16, .33, cl*.8)]
    vs, cs = [], []
    for z, ins, c in prof:
        ring = kit.rounded(W-2*ins, D-2*ins*1.28, max(.3, 1.0-ins*.5), n//4-1)
        vs += [(x, y, z) for x, y in ring]
        cs += [c]*len(ring)
    k = len(ring)
    fs = [(j*k+i, j*k+(i+1) % k, (j+1)*k+(i+1) % k, (j+1)*k+i) for j in range(len(prof)-1) for i in range(k)]
    lipk = KINDS.index('gold' if crown else 'wood')              # 옆면은 짙은 유약, 테두리는 나무(다 지은 칸은 금)
    kd = np.repeat([lipk if c is cl else KINDS.index('glaze') for _, _, c in prof], k)
    shell(np.array(vs, np.float32), np.array(fs), np.array(cs), glaze('base', .28, .7, .1, bump=.05, bscale=2.4, dirt=.3), None, kd)
    # 앞면: 도톰한 물결 무늬와 이름표
    zc, h = (-H-.34)/2-.01, (H-.42)
    r = min(.50, h*.30)
    g = Clay(.03, .004, 3)
    m = max(1, int(round((4.42-1.62)/(r*2.0))))
    xs = [q*(1.62+r+i*(4.42-1.62-2*r)/max(1, m-1)) for q in (-1, 1) for i in range(m)]
    if not name:
        m = max(2, int(round(8.7/(r*2.0))))
        xs = [-4.35+r+i*(8.7-2*r)/(m-1) for i in range(m)]
    if deco == 'flower':                                         # 꽃담 무늬
        q = Clay(.02, .003, 4)
        for i in range(9):
            x = -4.0+i*1.0
            for k in range(5):
                a = pi/2+k*2*pi/5
                q.add(Clay.ell((x+.175*math.cos(a), -D/2-.02, zc+.175*math.sin(a)), (.135, .07, .135)), wave)
            q.add(Clay.ell((x, -D/2-.08, zc), (.105, .06, .105)), '#ffd25c', .005)
        q.bake(.026, glaze('icing', .3, .6, .2, bump=.04))
        xs = []
    for x in xs:
        for R, t in ((r*.90, .098), (r*.36, .088)):
            pts = [(x+R*math.cos(a), -D/2-.0, zc-r*.45+R*math.sin(a)) for a in np.linspace(.05, pi-.05, 11)]
            g.add(Clay.rope(pts, t), wave)
    if xs:
        g.bake(.030, glaze('icing', .3, .6, .2, bump=.04))
    if name:
        p = Clay(.02, .004, 5)
        p.add(Clay.brick((0, -D/2+.02, zc), (1.42, .16, min(.74, h*.44)), .16), '#ffd25c' if crown else wave)
        p.bake(.032, glaze('icing', .3, .6, .2, bump=.04))
        cu = bpy.data.curves.new('이름', 'FONT')
        cu.body = name
        cu.font = bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', check_existing=True)
        cu.size, cu.extrude, cu.bevel_depth, cu.bevel_resolution = min(2.2, h*1.45), .055, .018, 3
        cu.offset = -.012
        cu.align_x, cu.align_y, cu.space_character = 'CENTER', 'CENTER', 1.12
        ob = bpy.data.objects.new('이름', cu)
        bpy.context.scene.collection.objects.link(ob)
        ob.location, ob.rotation_euler = (0, -D/2-.17, zc+.20), (pi/2, 0, 0)
        cu.materials.append(kit.mat('#c4553d', .3, vary=.03, coat=.5, edge=0, dirt=.2))
