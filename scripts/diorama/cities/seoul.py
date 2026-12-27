"""서울 12곳."""
from parts import *
from parts import stadium as _stadium
from cities.chungnam import slabs_, STEP, WAY
from cities.cheonan import _ball, _cup


def assembly():
    zf = ground(way=WAY(-1.9, .85))
    z = .15
    g = C(.04, .010, 3)
    x, y, w, d, h = 0, 1.6, 3.3, 1.75, 2.6
    g.add(C.brick((x, y, z+.2), (w+.35, d+.35, .24), .16), '#d9cbb8')
    g.add(C.brick((x, y+.1, z+h/2+.3), (w-.25, d-.25, h/2), .12), '#c9b8a2')
    for i in range(9):                                           # 둥근 기둥들
        u = x-w+2*w*i/8
        g.add(C.cap((u, y-d, z+.35), (u, y-d, z+h+.25), .20), '#fbf3e4', .03)
        if i < 8:
            g.dab(C.brick((u+w/8, y-d+.25, z+1.5), (.20, .2, .85), .1), '#ffdf94' if i % 3 else '#8fc0dc', .015)
    for i in range(5):
        v = y-d+2*d*i/4
        g.add(C.cap((x+w, v, z+.35), (x+w, v, z+h+.25), .20), '#fbf3e4', .03)
    g.add(C.brick((x, y, z+h+.42), (w+.30, d+.30, .22), .17), '#fbf3e4', .03)
    g.add(C.spun((x, y, z+h+.5), [(0, 1.85), (.55, 1.80)]), '#efe4d2', .04)
    g.add(C.ell((x, y, z+h+1.0), (1.95, 1.7, 1.75)), '#5fb39a', .03)
    for k in range(12):
        a = 2*pi*k/12
        g.add(C.rope([(x+1.97*math.cos(b)*math.cos(a), y+1.72*math.cos(b)*math.sin(a), z+h+1.0+1.77*math.sin(b)) for b in LIN(0, pi/2, 9)], .055), '#8fd0b8', .03)
    g.add(C.ell((x, y, z+h+2.8), .17), '#ffd04a', .02)
    g.bake(.038, TOY())
    stairs(0, -1.9, -.45, .1, .5, 1.3, n=5)
    grove(on(zf, [(-4.1, 3.4, 1.3), (4.2, 3.3, 1.2), (-4.2, 1.4, 1.0), (4.2, 1.4, 1.0)]), DARK, 3)
    lush(zf, [(-3.0, -1.0, 1.1), (-2.0, -1.4, .8), (2.9, -1.0, 1.1), (2.0, -1.4, .8)], 1, 1)
    taegeuk(2.4, -.9, zf(2.4, -.9), 2.8, 1.2)
    slabs_(zf, STEP[:2])
    deco(zf, 'cherry', 1, skip=('pine',))
    with at(2):
        oldpine(4.0, -1.9, zf(4, -1.9), 2.4, 5, -1)


def banpo():
    pool(ALL, 'river', 0, .8)
    g = C(.03, .008, 3)
    A, B_ = np.array((-4.7, 2.0, 2.5)), np.array((4.7, .7, 2.5))
    f = lambda t: A+(B_-A)*t
    n = np.array((.137, .99, 0))
    for q in (-.75, -.25, .25, .75):
        g.add(C.rope([tuple(f(t)+n*q) for t in LIN(0, 1, 13)], .28), '#d5cfc8' if abs(q) > .5 else '#a5a0aa', .10)
    for q in (-1.02, 1.02):
        g.add(C.rope([tuple(f(t)+n*q+np.array((0, 0, .30))) for t in LIN(0, 1, 13)], .09), '#fff3e0', .02)
        for t in LIN(.02, .98, 15):
            g.add(C.cap(tuple(f(t)+n*q), tuple(f(t)+n*q+np.array((0, 0, .3))), .07), '#fff3e0', .02)
    for i in range(10):
        g.dab(C.brick(tuple(f((i+.5)/10)+np.array((0, 0, .26))), (.22, .05, .1), .04, (0, 0, -.137)), '#ffe08a', .012)
    for t in (.12, .5, .88):
        p = f(t)
        for q in (-.55, .55):
            e = p+n*q
            g.add(C.cap((e[0], e[1], -.2), (e[0], e[1], 2.3), .30, .26), '#d9b48a', .06)
        g.add(C.brick((p[0], p[1], 2.1), (.42, 1.0, .16), .14, (0, 0, -.137)), '#e8c8a0', .04)
    g.bake(.036, TOY())
    w = C(.05, .008, 4)                                          # 무지개 분수
    R = ('#ff6a5f', '#ff9a4a', '#ffd24a', '#8fdc6a', '#4fd0c8', '#5f9ff0', '#9a7ff0', '#f07fd0')
    for i in range(30):
        t = .06+.88*i/29
        p = f(t)-n*1.05
        c = R[int(i*8/30)]
        w.add(C.rope([(p[0], p[1], 2.45), (p[0]-.05, p[1]-.55, 2.35), (p[0]-.10, p[1]-1.0, 1.4), (p[0]-.12, p[1]-1.2, .1)], [.09, .13, .155, .20]), c, .03)
        w.add(C.ell((p[0]-.12, p[1]-1.35, .06), (.22, .2, .13)), '#ffffff', .05)
    w.bake(.034, WET())
    for t, c in ((.2, '#4f94d0'), (.45, '#ffd04a'), (.72, '#ff7a5c')):
        p = f(t)
        wrap(lambda: car(0, 0, 0, .66, 0, c), p[0], p[1]-.35, p[2]+.24, -.137)
    crests([(-3.4, 3.6, .5), (.4, 3.8, .5), (2.8, 3.3, .45), (-1.6, -2.4, .5), (2.4, -2.6, .5)])
    ship(-2.9, -1.9, .02, 1.35, .1)
    with at(1):
        yacht([(1.4, -2.4, 1.15, '#fffaf2')])
        flock([(-3.4, .6, 4.2), (-2.6, .2, 3.8)])
    with at(2):
        yacht([(3.4, -2.0, 1.0, '#ffd04a')])
        d = C(.05, .006, 5)                                      # 오리배
        d.add(C.ell((.2, -3.7, .22), (.62, .42, .30)), '#fffaf2')
        d.add(C.rope([(-.25, -3.7, .4), (-.4, -3.7, .85), (-.35, -3.7, 1.1)], [.2, .14, .2]), '#fffaf2')
        d.add(C.cap((-.5, -3.7, 1.08), (-.72, -3.7, 1.02), .08, .05), '#ff9a3a', .01)
        d.bake(.030, TOY())
    with at(3):
        boat(-.9, -3.4, -.02, 1.1, .1)
        buoys([(1.4+.55*i, -3.9+.12*math.sin(i*1.4)) for i in range(5)])
        flock([(1.2, .0, 4.2), (2.0, -.4, 3.8)])


def botanic():
    zf = ground(way=WAY(-1.6, .7))
    x, y, Z, R = 0, 1.4, 2.9, 3.35
    g = C(.05, .008, 3)                                          # 꽃잎 접시 지붕
    k = 11
    for i in range(k):
        a = 2*pi*i/k-pi/2
        u, v = math.cos(a), math.sin(a)*.86
        g.add(C.ell((x+R*.66*u, y+R*.66*v, Z+.55), (R*.40, R*.27, .17), (0, -.30, a)), '#a5dcd0', .06)
        g.add(C.rope([(x+R*.2*u, y+R*.2*v, Z+.22), (x+R*.62*u, y+R*.62*v, Z+.62), (x+R*1.06*u, y+R*1.06*v, Z+1.12)], [.10, .11, .12]), '#fff8ee', .03)
        b = a+pi/k
        p, q = math.cos(b), math.sin(b)*.86
        A = np.array((x+R*.80*p, y+R*.80*q, Z+.72))
        T = np.array((x+R*1.06*u, y+R*1.06*v, Z+1.12))
        c = a+2*pi/k
        T2 = np.array((x+R*1.06*math.cos(c), y+R*1.06*math.sin(c)*.86, Z+1.12))
        g.add(C.rope([tuple(T), tuple((T+A)/2+np.array((R*.05*u, R*.05*v, .02))), tuple(A), tuple((T2+A)/2+np.array((R*.05*math.cos(c), R*.05*math.sin(c), .02))), tuple(T2)], .13), '#fff8ee', .03)
        if math.sin(a) < .5:                                     # 나무 같은 기둥
            g.add(C.rope([(x+R*.62*u, y+R*.62*v, .1), (x+R*.60*u, y+R*.60*v, 1.6), (x+R*.78*u, y+R*.78*v, Z+.72)], [.17, .12, .11]), '#fff8ee', .03)
    g.add(C.ell((x, y, Z+.28), (R*.34, R*.30, .16)), '#d5f0e4', .06)
    g.add(C.hoop((x, y, Z+.36), R*.30, .10, squash=.86), '#fff8ee', .02)
    g.bake(.036, TOY())
    w = C(.03, .006, 4)
    w.add(C.spun((x, y, .1), [(0, R*.60), (Z*.9, R*.60)]), '#8fcfc0')
    for i in range(24):
        a = 2*pi*i/24
        w.add(C.cap((x+R*.605*math.cos(a), y+R*.605*math.sin(a), .1), (x+R*.605*math.cos(a), y+R*.605*math.sin(a), Z*.95), .05), '#e4f6f0', .01)
    w.add(C.brick((0, y-R*.62, .85), (.55, .2, .7), .3), '#ffe08a', .02)
    w.bake(.036, GLASS())
    lush(zf, [(-2.6, -1.0, 1.0), (-1.6, -1.4, .8), (2.5, -1.0, 1.0), (1.6, -1.4, .8), (-3.8, .2, 1.1), (3.8, .2, 1.1), (-3.6, 3.4, 1.2), (3.7, 3.4, 1.2)], 1, 1)
    slabs_(zf)
    deco(zf, 'cherry', 1, skip=('pine', 'lamp'))
    with at(2):
        fountain(3.0, -2.8, zf(3, -2.8), .8)
    with at(3):
        bench(-2.4, -3.0, zf(-2.4, -3), 1.05)


def bukchon():
    S_ = trail([(1.4, -5.2), (1.3, -3.0), (1.8, -.6), (2.2, 1.6), (1.6, 4.6)], .8)
    zf = ground(pave=S_, brick=(.6, .5), hills=lambda x, y: 1.7*np.clip((y+2.2)/6.4, 0, 1.1))
    for i, (x, y, w) in enumerate(((-1.6, -.9, 1.9), (-1.4, 1.6, 1.85), (-1.0, 3.9, 1.7))):
        hall(x, y, zf(x, y-.8)-.1, w, .72, 1.6, 4, (.55, .5, 1.05, w*.65, .4), 4+i, False)
    hall(3.7, 2.9, zf(3.7, 2.9)-.1, .8, .72, 1.4, 2, (.45, .5, .95, .5, .34), 8, False)
    fence([(-3.9, -2.1), (-1.8, -2.35), (.3, -2.2), (.75, -.9), (1.0, 1.0)], zf, .95)
    fence([(2.6, -2.0), (2.9, -.6), (3.3, 1.2)], zf, .95)
    d = C(.03, .008, 3)                                          # 나무 대문
    d.add(C.brick((-1.6, -2.45, zf(-1.6, -2.45)+.75), (.62, .16, .72), .12), '#c98048')
    for q in (-1, 1):
        d.add(C.ell((-1.6+q*.12, -2.65, zf(-1.6, -2.45)+.75), .07), '#ffd04a', .01)
    d.dab(C.cap((-1.6, -2.7, 0), (-1.6, -2.7, 2), .03), '#8d5533', .01)
    d.bake(.030, WOOD())
    cherry(-3.9, -.8, zf(-3.9, -.8), 3.3, 3)
    cherry(3.6, .2, zf(3.6, .2), 2.6, 5)
    grove(on(zf, [(3.9, 4.0, 1.2), (-3.6, 3.6, 1.4), (-3.9, 1.6, 1.1)]), GREEN, 3)
    lush(zf, [(3.4, -1.8, .9), (-3.0, -2.9, .7), (.2, -2.9, .6)], 1, 1)
    with at(1):
        person(1.4, -2.3, zf(1.4, -2.3), 1.3, 1)
        person(1.9, .5, zf(1.9, .5), 1.2, 0)
    deco(zf, 'cherry', 1, skip=('pine',), first=(2.5, -4.2))
    with at(2):
        hall(3.4, -3.2, .1, .62, .34, .95, 1, (.42, .42, .6, .4, .22), 6, False, steps=1)


def bukhansan():
    zf = ground(tone='deep', way=trail([(0, -5.2), (.1, -3.6), (.9, -2.4), (.4, -1.4)], .45), hills=lambda x, y: 1.3*np.clip((y+1.0)/3.4, 0, 1))
    c = ('#dcd2c6', '#c9bdb1', '#ece3d8')
    crag(.2, 2.3, .1, 2.9, 1.4, 9.6, 26, 3, c, None, (.2, .1), .95, .86)
    crag(-2.6, 1.9, .1, 1.5, 1.0, 5.4, 12, 5, c, '#7fae52', (.1, 0), 1.0, .70)
    crag(2.9, 2.0, .1, 1.4, 1.0, 5.8, 12, 7, c, '#7fae52', (0, 0), 1.0, .70)
    pines([(x, y, zf(x, y), h) for x, y, h in ((-1.6, .7, 2.1), (-.3, .5, 1.9), (1.3, .5, 2.2), (2.5, .6, 1.9), (-3.2, .5, 1.9))], 3)
    g = C(.03, .014, 4)                                          # 산성
    rr = random.Random(3)
    for i in range(17):
        x = -3.9+.48*i
        for j in range(2):
            g.add(C.ell((x+.12*j, -.3+.15*math.sin(x), zf(x, -.3)+.15+.32*j), (.27, .24, .2)), ('#d6c8b2', '#c2b49e', '#e4d8c4')[rr.randrange(3)])
        if i % 2:
            g.add(C.brick((x, -.3+.15*math.sin(x), zf(x, -.3)+.80), (.18, .2, .17), .1), '#e4d8c4', .02)
    g.bake(.038, STONE())
    for x, y, h, k in ((-3.8, -.9, 2.6, 2), (-2.4, -1.1, 2.3, 3), (2.3, -1.1, 2.3, 4), (3.8, -.8, 2.6, 5), (-4.1, 1.4, 2.4, 6), (4.1, 1.3, 2.4, 7)):
        tree(x, y, zf(x, y), h, (RED, ORANGE, RED)[k % 3], k)
    lush(zf, [(-1.0, -1.4, .8), (1.7, -1.7, .7)], 2)
    slabs_(zf, STEP[:2])
    deco(zf, 'cherry', 1, skip=('pine',), first=(1.5, -4.2))
    with at(2):
        pavilion(3.1, -2.9, zf(3.1, -2.9), 1.0)
    with at(3):
        person(.6, -2.4, zf(.6, -2.4), 1.25, 2)


def ddp():
    ground(pave=ALL)
    z = .15
    g = C(.55, .015, 3)                                          # 물방울처럼 흐르는 은빛 건물
    c = '#c3d0dd'
    g.add(C.ell((-1.9, 1.6, 1.15), (2.15, 1.85, 1.55)), c)
    g.add(C.ell((1.9, 2.3, 1.55), (2.35, 1.75, 1.85)), c)
    g.add(C.ell((.2, 2.9, 1.7), (2.6, 1.2, 1.5)), c)
    g.add(C.ell((3.0, 1.0, 1.0), (1.05, 1.35, 1.15)), c)
    g.add(C.rope([(-1.9, 1.0, 2.35), (-.2, .75, 2.75), (1.6, 1.1, 2.75)], [.62, .55, .70]), c)
    for k in range(9):                                           # 은빛 판을 이어 붙인 결
        for q in range(26):
            a = 2*pi*q/26+.12*(k % 2)
            u, v = .62+.42*k, .40+.30*k
            g.dab(C.ell((.2+u*math.cos(a), 1.7+v*math.sin(a), 2.5), (.075, .075, 2.2)), '#e8f0f6', .02)
    g.cut(C.ell((.15, -.1, .75), (1.25, 1.7, 1.15)), '#ffd070', .10)
    g.cut(C.ell((.5, 1.9, 3.5), (.95, .62, .85)), '#8fb4d0', .12)
    g.dab(C.ell((-2.2, -.35, .75), (1.0, .5, .20)), '#ffe09a', .03)
    g.dab(C.ell((3.2, -.3, .75), (.62, .4, .17)), '#ffe09a', .03)
    g.bake(.044, glaze('silver', .20, .9, .08, bump=.04))
    d = C(.02, .005, 4)
    for i in range(5):
        d.add(C.cap((-.65+.40*i, .25, z), (-.65+.40*i, .25, z+1.3), .055), '#fff8ee')
    d.add(C.brick((.15, .4, z+.65), (1.05, .10, .65), .1), '#ffe08a', .02)
    d.bake(.030, TOY())
    f = C(.02, .004, 5)                                          # 흰 장미 정원
    rr = random.Random(3)
    for i in range(16):
        x, y = -1.6+.22*i, -1.9-.35*(i % 2)
        f.add(C.cap((x, y, z), (x, y, z+.62), .03), '#6fae5a')
        for k in range(4):
            f.add(C.ell((x+.07*math.cos(k*1.6), y+.07*math.sin(k*1.6), z+.70), .095), ('#fffaf2', '#fff0c8')[i % 2], .01)
    f.bake(.026, TOY())
    oldpine(3.9, .0, .1, 3.0, 5, -1)
    town('fountain', 1, skip=('parasol',))
    with at(2):
        parasol(-3.0, -3.6, z, 1.15, ('#4fa38f', '#fff3dc'))


def forest():
    P = trail([(.3, -5.2), (.3, -3.0), (.2, -.6), (.1, 2.0), (.1, 4.8)], .85)
    zf = ground(way=P, tone='autumn', way_col=('#b8885c', '#e0b27a'))
    for x, y, h, k in ((-3.1, 3.4, 6.6, 1), (3.0, 3.3, 6.8, 2), (-2.6, 1.0, 5.6, 3), (3.1, .9, 5.4, 4)):
        tree(x, y, zf(x, y), h, GOLD, k, .92)
    grove(on(zf, [(-1.4, 4.4, 1.6), (1.5, 4.4, 1.6), (-4.2, 2.0, 1.4), (4.3, 2.0, 1.3)]), (GOLD, ('#f7c84a', '#ffd970', '#e8b030')), 3)
    l = C(.02, 0, 3)
    rr = random.Random(3)
    for i in range(80):
        x, y = rr.uniform(-4.2, 4.2), rr.uniform(-4.0, 3.0)
        l.add(C.ell((x, y, zf(x, y)+.03), (.11, .08, .03), (0, 0, x)), (GOLD+ORANGE)[i % 6])
    l.bake(.028, TOY())
    deer(-1.5, -1.0, zf(-1.5, -1)-.03, 1.25, .35)
    deer(1.1, -.4, zf(1.1, -.4)-.03, 1.55, pi-.35, True, '#c67f42')
    deer(2.5, -1.7, zf(2.5, -1.7)-.03, .95, .2, False, '#dc9c5c')
    g = C(.03, .008, 4)
    for x in (3.0, 3.7, 4.3):
        g.add(C.cap((x, -.7-.25*(x-3), .1), (x, -.7-.25*(x-3), 1.0), .11), '#b8743f')
    for h in (.45, .8):
        g.add(C.cap((2.8, -.65, h), (4.4, -1.05, h), .075), '#c98a55', .02)
    g.bake(.032, WOOD())
    tree(-3.9, -.7, zf(-3.9, -.7), 2.6, RED, 5)
    tree(4.0, -1.9, zf(4, -1.9), 2.4, RED, 6)
    deco(zf, 'bench', 1, skip=('pine',), first=(2.2, -4.0))
    with at(2):
        person(.3, -2.7, zf(.3, -2.7), 1.25, 1)
    with at(3):
        cherry(3.4, -3.2, zf(3.4, -3.2), 2.2, 4)


def lotte():
    ground(pave=ALL)
    z = .15
    H = 13.0
    g = C(.03, .006, 3)                                          # 붓처럼 뾰족한 초고층
    x0, y0 = .1, 1.6
    prof = lambda t: 1.50*(1-t**1.35)**.80+.10+.02*t
    def tw(p):
        t = np.clip((p[..., 2]-z)/H, 0, 1)
        r = 1.50*np.clip(1-t**1.35, 0, 1)**.80+.12
        u, v = np.abs(p[..., 0]-x0), np.abs(p[..., 1]-y0)
        q = ((u/r)**3.2+(v/(r*.92))**3.2)**(1/3.2)
        e = np.maximum((q-1)*r*.85, np.maximum(z-p[..., 2], p[..., 2]-z-H))
        return e
    g._add(tw, (x0-2, y0-2, z), (x0+2, y0+2, z+H), '#a5cbe4', .02)
    for j in range(1, 20):
        t = j/20.5
        r = prof(t)
        P = [(x0+r*1.0*abs(math.cos(a))**.62*np.sign(math.cos(a)), y0+r*.92*abs(math.sin(a))**.62*np.sign(math.sin(a)), z+H*t) for a in LIN(0, 2*pi, 33)]
        g.add(C.rope(P, .055), '#eaf4fa', .02)
        for i in range(4):
            u = -.62+.41*i
            if (i*3+j*2) % 5 < 2:
                g.dab(C.brick((x0+u*r, y0-r*.92, z+H*(t+.024)), (.15*r, .25, .15), .06), '#ffe39a', .02)
    g.dab(C.brick((x0, y0-1.7, z+H*.86), (.16, 1.4, H*.16), .1), '#6f9fc4', .03)
    g.bake(.038, GLASS())
    b = C(.05, .010, 4)
    b.add(C.brick((x0, y0-.2, z+.42), (2.5, 2.1, .42), .30), '#ffe6b0')
    b.add(C.brick((x0, y0-.2, z+.86), (2.6, 2.2, .12), .11), '#fff8ee', .02)
    for i in range(9):
        b.add(C.cap((x0-2.3+.575*i, y0-2.3, z), (x0-2.3+.575*i, y0-2.3, z+.8), .07), '#fff8ee', .02)
    b.bake(.036, TOY())
    cherry(-3.6, 1.6, .1, 3.4, 3)
    cherry(3.7, 1.8, .1, 3.2, 5)
    oldpine(3.8, 3.8, .1, 3.4, 6, -1)
    bush([(-3.8, -.2, .1, 1.0, 1), (3.8, -.0, .1, 1.0, 1), (-2.6, -1.4, .1, .8, 1), (2.6, -1.4, .1, .8, 1)], 4, ('#ff8fb4', '#ffb0c8'))
    town('parasol', 1, skip=('parasol',))
    with at(2):
        fountain(-2.8, -3.2, z, .85)


def museum():
    zf = ground(water=area([(-3.3, -.8), (.0, -.6), (3.6, -1.0), (3.9, -2.2), (1.0, -2.8), (-2.6, -2.6), (-3.8, -1.7)]), sea='pond', foam=0, waves=.3)
    z = .15
    g = C(.04, .012, 3)                                          # 액자처럼 뚫린 박물관
    for x, w in ((-2.55, 1.55), (2.75, 1.45)):
        g.add(C.brick((x, 2.1, z+2.05), (w, .95, 2.05), .20), '#e6d8c4')
    g.add(C.brick((.1, 2.2, z+4.1), (4.25, .85, .26), .18), '#f3e8d6', .03)
    g.add(C.brick((.1, 3.0, z+1.9), (1.2, .1, 1.8), .08), '#a5d5ec', .02)
    g.add(C.brick((.1, 1.9, z+.25), (1.5, 1.4, .24), .12), '#d9cbb8', .02)
    for x in (-3.3, -2.6, -1.9, 2.1, 2.8, 3.5):
        g.dab(C.brick((x, 1.12, z+2.1), (.20, .12, 1.35), .08), '#c4a988' if int(x*10) % 2 else '#ffe0a0', .02)
    g.bake(.038, TOY())
    stairs(.1, -.3, 1.0, .1, .75, 1.1, n=5)
    tree(-3.8, .0, zf(-3.8, 0), 2.9, GOLD, 3)
    tree(3.9, .1, zf(3.9, .1), 2.9, GOLD, 5)
    tree(-2.9, .1, zf(-2.9, .1), 2.2, GOLD, 6)
    grove(on(zf, [(-4.1, 3.9, 1.3), (4.2, 3.9, 1.3)]), DARK, 3)
    pads([(-1.6, -1.6, .34), (-.8, -2.0, .28), (1.6, -1.6, .34), (2.4, -2.1, .28)], 3)
    rocks([(-3.6, -2.4, .05, .45), (3.8, -2.6, .05, .5), (.4, -2.9, .05, .4)], 4)
    lush(zf, [(1.6, -.3, .7), (-1.6, -.2, .7), (4.1, -1.2, .8)], 1, 1)
    slabs_(zf, ((0, -4.5), (.1, -3.8)))
    deco(zf, 'cherry', 1, skip=('pine',), first=(1.4, -4.1))
    with at(2):
        pagoda(3.2, -3.3, .12, 3, .72, .68)
    with at(3):
        bench(2.0, -3.3, zf(2, -3.3), .95)


def namsan():
    zf = ground(way=trail([(0, -5.2), (.1, -3.6), (-.3, -2.2), (.3, -1.0)], .5), hills=lambda x, y: 1.8*np.exp(-((x-.1)**2/5+(y-1.7)**2/3.4)))
    g = C(.03, .006, 3)                                          # 남산서울타워
    x, y, z = .1, 1.7, 1.5
    g.add(C.spun((x, y, z), [(0, 1.25), (.5, 1.2), (.62, .78)]), '#efe6d8')
    g.add(C.spun((x, y, z+.5), [(0, .50), (4.4, .42)]), '#cbbdf0', .04)
    g.add(C.spun((x, y, z+4.6), [(0, .55), (.35, 1.05), (.6, 1.28), (.8, 1.28)]), '#e6e2ec', .04)
    g.add(C.spun((x, y, z+5.35), [(0, 1.30), (.42, 1.30)]), '#6f86b8', .02)
    g.add(C.spun((x, y, z+5.75), [(0, 1.36), (.15, 1.36), (.35, .95), (.8, .85), (1.0, .55)]), '#e6e2ec', .03)
    for k in range(16):
        a = 2*pi*k/16
        g.dab(C.brick((x+1.3*math.cos(a), y+1.3*math.sin(a), z+5.56), (.12, .2, .13), .06, (0, 0, a+pi/2)), '#ffe08a', .012)
    g.add(C.spun((x, y, z+6.7), [(0, .30), (1.3, .22), (1.4, .16), (2.7, .10), (3.3, .05)]), '#fff6ee', .03)
    for h in (6.9, 7.5, 8.2, 8.9, 9.5):
        g.dab(C.spun((x, y, z+h), [(0, .5), (.32, .5)]), '#e0403a', .01)
    g.add(C.ell((x, y, z+10.05), .11), '#ff6f5a', .01)
    g.bake(.034, TOY())
    grove(on(zf, [(-1.5, .7, 1.3), (-2.3, 1.6, 1.4), (1.8, .6, 1.3), (2.5, 1.6, 1.4), (-1.6, 3.2, 1.5), (1.8, 3.2, 1.5), (-.9, .0, 1.0), (1.2, -.1, 1.0), (.1, 3.8, 1.4)]), (GREEN, DARK), 3)
    pavilion(2.2, -.4, zf(2.2, -.4)-.1, .95)
    oldpine(-3.9, 2.9, zf(-3.9, 2.9), 4.0, 2)
    oldpine(4.0, 3.0, zf(4, 3), 4.0, 6, -1)
    h = C(.05, .006, 4)                                          # 사랑의 하트와 자물쇠
    X, Y = -2.7, -.9
    for q in (-1, 1):
        h.add(C.rope([(X, Y-.35, .45), (X+q*.62, Y-.05, 1.35), (X+q*.80, Y+.15, 2.0), (X+q*.46, Y+.30, 2.45), (X, Y+.15, 1.95)], .21), '#e8453a')
    for i in range(11):
        a = i*2.4
        h.add(C.ell((X+.36*math.cos(a), Y-.12+.14*math.sin(a), 1.42+.42*math.sin(a)), .14), ('#ffd04a', '#5fb0dc', '#ff9dbd', '#8fd46a')[i % 4], .01)
    h.bake(.030, TOY())
    lush(zf, [(-3.8, .4, 1.0), (4.0, .4, 1.0), (3.6, -1.2, .9), (-3.8, -1.3, .8)], 1, 1)
    slabs_(zf, STEP[:2])
    deco(zf, 'cherry', 1, skip=('pine',), first=(1.6, -4.1))
    with at(2):
        def cab():                                               # 케이블카
            c = C(.03, .004, 5)
            c.add(C.cap((-4.4, 0, 3.0), (3.2, 2.2, 5.6), .035), '#5a5a62')
            c.add(C.cap((-2.6, .5, 3.6), (-2.6, .5, 3.1), .05), '#5a5a62', .01)
            c.add(C.brick((-2.6, .5, 2.75), (.48, .34, .36), .16), '#ff7a3a', .02)
            c.dab(C.brick((-2.6, .5, 2.85), (.38, .5, .15), .08), '#8fc0dc', .012)
            c.bake(.030, TOY())
        cab()
    with at(3):
        tree(3.6, -2.6, zf(3.6, -2.6), 2.4, ORANGE, 5)
        person(.4, -2.6, zf(.4, -2.6), 1.25, 0)
        person(-.5, -3.0, zf(-.5, -3), 1.25, 1)


def palace():
    zf = ground(way=WAY(-3.0, .85), bare=oval(0, -1.6, 3.8, 1.6), bare_col=('#c9b9a4', '#e3d6c2'))
    for k, (w, d, h) in enumerate(((3.7, 2.35, .55), (3.2, 1.95, .55))):
        g = C(.04, .012, 3+k)
        zz = .1+.55*k
        g.add(C.brick((0, 1.3, zz+h/2), (w, d, h/2+.03), .14), '#efe6d8')
        n = int(w*2/.46)
        for i in range(n+1):
            u = -w+.1+(2*w-.2)*i/n
            if abs(u) > .95:
                g.add(C.brick((u, 1.3-d+.08, zz+h+.17), (.09, .09, .2), .07), '#fffaf0', .02)
        for q in (-1, 1):
            g.add(C.cap((q*.95, 1.3-d+.08, zz+h+.28), (q*(w-.05), 1.3-d+.08, zz+h+.28), .075), '#fffaf0', .02)
            g.add(C.cap((q*(w-.08), 1.3-d+.08, zz+h+.28), (q*(w-.08), 1.3+d-.1, zz+h+.28), .075), '#fffaf0', .02)
        g.bake(.036, STONE())
    stairs(0, -2.1, -.6, .1, 1.2, .8, ('#fffaf0', '#e8decf'), '#f3eadc', 7)
    hall(0, 1.45, 1.2, 2.35, 1.1, 1.35, 5, (.72, .70, .90, 1.75, .40), 4, base=False)
    hall(0, 1.5, 3.75, 1.75, .80, .85, 5, (.78, .75, 1.35, 1.25, .48), 5, base=False)
    oldpine(-4.0, 1.4, zf(-4, 1.4), 4.0, 2)
    oldpine(4.1, 1.4, zf(4.1, 1.4), 4.0, 6, -1)
    grove(on(zf, [(-3.8, 3.9, 1.4), (3.9, 3.9, 1.4)]), DARK, 3)
    for x in (-1.7, 1.7):                                        # 해치
        h = C(.07, .012, 4)
        h.add(C.brick((x, -2.4, .22), (.38, .42, .18), .10), '#d9cbb8')
        h.add(C.ell((x, -2.3, .72), (.32, .40, .36)), '#e8dcc8')
        h.add(C.ell((x, -2.55, 1.08), (.32, .30, .29)), '#f3e8d6')
        h.dab(C.rope([(x-.12, -2.86, 1.0), (x, -2.88, .95), (x+.12, -2.86, 1.0)], .03), '#8d7a68', .01)
        h.bake(.030, STONE())
        bead([(x-.12, -2.80, 1.14), (x+.12, -2.80, 1.14)], .04)
    lush(zf, [(-3.7, -.7, 1.0), (3.8, -.7, 1.0)], 1, 1)
    slabs_(zf, STEP[:2])
    deco(zf, 'cherry', 1, skip=())
    with at(3):
        flags([(-2.6, -1.9, .15), (2.5, -1.9, .15)], ('#e8503a', '#ffc13a'), 2.2)


def sangam():
    ground(pave=ALL)
    _stadium(0, 1.2, .15, 4.0, 3.15, 2.3, '#ffe0a0', ('#e0503f', '#f0806a'), None, '#fff8ee', 0, 22)
    r = C(.05, .008, 3)                                          # 방패연 지붕
    for k in range(44):
        a = 2*pi*k/44
        x, y = math.cos(a), math.sin(a)
        q = .22*abs(math.sin(a*4))
        r.add(C.rope([(4.55*x, 1.2+3.6*y, 2.35-q), (3.9*x, 1.2+3.1*y, 2.95), (2.6*x, 1.2+2.0*y, 3.25)], [.22, .30, .22]), '#fff8ee' if k % 2 else '#e6e0e6', .06)
    r.add(C.hoop((0, 1.2, 3.3), 2.55, .12, squash=.77), '#fff8ee', .03)
    for k in range(16):
        a = 2*pi*k/16+pi/16
        x, y = 4.25*math.cos(a), 1.2+3.38*math.sin(a)
        r.add(C.cap((x, y, 2.4), (x*1.03, y*1.02, 4.3), .10, .06), '#e8dccb', .02)
        r.add(C.ell((x*1.03, y*1.02, 4.4), .11), '#ffd04a', .01)
    r.bake(.040, TOY())
    stairs(0, -3.1, -2.0, .15, .7, .9, n=3)
    town('flags', 1, skip=('parasol',))
    with at(1):
        _ball(-3.0, -2.7, .15, .58)
    with at(2):
        _cup(-1.9, -3.7, .15, 1.3)
        flags([(1.9, -2.5, .15)], ('#e0403a',), 2.4)
