"""공주 12곳."""
from cities.more import *


def bear(x, y, z, s=1.0, rz=0.0, c=('#a08672', '#cbb39c', '#7f6858'), cub=False):
    """앉아 있는 순한 곰."""
    g = C(.10, .010, 4)
    g.add(C.ell((0, .05, .72), (.66, .58, .74)), c[0])
    g.dab(C.ell((0, -.48, .66), (.40, .26, .46)), c[1], .05)
    for q in (-1, 1):
        g.add(C.ell((q*.48, -.34, .20), (.26, .42, .22)), c[0], .06)
        g.dab(C.ell((q*.48, -.76, .24), (.14, .10, .14)), c[1], .02)
        g.add(C.rope([(q*.50, -.06, 1.12), (q*.68, -.34, .82), (q*.44, -.56, .62)], [.21, .18, .17]), c[0], .06)
        g.add(C.ell((q*.40, .02, 1.98), (.19, .13, .19)), c[0], .04)
        g.dab(C.ell((q*.40, -.10, 1.98), (.11, .08, .11)), c[1], .02)
    g.add(C.ell((0, -.04, 1.58), (.56, .50, .50)), c[0], .06)
    g.add(C.ell((0, -.48, 1.44), (.27, .20, .20)), c[1], .05)
    g.add(C.ell((0, -.66, 1.53), (.11, .08, .08)), '#3a2a24', .01)
    g.add(C.rope([(-.10, -.655, 1.37), (0, -.675, 1.33), (.10, -.655, 1.37)], .025), '#5a4236', .008)
    a = g.bake(.028, glaze('bear', .46, .32, .14, felt=.3, bump=.12, bscale=9))
    b = bead([(-.20, -.49, 1.66), (.20, -.49, 1.66)], (.062, .045, .075))
    for o in (a, b):
        put(o, x, y, z, rz, s)


def chestnut(x, y, z, s=1.0):
    """활짝 벌어진 밤송이와 알밤 세 톨."""
    g = C(.03, .006, 3)
    a, lo, hi = C.ell((0, 0, .95), (1.25, 1.08, .98))
    g.add((lambda p: np.maximum(a(p), p[..., 2]-1.08), lo, hi), '#a9b84e')
    g.cut(C.ell((0, 0, 1.30), (.98, .82, .70)), None, .05)
    g.dab(C.ell((0, 0, 1.30), (1.02, .86, .74)), '#f0dfae', .04)
    rr = random.Random(5)
    for i in range(110):                                         # 가시
        t, u = i*2.399, -1+1.62*(i+.5)/110
        r = math.sqrt(1-u*u)
        n = np.array((r*math.cos(t), r*math.sin(t), u))
        p = np.array((0, 0, .95))+n*np.array((1.22, 1.05, .95))
        if p[2] > 1.10 or p[2] < .05:
            continue
        e = p+n*rr.uniform(.24, .36)
        g.add(C.cap(tuple(p), tuple(e), .055, .015), ('#c3cc62', '#93a33e')[i % 2], .02)
    b = g.bake(.034, glaze('bur', .55, .2, .2, bump=.10))
    n = C(.03, .004, 4)
    for q, c in ((-.52, '#8a4a2a'), (.52, '#8a4a2a'), (0, '#a05a32')):
        T = [(q, -.02 if q else -.20, .95), (q*1.02, -.02 if q else -.22, 1.45), (q*1.0, 0, 1.92)]
        n.add(C.ell((q, .0 if q else -.14, 1.32), (.42, .38, .48)), c, .01)
        n.add(C.rope([(q, .0 if q else -.14, 1.62), (q, 0, 1.92)], [.16, .04]), c, .08)
        n.dab(C.ell((q, 0 if q else -.14, .90), (.40, .5, .16)), '#d9b48a', .03)
    k = n.bake(.028, glaze('nut', .16, 1.0, .1, bump=.02))
    for o in (b, k):
        put(o, x, y, z, 0, s)


# 명소 열두 곳은 cities/spots_f.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'gapsa': 'gapsa', 'gyeryongsan': 'gyeryongsan', 'jeongan': 'jeongan', 'suguk': 'suguk', 'magoksa': 'magoksa', 'goma': 'goma', 'gongsan2': 'gongsan2', 'gjmuseum': 'gjmuseum', 'sanseong': 'sanseong', 'ugeumchi': 'ugeumchi', 'seokjang': 'seokjang', 'muryeong2': 'muryeong2'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_f'), SPOTS[name])
    raise AttributeError(name)
