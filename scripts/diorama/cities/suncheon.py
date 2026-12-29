"""순천 12곳."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY
from parts import rounded3
import parts as _p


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


garden = garden_


# 명소 열두 곳은 cities/spots_c.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'songgwang': 'songgwang', 'juam': 'juam', 'nagan': 'nagan', 'dolmen': 'dolmen', 'seonam': 'seonam', 'wetland': 'wetland', 'hyanggyo': 'hyanggyo', 'drama': 'drama', 'jukdo': 'jukdo', 'waon': 'waon', 'fort': 'fort', 'garden': 'garden'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_c'), SPOTS[name])
    raise AttributeError(name)
