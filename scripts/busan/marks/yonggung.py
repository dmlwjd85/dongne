"""28 해동용궁사: 갯바위 위 돌축대에 층층이 앉은 절. 세 무지개 돌다리, 뒤 솔숲의 하얀 해수관음, 금빛 포대화상과 탑."""
from fine import *
from kit import MATS
from marks.dongnae import paljak, wall_face, line

ROCK = ('#918a7f', '#bdb09b', '#6f685e')
ROCK2 = ('#a0968a', '#cdbfa8', '#7a7166')
ZA, ZB = 1.12, 1.72                             # 아래 마당, 윗마당


# ------------------------------------------------------------------ 땅과 바위
def hill_z(x, y):
    a = max(0, min(1, (y-2.45)/1.7))
    a = a*a*(3-2*a)
    e = max(0, 1-max(0, (abs(x)-3.5)/1.05)**2)
    return ZA+a*e*(1.35+.55*math.exp(-((x+.55)/1.3)**2)+.35*math.exp(-((x+3.4)/.9)**2))+.05*noise.noise(Vector((x, y, 3)))


def forest(t):
    """뒤 언덕: 풀빛 언덕 위에 둥근 숲과 해송."""
    g = mat('#7da24e', **GRASS)
    surface(lambda u, v: (-4.5+9.0*u, 2.3+2.2*v*(1-.20*abs(2*u-1)**6), hill_z(-4.5+9.0*u, 2.3+2.2*v)), 44, 18, g)
    rr = random.Random(5)
    bl, b2 = [], []
    for x, y, r in ((-2.75, 3.95, .50), (-2.05, 3.55, .42), (-1.75, 4.1, .52), (.75, 3.75, .50), (.45, 4.2, .42), (1.35, 4.15, .55), (2.2, 4.2, .5), (3.05, 4.15, .5), (3.75, 3.85, .46), (-1.35, 3.2, .34), (.25, 3.3, .36), (4.05, 3.35, .42), (-3.45, 4.1, .44), (-4.0, 4.05, .36), (4.15, 3.95, .40), (-2.4, 3.25, .30), (.05, 2.95, .26), (-.95, 2.95, .24)):
        z = hill_z(x, y)+r*.5
        (bl if rr.random() < .5 else b2).append((x, y, z, r, r*.85, r*.8))
        q = bl if rr.random() < .5 else b2
        for _ in range(2):
            q.append((x+rr.uniform(-.4, .4), y+rr.uniform(-.15, .1), z+rr.uniform(-.05, .2), r*.6, r*.55, r*.55))
    clip = lambda q: [(max(-4.2, min(4.2, x)), min(4.35, y), z, a, b, c) for x, y, z, a, b, c in q]
    leaves(clip(bl), ('#3f7f3c', '#569a45', '#74b252', '#93c765'), .115, 150, 3)
    leaves(clip(b2), ('#4f8d3a', '#6da646', '#8fbf55', '#aed36c'), .115, 150, 4)
    if t >= 1:
        for x, y, h, s in ((-2.3, 4.2, 1.7, 3), (1.75, 4.25, 1.75, 2), (3.35, 4.1, 1.6, 5), (-1.45, 4.35, 1.3, 7)):
            haesong(x, y, hill_z(x, y), h, s, pads=6)


def big_rocks():
    """축대를 떠받치는 갯바위 무리와 앞바다의 바위."""
    for i, (x, y, r, sz, c) in enumerate((
            (-4.0, -.35, .62, 1.10, 0), (-3.25, -.62, .80, .92, 1), (-2.35, -.55, .78, 1.10, 0), (-1.55, -.75, .72, 1.02, 1), (-.95, -1.35, .74, .86, 0), (-2.6, -1.35, .62, .60, 1),
            (-1.75, -1.55, .60, .56, 0), (-3.75, -1.25, .50, .55, 0), (-.25, -.25, .60, 1.1, 1), (.75, .15, .55, 1.0, 0), (1.75, .20, .52, .9, 1), (2.8, .30, .55, .95, 0),
            (3.9, .10, .66, 1.2, 1), (4.1, -.85, .50, 1.35, 0), (4.05, -1.75, .56, 1.05, 1), (3.65, -2.75, .74, .78, 0), (4.08, -3.45, .50, .75, 1), (2.85, -3.15, .52, .58, 1), (3.3, -3.75, .42, .5, 0),
            (-1.05, -2.55, .56, .62, 1), (-1.6, -2.35, .42, .5, 0), (.35, -3.75, .36, .48, 0), (-3.35, -3.05, .74, .62, 0), (-2.65, -3.45, .52, .55, 1), (-3.95, -3.55, .40, .6, 1), (-2.1, -3.1, .34, .42, 0))):
        if kit.NOFLOOR and y < -2.2 and x < 3:                   # 바닥 없는 그림에는 떨어진 바위를 빼 준다
            continue
        crag(x, y, -.08+(.10 if sz > .9 else 0), r, i+3, ROCK if c == 0 else ROCK2, sz, 1.08, .92)
    rr = random.Random(8)
    for i in range(0 if kit.NOFLOOR else 22):                                      # 자잘한 바위
        x, y = rr.choice(((-3.0, -1.9), (-1.6, -2.8), (-.5, -2.9), (2.4, -3.7), (3.4, -1.0), (1.6, -.55), (-4.1, -1.9), (.6, -3.9), (-3.0, -4.0)))
        crag(max(-4.35, min(4.35, x+rr.gauss(0, .35))), y+rr.gauss(0, .16), -.04, rr.uniform(.10, .22), 40+i, rr.choice((ROCK, ROCK2)), .7)


def surf(t):
    """바위에 부딪혀 부서지는 물보라와 밀려오는 물결 띠."""
    if kit.NOFLOOR:
        return
    rr = random.Random(12)
    vs, fs = [], []

    def flake(x, y, z, w, h, a):
        if not clip_xy(x, y, .42):
            return
        k = len(vs)
        c, s = math.cos(a), math.sin(a)
        for i in range(7):
            q = 2*pi*i/7
            r = rr.uniform(.6, 1.2)
            dx, dy = w*r*math.cos(q), h*r*math.sin(q)
            vs.append((x+dx*c-dy*s, y+dx*s+dy*c, z+rr.uniform(0, .01)))
        fs.append(tuple(range(k, k+7)))
    bands = [((-4.4, -2.10), (-3.0, -2.30), (-2.1, -2.62)), ((-1.8, -3.35), (-.6, -3.35), (.5, -3.15), (1.6, -3.0), (2.4, -2.9)), ((-4.2, -4.2), (-2.6, -4.32), (-1.0, -4.05), (.8, -4.28), (2.4, -4.15), (3.6, -4.3))]
    for b in bands:
        for p, q in zip(b, b[1:]):
            L = math.hypot(q[0]-p[0], q[1]-p[1])
            a = math.atan2(q[1]-p[1], q[0]-p[0])
            for _ in range(int(L*30)):
                u = rr.random()
                e = rr.gauss(0, .035)+.09*math.sin((p[0]+(q[0]-p[0])*u)*4.1)
                tail = rr.random() < .35
                flake(p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u+e+(rr.uniform(.05, .28) if tail else 0), .014, rr.uniform(.05, .13)*(.6 if tail else 1), rr.uniform(.010, .026), a+rr.gauss(0, .18))
    mesh(vs, fs, isles(('#ffffff', '#eefcfb', '#d9f5f3', '#ffffff'), .5, .3))
    w = isles(('#ffffff', '#f2fdfd', '#ffffff', '#e2f6f7'), .5, .2, trans=.15)      # 튀는 물방울
    vs, fs = [], []
    for x, y, n, h in ((-3.3, -1.85, 55, .5), (-2.2, -2.05, 60, .55), (-1.0, -3.1, 60, .5), (2.7, -3.65, 55, .45), (-3.3, -3.68, 60, .5), (-2.5, -3.95, 34, .36), (.35, -4.08, 34, .32), (3.9, -3.95, 34, .4)):
        for _ in range(n if t else int(n*.6)):
            q = rr.random()**2.4
            px, py, pz = x+rr.gauss(0, .26*(1-q*.5)), y+rr.gauss(0, .06)-.07+.04*q, .02+q*h*.8
            r = rr.uniform(.012, .046)*(1-.72*q**.6)
            k = len(vs)
            vs += [(px-r, py, pz), (px+r, py, pz), (px, py-r, pz), (px, py+r, pz), (px, py, pz-r), (px, py, pz+r)]
            fs += [(k, k+2, k+5), (k+2, k+1, k+5), (k+1, k+3, k+5), (k+3, k, k+5), (k+2, k, k+4), (k+1, k+2, k+4)]
    mesh(vs, fs, w, True)


# ------------------------------------------------------------------ 돌난간과 축대
def balus(pts, step=.34, h=.34, m=None, ends=True):
    """연꽃 봉오리 기둥의 돌난간: 둥근 돌란대, 구멍 난 난간석."""
    m = m or mat('#e2e0da', .85, vary=.10, scale=5, bump=.3, bscale=20, edge=.4, dirt=.6)
    P = [Vector(p) for p in pts]
    kn = []
    with Bits(.007) as b:
        for i, (p, q) in enumerate(zip(P, P[1:])):
            d = q-p
            n = max(1, round(d.length/step))
            rz = math.atan2(d.y, d.x)
            tilt = -math.asin(max(-1, min(1, d.z/d.length)))
            for k in range(n+(1 if i == len(P)-2 else 0)):
                c = p+d*(k/n)
                b.box(c.x, c.y, c.z-.02, .085, .085, h+.03, m, rz=rz)
                b.box(c.x, c.y, c.z+h*.97, .108, .108, .03, m, rz=rz)
                kn.append(c+Vector((0, 0, h+.055)))
            for k in range(n):
                c = p+d*((k+.5)/n)
                L = d.length/n
                b.box(c.x, c.y, c.z, L, .07, .055, m, rz=rz, ry=tilt)
                b.box(c.x, c.y, c.z+h*.72, L, .062, .055, m, rz=rz, ry=tilt)
                for u in (-.27, 0, .27):
                    b.box(c.x+math.cos(rz)*u*L, c.y+math.sin(rz)*u*L, c.z+.04-d.z/n*0, .046, .05, h*.72-.03, m, rz=rz)
    vs, fs = [], []                                          # 봉오리: 한 덩어리로
    for c in kn:
        k = len(vs)
        prof = ((.032, -.02), (.056, .012), (.052, .05), (.030, .082), (0.004, .105))
        for r, z in prof:
            vs += [(c.x+r*math.cos(i*pi/4), c.y+r*math.sin(i*pi/4), c.z+z) for i in range(8)]
        for j in range(len(prof)-1):
            fs += [(k+j*8+i, k+j*8+(i+1) % 8, k+j*8+8+(i+1) % 8, k+j*8+8+i) for i in range(8)]
    mesh(vs, fs, m, True)


def terrace(outline, z0, z1, wall, top, lip=True):
    prism(outline, z0, z1-z0, wall, .03, top)
    if lip:
        m = mat('#d6d2c8', .88, vary=.12, scale=5, bump=.3, edge=.4)
        with Bits(.01) as b:
            for p, q in zip(outline, outline[1:]):
                if p[1] > 2.2 and q[1] > 2.2:
                    continue
                L = math.hypot(q[0]-p[0], q[1]-p[1])
                n = max(1, round(L/.42))
                rz = math.atan2(q[1]-p[1], q[0]-p[0])
                for i in range(n):
                    u = (i+.5)/n
                    b.box(p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u, z1-.07, L/n-.012, .16, .10, m, rz=rz)


# ------------------------------------------------------------------ 용문석교: 무지개 셋
def bridge(cx, cy, rz, L=4.7, W_=.80):
    face = brick('#c9c8c4', '#a9a8a3', '#77766f', .27, .125, .013, bump=.45)
    ring_m = mat('#dcdad3', .85, vary=.10, scale=5, bump=.3, bscale=20, edge=.45)
    top = lambda x: .98+.50*math.cos(max(-1, min(1, x/(L/2)))*pi/2)**1.1
    A, R, S = (-1.12, 0, 1.12), .43, (.36, .50, .36)          # 무지개 가운데, 반지름, 시작 높이

    def low(x):
        for a, s in zip(A, S):
            if abs(x-a) < R:
                return s+math.sqrt(R*R-(x-a)**2)
        return -.12
    with group(at(cx, cy, 0, rz)):
        xs = []
        for a in A:
            xs += [a-R-1e-4]+[a-R*math.cos(pi*i/18) for i in range(19)]+[a+R+1e-4]
        xs += [-L/2+L*i/40 for i in range(41)]
        xs = sorted(set(round(x, 5) for x in xs))
        vs, fs, so, sf = [], [], [], []
        for x in xs:
            for y in (-W_/2, W_/2):
                vs += [(x, y, low(x)), (x, y, top(x))]
        for i in range(len(xs)-1):
            if abs(low(xs[i])-low(xs[i+1])) > .3 and xs[i+1]-xs[i] < 1e-3:
                continue
            a, b = 4*i, 4*i+4
            fs += [(a, b, b+1, a+1), (b+2, a+2, a+3, b+3)]
        mesh(vs, fs, face)
        inner = brick('#b3b0a8', '#9a978f', '#6f6d66', .27, .125, .013)
        for a, s in zip(A, S):                                 # 무지개 안쪽 면과 다릿발 옆면
            pr = [(a-R, -.12)]+[(a-R*math.cos(pi*i/18), s+R*math.sin(pi*i/18)) for i in range(19)]+[(a+R, -.12)]
            k = len(so)
            so += [(x, y, z) for x, z in pr for y in (-W_/2, W_/2)]
            sf += [(k+2*i, k+2*i+1, k+2*i+3, k+2*i+2) for i in range(len(pr)-1)]
        mesh(so, sf, inner)
        with Bits(.010) as b:
            N = 11
            for a, s in zip(A, S):                             # 홍예돌
                for y0, y1 in ((-W_/2-.045, -W_/2+.06), (W_/2-.06, W_/2+.045)):
                    for i in range(N):
                        t0, t1 = pi*i/N+.02, pi*(i+1)/N-.02
                        v = [Vector((a-r*math.cos(q), y, s+r*math.sin(q))) for y in (y0, y1) for r, q in ((R, t0), (R+.13, t0), (R+.13, t1), (R, t1))]
                        b.put(ring_m, v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
            for x in (-.56, .56):                              # 물가름돌
                b.box(x, -W_/2-.12, -.12, .24, .28, .62, ring_m, taper=.7)
            n = 26                                             # 길바닥 돌과 턱
            fl = [mat(c, .88, vary=.12, scale=5) for c in ('#d8d2c4', '#c9c2b2', '#e2ddd0')]
            for i in range(n):
                x0, x1 = -L/2+L*i/n, -L/2+L*(i+1)/n
                x, z0, z1 = (x0+x1)/2, top(x0), top(x1)
                b.box(x, 0, (z0+z1)/2-.03, L/n-.012, W_-.06, .06, fl[i % 3], ry=-math.atan2(z1-z0, x1-x0))
                for y in (-W_/2, W_/2):
                    b.box(x, y, (z0+z1)/2-.06, L/n*1.03, .16, .10, ring_m, ry=-math.atan2(z1-z0, x1-x0))
        m = 9
        for y in (-W_/2, W_/2):
            balus([(-L/2+L*i/m, y, top(-L/2+L*i/m)+.03) for i in range(m+1)], .5, .30)
    c, s = math.cos(rz), math.sin(rz)
    return lambda u, l=0.0: (cx+u*c-l*s, cy+u*s+l*c, top(u)+.04)


# ------------------------------------------------------------------ 법당
def lattice(b, x, y, z, w, h, frame, pane, leaf=2):
    """살문: 짝마다 교살 무늬, 아래 궁판."""
    b.box(x, y, z, w, .05, h, frame)
    lw = w/leaf
    for k in range(leaf):
        c = x-w/2+(k+.5)*lw
        b.box(c, y-.032, z+h*.30, lw-.06, .012, h*.62, pane)
        b.box(c, y-.032, z+.05, lw-.07, .014, h*.20, dcol('ochre'))
        b.box(c, y-.040, z+.075, lw*.34, .012, h*.12, dcol('red'))
        n = 5
        for i in range(1, n):
            b.box(c-lw/2+.03+i*(lw-.06)/n, y-.040, z+h*.30, .012, .012, h*.62, frame)
        for i in range(1, 6):
            b.box(c, y-.040, z+h*.30+i*h*.62/6, lw-.06, .012, .012, frame)


def hall(x, y, z, w, d, hc, rh, bays, rz=0.0, over=.5, tiers=2, name=None, wall='#efe2c4', door='#2c9484', pane='#d9ecdf', col='#2f7f86', side_bays=2, stair=True, plinth_h=.24, r=.052, out=.13, wing=False):
    base = brick('#d3cec2', '#b9b3a5', '#87826f', .36, .12, .013)
    with group(at(x, y, z, rz)):
        box(0, 0, 0, w+.62, d+.62, plinth_h, base, .03)
        cp = mat('#dfdbd0', .88, vary=.10, scale=5, bump=.3, edge=.4)
        box(0, 0, plinth_h-.03, w+.70, d+.70, .06, cp, .015)
        z0 = plinth_h+.03
        box(0, 0, z0, w-.06, d-.06, hc, mat(wall, .82, vary=.06), .01)
        cm, cl = mat(col, .6, vary=.10, edge=.35), mat('#a83a2b', .65, vary=.12, edge=.3)
        fr = mat(door, .6, vary=.08, edge=.3)
        pn = mat(pane, .6, vary=.06, edge=0, dirt=.5)
        X = [-w/2+w*i/bays for i in range(bays+1)]
        for a in X:
            for q in (-d/2, d/2):
                cyl(a, q, z0, .085, hc, cl, r2=.075, n=14)
                cyl(a, q, z0+hc*.62, .082, hc*.38, cm, r2=.078, n=14)
                cyl(a, q, z0+hc*.60, .088, .03, dcol('white'), n=14)
                cyl(a, q, z0-.01, .125, .05, cp, n=12)
        with Bits(.006) as b:
            for i in range(bays):
                c = (X[i]+X[i+1])/2
                bw = w/bays-.20
                lattice(b, c, -d/2-.0, z0+.03, bw, hc*.70, fr, pn, 4 if (bw > .8) else 2)
                b.box(c, -d/2, z0+hc*.74, bw+.06, .07, .05, cl)
            for s in (-1, 1):                                     # 옆벽의 벽화
                for j in range(side_bays):
                    c = -d/2+d*(j+.5)/side_bays
                    L = d/side_bays-.22
                    b.box(s*w/2, c, z0+hc*.32, .05, L+.05, hc*.40, cl)
                    b.box(s*(w/2+.022), c, z0+hc*.35, .02, L-.03, hc*.34, mat('#8fcbbf', .7, vary=.25, scale=9))
                    b.box(s*(w/2+.030), c-L*.12, z0+hc*.37, .012, L*.34, hc*.14, mat('#e9a24e', .7, vary=.2, scale=9))
                    b.box(s*(w/2+.030), c+L*.2, z0+hc*.44, .012, L*.2, hc*.2, mat('#3f7f5a', .7, vary=.2, scale=9))
                    b.box(s*w/2, c, z0+.02, .05, L+.05, hc*.24, dcol('ochre'))
                for j in range(1, side_bays):
                    b.cyl((s*w/2, -d/2+d*j/side_bays, z0), (s*w/2, -d/2+d*j/side_bays, z0+hc), .08, cl, .075, 12)
        zt = z0+hc
        for i in range(bays):
            beam_paint((X[i]+X[i+1])/2, -d/2-.02, zt-.19, w/bays-.14, .12, .18)
        with Bits(.006) as b:
            for s in (-1, 1):
                b.box(s*(w/2+.01), 0, zt-.19, .12, d-.12, .18, dcol('green'))
                for j in range(6):
                    b.box(s*(w/2+.074), -d/2+(j+.5)*d/6, zt-.15, .012, .08, .10, dcol(('red', 'ochre', 'blue')[j % 3]))
            b.box(0, 0, zt, w+.24, d+.24, .06, cl)
        rise = .17
        zg = zt+.05
        if tiers:
            gongpo(0, -d/2+.02, zg, w+.10, bays*2+1, tiers, out, rise, d*.45)
            for s in (1,):                                        # 보이는 옆면에도
                with group(Matrix.Rotation(s*pi/2, 4, 'Z')):
                    gongpo(0, -w/2+.02, zg, d+.10, side_bays*2, tiers, out, rise, w*.45)
            ze = zg+tiers*rise
        else:
            with Bits(.006) as b:
                for i in range(bays*2+1):
                    b.box(-w/2+w*i/(bays*2), -d/2-.10, zg, .07, .24, .12, dcol('green'))
                    b.box(-w/2+w*i/(bays*2), -d/2-.23, zg+.02, .06, .03, .07, dcol('ochre'))
                b.box(0, 0, zg, w+.02, d+.02, .16, dcol('green'))
            ze = zg+.12
        paljak(0, 0, ze+.20, w, d, rh, over=over, bold=.95, r=r, lift=.30, tile='#555b66', board='#a5342a', ridge='#d9d7d0', vt=.45, inset=.05)
        if wing:                                                   # 앞을 보는 박공 날개: 붉은 합각과 둥근 무늬
            front_gable(-w/2+.42, -d/2-.02, zt, 1.02, ze+.20-zt, rh)
        if name:
            signboard(name, 0, -d/2-over+.10, zt-.10, 1.05, .32, size=.23, tilt=.32, ink='#f0c65a', frame='#8b2e22')
        if stair:
            with Bits(.01) as b:
                for i in range(2):
                    b.box(0, -d/2-.33-(2-i-.5)*.11, 0, w/bays*.95, .12, plinth_h*(i+1)/2.6, cp)
    return ze


def front_gable(x, y, zt, w, dz, rh):
    """긴 채의 왼쪽 끝에서 앞으로 나온 박공. y는 앞벽 자리."""
    red, wh = mat('#a5342a', .7, vary=.12, edge=.3), mat('#f4efe2', .7, vary=.04)
    z = zt+dz
    y0, H = y-.50, rh*.86
    pf = lambda v: H*(.72*v+.28*v*v)
    W2 = w/2+.22
    pts = [(x-(W2-.10)*(1-v), y0+.05, z+pf(v)-.02) for v in [i/6 for i in range(7)]]
    pts += [(2*x-a, b, c) for a, b, c in pts[-2::-1]]
    mesh(pts, [tuple(range(len(pts)))], red)
    beam((x, y0+.05, z+H*.40), (x, y0+.015, z+H*.40), .135, wh, n=24)
    beam((x, y0+.05, z+H*.40), (x, y0+.005, z+H*.40), .085, mat('#2f8b80', .6, vary=.05), n=20)
    ball(x, y0+.0, z+H*.40, .035, dcol('ochre'), 1, .5, 1, sub=2)
    with Bits(.006) as b:
        b.box(x, y0+.06, z-.10, w+.30, .08, .10, dcol('green'))
        b.box(x, y0+.015, z-.06, w+.30, .012, .025, dcol('white'))
        for i in range(8):
            b.box(x-w/2+(i+.5)*w/8, y0+.0, z-.09, .06, .05, .06, dcol(('red', 'ochre')[i % 2]))
    for s in (1, -1):
        f = lambda u, v, s=s: (x+s*W2*(1-v), y0-.02+(1.05*u), z+pf(v)-.03+.05*(1-v)**3)
        surface(f, 8, 6, mat('#454a52', .85, vary=.2), .04)
        tiled(lambda u, v, f=f: f(u, v), [(i+.5)/6 for i in range(6)], 6, .046, '#555b66')
        ridge_line([Vector(f(.03, v))+Vector((0, 0, .05)) for v in (0, .25, .5, .75, .98)], .055, '#d9d7d0', '#555b66')
    ridge_line([(x, y0-.04+1.05*i/4, z+H+.05) for i in range(5)], .075, '#d9d7d0', '#555b66')


def ochre_house(x, y, z, rz=0.0, w=1.05, d=.75, h=.72):
    """황토빛 벽에 붉은 박공을 단 작은 집."""
    with group(at(x, y, z, rz)):
        box(0, 0, 0, w+.12, d+.12, .07, mat('#c9c4b7', .9, vary=.12), .01)
        wl = plaster('#f0b93a', '#b27f24', .22)
        box(0, 0, .07, w, d, h, wl, .01)
        red, wh = mat('#a5342a', .7, vary=.12, edge=.3), mat('#f4efe2', .7, vary=.04)
        gl = mat('#3b6f86', .15, vary=.08, edge=0)
        with Bits(.006) as b:
            for a in (-w/2, 0, w/2):
                b.box(a, -d/2, .07, .055, .05, h, red)
            b.box(0, -d/2, h*.36, w, .04, .035, red)
            for a in (-w/4, w/4):
                window(b, a, -d/2-.01, .07+h*.44, .26, .24, wh, gl, 2, 1)
        zt = h+.07
        # 앞을 보는 붉은 박공
        mesh([(-w/2-.12, -d/2-.10, zt), (w/2+.12, -d/2-.10, zt), (0, -d/2-.10, zt+.40)], [(0, 1, 2)], red)
        beam((0, -d/2-.10, zt+.16), (0, -d/2-.125, zt+.16), .095, wh, n=20)
        for s in (1, -1):
            f = lambda u, v, s=s: (s*(w/2+.18)*(1-v), -d/2-.16+(d+.32)*u, zt-.03+.46*(v*.8+.2*v*v))
            surface(f, 8, 5, mat('#4a5059', .8, vary=.2), .04)
            tiled(lambda u, v, f=f: f(u, v), [(i+.5)/8 for i in range(8)], 6, .042, '#59606b')
        ridge_line([(0, -d/2-.17+(d+.34)*i/4, zt+.47) for i in range(5)], .06, '#d9d7d0', '#59606b')


# ------------------------------------------------------------------ 부처와 탑
def goldm():
    return mat('#ffaa1e', .30, metal=.42, vary=.06, scale=4, edge=.55, dirt=.72, coat=.3)


def avalokitesvara(x, y, z, s=1.0):
    """해수관음대불: 높은 연화좌 위에 선 흰 관음. 흘러내린 옷주름, 감로병과 버들가지."""
    w = mat('#dfddd4', .62, vary=.06, scale=4, edge=.30, dirt=.80)
    st = mat('#d8d5cc', .85, vary=.12, scale=4, bump=.3, bscale=16, edge=.4)
    with group(at(x, y, z, 0, s)):
        with Bits(.014) as b:                                     # 네모 기단
            b.box(0, 0, 0, 1.30, 1.15, .14, st)
            b.box(0, 0, .14, 1.05, .92, .34, st)
            for i in (-1, 0, 1):
                b.box(i*.33, -.468, .19, .24, .02, .24, mat('#bdb9ae', .85, vary=.12))
            b.box(0, 0, .48, 1.20, 1.05, .08, st)
        cyl(0, 0, .56, .40, .16, st, n=8, smooth=False)
        for row, (r, zz, q, n) in enumerate(((.42, .74, .15, 14), (.37, .84, .135, 12))):     # 겹연꽃
            for i in range(n):
                a = 2*pi*(i+.5*row)/n
                with group(at(r*math.cos(a), r*.92*math.sin(a), zz, a)):
                    ball(0, 0, 0, q, w, .55, .78, .95, sub=2, rot=(0, .45, 0))
        cyl(0, 0, .80, .38, .10, w, n=24)
        z0 = .90

        def robe(u, v):
            a = 2*pi*u
            pr = ((0, .33), (.10, .315), (.3, .27), (.5, .265), (.66, .28), (.80, .30), (.92, .25), (1, .10))
            for (h0, r0), (h1, r1) in zip(pr, pr[1:]):
                if v <= h1+1e-9:
                    k = (v-h0)/(h1-h0)
                    k = k*k*(3-2*k)
                    r = r0+(r1-r0)*k
                    break
            fold = .028*(1-v)**.6*math.cos(13*a)+.014*math.cos(5*a+v*9)*(1-v)
            f = max(0, -math.sin(a))                              # 앞쪽: U자로 겹친 옷주름
            drape = .018*f*math.sin(26*(v+.10*math.cos(a)**2)) if .2 < v < .72 else 0
            r += fold+drape
            return (r*math.cos(a)*1.06, r*math.sin(a)*.82, z0+1.62*v)
        surface(robe, 96, 64, w)
        for s_ in (-1, 1):                                        # 어깨에서 늘어진 천의와 소매
            surface(lambda u, v, s_=s_: (s_*(.30+.05*math.sin(v*3)+.02*math.sin(u*9)-.10*u), -.10-.20*math.sin(pi*min(1, v*.9+.1))*.55-.06*u, z0+1.32-.95*v-.12*u*(1-v)), 8, 16, w, .03)
        tube([(-.29, -.04, z0+1.34), (-.36, -.16, z0+1.06), (-.20, -.33, z0+1.08), (-.13, -.35, z0+1.26)], .066, w)   # 들어 올린 손
        ball(-.125, -.36, z0+1.33, .048, w, .8, .6, 1.4, sub=2)
        tube([(.29, -.04, z0+1.34), (.37, -.14, z0+1.02), (.20, -.33, z0+.92), (.08, -.36, z0+.93)], .066, w)
        cyl(.07, -.38, z0+.86, .045, .08, w, r2=.055, n=12)        # 감로병
        cyl(.07, -.38, z0+.94, .055, .06, w, r2=.02, n=12)
        cyl(.07, -.38, z0+1.0, .02, .05, w, r2=.032, n=12)
        tube([(.07, -.38, z0+1.04), (.10, -.41, z0+1.16), (.18, -.42, z0+1.14)], .008, mat('#7bab45', .6, vary=0), res=1)
        with Bits(0) as b:                                        # 목걸이
            for i in range(9):
                a = pi*(i+.5)/9
                b.cyl((.13*math.cos(a), -.21-.02*math.sin(a), z0+1.42-.10*math.sin(a)), (.13*math.cos(a), -.25-.02*math.sin(a), z0+1.41-.10*math.sin(a)), .018, w, n=6)
        H = z0+1.74
        cyl(0, -.02, z0+1.55, .085, .12, w, n=14)
        ball(0, -.05, H, .158, w, .90, .95, 1.14, sub=4)            # 얼굴
        ball(0, -.198, H-.005, .024, w, .7, 1, 1.5, sub=2)
        gr = mat('#7d776c', .7, vary=0, edge=0)
        for s_ in (-1, 1):
            ball(s_*.056, -.188, H+.028, .024, gr, 1.5, .5, .35, sub=1)
            ball(s_*.135, -.02, H-.03, .035, w, .5, .8, 1.7, sub=2)
        ball(0, -.195, H-.068, .022, gr, 1.4, .5, .4, sub=1)
        surface(lambda u, v: ((.175+.05*(1-v)**2+.012*math.cos(9*u*pi))*math.cos(pi*(-.12+1.24*u)), .02+(.165+.05*(1-v)**2)*math.sin(pi*(-.12+1.24*u)), H-.34+.46*v), 30, 10, w, .02)   # 머리쓰개
        ball(0, .02, H+.10, .165, w, 1, 1, .85, sub=3)
        with Bits(.004) as b:                                      # 보관
            for i in range(9):
                a = pi*(1.06+.88*i/8)
                hh = .17-.07*abs(i-4)/4
                b.box(.158*math.cos(a), -.015+.158*math.sin(a), H+.10, .075, .035, hh, w, rz=a+pi/2, taper=.6)
        ball(0, .0, H+.27, .062, w, 1, 1, 1.1, sub=2)


def laughing_buddha(x, y, z, s=1.0, rz=0.0):
    """포대화상: 드러낸 큰 배, 활짝 웃는 얼굴, 세운 무릎과 염주, 구슬 두른 광배."""
    g = goldm()
    dk = mat('#9c6a16', .5, metal=.4, vary=.05, edge=0)
    pl = mat('#bab9b4', .85, vary=.15, scale=5, bump=.4, bscale=18, edge=.45)
    with group(at(x, y, z, rz, s)):
        with Bits(.014) as b:                                      # 무늬 새긴 돌 대좌
            b.box(0, 0, 0, 1.95, 1.05, .09, pl)
            b.box(0, 0, .09, 1.80, .92, .30, pl)
            b.box(0, 0, .39, 1.95, 1.05, .08, pl)
            for i in range(4):
                b.box(-.66+i*.44, -.465, .13, .36, .02, .22, mat('#a3a29c', .85, vary=.12))
                for q in range(3):
                    b.box(-.66+i*.44+(q-1)*.09, -.478, .17+.04*(q % 2), .07, .02, .09, pl, ry=.5*(q-1))
        z0 = .47
        # 다리: 오른다리는 눕히고 왼무릎은 세운다
        ball(-.34, -.20, z0+.17, .30, g, 1.35, .95, .60, sub=3)
        ball(.50, -.16, z0+.25, .27, g, .80, .90, 1.18, sub=3)
        ball(.16, -.36, z0+.11, .16, g, 1.7, .9, .62, sub=3)
        ball(-.02, -.44, z0+.07, .085, g, 1.6, .9, .7, sub=2)
        for i in range(4):
            ball(-.15+i*.022, -.47-.012*i, z0+.10-.015*i, .025, g, sub=1)
        ball(0, .06, z0+.42, .43, g, 1.10, .82, .98, sub=4)          # 몸통
        ball(0, -.13, z0+.40, .33, g, 1.05, .85, .92, sub=4)         # 배
        ball(0, -.408, z0+.36, .022, dk, sub=1)
        for k in (-1, 1):
            ball(k*.15, -.17, z0+.71, .15, g, 1.1, .8, .75, sub=3)
            ball(k*.15, -.295, z0+.70, .018, dk, sub=1)
            ball(k*.36, .04, z0+.80, .175, g, 1.05, .95, .85, sub=3)   # 어깨
        # 걸친 옷자락: 어깨에서 허리로
        for k in (-1, 1):
            surface(lambda u, v, k=k: (k*(.30+.13*u+.10*math.sin(v*pi)+.012*math.sin(v*22)), -.02-.24*math.sin(pi*(.12+.70*v))*(1-u*.7), z0+.93-.72*v+.03*u), 6, 26, g, .045)
            tube([(k*.24, .02, z0+.97), (k*.31, -.18, z0+.80), (k*.40, -.25, z0+.52), (k*.36, -.27, z0+.28)], .032, g)
        tube([(-.40, .0, z0+.80), (-.62, -.12, z0+.56), (-.56, -.34, z0+.42)], .10, g)      # 오른팔: 무릎 위 염주
        ball(-.55, -.38, z0+.41, .085, g, 1.1, 1, .7, sub=2)
        tube([(.40, .0, z0+.80), (.60, -.10, z0+.66), (.50, -.30, z0+.56)], .10, g)
        ball(.49, -.33, z0+.56, .085, g, 1.2, .9, .6, sub=2)
        for i in range(15):                                          # 손에 쥔 염주
            a = 2*pi*i/15
            ball(-.57+.115*math.cos(a), -.43-.03*math.sin(a), z0+.29+.125*math.sin(a), .032, g, sub=2)
        for i in range(17):                                          # 목의 큰 염주
            a = pi*(1.03+.94*i/16)
            ball(.25*math.cos(a), -.17+.10*math.sin(a), z0+.93+.24*math.sin(a), .033, g, sub=2)
        H = z0+1.13
        ball(0, -.02, H, .235, g, 1.04, .95, 1.0, sub=4)               # 얼굴
        ball(0, -.075, H-.15, .16, g, 1.25, .85, .60, sub=3)            # 겹턱
        for k in (-1, 1):
            ball(k*.115, -.185, H-.035, .075, g, 1, .8, .85, sub=3)     # 볼
            ball(k*.255, .0, H-.05, .06, g, .55, .9, 2.0, sub=2)        # 늘어진 귀
            tube([(k*.045, -.238, H+.045), (k*.09, -.240, H+.068), (k*.135, -.215, H+.040)], .010, dk, res=1)   # 웃는 눈
            tube([(k*.04, -.240, H+.10), (k*.09, -.236, H+.125), (k*.145, -.200, H+.10)], .009, dk, res=1)
        ball(0, -.255, H-.015, .035, g, 1.1, .9, .85, sub=2)
        tube([(-.105, -.232, H-.075), (-.05, -.262, H-.125), (0, -.268, H-.138), (.05, -.262, H-.125), (.105, -.232, H-.075)], .013, dk, res=1)
        ball(0, -.255, H-.105, .05, mat('#7a3c1c', .6, vary=0, edge=0), 1.2, .35, .45, sub=2)
        # 광배: 구슬 두른 고리
        with group(Matrix.Translation((0, .24, H+.0)) @ Matrix.Rotation(pi/2, 4, 'X')):
            cyl(0, 0, 0, .40, .05, g, n=40)
            for i in range(26):
                a = 2*pi*i/26
                ball(.41*math.cos(a), .41*math.sin(a), .03, .040, g, sub=2)
        with group(Matrix.Translation((0, .30, z0+.62)) @ Matrix.Rotation(pi/2, 4, 'X')):
            cyl(0, 0, 0, .66, .05, g, n=44)
            for i in range(34):
                a = 2*pi*i/34
                ball(.67*math.cos(a), .67*math.sin(a), .03, .042, g, sub=2)
        ball(.70, .06, z0+.23, .24, g, .95, .9, 1.0, sub=3, rough=.08)   # 자루


def gold_pagoda(x, y, z, s=1.0, n=10):
    g = goldm()
    with group(at(x, y, z, 0, s)):
        with Bits(.006) as b:
            b.box(0, 0, 0, .62, .62, .10, g)
            b.box(0, 0, .10, .48, .48, .22, g)
            for q in (-1, 1):
                b.box(q*.13, -.245, .13, .16, .02, .15, mat('#b57b1a', .5, metal=.4, vary=.05, edge=0))
            b.box(0, 0, .32, .58, .58, .05, g)
            zz = .37
            for i in range(n):
                w = .40-.027*i
                h = .098-.004*i
                b.box(0, 0, zz, w*.74, w*.74, h, g)
                b.box(0, 0, zz+h, w+.05, w+.05, .022, g)
                b.box(0, 0, zz+h+.022, w+.04, w+.04, .034, g, taper=.72)
                for a in (-1, 1):
                    b.box(a*(w/2+.018), -(w/2+.018), zz+h+.012, .035, .035, .035, g)
                zz += h+.05
            for k in range(3):
                b.cyl((0, 0, zz+k*.055), (0, 0, zz+k*.055+.03), .055-.013*k, g, .03, 10)
            b.cyl((0, 0, zz), (0, 0, zz+.30), .012, g, .003, 6)


def dragon_turtle(x, y, z, s=1.0, rz=0.0):
    """구릿빛 용거북: 등딱지, 갈기 난 용머리."""
    m = mat('#b0602c', .40, metal=.45, vary=.14, scale=4, edge=.55, dirt=.75)
    with group(at(x, y, z, rz, s)):
        box(0, 0, -.30, 1.15, .80, .30, brick('#a85a42', '#8b4632', '#cdbda5', .16, .07, .01), .015)
        ball(-.06, 0, .30, .40, m, 1.12, .86, .74, sub=4)
        for i in range(5):                                           # 등딱지 조각
            for j in range(3):
                a, e = -.5+i*.25, (j-1)*.55
                nx, ny = math.sin(a*2.0), math.sin(e)*.95
                nz = math.sqrt(max(.05, 1-(nx*.75)**2-ny**2*.7))
                ball(-.06+.41*nx*1.0, .32*ny, .30+.29*nz, .085, m, 1.1, 1.1, .5, sub=2)
        cyl(-.06, 0, .10, .44, .06, m, n=24)
        for a, c in ((.28, -.26), (.28, .26), (-.36, -.26), (-.36, .26)):
            beam((a, c, .22), (a+.06, c*1.18, .04), .10, m, r2=.085)
            ball(a+.09, c*1.2, .05, .10, m, 1.25, 1, .6, sub=2)
        tube([(.30, 0, .34), (.48, 0, .48), (.50, 0, .72)], .13, m)
        ball(.56, 0, .84, .165, m, 1.15, .92, .88, sub=3)
        ball(.72, 0, .79, .105, m, 1.3, .95, .75, sub=3)
        ball(.72, 0, .70, .085, m, 1.3, .85, .45, sub=2)
        for k in (-1, 1):
            ball(.66, k*.085, .92, .036, mat('#fff3d6', .4, vary=0, edge=0), sub=2)
            tube([(.50, k*.08, .96), (.40, k*.13, 1.08), (.30, k*.15, 1.10)], .026, m)
            for i in range(4):
                beam((.44-.03*i, k*.13, .90-.10*i), (.28-.03*i, k*.22, .95-.10*i), .035, m, r2=.006)
            tube([(.80, k*.05, .80), (.90, k*.13, .84), (.94, k*.20, .76)], .010, m, res=1)
        for i in range(4):
            beam((-.46, 0, .24+.05*i), (-.62, (i-1.5)*.08, .34+.09*i), .05, m, r2=.008)


def gold_pig(x, y, z, s=.4, rz=0.0):
    g = goldm()
    dk = mat('#6b3f12', .6, vary=0, edge=0)
    with group(at(x, y, z, rz, s)):
        ball(0, 0, .48, .46, g, .98, 1.05, .92, sub=4)
        ball(0, -.40, .58, .30, g, 1.05, .85, .95, sub=3)
        beam((0, -.60, .57), (0, -.74, .60), .14, mat('#ff9a4a', .4, metal=.2, vary=0), n=16)
        for k in (-1, 1):
            ball(k*.05, -.745, .605, .03, dk, 1, .4, 1.3, sub=1)
            ball(k*.13, -.63, .74, .042, dk, sub=2)
            ball(k*.21, -.34, .92, .15, g, .85, .35, 1.25, sub=2, rot=(.55, k*.55, 0))
            ball(k*.215, -.385, .92, .09, mat('#ff8a5c', .5, vary=0, edge=0), .8, .3, 1.2, sub=2, rot=(.55, k*.55, 0))
            for q in (-.26, .26):
                cyl(k*.22, q, 0, .11, .24, g, n=12)
        tube([(.07*math.cos(a*.9), .50+.012*a, .60+.07*math.sin(a*.9)) for a in range(9)], .024, g)


def lantern(x, y, z, s=1.0, lit=False):
    """다리가 긴 팔각 석등."""
    m = mat('#cfccc2', .88, vary=.18, scale=5, bump=.45, bscale=18, edge=.45)
    g = mat('#ffdf9a' if lit else '#8b8473', .4, vary=0, glow=5 if lit else 0)
    with group(at(x, y, z, 0, s)):
        cyl(0, 0, 0, .24, .08, m, n=8, smooth=False)
        cyl(0, 0, .08, .19, .10, m, r2=.11, n=8, smooth=False)
        cyl(0, 0, .17, .075, .55, m, n=8, smooth=False)
        cyl(0, 0, .70, .09, .10, m, r2=.21, n=8, smooth=False)
        cyl(0, 0, .80, .09, .20, g, n=8)
        with Bits(.005) as b:
            for k in range(4):
                a = pi/4+k*pi/2
                b.box(.115*math.cos(a), .115*math.sin(a), .80, .065, .065, .20, m, rz=a)
        cyl(0, 0, 1.0, .29, .05, m, n=8, smooth=False)
        cyl(0, 0, 1.05, .28, .13, m, r2=.07, n=8, smooth=False)
        ball(0, 0, 1.21, .06, m, 1, 1, 1.2, sub=2)


def cairn(x, y, z, r, h, seed=1):
    """돌을 원뿔꼴로 쌓아 올린 탑."""
    rr = random.Random(seed)
    m = isles(('#a79f90', '#c3b9a6', '#8d867a', '#b5aa95', '#d0c7b5'), .92, .2, name='cairn')
    vs, fs = [], []
    ico = bmesh.new()
    bmesh.ops.create_icosphere(ico, subdivisions=1, radius=1)
    base = [v.co.copy() for v in ico.verts]
    tri = [tuple(v.index for v in f.verts) for f in ico.faces]
    ico.free()
    R = lambda q: r*(1-q)**.62*(1+.10*math.sin(q*pi))+.02
    zz = 0
    while zz < h:
        q = zz/h
        rad = R(q)
        sz = .075*(1-.35*q)
        n = max(3, int(2*pi*rad/(sz*1.75)))
        o = rr.random()*6
        for i in range(n):
            a = o+2*pi*i/n+rr.uniform(-.06, .06)
            if math.sin(a) > .5 and rad > .1:
                continue
            c = Vector((x+rad*math.cos(a), y+rad*math.sin(a), z+zz+rr.uniform(-.012, .012)))
            k = len(vs)
            sx, sy, sh = sz*rr.uniform(.85, 1.25), sz*rr.uniform(.8, 1.1), sz*rr.uniform(.62, .85)
            for p in base:
                w = 1+rr.uniform(-.16, .16)
                dx, dy = p.x*sy*w, p.y*sx*w
                vs.append(c+Vector((dx*math.cos(a)-dy*math.sin(a), dx*math.sin(a)+dy*math.cos(a), p.z*sh*w)))
            fs += [tuple(k+j for j in f) for f in tri]
        zz += sz*1.12
    mesh(vs, fs, m)
    surface(lambda u, v: (x+R(v)*.92*math.cos(2*pi*u), y+R(v)*.92*math.sin(2*pi*u), z+h*v), 20, 10, mat('#6f6a5f', .95, vary=.15))
    ball(x, y, z+h+.05, .055, mat('#cfc6b4', .9, vary=.12), .8, .8, 1.5, sub=2)


# ------------------------------------------------------------------ 모으기
def build(t):
    floor(sea('#0b5f92', '#1f9bb6', '#74dccf', reach=1.3, foam=1.15))
    wallA = brick('#c2bdb1', '#a29c8f', '#6f6a5d', .34, .17, .018)
    wallB = brick('#cbc8c0', '#adaaa2', '#7b786e', .36, .17, .016)
    paveA = brick('#d9d2c2', '#c7beab', '#998f7b', .46, .40, .014, flat=True, bump=.2)
    A = [(-4.45, .15), (-3.3, -.12), (-1.6, -.18), (-.35, .02), (.35, .35), (.35, 2.9), (-4.45, 2.9)]
    B = [(.12, .62), (1.2, .55), (4.45, .85), (4.45, 3.1), (.12, 3.1)]
    big_rocks()
    surf(t)
    terrace(A, -.1, ZA, wallA, paveA)
    terrace(B, -.1, ZB, wallB, paveA)
    # 축대 앞면에 크기가 제각각인 돌을 붙인다
    tan = ('#cfcabd', '#bab4a6', '#dcd8cd', '#a8a294', '#c5bba8', '#96907f')
    for k, (p, q) in enumerate(zip(A[:5], A[1:5])):
        wall_face(line(p, q), .35, ZA-.05, 30+k, None, 4, .36, out=.02, cols=tan, old=.05)
    for k, (p, q) in enumerate(zip(B[:3], B[1:3])):
        wall_face(line(p, q), .35, ZB-.05, 40+k, None, 7, .38, out=.02, cols=tan, old=.05)
    wall_face(line((4.45, .85), (4.45, 3.1)), .1, ZB-.05, 47, None, 7, .38, out=.02, cols=tan, old=.05)
    wall_face(line((.12, 1.3), (.12, .62)), ZA, ZB-.05, 48, None, 3, .3, out=.02, cols=tan)
    forest(t)
    # 두 마당을 잇는 돌계단
    st = mat('#d5d0c4', .88, vary=.12, scale=5, bump=.3, edge=.4)
    with Bits(.01) as b:
        for i in range(5):
            b.box(.02-(4-i)*.12, 1.62, ZA, .13, .72, .12*(i+1), st)
            for s in (-1, 1):
                b.box(.02-(4-i)*.12, 1.62+s*.40, ZA, .13, .09, .12*(i+1)+.05, st)
    # 큰 법당과 긴 요사채
    hall(2.22, 2.24, ZB, 3.0, 1.55, 1.24, 1.08, 3, -.33, .52, 3, '殿寶雄大', wall='#e9dcc0', plinth_h=.26, r=.055, stair=False)
    hall(-2.85, 1.98, ZA, 2.45, .95, .92, .72, 4, .02, .40, 0, None, wall='#f0dfae', door='#9c4a2e', pane='#5f8fa6', col='#2f8b80', side_bays=1, stair=False, plinth_h=.18, r=.046, wing=True)
    # 난간
    balus([(-4.38, .22, ZA), (-3.3, -.05, ZA), (-1.6, -.10, ZA), (-.85, .0, ZA)], .36)
    balus([(.20, .70, ZB), (1.2, .63, ZB), (3.05, .80, ZB)], .36)
    go = bridge(1.75, -1.72, .10, 4.75, .80)
    # 다리 왼쪽 끝에서 아랫마당으로 오르는 돌계단
    a = go(-2.375)
    with Bits(.01) as b:
        for i in range(8):
            q = i/7
            b.box(-.62-.05*q, a[1]+.05+q*1.60, .55, .74, .26, .42+q*(ZA-.97+.04), st)
    balus([(-1.02, a[1]+.10, .92), (-1.06, a[1]+1.62, ZA+.03)], .32, .28)
    avalokitesvara(-.62, 3.72, hill_z(-.62, 3.5)-.05, .98)
    shrub(-1.35, 1.45, ZA, .26, 3, 'light')
    shrub(-.62, 2.45, ZA, .34, 5, 'broad')
    if t >= 1:
        ochre_house(3.98, .98, ZB, -.12, .84, .62, .62)
        haesong(-4.2, 1.02, ZA, 1.75, 2, pads=5)
        lantern(-1.45, .32, ZA, .62, t >= 3)
        lantern(.62, 1.02, ZB, .62, t >= 3)
        folk(-.45, .55, ZA+.02, .52, '#8f949b', '#7d828a', 3, dress=True, pose='walk', hair='#d9a67e', face=-.6)
        p = go(.35, -.05)
        folk(*p, .50, '#e9654f', '#3f5f8f', 8, pose='walk', face=pi, bag='#f2b632')
        p = go(1.05, .08)
        folk(*p, .50, '#ffd34d', '#4a5c78', 9, pose='wave', face=-pi/2)
        if not kit.NOFLOOR:
            seabird(-2.6, -2.9, 1.15, .62, .4)
            seabird(1.55, -3.75, .75, .5, 1.5)
        for x, y, z, r, s in ((-3.65, -.22, .82, .15, 3), (-1.95, -.36, .86, .14, 4), (.72, .10, .62, .17, 5), (3.35, .52, .72, .15, 6), (4.15, -.62, .70, .15, 8)):
            leaves([(x, y, z, r*1.35, r*.7, r*.6), (x+r*.9, y-.05, z-.05, r*.7, r*.5, r*.45), (x-r, y-.04, z-.08, r*.6, r*.5, r*.4)], 'light', .07, 200, s, core=False)
    if t >= 2:
        laughing_buddha(-.98, .98, ZA, .74, .0)
        gold_pagoda(-1.92, .92, ZA, .80)
        for x, y, r, h, s in ((-3.95, 3.55, .40, 1.15, 2), (-3.05, 3.40, .34, .95, 3), (-4.05, 2.95, .26, .70, 5)):
            cairn(x, y, hill_z(x, y)-.12, r, h, s)
        lantern(-3.15, .12, ZA, .62, t >= 3)
        lantern(1.75, 1.02, ZB, .62, t >= 3)
        folk(-1.15, .12, ZA+.02, .50, '#3aa7c9', '#f3efe4', 14, face=pi/2, long=True)
        folk(2.55, .98, ZB+.02, .50, '#f3efe4', '#8a5a3c', 15, pose='walk', face=2.4, dress=True)
        leaves([(4.1, -.35, 1.15, .30, .22, .2), (3.9, -.5, 1.0, .2, .16, .14), (4.28, -.5, .98, .16, .14, .14)], 'cherry', .075, 200, 9)
    if t >= 3:
        dragon_turtle(-3.62, .66, ZA+.17, .60, -.6)
        ps = mat('#cfcabd', .88, vary=.12, scale=5, bump=.3, edge=.4)
        with Bits(.012) as b:
            b.box(-2.66, .48, ZA, 1.02, .52, .20, ps)
            b.box(-2.66, .48, ZA+.20, 1.10, .60, .05, ps)
        gold_pig(-2.90, .46, ZA+.25, .50, .10)
        gold_pig(-2.42, .50, ZA+.25, .44, -.15)
        pole = mat('#6d4325', .7, vary=.15)
        for p in ((.30, .80, ZB), (3.15, .92, ZB)):
            beam(p, (p[0], p[1], p[2]+1.05), .025, pole)
        paper_lamps((-4.05, 1.08, ZA+1.20), (-1.62, 1.06, ZA+1.20), 9, .07, r=.075)
        paper_lamps((.30, .80, ZB+1.0), (3.15, .92, ZB+1.0), 8, .14, r=.085)
        for l in (-.39,):                                          # 다리 난간의 연등
            for i in range(10):
                p = go(-2.1+i*.467, l)
                c = ('#ff6f91', '#ffd34d', '#6fd3ff', '#9cf0b8', '#ff9d5c')[i % 5]
                ball(p[0], p[1]-.05, p[2]+.20, .072, mat(c, .55, vary=0, glow=2), 1, 1, .95, sub=3)
                cyl(p[0], p[1]-.05, p[2]+.255, .03, .025, mat('#3f9b5f', .6, vary=0), n=8)
        p = go(-.75, .1)
        folk(*p, .50, '#38b07a', '#33507e', 21, pose='walk', face=0, long=True)
        p = go(-1.3, -.05)
        folk(*p, .36, '#ef5d4c', '#33507e', 22, pose='walk', face=0)
        folk(.95, 1.12, ZB+.02, .50, '#c86be0', '#f3efe4', 23, face=pi/2, long=True)
        folk(-.45, .95, ZA+.02, .50, '#ff9d5c', '#33507e', 24, pose='wave', face=pi/2)
