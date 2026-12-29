"""바위와 성벽, 건물, 배와 탈것, 길가 소품을 실제 비율과 재질로 만든다. 옛 부품과 이름과 자리, 크기가 같다."""
from toys import *
import clay
from net import Net, fuzz, shade_, nrm, smooth
from craft import ashlar, lattice, tilecolor, ridgeline, sweep, GRAN, LINS, limb
from figures import bend, mul, mixt, cloth_, person

E, K, R, B, S, H, O = C.ell, C.cap, C.rope, C.brick, C.spun, C.hoop, C.disc
LIN = np.linspace
STEEL = '#8d959b'


def tame(c, k=.82, v=.92):
    """장면이 준 화사한 빛을 실제 물감처럼 가라앉힌다."""
    c = lin(c)
    g = float((c*(.299, .587, .114)).sum())
    return tuple(np.clip((g+(c-g)*k)*v, 0, 1))


# ------------------------------------------------------------------ 바위
def facet(c, r, seed=1, n=16, k=.10, tall=1.0):
    """면으로 깎인 바윗덩이. 무작위 평면 여럿으로 잘라 내고 모서리를 살짝 무디게 한다."""
    g = np.random.default_rng(seed)
    c, r = np.array(c, np.float32), np.array(r, np.float32)
    N = g.normal(size=(n, 3))
    N[:, 2] *= .75
    N = nrm(np.concatenate([N, [[0, 0, 1], [0, 0, -1]]])).astype(np.float32)
    h = np.concatenate([g.uniform(.72, 1.0, n), [.94, .9]]).astype(np.float32)
    m = float(r.min())
    kk = k

    def f(p):
        q = (p-c)/r
        d = None
        for i in range(len(N)):
            e = q[..., 0]*N[i, 0]+q[..., 1]*N[i, 1]+q[..., 2]*N[i, 2]-h[i]
            d = e if d is None else np.maximum(d, e)+np.maximum(kk-np.abs(d-e), 0)**2/(4*kk)
        e = np.sqrt((q*q).sum(-1))-1.24                          # 귀퉁이가 상자 밖으로 삐져나와 구멍이 나지 않게 둥글게 막는다
        return np.maximum(d, e)*m*.85
    return f, c-r*1.30, c+r*1.30


def spire(c, r, h, seed=1, n=9, k=.05, squash=.86, lean=(0, 0)):
    """뾰족하게 솟은 바위. 비탈진 면 여럿이 꼭대기에서 만난다. c는 밑바닥 가운데."""
    g = np.random.default_rng(seed)
    a = (np.arange(n)+g.uniform(-.32, .32, n))*2*pi/n+g.uniform(0, 6)
    t = np.arctan(r/h)*g.uniform(.62, 1.10, n)                   # 면마다 다른 비탈
    N = np.stack([np.cos(a)*np.cos(t), np.sin(a)*np.cos(t), np.sin(t)], 1).astype(np.float32)
    o = (g.uniform(.0, .16, n)*r).astype(np.float32)
    A = np.array((lean[0]*h, lean[1]*h, h), np.float32)
    c = np.array(c, np.float32)
    k = k*max(.4, r)

    def f(p):
        q = p-c
        q = np.stack([q[..., 0]-A[0]*q[..., 2]/h, (q[..., 1]-A[1]*q[..., 2]/h)/squash, q[..., 2]-h], -1)
        d = None
        for i in range(n):
            e = q[..., 0]*N[i, 0]+q[..., 1]*N[i, 1]+q[..., 2]*N[i, 2]-o[i]*(.35+.65*np.clip(-q[..., 2]/h, 0, 1))
            d = e if d is None else np.maximum(d, e)+np.maximum(k-np.abs(d-e), 0)**2/(4*k)
        d = np.maximum(d, -(q[..., 2]+h)-.05)
        d = np.maximum(d, np.sqrt(q[..., 0]**2+q[..., 1]**2)-r*1.06)
        return d*.80
    R_ = r*1.12
    return f, c-np.array((R_+abs(A[0]), R_+abs(A[1]), .1), np.float32), c+np.array((R_+abs(A[0]), R_+abs(A[1]), h*1.12+.1), np.float32)


def crackle(amp=.045, f=2.6, seed=1, tall=.45):
    """바위의 갈라진 결. 세로로 길게 흐른다."""
    def w(v):
        o = v.copy()
        a = fuzz(v[:, 0]+v[:, 1]*.7, v[:, 2]*tall+v[:, 1]*.3, f, seed, 4)-.5
        b = fuzz(v[:, 1]-v[:, 0]*.5, v[:, 2]*.9, f*2.3, seed+5, 3)-.5
        d = np.abs(a)
        g = amp*(2.2*np.minimum(d, .16)-.16)+amp*.5*b
        c = np.array((v[:, 0].mean(), v[:, 1].mean()))
        e = v[:, :2]-c
        e = e/np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-3)
        o[:, :2] += e*g[:, None]
        o[:, 2] += b*amp*.6*(v[:, 2] > v[:, 2].min()+.15)
        return o
    return w


STONE_ = lambda: glaze('stone', .42, .4, .12, bump=.22, bscale=7)


def moss_(cols, moss, up=.55):
    """위를 보는 자리에 앉은 이끼와 풀."""
    m = lin(moss if isinstance(moss, str) else '#5f7d3a')
    m = m*.55+lin('#4a6a2c')*.45

    def f(v, t, p):
        z = (v[:, 2]-v[:, 2].min())/max(1e-3, np.ptp(v[:, 2]))
        a = fuzz(v[:, 0], v[:, 1]+v[:, 2]*.5, 2.1, 7, 3)
        on = np.clip((a-.56)/.07, 0, 1)*np.clip((z-.18)/.3, 0, 1)*.85
        return t*(1-on[:, None])+m*on[:, None]*(.7+.6*fuzz(v[:, 0], v[:, 1], 14, 3, 1))[:, None]
    return f


def rock_cols(cols):
    return [tuple(np.clip(lin(q)*.78, 0, 1)) for q in cols]


def rocks(pts, seed=1, cols=('#bda99c', '#a69490', '#cfbcab', '#958689')):
    """바위 무더기. pts: (x, y, z, 크기)"""
    r = random.Random(seed)
    q = rock_cols(cols)
    g = C(.02, 0, seed)
    for i, (x, y, z, s) in enumerate(pts):
        g.add(facet((x, y, z+.20*s), (s*r.uniform(.82, 1.02), s*r.uniform(.66, .84), s*r.uniform(.56, .74)), seed*7+i), q[i % len(q)])
        for j in range(3):
            a = r.uniform(0, 2*pi)
            k = r.uniform(.26, .46)*s
            g.add(facet((x+s*.72*math.cos(a), y-.05*s+s*.55*math.sin(a), z+k*.35), (k, k*.85, k*.70), seed*7+i*5+j+40), q[(i+j+1) % len(q)], .02)
    g.fx = [moss_(q, '#5f7d3a')]
    g.bake(.030, STONE_(), edge=.03, warp=crackle(.030, 3.0, seed))


def bigrock(x, y, z, w, d, h, seed=1, cols=('#c9bba8', '#b3a497', '#dccfbe'), n=22, moss=None):
    """덩어리 바위 하나. 큰 면이 여럿이고 틈이 갈라졌다."""
    r = random.Random(seed)
    q = rock_cols(cols)
    g = C(.05, 0, seed+1)
    g.add(facet((x, y, z+h*.44), (w*.98, d*.96, h*.60), seed+3, 18), q[0])
    for i in range(7):
        t = r.uniform(0, 2*pi)
        v = r.uniform(.05, .72)
        k = r.uniform(.30, .46)
        g.add(facet((x+w*.62*math.cos(t), y+d*.60*math.sin(t), z+h*v), (w*k, d*k*1.05, h*k*.85), seed*9+i, 12), q[(i+1) % len(q)], .05)
    g.fx = [moss_(q, moss or '#5f7d3a')] if moss else []
    g.bake(.040, STONE_(), edge=.05, warp=crackle(.05*min(1.6, w), 1.5, seed))


def crag(x, y, z, w, d, h, n=16, seed=1, cols=('#c6b3a3', '#ad9b92', '#d7c6b4'), moss=None, peak=(0, 0), sharp=1.5, r=.46):
    """바위산. 깎인 바윗덩이가 층층이 솟는다."""
    rr = random.Random(seed)
    q = rock_cols(cols)
    g = C(.05, 0, seed)
    out = []
    for i in range(n):
        a, u = i*2.4, math.sqrt((i+.3)/n)
        px, py = x+w*u*math.cos(a), y+d*u*math.sin(a)
        e = math.hypot((px-x-peak[0])/w, (py-y-peak[1])/d)
        T = max(.35, h*(1-min(1, e)**sharp)*rr.uniform(.84, 1.06))
        k = r*rr.uniform(1.0, 1.35)
        g.add(facet((px, py, z+T*.46), (k*1.15, k*1.0, T*.56), seed*11+i, 13), q[i % len(q)], .04)
        out.append((px, py, z+T))
    g.fx = [moss_(q, moss)] if moss else []
    g.bake(.040, STONE_(), edge=.05, warp=crackle(.055, 1.7, seed))
    return out


def peak(x, y, z, w, h, c=('#c9bcae', '#b0a298', '#dccfbf'), seed=1, flag=None, moss=True):
    """칼로 깎은 듯한 바위 봉우리. 곁봉우리를 거느리고 턱마다 풀이 앉았다."""
    rr = random.Random(seed)
    q = rock_cols(c)
    g = C(.02, 0, seed)
    g.add(spire((x, y, z-.05), w*.74, h, seed*3+1, 9, lean=(rr.uniform(-.05, .05), 0)), q[0])
    for i in range(6):
        a = i*1.05+seed*.7
        u = w*rr.uniform(.44, .66)
        hh = h*rr.uniform(.34, .74)*(1 if i % 2 else .8)
        g.add(spire((x+u*math.cos(a), y+u*.8*math.sin(a), z-.05), w*rr.uniform(.32, .44), hh, seed*5+i, 7, lean=(-.10*math.cos(a), -.08*math.sin(a))), q[(i+1) % len(q)], .03)
    for i in range(7):                                           # 발치의 막돌
        a = i*.95+seed
        k = w*rr.uniform(.12, .22)
        g.add(facet((x+w*.98*math.cos(a), y+w*.80*math.sin(a), z+k*.3), (k, k*.85, k*.7), seed*13+i), q[i % len(q)], .02)
    g.fx = [moss_(q, '#5f7d3a')] if moss else []
    g.bake(.034, STONE_(), edge=.035, warp=crackle(.040, 2.1, seed, .30))
    if flag:
        flags([(x, y, z+h-.3)], (flag,), 1.1)


def doltap(x, y, z, s=1.0, rz=0.0):
    """소원을 빌며 쌓은 돌탑. 납작한 막돌이 켜켜이 얹혔다."""
    r = random.Random(5)
    g = C(.01, 0, 3)
    h = 0
    q = rock_cols(('#c2b5a4', '#a89b8c', '#d0c4b2', '#94887c'))
    for i in range(15):
        k = .62*(1-i/15)**.80+.05
        t = r.uniform(.055, .085)
        for j in range(3 if k > .35 else 2 if k > .2 else 1):
            a = 2*pi*j/3+i
            o = k*.42 if k > .2 else 0
            g.add(facet((o*math.cos(a)+r.uniform(-.02, .02), o*math.sin(a)*.9, h+t), (k*(.72 if o else 1), k*(.64 if o else .9), t*1.15), i*5+j, 10, .14), q[r.randrange(4)], .01)
        h += t*1.75
    put(g.bake(.018/max(.6, min(1.4, s)), STONE_(), edge=.01), x, y, z, rz, s)


# ------------------------------------------------------------------ 성벽과 담장
def wallstones(n, P0, P1, z0, z1, out, depth, r, cols=GRAN, sz=(.24, .44), hh=.20, skip=None, rough=.010):
    """P0에서 P1까지(평면의 두 점) 막돌을 켜켜이 쌓은 면. out은 바깥 방향."""
    P0, P1, out = np.array(P0, float), np.array(P1, float), np.array(out, float)
    L = np.linalg.norm(P1-P0)
    d = (P1-P0)/L
    k = max(1, int(round((z1-z0)/hh)))
    hh = (z1-z0)/k
    a = math.atan2(d[1], d[0])
    C_, H_, T_ = [], [], []
    for j in range(k):
        x = -r.uniform(0, .15)
        while x < L-.02:
            w = r.uniform(*sz)
            a0, a1 = max(0, x), min(L, x+w)
            x += w
            if a1-a0 < .05:
                continue
            m = (a0+a1)/2
            zz = z0+hh*(j+.5)
            if skip and skip(P0+d*m, zz, (a1-a0)/2, hh/2):
                continue
            p = P0+d*m+out*(r.uniform(-rough, rough))
            C_.append((*p, zz)); H_.append(((a1-a0)/2-.005, depth, hh/2-.005)); T_.append(tuple(np.clip(lin(cols[r.integers(len(cols))])*r.uniform(.82, 1.12), 0, 1)))
    if C_:
        n.boxes(C_, H_, T_, 'stone', .022, rz=[a]*len(C_))


def rampart(x0, x1, y, z, h, d=.7, gate=None, seed=2, teeth=True, cols=('#c4b49e', '#b0a08c', '#d5c7b2', '#a29280'), row=.46, rz=0.0):
    """다듬은 돌을 쌓은 성벽과 여장. gate=(가운데 x, 반폭, 높이)"""
    n = Net(seed)
    r = n.r
    q = rock_cols(cols)
    cx, w = (x0+x1)/2, (x1-x0)/2
    f = y-d
    if gate:
        gx, gw, gh = gate
        rad = gw
        spring = gh-gw
        inside_ = lambda p, zz, a, b: abs(p[0]-gx)-a < gw+.10 and (zz-z-b < spring or math.hypot(max(0, abs(p[0]-gx)-a), max(0, zz-z-b-spring)) < gw+.12)
        for q_ in (-1, 1):                                       # 문 양옆의 속
            a, b = (x0, gx-gw) if q_ < 0 else (gx+gw, x1)
            n.box(((a+b)/2, y+.03, z+h/2), ((b-a)/2-.02, d-.08, h/2), q[1], 'stone', .02)
        n.box((gx, y+.03, z+(gh+h)/2), (gw+.05, d-.08, max(.02, (h-gh)/2)), q[1], 'stone', .02)
    else:
        inside_ = None
        n.box((cx, y+.03, z+h/2), (w-.03, d-.06, h/2), q[1], 'stone', .02)
    wallstones(n, (x0, f+.05), (x1, f+.05), z, z+h, (0, -1), .07, r, q, (.30, .52), .24, inside_)
    for s, xx in ((-1, x0+.05), (1, x1-.05)):
        wallstones(n, (xx, f), (xx, y+d), z, z+h, (s, 0), .07, r, q, (.30, .5), .24)
    n.box((cx, y, z+h+.015), (w, d, .035), '#a89a84', 'stone', .01)
    if teeth:                                                    # 여장: 총구멍이 난 낮은 담
        m = max(2, int(round(2*w/.98)))
        for i in range(m):
            a, b = x0+2*w*i/m+.035, x0+2*w*(i+1)/m-.035
            c_ = (a+b)/2
            n.box((c_, f+.15, z+h+.23), ((b-a)/2, .11, .19), q[(i*2+1) % 4], 'stone', .02)
            wallstones(n, (a, f+.055), (b, f+.055), z+h+.04, z+h+.42, (0, -1), .03, r, q, (.18, .30), .125)
            n.box((c_, f+.15, z+h+.445), ((b-a)/2+.03, .17, .030), q[0], 'stone', .012)
            for u in (-.22, 0, .22):
                n.box((c_+u*(b-a), f+.030, z+h+.22), (.028, .02, .045), '#1f1a17', 'stone', .004)
    if gate:
        m = 11
        for i in range(m):                                       # 홍예돌
            a = LIN(pi*i/m+.010, pi*(i+1)/m-.010, 4)
            w_ = lambda k, yy: np.stack([gx+(rad+k)*np.cos(a), np.full(4, yy), z+spring+(rad+k)*np.sin(a)], 1)
            c = tuple(np.clip(lin(q[(i % 2)*2])*r.uniform(.96, 1.12), 0, 1))
            n.grid(np.stack([w_(0, f-.055), w_(.26, f-.055)]), c, 'granite')
            n.grid(np.stack([w_(.26, f-.055), w_(.26, f+.05)]), c, 'granite', part=n.p)
            n.grid(np.stack([w_(0, f+.45), w_(0, f-.055)]), tuple(np.array(c)*.8), 'granite', part=n.p)
        for s in (-1, 1):
            k = max(1, int(round(spring/.26)))
            for j in range(k):
                n.box((gx+s*(gw+.13), f+.18, z+spring*(j+.5)/k), (.13, .235, spring/k/2-.004), q[(j % 2)*2], 'granite', .012)
        n.box((gx, f+.46, z+gh*.5), (gw+.02, .03, gh*.52), '#5a3a28', 'wood', .004)
        for s in (-1, 1):                                        # 쇠못 박은 문짝
            for i in range(4):
                n.box((gx+s*gw*(.13+.25*i), f+.42, z+gh*.46), (gw*.115, .015, gh*.45), OAKS[i % 2], 'wood', .004)
            ys = [(gx+s*gw*(.13+.25*i), f+.402, z+gh*(.12+.17*j)) for i in range(4) for j in range(5)]
            n.rods(ys, np.array(ys)-[0, .012, 0], .020, '#3a3836', 'iron', 6, part=n.p+1); n.p += 1
    return n.bake()


OAKS = ('#6b4630', '#5d3c2a')


def fence(pts, z=0.1, h=.72, cap='#4d6f92', seed=2, stones=('#d3c5b2', '#b9aa9c', '#c6b7a4', '#a99a8e')):
    """기와를 얹은 돌담. 흙에 막돌을 줄지어 박고 위에 기와를 이었다."""
    n = Net(seed)
    r = n.r
    P = np.array(rounded_line(pts, 6, False), float)
    zz = z if callable(z) else (lambda x, y: z)
    t0 = tilecolor(cap)
    q = rock_cols(stones)
    d = np.gradient(P, axis=0)
    d = d/np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    N_ = np.stack([-d[:, 1], d[:, 0]], 1)
    Z = np.array([zz(*p) for p in P])
    for s in (-1, 1):                                            # 흙벽 두 면
        G = np.stack([np.concatenate([P+N_*s*k, (Z+u)[:, None]], 1) for k, u in ((.15, -.1), (.125, h))])
        n.grid(G, '#b3946c', 'plaster', flip=s > 0)
    for i in (0, -1):
        G = np.stack([np.concatenate([P[i]+N_[i]*k, [Z[i]+u]]) for k, u in ((-.15, -.1), (.15, -.1), (.125, h), (-.125, h))])
        m = np.array([*(d[i]*(-1 if i == 0 else 1)), 0])
        n.raw(G, np.broadcast_to(m, G.shape), [[0, 1, 2], [0, 2, 3]], lin('#b3946c'), 'plaster')
    S_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    at_ = lambda s: (np.interp(s, S_, P[:, 0]), np.interp(s, S_, P[:, 1]))
    dr = lambda s: np.array((np.interp(s, S_, d[:, 0]), np.interp(s, S_, d[:, 1])))
    C_, H_, T_, A = [], [], [], []
    k = max(2, int(h/.20))
    for j in range(k):
        s = (.09 if j % 2 else 0)+.06
        while s < S_[-1]-.05:
            w = r.uniform(.055, .095)
            x, y = at_(s+w)
            e = dr(s+w)
            m = np.array((-e[1], e[0]))
            f = -1 if m[1] > 0 else 1                            # 앞쪽 면
            C_.append((x+m[0]*f*.135, y+m[1]*f*.135, zz(x, y)+h*(j+.55)/k)); H_.append((w, .035, h/k*.34)); T_.append(tuple(np.clip(lin(q[r.integers(4)])*r.uniform(.85, 1.15), 0, 1))); A.append(math.atan2(e[1], e[0]))
            s += 2*w+.045
    n.boxes(C_, H_, T_, 'stone', .022, rz=A)
    m = max(2, int(S_[-1]/.165))                                 # 기와 지붕
    for i in range(m+1):
        s = S_[-1]*i/m
        x, y = at_(s)
        e = dr(s)
        v = np.array((-e[1], e[0]))
        zt = zz(x, y)+h
        for f in (-1, 1):
            n.tube([(x, y, zt+.135), (x+v[0]*f*.14, y+v[1]*f*.14, zt+.080), (x+v[0]*f*.275, y+v[1]*f*.275, zt+.012)], [.040, .042, .044], tuple(np.clip(t0*r.uniform(.92, 1.25), 0, 1)), 'tile', 7)
    for f in (-1, 1):
        G = np.stack([np.concatenate([P+N_*f*k, (Z+h+u)[:, None]], 1) for k, u in ((0, .115), (.27, -.012), (.24, -.04))])
        n.grid(G, tuple(np.clip(t0*.70, 0, 1)), 'tile', flip=f > 0)
    ridgeline(n, np.concatenate([P, (Z+h+.135)[:, None]], 1), .085, .045, t0)
    n.bake()


# ------------------------------------------------------------------ 건물
def window(n, x, y, z, w, h, glass='#5f7f92', frame='#e8e2d6', q=0, lit=False, sill=True, bars=1, part=None):
    """벽보다 안으로 들어간 유리창. q=0 앞(-Y), 1 오른쪽(+X)."""
    b = (lambda c, s, t, k, ch=.004, part=None: n.box(c, s, t, k, ch, part=part)) if q == 0 else (lambda c, s, t, k, ch=.004, part=None: n.box((x-(c[1]-y), y+(c[0]-x), c[2]), (s[1], s[0], s[2]), t, k, ch, part=part))
    b((x, y+.012, z), (w, .012, h), '#ffdf9a' if lit else glass, 'glow' if lit else 'glass', .001)
    p = n.p+1
    f = min(.022, w*.16)
    for c, s in (((x-w+f/2, y-.008, z), (f/2, .018, h)), ((x+w-f/2, y-.008, z), (f/2, .018, h)), ((x, y-.008, z+h-f/2), (w, .018, f/2)), ((x, y-.008, z-h+f/2), (w, .018, f/2))):
        b(c, s, frame, 'plaster', part=p)
    for i in range(bars):
        b((x-w+2*w*(i+1)/(bars+1), y-.004, z), (.007, .014, h), frame, 'plaster', .001, part=p)
    if h > .13:
        b((x, y-.004, z+h*.25), (w, .013, .006), frame, 'plaster', .001, part=p)
    n.p = p
    if sill:
        b((x, y-.030, z-h-.014), (w+.025, .036, .013), frame, 'plaster')


def block(cx, cy, z, w, d, h, wall='#d98a5c', trim_='#fff3e0', floors=3, cols=4, win='#ffdf94', roof=None, seed=2, r=.24, side=True, door=True, arch=False, lit=.6, frame=True, bake=True, g=None, band=True):
    """창이 줄지은 건물. 층마다 띠를 두르고 옥상에 난간과 물탱크, 환기구를 얹었다."""
    rr = random.Random(seed)
    n = Net(seed)
    wc = tame(wall, .78, .88)
    tc = tame(trim_, .70, .92)
    brick = lin(wall)[0] > lin(wall)[2]*1.8 and lin(wall).max() > .3
    kind = 'plaster'
    n.box((cx, cy, z+h/2), (w, d, h/2), wc, kind, .02)
    n.box((cx, cy, z+.06), (w+.035, d+.035, .075), mixt(wc, '#6f675e', .55), 'granite', .012)
    fh = (h-.16)/floors
    if brick and h/floors > .3:                                  # 벽돌 줄눈
        k = int(h/.062)
        n.boxes([(cx, cy-d-.001, z+.13+(h-.16)*i/k) for i in range(k)], [(w-.02, .003, .0045)]*k, [mul(wc, .74)], 'plaster', .001, part=n.p+1); n.p += 1
        if side:
            n.boxes([(cx+w+.001, cy, z+.13+(h-.16)*i/k) for i in range(k)], [(.003, d-.02, .0045)]*k, [mul(wc, .74)], 'plaster', .001, part=n.p+1); n.p += 1
    faces = [(0, w, cols)]+([(1, d, max(1, int(round(cols*d/w))))] if side else [])
    warm = win in ('#ffdf94', '#ffe19a')
    for q, L, m in faces:
        for f in range(floors):
            zz = z+.13+fh*(f+.52)
            for i in range(m):
                t = -L+.04+2*(L-.04)*(i+.5)/m
                if q == 0 and door and f == 0 and abs(t) < min(.42, w*.26)+.06:
                    continue
                hw, hh = min(L/m*.62, .24), min(fh*.33, .26)
                p = (cx+t, cy-d-.002, zz) if q == 0 else (cx+w+.002, cy+t, zz)
                on = warm and rr.random() < lit*.38
                window(n, *p, hw, hh, '#58788c' if warm else mixt(win, '#4a6a80', .55), tc, q, on, True, 1 if hw < .16 else 2)
        if floors > 1:
            for f in range(1, floors):
                zz = z+.13+fh*f-.01
                if q == 0:
                    n.box((cx, cy-d-.012, zz), (w+.015, .018, .020), tc, kind, .005)
                else:
                    n.box((cx+w+.012, cy, zz), (.018, d+.015, .020), tc, kind, .005)
    if door:
        dh, dw = min(fh*.80, .62), min(.34, w*.24)
        n.box((cx, cy-d-.02, z+.02), (dw+.16, .16, .035), '#a89f94', 'granite', .008)
        n.box((cx, cy-d-.012, z+.05+dh/2), (dw+.045, .035, dh/2+.03), tc, kind, .008)
        for s in (-1, 1):
            n.box((cx+s*dw*.5, cy-d-.046, z+.05+dh/2), (dw*.48, .010, dh/2-.02), '#4a6474', 'glass', .003)
            n.box((cx+s*dw*.5, cy-d-.052, z+.05+dh/2), (dw*.48, .008, .012), '#c9c2b6', 'iron', .002)
            n.rods([(cx+s*.03, cy-d-.066, z+.05+dh*.40)], [(cx+s*.03, cy-d-.066, z+.05+dh*.62)], .008, '#c9c2b6', 'iron', 6)
        n.box((cx, cy-d-.16, z+.10+dh), (dw+.14, .17, .026), tc, kind, .008)
    top = z+h
    if band:
        n.box((cx, cy, top-.005), (w+.05, d+.05, .035), tc, kind, .010)
        for s in (-1, 1):                                        # 옥상 난간벽
            n.box((cx, cy+s*(d+.005), top+.085), (w+.03, .032, .075), tc, kind, .008)
            n.box((cx+s*(w+.005), cy, top+.085), (.032, d+.03, .075), tc, kind, .008)
    if roof:
        n.box((cx, cy, top+.028), (w-.03, d-.03, .012), tame(roof, .7, .8), 'plaster', .004)
    else:
        n.box((cx, cy, top+.028), (w-.03, d-.03, .012), '#6f8a72' if seed % 3 == 0 else '#8f8a82', 'pave', .004)
    if w > .5 and d > .35 and band:                              # 옥상 설비
        n.box((cx-w*.42, cy+d*.30, top+.13), (min(.22, w*.24), min(.18, d*.30), .10), mixt(wc, '#b8b0a4', .5), kind, .010)
        for i in range(2 if w > .8 else 1):
            x_ = cx+w*(.18+.36*i)
            n.box((x_, cy+d*.18, top+.105), (.085, .070, .060), '#b9bcbd', 'iron', .008)
            n.rods([(x_, cy+d*.18, top+.165)], [(x_, cy+d*.18, top+.172)], .055, '#5a5f62', 'iron', 12)
    ob = n.bake()
    return ob if bake or g is None else g


def gable(cx, cy, z, w, d, h, c='#4d8f86', trim_='#f4ead8', over=.22, axis='x', g=None, k=.02):
    """맞배지붕. 판판한 기와를 줄지어 이었다. axis는 용마루 방향."""
    n = Net(4)
    t0 = lin(tame(c, .74, .80))
    L, Dp = (w+over, d+over) if axis == 'x' else (d+over, w+over)
    P = (lambda u, v, q: np.stack([cx+u, cy+v, q], -1)) if axis == 'x' else (lambda u, v, q: np.stack([cx-v, cy+u, q], -1))
    m = max(6, int(2*L/.13))
    k_ = max(5, int(math.hypot(Dp, h)/.10))
    r = n.r
    for s in (-1, 1):
        u = LIN(-L, L, m*4+1)
        v = LIN(0, 1, k_*5+1)
        U, V = np.meshgrid(u, v, indexing='ij')
        fu, fv = (U+L)/(2*L)*m, V*k_
        lap = (1-(fv % 1))*0+(fv % 1)
        zz = z+h*(1-V)+.028*(1-lap)*0+.026*(fv % 1)*0+.024*(1-(1-(fv % 1)))
        cu = np.cos((fu % 1-.5)*2*pi)*.012
        G = P(U, s*Dp*V, zz+cu)
        tone = r.uniform(.84, 1.16, (m+2, k_+2))[np.minimum(fu.astype(int), m), np.minimum(fv.astype(int), k_)]
        edge = 1-.34*((fv % 1) > .86)-.20*(np.abs(fu % 1-.02) < .10)
        n.grid(G, np.clip(t0[None, None]*(tone*edge)[..., None], 0, 1), 'tile', flip=(s < 0) == (axis == 'x') if axis == 'x' else (s < 0))
        e = np.stack([P(LIN(-L, L, 2), np.full(2, s*Dp), np.full(2, z+q)) for q in (.02, -.07)])
        n.grid(e, tame(trim_, .7, .85), 'wood', flip=(s > 0) if axis == 'x' else (s > 0))
    for s in (-1, 1):                                            # 박공 벽과 널
        q = L-over*.9
        tri = np.concatenate([P(np.full(1, s*q), np.full(1, a), np.full(1, b)) for a, b in ((-Dp+over*.7, z-.02), (Dp-over*.7, z-.02), (0, z+h-.05))])
        nn = np.array((s, 0, 0)) if axis == 'x' else np.array((0, s, 0))
        n.raw(tri, np.broadcast_to(nn, (3, 3)), [[0, 1, 2]], lin(tame(trim_, .8, .86)), 'plaster')
        for t in (-1, 1):
            a = np.stack([P(np.full(2, s*(L+.005)), np.array([0, t*Dp]), np.array([z+h+dz, z+dz])) for dz in (.03, -.075)])
            n.grid(a, tame(trim_, .7, .80), 'wood')
    a, b = P(np.array([-L-.02]), np.zeros(1), np.array([z+h+.02]))[0], P(np.array([L+.02]), np.zeros(1), np.array([z+h+.02]))[0]
    n.tube([a, (a+b)/2, b], .052, tuple(np.clip(t0*.82, 0, 1)), 'tile', 8)
    n.bake()
    return g


def chapel(x, y, z, s=1.0, rz=0.0, c='#fff8ea', roof='#7f8fa6', door='#8d5533'):
    """종탑이 있는 붉은 벽돌이나 흰 벽의 예배당."""
    def f():
        w = tame(c, .8, .92)
        block(0, .35, 0, .62, .85, 1.05, c, '#ece6da', 1, 1, '#7fa8c0', None, 3, side=True, door=False, band=False)
        gable(0, .35, 1.05, .62, .85, .62, roof, '#ece6da', .10, 'y')
        n = Net(3)
        n.box((0, -.62, .80), (.30, .26, .80), w, 'plaster', .015)
        n.box((0, -.62, 1.62), (.34, .30, .035), '#d8d2c6', 'plaster', .008)
        for q in ((0, -1), (1, 0), (-1, 0)):
            n.box((q[0]*.29, -.62+q[1]*.25, 1.36), (.09 if q[1] else .02, .02 if q[1] else .09, .13), '#33302e', 'wood', .004)
        n.rods([(0, -.62, 1.65)], [(0, -.62, 2.55)], .40, tuple(np.clip(lin(tame(roof, .7, .8)), 0, 1)), 'tile', 4, r2=.012)
        n.rods([(0, -.62, 2.50), (-.075, -.62, 2.72)], [(0, -.62, 2.82), (.075, -.62, 2.72)], .014, '#c9a24a', 'gold', 6)
        n.box((0, -.90, .32), (.155, .03, .30), '#d8d2c6', 'plaster', .01)
        n.box((0, -.93, .30), (.115, .02, .27), door, 'wood', .005)
        n.rods([(0, -.885, .98)], [(0, -.90, .98)], .11, '#5f86a0', 'glass', 16)
        for q in (-1, 1):
            for v in (-.05, .35, .75):
                n.box((q*.625, v+.35, .56), (.012, .075, .20), '#5f86a0', 'glass', .003)
        n.bake()
    clay_wrap(f, x, y, z, rz, s)


def clay_wrap(fn, x, y, z=0, rz=0.0, s=1.0):
    n = {o.name for o in bpy.data.objects}
    fn()
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name not in n:
            o.matrix_world = M @ o.matrix_world


def lighthouse(x, y, z, h=4.0, r=.62, c='#d9443a', trim_='#fff3e0', bands=False):
    """등대. 난간 두른 등롱과 문, 창까지 갖춘 모형(models2.lighthouse)을 키에 맞춰 세운다."""
    from models2 import lighthouse as tower_
    a, b = tame(c, .86, .88), tame(trim_, .6, .92)
    light = float(lin(a) @ np.array((.3, .59, .11))) > .30
    tower_(x, y, z, (.86*h+.83)/5.0, a, '#a8382c' if light else '#ddd6c6', b if bands else None, r=.62*max(.85, min(1.2, r/.58)))


# ------------------------------------------------------------------ 길가 소품
def canopy(n, c, r, h, cols, m=8, sag=.16, drop=.10, oval=1.0):
    """우산살 사이가 살짝 처진 천막 지붕."""
    a = LIN(0, 2*pi, m*8+1)
    f = np.abs(((a/(2*pi)*m) % 1)-.5)*2                          # 1 살, 0 가운데
    t = LIN(0, 1, 9)
    T, A = np.meshgrid(t, a, indexing='ij')
    F = np.broadcast_to(f[None], T.shape)
    R_ = r*T*(1-.045*(1-F)*T)
    Z = h*(1-T**1.7)-sag*.35*(1-F**2)*T*(1-T)*2
    G = np.stack([c[0]+R_*np.cos(A), c[1]+R_*np.sin(A)*oval, c[2]+Z], -1)
    k = (a/(2*pi)*m).astype(int) % m
    col = np.stack([lin(cols[i % len(cols)]) for i in k])[None]*(1-.10*(F < .12))[..., None]*np.where(F > .94, .82, 1)[..., None]
    n.grid(G, np.clip(col, 0, 1), 'cloth', flip=False)
    w = np.stack([G[-1], G[-1]+np.stack([.01*np.cos(a), .01*np.sin(a), -drop*(.55+.45*np.sin(f*pi/2))], 1)])
    n.grid(w, np.clip(col[-1:].repeat(2, 0)*.90, 0, 1), 'cloth')


def parasol(x, y, z, s=1.0, c=('#e8604c', '#fff3dc'), table=True):
    """파라솔과 탁자, 의자."""
    n = Net(2)
    q = [cloth_(v) for v in c]
    n.rods([(0, 0, 0)], [(0, 0, 1.72)], .022, '#d8d2c6', 'wood', 8)
    canopy(n, (0, 0, 1.30), .88, .38, q, 8)
    n.ball((0, 0, 1.73), (.030, .030, .045), '#8a5a3c', 'wood', 8)
    if table:
        n.rods([(0, 0, .52)], [(0, 0, .555)], .40, '#c9a070', 'wood', 24)
        n.rods([(0, 0, .0)], [(0, 0, .035)], .22, '#6a6f74', 'iron', 16)
        for i, a in enumerate((-2.5, -.75, .85, 2.4)):
            u, v = .66*math.cos(a), .60*math.sin(a)
            n.box((u, v, .30), (.115, .115, .016), '#b98a5a', 'wood', .006, rz=a)
            n.rods([(u+p*.09, v+w*.09, .29) for p in (-1, 1) for w in (-1, 1)], [(u+p*.11, v+w*.11, 0) for p in (-1, 1) for w in (-1, 1)], .011, '#5a5f64', 'iron', 5)
            n.box((u+.115*math.cos(a), v+.115*math.sin(a), .46), (.012, .11, .10), '#b98a5a', 'wood', .006, rz=a)
    put(n.bake(), x, y, z, 0, s)


def goods_(n, x0, x1, y0, y1, z, cols, r, k=None, sz=.055):
    """소복이 쌓은 과일과 물건."""
    m = max(2, int((x1-x0)/(sz*1.8)))
    w = max(1, int((y1-y0)/(sz*1.7)))
    for i in range(m):
        c = lin(cols[(i*3//m) % len(cols)])
        for j in range(w):
            for h in range(2 if (i+j) % 2 else 1):
                q = sz*r.uniform(.88, 1.12)
                n.ball((x0+(x1-x0)*(i+.5+r.uniform(-.1, .1))/m, y0+(y1-y0)*(j+.5)/w, z+sz*(.8+1.1*h)), (q, q, q*.92), tuple(np.clip(c*r.uniform(.78, 1.10), 0, 1)), 'glaze', 8)


def stall(x, y, z, s=1.0, rz=0.0, c=('#e8504a', '#fff3dc'), goods=('#e8504a', '#ff8a3a', '#ffc93d'), seller=0):
    """줄무늬 차양을 친 좌판. 나무 궤짝마다 물건이 소복하고 주인이 서 있다."""
    if seller is not None:
        person(x+.05*s, y+.50*s, z, 1.42*s, seller, rz)
    n = Net(3)
    r = n.r
    q = [cloth_(v) for v in c]
    g_ = [tame(v, .86, .84) for v in goods]
    for i in range(9):                                           # 널빤지로 짠 앞판
        n.box((-.92+.23*i, -.44, .30), (.110, .018, .30), OAK3[i % 3], 'wood', .006)
    n.box((0, 0, .30), (1.02, .42, .28), '#7a5236', 'wood', .01)
    n.box((0, -.04, .615), (1.08, .52, .022), '#a5774f', 'wood', .008)
    for i in range(3):
        u = -.70+.70*i
        n.box((u, -.10, .675), (.32, .34, .042), '#8d6440', 'wood', .006)
        n.box((u, -.10, .70), (.29, .31, .03), '#4a3424', 'wood', .004)
        goods_(n, u-.27, u+.27, -.38, .18, .70, [g_[i % len(g_)]], r)
    P = [(p*1.02, v, 0) for p in (-1, 1) for v in (.50, -.50)]
    n.rods(P, [(a, b, 2.18 if b > 0 else 1.86) for a, b, _ in P], .024, '#8a5f40', 'wood', 7)
    m = 14
    for i in range(m):                                           # 차양 천
        u = LIN(-1.12+2.24*i/m, -1.12+2.24*(i+1)/m, 3)
        v = LIN(0, 1, 8)
        U, V = np.meshgrid(u, v, indexing='ij')
        Z = 2.20-.42*V**1.2+.030*np.sin(pi*V)*-1
        c_ = q[i % len(q)]
        n.grid(np.stack([U, .58-1.36*V, Z], -1), c_, 'cloth')
        e = LIN(-1.12+2.24*i/m, -1.12+2.24*(i+1)/m, 5)
        n.grid(np.stack([np.stack([e, np.full(5, -.78), np.full(5, 1.78)], 1), np.stack([e, np.full(5, -.80), 1.78-.10-.05*np.sin(LIN(0, pi, 5))], 1)]), mul(c_, .9), 'cloth')
    put(n.bake(), x, y, z, rz, s)


OAK3 = ('#8f6444', '#7f573a', '#9c7050')


def wheel(n, c, r, w=.03, col='#5a3d2a', spokes=10, hub='#8a6a48', kind='wood'):
    """살이 있는 수레바퀴(축은 y)."""
    a = LIN(0, 2*pi, 29)
    c = np.array(c, float)
    n.tube(np.stack([c[0]+r*np.cos(a), np.full(29, c[1]), c[2]+r*np.sin(a)], 1), w, col, kind, 7, cap=False)
    b = LIN(0, 2*pi, spokes+1)[:-1]
    n.rods(np.broadcast_to(c, (spokes, 3)), np.stack([c[0]+r*np.cos(b), np.full(spokes, c[1]), c[2]+r*np.sin(b)], 1), w*.45, col, kind, 5)
    n.rods([c-[0, .05, 0]], [c+[0, .05, 0]], w*1.8, hub, 'iron', 10)


def cart(x, y, z, s=1.0, rz=0.0, c=('#ff8a3a', '#fff3dc'), goods=('#ff8a3a', '#ffc247', '#e8503a')):
    """차양 단 손수레."""
    n = Net(3)
    q = [cloth_(v) for v in c]
    n.box((0, 0, .52), (.64, .36, .14), '#9a6a44', 'wood', .012)
    for i in range(6):
        n.box((-.53+.212*i, -.365, .52), (.100, .012, .13), OAK3[i % 3], 'wood', .005)
    n.box((0, 0, .675), (.68, .40, .018), '#6f4a32', 'wood', .006)
    n.box((0, 0, .72), (.62, .34, .035), '#8d6440', 'wood', .006)
    goods_(n, -.56, .56, -.28, .28, .73, [tame(v, .86, .84) for v in goods], n.r, sz=.062)
    for v in (-.42, .42):
        for u in (-.36, .36):
            wheel(n, (u, v, .27), .25, .026)
    n.rods([(.64, -.22, .56), (.64, .22, .56), (1.02, -.24, .72)], [(1.02, -.24, .72), (1.02, .24, .72), (1.02, .24, .72)], .020, '#6f4a32', 'wood', 6)
    P = [(p*.58, v, .68) for p in (-1, 1) for v in (-.32, .32)]
    n.rods(P, [(a, b, 1.52) for a, b, _ in P], .018, '#8a5f40', 'wood', 6)
    canopy(n, (0, 0, 1.46), .86, .30, q, 10, oval=.74)
    put(n.bake(), x, y, z, rz, s)


def lamp(pts, h=1.5):
    """주철 가로등."""
    n = Net(2)
    k = '#30373c'
    for x, y, z in pts:
        n.rods([(x, y, z), (x, y, z+.06), (x, y, z+.16)], [(x, y, z+.06), (x, y, z+.16), (x, y, z+h)], [.105, .075, .030], k, 'iron', 12, r2=[.095, .045, .022])
        n.rods([(x, y, z+h*.55), (x, y, z+h-.02)], [(x, y, z+h*.55+.03), (x, y, z+h+.02)], [.036, .060], k, 'iron', 12)
        n.rods([(x, y, z+h+.02)], [(x, y, z+h+.26)], .075, '#ffdf9a', 'glow', 6, r2=.110)
        a = LIN(0, 2*pi, 7)[:-1]
        n.rods(np.stack([x+.078*np.cos(a), y+.078*np.sin(a), np.full(6, z+h+.02)], 1), np.stack([x+.114*np.cos(a), y+.114*np.sin(a), np.full(6, z+h+.26)], 1), .009, k, 'iron', 5)
        n.rods([(x, y, z+h+.26)], [(x, y, z+h+.38)], .150, k, 'iron', 12, r2=.030)
        n.ball((x, y, z+h+.41), .026, k, 'iron', 8)
    n.bake()


def flags(pts, cols=('#e8604c', '#4f94d0', '#ffd04a'), h=2.0):
    """바람에 나부끼는 깃발."""
    n = Net(2)
    for i, (x, y, z) in enumerate(pts):
        n.rods([(x, y, z)], [(x, y, z+h)], .024, '#b9b2a6', 'iron', 8, r2=.017)
        n.ball((x, y, z+h+.03), .040, '#c9a24a', 'gold', 8)
        u, v = np.meshgrid(LIN(0, 1, 17), LIN(0, 1, 7), indexing='ij')
        w = .085*np.sin(u*7.5+i*1.3+v*.8)*u**.7
        G = np.stack([x+.02+.84*u, y-.02+w, z+h-.06-.46*v-.09*u**1.4+.02*np.sin(u*6+i)], -1)
        c = lin(cloth_(cols[i % len(cols)]))*(1+.35*np.cos(u*7.5+i*1.3+v*.8))[..., None]*.86
        n.grid(G, np.clip(c, 0, 1), 'cloth')
        n.grid(G+[0, .012, 0], np.clip(c*.8, 0, 1), 'cloth', part=n.p, flip=True)
    n.bake()


def bench(x, y, z, s=1.0, rz=0.0):
    """등받이 긴 의자."""
    n = Net(2)
    for i in range(4):
        n.box((0, -.13+.10*i, .36), (.62, .042, .018), OAK3[i % 3], 'wood', .007)
    for i in range(3):
        n.box((0, .235+.030*i, .50+.115*i), (.62, .014, .042), OAK3[(i+1) % 3], 'wood', .007, tilt=-.25)
    for q in (-1, 1):
        n.tube([(q*.50, -.16, 0), (q*.50, -.16, .34), (q*.50, .20, .34), (q*.50, .32, .84)], .020, '#3a4044', 'iron', 7)
        n.tube([(q*.50, .26, 0), (q*.50, .20, .34)], .020, '#3a4044', 'iron', 7)
        n.tube([(q*.60, -.18, .36), (q*.60, -.17, .56), (q*.60, .24, .58)], .016, '#3a4044', 'iron', 6)
    put(n.bake(), x, y, z, rz, s)


# ------------------------------------------------------------------ 배와 탈것
def hull(n, L, W_, D_, col, deck='#b98a5a', sheer=.16, stern=.62, bow=2.2, draft=.30, stripe=None, rim='#e8e0d0', plank=False, kind='glaze', sec=.55):
    """배의 몸통. 뱃머리는 +X. 윗변의 높이를 돌려주는 함수를 준다."""
    u, v = LIN(-1, 1, 49), LIN(0, 1, 15)
    U, V = np.meshgrid(u, v, indexing='ij')
    w = np.where(U > 0, 1-np.abs(U)**bow, 1-(1-stern)*np.abs(U)**2.4)
    top = lambda a: D_+sheer*np.where(a > 0, np.abs(a)**2.0*1.25, np.abs(a)**2.2*.55)
    ZT = top(U)
    kz = -draft*(1-np.clip(U, 0, 1)**3*.9)
    Z = kz+(ZT-kz)*V
    y = W_*w*np.sin(np.clip(V, 0, 1)*pi/2)**sec
    X = L*U+.10*L*np.clip(U, 0, 1)**3*(V-.6)
    c = np.broadcast_to(lin(col), (*U.shape, 3)).copy()
    if plank:
        c = c*(1-.26*((V*7) % 1 < .14))[..., None]*(.88+.24*fuzz(U*3, np.floor(V*7), 3.0, 4))[..., None]
    if stripe:
        c = np.where(((V > .80) & (V < .90))[..., None], lin(stripe), c)
    c = np.where((V < .34)[..., None], c*.62+lin('#5a2a22')*.12, c)
    for s in (-1, 1):
        n.grid(np.stack([X, s*y, Z], -1), np.clip(c, 0, 1), kind, flip=s > 0, part=n.p+1 if s < 0 else n.p)
    st = np.stack([np.stack([X[0], s*y[0], Z[0]], -1) for s in (-1, 1)])
    n.grid(st, np.clip(c[0][None].repeat(2, 0)*.9, 0, 1), kind, part=n.p, flip=True)
    e = np.stack([X[:, -1], y[:, -1], ZT[:, -1]], -1)
    for s in (-1, 1):
        n.tube(e*[1, s, 1], .026*max(1, W_/.4), rim, 'wood' if plank else 'glaze', 6, cap=False)
    inn = np.stack([np.stack([X[:, -1]*.985, s*y[:, -1]*.93, ZT[:, -1]-.075], -1) for s in LIN(-1, 1, 5)])
    dk = lin(deck)*np.where((np.arange(49) % 2 == 0)[None, :, None], 1.0, .90)
    n.grid(inn, np.clip(np.broadcast_to(dk, (5, 49, 3)), 0, 1), 'wood', flip=True)
    return lambda a: float(top(np.array(a)))


def boat(x, y, z, s=1.0, rz=0.0, hull_='#ff7a5c', trim='#fff6e6', cabin='#fff6e6', roof='#4fb7c5', hull=None):
    """작은 고깃배. 조타실과 돛대, 그물과 부표가 있다."""
    c = hull if isinstance(hull, str) else hull_
    n = Net(int(abs(x*7+y*3)) % 9+1)
    HULL(n, 1.02, .36, .30, '#e4e0d6', '#8f7a5c', .17, .66, 2.4, .16, tame(c, .84, .80), tame(c, .84, .72))
    cb, rf = tame(cabin, .5, .92), tame(roof, .76, .74)
    n.box((-.36, 0, .47), (.23, .200, .22), cb, 'glaze', .012)
    n.box((-.36, 0, .705), (.27, .235, .020), rf, 'glaze', .008)
    for q in (-1, 1):
        for u in (-.45, -.27):
            n.box((u, q*.202, .55), (.066, .004, .070), '#3f5a68', 'glass', .002)
    n.box((-.128, 0, .56), (.004, .145, .075), '#3f5a68', 'glass', .002)
    n.rods([(-.30, 0, .72), (.42, 0, .27)], [(-.30, 0, 1.20), (.42, 0, .98)], [.012, .020], ['#c9c4ba', '#8a6a48'], 'iron', 7)
    n.rods([(.42, 0, .92), (.42, 0, .94), (-.30, 0, 1.12)], [(.95, 0, .50), (-.28, 0, .74), (-.44, 0, 1.12)], .006, '#5a5650', 'iron', 4)
    n.ball((-.30, 0, 1.21), .026, '#ffdf9a', 'glow', 8)
    for i, a in enumerate((-.62, -.10, .30)):                    # 옆구리에 매단 고무
        n.rods([(a, -.375+.05*max(0, a), .10)], [(a, -.375+.05*max(0, a), .24)], .042, '#24262a', 'hair', 9)
    r = n.r
    for i in range(16):                                          # 사려 둔 그물
        a = i*.8
        n.ball((.16+.10*math.cos(a), .02+.09*math.sin(a), .26+.012*(i % 4)), (.055, .050, .030), ('#3f7a6a', '#2f6a5c')[i % 2], 'straw', 7)
    for a, b, k in ((.42, -.12, '#d8702a'), (.52, .05, '#e0b03a'), (.60, -.05, '#d8702a')):
        n.ball((a, b, .30), .052, k, 'glaze', 9)
    put(n.bake(), x, y, z-.02, rz, s)


HULL = hull


def yacht(pts, seed=1):
    """흰 돛단배들. (x, y, 크기, 돛 색)"""
    for i, (x, y, s, *q) in enumerate(pts):
        c = q[0] if q else '#fffaf0'
        n = Net(seed+i)
        HULL(n, .74, .22, .17, '#e8e4da', '#b98a5a', .07, .72, 1.9, .10, tame(c, .8, .7) if lin(c).min() < .7 else '#2f4a6a')
        n.box((-.18, 0, .21), (.20, .105, .045), '#e8e4da', 'glaze', .02)
        n.box((-.18, -.106, .215), (.14, .003, .016), '#3f5a68', 'glass', .001)
        n.rods([(.06, 0, .10), (.06, 0, .36)], [(.06, 0, 1.92), (-.56, 0, .34)], [.014, .011], '#c9c4ba', 'iron', 7)
        sail = lin(cloth_(c))
        for tri, bow in (((( .045, .40), (-.56, .40), (.055, 1.86)), .13), (((.085, .30), (.70, .27), (.080, 1.60)), .11)):
            a, b, t_ = (np.array((p[0], p[1])) for p in tri)
            U, V = np.meshgrid(LIN(0, 1, 13), LIN(0, 1, 15), indexing='ij')
            P = a+(b-a)*(U*(1-V))[..., None]+(t_-a)*V[..., None]
            Y = -bow*np.sin(pi*np.clip(U, 0, 1))*np.sin(pi*np.clip(V*.9+.08, 0, 1))*(1-V*.4)
            G = np.stack([P[..., 0], Y, P[..., 1]], -1)
            cc = np.clip(sail*(1-.10*((V*6) % 1 < .10))[..., None], 0, 1)
            n.grid(G, cc, 'cloth', flip=(b-a)[0] > 0)
            n.grid(G+[0, .010, 0], np.clip(cc*.86, 0, 1), 'cloth', part=n.p, flip=(b-a)[0] < 0)
        n.rods([(.06, 0, 1.90), (.06, 0, 1.90)], [(.78, 0, .24), (-.72, 0, .22)], .0045, '#6a665e', 'iron', 4)
        put(n.bake(), x, y, .01, .12*(-1)**i, s)


def ship(x, y, z, s=1.0, rz=0.0, sail='#e8953e', hull='#a8683f'):
    """황포돛배. 널을 이은 배에 황토물 들인 네모 돛 두 폭."""
    n = Net(3)
    HULL(n, 1.22, .42, .34, tame(hull, .7, .62), '#9c7048', .24, .70, 2.6, .20, None, '#6f4a32', True, 'wood')
    c = lin(tame(sail, .80, .70))
    for u, h, w in ((-.52, 1.95, .44), (.44, 2.45, .56)):
        n.rods([(u, .03, .16)], [(u, .03, h+.12)], .030, '#6a4a32', 'wood', 8, r2=.020)
        U, V = np.meshgrid(LIN(-1, 1, 15), LIN(0, 1, 19), indexing='ij')
        hw = w*(1.03-.18*V)
        Y = -.17*(1-U**2*.75)*np.sin(pi*np.clip(V*.92+.05, 0, 1))-.02+.012*np.sin(V*6*2*pi)
        G = np.stack([u+U*hw, Y, .56+(h-.56)*V], -1)
        cc = np.clip(c*(.90+.22*fuzz(U*2+u, V*3, 3, 5))[..., None]*(1-.16*(np.abs(U*4 % 1-.5) > .46))[..., None], 0, 1)
        n.grid(G, cc, 'cloth')
        n.grid(G+[0, .012, 0], np.clip(cc*.82, 0, 1), 'cloth', part=n.p, flip=True)
        for j in range(6):                                       # 활대
            n.tube(G[:, j*3+1 if j < 6 else -1]+[0, -.016, 0], .013, '#4f3524', 'wood', 5)
    n.rods([(-1.05, 0, .50)], [(-1.22, .10, -.12)], .030, '#6a4a32', 'wood', 6)
    for a, b in ((-.05, .10), (.02, -.10)):
        n.ball((a, b, .36), (.085, .080, .095), '#6a4a34', 'glaze', 10)
    put(n.bake(), x, y, z-.03, rz, s)


def skiff(n, c='#8d6440', L=1.25, W_=.34):
    HULL(n, L, W_, .24, c, '#a5774f', .22, .55, 2.6, .12, None, '#6f4a32', True, 'wood')
    for u in (-.55, .0, .50):
        n.box((u*L, 0, .235), (.055, W_*.86, .014), '#a5774f', 'wood', .004)


def boatman(x, y, z, s=1.0, rz=0.0, k=0):
    """나무 나룻배와 삿대를 쥔 사공."""
    import figures

    def f():
        n = Net(2)
        skiff(n)
        n.rods([(.36, -.42, -.25)], [(.70, -.12, 1.62)], .018, '#b08a58', 'wood', 6)
        n.bake()
        figures.char(.52, .04, .17, .70, .25, ('#ece4d4', '#d8c8a8', '#b8c4c8', '#c9b48a')[k % 4], 'straw' if k % 2 else 'bun', hands=((-.10, -.42, .92), (.16, -.40, 1.22)), pants='#d8ccb4', trad=True)
    clay_wrap(f, x, y, z, rz, s)


def canoe(x, y, z, s=1.0, rz=0.0, k=0):
    """카약과 노 젓는 사람."""
    import figures

    def f():
        n = Net(2)
        c = ('#c8502e', '#2f7a8a', '#c99a2e', '#4a7a3a')[k % 4]
        u = LIN(-1, 1, 41)
        a = LIN(0, 2*pi, 21)
        U, A = np.meshgrid(u, a, indexing='ij')
        w = (1-np.abs(U)**2.4)**.8
        n.grid(np.stack([1.10*U, .23*w*np.cos(A), .13+.13*np.abs(U)**3+.115*(w+.05)*np.sin(A)], -1), np.clip(np.where((np.sin(A) > .25)[..., None], lin(c), lin('#e4e0d6')), 0, 1), 'glaze', loop=True, flip=True)
        n.tube(np.stack([.27*np.cos(a)-.05, .135*np.sin(a), np.full(21, .245)], 1), .020, '#26282c', 'hair', 6, cap=False)
        n.rods([(-.34, -.56, .28)], [(.18, .56, .66)], .013, '#26282c', 'iron', 6)
        for p, q in (((-.36, -.62, .26), -1), ((.21, .62, .68), 1)):
            n.ball(p, (.045, .125, .060), '#d8a03a', 'glaze', 9)
        n.bake()
        figures.char(-.05, 0, .10, .56, .55, ('#d8702a', '#c8a02a', '#3f7fa0', '#a83a30')[k % 4], 'cap' if k % 2 else 'short', hands=((-.50, -.42, .72), (.44, -.36, .92)), sit=True, pants='#3f4a5a', vest='#d8702a')
    clay_wrap(f, x, y, z, rz, s)


def ferry(x, y, s=1.4, rz=.08, z=-.02):
    """이층 유람선."""
    n = Net(3)
    HULL(n, 1.30, .44, .30, '#ebe6dc', '#8f9a8c', .16, .80, 2.8, .14, '#2f5a86', '#2f5a86')
    for j, (L, W_, zz) in enumerate(((.92, .35, .32), (.62, .29, .68))):
        n.box((-.10, 0, zz+.15), (L, W_, .15), '#ebe6dc', 'glaze', .015)
        n.box((-.08, 0, zz+.325), (L+.08, W_+.05, .018), '#d8d2c6', 'glaze', .006)
        m = int(L/.115)
        for i in range(m):
            u = -.10-L+.07+(2*L-.14)*(i+.5)/m
            for q in (-1, 1):
                n.box((u, q*(W_+.002), zz+.17), (.040, .003, .065), '#3f5a68', 'glass', .001)
        for q in (-.18, 0, .18):
            n.box((-.10+L+.002, q*W_/.35, zz+.17), (.003, .06, .065), '#3f5a68', 'glass', .001)
    P = np.array([(-.70+.13*i, q*.32, 1.025) for i in range(11) for q in (-1, 1)])
    n.rods(P, P+[0, 0, .13], .007, '#c9c4ba', 'iron', 5)
    n.rods([(-.70, q*.32, 1.155) for q in (-1, 1)], [(.60, q*.32, 1.155) for q in (-1, 1)], .009, '#c9c4ba', 'iron', 5)
    n.rods([(-.30, 0, 1.0)], [(-.34, 0, 1.36)], .080, '#c8502e', 'glaze', 14)
    n.rods([(-.335, 0, 1.31)], [(-.342, 0, 1.38)], .083, '#2a2c30', 'glaze', 14)
    n.rods([(.30, 0, 1.0)], [(.30, 0, 1.55)], .013, '#c9c4ba', 'iron', 6)
    for i in range(8):
        a = -.70+.18*i
        n.ball((a, -.36, 1.10), .020, ('#c8502e', '#ebe6dc')[i % 2], 'glaze', 7)
    put(n.bake(), x, y, z, rz, s)


def gondola(x, y, z, s=1.0, c='#e8504a', faces=True):
    """케이블카 한 칸. 큰 창으로 손님이 내다본다. 꼭대기가 (x, y, z)."""
    n = Net(3)
    q = tame(c, .86, .80)
    n.box((0, 0, .02), (.16, .035, .035), '#4a5054', 'iron', .008)
    n.tube([(0, 0, .0), (0, .10, -.20), (0, .10, -.38), (0, 0, -.52)], .024, '#4a5054', 'iron', 7)
    n.box((0, 0, -.545), (.50, .36, .030), '#d8d4ca', 'glaze', .015)
    n.box((0, 0, -1.30), (.52, .38, .16), q, 'glaze', .05)
    n.box((0, 0, -1.115), (.53, .39, .018), '#d8d4ca', 'glaze', .006)
    n.box((0, 0, -1.475), (.47, .33, .030), '#3a3e42', 'iron', .010)
    for u in (-.50, -.17, .17, .50):
        for v in (-.36, .36):
            n.box((u, v, -.84), (.022, .018, .28), q, 'glaze', .005)
    for v in (-.12, .12):
        n.box((.50, v, -.84), (.018, .020, .28), q, 'glaze', .005)
        n.box((-.50, v, -.84), (.018, .020, .28), q, 'glaze', .005)
    n.box((0, .345, -.84), (.49, .006, .27), '#6f94a6', 'glass', .002)
    n.box((-.485, 0, -.84), (.006, .34, .27), '#6f94a6', 'glass', .002)
    if faces:
        for i, u in enumerate((-.30, .02, .31)):
            n.ball((u, -.06, -.86), (.075, .080, .092), '#e0ac88', 'skin', 10)
            n.ball((u, -.02, -.825), (.082, .084, .080), ('#2a201e', '#4a3326', '#1f1a1c')[i], 'hair', 10)
            n.ball((u, -.02, -1.06), (.120, .095, .130), ('#c8a03a', '#4a7a9a', '#b85a6a')[i], 'cloth', 10)
            for k in (-1, 1):
                n.ball((u+k*.027, -.135, -.855), (.010, .008, .013), '#1c1614', 'bead', 6)
    put(n.bake(), x, y, z, 0, s)


def gondolas(a, b, n=3, sag=.4, cols=('#e8504a', '#ffc93d', '#4f94d0'), s=1.0, first=.2, last=.8):
    """줄에 매달린 케이블카."""
    a, b = np.array(a, float), np.array(b, float)
    f = lambda t: a+(b-a)*t-np.array((0, 0, sag*math.sin(pi*t)))
    g = Net(3)
    for v in (-.06, .06):
        g.tube([f(t)+np.array((0, v, 0)) for t in LIN(0, 1, 25)], .016, '#2f3438', 'iron', 6)
    g.bake()
    for i, t in enumerate(LIN(first, last, n)):
        gondola(*f(t), s, cols[i % len(cols)])


def warship(x, y, z, s=1.0, rz=0.0, roof='#4d6f92'):
    """판옥선. 두 겹 갑판에 노가 줄지어 있고 가운데 장대가 섰다."""
    def f():
        n = Net(4)
        HULL(n, 1.72, .56, .40, '#7a5236', '#8f6444', .30, .86, 3.4, .20, None, '#5d3c2a', True, 'wood')
        n.box((0, 0, .60), (1.42, .66, .025), '#8f6444', 'wood', .006)
        for q in (-1, 1):                                        # 방패판
            for i in range(14):
                n.box((-1.30+.20*i, q*.66, .76), (.092, .018, .15), OAK3[i % 3], 'wood', .005)
                if i % 2:
                    n.box((-1.30+.20*i, q*.68, .79), (.035, .006, .035), '#241a16', 'wood', .002)
            m = 8
            P = np.array([(-1.10+.31*i, q*.56, .46) for i in range(m)])
            n.rods(P, P+[-.16, q*.55, -.50], .018, '#a5774f', 'wood', 5)
            for p in P:
                n.box(p+[-.17, q*.585, -.53], (.045, .055, .012), '#a5774f', 'wood', .004)
        for i in range(7):
            n.box((1.42, -.57+.19*i, .76), (.018, .088, .15), OAK3[i % 3], 'wood', .005)
        n.box((0, 0, .92), (1.38, .62, .020), '#9c7048', 'wood', .006)
        n.rods([(-.80, 0, .9)], [(-.80, 0, 2.75)], .034, '#6a4a32', 'wood', 8)
        U, V = np.meshgrid(LIN(-1, 1, 13), LIN(0, 1, 15), indexing='ij')
        G = np.stack([-.80+U*.50*(1-.1*V), -.14*(1-U**2*.7)*np.sin(pi*(V*.9+.05))-.03, 1.35+1.25*V], -1)
        n.grid(G, np.clip(lin('#cbb894')*(1-.18*((V*5) % 1 < .1))[..., None], 0, 1), 'cloth')
        n.grid(G+[0, .012, 0], '#a89878', 'cloth', part=n.p, flip=True)
        n.bake()
        from craft import hall
        hall(.42, 0, .93, .36, .30, .50, 2, (.24, .24, .40, .16, .16), 3, True, False, True, tile=roof)
        flags([(1.15, 0, .92)], ('#c8a03a',), 1.2)
    clay_wrap(f, x, y, z, rz, s*.98)


def bike(x, y, z, s=1.0, rz=0.0, c='#e8604c', rider=None):
    """자전거. 앞은 -X. rider를 주면 사람이 탔다."""
    import figures

    def f():
        n = Net(2)
        k = tame(c, .84, .74)
        for u in (-.44, .44):
            a = LIN(0, 2*pi, 33)
            n.tube(np.stack([u+.285*np.cos(a), 0*a, .30+.285*np.sin(a)], 1), .021, '#26282a', 'hair', 7, cap=False)
            n.tube(np.stack([u+.255*np.cos(a), 0*a, .30+.255*np.sin(a)], 1), .009, '#b9bcbd', 'iron', 5, cap=False)
            b = LIN(0, 2*pi, 15)[:-1]
            n.rods(np.broadcast_to((u, 0, .30), (14, 3)), np.stack([u+.25*np.cos(b), 0*b, .30+.25*np.sin(b)], 1), .0035, '#b9bcbd', 'iron', 3)
        J = dict(h=(-.33, 0, .70), b=(.02, 0, .28), s_=(.16, 0, .72), r=(.44, 0, .30), f=(-.44, 0, .30))
        for a, b in (('h', 'b'), ('h', 's_'), ('b', 's_'), ('b', 'r'), ('s_', 'r'), ('h', 'f')):
            n.rods([J[a]], [J[b]], .017, k, 'glaze', 7)
        n.rods([(.16, 0, .72), (-.33, 0, .70)], [(.18, 0, .80), (-.31, 0, .88)], .013, '#b9bcbd', 'iron', 6)
        n.box((.19, 0, .815), (.105, .045, .020), '#2a2624', 'glaze', .012)
        n.tube([(-.24, -.21, .86), (-.31, -.13, .90), (-.31, .13, .90), (-.24, .21, .86)], .012, '#b9bcbd', 'iron', 6)
        n.rods([(.02, -.05, .28)], [(.02, .05, .28)], .075, '#6a6e72', 'iron', 14)
        n.bake()
        if rider is not None:
            v = ('#c8443a', '#3f7fa0', '#c8a03a', '#5b8f5c')[int(rider) % 4]
            figures.rider_(.17, 0, .80, .62, v, int(rider))
    clay_wrap(f, x, y, z, rz, s)


def train_(*a, **k):
    raise NotImplementedError


# ------------------------------------------------------------------ 하늘과 빛
UPV = np.array((0, clay.SE, clay.CE))                            # 화면의 위쪽
TOV = np.array((0, -clay.CE, clay.SE))                           # 보는 이 쪽


def moon(x, y, z, r=1.7, c='#ffe58a'):
    """보름달. 옅은 바다 무늬가 어린다."""
    z = clay.sky(x, y, z, r*1.02)
    g = Net(3)
    a, b = np.linspace(-pi/2, pi/2, 61), np.linspace(0, 2*pi, 97)
    U = np.stack([np.cos(a)[:, None]*np.cos(b), np.cos(a)[:, None]*np.sin(b), np.sin(a)[:, None]*np.ones_like(b)], -1)
    u, v = U[..., 0], (U*UPV).sum(-1)
    d = np.zeros_like(u)
    for p, q, k, w in ((-.36, .34, .30, 1), (.10, .44, .22, .9), (-.46, -.06, .26, .8), (.42, .18, .20, .9), (.34, -.14, .17, .7), (-.12, -.42, .20, .5)):
        e = np.hypot(u-p, v-q)+(fuzz(u, v, 4.5, 5, 3)-.5)*.30
        d = np.maximum(d, w*np.clip((k-e)/.10, 0, 1))
    f = fuzz(u, v, 7, 8, 3)
    col = lin('#edc766')*(1-d[..., None])+lin('#c0923f')*d[..., None]
    for p, q, k in ((.22, -.58, .055), (-.30, -.70, .040), (.62, -.30, .035), (.05, .02, .03)):
        e = np.hypot(u-p, v-q)
        col = np.where((e < k)[..., None], col*1.12, np.where((e < k*1.5)[..., None], col*.86, col))
    col = col*(.90+.18*f)[..., None]
    g.grid(np.array((x, y, z))+U*r, np.clip(col, 0, 1), 'glow', flip=True)
    g.bake(glaze('moonlight', .6, .1, 0, bump=0, glow=.22))


def stars(*p, s=1.0, c='#ffd84d'):
    """빛나는 별. 다섯 모가 도톰하다."""
    n = Net(2)
    for i, q in enumerate(p):
        k = .20*s*(1 if i % 2 else 1.22)
        q = np.array((q[0], q[1], clay.sky(q[0], q[1], q[2], k)), float)
        a = pi/2+LIN(0, 2*pi, 11)+(.16 if i % 2 else -.12)
        R_ = np.where(np.arange(11) % 2 == 0, 1.0, .46)*k
        ring = q+np.cos(a)[:, None]*R_[:, None]*np.array((1, 0, 0))+np.sin(a)[:, None]*R_[:, None]*UPV
        top = q+TOV*k*.42
        for j in range(10):
            V = np.stack([top, ring[j], ring[j+1]])
            m = np.cross(V[1]-V[0], V[2]-V[0])
            m = m/np.linalg.norm(m)
            m = m if m @ TOV > 0 else -m
            n.raw(V, np.broadcast_to(m, (3, 3)), [[0, 1, 2]], mul('#ffd23e', .96+.30*(j % 2)), 'glow', part=n.p+1 if j == 0 else n.p)
    n.bake(glaze('starlight', .5, .1, 0, bump=0, glow=.40))


def firework(x, y, z, r=.7, cols=('#ff6f8f', '#ffd04a', '#7fd0ff')):
    """불꽃놀이. 불티가 둥글게 퍼지며 끝이 살짝 처진다."""
    z = clay.sky(x, y, z, r*1.38)
    n = Net(int(abs(x*10+y*7)) % 90+1)
    g = n.r
    q = np.array((x, y, z), float)
    X_ = np.array((1., 0, 0))
    for k, (m, R_, c) in enumerate(((22, 1.0, cols[0]), (15, .66, cols[1 % len(cols)]), (8, .36, cols[2 % len(cols)]))):
        a = (np.arange(m)+g.uniform(-.18, .18, m))*2*pi/m+k*.4
        L = R_*r*1.30*g.uniform(.90, 1.06, m)
        d = np.cos(a)[:, None]*X_+np.sin(a)[:, None]*UPV
        f = TOV*(.05*(3-k))*r
        P = [q+f+d*(L*u)[:, None]-UPV*(.16*r*R_*u*u) for u in (.34, .66, 1.0)]
        cc = lin(c)
        n.rods(P[0], P[1], .016*r**.5, tuple(np.clip(cc*.80, 0, 1)), 'glow', 5, part=n.p+1, r2=.022*r**.5)
        n.p += 1
        n.rods(P[1], P[2], .022*r**.5, tuple(np.clip(cc*.96+.03, 0, 1)), 'glow', 5, part=n.p, r2=.030*r**.5)
        for p_ in P[2]:
            n.ball(p_, .050*r**.5, tuple(np.clip(cc*.7+.36, 0, 1)), 'glow', 8, part=n.p)
    n.ball(q+TOV*.2*r, .07*r**.5, '#fff6da', 'glow', 8)
    n.bake(glaze('sparkle', .5, .1, 0, bump=0, glow=.95))


def rainbow(x, y, z, r=2.4, w=.13):
    """무지개. 일곱 빛깔이 부드럽게 이어진 얇은 띠."""
    z = min(z, clay.sky(x, y, 99)-r-w*3.3)
    n = Net(3)
    a = LIN(.04, pi-.04, 61)
    cs = ['#c8443a', '#d8802e', '#d8bc3a', '#5fa04a', '#3f86a8', '#3f5a9a', '#7a4f92']
    m = 29
    t = LIN(0, 1, m)
    W_ = w*7*.92
    C_ = np.stack([np.interp(t*(len(cs)-1), np.arange(len(cs)), [lin(c)[k] for c in cs]) for k in range(3)], -1)
    R_ = r+W_*.5-W_*t
    A, Q = np.meshgrid(a, R_, indexing='ij')
    G = np.stack([x+Q*np.cos(A), np.full(A.shape, y)-.05*np.sin(np.broadcast_to(t[None]*pi, A.shape)), z+Q*np.sin(A)], -1)
    n.grid(G, np.clip(np.broadcast_to(C_[None]*.92+.03, (*A.shape, 3)), 0, 1), 'glow', flip=True)
    n.grid(G+[0, .06, 0], np.clip(np.broadcast_to(C_[None]*.6+.1, (*A.shape, 3)), 0, 1), 'glow', part=n.p)
    n.bake(glaze('rainbowlight', .6, .1, 0, bump=0, glow=.10))


def puffs_(P, seed=1, c='#f4f4f2', step=.030, sky=False):
    """뭉게뭉게 피어오르는 것. P는 (x, y, z, 크기)."""
    r = random.Random(seed)
    g = C(.05, 0, seed).of('snow')
    for x, y, z, s in P:
        g.add(E((x, y, z), (s, s*.86, s*.80)), c)
        for i in range(12):
            t, v = r.uniform(0, 2*pi), r.uniform(-.35, 1)
            w = math.sqrt(1-v*v)
            k = s*r.uniform(.30, .52)
            g.add(E((x+s*.80*w*math.cos(t), y+s*.66*w*math.sin(t), z+s*.62*v), (k, k*.92, k*.86)), c, .04)
    return g.bake(step, glaze('cloud', .9, .05, 0, bump=0, glow=.03) if sky else None)


def clouds(items, seed=1):
    """뭉게구름. (x, y, z, 크기)"""
    for i, (x, y, z, s) in enumerate(items):
        z = clay.sky(x, y, z, .62*s)
        puffs_([(x-.62*s, y, z-.04*s, .40*s), (x+.04*s, y, z+.10*s, .56*s), (x+.66*s, y, z-.03*s, .42*s), (x+.30*s, y-.10*s, z-.06*s, .40*s), (x-.28*s, y-.08*s, z-.08*s, .38*s)], seed+i*3, sky=True)


VAPOR = lambda: glaze('vapor', .9, .05, 0, bump=0, glow=.05)


def steam(x, y, z, s=1.0, n=3, seed=1):
    """피어오르는 김. 솜처럼 보드라운 뭉치가 하늘거리며 오른다."""
    r = random.Random(seed*7+int(abs(x*13+y*5)) % 5)
    g = C(.06*s, 0, seed).of('snow')
    m = max(1, (n+1)//2)
    for i in range(m):
        q = r.uniform(0, 6)
        x0, y0, h = x+(i-(m-1)/2)*.52*s, y+r.uniform(-.08, .08)*s, r.uniform(.85, 1.10)*(1 if i % 2 == 0 else .78)
        for j in range(9):
            t = j/8
            k = s*(.045+.125*math.sin(min(1, t*1.05)*pi*.80)**1.1)*(1 if t < .92 else .6)
            c = (x0+(.05+.15*t)*s*math.sin(3.4*t+q), y0+.05*s*math.cos(3*t+q), z+.06*s+1.02*s*h*t)
            g.add(E(c, (k, k*.85, k*1.05)), '#e2e6e6')
            for w in range(2 if j > 1 else 0):
                b = r.uniform(0, 6.28)
                g.add(E((c[0]+k*.75*math.cos(b), c[1]-.02, c[2]+k*.75*math.sin(b)), (k*.55, k*.5, k*.5)), '#e8ebea', .03*s)
    g.bake(.022, VAPOR())


def lanterns(P, cols=('#ff6f8f', '#ffc247', '#6fc8a0', '#7fb0f0'), r=.17):
    """줄에 매단 등. 살이 비치는 종이등에 술이 달렸다."""
    n = Net(3)
    P = [np.array(p, float) for p in P]
    L = np.array([p+[0, 0, r*1.35] for p in P])
    if len(L) > 1:
        C_ = smooth(list(L), 5)
        n.tube(C_, .008, '#2a2624', 'iron', 4, cap=False)
    b = LIN(0, 2*pi, 25)
    a = LIN(-1.25, 1.25, 11)
    for i, p in enumerate(P):
        c = lin(cols[i % len(cols)])
        c = np.clip(c*.80+.03, 0, 1)
        f = np.abs(((b/(2*pi)*8) % 1)-.5)*2
        R_ = np.cos(a)[:, None]*r*(1-.05*(1-f))[None]
        G = np.stack([p[0]+R_*np.cos(b), p[1]+R_*np.sin(b), p[2]+np.sin(a)[:, None]*r*1.02*np.ones_like(b)], -1)
        n.grid(G, np.clip(c*np.where(f > .90, .66, 1)[None, :, None]*(1.12-.30*np.abs(np.sin(a)))[:, None, None], 0, 1)*np.ones((11, 25, 3)), 'glow', flip=True)
        n.rods([p+[0, 0, r*.93], p-[0, 0, r*1.02], p-[0, 0, r*1.05]], [p+[0, 0, r*1.10], p-[0, 0, r*.92], p-[0, 0, r*1.75]], [r*.40, r*.40, r*.12], ['#3a2a22', '#3a2a22', '#c8443a'], 'wood', 9, r2=[r*.34, r*.42, r*.20])
        n.rods([p+[0, 0, r*1.05]], [p+[0, 0, r*1.38]], .006, '#2a2624', 'iron', 4)
    n.bake(glaze('paperlight', .7, .1, 0, bump=0, glow=.30))['air'] = 1.3


def butterflies(pts, s=.25, cols=('#ffd04a', '#ff8a5c', '#8fc4ff', '#ff9dc4')):
    """나비. 검은 테를 두른 앞날개와 뒷날개를 활짝 폈다."""
    n = Net(4)
    up = [(0, .06), (.30, .62), (.78, .98), (1.10, .92), (1.12, .58), (.82, .16), (.40, -.04), (0, -.02)]
    lo = [(0, .02), (.44, .02), (.80, -.10), (.86, -.42), (.62, -.74), (.36, -.70), (.14, -.34), (0, -.06)]
    for i, p in enumerate(pts):
        q = np.array(p[:3], float)
        c = lin(tame(cols[i % len(cols)], .92, .90))
        th = (.30, -.38, .16, -.22)[i % 4]
        X_ = np.array((math.cos(th), 0, 0))+UPV*math.sin(th)
        Y_ = UPV*math.cos(th)-np.array((math.sin(th), 0, 0))
        f = (.92, .70, .84)[i % 3]
        for w in (-1, 1):
            for sh, part in ((lo, 1), (up, 2)):
                O_ = np.array(smooth([(a, b, 0) for a, b in sh]+[(sh[0][0], sh[0][1], 0)], 4))[:, :2]
                m = np.array((.36, .30)) if sh is up else np.array((.34, -.24))
                k = LIN(.02, 1, 8)
                G = m+(O_[:, None]-m)*k[None, :, None]
                u, v = G[..., 0]*w*f, G[..., 1]
                P = q+s*(u[..., None]*X_+v[..., None]*Y_)+TOV*((np.abs(u)*.34+(.02 if sh is up else 0))[..., None]*s)
                K_ = np.broadcast_to(k[None], u.shape)
                col = np.where((K_ > .86)[..., None], lin('#2a211d'), c*(1.18-.42*K_)[..., None])
                dot = (np.arange(len(O_)) % 4 == 0)[:, None] & (K_ > .86) & (G[..., 0] > .6)
                col = np.where(dot[..., None], lin('#efe6d6'), col)
                n.grid(P, np.clip(col, 0, 1), 'cloth', flip=(w > 0), part=n.p+1)
                n.p += 1
        b0 = lambda t, d=0: q+s*Y_*t+TOV*s*(.05+d)
        n.tube([b0(-.42), b0(-.10), b0(.18), b0(.34)], np.array((.030, .055, .062, .050))*s*1.4, '#2a211d', 'hair', 7)
        n.ball(b0(.42), .075*s*1.2, '#2a211d', 'hair', 8)
        for w in (-1, 1):
            n.tube([b0(.46), b0(.68)+X_*w*.12*s, b0(.82)+X_*w*.24*s], .016*s*1.6, '#2a211d', 'hair', 4)
    n.bake()['air'] = 1.3


def confetti(seed=4, lo=1.6, hi=5.0, n=26, cols=('#e8504a', '#ffc93d', '#4f94d0', '#ff8fb0', '#fff6e6'), y=(-3, 1.4), size=(.08, .05, .08)):
    """흩날리는 색종이."""
    g = Net(seed)
    r = g.r
    m = n*2
    P = np.stack([r.uniform(-4.0, 4.0, m), r.uniform(*y, m), r.uniform(lo, hi, m)], 1)
    c = np.stack([lin(cloth_(q)) for q in cols])[r.integers(len(cols), size=m)]
    g.leaves(P, r.normal(size=(m, 3)), .070, c, 'cloth', None, 0, wide=.62)
    g.bake()['air'] = 1.0


def bunting(x0, x1, y, z, h=2.6, sag=.35):
    """만국기 줄. 두 기둥 사이에 세모 깃발이 늘어진다."""
    n = Net(5)
    for x in (x0, x1):
        n.rods([(x, y, z)], [(x, y, z+h)], .045, '#7a5236', 'wood', 9, r2=.036)
        n.ball((x, y, z+h+.03), .055, '#c9a24a', 'gold', 9)
    t = LIN(0, 1, 41)
    P = np.stack([x0+(x1-x0)*t, np.full(41, y), z+h-.06-sag*4*t*(1-t)], 1)
    n.tube(P, .009, '#e8e2d6', 'cloth', 4, cap=False)
    m = max(6, int((x1-x0)/.42))
    cs = ('#b83a30', '#c99a2e', '#2f7a6a', '#3a6a9a', '#a85a7a')
    for i in range(m):
        a = (i+.5)/m
        w = .135/(x1-x0)
        p = [np.array([np.interp(q, t, P[:, k]) for k in range(3)]) for q in (a-w, a+w)]
        tip = (p[0]+p[1])/2+[0, -.05*math.sin(i*1.7), -.30]
        s = LIN(0, 1, 6)
        G = np.stack([p[0]*(1-s[:, None])+tip*s[:, None], p[1]*(1-s[:, None])+tip*s[:, None]], 1)
        G[..., 1] += (.03*np.sin(s*4+i))[:, None]
        n.grid(G, cs[i % 5], 'cloth', flip=True)
        n.grid(G+[0, .008, 0], mul(cs[i % 5], .8), 'cloth', part=n.p)
    n.bake()['air'] = 1.2


def sunup(x, y, z, r=1.0, c='#ff8a4a', rays=11):
    """떠오르는 해. 둘레가 은은하게 번진다."""
    z = clay.sky(x, y, z, r*1.5)
    n = Net(3)
    a, b = np.linspace(-pi/2, pi/2, 31), np.linspace(0, 2*pi, 61)
    U = np.stack([np.cos(a)[:, None]*np.cos(b), np.cos(a)[:, None]*np.sin(b), np.sin(a)[:, None]*np.ones_like(b)], -1)
    k = np.clip((U[..., 2]+1)/2, 0, 1)[..., None]
    k2 = lin(c)
    n.grid(np.array((x, y, z))+U*r, np.clip((k2*.85+lin('#c83a1e')*.15)*(1-k)+(k2*.45+lin('#ffc860')*.55)*k, 0, 1), 'glow', flip=True)
    n.bake(glaze('sunlight', .6, .1, 0, bump=0, glow=.55))


def picnic(z, x, y, k=0, c='#ff8a6b'):
    """돗자리를 펴고 앉은 두 사람과 도시락 바구니."""
    import figures
    n = Net(3)
    h = z(x, y)
    q = lin(cloth_(c))
    U, V = np.meshgrid(LIN(-1, 1, 41), LIN(-1, 1, 31), indexing='ij')
    s = (((U*5) % 2) < 1).astype(int)+(((V*3.6) % 2) < 1).astype(int)
    col = np.where((s == 2)[..., None], q, np.where((s == 1)[..., None], q*.55+lin('#efe8dc')*.45, lin('#efe8dc')))
    Z = np.array([[z(x+.98*a, y+.62*b) for b in V[0]] for a in U[:, 0]])
    n.grid(np.stack([x+.98*U, y+.62*V, Z+.075+.012*np.sin(U*7+V*5)], -1), np.clip(col, 0, 1), 'cloth')
    n.box((x+.02, y-.02, h+.16), (.17, .11, .075), '#a5753f', 'straw', .02)
    n.tube([(x-.13, y-.02, h+.21), (x-.10, y-.02, h+.36), (x+.14, y-.02, h+.36), (x+.17, y-.02, h+.21)], .014, '#8a5f34', 'straw', 6)
    for i, (a, b, v) in enumerate(((.36, -.30, '#c8502e'), (-.32, -.34, '#d8b04a'), (.44, -.12, '#6f8f3a'))):
        n.rods([(x+a, y+b, h+.075)], [(x+a, y+b, h+.095)], .075, '#e8e2d6', 'glaze', 14)
        n.ball((x+a, y+b, h+.12), (.045, .045, .030), v, 'glaze', 8)
    n.bake()
    V_ = (('#c8443a', 'short', '#3f5a80'), ('#e8b83c', 'long', None), ('#4a7fb8', 'cap', '#8a7a5c'), ('#8fc4b4', 'tails', None), ('#b87aa8', 'bob', None))
    for i, (u, rz) in enumerate(((-.58, .55), (.60, -.55))):
        v, hat, p = V_[(k*2+i*3) % 5]
        figures.char(x+u, y+.18, h+.07, .78, rz, v, hat, None, ((-.44, -.44, .60), (.40, -.46, .74)), pants=p, sit=True, big=1.08)


def tent(x, y, z, s=1.0, rz=0.0, c='#e8703a'):
    """천막. 앞 자락을 걷어 안쪽 불빛이 보인다."""
    import wares
    wares.s_tent(x, y, z, s, rz, c)


def swimring(x, y, z, s=1.0, c='#e8504a', c2='#fffaf0'):
    """물놀이 튜브. 두 빛깔 줄무늬가 돌아간다."""
    n = Net(4)
    a, b = LIN(0, 2*pi, 49), LIN(0, 2*pi, 17)
    R_, r = .46, .16
    G = np.stack([np.cos(a)[:, None]*(R_+r*np.cos(b)), np.sin(a)[:, None]*(R_+r*np.cos(b)), .12+r*np.sin(b)*np.ones_like(a)[:, None]], -1)
    k = (np.floor(a/(2*pi)*8) % 2 == 0)[:, None, None]
    n.grid(G, np.where(k, lin(tame(c, .95, .95)), lin(c2))*np.ones((49, 17, 3)), 'glaze', flip=False)
    put(n.bake(), x, y, z, 0, s)


def facing(x, y, z, r, paint, kind='resin', dome=.16, edge=None, seg=65, m=None):
    """보는 사람을 똑바로 향한 둥근 판(해, 과녁, 시계). paint(u, v)는 그 자리의 빛깔을 준다. u는 오른쪽, v는 위."""
    n = Net(5)
    q, b = LIN(0, 1, 40), LIN(0, 2*pi, seg)
    u, v = np.outer(q, np.cos(b)), np.outer(q, np.sin(b))
    T = nrm(np.array(TOV, float))
    G = np.array((x, y, z), float)+r*(u[..., None]*np.array((1., 0, 0))+v[..., None]*np.array(UPV, float)+(dome*(1-q*q))[:, None, None]*T)
    c = np.asarray(paint(u, v), np.float32)*np.ones((*u.shape, 3), np.float32)
    n.grid(G, np.clip(c, 0, 1), kind, flip=False)
    if edge:
        P = G[-1]
        n.tube(P, .07*r, edge, 'gold' if edge == GOLD_ else kind, 7, cap=False)
    ob = n.bake(m)
    ob['air'] = 1.0
    return ob


GOLD_ = '#c99a3e'


def mappin(x, y, z, s=1.0, c='#d8372f'):
    """여기라고 가리키는 지도 핀. 바닥에는 동심원 과녁이 깔린다."""
    n = Net(4)
    for i, (r, k) in enumerate(((1.05, '#f4efe4'), (.80, '#d8523f'), (.56, '#f4efe4'), (.32, '#d8523f'))):
        n.rods([(0, 0, .02+.03*i)], [(0, 0, .05+.03*i)], r, k, 'glaze', 40, r2=r-.02)
    a, b = LIN(0, 1, 34), LIN(0, 2*pi, 41)
    h = .16+2.05*a
    w = np.where(a < .62, .03+.63*np.sin(np.clip(a/.62, 0, 1)*pi/2)**1.55, .66*np.sqrt(np.clip(1-((a-.62)/.38)**2, 0, 1)))
    G = np.stack([w[:, None]*np.cos(b), w[:, None]*np.sin(b), h[:, None]*np.ones_like(b)], -1)
    n.grid(G, lin(tame(c, 1, .95))*np.ones((34, 41, 3)), 'glaze', flip=True)
    put(n.bake(), x, y, z, 0, s)
    e = np.array((x, y, z+s*1.43))+.60*s*np.array(TOV, float)
    facing(*e, .30*s, lambda u, v: lin('#fbf7ee'), 'glaze', .10)


def emblem(draw, bg='#ffffff', n=256):
    """PIL 붓으로 그린 무늬를 facing의 paint로 바꾼다. draw(붓, 크기)는 정사각 종이에 그린다."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (n*2, n*2), bg)
    draw(ImageDraw.Draw(im), n*2)
    a = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32)/255
    a = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)

    def f(u, v):
        x = np.clip(((u+1)/2*n).astype(int), 0, n-1)
        y = np.clip(((1-v)/2*n).astype(int), 0, n-1)
        return a[y, x]
    return f


def crowsun(x, y, z, r=1.0):
    """세 발 까마귀가 든 붉은 해."""
    z = clay.sky(x, y, z, r)
    def d(p, n):
        s = lambda *q: [(n*(.5+a*.5), n*(.5-b*.5)) for a, b in q]
        for i in range(24):                                      # 테두리의 불꽃
            a = 2*pi*i/24
            p.polygon(s((.99*math.cos(a-.10), .99*math.sin(a-.10)), (.86*math.cos(a), .86*math.sin(a)), (.99*math.cos(a+.10), .99*math.sin(a+.10))), fill='#f7b23c')
        k = '#1f1a20'
        p.polygon(s((-.10, .38), (.02, .52), (.16, .52), (.22, .42), (.38, .36), (.22, .33), (.20, .16), (.24, -.06), (.10, -.26), (-.06, -.30), (-.18, -.14), (-.20, .10)), fill=k)
        p.polygon(s((-.12, .26), (-.44, .52), (-.76, .54), (-.62, .40), (-.72, .32), (-.54, .24), (-.58, .12), (-.38, .10), (-.16, .02)), fill=k)
        p.polygon(s((.18, .22), (.42, .46), (.74, .50), (.62, .36), (.72, .26), (.54, .20), (.56, .08), (.38, .06), (.18, .00)), fill=k)
        p.polygon(s((-.10, -.24), (-.30, -.52), (-.12, -.44), (.02, -.58), (.06, -.42), (.24, -.50), (.10, -.24)), fill=k)
        for a in (-.10, .02, .14):                               # 세 발
            p.line(s((a*.6, -.24), (a*1.5, -.70)), fill=k, width=n//44)
            for q in (-.08, 0, .08):
                p.line(s((a*1.5, -.70), (a*1.5+q, -.80)), fill=k, width=n//70)
        p.ellipse([n*(.5+.10*.5)-n*.012, n*(.5-.44*.5)-n*.012, n*(.5+.10*.5)+n*.012, n*(.5-.44*.5)+n*.012], fill='#f7b23c')
    facing(x, y, z, r, emblem(d, '#e2582a'), 'glaze', .14, GOLD_)
