"""python maphouse.py <출력 폴더>   가운데 지도에 놓을 집을 여러 방향으로 돌려 굽는다.

한옥과 아파트는 게임에서 짓는 모형 그대로다. 신도시는 같은 탑들을 더 높고 빽빽하게 모은 도심이다.
"""
import sys, os
import oven
from oven import *
from toys import *
from land import home
from land.home import steps, sail, palm, bush, fountain
from parts import *


def downtown(v):
    """한눈에 들어오는 신도시: 하늘을 찌르는 탑들이 어깨를 겨루고 발치에 유리집과 야자수가 있다."""
    z = .1
    if v % 2 == 0:
        steps(.2, 2.9, z, 11.6, 1.30, 3+v); sail(-3.0, 1.0, z, 9.2); steps(3.3, 1.7, z, 8.4, 1.08, 5+v); steps(-1.2, 4.4, z, 7.2, .95, 7+v); steps(5.2, 3.2, z, 5.6, .92, 9+v); steps(-5.0, 3.0, z, 5.2, .90, 11+v)
    else:
        sail(.6, 2.4, z, 11.2); steps(-2.9, 2.0, z, 9.6, 1.18, 4+v); steps(3.9, 2.6, z, 9.0, 1.12, 6+v); steps(-5.0, 3.4, z, 6.0, .92, 8+v); steps(2.2, 4.8, z, 7.6, .98, 10+v); steps(5.9, 1.0, z, 5.0, .86, 12+v)
    g = C(.05, .012, 4)
    for x, y, a, b, c in ((.7, -.6, 1.25, .86, .62), (3.0, -.7, 1.05, .74, .52), (-1.5, -1.2, 1.0, .70, .50)):
        g.add(C.ell((x, y, z+c*.8), (a*1.02, b*1.06, c*1.55)), '#ffdf94')
        for i in range(13):
            an = 2*pi*i/13+.1
            p = (x+a*math.cos(an), y+b*1.02*math.sin(an))
            g.add(C.cap((*p, z), (p[0]-.05*math.cos(an), p[1]-.05*math.sin(an), z+2*c), .085), '#fff8ee', .04)
        g.add(C.ell((x, y, z+2*c+.05), (a+.24, b+.26, .27)), '#fff8ee', .03)
        g.add(C.ell((x, y+.05, z+2*c+.24), (a*.62, b*.60, .22)), '#7cc8ec', .015)
    g.bake(.034, glaze('toy', .34, .5, .18, bump=.07))
    for i, (x, y, h) in enumerate(((-3.6, -1.2, 2.6), (-2.7, -.8, 1.9), (2.0, -1.9, 2.1), (4.7, -.9, 2.4), (5.2, .0, 1.7), (-.3, -2.1, 1.8), (-4.6, .2, 2.0))):
        palm(x, y, .10, h, 3+i, (-.14, .12)[i % 2], 1.1)
    bush([(-3.1, -1.8, .06, .85, 1), (1.4, -2.2, .06, .75, 1), (3.9, -1.7, .06, .8, 1), (-2.0, -2.2, .06, .7, 0)], 6, ('#ff5f6d', '#ff8fa3'))


JOBS = [(f'hanok{i}', home.hanok, a) for i, a in enumerate((-34, -14, 6, 24, 42))]+[(f'apart{i}', home.apartment, a) for i, a in enumerate((-30, -11, 9, 28))]+[(f'town{i}', (lambda v=i: downtown(v)), a) for i, a in enumerate((-22, 14, 4, -10, 26, -30))]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for n, f, a in JOBS:
        if len(sys.argv) > 2 and not n.startswith(tuple(sys.argv[2:])):
            continue
        turned(f'{out}/{n}.npz', f, a)
        print(n, flush=True)
