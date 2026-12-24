"""임시수도기념관(1926년 관저): 붉은 벽돌 이층집. 앞을 보는 가파른 박공, 현관까지 길게 휘어 내리는 오른쪽 지붕,
납작한 일본식 기와, 둥근 아치 현관, 가느다란 벽돌 굴뚝, 둥근 등을 인 벽돌 대문."""
from fine import *

BR = dict(c1='#b04a31', c2='#863726', mortar='#c49a80', w=.25, h=.09, gap=.0115, dirt=.55)
KAWARA = ('#4a505a', '#5c626c', '#6d737d', '#545a64', '#858b95', '#626872', '#a3a9b1', '#575d67')
NIWA = ('#3f7d42', '#5b9a48', '#7db054', '#9fc868')
WOOD, TAN = '#6b4128', '#c79a68'
XR, ZR, SL = -1.125, 5.25, .954                       # 가운데 채의 용마루 x, 높이, 물매
YF, YS, YB = -1.45, -.30, 2.85                        # 가운데 채 앞벽, 오른쪽 벽, 뒷벽


def sweep(x):
    """오른쪽 지붕의 옆모습: 용마루에서 곧게 내려오다 현관 쪽으로 누우며 휜다."""
    if x <= .5:
        return ZR-SL*(x-XR)
    s = (x-.5)/3.3
    return ZR-SL*(.5-XR)-3.3*(.16*s+(SL-.16)/2.5*(1-(1-min(1, s))**2.5))


# ------------------------------------------------------------------ 기와
def kawara(P, a0, a1, n, keep=None, w=.19, lip=.03, seed=1, ends=True, base=True):
    """P(a,b): a는 처마를 따라 가는 자리, b는 처마 0에서 용마루 1까지. 한 장 한 장 빛깔이 다른 납작한 기와."""
    rr = random.Random(seed)
    m = isles(KAWARA, .5, .45, name='kawara')
    prof = ((0, .012), (.2, -.004), (.45, -.006), (.68, .006), (.84, .034), (1, .022))
    k = max(1, round((a1-a0)/w))
    da = (a1-a0)/k
    vs, fs = [], []
    e = 1e-3
    for j in range(n):
        for i in range(k):
            a, b = a0+(i+.5)*da, (j+.5)/n
            if keep and not keep(a, b):
                continue
            tw = rr.uniform(-.006, .006)
            base_i = len(vs)
            for row, (bb, up) in enumerate(((j/n-.012, lip), (min(1, (j+1)/n+.01), .0))):
                for q, hz in prof:
                    aa = a0+(i+q*1.02)*da
                    p = Vector(P(aa, bb))
                    ta = Vector(P(aa+e, bb))-Vector(P(aa-e, bb))
                    tb = Vector(P(aa, bb+e))-Vector(P(aa, bb-e))
                    nn = ta.cross(tb).normalized()
                    if nn.z < 0:
                        nn = -nn
                    vs.append(p+nn*(up+hz+tw))
                    if row == 0:
                        vs.append(p+nn*(up+hz+tw-.034))
            c = len(prof)
            for q in range(c-1):
                fs.append((base_i+2*q, base_i+2*q+2, base_i+2*c+q+1, base_i+2*c+q))
                fs.append((base_i+2*q+1, base_i+2*q+3, base_i+2*q+2, base_i+2*q))
    mesh(vs, fs, m)
    if ends:                                          # 처마 끝 둥근 막새
        with Bits(0) as b:
            dm = mat('#8a9099', .6, vary=.15, edge=.4)
            for i in range(k):
                a = a0+(i+.84)*da
                if keep and not keep(a, .01):
                    continue
                p, q = Vector(P(a, 0)), Vector(P(a, .03))
                t = (p-q).normalized()
                b.cyl(p-t*.03+Vector((0, 0, .02)), p+t*.035+Vector((0, 0, .02)), .045, dm, n=9)


def under(P, a0, a1, n=12, na=10, keepb=None, th=.09):
    """기와 밑의 널과 두께."""
    surface(lambda u, v: Vector(P(a0+(a1-a0)*u, v*(keepb(a0+(a1-a0)*u) if keepb else 1)))-Vector((0, 0, th/2+.05)), na, n, mat('#7b5a40', .8, vary=.2, edge=.1), th)


def ridge(pts, r=.075, ends=True):
    ridge_line(pts, r, plaster_='#4a5059', tile='#666c76', ends=False)
    if ends:                                          # 귀면기와: 둥근 어깨와 뾰족한 머리
        m = mat('#59606a', .65, vary=.2, edge=.45)
        for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            p, q = Vector(p), Vector(q)
            t = (p-q).normalized()
            c = p+t*.04
            beam(tuple(c-t*.05+Vector((0, 0, r*.7))), tuple(c+t*.05+Vector((0, 0, r*.7))), r*1.65, m, n=8)
            ball(c.x, c.y, c.z+r*2.5, r*.85, m, .9, .9, 1.25, sub=2)
            beam(tuple(c+t*.045+Vector((0, 0, r*.75))), tuple(c+t*.075+Vector((0, 0, r*.75))), r*.8, mat('#9aa0a8', .6, vary=.1), n=10)


def barge(pts, h=.2, t=.07, c=TAN, y_=None):
    """박공널. pts는 (x,y,z) 지붕 선. 널은 그 아래로 드리운다."""
    m = mat(c, .7, vary=.14, scale=5, edge=.35)
    dk = mat('#8a6240', .7, vary=.15)
    vs, fs, v2 = [], [], []
    for x, y, z in pts:
        for zz in (z+.02, z-h):
            for yy in (y, y+t):
                vs.append((x, yy, zz))
        for zz in (z+.02, z-.055):
            for yy in (y-.03, y+.01):
                v2.append((x, yy, zz))
    for i in range(len(pts)-1):
        a, b = i*4, i*4+4
        fs += [(a, b, b+2, a+2), (a+1, a+3, b+3, b+1), (a, a+1, b+1, b), (a+2, b+2, b+3, a+3)]
    e = len(vs)-4
    fs += [(0, 2, 3, 1), (e, e+1, e+3, e+2)]
    mesh(vs, fs, m)
    mesh(v2, fs, dk)


# ------------------------------------------------------------------ 구멍 뚫린 벽돌 벽
def wall(pos, u0, u1, z0, top, holes=(), m=None, face='y', depth=.15, step=.11, sign=1):
    """face 'y'는 앞벽(y=pos), 'x'는 옆벽(x=pos, +X쪽이 겉). holes: (u0,u1,z0,z1 또는 함수)"""
    m = m or brick(**BR)
    top = top if callable(top) else (lambda u, v=top: v)
    hs = [(a, b, c, d if callable(d) else (lambda u, v=d: v)) for a, b, c, d in holes]
    cut = sorted({round(k, 4) for k in [u0, u1]+[h[0] for h in hs]+[h[1] for h in hs]})
    us = []
    for a, b in zip(cut, cut[1:]):
        n = max(1, math.ceil((b-a)/step))
        us += [a+(b-a)*i/n for i in range(n)]
    us.append(cut[-1])
    P = (lambda u, z, d=0: (u, pos+d, z)) if face == 'y' else (lambda u, z, d=0: (pos-d, u, z))
    vs, fs = [], []

    def quad(*p):
        n = len(vs)
        vs.extend(p)
        fs.append((n, n+1, n+2, n+3))
    for a, b in zip(us, us[1:]):
        c = (a+b)/2
        inn = sorted([h for h in hs if h[0] < c < h[1]], key=lambda h: h[2])
        za = zb = z0
        for h in inn:
            if h[2] > za:
                quad(P(a, za), P(b, zb), P(b, h[2]), P(a, h[2]))
            quad(P(a, h[2], depth), P(a, h[2]), P(b, h[2]), P(b, h[2], depth))
            quad(P(a, h[3](a)), P(a, h[3](a), depth), P(b, h[3](b), depth), P(b, h[3](b)))
            za, zb = h[3](a), h[3](b)
        quad(P(a, za), P(b, zb), P(b, top(b)), P(a, top(a)))
    for h in hs:
        quad(P(h[0], h[2]), P(h[0], h[2], depth), P(h[0], h[3](h[0]), depth), P(h[0], h[3](h[0])))
        quad(P(h[1], h[2], depth), P(h[1], h[2]), P(h[1], h[3](h[1])), P(h[1], h[3](h[1]), depth))
    mesh(vs, fs, m)


def sash(b, x, y, z, w, h, pane, nx=2, ny=4, face='y', lintel=True):
    """갈색 오르내리창: 벽 속으로 들어앉은 틀, 위아래 두 짝, 가는 살, 돌 창턱, 세워 쌓은 벽돌 인방."""
    fr, dk = mat(WOOD, .6, vary=.18, edge=.4), mat('#8a5a38', .6, vary=.12, edge=.4)
    st = mat('#cfc7b6', .85, vary=.15, edge=.4)

    def bx(a, d, zz, ww, dd, hh, m):
        if face == 'y':
            b.box(x+a, y+d, zz, ww, dd, hh, m)
        else:
            b.box(x-d, y+a, zz, dd, ww, hh, m)
    bx(0, .13, z, w, .03, h, pane)
    f = .045
    for s in (-1, 1):
        bx(s*(w/2-f/2), .085, z, f, .08, h, fr)
        bx(0, .085, z if s < 0 else z+h-f, w, .08, f, fr)
    bx(0, .08, z+h*.5-f*.5, w-f, .07, f*.95, dk)
    for i in range(1, nx):
        bx(-w/2+w*i/nx, .1, z, .02, .03, h, dk)
    for j in range(1, ny):
        if j*2 != ny:
            bx(0, .1, z+h*j/ny, w-f, .03, .02, dk)
    bx(0, -.012, z-.055, w+.1, .1, .055, st)
    if lintel:
        k = max(4, round((w+.12)/.052))
        c = (mat('#a4472f', .85, vary=.2), mat('#bb5b40', .85, vary=.2), mat('#8a3a28', .85, vary=.2))
        for i in range(k):
            bx(-(w+.12)/2+(i+.5)*(w+.12)/k, .0, z+h+.004, (w+.12)/k-.011, .035, .115, c[(i*7) % 3])


def chimney(x, y, z0, z1, w=.3):
    m = brick(**{**BR, 'w': .17, 'h': .075})
    c = mat('#8f4632', .85, vary=.2, edge=.35)
    s = mat('#c9b9a4', .9, vary=.2, edge=.35)
    with Bits(.008) as b:
        b.box(x, y, z0, w*1.3, w*1.3, .55, m)
        b.box(x, y, z0+.55, w*1.3, w*1.3, .07, m, taper=.8)
        b.box(x, y, z0+.5, w, w, z1-z0-.5, m)
        b.box(x, y, z1-.16, w*1.16, w*1.16, .07, c)
        b.box(x, y, z1-.09, w*1.32, w*1.32, .09, c)
        b.box(x, y, z1, w*1.2, w*1.2, .04, s)
        b.box(x, y, z1+.03, w*.62, w*.62, .03, mat('#2e2825', .9, vary=.1))
        b.box(x, y, z0-.02, w*1.55, w*1.55, .1, mat('#7f858d', .6, vary=.1))          # 빗물막이


# ------------------------------------------------------------------ 집
def house(lit):
    pane = glass('#d5e4e6', '#4b6670', .1, 0, 4) if not lit else mat('#ffa845', .4, vary=.3, scale=5, glow=.9)
    dark = mat('#2c211c', .9, vary=.1, edge=0)
    m = brick(**BR)
    st = brick('#b9b4a8', '#a19c91', '#77736a', .5, .2, .014)
    z = .17
    L0, L1 = -4.42, XR-1.275                          # 왼채
    C0, C1 = XR-1.275, XR+1.275                       # 가운데 채
    S1 = 3.58                                         # 현관 끝 기둥
    R0, R1 = 3.36, 4.42                               # 오른채
    YL, YR, YLB = -.75, .35, 2.3
    # 돌 기단
    with Bits(.012) as b:
        b.box((L0+L1)/2, (YL+YLB)/2, 0, L1-L0+.1, YLB-YL+.1, z+.03, st)
        b.box((C0+C1)/2, (YF+YB)/2, 0, C1-C0+.1, YB-YF+.1, z+.03, st)
        b.box((C1+S1)/2-.05, (YS+YB)/2, 0, S1-C1, YB-YS+.1, z+.03, st)
        b.box((C1+1.5)/2, -.55, 0, 1.5-C1+.1, .75, z+.03, st)
        b.box((R0+R1)/2, (YR+YB)/2, 0, R1-R0+.1, YB-YR+.1, z+.03, st)
        b.box(2.75, -.42, 0, 1.75, .5, z*.62, mat('#c9c2b4', .9, vary=.15, edge=.4))
        # 속을 채워 빛이 새지 않게
        b.box((L0+L1)/2, (YL+YLB)/2+.1, z, L1-L0-.3, YLB-YL-.3, 1.5, dark)
        b.box((C0+C1)/2, (YF+YB)/2+.1, z, C1-C0-.3, YB-YF-.3, 3.5, dark)
        b.box((C1+1.7)/2, 1.6, z, 1.9-C1, 3.4, 1.9, dark)
    ztop = lambda x: ZR-SL*abs(x-XR)-.12
    W = []                                            # 창 목록 (면, 자리...)
    # 가운데 채 앞벽
    holes = []
    for x, zz, w, h in ((-1.99, .48, .4, 1.06), (-1.52, .48, .4, 1.06), (-1.99, 2.3, .4, .96), (-1.52, 2.3, .4, .96), (-.7, 2.3, .4, .96), (XR, 4.12, .22, .32)):
        holes.append((x-w/2, x+w/2, zz, zz+h))
        W.append((x, YF, zz, w, h, 'y', 4 if h > .5 else 2))
    holes.append((-.86, -.5, z, 1.28))
    wall(YF, C0, C1, z, ztop, holes)
    wall(C1, YF, YS+.05, z, sweep(C1)-.12, [(-1.02, -.74, 2.35, 3.2)], face='x')
    W.append((C1, -.88, 2.35, .28, .85, 'x', 4))
    wall(C0, YF, YB, z, 3.85, face='x')
    # 오른쪽: 휘어 내리는 지붕 아래의 벽과 아치
    arch = lambda a, b: (lambda x: 1.22+.27*(1-((x-(a+b)/2)/((b-a)/2))**2))
    A1, A2 = (1.98, 2.62), (2.86, 3.40)
    holes = [(1.62, 1.86, .62, 1.42), (A1[0], A1[1], z+.02, arch(*A1)), (A2[0], A2[1], z+.02, arch(*A2))]
    for x in (.62, 1.04):
        holes.append((x-.15, x+.15, 2.32, 3.0 if x < .8 else 2.86))
        W.append((x, YS, 2.32, .3, .68 if x < .8 else .54, 'y', 4))
    W.append((1.74, YS, .62, .24, .8, 'y', 4))
    wall(YS, C1, S1, z*.6, lambda x: sweep(x)-.12, holes, depth=.2)
    wall(S1, YS, YR+.1, z*.6, sweep(S1)-.12, [(-.12, .24, z*.6, 1.4)], face='x', depth=.15)
    # 앞쪽으로 나온 낮은 달개와 네모난 작은 창들
    YE = -.92
    holes = []
    for i in range(4):
        x = .40+i*.31
        holes.append((x-.085, x+.085, .98, 1.27))
        W.append((x, YE, .98, .17, .29, 'y', 2))
    wall(YE, C1, 1.5, z, 1.66, holes)
    wall(1.5, YE, YS, z, lambda y: 1.62+.62*(y-YE)/(YS-YE), face='x')
    # 왼채와 오른채
    holes = []
    for x in (-4.02, -3.62, -2.98):
        holes.append((x-.16, x+.16, .62, 1.42))
        W.append((x, YL, .62, .32, .8, 'y', 4))
    wall(YL, L0, L1, z, 1.86, holes)
    holes = [(3.74, 3.98, .55, 1.4), (4.06, 4.30, .55, 1.4), (3.98, 4.12, 2.12, 2.32)]
    W += [(3.86, YR, .55, .24, .85, 'y', 4), (4.18, YR, .55, .24, .85, 'y', 4), (4.05, YR, 2.12, .14, .2, 'y', 2)]
    XG, ZG, SG = 4.0, 2.95, .92
    wall(YR, R0, R1, z, lambda x: ZG-SG*abs(x-XG)-.1, holes)
    hs = [(y-.14, y+.14, .55, 1.4) for y in (1.0, 1.5, 2.4)]
    W += [(R1, y, .55, .28, .85, 'x', 4) for y in (1.0, 1.5, 2.4)]
    wall(R1, YR, YB, z, ZG-SG*(R1-XG)-.1, hs, face='x')
    with Bits(.006) as b:
        for x, y, zz, w, h, f, ny in W:
            sash(b, x, y, zz, w, h, pane, 2, ny, f)
        # 흰 뒷문
        wh = mat('#e3e4e0', .55, vary=.05, edge=.3)
        b.box(-.68, YF+.08, z, .36, .04, 1.11, wh)
        for zz in (.32, .82):
            b.box(-.68, YF+.055, zz, .24, .02, .36, mat('#d0d3d0', .55, vary=.04))
        b.box(-.55, YF+.04, .72, .03, .05, .06, mat('#8d8a80', .3, metal=.6, vary=0))
        b.box(-.68, YF-.1, 0, .52, .22, .12, mat('#c9c2b4', .9, vary=.15, edge=.4))
        # 현관 안: 뒷벽, 나무문, 등
        b.box(2.65, .26, z, 1.9, .08, 1.9, m)
        dr = planks('#b27a45', '#74482a', .09, 'z')
        b.box(2.3, .21, z+.03, .56, .05, 1.2, mat(WOOD, .6, vary=.15))
        b.box(2.3, .185, z+.03, .44, .04, 1.12, dr)
        b.box(2.3, .165, .72, .28, .03, .4, pane)
        b.box(2.3, .15, .72, .025, .02, .4, dr)
        b.box(2.3, .15, .90, .28, .02, .025, dr)
        b.box(2.14, .14, .62, .03, .05, .08, mat('#e0b354', .3, metal=.7, vary=0))
        b.box(3.12, .20, .55, .4, .05, .78, mat(WOOD, .6, vary=.15))
        b.box(3.12, .185, .6, .32, .04, .68, pane)
        b.box(3.12, .165, .6, .025, .03, .68, dr)
        b.box(3.12, .165, .92, .32, .03, .025, dr)
        b.box(2.72, -.05, z+.03, 1.6, .55, .02, brick('#b98a6c', '#a3775c', '#8a6a52', .24, .12, .012, flat=True))
        # 아치의 기둥: 돌 홍예받침과 돌 굽
        pale = mat('#e2dac8', .85, vary=.12, edge=.4)
        for x, w in ((1.94, .13), (2.74, .30), (3.49, .24)):
            b.box(x, YS+.08, 1.13, w+.03, .3, .13, pale)
            b.box(x, YS+.08, .02, w+.05, .32, .2, pale)
        # 홍예 벽돌
        cs = (mat('#a4472f', .85, vary=.2), mat('#c06246', .85, vary=.2), mat('#8a3a28', .85, vary=.2))
        for a, c in (A1, A2):
            f = arch(a, c)
            n = 13
            for i in range(n):
                x0, x1 = a+(c-a)*i/n, a+(c-a)*(i+1)/n
                xm = (x0+x1)/2
                b.box(xm, YS-.005, f(xm)+.005, (x1-x0)*.8, .04, .17, cs[i*5 % 3], ry=math.atan(-(f(x1)-f(x0))/(x1-x0))*1.0)
    # ---- 지붕
    yf = YF-.3
    # 가운데 채: 왼 비탈 전체, 오른 비탈은 앞머리만
    len_ = SL*1.625
    left = lambda y, b: (XR-1.625*(1-b), y, ZR-len_*(1-b)+.05)
    kawara(left, yf, YB+.25, 10, seed=1)
    under(left, yf, YB+.25)
    ys = YS-.27
    rf = lambda y, b: (XR+1.625*(1-b), y, ZR-len_*(1-b)+.05)
    kawara(rf, yf, ys, 10, seed=2)
    under(rf, yf, ys, na=4)
    # 휘어 내리는 지붕
    XE = 3.86
    tab = [(XR+(XE-XR)*i/200) for i in range(201)]
    arc = [0]
    for a, b in zip(tab, tab[1:]):
        arc.append(arc[-1]+math.hypot(b-a, sweep(b)-sweep(a)))

    def xs(b):
        d = max(0, min(1, 1-b))*arc[-1]
        i = min(199, max(k for k in range(201) if arc[k] <= d))
        return tab[i]+(tab[i+1]-tab[i])*(d-arc[i])/(arc[i+1]-arc[i])
    cache = {}

    def sw(y, b):
        k = round(b, 4)
        if k not in cache:
            d = 1-b
            cache[k] = xs(b)+(XR-XE)*0 if 0 <= b <= 1 else (XE-b*arc[-1]*.98 if b < 0 else XR-(b-1))
        x = cache[k]
        return (x, y, sweep(x)+.05)
    kawara(sw, ys, YB+.25, 25, seed=3)
    under(sw, ys, YB+.25, n=30, na=4)
    # 왼채: 앞 비탈과 왼쪽 우진각
    e = .32
    y0, y1 = YL-e, YLB+e
    ym = (y0+y1)/2
    HD = (y1-y0)/2
    zl, HL = 1.86, 1.42
    x0 = L0-.24
    cur = lambda b: HL*(.86*b+.14*b*b)
    front = lambda x, b: (x, y0+HD*b, zl+cur(b))
    back = lambda x, b: (x, y1-HD*b, zl+cur(b))
    kawara(front, x0, C0+.1, 11, keep=lambda x, b: x-x0 > HD*.72*b-.05, seed=4)
    kawara(back, x0, C0+.1, 11, keep=lambda x, b: x-x0 > HD*.72*b-.05, seed=5, ends=False)
    side = lambda y, b: (x0+HD*.72*b, y, zl+cur(b))
    kawara(side, y0, y1, 11, keep=lambda y, b: abs(y-ym) < HD*(1-b)+.05, seed=6)
    mesh([(x0, y0, zl-.1), (C0+.1, y0, zl-.1), (C0+.1, ym, zl+HL-.12), (x0+HD*.72, ym, zl+HL-.12), (x0, y1, zl-.1), (C0+.1, y1, zl-.1)],
         [(0, 1, 2, 3), (0, 3, 4), (3, 2, 5, 4), (0, 4, 5, 1)], mat('#7b5a40', .8, vary=.2, edge=.1))
    ridge([(x0+HD*.72-.04, ym, zl+HL+.06), ((x0+C0)/2, ym, zl+HL+.03), (C0+.05, ym, zl+HL+.05)], .07)
    for f in (front, back):
        ridge([Vector(f(x0+HD*.72*b, b))+Vector((0, 0, .06)) for b in (.03, .25, .5, .75, .98)], .05, ends=False)
        p = f(x0, 0)
        ball(p[0]+.05, p[1]+(.05 if f is front else -.05), p[2]+.12, .075, mat('#59606a', .65, vary=.2, edge=.45), 1, 1, 1.2, sub=2)
    # 오른채: 앞을 보는 낮은 박공
    yr = YR-.28
    hw = .66
    for s in (-1, 1):
        g = lambda y, b, s=s: (XG+s*hw*(1-b), y, ZG-SG*hw*(1-b)+.04)
        kawara(g, yr, YB+.25, 4, seed=8+s, w=.18)
        under(g, yr, YB+.25, na=4, n=3)
    ridge([(XG, yr-.02, ZG+.09), (XG, 1.5, ZG+.07), (XG, YB+.27, ZG+.09)], .065)
    # 달개 지붕
    lean = lambda x, b: (x, YE-.24+(.24+YS-YE)*b, 1.62+.66*b)
    kawara(lean, C1-.02, 1.66, 5, seed=11, w=.17)
    under(lean, C1, 1.66, n=3, na=3)
    ridge([(C1+.02, YS-.03, 2.33), (.9, YS-.03, 2.32), (1.66, YS-.03, 2.33)], .035, ends=False)
    ridge([Vector(lean(1.62, b))+Vector((0, 0, .06)) for b in (0, .3, .6, .95)], .035, ends=False)
    # 용마루와 박공널
    ridge([(XR, yf-.02, ZR+.15), (XR, -.6, ZR+.11), (XR, .9, ZR+.09), (XR, 2.0, ZR+.11), (XR, YB+.27, ZR+.15)], .1)
    for s in (-1, 1):                                 # 박공 끝의 내림기와
        ridge([Vector((XR+s*1.625*(1-b), yf+.06, ZR-len_*(1-b)+.10)) for b in (.0, .3, .6, .95)], .042, ends=False)
    pts = [(XR+s_*1.68, yf, ZR-SL*1.68+.02) for s_ in (-1,)]+[(XR, yf, ZR+.02)]+[(XR+1.68, yf, ZR-SL*1.68+.02)]
    barge(pts, .24)
    X = [.30+(XE-.30)*i/26 for i in range(27)]
    barge([(x, ys, sweep(x)+.03) for x in X], .23)
    ridge([(x, ys+.06, sweep(x)+.10) for x in X], .042, ends=False)
    barge([(XG-hw-.03, yr, ZG-SG*(hw+.03)+.02), (XG, yr, ZG+.02), (XG+hw+.03, yr, ZG-SG*(hw+.03)+.02)], .17)
    for s in (-1, 1):
        ridge([Vector((XG+s*hw*(1-b), yr+.05, ZG-SG*hw*(1-b)+.08)) for b in (0, .3, .6, .95)], .034, ends=False)
    with Bits(.006) as b:
        tn, bn = mat(TAN, .7, vary=.14, scale=5, edge=.35), mat('#8a6240', .7, vary=.15)
        # 도리 끝: 박공널 밑에서 벽을 받친다
        for x, zz in ((XR, ZR-.36), (XR-1.22, ZR-SL*1.22-.33), (XR+1.22, ZR-SL*1.22-.33), (XR-.62, ZR-SL*.62-.34), (XR+.62, ZR-SL*.62-.34)):
            b.box(x, YF-.12, zz, .11, .3, .13, bn)
        for x in (1.3, 2.1, 2.85, 3.5):
            b.box(x, YS-.2, sweep(x)-.33, .1, .42, .12, bn)
        # 처마 끝널과 물받이
        b.box((x0+C0)/2, y0+.03, zl-.13, C0-x0, .05, .12, tn)
        b.box((C1+1.66)/2, YE-.2, 1.5, 1.66-C1, .05, .11, tn)
        b.box(1.66, (YE-.24+YS)/2, 1.72, .05, .8, .12, tn, rx=.74)
        for i in range(12):
            b.box(x0+.2+i*(C0-x0-.2)/12, y0+.17, zl-.13, .06, .26, .08, bn)
        cu = mat('#7d6a58', .45, metal=.4, vary=.15, edge=.4)
        b.cyl((x0, y0-.04, zl-.02), (C0, y0-.04, zl-.02), .04, cu)
        for x, y, zz in ((L1-.1, YL-.04, zl-.05), (C1+.06, YF+.12, 3.4), (1.56, YS-.04, 1.6)):
            b.cyl((x, y, .1), (x, y, zz), .026, cu)
            for k in range(3):
                b.cyl((x, y, .4+k*zz*.3), (x, y, .45+k*zz*.3), .036, cu)
    # 굴뚝 넷
    chimney(3.02, 1.25, 1.95, 4.75, .32)
    chimney(-3.35, 1.15, 2.7, 4.35, .28)
    chimney(-4.05, 1.95, 2.0, 3.65, .25)
    chimney(-.35, 2.35, 3.9, 5.95, .29)


# ------------------------------------------------------------------ 뜰
def taegeukgi(x, y, z, w=1.32, H=3.3):
    """태극기: 3대 2, 건곤감리, 대각선으로 누운 태극."""
    pole = mat('#eef0ef', .35, metal=.2, vary=0, edge=.3)
    h = w*2/3
    cyl(x, y, z, .16, .1, mat('#c9c2b4', .9, vary=.15), n=8, smooth=False)
    beam((x, y, z), (x, y, z+H), .034, pole, r2=.024)
    ball(x, y, z+H+.05, .065, mat('#eab23c', .3, metal=.6, vary=0), sub=2)
    top = z+H-.12

    def P(u, v, d=0):                                 # u 0..3, v 0..2
        a = u/3
        return (x+.03+w*a*.985, y-.10*math.sin(a*6.2)*a**.5-.05*a-d, top-h+h*v/2-.05*a-.02*math.sin(a*7))
    surface(lambda u, v: P(3*u, 2*v), 24, 8, mat('#ffffff', .7, vary=0, edge=0, dirt=.2), .012)
    red, blue, blk = (mat(c, .65, vary=0, edge=0, dirt=0) for c in ('#d5313c', '#1f4fa3', '#1d1d20'))
    th = -math.atan2(2, 3)
    c, s = math.cos(th), math.sin(th)
    R = lambda a, b: (1.5+a*c-b*s, 1+a*s+b*c)
    n = 12
    for m, sg in ((red, 1), (blue, -1)):
        # 큰 반원과 가운데 물결선 사이를 채운다
        vs, fs = [], []
        for i in range(25):
            a = -.5+i/24
            hi = math.sqrt(max(0, .25-a*a))*sg
            k = .25 if a > 0 else -.25
            mid = math.sqrt(max(0, .0625-(a-k)**2))*(1 if a > 0 else -1)
            for t in (0, .5, 1):
                vs.append(P(*R(a, mid+(hi-mid)*t), .016))
        for i in range(24):
            for j in range(2):
                q = i*3+j
                fs.append((q, q+3, q+4, q+1))
        mesh(vs, fs, m)
    vs, fs = [], []
    for sx, sy, bars in ((-1, 1, (1, 1, 1)), (1, -1, (0, 0, 0)), (1, 1, (0, 1, 0)), (-1, -1, (1, 0, 1))):
        dx, dy = sx*3/math.sqrt(13), sy*2/math.sqrt(13)
        for k, full in enumerate(bars):
            d = .75+1/24+k*.125
            segs = ((-.25, .25),) if full else ((-.25, -.021), (.021, .25))
            for a, b in segs:
                q = len(vs)
                for e, dd in ((a, d-1/24), (b, d-1/24), (b, d+1/24), (a, d+1/24)):
                    vs.append(P(1.5+dx*dd-dy*e, 1+dy*dd+dx*e, .016))
                fs.append((q, q+1, q+2, q+3))
    mesh(vs, fs, blk)


def smooth_loop(pts, k=6):
    """닫힌 부드러운 곡선(캣멀롬)."""
    n = len(pts)
    out = []
    for i in range(n):
        a, b, c, d = (Vector(pts[(i+j) % n]) for j in (-1, 0, 1, 2))
        for q in range(k):
            t = q/k
            out.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return out


def inside(poly):
    def f(x, y):
        r = False
        n = len(poly)
        for i in range(n):
            (x0, y0), (x1, y1) = poly[i][:2], poly[(i+1) % n][:2]
            if (y0 > y) != (y1 > y) and x < (x1-x0)*(y-y0)/(y1-y0)+x0:
                r = not r
        return r
    return f


def lawn_bed(pts, seed, n, t, flowers=None, k=6):
    p = smooth_loop(pts, k)
    gr = mat('#7fa84a', **GRASS)
    prism(p, -.02, .09, gr, 0)
    tube([(a, b, .07) for a, b in p], .05, mat('#cfc9bb', .9, vary=.2, scale=6, edge=.4), closed=True, res=1, smooth=False)
    f = inside(p)
    xs_, ys_ = [a[0] for a in p], [a[1] for a in p]
    lawn(f, lambda x, y: .06, n, .12, seed, flowers=flowers, box_=(min(xs_), max(xs_), min(ys_), max(ys_)))


def gate_pier(x, y, w=.62, h=1.02, lit=False, plaque=True):
    m = brick(**{**BR, 'w': .23, 'h': .085, 'gap': .013})
    gr = mat('#c4bdb0', .9, vary=.3, scale=14, edge=.4)
    with Bits(.014) as b:
        b.box(x, y, 0, w+.06, .52, .1, gr)
        b.box(x, y, .1, w, .46, h, m)
        b.box(x, y, h+.1, w+.14, .6, .15, gr)
        b.box(x, y, h+.25, .16, .16, .04, mat('#22272c', .5, vary=.05))
        if plaque:
            b.box(x-w*.12, y-.24, .62, w*.42, .03, .26, mat('#1f5548', .4, metal=.3, vary=.1, edge=.4))
            for k in range(3):
                b.box(x-w*.12, y-.258, .69+k*.055, w*.3, .008, .02, mat('#d8b75a', .4, metal=.4, vary=0))
    cyl(x, y, h+.28, .04, .1, mat('#22272c', .5, vary=.05), r2=.07, n=10)
    ball(x, y, h+.53, .18, mat('#ffe2a8' if lit else '#f7f4ea', .35, vary=0, glow=2 if lit else 0, edge=0, dirt=.25), sub=3)
    for a in (0, pi/2):
        tube([(x+.187*math.cos(a)*math.sin(q), y+.187*math.sin(a)*math.sin(q), h+.53+.187*math.cos(q)) for q in [2*pi*i/20 for i in range(20)]], .008, mat('#22272c', .5, vary=0), closed=True, res=1, smooth=False)
    cyl(x, y, h+.70, .045, .04, mat('#22272c', .5, vary=.05), r2=.02, n=10)


def topiary(x, y, r, seed=1):
    """깎아 다듬은 둥근 관목."""
    leaves([(x, y, r*.62+.05, r, r*.95, r*.75)], ('#5b8f3c', '#79ab49', '#94c258', '#4b7f38'), .07, 330, seed)


def panel(x, y, rz=0.0, w=.78, c='#c9392f', seed=1):
    """바깥 전시판: 붉은 틀 속 흑백 사진과 글줄."""
    rr = random.Random(seed)
    ph = [mat(k, .7, vary=.35, scale=9, edge=0, dirt=.2) for k in ('#8b8a86', '#b8b5ac', '#6d6c69')]
    with group(at(x, y, .02, rz)):
        with Bits(.008) as b:
            for s in (-1, 1):
                b.box(s*(w/2-.05), .03, 0, .06, .06, .5, mat('#3b3f44', .5, metal=.3, vary=.05))
            b.box(0, 0, .3, w, .07, .92, mat(c, .55, vary=.06, edge=.3))
            b.box(0, -.04, .36, w-.1, .012, .68, mat('#f7efdc', .7, vary=.04, edge=0))
            b.box(-w*.18, -.05, .68, w*.4, .012, .3, ph[seed % 3])
            b.box(-w*.24, -.058, .72, w*.12, .008, .15, ph[(seed+2) % 3])
            b.box(-w*.10, -.058, .72, w*.09, .008, .19, ph[(seed+1) % 3])
            b.box(w*.23, -.05, .78, w*.28, .012, .2, ph[(seed+1) % 3])
            for k in range(5):
                b.box(-w*.02+rr.uniform(-.03, 0), -.05, .42+k*.045, w*(.66 if k % 4 else .5), .01, .016, mat('#4a4640', .7, vary=0))
            b.box(-w*.2, -.045, 1.09, w*.42, .01, .05, mat('#fff4dc', .7, vary=0))


def bench(x, y, rz=0.0):
    wd = planks('#b98150', '#6d4527', .07, 'x')
    ir = mat('#2f3a3d', .5, metal=.4, vary=.05, edge=.4)
    with group(at(x, y, 0, rz)):
        with Bits(.008) as b:
            for s in (-.5, .5):
                b.box(s, .02, 0, .05, .34, .05, ir)
                b.box(s, .14, 0, .05, .05, .62, ir, rx=-.12)
                b.box(s, -.12, 0, .05, .05, .3, ir)
                b.box(s, .02, .28, .05, .34, .04, ir)
            for k in range(3):
                b.box(0, -.12+k*.12, .32, 1.2, .1, .035, wd)
            for k in range(2):
                b.box(0, .20+k*.02, .43+k*.13, 1.2, .035, .1, wd, rx=-.12)


def old_car(x, y, rz=0.0, s=1.0):
    """1950년대의 검은 의전차: 둥근 앞지느러미, 흰 띠 타이어, 크롬 범퍼."""
    blk = mat('#262a33', .16, vary=.05, coat=1, edge=.55, dirt=.3)
    chrome = mat('#dfe4e8', .12, metal=.9, vary=0, edge=.2, dirt=.3)
    gl = mat('#9fc4d4', .06, vary=.08, edge=.2, dirt=.2)
    with group(at(x, y, 0, rz, s)):
        def hull(u, v):                               # u 뒤→앞, v 둘레
            X = -1.0+2.0*u
            wd = .36*(1-.16*max(0, (u-.55)/.45)**2-.12*max(0, (.18-u)/.18)**2)
            top = .50 if u < .2 else .52
            top -= .06*max(0, (u-.8)/.2)**2+.14*max(0, (.16-u)/.16)**1.5
            a = pi*v
            c, sn = math.cos(a), math.sin(a)
            return (X, -wd*math.copysign(abs(c)**.45, c), .17+(top-.17)*abs(sn)**.5)
        surface(hull, 30, 16, blk)
        for e, nx_ in ((0, -1), (1, 1)):
            P = [hull(e, i/16) for i in range(17)]
            mesh(P, [tuple(range(17))], blk)

        def cabin(u, v):
            X = -.62+1.02*u
            t = math.sin(pi*max(0, min(1, u)))**.42
            a = pi*v
            c, sn = math.cos(a), math.sin(a)
            return (X, -.30*math.copysign(abs(c)**.5, c)*(1-.12*abs(sn)), .46+.31*t*abs(sn)**.6)
        surface(cabin, 22, 14, blk)

        def pane(u0, u1, v0, v1):                     # 차체를 따라 휜 유리와 크롬 테
            def f(u, v, k=1.035):
                q = Vector(cabin(u0+(u1-u0)*u, v0+(v1-v0)*v))
                c = Vector((-.11, 0, .55))
                return c+(q-c)*k
            surface(f, 6, 6, gl)
            tube([f(a, b, 1.045) for a, b in ((0, 0), (.5, 0), (1, 0), (1, .5), (1, 1), (.5, 1), (0, 1), (0, .5))], .011, chrome, closed=True, res=1, smooth=False)
        pane(.80, .975, .22, .78)
        pane(.03, .17, .28, .72)
        for v0, v1 in ((.045, .20), (.80, .955)):
            pane(.24, .47, v0, v1)
            pane(.51, .75, v0, v1)
        with Bits(.01) as b:
            for q in (-1, 1):
                b.box(-.18, q*.352, .33, .92, .012, .018, chrome)
                b.box(.02, q*.36, .42, .1, .02, .02, chrome)
            for X in (1.03, -1.03):
                b.box(X, 0, .2, .05, .7, .075, chrome)
                for q in (-.2, .2):
                    b.box(X*1.02, q, .17, .05, .05, .14, chrome)
            for k in range(6):                                              # 앞 창살
                b.box(.985, 0, .28+k*.027, .03, .34-.02*k, .012, chrome)
            b.box(.62, 0, .515, .62, .025, .02, chrome)
        for q in (-1, 1):
            for X in (-.6, .62):
                ball(X, q*.30, .28, .23, blk, 1.25, .45, .92, sub=3)
                cyl(X, q*.40-.05*q, .155, .155, .09, mat('#23211f', .8, vary=.05), n=20, rot=(-q*pi/2, 0, 0))
                cyl(X, q*.435-.04*q, .155, .115, .05, mat('#f4f1e8', .5, vary=0), n=20, rot=(-q*pi/2, 0, 0))
                cyl(X, q*.445-.04*q, .155, .07, .055, chrome, n=16, rot=(-q*pi/2, 0, 0))
            ball(.98, q*.25, .40, .068, mat('#fff6d8', .15, vary=0, glow=1.2), .7, 1, 1, sub=3)
            cyl(.945, q*.25, .40, .08, .03, chrome, n=16, rot=(0, pi/2, 0))
            ball(-.97, q*.235, .34, .04, mat('#d43a2c', .3, vary=0), sub=2)


def radio(x, y, rz=0.0):
    """라디오 방송 자리: 나무 연단 위 옛 마이크 둘과 진공관 라디오."""
    wd = planks('#a86f3e', '#6b4124', .1, 'z')
    ch = mat('#d9dde0', .2, metal=.8, vary=0, edge=.2)
    with group(at(x, y, 0, rz)):
        with Bits(.012) as b:
            b.box(0, 0, 0, .95, .75, .1, mat('#cfc3ae', .9, vary=.15, edge=.4))
            b.box(-.1, 0, .1, .5, .36, .62, wd)
            b.box(-.1, -.02, .72, .6, .44, .05, mat('#7a4c2b', .5, vary=.15, edge=.4), rx=.12)
            b.box(.32, -.08, .1, .24, .24, .3, wd)
            b.box(.32, -.08, .4, .3, .2, .22, mat('#8a4f2a', .35, vary=.15, coat=.4, edge=.4))
            b.box(.27, -.185, .44, .14, .012, .13, mat('#e8c98a', .7, vary=.2, scale=20))
            for k in range(4):
                b.box(.22+k*.033, -.195, .44, .01, .01, .13, mat('#5a3218', .6, vary=0))
            b.box(.405, -.185, .51, .07, .012, .05, mat('#ffe6a8', .4, vary=0, glow=2))
        for q in (-.09, .09):
            tube([(-.1+q*.4, .05, .76), (-.1+q*.6, -.02, .9), (-.1+q, -.12, .98)], .012, ch)
            cyl(-.1+q, -.13, .94, .042, .12, ch, n=12)
            for k in range(3):
                cyl(-.1+q, -.13, .955+k*.035, .045, .012, mat('#50565c', .5, vary=0), n=12)
        for k in (.36, .43):
            cyl(k, -.19, .47, .015, .02, mat('#f3e2b8', .4, vary=0), n=10, rot=(pi/2, 0, 0))


def pot(x, y, c='#f0506a'):
    m = mat('#6b4a38', .5, vary=.15, coat=.3, edge=.4)
    cyl(x, y, .02, .11, .2, m, r2=.16, n=16)
    cyl(x, y, .2, .175, .04, m, n=16)
    shrub(x, y, .2, .15, 3, 'broad', (c, '#ffffff'), .06)


def signpost(x, y):
    """검은 길잡이판: 화살표만 있다."""
    k, w = mat('#23272b', .5, vary=.05, edge=.4), mat('#f4f1e6', .6, vary=0, edge=0, dirt=0)
    with Bits(.006) as b:
        b.box(x, y, .0, .34, .22, .05, k)
        for q in (-.13, .13):
            b.box(x+q, y, 0, .03, .03, .78, k)
        for zz, d in ((.62, -1), (.42, 1)):
            b.box(x, y, zz, .46, .05, .15, k)
            b.box(x+d*.02, y-.03, zz+.065, .2, .012, .022, w)
            b.quad([(x+d*.18, y-.034, zz+.076), (x+d*.1, y-.034, zz+.12), (x+d*.1, y-.034, zz+.032)], w)


def build(t):
    drive = brick('#d39a78', '#bd7f60', '#e6c9ad', .30, .15, .012, flat=True, bump=.3, dirt=.45)
    floor(drive)
    # 뒤뜰
    if not kit.NOFLOOR:
        prism([p for p in rounded(9.5, 9.7, .85, 8) if p[1] > 0]+[(-4.75, 2.7), (4.75, 2.7)], -.02, .05, mat('#7fa84a', **GRASS), 0)
    with group(Matrix.Translation((0, .35, 0)) @ Matrix.Diagonal((1, 1, 1.1, 1))):
        house(t >= 3)
    A = [(-4.62, -1.0), (-4.62, -2.25), (-3.4, -2.5), (-1.7, -2.35), (0, -2.45), (1.15, -2.2), (1.72, -1.6), (1.55, -1.0), (-1, -1.2)]
    lawn_bed(A, 1, 520 if t else 380, t, ('#ffffff', '#ffd95a') if t else None)
    B = [(-4.62, -3.2), (-3.6, -3.3), (-2.2, -3.25), (-1.05, -3.55), (-.95, -4.35), (-1.9, -4.72), (-4.0, -4.72), (-4.68, -4.3)]
    lawn_bed(B, 2, 420 if t else 300, t, ('#ffffff', '#f3a6c0') if t else None)
    C = [(4.62, -.2), (4.05, -.35), (3.95, -1.5), (4.15, -2.7), (4.0, -3.6), (4.3, -4.4), (4.66, -4.2), (4.72, -2)]
    lawn_bed(C, 3, 200, t)
    # 대문: 넓은 왼 기둥과 오른 기둥, 그 사이 돌 문지방과 노란 길잡이 띠
    lit = t >= 3
    gate_pier(-.15, -4.38, .92, 1.0, lit)
    gate_pier(3.35, -4.38, .66, 1.0, lit)
    with Bits(.008) as b:
        gr = mat('#bdb6a8', .9, vary=.2, scale=8, edge=.35)
        for i in range(6):
            b.box(.58+i*.48, -4.42, -.01, .46, .34, .05, gr)
        b.box(1.78, -4.14, -.01, 2.75, .13, .045, mat('#f0bb35', .7, vary=.08))
        for i in range(34):
            for j in (-1, 1):
                b.box(.46+i*.08, -4.14+j*.032, .034, .03, .03, .014, mat('#ffd35a', .7, vary=0))
        ir = mat('#2b3136', .45, metal=.4, vary=.05, edge=.4)            # 접어 둔 쇠문
        for s, x in ((1, .42), (-1, 2.92)):
            for k in range(7):
                b.cyl((x+s*.0, -4.2+k*.09, .06), (x, -4.2+k*.09, .86), .013, ir)
            for zz in (.12, .78):
                b.cyl((x, -4.24, zz), (x, -3.62, zz), .018, ir)
    taegeukgi(-4.4, -2.72, 0, 1.3, 2.75)
    pot(1.72, -.62)
    pot(3.78, -.42, '#ffd34d')
    signpost(1.95, -1.55)
    for x, y, r, sd in ((-3.35, -1.35, .3, 1), (-2.75, -1.45, .24, 2), (.75, -1.35, .25, 3), (4.32, -1.0, .27, 5)):
        topiary(x, y, r, sd)
    crag(1.12, -1.72, .05, .26, 4, ('#a89f92', '#c4bbab', '#877f74'), sz=.8)
    crag(-2.05, -1.95, .05, .2, 7, ('#a89f92', '#c4bbab', '#877f74'), sz=.8)
    if t >= 1:
        clipped(-2.65, -2.05, .05, 1.75, 3, NIWA)
        clipped(1.2, -1.5, .05, 1.3, 2, NIWA)
        for x, y, q, sd in ((4.3, 3.3, .34, 11), (4.45, 2.6, .24, 12), (-4.3, 3.1, .3, 13)):
            topiary(x, y, q, sd)
        leafy(-3.9, 3.95, 0, 2.7, 3, 'light', size=.095)
        leafy(1.9, 4.1, 0, 2.6, 5, 'light', size=.095)
        leafy(3.95, 4.05, 0, 2.5, 8, 'light', size=.095)
        folk(2.3, -2.0, 0, .84, '#4f86c6', '#d8cdb8', 5, pose='walk', face=pi/2-.3, bag='#f2b632')
        folk(2.75, -2.1, 0, .78, '#f2efe6', '#e06a5a', 6, pose='walk', face=pi/2, dress=True, long=True)
    if t >= 2:
        panel(-3.95, -3.85, .12, seed=1)
        panel(-3.08, -3.72, .04, seed=2)
        panel(-2.2, -3.80, -.06, seed=3)
        bench(4.12, -2.55, -1.05)
        flowerbed(-1.35, -2.0, .06, .32, ('#ff7f9a', '#ffd34d', '#ffffff'), 4)
        flowerbed(.2, -1.95, .06, .34, ('#f25c7a', '#ffb3c7', '#fff0f4'), 5)
        kid = (('#f6d14a', '#e8503c'), ('#7cc6e8', '#f2b632'), ('#ffffff', '#4a8fd0'))
        for i, (c, bg) in enumerate(kid):                                # 견학 온 아이들
            folk(-3.45+i*.5, -4.22-.05*(i % 2), .07, .6, c, '#3c5583', 20+i, face=pi/2+.1*i, bag=bg, hat='#f6cf3e' if i != 1 else None)
        folk(-1.65, -4.0, .07, .84, '#3f8f7a', '#4b4640', 31, face=pi-.4, pose='wave', long=True)
        for x, y in ((.42, -2.72), (3.72, -1.75)):
            lamp_post(x, y, 0, 1.15, lit=t >= 3)
    if t >= 3:
        old_car(1.6, -3.12, -.42, 1.08)
        radio(-1.28, -2.88, .1)
        folk(-1.36, -2.5, 0, .84, '#6b7486', '#4a5160', 44, face=-pi/2)
        folk(3.05, -1.0, 0, .84, '#e8dcc0', '#6f5a48', 45, face=-pi/2-.3, hat='#c9a46a')
        folk(3.35, -2.35, 0, .82, '#ef7f6a', '#3f5f8f', 47, pose='wave', face=pi)
