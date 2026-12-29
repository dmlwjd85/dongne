"""부산 12곳과 생활권 다섯 곳의 집."""
from parts import *
from cities.chungnam import slabs_, STEP, WAY
from scenery import portcrane as _crane
from cities.suncheon import _hills
from land.home import sail, steps, signpost
from place import giwa
from net import Net
import houses as H, fauna


# ------------------------------------------------------------------ 생활권마다 다른 집
def _place(k, t):
    """0 강가, 1 산복도로, 2 부두, 3 옛 성내, 4 바닷가. 뒤쪽 가운데는 집 자리로 비워 둔다."""
    if k in (0, 2, 4):
        F = {0: [(-5.6, -1.9), (-2.4, -2.2), (.6, -2.7), (3.0, -2.6), (5.6, -2.9)], 2: [(-5.6, -2.5), (5.6, -2.5)], 4: [(-5.6, -2.0), (-2.0, -2.5), (1.4, -2.4), (5.6, -2.9)]}[k]
        W_ = area(F+[(5.6, -7), (-5.6, -7)]) if k != 2 else (lambda x, y: y+2.45)
        zf = ground(water=W_, sea=('river', 0, 'sea', 0, 'sea')[k], foam=(.10, 0, 0, 0, .36)[k], tone=('spring', 0, 'spring', 0, 'sand')[k], pave=ALL if k == 2 else None, top=.3 if k != 2 else .45, round_=.2 if k == 2 else .6, pave_col=('#bcb8b4', '#d0ccc6', '#a9a5a4', '#fff3dc'))
    elif k == 1:
        zf = ground(bare=lambda x, y: np.full(np.shape(x), -1.0), hills=lambda x, y: 1.1*np.clip((y-2.7)/.6, 0, 1), bare_col=('#d3b184', '#e8cba0'))
        for i in range(8):                                       # 뒤편 언덕의 색깔 집
            block(-3.95+1.12*i, 3.85, 1.12, .42, .36, .62+.10*(i % 3), ('#c98a7a', '#d0b080', '#8fb0b8', '#d8c890', '#c9a0b0', '#c9906a', '#a0b890', '#8aa8c0')[i], '#efe8da', 1+(i % 3 == 2), 2, '#ffdf94', ('#5b86a8', '#b86a50', '#5f8f80')[i % 3], i+3, lit=.7)
    else:
        zf = ground()
        fence([(-4.1, -1.0), (-4.15, 1.6), (-3.9, 3.9), (0, 4.3), (3.9, 3.9), (4.15, 1.6), (4.1, -1.0)], zf, .30)
    return zf


def _extras(k, t, zf):
    if k == 0:
        reeds([(-3.9, -1.7, .2), (-3.3, -2.0, .1), (3.6, -2.2, .1), (4.1, -1.8, .2)], 3, 1.0)
        fauna.swan(-1.9, -3.4, .02, .62)
        if t:
            boat(1.8, -3.9, -.02, .85, .1, '#a8743f')
    elif k == 1:
        lamp([(-3.9, -2.4, zf(-3.9, -2.4))], 1.5)
        bush([(2.6, -3.7, .15, .65, 1), (3.4, -3.8, .15, .55, 1)], 3)
        if t:
            person(3.2, -2.5, zf(3.2, -2.5), .85, 1)
    elif k == 2:
        n = Net(4)
        for i in range(8):                                       # 배를 매는 쇠말뚝
            x = -4.0+1.14*i
            n.rods([(x, -2.62, .42), (x, -2.62, .62)], [(x, -2.62, .62), (x, -2.62, .70)], [.085, .13], '#3f474c', 'iron', 14, r2=[.075, .12])
        n.bake()
        boxes_(3.6, -1.7, .45, 1, 1, 2, 5, .42)
        if t:
            boat(-2.2, -3.6, -.02, 1.0, .1, '#e8e4da', '#3f74a8')
    elif k == 3:
        lantern(-3.4, -1.9, zf(-3.4, -1.9), .8)
        fountain(2.9, -3.0, zf(2.9, -3), .6)
        oldpine(-3.6, 3.2, zf(-3.6, 3.2), 2.8, 2)
    else:
        parasol(-3.6, -1.0, zf(-3.6, -1), .85, ('#c8402f', '#fff6e6') if t % 2 == 0 else ('#3f74a8', '#fff6e6'), False)
        gull(.4, -2.2, zf(.4, -2.2)-.02, .8)
        if t:
            palm(3.8, -1.4, zf(3.8, -1.4), 1.8, 3, .06)
        if t > 1:
            yacht([(2.0, -3.9, .9, '#fffaf2')])


BAND = ('#5f9a62', '#c4694c', '#3f74a8', '#a85a3f', '#3f8f86')


def _home(k, t):
    zf = _place(k, t)
    f = lambda x, y: float(np.asarray(zf(x, y)))
    z = f(0, 1.2)
    if t == 0:                                                   # 줄 두른 빈 땅과 팻말
        n = Net(4)
        H.stakes(n, [(-2.7, -.9), (2.7, -.9), (2.7, 2.6), (-2.7, 2.6)], f, gate=(.36, .64), flag=BAND[k])
        n.bake()
        signpost(0, 1.35, z)
    elif t == 1:
        giwa(.35, 1.35, z, 1.45, .62, .92, ('#5d6470', '#646b76')[k % 2], steps=2)
        if k in (0, 3):
            giwa(-2.2, .75, f(-2.2, .7), .62, .50, .66, '#646b76', n=2)
        urns([(-2.55, 1.9 if k in (0, 3) else 1.2, f(-2.5, 1.2), .44), (-2.2, 2.05 if k in (0, 3) else 1.4, f(-2.2, 1.4), .36), (-2.8, 2.1 if k in (0, 3) else 1.5, f(-2.8, 1.5), .32)], 3)
        if k != 1:
            cherry(2.85, 1.9, f(2.8, 1.9), 1.9, 3)
        person(1.0, -.35, f(1.0, -.3), .84, 4+k)
    elif t == 2:
        n = Net(5+k)
        if k == 1:
            H.slabhome(n, -1.55, 1.75, z, 1.05, .40, 7, .44, '#ece5d8', BAND[1], '#4f7f78', 3, 1, '101')
            H.slabhome(n, 1.65, 1.15, z, 1.15, .40, 5, .44, '#e4e6e2', '#5b86a8', '#7a6a58', 4, -1, '102')
        else:
            H.slabhome(n, -.95, 1.05, z, 1.45, .42, 5, .45, '#ece5d8', BAND[k], '#4f7f78', 3+k, 1, '101')
            H.slabhome(n, 1.95, 2.25, f(1.9, 2.2), 1.10, .40, 7, .45, '#e4e6e2', ('#5b86a8', '', '#c4694c', '#6f8a5a', '#5b86a8')[k], '#7a6a58', 6+k, -1, '102')
        n.bake()
        car(-2.3, -1.1, f(-2.3, -1.1), .55, .15, ('#b8402f', '#4f7f9a', '#b8402f', '#e8e4da', '#d9a63c')[k]); car(-.6, -1.2, f(-.6, -1.2), .55, .1, ('#e8e4da', '#d9a63c', '#4f7f9a', '#b8402f', '#4f7f9a')[k])
        grove([(x, y, f(x, y)-.05, h) for x, y, h in ((3.6, .4, 1.3), (-3.6, 1.6, 1.5), (1.0, -.1, 1.0))], GREEN, 4)
    else:
        n = Net(6+k)
        g = ('#5f9aa8', '#6a92b8', '#4f86a8', '#7a8fa0', '#5a9ab8')[k]
        c = ('#eef1f1', '#efe6d8', '#eef1f1', '#e8dcc4', '#f4f6f4')[k]
        H.podium(n, 0, 1.35, z, 2.35, .80, .40, '#ddd6c9', BAND[k], 3+k)
        q = z+.42
        a = H.tower_(n, -1.55, 1.40, q, .52, .48, 3.0+.2*(k % 3), g, c, 3+k, taper=.08, slope=(.32, 0, -.30, 0, .34)[k], fins=5)
        b = H.tower_(n, .15, 1.65, q, .58, .54, 4.5+.15*(k % 2), ('#4f86a8', '#5a8f96', '#6a92b8', '#6f8a9a', '#4f96b8')[k], c, 5+k, twist=(.8, -.7, 0, 0, 1.0)[k], taper=(.22, .20, .30, .10, .24)[k], roundness=(.55, .55, .8, 0, .6)[k])
        d = H.tower_(n, 1.65, 1.35, q, .46, .46, 2.4+.2*(k % 2), g, c, 7+k, fins=4)
        H.mast(n, .15, 1.65, b, .42)
        if k == 3:                                               # 옛 성내에는 기와 모자를 쓴 고층
            for x, y, e, w in ((-1.55, 1.40, a, .66), (1.65, 1.35, d, .60)):
                tiled_roof(x, y, e+.02, w*1.15, w*1.10, .46, .30, .18, '#5d6470')
        else:
            H.roofgarden(n, 1.65, 1.35, d, .40, .40, 5+k)
        n.bake()
        for i, x in enumerate((-3.2, -1.5, 1.2, 3.0)):
            y = -.55-.05*i
            if k in (2, 4):
                palm(x, y, f(x, y), 1.25, i+2, .03, .72)
            else:
                grove([(x, y, f(x, y)-.05, 1.05)], GREEN, i+2)
        person(.2, -1.1, f(.2, -1.1), .78, 1); person(.9, -1.3, f(.9, -1.3), .74, 3)
    _extras(k, t, zf)


for _k in range(5):
    globals()[f'home{_k}'] = (lambda k: lambda t: _home(k, t))(_k)


# 명소 열두 곳은 cities/spots_a.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'eulsuk': 'eulsuk', 'gamcheon': 'gamcheon', 'taejong': 'taejong', 'jagalchi': 'jagalchi', 'yongdu': 'yongdu', 'imsi': 'imsi', 'harbor': 'harbor', 'beomeo': 'beomeo', 'dongnae': 'dongnae', 'yonggung': 'yonggung', 'gwangan': 'gwangan', 'haeundae': 'haeundae'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_a'), SPOTS[name])
    raise AttributeError(name)
