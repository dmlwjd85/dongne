"""models3.py  실제 비율과 재질로 빚은 물건들(셋째 묶음). models2.py 끝에서 함께 불러온다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, ripe, limb
from figures import mul, char
from goods import tame, window, UPV, TOV, rock_cols, facet, STONE_, moss_, crackle
from models2 import G_, shade, lathe_, petals_, lattice_, deck_, XV, LIN, E, K, R, B, S, H, O


def acorn(x, y, z, s=1.0, rz=0.0, tilt=-1.0):
    """비늘 깍정이를 쓴 도토리."""
    n = Net(4)
    lathe_(n, [(.01, -.86), (.06, -.78), (.30, -.62), (.50, -.25), (.52, .10), (.46, .40)], '#a8743a', 'glaze', seg=60, k=50,
           tint=lambda a, h: lin('#a8743a')*(.72+.34*fuzz(a*14, h*1.2, 1.5, 4, 4)+.12*np.sin(a*3))[..., None])
    lathe_(n, [(.56, .16), (.62, .30), (.56, .56), (.34, .76), (.08, .84), (0, .85)], '#6f4e30', 'soil', seg=50, k=20)
    pt = n.p+1
    for k in range(9):                                           # 깍정이 비늘
        t = k/9
        h = .20+.60*t
        R_ = float(np.interp(h, [.16, .30, .56, .76, .84], [.58, .635, .575, .36, .10]))
        m = max(5, int(2*pi*R_/.135))
        for i in range(m):
            a = 2*pi*(i+.5*(k % 2))/m
            n.ball((R_*math.cos(a), R_*math.sin(a), h), (.075, .075, .052), tuple(np.clip(lin('#8a6440')*n.r.uniform(.7, 1.25), 0, 1)), 'soil', 7, part=pt)
    n.p = pt
    n.tube(np.array([(0, 0, .82), (.03, 0, 1.0), (.10, 0, 1.12)]), [.06, .045, .05], '#5f4228', 'wood', 8)
    ob = n.bake()
    ob.rotation_euler = (tilt, 0, rz)
    ob.location = (x, y, z)
    ob.scale = (s, s, s)


def ginseng(x, y, z, s=1.0, seed=4, plant=True):
    """잔뿌리까지 살린 인삼 한 뿌리. 위에는 잎과 붉은 열매가 달렸다."""
    n = Net(seed)
    r = n.r
    c = '#d8bc84'

    def root(P, r0, r1, k=1):
        P = np.array(smooth(P, 8))
        m = len(P)
        t = LIN(0, 1, m)
        a = LIN(0, 2*pi, 25)
        T = nrm(np.gradient(P, axis=0))
        A = nrm(np.cross(T, np.array((.1, 1., .2))))
        B_ = np.cross(T, A)
        w = (r0+(r1-r0)*t**.8)*(1+.07*np.sin(t*42)+.10*(fuzz(t*9, t*0+k, 1.4, seed, 4)-.5))
        G = P[:, None]+(w[:, None]*np.cos(a))[..., None]*A[:, None]+(w[:, None]*np.sin(a))[..., None]*B_[:, None]
        ring = np.abs(((t*17+.3*fuzz(t*5, t*0, 1, k, 3)) % 1)-.5) < .10
        T_ = lin(c)*((.76+.34*fuzz(np.broadcast_to(a[None]*3, (m, 25)), np.broadcast_to(t[:, None]*9+k, (m, 25)), 1.5, 4, 4))*np.where(ring, .74, 1)[:, None])[..., None]
        n.grid(G, np.clip(T_, 0, 1), 'soil', flip=True)
        return P, w

    root([(0, 0, 2.05), (.02, 0, 1.75), (-.02, 0, 1.30), (.0, 0, .95)], .24, .36, 1)
    n.ball((0, 0, 2.12), (.17, .17, .16), mul(c, .85), 'soil', 14)
    legs = ([(-.05, -.02, 1.10), (-.26, -.06, .72), (-.36, -.10, .35), (-.62, -.16, .06)], [(.08, 0, 1.10), (.24, .02, .74), (.30, -.04, .38), (.58, -.10, .05)], [(.0, .06, 1.0), (.02, .16, .6), (-.05, .20, .25)])
    arms = ([(-.22, 0, 1.68), (-.52, -.05, 1.55), (-.86, -.10, 1.72), (-1.10, -.12, 2.02)], [(.24, 0, 1.62), (.56, -.06, 1.45), (.86, -.12, 1.22), (1.12, -.14, 1.30)])
    for i, P in enumerate(legs+arms):
        Q, w = root(P, (.20, .19, .13, .12, .12)[i], .035, 3+i)
        for j in range(16):                                      # 잔뿌리
            k = int(r.integers(len(Q)//3, len(Q)-1))
            d = nrm(r.normal(0, 1, 3)*(1, .6, .7)+(0, 0, -.5))
            p = Q[k]+d*w[k]*.8
            n.tube(np.array([p, p+d*r.uniform(.08, .20)+(0, 0, -.03), p+d*r.uniform(.22, .40)+(r.normal(0, .05), 0, -.08)]), [.014, .010, .004], mul(c, .92), 'soil', 5)
    if plant:
        n.tube(np.array(smooth([(0, 0, 2.2), (.04, .02, 2.5), (.0, .04, 2.85)], 7)), .040, '#6f8a42', 'leaf', 8)
        for i in range(5):                                       # 다섯 갈래 손바닥잎
            a = 2*pi*i/5+.5
            d = np.array((math.cos(a), .8*math.sin(a), .10))
            o = np.array((0, .04, 2.85))
            n.tube(np.array([o, o+d*.36+(0, 0, .06)]), .018, '#6f8a42', 'leaf', 6)
            q = o+d*.38+(0, 0, .06)
            for b in (-1.0, -.5, 0, .5, 1.0):
                g = a+b
                e = np.array((math.cos(g), .8*math.sin(g), -.16+.08*(1-abs(b))))
                leafblade(n, q, e, (.46, .40, .30)[int(abs(b)*2)], .11, '#4f8040')
        n.tube(np.array([(0, .04, 2.85), (0, .04, 3.12)]), .016, '#6f8a42', 'leaf', 6)
        for i in range(26):
            d = nrm(r.normal(0, 1, 3))
            n.ball(tuple(np.array((0, .04, 3.22))+d*(.17, .17, .13)), .055, tuple(np.clip(lin('#b8241f')*r.uniform(.85, 1.3), 0, 1)), 'glaze', 8)
    ob = n.bake()
    ob.location = (x, y, z)
    ob.scale = (s, s, s)


def leafblade(n, p, d, L, w, c, kind='leaf', droop=.12, up=(0, 0, 1.)):
    """잎맥이 있는 잎 한 장. p에서 d로 뻗는다."""
    p, d = np.asarray(p, float), nrm(np.asarray(d, float))
    e = nrm(np.cross(d, up))
    f = np.cross(e, d)
    U, V = np.meshgrid(LIN(-1, 1, 9), LIN(0, 1, 14), indexing='ij')
    half = w*np.sin(np.clip(V*.96+.04, 0, 1)*pi)**.75
    G = p+d*(L*V)[..., None]+e*(U*half)[..., None]+f*(.22*np.abs(U)*half-droop*L*V*V)[..., None]
    k = lin(c)*(.68+.38*(1-np.abs(U))+.35*np.exp(-(U/.10)**2)-.12*(np.abs(((V*7-np.abs(U)*1.4) % 1)-.5) < .07))[..., None]
    n.grid(G, np.clip(k, 0, 1), kind, part=n.p+1, flip=False)
    n.grid(G-f*.006, np.clip(k*.65, 0, 1), kind, part=n.p, flip=True)


def dandelion(x, y, z, s=1.0, puff=False, seed=3):
    """민들레. puff면 홀씨가 둥글게 부푼 모습."""
    n = Net(seed)
    r = n.r
    for i in range(9):                                           # 톱니 잎
        a = 2*pi*i/9+.2
        d = np.array((math.cos(a), .85*math.sin(a), .30))
        U, V = np.meshgrid(LIN(-1, 1, 9), LIN(0, 1, 30), indexing='ij')
        half = .13*np.sin(np.clip(V*.95+.05, 0, 1)*pi)**.7*(.62+.50*np.abs(((V*6) % 1)-.35))
        e = np.array((-math.sin(a), .85*math.cos(a), 0))
        L = r.uniform(.72, .95)
        G = d*(L*V)[..., None]*(1, 1, 0)+e*(U*half)[..., None]+np.stack([0*V, 0*V, .30*np.sin(V*2.4)*L*.6+.03+.05*np.abs(U)], -1)
        k = lin('#5a8a38')*(.70+.35*V+.40*np.exp(-(U/.13)**2))[..., None]
        n.grid(G, np.clip(k, 0, 1), 'leaf', part=n.p+1, flip=False)
        n.grid(G-(0, 0, .008), np.clip(k*.65, 0, 1), 'leaf', part=n.p, flip=True)
    P = np.array(smooth([(0, 0, 0), (.05, .02, .8), (0, 0, 1.55)], 8))
    n.tube(P, LIN(.042, .034, len(P)), '#8fa858', 'leaf', 8)
    o = np.array((0, 0, 1.58))
    if puff:
        n.ball(tuple(o), .085, '#8a7a4a', 'soil', 12)
        for i in range(210):
            d = nrm(r.normal(0, 1, 3))
            q = o+d*.50
            n.rods([tuple(o+d*.07)], [tuple(q)], .0045, '#d8d4c4', 'cloth', 3)
            for j in range(6):
                g = nrm(np.cross(d, r.normal(0, 1, 3)))
                n.rods([tuple(q)], [tuple(q+g*.075+d*.035)], .0055, '#eeebe2', 'snow', 3)
    else:
        T = np.array(TOV, float)
        X_, Y_ = XV, np.array(UPV, float)
        for k in range(5):
            R_ = .46-.075*k
            m = 26-3*k
            for i in range(m):
                a = 2*pi*(i+.5*(k % 2))/m
                d = X_*math.cos(a)+Y_*math.sin(a)
                e = -X_*math.sin(a)+Y_*math.cos(a)
                U, V = np.meshgrid(LIN(-1, 1, 4), LIN(0, 1, 7), indexing='ij')
                G = o+d*(.05+(R_-.05)*V)[..., None]+e*(U*.042*(.6+.4*V))[..., None]+T*(.05*k+.05+(.10+.05*k)*np.sin(V*pi*.6))[..., None]
                n.grid(G, shade('#e0ac24', .72+.36*V+.05*k), 'cloth', part=n.p+1 if i == 0 else n.p, flip=False)
        n.ball(tuple(o-T*.06), (.16, .16, .14), '#6f8a42', 'leaf', 12)
    ob = n.bake()
    if puff:
        ob['calm'] = 1
    put(ob, x, y, z, 0, s)


def seeds(pts, seed=3):
    """바람에 날리는 민들레 홀씨."""
    n = Net(seed)
    r = n.r
    for x, y, z in pts:
        o = np.array((x, y, z))
        d = nrm(np.array((r.normal(0, .4), r.normal(0, .3), 1.)))
        n.rods([tuple(o)], [tuple(o+d*.22)], .008, '#cfc8b0', 'cloth', 4)
        n.ball(tuple(o), (.020, .020, .035), '#8a7a4a', 'soil', 6)
        for i in range(12):
            a = 2*pi*i/12
            e = nrm(np.cross(d, (1, .2, 0)))
            f = np.cross(d, e)
            n.rods([tuple(o+d*.22)], [tuple(o+d*.30+(e*math.cos(a)+f*math.sin(a))*.13)], .007, '#f0ede4', 'snow', 4)
    ob = n.bake()
    ob['air'] = .5


def treemound(x, y, z, r=1.7, h=1.0, lift=.75, seed=4):
    """뿌리째 떠서 들어 올린 둥근 흙덩이. 옆면에 흙켜와 뿌리가 보이고 위에는 잔디가 있다."""
    n = Net(seed)
    q = n.r
    a = LIN(0, 2*pi, 121)
    f = lambda k, t: fuzz(a*3+k, a*0+t*4, 1.5, seed, 4)
    T_ = LIN(0, 1, 26)
    R_ = np.stack([r*float(np.interp(t, [0, .2, .5, .8, 1], [.70, .98, 1.08, 1.0, .84]))*(1+.09*(f(1, t)-.5)) for t in T_])
    R_[:, -1] = R_[:, 0]
    Zz = lift+h*T_[:, None]
    band = np.floor(T_[:, None]*6+.8*np.stack([f(5, t) for t in T_])).astype(int) % 3
    k = np.stack([lin(c) for c in ('#8a6240', '#74502f', '#9a7248')])[band]*(.72+.5*np.stack([f(9, t) for t in T_]))[..., None]
    n.grid(G_(x+R_*np.cos(a), y+R_*.82*np.sin(a), z+Zz), np.clip(k, 0, 1), 'soil', flip=True)
    e = LIN(0, 1, 16)
    U = np.outer(e, np.ones_like(a))
    g = fuzz(U*np.cos(a)*7, U*np.sin(a)*7, 1.6, 6, 4)
    n.grid(G_(x+U*R_[-1]*np.cos(a), y+U*R_[-1]*.82*np.sin(a), z+lift+h+.10*(1-U**2)+.02*g), shade('#6f9440', .70+.5*g), 'grass', flip=False)
    m = 900
    b, d = q.uniform(0, 2*pi, m), np.sqrt(q.uniform(0, 1, m))
    P = np.stack([x+d*r*.84*np.cos(b), y+d*r*.84*.82*np.sin(b), z+lift+h+.10*(1-d*d)+.03], 1)
    n.leaves(P, nrm(np.stack([q.normal(0, .4, m), q.normal(-.1, .4, m), np.ones(m)], 1)), .12, np.clip(tone_(('#6f9440', '#83a84e', '#5a8036'), m, q), 0, 1), 'grass', None, .4, wide=.18)
    for i in range(26):                                          # 늘어진 뿌리
        c = 2*pi*i/26+q.uniform(-.1, .1)
        p = np.array((x+r*.86*math.cos(c), y+r*.70*math.sin(c), z+lift+h*q.uniform(.15, .6)))
        n.tube(np.array([p, p+(q.normal(0, .08), q.normal(0, .06)-.04, -.18), p+(q.normal(0, .14), q.normal(0, .1)-.05, -q.uniform(.3, .5))]), [.034, .022, .008], '#6a4a32', 'wood', 6)
    for u, v in ((-.62, -.5), (.62, -.5), (-.62, .5), (.62, .5), (0, -.72), (0, .6)):              # 떠받친 쇠기둥
        n.rods([(x+u*r, y+v*r*.82, z-.05)], [(x+u*r, y+v*r*.82, z+lift+.05)], .075, '#8a8f92', 'iron', 12)
        n.box((x+u*r, y+v*r*.82, z+.03), (.16, .16, .04), '#5f6468', 'iron', .01)
    for v in (-.5, .5):
        n.box((x, y+v*r*.82, z+lift-.02), (r*.80, .07, .06), '#8a8f92', 'iron', .01)
    n.bake()


# ------------------------------------------------------------------ 절과 박물관
def thousandbuddha(x, y, z, w=3.0, rows=4, cols=11, s=1.0):
    """층층이 모신 천 분의 작은 부처. 넓은 무릎과 모은 손, 옷 주름, 둥근 머리와 빛이 보인다."""
    n = Net(6)
    r = n.r
    g = 2*w/cols                                                 # 한 분이 앉는 너비
    u = g/.40
    for k in range(rows):
        h, d = .30+.56*u*k, .30*u*k
        n.box((0, d+.40*u, h-.05), (w+.08, .52*u, .050), '#7a3428', 'wood', .01)
        n.box((0, d-.125*u, h-.06), (w+.08, .012, .055), '#a88434', 'gold', .004)
        n.box((0, d+.30*u, h+.28*u), (w+.04, .012, .30*u), '#4f1f1a', 'wood', .002)
        for i in range(cols):
            c = tuple(np.clip(lin('#d6c7a6')*r.uniform(.86, 1.10), 0, 1)) if (i*7+k*3) % 9 else '#c9a24a'
            kd = 'soil' if (i*7+k*3) % 9 else 'gold'
            dk = tuple(np.clip((lin(c) if isinstance(c, str) else np.array(c))*.62, 0, 1))
            o = np.array((-w+g*(i+.5), d+.10*u, h))
            q = n.p+1
            n.ball(tuple(o+np.array((0, -.02, .055))*u), (.165*u, .105*u, .060*u), c, kd, 14, part=q)       # 가부좌한 무릎
            n.ball(tuple(o+np.array((0, .01, .175))*u), (.108*u, .076*u, .130*u), c, kd, 14, part=q)
            n.ball(tuple(o+np.array((0, .01, .255))*u), (.120*u, .070*u, .050*u), c, kd, 12, part=q)        # 어깨
            for e in (-1, 1):
                n.tube(np.stack([o+np.array(v)*u for v in ((e*.112, 0, .25), (e*.138, -.03, .16), (e*.085, -.090, .105), (e*.01, -.108, .10))]), .030*u, c, kd, 7, part=q)
            n.tube(np.stack([o+np.array(v)*u for v in ((-.075, -.045, .27), (.0, -.082, .19), (.085, -.062, .125))]), .012*u, dk, kd, 5, part=q)      # 비스듬한 옷깃
            n.ball(tuple(o+np.array((0, -.008, .372))*u), (.060*u, .062*u, .074*u), c, kd, 14, part=q)
            n.ball(tuple(o+np.array((0, .012, .402))*u), (.064*u, .062*u, .056*u), dk, kd, 12, part=q)
            n.ball(tuple(o+np.array((0, .012, .462))*u), (.027*u, .027*u, .024*u), dk, kd, 8, part=q)
            for e in (-1, 1):
                n.ball(tuple(o+np.array((e*.024, -.066, .374))*u), (.012*u, .006*u, .005*u), '#4a3a30', 'soil', 6, part=q)
            t = LIN(0, 2*pi, 25)
            n.tube(np.stack([o[0]+.118*u*np.cos(t), np.full(25, d+.17*u), h+.375*u+.118*u*np.sin(t)], 1), .013*u, '#c9a24a', 'gold', 5, cap=False)
    H_ = .30+.56*u*(rows-1)+.62*u
    for q in (-1, 1):
        n.box((q*(w+.14), .15*u*(rows-1)+.2*u, H_/2), (.07, .15*u*(rows-1)+.42*u, H_/2), '#6a2c22', 'wood', .01)
    n.box((0, .30*u*(rows-1)+.46*u, H_/2), (w+.20, .05, H_/2), '#6a2c22', 'wood', .012)
    n.box((0, .30*u*(rows-1)+.44*u, H_+.03), (w+.24, .10, .05), '#8a3a2c', 'wood', .012)
    put(n.bake(), x, y, z, 0, s)


def slabmuseum(x, y, z, s=1.0, c='#a9a396', glass='#5f7f88'):
    """화강석 덩어리를 층층이 포갠 박물관."""
    n = Net(5)
    r = n.r
    for cx, cy, w, d, h0, h1 in ((0, .35, 3.0, 1.15, 0, .82), (-.35, .45, 2.35, .95, .94, 1.66), (.30, .55, 1.70, .78, 1.78, 2.42)):
        n.box((cx, cy, (h0+h1)/2), (w, d, (h1-h0)/2), c, 'granite', .015)
        for i in range(int((h1-h0)/.17)):                        # 돌판 줄눈
            z_ = h0+.085+.17*i
            a = -w+.02
            while a < w-.05:
                k = min(r.uniform(.30, .62), w-a-.02)
                n.box((cx+a+k/2, cy-d-.006, z_), (k/2-.008, .010, .078), mul(c, r.uniform(.80, 1.14)), 'granite', .006)
                a += k
        n.box((cx, cy, h1+.03), (w+.10, d+.10, .045), mul(c, .84), 'granite', .012)
        for q in (-1, 1):                                        # 옥상 턱
            n.box((cx, cy+q*(d+.06), h1+.115), (w+.10, .045, .05), mul(c, 1.02), 'granite', .008)
            n.box((cx+q*(w+.06), cy, h1+.115), (.045, d+.10, .05), mul(c, 1.02), 'granite', .008)
        U, V = np.meshgrid(LIN(-w, w, 80), LIN(-d, d, 30), indexing='ij')
        n.grid(G_(cx+U, cy+V, h1+.085), shade('#8f8a7c', .60+.75*fuzz(U*9, V*9, 1.4, 4, 3)), 'granite', flip=False)
        for q in (-.66, -.40, .52, .74):
            n.box((cx+q*w, cy-d*.55, h1+.13), (.17, .24, .05), '#6f98a4', 'glass', .012, 0, .0)
        m = int(w*2/.9)
        for i in range(m):
            a = cx-w+.45+(2*w-.9)*i/max(1, m-1)
            n.box((a, cy-d-.020, (h0+h1)/2), (.13, .012, (h1-h0)*.30), glass if i % 3 else '#f0d090', 'glass' if i % 3 else 'glow', .004)
    n.box((0, -.86, .40), (.62, .05, .36), glass, 'glass', .006)
    n.box((0, -1.12, .84), (.90, .34, .045), mul(c, .9), 'granite', .01)
    for q in (-.72, .72):
        n.box((q, -1.38, .41), (.07, .07, .41), c, 'granite', .008)
    for i in range(3):
        n.box((0, -1.50-.13*i, .12-.04*i), (1.0+.06*i, .075, .035), '#b8b2a4', 'granite', .006)
    put(n.bake(), x, y, z, 0, s)


def flowerbear(x, y, z, s=1.0, seed=4):
    """노랗고 흰 국화를 촘촘히 심어 빚은 곰 모양 꽃 장식. 안쪽 틀과 푸른 잎이 사이로 비친다."""
    n = Net(seed)
    r = n.r
    Y, W, G = ('#d8a428', '#e8bc3c', '#c8901e'), ('#ece6d8', '#e0d8c4'), ('#4f7a38', '#64904a')
    parts = [((0, .05, 1.05), (.86, .66, .92), Y), ((0, -.42, .98), (.52, .28, .60), W), ((0, -.04, 2.42), (.74, .62, .64), Y), ((0, -.56, 2.26), (.30, .22, .22), W),
             ((-.58, .05, 2.96), (.25, .18, .25), Y), ((.58, .05, 2.96), (.25, .18, .25), Y), ((-.86, -.22, 1.45), (.27, .28, .54), Y), ((.86, -.22, 1.45), (.27, .28, .54), Y),
             ((-.50, -.50, .30), (.36, .52, .30), Y), ((.50, -.50, .30), (.36, .52, .30), Y), ((-.50, -1.0, .32), (.22, .08, .22), W), ((.50, -1.0, .32), (.22, .08, .22), W)]
    for c, q, col in parts:
        c, q = np.array(c), np.array(q)
        n.ball(tuple(c), tuple(q*.95), '#3f6430', 'leaf', 26)
        area = float((q[0]*q[1]*q[2])**(2/3))
        m = int(300*area)
        d = nrm(r.normal(0, 1, (m, 3)))
        d = d[d[:, 1] < .55]
        n.leaves(c+d*q*.98, d, .085, np.clip(tone_(G, len(d), r), 0, 1), 'leaf', None, .5, wide=.6)
        k = nrm(r.normal(0, 1, (int(760*area)+14, 3)))
        k = k[k[:, 1] < .45]
        for v in k:                                              # 국화 한 송이씩
            p = c+v*q*1.02
            t = nrm(v/q)
            e = nrm(np.cross(t, (.2, .3, 1.)))
            f = np.cross(t, e)
            R_ = r.uniform(.060, .085)
            a = LIN(0, 2*pi, 23)
            sc = 1+.16*np.cos(a*9)
            cc = lin(col[int(r.integers(len(col)))])*r.uniform(.85, 1.2)
            V = np.array((0, .45, .8, 1.))
            H_ = np.array((.55, .60, .35, .05))*R_
            Gd = p+np.outer(V*R_, np.cos(a)*sc)[..., None]*e+np.outer(V*R_, np.sin(a)*sc)[..., None]*f+H_[:, None, None]*t
            n.grid(Gd, np.clip(cc*np.array((.72, .95, 1.05, .9))[:, None, None]*np.ones((4, 23, 3)), 0, 1), 'cloth', part=n.p+1, flip=False)
    for u in (-1, 1):
        n.ball((u*.24, -.60, 2.56), (.062, .05, .070), '#1f1a18', 'glaze', 12)
    n.ball((0, -.78, 2.32), (.090, .06, .065), '#1f1a18', 'glaze', 12)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 역과 과학관, 모노레일
def trainshed(z, x0, x1, y, w=1.5, h=2.3, m=8, glass='#8fb0b8'):
    """쇠 아치에 유리를 얹은 승강장 지붕."""
    n = Net(4)
    b = z(0, y)
    X = LIN(x0, x1, m)
    A = LIN(.12, pi-.12, 25)
    arc = lambda a: (y-w*np.cos(a), b+h*.62+h*.42*np.sin(a))
    for x in X:
        ya, za = arc(A)
        n.tube(np.stack([np.full(25, x), ya, za], 1), .055, '#d4d8d8', 'iron', 8)
        for q in (0, -1):
            n.rods([(x, ya[q], b)], [(x, ya[q], za[q])], .060, '#d4d8d8', 'iron', 9)
            n.box((x, ya[q], b+.05), (.11, .11, .06), '#a59b8d', 'granite', .012)
    U, V = np.meshgrid(LIN(x0-.15, x1+.15, 60), LIN(.16, pi-.16, 24), indexing='ij')
    ya, za = arc(V)
    seam = (np.abs((((U-x0)/(x1-x0)*(m-1)*3) % 1)-.5) > .46) | (np.abs(((V*3.2) % 1)-.5) > .46)
    T = np.where(seam[..., None], lin('#d4d8d8'), lin(glass)*(.86+.24*fuzz(U*1.2, V*2, 1.5, 4, 4))[..., None])
    n.grid(G_(U, ya, za+.05), np.clip(T, 0, 1), 'glass', flip=True)
    n.grid(G_(U, ya, za+.03), mul(glass, .6), 'glass', part=n.p, flip=False)
    n.bake()


def planetarium(x, y, z, s=1.0, seed=5):
    """밤하늘과 별자리를 그려 넣은 둥근 지붕의 천체 투영관. 아래에는 유리문과 창이 둘렸다."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(2.06, 0), (2.06, .70), (2.16, .74), (2.16, .84), (1.98, .86)], '#c9c4b8', 'plaster', seg=96, k=40)
    for i in range(30):
        t = 2*pi*i/30
        lit_ = i % 4 == 1
        n.box((2.07*math.cos(t), 2.07*math.sin(t), .40), (.135, .012, .19), '#f0d090' if lit_ else '#5f7f88', 'glow' if lit_ else 'glass', .003, t+pi/2)
    A, B_ = np.meshgrid(LIN(0, 2*pi, 181), LIN(0, pi/2, 60), indexing='ij')
    D_ = G_(np.cos(A)*np.cos(B_), np.sin(A)*np.cos(B_), np.sin(B_))
    milky = np.exp(-((D_[..., 0]*.75+D_[..., 2]*.55-.30+.16*(fuzz(D_[..., 1]*2, D_[..., 0]*2, 1.4, 7, 4)-.5))/.17)**2)
    sky = lin('#1c2850')*(.70+.70*fuzz(D_[..., 0]*2.2+2, D_[..., 2]*2.2, 1.5, 4, 5))[..., None]+lin('#8a86b8')*(milky*(.25+.55*fuzz(D_[..., 0]*6, D_[..., 2]*6, 1.5, 9, 4)))[..., None]
    seam = (np.abs(((A/(2*pi)*18) % 1)-.5) > .475) | (np.abs(((B_/(pi/2)*5) % 1)-.5) > .475)
    n.grid(D_*2.0+(0, 0, .82), np.clip(np.where(seam[..., None], lin('#4a5a88'), sky), 0, 1), 'glaze', flip=False)
    up = nrm(np.array((-.05, -.62, .78)))                        # 보는 쪽을 가운데로 별자리를 편다
    e = nrm(np.cross((0, 0, 1.), up))
    f = np.cross(up, e)
    at_ = lambda u, v: nrm(up*math.cos(math.hypot(u, v))+(e*u+f*v)*(math.sin(math.hypot(u, v))/max(1e-6, math.hypot(u, v))))*2.03+(0, 0, .82)
    for i in range(170):
        u, v = r.uniform(-1.3, 1.3), r.uniform(-.75, .85)
        q = at_(u, v)
        if q[2] > .95:
            n.ball(tuple(q), r.choice((.016, .022, .030, .042), p=(.45, .3, .17, .08)), '#f6efd4', 'glow', 6)
    for S_ in ([(-.95, .10), (-.74, .26), (-.55, .20), (-.36, .30), (-.18, .16), (-.20, -.06), (-.42, -.02), (-.36, .30)], [(.20, .52), (.38, .34), (.55, .46), (.74, .28), (.92, .40)], [(.25, -.30), (.42, -.08), (.60, -.18), (.50, -.42), (.25, -.30)]):
        P = [at_(*q) for q in S_]
        for q in P:
            n.ball(tuple(q), .058, '#fbf4d0', 'glow', 9)
        for q, w in zip(P[:-1], P[1:]):
            n.rods([tuple(q)], [tuple(w)], .013, '#b8c8e4', 'glow', 5)
    n.box((0, -2.14, .42), (.42, .12, .42), '#b8b2a4', 'granite', .02)
    n.box((0, -2.27, .38), (.32, .012, .33), '#5f7f88', 'glass', .004)
    n.box((0, -2.28, .38), (.014, .014, .33), '#d4d8d8', 'iron', .002)
    n.box((0, -2.42, .86), (.60, .32, .035), '#d4d8d8', 'iron', .01)
    put(n.bake(), x, y, z, 0, s)


def monorail(P, z, h=1.7, cars=((.10, '#4f8a4a'), (.55, '#c8803a')), closed=True, c='#d0b060'):
    """숲 위로 돌아가는 한 줄 궤도와 작은 차."""
    n = Net(4)
    Q = np.array(smooth([tuple(p) for p in P]+([tuple(P[0])] if closed else []), 16))
    if Q.shape[1] == 2:
        Q = np.concatenate([Q, np.full((len(Q), 1), h)], 1)
    n.tube(Q, .095, c, 'iron', 10, cap=not closed)
    n.tube(Q-(0, 0, .13), .050, mul(c, .6), 'iron', 7, cap=not closed)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    for t in LIN(0, 1, 11)[:-1]:
        p = np.array([np.interp(t*L[-1], L, Q[:, k]) for k in range(3)])
        n.rods([(p[0], p[1], float(z(p[0], p[1]))-.05)], [tuple(p-(0, 0, .10))], .062, '#b8b4a8', 'iron', 10)
        n.box((p[0], p[1], float(z(p[0], p[1]))+.03), (.15, .15, .05), '#a59b8d', 'granite', .012)
    n.bake()
    for t, col in cars:
        k = Net(5)
        for i in range(3):
            u = (t*L[-1]+.86*i) % L[-1]
            p = np.array([np.interp(u, L, Q[:, j]) for j in range(3)])
            q = np.array([np.interp((u+.05) % L[-1], L, Q[:, j]) for j in range(3)])
            a = math.atan2(q[1]-p[1], q[0]-p[0])
            o = (p[0], p[1], p[2]+.40)
            k.box(o, (.36, .25, .27), col, 'glaze', .07, a)
            k.box((o[0], o[1], o[2]+.08), (.30, .262, .115), '#4f6f78', 'glass', .02, a)
            k.box((o[0], o[1], o[2]-.12), (.365, .256, .030), '#e8e2d0', 'glaze', .008, a)
            k.box((o[0], o[1], o[2]+.285), (.31, .21, .025), '#e8e2d0', 'glaze', .012, a)
            for w in (-.10, 0, .10):
                k.box((o[0]+w*math.cos(a), o[1]+w*math.sin(a), o[2]+.08), (.012, .266, .118), '#e8e2d0', 'glaze', .002, a)
        k.bake()


def accelring(x, y, z, s=1.0):
    """빛을 만드는 둥근 고리 모양 연구소. 골이 진 쇠지붕과 유리 띠창이 있다."""
    n = Net(5)
    a = LIN(0, 2*pi, 181)
    for r0, r1, h0, h1 in ((1.95, 3.05, 0, .74),):
        for r_, fl in ((r1, True), (r0, False)):
            n.grid(G_(np.stack([r_*np.cos(a)]*2), np.stack([r_*.86*np.sin(a)]*2), np.array((h0, h1))[:, None]), '#c9c4b8', 'plaster', flip=fl)
        for i in range(56):
            t = 2*pi*i/56
            lit_ = i % 5 == 0
            n.box((r1*1.004*math.cos(t), r1*.864*math.sin(t), .42), (.12, .012, .13), '#f0d090' if lit_ else '#5f7f88', 'glow' if lit_ else 'glass', .003, math.atan2(.86*math.sin(t), math.cos(t))+pi/2)
        q = LIN(0, 1, 16)
        R_ = r0-.06+(r1-r0+.12)*q
        H_ = h1+.30*np.sin(q*pi)**.8
        rib = .80+.24*(np.abs(((a*19) % 1)-.5) < .40)
        n.grid(G_(np.outer(R_, np.cos(a)), .86*np.outer(R_, np.sin(a)), H_[:, None]), shade('#a8b2b6', (.86+.16*np.sin(q*pi))[:, None]*rib), 'iron', flip=False)
    b = Net(6)
    P = np.array([(2.50*math.cos(t), 2.50*.86*math.sin(t), 1.10) for t in a])                 # 고리를 도는 빛
    b.tube(P, .045, '#f0e2a0', 'glow', 8, cap=False)
    for i in range(18):
        t = 2*pi*i/18
        b.ball((2.50*math.cos(t), 2.15*math.sin(t), 1.12), .085, '#f8efc0', 'glow', 10)
    for i in range(6):                                           # 빛줄기를 뽑는 창고
        t = 2*pi*(i+.5)/6
        d = np.array((math.cos(t+.9), math.sin(t+.9)))
        o = np.array((3.0*math.cos(t), 2.6*math.sin(t)))
        n.box((o[0]+d[0]*.30, o[1]+d[1]*.30, .26), (.42, .16, .24), '#d0cabc', 'plaster', .02, t+.9)
        n.box((o[0]+d[0]*.30, o[1]+d[1]*.30, .52), (.44, .18, .025), '#8a9498', 'iron', .008, t+.9)
    put(n.bake(), x, y, z, 0, s)
    put(b.bake(), x, y, z, 0, s)


def tower83(x, y, z, s=1.0, c='#d4d0c6'):
    """네 다리가 모여 솟은 전망탑."""
    n = Net(6)
    for i in range(4):
        a = pi/4+i*pi/2
        P = np.array(smooth([(1.05*math.cos(a), 1.05*math.sin(a), 0), (.62*math.cos(a), .62*math.sin(a), 1.1), (.34*math.cos(a), .34*math.sin(a), 2.4), (.30*math.cos(a), .30*math.sin(a), 3.5)], 9))
        n.tube(P, LIN(.17, .10, len(P)), c, 'plaster', 14)
        n.box((1.05*math.cos(a), 1.05*math.sin(a), .07), (.26, .26, .09), '#a59b8d', 'granite', .015, a)
    n.rods([(0, 0, 0)], [(0, 0, 3.6)], .20, mul(c, .9), 'plaster', 24)
    for h in (.9, 1.7, 2.5, 3.2):
        R_ = float(np.interp(h, [0, 1.1, 2.4, 3.5], [1.05, .62, .34, .30]))
        n.tube(np.array([(R_*math.cos(t), R_*math.sin(t), h) for t in LIN(0, 2*pi, 41)]), .050, mul(c, .92), 'plaster', 9, cap=False)
    for i in range(9):
        n.box((0, -.205, .5+.33*i), (.05, .012, .08), '#5f7f88', 'glass', .002)
    deck_(n, 3.45, .98, roof='#5f7f98')
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 바다와 장터
def warship(x, y, z, s=1.0, rz=0.0, c='#8a959b'):
    """함포와 레이더 돛대를 갖춘 군함."""
    n = Net(5)
    L = 3.1
    U, V = np.meshgrid(LIN(-1, 1, 90), LIN(0, 1, 16), indexing='ij')
    w = .56*np.interp(U, [-1, -.94, -.7, .45, .80, .96, 1], [.62, .84, 1, .96, .58, .16, .02])
    f = np.interp(V, [0, .3, 1], [.62, .84, 1.0])
    top = .60+.30*np.clip((U-.25)/.75, 0, 1)**1.4
    bow = .28*np.clip(U-.5, 0, 1)*V
    for q in (-1, 1):
        T = np.where((V < .20)[..., None], lin('#7a3630'), lin(c))*(.86+.18*fuzz(U*7, V*3, 1.6, 4, 4))[..., None]
        T = np.where((np.abs(V-.22) < .025)[..., None], lin('#2f363c'), T)
        n.grid(G_(U*L+bow, q*w*f, V*top), np.clip(T, 0, 1), 'glaze', flip=q > 0)
    n.grid(G_(U[:, :2]*L+bow[:, -1:], np.concatenate([-w[:, :1], w[:, :1]], 1), top[:, :2]-.03), '#5f6a6e', 'iron', flip=False)
    n.box((-L+.02, 0, .34), (.03, .34, .26), c, 'glaze', .01)
    for cx, w_, d, a, b in ((-.15, 1.10, .40, .62, 1.02), (.25, .52, .34, 1.02, 1.42), (-.85, .42, .30, 1.02, 1.30)):
        n.box((cx, 0, (a+b)/2), (w_, d, (b-a)/2), c, 'glaze', .03)
    n.box((.70, 0, 1.24), (.085, .30, .075), '#3f5560', 'glass', .01)
    for i in range(9):
        for q in (-1, 1):
            n.ball((-1.05+.22*i, q*.402, .82), (.036, .010, .036), '#3f5560', 'glass', 8)
    n.rods([(1.42, 0, .74)], [(1.42, 0, .94)], .24, c, 'glaze', 24)      # 함포
    n.ball((1.42, 0, .98), (.24, .22, .18), c, 'glaze', 18)
    n.rods([(1.60, 0, 1.02)], [(2.32, 0, 1.18)], .034, '#5f6a6e', 'iron', 9)
    n.rods([(-.85, 0, 1.30)], [(-.85, 0, 1.72)], .15, '#6f7a80', 'iron', 18)
    n.rods([(-.85, 0, 1.66)], [(-.85, 0, 1.75)], .155, '#2f363c', 'iron', 18)
    for q in (-1, 1):                                            # 격자 돛대
        n.rods([(.02, q*.16, 1.42), (.38, q*.16, 1.42)], [(.18, q*.04, 2.42), (.22, q*.04, 2.42)], .024, '#6f7a80', 'iron', 6)
    for h in (1.65, 1.90, 2.15):
        n.rods([(.10, -.12, h), (.10, .12, h)], [(.30, .10, h), (.30, -.10, h)], .013, '#6f7a80', 'iron', 5)
    n.box((.20, 0, 2.02), (.03, .34, .02), '#6f7a80', 'iron', .004)
    n.box((.20, -.02, 2.48), (.025, .30, .055), '#4f595e', 'iron', .008, .3)
    n.ball((-.35, 0, 1.52), (.15, .15, .17), '#d4d6d2', 'glaze', 16)
    for u in LIN(-2.9, 2.7, 17):                                 # 난간
        k = float(np.interp(u/L, [-1, -.94, -.7, .45, .80, .96, 1], [.62, .84, 1, .96, .58, .16, .02]))*.56*.95
        t = .60+.30*max(0, (u/L-.25)/.75)**1.4
        for q in (-1, 1):
            n.rods([(u, q*k, t)], [(u, q*k, t+.16)], .008, '#c4c8c8', 'iron', 4)
    n.rods([(-2.95, 0, .6)], [(-2.95, 0, 1.25)], .014, '#c4c8c8', 'iron', 5)
    put(n.bake(), x, y, z, rz, s)


def cruiseboat(x, y, z, s=1.0, rz=0.0, c='#e4e0d6', band='#3f6a94'):
    """두 층짜리 하얀 유람선."""
    n = Net(5)
    L = 2.3
    U, V = np.meshgrid(LIN(-1, 1, 70), LIN(0, 1, 14), indexing='ij')
    w = .60*np.interp(U, [-1, -.95, -.7, .5, .84, .97, 1], [.70, .88, 1, .98, .62, .18, .02])
    f = np.interp(V, [0, .3, 1], [.66, .88, 1.0])
    top = .52+.16*np.clip((U-.4)/.6, 0, 1)**1.5
    for q in (-1, 1):
        T = np.where((np.abs(V-.72) < .10)[..., None], lin(band), np.where((V < .26)[..., None], lin('#7a3630'), lin(c)))*np.ones(U.shape+(3,))
        n.grid(G_(U*L+.2*np.clip(U-.5, 0, 1)*V, q*w*f, V*top), np.clip(T, 0, 1), 'glaze', flip=q > 0)
    n.grid(G_(U[:, :2]*L+.2*np.clip(U[:, :2]-.5, 0, 1), np.concatenate([-w[:, :1], w[:, :1]], 1), top[:, :2]-.03), '#a88460', 'wood', flip=False)
    n.box((-L+.02, 0, .30), (.03, .40, .22), c, 'glaze', .01)
    for cx, w_, d, a, b in ((-.30, 1.55, .44, .50, .98),):
        n.box((cx, 0, (a+b)/2), (w_, d, (b-a)/2), c, 'glaze', .03)
        for i in range(9):
            for q in (-1, 1):
                n.box((cx-w_+.19+.34*i, q*(d+.004), (a+b)/2+.03), (.125, .010, .125), '#4f6f78' if (i+q) % 4 else '#f0d090', 'glass' if (i+q) % 4 else 'glow', .012)
    n.box((-.30, 0, 1.0), (1.70, .54, .030), '#d0cabc', 'plaster', .010)
    n.box((.80, 0, 1.24), (.34, .34, .22), c, 'glaze', .03)               # 조타실
    n.box((1.145, 0, 1.28), (.012, .28, .11), '#4f6f78', 'glass', .008)
    n.box((.80, 0, 1.48), (.42, .42, .028), band, 'glaze', .010)
    for u in LIN(-1.95, .35, 12):
        for q in (-1, 1):
            n.rods([(u, q*.50, 1.02)], [(u, q*.50, 1.26)], .012, '#c4c8c8', 'iron', 5)
    for q in (-1, 1):
        for h in (1.14, 1.26):
            n.rods([(-1.95, q*.50, h)], [(.35, q*.50, h)], .012, '#c4c8c8', 'iron', 5)
    for i in range(5):                                           # 갑판 의자
        for q in (-.22, .22):
            n.box((-1.65+.42*i, q, 1.10), (.09, .14, .02), '#7d5636', 'wood', .005)
            n.box((-1.74+.42*i, q, 1.20), (.012, .14, .09), '#7d5636', 'wood', .005)
    n.rods([(-2.15, 0, .5)], [(-2.15, 0, 1.15)], .014, '#8a6240', 'wood', 6)
    put(n.bake(), x, y, z, rz, s)


def mulhoe(x, y, z, s=1.0, seed=4):
    """새콤한 붉은 육수에 회와 채소, 얼음을 띄운 물회 한 그릇."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(.42, 0), (.46, .08), (.44, .12), (1.05, .42), (1.40, .74), (1.44, .78), (1.36, .76), (1.0, .46)], '#d8d4c8', 'glaze', seg=72, k=44)
    a, q = LIN(0, 2*pi, 73), LIN(0, 1.27, 12)
    n.grid(G_(np.outer(q, np.cos(a)), np.outer(q, np.sin(a)), .66+.008*np.sin(np.outer(q, np.cos(a))*13)), shade('#a8361c', .74+.42*fuzz(np.outer(q, np.cos(a))*3, np.outer(q, np.sin(a))*3, 1.5, 4, 4)), 'glaze', flip=False)
    for i in range(22):                                          # 얇게 썬 회
        t, d = r.uniform(0, 2*pi), .85*math.sqrt(r.uniform())
        U, V = np.meshgrid(LIN(-1, 1, 9), LIN(-1, 1, 6), indexing='ij')
        g = r.uniform(0, pi)
        e, f = np.array((math.cos(g), math.sin(g), .1)), np.array((-math.sin(g), math.cos(g), .05))
        G = np.array((d*math.cos(t), d*math.sin(t), .71+.16*(1-(d/.9)**2)))+e*(U*.23)[..., None]+f*(V*.095)[..., None]+np.stack([0*U, 0*U, .05*np.cos(U*2)], -1)
        k = lin('#e0cfc2')*(.86+.14*np.cos(U*9))[..., None]
        k = np.where((V > .55)[..., None], lin('#b85a50'), k)
        n.grid(G, np.clip(k, 0, 1), 'glaze', part=n.p+1, flip=False)
        n.grid(G-(0, 0, .014), np.clip(k*.7, 0, 1), 'glaze', part=n.p, flip=True)
    for i in range(170):                                         # 오이와 배, 양배추 채
        t, d = r.uniform(0, 2*pi), 1.0*math.sqrt(r.uniform())
        g = r.uniform(0, pi)
        p = np.array((d*math.cos(t), d*math.sin(t), .70+.17*(1-(d/1.05)**2)+r.uniform(0, .05)))
        e = np.array((math.cos(g), math.sin(g), r.uniform(-.2, .2)))*r.uniform(.09, .17)
        n.rods([tuple(p-e)], [tuple(p+e)], .014, ('#6f9a48', '#e4e0c8', '#8a5a80', '#c86a2c')[int(r.integers(4))], 'glaze', 5)
    for i in range(9):
        t, d = r.uniform(0, 2*pi), r.uniform(.6, 1.05)
        n.box((d*math.cos(t), d*math.sin(t), .70), (.080, .080, .065), '#cfe0e4', 'glass', .016, r.uniform(0, 1.5), r.uniform(-.2, .2))
    n.ball((.05, -.05, .93), (.24, .20, .13), '#ece8dc', 'glaze', 18)
    n.ball((.05, -.12, 1.00), (.13, .10, .085), '#e0a028', 'glaze', 16)
    for i in range(90):
        t, d = r.uniform(0, 2*pi), .95*math.sqrt(r.uniform())
        n.ball((d*math.cos(t), d*math.sin(t), .76+.18*(1-(d/1.05)**2)), (.017, .012, .010), '#e8dcb8', 'glaze', 5)
    put(n.bake(), x, y, z, 0, s)


def shellmound(x, y, z, rx=1.6, ry=1.1, h=1.7, m=620, seed=5):
    """켜켜이 쌓인 조개무지."""
    n = Net(seed)
    r = n.r
    a, q = LIN(0, 2*pi, 61), LIN(0, 1, 16)
    n.grid(G_(x+rx*.93*np.outer(q, np.cos(a)), y+ry*.93*np.outer(q, np.sin(a)), z+h*.93*(1-q[:, None]**2.1)), '#8a7862', 'soil', flip=False)
    cols = ('#d8cfbc', '#c4b49c', '#e0d8c8', '#b8a08a', '#a89a8c', '#cbb8a8')
    for i in range(m):
        t, d = r.uniform(0, 2*pi), math.sqrt(r.uniform())
        p = np.array((x+rx*d*math.cos(t), y+ry*d*math.sin(t), z+h*(1-d**2.1)+.02))
        nn = nrm(np.array((math.cos(t)*d*h/rx*1.5, math.sin(t)*d*h/ry*1.5, .8))+r.normal(0, .35, 3))
        e = nrm(np.cross(nn, r.normal(0, 1, 3)))
        f = np.cross(nn, e)
        k = r.uniform(.075, .15)
        U, V = np.meshgrid(LIN(-1, 1, 13), LIN(0, 1, 6), indexing='ij')                     # 부챗살 껍데기
        ang = U*1.15
        rad = k*(.12+.95*V)
        G = p+e*(np.sin(ang)*rad)[..., None]+f*(np.cos(ang)*rad-k*.5)[..., None]+nn*(k*.34*np.sin(V*pi*.75)*(1-.4*U*U)*(1+.10*np.cos(U*22)))[..., None]
        c = lin(cols[int(r.integers(6))])*r.uniform(.78, 1.12)
        n.grid(G, np.clip(c*(.82+.16*np.cos(U*22)-.14*(np.abs(((V*4) % 1)-.5) < .16))[..., None], 0, 1), 'glaze', part=n.p+1, flip=bool(r.integers(2)))
    n.bake()


def pouch(x, y, z, s=1.0, c='#8a2f4a', seed=4):
    """약초를 담은 커다란 비단 복주머니. 주름과 끈, 수놓은 무늬가 있다."""
    n = Net(seed)
    r = n.r
    a, v = LIN(0, 2*pi, 145), LIN(0, 1, 80)
    W = np.interp(v, [0, .04, .20, .45, .64, .74, .80, .90, 1], [.02, .72, 1.18, 1.16, .80, .44, .40, .62, .74])
    fold = np.interp(v, [0, .3, .55, .75, 1], [.0, .015, .05, .13, .16])
    R_ = W[:, None]*(1+fold[:, None]*np.cos(a*17+.6*np.sin(a*3)))
    H_ = 2.7*np.interp(v, [0, .04, .2, .45, .64, .74, .8, .9, 1], [0, .01, .16, .42, .60, .69, .73, .83, .92])
    f = fuzz(np.broadcast_to(a[None]*9, (80, 145)), np.broadcast_to(v[:, None]*30, (80, 145)), 1.5, 4, 3)
    T = lin(c)*(.72+.22*np.cos(a*17+.6*np.sin(a*3))*fold[:, None]*5+.24*f)[..., None]
    u = np.angle(np.exp(1j*(a+pi/2)))
    X, Y = u[None]*W[:, None], H_[:, None]-1.05
    rr, th = np.hypot(X, Y), np.arctan2(Y, X)
    petal = (rr < .34+.13*np.cos(th*5)) & (np.abs(u[None]) < 1.2)
    core = (rr < .11) & (np.abs(u[None]) < 1.2)
    vine = (np.abs(rr-.62-.05*np.sin(th*8)) < .028) & (np.abs(u[None]) < 1.2)
    T = np.where(petal[..., None], lin('#e0b8a8')*(.80+.3*f)[..., None], T)
    T = np.where(core[..., None], lin('#d8a83c'), T)
    T = np.where(vine[..., None], lin('#c9a03c'), T)
    n.grid(G_(R_*np.cos(a), R_*.86*np.sin(a), H_[:, None]*np.ones_like(a)), np.clip(T, 0, 1), 'cloth', flip=True)
    for h, k in ((1.90, .455), (1.97, .44)):
        n.tube(np.array([(k*math.cos(t), .86*k*math.sin(t), h) for t in LIN(0, 2*pi, 49)]), .045, '#c9a03c', 'cloth', 8, cap=False)
    for q in (-1, 1):                                            # 매듭 끈과 술
        P = np.array(smooth([(q*.10, -.42, 1.94), (q*.42, -.72, 1.72), (q*.55, -.98, 1.25), (q*.46, -1.06, .92)], 7))
        n.tube(P, .036, '#c9a03c', 'cloth', 8)
        n.ball(tuple(P[-1]), .075, '#a8382c', 'glaze', 12)
        for i in range(16):
            t = 2*pi*i/16
            n.rods([(P[-1][0]+.03*math.cos(t), P[-1][1]+.03*math.sin(t), P[-1][2]-.05)], [(P[-1][0]+.075*math.cos(t), P[-1][1]+.075*math.sin(t), P[-1][2]-.42)], .013, '#c9a03c', 'cloth', 4)
    n.ball((0, 0, 2.36), (.42, .36, .16), '#6a5a34', 'soil', 16)
    for i in range(22):                                          # 삐죽 나온 약초
        t, d = r.uniform(0, 2*pi), r.uniform(.05, .40)
        p = np.array((d*math.cos(t), .86*d*math.sin(t), 2.36))
        g = np.array((math.cos(t)*.45, .4*math.sin(t), 1.))
        L = r.uniform(.42, .85)
        if i % 3 == 0:
            n.tube(np.array([p, p+g*L*.5, p+g*L+(.05, 0, .04)]), [.040, .034, .012], '#b88a54', 'wood', 7)
        else:
            q = p+g*L*.75
            n.tube(np.array([p, q]), .014, '#6f8a42', 'leaf', 5)
            for j in range(7):
                leafblade(n, p+(q-p)*(.35+.65*j/6), np.array((math.cos(t+(-1)**j*1.3), math.sin(t+(-1)**j*1.3), .5)), .20, .055, ('#5f8a42', '#7a9a4a')[j % 2])
            if i % 3 == 1:
                n.ball(tuple(q+(0, 0, .05)), (.075, .075, .06), ('#d8a83c', '#c87a90', '#8d6cc4')[i % 3], 'cloth', 9)
    put(n.bake(), x, y, z, 0, s)


def mintpress(x, y, z, s=1.0, seed=4):
    """동전을 찍어 내는 무쇠 압인기. 커다란 바퀴와 동전이 쏟아지는 미끄럼판이 달렸다."""
    n = Net(seed)
    r = n.r
    g = '#3f5a50'
    n.box((0, 0, .12), (1.15, .85, .13), '#4a4d50', 'iron', .03)
    for q in (-1, 1):
        n.box((q*.62, .05, 1.05), (.17, .46, .86), g, 'glaze', .05)
    n.box((0, .05, 1.98), (.85, .52, .24), g, 'glaze', .06)
    n.box((0, .05, .58), (.62, .46, .30), g, 'glaze', .04)
    n.rods([(0, -.05, 1.30)], [(0, -.05, 1.80)], .19, '#a8aeb0', 'iron', 26)
    n.rods([(0, -.05, .88)], [(0, -.05, 1.02)], .24, '#c9a03c', 'gold', 26)
    n.rods([(0, -.05, 1.20)], [(0, -.05, 1.32)], .15, '#c4c8c8', 'iron', 22)
    o = np.array((-.98, .05, 1.42))                              # 큰 바퀴
    n.tube(np.array([o+(0, .78*math.cos(t), .78*math.sin(t)) for t in LIN(0, 2*pi, 61)]), .085, '#4f5558', 'iron', 11, cap=False)
    for i in range(6):
        t = pi*i/3
        n.rods([tuple(o)], [tuple(o+(0, .74*math.cos(t), .74*math.sin(t)))], .045, '#4f5558', 'iron', 7)
    n.rods([tuple(o-(.12, 0, 0))], [tuple(o+(.5, 0, 0))], .10, '#7f8588', 'iron', 16)
    n.box((0, -.475, 2.0), (.40, .012, .13), '#c9a03c', 'gold', .006)
    for i, h in enumerate((1.55, 1.35, 1.15)):
        n.ball((.62, -.43, h), (.045, .03, .045), ('#a8382c', '#d0a23c', '#4f8a60')[i], 'glaze', 12)
    n.rods([(.62, -.46, .78)], [(.62, -.72, 1.02)], .024, '#7f8588', 'iron', 7)
    n.ball((.62, -.74, 1.04), .055, '#a8382c', 'glaze', 12)
    n.box((.95, -.55, .62), (.62, .24, .020), '#a8aeb0', 'iron', .008, -.45, 0)
    for q in (-1, 1):
        n.box((.95+.10*q*.0-.10*q, -.55+q*.235, .69), (.60, .016, .07), '#8a9094', 'iron', .005, -.45)

    def coin(p, d, k, c):
        e = nrm(np.cross(d, (.3, 1., .2)))
        f = np.cross(d, e)
        a = LIN(0, 2*pi, 25)
        rim = p+np.cos(a)[:, None]*e*k+np.sin(a)[:, None]*f*k
        q_ = LIN(0, 1, 5)
        G = p+np.outer(q_, np.cos(a))[..., None]*e*k+np.outer(q_, np.sin(a))[..., None]*f*k+d*(.022+.010*(q_ > .8))[:, None, None]
        n.grid(G, shade(c, np.array((1.05, .84, .95, .78, 1.1))[:, None]*np.ones_like(a)), 'gold', part=n.p+1, flip=False)
        n.grid(np.stack([rim-d*.022, rim+d*.032]), mul(c, .8), 'gold', part=n.p, flip=False)
    for i in range(150):
        t, d = r.uniform(0, 2*pi), 1.0*math.sqrt(r.uniform())
        p = np.array((1.75+d*math.cos(t), -1.0+.72*d*math.sin(t), .05+.52*(1-d)*r.uniform(.55, 1.05)))
        coin(p, nrm(r.normal(0, .45, 3)+(0, -.2, 1.)), r.uniform(.11, .15), ('#d0a23c', '#c4c8c8', '#b8804a', '#d8b04a')[int(r.integers(4))])
    for i in range(12):                                          # 미끄러져 내려오는 동전
        t = r.uniform(0, 1)
        coin(np.array((.55+.95*t, -.42-.42*t+r.normal(0, .08), .72-.10*t+.03)), nrm(r.normal(0, .3, 3)+(0, -.2, 1.)), .12, ('#d0a23c', '#c4c8c8')[i % 2])
    put(n.bake(), x, y, z, 0, s)


def berryvine(z, pts, seed=4, leaf=('#4f7f3c', '#68944a', '#3f6a30'), berry='#b01f2a'):
    """굴 어귀를 뒤덮은 오미자 덩굴. pts는 덩굴이 지나는 자리 (x, y, z)."""
    n = Net(seed)
    r = n.r
    P = np.array(smooth([tuple(p) for p in pts], 14))
    for k in range(3):
        Q = P+np.stack([.10*np.sin(LIN(0, 22, len(P))+k*2), .06*np.cos(LIN(0, 25, len(P))+k), .10*np.cos(LIN(0, 22, len(P))+k*2)], 1)
        n.tube(Q, .036, '#6a4a32', 'wood', 7)
    m = 1300
    i = r.integers(0, len(P), m)
    o = r.normal(0, 1, (m, 3))*(.17, .12, .17)+(0, -.06, .05)
    n.leaves(P[i]+o, nrm(o*(1, .6, 1)+(0, -.5, .5)), .16, np.clip(tone_(ripe(leaf), m, r), 0, 1), 'leaf', None, .45, wide=.70)
    for t in range(46):                                          # 송이송이 붉은 열매
        p = P[int(r.integers(0, len(P)))]+(r.normal(0, .14), -.16-abs(r.normal(0, .06)), r.normal(-.02, .08))
        L = r.uniform(.24, .44)
        n.tube(np.array([p, p-(0, .01, L)]), .010, '#7a8a42', 'leaf', 4)
        for j in range(int(L/.030)):
            a = j*2.4
            n.ball((p[0]+.048*math.cos(a), p[1]+.048*math.sin(a)-.01, p[2]-.03-.030*j), .040, tuple(np.clip(lin(berry)*r.uniform(.8, 1.4), 0, 1)), 'glaze', 8)
    n.bake()


def drinkglass(x, y, z, s=1.0, c='#b02a3a', seed=3):
    """얼음과 열매를 띄운 붉은 화채 유리잔."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(.48, 0), (.50, .06), (.46, .12), (.52, .20), (.68, 1.30), (.70, 1.34)], c, 'glass', seg=60, k=44, tint=lambda a, h: (lin(c)*np.clip(1.05-.25*h, .5, 1.2)[..., None])*(1-np.clip((h-1.12)*9, 0, 1))[..., None]+lin('#dce4e4')*(np.clip((h-1.12)*9, 0, 1))[..., None])
    t = LIN(0, 2*pi, 61)
    q = LIN(0, .645, 9)
    n.grid(G_(np.outer(q, np.cos(t)), np.outer(q, np.sin(t)), 1.14), shade(c, .9+.3*fuzz(np.outer(q, np.cos(t))*5, np.outer(q, np.sin(t))*5, 1.5, 4, 3)), 'glaze', flip=False)
    n.tube(np.array([(.70*math.cos(a), .70*math.sin(a), 1.34) for a in t]), .022, '#dce4e4', 'glass', 7, cap=False)
    for i in range(7):
        a, d = r.uniform(0, 2*pi), r.uniform(.1, .42)
        n.box((d*math.cos(a), d*math.sin(a), 1.18), (.11, .11, .09), '#d4e2e6', 'glass', .02, r.uniform(0, 1.5), r.uniform(-.25, .25))
    for i in range(16):
        a, d = r.uniform(0, 2*pi), .55*math.sqrt(r.uniform())
        n.ball((d*math.cos(a), d*math.sin(a), 1.20), .050, '#9a1c26', 'glaze', 9)
    n.rods([(.20, .15, .4)], [(.52, .30, 1.95)], .040, '#ece6d8', 'glaze', 12)
    leafblade(n, (-.25, -.2, 1.20), (-.5, -.4, .7), .34, .10, '#5f9a48')
    leafblade(n, (-.25, -.2, 1.20), (-.1, -.6, .8), .30, .09, '#5f9a48')
    put(n.bake(), x, y, z, 0, s)


def logbridge(P, z, h=.42, seed=4):
    """통나무를 반으로 쪼개 이어 놓은 좁은 외나무다리."""
    n = Net(seed)
    r = n.r
    Q = np.array(smooth([tuple(p) for p in P], 5), float)
    for a, b in zip(Q[:-1], Q[1:]):
        m, d = (a+b)/2, b-a
        L = np.linalg.norm(d)
        t = math.atan2(d[1], d[0])
        U, V = np.meshgrid(LIN(-L/2-.02, L/2+.02, 12), LIN(-1, 1, 9), indexing='ij')
        k = lin('#a8845c')*(.72+.45*fuzz(U*2+m[0]*3, V*5, 1.6, 4, 4))[..., None]*r.uniform(.88, 1.1)
        X, Y = U*math.cos(t)-V*.16*math.sin(t), U*math.sin(t)+V*.16*math.cos(t)
        n.grid(G_(m[0]+X, m[1]+Y, h+.012*np.cos(V*2)), np.clip(k, 0, 1), 'wood', part=n.p+1, flip=False)
        W = LIN(pi, 2*pi, 11)
        U2, W2 = np.meshgrid(LIN(-L/2-.02, L/2+.02, 6), W, indexing='ij')
        n.grid(G_(m[0]+U2*math.cos(t)-.16*np.cos(W2)*math.sin(t), m[1]+U2*math.sin(t)+.16*np.cos(W2)*math.cos(t), h+.13*np.sin(W2)), '#7d5c3c', 'wood', part=n.p, flip=False)
        for q in (-1, 1):
            n.rods([(b[0]-q*.20*math.sin(t), b[1]+q*.20*math.cos(t), -.15)], [(b[0]-q*.07*math.sin(t), b[1]+q*.07*math.cos(t), h-.02)], .036, '#7d5c3c', 'wood', 7)
    n.bake()


def rollingmill(x, y, z, s=1.0):
    """달아오른 쇳덩이가 롤러 위를 지나 납작하게 펴지는 압연기."""
    n = Net(5)
    for i in range(24):                                          # 롤러 길
        u = -3.3+.287*i
        n.rods([(u, -.50, .42)], [(u, .50, .42)], .105, '#7f868a', 'iron', 16)
    for q in (-1, 1):
        n.box((0, q*.60, .36), (3.45, .075, .13), '#5a6266', 'iron', .015)
        for u in LIN(-3.2, 3.2, 9):
            n.box((u, q*.60, .12), (.09, .09, .14), '#4a5054', 'iron', .012)
    U, V = np.meshgrid(LIN(0, 1, 90), LIN(-1, 1, 12), indexing='ij')
    X = -3.0+6.1*U
    H_ = np.interp(X, [-3.0, -.62, -.40, .55, .80, 3.1], [.40, .40, .24, .24, .11, .11])
    W = np.interp(X, [-3.0, -.62, -.40, .55, .80, 3.1], [.30, .30, .34, .34, .40, .40])
    hot = np.interp(U, [0, .35, .7, 1], [1.0, .92, .72, .52])
    k = lin('#f0701c')*hot[..., None]*(.80+.5*fuzz(U*30, V*2, 1.6, 4, 4))[..., None]+lin('#fbd070')*(np.clip(1-np.abs(V)*1.3, 0, 1)*hot*.45)[..., None]
    n.grid(G_(X, V*W, .525+H_), np.clip(k, 0, 1), 'glow', flip=False)
    n.grid(G_(X[:, :2], np.concatenate([-W[:, :1]]*2, 1), np.stack([np.full(90, .525), .525+H_[:, 0]], 1)), np.clip(k[:, :2]*.8, 0, 1), 'glow', part=n.p, flip=True)
    n.grid(np.stack([G_(np.full(12, -3.0), V[0]*W[0], np.full(12, .525)), G_(np.full(12, -3.0), V[0]*W[0], np.full(12, .925))], 0), '#e8641a', 'glow', part=n.p, flip=True)
    for u, g in ((-.50, .30), (.68, .16)):                       # 압연 받침 두 대
        for q in (-1, 1):
            n.box((u, q*.72, 1.10), (.30, .13, 1.08), '#4f6f80', 'glaze', .04)
            n.box((u, q*.72, 2.22), (.36, .17, .06), '#3f5a68', 'glaze', .02)
        n.box((u, 0, 2.05), (.30, .72, .15), '#4f6f80', 'glaze', .03)
        n.rods([(u, -.58, .525+g+.21)], [(u, .58, .525+g+.21)], .20, '#a8b0b4', 'iron', 28)
        n.rods([(u, -.58, .525+g+.68)], [(u, .58, .525+g+.68)], .27, '#8f989c', 'iron', 30)
        for q in (-.42, .42):
            n.rods([(u, q, .525+g+.95)], [(u, q, 1.92)], .07, '#c4c8c8', 'iron', 12)
        n.box((u, -.86, 1.25), (.20, .012, .13), '#d0a23c', 'glaze', .004)
    for i in range(4):                                           # 피어오르는 김
        n.ball((-.5+.34*i, .2, 2.5+.12*i), (.20+.04*i, .17, .15), '#dcdcd8', 'snow', 12)
    r = n.r
    for i in range(34):
        n.ball((-.5+r.normal(0, .5), -.45-abs(r.normal(0, .2)), .75+abs(r.normal(0, .3))), .020, '#fbd87a', 'glow', 5)
    put(n.bake(), x, y, z, 0, s)


def bullettrain(y, z, x0=-4.0, x1=4.9, c='#dfe1de', band='#2f5f98', s=1.0, two=None):
    """앞코가 길고 매끈한 고속열차. x0 쪽이 앞이다. 선로도 함께 깐다."""
    n = Net(5)
    r = n.r
    for u in np.arange(x0-.7, x1+.1, .30):
        n.box((u, y, z+.05), (.075, .62*s, .045), '#8a8478', 'granite', .008)
    for q in (-1, 1):
        n.box(((x0+x1)/2-.3, y+q*.34*s, z+.125), ((x1-x0)/2+.45, .030, .035), '#8f959a', 'iron', .006)
    U, A = np.meshgrid(LIN(0, 1, 150)**1.15, LIN(0, 2*pi, 49), indexing='ij')
    X = x0+(x1-x0)*U
    t = np.clip((X-x0)/(1.75*s), 0, 1)
    k = np.sin(t*pi/2)**.62                                       # 앞코가 앞으로 갈수록 낮고 좁다
    w, h, lo = .56*s*(.10+.90*k), .52*s*(.10+.90*k**1.25), z+.24*s
    cs, sn = np.cos(A), np.sin(A)
    Y = w*np.sign(cs)*np.abs(cs)**.62
    Z = lo+h+h*np.sign(sn)*np.abs(sn)**np.where(sn > 0, .80, .45)
    f = (Z-lo)/np.maximum(2*h, 1e-6)
    T = np.ones(X.shape+(3,))*lin(c)
    side = np.abs(Y) > w*.80
    low_ = f < .30
    T = np.where(low_[..., None], lin(band), T)
    T = np.where(((f > .30) & (f < .345))[..., None], lin('#b8322c' if two is None else two), T)
    win = side & (f > .54) & (f < .76) & (t >= 1)
    T = np.where(win[..., None], lin('#33424c'), T)
    pane = win & (np.abs((((X-x0)/(.40*s)) % 1)-.5) < .36)
    lit_ = ((np.floor((X-x0)/(.40*s))*7) % 5) < 1.5
    T = np.where((pane & lit_)[..., None], lin('#e8c87a'), np.where(pane[..., None], lin('#6f929c'), T))
    cock = (sn > .30) & (t > .40) & (t < .72)                     # 운전실 앞유리
    T = np.where(cock[..., None], lin('#2f3c46'), T)
    door = side & (f > .24) & (f < .80) & (np.abs((((X-x0-2.2*s)/(2.9*s)) % 1)-.5) < .055) & (t >= 1)
    T = np.where(door[..., None], lin('#b9beba'), T)
    joint = (np.abs((((X-x0-3.6*s)/(2.9*s)) % 1)) < .016) & (X > x0+3.3*s)
    T = np.where(joint[..., None], lin('#4a4f54'), T)
    T = T*(.92+.10*fuzz(X*1.5, A, 1.4, 4, 3))[..., None]
    n.grid(G_(X, y+Y, Z), np.clip(T, 0, 1), 'glaze', flip=False)
    for q in (-1, 1):
        n.ball((x0+.42*s, y+q*.20*s, z+.62*s), (.09*s, .07*s, .045*s), '#f8efc4', 'glow', 10)
    for u in np.arange(x0+1.5*s, x1-.2, .72*s):
        for q in (-1, 1):
            n.rods([(u, y+q*.40*s, z+.20*s)], [(u, y+q*.32*s, z+.20*s)], .13*s, '#4a4f54', 'iron', 16)
    n.bake()


def glimmer(x, y0, y1, w=.9, c='#f0dca0', z=.05, m=150, seed=3):
    """물 위에 비쳐 부서지는 달빛이나 노을. 가까울수록 넓고 성글다. 먹선이 끼지 않도록 스스로 빛나게 둔다."""
    n = Net(seed)
    r = n.r
    for i in range(int(m*.62)):
        t = r.uniform()**.8
        y = y0+(y1-y0)*t
        k = w*(.35+.65*math.sin(pi*min(1, t*1.05+.10)))
        u = float(np.clip(r.normal(0, .42), -1, 1))*k
        n.ball((x+u, y, min(z, .05)), (r.uniform(.08, .24)*(1-.5*abs(u)/w), .026, .008), tuple(np.clip(lin(c)*r.uniform(.62, .95), 0, 1)), 'glow', 8)
    ob = n.bake(glaze('shimmer', .6, .1, 0, bump=0, glow=.82))
    ob['calm'] = 1


def plateau(z, cx, cy, rx, ry, h, thick=.55, seed=4, cols=('#a89678', '#94825f', '#b8a684'), grass=('#6f9440', '#83a84e', '#5a8036')):
    """벼랑 꼭대기의 풀밭. 가장자리가 들쭉날쭉하고 흙과 돌이 드러난다."""
    n = Net(seed)
    r = n.r
    a = LIN(0, 2*pi, 181)
    k = 1+.13*(fuzz(np.cos(a)*2.2+3, np.sin(a)*2.2, 1.5, seed, 5)-.5)*2
    k[-1] = k[0]
    sq = (np.abs(np.cos(a))**5+np.abs(np.sin(a))**5)**(-1/5)      # 네모에 가까운 둥근 꼴
    X, Y = rx*np.cos(a)*sq*k, ry*np.sin(a)*sq*k
    q = LIN(0, 1, 26)
    U, V = np.outer(q, X), np.outer(q, Y)
    hz = h+.22*(1-q[:, None]**3)+.16*(fuzz(U*1.1, V*1.1, 1.4, seed+1, 4)-.5)
    n.grid(G_(cx+U, cy+V, hz), shade(grass[0], .66+.62*fuzz(U*3, V*3, 1.5, 4, 5)), 'grass', flip=False)
    t = LIN(0, 1, 9)[:, None]
    f = fuzz(np.outer(np.ones(9), a*9), t*3+1, 1.6, seed, 4)
    Zs = hz[-1]-thick*t
    out = 1-.10*t+.05*(f-.5)
    band = np.floor(t*4+1.1*f).astype(int) % 3
    n.grid(G_(cx+X*out, cy+Y*out, Zs), np.clip(np.stack([lin(c) for c in cols])[band]*(.70+.55*f)[..., None], 0, 1), 'stone', flip=True)
    m = int(420*rx*ry)
    b, d = r.integers(0, 180, m), np.sqrt(r.uniform(0, 1.0, m))
    px, py = X[b]*d, Y[b]*d
    P = np.stack([cx+px, cy+py, h+.22*(1-d**3)+.04], 1)
    n.leaves(P, nrm(np.stack([r.normal(0, .4, m), r.normal(-.1, .4, m), np.ones(m)], 1)), .13, np.clip(tone_(grass, m, r), 0, 1), 'grass', None, .4, wide=.18)
    e = r.integers(0, 180, 420)                                  # 가장자리로 늘어진 풀
    P = np.stack([cx+X[e], cy+Y[e], hz[-1][e]+.02], 1)
    n.leaves(P, nrm(np.stack([np.cos(a[e]), np.sin(a[e]), -.35+0*e], 1)), .20, np.clip(tone_(grass, 420, r)*.9, 0, 1), 'grass', None, .4, wide=.20)
    n.bake()


def silk(P, w=.34, c='#d8b45a', c2='#f0dca4', seed=3):
    """바람에 길게 날리는 비단. 가장자리에 무늬 띠가 있다."""
    n = Net(seed)
    Q = np.array(smooth([tuple(p) for p in P], 16), float)
    m = len(Q)
    d = nrm(np.gradient(Q, axis=0))
    e = nrm(np.cross(d, np.array((.15, 1., .1))))
    V = LIN(-1, 1, 15)
    f = .06*np.sin(LIN(0, 1, m)[:, None]*30+V[None]*1.6)
    G = Q[:, None]+e[:, None]*(V*w)[None, :, None]+np.stack([0*f, f, .4*f], -1)
    U = np.broadcast_to(LIN(0, 1, m)[:, None], (m, 15))
    T = lin(c)*(.80+.34*(np.sin(U*30+V*1.6)*.5+.5))[..., None]
    T = np.where((np.abs(np.abs(V)-.80) < .08)[None, :, None], lin(c2), T)
    dot_ = (np.abs(((U*26) % 1)-.5) < .16) & (np.abs(V) < .22)
    T = np.where(dot_[..., None], lin(c2), T)
    n.grid(G, np.clip(T, 0, 1), 'cloth', flip=False)
    n.grid(G+(0, .012, 0), np.clip(T*.72, 0, 1), 'cloth', part=n.p, flip=True)
    n.bake()


def goldcrow(x, y, z, s=1.0, rz=0.0, d=1):
    """깃털 하나하나가 금빛인 까마귀. 날개를 활짝 폈다."""
    n = Net(5)
    r = n.r
    c, k_, l = '#c8942c', '#8f6418', '#ecc868'
    n.ball((0, 0, 0), (.78, .36, .38), c, 'gold', 26, part=1)
    n.ball((-.72, -.02, .26), (.32, .27, .28), c, 'gold', 20, part=1)
    n.tube(np.array([(-.96, -.03, .26), (-1.22, -.04, .20), (-1.46, -.05, .10)]), [.115, .085, .02], '#4a3a28', 'glaze', 10, 2)
    for q in (-1, 1):
        n.ball((-.86, q*.225-.02, .34), (.052, .030, .052), '#1f1812', 'glaze', 9)
        n.ball((-.875, q*.250-.02, .355), (.016, .010, .016), '#f8f0d8', 'glow', 5)

    def feather(p, d_, up_, L, w, col, part):
        d_ = nrm(np.asarray(d_, float))
        e = nrm(np.cross(d_, up_))
        U, V = np.meshgrid(LIN(-1, 1, 7), LIN(0, 1, 9), indexing='ij')
        half = w*np.sin(np.clip(V*.90+.10, 0, 1)*pi)**.45
        G = np.asarray(p)+d_*(L*V)[..., None]+e*(U*half)[..., None]+np.asarray(up_)*(.03*(1-U*U)-.05*V*V*L)[..., None]
        t = lin(col)*(.70+.42*(1-np.abs(U))+.30*np.exp(-(U/.14)**2)-.14*(np.abs(((V*9+np.abs(U)*2) % 1)-.5) < .16))[..., None]
        n.grid(G, np.clip(t, 0, 1), 'gold', part=part, flip=False)
        n.grid(G-np.asarray(up_)*.012, np.clip(t*.7, 0, 1), 'gold', part=part, flip=True)

    for q in (-1, 1):                                            # 날개: 겹겹의 덮깃과 긴 칼깃
        o = np.array((-.10, q*.20, .20))
        for row, (m, L, w, col, off) in enumerate(((11, 1.55, .125, k_, 0), (10, 1.02, .125, c, .05), (8, .62, .12, l, .10))):
            for i in range(m):
                t = i/(m-1)
                p = o+np.array((-.10+.18*t, q*(.10+1.05*t*(1-.22*row)), .16+.62*t*(1-.22*row)+off))
                a = .30+1.05*(1-t)
                dd = np.array((math.sin(a)*1.0, q*math.cos(a)*1.0, .32*t+.05))
                feather(p, dd, np.array((0, -q*.25, 1.)), L*(.66+.34*math.sin(pi*(.25+.6*t))), w, col, n.p+1)
        P = np.array(smooth([o+(0, 0, 0), o+(-.14, q*.55, .42), o+(.02, q*1.18, .80)], 8))
        n.tube(P, LIN(.13, .05, len(P)), c, 'gold', 9)
    for i in range(7):                                           # 꽁지깃
        a = (i-3)*.13
        feather((.62, .0, .02), (1.0, a, .05), (0, 0, 1.), .95-.05*abs(i-3), .10, (c, k_)[i % 2], n.p+1)
    m = 260
    v = nrm(r.normal(0, 1, (m, 3)))
    v = v[v[:, 2] > -.7]
    n.leaves(v*(.79, .37, .39), nrm(v*(.5, 1, 1)+(1.4, 0, 0)), .17, np.clip(tone_((c, l, k_), len(v), r), 0, 1), 'gold', 1, .5, wide=.55)
    for q in (-1, 1):
        n.tube(np.array([(.12, q*.12, -.32), (.20, q*.13, -.56), (.34, q*.13, -.62)]), .028, '#4a3a28', 'glaze', 6)
    ob = n.bake()
    ob.scale = (s*d, s, s)
    ob.rotation_euler = (0, 0, rz)
    ob.location = (x, y, z)
    ob['air'] = 1


def bigsnake(P, w=.2, c='#5f7a3a', belly='#c8b884', mark='#33401f', s=1.0):
    """비늘 무늬가 있는 굵은 구렁이. P의 끝이 머리다."""
    n = Net(5)
    Q = np.array(smooth([tuple(p) for p in P], 18), float)
    m = len(Q)
    t = LIN(0, 1, m)
    R_ = w*np.interp(t, [0, .15, .5, .90, .96, 1], [.12, .60, 1, .80, .72, .74])
    d = nrm(np.gradient(Q, axis=0))
    e = nrm(np.cross(d, np.array((.05, 1., .1))))
    f = np.cross(d, e)
    a = LIN(0, 2*pi, 33)
    G = Q[:, None]+(R_[:, None]*np.cos(a))[..., None]*e[:, None]+(R_[:, None]*np.sin(a))[..., None]*f[:, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]/w
    U, A = np.broadcast_to(L[:, None], (m, 33)), np.broadcast_to(a[None], (m, 33))
    front = nrm(G-Q[:, None])@nrm(np.array((0, -.75, .65)))
    sc = (np.abs(((U*2.2+A*2.6) % 1)-.5) < .10) | (np.abs(((U*2.2-A*2.6) % 1)-.5) < .10)
    dia = np.abs(((U*.55) % 1)-.5)*1.6+np.abs(front-1)*.9 < .55
    T = lin(c)*(.85+.25*fuzz(U*2, A*2, 1.5, 4, 3))[..., None]
    T = np.where(dia[..., None], lin(mark), T)
    T = np.where(sc[..., None], T*.72, T)
    T = np.where((front < -.55)[..., None], lin(belly), T)
    n.grid(G, np.clip(T, 0, 1), 'glaze', part=1, flip=True)
    h, g = Q[-1], d[-1]                                          # 세모난 머리
    side = nrm(np.cross(g, (0, 0, 1.)) if abs(g[2]) < .95 else np.array((1., 0, 0)))
    up_ = np.cross(side, g)
    n.ball(tuple(h+g*w*.7), (w*1.05, w*1.05, w*.80), c, 'glaze', 18, part=1)
    n.ball(tuple(h+g*w*1.55), (w*.70, w*.70, w*.55), c, 'glaze', 16, part=1)
    for q in (-1, 1):
        n.ball(tuple(h+g*w*1.15+side*q*w*.72+up_*w*.42), w*.20, '#e8b83a', 'glaze', 9)
        n.ball(tuple(h+g*w*1.26+side*q*w*.82+up_*w*.48), w*.10, '#15120f', 'glaze', 6)
        n.tube(np.array([h+g*w*2.1, h+g*w*2.9, h+g*w*3.4+side*q*w*.35]), [w*.10, w*.08, w*.03], '#a8281f', 'glaze', 5)
    n.bake()


def aquarium(x, y, z, s=1.0, w=1.9, h=2.2, seed=4, fish_=((-1.0, 1.55, '#c8682c', 1), (.55, 1.75, '#d0a23c', -1), (.95, 1.05, '#4f7a94', -1), (-.55, .95, '#a84a3a', 1), (.05, 1.32, '#5f8a6a', 1), (-1.25, .75, '#8a7a5a', 1))):
    """모래와 자갈, 물풀 사이로 물고기가 헤엄치는 큰 수조. 앞 유리는 비워 속이 보인다."""
    n = Net(seed)
    r = n.r
    d = .95
    n.box((0, 0, .16), (w+.10, d+.08, .17), '#4a3a30', 'wood', .03)
    U, V = np.meshgrid(LIN(-w, w, 60), LIN(0, 1, 30), indexing='ij')
    deep = lin('#2f7a8a')*(.55+.75*V)[..., None]*(.88+.25*fuzz(U*1.4, V*3, 1.5, 4, 4))[..., None]+lin('#9fd0c8')*(np.clip(V-.55, 0, 1)*np.abs(np.sin(U*3.1+V*2.0))*.42)[..., None]
    n.grid(G_(U, d-.06, .34+(h-.34)*V), np.clip(deep, 0, 1), 'plaster', flip=False)
    for q in (-1, 1):
        Y_, Z_ = np.meshgrid(LIN(-d+.05, d-.06, 12), LIN(.34, h, 16), indexing='ij')
        n.grid(G_(q*w, Y_, Z_), shade('#3f8a96', .60+.45*(Z_/h)), 'glass', flip=q > 0)
    F_ = fuzz(U*3, V*5, 1.5, 6, 4)
    n.grid(G_(U, -d+.04+(2*d-.12)*V, .40+.22*F_+.18*V), shade('#c4ac7c', .62+.6*fuzz(U*11, V*16, 1.3, 7, 3)), 'soil', flip=False)
    for i in range(34):
        n.ball((r.uniform(-w+.1, w-.1), r.uniform(-d+.1, d-.2), .56+r.uniform(0, .10)), (r.uniform(.05, .17), r.uniform(.05, .13), r.uniform(.04, .11)), ('#8a8478', '#a09684', '#6f6a62')[i % 3], 'stone', 9)
    for i in range(15):                                          # 물풀
        a, b = r.uniform(-w+.15, w-.15), r.uniform(-.1, d-.2)
        L = r.uniform(.6, 1.35)
        P = np.array(smooth([(a, b, .55), (a+.10, b, .55+L*.35), (a-.08, b, .55+L*.7), (a+.05, b, .55+L)], 7))
        n.tube(P, .012, '#4f7a3a', 'leaf', 4)
        m = 22
        n.leaves(P[r.integers(0, len(P), m)]+r.normal(0, .02, (m, 3)), nrm(r.normal(0, 1, (m, 3))*(1, .4, .5)+(0, -.3, .5)), .20, np.clip(tone_(('#4f8a3e', '#6fa04c', '#3f7034'), m, r), 0, 1), 'leaf', None, .4, wide=.26)
    for i in range(26):
        n.ball((r.uniform(-1.6, 1.6), -.55, r.uniform(.9, h-.1)), r.uniform(.016, .036), '#d4e8e8', 'glass', 6)
    for q in (-1, 1):
        for b in (-d+.02, d-.02):
            n.box((q*w, b, (h+.34)/2), (.045, .045, (h-.30)/2), '#5f6468', 'iron', .008)
    for b in (-d+.02, d-.02):
        n.box((0, b, h+.02), (w+.06, .05, .05), '#5f6468', 'iron', .008)
    for q in (-1, 1):
        n.box((q*w, 0, h+.02), (.05, d, .05), '#5f6468', 'iron', .008)
    t = LIN(-w+.05, w-.05, 50)
    A, B_ = np.meshgrid(t, LIN(-d+.07, d-.07, 20), indexing='ij')
    n.grid(G_(A, B_, h-.10+.018*np.sin(A*7+B_*4)), shade('#6fb4bc', .78+.40*fuzz(A*3, B_*3, 1.5, 5, 4)), 'water', flip=False)
    put(n.bake(), x, y, z, 0, s)
    import fauna
    for u, w_, c, q in fish_:
        fauna.fish(x+u*s, y-.62*s, z+w_*s, .42*s, 0 if q > 0 else pi, c, '#e0d8c4')


def paraglider(x, y, z, s=1.0, cols=('#c8432f', '#d8923a', '#e0c04a', '#5f9a5a', '#3f7aa4', '#6a5a9c')):
    """칸칸이 바람이 든 날개와 줄, 의자에 앉은 사람."""
    n = Net(4)
    A, V = np.meshgrid(LIN(-1.12, 1.12, 121), LIN(0, 1, 18), indexing='ij')
    cell = (A+1.12)/2.24*18
    puff = .10*np.abs(np.sin(cell*pi))
    R_ = 2.15+puff*np.sin(V*pi)**.5
    G = G_(R_*np.sin(A)*1.08, -.55+1.15*V, R_*np.cos(A)*.80+.16*np.sin(V*pi)-.10*V-.55)
    c = np.stack([lin(q) for q in cols])[np.clip((np.floor(cell)//3).astype(int), 0, 5)]
    k = (.80+.26*np.abs(np.sin(cell*pi)))[..., None]
    c = np.where((np.abs(V-.16) < .035)[..., None], lin('#e8e2d4'), c)
    n.grid(G, np.clip(c*k, 0, 1), 'cloth', flip=True)
    n.grid(G-(0, 0, .05), np.clip(c*k*.55, 0, 1), 'cloth', part=n.p, flip=False)
    for a in LIN(-1.05, 1.05, 11):
        for v in (.15, .75):
            p = (2.15*math.sin(a)*1.08, -.55+1.15*v, 2.15*math.cos(a)*.80-.58)
            n.rods([p], [(.13*math.copysign(1, a), -.02, -1.45)], .009, '#d8d2c4', 'cloth', 4)
    put(n.bake(), x, y, z, 0, s)
    char(x, y-.05*s, z-2.62*s, .92*s, .1, '#a8382c', 'hard', '#e0d8c4', hands=((-.34, -.10, 1.75), (.34, -.10, 1.75)), pants='#3f4a5a', sit=True)


def clayfurnace(x, y, z, s=1.0, seed=4, bellows=True):
    """진흙으로 쌓은 옛 쇠가마. 아궁이에서 쇳물이 흘러나오고, 옆에 발로 밟는 풀무가 있다."""
    n = Net(seed)
    r = n.r
    a = LIN(0, 2*pi, 97)
    v = LIN(0, 1, 50)
    W = np.interp(v, [0, .06, .5, .86, .93, 1], [1.02, 1.0, .80, .56, .60, .48])
    f = fuzz(np.broadcast_to(a[None]*3, (50, 97)), np.broadcast_to(v[:, None]*5, (50, 97)), 1.5, seed, 5)
    crack = np.abs(fuzz(np.broadcast_to(a[None]*4, (50, 97)), np.broadcast_to(v[:, None]*7, (50, 97)), 1.6, 9, 4)-.5) < .016
    R_ = W[:, None]*(1+.10*(f-.5))
    R_[:, -1] = R_[:, 0]
    T = lin('#8a5f42')*(.62+.75*f)[..., None]
    T = np.where(crack[..., None], T*.55, T)
    soot = np.clip((v[:, None]-.72)*3.2, 0, .75)
    T = T*(1-soot[..., None])+lin('#2f2622')*soot[..., None]
    n.grid(G_(R_*np.cos(a), R_*np.sin(a), 2.5*v[:, None]*np.ones_like(a)), np.clip(T, 0, 1), 'soil', flip=True)
    q = LIN(0, .46, 6)
    n.grid(G_(np.outer(q, np.cos(a)), np.outer(q, np.sin(a)), 2.40), shade('#f07a24', .7+.6*fuzz(np.outer(q, np.cos(a))*6, np.outer(q, np.sin(a))*6, 1.5, 4, 3)), 'glow', flip=False)
    for i in range(9):
        t = 2*pi*i/9
        n.ball((.56*math.cos(t), .56*math.sin(t), 2.46), (.16, .14, .09), '#7a5640', 'soil', 9)
    t = LIN(0, pi, 21)                                           # 아궁이
    n.tube(np.stack([.36*np.cos(t), np.full(21, -.98), .22+.44*np.sin(t)], 1), .10, '#6a4a38', 'soil', 9)
    U, V = np.meshgrid(LIN(-1, 1, 15), LIN(0, 1, 8), indexing='ij')
    n.grid(G_(U*.32, -.99, .10+V*(.12+.40*np.sqrt(np.clip(1-U*U, 0, 1)))), shade('#f8a838', 1.1-.5*V), 'glow', flip=False)
    P = np.array(smooth([(0, -1.0, .16), (.10, -1.35, .08), (-.05, -1.7, .05), (.12, -2.1, .045)], 9))
    n.tube(P, LIN(.13, .10, len(P)), '#f59a34', 'glow', 9)
    n.box((.16, -2.32, .05), (.42, .20, .07), '#5f5148', 'stone', .02)
    n.box((.16, -2.32, .11), (.34, .13, .02), '#f07a24', 'glow', .005)
    for i in range(40):
        n.ball((r.normal(0, .30), -1.15-abs(r.normal(0, .35)), .25+abs(r.normal(0, .34))), .020, '#fbc860', 'glow', 5)
    if bellows:                                                  # 널판 풀무
        n.box((1.85, .05, .30), (.62, .34, .30), '#7d5636', 'wood', .02)
        n.box((1.85, .05, .66), (.70, .38, .035), '#a8784a', 'wood', .008, 0, .16)
        n.rods([(1.85, -.36, .62)], [(1.85, .46, .62)], .05, '#5a3d2a', 'wood', 9)
        n.rods([(1.30, .02, .28)], [(.86, 0, .34)], .085, '#6a4a38', 'soil', 11)
    put(n.bake(), x, y, z, 0, s)


def splash(x, y, z, s=1.0, seed=3, m=70):
    """물이 튀어 오르는 모양. 왕관처럼 벌어진 물줄기와 물방울."""
    n = Net(seed)
    r = n.r
    a = LIN(0, 2*pi, 73)
    v = LIN(0, 1, 9)
    k = .55+.45*np.abs(np.sin(a*5.5+.4))
    R_ = (.62+.42*v[:, None]**1.3)*(1+.05*np.sin(a*11))
    n.grid(G_(R_*np.cos(a), .72*R_*np.sin(a), .62*v[:, None]**.7*k), shade('#9cc8cc', (.72+.48*v)[:, None]*np.ones_like(a)), 'water', flip=True)
    for i in range(m):
        t, d = r.uniform(0, 2*pi), r.uniform(.7, 1.6)
        n.ball((d*math.cos(t), .72*d*math.sin(t), r.uniform(.15, 1.1)*(1.7-d)+.08), r.uniform(.022, .060), '#d4e8e8', 'glass', 7)
    put(n.bake(), x, y, z, 0, s)


def solartower(x, y, z, s=1.0, h=4.2):
    """햇빛판을 비스듬히 두른 바닷가 전망 탑."""
    n = Net(5)
    for q in (-.34, .34):
        n.box((q, .22, h/2), (.13, .30, h/2), '#c9c4b8', 'plaster', .03)
    n.box((0, .26, h/2), (.26, .20, h/2-.05), '#5f7f88', 'glass', .01)
    for i in range(int(h/.30)):
        n.box((0, .05, .2+.30*i), (.27, .02, .012), '#d4d8d8', 'iron', .002)
    U, V = np.meshgrid(LIN(-.62, .62, 40), LIN(.30, h+.35, 90), indexing='ij')
    g = (np.abs(((U*4.2) % 1)-.5) > .44) | (np.abs(((V*4.2) % 1)-.5) > .44)
    c = np.where(g[..., None], lin('#b8c4cc'), lin('#22386a')*(.82+.35*fuzz(U*4, V*2, 1.4, 4, 3))[..., None])
    G = G_(U, -.16-.20*np.sin((V/h)*pi*.9), V)
    n.grid(G, np.clip(c, 0, 1), 'glaze', flip=False)
    n.grid(G+(0, .05, 0), '#9aa0a4', 'iron', part=n.p, flip=True)
    n.box((0, .10, h+.12), (.62, .55, .16), '#c9c4b8', 'plaster', .03)
    n.box((0, -.455, h+.14), (.54, .012, .09), '#f0d090', 'glow', .003)
    n.box((0, .30, .14), (.95, .62, .15), '#b8b2a4', 'granite', .03)
    put(n.bake(), x, y, z, 0, s)


def honeybuns(x, y, z, s=1.0, pts=((-.62, -.18, 0), (.62, -.18, 0), (0, .46, 0), (0, .02, .72)), seed=4, r0=.66, plate=True, cut=True):
    """조청을 입혀 반들반들하고 깨를 뿌린 꿀빵. 하나는 베어 물어 팥소가 보인다."""
    n = Net(seed)
    r = n.r
    if plate:
        lathe_(n, [(.60, 0), (1.35, .05), (1.66, .16), (1.70, .20), (1.60, .19), (1.3, .10), (0, .09)], '#d8d4c8', 'glaze', seg=72, k=34)
    U, A = np.meshgrid(LIN(-pi/2, pi/2, 40), LIN(0, 2*pi, 73), indexing='ij')
    for k, (a, b, h) in enumerate(pts):
        f = fuzz(A*1.6+k*3, U*2.4, 1.6, seed+k, 5)
        f[:, -1] = f[:, 0]
        R_ = r0*(1+.16*(f-.5))
        o = np.array((a, b, .12+r0*.86+h))
        bite = cut and k == len(pts)-1
        G = o+G_(R_*np.cos(U)*np.cos(A), R_*np.cos(U)*np.sin(A), R_*.88*np.sin(U))
        T = lin('#8a4a1c')*(.55+.85*f)[..., None]+lin('#d89a4a')*(np.clip(f-.62, 0, 1)*.9)[..., None]
        if bite:
            c = o+np.array((.12, -.70*r0, .62*r0))                 # 베어 문 자리: 안쪽으로 파인다
            v = nrm(G-o)
            m_ = (v*(c-o)).sum(-1)
            k_ = m_**2-((c-o)**2).sum()+(r0*.62)**2
            t_ = m_-np.sqrt(np.maximum(k_, 0))
            L_ = np.linalg.norm(G-o, axis=-1)
            w = (k_ > 0) & (t_ > 0) & (t_ < L_)
            G = np.where(w[..., None], o+v*t_[..., None], G)
            T = np.where(w[..., None], np.where((t_ > L_*.80)[..., None], lin('#d8b070'), lin('#4a2320')*(.8+.5*f)[..., None]), T)
        n.grid(G, np.clip(T, 0, 1), 'glaze', flip=True)
        for i in range(120):                                     # 깨
            d = nrm(r.normal(0, 1, 3)+(0, -.3, .7))
            p = o+d*np.array((1, 1, .88))*r0*1.015
            if bite and np.linalg.norm(p-c) < r0*.60:
                continue
            n.ball(tuple(p), (.030, .020, .018), '#e8d8b0', 'glaze', 6)
    put(n.bake(), x, y, z, 0, s)


def silkroll(x, y, z, s=1.0, cols=('#a83a4a', '#3f6a94', '#c8a03c', '#5f8a6a', '#7a5a94')):
    """도르르 말아 쌓은 비단. 끝에 돌돌 감긴 결이 보이고, 맨 앞 것은 자락이 풀려 있다."""
    n = Net(4)
    P = [(-.50, .22), (0, .22), (.50, .22), (-.25, .62), (.25, .62)]
    for (a, h), c in zip(P, cols):
        U, A = np.meshgrid(LIN(-.80, .80, 40), LIN(0, 2*pi, 41), indexing='ij')
        t = lin(c)*(.80+.22*np.cos(A*2+1)+.16*fuzz(U*2, A*3, 1.5, 4, 3))[..., None]
        t = np.where((np.abs(np.abs(U)-.62) < .05)[..., None], lin('#d8b85a')*.9, t)
        n.grid(G_(a+.225*np.cos(A), U, h+.215*np.sin(A)), np.clip(t, 0, 1), 'cloth', flip=True)
        q = LIN(0, .222, 12)
        for e in (-1, 1):
            B_ = LIN(0, 2*pi, 41)
            spiral = np.abs((((q[:, None]/.222)*4+B_[None]/(2*pi)) % 1)-.5) < .16
            n.grid(G_(a+np.outer(q, np.cos(B_)), e*.80, h+.955*np.outer(q, np.sin(B_))), np.clip(np.where(spiral[..., None], lin(c)*.5, lin(c)*1.05), 0, 1), 'cloth', part=n.p, flip=e > 0)
            n.rods([(a, e*.78, h)], [(a, e*.88, h)], .045, '#c8a070', 'wood', 10)
    U, V = np.meshgrid(LIN(0, 1, 30), LIN(-.78, .78, 24), indexing='ij')     # 풀린 자락
    n.grid(G_(.72+.95*U, V, .06+.30*(1-U)**3+.04*(1+np.sin(U*9))*U), np.clip(lin(cols[2])*(.82+.28*np.cos(U*18))[..., None], 0, 1), 'cloth', flip=False)
    put(n.bake(), x, y, z, 0, s)


from models4 import *                                            # 넷째 묶음
