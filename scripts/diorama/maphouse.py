"""python maphouse.py <출력 폴더>   가운데 지도에 놓을 집을 여러 방향으로 돌려 굽는다.

한옥은 기와집 한두 채, 아파트는 두 동, 신도시는 유리 고층이 모인 도심이다. 명소보다 작게 놓는다(nation_map.HOME).
"""
import sys, os
import oven
from oven import *
from toys import *
from parts import *
from place import giwa
from net import Net
import houses as H


def village(v):
    """기와집 한두 채와 나무 한 그루."""
    giwa(0, .4, .1, 1.45, .66, .95, ('#5d6470', '#646b76')[v % 2], steps=1)
    if v % 2 == 0:
        giwa(-2.45, -.35, .1, .66, .54, .72, '#646b76', n=2)
    tree((2.35, 2.5, -2.4, 2.3, -2.5)[v], .6, .1, (1.7, 2.0, 1.8, 1.9, 1.7)[v], ('#5f9a48', '#6fae52', '#4d8840'), v+2)


def flats(v):
    """복도식 아파트 두 동."""
    n = Net(3+v)
    c = (('#ece5d8', '#c4694c'), ('#e4e6e2', '#5b86a8'), ('#ece8dc', '#6f9a62'), ('#e8e2da', '#b08a3c'))[v]
    H.slabhome(n, -1.15, 0, .1, 1.35, .44, 7+v % 2, .44, *c, '#4f7f78', 3+v, 1, f'10{1+v}')
    H.slabhome(n, 1.95, 1.35, .1, 1.05, .42, 9-v % 2, .44, *c, '#7a6a58', 5+v, -1, f'20{1+v}')
    n.bake()


def downtown(v):
    """한눈에 들어오는 신도시. 유리 고층들이 어깨를 겨루고 발치에 상가가 있다."""
    n = Net(5+v)
    G = ('#4f86a8', '#5f9aa8', '#6a92b8', '#5a8f96')
    k = v % 2
    H.podium(n, 0, 0, .1, 2.6, 1.15, .48, '#ddd6c9', '#c4694c', 3+v)
    z = .58
    a = H.tower_(n, (-1.7, 1.75)[k], .15, z, .62, .56, 5.4+.3*v % 1.2, G[v % 4], '#eef1f1', 3+v, taper=.10, slope=.40*(-1)**k, fins=5)
    b = H.tower_(n, (.05, -.2)[k], .25, z, .66, .62, 7.6-.25*(v % 3), G[(v+1) % 4], '#f0f2ef', 5+v, twist=.8*(-1)**k, taper=.24, roundness=.55)
    H.mast(n, (.05, -.2)[k], .25, b, .6)
    c = H.tower_(n, (1.60, -1.75)[k], .05, z, .52, .52, 4.7, G[(v+2) % 4], '#e8ebe8', 7+v, fins=4)
    H.roofgarden(n, (1.60, -1.75)[k], .05, c, .46, .46, 5+v)
    d = H.tower_(n, (3.35, -3.4)[k], .75, .1, .50, .50, 3.7, G[(v+3) % 4], '#e8ebe8', 9+v, taper=.05, fins=4)
    e = H.tower_(n, (-3.45, 3.4)[k], .95, .1, .52, .50, 3.1, G[(v+1) % 4], '#eef1f1', 11+v, fins=4)
    H.roofgarden(n, (-3.45, 3.4)[k], .95, e, .46, .44, 6+v)
    n.bake()
    for i, (x, y, h) in enumerate(((-3.1, -.5, 1.4), (3.0, -.55, 1.5), (-1.0, -1.65, 1.1), (1.3, -1.7, 1.2))):
        tree(x, y, .1, h, ('#5f9a48', '#6fae52', '#4d8840'), i+v)


JOBS = [(f'hanok{i}', (lambda v=i: village(v)), a) for i, a in enumerate((-34, -14, 6, 24, 42))]+[(f'apart{i}', (lambda v=i: flats(v)), a) for i, a in enumerate((-30, -11, 9, 28))]+[(f'town{i}', (lambda v=i: downtown(v)), a) for i, a in enumerate((-22, 14, 4, -10, 26, -30))]


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for n, f, a in JOBS:
        if len(sys.argv) > 2 and not n.startswith(tuple(sys.argv[2:])):
            continue
        turned(f'{out}/{n}.npz', f, a)
        print(n, flush=True)
    os._exit(0)
