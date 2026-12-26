"""5 감천문화마을: 산비탈에 층층이 붙은 상자집, 모자이크 계단 골목, 나무 널탑, 초승달에 앉은 아이."""
from fine import *


class Fr:
    """Bits를 집 하나의 자리와 방향에 맞춘다. 집 앞이 -Y."""

    def __init__(self, b, x, y, z, rz=0.0):
        self.b, self.o, self.rz = b, Vector((x, y, z)), rz
        self.c, self.s = math.cos(rz), math.sin(rz)

    def p(self, x, y, z):
        return self.o+Vector((x*self.c-y*self.s, x*self.s+y*self.c, z))

    def box(self, x, y, z, w, d, h, m, rz=0.0, rx=0.0, ry=0.0, taper=1.0):
        q = self.p(x, y, z)
        self.b.box(q.x, q.y, q.z, w, d, h, m, self.rz+rz, rx, ry, taper)

    def cyl(self, a, b, r, m, r2=None, n=8):
        self.b.cyl(self.p(*a), self.p(*b), r, m, r2, n)

    def quad(self, pts, m):
        self.b.quad([self.p(*q) for q in pts], m)

    def put(self, m, vs, fs):
        self.b.put(m, [self.p(*v) for v in vs], fs)


WALLS = ('#7edcc0', '#ff9cb8', '#f5806a', '#fbe9bd', '#fbf8ef', '#c4a8ee', '#98d3f2', '#ffd873', '#fbf8ef', '#f8ac7c', '#aae6bd', 'brick', '#ff9cb8', '#fbf8ef', '#7edcc0', '#fbe9bd')
ROOFS = ('#6fa9dc', '#5c9bd6', '#8cc4ea', '#7ab4e2', '#4f8fcb', '#a3adb3', '#b04a40', '#6fa9dc', '#9acbe8', '#5d6a74')
AWN = ('#6fa9dc', '#e8705c', '#f1ede2', '#53a58c', '#f0b73a', '#7f8a92', '#a8463f', '#f1ede2')
DECK = ('#6cb79a', '#cfd3cc', '#8fcfc0', '#e6dcc6', '#5fae8e', '#d9d5ca', '#c98a72')


def wallmat(c):
    if c == 'brick':
        return brick('#a8553f', '#8d4333', '#d7c2ab', .15, .055, .008, bump=.4)
    return plaster(c, '#857a68', .30)


def tin(c):
    return mat(c, .5, vary=.2, scale=2.6, bump=.15, bscale=8, edge=.45, dirt=.55, spec=.5)


def corr(f, m, a, b, c, d, pitch=.075, amp=.014):
    """골함석 한 장: a-b 처마, d-c 용마루."""
    a, b, c, d = map(Vector, (a, b, c, d))
    n = max(4, int((b-a).length/pitch))*2
    nrm = (b-a).cross(d-a).normalized()
    vs = []
    for i in range(n+1):
        o = nrm*(amp if i % 2 else -amp)
        vs.extend((a.lerp(b, i/n)+o, d.lerp(c, i/n)+o))
    f.put(m, vs, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)])


def tank(f, x, y, z, r, c):
    m = mat(c, .4, vary=.08, coat=.3, edge=.4)
    f.box(x, y, z, r*2.1, r*2.1, .05, mat('#8a8c88', .7, metal=.3, vary=.1))
    f.cyl((x, y, z+.05), (x, y, z+.05+r*1.9), r, m, r*.93, 14)
    for k in (.25, .55, .85):
        f.cyl((x, y, z+.05+r*1.9*k), (x, y, z+.05+r*1.9*k+.02), r*1.06, m, r*1.03, 14)
    f.cyl((x, y, z+.05+r*1.9), (x, y, z+.05+r*2.15), r*.93, m, r*.4, 14)
    f.cyl((x, y, z+.05+r*2.1), (x, y, z+.05+r*2.3), r*.32, m, r*.3, 10)


def aircon(f, x, y, z, s=1.0):
    w = mat('#eeeeea', .5, vary=.06, edge=.3)
    f.box(x, y, z, .2*s, .1*s, .16*s, w)
    f.cyl((x-.03*s, y-.05*s, z+.08*s), (x-.03*s, y-.057*s, z+.08*s), .06*s, mat('#55606a', .6, vary=.05), n=12)
    f.cyl((x-.03*s, y-.055*s, z+.08*s), (x-.03*s, y-.063*s, z+.08*s), .02*s, w, n=6)


def rail(f, a, b, h, m, step=.085, r=.009):
    a, b = Vector(a), Vector(b)
    n = max(2, int((b-a).length/step))
    up = Vector((0, 0, h))
    for i in range(n+1):
        q = a.lerp(b, i/n)
        f.cyl(q, q+up, r, m, n=4)
    f.cyl(a+up, b+up, r*1.7, m, n=5)
    f.cyl(a+up*.12, b+up*.12, r*1.1, m, n=4)


class Kit:
    """집들이 함께 쓰는 화분·꽃·빨래 목록. 마지막에 한 덩어리로 심는다."""

    def __init__(self, t):
        self.t, self.green, self.bloom = t, [], []
        self.fz = random.Random(77)

    def pot(self, f, x, y, z, s=1.0, c=None):
        rr = self.fz
        c = c or rr.choice(('#b8593c', '#d8d3c6', '#3f7fae', '#c98a4a'))
        if self.t < 1 and rr.random() < .55:
            return
        f.cyl((x, y, z), (x, y, z+.075*s), .04*s, mat(c, .7, vary=.1), .055*s, 9)
        q = f.p(x, y, z+.13*s)
        self.green.append((q.x, q.y, q.z, .075*s, .07*s, .07*s))
        if rr.random() < .55:
            for _ in range(5):
                self.bloom.append((q.x+rr.uniform(-.07, .07)*s, q.y+rr.uniform(-.08, .03)*s, q.z+rr.uniform(.03, .09)*s))

    def plant(self):
        leaves(self.green, 'light', .055, 260, 5, core=True)
        blossoms(self.bloom, ('#ff5f7e', '#ffd34d', '#ffffff', '#ff8a3c'), .035, 4)


def house(b, K, x, y, z, w, d, st, rz, c, roof, seed, deep=.7, plain=False, door=None, mural=False):
    """상자집. st 층수, roof: 'flat' 또는 함석 색. deep은 땅속으로 내린 기초."""
    rr = random.Random(seed*13+5)
    f = Fr(b, x, y, z, rz)
    wm = wallmat(c)
    fh = rr.uniform(.72, .82)
    h = fh*st+rr.uniform(0, .1)
    white = mat('#f5f3ec', .6, vary=.05, edge=.25)
    conc = mat('#a9a498', .9, vary=.2, scale=4, bump=.4)
    F = -d/2
    f.box(0, 0, -deep, w+.04, d+.04, deep+.05, conc)
    f.box(0, 0, 0, w, d, h, wm)
    trim = white if rr.random() < .6 else mat(rr.choice(('#4f8fcb', '#c9594a', '#3f8f7c', '#8a5a3c')), .6, vary=.08)
    for k in range(1, st):
        f.box(0, F-.015, fh*k-.03, w+.05, .07, .05, trim)
    # 창과 문
    frame = rr.choice((white, white, mat('#6b4a35', .6, vary=.1), mat('#9aa3a8', .4, metal=.4, vary=.05)))
    pane = glass('#a8cfe0', '#2c5a74', .1, z, z+h*1.4)
    lit = mat('#ffe09a', .4, vary=0, glow=2.4)
    for k in range(st):
        slots = max(1, int(w/.40))
        for i in range(slots):
            cx = -w/2+(i+.5)*w/slots
            zz = fh*k+.27
            if plain and k == 0:
                continue
            if k == 0 and (i == (seed % slots)) and door is not False:
                dc = mat(door or rr.choice(('#2f6f8f', '#8a4a2f', '#e9e4d8', '#c0483c', '#3f8f7c', '#f0b73a')), .5, vary=.08, edge=.35)
                f.box(cx, F-.01, .03, .25, .04, .51, white)
                f.box(cx, F-.03, .04, .19, .03, .46, dc)
                f.box(cx, F-.05, .27, .11, .012, .13, pane)
                f.cyl((cx+.07, F-.05, .22), (cx+.07, F-.07, .22), .014, mat('#e8c15a', .3, metal=.6, vary=0), n=6)
                f.box(cx, F-.09, 0, .3, .16, .05, conc)
                f.box(cx, F-.10, .56, rr.uniform(.3, .4), rr.uniform(.14, .22), .022, tin(rr.choice(AWN)), rx=.28)
                continue
            ww = min(w/slots*.66, rr.uniform(.22, .32))
            hh = rr.uniform(.24, .31)
            g = lit if rr.random() < (.32 if K.t == 3 else .05) else pane
            window(f, cx, F-.01, zz, ww, hh, frame, g, 2, 1, .04, sill=white if rr.random() < .6 else None)
            q = rr.random()
            if q < .28:                                       # 차양
                ac = rr.choice(('#e4604e', '#3f8fc4', '#3fa27c', '#f0b73a', '#f5f3ec'))
                f.box(cx, F-.085, zz+hh+.035, ww+.12, .19, .018, tin(ac), rx=.42)
                for e in range(4):
                    if e % 2:
                        f.box(cx-ww/2-.03+(e+.5)*(ww+.06)/4, F-.09, zz+hh+.05, (ww+.1)/4, .19, .012, white, rx=.42)
            elif q < .42:                                     # 방범창살
                for e in range(5):
                    f.cyl((cx-ww/2+e*ww/4, F-.055, zz-.02), (cx-ww/2+e*ww/4, F-.055, zz+hh+.02), .008, white, n=4)
                f.box(cx, F-.055, zz+hh*.5, ww+.03, .014, .014, white)
            elif q < .55:
                K.pot(f, cx-ww*.25, F-.07, zz-.05, .8)
                K.pot(f, cx+ww*.25, F-.07, zz-.05, .8)
    if mural:                                                 # 담벼락 그림: 바다 위 언덕마을
        pw, z0 = w*.88, .07
        P = lambda c_: mat(c_, .75, vary=.06, edge=.08, dirt=.3)
        f.box(0, F-.004, z0, pw, .012, .56, P('#7cc6ea'))
        f.box(0, F-.008, z0, pw, .012, .12, P('#2f86c0'))
        f.cyl((pw*.34, F, z0+.43), (pw*.34, F-.016, z0+.43), .06, P('#ffd34d'), n=16)
        for e in range(6):
            hx, hz = -pw*.42+e*pw*.125, z0+.10+.05*math.sin(e*1.1)+.05*(e % 2)
            f.box(hx, F-.012-.002*(e % 2), hz, pw*.115, .012, .17, P(('#f58a93', '#fff4dc', '#ffd166', '#8ed6b0', '#c5b3e6', '#ef6a4e')[e]))
            f.box(hx, F-.018, hz+.16, pw*.13, .012, .035, P(('#c0483c', '#3f7fb0', '#7a5a3e')[e % 3]))
            f.box(hx, F-.02, hz+.06, .025, .012, .04, P('#3a5568'))
        for e in range(3):
            f.box(-pw*.3+e*pw*.28, F-.013, z0+.04+.02*(e % 2), pw*.12, .012, .014, P('#ffffff'))
    if rr.random() < .5:                                      # 홈통
        s = rr.choice((-1, 1))
        f.cyl((s*(w/2-.05), F-.025, 0), (s*(w/2-.05), F-.025, h), .016, mat('#d9d6cc', .5, vary=.08), n=6)
    if not mural and rr.random() < .45:
        aircon(f, rr.uniform(-.3, .3)*w, F-.08, fh*(st-1)+.08, .9)
    # 이층 난간이나 바깥 계단
    if st > 1 and rr.random() < .55:
        f.box(0, F-.13, fh-.045, w*.96, .26, .05, white)
        rail(f, (-w*.46, F-.24, fh), (w*.46, F-.24, fh), .2, white)
        for s in (-1, 1):
            rail(f, (s*w*.46, F-.24, fh), (s*w*.46, F, fh), .2, white, .13)
        K.pot(f, w*.3, F-.13, fh, .9)
    # 지붕
    if roof == 'flat':
        dk = mat(DECK[seed % len(DECK)], .8, vary=.18, scale=3.5, bump=.2)
        ph, pt = rr.uniform(.10, .17), .06
        cap = wm if rr.random() < .45 else white
        f.box(0, 0, h, w-.02, d-.02, .02, dk)
        f.box(0, F+pt/2-.02, h-.02, w+.05, pt, ph+.02, cap)
        f.box(0, -F-pt/2+.02, h-.02, w+.05, pt, ph+.02, cap)
        for s in (-1, 1):
            f.box(s*(w/2-pt/2+.02), 0, h-.02, pt, d-.03, ph+.02, cap)
        zt = h+.02
        q = rr.random()
        side = rr.choice((-1, 1))
        if q < .62:
            tank(f, side*(w/2-.2), .14, zt, rr.uniform(.11, .14), rr.choice(('#2f78c8', '#2f78c8', '#f2b92e')))
        if q > .45 and w > .9:                               # 옥탑방
            f.box(-side*(w/2-.27), .13, zt, .42, .4, .36, wm)
            f.box(-side*(w/2-.27), .13, zt+.36, .47, .45, .03, tin(('#7ab4e2', '#c8ccca', '#a8463f', '#98a3ab', '#6fa9dc', '#d9b57a', '#5fae8e')[(seed*5) % 7]), rx=.08)
            f.box(-side*(w/2-.27)+.04, -.08, zt+.03, .14, .02, .26, mat('#5a7f95', .5, vary=.05))
        elif q > .2:
            aircon(f, -side*(w/2-.2), .2, zt, 1.0)
        if K.t >= 1 and rr.random() < .55:                    # 빨랫줄
            g = mat('#c9ccc8', .4, metal=.4, vary=0)
            y0 = -.12
            for s in (-1, 1):
                f.cyl((s*w*.36, y0, zt), (s*w*.36, y0, zt+.36), .012, g, n=5)
            f.cyl((-w*.36, y0, zt+.35), (w*.36, y0, zt+.35), .006, g, n=4)
            xx = -w*.3
            while xx < w*.24:
                cw, ch = rr.uniform(.08, .15), rr.uniform(.13, .24)
                cl = mat(rr.choice(('#ffffff', '#ff8f9f', '#5fb4e4', '#ffd35c', '#f5f1e4', '#7fcfa4')), .8, vary=.04, edge=.1, dirt=.3)
                f.quad(((xx, y0-.01, zt+.35), (xx+cw, y0-.01, zt+.35), (xx+cw, y0-.035, zt+.35-ch), (xx, y0-.03, zt+.35-ch)), cl)
                xx += cw+.02
        for s in (-1, 0, 1):
            if rr.random() < .45:
                K.pot(f, s*w*.33, F+.13, zt, 1.0)
    else:
        m = tin(roof)
        ov, hr = .07, rr.uniform(.15, .24)
        fas = white if rr.random() < .6 else m
        if (seed % 3) and w < 1.25:                           # 박공이 앞을 본다
            for s in (-1, 1):
                e, r0 = s*(w/2+ov), 0
                A = [(e, F-ov, h-.02), (e, -F+ov, h-.02), (r0, -F+ov, h+hr), (r0, F-ov, h+hr)]
                if s < 0:
                    A = [A[1], A[0], A[3], A[2]]
                corr(f, m, *[Vector(q)+Vector((0, 0, .03)) for q in A])
                L = math.hypot(w/2+ov, hr)
                f.box(s*(w/4+ov/2), F-ov+.01, h+hr/2-.045, L, .025, .06, fas, ry=s*math.atan2(hr, w/2+ov))
            f.put(wm, [(-w/2, F, h-.01), (w/2, F, h-.01), (0, F, h+hr-.02), (-w/2, -F, h-.01), (w/2, -F, h-.01), (0, -F, h+hr-.02)], [(0, 1, 2), (4, 3, 5)])
            f.cyl((0, F-ov-.01, h+hr+.035), (0, -F+ov, h+hr+.035), .03, m, n=8)
            f.cyl((0, F-.005, h+hr*.45), (0, F-.02, h+hr*.45), .045, mat('#4c5a62', .6, vary=0), n=10)
        else:
            yr = .08
            corr(f, m, (-w/2-ov, F-ov, h+.01), (w/2+ov, F-ov, h+.01), (w/2+ov, yr, h+hr+.03), (-w/2-ov, yr, h+hr+.03))
            corr(f, m, (w/2+ov, -F+ov, h+.01), (-w/2-ov, -F+ov, h+.01), (-w/2-ov, yr, h+hr+.03), (w/2+ov, yr, h+hr+.03))
            f.box(0, F-ov+.01, h-.04, w+2*ov, .025, .05, fas)
            for s in (-1, 1):
                f.put(wm, [(s*w/2, F, h-.01), (s*w/2, -F, h-.01), (s*w/2, yr, h+hr)], [(0, 1, 2)])
            f.cyl((-w/2-ov, yr, h+hr+.04), (w/2+ov, yr, h+hr+.04), .032, m, n=8)
        for _ in range(rr.choice((0, 1, 1, 2))):               # 덧댄 함석과 눌러 둔 벽돌
            px = rr.uniform(-.3, .3)*w
            if (seed % 3) and w < 1.25:
                sl = -math.copysign(math.atan2(hr, w/2+ov), px)*-1
                f.box(px, rr.uniform(-.25, .1), h+hr*(1-abs(px)/(w/2+ov))+.045, w*.2, .24, .012, tin(rr.choice(('#a9c9de', '#8a9aa6', '#4f8fcb', '#b98a66'))), ry=sl)
            else:
                f.box(px, F+.18, h+hr*.28+.045, .24, .2, .012, tin(rr.choice(('#a9c9de', '#8a9aa6', '#4f8fcb', '#b98a66'))), rx=math.atan2(hr, .5))
        if rr.random() < .3:
            f.cyl((w*.28, .12, h), (w*.28, .12, h+hr+.24), .035, mat('#c9c5ba', .6, vary=.1), n=8)
            f.cyl((w*.28, .12, h+hr+.24), (w*.28, .12, h+hr+.28), .06, mat('#8c8f8f', .5, vary=.1), .02, 8)
        if rr.random() < .3:                                  # 접시 안테나
            q = f.p(-w*.3, F+.12, h+.2)
            f.b.cyl(q, q+Vector((-.03, -.05, .03)), .07, white, .085, 12)
    return h


def slat_tower(x, y, z):
    """마을 가운데 선 검은 널탑: 세로 널을 두른 여덟모 몸에 뾰족한 널지붕."""
    cols = [mat(c, .85, vary=.2, bump=.3, edge=.4) for c in ('#5a4636', '#6d5542', '#4a3a2e', '#7a6149')]
    dark = mat('#2f2620', .9, vary=.1)
    rr = random.Random(3)
    R, H, P = .5, 1.55, .72
    n = 8
    cor = [Vector((x+R*math.cos(pi/8+k*pi/4), y+R*math.sin(pi/8+k*pi/4), z)) for k in range(n)]
    with Bits(.006) as b:
        cyl(x, y, z-.3, R*.93, H+.3, dark, n=8, smooth=False)
        for k in range(n):
            a, c = cor[k], cor[(k+1) % n]
            q = 6
            ang = math.atan2(c.y-a.y, c.x-a.x)
            for i in range(q):
                p = a.lerp(c, (i+.5)/q)
                b.box(p.x, p.y, z-.05, (c-a).length/q*.74, .035, H+.05+rr.uniform(-.03, .03), rr.choice(cols), ang)
            for zz in (.28, .85, 1.38):
                p = (a+c)/2
                b.box(p.x*1.0, p.y, z+zz, (c-a).length*1.02, .06, .035, cols[2], ang)
            top = Vector((x, y, z+H+P))
            out = 1.16
            A, C = Vector((x, y, 0))+(a-Vector((x, y, z)))*out+Vector((0, 0, z+H-.03)), Vector((x, y, 0))+(c-Vector((x, y, z)))*out+Vector((0, 0, z+H-.03))
            for i in range(5):
                p0, p1 = A.lerp(C, i/5+.012), A.lerp(C, (i+1)/5-.012)
                t0, t1 = p0.lerp(top, .97), p1.lerp(top, .97)
                nn = (p1-p0).cross(top-p0).normalized()*.03
                b.put(rr.choice(cols), [p0, p1, t1, t0, p0+nn, p1+nn, t1+nn, t0+nn], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)])
    ball(x, y, z+H+P, .05, cols[0], sub=2)


def fish(b, x, y, z, s, c, seed=1, flip=1, tilt=0.0):
    """널조각을 이어 붙인 물고기. 벽 앞면(y)에 붙는다. flip 1이면 왼쪽을 본다."""
    rr = random.Random(seed)
    cs = [mat(q, .65, vary=.12, edge=.4) for q in c]
    P = lambda u, v: (x+flip*(u*math.cos(tilt)-v*math.sin(tilt)*flip)*s, z+(u*math.sin(tilt)*flip+v*math.cos(tilt))*s)
    H = (.17, .33, .42, .44, .40, .32, .23, .14)
    for i, hh in enumerate(H):
        u = -.5+(i+.5)*.105
        px, pz = P(u, 0)
        b.box(px, y-.02-rr.uniform(0, .02), pz-hh*s/2, s*.098, .04, hh*s, cs[0 if i < 2 else i % len(cs)])
    for q in (-1, 1):                                         # 꼬리: 벌어진 널 두 쪽
        px, pz = P(.45, q*.12)
        b.box(px, y-.025, pz-s*.055, s*.27, .04, s*.11, cs[0], ry=-flip*q*.75)
    px, pz = P(-.02, .25)
    b.box(px, y-.03, pz-s*.03, s*.26, .035, s*.09, cs[-1], ry=flip*.35)
    ex, ez = P(-.36, .05)
    b.cyl((ex, y-.04, ez), (ex, y-.065, ez), s*.06, mat('#ffffff', .4, vary=0, edge=0, dirt=0), n=10)
    b.cyl((ex, y-.06, ez), (ex, y-.075, ez), s*.032, mat('#20242a', .4, vary=0, edge=0, dirt=0), n=8)


def star(x, y, z, r, m, tilt=0.0, rz=0.0):
    """모서리가 도톰한 별."""
    R = at(x, y, z, rz) @ Matrix.Rotation(tilt, 4, 'Y')
    vs = [(0, -r*.34, 0), (0, r*.34, 0)]
    for k in range(10):
        a = pi/2+k*pi/5
        q = r if k % 2 == 0 else r*.52
        vs.append((q*math.cos(a), 0, q*math.sin(a)))
    fs = [(0, 2+k, 2+(k+1) % 10) for k in range(10)]+[(1, 2+(k+1) % 10, 2+k) for k in range(10)]
    ob = mesh([R @ Vector(v) for v in vs], fs, m)
    return bevel(ob, r*.05, 2)


def moon_boy(x, y, z, s=1.0, glow=False):
    """초승달에 걸터앉은 아이."""
    yel = mat('#ffbb16', .35, vary=.05, coat=.35, edge=.35)
    with group(at(x, y, z, .06, s)):
        box(.05, 0, 0, 2.5, .95, .16, mat('#26282c', .3, vary=.08, coat=.4, edge=.5), .02)
        box(.05, 0, -.03, 2.62, 1.07, .06, mat('#8d8b85', .8, vary=.1), .01)
        # 달: 바깥 둥근 호와 안쪽 호 사이. 가운데가 도톰하고 양 끝이 뾰족하다
        n = 40
        a0, a1 = math.radians(48), math.radians(338)
        Ro, cx, cz = .98, -.15, 1.13
        Ri, ix, iz = .80, .10, 1.26

        def ring_(k):
            a = a0+(a1-a0)*k/n
            o = Vector((cx+Ro*math.cos(a), 0, cz+Ro*1.06*math.sin(a)))
            i = Vector((ix+Ri*math.cos(a), 0, iz+Ri*1.06*math.sin(a)))
            u = k/n
            w = min(1, math.sin(pi*u)*1.5)**.8
            return o, i, w
        vs, fs = [], []
        m = 12
        for k in range(n+1):
            o, i, w = ring_(k)
            c = (o+i)/2
            hd = (o-i)/2*max(.04, min(1, w*1.15))
            th = .24*w+.02
            for j in range(m):
                b_ = 2*pi*j/m
                cs, sn = math.cos(b_), math.sin(b_)
                sq = lambda v: math.copysign(abs(v)**.55, v)
                vs.append(c+hd*sq(cs)+Vector((0, th*sq(sn), 0)))
        for k in range(n):
            for j in range(m):
                a, b_ = k*m+j, k*m+(j+1) % m
                fs.append((a, b_, b_+m, a+m))
        fs += [tuple(range(m-1, -1, -1)), tuple(n*m+j for j in range(m))]
        mesh(vs, fs, yel, smooth=True)
        star(-.72, -.36, .43, .33, yel, .18, .1)
        star(.93, -.18, .42, .29, yel, -.12, -.15)
        star(.62, -.33, .3, .17, yel, .25, .1)
        # 초승달에 올라앉아 사진을 찍는 아이: 붉은 웃옷, 파란 모자, 노란 가방
        up, jean, sk, hr = mat('#e8503f', .7, vary=.06), mat('#3d6fb0', .75, vary=.08), mat('#f2c39b', .55, vary=.02), mat('#2b211c', .6, vary=.1)
        cap, shoe, bagm = mat('#2f7fd0', .6, vary=.05, edge=.3), mat('#f4f1e8', .5, vary=.03), mat('#ffc93a', .6, vary=.06)
        with group(at(.17, -.02, .52, 0, .95) @ Matrix.Rotation(-.12, 4, 'X')):
            with Bits(0) as b:
                for q in (-1, 1):
                    b.cyl((q*.09, .05, .1), (q*.11, -.3, .12), .085, jean, .075, 10)
                    b.cyl((q*.11, -.29, .13), (q*.115, -.33, -.2), .07, jean, .06, 10)
                    b.box(q*.115, -.38, -.29, .11, .21, .09, shoe)
                b.cyl((.17, .02, .55), (.31, -.05, .72), .06, up, .055, 8)          # 흔드는 손
                b.cyl((.31, -.05, .72), (.36, -.1, .95), .052, up, .045, 8)
                b.cyl((-.17, .02, .55), (-.25, -.08, .33), .06, up, .055, 8)
                b.cyl((-.25, -.08, .33), (-.12, -.26, .22), .052, up, .045, 8)
                b.cyl((0, .04, .03), (0, .03, .56), .19, up, .15, 14)
                b.box(0, .2, .12, .26, .14, .38, bagm)
                for q in (-1, 1):
                    b.box(q*.1, -.13, .2, .035, .03, .36, bagm, rx=.12)
            ball(.365, -.11, 1.0, .055, sk, sub=2)
            ball(-.11, -.28, .22, .05, sk, sub=2)
            ball(0, .0, .8, .185, sk, .95, .92, 1.0, sub=3)
            ball(0, .045, .83, .19, hr, 1, .95, .95, sub=3)
            ball(0, .03, .9, .195, cap, 1, 1, .72, sub=3)
            box(0, -.19, .885, .25, .16, .03, cap, .01, rx=-.12)
            for q in (-1, 1):
                ball(q*.068, -.158, .82, .022, mat('#2b211c', .4, vary=0, edge=0, dirt=0), sub=1)


Y0, DY, DZ, R0 = -2.42, .98, .66, .62
ROWS = 6


def bend(x):
    """등고선: 양옆으로 갈수록 산 쪽으로 굽는다."""
    return .30*(x/4.5)**2-.05*x/4.5


def alley(y):
    return .10+.34*math.sin((y+2.6)*.85)


def level(r):
    return R0+DZ*r


def build(t):
    floor(mat('#cdbfa4', **STONE))
    K = Kit(t)
    pave(-4.6, 4.6, -4.75, -2.6, 0, ('#cdbfa8', '#bfae95', '#d6c9b4', '#c9b49c', '#c3b7a6'), .3, joint='#8d806b', jitter=.25)
    wall = brick('#bdb19b', '#a4977f', '#7f7461', .3, .13, .015)
    top = mat('#b9b2a2', .9, vary=.2, scale=4, bump=.4)
    # 산비탈 축대. 층마다 굽은 앞선
    for r in range(ROWS+1):
        yb = Y0+r*DY-.52
        x1 = 4.55
        front = [(x1*(-1+2*i/14), yb+bend(x1*(-1+2*i/14))) for i in range(15)]
        back = [(4.55, 3.9), (4.2, 4.42), (-4.2, 4.42), (-4.55, 3.9)]
        if r == ROWS:
            break
        prism(front+back, 0 if r == 0 else level(r-1)-.05, level(r) if r == 0 else DZ+.05, wall, .015, top)
    # 뒷산
    zt = level(ROWS-1)
    gr = mat('#6f9a4a', **GRASS)
    for i, (x, y, rx, ry, rz) in enumerate(((-3.3, 3.75, 1.35, .75, .75), (-1.2, 3.95, 1.5, .6, .65), (1.2, 4.0, 1.5, .55, .5), (3.3, 3.9, 1.3, .6, .55))):
        ball(x, y, zt-.1, 1, gr, rx, ry, rz, sub=4, rough=.1, seed=i)
    # 골목 계단
    n = 28
    ya, yb = Y0-1.36, Y0+(ROWS-1)*DY-.42
    run, rise = (yb-ya)/n, (level(ROWS-1)+.014)/n
    tread = mat('#f3ead8', .9, vary=.10, scale=5, bump=.3, dirt=.4)
    nose = mat('#5b5147', .8, vary=.2)
    hue = (('#f2b632', '#ffd65c', '#e58a35'), ('#e4573f', '#ff8a6a', '#f6d9b0'), ('#2fa9a0', '#7fdcc8', '#f4ead0'), ('#2f86cf', '#7cc4f0', '#f4ead0'), ('#ef6f98', '#ffb0c4', '#ffd65c'))
    tiles = [[mat(c, .45, vary=.10, coat=.25, edge=.3, dirt=.3) for c in g] for g in hue]
    rt = random.Random(9)
    with Bits(.008) as b:
        for i in range(n):
            y = ya+(i+.5)*run
            x, z = alley(y), i*rise
            b.box(x, y+.25, z-.3, .88, run+.5, rise+.3, tread)
            b.box(x, y-run/2+.015, z+rise-.028, .88, .045, .032, nose if i % 2 else tread)
            q = -.43
            while q < .41:
                w = rt.uniform(.07, .15)
                w = min(w, .43-q)
                b.box(x+q+w/2, y-run/2-.006, z+.012, w-.012, .03, rise-.045, rt.choice(tiles[(i//2) % 5]))
                q += w
    steel = mat('#e7ebea', .4, metal=.3, vary=.05, edge=.3)
    pts = [(alley(ya+(i+.5)*run)+.38, ya+(i+.5)*run, (i+1)*rise) for i in range(1, n, 3)]
    railing(pts, h=.36, m=steel, posts=.5, r=.016)
    # 집들
    skip_tower = (1.95, Y0+3*DY+bend(1.95))
    rr = random.Random(12)
    seed = 0
    last = None
    with Bits(.009) as b:
        for r in range(ROWS):
            for side in (-1, 1):
                yc = Y0+r*DY
                xa = alley(yc)+side*.49
                x = xa
                lim = (4.42, 4.52, 4.5, 4.45, 4.4, 4.2)[r]
                if r == ROWS-1 and side < 0:
                    lim = 2.35                                 # 왼쪽 위는 숲
                k = 0
                while True:
                    w = rr.uniform(.80, 1.28)
                    room = lim-side*x
                    if room < .62:
                        break
                    if room < w+.6:
                        w = room if room < 1.45 else room/2
                    cx = x+side*w/2
                    seed += 1
                    y = yc+bend(cx)
                    if r == 3 and side > 0 and abs(cx-skip_tower[0]) < w/2+.38:
                        x = skip_tower[0]+.62 if x > skip_tower[0]-.75 else x
                        if x < skip_tower[0]:
                            w = skip_tower[0]-.6-x
                            cx = x+w/2
                            if w < .5:
                                x = skip_tower[0]+.62
                                continue
                            house(b, K, cx, y, level(r), w, .8, 1, 0, '#f7f4ec', 'flat', seed)
                            x = skip_tower[0]+.62
                        continue
                    c = rr.choice([q for q in WALLS if q != last])
                    last = c
                    st = 2 if rr.random() < .36 and k > 0 else 1
                    if r == 0:
                        st = 1 if k else 2
                    if r == 2 and side > 0 and k in (1, 2):
                        st = 1
                    roof = 'flat' if rr.random() < .5 else rr.choice(ROOFS)
                    if r == 0 and k == 0:
                        c, roof = ('#f584ab', 'flat') if side < 0 else ('#93dccb', '#6fa9dc')
                    d = rr.uniform(.70, .84)
                    dy = rr.uniform(-.13, .07)
                    rz = rr.uniform(-.13, .13)+.12*cx/4.5
                    house(b, K, cx, y+dy, level(r)+(rr.choice((0, .06, .14, .24)) if k else 0), w*.965, d, st, rz if k else 0, c, roof, seed, .75, plain=r == 0 and side < 0 and k == 2, mural=r == 0 and side < 0 and k == 2)
                    x += side*w
                    k += 1
        # 전봇대와 전깃줄
        conc = mat('#b5b0a6', .8, vary=.12)
        dk = mat('#33383d', .6, vary=0)
        poles = []
        for (px, r, h) in ((-3.0, 1, 2.1), (-1.05, 3, 2.0), (3.35, 2, 2.1), (1.15, 5, 1.6), (-1.62, 0, 2.2)):
            py = Y0+r*DY+bend(px)-.47
            z = level(r)
            b.cyl((px, py, z), (px, py, z+h), .038, conc, .026, 8)
            b.box(px, py, z+h-.18, .5, .035, .035, dk)
            b.box(px, py, z+h-.36, .36, .035, .035, dk)
            for q in (-.2, 0, .2):
                b.cyl((px+q, py, z+h-.15), (px+q, py, z+h-.08), .016, mat('#efece2', .4, vary=0), n=6)
            b.cyl((px+.09, py-.02, z+h-.68), (px+.09, py-.02, z+h-.46), .06, mat('#8f979b', .5, vary=.06), n=10)
            poles.append(Vector((px, py, z+h-.09)))
    for i, j in ((0, 1), (1, 3), (3, 2), (0, 4), (4, 2)):
        for q in (-.2, .2):
            a, c = poles[i]+Vector((q, 0, 0)), poles[j]+Vector((q, 0, 0))
            tube([tuple(a.lerp(c, k/10)-Vector((0, 0, .16*4*(k/10)*(1-k/10)))) for k in range(11)], .0075, dk, res=0, smooth=False)
    slat_tower(skip_tower[0], skip_tower[1]+.0, level(3))
    # 꼭대기 마을회관과 숲
    with Bits(.009) as b:
        house(b, K, alley(yb)-.02, 3.1, level(5), 1.15, .7, 1, 0, '#a9d6ec', 'flat', 902, .3)
    ff = random.Random(31)
    trees = []
    for i in range(19):
        x = -4.15+8.3*(i+.5)/19+ff.uniform(-.15, .15)
        yy = 3.95+ff.uniform(-.2, .3)
        trees.append((x, yy, zt+.05+ff.uniform(.1, .3), ff.uniform(.85, 1.35)))
    for i in range(16):
        trees.append((-4.15+(i % 8)*.35, 2.75+.55*(i//8)+ff.uniform(-.15, .2), zt+ff.uniform(-.1, .05), ff.uniform(.6, 1.05)))
    for x, y, h in ((1.75, 3.5, .7), (2.35, 3.62, .85), (3.0, 3.42, .65), (3.6, 3.5, .8), (4.1, 3.3, .7), (-.75, 3.55, .7)):
        trees.append((x, y, zt+.02, h))
    pal = ('broad', 'light', 'broad', 'dark', 'light', ('#a9803c', '#c49a48', '#8d8f3f', '#d0a94f'), 'broad')
    for i, (x, y, z, h) in enumerate(sorted(trees, key=lambda q: -q[1])):
        leafy(x, y, z, h, i+3, pal[(i*3) % 7], spread=1.25, size=.095)
    ivy = []
    iv = random.Random(8)
    for r in range(ROWS):                                     # 축대 옆구리에 늘어진 덩굴
        for q in range(4):
            y = Y0+r*DY-.4+bend(4.55)+q*.25
            ivy.append((4.5, y, level(r)-iv.uniform(.05, .3), .07, .16, iv.uniform(.14, .3)))
            if iv.random() < .5:
                ivy.append((-4.48, y, level(r)+.02, .1, .14, .1))
    leaves(ivy, 'light', .07, 200, 6, core=False)
    K.plant()
    plaza(t)


def planter(x, y, w, seed, rz=0.0):
    box(x, y, 0, w, .3, .2, planks('#c08a52', '#7a5230', .07, 'x'), .012, rz)
    rr = random.Random(seed)
    P = [(x+rr.uniform(-.44, .44)*w, y+rr.uniform(-.1, .1), .2) for _ in range(int(26*w))]
    tufts(P, .13, seed=seed, n=5)
    blossoms([(a, c, .3+rr.uniform(0, .07)) for a, c, _ in P], ('#ff5f7e', '#ffd34d', '#ffffff', '#c58ae8'), .05, seed)


def plaza(t):
    """골목 아래 작은 마당."""
    yw = Y0-.52
    F = lambda x: yw+bend(x)-.01
    cols = (('#2f8fd0', '#f6f2e6', '#58b4e0'), ('#f0a92e', '#e4604e', '#ffd34d'), ('#3fa27c', '#f6f2e6', '#8ed6b0'), ('#e4604e', '#f6f2e6', '#f58a93'), ('#8a6bd0', '#c5b3e6', '#f6f2e6'))
    with Bits(.006) as b:
        for i in range(5):
            x = -4.1+i*.72
            fish(b, x, F(x), .28+(.05, .16, .02, .13, .06)[i], (.42, .54, .40, .5, .44)[i], cols[i % 5], i+1, 1, (.1, -.05, .15, .05, -.1)[i])
        for i in range(5):
            x = 1.15+i*.72
            fish(b, x, F(x), .28+(.12, .02, .14, .04, .1)[i], (.52, .4, .5, .44, .4)[i], cols[(i+2) % 5], i+11, 1, (0, .12, -.08, .1, 0)[i])
    planter(-3.9, -4.35, .8, 3)
    planter(-1.2, -3.35, .8, 4)
    if t >= 1:
        folk(alley(-.9)+.02, -.9, 1.93, .58, '#33363c', '#23262b', 3, pose='walk', face=pi/2, bag='#4a4f58')
        folk(alley(-3.0)-.12, -3.05, .56, .58, '#ffd34d', '#3f5f8f', 5, pose='walk', face=pi/2, bag='#e4604e')
        folk(-2.2, -3.75, .03, .62, '#ef6a4e', '#3f4f6f', 8, pose='wave', face=-1.2)
        folk(-2.65, -3.65, .03, .60, '#f6f2e6', '#5b86b8', 9, face=-1.7, dress=True, long=True)
        leafy(4.0, -3.35, .02, 1.05, 4, 'cherry', spread=1.15, size=.075)
        prism([(4.0+.27*math.cos(a*pi/4), -3.35+.25*math.sin(a*pi/4)) for a in range(8)], .02, .12, mat('#d8cbb4', **STONE), .02)
        if t < 2:
            folk(2.55, -3.85, .03, .62, '#3f8fc4', '#5c4a3a', 61, face=2.3, pose='wave', bag='#e4604e')
            folk(3.0, -3.95, .03, .60, '#ff9cb8', '#fbf8ef', 62, face=2.0, dress=True, long=True)
            folk(1.35, -4.2, .03, .44, '#53a58c', '#3f4f6f', 63, face=1.2, pose='walk')
        with Bits(.008) as b:                                 # 나무 긴의자
            w_ = planks('#c08a52', '#7a5230', .05, 'x')
            for q in (0, .09, .18):
                b.box(-3.05, -4.35+q, .20, .72, .07, .03, w_)
            for q in (-.28, .28):
                b.box(-3.05+q, -4.26, .02, .05, .24, .18, mat('#4b5358', .5, metal=.3, vary=.05))
    if t >= 2:
        moon_boy(2.7, -4.0, .03, .94)
        folk(1.15, -4.25, .03, .62, '#4aa3c8', '#2f3f5f', 14, face=.35, pose='work')
        # 길가 찻집: 파라솔과 탁자
        parasol(-3.35, -3.55, .03, .5, '#ffffff', '#3fa8a0', h=.95)
        wd = mat('#c58b52', .7, vary=.15)
        cyl(-3.35, -3.55, .36, .24, .035, wd, n=20)
        cyl(-3.35, -3.55, .03, .04, .34, wd, n=8)
        folk(-3.75, -3.5, .03, .55, '#8a6bd0', '#4a4f58', 21, face=0, pose='sit')
        box(-3.76, -3.5, .03, .2, .2, .17, wd, .01)
        box(-2.95, -3.5, .03, .2, .2, .17, wd, .01)
        with Bits(.006) as b:                                 # 길 안내 물고기 기둥
            pm = planks('#8a5f3c', '#54371f', .06, 'z')
            b.box(-.95, -4.35, 0, .08, .08, 1.15, pm)
            for k, (c, fl) in enumerate(((cols[1], 1), (cols[0], -1), (cols[2], 1))):
                fish(b, -.95+.1*fl, -4.40, 1.02-k*.24, .5, c, 31+k, -fl)
    if t >= 3:
        bunting((-4.3, -2.75, 2.0), (-.45, -2.95, 1.85), 15, .28, size=.14)
        bunting((.75, -2.95, 1.85), (4.3, -2.7, 2.0), 14, .28, size=.14)
        for r in (1, 3, 4):                                   # 골목 위로 꿰어 단 등
            y = Y0+r*DY-.45
            paper_lamps((alley(y)-.5, y, level(r)+1.25), (alley(y)+.5, y, level(r)+1.25), 4, .08, r=.085, glow=3.5)
        folk(3.95, -4.35, .03, .6, '#f58a93', '#f6f2e6', 41, face=2.6, dress=True, long=True)
        folk(-1.75, -4.4, .03, .62, '#53a58c', '#5c4a3a', 43, face=.5, pose='walk', hat='#f1e2b8')
        folk(-1.45, -4.2, .03, .42, '#ffd34d', '#e4604e', 44, face=.5, pose='walk')
        folk(.35, -3.95, .03, .6, '#b05ad0', '#3f4f6f', 45, face=pi/2, pose='wave')
        for i in range(5):                                    # 아이가 든 풍선
            a = i*1.3
            c = ('#ff5f7e', '#ffd34d', '#4fb4e8', '#7fd08a', '#ff8a3c')[i]
            q = (-1.32+.13*math.cos(a), -4.22+.1*math.sin(a), 1.02+.07*(i % 3))
            ball(*q, .1, mat(c, .25, vary=0, coat=.6), 1, 1, 1.2, sub=3)
            beam((-1.35, -4.28, .3), (q[0], q[1], q[2]-.1), .005, mat('#ffffff', .6, vary=0), n=4)
        lamp_post(-.3, -4.45, .0, 1.25, 1)
        lamp_post(1.05, -3.35, .0, 1.25, 1)
