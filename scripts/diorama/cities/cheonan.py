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


# 명소 열두 곳은 cities/spots_e.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'gwangdeok': 'gwangdeok', 'taehak': 'taehak', 'kyore': 'kyore', 'sundae': 'sundae', 'yugwan': 'yugwan', 'hongdae': 'hongdae', 'gakwon': 'gakwon', 'seongseong': 'seongseong', 'casport': 'casport', 'oven': 'oven', 'samgeori': 'samgeori', 'walnut': 'walnut'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_e'), SPOTS[name])
    raise AttributeError(name)
