"""충남: 대천해수욕장, 국립생태원, 공산성, 관촉사, 현충사, 독립기념관, 정림사지, 꽃지, 무령왕릉, 서해대교, 수덕사, 서산마애삼존불."""
from parts import *

STEP = ((0, -4.45), (.12, -3.75), (-.05, -3.05))
WAY = lambda y=-1.0, w=.6: trail([(0, -5.2), (.1, -3.4), (0, y)], w)


def slabs_(zf, pts=STEP, r=.44):
    slabs([(x, y, zf(x, y)+.03) for x, y in pts], r=r)


def _twin(x, y, z, H, s=1.0, c='#fbf3e4'):
    """두 날개가 맞닿은 기념탑."""
    g = C(.05, .006, 3)
    g.add(C.spun((x, y, z), [(0, 1.5*s), (.14, 1.5*s), (.24, 1.3*s)]), '#d9cbb8')
    for q in (-1, 1):
        g.add(C.rope([(x+q*.72*s, y-.1, z+.1), (x+q*.52*s, y-.05, z+H*.32), (x+q*.30*s, y, z+H*.66), (x+q*.16*s, y, z+H)], [.42*s, .34*s, .23*s, .10*s]), c, .03)
        g.dab(C.rope([(x+q*.60*s, y-.6*s, z+.2), (x+q*.30*s, y-.35*s, z+H*.6)], .07*s), '#e2d2bb', .03)
    g.bake(.036, TOY())


def _memorial(cx, cy, z, w, d, h, roof='#6f8a99'):
    """기둥이 늘어선 큰 기념관."""
    g = C(.04, .010, 4)
    g.add(C.brick((cx, cy, z+.16), (w+.35, d+.35, .20), .14), '#d9cbb8')
    g.add(C.brick((cx, cy+.15, z+h/2+.2), (w-.15, d-.25, h/2), .12), '#ffe0a0')
    m = int(2*w/.62)
    for i in range(m+1):
        x = cx-w+2*w*i/m
        g.add(C.cap((x, cy-d, z+.2), (x, cy-d, z+h+.2), .15), '#fbf3e4', .02)
    for u in LIN(0, 1, 4):
        g.add(C.cap((cx+w, cy-d+2*d*u, z+.2), (cx+w, cy-d+2*d*u, z+h+.2), .15), '#fbf3e4', .02)
    g.add(C.brick((cx, cy, z+h+.26), (w+.16, d+.16, .14), .12), '#fbf3e4', .03)
    g.bake(.038, TOY())
    tiled_roof(cx, cy, z+h+.42, w+.62, d+.62, 1.25, w*.78, .30, roof, lin(roof)**1.18*.86, '#f4ead8')


# 명소 열두 곳은 cities/spots_d.py에 새로 빚었다. 서로 부품을 빌려 쓰므로 부를 때 찾는다
SPOTS = {'gwanchok': 'gwanchok', 'ecorium': 'ecorium', 'jeongnim': 'jeongnim', 'muryeong': 'muryeong', 'seohae': 'seohae', 'gongsan': 'gongsan', 'sudeok': 'sudeok', 'kkotji': 'kkotji', 'daecheon': 'daecheon', 'triad': 'triad', 'hyeonchung': 'hyeonchung', 'independence': 'independence'}
for k_ in SPOTS:                                                 # 다른 데서 불러온 같은 이름의 부품이 앞을 막지 않게
    globals().pop(k_, None)


def __getattr__(name):
    if name in SPOTS:
        import importlib
        return getattr(importlib.import_module('cities.spots_d'), SPOTS[name])
    raise AttributeError(name)
