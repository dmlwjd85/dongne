"""여러 도시가 함께 쓰는 부품."""
from parts import *
from toys import SKIN
from cities.chungnam import slabs_, STEP, WAY
from parts import rounded3
from scenery import strata

GREY = ('#c9bcae', '#b0a298', '#dccfbf')
CLIFF = ('#c6b3a0', '#ab998a', '#d9c8b4')

MAPLE = ('#e2553a', '#f07a3c', '#c93f36', '#f59a48')
AZ2 = ('#f0569a', '#ff7fb6', '#e0408a')


def meta(pts, seed=1, cols=('#4f7f3c', '#629247', '#406b34')):
    """원뿔처럼 솟은 메타세쿼이아. pts: (x, y, z, 키)"""
    conifer(pts, seed, cols)


def statue(fn, x, y, z, s=1.0, rz=0.0, w=.9, h=.35, c='#d6c8b4'):
    """받침돌 위의 상."""
    g = C(.04, .012, 5)
    g.add(C.brick((x, y, z+h*.5), (w, w*.85, h*.5), .10), c)
    g.add(C.brick((x, y, z+.05), (w*1.15, w, .10), .08), '#b9aa97', .03)
    g.bake(.034, STONE())
    wrap(fn, x, y, z+h, rz, s)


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


SILK = lambda: glaze('silk', .5, .3, .3, felt=.4, bump=.10, bscale=12)
FUR = lambda: glaze('fur', .55, .25, .2, felt=.45, bump=.22, bscale=16)
GOLDEN = lambda: glaze('golden', .2, .9, .1, bump=.05)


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
