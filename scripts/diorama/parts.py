"""명소를 짓는 부품 상자. 모두 찰흙처럼 이어 붙인 둥근 모양이다."""
import contextlib
from toys import *
import clay
from land.home import (yard, slabs, belly, paving)
from craft import (tiled_roof, hall, pavilion, choga, pagoda, lantern, oldpine, pine, pines, conifer, tree, roundtree, grove, cherry, willow, bamboo, bigtree, ginkgo, bush, stonebridge, magpie)
from net import Net, fuzz
from figures import (char, hanbok, person, doll, buddha, smiling, arhat, reliefbuddha, bend)
from goods import (rocks, bigrock, crag, peak, doltap, rampart, fence, block, gable, chapel, lighthouse, parasol, stall, cart, lamp, flags, bench, boat, yacht, ship, skiff, boatman, canoe, ferry, gondola, gondolas,
                   warship, bike, wheel, moon, stars, firework, rainbow, clouds, puffs_, steam, lanterns, butterflies, confetti, bunting, sunup, picnic, hull, window, tame, tent, swimring, facing, mappin, emblem, crowsun)
from scenery import (reeds, flowers, puffs, daisies, azalea, silvergrass, lotus, pads, narc, bloom, palm, smoke, fall, buoys, beamway, bridgeway, footbridge, arch_bridge, sway, fountain, dam, glasshouse, arcade, stadium,
                     slabroof, lodge, hut, awning, porch, redgate, jangseung, turtleship, admiral, train, platform, luggage, loco, boxes_, portcrane, column_rocks, wallway, cliff, strata, cavern, plinth, openbook, tray, podium, jar, urns, saltjar,
                     feast, cauldron, bowlful, hotpot, coil, potatoes, dome, carousel, kiln, bulb, banner, taegeuk, cloudy, sunball, fire, tiger, pylon, maskman, phoenix, pegasus, snake, dragon, feather)
from zoo import s_car as car, truck
from fauna import (animal, deer, hanu, pony, rooster, dove, swallow, octopus, squirrel, eagle, fish)

TOY = lambda: glaze('toy', .34, .5, .18, bump=.07)
STONE = lambda: glaze('stone', .42, .4, .12, bump=.22, bscale=7)
WOOD = lambda: glaze('wood', .5, .25, .1, bump=.25, bscale=9)
LEAF = lambda: glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13)
WET = lambda: glaze('pool', .06, 1.0, .1, bump=.04, bscale=4, dirt=.2)
GLASS = lambda: glaze('glass', .10, 1.0, .1, bump=.02, dirt=.25)
LIN = np.linspace


@contextlib.contextmanager
def at(k):
    """k단계부터 보이는 소품."""
    old, clay.STAGE[0] = clay.STAGE[0], k
    try:
        yield
    finally:
        clay.STAGE[0] = old


def wrap(fn, x, y, z=0, rz=0.0, s=1.0):
    """원점에 빚은 것을 통째로 옮긴다."""
    n = {o.name for o in bpy.data.objects}
    r = fn()
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name not in n:
            o.matrix_world = M @ o.matrix_world
    return r


# ------------------------------------------------------------------ 땅과 물
def oval(x, y, rx, ry):
    return lambda a, b: (np.hypot((a-x)/rx, (b-y)/ry)-1)*min(rx, ry)


def trail(pts, w):
    P = rounded_line(pts, 8, False)
    return lambda a, b: near(a, b, P)[0]-w


def area(pts):
    P = rounded_line(pts, 7)
    return lambda a, b: poly(a, b, P)


def join(*f):
    return lambda a, b: np.minimum.reduce([q(a, b) for q in f])


def minus(f, g):
    return lambda a, b: np.maximum(f(a, b), -g(a, b))


ALL = lambda a, b: np.full(np.shape(a), -9.0)
TONE = dict(                                                    # 실제 들판과 흙의 빛
    spring=('#6b9446', '#547f39', '#8cab55'), deep=('#4d763a', '#3d6330', '#6b9048'), autumn=('#9a9048', '#7f7c3c', '#b8a659'),
    sand=('#d8bf8e', '#c7aa78', '#e6d3a8'), rock=('#a39686', '#8a7d70', '#b9ac9b'), mud=('#8f7259', '#785f4a', '#a98a6e'), stone=('#b7ab97', '#a2967f', '#c9beaa'), snow=('#e6ecf2', '#cfdbe6', '#f6f9fc'))
SEA = dict(                                                     # 깊은 물, 중간, 얕은 물가
    sea=('#0f4258', '#23708a', '#7dbdb4'), river=('#22555c', '#3f7f7c', '#8db99c'), pond=('#2b4f42', '#476f57', '#86a274'),
    dusk=('#33406e', '#676ba4', '#c0a2b8'), gold=('#285670', '#6a8f94', '#e0c188'), mud=('#735b48', '#94785e', '#bfa283'))


def ground(water=None, way=None, bare=None, sand=None, pave=None, tone='spring', top=.18, sea='sea', foam=.40, waves=1.0,
           way_col=('#d3b184', '#f0d7a8'), bare_col=('#d3b184', '#ecd2a0'), pave_col=None, brick=(1.05, .66), round_=.55, hills=None, sun=None, rolls=0.0):
    """칸 전체의 땅. 모두 '거리' 함수이고 음수가 안쪽이다. 높이를 돌려주는 함수를 준다."""
    a, b, c = (lin(q) for q in TONE[tone])
    pc = [lin(q) for q in (pave_col or ('#c9b193', '#dcc7a8', '#b99e84', '#e6d5ba'))]
    pc = (pc*4)[:max(4, len(pc))]

    def z(x, y):
        e = np.clip((-inside(x, y, .30))/.55, 0, 1)
        v = 1+(.035*waves2(x, y, 1.1, 2)+.012*np.maximum(0, waves2(x, y, 9, 1)*waves2(y, x, 8, 4)))/max(top, .1)
        h = top*v
        if hills:
            h = h+hills(x, y)
        if water:
            t = np.clip(water(x, y)/round_, 0, 1)
            h = h*(1-(1-t)**2.6)**(1/2.2)-.22*(water(x, y) < 0)
        if pave:
            t, q = paving(x, y, *brick)
            h = np.where(pave(x, y) < 0, h*.75+.055*t+.012*q, h)
        if way:
            h = h-.045*np.exp(-np.clip((way(x, y)+.30)/.30, 0, 9)**4)
        return h*(1-(1-e)**2.4)

    def col(x, y, _):
        k = blend(np.broadcast_to(a, (*x.shape, 3)), b, .5+.6*waves2(x, y, 1.1, 1))
        k = blend(k, c, .9*waves2(x, y, 1.9, 5)-.15)
        if rolls:
            u = np.tanh((hills(x, y+.15)-hills(x, y-.15))/.3*1.5)*rolls
            k = blend(blend(k, c*1.12, u), a*.55, -u)
        n = .035*waves2(x, y, 3, 2)
        if water and tone not in ('sand', 'rock', 'mud', 'stone', 'snow'):
            k = blend(k, lin('#e3c48c'), (.24+n*2-water(x, y))/.06)
        if sand:
            q = sand(x, y)+n*2
            s = blend(np.broadcast_to(lin('#efd59c'), (*x.shape, 3)), lin('#f8e6b8'), .5+.7*waves2(x, y, 1.4, 3))
            k = np.where((q < 0)[..., None], s, blend(k, lin('#e2c084'), (.05-q)/.03))
        if bare:
            q = bare(x, y)+n
            k = blend(k, lin(bare_col[0]), (.06-q)/.03)
            k = blend(k, lin(bare_col[1]), -q/.03)
        if pave:
            t, v = paving(x, y, *brick)
            s = blend(np.broadcast_to(pc[0], (*x.shape, 3)), pc[1], v)
            s = blend(s, pc[2], np.where(v < .16, .9, 0))
            s = blend(np.broadcast_to(pc[0]*.62, (*x.shape, 3)), s, t*1.7)
            k = np.where((pave(x, y) < 0)[..., None], s, blend(k, pc[3], (.13-pave(x, y))/.02))
        if way:
            q = way(x, y)+n
            k = blend(k, lin(way_col[0]), (.07-q)/.03)
            k = blend(k, lin(way_col[1]), -q/.04)
        return k
    m = glaze('plaza', .34, .5, .14, bump=.08, bscale=9) if pave and pave is ALL else glaze('grass', .62, .12, .18, felt=.5, bump=.55, bscale=17) if tone not in ('sand', 'mud', 'snow') else glaze('sand', .7, .08, .1, bump=.35, bscale=20)
    field(z, col, m, .045, .20, (lambda x, y: water(x, y) > -.12) if water else None)
    if water:
        pool(water, sea, foam, waves, sun=sun)

    def zf(x, y):
        x, y = np.array([[x]], np.float32), np.array([[y]], np.float32)
        return float(z(x, y)[0, 0])
    return zf


def pool(d, tone='sea', foam=.40, waves=1.0, level=0.0, sun=None):
    """땅에 안긴 물. foam은 물가 거품의 폭. sun=(x, y)이면 그 자리의 해가 물결에 붉게 비친다."""
    deep, mid, shoal = (lin(q) for q in SEA[tone])

    def lace(x, y):
        """물거품: 물가에 닿아 부서지는 흰 띠와, 그 바깥에서 밀려오는 가는 띠."""
        q = -d(x, y)
        n, m = fuzz(x, y, 2.6, 3), fuzz(x, y, 7.5, 8)
        a = np.clip(1.25-q/max(foam*.62, .03)-1.1*np.abs(m-.5)-.5*(n-.5), 0, 1)
        if waves > .5:
            for k, (o, w) in enumerate(((foam*1.35, .050), (foam*2.5, .036))):
                e = np.abs(q-o-.16*(fuzz(x, y, 1.1, 5+k)-.5)-.05*np.sin(1.9*x+y+k))
                a = np.maximum(a, np.clip(1-e/w, 0, 1)*np.clip((m+n-.86)*3.4, 0, 1)*(.95-.25*k))
        return a

    def z(x, y):
        rim_ = np.clip((-inside(x, y, .30)-.05)/.45, 0, 1)
        r = .040*waves*np.sin(3.6*(-d(x, y))-1.2*waves2(x, y, .8, 3))+.026*waves*waves2(x, y, 1.8, 7)
        return level+r*rim_-.03+(.040*lace(x, y)*np.clip(rim_*3, .25, 1) if foam else 0)

    def col(x, y, h):
        q = -d(x, y)
        n = fuzz(x, y, .9, 11)-.5
        c = blend(np.broadcast_to(mid, (*x.shape, 3)), deep, (q-.55)/1.7+.55*n)
        c = blend(c, shoal, 1.0-q/.55+.5*n)
        if sun:
            t = np.clip((sun[1]-y)/7.5, 0, 1)
            w = (np.abs(x-sun[0])-.25*waves2(x, y, 1.3, 6))/(1.35+1.5*(1-t))
            glow = np.clip(1.25-w-.62*t+.34*np.sin(7.5*y+1.4*waves2(x, y, 1.1, 2)), 0, 1)
            a, b = sun[2:] if len(sun) > 2 else ('#c8662e', '#f0b058')
            c = blend(c, lin(a), glow*1.15)
            c = blend(c, lin(b), np.clip(glow*2.2-1.35-.5*w, 0, 1))
        return blend(c, lin('#e9efee'), lace(x, y)*1.5) if foam else c
    field(z, col, glaze('sea', .10, 1.0, .10, bump=.05, bscale=3, dirt=.25), .030, .20, lambda x, y: d(x, y) < .42)


def crests(pts, seed=1):
    """멀리서 이는 흰 물마루. 잘게 부서진 거품이 활처럼 이어진다."""
    n = Net(seed)
    r = n.r
    P = []
    for x, y, w in pts:
        m = int(150*w)
        t = r.uniform(0, 1, m)
        a = np.sin(pi*t)
        P.append(np.stack([x+w*(t*2-1), y+.20*a-.08+r.normal(size=m)*.030*a+r.uniform(-.05, .0, m)*a, np.full(m, .022)], 1))
    P = np.concatenate(P)
    n.leaves(P, np.float32([[0, -.2, 1]]).repeat(len(P), 0), .030, '#e6eeee', 'snow', None, .9, wide=.6)
    n.bake()


# ------------------------------------------------------------------ 나무와 풀
RED, GOLD, ORANGE, GREEN, LIME, PINK, DARK = (('#e0483a', '#f0644a', '#c93a36'), ('#f2b52c', '#ffcb45', '#e39c22'), ('#ee8433', '#f9a24a', '#dc6c2b'),
                                       ('#57a850', '#6cbc5f', '#468f46'), ('#8fc24f', '#a7d463', '#78ab42'), ('#ff9fbe', '#ffbdd2', '#ff87ad'), ('#3f8550', '#4d975c', '#347246'))


# ------------------------------------------------------------------ 바위와 산
# ------------------------------------------------------------------ 한옥, 절, 성
def mireuk(x, y, z, H=5.0, c='#d3c4ad', hat=1, seed=3, bells=False):
    """키 큰 돌미륵. hat은 갓의 층수."""
    k = H/5.0
    g = C(.10, .018, seed)
    l = lin(c)
    dk, lt = tuple(l*.60), tuple(np.minimum(1, l*1.12))
    g.add(C.spun((0, 0, 0), [(0, .95*k), (.24*k, .92*k), (.34*k, .80*k)]), dk)
    g.add(C.spun((0, 0, .25*k), [(0, .72*k), (.5*k, .70*k), (1.6*k, .64*k), (2.5*k, .66*k), (2.9*k, .40*k)]), c)
    for q in (-1, 1):
        g.add(C.rope([(q*.60*k, 0, 2.85*k), (q*.76*k, -.10*k, 2.2*k), (q*.50*k, -.55*k, 1.85*k), (q*.10*k, -.68*k, 2.0*k)], [.22*k, .20*k, .17*k, .14*k]), c)
        g.dab(C.rope([(q*.34*k, -.62*k, .5*k), (q*.38*k, -.62*k, 1.5*k)], .045*k), dk, .03)
    for j in range(3):
        g.dab(C.rope([(-.40*k, -.60*k, (1.45-.36*j)*k), (0, -.72*k, (1.25-.36*j)*k), (.40*k, -.60*k, (1.45-.36*j)*k)], .045*k), dk, .03)
    hz = 3.62*k
    g.add(C.cap((0, 0, 3.0*k), (0, 0, 3.3*k), .34*k), c)
    g.add(C.ell((0, -.02, hz), (.60*k, .54*k, .66*k)), lt, .05)
    for q in (-1, 1):
        g.add(C.ell((q*.60*k, .04, hz-.08*k), (.10*k, .13*k, .34*k)), lt, .03)
        g.dab(C.rope([(q*.33*k, -.50*k, hz+.02*k), (q*.20*k, -.55*k, hz-.03*k), (q*.09*k, -.55*k, hz+.02*k)], .034*k), dk, .010)
        g.dab(C.ell((q*.34*k, -.46*k, hz-.16*k), (.11*k, .12*k, .065*k)), tuple(np.clip(l*.6+lin('#ff9f8a')*.4, 0, 1)), .03)
    g.dab(C.rope([(-.12*k, -.55*k, hz-.27*k), (0, -.56*k, hz-.315*k), (.12*k, -.55*k, hz-.27*k)], .032*k), dk, .010)
    g.add(C.ell((0, -.54*k, hz-.12*k), (.07*k, .07*k, .10*k)), lt, .03)
    zt = hz+.55*k
    for t in range(hat):
        q = 1-.28*t
        g.add(C.cap((0, 0, zt-.1*k), (0, 0, zt+.34*k), .40*k*q), dk, .05)
        zt += .34*k
        g.add(C.brick((0, 0, zt), (1.02*k*q, .86*k*q, .13*k), .11*k), c, .03)
        if bells:
            for a in (-1, 1):
                for b in (-1, 1):
                    g.add(C.ell((a*.94*k*q, b*.78*k*q, zt-.28*k), (.09*k, .09*k, .12*k)), '#e8b845', .01)
        zt += .16*k
    put(nod(g.bake(.036, glaze('statue2', .5, .3, .12, bump=.25, bscale=7)), hz-.45*k, .30, .25), x, y, z)


# ------------------------------------------------------------------ 물가의 것들
def rounded3(T, n=5):
    """점들을 부드럽게 잇는 곡선."""
    P = [np.array(p, float) for p in T]
    out = []
    for i in range(len(P)-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
        for t in LIN(0, 1, n, endpoint=False):
            out.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    return out+[tuple(P[-1])]


def ivy(x0, x1, y, z0, z1, holes=(), n=150, seed=4, r=(.17, .27), cols=GREEN):
    """벽을 뒤덮은 담쟁이. holes=(가운데 x, 반폭, 아래, 위)인 창과 문은 비워 둔다."""
    rr = random.Random(seed)
    f = C(.05, .014, 5)
    for i in range(n):
        x, zz, k = x0+(x1-x0)*rr.random(), z0+(z1-z0)*rr.random(), rr.uniform(*r)
        if any(abs(x-a) < b+k*.55 and c-k*.5 < zz < e+k*.5 for a, b, c, e in holes):
            continue
        f.add(C.ell((x, y+rr.uniform(-.05, .02), zz), (k, .14, k*.92)), cols[rr.randrange(len(cols))])
    return f.bake(.040, LEAF())


def flock(pts, s=1.0):
    """날아가는 갈매기. 날개를 펴고 몸을 조금씩 다르게 기울인다. (x, y, z)"""
    for i, (x, y, z) in enumerate(pts):
        gull(x, y, z, s*.92, (.5, -.4, .9, -.8, .2)[i % 5], True)


def crane_bird(x, y, z, s=1.0, rz=0.0, fly=False, red=True, hood=False):
    """두루미. 가는 다리와 긴 목, 검은 꽁지깃."""
    g = C(.03, 0, 2).of('cloth')
    w, k = '#ece8de', '#2a2c33'
    b, b2 = (w, '#d9d5cb') if not hood else hood if isinstance(hood, tuple) else ('#5c6068', '#4a4d55')     # 흑두루미는 몸이 잿빛이고 목만 희다. 두 빛깔을 주면 왜가리 같은 새가 된다
    for q in (-1, 1):
        g.of('glaze').add(C.rope([(q*.050, .03, 0), (q*.055, .05, .33), (q*.050, .02, .66)], [.012, .014, .018]), '#3d3632', .004)
        for a in (-.5, 0, .5):
            g.add(C.cap((q*.05, .03, .008), (q*.05+.075*math.sin(a), .03-.085*math.cos(a), .004), .009, .005), '#3d3632', .003)
    g.of('cloth').add(C.ell((0, .10, .82), (.135, .270, .145), (-.18, 0, 0)), b, .02)
    for i in range(7):                                           # 꽁지처럼 덮인 검은 깃
        a = (i-3)*.17
        g.add(bend([(a*.28, .24, .86), (a*.42, .40, .80), (a*.50, .50, .68)], [.045, .040, .010], 4), k, .010)
    for q in (-1, 1):
        for i in range(4):
            g.add(C.ell((q*(.105+.008*i), .10+.055*i, .84-.014*i), (.040, .150, .085), (-.25, 0, 0)), (b, b2)[i % 2], .008)
    g.add(bend([(0, -.10, .88), (0, -.24, 1.02), (0, -.22, 1.24), (0, -.27, 1.42)], [.070, .044, .034, .038], 6), w, .02)
    if not hood:
        g.dab(C.ell((0, -.23, 1.26), (.07, .065, .15)), k, .02)
    g.add(C.ell((0, -.300, 1.455), (.045, .062, .045)), w, .01)
    if red:
        g.dab(C.ell((0, -.30, 1.505), (.035, .040, .018)), '#b5382c', .006)
    g.of('glaze').add(C.cap((0, -.345, 1.448), (0, -.500, 1.415), .015, .004), '#8d8a62', .004)
    for q in (-1, 1):
        g.dab(C.ell((q*.040, -.325, 1.462), (.010, .010, .010)), '#1c1a1a', .002)
    if fly:
        for q in (-1, 1):
            for i in range(9):
                t = i/8
                a = (q*(.10+.16*i*.55), .06+.02*i, .92+.030*i)
                g.of('cloth').add(bend([a, (a[0]+q*.10, a[1]+.12, a[2]+.02), (a[0]+q*(.10+.05*i*.3), a[1]+.30-.12*t, a[2]-.02)], [.034, .034, .008], 4), k if i > 5 or hood else w, .010)
            g.add(bend([(q*.10, .04, .90), (q*.45, .02, 1.05), (q*.95, .10, 1.12)], [.050, .036, .014], 5), b, .02)
    rz = rz if abs(rz) > .9 else rz*.4+(1.05 if rz >= 0 else -1.05)         # 옆모습이 보이게 비스듬히 선다
    put(g.bake(.0135/max(.6, min(1.4, s)), TOY()), x, y, z, rz, s)


# ------------------------------------------------------------------ 건물
# ------------------------------------------------------------------ 길가 소품
def sign(text, x, y, z, size=.8, c='#fff3dc', rz=0.0, depth=.05, tilt=pi/2):
    """도톰한 글씨."""
    cu = bpy.data.curves.new('글', 'FONT')
    cu.body = text
    cu.font = bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', check_existing=True)
    cu.size, cu.extrude, cu.bevel_depth, cu.bevel_resolution = size, depth, .02, 2
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    ob = bpy.data.objects.new('글', cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    n = len(me.vertices)
    col = np.tile(np.append(lin(c), 1).astype(np.float32), n)
    me.attributes.new('tint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', col)
    me.materials.clear()
    me.materials.append(TOY())
    o = bpy.data.objects.new('글', me)
    bpy.context.scene.collection.objects.link(o)
    o['st'], o['ground'] = clay.STAGE[0], False
    o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X')
    return o


# ------------------------------------------------------------------ 단계마다 늘어나는 뜰
AZ = ('#ff7fa8', '#ff9dbd', '#ff6b98')


def garden(zf, hedge=None, azalea=None, pine_=None, lamp_=None, cherry_=None, bench_=None, stone=None, extra=None):
    """잔디 칸의 흔한 소품. 각 값은 (단계, x, y[, 크기])들의 목록."""
    for k, x, y, *s in hedge or ():
        s = s[0] if s else 1
        with at(k):
            bush([(x, y, zf(x, y)-.03, .72*s, 1), (x+.62*s, y-.16, zf(x+.62*s, y-.16)-.03, .58*s, 1)], k+3, ('#ffffff', '#ffd1a8'))
    for k, x, y, *s in azalea or ():
        with at(k):
            flowers([(x, y, zf(x, y)), (x+.52, y-.30, zf(x+.52, y-.30)), (x-.12, y-.55, zf(x-.12, y-.55))], AZ, k+int(x*3)+20, .16)
            pebbles([(x-.55, y-.18, .12, .26, '#b9aa9c')], k)
    for k, x, y, *s in pine_ or ():
        with at(k):
            oldpine(x, y, zf(x, y)-.03, s[0] if s else 2.4, int(abs(x)*7)+2, -1 if x > 0 else 1)
    for k, x, y, *s in lamp_ or ():
        with at(k):
            lantern(x, y, zf(x, y)-.03, s[0] if s else 1.05)
    for k, x, y, *s in cherry_ or ():
        with at(k):
            cherry(x, y, zf(x, y)-.03, s[0] if s else 2.3, k+2)
    for k, x, y, *s in bench_ or ():
        with at(k):
            bench(x, y, zf(x, y)-.02, s[0] if s else 1.0, s[1] if len(s) > 1 else 0)
    if stone:
        slabs([(x, y, zf(x, y)+.03) for x, y in stone], r=.42)


def on(zf, pts, dz=-.05):
    """(x, y, 크기)를 땅 위의 (x, y, z, 크기)로."""
    return [(x, y, zf(x, y)+dz, s) for x, y, s in pts]


def lush(zf, pts, seed=1, bloom=2):
    """빈 자리를 채우는 덤불과 풀꽃. pts: (x, y, 크기)"""
    bush([(x, y, zf(x, y)-.05, s, 1 if i % bloom == 0 else 0) for i, (x, y, s) in enumerate(pts)], seed, (('#ffffff', '#ffe08a'), ('#ff8fb4', '#ffb0c8'), ('#ffd04a', '#fff3c4'))[seed % 3])


def deco(zf, last='cherry', flip=1, first=(2.4, -3.8), skip=()):
    """잔디 칸이 단계마다 풍성해지는 기본 뜰. flip=-1이면 좌우를 바꾼다."""
    q = flip
    garden(zf, hedge=[(1, first[0]*q-(.6 if q < 0 else 0), first[1])], azalea=[(1, -3.5*q, -2.3)])
    if 'lamp' not in skip:
        garden(zf, lamp_=[(2, -2.5*q, -3.3)])
    if 'pine' not in skip:
        garden(zf, pine_=[(2, 3.75*q, -1.7, 2.3)])
    garden(zf, azalea=[(3, 1.9*q, -2.5)])
    x, y = -3.7*q, -3.75
    with at(3):
        if last == 'cherry':
            cherry(x, y+.1, zf(x, y)-.03, 2.2, 4)
        elif last == 'bench':
            bench(x, y, zf(x, y)-.02, 1.1, .08)
        elif last == 'flags':
            flags([(x-.2, y+.3, .15), (x+.65, y+.3, .15)], ('#e8604c', '#4f94d0'), 2.1)
            flowers([(x-.2, y-.3, .15), (x+.5, y-.4, .15)], ('#ffd04a', '#fff3dc', '#ff8a6b'), 3)
        elif last == 'fountain':
            fountain(x+.2, y+.1, zf(x, y), .82)
        elif last == 'pavilion':
            pavilion(x+.2, y+.2, zf(x, y)-.02, .82)
        elif last == 'taegeuk':
            taegeuk(x, y+.3, .15, 2.4, 1.1)
            flowers([(x-.1, y-.2, .15), (x+.55, y-.3, .15)], ('#ffd04a', '#fff3dc', '#ff8a6b'), 3)


def town(last='flags', flip=1, skip=(), z=.15):
    """돌바닥 칸의 기본 소품."""
    q = flip
    with at(1):
        bush([(-3.9*q, -3.0, .1, .85, 1), (-3.3*q, -3.4, .1, .7, 1), (3.9*q, -1.2, .1, .8, 0)], 3)
        person(1.6*q, -3.2, z, 1.25, 1)
    with at(2):
        if 'lamp' not in skip:
            lamp([(-2.4*q, -2.5, z), (2.6*q, -2.3, z)], 1.6)
        if 'parasol' not in skip:
            parasol(-2.1*q, -3.8, z, 1.1)
        person(.7*q, -3.8, z, 1.25, 3)
    with at(3):
        x, y = 3.2*q, -3.4
        if last == 'flags':
            flags([(x-.3, y, z), (x+.55, y, z)], ('#e8604c', '#4f94d0'), 2.2)
            flowers([(x-.4, y-.6, z), (x+.3, y-.7, z), (x+.9, y-.5, z)], ('#ffd04a', '#fff3dc', '#ff8a6b'), 3)
        elif last == 'fountain':
            fountain(x, y, z, .95)
        elif last == 'cart':
            cart(x, y, z, 1.15)
        elif last == 'taegeuk':
            taegeuk(x, y+.2, z, 2.5, 1.15)
            flowers([(x-.4, y-.4, z), (x+.3, y-.5, z), (x+.9, y-.3, z)], ('#ffd04a', '#fff3dc', '#ff8a6b'), 3)
        elif last == 'parasol':
            parasol(x, y, z, 1.15, ('#4fa38f', '#fff3dc'))
        person(-.6*q, -3.0, z, 1.25, 2)


def stairs(x, y0, y1, z0, z1, w, c=('#b9ae9c', '#a99d8a'), side='#a0947f', n=None):
    """앞(y0)에서 뒤(y1)로 오르는 돌계단. 디딤돌마다 앞턱이 도드라지고, 양옆에 비스듬한 소맷돌을 댄다."""
    from net import Net
    n = n or max(3, int((z1-z0)/.17))
    m = Net(3)
    r = m.r
    d = (y1-y0)/n
    for i in range(n):
        y, zt = y0+d*i, z0+(z1-z0)*(i+1)/n
        k = lin(c[i % 2])*r.uniform(.90, 1.08)
        u = -w
        while u < w-.02:                                         # 긴돌 몇 장을 이어 놓은 디딤돌
            q = min(r.uniform(.45, .85)*max(1, w), w-u)
            m.box((x+u+q/2, y+d*.5+.02, (z0+zt)/2-.04), (q/2-.006, d*.5+.03, (zt-z0)/2+.04), tuple(np.clip(k*r.uniform(.92, 1.08), 0, 1)), 'granite', .018)
            u += q
        m.box((x, y+.004, zt-.055), (w-.01, .010, .016), tuple(np.clip(k*.45, 0, 1)), 'granite', .002)
    if side:
        a = math.atan2(z1-z0, y1-y0)
        L = math.hypot(z1-z0, y1-y0)
        for q in (-1, 1):
            X = x+q*(w+.11)
            P = np.array([(X, y0-.10, z0+.02), (X, y1+.05, z1+.02)])
            V, F, N_, T = [], [], [], []
            U = LIN(0, 1, 12)
            for s_ in (-1, 1):
                G = np.stack([np.stack([np.full(12, X+s_*.10), y0-.10+(y1+.15-y0)*U, z0-.05+(z1-z0)*U*0], -1), np.stack([np.full(12, X+s_*.10), y0-.10+(y1+.15-y0)*U, z0+.24+(z1-z0)*U], -1)], 0)
                m.grid(G, tuple(np.clip(lin(side)*.86, 0, 1)), 'granite', part=m.p+1 if s_ < 0 else m.p, flip=s_ < 0)
            G = np.stack([np.stack([np.full(12, X-.12), y0-.12+(y1+.17-y0)*U, z0+.25+(z1-z0)*U], -1), np.stack([np.full(12, X+.12), y0-.12+(y1+.17-y0)*U, z0+.25+(z1-z0)*U], -1)], 0)
            m.grid(G, side, 'granite', part=m.p, flip=False)
            m.box((X, y0-.14, z0+.10), (.14, .10, .20), side, 'granite', .03)
            m.ball((X, y0-.14, z0+.36), (.13, .13, .11), side, 'granite', 14)
    m.bake()


def mound(x, y, r, h, tone=('#7db556', '#5fa04a', '#a4ca68'), ry=None, z=0.0, seed=2, door=None):
    """잔디 봉분. 둥근 등에서 자락이 부드럽게 퍼진다. door=(가운데, 반너비, 안쪽 끝)은 무덤 방이 들어갈 자리를 비운다."""
    n = Net(seed)
    ry = ry or r*.92
    k = min(r, ry)
    h = h if h < .70*k else .70*k+(h-.70*k)*.40
    q, b = np.linspace(0, 1.24, 40), np.linspace(0, 2*pi, 73)
    H = np.where(q < .9, np.sqrt(np.clip(1-q*q, 0, 1)), .436*np.clip(1-(q-.9)/.34, 0, 1)**2)
    X, Y = x+r*np.outer(q, np.cos(b)), y+ry*np.outer(q, np.sin(b))
    Z = z+h*H[:, None]*np.ones_like(b)
    w = fuzz(X*1.1+seed, Y*1.1, 1.0, 4, seed)
    Z = Z+(w-.5)*.10*H[:, None]
    if door:
        Z = np.where((np.abs(X-door[0]) < door[1]) & (Y < door[2]), z-.5, Z)
    c = lin(tone[0])*(.62+.34*w[..., None]+.22*H[:, None, None])
    c = c+(lin(tone[2])-c)*(np.clip(fuzz(X*2.2, Y*2.2+seed, 1.4, 4, seed+3)-.52, 0, 1)*1.1)[..., None]
    n.grid(np.stack([X, Y, Z], -1)[::-1], np.clip(c*.80, 0, 1)[::-1], 'grass', flip=False)
    n.bake(glaze('turf', .62, .12, .18, bump=.2))['calm'] = 1


def relief(x, y, z, H=5.6, seed=4, c='#dcc9a9'):
    """처마바위 아래에서 눈웃음 짓는 세 부처."""
    from charm import cliff
    cliff(x, y+1.35, z, 3.7, H, seed)
    k = H*.92/4.2
    U = 2.35*k/1.15
    smiling(x, y-.95, z+.20, k, c, 0)
    smiling(x-U, y-.80, z+.15, k*.74, c, 1)
    smiling(x+U, y-.80, z+.15, k*.74, c, 2)
    g = C(.10, .03, 6)                                           # 연꽃 대좌
    for u, r in ((0, 1.25*k), (-U, .94*k), (U, .94*k)):
        for i in range(9):
            t = pi+pi*i/8
            g.add(C.ell((x+u+r*math.cos(t), y-.88+r*.85*math.sin(t), z+.14), (.26, .22, .20)), ('#e6d6b8', '#cdb996')[i % 2])
    g.bake(.036, STONE())
