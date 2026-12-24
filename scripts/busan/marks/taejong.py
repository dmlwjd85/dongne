"""6 태종대 영도등대: 층층 바위 벼랑 끝의 흰 원통 등대. 접시처럼 넓은 머리, 바다로 내려가는 계단을 지붕에 인 쐐기꼴 건물, 신선바위와 유람선."""
from fine import *


# ------------------------------------------------------------------ 바위: 켜와 덩이마다 색이 다른 그물
def tuck(x, y, inset=.27):
    """둥근 모서리 칸 안으로 밀어 넣는다."""
    a, b, r = W/2-inset, D/2-inset*1.28, 1.0-inset*.5
    x, y = max(-a, min(a, x)), max(-b, min(b, y))
    dx, dy = abs(x)-(a-r), abs(y)-(b-r)
    if dx > 0 and dy > 0:
        q = math.hypot(dx, dy)
        if q > r:
            x, y = math.copysign(a-r+dx*r/q, x), math.copysign(b-r+dy*r/q, y)
    return x, y


def tint_mat(name='strata', rough=.92, bump=.55, wet=True):
    """그물에 적어 둔 색(tint)에 결과 얼룩, 물에 젖은 아랫도리를 입힌다."""
    key = ('tint', name, rough, bump, wet)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat(name, rough, .25)
    a = nt.nodes.new('ShaderNodeAttribute')
    a.attribute_name = 'tint'
    P = coords(nt)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.1, 1.1, 9)
    nt.links.new(P, mp.inputs['Vector'])
    fine_ = noise_node(nt, mp.outputs[0], 2.2, 6, .4)
    big = noise_node(nt, P, 1.5, 5)
    col = mixc(nt, 1.0, a.outputs['Color'], ramp(nt, fine_, (.3, (.70, .69, .68)), (.7, (1.22, 1.2, 1.15))), 'MULTIPLY')
    col = mixc(nt, 1.0, col, ramp(nt, big, (.3, (.80, .80, .82)), (.7, (1.14, 1.12, 1.08))), 'MULTIPLY')
    if wet:
        sp = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(P, sp.inputs[0])
        col = mixc(nt, 1.0, col, ramp(nt, sp.outputs[2], (.04, (.44, .50, .50)), (.24, (1, 1, 1))), 'MULTIPLY')
    nt.links.new(aged(nt, col, .38, .72, .4), b.inputs['Base Color'])
    bumped(nt, b, fine_, bump, .08)
    MATS[key] = m
    return m


def tinted(vs, fs, cols, m):
    ob = mesh(vs, fs, m)
    at_ = ob.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT')
    at_.data.foreach_set('color', [c for q in cols for c in (*q[:3], 1)])
    return ob


TAN = tuple(hexc(c)[:3] for c in ('#c09468', '#b0865f', '#cea87c', '#a97b55', '#d8b990', '#bb8a5e'))
GREY = tuple(hexc(c)[:3] for c in ('#7d776d', '#6f6a62', '#8d867a', '#878176', '#646059'))


def strata(line, z0, zt, seed=1, closed=False, dip=.035, bench=1.05, slope=.20, tan=TAN, grey=GREY, rough=1.0, layer=(.10, .24), step=.055):
    """가로 켜와 세로 마디로 갈라진 벼랑. line은 바다 쪽을 오른편에 두고 도는 윤곽, zt(x,y)는 윗면 높이. 윗테두리를 돌려준다."""
    rr = random.Random(seed)
    P = [Vector(p) for p in line]+([Vector(line[0])] if closed else [])
    L = [0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1]+(b-a).length)
    N = int(L[-1]/step)
    base = []
    for k in range(N+(0 if closed else 1)):
        s = min(L[-1]*k/N, L[-1]-1e-5)
        i = max(j for j in range(len(P)-1) if L[j] <= s)
        base.append((P[i].lerp(P[i+1], (s-L[i])/(L[i+1]-L[i])), s))
    n = len(base)
    R = 7
    idx = (lambda i: i % n) if closed else (lambda i: max(0, min(n-1, i)))
    pts = [sum((base[idx(k+j)][0] for j in range(-R, R+1)), Vector((0, 0)))/(2*R+1) for k in range(n)]
    nor = []
    for k in range(n):
        t = pts[idx(k+3)]-pts[idx(k-3)]
        nor.append(Vector((t.y, -t.x)).normalized())
    top = max(zt(p.x, p.y) for p in pts)+.4
    # 켜: 아래는 두꺼운 잿빛 덩이, 위는 얇은 황토빛 켜
    lay, z = [], z0
    while z < top:
        h = rr.uniform(*layer)*(1.9 if z < bench-.1 else 1)
        lay.append((z, h))
        z += h
    rows = []
    major, s = [], rr.uniform(.2, .8)                # 여러 켜를 가로지르는 큰 금
    while s < L[-1]:
        major.append((s, rr.uniform(.5, 1.2), rr.uniform(-.35, .35)))
        s += rr.uniform(.8, 2.3)
    prev = None
    for li, (z, h) in enumerate(lay):
        low = z < bench-.1
        cuts, s = [0], 0
        while s < L[-1]:
            s += rr.uniform(.35, .95) if low else rr.uniform(.22, .9)
            cuts.append(s)
        off = [rr.gauss(0, .075 if low else .045)*rough for _ in cuts]
        pal = grey if low else tan
        c0 = rr.choice(pal)
        cols = [tuple(c*k_ for c in (rr.choice(pal) if rr.random() < .55 else c0)) for k_ in [rr.uniform(.84, 1.12) for _ in cuts]]
        led = rr.uniform(-.05, .06)*rough
        if prev and prev[0] == low and rr.random() < (.72 if low else .38):   # 위아래 켜가 한 덩이로 붙은 곳
            cuts, off = prev[1], [q+rr.gauss(0, .012) for q in prev[2]]
            cols = [tuple(c*k_ for c in q) for q in prev[3] for k_ in (rr.uniform(.94, 1.06),)]
            led = prev[4]
        prev = (low, cuts, off, cols, led)
        rows.append((z, h, low, cuts, off, cols, led))
    vs, cs = [], []
    zs = []
    for z, h, low, cuts, off, cols, led in rows:
        for f in (0, .12, .55, .92):
            zs.append((z+h*f, f, low, cuts, off, cols, led))
    m = len(zs)
    done = {}                                                    # 윗면에 닿은 자리에서는 더 나아가지 않는다
    for zz, f, low, cuts, off, cols, led in zs:
        i = 0
        for k in range(n):
            s = base[k][1]
            while i+1 < len(cuts) and cuts[i+1] <= s:
                i += 1
            p, nn = pts[k], nor[k]
            zcap = zt(p.x, p.y)
            Z = min(zz+dip*p.x, zcap)
            Z = max(Z, z0)
            d = min(s-cuts[i], (cuts[i+1] if i+1 < len(cuts) else 99)-s)
            joint = max(0, 1-d/.07)
            gul = noise.noise(Vector((s*.75, seed*3.1, Z*.12)))
            g2 = noise.noise(Vector((s*2.1, seed*1.3, Z*.5)))
            mj = 0
            for ms, dp, ln in major:
                mj = max(mj, dp*max(0, 1-abs(s-ms-ln*Z-.05*noise.noise(Vector((Z*3, ms, 0))))/.13))
            o = off[i]+led-.065*joint*rough-slope*(Z-z0)-.24*mj*rough
            o += (.36*min(0, gul+.05)*2.0+.10*gul)*rough+.09*g2*rough
            if Z > bench+.02:
                o -= .13*rough
            if f in (0, .92):
                o -= .035*rough
            X, Y = p.x+nn.x*o, p.y+nn.y*o
            if k in done:
                X, Y = done[k]
            elif Z >= zcap-1e-6:
                done[k] = X, Y
            vs.append((*tuck(X, Y), Z))
            q = (1-.42*joint)*(1-.5*min(1, mj))*(.78 if f == 0 else 1.05 if f == .92 else 1)*(1+.22*noise.noise(Vector((s*1.1, Z*1.6, seed*2))))
            cs.append(tuple(c*q for c in cols[i]))
    nk = n if closed else n-1
    fs = [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(m-1) for k in range(nk)]
    tinted(vs, fs, cs, tint_mat())
    return [vs[(m-1)*n+k] for k in range(n)]


def spans(rim, nx, back=None):
    """윤곽 안을 x마다 앞뒤 두 점으로 자른다."""
    xs = [p[0] for p in rim]
    x0, x1 = min(xs)+.004, max(xs)-.004
    out = []
    pts = list(rim)
    for i in range(nx+1):
        x = x0+(x1-x0)*i/nx
        ys = []
        for a, b in zip(pts, pts[1:]+pts[:1]):
            if (a[0]-x)*(b[0]-x) < 0:
                t = (x-a[0])/(b[0]-a[0])
                ys.append(a[1]+(b[1]-a[1])*t)
        if len(ys) >= 2:
            out.append((x, min(ys), max(ys)))
    return out


def cap(rim, hf, m, nx=90, ny=30, tint=None):
    sp = spans(rim, nx)
    vs = [(*tuck(x, a+(b-a)*j/ny), hf(x, a+(b-a)*j/ny)) for x, a, b in sp for j in range(ny+1)]
    k = ny+1
    fs = [(i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1) for i in range(len(sp)-1) for j in range(ny)]
    if tint:
        return tinted(vs, fs, [tint(v[0], v[1]) for v in vs], m)
    return mesh(vs, fs, m, smooth=True)


def flecks(spots, m=None, seed=1, z=.035):
    """물 위의 포말 조각. spots: (x, y, 크기)"""
    rr = random.Random(seed)
    vs, fs = [], []
    for x, y, r in spots:
        if not clip_xy(x, y, .32):
            continue
        n = len(vs)
        a0, st, tw = rr.uniform(0, 6), rr.uniform(1.2, 2.2), rr.uniform(-.4, .4)
        zz = z+rr.uniform(0, .012)
        for k in range(7):
            a = a0+k*2*pi/7
            q = r*rr.uniform(.6, 1.15)
            dx, dy = q*st*math.cos(a), q*.62*math.sin(a)
            vs.append((x+dx*math.cos(tw)-dy*math.sin(tw), y+dx*math.sin(tw)+dy*math.cos(tw), zz))
        fs.append(tuple(range(n, n+7)))
    mesh(vs, fs, m or mat('#f4fffd', .6, vary=.03, edge=0, dirt=.15))


# ------------------------------------------------------------------ 등대
def lighthouse(x, y, z, h, lit=False):
    """살짝 가늘어지는 흰 원통, 세로로 난 둥근 창 넷, 관제탑 같은 넓적한 머리."""
    wt = plaster('#efeee8', '#b0ad9f', .20, .6)
    rim = mat('#e6e7e1', .45, vary=.04, edge=.45, dirt=.55)
    dk = mat('#2c3f45', .3, vary=.1, edge=.2)
    r0, r1 = .60, .47
    cyl(x, y, z-.3, r0+.10, .42, rim, n=48, b=.02)
    cyl(x, y, z, r0, h, wt, r2=r1, n=56)
    R = lambda zz: r0+(r1-r0)*(zz-z)/h
    for k in range(1, 6):                                       # 콘크리트 이음매
        zz = z+h*k/6
        cyl(x, y, zz, R(zz)+.004, .012, mat('#d9d7cd', .7, vary=.05, edge=0), n=48)
    a = -pi/2-.12
    for k in range(4):                                          # 둥근 창
        zz = z+h*(.40+.155*k)
        q = Vector((x+R(zz)*math.cos(a), y+R(zz)*math.sin(a), zz))
        d = Vector((math.cos(a), math.sin(a), .05))
        beam(q-d*.05, q+d*.035, .135, rim, n=24)
        beam(q-d*.02, q+d*.042, .098, dk, n=20)
        beam(q-d*.02, q+d*.047, .05, mat('#ffe6a0', .4, vary=0, glow=3) if lit else mat('#7fb7bd', .15, vary=.1, edge=0), n=16)
    zt = z+h
    # 접시: 줄기에서 부드럽게 벌어진다
    prof = [(r1, -.10), (r1+.05, 0), (r1+.20, .10), (r1+.42, .19), (r1+.60, .26), (r1+.64, .31), (r1+.64, .38), (r1+.58, .385)]

    def dish(u, v):
        i = min(len(prof)-2, int(v*(len(prof)-1)))
        f = v*(len(prof)-1)-i
        r, q = prof[i][0]+(prof[i+1][0]-prof[i][0])*f, prof[i][1]+(prof[i+1][1]-prof[i][1])*f
        return (x+r*math.cos(2*pi*u), y+r*math.sin(2*pi*u), zt+q)
    surface(dish, 64, 21, rim)
    z1 = zt+.38
    cyl(x, y, z1-.01, r1+.62, .03, mat('#cfd4d3', .7, vary=.08), n=64)
    railing([(x+(r1+.58)*math.cos(i*pi/16), y+(r1+.58)*math.sin(i*pi/16)) for i in range(33)], z1, .15, mat('#dfe5e4', .4, vary=0, edge=.2), .3, .010, 1)
    # 유리 고리: 위로 살짝 벌어진 판유리 24장
    rb, rt, gh = r1+.38, r1+.56, .70
    g = glass('#b4e6d6', '#2f7d70', .08, z1, z1+gh, .35 if lit else 0)
    n = 24
    fr = mat('#dfe7e3', .4, vary=0, edge=.3)
    cyl(x, y, z1, rb+.03, .07, rim, n=64)
    with Bits(0) as b:
        for k in range(n):
            a0, a1 = 2*pi*(k+.05)/n, 2*pi*(k+.95)/n
            P = lambda a, r, zz: (x+r*math.cos(a), y+r*math.sin(a), zz)
            b.quad((P(a0, rb, z1+.06), P(a1, rb, z1+.06), P(a1, rt, z1+gh), P(a0, rt, z1+gh)), g)
            am = 2*pi*k/n
            b.cyl(P(am, rb+.005, z1+.05), P(am, rt+.005, z1+gh), .013, fr, n=5)
    cyl(x, y, z1+.02, rb-.05, gh-.04, mat('#24484a', .5, vary=.1, glow=0), r2=rt-.07, n=40)
    z2 = z1+gh
    cyl(x, y, z2, rt+.04, .08, rim, n=64, b=.02)
    cyl(x, y, z2+.09, rt+.02, .10, rim, r2=rt*.55, n=64)
    for k in range(16):                                         # 지붕 골
        a = k*pi/8
        beam((x+(rt+.0)*math.cos(a), y+(rt+.0)*math.sin(a), z2+.10), (x+rt*.55*math.cos(a), y+rt*.55*math.sin(a), z2+.19), .014, mat('#a9b2b0', .5, vary=0), n=4)
    cyl(x, y, z2+.18, .40, .10, mat('#e6eae8', .5, vary=.04), n=40)
    dm = mat('#6f8fa0', .35, metal=.25, vary=.08, edge=.5)
    ball(x, y, z2+.27, .35, dm, 1, 1, .74, sub=4)
    for k in range(8):
        a = k*pi/4
        tube([(x+.352*math.cos(a)*math.cos(e), y+.352*math.sin(a)*math.cos(e), z2+.27+.262*math.sin(e)) for e in (0, .4, .8, 1.2, 1.55)], .010, mat('#54717f', .4, vary=0))
    beam((x, y, z2+.5), (x, y, z2+1.05), .020, mat('#8b979c', .4, metal=.5, vary=0), r2=.010)
    ball(x, y, z2+1.06, .035, mat('#e4502f', .4, vary=0, glow=2 if lit else 0), sub=2)
    return zt, z2


# ------------------------------------------------------------------ 전시관: 지붕이 바다로 내려가는 계단인 쐐기꼴 건물
def wedge(z):
    pan = brick('#d3d8da', '#c2c9cd', '#8c969b', .62, .16, .009, off=0.0, bump=.35, rough=.5, dirt=.5)
    lt = mat('#cfd5d6', .5, vary=.05, edge=.4)
    ste = mat('#dcd9d0', .7, vary=.08, edge=.4)
    rail = mat('#5b4334', .6, vary=.08, edge=.35)
    gl, fr = glass('#a5d8d2', '#2c6c72', .08, z, z+2.4), mat('#39454a', .5, vary=.05, edge=.3)
    y0, y1 = .55, 1.75
    A, B, C = -1.75, -.35, 3.15                                  # 왼 끝, 비탈의 시작, 바다 쪽 끝
    zt, zc = z+2.15, z+.62
    prof = [(A, z-.3), (2.25, z-.3), (2.25, z+.02), (C-.12, z+.30), (C, z+.36), (C, zc), (B, zt), (A, zt)]
    n = len(prof)
    vs = [(px, yy, pz) for yy in (y0, y1) for px, pz in prof]
    ob = mesh(vs, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)], pan)
    bevel(ob, .015, 1)
    sl = (zt-zc)/(C-B)
    k = 17
    with Bits(.008) as b:
        for i in range(k):                                       # 지붕 계단
            w = (C-B)/k
            b.box(B+(i+.5)*w, 1.22, zt-sl*(i+.5)*w-.09, w+.01, .80, .12, ste)
            b.box(B+(i+.93)*w, 1.22, zt-sl*(i+.5)*w+.024, .035, .80, .012, mat('#e0a93f', .7, vary=0, edge=0))
        L = math.hypot(C-B, zt-zc)
        for yy in (y0+.05, y1-.05):                              # 비탈을 따라 내려가는 옆막이
            b.box((B+C)/2, yy, (zt+zc)/2+.0, L, .12, .10, lt, ry=math.atan(sl))
        b.box((A+B)/2, (y0+y1)/2, zt, B-A+.04, y1-y0+.05, .07, lt)
        b.box((A+B)/2-.1, (y0+y1)/2+.1, zt+.07, .5, .4, .10, mat('#aeb8bb', .6, vary=.06))
        # 이음매 굵은 세로 줄
        # 가로로 긴 창과 작은 홈창들
        window(b, .10, y0-.02, z+1.10, 1.55, .36, fr, gl, 4, 1, .07)
        window(b, -.62, y0-.02, z+.36, .85, .26, fr, gl, 3, 1, .06)
        for px, pz in ((-1.05, 1.74), (-.80, 1.74), (-.55, 1.74), (1.32, .66), (1.57, .66), (1.82, .66)):
            b.box(px, y0-.012, z+pz, .15, .05, .075, fr)
            b.box(px, y0-.03, z+pz+.075, .18, .06, .02, lt)
        b.box(.28, y0-.01, z, .50, .06, .66, mat('#1f2b30', .4, vary=.05, edge=.1))      # 문
        window(b, .28, y0-.035, z+.02, .40, .56, fr, gl, 2, 1, .05)
        b.box(.28, y0-.13, z+.68, .70, .30, .05, lt)
        for px in (2.45, 2.75):                                  # 떠 있는 끝을 받치는 기둥
            b.cyl((px, .8, z-.42), (px, .8, z+.2), .05, lt, n=10)
            b.cyl((px, 1.5, z-.42), (px, 1.5, z+.2), .05, lt, n=10)
    for yy in (y0+.05, y1-.05):
        railing([(A+.04, yy, zt+.05), (B, yy, zt+.05), (C-.05, yy, zc+.05)], 0, .26, rail, .42, .014)
    railing([(C-.05, y0+.05, zc+.05), (C-.05, y1-.05, zc+.05)], 0, .26, rail, .42, .014)
    # 뒤쪽: 짙은 초록 비늘창 상자와 흰 덩이
    gd = mat('#2f5148', .5, vary=.1, edge=.25)
    gs = mat('#5f8a7a', .5, vary=.06, edge=.4)
    wt = plaster('#ebeae3', '#a3a598', .22)
    rf = mat('#aebbb9', .8, vary=.14, bump=.2)
    x0, x1, yy, h = -3.05, -.42, 1.72, 2.72
    with Bits(.010) as b:
        b.box((x0+x1)/2, yy+.55, z+1.15, x1-x0, 1.1, h-1.15, gd)
        for i in range(11):                                      # 비늘창
            zz = z+1.26+i*(h-1.42)/10
            b.box((x0+x1)/2, yy-.035, zz, x1-x0+.05, .09, .055, gs, rx=.35)
            b.box(x0-.03, yy+.55, zz, .07, 1.12, .045, gs)
        for i in range(6):
            b.box(x0+.02+i*(x1-x0-.04)/5, yy-.03, z+1.18, .035, .05, h-1.24, gd)
        b.box((x0+x1)/2, yy+.55, z+h, x1-x0+.12, 1.2, .07, mat('#d3d8d5', .5, vary=.04, edge=.4))
        b.box((x0+x1)/2, yy+.55, z+h+.05, x1-x0-.1, 1.0, .03, rf)
        b.box(-1.0, yy+.45, z+h+.08, .42, .34, .16, mat('#dfe5e4', .5, vary=.05))       # 옥상 설비
        b.box(-2.3, yy+.65, z+h+.08, .62, .3, .10, mat('#dfe5e4', .5, vary=.05))
        b.cyl((-.62, yy+.3, z+h), (-.62, yy+.3, z+h+.45), .012, fr, n=5)
        # 흰 덩이
        b.box(-3.72, yy+.62, z-.2, 1.42, 1.25, h+.12, wt)
        b.box(-3.72, yy+.62, z+h-.08, 1.50, 1.33, .09, mat('#d9dcd7', .5, vary=.03, edge=.4))
        b.box(-3.72, yy+.66, z+h+.0, 1.26, 1.08, .03, rf)
        window(b, -4.05, yy-.02, z+1.78, .34, .44, fr, gl, 1, 2, .06)
        window(b, -3.45, yy-.02, z+1.78, .46, .44, fr, gl, 2, 1, .06)
        # 아래층: 물러난 벽과 흰 차양
        b.box(-2.40, 1.95, z-.1, 1.6, .9, 1.3, mat('#e9e8e0', .7, vary=.06))
        b.box(-2.38, 1.52, z+.96, 1.42, .75, .10, mat('#f7f7f2', .5, vary=.03, edge=.35))
        window(b, -2.42, 1.48, z+.22, 1.0, .58, fr, gl, 4, 1, .06)


# ------------------------------------------------------------------ 유람선
def cruiser(x, y, z, L=2.1, rz=0.0, people=True):
    """두 층 유람선: 흰 배, 푸른 띠, 창 줄, 위층 난간과 차양."""
    wt = mat('#fbfbf7', .35, vary=.03, coat=.3, edge=.25)
    bl, rd = mat('#1f6fb5', .4, vary=.04), mat('#d8452f', .4, vary=.04)
    gl = glass('#bfe6ee', '#2f6d88', .1, 0, .6)
    dk = planks('#c99a63', '#8a5f38', .07, 'x')
    with group(at(x, y, z, rz, L/2)):
        def side(u, v):                                          # u 고물→이물, v 왼뱃전→용골→오른뱃전
            t = u*2-1
            w = .34*(1-max(0, t)**2.3)*(1-.10*max(0, -t))+.012
            a = (v-.5)*pi
            flare = 1+.10*math.cos(a*0)*(1 if t > 0 else 0)
            return (t*(1+.09*(1-abs(v-.5)*0))*(1+.06*abs(math.sin(a))*(t > 0)), w*math.sin(a)*flare, -.20*math.cos(a)**.7+.20+.13*max(0, t)**2.2*abs(math.sin(a)))
        surface(side, 26, 14, wt, .02)
        edge = [side(i/26, 0) for i in range(27)]+[side(i/26, 1) for i in range(26, -1, -1)]
        tube([(a, b, c+.01) for a, b, c in edge], .022, bl, closed=True, smooth=False)
        for q in (0, 1):
            tube([(p[0]*.995, p[1]*1.03, p[2]-.075) for p in [side(i/26, q) for i in range(1, 26)]], .016, rd, smooth=False)
        prism([(p[0]*.96, p[1]*.92) for p in edge[:27]]+[(p[0]*.96, p[1]*.92) for p in edge[28:-1]], .15, .03, dk, 0)
        with Bits(.008) as b:
            b.box(-.16, 0, .18, 1.10, .46, .22, wt)
            for i in range(8):
                for s in (-1, 1):
                    b.box(-.62+i*.13, s*.232, .245, .10, .02, .10, gl)
            b.box(-.16, 0, .40, 1.22, .56, .025, mat('#eef3f3', .5, vary=.03, edge=.4))
            b.box(.24, 0, .42, .30, .38, .22, wt)                # 조타실
            b.box(.395, 0, .50, .02, .34, .11, gl)
            for s in (-1, 1):
                b.box(.24, s*.195, .50, .22, .02, .11, gl)
            b.box(.24, 0, .64, .38, .46, .025, bl)
            b.box(-.42, 0, .74, .62, .48, .02, bl)               # 위층 차양
            for px in (-.70, -.42, -.14):
                for s in (-1, 1):
                    b.cyl((px, s*.21, .42), (px, s*.21, .74), .010, wt, n=5)
            b.cyl((.18, 0, .66), (.18, 0, 1.02), .012, wt, n=6)
            b.box(.18, 0, .86, .02, .20, .015, wt)
            b.quad(((.17, 0, 1.0), (.17, 0, .90), (.02, .02, .92), (.02, .02, 1.02)), rd)
            for i in range(4):                                   # 의자
                b.box(-.62+i*.14, 0, .425, .05, .32, .07, mat('#ef8b3a', .6, vary=.04))
        railing([(.40, -.25), (-.74, -.25), (-.74, .25), (.40, .25)], .425, .13, wt, .18, .007)
        railing([(.52, -.24, .22), (.80, -.17, .26), (1.02, 0, .32), (.80, .17, .26), (.52, .24, .22)], 0, .12, wt, .16, .007)
        for px, s in ((.6, 1), (.6, -1), (-.3, 1), (-.3, -1)):   # 구명환
            tube([(px+.045*math.cos(a), s*(.30 if px < .5 else .27), .10+.045*math.sin(a)) for a in [k*pi/4 for k in range(8)]], .013, mat('#f06a35', .5, vary=0), closed=True)
        if people:
            for i, (px, py, c) in enumerate(((-.05, -.12, '#f2b632'), (-.05, .1, '#4aa3c8'), (.62, -.06, '#e9654f'), (.72, .07, '#6ab04c'), (-.60, -.16, '#ef6a9e'))):
                folk(px, py, .43 if px < .4 else .19, .27, c, '#2f4f86', 20+i, face=(-pi/2, pi/2, -.3, .4, -2.4)[i], pose='wave' if i in (2, 4) else 'stand')


def wake(x, y, L, rz, seed=3):
    """배 뒤로 벌어지는 V자 물이랑."""
    rr = random.Random(seed)
    S = []
    c, s = math.cos(rz), math.sin(rz)

    def put(a, b, r):
        S.append((x+a*c-b*s, y+a*s+b*c, r))
    for _ in range(900):
        d = rr.random()**1.25
        side = rr.choice((-1, 1))
        put(.55-d*L, side*(.16+d*L*.23)+rr.gauss(0, .03+.07*d), rr.uniform(.018, .06)*(1.15-.7*d))
    for _ in range(620):                                         # 가운데 휘저은 물
        d = rr.random()**1.5
        put(-.85-d*(L-.9), rr.gauss(0, .10+.10*d), rr.uniform(.018, .058)*(1.15-.75*d))
    for _ in range(90):                                          # 이물의 물보라
        d = rr.random()
        put(1.0-d*.5, rr.choice((-1, 1))*(.05+d*.28)+rr.gauss(0, .02), rr.uniform(.03, .06))
    flecks(S, seed=seed)


def flights(P, w=.40):
    """벼랑을 갈지자로 내려가는 난간 달린 계단과 물가의 나루."""
    st = mat('#cbbba0', .85, vary=.12, scale=5, edge=.4)
    rl = mat('#5b4334', .6, vary=.08, edge=.35)
    V = [Vector(p) for p in P]
    with Bits(.006) as b:
        for p, q in zip(V, V[1:]):
            d = q-p
            L = math.hypot(d.x, d.y)
            rz = math.atan2(d.y, d.x)
            sd = Vector((-d.y, d.x, 0)).normalized()*(w/2-.02)
            if abs(d.z) < .05:                                   # 꺾이는 참
                m = (p+q)/2
                b.box(m.x-.12, m.y, p.z-.05, .62, L+w+.02, .07, st)
                for a, c in ((-.38, -.38), (-.38, .38), (.12, -.38)):
                    b.cyl((m.x+a, m.y+c, -.1), (m.x+a, m.y+c, p.z), .035, rl, n=7)
                b.cyl((m.x-.41, m.y-.42, p.z+.28), (m.x-.41, m.y+.42, p.z+.28), .018, rl, n=6)
                for c in (-.42, 0, .42):
                    b.cyl((m.x-.41, m.y+c, p.z), (m.x-.41, m.y+c, p.z+.30), .018, rl, n=6)
                continue
            n = max(3, int(abs(d.z)/.075))
            for i in range(n):
                c = p.lerp(q, (i+.5)/n)
                b.box(c.x, c.y, c.z-.06, L/n+.03, w, .06, st, rz=rz)
            for s in (-1, 1):
                a, c = p+sd*s, q+sd*s
                b.cyl(a-Vector((0, 0, .06)), c-Vector((0, 0, .06)), .030, rl, n=6)
                for h in (.28, .15):
                    b.cyl(a+Vector((0, 0, h)), c+Vector((0, 0, h)), .018 if h > .2 else .011, rl, n=6)
                k = max(2, int(L/.36))
                for i in range(k+1):
                    e = a.lerp(c, i/k)
                    b.cyl(e-Vector((0, 0, .05)), e+Vector((0, 0, .30)), .018, rl, n=6)
            for f in (.33, .72):
                e = p.lerp(q, f)
                b.cyl((e.x, e.y, -.1), (e.x, e.y, e.z-.05), .035, rl, n=7)
        e = V[-1]                                                # 나루
        b.box(e.x+.42, e.y-.10, e.z-.10, 1.05, .70, .08, planks('#c08a55', '#7a5232', .12, 'y'))
        for a in (-.04, .42, .88):
            for c in (-.40, .20):
                b.cyl((e.x+a, e.y+c, -.1), (e.x+a, e.y+c, e.z+.14), .040, rl, n=8)


# ------------------------------------------------------------------ 신선바위
def sinseon(cx, cy, zt=1.0):
    """너른 황토빛 너럭바위: 나란히 갈라진 금, 홀로 선 망부석."""
    out = [(-2.05, .40), (-1.95, -.35), (-1.55, -.95), (-.75, -1.22), (.1, -1.42), (.95, -1.40), (1.5, -1.05), (1.75, -.3), (1.70, .62), (1.1, 1.15), (.1, 1.18), (-.9, 1.15), (-1.65, .95)]
    pal = tuple(hexc(c)[:3] for c in ('#c98f63', '#d8a679', '#bd8158', '#e0b78c', '#cf9a6c'))
    tilt = lambda x, y: zt+.05*(x-cx)-.10*(y-cy)*-1*.6
    rim = strata([(cx+a, cy+b) for a, b in out], -.15, tilt, 11, True, 0, bench=.36, slope=.16, tan=pal, grey=tuple(hexc(c)[:3] for c in ('#8f7b66', '#a18a70', '#7f6f5f')), rough=.8, layer=(.10, .22), step=.05)
    rr = random.Random(5)
    ang = .42
    ca, sa = math.cos(ang), math.sin(ang)
    lines = [-1.9]
    while lines[-1] < 1.9:
        lines.append(lines[-1]+rr.uniform(.16, .52))
    cross = [[-3+rr.uniform(0, .4)] for _ in lines]
    for c in cross:
        while c[-1] < 3:
            c.append(c[-1]+rr.uniform(.8, 2.6))
    lev = {}

    def cell(x, y):
        u, v = (x-cx)*ca+(y-cy)*sa, -(x-cx)*sa+(y-cy)*ca
        v += .05*noise.noise(Vector((u*1.2, v*.4, 3)))
        u += .05*noise.noise(Vector((v*2, u*.5, 9)))
        i = max(j for j in range(len(lines)) if lines[j] <= v or j == 0)
        q = cross[i]
        k = max(j for j in range(len(q)) if q[j] <= u or j == 0)
        d1 = min(abs(v-lines[i]), abs((lines[i+1] if i+1 < len(lines) else 9)-v))
        d2 = min(abs(u-q[k]), abs((q[k+1] if k+1 < len(q) else 9)-u))
        if (i, k) not in lev:
            r2 = random.Random(i*37+k)
            lev[i, k] = (.035*(i-len(lines)/2)+r2.uniform(-.03, .05), r2.choice(pal), r2.uniform(.88, 1.1))
        return max(0, 1-d1/.045), max(0, 1-d2/.035), lev[i, k]

    def hf(x, y):
        a, b, (h, _, _) = cell(x, y)
        r1 = noise.noise(Vector((x*3, y*3, 0)))
        fis = max(0, 1-abs(noise.noise(Vector(((x*ca+y*sa)*.7, (y*ca-x*sa)*3.2, 7))))/.05)      # 잔금
        return tilt(x, y)+.02+h-.11*a-.07*b+.045*r1+.022*noise.noise(Vector((x*9, y*9, 2)))-.03*fis

    def tn(x, y):
        a, b, (_, c, k) = cell(x, y)
        fis = max(0, 1-abs(noise.noise(Vector(((x*ca+y*sa)*.7, (y*ca-x*sa)*3.2, 7))))/.05)
        q = k*(1-.62*max(a, b*.8))*(1-.30*fis)*(1+.30*noise.noise(Vector((x*2.3, y*2.3, 4)))+.18*noise.noise(Vector((x*8, y*8, 1))))
        g = max(0, noise.noise(Vector((x*1.6, y*1.6, 11)))-.12)*1.6                             # 바랜 자리
        c = tuple(p*(1-g)+w*g for p, w in zip(c, (.62, .52, .40)))
        return tuple(min(.8, p*q) for p in c)
    cap(rim, hf, tint_mat('ledge', bump=.6, wet=False), 96, 74, tn)
    # 망부석
    mx, my = cx+1.15, cy+.55
    vs = []
    prof = [(0, .20), (.12, .18), (.35, .15), (.52, .165), (.62, .15), (.74, .10), (.80, .115), (.92, .125), (1.02, .095), (1.08, .04)]
    N = 11
    for zz, r in prof:
        for k in range(N):
            a = 2*pi*k/N
            q = r*(1+.25*noise.noise(Vector((math.cos(a)*2, math.sin(a)*2, zz*3))))
            vs.append((mx+q*math.cos(a)+.03*math.sin(zz*4), my+q*.85*math.sin(a), hf(mx, my)-.04+zz))
    m = len(prof)
    tinted(vs, [(j*N+k, j*N+(k+1) % N, (j+1)*N+(k+1) % N, (j+1)*N+k) for j in range(m-1) for k in range(N)]+[tuple((m-1)*N+k for k in range(N))],
           [tuple(c*(.95+.15*math.sin(v[2]*31)) for c in hexc('#a98a6a')[:3]) for v in vs], tint_mat('ledge', bump=.35, wet=False))
    return hf


# ------------------------------------------------------------------ 짜임
def ground(x, y):
    """벼랑 윗면: 왼쪽 산비탈은 높고 바다 쪽 끝으로 내려간다."""
    s = lambda a, b, v: (lambda q: q*q*(3-2*q))(max(0, min(1, (v-a)/(b-a))))
    z = 1.95-.42*s(1.5, 2.7, x)
    z += .75*s(-3.2, -4.6, x)*s(2.4, .9, y)
    z += 1.0*s(2.9, 4.6, y)*s(3.2, 1.6, x)
    return z


def build(t):
    floor(sea('#07507c', '#1486a0', '#58cdc6', 1.0, 1.0, .5, 1.5))
    line = [(-4.95, -.75), (-4.1, -1.3), (-3.1, -.95), (-2.2, -1.42), (-1.1, -1.12), (-.2, -1.5), (.9, -1.15), (1.8, -1.38), (2.9, -1.12), (3.95, -.4), (4.3, .7), (4.05, 1.7), (3.2, 2.5), (2.9, 3.6), (3.0, 4.9)]
    z = 1.95
    rim = strata(line, -.2, ground, 4)
    grass = mat('#86ab52', **GRASS)
    cap(rim+[(2.6, 4.66), (-4.7, 4.66)], lambda x, y: ground(x, y)-.02, grass, 100, 60)
    edge = [p for p in rim if p[1] < 2.2]
    E = sorted(edge)

    def front(x):
        return min((abs(p[0]-x), p[1]) for p in edge)[1]
    inb = lambda x, y: -4.15 < x < 3.4 and -.4 < y < 2.0 or -4.5 < x < 0 and 1.4 < y < 3.0 or 1.6 < x < 3.7 and -.2 < y < 2.0
    lawn(lambda x, y: x < 3.6 and y > front(x)+.10 and not inb(x, y) and not (y < .5 and y > front(x)+.34 and x > -4), lambda x, y: ground(x, y)-.02, 2600, .12, 3, flowers=('#ffd95a', '#ffffff', '#f08a5a') if t else None, box_=(-4.6, 3.6, -1.1, 4.4))
    # 갯바위와 벼랑 밑에 굴러 내린 돌
    rr = random.Random(12)
    for i, (x, y, r) in enumerate(((-3.75, -1.75, .46), (-3.2, -1.62, .24), (-3.45, -2.05, .16), (-1.35, -1.72, .30), (-1.0, -1.9, .17), (.55, -1.75, .42), (.12, -2.0, .22), (.98, -1.98, .18), (4.1, -1.05, .42), (3.72, -1.3, .2), (4.45, -.55, .2), (4.45, 1.9, .30))):
        crag(x, y, .02, r, i+3, ('#857c6f', '#a3947e', '#645d54'), .8)
    crag(-4.0, -2.95, 0, .52, 21, ('#857c6f', '#a3947e', '#645d54'), .75)
    crag(-3.95, -3.65, 0, .26, 22, ('#857c6f', '#a3947e', '#645d54'), .6)
    # 뒷산 숲
    bl = {'broad': [], 'dark': [], 'light': []}
    for j, (yy, zz) in enumerate(((3.25, .35), (3.75, .75), (4.2, 1.15))):
        for i in range(11):
            x = -4.25+i*.66+rr.uniform(-.12, .12)+(.3 if j % 2 else 0)
            if x > 2.7 or (j == 0 and x > .2 and x < 2.0):
                continue
            q = rr.uniform(.40, .56)
            y = min(4.25, yy+rr.uniform(-.1, .1))
            bl[rr.choice(('broad', 'broad', 'dark', 'light'))].append((max(-4.2, x), y, ground(x, y)+zz*.55+rr.uniform(-.05, .3), q, q*.9, q*.9))
    for i in range(9):                                           # 오른쪽 물굽이 너머의 숲
        x, y = 3.1+rr.uniform(0, 1.15), 3.55+rr.uniform(0, .75)
        bl[('broad', 'light', 'dark')[i % 3]].append((x, y, .75+.35*(y-3.5)+rr.uniform(0, .35), .42, .38, .42))
    for k, v in bl.items():
        leaves(v, k, .125, 170, len(k))
    crag(3.75, 3.45, .1, .85, 31, ('#a98d68', '#c4a57b', '#857158'), .75, 1.15, .9)
    crag(4.15, 2.95, .05, .42, 32, ('#a98d68', '#c4a57b', '#857158'), .7)
    crag(-4.22, -.12, 1.80, .40, 9, ('#b08a62', '#c9a275', '#94704d'), .8)
    shrub(-3.98, .22, 1.95, .24, 5, 'light', size=.06)
    # 건물과 등대
    dk = mat('#d9d2c2', .85, vary=.12, scale=4, bump=.3, edge=.3)
    ms = brick('#cbb796', '#b29c7b', '#7f6e57', .26, .11, .014)
    prism([(-4.1, 1.45), (-3.95, -.10), (-2.0, -.28), (0, -.32), (1.55, -.28), (1.75, 2.0), (-1.0, 2.6)], z-.42, .43, ms, .02, top=dk)
    for px, py, rz in ((-3.35, .72, 0), (-2.55, .72, 0)):        # 쉼터의 긴 의자와 화분
        with Bits(.006) as b:
            wd = planks('#b77a48', '#6c4324', .06, 'x')
            for i in range(3):
                b.box(px, py-.08+i*.08, z+.17, .58, .065, .03, wd)
            for s in (-.22, .22):
                b.box(px+s, py, z, .05, .22, .17, mat('#59646a', .5, vary=.05, edge=.4))
    for px, py in ((-3.8, 1.12), (-2.95, 1.12), (-2.0, .75)):
        box(px, py, z, .32, .32, .18, mat('#b9ab92', .85, vary=.12), .02)
        shrub(px, py, z+.14, .17, int(px*9)+60, 'light', flowers=('#ff7f9a', '#ffffff'), size=.05)
    # 바다 쪽 전망터
    prism([(1.70, -.24), (2.9, -.12), (3.42, .28), (3.62, .95), (3.45, 1.65), (2.9, 1.95), (1.70, 1.95)], z-.82, .50, ms, .02, top=dk)
    with Bits(.01) as b:                                         # 전망터로 내려가는 디딤
        for i in range(5):
            b.box(1.62+i*.10, .15, z-.36, .11, .78, .31-.062*(i), dk)
    zt, z2 = lighthouse(1.42, 2.42, z, 4.0, t >= 3)
    wedge(z)
    rail = mat('#5b4334', .6, vary=.08, edge=.35)
    railing([(-4.05, -.02, z), (-3.0, -.14, z), (-2.0, -.24, z), (0, -.28, z), (1.55, -.24, z), (2.1, -.17, z-.32), (2.9, -.06, z-.32), (3.38, .30, z-.32), (3.56, .95, z-.32), (3.40, 1.62, z-.32), (2.9, 1.88, z-.32)], 0, .34, rail, .40, .018)
    if t >= 1:
        haesong(-4.05, .75, 2.2, 2.1, 3, pads=5)
        haesong(3.55, 3.7, .7, 2.1, 2, pads=5)
        hf = sinseon(2.72, -3.12, .78)
        folk(-.35, .10, z, .52, '#e9654f', '#3f5f8f', 3)
        folk(-1.0, .08, z, .50, '#f2b632', '#5c4a3a', 5, pose='walk', face=0)
        folk(2.2, -3.0, hf(2.2, -3.0)+.01, .5, '#4aa3c8', '#3b3f58', 6, pose='wave')
        seabird(-.15, -2.35, 1.5, .62, .4)
    if t >= 2:
        flights([(-1.75, -.36, 1.94), (-3.25, -1.12, 1.08), (-3.25, -1.52, 1.08), (-1.95, -1.98, .34)])
        cruiser(-1.75, -3.50, .03, 2.0, pi+.22)
        wake(-1.75, -3.50, 3.6, pi+.22)
        folk(2.75, -2.75, hf(2.75, -2.75)+.01, .5, '#d8432f', '#2f4f86', 7)
        folk(3.05, -3.35, hf(3.05, -3.35)+.01, .5, '#f6f2e6', '#7a5a3e', 8, pose='sit', face=-2.2)
        folk(3.05, .75, z-.31, .50, '#6ab04c', '#3b3f58', 9, face=-.3)
        seabird(3.95, -1.7, 1.9, .52, 1.4)
    if t >= 3:
        P = (1.42-.85, 2.42-.6, zt+.5)
        bunting(P, (-1.6, .7, z+2.45), 13, .10, size=.17)
        bunting((1.42-1.0, 2.42-.15, zt+.55), (-3.7, 1.75, z+2.85), 17, .16, size=.17)
        for i, (x, y) in enumerate(((1.75, -3.35), (3.4, -2.55), (3.65, -3.2))):
            folk(x, y, hf(x, y)+.01, .5, ('#ef6a9e', '#4aa3c8', '#f2b632')[i], ('#3b3f58', '#5c4a3a', '#2f4f86')[i], 30+i, pose=('stand', 'walk', 'wave')[i])
        folk(1.0, .12, z, .50, '#4aa3c8', '#e7dcc4', 12, pose='wave')
        folk(-1.9, .08, z, .52, '#f3efe4', '#c0553f', 14, dress=True)
        for u, c in ((.28, '#e9654f'), (.62, '#f2b632')):      # 지붕 계단을 내려가는 사람
            folk(-.35+3.5*u, 1.2, z+2.18-1.53*u, .46, c, '#2f4f86', int(u*50), pose='walk', face=0)
        for i in range(4):
            lamp_post(-2.7+i*1.42, -.12, z, .62)
        seabird(-3.55, -4.0, 1.5, .5, .7)
