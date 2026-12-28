"""천안 12곳."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY, _twin, _memorial
from charm import SIG, blob, coil, hanbok, hotpot
from cities.more import fire


def _ball(x, y, z, r=.42):
    b = C(.0, .002, 2)
    b.add(C.ell((x, y, z+r), r), '#fffdf6')
    for a, e in ((-pi/2, .5), (-pi/2-1.1, .15), (-pi/2+1.1, .15), (-pi/2-.6, 1.15), (-pi/2+.6, 1.15), (-pi/2, -.35)):
        b.dab(C.ell((x+r*math.cos(e)*math.cos(a), y+r*math.cos(e)*math.sin(a), z+r+r*math.sin(e)), r*.30), '#3c4250', .012)
    b.bake(.024, TOY())


def _cup(x, y, z, s=1.0):
    g = C(.03, .004, 3)
    g.add(C.brick((0, 0, .14), (.34, .30, .14), .08), '#8d5533')
    g.add(C.spun((0, 0, .26), [(0, .24), (.14, .12), (.32, .11), (.46, .30), (.80, .42), (1.0, .44)]), '#ffc52e')
    g.cut(C.ell((0, 0, 1.32), (.34, .34, .26)), '#e8a020', .02)
    for q in (-1, 1):
        g.add(C.hoop((q*.44, 0, .92), .19, .055, (pi/2, 0, 0)), '#ffc52e', .02)
    put(g.bake(.026, TOY()), x, y, z, 0, s)


def casport():
    ground(pave=ALL)
    stadium(0, 1.1, .15, 3.95, 3.1, 2.1, '#eee6d8', ('#4f94d0', '#74aee0'), '#d9785c', '#fff8ee', 4)
    r = C(.05, .008, 3)                                          # 물결 지붕 두 자락
    for q in (-1, 1):
        for i in range(15):
            a = pi/2+q*(.55+1.1*i/14)
            x, y = 3.98*math.cos(a), 1.1+3.12*math.sin(a)
            h = 2.55+.85*math.sin(pi*i/14)
            r.add(C.rope([(x*1.04, 1.1+(y-1.1)*1.04, 2.0), (x*.99, 1.1+(y-1.1)*.99, h), (x*.76, 1.1+(y-1.1)*.76, h+.35)], [.19, .21, .19]), '#4f94d8' if i % 2 else '#7fb8ea', .06)
    r.bake(.038, TOY())
    stairs(0, -3.1, -1.9, .15, .75, .9, n=4)
    town('flags', 1, skip=('parasol',))
    with at(1):
        _ball(-3.0, -2.6, .15, .55)
    with at(2):
        _cup(-2.0, -3.7, .15, 1.25)


def gakwon():
    zf = ground(way=WAY(-1.8, .85))
    buddha(0, 1.5, .15, 2.35, '#5fa793', None, True, '#c9a24a')
    for x, y, h in ((-3.5, .8, 3.8), (3.5, 1.2, 4.2), (-3.6, 3.0, 3.6), (3.7, 3.2, 3.4), (3.8, -.8, 2.6), (-3.9, -.9, 2.6)):
        cherry(x, y, zf(x, y), h, int(abs(x*7)+y+5))
    lantern(-2.2, -1.4, zf(-2.2, -1.4), 1.45)
    lantern(2.2, -1.4, zf(2.2, -1.4), 1.45)
    slabs_(zf)
    deco(zf, 'bench', 1, skip=('lamp', 'pine'))
    with at(2):
        g = C(.03, .01, 3)
        g.add(C.brick((2.5, -3.0, .32), (.48, .42, .24), .12), '#cdbfae')
        g.bake(.034, STONE())
        lotus(2.5, -3.0, .5, .85, ('#ff6f8f', '#ffb3c8'))


def gwangdeok():
    """광덕사: 절 앞에 가지를 벌린 호두나무와 데굴데굴 호두."""
    zf = ground(tone='deep', way=WAY(-1.6), hills=lambda x, y: .5*np.clip((y-.8)/1.6, 0, 1))
    g = C(.16, .03, 3)
    g.add(C.rope([(.9, 1.5, -.1), (.8, 1.5, 1.2), (.9, 1.5, 2.4), (.8, 1.5, 3.6)], [.95, .70, .60, .42]), '#a5785a')
    for a, b in ((-1.7, 4.3), (1.6, 4.1), (-.7, 4.8), (.7, 4.9)):
        g.add(C.rope([(.85, 1.5, 2.3), (.85+a*.55, 1.45, 3.3), (.85+a, 1.4, b)], [.42, .30, .20]), '#a5785a')
    for k in range(7):
        a = 2*pi*k/7
        g.add(C.rope([(.9, 1.5, .5), (.9+.9*math.cos(a), 1.5+.8*math.sin(a), .15), (.9+1.4*math.cos(a), 1.5+1.2*math.sin(a), 0)], [.34, .24, .12]), '#96694e')
    g.bake(.042, WOOD())
    f = C(.08, .02, 4)
    rr = random.Random(3)
    for i in range(118):
        a, b = rr.uniform(0, 2*pi), math.asin(rr.uniform(-.45, 1))
        f.add(C.ell((.8+2.9*math.cos(b)*math.cos(a), 1.6+2.0*math.cos(b)*math.sin(a), 5.1+1.6*math.sin(b)), rr.uniform(.42, .62)), GREEN[i % 3] if i % 4 else LIME[i % 3])
    f.bake(.048, LEAF())
    n = C(.02, .008, 5)                                          # 가지에 달린 초록 호두
    for i in range(13):
        a = pi*(1.02+.96*i/12)
        n.add(C.ell((.8+2.6*math.cos(a), 1.6+2.05*math.sin(a), 4.15+.75*math.sin(i*1.9)), (.23, .22, .25)), ('#b9d45c', '#cfe27a')[i % 2])
    n.bake(.030, TOY())

    def nut(x, y, k, open_=False):                               # 바닥에 구르는 호두
        w = C(.02, .012, int(k*9))
        z = zf(x, y)
        w.add(C.ell((x, y, z+.62*k), (.70*k, .62*k, .64*k)), '#d29a5c')
        w.add(C.rope([(x+.02*k, y-.60*k*math.cos(t), z+.62*k+.66*k*math.sin(t)) for t in LIN(-1.2, 1.5, 9)], .07*k), '#b97e42', .02)
        for i in range(7):
            u = -.52+.17*i
            w.dab(C.rope([(x+u*k+.05*k*math.sin(j*2+i), y-.62*k*math.sqrt(max(.05, 1-(u/.7)**2-(v/.68)**2)), z+.62*k+v*k) for j, v in enumerate(LIN(-.45, .45, 6))], .035*k), '#a86c36', .02)
        w.bake(.028, TOY())
    nut(-2.2, -1.3, 1.35)
    nut(-3.4, -.7, .95)
    nut(2.7, -1.6, 1.05)
    hall(-2.75, 2.7, zf(-2.75, 2.4)-.05, 1.15, .55, 1.0, 3, (.46, .44, .82, .74, .30), 4, steps=1, tile='#5d6470')
    pagoda(3.55, .9, zf(3.55, .9)-.05, 3, .62, .72)
    lush(zf, [(-4.0, 1.2, .9), (3.9, -.4, .8), (.9, -.9, .7)], 1, 1)
    slabs_(zf)
    with at(1):
        nut(3.5, -3.2, .85)
        nut(1.6, -3.0, .60)
    garden(zf, hedge=[(1, -3.7, -3.9)], azalea=[(2, 1.7, -4.1)], lamp_=[(2, -1.5, -3.5)], cherry_=[(3, 3.8, -4.0+.2, 1.9)])
    with at(2):
        person(-2.7, -3.0, zf(-2.7, -3), 1.3, 0)
    with at(3):
        person(2.5, -4.0, zf(2.5, -4), 1.25, 1)


def hongdae():
    ground(pave=ALL)
    z = .15
    g = C(.04, .008, 3)
    x, y = .1, 1.7
    g.add(C.spun((x, y, z), [(0, 2.9), (2.0, 2.85), (2.25, 2.9)]), '#e9e2d6')
    g.dab(C.spun((x, y, z+.35), [(0, 3.4), (1.45, 3.4)]), '#6f9fc4', .02)
    for k in range(15):
        a = -pi-.15+(pi+.3)*k/14
        g.add(C.cap((x+2.88*math.cos(a), y+2.88*math.sin(a), z+.3), (x+2.88*math.cos(a), y+2.88*math.sin(a), z+1.85), .075), '#fff8ee', .02)
        if k % 3 == 1:
            g.dab(C.ell((x+2.88*math.cos(a+.1), y+2.88*math.sin(a+.1), z+1.0), (.2, .2, .45)), '#ffe08a', .02)
    g.add(C.hoop((x, y, z+2.28), 2.86, .16), '#fff8ee', .03)
    g.add(C.spun((x+.6, y+.3, z+2.2), [(0, 1.75), (.9, 1.7), (1.05, 1.78)]), '#f3ece0', .03)
    g.add(C.ell((x+.6, y+.3, z+3.3), (1.68, 1.68, 1.75)), '#cdd8e2', .02)
    g.cut(C.brick((x+.75, y-1.2, z+4.3), (.42, 1.6, 1.3), .2, (.5, 0, .2)), '#4a5a78', .03)
    g.add(C.ell((x-1.7, y+.1, z+2.35), (.85, .85, .80)), '#d5dfe8', .02)
    g.add(C.ell((x-2.2, y-1.0, z+2.3), (.5, .5, .46)), '#d5dfe8', .02)
    g.bake(.038, TOY())
    t = C(.03, .006, 4)
    t.add(C.cap((x+.65, y-.2, z+3.9), (x+1.2, y-1.4, z+5.4), .30, .34), '#fff3dc')
    t.add(C.cap((x+1.1, y-1.18, z+5.15), (x+1.28, y-1.55, z+5.6), .39), '#4f7fb8', .01)
    t.bake(.032, TOY())
    stairs(-.2, -2.2, -1.1, z, z+.45, .95, n=3)
    d = C(.03, .006, 5)
    d.add(C.brick((-.2, -1.15, z+.85), (.72, .16, .55), .16), '#fff8ee')
    d.dab(C.brick((-.2, -1.32, z+.85), (.52, .12, .42), .10), '#ffe08a', .012)
    d.bake(.030, TOY())
    grove([(-3.9, 2.8, .1, 1.3), (-4.1, 1.0, .1, 1.1), (4.1, 3.0, .1, 1.2), (4.1, .9, .1, 1.0)], DARK, 3)
    with at(2):
        s = C(.03, .004, 6)                                      # 둥둥 뜬 인공위성
        s.add(C.brick((-3.2, -1.4, 1.7), (.30, .24, .30), .10), '#ffd04a')
        for q in (-1, 1):
            s.add(C.brick((-3.2+q*.82, -1.4, 1.7), (.42, .05, .27), .05), '#4f7fd0', .02)
            for k in (-.2, .1):
                s.dab(C.brick((-3.2+q*.82+k, -1.47, 1.7), (.018, .05, .25), .01), '#bfe0f5', .006)
        s.add(C.cap((-3.2, -1.4, 2.0), (-3.2, -1.5, 2.3), .05), '#d5dfe8', .01)
        s.add(C.ell((-3.2, -1.52, 2.36), (.2, .1, .2)), '#fff3dc', .01)
        s.add(C.cap((-3.2, -1.4, .15), (-3.2, -1.4, 1.4), .05), '#c7c2d2', .01)
        s.bake(.028, TOY())
    with at(3):
        k = C(.03, .006, 7)                                      # 망원경
        X, Y = 2.6, -2.9
        for a in (-2.4, -.7, 1.2):
            k.add(C.cap((X, Y, 1.25), (X+.55*math.cos(a), Y+.5*math.sin(a), z), .08), '#a8683f')
        k.add(C.cap((X-.55, Y-.1, 1.25), (X+.55, Y+.05, 1.75), .24, .30), '#ffc52e')
        k.add(C.cap((X+.5, Y+.04, 1.72), (X+.68, Y+.07, 1.80), .35), '#d97a3a', .01)
        k.add(C.cap((X-.62, Y-.11, 1.22), (X-.82, Y-.14, 1.13), .13), '#8d5533', .01)
        k.bake(.028, TOY())
    town('none', -1, skip=('parasol',))


def kyore():
    zf = ground(way=WAY(-1.2, .85))
    _memorial(1.0, 2.2, .15, 2.7, 1.2, 1.9, '#6f8a99')
    _twin(-2.3, .8, .15, 10.4, 1.1)
    stairs(1.0, -.1, .85, .1, .4, 1.0, n=3)
    grove(on(zf, [(3.9, .4, 1.3), (2.6, -.4, 1.0), (-4.1, 3.4, 1.4), (-3.9, -.9, 1.1), (4.2, 1.8, 1.0)]), DARK, 3)
    lush(zf, [(-3.4, -1.5, .9), (-1.0, -1.1, .8), (3.3, -.9, .9), (4.0, -1.4, .8)], 1, 1)
    slabs_(zf)
    with at(1):
        taegeuk(2.0, -1.3, zf(2, -1.3), 2.6, 1.15)
    deco(zf, 'cherry', -1, skip=('pine',))
    with at(3):
        bench(2.2, -4.0, zf(2.2, -4), 1.05)


def oven():
    zf = ground(way=trail([(.2, -5.2), (.3, -3.4), (.4, -1.4)], .6))
    g = C(.12, .030, 3)                                          # 화덕처럼 둥근 빵집
    g.add(C.ell((.2, 1.6, 1.0), (2.9, 1.95, 2.3)), '#f0d9ae')
    g.add(C.ell((-2.0, 1.0, .7), (1.15, 1.2, 1.35)), '#e8cc9c')
    g.dab(C.ell((-1.95, .0, .95), (.52, .5, .50)), '#5a3426', .03)
    g.dab(C.ell((-1.95, -.1, .80), (.36, .5, .28)), '#ffb03a', .05)
    for k in range(9):
        a = pi*k/8
        g.add(C.ell((-1.95+.60*math.cos(a), -.12, .85+.60*math.sin(a)), (.18, .16, .15)), ('#d9805c', '#c96a4a')[k % 2], .03)
    for x, z_, r in ((1.6, 1.7, .52), (.0, 2.75, .36)):
        g.add(C.cap((x, .0+(.35 if r < .5 else -.05), z_), (x, .5, z_), r), '#a8683f', .02)
        g.dab(C.cap((x, -.9, z_), (x, .9, z_), r*.74), '#ffdf8a', .015)
        g.dab(C.cap((x-r, -.35, z_), (x+r, -.35, z_), .05), '#a8683f', .01)
        g.dab(C.cap((x, -.35, z_-r), (x, -.35, z_+r), .05), '#a8683f', .01)
    g.add(C.brick((.4, -.25, .95), (.55, .16, .85), .50), '#b8743f', .03)
    for u in (-.22, .08, .34):
        g.dab(C.cap((.36+u, -.5, .2), (.36+u, -.5, 1.8), .02), '#8d5533', .01)
    g.add(C.ell((.72, -.46, .95), .07), '#ffd04a', .01)
    for x, y, r in ((-.6, -.3, .3), (1.4, -.25, .32), (2.3, .1, .3), (-2.9, .5, .3)):
        g.add(C.ell((x, y, .22), (r*1.3, r, r)), '#c9b9a4', .05)
    g.bake(.040, TOY())
    r_ = C(.08, .022, 4)                                         # 꽃 핀 풀 지붕
    rr = random.Random(3)
    for i in range(120):
        a, b = rr.uniform(0, 2*pi), math.asin(rr.uniform(.52, 1))
        x, y, z_ = .2+3.15*math.cos(b)*math.cos(a), 1.65+2.25*math.cos(b)*math.sin(a), 1.35+2.35*math.sin(b)
        r_.add(C.ell((x, y, z_), rr.uniform(.30, .44)), GREEN[i % 3] if i % 3 else LIME[i % 3])
    r_.bake(.044, LEAF())
    f = C(.02, 0, 5)
    for i in range(46):
        a, b = rr.uniform(-pi, 0), math.asin(rr.uniform(.55, 1))
        p = (.2+3.4*math.cos(b)*math.cos(a), 1.65+2.5*math.cos(b)*math.sin(a), 1.4+2.65*math.sin(b))
        for k in range(5):
            q = 2*pi*k/5
            f.add(C.ell((p[0]+.10*math.cos(q), p[1]-.03, p[2]+.10*math.sin(q)), .085), ('#ff9dbd', '#fff0f4', '#ffd0dc')[i % 3])
        f.add(C.ell((p[0], p[1]-.09, p[2]+.03), .055), '#ffd04a', .005)
    f.bake(.028, TOY())
    c = C(.03, .012, 6)
    for j in range(3):
        for k in range(4):
            a = pi/4+k*pi/2
            c.add(C.brick((1.1+.3*math.cos(a), 1.9+.3*math.sin(a), 3.75+.34*j), (.30, .30, .17), .10), ('#d9805c', '#c96a4a', '#e8957a')[(j+k) % 3])
    c.add(C.brick((1.1, 1.9, 4.75), (.72, .72, .12), .10), '#fff0d8', .02)
    c.bake(.034, STONE())
    smoke(1.1, 1.9, 5.05, 1.15)
    b = C(.05, .008, 7)                                          # 빵 바구니
    b.add(C.ell((-2.6, -1.4, .3), (.85, .55, .30)), '#c98a55')
    for i in range(6):
        b.add(C.ell((-3.1+.22*i, -1.4+.12*(i % 2), .72), (.17, .36, .20), (.7, 0, .1*i)), ('#e8a652', '#d98f3e')[i % 2], .02)
        b.dab(C.rope([(-3.1+.22*i-.1, -1.62, .8), (-3.1+.22*i+.1, -1.55, .9)], .03), '#f7d9a0', .01)
    b.add(C.ell((2.2, -1.1, .3), (.6, .45, .28)), '#c98a55')
    for i in range(5):
        b.add(C.ell((1.85+.18*i, -1.15+.1*(i % 2), .66), (.22, .22, .17)), ('#e8a652', '#f0b86a')[i % 2], .02)
    b.bake(.030, TOY())
    oldpine(-3.9, 3.2, zf(-3.9, 3.2), 3.8, 2)
    cherry(3.7, .4, zf(3.7, .4), 3.0, 5)
    slabs_(zf, ((.25, -4.5), (.3, -3.8), (.3, -3.1), (.4, -2.4)), .40)
    deco(zf, 'cherry', 1, skip=('pine', 'lamp'), first=(1.2, -4.1))
    with at(2):
        parasol(3.0, -2.6, zf(3, -2.6), 1.1, ('#4fa38f', '#fff3dc'))


def samgeori():
    """천안삼거리: 능수버들이 늘어진 세 갈래 길에서 흥타령 춤판이 벌어졌다."""
    a = trail([(0, -5.4), (.1, -3.4), (0, -1.2)], .62)
    b = trail([(0, -1.4), (-1.6, -.2), (-3.4, .6), (-5.4, 1.0)], .55)
    c = trail([(0, -1.4), (1.8, -.5), (3.4, -.1), (5.4, 0)], .55)
    zf = ground(way=lambda x, y: np.minimum(np.minimum(a(x, y), b(x, y)), c(x, y)), hills=lambda x, y: .35*np.clip((y-.8)/1.6, 0, 1))
    willow(-.4, 2.5, zf(-.4, 2.5), 6.3, 3)
    willow(-3.7, 3.4, zf(-3.7, 3.4), 3.9, 5)
    p = C(.03, .012, 3)                                          # 영남루
    for x in (1.95, 3.05, 4.15):
        for y in (1.35, 2.5):
            p.add(C.cap((x, y, .1), (x, y, 1.25), .13), '#c4483a')
    p.add(C.brick((3.05, 1.95, 1.2), (1.35, .80, .12), .10), '#b8743f', .02)
    p.bake(.034, TOY())
    hall(3.05, 1.95, 1.05, 1.15, .52, .95, 3, (.44, .42, .74, .76, .28), 4, base=False, open_=True, rail=True, tile='#4f6b78')
    s = C(.03, .008, 4)                                          # 세 갈래 이정표
    X, Y = 1.05, -1.75
    s.add(C.cap((X, Y, 0), (X, Y, 2.5), .13, .11), '#a8683f')
    for h, q, c_ in ((2.10, 1, '#f0b05a'), (1.68, -1, '#e88a5a'), (1.26, 1, '#8fc46a')):
        s.add(C.brick((X+q*.34, Y-.14, h), (.66, .08, .17), .06), c_, .02)
        s.add(C.brick((X+q*1.02, Y-.14, h), (.14, .08, .14), .04, (0, pi/4, 0)), c_, .03)
    s.add(C.ell((X, Y, 2.6), .17), '#ffd04a', .02)
    s.bake(.028, WOOD())
    for x, y, t, k, q in ((-2.7, -1.5, '#ffe08a', '#e8503a', .15), (-1.45, -2.1, '#fff6e6', '#4f94d0', 0), (-3.4, -2.8, '#ffd0dc', '#3fae96', .2)):
        hanbok(x, y, zf(x, y), 1.18, q, t, k, 2)
    lush(zf, [(-4.0, -.5, .8), (4.0, -.9, .8), (2.4, .35, .7)], 1, 1)
    slabs_(zf, ((0, -4.5), (.05, -3.8), (.1, -3.1)))
    with at(1):
        hanbok(-2.0, -3.4, zf(-2, -3.4), 1.12, .1, '#c9e6a8', '#b07fcf', 2)
    garden(zf, hedge=[(1, 2.4, -3.9)], azalea=[(2, 3.6, -2.3)], cherry_=[(3, 3.9, -3.5, 2.1)])
    with at(2):
        SIG['janggu'](-.8, -3.9, zf(-.8, -3.9), .72)
    with at(3):
        from cities.more import lanterns
        lanterns([(-3.9+.9*i, -.4, 3.1-.5*math.sin(pi*i/9)) for i in range(10)])


def seongseong():
    L = area([(-5.6, 5.6), (-5.6, .4), (-3.8, -.6), (-3.0, .8), (-1.8, 2.4), (.4, 3.2), (3.0, 3.3), (5.6, 2.8), (5.6, 5.6)])
    F = area([(-5.6, -4.0), (-2.8, -4.3), (1.8, -4.4), (3.4, -3.6), (4.2, -1.8), (5.6, -1.4), (5.6, -5.8), (-5.6, -5.8)])
    zf = ground(water=lambda x, y: -np.minimum(L(x, y), F(x, y)), sea='pond', foam=0, waves=.5, top=.3)
    beamway([(-4.2, 1.9, .6), (-2.6, 1.7, 1.15), (-.4, 1.5, 1.55), (1.8, 1.5, 1.45), (3.4, 1.7, 1.0), (4.6, 2.1, .6)], .55, '#d9805c', '#f0a884', 1.1, -.1, True, .5)
    f = C(.04, .006, 3)                                          # 다리 아래 분수
    for i in range(11):
        x = -2.6+.56*i
        f.add(C.rope([(x, .85, 1.1), (x, .55, 1.0), (x, .25, .5), (x, .15, .02)], [.05, .075, .085, .13]), ('#e8fbff', '#ffd6e8', '#d8e8ff', '#fff3c4')[i % 4])
    f.bake(.032, WET())
    willow(-3.3, 3.4, zf(-3.3, 3.4), 5.0, 3)
    grove(on(zf, [(-.9, 3.9, 1.5), (.7, 4.3, 1.4), (2.2, 4.2, 1.5), (3.6, 3.9, 1.4), (4.3, 4.6, 1.2)]), (GREEN, ORANGE, LIME), 3)
    rocks([(-3.9, -.9, .1, .8), (-3.2, -.6, .05, .6), (3.6, -2.6, .1, .7)], 4)
    pads([(-.6, -1.6, .42), (.3, -2.1, .36), (1.1, -1.5, .38), (-.2, -2.7, .32), (.9, -2.7, .3), (-1.3, -2.2, .32)], 3)
    crane_bird(-2.6, -1.8, .05, 1.35, .4, False, False)
    crane_bird(2.4, -.6, .05, 1.15, -.4, False, False)
    reeds([(3.9, -.9, .1), (4.2, -2.0, .2), (-4.2, -3.4, .2), (3.0, -3.4, .1)], 3, 1.3)
    with at(1):
        lush(zf, [(-3.4, -4.4, .8), (2.4, -4.4, .7)], 1, 1)
        crane_bird(1.9, -3.0, .05, 1.1, .3, True, False)
    with at(2):
        lamp([(-1.4, -4.4, .25), (3.9, -3.6, .25)], 1.5)
        footbridge(-2.6, -3.1, .1, .95)
    with at(3):
        lotus(.6, -.9, .0, .6)
        yacht([(-.8, -.4, .8, '#ffd6e8')])
        cherry(3.7, -4.2, zf(3.7, -4.2), 2.1, 4)
        person(.2, -4.6, .3, 1.2, 1)


def sundae():
    """병천순대거리: 보글보글 순댓국 뚝배기와 돌돌 만 순대."""
    ground(pave=ALL)
    z = .15
    for i, (x, w, h, c, q) in enumerate(((-3.15, 1.0, 2.0, '#e8c08a', '#3fae96'), (-.95, .95, 2.3, '#d98a5c', '#e8503a'), (1.2, .95, 2.1, '#f0dfc2', '#4f7fd0'), (3.35, .95, 2.35, '#c97a5a', '#f0a030'))):
        block(x, 3.2, z, w, .75, h, c, '#fff8ea', 2, 2, '#ffdf94', '#8a6a5a', seed=i+3, door=False, lit=.9)
        a = C(.02, .005, i+3)
        for k in range(6):                                       # 줄무늬 차양
            u = x-w*.86+w*1.72*k/5
            a.add(C.rope([(u, 2.42, z+1.28), (u, 1.95, z+1.18), (u, 1.62, z+.92)], .175), q if k % 2 else '#fff3e0', .02)
        a.add(C.brick((x, 2.38, z+1.62), (w*.80, .09, .20), .07), '#fff3dc', .01)   # 간판
        a.add(C.rope([(x-.35, 2.27, z+1.62), (x-.05, 2.27, z+1.68), (x+.32, 2.27, z+1.58)], .085), '#74403c', .01)
        a.bake(.030, TOY())
    hotpot(-1.15, -.55, z, 1.42)
    smoke(-1.4, -.2, z+2.4, 1.0)
    coil(2.45, -.85, z, 1.18)
    grove([(-4.35, 4.3, .1, 1.0), (4.4, 4.3, .1, 1.0)], GREEN, 3)
    with at(1):
        person(.9, -2.3, z, 1.35, 1)
        person(-.1, -2.7, z, 1.25, 2)
    with at(2):
        cart(3.0, -3.3, z, 1.15)
        person(1.9, -3.5, z, 1.3, 0)
    with at(3):
        hotpot(-3.3, -3.2, z, .62)
        person(-2.1, -3.6, z, 1.3, 3)
        from cities.more import lanterns
        lanterns([(-3.9+.87*i, 1.3, 2.9-.35*math.sin(pi*i/9)) for i in range(10)])


def taehak():
    zf = ground(tone='deep', way=trail([(0, -5.2), (.1, -3.6), (-.2, -2.6)], .5), hills=lambda x, y: 1.5*np.clip((y+.2)/4, 0, 1.1))
    def lodge(x, y, z, s, c):                                    # A자 통나무집
        def fn():
            g = C(.03, .010, 3)
            for h in (.0,):
                g.add(C.brick((0, 0, .12), (1.25, 1.15, .12), .10), '#c98a55')
            def tri(p):
                a = np.abs(p[..., 0])/1.02+(p[..., 2]-.2)/2.35
                k = np.maximum(np.maximum((a-1)*.9, np.abs(p[..., 1])-.85), .2-p[..., 2])+.08
                return np.maximum(k, 0)-.08
            g._add(tri, (-1.2, -1, .1), (1.2, 1, 2.7), '#e8b878', .02)
            g.add(C.brick((0, -.88, .72), (.27, .08, .48), .12), '#a8683f', .015)
            g.dab(C.brick((0, -.97, .82), (.17, .08, .28), .07), '#ffdf8a', .01)
            g.add(C.ell((0, -.88, 1.62), (.22, .09, .22)), '#a8683f', .015)
            g.dab(C.ell((0, -.97, 1.62), (.15, .09, .15)), '#ffdf8a', .01)
            for q in (-1, 1):
                for i in range(7):
                    y_ = -1.05+.35*i
                    g.add(C.cap((q*1.32, y_, .10), (0, y_, 2.78), .19, .17), c if i % 2 else tuple(np.minimum(1, lin(c)*1.2)), .04)
            g.add(C.cap((0, -1.15, 2.82), (0, 1.15, 2.82), .13), '#fff0d8', .03)
            for i in range(6):
                g.add(C.cap((-1.2+.48*i, -1.2, .2), (-1.2+.48*i, -1.2, .75), .07), '#c98a55', .02)
            g.add(C.cap((-1.2, -1.2, .72), (1.2, -1.2, .72), .07), '#c98a55', .02)
            g.bake(.034, WOOD())
        wrap(fn, x, y, z, 0, s)
    lodge(-1.5, .7, zf(-1.5, .7), 1.35, '#3f9c94')
    lodge(1.9, 2.6, zf(1.9, 2.6), 1.05, '#3f9c94')
    lodge(3.5, 1.4, zf(3.5, 1.4), .82, '#4fae9f')
    beamway([(.3, -1.3, .7), (1.6, -.9, .95), (2.6, -.1, 1.15), (3.4, .1, 1.25)], .42, '#c98a55', '#a8683f', .7, 0, True)
    for x, y, h in ((-3.9, 2.6, 5.6), (-.2, 3.8, 5.6), (3.9, 3.8, 5.0)):
        oldpine(x, y, zf(x, y), h, int(h*2+x), 1 if x < 0 else -1)
    for x, y, h, k in ((-3.7, -.6, 2.8, 2), (.4, 1.6, 2.4, 4), (-2.6, 3.4, 2.8, 5), (1.2, .1, 2.0, 6), (4.0, -.4, 2.3, 7)):
        tree(x, y, zf(x, y), h, RED if k % 2 == 0 else ('#ee6a5a', '#f58a74', '#d9503f'), k)
    rocks([(-2.9, -1.4, .1, .6), (2.0, -1.9, .1, .6), (-1.2, -1.7, .1, .5)], 4)
    lush(zf, [(-2.0, -2.0, .8), (3.2, -1.5, .9), (1.0, -2.0, .7)], 1, 1)
    slabs_(zf, STEP[:2])
    deco(zf, 'cherry', 1, skip=('pine',))
    with at(2):
        person(-1.0, -2.6, zf(-1, -2.6), 1.25, 1)


def walnut():
    ground(pave=ALL)
    z = .15
    block(.2, 1.7, z, 2.35, 1.6, 3.6, '#c9634a', '#fff3e0', 3, 5, '#ffdf94', '#a8685a', seed=3, arch=True, lit=.9, door=False)
    g = C(.06, .022, 3)                                          # 지붕 위 큰 호두과자
    X, Y, Z = .2, 1.6, z+4.95
    g.add(C.ell((X, Y, Z), (1.55, 1.30, 1.25)), '#e0a24c')
    for k in range(-4, 5):
        t = k/4.6
        w = math.sqrt(1-t*t)
        g.add(C.rope([(X+1.55*t+.10*math.sin(a*5+k), Y+1.32*w*math.cos(a), Z+1.27*w*math.sin(a)) for a in LIN(0, 2*pi, 25)], .16), ('#f0b860', '#d9943e')[k % 2], .07)
    g.add(C.rope([(X-1.6, Y, Z), (X-1.1, Y, Z+.98), (X, Y, Z+1.36), (X+1.1, Y, Z+.98), (X+1.6, Y, Z)], .13), '#c98436', .06)
    g.bake(.036, TOY())
    r = C(.05, .006, 4)                                          # 리본
    for q in (-1, 1):
        r.add(C.ell((X+q*.52, .15, z+3.95), (.50, .22, .30), (0, q*.35, 0)), '#e8503a')
        r.add(C.rope([(X, .1, z+3.9), (X+q*.35, .0, z+3.45), (X+q*.62, -.02, z+3.0)], [.13, .16, .10]), '#d8402f')
    r.add(C.ell((X, .05, z+3.95), (.24, .2, .22)), '#ff7a5f', .02)
    r.bake(.030, TOY())
    a = C(.02, .005, 5)
    for k in range(11):
        a.add(C.rope([(-1.9+.42*k, .15, z+1.62), (-1.9+.42*k, -.45, z+1.48), (-1.9+.42*k, -.85, z+1.14)], .215), '#e8503a' if k % 2 else '#fff6e6', .02)
    a.add(C.brick((.2, -.3, z+.42), (1.85, .42, .38), .14), '#c98a55')
    for i in range(22):
        a.add(C.ell((-1.45+.33*(i % 11), -.38+.24*(i//11), z+.88), (.17, .15, .14)), ('#e8a652', '#d9943e')[i % 2], .01)
    a.bake(.030, TOY())
    with at(1):
        cart(-3.2, -1.6, z, 1.1, 0, ('#e8503a', '#fff6e6'), ('#e8a652', '#d9943e'))
    with at(2):
        b = C(.03, .006, 6)                                      # 호두과자 상자
        x, y = 2.6, -2.7
        b.add(C.brick((x, y, z+.42), (1.15, .75, .42), .12), '#e0402f')
        b.add(C.brick((x, y-.02, z+.42), (.16, .80, .45), .05), '#ffd04a', .01)
        b.cut(C.brick((x, y, z+.85), (1.0, .60, .24), .08), '#fff0d0', .02)
        for i in range(15):
            b.add(C.ell((x-.78+.39*(i % 5), y-.36+.36*(i//3 % 3 if False else i//5), z+.80), (.19, .17, .15)), ('#e8a652', '#d9943e')[i % 2], .02)
        b.add(C.brick((x, y+.85, z+1.25), (1.15, .10, .60), .08, (-.25, 0, 0)), '#e8503a', .02)
        b.add(C.ell((x, y+.72, z+1.3), (.32, .1, .26)), '#e8a652', .02)
        b.bake(.028, TOY())
        person(-1.2, -2.6, z, 1.25, 1)
    lush_ = [(-3.9, 1.0, 1.1), (3.7, 1.4, 1.1), (3.9, .2, 1.0), (-3.8, 2.6, 1.2)]
    bush([(x, y, .1, s, 1) for x, y, s in lush_], 4)
    town('none', 1, skip=('parasol',))
    with at(3):
        person(.2, -2.0, z, 1.25, 0)
        parasol(-2.6, -3.7, z, 1.1)


def yugwan():
    """유관순열사사적지: 태극기를 번쩍 든 유관순 누나와 언덕 위 추모각, 매봉산 봉화."""
    H = lambda x, y: 1.35*np.clip((y-.4)/1.7, 0, 1)
    zf = ground(tone='spring', way=WAY(-2.2, .75), hills=H)
    hall(2.05, 2.9, 1.42, 1.25, .60, 1.05, 3, (.48, .46, .84, .82, .30), 4, True, glow=False, tile='#5d6470', steps=1)
    stairs(2.05, -.1, 1.75, .15, 1.55, .62)
    b = C(.05, .014, 4)                                          # 매봉산 봉화대
    for j, (r, h) in enumerate(((.95, .30), (.82, .75), (.70, 1.15))):
        for i in range(9):
            t = 2*pi*i/9+j*.35
            b.add(C.ell((-3.35+r*math.cos(t), 2.9+r*.9*math.sin(t), 1.35+h), (.34, .30, .26)), ('#c6b7a4', '#a99a8e', '#d8cab6')[(i+j) % 3])
    b.add(C.spun((-3.35, 2.9, 1.3), [(0, .85), (1.35, .62)]), '#a99a8e')
    b.bake(.040, STONE())
    fire(-3.35, 2.85, 2.75, 1.25)
    p = C(.04, .012, 4)
    for r, h, c in ((1.42, .18, '#c6b7a4'), (1.12, .42, '#e0d3c0')):
        p.add(C.spun((-.95, -.35, 0), [(0, r), (h, r*.97)]), c, .02)
    p.bake(.036, STONE())
    hanbok(-.95, -.35, .42, 1.95, .06, '#fffaf2', '#3d3a46', 1, '#fffaf2', True)
    for i, (x, y, k) in enumerate(((-3.1, -1.3, 1.02), (1.25, -1.6, 1.02), (2.5, -1.1, .95))):   # 함께 만세를 부르는 이웃
        hanbok(x, y, zf(x, y), k, 0, ('#fffaf2', '#f3efe6')[i % 2], ('#4b4756', '#6d6878', '#8a8494')[i], 1, '#fffaf2', True, i != 1)
    grove(on(zf, [(-1.6, 4.1, 1.4), (-.3, 4.3, 1.5), (4.1, 3.6, 1.3), (-4.3, 4.1, 1.1)]), DARK, 3)
    lush(zf, [(-4.0, .6, .9), (3.9, .4, .9), (.8, .9, .7)], 1, 1)
    slabs_(zf, STEP[:3])
    garden(zf, hedge=[(1, 2.5, -3.9)], azalea=[(1, -3.6, -2.9), (3, 1.6, -3.2)], cherry_=[(3, -3.8, -3.9, 2.0)])
    with at(1):
        hanbok(3.7, -2.3, zf(3.7, -2.3), .95, 0, '#fffaf2', '#5a5566', 1, '#fffaf2', True)
    with at(2):
        hanbok(-2.2, -3.0, zf(-2.2, -3), 1.0, 0, '#f3efe6', '#4b4756', 1, '#fffaf2', True)
