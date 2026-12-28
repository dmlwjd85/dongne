"""열 도시의 네 귀퉁이: 0 출발, 9 무인도, 17 축제, 26 여행. 이름은 도시_번호."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY
from cities.pyeongtaek import _crane, boxes_
from cities.suncheon import _hills
from cities.more import SILK, GOLDEN, muddy, scallop, statue


def rounded3_(P, n=8):
    from parts import rounded3
    return rounded3(P, n)


def goal(x, y, z, h=2.6):
    """출발을 알리는 바둑판 깃발."""
    g = C(.02, .004, 2)
    g.add(C.cap((x, y, z), (x, y, z+h), .08, .065), '#fff3dc')
    g.add(C.ell((x, y, z+h+.08), .13), '#ffc52e', .01)
    for i in range(5):
        for j in range(4):
            g.add(C.brick((x+.20+.24*i, y-.03+.06*math.sin(i*1.3), z+h-.18-.22*j-.03*i), (.13, .055, .12), .04), ('#fffdf6', '#3a3a46')[(i+j) % 2], .02)
    g.bake(.026, TOY())


def bunting(x0, x1, y, z, h=2.6, sag=.35):
    g = C(.02, .004, 3)
    for x in (x0, x1):
        g.add(C.cap((x, y, z), (x, y, z+h), .10, .08), '#b8743f')
        g.add(C.ell((x, y, z+h+.08), .14), '#ffc52e', .01)
    n = 11
    P = [(x0+(x1-x0)*t, y, z+h-sag*math.sin(pi*t)) for t in LIN(0, 1, n)]
    g.add(C.rope(P, .035), '#fff3dc', .01)
    for i, (x, yy, zz) in enumerate(P[1:-1]):
        c = ('#e8503a', '#ffc13a', '#3fae96', '#4f94d0', '#ff9dbd')[i % 5]
        for k in range(3):
            g.add(C.ell((x, yy, zz-.12-.14*k), (.19-.055*k, .05, .10)), c, .03)
    g.bake(.026, TOY())


def cityhall(parts_, zf, z=.15, glass='#8fc4e0', wall='#f0e2cc', flag=True, roof=None):
    for i, (x, y, w, d, h, fl, co) in enumerate(parts_):
        block(x, y, z, w, d, h, wall, '#fffaf0', fl, co, '#ffe09a', '#a5a0b0', seed=i+3, door=False, lit=.45)
        if roof:
            tiled_roof(x, y, z+h+.15, w+.55, d+.5, 1.0, w*.7, .3, roof, lin(roof)**1.18*.86, '#f4ead8')


def porch(x, y, z, w=1.1, c='#fff6e6'):
    g = C(.03, .008, 4)
    g.add(C.brick((x, y, z+1.05), (w, .55, .16), .14), c)
    for q in (-1, 1):
        g.add(C.cap((x+q*(w-.2), y-.35, z), (x+q*(w-.2), y-.35, z+1.0), .12), c, .02)
    g.dab(C.brick((x, y+.5, z+.5), (w*.7, .2, .4), .1), '#ffe09a', .02)
    g.bake(.032, TOY())


def train(P, c='#fbfaf6', band='#3f6fc4', s=1.0, z=.35, nose=True, rail=True):
    """둥근 코의 고속열차. P는 꼬리에서 머리까지 (x, y)."""
    P = [np.array(p, float) for p in P]
    L = float(np.linalg.norm(P[-1]-P[0]))
    d = (P[-1]-P[0])/L
    n = np.array((-d[1], d[0]))
    at_ = lambda u, v=0: P[0]+d*u+n*v
    if rail:
        t = C(.02, .010, 3)
        a = math.atan2(d[1], d[0])
        for u in np.arange(-.3, L+1.0, .5):
            e = at_(u)
            t.add(C.brick((e[0], e[1], .2), (.13, .85*s, .09), .06, (0, 0, a)), '#8d5f3c')
        for v in (-.45*s, .45*s):
            A, B_ = at_(-.4, v), at_(L+1.0, v)
            t.add(C.cap((*A, .34), (*B_, .34), .075), '#8a96a0', .01)
        t.bake(.034, WOOD())
    g = C(.05, .005, 4)
    r = .72*s
    A, B_ = at_(0), at_(L-1.3*s if nose else L)
    g.add(C.cap((*A, z+r), (*B_, z+r), r), c)
    if nose:
        g.add(C.rope([(*B_, z+r), (*at_(L-.5*s), z+r*.88), (*at_(L+.2*s), z+r*.66)], [r, r*.80, r*.42]), c, .10)
        e = at_(L-.42*s)
        g.dab(C.ell((e[0], e[1], z+r*1.55), (r*.75, r*.75, r*.42)), '#3f4a63', .03)
        for v in (-.30*s, .30*s):
            q = at_(L+.12*s, v)
            g.add(C.ell((q[0], q[1], z+r*.78), .10*s), '#fff0a8', .01)
    m = int((L-1.6*s)/(.62*s))
    for i in range(m):
        for v in (-1, 1):
            e = at_(.35*s+.62*s*i, v*r)
            g.dab(C.brick((e[0], e[1], z+r*1.22), (.21*s, .21*s, .16*s), .07, (0, 0, math.atan2(d[1], d[0]))), '#5c86a8', .014)
    g.dab(C.cap((*at_(-1), z+r*.55), (*at_(L+.4), z+r*.55), .0001), band, .01)
    for v in (-1, 1):
        g.dab(C.cap((*at_(-.8, v*r*1.0), z+r*.62), (*at_(L-.3*s, v*r*.95), z+r*.62), .16*s), band, .014)
        g.dab(C.cap((*at_(-.8, v*r*.72), z+r*1.72), (*at_(L-1.2*s, v*r*.72), z+r*1.72), .075*s), band, .014)
    g.bake(.030, glaze('car', .16, 1.0, .06, bump=.02))


def platform(y=2.4, roof=('#4f9fb0', '#fff3dc'), clock=True, z=.15):
    """줄무늬 지붕을 인 승강장."""
    g = C(.03, .008, 3)
    g.add(C.brick((0, y, z+.25), (4.0, .75, .27), .14), '#e3d5bf')
    for x in (-3.2, 0, 3.2):
        g.add(C.cap((x, y+.1, z+.4), (x, y+.1, z+2.6), .13), '#54636c', .02)
    for i in range(16):
        x = -3.9+.52*i
        g.add(C.rope([(x, y-1.1, z+2.55), (x, y+.1, z+2.95), (x, y+1.2, z+2.6)], .29), roof[i % 2], .02)
    if clock:
        g.add(C.disc((-2.4, y-.45, z+1.75), .46, .12, .06), '#54636c', .01)
        g.dab(C.disc((-2.4, y-.7, z+1.75), .37, .3), '#fffdf6', .01)
        g.dab(C.cap((-2.4, y-.58, z+1.75), (-2.4, y-.58, z+1.98), .035), '#3a3a46', .008)
        g.dab(C.cap((-2.4, y-.58, z+1.75), (-2.24, y-.58, z+1.70), .035), '#3a3a46', .008)
    g.bake(.034, TOY())


def luggage(x, y, z, s=1.0):
    g = C(.03, .005, 3)
    for u, c, w, h in ((0, '#e8604c', .34, .42), (.62, '#4f94d0', .26, .32)):
        g.add(C.brick((x+u*s, y, z+h*s), (w*s, .2*s, h*s), .12*s), c)
        g.add(C.hoop((x+u*s, y, z+2*h*s+.02), .12*s, .04*s, (pi/2, 0, 0)), '#6a4a3a', .01)
        for k in (-.4, .4):
            g.dab(C.brick((x+u*s+k*w*s, y, z+h*s), (.04*s, .3*s, h*s), .02), '#fff3dc', .01)
    g.bake(.026, TOY())


def flowerbeds(zf, pts=((-3.2, -3.5), (3.0, -3.6)), seed=3):
    for i, (x, y) in enumerate(pts):
        rocks([(x-.4, y+.1, .05, .42), (x+.5, y+.05, .05, .36)], seed+i)
        flowers([(x-.1, y-.2, zf(x, y)), (x+.35, y-.3, zf(x, y)), (x+.1, y+.25, zf(x, y))], AZ if i % 2 else ('#ffd04a', '#fff3dc', '#ff8a6b'), seed+i, .17)


def isle(seed=3, r=(2.5, 1.9), c=('#bda99c', '#a69490', '#cfbcab'), y=.9, sea='sea'):
    """거품 두른 작은 섬."""
    zf = ground(water=lambda a, b: -oval(0, y, *r)(a, b), sea=sea, top=.95, round_=.9)
    rr = random.Random(seed)
    rocks([(r[0]*1.02*math.cos(a), y+r[1]*1.02*math.sin(a), -.05, rr.uniform(.52, .78)) for a in LIN(0, 2*pi, 16, endpoint=False)], seed, c)
    crests([(-3.4, -1.9, .5), (-1.0, -2.6, .5), (2.0, -2.4, .5), (3.7, -1.2, .45), (-3.7, 3.2, .45), (3.6, 3.4, .45)])
    return zf


def startyard(way=.8):
    zf = ground(way=WAY(-1.2, way))
    goal(-2.9, -1.9, zf(-2.9, -1.9))
    slabs([(x*1.1+q*.42, y, zf(x, y)+.03) for x, y in STEP for q in (-1, 1)], r=.36)
    flowerbeds(zf)
    return zf


# ------------------------------------------------------------------ 당진
def dangjin_0():
    """당진시청과 해나루 볏단."""
    from sigs import SIG
    zf = startyard()
    cityhall(((-2.35, 2.3, 1.5, 1.05, 2.4, 3, 4), (2.35, 2.3, 1.5, 1.05, 2.4, 3, 4)), zf, wall='#f3e8d6')
    g = C(.05, .008, 3)                                          # 해가 떠오르는 모양을 얹은 가운데 유리 로비
    g.add(C.brick((0, 2.2, 1.85), (1.15, 1.25, 1.80), .40), '#5f9fc4')
    for i in range(4):
        g.add(C.cap((-.75+.5*i, .92, .3), (-.75+.5*i, .92, 3.2), .05), '#d5eefa', .01)
    for q in (.6, 1.5, 2.4):
        g.add(C.cap((-1.05, .93, q+.3), (1.05, .93, q+.3), .045), '#d5eefa', .01)
    g.add(C.brick((0, 2.2, 3.70), (1.32, 1.40, .15), .13), '#fffaf0', .03)
    g.add(C.ell((0, 1.5, 3.85), (.85, .34, .85)), '#ff8a3a', .02)
    for k in range(7):
        t = pi*(k+.5)/7
        g.add(C.cap((1.08*math.cos(t), 1.5, 3.88+1.08*math.sin(t)), (1.40*math.cos(t), 1.5, 3.88+1.40*math.sin(t)), .12, .07), '#ffc13a', .02)
    g.bake(.034, TOY())
    porch(0, .55, .15, 1.0)
    for x, y, q in ((-3.7, -.1, 1), (3.7, -.3, -1)):              # 해나루 볏단
        r = C(.03, .010, 5)
        for i in range(22):
            t = i*2.399
            u = .50*math.sqrt(i/22)
            C_, S_ = math.cos(t), math.sin(t)
            r.add(C.rope([(x+u*1.05*C_, y+u*.95*S_, .10), (x+u*.55*C_, y+u*.5*S_, 1.05), (x+u*1.05*C_, y+u*.95*S_, 2.0), (x+u*1.75*C_, y+u*1.6*S_, 2.25-.25*u), (x+(u*2.2+.06)*C_, y+(u*2.0+.06)*S_, 1.85-.35*u)], [.10, .07, .07, .10, .13]), ('#e8b43c', '#f4c858', '#d99c2c')[i % 3], .02)
        r.add(C.hoop((x, y, 1.05), .33, .10), '#e8503a', .01)
        r.bake(.030, LEAF())
    grove([(-4.1, 3.9, .1, 1.4), (4.1, 3.9, .1, 1.4)], GREEN, 3)
    person(1.5, -2.0, zf(1.5, -2), 1.35, 1)


def _light(c, bands, extra=True):
    zf = isle()
    lighthouse(-.3, 1.2, .85, 5.2, .82, *c, bands)
    tree(-1.6, 1.7, .9, 1.9, GREEN, 3)
    tree(1.5, 1.6, .9, 2.0, GREEN, 5)
    if extra:
        flock([(2.0, .6, 4.4), (2.9, .3, 4.0), (3.2, .9, 4.8)], 1.3)


def dangjin_9():
    _light(('#fffaf2', '#e0503a'), False)
    g = C(.03, .008, 3)
    g.add(C.brick((1.25, .5, 1.35), (.72, .5, .5), .14), '#fff6e6')
    g.dab(C.brick((1.25, 0, 1.3), (.2, .12, .3), .1), '#8d5533', .012)
    g.bake(.032, TOY())
    gable(1.25, .5, 1.85, .72, .5, .5, '#d9604a', over=.14)


def dangjin_17():
    """기지시줄다리기의 암줄과 수줄."""
    zf = ground()
    bunting(-3.4, 3.4, 2.9, .15, 3.4)
    g = C(.03, .012, 3)
    cs = ('#e0a850', '#f0c274', '#c98f3a')
    for cx, q in ((-1.75, 1), (1.75, -1)):
        n = 30
        for k in range(n):
            a = 2*pi*k/n
            x, y = cx+1.55*math.cos(a), .9+1.15*math.sin(a)
            g.add(C.cap((x-.20*math.cos(a+.7), y-.20*math.sin(a+.7), .42), (x+.20*math.cos(a+.7), y+.20*math.sin(a+.7), .80), .27), cs[k % 3])
    for u, c in ((-.5, '#d9604a'), (0, '#4b5568'), (.5, '#ffc13a')):       # 가운데를 잇는 비녀목과 끈
        g.add(C.rope([(u*.4, .6, .8), (u, -.7, .45), (u*1.9, -2.0, .32)], [.20, .20, .24]), c, .02)
    g.add(C.cap((-.9, .9, .95), (.9, .9, .95), .24), '#8d5f3c', .02)
    g.bake(.034, LEAF())
    grove(on(zf, [(-3.8, 1.9, 1.5), (3.9, 1.5, 1.5)]), GREEN, 3)
    for i, (x, y) in enumerate(((-3.3, -1.0), (-2.4, -1.6), (2.5, -1.5), (3.4, -.9))):
        person(x, y, zf(x, y), 1.4, i)
    flowerbeds(zf)


def dangjin_26():
    ground(water=ALL, foam=0)
    g = C(.03, .006, 3)
    A, B_ = np.array((-4.7, 2.0, 2.0)), np.array((4.7, 2.0, 2.0))
    f = lambda t: A+(B_-A)*t+np.array((0, 0, .3*math.sin(pi*t)))
    for v in (-.4, 0, .4):
        g.add(C.rope([tuple(f(t)+np.array((0, v, 0))) for t in LIN(0, 1, 13)], .22), '#f0e6d4', .08)
    for t in (.28, .72):
        p = f(t)
        for v in (-.62, .62):
            g.add(C.cap((p[0], p[1]+v, -.2), (p[0], p[1]+v*.7, 6.0), .22, .14), '#fffaf2', .03)
        for h in (3.6, 5.5):
            g.add(C.cap((p[0], p[1]-.5, h), (p[0], p[1]+.5, h), .12), '#fffaf2', .02)
        for k in range(1, 6):
            for u in (-1, 1):
                for v in (-.5, .5):
                    g.add(C.cap((p[0], p[1]+v, 5.8-.42*(5-k)), tuple(f(t+u*.042*k)+np.array((0, v, .1))), .035), '#ffd985', .008)
    g.bake(.034, TOY())
    _ferry(.2, -1.3, 1.7)
    crests([(-3.4, -.6, .5), (3.4, -.8, .5), (-2.4, -3.4, .5), (2.4, -3.6, .5), (0, 3.9, .45)])
    flock([(-2.6, .2, 3.6), (-1.8, -.1, 3.2)], 1.3)


def _ferry(x, y, s=1.4):
    def fn():
        g = C(.05, .005, 3)
        g.add(C.brick((0, 0, .28), (1.15, .5, .28), .24), '#fffaf2')
        g.dab(C.brick((0, 0, .10), (1.3, .7, .12), .05), '#d9503f', .015)
        g.add(C.brick((.05, 0, .72), (.80, .36, .22), .12), '#fff3dc', .02)
        g.dab(C.brick((.05, 0, .74), (.70, .5, .10), .06), '#5c9ec8', .012)
        g.add(C.brick((.1, 0, 1.05), (.45, .28, .16), .10), '#fff3dc', .02)
        g.add(C.brick((.05, 0, .96), (.90, .44, .05), .04), '#ffc13a', .01)
        g.add(C.cap((.3, 0, 1.15), (.34, 0, 1.55), .13, .12), '#e8503a', .01)
        g.bake(.026, TOY())
    wrap(fn, x, y, -.02, .08, s)


# ------------------------------------------------------------------ 충남, 평택, 순천: 청사와 역
def chungnam_0():
    zf = startyard()
    cityhall(((-1.75, 1.9, 1.15, 1.1, 5.2, 5, 3), (1.75, 1.9, 1.15, 1.1, 5.2, 5, 3), (0, 2.3, 1.0, .8, 2.4, 2, 3)), zf, wall='#f3e6d0')
    porch(0, .5, .15, 1.3)
    tree(-3.8, .9, zf(-3.8, .9), 2.8, GREEN, 2)
    tree(3.8, .7, zf(3.8, .7), 2.8, GREEN, 4)
    person(1.7, -1.7, zf(1.7, -1.7), 1.35, 1)


def chungnam_9():
    _light(('#3f5f9c', '#fff3e0'), True, False)


def chungnam_17():
    """보령머드축제 미끄럼틀."""
    zf = ground(water=oval(.1, -1.5, 3.0, 1.35), sea='mud', foam=0, waves=.6, tone='spring')
    bunting(-3.7, 3.7, 2.7, .15, 2.5)
    g = C(.06, .012, 3)
    for q in (-1, 1):
        g.add(C.rope([(q*1.15, 2.7, 3.5), (q*1.15, 2.1, 3.2), (q*1.15, .4, 1.7), (q*1.15, -.7, .5), (q*1.15, -1.3, .3)], .30), '#ffc13a')
        for y, h in ((2.6, 3.2), (1.2, 2.3)):
            g.add(C.cap((q*1.15, y, .1), (q*1.15, y, h), .20), '#e8604c', .03)
    for u in (-.75, -.25, .25, .75):
        g.add(C.rope([(u, 2.7, 3.2), (u, 2.1, 2.9), (u, .4, 1.4), (u, -.7, .25), (u, -1.4, .08)], .33), '#b98a62', .08)
    g.bake(.038, TOY())
    m = C(.10, .02, 4)
    rr = random.Random(3)
    for i in range(16):
        a = i*2.4
        m.add(C.ell((.1+2.5*math.cos(a)*rr.uniform(.4, 1), -1.5+1.0*math.sin(a)*rr.uniform(.4, 1), .03), (rr.uniform(.25, .5), rr.uniform(.18, .3), .10)), ('#a98a70', '#c9a47c')[i % 2])
    m.bake(.038, WET())
    for i, (x, y, h) in enumerate(((-1.6, -1.6, 0), (.2, -2.0, 0), (1.8, -1.4, 0), (0, 1.6, 2.45))):
        person(x, y, h, 1.3, i)
    grove(on(zf, [(-3.9, 1.6, 1.4), (3.9, 1.6, 1.4)]), GREEN, 3)
    flowerbeds(zf, ((-3.4, -3.8), (3.2, -3.9)))


def _station(c=('#4f9fb0', '#fff3dc'), band='#3f6fc4'):
    zf = ground(bare=lambda x, y: np.abs(y-.1)-1.3, bare_col=('#a08a74', '#bba48a'))
    platform(2.5, c)
    train([(-4.3, .1), (4.0, .1)], band=band, s=1.25)
    luggage(2.4, -2.6, zf(2.4, -2.6), 1.35)
    person(-2.6, -2.2, zf(-2.6, -2.2), 1.4, 0)
    person(-1.5, -2.8, zf(-1.5, -2.8), 1.4, 1)
    lamp([(.6, -2.2, zf(.6, -2.2))], 1.8)
    flowerbeds(zf, ((-3.4, -3.8), (3.6, -3.9)))


def chungnam_26():
    _station()


def pyeongtaek_0():
    zf = startyard()
    cityhall(((-2.2, 1.9, 1.2, 1.1, 3.5, 3, 3), (2.2, 1.9, 1.2, 1.1, 3.5, 3, 3), (0, 1.8, 1.05, 1.15, 5.3, 5, 3)), zf, wall='#f0e4d2')
    porch(0, .35, .15, 1.2)
    tree(-3.9, .5, zf(-3.9, .5), 2.6, GREEN, 2)
    tree(3.9, .5, zf(3.9, .5), 2.6, GREEN, 4)
    person(1.7, -1.7, zf(1.7, -1.7), 1.35, 3)


def pyeongtaek_9():
    _light(('#fffaf2', '#e0503a'), True)


def _dancer(x, y, z, s=1.0, k=0, drum='jang', rz=0.0, ribbon=True):
    """상모를 돌리는 농악대."""
    def fn():
        doll(0, 0, 0, 1.0, '#fffaf2', ('#3a4a7a', '#3a4a7a', '#8d3a30')[k % 3], '#e8503a', '#3a2a24', 0, 2, k+1)
        g = C(.02, .004, 3)
        g.add(C.rope([(-.24, -.10, .56), (0, -.24, .38), (.24, -.12, .20)], .055), '#4f7fd0')
        g.add(C.rope([(.24, -.10, .56), (0, -.26, .38), (-.24, -.12, .20)], .055), '#ffc13a', .01)
        if drum == 'jang':
            for q in (-1, 1):
                g.add(C.cap((q*.02, -.34, .34), (q*.20, -.34, .34), .07, .15), '#c9402f', .03)
                g.add(C.ell((q*.27, -.34, .34), (.075, .20, .20)), '#d9503a', .03)
                g.add(C.ell((q*.33, -.34, .34), (.035, .165, .165)), '#fff3dc', .008)
                g.add(C.hoop((q*.30, -.34, .34), .185, .022, (0, pi/2, 0)), '#ffc52e', .008)
        else:
            g.add(C.cap((.0, -.38, .36), (.0, -.28, .36), .25), '#ffc52e' if drum == 'gong' else '#d9603f')
            g.dab(C.cap((.0, -.60, .36), (.0, -.40, .36), .19), '#fff3dc' if drum != 'gong' else '#ffe08a', .01)
        if ribbon:
            R = [(.62*math.cos(a)*(.4+.6*t), .1+.5*math.sin(a)*(.4+.6*t), 1.12+.5*math.sin(pi*t*.9)) for t, a in ((t, .4+t*4.9) for t in LIN(0, 1, 22))]
            g.add(C.rope(R, .045), '#fffdf6', .01)
        g.bake(.020, TOY())
    wrap(fn, x, y, z, rz, s)


def pyeongtaek_17():
    zf = ground(bare=oval(0, -.2, 3.7, 2.4))
    bunting(-3.6, 3.6, 3.2, .15, 3.0)
    _dancer(0, .1, zf(0, .1), 3.4, 0, 'jang')
    _dancer(-2.6, -.6, zf(-2.6, -.6), 2.0, 1, 'gong')
    _dancer(2.6, -.6, zf(2.6, -.6), 2.0, 2, 'drum')
    grove(on(zf, [(-3.9, 2.2, 1.6), (3.9, 2.2, 1.6)]), GREEN, 3)
    flowerbeds(zf)


def pyeongtaek_26():
    _station(('#e8705a', '#fff3dc'), '#e8503a')


def suncheon_0():
    zf = startyard()
    cityhall(((-2.0, 2.0, 1.3, 1.1, 3.4, 3, 3), (2.0, 2.0, 1.3, 1.1, 3.4, 3, 3), (0, 1.8, 1.1, 1.15, 4.0, 3, 3)), zf, wall='#f3e8d6')
    porch(0, .35, .15, 1.2)
    tree(-3.9, .4, zf(-3.9, .4), 2.6, GREEN, 2)
    tree(3.9, .4, zf(3.9, .4), 2.6, GREEN, 4)
    person(1.7, -1.7, zf(1.7, -1.7), 1.35, 1)


def suncheon_9():
    s = C(.02, .004, 2)
    s.add(C.ell((-2.4, 4.2, 1.6), (1.2, .6, 1.2)), '#ff8a3a')
    s.dab(C.ell((-2.4, 3.6, 1.7), (.85, .5, .8)), '#ffb04a', .2)
    s.bake(.036, TOY())
    zf = isle(sea='gold')
    oldpine(.3, 1.2, .85, 4.8, 2)
    tree(-1.4, 1.5, .85, 2.0, GREEN, 3)
    reeds([(-3.6, -1.9, 0), (-3.0, -2.6, 0), (2.8, -2.7, 0), (3.6, -2.0, 0), (3.2, -3.3, 0)], 3, 1.2)
    flock([(2.4, .4, 3.8), (3.2, .1, 3.4)], 1.3)


def suncheon_17():
    zf = ground(water=oval(0, -.9, 3.6, 1.7), sea='pond', foam=0, waves=.4)
    bunting(-3.6, 3.6, 3.2, .15, 3.0)
    g = C(.07, .008, 3)                                          # 커다란 흑두루미
    g.add(C.ell((0, .3, 2.0), (.85, 1.05, .72)), '#4b505c')
    g.add(C.rope([(0, -.5, 2.4), (.05, -.95, 3.0), (0, -.75, 3.6), (0, -.95, 3.95)], [.34, .24, .20, .30]), '#fffaf2')
    g.dab(C.ell((0, -.95, 4.18), (.22, .24, .12)), '#e0403a', .015)
    g.add(C.cap((0, -1.18, 3.92), (0, -1.75, 3.78), .10, .04), '#e8b04a', .02)
    for q in (-1, 1):
        g.add(C.cap((q*.28, .2, 1.4), (q*.32, .1, .1), .10, .08), '#5a5058', .02)
        g.add(C.rope([(q*.6, .3, 2.4), (q*1.7, .5, 3.1), (q*2.8, .6, 3.3)], [.42, .40, .22]), '#5a606e', .06)
        for i in range(7):
            u = .9+.32*i
            g.add(C.cap((q*u, .45, 2.65+.10*i), (q*(u+.28), .5, 1.75+.14*i), .15, .10), '#3f4450' if i % 2 else '#fffaf2', .02)
    for i in range(5):
        g.add(C.cap((-.3+.15*i, 1.1, 2.0), (-.44+.22*i, 1.75, 1.75), .15, .10), '#3f4450', .02)
    g.bake(.034, TOY())
    bead([(-.17, -1.16, 4.06), (.17, -1.16, 4.06)], .06)
    reeds([(-3.8, .6, .1), (-3.3, 1.3, .1), (3.8, .6, .1), (3.3, 1.3, .1), (-3.6, -2.7, .1), (-2.6, -3.0, .1), (3.6, -2.6, .1), (2.6, -3.0, .1), (0, -3.2, .1), (-1.2, -3.2, .1), (1.3, -3.2, .1)], 3, 1.25)


def suncheon_26():
    _station(('#3fae86', '#fff3dc'), '#3fae86')


# ------------------------------------------------------------------ 서산
def seosan_0():
    zf = startyard()
    block(0, 2.8, .15, 2.9, .95, 3.0, '#f0e4d2', '#fffaf0', 3, 6, '#ffe09a', '#a5a0b0', seed=3, door=False, lit=.45)
    hall(0, .1, .1, 1.20, .44, 1.0, 3, (.46, .42, .74, .80, .28), 4, steps=1, tile='#5d6470')
    tree(-3.8, 1.2, zf(-3.8, 1.2), 3.2, GREEN, 2)
    tree(3.8, 1.0, zf(3.8, 1), 3.2, GREEN, 4)
    person(1.8, -1.8, zf(1.8, -1.8), 1.35, 1)


def seosan_9():
    zf = isle()
    g = C(.10, .010, 3)                                          # 낮잠 자는 점박이물범
    g.add(C.rope([(-1.5, .3, 1.25), (-.6, .3, 1.35), (.5, .35, 1.3), (1.3, .45, 1.1)], [.55, .72, .60, .30]), '#dfe2ea')
    g.add(C.ell((-1.75, .15, 1.55), (.52, .50, .46)), '#eceef4', .10)
    g.add(C.ell((-2.12, .02, 1.42), (.24, .26, .20)), '#fffaf6', .05)
    for q in (-1, 1):
        g.add(C.ell((1.65, .5+q*.24, 1.0), (.34, .15, .10), (0, 0, q*.5)), '#cfd3de', .04)
    g.add(C.ell((-.7, -.35, .98), (.34, .22, .12), (0, 0, .5)), '#cfd3de', .04)
    rr = random.Random(3)
    for i in range(14):
        g.dab(C.ell((-1.2+.2*i, .0+.4*rr.random(), 1.95), (.11, .10, .35)), '#a5abbb', .02)
    g.dab(C.ell((-2.33, -.0, 1.46), (.07, .09, .06)), '#3a3a46', .008)
    g.dab(C.rope([(-2.05, -.22, 1.66), (-1.95, -.32, 1.62), (-1.85, -.34, 1.66)], .035), '#3a3a46', .008)
    g.bake(.030, TOY())
    tree(-.6, 1.9, .9, 2.6, GREEN, 3)
    tree(1.4, 1.8, .9, 2.4, GREEN, 5)
    boat(2.6, -2.3, -.02, 1.35, .2)


def seosan_17():
    zf = ground(way=WAY(.6, .9))
    bunting(-3.7, 3.7, 2.9, .15, 2.7)
    f = C(.03, .008, 3)
    cs = ('#ffc13a', '#ff9a4a', '#fff3dc', '#ff8fae', '#e8604c')
    for k in range(27):                                          # 국화 아치
        a = pi*k/26
        for v in (-.22, .22):
            x, zz = 2.35*math.cos(a), .4+2.9*math.sin(a)
            c = cs[(k+int(v > 0)*2) % 5]
            f.add(C.ell((x, .9+v, zz), (.30, .28, .30)), '#5fae52')
            for j in range(7):
                q = 2*pi*j/7
                f.add(C.ell((x+.20*math.cos(q), .9+v*1.9, zz+.20*math.sin(q)), .125), c, .02)
            f.add(C.ell((x, .9+v*2.3, zz), .11), '#ffe08a', .01)
    f.bake(.032, TOY())
    pts = [(q*(1.7+.62*i), -1.0-.55*j-.1*i) for q in (-1, 1) for i in range(4) for j in range(3)]
    for m in range(3):
        flowers([(x, y, zf(x, y)) for i, (x, y) in enumerate(pts) if i % 3 == m], (('#ffc13a', '#ffd86a'), ('#ff8fae', '#ffb0c8'), ('#ff8a3a', '#ffb06a'))[m], m+3, .18)
    slabs([(x*1.1+q*.42, y, zf(x, y)+.03) for x, y in STEP+((.0, -2.3), (0, -1.6)) for q in (-1, 1)], r=.36)
    person(0, .2, zf(0, .2), 1.5, 1)
    lamp([(-3.7, .4, zf(-3.7, .4)), (3.7, .4, zf(3.7, .4))], 1.9)


def seosan_26():
    L = area([(-5.6, 1.6), (5.6, 1.6), (5.6, 5.8), (-5.6, 5.8)])
    ground(water=lambda x, y: -L(x, y), pave=ALL, top=.6, round_=.2, pave_col=('#b5b2b4', '#c9c5c4', '#a09ea2', '#e6ddcc'))
    s = C(.08, .010, 3)
    def hull(p):
        a, b = p[..., 0], p[..., 1]-.2
        t = np.clip((a+3.6)/2.0, 0, 1)
        w = 1.1*(1-(1-t)**2.2)+.02
        z = p[..., 2]
        e = np.maximum(np.maximum(np.abs(b)-w*(.82+.18*np.clip(z/1.2, 0, 1)), np.abs(a)-3.7), np.maximum(-.3-z, z-1.25))+.15
        return np.maximum(e, 0)-.15
    s._add(hull, (-3.9, -1.1, -.3), (3.9, 1.5, 1.4), '#c4503f')
    s.dab(C.brick((0, .2, 1.22), (4, 3, .10), .05), '#fff6e6', .02)
    s.bake(.038, TOY())
    boxes_(-.3, .25, 1.2, 4, 4, 3, 4, .58, .25, .27)
    c = C(.03, .008, 4)
    c.add(C.brick((3.0, .2, 2.0), (.40, .8, .85), .14), '#fff6e6')
    c.add(C.brick((3.0, .2, 2.95), (.5, .95, .13), .10), '#fff6e6', .02)
    c.bake(.034, TOY())
    _crane(-1.6, 3.0, .5, 4.0, '#ffb52e', 1.0, 0.1)
    _crane(1.8, 3.0, .5, 4.0, '#ffb52e', 1.0, 0.1)
    boat(-2.4, -2.6, -.02, 1.35, .1)
    buoys([(1.0+.6*i, -3.0+.1*math.sin(i*1.4)) for i in range(4)])
    crests([(-3.6, -1.2, .5), (.4, -1.6, .5), (3.4, -1.6, .45), (2.8, -4.0, .5), (-.6, -4.0, .5)])


# ------------------------------------------------------------------ 경주
def _pavestart():
    ground(pave=ALL)
    goal(-3.0, -2.0, .15)
    bush([(-3.6, -3.7, .1, .85, 1), (3.4, -3.7, .1, .85, 1), (3.9, -1.0, .1, .9, 0)], 3)


def gyeongju_0():
    _pavestart()
    block(0, 2.0, .15, 2.8, 1.35, 4.1, '#f0dcc4', '#fffaf0', 4, 6, '#ffe09a', seed=3, door=False, lit=.5, band=False)
    tiled_roof(0, 2.0, 4.4, 3.45, 2.0, 1.3, 2.3, .42)
    porch(0, .25, .15, 1.2)
    taegeuk(-2.3, .1, .15, 3.0, 1.15)
    oldpine(3.9, 1.4, .15, 3.4, 6, -1)
    cherry(-3.9, 1.6, .15, 3.0, 3)
    person(1.8, -1.8, .15, 1.35, 1)


def gyeongju_9():
    L = area([(-5.6, 5.8), (-5.6, -1.0), (-3.6, -1.6), (-2.2, -.4), (-1.6, 1.6), (.4, 3.0), (5.6, 3.4), (5.6, 5.8)])
    zf = ground(water=lambda x, y: -L(x, y), sea='river', foam=.14, top=.35)
    cherry(-2.6, 1.8, zf(-2.6, 1.8), 6.2, 3)
    cherry(2.8, 4.0, zf(2.8, 4), 3.0, 5)
    beamway([(-1.4, 1.9, .6), (.6, 1.7, .6), (2.4, 1.9, .6)], .5, '#c98a55', '#b8743f', .8, -.1, True)
    def swan():                                                  # 백조 보트
        d = C(.07, .005, 3)
        d.add(C.ell((0, 0, .28), (.95, .60, .42)), '#fffdf6')
        d.add(C.ell((.72, 0, .62), (.30, .34, .30)), '#fffdf6')
        for q in (-1, 1):
            d.add(C.ell((.15, q*.46, .55), (.62, .20, .30)), '#f0f2f6', .04)
        d.add(C.rope([(-.66, 0, .45), (-1.0, 0, 1.0), (-.82, 0, 1.55), (-1.0, 0, 1.80)], [.26, .17, .15, .20]), '#fffdf6')
        d.add(C.cap((-1.16, 0, 1.76), (-1.44, 0, 1.64), .09, .04), '#ff9a3a', .01)
        d.cut(C.ell((.12, 0, .72), (.46, .34, .26)), '#8fc4e0', .02)
        d.bake(.028, TOY())
        bead([(-1.10, -.17, 1.86), (-1.10, .17, 1.86)], .04)
    wrap(swan, 2.0, -.6, 0, .25, 1.25)
    lotus(-2.7, -2.7, .0, .95)
    pads([(-1.6, -3.0, .36), (-3.6, -3.3, .34), (-1.9, -2.2, .3), (.2, -3.4, .32)], 3)
    crests([(.6, -1.9, .45), (3.6, -2.6, .5), (3.7, 1.0, .4)])


def gyeongju_17():
    ground(pave=ALL)
    z = .15
    g = C(.03, .008, 3)
    g.add(C.spun((0, 1.2, z), [(0, 2.7), (.35, 2.65)]), '#c93f34')
    g.add(C.spun((0, 1.2, z+.35), [(0, 2.2), (.35, 2.15)]), '#e0604a', .02)
    for k in range(18):
        a = 2*pi*k/18
        g.add(C.cap((2.5*math.cos(a), 1.2+2.5*math.sin(a), z+.35), (2.5*math.cos(a), 1.2+2.5*math.sin(a), z+.85), .09), '#ffc52e', .02)
    g.bake(.036, TOY())
    c = C(.02, .005, 4)                                          # 금관
    X, Y, Z = 0, 1.5, z+1.9
    c.add(C.spun((X, Y, z+.7), [(0, 1.2), (1.15, 1.1)]), '#8d3a30')
    c.add(C.spun((X, Y, Z), [(0, 1.35), (.45, 1.38)]), '#ffc52e', .02)
    for k in range(16):
        a = 2*pi*k/16
        c.add(C.ell((X+1.38*math.cos(a), Y+1.38*math.sin(a), Z+.22), .11), '#5fd0a0' if k % 2 else '#ffe08a', .01)
    for k in range(5):                                           # 나무 모양 세움장식
        a = -pi/2+(k-2)*.68
        x, y = X+1.3*math.cos(a), Y+1.3*math.sin(a)
        c.add(C.cap((x, y, Z+.3), (x, y, Z+2.9), .11, .09), '#ffc52e', .02)
        for h, w in ((.95, .48), (1.6, .42), (2.25, .36)):
            for q in (-1, 1):
                u, v = -math.sin(a)*q*w, math.cos(a)*q*w
                c.add(C.rope([(x, y, Z+h), (x+u, y+v, Z+h), (x+u, y+v, Z+h+.42)], .08), '#ffc52e', .02)
                c.add(C.ell((x+u, y+v, Z+h+.46), .10), '#ffe08a', .01)
        c.add(C.ell((x, y-.02, Z+2.98), .15), '#ffe08a', .02)
        c.add(C.ell((x, y-.14, Z+1.25), (.10, .08, .15)), '#5fd0a0', .01)
    c.bake(.028, glaze('gold', .18, .9, .05, bump=.03))
    d = C(.03, .006, 5)
    d.add(C.disc((0, -1.0, 1.05), .82, .42, .12), '#c0503a')
    d.add(C.disc((0, -1.42, 1.05), .70, .05, .03), '#fff1d6', .01)
    d.dab(C.ell((-.16, -1.4, 1.07), (.18, .5, .18)), '#e0483a', .01)
    d.dab(C.ell((.16, -1.4, 1.03), (.18, .5, .18)), '#2f62b8', .01)
    for q in (-1, 1):
        d.add(C.cap((q*.8, -1.0, z), (q*.6, -1.0, 1.0), .10), '#a85f36', .01)
    d.bake(.030, TOY())
    flags([(-3.6, 1.6, z), (-3.2, .4, z), (2.9, 1.6, z), (3.2, .4, z)], ('#e8503a', '#ffc13a', '#4f7fd0', '#3fae96'), 3.4)
    _dancer(-2.2, -1.9, z, 1.6, 0, 'gong', ribbon=False)
    _dancer(2.3, -1.9, z, 1.6, 1, 'jang', ribbon=False)
    bush([(-3.5, -3.8, .1, .8, 1), (3.3, -3.8, .1, .8, 1)], 3)


def gyeongju_26():
    zf = ground(bare=lambda x, y: np.abs(y+1.0+.16*x)-1.15, bare_col=('#a08a74', '#bba48a'))
    block(-.4, 2.4, .15, 3.0, 1.15, 2.1, '#a5d0dc', '#c98a55', 2, 7, '#ffe09a', seed=3, door=False, lit=.7, band=False)
    tiled_roof(-.4, 2.3, 2.5, 3.9, 1.95, 1.55, 2.5, .55)
    train([(-4.3, -.3), (3.8, -1.6)], s=1.12)
    cherry(-3.9, .9, zf(-3.9, .9), 2.6, 3)
    bench(-3.2, -3.0, zf(-3.2, -3), 1.2)
    luggage(-1.6, -3.0, zf(-1.6, -3), 1.3)
    person(-.2, -3.4, zf(-.2, -3.4), 1.4, 0)
    flowerbeds(zf, ((2.6, -3.9),))


# ------------------------------------------------------------------ 부산
def busan_0():
    _pavestart()
    cityhall(((-1.9, 2.2, 1.5, 1.2, 1.9, 2, 4), (1.6, 2.2, 1.7, 1.2, 1.9, 2, 4), (-.6, 2.4, 1.0, 1.0, 5.6, 5, 3), (.9, 2.6, .8, .9, 4.4, 4, 2)), None, wall='#fff8ee')
    g = C(.03, .006, 4)
    g.add(C.spun((3.1, .8, .15), [(0, 1.05), (.9, 1.0)]), '#fff8ee')
    g.add(C.ell((3.1, .8, 1.1), (1.0, 1.0, .95)), '#5fb0e8', .02)
    g.bake(.034, GLASS())
    fountain(.4, -1.6, .15, 1.25)
    grove([(-4.1, 3.4, .1, 1.4), (-4.0, .8, .1, 1.1), (4.2, 3.0, .1, 1.3)], GREEN, 3)
    person(2.3, -2.4, .15, 1.35, 1)
    person(-1.6, -2.8, .15, 1.35, 3)


def busan_9():
    pool(ALL, 'sea', 0, 1.3)
    c = ('#bfa894', '#a5907f', '#d2bda8')
    for i, (x, y, w, h) in enumerate(((-3.2, 2.9, .85, 2.7), (-1.3, 2.3, 1.0, 3.0), (.7, 2.6, .9, 2.4), (2.4, 2.9, .85, 2.2), (3.7, 2.2, .6, 1.5))):
        crag(x, y, -.2, w, w*.8, h, 8, i+3, c, '#6fa24c', (0, 0), 1.6, .52)
    crag(-.4, -.6, -.2, 1.15, .9, 1.3, 9, 9, c, None, (0, 0), 4, .5)
    lighthouse(-.4, -.5, .85, 4.0, .58, '#fffaf2', '#4f94d0')
    f = C(.05, .012, 4)
    for cx, cy, rx, ry in ((-3.2, 2.8, 1.3, 1.1), (-1.3, 2.2, 1.45, 1.2), (.7, 2.5, 1.35, 1.1), (2.4, 2.8, 1.3, 1.1), (-.4, -.7, 1.6, 1.3)):
        for k in range(20):
            a = 2*pi*k/20
            f.add(C.ell((cx+rx*math.cos(a), cy+ry*math.sin(a), .03), (.22, .16, .09)), '#ffffff')
    f.bake(.038, glaze('cream', .32, .6, .3, bump=.05))
    boat(2.6, -2.4, -.02, 1.45, .2, '#ff7a4c')
    crests([(-3.4, -1.0, .5), (-2.8, -3.0, .5), (.6, -3.4, .5), (3.6, .2, .45), (3.7, -4.0, .4)])
    flock([(1.4, .2, 3.8), (2.2, -.1, 3.4), (2.6, .5, 4.2)], 1.3)


def busan_17():
    ground(pave=ALL, pave_col=('#c9c0d5', '#ddd5e6', '#b5acc6', '#ffe08a'))
    z = .15
    block(0, 3.0, z, 3.4, 1.0, 1.7, '#e6e0ee', '#ffffff', 1, 8, '#ffd985', seed=3, door=False, lit=.9)
    r = C(.05, .006, 3)                                          # 무지갯빛 큰 지붕
    R = ('#ff7f9f', '#ffb04a', '#ffe06a', '#8fdc7a', '#5fd0d8', '#6f9ff5', '#a58af5')
    for i in range(27):
        t = i/26
        x = -4.3+8.6*t
        zz = z+2.50+.42*math.sin(t*5.2)
        r.add(C.rope([(x, 1.35, zz-.12), (x+.15, 2.5, zz+.20), (x+.3, 3.7, zz-.02)], .20), R[int(t*13) % 7], .05)
    r.add(C.cap((-2.6, 2.6, z), (-2.4, 2.5, z+2.25), .40, .55), '#f3f0f8', .03)
    r.bake(.036, TOY())
    g = C(.03, .006, 4)                                          # 레드카펫
    g.add(C.brick((.2, -1.2, z+.06), (.92, 2.9, .07), .06), '#d8313f')
    for q in (-1, 1):
        for i in range(6):
            y = -3.6+.95*i
            g.add(C.cap((.2+q*1.2, y, z), (.2+q*1.2, y, z+.8), .07), '#ffc52e', .01)
            g.add(C.ell((.2+q*1.2, y, z+.86), .11), '#ffc52e', .01)
            if i < 5:
                g.add(C.rope([(.2+q*1.2, y, z+.72), (.2+q*1.2, y+.48, z+.52), (.2+q*1.2, y+.95, z+.72)], .055), '#d8313f', .01)
    g.bake(.030, TOY())
    person(0, -1.4, z+.1, 1.5, 0)
    person(.6, -.3, z+.1, 1.5, 3)
    k = C(.03, .006, 5)                                          # 카메라와 슬레이트
    X, Y = -2.9, -1.6
    for a in (-2.4, -.7, 1.2):
        k.add(C.cap((X, Y, 1.4), (X+.55*math.cos(a), Y+.5*math.sin(a), z), .07), '#54636c')
    k.add(C.brick((X, Y, 1.75), (.55, .30, .32), .10), '#4b5060')
    k.add(C.cap((X+.5, Y, 1.75), (X+.85, Y, 1.75), .20, .25), '#6f7688', .01)
    for u in (-.28, .28):
        k.add(C.cap((X+u, Y-.12, 2.25), (X+u, Y+.12, 2.25), .30), '#6f7688', .01)
    k.add(C.brick((2.9, -2.6, z+.65), (.85, .12, .55), .08), '#4b5060')
    k.add(C.brick((2.95, -2.6, z+1.42), (.88, .12, .13), .06, (0, -.16, 0)), '#fffdf6', .01)
    for i in range(4):
        k.dab(C.brick((2.35+.42*i, -2.6, z+1.42), (.09, .3, .3), .02, (0, .5, 0)), '#4b5060', .01)
    k.bake(.028, TOY())
    s = C(.02, .004, 6)
    for x, y, zz in ((-3.6, .4, 2.6), (3.6, .2, 2.8), (3.2, -1.0, 2.2)):
        for i in range(5):
            a = pi/2+2*pi*i/5
            s.add(C.cap((x, y, zz), (x+.36*math.cos(a), y, zz+.36*math.sin(a)), .15, .04), '#ffd84a')
    s.bake(.026, TOY())


def busan_26():
    zf = ground(pave=lambda x, y: -(np.abs(y+1.7)-1.1), bare=lambda x, y: np.abs(y+1.7)-1.1, bare_col=('#a08a74', '#bba48a'))
    z = .15
    block(0, 2.2, z, 3.7, 1.35, 2.7, '#8fcbe0', '#ffffff', 2, 9, '#ffe09a', seed=3, door=False, lit=.5, band=False)
    r = C(.06, .008, 3)
    for i in range(25):
        t = i/24
        x = -4.2+8.4*t
        zz = z+3.0+.45*math.sin(t*6.6)
        r.add(C.rope([(x, .4, zz-.05), (x, 2.1, zz+.35), (x, 3.8, zz)], .22), '#fffdf6' if i % 2 else '#dfe8f0', .06)
    r.bake(.036, TOY())
    train([(-4.3, -1.7), (4.0, -1.7)], band='#2f62c4', s=1.15)
    palm(-3.7, .3, z, 2.4, 3, .05)
    palm(3.8, .3, z, 2.4, 5, .03)
    person(-2.0, -3.6, z, 1.4, 0)
    luggage(-1.0, -3.6, z, 1.3)
    person(1.6, -3.6, z, 1.4, 1)


# ------------------------------------------------------------------ 천안
def cheonan_0():
    zf = startyard()
    cityhall(((-2.3, 2.0, 1.4, 1.15, 3.1, 3, 4), (2.3, 2.0, 1.4, 1.15, 3.1, 3, 4)), zf, wall='#f3e8d6')
    g = C(.05, .008, 3)                                          # 가운데 푸른 유리 기둥
    g.add(C.brick((0, 1.9, 2.8), (1.25, 1.3, 2.7), .5), '#5f9fc4')
    for i in range(5):
        g.add(C.cap((-1.0+.5*i, .58, .4), (-1.0+.5*i, .58, 5.0), .05), '#d5eefa', .01)
    for q in (-1, 1):
        g.add(C.rope([(q*1.25, .7, .2), (q*1.25, .7, 4.6), (q*.9, .8, 5.5)], .22), '#fffaf0', .03)
    g.add(C.brick((0, 1.9, 5.55), (1.35, 1.4, .16), .14), '#fffaf0', .03)
    g.bake(.036, TOY())
    fountain(0, -1.4, zf(0, -1.4), 1.1)
    oldpine(-3.9, .4, zf(-3.9, .4), 2.9, 2)
    oldpine(3.9, .4, zf(3.9, .4), 2.9, 6, -1)
    person(1.9, -2.0, zf(1.9, -2), 1.35, 1)


def cheonan_9():
    L = area([(-5.6, 5.8), (-5.6, -.4), (-3.4, -1.0), (-1.4, -.6), (-.2, .8), (.4, 2.6), (2.2, 3.6), (5.6, 3.8), (5.6, 5.8)])
    zf = ground(water=lambda x, y: -L(x, y), sea='pond', foam=0, waves=.5, top=.45)
    willow(-2.2, 2.2, zf(-2.2, 2.2), 4.5, 3)
    rr = random.Random(3)
    rocks([(x, y, .05, rr.uniform(.5, .75)) for x, y in ((-4.0, -.6), (-3.2, -1.0), (-2.2, -.9), (-1.3, -.5), (-.3, .6), (.2, 1.9))], 5)
    lush(zf, [(-3.6, .6, 1.0), (-2.4, .3, .9), (-3.9, 2.0, 1.1)], 1, 1)
    beamway([(.6, 2.6, .7), (2.4, 2.2, .7), (4.4, 2.0, .7)], .6, '#c98a55', '#b8743f', .8, -.1, True, .5)
    d = C(.05, .005, 4)                                          # 오리 가족
    B = []
    for x, y, s in ((1.0, -1.2, 1.3), (2.4, -.6, 1.1), (2.6, -2.2, .8), (1.6, -2.6, .75)):
        d.add(C.ell((x, y, .22*s), (.50*s, .32*s, .28*s)), '#fffdf6')
        d.add(C.ell((x+.40*s, y, .36*s), (.18*s, .15*s, .14*s)), '#fffdf6')
        d.add(C.ell((x-.34*s, y, .62*s), .23*s), '#fffdf6')
        d.add(C.ell((x-.58*s, y, .58*s), (.14*s, .11*s, .05*s)), '#ff9a3a', .01)
        B += [(x-.42*s, y-.17*s, .68*s)]
    d.bake(.026, TOY())
    bead(B, .04)
    pads([(-1.4, -2.4, .4), (-.5, -2.9, .34), (-2.3, -3.0, .36), (.2, -3.8, .3), (3.4, -3.4, .34)], 3)
    crests([(3.6, -.9, .4), (-3.4, -3.6, .45)])


def cheonan_17():
    ground(pave=ALL)
    z = .15
    s = C(.03, .008, 3)
    s.add(C.spun((0, .3, z), [(0, 3.1), (.28, 3.0)]), '#e0b27a')
    s.dab(C.hoop((0, .3, z+.3), 2.55, .12), '#d9503f', .02)
    s.bake(.036, TOY())
    bunting(-3.7, 3.7, 2.9, z, 2.5)
    _dancer(0, .0, z+.28, 3.2, 0, 'jang')
    _dancer(-2.5, .3, z+.2, 2.3, 1, 'gong', .2)
    _dancer(2.5, .3, z+.2, 2.3, 2, 'drum', -.2)
    bush([(-3.5, -3.6, .1, .9, 1), (3.3, -3.6, .1, .9, 1)], 3)
    flags([(-3.9, .4, z), (3.6, .8, z)], ('#e8503a', '#4f7fd0'), 3.0)


def cheonan_26():
    """유리 지붕을 얹은 천안역과 고속열차."""
    zf = ground(bare=lambda x, y: np.abs(y+1.0)-1.2, bare_col=('#a08a74', '#bba48a'))
    block(0, 2.9, .1, 3.7, .80, 1.7, '#f3ead8', '#fffaf0', 1, 7, '#8fc4e0', '#dfe6ec', seed=3, door=False, lit=.95)
    g = C(.03, .006, 3)                                          # 물결 모양 유리 지붕
    for i in range(15):
        x = -3.95+7.9*i/14
        h = 2.45+.42*math.sin(i*pi/3.5)
        g.add(C.rope([(x, 1.55, h-.22), (x, 2.2, h+.02), (x, 3.0, h+.10), (x, 3.9, h-.08)], [.30, .32, .32, .28]), ('#7fc0dc', '#a9dcec')[i % 2], .05)
    for x in (-3.5, -1.2, 1.2, 3.5):
        g.add(C.cap((x, 1.55, .1), (x, 1.55, 2.25), .11), '#fffaf0', .02)
    g.bake(.034, TOY())
    c = C(.02, .005, 4)                                          # 시계
    c.add(C.disc((0, 1.38, 2.35), .52, .10, .05, 1), '#fffaf0')
    c.dab(C.hoop((0, 1.28, 2.35), .46, .05, (pi/2, 0, 0)), '#e0403a', .01)
    c.add(C.cap((0, 1.24, 2.35), (0, 1.24, 2.66), .04), '#3a3a46', .005)
    c.add(C.cap((0, 1.24, 2.35), (.20, 1.24, 2.28), .04), '#3a3a46', .005)
    c.bake(.024, TOY())
    train([(-4.3, -1.0), (3.6, -1.0)], '#fbfaf6', '#e0403a', 1.12)
    bench(-2.8, -3.0, zf(-2.8, -3), 1.2)
    luggage(-1.0, -3.1, zf(-1, -3.1), 1.3)
    person(.8, -3.1, zf(.8, -3.1), 1.4, 1)
    flowerbeds(zf, ((3.0, -3.6),))


# ------------------------------------------------------------------ 서울
def seoul_0():
    _pavestart()
    g = C(.08, .008, 3)                                          # 파도치는 유리 새 청사
    for i in range(13):
        t = i/12
        x = -3.4+6.8*t
        h = 4.3+1.0*math.sin(t*2.6+.4)
        g.add(C.rope([(x, 3.6, .2), (x, 3.7, h*.7), (x, 3.1, h), (x, 2.0, h+.15), (x, 1.2, h-.45)], .34), '#7fc0dc' if i % 2 else '#9fd4ea', .08)
    g.bake(.038, GLASS())
    block(0, 1.4, .15, 3.0, 1.0, 2.2, '#e0cdb4', '#fff6e6', 2, 7, '#ffe09a', seed=3, door=False, lit=.5)
    block(0, 1.2, .15, .85, 1.0, 3.1, '#e8d8c0', '#fff6e6', 3, 1, '#ffe09a', seed=4, lit=.5)
    c = C(.02, .004, 4)
    c.add(C.disc((0, .15, 2.75), .40, .08, .05), '#fff6e6')
    c.dab(C.disc((0, .0, 2.75), .30, .3), '#4b5060', .01)
    c.dab(C.cap((0, .06, 2.75), (0, .06, 2.95), .035), '#ffe08a', .008)
    c.dab(C.cap((0, .06, 2.75), (.15, .06, 2.75), .035), '#ffe08a', .008)
    c.bake(.026, TOY())
    oldpine(3.9, .3, .15, 2.8, 6, -1)
    fountain(2.7, -2.4, .15, .95)
    person(-.6, -1.6, .15, 1.35, 1)
    person(.7, -2.2, .15, 1.35, 0)


def seoul_9():
    I = join(oval(-1.6, 1.9, 2.3, 1.35), oval(1.8, -.7, 2.0, 1.15))
    zf = ground(water=lambda x, y: -I(x, y), sea='river', foam=.10, top=.45)
    willow(-2.4, 2.2, zf(-2.4, 2.2), 4.0, 3)
    willow(-.6, 2.4, zf(-.6, 2.4), 3.4, 5)
    willow(2.4, -.4, zf(2.4, -.4), 3.2, 6)
    grove(on(zf, [(-3.2, 1.7, 1.0), (.9, -.6, 1.0), (3.2, -.7, .9)]), (GREEN, LIME), 3)
    reeds([(-1.6, .8, .2), (-2.6, .9, .2), (-.4, 1.2, .2), (1.2, -1.6, .2), (2.2, -1.6, .2), (3.1, -1.3, .2), (.3, -1.0, .2)], 3, 1.15)
    crane_bird(-.9, -1.7, .0, 1.3, .3, False, False)
    flock([(1.4, 1.0, 3.6), (2.4, .7, 3.2), (2.9, 1.2, 4.0)], 1.3)
    rocks([(3.2, -3.5, -.05, .8), (3.9, -3.0, -.05, .55)], 5)
    crests([(-3.4, -1.6, .5), (-1.6, -3.4, .5), (1.4, 3.4, .45), (3.6, 2.4, .45)])
    ship(-2.6, -3.0, .02, 1.2, .1)


def seoul_17():
    S_ = area([(-5.6, 5.8), (-5.6, 1.4), (5.6, 1.0), (5.6, 5.8)])
    ground(water=lambda x, y: -S_(x, y), sea='dusk', foam=0, waves=.8, top=.35)
    g = C(.02, .005, 3)                                          # 금빛 63층 탑과 빌딩 숲
    g.add(C.brick((1.7, 2.6, 2.15), (.80, .60, 2.05), .22), '#ffc13a')
    for j in range(9):
        g.add(C.brick((1.7, 2.6, .5+.44*j), (.84, .64, .05), .04), '#ffe08a', .01)
    for i, (x, y, w, h) in enumerate(((-3.7, 2.8, .5, 1.7), (-2.7, 2.5, .5, 2.4), (-1.7, 2.9, .5, 1.9), (-.7, 2.6, .48, 2.7), (.3, 3.0, .45, 2.1), (3.1, 2.7, .48, 2.6), (4.0, 2.5, .42, 1.9))):
        g.add(C.brick((x, y, .2+h/2), (w, .48, h/2), .16), ('#6f7fc8', '#8a96dc', '#5a68b4')[i % 3])
        for j in range(int(h/.5)):
            for q in (-.2, .2):
                g.dab(C.brick((x+q, y-.48, .5+.5*j), (.10, .08, .12), .04), '#ffe08a' if (i+j+int(q > 0)) % 3 else '#a5b0f0', .01)
    g.bake(.032, TOY())
    F = C(.02, .004, 6)
    for x, y, zz, R, c in ((-2.75, 1.7, 3.95, .95, ('#ff7a9f', '#ffd0dc')), (-.15, 1.8, 4.35, 1.15, ('#ff5fa8', '#ffe0ee')), (3.35, 1.5, 4.55, 1.05, ('#ff8a4a', '#ffe0c0'))):
        for k in range(16):
            a = 2*pi*k/16
            F.add(C.cap((x+R*.28*math.cos(a), y, zz+R*.28*math.sin(a)), (x+R*.85*math.cos(a), y, zz+R*.85*math.sin(a)), .035, .075), c[0])
            F.add(C.ell((x+R*math.cos(a), y, zz+R*math.sin(a)), .115), c[1], .01)
        F.add(C.ell((x, y, zz), .18), c[1], .02)
    F.bake(.030, glaze('spark', .3, .5, .1, bump=0, glow=.8))
    s = C(.05, .01, 5)
    for i in range(7):
        s.add(C.ell((1.6-.05*i, .6-.6*i, .02), (.55-.05*i, .14, .06)), '#ffc85a')
    s.bake(.036, WET())
    ship(-2.4, -.9, .02, 1.5, .1)
    yacht([(3.2, -1.6, 1.3, '#fffaf2')])
    boat(.2, -3.0, -.02, 1.3, .15)
    rocks([(3.4, -3.6, -.05, .75)], 5)
    crests([(-3.4, -2.8, .5), (2.2, -3.0, .45)])


def seoul_26():
    ground(pave=ALL)
    z = .15
    block(0, 2.0, z, 3.4, 1.15, 2.3, '#d0705a', '#fff3e0', 2, 9, '#ffe09a', '#8fb0a5', seed=3, door=False, lit=.6, arch=True)
    g = C(.04, .008, 3)
    g.add(C.brick((0, 1.5, z+1.75), (1.35, 1.35, 1.75), .22), '#d97a62')
    g.add(C.brick((0, 1.5, z+3.5), (1.45, 1.45, .14), .12), '#fff3e0', .02)
    g.add(C.spun((0, 1.7, z+3.55), [(0, 1.2), (.5, 1.18)]), '#fff3e0', .02)
    g.add(C.ell((0, 1.7, z+4.1), (1.25, 1.25, 1.2)), '#5fae96', .02)
    for k in range(10):
        a = 2*pi*k/10
        g.add(C.rope([(1.27*math.cos(b)*math.cos(a), 1.7+1.27*math.cos(b)*math.sin(a), z+4.1+1.22*math.sin(b)) for b in LIN(0, pi/2, 8)], .05), '#8fd0b8', .02)
    g.add(C.spun((0, 1.7, z+5.25), [(0, .25), (.4, .18), (.9, .05)]), '#5fae96', .03)
    g.add(C.disc((0, .12, z+2.3), .80, .10, .06), '#fff3e0', .02)
    g.dab(C.disc((0, .0, z+2.3), .62, .4), '#ffe09a', .015)
    for a in (pi/2, pi/2+.8, pi/2-.8):
        g.dab(C.cap((0, 0, z+2.0), (.7*math.cos(a), 0, z+2.0+.9*math.sin(a)), .06), '#fff3e0', .01)
    g.add(C.brick((0, .15, z+.62), (.70, .14, .6), .2), '#fff3e0', .02)
    g.dab(C.brick((0, .0, z+.6), (.52, .12, .5), .16), '#8d5533', .01)
    for x in (-2.9, 2.9):
        g.add(C.brick((x, 1.4, z+2.75), (.55, .6, .45), .14), '#d97a62', .02)
        g.add(C.ell((x, 1.4, z+3.25), (.62, .66, .45)), '#5fae96', .02)
    g.bake(.034, TOY())
    car(-2.7, -1.9, z, 1.3, .4, '#ff8a3a')
    cherry(3.8, -1.0, z, 2.6, 3)
    luggage(1.4, -2.4, z, 1.35)
    person(.3, -1.8, z, 1.4, 0)
    person(2.6, -3.0, z, 1.4, 1)
    bush([(-3.4, -3.8, .1, .8, 1)], 3)


# ------------------------------------------------------------------ 대전
def daejeon_0():
    _pavestart()
    cityhall(((-2.4, 2.1, 1.1, 1.05, 2.4, 2, 3), (2.4, 2.1, 1.1, 1.05, 2.4, 2, 3), (0, 2.0, 1.65, 1.25, 6.2, 6, 4)), None, wall='#eef0f0')
    g = C(.03, .006, 4)
    for x in (-.55, .55):
        g.add(C.cap((x, .72, .4), (x, .72, 6.1), .11), '#8fb8d0')
    g.add(C.brick((0, 2.0, 6.75), (1.0, .8, .35), .14), '#eef0f0', .02)
    g.bake(.034, TOY())
    taegeuk(-.3, 1.9, 7.0, 1.6, 1.0)
    porch(0, .45, .15, 1.3)
    grove([(-4.0, .6, .1, 1.2), (4.0, .6, .1, 1.2), (-3.0, .2, .1, .9), (3.0, .2, .1, .9)], GREEN, 3)
    person(1.8, -1.8, .15, 1.35, 1)


def daejeon_9():
    zf = isle(4, (2.7, 1.9))
    crag(.4, 1.3, .3, 1.9, 1.1, 2.0, 12, 4, ('#c4b3a2', '#ab9a8f', '#d5c5b3'), '#6fa24c', (.2, .1), 1.7, .55)
    oldpine(-.3, 1.4, 1.6, 4.4, 2)
    pines([(1.5, 1.2, 1.7, 1.9), (-1.9, 1.0, .9, 1.7)], 3)
    crane_bird(1.9, -.6, .3, 1.5, .3, True, False)
    lush(zf, [(-1.0, -.1, .7), (.6, -.3, .7)], 1, 1)


def daejeon_17():
    """대전 0시 축제: 시계와 증기 기관차."""
    ground(pave=ALL)
    z = .15
    c = C(.03, .006, 3)
    c.add(C.disc((.4, 2.25, 3.6), 2.05, .38, .2), '#c9402f')
    c.add(C.hoop((.4, 1.95, 3.6), 1.92, .22, (pi/2, 0, 0)), '#ffc52e', .03)
    c.add(C.disc((.4, 1.92, 3.6), 1.74, .10, .06), '#fff3d0', .01)
    for k in range(12):
        a = 2*pi*k/12
        c.add(C.ell((.4+1.42*math.cos(a), 1.80, 3.6+1.42*math.sin(a)), (.15, .10, .15)), '#d8402f' if k % 3 == 0 else '#8d5533', .01)
    c.add(C.cap((.4, 1.74, 3.6), (.4, 1.74, 4.75), .10, .07), '#5a3a30', .01)
    c.add(C.cap((.4, 1.70, 3.6), (.95, 1.70, 4.15), .12, .10), '#5a3a30', .01)
    c.add(C.ell((.4, 1.68, 3.6), .18), '#ffc52e', .01)
    for q in (-1, 1):
        c.add(C.brick((.4+q*1.5, 2.3, .9), (.3, .35, .9), .12), '#a8503a', .03)
    c.bake(.034, TOY())
    t = C(.03, .008, 4)
    for u in np.arange(-4.3, 4.4, .5):
        t.add(C.brick((u, -.9, .2), (.13, .85, .09), .06), '#8d5f3c')
    for v in (-.45, .45):
        t.add(C.cap((-4.4, -.9+v, .34), (4.4, -.9+v, .34), .075), '#8a96a0', .01)
    t.bake(.034, WOOD())
    g = C(.04, .006, 5)                                          # 기관차
    g.add(C.cap((-2.9, -.9, 1.25), (-.6, -.9, 1.25), .62), '#d8402f')
    g.add(C.cap((-3.05, -.9, 1.25), (-2.95, -.9, 1.25), .66), '#ffc52e', .01)
    for u in (-2.2, -1.3):
        g.add(C.hoop((u, -.9, 1.25), .62, .07, (0, pi/2, 0)), '#ffc52e', .01)
    g.add(C.spun((-2.45, -.9, 1.75), [(0, .20), (.45, .20), (.75, .36), (.85, .34)]), '#5a3a30', .02)
    g.add(C.ell((-1.6, -.9, 1.92), (.24, .24, .20)), '#ffc52e', .02)
    g.add(C.brick((-.2, -.9, 1.45), (.55, .72, .85), .14), '#c9382a', .02)
    g.add(C.brick((-.2, -.9, 2.36), (.70, .86, .12), .10), '#ffc52e', .02)
    g.dab(C.brick((-.2, -1.6, 1.75), (.30, .12, .24), .08), '#ffe09a', .01)
    g.add(C.brick((2.0, -.9, 1.35), (1.45, .70, .70), .16), '#c9382a', .02)
    g.add(C.brick((2.0, -.9, 2.10), (1.55, .80, .12), .10), '#ffc52e', .02)
    for u in (1.0, 1.65, 2.3, 2.95):
        g.dab(C.brick((u, -1.6, 1.5), (.20, .12, .22), .08), '#ffe09a', .01)
    for u, r in ((-2.6, .34), (-1.7, .42), (-.8, .42), (.1, .34), (1.1, .34), (2.9, .34)):
        for v in (-.62, .62):
            g.add(C.cap((u, -.9+v-.06, .38+r), (u, -.9+v+.06, .38+r), r), '#5a3a30', .01)
            g.add(C.ell((u, -.9+v*1.16, .38+r), (.13, .07, .13)), '#ffc52e', .01)
    g.add(C.ell((-3.35, -.9, 1.35), (.12, .20, .20)), '#fff0a8', .01)
    g.bake(.030, glaze('car', .16, 1.0, .06, bump=.02))
    smoke(-2.45, -.9, 2.70, .85)
    F = C(.02, .004, 6)
    for x, y, zz, R, cc in ((-2.95, 2.6, 3.45, .90, ('#ff7a9f', '#ffd0dc')), (3.55, 2.6, 4.6, .95, ('#7f9ff5', '#d8e4ff'))):
        for k in range(14):
            a = 2*pi*k/14
            F.add(C.cap((x+R*.28*math.cos(a), y, zz+R*.28*math.sin(a)), (x+R*.85*math.cos(a), y, zz+R*.85*math.sin(a)), .035, .07), cc[0])
            F.add(C.ell((x+R*math.cos(a), y, zz+R*math.sin(a)), .10), cc[1], .01)
        F.add(C.ell((x, y, zz), .16), cc[1], .02)
    F.bake(.030, glaze('spark', .3, .5, .1, bump=0, glow=.8))
    for i, x in enumerate((-2.4, -.8, .8, 2.4)):
        person(x, -3.1+.15*(i % 2), z, 1.4, i)
    bush([(-3.7, -3.8, .1, .7, 1), (3.6, -3.8, .1, .7, 1)], 3)


def daejeon_26():
    zf = ground(pave=lambda x, y: -(np.abs(y+1.3+.14*x)-1.1), bare=lambda x, y: np.abs(y+1.3+.14*x)-1.1, bare_col=('#a08a74', '#bba48a'))
    z = .15
    g = C(.06, .008, 3)                                          # 활처럼 휜 은빛 역사
    for i in range(17):
        t = i/16
        x = -3.7+7.4*t
        h = 1.7+1.9*math.sin(pi*(.12+.80*t))
        g.add(C.rope([(x, .75, h-.35), (x, 1.7, h+.10), (x, 3.0, h+.05), (x, 4.0, h-.45)], .27), '#e4e8f0' if i % 2 else '#cfd6e2', .06)
        g.add(C.cap((x, .95, z), (x, .95, h-.35), .06), '#fff8ee', .02)
    g.add(C.brick((0, 2.3, z+.85), (3.5, 1.2, .85), .2), '#7fb8d8', .02)
    for i in range(9):
        g.dab(C.brick((-3.1+.77*i, 1.08, z+.8), (.22, .1, .45), .08), '#ffe09a' if i % 2 else '#a5d5ec', .012)
    g.bake(.036, TOY())
    train([(-4.3, -.7), (3.8, -1.85)], band='#2f62c4', s=1.15)
    cherry(-3.9, .5, z, 2.4, 3)
    bush([(3.9, .3, .1, .9, 1)], 4)
    luggage(-2.4, -3.0, z, 1.35)
    person(-1.0, -3.2, z, 1.4, 0)
    person(.4, -3.5, z, 1.4, 1)
    lamp([(2.4, -3.7, z)], 1.8)


# ------------------------------------------------------------------ 삼척
def samcheok_0():
    zf = startyard()
    cityhall(((-2.0, 2.6, 1.7, 1.0, 1.9, 2, 4), (2.0, 2.6, 1.7, 1.0, 1.9, 2, 4), (0, 2.5, 1.25, 1.1, 3.4, 4, 3)), zf, wall='#fbefd9')
    porch(0, 1.1, .15, 1.15)
    g = C(.05, .012, 6)                                          # 장미 아치와 울타리
    for q in (-1, 1):
        for i in range(9):
            t = pi*(i+.5)/9
            g.add(C.ell((q*3.15+.95*math.cos(t), -.35, .15+1.75*math.sin(t)), (.30, .26, .28)), '#4c9a48')
    for q in (-1, 1):
        for i in range(13):
            t = pi*(i+.5)/13
            for k in range(2):
                g.add(C.ell((q*3.15+(.92+.12*k)*math.cos(t), -.60+.05*k, .15+(1.70+.13*k)*math.sin(t)), .135), ('#ff5f86', '#ffd4de', '#ff8fae')[(i+k) % 3], .02)
    g.bake(.030, LEAF())
    grove([(-4.2, 3.6, .1, 1.4), (4.2, 3.6, .1, 1.4)], GREEN, 3)
    person(1.7, -2.3, zf(1.7, -2.3), 1.35, 1)
    person(-1.2, -3.4, zf(-1.2, -3.4), 1.35, 3)


def samcheok_9():
    """덕봉산: 가마솥처럼 볼록한 옛 섬과 외나무다리."""
    S_ = area([(-5.6, -5.6), (5.6, -5.6), (5.6, -3.6), (2.6, -3.4), (.2, -3.9), (-2.4, -3.5), (-5.6, -3.8)])
    I = oval(.2, 1.3, 2.75, 2.05)
    zf = ground(water=lambda x, y: -np.minimum(I(x, y), S_(x, y)), sea='sea', tone='sand', top=.45, round_=.8, foam=.40)
    g = C(.40, .040, 3)                                          # 가마솥 산
    for i, (x, y, r, h) in enumerate(((.2, 1.4, 2.0, 2.9), (-1.1, 1.2, 1.2, 2.0), (1.5, 1.2, 1.2, 2.0), (.2, .6, 1.5, 1.9), (.3, 2.2, 1.5, 2.2))):
        g.add(C.ell((x, y, .3), (r, r*.80, h)), ('#5fa64a', '#77b956', '#4f9244')[i % 3], .4)
    g.bake(.044, glaze('turf', .62, .12, .18, felt=.5, bump=.45, bscale=15))
    top = lambda x, y: .3+2.9*math.sqrt(max(0, 1-((x-.2)/2.0)**2-((y-1.4)/1.6)**2))
    rr = random.Random(4)
    bamboo([(x, y, top(x, y)-.1) for x, y in ((-.7, 1.3), (-.3, 1.8), (.2, 2.0), (.7, 1.8), (1.0, 1.3), (-1.0, 1.7), (.3, 1.5))], 3, 1.9)
    rocks([(.2+2.75*math.cos(a), 1.3+2.0*math.sin(a), -.05, rr.uniform(.45, .72)) for a in LIN(0, 2*pi, 17, endpoint=False) if not -2.0 < math.sin(a)*9-math.cos(a) < -9.5], 5, ('#c6b3a0', '#ab998a', '#d9c8b4'))
    b = C(.03, .012, 5)                                          # 외나무다리
    P = [(-.9, -3.8), (-1.15, -3.0), (-.85, -2.2), (-.35, -1.45), (.0, -.75)]
    for i in range(len(P)-1):
        (x0, y0), (x1, y1) = P[i], P[i+1]
        b.add(C.cap((x0, y0, .52), (x1, y1, .52), .20), ('#b8743f', '#c98a55')[i % 2], .03)
        for q in (-.20, .20):
            b.add(C.cap((x0+q, y0, -.2), (x0+q, y0, .62), .09), '#8d5a34', .02)
    b.bake(.030, WOOD())
    person(-.95, -2.45, .70, 1.25, 1)
    path = C(.03, .010, 6)                                       # 산마루로 오르는 길
    for i in range(9):
        t = i/8
        x, y = .0+1.5*math.sin(t*2.6), -.35+1.25*t
        path.add(C.ell((x, y, max(.42, .3+1.9*math.sqrt(max(0, 1-((x-.2)/1.5)**2-((y-.6)/1.2)**2)))+.02), (.24, .20, .10)), '#f0dcb4')
    path.bake(.028, STONE())
    crests([(-3.6, -.6, .5), (3.2, -1.9, .5), (-3.5, 3.0, .45), (3.9, 2.6, .45), (2.0, -2.5, .45)])
    parasol(3.2, -4.4, .35, 1.0)
    flock([(-2.6, .6, 3.2), (-3.2, .2, 2.8)], 1.2)


def samcheok_17():
    """정월대보름제: 게 다리처럼 갈라진 굵은 기줄을 당긴다."""
    zf = ground(tone='sand', pave=lambda x, y: -np.ones_like(np.asarray(x, float)))
    g = C(.05, .020, 3)
    z = .52
    body = [(-4.4, -1.35, z), (-2.4, -1.05, z), (-.8, -.90, z), (.8, -.90, z), (2.4, -1.05, z), (4.4, -1.35, z)]
    T = rounded3_(body, 7)
    g.add(C.rope(T, .44), '#e8bd62')
    for i, p in enumerate(T[1:-1:2]):                            # 꼬인 결
        g.dab(C.brick((p[0], p[1], p[2]), (.07, .8, .8), .03, (0, .6, 0)), '#c08c38', .02)
    g.add(C.hoop((0, -.90, z+.05), .62, .27), '#f3cf7c', .10)    # 비녀목을 끼운 고리
    g.add(C.cap((0, -1.75, z+.12), (0, -.05, z+.12), .17), '#9a5f36', .02)
    for q in (-1, 1):                                            # 게 발처럼 갈라진 곁줄
        for i, u in enumerate((1.35, 2.35, 3.35)):
            for v in (-1, 1):
                g.add(C.rope([(q*u, -1.0-.10*i, z), (q*(u+.45), -1.0-.10*i+v*.70, z-.06), (q*(u+.85), -1.0-.10*i+v*1.45, z-.16)], [.20, .16, .12]), '#f3cf7c', .05)
    g.bake(.032, glaze('straw', .70, .12, .2, felt=.4, bump=.5, bscale=14))
    for q, co, hat in ((-1, '#e8504a', '#ffd9d2'), (1, '#3f7fd8', '#d5e6ff')):
        for i, (u, y) in enumerate(((1.55, -2.35), (2.65, -2.55), (3.75, -2.70), (1.7, .35), (2.8, .45), (3.8, .30))):
            doll(q*u, y, .12, 1.18, co, hat, '#fff6e6', '#3a2a24', q*.9, 2, i+1)
    f = C(.03, .006, 4)                                          # 청홍 깃발
    for q, co, c2 in ((-1, '#e8504a', '#ffd04a'), (1, '#3f7fd8', '#ffffff')):
        x = q*2.6
        f.add(C.cap((x, 2.2, .1), (x, 2.2, 4.3), .11), '#b8743f')
        for i in range(8):
            u = .12+.20*i
            f.add(C.cap((x+q*u, 2.2+.12*math.sin(i*1.1), 2.55), (x+q*u, 2.2+.12*math.sin(i*1.1), 4.05), .13), co if i % 4 != 2 else c2, .04)
        f.add(C.ell((x, 2.2, 4.42), .19), '#ffd04a', .02)
    f.bake(.030, TOY())
    m = C(.03, .004, 5)                                          # 큰 보름달과 달집
    m.add(C.ell((.1, 4.1, 1.75), (1.35, 1.2, 1.35)), '#ffe48a')
    for x, zz, r in ((-.45, 3.0, .28), (.55, 2.7, .34), (.35, 3.5, .20), (-.55, 3.6, .15)):
        m.dab(C.ell((x, 2.95, zz-.55), (r, .6, r)), '#ffcf5e', .06)
    for i, (x, y, z_, r_) in enumerate(((-1.75, 4.5, 1.75, .34), (-1.25, 4.3, 1.85, .46), (-.60, 4.2, 1.65, .36), (.95, 4.2, 1.65, .36), (1.50, 4.3, 1.85, .46), (2.0, 4.5, 1.70, .32))):
        m.add(C.ell((x, y-.55, z_-1.05), (r_*1.2, r_*.9, r_)), '#fffaf0', .10)
    m.bake(.034, glaze('moon', .40, .4, .2, bump=.03, glow=.18))
    h = C(.05, .016, 6)
    for i in range(11):
        a = 2*pi*i/11
        h.add(C.cap((.95*math.cos(a), 2.7+.8*math.sin(a), .1), (.10*math.cos(a), 2.7+.1*math.sin(a), 2.5), .17, .10), ('#8fb35a', '#c49a4e')[i % 2], .06)
    h.bake(.034, glaze('straw', .70, .12, .2, felt=.4, bump=.5, bscale=14))
    lantern(-4.1, 3.6, .1, 1.2)
    lantern(4.1, 3.6, .1, 1.2)
    bunting(-4.4, 4.4, 1.4, .1, 2.2)
    person(-.1, -3.9, .12, 1.35, 0)


def samcheok_26():
    _station(('#3f8fd0', '#fff3dc'), '#2f7fd0')


# ------------------------------------------------------------------ 공주
def firework(x, y, z, r=.7, cols=('#ff6f8f', '#ffd04a', '#7fd0ff')):
    g = C(.02, .003, 4)
    for i in range(12):
        a = 2*pi*i/12
        R = r*(1 if i % 2 else .72)
        g.add(C.cap((x+.22*r*math.cos(a), y, z+.22*r*math.sin(a)), (x+R*math.cos(a), y, z+R*math.sin(a)), .035, .075), cols[i % 3])
        g.add(C.ell((x+R*1.12*math.cos(a), y, z+R*1.12*math.sin(a)), .085), cols[(i+1) % 3], .01)
    g.add(C.ell((x, y, z), .13), '#fff6c8', .01)
    g.bake(.026, glaze('spark', .3, .6, .1, bump=0, glow=.8, dirt=0))


def gongju_0():
    from cities.gongju import chestnut
    zf = startyard()
    cityhall(((-2.3, 2.7, 1.5, .95, 2.2, 3, 4), (2.3, 2.7, 1.5, .95, 2.2, 3, 4), (0, 2.6, 1.2, 1.05, 3.3, 4, 3)), zf, wall='#fbefd9')
    porch(0, 1.25, .15, 1.15)
    chestnut(3.35, -.55, zf(3.35, -.55), 1.12)
    chestnut(-3.75, .30, zf(-3.75, .30), .92)
    grove([(-4.3, 3.7, .1, 1.4), (4.3, 3.7, .1, 1.4)], GREEN, 3)
    person(1.6, -2.4, zf(1.6, -2.4), 1.35, 1)
    person(-1.2, -3.4, zf(-1.2, -3.4), 1.35, 3)


def gongju_9():
    """미르섬: 금강 위 꽃섬."""
    I = oval(.3, 1.0, 3.35, 2.35)
    zf = ground(water=lambda x, y: -I(x, y), sea='river', top=.5, round_=.7, foam=.32, way=trail([(.2, -1.6), (.4, .2), (-.6, 1.6), (.8, 3.4)], .38))
    from cities.more import puffs as pf
    rr = random.Random(4)
    for k, (cx, cy, rx, ry, cs) in enumerate(((-1.7, .5, 1.0, .9, ('#ff8fc0', '#ffb0d4', '#f56fa8')), (1.9, 1.0, 1.1, 1.0, ('#ffffff', '#ffd4e4', '#ff9dbd')), (-.6, 2.5, 1.3, .55, ('#ffd04a', '#ffe07a', '#ffb53d')), (2.0, 2.5, .8, .45, ('#e86aa4', '#ff9dc8', '#d9508f')))):
        pts = [(cx+rx*math.sqrt(q)*math.cos(i*2.4), cy+ry*math.sqrt(q)*math.sin(i*2.4)) for i, q in enumerate(LIN(.03, 1, 15))]
        pf([(x, y, zf(x, y)) for x, y in pts], k+2, cs, '#58a84f', .16)
    willow(-2.9, 1.6, zf(-2.9, 1.6), 3.3, 3)
    willow(3.0, .2, zf(3.0, .2), 2.8, 5)
    from cities.more import boatman
    beamway([(.2, -1.4, .55), (.0, -2.4, .42), (-.2, -3.6, .42), (-.4, -5.0, .55)], .46, '#c98a55', '#fff3e0', 0, 0, True)
    person(.4, .1, zf(.4, .1), 1.3, 1)
    boatman(-2.8, -2.7, .0, 1.05, .2, 0)
    crests([(3.4, -2.4, .45), (2.0, -3.6, .45), (-3.8, -.8, .4), (3.9, 3.6, .4), (-3.7, 3.9, .4)], 3)


def gongju_17():
    """백제문화제: 황포돛배와 등불, 왕의 행차."""
    zf = ground(water=area([(-5.6, -1.9), (-2.4, -2.2), (.8, -1.8), (5.6, -2.1), (5.6, -5.6), (-5.6, -5.6)]), sea='river', foam=.3, waves=.7, tone='spring', way=lambda x, y: np.abs(y+.35)-.85)
    rampart(-4.6, 4.6, 2.9, .1, 1.7, .6, (0, .85, 1.35), 4)
    hall(0, 2.95, 1.8, 1.05, .45, .75, 3, (.42, .40, .66, .70, .26), 4, base=False, open_=True, tile='#4f6b78')
    ship(-2.2, -3.4, .0, 1.35, .08)
    ship(2.4, -3.7, .0, 1.05, -.1, '#ffc93c')

    def palanquin():                                             # 왕이 탄 가마
        g = C(.03, .005, 3)
        g.add(C.brick((0, 0, .72), (.52, .46, .10), .08), '#c8453c')
        for a in (-1, 1):
            g.add(C.cap((-1.15, a*.40, .66), (1.15, a*.40, .66), .06), '#8d5a34', .01)
            for b in (-1, 1):
                g.add(C.cap((a*.42, b*.36, .8), (a*.42, b*.36, 1.85), .06), '#ffc93c', .01)
        g.add(C.brick((0, 0, 1.95), (.66, .60, .08), .07), '#c8453c', .02)
        g.add(C.spun((0, 0, 2.02), [(0, .55), (.16, .36), (.32, .10), (.44, .06)]), '#ffc93c', .02)
        g.bake(.026, TOY())
        doll(0, 0, .78, .86, '#6f4fae', '#ffc93c', '#ffd25c', '#3a2a24', 0, 0, 1)
    wrap(palanquin, .1, -.35, .10, 0, 1.25)
    for x, k in ((-1.75, 0), (-1.35, 1), (1.6, 0), (2.0, 1)):
        doll(x, -.35+.28*(1 if k else -1), zf(x, -.3), 1.15, ('#3f7fb0', '#c8453c')[k], '#4b5563', '#ffb53d', '#3a2a24', 0, 0, k+1)
    flags([(-3.9, .4, .1), (-3.0, 1.2, .1), (3.1, 1.2, .1), (4.0, .4, .1)], ('#ffc93c', '#e8504a', '#4f94d0'), 2.7)
    l, f = C(.02, .004, 5), C(.01, .002, 6)
    for i, (x, y) in enumerate(((-4.1, -2.9), (-.2, -2.9), (.3, -4.3), (-.9, -4.4), (4.1, -3.0), (-3.8, -4.6))):
        l.add(C.ell((x, y, .06), (.30, .28, .09)), ('#ff8fb0', '#ffc247', '#8fd0a0')[i % 3])
        f.add(C.ell((x, y, .28), (.14, .13, .20)), '#ffd36a')
    l.bake(.026, TOY())
    f.bake(.026, glaze('lampglow', .2, .8, .1, bump=0, glow=1.6, dirt=0))
    firework(-2.9, 2.0, 3.0, .62)
    firework(3.0, 2.0, 3.1, .66, ('#7fd0ff', '#ffffff', '#ff8fd0'))


def gongju_26():
    _station(('#5f7f8c', '#fff3dc'), '#c8453c')


# ------------------------------------------------------------------ 보령
def boryeong_0():
    zf = startyard()
    cityhall(((-2.1, 2.6, 1.7, 1.0, 2.0, 2, 4), (1.9, 2.6, 1.5, 1.0, 2.6, 3, 4), (-.1, 2.5, .95, 1.1, 3.5, 4, 2)), zf, wall='#f7f0e4', glass='#8fd0e4')
    porch(-.1, 1.1, .15, 1.15)
    scallop(3.15, -.75, zf(3.15, -.75), 1.05)
    boat(-3.4, .55, zf(-3.4, .55)+.10, 1.0, .2)
    grove([(-4.3, 3.7, .1, 1.4), (4.3, 3.7, .1, 1.4)], GREEN, 3)
    person(1.6, -2.4, zf(1.6, -2.4), 1.35, 1)
    person(-1.2, -3.4, zf(-1.2, -3.4), 1.35, 3)


def boryeong_9():
    """원산도: 모래 고운 섬과 바다를 건너는 다리."""
    zf = isle(4, (2.9, 2.1), ('#c6b3a0', '#ab998a', '#d9c8b4'), .9)
    g = C(.16, .03, 4)
    for i, (x, y, rx, h) in enumerate(((-.9, 1.6, 1.3, 1.5), (.7, 1.8, 1.4, 2.0), (1.6, 1.3, .9, 1.2))):
        g.add(C.ell((x, y, .7), (rx, .85, h)), ('#6fae50', '#5c9c48', '#86bf5c')[i])
    g.bake(.044, glaze('turf', .62, .12, .18, felt=.5, bump=.45, bscale=15))
    pines([(-.9, 1.7, 2.1, 1.6), (.5, 1.9, 2.6, 1.7), (1.5, 1.4, 1.8, 1.5)], 4)
    for x, c, rf in ((-1.5, '#fff1d8', '#e8604c'), (-.5, '#ffe3bd', '#3f7fc8')):
        k = C(.04, .008, 3)
        k.add(C.brick((x, .25, zf(x, .25)+.38), (.40, .36, .40), .14), c)
        k.bake(.034, TOY())
        gable(x, .25, zf(x, .25)+.72, .42, .40, .38, rf)
    beamway([(1.9, .4, 1.2), (3.0, -.3, 1.45), (4.1, -.9, 1.45), (5.2, -1.3, 1.45)], .42, '#d9cbb8', '#fff3e0', 1.0, 0, False)
    parasol(.6, -.55, zf(.6, -.55), .95)
    person(1.3, -.45, zf(1.3, -.45), 1.25, 1)
    boat(-2.6, -2.9, -.02, 1.35, .15)


def boryeong_17():
    """보령머드축제: 진흙 수영장과 미끄럼틀."""
    zf = ground(tone='sand', top=.3)

    def pal(x, y, r, c):                                         # 진흙이 찬 튜브 수영장
        g = C(.05, .006, 3)
        for i in range(24):
            a = 2*pi*i/24
            g.add(C.ell((x+r*math.cos(a), y+r*.82*math.sin(a), .52), (.30, .30, .34)), c[i//3 % 2], .06)
        g.bake(.034, TOY())
        m = C(.06, .02, 4)
        m.add(C.ell((x, y, .42), (r*.96, r*.80, .16)), '#a08670')
        for i in range(9):
            a = i*2.4
            m.add(C.ell((x+r*.6*math.sqrt(i/9)*math.cos(a), y+r*.5*math.sqrt(i/9)*math.sin(a), .54), (.24, .22, .07)), '#b89c84', .06)
        m.bake(.034, glaze('mud', .16, .9, .1, bump=.10, bscale=5))
    pal(-1.3, -1.5, 2.0, ('#ff6f8f', '#fff3dc'))
    pal(2.9, -2.7, 1.25, ('#4fb7e0', '#ffc93c'))
    g = C(.06, .008, 4)                                          # 큰 미끄럼틀
    for q in (-.85, .85):
        g.add(C.rope([(2.2+q, 3.2, 3.2), (2.2+q, 2.2, 2.6), (2.2+q, .9, 1.25), (2.2+q, -.1, .65)], .25), '#ffc93c')
    for q in (-.5, -.17, .17, .5):
        g.add(C.rope([(2.2+q, 3.2, 2.95), (2.2+q, 2.2, 2.35), (2.2+q, .9, 1.0), (2.2+q, -.1, .45)], .20), '#4fb7e0', .05)
    g.add(C.brick((2.2, 3.5, 1.55), (1.15, .42, 1.45), .32), '#ff6f8f', .05)
    for q in (-1, 1):
        g.add(C.ell((2.2+q*.95, 3.4, 3.35), .32), '#ffc93c', .03)
    g.bake(.038, TOY())
    for i, (x, y, z, k, w, c, h) in enumerate(((-2.2, -1.2, .46, 1.25, 2, '#ff6f8f', '#ffd04a'), (-1.2, -1.95, .46, 1.3, 2, '#4fb7e0', '#ff8a5c'), (-.4, -1.0, .46, 1.2, 1, '#ffb53d', '#7fd0c4'),
                                                 (2.7, -2.6, .46, 1.15, 2, '#7fd08a', '#ff8fb0'), (2.2, 1.3, 1.35, 1.15, 2, '#a878e8', '#ffd04a'))):
        muddy(x, y, z, k, c, h, w, i+1)
    for q, c in ((-3.4, ('#ff6f8f', '#fff3dc')), (-1.4, ('#4f94d0', '#fff3dc'))):
        parasol(q, 2.5, zf(q, 2.5), 1.15, c)
    person(-2.5, 1.2, zf(-2.5, 1.2), 1.3, 1)
    bunting(-4.4, .4, 3.5, .2, 2.1)
    firework(-2.6, 2.6, 3.1, .62)


def boryeong_26():
    _station(('#2f9f98', '#fff3dc'), '#3f8fd0')


# ------------------------------------------------------------------ 아산
def asan_0():
    from cities.asan import ginkgo
    zf = startyard()
    cityhall(((-2.2, 2.6, 1.6, 1.0, 2.1, 2, 4), (2.0, 2.6, 1.5, 1.0, 1.8, 2, 4), (0, 2.6, 1.15, 1.1, 2.9, 4, 3)), zf, wall='#f4e6d0', glass='#8fd0e4')
    porch(0, 1.2, .15, 1.2)
    ginkgo([(-3.9, .3, zf(-3.9, .3), 2.6), (3.9, .3, zf(3.9, .3), 2.6)], 3)
    grove([(-4.2, 4.2, .1, 1.4), (4.2, 4.2, .1, 1.4)], GREEN, 3)
    person(1.6, -2.4, zf(1.6, -2.4), 1.35, 1)
    person(-1.2, -3.4, zf(-1.2, -3.4), 1.35, 3)


def asan_9():
    """신정호: 연꽃과 음악 분수가 있는 호수의 섬."""
    zf = isle(4, (2.35, 1.7), ('#c6b3a0', '#ab998a', '#d9c8b4'), .9, 'pond')
    pavilion(-.55, 1.35, zf(-.55, 1.35)-.05, 1.15, 6)
    willow(1.35, 1.55, zf(1.35, 1.55), 2.9, 3)
    beamway([(.45, -.4, 1.05), (.75, -1.6, .75), (1.05, -3.0, .70), (1.35, -4.8, .70)], .50, '#c98a55', '#fff3e0', 1.0, 0, True)
    person(-1.35, .35, zf(-1.35, .35), 1.3, 1)
    for x, y, c in ((-3.5, -2.2, ('#ff8fb0', '#ffb3c8')), (-2.4, -3.1, ('#fff3f0', '#ffd9e2')), (-3.4, -3.8, ('#ff8fb0', '#ffb3c8'))):
        lotus(x, y, .06, .72, c)
    pads([(-2.6, -2.2, .30), (-1.6, -3.7, .30), (-4.1, -3.0, .28), (-2.6, -4.2, .28)])
    f = C(.05, .008, 4)                                          # 음악 분수
    for k, (x, y, h) in enumerate(((3.0, -1.7, 1.5), (3.6, -2.6, 1.9), (3.1, -3.6, 1.5))):
        for i in range(6):
            a = 2*pi*i/6
            f.add(C.rope([(x+.42*t*math.cos(a), y+.36*t*math.sin(a), .1+h*4*(.14+.72*t)*(1-(.14+.72*t))) for t in LIN(0, 1, 6)], [.05, .06, .065, .07, .075, .08]), ('#ffffff', '#cfeff5')[i % 2])
        f.add(C.cap((x, y, .1), (x, y, h+.25), .08, .06), '#ffffff')
    f.bake(.026, glaze('cream', .32, .6, .3, bump=.05))


def asan_17():
    """성웅 이순신축제: 거북선 행렬."""
    from cities.asan import turtleship
    from cities.more import lanterns as lan
    zf = ground(way=lambda x, y: np.abs(y+1.1)-1.7)
    rampart(-4.6, 4.6, 3.3, .1, 1.7, .7, (0, .75, 1.35), 3)
    turtleship(-.35, -1.0, .42, 1.42, 0)
    w = C(.03, .006, 4)                                          # 거북선을 얹은 수레
    w.add(C.brick((-.35, -1.0, .52), (2.1, .82, .12), .08), '#e8604c')
    for u in (-1.7, -.35, 1.0):
        for v in (-.86, .86):
            w.add(C.cap((u, -1.0+v-.06, .38), (u, -1.0+v+.06, .38), .26), '#8d5a34', .01)
            w.dab(C.ell((u, -1.0+v*1.12, .38), (.10, .08, .10)), '#ffc93c', .01)
    w.bake(.030, TOY())
    for x, y, k in ((3.35, -.7, 1), (3.55, -1.75, 2), (-3.6, -.7, 1), (-3.7, -1.75, 2)):
        doll(x, y, zf(x, y), 1.35, ('#3f6fb0', '#c8453c')[k-1], '#4b5563', '#ffc93c', '#3a2a24', 0, k % 2, k)
    flags([(-4.2, 1.2, .15), (-2.4, 1.2, .15), (2.4, 1.2, .15), (4.2, 1.2, .15)], ('#e8504a', '#ffc93c', '#4f94d0'), 2.6)
    person(-1.6, -3.7, zf(-1.6, -3.7), 1.35, 1)
    person(.3, -3.9, zf(.3, -3.9), 1.35, 3)
    person(2.0, -3.6, zf(2.0, -3.6), 1.35, 0)
    firework(-2.4, 2.2, 3.2, .70)
    firework(2.5, 2.1, 3.3, .70, ('#7fd0ff', '#fffaf2', '#ff8fb0'))


def asan_26():
    _station(('#5a7590', '#fff3dc'), '#8f6ac0')


# ------------------------------------------------------------------ 논산
def nonsan_0():
    from cities.nonsan import berry
    zf = startyard()
    cityhall(((-2.2, 2.6, 1.6, 1.0, 2.0, 2, 4), (2.1, 2.6, 1.5, 1.0, 2.3, 3, 4), (0, 2.5, 1.0, 1.1, 2.9, 4, 2)), zf, wall='#f7e6d6', glass='#8fd0e4', roof='#4d6f92')
    porch(0, 1.1, .15, 1.15)
    berry(3.1, -.55, zf(3.1, -.55), 1.25, .2)
    berry(-3.9, .55, zf(-3.9, .55), .85, .2)
    person(1.6, -2.4, zf(1.6, -2.4), 1.35, 1)
    person(-1.2, -3.4, zf(-1.2, -3.4), 1.35, 3)


def nonsan_9():
    """탑정호: 호수 위 출렁다리."""
    zf = isle(4, (2.1, 1.55), ('#c6b3a0', '#ab998a', '#d9c8b4'), 1.4, 'pond')
    pines([(-1.1, 2.0, zf(-1.1, 2.0), 2.3), (1.2, 2.1, zf(1.2, 2.1), 2.2)], 4)
    tree(.15, 2.3, zf(.15, 2.3), 2.5, GREEN, 5)
    X = LIN(-4.8, 4.8, 25)                                       # 출렁다리
    sag = lambda x: .85+.30*(x/4.8)**2
    d = C(.02, .008, 3)
    for i, x in enumerate(X):
        d.add(C.brick((x, -1.6, sag(x)), (.17, .46, .06), .04), ('#c98a55', '#d99a64')[i % 2])
    d.bake(.028, WOOD())
    c = C(.02, .004, 4)
    for x in (-3.0, 3.0):                                        # 흰 주탑
        for q in (-1, 1):
            c.add(C.cap((x, -1.6+q*.62, .0), (x, -1.6+q*.40, 3.9), .15, .11), '#fffaf2')
        for z in (1.0, 2.6, 3.8):
            c.add(C.cap((x, -2.1, z), (x, -1.1, z), .09), '#fffaf2', .02)
        c.add(C.ell((x, -1.6, 4.05), .14), '#ffd04a', .01)
    for q in (-1, 1):
        y = -1.6+q*.46
        T = [(x, y, 1.45+2.35*(x/3.0)**2) for x in LIN(-3.0, 3.0, 17)]
        c.add(C.rope([(-4.8, y, sag(4.8)+.45)]+T+[(4.8, y, sag(4.8)+.45)], .05), '#ff8a5c')
        for x, _, z in T[1:-1]:
            c.add(C.cap((x, y, sag(x)), (x, y, z), .022), '#fff3dc', .003)
    c.bake(.026, TOY())
    person(-.9, -1.6, sag(-.9)+.06, 1.3, 1)
    person(1.2, -1.6, sag(1.2)+.06, 1.25, 0)
    boat(-2.6, -3.7, -.02, 1.25, .15, '#ffc93c')
    crests([(2.6, -3.6, .4), (.4, -4.2, .4), (-3.9, 3.6, .4), (3.7, 3.7, .4)], 3)


def nonsan_17():
    """논산딸기축제: 딸기 탑과 비닐집."""
    from cities.nonsan import berry
    zf = ground(way=lambda x, y: np.maximum(np.abs(x)-4.7, np.abs(y+2.2)-1.6))
    glasshouse(-2.35, 2.5, .15, 1.75, 1.55, .85, '#cdeef0', '#fff8ee', 6, 'y', 1.0)
    glasshouse(2.35, 2.5, .15, 1.75, 1.55, .85, '#cdeef0', '#fff8ee', 6, 'y', 1.0)
    g = C(.05, .008, 3)                                          # 삼단 딸기 케이크
    for r, z0, h, c in ((1.65, .15, .62, '#ffd9e2'), (1.18, .77, .55, '#fffaf2'), (.74, 1.32, .50, '#ffd9e2')):
        g.add(C.spun((0, -1.0, z0), [(0, r), (h*.88, r), (h, r*.95)]), c, .02)
        for i in range(int(r*13)):
            a = 2*pi*i/int(r*13)
            g.add(C.ell((r*math.cos(a), -1.0+r*math.sin(a), z0+h), (.15, .15, .13)), '#fffaf2', .03)
    g.bake(.034, SILK())
    for r, z, n, s in ((1.40, .80, 9, .42), (.94, 1.34, 6, .40)):
        for i in range(n):
            a = 2*pi*i/n+.2
            berry(r*math.cos(a), -1.0+r*math.sin(a), z, s, a)
    berry(0, -1.0, 1.82, 1.05, .2)
    person(-2.6, -1.9, zf(-2.6, -1.9), 1.4, 1)
    person(2.6, -1.9, zf(2.6, -1.9), 1.4, 0)
    doll(-1.4, -3.7, zf(-1.4, -3.7), 1.2, '#ff8fb0', '#e8323a', '#4f94d0', '#3a2a24', 0, 2, 2)
    doll(1.4, -3.7, zf(1.4, -3.7), 1.2, '#ffb53d', '#e8323a', '#ff8fb0', '#3a2a24', 0, 2, 3)
    bunting(-4.4, 4.4, .35, .2, 3.0, .6)
    firework(-3.1, 3.2, 2.9, .62)
    firework(3.2, 3.2, 3.0, .62, ('#7fd0ff', '#ffd04a', '#ff8fb0'))


def nonsan_26():
    _station(('#e8604c', '#fff3dc'), '#3f6fc4')


# ------------------------------------------------------------------ 계룡
def gyeryong_0():
    zf = startyard()
    cityhall(((-2.3, 2.6, 1.6, 1.0, 1.8, 2, 4), (2.3, 2.6, 1.6, 1.0, 1.8, 2, 4), (0, 2.6, 1.25, 1.1, 2.6, 3, 3)), zf, wall='#eef0ea', glass='#8fd0e4')
    from cities.gyeryong import dragon
    statue(lambda: dragon(.15, 0, .10, .62), 3.1, -.65, zf(3.1, -.65), 1.0, 0, .95, .30)
    porch(0, 1.2, .15, 1.2)
    pines([(-4.2, .9, zf(-4.2, .9), 2.2), (4.2, .9, zf(4.2, .9), 2.2)], 4)
    grove([(-4.2, 4.2, .1, 1.4), (4.2, 4.2, .1, 1.4)], GREEN, 3)
    person(1.6, -2.4, zf(1.6, -2.4), 1.35, 1)
    person(-1.2, -3.4, zf(-1.2, -3.4), 1.35, 3)


def gyeryong_9():
    """입암저수지: 메타세쿼이아가 비치는 물가."""
    from cities.more import meta
    zf = isle(4, (2.7, 1.55), ('#c6b3a0', '#ab998a', '#d9c8b4'), 1.7, 'pond')
    meta([(x, 2.2+.25*(i % 2), zf(x, 2.2), 3.7+.3*(i % 2)) for i, x in enumerate((-1.9, -.95, 0, .95, 1.9))], 3)
    beamway([(-4.9, -1.2, .62), (-3.0, -1.9, .66), (-.6, -2.2, .66), (1.9, -1.9, .66), (4.9, -1.2, .62)], .52, '#c98a55', '#fff3e0', 1.0, 0, True)
    person(-1.6, -2.05, .78, 1.35, 1)
    person(.9, -2.05, .78, 1.3, 0)
    bench(.1, .85, zf(.1, .85), 1.0, 0)
    d = C(.04, .004, 3)
    for x, y in ((-2.6, -3.6), (-1.7, -3.9), (2.9, -3.4)):
        d.add(C.ell((x, y, .12), (.30, .20, .17)), '#fffaf2')
        d.add(C.ell((x+.22, y, .40), .14), '#fffaf2', .04)
        d.add(C.ell((x+.38, y, .39), (.09, .05, .035)), '#ff9a3a', .01)
    d.bake(.022, TOY())
    pads([(3.6, -2.7, .30), (4.0, .9, .28), (-3.9, .6, .30), (.6, -3.8, .28)])
    lotus(3.7, .1, .06, .60)
    lotus(-3.6, -.3, .06, .55, ('#fff3f0', '#ffd9e2'))


def gyeryong_17():
    """계룡군문화축제: 군악대와 색연기 비행."""
    from cities.gyeryong import jet
    zf = ground(pave=lambda x, y: np.abs(y+1.2)-1.9, pave_col=('#a9a49c', '#bab4aa', '#9a958e', '#c9c2b6'))
    block(0, 3.4, .15, 2.6, .8, 1.25, '#eef0ea', '#fffaf0', 1, 5, '#8fd0e4', seed=3, door=True, lit=.4)
    a = C(.04, .008, 3)                                          # 풍선 아치
    for i in range(23):
        t = pi*i/22
        a.add(C.ell((3.6*math.cos(t), 1.75, .4+3.0*math.sin(t)), (.31, .29, .31)), ('#e8504a', '#fffaf2', '#3f7fc8', '#ffd04a')[i % 4], .01)
    a.bake(.030, TOY())
    BAND = (('#d8372f', '#fffaf2'), ('#fffaf2', '#2f5fae'))
    for j, y in enumerate((-.35, -1.75)):                        # 군악대
        for i, x in enumerate((-3.0, -1.5, 0, 1.5, 3.0)):
            c = BAND[(i+j) % 2]
            doll(x, y, .22, 1.35, c[0], c[1], '#ffd04a', '#3a2a24', 0, 0, i+j+1)
    g = C(.02, .004, 3)
    for i, x in enumerate((-3.0, 0, 3.0)):                       # 북과 나팔
        g.add(C.cap((x, -2.35, .72), (x, -2.12, .72), .34), '#fffaf2')
        g.add(C.hoop((x, -2.34, .72), .34, .05, (pi/2, 0, 0)), '#e8504a', .01)
        g.add(C.hoop((x, -2.12, .72), .34, .05, (pi/2, 0, 0)), '#e8504a', .01)
    for x in (-1.5, 1.5):
        g.add(C.rope([(x, -2.05, 1.05), (x, -2.55, 1.08), (x, -2.85, 1.10)], [.045, .055, .16]), '#ffc93c', .01)
    g.bake(.022, GOLDEN())
    for i, (x, y, z, c) in enumerate(((-1.5, 3.0, 2.65, '#ff7f7a'), (.9, 3.2, 2.95, '#fffaf2'), (3.2, 3.0, 2.75, '#7fb8f0'))):
        jet(x, y, z, .62, -.10, '#4b6a9a')
        k = C(.08, .012, 4+i)
        for q in range(7):
            k.add(C.ell((x-1.15-.30*q, y+.03*q, z-.06*q), (.18+.018*q,)*3), c)
        k.bake(.032, glaze('cream', .32, .6, .3, bump=.05))
    person(-2.2, -4.0, zf(-2.2, -4.0), 1.35, 1)
    person(2.2, -4.0, zf(2.2, -4.0), 1.35, 3)


def gyeryong_26():
    _station(('#4f9f6a', '#fff3dc'), '#3f6fc4')


# ------------------------------------------------------------------ 구덩이
def pit(fn, deep=4.3):
    """무인도에 갇혔을 때의 깊은 구덩이. 섬은 그대로 바닥에 내려앉고 둘레를 돌벽으로 두른다."""
    n = {o.name for o in bpy.data.objects}
    fn()
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name not in n and o.type == 'MESH':
            o.matrix_world = Matrix.Translation((0, .55, -deep)) @ o.matrix_world
    g = C(.03, .018, 3)
    rr = random.Random(4)
    cs = ('#b3a896', '#9f9484', '#c6bba8', '#8d8476')
    rows, h = 7, (deep+.35)/7
    X, Y = 4.62, 4.72
    for j in range(rows):
        z = -deep-.15+h*(j+.5)
        for i in range(11):                                      # 뒷벽
            x = -X+.45+(2*X-.9)*(i+(.5 if j % 2 else 0))/10.5
            g.add(C.brick((x, Y, z), (.44, .24, h*.50), .13), cs[rr.randrange(4)], .02)
        for i in range(11):                                      # 왼벽, 오른벽
            y = -Y+.45+(2*Y-.9)*(i+(.5 if j % 2 else 0))/10.5
            for q in (-1, 1):
                g.add(C.brick((q*X, y, z), (.24, .44, h*.50), .13), cs[rr.randrange(4)], .02)
        for q in (-1, 1):
            g.add(C.brick((q*(X-.02), Y-.02, z), (.34, .34, h*.52), .14), cs[(j+int(q > 0)) % 4], .02)
    g.bake(.046, STONE())
    m = C(.05, .02, 5)                                           # 벽 틈의 이끼와 풀
    for i in range(26):
        a = rr.random()
        x, y = (rr.uniform(-4, 4), Y-.24) if a < .5 else ((-X+.24) if a < .75 else X-.24, rr.uniform(-2, 4.4))
        z = rr.uniform(-deep*.8, -.3)
        for k in range(3):
            m.add(C.ell((x+rr.uniform(-.2, .2)*(a < .5), y+rr.uniform(-.2, .2)*(a >= .5), z-.13*k), (.20, .16, .15)), GREEN[(i+k) % 3])
    m.bake(.044, LEAF())
    l = C(.02, .008, 6)                                          # 사다리
    for q in (-.38, .38):
        l.add(C.cap((2.3+q, Y-1.0, -deep), (2.6+q, Y-.30, .35), .10), '#c98a4a')
    for k in range(9):
        t = (k+.6)/9
        l.add(C.cap((2.3+.3*t-.42, Y-1.0+.7*t, -deep+(deep+.35)*t), (2.3+.3*t+.42, Y-1.0+.7*t, -deep+(deep+.35)*t), .075), '#e0a660', .01)
    l.bake(.034, WOOD())


def blank():
    """구덩이를 팔 때 쓰는 빈 받침."""
    pool(ALL, 'sea', 0, 1.0)


ALL_NAMES = [f'{c}_{n}' for c in ('dangjin', 'chungnam', 'pyeongtaek', 'seosan', 'suncheon', 'gyeongju', 'busan', 'cheonan', 'seoul', 'daejeon') for n in (0, 9, 17, 26)]+['blank']
