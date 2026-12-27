"""순천 12곳."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY
from cities.seosan import rounded3
import parts as _p


def dolmen():
    zf = ground(way=WAY(-1.8, .5))
    g = C(.10, .045, 3)
    c = ('#c9bba8', '#b0a293', '#dacdb9')
    for x, y, h, r in ((-2.0, .7, 1.7, .72), (.7, .5, 1.75, .80), (-.8, 1.7, 1.6, .7)):
        g.add(C.cap((x, y, .1), (x+.08, y, h-.35), r, r*.85), c[1])
    g.add(C.ell((-.65, .95, 2.35), (3.0, 1.75, .72), (.02, .05, .05)), c[0], .08)
    g.add(C.ell((-1.5, .7, 2.55), (1.7, 1.2, .62)), c[2], .3)
    g.add(C.ell((.9, 1.2, 2.5), (1.4, 1.1, .55)), c[0], .3)
    for x, r in ((2.75, .30), (3.6, .30)):
        g.add(C.cap((x, -.5, .1), (x, -.5, .75), r, r*.9), c[1])
    g.add(C.ell((3.18, -.5, 1.05), (.98, .65, .28)), c[2], .05)
    g.bake(.042, STONE())
    b = C(.03, .010, 4)                                          # 자작나무 숲
    f = C(.05, .014, 5)
    rr = random.Random(3)
    for i in range(9):
        x, y = -3.6+.95*i, 3.4+.55*(i % 2)
        H = rr.uniform(2.8, 3.8)
        b.add(C.cap((x, y, 0), (x+rr.uniform(-.2, .2), y, H), .14, .08), '#fff6ea')
        for k in range(4):
            b.dab(C.ell((x-.05, y-.12, .5+.7*k), (.10, .1, .05)), '#5a4a48', .02)
        for k in range(9):
            a = k*2.4
            f.add(C.ell((x+.46*math.cos(a), y+.4*math.sin(a), H-.6+.16*k), rr.uniform(.26, .36)), LIME[k % 3])
    b.bake(.034, WOOD())
    f.bake(.040, LEAF())
    lush(zf, [(-3.8, 1.0, 1.0), (4.0, 1.4, 1.0), (1.9, -1.1, .7), (-3.0, -.9, .8)], 2)
    slabs_(zf, STEP[:2])
    deco(zf, 'cherry', 1)


def drama():
    zf = ground(pave=trail([(.1, -5.2), (.2, -2.4), (.6, .4), (.3, 3.0), (.8, 5.0)], .85), brick=(.6, .5), hills=lambda x, y: 2.5*np.clip((y+1.6)/5.6, 0, 1.1), top=.2)
    walls = ('#c9785a', '#d9b48a', '#9cb0a4', '#c98f6a', '#b8a08a', '#d99a7a')
    tops = ('#6f9a94', '#c07a4a', '#5f8f9a', '#a8683f', '#7fa39a', '#b8743f')
    for i, (x, y, w, d, h) in enumerate(((-2.4, -1.5, 1.35, .95, 2.3), (-2.9, .9, 1.15, .85, 1.7), (-2.5, 2.9, 1.2, .85, 1.7), (-.9, 4.2, .9, .6, 1.3), (2.6, .2, 1.1, .85, 1.7), (3.0, 2.0, 1.0, .8, 1.6), (2.4, 3.8, 1.2, .8, 1.6))):
        zz = zf(x, y-d*.6)-.1
        block(x, y, zz, w, d, h, walls[i % 6], '#fff0d8', 2 if h > 2 else 1, 3 if w > 1.1 else 2, seed=i+2, door=False, band=False, lit=.8)
        gable(x, y, zz+h, w, d, .52, tops[i % 6], over=.18)
    stairs(.35, -1.3, 3.6, .35, 2.75, .62, ('#d9c4a8', '#cdb798'), None, 10)
    g = C(.02, .006, 3)                                          # 전봇대와 빨랫줄
    g.add(C.cap((1.35, -.6, .5), (1.35, -.6, 4.6), .11, .09), '#8d6a48')
    g.add(C.cap((.85, -.6, 4.2), (1.85, -.6, 4.2), .07), '#8d6a48')
    for q in (.95, 1.75):
        g.add(C.ell((q, -.6, 4.36), .09), '#fff3dc')
    g.add(C.rope([(1.35, -.6, 4.1), (.2, .6, 3.6), (-1.5, 1.6, 3.9)], .03), '#5a4a48')
    g.add(C.ell((1.1, -.75, 3.4), (.17, .17, .2)), '#ffe08a')
    for i in range(4):
        g.add(C.brick((1.5+.42*i, 1.35+.05*i, 3.2), (.16, .05, .24), .05), ('#ffffff', '#ffa9c4', '#a8d8f5', '#ffe08a')[i], .01)
    g.add(C.cap((1.3, 1.3, 3.45), (3.0, 1.5, 3.45), .03), '#5a4a48')
    g.bake(.028, WOOD())
    grove(on(zf, [(-4.2, 3.9, 1.0), (4.2, 3.0, 1.1), (.9, 4.6, 1.0)]), (GREEN, LIME), 3)
    car(-3.0, -3.3, zf(-3, -3.3), 1.05, .4)
    with at(1):
        lush(zf, [(2.6, -1.3, .8), (3.5, -1.5, .9), (-1.0, -3.0, .6)], 1, 1)
        person(1.1, -2.2, zf(1.1, -2.2), 1.25, 1)
    with at(2):
        cart(3.0, -2.9, zf(3, -2.9), 1.15)
        lamp([(-1.1, -3.9, zf(-1.1, -3.9))], 1.7)
    with at(3):
        bench(1.8, -4.1, zf(1.8, -4.1), 1.05)
        person(-.3, -3.4, zf(-.3, -3.4), 1.25, 3)
        cherry(3.8, -4.0+.2, zf(3.8, -3.8), 2.0, 4)


def _steps_wall(x, y, z, w, d, h, seed, cols):
    """안쪽으로 살짝 기운 돌성."""
    rr = random.Random(seed)
    g = C(.03, .016, seed)
    g.add(C.brick((x, y, z+h/2), (w-.10, d-.10, h/2), .2), cols[1])
    n = max(2, int(h/.44))
    for j in range(n):
        t = (j+.5)/n
        k = 1.10-.12*t
        zz = z+h*t
        for q, L, m in ((0, w, int(2*w/.62)), (1, d, int(2*d/.62)), (-1, d, int(2*d/.62))):
            for i in range(m):
                u = -L+2*L*(i+.5+(.25 if j % 2 else -.25))/m
                u = min(max(u, -L+.2), L-.2)
                p = (x+u*k, y-d*k, zz) if q == 0 else (x+q*w*k, y+u*k, zz)
                e = (L/m*1.04*k, .17, h/n*.54) if q == 0 else (.17, L/m*1.04*k, h/n*.54)
                g.add(C.brick(p, e, .13), cols[rr.randrange(4)], .02)
    g.bake(.040, STONE())


def fort():
    zf = ground(way=WAY(-1.6))
    c = ('#c9b496', '#b39f84', '#d9c6a8', '#a28f78')
    _steps_wall(-.2, 1.4, .1, 3.5, 2.0, 2.1, 3, c)
    _steps_wall(-.2, 2.0, 2.1, 2.3, 1.25, 1.8, 4, c)
    stairs(2.0, -.9, .8, .1, 2.2, .5, ('#dccbb0', '#c9b496'), None)
    stairs(1.2, .45, 1.3, 2.1, 3.8, .45, ('#dccbb0', '#c9b496'), None)
    oldpine(-.4, 2.2, 3.85, 4.2, 6, -1)
    reeds([(-3.2, -1.2, .1), (-2.4, -1.4, .1), (-1.5, -1.3, .1), (3.4, -1.1, .1), (3.9, -.3, .1), (-3.0, .3, 2.2), (-3.1, 1.6, 2.2), (2.7, 2.3, 2.2), (-4.1, .2, .1)], 3, 1.25)
    lush(zf, [(4.0, 1.4, 1.0), (-4.2, 1.9, .9)], 2)
    slabs_(zf)
    deco(zf, 'flags', -1, skip=())


def garden_():
    W1 = trail([(-4.8, 2.9), (-2.2, 2.6), (.2, 3.6), (2.2, 3.2), (2.9, 2.2)], .62)
    W2 = trail([(-4.6, -1.2), (-3.2, .2), (-2.0, 1.2), (-.4, .4), (.6, -1.2), (-.4, -2.3)], .85)
    zf = ground(water=join(W1, W2), sea='pond', foam=0, waves=.35)
    for x, y, r, h in ((-2.0, 3.3+.3, 1.75, 2.5), (2.0, .9, 2.3, 2.9), (-3.6, 1.9-.2, .9, 1.0)):
        g = C(.10, .012, 3)                                      # 달팽이 언덕
        g.add(C.spun((x, y, 0), [(h*t, r*(1-t**1.25)+.30*t) for t in LIN(0, 1, 14)]), '#79b84f')
        g.add(C.ell((x, y, h), (.34, .34, .14)), '#8fca60', .06)
        g.dab(C.rope([(x+(r*(1-t**1.25)+.32*t)*math.cos(1.1+t*4.2*pi), y+(r*(1-t**1.25)+.32*t)*math.sin(1.1+t*4.2*pi), h*t) for t in LIN(.03, 1, 60)], .15 if r > 1 else .10), '#fff1cf', .02)
        g.bake(.042, glaze('turf', .62, .12, .18, felt=.5, bump=.45, bscale=15))
    beamway([(-4.4, 1.5, .5), (-3.0, .5, .55), (-1.4, 1.2, .6), (-.4, .2, .6), (-1.0, -1.1, .55), (.2, -2.2, .4)], .36, '#d9a86a', '#c0703f', .9, 0, True)
    willow(4.0, 3.0, zf(4, 3), 2.9, 4)
    willow(-3.9, -1.0-.9, zf(-3.9, -1.9), 2.7, 5)
    grove(on(zf, [(.6, 4.4, 1.2), (3.4, 4.2, 1.2), (-4.2, 4.2, 1.1)]), (GREEN, ORANGE), 3)
    rr = random.Random(5)
    for k, c in enumerate((('#ff7fa8', '#ff9dbd'), ('#fff6ec', '#ffe9ea'), ('#ffb52e', '#ffd04a'), ('#e0483a', '#ff6f5a'))):
        flowers([(x, y, zf(x, y)) for x, y in ((.6+.62*i, -1.5-.42*k-.10*i+.08*math.sin(i)) for i in range(6)) if x < 4.2], c, k+2, .15)
    deco(zf, 'cherry', 1, skip=('pine', 'lamp'), first=(-1.4, -4.1))
    with at(2):
        fountain(3.2, -3.9, zf(3.2, -3.9), .72)
        person(-1.6, -3.0, zf(-1.6, -3), 1.2, 1)





def hyanggyo():
    zf = ground(way=WAY(-1.9, .7), bare=oval(0, .6, 2.1, 1.5))
    hall(.4, 3.0, .1, 2.0, .85, 1.75, 5, (.65, .65, 1.35, 1.35, .45), 4, steps=2)
    hall(-2.95, .9, .1, 1.15, .7, 1.35, 3, (.5, .5, .95, .75, .34), 5)
    hall(3.0, .9, .1, 1.1, .7, 1.35, 3, (.5, .5, .95, .75, .34), 6)
    fence([(-4.0, -1.0), (-1.3, -1.4)], zf, .85)
    fence([(1.3, -1.4), (4.0, -1.0)], zf, .85)
    hall(0, -1.4, .1, .95, .38, 1.35, 3, (.5, .45, .85, .62, .3), 7, steps=1)
    tree(-3.0, 3.2, zf(-3, 3.2), 5.0, GOLD, 3)
    l = C(.02, 0, 3)
    rr = random.Random(3)
    for i in range(34):
        a, r = rr.uniform(0, 2*pi), rr.uniform(.3, 1.9)
        x, y = -1.8+r*math.cos(a), 1.2+r*.7*math.sin(a)
        l.add(C.ell((x, y, zf(x, y)+.03), (.10, .08, .03)), GOLD[i % 3])
    l.bake(.026, TOY())
    oldpine(3.9, 3.2, zf(3.9, 3.2), 3.8, 6, -1)
    slabs_(zf, STEP[:2])
    deco(zf, 'cherry', 1, skip=('pine',))
    with at(2):
        person(1.2, -2.7, zf(1.2, -2.7), 1.25, 1)


def _hills(pts, cols=(GREEN, DARK), seed=3, z=0.0):
    """숲이 우거진 섬과 산."""
    f = C(.10, .02, seed)
    rr = random.Random(seed)
    for i, (x, y, r, h) in enumerate(pts):
        c = cols[i % len(cols)]
        f.add(C.ell((x, y, z), (r, r*.75, h)), c[2])
        for k in range(int(26*r)):
            a, b = rr.uniform(0, 2*pi), math.asin(rr.uniform(.02, 1))
            f.add(C.ell((x+r*.93*math.cos(b)*math.cos(a), y+r*.70*math.cos(b)*math.sin(a), z+h*.93*math.sin(b)), rr.uniform(.22, .34)), c[k % 3], .05)
    f.bake(.044, LEAF())


def juam():
    pool(ALL, 'river', 0, 1.0)
    pool(lambda x, y: 1.6-y, 'river', 0, .6, 1.55)               # 댐 뒤로 찬 호수
    _hills([(-3.3, 2.6, 1.4, 1.9), (-1.2, 4.4, 1.5, 1.5), (1.8, 4.4, 1.6, 1.8), (4.0, 3.2, 1.0, 1.7), (-4.0, 4.2, 1.2, 1.9)], (GREEN, DARK, ORANGE), 3, 1.5)
    dam(1.3, -.1, 4.3, 2.0, 5)
    boat(1.0, 2.9, 1.55, .85, .2)
    _hills([(-4.0, -.1, .75, 1.3), (4.1, -.1, .75, 1.3)], (GREEN,), 5)
    rocks([(-3.8, -1.1, -.05, .7), (3.7, -1.2, -.05, .7), (3.0, -1.7, -.05, .5), (-3.0, -1.6, -.05, .5)], 4)
    crests([(-2.4, -2.6, .5), (.2, -2.9, .5), (2.4, -2.4, .5)])
    marine(rock=(3.4, -3.6), birds=(-3.4, 0, 3.6), skip=('crest',))


def jukdo():
    zf = ground(way=trail([(-.1, -5.2), (-.1, -3.6), (1.2, -2.4), (1.6, -1.2)], .5))
    c = ('#c4b3a2', '#ab9a8f', '#d5c5b3')
    crag(-.2, 1.5, .1, 2.5, 1.7, 2.2, 22, 3, c, '#6fa24c', (0, .2), 5, .66)
    pavilion(-.2, 1.6, 1.95, 1.55, 6, tiers=3)
    stairs(1.7, -1.5, .4, .15, 2.0, .42, ('#dccbb0', '#c9b496'), None)
    tree(-3.4, .5, zf(-3.4, .5), 3.4, RED, 2)
    tree(3.7, .4, zf(3.7, .4), 3.2, RED, 4)
    tree(-2.1, -.8, zf(-2.1, -.8), 2.2, ORANGE, 5)
    oldpine(-3.7, 2.9, zf(-3.7, 2.9), 4.6, 2)
    oldpine(3.8, 2.9, zf(3.8, 2.9), 4.4, 6, -1)
    lush(zf, [(.2, -1.0, .8), (2.8, -1.4, .8), (-3.9, -.9, .8)], 1)
    slabs_(zf, ((-.05, -4.5), (-.05, -3.8), (.55, -3.1), (1.2, -2.4)))
    deco(zf, 'cherry', 1, skip=('pine',), first=(2.6, -4.0))


def nagan():
    zf = ground(way=trail([(0, -5.2), (0, -3.0), (.1, -1.0), (-.6, 1.2), (.4, 2.8)], .5), bare=oval(0, 1.0, 3.2, 2.3))
    n = 26
    g = C(.03, .014, 3)
    rr = random.Random(4)
    c = ('#d6c6ac', '#c2b097', '#e4d6bf', '#ae9d86')
    for k in range(52):                                          # 마을을 두른 둥근 성벽
        a = 2*pi*k/52-pi/2
        if abs(((a+pi/2+pi) % (2*pi))-pi) < .24:
            continue
        x, y = 4.05*math.cos(a), .9+3.35*math.sin(a)
        for j in range(3):
            aa = a+(.06 if j % 2 else 0)
            g.add(C.ell((4.05*math.cos(aa), .9+3.35*math.sin(aa), .25+.38*j), (.30, .27, .24)), c[rr.randrange(4)])
        if k % 2:
            g.add(C.brick((x, y, 1.32), (.20, .20, .20), .11), c[2], .03)
    g.bake(.040, STONE())
    for x, y, s in ((-2.1, 2.7, .92), (.7, 3.2, .92), (2.5, 1.9, .92), (-2.3, .7, .92), (1.9, .1, .88), (.0, 1.5, .8)):
        choga(x, y, zf(x, y)-.05, 1.15, .75, .95, s)
    rampart(-1.25, 1.25, -2.25, .1, 1.9, .55, (0, .62, 1.35), 5, False)
    hall(0, -2.2, 1.95, 1.1, .42, .75, 3, (.5, .45, .8, .72, .3), 4, base=False, open_=True)
    tree(-1.0, 4.4, zf(-1, 4.4), 2.4, RED, 2)
    tree(1.2, 1.9, zf(1.2, 1.9), 1.7, GOLD, 3)
    tree(-3.4, 1.9, zf(-3.4, 1.9), 1.7, ORANGE, 5)
    tree(3.4, .6, zf(3.4, .6), 1.6, RED, 6)
    slabs_(zf, STEP[:2])
    deco(zf, 'flags', -1, first=(2.3, -4.1))


def seonam():
    R = trail([(.6, 4.8), (.0, 2.8), (.3, 1.0), (-.2, -.8), (.9, -2.6), (.4, -5.2)], 1.05)
    zf = ground(water=R, sea='river', foam=.16, waves=.8, hills=lambda x, y: .9*np.clip((np.abs(x)-1.2)/2, 0, 1)*np.clip((y+1.4)/2, 0, 1))
    arch_bridge(0, .6, .05, 2.75, 3.0, .85)
    rr = random.Random(3)
    rocks([(rr.choice((-1, 1))*rr.uniform(1.0, 1.7)+(.2 if y > -2 else .6), y, 0, rr.uniform(.35, .6)) for y in LIN(-4.2, 4.0, 15)], 5)
    tree(-3.2, 2.2, zf(-3.2, 2.2), 4.0, RED, 2)
    tree(-2.4, 3.8, zf(-2.4, 3.8), 3.4, ORANGE, 3)
    tree(-4.0, .3, zf(-4, .3), 2.8, RED, 5)
    grove(on(zf, [(1.8, 3.9, 1.5), (4.1, 3.6, 1.4), (4.0, .6, 1.2), (.1, 4.4, 1.3)]), (GREEN, LIME), 3)
    hall(2.9, 2.7, zf(2.9, 2.7)-.1, 1.0, .65, 1.05, 3, (.5, .5, .85, .62, .34), 4)
    lush(zf, [(-2.4, -1.4, .9), (2.4, -1.2, .9), (3.6, -.4, .9), (-3.7, -1.2, .9)], 1, 1)
    deco(zf, 'cherry', 1, first=(2.6, -4.0))


def songgwang():
    R = trail([(-5.4, .2), (-2.6, -.4), (0, -.2), (2.6, -.9), (5.4, -1.0)], 1.2)
    zf = ground(water=R, sea='river', foam=.18, waves=1.0, hills=lambda x, y: 1.2*np.clip((y-1.4)/2.6, 0, 1.2))
    g = C(.03, .016, 3)                                          # 물 위에 놓인 누각
    for x in (-2.0, 0, 2.0):
        for j in range(3):
            g.add(C.brick((x, -.1, .12+.36*j), (.45, .62, .21), .15), ('#d2c4ae', '#beaf9a')[j % 2])
    g.bake(.038, STONE())
    hall(0, -.05, .85, 3.0, .85, 1.35, 6, (.62, .62, 1.3, 2.4, .42), 4, base=False, open_=True, rail=True)
    hall(1.9, 3.2, zf(1.9, 3.2)-.1, 1.5, .75, 1.3, 4, (.6, .6, 1.15, 1.0, .42), 5)
    tree(-3.0, 2.6, zf(-3, 2.6), 4.6, RED, 2)
    tree(-1.2, 3.6, zf(-1.2, 3.6), 3.6, RED, 3)
    grove(on(zf, [(3.9, 2.3, 1.4), (.2, 4.4, 1.4), (4.1, 4.0, 1.3), (-4.1, 1.7, 1.2)]), (GREEN, ORANGE), 3)
    rr = random.Random(5)
    rocks([(x, -1.7+.3*math.sin(x*2)-.12*x, .0, rr.uniform(.35, .62)) for x in LIN(-4.0, 4.0, 12)], 5)
    f = C(.05, .01, 4)
    for x in LIN(-3.4, 3.6, 12):
        f.add(C.ell((x, -.95+.12*math.sin(x*3)-.1*x, .05), (.30, .14, .08)), '#ffffff')
    f.bake(.036, glaze('cream', .32, .6, .3, bump=.05))
    lush(zf, [(-3.7, -2.4, .8), (3.7, -2.9, .8)], 1, 1)
    slabs_(zf, STEP[:2])
    deco(zf, 'cherry', 1, skip=('pine',), first=(2.2, -4.0))


def waon():
    B = area([(-5.6, -3.6), (-1.6, -3.9), (1.6, -3.6), (5.6, -3.0), (5.6, -5.8), (-5.6, -5.8)])
    M = join(*[trail(p, w) for p, w in (([(-5.4, 1.6), (-3.6, 1.0), (-2.2, 1.5), (-1.0, .9)], .55), ([(-5.4, -.6), (-3.8, -.9), (-2.6, -.4)], .48), ([(5.4, 1.5), (3.8, 1.2), (2.4, 1.7)], .5), ([(-5.4, 3.2), (-3.4, 3.0), (-1.8, 3.6)], .45), ([(-1.6, -1.6), (.2, -1.4), (1.2, -1.9)], .35))])
    zf = ground(water=lambda x, y: -np.minimum(B(x, y), M(x, y)), tone='sand', top=.20, sea='gold', foam=.12, round_=.5)
    _hills([(1.4, 3.0, 2.0, 1.7), (.2, 3.4, 1.2, 1.2)], (GREEN, DARK), 3)
    pines([(.6, 2.9, 1.2, 2.0), (1.9, 2.9, 1.5, 2.2), (2.9, 2.8, .8, 1.7)], 3)
    rocks([(-.4, 2.3, -.05, .6), (.8, 1.9, -.05, .6), (2.2, 1.9, -.05, .65), (3.3, 2.4, -.05, .6)], 5)
    s = C(.04, .006, 3)
    for i in range(5):
        s.add(C.ell((-.4-.1*i, 1.2-.75*i, .02), (.52-.05*i, .13, .06)), '#ffb83a')
    s.bake(.036, TOY())
    wrap(lambda: beamway([(4.4, 0, .8), (.6, 0, .8)], .55, '#c98a55', '#a8683f', .8, -.1, True, .4), .0, -.6)
    boat(.6, -1.7, -.02, 1.4, .12)
    tree(4.0, .6, .1, 2.0, RED, 4)
    crests([(-3.6, -2.3, .5), (2.6, -2.5, .45)])
    marine(rock=(3.5, -3.5), boat_=(-3.0, -1.8), line=(-1.6, -3.3), birds=(-3.0, 1.4, 3.4), skip=('crest',))
    with at(3):
        person(-.4, -4.4, .25, 1.2, 0)
        person(.4, -4.5, .25, 1.15, 1)


def wetland():
    R = trail([(4.8, 4.2), (2.4, 3.6), (-.6, 3.8), (-2.2, 2.8), (-.8, 1.4), (1.8, .6), (2.0, -.9), (-.6, -1.9), (-1.6, -3.4), (-.4, -5.2)], .85)
    zf = ground(water=R, sea='gold', foam=0, waves=.35, tone='autumn')
    rr = random.Random(4)
    P = []
    for x in np.arange(-4.3, 4.5, .78):
        for y in np.arange(-2.9, 4.6, .72):
            u, v = x+rr.uniform(-.2, .2), y+rr.uniform(-.2, .2)
            if float(R(np.array([u]), np.array([v]))[0]) > .28:
                P.append((u, v, zf(u, v)))
    reeds(P, 3, 1.0)                                             # 갈대밭
    beamway([(4.4, 2.3, .55), (2.6, 2.2, .6), (1.2, 2.6, .6), (-.2, 2.3, .6), (-.9, .6, .6), (.4, -.4, .6), (3.2, -1.7, .6), (4.4, -2.2, .55)], .36, '#d9a86a', '#c0703f', .9, 0, True)
    crane_bird(-.2, -2.2, .05, 1.35, .3)
    crane_bird(1.0, -1.1, .05, 1.2, -.3, True)
    flowers([(-3.4, -3.4, .15), (-2.9, -3.8, .15)], AZ, 3)
    with at(1):
        flock([(-3.2, 1.0, 3.2), (-2.4, .6, 2.8), (-1.6, .9, 3.4)])
        lush(zf, [(2.0, -3.7, .8), (2.8, -4.0, .8)], 1, 1)
    with at(2):
        crane_bird(-1.6, -3.2, .05, 1.1, .5)
        lantern(3.6, -3.0, zf(3.6, -3), 1.05)
        person(2.2, -1.2, .75, 1.1, 1)
    with at(3):
        cherry(3.7, -3.9, zf(3.7, -3.9), 2.2, 4)
        bench(2.4, -4.3, zf(2.4, -4.3), 1.0)
        flock([(2.0, .4, 3.4), (2.8, .8, 3.9)])


garden = garden_
