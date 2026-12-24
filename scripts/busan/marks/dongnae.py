"""26 동래읍성 북문: 화강암 성벽에 낸 작은 무지개문, 벽돌 여장 위의 단층 문루, 앞을 감싸는 옹성, 뒤 언덕의 북장대."""
from fine import *
from kit import MATS

NEW, OLD = ('#c6c6c8', '#b9b9bc', '#d2d2d1', '#adb0b5'), ('#8d8b87', '#7f7d7a', '#9c9a96')
WH = 2.25                                       # 성벽 높이
FY = .55                                        # 문이 난 벽의 앞면


# ------------------------------------------------------------------ 돌
def stones(cols=NEW+OLD):
    """돌마다 빛깔이 다르고, 얼룩과 물때가 낀 화강암."""
    key = ('stones', cols)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat('stones', .92, .25)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    n = len(cols)
    col = ramp(nt, geo.outputs['Random Per Island'], *[(i/(n-1), c) for i, c in enumerate(cols)])
    P = coords(nt)
    col = mixc(nt, 1.0, col, ramp(nt, noise_node(nt, P, 3.1, 7, .3), (.30, (.70, .70, .68)), (.52, (1, 1, 1)), (.72, (1.16, 1.15, 1.12))), 'MULTIPLY')
    spk = ramp(nt, noise_node(nt, P, 38, 2), (.36, (.80, .80, .80)), (.55, (1.05, 1.05, 1.05)))   # 화강암의 잔점
    col = mixc(nt, 1.0, col, spk, 'MULTIPLY')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(P, sp.inputs[0])
    damp = ramp(nt, sp.outputs[2], (.0, (.80, .82, .75)), (.5, (1, 1, 1)))                        # 발치의 이끼빛
    col = mixc(nt, 1.0, col, damp, 'MULTIPLY')
    nt.links.new(aged(nt, col, .42, .72, .3), b.inputs['Base Color'])
    bumped(nt, b, noise_node(nt, P, 15, 5), .55, .045)
    MATS[key] = m
    return m


def wall_face(path, z0, ztop, seed=1, skip=None, rows=None, mean=.40, out=0.0, thick=.12, cols=NEW+('#a5a5a3',), old=0.0):
    """path(s)->(x,y), 길이 L인 곧거나 굽은 벽에 크기가 제각각인 다듬돌을 쌓는다.
    skip(s,z)가 참이면 비운다. path는 (함수, 길이)."""
    fn, L = path
    rr = random.Random(seed)
    m, dk = stones(cols), stones(OLD+('#94918c',))
    H = ztop-z0
    R = rows or max(2, round(H/.27))
    hs = [rr.uniform(.8, 1.2) for _ in range(R)]
    k = H/sum(hs)
    z = z0
    with Bits(.018) as b:
        for j, h in enumerate(hs):
            h *= k
            s = -rr.uniform(0, mean)
            while s < L-.02:
                w = mean*rr.choice((.62, .8, 1, 1.1, 1.35, 1.6))*(1.15 if j < 2 else 1)
                a, c = max(0, s), min(L, s+w)
                if L-c < .12:
                    c = L
                s = s+w if c < L else L+1
                if c-a < .07:
                    continue
                # 비우는 자리를 만나면 잘라 붙인다
                segs = [(a, c)]
                if skip:
                    N = 14
                    ok = [not skip(a+(c-a)*(i+.5)/N, z+h/2) for i in range(N)]
                    segs, st = [], None
                    for i, o in enumerate(ok+[False]):
                        if o and st is None:
                            st = i
                        if not o and st is not None:
                            segs.append((a+(c-a)*st/N, a+(c-a)*i/N))
                            st = None
                for a1, c1 in segs:
                    if c1-a1 < .05:
                        continue
                    p, q = Vector(fn(a1)), Vector(fn(c1))
                    d = q-p
                    mid = (p+q)/2
                    n = Vector((d.y, -d.x)).normalized()
                    push = rr.uniform(-.012, .022)+out
                    patch = noise.noise(Vector((mid.x*.75+seed, mid.y*.75, z*.9)))+(.16 if z < z0+H*.3 else 0)+old*.6+rr.uniform(-.16, .16)   # 옛 돌은 옛 돌끼리 무리 지어 남아 있다
                    mm = dk if patch > .16 else m
                    b.box(mid.x+n.x*(push-thick/2), mid.y+n.y*(push-thick/2), z+.009, d.length-.018, thick, h-.018, mm, rz=math.atan2(d.y, d.x))
            z += h


def line(a, b):
    a, b = Vector(a), Vector(b)
    L = (b-a).length
    return (lambda s: tuple(a+(b-a)*(s/L)), L)


def arc(cx, cy, r, a0, a1, ry=None):
    """각도 a0→a1(라디안)로 도는 활 모양 길. 바깥이 앞쪽이 되게 방향을 고른다."""
    ry = ry or r
    N = 200
    P = [Vector((cx+r*math.cos(a0+(a1-a0)*i/N), cy+ry*math.sin(a0+(a1-a0)*i/N))) for i in range(N+1)]
    S = [0]
    for p, q in zip(P, P[1:]):
        S.append(S[-1]+(q-p).length)

    def f(s):
        s = max(0, min(S[-1], s))
        lo, hi = 0, N
        while hi-lo > 1:
            m = (lo+hi)//2
            lo, hi = (m, hi) if S[m] <= s else (lo, m)
        t = (s-S[lo])/max(1e-6, S[lo+1]-S[lo])
        return tuple(P[lo].lerp(P[lo+1], t))
    return (f, S[-1])


def offset(path, d):
    fn, L = path

    def f(s):
        e = .01
        p, q = Vector(fn(max(0, s-e))), Vector(fn(min(L, s+e)))
        t = (q-p).normalized()
        c = Vector(fn(s))
        return (c.x+t.y*d, c.y-t.x*d)
    return (f, L)


def ribbon(path, w0, w1, z, h, m, n=60, a=0.0, b=1.0, bev=.02):
    """길을 따라가는 띠. w0~w1은 바깥(+)·안쪽(-) 폭."""
    fn, L = path
    o, i_ = offset(path, w1), offset(path, w0)
    n = max(1, n)
    vs = []
    for k in range(n+1):
        s = L*(a+(b-a)*k/n)
        p, q = o[0](s), i_[0](s)
        zz = z(s) if callable(z) else z
        hh = h(s) if callable(h) else h
        vs += [(*p, zz), (*q, zz), (*q, zz+hh), (*p, zz+hh)]
    fs = []
    for k in range(n):
        u, v = 4*k, 4*k+4
        fs += [(u+j, u+(j+1) % 4, v+(j+1) % 4, v+j) for j in range(4)]
    fs += [(0, 1, 2, 3), (4*n+3, 4*n+2, 4*n+1, 4*n)]
    ob = mesh(vs, fs, m)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return bevel(ob, bev, 1) if bev else ob


def parapet(path, z, h=.46, t=.20, seed=1, holes=True, step=.30):
    """짙은 회색 벽돌 여장: 흰 줄눈, 네모난 총구멍, 돌 갓."""
    rr = random.Random(seed)
    fn, L = path
    cols = [mat(c, .85, vary=.12, scale=5, edge=.18, dirt=.35) for c in ('#5b5f66', '#6a6d72', '#4e5259', '#74746f')]
    mo = mat('#f1ede4', .9, vary=.05, edge=0, dirt=.15)
    dark = mat('#20242a', .9, vary=0, edge=0)
    ribbon(path, -t/2+.012, t/2-.012, z, h, mo, max(4, int(L/.12)), bev=0)
    rows = 5 if h > .35 else 4
    rh = h/rows
    hole = [s for s in [step*2*(i+.6) for i in range(int(L/(step*2)))] if s < L-.15]
    with Bits(.0) as b:
        for d in (t/2, -t/2):
            f2 = offset(path, d)[0]
            for j in range(rows):
                bw = .20
                s = -(bw/2 if j % 2 else 0)
                while s < L:
                    a, c = max(0, s)+.013, min(L, s+bw)-.013
                    s += bw
                    if c-a < .02 or (holes and j in (1, 2) and any(abs((a+c)/2-q) < .075 for q in hole)):
                        continue
                    p, q = Vector(f2(a)), Vector(f2(c))
                    m = (p+q)/2
                    b.box(m.x, m.y, z+j*rh+.012, (q-p).length, .03, rh-.024, rr.choice(cols), rz=math.atan2((q-p).y, (q-p).x))
        if holes:
            for q in hole:
                for d in (t/2+.002, -t/2-.002):
                    p, e = Vector(offset(path, d)[0](q-.01)), Vector(offset(path, d)[0](q+.01))
                    b.box((p.x+e.x)/2, (p.y+e.y)/2, z+rh+.012, .13, .036, 2*rh-.024, dark, rz=math.atan2((e-p).y, (e-p).x))
    ribbon(path, -t/2-.045, t/2+.045, z+h, .055, mat('#8a8c8e', .9, vary=.2, scale=5, bump=.4), max(4, int(L/.12)))


def merlon(x, y, z, w, rz, h=.52, d=.30, seed=1):
    """흰 화강암 여장 한 타: 네모돌을 쌓고 양쪽으로 비탈진 갓을 얹는다. 총안 셋."""
    m = [mat(c, .85, vary=.07, scale=6, bump=.25, bscale=24, edge=.3, dirt=.5) for c in ('#d6d5d1', '#cbcbc8', '#dddcd7')]
    cap = mat('#dedcd7', .8, vary=.06, scale=5, edge=.35, dirt=.45)
    dk = mat('#2a2f36', .9, vary=0, edge=0)
    rr = random.Random(seed)
    with group(at(x, y, z, rz)):
        with Bits(.010) as b:
            rows = 4
            for j in range(rows):
                k = 3
                off = (.5 if j % 2 else 0)/k
                e = [0]+[i/k+off for i in range(k+1) if 0 < i/k+off < 1]+[1]
                for a, c in zip(e, e[1:]):
                    b.box(-w/2+w*(a+c)/2, 0, h*j/rows, w*(c-a)-.012, d, h/rows-.010, rr.choice(m))
        with Bits(0) as b:
            for i, (dx, zz) in enumerate(((-.29, .34), (0, .50), (.29, .34))):
                for s in (-1, 1):
                    b.box(dx*w, s*(d/2+.004), h*zz, .046, .022, .052 if i != 1 else .095, dk)
        vs = []
        o = .045
        for sx in (-1, 1):
            X = sx*(w/2+o)
            vs += [(X, -d/2-o, h), (X, d/2+o, h), (X, d/2+o, h+.05), (X, 0, h+.17), (X, -d/2-o, h+.05)]
        bevel(mesh(vs, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9)], cap), .01, 1)


# ------------------------------------------------------------------ 지붕: 팔작
def paljak(x, y, z, w, d, h, over=.5, lift=.30, sag=.12, r=.05, tile='#5c626c', ridge='#efece4', board='#8f3a2c', vt=.42, plan=.12, bold=1.0, inset=.13):
    """팔작지붕. 네 귀가 들리고 합각이 서며, 흰 회를 바른 두툼한 마루가 흐른다."""
    W2, D2 = w/2+over, d/2+over
    gx = W2-D2*vt*1.02
    prof = lambda v: h*(.62*v+.38*v*v)
    crv = lambda u: abs(u)**2.7
    half = lambda v: W2+(gx-W2)*min(1, v/vt)

    def front(s):
        def f(u, v):
            k = max(0, 1-v/vt)
            return (x+u*(half(v)+plan*crv(u)*k), y-s*(D2+plan*crv(u))*(1-v), z+prof(v)+lift*crv(u)*k**1.3+sag*abs(u)**2.2*max(0, (v-vt)/(1-vt)))
        return f

    def side(s):
        def f(u, v):
            t = v*vt
            k = 1-v
            return (x+s*(W2+plan*crv(u)*k+(gx-W2)*v), y+u*(D2+plan*crv(u)*k)*(1-t), z+prof(t)+lift*crv(u)*k**1.3)
        return f
    base = mat('#454a52', .85, vary=.25, edge=.1, bump=.3)
    n = int(2*W2/(r*3.6))
    for s in (1, -1):
        f = front(s)
        surface(f, 34, 14, base, .04, uv=(-1, 1, 0, 1))
        tiled(lambda X, v, f=f: f(max(-1, min(1, X/half(v))), v), [(-1+2*(i+.5)/n)*W2 for i in range(n)], 10, r, tile,
              vmax=lambda X: 1 if abs(X) < gx-.05 else max(0, vt*(W2-abs(X))/(W2-gx)-.02), ends=s > 0)
        g = side(s)
        surface(g, 18, 7, base, .04, uv=(-1, 1, 0, 1))
        m = int(2*D2/(r*3.6))
        tiled(lambda Y, v, g=g: g(max(-1, min(1, Y/(D2*(1-v*vt)))), v), [(-1+2*(i+.5)/m)*D2 for i in range(m)], 6, r, tile,
              vmax=lambda Y: max(0, min(1, (1-abs(Y)/D2)/vt-.03)))
        X = x+s*(gx-inset)                                       # 합각
        yb, zb = D2*(1-vt), z+prof(vt)-.02
        K = 10
        top = [(X, y+yb*(2*i/K-1), z+prof(1-(1-vt)*abs(2*i/K-1))+sag*max(0, 1-abs(2*i/K-1))-.03) for i in range(K+1)]
        mesh([(X, y-yb, zb)]+top+[(X, y+yb, zb)], [tuple(range(K+3))], mat(board, .75, vary=.14))
        with Bits(0) as b:                                       # 합각의 널띠와 둥근 무늬
            for i in range(1, K):
                p = top[i]
                b.cyl((X+s*.012, p[1], zb), (X+s*.012, p[1], p[2]-.03), .012, mat('#6d2c22', .7, vary=.1), n=4)
        beam((X+s*.01, y, zb+(top[K//2][2]-zb)*.42), (X+s*.05, y, zb+(top[K//2][2]-zb)*.42), min(.15, yb*.26), mat('#f3ecd9', .7, vary=.04), n=16)
        for t in (1, -1):
            ff = front(t)
            q = .062*bold
            ridge_line([Vector(ff(s, v))+Vector((0, 0, .05)) for v in [vt*(-.01+1.06*k/7) for k in range(8)]], q, ridge, tile, ends=False)          # 추녀마루
            e = Vector(ff(s, 0))
            with Bits(.008) as b:                                # 귀 끝의 망와
                b.box(e.x-s*.02, e.y, e.z+.05, .13, .13, .15*bold, mat(tile, .7, vary=.2, edge=.45), rz=s*t*pi/4)
            ridge_line([Vector(ff(s*.985, v))+Vector((0, 0, .06)) for v in [vt+(1-vt)*k/5 for k in range(6)]], q*1.08, ridge, tile, ends=False)     # 내림마루
            e = Vector(ff(s*.985, vt))
            ball(e.x, e.y-t*.03, e.z+.13, .075*bold, mat(tile, .7, vary=.2, edge=.45), sub=2)
    f = front(1)
    ridge_line([Vector(f(u, 1))+Vector((0, 0, .09)) for u in [-1.0+2.0*i/14 for i in range(15)]], .112*bold, ridge, tile)
    for s in (-1, 1):
        p = Vector(f(s, 1))
        with Bits(.01) as b:
            b.box(p.x-s*.03, p.y, p.z+.16*bold, .15, .14, .20, mat(tile, .7, vary=.2, edge=.45), ry=s*.25)
    eave_ends(lambda u: f(u, 0), W2, True)
    g = side(1)
    grn, wht = mat('#2f7a62', .65, vary=.1, edge=.35), mat('#f4efdf', .6, vary=0, edge=0, dirt=.2)
    with Bits(0) as b:
        k = int(2*D2/.17)
        for i in range(k+1):
            p = Vector(g(-.97+1.94*i/k, 0))
            b.box(p.x-.14, p.y, p.z-.13, .36, .085, .085, grn)
            b.box(p.x+.045, p.y, p.z-.12, .012, .05, .05, wht)
    # 처마 속: 지붕 밑이 비어 보이지 않게
    box(x, y, z+.0, w+over*.7, d+over*.7, .10, mat('#3c6f60', .8, vary=.12), .01)
    return front


# ------------------------------------------------------------------ 누각
def pavilion(x, y, z, w, d, nx, ny, hc, roof_h, over, txt=None, r=.095, brace=True, rail=None, floor_=None, bold=1.0, base='#cbc5b8', lift=.52):
    """사방이 트인 누각: 배흘림 붉은 기둥, 초록 창방과 익공, 지붕."""
    red = mat('#8c3427', .6, vary=.14, edge=.35)
    X = [x-w/2+w*i/nx for i in range(nx+1)]
    Y = [y-d/2+d*j/ny for j in range(ny+1)]
    st = mat(base, .9, vary=.15, scale=5, bump=.4)
    for i, a in enumerate(X):
        for j, c in enumerate(Y):
            if 0 < i < nx and 0 < j < ny:
                continue
            cyl(a, c, z-.02, r*1.55, .07, st, r2=r*1.3, n=14)
            cyl(a, c, z+.04, r, hc-.04, red, r2=r*.88, n=16)
            cyl(a, c, z+hc-.32, r*1.04, .05, dcol('white'), n=16)
            cyl(a, c, z+hc-.27, r*1.05, .10, dcol('green'), n=16)
    zt = z+hc
    for c, s in ((Y[0], 1), (Y[-1], -1)):
        for i in range(nx):
            beam_paint((X[i]+X[i+1])/2, c, zt-.36, w/nx-r*1.6, .13, .22)
            box((X[i]+X[i+1])/2, c, zt-.14, w/nx-r*1.6, .09, .15, mat('#b8452f', .7, vary=.1), .008)
    grn = dcol('green')
    with Bits(.008) as b:
        for a in (X[0], X[-1]):
            b.box(a, y, zt-.17, .13, d, .17, grn)
            b.box(a, y, zt-.03, .14, d, .025, dcol('ochre'))
        b.box(x, Y[0], zt, w+.34, .16, .06, dcol('red'))                    # 평방
        b.box(x, Y[-1], zt, w+.34, .16, .06, dcol('red'))
        for a in (X[0], X[-1]):
            b.box(a, y, zt, .16, d+.34, .06, dcol('red'))
        if brace:
            for i, a in enumerate(X):                                         # 익공: 기둥머리에서 앞으로 뻗은 새 날개꼴
                for c, s in ((Y[0], 1),):
                    b.box(a, c-s*.17, zt-.10, .075, .32, .10, grn)
                    b.box(a, c-s*.32, zt-.06, .065, .12, .09, dcol('teal'), rx=-.6)
                    b.box(a, c-s*.385, zt+.0, .06, .04, .07, dcol('white'), rx=-.6)
                    b.box(a, c-s*.19, zt+.03, .07, .34, .09, dcol('red'))
                    b.box(a, c-s*.35, zt+.06, .06, .05, .06, dcol('ochre'))
                    for q in (-1, 1):                                         # 기둥 옆 낙양
                        if (i > 0 or q > 0) and (i < nx or q < 0):
                            b.box(a+q*(r+.07), c, zt-.46, .14, .06, .11, dcol('teal'))
                            b.box(a+q*(r+.025), c, zt-.56, .05, .055, .10, grn)
            for i in range(nx):                                               # 화반
                a = (X[i]+X[i+1])/2
                b.box(a, Y[0]-.02, zt+.06, .20, .07, .10, dcol('ochre'), taper=.6)
                b.box(a, Y[0]-.06, zt+.075, .08, .03, .06, dcol('red'))
        b.box(x, Y[0], zt+.16, w+.5, .13, .08, grn)
        b.box(x, Y[0]-.07, zt+.20, w+.5, .012, .02, dcol('white'))
    box(x, y, zt+.02, w-.1, d-.1, .06, mat('#2c5c50', .8, vary=.1), 0)
    with Bits(.008) as b:                                                    # 도리와 익공 윗단이 앉는 자리
        b.box(x, y, zt+.06, w+.10, d+.10, .46, mat('#2f6153', .8, vary=.12))
        for a in [X[0]+(X[-1]-X[0])*i/(2*nx) for i in range(2*nx+1)]:
            b.box(a, Y[0]-.09, zt+.26, .10, .14, .09, dcol('ochre'))
            b.box(a, Y[0]-.09, zt+.35, .22, .16, .07, dcol('teal'))
    paljak(x, y, zt+lift, w, d, roof_h, over=over, bold=bold)
    if txt:
        signboard(txt, x, Y[0]-over+.02, zt-.03, 1.0, .42, size=.36, tilt=.30, frame='#1b1d20')


def pennant(x, y, z, h, ground, edge, seed=1, s=1.0, wide=.62):
    """깃발: 장대 끝의 창날과 붉은 술, 가장자리가 불꽃처럼 톱니진 삼각기."""
    rr = random.Random(seed)
    pole = mat('#8a5a36', .7, vary=.15)
    with Bits(0) as b:
        b.cyl((x, y, z), (x, y, z+h), .022, pole, .017, n=7)
        b.cyl((x, y, z+h), (x, y, z+h+.03), .035, mat('#d8a93c', .35, metal=.6, vary=0), n=8)
        b.cyl((x, y, z+h+.03), (x, y, z+h+.17), .024, mat('#cfd5da', .3, metal=.7, vary=0), .002, n=6)
        for k in range(8):
            a = k*pi/4
            b.cyl((x+.02*math.cos(a), y+.02*math.sin(a), z+h), (x+.05*math.cos(a), y+.05*math.sin(a), z+h-.12), .010, mat('#d2382b', .7, vary=.05), .004, n=4)
    W_, H = wide*s, .60*s
    ph = rr.uniform(0, 6)

    def f(u, v):                                       # u 깃대→끝, v 위→아래: 세모꼴
        half = H/2*(1-u*.96)
        return (x+.02+W_*u, y+.10*s*u*math.sin(u*5.2+ph)-.03*u, z+h-.10-H/2+(.5-v)*2*half-.10*s*u*u)
    g = mat(ground, .75, vary=.06, edge=0, dirt=.25)
    e = mat(edge, .75, vary=.06, edge=0, dirt=.25)
    surface(f, 14, 6, g, .008)
    vs, fs = [], []                                    # 톱니
    for v in (0, 1):
        for i in range(7):
            u0, u1 = i/7, (i+1)/7
            p, q = Vector(f(u0, v)), Vector(f(u1, v))
            c = Vector(f((u0+u1)/2+.05, v))+Vector((.04*s, -.005, .11*s*(1 if v == 0 else -1)))
            n = len(vs)
            vs += [p, q, c]
            fs.append((n, n+1, n+2))
    mesh(vs, fs, e)
    surface(lambda u, v: tuple(Vector(f(u*.98, v*.10))+Vector((0, -.012, 0))), 12, 1, e)
    surface(lambda u, v: tuple(Vector(f(u*.98, .9+v*.10))+Vector((0, -.012, 0))), 12, 1, e)
    ball(x+.02+W_*.28, f(.28, .5)[1]-.02, f(.28, .5)[2], .075*s, e, 1, .2, 1, sub=2)


# ------------------------------------------------------------------ 옛사람
def hanbok(x, y, z, h=.8, skirt='#d8456b', top='#ffd95a', seed=1, face=-pi/2, man=False, up=False):
    """한복: 부푼 치마와 짧은 저고리, 고름 / 도포와 갓."""
    s = h/1.6
    rr = random.Random(seed)
    sk = mat(rr.choice(SKIN), .6, vary=.03, edge=.12, dirt=.4)
    hm = mat('#231c19', .5, vary=.08, edge=.15)
    tp, st = mat(top, .75, vary=.05, edge=.2), mat(skirt, .75, vary=.06, edge=.2)
    wh = mat('#fbf7ea', .7, vary=.02, edge=.1)
    with group(at(x, y, z, face+pi/2, s)):
        if man:
            surface(lambda u, v: ((.30-.13*v+.018*math.sin(u*14*pi)*(1-v))*math.cos(2*pi*u), (.25-.11*v+.018*math.sin(u*14*pi)*(1-v))*math.sin(2*pi*u), .10+.98*v), 56, 8, tp)
            with Bits(0) as b:
                for k in (-1, 1):
                    b.box(k*.1, -.06, 0, .12, .24, .10, mat('#2a2523', .7, vary=0))
                b.cyl((0, 0, .80), (0, 0, .85), .205, mat(skirt, .6, vary=0), n=16)
                b.box(.05, -.2, .52, .035, .02, .30, mat(skirt, .6, vary=0))
        else:
            surface(lambda u, v: ((.40-.24*v**.8+.022*math.sin(u*18*pi)*(1-v))*math.cos(2*pi*u), (.36-.21*v**.8+.022*math.sin(u*18*pi)*(1-v))*math.sin(2*pi*u), .02+.88*v), 72, 8, st)
            surface(lambda u, v: ((.405-.006*v)*math.cos(2*pi*u), (.365-.006*v)*math.sin(2*pi*u), .03+.055*v), 40, 1, mat('#f4d27a', .6, vary=0, edge=0))
        with Bits(0) as b:
            b.cyl((0, 0, .84), (0, 0, 1.18), .175, tp, .19, 14)
            b.cyl((0, 0, 1.18), (0, 0, 1.27), .19, tp, .08, 14)
            for k in (-1, 1):                                    # 넓은 소매
                a, m, e = Vector((k*.18, 0, 1.16)), Vector((k*.33, -.05, .96)), Vector((k*.13, -.27, .92))
                if up and k > 0:
                    m, e = Vector((.36, -.04, 1.2)), Vector((.40, -.12, 1.55))
                b.cyl(a, m, .075, tp, .095)
                b.cyl(m, e, .095, tp, .10)
                d = (e-m).normalized()
                b.cyl(e-d*.02, e+d*.035, .102, wh, .098)
                b.cyl(e, e+d*.10, .05, sk, .04)
            b.box(-.05, -.185, 1.10, .16, .03, .035, wh, ry=.7)       # 동정
            b.box(.05, -.185, 1.10, .16, .03, .035, wh, ry=-.7)
            rb = mat(skirt if not man else '#fbf7ea', .6, vary=0)
            b.box(.03, -.21, .74, .04, .02, .32, rb, ry=.08)          # 고름
            b.box(-.03, -.21, .82, .035, .02, .24, rb, ry=-.12)
        H = 1.44
        ball(0, -.01, H, .185, sk, .94, .92, 1.05, sub=3)
        ball(0, .03, H+.035, .195, hm, 1, .97, 1.0, sub=3)
        for k in (-1, 1):
            ball(k*.072, -.175, H-.01, .021, mat('#241d1b', .4, vary=0, edge=0, dirt=0), sub=1)
        if man:                                                   # 갓
            g = mat('#1d1f24', .45, vary=.05, edge=.5)
            cyl(0, 0, H+.10, .40, .022, g, n=30)
            cyl(0, 0, H+.11, .165, .24, g, r2=.135, n=20)
            with Bits(0) as b:
                for k in (-1, 1):
                    b.cyl((k*.16, -.04, H+.1), (k*.05, -.12, H-.24), .010, g, n=4)
        else:
            ball(0, .20, H-.02, .085, hm, 1.1, .9, .9, sub=2)       # 쪽
            beam((-.15, .22, H-.0), (.15, .22, H+.01), .015, mat('#e8b93f', .3, metal=.6, vary=0))


def guard(x, y, z, h=.86, seed=1, face=-pi/2, coat='#2b59a8'):
    """창을 든 수문군: 푸른 철릭, 붉은 띠, 붉은 술의 전립."""
    hanbok(x, y, z, h, '#d2382b', coat, seed, face, True)
    s = h/1.6
    with group(at(x, y, z, face+pi/2, s)):
        r = mat('#d2382b', .6, vary=0)
        ball(0, 0, 1.80, .06, r, 1.2, 1.2, .8, sub=2)
        with Bits(0) as b:
            b.cyl((.30, -.24, 0), (.30, -.24, 2.35), .022, mat('#7a4426', .7, vary=.1), n=6)
            b.cyl((.30, -.24, 2.33), (.30, -.24, 2.66), .05, mat('#d5dade', .3, metal=.7, vary=0), .004, n=5)
            b.cyl((.30, -.24, 2.30), (.30, -.24, 2.14), .05, r, .085, n=8)
            b.box(0, -.19, .86, .30, .06, .20, mat('#1d2c4e', .6, vary=.05))


def drum(x, y, z, s=1.0, rz=0.0):
    """큰북: 태극 무늬 북면, 붉은 통, 받침틀."""
    wood = mat('#7d3222', .6, vary=.14, edge=.35)
    red, gold = mat('#c22f26', .5, vary=.06, edge=.3), mat('#e9b445', .4, metal=.5, vary=.05)
    skin = mat('#f6ead0', .6, vary=.06, edge=.1)
    with group(at(x, y, z, rz, s)):
        with Bits(.012) as b:
            for k in (-1, 1):
                b.box(k*.78, 0, 0, .14, .14, 1.62, wood)
                b.box(k*.78, 0, 0, .20, .95, .12, wood)
                for q in (-1, 1):
                    b.box(k*.78, q*.24, .10, .09, .09, .55, wood, rx=q*.55)
                b.box(k*.78, 0, 1.62, .20, .20, .06, gold)
            b.box(0, 0, 1.40, 1.95, .13, .15, wood)
            b.box(0, 0, .30, 1.5, .10, .10, wood)
            for k in (-1, 1):
                b.box(k*1.0, 0, 1.44, .12, .13, .16, gold, ry=k*.4)
        c = Vector((0, 0, .90))
        N = 40
        prof = [(-.34, .50), (-.30, .535), (-.15, .585), (0, .60), (.15, .585), (.30, .535), (.34, .50)]
        surface(lambda u, v: ((lambda i: (prof[i][1]*math.cos(2*pi*u), prof[i][0], c.z+prof[i][1]*math.sin(2*pi*u)))(min(6, round(v*6)))), N, 6, red)
        for k in (-1, 1):
            beam((0, k*.34, c.z), (0, k*.352, c.z), .50, skin, n=N)
        with Bits(0) as b:
            for i in range(30):
                a = 2*pi*i/30
                for q in (-.325, .325):
                    b.cyl((.505*math.cos(a), q, c.z+.505*math.sin(a)), (.535*math.cos(a), q*1.03, c.z+.535*math.sin(a)), .020, gold, n=6)
            for i in range(10):                                  # 통의 단청 무늬
                a = 2*pi*i/10
                b.box(.59*math.cos(a), 0, c.z+.59*math.sin(a)-.05, .05, .20, .10, dcol(('green', 'ochre')[i % 2]), ry=-a)
        # 태극
        R_ = .30
        Y = -.358
        for sgn, col in ((1, '#d2382b'), (-1, '#2458a8')):
            pts = [(R_*math.cos(a*pi/24), R_*math.sin(a*pi/24)*sgn) for a in range(25)]
            pts += [(-R_/2+R_/2*math.cos(pi+a*pi/12), R_/2*math.sin(pi+a*pi/12)*-1*1) for a in range(1, 12)] if sgn > 0 else [(-R_/2-R_/2*math.cos(a*pi/12), R_/2*math.sin(a*pi/12)) for a in range(1, 12)]
            pts += [(R_/2-R_/2*math.cos(a*pi/12), -R_/2*math.sin(a*pi/12)) for a in range(0, 12)]
            vs = [(p*.96+q*.28*0, Y, c.z+q) for p, q in pts]
            mesh(vs, [tuple(range(len(vs)))], mat(col, .55, vary=.03, edge=0, dirt=.2))
        cyl(-.06, -.62, 0, .30, .16, wood, n=8)
        # 북채
        with Bits(0) as b:
            b.cyl((.34, -.78, .75), (.10, -.50, 1.0), .022, mat('#e8d3a6', .6, vary=.05), n=6)


def lantern_row(a, b, n=7, sag=.2, r=.12):
    """청사초롱: 붉은 몸에 푸른 아랫단."""
    A, B = Vector(a), Vector(b)
    P = lambda t: A.lerp(B, t)-Vector((0, 0, sag*4*t*(1-t)))
    tube([tuple(P(k/16)) for k in range(17)], .012, mat('#4b3a2c', .7, vary=0), smooth=False)
    rd, bl, gd = mat('#ff4a3a', .5, vary=0, glow=1.6), mat('#2f7be8', .5, vary=0, glow=1.2), mat('#f0c050', .5, vary=0)
    for i in range(n):
        p = P((i+.5)/n)
        z = p.z-.05
        prof = [(0, .55), (.12, .92), (.35, 1.0), (.62, 1.0)]
        for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
            cyl(p.x, p.y, z-r*2.2*h1, r*r1, r*2.2*(h1-h0), rd, r2=r*r0, n=12)
        cyl(p.x, p.y, z-r*2.2, r*.80, r*2.2*.38, bl, r2=r*1.0, n=12)
        cyl(p.x, p.y, z-.01, r*.5, .03, gd, n=10)
        cyl(p.x, p.y, z-r*2.2-.02, r*.7, .025, gd, n=10)
        cyl(p.x, p.y, z-r*2.2-.13, r*.10, .12, mat('#f6d978', .6, vary=0), r2=r*.03, n=6)


# ------------------------------------------------------------------ 북문
def gate():
    core = mat('#77746d', .95, vary=.15)
    gx = .35
    # 성벽 몸통
    aw, sp = .46, .80                                    # 문 반폭, 홍예가 시작하는 높이
    inside = lambda s, e=0.0: None
    x0, x1 = -1.75, 2.45

    def hole(s, z, e=.17):
        X = x0+s-gx
        return (abs(X) < aw+e and z < sp) or (z >= sp and math.hypot(X, z-sp) < aw+e)
    # 문 앞벽
    wall_face(line((x0, FY), (x1, FY)), 0, WH-.12, 5, hole, 8, .40, old=.05)
    # 속: 문길은 뚫려 있다
    with Bits(0) as b:
        b.box((x0+gx-aw)/2, FY+.95, 0, gx-aw-x0, 1.7, WH-.12, core)
        b.box((x1+gx+aw)/2, FY+.95, 0, x1-gx-aw, 1.7, WH-.12, core)
        b.box(gx, FY+.95, sp+aw, 2*aw+.02, 1.7, WH-.12-sp-aw, core)
    warm = brick('#cdb794', '#b8a27f', '#8f7e62', .34, .17, .014)
    K = 16                                               # 문길의 둥근 천장
    pr = [(-aw, 0), (-aw, sp)]+[(-aw*math.cos(pi*i/K), sp+aw*math.sin(pi*i/K)) for i in range(1, K)]+[(aw, sp), (aw, 0)]
    vs = [(gx+p[0], yy, p[1]) for yy in (FY+.02, FY+1.8) for p in pr]
    n = len(pr)
    mesh(vs, [(i, i+1, n+i+1, n+i) for i in range(n-1)], warm)
    mesh([(gx+p[0], FY+1.75, p[1]) for p in pr], [tuple(range(n))], mat('#f1e2bd', .9, vary=.1, glow=.6))     # 저편의 밝은 뜰
    mesh([(gx-aw, FY+1.70, 0), (gx+aw, FY+1.70, 0), (gx+aw, FY+1.70, .42), (gx-aw, FY+1.70, .30)], [(0, 1, 2, 3)], mat('#93b35e', .9, vary=.2))
    box(gx, FY+.9, -.02, 2*aw, 1.8, .05, mat('#b9a98c', **STONE), 0)
    # 홍예돌
    st = stones(NEW)
    with Bits(.016) as b:
        N = 11
        for i in range(N):
            a0, a1 = pi*i/N+.018, pi*(i+1)/N-.018
            v = []
            for yy in (FY-.045, FY+.12):
                for r_, a in ((aw, a0), (aw+.20, a0), (aw+.20, a1), (aw, a1)):
                    v.append(Vector((gx-r_*math.cos(a), yy, sp+r_*math.sin(a))))
            b.put(st, v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
        for s in (-1, 1):
            for j in range(3):
                b.box(gx+s*(aw+.10+(.03 if j % 2 else 0)), FY+.04, j*sp/3+.006, .20+(.06 if j % 2 else 0), .17, sp/3-.012, st)
    # 두 짝 나무문: 안쪽으로 활짝
    dr = planks('#7a3b2a', '#4a2219', .10, 'z')
    with Bits(.008) as b:
        for s in (-1, 1):
            b.box(gx+s*(aw-.04), FY+.62, .04, .05, .44, 1.0, dr)
            for j in range(4):
                b.box(gx+s*(aw-.07), FY+.62, .16+j*.24, .02, .44, .04, mat('#3a3d42', .5, metal=.6, vary=.1))
    # 장대석 띠와 물 빠지는 돌
    band = mat('#c4c5c6', .88, vary=.10, scale=4, bump=.3, bscale=18, edge=.45)
    with Bits(.02) as b:
        k = 9
        for i in range(k):
            b.box(x0+(i+.5)*(x1-x0)/k, FY+.10, WH-.12, (x1-x0)/k-.012, .40, .13, band)
        b.box((x0+x1)/2, FY+1.0, WH-.12, x1-x0, 1.7, .12, band)
        for s in (-1, 1):
            b.box(gx+s*1.15, FY-.14, WH-.26, .13, .26, .12, band)
            b.box(gx+s*1.15, FY-.25, WH-.22, .16, .10, .13, band)
    parapet(line((x0+.02, FY+.12), (x1-.02, FY+.12)), WH+.01, .44, .17, 3)
    pave(x0+.05, x1-.05, FY+.24, FY+1.8, WH-.01, ('#b9a78c', '#a8967b', '#c6b69c'), .34, joint='#6f6453')
    pavilion(gx, FY+1.02, WH+.02, 2.95, 1.15, 3, 1, 1.38, .88, .43, '門北')
    return gx, x0, x1


def curtain():
    """좌우로 뻗은 본성: 다듬돌 벽, 흰 여장. 바깥으로 갈수록 뒤로 물러난다."""
    core = mat('#77746d', .95, vary=.15)
    band = mat('#d6d6d4', .85, vary=.08, scale=4, bump=.3, bscale=18, edge=.45)
    for i, (a, b, sd) in enumerate((((-4.55, 1.35), (-1.75, FY), 21), ((2.45, FY), (4.55, 1.05), 22))):
        p = line(a, b)
        wall_face(p, 0, WH-.12, sd, None, 8, .40, old=.12)
        ribbon(p, -1.1, -.10, 0, WH-.12, core, 2, bev=0)
        ribbon(p, -.44, .05, WH-.12, .13, band, 6)
        fn, L = offset(p, -.17)
        rz = math.atan2(b[1]-a[1], b[0]-a[0])
        n = round(L/.80)
        w = L/n
        for k in range(n):
            x, y = fn((k+.5)*w)
            merlon(x, y, WH+.01, w-.13, rz, seed=sd+k)
        lawn_ = mat('#8fae55', **GRASS)
        ribbon(p, -1.15, -.40, WH-.06, .05, lawn_, 4, bev=0)


# 옹성: 문 오른쪽에서 돌아 나와 왼쪽에 틈을 남긴다. 앞쪽은 낮다
ARC = arc(.40, .55, 2.55, -.02, -2.33, 3.0)[0], arc(.40, .55, 2.55, -.02, -2.33, 3.0)[1]


def barbican():
    fn, L = ARC
    # 바깥을 보는 방향을 맞춘다: 오른쪽 끝에서 시작해 시계 방향이면 바깥이 왼편
    rev = (lambda s: fn(L-s), L)                          # 왼쪽 끝 → 오른쪽 끝: 바깥이 +쪽
    # 높이: 문 곁은 성벽만 하고 앞쪽은 허리만 하다
    t = .46
    hz = lambda s: 1.02+.95*max(0, (s/L-.52)/.48)**1.5
    steps = 9
    inner = offset(rev, -t)
    seg = L/steps
    for i in range(steps):
        a, b = i*seg, (i+1)*seg
        h = round(hz((a+b)/2)/.12)*.12
        rows = max(3, round(h/.27))
        o = (lambda s, a=a: rev[0](a+s), seg)
        wall_face(o, 0, h, 50+i, None, rows, .42, old=.10)
        inn = (lambda s, b=b: inner[0](b-s), seg)
        wall_face(inn, 0, h, 80+i, None, rows, .40, old=.22)
        ribbon((lambda s, a=a: rev[0](a+s), seg), -t+.08, -.08, 0, h, mat('#77746d', .95, vary=.15), 8, bev=0)
        bd = mat('#b9babb', .88, vary=.12, scale=4, bump=.3, bscale=18, edge=.45)
        ribbon((lambda s, a=a: rev[0](a+s), seg), -t-.03, .03, h, .07, bd, 8)
        parapet((lambda s, a=a: offset(rev, -t/2)[0](a+s), seg), h+.07, .30, .20, 60+i, step=.24)
    # 끝막이: 틈 쪽 마구리의 큰 돌
    p, q = Vector(rev[0](0)), Vector(inner[0](0))
    st = stones(NEW)
    e = Vector(rev[0](.12))-p
    d = (q-p)
    c = (p+q)/2-e.normalized()*.03
    h = round(hz(seg/2)/.12)*.12
    with Bits(.018) as b:
        for j in range(4):
            b.box(c.x, c.y, j*h/4+.006, d.length+.05, .16, h/4-.012, st, rz=math.atan2(d.y, d.x))
        b.box(c.x, c.y, h, d.length+.10, .22, .46, st, rz=math.atan2(d.y, d.x))
    return rev, L


def bukjangdae(x, y, z):
    """북장대: 흰 주춧돌 위에 마루를 높이 깔고 붉은 난간을 두른 누각."""
    with group(at(x, y, z, 0, .80)):
        w, d, zf = 2.35, 1.35, .46
        box(0, 0, -.25, w+1.1, d+1.0, .32, brick('#c7bfae', '#b1a894', '#867d6b', .4, .16, .016), .03)
        wt = mat('#f2f0ea', .8, vary=.05, edge=.3)
        for i in range(4):
            for j in range(2):
                cyl(-w/2+w*i/3, -d/2+d*j, .06, .125, zf-.08, wt, r2=.115, n=16)
        fl = planks('#a5643f', '#6b3a22', .16, 'y')
        box(0, 0, zf-.04, w+.62, d+.62, .10, fl, .01)
        red = mat('#8a3b2a', .65, vary=.14, edge=.35)
        X1, Y1 = w/2+.28, d/2+.28
        runs = [((-X1, -Y1), (-.36, -Y1)), ((.36, -Y1), (X1, -Y1)), ((X1, -Y1), (X1, Y1)), ((X1, Y1), (-X1, Y1)), ((-X1, Y1), (-X1, -Y1))]
        with Bits(.006) as b:
            b.box(0, -Y1-.04, zf-.12, 2*X1+.06, .05, .17, red)
            for a, c in runs:
                a, c = Vector((*a, zf+.06)), Vector((*c, zf+.06))
                L = (c-a).length
                rz = math.atan2((c-a).y, (c-a).x)
                n = max(1, round(L/.15))
                m = (a+c)/2
                b.box(m.x, m.y, m.z+.34, L+.05, .055, .05, red, rz=rz)
                b.box(m.x, m.y, m.z, L, .05, .045, red, rz=rz)
                for i in range(n+1):                           # 닭다리 모양 난간동자
                    p = a.lerp(c, i/n)
                    b.box(p.x, p.y, p.z, .055, .05, .34, red, rz=rz, taper=.65)
                    b.box(p.x, p.y, p.z+.27, .075, .065, .04, mat('#c9a06a', .7, vary=.05), rz=rz)
        with Bits(.006) as b:                                    # 짧은 나무 계단
            for i in range(4):
                b.box(0, -Y1-.62+i*.17, .02, .62, .17, .10*(i+1), fl)
            for s in (-1, 1):
                b.box(s*.34, -Y1-.34, .16, .05, .72, .07, red, rx=.53)
        pavilion(0, 0, zf+.04, w, d, 3, 1, 1.24, .88, .42, None, .085, True, bold=1.25, base='#efece4', lift=.40)


def ground(t):
    grass = mat('#93b35a', **GRASS)
    floor(grass)
    # 뒤 언덕: 왼쪽 뒤가 봉긋하다
    hill = mat('#7fa551', **GRASS)

    def zh(x, y):
        a = max(0, min(1, (y-1.9)/1.2))
        a = a*a*(3-2*a)
        e = 1-max(0, (abs(x)-3.7)/.85)**2
        return a*max(0, e)*(.75+1.25*math.exp(-((x+2.85)/1.7)**2)+.10*noise.noise(Vector((x*.7, y*.7, 2))))
    surface(lambda u, v: (-4.55+9.1*u, 1.9+2.6*v*(1-.14*abs(2*u-1)**6), zh(-4.55+9.1*u, 1.9+2.6*v)-.02), 40, 16, hill)
    surface(lambda u, v: (-4.55+9.1*u, 1.9+2.6*(1-.14*abs(2*u-1)**6), (zh(-4.55+9.1*u, 4.5))*v-.02), 40, 2, mat('#a08a63', .95, vary=.2, bump=.5))
    # 옹성 안의 자갈마당과 바깥 흙길
    fn, L = ARC
    yard = [fn(L*i/40) for i in range(41)]+[(-1.72, -.9), (-1.72, .60), (2.45, .60)]
    prism(yard, -.05, .075, mat('#b7b1a6', .95, vary=.26, scale=9, bump=.9, bscale=46), 0)
    path = [(-2.55, -4.72), (-1.1, -4.72), (-1.0, -3.4), (-1.2, -2.2), (-.6, -1.2), (-.2, .5), (.9, .5), (.4, -1.4), (-1.7, -1.0), (-2.3, -2.0), (-2.75, -3.2)]
    P = []
    for i in range(24):
        u = i/23
        cx = -1.95+.45*math.sin(u*4.2)*(.7-u)+.75*max(0, u-.72)/.28
        P.append((cx, -4.62+3.75*u, .62-.10*u))
    dirt = mat('#cdb488', .95, vary=.18, scale=6, bump=.6, bscale=40)
    vs = [(x+s*w, y, .034) for x, y, w in P for s in (-1, 1)]
    mesh(vs, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(23)], dirt)
    rr = random.Random(9)
    with Bits(.012) as b:                                          # 길가의 납작돌
        for x, y, w in P[:18]:
            for s in (-1, 1):
                b.box(x+s*(w+.03)+rr.uniform(-.03, .03), y+rr.uniform(-.01, .01), .0, rr.uniform(.12, .19), rr.uniform(.115, .14), .07, mat(rr.choice(('#a8a296', '#bcb6a8', '#948e82')), .9, vary=.15), rz=rr.uniform(-.12, .12))
    onpath = lambda x, y: any(abs(x-a) < w+.12 and abs(y-c) < .16 for a, c, w in P)

    def out(x, y):
        ex, ey = (x-.40)/2.75, (y-.55)/3.2
        if y > -.2 and not (y > 2.2):
            return False
        if y > 2.2:
            return y < 1.9+2.6*(1-.14*abs(x/4.55)**6)-.12 and abs(x) < 4.4
        return ex*ex+ey*ey > 1 and not onpath(x, y)
    if kit.NOFLOOR:                                                # 바닥 없는 그림에는 풀을 심지 않는다
        return zh
    lawn(out, lambda x, y: zh(x, y) if y > 1.9 else 0, 2700 if t else 2100, .13, 5, flowers=('#ffffff', '#ffd95a', '#c79bf0') if t else None)
    return zh


def fallen(x, y, rx, ry, cols, n, seed, z=.03):
    """떨어져 쌓인 낙엽"""
    rr = random.Random(seed)
    vs, fs = [], []
    for _ in range(n):
        a, d = rr.uniform(0, 6.28), rr.random()**.7
        px, py, q, r = x+rx*d*math.cos(a), y+ry*d*math.sin(a), rr.uniform(0, 6.28), rr.uniform(.03, .055)
        k = len(vs)
        for i in range(4):
            vs.append((px+r*(1 if i % 2 == 0 else .55)*math.cos(q+i*pi/2), py+r*(1 if i % 2 == 0 else .55)*math.sin(q+i*pi/2), z+rr.uniform(0, .02)))
        fs.append((k, k+1, k+2, k+3))
    mesh(vs, fs, isles(cols, .7, .2))


def build(t):
    zh = ground(t)
    curtain()
    gate()
    rev, L = barbican()
    # 깃발. 첫 단계부터 문루 양옆에 하나씩
    pennant(-2.35, 1.0, WH, 1.6, '#2f6fd0', '#e0402f', 1)
    pennant(2.72, .95, WH, 1.55, '#e0402f', '#f4c63a', 2)
    leafy(4.0, 3.35, zh(4.0, 3.35), 1.9, 5, 'dark')
    leafy(-4.05, 3.5, zh(-4.05, 3.5), 1.6, 7, 'broad')
    shrub(3.95, -.3, 0, .32, 4, 'light')
    shrub(3.6, -.62, 0, .24, 5, 'broad')
    shrub(-4.1, -.35, 0, .26, 6, 'light')
    gr = ('#a3a09a', '#c0bdb6', '#7f7c76')                                      # 옛 성돌 몇 개가 풀밭에 남아 있다
    for i, (x, y, r) in enumerate(() if kit.NOFLOOR else ((3.0, -2.75, .20), (3.32, -2.95, .14), (-3.7, -3.9, .17), (-3.45, -4.05, .11), (.2, -4.2, .15))):
        crag(x, y, -.04, r, 30+i, gr, .7)
    if t >= 1:
        leafy(-3.75, -1.55, 0, 2.15, 6, 'maple', size=.13)                 # 단풍나무
        if not kit.NOFLOOR:
            fallen(-3.55, -1.95, .95, .6, ('#d24a2a', '#e06a34', '#f0a13c'), 130, 3)
        fallen(1.35, -.35, .8, .5, ('#f2b632', '#e8952c', '#f7d25a'), 120, 4, .04)
        pennant(-3.55, 1.25, WH, 1.3, '#f2c12e', '#2f6fd0', 3)
        pennant(4.0, 1.15, WH, 1.45, '#f2c12e', '#e0402f', 4)
        folk(-1.75, -3.35, .03, .72, '#3aa7c9', '#33507e', 4, pose='walk', face=pi/2, bag='#f2b632')
        folk(-1.35, -3.6, .03, .70, '#ef6a4e', '#f3efe4', 5, pose='walk', face=pi/2, long=True)
    if t >= 2:
        bukjangdae(-2.85, 3.28, zh(-2.85, 3.0)+.16)
        haesong(2.75, 3.7, zh(2.75, 3.7), 2.5, 4, cols='pine')
        leafy(3.85, -3.4, 0, 2.3, 9, ('#d99a1f', '#edb52e', '#f7cd4c', '#e0a52a'), size=.13)      # 노란 은행
        fallen(3.6, -3.75, .9, .6, ('#edb52e', '#f7cd4c', '#e0a52a'), 130, 8)
        for s, x, y in ((1, -.42, .28), (2, 1.12, .28)):
            guard(x, y, .03, .80, s)
        pennant(-.55, 4.1, zh(-.55, 4.1), 1.7, '#ffffff', '#2f6fd0', 6)
    if t >= 3:                                                                # 동래읍성 역사축제
        drum(1.55, -3.72, 0, .92, .12)
        hanbok(1.05, -4.42, 0, .78, '#2458a8', '#f4f1e6', 11, pi/2, True, True)
        hanbok(2.65, -4.05, 0, .78, '#7a4fc0', '#ff9fc0', 12, pi*.9)
        hanbok(.25, -3.75, 0, .76, '#e23f68', '#ffe066', 13, -pi/2+.5)
        hanbok(-.25, -4.15, 0, .78, '#6d6f78', '#dfe9f2', 14, -pi/2+.2, True)
        hanbok(-3.35, -3.55, 0, .76, '#2f9e6e', '#fff4d8', 15, -pi/2-.3)
        hanbok(-3.8, -3.25, 0, .58, '#ff7f3c', '#8fd8ff', 16, -pi/2)
        guard(-1.75, -1.55, .03, .84, 17, -pi/2, '#2b59a8')
        guard(-2.78, -1.95, .03, .84, 18, -pi/2, '#2b59a8')
        pole = mat('#6d4325', .7, vary=.15)
        for x, y in ((-3.05, -4.35), (-.75, -4.35)):
            beam((x, y, 0), (x, y, 1.65), .035, pole)
            ball(x, y, 1.68, .055, mat('#e9b445', .4, metal=.5, vary=0), sub=2)
        lantern_row((-3.05, -4.35, 1.6), (-.75, -4.35, 1.6), 6, .10, .115)
        for s in (-1, 1):
            flowerbed(3.3+s*.35, -2.55, 0, .28, ('#ffd34d', '#ffffff', '#c86be0'), 3+s)
