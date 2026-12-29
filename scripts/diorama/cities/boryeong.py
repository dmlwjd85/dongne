"""보령 12곳."""
from cities.more import *


def oyster(x, y, z, s=1.0, rz=0.0):
    """활짝 벌어진 굴과 진주. 물결 모양 껍데기를 겹겹이 쌓는다."""
    def f():
        g = C(.05, .020, 4)
        for j in range(4):                                       # 아래 껍데기
            r = 1.30-.20*j
            for i in range(17):
                a = 2*pi*i/17+j*.3
                q = r*(1+.07*math.sin(i*2.6+j))
                g.add(C.ell((q*.92*math.cos(a), q*.70*math.sin(a), .16+.05*(3-j)), (.24, .22, .10)), ('#8d8580', '#a59c94', '#766f6e')[(i+j) % 3], .05)
        g.add(C.ell((0, 0, .14), (1.12, .86, .20)), '#8d8580', .08)
        for j in range(4):                                       # 뒤로 젖힌 위 껍데기
            r = 1.32-.24*j
            for i in range(11):
                a = pi*(-.02+1.04*i/10)
                q = r*(1+.06*math.sin(i*2.3+j))
                g.add(C.ell((q*.92*math.cos(a), .88+.13*j+.22*math.sin(a), .42+q*1.02*math.sin(a)), (.24, .12, .23)), ('#a59c94', '#8d8580', '#bdb3a8')[(i+j) % 3], .06)
        g.dab(C.ell((0, .62, 1.02), (1.02, .22, .86)), '#f1ece8', .05)
        g.bake(.034, glaze('shell', .42, .5, .15, bump=.22, bscale=9))
        n = C(.05, .006, 5)
        n.add(C.ell((0, .74, .96), (.98, .10, .80)), '#f3eef2')
        n.add(C.ell((0, -.02, .33), (1.06, .80, .10)), '#f3eef2', .05)
        n.dab(C.ell((-.35, .66, 1.20), (.34, .20, .30)), '#e3d9ee', .20)
        n.bake(.030, glaze('nacre', .10, 1.0, .2, bump=.05))
        m = C(.08, .012, 5)                                      # 통통한 굴
        m.add(C.ell((.12, -.06, .46), (.72, .50, .17)), '#f0e0c4')
        m.add(C.ell((.34, -.12, .56), (.40, .32, .15)), '#dcc7a4', .10)
        for i in range(15):
            t = 2*pi*i/15
            m.add(C.ell((.12+.74*math.cos(t), -.06+.50*math.sin(t), .44+.03*(i % 2)), (.13, .11, .08)), '#8a7f78', .05)
        m.bake(.028, glaze('oyster', .12, 1.0, .2, bump=.05))
        p = C(.01, .002, 6)
        p.add(C.ell((-.36, -.20, .72), .21), '#fffaf2')
        p.bake(.020, glaze('pearl', .08, 1.0, .2, bump=0))
    wrap(f, x, y, z, rz, s)


# 명소 열두 곳은 cities/spots_f.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'muchangpo': 'muchangpo', 'sanghwa': 'sanghwa', 'coal': 'coal', 'seongju': 'seongju', 'boryeongho': 'boryeongho', 'oseosan': 'oseosan', 'suyeong': 'suyeong', 'gulgol': 'gulgol', 'daechonhang': 'daechonhang', 'tunnel': 'tunnel', 'hannae': 'hannae', 'daecheonbeach': 'daecheonbeach'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_f'), SPOTS[name])
    raise AttributeError(name)
