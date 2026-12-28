"""명소를 짓는 부품 상자. 모두 찰흙처럼 이어 붙인 둥근 모양이다."""
import contextlib
from toys import *
import clay
from land.home import (yard, slabs, tiled_roof, cherry, lantern, belly, oldpine, roundtree, bush, palm, car, paving, fountain)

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
TONE = dict(
    spring=('#7cc05a', '#5aa84e', '#a5d468'), deep=('#5fa950', '#478f46', '#86bf58'), autumn=('#b9b055', '#9c9a48', '#d8c56a'),
    sand=('#efd59c', '#e2c084', '#f7e4b4'), rock=('#b9a592', '#a08c7e', '#cdbba6'), mud=('#a5846a', '#8f6f59', '#bf9c7e'), stone=('#cfc0a8', '#bcab93', '#ded1ba'), snow=('#eef4f8', '#d5e3ee', '#ffffff'))
SEA = dict(sea=('#3a9cc4', '#5cc2d2', '#b8f0e4'), river=('#3f9ec0', '#62c0cc', '#b5ecdc'), pond=('#4aa3a6', '#6cc0b4', '#bfeccb'),
           dusk=('#6f7ad8', '#959af0', '#d6c0ff'), gold=('#4fa0c8', '#8fc6cf', '#ffe2a6'), mud=('#a98a70', '#c9a47c', '#f0d6a2'))


def ground(water=None, way=None, bare=None, sand=None, pave=None, tone='spring', top=.18, sea='sea', foam=.40, waves=1.0,
           way_col=('#d3b184', '#f0d7a8'), bare_col=('#d3b184', '#ecd2a0'), pave_col=None, brick=(1.05, .66), round_=.55, hills=None, sun=None, rolls=0.0):
    """칸 전체의 땅. 모두 '거리' 함수이고 음수가 안쪽이다. 높이를 돌려주는 함수를 준다."""
    a, b, c = (lin(q) for q in TONE[tone])
    pc = [lin(q) for q in (pave_col or ('#c9b193', '#dcc7a8', '#b99e84', '#e6d5ba'))]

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
    deep, mid, mint = (lin(q) for q in SEA[tone])

    def lace(x, y):
        q = -d(x, y)
        a = foam+.12*np.abs(np.sin(2.1*(x*.9+y*.7)+waves2(x, y, .8, 3)))**.7*min(1, foam*3)-q
        w = .12*np.clip(np.sin(1.1*x-.7*y+.6)+.30, -1, .8)
        return np.maximum(a, (w-np.abs(q-(foam*2.3+.10*np.sin(x*1.7+y+1))))*.75) if waves > .5 else a

    def z(x, y):
        rim_ = np.clip((-inside(x, y, .30)-.05)/.45, 0, 1)
        r = .05*waves*np.sin(3.6*(-d(x, y))-1.2*waves2(x, y, .8, 3))+.03*waves*waves2(x, y, 1.8, 7)
        return level+r*rim_-.03+(.09*np.clip(lace(x, y)/.10, 0, 1)**.6*np.clip(rim_*3, .25, 1) if foam else 0)

    def col(x, y, h):
        q = -d(x, y)
        c = blend(np.broadcast_to(mid, (*x.shape, 3)), deep, (q-.9)/1.6+.28*waves2(x, y, .9, 4))
        c = blend(c, mint, 1.05-q/.60+.18*waves2(x, y, 2, 2))
        if sun:
            t = np.clip((sun[1]-y)/7.5, 0, 1)
            w = (np.abs(x-sun[0])-.25*waves2(x, y, 1.3, 6))/(1.35+1.5*(1-t))
            glow = np.clip(1.25-w-.62*t+.34*np.sin(7.5*y+1.4*waves2(x, y, 1.1, 2)), 0, 1)
            a, b = sun[2:] if len(sun) > 2 else ('#f08a3c', '#ffc766')
            c = blend(c, lin(a), glow*1.15)
            c = blend(c, lin(b), np.clip(glow*2.2-1.35-.5*w, 0, 1))
        c = blend(c, lin('#ffffff'), np.clip(np.sin(5*x+2.5*waves2(x, y, 1.2, 1))*np.sin(3.1*y+1)-.86, 0, 1)*2.2)
        return blend(c, lin('#ffffff'), lace(x, y)/.035+.5) if foam else c
    field(z, col, glaze('sea', .10, 1.0, .10, bump=.05, bscale=3, dirt=.25), .045, .20, lambda x, y: d(x, y) < .42)


def crests(pts, seed=1):
    """짧고 도톰한 물마루."""
    g = C(.05, .006, seed)
    for x, y, w in pts:
        g.add(C.rope([(x+w*(t*2-1), y+.26*math.sin(pi*t)-.10, .03+.04*math.sin(pi*t)) for t in LIN(0, 1, 9)], [.03+.08*math.sin(pi*t) for t in LIN(0, 1, 9)]), '#ffffff')
    g.bake(.034, glaze('cream', .32, .6, .3, bump=.05))


# ------------------------------------------------------------------ 나무와 풀
RED, GOLD, ORANGE, GREEN, LIME, PINK, DARK = (('#e0483a', '#f0644a', '#c93a36'), ('#f2b52c', '#ffcb45', '#e39c22'), ('#ee8433', '#f9a24a', '#dc6c2b'),
                                       ('#57a850', '#6cbc5f', '#468f46'), ('#8fc24f', '#a7d463', '#78ab42'), ('#ff9fbe', '#ffbdd2', '#ff87ad'), ('#3f8550', '#4d975c', '#347246'))


def tree(x, y, z, h=2.6, cols=GREEN, seed=1, wide=1.0):
    """둥근 잎덩이가 뭉친 나무."""
    rr = random.Random(seed)
    k = h/3.0
    g = C(.12, .016, seed)
    g.add(C.rope([(0, 0, -.1), (-.08*k, 0, .6*k), (.06*k, 0, 1.1*k), (0, 0, 1.8*k)], [.24*k, .19*k, .16*k, .11*k]), '#9a5f42')
    for q in (-1, 1):
        g.add(C.cap((0, 0, .9*k), (q*.68*k*wide, -.03, 1.5*k), .12*k, .07*k), '#9a5f42')
    f = C(.05, .016, seed+1)
    blobs = ((0, .10, 2.05, .78), (-.74*wide, 0, 1.70, .58), (.74*wide, 0, 1.78, .60), (-.36*wide, -.12, 2.42, .54), (.40*wide, -.05, 2.50, .56), (.05, -.40, 1.78, .52))
    for i, (a, b, c, r) in enumerate(blobs):
        a, b, c, r = a*k, b*k, c*k, r*k
        f.add(C.ell((a, b, c), (r*.92, r*.86, r*.84)), cols[i % 3], .10)
        for m in range(11):
            u, v = m*2.4+i, math.asin(1-2*(m+.5)/11)
            f.add(C.ell((a+r*.74*math.cos(v)*math.cos(u), b+r*.70*math.cos(v)*math.sin(u), c+r*.68*math.sin(v)), r*rr.uniform(.34, .42)), cols[(m+i) % 3], .045)
    for o in (g.bake(.038, WOOD()), f.bake(.040, LEAF())):
        put(o, x, y, z)


def grove(pts, cols=GREEN, seed=1, trunk='#9a5f42'):
    """멀리 선 작은 나무 여럿을 한 덩이로. pts: (x, y, z, 크기)"""
    rr = random.Random(seed)
    g, f = C(.05, .012, seed), C(.07, .016, seed+1)
    for i, (x, y, z, s) in enumerate(pts):
        c = cols[i % len(cols)] if isinstance(cols[0], tuple) else cols
        g.add(C.cap((x, y, z-.1), (x, y, z+.75*s), .13*s, .09*s), trunk)
        f.add(C.ell((x, y, z+1.05*s), (.52*s, .48*s, .52*s)), c[0])
        for k in range(10):
            u, v = k*2.4+i, math.asin(1-2*(k+.5)/10)
            f.add(C.ell((x+.38*s*math.cos(v)*math.cos(u), y+.36*s*math.cos(v)*math.sin(u), z+1.05*s+.38*s*math.sin(v)), s*rr.uniform(.21, .27)), c[k % 3], .05)
    g.bake(.040, WOOD())
    f.bake(.040, LEAF())


def pines(pts, seed=1):
    """작은 소나무 여럿. 납작한 잎구름 두세 층. pts: (x, y, z, 키)"""
    rr = random.Random(seed)
    g, f = C(.06, .012, seed), C(.05, .014, seed+1)
    cols = ('#4a9a58', '#5cae66', '#3f8850')
    for i, (x, y, z, h) in enumerate(pts):
        k = h/2.0
        q = 1 if i % 2 else -1
        T = [(0, 0), (q*.16, .6), (-q*.10, 1.15), (q*.10, 1.65)]
        g.add(C.rope([(x+a*k, y, z-.08+b*k) for a, b in T], [.17*k, .13*k, .11*k, .07*k]), '#9a5f42')
        for a, b, r in ((-.42*q, 1.02, .42), (.40*q, 1.36, .42), (.06*q, 1.82, .50)):
            c = (x+a*k, y-.04, z+b*k)
            f.add(C.ell(c, (r*k, r*.86*k, r*.40*k)), cols[2])
            for m in range(8):
                an = 2*pi*m/8+rr.uniform(-.1, .1)
                f.add(C.ell((c[0]+r*.70*k*math.cos(an), c[1]+r*.58*k*math.sin(an), c[2]+.04*k), (r*.38*k, r*.36*k, r*.30*k)), cols[m % 3], .04)
            f.add(C.ell((c[0], c[1], c[2]+r*.22*k), (r*.52*k, r*.48*k, r*.30*k)), '#74c078', .05)
    g.bake(.036, WOOD())
    f.bake(.036, LEAF())


def willow(x, y, z, h=3.2, seed=1, cols=LIME):
    """늘어진 버드나무. 잎 가닥이 커튼처럼 흘러내린다."""
    rr = random.Random(seed)
    k = h/3.2
    g = C(.10, .016, seed)
    g.add(C.rope([(0, 0, -.1), (.10*k, 0, .8*k), (-.05*k, 0, 1.6*k), (0, 0, 2.4*k)], [.28*k, .21*k, .17*k, .12*k]), '#8d6a48')
    f = C(.05, .014, seed+1)
    for m in range(16):                                          # 정수리
        u, v = m*2.4, rr.uniform(.15, 1.4)
        f.add(C.ell((.62*k*math.cos(v)*math.cos(u), .58*k*math.cos(v)*math.sin(u), (2.62+.42*math.sin(v))*k), rr.uniform(.27, .34)*k), cols[m % 3])
    for R, n, L in ((.98, 26, 1.55), (.70, 18, 1.75)):
        for i in range(n):
            a = 2*pi*i/n+R
            l_ = L*rr.uniform(.72, 1.08)*k
            d = R*rr.uniform(.92, 1.06)*k
            P = [(d*q*math.cos(a), d*q*.92*math.sin(a), 2.72*k-l_*t) for q, t in ((.62, -.04), (.88, .06), (1.0, .32), (1.02, .66), (.98, 1.0))]
            f.add(C.rope(P, [.13*k, .125*k, .12*k, .11*k, .06*k]), cols[(i*2+(i//3)) % 3], .02)
    for o in (g.bake(.038, WOOD()), f.bake(.036, LEAF())):
        put(o, x, y, z)


def bamboo(pts, seed=1, h=2.6):
    rr = random.Random(seed)
    g, f = C(.02, .005, seed), C(.03, .006, seed+1)
    for x, y, z in pts:
        H = h*rr.uniform(.82, 1.12)
        l = rr.uniform(-.12, .12)
        n = int(H/.42)
        for i in range(n):
            g.add(C.cap((x+l*(i/n)**2*H*.5, y, z+i*.42), (x+l*((i+1)/n)**2*H*.5, y, z+i*.42+.38), .088, .080), '#7fae48' if i % 2 else '#93c057')
        for k in range(9):
            t = rr.uniform(.45, 1.0)
            a, L = rr.uniform(0, 2*pi), rr.uniform(.34, .5)
            p = (x+l*t*t*H*.5, y, z+t*H)
            f.add(C.rope([p, (p[0]+L*.6*math.cos(a), p[1]+L*.5*math.sin(a), p[2]+.10), (p[0]+L*math.cos(a), p[1]+L*.8*math.sin(a), p[2]-.08)], [.06, .105, .045]), ('#6fb14c', '#86c75d', '#5b9c43')[k % 3])
    g.bake(.030, TOY())
    f.bake(.032, LEAF())


def reeds(pts, seed=1, h=1.0, cols=('#e2b569', '#f0cc86', '#cf9d52'), stem='#a99a4e'):
    """통통한 이삭이 달린 갈대 다발."""
    rr = random.Random(seed)
    g, f = C(.04, .006, seed), C(.03, .008, seed+1)
    for x, y, z in pts:
        for k in range(5):
            a, H = rr.uniform(0, 2*pi), h*rr.uniform(.75, 1.15)
            lx, ly = .26*math.cos(a), .20*math.sin(a)
            top = (x+lx*1.2, y+ly, z+H*.72)
            g.add(C.rope([(x+lx*.4, y+ly*.4, z-.05), (x+lx*.8, y+ly*.8, z+H*.4), top], [.055, .045, .04]), stem)
            f.add(C.rope([top, (x+lx*1.6, y+ly*1.1, z+H*.95), (x+lx*2.2, y+ly*1.2, z+H*1.10)], [.07, .115, .05]), cols[k % 3])
    g.bake(.032, LEAF())
    f.bake(.032, LEAF())


def flowers(pts, cols=('#ff7fa8', '#ff9dbd', '#ff6b98'), seed=5, r=.16):
    puffs(pts, seed, cols, '#4f9f4c', r)


def lotus(x, y, z, s=1.0, c=('#ff8fb0', '#ffb3c8')):
    g = C(.02, .006, 3)
    for R, n, H, t in ((.92, 9, .42, .55), (.62, 8, .66, .95), (.34, 6, .80, 1.25)):
        for k in range(n):
            a = 2*pi*k/n+R*2
            g.add(C.ell((R*.62*math.cos(a), R*.62*math.sin(a), H*.62), (R*.50+.10, .24*R+.09, .085), (0, -t*.72, a)), c[k % 2])
    g.add(C.ell((0, 0, .50), (.20, .20, .16)), '#ffd24a', .02)
    put(g.bake(.030, glaze('toy', .34, .5, .18, bump=.07)), x, y, z, 0, s)


def pads(pts, seed=1):
    """연잎."""
    g = C(.02, .005, seed)
    for i, (x, y, r) in enumerate(pts):
        g.add(C.ell((x, y, .07), (r, r*.9, .055)), ('#5fae5a', '#76c06a')[i % 2])
        g.cut(C.brick((x+r*.7, y-r*.35, .07), (r*.55, .05, .2), .03, (0, 0, -.4)))
        if i % 3 == 0:
            for k in range(5):
                a = 2*pi*k/5
                g.add(C.ell((x+.09*math.cos(a), y+.09*math.sin(a), .17), (.10, .07, .07), (0, 0, a)), '#ff9dbd', .01)
            g.add(C.ell((x, y, .22), .05), '#ffd24a', .005)
    g.bake(.030, TOY())


# ------------------------------------------------------------------ 바위와 산
def rocks(pts, seed=1, cols=('#bda99c', '#a69490', '#cfbcab', '#958689')):
    """둥근 바위 무더기. pts: (x, y, z, 크기)"""
    rr = random.Random(seed)
    g = C(.04, .030, seed)
    for i, (x, y, z, s) in enumerate(pts):
        g.add(C.ell((x, y, z+.22*s), (s*rr.uniform(.82, 1.1), s*rr.uniform(.70, .90), s*rr.uniform(.55, .78)), (0, rr.uniform(-.2, .2), rr.uniform(-.6, .6))), cols[i % len(cols)])
        g.add(C.ell((x+s*.35*rr.uniform(-1, 1), y-.1*s, z+.42*s), (s*.52, s*.46, s*.42)), cols[(i+2) % len(cols)], .10)
    g.bake(.036, STONE())


def crag(x, y, z, w, d, h, n=16, seed=1, cols=('#c6b3a3', '#ad9b92', '#d7c6b4'), moss=None, peak=(0, 0), sharp=1.5, r=.46):
    """뭉툭한 봉우리가 모인 바위산."""
    rr = random.Random(seed)
    g = C(.13, .035, seed)
    out = []
    for i in range(n):
        a, q = i*2.4, math.sqrt((i+.3)/n)
        px, py = x+w*q*math.cos(a), y+d*q*math.sin(a)
        e = math.hypot((px-x-peak[0])/w, (py-y-peak[1])/d)
        H = max(.35, h*(1-min(1, e)**sharp)*rr.uniform(.80, 1.08))
        R = r*rr.uniform(.90, 1.2)
        g.add(C.cap((px, py, z), (px+rr.uniform(-.12, .12), py, z+max(.1, H-R)), R*1.25, R*.72), cols[i % len(cols)])
        out.append((px, py, z+H))
    if moss:
        for px, py, pz in out[::2]:
            g.dab(C.ell((px, py, pz+.05), (.42, .42, .20)), moss, .05)
    g.bake(.042, STONE())
    return out


def column_rocks(x, y, z, n, rows, step=.52, seed=1, h=lambda i, j: 1.0, cols=('#6f6a74', '#827b82', '#5f5b68')):
    """육각 기둥 바위(주상절리)."""
    rr = random.Random(seed)
    g = C(.015, .012, seed)
    for j in range(rows):
        for i in range(n):
            px, py = x+(i-(n-1)/2)*step+(j % 2)*step/2, y+j*step*.86
            H = h(i-(n-1)/2, j)*rr.uniform(.9, 1.1)
            if H > .1:
                g.add(C.spun((px, py, z), [(0, step*.56), (H-.08, step*.55), (H, step*.46)], 6, .5), cols[(i*2+j) % 3])
    g.bake(.036, STONE())


# ------------------------------------------------------------------ 한옥, 절, 성
def hall(cx, cy, z, w, d, h, n, roof, seed=3, red=True, base=True, open_=False, rail=False, tile='#4d6f92', glow=True, steps=0, sides=True):
    """단청한 전각. roof=(처마 옆, 처마 앞, 높이, 용마루 반길이, 들림)"""
    rr = random.Random(seed)
    z0 = z
    if base:
        st = C(.04, .014, seed)
        st.add(C.brick((cx, cy, z+.14), (w+.42, d+.42, .28), .22), '#cdbfae')
        for q, L in ((0, w+.40), (1, d+.40), (2, d+.40)):
            m = max(4, int(L*2/.46))
            for i in range(m):
                t = -L+2*L*(i+.5)/m
                p = (cx+t, cy-d-.42, z+.12) if q == 0 else (cx+(-1 if q == 1 else 1)*(w+.42), cy+t, z+.12)
                r = L/m*rr.uniform(.98, 1.18)
                st.add(C.ell(p, (r, .17, rr.uniform(.20, .27)) if q == 0 else (.17, r, rr.uniform(.20, .27))), ('#e0d3c0', '#c6b7a4', '#d3c5b2', '#b9aa9c')[rr.randrange(4)], .025)
        for i in range(steps):
            st.add(C.brick((cx, cy-d-.80-.36*i, z+.30-.14*i-.02), (min(.95, w*.42), .22, .15), .12), ('#efe5d6', '#ddd0be')[i % 2], .01)
        st.bake(.040, STONE())
        z0 = z+.38
    b = C(.035, .008, seed+2)
    post, beam, trim_ = ('#c4483a', '#2f8f78', '#f0c04a') if red else ('#c0703f', '#a85f36', '#e0a05c')
    if not open_:
        b.add(C.brick((cx, cy, z0+h/2), (w, d, h/2+.10), .16), '#f7e3bd')
    xs = [cx-w+.04+(2*w-.08)*i/n for i in range(n+1)]
    r = .165 if h > 1.3 else .13
    for x in xs:
        for yy in ((cy-d-.04, cy+d) if open_ else (cy-d-.04,)):
            b.add(C.rope([(x, yy, z0), (x, yy-.04, z0+h*.45), (x, yy, z0+h)], [r, r*1.18, r*.95]), post, .02)
    for q in (-1, 1):
        for u in ((0, .5, 1) if open_ else (1,)):
            b.add(C.cap((cx+q*(w+.03), cy-d+2*d*u, z0), (cx+q*(w+.03), cy-d+2*d*u, z0+h), r), post, .02)
        b.add(C.cap((cx+q*(w+.05), cy-d, z0+h-.02), (cx+q*(w+.05), cy+d, z0+h-.02), .18), beam, .02)
        if not open_ and sides:
            b.add(C.brick((cx+q*(w+.03), cy, z0+h*.48), (.08, d*.45, h*.22), .12), post, .02)
            b.dab(C.brick((cx+q*(w+.10), cy, z0+h*.48), (.10, d*.34, h*.16), .10), '#ffdf94', .015)
    b.add(C.cap((cx-w, cy-d-.07, z0+h-.02), (cx+w, cy-d-.07, z0+h-.02), .18), beam, .02)
    if red:                                                      # 공포: 색구슬 같은 장식
        m = max(5, int(2*w/.36))
        for i in range(m+1):
            x = cx-w+2*w*i/m
            b.add(C.ell((x, cy-d-.20, z0+h+.10), (.12, .11, .10)), trim_ if i % 2 else beam, .02)
    if rail:
        b.add(C.brick((cx, cy-d-.34, z0+.08), (w+.18, .40, .12), .10), '#d58a52', .02)
        for q in (.36, .62):
            b.add(C.cap((cx-w-.1, cy-d-.66, z0+q), (cx+w+.1, cy-d-.66, z0+q), .075), post, .02)
        m = max(4, int(2*w/.5))
        for i in range(m+1):
            x = cx-w-.1+(2*w+.2)*i/m
            b.add(C.cap((x, cy-d-.66, z0+.10), (x, cy-d-.66, z0+.70), .085), post, .02)
    if open_:
        b.add(C.brick((cx, cy, z0+.06), (w+.12, d+.12, .12), .10), '#d58a52', .02)
    else:
        for i in range(n):
            x, hw = (xs[i]+xs[i+1])/2, (xs[i+1]-xs[i])/2-r
            if hw < .1:
                continue
            b.add(C.brick((x, cy-d-.06, z0+h*.48), (hw, .08, h*.40), .11), beam if red else post, .015)
            for q in ((-1, 1) if hw > .24 else (0,)):
                k = x+q*hw*.47
                ww = hw*.40 if q else hw*.75
                b.add(C.brick((k, cy-d-.12, z0+h*.48), (ww, .07, h*.335), .08), '#ffe19a' if glow else '#f4e2bd', .012)
                for v in (-.36, 0, .36):
                    b.dab(C.brick((k, cy-d-.18, z0+h*(.48+v*.55)), (ww+.02, .08, .022), .006), post, .010)
                b.dab(C.brick((k, cy-d-.18, z0+h*.48), (.022, .08, h*.34), .006), post, .010)
    b.bake(.036, TOY(), warp=belly(cx, cy, z0, h, .035))
    ox, oy, rh, ridge, lift = roof
    tiled_roof(cx, cy+.03, z0+h+.18, w+ox, d+oy, rh, ridge, lift, tile, lin(tile)**1.18*.86, '#f4ead8')
    return z0


def pavilion(x, y, z, s=1.0, sides=6, tile='#4d6f92', tiers=1):
    """여섯모 정자. tiers가 많으면 누각탑."""
    b, r = C(.03, .008, 4), C(.05, .008, 5)
    b.add(C.spun((0, 0, 0), [(0, 1.12), (.20, 1.10), (.28, .98)], sides, .4, pi/2), '#cdbfae')
    zz, R = .24, 1.0
    for t in range(tiers):
        H = 1.15 if t == 0 else .78
        for k in range(sides):
            a = pi/2+2*pi*k/sides+pi/sides
            b.add(C.cap((R*.80*math.cos(a), R*.80*math.sin(a), zz), (R*.80*math.cos(a), R*.80*math.sin(a), zz+H), .10), '#c4483a')
        b.add(C.hoop((0, 0, zz+.36), R*.80, .06), '#d58a52', .02)
        b.add(C.hoop((0, 0, zz+H), R*.84, .12), '#2f8f78', .03)
        if tiers > 1:
            b.add(C.spun((0, 0, zz), [(0, R*.62), (H, R*.60)]), '#ffdf94')
        zz += H+.02
        cap = 1.25*R
        r.add(C.spun((0, 0, zz), [(0, cap*1.10), (.10, cap*1.06), (.26, cap*.72), (.50, cap*.42), (.62 if t < tiers-1 else .95, cap*(.36 if t < tiers-1 else .10))], sides, .62, pi/2), tile)
        for k in range(sides):
            a = pi/2+2*pi*k/sides+pi/sides
            r.add(C.rope([(cap*q*math.cos(a), cap*q*math.sin(a), zz+h_) for q, h_ in ((1.14, .22), (.80, .32), (.44, .62), (.16, .92 if t == tiers-1 else .66))], [.11, .10, .09, .08]), '#f4ead8', .03)
        zz += .52
        R *= .84
    r.add(C.ell((0, 0, zz+.52), (.15, .15, .20)), '#e8b845', .03)
    for o in (b.bake(.032, TOY()), r.bake(.034, glaze('roof', .28, .7, .08, bump=.07, bscale=6))):
        put(o, x, y, z, 0, s)


def choga(cx, cy, z, w=1.5, d=.95, h=1.0, s=1.0, rz=0.0, seed=3, stone=True):
    """버섯처럼 폭신한 초가집."""
    g, r = C(.04, .012, seed), C(.12, .022, seed+1)
    if stone:
        g.add(C.brick((0, 0, .08), (w+.35, d+.40, .16), .14), '#c6b7a4')
    g.add(C.brick((0, 0, .16+h/2), (w, d, h/2+.1), .18), '#f3dcb0')
    for i in range(4):
        x = -w+2*w*i/3
        g.add(C.cap((x, -d-.02, .12), (x, -d-.02, .16+h), .12), '#9a5f3c', .02)
    g.add(C.brick((0, -d-.04, .16+h*.46), (w*.24, .07, h*.40), .10), '#a86a40', .015)
    g.dab(C.brick((0, -d-.12, .16+h*.46), (w*.17, .08, h*.32), .07), '#ffdf94', .012)
    for q in (-1, 1):
        g.add(C.brick((q*w*.66, -d-.03, .16+h*.55), (w*.17, .07, h*.24), .08), '#a86a40', .015)
        g.dab(C.brick((q*w*.66, -d-.10, .16+h*.55), (w*.12, .08, h*.17), .06), '#ffdf94', .012)
    straw = ('#e0b050', '#edc468', '#d19c40')
    zt = .16+h
    r.add(C.ell((0, 0, zt+.12), (w+.62, d+.66, .30)), straw[2])
    r.add(C.ell((0, 0, zt+.38), (w+.40, d+.48, .56)), straw[0], .18)
    r.add(C.ell((0, 0, zt+.70), (w+.02, d*.62, .42)), straw[1], .22)
    n = int((w+.6)*2/.30)
    for i in range(n+1):                                         # 짚단 결
        x = -(w+.42)+(2*w+.84)*i/n
        e = math.sqrt(max(0, 1-(x/(w+.66))**2))
        for q in (-1, 1):
            r.add(C.rope([(x*.86, q*.05, zt+.62+.46*e), (x*.96, q*(d+.3)*e*.72, zt+.46+.24*e), (x, q*(d+.64)*e, zt+.10)], [.075, .085, .095]), straw[i % 3], .05)
    r.add(C.rope([(-w*.86, 0, zt+.98), (0, 0, zt+1.14), (w*.86, 0, zt+.98)], .14), '#c48c38', .04)
    for q in (-1, 1):
        r.dab(C.rope([(-w-.6, q*(d*.55), zt+.42), (0, q*(d*.55), zt+.86), (w+.6, q*(d*.55), zt+.42)], .05), '#a87834', .02)
    for o in (g.bake(.034, TOY()), r.bake(.038, glaze('straw', .62, .15, .1, felt=.3, bump=.4, bscale=15))):
        put(o, cx, cy, z, rz, s)


def fence(pts, z=0.1, h=.72, cap='#4d6f92', seed=2, stones=('#d3c5b2', '#b9aa9c', '#c6b7a4', '#a99a8e')):
    """기와를 얹은 돌담."""
    rr = random.Random(seed)
    g, t = C(.03, .012, seed), C(.03, .006, seed+1)
    P = rounded_line(pts, 6, False)
    L = [0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1]+math.dist(a, b))

    def on(s):
        s = min(max(s, 0), L[-1])
        i = max(j for j in range(len(L)) if L[j] <= s+1e-6)
        if i >= len(P)-1:
            return P[-1]
        q = (s-L[i])/max(1e-6, L[i+1]-L[i])
        return (P[i][0]+(P[i+1][0]-P[i][0])*q, P[i][1]+(P[i+1][1]-P[i][1])*q)
    n = max(2, int(L[-1]/.40))
    zz = z if callable(z) else (lambda x, y: z)
    for i in range(n):
        x, y = on(L[-1]*(i+.5)/n)
        for j in range(2):
            u, v = on(L[-1]*(i+.5+(.5 if j else 0))/n)
            g.add(C.ell((u, v, zz(u, v)+h*(.26+.46*j)), (.25, .20, h*.29)), stones[rr.randrange(4)])
    m = max(2, int(L[-1]/.34))
    for i in range(m+1):
        x, y = on(L[-1]*i/m)
        a, b = on(L[-1]*i/m-.05), on(L[-1]*i/m+.05)
        nx, ny = -(b[1]-a[1]), b[0]-a[0]
        q = math.hypot(nx, ny) or 1
        nx, ny = nx/q*.30, ny/q*.30
        zt = zz(x, y)+h+.02
        t.add(C.rope([(x-nx, y-ny, zt), (x, y, zt+.17), (x+nx, y+ny, zt)], [.115, .12, .115]), cap)
    t.add(C.rope([(*on(L[-1]*i/20), zz(*on(L[-1]*i/20))+h+.24) for i in range(21)], .095), '#f4ead8', .03)
    g.bake(.038, STONE())
    t.bake(.036, glaze('roof', .28, .7, .08, bump=.07, bscale=6))


def rampart(x0, x1, y, z, h, d=.7, gate=None, seed=2, teeth=True, cols=('#c4b49e', '#b0a08c', '#d5c7b2', '#a29280'), row=.46, rz=0.0):
    """동글동글한 돌을 쌓은 성벽. gate=(가운데 x, 반폭, 높이)"""
    rr = random.Random(seed)
    g = C(.035, .014, seed)
    cx, w = (x0+x1)/2, (x1-x0)/2
    g.add(C.brick((cx, y, z+h/2), (w, d-.08, h/2), .18), cols[1])
    n = max(1, int(round(h/row)))
    for j in range(n):
        zz = z+h*(j+.5)/n
        m = max(2, int(2*w/.62))
        for i in range(m):
            x = x0+2*w*(i+.5+(.25 if j % 2 else -.25))/m
            c = cols[rr.randrange(4)]
            if gate and abs(x-gate[0]) < gate[1]+.18 and zz < z+gate[2]+.30:
                continue
            g.add(C.brick((min(max(x, x0+.2), x1-.2), y-d+.02, zz), (w/m*1.0, .14, h/n*.52), .13), c, .02)
        for q in (-1, 1):
            for u in range(max(1, int(d*2/.6))):
                g.add(C.brick((cx+q*(w-.02), y-d+(u+.5)*2*d/max(1, int(d*2/.6)), zz), (.12, d/max(1, int(d*2/.6))*1.02, h/n*.52), .12), cols[rr.randrange(4)], .02)
    if teeth:
        m = max(2, int(2*w/.78))
        for i in range(m+1):
            g.add(C.brick((x0+.22+(2*w-.44)*i/m, y-d+.18, z+h+.20), (.25, .18, .26), .13), cols[(i*2) % 4], .03)
    if gate:
        gx, gw, gh = gate
        g.cut(C.brick((gx, y-d, z+gh*.35), (gw, .55, gh*.65), gw*.92), None, .03)
        g.cut(C.brick((gx, y-d, z+gh*.2), (gw, .55, gh*.4), .1), None, .03)
        for k in range(9):                                       # 홍예돌
            a = pi*k/8
            g.add(C.brick((gx+(gw+.13)*math.cos(a), y-d-.05, z+gh-gw+(gw+.13)*math.sin(a)), (.17, .14, .16), .10, (0, -a, 0)), cols[2] if k % 2 else '#e4d8c4', .02)
        g.add(C.brick((gx, y-d+.42, z+gh*.42), (gw*.94, .08, gh*.5), .10), '#8d5533', .02)
        for q in (-.5, 0, .5):
            g.dab(C.cap((gx+q*gw, y-d+.33, z), (gx+q*gw, y-d+.33, z+gh), .025), '#5f3a25', .01)
        for q in (-1, 1):
            g.add(C.ell((gx+q*.12, y-d+.30, z+gh*.42), .07), '#f0c04a', .01)
    return g.bake(.040, STONE())


def pagoda(x, y, z, n=3, r=1.2, h=1.0, c=('#d6c8b4', '#c2b29d', '#e4d8c6'), taper=.80, base=1.0, tip=True):
    """돌탑."""
    g = C(.03, .012, n)
    zz = 0
    for k, q in ((1.30*base, .26), (1.08*base, .24)):
        g.add(C.brick((0, 0, zz+q/2), (r*k, r*k, q/2+.03), .12), c[1])
        zz += q
    if base > .9:
        g.add(C.brick((0, 0, zz+.24), (r*.86, r*.86, .26), .10), c[0], .02)
        zz += .46
        g.add(C.brick((0, 0, zz+.06), (r*1.02, r*1.02, .10), .09), c[2], .02)
        zz += .14
    q = r
    for k in range(n):
        H = h*(.62 if k else .95)*taper**(k*.5)
        g.add(C.brick((0, 0, zz+H/2), (q*.62, q*.62, H/2+.04), .10), c[0], .02)
        for u in (-1, 1):
            g.add(C.cap((u*q*.56, -q*.60, zz), (u*q*.56, -q*.60, zz+H), .07), c[2], .02)
        zz += H
        g.add(C.brick((0, 0, zz+.07), (q*.80, q*.80, .10), .08), c[1], .02)

        def eave(p, q=q, zz=zz):                                 # 살짝 들린 지붕돌
            a = np.maximum(np.abs(p[..., 0]), np.abs(p[..., 1]))/q
            b = np.minimum(np.abs(p[..., 0]), np.abs(p[..., 1]))/q
            t = zz+.17+.13*np.clip(a, 0, 1.2)**2*np.clip(b, 0, 1.2)**2+.24*np.clip(1-a, 0, 1)**1.2
            e = np.maximum((p[..., 2]-t)*.8, (zz+.10-p[..., 2]+.10*np.clip(a*b, 0, 1.3)*-1)*.8)
            v = np.maximum(np.abs(p[..., 0])-q, np.abs(p[..., 1])-q)
            return np.sqrt(np.maximum(e+.05, 0)**2+np.maximum(v+.05, 0)**2)+np.minimum(np.maximum(e, v)+.05, 0)-.05
        g._add(eave, (-q-.05, -q-.05, zz), (q+.05, q+.05, zz+.55), c[2], .03)
        zz += .36
        q *= taper
    if tip:
        g.add(C.brick((0, 0, zz+.06), (q*.42, q*.42, .13), .07), c[1], .02)
        g.add(C.spun((0, 0, zz+.14), [(0, .20), (.10, .22), (.22, .12), (.34, .16), (.48, .08), (.62, .04)]), c[0], .03)
    put(g.bake(.036, STONE()), x, y, z)
    return z+zz


def buddha(x, y, z, s=1.0, c='#7fb09a', dark=None, seat=True, halo=None, rz=0.0):
    """가부좌를 튼 통통한 부처."""
    g = C(.09, .012, 3)
    l = lin(c)
    dk = tuple(l*.62) if dark is None else dark
    lt = tuple(np.minimum(1, l*1.18))
    zz = 0
    if seat:                                                     # 연꽃 자리
        g.add(C.spun((0, 0, 0), [(0, 1.32), (.18, 1.36), (.34, 1.15), (.55, 1.30), (.70, 1.18)]), c)
        for k in range(14):
            a = 2*pi*k/14
            g.add(C.ell((1.24*math.cos(a), 1.24*math.sin(a), .42), (.24, .13, .30), (0, 0, a+pi/2)), lt, .03)
        zz = .62
    g.add(C.ell((0, .05, zz+.34), (1.18, .82, .38)), c)            # 무릎
    for q in (-1, 1):
        g.add(C.ell((q*.74, -.18, zz+.30), (.48, .52, .30)), c)
        g.add(C.rope([(q*.56, .05, zz+1.42), (q*.86, -.12, zz+.96), (q*.52, -.58, zz+.66), (q*.16, -.68, zz+.62)], [.27, .25, .20, .15]), c)
    g.add(C.ell((0, .10, zz+.98), (.66, .50, .70)), c)
    g.add(C.ell((0, -.62, zz+.62), (.22, .15, .10)), lt, .04)
    g.dab(C.rope([(-.42, -.36, zz+1.42), (-.10, -.56, zz+1.02), (.30, -.52, zz+.80)], .045), dk, .03)
    g.dab(C.rope([(.40, -.36, zz+1.44), (.10, -.54, zz+1.12), (-.06, -.56, zz+.96)], .045), dk, .03)
    g.add(C.cap((0, .05, zz+1.5), (0, .02, zz+1.75), .22), c)
    hz = zz+2.10
    g.add(C.ell((0, 0, hz), (.50, .48, .54)), lt, .05)
    g.add(C.ell((0, .07, hz+.22), (.54, .50, .42)), dk, .02)
    g.add(C.ell((0, .08, hz+.64), (.24, .24, .20)), dk, .06)
    for q in (-1, 1):
        g.add(C.ell((q*.50, .02, hz-.08), (.08, .11, .26)), lt, .03)
        g.dab(C.rope([(q*.27, -.46, hz-.02), (q*.17, -.49, hz-.055), (q*.08, -.49, hz-.02)], .026), dk, .008)
        g.dab(C.ell((q*.28, -.42, hz-.16), (.09, .10, .055)), tuple(np.clip(l*.5+lin('#ff9f8a')*.5, 0, 1)), .03)
    g.dab(C.rope([(-.09, -.50, hz-.21), (0, -.50, hz-.245), (.09, -.50, hz-.21)], .024), dk, .008)
    g.add(C.ell((0, -.48, hz-.09), (.055, .06, .07)), lt, .03)
    g.dab(C.ell((0, -.48, hz+.09), .042), '#fff1c4', .006)
    o = nod(g.bake(.034, glaze('statue', .32, .5, .12, bump=.12, bscale=6)), hz-.35, .42, .2)
    put(o, x, y, z, rz, s)
    if halo:
        f = C(.02, .006, 2)
        f.add(C.hoop((0, .40, hz+.05), 1.02, .11, (pi/2, 0, 0)), halo, .02)
        for k in range(20):
            a = 2*pi*k/20
            f.add(C.ell((1.16*math.cos(a), .40, hz+.05+1.16*math.sin(a)), (.10, .07, .10)), halo, .02)
        put(f.bake(.034, TOY()), x, y, z, rz, s)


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


def ship(x, y, z, s=1.0, rz=0.0, sail='#e8953e', hull='#a8683f'):
    """황포돛배. 바람을 안고 부푼 네모 돛 두 폭에 대나무 활대를 댔다."""
    g = C(.05, .008, 3)

    def cup(p):
        q = np.stack([p[..., 0]/1.15, p[..., 1]/.44, (p[..., 2]-.40)/.46], -1)
        e = (_n(q)-1)*.42
        return np.maximum(e, p[..., 2]-.40-.16*(p[..., 0]/1.1)**2)
    g._add(cup, (-1.25, -.5, -.1), (1.25, .5, .75), hull)
    g.cut(C.ell((0, 0, .52), (.92, .31, .24)), '#7d4a2c', .03)
    for q in (-1, 1):
        g.dab(C.rope([(-1.1, q*.18, .50), (-.5, q*.42, .34), (.5, q*.42, .34), (1.1, q*.18, .50)], .05), '#f0d09a', .012)
    f, z0, dark = C(.02, .004, 5), .70, lin('#8a4a26')
    for u, H, w in ((-.56, 1.85, .43), (.42, 2.35, .56)):
        f.add(C.cap((u, .10, .3), (u, .10, H+.26), .06, .045), '#7d4a2c')
        f.add(C.ell((u, .10, H+.32), .08), '#ffc52e', .01)
        half = lambda t, w=w: w*(1.04-.20*t)

        def cloth(p, u=u, H=H, w=w):
            t = (p[..., 2]-z0)/(H-z0)
            hw = w*(1.04-.20*np.clip(t, 0, 1))
            e = np.clip((p[..., 0]-u)/hw, -1.1, 1.1)
            bow = .30*np.sin(pi*np.clip(t*.92+.04, 0, 1))*(1-.62*e*e)
            qx, qz = np.abs(p[..., 0]-u)-hw+.12, np.abs(t-.5)*(H-z0)-(H-z0)/2+.12
            q = np.sqrt(np.maximum(qx, 0)**2+np.maximum(qz, 0)**2)+np.minimum(np.maximum(qx, qz), 0)-.12
            d = (np.abs(p[..., 1]+bow)-.055)*.75
            return np.sqrt(np.maximum(d+.04, 0)**2+np.maximum(q+.04, 0)**2)+np.minimum(np.maximum(d, q)+.04, 0)-.04
        f._add(cloth, (u-w-.12, -.48, z0-.12), (u+w+.12, .16, H+.12), sail if u > 0 else tuple(np.minimum(1, lin(sail)*1.30)), .01)
        for j in range(5):                                       # 활대
            t = .02+.24*j
            bow = .30*math.sin(pi*min(1, t*.92+.04))
            f.add(C.rope([(u+half(t)*1.03*e, -bow*(1-.62*e*e)-.055, z0+(H-z0)*t) for e in LIN(-1, 1, 9)], .036), dark, .012)
    for o in (g.bake(.030, TOY()), f.bake(.028, TOY())):
        put(o, x, y, z, rz, s)


def wallway(P, z, h, d=.55, seed=2, teeth=True, cols=('#c4b49e', '#b0a08c', '#d5c7b2', '#a29280'), row=.46, step=.60):
    """굽이도는 성벽. P는 벽 가운데를 지나는 점들이고 나아가는 쪽의 오른편이 바깥이다. z에 땅 높이 함수를 주면 언덕을 타고 오른다."""
    rr = random.Random(seed)
    base_ = z if callable(z) else lambda x, y: z
    P = np.array(P, float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n, rows = max(2, int(round(L[-1]/step))), max(1, int(round(h/row)))

    def on_(u):
        a, b = (np.array([np.interp(v, L, P[:, k]) for k in (0, 1)]) for v in (max(0, u-.12), min(L[-1], u+.12)))
        t = math.atan2(*(b-a)[::-1])
        return np.array([np.interp(u, L, P[:, k]) for k in (0, 1)]), t, np.array((math.sin(t), -math.cos(t)))
    g = C(.035, .014, seed)
    w = L[-1]/n
    for i in range(n):
        c, t, e = on_((i+.5)*w)
        z0 = base_(*c)
        g.add(C.brick((*c, z0+h/2), (w/2+.10, d-.08, h/2), .14, (0, 0, t)), cols[1])
        g.add(C.brick((*c, z0+h+.01), (w/2+.10, d-.16, .05), .04, (0, 0, t)), '#dccdb6', .02)
        for j in range(rows):
            c, t, e = on_((i+.5+(.25 if j % 2 else -.25))*w)
            for q in (1, -1):
                if q*(e[0]*.25-e[1]) > .05:                      # 보이는 쪽에만 돌을 박는다
                    g.add(C.brick((*(c+q*e*(d-.02)), base_(*c)+h*(j+.5)/rows), (w*.5, .14, h/rows*.52), .13, (0, 0, t)), cols[rr.randrange(4)], .02)
    if teeth:
        m = max(2, int(round(L[-1]/.74)))
        for i in range(m):
            c, t, e = on_((i+.5)*L[-1]/m)
            g.add(C.brick((*(c+e*(d-.18)), base_(*c)+h+.20), (.24, .17, .26), .13, (0, 0, t)), cols[(i*2) % 4], .03)
    return g.bake(.040, STONE())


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


def chapel(x, y, z, s=1.0, rz=0.0, c='#fff8ea', roof='#7f8fa6', door='#8d5533'):
    """잔디 위의 조그만 경당."""
    g = C(.03, .008, 3)
    g.add(C.brick((0, 0, .12), (.72, .72, .12), .08), '#d6c8b4')
    g.add(C.brick((0, 0, .72), (.56, .56, .60), .14), c, .02)
    g.add(C.spun((0, 0, 1.24), [(0, .92), (.10, .90), (.42, .46), (.84, .07)], 4, .45, pi/4), roof, .02)
    g.add(C.brick((0, -.56, .58), (.22, .08, .42), .21), door, .012)
    g.dab(C.brick((0, -.64, .60), (.14, .08, .33), .13), '#ffd985', .01)
    g.add(C.cap((0, 0, 2.0), (0, 0, 2.62), .065), '#f0c04a', .01)
    g.add(C.cap((-.20, 0, 2.40), (.20, 0, 2.40), .065), '#f0c04a', .01)
    put(g.bake(.030, TOY()), x, y, z, rz, s)


def _n(v):
    return np.sqrt((v*v).sum(-1))


def yacht(pts, seed=1):
    """흰 돛단배들. (x, y, 크기, 돛 색)"""
    for x, y, s, c in pts:
        g = C(.04, .004, 3)
        g.add(C.ell((0, 0, .16), (.66, .26, .21)), '#fff8ee')
        g.dab(C.brick((0, 0, .10), (.75, .3, .06), .03), '#d9606a', .012)
        g.add(C.cap((0, .04, .2), (0, .04, 1.95), .045, .035), '#c98a55', .02)
        for q, w, H in ((-1, .46, 1.18), (1, .62, 1.48)):

            def cloth(p, q=q, w=w, H=H):
                u, t = q*p[..., 0]-.07, (p[..., 2]-.36)/H
                bow = .13*np.sin(pi*np.clip(t, 0, 1))*np.clip(1-u/w, 0, 1)
                e = np.maximum.reduce([-u, (u-w*(1-np.clip(t, -.2, 1.2)**1.3*np.sign(t)))*.88, .36-p[..., 2], p[..., 2]-.36-H])
                d = (np.abs(p[..., 1]+bow)-.05)*.85
                return np.sqrt(np.maximum(d+.04, 0)**2+np.maximum(e+.04, 0)**2)+np.minimum(np.maximum(d, e)+.04, 0)-.04
            g._add(cloth, (min(q*.03, q*(w+.12)), -.25, .30), (max(q*.03, q*(w+.12)), .12, .42+H), c if q > 0 else tuple(np.minimum(1, lin(c)*.90)), .01)
        put(g.bake(.026, TOY()), x, y, .02, 0, s)


def buoys(pts):
    g = C(.02, 0, 1)
    for i, (x, y) in enumerate(pts):
        g.add(C.ell((x, y, .10), .13), ('#ff5f4a', '#ffd04a', '#fff6e6')[i % 3])
        if i:
            a = pts[i-1]
            g.add(C.cap((*a, .05), (x, y, .05), .03), '#fff6e6', .02)
    g.bake(.026, TOY())


def flock(pts, s=1.0):
    """날아가는 흰 새. (x, y, z)"""
    g = C(.05, .003, 2)
    for x, y, z in pts:
        g.add(C.ell((x, y, z), (.12*s, .22*s, .10*s)), '#fffdf6')
        for q in (-1, 1):
            g.add(C.rope([(x, y, z+.02), (x+q*.26*s, y+.03, z+.16*s), (x+q*.52*s, y+.06, z+.05*s)], [.09*s, .08*s, .035*s]), '#fffdf6')
        g.add(C.ell((x, y-.24*s, z-.01), (.05*s, .08*s, .04*s)), '#ffa53d', .01)
    g.bake(.028, TOY())


def crane_bird(x, y, z, s=1.0, rz=0.0, fly=False, red=True):
    """목이 긴 흰 새."""
    g = C(.05, .004, 2)
    for q in (-1, 1):
        g.add(C.cap((q*.08, .02, 0), (q*.08, 0, .62), .035), '#5a4a48')
    g.add(C.ell((0, .06, .84), (.23, .36, .24)), '#fffaf2', .04)
    g.add(C.ell((0, .40, .84), (.14, .16, .12)), '#3d4350', .06)
    g.add(C.rope([(0, -.20, .95), (0, -.38, 1.18), (0, -.28, 1.45), (0, -.36, 1.60)], [.11, .08, .07, .10]), '#fffaf2', .04)
    g.dab(C.ell((0, -.30, 1.32), (.10, .12, .15)), '#3d4350', .02)
    if red:
        g.dab(C.ell((0, -.36, 1.71), (.09, .09, .05)), '#e8503a', .01)
    g.add(C.cap((0, -.44, 1.59), (0, -.66, 1.54), .04, .018), '#e8a03a', .01)
    if fly:
        for q in (-1, 1):
            g.add(C.rope([(q*.12, .05, .98), (q*.55, .08, 1.30), (q*.95, .16, 1.38)], [.17, .16, .07]), '#fffaf2', .05)
            g.dab(C.ell((q*.98, .16, 1.38), (.20, .16, .10)), '#3d4350', .02)
    put(g.bake(.026, TOY()), x, y, z, rz, s)


def lighthouse(x, y, z, h=4.0, r=.62, c='#d9443a', trim_='#fff3e0', bands=False):
    g = C(.04, .008, 4)
    g.add(C.spun((0, 0, 0), [(0, r*1.45), (.22, r*1.42), (.32, r*1.12), (h*.5, r*.92), (h*.72, r*.80), (h*.76, r*1.12), (h*.82, r*1.12)]), c)
    g.add(C.hoop((0, 0, h*.80), r*1.12, .09), trim_, .03)
    if bands:
        g.dab(C.spun((0, 0, h*.30), [(0, r*2), (h*.16, r*2)]), trim_, .02)
    for k in range(8):
        a = 2*pi*k/8+.2
        g.add(C.cap((r*1.10*math.cos(a), r*1.10*math.sin(a), h*.82), (r*1.10*math.cos(a), r*1.10*math.sin(a), h*.82+.30), .05), trim_, .02)
    g.add(C.hoop((0, 0, h*.82+.32), r*1.10, .055), trim_, .02)
    g.add(C.spun((0, 0, h*.82), [(0, r*.62), (h*.12, r*.62)]), '#ffe08a', .02)
    g.add(C.spun((0, 0, h*.935), [(0, r*.86), (.10, r*.84), (.32, r*.40), (.48, r*.12)]), c, .02)
    g.add(C.ell((0, 0, h*.935+.56), .11), '#ffd04a', .01)
    g.add(C.brick((0, -r*1.18, .55), (.24, .10, .40), .20), '#7d4a2c', .02)
    for t in (.40, .58):
        g.add(C.brick((0, -r*(1.12-.35*t), h*t), (.13, .08, .18), .11), trim_, .015)
        g.dab(C.brick((0, -r*(1.12-.35*t)-.06, h*t), (.08, .08, .12), .07), '#5fb0dc', .012)
    put(g.bake(.034, TOY()), x, y, z)


def beamway(P, w=.42, c='#d9cbb8', rail='#fff3e0', posts=0, z0=0.0, planks=False, h=.36):
    """휘어진 길판. P는 (x, y, z). posts 간격마다 기둥을 내린다."""
    P = [np.array(p, float) for p in P]
    g = C(.03, .008, 2)
    L = [0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1]+float(np.linalg.norm(b-a)))

    def on(s):
        i = max(0, min(len(P)-2, int(np.searchsorted(L, s))-1))
        q = (s-L[i])/max(1e-6, L[i+1]-L[i])
        p = P[i]+(P[i+1]-P[i])*q
        t = P[i+1]-P[i]
        n = np.array((-t[1], t[0], 0))/max(1e-6, math.hypot(t[0], t[1]))
        return p, n
    m = max(2, int(L[-1]/(.27 if planks else .36)))
    for i in range(m+1):
        p, n = on(L[-1]*i/m)
        a = math.atan2(n[1], n[0])
        g.add(C.brick(p, (w, .15 if planks else .24, .085), .07, (0, 0, a)), c if not planks or i % 2 else tuple(lin(c)*.82), .015 if planks else .06)
    for q in (-1, 1):
        if rail:
            g.add(C.rope([tuple(on(L[-1]*i/24)[0]+on(L[-1]*i/24)[1]*w*.94*q+np.array((0, 0, h))) for i in range(25)], .062), rail, .02)
            k = max(2, int(L[-1]/.62))
            for i in range(k+1):
                p, n = on(L[-1]*i/k)
                e = p+n*w*.94*q
                g.add(C.cap(tuple(e), tuple(e+np.array((0, 0, h+.04))), .065), rail, .02)
        if posts:
            k = max(1, int(L[-1]/posts))
            for i in range(k+1):
                p, n = on(L[-1]*(i+.5)/(k+1))
                e = p+n*w*.72*q
                g.add(C.cap((e[0], e[1], z0), (e[0], e[1], e[2]), .105), tuple(lin(c)*.8), .03)
    g.bake(.034, WOOD() if planks else TOY())


# ------------------------------------------------------------------ 건물
def block(cx, cy, z, w, d, h, wall='#d98a5c', trim_='#fff3e0', floors=3, cols=4, win='#ffdf94', roof=None, seed=2, r=.24, side=True, door=True, arch=False, lit=.6, frame=True, bake=True, g=None, band=True):
    """모서리가 둥근 서양식 건물."""
    rr = random.Random(seed)
    g = g or C(.03, .010, seed)
    g.add(C.brick((cx, cy, z+h/2), (w, d, h/2), r), wall)
    fh = (h-.25)/floors
    faces = [(0, w, cols)]
    if side:
        faces += [(1, d, max(1, int(round(cols*d/w)))), ]
    for q, L, m in faces:
        for f in range(floors):
            for i in range(m):
                t = -L+2*L*(i+.5)/m
                zz = z+.16+fh*(f+.52)
                if q == 0 and door and f == 0 and abs(t) < L/m*1.05 and m % 2 == 1:
                    continue
                hw, hh = L/m*.56, fh*.31
                p = (cx+t, cy-d, zz) if q == 0 else (cx+w, cy+t, zz)
                H = (hw, .075, hh) if q == 0 else (.075, hw, hh)
                e = (hw*.70, .10, hh*.72) if q == 0 else (.10, hw*.70, hh*.72)
                k = min(hw, hh)*(.95 if arch else .55)
                if frame:
                    g.add(C.brick(p, H, k), trim_, .015)
                o = (p[0], p[1]-.06, p[2]) if q == 0 else (p[0]+.06, p[1], p[2])
                g.dab(C.brick(o, e, k*.8), win if rr.random() < lit else '#79b8d8', .012)
    if door:
        dh = min(fh*.86, 1.0)
        g.add(C.brick((cx, cy-d-.03, z+dh*.5), (min(.42, w*.26), .11, dh*.55), .16), trim_, .02)
        g.dab(C.brick((cx, cy-d-.12, z+dh*.48), (min(.32, w*.20), .10, dh*.44), .12), '#8d5533' if win == '#ffdf94' else win, .012)
        g.add(C.ell((cx+.14, cy-d-.16, z+dh*.46), .04), '#ffd04a', .005)
    if band:
        g.add(C.brick((cx, cy, z+h), (w+.09, d+.09, .13), .12), trim_, .03)
    if roof:
        g.add(C.brick((cx, cy, z+h+.10), (w-.10, d-.10, .08), .07), roof, .02)
    return g.bake(.036, TOY(), warp=belly(cx, cy, z, h, .035, 0, -.02)) if bake else g


def gable(cx, cy, z, w, d, h, c='#4d8f86', trim_='#f4ead8', over=.22, axis='x', g=None, k=.02):
    """도톰한 맞배지붕. axis는 용마루 방향."""
    own = g is None
    g = g or C(.04, .010, 4)
    n = max(4, int(((w if axis == 'x' else d)+over)*2/.34))
    L, Dp = ((w+over, d+over) if axis == 'x' else (d+over, w+over))

    def P(u, v, q):
        return (cx+u, cy+v, q) if axis == 'x' else (cx-v, cy+u, q)

    def body(p):
        u, v = (p[..., 0]-cx, p[..., 1]-cy) if axis == 'x' else (p[..., 1]-cy, p[..., 0]-cx)
        t = z+h*(1-np.abs(v)/Dp)
        e = np.maximum((p[..., 2]-t)*.75, (z-.12-p[..., 2]))
        q = np.maximum(np.abs(u)-L, np.abs(v)-Dp)
        return np.sqrt(np.maximum(e+.1, 0)**2+np.maximum(q+.1, 0)**2)+np.minimum(np.maximum(e, q)+.1, 0)-.1
    R = max(L, Dp)
    g._add(body, (cx-R, cy-R, z-.15), (cx+R, cy+R, z+h+.1), tuple(lin(c)*.8), k)
    for i in range(n+1):
        u = -L+.12+(2*L-.24)*i/n
        for q in (-1, 1):
            g.add(C.cap(P(u, 0, z+h-.02), P(u, q*(Dp+.02), z-.02), .13, .15), c if i % 2 else tuple(np.minimum(1, lin(c)*1.18)), .04)
    g.add(C.cap(P(-L-.02, 0, z+h+.10), P(L+.02, 0, z+h+.10), .15), trim_, .03)
    if own:
        g.bake(.036, glaze('roof', .28, .7, .08, bump=.07, bscale=6))


def glasshouse(cx, cy, z, w, d, h, c='#8ed4d8', rib='#fff8ee', n=6, axis='y', arch=1.0):
    """비눗방울 같은 유리 온실(둥근 천장)."""
    g = C(.03, .006, 3)
    L, R = (d, w) if axis == 'y' else (w, d)

    def P(u, v, q):
        return (cx+v, cy+u, q) if axis == 'y' else (cx+u, cy+v, q)

    def body(p):
        u, v = (p[..., 1]-cy, p[..., 0]-cx) if axis == 'y' else (p[..., 0]-cx, p[..., 1]-cy)
        q = np.sqrt((v/R)**2+(np.maximum(p[..., 2]-z-h*.35, 0)/(h*.65))**2)
        e = (q-1)*min(R, h*.65)*.9
        k = np.maximum(np.abs(u)-L, z-p[..., 2])
        return np.sqrt(np.maximum(e+.15, 0)**2+np.maximum(k+.15, 0)**2)+np.minimum(np.maximum(e, k)+.15, 0)-.15
    m = max(w, d)+.1
    g._add(body, (cx-m, cy-m, z), (cx+m, cy+m, z+h+.1), c, .02)
    for i in range(n+1):
        u = -L+2*L*i/n
        A = [P(u, -R*1.01, z)]+[P(u, -R*1.01*math.cos(a), z+h*.35+h*.66*math.sin(a)) for a in LIN(0, pi, 15)]+[P(u, R*1.01, z)]
        g.add(C.rope(A, .085), rib, .015)
    for a in LIN(0, pi, 7):
        g.add(C.cap(P(-L, -R*1.01*math.cos(a), z+h*.35+h*.66*math.sin(a)), P(L, -R*1.01*math.cos(a), z+h*.35+h*.66*math.sin(a)), .06), rib, .015)
    g.add(C.brick((cx, cy, z+.06), (w+.12, d+.12, .12), .10), '#d9cbb8', .02)
    g.bake(.036, GLASS())
    return P


def stadium(cx, cy, z, rx, ry, h, out='#e4dccb', seats=('#3f7fc8', '#5b9be0'), track=None, roof='#fff8ee', lights=4, rib=22):
    """오목한 찻잔 같은 경기장."""
    g = C(.05, .010, 3)

    def sh(p):
        a = np.sqrt(((p[..., 0]-cx)/rx)**2.0+((p[..., 1]-cy)/ry)**2.0)
        t = np.clip((p[..., 2]-z)/h, 0, 1)
        m = min(rx, ry)
        e = np.maximum((a-(.92+.10*t))*m, -(a-(.56+.34*t))*m)
        v = np.maximum(z-p[..., 2], p[..., 2]-z-h)
        return np.sqrt(np.maximum(e+.1, 0)**2+np.maximum(v+.1, 0)**2)+np.minimum(np.maximum(e, v)+.1, 0)-.1
    g._add(sh, (cx-rx*1.05, cy-ry*1.05, z), (cx+rx*1.05, cy+ry*1.05, z+h), out)
    for j in range(5):                                           # 층층 관람석
        t = (j+.6)/5.4
        g.add(C.hoop((cx, cy, z+h*t), rx*(.565+.34*t), .10, squash=ry/rx), seats[j % 2], .03)
    for i in range(rib):
        a = 2*pi*i/rib
        x, y = math.cos(a), math.sin(a)
        g.add(C.cap((cx+rx*.955*x, cy+ry*.955*y, z), (cx+rx*1.035*x, cy+ry*1.035*y, z+h), .10), '#fff8ee', .03)
        if math.sin(a) < .3:
            b = a+pi/rib
            g.add(C.brick((cx+rx*.975*math.cos(b), cy+ry*.975*math.sin(b), z+h*.42), (rx*.075, .09, h*.17), .08, (0, 0, math.atan2(ry*math.sin(b), rx*math.cos(b))+pi/2)), '#ffdf94', .02)
    g.add(C.hoop((cx, cy, z+h), rx*.985, .15, squash=ry/rx), roof, .03)
    g.bake(.040, TOY())
    f = C(.02, .004, 2)
    f.add(C.ell((cx, cy, z+.10), (rx*.60, ry*.60, .10)), track or '#5fae4f')
    if track:
        f.dab(C.ell((cx, cy, z+.14), (rx*.47, ry*.45, .2)), '#5fae4f', .02)
    for i in range(7):
        x = -rx*.36+rx*.72*i/6
        if i % 2:
            f.dab(C.brick((cx+x, cy, z+.2), (rx*.06, ry*.33, .2), .02), '#74c25f', .02)
    f.dab(C.hoop((cx, cy, z+.2), min(rx, ry)*.16, .035), '#ffffff', .01)
    f.dab(C.cap((cx, cy-ry*.35, z+.2), (cx, cy+ry*.35, z+.2), .03), '#ffffff', .01)
    for q in (-1, 1):
        f.add(C.rope([(cx+q*rx*.38, cy-.22, z+.18), (cx+q*rx*.38, cy-.22, z+.46), (cx+q*rx*.38, cy+.22, z+.46), (cx+q*rx*.38, cy+.22, z+.18)], .04), '#ffffff', .01)
    f.bake(.032, TOY())
    if lights:
        l = C(.03, .004, 5)
        for k in range(lights):
            a = pi/4+2*pi*k/lights
            x, y = cx+rx*1.06*math.cos(a), cy+ry*1.06*math.sin(a)
            l.add(C.cap((x, y, z+h*.6), (x, y, z+h+1.35), .085, .07), '#d5d0dc')
            l.add(C.brick((x, y-.05, z+h+1.50), (.36, .10, .22), .10), '#d5d0dc', .03)
            for u in (-.18, 0, .18):
                for v in (-.09, .09):
                    l.add(C.ell((x+u, y-.15, z+h+1.50+v), .075), '#fff0a8', .005)
        l.bake(.032, TOY())


def person(x, y, z, s=1.0, k=0, rz=0.0):
    """색이 다른 구경꾼."""
    P = (('#e8604c', '#fff3dc', '#ffd25c', '#5b3a2a'), ('#4f94d0', '#ffd25c', '#ff7f62', '#3a2a24'), ('#5fae6a', '#ff9db5', '#fff3dc', '#6a4530'), ('#b07fcf', '#fff3dc', '#7fd0c4', '#3a2a24'))[k % 4]
    doll(x, y, z, s, *P, rz, (1, 0, -1, 2)[k % 4], k+1)


def animal(x, y, z, s=1.0, rz=0.0, c='#c98a4a', belly_='#f3d9a4', horn=False, spots=False, neck=.0, down=False):
    """네 발 짐승(소, 사슴). 머리는 -X."""
    g = C(.10, .006, 3)
    g.add(C.ell((0, 0, .78), (.70, .40, .42)), c)
    for u in (-.42, .44):
        for q in (-1, 1):
            g.add(C.cap((u, q*.22, .62), (u, q*.22, .10), .135, .11), c, .06)
            g.dab(C.ell((u, q*.22, .05), (.16, .16, .11)), '#6a4a3a', .02)
    hx, hz = (-.98, 1.10+neck) if not down else (-1.10, .42)
    g.add(C.cap((-.55, 0, .92), (hx+.12, 0, hz), .27, .20), c, .10)
    g.add(C.ell((hx, 0, hz), (.34, .27, .27)), c, .06)
    g.add(C.ell((hx-.26, 0, hz-.07), (.17, .20, .16)), belly_, .04)
    for q in (-1, 1):
        g.add(C.ell((hx+.16, q*.32, hz+.10), (.09, .17, .08), (q*.3, 0, 0)), c, .03)
        if horn:
            g.add(C.rope([(hx+.10, q*.16, hz+.22), (hx+.06, q*.28, hz+.40), (hx, q*.26, hz+.52)], [.06, .05, .03]), '#f3e6cc', .02)
        g.dab(C.ell((hx-.40, q*.08, hz-.06), (.05, .035, .035)), '#6a4a3a', .008)
    if spots:
        for i in range(9):
            g.dab(C.ell((-.45+.13*i, -.36 if i % 2 else -.26, .92+.10*math.sin(i*2)), (.06, .12, .06)), '#fff3dc', .012)
    g.add(C.rope([(.66, 0, .95), (.86, 0, .80), (.88, 0, .52)], [.06, .05, .08]), c if not spots else '#fff3dc', .03)
    a = g.bake(.030, TOY())
    b = bead([(hx-.20, -.20, hz+.07), (hx-.20, .20, hz+.07)], .048)
    for o in (a, b):
        put(o, x, y, z, rz, s)


# ------------------------------------------------------------------ 길가 소품
def bench(x, y, z, s=1.0, rz=0.0):
    g = C(.03, .006, 2)
    for i in range(3):
        g.add(C.cap((-.62, -.16+.16*i, .36), (.62, -.16+.16*i, .36), .075), '#c0703f')
        g.add(C.cap((-.62, .24, .50+.15*i), (.62, .24, .50+.15*i), .070), '#d58a52')
    for q in (-1, 1):
        g.add(C.rope([(q*.5, -.18, 0), (q*.5, -.18, .32), (q*.5, .22, .34), (q*.5, .26, .86)], .06), '#5a6a72', .02)
        g.add(C.cap((q*.5, .24, 0), (q*.5, .22, .36), .06), '#5a6a72', .02)
    put(g.bake(.028, WOOD()), x, y, z, rz, s)


def parasol(x, y, z, s=1.0, c=('#e8604c', '#fff3dc'), table=True):
    g = C(.02, .005, 2)
    g.add(C.cap((0, 0, 0), (0, 0, 1.55), .055), '#fff3dc')
    for k in range(8):
        a = 2*pi*k/8
        g.add(C.rope([(0, 0, 1.68), (.40*math.cos(a), .40*math.sin(a), 1.56), (.74*math.cos(a), .74*math.sin(a), 1.24)], [.12, .235, .22]), c[k % 2], .02)
    g.add(C.ell((0, 0, 1.80), .09), c[0], .01)
    if table:
        g.add(C.spun((0, 0, .46), [(0, .42), (.09, .42)]), '#f3e6cc', .02)
        for a in (-2.4, -.7, 1.2):
            g.add(C.spun((.74*math.cos(a), .74*math.sin(a), 0), [(0, .13), (.26, .13), (.30, .21), (.36, .20)]), c[0], .02)
    put(g.bake(.030, TOY()), x, y, z, 0, s)


def lamp(pts, h=1.5):
    g = C(.02, .004, 2)
    for x, y, z in pts:
        g.add(C.spun((x, y, z), [(0, .16), (.14, .13), (.22, .065), (h, .055)]), '#54636c')
        g.add(C.ell((x, y, z+h+.16), (.19, .19, .21)), '#ffe08a', .01)
        g.add(C.ell((x, y, z+h+.38), (.15, .15, .07)), '#54636c', .02)
    g.bake(.028, TOY())


def flags(pts, cols=('#e8604c', '#4f94d0', '#ffd04a'), h=2.0):
    g = C(.03, .005, 2)
    for i, (x, y, z) in enumerate(pts):
        g.add(C.cap((x, y, z), (x, y, z+h), .055, .045), '#fff3dc')
        g.add(C.ell((x, y, z+h+.05), .085), '#ffd04a', .01)
        for k in range(4):
            t = k/3
            g.add(C.ell((x+.16+.60*t, y-.04+.07*math.sin(k*1.8), z+h-.30-.05*t), (.17, .06, .235-.03*t)), cols[i % len(cols)], .05)
    g.bake(.028, TOY())


def taegeuk(x, y, z, h=2.1, s=1.0):
    """태극기."""
    g = C(.03, .004, 2)
    g.add(C.cap((0, 0, 0), (0, 0, h), .055, .045), '#d5c7b2')
    g.add(C.ell((0, 0, h+.06), .09), '#ffd04a', .01)
    c = (.62, -.02, h-.42)
    g.add(C.brick(c, (.56, .065, .36), .06), '#fffdf6', .02)
    g.dab(C.ell((c[0], c[1]-.06, c[2]), (.17, .09, .17)), '#d8383a', .008)
    g.dab(C.ell((c[0], c[1]-.06, c[2]-.095), (.165, .09, .085)), '#2a5cae', .008)
    g.dab(C.ell((c[0]-.08, c[1]-.06, c[2]+.005), (.085, .09, .085)), '#d8383a', .006)
    g.dab(C.ell((c[0]+.08, c[1]-.06, c[2]-.005), (.085, .09, .085)), '#2a5cae', .006)
    for q in (-1, 1):
        for w in (-1, 1):
            for k in range(3):
                g.dab(C.brick((c[0]+q*(.35+.045*(k-1)), c[1]-.06, c[2]+w*(.21+.030*(k-1)*-1)), (.014, .09, .07), .006, (0, q*w*.95, 0)), '#2c2a30', .006)
    put(g.bake(.022, TOY()), x, y, z, 0, s)


def cart(x, y, z, s=1.0, rz=0.0, c=('#ff8a3a', '#fff3dc'), goods=('#ff8a3a', '#ffc247', '#e8503a')):
    """파라솔 단 손수레."""
    g = C(.03, .006, 3)
    g.add(C.brick((0, 0, .55), (.62, .38, .20), .10), '#c0703f')
    for q in (-1, 1):
        g.add(C.hoop((q*.40, -.42, .30), .24, .065, (pi/2, 0, 0)), '#6a4a3a', .01)
        g.add(C.ell((q*.40, -.42, .30), .08), '#ffd04a', .01)
    g.add(C.cap((.6, 0, .55), (1.0, 0, .72), .05), '#6a4a3a', .02)
    rr = random.Random(3)
    for i in range(16):
        g.add(C.ell((-.45+.30*(i % 4), -.22+.15*(i//4), .82), .13), goods[rr.randrange(len(goods))], .01)
    g.add(C.cap((0, .1, .6), (0, .1, 1.7), .05), '#fff3dc', .02)
    for k in range(8):
        a = 2*pi*k/8
        g.add(C.rope([(0, .1, 1.82), (.38*math.cos(a), .1+.38*math.sin(a), 1.70), (.70*math.cos(a), .1+.70*math.sin(a), 1.42)], [.12, .22, .20]), c[k % 2], .02)
    put(g.bake(.028, TOY()), x, y, z, rz, s)


def footbridge(x, y, z, w=1.0, rz=0.0, c='#d9604a', s=1.0):
    """무지개처럼 휜 꼬마 다리."""
    P = [(w*(t*2-1), 0, .10+.42*math.sin(pi*t)) for t in LIN(0, 1, 11)]
    wrap(lambda: beamway(P, .34, c, tuple(lin(c)*.85), 0, 0, True, .34), x, y, z, rz, s)


def smoke(x, y, z, s=1.0):
    g = C(.10, .01, 2)
    for i in range(5):
        g.add(C.ell((.14*math.sin(i*1.7)*s, 0, .26*i*s), (.14+.055*i)*s), '#fffaf2')
    put(g.bake(.036, glaze('cream', .32, .6, .3, bump=.05)), x, y, z)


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


def marine(rock=(3.4, -3.5), boat_=(-3.3, -2.7), line=(-1.7, -4.25), birds=(-2.6, -.2, 3.4), skip=()):
    """바다 칸의 기본 소품."""
    with at(1):
        rocks([(rock[0], rock[1], 0, .8), (rock[0]+.7, rock[1]+.4, 0, .6)], 8)
        if 'crest' not in skip:
            crests([(-.6, -3.4, .5), (1.6, -2.8, .45)], 5)
    with at(2):
        ship(boat_[0], boat_[1], .02, 1.2, .12)
        flock([birds, (birds[0]+1.1, birds[1]-.3, birds[2]-.5), (birds[0]+1.5, birds[1]+.3, birds[2]+.5)])
    with at(3):
        buoys([(line[0]+.6*i, line[1]+.12*math.sin(i*1.4)) for i in range(6)])
        yacht([(rock[0]-1.2, rock[1]+1.3, .85, '#fffaf2')])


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


def stairs(x, y0, y1, z0, z1, w, c=('#f0e6d6', '#ddd0be'), side='#cdbfae', n=None):
    """앞(y0)에서 뒤(y1)로 오르는 돌계단."""
    n = n or max(3, int((z1-z0)/.17))
    g = C(.02, .010, 3)
    for i in range(n):
        t = (i+.5)/n
        y = y0+(y1-y0)*t
        zt = z0+(z1-z0)*(i+1)/n
        g.add(C.brick((x, (y+y1)/2, (z0+zt)/2), (w, (y1-y)/2+(y1-y0)/n*.5, (zt-z0)/2), .08), c[i % 2], .01)
    if side:
        for q in (-1, 1):
            g.add(C.rope([(x+q*(w+.12), y0-.05, z0+.12), (x+q*(w+.12), y1, z1+.12)], .17), side, .03)
            g.add(C.ell((x+q*(w+.12), y0-.08, z0+.30), .23), side, .03)
    g.bake(.036, STONE())


def mound(x, y, r, h, tone=('#7db556', '#5fa04a', '#a4ca68'), ry=None, z=0.0, seed=2):
    """잔디 봉분."""
    g = C(.10, .02, seed)
    ry = ry or r*.92
    g.add(C.ell((x, y, z), (r, ry, h)), tone[0])
    rr = random.Random(seed)
    for i in range(14):
        a, b = rr.uniform(0, 2*pi), rr.uniform(.2, 1.3)
        g.dab(C.ell((x+r*math.cos(b)*math.cos(a), y+ry*math.cos(b)*math.sin(a), z+h*math.sin(b)), (r*.30, r*.26, h*.22)), tone[1+i % 2], .25)
    g.bake(.045, glaze('turf', .62, .12, .18, felt=.5, bump=.45, bscale=15))


def relief(x, y, z, H=5.6, seed=4, c='#dcc9a9'):
    """처마바위 아래에서 눈웃음 짓는 세 부처."""
    from charm import smiling, cliff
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


def arch_bridge(x, y, z, w, h, d=.8, rz=0.0, cols=('#d2c4ae', '#beaf9a', '#e0d3bf'), rail=False):
    """돌을 짜 맞춘 무지개다리. w는 반폭."""
    def fn():
        g = C(.03, .014, 3)
        n = 15
        for k in range(n):
            a = pi*(k+.5)/n
            for v in (-.5, .5):
                g.add(C.brick((w*.72*math.cos(a), v*d, h*.80*math.sin(a)), (.30, d*.50, w*pi/n*.44), .12, (0, -a, 0)), cols[(k+int(v > 0)) % 3], .02)
        m = int(2*w*1.35/.42)
        for i in range(m+1):
            t = -1.35+2.7*i/m
            top = (h+.42)*(1-.62*(abs(t)/1.35)**2.0)
            for v in (-.5, .5):
                for zz in np.arange(top, h*.80*math.sqrt(max(0, 1-min(1, abs(t)/.80)**2))+.05, -.36):
                    g.add(C.ell((t*w, v*d, zz), (.28, d*.52, .21)), cols[(i+int(zz*7)) % 3], .04)
        if rail:
            for v in (-1, 1):
                g.add(C.rope([(t*w, v*d*.92, (h+.42)*(1-.62*(abs(t)/1.35)**2.0)+.42) for t in LIN(-1.3, 1.3, 15)], .09), cols[2], .02)
                for t in LIN(-1.3, 1.3, 8):
                    q = (h+.42)*(1-.62*(abs(t)/1.35)**2.0)
                    g.add(C.cap((t*w, v*d*.92, q), (t*w, v*d*.92, q+.5), .10), cols[2], .02)
        g.bake(.038, STONE())
    wrap(fn, x, y, z, rz)


def dam(y, z, w, h, n=5, c='#d9cdbb', gate='#d9503f', lake=True):
    """물을 쏟아 내는 댐."""
    g = C(.04, .012, 3)
    g.add(C.brick((0, y, z+h/2), (w, .75, h/2), .16), c)
    g.add(C.brick((0, y-.1, z+h+.10), (w+.05, .95, .16), .14), '#efe5d4', .03)
    k = 2*w*.72/n
    x0 = -w*.72
    for i in range(n+1):
        x = x0+k*i
        g.add(C.brick((x, y-.75, z+h*.62), (.15, .42, h*.44), .12), '#efe5d4', .03)
    for q in (-1, 1):
        g.add(C.brick((q*(w-.35), y-.1, z+h+.65), (.42, .5, .5), .16), '#efe5d4', .03)
        g.dab(C.brick((q*(w-.35), y-.62, z+h+.70), (.22, .12, .2), .1), '#ffdf94', .012)
        g.add(C.brick((q*(w-.35), y-.1, z+h+1.2), (.54, .6, .10), .09), '#5b7f96', .02)
    for i in range(n):
        g.add(C.brick((x0+k*(i+.5), y-.72, z+h*.86), (k*.36, .10, h*.16), .06), gate, .02)
    g.bake(.038, STONE())
    f = C(.06, .02, 5)                                           # 쏟아지는 물
    for i in range(n):
        x = x0+k*(i+.5)
        for u in (-.26, 0, .26):
            f.add(C.rope([(x+u*k, y-.80, z+h*.72), (x+u*k, y-1.05, z+h*.55), (x+u*k*1.1, y-1.30, z+h*.25), (x+u*k*1.2, y-1.70, z+.05)], [k*.13, k*.15, k*.17, k*.24]), ('#ffffff', '#d5f3fb', '#eefbff')[(i+int(u*10)) % 3])
        for m in range(3):
            f.add(C.ell((x+(m-1)*k*.3, y-1.85-.1*(m % 2), z+.05), (k*.26, .26, .17)), '#ffffff')
    f.bake(.038, glaze('cream', .32, .6, .3, bump=.05))


def arcade(cx, cy, z, w, d, h, wall='#d98a5c', roof='#7fcfd0', seed=2):
    """둥근 유리 천장을 얹은 시장 골목. 앞이 트여 있다."""
    for q in (-1, 1):
        block(cx+q*(w-.62), cy, z, .62, d, h*.62, wall, '#fff3e0', 2, 1, '#ffd985', seed=seed+q, side=True, door=False, lit=.9)
    g = C(.03, .006, 3)
    R = w-.55
    n = 7
    for i in range(n+1):
        v = cy-d+2*d*i/n
        g.add(C.rope([(cx-R*math.cos(a), v, z+h*.60+h*.42*math.sin(a)) for a in LIN(0, pi, 17)], .10), '#4f8f92', .02)
    def shellf(p):
        q = np.sqrt(((p[..., 0]-cx)/R)**2+(np.maximum(p[..., 2]-z-h*.60, 0)/(h*.42))**2)
        return np.maximum.reduce([np.abs(q-1)*min(R, h*.42)-.07, np.abs(p[..., 1]-cy)-d, z+h*.58-p[..., 2]])
    g._add(shellf, (cx-R-.2, cy-d, z+h*.55), (cx+R+.2, cy+d, z+h*1.1), roof, .02)
    for a in LIN(.35, pi-.35, 5):
        g.add(C.cap((cx-R*math.cos(a), cy-d, z+h*.60+h*.42*math.sin(a)), (cx-R*math.cos(a), cy+d, z+h*.60+h*.42*math.sin(a)), .06), '#4f8f92', .02)
    g.bake(.038, GLASS())
    b = C(.02, .004, 4)
    b.add(C.brick((cx, cy+d-.1, z+h*.33), (R, .1, h*.33), .08), '#ffcf7a')
    b.add(C.ell((cx, cy+d-.14, z+h*.58), (R*.97, .13, h*.39)), '#ffcf7a', .02)      # 뒷벽은 지붕 곡선 안에 숨는다
    for i in range(9):                                           # 줄전구
        t = i/8
        b.add(C.ell((cx-R*.95+R*1.9*t, cy-d-.05, z+h*.64-.28*math.sin(pi*t)), .10), '#ffe89a')
    b.bake(.030, TOY())
    s = C(.02, .006, 5)                                          # 좌판
    rr = random.Random(seed)
    for q in (-1, 1):
        for j in range(3):
            y = cy-d-.35-.0+j*.95-.5
            x = cx+q*(w-1.62 if j else w-1.35)
            s.add(C.brick((x, y, z+.34), (.42, .38, .28), .10), '#c98a55')
            for k in range(9):
                s.add(C.ell((x-.26+.26*(k % 3), y-.24+.24*(k//3), z+.70), .13), (('#ff8a3a', '#ffc247'), ('#e8503a', '#ff9d8a'), ('#8fc24f', '#c5de7a'))[(j+(q > 0)) % 3][k % 2], .01)
            for k in range(5):
                s.add(C.rope([(x-.44+.22*k, y+.42, z+1.55), (x-.44+.22*k, y-.05, z+1.50), (x-.44+.22*k, y-.44, z+1.24)], .125), (('#e8604c', '#4f94d0', '#3fae96')[(j+(q > 0)) % 3], '#fff8ee')[k % 2], .02)
    s.bake(.030, TOY())


def deer(x, y, z, s=1.0, rz=0.0, horn=False, c='#d08a4a'):
    """목이 길고 다리가 가는 꽃사슴. 머리는 -X."""
    g = C(.08, .005, 3)
    g.add(C.ell((0, 0, 1.02), (.50, .26, .28)), c)
    g.add(C.ell((-.30, 0, 1.08), (.26, .25, .27)), c)
    for u in (-.36, .36):
        for q in (-1, 1):
            g.add(C.rope([(u, q*.15, .95), (u+.03, q*.16, .50), (u, q*.16, .06)], [.12, .065, .06]), c, .06)
            g.dab(C.ell((u, q*.16, .03), (.09, .09, .08)), '#5a3a2a', .015)
    g.add(C.rope([(-.40, 0, 1.20), (-.58, 0, 1.55), (-.66, 0, 1.92)], [.19, .13, .13]), c, .08)
    g.add(C.ell((-.72, 0, 2.02), (.22, .18, .18)), c, .06)
    g.add(C.ell((-.93, 0, 1.94), (.14, .11, .10)), '#fff0d8', .04)
    g.dab(C.ell((-1.06, 0, 1.97), (.05, .05, .045)), '#4a2f28', .008)
    for q in (-1, 1):
        g.add(C.ell((-.60, q*.27, 2.12), (.07, .19, .09), (q*.35, 0, 0)), c, .03)
        if horn:
            g.add(C.rope([(-.64, q*.10, 2.16), (-.58, q*.20, 2.50), (-.66, q*.32, 2.82)], [.05, .045, .03]), '#f0dcb4', .02)
            g.add(C.cap((-.60, q*.17, 2.40), (-.80, q*.24, 2.62), .04, .025), '#f0dcb4', .02)
            g.add(C.cap((-.60, q*.24, 2.62), (-.44, q*.34, 2.80), .035, .025), '#f0dcb4', .02)
    g.dab(C.ell((0, 0, .78), (.45, .30, .12)), '#fff0d8', .05)
    for i in range(12):
        a = i*2.4
        for q in (-1, 1):
            g.dab(C.ell((-.30+.062*i, q*.24, 1.10+.11*math.sin(a)), (.045, .10, .045)), '#fff6e6', .010)
    g.add(C.ell((.52, 0, 1.12), (.12, .10, .13)), '#fff6e6', .04)
    a = g.bake(.024, TOY())
    b = bead([(-.86, -.13, 2.08), (-.86, .13, 2.08)], .036)
    for o in (a, b):
        put(o, x, y, z, rz, s)
