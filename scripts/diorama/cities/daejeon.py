"""대전 12곳."""
from parts import *
from parts import dam as _dam, stadium as _stadium, trail as _trail
from cities.chungnam import slabs_, STEP, WAY
from cities.cheonan import _ball, _cup
from cities.suncheon import _hills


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


# 명소 열두 곳은 cities/spots_b.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'dam': 'dam', 'trail': 'trail', 'dongchun': 'dongchun', 'stadium': 'stadium', 'bridge': 'bridge', 'spa': 'spa', 'science': 'science', 'hanbit': 'hanbit', 'arboretum': 'arboretum', 'safari': 'safari', 'office': 'office', 'bakery': 'bakery'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_b'), SPOTS[name])
    raise AttributeError(name)
