"""1 해운대해수욕장: 초승달 백사장에 부서지는 물결, 저마다 다른 파라솔, 뒤에 선 유리 탑 셋과 동백섬."""
from fine import *

X0, YS, K = .35, -1.05, .105                                    # 물가선 y = YS - K (x-X0)^2


def shore(x):
    return YS-K*(x-X0)**2


def sandz(x, y):
    """물가에서 뭍으로 완만히 오르는 모래. d<0이 뭍."""
    d = y-shore(x)
    u = max(0, min(1, d/2.2))
    return -.07 if d < -.6 else (.07*(d+.6)/.6-.07 if d < 0 else .24*u*u*(3-2*u)+.03*min(1, d/.25))


# ------------------------------------------------------------------ 물과 모래의 재질
def shore_dist(nt, wob=.18, scale=1.6):
    """물가까지의 거리(바다 쪽이 +)를 재질 안에서 잰다. 잔물결만큼 흔들린다."""
    L = nt.links.new
    P = coords(nt)
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    L(P, sp.inputs[0])

    def op(kind, a, b=None, c=None):
        n = nt.nodes.new('ShaderNodeMath')
        n.operation = kind
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if hasattr(v, 'is_output'):
                L(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]
    dx = op('SUBTRACT', sp.outputs[0], X0)
    ys = op('MULTIPLY_ADD', op('MULTIPLY', dx, dx), -K, YS)
    d = op('SUBTRACT', ys, sp.outputs[1])
    n = noise_node(nt, P, scale, 4, .3)
    d = op('ADD', d, op('MULTIPLY', op('SUBTRACT', n, .5), wob*2))
    return P, d, op


def bay():
    """얕은 옥빛에서 남빛으로 깊어지는 바다. 물가와 나란한 포말 줄이 겹겹이 선다."""
    if 'bay' in MATS:
        return MATS['bay']
    m, nt, b = blank_mat('bay', .12, .5)
    L = nt.links.new
    P, d, op = shore_dist(nt, .22, 1.1)
    mr = op('DIVIDE', d, 4.0)
    base = ramp(nt, mr, (0, '#c4eadb'), (.06, '#8fdfd2'), (.17, '#4fc8cb'), (.36, '#27a3c2'), (.6, '#1a7fb2'), (.95, '#125f9c'))
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.6, 1.5, 1)
    L(P, mp.inputs['Vector'])
    big = noise_node(nt, mp.outputs[0], .9, 4, .5)
    col = mixc(nt, 1.0, base, ramp(nt, big, (.3, (.80, .86, .92)), (.7, (1.12, 1.08, 1.04))), 'MULTIPLY')
    wav = noise_node(nt, mp.outputs[0], 3.0, 6, 1.0)
    col = mixc(nt, ramp(nt, wav, (.58, (0, 0, 0)), (.645, (.32,)*3), (.70, (.6,)*3)), col, '#d8f8f2')
    lace = noise_node(nt, P, 7.5, 6, 1.4)
    F = None
    for d0, w, back, amt in ((.10, .07, .16, 1.0), (.62, .07, .42, 1.0), (1.42, .06, .34, .9), (2.35, .05, .22, .6)):
        # 앞은 날카롭고 뒤(바다 쪽)로 성글게 풀리는 거품
        a = op('DIVIDE', op('SUBTRACT', d, d0-w), back+w)       # 0 앞선, 1 뒤끝
        env = op('MULTIPLY', op('GREATER_THAN', a, 0), op('MAXIMUM', op('SUBTRACT', 1, a), 0))
        q = op('MULTIPLY_ADD', env, 1.25*amt, op('SUBTRACT', lace, 1.02))
        F = q if F is None else op('MAXIMUM', F, q)
    f = ramp(nt, F, (.06, (0, 0, 0)), (.26, (1, 1, 1)))
    col = mixc(nt, f, col, '#f8fffc')
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')              # 바위·배·사람 둘레의 물거품
    ao.samples = 8
    ao.inputs['Distance'].default_value = .3
    k = op('SUBTRACT', op('MULTIPLY_ADD', op('SUBTRACT', 1, ao.outputs['AO']), 1.7, lace), .70)
    col = mixc(nt, ramp(nt, k, (.18, (0, 0, 0)), (.42, (.95,)*3)), col, '#f8fffc')
    L(col, b.inputs['Base Color'])
    bumped(nt, b, wav, .5, .25)
    MATS['bay'] = m
    return m


def sandmat():
    """마른 모래, 젖어 짙고 반들거리는 모래, 물이 스친 줄."""
    if 'bsand' in MATS:
        return MATS['bsand']
    m, nt, b = blank_mat('bsand', .95, .25)
    L = nt.links.new
    P, d, op = shore_dist(nt, .16, 1.3)
    t = op('MULTIPLY_ADD', d, .5, .8)                            # d=-1.6→0, 0→.8
    col = ramp(nt, t, (0, '#f0d9a8'), (.42, '#ecd2a0'), (.50, '#cfab73'), (.56, '#b98f5b'), (.80, '#a88557'), (.9, '#bfae86'))
    col = mixc(nt, 1.0, col, ramp(nt, noise_node(nt, P, 2.2, 6), (.3, (.88, .87, .85)), (.7, (1.06, 1.05, 1.02))), 'MULTIPLY')
    col = mixc(nt, 1.0, col, ramp(nt, noise_node(nt, P, 38, 2), (.35, (.90, .89, .86)), (.65, (1.05, 1.05, 1.05))), 'MULTIPLY')
    L(aged(nt, col, 0, .5, .5), b.inputs['Base Color'])
    L(ramp(nt, t, (.46, (.95,)*3), (.56, (.30,)*3)), b.inputs['Roughness'])
    vo = nt.nodes.new('ShaderNodeTexVoronoi')                    # 밟힌 자국
    vo.feature = 'SMOOTH_F1'
    vo.inputs['Scale'].default_value = 5.2
    vo.inputs['Randomness'].default_value = 1
    L(P, vo.inputs['Vector'])
    h = op('ADD', op('MULTIPLY', vo.outputs['Distance'], 1.0), op('MULTIPLY', noise_node(nt, P, 13, 4), .5))
    dry = ramp(nt, t, (.44, (1, 1, 1)), (.54, (.06,)*3))
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Distance'].default_value = .10
    L(op('MULTIPLY', dry, .75), bp.inputs['Strength'])
    L(h, bp.inputs['Height'])
    L(bp.outputs['Normal'], b.inputs['Normal'])
    MATS['bsand'] = m
    return m


def ground():
    P = rounded(W-2*.38, D-2*.38*1.28, .85, 10)
    ymax = {}

    def lim(x):                                                 # 칸 윤곽 안의 y 범위
        x = max(-4.62, min(4.62, x))
        r, hx, hy = .85, W/2-.38, D/2-.38*1.28
        k = abs(x)-(hx-r)
        return hy-(r-math.sqrt(max(0, r*r-k*k)) if k > 0 else 0)

    def f(u, v):
        x = -4.62+9.24*u
        a = shore(x)-.55
        y = a+(lim(x)-a)*v
        return (x, y, sandz(x, y))
    surface(f, 70, 60, sandmat())
    if kit.NOFLOOR:
        return
    # 물결이 솟은 바다
    rr = random.Random(2)

    def g(u, v):
        x = -4.62+9.24*u
        lo, hi = -lim(x), shore(x)+.02
        y = lo+(hi-lo)*v
        d = shore(x)-y
        z = .012
        for d0, h, w in ((.62, .085, .13), (1.42, .10, .16), (2.35, .06, .2)):
            n = noise.noise(Vector((x*.7, d0*3, 1)))
            e = d-d0-.22*n
            z += h*(1+.9*noise.noise(Vector((x*.9, d0*5, 7))))*math.exp(-(e/(w*(.55 if e < 0 else 1.5)))**2)
        return (x, y, z)
    surface(g, 110, 90, bay())


# ------------------------------------------------------------------ 유리 탑
def curtain(b, pts, z0, topf, fh, gl, lit, frame_, band=.03, mull=.018, seed=1, prob=.05, closed=True, dark=None, every=1):
    """평면 윤곽 pts를 층층이 유리로 두른다. topf(x,y)는 그 자리의 꼭대기 높이."""
    rr = random.Random(seed)
    n = len(pts)
    segs = [(Vector((*pts[i], 0)), Vector((*pts[(i+1) % n], 0))) for i in range(n if closed else n-1)]
    for si, (a, c) in enumerate(segs):
        L = (c-a).length
        d = (c-a)/L
        nrm = Vector((d.y, -d.x, 0))
        ang = math.atan2(d.y, d.x)
        q = max(1, round(L/.15))
        T = lambda p: topf(p.x, p.y)
        for i in range(q):
            p0, p1 = a.lerp(c, i/q), a.lerp(c, (i+1)/q)
            t0, t1 = T(p0), T(p1)
            nf = max(1, int((min(t0, t1)-z0)/fh))
            for k in range(nf+1):
                za, zb = z0+k*fh, z0+(k+1)*fh
                if k == nf:
                    zc, zd = t0, t1
                else:
                    zc = zd = zb
                if min(zc, zd)-za < .01:
                    continue
                e = .008
                m = lit if k < nf and rr.random() < prob else gl
                b.quad((p0+d*e+Vector((0, 0, za+e)), p1-d*e+Vector((0, 0, za+e)), p1-d*e+Vector((0, 0, zd-e)), p0+d*e+Vector((0, 0, zc-e))), m)
            if i % every == 0:                                   # 세로 살
                b.box(p0.x+nrm.x*.004, p0.y+nrm.y*.004, z0, mull, .03, t0-z0, frame_, ang)
        nf = int((min(T(a), T(c))-z0)/fh)
        mid = (a+c)/2
        for k in range(nf+1):                                    # 층 띠
            b.box(mid.x+nrm.x*.006, mid.y+nrm.y*.006, z0+k*fh-band/2, L+.012, .034, band, frame_, ang)
        # 꼭대기 선
        ta, tc = a+Vector((0, 0, T(a))), c+Vector((0, 0, T(c)))
        b.cyl(ta, tc, .022, frame_, n=5)


def lct(t):
    pr = .11 if t >= 3 else .025
    gl = glass('#9fd6e2', '#2b7da6', .07, 0, 8.6)
    g2 = glass('#6fb3cb', '#1f5f88', .07, 0, 8.6)
    lit = mat('#ffdc92', .35, vary=0, glow=2.2)
    fr = mat('#a9cdd6', .4, metal=.2, vary=.05, edge=.25)
    dk = mat('#3a6a80', .5, vary=.05, edge=.1)
    core = mat('#49869c', .6, vary=.05)
    with Bits(0) as b:
        # 두 날개가 세로로 접힌 탑 둘
        for i, (x, y, H, s) in enumerate(((.36, 3.72, 6.75, .90), (1.80, 3.95, 5.85, .84))):
            for q in (-1, 1):
                w, dp = .60*s, .62*s
                a = -q*.42                                       # 가운데 주름에서 양옆으로 물러난다
                c, sn = math.cos(a), math.sin(a)
                R = lambda px, py: (x+q*.035+px*c-py*sn, y-.30+px*sn+py*c)
                P = [R(0, 0), R(q*w, 0), R(q*w, dp), R(q*.0, dp*1.15)]
                if q < 0:
                    P = [P[1], P[0], P[3], P[2]]
                top = lambda px, py, q=q: H-.28+.50*max(0, min(1, q*(px-x)/(.55*s)))-(.12 if q < 0 else 0)
                curtain(b, P, .30, top, .185, gl if q < 0 else g2, lit, fr, seed=i*7+q+3, prob=pr)
                b.put(core, [Vector((*p, top(*p)-.22)) for p in P], [(0, 1, 2, 3)])
            b.box(x, y-.12, .30, .10, .2, H-.55, dk)              # 접힌 주름의 짙은 틈
            b.box(x, y+.12, H-.55, .4, .35, .22, core)
            b.cyl((x+.05, y+.15, H-.4), (x+.05, y+.15, H+.22), .015, fr, n=5)
        # 바다 쪽 셋째 탑: 둥근 앞면, 어깨 단, 비스듬한 머리
        cx, cy = 3.42, 2.95
        el = lambda rx, ry, ox=0, oy=0, a0=0, a1=360, n=22: [(cx+ox+rx*math.cos(math.radians(a0+(a1-a0)*k/n)), cy+oy+ry*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n)]
        top = lambda px, py: 7.45+.34*((px-cx)/.6)-.12*((py-cy)/.6)
        P = el(.54, .56)
        curtain(b, P, .30, top, .185, gl, lit, fr, seed=31, prob=pr, every=1)
        b.put(core, [Vector((*p, top(*p)-.3)) for p in P], [tuple(range(len(P)))])
        sh = lambda px, py: 5.35-.10*(px-cx)
        P = el(.44, .52, -.29, .04)
        curtain(b, P, .30, sh, .185, g2, lit, fr, seed=33, prob=pr)
        b.put(core, [Vector((*p, sh(*p)-.05)) for p in P], [tuple(range(len(P)))])
        P = [(cx+.34, cy-.32), (cx+.66, cy-.22), (cx+.66, cy+.40), (cx+.34, cy+.45)]
        tp = lambda px, py: 7.0+.0*px
        curtain(b, P, .30, tp, .185, g2, lit, fr, seed=35, prob=pr)
        b.put(core, [Vector((*p, tp(*p)-.05)) for p in P], [(0, 1, 2, 3)])
        b.box(cx, cy+.05, 6.9, .45, .45, .25, core)
    # 낮은 유리 받침 건물
    with Bits(.008) as b:
        P = [(-.30, 3.05), (.5, 2.86), (1.4, 2.72), (2.1, 2.55), (2.7, 2.28), (3.3, 2.18), (3.9, 2.32), (4.12, 2.7), (4.1, 4.2), (-.30, 4.2)]
        curtain(b, P, .22, lambda x, y: .92, .23, glass('#c6ebee', '#3f94ad', .07, 0, 1.2), lit, fr, band=.045, mull=.03, seed=8, prob=pr*1.6)
        b.put(mat('#d9e2df', .7, vary=.08), [Vector((*p, .90)) for p in P], [tuple(range(len(P)))])
        grn = mat('#7fae55', **GRASS)
        for (x, y, w, d) in ((1.25, 3.0, .55, .26), (2.5, 2.85, .3, .3), (.35, 3.12, .3, .2)):
            b.box(x, y, .90, w, d, .05, grn)
    leaves([(1.1, 3.0, 1.0, .12, .1, .1), (1.38, 3.02, 1.0, .1, .1, .09), (2.5, 2.85, 1.0, .13, .12, .11), (.35, 3.12, 1.0, .11, .1, .1)], 'light', .06, 240, 4)


def grid_hotel(x, y, z, w, d, h, nx, nz, seed=1, c='#f5e0b8', t=0, rz=0.0, balc=True):
    """크림빛 판상형 호텔: 깊은 격자 창과 발코니."""
    rr = random.Random(seed)
    wl = plaster(c, '#a5977f', .22)
    sl = mat('#f8ead0', .6, vary=.05, edge=.3)
    pane = glass('#9cc7d8', '#33586c', .1, z, z+h*1.3)
    lit = mat('#ffd98c', .4, vary=0, glow=2.2)
    cur = mat('#f3ead6', .8, vary=.05)
    gr = mat('#dfe9ea', .3, vary=.05, edge=.2)
    with group(at(x, y, z, rz)):
        with Bits(.007) as b:
            b.box(0, .06, 0, w-.04, d-.12, h, wl)
            fh, ww = (h-.42)/nz, w/nx
            F = -d/2
            for k in range(nz+1):
                b.box(0, F+.03, .36+k*fh-.02, w, .12, .04, sl)
            for i in range(nx+1):
                b.box(-w/2+i*ww, F+.03, .36, .045 if i % 3 else .075, .12, h-.40, sl)
            for k in range(nz):
                for i in range(nx):
                    m = lit if rr.random() < (.35 if t >= 3 else .06) else (cur if rr.random() < .22 else pane)
                    X, Z = -w/2+(i+.5)*ww, .36+k*fh
                    b.box(X, F+.055, Z+.02, ww-.05, .02, fh-.04, m)
                    b.box(X, F+.04, Z+.02, .012, .02, fh-.04, gr)
                    if balc:
                        b.box(X, F-.035, Z+.02, ww-.06, .012, fh*.34, gr)
                nd = max(2, int(d/.22))
                for j in range(nd):                              # 옆벽 창
                    b.box(w/2-.01, F+.12+(j+.5)*(d-.2)/nd, .36+k*fh+.05, .03, (d-.2)/nd*.6, fh*.6, lit if rr.random() < (.3 if t >= 3 else .05) else pane)
            b.box(0, F-.06, 0, w+.06, .30, .30, mat('#c9b18c', .7, vary=.08))
            for i in range(nx):
                b.box(-w/2+(i+.5)*ww, F-.215, .04, ww*.72, .02, .20, pane if i % 3 else lit)
            b.box(0, F-.12, .30, w+.12, .40, .035, sl)
            b.box(0, .04, h, w+.03, d-.05, .06, sl)
            b.box(0, .04, h+.02, w-.07, d-.16, .05, mat('#b8b4a6', .85, vary=.12))
            b.box(-w*.25, .1, h+.05, w*.28, d*.4, .2, wl)
            for i in range(4):
                b.box(w*.1+i*.13, .12, h+.05, .09, .14, .1, mat('#e4e6e2', .5, vary=.06))


def dalmaji(t):
    """동쪽 끝 달맞이 언덕: 흰 집이 층층이 붙은 낮은 비탈."""
    gr = mat('#7fa856', **GRASS)
    ball(4.0, .95, -.05, 1, gr, .78, 1.35, .92, sub=4, rough=.12, seed=4)
    rr = random.Random(9)
    wl = [plaster(c, '#a39a88', .2) for c in ('#f8f5ec', '#f4ecd9', '#f8f5ec', '#f2dccb', '#e6ecec')]
    rf = [mat(c, .6, vary=.1, edge=.4) for c in ('#e2694f', '#d9d5ca', '#e08a4a', '#5f9fc4', '#c9503f')]
    pane = mat('#41687d', .2, vary=.1)
    lit = mat('#ffd98c', .4, vary=0, glow=2.2)

    def hz(x, y):
        q = 1-((x-4.0)/.78)**2-((y-.95)/1.35)**2
        return -.05+.90*math.sqrt(max(0, q))
    spots_ = [(3.52, .1), (3.95, -.02), (3.42, .55), (3.80, .42), (4.22, .38), (3.40, 1.05), (3.76, .90), (4.16, .86), (3.50, 1.5), (3.88, 1.38), (4.28, 1.34), (3.72, 1.85), (4.12, 1.82)]
    with Bits(.007) as b:
        for i, (x, y) in enumerate(spots_):
            z = hz(x, y-.12)-.12
            w, d, h = rr.uniform(.27, .36), rr.uniform(.24, .3), rr.uniform(.36, .58)
            rz = rr.uniform(-.2, .2)
            m = wl[i % 5]
            b.box(x, y, z, w, d, h, m, rz)
            b.box(x, y, z+h, w+.05, d+.05, .03, rf[i % 5], rz)
            if i % 3:
                b.box(x, y, z+h+.03, w+.05, d+.05, .10, rf[i % 5], rz, taper=.45)
            if i % 3 == 0:
                b.box(x+.04, y+.03, z+h+.02, w*.45, d*.5, .11, m, rz)
            for k in range(2):
                for j in (-1, 1):
                    if h > .4 or k:
                        c, s = math.cos(rz), math.sin(rz)
                        px, py = j*w*.23, -d/2-.004
                        b.box(x+px*c-py*s, y+px*s+py*c, z+h-.15-k*.17, .075, .012, .085, lit if rr.random() < (.5 if t >= 3 else .1) else pane, rz)
    bl = []
    for i in range(26):
        a, r = rr.uniform(0, 6.28), rr.uniform(.5, .97)
        x, y = 4.0+.72*r*math.cos(a), .95+1.3*r*math.sin(a)
        if x < 4.6 and min(math.hypot(x-p, (y-q)*1.0) for p, q in spots_) > .19:
            s = rr.uniform(.08, .14)
            bl.append((x, y, hz(x, y)+.05, s, s, s*.9))
    leaves(bl, 'broad', .06, 230, 7)
    for i, (x, y, r) in enumerate(((3.45, -.45, .2), (3.85, -.62, .26), (4.25, -.5, .24), (4.4, -.15, .2), (3.3, -.1, .13))):
        crag(x, y, .0, r, i+3, ('#8d857a', '#b3a48e', '#6f675d'))


def nurimaru(x, y, z, s, t):
    """바위 끝에 선 둥근 회의장: 유리 벽, 비스듬한 기둥, 낮은 우산꼴 지붕."""
    wh, st = mat('#f4f3ec', .5, vary=.05, edge=.3), mat('#c3c9c6', .5, metal=.2, vary=.08, edge=.4)
    gl = glass('#bfe6ea', '#3b88a0', .07, z, z+.7)
    lit = mat('#ffe3a2', .4, vary=0, glow=2.4)
    with group(at(x, y, z, 0, s)):
        cyl(0, 0, -.3, .80, .36, mat('#cfc6b4', **STONE), n=28)
        with Bits(.006) as b:
            for k in range(20):
                a0, a1 = 2*pi*k/20, 2*pi*(k+1)/20
                R = .60
                p, q = Vector((R*math.cos(a0), R*math.sin(a0), .06)), Vector((R*math.cos(a1), R*math.sin(a1), .06))
                for j in range(3):
                    u = Vector((0, 0, .27*j))
                    b.quad((p+u, q+u, q+u+Vector((0, 0, .25)), p+u+Vector((0, 0, .25))), lit if t >= 3 and (k+j) % 3 == 0 else gl)
                b.cyl(p, p+Vector((0, 0, .81)), .016, wh, n=5)
                for zz in (.31, .58):
                    b.box((p.x+q.x)/2, (p.y+q.y)/2, zz, .2, .05, .035, wh, (a0+a1)/2+pi/2)
                if k % 2 == 0:
                    b.cyl((.62*math.cos(a0), .62*math.sin(a0), .06), (.74*math.cos(a0), .74*math.sin(a0), .87), .022, wh, n=6)
        cyl(0, 0, .85, .82, .05, wh, n=32)
        cyl(0, 0, .90, .80, .20, st, r2=.20, n=32)
        with Bits(0) as b:
            for k in range(16):
                a = 2*pi*k/16
                b.cyl((.79*math.cos(a), .79*math.sin(a), .915), (.2*math.cos(a), .2*math.sin(a), 1.115), .012, wh, n=4)
        cyl(0, 0, 1.09, .21, .06, wh, n=20)
        railing([(.78*math.cos(a*pi/8), .78*math.sin(a*pi/8), .06) for a in range(17)], h=.13, posts=.25, r=.009)


LEAF['isl2'] = ('#6aa552', '#8abb5c', '#a9cf6b', '#c6e084')
LEAF['isl'] = ('#7fb255', '#a3c968', '#c2dc82', '#d8ea9a')


def dongbaek(t):
    """동백섬: 해송이 덮은 낮고 둥근 언덕, 갯바위와 물가 나무길."""
    gr = mat('#7ba353', **GRASS)
    ball(-4.0, -.75, -.08, 1, gr, .66, 1.45, .62, sub=4, rough=.12, seed=11)
    cr = ('#a89c8a', '#cbbb9f', '#857a6b')
    for i, (x, y, r) in enumerate(((-4.25, -2.45, .30), (-3.75, -2.55, .24), (-3.25, -1.95, .22), (-3.15, -1.35, .20), (-3.12, -2.45, .17), (-4.4, -2.0, .24), (-3.45, -2.95, .16), (-3.18, -.7, .16), (-3.35, -2.72, .2), (-4.1, -2.95, .24), (-3.0, -1.7, .14))):
        crag(x, y, .02, r, i+21, cr)
    rr = random.Random(6)
    P, bark = [], mat('#8e5b3f', .95, vary=.4, scale=5, bump=1, bscale=14)
    for i in range(17):
        a, r = i*2.399, math.sqrt((i+.5)/17)
        x, y = -4.0+.50*r*math.cos(a), -.70+1.18*r*math.sin(a)
        z = -.08+.60*math.sqrt(max(0, 1-(r*.85)**2))
        h = rr.uniform(.30, .74)
        s = rr.uniform(.18, .25)
        beam((x, y, z-.05), (x+rr.uniform(-.06, .06), y, z+h), .025, bark, r2=.015)
        P.append((x, y, z+h, s, s*.9, s*.55))
        P.append((x+rr.uniform(-.13, .13), y+rr.uniform(-.1, .1), z+h*.66, s*.8, s*.7, s*.34))
    needles(P[::2], 'isl2', .10, 330, 5)
    needles(P[1::2], 'isl', .09, 300, 8)
    if t >= 1:                                                   # 붉은 동백꽃
        blossoms([(-4.0+rr.uniform(-.55, .6), -.7+rr.uniform(-1.25, 1.1), rr.uniform(.28, .6)) for _ in range(26)], ('#e23b4e', '#ff5f6e'), .035, 3)
    wd = planks('#c08d58', '#7a5230', .05, 'x')
    way = [(-3.42, .15), (-3.27, -.45), (-3.22, -1.1), (-3.28, -1.7), (-3.5, -2.15)]
    with Bits(.004) as b:                                        # 물가 나무길
        for p, q in zip(way, way[1:]):
            c = ((p[0]+q[0])/2, (p[1]+q[1])/2)
            b.box(*c, .24, math.hypot(q[0]-p[0], q[1]-p[1])+.06, .22, .03, wd, math.atan2(q[1]-p[1], q[0]-p[0]))
            for e in (p, c):
                b.box(e[0]+.05, e[1], -.05, .035, .035, .3, wd)
    railing([(x+.10, y, .27) for x, y in way], h=.15, m=mat('#f2efe6', .5, vary=.04), posts=.2, r=.009)
    nurimaru(-3.82, -2.42, .24, .62, t)


# ------------------------------------------------------------------ 백사장 소품
def shade(b, x, y, z, r, cols, tilt=0.0, turn=0.0, kind='gore', h=None, seed=1):
    """파라솔. kind: gore 색동, plain 한 색에 흰 술, ring 테두리 띠, closed 접힌 것."""
    rr = random.Random(seed)
    h = h or r*1.7
    pole = mat('#f3efe4', .5, vary=0)
    R = Matrix.Translation((x, y, z+h)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    b.cyl((x, y, z-.03), R @ Vector((0, 0, r*.1)), .018, pole, n=6)
    M = lambda c: mat(c, .65, vary=.05, edge=.25, dirt=.45)
    if kind == 'closed':
        b.cyl((x, y, z+h*.35), (x, y, z+h*1.05), .05, M(cols[0]), .025, 8)
        b.cyl((x, y, z+h*.55), (x, y, z+h*.60), .052, M(cols[1]), .05, 8)
        return
    n = 8 if kind != 'plain' else 10
    prof = [(0, .12), (.35, .075), (.7, -.06), (1.0, -.25)]
    for k in range(n):
        a0, a1 = 2*pi*k/n, 2*pi*(k+1)/n
        am = (a0+a1)/2
        for j in range(3):
            c = cols[k % len(cols)] if kind == 'gore' else (cols[0] if kind == 'plain' or j < 2 else cols[1])
            vs = []
            for (q, zz) in (prof[j], prof[j+1]):
                sg = .96 if q > .1 else 1
                vs += [R @ Vector((r*q*math.cos(a), r*q*math.sin(a)*1.0, r*(zz-(.02 if a == am else 0)))) for a in (a0, am, a1)]
            b.put(M(c), vs, [(0, 1, 4, 3), (1, 2, 5, 4)] if j else [(1, 4, 3), (2, 5, 4)])
        # 술
        e = cols[(k+1) % len(cols)] if kind == 'gore' else '#ffffff'
        v = [R @ Vector((r*math.cos(a), r*math.sin(a), r*zz)) for a, zz in ((a0, -.25), (a1, -.25), (a1, -.33), (am, -.40), (a0, -.33))]
        b.put(M(e), v, [(0, 4, 3, 2, 1)])
        b.cyl(R @ Vector((0, 0, r*.06)), R @ Vector((r*.98*math.cos(a0), r*.98*math.sin(a0), -.24*r)), .006, pole, n=4)
    b.cyl(R @ Vector((0, 0, r*.10)), R @ Vector((0, 0, r*.22)), .018, pole, n=6)


def towel(b, x, y, z, rz, c1, c2, w=.24, l=.52):
    m1, m2 = mat(c1, .85, vary=.06, edge=.1), mat(c2, .85, vary=.05, edge=.1)
    b.box(x, y, z, w, l, .016, m1, rz)
    c, s = math.cos(rz), math.sin(rz)
    for k in (-.38, -.2, .2, .38):
        b.box(x-k*l*s, y+k*l*c, z+.004, w*.99, .035, .016, m2, rz)


def sunbed(b, x, y, z, rz, c='#ffffff'):
    f = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    wd, cu = mat('#c58b52', .7, vary=.12), mat(c, .8, vary=.05, edge=.25)

    def bx(px, py, pz, w, d, h, m, rx=0.0):
        q = f @ Vector((px, py, pz))
        b.box(q.x, q.y, q.z, w, d, h, m, rz, rx)
    for sx in (-.1, .1):
        for sy in (-.22, .16):
            bx(sx, sy, 0, .025, .025, .12, wd)
    bx(0, -.06, .11, .25, .46, .02, wd)
    bx(0, -.06, .13, .22, .42, .03, cu)
    bx(0, .235, .12, .22, .26, .035, cu, .75)


def bather(x, y, z, h=.5, c='#e4604e', seed=1, face=-pi/2, pose='stand', lie=False, hat=None, suit=True, long=False):
    """수영복 차림 사람."""
    rr = random.Random(seed)
    sk = SKIN[seed % 3]
    s = h/1.6
    M = at(x, y, z, face+pi/2)
    if lie:
        M = at(x, y, z+.05*h/.5, face+pi/2) @ Matrix.Rotation(-pi/2, 4, 'X')
    with group(M):
        folk(0, 0, 0, h, c if suit else sk, sk, seed, face=-pi/2, pose=pose, skin=sk, hat=hat, long=long)
        hip = (.34 if pose == 'sit' else .62)*s
        cyl(0, 0, hip-.07*s, .19*s, .18*s, mat(c, .7, vary=.06, edge=.2), r2=.185*s, n=12)


def swimmer(x, y, seed=1, ring='#ef4d3a', s=1.0, rz=0.0, hair=None):
    """튜브 탄 사람. ring이 None이면 헤엄치는 사람."""
    sk = SKIN[seed % 3]
    k = mat(sk, .55, vary=.03, edge=.12, dirt=.4)
    hm = mat(hair or HAIR[seed % 4], .5, vary=.1)
    with group(at(x, y, .03, rz, s)):
        if ring:
            a_, w_ = mat(ring, .35, vary=.03, coat=.5, edge=.3), mat('#fbfaf5', .35, vary=.02, coat=.5, edge=.2)
            with Bits(0) as b:
                N, Mm, R, r = 24, 10, .20, .072
                P = lambda i, j: ((R+r*math.cos(2*pi*j/Mm))*math.cos(2*pi*i/N), (R+r*math.cos(2*pi*j/Mm))*math.sin(2*pi*i/N), .045+r*math.sin(2*pi*j/Mm))
                for i in range(N):
                    m = a_ if (i//3) % 2 else w_
                    for j in range(Mm):
                        b.quad((P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)), m)
            ball(0, 0, .06, .10, mat(('#3f7fc4', '#ffd34d', '#e4604e', '#53a58c')[seed % 4], .6, vary=.05), 1.05, .8, 1.4, sub=3)
            for q in (-1, 1):
                beam((q*.09, 0, .15), (q*.20, -.09, .11), .026, k)
            ball(0, 0, .29, .078, k, sub=3)
            ball(0, .018, .312, .082, hm, sub=3)
        else:
            ball(0, 0, .04, .075, k, sub=3)
            ball(0, .018, .06, .078, hm, sub=3)
            ball(0, .16, -.01, .09, mat('#e4604e', .6, vary=.05), .9, 1.6, .55, sub=2)
            beam((.06, .06, .02), (.17, -.12, .06), .024, k)
            beam((-.06, .08, .02), (-.19, .10, .01), .024, k)


def lifeguard(x, y, z, rz=0.0):
    """붉은 지붕의 구조대 망루."""
    wh, rd = mat('#f8f5ec', .55, vary=.05, edge=.25), mat('#e2483a', .5, vary=.07, edge=.4)
    with group(at(x, y, z, rz)):
        with Bits(.007) as b:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    b.cyl((sx*.25, sy*.22, -.03), (sx*.17, sy*.15, .62), .025, wh, n=6)
                b.cyl((sx*.24, -.2, .1), (sx*.18, .16, .55), .014, wh, n=5)
            b.box(0, 0, .60, .50, .46, .035, mat('#d9a566', .7, vary=.12))
            b.box(0, .10, .635, .40, .22, .36, wh)
            b.box(0, -.012, .74, .30, .012, .16, glass('#a9d8ea', '#34657f', z0=.4, z1=1.6))
            b.box(0, .02, 1.0, .56, .52, .035, rd, rx=.12)
            for sx in (-1, 1):
                b.cyl((sx*.23, -.2, .63), (sx*.23, -.2, 1.0), .013, wh, n=5)
            b.cyl((-.23, -.21, .80), (.23, -.21, .80), .011, rd, n=5)
            for i in range(5):
                b.box(0, -.26-.035*(4-i), .10+i*.115, .17, .03, .015, wh)
            for sx in (-1, 1):
                b.cyl((sx*.085, -.42, -.02), (sx*.085, -.23, .62), .012, wh, n=5)
            b.cyl((.24, .2, 1.0), (.24, .2, 1.5), .011, wh, n=5)
            b.quad(((.24, .2, 1.48), (.50, .19, 1.44), (.50, .19, 1.30), (.24, .2, 1.32)), rd)
            b.quad(((.24, .195, 1.43), (.50, .185, 1.39), (.50, .185, 1.35), (.24, .195, 1.37)), mat('#ffd34d', .7, vary=0))
        tube([(-.27+.07*math.cos(a*pi/6), -.23, .78+.07*math.sin(a*pi/6)) for a in range(12)], .022, rd, closed=True)
        folk(0, -.10, .635, .40, '#f2b41f', '#e2483a', 5, pose='stand', hat='#f8f5ec')


def kiosk(x, y, z, c='#3fa8a0', seed=1, rz=0.0):
    """길가 매점: 줄무늬 차양, 진열대, 아이스크림 간판."""
    wh, cc = mat('#fbf7ea', .6, vary=.04, edge=.25), mat(c, .6, vary=.06, edge=.35)
    with group(at(x, y, z, rz)):
        with Bits(.007) as b:
            b.box(0, .1, 0, .72, .42, .56, wh)
            b.box(0, -.12, .02, .70, .03, .22, cc)
            b.box(0, -.10, .24, .74, .14, .03, mat('#c58b52', .7, vary=.12))
            b.box(0, -.113, .28, .60, .01, .20, mat('#3b4a52', .4, vary=.1))
            for i in range(6):
                b.box(-.25+i*.1, -.13, .27, .05, .04, .07+.03*(i % 2), mat(('#ffd34d', '#e4604e', '#5fb4e4', '#f58a93', '#8ed6b0', '#ffffff')[i], .5, vary=.05))
            for i in range(8):
                b.box(-.35+i*.1, -.25, .50, .1, .30, .018, cc if i % 2 else wh, rx=.42)
            b.box(0, .1, .56, .78, .48, .035, cc)
            b.cyl((.22, .1, .59), (.22, .1, .80), .05, mat('#e0a566', .7, vary=.08), .085, 10)
        ball(.22, .1, .86, .095, mat('#fff3ea', .5, vary=.03), sub=3)
        ball(.22, .1, .97, .07, mat('#f58aa3', .5, vary=.03), sub=3)


def castle(x, y, z, s=1.0):
    """모래축제 조각: 성벽과 둥근 탑, 나선 계단, 앞에 엎드린 바다거북."""
    m = mat('#d9b273', .95, vary=.12, scale=6, bump=.45, bscale=50, edge=.45, dirt=.75)
    dk = mat('#8a6a3c', .95, vary=.1, edge=0)
    with group(at(x, y, z, 0, s)):
        ball(0, .1, -.12, 1, m, 1.15, .85, .38, sub=4, rough=.12, seed=3)

        def turret(px, py, z0, r, h, cone=.36):
            cyl(px, py, z0, r*1.10, h, m, r2=r*.94, n=20)
            cyl(px, py, z0+h, r*1.14, .05, m, n=20)
            with Bits(.004) as b:
                for k in range(9):
                    a = 2*pi*k/9
                    b.box(px+r*1.03*math.cos(a), py+r*1.03*math.sin(a), z0+h+.05, .06, .05, .06, m, a+pi/2)
                for k in range(int(h/.17)):
                    a = -pi/2+.6*math.sin(k*2.1+px*5)
                    b.box(px+r*1.02*math.cos(a), py+r*1.02*math.sin(a), z0+.08+k*.17, .05, .05, .085, dk, a+pi/2)
            cyl(px, py, z0+h+.05, r*.90, cone, m, r2=.012, n=20)
            for k in range(3):
                cyl(px, py, z0+h+.05+cone*k*.24, r*(.93-.21*k), .02, m, n=20)
        with Bits(.012) as b:
            b.box(0, .15, .18, 1.35, .78, .34, m)
            b.box(0, .25, .5, .80, .50, .30, m)
            for i in range(9):
                b.box(-.62+i*.155, -.23, .52, .08, .06, .07, m)
            for i in range(6):
                b.box(-.34+i*.136, .02, .80, .07, .06, .06, m)
            b.box(0, -.245, .18, .26, .03, .20, dk)
            b.cyl((0, -.23, .38), (0, -.262, .38), .13, dk, n=16)
            for i in range(5):                                   # 문 앞 계단
                b.box(0, -.30-.07*i, .02, .36+.03*i, .08, .16-.035*i, m)
            for k in range(8):
                b.box(-.45+.13*k, -.25, .30, .05, .02, .07, dk) if abs(-.45+.13*k) > .2 else None
        for q in ((-.66, -.18, .1, .17, .62), (.66, -.18, .1, .17, .62), (-.66, .48, .1, .17, .80), (.66, .48, .1, .17, .80), (0, .30, .7, .20, .62), (-.28, .38, .6, .11, .5), (.28, .38, .6, .11, .5)):
            turret(*q)
        ball(.62, -.72, .06, .2, m, 1.15, 1, .55, sub=3)          # 거북
        ball(.42, -.86, .10, .075, m, sub=2)
        for (px, py) in ((.46, -.60), (.78, -.90), (.55, -.92), (.82, -.60)):
            ball(px, py, .03, .075, m, 1.3, .8, .4, sub=2, rot=(0, 0, px*9))
        beam((0, .3, 1.7), (0, .3, 2.05), .01, mat('#6d4325', .7, vary=0))
        with Bits(0) as b:
            b.quad(((0, .3, 2.05), (.22, .29, 1.98), (0, .3, 1.90)), mat('#e4483a', .7, vary=0))


def cruiser(x, y, rz, s=1.0):
    """이층 유람선."""
    wh, bl = mat('#f8f7f2', .4, vary=.04, edge=.3, coat=.25), mat('#2f7fc4', .45, vary=.06, edge=.4)
    g = glass('#a9d8ea', '#34657f', z0=.1, z1=1.2)
    with group(at(x, y, 0, rz, s)):
        L, B = 1.9, .56

        def side(u, v):
            a = 2*pi*u
            c_, sn = math.cos(a), math.sin(a)
            bow = max(0, c_)
            return (L/2*math.copysign(abs(c_)**(.6 if c_ < 0 else .95), c_)*(.9+.1*v), B/2*math.copysign(abs(sn)**.6, sn)*(.75+.25*v)*(1-.0*bow), -.07+(.33+.12*bow**2)*v)
        surface(side, 44, 4, wh)
        rim = [side(i/44, 1) for i in range(44)]
        mesh([(p[0], p[1], p[2]-.03) for p in rim], [tuple(range(44))], planks('#c99a63', '#8a6238', .06, 'x'))
        tube(rim, .022, bl, closed=True, smooth=False)
        tube([(p[0]*.985, p[1]*.96, p[2]-.12) for p in rim], .018, bl, closed=True, smooth=False)
        with Bits(.01) as b:
            b.box(-.12, 0, .22, 1.10, .40, .22, wh)
            for i in range(8):
                for q in (-1, 1):
                    b.box(-.57+i*.13, q*.203, .28, .095, .012, .11, g)
            b.box(.44, 0, .29, .012, .30, .11, g)
            b.box(-.14, 0, .44, 1.22, .48, .025, bl)
            b.box(.16, 0, .465, .36, .32, .18, wh)
            b.box(.35, 0, .51, .012, .26, .10, g)
            b.box(.14, 0, .645, .46, .38, .02, wh)
            for i in range(5):
                b.box(-.60+i*.13, 0, .465, .05, .30, .05, mat('#f2a63a', .6, vary=.05))
            b.cyl((.1, 0, .66), (.1, 0, .98), .012, wh, n=5)
            b.quad(((.1, 0, .97), (-.10, 0, .93), (.1, 0, .85)), mat('#e4483a', .7, vary=0))
            b.quad(((.1, .001, .85), (-.10, .001, .93), (.1, .001, .97)), mat('#e4483a', .7, vary=0))
        railing([(-.72, -.21, .465), (-.05, -.21, .465)], h=.12, posts=.12, r=.007)
        railing([(-.72, .21, .465), (-.05, .21, .465)], h=.12, posts=.12, r=.007)
        for i, q in enumerate((-.45, -.25)):
            folk(q, -.05+.1*i, .465, .30, ('#e4604e', '#ffd34d')[i], '#3f5f8f', 40+i, face=-pi/2, pose='wave')
    streak([(x-math.cos(rz)*s*(.9+i*.16), y-math.sin(rz)*s*(.9+i*.16)) for i in range(8)], .08*s, .26*s, 60, 3)


def streak(pts, w0, w1, n, seed=1):
    """뒤로 흩어지는 물거품 조각."""
    rr = random.Random(seed)
    P = [Vector((*p, 0)) for p in pts]
    vs, fs = [], []
    for e in range(n):
        t = rr.random()**1.3*(len(P)-1.001)
        i = int(t)
        d = (P[i+1]-P[i]).normalized()
        nr = Vector((-d.y, d.x, 0))
        w = w0+(w1-w0)*t/(len(P)-1)
        c = P[i].lerp(P[i+1], t-i)+nr*rr.uniform(-w, w)
        if not clip_xy(c.x, c.y, .45):
            continue
        r, k = rr.uniform(.018, .05), len(vs)
        for j in range(7):
            a = 2*pi*j/7
            q = r*rr.uniform(.6, 1.2)
            vs.append(c+d*q*math.cos(a)*1.7+nr*q*math.sin(a)*.8+Vector((0, 0, .03+.0007*e)))
        fs.append(tuple(range(k, k+7)))
    mesh(vs, fs, mat('#f8fffc', .6, vary=0, edge=0, dirt=0))


def jetski(x, y, z, rz, c='#f2b41f', rider=False):
    m, wh, k = mat(c, .35, vary=.05, coat=.5, edge=.35), mat('#f8f7f2', .35, vary=.03, coat=.4), mat('#2a2d31', .6, vary=.05)
    with group(at(x, y, z, rz, .85)):
        ball(0, 0, .09, .13, wh, 2.6, 1.05, .75, sub=3)
        ball(.10, 0, .15, .12, m, 2.0, .92, .8, sub=3)
        with Bits(.01) as b:
            b.box(-.12, 0, .20, .26, .11, .06, k)
            b.cyl((.10, 0, .2), (.05, 0, .32), .02, k, n=6)
            b.cyl((.05, -.10, .32), (.05, .10, .32), .012, k, n=6)
        if rider:
            folk(-.10, 0, .10, .42, '#e4604e', '#2f4f86', 9, face=0, pose='sit')


def volley(x, y):
    """비치발리볼: 그물과 네 사람, 떠 있는 공."""
    wh, yl = mat('#fbfaf5', .6, vary=0, edge=0), mat('#ffd34d', .6, vary=0)
    z = sandz(x, y)
    with Bits(0) as b:
        for s in (-1, 1):
            b.cyl((x+s*.62, y, z-.02), (x+s*.62, y, z+.62), .020, mat('#3f7fc4', .5, vary=0), n=6)
        for k in range(9):
            b.cyl((x-.62+k*.155, y, z+.36), (x-.62+k*.155, y, z+.58), .006, wh, n=4)
        for k in range(4):
            b.cyl((x-.62, y, z+.36+k*.073), (x+.62, y, z+.36+k*.073), .012 if k in (0, 3) else .006, yl if k in (0, 3) else wh, n=4)
        for s in (-1, 1):
            b.box(x, y+s*.52, sandz(x, y+s*.52)+.005, 1.35, .02, .008, yl)
    for i, (dx, dy, f, p) in enumerate(((-.32, -.30, pi/2, 'wave'), (.36, -.38, pi/2, 'work'), (-.15, .34, -pi/2, 'stand'), (.34, .30, -pi/2, 'wave'))):
        bather(x+dx, y+dy, sandz(x+dx, y+dy), .48, ('#e4604e', '#e4604e', '#2f8fd0', '#2f8fd0')[i], 60+i, face=f, pose=p, suit=i % 2 == 0)
    ball(x-.05, y-.05, z+.86, .065, mat('#fff3c4', .5, vary=.05), sub=3)


def footprints(paths):
    m = mat('#c79f66', .95, vary=.05, edge=0, dirt=0)
    with Bits(0) as b:
        for (x0, y0, x1, y1) in paths:
            L = math.hypot(x1-x0, y1-y0)
            a = math.atan2(y1-y0, x1-x0)
            n = int(L/.11)
            for i in range(n):
                q = 1 if i % 2 else -1
                x, y = x0+(x1-x0)*i/n-q*.03*math.sin(a), y0+(y1-y0)*i/n+q*.03*math.cos(a)+.05*math.sin(i*.35)
                z = sandz(x, y)+.004
                vs = [Vector((x, y, z))+Vector((math.cos(a)*.036*math.cos(e*pi/4)-math.sin(a)*.018*math.sin(e*pi/4), math.sin(a)*.036*math.cos(e*pi/4)+math.cos(a)*.018*math.sin(e*pi/4), .0)) for e in range(8)]
                b.put(m, vs, [tuple(range(8))])


PAIRS = (('#ef5d4c', '#ffffff'), ('#2f8fd0', '#ffffff'), ('#ffd34d', '#ffffff'), ('#3fae8a', '#ffffff'), ('#ff8fa8', '#fff4dc'), ('#f28a3c', '#ffe9c2'),
         ('#ef5d4c', '#ffd34d', '#2f8fd0', '#3fae6e'), ('#7f6bd0', '#ffffff'), ('#36b3b8', '#fff4dc'), ('#ff7f9a', '#8fdcf0', '#ffe08a', '#b5e2a0'))


def wh_():
    return mat('#f8f5ec', .6, vary=0)


def build(t):
    floor(bay() if not kit.NOFLOOR else sea())
    ground()
    # 산책로
    pv = mat('#d8cbb4', .9, vary=.12)
    box(-.35, 2.62, .16, 8.7, .56, .12, brick('#d9cdb8', '#c6b79e', '#a4957d', .22, .14, .012, flat=True), .02)
    box(-.35, 2.33, .13, 8.7, .06, .19, mat('#efe8d8', .7, vary=.08), .015)
    hb = .24
    box(-1.6, 3.7, .1, 5.9, 1.65, .15, mat('#c9c2b2', **STONE), .02)
    grid_hotel(-2.82, 3.62, hb, 1.70, .85, 2.55, 9, 9, 3, t=t, rz=.05)
    grid_hotel(-1.44, 3.72, hb, .98, .80, 1.95, 6, 7, 5, '#ecd2a6', t, -.03)
    grid_hotel(-3.98, 3.35, hb, .72, .72, 1.55, 4, 5, 8, '#f6eedd', t, .10, balc=False)
    with Bits(0) as b:                                           # 가운데 낮은 유리 건물
        P = [(-.88, 3.18), (-.42, 3.10), (-.40, 3.7), (-.86, 3.8)]
        curtain(b, P, hb, lambda x, y: 1.72, .19, glass('#bfe8ea', '#3b8ba3', .08, 0, 2), mat('#ffe7ad', .35, vary=0, glow=2.2), mat('#dcebed', .4, metal=.2, vary=.05, edge=.2), seed=71, prob=.2 if t >= 3 else .06)
        b.put(mat('#d9e2df', .7, vary=.08), [Vector((*p, 1.70)) for p in P], [(0, 1, 2, 3)])
    lct(t)
    dalmaji(t)
    dongbaek(t)
    rr = random.Random(14)
    # 산책로의 나무와 가로등
    for i, x in enumerate((-3.6, -2.75, -1.9, -1.05, -.2, .7)):
        leafy(x, 2.86, .26, .62+.1*(i % 3), i+5, ('light', 'broad')[i % 2], spread=1.15, size=.065)
    Z = sandz
    lifeguard(.55, -.02, Z(.55, -.02), .1)
    footprints([(-2.7, -.6, -.4, -.25), (.9, .35, 2.7, -.9), (-1.6, 1.9, -.9, -.35), (1.4, 1.9, 1.7, .1), (-.2, -.72, 2.4, -1.05), (2.6, 1.7, 2.2, -.3)])
    # 파라솔: 자리, 크기, 색, 기울기, 모양이 저마다 다르다
    S = [(-2.55, .35, .42, 0, .18, .4, 'gore'), (-1.35, .15, .36, 1, -.20, 1.0, 'gore'), (1.55, .62, .44, 2, .15, 2.0, 'plain'), (2.62, .35, .37, 6, .22, .7, 'gore'), (-.45, .85, .40, 3, .12, 2.6, 'ring'), (-1.95, 1.35, .33, 5, -.12, .2, 'gore')]
    if t >= 2:
        S[0] = (-3.0, .55, .40, 0, .18, .4, 'gore')
        S[1] = (-1.05, .22, .33, 1, -.20, 1.0, 'gore')
    if t >= 1:
        S += [(-2.85, 1.25, .38, 8, .1, 1.4, 'plain'), (2.35, 1.35, .40, 0, -.16, .9, 'ring'), (.55, .95, .34, 4, .24, 1.9, 'gore'), (-.95, 1.0-.75, .0, 0, 0, 0, None), (3.0, -.35, .33, 1, .2, 2.4, 'plain'), (1.25, 1.55, .30, 9, .1, 0, 'gore'), (-.55, 1.62, .32, 2, 0, 0, 'closed'), (2.9, 1.05, .30, 0, 0, 0, 'closed')]
    if t >= 3:
        S += [(.05, .32, .30, 9, -.2, 1.2, 'gore'), (1.95, -.18, .34, 3, .16, .4, 'gore')]
    if t >= 2:
        S = [q for q in S if not (-1.75 < q[0] < .15 and q[1] > .8)]
    S = [q for q in S if q[6]]
    lies = []
    with Bits(0) as b:
        for i, (x, y, r, c, tl, tn, kd) in enumerate(S):
            shade(b, x, y, Z(x, y), r, PAIRS[c], tl, tn, kd, r*rr.uniform(1.75, 2.1), i)
            for k in range(1 if i % 3 else 2):
                px, py = x+(.30 if k == 0 else -.34)+rr.uniform(-.05, .05), y-.42+rr.uniform(-.08, .08)
                a = rr.uniform(-.5, .5)
                c2 = PAIRS[(c+1+k) % len(PAIRS)]
                if i % 4 == 2:
                    sunbed(b, px, py, Z(px, py), a, c2[0])
                else:
                    towel(b, px, py, Z(px, py)+.012, a, c2[0], c2[1])
                    lies.append((px, py, a, i*2+k))
            if i % 2 == 0:                                       # 아이스박스와 비치볼
                b.box(x-.2, y-.12, Z(x, y), .13, .09, .09, mat('#3f7fc4', .4, vary=.05))
                b.box(x-.2, y-.12, Z(x, y)+.09, .135, .095, .025, mat('#ffffff', .4, vary=.03))
    sc = ('#e4604e', '#2f8fd0', '#f2b41f', '#8a6bd0', '#3fa27c', '#ff7f9a', '#23456f')
    for (px, py, a, i) in lies[:4+4*t]:
        bather(px+.24*math.sin(a), py-.24*math.cos(a), Z(px, py)+.02, .46, sc[i % 7], i+3, face=-pi/2+a, lie=True, suit=i % 2 == 0, long=i % 2 == 0)
    # 물가의 사람들
    for i, (x, y, f, ps, st) in enumerate(((-1.75, -.82, -1.2, 'walk', 1), (1.15, -.78, -1.9, 'stand', 0), (2.05, -1.02, 2.8, 'walk', 1)) + (((-.65, -.62, -1.4, 'wave', 0), (-2.9, -1.15, .2, 'walk', 0), (2.75, -1.25, -1.8, 'wave', 1)) if t >= 1 else ()) + (((.25, -.92, -.6, 'walk', 1), (-1.1, -.98, -2.2, 'stand', 0), (3.1, -.9, 2.9, 'walk', 0)) if t >= 3 else ())):
        bather(x, y, max(-.02, Z(x, y)), .5, sc[(i*3+1) % 7], i+20, face=f, pose=ps, suit=st == 1, long=st == 1)
    # 튜브를 옆에 낀 사람
    W_ = [(-.9, -1.95, '#ef4d3a', 1.0), (1.35, -2.25, '#ffb52e', .95)]
    if t >= 1:
        W_ += [(.35, -1.75, None, 1), (2.45, -2.1, '#ef4d3a', .95), (-1.85, -2.55, None, 1), (-2.3, -1.9, '#2f8fd0', .85), (.1, -2.75, '#ff7f9a', .9), (1.9, -1.72, None, .9)]
    if t >= 3:
        W_ += [(-1.3, -3.05, '#3fae6e', .9), (3.0, -2.55, '#ef4d3a', .85), (-2.85, -2.75, None, .95), (-.35, -2.3, None, .9), (3.35, -1.95, '#ffb52e', .8), (1.0, -1.75, '#2f8fd0', .8)]
    if kit.NOFLOOR:                                              # 바닥 없는 그림에는 물 위의 것을 뺀다
        W_ = []
    for i, (x, y, c, s) in enumerate(W_):
        swimmer(x, y, i+2, c, s, rr.uniform(-1, 1))
    # 바다 가운데 노란 등부표
    by, bk = mat('#f7c52b', .45, vary=.05, edge=.35, coat=.2), mat('#2a2d31', .6, vary=.05)
    if not kit.NOFLOOR:
        cyl(3.55, -3.55, -.05, .17, .14, bk, n=18)
        cyl(3.55, -3.55, .09, .13, .30, by, r2=.05, n=14)
        cyl(3.55, -3.55, .20, .101, .07, bk, r2=.085, n=14)
        ball(3.55, -3.55, .47, .055, mat('#ff5a3c', .3, vary=0, glow=4 if t >= 3 else 0), sub=2)
    if t >= 1:
        kiosk(-3.55, 1.95, Z(-3.55, 1.95), '#36a7a8', 2, .12)
        kiosk(2.2, 1.95, Z(2.2, 1.95), '#ef7a5c', 3, -.05)
        # 모래성 쌓는 아이들
        q = mat('#d9b273', .95, vary=.12, bump=.4, bscale=50)
        px, py = -.35, -.18
        z = Z(px, py)
        for (dx, dy, r, h) in ((0, 0, .09, .16), (.13, .02, .06, .11), (-.13, .03, .06, .12), (.03, -.12, .05, .08)):
            cyl(px+dx, py+dy, z, r, h, q, r2=r*.75, n=12)
            cyl(px+dx, py+dy, z+h, r*.8, r, q, r2=.008, n=12)
        bather(px-.30, py-.02, z, .38, '#ff7f9a', 51, face=0, pose='sit', hat='#fff4dc')
        bather(px+.32, py+.02, z, .38, '#2f8fd0', 52, face=pi, pose='sit', suit=False)
        cyl(px+.05, py-.27, z, .035, .08, mat('#e4483a', .4, vary=0), r2=.05, n=12)
        if not kit.NOFLOOR:
            seabird(.55, -4.5, .5, .48, .5)
        gull(2.35, -.72, Z(2.35, -.72)+.13, .36, 2.4, False)
        lamp_post(-2.3, 2.45, .26, .85, 1, t >= 3)
        lamp_post(-.6, 2.45, .26, .85, 1, t >= 3)
        lamp_post(1.1, 2.4, .26, .85, 1, t >= 3)
        tl = mat('#2fb8ae', .65, vary=.06, edge=.3)
        with Bits(.004) as b:                                    # 옥빛 그늘막 줄
            for i in range(4):
                x, y = .02+i*.47, 2.02-.02*i
                z = Z(x, y)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        b.cyl((x+sx*.19, y+sy*.17, z-.02), (x+sx*.19, y+sy*.17, z+.44), .012, wh_(), n=5)
                b.box(x, y, z+.43, .46, .42, .05, tl)
                b.box(x, y, z+.48, .45, .41, .15, tl, taper=.10)
                b.box(x, y-.02, z, .28, .10, .14, mat('#f0b73a', .7, vary=.05))
    if t >= 2:
        castle(-.85, 1.42, Z(-.85, 1.3)-.02, .86)
        # 비치발리볼
        cruiser(-1.4, -4.15, .10, .95)
        jetski(3.45, -1.15, Z(3.45, -1.15), 2.6)
        volley(-2.02, -.30)
    if t >= 3:
        jetski(2.7, -3.55, .03, 2.75, '#ef4d3a', True)
        streak([(2.7+.35+i*.15, -3.55-.14-i*.055) for i in range(8)], .04, .14, 46, 6)
        bunting((-3.9, 2.4, 1.35), (-1.7, 2.35, 1.25), 13, .16, size=.12)
        bunting((-1.7, 2.35, 1.25), (1.1, 2.3, 1.3), 15, .18, size=.12)
