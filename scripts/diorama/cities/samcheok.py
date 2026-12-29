"""삼척 12곳."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY
from parts import rounded3

GREY = ('#c9bcae', '#b0a298', '#dccfbf')
CLIFF = ('#c6b3a0', '#ab998a', '#d9c8b4')
AZ = ('#f0569a', '#ff7fb6', '#e0408a')


def lion(x, y, z, s=1.0, rz=0.0, c=('#c98a4a', '#e0a862', '#8d5a34')):
    """나무로 깎은 듯한 통통한 사자. 얼굴은 -Y."""
    g = C(.09, .010, 4)
    g.add(C.ell((0, .30, .52), (.46, .58, .46)), c[1])
    for q in (-1, 1):
        g.add(C.ell((q*.38, .48, .28), (.22, .30, .28)), c[1], .06)
        g.add(C.cap((q*.24, -.16, .62), (q*.24, -.24, .10), .165, .15), c[1], .06)
        g.add(C.ell((q*.24, -.32, .10), (.17, .20, .11)), '#f2d09a', .04)
    g.add(C.ell((0, -.05, 1.16), (.52, .42, .50)), c[1], .05)
    for R, n, r, w in ((.60, 13, .19, .02), (.44, 10, .17, -.20)):     # 돌돌 말린 갈기
        for i in range(n):
            a = 2*pi*i/n+R
            g.add(C.ell((R*math.cos(a), .04-w*1.5, 1.18+R*.96*math.sin(a)), (r, r*.95, r)), c[(i % 2)*2], .03)
    g.add(C.ell((0, -.40, 1.08), (.34, .20, .28)), '#f2d09a', .04)
    g.cut(C.ell((0, -.62, .94), (.19, .20, .13)), None, .03)
    g.dab(C.ell((0, -.52, .94), (.20, .24, .14)), '#a83a30', .02)
    for q in (-1, 1):
        g.add(C.ell((q*.11, -.56, 1.00), (.045, .035, .06)), '#fffaf0', .006)
        g.add(C.ell((q*.15, -.555, 1.12), (.14, .10, .085)), '#f2d09a', .03)
        g.add(C.ell((q*.40, .0, 1.62), (.14, .10, .14)), c[1], .03)
    g.add(C.ell((0, -.61, 1.21), (.10, .07, .07)), '#5a3426', .015)
    T = [(.10, .84, .50), (.40, 1.08, .80), (.30, 1.10, 1.24), (.05, 1.0, 1.42)]
    g.add(C.rope(rounded3(T, 4), .09), c[1], .04)
    for p in ((.02, 1.0, 1.52), (.14, 1.02, 1.62), (-.10, 1.0, 1.62)):
        g.add(C.ell(p, .15), c[2], .03)
    a = g.bake(.028, glaze('toy', .34, .5, .18, bump=.07))
    b = bead([(-.21, -.545, 1.28), (.21, -.545, 1.28)], (.068, .045, .085))
    for o in (a, b):
        put(o, x, y, z, rz, s)


# ------------------------------------------------------------------ 산골
# ------------------------------------------------------------------ 바다
def cabin(x, y, z, s=1.0, rz=0.0, c='#e8504a', k=0):
    """둥근 유리 케이블카."""
    def f():
        b = C(.03, .005, 2)
        b.add(C.ell((0, 0, .32), (1.18, .80, .42)), c)
        b.add(C.ell((0, 0, 1.72), (1.10, .74, .26)), '#fffaf0', .03)
        for i in range(8):
            a = 2*pi*i/8+pi/8
            b.add(C.rope([(1.12*math.cos(a), .76*math.sin(a), .45), (1.20*math.cos(a), .82*math.sin(a), 1.02), (1.04*math.cos(a), .70*math.sin(a), 1.62)], .075), '#fffaf0', .02)
        b.add(C.hoop((0, 0, .62), 1.17, .085, None, .685), '#fffaf0', .02)
        b.add(C.rope([(0, 0, 1.9), (.02, 0, 2.3), (0, 0, 2.72)], [.17, .12, .14]), '#6a7886', .03)
        b.add(C.brick((0, 0, 2.80), (.62, .16, .13), .11), '#6a7886', .02)
        for q in (-.38, .38):
            b.add(C.disc((q, -.14, 2.93), .20, .07, .05), '#ffc13a', .01)
        b.bake(.032, TOY())
        w = C(.02, .003, 3)
        w.add(C.ell((0, 0, 1.08), (1.08, .70, .66)), '#aee3ee')
        w.dab(C.ell((-.45, -.62, 1.36), (.34, .2, .16)), '#f2fdff', .05)
        w.dab(C.ell((.42, -.66, .95), (.12, .2, .20)), '#f2fdff', .05)
        w.bake(.034, GLASS())
        for i, u in enumerate((-.55, .05, .62)):
            person(u, -.46, .55, .80, (i+k) % 4)
    wrap(f, x, y, z, rz, s)


def dragon(x, y, z, s=1.0, rz=0.0):
    """바다에서 고개를 내민 꼬마 용."""
    c, b = '#2f9f8a', '#ffe3a0'

    def f():
        g = C(.10, .008, 3)
        T = rounded3([(0, 0, -.3), (.05, .06, .5), (.0, .0, 1.15), (-.12, -.22, 1.62)], 5)
        g.add(C.rope(T, [.46-.14*t for t in LIN(0, 1, 16)]), c)
        for i, (u, v, w) in enumerate(T[1:-1]):
            g.dab(C.ell((u-.02, v-.36, w), (.20, .20, .10)), b if i % 2 else '#ffd07a', .02)
        g.add(C.ell((-.12, -.36, 1.86), (.46, .50, .40)), c, .08)
        g.add(C.ell((-.12, -.80, 1.74), (.32, .30, .22)), '#56c0a4', .06)
        for q in (-1, 1):
            g.add(C.ell((-.12+q*.14, -1.02, 1.84), (.09, .08, .07)), '#56c0a4', .03)
            g.add(C.rope([(-.12+q*.22, -.18, 2.18), (-.12+q*.38, -.05, 2.55), (-.12+q*.30, -.02, 2.84)], [.12, .09, .05]), '#ffc13a', .03)
            g.add(C.rope([(-.12+q*.22, -1.0, 1.74), (-.12+q*.55, -1.05, 1.92), (-.12+q*.80, -.95, 1.72)], [.05, .04, .03]), '#ffc13a', .02)
            g.add(C.ell((-.12+q*.24, -.70, 2.06), (.15, .13, .16)), '#fffaf2', .02)
            for k in range(3):
                g.add(C.ell((-.12+q*(.46+.06*k), -.18+.05*k, 1.78-.18*k), (.17, .10, .12)), '#ff8a5c', .03)
        for i in range(5):
            u, v, w = T[2+3*i-(i > 3)]
            g.add(C.ell((u, v+.36, w), (.09, .16, .16)), '#ff8a5c', .04)
        for i, (p, R) in enumerate((((1.35, .25, -.1), .62), ((2.55, .4, -.1), .46))):     # 물 위로 솟은 몸통
            g.add(C.rope([(p[0]+R*math.cos(t), p[1], p[2]+R*.95*math.sin(t)) for t in LIN(0, pi, 11)], .32-.07*i), c)
            for k in range(3):
                t = pi*(k+1)/4
                g.add(C.ell((p[0]+(R+.30)*math.cos(t), p[1], p[2]+(R*.95+.30)*math.sin(t)), (.12, .09, .13)), '#ff8a5c', .03)
        g.add(C.rope([(3.3, .5, -.1), (3.45, .5, .45), (3.75, .45, .72)], [.20, .15, .10]), c)
        g.add(C.ell((3.85, .45, .86), (.24, .10, .20)), '#ff8a5c', .04)
        g.bake(.030, TOY())
        bead([(-.35, -.83, 2.08), (.11, -.83, 2.08)], (.07, .05, .085))
    wrap(f, x, y, z, rz, s)


# ------------------------------------------------------------------ 시내


# 명소 열두 곳은 cities/spots_c.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'hwanseon': 'hwanseon', 'miin': 'miin', 'gongyang': 'gongyang', 'cablesk': 'cablesk', 'jangho': 'jangho', 'suro': 'suro', 'marketsk': 'marketsk', 'donghaebi': 'donghaebi', 'skywalk': 'skywalk', 'isabu': 'isabu', 'hyanggyosk': 'hyanggyosk', 'jukseoru': 'jukseoru'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_c'), SPOTS[name])
    raise AttributeError(name)
