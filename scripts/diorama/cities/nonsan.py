"""논산 12곳."""
from cities.more import *
from cities.asan import redgate, ginkgo


def berry(x, y, z, s=1.0, rz=0.0, tilt=0.0, face=False):
    """통통한 딸기. 끝이 아래로 가게 앉힌다."""
    def f():
        g = C(.03, .006, 3)
        g.add(C.spun((0, 0, 0), [(0, .10), (.12, .28), (.34, .46), (.58, .55), (.80, .50), (.94, .30)]), '#e8323a')
        for j, (h, r, n) in enumerate(((.22, .37, 7), (.42, .50, 9), (.62, .55, 10), (.80, .50, 9))):
            for i in range(n):
                a = 2*pi*i/n+j*.35
                g.dab(C.ell((r*math.cos(a), r*math.sin(a), h), (.035, .035, .05)), '#ffe08a', .008)
        g.bake(.024, TOY())
        l = C(.03, .005, 4)
        for i in range(8):
            a = 2*pi*i/8
            l.add(C.rope([(0, 0, .97), (.28*math.cos(a), .28*math.sin(a), 1.02), (.50*math.cos(a), .50*math.sin(a), .90)], [.10, .11, .03]), ('#4f9f42', '#6bbb52')[i % 2])
        l.add(C.rope([(0, 0, .95), (.02, 0, 1.18), (.12, 0, 1.30)], .06), '#4f9f42', .03)
        l.bake(.024, LEAF())
    wrap(f, x, y, z, rz, s)


def shrimp(x, y, z, s=1.0, rz=0.0, c=('#ff9a7a', '#ffb89c')):
    """등이 둥근 새우."""
    def f():
        g = C(.05, .006, 3)
        for i in range(8):
            a = pi*(.02+.96*i/7)
            r = .24-.016*i if i > 1 else .25
            g.add(C.ell((-.62*math.cos(a)*-1, 0, .62*math.sin(a)+.16), (r, r*.86, r)), c[i % 2])
        g.add(C.ell((.72, 0, .20), (.27, .22, .23)), c[0], .05)
        g.add(C.cap((.90, 0, .30), (1.24, 0, .46), .07, .02), c[1], .03)
        for q in (-1, 1):
            g.add(C.rope([(.92, q*.10, .22), (1.30, q*.22, .60), (1.15, q*.42, 1.05), (.75, q*.50, 1.25)], [.03, .028, .024, .015]), '#e8604c', .01)
            g.add(C.ell((-.86, q*.17, .10), (.24, .13, .06), (0, 0, -q*.5)), '#ff7f62', .03)
            for i in range(4):
                g.add(C.cap((.46-.22*i, q*.12, .30+.10*(i % 2)), (.40-.22*i, q*.22, .02), .035, .02), '#ff7f62', .02)
        g.bake(.024, TOY())
        bead([(.86, -.17, .34), (.86, .17, .34)], (.06, .05, .065))
    wrap(f, x, y, z, rz, s)


# 명소 열두 곳은 cities/spots_f.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'myeongjae': 'myeongjae', 'ssanggye': 'ssanggye', 'daedun': 'daedun', 'gaetae': 'gaetae', 'donam': 'donam', 'oknyeo': 'oknyeo', 'gangjeot': 'gangjeot', 'geundae': 'geundae', 'gunsa': 'gunsa', 'sunshine': 'sunshine', 'hwaji': 'hwaji', 'eunjin': 'eunjin'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_f'), SPOTS[name])
    raise AttributeError(name)
