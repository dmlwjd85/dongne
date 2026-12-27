"""대전 12곳."""
from parts import *
from parts import dam as _dam, stadium as _stadium, trail as _trail
from cities.chungnam import slabs_, STEP, WAY
from cities.cheonan import _ball, _cup
from cities.suncheon import _hills


def arboretum():
    zf = ground(way=WAY(-1.2, .7))
    P = glasshouse(-.1, 1.7, .12, 2.1, 2.1, 4.2, n=5)
    glasshouse(-2.6, 2.0, .12, .95, 1.55, 2.5, n=4)
    glasshouse(2.4, 2.0, .12, .95, 1.55, 2.5, n=4)
    d = C(.03, .006, 3)
    d.add(C.brick((-.1, -.55, 1.0), (.62, .16, .92), .42), '#fff8ee')
    d.dab(C.brick((-.1, -.72, .95), (.46, .12, .78), .30), '#a5e0d8', .012)
    d.dab(C.cap((-.1, -.74, .2), (-.1, -.74, 1.8), .03), '#fff8ee', .01)
    d.bake(.030, TOY())
    f = C(.06, .014, 4)
    rr = random.Random(3)
    for i in range(20):
        f.add(C.ell((-1.9+3.6*rr.random(), -.42, .3+.55*rr.random()), rr.uniform(.14, .24)), (GREEN+AZ)[i % 6])
    f.bake(.034, LEAF())
    palm(-3.8, .6, zf(-3.8, .6), 3.0, 3, -.05, 1.15)
    palm(3.7, .2, zf(3.7, .2), 2.6, 5, .05, 1.1)
    palm(-2.4, 4.0, zf(-2.4, 4), 2.6, 6, .02, 1.05)
    lush(zf, [(-2.7, -.5, 1.0), (2.4, -.5, 1.0), (-3.6, -1.2, .9), (3.4, -1.1, .9)], 1, 1)
    slabs_(zf)
    deco(zf, 'cherry', 1, skip=('pine',))
    with at(2):
        parasol(3.1, -2.9, zf(3.1, -2.9), 1.2, ('#4fa38f', '#fff3dc'))


def bakery():
    ground(pave=ALL)
    z = .15
    block(.1, 1.7, z, 2.7, 1.55, 4.3, '#8d6a5c', '#d9b48a', 3, 5, '#ffd36e', '#a8857a', seed=3, lit=1, door=False)
    s = C(.03, .006, 3)
    s.add(C.brick((.1, .05, z+1.78), (2.6, .16, .52), .12), '#5a3a30')
    s.add(C.brick((.1, .02, z+.72), (1.0, .12, .68), .12), '#ffe08a', .02)
    for q in (-.5, 0, .5):
        s.dab(C.cap((.1+q, -.12, z), (.1+q, -.12, z+1.4), .035), '#8d5533', .01)
    s.bake(.032, TOY())
    sign('성심당', .1, -.16, z+1.78, 1.02, '#fff3dc', depth=.07)
    b = C(.08, .016, 4)                                          # 지붕 위 튀김소보로
    rr = random.Random(3)
    for X, Y, R in ((-.7, 1.6, 1.15), (1.15, 1.35, .95)):
        b.add(C.ell((X, Y, z+4.95), (R, R*.85, R*.72)), '#d98f3e')
        for i in range(40):
            a, e = rr.uniform(0, 2*pi), math.asin(rr.uniform(-.1, 1))
            b.add(C.ell((X+R*math.cos(e)*math.cos(a), Y+R*.85*math.cos(e)*math.sin(a), z+4.95+R*.72*math.sin(e)), rr.uniform(.12, .2)), ('#e8a652', '#f0b86a', '#c97f32')[i % 3], .04)
    b.dab(C.ell((1.15, .4, z+4.9), (.55, .35, .36)), '#5a2f28', .04)
    b.bake(.036, TOY())
    l = C(.05, .014, 5)
    for i in range(26):
        l.add(C.ell((-2.6+.21*i, .2+.1*math.sin(i), z+4.35-.35*rr.random()), rr.uniform(.16, .26)), GREEN[i % 3])
    l.bake(.034, LEAF())
    for i, x in enumerate((-1.2, -.5, .2, .9, 1.6)):
        person(x, -.85-.12*(i % 2), z, 1.15, i)
    lamp([(-3.3, -.6, z), (3.5, -.6, z)], 2.0)
    with at(1):
        bush([(-3.8, .6, .1, 1.0, 1), (3.8, .8, .1, 1.0, 1)], 4)
        cart(-3.2, -2.1, z, 1.15)
    with at(2):
        p = C(.03, .008, 6)                                      # 바게트 담은 빵 봉투
        p.add(C.spun((2.9, -2.9, z), [(0, .48), (.75, .55), (.85, .60)]), '#e8c890')
        for i in range(6):
            a = i*1.05
            p.add(C.cap((2.9+.22*math.cos(a), -2.9+.22*math.sin(a), z+.6), (2.9+.42*math.cos(a), -2.9+.36*math.sin(a), z+1.55), .16, .13), ('#e8a652', '#d9943e')[i % 2], .01)
        p.bake(.030, TOY())
    town('none', 1, skip=('lamp',))
    with at(3):
        g = C(.05, .008, 7)
        g.add(C.brick((.3, -3.3, z+.42), (.85, .5, .09), .06), '#c98a55')
        for q in (-.6, .6):
            g.add(C.cap((.3+q, -3.3, z), (.3+q, -3.3, z+.4), .08), '#8d5533', .02)
        for i in range(8):
            g.add(C.ell((-.3+.4*(i % 4), -3.48+.34*(i//4), z+.64), (.18, .16, .14)), ('#e8a652', '#d9943e', '#f0b86a')[i % 3], .01)
        g.bake(.028, TOY())
        person(-.9, -2.3, z, 1.2, 2)


def bridge():
    L = join(area([(-5.6, -5.8), (-5.6, -1.6), (-3.6, -1.8), (-2.2, -3.0), (-1.4, -5.8)]), area([(5.6, 1.6), (3.8, 1.0), (3.4, -.6), (4.2, -1.8), (5.6, -2.0)]))
    zf = ground(water=lambda x, y: -L(x, y), sea='river', foam=.14, top=.3)
    A, B_ = np.array((-4.4, .7)), np.array((4.4, .7))
    g = C(.03, .006, 3)
    for v in (-.5, 0, .5):                                       # 납작하게 솟은 다리 상판
        g.add(C.rope([(-4.4+8.8*t, .9+v, .55+.55*math.sin(pi*t)) for t in LIN(0, 1, 15)], .28), '#f0dcd0', .12)
    for v in (-.85, .85):
        g.add(C.rope([(-4.4+8.8*t, .9+v, .95+.55*math.sin(pi*t)) for t in LIN(0, 1, 15)], .06), '#fff8ee', .02)
        for t in LIN(.04, .96, 16):
            g.add(C.cap((-4.4+8.8*t, .9+v, .6+.55*math.sin(pi*t)), (-4.4+8.8*t, .9+v, .98+.55*math.sin(pi*t)), .055), '#fff8ee', .02)
    for v, c, x0, x1, h, yy in ((-1.15, '#e0403a', -3.9, 2.4, 4.3, -.15), (1.2, '#3f7fd8', -2.2, 4.1, 4.9, 2.05)):
        arc = [(x0+(x1-x0)*t, yy+(.35 if v < 0 else -.35)*math.sin(pi*t), .2+h*math.sin(pi*t)**.85) for t in LIN(0, 1, 23)]
        g.add(C.rope(arc, .24), c, .02)
        for i in range(3, 20, 2):
            x, y, z = arc[i]
            t = (x+4.4)/8.8
            g.add(C.cap((x, y, z), (x, .9+(-.8 if v < 0 else .8), .75+.55*math.sin(pi*t)), .03), '#fff3dc', .008)
    g.bake(.034, TOY())
    f = C(.04, .006, 4)                                          # 물줄기
    for i in range(8):
        x = -1.2+.55*i
        f.add(C.rope([(x, -1.6, 0), (x, -1.6, .55+.12*(i % 2)), (x+.06, -1.6, .85+.12*(i % 2))], [.12, .09, .05]), '#e8fbff')
        f.add(C.ell((x, -1.6, .02), (.24, .2, .08)), '#ffffff')
    f.bake(.032, WET())
    cherry(-3.9, -2.5, zf(-3.9, -2.5), 2.9, 3)
    lush(zf, [(4.2, .4, .9), (4.1, -.8, .9), (-2.8, -3.5, .7)], 1, 1)
    crests([(-1.8, -.6, .45), (2.2, -2.4, .5), (.4, -3.4, .5), (1.6, 3.6, .5), (-2.4, 3.2, .5)])
    with at(1):
        rocks([(-2.0, -3.9, 0, .6), (3.6, -2.0, 0, .6)], 4)
        person(-.6, .7, 1.2, 1.1, 1)
    with at(2):
        yacht([(2.4, -3.6, 1.2, '#fffaf2'), (-3.2, 3.6, 1.0, '#ffd04a')])
        flock([(-3.0, 1.6, 3.4), (-3.8, 1.2, 2.9), (-3.5, 2.0, 3.9)])
    with at(3):
        bench(-3.4, -4.1, zf(-3.4, -4.1), 1.0)
        person(1.2, .7, 1.2, 1.1, 0)
        buoys([(.2+.6*i, -4.3+.12*math.sin(i*1.4)) for i in range(6)])


def dam_():
    pool(ALL, 'river', 0, 1.0)
    pool(lambda x, y: 1.7-y, 'river', 0, .6, 2.25)
    _hills([(-3.9, 2.9, 1.2, 1.8), (-2.2, 4.5, 1.5, 1.3), (1.0, 4.7, 1.5, 1.2), (4.0, 3.4, 1.1, 1.9)], (GREEN, DARK, LIME), 3, 2.1)
    _dam(1.4, -.1, 4.2, 2.8, 5)
    _hills([(-4.0, -.3, .85, 2.2), (4.05, -.3, .85, 2.2)], (GREEN, LIME), 5)
    rocks([(-3.6, -1.6, -.05, .7), (3.6, -1.6, -.05, .7), (-2.8, -2.2, -.05, .5), (2.9, -2.2, -.05, .5)], 4)
    crests([(-1.4, -2.9, .5), (1.2, -3.0, .5)])
    with at(1):
        rocks([(-3.8, -3.6, -.05, .85), (-3.1, -4.1, -.05, .6)], 6)
        pines([(-3.8, -3.6, .5, 1.9)], 3)
    with at(2):
        rocks([(3.4, -3.5, -.1, 1.0), (2.8, -3.9, -.1, .8), (4.0, -3.9, -.1, .8)], 7)
        pavilion(3.4, -3.5, .55, .85)
        flock([(-2.6, -.8, 4.6), (-1.6, -1.1, 4.1), (-1.2, -.6, 5.0)])
    with at(3):
        yacht([(-1.0, -4.0, 1.1, '#fffaf2'), (.6, -4.2, .9, '#ffd04a')])
        boat(1.6, 3.1, 2.25, .8, .2)
        r = C(.03, .004, 3)                                      # 물보라에 뜬 무지개
        for k, c in enumerate(('#ff7a6a', '#ffc247', '#8fd46a', '#5fb8e8')):
            r.add(C.rope([(-.2+(2.6-.18*k)*math.cos(a), -1.6, .2+(2.0-.18*k)*math.sin(a)) for a in LIN(.1, pi-.1, 21)], .085), c, .01)
        r.bake(.030, TOY())


def dongchun():
    zf = ground(water=_trail([(-5.4, -2.6), (-1.6, -2.4), (.4, -2.9), (2.0, -2.3), (5.4, -2.6)], .55), sea='pond', foam=0, waves=.3, bare=oval(.4, .1, 3.4, 1.4))
    hall(.7, 1.6, .1, 2.45, 1.0, 1.75, 4, (.72, .70, 1.3, 1.65, .46), 4, False, rail=True, steps=1)
    oldpine(-3.2, 1.6, zf(-3.2, 1.6), 5.0, 2)
    oldpine(-1.9, 3.7, zf(-1.9, 3.7), 4.2, 5)
    oldpine(4.0, 3.0, zf(4, 3), 3.8, 6, -1)
    footbridge(.3, -2.6, .1, 1.15, 1.4, '#d9503f')
    rr = random.Random(3)
    rocks([(x, -2.0+.15*math.sin(x*3)+(-1.15 if i % 2 else 0), .05, rr.uniform(.32, .5)) for i, x in enumerate(LIN(-4.0, 4.0, 13)) if abs(x-.3) > .7], 4)
    lush(zf, [(-3.4, -.6, 1.0), (3.9, .2, 1.1), (3.4, -1.0, .9), (-2.0, -1.0, .8), (-3.9, .5, .9)], 1, 1)
    cherry(-3.7, -1.3, zf(-3.7, -1.3), 2.7, 3)
    lantern(2.4, -1.2, zf(2.4, -1.2), 1.15)
    slabs_(zf, ((.35, -4.6), (.4, -3.9), (.3, -1.5), (.45, -.9)))
    deco(zf, 'cherry', -1, skip=('pine', 'lamp'), first=(-1.2, -4.2))
    with at(2):
        pads([(-1.6, -2.5, .26), (1.7, -2.5, .26), (-2.8, -2.6, .26)], 3)
        person(1.5, -1.6, zf(1.5, -1.6), 1.2, 1)


def hanbit():
    ground(pave=ALL)
    z = .15
    g = C(.05, .008, 3)
    x, y = .1, 1.6
    for k in range(9):                                           # 치마처럼 퍼진 기단
        a = 2*pi*k/9-pi/2
        g.add(C.rope([(x+2.25*math.cos(a), y+2.0*math.sin(a), z), (x+1.35*math.cos(a), y+1.25*math.sin(a), z+1.5), (x+.85*math.cos(a), y+.8*math.sin(a), z+3.4), (x+.75*math.cos(a), y+.7*math.sin(a), z+4.3)], [.42, .38, .34, .32]), '#f3ece0', .10)
    g.add(C.spun((x, y, z), [(0, 1.7), (1.6, 1.15), (3.4, .78), (4.4, .74)]), '#ffe0a0', .02)
    g.add(C.spun((x, y, z+4.1), [(0, .85), (.35, 1.75), (.70, 2.15), (.95, 2.2)]), '#f3ece0', .05)
    g.add(C.hoop((x, y, z+4.85), 2.12, .15), '#e0403a', .02)
    g.add(C.spun((x, y, z+4.95), [(0, 2.12), (.42, 2.05)]), '#6f9fc4', .02)
    for k in range(20):
        a = 2*pi*k/20
        g.add(C.cap((x+2.10*math.cos(a), y+2.10*math.sin(a), z+4.95), (x+2.04*math.cos(a), y+2.04*math.sin(a), z+5.4), .055), '#fff8ee', .01)
    g.add(C.spun((x, y, z+5.35), [(0, 2.22), (.12, 2.2), (.40, 1.5), (.75, .72), (1.1, .42), (2.0, .18), (2.4, .08)]), '#dfe6ec', .03)
    g.add(C.ell((x, y, z+7.8), .14), '#ff6f5a', .01)
    g.bake(.038, TOY())
    fountain(-3.2, -.3, z, .85)
    fountain(3.3, .4, z, .75)
    cherry(-3.8, 2.6, .1, 3.4, 3)
    cherry(3.9, 2.9, .1, 3.2, 5)
    bush([(-3.9, 1.0, .1, 1.0, 1), (4.0, 1.7, .1, 1.0, 1), (2.6, -.9, .1, .8, 1), (-1.9, -1.2, .1, .8, 1)], 4)
    town('flags', -1, skip=())
    with at(3):
        k = C(.03, .006, 7)
        X, Y = 2.9, -2.2
        for a in (-2.4, -.7, 1.2):
            k.add(C.cap((X, Y, 1.25), (X+.5*math.cos(a), Y+.45*math.sin(a), z), .08), '#a8683f')
        k.add(C.cap((X-.5, Y-.1, 1.25), (X+.5, Y+.05, 1.75), .22, .28), '#ffc52e')
        k.add(C.cap((X+.45, Y+.04, 1.72), (X+.63, Y+.07, 1.80), .33), '#d97a3a', .01)
        k.bake(.028, TOY())


def office():
    ground(pave=ALL)
    z = .15
    for x, w, h in ((-2.45, 1.3, 3.3), (2.45, 1.3, 3.3)):
        block(x, 2.0, z, w, 1.35, h, '#e0a04e', '#fff3e0', 3, 3, '#ffe6b0', '#b09a92', seed=3+int(x), door=False, lit=.6)
    block(0, 1.75, z, 1.35, 1.45, 4.1, '#e8ac5c', '#fff3e0', 3, 3, '#ffe6b0', '#b09a92', seed=5, door=False, lit=.6)
    g = C(.04, .010, 3)
    g.add(C.brick((0, 1.75, z+4.5), (.85, .9, .45), .16), '#e8ac5c')
    g.add(C.brick((0, 1.75, z+4.98), (.95, 1.0, .11), .10), '#fff3e0', .02)
    g.add(C.brick((0, -.05, z+1.5), (1.15, .55, .22), .14), '#e3d8c8', .02)
    for q in (-.85, .85):
        g.add(C.brick((q, -.35, z+.7), (.22, .22, .72), .10), '#e3d8c8', .02)
    g.add(C.brick((0, .22, z+.62), (.52, .12, .6), .2), '#8d5533', .02)
    g.dab(C.brick((0, .08, z+.7), (.34, .1, .42), .12), '#ffdf94', .01)
    g.bake(.034, TOY())
    stairs(0, -1.7, -.7, z, z+.4, 1.1, n=3)
    tree(-3.6, -.4, .1, 3.0, GOLD, 3)
    tree(3.5, -.3, .1, 3.0, GOLD, 5)
    bush([(-2.2, -.2, .1, .9, 1), (2.0, -.2, .1, .9, 1)], 4)
    town('fountain', 1, skip=())
    with at(3):
        cherry(-3.8, -2.1, .1, 2.2, 4)


def safari():
    zf = ground(way=_trail([(4.8, .6), (2.2, 1.6), (-.6, 2.6), (-4.8, 3.4)], .95), way_col=('#a08a74', '#bba48a'))
    b = C(.06, .006, 3)                                          # 노란 사파리 버스
    def bus():
        g = C(.05, .006, 3)
        g.add(C.brick((0, 0, 1.25), (2.35, .82, .92), .34), '#ffc42e')
        g.dab(C.brick((.1, 0, 1.55), (2.0, 1.2, .34), .12), '#5c86a8', .014)
        for u in LIN(-1.7, 1.7, 6):
            g.dab(C.brick((u, 0, 1.55), (.055, 1.2, .40), .02), '#ffc42e', .012)
        g.dab(C.brick((2.3, 0, 1.5), (.3, .62, .42), .12), '#5c86a8', .014)
        g.add(C.brick((-.2, 0, 2.18), (1.1, .5, .10), .08), '#ffe08a', .02)
        g.dab(C.cap((-2.4, 0, .72), (2.4, 0, .72), .95), '#ffc42e', .01)
        g.dab(C.brick((0, -.85, .95), (2.0, .12, .14), .06), '#e8842e', .012)
        for u in (-1.35, 1.35):
            for v in (-.72, .72):
                g.add(C.ell((u, v, .42), (.40, .18, .40)), '#4b4550', .01)
                g.add(C.ell((u, v*1.2, .42), (.19, .09, .19)), '#fff3dc', .01)
        for v in (-.5, .5):
            g.add(C.ell((2.34, v, .95), (.09, .16, .15)), '#fff6c4', .01)
        g.bake(.034, glaze('car', .16, 1.0, .06, bump=.02))
    wrap(bus, .9, 2.0, .15, -.42, .98)
    rocks([(-1.4, -.2, .1, 1.3), (.0, -.8, .1, 1.1), (-2.5, .2, .1, 1.0), (-.6, .3, .1, 1.2), (1.2, -.4, .1, .8)], 4)
    tiger(-.6, -.9, 1.05, 3.0, .15)
    bamboo([(-3.9, 2.4, .1), (-3.4, 3.2, .1), (-2.9, 2.6, .1), (-3.6, 1.6, .1), (-2.6, 3.6, .1), (-4.1, 3.3, .1)], 3, 3.6)
    _hills([(1.6, 4.4, 1.8, 1.5), (3.9, 3.7, 1.0, 1.6)], (GREEN, LIME), 3, 0)
    lush(zf, [(3.4, -.4, 1.0), (4.0, .6-1.0, .9), (-3.8, -.2, 1.0), (2.4, -1.2, .8), (-3.3, -1.3, .8)], 1)
    slabs_(zf, STEP[:2])
    deco(zf, 'bench', 1, skip=('pine',))
    with at(3):
        cherry(3.6, -2.6, zf(3.6, -2.6), 2.4, 4)
    with at(2):
        deer(2.0, -2.9, zf(2, -2.9), 1.05, .3, True)


def science():
    ground(pave=ALL)
    z = .15
    g = C(.04, .008, 3)
    x, y = 1.0, 1.9
    g.add(C.spun((x, y, z), [(0, 2.85), (1.8, 2.8), (2.05, 2.86)]), '#dfe4ea')
    g.dab(C.spun((x, y, z+.35), [(0, 3.4), (1.2, 3.4)]), '#5fa0cc', .02)
    for k in range(17):
        a = -pi-.2+(pi+.5)*k/16
        g.add(C.cap((x+2.83*math.cos(a), y+2.83*math.sin(a), z+.3), (x+2.83*math.cos(a), y+2.83*math.sin(a), z+1.6), .07), '#fff8ee', .02)
    g.add(C.hoop((x, y, z+2.05), 2.78, .17), '#fff8ee', .03)
    g.add(C.ell((x, y+.1, z+2.0), (2.15, 2.15, 2.25)), '#7fb4dc', .02)
    for k in range(-3, 4):
        t = k/3.8
        w = math.sqrt(1-t*t)
        g.add(C.rope([(x+2.17*w*math.cos(a), y+.1+2.17*t, z+2.0+2.27*w*math.sin(a)) for a in LIN(.1, pi-.1, 15)], .05), '#e8f4fa', .01)
        g.add(C.rope([(x+2.17*t, y+.1+2.17*w*math.cos(a), z+2.0+2.27*w*math.sin(a)) for a in LIN(.1, pi-.1, 15)], .05), '#e8f4fa', .01)
    g.bake(.038, GLASS())
    r = C(.04, .005, 4)                                          # 로켓
    X, Y = -2.6, .4
    r.add(C.spun((X, Y, z), [(0, .5), (.25, .62), (4.6, .62), (5.6, .46), (6.3, .20), (6.5, .06)]), '#fffaf2')
    r.dab(C.spun((X, Y, z+4.7), [(0, .9), (.22, .9)]), '#e0403a', .01)
    r.dab(C.spun((X, Y, z+1.0), [(0, .9), (.22, .9)]), '#3f7fd0', .01)
    for q in (-1, 1):
        r.add(C.spun((X+q*.86, Y-.05, z), [(0, .26), (.15, .33), (2.4, .33), (2.9, .22), (3.2, .06)]), '#e6eaf0', .03)
        r.dab(C.spun((X+q*.86, Y-.05, z+2.3), [(0, .5), (.2, .5)]), '#e0403a', .01)
    for a in (-pi/2, .3, pi-.3):
        r.add(C.brick((X+.72*math.cos(a), Y+.72*math.sin(a), z+.55), (.30, .07, .45), .06, (0, 0, a)), '#3f7fd0', .02)
    r.dab(C.ell((X, Y-.62, z+3.5), (.20, .15, .20)), '#e0403a', .008)
    r.dab(C.ell((X, Y-.62, z+3.38), (.195, .15, .11)), '#2f5cae', .008)
    r.bake(.032, TOY())
    with at(1):
        o = C(.02, .004, 5)                                      # 지구본과 궤도
        x, y = .3, -1.9
        o.add(C.spun((x, y, z), [(0, .55), (.2, .4), (.5, .12), (.7, .12)]), '#d9a53a')
        o.add(C.ell((x, y, z+1.4), .60), '#4f94d8')
        for u, v, w, q in ((-.25, -.5, .15, .28), (.25, -.45, -.1, .24), (.0, -.35, .45, .2)):
            o.dab(C.ell((x+u, y+v, z+1.4+w), q), '#7fc45a', .03)
        o.add(C.hoop((x, y, z+1.4), .95, .055, (.5, .3, 0)), '#ffc52e', .01)
        o.add(C.hoop((x, y, z+1.4), .95, .055, (1.3, -.5, 0)), '#ffd86a', .01)
        o.add(C.ell((x-.86, y-.2, z+1.7), .13), '#ff8a5a', .01)
        o.bake(.028, TOY())
    with at(2):
        s = C(.03, .004, 6)
        s.add(C.brick((-3.3, -2.3, 1.35), (.28, .22, .28), .10), '#ffd04a')
        for q in (-1, 1):
            s.add(C.brick((-3.3+q*.75, -2.3, 1.35), (.38, .05, .25), .05), '#4f7fd0', .02)
        s.add(C.cap((-3.3, -2.3, .15), (-3.3, -2.3, 1.1), .05), '#c7c2d2', .01)
        s.bake(.028, TOY())
    with at(3):
        k = C(.03, .006, 7)
        X, Y = 3.0, -2.6
        for a in (-2.4, -.7, 1.2):
            k.add(C.cap((X, Y, 1.35), (X+.55*math.cos(a), Y+.5*math.sin(a), z), .08), '#a8683f')
        k.add(C.cap((X-.6, Y-.1, 1.35), (X+.6, Y+.05, 1.95), .25, .32), '#ffc52e')
        k.add(C.cap((X+.55, Y+.04, 1.92), (X+.75, Y+.07, 2.02), .37), '#d97a3a', .01)
        k.bake(.028, TOY())
    bush([(4.0, -.2, .1, 1.0, 1), (-3.9, 2.4, .1, 1.1, 1), (-3.9, 1.3, .1, .9, 1)], 4)
    grove([(-3.6, 3.7, .1, 1.3), (4.1, 3.9, .1, 1.1)], GREEN, 3)
    town('none', 1, skip=('parasol',))


def spa():
    zf = ground(water=oval(.2, -.1, 2.9, 2.0), sea='pond', foam=0, waves=.4)
    rr = random.Random(3)
    rocks([(.2+3.15*math.cos(a), -.1+2.25*math.sin(a), .1, rr.uniform(.48, .72)) for a in LIN(0, 2*pi, 19, endpoint=False)], 4)
    crane_bird(-1.0, .3, .05, 1.9, .35)
    crane_bird(.7, .5, .05, 1.8, -.35, True)
    tree(-2.6, 2.7, zf(-2.6, 2.7), 4.4, RED, 3, 1.25)
    tree(.4, 3.7, zf(.4, 3.7), 3.6, RED, 5, 1.2)
    b = C(.03, .006, 3)                                          # 대나무 물받이
    b.add(C.cap((3.4, 1.7, 0), (3.4, 1.7, 1.7), .16), '#b8c45a')
    b.add(C.cap((3.7, 1.9, 1.75), (2.2, .9, 1.35), .17), '#cdd66a', .02)
    b.add(C.hoop((3.4, 1.7, 1.2), .16, .05), '#8d9a3a', .01)
    b.bake(.030, TOY())
    w = C(.04, .006, 4)
    w.add(C.rope([(2.25, .92, 1.3), (2.05, .8, 1.1), (1.98, .75, .5), (1.95, .72, 0)], [.09, .13, .14, .22]), '#e8fbff')
    for k in range(5):
        w.add(C.ell((1.95+.28*math.cos(k*1.3), .72+.22*math.sin(k*1.3), .05), .14), '#ffffff')
    w.bake(.030, WET())
    for x, y, s in ((-.3, -.9, .7), (1.2, -.6, .6)):
        smoke(x, y, .15, s)
    grove(on(zf, [(-4.0, 1.4, 1.2), (3.9, 3.3, 1.4), (2.4, 3.9, 1.4), (-.9, 4.3, 1.2), (-4.1, 3.6, 1.2)]), (GREEN, LIME), 3)
    lush(zf, [(-3.7, -1.4, .9), (3.8, -1.2, .9), (4.1, .3, .9)], 1, 1)
    slabs_(zf, STEP[:2])
    with at(2):
        pavilion(-3.4, -3.0, zf(-3.4, -3), .95)
    deco(zf, 'none', 1, skip=('pine', 'lamp'))
    with at(3):
        cherry(3.7, -2.7, zf(3.7, -2.7), 2.5, 4)
        bench(2.6, -3.7+.3, zf(2.6, -3.4), 1.05)
        person(-.8, -3.0, zf(-.8, -3), 1.25, 1)


def stadium_():
    ground(pave=ALL)
    _stadium(0, 1.1, .15, 4.0, 3.15, 2.2, '#ffe0a0', ('#5b78c8', '#8a9fe0'), None, '#fff8ee', 0, 20)
    r = C(.05, .008, 3)                                          # 천막 지붕
    for k in range(40):
        a = 2*pi*k/40
        if abs(a-pi*1.5) < .0:
            continue
        x, y = math.cos(a), math.sin(a)
        r.add(C.rope([(4.35*x, 1.1+3.45*y, 2.15), (3.9*x, 1.1+3.08*y, 2.75), (2.75*x, 1.1+2.15*y, 3.0)], [.25, .30, .22]), '#fff8ee' if k % 2 else '#e4e2ea', .06)
    r.add(C.hoop((0, 1.1, 3.05), 2.7, .13, squash=.785), '#fff8ee', .03)
    for k in range(8):
        a = 2*pi*k/8+pi/8
        x, y = 4.0*math.cos(a), 1.1+3.15*math.sin(a)
        r.add(C.spun((x, y, 2.5), [(0, .34), (.7, .12), (1.3, .05)]), '#dfe2ea', .04)
        r.add(C.ell((x, y, 3.85), .12), '#ff6f5a', .01)
    r.bake(.040, TOY())
    stairs(0, -3.2, -2.1, .15, .7, .9, n=3)
    town('flags', 1, skip=('parasol',))
    with at(1):
        _ball(-3.1, -2.6, .15, .55)
    with at(2):
        _cup(-2.1, -3.7, .15, 1.25)
        flags([(2.0, -2.4, .15)], ('#e0403a',), 2.4)


def trail_():
    zf = ground(tone='deep', way=_trail([(.2, -5.2), (-.4, -3.4), (-1.0, -1.8), (.2, -.4), (.8, 1.4), (1.6, 3.0), (2.0, 4.8)], .85), way_col=('#a8502f', '#d4703f'), hills=lambda x, y: 2.6*np.clip((y+2.6)/6.6, 0, 1.1))
    st = C(.03, .010, 3)                                         # 황톳길 나무 계단
    for i in range(10):
        t = i/9
        x, y = .1+1.7*t, -.4+4.4*t
        st.add(C.cap((x-.62, y, zf(x, y)+.05), (x+.62, y, zf(x, y)+.05), .12), ('#b8743f', '#a0602f')[i % 2])
    st.bake(.032, WOOD())
    rr = random.Random(3)
    for x, y, h, k in ((-3.6, 1.6, 4.0, 1), (-2.4, 3.4, 4.0, 2), (-.6, 4.0, 3.6, 3), (3.6, 1.8, 3.8, 4), (3.7, 3.8, 3.8, 5), (-3.9, -.6, 3.2, 6), (3.9, -.2, 2.8, 7)):
        tree(x, y, zf(x, y), h, (GREEN, LIME)[k % 2], k, 1.1)
    grove(on(zf, [(-2.0, 1.2, 1.2), (-1.3, 2.4, 1.1), (2.6, .9, 1.1), (2.4, 2.4, 1.1), (-2.7, .0, 1.0)]), (GREEN, LIME), 3)
    person(-.3, -1.2, zf(-.3, -1.2), 2.0, 2)
    s = C(.03, .008, 4)                                          # 이정표
    for X, Y, c in ((-2.4, -1.7, '#d98f4e'), (2.0, -.6, '#e8a86a')):
        Z = zf(X, Y)
        s.add(C.cap((X, Y, Z-.1), (X, Y, Z+1.35), .10), '#a8683f')
        s.add(C.brick((X+.2, Y-.12, Z+1.1), (.55, .08, .19), .07), c, .02)
        s.add(C.brick((X+.76, Y-.12, Z+1.1), (.14, .08, .14), .04, (0, pi/4, 0)), c, .03)
    s.bake(.030, WOOD())
    lush(zf, [(-2.9, -2.4, .9), (2.8, -1.6, .9), (3.8, -1.6, .8), (.9, -2.3, .7)], 1)
    rocks([(1.6, -1.6, .2, .5), (-1.9, -.9, .4, .5)], 4)
    with at(2):
        footbridge(-2.6, -3.3, zf(-2.6, -3.3)-.05, .95)
    deco(zf, 'none', 1, skip=('pine', 'lamp'), first=(1.5, -4.2))
    with at(3):
        pavilion(3.4, -3.3, zf(3.4, -3.3), .9)
        person(.7, -2.9, zf(.7, -2.9), 1.3, 1)


globals()['dam'] = dam_
globals()['stadium'] = stadium_
globals()['trail'] = trail_
