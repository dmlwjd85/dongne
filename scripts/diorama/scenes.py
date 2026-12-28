"""새 도시의 명소를 적은 재료로 빚는 장면 모음. 도시 자료 nation/<도시>.py의 한 줄이 명소 한 곳이다.

장면 함수는 뒤쪽(y > -1.6)에 큰 물체를 놓고 앞쪽은 비워 둔다. 앞쪽은 단계마다 grow()가 채운다.
sig는 그 명소를 알아보게 하는 상징물 이름이다(sigs.py). 자리는 sat, 크기는 ss로 바꾼다.
"""
from sigs import *
from cities.corners import train, platform, _ferry, cityhall, porch
from cities.pyeongtaek import _crane, boxes_
from cities.asan import redgate

SEED = [1]
RR = lambda k=0: random.Random(SEED[0]*31+k)
FOREST = dict(green=GREEN, deep=DARK, lime=LIME, maple=MAPLE[:3] if 'MAPLE' in globals() else GREEN, gold=GOLD, pink=PINK)
WALL = ('#d98a5c', '#e8c08a', '#c86f54', '#f0e2cc', '#9fc4c8', '#d9b48a', '#c4583f', '#b8c8a0')


def signal(zf, s, at_=(2.7, -1.2), ss=1.0):
    """상징물 하나 또는 여럿. 's'는 이름 또는 (이름, x, y, 크기) 목록."""
    if not s:
        return
    if isinstance(s, str):
        s = [(s, *at_, ss)]
    for n, x, y, k in s:
        sig(n, x, y, zf(x, y)-.02, k)


# ------------------------------------------------------------------ 단계마다 더해지는 소품
def wet(P, x, y):
    """그 자리가 물인지. 거리 함수는 배열을 받는다."""
    return float(P(np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0]) < 0


def tree_(x, y, zf, c, h=2.4):
    tree(x, y, zf(x, y)-.03, h, c, int(abs(x*7+y*3))+1)


GRASS = [
    ('벚꽃 핀 뜰', lambda zf, x, y: cherry(x, y, zf(x, y)-.03, 2.3, 3)), ('석등 켠 길', lambda zf, x, y: (lantern(x-.5, y+.2, zf(x, y), 1.2), lantern(x+.8, y-.5, zf(x, y), 1.05))),
    ('나들이 온 가족', lambda zf, x, y: (person(x-.5, y, zf(x, y), 1.35, 0), person(x+.4, y-.3, zf(x, y), 1.35, 1), person(x+1.1, y+.1, zf(x, y), 1.1, 2))),
    ('쉬어 가는 정자', lambda zf, x, y: pavilion(x, y+.2, zf(x, y)-.02, .85)), ('꽃밭과 나비', lambda zf, x, y: (flowers([(x-.7+.5*i, y-.4*(i % 2), zf(x, y)) for i in range(4)], AZ, 3, .2), butterflies([(x-.3, y, 1.3), (x+.7, y-.2, 1.1)], .30))),
    ('긴 의자 쉼터', lambda zf, x, y: (bench(x, y, zf(x, y), 1.15, .1), tree_(x+1.0, y+.6, zf, GREEN, 2.0))), ('꽃사슴이 온 날', lambda zf, x, y: deer(x, y, zf(x, y), 1.0, .3 if x > 0 else 2.8, True)),
    ('간식 수레', lambda zf, x, y: (cart(x, y, zf(x, y), 1.15), person(x-1.1 if x > 0 else x+1.1, y-.5, zf(x, y), 1.25, 2))), ('깃발 날리는 날', lambda zf, x, y: flags([(x-.5, y, zf(x, y)), (x+.5, y+.1, zf(x, y))], (RED, BLU), 2.3)),
    ('단풍 물든 가을', lambda zf, x, y: (tree_(x, y, zf, FOREST['maple'], 2.6), tree_(x+(-1.0 if x > 0 else 1.0), y-.5, zf, GOLD, 1.8))), ('물 뿜는 분수', lambda zf, x, y: fountain(x, y, zf(x, y), .95)),
    ('두루미 두 마리', lambda zf, x, y: (crane_bird(x, y, zf(x, y), 1.25, .3), crane_bird(x-1.0 if x > 0 else x+1.0, y-.4, zf(x, y), 1.05, 2.6))), ('자전거 탄 아이', lambda zf, x, y: bike(x, y, zf(x, y), 1.15, .15, RED, 1)),
    ('연 날리는 아이', lambda zf, x, y: (sig('kite', x+.5, y, zf(x, y), .95), person(x-.4, y-.2, zf(x, y), 1.3, 1))), ('솔숲 그늘', lambda zf, x, y: (oldpine(x, y, zf(x, y)-.03, 2.7, 3, -1 if x > 0 else 1),)),
    ('풍선 든 아이', lambda zf, x, y: (person(x, y, zf(x, y), 1.35, 3), blob([(K((.4, -.1, 1.0), (.5+.25*i, 0, 2.0), .02), GRY) for i in range(3)]+[(E((.5+.25*i, 0, 2.3+.12*(i % 2)), (.26, .24, .31)), (RED, YEL, BLU)[i], .01) for i in range(3)], x, y, zf(x, y)))),
    ('돌탑 쌓은 길', lambda zf, x, y: sig('doltap', x, y, zf(x, y), .8)), ('고양이 세 마리', lambda zf, x, y: [sig('cat', x-.8+.8*i, y-.2*(i % 2), zf(x, y), .62) for i in range(3)]),
    ('토끼가 노는 풀밭', lambda zf, x, y: [sig('rabbit', x-.45+.95*i, y-.25*i, zf(x, y), .68) for i in range(2)]), ('초록 덤불길', lambda zf, x, y: (lush(zf, [(x, y, 1.2), (x+.8, y-.4, .9)], 2, 1), lamp([(x-.8, y, zf(x, y))], 1.6))),
]
WATER_ = [
    ('돛단배 뜬 날', lambda zf, x, y: yacht([(x, y, 1.05, WHT), (x+1.0, y+.4, .8, '#ffc27a')])), ('황포돛배 나들이', lambda zf, x, y: ship(x, y, .02, 1.25, .12)), ('갈매기 떼', lambda zf, x, y: flock([(x-1.0, y+1.8, 3.2), (x, y+1.4, 2.7), (x+.8, y+1.9, 3.5)], 1.2)),
    ('고깃배 두 척', lambda zf, x, y: (boat(x, y, .02, 1.0, .15), boat(x-1.5 if x > 0 else x+1.5, y+.8, .02, .8, 2.9, BLU))), ('카약 타는 날', lambda zf, x, y: (canoe(x, y, .02, 1.05, .2, 0), canoe(x-1.2 if x > 0 else x+1.2, y+.7, .02, .95, -.2, 1))),
    ('물수리 앉은 말뚝', lambda zf, x, y: (blob([(K((0, 0, 0), (0, 0, 1.0), .14), '#a8683a'), (K((.7, .3, 0), (.7, .3, .7), .12), '#a8683a')], x, y, 0), gull(x-.05, y, 1.0, 1.35))), ('노란 부표 줄', lambda zf, x, y: buoys([(x-1.4+.6*i, y-.4+.12*math.sin(i*1.4)) for i in range(6)])), ('오리 가족', lambda zf, x, y: [sig('duck', x-.9+.75*i, y-.15*i, .03, (.62, .40, .40)[i]) for i in range(3)]),
    ('유람선 나들이', lambda zf, x, y: _ferry(x, y, .95)), ('백조 두 마리', lambda zf, x, y: (sig('swan', x, y, .03, .72), sig('swan', x-1.3 if x > 0 else x+1.3, y+.5, .03, .58, 3.1))), ('물새 노는 바위', lambda zf, x, y: (rocks([(x, y, 0, .75), (x+.65, y+.3, 0, .55)], 8), gull(x-.1, y-.1, .75, 1.3))),
]
PAVED = [
    ('구경 온 사람들', lambda zf, x, y: (person(x-.6, y, .15, 1.35, 0), person(x+.3, y-.4, .15, 1.35, 1), person(x+1.1, y+.1, .15, 1.2, 3))), ('파라솔 쉼터', lambda zf, x, y: parasol(x, y, .15, 1.2)), ('가로등 켠 저녁', lambda zf, x, y: (lamp([(x-.6, y+.3, .15), (x+.9, y+.2, .15)], 1.8), bench(x+.15, y-.2, .15, 1.0))),
    ('깃발 날리는 날', lambda zf, x, y: (flags([(x-.5, y, .15), (x+.5, y, .15)], (RED, BLU), 2.3), flowers([(x-.6, y-.6, .15), (x+.2, y-.7, .15), (x+.8, y-.6, .15)], (YEL, '#fff3dc', '#ff8a6b'), 3, .2))), ('물 뿜는 분수', lambda zf, x, y: fountain(x, y, .15, 1.0)), ('간식 수레', lambda zf, x, y: cart(x, y, .15, 1.2)),
    ('꽃 화분 길', lambda zf, x, y: bush([(x-.6, y, .1, .95, 1), (x+.4, y-.3, .1, .85, 1), (x+1.1, y+.1, .1, .7, 1)], 4)), ('자전거 탄 아이', lambda zf, x, y: bike(x, y, .15, 1.2, .15, BLU, 2)), ('풍선 파는 날', GRASS[15][1]),
    ('줄지은 자동차', lambda zf, x, y: (sig('car', x, y, .15, 1.0, 0, c=YEL), sig('car', x-1.7 if x > 0 else x+1.7, y-.5, .15, .85, 0, c='#8fc4e8'))), ('사진 찍는 날', lambda zf, x, y: (sig('camera', x, y, .15, .75), person(x-1.0 if x > 0 else x+1.0, y-.3, .15, 1.3, 2))), ('벚꽃 핀 거리', lambda zf, x, y: cherry(x, y, .1, 2.4, 4)),
]
FINALE = [('줄전구 켠 밤', lambda: lanterns([(-3.6+.9*i, -1.9, 2.5-.55*math.sin(pi*i/8)) for i in range(9)])), ('무지개 뜬 날', None), ('축제 여는 날', lambda: bunting(-4.2, 4.2, -1.7, .15, 2.4, .35)), ('불꽃 터지는 밤', lambda: (firework(-2.6, 2.8, 6.6, .8), firework(2.4, 3.2, 6.9, .9, (BLU, PNK, WHT)))), ('구름 걸린 날', lambda: clouds([(-3.0, 2.4, 5.6, .8), (3.0, 3.0, 5.9, .9)])), ('열기구 뜬 날', lambda: sig('balloon', 3.4, 2.6, 3.6, .75))]


def grow(zf, kind='grass', names=None):
    """앞쪽 두 자리와 가운데에 단계별 소품을 놓고 단계 이름을 돌려준다."""
    r = RR(5)
    pool = dict(grass=GRASS, water=WATER_, paved=PAVED)[kind]
    pick = r.sample(range(len(pool)), 3)
    flip = 1 if r.random() < .5 else -1
    spots_ = [(2.8*flip, -3.2), (-2.7*flip, -3.0), (.6*flip, -3.9)]
    out = []
    for k in (1, 2):
        n, f = pool[pick[k-1]]
        with at(k):
            f(zf, *spots_[k-1])
        out.append(n)
    end = [e for e in FINALE if e[1]]
    n, f = end[r.randrange(len(end))]
    with at(3):
        f()
        m = (person, person)
        if kind == 'water':
            yacht([(spots_[2][0], spots_[2][1], .8, WHT)])
        else:
            person(spots_[2][0], spots_[2][1], zf(*spots_[2]), 1.3, r.randrange(4))
            person(spots_[2][0]-.9, spots_[2][1]+.2, zf(*spots_[2]), 1.2, r.randrange(4))
    out.append(n)
    return out


def woods(zf, pts, trees='green', seed=3):
    """뒤쪽에 두른 나무. pts: (x, y, 키)"""
    c = FOREST.get(trees)
    for i, (x, y, h) in enumerate(pts):
        if trees == 'pine':
            oldpine(x, y, zf(x, y)-.03, h, seed+i, -1 if x > 0 else 1)
        elif trees == 'cherry':
            cherry(x, y, zf(x, y)-.03, h, seed+i)
        elif trees == 'ginkgo':
            ginkgo([(x, y, zf(x, y)-.05, h*.62)], seed+i)
        elif trees == 'willow':
            willow(x, y, zf(x, y)-.03, h*1.05, seed+i)
        elif trees == 'bamboo':
            bamboo([(x+.35*a, y+.3*b, zf(x, y)-.05) for a, b in ((-1, 0), (0, .8), (1, 0), (0, -.8))], seed+i, h*1.0)
        elif trees == 'camellia':
            tree(x, y, zf(x, y)-.03, h, DARK, seed+i); flowers([(x+.42*math.cos(k*2.4)*h*.3, y-.35, zf(x, y)+h*(.48+.09*k)) for k in range(5)], (RED, '#c42f3a'), seed+i, .19)
        elif trees == 'palm':
            SIG['palm'](x, y, zf(x, y), h*.36) if 'palm' in SIG else tree(x, y, zf(x, y)-.03, h, GREEN, seed+i)
        elif trees == 'mix':
            tree(x, y, zf(x, y)-.03, h, (GREEN, FOREST['maple'], GOLD, LIME)[(i+seed) % 4], seed+i)
        else:
            tree(x, y, zf(x, y)-.03, h, c or GREEN, seed+i)


def yard_(tone='spring', way=True, hill=0.0, pave=None, water=None, tw=.75):
    H = (lambda x, y: hill*np.clip((y-1.0)/1.6, 0, 1)) if hill else None
    return ground(tone=tone, way=trail([(0, -5.2), (.15, -3.4), (0, -.2)], tw) if way else None, hills=H, pave=pave, water=water)


# ------------------------------------------------------------------ 절, 성, 옛집
def hero(sig, k=2.0):
    """기와집이 서로 닮아 보이지 않게, 그곳을 상징하는 물건을 앞에 크게 세운다."""
    if not sig:
        return None, 1.0
    if isinstance(sig, str):
        return sig, k
    return [(n, x, y, q*(k if i == 0 else 1.15)) for i, (n, x, y, q) in enumerate(sig)], 1.0


ROOFS = ('#3f6f5f', '#5d6470', '#7a5a4a', '#3d6472', '#6a5f7a')       # 절마다 다른 기와 빛: 이끼, 먹, 흙, 쪽, 자주


def temple(n=1, tower=0, trees='maple', pond=False, bell=False, tile='#4d6f92', sig=None, sat=(2.7, -.9), ss=.9, red=True):
    """절. 층층 법당, 높은 돌탑, 큰 부처, 범종 가운데 하나가 주인공이다. 모두 큰 기와집 한 채로 보이지 않게 한다."""
    v = SEED[0] % 4
    if tower >= 5 or (n > 1 and v == 0):
        v = 1 if tower else 0
    if bell:
        v = 3
    tile = ROOFS[SEED[0]//4 % 5] if tile == '#4d6f92' else tile
    P = oval(2.3, -1.4, 1.7, 1.05) if pond else None
    zf = yard_('deep', hill=.75, water=P)
    z = lambda x, y: zf(x, y)-.05
    if v == 0:                                                   # 층마다 줄어드는 높은 법당
        hall(0, 1.7, z(0, 1.7), 1.95, 1.15, 1.25, 5, (.80, .80, .95, 1.30, .46), 4, red, True, tile=tile, steps=2)
        hall(0, 1.8, z(0, 1.7)+2.35, 1.35, .80, .85, 4, (.74, .74, .85, .90, .44), 5, red, False, tile=tile)
        hall(0, 1.9, z(0, 1.7)+4.05, .82, .52, .70, 3, (.66, .66, .95, .40, .42), 6, red, False, tile=tile)
        blob([(S((0, 0, 0), [(0, .16), (.12, .20), (.30, .11), (.62, .05)]), YEL)], 0, 1.9, z(0, 1.7)+6.1)
    elif v == 1:                                                 # 마당 가득한 돌탑과 뒤편의 작은 법당
        hall(1.7, 3.6, z(1.7, 3.6), 1.55, .72, 1.05, 4, (.60, .60, 1.05, 1.0, .40), 6, red, True, tile=tile)
        pagoda(-.7, .7, zf(-.7, .7), max(5, tower or 5), 1.45, 1.10)
        lanterns([(-3.0+.75*i, -.9, 1.35-.18*math.sin(pi*i/8)) for i in range(9)]) if SEED[0] % 3 == 0 else None
    elif v == 2:                                                 # 큰 금부처
        hall(1.9, 3.5, z(1.9, 3.5), 1.45, .72, 1.05, 4, (.60, .60, 1.05, .9, .40), 6, red, True, tile=tile)
        blob([(B((0, 0, .22), (1.75, 1.25, .24), .12), '#cdbfae'), (B((0, 0, .56), (1.35, .95, .16), .10), '#e4d8c6', .02)], -.6, 1.0, z(-.6, 1.0))
        SIG['buddha'](-.6, 1.0, z(-.6, 1.0)+.66, 2.7)
        if tower:
            pagoda(-3.4, 1.2, zf(-3.4, 1.2), tower, .78, .70)
    else:                                                        # 범종각
        blob([(B((0, 0, .20), (3.0, 1.75, .24), .12), '#cdbfae'), (B((0, 0, .52), (2.65, 1.45, .14), .10), '#e4d8c6', .02)], -.5, .9, z(-.5, .9))
        SIG['bell'](-.5, .9, z(-.5, .9)+.60, 1.72, 0, '#5a9f86', tile)
        hall(2.6, 3.9, z(2.6, 3.9), 1.05, .60, .95, 3, (.52, .52, .95, .6, .36), 6, red, True, tile=tile)
        if tower:
            pagoda(-3.9, .4, zf(-3.9, .4), tower, .74, .66)
    if pond:
        lotus(2.0, -1.4, .05, .85)
    woods(zf, [(-3.9, 3.0, 3.2), (4.1, 2.4, 2.9), (-2.4, 4.6, 2.6)], trees)
    if sig not in ('buddha', 'bell') or v not in (2, 3):
        signal(zf, sig, sat, ss*(1.35 if isinstance(sig, str) else 1))
    lush(zf, [(-1.9, -1.3, .8), (1.7, -.9, .7) if not pond else (3.9, .4, .8)], SEED[0], 1)
    return grow(zf)


def fort(double=False, trees='green', flag=True, water=False, tile='#4d6f92', hillside=False, sig=None, sat=(2.9, -1.6), ss=.85, tower=False, full=True):
    """성문과 성벽."""
    zf = yard_('spring', hill=.4, water=(lambda x, y: -(y+3.0)) if False else None)
    z = .12
    rampart(-4.6, 4.6, 1.2, z, 2.1, .85, (0, .85, 1.55), SEED[0] % 5+2)
    if full:
        hall(0, 1.25, z+2.15, 1.85, .72, 1.15, 4, (.62, .60, 1.1, 1.3, .40), 4, True, False, True, True, tile=tile)
    if double:
        hall(0, 1.3, z+4.3, 1.45, .55, .75, 4, (.60, .58, 1.05, 1.0, .42), 5, True, False, tile=tile)
    if tower:
        rampart(-4.4, -2.4, 1.0, z+2.0, 1.1, .7, None, 6)
    if flag:
        flags([(-3.4, 1.2, 2.3), (3.2, 1.2, 2.3)], (RED, BLU) if SEED[0] % 2 else (YEL, GRN), 1.8)
    woods(zf, [(-3.6, 3.3, 2.7), (3.7, 3.4, 2.9), (0, 4.4, 2.2)], trees)
    signal(zf, sig, sat, ss)
    lush(zf, [(-2.9, -.5, .9), (1.9, -.6, .7)], SEED[0], 1)
    return grow(zf)


def ruinfort(trees='pine', sig=None, sat=(-2.4, -.9), ss=.95, height=1.7, hall_=False):
    """산등성이를 따라 도는 산성."""
    zf = ground(tone='spring', way=trail([(.6, -5.2), (.9, -3.0), (2.2, -1.0)], .6), hills=lambda x, y: 1.9*np.clip((y+.8-.3*np.sin(x))/3.2, 0, 1)**1.2)
    r = RR(2)
    P = [(-4.6, .2), (-2.6, .9), (-.6, 1.0), (1.4, 1.7), (3.2, 2.5), (4.7, 2.8)]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(P, P[1:])):
        L = math.hypot(x1-x0, y1-y0)/2+.12
        mx, my = (x0+x1)/2, (y0+y1)/2
        a = math.atan2(y1-y0, x1-x0)
        wrap(lambda: rampart(-L, L, 0, 0, height*(.85+.3*r.random()), .7, None, 3+i, True), mx, my, zf(mx, my)-.35, a, 1.0)
    if hall_:
        pavilion(-2.6, 3.0, zf(-2.6, 3.0), 1.35)
    woods(zf, [(.4, 4.0, 2.6), (-4.0, 3.2, 2.8), (3.2, 4.3, 2.4)], trees)
    signal(zf, sig, sat, ss)
    lush(zf, [(3.6, .0, .9), (-3.7, -1.5, .8)], SEED[0], 1)
    return grow(zf)


def oldhouse(kind='giwa', trees='pine', wall=True, sig=None, sat=(2.6, -1.3), ss=.85, tile='#4a5f78', pond=False):
    """옛집. giwa 기와집, choga 초가집, mix 둘 다. 집은 뒤로 물리고 그 집의 이야기를 담은 물건을 마당에 크게 놓는다."""
    zf = yard_('spring', water=oval(2.6, -1.6, 1.6, .95) if pond else None)
    tile = ('#7b7f86', '#6f6a62', '#66757a', '#857468')[SEED[0] % 4] if tile == '#4a5f78' else tile
    if kind == 'choga':
        choga(.9, 2.7, .12, 1.6, .95, 1.0, 1.05, 0, 3); choga(-2.9, 1.5, .12, 1.0, .75, .85, .95, 0, 5)
    elif kind == 'mix':
        hall(1.1, 3.0, .12, 1.45, .72, 1.0, 4, (.54, .54, .95, 1.0, .36), 4, False, tile=tile); choga(-2.8, 1.4, .12, 1.05, .75, .85, 1.0, 0, 5)
    else:
        hall(.9, 3.2, .12, 1.55, .74, 1.0, 4, (.54, .54, .95, 1.1, .36), 4, False, tile=tile); hall(-2.9, 2.0, .12, .80, .72, .90, 2, (.44, .46, .80, .45, .30), 6, False, tile=tile)
    if wall:
        fence([(-1.5, -.9), (.0, -1.0)] if pond else [(-4.4, -.4), (-2.6, -.5)], .12, .62, tile)
    jars([(3.5, 1.3), (4.1, 1.7), (3.9, .7), (3.2, .6)], zf)
    big, k = hero(sig, 2.0)
    signal(zf, big, (-.2, .55) if not pond else (-.9, .6), ss*k if isinstance(big, str) else 1)
    woods(zf, [(4.0, 3.2, 2.9), (-4.2, 3.6, 2.7)], trees)
    lush(zf, [(-2.4, -1.2, .8), (2.2, -1.0, .6) if not pond else (4.2, .2, .6)], SEED[0], 1)
    return grow(zf)


def jars(pts, zf):
    """장독대."""
    for i, (x, y) in enumerate(pts):
        q = (.42, .34, .30, .36)[i % 4]
        blob([(S((0, 0, 0), [(0, .55*q/.42), (.30*q/.42, .80*q/.42), (.72*q/.42, .72*q/.42), (.95*q/.42, .50*q/.42)]), ('#a5643f', '#96583a', '#b8734a')[i % 3]), (E((0, 0, 1.0*q/.42), (.55*q/.42, .55*q/.42, .13)), '#d0a070', .02)], x, y, zf(x, y)-.03, .72)


def seowon(trees='ginkgo', sig='book', sat=(2.7, -1.4), ss=.75, gate=True, tile='#4a5f78'):
    """서원과 향교. 앞에 트인 다락집과 붉은 홍살문, 마당에 큰 책이나 붓을 놓는다."""
    zf = yard_('spring', hill=.35)
    tile = ('#6d7563', '#75695c', '#5f7276', '#7d7a6a')[SEED[0] % 4] if tile == '#4a5f78' else tile
    if SEED[0] % 2:                                              # 다락집이 앞, 배움채는 뒤에 작게
        for x in (-2.75, -1.65, -.55):
            for y in (.65, 1.75):
                blob([(K((0, 0, 0), (0, 0, 1.55), .17), '#a5683f')], x, y, .12)
        hall(-1.65, 1.2, 1.60, 1.45, .68, .95, 3, (.56, .56, .95, 1.0, .38), 4, False, False, True, True, tile=tile)
        hall(2.2, 3.7, zf(2.2, 3.7)-.05, 1.35, .66, .95, 4, (.50, .50, .90, .9, .34), 6, False, True, tile=tile)
        redgate(2.3, .3, .12, 1.0, 2.3) if gate else None
        at_ = (.5, -.9)
    else:
        hall(-1.7, 3.6, zf(-1.7, 3.6)-.05, 1.45, .70, .95, 4, (.52, .52, .92, 1.0, .36), 4, False, True, tile=tile)
        hall(2.9, 2.6, .12, .80, .62, .85, 2, (.42, .42, .78, .45, .30), 7, False, tile=tile)
        redgate(-.1, 1.2, .12, 1.55, 3.3) if gate else None
        at_ = (2.1, .1)
    big, k = hero(sig, 2.0)
    signal(zf, big, at_, ss*k if isinstance(big, str) else 1)
    grove(on(zf, [(-3.9, 3.0, 3.6), (4.1, 4.0, 3.1)]), FOREST.get(trees, GREEN), 3) if trees == 'ginkgo' else woods(zf, [(-4.0, 3.2, 3.2), (4.1, 3.9, 3.0)], trees)
    lush(zf, [(-2.7, -1.1, .7), (3.4, -1.0, .7)], SEED[0], 1)
    return grow(zf)


def office(tile='#4d6f92', trees='green', double=True, sig='drum', sat=(-2.9, -1.2), ss=.85):
    """관아와 객사. 두 층 문루가 주인공이고 큰 북과 깃발을 세운다."""
    zf = yard_('spring', True)
    tile = ('#2f6f78', '#4c6b58', '#5b5f78')[SEED[0] % 3] if tile == '#4d6f92' else tile
    for x in (-1.75, -.6, .6, 1.75):
        for y in (.9, 2.3):
            blob([(B((0, 0, .18), (.26, .26, .18), .08), '#cdbfae'), (K((0, 0, .3), (0, 0, 1.75), .19), '#c4483a', .01)], x, y, .12)
    hall(0, 1.6, 1.85, 2.15, .92, 1.15, 5, (.74, .74, 1.15, 1.55, .46), 4, True, False, True, True, tile=tile)
    if double:
        hall(3.6, 3.3, .12, .85, .62, .90, 2, (.44, .44, .80, .50, .30), 7, True, tile=tile)
    flags([(-3.1, .7, .15), (3.0, .5, .15)], (RED, BLU), 2.6)
    big, k = hero(sig, 1.75)
    signal(zf, big, (0, -.4), ss*k if isinstance(big, str) else 1)
    woods(zf, [(-4.0, 3.2, 3.0), (4.3, 1.6, 2.4)], trees)
    lush(zf, [(-3.7, -1.2, .8), (3.4, -1.3, .7)], SEED[0], 1)
    return grow(zf)


def cliffhouse(water='river', trees='pine', tile='#4d6f92', sig=None, sat=(-2.6, -1.0), ss=.8, big=True, h=1.6):
    """물가 벼랑 위 누각."""
    L = area([(-5.6, 5.6), (-5.6, .4), (-2.4, -.3), (.8, -.9), (3.4, -.7), (5.6, -.2), (5.6, 5.6)])
    zf = ground(water=lambda x, y: -L(x, y), sea=water, tone='spring', hills=lambda x, y: h*np.clip((y+.3)/1.0, 0, 1))
    crag(1.0, .1, 0, 3.0, .75, h+.55, 15, SEED[0] % 7+1, moss='#7db556')
    if big:
        hall(.8, 1.7, zf(.8, 1.7)-.05, 2.3, .95, 1.25, 5, (.74, .72, 1.35, 1.7, .46), 4, True, True, True, True, tile=tile)
    else:
        pavilion(.9, 1.4, zf(.9, 1.4)-.05, 1.65, 6)
    woods(zf, [(-3.3, 2.0, 3.0), (3.9, 2.8, 2.8), (-1.6, 4.0, 2.4)], trees)
    signal(lambda x, y: max(.05, zf(x, y)), sig, sat, ss)
    crests([(-1.6, -2.4, .5), (1.4, -2.0, .45)], 3)
    return grow(lambda x, y: .05, 'water')


def lakehouse(trees='willow', tile='#4d6f92', bridge=True, sig=None, sat=(-2.9, -.6), ss=.7, sides=6):
    """못 가운데 정자."""
    P = oval(.2, -.3, 4.0, 2.9)
    zf = ground(water=P, sea='pond', tone='spring')
    g = C(.05, .02, 3)
    g.add(E((.2, .5, .0), (1.6, 1.25, .42)), '#7db556')
    g.bake(.05, STONE())
    rocks([(.2+1.55*math.cos(a), .5+1.2*math.sin(a), 0, .42) for a in LIN(0, 2*pi*11/12, 12)], 3)
    pavilion(.2, .6, .38, 1.55, sides, tile)
    if bridge:
        beamway([(-4.3, 1.8, .5), (-2.8, 1.4, .75), (-1.3, .9, .5)], .40, '#c07a48', '#fff3e0', 0, 0, True)
    if trees == 'willow':
        willow(-3.4, 3.4, zf(-3.4, 3.4), 3.2, 2); willow(3.7, 2.8, zf(3.7, 2.8), 2.9, 4)
    else:
        woods(zf, [(-3.4, 3.4, 3.0), (3.7, 3.0, 2.8)], trees)
    lotus(2.6, -.6, .05, .75, ('#ff8fb0', '#ffb3c8')); lotus(-2.0, -1.2, .05, .6)
    signal(lambda x, y: .05, sig, sat, ss)
    return grow(lambda x, y: .05 if wet(P, x, y) else zf(x, y), 'water')


def stones(what='tower', n=5, r=1.35, h=1.05, trees='pine', sig=None, sat=(2.6, -1.0), ss=.8, rear=True, field_=None):
    """들판의 돌 문화재: tower 돌탑, buddha 돌부처, relief 새긴 부처, pole 당간, stele 비석, dolmen 고인돌."""
    zf = yard_('spring', way=True, hill=.3)
    if what == 'tower':
        pagoda(0, 1.3, .15, n, r, h)
    elif what == 'twin':
        pagoda(-1.9, 1.3, .15, n, r*.85, h*.9); pagoda(1.9, 1.3, .15, n, r*.85, h*.9)
    elif what == 'buddha':
        mireuk(0, 1.4, .15, 5.2, '#d3c4ad', n % 3, 3)
    elif what == 'seat':
        crag(0, 2.8, .1, 2.4, .8, 3.0, 14, 4, moss='#7db556'); buddha(0, 1.0, .2, 1.75, '#d3c4ad')
    elif what == 'relief':
        relief(0, 1.6, .12, 5.0, SEED[0] % 5+2)
    elif what == 'petro':                                        # 바위그림: 고래와 사람을 새긴 물가 절벽
        g = C(.06, .02, 4)
        for x, y, z, a, b, c, q in ((0, 2.1, 1.9, 3.3, .8, 1.95, '#b7a28c'), (-3.0, 2.0, 1.2, 1.1, .8, 1.3, '#a89482'), (3.1, 2.1, 1.1, 1.1, .8, 1.2, '#c6b29c'), (.6, 2.6, 3.5, 1.9, .6, .7, '#a89482')):
            g.add(B((x, y, z), (a, b, c), .48), q, .18)
        for u, w, k, f in ((-1.75, 2.75, .95, 1), (1.35, 2.95, .80, -1), (.0, 1.75, 1.10, 1), (2.15, 1.65, .70, -1), (-2.2, 1.45, .62, -1)):
            g.add(E((u, 1.10, w), (.82*k, .16, .30*k)), '#f0dfc2', .02); g.add(E((u+f*.92*k, 1.10, w+.14*k), (.17*k, .15, .34*k)), '#f0dfc2', .05); g.add(E((u-f*.15*k, .96, w+.05*k), (.34*k, .07, .07*k)), '#b7a28c', .01)
        for u in (-.45, -.15, .15, .45):
            g.add(E((u-.55, 1.10, 3.42), (.07, .14, .13)), '#f0dfc2', .01)
        g.add(R([(-1.35, 1.08, 3.30), (-1.0, 1.08, 3.14), (-.1, 1.08, 3.14), (.25, 1.08, 3.30)], .09), '#f0dfc2', .02)
        g.bake(.045, STONE()); lush(zf, [(-3.6, 1.0, .9), (3.7, 1.0, .9)], 3, 1)
    elif what == 'pole':
        SIG['pole'](0, 1.2, .15, 1.15)
    elif what == 'stele':
        SIG['stele'](0, 1.2, .15, 1.75)
    elif what == 'dolmen':
        SIG['dolmen'](0, 1.4, .15, 1.75); SIG['dolmen'](-3.1, 2.9, .15, .75); SIG['dolmen'](3.3, 2.7, .15, .8)
    woods(zf, [(-3.8, 3.2, 3.2), (3.8, 3.4, 3.1)]+([(1.9, 4.5, 2.4)] if rear else []), trees)
    if field_:
        flowers([(-3.8+.62*i, -.2-.5*(i % 2), .15) for i in range(4)]+[(1.6+.62*i, -.3-.5*(i % 2), .15) for i in range(4)], field_, 3, .22)
    signal(zf, sig, sat, ss)
    lush(zf, [(-2.5, -.6, .9), (3.8, .6, .8)], SEED[0], 1)
    return grow(zf)


def tombs(n=3, trees='pine', gate=False, sig=None, sat=(2.6, -1.3), ss=.8, big=1.0, house=False):
    """왕릉과 고분군."""
    zf = yard_('spring')
    P = [(0, 1.8, 2.3, 1.8), (-3.0, .8, 1.35, 1.0), (3.1, 1.0, 1.35, 1.05), (-2.4, 3.6, 1.2, .9), (2.6, 3.6, 1.25, .95), (0, 4.4, 1.0, .7)]
    for i, (x, y, r, h) in enumerate(P[:n]):
        mound(x, y, r*big, h*big, z=.1, seed=i+2)
    if gate:
        redgate(0, -1.3, .12, 1.0, 2.0)
        g = C(.03, .01, 3)
        for q in (-1, 1):
            g.add(B((q*1.7, -.5, .75), (.18, .16, .62), .12), '#d6c8b4'); g.add(E((q*1.7, -.5, 1.55), (.22, .20, .24)), '#e4d8c6', .04)
        g.bake(.032, STONE())
    if house:
        hall(-3.2, -.2, .12, .95, .70, 1.0, 2, (.46, .46, .85, .6, .32), 6, True)
    woods(zf, [(-4.1, 3.6, 2.9), (4.2, 2.6, 2.9)], trees)
    signal(zf, sig, sat, ss)
    lush(zf, [(1.9, -.9, .7)], SEED[0], 1)
    return grow(zf)


def village(kind='hanok', trees='mix', slope=False, sig=None, sat=(2.6, -1.4), ss=.75, cols=None):
    """마을. hanok 한옥, choga 초가, color 비탈의 색색 집, white 하얀 집, brick 옛 벽돌 거리."""
    if kind in ('color', 'white', 'brick'):
        r = RR(3)
        zf = ground(tone='spring', pave=lambda x, y: np.abs(x+.5*np.sin(y))-.75, hills=lambda x, y: (2.6 if slope else .1)*np.clip((y+.8)/5, 0, 1))
        cs = cols or dict(color=('#e8604c', '#ffc93d', '#4f9fd0', '#5fae6a', '#ff9db5', '#fffaf0', '#9a7fd0', '#f08a3c'), white=(WHT,)*3, brick=('#c4583f', '#b87a58', '#d9a06c'))[kind]
        rf = dict(color=('#4f6f92', '#c4583f', '#5a7a5a', '#8a5a6a'), white=('#2f7fd4', '#4f94d0'), brick=('#4a5a72', '#5a4a4a'))[kind]
        for i, (x, y) in enumerate([(-3.4, 3.7), (-1.6, 3.9), (1.7, 3.8), (3.5, 3.6), (-3.5, 1.8), (-1.9, 1.9), (1.9, 1.8), (3.6, 1.7), (-3.3, -.1), (3.3, -.2)]):
            h = 1.0+.5*r.random()
            z = zf(x, y)-.1
            block(x, y, z, .78, .66, h, cs[(i*3+SEED[0]) % len(cs)], WHT, 1, 2, seed=i+2, side=True, band=False, lit=.8)
            gable(x, y, z+h, .78, .66, .55, rf[i % len(rf)], axis='x' if i % 2 else 'y')
    elif kind == 'choga':
        zf = yard_('spring', hill=.5)
        for i, (x, y, s) in enumerate(((-2.6, 2.9, 1.1), (.4, 3.3, 1.15), (3.1, 2.7, 1.1), (-3.0, .3, 1.05), (2.7, .1, 1.1))):
            choga(x, y, zf(x, y)-.05, 1.25, .85, .95, s, 0, 3+i)
    else:
        zf = yard_('spring', hill=.7)
        for i, (x, y, w) in enumerate(((-2.7, 3.5, 1.25), (.9, 3.7, 1.55), (3.7, 2.4, .95), (-3.2, 1.0, 1.15), (.9, 1.3, 1.5))):
            hall(x, y, zf(x, y)-.05, w, .72, 1.05, 3, (.50, .50, .95, w*.65, .36), 4+i, False, tile=('#4a5f78', '#566b80')[i % 2])
        fence([(-1.9, -.4), (3.6, -.4)], .12, .62, '#4a5f78')
    woods(zf, [(-4.2, 4.5, 2.0), (4.3, 4.6, 2.0), (4.2, .9, 2.0)] if kind not in ('hanok', 'choga') else [(-4.2, 4.6, 2.2), (4.2, 4.4, 2.2), (-1.0, 2.2, 1.9)], trees)
    signal(zf, sig, sat, ss)
    return grow(zf)


# ------------------------------------------------------------------ 산과 물
def mountain(kind='rock', trees='mix', peaks=3, top=None, sig=None, sat=(-2.7, -1.1), ss=.85, h=5.0, snow=False, hut=None, cloud=False):
    """산. rock 바위산, green 숲산, ridge 억새 능선."""
    zf = ground(tone='deep' if kind != 'ridge' else 'spring', way=trail([(.5, -5.2), (.2, -3.2), (1.0, -1.4)], .6), hills=lambda x, y: .9*np.clip((y+.6)/2.4, 0, 1))
    r = RR(4)
    if kind == 'rock':
        crag(0, 2.6, .3, 3.5, 1.4, h, 24, SEED[0] % 9+1, moss=None if snow else '#7db556', peak=(r.uniform(-1.2, 1.2), 0), sharp=1.3, r=.55)
        if peaks > 1:
            crag(-2.7, 1.5, .3, 1.5, .8, h*.55, 12, SEED[0] % 7+3, moss='#7db556')
    else:
        g = C(.35, .05, SEED[0])
        for i, (x, y, rx, hh) in enumerate(((0, 2.9, 2.7, h*.86), (-2.7, 2.4, 1.9, h*.60), (2.9, 2.3, 2.0, h*.66))[:peaks]):
            g.add(S((x, y, .1), [(0, rx), (hh*.45, rx*.72), (hh*.8, rx*.36), (hh, rx*.12)]), ('#5fa04a', '#7db556', '#4f9048')[i])
            for k in range(7):
                a = k*2.4
                g.dab(E((x+rx*.6*math.cos(a), y-rx*.4+.3*math.sin(a), hh*(.15+.1*k)), (rx*.3, rx*.3, hh*.13)), ('#8fc25e', '#4a8c44')[k % 2], .2)
        g.bake(.055, glaze('turf', .62, .12, .18, felt=.5, bump=.45, bscale=15))
        if kind == 'ridge':
            silvergrass([(-3.6+.8*i, .2+.35*(i % 3), zf(-3.6+.8*i, .2), 1.3) for i in range(10)], 3)
    if top == 'pavilion':
        pavilion(0, 2.4, h*(.80 if kind == 'rock' else .82), 1.05)
    elif top == 'altar':
        rampart(-1.1, 1.1, 2.2, h*.76, .9, .8, None, 3, False)
        flags([(-.6, 2.0, h*.76+.9), (.6, 2.0, h*.76+.9)], (RED, YEL), 1.3)
    elif top == 'hut':
        hall(0, 2.2, h*.74, 1.25, .65, .95, 3, (.50, .50, .9, .8, .36), 5, True)
    elif top == 'tower':
        g = C(.03, .006, 3)
        g.add(K((0, 2.4, h*.75), (0, 2.4, h*.75+1.9), .30, .22), WHT); g.add(E((0, 2.4, h*.75+2.0), (.55, .55, .34)), '#8fc4e0', .03); g.add(K((0, 2.4, h*.75+2.2), (0, 2.4, h*.75+3.1), .07), RED, .01)
        g.bake(.032, TOY())
    if snow:
        clouds([(-1.5, 2.0, h*.55, .7), (1.7, 2.0, h*.62, .8)]) if cloud else None
    if cloud and not snow:
        clouds([(-2.3, 1.2, h*.52, .75), (2.2, 1.4, h*.60, .85)])
    if hut:
        hall(2.6, .6, zf(2.6, .6)-.05, 1.05, .70, 1.0, 3, (.50, .50, .9, .65, .34), 7, True)
    if trees == 'pine':
        pines([(x, y, zf(x, y)-.05, q) for x, y, q in ((-3.6, .3, 1.9), (3.7, .2, 1.8), (-1.8, .0, 1.6), (2.0, -.4, 1.6))], 3)
    else:
        a, b = dict(mix=(FOREST['maple'], GREEN), green=(GREEN, DARK), maple=(FOREST['maple'], GOLD), pink=(PINK, GREEN), azalea=(PINK, PINK), gold=(GOLD, ORANGE if 'ORANGE' in globals() else GOLD)).get(trees, (GREEN, LIME))
        grove(on(zf, [(-3.9, .5, 1.7), (-3.0, -.1, 1.4), (3.9, .4, 1.7), (3.1, -.3, 1.4), (1.9, -.4, 1.1), (-1.9, -.5, 1.1)]), (a, b), 3)
    signal(zf, sig, sat, ss)
    return grow(zf)


def falls(tier=1, w=.8, trees='green', sig=None, sat=(-3.0, -.6), ss=.7, h=4.6, hall_=False, cols=None, sea=False):
    """폭포와 소."""
    P = join(oval(.3, -1.0, 2.6, 1.5), trail([(.4, -1.5), (.9, -3.4), (1.4, -5.4)], .85)) if not sea else (lambda x, y: y+.2)
    zf = ground(water=P, sea='pond' if not sea else 'sea', tone='deep', hills=lambda x, y: .4*np.clip((y-.6)/1, 0, 1))
    c = cols or ('#a8988a', '#bdae9e', '#958678')
    crag(-2.6, 2.4, .1, 2.1, 1.3, h, 18, SEED[0] % 7+1, c, '#7db556', (1.0, 0), 1.2, .55)
    crag(3.0, 2.4, .1, 2.1, 1.3, h*.95, 18, SEED[0] % 5+4, c, '#7db556', (-1.0, 0), 1.2, .55)
    crag(.3, 3.0, .1, 1.6, .8, h*.92, 12, 5, c, '#7db556', r=.6)
    g = C(.05, .02, 4)
    zt = h*.86
    for t in range(tier):
        a, b = zt*(1-t/tier), zt*(1-(t+1)/tier)
        yy = 1.9-.45*t
        for i in range(int(w/.16)*2+1):
            x = .3-w+2*w*i/(int(w/.16)*2)
            g.add(R([(x, yy+.35, a+.05), (x, yy, a-.15), (x+.03*math.sin(i), yy-.15, b+.05)], [.13, .15, .17]), ('#ffffff', '#dff2f8', '#eefaff')[i % 3], .04)
        for i in range(6):
            g.add(E((.3-w+2*w*i/5, yy-.30, b+.14), (.26, .22, .18)), WHT, .05)
    g.bake(.038, WET())
    rocks([(-2.1, -1.6, 0, .6), (2.7, -1.2, 0, .65), (3.0, -2.4, 0, .5), (-1.9, -2.6, 0, .5)], 4) if not sea else rocks([(-2.8, -.3, 0, .7), (3.0, -.4, 0, .7)], 4)
    woods(lambda x, y: h*.72, [(-3.2, 2.7, 1.8), (3.5, 2.8, 1.8)], trees)
    if hall_:
        hall(-3.0, .2, zf(-3.0, .2), 1.0, .70, 1.0, 3, (.48, .48, .88, .62, .34), 6, True)
    signal(zf, sig, sat, ss)
    return grow(lambda x, y: .05 if wet(P, x, y) else zf(x, y), 'grass' if not sea else 'water')


def valley(trees='maple', bridge=True, pav=False, sig=None, sat=(-3.0, -1.2), ss=.7, cols=('#c6b3a3', '#ad9b92', '#d7c6b4')):
    """바위 계곡."""
    P = trail([(-1.0, 5.4), (-.4, 3.0), (.8, 1.0), (-.2, -1.2), (.5, -3.2), (.2, -5.4)], .95)
    zf = ground(water=P, sea='river', tone='deep', hills=lambda x, y: 1.5*np.clip((np.abs(x)-2.0)/2.2, 0, 1)*np.clip((y+2.6)/2.4, 0, 1))
    crag(-3.2, 2.4, .6, 1.5, 1.3, 3.3, 13, SEED[0] % 7+1, cols, '#7db556'); crag(3.5, 1.9, .6, 1.3, 1.5, 2.9, 12, SEED[0] % 5+3, cols, '#7db556')
    rocks([(-1.2, 1.6, 0, .75), (1.9, .2, 0, .7), (-1.5, -.7, 0, .65), (1.4, -1.9, 0, .55), (.1, 2.6, 0, .55), (.6, -.2, 0, .38)], SEED[0] % 6+2, cols)
    if bridge:
        beamway([(-2.2, .4, 1.15), (0, .3, 1.45), (2.3, .4, 1.15)], .36, '#c07a48', '#d9604a' if SEED[0] % 2 else '#fff3e0', 0, 0, True)
    if pav:
        pavilion(-2.7, .0, zf(-2.7, .0), 1.15)
    grove(on(zf, [(-4.2, .2, 1.7), (4.2, -.2, 1.7), (2.6, 3.8, 1.8), (-2.2, 4.2, 1.7), (1.6, 4.4, 1.6), (-3.7, -1.0, 1.3)]), dict(maple=(FOREST['maple'], GOLD), green=(GREEN, LIME), pink=(PINK, GREEN)).get(trees, (GREEN, DARK)), 3)
    signal(zf, sig, sat, ss)
    return grow(lambda x, y: zf(x, y) if not wet(P, x, y) else .1)


def cave(sig='torch', gold=False, sat=(-2.8, -1.3), ss=.7, trees='green', train_=False, light=('#8fe0ff', '#ffb0e0')):
    """동굴."""
    zf = ground(tone='deep', way=trail([(.2, -5.2), (.3, -3.0), (0, .6)], .8), hills=lambda x, y: .5*np.clip((y-.8)/1, 0, 1))
    g = C(.30, .05, SEED[0])
    for x, y, rx, h in ((-2.4, 2.4, 1.9, 3.4), (0, 3.2, 2.6, 4.9), (2.5, 2.4, 1.9, 3.7), (-3.9, 1.6, 1.0, 1.9), (4.0, 1.6, 1.0, 2.0)):
        g.add(S((x, y, 0), [(0, rx), (h*.5, rx*.82), (h*.85, rx*.45), (h, rx*.12)]), '#5f9a4a' if y > 2.8 else '#8f8478')
    g.cut(E((0, 1.0, 1.05), (1.75, 2.1, 1.70)), '#4a3f46', .10)
    for i in range(10):
        a = i*2.4
        g.dab(E((2.6*math.cos(a), 2.4+math.sin(a), 3.2+.6*math.sin(i)), (1.0, .9, .7)), ('#7db556', '#4f9048')[i % 2], .2)
    g.bake(.050, STONE())
    t = C(.04, .015, 4)
    for i, x in enumerate((-1.25, -.72, -.2, .36, .9, 1.35)):
        L = (.75, .5, .85, .55, .8, .6)[i]
        t.add(K((x, .55+.2*(i % 2), 2.45-abs(x)*.55), (x, .55, 2.45-abs(x)*.55-L), .19, .05), '#f0c860' if gold else '#e0cfae')
        t.add(K((x*1.02, .35, .1), (x*1.02, .4, .1+L*.75), .20, .06), '#e8b840' if gold else '#d0bd9a')
    t.bake(.034, WET())
    if light:
        blob([(E((q*.9, 1.4, .8), (.28, .2, .28)), c) for q, c in zip((-1, 1), light)], 0, 0, .1)
    if train_:                                                   # 광차
        x, y = 2.6, -1.0
        blob([(K((-1.5, -.42, .08), (1.5, -.42, .08), .06), GRY), (K((-1.5, .42, .08), (1.5, .42, .08), .06), GRY)]+[(B((-1.2+.6*i, 0, .04), (.10, .62, .04), .03), '#8a5a3c', .01) for i in range(5)]+[(B((0, 0, .72), (.82, .52, .36), .12), '#5f7f9c', .01)]+[(K((u, -.56, .30), (u, .56, .30), .22), '#3f3f48', .01) for u in (-.45, .45)]+[(E((-.4+.4*i, -.1+.2*(i % 2), 1.14), (.30, .28, .24)), ('#e8b84a', '#8a8078', '#c9a24a')[i], .02) for i in range(3)], x, y, zf(x, y), 1.0)
    grove(on(zf, [(-4.2, 3.6, 1.6), (4.2, 3.6, 1.6), (-4.1, .0, 1.4), (4.1, -.1, 1.4)]), FOREST.get(trees, GREEN), 3)
    signal(zf, sig if sig != 'torch' else None, sat, ss)
    if sig == 'torch':
        for q in (-1, 1):
            blob([(K((0, 0, 0), (0, 0, 1.4), .09), BRN), (E((0, 0, 1.62), (.17, .16, .28)), YEL, .02), (E((0, -.02, 1.52), (.20, .18, .18)), ORG, .03)], q*2.2, -1.0, .15)
    return grow(zf)


sig_ = lambda *a, **k: SIG[a[0]](*a[1:], **k)


def shore(kind='beach', sun=False, rock=0, trees='pine', parasols=3, sig=None, sat=(-2.6, -.2), ss=.9, sand=True, pier=False, tone=None, pebble=False, tower=False):
    """바닷가."""
    L = area([(-5.6, 5.6), (-5.6, -.2), (-3.0, -.9), (0, -1.1), (3.0, -1.7), (5.6, -2.0), (5.6, 5.6)])
    zf = ground(water=lambda x, y: -L(x, y), tone=tone or ('sand' if not pebble else 'rock'), top=.30, round_=1.0)
    r = RR(6)
    if pebble:
        rocks([(r.uniform(-4, 4), r.uniform(-.6, 1.2), .15, r.uniform(.2, .34)) for _ in range(26)], 5, ('#6f7480', '#8a8f9a', '#5a5f6a', '#a0a4ae'))
    cs = ((RED, WHT), (BLU, WHT), (YEL, WHT), (GRN, WHT), (PNK, WHT))
    for i in range(parasols):
        parasol(-1.6+1.75*i if not sig else .4+1.6*i, .5-.35*(i % 2), .3, 1.15, cs[(i+SEED[0]) % 5])
    if sun:
        sunball(1.2, 4.6, 3.2, 1.25)
    if rock:
        crag(3.2, 1.9, .2, 1.3, .8, rock, 9, SEED[0] % 6+1, moss='#7db556')
    if tower:
        lighthouse(3.4, 2.6, .25, 3.8, .62)
    if pier:
        beamway([(-1.2, .4, .75), (-1.6, -1.6, .85), (-2.2, -3.6, .85)], .42, '#c07a48', WHT, 1.4, 0, True)
    woods(zf, [(-3.9, 3.2, 3.0), (-2.2, 4.0, 2.5), (3.9 if not rock else 1.6, 3.9, 2.7)], trees)
    signal(zf, sig, sat, ss)
    crests([(-3.0, -2.4, .5), (.6, -2.9, .5), (3.2, -3.4, .45)], 3)
    with at(1):
        person(-3.4, .2, .3, 1.3, 2) if not sig else None
    return grow(lambda x, y: .05, 'water')


def harbor(light=RED, boats=3, shops=3, sig=None, sat=(-3.2, .6), ss=.95, trees='green', cranes=0, big=None, roofs=('#4f94d0', '#e8604c', '#3fae96', '#ffb53d')):
    """항구와 어시장."""
    L = area([(-5.6, 5.6), (-5.6, -.4), (-1.0, -.5), (.6, -.6), (5.6, -.4), (5.6, 5.6)])
    zf = ground(water=lambda x, y: -L(x, y), tone='stone' if 'stone' in TONE else 'rock', pave=lambda x, y: L(x, y)+.25, top=.45, round_=.35, foam=.18)
    for i in range(shops):
        x = -2.9+2.7*i if shops > 2 else -1.9+3.4*i
        c = WALL[(i*2+SEED[0]) % len(WALL)]
        block(x, 3.0, .4, 1.15, .85, 1.35+.5*((i+SEED[0]) % 2), c, WHT, 1+(i+SEED[0]) % 2, 3, seed=i+2, lit=.9, band=False)
        gable(x, 3.0, 1.75+.5*((i+SEED[0]) % 2), 1.15, .85, .6, roofs[(i+SEED[0]) % 4])
    if light:
        lighthouse(3.9, .6, .4, 3.7, .55, light)
    for i in range(cranes):
        _crane(-2.6+2.6*i, 1.2, .4, 4.4, (ORG, BLU, RED)[i % 3], .85)
    for i, (x, y, q, c) in enumerate(((-2.7, -1.7, .1, RED), (.2, -1.5, 3.0, BLU), (2.6, -1.9, .1, '#3fae8a'))[:boats]):
        boat(x, y, .02, 1.05, q, c)
    if big == 'ship':
        SIG['ship'](.4, -1.9, .0, 1.45, 0, NAV)
    signal(lambda x, y: .42, sig, sat, ss)
    boxes_(1.9, 1.1, .42, 3, 2, 2, SEED[0] % 5+1) if False else None
    crests([(-1.4, -3.4, .5), (1.6, -3.0, .45)], 3)
    return grow(lambda x, y: .05, 'water')


def seacliff(kind='arch', sig=None, sat=(-2.8, -.8), ss=.8, trees='pine', c=None, light=False, sun=False, stairs_=False, n=1):
    """바다 바위. arch 구멍 난 바위, column 주상절리, stack 촛대바위, isle 섬."""
    L = area([(-5.6, 5.6), (-5.6, 1.6), (-2.8, 1.2), (-.4, 1.9), (2.4, 1.5), (5.6, 1.9), (5.6, 5.6)])
    zf = ground(water=lambda x, y: -L(x, y), tone='spring', hills=lambda x, y: 1.4*np.clip((y-1.6)/1.2, 0, 1))
    cc = c or dict(arch=('#b8a390', '#a08d7e', '#ccb8a2'), column=('#6f6a74', '#827b82', '#5f5b68'), stack=('#c9b098', '#b39a84', '#dcc6ae'), isle=('#a8988a', '#bdae9e', '#958678'))[kind]
    if kind == 'arch':
        g = C(.20, .04, SEED[0])
        g.add(R([(-1.7, .3, -.2), (-1.5, .3, 1.9), (-.3, .3, 3.1), (1.1, .3, 2.4), (1.5, .3, -.2)], [.95, .85, .80, .85, 1.0]), cc[0])
        for i in range(9):
            a = i*2.4
            g.dab(E((1.6*math.cos(a), 0, 1.6+1.4*math.sin(a)), (.6, .8, .4)), cc[1+i % 2], .15)
        g.add(E((-.2, .3, 3.75), (1.0, .7, .30)), '#7db556', .10)
        g.bake(.045, STONE())
        pines([(-.4, .3, 3.8, 1.5), (.4, .4, 3.7, 1.2)], 3)
    elif kind == 'column':
        column_rocks(0, .5, -.1, 13, 5, .55, SEED[0], lambda i, j: .8+.75*j+.5*math.sin(i*.8+j), cc)
    elif kind == 'stack':
        crag(-1.4, .4, -.1, .75, .6, 5.0, 7, 3, cc, None, r=.36, sharp=2.5); crag(.9, .5, -.1, .85, .6, 3.4, 8, 5, cc, '#7db556', r=.42, sharp=2.2); crag(2.6, .3, -.1, .8, .55, 2.0, 7, 7, cc, '#7db556', r=.40)
    else:
        for i in range(n):
            x, y, s = ((-.2, .2, 1.0), (-3.2, 1.0, .5), (3.1, .8, .6))[i]
            crag(x, y, -.1, 2.2*s, 1.25*s, 3.0*s, 15, SEED[0] % 6+i, cc, '#6fae52', r=.5)
            pines([(x-.6*s, y, 2.3*s, 1.7*s), (x+.7*s, y+.1, 2.0*s, 1.5*s), (x, y+.2, 2.7*s, 1.6*s)], 3+i)
    rocks([(-2.9, -.3, 0, .6), (2.7, -.7, 0, .55), (.2, -1.0, 0, .45)], 4, cc)
    if light:
        lighthouse(3.6, 3.0, zf(3.6, 3.0), 3.4, .52, WHT, RED)
    if sun:
        sunball(3.2, 4.8, 4.0, 1.05)
    if stairs_:
        beamway([(4.3, 2.4, 1.9), (3.4, 1.0, 1.4), (2.2, .0, .8)], .34, '#c07a48', WHT, 1.1, 0, True)
    woods(zf, [(-3.8, 3.6, 2.6), (.3, 4.2, 2.5)]+([(3.8, 3.8, 2.6)] if not light else []), trees)
    signal(lambda x, y: .05, sig, sat, ss)
    crests([(-1.4, -2.2, .5), (1.8, -2.0, .5), (3.6, -2.6, .4)], 3)
    return grow(lambda x, y: .05, 'water')


def bridge(kind='cable', c='#fffaf2', water='sea', sig=None, sat=(2.8, -.6), ss=.8, trees='green', deck='#d9cbb8', cars=True, people=False):
    """다리. cable 사장교, susp 현수교, arch 아치, sway 출렁다리."""
    land = join(oval(-5.2, 2.6, 1.9, 2.6), oval(5.4, 1.4, 1.9, 2.4))
    zf = ground(water=lambda x, y: -land(x, y), sea=water, tone='deep', hills=(lambda x, y: 1.6*np.clip(-land(x, y)/.8, 0, 1)) if kind == 'sway' else None)
    A, D_ = np.array((-5.0, 1.9, 2.0)), np.array((5.0, .9, 2.0))
    f = lambda t: A+(D_-A)*t+np.array((0, 0, (-.55 if kind == 'sway' else .35)*math.sin(pi*t)))
    g = C(.03, .006, 3)
    for v in (-.42, 0, .42):
        g.add(R([tuple(f(t)+np.array((0, v, 0))) for t in LIN(0, 1, 15)], .20), deck, .08)
    if kind in ('cable', 'susp', 'sway'):
        T = (.25, .75) if kind != 'sway' else (.10, .90)
        H = 6.0 if kind != 'sway' else 4.4
        for t in T:
            p = f(t)
            for v in (-.55, .55):
                g.add(K((p[0], p[1]+v, -.2), (p[0], p[1]+v*.75, H), .22, .15), c, .03)
            for h in (H-.4, 3.0):
                g.add(K((p[0], p[1]-.45, h), (p[0], p[1]+.45, h), .12), c, .02)
        if kind == 'cable':
            for t in T:
                p = f(t)
                for k in range(1, 6):
                    for u in (-1, 1):
                        g.add(K((p[0], p[1]-.42, H-.2-.3*(5-k)), tuple(f(t+u*.045*k)+np.array((0, -.45, .1))), .035), '#ffd985', .008)
        else:
            for v in (-.45, .45):
                a, b = f(T[0]), f(T[1])
                g.add(R([tuple(a+(b-a)*q+np.array((0, v, (H-.2-a[2])*(2*q-1)**2+.25))) for q in LIN(0, 1, 15)], .06), RED if kind == 'sway' else '#ffd985', .01)
                for q in LIN(.08, .92, 11):
                    e = a+(b-a)*q
                    g.add(K((e[0], e[1]+v, f(T[0]+(T[1]-T[0])*q)[2]), (e[0], e[1]+v, e[2]+(H-.2-a[2])*(2*q-1)**2+.25), .028), '#ffd985', .006)
    else:
        for v in (-.5, .5):
            g.add(R([tuple(f(.12+.76*q)+np.array((0, v, 3.3*math.sin(pi*q)-.2))) for q in LIN(0, 1, 15)], .20), c, .02)
            for q in LIN(.12, .88, 8):
                e = f(.12+.76*q)
                g.add(K((e[0], e[1]+v, e[2]), (e[0], e[1]+v, e[2]+3.3*math.sin(pi*q)-.3), .05), WHT, .01)
        for t in (.12, .5, .88):
            p = f(t)
            g.add(K((p[0], p[1], -.2), (p[0], p[1], p[2]), .34, .30), '#cdbfa8', .03)
    g.bake(.036, TOY())
    if cars and kind != 'sway':
        for t, col in ((.36, RED), (.62, YEL)):
            p = f(t); SIG['car'](p[0], p[1], p[2]+.18, .62, math.atan2(D_[1]-A[1], D_[0]-A[0]), c=col)
    if kind == 'sway' or people:
        for t, k in ((.36, 0), (.52, 1), (.66, 2)):
            p = f(t); person(p[0], p[1], p[2]+.18, 1.05, k)
    grove(on(zf, [(-4.3, 3.4, 1.6), (-4.4, .8, 1.3), (4.5, 2.8, 1.5)]), FOREST.get(trees, GREEN) if trees != 'maple' else (FOREST['maple'], GOLD), 3)
    signal(lambda x, y: .05, sig, sat, ss)
    crests([(-1.8, -.6, .5), (1.2, -1.4, .5), (-.4, -2.6, .45), (2.4, 3.0, .4)], 3)
    return grow(lambda x, y: .05, 'water')


def cablecar(over='sea', c=(RED, BLU, YEL), peak=3.4, sig=None, sat=(-2.9, -1.4), ss=.75, trees='green'):
    """케이블카."""
    water = over in ('sea', 'river')
    L = join(oval(-4.6, 2.6, 2.2, 2.0), oval(4.0, 2.4, 2.4, 2.2))
    zf = ground(water=(lambda x, y: -L(x, y)) if water else None, sea='sea' if over == 'sea' else 'river', tone='deep', hills=None if water else (lambda x, y: .8*np.clip((y+.4)/2, 0, 1)), way=None if water else trail([(0, -5.2), (-.6, -2.4), (-2.8, -.4)], .6))
    crag(3.6, 2.6, .1, 1.9, 1.3, peak, 15, SEED[0] % 6+1, moss='#6fae52', r=.55) if over != 'green' else mound(3.4, 2.6, 2.4, peak, z=.1)
    block(-3.6, 2.3, .15, 1.15, .85, 1.5, '#f0e2cc', WHT, 1, 3, roof='#4f94d0', seed=3, lit=.9)
    block(3.6, 2.5, peak*.88, .80, .60, .85, '#f0e2cc', WHT, 1, 2, roof='#e8604c', seed=5, lit=.9)
    a, b = np.array((-3.4, 1.9, 2.6)), np.array((3.5, 2.1, peak*.88+1.35))
    g = C(.02, .004, 3)
    for v in (-.18, .18):
        g.add(R([tuple(a+(b-a)*t+np.array((0, v, -.35*math.sin(pi*t)))) for t in LIN(0, 1, 11)], .05), '#54636c', .01)
    g.bake(.030, TOY())
    for t, col, s in ((.22, c[0], 1.0), (.50, c[1], 1.1), (.78, c[2], .9)):
        p = a+(b-a)*t+np.array((0, -.1, -.35*math.sin(pi*t)))
        blob([(B((0, 0, -.95), (.42, .34, .40), .16), col), (B((0, 0, -.55), (.44, .36, .07), .05), WHT, .02), (K((0, 0, -.5), (0, 0, 0), .05), '#54636c', .01)], *p, s, 0, [(B((q*.20, -.32, -.92), (.15, .12, .20), .05), '#a8dcf0') for q in (-1, 1)])
    woods(lambda x, y: peak*.8, [(4.4, 3.4, 1.7)], trees)
    grove(on(zf, [(-4.6, 3.8, 1.5), (-2.4, 3.8, 1.4), (1.6, 3.4, 1.4)] if not water else [(-4.6, 3.8, 1.5), (-2.8, 3.9, 1.3)]), FOREST.get(trees, GREEN), 3)
    signal(lambda x, y: .05 if water else zf(x, y), sig, sat, ss)
    if water:
        crests([(-1.4, -.8, .5), (1.8, -1.2, .5), (0, -2.8, .45)], 3)
    return grow(lambda x, y: .05 if water else zf(x, y), 'water' if water else 'grass')


def lake(trees='willow', deck=True, sig=None, sat=(-1.6, -.4), ss=1.0, fount=False, hills=True, boats='duck', pav=False, reeds_=False, flower=None, sea='pond', tower=False, houses=False):
    """호수와 물가 산책길."""
    P = oval(.3, -.2, 4.1, 2.9)
    zf = ground(water=P, sea=sea, tone='spring', hills=(lambda x, y: 1.3*np.clip((y-2.6)/1.4, 0, 1)) if hills else None)
    if deck:
        beamway([(-4.4, 1.6, .55), (-2.6, 1.9, .60), (-.4, 1.5, .60), (1.6, 1.9, .60), (3.6, 1.5, .55)], .38, '#c07a48', WHT, 1.4, 0, True)
    if fount:
        blob([(R([(0, 0, 0), (0, 0, 1.6), (q*.55, w*.4, 1.9), (q*.95, w*.7, .6)], [.10, .10, .09, .05]), '#e8f8fc', .03) for q, w in ((-1, 0), (1, 0), (-.5, -1), (.5, -1), (.4, 1))], .5, -.2, .05, 1.15, m=WET())
    if boats == 'duck' and not fount:
        SIG['duck'](.9, -.3, .03, 1.05); SIG['duck'](2.6, -.9, .03, .7)
    elif boats == 'swan':
        SIG['swan'](.9, -.3, .03, 1.05); SIG['swan'](2.7, -.9, .03, .7, 3.1)
    elif boats == 'boat':
        ship(.9, -.4, .02, 1.35, .1)
    if pav:
        pavilion(3.0, 2.8, zf(3.0, 2.8), 1.25)
    if tower:
        blob([(K((0, 0, 0), (0, 0, 3.6), .34, .24), WHT), (E((0, 0, 3.8), (.80, .80, .40)), '#8fc4e0', .04), (K((0, 0, 4.0), (0, 0, 5.2), .09, .03), RED, .01)], 2.9, 3.2, zf(2.9, 3.2))
    if houses:
        for i, (x, h) in enumerate(((-2.9, 3.6), (-1.2, 4.6), (.6, 3.9), (2.4, 5.0))):
            block(x, 3.9, .3, .62, .55, h, ('#5fa0c8', '#e8e2dc', '#7fc0d0', '#d9cfc4')[i], WHT, 6, 2, '#cfeaf4', seed=i+2, door=False, lit=.6)
    if trees == 'willow':
        willow(-3.7, 3.3, zf(-3.7, 3.3), 3.0, 2); willow(3.9 if not pav else 1.2, 3.4, zf(3.9, 3.4), 2.8, 4)
    else:
        woods(zf, [(-3.7, 3.4, 2.9), (-1.5, 4.2, 2.5), (1.4, 4.2, 2.5), (3.8, 3.5, 2.8)], trees)
    if reeds_:
        reeds([(x, y, .05) for x, y in ((-3.6, -.4), (-3.3, -1.0), (3.9, .4), (3.7, -.4), (-3.9, .2), (4.0, -.1))], 3)
    if flower:
        flowers([(-2.6+.6*i, 2.6+.2*(i % 2), zf(-2.6+.6*i, 2.6)) for i in range(9)], FLOW.get(flower, flower), 3, .24)
    signal(lambda x, y: .05, sig, sat, ss)
    pads([(-2.2, -1.5, .34), (-1.6, -1.9, .28), (3.2, .3, .3)], 3)
    return grow(lambda x, y: .05 if wet(P, x, y) else zf(x, y), 'water')


def damsite(sig=None, sat=(-2.8, -2.0), ss=.8, trees='maple', n=5):
    P = lambda x, y: np.where(y > 1.4, -9., y+.1)
    zf = ground(water=ALL, sea='river', foam=0)
    dam(1.2, .1, 3.9, 2.9, n)
    for q in (-1, 1):
        mound(q*4.6, 1.6, 1.2, 2.6, z=0, ry=2.6)
    grove([(-4.3, 2.4, 2.2, 1.4), (4.4, 2.6, 2.2, 1.4), (-4.4, .2, 1.4, 1.1), (4.4, .3, 1.4, 1.1)], (FOREST['maple'], GREEN) if trees == 'maple' else (GREEN, DARK), 3)
    signal(lambda x, y: .05, sig, sat, ss)
    crests([(-1.4, -2.4, .5), (1.6, -2.0, .5)], 3)
    return grow(lambda x, y: .05, 'water')


# ------------------------------------------------------------------ 꽃과 숲, 들
FLOW = dict(tulip=(RED, YEL, PNK), lavender=('#9a7fd8', '#b59ae8', '#8468c4'), canola=('#ffd52e', '#ffe15c', '#f5c51e'), cosmos=('#ff9dc4', '#fff0f6', '#e868a0'), rose=('#e0385a', '#ff8fa8', '#fff0f0'), sunflower=('#ffc21e', '#ffb300', '#ffd54a'), azalea=('#f0569a', '#ff86b8', '#e03f86'), mixed=(RED, YEL, '#b07fcf', WHT), hydrangea=('#6f8fe0', '#9aa8f0', '#c99ae0'), lotus=('#ff9dbd', '#ffc6d8', '#fff0f6'), white=(WHT, '#fff3dc', '#f7ecd8'), mum=('#ffb52e', '#e8604c', '#fff3dc'))


def garden_(flower='tulip', house=None, trees='green', sig=None, sat=(2.7, -.3), ss=.95, arch=False, hill=.6):
    """꽃밭과 정원. house: 'glass' 온실, 'mill' 풍차, 'hut' 오두막, 'pav' 정자"""
    zf = ground(tone='spring', way=trail([(.2, -5.2), (.5, -2.6), (-.3, .2), (.4, 2.4)], .55), hills=lambda x, y: hill*np.clip((y-.2)/3, 0, 1))
    F = FLOW[flower]
    for q in (-1, 1):
        for j in range(4):
            y = -.7+.95*j
            flowers([(q*(1.35+.52*i), y, zf(q*(1.35+.52*i), y)) for i in range(6 if not (house and j > 1) else 3)], (F[j % len(F)], F[(j+1) % len(F)]), 3+j, .25)
    if house == 'glass':
        glasshouse(0, 3.5, zf(0, 3.5)-.1, 2.6, 1.15, 2.7, n=6)
    elif house == 'mill':
        blob([(S((0, 0, 0), [(0, 1.05), (1.6, .78), (2.4, .62)]), CRM), (S((0, 0, 2.4), [(0, .78), (.5, .55), (.9, .08)]), RED, .02)]+[(B((math.cos(a)*.95, -.75, 2.3+math.sin(a)*.95), (.85, .05, .20), .04, (0, -a, 0)), WHT, .01) for a in (.5, .5+pi/2, .5+pi, .5+1.5*pi)]+[(E((0, -.78, 2.3), (.16, .12, .16)), YEL, .01)], -2.6, 3.2, zf(-2.6, 3.2), 1.1, 0, [(E((0, -1.0, .55), (.26, .2, .42)), BRN), (E((.1, -.85, 1.4), (.18, .2, .22)), '#ffdf94')])
    elif house == 'hut':
        block(-2.4, 3.2, zf(-2.4, 3.2)-.05, 1.15, .85, 1.3, '#d9a06c', WHT, 1, 3, seed=3, band=False); gable(-2.4, 3.2, zf(-2.4, 3.2)+1.2, 1.15, .85, .8, '#c4583f')
    elif house == 'pav':
        pavilion(-2.6, 3.0, zf(-2.6, 3.0), 1.45)
    if arch:
        blob([(E((1.15*math.cos(a), 0, .1+2.1*math.sin(a)), (.26, .24, .24)), F[i % len(F)], .02) for i, a in enumerate(LIN(0, pi, 15))], .3, -1.6, .15)
    woods(zf, [(-4.1, 4.2, 2.6), (4.0, 4.0, 2.7), (2.2, 4.5, 2.3)], trees)
    signal(zf, sig, sat, ss)
    return grow(zf)


def forest(kind='meta', sig=None, sat=(-2.4, -1.4), ss=.75, hut=None, floor=None, rail=False):
    """숲길. meta 메타세쿼이아, pine 솔숲, birch 자작나무, bamboo 대숲, ginkgo 은행나무길, cherry 벚꽃길, maple 단풍길, camellia 동백숲"""
    zf = ground(tone='deep', way=trail([(.2, -5.2), (-.2, -2.0), (.3, 1.6), (0, 5.4)], .85), way_col=floor or ('#d3b184', '#f0d7a8'))
    P = [(q*(1.55+.95*j+.25*(i % 2)), -.9+1.45*i) for i in range(4) for q in (-1, 1) for j in range(3 if i else 2)]
    r = RR(7)
    if kind == 'meta':
        meta([(x, y, zf(x, y)-.05, 3.4+.7*r.random()) for x, y in P if abs(x) < 3.4], 3)
    elif kind == 'bamboo':
        bamboo([(x*1.0+r.uniform(-.2, .2), y+r.uniform(-.3, .3), zf(x, y)-.05) for x, y in P for _ in range(2)], 3, 3.4)
    elif kind == 'birch':
        for x, y in P:
            blob([(K((0, 0, 0), (0, 0, 3.0), .12, .08), WHT)]+[(E((r.uniform(-.25, .25), 0, 2.4+.3*k), (.42, .38, .30)), ('#a6cf6a', '#c5de7a', '#8fc25e')[k % 3], .05) for k in range(4)], x, y, zf(x, y)-.05, .95+.2*r.random(), 0, [(B((0, -.1, .4+.45*k), (.08, .06, .04), .02), DRK) for k in range(4)], step=.045)
    elif kind == 'pine':
        for i, (x, y) in enumerate(P[::2]+P[3::4]):
            oldpine(x, y, zf(x, y)-.03, 3.0+.5*r.random(), i+2, -1 if x > 0 else 1)
    elif kind in ('cherry', 'ginkgo', 'maple'):
        woods(zf, [(x, y, 2.9+.5*r.random()) for x, y in P[::2]+P[1::4]], kind)
    elif kind == 'camellia':
        for x, y in P[::2]+P[1::3]:
            tree(x, y, zf(x, y)-.03, 2.7, DARK, int(abs(x*9))+1)
        flowers([(x+r.uniform(-.5, .5), y-.45, 1.4+.8*r.random()) for x, y in P], (RED, '#c42f3a'), 5, .20)
        flowers([(r.uniform(-1, 1), r.uniform(-3, 1.5), .15) for _ in range(9)], (RED, '#c42f3a'), 6, .13)
    else:
        woods(zf, [(x, y, 2.7+.5*r.random()) for x, y in P[::2]], 'green')
    if hut:
        hall(2.9, -.9, .12, .95, .70, .95, 2, (.46, .46, .85, .55, .32), 6, True) if hut == 'hall' else (block(2.9, -.8, .12, .95, .75, 1.05, '#c98a55', WHT, 1, 2, seed=3, band=False), gable(2.9, -.8, 1.15, .95, .75, .85, '#8a5230'))
    if rail:
        train([(0, 3.0), (0, -1.0)], '#fbfaf6', RED, .8) if False else None
    signal(zf, sig, sat, ss)
    person(.2, -1.2, zf(.2, -1.2), 1.3, SEED[0] % 4)
    return grow(zf)


def farm(crop='apple', barn=RED, sig=None, sat=(2.5, -.9), ss=1.15, trees='green', rows=3):
    """농장. crop: apple peach pear persimmon tangerine grape berry rice tea ginseng pepper corn cabbage barley"""
    zf = ground(tone='spring', way=trail([(-.4, -5.2), (-.2, -2.0), (-.6, 1.8)], .5), hills=(lambda x, y: 1.1*np.clip((y+.5)/4, 0, 1)) if crop in ('tea', 'tangerine') else None)
    r = RR(8)
    if crop in ('apple', 'peach', 'pear', 'persimmon', 'tangerine', 'plum'):
        col = dict(apple=RED, peach='#ffa898', pear='#f0cc78', persimmon=ORG, tangerine='#ff9a2a', plum='#a6c84a')[crop]
        for i, (x, y) in enumerate(((-3.6, .1), (-3.4, 1.9), (-1.9, 3.4), (1.1, .5), (2.9, 1.4), (1.3, 2.4), (3.7, 3.2))):
            tree(x, y, zf(x, y)-.03, 2.2, GREEN if i % 2 else LIME, i+2)
            blob([(E((.62*math.cos(k*1.7), -.55-.15*math.sin(k), 1.35+.42*math.sin(k*2.1)), (.15, .14, .15)), col, .01) for k in range(6)], x, y, zf(x, y), .95, step=.04)
    elif crop in ('grape',):
        for j in range(3):
            y = -.4+1.35*j
            blob([(K((u, 0, 0), (u, 0, 1.35), .07), BRN) for u in (-1.5, 0, 1.5)]+[(E((-1.5+.42*k, 0, 1.45+.08*(k % 2)), (.34, .40, .20)), ('#5fae4a', '#4a9440')[k % 2], .05) for k in range(8)]+[(E((-1.2+.62*k, -.35, 1.0), (.16, .15, .24)), ('#7a4fa8', '#9a6fcf')[k % 2], .01) for k in range(5)], 2.4, y, zf(2.4, y), 1.0, step=.04)
            blob([(K((u, 0, 0), (u, 0, 1.35), .07), BRN) for u in (-1.0, 1.0)]+[(E((-1.1+.42*k, 0, 1.45), (.34, .40, .20)), ('#5fae4a', '#4a9440')[k % 2], .05) for k in range(6)]+[(E((-.8+.62*k, -.35, 1.0), (.16, .15, .24)), '#7a4fa8', .01) for k in range(3)], -2.9, y, zf(-2.9, y), 1.0, step=.04)
    else:
        c, h = dict(rice=(('#e8c24a', '#d6a93a', '#c9c24a'), .55), tea=(('#4a9440', '#5fae4a', '#3f8238'), .50), ginseng=(('#3f8238', '#4a9440', RED), .35), pepper=(('#3f9440', RED, '#4aa848'), .5), corn=(('#6fae4a', '#ffd23d', '#5a9a40'), .85), cabbage=(('#a6d07a', '#c5e8a0', '#8fc25e'), .28), barley=(('#a6cf5a', '#c5de7a', '#8fbf4a'), .5), berry=(('#4aa848', RED, '#5fb858'), .26))[crop]
        for j in range(5):
            y = -.7+1.0*j
            for q, n, x0 in ((-1, 6, .75), (1, 7, .45)):
                g = C(.10, .02, j)
                for i in range(n):
                    x = q*(x0+.32+.60*i)
                    z = zf(x, y)
                    g.add(E((x, y, z+h*.4), (.36, .30, h*.62)), c[(i+j) % 2 if crop in ('tea', 'rice', 'cabbage', 'barley') else (0 if (i+j) % 3 else 1)], .08)
                g.bake(.05, LEAF())
        if crop == 'ginseng':
            for j in range(3):
                blob([(B((0, 0, .95), (1.9, .35, .05), .04, (.35, 0, 0)), '#3a4350')]+[(K((u, 0, 0), (u, 0, .9), .05), BRN) for u in (-1.6, 0, 1.6)], 2.5, .0+1.5*j, .12)
    if barn:
        x, y = -2.9 if crop != 'grape' else -.3, 3.7
        block(x, y, zf(x, y)-.05, 1.15, .85, 1.35, barn, WHT, 1, 3, seed=3, band=False); gable(x, y, zf(x, y)+1.25, 1.15, .85, .9, '#4a5a72')
    woods(zf, [(4.2, 4.4, 2.5), (-4.4, 4.2, 2.3)], trees)
    signal(zf, sig if sig is not None else (crop if crop in SIG else None), sat, ss)
    return grow(zf)


def wetland(birds='crane', sig=None, sat=(-2.6, -.8), ss=.8, tower=False, trees='green', boardwalk=True):
    """갈대 습지."""
    P = join(trail([(-5.4, .8), (-2.0, -.2), (1.0, .8), (5.4, -.4)], 1.0), oval(1.2, 1.0, 1.9, 1.3))
    zf = ground(water=P, sea='pond', tone='meadow' if 'meadow' in TONE else 'spring')
    r = RR(9)
    reeds([(x, y, .1) for x, y in ((-3.9, 2.4), (-3.2, 2.9), (-2.4, 2.5), (-1.6, 3.0), (3.6, 2.7), (4.1, 2.0), (3.0, 3.3), (-3.9, -1.4), (-3.2, -1.7), (3.7, -1.9), (3.0, -1.6), (4.2, -1.3), (-.6, 3.4), (.6, 3.7), (1.8, 3.5))], 4, 1.35)
    if boardwalk:
        beamway([(-4.6, 1.9, .55), (-1.8, 1.9, .70), (.6, 2.6, .70), (3.6, 1.8, .65), (4.8, .8, .55)], .36, '#c07a48', WHT, 1.4, 0, True)
    if birds == 'crane':
        crane_bird(-.9, .2, .05, 1.65, .2); crane_bird(1.4, .5, .05, 1.45, 2.8)
    elif birds:
        SIG[birds](.2, .4, .05, .95)
    if tower:
        blob([(K((q, w, 0), (q*.8, w*.8, 2.4), .10), BRN) for q in (-.6, .6) for w in (-.5, .5)]+[(B((0, 0, 2.5), (.85, .75, .12), .08), '#c98a55', .02), (B((0, 0, 3.6), (.95, .85, .10), .08), RED, .01)]+[(K((q, w, 2.5), (q, w, 3.6), .08), BRN, .01) for q in (-.65, .65) for w in (-.55, .55)], -3.2, 3.6, .1)
    woods(zf, [(4.1, 4.3, 2.4), (-1.4, 4.6, 2.1)], trees)
    signal(lambda x, y: .1, sig, sat, ss)
    return grow(lambda x, y: .05 if wet(P, x, y) else .15)


def salt(sig=None, sat=(2.4, -.6), ss=.9):
    """염전."""
    zf = ground(pave=lambda x, y: np.abs(y-1.0)-2.6, tone='sand', brick=(1.9, 1.3), pave_col=('#cfe6ee', '#e4f2f6', '#bcdbe6', '#f3e2c0'))
    blob([(S((x, y, 0), [(0, .62), (.5, .36), (.85, .06)]), ('#ffffff', '#eef6fa')[i % 2]) for i, (x, y) in enumerate(((-3.0, 1.8), (-1.5, 2.4), (0, 1.6), (1.6, 2.3), (-2.3, .3), (-.6, .2)))], 0, 0, .15)
    block(2.9, 3.6, .15, 1.4, .85, 1.3, '#a8683f', WHT, 1, 3, seed=3, band=False); gable(2.9, 3.6, 1.45, 1.4, .85, .8, '#5a4a4a')
    SIG['wheel'](-3.3, 3.5, .15, .85)
    signal(zf, sig, sat, ss)
    return grow(zf, 'paved')


# ------------------------------------------------------------------ 도시와 놀이
def museum(style='dome', c='#e8e2dc', roof='#8fc4e0', sig=None, sat=(-2.7, -1.1), ss=1.05, trees='green', pave=True, tall=False, w=2.9):
    """박물관과 전시관. dome 둥근 지붕, box 상자, wave 물결 지붕, hanok 기와지붕, glass 유리, brick 벽돌"""
    zf = ground(pave=ALL) if pave else yard_('spring')
    if style == 'hanok':                                         # 기와를 얹은 전시관은 한옥 주택처럼 보여 쓰지 않는다
        style = ('box', 'wave', 'glass', 'box', 'dome')[SEED[0] % 5]
        roof = ('#ff9f6b', '#7fc4b8', '#f4b65a', '#9fb4e8', '#e88fa8')[SEED[0]//5 % 5]
        sig, k = hero(sig, 1.6)
        ss *= k
    if style == 'dome':
        blob([(S((0, 0, 0), [(0, w*.86), (1.5, w*.86), (1.6, w*.90)]), c), (E((0, 0, 1.6), (w*.80, w*.62, 1.9)), roof, .04)]+[(R([(w*.80*math.cos(a)*math.cos(b), w*.62*math.sin(a)*math.cos(b), 1.6+1.93*math.sin(b)) for b in LIN(0, pi/2, 6)], .06), WHT, .01) for a in LIN(0, 2*pi*11/12, 12)], 0, 1.7, .12, 1.0, step=.04)
        block(0, -.3, .12, .95, .45, 1.15, c, WHT, 1, 3, seed=3, band=True)
    elif style == 'wave':
        block(0, 1.9, .12, w, 1.15, 1.7, c, WHT, 2, 6, '#a8dcf0', seed=3, lit=.7, band=False)
        g = C(.06, .01, 3)
        for v in LIN(-1.35, 1.35, 7):
            g.add(R([(-w-.4, 1.9+v, 1.9), (-w*.45, 1.9+v, 2.9), (w*.15, 1.9+v, 2.3), (w*.65, 1.9+v, 3.2), (w+.45, 1.9+v, 2.2)], .24), roof, .10)
        g.bake(.045, GLASS())
    elif style == 'hanok':
        block(0, 2.0, .12, w, 1.1, 1.5, c, WHT, 1, 7, '#a8dcf0', seed=3, lit=.7, band=True)
        tiled = '#4a5f78' if roof == '#8fc4e0' else roof
        hall(0, 2.0, 1.55, w*.78, .82, .35, 5, (.85, .85, 1.35, w*.62, .44), 4, False, False, tile=tiled)
    elif style == 'glass':
        glasshouse(0, 1.8, .12, w, 1.5, 3.2 if not tall else 4.4, roof, WHT, 6)
        block(0, .1, .12, w*.55, .35, 1.1, c, WHT, 1, 4, seed=3, band=True)
    elif style == 'brick':
        block(0, 1.8, .12, w, 1.1, 2.2, c if c != '#e8e2dc' else '#c4583f', WHT, 2, 6, seed=3, arch=True, lit=.9); block(0, .9, .12, .85, .5, 2.9, c if c != '#e8e2dc' else '#c4583f', WHT, 2, 1, seed=5, arch=True)
        gable(0, .9, 2.95, .85, .5, .7, '#4a5a72', axis='y'); gable(0, 1.8, 2.3, w, 1.1, .8, '#4a5a72')
    else:
        q, v = SEED[0] % 6, SEED[0]//6 % 5                        # 같은 상자라도 도시마다 색과 짜임새가 다르다
        ac = ('#ff9f6b', '#6fc2c9', '#ffd06a', '#8fb8f0', '#f48fb1', '#9fd08a')[q]
        a2 = ('#ffd9a8', '#c9ecec', '#fff0c0', '#d6e4fb', '#fbd3e0', '#dcefcf')[q]
        if v == 0:                                               # 높고 낮은 두 채와 옥상 뜰
            block(-w*.42, 1.9, .12, w*.55, 1.15, 2.7, c, WHT, 2, 3, '#a8dcf0', roof=ac, seed=3, lit=.6, door=False); block(w*.45, 1.6, .12, w*.52, 1.25, 1.7, ac, WHT, 1, 3, '#dff2f8', roof='#8fc46a', seed=5, lit=.6)
            bush([(w*.25, 1.9, 1.85, .8, 1), (w*.72, 1.5, 1.85, .7, 1)], 3)
        elif v == 1:                                             # 색 기둥이 늘어선 긴 집
            block(0, 1.9, .12, w, 1.15, 1.9, c, WHT, 1, 5, '#a8dcf0', roof=a2, seed=3, lit=.7, door=False)
            blob([(B((-w+.35+(2*w-.7)*i/8, .62, 1.05), (.12, .14, 1.02), .10), (ac, a2, WHT)[i % 3], .01) for i in range(9)]+[(B((0, .75, 2.35), (w+.12, 1.35, .14), .12), ac, .02), (E((0, 1.9, 2.5), (.95, .8, .62)), '#a8dcf0', .04)], 0, 0, .12)
        elif v == 2:                                             # 층층이 물러난 테라스
            block(0, 1.9, .12, w, 1.3, 1.25, c, WHT, 1, 6, '#a8dcf0', roof='#8fc46a', seed=3, lit=.6); block(-.35, 2.2, 1.4, w*.70, .95, 1.1, ac, WHT, 1, 4, '#dff2f8', roof='#8fc46a', seed=5, lit=.6, door=False); block(.3, 2.4, 2.55, w*.42, .70, .95, c, WHT, 1, 2, '#a8dcf0', roof=ac, seed=7, lit=.6, door=False)
            bush([(-w*.8, 1.2, 1.38, .7, 1), (w*.82, 1.3, 1.38, .7, 1), (-w*.72, 2.0, 2.5, .55, 1)], 3)
        elif v == 3:                                             # 톱니 지붕
            block(0, 1.8, .12, w, 1.2, 1.7, c, WHT, 1, 5, '#a8dcf0', seed=3, lit=.7, band=False)
            for i in range(3):
                gable(-w*.66+w*.66*i, 1.8, 1.75, w*.33, 1.2, 1.0, (ac, a2, ac)[i], axis='y')
            blob([(E((0, 0, 0), (.62, .16, .62)), WHT), (E((0, -.1, 0), (.46, .14, .46)), '#a8dcf0', .02)], 0, .50, 1.35)
        else:                                                    # 둥근 방과 네모난 방
            blob([(S((0, 0, 0), [(0, 1.45), (2.3, 1.45), (2.5, 1.30), (2.6, .2)]), ac)]+[(E((1.47*math.cos(t), 1.47*math.sin(t), 1.35), (.24, .24, .55)), '#a8dcf0', .01) for t in LIN(-2.6, -.5, 5)], -w*.48, 1.8, .12)
            block(w*.36, 1.8, .12, w*.60, 1.15, 1.75, c, WHT, 1, 4, '#dff2f8', roof=a2, seed=5, lit=.7)
    if trees:
        grove([(-4.3, 3.2, .1, 1.5), (4.3, 3.2, .1, 1.5), (-4.2, .5, .1, 1.1), (4.2, .5, .1, 1.1)], FOREST.get(trees, GREEN), 3)
    signal(zf, sig, sat, ss)
    bush([(1.9, -.9, .1, .75, 1), (2.6, -1.1, .1, .65, 1)], 3) if not isinstance(sig, list) else None
    return grow(zf, 'paved' if pave else 'grass')


def market(roof='#6fb0a0', wall='#d98a5c', sig='fish', kind='arcade', sat=(0, 1.0), ss=1.05, lift=None):
    """시장. arcade 둥근 지붕, stalls 늘어선 좌판, street 가게 거리"""
    ground(pave=ALL)
    zf = lambda x, y: .15
    h = 4.4+.3*(SEED[0] % 3)
    if kind == 'arcade':
        arcade(.1, 1.9, .15, 3.7, 2.1, h, wall, roof, SEED[0] % 7+2)
        if sig:
            blob([(O((0, 0, 0), .95, .10, .08, 1), WHT)], .1, -.45, h*.90+.15)
            SIG[sig](.1, -.75, h*.90-.70, .72*ss)
        person(-1.0, .1, .15, 1.25, 1); person(1.2, -.2, .15, 1.25, 3)
    elif kind == 'stalls':
        for j, y in enumerate((3.4, 1.4)):
            for i in range(3):
                x = -3.0+3.0*i+(.3 if j else 0)
                c = ((RED, WHT), (BLU, WHT), (GRN, WHT), (YEL, WHT), (ORG, WHT))[(i+j*2+SEED[0]) % 5]
                blob([(B((0, 0, .45), (1.05, .45, .38), .10), '#c98a55')]+[(R([(-1.0+.34*k, .5, 1.75), (-1.0+.34*k, 0, 1.70), (-1.0+.34*k, -.55, 1.35)], .20), c[k % 2], .03) for k in range(7)]+[(K((q*1.0, w, 0), (q*1.0, w, 1.7), .06), BRN, .01) for q in (-1, 1) for w in (-.4, .5)]+[(E((-.75+.30*k, -.25+.2*(k % 2), .92), (.17, .16, .15)), (RED, YEL, ORG, GRN)[(k+i+j) % 4], .02) for k in range(6)], x, y, .15)
        SIG[sig](sat[0]+2.6 if sat == (0, 1.0) else sat[0], -.7 if sat == (0, 1.0) else sat[1], .15, ss*1.1) if sig else None
        person(-1.2, -.1, .15, 1.3, 0); person(.6, -.3, .15, 1.3, 1)
    else:
        for i, x in enumerate((-3.4, -1.2, 1.2, 3.4)):
            hh = 2.0+.7*((i+SEED[0]) % 3)
            block(x, 2.6, .15, .98, .95, hh, WALL[(i*3+SEED[0]) % len(WALL)], WHT, 2, 2, seed=i+2, lit=.9)
            c = (RED, GRN, BLU, ORG)[(i+SEED[0]) % 4]
            blob([(R([(-.8+.32*k, 0, 1.25), (-.8+.32*k, -.55, .95)], .19), (c, WHT)[k % 2], .02) for k in range(6)], x, 1.55, .15)
        SIG[sig](sat[0] if sat != (0, 1.0) else 0, sat[1] if sat != (0, 1.0) else -.1, .15, ss*1.25) if sig else None
        lamp([(-2.3, .3, .15), (2.3, .3, .15)], 1.9)
    return grow(zf, 'paved')


def street(kind='cafe', sig=None, sat=(0, -.4), ss=1.1, trees='green'):
    """거리. cafe 카페 거리, office 높은 건물, night 불 켠 거리, art 그림 거리"""
    ground(pave=ALL)
    zf = lambda x, y: .15
    if kind == 'office':
        for i, (x, y, w, h, k) in enumerate(((-2.9, 2.6, 1.0, 4.2, 5), (-.6, 3.2, 1.05, 6.0, 8), (1.8, 2.7, .95, 4.8, 6), (3.7, 2.2, .70, 3.2, 4))):
            block(x, y, .15, w, .85, h, ('#5fa0c8', '#e8e2dc', '#7fc0d0', '#d9cfc4', '#6f8fb8')[(i+SEED[0]) % 5], WHT, k, 3, '#cfeaf4', roof='#8a9aa8', seed=i+2, door=False, lit=.65)
        grove([(-4.2, .6, .1, 1.2), (4.2, .3, .1, 1.2), (-1.8, .9, .1, 1.0), (.8, 1.0, .1, 1.0)], FOREST.get(trees, GREEN), 3)
    else:
        cs = dict(cafe=('#f3e2c0', '#e8a090', '#9fc4a8', '#e8c08a'), night=('#5f6fa8', '#7a5f9a', '#4f7f9a', '#8a5f7a'), art=('#ffd23d', '#ff8fb0', '#6fc4d8', '#a6d07a'))[kind]
        for i, x in enumerate((-3.4, -1.15, 1.15, 3.4)):
            hh = 2.2+.65*((i*2+SEED[0]) % 3)
            block(x, 2.5, .15, 1.0, .95, hh, cs[(i+SEED[0]) % 4], WHT, 2, 2, '#ffdf94', '#8a7a80', seed=i+2, lit=1 if kind == 'night' else .8)
            c = (RED, GRN, BLU, ORG)[(i+SEED[0]) % 4]
            blob([(R([(-.8+.32*k, 0, 1.25), (-.8+.32*k, -.55, .95)], .19), (c, WHT)[k % 2], .02) for k in range(6)], x, 1.45, .15)
        parasol(-2.6, -.2, .15, 1.0, (GRN, WHT)); parasol(2.7, -.3, .15, 1.0, (ORG, WHT))
        if kind == 'night':
            lanterns([(-3.8+.95*i, .7, 3.0-.4*math.sin(pi*i/8)) for i in range(9)])
    signal(zf, sig, sat, ss)
    return grow(zf, 'paved')


def plant(kind='chip', sig=None, sat=(-2.8, -1.2), ss=1.0, c='#dfe6ec'):
    """공장. chip 반도체, steel 제철소, chem 정유, car 자동차, power 발전소"""
    ground(pave=ALL, pave_col=('#b8bcc0', '#c8ccd0', '#a8acb0', '#d8dce0'))
    zf = lambda x, y: .15
    if kind == 'chip':
        block(0, 2.4, .15, 3.6, 1.35, 1.9, c, '#8fc4e0', 2, 8, '#a8dcf0', '#c8d0d8', seed=3, door=False, lit=.6); block(-1.9, 1.2, .15, 1.2, .6, 1.2, '#8fc4e0', WHT, 1, 3, '#dff2f8', seed=5)
        for x in (1.2, 2.2, 3.1):
            SIG['silo'](x, .8, .15, .62)
    elif kind == 'steel':
        block(1.4, 2.4, .15, 2.5, 1.2, 1.9, '#8fa0b0', WHT, 1, 5, '#ffb53d', '#6f8090', seed=3, lit=1); gable(1.4, 2.4, 2.05, 2.5, 1.2, .8, '#5f7fa0')
        for x, h in ((-3.1, 4.8), (-2.0, 4.0)):
            blob([(K((0, 0, 0), (0, 0, h), .46, .30), '#c4583f')]+[(H((0, 0, h*k), .42, .07), WHT, .01) for k in (.55, .8)], x, 2.6, .15); smoke(x, 2.6, h+.3, .9)
        blob([(R([(-1.0, 0, .9), (0, -.2, .5), (1.2, -.3, .2), (2.2, -.3, .15)], [.22, .24, .26, .30]), ORG), (R([(-1.0, -.1, 1.0), (0, -.3, .6), (1.2, -.4, .32)], .10), YEL, .02)], -.6, .4, .15, m=glaze('hot', .3, .6, .1, glow=.4))
    elif kind == 'chem':
        for i, (x, y, r_, h) in enumerate(((-3.0, 2.6, .60, 3.4), (-1.7, 3.2, .48, 4.6), (-.5, 2.6, .55, 2.9))):
            blob([(K((0, 0, .2), (0, 0, h), r_), '#d8dfe6')]+[(H((0, 0, h*k), r_+.02, .06), (RED, BLU, GRN)[i], .01) for k in (.3, .6, .9)], x, y, .15)
        for x, y in ((1.5, 2.6), (3.3, 2.2)):
            blob([(E((0, 0, 1.25), (.98, .98, .98)), WHT)]+[(K((.7*math.cos(a), .7*math.sin(a), 0), (.6*math.cos(a), .6*math.sin(a), 1.0), .08), GRY, .02) for a in LIN(0, 5, 6)], x, y, .15)
        blob([(R([(-3.2, 0, 1.6), (0, -.3, 1.6), (2.8, -.2, 1.2)], .11), YEL), (R([(-3.2, 0, 1.2), (0, -.3, 1.2), (2.8, -.2, .9)], .11), BLU)], 0, 1.0, .15); smoke(-1.7, 3.2, 4.9, .8)
    elif kind == 'car':
        block(0, 2.8, .15, 3.6, 1.1, 1.7, c, WHT, 1, 8, '#a8dcf0', '#8a9aa8', seed=3, door=False, lit=.6)
        for i, col in enumerate((RED, YEL, BLU, WHT)):
            SIG['car'](-2.9+1.95*i, .7-.1*(i % 2), .15, .95, 0, c=col)
    else:
        for q in (-1.7, .2):
            blob([(S((0, 0, 0), [(0, 1.05), (1.4, .74), (2.6, .78), (3.0, .86)]), '#e8e2dc')], q, 2.7, .15); steam(q, 2.7, 3.3, .9)
        block(2.8, 2.3, .15, 1.2, .95, 1.8, '#8fb0c8', WHT, 2, 3, '#ffdf94', seed=3)
    signal(zf, sig, sat, ss)
    return grow(zf, 'paved')


def port(cranes=2, ship_=True, sig=None, sat=(2.9, -.6), ss=.8, air=False):
    """무역항 또는 공항."""
    if air:
        ground(pave=ALL, pave_col=('#b8bcc0', '#c8ccd0', '#a8acb0', '#fffaf0'))
        zf = lambda x, y: .15
        block(-.2, 3.4, .15, 3.7, .75, 1.3, '#e8e2dc', WHT, 1, 9, '#a8dcf0', '#8fc4e0', seed=3, lit=.8)
        blob([(K((0, 0, 0), (0, 0, 2.9), .38, .30), WHT), (S((0, 0, 2.8), [(0, .45), (.55, .72), (.75, .70)]), '#8fd0ea', .02), (E((0, 0, 3.62), (.55, .55, .12)), RED, .02)], 3.7, 2.6, .15)
        SIG['plane'](-.6, 1.0, .25, 1.75, 0, (BLU, RED, ORG)[SEED[0] % 3])
        signal(zf, sig, sat, ss)
        return grow(zf, 'paved')
    L = lambda x, y: -(y-1.0)
    zf = ground(water=lambda x, y: -L(x, y), pave=lambda x, y: L(x, y)+.2, tone='stone' if 'stone' in TONE else 'rock', top=.45, round_=.35, foam=.18)
    for i in range(cranes):
        _crane(-2.4+3.6*i, 2.0, .42, 5.2, (ORG, BLU, RED)[(i+SEED[0]) % 3], .95)
    boxes_(-.6, 3.8, .42, 5, 2, 3, SEED[0] % 5+1)
    if ship_:
        blob([(R([(-3.0, 0, .85), (-2.0, 0, .42), (2.0, 0, .42), (2.6, 0, .55)], [.18, .62, .66, .55]), RED if SEED[0] % 2 else NAV), (B((1.9, 0, 1.6), (.42, .48, .72), .10), WHT, .02), (K((1.9, .1, 2.2), (1.95, .1, 2.75), .15), ORG, .01)]+[(B((-1.7+.62*i, 0, 1.16+.42*j), (.29, .46, .19), .04), (RED, BLU, YEL, GRN, WHT)[(i*2+j*3) % 5], .005) for i in range(5) for j in range(2)], 0, -.9, 0, 1.15)
    signal(lambda x, y: .05, sig, sat, ss)
    crests([(-1.8, -3.0, .5), (1.8, -2.8, .5)], 3)
    return grow(lambda x, y: .05, 'water')


def park(ride='wheel', sig=None, sat=(2.7, -1.0), ss=.9, water=False, castle=False):
    """놀이공원. wheel 관람차, coaster 롤러코스터, carousel 회전목마, pool 물놀이장, zoo 동물원"""
    zf = ground(pave=ALL) if ride != 'zoo' else yard_('spring')
    if ride in ('wheel', 'coaster', 'carousel'):
        if ride != 'coaster':
            cx = -1.6 if ride == 'wheel' else 2.6
            blob([(H((0, 0, 3.4), 2.35, .10, (pi/2, 0, 0)), WHT), (H((0, .3, 3.4), 2.35, .10, (pi/2, 0, 0)), WHT), (K((-1.2, .15, 0), (0, .15, 3.4), .15), '#d9604a', .02), (K((1.2, .15, 0), (0, .15, 3.4), .15), '#d9604a', .02), (E((0, 0, 3.4), (.28, .3, .28)), YEL, .02)]+[(K((0, .1, 3.4), (2.3*math.cos(a), .1, 3.4+2.3*math.sin(a)), .045), WHT, .01) for a in LIN(0, 2*pi*11/12, 12)]+[(E((2.35*math.cos(a), .1, 3.2+2.35*math.sin(a)), (.30, .28, .32)), (RED, YEL, BLU, GRN, PNK, PUR)[i % 6], .01) for i, a in enumerate(LIN(0, 2*pi*11/12, 12))], cx, 2.6, .15, .95)
        if ride != 'wheel':
            g = C(.02, .004, 3)
            P = [(-4.2, 3.4, .6), (-3.0, 3.4, 3.8), (-1.6, 3.0, 1.0), (-.2, 3.2, 3.0), (1.2, 3.4, .9), (2.4, 3.4, 2.2), (4.2, 3.0, .6)]
            for v in (-.14, .14):
                g.add(R([(x, y+v, z+.15) for x, y, z in P], .09), RED, .01)
            for x, y, z in P:
                g.add(K((x, y, 0), (x, y, z+.1), .07), WHT, .01)
            g.bake(.032, TOY())
        blob([(S((0, 0, 0), [(0, 1.15), (.25, 1.15)]), RED), (K((0, 0, .2), (0, 0, 2.0), .22), YEL), (S((0, 0, 1.75), [(0, 1.25), (.15, 1.22), (.75, .35), (1.0, .06)]), WHT, .02)]+[(R([(1.15*math.cos(a), 1.15*math.sin(a), 1.95), (.35*math.cos(a), .35*math.sin(a), 2.55)], .12), RED, .02) for a in LIN(0, 2*pi*7/8, 8)]+[(E((.8*math.cos(a), .8*math.sin(a), .85), (.26, .20, .22)), (WHT, PNK, '#a8dcf0')[i % 3], .02) for i, a in enumerate(LIN(0, 2*pi*5/6, 6))], 2.4 if ride == 'wheel' else -2.2, .8, .15, .95)
    elif ride == 'pool':
        blob([(S((0, 0, 0), [(0, 3.3), (.14, 3.3)]), '#4fc4e0')], 0, .9, .16, 1.0, m=WET(), step=.045)
        g = C(.03, .006, 3)
        g.add(R([(-3.4, 3.8, 4.4), (-1.6, 3.6, 3.8), (-.6, 2.6, 2.8), (-2.2, 1.8, 1.8), (-2.6, .6, .6)], .34), YEL); g.add(R([(-2.8, 3.9, 4.0), (1.0, 3.8, 3.2), (2.6, 2.8, 2.0), (1.6, 1.2, .5)], .34), PNK, .02)
        for x, y, h in ((-3.4, 3.8, 4.4), (-2.6, 3.9, 4.0), (1.0, 3.8, 3.1), (2.6, 2.8, 1.9)):
            g.add(K((x, y, 0), (x, y, h), .11), WHT, .01)
        g.bake(.036, TOY())
        for x, y, c in ((.4, .3, RED), (1.6, -.3, YEL)):
            blob([(H((0, 0, .1), .42, .16), c), (E((0, 0, .42), (.24, .22, .26)), '#ffd3b0', .02)], x, y, .22)
    else:
        for i, (n, x, y, s) in enumerate(sig if isinstance(sig, list) else (('tiger', -2.2, .8, 1.1), ('bear', .4, 1.6, 1.0), ('penguin', 2.6, .9, 1.0))):
            SIG[n](x, y, zf(x, y), s)
        fence_ = [(K((-4.2+.5*i, 3.0, 0), (-4.2+.5*i, 3.0, .95), .07), WHT) for i in range(18)]+[(K((-4.3, 3.0, .75), (4.4, 3.0, .75), .06), WHT)]
        blob(fence_, 0, 0, .15, 1.0, step=.04)
        block(0, 4.0, .15, 1.6, .6, 1.4, '#7fc4a0', WHT, 1, 3, seed=3); woods(zf, [(-3.4, 4.2, 2.6), (3.5, 4.2, 2.6)], 'green')
        sig = None
    if castle:
        for x, h, c in ((-.7, 2.6, PNK), (0, 3.6, WHT), (.7, 2.6, PNK)):
            blob([(K((0, 0, 0), (0, 0, h), .42), c), (S((0, 0, h), [(0, .55), (1.1, .05)]), BLU, .01)], x+.9, 3.0, .15)
    signal(zf, sig, sat, ss)
    return grow(zf, 'paved' if ride != 'zoo' else 'grass')


def arena(kind='soccer', c='#e4dccb', seats=('#3f7fc8', '#5b9be0'), sig=None, sat=(2.9, -1.7), ss=.85, roof=WHT):
    """경기장과 공연장."""
    ground(pave=ALL)
    zf = lambda x, y: .15
    if kind == 'hall':
        blob([(S((0, 0, 0), [(0, 2.9), (1.2, 2.9), (1.4, 3.0)]), c), (S((0, 0, 1.4), [(0, 2.7), (.8, 2.3), (1.4, 1.3), (1.6, .2)]), roof if roof != WHT else ('#c4583f', '#4f94d0', '#3fae96', '#e8a23c', '#8a6fd0', '#e8809c')[SEED[0] % 6], .02)]+[(R([(2.68*math.cos(t), 2.68*math.sin(t), 1.5), (2.30*math.cos(t), 2.30*math.sin(t), 2.25), (1.30*math.cos(t), 1.30*math.sin(t), 2.86), (.2*math.cos(t), .2*math.sin(t), 3.05)], .10), '#fff3dc', .02) for t in LIN(0, 2*pi*11/12, 12)]+[(E((0, 0, 3.1), (.30, .30, .26)), YEL, .02)]+[(K((2.95*math.cos(a), 2.95*math.sin(a), 0), (2.95*math.cos(a), 2.95*math.sin(a), 1.4), .13), WHT, .01) for a in LIN(0, 2*pi*17/18, 18)], 0, 1.7, .15, 1.05, step=.04)
    elif kind == 'shell':
        blob([(R([(2.4*math.cos(a)*s, 1.0-.55*i, 2.4*math.sin(a)*s) for a in LIN(0, pi, 13)], .30), (WHT, seats[0])[i % 2], .05) for i, s in enumerate((.72, .84, .96, 1.08))]+[(B((0, .2, .14), (2.4, 1.0, .16), .08), '#c98a55')], 0, 1.9, .15, 1.0, step=.04)
        person(-.7, 1.2, .45, 1.3, 0); person(.7, 1.2, .45, 1.3, 2)
    else:
        stadium(0, 1.3, .15, 3.7, 2.9, 2.1, c, seats, None if kind == 'soccer' else '#c9703a', roof, 4, 22)
        if kind == 'baseball':
            SIG['baseball'](-2.9, -1.9, .15, .75)
            f = C(.02, .004, 2)                                  # 흙 내야와 흰 베이스
            f.add(E((0, 1.3, .36), (2.28, 1.80, .05)), '#5fae4f'); f.add(B((0, .95, .40), (.86, .86, .05), .04, (0, 0, pi/4)), '#c98a55', .01); f.add(B((0, .95, .44), (.50, .50, .04), .04, (0, 0, pi/4)), '#6fbb55', .01)
            for u, v in ((0, -.14), (1.09, .95), (0, 2.04), (-1.09, .95)):
                f.add(B((u, v, .50), (.13, .13, .04), .03, (0, 0, pi/4)), WHT, .005)
            f.bake(.028, TOY())
    signal(zf, sig, sat, ss)
    return grow(zf, 'paved')


def tower(kind='needle', c=WHT, hill=True, sig=None, sat=(-2.7, -1.1), ss=.85, trees='green', sea=False):
    """전망대. needle 첨탑, sky 유리 하늘길, wheel?, light 등대"""
    if sea:
        L = area([(-5.6, 5.6), (-5.6, -.6), (-2, -.9), (1.4, -.5), (5.6, -1.1), (5.6, 5.6)])
        zf = ground(water=lambda x, y: -L(x, y), tone='spring', hills=lambda x, y: 1.5*np.clip((y+.4)/1.6, 0, 1))
    else:
        zf = yard_('spring', hill=1.5 if hill else 0)
    x, y = .3, 2.4
    z = zf(x, y)
    if kind == 'needle':
        blob([(K((0, 0, 0), (0, 0, 3.7), .52, .36), c), (S((0, 0, 3.5), [(0, .5), (.4, 1.15), (.9, 1.15), (1.2, .6)]), '#8fc4e0', .03), (H((0, 0, 4.0), 1.17, .07), RED, .01), (K((0, 0, 4.7), (0, 0, 6.3), .13, .04), RED, .02)], x, y, z)
        block(0, 1.2, zf(0, 1.2)-.05, 1.15, .55, .95, '#f0e2cc', WHT, 1, 3, seed=3)
    elif kind == 'sky':
        g = C(.03, .006, 3)
        for q in (-1, 1):
            g.add(K((q*1.1-1.4, 2.6, z), (q*.7-1.4, 2.4, z+4.0), .17), c)
        for h in (1.0, 2.2, 3.4):
            g.add(K((-2.4, 2.5, z+h), (-.4, 2.5, z+h), .08), c, .01)
        g.bake(.032, TOY())
        beamway([(-2.6, 2.4, z+4.0), (0, 1.8, z+4.0), (2.6, .6, z+4.0), (2.2, -.6, z+4.0), (.4, .4, z+4.0), (-1.4, 1.8, z+4.0)], .40, '#a8dcf0', RED, 0, 0, False)
        blob([(K((2.3, .0, 0), (2.3, .0, z+4.0), .15), c)], 0, 0, .1)
    elif kind == 'light':
        lighthouse(x, y, z, 5.0, .85, c if c != WHT else WHT, RED, True)
        block(-1.7, 2.7, zf(-1.7, 2.7), .95, .7, 1.0, WHT, BLU, 1, 2, roof=BLU, seed=3)
    elif kind == 'spiral':
        blob([(K((0, 0, 0), (0, 0, 4.6), .26, .20), GRY)]+[(B((1.05*math.cos(a), 1.05*math.sin(a), .3+4.0*i/33), (.42, .20, .07), .05, (0, 0, a)), (c, '#8fc4e0')[i % 2], .01) for i, a in enumerate(LIN(0, 5.2*pi, 34))]+[(S((0, 0, 4.5), [(0, 1.0), (.15, 1.05), (.5, .9)]), RED, .02)], x, y, z)
    if trees:
        woods(zf, [(-3.8, 2.6, 2.8), (3.8, 2.8, 2.7), (-2.0, 4.4, 2.2)], trees)
    signal(zf if not sea else (lambda x, y: max(.05, zf(x, y))), sig, sat, ss)
    if sea:
        crests([(-1.4, -2.6, .5), (1.8, -2.2, .5)], 3)
        return grow(lambda x, y: .05, 'water')
    lush(zf, [(1.9, -.4, .9), (-1.8, -.4, .8)], SEED[0], 1)
    return grow(zf)


def station_(kind='old', c='#c4583f', band=BLU, sig=None, sat=(3.0, -1.3), ss=.8, loco=False, tram=False, trees='cherry'):
    """기차역과 철길."""
    zf = ground(tone='spring', bare=lambda x, y: np.abs(y-.1)-1.2, bare_col=('#a08a74', '#bba48a'))
    if kind == 'old':
        block(-.6, 2.9, .12, 2.1, .85, 1.35, c, WHT, 1, 5, seed=3, arch=True, lit=.9, band=False); gable(-.6, 2.9, 1.5, 2.1, .85, 1.0, '#4a5a72'); gable(-.6, 2.4, 1.45, .75, .85, 1.0, '#4a5a72', axis='y')
        SIG['clock'](2.6, 2.6, .12, .8)
    elif kind == 'modern':
        platform(2.5, (band, WHT))
    elif kind == 'rail':
        cottage_(-2.6, 3.0)
        for i, x in enumerate((1.2, 3.2)):
            cottage_(x, 3.0, i+1)
    if loco:
        SIG['loco'](.3, .1, .28, 1.45); 
    elif tram:
        blob([(B((0, 0, .95), (2.3, .62, .75), .30), band), (B((0, 0, 1.25), (2.25, .64, .28), .15), '#a8dcf0', .005), (B((0, 0, .35), (2.3, .5, .12), .05), GRY, .01)], .0, .1, .25, 1.0, 0, [(B((-1.8+.6*i, -.66, 1.25), (.05, .1, .28), .02), WHT, .006) for i in range(7)])
    else:
        train([(-4.0, .1), (3.7, .1)], WHT, band, 1.15)
    woods(zf, [(-4.0, 3.8, 2.8), (4.1, 3.6, 2.7)], trees)
    signal(zf, sig, sat, ss)
    lush(zf, [(-3.7, -1.9, .8)], SEED[0], 1)
    return grow(zf)


def cottage_(x, y, k=0, z=.12):
    c, rf = (('#f3e2c0', '#c4583f'), ('#a8d0c0', '#4a6a8a'), ('#ffd0c0', '#5a7a5a'), ('#fffaf0', '#8a5a6a'))[k % 4]
    block(x, y, z, .95, .75, 1.15, c, WHT, 1, 2, seed=k+2, band=False, lit=.9)
    gable(x, y, z+1.15, .95, .75, .75, rf)


def church(style='brick', trees='green', sig=None, sat=(2.8, -1.1), ss=.85, c=None):
    """성당과 교회. brick 붉은 벽돌, white 하얀 성당, hanok 한옥 성당"""
    zf = yard_('spring', hill=.4)
    if style == 'hanok':
        hall(0, 2.2, zf(0, 2.2)-.05, 2.1, 1.5, 1.6, 5, (.66, .66, 1.3, 1.5, .42), 4, False)
        block(0, .7, zf(0, .7)-.05, .75, .55, 2.9, '#c4583f', WHT, 2, 1, seed=5, arch=True)
        gable(0, .7, 2.95, .75, .55, .8, '#4a5f78', axis='y')
    else:
        w = c or ('#c4583f' if style == 'brick' else '#fffaf0')
        block(0, 2.4, .2, 1.45, 1.7, 2.5, w, WHT, 1, 3, '#ffdf94', seed=3, arch=True, lit=1, band=False)
        gable(0, 2.4, 2.75, 1.45, 1.7, 1.5, '#4a5a72', axis='y')
        block(0, .55, .2, .72, .62, 4.2, w, WHT, 3, 1, '#ffdf94', seed=5, arch=True, lit=1)
    blob([(S((0, 0, 0), [(0, .82), (.4, .60), (1.5, .08)], 4, .2), '#4a5a72'), (K((0, 0, 1.4), (0, 0, 2.3), .09), YEL, .01), (K((-.3, 0, 1.95), (.3, 0, 1.95), .09), YEL, .01)], 0, .55 if style != 'hanok' else .7, 4.4 if style != 'hanok' else 3.5, .85)
    woods(zf, [(-3.3, 2.3, 3.0), (3.4, 2.5, 2.9)], trees)
    signal(zf, sig, sat, ss)
    lush(zf, [(-1.9, -.4, .9), (1.9, -.5, .8)], SEED[0], 1)
    return grow(zf)


def oreum(kind='crater', sig=None, sat=(-2.6, -1.3), ss=.85, sea=False):
    """제주의 오름과 분화구."""
    L = area([(-5.6, 5.6), (-5.6, -.8), (-2, -1.0), (1.4, -.7), (5.6, -1.2), (5.6, 5.6)])
    zf = ground(water=(lambda x, y: -L(x, y)) if sea else None, tone='spring', way=None if sea else trail([(.2, -5.2), (.6, -2.8), (1.4, -.4)], .55))
    g = C(.25, .05, 3)
    if kind == 'crater':
        g.add(S((0, 2.3, 0), [(0, 3.7), (1.4, 3.0), (2.7, 2.2), (3.1, 1.8)]), '#7db556'); g.cut(E((0, 2.0, 3.5), (1.75, 1.45, 1.25)), '#a6cf6a', .15)
        for a in LIN(.1, pi-.1, 11):
            g.add(E((2.0*math.cos(a), 2.3+1.7*math.sin(a), 2.95), (.34, .34, .55)), ('#8a8078', '#a0958a')[int(a*10) % 2], .10)
    elif kind == 'dome':
        g.add(S((0, 2.6, 0), [(0, 2.7), (2.2, 2.4), (4.0, 1.5), (4.6, .3)]), '#9a8f84')
        for i in range(12):
            a = i*2.4
            g.dab(E((1.9*math.cos(a), 2.0-.8*abs(math.sin(a)), .6+.32*i), (.8, .9, .35)), ('#6fae52', '#b3a89c', '#847a70')[i % 3], .15)
    else:
        for x, r_, h in ((0, 3.0, 3.2), (-3.0, 1.8, 1.7), (3.1, 1.9, 1.9)):
            g.add(E((x, 2.6, 0), (r_, 1.9, h)), ('#7db556', '#8fc25e', '#6fae52')[int(abs(x)) % 3])
    g.bake(.055, glaze('turf', .62, .12, .18, felt=.5, bump=.45, bscale=15))
    signal(zf if not sea else (lambda x, y: max(.05, zf(x, y))), sig, sat, ss)
    if sea:
        crests([(-1.6, -2.6, .5), (1.8, -2.4, .5)], 3)
        return grow(lambda x, y: .05, 'water')
    pebbles([(-3.8+.42*i, -.9+.10*math.sin(i), .2, .30, ('#5f5b64', '#77727c')[i % 2]) for i in range(7)], 3)
    return grow(zf)


def snowhill(sig=None, sat=(-2.6, -1.2), ss=.9, turbine=False):
    """눈 덮인 스키장."""
    zf = ground(tone='snow' if 'snow' in TONE else 'stone' if 'stone' in TONE else 'spring', hills=lambda x, y: 2.9*np.clip((y+.8)/5.2, 0, 1))
    pines([(x, y, zf(x, y)-.05, h) for x, y, h in ((-3.9, 2.0, 2.0), (-3.4, 3.6, 2.2), (3.8, 2.4, 2.1), (3.2, 4.0, 2.2), (-4.1, .2, 1.7))], 3)
    g = C(.02, .004, 3)
    for x, y in ((2.2, -.4), (1.6, 2.0), (1.0, 4.4)):
        g.add(K((x, y, zf(x, y)), (x, y, zf(x, y)+2.3), .10), GRY); g.add(K((x-.45, y, zf(x, y)+2.3), (x+.45, y, zf(x, y)+2.3), .08), GRY, .01)
    g.bake(.032, TOY())
    for x, y, k in ((-1.4, 1.0, 0), (-.2, -.6, 1), (-.6, 2.8, 2)):
        person(x, y, zf(x, y)+.05, 1.35, k)
        blob([(R([(q*.15, .5, .08), (q*.15, -.4, .06), (q*.15, -.65, .16)], .06), (RED, BLU, YEL)[k]) for q in (-1, 1)], x, y, zf(x, y))
    signal(zf, sig, sat, ss)
    with at(2):
        SIG['snowman'](2.8, -3.0, zf(2.8, -3.0), .95)
    return grow(zf)


def windhill(n=3, sig=None, sat=(-2.6, -1.0), ss=.9, sheep=True, mill=False, sea=False, trees='green'):
    """바람개비 언덕과 목장."""
    zf = ground(tone='spring', way=trail([(.2, -5.2), (.6, -2.6), (-.4, .4)], .5), hills=lambda x, y: 1.9*np.clip((y+.5)/4.4, 0, 1)+.25*np.sin(x*.9))
    for i, (x, y, h) in enumerate(((.2, 3.6, 4.6), (-2.9, 2.8, 3.8), (3.0, 2.6, 4.0))[:n]):
        a0 = .4*i
        blob([(K((0, 0, 0), (0, 0, h), .19, .11), WHT), (E((0, -.12, h), (.17, .24, .17)), WHT, .02)]+[(R([(0, -.28, h), (.75*math.cos(a), -.30, h+.75*math.sin(a)), (1.5*math.cos(a), -.30, h+1.5*math.sin(a))], [.12, .13, .05]), WHT, .02) for a in (a0+pi/2, a0+pi/2+2*pi/3, a0+pi/2+4*pi/3)], x, y, zf(x, y)-.05)
    if sheep:
        for x, y, q in ((-1.6, .5, 0), (1.9, .6, 3.0), (3.4, -.4, .2)):
            SIG['sheep'](x, y, zf(x, y), .95, q)
    grove(on(zf, [(-4.3, 1.0, 1.2), (4.4, 4.2, 1.4)]), FOREST.get(trees, GREEN), 3)
    signal(zf, sig, sat, ss)
    return grow(zf)


def campus(style='hall', sig='book', sat=(-2.7, -1.2), ss=.95, trees='ginkgo', c='#d98a5c'):
    """학교, 도서관, 연구소, 관공서."""
    zf = yard_('spring')
    if style == 'hall':
        block(0, 2.5, .12, 3.5, 1.0, 2.0, c, WHT, 2, 8, seed=3, door=False, lit=.8); block(0, 1.9, .12, .95, 1.0, 3.1, c, WHT, 3, 1, seed=5, lit=.9)
        blob([(O((0, 0, 0), .36, .06, .04, 1), WHT)], 0, .85, 2.85)
    elif style == 'round':
        blob([(S((0, 0, 0), [(0, 2.8), (1.9, 2.8), (2.0, 2.95), (2.15, 2.9)]), WHT)]+[(B((2.78*math.cos(a), 2.78*math.sin(a), 1.0), (.08, .30, .72), .06, (0, 0, a)), '#8fd0ea', .01) for a in LIN(0, 2*pi*17/18, 18)]+[(E((0, 0, 2.1), (1.6, 1.6, .9)), '#8fc4e0', .03)], 0, 2.0, .12, 1.02, step=.04)
    else:
        block(-1.9, 2.4, .12, 1.4, 1.1, 3.9, '#7fb4d0', WHT, 5, 4, '#cfeaf4', '#8a9aa8', seed=3, door=False, lit=.6); block(1.6, 2.2, .12, 1.9, 1.1, 2.4, '#e8e2dc', WHT, 3, 5, '#a8dcf0', '#8a9aa8', seed=5, lit=.6)
    taegeuk(2.9, -.1, .15, 2.5, 1.0) if style == 'hall' else None
    woods(zf, [(-4.1, 3.6, 3.0), (4.1, 3.7, 3.0)], trees)
    signal(zf, sig, sat, ss)
    lush(zf, [(1.8, -.4, .8), (-1.6, -.4, .7)], SEED[0], 1)
    return grow(zf)


def memorial(kind='tower', sig=None, sat=(2.7, -1.0), ss=.9, trees='pine', c='#e8e2dc', hall_=True):
    """기념관과 기념탑. 하늘로 뻗은 탑과 큰 태극기, 둥근 마당이 주인공이다."""
    zf = yard_('spring', tw=.95)
    blob([(S((0, 0, 0), [(0, 3.4), (.16, 3.4), (.24, 3.2)]), '#e4d8c6'), (S((0, 0, .22), [(0, 2.5), (.16, 2.5), (.24, 2.3)]), '#f4ead8', .02)], 0, 1.3, .08)
    tall = 1.35 if SEED[0] % 2 else 1.18
    blob([(R([(q*.95, 0, .35), (q*.52, 0, 2.6), (q*.14, 0, 5.2)], [.36, .28, .14]), c, .04) for q in (-1, 1)]+[(R([(0, q*.7, .35), (0, q*.40, 2.4), (0, q*.12, 4.7)], [.30, .24, .13]), '#f7f1e6', .04) for q in (-1, 1)]+[(E((0, 0, 1.05), (.50, .50, .50)), YEL, .03), (O((0, 0, 3.0), .52, .10, 0, 1), '#e8b84a', .01)], 0, 1.3, .42, tall)
    for i in range(7):                                           # 둘러선 돌기둥
        a_ = pi*(.08+.84*i/6)
        blob([(B((0, 0, .62), (.20, .20, .62), .08), '#d9cbb8'), (E((0, 0, 1.36), (.24, .24, .20)), '#ffdf94', .02)], 2.95*math.cos(a_), 1.3+2.0*math.sin(a_), .3)
    taegeuk(-2.9, -.7, .15, 3.1, 1.35)
    woods(zf, [(-4.2, 3.8, 2.8), (4.2, 3.9, 2.8)], trees)
    big, k = hero(sig, 1.5)
    signal(zf, big, sat, ss*k if isinstance(big, str) else 1)
    lush(zf, [(3.6, -1.3, .7)], SEED[0], 1)
    return grow(zf)


def kiln(sig='vase', sat=(2.4, -.8), ss=1.05, trees='pine', ex=True):
    """도자기 마을의 오름 가마."""
    zf = ground(tone='spring', way=trail([(.2, -5.2), (.4, -2.6), (-.8, -.6)], .6), hills=lambda x, y: 1.3*np.clip((y+.2)/4, 0, 1))
    g = C(.10, .03, 3)
    for i in range(5):
        x, y = -2.4+1.15*i, .5+.72*i
        g.add(E((x, y, zf(x, y)+.25), (.85, .80, .95)), ('#c98a5a', '#b8764a')[i % 2])
        g.dab(E((x-.1, y-.75, zf(x, y)+.45), (.26, .2, .30)), '#5a3324', .03)
    g.dab(E((-2.6, -.25, zf(-2.6, -.2)+.40), (.34, .3, .36)), ORG, .03)
    g.bake(.042, glaze('brick', .7, .1, .1, bump=.3, bscale=11))
    smoke(2.4, 3.5, zf(2.4, 3.4)+1.6, .9)
    choga(-3.2, 3.3, zf(-3.2, 3.3), 1.1, .8, .9, 1.05, 0, 3)
    urns([(3.3, .6, zf(3.3, .6), .8), (4.0, 1.0, zf(4.0, 1.0), .65)], 3) if ex else None
    woods(zf, [(4.0, 3.8, 2.8), (-1.2, 4.4, 2.4)], trees)
    signal(zf, sig, sat, ss)
    return grow(zf)


def spring_(kind='spa', sig=None, sat=(2.7, -.8), ss=.8, trees='pine'):
    """온천."""
    zf = yard_('spring')
    hall(0, 3.1, .12, 2.5, .95, 1.4, 5, (.70, .70, 1.3, 1.8, .44), 4, True)
    SIG['spa'](-.1, .4, .12, 1.75)
    doll(-.6, .5, .25, .9, '#ffd3b0', '#fffaf0', '#fffaf0'); doll(.5, .3, .25, .9, '#ffd3b0', '#ffb0c8', '#fffaf0')
    woods(zf, [(-3.9, 2.8, 3.0), (3.9, 3.0, 3.0)], trees)
    signal(zf, sig, sat, ss)
    return grow(zf)


def shipyard(sig=None, sat=(-2.9, -.4), ss=.8):
    """조선소."""
    L = lambda x, y: -(y-.6)
    zf = ground(water=lambda x, y: -L(x, y), pave=lambda x, y: L(x, y)+.2, tone='stone' if 'stone' in TONE else 'rock', top=.45, round_=.35, foam=.18)
    blob([(B((-2.9, 0, 2.6), (.26, .3, 2.6), .08), RED), (B((2.9, 0, 2.6), (.26, .3, 2.6), .08), RED), (B((0, 0, 5.2), (3.3, .38, .30), .10), RED, .02), (B((.8, -.1, 4.7), (.35, .3, .22), .06), YEL, .01), (K((.8, -.1, 4.5), (.8, -.1, 3.2), .04), GRY, .01)], 0, 2.6, .42)
    blob([(R([(-2.2, 0, 1.0), (-1.4, 0, .6), (1.4, 0, .6), (1.9, 0, .8)], [.20, .74, .78, .66]), NAV), (B((1.3, 0, 1.9), (.40, .55, .70), .10), WHT, .02), (B((-.3, 0, 1.38), (1.3, .52, .12), .06), '#c4583f', .02)], 0, 1.9, .3, 1.15)
    signal(lambda x, y: .05, sig, sat, ss)
    crests([(-1.8, -1.6, .5), (1.6, -1.2, .5)], 3)
    return grow(lambda x, y: .05, 'water')


def track(kind='rail', trees='cherry', sig=None, sat=(-2.6, -1.4), ss=.8):
    """레일바이크, 모노레일, 집라인."""
    zf = ground(tone='spring', hills=lambda x, y: 1.0*np.clip((y+.2)/3, 0, 1))
    P = [(-4.6, .2), (-2.2, 1.0), (.4, .6), (2.6, 1.4), (4.8, .8)]
    Q = rounded_line(P, 8, False)
    g = C(.02, .01, 3)
    for i in range(0, len(Q)-1, 2):
        (x0, y0), (x1, y1) = Q[i], Q[i+1]
        g.add(B((x0, y0, zf(x0, y0)+.12), (.13, .62, .08), .05, (0, 0, math.atan2(y1-y0, x1-x0))), '#8d5f3c')
    for v in (-.34, .34):
        g.add(R([(x, y+v, zf(x, y)+.28) for x, y in Q[::3]], .07), '#8a96a0', .01)
    g.bake(.034, WOOD())
    for x, y, c, k in ((-1.6, .95, RED, 0), (1.4, .95, YEL, 1)):
        blob([(B((0, 0, .45), (.55, .42, .16), .10), c), (B((.25, 0, .85), (.12, .40, .30), .08), c, .02)]+[(E((u, -.42, .18), (.20, .10, .20)), DRK, .01) for u in (-.4, .4)], x, y, zf(x, y)+.25, 1.15)
        person(x-.1, y-.05, zf(x, y)+.72, 1.1, k)
    woods(zf, [(-3.6, 3.2, 3.0), (-1.2, 3.8, 2.7), (1.5, 3.7, 2.8), (3.8, 3.4, 3.0)], trees)
    signal(zf, sig, sat, ss)
    return grow(zf)


def plaza_(sig=None, sat=(0, 1.4), ss=2.0, trees='green', pave=True, back=None, ring=True):
    """상징물이 주인공인 공원이나 광장. back: 'office' 'hall' 'mountain'"""
    zf = ground(pave=ALL) if pave else yard_('spring')
    if back == 'office':
        for i, (x, h, k) in enumerate(((-3.2, 3.6, 4), (3.2, 4.2, 5))):
            block(x, 3.8, .12, 1.0, .7, h, ('#7fb4d0', '#e8e2dc')[i], WHT, k, 3, '#cfeaf4', seed=i+2, door=False, lit=.6)
    elif back == 'hall':
        hall(0, 4.0, .12, 2.6, .75, 1.3, 5, (.66, .66, 1.2, 1.9, .42), 4, True)
    elif back == 'mountain':
        crag(0, 4.0, .1, 4.2, .8, 3.0, 20, SEED[0] % 5+1, moss='#7db556')
    if ring:
        blob([(S((0, 0, 0), [(0, 2.2), (.18, 2.2), (.24, 2.05)]), '#d9ccb8')], sat[0], sat[1], .1, 1.0, step=.045)
    signal((lambda x, y: .32) if ring else zf, sig, sat, ss)
    grove([(-4.1, 2.0, .1, 1.5), (4.1, 2.0, .1, 1.5), (-3.8, .0, .1, 1.2), (3.8, .0, .1, 1.2)], FOREST.get(trees, GREEN) if trees != 'maple' else (FOREST['maple'], GOLD), 3)
    return grow(zf, 'paved' if pave else 'grass')
