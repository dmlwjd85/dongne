"""열매와 음식, 그릇, 책과 악기, 놀잇감, 옛 물건을 실제 재질로 만든다. 상징물 이름(sig)에 그대로 이어진다."""
from toys import *
import clay
import goods, fauna, figures, zoo
from net import Net, fuzz, nrm, smooth
from fauna import squash, spun_
from figures import char, bend, mul, mixt, cloth_
from goods import tame, clay_wrap, facet, rock_cols, crackle, STONE_, moss_, UPV, TOV
from zoo import stand, slab, loft, rrect

E, K, R, B, S, H, O = C.ell, C.cap, C.rope, C.brick, C.spun, C.hoop, C.disc
LIN = np.linspace


# ------------------------------------------------------------------ 물레로 뽑은 것
def turn(G, axis):
    if axis == 'y':                                              # 축을 앞(-Y)으로 눕힌다
        return np.stack([G[..., 0], -G[..., 2], G[..., 1]], -1)
    if axis == 'x':
        return np.stack([G[..., 2], G[..., 1], -G[..., 0]], -1)
    return G


def lathe(n, prof, col, kind='glaze', c=(0, 0, 0), seg=44, bump=None, sub=5, axis='z', part=None, sq=1.0):
    """단면(반지름, 높이)을 돌려 빚는다. col은 색이나 f(각, 길이 0~1, 점)→색, bump는 f(각, 길이)→반지름 배율."""
    P = smooth([(max(r, .003), 0, h) for r, h in prof], sub)
    r, h = np.maximum(P[:, 0], .003), P[:, 2]
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(h)))])
    a = LIN(0, 2*pi, seg+1)
    T, A = np.meshgrid(d/d[-1], a, indexing='ij')
    R_ = r[:, None]*(bump(A, T) if bump else 1)
    G = np.stack([R_*np.cos(A), R_*np.sin(A)*sq, np.broadcast_to(h[:, None], A.shape)], -1)
    t = col(A, T, G) if callable(col) else col
    if callable(col):
        t = np.clip(np.broadcast_to(t, (*A.shape, 3)), 0, 1)
    n.grid(turn(G, axis)+np.array(c, float), t, kind, part, loop=True, flip=axis == 'z' or axis == 'y' or axis == 'x')


def face(n, c, r, col, kind='glaze', axis='y', dome=.0, seg=48, rings=15, part=None, sq=1.0):
    """둥근 앞면(북 가죽, 시계판, 자른 과일). col은 f(x, y)→색. x, y는 -1~1."""
    k, a = LIN(.002, 1, rings), LIN(0, 2*pi, seg+1)
    Q, A = np.meshgrid(k, a, indexing='ij')
    u, v = Q*np.cos(A), Q*np.sin(A)
    G = np.stack([r*u, r*v*sq, dome*r*(1-Q**2)], -1)
    t = np.clip(np.broadcast_to(col(u, v), (*Q.shape, 3)), 0, 1) if callable(col) else col
    n.grid(turn(G, axis)+np.array(c, float), t, kind, part, loop=True)


def pick(m, a, b):
    return np.where(np.asarray(m)[..., None], a if isinstance(a, np.ndarray) and a.ndim > 1 else lin(a), b if isinstance(b, np.ndarray) and b.ndim > 1 else lin(b))


def blend(a, b, t):
    a, b = (v if isinstance(v, np.ndarray) and v.ndim > 1 else lin(v) for v in (a, b))
    t = np.asarray(t)[..., None]
    return a*(1-t)+b*t


def leaf_(n, a, d, up, L=.4, w=.15, col='#3f6a2c', curl=.25, part=None):
    """잎맥이 있는 잎 한 장. a는 잎자루, d는 뻗는 쪽, up은 윗면 쪽."""
    a, d, up = np.array(a, float), nrm(np.array(d, float)), np.array(up, float)
    up = nrm(up-d*(up @ d))
    b = np.cross(d, up)
    u, v = LIN(0, 1, 11), LIN(-1, 1, 7)
    U, V = np.meshgrid(u, v, indexing='ij')
    W_ = w*np.sin(np.clip(U, 0, 1)**.75*pi)**.85
    G = a+d*(L*U)[..., None]+b*(V*W_)[..., None]+up*(-curl*L*U**2+.28*W_*np.abs(V))[..., None]
    k = np.where(np.abs(V) < .12, 1.35, 1-.18*((U*7+np.abs(V)*1.6) % 1 < .18))
    n.grid(G, np.clip(lin(col)*k[..., None], 0, 1), 'leaf', part)
    n.grid(G-up*.004, np.clip(lin(col)*k[..., None]*.8, 0, 1), 'leaf', n.p, flip=True)


# ------------------------------------------------------------------ 열매
def skins(kind):
    def apple(A, T, G):
        s = fuzz(np.cos(A)*3.2, np.sin(A)*3.2+T*.5, 2.6, 4, 3)
        s2 = fuzz(A*7, T*1.2, 1.5, 9, 2)
        c = blend('#a01c1e', '#c0662a', np.clip((s-.52)/.2, 0, 1)*.42+np.clip((s2-.6)/.12, 0, 1)*.18)
        return blend(c, '#a89a3a', np.clip((T-.86)/.12, 0, 1)*.8)

    def pear(A, T, G):
        c = blend('#a87a34', '#c49a4c', fuzz(np.cos(A)*2, np.sin(A)*2+T*3, 2, 3, 3))
        d = fuzz(A*17, T*34, 1.0, 5, 1)
        return pick(d > .84, '#c9a868', c)

    def peach(A, T, G):
        c = blend('#e6b98a', '#b8384a', np.clip(.5+.55*np.cos(A+1.9)+.35*(fuzz(A*2, T*4, 1.5, 3, 3)-.5), 0, 1)*.85)
        return blend(c, '#d8c07a', np.clip((T-.84)/.16, 0, 1)*.55)

    def persimmon(A, T, G):
        return blend('#b8481a', '#d4742a', fuzz(np.cos(A)*2, T*4+np.sin(A), 2, 3, 3))

    def tangerine(A, T, G):
        p = fuzz(A*14, T*26, 1.6, 5, 1)
        return blend('#d4741a', '#e08e2c', fuzz(np.cos(A)*2, T*3, 2, 3, 2))*(1-.16*(p < .30))[..., None]

    def plum(A, T, G):
        return blend('#7d8f34', '#c08a3a', np.clip(np.cos(A+2.0)*.6+.2*(fuzz(A*2, T*4, 2, 3, 3)-.2), 0, 1)*.8)

    def melon(A, T, G):
        k = np.abs(((A/(2*pi)*10) % 1)-.5)
        return pick(k > .435, '#efe8cc', blend('#d29a14', '#e0b02a', fuzz(A*3, T*6, 1.5, 4, 2)))

    def watermelon(A, T, G):
        k = np.abs(((A/(2*pi)*9+.10*(fuzz(A*4, T*9, 1.2, 4, 3)-.5)*4) % 1)-.5)
        return pick(k > .30, blend('#1f3a1c', '#2a4a24', fuzz(A*8, T*9, 2, 4, 2)), blend('#5f8a3a', '#7fa850', fuzz(A*8, T*16, 2, 7, 2)))
    return locals()[kind]


FRUIT = dict(                                                    # 단면, 울퉁불퉁함, 재질, 속살
    apple=([(.02, .10), (.24, .03), (.56, .14), (.80, .55), (.85, .92), (.70, 1.32), (.40, 1.50), (.16, 1.42), (.02, 1.24)], lambda a, t: 1+.022*np.cos(5*a)*(1-t), 'glaze', ('#efe2b8', '#c8a86a', 5)),
    pear=([(.02, .10), (.26, .03), (.62, .16), (.88, .58), (.92, .92), (.76, 1.32), (.44, 1.50), (.16, 1.46), (.02, 1.32)], None, 'glaze', ('#f0e8d0', '#c9b48a', 5)),
    peach=([(.02, .02), (.34, .05), (.70, .32), (.86, .76), (.78, 1.18), (.46, 1.44), (.16, 1.44), (.02, 1.30)], lambda a, t: 1-.085*np.exp(-(np.angle(np.exp(1j*(a+1.35)))/.16)**2)*np.sin(np.clip(t, 0, 1)*pi)**.4, 'skin', ('#eacb9a', '#a83a3c', 1)),
    persimmon=([(.02, .06), (.36, .03), (.78, .22), (.92, .56), (.86, .88), (.56, 1.08), (.20, 1.08), (.02, 1.02)], lambda a, t: 1+.045*np.cos(4*a+.6)*np.sin(np.clip(t, 0, 1)*pi), 'glaze', ('#d87a2e', '#b85a1e', 8)),
    tangerine=([(.02, .08), (.30, .04), (.70, .18), (.86, .50), (.80, .84), (.50, 1.06), (.18, 1.08), (.02, 1.04)], lambda a, t: 1+.012*np.cos(9*a), 'glaze', ('#e8963a', '#f0d8a8', 10)),
    plum=([(.02, .04), (.36, .05), (.74, .34), (.86, .78), (.74, 1.20), (.40, 1.42), (.14, 1.42), (.02, 1.32)], lambda a, t: 1-.05*np.exp(-(np.angle(np.exp(1j*(a+1.4)))/.18)**2)*np.sin(np.clip(t, 0, 1)*pi)**.4, 'skin', ('#c8c07a', '#8a6a3a', 1)),
    melon=([(.02, .02), (.30, .06), (.62, .40), (.74, .86), (.68, 1.32), (.42, 1.70), (.18, 1.82), (.02, 1.80)], lambda a, t: 1-.035*np.exp(-((np.abs(((a/(2*pi)*10) % 1)-.5)-.5)/.06)**2), 'glaze', ('#f2ecd8', '#e8d8a0', 6)),
    watermelon=([(.02, .02), (.40, .06), (.80, .36), (.96, .82), (.84, 1.30), (.48, 1.60), (.14, 1.66), (.02, 1.63)], None, 'glaze', ('#b8302c', '#1c1512', 12)))


def fruit(kind):
    prof, bump, mat, (flesh, seed_, ns) = FRUIT[kind]

    def one(n, x, y, z, s, top=True, rot=0.0):
        Q = [(r*s, h*s) for r, h in prof]
        sk = skins(kind)
        lathe(n, Q, lambda A, T, G: sk(A+rot, T, G), mat, (x, y, z), 48, (lambda a, t: bump(a+rot, t)) if bump else None)
        p = n.p
        t0 = np.array((x, y, z+prof[-1][1]*s))
        if not top:
            return
        if kind in ('persimmon', 'tangerine'):                   # 꼭지
            m, L = (4, .46) if kind == 'persimmon' else (6, .17)
            for i in range(m):
                a = 2*pi*i/m+.5
                leaf_(n, t0+(0, 0, .035*s), (math.cos(a), math.sin(a), .10), (0, 0, 1), L*s, .24*s if m == 4 else .055*s, '#6a6a3a' if m == 4 else '#4f6a30', .14)
            n.rods([t0], [t0+(0, 0, .13*s)], .045*s, '#5a4a2c', 'wood', 7)
        elif kind == 'watermelon':
            n.tube([t0, t0+(.05*s, 0, .14*s), t0+(.22*s, -.04*s, .22*s), t0+(.26*s, .04*s, .12*s)], .030*s, '#5a7a34', 'leaf', 6)
        else:
            n.tube([t0-(0, 0, .04*s), t0+(.02*s, 0, .20*s), t0+(.09*s, 0, .42*s)], [.035*s, .028*s, .040*s], '#5a4028', 'wood', 6)
            if kind != 'melon':
                leaf_(n, t0+(.03*s, 0, .24*s), (.95, -.22, .22), (0, 0, 1), .62*s, .17*s, '#3f6428', .35)

    def cut(n, x, y, z, s):
        """앞을 보고 누운 반쪽."""
        r = max(p[0] for p in prof)*s
        q = np.array((x, y, z+r*.62))
        a, b = LIN(0, pi/2, 11), LIN(0, 2*pi, 41)
        sk = skins(kind)
        U = np.stack([np.sin(a)[:, None]*np.cos(b), np.cos(a)[:, None]*np.ones(41), np.sin(a)[:, None]*np.sin(b)], -1)
        A_, T_ = np.meshgrid(b, LIN(0, 1, 11), indexing='xy')
        tl = .62
        rot = lambda V: np.stack([V[..., 0], V[..., 1]*math.cos(tl)+V[..., 2]*math.sin(tl)*1, -V[..., 1]*math.sin(tl)*1+V[..., 2]*math.cos(tl)], -1)
        n.grid(q+rot(U*[1, .92, 1])*r, sk(A_, T_, U), mat, loop=True, flip=True)
        k, bb = LIN(.002, 1, 15), LIN(0, 2*pi, 41)
        Q, B_ = np.meshgrid(k, bb, indexing='ij')
        u, v = Q*np.cos(B_), Q*np.sin(B_)
        c = np.broadcast_to(lin(flesh), (*Q.shape, 3)).copy()
        c = c*(1-.10*fuzz(u*3, v*3, 2, 5, 2))[..., None]
        if kind == 'tangerine':
            w = np.abs(((B_/(2*pi)*ns) % 1)-.5)
            c = pick((w > .46) | (Q > .88) | (Q < .06), '#f2e4c4', c)
        elif kind == 'watermelon':
            c = pick(Q > .93, '#4a7a34', pick(Q > .84, '#e8e6c4', c))
            w = (np.abs(((B_/(2*pi)*ns) % 1)-.5) < .10) & (np.abs(Q-.55-.10*np.sin(B_*3)) < .05)
            c = pick(w, seed_, c)
        elif ns == 1:
            c = pick(np.hypot(u*1.25, v) < .40, seed_, c)
        else:
            w = (np.abs(((B_/(2*pi)*ns) % 1)-.5) < .13) & (np.abs(Q-.27) < .10)
            c = pick(w, '#4a3020' if kind in ('apple', 'pear') else seed_, pick(Q < .40, mixt(flesh, seed_, .30), c))
        c = pick(Q > .97, mul(lin('#a84a2a') if kind in ('apple', 'peach') else lin(flesh), .8), c)
        n.grid(q+rot(np.stack([u, -.012*np.ones_like(u), v], -1))*r, np.clip(c, 0, 1), 'glaze', loop=True)

    def fn(x, y, z, s=1.0, rz=0.0, **k):
        n = Net(4)
        one(n, .06, .06, 0, 1.0)
        one(n, -.80, .38, 0, .58, rot=2.0)
        cut(n, .72, -.62, 0, .56)
        put(n.bake(), x, y, z, rz, s*.98)
    return fn


def s_grape(x, y, z, s=1.0, rz=0.0, c='#7a4fa8'):
    """분이 앉은 포도송이."""
    n = Net(6)
    r = n.r
    d = lin(tame(c, .7, .52))
    P = []
    for j in range(9):
        t = j/8
        R_ = .56*math.sin(pi*min(1, .18+.80*t))**.8*(1 if t < .75 else 1)
        m = max(1, int(R_*15))
        for i in range(m):
            a = 2*pi*i/m+j*.7
            P.append((R_*math.cos(a), .86*R_*math.sin(a), .22+1.35*t))
    for p in P:
        k = r.uniform(.155, .185)
        a, b = LIN(-pi/2, pi/2, 9), LIN(0, 2*pi, 15)
        U = np.stack([np.cos(a)[:, None]*np.cos(b), np.cos(a)[:, None]*np.sin(b), np.sin(a)[:, None]*np.ones(15)], -1)
        f = np.clip((fuzz(U[..., 0]*2+p[0]*9, U[..., 2]*2+p[2]*9, 1.6, 3, 2)-.42)/.3, 0, 1)*.45
        cc = d*r.uniform(.80, 1.25)
        n.grid(np.array(p)+r.uniform(-.02, .02, 3)+U*k, np.clip(cc*(1-f[..., None])+lin('#8a90b0')*f[..., None], 0, 1), 'glaze', flip=True)
    n.tube([(0, 0, 1.5), (.02, 0, 1.82), (.16, 0, 2.02)], [.045, .040, .055], '#5a4428', 'wood', 7)
    for a, L in ((.2, .72), (2.6, .60), (4.4, .52)):
        leaf_(n, (.02, 0, 1.76), (math.cos(a), math.sin(a)*.8, .05), (0, 0, 1), L, .30, '#4a7030', .30)
    n.tube([(.03, -.02, 1.80), (-.30, -.10, 1.98), (-.42, -.12, 1.80), (-.34, -.12, 1.72)], .014, '#6a8a3a', 'leaf', 5)
    put(n.bake(), x, y, z, rz, s)


def s_mushroom(x, y, z, s=1.0, rz=0.0, c='#c9824a'):
    """참나무에서 돋은 표고버섯."""
    n = Net(5)
    n.rods([(-1.05, .12, .24)], [(1.05, .02, .24)], .23, '#6a5038', 'wood', 18)
    k = lin(tame(c, .6, .62))

    def cap_(p, r, tl):
        def col(A, T, G):
            f = fuzz(np.cos(A)*T*6, np.sin(A)*T*6, 1.6, int(p[0]*9)+20, 3)
            q = blend(tuple(k*.72), tuple(np.clip(k*1.25, 0, 1)), np.clip(f*1.2-.1, 0, 1))
            return pick((np.abs(f-.5) < .016) & (T > .25), '#cdb48c', q)
        lathe(n, [(r*.30, -.06*r), (r*.72, -.10*r), (r*.98, .03*r), (r*.96, .16*r), (r*.70, .42*r), (r*.30, .54*r), (.003, .56*r)], col, 'skin', (p[0], p[1], p[2]), 40, lambda a, t: 1+.03*np.cos(3*a+p[0]))
        n.tube([(p[0]+tl, p[1]+.02, .30), (p[0]+tl*.4, p[1], (p[2]+.30)/2), p], [r*.24, r*.20, r*.24], '#e2d2b2', 'skin', 10)
    for p, r, t in (((-.10, -.18, .98), .62, .06), ((.62, -.10, .74), .44, -.06), ((-.72, -.16, .70), .36, .05), ((.26, -.44, .52), .27, .02)):
        cap_(p, r, t)
    put(n.bake(), x, y, z, rz, s)


def s_rice(x, y, z, s=1.0, rz=0.0):
    """새끼줄로 묶은 볏가마와 흰쌀이 담긴 되."""
    n = Net(6)
    for (u, v, h, L, r) in ((-.02, .18, .40, .80, .39), (.10, .20, 1.08, .68, .35)):
        a, t = LIN(0, 2*pi, 41), LIN(-1, 1, 41)
        T, A = np.meshgrid(t, a, indexing='ij')
        R_ = r*(1-.16*np.abs(T)**5)*(1-.05*np.exp(-((np.abs(T*2.2) % 1-.5)/.10)**2))
        w = .90+.16*(np.sin(A*30)*np.sin(T*60) > 0)-.12*(fuzz(A*5, T*20, 1.5, 4, 2) > .62)
        n.grid(np.stack([u+L*T, v+R_*np.cos(A), h+R_*np.sin(A)], -1), np.clip(lin('#b8924a')*w[..., None], 0, 1), 'straw', loop=True, flip=True)
        for q in (-1, 1):
            k = LIN(.01, 1, 9)
            Q, A2 = np.meshgrid(k, a, indexing='ij')
            n.grid(np.stack([np.full(Q.shape, u+q*L), v+Q*r*.84*np.cos(A2), h+Q*r*.84*np.sin(A2)], -1), np.clip(lin('#c4a058')*(.80+.24*(np.sin(A2*22+Q*8) > 0))[..., None], 0, 1), 'straw', flip=q < 0, loop=True)
        for q in (-.62, 0, .62):
            n.tube(np.stack([np.full(41, u+q*L), v+(r+.012)*np.cos(a), h+(r+.012)*np.sin(a)], 1), .024, '#8a6a34', 'straw', 6, cap=False)
    n.box((-.38, -.62, .22), (.32, .24, .22), '#a87a4a', 'wood', .012)
    n.box((-.38, -.62, .44), (.28, .20, .02), '#ece6d6', 'snow', .004)
    r = n.r
    for i in range(130):                                         # 낟알
        a, k = r.uniform(0, 2*pi), math.sqrt(r.uniform())
        n.ball((-.38+.25*k*math.cos(a), -.62+.18*k*math.sin(a), .46+.10*(1-k*k)), (.022, .013, .012), '#f2ede0', 'glaze', 5, part=n.p+1 if i == 0 else n.p)
    for i in range(16):
        a, b = r.uniform(.2, .9), r.uniform(-.95, -.55)
        n.tube([(a, b, .03), (a+.10, b+.02, .06), (a+.34, b-.02+r.uniform(-.1, .1), .04)], .010, '#c9a24a', 'straw', 4)
        for j in range(5):
            n.ball((a+.24+.028*j, b+r.uniform(-.02, .02), .055), (.022, .014, .014), '#d8b458', 'straw', 5)
    put(n.bake(), x, y, z, rz, s)


# ------------------------------------------------------------------ 한 그릇
def spoonset(n, x=1.18, y=.05, z=.03, col='#c9a24a', kind='gold'):
    for v in (-.05, .03):
        n.rods([(x+.05+v, y-.62, z)], [(x+.02+v, y+.52, z)], .018, col, kind, 6, r2=.024)
    n.rods([(x+.22, y-.30, z)], [(x+.20, y+.52, z)], .018, col, kind, 6, r2=.024)
    n.ball((x+.225, y-.46, z+.005), (.085, .16, .018), col, kind, 12)


def vessel(n, c='#ece8de', kind='glaze', band=None, r=1.0, h=.62, foot=True, lid=None):
    """굽 있는 대접."""
    def col(A, T, G):
        k = np.broadcast_to(lin(c), (*A.shape, 3))
        if band:
            z_ = G[..., 2]
            k = pick((np.abs(z_-h*.80) < .020) | (np.abs(z_-h*.70) < .010), band, k)
        return k
    lathe(n, [(.40, .0), (.42, .06), (.44, .07), (.66*r, .16), (.92*r, h*.62), (1.02*r, h), (.99*r, h+.02), (.955*r, h-.02), (.90*r, h*.80)], col, kind, seg=56)


def strands(n, c, r, m, z, spread, col, L=.24, w=.018, kind='glaze', bow=.05, seed=1):
    """나물과 고명 가닥."""
    g = n.r
    p = n.p+1
    for i in range(m):
        a, k = g.uniform(0, 2*pi), math.sqrt(g.uniform())*r
        q = np.array((c[0]+k*math.cos(a), c[1]+k*math.sin(a)*.95, z+g.uniform(0, bow)+.05*(1-(k/r)**2)))
        b = g.uniform(0, 2*pi)*spread+(1-spread)*(math.atan2(c[1], c[0]))
        d = np.array((math.cos(b), math.sin(b), 0))*L*g.uniform(.7, 1.2)/2
        u = np.array((-d[1], d[0], 0))*g.uniform(-.5, .5)
        n.tube([q-d, q+u*.5+(0, 0, .02), q+d], w, tuple(np.clip(lin(col)*g.uniform(.78, 1.18), 0, 1)), kind, 5, part=p)
    n.p = p


def egg_(n, x, y, z, r=.30):
    """노른자가 봉긋한 달걀."""
    lathe(n, [(r, 0), (r*.98, .02), (r*.70, .045), (.003, .05)], '#f4f0e6', 'glaze', (x, y, z), 28, lambda a, t: 1+.10*np.cos(3*a+1)+.06*np.cos(5*a))
    n.ball((x-.02, y-.01, z+.055), (r*.44, r*.44, r*.26), '#e0961c', 'glaze', 16)


def s_bibimbap(x, y, z, s=1.0, rz=0.0):
    """놋그릇에 색색의 나물을 돌려 담은 비빔밥."""
    n = Net(7)
    vessel(n, '#c09a44', 'gold')
    n.rods([(0, 0, .44)], [(0, 0, .50)], .93, '#ece6d6', 'snow', 40)
    veg = (('#e2d8a4', .30, .020), ('#33502a', .20, .024), ('#d0682a', .22, .016), ('#5a4030', .24, .020), ('#8aa04c', .20, .026), ('#7a3a28', .10, .030), ('#e0c65a', .22, .016))
    for i, (c, L, w) in enumerate(veg):
        a = 2*pi*i/len(veg)+.3
        strands(n, (.56*math.cos(a), .56*math.sin(a)), .27, 34, .51, .55, c, L, w)
    egg_(n, 0, 0, .60, .28)
    n.ball((.22, -.16, .63), (.085, .075, .045), '#8a1f16', 'glaze', 10)
    r = n.r
    for i in range(40):
        a, k = r.uniform(0, 6.28), r.uniform(0, .8)
        n.ball((k*math.cos(a), k*math.sin(a), .635), (.013, .009, .006), '#ece2c2', 'glaze', 4, part=n.p)
    spoonset(n)
    put(n.bake(), x, y, z, rz, s*.98)


def broth(n, c, r=.90, z=.50, oil='#e8a04a', seed=3):
    def col(u, v):
        f = fuzz(u*3, v*3, 1.6, seed, 3)
        k = blend(tuple(lin(c)*.82), tuple(np.clip(lin(c)*1.16, 0, 1)), f)
        o = fuzz(u*9, v*9, 1.4, seed+3, 1)
        return pick(o > .82, oil, k)
    face(n, (0, 0, z), r, col, 'glaze', 'z', .02)


def scallion(n, m, r, z, seed=2):
    g = n.r
    p = n.p+1
    for i in range(m):
        a, k = g.uniform(0, 6.28), math.sqrt(g.uniform())*r
        q = np.array((k*math.cos(a), k*math.sin(a), z+g.uniform(0, .02)))
        n.rods([q], [q+(g.uniform(-.01, .01), 0, .028)], .042, ('#6f9a3a', '#a8c070')[i % 2], 'leaf', 9, part=p)
        n.rods([q+(0, 0, .02)], [q+(0, 0, .030)], .020, '#4a7028', 'leaf', 7, part=p)
    n.p = p


def s_noodle(x, y, z, s=1.0, rz=0.0):
    """김 오르는 국수. 가락이 소복하게 감겼다."""
    n = Net(9)
    g = n.r
    vessel(n, '#e8e4da', 'glaze', '#34507a')
    broth(n, '#c89a5a', .92, .47)
    p = n.p+1
    for i in range(62):
        a, k = g.uniform(0, 6.28), g.uniform(.05, .66)
        t = LIN(0, 1, 7)
        b = a+t*g.uniform(1.2, 2.6)
        rr = k+.10*np.sin(t*5+i)
        n.tube(np.stack([rr*np.cos(b), rr*np.sin(b)*.95, .50+.20*np.clip(1-rr/.78, 0, 1)+.022*np.sin(t*9+i)+g.uniform(0, .03)], 1), .021, tuple(np.clip(lin('#e6d3a4')*g.uniform(.88, 1.08), 0, 1)), 'glaze', 5, part=p)
    n.p = p
    egg_(n, -.36, -.30, .66, .20)
    strands(n, (.32, -.26), .18, 26, .67, .6, '#7a4030', .16, .024)
    strands(n, (.26, .32), .18, 24, .66, .5, '#e0b83a', .20, .016)
    scallion(n, 26, .62, .70)
    n.box((-.40, .34, .80), (.17, .008, .20), '#26302a', 'leaf', .003, rz=.4, tilt=.35)
    spoonset(n, col='#a8acae', kind='iron')
    put(n.bake(), x, y, z, rz, s*.98)


def s_soup(x, y, z, s=1.0, rz=0.0):
    """고기와 파를 얹은 국밥."""
    n = Net(9)
    vessel(n, '#3a2e2a', 'glaze')
    broth(n, '#b8854a', .92, .50)
    for i, (u, v, a) in enumerate(((-.36, -.20, .3), (.10, -.38, -.2), (.42, -.02, .7), (.02, .20, .1), (-.34, .30, -.5))):
        U, V = np.meshgrid(LIN(-1, 1, 9), LIN(-1, 1, 7), indexing='ij')
        c = pick((V > .55) & True, '#e2cfae', blend('#8a5a40', '#a8765a', fuzz(U*2, V*3, 2, i+4, 2)))
        q = np.stack([.24*U*math.cos(a)-.13*V*math.sin(a), .24*U*math.sin(a)+.13*V*math.cos(a), .03+.030*np.cos(U*2)+.01*i], -1)
        n.grid(q+(u, v, .52), c, 'glaze')
    scallion(n, 38, .66, .57)
    strands(n, (-.10, -.02), .22, 14, .60, .8, '#e6dcae', .30, .020)
    spoonset(n)
    put(n.bake(), x, y, z, rz, s*.98)


def s_stew(x, y, z, s=1.0, rz=0.0):
    """보글보글 끓는 뚝배기."""
    n = Net(9)
    lathe(n, [(.52, 0), (.60, .04), (.88, .18), (1.0, .42), (.98, .60), (1.02, .64), (.99, .68), (.93, .64), (.90, .50)], lambda A, T, G: blend('#231c1a', '#3a302c', fuzz(A*4, T*8, 1.5, 3, 3)), 'glaze', seg=56)
    for q in (-1, 1):
        n.box((q*1.04, 0, .50), (.12, .20, .055), '#2a221f', 'glaze', .025)
    broth(n, '#a8381c', .92, .57, '#e07a2a')
    g = n.r
    for i, (u, v) in enumerate(((-.38, -.24), (.12, -.42), (.44, -.02), (-.05, .02), (-.36, .30), (.24, .36))):
        n.box((u, v, .59), (.135, .115, .060), '#ece2cc', 'skin', .018, rz=g.uniform(0, 3))
    for u, v in ((-.62, .02), (.40, -.34), (.02, .62)):          # 조개
        n.ball((u, v, .61), (.11, .085, .045), '#6a5a50', 'glaze', 12)
        n.ball((u+.01, v-.02, .635), (.080, .055, .030), '#d88a4a', 'glaze', 10)
    scallion(n, 30, .70, .62)
    for i in range(34):
        a, k = g.uniform(0, 6.28), .78+g.uniform(0, .10)
        n.ball((k*math.cos(a), k*math.sin(a), .59), g.uniform(.018, .040), '#d8703a', 'glaze', 7, part=n.p)
    spoonset(n)
    put(n.bake(), x, y, z, rz, s*.98)
    goods.steam(x, y+.1*s, z+.66*s, .62*s, 3)


def s_ricebowl(x, y, z, s=1.0, rz=0.0):
    """고봉으로 담은 흰쌀밥."""
    n = Net(9)
    vessel(n, '#e8e4da', 'glaze', '#34507a')
    n.ball((0, 0, .50), (.90, .88, .50), '#e6dfcc', 'snow', 26)
    g = n.r
    p = n.p+1
    for i in range(620):
        a, w = g.uniform(0, 6.28), g.uniform(.05, 1)
        k = math.sqrt(1-w*w)
        q = np.array((.90*k*math.cos(a), .88*k*math.sin(a), .50+.50*w))
        n.ball(q, g.permutation([.048, .024, .022]), tuple(np.clip(lin('#f2ede0')*g.uniform(.93, 1.05), 0, 1)), 'glaze', 5, part=p)
    n.p = p
    spoonset(n)
    put(n.bake(), x, y, z, rz, s*.98)
    goods.steam(x, y+.1*s, z+1.0*s, .55*s, 2)


def s_cake(x, y, z, s=1.0, rz=0.0):
    """솔잎 위에 얹은 송편."""
    n = Net(9)
    lathe(n, [(.78, 0), (.90, .05), (1.02, .16), (.98, .18), (.90, .12), (.02, .11)], '#8a5a38', 'wood', seg=48)
    g = n.r
    p = n.p+1
    for i in range(130):
        a, k = g.uniform(0, 6.28), math.sqrt(g.uniform())*.86
        b = g.uniform(0, 6.28)
        q = np.array((k*math.cos(a), k*math.sin(a), .13+g.uniform(0, .03)))
        n.rods([q], [q+(.24*math.cos(b), .24*math.sin(b), .02)], .008, ('#4a6a30', '#5f7f3c')[i % 2], 'leaf', 4, part=p)
    n.p = p
    cs = ('#ece6d8', '#7f9a5a', '#d8a0a4', '#e0c070', '#9a86a8')
    P = [(.56*math.cos(a), .52*math.sin(a), .22) for a in LIN(0, 5.24, 6)]+[(0, 0, .24)]+[(.26*math.cos(a), .24*math.sin(a), .44) for a in (.5, 2.6, 4.7)]
    for i, (u, v, h) in enumerate(P):
        a = i*1.3
        t, b = LIN(0, 1, 17), LIN(0, 2*pi, 19)
        T, B_ = np.meshgrid(t, b, indexing='ij')
        w = np.sin(np.clip(T, .001, .999)*pi)**.7
        X = .27*(2*T-1)
        Y = .135*w*np.cos(B_)
        Z = .125*w*(np.sin(B_)*(1-.25*(np.sin(B_) > 0)))+.05*(1-(2*T-1)**2)
        Z = np.where(np.sin(B_) > .8, Z+.018*np.sin(T*40), Z)
        G = np.stack([X*math.cos(a)-Y*math.sin(a), X*math.sin(a)+Y*math.cos(a), Z], -1)
        n.grid(G+(u, v, h), cs[i % 5], 'glaze', loop=True, flip=True)
    put(n.bake(), x, y, z, rz, s)


def s_bread(x, y, z, s=1.0, rz=0.0):
    """칼집 내어 구운 빵."""
    g = C(.05, .006, 3).of('skin')
    g.add(E((0, 0, .42), (1.0, .56, .44)), '#a8662c')
    for i in range(4):
        u = -.55+.36*i
        g.dab(bend([(u-.10, -.36, .70), (u+.02, 0, .90), (u+.16, .30, .76)], [.02, .062, .02], 6), '#e8cf9a', .02)

    def bake_(v, t, p):
        f = fuzz(v[:, 0]*2, v[:, 1]*2+v[:, 2], 2.4, 5, 3)
        k = np.clip((v[:, 2]-.25)/.55, 0, 1)
        d = np.abs(t-lin('#a8662c')).sum(1) < .15
        return np.where(d[:, None], np.clip(lin('#d8a860')*(1-k[:, None])+lin('#96521e')*k[:, None], 0, 1)*(.86+.28*f)[:, None], t*(.92+.12*f)[:, None])
    g.fx = [bake_]
    put(g.bake(.024), x, y, z, rz, s)


def s_hotteok(x, y, z, s=1.0, rz=0.0):
    """노릇하게 눌러 구운 호떡."""
    n = Net(5)
    n.box((0, 0, .03), (1.0, .72, .025), '#d8c8a4', 'cloth', .01)

    def col(sd):
        def f(u, v):
            q = np.hypot(u, v)
            k = fuzz(u*2.4, v*2.4, 1.8, sd, 4)
            c = blend('#d89a48', '#8a4a1c', np.clip((k-.42)/.24, 0, 1)*np.clip(1.25-q, 0, 1))
            return blend(c, '#e8c484', np.clip((q-.84)/.12, 0, 1))
        return f
    for i, (u, v, h, r) in enumerate(((-.34, .16, .10, .54), (.36, .18, .10, .54), (.02, -.16, .26, .58))):
        lathe(n, [(r*.86, 0), (r*1.0, .045), (r*1.0, .085), (r*.90, .125)], '#d8a458', 'skin', (u, v, h), 40)
        face(n, (u, v, h+.122), r*.90, col(i+3), 'glaze', 'z', .05)
    n.ball((.30, -.52, .28), (.10, .07, .05), '#5a2a10', 'glaze', 10)
    put(n.bake(), x, y, z, rz, s*1.05)


def s_chicken(x, y, z, s=1.0, rz=0.0):
    """바삭한 닭튀김 한 통."""
    n = Net(5)

    def stripe(A, T, G):
        return pick((A/(2*pi)*14) % 1 < .5, '#e8e2d4', '#a8281e')
    lathe(n, [(.56, 0), (.58, .02), (.74, .92), (.76, .95)], stripe, 'cloth', seg=70)
    a = n.bake()
    g = C(.03, .004, 3).of('skin')
    for i in range(11):
        t, k = i*2.4, .46*math.sqrt((i+.3)/11)
        q = (k*1.2*math.cos(t), k*1.2*math.sin(t), .98+.24*(1-(k/.46)**2)+.05*(i % 2))
        g.add(E(q, (.25, .19, .17), (i*.7, i*.4, i*1.1)), ('#b8742c', '#a8641f', '#c4843a')[i % 3])
    g.add(bend([(.10, -.12, 1.20), (.26, -.20, 1.52)], [.15, .07], 4), '#b8742c', .02)
    g.of('bead').add(bend([(.26, -.20, 1.50), (.32, -.23, 1.70)], [.045, .055], 4), '#e8dcc4', .006)

    def crumb(v):
        o = v.copy()
        f = fuzz(v[:, 0]+v[:, 1]*.7, v[:, 2]+v[:, 1]*.5, 11, 4, 2)-.5
        o += nrm(v-np.array((0, 0, .8)))*(f*.075)[:, None]
        return o
    for q in (a, g.bake(.020, warp=crumb)):
        put(q, x, y, z, rz, s*1.08)


def s_tofu(x, y, z, s=1.0, rz=0.0):
    """베보자기 자국이 난 두부."""
    n = Net(5)
    n.box((0, 0, .05), (1.02, .74, .05), '#9a6a40', 'wood', .012)
    U = '#ece4d0'
    n.box((-.12, .10, .34), (.66, .46, .24), U, 'skin', .030)
    for i in range(3):
        n.box((.66+.14*i, -.12-.06*i, .30-.045*i), (.055, .40, .20), U, 'skin', .022, tilt=0, rz=.10+.10*i)
    n.boxes([(-.72+.10*i, .10, .583) for i in range(13)], [(.004, .44, .002)]*13, ['#d8cfb8'], 'skin', .001, part=n.p+1)
    n.p += 1
    n.boxes([(-.12, -.30+.10*i, .583) for i in range(9)], [(.64, .004, .002)]*9, ['#d8cfb8'], 'skin', .001, part=n.p)
    put(n.bake(), x, y, z, rz, s)


def s_coffee(x, y, z, s=1.0, rz=0.0):
    """우유 거품으로 나뭇잎을 그린 커피."""
    n = Net(5)
    w = '#e6e0d4'
    lathe(n, [(.42, 0), (.50, .03), (.92, .10), (1.0, .16), (.96, .17), (.50, .09), (.02, .08)], w, 'glaze', seg=52)
    lathe(n, [(.30, .09), (.34, .12), (.52, .26), (.62, .58), (.64, .84), (.61, .86), (.585, .82), (.56, .62)], w, 'glaze', seg=52)
    n.tube([(.60, 0, .72), (.86, 0, .74), (.90, 0, .50), (.66, 0, .38), (.55, 0, .36)], .052, w, 'glaze', 10)

    def latte(u, v):
        q = np.hypot(u, v)
        c = blend('#8a5226', '#b8803e', np.clip((q-.6)/.35, 0, 1))
        d = np.abs(u)-.60*np.clip(.75-np.abs(v+.05), 0, 1)
        leaf = (d < 0) & (((v*5.2-np.abs(u)*3.4) % 1) < .56) & (np.abs(u) > .035)
        return pick(leaf, '#efe2c6', c)
    face(n, (0, 0, .77), .58, latte, 'glaze', 'z', .0)
    n.rods([(-.86, -.34, .17)], [(-.20, -.80, .17)], .020, '#a8acae', 'iron', 6)
    n.ball((-.12, -.85, .175), (.11, .075, .022), '#a8acae', 'iron', 12)
    put(n.bake(), x, y, z, rz, s)
    goods.steam(x, y+.06*s, z+.86*s, .55*s, 2)


# ------------------------------------------------------------------ 그릇
def s_onggi(x, y, z, s=1.0, rz=0.0):
    """장독 셋. 손가락으로 훑은 물결무늬가 돌아간다."""
    n = Net(5)

    def glazed(A, T, G):
        c = blend('#3a1c12', '#6a3520', np.clip(fuzz(A*2, T*7, 1.4, 4, 3)*1.1-.1, 0, 1))
        w = np.abs(T-.62-.035*np.sin(A*7))
        return pick((w < .012) | (np.abs(T-.52) < .008) | (np.abs(T-.74) < .008), '#a06a3a', c)
    for u, v, k in ((0, .12, 1.0), (-.86, -.18, .62), (.80, -.28, .52)):
        q = lambda P: [(a*k, b*k) for a, b in P]
        lathe(n, q([(.42, 0), (.46, .04), (.72, .42), (.80, .82), (.66, 1.20), (.46, 1.36), (.50, 1.42), (.47, 1.45)]), glazed, 'glaze', (u, v, 0), 48)
        lathe(n, q([(.54, 1.42), (.56, 1.47), (.46, 1.54), (.22, 1.60), (.12, 1.61), (.13, 1.66), (.17, 1.70), (.10, 1.74), (.003, 1.75)]), glazed, 'glaze', (u, v, 0), 40)
    put(n.bake(), x, y, z, rz, s)


def s_vase(x, y, z, s=1.0, rz=0.0, c='#fffaf4', d='#3f6fb8'):
    """달항아리에 쪽빛으로 매화 가지를 그린 백자."""
    n = Net(5)
    ink = lin(tame(d, .9, .62))

    def paint(A, T, G):
        k = blend('#e8e6de', '#dcdcd8', fuzz(np.cos(A)*2, T*4+np.sin(A), 1.5, 3, 3))
        u, v = np.angle(np.exp(1j*(A+pi/2))), (G[..., 2]-.95)          # 앞면을 가운데로
        b = np.abs(v-(.30*np.sin(u*1.6+.4)+.10))-.028*(1.2-np.abs(u)*.5)
        m = (b < 0) & (np.abs(u) < 1.25)
        for a0, s0, L in ((-.62, .9, .42), (.10, -1.0, .36), (.62, .8, .40), (-.20, 1.2, .30)):
            y0 = .30*math.sin(a0*1.6+.4)+.10
            t = (v-y0)*s0
            m |= (np.abs(u-a0-t*.45) < .022) & (t > 0) & (t < L)
        for a0, z0, q in ((-.45, .46, .12), (-.90, -.06, .10), (.02, -.18, .11), (.36, -.22, .09), (.84, .62, .12), (-.02, .50, .10), (.95, .20, .09), (-.72, .62, .08)):
            w, th = np.hypot(u-a0, v-z0), np.arctan2(v-z0, u-a0)
            r_ = q*(.72+.34*np.abs(np.cos(th*2.5)))
            m |= (np.abs(w-r_) < .016) | (w < q*.20)
        return pick(m, tuple(ink), k)
    lathe(n, [(.32, 0), (.34, .05), (.62, .30), (.86, .78), (.84, 1.12), (.58, 1.52), (.30, 1.68), (.27, 1.80), (.33, 1.90), (.30, 1.91), (.24, 1.80)], paint, 'glaze', seg=96, sub=8)
    put(n.bake(), x, y, z, rz, s)


def s_celadon(x, y, z, s=1.0, rz=0.0):
    """구름과 학을 상감한 청자."""
    n = Net(5)

    def inlay(A, T, G):
        k = blend('#6f9484', '#86a894', fuzz(np.cos(A)*2, T*4+np.sin(A), 1.5, 3, 3))
        z_ = G[..., 2]
        u = np.angle(np.exp(1j*(A+pi/2)))
        w = b = np.zeros(A.shape, bool)
        for row, z0 in enumerate((.72, 1.12, 1.46)):
            m = 7
            a = ((A+pi/2)/(2*pi)*m+.5*(row % 2)) % 1-.5
            p, q = a*(.80, .82, .62)[row]*1.0, z_-z0
            d = np.hypot(p, q)
            w = w | (np.abs(d-.165) < .012)
            w = w | (np.hypot(p*1.0, q*2.6) < .070) | ((np.abs(q-.05-np.abs(p)*.55) < .022) & (np.abs(p) < .125))
            b = b | ((np.abs(p-.02-q*.2) < .012) & (q < -.03) & (q > -.12)) | (np.hypot(p+.09, q-.015) < .018)
        c = pick(b, '#26302c', pick(w, '#dfe6da', k))
        c = pick((np.abs(z_-.36) < .012) | (np.abs(z_-1.66) < .010), '#dfe6da', c)
        crack = np.abs(fuzz(A*5, z_*6, 1.6, 8, 2)-.5) < .010
        return c*np.where(crack, .88, 1)[..., None]
    lathe(n, [(.34, 0), (.36, .06), (.42, .30), (.66, .80), (.84, 1.24), (.74, 1.58), (.36, 1.78), (.20, 1.86), (.20, 1.96), (.28, 2.02), (.25, 2.03), (.16, 1.96)], inlay, 'glaze', seg=110, sub=8)
    put(n.bake(), x, y, z, rz, s)


def s_teapot(x, y, z, s=1.0, rz=0.0, c='#9fc49a'):
    """찻주전자와 찻잔."""
    n = Net(5)
    k = tame(c, .7, .78)
    f = lambda A, T, G: blend(tuple(lin(k)*.9), tuple(np.clip(lin(k)*1.12, 0, 1)), fuzz(np.cos(A)*2, T*4+np.sin(A), 1.6, 3, 3))
    lathe(n, [(.36, 0), (.40, .04), (.66, .26), (.76, .54), (.62, .86), (.34, 1.00), (.30, 1.01)], f, 'glaze', (0, .06, 0), 48)
    lathe(n, [(.34, 1.0), (.34, 1.03), (.20, 1.10), (.06, 1.13), (.06, 1.18), (.10, 1.23), (.06, 1.28), (.003, 1.29)], f, 'glaze', (0, .06, 0), 36)
    n.tube(smooth([(-.62, .06, .42), (-.92, .04, .60), (-1.04, .03, .92), (-1.20, .02, 1.02)], 5), np.interp(LIN(0, 1, 16), [0, .5, 1], [.13, .075, .050]), k, 'glaze', 12)
    n.tube(smooth([(.66, .06, .82), (1.02, .06, .92), (1.10, .06, .58), (.74, .06, .34)], 5), .052, k, 'glaze', 9)
    lathe(n, [(.12, 0), (.13, .03), (.24, .12), (.28, .28), (.26, .29), (.22, .16), (.02, .14)], f, 'glaze', (-.42, -.72, 0), 32)
    n.rods([(-.42, -.72, .21)], [(-.42, -.72, .215)], .235, '#9a8a3a', 'glaze', 28)
    put(n.bake(), x, y, z, rz, s)


def s_bowl(x, y, z, s=1.0, rz=0.0):
    s_ricebowl(x, y, z, s, rz)


# ------------------------------------------------------------------ 책과 그림, 과학
def leafbook(n, x=0, y=0, z=0, w=.92, d=.64, cover='#7a3a2c', lines=True, tilt=0.0, pic=None):
    """펼친 책. 종이가 가운데로 말려 들어가고 글줄이 보인다."""
    n.box((x, y, z+.025), (w*1.06, d*1.05, .022), cover, 'glaze', .012)
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(0, 1, 49), LIN(-1, 1, 45), indexing='ij')
        h = .05+.13*np.sin(np.clip(U*1.06, 0, 1)**.42*pi*.86)
        G = np.stack([x+q*w*U, y+d*V, z+.02+h], -1)
        c = np.broadcast_to(lin('#ece4d0'), (*U.shape, 3)).copy()
        c = c*(1-.35*np.exp(-U/.05))[..., None]
        if lines:
            r = np.floor((V+1)*8.5)
            ln = (np.abs(((V+1)*8.5) % 1-.5) < .17) & (np.abs(V) < .84) & (U > .13) & (U < .90-.22*((r*7) % 5 == 2))
            word = fuzz(U*30, r*3.1, 1.0, 5+q, 1) > .22
            c = pick(ln & word, '#4a4038', c)
        if pic and q > 0:
            c = pic(U, V, c)
        n.grid(G, np.clip(c, 0, 1), 'cloth', flip=q < 0)
        e = np.stack([G[:, 0], G[:, 0]*[1, 1, 0]+[0, 0, z+.045]])
        n.grid(e, np.clip(lin('#d8ceb4')*(.85+.2*(np.arange(49) % 2))[None, :, None], 0, 1), 'cloth', flip=q > 0)
        e = np.stack([G[-1], G[-1]*[1, 1, 0]+[0, 0, z+.045]])
        n.grid(e, '#d8ceb4', 'cloth', flip=q > 0)


def s_book(x, y, z, s=1.0, rz=0.0, c='#3f8fd0'):
    n = Net(5)
    leafbook(n, 0, 0, .0, cover=tuple(tame(c, .8, .55)))
    n.tube([(.02, -.60, .20), (.05, -.70, .17), (.04, -.86, .04)], .018, '#a8322a', 'cloth', 5)
    o = n.bake()
    o.matrix_world = Matrix.Translation((x, y, z+.10*s)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(.20, 4, 'X') @ Matrix.Scale(s*1.02, 4)


def s_books(x, y, z, s=1.0, rz=0.0):
    """쌓아 둔 책."""
    n = Net(5)
    r = n.r
    h = 0
    for i, c in enumerate(('#7a2e28', '#2f4f6a', '#8a6a2e', '#3f5a3a', '#5a3a5a', '#a08a5a')):
        t = (.13, .10, .15, .09, .12, .08)[i]
        w, d, a = .82-.05*i+r.uniform(-.04, .04), .56-.03*i, r.uniform(-.16, .16)
        for zz, q in ((h+.012, 1), (h+2*t-.012, 1)):
            n.box((0, 0, zz), (w, d, .012), c, 'cloth', .006, rz=a)
        n.box((.02*math.cos(a), -.02, h+t), (w-.03, d-.035, t-.022), '#e2d8c0', 'cloth', .004, rz=a)
        n.box((-(w-.012)*math.cos(a), -(w-.012)*math.sin(a), h+t), (.014, d, t), c, 'cloth', .006, rz=a)
        for k in (.35, .75):
            n.box((-(w+.004)*math.cos(a), -(w+.004)*math.sin(a), h+2*t*k), (.003, d*.9, .008), '#c9a24a', 'gold', .002, rz=a)
        h += 2*t+.004
    put(n.bake(), x, y, z, rz, s)


def s_pencil(x, y, z, s=1.0, rz=0.0, c='#ffc93d'):
    """깎은 연필."""
    n = Net(5)
    k = tame(c, .9, .80)
    a = np.array((0, 0, 1.0))
    n.rods([(0, 0, .62)], [(0, 0, 2.0)], .20, k, 'glaze', 6)
    n.rods([(0, 0, .22)], [(0, 0, .62)], .075, '#d8b88a', 'wood', 14, r2=.195)
    n.rods([(0, 0, .04)], [(0, 0, .22)], .012, '#2a2c30', 'iron', 12, r2=.075)
    n.rods([(0, 0, 2.0)], [(0, 0, 2.16)], .205, '#b9bcbd', 'iron', 18)
    n.rods([(0, 0, 2.16)], [(0, 0, 2.36)], .19, '#c87a7a', 'skin', 18, r2=.175)
    o = n.bake()
    o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(.22, 4, 'Y') @ Matrix.Scale(s, 4)


def s_brush(x, y, z, s=1.0, rz=0.0):
    """벼루와 먹, 붓."""
    n = Net(5)
    n.box((-.20, .06, .13), (.62, .46, .13), '#2a2b2e', 'stone', .035)
    n.rods([(-.20, .0, .262)], [(-.20, .0, .268)], .34, '#0f1012', 'glaze', 30)
    n.box((-.20, .36, .27), (.30, .07, .012), '#0f1012', 'glaze', .008)
    n.box((-.66, -.52, .07), (.26, .075, .07), '#17181a', 'glaze', .012, rz=.2)
    n.box((-.66, -.525, .142), (.18, .035, .003), '#c9a24a', 'gold', .001, rz=.2)
    n.rods([(.10, -.10, .42), (.34, -.16, .70), (.99, -.32, 1.46)], [(.34, -.16, .70), (.99, -.32, 1.46), (1.04, -.33, 1.52)], [.070, .062, .066], ['#d8c8a0', '#a8834a', '#5a3a26'], 'wood', 12, r2=[.062, .050, .05])
    n.tube(smooth([(.12, -.105, .44), (.04, -.085, .34), (-.03, -.07, .275)], 5), np.interp(LIN(0, 1, 11), [0, .5, 1], [.070, .078, .008]), '#17181a', 'hair', 12)
    put(n.bake(), x, y, z, rz, s)


def s_palette(x, y, z, s=1.0, rz=0.0):
    """물감을 짜 놓은 나무 팔레트와 붓."""
    n = Net(5)
    a = LIN(0, 2*pi, 61)
    r = 1.0-.20*np.exp(-(np.angle(np.exp(1j*(a-5.3)))/.35)**2)+.04*np.cos(2*a)
    X, Y = 1.02*r*np.cos(a), .76*r*np.sin(a)
    up = lambda u, v, h: np.stack([u, v*UPV[1]*1.0+0*u, v*UPV[2]+.86+0*u], -1)+TOV*h
    k = LIN(.02, 1, 12)
    G = up(k[:, None]*X, k[:, None]*Y, .0)
    hole = np.hypot(k[:, None]*X-.52, k[:, None]*Y+.40) < .125
    f = fuzz(k[:, None]*X*.7, k[:, None]*Y*9, 1.8, 4, 3)
    n.grid(G, np.clip(pick(hole, '#3a2a1c', lin('#a8743e')*(.78+.42*f)[..., None]), 0, 1), 'wood', loop=True)
    n.grid(np.stack([up(X, Y, 0), up(X, Y, -.07)]), '#8a5a30', 'wood', flip=True)
    g = n.r
    for i, c in enumerate(('#a8261e', '#d8842a', '#d8b42a', '#3f7a3a', '#2a5a96', '#5a3a80', '#e8e4da', '#2a2624')):
        t = 1.2+i*.52
        u, v = .70*math.cos(t), .50*math.sin(t)
        q = up(np.array(u), np.array(v), .02)
        for j in range(3):
            n.ball(q+np.array((g.uniform(-.05, .05), 0, 0))+UPV*g.uniform(-.04, .04), g.uniform(.055, .095), c, 'glaze', 10, part=n.p if j else None)
    q0, q1 = up(np.array(.50), np.array(-.46), .10), up(np.array(1.10), np.array(.62), .16)
    n.rods([q0+(q1-q0)*.0, q0+(q1-q0)*.18], [q0+(q1-q0)*.18, q1], [.035, .024], ['#b9bcbd', '#7a2e24'], 'wood', 8, r2=[.030, .012])
    n.ball(q0-(q1-q0)*.06, (.045, .045, .09), '#2a5a96', 'hair', 9)
    n.box((0, .20, .05), (.52, .34, .05), '#6b4630', 'wood', .015)
    n.rods([(-.34, .22, .08), (.34, .22, .08)], [(-.34, .34, 1.0), (.34, .34, 1.0)], .030, '#6b4630', 'wood', 7)
    put(n.bake(), x, y, z, rz, s*.95)


def s_frame(x, y, z, s=1.0, rz=0.0):
    """산수화를 끼운 금빛 액자."""
    n = Net(5)
    U, V = np.meshgrid(LIN(-1, 1, 81), LIN(-1, 1, 61), indexing='ij')
    sky = blend('#d8c9a4', '#a8bcc0', (V+1)/2)
    c = sky
    for h, a, col, sd in ((.30, .34, '#8fa0a0', 2), (.02, .40, '#647f74', 5), (-.34, .30, '#3f5f48', 9)):
        ridge = h+a*(fuzz(U*1.6, U*0+sd, 1.6, sd, 4)-.45)*1.6
        c = pick(V < ridge, blend(col, tuple(np.clip(lin(col)*1.3, 0, 1)), fuzz(U*6, V*6, 1.6, sd, 3)), c)
    c = pick(V < -.62+.05*np.sin(U*5), blend('#8fb0b8', '#c8d8d8', (np.sin(V*60+U*4) > .4)*1.0), c)
    c = pick(np.hypot(U-.55, (V-.62)*.75) < .11, '#d8a24a', c)
    up = lambda u, v, h: np.stack([u, v*.10+.05+0*u, v*.70+1.02+0*u], -1)+np.array((0, -h, 0))
    n.grid(up(U*.98, V, 0), np.clip(c, 0, 1), 'cloth')
    for a, b in ((((0, 1.0), (1.10, .10))), ((0, -1.0), (1.10, .10)), ((1.06, 0), (.10, 1.05)), ((-1.06, 0), (.10, 1.05))):
        p = up(np.array(a[0]*1.0), np.array(a[1]), .02)
        n.box(p, (b[0], .06, b[1]*.70), '#b08a3e', 'gold', .022, tilt=-.14)
    for q in (-1, 1):
        n.rods([(q*.62, -.16, 0), (q*.62, .52, 0)], [(q*.62, -.05, .34), (q*.62, .20, 1.5)], .032, '#6b4630', 'wood', 7)
    n.box((0, -.08, .29), (.80, .09, .03), '#6b4630', 'wood', .01)
    put(n.bake(), x, y, z, rz, s)


def lens(n, c, r, L, axis='y'):
    """카메라와 망원경의 렌즈."""
    c = np.array(c, float)
    d = np.array((0, -1., 0)) if axis == 'y' else np.array(axis, float)
    n.rods([c, c+d*L*.55], [c+d*L*.55, c+d*L], [r, r*.90], ['#2a2c30', '#b9bcbd'], 'iron', 28)
    n.rods([c+d*L], [c+d*(L+.004)], r*.80, '#16202c', 'glass', 28)
    n.rods([c+d*(L+.004)], [c+d*(L+.007)], r*.46, '#3a5a80', 'glass', 24)


def s_camera(x, y, z, s=1.0, rz=0.0):
    """은빛 옛 사진기."""
    n = Net(5)
    n.box((0, 0, .62), (.86, .26, .34), '#26282b', 'cloth', .05)
    n.box((0, 0, 1.00), (.87, .27, .075), '#b9bcbd', 'iron', .03)
    n.box((0, 0, .27), (.87, .27, .035), '#b9bcbd', 'iron', .02)
    n.box((0, 0, 1.13), (.27, .22, .085), '#b9bcbd', 'iron', .03)
    n.box((0, -.222, 1.13), (.18, .008, .05), '#2a3a4a', 'glass', .004)
    n.rods([(.56, 0, 1.06), (-.58, 0, 1.06), (-.28+.62, 0, 1.06)], [(.56, 0, 1.17), (-.58, 0, 1.15), (.34, 0, 1.12)], [.12, .10, .05], '#a8abac', 'iron', 20)
    lens(n, (0, -.24, .62), .32, .40)
    n.tube(smooth([(-.88, 0, .98), (-1.12, -.12, .62), (-.86, -.42, .10), (-.10, -.66, .04), (.72, -.52, .06), (1.08, -.14, .52), (.88, 0, .98)], 5), .028, '#5a3a26', 'cloth', 5)
    put(n.bake(), x, y, z, rz, s)


def s_film(x, y, z, s=1.0, rz=0.0):
    """릴이 도는 옛 영사기."""
    n = Net(5)
    n.box((0, 0, .74), (.52, .22, .30), '#3a4a44', 'iron', .03)
    n.box((0, 0, .40), (.60, .30, .045), '#26282b', 'iron', .015)
    for q in (-1, 1):
        n.rods([(q*.44, -.20, .38), (q*.44, .20, .38)], [(q*.60, -.32, 0), (q*.60, .32, 0)], .030, '#26282b', 'iron', 7)
    lens(n, (-.50, 0, .80), .13, .34, (-1, 0, 0))
    a = LIN(0, 2*pi, 41)
    for c, r in (((-.30, 0, 1.52), .42), ((.44, 0, 1.42), .36)):
        for y_ in (-.10, .10):
            for k in (1.0, .30):
                n.tube(np.stack([c[0]+r*k*np.cos(a), np.full(41, y_), c[2]+r*k*np.sin(a)], 1), .022, '#a8abac', 'iron', 7, cap=False)
            b = LIN(0, 2*pi, 7)[:-1]+.3
            n.rods(np.stack([c[0]+r*.30*np.cos(b), np.full(6, y_), c[2]+r*.30*np.sin(b)], 1), np.stack([c[0]+r*np.cos(b), np.full(6, y_), c[2]+r*np.sin(b)], 1), .030, '#a8abac', 'iron', 6)
        n.rods([(c[0], -.09, c[2])], [(c[0], .09, c[2])], r*.70, '#17181a', 'glaze', 34)
        n.rods([(c[0], -.02, c[2])], [(c[0]*.6, -.02, 1.0)], .030, '#3a4a44', 'iron', 7)
    n.grid(np.stack([np.stack([[-.70, -.9], [q, q], [1.36, 1.0]], 1) for q in (-.05, .05)]), '#17181a', 'glaze')
    n.box((.545, 0, .80), (.02, .10, .10), '#e8c88a', 'glow', .004)
    put(n.bake(), x, y, z, rz, s)


def s_robot(x, y, z, s=1.0, rz=0.0, c='#3f8fd0'):
    """양철 로봇."""
    n = Net(5)
    k = tuple(tame(c, .70, .72))
    st = '#a8abac'
    n.box((0, 0, 1.02), (.40, .27, .38), k, 'iron', .05)
    n.box((0, -.275, 1.10), (.25, .012, .17), '#d8d4ca', 'iron', .01)
    for i, q in enumerate(('#b8302a', '#d8a22a', '#3f7a3a')):
        n.rods([(-.15+.15*i, -.285, 1.16)], [(-.15+.15*i, -.310, 1.16)], .045, q, 'glass', 14)
    n.box((0, -.290, 1.00), (.18, .004, .025), '#26282b', 'glaze', .002)
    n.rods([(0, 0, 1.38)], [(0, 0, 1.50)], .12, st, 'iron', 16)
    n.box((0, -.01, 1.72), (.33, .27, .235), k, 'iron', .06)
    for q in (-1, 1):
        n.rods([(q*.14, -.27, 1.76)], [(q*.14, -.315, 1.76)], .080, st, 'iron', 18)
        n.rods([(q*.14, -.315, 1.76)], [(q*.14, -.322, 1.76)], .058, '#f0dca0', 'glow', 18)
        n.rods([(q*.33, 0, 1.74)], [(q*.40, 0, 1.74)], .085, st, 'iron', 14)
        n.rods([(q*.40, 0, 1.26)], [(q*.52, 0, 1.26)], .105, st, 'iron', 16)
        P = smooth([(q*.54, 0, 1.24), (q*.66, -.06, 1.02), (q*.62, -.26, .84)], 6)
        n.tube(P, .066, st, 'iron', 10)
        for i in range(1, len(P)-1):
            n.ball(P[i], (.078, .078, .030), '#8d9193', 'iron', 10)
        n.rods([(q*.62, -.26, .86)], [(q*.60, -.36, .74)], .085, k, 'iron', 14)
        for w in (-1, 1):
            n.box((q*.59+w*.055, -.43, .70), (.022, .055, .055), k, 'iron', .012)
        n.rods([(q*.19, 0, .66)], [(q*.19, 0, .22)], .105, st, 'iron', 14)
        n.box((q*.19, -.06, .11), (.145, .24, .11), k, 'iron', .045)
    n.boxes([(-.12+.048*i, -.278, 1.585) for i in range(6)], [(.016, .008, .038)]*6, ['#26282b'], 'glaze', .003)
    n.rods([(0, 0, 1.94)], [(0, 0, 2.16)], .018, st, 'iron', 6)
    n.ball((0, 0, 2.19), .055, '#b8302a', 'glass', 12)
    put(n.bake(), x, y, z, rz, s)


def s_telescope(x, y, z, s=1.0, rz=0.0):
    """별을 보는 천체 망원경."""
    n = Net(5)
    a, b = np.array((.62, .10, 1.02)), np.array((-.72, -.12, 1.88))
    d = (b-a)/np.linalg.norm(b-a)
    n.rods([a, a+d*1.20, a+d*.42], [a+d*1.22, b, a+d*.60], [.165, .205, .180], ['#d8d4ca', '#26282b', '#26282b'], 'glaze', 30)
    n.rods([b], [b+d*.006], .175, '#1a2a44', 'glass', 28)
    n.rods([a-d*.24], [a], .075, '#a8abac', 'iron', 18)
    e = np.array((.0, -.25, .95))
    e = nrm(e-d*(e @ d))
    n.rods([a-d*.16], [a-d*.16+e*.20], .055, '#26282b', 'iron', 14)
    p = a+d*.62
    n.rods([p+e*.23-d*.22], [p+e*.23+d*.24], .042, '#26282b', 'iron', 12)
    m = a+d*.52
    n.rods([m-(0, 0, .18)], [m-(0, 0, .42)], .085, '#3a3e42', 'iron', 14)
    n.rods([m-(-.06, 0, .30)], [m+(.40, .06, -.40)], .022, '#a8abac', 'iron', 7)
    n.rods([m+(.36, .05, -.385)], [m+(.46, .07, -.41)], .085, '#3a3e42', 'iron', 14)
    q = m-(0, 0, .40)
    for t in (-2.2, -.6, 1.1):
        f = np.array((.56*math.cos(t), .50*math.sin(t), 0))
        n.rods([q], [(q[0]+f[0], q[1]+f[1], 0)], .036, '#8a5f3a', 'wood', 8, r2=.024)
    put(n.bake(), x, y, z, rz, s)


def s_globe(x, y, z, s=1.0, rz=0.0):
    """받침 달린 지구본."""
    n = Net(5)
    a, b = LIN(-pi/2, pi/2, 61), LIN(0, 2*pi, 121)
    U = np.stack([np.cos(a)[:, None]*np.cos(b), np.cos(a)[:, None]*np.sin(b), np.sin(a)[:, None]*np.ones(121)], -1)
    lat, lon = np.degrees(np.broadcast_to(a[:, None], (61, 121))), (np.degrees(np.broadcast_to(b[None], (61, 121)))+90+127) % 360-180   # 동경 127도가 앞
    land = np.zeros(lat.shape, bool)
    j = (fuzz(lon*.05, lat*.05, 1.8, 4, 4)-.5)*16
    for la, lo, p, q, t in ((52, 92, 24, 58, 0), (32, 105, 16, 22, 0), (22, 78, 13, 10, 0), (14, 102, 12, 7, 0), (48, 20, 13, 22, 0), (8, 20, 28, 22, 0), (-12, 26, 22, 13, 0), (24, 45, 11, 12, 0), (-25, 134, 11, 18, 0), (0, 114, 6, 8, 0), (-5, 141, 4, 9, 0), (50, -100, 20, 34, 0), (32, -98, 12, 18, 0), (-10, -58, 18, 18, 0), (-35, -66, 18, 7, 0), (72, -40, 9, 16, 0), (37.5, 127.5, 4.0, 2.6, 0), (37, 138, 5, 3.4, 0), (42, 143, 3, 3, 0)):
        dl = (lon-lo+180) % 360-180
        land |= np.hypot((lat-la)/p, dl/q) < 1+j/38
    land |= lat < -72+j*.3
    f = fuzz(lon*.08, lat*.08, 1.6, 7, 3)
    c = pick(land, pick(np.abs(lat) > 66, '#e0ddd2', blend('#5f7a3a', '#b8975a', np.clip((f-.35)/.3, 0, 1))), blend('#2f6288', '#4a86a8', f))
    grid_ = ((np.abs((lat+7.5) % 15-7.5) < .5) | (np.abs((lon+7.5) % 15-7.5) < .5/np.maximum(np.cos(np.radians(lat)), .2))) & (np.abs(lat) < 80)
    c = c*np.where(grid_, .84, 1)[..., None]
    t = .41
    Rm = np.array(((math.cos(t), 0, math.sin(t)), (0, 1, 0), (-math.sin(t), 0, math.cos(t))))
    q0 = np.array((0, 0, 1.22))
    n.grid(q0+(U*.70) @ Rm.T, np.clip(c, 0, 1), 'glaze', flip=True)
    a = LIN(-pi/2-.12, pi/2+.12, 41)
    P = q0+np.stack([.80*np.cos(a), 0*a, .80*np.sin(a)], 1) @ Rm.T
    n.tube(P, .034, '#b98f3e', 'gold', 8)
    ax = np.array((0, 0, 1.)) @ Rm.T
    n.rods([q0+ax*.68, q0-ax*.68], [q0+ax*.88, q0-ax*.88], .028, '#b98f3e', 'gold', 8)
    n.rods([(.30, 0, .47), (.02, 0, .12)], [(.10, 0, .16), (.02, 0, .14)], .050, '#b98f3e', 'gold', 10)
    lathe(n, [(.48, 0), (.50, .04), (.42, .09), (.14, .13), (.08, .20), (.12, .28), (.06, .32)], '#6b4630', 'wood', seg=40)
    put(n.bake(), x, y, z, rz, s)


def cog(n, c, r, m, w=.10, col='#a8823e', kind='gold', hole=.26, phase=0.0, spokes=5):
    """톱니바퀴. 앞(-Y)을 본다."""
    c = np.array(c, float)
    a = LIN(0, 2*pi, m*12+1)+phase
    f = ((a-phase)/(2*pi)*m) % 1
    R_ = r*np.where(f < .08, .86+.14*f/.08, np.where(f < .42, 1.0, np.where(f < .50, 1-.14*(f-.42)/.08, .86)))
    ri = r*.62
    ring = lambda q, y_: np.stack([c[0]+q*np.cos(a), np.full(len(a), c[1]+y_), c[2]+q*np.sin(a)], 1)
    for y_, fl in ((-w, False), (w, True)):
        n.grid(np.stack([ring(ri, y_), ring(R_, y_)]), col, kind, flip=fl, part=n.p+1 if y_ < 0 else n.p)
    n.grid(np.stack([ring(R_, -w), ring(R_, w)]), mul(col, .85), kind, part=n.p, flip=False)
    n.grid(np.stack([ring(ri, w), ring(ri, -w)]), mul(col, .7), kind, part=n.p, flip=False)
    b = LIN(0, 2*pi, spokes+1)[:-1]+phase
    n.rods(np.broadcast_to(c, (spokes, 3)), np.stack([c[0]+ri*1.02*np.cos(b), np.full(spokes, c[1]), c[2]+ri*1.02*np.sin(b)], 1), w*.62, col, kind, 7)
    n.rods([c-(0, w*1.4, 0)], [c+(0, w*1.4, 0)], r*hole, mul(col, .92), kind, 22)
    n.rods([c-(0, w*1.42, 0)], [c-(0, w*1.40, 0)], r*hole*.45, '#26221c', 'iron', 16)


def s_gear(x, y, z, s=1.0, rz=0.0, c='#e09a3a'):
    """맞물려 도는 톱니바퀴 셋."""
    n = Net(5)
    cog(n, (-.14, 0, 1.04), .68, 16, .10, '#a8823e')
    cog(n, (.72, .02, .66), .40, 10, .09, '#8d9193', 'iron', phase=.22, spokes=4)
    cog(n, (.56, .02, 1.56), .34, 9, .09, '#8a5a36', 'bronze', phase=.1, spokes=4)
    n.box((.18, .12, .10), (.92, .24, .10), '#4a4f53', 'iron', .02)
    for q, h in ((-.14, 1.04), (.72, .66), (.56, 1.56)):
        n.box((q, .20, h/2+.08), (.055, .04, h/2), '#4a4f53', 'iron', .01)
    put(n.bake(), x, y, z, rz, s)


# ------------------------------------------------------------------ 운동과 놀이
PHI = (1+5**.5)/2
ICO = nrm(np.array([(0, a, b*PHI) for a in (-1, 1) for b in (-1, 1)]+[(a, b*PHI, 0) for a in (-1, 1) for b in (-1, 1)]+[(b*PHI, 0, a) for a in (-1, 1) for b in (-1, 1)], float))
_T = [(i, j, k) for i in range(12) for j in range(i+1, 12) for k in range(j+1, 12) if ICO[i] @ ICO[j] > .44 and ICO[j] @ ICO[k] > .44 and ICO[i] @ ICO[k] > .44]
HEX = nrm(np.array([ICO[list(t)].sum(0) for t in _T]))


def football(n, c, r, rot=(.3, .5)):
    """가죽을 이은 축구공."""
    a, b = LIN(-pi/2, pi/2, 57), LIN(0, 2*pi, 113)
    U = np.stack([np.cos(a)[:, None]*np.cos(b), np.cos(a)[:, None]*np.sin(b), np.sin(a)[:, None]*np.ones(113)], -1)
    Q = np.array(Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Z'))
    V = U @ Q
    d5, d6 = (V @ ICO.T), (V @ HEX.T)
    m5, s6 = d5.max(-1), np.sort(d6, -1)
    pent = m5 > np.cos(.352)
    e = np.minimum(np.abs(np.arccos(np.clip(m5, -1, 1))-.352), np.where(pent, 9, (s6[..., -1]-s6[..., -2])*1.35))
    seam = np.exp(-(e/.020)**2)
    col = pick(pent, '#26282b', '#e6e2d8')*(1-.55*seam)[..., None]
    n.grid(np.array(c)+U*(r*(1-.022*seam))[..., None], np.clip(col, 0, 1), 'glaze', flip=True)


def s_ball(x, y, z, s=1.0, rz=0.0):
    n = Net(5)
    football(n, (0, 0, .80), .80)
    put(n.bake(), x, y, z, rz, s)


def s_baseball(x, y, z, s=1.0, rz=0.0):
    """실밥이 붉은 야구공과 방망이."""
    n = Net(5)
    a, b = LIN(-pi/2, pi/2, 57), LIN(0, 2*pi, 113)
    U = np.stack([np.cos(a)[:, None]*np.cos(b), np.cos(a)[:, None]*np.sin(b), np.sin(a)[:, None]*np.ones(113)], -1)
    t = LIN(0, 2*pi, 181)
    k = .44
    S_ = np.stack([np.cos(t)-0*t, np.sin(t), k*np.sin(2*t)*1.9], 1)
    S_ = nrm(np.stack([np.cos(t)*(1)+.32*np.cos(3*t), np.sin(t)-.32*np.sin(3*t), 1.02*np.sin(2*t)], 1))
    d = np.arccos(np.clip(U @ S_.T, -1, 1))
    i, m = d.argmin(-1), d.min(-1)
    c = pick(m < .012, '#c8bca4', '#e8e2d4')
    c = pick((m > .02) & (m < .085) & ((i % 5) < 2), '#a8281e', c)
    n.grid(np.array((-.22, 0, .70))+U*.70, np.clip(c, 0, 1), 'skin', flip=True)
    P = np.array([(.50, .16, .10), (.66, .10, .75), (.86, .02, 1.55), (.94, -.01, 1.90), (.95, -.02, 1.95)])
    n.tube(smooth(list(P), 5), np.interp(LIN(0, 1, 21), [0, .06, .40, .80, .96, 1], [.10, .17, .155, .075, .062, .10]), '#b88a50', 'wood', 16)
    put(n.bake(), x, y, z, rz, s)


def s_trophy(x, y, z, s=1.0, rz=0.0):
    n = Net(5)
    n.box((0, 0, .12), (.46, .40, .12), '#3a2a22', 'wood', .02)
    n.box((0, 0, .28), (.38, .33, .05), '#3a2a22', 'wood', .015)
    n.box((0, -.402, .12), (.24, .006, .06), '#c9a24a', 'gold', .003)
    lathe(n, [(.30, .33), (.30, .37), (.12, .46), (.075, .62), (.13, .70), (.09, .78), (.30, .92), (.50, 1.18), (.56, 1.56), (.60, 1.60), (.55, 1.60), (.48, 1.24), (.02, 1.02)], '#c49a3c', 'gold', seg=48, bump=lambda a, t: 1+.012*np.cos(16*a)*((t > .30) & (t < .55)))
    for q in (-1, 1):
        n.tube(smooth([(q*.54, 0, 1.46), (q*.86, 0, 1.52), (q*.88, 0, 1.20), (q*.60, 0, 1.02), (q*.40, 0, 1.04)], 6), .038, '#c49a3c', 'gold', 9)
        n.tube(smooth([(q*.06, -.30, .74), (q*.12, -.40, .60), (q*.24, -.44, .30)], 4), .045, '#a8281e' if q < 0 else '#2f4f7a', 'cloth', 6, oval=(1, .35))
    for i in range(5):
        a = pi/2+2*pi*i/5
        n.rods([(0, -.565, 1.38)], [(.13*math.cos(a), -.565, 1.38+.13*math.sin(a))], .045, '#e0b858', 'gold', 5, r2=.004, part=n.p+1 if i == 0 else n.p)
    put(n.bake(), x, y, z, rz, s)


def taegeuk_(u, v, r=1.0, tilt=.588):
    """태극 무늬의 색. 빨강이 위, 파랑이 아래로 휘돈다."""
    a = -tilt
    p, q = u*math.cos(a)-v*math.sin(a), u*math.sin(a)+v*math.cos(a)
    red = q > 0
    red = np.where(np.hypot(p+r/2, q) < r/2, True, red)
    red = np.where(np.hypot(p-r/2, q) < r/2, False, red)
    return pick(red, '#b8283a', '#1f4080')


def s_drum(x, y, z, s=1.0, rz=0.0):
    """태극을 그린 큰북. 나무 북틀에 얹었다."""
    n = Net(5)
    cz = 1.12

    def body(A, T, G):
        k = np.abs((A/(2*pi)*18) % 1-.5)
        c = np.where((k > .46)[..., None], lin('#5a1c16'), blend('#8f2a20', '#a83a2a', fuzz(A*4, T*3, 1.4, 3, 2)))
        return pick(np.abs(T-.5) < .055, '#b98f3e', c)
    lathe(n, [(.72, -.52), (.80, -.30), (.83, 0), (.80, .30), (.72, .52)], body, 'glaze', (0, 0, cz), 56, axis='y')

    def skin(u, v):
        q = np.hypot(u, v)
        c = blend('#d8c49a', '#c0a878', fuzz(u*2, v*2, 1.6, 3, 3))
        c = pick(q < .62, taegeuk_(u/.62, v/.62), c)
        return pick(np.abs(q-.66) < .022, '#26221c', c)
    face(n, (0, -.525, cz), .73, skin, 'skin', 'y', .03)
    face(n, (0, .525, cz), .73, '#c8b288', 'skin', 'y')
    a = LIN(0, 2*pi, 33)[:-1]
    P = np.stack([.755*np.cos(a), np.full(32, -.47), cz+.755*np.sin(a)], 1)
    for p in P:
        n.ball(p, .030, '#b98f3e', 'gold', 7, part=n.p)
    for q in (-1, 1):
        n.rods([(q*.86, -.48, 0), (q*.86, .48, 0)], [(q*.70, .0, 1.02), (q*.70, .0, 1.02)], .055, '#6b3a26', 'wood', 8)
        n.box((q*.86, 0, .06), (.07, .60, .06), '#6b3a26', 'wood', .015)
        n.tube([(q*.70, -.02, 1.0), (q*.88, -.02, 1.24), (q*.86, -.02, 1.44)], .045, '#6b3a26', 'wood', 7)
    for q in (-1, 1):
        n.rods([(q*.34-.20, -.72, .10)], [(q*.34+.26, -.66, .16)], .026, '#a8794a', 'wood', 7)
        n.ball((q*.34+.28, -.655, .165), .055, '#a8322a', 'cloth', 9)
    put(n.bake(), x, y, z, rz, s*.96)


def s_janggu(x, y, z, s=1.0, rz=0.0):
    """줄을 맨 장구."""
    n = Net(5)
    cz = .74
    lathe(n, [(.50, -.74), (.44, -.52), (.24, -.20), (.15, 0), (.24, .20), (.44, .52), (.50, .74)], lambda A, T, G: blend('#8a2f22', '#6a2018', fuzz(A*3, T*4, 1.5, 3, 3)), 'glaze', (0, 0, cz), 44, axis='x')
    a = LIN(0, 2*pi, 41)
    for q in (-1, 1):
        k = LIN(.01, 1, 11)
        Q, A = np.meshgrid(k, a, indexing='ij')
        c = blend('#d8c49a', '#c0a878', fuzz(Q*np.cos(A)*2, Q*np.sin(A)*2, 1.6, 3, 3))
        n.grid(np.stack([np.full(Q.shape, q*.80), .60*Q*np.cos(A), cz+.60*Q*np.sin(A)], -1), c, 'skin', flip=q < 0, loop=True)
        n.tube(np.stack([np.full(41, q*.78), .60*np.cos(a), cz+.60*np.sin(a)], 1), .030, '#3a2a22', 'iron', 7, cap=False)
    m = 9
    b = LIN(0, 2*pi, m+1)[:-1]
    A_ = np.stack([np.full(m, -.77), .61*np.cos(b), cz+.61*np.sin(b)], 1)
    B_ = np.stack([np.full(m, .77), .61*np.cos(b+pi/m), cz+.61*np.sin(b+pi/m)], 1)
    n.rods(A_, B_, .014, '#d8b45a', 'cloth', 5)
    n.rods(B_, np.roll(A_, -1, 0), .014, '#d8b45a', 'cloth', 5)
    for p, q in zip(A_, B_):
        c = p*.72+q*.28
        n.ball(c, (.085, .040, .040), '#2f4a6a', 'cloth', 8)
    for q in (-1, 1):
        n.box((q*.56, 0, .06), (.05, .44, .06), '#5a3a26', 'wood', .015)
        n.rods([(q*.56, -.38, .06), (q*.56, .38, .06)], [(q*.50, -.30, .36), (q*.50, .30, .36)], .035, '#5a3a26', 'wood', 7)
    n.rods([(-.70, -.74, .05)], [(.10, -.86, .05)], .018, '#c9a86a', 'wood', 6)
    n.rods([(.24, -.82, .05)], [(.92, -.70, .05)], .024, '#a8794a', 'wood', 6)
    n.ball((.96, -.69, .06), .055, '#a8794a', 'wood', 9)
    put(n.bake(), x, y, z, rz, s*1.02)


def s_kite(x, y, z, s=1.0, rz=0.0):
    """가운데 구멍이 뚫린 방패연."""
    n = Net(5)
    U, V = np.meshgrid(LIN(-1, 1, 51), LIN(-1, 1, 61), indexing='ij')
    X_, Y_ = np.array((math.cos(.22), 0, 0))+UPV*math.sin(.22), UPV*math.cos(.22)-np.array((math.sin(.22), 0, 0))
    q0 = np.array((0, 0, 1.55))
    P = q0+.56*U[..., None]*X_+.72*V[..., None]*Y_+TOV*(.12*(1-U**2))[..., None]
    q = np.hypot(U*.56, V*.72)
    c = np.broadcast_to(lin('#ece4d0'), (*U.shape, 3))
    c = pick(V > .42, pick(U < 0, '#a8281e', '#1f4080'), c)
    c = pick(V < -.62, '#2a2624', c)
    c = pick((q > .20) & (q < .27), '#c8902a', c)
    c = pick((V > .42) & (np.abs(V-.44) < .025), '#26221c', c)
    P = np.where((q < .185)[..., None], np.nan, P)
    ok = ~np.isnan(P[..., 0])
    G = np.nan_to_num(P)
    i = np.arange(U.size).reshape(U.shape)
    f = ok[:-1, :-1] & ok[1:, :-1] & ok[1:, 1:] & ok[:-1, 1:]
    a, b, d, e = i[:-1, :-1][f], i[1:, :-1][f], i[1:, 1:][f], i[:-1, 1:][f]
    F = np.concatenate([np.stack([a, b, d], 1), np.stack([a, d, e], 1)])
    n.raw(G, np.broadcast_to(TOV, (*U.shape, 3)), F, np.clip(c, 0, 1).reshape(-1, 3), 'cloth')
    at_ = lambda u, v: q0+.56*u*X_+.72*v*Y_+TOV*(.12*(1-u*u)+.014)
    for p, w in (((-1, 1), (1, -1)), ((1, 1), (-1, -1)), ((0, 1), (0, -1)), ((-1, 1), (1, 1)), ((-1, 0), (1, 0))):
        n.tube([at_(p[0]+(w[0]-p[0])*t, p[1]+(w[1]-p[1])*t)-TOV*.03 for t in LIN(0, 1, 9)], .014, '#b8904e', 'wood', 5)
    for u in (-.86, .86):                                        # 꼬리
        t = LIN(0, 1, 15)
        L = np.stack([at_(u, -1)-UPV*.62*k+X_*.09*math.sin(k*8+u*2)+TOV*.03*math.sin(k*6) for k in t])
        n.grid(np.stack([L-X_*.05, L+X_*.05], 1), '#ece4d0', 'cloth')
    t = LIN(0, 1, 13)
    n.tube(np.stack([at_(0, 0)*(1-k)+np.array((.95, -.45, .02))*k-np.array((0, 0, 1))*.32*math.sin(pi*k) for k in t]), .008, '#e8e2d4', 'cloth', 4)
    n.rods([(.88, -.45, .06), (.88, -.45, .06)], [(1.10, -.45, .06), (.80, -.45, .06)], [.075, .020], '#8a5f3a', 'wood', 12)
    ob = n.bake()
    ob['air'] = 1.2
    put(ob, x, y, z, rz, s*1.02)


def s_balloon(x, y, z, s=1.0, rz=0.0, c=('#e0483a', '#ffc93d', '#fffaf0')):
    """바구니에 손님을 태운 열기구."""
    n = Net(5)
    q = [lin(cloth_(v)) for v in c]
    m = 24

    def gore(A, T, G):
        i = np.floor(A/(2*pi)*m+.5*0).astype(int)
        z_ = G[..., 2]
        k = np.stack(q)[(i//2+np.floor(T*7).astype(int)*0) % len(q)]
        k = pick((T > .46) & (T < .60) & (np.abs(((T-.46)/.14)-.5)*2 < 1-np.abs((A/(2*pi)*m/2) % 1-.5)*2), tuple(q[(1) % len(q)]*.55), k)
        w = np.abs((A/(2*pi)*m) % 1-.5)
        return np.clip(k*np.where(w > .46, .72, 1)[..., None], 0, 1)
    lathe(n, [(.16, 1.30), (.22, 1.36), (.42, 1.66), (.66, 2.10), (.74, 2.52), (.62, 2.92), (.34, 3.14), (.003, 3.20)], gore, 'cloth', seg=m*4, bump=lambda a, t: 1-.028*(np.abs((a/(2*pi)*m) % 1-.5)*2)**3)
    a = LIN(0, 2*pi, 9)[:-1]+.2
    n.rods(np.stack([.20*np.cos(a), .20*np.sin(a), np.full(8, 1.32)], 1), np.stack([.17*np.cos(a), .15*np.sin(a), np.full(8, .78)], 1), .007, '#3a3a3a', 'iron', 4)
    n.box((0, 0, 1.08), (.06, .05, .05), '#8d9193', 'iron', .01)
    n.rods([(0, 0, 1.13)], [(0, 0, 1.30)], .040, '#f0b04a', 'glow', 8, r2=.004)
    U, V = np.meshgrid(LIN(0, 1, 5), LIN(0, 1, 5), indexing='ij')
    wv = lambda p, r_: np.clip(lin('#9a6a36')*(.80+.35*((np.floor(p*14)+np.floor(r_*7)) % 2))[..., None], 0, 1)
    for sx, sy, hx, hy in ((0, -1, .25, .20), (0, 1, .25, .20), (1, 0, .25, .20), (-1, 0, .25, .20)):
        A, Z = np.meshgrid(LIN(-1, 1, 33), LIN(0, 1, 13), indexing='ij')
        k = .88+.12*Z
        G = np.stack([(A*hx if sx == 0 else np.full(A.shape, sx*hx))*k, (A*hy if sy == 0 else np.full(A.shape, sy*hy))*k, .46+.34*Z], -1)
        n.grid(G, wv((A+1)/2, Z), 'straw', flip=(sy > 0 or sx < 0))
    n.box((0, 0, .47), (.22, .175, .02), '#7a5230', 'straw', .006)
    e = np.array([(-.25, -.20, .80), (.25, -.20, .80), (.25, .20, .80), (-.25, .20, .80), (-.25, -.20, .80)])
    for i in range(4):
        n.rods([e[i]], [e[i+1]], .024, '#5a3a24', 'cloth', 7)
    for i, (u, v, k) in enumerate(((-.10, -.02, '#3f6f9a'), (.11, .02, '#b85a4a'))):
        n.ball((u, v, .80), (.075, .060, .11), k, 'cloth', 10)
        n.ball((u, v-.01, .955), (.056, .058, .066), '#e0ac88', 'skin', 10)
        n.ball((u, v+.012, .978), (.060, .060, .058), ('#2a201e', '#5a3a26')[i], 'hair', 10)
    put(n.bake(), x, y, z-.42*s, rz, s*.96)


def s_snowman(x, y, z, s=1.0, rz=0.0):
    g = C(.05, .012, 3).of('snow')
    g.add(E((0, 0, .48), (.60, .56, .50)), '#eef0f2')
    g.add(E((0, 0, 1.16), (.42, .40, .38)), '#eef0f2', .05)
    g.add(E((0, 0, 1.70), (.31, .30, .29)), '#eef0f2', .04)
    a = g.bake(.024)
    n = Net(5)
    n.rods([(0, .02, 1.88), (0, .02, 1.90)], [(0, .02, 1.91), (0, .02, 2.22)], [.34, .215], '#2a2a2e', 'cloth', 26, r2=[.34, .23])
    n.rods([(0, .02, 1.92)], [(0, .02, 1.99)], .222, '#a8281e', 'cloth', 26)
    n.rods([(0, -.28, 1.68)], [(.02, -.58, 1.62)], .045, '#d8702a', 'skin', 9, r2=.006)
    for q in (-1, 1):
        n.ball((q*.10, -.285, 1.78), (.032, .020, .034), '#1c1a1a', 'stone', 8)
        n.rods([(q*.36, 0, 1.22)], [(q*.92, -.10, 1.52)], .026, '#5a4230', 'wood', 6, r2=.012)
        for t, u in ((.70, .16), (.82, -.14)):
            p = np.array((q*.36, 0, 1.22))*(1-t)+np.array((q*.92, -.10, 1.52))*t
            n.rods([p], [p+(q*.12, 0, u)], .013, '#5a4230', 'wood', 5, r2=.006)
    for i in range(6):
        t = -.6+.24*i
        n.ball((.13*math.sin(t), -.275+.02*abs(t), 1.60-.045*math.cos(t*1.2)+.03), .014, '#1c1a1a', 'stone', 6)
    for h in (1.02, 1.20, 1.34):
        n.ball((0, -.40+.02*(h > 1.3), h), .034, '#1c1a1a', 'stone', 8)
    t = LIN(0, 2*pi, 31)
    n.tube(np.stack([.33*np.cos(t), .32*np.sin(t), 1.385+.02*np.sin(3*t)], 1), .060, '#a8322a', 'cloth', 9, cap=False)
    n.tube(smooth([(.12, -.31, 1.38), (.18, -.43, 1.22), (.17, -.46, .96)], 5), .058, '#a8322a', 'cloth', 8, oval=(1, .5))
    for o in (a, n.bake()):
        put(o, x, y, z, rz, s)


def s_heart(x, y, z, s=1.0, rz=0.0, c='#d8394a'):
    """유리로 빚은 하트. 보는 사람을 향한다."""
    n = Net(4)
    a, q = LIN(0, 2*pi, 121), LIN(0, 1, 24)
    hx, hy = 16*np.sin(a)**3/17, (13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))/17
    o = np.array((0, 0, 1.0))
    X_, T = np.array((1., 0, 0)), nrm(np.array(TOV, float))
    k = lin(tame(c, .98, .86))
    for sg in (1, -1):
        D_ = .30*np.sqrt(np.clip(1-q**2.2, 0, 1))
        G = o+(np.outer(q, hx)*.66)[..., None]*X_+(np.outer(q, hy)*.66)[..., None]*np.array(UPV, float)+(sg*D_)[:, None, None]*T
        n.grid(G, np.clip(k*(.80+.35*(1-q))[:, None, None]*np.ones((24, 121, 3)), 0, 1), 'glaze', flip=sg < 0, part=n.p+1 if sg > 0 else n.p)
    ob = n.bake()
    ob['air'] = .8
    put(ob, x, y, z, 0, s)


def s_clock(x, y, z, s=1.0, rz=0.0, at=(10, 10)):
    """기둥에 달린 옛 역 시계. at은 가리키는 시와 분."""
    n = Net(5)
    k = '#26382f'
    lathe(n, [(.34, 0), (.36, .05), (.20, .12), (.10, .22), (.075, .60), (.11, .66), (.075, .74), (.075, 1.02)], k, 'iron', seg=30)
    lathe(n, [(.60, -.13), (.66, -.09), (.66, .09), (.60, .13)], k, 'iron', (0, 0, 1.56), 48, axis='y')

    def dial(u, v):
        q, a = np.hypot(u, v), np.arctan2(u, v) % (2*pi)
        c = np.broadcast_to(lin('#ece6d4'), (*u.shape, 3))
        h = np.abs((a/(2*pi)*12+.5) % 1-.5)
        m = np.abs((a/(2*pi)*60+.5) % 1-.5)
        c = pick((q > .76) & (q < .92) & (h < .055), '#26221c', c)
        c = pick((q > .86) & (q < .92) & (m < .14), '#26221c', c)
        for t, L, w in ((2*pi*(at[0]+at[1]/60)/12, .50, .045), (2*pi*at[1]/60, .74, .030)):
            p, o = u*math.sin(t)+v*math.cos(t), u*math.cos(t)-v*math.sin(t)
            c = pick((np.abs(o) < w*(1-.4*p)) & (p > -.10) & (p < L), '#17181a', c)
        return pick(q < .05, '#b98f3e', c)
    face(n, (0, -.135, 1.56), .60, dial, 'glaze', 'y', .0, 96, 41)
    face(n, (0, .135, 1.56), .60, '#ece6d4', 'glaze', 'y')
    n.tube(np.stack([.62*np.cos(LIN(0, 2*pi, 49)), np.full(49, -.135), 1.56+.62*np.sin(LIN(0, 2*pi, 49))], 1), .030, '#b98f3e', 'gold', 7, cap=False)
    lathe(n, [(.10, 2.20), (.13, 2.24), (.05, 2.32), (.04, 2.40), (.003, 2.50)], '#b98f3e', 'gold', seg=16)
    for q in (-1, 1):
        n.tube(smooth([(q*.08, 0, .92), (q*.34, 0, .96), (q*.42, 0, .80), (q*.30, 0, .74), (q*.26, 0, .84)], 5), .022, k, 'iron', 6)
    put(n.bake(), x, y, z, rz, s*.98)


def s_hourglass(x, y, z, s=1.0, rz=0.0):
    """모래시계."""
    n = Net(5)
    for h in (.06, 1.90):
        n.rods([(0, 0, h-.06)], [(0, 0, h+.06)], .58, '#7a4f30', 'wood', 36)
        n.rods([(0, 0, h-.02)], [(0, 0, h+.02)], .61, '#6b4630', 'wood', 36)
    a = LIN(0, 2*pi, 5)[:-1]+.6
    for t in a:
        lathe(n, [(.045, .12), (.065, .30), (.035, .60), (.055, .98), (.035, 1.36), (.065, 1.66), (.045, 1.84)], '#8a5f3a', 'wood', (.50*math.cos(t), .50*math.sin(t), 0), 12)

    def sand(A, T, G):
        z_ = G[..., 2]
        f = fuzz(A*20, z_*30, 1.5, 3, 1)
        g_ = blend('#8fa8ae', '#c4d4d4', np.clip(.5+.5*np.cos(A+2.2), 0, 1)**3)
        s_ = blend('#c9a05a', '#e0bf80', f)
        return pick((z_ < .52-.16*np.abs(np.sin(A))*0) | ((z_ > 1.06) & (z_ < 1.42)), s_, g_)
    lathe(n, [(.30, .12), (.40, .30), (.38, .56), (.18, .84), (.045, .98), (.18, 1.12), (.38, 1.40), (.40, 1.66), (.30, 1.84)], sand, 'glass', seg=48, sub=8)
    n.rods([(0, 0, .5)], [(0, 0, .98)], .012, '#e0bf80', 'straw', 5)
    put(n.bake(), x, y, z, rz, s)


def s_coin(x, y, z, s=1.0, rz=0.0):
    """옛 엽전 꾸러미."""
    n = Net(5)
    r = n.r

    def cash(c, R_, tl, rzz):
        a = LIN(0, 2*pi, 49)
        k = LIN(0, 1, 8)
        sq = .22/np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a)))
        Q = sq[None]*(1-k[:, None])+k[:, None]
        u, v = Q*np.cos(a), Q*np.sin(a)
        rim = (Q > .87) | (np.maximum(np.abs(u), np.abs(v)) < .30)
        m = np.zeros(u.shape, bool)
        for (p, q) in ((0, .58), (0, -.58), (.58, 0), (-.58, 0)):
            m |= (np.maximum(np.abs(u-p), np.abs(v-q)) < .15) & (((u-p)*22 % 2 < 1) | ((v-q)*20 % 2 < .8))
        h = .055+.018*rim+.012*m
        Mx = np.array(Matrix.Rotation(rzz, 3, 'Z') @ Matrix.Rotation(tl, 3, 'X'))
        col = np.where((rim | m)[..., None], lin('#b8904a'), lin('#7a5a2c'))
        for sg in (1, -1):
            G = np.stack([u*R_, v*R_, sg*h*R_], -1) @ Mx.T+np.array(c)
            n.grid(G, col, 'bronze', loop=True, part=n.p+1 if sg > 0 else n.p, flip=sg < 0)
        E_ = np.stack([np.stack([np.cos(a)*R_, np.sin(a)*R_, np.full(49, w*h[-1, 0]*R_)], 1) for w in (-1, 1)]) @ Mx.T+np.array(c)
        n.grid(E_, '#a07c3c', 'bronze', part=n.p, flip=True)
    cash((0, -.02, .98), .78, .95, 0)
    for i in range(6):
        cash((.62+r.uniform(-.03, .03), -.30+r.uniform(-.03, .03), .035+.062*i), .34, r.uniform(-.05, .05), i)
    cash((-.60, -.46, .06), .32, .12, .4)
    cash((-.78, -.02, .10), .30, .5, 1.0)
    n.box((0, .34, .20), (.34, .10, .20), '#6b4630', 'wood', .02, tilt=.0)
    put(n.bake(), x, y, z, rz, s)


def s_cloth(x, y, z, s=1.0, rz=0.0, cols=('#e8604c', '#ffb53d', '#4f94d0', '#3f8f7a', '#b07fcf')):
    """바람에 나부끼는 물들인 천."""
    n = Net(5)
    m = len(cols)
    n.rods([(-1.35, 0, 0), (1.35, 0, 0)], [(-1.35, 0, 1.95), (1.35, 0, 1.95)], .050, '#7a5236', 'wood', 9)
    n.rods([(-1.5, 0, 1.90)], [(1.5, 0, 1.90)], .040, '#8a5f3a', 'wood', 9)
    w = 2.6/m
    for i, c in enumerate(cols):
        x0 = -1.30+w*i
        U, V = np.meshgrid(LIN(0, 1, 23), LIN(0, 1, 23), indexing='ij')
        wv = np.sin(U*9+i*1.7)*.055*(.3+V)+np.sin(V*4+i)*.10*V
        G = np.stack([x0+.03+(w-.06)*U*(1-.06*V), -.05-wv, 1.92-1.55*V-.05*np.sin(U*pi)*V], -1)
        sh = 1+.45*np.cos(U*9+i*1.7)*(.4+.6*V)*.8
        k = lin(cloth_(c))*sh[..., None]*(1-.18*V[..., None])
        n.grid(G, np.clip(k, 0, 1), 'cloth')
        n.grid(G+[0, .014, 0], np.clip(k*.8, 0, 1), 'cloth', part=n.p, flip=True)
    put(n.bake(), x, y, z, rz, s)


def s_pinwheel(x, y, z, s=1.0, rz=0.0):
    """종이 바람개비."""
    n = Net(5)
    n.rods([(0, .06, 0)], [(0, .06, 1.60)], .030, '#a87f4e', 'wood', 8)
    q0 = np.array((0, 0, 1.55))
    X = np.array((1., 0, 0))
    for i, c in enumerate(('#b8382c', '#d8a22a', '#2f6f9a', '#4a8a4a')):
        a = i*pi/2+.35
        d, e = math.cos(a)*X+math.sin(a)*UPV, -math.sin(a)*X+math.cos(a)*UPV
        t, k = LIN(0, 1, 13), LIN(0, 1, 9)
        T, K_ = np.meshgrid(t, k, indexing='ij')
        A = d*.62*T[..., None]
        B_ = (d*.62+e*.62)*T[..., None]*.86
        G = q0+A*(1-K_[..., None])+B_*K_[..., None]+TOV*(.20*np.sin(K_*pi*.9)*T)[..., None]
        n.grid(G, np.clip(lin(cloth_(c))*(1.1-.45*K_)[..., None], 0, 1), 'cloth')
        n.grid(G-TOV*.012, np.clip(lin('#e8e2d4')*(1.0-.3*K_)[..., None], 0, 1), 'cloth', part=n.p, flip=True)
    n.ball(q0+TOV*.16, .055, '#c9a24a', 'gold', 10)
    put(n.bake(), x, y, z, rz, s*1.1)


def s_umbrella(x, y, z, s=1.0, rz=0.0, c=('#e0483a', '#ffc93d', '#3f8fd0', '#fffaf0')):
    n = Net(5)
    q = [cloth_(v) for v in c]
    n.rods([(0, 0, .16)], [(0, 0, 1.86)], .028, '#8d9193', 'iron', 8)
    n.tube(smooth([(0, 0, .30), (0, 0, .12), (.10, 0, .03), (.20, 0, .10), (.20, 0, .18)], 5), .042, '#6b4630', 'wood', 9)
    goods.canopy(n, (0, 0, 1.28), .98, .52, q, 8, sag=.20, drop=.02)
    n.ball((0, 0, 1.84), (.04, .04, .07), '#8d9193', 'iron', 8)
    put(n.bake(), x, y, z, rz, s*1.05)


def s_egg(x, y, z, s=1.0, rz=0.0):
    """둥지 속 얼룩덜룩한 알."""
    n = Net(5)
    g = n.r
    p = n.p+1
    for i in range(210):
        a = g.uniform(0, 6.28)
        r = g.uniform(.66, 1.0)
        h = .06+.26*math.sin((r-.60)/.42*pi)+g.uniform(-.04, .04)
        b = a+pi/2+g.uniform(-.5, .5)
        q = np.array((r*math.cos(a), r*.86*math.sin(a), h))
        d = np.array((math.cos(b), math.sin(b), g.uniform(-.25, .25)))*.20
        n.tube([q-d, q+np.array((math.cos(a), math.sin(a), 0))*.04, q+d], .018, ('#8a6a3c', '#a8854e', '#6a4c2a', '#b8965a')[i % 4], 'straw', 4, part=p)
    n.p = p
    n.rods([(0, 0, .02)], [(0, 0, .12)], .72, '#6a4c2a', 'straw', 30)

    def speck(sd):
        def f(A, T, G):
            k = fuzz(np.cos(A)*4+sd, T*9+np.sin(A)*4, 1.6, sd, 3)
            return pick(k > .60, '#7a5a3c', blend('#d8c8a4', '#e6dcc4', fuzz(A*2, T*3, 1.5, sd+4, 2)))
        return f
    for i, (u, v, k, t) in enumerate(((-.28, .06, 1.0, .10), (.30, .12, .95, -.14), (.03, -.30, .92, .04))):
        lathe(n, [(.003, .0), (.16, .03), (.29, .22), (.32, .42), (.24, .68), (.11, .84), (.003, .88)], speck(i*5+3), 'skin', (u, v, .12), 34, sub=5)
    put(n.bake(), x, y, z, rz, s*1.02)


def s_butterfly(x, y, z, s=1.0, rz=0.0, c='#f08a3c'):
    goods.butterflies([(x, y, z+1.05*s)], .92*s, (c,))
    n = Net(2)
    n.tube([(0, .02, 0), (.05, .02, .30), (0, .02, .62)], .035, '#5f7f3a', 'leaf', 6)
    leaf_(n, (.02, .02, .22), (.9, -.2, .3), (0, 0, 1), .40, .11, '#4f7a34')
    put(n.bake(), x, y, z, rz, s)


def s_crane(x, y, z, s=1.0, rz=0.0):
    from parts import crane_bird
    crane_bird(x, y, z, 1.55*s, rz)


# ------------------------------------------------------------------ 옛 물건과 돌
def tipped(t, c=(0, 0, 0)):
    """앞을 보던 것을 뒤로 젖혀 보는 이를 마주 보게 한다."""
    c = np.array(c, np.float32)
    M = np.array(Matrix.Rotation(-t, 3, 'X'), np.float32)
    return lambda v: (v-c) @ M.T+c


def s_mask(x, y, z, s=1.0, rz=0.0, c='#d9904a'):
    """웃는 나무 탈."""
    g = C(.05, .004, 3).of('wood')
    k = tuple(tame(c, .8, .62))
    f = lambda u, v, w=0: (u, -w, 1.12+v)
    g.add(E(f(0, .06), (.60, .34, .68)), k)
    g.add(E(f(0, -.44, .06), (.36, .26, .24)), k, .08)
    for q in (-1, 1):
        g.add(E(f(q*.31, -.12, .24), (.20, .15, .15)), mul(k, 1.05), .07)        # 광대뼈
        g.add(bend([f(q*.09, .27, .32), f(q*.28, .36, .30), f(q*.48, .24, .16)], [.050, .078, .040], 5), k, .05)
    g.add(bend([f(0, .30, .30), f(0, .08, .40), f(0, -.07, .47)], [.055, .078, .120], 5), k, .05)
    for q in (-1, 1):
        g.add(E(f(q*.095, -.09, .41), (.072, .06, .058)), k, .02)
        g.dab(bend([f(q*.10, .37, .36), f(q*.28, .455, .32), f(q*.50, .31, .16)], [.022, .042, .016], 5), '#1c1412', .004)
        g.dab(bend([f(q*.12, .10, .36), f(q*.27, .175, .34), f(q*.44, .08, .22)], [.022, .038, .014], 5), '#140e0c', .004)
        g.dab(bend([f(q*.17, -.04, .44), f(q*.40, -.13, .40), f(q*.44, -.32, .28)], .016, 5), mul(k, .45), .004)
        g.dab(E(f(q*.34, -.10, .36), (.10, .10, .09)), '#a8442e', .05)
    g.dab(bend([f(-.30, -.20, .30), f(0, -.33, .36), f(.30, -.20, .30)], [.030, .075, .030], 6), '#140e0c', .005)
    g.dab(bend([f(-.22, -.215, .32), f(0, -.275, .38), f(.22, -.215, .32)], [.012, .026, .012], 6), '#e8dcc0', .003)
    g.of('hair').add(bend([f(-.52, .44, .04), f(-.24, .70, .10), f(.24, .70, .10), f(.52, .44, .04)], [.07, .12, .12, .07], 6), '#1f1815', .02)
    a = g.bake(.017, warp=tipped(.62, (0, 0, .5)))
    n = Net(3)
    n.box((0, .12, .05), (.48, .34, .05), '#3a2a22', 'wood', .015)
    n.rods([(0, .30, .08)], [(0, .42, .92)], .040, '#b98f3e', 'gold', 8)
    for o in (a, n.bake()):
        put(o, x, y, z, rz, s)


def gokok(n, p, k=.05, c='#3f7a5a'):
    n.ball(np.array(p), (k*.85, k*.7, k*.95), c, 'glaze', 9)
    n.tube([np.array(p)-(k*.2, 0, k*.4), np.array(p)-(k*.9, 0, k*1.2), np.array(p)-(k*.6, 0, k*1.9)], [k*.6, k*.45, k*.12], c, 'glaze', 7, part=n.p)


def s_crown(x, y, z, s=1.0, rz=0.0):
    """곱은옥과 달개가 달린 신라 금관."""
    n = Net(5)
    au = '#c9a03c'
    lathe(n, [(.62, 0), (.66, .06), (.60, .20), (.50, .22), (.02, .24)], '#6a1c20', 'cloth', seg=40)
    a = LIN(0, 2*pi, 57)
    R_ = .50
    n.grid(np.stack([np.stack([R_*np.cos(a), R_*np.sin(a), np.full(57, h)], 1) for h in (.24, .40)]), au, 'gold', loop=True, flip=True)
    n.grid(np.stack([np.stack([(R_-.012)*np.cos(a), (R_-.012)*np.sin(a), np.full(57, h)], 1) for h in (.24, .40)]), mul(au, .8), 'gold', loop=True)
    for h in (.255, .385):
        n.tube(np.stack([(R_+.004)*np.cos(a), (R_+.004)*np.sin(a), np.full(57, h)], 1), .010, au, 'gold', 5, cap=False)
    g = n.r

    def spang(p, k=.030):
        n.rods([np.array(p)+TOV*.012], [np.array(p)+TOV*.018], k, '#e0bc58', 'gold', 10)
    for t in (-pi/2, -pi/2-1.05, -pi/2+1.05):                    # 出 자 세움 장식 셋
        c, d = np.array((R_*math.cos(t), R_*math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0))
        out = np.array((math.cos(t), math.sin(t), 0))
        rz_ = t+pi/2
        n.box(c+(0, 0, .98), (.030, .010, .60), au, 'gold', .004, rz=rz_)
        for i, h in enumerate((.66, .96, 1.26)):
            n.box(c+(0, 0, h), (.21, .009, .026), au, 'gold', .004, rz=rz_)
            for q in (-1, 1):
                n.box(c+d*q*.195+(0, 0, h+.10), (.024, .009, .105), au, 'gold', .004, rz=rz_)
                n.ball(c+d*q*.195+(0, 0, h+.225), (.036, .012, .042), au, 'gold', 9)
                spang(c+d*q*.10+(0, 0, h)+out*.01)
                gokok(n, c+d*q*.195+(0, 0, h+.02)+out*.03, .040)
            gokok(n, c+(0, 0, h-.05)+out*.035, .046)
        n.ball(c+(0, 0, 1.63), (.048, .014, .058), au, 'gold', 10)
    for t in (-pi/2-1.95, -pi/2+1.95):                           # 사슴뿔 장식 둘
        c, d = np.array((R_*math.cos(t), R_*math.sin(t), .38)), np.array((-math.sin(t), math.cos(t), 0))
        n.tube(smooth([c, c+(0, 0, .5), c+(0, 0, 1.24)], 4), .024, au, 'gold', 6)
        for h, q in ((.40, 1), (.62, -1), (.84, 1), (1.04, -1)):
            n.tube(smooth([c+(0, 0, h), c+d*q*.14+(0, 0, h+.12), c+d*q*.17+(0, 0, h+.32)], 4), .018, au, 'gold', 5)
            spang(c+d*q*.17+(0, 0, h+.28), .026)
    for i in range(11):
        t = -pi/2-1.6+3.2*i/10
        spang((R_*1.01*math.cos(t), R_*1.01*math.sin(t), .32), .034)
        gokok(n, (R_*1.05*math.cos(t), R_*1.05*math.sin(t), .24), .026) if i % 2 else None
    for q in (-1, 1):                                            # 드리개
        u = np.array((q*.42, -.40, .24))
        for j in range(5):
            n.ball(u-(0, .03*j, .055*j*0), .02, au, 'gold', 6)
        n.tube([u, u+(q*.04, -.12, -.04), u+(q*.05, -.20, -.16)], .014, au, 'gold', 5)
        gokok(n, u+(q*.05, -.22, -.18), .046)
    put(n.bake(), x, y, z, rz, s*1.12)


def s_sword(x, y, z, s=1.0, rz=0.0):
    """손잡이 끝에 용고리를 단 큰 칼."""
    n = Net(5)
    n.box((0, 0, .06), (.52, .30, .06), '#3a2a22', 'wood', .015)
    n.box((0, 0, .15), (.13, .11, .05), '#3a2a22', 'wood', .015)
    v = [(0, .16), (0, 1.72)]
    P = np.array([(-.075, 0), (.045, 0), (.045, 1.42), (-.02, 1.62), (-.075, 1.42)])
    for sg in (-1, 1):
        c = np.array((0, 0, .70))
        V = np.array([(a, sg*.0, .20+h) for a, h in P]+[(-.012, sg*.028, .20), (-.012, sg*.028, .20+1.42)])
        F = [(0, 5, 6), (0, 6, 4), (5, 1, 2), (5, 2, 6), (4, 6, 3), (6, 2, 3)]
        for f in F:
            q = V[list(f)]
            m = np.cross(q[1]-q[0], q[2]-q[0])
            m = m/max(np.linalg.norm(m), 1e-6)
            m = m if m[1]*sg > 0 else -m
            n.raw(q, np.broadcast_to(m, (3, 3)), [[0, 1, 2]], lin('#b4babd'), 'iron', part=n.p+1 if f == F[0] and sg < 0 else n.p)
    o0 = n.bake()
    n = Net(6)
    n.box((0, 0, -.10), (.15, .055, .035), '#b98f3e', 'gold', .012)
    n.rods([(0, 0, -.13)], [(0, 0, -.52)], .052, '#5a2a22', 'cloth', 12)
    for i in range(8):
        n.rods([(-.056, -.02, -.16-.045*i)], [(.056, -.02, -.185-.045*i)], .012, '#b98f3e', 'gold', 5)
    a = LIN(0, 2*pi, 25)
    n.tube(np.stack([.10*np.cos(a), 0*a, -.64+.10*np.sin(a)], 1), .028, '#b98f3e', 'gold', 8, cap=False)
    o1 = n.bake()
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    flip_ = Matrix.Translation((0, 0, 2.02)) @ Matrix.Rotation(pi, 4, 'Y')
    o0.matrix_world = M
    o1.matrix_world = M @ Matrix.Translation((0, 0, 1.52)) @ Matrix.Rotation(pi, 4, 'Y')
    _ = flip_


def s_bow(x, y, z, s=1.0, rz=0.0):
    """과녁과 화살, 각궁."""
    n = Net(5)
    q0 = np.array((0, .10, 1.10))

    def target(u, v):
        q = np.hypot(u, v)
        c = np.broadcast_to(lin('#e4dcc8'), (*u.shape, 3))
        for r, k in ((.94, '#26282b'), (.74, '#2f5f86'), (.54, '#a8322a'), (.34, '#d8a62a'), (.12, '#e8c84a')):
            c = pick(q < r, k, c)
        return c*(.90+.16*fuzz(u*14, v*14, 1.6, 4, 2))[..., None]
    lathe(n, [(.72, -.14), (.80, -.10), (.82, 0), (.80, .10), (.72, .14)], lambda A, T, G: np.clip(lin('#b08a48')*(.78+.36*((G[..., 2]*26) % 1 < .5))[..., None], 0, 1), 'straw', tuple(q0), 48, axis='y')
    face(n, tuple(q0+(0, -.145, 0)), .74, target, 'straw', 'y')
    n.rods([(-.50, .10, 0), (.50, .10, 0), (0, .72, 0)], [(-.30, .20, 1.62), (.30, .20, 1.62), (0, .24, 1.62)], .034, '#7a5236', 'wood', 7)
    for u, v, a, b in ((.06, .05, .10, .16), (-.18, .16, -.14, .10), (.22, -.14, .16, .02)):
        p = q0+(u, -.15, v)
        e = p+np.array((a, -.62, b))
        n.rods([p], [e], .011, '#c8a878', 'wood', 5)
        d = (e-p)/np.linalg.norm(e-p)
        for i in range(3):
            t = 2*pi*i/3+.4
            o = np.array((math.cos(t), 0, math.sin(t)))*.055
            n.grid(np.stack([np.stack([e-d*.20, e-d*.02]), np.stack([e-d*.16+o, e+o])]), '#b8382c' if i else '#e8e2d4', 'cloth', part=n.p+1 if i == 0 else n.p)
            n.grid(np.stack([np.stack([e-d*.20, e-d*.02]), np.stack([e-d*.16+o, e+o])]), '#b8382c' if i else '#e8e2d4', 'cloth', part=n.p, flip=True)
    t = LIN(-1, 1, 21)
    X_ = .74+.26*np.cos(t*pi*.5)-.16*np.abs(t)**5*0+.10*(np.abs(t) > .86)*(np.abs(t)-.86)/.14
    n.tube(np.stack([X_, np.full(21, -.30), .74+.70*t], 1), np.interp(np.abs(t), [0, .1, .5, 1], [.045, .034, .030, .014]), '#4a2e1e', 'wood', 7)
    n.rods([(X_[0], -.30, .04)], [(X_[0], -.30, 1.44)], .006, '#e8e2d4', 'cloth', 4)
    put(n.bake(), x, y, z, rz, s)


def bronze_bell(n, c, r=.44, h=1.0, col='#5f6a4e'):
    """유곽과 비천상을 돋을새김한 범종."""
    c = np.array(c, float)

    def skin(A, T, G):
        z_ = (G[..., 2])/h
        k = blend(tuple(lin(col)*.72), tuple(np.clip(lin(col)*1.20, 0, 1)), fuzz(np.cos(A)*3, z_*5+np.sin(A)*3, 1.6, 4, 3))
        band = (np.abs(z_-.06) < .045) | (np.abs(z_-.93) < .035)
        k = np.where(band[..., None], k*(1.15+.28*np.sin(A*26)[..., None]*0+.22*(np.sin(A*30)*np.sin(z_*120) > 0)[..., None]), k)
        u = np.abs(((A+pi/2)/(2*pi)*4+.5) % 1-.5)
        box = (z_ > .66) & (z_ < .88) & (u < .30)
        edge = box & ((u > .27) | (np.abs(z_-.77) > .095))
        k = np.where(edge[..., None], k*1.35, k)
        nub = box & (np.hypot(((u+.0) % .16-.08)*3.0, ((z_-.66) % .073-.036)*3.2) < .075)
        k = np.where(nub[..., None], k*1.5, k)
        w = np.abs(((A+pi/2)/(2*pi)*4) % 1-.5)
        fly = (np.hypot(w*2.2, (z_-.40)*3.0) < .34) & (fuzz(w*14, z_*16, 1.6, 6, 2) > .46)
        return np.clip(np.where(fly[..., None], k*1.40, k), 0, 1)
    lathe(n, [(r*1.0, 0), (r*1.03, h*.02), (r*1.02, h*.10), (r*1.0, h*.36), (r*.92, h*.68), (r*.74, h*.92), (r*.60, h*.99), (.003, h*1.0)], skin, 'bronze', tuple(c), 80, sub=8)
    n.tube(smooth([c+(-.10, 0, h), c+(-.13, 0, h+.14), c+(0, 0, h+.22), c+(.13, 0, h+.14), c+(.10, 0, h)], 5), .038, col, 'bronze', 8)


def s_bell(x, y, z, s=1.0, rz=0.0, c='#5a9f86', roof='#5d6470'):
    """종각에 걸린 범종과 당목."""
    from craft import tiled_roof
    n = Net(5)
    n.box((0, 0, .09), (1.32, .92, .09), '#a9a297', 'granite', .02)
    n.box((0, 0, .20), (1.22, .82, .025), '#b9b2a6', 'granite', .015)
    P = [(p*1.02, q*.62, .22) for p in (-1, 1) for q in (-1, 1)]
    n.rods(P, [(a, b, 1.72) for a, b, _ in P], .070, '#8a3a26', 'wood', 14)
    n.boxes([(0, q*.62, 1.62) for q in (-1, 1)]+[(q*1.02, 0, 1.62) for q in (-1, 1)], [(1.12, .05, .08)]*2+[(.05, .72, .08)]*2, ['#3f6a56'], 'wood', .012)
    n.rods([(-1.02, 0, 1.60)], [(1.02, 0, 1.60)], .055, '#6b3a26', 'wood', 9)
    bronze_bell(n, (0, 0, .40), .46, .96)
    n.rods([(.62, -.02, .72)], [(1.36, -.02, .72)], .070, '#8a5f3a', 'wood', 12)
    n.rods([(.78, -.02, .72), (1.20, -.02, .72)], [(.92, 0, 1.56), (1.06, 0, 1.56)], .010, '#c8b88a', 'straw', 4)
    a = n.bake()

    def f():
        tiled_roof(0, 0, 1.76, 1.50, 1.02, .52, .72, .22, roof, dan=True)
    ns = {o.name for o in bpy.data.objects}
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    f()
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name not in ns:
            o.matrix_world = M @ o.matrix_world
    a.matrix_world = M


def flagpaint(u, v):
    """태극기. u는 가로 -1.5~1.5, v는 세로 -1~1."""
    c = np.broadcast_to(lin('#ece8de'), (*u.shape, 3))
    q = np.hypot(u, v)
    c = pick(q < .5, taegeuk_(u/.5, v/.5), c)
    th = math.atan2(2, 3)
    for su, sv, bars in ((-1, 1, (1, 1, 1)), (1, -1, (0, 0, 0)), (1, 1, (0, 1, 0)), (-1, -1, (1, 0, 1))):
        a = math.atan2(sv*2, su*3)
        cx, cy = .92*math.cos(a), .92*math.sin(a)
        p = (u-cx)*math.cos(a)+(v-cy)*math.sin(a)
        r = -(u-cx)*math.sin(a)+(v-cy)*math.cos(a)
        for i, whole in enumerate(bars):
            m = (np.abs(p-(-.13+.13*i)) < .045) & (np.abs(r) < .25)
            if not whole:
                m &= np.abs(r) > .022
            c = pick(m, '#1c1c1e', c)
    _ = th
    return c


def s_taegeuk(x, y, z, s=1.0, rz=0.0):
    """바람에 펄럭이는 태극기."""
    n = Net(5)
    n.rods([(-.86, 0, 0)], [(-.86, 0, 2.62)], .034, '#b9b2a6', 'iron', 10, r2=.024)
    lathe(n, [(.10, 0), (.12, .04), (.05, .10)], '#a9a297', 'granite', (-.86, 0, 0), 20)
    n.ball((-.86, 0, 2.66), (.055, .055, .070), '#c9a24a', 'gold', 10)
    U, V = np.meshgrid(LIN(-1.5, 1.5, 121), LIN(-1, 1, 81), indexing='ij')
    t = (U+1.5)/3
    w = .11*np.sin(t*7.4+V*.4)*t**.7
    G = np.stack([-.83+1.74*t, -.02+w, 1.98+.56*V-.10*t**1.5], -1)
    c = flagpaint(U, V)*(1+.26*np.cos(t*7.4+V*.4)*t**.5)[..., None]*.97
    n.grid(G, np.clip(c, 0, 1), 'cloth')
    n.grid(G+[0, .012, 0], np.clip(c*.85, 0, 1), 'cloth', part=n.p, flip=True)
    put(n.bake(), x, y, z, rz, s)


def pores(v, t, p):
    """현무암의 숭숭 뚫린 구멍."""
    f = fuzz(v[:, 0]*1.0+v[:, 1]*.7, v[:, 2]+v[:, 1]*.4, 17, 5, 1)
    g = fuzz(v[:, 0], v[:, 2]+v[:, 1], 3, 8, 3)
    return np.clip(t*np.where(f > .80, .42, 1)[:, None]*(.80+.38*g)[:, None], 0, 1)


def s_hareubang(x, y, z, s=1.0, rz=0.0, c='#7a7a80'):
    """돌하르방. 벙거지를 눌러쓰고 두 손을 배에 얹었다."""
    k = '#6a6764'
    g = C(.04, .008, 3).of('stone')
    g.add(bend([(0, 0, .02), (0, 0, .50), (0, 0, 1.08)], [.50, .50, .44], 5), k)
    g.add(E((0, -.03, 1.62), (.42, .40, .52)), k, .06)
    g.add(E((0, 0, 1.98), (.54, .52, .075)), k, .03)             # 벙거지 챙
    g.add(E((0, 0, 2.14), (.36, .35, .26)), k, .03)
    for q in (-1, 1):
        g.add(E((q*.185, -.365, 1.70), (.120, .080, .115)), k, .015)
        g.add(H((q*.185, -.385, 1.70), .105, .020, (pi/2, 0, 0)), k, .008)
        g.add(E((q*.43, .02, 1.56), (.060, .10, .20)), k, .02)
        g.add(E((q*.115, -.455, 1.44), (.062, .055, .055)), k, .02)
        g.add(bend([(q*.43, -.06, 1.12), (q*.50, -.26, .80 if q > 0 else .66), (q*.14, -.47, .86 if q > 0 else .58)], [.120, .105, .090], 6), k, .03)
        for i in range(4):
            u, h = q*(.10-.0*i), (.93 if q > 0 else .65)-.055*i
            g.add(bend([(q*.16, -.490, h), (-q*.06, -.500, h-.004)], [.030, .026], 3), k, .010)
    g.add(bend([(0, -.38, 1.74), (0, -.45, 1.58), (0, -.49, 1.45)], [.055, .080, .100], 5), k, .03)
    g.dab(bend([(-.15, -.425, 1.29), (0, -.462, 1.275), (.15, -.425, 1.29)], .020, 5), mul(k, .40), .006)
    g.fx = [pores]
    put(g.bake(.020), x, y, z, rz, s)


def s_dolmen(x, y, z, s=1.0, rz=0.0):
    """덮개돌을 얹은 고인돌."""
    q = rock_cols(('#c2b6a6', '#a99c8d', '#cfc4b4'))
    g = C(.03, 0, 4)
    g.add(facet((0, 0, 1.12), (1.36, .92, .30), 11, 16, .12), q[0])
    for i, (u, v, a, w, d) in enumerate(((-.66, 0, .1, .20, .58), (.64, .05, -.1, .18, .56), (.0, .48, 0, .52, .14))):
        g.add(facet((u, v, .42), (w, d, .52), 21+i, 12, .10), q[(i+1) % 3], .02)
    for i in range(7):
        a = i*.95
        g.add(facet((1.25*math.cos(a), .95*math.sin(a)-.1, .06), (.16, .13, .11), 40+i), q[i % 3])
    g.fx = [moss_(q, '#5f7d3a')]
    put(g.bake(.034, STONE_(), edge=.03, warp=crackle(.040, 2.2, 4)), x, y, z, rz, s)


def s_stele(x, y, z, s=1.0, rz=0.0):
    """거북 받침에 용머리를 얹은 비석."""
    k = '#b4ada0'
    g = C(.04, .006, 3).of('granite')
    g.add(E((0, .06, .34), (.68, .78, .34)), k)
    g.add(bend([(0, -.56, .30), (0, -.84, .44), (0, -1.02, .58)], [.20, .17, .19], 5), k, .05)
    g.add(E((0, -1.12, .56), (.17, .18, .13)), k, .03)
    for q in (-1, 1):
        g.dab(E((q*.10, -1.22, .63), (.030, .030, .032)), mul(k, .4), .004)
        for v in (-.42, .52):
            g.add(E((q*.62, v, .10), (.20, .24, .11)), k, .03)
    g.dab(bend([(-.10, -1.27, .50), (0, -1.30, .485), (.10, -1.27, .50)], .010, 4), mul(k, .4), .004)
    a = LIN(0, 2*pi, 7)

    def shell_(v, t, p):
        d = (v[:, 2] > .20) & (np.abs(v[:, 1]-.06) < .80) & (np.abs(v[:, 0]) < .70) & (v[:, 2] < .72)
        u, w = v[:, 0]*3.4, (v[:, 1]-.06)*3.4
        r = np.round(w/.87)
        q = u-.5*(r % 2)
        e = np.maximum(np.abs(q-np.round(q)), np.abs(w/.87-r))
        return np.where((d & (e > .42))[:, None], t*.62, t)
    g.fx = [shell_]
    _ = a
    b = g.bake(.024)
    n = Net(5)
    n.box((0, .08, 1.28), (.42, .13, .66), '#5a5c5e', 'stone', .02)
    for i in range(6):
        for j in range(11):
            if (i*7+j*3) % 11:
                n.box((-.30+.12*i, -.054, 1.76-.095*j), (.030, .004, .030), '#c8c2b4', 'plaster', .001, part=n.p+1 if i == j == 0 else n.p)
    c = n.bake()
    g = C(.04, .006, 5).of('granite')
    g.add(B((0, .08, 2.10), (.52, .20, .20), .10), k)
    for q in (-1, 1):
        g.add(bend([(q*.44, -.10, 2.02), (q*.30, -.16, 2.26), (q*.06, -.14, 2.18), (q*.12, -.16, 2.02)], [.06, .075, .055, .03], 6), k, .02)
    g.add(E((0, -.14, 2.32), (.075, .06, .075)), k, .02)
    for o in (b, c, g.bake(.024)):
        put(o, x, y, z, rz, s)


def s_stone(x, y, z, s=1.0, rz=0.0):
    """글자를 새긴 선돌."""
    q = rock_cols(('#c2b6a6', '#a99c8d', '#cfc4b4'))
    g = C(.03, 0, 4)
    g.add(facet((0, 0, 1.0), (.48, .34, 1.06), 7, 15, .12), q[0])
    for i in range(5):
        a = i*1.25
        g.add(facet((.58*math.cos(a), .48*math.sin(a), .08), (.20, .17, .13), 31+i), q[i % 3], .02)

    def carve(v, t, p):
        m = np.zeros(len(v), bool)
        for i in range(4):
            u, w = v[:, 0]*1.0, v[:, 2]-(1.55-.30*i)
            c = (np.maximum(np.abs(u), np.abs(w)) < .11) & (((np.abs(u) < .016) | (np.abs(np.abs(w)-.05) < .014)) if i % 2 else ((np.abs(w) < .014) | (np.abs(np.abs(u)-.07) < .014)))
            m |= c
        return np.where((m & (v[:, 1] < 0))[:, None], t*.32, t)
    g.fx = [carve, moss_(q, '#5f7d3a')]
    put(g.bake(.026, STONE_(), edge=.03, warp=crackle(.030, 2.0, 4)), x, y, z, rz, s)


def s_pole(x, y, z, s=1.0, rz=0.0):
    """돌기둥 사이에 선 철당간."""
    n = Net(5)
    n.box((0, 0, .07), (.60, .46, .07), '#a9a297', 'granite', .02)
    n.box((0, 0, .17), (.46, .34, .05), '#b9b2a6', 'granite', .02)
    for q in (-1, 1):
        n.box((q*.30, 0, .66), (.095, .16, .50), '#b0a99c', 'granite', .03)
        n.ball((q*.30, 0, 1.16), (.095, .16, .10), '#b0a99c', 'granite', 14)
        n.box((q*.30, -.163, .62), (.045, .006, .38), '#9c9588', 'granite', .004)
    for i in range(9):
        n.rods([(0, 0, .22+.24*i)], [(0, 0, .22+.24*i+.225)], .125, '#4a4744', 'iron', 18)
        n.rods([(0, 0, .22+.24*i+.215)], [(0, 0, .22+.24*(i+1))], .138, '#5a524a', 'iron', 18)
    n.ball((0, 0, 2.44), (.13, .13, .10), '#4a4744', 'iron', 14)
    put(n.bake(), x, y, z, rz, s)


def flame(n, c, h=.6, w=.2, seed=1, rich=1.0):
    """불꽃 혀. 안쪽이 밝고 끝이 붉다."""
    r = np.random.default_rng(seed)
    c = np.array(c, float)
    t = LIN(0, 1, 15)
    a = LIN(0, 2*pi, 15)
    lean = r.uniform(-.25, .25)
    for k, m in ((1.0, 0), (.60, 1)):
        R_ = w*k*np.sin(np.clip(t*.92+.10, 0, 1)*pi)**.8*(1-.35*t)
        cx = lean*h*t**2+.05*h*np.sin(t*6+seed)*t
        T, A = np.meshgrid(t, a, indexing='ij')
        G = np.stack([c[0]+cx[:, None]+R_[:, None]*np.cos(A), c[1]-.03*m*w+R_[:, None]*.8*np.sin(A)-(.35*w*m), c[2]+h*k*T], -1)
        col = blend('#ffd25a' if m else '#f09a2a', '#ff9a2a' if m else '#c8401c', T**1.3)
        n.grid(G, np.clip(col*rich, 0, 1), 'glow', loop=True, flip=True)


FLAME = lambda g=.55: glaze('firelight', .5, .1, 0, bump=0, glow=g)


def s_fire(x, y, z, s=1.0, rz=0.0):
    """장작 모닥불."""
    n = Net(5)
    for i in range(6):
        a = i*pi/3+.2
        n.rods([(.50*math.cos(a), .50*math.sin(a), .07)], [(-.06*math.cos(a), -.06*math.sin(a), .42)], .075, ('#5a4030', '#6b4c38')[i % 2], 'wood', 9)
        n.rods([(.505*math.cos(a), .505*math.sin(a), .067)], [(.512*math.cos(a), .512*math.sin(a), .063)], .062, '#c8a070', 'wood', 9)
    n.rods([(0, 0, .02)], [(0, 0, .05)], .40, '#2a201c', 'soil', 20)
    a_ = n.bake()
    g = C(.01, 0, 4)
    q = rock_cols(('#a89c8f', '#8f8478', '#bdb0a0'))
    for i in range(11):
        a = 2*pi*i/11
        g.add(facet((.72*math.cos(a), .66*math.sin(a), .10), (.17, .14, .13), 9+i), q[i % 3])
    b = g.bake(.022, STONE_(), edge=.02)
    n = Net(6)
    for i, (u, v, h, w) in enumerate(((0, 0, 1.15, .27), (-.20, -.05, .78, .18), (.20, .02, .84, .18), (.06, -.16, .58, .15), (-.10, .14, .70, .15))):
        flame(n, (u, v, .24), h, w, i+3)
    for o in (a_, b, n.bake(FLAME())):
        put(o, x, y, z, rz, s)


def s_spa(x, y, z, s=1.0, rz=0.0):
    """김 오르는 노천 온천."""
    g = C(.01, 0, 4)
    q = rock_cols(('#a89c8f', '#8f8478', '#bdb0a0', '#7f756b'))
    r = random.Random(3)
    for i in range(17):
        a = 2*pi*i/17
        k = r.uniform(.18, .30)
        g.add(facet((1.05*math.cos(a), .84*math.sin(a), k*.55), (k, k*.85, k*.85), 9+i), q[i % 4], .01)
    a_ = g.bake(.024, STONE_(), edge=.02)
    n = Net(5)

    def water(u, v):
        f = fuzz(u*3, v*3, 1.6, 3, 3)
        return blend('#3f8a94', '#8fc4c4', np.clip((np.hypot(u, v)-.45)/.55, 0, 1)*.8+.3*(f-.5))
    face(n, (0, 0, .22), .98, water, 'water', 'z', .0, sq=.80)
    for o in (a_, n.bake()):
        put(o, x, y, z, rz, s)
    goods.steam(x, y, z+.26*s, .92*s, 4)


def s_wheel(x, y, z, s=1.0, rz=0.0):
    """물 떨어지는 물레방아."""
    n = Net(5)
    a = LIN(0, 2*pi, 49)
    c = np.array((0, 0, 1.12))
    for y_ in (-.20, .20):
        for r, w in ((.98, .050), (.62, .038)):
            n.tube(np.stack([c[0]+r*np.cos(a), np.full(49, y_), c[2]+r*np.sin(a)], 1), w, '#6b4a30', 'wood', 7, cap=False)
        b = LIN(0, 2*pi, 9)[:-1]
        n.rods(np.stack([c[0]+0*b, np.full(8, y_), c[2]+0*b], 1), np.stack([c[0]+.98*np.cos(b), np.full(8, y_), c[2]+.98*np.sin(b)], 1), .036, '#7a5638', 'wood', 6)
    m = 16
    b = LIN(0, 2*pi, m+1)[:-1]
    for t in b:                                                  # 물받이 널
        p, d = np.array((math.cos(t), 0, math.sin(t))), np.array((-math.sin(t), 0, math.cos(t)))
        P = [c+p*.86+d*.06-(0, .20, 0), c+p*1.08-d*.05-(0, .20, 0), c+p*1.08-d*.05+(0, .20, 0), c+p*.86+d*.06+(0, .20, 0)]
        slab(n, P, .013, ('#8a6340', '#7a5638')[int(t*3) % 2], 'wood')
    n.rods([c-(0, .42, 0)], [c+(0, .42, 0)], .075, '#5a3d28', 'wood', 12)
    for y_ in (-.36, .36):
        n.rods([(-.44, y_, 0), (.44, y_, 0)], [(-.02, y_, 1.16), (.02, y_, 1.16)], .055, '#6b4a30', 'wood', 8)
    n.box((-1.02, 0, 2.18), (.62, .17, .03), '#7a5638', 'wood', .008)
    for y_ in (-.17, .17):
        n.box((-1.02, y_, 2.25), (.62, .022, .09), '#6b4a30', 'wood', .008)
    n.rods([(-1.50, -.12, 0), (-1.50, .12, 0)], [(-1.50, -.12, 2.16), (-1.50, .12, 2.16)], .040, '#6b4a30', 'wood', 7)
    t = LIN(0, 1, 15)
    U, T = np.meshgrid(LIN(-.13, .13, 9), t, indexing='xy')
    f = fuzz(U*22, T*3, 1.4, 4, 2)
    n.grid(np.stack([-.40+.30*T-.16*T**2, U, 2.24-1.15*T**1.8], -1), np.clip(blend('#8fc0cc', '#eef4f4', np.clip((f-.35)/.3, 0, 1)), 0, 1), 'water')
    n.grid(np.stack([np.stack([LIN(-1.62, -.40, 9), np.full(9, u), np.full(9, 2.24)], 1) for u in (-.14, .14)]), '#8fc0cc', 'water', flip=True)
    put(n.bake(), x, y, z, rz, s)


def s_silo(x, y, z, s=1.0, rz=0.0):
    n = Net(5)
    for u, k in ((-.42, 1.0), (.50, .80)):
        lathe(n, [(.50*k, 0), (.50*k, .02), (.50*k, 1.98*k), (.50*k, 2.0*k)], lambda A, T, G: np.clip(lin('#b9bfc2')*(.86+.20*(np.sin(G[..., 2]*46) > 0)-.14*(np.abs((A/(2*pi)*10) % 1-.5) > .47))[..., None], 0, 1), 'iron', (u, 0, 0), 48)
        lathe(n, [(.54*k, 1.98*k), (.50*k, 2.06*k), (.16*k, 2.34*k), (.10*k, 2.36*k), (.10*k, 2.46*k), (.003, 2.50*k)], '#8d9599', 'iron', (u, 0, 0), 40)
        n.rods([(u+.12*k-.05, -.52*k, 0), (u+.12*k+.05, -.52*k, 0)], [(u+.12*k-.05, -.52*k, 2.0*k), (u+.12*k+.05, -.52*k, 2.0*k)], .012, '#5a6064', 'iron', 5)
        n.rods([(u+.12*k-.05, -.52*k, .1+.12*i) for i in range(int(16*k))], [(u+.12*k+.05, -.52*k, .1+.12*i) for i in range(int(16*k))], .009, '#5a6064', 'iron', 4)
    n.rods([(-.42, 0, 2.44)], [(.50, 0, 1.96)], .055, '#8d9599', 'iron', 10)
    put(n.bake(), x, y, z, rz, s)


def s_candle(x, y, z, s=1.0, rz=0.0):
    """촛농이 흐르는 초와 놋촛대."""
    n = Net(5)
    au = '#b98f3e'
    lathe(n, [(.40, 0), (.42, .03), (.36, .07), (.12, .11), (.08, .20), (.13, .28), (.09, .36), (.24, .44), (.27, .47), (.10, .47)], au, 'gold', seg=36)
    lathe(n, [(.150, .46), (.152, .50), (.146, 1.36), (.150, 1.42), (.115, 1.44), (.02, 1.40)], lambda A, T, G: blend('#e6dcc4', '#f4ecd8', np.clip((G[..., 2]-.5)/.9, 0, 1)), 'skin', seg=30, bump=lambda a, t: 1+.05*np.maximum(0, np.sin(a*5+1))*(t > .25))
    for i in range(6):
        a = i*1.1
        L = (.42, .20, .30, .14, .36, .24)[i]
        n.tube([(.15*math.cos(a), .15*math.sin(a), 1.42), (.165*math.cos(a), .165*math.sin(a), 1.42-L*.6), (.165*math.cos(a), .165*math.sin(a), 1.42-L)], [.026, .022, .034], '#f0e8d4', 'skin', 7)
    n.rods([(0, 0, 1.40)], [(.01, 0, 1.52)], .012, '#2a2220', 'cloth', 5)
    a = n.bake()
    n = Net(6)
    t = LIN(0, 1, 17)
    for k, c0, c1 in ((1.0, '#f0a030', '#ffcf5a'), (.55, '#fff0b8', '#ffe48a')):
        R_ = .085*k*np.sin(np.clip(t**.72, 0, 1)*pi)**.9+.002
        n.tube(np.stack([.012*np.sin(t*3), -.03*(1-k)-0*t, 1.48+.02*(1-k)+.36*k*t], 1), R_, np.clip(blend(c0, c1, t), 0, 1), 'glow', 12)
    for o in (a, n.bake(FLAME(.75))):
        put(o, x, y, z, rz, s)


def s_note(x, y, z, s=1.0, rz=0.0):
    """까만 광택의 음표 조각."""
    n = Net(5)
    k = '#22242a'
    q0 = np.array((0, 0, .34))
    X = np.array((1., 0, 0))
    p = lambda u, v, w=0: q0+X*u+UPV*v+TOV*w
    for u in (-.46, .46):
        a = p(u, .20+(.12 if u > 0 else 0))
        g = n.ball(a, (.30, .20, .21), k, 'glaze', 18)
        n.rods([a+X*.25], [a+X*.25+UPV*1.36], .046, k, 'glaze', 10)
    a, b = p(-.46+.25, 1.52), p(.46+.25, 1.64)
    for d in (0, -.26):
        n.rods([a+UPV*d], [b+UPV*d], .088, k, 'glaze', 8)
    n.box((.05, .06, .045), (.72, .30, .045), '#6b4630', 'wood', .015)
    n.rods([(-.42, .06, .08), (.50, .06, .08)], [p(-.46, .12), p(.46, .22)], .026, '#b98f3e', 'gold', 7)
    ob = n.bake()
    ob['air'] = 1.0
    put(ob, x, y, z, rz, s*.98)


def s_gem(x, y, z, s=1.0, rz=0.0, cols=('#8a6ab0', '#6f9ac0', '#c08aa8')):
    """돌에서 돋은 수정."""
    g = C(.02, 0, 4)
    q = rock_cols(('#8f8478', '#a89c8f', '#766c63'))
    g.add(facet((0, 0, .16), (.92, .62, .26), 5, 15), q[0])
    g.add(facet((.5, -.2, .10), (.36, .30, .18), 8), q[1], .02)
    a_ = g.bake(.026, STONE_(), edge=.02)
    n = Net(5)
    r = n.r
    for i, (u, v, h, w, tx, ty) in enumerate(((0, .04, 1.65, .24, .02, 0), (-.38, 0, 1.15, .18, -.26, 0), (.40, .02, 1.20, .19, .24, .02), (.16, -.26, .82, .14, .10, -.22), (-.20, -.28, .70, .13, -.12, -.26), (-.66, -.06, .62, .12, -.45, -.05), (.68, -.10, .66, .12, .46, -.08), (.0, .30, 1.10, .15, .0, .2))):
        d = nrm(np.array((tx, ty, 1.0)))
        c = lin(cols[i % len(cols)])
        p = np.array((u, v, .12))
        n.rods([p], [p+d*h*.78], w, tuple(np.clip(c*r.uniform(.85, 1.1), 0, 1)), 'glass', 6, r2=w*.94)
        n.rods([p+d*h*.78], [p+d*h], w*.94, tuple(np.clip(c*1.25, 0, 1)), 'glass', 6, r2=.01, part=n.p)
    for o in (a_, n.bake()):
        put(o, x, y, z, rz, s)


# ------------------------------------------------------------------ 꽃
def petal(n, c, d, up, L, w, col, tip=None, cup=.25, notch=.0, base=.25, part=None, kind='cloth'):
    """꽃잎 한 장. d로 뻗고 up 쪽으로 오목하다."""
    c, d = np.array(c, float), nrm(np.array(d, float))
    up = nrm(np.array(up, float)-d*(np.array(up, float) @ d))
    b = np.cross(d, up)
    U, V = np.meshgrid(LIN(0, 1, 11), LIN(-1, 1, 9), indexing='ij')
    W_ = w*(base+(1-base)*np.sin(np.clip(U*.80+.02, 0, 1)*pi)**.8)*np.where(U > .82, np.sqrt(np.clip(1-((U-.82)/.20)**2, 0, 1)), 1)
    e = L*(U-notch*np.exp(-(V/.30)**2)*U**6)
    G = c+d*e[..., None]+b*(V*W_)[..., None]+up*((cup*L*U**2)+.32*W_*V**2)[..., None]
    t = lin(col) if tip is None else blend(col, tip, U**1.4)
    vein = 1-.10*(np.abs((V*4) % 1-.5) < .10)
    k = np.clip((np.broadcast_to(t, (*U.shape, 3)))*vein[..., None], 0, 1)
    n.grid(G, k, kind, part)
    n.grid(G-up*.006, np.clip(k*.86, 0, 1), kind, n.p, flip=True)


def bloom_(kind):
    """앞을 보고 핀 꽃 몇 송이와 잎."""
    def one(n, c, r, k, face_=TOV):
        c = np.array(c, float)
        fz = nrm(np.array(face_, float))
        X = nrm(np.cross((0, 0, 1.), fz))
        Y = np.cross(fz, X)
        g = n.r
        rad = lambda a: math.cos(a)*X+math.sin(a)*Y
        if kind == 'rose':
            for j, (m, q, L, cup) in enumerate(((6, 1.0, 1.0, .32), (6, .80, .92, .62), (5, .58, .82, 1.0), (4, .36, .70, 1.6), (3, .18, .58, 2.6))):
                for i in range(m):
                    a = 2*pi*i/m+j*.62
                    petal(n, c+fz*r*.05*j, rad(a)*q+fz*(.10+.32*j), fz-rad(a)*(.2*j), r*L*.92, r*.56, mul(k, .78+.10*j), mul(k, 1.12), cup*.35, base=.55)
        elif kind == 'camellia':
            for j, (m, L) in enumerate(((5, 1.0), (4, .82))):
                for i in range(m):
                    a = 2*pi*i/m+j*.6
                    petal(n, c+fz*r*.06*j, rad(a)+fz*(.10+.25*j), fz, r*L, r*.52, mul(k, .86), mul(k, 1.06), .30, .14, .5)
            p = n.p+1
            for i in range(26):
                a, q = g.uniform(0, 6.28), g.uniform(.03, .17)
                b = c+fz*r*.12+rad(a)*r*q
                n.rods([b], [b+fz*r*.34+rad(a)*r*q*.6], r*.022, '#e8dcae', 'cloth', 4, part=p)
                n.ball(b+fz*r*.36+rad(a)*r*q*.6, r*.045, '#d8a22a', 'cloth', 5, part=p)
            n.p = p
        elif kind == 'azalea':
            for i in range(5):
                a = 2*pi*i/5+.3
                petal(n, c, rad(a)+fz*.42, fz, r, r*.40, mul(k, .80), mul(k, 1.12), .28, .0, .35)
            for i in range(7):
                a = g.uniform(-.9, .9)-pi/2
                b = c+fz*r*.1
                e = b+fz*r*.75+rad(a)*r*.42
                n.tube([b, b+fz*r*.5+rad(a)*r*.12, e], r*.018, mul(k, 1.1), 'cloth', 4)
                n.ball(e, r*.035, '#5a2a2a', 'cloth', 5)
        else:                                                    # 코스모스
            for i in range(8):
                a = 2*pi*i/8
                petal(n, c, rad(a)+fz*.10, fz, r, r*.34, mul(k, .84), mul(k, 1.10), .12, .10, .30)
            n.ball(c+fz*r*.08, r*.20, '#c88a1e', 'cloth', 12)
            p = n.p+1
            for i in range(30):
                a, q = i*2.4, .17*math.sqrt(i/30)
                n.ball(c+fz*r*.23*math.cos(q*5)+rad(a)*r*q, r*.034, ('#e0ac3a', '#8a5a1c')[i % 2], 'cloth', 5, part=p)
            n.p = p

    def fn(x, y, z, s=1.0, rz=0.0, **k_):
        n = Net(6)
        k = {'rose': '#a8202c', 'camellia': '#b0242c', 'azalea': '#d85a94', 'flower': '#d878a4'}[kind]
        green = '#2f5a2c' if kind == 'camellia' else '#4a7034'
        P = [((0, -.05, 1.42), .56), ((-.62, .10, 1.02), .40), ((.60, .02, .92), .42), ((.12, -.30, .62), .28)]
        for (c, r) in P:
            n.tube(smooth([(c[0]*.25, .10, 0), (c[0]*.6, .14, c[2]*.5), (c[0], c[1]+.10, c[2]-.06)], 5), .034, '#4a6a34' if kind != 'camellia' else '#6a5038', 'leaf' if kind != 'camellia' else 'wood', 7)
        g = n.r
        for i in range(15 if kind in ('camellia', 'rose') else 11):
            a = i*2.4
            h = .16+.085*i
            q = .14+.34*(1-h/1.6)
            leaf_(n, (q*math.cos(a)*.6, .10+q*math.sin(a)*.5, h), (math.cos(a), math.sin(a), .25), (0, 0, 1), .46 if kind != 'flower' else .34, .15 if kind != 'flower' else .035, green, .25)
        for j, (c, r) in enumerate(P):
            one(n, c, r, k if j != 1 or kind == 'camellia' else mul(k, 1.12), nrm(TOV+np.array((c[0]*.35, 0, 0))))
        put(n.bake(), x, y, z, rz, s*.98)
    return fn


# ------------------------------------------------------------------ 그 밖에 자주 쓰는 것
def s_shell(x, y, z, s=1.0, rz=0.0):
    """부챗살 무늬 가리비 껍데기."""
    n = Net(5)
    up = nrm(np.array((0, .62, .78)))
    out = nrm(np.array((0, -.78, .62)))
    a, k = LIN(-1.22, 1.22, 91), LIN(.02, 1, 25)
    K_, A = np.meshgrid(k, a, indexing='ij')
    rib = np.cos(A*17)
    q0 = np.array((0, -.10, .10))
    r = K_*(1+.020*rib)
    G = q0+(r*np.sin(A)*.92)[..., None]*np.array((1., 0, 0))+(r*np.cos(A)*1.06)[..., None]*up+((.30*np.sin(K_*pi*.62)+.030*rib*K_)*np.cos(A*.9))[..., None]*out
    band = fuzz(K_*7, A*.4, 1.3, 4, 2)
    c = blend('#d88a74', '#f0dcc8', np.clip((band-.38)/.3, 0, 1))*(1-.20*(rib < -.2))[..., None]
    n.grid(G, np.clip(c, 0, 1), 'glaze')
    n.grid(G-out*.03, '#e8d4c4', 'glaze', flip=True)
    for q in (-1, 1):
        n.box(q0+np.array((q*.17, 0, 0))+up*.10+out*.03, (.16, .05, .085), '#d89a84', 'glaze', .02, tilt=-.67)
    put(n.bake(), x, y, z, rz, s*1.12)


def s_tent(x, y, z, s=1.0, rz=0.0, c='#c8702a'):
    """불 켜진 캠핑 텐트."""
    n = Net(5)
    c = lin(tame(c, .92, .84))
    ap = lambda y_: np.array((0, y_, 1.30-.10*(y_ > 0)))
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(0, 1, 13), LIN(-1, 1, 13), indexing='ij')
        G = np.stack([q*1.08*U+0*V, .92*V, (1.30-.10*(V > 0)*V)*(1-U)**1.0-.10*np.sin(U*pi)*(1-V**2*.5)-.05*np.cos(V*pi/2)*(1-U)], -1)
        k = c*(1-.25*(np.abs(U-.72) < .025))[..., None]
        n.grid(G, np.clip(np.where((U > .74)[..., None], lin('#3f5a4a'), k), 0, 1), 'cloth', flip=q > 0)
    for y_, f in ((.92, True), (-.90, False)):
        T = np.array([(-1.06, y_, 0), (1.06, y_, 0), (0, y_, 1.28 if y_ < 0 else 1.18)])
        n.raw(T, np.broadcast_to((0, 1 if f else -1, 0), (3, 3)), [[0, 1, 2]], lin('#ffcf7a') if not f else c*.8, 'glow' if not f else 'cloth')
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(0, 1, 9), LIN(0, 1, 11), indexing='ij')
        w = (.40+.62*(1-V)*0)*(1-V)
        G = np.stack([q*(1.06*(1-V)-U*(1.06*(1-V)-(.24+.05*np.sin(V*5))*(1-V)*1.0)), -.94-.05*np.sin(U*7+V*3)*(1-V), 1.28*V], -1)
        n.grid(G, np.clip(c*(1+.30*np.cos(U*7+V*3))[..., None]*.92, 0, 1), 'cloth', flip=q > 0)
    for q in (-1, 1):
        for v in (-.92, .92):
            n.rods([(q*1.08, v, .02)], [(q*1.36, v*1.18, .0)], .010, '#d8d2c4', 'cloth', 4)
            n.rods([(q*1.36, v*1.18, .10)], [(q*1.38, v*1.19, 0)], .022, '#8d9193', 'iron', 5)
    n.rods([(0, -.95, 0)], [(0, -.95, 1.34)], .020, '#8d9193', 'iron', 6)
    put(n.bake(), x, y, z, rz, s*.98)


def s_helmet(x, y, z, s=1.0, rz=0.0):
    """불 켠 탄광 안전모와 곡괭이."""
    n = Net(5)
    y0 = '#d09a24'
    lathe(n, [(1.0, .06), (1.02, .09), (.86, .16), (.80, .24), (.76, .52), (.56, .84), (.26, .98), (.003, 1.01)], y0, 'glaze', seg=52, sq=1.08)
    for u in (-.20, 0, .20):
        t = LIN(-.62, .70, 15)
        n.tube(np.stack([np.full(15, u), t, .99*np.sqrt(np.maximum(0, 1-(t/.90)**2-(u/.9)**2))*.98+.03], 1), .035, mul(y0, 1.12), 'glaze', 7)
    n.box((0, -.80, .58), (.17, .07, .15), '#3a3e42', 'iron', .03)
    n.rods([(0, -.84, .60)], [(0, -.95, .60)], .15, '#8d9193', 'iron', 22)
    n.rods([(0, -.95, .60)], [(0, -.958, .60)], .125, '#fff0c0', 'glow', 22)
    n.rods([(-1.10, -.40, .06)], [(.62, -1.02, .06)], .045, '#8a5f3a', 'wood', 9)
    d = nrm(np.array((1.72, -.62, 0)))
    e = np.array((-d[1], d[0], 0))
    p = np.array((-1.06, -.41, .07))
    n.tube(smooth([p-e*.52-d*.06, p, p+e*.52-d*.06], 6), np.interp(LIN(0, 1, 13), [0, .5, 1], [.012, .075, .012]), '#6a6e72', 'iron', 7)
    put(n.bake(), x, y, z, rz, s)


def s_gull(x, y, z, s=1.0, rz=0.0):
    from toys import gull
    goods.rocks([(x, y, z, .62*s)], 4)
    gull(x-.02, y-.04, z+.62*s, 1.75*s)


def s_fan(x, y, z, s=1.0, rz=0.0):
    """매화를 그린 접부채."""
    n = Net(5)
    a, k = LIN(-1.25, 1.25, 97), LIN(.34, 1, 19)
    K_, A = np.meshgrid(k, a, indexing='ij')
    f = np.abs((A*7.2) % 1-.5)*2
    q0 = np.array((0, 0, .30))
    G = q0+(1.22*K_*np.sin(A))[..., None]*np.array((1., 0, 0))+(1.22*K_*np.cos(A))[..., None]*UPV+(.035*f*K_)[..., None]*TOV
    u, v = K_*np.sin(A), K_*np.cos(A)
    c = np.broadcast_to(lin('#ece2cc'), (*A.shape, 3))
    br = np.abs(v-(.62+.22*np.sin(u*2.4+.6))) < .016
    c = pick(br & (np.abs(u) < .8), '#4a3426', c)
    for p, q, r in ((-.42, .56, .055), (-.10, .78, .06), (.24, .86, .055), (.50, .74, .06), (-.62, .44, .05), (.10, .66, .045)):
        d, t = np.hypot(u-p, v-q), np.arctan2(v-q, u-p)
        c = pick(d < r*(.72+.34*np.abs(np.cos(t*2.5))), '#b83a4a', c)
        c = pick(d < r*.24, '#d8a83a', c)
    c = c*(1-.16*(f < .12))[..., None]
    n.grid(G, np.clip(c, 0, 1), 'cloth')
    for t in LIN(-1.25, 1.25, 19):
        d = math.sin(t)*np.array((1., 0, 0))+math.cos(t)*UPV
        n.rods([q0-d*.06], [q0+d*(.46 if abs(t) < 1.2 else 1.22)], .016 if abs(t) < 1.2 else .030, '#8a5f3a' if abs(t) < 1.2 else '#6b3a26', 'wood', 5)
    n.ball(q0+TOV*.05, .045, '#b98f3e', 'gold', 9)
    n.tube(smooth([q0, q0+(.06, -.10, -.12), (.10, -.22, .03)], 4), .016, '#a8322a', 'cloth', 5)
    put(n.bake(), x, y, z, rz, s)


def s_gift(x, y, z, s=1.0, rz=0.0):
    n = Net(5)
    for u, v, h, w, c, r in ((-.42, .06, 0, .48, '#a8322a', '#d8b45a'), (.52, .02, 0, .42, '#2f5f86', '#e8e2d4'), (.02, -.02, .92, .36, '#3f6a48', '#d8b45a')):
        n.box((u, v, h+w*.90), (w, w*.92, w*.90), c, 'cloth', .02)
        n.box((u, v, h+w*.90), (w*.14, w*.93, w*.91), r, 'cloth', .008)
        n.box((u, v, h+w*.90), (w*1.01, w*.14, w*.91), r, 'cloth', .008)
        for q in (-1, 1):
            n.tube(smooth([(u, v, h+w*1.82), (u+q*w*.40, v, h+w*2.18), (u+q*w*.62, v-.02, h+w*1.98), (u+q*w*.10, v, h+w*1.84)], 5), w*.085, r, 'cloth', 7, oval=(1, .4))
        n.ball((u, v, h+w*1.86), w*.11, r, 'cloth', 8)
    put(n.bake(), x, y, z, rz, s)


def wire(SIG):
    g = globals()
    for k in FRUIT:
        SIG[k] = fruit(k)
    for k in ('rose', 'camellia', 'azalea', 'flower'):
        SIG[k] = bloom_(k)
    for k, f in list(g.items()):
        if k.startswith('s_') and callable(f):
            SIG[k[2:]] = f
