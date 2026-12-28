"""여러 도시가 함께 쓰는 부품."""
from parts import *
from toys import SKIN
from cities.chungnam import slabs_, STEP, WAY
from parts import rounded3
from cities.samcheok import strata, CLIFF, GREY

MAPLE = ('#e2553a', '#f07a3c', '#c93f36', '#f59a48')
AZ2 = ('#f0569a', '#ff7fb6', '#e0408a')


def meta(pts, seed=1, cols=('#4f9a4c', '#68b356', '#3f8546')):
    """원뿔처럼 솟은 메타세쿼이아. pts: (x, y, z, 키)"""
    t, f = C(.05, .012, seed), C(.09, .026, seed+1)
    rr = random.Random(seed)
    for x, y, z, h in pts:
        t.add(C.cap((x, y, z), (x, y, z+h*.55), .10*h/3, .06*h/3), '#9a5f42')
        for j in range(7):
            u = j/6
            r = h*(.215-.165*u)
            n = 6 if j < 5 else 3
            for i in range(n):
                a = 2*pi*i/n+j*.7+rr.uniform(-.15, .15)
                f.add(C.ell((x+r*.62*math.cos(a), y+r*.62*math.sin(a), z+h*(.24+.70*u)), (r*.62, r*.62, h*.092)), cols[(i+j) % 3], .06)
        f.add(C.ell((x, y, z+h*1.0), (.10*h/3, .10*h/3, .22*h/3)), cols[1], .05)
    t.bake(.045, WOOD())
    f.bake(.044, LEAF())


def bike(x, y, z, s=1.0, rz=0.0, c='#e8604c', rider=None):
    def f():
        g = C(.02, .003, 2)
        for u in (-.42, .42):
            g.add(C.hoop((u, 0, .30), .27, .045, (pi/2, 0, 0)), '#4b5563')
            g.add(C.ell((u, 0, .30), (.07, .07, .07)), '#ffd04a', .01)
        for a, b in (((-.42, .30), (-.10, .30)), ((-.10, .30), (-.20, .66)), ((-.42, .30), (-.20, .62)), ((-.18, .58), (.30, .62)), ((-.10, .30), (.30, .62)), ((.42, .30), (.28, .78))):
            g.add(C.cap((a[0], 0, a[1]), (b[0], 0, b[1]), .045), c, .01)
        g.add(C.cap((.28, -.17, .82), (.28, .17, .82), .045), '#4b5563', .01)
        g.add(C.ell((-.20, 0, .70), (.15, .10, .06)), '#4b5563', .01)
        g.bake(.022, TOY())
        if rider is not None:
            person(-.12, 0, .55, .95, rider, pi/2)
    wrap(f, x, y, z, rz, s)


def fire(x, y, z, s=1.0):
    g = C(.03, .008, 3)
    for i in range(5):
        a = 2*pi*i/5
        g.add(C.cap((x+.34*s*math.cos(a), y+.30*s*math.sin(a), z+.04), (x-.10*s*math.cos(a), y-.10*s*math.sin(a), z+.22*s), .075*s), '#8d5a34')
    for i in range(9):
        a = 2*pi*i/9
        g.add(C.ell((x+.50*s*math.cos(a), y+.44*s*math.sin(a), z+.05), (.13*s, .12*s, .10*s)), '#a99c8e', .02)
    g.bake(.026, STONE())
    f = C(.05, .008, 4)
    for i, (u, v, h, r) in enumerate(((0, 0, .80, .20), (-.14, .03, .52, .14), (.15, -.02, .56, .14), (.02, -.12, .42, .12))):
        f.add(C.rope([(x+u*s, y+v*s, z+.14*s), (x+(u+.06)*s, y+v*s, z+(.14+h*.5)*s), (x+u*s, y+v*s, z+(.14+h)*s)], [r*s, r*.8*s, .02]), ('#ff8a2c', '#ffb53d', '#ffd25c', '#ff6a2c')[i])
    f.bake(.024, glaze('lampglow', .2, .8, .1, bump=0, glow=1.6, dirt=0))


def statue(fn, x, y, z, s=1.0, rz=0.0, w=.9, h=.35, c='#d6c8b4'):
    """받침돌 위의 상."""
    g = C(.04, .012, 5)
    g.add(C.brick((x, y, z+h*.5), (w, w*.85, h*.5), .10), c)
    g.add(C.brick((x, y, z+.05), (w*1.15, w, .10), .08), '#b9aa97', .03)
    g.bake(.034, STONE())
    wrap(fn, x, y, z+h, rz, s)


def lanterns(P, cols=('#ff6f8f', '#ffc247', '#6fc8a0', '#7fb0f0'), r=.17):
    """줄에 매단 연등. P: 줄이 지나는 점들"""
    g, l = C(.02, .003, 2), C(.02, .003, 3)
    T = rounded3(P, 8)
    g.add(C.rope(T, .025), '#7a5a42')
    for i, p in enumerate(T[2::3]):
        q = (p[0], p[1], p[2]-.20)
        l.add(C.ell(q, (r, r, r*.92)), cols[i % len(cols)])
        g.add(C.ell((q[0], q[1], q[2]-r*.95), (.07, .07, .05)), '#fff3dc', .01)
    g.bake(.024, TOY())
    l.bake(.026, glaze('lampglow2', .3, .6, .1, bump=0, glow=.55, dirt=0))


def clouds(items, seed=1):
    """솜구름. (x, y, z, 크기)"""
    g = C(.12, .008, seed)
    for x, y, z, s in items:
        for u, v, r in ((-.62, 0, .34), (-.18, .10, .48), (.30, -.05, .42), (.70, .02, .28)):
            g.add(C.ell((x+u*s, y+v*s, z+.10*s*(r > .4)), (r*s*1.1, r*s*.8, r*s*.85)), '#ffffff')
    g.bake(.036, glaze('cream', .32, .6, .3, bump=.05))


def sunball(x, y, z, r=1.0, c=('#ff9a3c', '#ffc45c')):
    s = C(.03, .004, 2)
    s.add(C.ell((x, y, z), (r, r*.8, r)), c[0])
    s.dab(C.ell((x-r*.2, y-r*.5, z+r*.35), (r*.55, r*.6, r*.55)), c[1], .25)
    s.bake(.034, TOY())


def urns(pts, seed=1, c=('#a8603c', '#bb7548', '#935036')):
    """장독대의 옹기. 배가 부르고 납작한 뚜껑에 손잡이가 달렸다. (x, y, z, 크기)"""
    g = C(.02, .008, seed)
    for i, (x, y, z, s) in enumerate(pts):
        k = c[(i*2+i//3) % 3]
        lid = tuple(np.minimum(1, lin(k)*1.45))
        g.add(C.spun((x, y, z), [(0, .17*s), (.10*s, .25*s), (.32*s, .335*s), (.52*s, .30*s), (.62*s, .23*s)]), k)
        g.dab(C.hoop((x, y, z+.40*s), .325*s, .030*s), tuple(lin(k)*.70), .01)
        g.add(C.spun((x, y, z+.60*s), [(0, .285*s), (.045*s, .30*s), (.10*s, .20*s), (.15*s, .06*s)]), lid, .01)
        g.add(C.ell((x, y, z+.765*s), (.062*s, .062*s, .045*s)), tuple(lin(k)*.80), .01)
    g.bake(.030, glaze('onggi', .20, .95, .08, bump=.06))


def pupil(x, y, z, s=1.0, k=0, rz=0.0):
    """책상 앞에 앉아 글 읽는 아이."""
    def f():
        doll(0, .28, -.18, 1.15, ('#7fb0f0', '#ff9dbd', '#9fd08a', '#ffd04a')[k % 4], '#3a3540', '#e8504a', '#3a2a24', 0, 0, k+1)
        g = C(.02, .004, 3)
        g.add(C.brick((0, -.28, .30), (.42, .22, .045), .035), '#b8743f')
        for u in (-.34, .34):
            g.add(C.brick((u, -.28, .14), (.04, .17, .14), .03), '#8d5a34', .01)
        g.add(C.brick((0, -.28, .37), (.24, .16, .025), .02), '#fffaf2', .005)
        g.dab(C.brick((0, -.28, .40), (.012, .16, .03), .01), '#b9a892', .004)
        for v in (-.36, -.28, -.20):
            for u in (-.12, .12):
                g.dab(C.brick((u, v, .40), (.07, .012, .03), .008), '#5d5a66', .004)
        g.bake(.020, WOOD())
    wrap(f, x, y, z, rz, s)


def boatman(x, y, z, s=1.0, rz=0.0, k=0):
    """나무 나룻배와 사공."""
    def f():
        g = C(.04, .012, 2)
        a, lo, hi = C.ell((0, 0, .26), (1.30, .44, .36))
        g.add((lambda p: np.maximum(a(p), p[..., 2]-.30-.14*np.clip(p[..., 0]/1.2, -1, 1)**2), lo, hi), '#a8683f')
        g.cut(C.ell((0, 0, .44), (1.02, .32, .26)), None, .04)
        g.dab(C.ell((0, 0, .34), (1.04, .34, .18)), '#e0a862', .03)
        for u in (-.45, .15, .62):
            g.add(C.brick((u, 0, .33), (.08, .36, .04), .03), '#8d5a34', .015)
        g.add(C.cap((.30, -.50, .15), (.62, -.10, 1.45), .035), '#c98a55', .01)
        g.bake(.028, WOOD())
        person(.45, .05, .28, .95, k, .3)
    wrap(f, x, y, z, rz, s)


SILK = lambda: glaze('silk', .5, .3, .3, felt=.4, bump=.10, bscale=12)
FUR = lambda: glaze('fur', .55, .25, .2, felt=.45, bump=.22, bscale=16)
GOLDEN = lambda: glaze('golden', .2, .9, .1, bump=.05)


def butterflies(pts, s=.25, cols=('#ffd04a', '#ff8a5c', '#8fc4ff', '#ff9dc4')):
    """날아다니는 나비. (x, y, z)"""
    g = C(.015, .002, 6)
    for i, (x, y, z) in enumerate(pts):
        c = cols[i % len(cols)]
        g.add(C.cap((x, y-.12*s, z), (x, y+.55*s, z+.10*s), .13*s), '#6a4a3a')
        for q in (-1, 1):
            g.add(C.ell((x+q*.62*s, y+.10*s, z+.28*s), (.62*s, .48*s, .11*s), (0, -q*.55, q*.3)), c)
            g.add(C.ell((x+q*.45*s, y+.62*s, z+.20*s), (.42*s, .34*s, .10*s), (0, -q*.55, -q*.3)), '#fff3dc', .01)
    g.bake(.018, SILK())


def silvergrass(pts, seed=1, c=('#fff3dc', '#f7e3c0', '#fffaf0')):
    """바람에 한쪽으로 쏠린 솜털 이삭이 한 덩이로 뭉친 억새 포기. (x, y, z, 크기)"""
    rr = random.Random(seed)
    l, p = C(.03, .004, seed), C(.09, .016, seed+1)
    for i, (x, y, z, s) in enumerate(pts):
        for k in range(9):                                       # 부챗살처럼 벌어진 잎
            a = pi*(k+.5)/9+rr.uniform(-.1, .1)
            q, h = rr.uniform(.40, .58)*s, rr.uniform(.62, .90)*s
            d = -.10*s*math.sin(a)
            l.add(C.rope([(x, y, z-.05), (x+q*.42*math.cos(a), y+d*.5, z+h*.75), (x+q*math.cos(a), y+d, z+h*(.72+.25*math.sin(a)))], [.060*s, .050*s, .014]), ('#c9b25a', '#dcc676', '#b5a04c')[k % 3])
        for k in range(5):
            u = (-.27+.135*k)*s
            h = (1.62-3.2*(u/s-.03)**2+rr.uniform(-.10, .10))*s
            v, e = rr.uniform(-.05, .05)*s, rr.uniform(.26, .40)*s
            Q = [(x+u*.45, y+v, z+.50*s), (x+u*.85, y+v, z+h*.55), (x+u+e*.18, y+v, z+h*.76), (x+u+e*.52, y+v, z+h*.93), (x+u+e, y+v, z+h*(1.0-.10*(k == 4)))]
            p.add(C.rope(Q, [.050*s, .105*s, .115*s, .080*s, .014*s]), c[(i+k) % 3])
        p.dab(C.ell((x, y, z+.52*s), (.34*s, .3*s, .20*s)), '#dcc58e', .12)
    l.bake(.032, glaze('straw2', .7, .15, .2, felt=.3, bump=.25, bscale=16))
    p.bake(.028, glaze('plume', .8, .05, .3, felt=.6, bump=.35, bscale=22, dirt=.10))


def azalea(pts, seed=1, cols=AZ2):
    """꽃이 잎을 덮도록 핀 철쭉 무더기. (x, y, z, 크기)"""
    rr = random.Random(seed)
    b, f = C(.08, .03, seed), C(.03, .008, seed+1)
    for i, (x, y, z, s) in enumerate(pts):
        c = cols[i % len(cols)]
        c = c if isinstance(c, (tuple, list)) else cols
        b.add(C.ell((x, y, z+.22*s), (.60*s, .52*s, .40*s)), ('#3f8a3a', '#4f9f42')[i % 2])
        for j in range(30):
            a, q = j*2.4, math.sqrt((j+.5)/30)
            u, v = .56*s*q*math.cos(a), .48*s*q*math.sin(a)
            f.add(C.ell((x+u, y+v, z+.24*s+.40*s*math.sqrt(max(.03, 1-q*q))), (.115*s, .11*s, .095*s)), c[rr.randrange(len(c))])
    b.bake(.040, LEAF())
    f.bake(.026, SILK())


def steam(x, y, z, s=1.0, n=3, seed=1):
    """물결치며 오르는 김 가닥."""
    g = C(.03, .003, seed)
    for i in range(n):
        u = (i-(n-1)/2)*.30*s
        h = (1.05 if i % 2 else .82)*s
        q = 1 if i % 2 else -1
        T = [(x+u+q*.11*s*math.sin(t*5.6), y+.05*s*i, z+h*t) for t in LIN(0, 1, 9)]
        g.add(C.rope(T, [.05*s, .078*s, .088*s, .088*s, .082*s, .074*s, .062*s, .046*s, .022*s]), '#ffffff')
    g.bake(.024, glaze('cream', .32, .6, .3, bump=.05))


def royal(x, y, z, s=1.0, coat='#d8372f', rz=0.0):
    """곤룡포를 입고 익선관을 쓴 임금님 인형."""
    def f():
        g = C(.05, .004, 2)
        g.add(C.spun((0, 0, 0), [(0, .32), (.14, .34), (.34, .27), (.54, .17)]), coat)
        for q in (-1, 1):
            g.add(C.cap((q*.19, 0, .44), (q*.33, -.12, .24), .095, .085), coat, .05)
            g.add(C.ell((q*.34, -.15, .20), .065), SKIN, .02)
            g.dab(C.ell((q*.27, -.05, .42), (.10, .10, .09)), '#ffd04a', .01)
        g.dab(C.ell((0, -.30, .30), (.135, .10, .135)), '#ffd04a', .01)
        g.dab(C.hoop((0, 0, .52), .165, .05), '#fffaf2', .02)
        g.add(C.ell((0, -.01, .80), (.29, .26, .265)), SKIN, .02)
        for q in (-1, 1):
            g.dab(C.ell((q*.165, -.215, .745), (.06, .08, .042)), '#ff9b8f', .02)
            g.add(C.ell((q*.285, .02, .79), (.045, .06, .075)), SKIN, .02)
        g.add(C.ell((0, .10, .90), (.285, .20, .20)), '#2f2a30', .01)
        g.add(C.ell((0, .06, 1.03), (.255, .225, .105)), '#2f2a36', .02)         # 익선관
        g.add(C.ell((0, .15, 1.15), (.175, .14, .13)), '#38323f', .04)
        for q in (-1, 1):
            g.add(C.ell((q*.12, .25, 1.24), (.06, .035, .13), (.25, q*.30, 0)), '#4b4356', .02)
        g.add(C.rope([(-.10, -.262, .655), (0, -.275, .64), (.10, -.262, .655)], .013), '#c8604c', .003)
        g.bake(.022, SILK())
        bead([(-.10, -.258, .80), (.10, -.258, .80)], (.030, .022, .036))
    wrap(f, x, y, z, rz, s)


def muddy(x, y, z, s=1.0, coat='#ff6f8f', hat='#ffd04a', wave=2, seed=1, rz=0.0):
    """진흙이 군데군데 묻은 알록달록한 인형."""
    def f():
        doll(0, 0, 0, 1.0, coat, hat, '#7fd8cc', '#5a4636', 0, wave, seed)
        g = C(.03, .006, seed+3)
        rr = random.Random(seed)
        for u, v, h, r in ((-.13, -.20, .30, .085), (.12, -.22, .20, .075), (.02, -.24, .42, .06), (-.05, -.27, .12, .08), (.19, -.10, .38, .07), (-.10, -.20, .88, .075), (.13, -.17, .93, .06), (.17, -.185, .60, .045)):
            g.add(C.ell((u+rr.uniform(-.02, .02), v, h), (r, r*.45, r*.85)), '#9c7f66')
        for q in (-1, 1):
            g.add(C.ell((q*.36, -.08, .64 if wave == 2 else .30), (.085, .08, .085)), '#9c7f66', .02)
        g.bake(.022, glaze('mud', .16, .9, .1, bump=.10, bscale=5))
    wrap(f, x, y, z, rz, s)


def scallop(x, y, z, s=1.0, c=('#ffb3a0', '#ffd0c0')):
    """부채처럼 펼친 큰 조개."""
    g = C(.03, .008, 4)
    for i in range(9):
        a = -1.15+2.30*i/8
        g.add(C.rope([(x+.10*s*math.sin(a), y, z+.18*s), (x+.62*s*math.sin(a), y-.10*s, z+.18*s+.68*s*math.cos(a)), (x+1.02*s*math.sin(a), y+.04*s, z+.18*s+1.12*s*math.cos(a))], [.07*s, .14*s, .185*s]), c[i % 2], .02)
    for q in (-1, 1):
        g.add(C.ell((x+q*.20*s, y, z+.12*s), (.20*s, .11*s, .12*s)), c[0], .04)
    g.bake(.030, TOY())


def spread(n, ok, seed=1, box=(-4.3, 4.3, -3.7, 4.2), tries=12):
    """ok(x, y)인 자리에만 n개를 서로 떨어뜨려 놓는다."""
    rr = random.Random(seed)
    P = []
    for _ in range(n):
        C_ = []
        for _ in range(400):
            x, y = rr.uniform(box[0], box[1]), rr.uniform(box[2], box[3])
            if ok(x, y):
                C_.append((x, y))
                if len(C_) == tries:
                    break
        if not C_:
            break
        P.append(max(C_, key=lambda q: min([99]+[(q[0]-u)**2+(q[1]-v)**2 for u, v in P])))
    return P
