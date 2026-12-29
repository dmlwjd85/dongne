"""장면을 채우는 꽃과 풀, 물과 다리, 탈것과 가게를 실제 재질로 만든다. 옛 부품과 이름과 자리, 크기가 같다."""
from toys import *
import clay
import goods, fauna, figures, zoo, wares
from net import Net, fuzz, nrm, smooth
from fauna import squash
from figures import char, bend, mul, mixt, cloth_, person
from goods import tame, clay_wrap, facet, spire, rock_cols, crackle, STONE_, moss_, UPV, TOV, OAK3, VAPOR, steam, wallstones, canopy, goods_
from wares import lathe, face, pick, blend, petal, leaf_, flagpaint, taegeuk_, flame, FLAME, vessel, broth, scallion, tipped
from zoo import slab, loft, rrect, scales

E, K, R, B, S, H, O = C.ell, C.cap, C.rope, C.brick, C.spun, C.hoop, C.disc
LIN = np.linspace


def cols_(c):
    """색 하나나 여럿을 색 목록으로."""
    if isinstance(c, str) or np.ndim(c) == 1 and not isinstance(c[0], (str, tuple, list, np.ndarray)):
        return [c]
    return list(c)


# ------------------------------------------------------------------ 꽃과 풀
def blooms(n, P, col, r=.07, m=5, mid='#c8962a', face_=None, part=None, seed=1, kind='cloth', wide=.52):
    """작은 꽃 여럿을 한꺼번에. P는 자리(k×3), col은 꽃마다의 색(k×3)."""
    g = n.r
    P = np.asarray(P, np.float32)
    k = len(P)
    f = nrm(np.broadcast_to(TOV+np.array((0, 0, .5)), (k, 3))+g.normal(size=(k, 3))*.38 if face_ is None else face_)
    X = nrm(np.cross(f, g.normal(size=(k, 3))))
    Y = np.cross(f, X)
    r = np.broadcast_to(np.asarray(r, np.float32), (k,))*g.uniform(.82, 1.18, k)
    a = (np.arange(m)*2*pi/m)[None]+g.uniform(0, 6, k)[:, None]
    d = np.cos(a)[..., None]*X[:, None]+np.sin(a)[..., None]*Y[:, None]
    b = np.cross(f[:, None], d)
    L = r[:, None, None]
    c0 = np.broadcast_to(P[:, None], (k, m, 3))
    V = np.stack([c0+f[:, None]*L*.05, c0+d*L*.62+b*L*wide+f[:, None]*L*.16, c0+d*L*1.05+f[:, None]*L*.10, c0+d*L*.62-b*L*wide+f[:, None]*L*.16], 2)
    N_ = nrm(f[:, None, None]*1.0+d[:, :, None]*.25)*np.ones((1, 1, 4, 1))
    i = (np.arange(k*m)*4)[:, None]
    F = np.concatenate([i+[[0, 1, 2]], i+[[0, 2, 3]]])
    c = np.asarray(col, np.float32).reshape(-1, 3)
    c = np.broadcast_to(c if len(c) == k else c[np.arange(k) % len(c)], (k, 3))
    cc = np.stack([c*.72, c, c*1.12, c], 1)[:, None]*np.ones((1, m, 1, 1))
    n.raw(V, N_, F, np.clip(cc, 0, 1).reshape(-1, 3), kind, part)
    if mid:
        p = n.p
        q = P+f*r[:, None]*.12
        n.rods(q, q+f*r[:, None]*.10, r*.24, mid, 'cloth', 6, part=p, r2=r*.12)


def blades(n, x, y, z, m, h, sp, cols=('#5f8a34', '#4a742a', '#7a9c44'), w=.022, lean=.35, part=None):
    """가는 풀잎 다발."""
    g = n.r
    a = g.uniform(0, 2*pi, m)
    q = np.sqrt(g.uniform(size=m))*sp
    b = np.stack([x+q*np.cos(a), y+q*np.sin(a)*.8, np.full(m, z)], 1)
    H_ = h*g.uniform(.65, 1.15, m)
    d = np.stack([np.cos(a), np.sin(a)*.8, 0*a], 1)*(H_*lean*g.uniform(.4, 1.3, m))[:, None]
    s = np.stack([-np.sin(a), np.cos(a), 0*a], 1)*w
    m0, t = b+d*.35+np.stack([0*a, 0*a, H_*.62], 1), b+d+np.stack([0*a, 0*a, H_], 1)
    V = np.stack([b-s, b+s, m0+s*.8, m0-s*.8, t], 1)
    N_ = np.broadcast_to(nrm(np.array((0, -.62, .8))), V.shape)
    i = (np.arange(m)*5)[:, None]
    F = np.concatenate([i+[[0, 1, 2]], i+[[0, 2, 3]], i+[[3, 2, 4]]])
    c = np.stack([lin(v) for v in cols])[g.integers(len(cols), size=m)]*g.uniform(.8, 1.15, m)[:, None]
    cc = np.stack([c*.55, c*.55, c, c, c*1.2], 1)
    n.raw(V, N_, F, np.clip(cc, 0, 1).reshape(-1, 3), 'leaf', part)


def puffs(pts, seed=1, cols=('#ffd83d', '#ffe467', '#ffc928'), stem='#58a84f', r=.15):
    """꽃 무더기. 잎 사이로 작은 꽃이 소복하게 핀다."""
    n = Net(seed)
    g = n.r
    cs = np.stack([lin(cloth_(c)) for c in cols_(cols)])
    gr = tame(stem, .8, .62)
    P, T = [], []
    for x, y, z in pts:
        k = r/.15
        blades(n, x, y, z-.02, 26, .30*k, .20*k, (gr, mul(gr, .75), mul(gr, 1.3)), .020*k, .55, part=1)
        m = 13
        a, q = g.uniform(0, 6.28, m), np.sqrt(g.uniform(size=m))*.27*k
        P.append(np.stack([x+q*np.cos(a), y+q*np.sin(a)*.86, z+.17*k+.15*k*(1-(q/(.27*k))**2)+g.uniform(0, .05, m)], 1))
        T.append(cs[g.integers(len(cs), size=m)]*g.uniform(.85, 1.1, m)[:, None])
    n.p = 1
    blooms(n, np.concatenate(P), np.concatenate(T), r*.50, 5, part=2)
    n.bake()


def flowers(pts, cols=('#ff7fa8', '#ff9dbd', '#ff6b98'), seed=5, r=.16):
    puffs(pts, seed, cols, '#4f9f4c', r)


def daisies(pts, seed=1):
    """풀밭에 박힌 작은 들꽃."""
    n = Net(seed)
    g = n.r
    P = np.array([(x, y, z+.045) for x, y, z in pts], float).reshape(-1, 3)
    if len(P):
        c = np.stack([lin('#ece8de') if v < .7 else lin('#d8a0b4') for v in g.uniform(size=len(P))])
        blooms(n, P, c, .062, 7, '#c8921e', part=1, wide=.34)
        n.bake()


def azalea(pts, seed=1, cols=('#f0569a', '#ff7fb6', '#e0408a')):
    """꽃이 잎을 덮도록 핀 철쭉 무더기. (x, y, z, 크기)"""
    n = Net(seed)
    g = n.r
    for i, (x, y, z, s) in enumerate(pts):
        c = cols[i % len(cols)]
        cs = np.stack([lin(cloth_(v)) for v in (c if isinstance(c, (tuple, list)) else cols)])
        n.ball((x, y, z+.20*s), (.50*s, .43*s, .36*s), '#2f5226', 'leaf', 16, part=1)
        m = 150
        U = nrm(g.normal(size=(m, 3))*[1, 1, .9]+[0, 0, .55])
        n.leaves(np.array((x, y, z+.20*s))+U*[.54*s, .47*s, .40*s], U, .060*s+.01, np.stack([lin('#3f6a2c'), lin('#557f38')])[g.integers(2, size=m)], 'leaf', part=1)
        k = int(74*max(1, s))
        U = nrm(g.normal(size=(k, 3))*[1, 1, .8]+[0, -.25, .75])
        blooms(n, np.array((x, y, z+.20*s))+U*[.58*s, .51*s, .45*s], cs[g.integers(len(cs), size=k)]*g.uniform(.80, 1.12, k)[:, None], .075*s**.5, 5, mul(cs[0], .6), face_=nrm(U+TOV*.35), part=2)
    n.p = 2
    n.bake()


def plume(n, P, w, m, col, seed, part):
    """갈대와 억새의 이삭. P는 이삭대를 따라가는 점, w는 털의 길이."""
    g = n.r
    P = np.asarray(P, float)
    t = g.uniform(0, 1, m)
    i = t*(len(P)-1)
    j = np.minimum(i.astype(int), len(P)-2)
    f = (i-j)[:, None]
    b = P[j]*(1-f)+P[j+1]*f
    d = nrm(P[j+1]-P[j])
    s = nrm(g.normal(size=(m, 3)))
    L = w*np.sin(np.clip(t*.86+.10, 0, 1)*pi)**.7*g.uniform(.7, 1.2, m)
    e = b+d*(L*1.0)[:, None]+s*(L*.42)[:, None]-np.array((0, 0, 1))*(L*.18)[:, None]
    n.rods(b, e, w*.050, np.clip(lin(col)*g.uniform(.80, 1.15, m)[:, None], 0, 1), 'straw', 3, part=part, r2=w*.022)


def reeds(pts, seed=1, h=1.0, cols=('#e2b569', '#f0cc86', '#cf9d52'), stem='#a99a4e'):
    """이삭이 고개 숙인 갈대 다발."""
    n = Net(seed)
    g = n.r
    st = tame(stem, .8, .74)
    for x, y, z in pts:
        blades(n, x, y, z-.04, 20, h*.85, .16, (st, mul(st, .72), '#7a8a40'), .020, .42, part=1)
        for k in range(6):
            a, T = g.uniform(0, 6.28), h*g.uniform(.80, 1.16)
            lx, ly = .20*math.cos(a), .15*math.sin(a)
            b = np.array((x+lx*.4, y+ly*.4, z-.04))
            t = np.array((x+lx*1.4, y+ly, z+T*.78))
            n.tube([b, (b+t)/2+(0, 0, .04), t], [.014, .012, .010], st, 'straw', 4, part=1)
            e = [t, t+(lx*.45, ly*.3, T*.18), t+(lx*1.2, ly*.5, T*.27), t+(lx*2.1, ly*.7, T*.24)]
            plume(n, smooth(e, 4), .13*h**.5, 70, tame(cols[k % len(cols)], .72, .80), seed+k, 2)
    n.p = 2
    n.bake()


def silvergrass(pts, seed=1, c=('#fff3dc', '#f7e3c0', '#fffaf0')):
    """바람에 한쪽으로 쏠린 은빛 억새 포기. (x, y, z, 크기)"""
    n = Net(seed)
    g = n.r
    for i, (x, y, z, s) in enumerate(pts):
        blades(n, x, y, z-.04, 34, 1.0*s, .14*s, ('#a89a4e', '#8a8440', '#c0ae66'), .017*s**.5, .62, part=1)
        for k in range(7):
            u = (-.30+.10*k)*s
            T = (1.50-2.2*(u/s-.03)**2+g.uniform(-.12, .12))*s
            v, e = g.uniform(-.08, .08)*s, g.uniform(.24, .42)*s
            Q = smooth([(x+u*.35, y+v*.4, z), (x+u*.85, y+v, z+T*.55), (x+u+e*.15, y+v, z+T*.74)], 5)
            n.tube(Q, .010*s**.5, '#a8985a', 'straw', 4, part=1)
            W = smooth([Q[-1], (x+u+e*.48, y+v, z+T*.92), (x+u+e, y+v-.02, z+T*1.0), (x+u+e*1.45, y+v-.03, z+T*.96)], 4)
            plume(n, W, .17*s**.7, 95, tame(c[(i+k) % len(c)], .8, .88), seed+k, 2)
    n.p = 2
    n.bake()


def lotus(x, y, z, s=1.0, c=('#ff8fb0', '#ffb3c8')):
    """활짝 핀 연꽃."""
    n = Net(3)
    k0, k1 = mixt(tame(c[0], .9, .92), '#d05a88', .35), mixt(tame(c[-1], .8, 1.0), '#f8e6ea', .62)
    for j, (m, el, L, w, cup) in enumerate(((9, .18, .92, .24, .30), (8, .55, .84, .23, .34), (7, 1.0, .70, .19, .34), (5, 1.6, .55, .15, .30))):
        for i in range(m):
            a = 2*pi*i/m+j*.4
            d = (math.cos(a), math.sin(a), el)
            petal(n, (0, 0, .16+.03*j), d, (-.35*math.cos(a), -.35*math.sin(a), 1), L, w, k1, k0, cup, base=.30, kind='cloth')
    lathe(n, [(.04, .24), (.10, .32), (.15, .46), (.14, .50), (.02, .505)], '#a8a03e', 'leaf', seg=20)
    g = n.r
    p = n.p+1
    for i in range(34):
        a = g.uniform(0, 6.28)
        b = np.array((.10*math.cos(a), .10*math.sin(a), .34))
        e = b+np.array((.16*math.cos(a), .16*math.sin(a), .13+g.uniform(0, .05)))
        n.rods([b], [e], .008, '#e0b43a', 'cloth', 3, part=p)
        n.ball(e, .016, '#e8c85a', 'cloth', 4, part=p)
    n.p = p
    put(n.bake(), x, y, z, 0, s*1.02)


def pads(pts, seed=1):
    """물에 뜬 연잎과 수련."""
    n = Net(seed)
    g = n.r
    for i, (x, y, r) in enumerate(pts):
        a, k = LIN(.22, 2*pi-.22, 49), LIN(.02, 1, 9)
        K_, A = np.meshgrid(k, a, indexing='ij')
        rot = g.uniform(0, 6.28)
        v = np.abs(np.cos((A-pi)*6.5))
        W_ = r*K_*(1+.03*np.sin(A*9)*K_)
        G = np.stack([x+W_*np.cos(A+rot), y+W_*np.sin(A+rot)*.92, .055+.030*K_**3+.012*np.sin(A*5+i)*K_], -1)
        c = blend('#5f8a3c', '#3f6a30', fuzz(K_*2, A, 1.4, i+3, 2))*np.where(v < .10, 1.35, 1)[..., None]*np.where(K_ > .93, .80, 1)[..., None]
        n.grid(G, np.clip(c, 0, 1), 'leaf')
        if i % 3 == 0:
            for j, (m, el, L) in enumerate(((7, .25, .19), (6, .8, .16), (4, 1.8, .12))):
                for q in range(m):
                    b = 2*pi*q/m+j*.4
                    petal(n, (x, y, .09), (math.cos(b), math.sin(b), el), (-.3*math.cos(b), -.3*math.sin(b), 1), L, L*.26, '#ece0e4', '#d884a4', .2, base=.35)
            n.ball((x, y, .15), (.035, .035, .03), '#d8a02a', 'cloth', 7)
    n.bake()


def narc(x, y, z, s=1.0, rz=0.0, c='#ffdb45', cup='#ff9327'):
    """수선화 한 포기."""
    n = Net(4)
    a, b = tame(c, .9, .86), tame(cup, .9, .84)
    for i, (u, v, h, r) in enumerate(((0, 0, 1.92, .50), (-.46, .10, 1.42, .36), (.46, .06, 1.24, .34))):
        n.tube(smooth([(u*.3, .10, 0), (u*.7, .10, h*.55), (u, v+.05, h-.02)], 5), .035, '#5a8038', 'leaf', 7)
        f = nrm(TOV+np.array((u*.4, 0, 0)))
        X = nrm(np.cross((0, 0, 1.), f))
        Y = np.cross(f, X)
        o = np.array((u, v, h))
        for j in range(6):
            t = j*pi/3+.26
            petal(n, o+f*.01*(j % 2), math.cos(t)*X+math.sin(t)*Y+f*.10, f, r*1.18, r*.40, mul(a, .88), mul(a, 1.10), .06, base=.35)
        t, w = LIN(0, 2*pi, 41), LIN(0, 1, 9)
        W_, T = np.meshgrid(w, t, indexing='ij')
        R_ = r*(.22+.20*W_**1.5)*(1+.06*np.sin(T*14)*W_)
        G = o+(R_*np.cos(T))[..., None]*X+(R_*np.sin(T))[..., None]*Y+(r*.62*W_)[..., None]*f
        n.grid(G, np.clip(blend(mul(b, .70), mul(b, 1.12), W_), 0, 1), 'cloth', loop=True)
        n.grid(G-(.006*np.cos(T))[..., None]*X-(.006*np.sin(T))[..., None]*Y, np.clip(blend(mul(b, .45), mul(b, .95), W_), 0, 1), 'cloth', part=n.p, loop=True, flip=True)
        for j in range(5):
            q = o+f*r*.40+X*.05*r*math.cos(j*1.26)+Y*.05*r*math.sin(j*1.26)
            n.ball(q, r*.040, '#c8a03a', 'cloth', 6, part=n.p)
    for i, (d, L) in enumerate(((-.9, 1.25), (.75, 1.35), (-.35, 1.05), (.35, 1.55), (1.2, .9), (-1.3, .85))):
        leaf_(n, (d*.10, .10+.03*(i % 2), -.02), (d*.42, .02, 1), (0, -1, .2), L, .070, ('#5a8038', '#4a6f30')[i % 2], .22)
    put(n.bake(), x, y, z, rz, s)


def bloom(x, y, z, r, c, k=0, stem=0.0, n=8, layers=3):
    """겹꽃잎이 풍성한 큰 꽃."""
    q = Net(4+k)
    cs = [cloth_(v) for v in cols_(c)]
    Z = z+stem
    if stem:
        q.tube(smooth([(x+.10, y+.05, z), (x+.04, y+.02, z+stem*.6), (x, y, Z)], 5), .045, '#4a7034', 'leaf', 8)
        for w in (-1, 1):
            leaf_(q, (x+.05, y+.02, z+stem*.32), (w, -.15, .35), (0, 0, 1), min(.6, stem*.5), .15, '#3f6a2c', .3)
    f = nrm(np.array((0, -.42, 1.0)))
    X = np.array((1., 0, 0))
    Y = np.cross(f, X)
    o = np.array((x, y, Z+r*.08))
    for j in range(layers+1):
        m = max(5, n-j)
        for i in range(m):
            a = 2*pi*i/m+j*.4+k
            d = math.cos(a)*X+math.sin(a)*Y
            col = cs[(i+j) % len(cs)]
            petal(q, o+f*r*.05*j, d+f*(.12+.42*j), f-d*.2*j, r*(1.05-.17*j), r*(.36-.03*j), mul(col, .80), mul(col, 1.10), .22+.10*j, .04, .40)
    g = q.r
    p = q.p+1
    for i in range(30):
        a, w = g.uniform(0, 6.28), g.uniform(0, .20)*r
        b = o+f*r*.30+(math.cos(a)*X+math.sin(a)*Y)*w
        q.rods([b], [b+f*r*.16], r*.012, '#e8c86a', 'cloth', 3, part=p)
        q.ball(b+f*r*.17, r*.035, '#d8a02a', 'cloth', 5, part=p)
    q.p = p
    q.bake()


def palm(x, y, z, h=2.2, seed=1, lean=.22, s=1.0):
    """야자수. 줄기에 마디가 있고 깃꼴 잎이 휘어 내린다."""
    n = Net(seed)
    g = n.r
    t = LIN(0, 1, 34)
    P = np.stack([lean*h*t*t, 0*t, h*t], 1)
    W_ = (.115-.045*t)*(1+.10*((np.arange(34) % 2) == 0))
    n.tube(P, W_, np.stack([lin('#8a7258')*(.72 if i % 2 else 1.02)*g.uniform(.92, 1.08) for i in range(34)]), 'wood', 12)
    top = P[-1]
    m = 13
    for k in range(m):
        a = 2*pi*k/m+g.uniform(-.14, .14)
        L = 1.12*g.uniform(.88, 1.08)*min(1.15, .55+h*.22)
        c, q = math.cos(a), math.sin(a)
        up = .42 if k % 2 else .20
        t = LIN(0, 1, 13)
        Q = top+np.stack([c*L*t, q*L*t*.92, .04+up*np.sin(t*pi*.66)-(.72+.18*(k % 3))*t**2.2], 1)
        n.tube(Q, .016*(1-.6*t), '#8a9a48', 'leaf', 5, part=n.p+1)
        n.p += 1
        T = nrm(np.gradient(Q, axis=0))
        sd = nrm(np.cross(T, (0, 0, 1.)))
        r = np.repeat(np.arange(1, 12), 2)
        u = np.repeat(np.linspace(1.0, 11.6, 23), 1)
        B_ = np.stack([np.interp(u, np.arange(13), Q[:, i]) for i in range(3)], 1)
        T_ = np.stack([np.interp(u, np.arange(13), T[:, i]) for i in range(3)], 1)
        S_ = np.stack([np.interp(u, np.arange(13), sd[:, i]) for i in range(3)], 1)
        for w in (-1, 1):
            LL = .40*np.sin(np.clip(u/12*.95+.06, 0, 1)*pi)**.7*min(1.1, .55+h*.22)
            tip = B_+S_*w*LL[:, None]*.86+T_*LL[:, None]*.42-np.array((0, 0, 1))*LL[:, None]*.36
            e = T_*.026
            V = np.stack([B_-e, B_+e, tip], 1)
            col = np.clip(np.stack([lin('#4f7a34'), lin('#3f662c')])[np.arange(23) % 2]*g.uniform(.85, 1.2, 23)[:, None], 0, 1)
            nn = nrm(np.cross(V[:, 1]-V[:, 0], V[:, 2]-V[:, 0]))
            nn = nn*np.sign(nn[:, 2:3]+1e-6)
            n.raw(V, np.repeat(nn[:, None]*.6+np.array((0, -.2, .5)), 3, 1), np.arange(69).reshape(-1, 3), np.repeat(col, 3, 0), 'leaf', part=n.p)
        _ = r
    for i in range(5):
        a = i*1.26-1.9
        n.ball(top+np.array((.13*math.cos(a), .13*math.sin(a), -.10)), (.075, .075, .085), '#6a4a2c', 'wood', 9)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 물과 다리
def smoke(x, y, z, s=1.0):
    steam(x, y, z, 1.15*s, 2, 5)


def fall(x, y, z0, z1, w=.6, lean=.45, foam=True, seed=4):
    """바위를 타고 떨어지는 물줄기. 가닥마다 결이 다르고 발치에 물보라가 인다."""
    n = Net(seed)
    h = z1-z0
    for j, (k, dy) in enumerate(((1.0, 0), (.72, -.05), (.40, -.10))):
        U, T = np.meshgrid(LIN(-1, 1, 41), LIN(0, 1, 31), indexing='ij')
        f = fuzz(U*5.5*k+j*3, T*1.3, 1.8, seed+j, 4)
        edge = 1+.10*(fuzz(T*4, U*0+np.sign(U)*3+j, 1.5, seed+j*3, 2)-.5)*2*np.abs(U)**6
        X = x+w*k*U*edge*(.86+.14*T)
        Y = np.where(T < .10, y+lean*(1-T/.10)+.05*(T/.10), y+.05-.16*(np.maximum(0, T-.10)/.90)**1.4)+dy-.05*(f-.5)
        Z = np.where(T < .10, z1+.06-.14*(T/.10)**2, z1-.08-(h-.12)*((T-.10)/.90))
        c = blend('#7fb0c0', '#f2f6f6', np.clip((f-.36)/.24+.25*T, 0, 1))
        n.grid(np.stack([X, Y, Z], -1), np.clip(c, 0, 1), 'water', part=n.p+1)
        n.p += 1
    g = n.r
    for i in range(max(5, int(w*16))):                           # 튀어나온 물가닥
        u = g.uniform(-.98, .98)
        t0 = g.uniform(0, .45)
        t = LIN(t0, min(1, t0+g.uniform(.35, .7)), 7)
        n.tube(np.stack([x+w*u+.02*np.sin(t*9+i), y-.02-.20*t**1.4+0*t, z1-.05-(h-.1)*t], 1), .016+.010*g.uniform(), '#eef4f4', 'water', 4)
    n.bake()
    if foam:
        g = C(.05, 0, seed).of('snow')
        r = random.Random(seed)
        for i in range(max(5, int(w*11))):
            a = r.uniform(-1, 1)
            k = r.uniform(.10, .20)*min(1.5, .7+w*.4)
            g.add(E((x+w*1.06*a, y-.26+r.uniform(-.16, .08), z0+.05+k*.35), (k*1.15, k*.95, k*.62)), '#eef2f2')
        g.bake(.026, VAPOR())


def buoys(pts):
    """줄로 이은 부표."""
    n = Net(2)
    for i, (x, y) in enumerate(pts):
        c = ('#b8442e', '#d8a22a', '#e4e0d6')[i % 3]
        n.ball((x, y, .10), (.105, .105, .095), c, 'glaze', 14)
        n.rods([(x, y, .17)], [(x, y, .25)], .022, '#3a3e42', 'iron', 7)
        if i:
            a = pts[i-1]
            t = LIN(0, 1, 9)
            n.tube(np.stack([a[0]+(x-a[0])*t, a[1]+(y-a[1])*t+.03*np.sin(t*pi*2), .07-.04*np.sin(t*pi)], 1), .014, '#d8c89a', 'straw', 5)
    n.bake()


def beamway(P, w=.42, c='#d9cbb8', rail='#fff3e0', posts=0, z0=0.0, planks=False, h=.36):
    """휘어진 길판. P는 (x, y, z). 널이나 돌판을 깔고 가는 난간을 세운다. posts 간격마다 기둥을 내린다."""
    P = np.array([np.array(p, float) for p in P])
    n = Net(2)
    g = n.r
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    k = 'wood' if planks else 'granite'
    cc = tame(c, .70, .68 if planks else .80)
    if rail:
        rc = tame(rail, .60, .78)

    def on(s):
        s = min(max(s, 0), L[-1])
        i = max(0, min(len(P)-2, int(np.searchsorted(L, s))-1))
        q = (s-L[i])/max(1e-6, L[i+1]-L[i])
        t = P[i+1]-P[i]
        m = np.array((-t[1], t[0], 0))/max(1e-6, math.hypot(t[0], t[1]))
        return P[i]+t*q, m, math.atan2(t[1], t[0]), math.atan2(t[2], math.hypot(t[0], t[1]))
    m = max(2, int(L[-1]/(.115 if planks else .30)))
    st = L[-1]/m
    for i in range(m):
        p, q, a, e = on(st*(i+.5))
        col = tuple(np.clip(lin(cc)*g.uniform(.80, 1.14), 0, 1))
        n.box(p+(0, 0, .035), (w, st*.47, .028), col, k, .008, rz=a+pi/2, tilt=e)
    for q in (-.72, .72):                                        # 멍에목
        t = LIN(0, L[-1], max(8, len(P)*3))
        n.tube(np.stack([on(u)[0]+on(u)[1]*w*q-(0, 0, .045) for u in t]), .040, mul(cc, .72), k, 7)
    for q in (-1, 1):
        if rail:
            t = LIN(0, L[-1], max(9, int(L[-1]/.16)))
            for hh, r in ((h+.05, .022), (h*.55, .013)):
                n.tube(np.stack([on(u)[0]+on(u)[1]*w*.95*q+(0, 0, hh) for u in t]), r, rc, 'wood' if planks else 'iron', 7)
            k_ = max(2, int(L[-1]/.34))
            A = np.stack([on(L[-1]*i/k_)[0]+on(L[-1]*i/k_)[1]*w*.95*q for i in range(k_+1)])
            n.rods(A, A+[0, 0, h+.06], .021, rc, 'wood' if planks else 'iron', 7)
        if posts:
            k_ = max(1, int(L[-1]/posts))
            A = np.stack([on(L[-1]*(i+.5)/(k_+1))[0]+on(L[-1]*(i+.5)/(k_+1))[1]*w*.72*q for i in range(k_+1)])
            B_ = A.copy()
            B_[:, 2] = z0
            n.rods(B_, A, .055 if planks else .085, mul(cc, .78), k, 10)
    n.bake()


def bridgeway(x0, x1, y, z, w=.42, c='#c98a4e', rail='#fffaf0', bow=0.0):
    """앞을 가로지르는 나무다리."""
    beamway([(x0+(x1-x0)*t, y, z+bow*math.sin(pi*t)) for t in LIN(0, 1, 9)], w, c, rail, 1.2, 0.0, True)


def footbridge(x, y, z, w=1.0, rz=0.0, c='#d9604a', s=1.0):
    """무지개처럼 휜 나무다리."""
    P = [(w*(t*2-1), 0, .10+.42*math.sin(pi*t)) for t in LIN(0, 1, 15)]
    clay_wrap(lambda: beamway(P, .34, c, tuple(lin(tame(c, .9, .8))), 0, 0, True, .34), x, y, z, rz, s)


def arch_bridge(x, y, z, w, h, d=.8, rz=0.0, cols=('#d2c4ae', '#beaf9a', '#e0d3bf'), rail=False):
    """돌을 짜 맞춘 무지개다리. w는 반폭."""
    n = Net(3)
    r = n.r
    q = rock_cols(cols)
    top = lambda t: (h+.42)*(1-.62*(abs(t)/1.35)**2.0)
    R0, RH = w*.72, h*.80
    m = 15
    for k in range(m):                                           # 홍예돌
        a = LIN(pi*k/m+.008, pi*(k+1)/m-.008, 4)
        f = lambda e, v: np.stack([(R0+e)*np.cos(a), np.full(4, v), (RH+e)*np.sin(a)], 1)
        c = tuple(np.clip(lin(q[k % len(q)])*r.uniform(.94, 1.12), 0, 1))
        n.grid(np.stack([f(0, -d-.02), f(.22, -d-.02)]), c, 'granite')
        n.grid(np.stack([f(.22, -d-.02), f(.22, -d+.1)]), c, 'granite', part=n.p)
        n.grid(np.stack([f(0, d), f(0, -d-.02)]), tuple(np.array(c)*.8), 'granite', part=n.p)
    j, zz = 0, .11
    C_, H_, T_ = [], [], []
    while zz < h+.42:                                            # 켜켜이 쌓은 무사석
        u = -1.35*w+r.uniform(-.1, 0)
        while u < 1.35*w:
            b = r.uniform(.24, .42)
            c = u+b/2
            if abs(c)+b/2 < 1.38*w and zz+.10 < top(c/w)+.02 and math.hypot(max(0, abs(c)-b/2)/(R0+.22), max(0, zz-.10)/(RH+.22)) > 1:
                C_.append((c, -d, zz)); H_.append((b/2-.005, .06, .097)); T_.append(tuple(np.clip(lin(q[r.integers(len(q))])*r.uniform(.84, 1.10), 0, 1)))
            u += b
        zz += .20
        j += 1
    n.boxes(C_, H_, T_, 'stone', .018)
    t = LIN(-1.35, 1.35, 31)
    Z = np.array([top(v) for v in t])
    G = np.stack([np.stack([t*w, np.full(31, v), Z], 1) for v in (-d-.04, d+.04)])
    n.grid(G, q[2 % len(q)], 'granite')
    n.grid(np.stack([np.stack([t*w, np.full(31, -d-.04), Z+e], 1) for e in (0, -.09)]), mul(q[2 % len(q)], 1.05), 'granite')
    U, V = np.meshgrid(t, LIN(0, 1, 2), indexing='ij')
    n.grid(np.stack([U*w, np.full(U.shape, d), V*np.array([[top(v)] for v in t])], -1), q[1 % len(q)], 'stone')
    if rail:
        for v in (-1, 1):
            P = np.stack([t*w, np.full(31, v*d*.94), Z+.34], 1)
            n.tube(P, .045, q[0], 'granite', 8)
            B_ = P[::3]
            n.rods(B_-[0, 0, .34], B_, .038, q[0], 'granite', 8)
            for p in B_:
                n.ball(p+(0, 0, .06), (.05, .05, .055), q[2 % len(q)], 'granite', 8, part=n.p)
    ob = n.bake()
    put(ob, x, y, z, rz)


def sway(a, b, sag=.55, c='#e8604c', deck='#c98a4a', w=.34, towers=2.0, n=17):
    """두 벼랑 사이에 늘어진 출렁다리."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b-a)[:2]/np.linalg.norm((b-a)[:2])
    side = np.array((-d[1], d[0], 0))
    L = np.linalg.norm(b-a)
    f = lambda t: a+(b-a)*t-np.array((0, 0, sag*math.sin(pi*t)))
    q = Net(3)
    g = q.r
    rz = math.atan2(d[1], d[0])
    m = max(12, int(L/.105))
    dk, cc = tame(deck, .7, .70), tame(c, .85, .76)
    for i in range(m):
        t = (i+.5)/m
        sl = math.atan2((f(min(1, t+.01))-f(max(0, t-.01)))[2], L*.02)
        q.box(f(t), (w, L/m*.44, .022), tuple(np.clip(lin(dk)*g.uniform(.78, 1.16), 0, 1)), 'wood', .006, rz=rz+pi/2, tilt=sl)
    T = LIN(0, 1, 33)
    hh = lambda t: .42+.55*(1-math.sin(pi*t))
    for s in (-1, 1):
        q.tube(np.stack([f(t)+side*s*w*.96-(0, 0, .03) for t in T]), .020, '#4a4f53', 'iron', 6)
        q.tube(np.stack([f(t)+side*s*(w+.03)+(0, 0, hh(t)) for t in T]), .024, cc, 'iron', 7)
        q.tube(np.stack([f(t)+side*s*(w+.02)+(0, 0, .22) for t in T]), .009, '#8d9193', 'iron', 4)
        t = LIN(.02, .98, m//3)
        A = np.stack([f(u)+side*s*(w+.02) for u in t])
        q.rods(A, A+np.array([(0, 0, hh(u)) for u in t]), .008, '#8d9193', 'iron', 4)
        if towers:
            for p in (a, b):
                q.rods([p+side*s*(w+.12)-(0, 0, .4)], [p+side*s*(w+.10)+(0, 0, towers)], .075, cc, 'iron', 10, r2=.055)
                q.box(p+side*s*(w+.12)-(0, 0, .30), (.13, .13, .14), '#a9a297', 'granite', .02, rz=rz)
    if towers:
        for p in (a, b):
            for k in (towers-.12, towers*.62):
                q.rods([p-side*(w+.12)+(0, 0, k)], [p+side*(w+.12)+(0, 0, k)], .042, cc, 'iron', 8)
    q.bake()
    return f


def fountain(x, y, z, s=1.0):
    """돌로 깎은 삼단 분수. 물줄기가 층층이 흘러넘친다."""
    n = Net(2)
    st = '#b8b0a2'
    f = lambda A, T, G: blend('#a89f91', '#cfc7b8', fuzz(np.cos(A)*3, G[..., 2]*4+np.sin(A)*3, 1.6, 4, 3))
    lathe(n, [(1.10, 0), (1.14, .04), (1.10, .10), (1.06, .30), (1.13, .36), (1.12, .42), (1.0, .42), (.97, .36), (.96, .26)], f, 'granite', seg=64)
    lathe(n, [(.30, .20), (.26, .34), (.14, .46), (.12, .72), (.18, .84), (.44, .96), (.60, 1.06), (.60, 1.11), (.54, 1.11), (.48, 1.04)], f, 'granite', seg=52)
    lathe(n, [(.12, 1.04), (.08, 1.16), (.07, 1.36), (.12, 1.44), (.27, 1.54), (.32, 1.60), (.31, 1.63), (.26, 1.62), (.20, 1.56)], f, 'granite', seg=44)
    lathe(n, [(.05, 1.56), (.06, 1.68), (.03, 1.74), (.045, 1.80), (.003, 1.88)], st, 'granite', seg=20)
    w = lambda sd: (lambda u, v: blend('#4f8f9a', '#9cc8c8', np.clip(fuzz(u*4, v*4, 1.6, sd, 3)*1.3-.2, 0, 1)))
    face(n, (0, 0, .34), .98, w(3), 'water', 'z', .0, 56)
    face(n, (0, 0, 1.075), .54, w(5), 'water', 'z', .0, 44)
    face(n, (0, 0, 1.605), .27, w(7), 'water', 'z', .0, 32)
    g = n.r
    for r0, z0, r1, z1, m in ((.31, 1.61, .46, 1.09, 16), (.60, 1.09, .82, .35, 26)):        # 넘치는 물
        for i in range(m):
            a = 2*pi*i/m+g.uniform(-.05, .05)
            t = LIN(0, 1, 9)
            r = r0+(r1-r0)*t**.7
            n.tube(np.stack([r*np.cos(a), r*np.sin(a), z0+.02+.05*np.sin(t*pi*.4)-(z0-z1)*t**2], 1), .014+.007*g.uniform(), ('#dcecee', '#f2f7f7')[i % 2], 'water', 5)
    for i in range(9):
        a = 2*pi*i/9
        t = LIN(0, 1, 9)
        n.tube(np.stack([.22*t*np.cos(a), .22*t*np.sin(a), 1.86+.30*t-.52*t*t], 1), .012, '#f2f7f7', 'water', 5)
    put(n.bake(), x, y, z, 0, s)


def dam(y, z, w, h, n=5, c='#d9cdbb', gate='#d9503f', lake=True):
    """물을 쏟아 내는 댐."""
    q = Net(3)
    cc = '#a8a196'
    q.box((0, y, z+h/2), (w, .75, h/2), cc, 'plaster', .02)
    q.box((0, y-.1, z+h+.06), (w+.04, .92, .06), '#b9b2a6', 'plaster', .015)
    for v in (-1.0, .80):
        A = np.array([(u, y-.1+v*.90, z+h+.12) for u in LIN(-w, w, int(w*6))])
        q.rods(A, A+[0, 0, .18], .016, '#8d9193', 'iron', 5)
        q.rods([(-w, y-.1+v*.90, z+h+.30)], [(w, y-.1+v*.90, z+h+.30)], .018, '#8d9193', 'iron', 5)
    k = 2*w*.72/n
    x0 = -w*.72
    for i in range(n+1):
        q.box((x0+k*i, y-.72, z+h*.60), (.10, .44, h*.46), '#b9b2a6', 'plaster', .02)
    for i in range(n):
        q.box((x0+k*(i+.5), y-.70, z+h*.86), (k*.40, .05, h*.15), tame(gate, .85, .74), 'iron', .01)
        for j in range(3):
            q.box((x0+k*(i+.5), y-.76, z+h*(.77+.09*j)), (k*.40, .02, .02), mul(tame(gate, .85, .74), .7), 'iron', .004)
    for s in (-1, 1):
        q.box((s*(w-.35), y-.1, z+h+.50), (.36, .42, .40), '#d8d2c6', 'plaster', .02)
        goods.window(q, s*(w-.35), y-.53, z+h+.54, .20, .16)
        q.box((s*(w-.35), y-.1, z+h+.94), (.42, .48, .05), '#4f6a7a', 'tile', .01)
    q.bake()
    for i in range(n):
        x = x0+k*(i+.5)
        fall(x, y-.92, z+.02, z+h*.72, k*.36, .16, True, 4+i)


# ------------------------------------------------------------------ 유리집과 가게
def glasshouse(cx, cy, z, w, d, h, c='#8ed4d8', rib='#fff8ee', n=6, axis='y', arch=1.0):
    """둥근 유리 온실. 유리 너머로 풀빛이 비친다."""
    q = Net(3)
    L, R_ = (d, w) if axis == 'y' else (w, d)

    def P(u, v, k):
        return (cx+v, cy+u, k) if axis == 'y' else (cx+u, cy+v, k)
    PV = lambda u, v, k: np.stack([cx+v, cy+u, k], -1) if axis == 'y' else np.stack([cx+u, cy+v, k], -1)
    t = LIN(0, 1, 49)
    a = np.clip((t-.16)/.68, 0, 1)*pi
    pv = np.where(t < .16, -R_, np.where(t > .84, R_, -R_*np.cos(a)))
    pz = np.where(t < .16, z+h*.35*t/.16, np.where(t > .84, z+h*.35*(1-t)/.16, z+h*.35+h*.65*np.sin(a)))
    U, T = np.meshgrid(LIN(-L, L, 61), t, indexing='ij')
    V, Z = np.broadcast_to(pv, U.shape), np.broadcast_to(pz, U.shape)
    k = np.clip((Z-z)/h, 0, 1)
    f = fuzz(U*2.2, V*2.2+Z*2.5, 1.7, 5, 4)
    gl = lin(tame(c, .55, .74))
    green = blend('#3f6a34', '#7f9c4a', f)
    see = np.clip(1.25-k*1.5+(f-.5)*.9, 0, .85)
    col = np.clip(green*see[..., None]*.8+gl*(1-see[..., None]*.8), 0, 1)
    n_f = axis != 'y'
    q.grid(PV(U, V, Z), col, 'glass', flip=not n_f)
    for e, s in ((0, -1), (60, 1)):                              # 앞뒤 벽
        r = np.linspace(0, 1, 13)
        W_, T2 = np.meshgrid(r, t, indexing='ij')
        v2, z2 = pv*W_, z+(pz-z)*W_
        f2 = fuzz(v2*2.4+s*4, z2*2.4, 1.7, 6, 4)
        s2 = np.clip(1.25-(z2-z)/h*1.5+(f2-.5)*.9, 0, .85)[..., None]*.85
        q.grid(PV(np.full(W_.shape, s*L), v2, z2), np.clip(blend('#3f6a34', '#8fa850', f2)*s2+gl*(1-s2), 0, 1), 'glass', flip=(s < 0) == (axis == 'y'))
    rb = tame(rib, .5, .90)
    for i in range(n+1):
        u = -L+2*L*i/n
        q.tube(PV(np.full(49, u), pv*1.008, pz+.006), .026, rb, 'iron', 6)
    for j in (4, 10, 16, 24, 32, 38, 44):
        q.rods([P(-L, pv[j]*1.008, pz[j]+.004)], [P(L, pv[j]*1.008, pz[j]+.004)], .016, rb, 'iron', 5)
    for s in (-1, 1):
        for v in (-.5, 0, .5):
            top = z+h*.35+h*.65*math.sqrt(max(0, 1-v*v))
            q.rods([P(s*(L+.01), v*R_, z)], [P(s*(L+.01), v*R_, top)], .018, rb, 'iron', 5)
        q.rods([P(s*(L+.01), -R_, z+h*.35)], [P(s*(L+.01), R_, z+h*.35)], .020, rb, 'iron', 5)
    q.box((cx, cy, z+.05), (w+.07, d+.07, .07), '#a9a297', 'granite', .015)
    f_ = P(-L-.02, 0, z+.40)
    if axis == 'y':
        q.box((f_[0], f_[1]-.02, f_[2]), (min(.30, R_*.34), .02, min(.40, h*.24)), rb, 'iron', .008)
        q.box((f_[0], f_[1]-.045, f_[2]), (min(.24, R_*.27), .01, min(.34, h*.20)), '#5f8890', 'glass', .004)
    q.bake()
    return P


def arcade(cx, cy, z, w, d, h, wall='#d98a5c', roof='#7fcfd0', seed=2):
    """둥근 유리 천장을 얹은 시장 골목. 앞이 트여 있다."""
    for q in (-1, 1):
        goods.block(cx+q*(w-.62), cy, z, .62, d, h*.62, wall, '#fff3e0', 2, 1, '#ffd985', seed=seed+q, side=True, door=False, lit=.9)
    n = Net(3)
    R_ = w-.55
    a = LIN(0, pi, 33)
    m = 8
    rb = '#3f6266'
    U, A = np.meshgrid(LIN(cy-d, cy+d, 25), a, indexing='ij')
    f = fuzz(U*2, A*3, 1.5, 4, 3)
    n.grid(np.stack([cx-R_*np.cos(A), U, z+h*.60+h*.42*np.sin(A)], -1), blend(tame(roof, .5, .70), '#d3e0e0', np.clip(np.sin(A)*.5+(f-.5)*.6, 0, 1)), 'glass', flip=True)
    for i in range(m+1):
        v = cy-d+2*d*i/m
        n.tube(np.stack([cx-R_*1.01*np.cos(a), np.full(33, v), z+h*.60+h*.43*np.sin(a)], 1), .036, rb, 'iron', 6)
    for t in LIN(.25, pi-.25, 9):
        n.rods([(cx-R_*1.01*math.cos(t), cy-d, z+h*.60+h*.43*math.sin(t))], [(cx-R_*1.01*math.cos(t), cy+d, z+h*.60+h*.43*math.sin(t))], .018, rb, 'iron', 5)
    k = LIN(0, 1, 9)
    K_, A2 = np.meshgrid(k, a, indexing='ij')
    n.grid(np.stack([cx-R_*.98*np.cos(A2)*K_, np.full(K_.shape, cy-d+.10), z+h*.60+h*.41*np.sin(A2)*K_], -1), blend('#e0a650', '#8a5a34', K_), 'glow', flip=True)
    n.box((cx, cy+d*.2, z+h*.30), (R_, .05, h*.30), '#c88a46', 'glow', .01)
    for i in range(11):                                          # 줄전구
        t = i/10
        p = (cx-R_*.95+R_*1.9*t, cy-d-.05, z+h*.66-.22*math.sin(pi*t))
        n.ball(p, .045, '#ffe8a8', 'glow', 8)
    t = LIN(0, 1, 21)
    n.tube(np.stack([cx-R_*.95+R_*1.9*t, np.full(21, cy-d-.05), z+h*.66+.05-.22*np.sin(pi*t)], 1), .009, '#2a2624', 'iron', 4)
    n.bake()
    P = (('#d8702a', '#e0b03a'), ('#b8382c', '#d88a7a'), ('#6f9a3a', '#a8c060'))
    for q in (-1, 1):
        for j in range(3):
            goods.stall(cx+q*(w-1.62 if j else w-1.35), cy-d-.85+j*.95, z, .42, -.12*q, (('#b8442e', '#ece6da'), ('#3f6f9a', '#ece6da'), ('#3f7a5a', '#ece6da'))[(j+(q > 0)) % 3], P[(j+(q > 0)) % 3], None)


def stadium(cx, cy, z, rx, ry, h, out='#e4dccb', seats=('#3f7fc8', '#5b9be0'), track=None, roof='#fff8ee', lights=4, rib=22):
    """관중석이 층층이 둘러선 경기장."""
    n = Net(3)
    a = LIN(0, 2*pi, 97)
    ring = lambda k, zz: np.stack([cx+rx*k*np.cos(a), cy+ry*k*np.sin(a), np.full(97, zz)], 1)
    oc = lin(tame(out, .6, .84))
    G = np.stack([ring(.97, z), ring(1.0, z+h*.5), ring(1.04, z+h)])
    pil = np.abs((a/(2*pi)*rib*2) % 1-.5)
    c = np.stack([oc*np.where(pil[:, None] < .16, .52, 1.0)*k for k in (.85, .95, 1.05)])
    n.grid(G, np.clip(c, 0, 1), 'plaster', loop=True, flip=True)
    rows = 9
    s0 = [lin(tame(v, .85, .70)) for v in seats]
    g = n.r
    for j in range(rows):
        k0, k1 = .60+.40*j/rows, .60+.40*(j+1)/rows
        z0, z1 = z+.10+h*.86*(j/rows)**1.12, z+.10+h*.86*((j+1)/rows)**1.12
        ais = np.abs((a/(2*pi)*16) % 1-.5) > .47
        cc = np.where(ais[:, None], lin('#b9b2a6'), s0[(j//2) % len(s0)])*g.uniform(.80, 1.15, 97)[:, None]
        n.grid(np.stack([ring(k0, z0), ring(k0, z1)]), np.clip(np.stack([cc*.7, cc*.7]), 0, 1), 'plaster', loop=True, part=n.p+1 if j == 0 else n.p)
        n.grid(np.stack([ring(k0, z1), ring(k1, z1)]), np.clip(np.stack([cc, cc]), 0, 1), 'plaster', loop=True, part=n.p)
    rc = tame(roof, .4, .92)
    n.grid(np.stack([ring(.86, z+h*1.16), ring(1.08, z+h*1.05)]), rc, 'glaze', loop=True)
    n.grid(np.stack([ring(.86, z+h*1.12), ring(.86, z+h*1.16)]), mul(rc, .8), 'glaze', loop=True)
    n.grid(np.stack([ring(1.08, z+h*1.05), ring(1.08, z+h*1.0)]), mul(rc, .9), 'glaze', loop=True, flip=False)
    U, V = np.meshgrid(LIN(-1, 1, 61), LIN(-1, 1, 45), indexing='ij')
    stripe = np.where(((U+1)*6).astype(int) % 2, 1.0, .84)
    gc = lin('#4f7f34')*stripe[..., None]
    q = np.hypot(U*rx*.50, V*ry*.40)
    ln = (np.abs(q-min(rx, ry)*.13) < .016) | (np.abs(U) < .012) | (np.maximum(np.abs(U)/.92, np.abs(V)/.90) > .985) & (np.maximum(np.abs(U)/.92, np.abs(V)/.90) < 1.01) | ((np.abs(np.abs(U)-.72) < .012) & (np.abs(V) < .42)) | ((np.abs(np.abs(V)-.42) < .014) & (np.abs(U) > .72) & (np.abs(U) < .92))
    kk = LIN(.01, 1, 7)
    K_, A = np.meshgrid(kk, a, indexing='ij')
    n.grid(np.stack([cx+rx*.61*K_*np.cos(A), cy+ry*.61*K_*np.sin(A), np.full(K_.shape, z+.09)], -1), tame(track, .8, .7) if track else '#5f8a3c', 'grass' if not track else 'pave', loop=True)
    n.grid(np.stack([cx+rx*.46*U, cy+ry*.40*V, np.full(U.shape, z+.105)], -1), np.clip(np.where(ln[..., None], lin('#ece8de'), gc), 0, 1), 'cloth')
    for s in (-1, 1):
        x = cx+s*rx*.42
        n.tube([(x, cy-.16, z+.1), (x, cy-.16, z+.26), (x, cy+.16, z+.26), (x, cy+.16, z+.1)], .014, '#ece8de', 'glaze', 5)
    for k in range(lights):
        b = pi/4+2*pi*k/lights
        x, y = cx+rx*1.08*math.cos(b), cy+ry*1.08*math.sin(b)
        n.rods([(x, y, z)], [(x, y, z+h+1.30)], .045, '#8d9193', 'iron', 8, r2=.028)
        n.box((x, y-.03, z+h+1.42), (.28, .035, .16), '#5a5f62', 'iron', .01, tilt=-.35)
        for u in (-.18, -.06, .06, .18):
            for v in (-.08, .08):
                n.ball((x+u, y-.075-.35*v*.3, z+h+1.42+v), (.042, .02, .042), '#fff0c0', 'glow', 8, part=n.p+1 if (u, v) == (-.18, -.08) else n.p)
    n.bake()


def slabroof(x, y, z, w=2.0, d=1.0, h=.8, c='#5d6470', over=.25, ridge='#4a4a56'):
    """기왓골이 가지런한 맞배지붕."""
    goods.gable(x, y, z, w, d, h, c, '#a08468', over)


def lodge(x, y, z, w=1.2, d=.8, h=1.6, c='#e8d2ae', roof='#5d6470'):
    """창살이 난 오래된 목조 집."""
    n = Net(3)
    wl = tame(c, .7, .84)
    n.box((x, y, z+.06), (w+.07, d+.07, .06), '#a9a297', 'granite', .015)
    n.box((x, y, z+h/2+.04), (w, d, h/2-.04), wl, 'plaster', .01)
    two = h > 1.9
    fl = 2 if two else 1
    fh = (h-.10)/fl
    wood = '#5d3f2a'
    m = 3 if w > .8 else 2
    for u in LIN(-w, w, m+1):
        n.box((x+u, y-d-.012, z+h/2), (.040, .030, h/2-.02), wood, 'wood', .006)
    for v in LIN(-d, d, 3):
        n.box((x+w+.012, y+v, z+h/2), (.030, .040, h/2-.02), wood, 'wood', .006)
    for f in range(fl):
        zz = z+.10+fh*f
        for e in (.02, fh-.03):
            n.box((x, y-d-.014, zz+e), (w, .028, .032), wood, 'wood', .006)
            n.box((x+w+.014, y, zz+e), (.028, d, .032), wood, 'wood', .006)
        for i in range(m):
            u = x-w+2*w*(i+.5)/m
            a, b = w/m*.74, fh*.32
            n.box((u, y-d-.004, zz+fh*.52), (a, .010, b), '#e6dcc2', 'cloth', .003)
            K_ = max(4, int(a*2/.075))
            n.boxes([(u-a+2*a*k/K_, y-d-.016, zz+fh*.52) for k in range(K_+1)], [(.0085, .010, b)]*(K_+1), [wood], 'wood', .002, part=n.p+1)
            n.boxes([(u, y-d-.016, zz+fh*.52-b+2*b*k/3) for k in range(4)], [(a, .010, .010)]*4, [wood], 'wood', .002, part=n.p+1)
            n.p += 1
        for v in (-.5, .5):
            n.box((x+w+.004, y+v*d, zz+fh*.56), (.008, d*.26, fh*.22), '#e6dcc2', 'cloth', .003)
            n.boxes([(x+w+.014, y+v*d+q*d*.26, zz+fh*.56) for q in (-1, -.33, .33, 1)], [(.010, .010, fh*.22)]*4, [wood], 'wood', .002)
    n.bake()
    if two:
        goods.gable(x, y-d*.55, z+h*.49, w+.02, d*.55, .22, roof, '#a08468', .12)
    slabroof(x, y, z+h-.03, w, d, .55, roof, .16)


def hut(x, y, z, s=1.0, door=True):
    """이엉을 층층이 두른 움집."""
    n = Net(4)
    g = n.r

    def st(A, T, G):
        k = .80+.36*fuzz(A*26, T*5, 1.4, 3, 2)
        return np.clip(lin('#a8843e')*k[..., None], 0, 1)
    lathe(n, [(1.22, 0), (1.16, .30), (.92, .78), (.56, 1.36), (.22, 1.82), (.05, 2.0)], st, 'straw', seg=60)
    p = n.p+1
    for lv, (r0, z0, r1, z1, m) in enumerate(((1.36, .06, 1.02, .78, 150), (1.10, .58, .66, 1.30, 120), (.76, 1.12, .20, 1.98, 90))):
        a = g.uniform(0, 2*pi, m)
        j = g.uniform(-.06, .06, m)
        A = np.stack([(r0+j)*np.cos(a), (r0+j)*.92*np.sin(a), z0+g.uniform(-.05, .05, m)], 1)
        B_ = np.stack([(r1+j)*np.cos(a+j), (r1+j)*.92*np.sin(a+j), np.full(m, z1)], 1)
        c = np.stack([lin(v) for v in ('#c09a4e', '#a07a38', '#d0ac62', '#8a6a30')])[g.integers(4, size=m)]*g.uniform(.85, 1.12, m)[:, None]
        n.rods(A, B_, .026, np.clip(c, 0, 1), 'straw', 4, part=p+lv, r2=.018)
    n.p = p+3
    for i in range(3):
        a = i*2.1
        n.rods([(.10*math.cos(a), .10*math.sin(a), 1.80)], [(-.16*math.cos(a), -.16*math.sin(a), 2.20)], .030, '#5d3f2a', 'wood', 6)
    t = LIN(0, 2*pi, 21)
    n.tube(np.stack([.16*np.cos(t), .16*np.sin(t), np.full(21, 1.92)], 1), .028, '#7a5a30', 'straw', 5, cap=False)
    if door:
        for q in (-1, 1):
            n.rods([(q*.34, -1.36, 0)], [(q*.30, -1.12, .92)], .040, '#5d3f2a', 'wood', 7)
        n.rods([(-.38, -1.14, .92)], [(.38, -1.14, .92)], .045, '#5d3f2a', 'wood', 7)
        n.raw([(-.31, -1.33, .0), (.31, -1.33, 0), (.28, -1.15, .90), (-.28, -1.15, .90)], np.broadcast_to((0, -.95, .2), (4, 3)), [[0, 1, 2], [0, 2, 3]], lin('#1f1612'), 'cloth')
    put(n.bake(), x, y, z, 0, s)


def awning(x, y, z, c='#e8504a', n=7, w=2.2, d=.6):
    """가게 앞 줄무늬 차양."""
    q = Net(2)
    a, b = cloth_(c), cloth_('#fffaf0')
    m = n*2
    for i in range(m):
        U, V = np.meshgrid(LIN(-w/2+w*i/m, -w/2+w*(i+1)/m, 3), LIN(0, 1, 7), indexing='ij')
        k = (a, b)[i % 2]
        q.grid(np.stack([x+U, y-(d+.03)*V, z+.50-.32*V**1.3], -1), k, 'cloth')
        e = LIN(-w/2+w*i/m, -w/2+w*(i+1)/m, 5)
        q.grid(np.stack([np.stack([x+e, np.full(5, y-d-.03), np.full(5, z+.18)], 1), np.stack([x+e, np.full(5, y-d-.04), z+.10-.04*np.sin(LIN(0, pi, 5))], 1)]), mul(k, .9), 'cloth')
    for s in (-1, 1):
        q.rods([(x+s*w/2, y, z+.06)], [(x+s*w/2, y-d, z+.16)], .012, '#5a5f62', 'iron', 5)
    q.bake()


def porch(x, y, z, w=1.1, c='#fff6e6'):
    """기둥이 받친 현관 지붕."""
    n = Net(4)
    k = tame(c, .5, .88)
    n.box((x, y, z+.03), (w+.06, .62, .03), '#a9a297', 'granite', .01)
    n.box((x, y, z+1.05), (w, .55, .05), k, 'plaster', .012)
    n.box((x, y, z+1.12), (w-.06, .49, .03), '#8f8a82', 'pave', .006)
    for q in (-1, 1):
        n.rods([(x+q*(w-.16), y-.40, z)], [(x+q*(w-.16), y-.40, z+1.02)], .055, '#8d9193', 'iron', 14)
    n.box((x, y+.50, z+.52), (w*.72, .02, .46), '#4a6474', 'glass', .004)
    for i in range(5):
        n.box((x-w*.72+w*1.44*i/4, y+.47, z+.52), (.014, .015, .46), '#c9c2b6', 'iron', .002)
    n.box((x, y+.47, z+.80), (w*.72, .015, .014), '#c9c2b6', 'iron', .002)
    n.bake()


def redgate(x, y, z, w=1.1, h=2.5):
    """붉은 홍살문. 지붕 없는 두 기둥 사이에 가는 가로대를 끼우고 화살 같은 살을 나란히 꽂는다.
    가로대를 기둥 밖으로 빼거나 살을 짧게 하면 일본 신사의 문처럼 보이니 하지 않는다."""
    n = Net(3)
    top, red = z+h*.80, '#a83224'
    for q in (-1, 1):
        n.rods([(x+q*w, y, z), (x+q*w, y, z)], [(x+q*w, y, z+.20), (x+q*w, y, top+.12)], [.17, .095], ['#a9a297', red], 'wood', 16, r2=[.13, .080])
    for zz in (top-.34, top-.02):
        n.box((x, y, zz), (w, .035, .036), red, 'wood', .006)
    m = max(7, 2*int(w/.20)+1)
    for i in range(m):
        u = -w+2*w*(i+1)/(m+1)
        tip = top+(.60 if i != m//2 else .86)
        n.rods([(x+u, y-.02, top-.46), (x+u, y-.02, tip-.16)], [(x+u, y-.02, tip-.16), (x+u, y-.02, tip+.02)], [.024, .042], red, 'wood', 7, r2=[.022, .003])
    for q in (-1, 1):
        n.tube(smooth([(x, y-.03, top+.34), (x+q*.12, y-.03, top+.46), (x+q*.12, y-.03, top+.76)], 5), .022, red, 'wood', 6)
    n.rods([(x, y-.02, top-.12)], [(x, y-.075, top-.12)], .30, '#e4dcc8', 'wood', 36)
    face(n, (x, y-.080, top-.12), .235, lambda u, v: taegeuk_(u, v), 'glaze', 'y', .0, 48, 21)
    n.bake()


def jangseung(x, y, z, s=1.0, k=0):
    """나무를 깎아 세운 장승."""
    c = ('#8a6040', '#7a5236')[k]
    g = C(.04, .006, 3+k).of('wood')
    F = lambda u, v, h: (u, -v, h)
    g.add(bend([(0, 0, 0), (0, 0, 1.0), (0, 0, 1.95)], [.30, .33, .36], 6), c)
    g.add(E((0, -.06, 1.62), (.37, .34, .50)), mul(c, 1.14), .05)
    g.add(bend([F(0, .30, 1.90), F(0, .42, 1.70), F(0, .47, 1.56)], [.055, .085, .125], 5), mul(c, 1.10), .04)
    for q in (-1, 1):
        g.add(E(F(q*.10, .42, 1.53), (.070, .06, .055)), mul(c, 1.10), .02)
        g.add(E(F(q*.175, .345, 1.82), (.125, .075, .115)), mul(c, 1.16), .02)
        g.dab(E(F(q*.175, .40, 1.82), (.085, .06, .078)), '#e8e0cc', .004)
        g.dab(E(F(q*.165, .43, 1.82), (.040, .05, .042)), '#17110e', .003)
        g.add(bend([F(q*.05, .39, 1.96), F(q*.18, .41, 2.02), F(q*.31, .30, 1.96)], [.026, .038, .022], 5), '#241a16', .01)
        g.add(E((q*.37, .02, 1.70), (.075, .10, .17)), mul(c, 1.06), .02)
        g.dab(bend([F(q*.13, .42, 1.50), F(q*.27, .36, 1.42), F(q*.29, .30, 1.28)], .014, 5), mul(c, .45), .004)
    g.dab(E(F(0, .36, 1.31), (.19, .12, .075)), '#3a1a16', .006)
    for i in range(6):
        g.add(B(F(-.125+.05*i, .395-.05*abs(i-2.5)/2.5, 1.345), (.021, .025, .026), .006), '#e8e0cc', .002)
        g.add(B(F(-.125+.05*i, .390-.05*abs(i-2.5)/2.5, 1.275), (.021, .025, .020), .006), '#e8e0cc', .002)
    if k == 0:
        g.add(S((0, .02, 2.10), [(0, .52), (.05, .54), (.09, .52)]), '#2a221e', .01)
        g.add(S((0, .02, 2.12), [(0, .32), (.16, .30), (.44, .27), (.50, .20)]), '#2a221e', .02)
        for i in range(5):
            g.of('hair').add(bend([F((i-2)*.05, .34, 1.16), F((i-2)*.065, .40, .98), F((i-2)*.05, .37, .80)], [.030, .024, .006], 5), '#d8d0c0', .006)
    else:
        g.of('hair').add(E((0, .03, 2.12), (.37, .36, .20)), '#241c1a', .02)
        for q in (-1, 1):
            g.add(E((q*.27, .02, 2.24), (.16, .15, .13)), '#241c1a', .03)
        g.of('glaze').add(K((-.40, -.05, 2.20), (.40, -.05, 2.20), .022), '#c9a24a', .004)
        for q in (-1, 1):
            g.of('cloth').dab(E(F(q*.29, .28, 1.56), (.062, .08, .062)), '#a8382c', .004)
    g.of('wood')
    for j in range(4):                                           # 몸에 새긴 글자
        h = .98-.22*j
        for a, b in (((-.10, .05), (.10, .05)), ((0, .08), (0, -.07)), ((-.08, -.03), (.08, -.03)))[:3 if j % 2 else 2]:
            g.dab(K(F(a[0], .335, h+a[1]), F(b[0], .335, h+b[1]), .016), '#241a16', .003)
    g.fx = [lambda v, t, p: np.clip(t*(.84+.32*fuzz(v[:, 0]*7+v[:, 1]*5, v[:, 2]*.9, 2.2, 5, 3))[:, None], 0, 1)]
    put(g.bake(.0185/max(.6, min(1.2, s))), x, y, z, 0, s)


# ------------------------------------------------------------------ 배와 기차, 항구
def turtleship(x, y, z, s=1.0, rz=0.0):
    """쇠못을 박은 거북선. 용머리에서 연기를 뿜는다."""
    n = Net(4)
    goods.hull(n, 1.62, .62, .52, '#6f4a30', '#7f573a', .20, .86, 3.6, .20, None, '#5d3c2a', True, 'wood')
    n.box((0, 0, .64), (1.36, .70, .03), '#7f573a', 'wood', .008)
    for q in (-1, 1):
        for i in range(13):
            n.box((-1.20+.20*i, q*.70, .82), (.092, .018, .17), OAK3[i % 3], 'wood', .005)
        for i in range(6):
            u = -1.0+.40*i
            n.box((u, q*.716, .82), (.055, .008, .055), '#1c1512', 'wood', .003)
            n.rods([(u, q*.70, .82)], [(u, q*.88, .82)], .034, '#3a3e42', 'iron', 10)
        P = np.array([(-1.05+.30*i, q*.58, .52) for i in range(8)])
        n.rods(P, P+[-.14, q*.66, -.58], .020, '#a5774f', 'wood', 5)
        for p in P:
            n.box(p+[-.15, q*.70, -.61], (.05, .06, .013), '#a5774f', 'wood', .004)
    U, A = np.meshgrid(LIN(-1, 1, 61), LIN(0, pi, 41), indexing='ij')
    w = (1-np.abs(U)**4.5)**.5
    G = np.stack([1.38*U, -.72*w*np.cos(A)*(.92+.08*w), .98+.52*np.sin(A)**.9*w], -1)
    r = np.floor((A/pi)*9)
    p = (U*9+.5*(r % 2)) % 1-.5
    v = (A/pi*9)-r-.5
    hexed = np.maximum(np.abs(p)*1.05, np.abs(v)) > .43
    c = blend('#4f6a5c', '#6f8a74', fuzz(U*5, A*4, 1.6, 4, 3))*np.where(hexed, .55, 1)[..., None]
    n.grid(G, np.clip(c, 0, 1), 'iron', flip=True)
    n.box((0, 0, .99), (1.38, .73, .025), '#5d3c2a', 'wood', .008)
    S_ = []
    for i in range(-5, 6):
        for j in range(1, 8):
            u, b = (i+.5*(j % 2))/6.4, pi*j/8
            if abs(u) < .90 and abs(b-pi/2) > .12:
                k = (1-abs(u)**4.5)**.5
                S_.append(((1.38*u, -.72*k*math.cos(b), .98+.52*math.sin(b)**.9*k), (0, -math.cos(b)*.8, .9*math.sin(b)+.25)))
    A_ = np.array([a for a, _ in S_])
    n.rods(A_, A_+nrm(np.array([b for _, b in S_]))*.16, .020, '#c9ccc8', 'iron', 5, part=n.p+1, r2=.002)
    n.p += 1
    n.rods([(-.35, 0, 1.4)], [(-.35, 0, 2.65)], .034, '#6a4a32', 'wood', 8)
    U, V = np.meshgrid(LIN(-1, 1, 11), LIN(0, 1, 13), indexing='ij')
    sl = np.clip(lin('#cbb894')*(1-.18*((V*5) % 1 < .1))[..., None], 0, 1)
    G = np.stack([-.35+U*.46, -.10*(1-U**2*.7)*np.sin(pi*(V*.9+.05))-.03, 1.62+.92*V], -1)
    n.grid(G, sl, 'cloth')
    n.grid(G+[0, .012, 0], sl*.8, 'cloth', part=n.p, flip=True)
    a = n.bake()
    g = C(.03, .004, 5).of('wood')                               # 용머리는 +X
    k = '#4a7a58'
    g.add(bend([(1.24, 0, .92), (1.60, 0, 1.08), (1.80, 0, 1.40)], [.19, .165, .15], 6), k)
    g.add(E((1.92, 0, 1.52), (.24, .17, .16)), k, .05)
    g.add(E((2.16, 0, 1.47), (.17, .125, .080)), k, .04)
    g.add(E((2.12, 0, 1.345), (.15, .10, .040)), k, .02)
    g.dab(E((2.17, 0, 1.40), (.16, .105, .030)), '#7a2a20', .004)
    for q in (-1, 1):
        g.of('bead').add(E((1.98, q*.125, 1.62), (.050, .035, .050)), '#e8dcc0', .004)
        g.dab(E((2.0, q*.150, 1.625), (.024, .020, .026)), '#140e0c', .002)
        g.of('bead').add(bend([(1.86, q*.10, 1.64), (1.68, q*.18, 1.86), (1.52, q*.17, 1.98)], [.036, .028, .008], 5), '#d8c08a', .006)
        g.of('gold').add(bend([(2.26, q*.08, 1.47), (2.42, q*.20, 1.55), (2.46, q*.26, 1.38)], [.016, .013, .005], 5), '#c9a24a', .003)
        g.of('wood').add(E((2.27, q*.05, 1.535), (.036, .030, .030)), k, .01)
        for i in range(3):
            g.of('hair').add(bend([(1.80-.05*i, q*.12, 1.58-.10*i), (1.62-.06*i, q*.22, 1.58-.14*i), (1.50-.06*i, q*.20, 1.48-.16*i)], [.045, .036, .008], 5), '#a8442c', .01)
    g.of('wood').add(bend([(-1.40, 0, .92), (-1.72, 0, 1.06), (-1.82, 0, 1.36), (-1.72, 0, 1.52)], [.15, .10, .065, .02], 6), k, .02)
    b = g.bake(.020)
    for o in (a, b):
        put(o, x, y, z, rz, s*.98)
    c, q = math.cos(rz), math.sin(rz)
    steam(x+2.42*s*c, y+2.42*s*q, z+1.40*s, .42*s, 1, 3)


def admiral(x, y, z, s=1.0, rz=0.0, coat='#3d61a6'):
    """투구 쓰고 큰 칼을 짚은 장군."""
    n = Net(2)
    n.rods([(0, 0, 0)], [(0, 0, .10)], .62, '#a9a297', 'granite', 40)
    n.rods([(0, 0, .10)], [(0, 0, .16)], .54, '#b9b2a6', 'granite', 40)
    put(n.bake(), x, y, z, 0, s)
    char(x, y, z+.16*s, 1.45*s, rz, '#4a4038', 'helmet', None, ((-.07, -.52, .92), (.07, -.54, .96)), belt='#3a2420', pants='#4a4038', vest=coat, beard='#2a2220',
         extra=[(K((0, -.56, .98), (0, -.56, 1.22), .040), '#5a3a28', .004), (B((0, -.56, .93), (.12, .035, .024), .01), '#c9962e', .003), (B((0, -.56, .46), (.038, .013, .46), .008), '#b8bcc0', .003)])


def train(P, c='#fbfaf6', band='#3f6fc4', s=1.0, z=.35, nose=True, rail=True):
    """날렵한 고속열차. P는 꼬리에서 머리까지 (x, y)."""
    P = [np.array(p, float) for p in P]
    L = float(np.linalg.norm(P[-1]-P[0]))
    d = (P[-1]-P[0])/L
    a = math.atan2(d[1], d[0])
    n = Net(3)
    if rail:
        m = int((L+1.3)/.26)
        g = n.r
        n.boxes([(-.3+.26*i, 0, z-.17) for i in range(m)], [(.085, .62*s, .045)]*m, [tuple(np.clip(lin('#7a6450')*g.uniform(.8, 1.15), 0, 1)) for _ in range(m)], 'wood', .01)
        for v in (-.40*s, .40*s):
            n.box((L/2+.3, v, z-.10), (L/2+.75, .022, .035), '#8d9599', 'iron', .006)
    H_, W_ = .60*s, .60*s
    k = 9
    prof = []
    x0 = 0
    ln = 1.9*s if nose else 0
    for u in LIN(0, L-ln, 6):
        prof.append((u, W_, 0, 2*H_))
    if nose:
        for t in LIN(.08, 1, 14):
            q = 1-t
            prof.append((L-ln+ln*t+.2*s*t, W_*(1-t**2.6)**.5+.03, .06*s*t, .34*s+(2*H_-.34*s)*(q**.85)+.02))
    Q, Cc = [], []
    base_, b0 = lin(tame(c, .5, .92)), lin(tame(band, .9, .72))
    for u, w, lo, hi in prof:
        q = rrect(w, max(.04, (hi-lo)/2), .46, 9)
        zz = q[:, 1]+(lo+hi)/2
        Q.append(np.stack([np.full(len(q), u), q[:, 0], z+zz], 1))
        t = (zz-lo)/max(.05, hi-lo)
        col = np.where((t < .20)[:, None], lin('#5a6064'), np.where(((t > .24) & (t < .40))[:, None], b0, base_))
        Cc.append(np.concatenate([col, col[:1]]))
    loft(n, Q, np.stack(Cc), 'glaze')
    top = z+2*H_
    m = int((L-ln-.4*s)/(.42*s))
    for i in range(m):                                           # 창
        for q in (-1, 1):
            n.box((.42*s+.42*s*i, q*W_*.998, z+H_*1.24), (.155*s, .010, .135*s), WINDOW, 'glass', .004)
    for i in range(max(1, m//5)):
        for q in (-1, 1):
            n.box((.42*s*(1.5+5*i), q*W_*1.004, z+H_*.98), (.13*s, .008, .50*s), mul(base_, .86), 'glaze', .004)
    if nose:
        t = LIN(.20, .50, 6)
        for q in (-1, 1):
            U = []
            for v in t:
                w = W_*(1-v**2.6)**.5+.03
                hi = .34*s+(2*H_-.34*s)*((1-v)**.85)+.02
                U.append([(L-ln+ln*v+.2*s*v, q*w*e, z+hi-.012*s-abs(e)**6*.10*s) for e in (.02, .40, .66)])
            n.grid(np.array(U)+[.0, 0, .024], '#26303a', 'glass', flip=q < 0)
            n.ball((L+.02*s, q*W_*.52, z+.30*s), (.05*s, .075*s, .035*s), '#f2ecd0', 'glow', 9)
    for u in (.6*s, L*.55):
        n.box((u, 0, top+.03), (.30*s, .20*s, .035), '#8d9193', 'iron', .01)
    wh = [u for u in LIN(.45*s, L-ln-.1*s, max(2, int(L/1.2)))]
    for u in wh:
        for q in (-1, 1):
            n.rods([(u, q*W_*.70, z-.02)], [(u, q*W_*.86, z-.02)], .13*s, '#3a3e42', 'iron', 16)
    o = n.bake()
    put(o, P[0][0], P[0][1], 0, a)


WINDOW = '#3f5a68'


def platform(y=2.4, roof=('#4f9fb0', '#fff3dc'), clock=True, z=.15):
    """지붕을 인 승강장."""
    n = Net(3)
    n.box((0, y, z+.25), (4.0, .75, .25), '#b0a99c', 'plaster', .015)
    n.box((0, y-.66, z+.505), (4.0, .055, .008), '#d8b43a', 'glaze', .002)
    n.boxes([(-3.8+.4*i, y+.08, z+.503) for i in range(20)], [(.19, .60, .005)]*20, ['#a39c90', '#aea79b'], 'pave', .003)
    k = '#4a565c'
    for x in (-3.2, -1.07, 1.07, 3.2):
        n.rods([(x, y+.2, z+.5)], [(x, y+.2, z+2.62)], .055, k, 'iron', 10)
        n.rods([(x, y+.2, z+2.2), (x, y+.2, z+2.2)], [(x, y-.85, z+2.60), (x, y+1.0, z+2.62)], .030, k, 'iron', 7)
    a, b = tame(roof[0], .75, .74), tame(roof[1], .5, .90)
    m = 24
    for i in range(m):
        U, V = np.meshgrid(LIN(-4+8*i/m, -4+8*(i+1)/m, 2), LIN(0, 1, 9), indexing='ij')
        n.grid(np.stack([U, y-1.1+2.3*V, z+2.58+.36*np.sin(V*pi)], -1), (a, b)[i % 2], 'glaze')
    e = LIN(-4, 4, 2)
    n.grid(np.stack([np.stack([e, np.full(2, y-1.1), np.full(2, z+2.58)], 1), np.stack([e, np.full(2, y-1.1), np.full(2, z+2.46)], 1)]), mul(a, .8), 'glaze')
    if clock:
        n.rods([(-2.4, y-.45, z+2.7)], [(-2.4, y-.45, z+2.0)], .018, k, 'iron', 6)
        n.rods([(-2.4, y-.38, z+1.72)], [(-2.4, y-.52, z+1.72)], .32, k, 'iron', 32)

        def dial(u, v):
            q, t = np.hypot(u, v), np.arctan2(u, v) % (2*pi)
            c = pick((q > .74) & (q < .94) & (np.abs((t/(2*pi)*12+.5) % 1-.5) < .07), '#26221c', '#ece8de')
            for th, L_, w in ((5.3, .50, .06), (1.0, .76, .045)):
                p, o = u*math.sin(th)+v*math.cos(th), u*math.cos(th)-v*math.sin(th)
                c = pick((np.abs(o) < w) & (p > -.1) & (p < L_), '#17181a', c)
            return c
        face(n, (-2.4, y-.525, z+1.72), .28, dial, 'glaze', 'y', 0, 48, 21)
    n.bake()


def luggage(x, y, z, s=1.0):
    """여행 가방 둘."""
    n = Net(3)
    for u, c, w, h in ((0, '#a83c2e', .34, .42), (.62, '#2f5f86', .26, .32)):
        n.box((u, 0, h+.06), (w, .18, h), c, 'glaze', .05)
        for k in range(5):
            n.box((u-w*.72+w*.36*k, -.183, h+.06), (.012, .006, h*.82), mul(c, .78), 'glaze', .003)
        for k in (-1, 1):
            n.rods([(u+k*w*.4, .10, 2*h+.05)], [(u+k*w*.4, .10, 2*h+.34)], .012, '#8d9193', 'iron', 5)
            n.rods([(u+k*w*.7-.03, 0, .045)], [(u+k*w*.7+.03, 0, .045)], .045, '#26282b', 'hair', 10)
        n.rods([(u-w*.42, .10, 2*h+.34)], [(u+w*.42, .10, 2*h+.34)], .018, '#26282b', 'glaze', 7)
        n.tube([(u-.10, -.02, 2*h+.05), (u-.08, -.02, 2*h+.12), (u+.08, -.02, 2*h+.12), (u+.10, -.02, 2*h+.05)], .016, '#26282b', 'glaze', 6)
    put(n.bake(), x, y, z, 0, s)


def loco(x, y, z, s=1.0, rz=0.0, c='#3a3a4a', cars=('#4fa86a',)):
    """왼쪽으로 달리는 증기 기관차와 객차."""
    zoo.s_loco(x, y, z, .92*s, rz, c)
    n = Net(3)
    for i, k in enumerate(cars):
        u, q = 2.25+2.05*i, tame(k, .80, .68)
        n.box((u, 0, .74), (.92, .34, .36), q, 'glaze', .02)
        n.box((u, 0, .36), (.94, .30, .04), '#2f3438', 'iron', .008)
        n.box((u, 0, .52), (.925, .345, .022), '#d8c08a', 'gold', .004)
        t = LIN(0, pi, 13)
        U, T = np.meshgrid(LIN(u-.98, u+.98, 3), t, indexing='ij')
        n.grid(np.stack([U, -.40*np.cos(T), 1.10+.14*np.sin(T)], -1), '#3a3e42', 'iron', flip=True)
        for v in (-1, 1):
            for j in range(4):
                goods.window(n, u-.66+.44*j, v*.342, .88, .15, .13, '#e8c67a', '#e8e0cc', 0, True, False) if v < 0 else None
            for j in (-.60, .60):
                goods.wheel(n, (u+j, v*.28, .16), .14, .022, '#2f3438', 8, '#8d9193', 'iron')
        n.rods([(u-1.10, 0, .38)], [(u-.92, 0, .38)], .025, '#2f3438', 'iron', 6)
    put(n.bake(), x, y, z, rz, s)


def boxes_(x, y, z, nx, ny, H_, seed=2, w=.62, d=.30, h=.29):
    """골이 진 컨테이너 더미."""
    n = Net(seed)
    r = random.Random(seed)
    cs = ('#a8402c', '#2f6078', '#c08a2a', '#4a7048', '#c9c2b4', '#8a4a34')
    for i in range(nx):
        for j in range(ny):
            for k in range(H_ if isinstance(H_, int) else 2):
                if k and r.random() < .22:
                    break
                c = np.array((x+(i-(nx-1)/2)*(2*w+.05), y+(j-(ny-1)/2)*(2*d+.05), z+h*(2*k+1)))
                q = cs[r.randrange(6)]
                n.box(c, (w-.01, d-.01, h-.006), q, 'iron', .012)
                m = int(w*2/.075)
                n.boxes([c+(-w+.06+(2*w-.12)*t/(m-1), -d+.004, 0) for t in range(m)], [(.014, .012, h*.80)]*m, [mul(q, .82)], 'iron', .003, part=n.p+1)
                n.p += 1
                m = int(d*2/.075)
                n.boxes([c+(w-.004, -d+.06+(2*d-.12)*t/(m-1), 0) for t in range(m)], [(.012, .014, h*.80)]*m, [mul(q, .82)], 'iron', .003, part=n.p+1)
                n.p += 1
    n.bake()


def portcrane(x, y, z, H_, c='#f0722c', s=1.0, reach=3.2):
    """항구의 갠트리 크레인."""
    n = Net(3)
    q = tame(c, .88, .74)
    leg = [(-.62, -.5), (.62, -.5), (-.62, .5), (.62, .5)]
    A = np.array([(u, v, 0) for u, v in leg])
    n.rods(A, A*[.86, 1, 1]+[0, 0, H_], .062, q, 'iron', 8)
    for u in (-1, 1):
        for h in (.34, .70):
            n.rods([(u*.62*(1-.14*h), -.5, H_*h)], [(u*.62*(1-.14*h), .5, H_*h)], .036, q, 'iron', 7)
        n.rods([(u*.62, -.5, .05*H_)], [(u*.62*.95, .5, H_*.34)], .024, q, 'iron', 6)
    for v in (-.5, .5):
        n.rods([(-.60, v, H_*.34)], [(.60, v, H_*.34)], .042, q, 'iron', 7)
        n.rods([(-.62, v, .06)], [(.62, v, .06)], .055, '#4a4f53', 'iron', 7)
        for u in (-.62, .62):
            n.rods([(u, v-.10, .06)], [(u, v+.10, .06)], .075, '#2f3438', 'iron', 12)
    for v in (-.18, .18):                                        # 팔
        for h in (0, .20):
            n.rods([(-reach, v, H_+.06+h)], [(1.35, v, H_+.06+h)], .030, q, 'iron', 6)
        m = int((reach+1.35)/.26)
        t = LIN(-reach, 1.35, m+1)
        n.rods([(a, v, H_+.06) for a in t[:-1]], [(b, v, H_+.26) for b in t[1:]], .013, q, 'iron', 4)
    for a in LIN(-reach, 1.35, 12):
        n.rods([(a, -.18, H_+.06)], [(a, .18, H_+.06)], .016, q, 'iron', 4)
    n.rods([(-.30, 0, H_+.2), (.45, 0, H_+.2)], [(0, 0, H_+1.10), (0, 0, H_+1.10)], .042, q, 'iron', 7)
    for a in (-reach*.95, -reach*.55, 1.25):
        n.rods([(0, 0, H_+1.08)], [(a, 0, H_+.28)], .012, '#3a3e42', 'iron', 4)
    n.box((.95, 0, H_+.40), (.30, .24, .16), '#d8d2c6', 'glaze', .015)
    n.box((-reach*.60, 0, H_-.08), (.15, .14, .12), '#d8d2c6', 'glaze', .015)
    n.box((-reach*.60, -.142, H_-.07), (.11, .004, .07), WINDOW, 'glass', .002)
    for u in (-.10, .10):
        n.rods([(-reach*.60+u, 0, H_-.18)], [(-reach*.60+u, 0, H_*.60)], .007, '#2a2624', 'iron', 4)
    n.box((-reach*.60, 0, H_*.58), (.30, .14, .035), '#d8b43a', 'iron', .006)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 바위와 성벽
def column_rocks(x, y, z, n, rows, step=.52, seed=1, h=lambda i, j: 1.0, cols=('#6f6a74', '#827b82', '#5f5b68')):
    """육각 기둥 바위(주상절리)."""
    q = Net(seed)
    r = q.r
    cs = [tuple(np.clip(lin(tame(c, .45, .80)), 0, 1)) for c in cols]
    k = max(1, int(round(step/.26)))
    st = step/k
    for j in range(rows*k):
        for i in range(n*k):
            px = x+(i-(n*k-1)/2)*st+(j % 2)*st/2
            py = y+j*st*.86
            T = h((i-(n*k-1)/2)/k, j//k)*r.uniform(.82, 1.12)
            if T < .1:
                continue
            a = np.arange(7)*pi/3+pi/6
            R_ = st*.565*r.uniform(.94, 1.02)
            v = np.stack([px+R_*np.cos(a), py+R_*np.sin(a)], 1)
            c = lin(cs[r.integers(len(cs))])*r.uniform(.82, 1.16)
            hh = np.arange(0, 1.001, min(1, .34/T))
            hh[-1] = 1
            for e in range(6):
                nn = np.array((math.cos(e*pi/3+pi/3), math.sin(e*pi/3+pi/3), 0))
                V = np.stack([np.concatenate([v[[e, e+1]], np.full((2, 1), z+T*u)], 1) for u in hh])
                cc = np.stack([np.stack([c*(.82+.26*r.uniform())]*2) for _ in hh])
                m = len(hh)
                idx = np.arange(m*2).reshape(m, 2)
                F = np.concatenate([np.stack([idx[:-1, 0], idx[:-1, 1], idx[1:, 1]], 1), np.stack([idx[:-1, 0], idx[1:, 1], idx[1:, 0]], 1)])
                q.raw(V, np.broadcast_to(nn, (m*2, 3)), F, np.clip(cc.reshape(-1, 3), 0, 1), 'stone', part=q.p+1 if e == 0 else q.p)
            V = np.concatenate([[[px, py, z+T+.01]], np.concatenate([v[:6], np.full((6, 1), z+T)], 1)])
            q.raw(V, np.broadcast_to((0, 0, 1), V.shape), [[0, a_+1, (a_+1) % 6+1] for a_ in range(6)], np.clip(c*1.30, 0, 1), 'stone', part=q.p)
    q.bake()


def wallway(P, z, h, d=.55, seed=2, teeth=True, cols=('#c4b49e', '#b0a08c', '#d5c7b2', '#a29280'), row=.46, step=.60):
    """굽이도는 성벽. P는 벽 가운데를 지나는 점들이고 나아가는 쪽의 오른편이 바깥이다. z에 땅 높이 함수를 주면 언덕을 타고 오른다."""
    base_ = z if callable(z) else lambda x, y: z
    n = Net(seed)
    r = n.r
    q = rock_cols(cols)
    P = np.array(P, float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    m = max(2, int(round(L[-1]/.30)))
    at_ = lambda u: np.array([np.interp(u, L, P[:, k]) for k in (0, 1)])

    def on_(u):
        a, b = at_(max(0, u-.12)), at_(min(L[-1], u+.12))
        t = math.atan2(*(b-a)[::-1])
        return at_(u), t, np.array((math.sin(t), -math.cos(t)))
    w = L[-1]/m
    C_, H_, T_, A_ = [], [], [], []
    k = max(1, int(round(h/.17)))
    for i in range(m):
        c, t, e = on_((i+.5)*w)
        zz = base_(*c)
        n.box((*c, zz+h/2-.1), (w/2+.05, d-.05, h/2+.1), q[1], 'stone', .01, rz=t, part=1)
        n.box((*c, zz+h+.01), (w/2+.05, d, .028), '#a89a84', 'stone', .008, rz=t, part=1)
        for f in (1, -1):
            if f*(e[0]*.25-e[1]) > .02:
                for j in range(k):
                    u = (i+.5+(.25 if j % 2 else -.25))*w
                    c2, t2, e2 = on_(u)
                    p = c2+f*e2*(d-.02)
                    C_.append((*p, base_(*c2)+h*(j+.5)/k)); H_.append((w*.49, .045, h/k*.47)); T_.append(tuple(np.clip(lin(q[r.integers(4)])*r.uniform(.82, 1.12), 0, 1))); A_.append(t2)
    n.p = 1
    if C_:
        n.boxes(C_, H_, T_, 'stone', .018, rz=A_)
    if teeth:
        g = max(2, int(round(L[-1]/.62)))
        for i in range(g):
            c, t, e = on_((i+.5)*L[-1]/g)
            zz = base_(*c)
            o = c+e*(d-.10)
            n.box((*o, zz+h+.17), (L[-1]/g*.43, .085, .15), q[(i*2+1) % 4], 'stone', .02, rz=t)
            n.box((*o, zz+h+.335), (L[-1]/g*.455, .115, .022), q[0], 'stone', .008, rz=t)
            n.box((*(o+e*.080), zz+h+.17), (.026, .014, .036), '#1f1a17', 'stone', .003, rz=t)
    return n.bake()


def cliff(x, y, z, w=3.3, h=5.6, seed=4, cols=('#bda68e', '#a8937f', '#cdb79d', '#9c8775'), roof=True, moss='#7fae52'):
    """켜켜이 갈라진 바위 벼랑. roof면 앞으로 내민 처마바위를 얹는다."""
    rr = random.Random(seed)
    q = rock_cols(cols)
    g = C(.03, 0, seed)
    m = max(5, int(w*2.6))
    for i in range(m):
        u = -1+2*i/(m-1)
        top = h*(1-.34*abs(u)**2.2)*rr.uniform(.90, 1.04)
        k = max(2, int(round(top/1.35)))
        for j in range(k):
            hh = top/k
            g.add(facet((x+u*w+rr.uniform(-.10, .10), y+rr.uniform(-.14, .22)+.35*abs(u), z+hh*(j+.5)), (w/m*rr.uniform(1.25, 1.6), .80*rr.uniform(.85, 1.1), hh*.62), seed*17+i*7+j, 13), q[(i+j*2) % len(q)], .02)
    if roof:
        g.add(facet((x+.1, y-.28, z+h-.02), (w*.78, .92, .34), seed+91, 15), q[2 % len(q)], .03)
        g.add(facet((x-.5, y+.1, z+h+.34), (w*.46, .70, .30), seed+97, 14), q[0], .03)
    g.fx = [moss_(q, moss)] if moss else []
    g.bake(.042, STONE_(), edge=.05, warp=crackle(.060, 1.5, seed, .30))
    if moss:                                                     # 벼랑 위 소나무
        from craft import pines
        pines([(x+u*w, y-.1, z+h*(1-.30*u*u)+(.46 if roof else -.05), .55+.12*abs(u)) for u in (-.42, .30, .60)], seed)


def strata(x, y, z, w, d, rows, seed=1, cols=('#c9704a', '#dd8d64', '#b05a3e', '#e8a67c'), h=.62, lean=0.0, top=None):
    """가로결이 겹겹인 퇴적암 절벽."""
    rr = random.Random(seed)
    q = rock_cols(cols)
    g = C(.02, 0, seed)
    m = max(2, int(w/.42))
    for j in range(rows):
        for i in range(m):
            u = -1+2*(i+.5)/m
            lim = top(u) if top else rows
            if j >= lim:
                continue
            g.add(facet((x+u*w+rr.uniform(-.05, .05)+lean*j*h*.3, y+rr.uniform(-.08, .08), z+h*(j+.5)), (w/m*1.35, d*rr.uniform(.90, 1.08), h*.60), seed*13+i*5+j*3, 12, .08), q[j % len(q)], .02)

    def band(v, t, p):
        k = np.sin((v[:, 2]+.05*np.sin(v[:, 0]*2.2+v[:, 1]))*26+2*fuzz(v[:, 0], v[:, 2], 1.5, 3, 2))
        return np.clip(t*(.92+.16*(k > .2))[:, None], 0, 1)
    g.fx = [band]
    g.bake(.036, STONE_(), edge=.04, warp=crackle(.040, 2.0, seed, 2.2))


def cavern(x, y, z, w=2.6, h=3.4, seed=3, cols=('#a8968a', '#bdaa9a', '#958377'), moss='#7fae52', mouth=(1.25, 1.55), dark='#3a2c34', lit='#e8a04a', d=1.9):
    """검은 입을 벌린 바위 동굴. 앞으로 비스듬히 누운 바위 얼굴에 굴이 뚫려 있고 안쪽은 불빛으로 물든다."""
    q = rock_cols(cols)
    g, r = C(.05, 0, seed), random.Random(seed)
    g.add(E((x, y, z), (w*.88, d*.86, h*.88)), q[0], .08)
    for i in range(int(30*max(1, w*h/8.8))):                     # 큰 굴은 바위도 그만큼 많이 쌓는다
        a, b = r.uniform(0, pi), r.uniform(.10, 1.0)
        c = (x+math.cos(a)*w*.86, y-math.sin(a)*d*.80*(1-.6*b)+.5*b, z+h*.86*b*(1-.35*abs(math.cos(a))))
        g.add(facet(c, (r.uniform(.42, .74), r.uniform(.4, .68), r.uniform(.40, .70)), seed*31+i, 12), q[i % len(q)], .05)
    g.cut(E((x, y-d*.92, z+h*.24), (mouth[0], 1.25, mouth[1])), mul(dark, .55), .04)
    g.dab(E((x, y-d*.30, z+.15), (mouth[0]*.60, .60, mouth[1]*.42)), lit, .30)
    g.fx = [moss_(q, moss)] if moss else []
    g.bake(.044, STONE_(), edge=.04, warp=crackle(.055, 1.7, seed))
    n = Net(seed)
    k = n.r
    for i in range(9):                                           # 천장에 매달린 종유석
        u = k.uniform(-.80, .80)
        t = z+h*.24+mouth[1]*math.sqrt(max(0, 1-u*u))*.96
        n.rods([(x+u*mouth[0], y-d*1.0+k.uniform(0, .35), t)], [(x+u*mouth[0], y-d*1.0+k.uniform(0, .35), t-k.uniform(.18, .46))], k.uniform(.05, .09), mul(q[1 % len(q)], .8), 'stone', 7, r2=.006)
    n.bake()


def plinth(x, y, z=.1, r=1.4, h=.42, cols=('#c6b7a4', '#e0d3c0')):
    """두 단 돌받침."""
    n = Net(4)
    a, b = tame(cols[0], .5, .80), tame(cols[1], .5, .84)
    f = lambda c: (lambda A, T, G: np.clip(lin(c)*(.90+.20*fuzz(A*5, G[..., 2]*7, 1.6, 4, 3))[..., None]*np.where(np.abs((A/(2*pi)*12) % 1-.5) > .485, .62, 1)[..., None], 0, 1))
    lathe(n, [(r, 0), (r, h*.40), (r*.985, h*.45), (r*.80, h*.46)], f(a), 'granite', (x, y, z), 72, sub=3)
    lathe(n, [(r*.80, h*.44), (r*.80, h*.95), (r*.785, h), (.02, h)], f(b), 'granite', (x, y, z), 72, sub=3)
    n.bake()


# ------------------------------------------------------------------ 가재도구와 음식
def openbook(x, y, z, s=1.0, rz=0.0, cover='#3f8f5a', right='#fff6e0', lines=True, tilt=.0):
    """활짝 펼친 두툼한 책. 오른쪽 면은 빛깔을 바꾸거나 그 위에 다른 것을 올릴 수 있다."""
    W, D = 1.55, 1.05
    n = Net(3)
    cv = tame(cover, .8, .56)
    top = lambda u: .22+.34*np.sqrt(np.clip(u, 0, 1))*(1-.50*np.clip(u, 0, 1))
    u = LIN(0, 1, 41)
    U, V = np.meshgrid(u, LIN(-1, 1, 45), indexing='ij')
    for q in (-1, 1):
        G = np.stack([q*(W+.10)*U, (D+.09)*V, top(U)-.235], -1)
        n.grid(G, cv, 'cloth', flip=q < 0)
        n.grid(np.stack([G[-1], G[-1]-[0, 0, .05]]), mul(cv, .8), 'cloth', flip=q > 0)
        n.grid(np.stack([G[:, 0], G[:, 0]-[0, 0, .05]]), mul(cv, .8), 'cloth', flip=q > 0)
        G = np.stack([q*W*U, D*V, top(U)], -1)
        pg = lin('#ece2ca') if q < 0 or right == '#fff6e0' else lin(tame(right, .8, .82))
        c = np.broadcast_to(pg, (*U.shape, 3))*(1-.42*np.exp(-U/.035))[..., None]*(.96+.06*fuzz(U*3, V*3, 1.5, 4, 2))[..., None]
        if lines and (q < 0 or right == '#fff6e0'):
            r = np.floor((V+1)*9)
            ln = (np.abs(((V+1)*9) % 1-.5) < .17) & (np.abs(V) < .84) & (U > .12) & (U < .90-.25*((r*7) % 5 == 2))
            c = pick(ln & (fuzz(U*32, r*3.1, 1.0, 5+q, 1) > .22), '#4a4038', c)
        n.grid(G, np.clip(c, 0, 1), 'cloth', flip=q < 0)
        e = np.stack([G[:, 0], G[:, 0]-[0, 0, .20]])
        lay = lambda m: np.stack([np.broadcast_to(lin('#d8ccb0'), (m, 3)), np.broadcast_to(lin('#bfae8c'), (m, 3))])
        n.grid(e, lay(41), 'cloth', flip=q > 0)
        n.grid(np.stack([G[-1], G[-1]-[0, 0, .20]]), lay(45), 'cloth', flip=q > 0)
        for k in range(1, 5):
            n.tube(G[:, 0]-[0, .004, .042*k], .005, '#a8987a', 'cloth', 4, part=n.p)
    put(n.bake(), x, y, z, rz, s)


def tray(x, y, z, s=1.0, rz=0.0, c='#c98a4e', items=('#e0483a', '#ffc93d', '#4fa85a'), n=8, r=.15):
    """물건을 담은 나무 궤짝."""
    q = Net(3)
    k = tame(c, .7, .66)
    for v in (-.40, .40):
        for h in (.08, .20):
            q.box((0, v, h), (.56, .016, .050), tuple(np.clip(lin(k)*(1 if h < .1 else 1.12), 0, 1)), 'wood', .005)
    for u in (-.56, .56):
        for h in (.08, .20):
            q.box((u, 0, h), (.016, .40, .050), k, 'wood', .005)
        for v in (-.38, .38):
            q.box((u*.96, v*.96, .14), (.028, .028, .14), mul(k, .8), 'wood', .005)
    q.box((0, 0, .05), (.55, .39, .02), mul(k, .7), 'wood', .004)
    g = q.r
    cs = [tuple(tame(v, .86, .82)) for v in items]
    m = max(1, len(cs))
    k_ = r*.62
    for i in range(6):
        for j in range(4):
            for l in range(2 if (i+j) % 2 else 1):
                p = (-.45+.18*i+g.uniform(-.02, .02), -.29+.19*j+g.uniform(-.02, .02), .16+k_*.7+k_*1.0*l)
                q.ball(p, k_*g.uniform(.88, 1.1), tuple(np.clip(lin(cs[(i*m//6) % m])*g.uniform(.80, 1.12), 0, 1)), 'glaze', 9)
    put(q.bake(), x, y, z, rz, s)


def podium(z, x=0, y=1.6, w=2.3, d=1.1, h=.42, c='#c98a55', lip='#e0483a'):
    """나무 무대. 윗면의 높이를 돌려준다."""
    b = z(x, y)
    n = Net(3)
    k = tame(c, .65, .66)
    g = n.r
    m = max(6, int(w*2/.17))
    n.boxes([(x-w+2*w*(i+.5)/m, y, b+h-.03) for i in range(m)], [(w/m*.97, d, .032)]*m, [tuple(np.clip(lin(k)*g.uniform(.84, 1.14), 0, 1)) for _ in range(m)], 'wood', .006)
    n.box((x, y, b+h/2-.04), (w*.985, d*.97, h/2-.02), '#4a3424', 'wood', .006)
    if lip:
        q = cloth_(lip)
        u = LIN(-w*.985, w*.985, max(40, int(w*60)))
        f = np.sin(u*17)*.018
        G = np.stack([np.stack([x+u, y-d+.005+f*(i > 0)-.012*i, np.full(len(u), b+h-.05-(h-.08)*i)], 1) for i in (0, .5, 1)])
        n.grid(G, np.clip(lin(q)*(1+.35*np.cos(u*17))[None, :, None], 0, 1), 'cloth', flip=True)
    n.bake()
    return b+h


def jar(n, x, y, z, s, c, lid=True, r=.335, h=.62):
    """옹기 하나. s는 옛 장독의 크기."""
    k = lin(c)

    def glazed(A, T, G):
        v = blend(tuple(k*.72), tuple(np.clip(k*1.22, 0, 1)), np.clip(fuzz(A*2+x, T*7+y, 1.4, 4, 3)*1.1-.1, 0, 1))
        w = np.abs(T-.62-.030*np.sin(A*7+x*9))
        return pick((w < .014) | (np.abs(T-.53) < .008), tuple(np.clip(k*1.7, 0, 1)), v)
    lathe(n, [(.17*s, 0), (.19*s, .02*s), (.29*s, .20*s), (r*s, .36*s), (.29*s, .52*s), (.21*s, h*s), (.225*s, (h+.02)*s)], glazed, 'glaze', (x, y, z), 32, sub=4)
    if lid:
        lathe(n, [(.255*s, (h+.01)*s), (.262*s, (h+.03)*s), (.20*s, (h+.07)*s), (.08*s, (h+.10)*s), (.06*s, (h+.13)*s), (.075*s, (h+.155)*s), (.003, (h+.17)*s)], glazed, 'glaze', (x, y, z), 28, sub=4)


def urns(pts, seed=1, c=('#a8603c', '#bb7548', '#935036')):
    """장독대의 옹기. (x, y, z, 크기)"""
    n = Net(seed)
    for i, (x, y, z, s) in enumerate(pts):
        jar(n, x, y, z, s, mixt(tame(c[(i*2+i//3) % len(c)], .8, .56), '#3f2014', .35))
    n.bake()


def saltjar(x, y, z, s=1.0, fill='#d8452f', top='#f4ead8', rz=0.0):
    """젓갈이 소복한 옹기 항아리."""
    n = Net(4)
    jar(n, 0, 0, 0, 2.75, '#5a2f1c', False, .36, .60)
    r = n.r
    c, t = tame(fill, .9, .74), tame(top, .6, .90)
    n.rods([(0, 0, 1.56)], [(0, 0, 1.64)], .56, mul(c, .8), 'glaze', 30)
    for i in range(70):
        a, q = r.uniform(0, 6.28), math.sqrt(r.uniform())*.50
        b = r.uniform(0, 6.28)
        p = np.array((q*math.cos(a), q*math.sin(a), 1.66+.14*(1-(q/.5)**2)))
        d = np.array((math.cos(b), math.sin(b), 0))*.075
        n.tube([p-d, p+(0, 0, .035), p+d], [.022, .032, .014], tuple(np.clip(lin(t if i % 3 else c)*r.uniform(.85, 1.12), 0, 1)), 'glaze', 6, part=n.p+1 if i % 8 == 0 else n.p)
    n.box((0, -.99, .92), (.30, .012, .22), '#e4d8bc', 'cloth', .006)
    for i in range(3):
        n.box((0, -1.004, 1.00-.08*i), (.20-.04*(i == 2), .003, .014), '#3a2c24', 'cloth', .001)
    put(n.bake(), x, y, z, rz, s)


def feast(x, y, z, s=1.0, rz=0.0):
    """음식을 차린 소반."""
    n = Net(4)
    lk = '#5a2418'
    n.box((0, 0, .32), (.95, .58, .035), lk, 'glaze', .012)
    n.boxes([(0, -.57, .37), (0, .57, .37), (-.94, 0, .37), (.94, 0, .37)], [(.95, .015, .03), (.95, .015, .03), (.015, .58, .03), (.015, .58, .03)], [lk], 'glaze', .005)
    for u in (-.80, .80):
        for v in (-.45, .45):
            n.tube([(u, v, .30), (u*1.03, v*1.03, .16), (u*.98, v*.98, 0)], [.045, .035, .050], lk, 'glaze', 8)
    w = '#e4dfd2'

    def dish(u, v, r, h=.10):
        lathe(n, [(r*.5, 0), (r*.55, .02), (r*.95, h), (r, h+.015), (r*.90, h), (r*.7, h*.6)], w, 'glaze', (u, v, .355), 26, sub=3)
    g = n.r
    dish(-.52, -.26, .20, .15)
    n.ball((-.52, -.26, .50), (.165, .165, .085), '#ece6d6', 'snow', 14)
    dish(-.04, -.28, .21, .13)
    n.rods([(-.04, -.28, .46)], [(-.04, -.28, .47)], .175, '#a8602c', 'glaze', 22)
    for i, (u, v, c, k) in enumerate(((-.60, .24, '#a83a24', 'r'), (-.14, .28, '#5f7f3a', 's'), (.34, .28, '#d8b45a', 'r'), (.74, .20, '#6a3a26', 's'))):
        dish(u, v, .17, .07)
        for j in range(16):
            a, q = g.uniform(0, 6.28), math.sqrt(g.uniform())*.11
            p = np.array((u+q*math.cos(a), v+q*math.sin(a), .43+.05*(1-q/.11)))
            col = tuple(np.clip(lin(c)*g.uniform(.8, 1.2), 0, 1))
            if k == 'r':
                n.ball(p, (.045, .035, .022), col, 'glaze', 6)
            else:
                b = g.uniform(0, 6.28)
                d = np.array((math.cos(b), math.sin(b), 0))*.07
                n.tube([p-d, p+(0, 0, .02), p+d], .012, col, 'glaze', 4, part=n.p+1 if j == 0 else n.p)
    lathe(n, [(.12, 0), (.24, .02), (.30, .05), (.27, .045), (.05, .02)], w, 'glaze', (.50, -.24, .355), 28, sub=3, sq=.7)
    t = LIN(0, 1, 15)
    n.tube(np.stack([.27+.46*t, np.full(15, -.24), .425+0*t], 1), .062*np.sin(np.clip(t*.88+.10, 0, 1)*pi)**.7+.004, np.clip(blend('#8a5a2c', '#c08a4a', fuzz(t*9, t*0, 1.5, 3, 2)), 0, 1), 'glaze', 9, oval=(1, .6))
    for v in (-.46, -.42):
        n.rods([(.20, v, .37)], [(.80, v, .37)], .010, '#c9a24a', 'gold', 5)
    put(n.bake(), x, y, z, rz, s)


def cauldron(x, y, z, s=1.0, soup='#e8702f', c='#4a4650', fire_=True):
    """아궁이에 얹은 큰 가마솥."""
    n = Net(4)
    r = n.r
    lathe(n, [(1.42, 0), (1.44, .06), (1.40, .80), (1.34, .94), (1.16, .96)], lambda A, T, G: np.clip(lin('#a07850')*(.80+.36*fuzz(A*5, G[..., 2]*5, 1.6, 4, 3))[..., None], 0, 1), 'soil', seg=64, sq=.80)
    C_, H_, T_, A_ = [], [], [], []
    for j in range(3):
        for i in range(17):
            a = 2*pi*(i+.5*(j % 2))/17
            if fire_ and abs(math.atan2(math.sin(a+pi/2), math.cos(a+pi/2))) < .42 and j < 2:
                continue
            C_.append((1.40*math.cos(a), 1.12*math.sin(a), .16+.27*j)); H_.append((.16, .06, .085)); T_.append(tuple(np.clip(lin(('#8f8478', '#a89c8f', '#776c62')[r.integers(3)])*r.uniform(.85, 1.1), 0, 1))); A_.append(a+pi/2)
    n.boxes(C_, H_, T_, 'stone', .035, rz=A_)
    lathe(n, [(.90, .74), (1.14, .96), (1.22, 1.16), (1.36, 1.20), (1.38, 1.24), (1.22, 1.30), (1.20, 1.36), (1.14, 1.36), (1.12, 1.24)], lambda A, T, G: blend('#1f1f21', '#34363a', fuzz(A*4, T*7, 1.6, 4, 3)), 'iron', seg=60)
    broth(n, tame(soup, .9, .74), 1.13, 1.27, '#e8b46a')
    g = n.r
    for i in range(16):
        a, q = g.uniform(0, 6.28), g.uniform(.1, .92)
        n.ball((q*math.cos(a), q*math.sin(a), 1.29), (g.uniform(.08, .15), g.uniform(.07, .12), .045), ('#d8c8a4', '#6f8a3c', '#a8442c', '#8a5a40')[i % 4], 'glaze', 9)
    n.rods([(.55, .25, 1.30)], [(1.10, .70, 2.05)], .034, '#8a5f3a', 'wood', 7)
    if fire_:
        n.box((0, -1.10, .30), (.42, .06, .30), '#17110e', 'soil', .02)
        for i in range(4):
            n.rods([(-.26+.17*i, -1.52, .06)], [(-.14+.10*i, -1.02, .16)], .050, ('#6b4c38', '#5a4030')[i % 2], 'wood', 8)
    o = n.bake()
    put(o, x, y, z, 0, s)
    if fire_:
        n = Net(5)
        for i, (u, h) in enumerate(((-.20, .42), (0, .56), (.20, .40))):
            flame(n, (u, -1.16, .08), h, .13, i+2)
        put(n.bake(FLAME()), x, y, z, 0, s)
    steam(x, y+.1*s, z+1.40*s, .95*s, 3, 4)


def bowlful(x, y, z, s=1.0, c='#fff6e6', soup='#e8702f', tops=(), rim='#3f8fd0', steam_=True, r=1.25):
    """먹음직스럽게 담은 큰 그릇. tops는 (x, y, 색[, 크기[, 높이]]) 고명."""
    n = Net(6)
    w, b = tame(c, .5, .88), tame(rim, .85, .60)

    def gl(A, T, G):
        return pick((np.abs(G[..., 2]-.70) < .030) | (np.abs(G[..., 2]-.60) < .010), b, np.broadcast_to(lin(w), (*A.shape, 3)))
    lathe(n, [(.60, 0), (.62, .08), (.66, .10), (.92, .24), (1.18*r/1.25, .56), (r, .82), (r-.03, .85), (r-.08, .82), (r-.14, .68)], gl, 'glaze', seg=64)
    broth(n, tame(soup, .9, .76), r-.12, .74, '#e8b46a')
    g = n.r
    for i, (u, v, k, *q) in enumerate(tops):
        e, hh = q[0] if q else .26, q[1] if len(q) > 1 else 0
        col = lin(tame(k, .86, .84))
        for j in range(5):                                       # 한 고명을 여러 조각으로 나눠 담는다
            a = j*2.4+i
            d = e*.42*math.sqrt(j/5)
            n.ball((u+d*math.cos(a), v+d*math.sin(a), .80+hh+.03*(4-j)*.5), (e*g.uniform(.44, .60), e*g.uniform(.38, .50), e*.26), tuple(np.clip(col*g.uniform(.82, 1.14), 0, 1)), 'glaze', 10)
    scallion(n, 22, (r-.2)*.86, .77)
    put(n.bake(), x, y, z, 0, s)
    if steam_:
        steam(x, y+.1*s, z+.92*s, .85*s, 3, 2)


def hotpot(x, y, z, s=1.0):
    """보글보글 끓는 순댓국 뚝배기."""
    n = Net(9)
    lathe(n, [(.86, 0), (1.0, .06), (1.28, .34), (1.44, .78), (1.42, 1.02), (1.46, 1.08), (1.42, 1.14), (1.34, 1.08), (1.30, .92)], lambda A, T, G: blend('#231c1a', '#3a302c', fuzz(A*4, T*8, 1.5, 3, 3)), 'glaze', seg=60)
    for q in (-1, 1):
        n.box((q*1.50, 0, .88), (.15, .26, .07), '#2a221f', 'glaze', .03)
    broth(n, '#d8c4a0', 1.32, 1.02, '#e8dcc0')
    g = n.r
    for i, (u, v, a, t) in enumerate([(.66*math.cos(b), .62*math.sin(b), b, .35) for b in LIN(.4, 5.6, 6)]+[(0, 0, .4, .2)]):
        d = np.array((math.sin(t)*math.cos(a), math.sin(t)*math.sin(a), math.cos(t)))
        p = np.array((u, v, 1.04))
        n.rods([p], [p+d*.16], .27, '#4a2820', 'glaze', 22)
        f = lambda q, w, sd=i: pick(np.hypot(q, w) > .90, '#6a3a2c', pick(fuzz(q*5+sd, w*5, 1.4, sd+3, 2) > .60, '#d8c8a4', pick(fuzz(q*7, w*7+sd, 1.4, sd+9, 1) > .80, '#7f9a48', '#8a5a48')))
        k, b = LIN(.01, 1, 11), LIN(0, 2*pi, 31)
        Q, B_ = np.meshgrid(k, b, indexing='ij')
        X = nrm(np.cross(d, (0, 1., 0)))
        Y = np.cross(d, X)
        G = p+d*.165+(.26*Q*np.cos(B_))[..., None]*X+(.26*Q*np.sin(B_))[..., None]*Y
        n.grid(G, np.clip(f(Q*np.cos(B_), Q*np.sin(B_)), 0, 1), 'glaze', loop=True)
    for i in range(7):
        a = i*.9+.2
        n.box((1.02*math.cos(a), .98*math.sin(a), 1.05), (.15, .09, .03), '#d8b094', 'glaze', .02, rz=a*2)
    scallion(n, 44, 1.10, 1.06)
    n.ball((-.30, -1.0, 1.08), (.16, .12, .05), '#a8321c', 'glaze', 10)
    n.rods([(.86, .66, 1.10)], [(1.72, 1.10, 1.96)], .040, '#b9bcbd', 'iron', 8)
    put(n.bake(), x, y, z, 0, s)
    steam(x, y+.1*s, z+1.16*s, .85*s, 3, 2)


def coil(x, y, z, s=1.0):
    """접시에 돌돌 만 순대."""
    n = Net(4)
    lathe(n, [(.78, 0), (.80, .04), (1.20, .12), (1.46, .22), (1.45, .25), (1.10, .16), (.02, .13)], lambda A, T, G: pick(np.abs(np.hypot(G[..., 0], G[..., 1])-1.34) < .018, '#34507a', '#e6e1d4'), 'glaze', seg=64)
    t = LIN(0, 7.6, 120)
    P = np.stack([(1.0-.115*t)*np.cos(t*1.25), (.94-.108*t)*np.sin(t*1.25), .36+.030*t], 1)
    f = fuzz(t*4, t*0, 1.6, 4, 3)
    n.tube(P, .175*(1-.05*np.abs(np.sin(t*2.2))), np.clip(blend('#4a2820', '#7a4838', f), 0, 1), 'glaze', 16)
    a = P[0]
    d = nrm(P[0]-P[2])
    for i in range(3):
        c = a+np.array((.10+.16*i, -.32-.06*i, -.16+.01*i))
        n.rods([c], [c+np.array((.03, -.07, .035))], .175, '#4a2820', 'glaze', 22)
        g = n.r
        for j in range(12):
            b, q = g.uniform(0, 6.28), math.sqrt(g.uniform())*.13
            n.ball(c+np.array((.035+q*math.cos(b), -.075, .035+q*math.sin(b))), (.026, .012, .022), ('#d8c8a4', '#8a5a48', '#7f9a48')[j % 3], 'glaze', 6, part=n.p)
    _ = d
    put(n.bake(), x, y, z, 0, s)


def potatoes(x, y, z, s=1.0):
    """갓 캔 감자 바구니."""
    n = Net(4)
    A, Z = np.meshgrid(LIN(0, 2*pi, 81), LIN(0, 1, 15), indexing='ij')
    r = .60+.26*Z**.8
    wv = .78+.38*((np.floor(A/(2*pi)*40)+np.floor(Z*8)) % 2)
    n.grid(np.stack([r*np.cos(A), r*np.sin(A), .58*Z], -1), np.clip(lin('#9a6a36')*wv[..., None], 0, 1), 'straw')
    n.tube(np.stack([.87*np.cos(A[:, 0]), .87*np.sin(A[:, 0]), np.full(81, .60)], 1), .052, '#8a5a2c', 'straw', 7, cap=False)
    n.rods([(0, 0, .40)], [(0, 0, .52)], .78, '#5a3f26', 'soil', 24)
    a_ = n.bake()
    g = C(.01, .006, 3).of('skin')
    r = random.Random(4)
    for i in range(14):
        b, q = i*2.4, .60*math.sqrt((i+.3)/14)
        h = .64+.30*(1-(q/.6)**1.5)
        g.add(E((q*math.cos(b), q*math.sin(b), h), (r.uniform(.21, .28), r.uniform(.17, .21), r.uniform(.15, .19)), (r.uniform(-.4, .4), r.uniform(-.4, .4), b)), ('#b08a52', '#a07a44', '#bc9860')[i % 3])
    g.fx = [lambda v, t, p: np.clip(np.where((fuzz(v[:, 0]*3+v[:, 1], v[:, 2]*3, 4.2, 5, 2) > .72)[:, None], t*.62, t*(.90+.2*fuzz(v[:, 0], v[:, 1], 3, 4, 2))[:, None]), 0, 1)]
    for o in (a_, g.bake(.024)):
        put(o, x, y, z, 0, s)


# ------------------------------------------------------------------ 놀이와 상징
def dome(x, y, z, s=1.0, c='#f4f7fb', wall='#e6ddcf', band='#5b86c8', scope=True, rz=0.0):
    """지붕이 갈라져 열린 천문대. 큰 망원경이 하늘을 본다."""
    n = Net(3)
    wl, bd, dc = tame(wall, .5, .84), tame(band, .8, .70), tame(c, .5, .92)
    lathe(n, [(1.46, 0), (1.46, .08), (1.40, .10), (1.40, 1.22), (1.46, 1.26), (1.46, 1.34), (1.38, 1.36)], lambda A, T, G: pick(np.abs(G[..., 2]-1.30) < .055, bd, np.broadcast_to(lin(wl), (*A.shape, 3))), 'plaster', seg=72, sub=4)
    a, b = LIN(0, pi/2, 25), LIN(-pi/2+.28, 3*pi/2-.28, 81)
    A, B_ = np.meshgrid(a, b, indexing='ij')
    r = 1.38
    X, Y, Z = r*np.cos(A)*np.cos(B_), r*np.cos(A)*np.sin(B_), 1.36+r*np.sin(A)
    keep = 2*pi
    seam = np.abs(((B_/keep*24) % 1)-.5) > .475
    cc = np.where(seam[..., None], lin(dc)*.74, lin(dc))
    n.grid(np.stack([X, Y, Z], -1), np.clip(cc, 0, 1), 'glaze', flip=True)
    n.grid(np.stack([X, Y, Z], -1)*[.97, .97, 1]-[0, 0, .03], '#26303f', 'glaze', part=n.p+1)
    n.p += 1
    for q in (-1, 1):                                            # 갈라진 틈의 테
        t = LIN(0, pi*.62, 25)
        P = np.stack([np.full(25, q*.34), -np.sqrt(np.maximum(0, r*r-.34**2))*np.cos(t), 1.36+np.sqrt(r*r-.34**2)*np.sin(t)], 1)
        n.tube(P*[1, 1.01, 1], .045, bd, 'iron', 7)
    t = LIN(0, pi*.60, 21)
    U, T = np.meshgrid(LIN(-.33, .33, 5), t, indexing='ij')
    n.grid(np.stack([U, -1.30*np.cos(T), 1.36+1.30*np.sin(T)], -1), '#1c2432', 'glaze')
    for k in (-2.35, -.80, .4):
        n.box((1.40*math.cos(k), 1.40*math.sin(k), .74), (.20, .03, .24), '#ece6da', 'plaster', .008, rz=k+pi/2)
        n.box((1.42*math.cos(k), 1.42*math.sin(k), .74), (.16, .03, .20), WINDOW, 'glass', .004, rz=k+pi/2)
    n.box((0, -1.40, .46), (.27, .05, .44), '#5a3a28', 'wood', .01)
    n.box((0, -1.62, .04), (.42, .26, .04), '#a9a297', 'granite', .01)
    if scope:
        a, b = np.array((.10, -.30, 2.05)), np.array((-.52, -1.30, 3.45))
        d = (b-a)/np.linalg.norm(b-a)
        L = np.linalg.norm(b-a)
        n.rods([a-d*.3, a+d*L*.72, a+d*L*.30], [a+d*L*.72, b, a+d*L*.36], [.20, .25, .235], ['#e4e0d6', '#e4e0d6', '#b98f3e'], 'glaze', 28)
        n.rods([b], [b+d*.01], .215, '#1a2a44', 'glass', 28)
        n.rods([a+d*L*.1-(0, 0, .30)], [a+d*L*.1-(0, 0, .85)], .16, '#4a5056', 'iron', 14)
    put(n.bake(), x, y, z, rz, s)


def carousel(x, y, z, s=1.0, cols=('#ff8fb0', '#ffe07a', '#8fc8ff', '#ffffff')):
    """말이 도는 회전목마."""
    n = Net(3)
    lathe(n, [(2.05, 0), (2.08, .04), (2.04, .20), (2.0, .24), (.02, .24)], lambda A, T, G: pick((np.hypot(G[..., 0], G[..., 1]) < 1.95) & (np.abs((A/(2*pi)*48) % 1-.5) > .47), '#6a4630', pick(np.hypot(G[..., 0], G[..., 1]) < 1.95, '#a5774f', '#8a2f26')), 'wood', seg=96, sub=3)
    lathe(n, [(.34, .24), (.30, .30), (.26, .50), (.26, 2.80), (.36, 3.0)], lambda A, T, G: pick(np.abs((A/(2*pi)*8) % 1-.5) > .42, '#b98f3e', '#e4dcc8'), 'glaze', seg=48)
    canopy(n, (0, 0, 2.98), 2.12, .95, [cloth_('#b8382c'), cloth_('#fff6e6')], 16, sag=.05, drop=.24)
    n.ball((0, 0, 4.02), (.10, .10, .15), '#c9a24a', 'gold', 12)
    for i in range(16):
        a = 2*pi*i/16
        n.ball((2.10*math.cos(a), 2.10*math.sin(a), 2.96), .045, '#ffe6a0', 'glow', 8, part=n.p if i else None)
    for i in range(8):
        a = 2*pi*i/8+.2
        n.rods([(1.42*math.cos(a), 1.42*math.sin(a), .24)], [(1.42*math.cos(a), 1.42*math.sin(a), 3.0)], .026, '#c9a24a', 'gold', 8)
    put(n.bake(), x, y, z, 0, s)
    for i in range(8):                                           # 목마
        a = 2*pi*i/8+.2
        k = cols[i % len(cols)]
        fauna.pony(x+1.42*s*math.cos(a), y+1.42*s*math.sin(a), z+(.42+.16*(i % 2))*s, .46*s, a-pi/2, ('#e8e2d6', '#d8c8ac', '#c9a07a', '#ece6da')[i % 4], '#8a6a4a', run=True, saddle=k)


def kiln(x, y, z, s=1.0, n=3, c='#b8683f'):
    """비탈에 누운 오름가마. 아궁이에 불이 붙었다."""
    k = lin(tame(c, .75, .70))
    g = C(.05, .008, 4).of('soil')
    for i in range(n):
        g.add(E((.95*i, .55*i, .30+.42*i), (1.05-.08*i, .95-.06*i, .92-.05*i)), tuple(k*(1 if i % 2 else 1.08)), .05)
        g.add(K((.95*i+.1, .55*i+.2, 1.0+.42*i), (.95*i+.1, .55*i+.2, 1.42+.42*i), .13, .11), tuple(k*.72), .02)
    g.dab(E((-.62, -.72, .30), (.36, .42, .42)), '#17100d', .02)
    for i in range(1, n):
        g.dab(E((.95*i+.1, .55*i-.86, .42+.42*i), (.13, .2, .15)), '#17100d', .012)

    def brick(v, t, p):
        r = np.floor(v[:, 2]*7.5)
        u = (np.arctan2(v[:, 1]+.2, v[:, 0])*5.5+.5*(r % 2)) % 1
        m = (np.abs((v[:, 2]*7.5) % 1-.5) > .43) | (np.abs(u-.5) > .46)
        dark = t.sum(1) < .20
        return np.where((m & ~dark)[:, None], t*.62, t*(.88+.26*fuzz(v[:, 0]*2, v[:, 2]*2, 2, 4, 2))[:, None])
    g.fx = [brick]
    a = g.bake(.034)
    q = Net(3)
    for i, (u, h) in enumerate(((-.72, .36), (-.58, .48), (-.46, .34))):
        flame(q, (u, -1.02, .06), h, .12, i+4)
    b = q.bake(FLAME())
    q = Net(4)
    r = q.r
    for i in range(12):
        q.rods([(-1.62+.05*(i % 4), -.70+.02*i, .08+.13*(i//4))], [(-1.30+.05*(i % 4), -1.30+.02*i, .08+.13*(i//4))], .062, ('#6b4c38', '#7d5a42')[i % 2], 'wood', 8)
    for i in range(5):
        jar(q, .55+.36*i, -.92+.26*i, .04+.14*i, .52*r.uniform(.8, 1.1), ('#7a4a30', '#8f9a8a', '#6a3a24')[i % 3], False)
    for o in (a, b, q.bake()):
        put(o, x, y, z, 0, s)
    steam(x+.1*s, y+.2*s, z+1.46*s, .7*s, 1, 3)
    steam(x+1.05*s, y+.75*s, z+1.88*s, .6*s, 1, 4)


def bulb(x, y, z, s=1.0, c='#ffe06a'):
    """불이 켜진 전구."""
    n = Net(3)
    k = lin(c)

    def glass_(A, T, G):
        h = (G[..., 2]-.40)/1.05
        d = np.hypot(np.angle(np.exp(1j*(A+pi/2)))*.5, h-.45)
        return np.clip(k*.62*(1-np.clip(1.15-d*1.9, 0, 1))[..., None]+lin('#fff2c0')*np.clip(1.15-d*1.9, 0, 1)[..., None], 0, 1)
    lathe(n, [(.19, .36), (.22, .48), (.38, .74), (.50, 1.0), (.44, 1.26), (.24, 1.43), (.003, 1.48)], glass_, 'glow', seg=48)
    P = smooth([(-.10, -.30, .74), (-.14, -.42, .98), (-.05, -.46, .86), (0, -.47, 1.02), (.05, -.46, .86), (.14, -.42, .98), (.10, -.30, .74)], 5)
    n.tube(P, .014, '#e07a1e', 'glow', 5)
    lathe(n, [(.10, 0), (.14, .03), (.20, .08), (.20, .38)], '#a8abac', 'iron', seg=28, bump=lambda a, t: 1+.06*np.sin(t*40+a))
    n.rods([(0, 0, -.02)], [(0, 0, .03)], .07, '#3a3e42', 'iron', 12)
    put(n.bake(glaze('bulbglow', .3, .8, .1, bump=0, glow=.25)), x, y, z, 0, s)


def banner(x, y, z, h=2.4, c='#e0483a', m='#ffc93d', s=1.0):
    """둥근 무늬가 든 세로 깃발."""
    n = Net(3)
    n.rods([(0, 0, 0)], [(0, 0, h)], .030, '#8a5f3a', 'wood', 8)
    n.rods([(-.05, 0, h-.05)], [(.82, 0, h-.05)], .022, '#8a5f3a', 'wood', 7)
    n.rods([(0, 0, h)], [(0, 0, h+.20)], .045, '#c9a24a', 'gold', 8, r2=.004)
    a, b = cloth_(c), cloth_(m)
    U, V = np.meshgrid(LIN(-1, 1, 33), LIN(-1, 1, 51), indexing='ij')
    q = np.hypot(U*.38, (V-.1)*.58)
    col = pick(q < .22, b, pick((q > .245) & (q < .27), b, pick(np.maximum(np.abs(U), np.abs(V)) > .93, b, np.broadcast_to(lin(a), (*U.shape, 3)))))
    w = .045*np.sin(V*5+U*1.4)*(1-V)*.6
    col = col*(1+.28*np.cos(V*5+U*1.4)*(1-V)*.5)[..., None]
    G = np.stack([.42+.38*U, -.02+w, h-.64+.58*V], -1)
    n.grid(G, np.clip(col, 0, 1), 'cloth')
    n.grid(G+[0, .010, 0], np.clip(col*.8, 0, 1), 'cloth', part=n.p, flip=True)
    put(n.bake(), x, y, z, 0, s)


def taegeuk(x, y, z, h=2.1, s=1.0):
    """바람에 펄럭이는 태극기."""
    n = Net(3)
    n.rods([(0, 0, 0)], [(0, 0, h)], .028, '#b9b2a6', 'iron', 9, r2=.020)
    n.ball((0, 0, h+.03), (.045, .045, .058), '#c9a24a', 'gold', 9)
    U, V = np.meshgrid(LIN(-1.5, 1.5, 97), LIN(-1, 1, 65), indexing='ij')
    t = (U+1.5)/3
    w = .085*np.sin(t*7.4+V*.4)*t**.7
    c = flagpaint(U, V)*(1+.26*np.cos(t*7.4+V*.4)*t**.5)[..., None]*.97
    G = np.stack([.02+1.14*t, -.02+w, h-.42+.37*V-.08*t**1.5], -1)
    n.grid(G, np.clip(c, 0, 1), 'cloth')
    n.grid(G+[0, .012, 0], np.clip(c*.85, 0, 1), 'cloth', part=n.p, flip=True)
    put(n.bake(), x, y, z, 0, s)


def cloudy(x, y, z, s=1.0, c='#ffffff', sleepy=False, smile=True):
    """뭉게구름."""
    goods.clouds([(x, y-.05*s, z+.55*s, 1.35*s)], 5)


def sunball(x, y, z, r=1.0, c=('#ff9a3c', '#ffc45c')):
    goods.sunup(x, y, z, r, c[0])


def fire(x, y, z, s=1.0):
    wares.s_fire(x, y, z, .66*s)


def tiger(x, y, z, s=1.0, rz=0.0, scarf='#e8504a'):
    fauna.pet('tiger')(x, y, z, .78*s, rz)


def pylon(x, y, z, h=4.2, c='#9aa4b0'):
    """전기를 보내는 철탑."""
    n = Net(3)
    k = '#7f878b'
    w = lambda t: .42*(1-t)**1.25+.07
    L = [0, .16, .32, .48, .62, .74, .84, .92, 1.0]
    Q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    P = lambda t, q: (x+q[0]*w(t), y+q[1]*w(t)*.8, z+h*t)
    for a, b in zip(L, L[1:]):
        for i in range(4):
            p, q = Q[i], Q[(i+1) % 4]
            n.rods([P(a, p)], [P(b, p)], .020, k, 'iron', 5)
            n.rods([P(a, p), P(a, q), P(b, p)], [P(b, q), P(b, p), P(b, q)], .010, k, 'iron', 4)
    for t, r in ((.72, .95), (.86, .72)):
        for v in (-1, 1):
            n.rods([(x, y+v*.05, z+h*t+.10), (x, y+v*.05, z+h*t-.03)], [(x+u*r, y, z+h*t+.02) for u in (-1, 1)], .014, k, 'iron', 4)
            n.rods([(x-r, y, z+h*t)], [(x+r, y, z+h*t)], .014, k, 'iron', 4)
        for u in (-1, 1):
            for j in range(4):
                n.rods([(x+u*r*.94, y, z+h*t-.05-.045*j)], [(x+u*r*.94, y, z+h*t-.075-.045*j)], .035, '#6a4a34', 'glaze', 10)
    n.bake()


def maskman(x, y, z, s=1.0, rz=0.0, robe='#fffaf0', skin='#c9783a', kind='wide', sash='#e0483a'):
    """탈을 쓰고 긴 소매를 휘두르는 춤꾼. kind는 wide(껄껄 웃는 탈), laugh(입 벌린 탈), girl(연지 찍은 탈)."""
    girl = kind == 'girl'
    d = -1 if girl else 1
    hi, lo = np.array((d*.62, -.26, 1.34)), np.array((-d*.66, -.34, .84))
    hands = (tuple(lo), tuple(hi)) if d > 0 else (tuple(hi), tuple(lo))
    X = []
    for h, up in ((hi, 1), (lo, 0)):                             # 한삼 자락
        q = 1 if h[0] > 0 else -1
        X.append((squash(bend([tuple(h), tuple(h+np.array((q*.22, -.04, .24 if up else -.06))), tuple(h+np.array((q*.46, -.06, .12 if up else -.30))), tuple(h+np.array((q*.52, -.04, -.20 if up else -.56)))], [.09, .12, .13, .10], 6), .42, h[1]), '#efeadf', .02))
    c = (0, -.31, 1.44)
    m = '#e4d2b4' if girl else tuple(tame(skin, .8, .70))
    f = lambda u, w, o=0: (u, -.50-o+.55*u*u+.25*(w-1.44)**2, w)
    X += [(E(c, (.34, .20, .40)), m, .006), (bend([f(0, 1.56, .0), f(0, 1.44, .06), f(0, 1.37, .11)], [.030, .045, .070 if not girl else .040], 5), mul(m, 1.06), .02)]
    D_ = []
    for q in (-1, 1):
        D_ += [(bend([f(q*.06, 1.52), f(q*.15, 1.56), f(q*.25, 1.51)], .020, 5), '#17100d', .003), (bend([f(q*.05, 1.63), f(q*.15, 1.68), f(q*.27, 1.62)], .022 if not girl else .012, 5), '#241a16', .003)]
        if girl:
            D_.append((E(f(q*.19, 1.38), (.045, .08, .045)), '#b8302c', .003))
    if girl:
        D_ += [(E(f(0, 1.70), (.034, .08, .034)), '#b8302c', .003), (E(f(0, 1.255), (.055, .08, .028)), '#a8282a', .003)]
    else:
        D_.append((bend([f(-.19, 1.30), f(0, 1.22), f(.19, 1.30)], .030 if kind == 'wide' else .055, 6), '#3a1410', .004))
    char(x, y, z, 1.22*s, rz, '#e8dcc4' if not girl else '#e0c860', 'jjok' if girl else 'bun', None, hands, belt=sash, pants=None if girl else '#ece4d4', vest=sash if girl else None, extra=X, dabs=D_, trad=True, look=.20)


# ------------------------------------------------------------------ 상상의 짐승
def feather(n, a, b, w, col, tip=None, up=(0, -1, .3), curl=0.0, eye=None, part=None):
    """깃털 한 장."""
    a, b = np.array(a, float), np.array(b, float)
    d = b-a
    L = np.linalg.norm(d)
    d = d/L
    up = nrm(np.array(up, float)-d*(np.array(up, float) @ d))
    s = np.cross(d, up)
    U, V = np.meshgrid(LIN(0, 1, 13), LIN(-1, 1, 7), indexing='ij')
    W_ = w*np.sin(np.clip(U*.90+.06, 0, 1)*pi)**.55*(.45+.55*np.minimum(1, U*1.6))
    G = a+d*(L*U)[..., None]+s*(V*W_)[..., None]+up*(curl*L*U**2-.20*W_*np.abs(V))[..., None]
    c = blend(col, tip if tip is not None else mul(col, 1.25), U**1.6)*np.where(np.abs(V) < .10, .66, 1)[..., None]*(1-.12*((U*16+np.abs(V)*2) % 1 < .25))[..., None]
    if eye:
        q = np.hypot((U-.84)*L, V*W_)
        c = pick(q < w*.62, eye[0], pick(q < w*.90, eye[1], c))
        c = pick(q < w*.30, eye[2], c)
    n.grid(G, np.clip(c, 0, 1), 'cloth', part)
    n.grid(G-up*.004, np.clip(c*.8, 0, 1), 'cloth', n.p, flip=True)


def phoenix(x, y, z, s=1.0, rz=0.0, c='#ffb52e', w='#e8504a', t=('#e8504a', '#ffc93d', '#4fb0a0', '#5b86e0', '#b070d8')):
    """꼬리깃이 오색으로 펼쳐진 봉황."""
    g = C(.03, .004, 3).of('cloth')
    k = tuple(tame(c, .85, .74))
    red = tuple(tame(w, .9, .72))
    g.add(E((0, 0, 1.10), (.36, .44, .46)), k)
    g.add(bend([(0, -.16, 1.34), (.03, -.34, 1.72), (0, -.30, 2.10), (0, -.38, 2.36)], [.27, .16, .125, .13], 6), mul(k, 1.06), .05)
    g.add(E((0, -.42, 2.44), (.145, .17, .145)), mul(k, 1.08), .03)
    g.of('glaze').add(bend([(0, -.54, 2.43), (0, -.68, 2.40), (0, -.735, 2.33)], [.055, .036, .008], 5), '#c8922a', .006)
    for q in (-1, 1):
        g.dab(E((q*.115, -.50, 2.48), (.028, .034, .032)), '#17100d', .002)
        g.of('cloth').add(E((q*.045, -.55, 2.31), (.030, .035, .060)), red, .006)
        g.of('glaze').add(bend([(q*.13, 0, .76), (q*.15, .04, .38), (q*.14, -.02, .05)], [.055, .034, .030], 5), '#a87a2a', .006)
        for i in (-1, 0, 1):
            g.add(bend([(q*.14, -.02, .05), (q*.14+.07*i, -.16, .025)], [.026, .012], 3), '#a87a2a', .004)
        g.of('cloth')
    a = g.bake(.022)
    n = Net(5)
    for i in range(3):
        u = .10*(i-1)
        n.tube(smooth([(0, -.38, 2.56), (u, -.28, 2.78), (u*2.2, -.12, 2.92-.05*abs(i-1))], 5), .013, red, 'cloth', 5)
        n.ball((u*2.2, -.12, 2.92-.05*abs(i-1)), (.045, .03, .055), '#c9962e', 'gold', 8)
    for q in (-1, 1):                                            # 활짝 편 날개
        for j, (m, r0, r1, wd, cc) in enumerate(((9, .10, 1.42, .105, red), (8, .08, 1.02, .100, tuple(tame('#ffc93d', .85, .76))), (7, .06, .66, .095, k))):
            for i in range(m):
                b = .02+1.42*i/(m-1)
                o = np.array((q*.30, .06-.03*j, 1.32+.02*i))
                e = o+np.array((q*r1*math.cos(b), .04-.03*j, r1*math.sin(b)))*(1-.16*(i/(m-1)))
                feather(n, o+np.array((q*r0, 0, 0)), e, wd, mul(cc, .82), mul(cc, 1.15), (0, -1, .25), -.05)
    for i in range(9):                                           # 꼬리깃
        b = pi*(.14+.72*i/8)
        o = np.array((0, .36, 1.02))
        e = np.array((2.05*math.cos(b), .62, 1.10+2.0*math.sin(b)))
        cc = tuple(tame(t[i % len(t)], .85, .70))
        feather(n, o, e, .15, mul(cc, .72), mul(cc, 1.10), (0, -1, .2), .06, eye=('#d8a62a', '#2f6a5a', '#1c2a4a'))
    r = n.r
    for i in range(60):                                          # 가슴 비늘깃
        u, v = r.uniform(-.9, .9), r.uniform(.78, 1.44)
        yy = -.44*math.sqrt(max(.02, 1-((v-1.10)/.50)**2-(u*.36/.40)**2))
        feather(n, (u*.34, yy, v+.05), (u*.35, yy-.03, v-.09), .038, mul(k, .78), mul(k, 1.2), (u*.4, -1, .1), .1, part=n.p+1 if i == 0 else n.p)
    for o in (a, n.bake()):
        put(o, x, y, z, rz, s)


def pegasus(x, y, z, s=1.0, rz=0.0, fly=False, mane='#ffa24a', wing='#a8d4ff'):
    """날개 달린 흰 천마. 앞은 -X."""
    mn = tame(mane, .7, .70)
    fauna.pony(x, y, z, 1.02*s, rz, '#e8e4dc', mn, run=fly, saddle=None)
    n = Net(4)
    wc = lin(tame(wing, .5, .92))*.45+lin('#ece8e0')*.55
    for q in (-1, 1):
        for j, (m, r1, wd) in enumerate(((9, 1.30, .11), (8, .92, .105), (7, .56, .10))):
            for i in range(m):
                b = .30+1.25*i/(m-1) if fly else .55+1.0*i/(m-1)
                o = np.array((-.12+.05*i*.5, q*(.30+.02*j), 1.22))
                e = o+np.array((r1*math.cos(b)*1.05, q*r1*(.42-.03*j), r1*math.sin(b)))*(1-.12*(1-i/(m-1)))
                feather(n, o, e, wd, tuple(np.clip(wc*(.80+.08*j), 0, 1)), tuple(np.clip(wc*1.10, 0, 1)), (-.3*math.sin(b), -.7 if q < 0 else -.35, .55), -.04)
    put(n.bake(), x, y, z, rz, s)


def snake(x, y, z, s=1.0, rz=0.0, c='#5fae6a', belly_='#fff3b8', turns=2.2):
    """똬리를 튼 구렁이."""
    t = LIN(0, turns, 90)
    P = np.stack([np.cos(t*2*pi)*(.95-.14*t), np.sin(t*2*pi)*(.72-.10*t), .20+.30*t], 1)
    a = P[-1]
    Q = smooth([tuple(a), (a[0]*.6, -.20, a[2]+.36), (0, -.42, a[2]+.78), (0, -.62, a[2]+.92)], 8)
    P = np.concatenate([P[:-1], Q])
    m = len(P)
    w = np.interp(LIN(0, 1, m), [0, .12, .5, .86, 1], [.03, .15, .21, .16, .13])
    k = lin(tame(c, .7, .62))
    A, T = np.meshgrid(LIN(0, 2*pi, 25), np.arange(m), indexing='xy')
    n = Net(4)
    n.tube(P, w, np.broadcast_to(k, (m, 3)), 'glaze', 24)
    g = C(.01, .002, 3).of('glaze')
    hd = P[-1]
    g.add(E((hd[0], hd[1]-.10, hd[2]+.02), (.17, .24, .115)), tuple(k*1.05))
    g.add(E((hd[0], hd[1]-.26, hd[2]-.01), (.12, .13, .080)), tuple(k*1.05), .04)
    for q in (-1, 1):
        g.dab(E((hd[0]+q*.13, hd[1]-.18, hd[2]+.065), (.032, .040, .036)), '#c8a02a', .002)
        g.dab(E((hd[0]+q*.145, hd[1]-.19, hd[2]+.068), (.010, .040, .026)), '#120d0b', .002)
        g.of('cloth').add(bend([(hd[0], hd[1]-.38, hd[2]-.03), (hd[0]+q*.015, hd[1]-.50, hd[2]-.03), (hd[0]+q*.045, hd[1]-.57, hd[2]-.02)], .010, 4), '#a8241e', .002).of('glaze')
    b = g.bake(.018)
    mesh = n
    # 등의 마름모 무늬
    V = mesh.V[0]
    d = np.linalg.norm(V[:, None]-P[None, ::2], axis=2).argmin(1)*2
    o = (V-P[d])/np.maximum(w[d][:, None], .02)
    u = d/m*30
    band = np.abs((u % 1)-.5)*2
    pat = (o[:, 2] > .25) & (band+(1-o[:, 2])*.9 < .72)
    bel = o[:, 2] < -.35
    col = np.where(pat[:, None], k*.45, np.where(bel[:, None], lin(tame(belly_, .6, .84))*(.85+.2*((u*3) % 1 > .3))[:, None], k*(.86+.28*fuzz(V[:, 0]*4+V[:, 1]*3, V[:, 2]*8, 3, 4, 2))[:, None]))
    mesh.T[0] = np.clip(col, 0, 1).astype(np.float32)
    _ = (A, T)
    for ob in (mesh.bake(), b):
        put(ob, x, y, z, rz, s)


def dragonhead(g, o, k, c, belly_, horn, mane, look=0.0):
    """용의 머리. o는 목 끝이고 앞(-Y)을 본다."""
    o = np.array(o, float)
    cs, sn = math.cos(look), math.sin(look)

    def f(u, v, h):
        u, v = u*k, v*k
        return (o[0]+u*cs-v*sn, o[1]+u*sn+v*cs, o[2]+h*k)
    e = lambda p, r, a=(0, 0, 0): E(f(*p), tuple(np.array(r)*k), (a[0], a[1], a[2]+look))
    b = lambda P, r, m=5: bend([f(*p) for p in P], [q*k for q in r] if np.ndim(r) else r*k, m)
    g.of('glaze')
    g.add(e((0, -.04, .36), (.42, .46, .36)), c, .06*k)
    g.add(e((0, -.52, .24), (.29, .40, .19)), c, .06*k)
    g.add(e((0, -.44, -.01), (.24, .36, .085)), mixt(c, belly_, .35), .03*k)
    g.dab(e((0, -.55, .085), (.25, .37, .055)), '#7a2a22', .006)
    g.add(e((0, -.84, .30), (.19, .10, .11)), mul(c, 1.10), .05*k)
    for q in (-1, 1):
        g.add(e((q*.10, -.90, .35), (.075, .075, .060)), mul(c, 1.14), .02*k)
        g.dab(e((q*.10, -.965, .36), (.030, .03, .024)), mul(c, .30), .003)
        g.add(e((q*.26, -.26, .60), (.15, .17, .075)), mul(c, 1.20), .03*k)
        g.of('bead').add(e((q*.27, -.36, .48), (.090, .080, .090)), '#efe6c8', .003)
        g.dab(e((q*.285, -.425, .48), (.040, .035, .055)), '#140e0c', .002)
        g.add(b([(q*.20, .02, .64), (q*.36, .20, .98), (q*.30, .40, 1.30), (q*.36, .52, 1.52)], [.080, .066, .046, .012], 6), tame(horn, .7, .84), .01*k)
        g.add(b([(q*.35, .22, 1.00), (q*.55, .20, 1.22)], [.046, .012], 4), tame(horn, .7, .84), .006)
        for i in range(4):
            g.add(b([(q*(.20-.0*i), -.76+.13*i, .13), (q*(.20-.0*i), -.77+.13*i, .02)], [.026, .004], 3), '#f0e8d4', .001)
            g.add(b([(q*.17, -.70+.13*i, .03), (q*.17, -.70+.13*i, .13)], [.020, .004], 3), '#f0e8d4', .001)
        g.of('gold').add(b([(q*.18, -.86, .28), (q*.52, -1.02, .40), (q*.86, -.92, .16), (q*.98, -1.0, -.20)], [.034, .028, .020, .008], 7), tame(mane, .8, .78), .004)
        g.of('fur')
        for i in range(6):
            t = i/5
            g.add(b([(q*(.36-.10*t), .06+.10*t, .52-.42*t), (q*(.66-.10*t), .26+.06*t, .60-.62*t), (q*(.82-.10*t), .52, .46-.70*t)], [.085, .070, .010], 5), tame(mane, .8, .76) if i % 2 else mul(tame(mane, .8, .76), .8), .01)
        g.of('glaze').add(b([(q*.40, .02, .46), (q*.62, .06, .62), (q*.70, .16, .50)], [.060, .070, .012], 5), mul(c, 1.1), .02)
    for i in range(5):
        g.of('fur').add(b([(.06*(i-2), -.42, -.08), (.09*(i-2), -.48, -.34), (.07*(i-2), -.40, -.58)], [.050, .040, .008], 5), tame(mane, .8, .76), .008)
    for i in range(4):
        g.of('glaze').add(b([(0, .10+.10*i, .72-.04*i), (0, .20+.11*i, .96-.05*i)], [.070, .010], 4), tame(mane, .8, .70), .01)


def dragon(P, w=.36, c='#3f9a7a', b='#d8f0b8', s=1.0, look=0.0, ring=None, horn='#fff0c0', mane='#ffd86a'):
    """길게 구불거리는 용. P는 꼬리에서 목까지의 길이고 머리는 끝점에 얹어 앞(-y)을 본다. look은 고개를 돌린 만큼."""
    Q = smooth([tuple(p) for p in P], max(4, int(64/len(P))))
    for _ in range(4):
        Q[1:-1] = (Q[:-2]+2*Q[1:-1]+Q[2:])/4
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    m = max(40, int(L[-1]/(w*.32)))
    Q = np.stack([np.interp(LIN(0, L[-1], m), L, Q[:, k]) for k in range(3)], 1)
    W_ = w*np.interp(LIN(0, 1, m), (0, .10, .30, .72, 1), (.10, .42, .86, 1.0, .82))
    k0 = lin(tame(c, .80, .66))
    bl = lin(tame(b, .6, .84))
    n = Net(5)
    n.tube(Q, W_, np.broadcast_to(k0, (m, 3)), 'glaze', 30)
    V = n.V[0]
    seg = np.minimum((np.arange(m*31)//31), m-1)
    seg = np.concatenate([seg, np.zeros(len(V)-len(seg), int)]) if len(seg) < len(V) else seg[:len(V)]
    ang = np.concatenate([np.tile(LIN(0, 2*pi, 31), m), np.zeros(max(0, len(V)-m*31))])[:len(V)]
    o = (V-Q[seg])/np.maximum(W_[seg][:, None], .02)
    T = nrm(np.gradient(Q, axis=0))
    down = -(o[:, 2])-.35*o[:, 1]*0
    u = L[-1]/(w*.62)*seg/m
    r = np.floor(u)
    a = (ang/(2*pi)*13+.5*(r % 2)) % 1-.5
    e = u-r
    d = np.hypot(a*1.25, e-.9)
    sc = np.where((d > .62) & (d < .88), .62, 1.0)*(.92+.18*fuzz(V[:, 0]*2, V[:, 2]*2+V[:, 1], 2, 4, 2))
    front = -o[:, 1]*.55-o[:, 2]*.75
    col = np.where((front > .62)[:, None], bl*np.where((u % 1) < .22, .70, 1.0)[:, None], k0*sc[:, None])
    if ring:
        rr = lin(tame(ring, .85, .72))
        col = np.where((((u % 5) < .55) & (front <= .62))[:, None], rr, col)
    n.T[0] = np.clip(col, 0, 1).astype(np.float32)
    mn = tame(mane, .8, .74)
    for i in range(int(m*.10), m-3, max(1, int(w*3.2/(L[-1]/m*1.0)*.35)+1)):          # 등지느러미
        t = T[i]
        up = np.array((0, .25, 1.)) if abs(t[2]) < .9 else np.array((0, 1., .2))
        up = nrm(up-t*(up @ t))
        p = Q[i]+up*W_[i]*.90
        n.rods([p], [p+up*W_[i]*.62-t*W_[i]*.40], W_[i]*.24, mn, 'glaze', 5, r2=.004)
    for q in (-1, 0, 1):                                         # 꼬리털
        n.tube(smooth([Q[2], Q[0]-T[0]*w*.5+np.array((q*.22*w, 0, .25*w)), Q[0]-T[0]*w*1.5+np.array((q*.7*w, 0, .5*w*(1-abs(q)*.6)))], 5), np.interp(LIN(0, 1, 11), [0, .5, 1], [.16*w, .24*w, .01]), mn, 'fur', 7)
    for f in (.42, .74):                                         # 다리와 발톱
        i = int(m*f)
        for q in (-1, 1):
            side = nrm(np.cross(T[i], (0, 0, 1.)))*q
            p0 = Q[i]+side*W_[i]*.6
            p1 = p0+side*w*.85+np.array((0, -.10, -.35))*w*1.4
            p2 = p1+side*w*.25+np.array((0, -.25, -.55))*w*1.2
            n.tube(smooth([p0, p1, p2], 5), np.interp(LIN(0, 1, 11), [0, .5, 1], [.40*w, .27*w, .17*w]), tuple(k0), 'glaze', 10)
            for j in (-1, 0, 1):
                e = p2+np.array((.22*w*j, -.34*w, -.12*w))
                n.tube([p2, (p2+e)/2+(0, 0, .06*w), e], [.09*w, .075*w, .008], '#efe6c8', 'bead', 6)
    a_ = n.bake()
    g = C(.02, .003, 4)
    kk = w/.36*s
    dragonhead(g, Q[-1]+np.array((0, 0, .02)), kk*.98, tuple(k0*1.02), tuple(bl), horn, mane, look)
    g.bake(.020*max(.6, min(1.6, kk)))
    return a_
