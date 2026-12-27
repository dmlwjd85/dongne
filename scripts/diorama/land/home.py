"""모든 도시가 함께 쓰는 동네 칸: 빈 땅, 한옥, 복도식 아파트, 신도시.

집들은 특정 건물을 옮긴 것이 아니라 시대마다의 특징을 과자 집처럼 통통하게 지어낸 것이다.
"""
from toys import *

BASE = dict(side=('#3f9c8c', '#86cfb6'), wave='#fff6e6', deco='flower')
LIFT = 0
LIGHT = lambda t: dict(sun=3.1, sky=1.02, warm='#fff0d8', skycol=('#cfe9f8', '#fff4e6'))

WAY = {0: [(0, -5.2), (.1, -3.7), (0, -2.5)], 1: [(.35, -5.2), (.15, -4.1), (.45, -3.1), (.3, -2.2)], 2: None, 3: None}


def yard(path=None, wide=.62, tone=('#8fd06a', '#6dbb5c', '#b4e07f'), h=.16, bare=None):
    """폭신한 잔디밭. bare는 (x, y, 반지름x, 반지름y) 흙마당."""
    a, b, c = (lin(q) for q in tone)
    P = rounded_line(path, 8, False) if path else None

    def z(x, y):
        e = np.clip((-inside(x, y, .30))/.55, 0, 1)
        v = h*(1-(1-e)**2.4)+.035*waves2(x, y, 1.1, 2)*e+.012*np.maximum(0, waves2(x, y, 9, 1)*waves2(y, x, 8, 4))*e
        if P:
            v = v-.05*np.exp(-(near(x, y, P)[0]/wide)**6)
        return v

    def col(x, y, _):
        k = blend(np.broadcast_to(a, (*x.shape, 3)), b, .5+.6*waves2(x, y, 1.1, 1))
        k = blend(k, c, .9*waves2(x, y, 1.9, 5)-.15)
        if bare:
            q = np.hypot((x-bare[0])/bare[2], (y-bare[1])/bare[3])**1.0+.03*waves2(x, y, 3, 2)
            q = (np.abs((x-bare[0])/bare[2])**4+np.abs((y-bare[1])/bare[3])**4)**.25+.025*waves2(x, y, 3, 2)
            k = blend(k, lin('#d9b98c'), (1.0-q)/.03)
            k = blend(k, lin('#f3dcb2'), (.955-q)/.04)
        if P:
            w = near(x, y, P)[0]+.03*waves2(x, y, 3, 3)
            k = blend(k, lin('#d9b98c'), (wide-w)/.03)
            k = blend(k, lin('#f6e2bd'), (wide-.07-w)/.04)
        return k
    field(z, col, glaze('grass', .62, .12, .18, felt=.5, bump=.55, bscale=17), .042, .20)
    return lambda x, y: float(z(np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])


def slabs(pts, cols=('#e9ddc8', '#d8c9b2', '#f4ead8'), r=.36, seed=3):
    rr = random.Random(seed)
    g = C(.02, .010, seed)
    for x, y, z in pts:
        g.add(C.ell((x, y, z), (r*rr.uniform(1.0, 1.2), r*rr.uniform(.62, .76), .10), (0, 0, rr.uniform(-.2, .2))), cols[rr.randrange(3)])
    g.bake(.030, glaze('stone', .42, .4, .12, bump=.22, bscale=7))


# ------------------------------------------------------------------ 기와지붕
def tiled_roof(cx, cy, z, lx, ly, h, ridge, lift=.42, tile='#52779c', dark='#3f5f80', cap='#fff6e6', gap=.50, r=.185, warp=None):
    """처마 끝이 버선코처럼 들린 통통한 기와지붕. 기와는 조개껍데기처럼 한 장씩 겹친다."""
    def T(x, y):
        a = np.clip(1-np.abs(y)/ly, 0, 1)
        b = np.clip((lx-np.abs(x))/(lx-ridge), 0, 1)
        u = np.minimum(a, b)
        c = np.clip(np.abs(x)/lx, 0, 1.1)**3
        e = np.clip(np.abs(y)/ly, 0, 1.1)**2
        return z+h*(.45*u+.55*u**1.8)+lift*c*(.35+.65*e)*(1-u)**1.5

    def body(p):
        x, y = p[..., 0]-cx, p[..., 1]-cy
        t = T(x, y)
        s = .62
        d = np.maximum((p[..., 2]-t)*s, (t-.26-p[..., 2])*s)
        q = np.maximum(np.abs(x)-lx, np.abs(y)-ly)
        return np.sqrt(np.maximum(d+.10, 0)**2+np.maximum(q+.10, 0)**2)+np.minimum(np.maximum(d, q)+.10, 0)-.10
    g = C(.05, .006, 5)
    g._add(body, (cx-lx-.05, cy-ly-.05, z-.45), (cx+lx+.05, cy+ly+.05, z+h+.3), dark, .05)
    zf = lambda x, y: float(T(np.float32(x), np.float32(y)))
    light = '#6d93b6'

    def roll(P0, P1, k):
        """마루에서 처마까지 한 줄. 장마다 끝이 도톰하다."""
        L = math.dist(P0, P1)
        n = max(1, int(round(L/.46)))
        for i in range(n):
            t0, t1 = i/n, (i+1)/n
            a = [P0[q]+(P1[q]-P0[q])*t0 for q in (0, 1)]
            b = [P0[q]+(P1[q]-P0[q])*(t1+.03) for q in (0, 1)]
            A = (cx+a[0], cy+a[1], zf(*a)-.02)
            B = (cx+b[0], cy+b[1], zf(*b)+.050)
            g.add(C.cap(A, B, r*.84, r*1.04), tile if (i+k) % 3 else light, .045)
        if P1[1] < 0 and abs(P1[1]) >= ly*.98:                    # 앞 처마 끝의 둥근 막새
            g.add(C.ell((B[0], B[1]-r*.62, B[2]-.03), (r*.98, .085, r*.98)), light, .02)
            g.add(C.ell((B[0], B[1]-r*.62-.075, B[2]-.03), (r*.40, .045, r*.40)), cap, .008)
    n = int(round(2*(lx-.18)/gap))
    for i in range(n+1):
        x = -(lx-.18)+2*(lx-.18)*i/n
        y1 = .05 if abs(x) <= ridge else ly*(1-(lx-abs(x))/(lx-ridge))
        if ly-y1 > .30:
            for q in (-1, 1):
                roll((x, q*y1), (x, q*ly), i)
    m = int(round(2*ly/gap))
    for i in range(1, m):
        y = -ly+2*ly*i/m
        x1 = ridge+(lx-ridge)*(abs(y)/ly)
        if lx-x1 > .30:
            for q in (-1, 1):
                roll((q*x1, y), (q*lx, y), i)
    top = z+h+.12
    P = [(cx+ridge*1.12*t, cy, top+.22*abs(t)**2.4) for t in np.linspace(-1, 1, 11)]
    g.add(C.rope(P, .20), cap, .05)
    g.add(C.rope([(a, b, c+.19) for a, b, c in P], .135), dark, .03)
    for q in (-1, 1):
        g.add(C.ell((cx+q*ridge*1.15, cy, top+.42), (.20, .20, .27)), dark, .07)
        for w in (-1, 1):
            K = [(cx+q*(ridge+(lx-.05-ridge)*t), cy+w*(ly-.05)*t, zf(q*(ridge+(lx-ridge)*t), w*ly*t)+.17) for t in np.linspace(.04, 1, 8)]
            if w > 0:
                g.add(C.rope([(a, b, c-.05) for a, b, c in K], [.15]*7+[.12]), light, .06)
                continue
            g.add(C.rope(K, [.175]*6+[.19, .20]), cap, .05)
            e = K[-1]
            g.add(C.ell((e[0]+q*.05, e[1]+w*.05, e[2]+.02), (.15, .15, .13)), dark, .02)
    return g.bake(.036, glaze('roof', .28, .7, .08, bump=.07, bscale=6), warp=warp)


def cherry(x, y, z, h=3.0, seed=2, cols=('#ffb0c8', '#ffc6d8', '#ff9dbd')):
    """솜사탕 같은 벚나무. 꽃송이가 송이송이 붙어 있고 꽃잎이 바닥에 떨어진다."""
    rr = random.Random(seed)
    k = h/3.0
    g = C(.12, .016, seed)
    g.add(C.rope([(0, 0, -.1), (-.10*k, 0, .55*k), (.10*k, 0, 1.05*k), (.05*k, 0, 1.75*k)], [.24*k, .19*k, .16*k, .11*k]), '#a9694a')
    g.add(C.cap((0, 0, .85*k), (-.72*k, -.05, 1.45*k), .12*k, .07*k), '#a9694a')
    g.add(C.cap((.08*k, 0, 1.0*k), (.72*k, -.02, 1.55*k), .12*k, .07*k), '#a9694a')
    for a in range(5):
        an = a*2*pi/5+.3
        g.add(C.cap((0, 0, .04), (.32*k*math.cos(an), .32*k*math.sin(an), -.03), .11*k, .06*k), '#955a40', .10)
    o = [g.bake(.034, glaze('wood', .5, .25, .1, bump=.25, bscale=9))]
    f, fl = C(.05, .016, seed+1), C(.015, 0, seed)
    blobs = ((0, .10, 2.05, .74), (-.78, 0, 1.72, .56), (.78, 0, 1.80, .58), (-.36, -.12, 2.45, .52), (.40, -.05, 2.52, .54), (.05, -.42, 1.78, .50))
    for i, (a, b, c, r) in enumerate(blobs):
        a, b, c, r = a*k, b*k, c*k, r*k
        f.add(C.ell((a, b, c), (r*.92, r*.86, r*.84)), cols[i % 3], .10)
        for m in range(12):
            u, v = m*2.4+i, math.asin(1-2*(m+.5)/12)
            f.add(C.ell((a+r*.74*math.cos(v)*math.cos(u), b+r*.70*math.cos(v)*math.sin(u), c+r*.68*math.sin(v)), r*rr.uniform(.34, .42)), cols[(m+i) % 3], .045)

    def flower(p, s):
        for j in range(5):
            w = j*2*pi/5+.3
            fl.add(C.ell((p[0]+s*math.cos(w), p[1]-.3*s*math.sin(w), p[2]+s*.85*math.sin(w)), s*.72), '#fff0f4')
        fl.add(C.ell((p[0], p[1]-s*.55, p[2]+s*.35), s*.50), '#ff7fa0', .004)
    for i, (a, b, c, r) in enumerate(blobs):                     # 겉에 드러난 자리에만 큼직한 꽃
        for m in range(9):
            u, v = rr.uniform(-2.8, -.3), rr.uniform(-.25, 1.25)
            n = (math.cos(v)*math.cos(u), math.cos(v)*math.sin(u), math.sin(v))
            p = [(a+n[0]*r*1.04), (b+n[1]*r*1.0), (c+n[2]*r*1.0)]
            if any(math.dist(p, q[:3]) < q[3]*.97 for j, q in enumerate(blobs) if j != i):
                continue
            flower([t*k for t in p], .085*k)
    for m in range(9):
        a, d = rr.uniform(0, 2*pi), rr.uniform(.45, 1.25)
        fl.add(C.ell((d*math.cos(a), d*.8*math.sin(a)-.15, .05), (.085, .06, .03), (0, 0, a)), '#ffc6d8')
    o += [f.bake(.036, glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13)), fl.bake(.024)]
    for a in o:
        put(a, x, y, z)


def lantern(x, y, z, s=1.0):
    """버섯갓을 쓴 석등."""
    g = C(.05, .010, 6)
    g.add(C.spun((0, 0, 0), [(0, .36), (.12, .36), (.20, .20), (.50, .15), (.58, .30), (.70, .32)]), '#d9cfc0')
    g.add(C.brick((0, 0, .90), (.24, .24, .23), .12), '#e6dccd', .03)
    for q in ((0, -.24, 0), (-.24, 0, pi/2), (.24, 0, pi/2)):
        g.dab(C.brick((q[0], q[1], .90), (.12, .07, .14), .07, (0, 0, q[2])), '#ffd766', .012)
    g.add(C.spun((0, 0, 1.08), [(0, .50), (.10, .47), (.24, .24), (.34, .10)]), '#c9beae', .03)
    g.add(C.ell((0, 0, 1.50), .11), '#d9cfc0', .04)
    put(g.bake(.028, glaze('stone', .42, .4, .12, bump=.22, bscale=7)), x, y, z, 0, s)


def puppy(x, y, z, s=1.0, rz=0.0):
    """꼬리를 만 하얀 강아지."""
    g = C(.08, .005, 4)
    g.add(C.ell((0, .12, .30), (.27, .32, .28)), '#fffaf0')
    for q in (-1, 1):
        g.add(C.cap((q*.14, -.08, .26), (q*.13, -.16, .06), .10, .085), '#fffaf0', .05)
        g.add(C.ell((q*.20, .28, .11), (.13, .19, .11)), '#fffaf0', .05)
        g.add(C.cap((q*.19, -.04, .86), (q*.235, -.03, 1.03), .11, .055), '#f3cfa2', .04)
        g.dab(C.ell((q*.20, -.30, .60), (.075, .09, .05)), '#ff9f92', .025)
    g.add(C.ell((0, -.08, .68), (.32, .29, .27)), '#fffaf0', .05)
    g.add(C.ell((0, -.31, .60), (.135, .12, .10)), '#ffffff', .04)
    g.add(C.rope([(0, .40, .42), (.03, .50, .58), (.05, .38, .70), (.05, .27, .62)], [.10, .11, .10, .075]), '#f3cfa2', .04)
    g.add(C.hoop((0, -.02, .47), .20, .055), '#e8504a', .015)
    o = [g.bake(.022, glaze('toy', .34, .5, .18, bump=.06)), bead([(-.125, -.335, .71), (.125, -.335, .71)], (.038, .03, .046)), bead([(0, -.425, .645)], (.048, .035, .036))]
    for a in o:
        put(nod(a, .48, .48), x, y, z, rz, s)


def belly(cx, cy, z0, H, a=.05, lean=0.0, flare=0.0):
    """벽이 자로 그은 듯하지 않게: 허리가 살짝 부르고 위가 조금 벌어지거나 기운다."""
    def f(v):
        t = np.clip((v[:, 2]-z0)/H, 0, 1.3)
        k = 1+a*np.sin(pi*np.clip(t, 0, 1))+flare*t*t
        o = v.copy()
        o[:, 0] = cx+(v[:, 0]-cx)*k+lean*np.sin(t*pi*.5)
        o[:, 1] = cy+(v[:, 1]-cy)*k
        return o
    return f


def house(cx, cy, z, w, d, h, n, roof, seed=3, rail=True):
    """기단, 배부른 기둥, 창호지 문, 기와지붕."""
    rr = random.Random(seed)
    st = C(.04, .014, seed)
    st.add(C.brick((cx, cy, z+.14), (w+.42, d+.42, .28), .22), '#cdbfae')
    for q, L in ((0, w+.40), (1, d+.40), (2, d+.40)):
        m = max(4, int(L*2/.42))
        for i in range(m):
            t = -L+2*L*(i+.5)/m
            p = (cx+t, cy-d-.42, z+.12) if q == 0 else (cx+(-1 if q == 1 else 1)*(w+.42), cy+t, z+.12)
            r = L/m*rr.uniform(.98, 1.18)
            st.add(C.ell(p, (r, .17, rr.uniform(.20, .27)) if q == 0 else (.17, r, rr.uniform(.20, .27))), ('#e6dac8', '#cbbca9', '#d8cab8', '#bfb0a2')[rr.randrange(4)], .025)
    st.bake(.036, glaze('stone', .42, .4, .12, bump=.22, bscale=7))
    b = C(.035, .008, seed+2)
    z0 = z+.38
    b.add(C.brick((cx, cy, z0+h/2), (w, d, h/2+.10), .16), '#fff1d2')
    wood, wd = '#c0703f', '#9a5230'
    xs = [cx-w+.04+(2*w-.08)*i/n for i in range(n+1)]
    for x in xs:
        b.add(C.rope([(x, cy-d-.04, z0), (x, cy-d-.09, z0+h*.45), (x, cy-d-.04, z0+h)], [.165, .195, .155]), wood, .02)
    for q in (-1, 1):
        for u in (-.0, 1.0):
            b.add(C.cap((cx+q*(w+.03), cy-d+2*d*u, z0), (cx+q*(w+.03), cy-d+2*d*u, z0+h), .165), wood, .02)
        b.add(C.cap((cx+q*(w+.03), cy-d, z0+h), (cx+q*(w+.03), cy+d, z0+h), .15), wood, .02)
        b.add(C.brick((cx+q*(w+.03), cy, z0+h*.52), (.08, .36, .40), .14), wood, .02)
        b.dab(C.brick((cx+q*(w+.10), cy, z0+h*.52), (.10, .27, .31), .10), '#ffe29a', .015)
    b.add(C.cap((cx-w, cy-d-.05, z0+h), (cx+w, cy-d-.05, z0+h), .16), wood, .02)
    if rail:
        b.add(C.brick((cx, cy-d-.36, z0+.08), (w+.20, .44, .12), .10), '#dd935a', .02)
    for i in range(n):                                           # 불 켜진 창호지 문
        x, hw = (xs[i]+xs[i+1])/2, (xs[i+1]-xs[i])/2-.17
        b.add(C.brick((x, cy-d-.06, z0+h*.50), (hw, .08, h*.40), .11), wood, .015)
        for q in (-1, 1):
            c = x+q*hw*.47
            b.add(C.brick((c, cy-d-.12, z0+h*.50), (hw*.40, .07, h*.335), .09), '#ffe7a6', .012)
            for v in (-.36, 0, .36):
                b.dab(C.brick((c, cy-d-.18, z0+h*(.50+v*.55)), (hw*.42, .08, .020), .006), wood, .010)
            b.dab(C.brick((c, cy-d-.18, z0+h*.50), (.020, .08, h*.34), .006), wood, .010)
    W0 = belly(cx, cy, z0, h, .045)
    b.bake(.032, glaze('toy', .34, .5, .18, bump=.08), warp=W0)
    tiled_roof(cx, cy+.05, z0+h+.16, w+roof[0], d+roof[1], roof[2], roof[3], roof[4])
    return z0


def hanok():
    zf = yard([(-.35, -5.2), (-.25, -4.1), (-.45, -3.0), (-.35, -1.6)], .66, bare=(.0, -.35, 3.95, 2.3))
    z = .20
    house(.62, 3.05, z, 2.25, .85, 2.35, 3, (.72, .75, 1.45, 1.45, .46), 9, False)            # 뒤채
    cx, cy, w, d, h = -.42, .62, 2.62, .88, 2.02
    z0 = house(cx, cy, z, w, d, h, 4, (.66, .62, 1.20, 1.70, .46), 3)                         # 앞채
    g = C(.03, .008, 5)                                          # 툇마루 난간과 돌계단
    for a, b in ((cx-w-.12, cx-.82), (cx+.92, cx+w+.12)):
        for zz in (.36, .62):
            g.add(C.cap((a, cy-d-.74, z0+zz), (b, cy-d-.74, z0+zz), .080), '#c0703f')
        m = max(2, int((b-a)/.42))
        for i in range(m+1):
            x = a+(b-a)*i/m
            g.add(C.cap((x, cy-d-.74, z0+.10), (x, cy-d-.74, z0+.66), .085), '#dd935a', .02)
            g.add(C.ell((x, cy-d-.74, z0+.76), .115), '#c0703f', .02)
    for i in range(3):
        g.add(C.brick((cx+.05, cy-d-.95-.42*i, z+.30-.17*i), (.84+.06*i, .23, .15), .12), ('#f4ebdd', '#e6dac8', '#f4ebdd')[i], .008)
    g.bake(.032, glaze('toy', .34, .5, .18, bump=.08))
    oldpine(-3.75, 1.35, zf(-3.75, 1.35)-.03, 5.4, 2)
    oldpine(-3.65, -2.45, zf(-3.65, -2.45)-.03, 2.35, 6, -1)
    cherry(3.45, -.75, zf(3.45, -.75)-.03, 3.1, 3)
    lantern(3.05, -2.75, zf(3.05, -2.75)-.03, 1.18)
    pebbles([(-3.05, -3.10, .16, .30, '#d6c8b6'), (-2.65, -3.35, .12, .20, '#b9aa9c'), (3.75, -3.15, .14, .26, '#c6b6a4'), (2.45, -3.30, .12, .20, '#d6c8b6')], 3)
    az = ('#ff7fa8', '#ff9dbd', '#ff6b98')
    puffs([(x, y, zf(x, y)) for x, y in ((-4.0, -3.45), (-3.35, -3.85), (3.75, -3.80), (2.55, -3.90), (-2.55, -1.75), (2.05, -1.75))], 5, az, '#58a84f', .16)
    slabs([(-.35, -4.40, zf(-.35, -4.40)+.03), (-.20, -3.62, zf(-.20, -3.62)+.03), (-.42, -2.86, zf(-.42, -2.86)+.03)], r=.44)
    bush([(-2.0, -4.15, zf(-2.0, -4.15)-.03, .62, 1), (-1.45, -4.25, zf(-1.45, -4.25)-.03, .52, 1)], 9, ('#ffffff', '#ffd1a8'))
    daisies([(x, y, zf(x, y)) for x, y in ((1.15, -2.95), (1.3, -4.1), (4.2, 1.6), (4.1, -4.4), (-4.1, -4.3))], 2)


# ------------------------------------------------------------------ 나무와 탈것
def oldpine(x, y, z, h=5.2, seed=2, side=1):
    """용틀임하는 늙은 소나무. 납작한 잎구름이 층층이 걸린다."""
    rr = random.Random(seed)
    k = h/5.2
    q = side
    T = rounded_line([(0, 0), (-.30, 1.0), (.28, 2.0), (-.12, 3.0), (.42, 3.9), (.30, 4.5)], 5, False)
    n = len(T)
    g = C(.12, .020, seed)
    g.add(C.rope([(q*a*k, .06*math.sin(b*2), b*k) for a, b in T], [(.34-.22*i/n)*k for i in range(n)]), '#a9694a')
    for a in range(5):
        an = a*2*pi/5+.3
        g.add(C.cap((0, 0, .06), (.42*k*math.cos(an), .42*k*math.sin(an), -.02), .17*k, .09*k), '#955a40', .12)
    for (a, b, c), (d, e, f) in (((-.02, 0, 1.6), (-.95, -.10, 2.25)), ((.02, 0, 2.6), (1.05, -.12, 3.05)), ((-.05, 0, 3.1), (-.85, .05, 3.75))):
        g.add(C.rope([(q*a*k, b, c*k), (q*(a+d)/2*k, e, (c+(f-c)*.35)*k), (q*d*k, e, f*k)], [.14*k, .11*k, .08*k]), '#a9694a', .08)
    o = [g.bake(.038, glaze('wood', .5, .25, .1, bump=.30, bscale=9))]
    f = C(.06, .016, seed+3)
    cols = ('#4f9f5c', '#62b56a', '#438f55')
    for i, (a, b, c, r) in enumerate(((-1.0, -.12, 2.45, .74), (1.10, -.14, 3.25, .78), (-.88, .05, 3.98, .72), (.34, -.02, 4.72, .92))):
        a, c, r = q*a*k, c*k, r*k
        f.add(C.ell((a, b, c), (r, r*.84, r*.30)), cols[2], .08)
        for m in range(10):
            an = 2*pi*m/10+rr.uniform(-.12, .12)
            f.add(C.ell((a+r*.80*math.cos(an), b+r*.66*math.sin(an), c+rr.uniform(-.02, .05)), (r*.33, r*.31, r*.25)), cols[(i+m) % 3], .05)
        for m in range(6):
            an = 2*pi*m/6+.4
            f.add(C.ell((a+r*.42*math.cos(an), b+r*.36*math.sin(an), c+r*.14), (r*.34, r*.32, r*.22)), '#7cc97c' if m % 2 else '#6fbf73', .05)
        f.add(C.ell((a, b, c+r*.24), (r*.34, r*.32, r*.20)), '#8bd486', .06)
    o.append(f.bake(.036, glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13)))
    for a in o:
        put(a, x, y, z)


def roundtree(x, y, z, h=1.4, seed=1, c=('#6cc06a', '#7fd07a', '#58ad5c')):
    """막대사탕 같은 가로수."""
    rr = random.Random(seed)
    g = C(.06, .008, seed)
    g.add(C.cap((0, 0, -.1), (0, 0, h*.5), .12*h/1.4, .09*h/1.4), '#a9694a')
    g.bake(.034, glaze('wood', .5, .25, .1, bump=.25, bscale=9))
    f = C(.07, .012, seed)
    R = .46*h/1.4
    f.add(C.ell((0, 0, h*.74), (R, R, R*.96)), c[0])
    for k in range(13):
        a, b = k*2.4, math.asin(1-2*(k+.5)/13)
        f.add(C.ell((R*.72*math.cos(b)*math.cos(a), R*.72*math.cos(b)*math.sin(a), h*.74+R*.72*math.sin(b)), R*rr.uniform(.44, .54)), c[k % 3], .05)
    f.bake(.034, glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13))
    for o in list(bpy.context.scene.objects)[-2:]:
        put(o, x, y, z)


def bush(items, seed=1, fl=('#ff8fb4', '#ffb0c8')):
    """꽃 핀 둥근 덤불. items: (x, y, z, 크기, 꽃 여부)"""
    rr = random.Random(seed)
    g, f = C(.06, .012, seed), C(.02, 0, seed)
    for x, y, z, s, bloom in items:
        for k in range(8):
            a = 2*pi*k/7+rr.uniform(-.2, .2)
            d = 0 if k == 7 else .30*s
            p = (x+d*math.cos(a), y+d*.8*math.sin(a), z+(.40 if k == 7 else .24)*s)
            g.add(C.ell(p, (.27*s, .26*s, .25*s)), ('#5cae58', '#6fc067', '#4f9f52')[k % 3], .06)
        if bloom:
            for k in range(10):
                a, b = rr.uniform(-2.9, -.2), rr.uniform(.15, 1.3)
                p = (x+.56*s*math.cos(b)*math.cos(a), y+.50*s*math.cos(b)*math.sin(a), z+.24*s+.42*s*math.sin(b))
                f.add(C.ell(p, .095*s**.5), fl[k % 2])
                f.add(C.ell((p[0], p[1]-.06, p[2]+.05), .038), '#fff3c4', .005)
    g.bake(.034, glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13))
    if f.ops:
        f.bake(.024)


def palm(x, y, z, h=2.2, seed=1, lean=.22, s=1.0):
    """통통한 야자수. 잎은 도톰한 바나나처럼 휘었다."""
    rr = random.Random(seed)
    g = C(.05, .008, seed)
    n = max(5, int(h/.26))
    for i in range(n+1):                                         # 마디마다 볼록한 줄기
        t = i/n
        g.add(C.ell((lean*h*t*t, 0, h*t), ((.20-.07*t), (.20-.07*t), .17)), '#c98a55' if i % 2 else '#b97846', .05)
    top = (lean*h, 0, h)
    for k in range(3):
        a = -pi/2+(k-1)*.9
        g.add(C.ell((top[0]+.16*math.cos(a), .16*math.sin(a), h-.05), .115), '#8a4f35', .015)
    o = [g.bake(.030, glaze('wood', .5, .25, .1, bump=.25, bscale=9))]
    f = C(.05, .008, seed+2)
    m = 8
    for k in range(m):
        a = 2*pi*k/m+rr.uniform(-.12, .12)+.2
        L = .98*rr.uniform(.92, 1.08)
        c, q = math.cos(a), math.sin(a)
        P = [(top[0]+c*L*t, q*L*t, h+.10+.36*math.sin(t*pi*.62)-.74*t**2.3) for t in np.linspace(.04, 1, 7)]
        f.add(C.rope(P, [.09, .15, .175, .175, .15, .11, .06]), ('#4fb06a', '#66c477', '#45a262')[k % 3], .03)
        f.dab(C.rope([(u, v, w+.13) for u, v, w in P[1:]], .042), '#a5e39a', .02)
    f.add(C.ell((top[0], 0, h+.14), .17), '#66c477', .05)
    o.append(f.bake(.030, glaze('leaf2', .42, .4, .2, felt=.2, bump=.12, bscale=9)))
    for q in o:
        put(q, x, y, z, 0, s)


def car(x, y, z, s=1.0, rz=0.0, c='#dfe2f0'):
    """젤리처럼 둥근 세단. 앞은 -X."""
    g = C(.12, .005, 3)
    g.add(C.brick((0, 0, .42), (1.05, .54, .27), .26), c)
    g.add(C.brick((.12, 0, .84), (.60, .44, .30), .26), c, .14)
    gl = '#5c86b8'
    for q in (-1, 1):                                            # 옆 창 두 칸
        g.dab(C.brick((-.12, q*.47, .86), (.17, .10, .135), .08), gl, .014)
        g.dab(C.brick((.34, q*.47, .86), (.19, .10, .135), .08), gl, .014)
    g.dab(C.brick((-.47, 0, .88), (.13, .33, .15), .09), gl, .014)
    g.dab(C.brick((.71, 0, .88), (.13, .33, .15), .09), gl, .014)
    for q in (-1, 1):
        for u in (-.60, .62):
            g.add(C.ell((u, q*.49, .23), (.27, .15, .27)), '#4b4550', .015)
            g.add(C.ell((u, q*.61, .23), (.13, .06, .13)), '#fff6e6', .008)
        g.add(C.ell((-1.02, q*.33, .50), (.09, .145, .135)), '#ffe88a', .012)
        g.add(C.ell((1.04, q*.35, .48), (.06, .12, .10)), '#ff6a5a', .012)
        g.add(C.ell((-.42, q*.58, .72), (.08, .10, .07)), c, .03)
        g.dab(C.ell((-1.00, q*.42, .31), (.13, .13, .055)), '#ff9f92', .03)
    g.add(C.cap((-1.03, -.36, .23), (-1.03, .36, .23), .085), '#b7bcd0', .02)
    g.add(C.cap((1.03, -.36, .23), (1.03, .36, .23), .085), '#b7bcd0', .02)
    g.dab(C.rope([(-1.12, -.13, .50), (-1.12, -.06, .44), (-1.12, .06, .44), (-1.12, .13, .50)], .036), '#5a5262', .010)
    put(g.bake(.026, glaze('car', .16, 1.0, .06, bump=.02)), x, y, z, rz, s)


def paving(x, y, bw, bh, off=.5, gap=.055, turn=0.0):
    """벽돌처럼 어긋나게 놓은 돌. (볼록한 정도 0~1, 돌마다 다른 값 0~1)"""
    if turn:
        x, y = x*math.cos(turn)+y*math.sin(turn), -x*math.sin(turn)+y*math.cos(turn)
    j = np.floor(y/bh)
    u = x/bw+off*(j % 2)
    i = np.floor(u)
    a = np.minimum(u-i, 1-(u-i))*bw
    b = np.minimum(y/bh-j, 1-(y/bh-j))*bh
    r = .15
    e = np.maximum(r-a, 0)**2+np.maximum(r-b, 0)**2
    d = r-np.sqrt(e)
    d = np.where((a > r) & (b > r), np.minimum(a, b), d)
    t = np.clip((d-gap)/.09, 0, 1)
    v = np.mod(np.sin(i*12.99+j*78.2)*43758.5, 1.0)
    return t*(2-t), v


# ------------------------------------------------------------------ 복도식 아파트
def street():
    """뒤는 잔디, 가운데는 벽돌길, 앞은 찻길과 건널목."""
    Y1, Y2, Y3 = -1.05, -2.35, -4.42
    g1, g2, g3 = lin('#8fd06a'), lin('#6dbb5c'), lin('#b4e07f')

    def edge(x, y):
        return y+.05*waves2(x, y, 1.6, 2)

    def z(x, y):
        e = np.clip((-inside(x, y, .30))/.55, 0, 1)
        dome = 1-(1-e)**2.4
        lawn = .20+.035*waves2(x, y, 1.1, 2)+.012*np.maximum(0, waves2(x, y, 9, 1)*waves2(y, x, 8, 4))
        t, v = paving(x, y, .82, .435)
        brick = .11+.055*t+.012*v
        roadz = .02+.010*waves2(x, y, 2.0, 3)
        q = np.where(edge(x, y) > Y1, lawn, np.where((y > Y2) | (y < Y3), brick, roadz))
        for k in (Y2, Y3):                                       # 볼록한 연석
            q = np.maximum(q, .20*np.sqrt(np.clip(1-((y-k)/.15)**2, 0, 1)))
        return q*dome

    def col(x, y, _):
        k = blend(np.broadcast_to(g1, (*x.shape, 3)), g2, .5+.6*waves2(x, y, 1.1, 1))
        k = blend(k, g3, .9*waves2(x, y, 1.9, 5)-.15)
        t, v = paving(x, y, .82, .435)
        b = blend(np.broadcast_to(lin('#e39a80'), (*x.shape, 3)), lin('#f3b79b'), v)
        b = blend(np.broadcast_to(lin('#c9846f'), (*x.shape, 3)), b, t*1.6)
        r = blend(np.broadcast_to(lin('#85829a'), (*x.shape, 3)), lin('#7a778f'), .5+.5*waves2(x, y, 1.4, 6))
        ym = (Y2+Y3)/2
        u = np.mod(x+.25, 1.18)-.59                              # 도톰한 점선
        dash = np.hypot(np.maximum(np.abs(u)-.24, 0), y-ym)
        r = blend(r, lin('#ffe9a8'), np.where(np.abs(x-2.12) < .95, 0, (.075-dash)/.02))
        c = np.mod(y-Y3-.13, .372)-.186                          # 건널목
        bar = np.hypot(np.maximum(np.abs(x-2.12)-.42, 0), np.maximum(np.abs(c)-.035, 0))
        r = blend(r, lin('#fffaf0'), np.where((y < Y2-.12) & (y > Y3+.12), (.078-bar)/.02, 0))
        k = np.where((edge(x, y) > Y1)[..., None], k, np.where(((y > Y2) | (y < Y3))[..., None], b, r))
        for q in (Y2, Y3):
            k = blend(k, lin('#fff1dc'), (.15-np.abs(y-q))/.02)
        return k
    field(z, col, glaze('street', .55, .22, .14, felt=.25, bump=.28, bscale=15), .036, .20)
    return lambda x, y: float(z(np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])


def apartment():
    zf = street()
    cx, cy, z = -.30, 1.45, .12
    w, d, n, fh = 2.45, 1.10, 5, 1.42                            # 층은 줄이고 하나하나를 크게
    H = n*fh+.50
    wall, trim = '#ffe8c4', '#fff8ec'
    W0 = belly(cx+.35, cy, z, H, .085, .10, -.05)
    g = C(.03, .012, 5)
    g.add(C.brick((cx, cy, z+H/2), (w, d, H/2), .52), wall)
    f0 = cy-d
    cell = 2*w/6
    kinds = 'wYwGwY'
    rr = random.Random(4)
    for f in range(n):
        z0 = z+.20+f*fh
        g.add(C.brick((cx, f0-.10, z0-.04), (w+.05, .24, .10), .095), trim, .04)                 # 복도 바닥
        for i, q in enumerate(kinds):
            x = cx-w+cell*(i+.5)
            if q == 'w':
                g.add(C.brick((x, f0-.02, z0+.80), (.335, .085, .33), .15), trim, .015)
                g.dab(C.brick((x, f0-.08, z0+.80), (.25, .10, .24), .11), '#ffe08a' if rr.random() < .45 else '#79c08e', .012)
                g.dab(C.brick((x, f0-.08, z0+.80), (.022, .10, .25), .006), trim, .010)
            else:
                c = '#ffb52e' if q == 'Y' else '#23a085'
                g.add(C.brick((x, f0-.03, z0+.64), (.30, .10, .52), .17), c, .015)
                g.dab(C.brick((x, f0-.11, z0+.90), (.15, .09, .11), .08), '#fff3c4', .012)
                g.add(C.ell((x+.18, f0-.15, z0+.62), .052), '#fffaf0', .005)
            if f:                                                # 집집마다 베개처럼 도톰한 난간
                g.add(C.brick((x, f0-.25, z0+.17), (cell*.505, .125, .20), .12), ('#aea6d2', '#c2bbe0')[(i+f) % 2], .02)
                g.add(C.ell((x-cell/2, f0-.25, z0+.40), .105), trim, .02)
        if f:
            g.add(C.ell((cx+w, f0-.25, z0+.40), .105), trim, .02)
    g.add(C.brick((cx, cy, z+H-.18), (w+.07, d+.07, .20), .17), '#d9606a', .02)                  # 빨간 띠
    g.add(C.brick((cx, cy, z+H+.12), (w+.06, d+.06, .22), .20), trim, .03)
    g.cut(C.brick((cx, cy, z+H+.40), (w-.16, d-.16, .24), .14), None, .06)
    g.dab(C.brick((cx, cy, z+H+.24), (w-.14, d-.14, .12), .10), '#d9cfe0', .02)
    # 계단실: 파란 유리 속 지그재그 계단
    sx, sw = cx+w+.55, .74
    g.add(C.brick((sx, cy-.05, z+H/2+.10), (sw, d+.12, H/2+.10), .46), wall, .06)
    yf = cy-.05-d-.12
    g.dab(C.brick((sx, yf, z+H/2-.10), (.50, .09, H/2-.62), .085), '#6fb9ea', .012)
    for q in (-1, 1):
        g.add(C.cap((sx+q*.56, yf-.02, z+.62), (sx+q*.56, yf-.02, z+H-.62), .105), trim, .03)
    P = []
    for f in range(n*1+1):
        P.append((sx+(-.42 if f % 2 else .42), yf-.15, z+.72+f*(H-1.42)/n))
    g.add(C.rope(P, .150), trim, .02)
    for a, b, c in P:
        g.add(C.ell((a, b-.02, c), (.20, .15, .15)), trim, .03)
    for f in range(n):
        g.dab(C.ell((sx+(-.20 if f % 2 else .20)*-1, yf-.05, z+.95+f*(H-1.42)/n), (.12, .14, .12)), '#ffe9a0', .012)
    for f in range(n):                                           # 옆면 창
        for u in (-.42, .42):
            g.add(C.brick((sx+sw+.0, cy-.05+u*d, z+.80+f*fh), (.07, .24, .29), .13), trim, .015)
            g.dab(C.brick((sx+sw+.06, cy-.05+u*d, z+.80+f*fh), (.10, .165, .215), .10), '#7fb4dc', .012)
    top = z+H+.22
    g.add(C.brick((sx-.18, cy-.30, top+.50), (.72, .66, .62), .36), wall, .06)                   # 옥탑
    g.add(C.ell((sx-.18, cy-.30, top+1.08), (.92, .84, .24)), '#e2707a', .03)
    g.add(C.brick((sx-.18, cy-.98, top+.58), (.28, .06, .24), .11), trim, .015)
    g.dab(C.brick((sx-.18, cy-1.03, top+.58), (.20, .09, .165), .08), '#ffe08a', .012)
    g.bake(.034, glaze('toy', .34, .5, .18, bump=.07), warp=W0)

    r = C(.03, .006, 6)                                          # 옥상 물탱크, 안테나, 굴뚝
    for x in (cx-1.55, cx-.72):
        for a, b in ((-.2, -.2), (.2, -.2), (-.2, .2), (.2, .2)):
            r.add(C.cap((x+a, cy+b, top-.12), (x+a, cy+b, top+.22), .065), '#c7c2d2')
        r.add(C.spun((x, cy, top+.16), [(0, .32), (.08, .37), (.66, .37), (.80, .28), (.90, .12), (.96, .10)]), '#4f9fe0', .03)
        for v in (.26, .52):
            r.add(C.hoop((x, cy, top+.16+v), .372, .036), '#86c6f4', .012)
    for q in (-1, 1):                                            # 토끼 귀 안테나
        P = [(sx-.15, cy-.30, top+1.15), (sx-.15+q*.20, cy-.30, top+1.62), (sx-.15+q*.50, cy-.32, top+2.05)]
        r.add(C.rope(P, [.10, .075, .065]), '#c7c2d2', .03)
        r.add(C.ell((sx-.15+q*.54, cy-.32, top+2.12), .135), '#ffd25c', .01)
    r.add(C.rope([(cx+.35, cy+.1, top-.1), (cx+.35, cy+.1, top+.42), (cx+.62, cy+.1, top+.46), (cx+.64, cy+.1, top+.30)], .10), '#c7c2d2', .03)
    r.bake(.030, glaze('toy', .34, .5, .18, bump=.07), warp=W0)

    k = C(.03, .006, 7)                                          # 빨래와 화분
    for f, i, c in ((4, 3.25, 0), (3, 1.15, 1), (2, 4.15, 0)):
        z0 = z+.20+f*fh
        for u in range(3 if c else 2):
            x = cx-w+cell*i+u*.44
            k.add(C.brick((x, f0-.40, z0+.16), (.185, .085, .29), .08), ('#ffffff', '#ffa9c4', '#a8d8f5')[(u+c) % 3], .015)
            k.add(C.ell((x, f0-.30, z0+.42), (.19, .17, .09)), ('#ffffff', '#ffa9c4', '#a8d8f5')[(u+c) % 3], .03)
    for f, i in ((4, 1.0), (3, 5.0), (2, 2.0), (1, 4.0), (1, 1.0)):
        z0 = z+.20+f*fh
        x = cx-w+cell*i
        k.add(C.spun((x, f0-.26, z0+.42), [(0, .14), (.20, .19)]), '#e88a63', .01)
        for a, b, c in ((-.10, 0, .24), (.10, 0, .24), (0, -.05, .33)):
            k.add(C.ell((x+a, f0-.26+b, z0+.45+c), .165), '#5fb863', .03)
    k.bake(.028, glaze('toy', .34, .5, .18, bump=.07), warp=W0)

    e = C(.04, .010, 8)                                          # 벽돌 현관
    ex, ey = cx+1.45, f0-.72
    e.add(C.brick((ex, ey+.25, z+.62), (.90, .74, .62), .34), '#d9786a')
    e.add(C.brick((ex, ey+.22, z+1.22), (1.04, .88, .20), .19), '#fff1dc', .03)
    e.add(C.ell((ex, ey+.22, z+1.36), (.88, .74, .22)), '#fff1dc', .06)
    e.add(C.brick((ex, ey-.47, z+.56), (.56, .07, .48), .18), '#fffaf0', .02)
    for q in (-1, 1):
        e.dab(C.brick((ex+q*.24, ey-.55, z+.56), (.195, .10, .39), .12), '#ffd766', .014)
        e.add(C.ell((ex+q*.07, ey-.56, z+.52), .040), '#d9786a', .005)
        e.add(C.ell((ex+q*.80, ey-.55, z+.92), .11), '#ffe9a0', .01)
    e.add(C.brick((ex, ey-.72, z+.06), (.82, .34, .12), .11), '#fff1dc', .03)
    e.bake(.030, glaze('toy', .34, .5, .18, bump=.07))
    by = -1.30
    roundtree(-3.55, -.75, zf(-3.55, -.75), 1.9, 3)
    roundtree(-1.10, -1.15, .14, 1.55, 5)
    roundtree(3.45, -1.10, .14, 1.75, 6)
    bush([(-2.75, by, .10, .95, 0), (-2.05, by-.05, .10, 1.0, 1), (-.22, by-.05, .10, .95, 1), (2.60, by+.1, .10, .85, 0), (4.05, .25, .16, 1.1, 0), (4.10, 1.35, .16, 1.0, 1), (-3.95, .95, .16, 1.1, 1)], 5)
    car(-2.35, -3.30, .05, 1.28, .52)
    bush([(3.45, -3.55, .02, .95, 1), (4.0, -3.75, .02, .85, 1)], 8, ('#ffffff', '#ffd1a8'))


# ------------------------------------------------------------------ 신도시
def fountain(x, y, z, s=1.0):
    """3단 분수. 물은 젤리처럼 도톰하다."""
    g = C(.05, .008, 2)
    st, sh = '#fff1dc', '#f0dcc0'
    g.add(C.spun((0, 0, 0), [(0, 1.12), (.16, 1.14), (.34, 1.05)]), sh)
    g.add(C.hoop((0, 0, .40), 1.04, .16), st)
    for k in range(14):
        t = 2*pi*k/14
        g.add(C.ell((1.13*math.cos(t), 1.13*math.sin(t), .18), (.13, .13, .13)), st, .04)
    g.add(C.spun((0, 0, .2), [(0, .30), (.40, .18), (.66, .17), (.74, .50), (.86, .60)]), st)
    g.add(C.hoop((0, 0, 1.08), .58, .085), st, .03)
    g.add(C.spun((0, 0, 1.0), [(0, .16), (.42, .12), (.50, .26), (.58, .32)]), st)
    g.add(C.hoop((0, 0, 1.60), .30, .065), st, .03)
    w = C(.07, .010, 3)
    aq, lt = '#5fd0ea', '#d8f8ff'
    w.add(C.ell((0, 0, .36), (.98, .98, .13)), aq)
    w.add(C.ell((0, 0, 1.08), (.54, .54, .10)), aq)
    w.add(C.ell((0, 0, 1.60), (.27, .27, .08)), aq)
    w.add(C.cap((0, 0, 1.6), (0, 0, 2.02), .12, .085), lt, .06)
    w.add(C.ell((0, 0, 2.08), (.19, .19, .22)), lt, .06)
    for k in range(6):
        t = 2*pi*k/6-pi/2
        w.add(C.ell((.27*math.cos(t), .27*math.sin(t), 1.70), (.11, .11, .13)), lt, .06)
    for k in range(7):
        t = 2*pi*k/7-pi/2
        c, q = math.cos(t), math.sin(t)
        w.add(C.rope([(.50*c, .50*q, 1.14), (.68*c, .68*q, 1.10), (.76*c, .76*q, .80), (.78*c, .78*q, .42)], [.09, .13, .12, .17]), '#aeeaf7', .08)
        w.add(C.ell((.80*c, .80*q, .47), (.17, .17, .08)), lt, .06)
    for o in (g.bake(.032, glaze('toy', .34, .5, .18, bump=.07)), w.bake(.030, glaze('pool', .06, 1.0, .1, bump=.04, bscale=4, dirt=.2))):
        put(o, x, y, z, 0, s)


def plaza(pools):
    """하늘빛 조약돌 광장과 연못."""
    def pd(x, y):
        d = np.full(x.shape, 9.0)
        for a, b, rx, ry in pools:
            q = np.hypot((x-a)/rx, (y-b)/ry)
            d = np.minimum(d, (q-1)*min(rx, ry))
        return d

    def z(x, y):
        e = np.clip((-inside(x, y, .30))/.55, 0, 1)
        t, v = paving(x, y, 1.18, .74, .5, .05)
        p = .10+.075*t+.012*v
        d = pd(x, y)
        p = np.where(d < 0, .02+.012*waves2(x, y, 5, 2), p)
        p = np.maximum(p, .25*np.sqrt(np.clip(1-(d/.17)**2, 0, 1)))
        return p*(1-(1-e)**2.4)

    def col(x, y, _):
        t, v = paving(x, y, 1.18, .74, .5, .05)
        k = blend(np.broadcast_to(lin('#c9dfea'), (*x.shape, 3)), lin('#e3eef0'), v)
        k = blend(k, lin('#f3dcc8'), np.where(v > .78, .9, 0))
        k = blend(k, lin('#d9d3ec'), np.where(v < .16, .9, 0))
        k = blend(np.broadcast_to(lin('#a9c3d0'), (*x.shape, 3)), k, t*1.8)
        d = pd(x, y)
        w = blend(np.broadcast_to(lin('#3fc0e2'), (*x.shape, 3)), lin('#8fe6f2'), .5+.9*waves2(x, y, 3.2, 1))
        k = np.where((d < 0)[..., None], w, k)
        return blend(k, lin('#fff6e6'), (.165-np.abs(d))/.02)
    field(z, col, glaze('plaza', .30, .6, .14, bump=.08, bscale=9), .036, .20)
    return lambda x, y: float(z(np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])


def sail(cx, cy, z, H=8.3):
    """바람을 안은 돛 모양 탑: 왼쪽은 누비이불처럼 부푼 흰 돛, 오른쪽은 파란 유리."""
    R0, L0 = 1.30, 2.0

    def left(t):
        t = np.clip(t, 0, 1)
        return R0+.02-(R0+L0)*(1-.08*(1-t)**2)*np.clip(1-t**1.75, 0, 1)**.72

    def right(t):
        t = np.clip(t, 0, 1)
        return R0+.12*np.sin(t*pi)-.06*t

    def thick(t):
        return 1.15*(1-.66*np.clip(t, 0, 1)**1.5)

    def f(p):
        q = p-np.array((cx, cy, z), np.float32)
        t = q[..., 2]/H
        a, b = left(t), right(t)
        m, r = (a+b)/2, np.maximum((b-a)/2, .10)
        th = thick(t)
        e = ((np.abs((q[..., 0]-m)/r)**2.5+np.abs(q[..., 1]/th)**2.5)**(1/2.5)-1)*np.minimum(r, th)*.80
        v = np.maximum(-q[..., 2], q[..., 2]-H*.99)*.9
        k = .10
        return np.sqrt(np.maximum(e+k, 0)**2+np.maximum(v+k, 0)**2)+np.minimum(np.maximum(e, v)+k, 0)-k

    def mid(p):
        t = (p[..., 2]-z)/H
        return p[..., 0]-cx-(left(t)*.52+right(t)*.48)
    white, shade, glass, pane = '#fff8ee', '#ffe9d2', '#74bfec', '#ffe08a'
    lo, hi = (cx-L0-.3, cy-1.3, z), (cx+R0+.3, cy+1.3, z+H)
    g = C(.04, .008, 3)
    g._add(lambda p: np.maximum(f(p), mid(p)), lo, hi, '#ffcf80', 0)
    g._add(lambda p: np.maximum(f(p), -mid(p)), lo, hi, glass, 0)

    def skin(x, t, out=.0):
        """앞쪽 겉면의 점. x는 왼쪽 0 ~ 오른쪽 1"""
        a, b, th = float(left(t)), float(right(t)), float(thick(t))
        u = -1+2*x
        return (cx+(a+b)/2+(b-a)/2*u, cy-th*(max(0, 1-abs(u)**2.5))**(1/2.5)-out, z+H*t)
    n = 11
    for j in range(n):                                           # 부푼 흰 돛 누빔. 사이사이로 불빛이 샌다
        t = (j+.62)/(n+1.25)
        r = .275-.09*t
        P = [skin(x, t, -.05) for x in (.0, .012, .04, .10, .19, .30, .40, .47)]
        g.add(C.rope(P, [r*.8, r*.92, r, r, r, r, r, r*.9]), white if j % 2 else shade, .05)
    for j in range(11):                                          # 유리 쪽 불 켜진 둥근 창
        t = (j+.75)/13.2
        wd = float(right(t)-left(t))
        for i, x in enumerate((.61, .74, .87)):
            p = skin(x, t)
            g.dab(C.brick(p, (.052*wd, .32, .165), min(.09, .045*wd)), pane if (i*2+j*3) % 5 < 2 else '#b5e4f8', .014)
    bow = [skin(.51, t, .10) for t in np.linspace(.0, .97, 18)]                                    # 앞으로 휜 흰 뼈대
    g.add(C.rope(bow, [.25-.07*i/17 for i in range(18)]), white, .02)
    mast = [(cx+float(right(t))+.02, cy-.30*float(thick(t)), z+H*t) for t in np.linspace(0, 1, 12)]
    g.add(C.rope(mast, [.25-.05*i/11 for i in range(12)]), white, .03)
    for t0, t1 in ((.10, .27), (.32, .47), (.51, .64)):          # 사선 버팀대
        a, b, m = skin(.54, t1, .10), skin(.95, t0, .10), skin(.76, (t0+t1)/2, .12)
        g.add(C.rope([a, m, b], .115), white, .03)
    tp = mast[-1]
    g.add(C.rope([tp, (tp[0]+.02, cy-.08, z+H+.8), (tp[0]+.03, cy-.05, z+H+1.7)], [.21, .15, .10]), white, .08)
    g.add(C.ell((tp[0]+.03, cy-.05, z+H+1.85), .20), '#ffcf4d', .01)
    g.add(C.spun((cx-.4, cy, z-.02), [(0, 2.05), (.16, 2.0), (.26, 1.85)]), '#fff1dc', .06)
    # 동글납작한 헬기장
    hx, hy, hz = cx-1.35, cy-.75, z+H*.74
    g.add(C.rope([(cx-.55, cy-.35, hz-1.15), (hx+.15, hy+.1, hz-.62), (hx, hy, hz-.24)], [.22, .24, .32]), white, .10)
    g.add(C.spun((hx, hy, hz-.08), [(0, .70), (.12, 1.00), (.28, 1.00)]), white, .05)
    g.dab(C.ell((hx, hy, hz+.22), (.84, .84, .14)), '#46ab8d', .02)
    g.dab(C.hoop((hx, hy, hz+.20), .68, .055), '#ffe08a', .012)
    for q in (-1, 1):
        g.dab(C.cap((hx+q*.23, hy-.30, hz+.20), (hx+q*.23, hy+.30, hz+.20), .085), '#fffaf0', .012)
    g.dab(C.cap((hx-.23, hy, hz+.20), (hx+.23, hy, hz+.20), .080), '#fffaf0', .012)
    g.bake(.036, glaze('toy', .34, .5, .18, bump=.07))


def steps(cx, cy, z, H, s=1.0, seed=1):
    """층층이 물러나는 유리탑. 크레파스 묶음처럼 둥근 기둥마다 옥상 정원이 있다."""
    rr = random.Random(seed)
    g, l = C(.06, .010, seed), C(.05, .014, seed)
    gold, white = '#ffcf62', '#fff8ee'
    parts = ((.05, .10, 1.0, .66, '#8fcff0'), (-.62, -.10, .72, .54, '#a9dff3'), (.60, -.12, .55, .54, '#a9dff3'), (-.06, -.62, .40, .56, '#8fcff0'))
    for i, (a, b, t, r, c) in enumerate(parts):
        x, y, h, r = cx+a*s, cy+b*s, H*t, r*s
        g.add(C.spun((x, y, z), [(0, r*1.03), (h*.5, r*1.0), (h-.30, r*.95), (h-.08, r*.80), (h, r*.60)]), c, .05)
        m = max(2, int(round(h/.70)))
        for j in range(m):
            zz = z+(j+.42)*(h-.30)/m
            for u in range(8):                                   # 둥근 창
                an = -pi+.15+u*(pi+.5)/7
                q = (x+r*math.cos(an), y+r*math.sin(an), zz)
                g.dab(C.brick(q, (.12*s, .16, .155), .08, (0, 0, an+pi/2)), '#ffe9a0' if rr.random() < .5 else '#e6f8ff', .014)
            g.add(C.hoop((x, y, z+(j+.95)*(h-.30)/m), r*.965, .072), gold if j % 2 else white, .03)
        if i:
            for k in range(7):                                   # 옥상 정원
                q = 2*pi*k/6
                d = 0 if k == 6 else r*.52
                l.add(C.ell((x+d*math.cos(q), y+d*math.sin(q), z+h+(.22 if k == 6 else .06)), (.29*s, .28*s, .24*s)), ('#66c477', '#4fb06a', '#7fd287')[k % 3])
    x, y = cx+.05*s, cy+.10*s
    g.add(C.ell((x, y, z+H+.06), (.50*s, .50*s, .32*s)), gold, .04)
    g.add(C.cap((x, y, z+H+.2), (x, y, z+H+.92), .10, .07), white, .05)
    g.add(C.ell((x, y, z+H+1.0), .15), '#ff8a6b', .01)
    W0 = belly(cx, cy, z, H, .05, .05, -.05)
    g.bake(.034, glaze('toy', .34, .5, .18, bump=.07), warp=W0)
    l.bake(.034, glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13), warp=W0)


def newtown():
    zf = plaza(((-3.75, -1.25, 1.10, 1.30), (3.15, -3.05, 1.42, 1.10)))
    z = .16
    steps(1.85, 3.05, z, 7.0, 1.08, 3)
    steps(3.55, 2.35, z, 4.9, .92, 5)
    sail(-1.20, 1.15, z, 7.9)
    g = C(.05, .012, 4)                                          # 불 켜진 조약돌 모양 유리집
    for x, y, a, b, c in ((1.35, -.15, 1.05, .74, .50), (3.05, .45, .92, .66, .66)):
        g.add(C.ell((x, y, z+c*.8), (a*1.02, b*1.06, c*1.55)), '#ffdf94')
        for i in range(13):
            an = 2*pi*i/13+.1
            p = (x+a*math.cos(an), y+b*1.02*math.sin(an))
            g.add(C.cap((*p, z), (p[0]-.05*math.cos(an), p[1]-.05*math.sin(an), z+2*c), .085), '#fff8ee', .04)
        g.add(C.hoop((x, y, z+.10), a*1.03, .12, squash=b/a*1.03), '#fff1dc', .04)
        g.add(C.ell((x, y, z+2*c+.05), (a+.24, b+.26, .27)), '#fff8ee', .03)
        g.add(C.ell((x, y+.05, z+2*c+.24), (a*.62, b*.60, .22)), '#7cc8ec', .015)
        g.add(C.ell((x-a*.30, y+.12, z+2*c+.40), (.16, .12, .05)), '#c9eefa', .02)
    g.bake(.034, glaze('toy', .34, .5, .18, bump=.07))
    fountain(.10, -3.10, zf(.10, -3.0)-.02, .98)
    palm(-3.10, -2.35, .10, 2.7, 3, -.16, 1.15)
    palm(-2.20, -1.75, .10, 1.8, 4, .14, 1.05)
    palm(3.55, -2.55, .06, 2.3, 5, .14, 1.10)
    palm(1.95, -1.35, .10, 1.7, 6, .10, .95)
    palm(3.95, -.55, .10, 1.8, 7, .08, 1.0)
    palm(4.05, 1.25, .10, 1.5, 9, .06, .85)
    bush([(-3.35, -2.75, .06, .75, 1), (-2.70, -2.75, .06, .62, 1), (3.75, -3.05, .02, .62, 1), (1.45, -1.55, .10, .60, 0), (4.05, -.95, .08, .62, 1), (-1.45, -2.75, .08, .60, 1), (1.62, -3.55, .08, .55, 1)], 6, ('#ff5f6d', '#ff8fa3'))
    pebbles([(-3.75, -3.05, .10, .30, '#e8dccb'), (-3.05, -3.20, .08, .24, '#cdbfae'), (3.30, -3.35, .06, .26, '#e8dccb')], 3)


def lot():
    """새끼줄을 두른 빈 땅."""
    zf = yard([(0, -5.2), (.1, -3.9), (0, -2.9)], .62, bare=(0, .15, 3.75, 3.05))
    g = C(.04, .010, 3)
    P = [(-3.45, -2.55), (3.45, -2.55), (3.45, 2.95), (-3.45, 2.95)]
    for x, y in P:
        g.add(C.cap((x, y, 0), (x, y, .98), .19, .16), '#b8743f')
        g.add(C.ell((x, y, 1.04), .20), '#e8a45e', .02)
    for a, b, u in ((0, 3, 1), (3, 2, 1), (2, 1, 1), (0, 1, .36), (1, 0, .36)):
        A, B = P[a], P[b]
        n = [(A[0]+(B[0]-A[0])*t*u, A[1]+(B[1]-A[1])*t*u, .80-.22*math.sin(pi*t)) for t in np.linspace(0, 1, 11)]
        g.add(C.rope(n, .075), '#f3d9a4', .03)
        if u < 1:
            x, y, _ = n[-1]
            g.add(C.cap((x, y, 0), (x, y, .82), .14, .12), '#b8743f')
            g.add(C.ell((x, y, .88), .15), '#e8a45e', .02)
    g.bake(.034, glaze('wood', .5, .25, .1, bump=.25, bscale=9))
    oldpine(-3.95, 3.35, zf(-3.95, 3.35)-.03, 2.5, 6, -1)
    lantern(4.0, 3.35, zf(4.0, 3.35)-.03, .95)
    slabs([(0, -4.45, zf(0, -4.45)+.03), (.10, -3.75, zf(.10, -3.75)+.03), (-.02, -3.05, zf(-.02, -3.05)+.03)], r=.44)
    pebbles([(-2.3, 1.7, .16, .30, '#c9b8a2'), (-1.85, 1.48, .13, .20, '#a99a8c'), (2.1, .2, .15, .24, '#bcab98')], 3)
    bush([(-3.3, -3.55, zf(-3.3, -3.55)-.03, .72, 1), (-2.65, -3.75, zf(-2.65, -3.75)-.03, .60, 1), (3.2, -3.75, zf(3.2, -3.75)-.03, .72, 1), (3.85, -3.5, zf(3.85, -3.5)-.03, .60, 1)], 5, ('#ffffff', '#ffc7a0'))
    daisies([(x, y, zf(x, y)) for x, y in ((-4.1, .4), (4.15, .8), (-1.5, 3.95), (1.6, 4.0), (1.6, -4.3), (-1.5, -4.4))], 4)


def foundation():
    """집을 새로 지을 때 잠깐 보이는 터파기 마당."""
    zf = yard(None, tone=('#c9a274', '#b88f62', '#d9b688'), bare=(0, .1, 3.85, 3.35))
    g = C(.03, .010, 3)
    P = [(-3.3, -2.6), (3.3, -2.6), (3.3, 2.9), (-3.3, 2.9)]
    for x, y in P:
        g.add(C.brick((x, y, .18), (.34, .34, .12), .10), '#cbbfae')
        g.add(C.cap((x, y, .1), (x, y, .95), .17, .15), '#b8743f')
        g.add(C.ell((x, y, 1.0), .18), '#ffc52e', .02)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        A, B = P[a], P[b]
        g.add(C.rope([(A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t, .80-.14*math.sin(pi*t)) for t in np.linspace(0, 1, 11)], .065), '#fff3dc', .02)
    for q in (-1.7, 0, 1.7):                                     # 먹줄
        g.add(C.cap((q, -2.4, .17), (q, 2.7, .17), .045), '#fff3dc', .01)
        g.add(C.cap((-3.1, q+.1, .17), (3.1, q+.1, .17), .045), '#fff3dc', .01)
    rr = random.Random(3)
    for j in range(3):                                           # 벽돌과 목재 더미
        for i in range(3-j):
            g.add(C.brick((-2.0+.52*i+.26*j, 1.6, .35+.27*j), (.25, .17, .13), .06), ('#d9785a', '#c9654a')[(i+j) % 2], .01)
    for i in range(4):
        g.add(C.cap((1.2, 1.2+.24*(i % 3), .32+.22*(i//3)), (2.9, 1.3+.24*(i % 3), .32+.22*(i//3)), .13), ('#d9a86a', '#c98f50')[i % 2], .01)
    g.bake(.034, WOOD_())
    slabs([(0, -4.45, zf(0, -4.45)+.03), (.10, -3.75, zf(.10, -3.75)+.03), (-.02, -3.05, zf(-.02, -3.05)+.03)], r=.46)


def WOOD_():
    return glaze('wood', .5, .25, .1, bump=.25, bscale=9)


def build(t, north=False):
    n = {o.name for o in bpy.data.objects}
    (lot, hanok, apartment, newtown, foundation)[t]()
    if north and t > 1:                                          # 윗줄은 이름표를 가리지 않게 키를 낮춘다
        for o in bpy.data.objects:
            if o.name in n or o.type != 'MESH' or o['ground']:
                continue
            v = np.empty(len(o.data.vertices)*3, np.float32)
            o.data.vertices.foreach_get('co', v)
            v = v.reshape(-1, 3)
            if v[:, 2].max()*o.scale[2] > 3.2:
                o.data.transform(Matrix.Diagonal((.86, .86, .70, 1)))
