"""models10.py  충남 도시들의 이름난 건물과 물건들. models9.py 끝에서 함께 불러온다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, ripe, limb, crown, GRAN, tiled_roof
from figures import mul, mixt, char, person
from goods import tame, UPV, TOV
from models import pose
from models2 import G_, shade, lathe_, petals_, lattice_, deck_, XV, LIN, E, K, R, B, S, H, O
from models5 import rocky
from models6 import course, ring, slabrock


def bignest(x, y, z, s=1.0, chicks=3, seed=4):
    """나뭇가지를 엮은 커다란 새 둥지와 입을 벌린 아기 새들."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(0, .10), (.90, .12), (1.18, .36), (1.24, .62)], '#6a4c30', 'straw', seg=50, k=18)
    for i in range(250):
        a, d = r.uniform(0, 2*pi), r.uniform(.35, .85)
        q = r.uniform(1.10, 1.46)
        h = r.uniform(.05, .82)
        q *= .82+.26*min(1, h/.6)
        P = [(q*math.cos(a+d*t)*(1+.05*math.sin(t*5+i)), q*math.sin(a+d*t)*.92, h+r.uniform(-.05, .05)) for t in LIN(0, 1, 6)]
        n.tube(np.array(P), r.uniform(.018, .040), ('#8a6844', '#a88658', '#6a4c30', '#b89a68', '#7a5a3a')[i % 5], 'wood', 5)
    for i in range(26):
        a = r.uniform(0, 2*pi)
        q = r.uniform(1.25, 1.55)
        n.tube(np.array([(q*math.cos(a)*.9, q*math.sin(a)*.85, .55), (q*math.cos(a)*1.12, q*math.sin(a)*1.05, .85+r.uniform(0, .25))]), [.026, .008], '#7a5a3a', 'wood', 5)
    for i in range(chicks):
        a = -pi/2+(i-(chicks-1)/2)*.95
        o = np.array((.56*math.cos(a), .50*math.sin(a)+.18, .62))
        c = ('#c8b8a0', '#b8a88c', '#d8c8b0')[i % 3]
        n.ball(tuple(o), (.34, .32, .34), c, 'cloth', 18)
        n.ball(tuple(o+(0, -.06, .42)), (.25, .24, .25), c, 'cloth', 18)
        for q in (-1, 1):
            n.ball(tuple(o+(q*.10, -.275, .47)), (.036, .025, .042), '#141212', 'bead', 8)
        for u, k in ((.10, 1), (-.02, -1)):                      # 벌린 부리
            V = np.array([o+(-.13, -.24, .40), o+(.13, -.24, .40), o+(0, -.52, .40+u*1.5), o+(0, -.22, .40+u*.8)])
            n.raw(V, np.array([(0, -.5, k)]*4, float), [(0, 1, 2), (0, 2, 1), (0, 3, 2), (1, 2, 3)], '#e8a03c', 'glaze')
        n.ball(tuple(o+(0, -.26, .405)), (.09, .05, .030), '#c8443a', 'glaze', 9)
        for k in range(3):
            n.tube(np.array([o+(0, -.02, .64), o+(.05*(k-1), .02, .78)]), [.016, .004], mul(c, .8), 'cloth', 4)
    put(n.bake(), x, y, z, 0, s)


def candlerock(x, y, z, h=3.6, seed=4, c='#b8a488'):
    """바다에서 촛대처럼 솟은 가는 바위."""
    n = Net(seed)
    rocky(n, c, smooth([(-.05, 0, -.1), (.06, .02, h*.34), (-.05, 0, h*.68), (.04, 0, h)], 7), list(np.interp(LIN(0, 1, 22), [0, .12, .4, .7, .9, 1], [.62, .46, .36, .30, .25, .15])), 0, seed, 1.0, '#6f8f44', .20, 6)
    rocky(n, mul(c, .92), smooth([(-.85, .1, .02), (0, .05, .20), (.9, .12, .02)], 7), [.30, .36, .42, .46, .50, .52, .54, .52, .50, .46, .42, .38, .34, .30, .26], 0, seed+1, .8, None, .2, 6)
    for a, q in ((.08, .18), (-.06, .14)):
        n.ball((a, -.02, h+.02), (q, q*.9, q*.7), '#5f8a46', 'leaf', 10)
    put(n.bake(), x, y, z)


def ivyhouse(x, y, z, s=1.0, seed=4):
    """담쟁이가 하얀 벽을 뒤덮은 옛 학교."""
    n = Net(seed)
    r = n.r
    W_, D_, H_ = 2.9, .85, 1.55
    n.box((0, 0, H_/2), (W_, D_, H_/2), '#ece6da', 'plaster', .02)
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(-1, 1, 90), LIN(0, 1, 14), indexing='ij')
        f = fuzz(U*6, V*3, 1.4, 4, seed)
        t = np.where((np.abs(((U*26) % 1)-.5) > .34)[..., None], lin('#5a6a74')*.72, lin('#6a7c88'))*(.8+.4*f)[..., None]
        n.grid(np.stack([(W_+.12)*U, q*(D_+.16)*V, H_+.62-.66*V], -1), np.clip(t, 0, 1), 'tile', flip=q > 0)
    for q in (-1, 1):
        n.raw(np.array([(q*W_, -D_, H_), (q*W_, D_, H_), (q*W_, 0, H_+.60)]), np.tile((q, 0, 0), (3, 1)).astype(float), [(0, 1, 2), (0, 2, 1)], '#ece6da', 'plaster')
    X = [-2.35, -1.55, -.78, .78, 1.55, 2.35]
    for a in X:
        n.box((a, -D_-.01, .82), (.26, .03, .36), '#4f7484', 'glass', .01)
        n.box((a, -D_-.035, .82), (.30, .012, .025), '#ece6d8', 'wood', .004)
        n.box((a, -D_-.035, .82), (.022, .012, .40), '#ece6d8', 'wood', .004)
        n.box((a, -D_-.03, 1.21), (.31, .03, .03), '#ece6d8', 'wood', .006)
        n.box((a, -D_-.06, .43), (.32, .06, .03), '#ece6d8', 'wood', .006)
    n.box((0, -D_-.01, .55), (.34, .03, .55), '#a85a6a', 'wood', .01)
    P, O_ = [], []
    while len(P) < 2300:                                         # 벽을 덮은 잎
        a, h = r.uniform(-W_-.02, W_+.02), r.uniform(.02, H_+.05)
        if min(abs(a-q) for q in X) < .30 and .40 < h < 1.22 or abs(a) < .38 and h < 1.12:
            continue
        if fuzz(np.array(a*1.3), np.array(h*1.6), 1.4, 4, 9) < .40:
            continue
        P.append((a, -D_-.03-.05*r.random(), h))
        O_.append(nrm(np.array((r.uniform(-.4, .4), -1., r.uniform(-.1, .7)))))
    m = 0
    while m < 1500:                                              # 처마를 넘어 지붕까지 기어오른 잎
        a, v = r.uniform(-W_-.10, W_+.10), r.uniform(0, 1)
        if fuzz(np.array(a*1.1+3), np.array(v*1.2), 1.4, 4, 5) < .30+.42*v:
            continue
        P.append((a, -(D_+.16)*(1-v*.86)-.03, H_+.62-.66*(1-v*.86)+.04))
        O_.append(nrm(np.array((r.uniform(-.4, .4), -.6, r.uniform(.6, 1.2)))))
        m += 1
    P, O_ = np.array(P, np.float32), np.array(O_, np.float32)
    n.leaves(P, O_, .13, tone_(('#4f8a3a', '#6fa84a', '#3f7a34', '#8ab85a', '#b8583a'), len(P), r), 'leaf')
    put(n.bake(), x, y, z, 0, s)


def jinmyosu(x, y, z, s=1.0, rz=0.0, c='#a89a84'):
    """무덤을 지키는 통통한 돌짐승 진묘수. 머리에 쇠뿔, 옆구리에 불꽃 무늬 날개. 앞은 -Y."""
    n = Net(5)
    r = n.r
    k = 'stone'
    A, B_ = np.meshgrid(LIN(0, 2*pi, 90), LIN(-pi/2, pi/2, 50), indexing='ij')
    f = fuzz(np.cos(A)*3, B_*3+np.sin(A)*2, 1.7, 5, 4)
    q = 1+.05*(f-.5)
    n.grid(np.stack([.50*q*np.cos(B_)*np.cos(A), .82*q*np.cos(B_)*np.sin(A)+.10, .78+.46*q*np.sin(B_)], -1), np.clip(lin(c)*(.62+.55*f)[..., None], 0, 1), k, flip=True)
    n.ball((0, -.62, 1.16), (.42, .40, .38), c, k, 26)
    n.ball((0, -.96, 1.05), (.27, .20, .20), mul(c, 1.06), k, 18)
    n.tube(np.array(smooth([(-.17, -1.10, 1.00), (0, -1.15, .97), (.17, -1.10, 1.00)], 5)), .026, '#a85040', k, 7)
    for u in (-1, 1):
        n.ball((u*.09, -1.13, 1.12), (.035, .03, .03), mul(c, .35), k, 8)
        n.ball((u*.19, -.95, 1.28), (.075, .06, .075), mul(c, 1.2), k, 12)
        n.ball((u*.195, -1.00, 1.285), (.035, .025, .040), '#2a2420', 'bead', 9)
        n.ball((u*.40, -.55, 1.28), (.08, .07, .13), c, k, 11)
        for a, b in ((-.42, .24), (.62, .26)):
            n.tube(np.array([(u*.30, a, .62), (u*.33, a-.02, .30), (u*.34, a-.04, .04)]), [.19, .165, .18], c, k, 14)
            n.ball((u*.34, a-.12, .06), (.18, .20, .09), mul(c, .95), k, 12)
        for j in range(3):                                       # 불꽃 모양 날개
            P = smooth([(u*(.44+.02*j), -.10+.30*j, .92-.03*j), (u*(.52+.02*j), .08+.30*j, 1.10-.03*j), (u*(.50+.02*j), .20+.30*j, 1.00-.03*j), (u*(.53+.02*j), .34+.30*j, 1.22-.03*j)], 5)
            n.tube(np.array(P), list(np.interp(LIN(0, 1, len(P)), [0, .5, 1], [.06, .05, .012])), mul(c, 1.18), k, 8)
        n.tube(np.array([(u*.20, -.50+.30*j_, 1.23+.02*math.sin(j_*3)) for j_ in LIN(0, 3.4, 13)]), .020, '#a85040', k, 5)
    P = smooth([(0, -.45, 1.48), (.02, -.40, 1.76), (.12, -.38, 2.02)], 6)
    n.tube(np.array(P), .040, '#6a5440', 'iron', 9)
    for (a, b, h) in ((-.24, -.38, 1.96), (.36, -.38, 1.80), (-.08, -.38, 2.14), (.30, -.38, 2.16)):
        o = P[len(P)//2] if h < 1.9 else P[-3]
        n.tube(np.array(smooth([tuple(o), ((o[0]+a)/2, b, (o[2]+h)/2+.03), (a, b, h)], 5)), [.034, .032, .030, .028, .026, .023, .020, .017, .014, .011, .008], '#6a5440', 'iron', 7)
    n.tube(np.array(smooth([(0, .88, .95), (0, 1.08, 1.02), (0, 1.10, 1.24)], 5)), .06, c, k, 9)
    put(n.bake(), x, y, z, rz, s)


def tombgate(x, y, z, s=1.0, seed=4, c=('#a87a5a', '#96684a', '#b88a68'), deep=.85):
    """연꽃무늬 벽돌을 둥글게 쌓은 무덤 문. 안쪽 방에 등잔이 켜졌다."""
    n = Net(seed)
    W_, R_ = 2.05, .92
    H0 = 1.12
    U, V = np.meshgrid(LIN(-W_, W_, 330), LIN(0, 2.75, 230), indexing='ij')
    rr = np.hypot(U, np.maximum(V-H0, 0))
    hole = np.where(V < H0, np.abs(U) < R_, rr < R_)
    row = np.floor(V/.135)
    b = ((U/.34+.5*(row % 2)) % 1)
    jt = (np.abs((V/.135) % 1-.5) > .42) | (np.abs(b-.5) > .455)
    f = fuzz(U*3, V*3, 1.5, 5, seed)
    pick = (np.sin(np.floor(U/.34+.5*(row % 2))*12.9+row*78.2)*43758.5) % 1
    C_ = np.stack([lin(q) for q in c])[(pick*2.99).astype(int)]*(.66+.5*f)[..., None]
    A_ = np.arctan2(np.maximum(V-H0, 0), U)
    arch = (~hole) & (np.where(V < H0, np.abs(U), rr) < R_+.42) & (V > .02)
    ab = np.where(V < H0, (V/.115) % 1, (A_*(R_+.2)/.115) % 1)
    lotus = np.hypot((np.where(V < H0, np.abs(U), rr)-R_-.21)/.16, (np.where(V < H0, (V/.46) % 1, (A_*1.1/.46) % 1)-.5)/.36)
    pet = np.cos(8*np.arctan2((np.where(V < H0, (V/.46) % 1, (A_*1.1/.46) % 1)-.5)/.36, (np.where(V < H0, np.abs(U), rr)-R_-.21)/.16))
    C_ = np.where(arch[..., None], lin(c[2])*(.74+.4*f)[..., None]*np.where(ab > .90, .45, 1)[..., None], C_)
    C_ = np.where((arch & (lotus < .75+.14*pet) & (lotus > .20))[..., None], lin('#d0a888')*(.8+.4*f)[..., None], C_)
    C_ = np.where((jt & ~arch & ~hole)[..., None], C_*.42, C_)
    Y = np.where(hole, deep, np.where(arch, -.06, 0))+0*U
    dp = lin('#5a3c2a')*(.35+.6*f)[..., None]+np.exp(-((U/.5)**2+((V-.7)/.6)**2))[..., None]*lin('#f0b860')*.75
    C_ = np.where(hole[..., None], dp, C_)
    n.grid(np.stack([U, Y, V], -1), np.clip(C_, 0, 1), 'stone', flip=True)
    T = np.concatenate([np.stack([np.full(12, R_), LIN(0, H0, 12)], 1), np.stack([R_*np.cos(LIN(0, pi, 40)), H0+R_*np.sin(LIN(0, pi, 40))], 1), np.stack([np.full(12, -R_), LIN(H0, 0, 12)], 1)])
    q = LIN(-.06, deep, 18)
    G = np.stack([np.stack([T[:, 0], np.full(len(T), b_), T[:, 1]], 1) for b_ in q], 1)
    L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))])[:, None]
    fj = (np.abs((L_/.135) % 1-.5) > .42) | (np.abs((q[None]/.34) % 1-.5) > .45)
    fz = fuzz(np.broadcast_to(L_*3, fj.shape), np.broadcast_to(q[None]*3, fj.shape), 1.5, 4, 7)
    n.grid(G, np.clip(np.where(fj[..., None], .4, 1)*lin(c[1])*(.50+.5*fz)[..., None], 0, 1), 'stone', flip=False)
    for a in (-.55, .55):
        n.ball((a, deep-.25, .62), (.05, .05, .09), '#f8d870', 'glow', 9)
        n.rods([(a, deep-.25, .02)], [(a, deep-.25, .54)], .09, '#c8c0b0', 'plaster', 14)
    n.box((0, deep/2, .02), (R_, deep/2+.05, .03), '#8a6a50', 'stone', .01)
    put(n.bake(), x, y, z, 0, s)


def mudslide(x, y, z, s=1.0, seed=4):
    """진흙을 뒤집어쓴 커다란 미끄럼틀."""
    n = Net(seed)
    P = np.array(smooth([(1.55, .3, 2.75), (.85, .2, 2.45), (0, 0, 1.55), (-.85, -.2, .62), (-1.75, -.4, .30)], 10))
    m = 21
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    sd = nrm(np.cross(T, (0, 0, 1.)))
    up = np.cross(sd, T)
    A = LIN(-1, 1, m)
    G = P[:, None]+sd[:, None]*(.62*np.sin(A*1.15)/np.sin(1.15))[None, :, None]+up[:, None]*(.44*(np.abs(A)**3))[None, :, None]
    f = fuzz(np.broadcast_to(LIN(0, 6, len(P))[:, None], (len(P), m)), np.broadcast_to(A[None]*2, (len(P), m)), 1.6, 5, seed)
    t = np.where((f > .46)[..., None], lin('#8a7862')*(.7+.5*f)[..., None], lin('#3f8ac0')*(.8+.3*f)[..., None])
    n.grid(G, np.clip(t, 0, 1), 'glaze', flip=False)
    n.grid(G-up[:, None]*.05, '#2f6a98', 'glaze', flip=True)
    for q in (0, -1):
        n.tube(G[:, q], .065, '#e0b03c', 'glaze', 10)
    for a, b, h in ((1.35, .95, 2.45), (1.35, -.35, 2.45), (2.0, .95, 2.45), (2.0, -.35, 2.45)):
        n.rods([(a, b, 0)], [(a, b, h)], .055, '#c8443a', 'iron', 9)
    n.box((1.68, .30, 2.45), (.42, .66, .05), '#c89a68', 'wood', .02)
    for i in range(9):
        n.rods([(2.14+.055*(8-i), -.05, .22+.27*i)], [(2.14+.055*(8-i), .65, .22+.27*i)], .032, '#c8ccd0', 'iron', 7)
    for b in (-.05, .65):
        n.tube(np.array([(2.62, b, 0), (2.10, b, 2.55)]), .040, '#c8443a', 'iron', 7)
    U, V = np.meshgrid(LIN(0, 2*pi, 60), LIN(0, 1, 16), indexing='ij')
    f = fuzz(np.cos(U)*V*3, np.sin(U)*V*3, 1.7, 5, 3)
    n.grid(np.stack([-2.35+1.35*V*np.cos(U), -.5+.95*V*np.sin(U), .10+.05*f-.09*V**4], -1), np.clip(lin('#8a7862')*(.62+.6*f)[..., None], 0, 1), 'glaze', flip=True)
    put(n.bake(), x, y, z, 0, s)


def handaxe(x, y, z, s=1.0, seed=4, c='#8f8474', lean=.32):
    """떼어 낸 자국이 겹겹인 커다란 주먹도끼."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 120), LIN(0, 1, 90), indexing='ij')
    w = 1.02*np.interp(V, [0, .08, .25, .45, .70, .90, 1], [.30, .66, .96, 1.0, .74, .34, .06])
    d = w*np.interp(V, [0, .4, 1], [.52, .46, .34])
    pts = np.random.default_rng(seed).uniform(0, 1, (46, 3))
    X, Y = w*np.cos(A), d*np.sin(A)
    Z = 2.85*V
    D = np.stack([np.hypot((A/(2*pi)-p[0]+.5) % 1-.5, (V-p[1])*.55) for p in pts])
    i0 = D.argmin(0)
    D.sort(axis=0)
    dent = .10*np.clip(D[1]-D[0], 0, .08)/.08
    f = fuzz(np.cos(A)*3, V*7, 1.6, 5, seed)
    g = pts[:, 2][i0]
    k = 1-.12*(1-dent/.10)*.6
    edge = (D[1]-D[0]) < .008
    t = lin(c)*(.62+.34*g+.28*f)[..., None]
    t = np.where(edge[..., None], t*.55, t)
    Yy = Y*k
    G = np.stack([X*k, Yy+lean*Z, Z*math.cos(lean*.6)], -1)
    n.grid(G, np.clip(t, 0, 1), 'stone', flip=False)
    put(n.bake(), x, y, z, 0, s)


def bighydrangea(x, y, z, s=1.0, c='#7fa0d8', seed=4, stem=1.5):
    """사람 머리보다 몇 배 큰 수국 한 송이."""
    n = Net(seed)
    r = n.r
    n.tube(np.array(smooth([(0, .10, 0), (.05, .05, stem*.5), (0, 0, stem)], 6)), .085, '#5f8a3e', 'leaf', 10)
    from models3 import leafblade
    for a in (-.6, .7, 2.6, 3.8):
        leafblade(n, (0, .05, stem*.55+.10*math.sin(a*3)), (math.cos(a), math.sin(a)*.8, .35), 1.05, .34, '#4f8a3a')
    n.ball((0, 0, stem+.62), (.78, .74, .62), mul(c, .5), 'cloth', 20)
    m = 210
    i = np.arange(m)+.5
    ph = np.arccos(1-1.75*i/m)
    th = pi*(1+5**.5)*i
    for a, b in zip(ph, th):
        d = np.array((math.sin(a)*math.cos(b), math.sin(a)*math.sin(b), math.cos(a)))
        o = np.array((0, 0, stem+.60))+d*(.86, .82, .70)
        u = nrm(np.cross(d, (.3, .2, 1.)))
        v = np.cross(d, u)
        cc = np.clip(lin(c)*r.uniform(.84, 1.18)+r.uniform(-.03, .05), 0, 1)
        ro = r.uniform(0, pi/2)
        for k in range(4):
            q = ro+k*pi/2
            e = u*math.cos(q)+v*math.sin(q)
            w = np.cross(d, e)
            V = np.array([o, o+e*.075+w*.062+d*.012, o+e*.150+d*.006, o+e*.075-w*.062+d*.012])
            n.raw(V, np.tile(d, (4, 1)), [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], cc, 'cloth')
        n.ball(tuple(o+d*.02), (.022,)*3, '#f0e8c8', 'cloth', 6)
    put(n.bake(), x, y, z, 0, s)


def flowerdoor(x, y, z, s=1.0, seed=4):
    """연꽃과 모란을 새긴 꽃문살 두 짝."""
    n = Net(seed)
    r = n.r
    W_, H_ = 1.05, 2.7
    for q in (-1, 1):
        cx = q*(W_+.04)
        n.box((cx, .05, H_/2), (W_, .04, H_/2), '#e8dcc0', 'cloth', .01)
        for a, b, u, v in ((cx-W_+.07, H_/2, .07, H_/2), (cx+W_-.07, H_/2, .07, H_/2), (cx, .16, W_, .16), (cx, H_-.10, W_, .10), (cx, .62, W_, .05)):
            n.box((a, 0, b), (u, .10, v), '#8a3a2b', 'wood', .02)
        n.box((cx, .0, .40), (W_-.16, .04, .15), '#3f7a5a', 'wood', .01)
        for d in (-1, 1):                                        # 비스듬한 살
            for i in range(-6, 9):
                P = []
                for t in LIN(0, 1, 40):
                    a, b = -W_+.14+(2*W_-.28)*t, .70+(H_-.90)*((i/6)+d*t*.55*(1 if d > 0 else 1))
                    if .68 < b < H_-.20:
                        P.append((cx+a, -.02, b))
                if len(P) > 1:
                    n.tube(np.array(P), .026, '#6f9a7a', 'wood', 6)
        for j in range(5):
            for i in range(3):
                a, b = cx+(-.58+.58*i), .92+.40*j
                c = ('#d8485a', '#e8a03c', '#d87aa0', '#5f8ac8', '#ece4d0')[(i*2+j*3+(q > 0)) % 5]
                m = 8 if (i+j) % 2 else 6
                for k in range(m):
                    t = 2*pi*k/m
                    n.ball((a+.105*math.cos(t), -.07, b+.105*math.sin(t)), (.075, .035, .075), c, 'glaze', 9)
                for k in range(m):
                    t = 2*pi*(k+.5)/m
                    n.ball((a+.055*math.cos(t), -.10, b+.055*math.sin(t)), (.050, .030, .050), mul(c, 1.18), 'glaze', 8)
                n.ball((a, -.13, b), (.036, .025, .036), '#e8c04a', 'gold', 8)
                for t in (-.7, .7):
                    n.ball((a+.15*math.sin(t), -.05, b-.15), (.060, .020, .040), '#4f8a5a', 'glaze', 7)
        n.tube(np.array([(cx-q*(W_-.16)+.07*math.cos(t), -.13, 1.45+.09*math.sin(t)) for t in LIN(0, 2*pi, 19)]), .018, '#c8a03c', 'gold', 6)
    n.box((0, .04, H_+.09), (2*W_+.20, .16, .11), '#3f7a5a', 'wood', .02)
    n.box((0, .02, -.02), (2*W_+.28, .24, .07), '#a89c88', 'granite', .02)
    put(n.bake(), x, y, z, 0, s)


def ironpot(x, y, z, s=1.0, seed=4, soup='#ece6d4'):
    """사람이 들어가고도 남을 커다란 무쇠솥."""
    n = Net(seed)
    lathe_(n, [(0, .05), (.70, .10), (1.25, .42), (1.48, .92), (1.52, 1.12), (1.68, 1.16), (1.70, 1.24), (1.50, 1.26), (1.42, 1.12), (1.38, 1.06)], '#3f4042', 'iron', seg=72, k=46, wob=.012)
    U, V = np.meshgrid(LIN(0, 2*pi, 60), LIN(0, 1, 20), indexing='ij')
    f = fuzz(np.cos(U)*V*5, np.sin(U)*V*5, 1.5, 4, seed)
    n.grid(np.stack([1.40*V*np.cos(U), 1.40*V*np.sin(U), 1.06+.05*f], -1), np.clip(lin(soup)*(.78+.3*f)[..., None], 0, 1), 'skin', flip=True)
    r = n.r
    for _ in range(300):
        a, q = r.uniform(0, 2*pi), 1.30*math.sqrt(r.random())
        n.ball((q*math.cos(a), q*math.sin(a), 1.12+.03*r.random()), (.055, .035, .028), '#f6f2e6', 'skin', 6)
    for i in range(7):
        a = 2*pi*i/7+.2
        n.ball((1.22*math.cos(a), 1.22*math.sin(a), .12), (.26, .24, .22), ('#8a8272', '#9a9080', '#7a7264')[i % 3], 'stone', 13)
    put(n.bake(), x, y, z, 0, s)


def catapult(x, y, z, s=1.0, rz=0.0, seed=4):
    """큰 돌을 날리는 나무 투석기."""
    n = Net(seed)
    w = '#8a5c38'
    for q in (-1, 1):
        n.box((0, q*.52, .22), (1.35, .09, .10), w, 'wood', .02)
        n.tube(np.array([(-.55, q*.52, .28), (.05, q*.46, 1.85)]), .085, w, 'wood', 10)
        n.tube(np.array([(.72, q*.52, .28), (.05, q*.46, 1.85)]), .085, w, 'wood', 10)
        for a in (-1.0, 1.0):
            n.rods([(a, q*.62, .30)], [(a, q*.74, .30)], .30, mul(w, .8), 'wood', 22)
            n.rods([(a, q*.60, .30)], [(a, q*.78, .30)], .07, '#5a5e62', 'iron', 10)
    for a in (-1.1, 0, 1.1):
        n.box((a, 0, .22), (.08, .55, .08), w, 'wood', .02)
    n.rods([(.05, -.58, 1.82)], [(.05, .58, 1.82)], .07, '#5a5e62', 'iron', 10)
    d = nrm(np.array((-.86, 0, .55)))
    a, b = np.array((.05, 0, 1.82))-d*.95, np.array((.05, 0, 1.82))+d*2.25
    n.tube(np.array([a, b]), [.10, .062], mul(w, 1.15), 'wood', 11)
    n.box(tuple(a+(0, 0, -.32)), (.34, .30, .30), '#7a5030', 'wood', .03)
    n.ball(tuple(b+(0, 0, .16)), (.27, .27, .25), '#9a9080', 'stone', 18)
    n.tube(np.array([b+(.26*math.cos(t), .26*math.sin(t), .05) for t in LIN(0, 2*pi, 25)]), .035, '#c8a868', 'cloth', 7)
    put(n.bake(), x, y, z, rz, s)


def tramcar(x, y, z, s=1.0, rz=0.0, c='#3f7a5a', seed=4):
    """땡땡 소리를 내며 달리는 옛 전차. 앞은 -X."""
    from zoo import tyre
    n = Net(seed)
    L, W_ = 1.75, .56
    n.box((0, 0, .34), (L*.80, .40, .12), '#2f3236', 'iron', .03)
    for q in (-1, 1):
        for a in (-.85, .85):
            tyre(n, a, q*.40, .18)
    n.box((0, 0, .70), (L, W_, .28), c, 'glaze', .06)
    n.box((0, 0, .985), (L+.01, W_+.012, .022), '#e8c868', 'glaze', .006)
    n.box((0, 0, 1.25), (L-.03, W_-.03, .27), '#ece2c8', 'plaster', .04)
    for q in (-1, 1):
        for i in range(7):
            n.box((-L+.36+.47*i, q*(W_-.025), 1.26), (.17, .02, .19), '#f0dc9a' if i % 3 == 1 else '#4a6a78', 'glow' if i % 3 == 1 else 'glass', .02)
    for q in (-1, 1):
        n.box((q*(L-.02), 0, 1.26), (.02, .20, .19), '#4a6a78', 'glass', .02)
        for b in (-.36, .36):
            n.box((q*(L-.02), b, 1.26), (.02, .10, .19), '#4a6a78', 'glass', .02)
        n.ball((q*(L+.03), 0, .78), (.05, .12, .12), '#f8e8b0', 'glow', 14)
    n.box((0, 0, 1.57), (L+.10, W_+.08, .055), mul(c, .75), 'glaze', .04)
    n.box((0, 0, 1.67), (L*.72, .30, .07), '#ece2c8', 'plaster', .03)
    n.tube(np.array([(.35, 0, 1.72), (1.25, 0, 2.45)]), .024, '#3a3e42', 'iron', 6)
    n.box((-.55, -W_-.014, .70), (.34, .01, .10), '#e8c868', 'glaze', .01)
    put(n.bake(), x, y, z, rz, s)


def bigstrawberry(x, y, z, s=1.0, seed=4):
    """산처럼 큰 딸기."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 130), LIN(0, 1, 90), indexing='ij')
    q = np.interp(V, [0, .06, .22, .50, .78, .92, 1], [.02, .28, .66, .98, 1.06, .82, .30])*(1+.035*np.cos(A*5))
    row = np.floor(V*15)
    u = (A*(9)/pi+.5*(row % 2)) % 1
    v = (V*15) % 1
    e = np.hypot((u-.5)*1.4, (v-.5))
    pit = np.clip(1-e/.30, 0, 1)
    q = q-.050*pit**.7
    f = fuzz(np.cos(A)*3, V*6, 1.5, 4, seed)
    t = lin('#d02c34')*(.74+.36*f+.10*np.sin(V*3))[..., None]
    t = np.where((e < .15)[..., None], lin('#f0d880'), np.where((e < .26)[..., None], t*.72, t))
    n.grid(np.stack([q*np.cos(A), q*np.sin(A)*.94, 2.25*V], -1), np.clip(t, 0, 1), 'glaze', flip=False)
    from models3 import leafblade
    for i in range(11):
        a = 2*pi*i/11
        leafblade(n, (.12*math.cos(a), .12*math.sin(a), 2.26), (math.cos(a), math.sin(a), .16+.22*(i % 2)), .98, .20, '#4f9a3a')
    n.tube(np.array(smooth([(0, 0, 2.2), (.05, .02, 2.55), (.22, .06, 2.85)], 6)), .085, '#6fa84a', 'leaf', 10)
    put(n.bake(), x, y, z, 0, s)


def waterslide(x, y, z, s=1.0, seed=4):
    """물이 흘러내리는 노란 소용돌이 미끄럼틀."""
    n = Net(seed)
    m = 90
    T = LIN(0, 1, m)
    a = -2.2+T*2*pi*1.35
    R_ = 1.05+.35*T
    P = np.stack([R_*np.cos(a), R_*.86*np.sin(a), 2.65-2.35*T**.9], 1)
    P = np.concatenate([P, P[-1]+np.outer(LIN(.05, 1, 12), nrm(P[-1]-P[-3])*(1.0, 1.0, .1))*.95])
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    sd = nrm(np.cross(d, (0, 0, 1.)))
    up = np.cross(sd, d)
    A = LIN(-1.25, 1.25, 17)
    G = P[:, None]+sd[:, None]*(.40*np.sin(A)/np.sin(1.25))[None, :, None]+up[:, None]*(.40*(1-np.cos(A)))[None, :, None]
    c = np.where(np.abs(A[None, :, None]) < .55, lin('#a8dcec'), lin('#f0c040'))*np.ones((len(P), 17, 3))
    c = c*(.86+.20*np.sin(np.arange(len(P))*.9))[:, None, None]
    n.grid(G, np.clip(c, 0, 1), 'glaze', flip=False)
    n.grid(G-up[:, None]*.05, '#d89a2c', 'glaze', flip=True)
    for q in (0, -1):
        n.tube(G[:, q], .055, '#e8883c', 'glaze', 9)
    n.rods([(0, 0, 0)], [(0, 0, 2.95)], .15, '#3f78a8', 'iron', 18)
    for t in (12, 30, 48, 66):
        p = P[t]
        n.tube(np.array([(0, 0, p[2]-.12), tuple(p-(0, 0, .08))]), .045, '#3f78a8', 'iron', 8)
    n.box((P[0][0], P[0][1], 2.58), (.55, .50, .05), '#c89a68', 'wood', .02)
    for u, v in ((-.45, -.4), (.45, -.4), (-.45, .4), (.45, .4)):
        n.rods([(P[0][0]+u, P[0][1]+v, 0)], [(P[0][0]+u, P[0][1]+v, 3.45)], .040, '#c8443a', 'iron', 8)
    U, V = np.meshgrid(LIN(-1, 1, 15), LIN(-1, 1, 15), indexing='ij')
    n.grid(np.stack([P[0][0]+.68*U, P[0][1]+.62*V, 3.40+.42*(1-np.maximum(np.abs(U), np.abs(V)))], -1), np.where((np.abs(U) > np.abs(V))[..., None], lin('#c8443a'), lin('#ece6d8')), 'cloth', flip=False)
    put(n.bake(), x, y, z, 0, s)


def walnutcake(x, y, z, s=1.0, half=False, seed=4):
    """호두 모양으로 구운 커다란 호두과자. half면 반을 갈라 팥과 호두가 보인다."""
    n = Net(seed)
    r = n.r
    A, B_ = np.meshgrid(LIN(0, (pi if half else 2*pi), 140), LIN(-pi/2, pi/2, 90), indexing='ij')
    if half:
        A = A+0
    X, Y, Z = np.cos(B_)*np.cos(A), np.cos(B_)*np.sin(A), np.sin(B_)
    f = fuzz(X*4+2, Z*4+Y*2, 1.9, 5, seed)
    g = np.clip(np.abs(np.sin(X*8.5+3.2*fuzz(X*2.2+7, Z*2.2+Y*2, 1.5, 3, seed+5)+Z*3.0*np.sign(X)))*1.25, 0, 1)
    seam = np.exp(-(X/.085)**2)
    q = 1+.055*(g-.6)+.05*seam
    t = lin('#a8642c')*(.46+.52*g+.24*f)[..., None]
    t = np.where((seam > .55)[..., None], lin('#8a4c20'), t)
    G = np.stack([.98*q*X, .92*q*Y, .92+.88*q*Z], -1)
    n.grid(G, np.clip(t, 0, 1), 'skin', flip=True)
    if half:
        U, V = np.meshgrid(LIN(0, 1, 40), LIN(0, 2*pi, 90), indexing='ij')
        f = fuzz(U*np.cos(V)*6, U*np.sin(V)*6, 1.6, 5, seed+2)
        t = np.where((U > .84)[..., None], lin('#e8c890'), np.where((U > .80)[..., None], lin('#d0a060'), lin('#5a2c24')*(.7+.7*f)[..., None]))
        n.grid(np.stack([.95*U*np.cos(V), -.02+.0*U-.03*(f-.5), .92+.85*U*np.sin(V)], -1), np.clip(t, 0, 1), 'skin', flip=True)
        for a, h in ((-.28, 1.10), (.26, .78), (.12, 1.28)):
            for i in range(5):
                n.ball((a+r.uniform(-.09, .09), -.09, h+r.uniform(-.07, .07)), (.085, .06, .07), ('#c89a5c', '#b8864a')[i % 2], 'wood', 10)
    put(n.bake(), x, y, z, 0, s)


def stoneoven(x, y, z, s=1.0, seed=4):
    """불을 지핀 둥근 돌가마. 입에서 빵이 익는다."""
    n = Net(seed)
    r = n.r
    A, B_ = np.meshgrid(LIN(0, 2*pi, 150), LIN(0, pi/2, 70), indexing='ij')
    X, Y, Z = np.cos(B_)*np.cos(A), np.cos(B_)*np.sin(A), np.sin(B_)
    row = np.floor(B_/.165)
    u = (A*(11-row)/(2*pi)*1.6+.5*(row % 2)) % 1
    v = (B_/.165) % 1
    jt = (np.abs(u-.5) > .44) | (np.abs(v-.5) > .42)
    pick = (np.sin(np.floor(A*(11-row)/(2*pi)*1.6+.5*(row % 2))*12.9+row*7.3)*43758.5) % 1
    f = fuzz(X*3, Z*3+Y, 1.6, 5, seed)
    t = np.stack([lin(c) for c in ('#b8a088', '#a08a74', '#c8b49c')])[(pick*2.99).astype(int)]*(.66+.5*f)[..., None]
    t = np.where(jt[..., None], t*.5, t)
    mouth = (Y < 0) & (np.abs(X) < .46*np.sqrt(np.clip(1-(Z/.62)**2, 0, 1))+.0) & (Z < .62)
    q = np.where(mouth, .62, 1.0)*(1+np.where(jt, -.012, .012))
    fire_ = lin('#e8742c')*(.4+.9*np.exp(-((Z-.12)/.20)**2))[..., None]+lin('#f8d060')*np.exp(-((Z-.05)/.10)**2)[..., None]*.7
    t = np.where(mouth[..., None], fire_, t)
    n.grid(np.stack([1.35*q*X, 1.25*q*Y, .55+1.25*q*Z], -1), np.clip(t, 0, 1), 'stone', flip=True)
    course(n, (-1.45, -1.28), (1.45, -1.28), 0, .28, .5, ('#a89a86', '#988a76', '#b8aa96'), .42, (0, -1))
    course(n, (-1.45, -1.28), (1.45, -1.28), .28, .28, .5, ('#a89a86', '#988a76', '#b8aa96'), .42, (0, -1))
    n.box((0, 0, .27), (1.45, 1.25, .27), '#988a76', 'stone', .03)
    n.box((0, -1.18, .56), (.72, .42, .045), '#c8b49c', 'granite', .02)
    for a in LIN(0, pi, 11):
        n.box((.60*math.cos(a), -1.12, .58+.72*math.sin(a)), (.12, .13, .075), ('#a8604a', '#b8705a')[int(a*3.5) % 2], 'stone', .02, 0, 0)
    for a, b in ((-.24, -1.22), (.22, -1.30)):
        n.ball((a, b, .70), (.20, .15, .12), '#d09450', 'skin', 14)
    n.rods([(.35, .35, 1.55)], [(.35, .35, 2.45)], .19, '#a08a74', 'stone', 16)
    n.rods([(.35, .35, 2.42)], [(.35, .35, 2.52)], .24, '#8a7664', 'stone', 16)
    put(n.bake(), x, y, z, 0, s)


def popgun(x, y, z, s=1.0, rz=0.0, seed=4):
    """뻥 소리와 함께 튀밥을 쏟는 옛날 뻥튀기 기계. 입은 -X."""
    n = Net(seed)
    r = n.r
    P = [(-.62, .22), (-.50, .34), (-.10, .44), (.32, .42), (.62, .26), (.72, .14)]
    A = LIN(0, 2*pi, 41)
    G = np.stack([np.stack([np.full(41, a), q*np.cos(A), .92+q*np.sin(A)], 1) for a, q in smooth([(a, q, 0) for a, q in P], 6)[:, :2]], 0) if hasattr(smooth([(0, 0, 0), (1, 0, 0)], 2), 'shape') else np.stack([np.stack([np.full(41, a), q*np.cos(A), .92+q*np.sin(A)], 1) for a, q, _ in smooth([(a, q, 0) for a, q in P], 6)], 0)
    n.grid(G, '#4a4e52', 'iron', flip=True)
    n.grid(G, '#4a4e52', 'iron', flip=False)
    n.rods([(.70, 0, .92)], [(1.05, 0, .92)], .045, '#8a9094', 'iron', 9)
    n.tube(np.array([(1.05, 0, .92), (1.05, 0, 1.28), (1.28, 0, 1.28)]), .035, '#8a9094', 'iron', 8)
    n.rods([(.45, 0, 1.30)], [(.45, 0, 1.46)], .12, '#c8a03c', 'gold', 16)
    for q in (-1, 1):
        for a in (-.45, .60):
            n.tube(np.array([(a, q*.34, 0), (a*.8, 0, .72)]), .045, '#6a4630', 'iron', 7)
    n.ball((0, 0, .18), (.36, .26, .14), '#3a3230', 'iron', 14)
    from models2 import flames
    for i in range(46):                                          # 쏟아지는 튀밥과 그물 자루
        t = r.random()
        n.ball((-.85-1.35*t, r.uniform(-.40, .40)*(.4+.8*t), .92-.55*t+r.uniform(-.20, .25)), (r.uniform(.06, .10),)*3, ('#f4ecd8', '#ece0c0', '#f8f2e4')[i % 3], 'snow', 8)
    U, V = np.meshgrid(LIN(0, 1, 26), LIN(0, 2*pi, 34), indexing='ij')
    q = .30+.36*np.sin(U*pi*.62)
    c = np.where(((np.abs(((U*13) % 1)-.5) > .34) | (np.abs(((V*13/pi) % 1)-.5) > .34))[..., None], lin('#c8a868'), lin('#8a6a40'))
    keep = np.stack([-.72-1.75*U, q*np.cos(V), .92-.42*U+q*np.sin(V)], -1)
    n.grid(keep[:, 17:], c[:, 17:], 'cloth', flip=True)
    n.grid(keep[:, 17:], c[:, 17:]*.7, 'cloth', flip=False)
    put(n.bake(), x, y, z, rz, s)


def millstone(x, y, z, s=1.0, seed=4):
    """소가 끌던 커다란 연자방아."""
    n = Net(seed)
    c = '#a89e8c'
    lathe_(n, [(0, .50), (1.25, .50), (1.42, .44), (1.46, .20), (1.40, 0)], c, 'granite', seg=64, k=26)
    lathe_(n, [(0, .52), (.98, .52), (1.05, .56), (1.12, .52)], mul(c, .8), 'granite', seg=64, k=10)
    n.rods([(0, 0, .45)], [(0, 0, 1.85)], .10, '#7a5030', 'wood', 12)
    n.rods([(.30, 0, 1.17)], [(.88, 0, 1.17)], .64, mul(c, 1.06), 'granite', 48)
    n.rods([(.87, 0, 1.17)], [(.91, 0, 1.17)], .30, mul(c, .8), 'granite', 30)
    n.tube(np.array([(-.15, 0, 1.17), (1.85, 0, 1.17)]), .060, '#8a5c38', 'wood', 9)
    n.box((.58, 0, 1.72), (.55, .09, .05), '#8a5c38', 'wood', .02)
    r = n.r
    for _ in range(120):
        a, q = r.uniform(0, 2*pi), r.uniform(.3, .95)
        n.ball((q*math.cos(a), q*math.sin(a), .55), (.030, .022, .016), '#e0c070', 'straw', 5)
    put(n.bake(), x, y, z, 0, s)


def helipad(x, y, z, s=1.0, rz=0.0, c='#5f7a4a', seed=4):
    """두 발로 앉은 구조 헬리콥터보다 큰 병영 헬리콥터. 머리는 -X."""
    from zoo import fuselage, slab
    n = Net(seed)
    U, A = np.meshgrid(LIN(0, 1, 60), LIN(0, 2*pi, 45), indexing='ij')
    q = np.interp(U, [0, .05, .16, .38, .52, .62, .97, 1], [.06, .30, .50, .56, .42, .20, .10, .05])
    zz = 1.02+np.interp(U, [0, .15, .5, 1], [-.10, 0, .05, .30])
    f = fuzz(U*6, np.sin(A)*2, 1.5, 4, seed)
    t = lin(c)*(.72+.42*f)[..., None]
    t = np.where((fuzz(U*7+3, np.cos(A)*2+np.sin(A), 1.5, 3, 9) > .56)[..., None], lin('#8a7a4e')*(.8+.3*f)[..., None], t)
    win = (U < .24) & (np.sin(A) > -.10) & (U > .035)
    t = np.where((win & (np.abs(np.cos(A)) > .06) & (np.abs(U-.13) > .010))[..., None], lin('#2f4a5a')*(.8+.5*np.sin(A))[..., None], t)
    n.grid(np.stack([-1.55+3.7*U, q*np.cos(A), zz+q*np.sin(A)*.98], -1), np.clip(t, 0, 1), 'glaze', flip=True)
    n.box((.30, -.53, 1.02), (.34, .02, .30), '#26343c', 'glass', .02)
    n.box((.15, 0, 1.66), (.55, .26, .16), mul(c, .85), 'glaze', .06)
    n.rods([(.10, 0, 1.75)], [(.10, 0, 2.02)], .07, '#3a3e42', 'iron', 10)
    for k in range(4):
        a = .45+k*pi/2
        n.box((.10+1.12*math.cos(a), 1.12*math.sin(a), 2.03), (1.10, .075, .014), '#2f3236', 'iron', .004, a)
    n.ball((.10, 0, 2.06), (.14, .14, .08), '#3a3e42', 'iron', 12)
    n.box((2.05, 0, 1.66), (.16, .03, .36), c, 'glaze', .01, 0, 0)
    for k in range(3):
        a = 2*pi*k/3
        n.box((2.10, -.09, 1.55), (.028, .01, .30), '#2f3236', 'iron', .002, 0, a)
    for q_ in (-1, 1):
        n.tube(np.array(smooth([(-.95, q_*.52, .16), (-.75, q_*.52, .05), (.85, q_*.52, .05), (1.0, q_*.52, .08)], 6)), .040, '#3a3e42', 'iron', 8)
        for a in (-.45, .55):
            n.tube(np.array([(a, q_*.52, .05), (a*.8, q_*.28, .62)]), .030, '#3a3e42', 'iron', 7)
    put(n.bake(), x, y, z, rz, s)


def ziptower(x, y, z, s=1.0, h=3.6, seed=4):
    """줄을 타고 내려오는 훈련 탑."""
    n = Net(seed)
    for a in (-.62, .62):
        for b in (-.52, .52):
            n.rods([(a, b, 0)], [(a, b, h+.75)], .060, '#5f7a4a', 'iron', 9)
    for k in range(4):
        zz = h*k/4
        for b in (-.52, .52):
            n.tube(np.array([(-.62, b, zz), (.62, b, zz+h/4)]), .028, '#5f7a4a', 'iron', 6)
            n.tube(np.array([(.62, b, zz), (-.62, b, zz+h/4)]), .028, '#5f7a4a', 'iron', 6)
    n.box((0, 0, h), (.78, .66, .06), '#c89a68', 'wood', .02)
    for b in (.60,):
        n.tube(np.array([(-.74, b, h+.55), (.74, b, h+.55)]), .032, '#e0b03c', 'iron', 7)
    n.box((0, 0, h+.80), (.86, .74, .05), '#3f5a3a', 'glaze', .03)
    U, V = np.meshgrid(LIN(-1, 1, 15), LIN(-1, 1, 15), indexing='ij')
    n.grid(np.stack([.92*U, .80*V, h+.85+.50*(1-np.maximum(np.abs(U), np.abs(V)))], -1), '#5f7a4a', 'glaze', flip=False)
    n.box((0, -.60, h*.5), (.52, .03, h*.42), '#8a7a4e', 'wood', .01)
    for i in range(9):
        n.box((-.30+.60*(i % 2), -.66, h*.12+.32*i), (.09, .05, .06), ('#c8443a', '#3f78a8', '#e0b03c')[i % 3], 'glaze', .02)
    put(n.bake(), x, y, z, 0, s)


def bluedome(x, y, z, s=1.0, seed=4):
    """하얀 벽에 파란 둥근 지붕을 인 집."""
    n = Net(seed)
    n.box((0, 0, .75), (1.10, .85, .75), '#f0ece4', 'plaster', .06)
    n.rods([(0, 0, 1.45)], [(0, 0, 1.92)], .74, '#f0ece4', 'plaster', 40)
    A, B_ = np.meshgrid(LIN(0, 2*pi, 90), LIN(0, pi/2, 40), indexing='ij')
    f = fuzz(np.cos(A)*3, B_*3, 1.5, 4, seed)
    rib = np.abs(((A*8/pi) % 1)-.5) > .455
    n.grid(np.stack([.80*np.cos(B_)*np.cos(A), .80*np.cos(B_)*np.sin(A), 1.92+.78*np.sin(B_)], -1), np.clip(lin('#2f68b0')*(.74+.4*f)[..., None]*np.where(rib, .78, 1)[..., None], 0, 1), 'glaze', flip=True)
    n.tube(np.array([(.80*math.cos(t), .80*math.sin(t), 1.93) for t in LIN(0, 2*pi, 49)]), .050, '#f4f0e8', 'plaster', 8)
    n.ball((0, 0, 2.76), (.07, .07, .10), '#e0c060', 'gold', 10)
    for a in (-.55, .55):
        n.box((a, -.86, .92), (.17, .03, .26), '#2f68b0', 'wood', .02)
        n.box((a, -.885, .92), (.13, .02, .22), '#4a6a78', 'glass', .01)
        n.box((a, -.95, .60), (.24, .10, .05), '#f4f0e8', 'plaster', .02)
        for i in range(9):
            n.ball((a-.18+.045*i, -.97, .69+.03*(i % 2)), (.045, .045, .045), ('#d8487a', '#e87a98')[i % 2], 'cloth', 7)
    n.box((0, -.86, .48), (.22, .03, .48), '#2f68b0', 'wood', .02)
    n.box((0, -1.0, .04), (.36, .20, .05), '#e4dcd0', 'plaster', .02)
    put(n.bake(), x, y, z, 0, s)


def islet(x, y, rx=1.2, ry=.5, h=.36, seed=4, c='#7fa348', sand='#d2b98c'):
    """물 위에 뜬 작은 섬. 가장자리에 모래와 갯바위가 있고 위는 풀밭이다. 나무는 높이 .25쯤에 심는다."""
    n = Net(seed+int(abs(x*7+y*3)))
    U, V = np.meshgrid(LIN(0, 2*pi, 121), LIN(0, 1, 46), indexing='ij')
    f = fuzz(np.cos(U)*2.2+x, np.sin(U)*2.2+y, 1.5, 4, seed)
    g = fuzz(np.cos(U)*V*rx*4+x, np.sin(U)*V*ry*4+y, 1.6, 4, seed+2)
    q = V*(1+.34*(f-.5))
    X, Y = x+rx*1.08*q*np.cos(U), y+ry*1.12*q*np.sin(U)
    Z = h*(1-V**3.2)*(.80+.4*g)-.06*V**6
    t = np.where((V < .80+.16*(g-.5))[..., None], lin(c)*(.58+.72*g)[..., None], lin(sand)*(.74+.42*g)[..., None])
    m = int(46*.80)
    n.grid(np.stack([X[:, :m], Y[:, :m], Z[:, :m]], -1), np.clip(t[:, :m], 0, 1), 'grass', flip=False)
    n.grid(np.stack([X[:, m-1:], Y[:, m-1:], Z[:, m-1:]], -1), np.clip(t[:, m-1:], 0, 1), 'soil', flip=False)
    k = int(9+7*rx)
    for i in range(k):
        a = 2*pi*i/k+n.r.uniform(-.12, .12)
        if n.r.uniform() < .22:
            continue
        slabrock(n, (x+rx*1.05*math.cos(a), y+ry*1.08*math.sin(a), .03), (float(n.r.uniform(.07, .19)), float(n.r.uniform(.06, .14)), float(n.r.uniform(.06, .16))), ('#8f8678', '#7d7468', '#a09688')[i % 3], i+seed, .10)
    n.bake()


def muddy(fn, c='#8a7258', much=.5, seed=5):
    """fn이 빚은 사람에게 진흙을 바른다. 아래쪽은 흠뻑, 위쪽은 군데군데 튄다. 얼굴과 옷 빛깔은 남는다."""
    import bpy
    old = {o.name for o in bpy.data.objects}
    fn()
    k = lin(c)
    for o in [o for o in bpy.data.objects if o.name not in old and o.type == 'MESH' and len(o.data.vertices) > 8]:
        m = len(o.data.vertices)
        a = o.data.attributes.get('tint')
        if a is None:
            continue
        v = np.empty(m*3, np.float32)
        o.data.vertices.foreach_get('co', v)
        v = v.reshape(-1, 3)
        h = (v[:, 2]-v[:, 2].min())/max(.1, float(np.ptp(v[:, 2])))
        f = fuzz(v[:, 0]*3.4+v[:, 1]*2.1, v[:, 2]*3.4-v[:, 1]*1.7, 1.6, 4, seed)
        w = np.clip((f-(1-much)*.62-.52*h+.10)*9, 0, 1)
        t = np.empty(m*4, np.float32)
        a.data.foreach_get('color', t)
        t = t.reshape(-1, 4)
        t[:, :3] = t[:, :3]*(1-w[:, None])+k*(.62+.6*f)[:, None]*w[:, None]
        a.data.foreach_set('color', np.clip(t, 0, 1).ravel())


def waveroof(x0, x1, y0, y1, hf, c='#dfe4e8', seam='#a8b0b6', ribs=22, glass=False, thick=.10, seed=4):
    """넓은 역 지붕. hf(u, v)는 자리마다의 높이(u는 왼쪽에서 오른쪽, v는 앞에서 뒤로 0~1). 이음매가 줄지었다."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(0, 1, ribs*8+1), LIN(0, 1, 33), indexing='ij')
    X, Y, Z = x0+(x1-x0)*U, y0+(y1-y0)*V, hf(U, V)
    k = np.abs((U*ribs) % 1-.5) > .445
    if glass:
        k |= np.abs((V*6) % 1-.5) > .465
    f = fuzz(U*9, V*3, 1.6, 5, seed)
    T = np.where(k[..., None], lin(seam)*(.85+.2*f)[..., None], lin(c)*(.80+.30*f)[..., None])
    n.grid(np.stack([X, Y, Z+.035*k], -1), np.clip(T, 0, 1), 'glass' if glass else 'iron', flip=False)
    n.grid(np.stack([X, Y, Z-thick], -1), mul(seam, .55), 'iron', flip=True)
    for i, r in ((0, .055), (-1, .055)):                         # 처마 테두리
        n.tube(np.stack([X[:, i], Y[:, i], Z[:, i]-thick*.4], 1), r, seam, 'iron', 9)
        n.tube(np.stack([X[i], Y[i], Z[i]-thick*.4], 1), r, seam, 'iron', 9)
    n.bake()


def glassbox(x, y, z, w, d, h, cols=6, rows=6, glass='#6f9fb8', frame='#e4e6e4', roof='#d8dad6', lit=.25, seed=4):
    """유리벽을 두른 네모난 건물. (x, y, z)는 바닥 가운데이고 w, d는 반너비, h는 높이."""
    n = Net(seed)
    r = n.r
    n.box((x, y, z+h/2), (w-.04, d-.04, h/2), mul(glass, .45), 'iron', .01)
    for i in range(cols):
        for j in range(rows):
            t = r.uniform(.82, 1.12)
            on = r.random() < lit
            a, b = x-w+2*w*(i+.5)/cols, z+h*(j+.5)/rows
            n.box((a, y-d+.01, b), (w/cols*.90, .014, h/rows*.45), '#f4dca4' if on else mul(glass, t), 'glow' if on else 'glass', .004)
    m = max(2, int(cols*d/w))
    for i in range(m):
        for j in range(rows):
            n.box((x+w-.01, y-d+2*d*(i+.5)/m, z+h*(j+.5)/rows), (.014, d/m*.90, h/rows*.45), mul(glass, r.uniform(.70, .96)), 'glass', .004)
    for i in range(cols+1):
        n.box((x-w+2*w*i/cols, y-d-.012, z+h/2), (.020, .020, h/2), frame, 'iron', .004)
    for j in range(rows+1):
        n.box((x, y-d-.008, z+h*j/rows), (w, .016, .018), frame, 'iron', .004)
        n.box((x+w+.008, y, z+h*j/rows), (.016, d, .018), frame, 'iron', .004)
    n.box((x, y, z+h+.05), (w+.10, d+.10, .07), roof, 'plaster', .02)
    n.box((x+w*.30, y+d*.2, z+h+.20), (w*.26, d*.3, .10), mul(roof, .9), 'plaster', .02)
    n.bake()


def curtainwave(x0, x1, y, z, hf, seed=4, glass='#7fa9bc', frame='#dfe6e8', cols=26, rows=16, reach=2.3):
    """파도처럼 앞으로 넘어오는 유리벽. hf(u)는 자리마다의 높이."""
    n = Net(seed)
    U, S = np.meshgrid(LIN(0, 1, cols*6+1), LIN(0, 1, rows*5+1), indexing='ij')
    H = hf(U)
    a = np.clip((S-.55)/.45, 0, 1)*pi*.62                        # 위쪽이 둥글게 앞으로 넘어온다
    q = np.clip(S/.55, 0, 1)
    R = reach*.62
    Y = y+.10*np.sin(q*pi)-R*np.sin(a)*1.15
    Z = z+(H-R*.55)*q+R*.55*np.sin(np.minimum(a, pi/2))*1.0-R*.55*(1-np.cos(np.maximum(a-pi/2, 0)))*1.6
    k = (np.abs((U*cols) % 1-.5) > .44) | (np.abs((S*rows) % 1-.5) > .44)
    f = fuzz(U*6, S*4, 1.5, 5, seed)
    pan = (np.sin(np.floor(U*cols)*12.9+np.floor(S*rows)*78.2)*43758.5) % 1
    T = np.where(k[..., None], lin(frame)*(.85+.2*f)[..., None], lin(glass)*(.72+.34*pan+.16*f)[..., None])
    X = x0+(x1-x0)*U
    n.grid(np.stack([X, Y, Z], -1), np.clip(T, 0, 1), 'glass', flip=True)
    n.grid(np.stack([X, Y+.03, Z-.02], -1), mul(glass, .4), 'iron', flip=False)
    for i in (0, -1):
        n.tube(np.stack([X[i], Y[i], Z[i]], 1), .05, frame, 'iron', 9)
    n.tube(np.stack([X[:, -1], Y[:, -1], Z[:, -1]], 1), .05, frame, 'iron', 9)
    n.bake()


def spotseal(x, y, z, s=1.0, rz=0.0, c='#b4aea4', seed=5):
    """모래톱에 엎드려 고개를 든 점박이물범. 머리는 -X."""
    from fauna import finish, bend, squash
    r = np.random.default_rng(seed)
    P = [(1.45, .10, .16), (1.05, .06, .30), (.35, 0, .44), (-.35, -.04, .47), (-.82, -.12, .62), (-1.02, -.20, .80)]
    W = [.09, .27, .45, .43, .30, .24]
    d = mul(c, .78)
    L = [(bend(P, W, 9), c, .03, 'skin'), (E((-1.10, -.26, .92), (.265, .245, .225)), c, .05, 'skin'), (E((-1.24, -.44, .84), (.135, .12, .10)), '#d4cec2', .03, 'skin'),
         (E((-1.28, -.55, .885), (.040, .030, .026)), '#2a2422', .008, 'glaze')]
    for q in (-1, 1):
        L += [(bend([(-.50, q*.34-.04, .34), (-.62, q*.58-.06, .16), (-.86, q*.72-.08, .07)], [.12, .11, .06], 6), d, .02, 'skin'), (E((-.94, q*.76-.08, .055), (.17, .10, .035), (0, 0, q*.5)), d, .015, 'skin'),
              (E((1.62, .10+q*.13, .13), (.24, .10, .055), (0, 0, q*.38)), d, .02, 'skin')]
    D_ = [(E((-1.215+q*.115, -.455+.055*q, .985), (.036, .026, .038)), '#16110f', .004, 'glaze') for q in (-1, 1)]
    T, R_ = np.array(P), np.array(W)
    for _ in range(70):                                          # 등과 옆구리의 점
        t = r.uniform(.6, 4.4)
        i = int(t)
        p, w = T[i]+(T[i+1]-T[i])*(t-i), R_[i]+(R_[i+1]-R_[i])*(t-i)
        a = r.uniform(.05, pi-.05)
        v = np.array((0, -math.cos(a), math.sin(a)))
        k = r.uniform(.030, .062)
        D_.append((E(tuple(p+v*w*.985), (k*1.2, k, k)), mul(c, r.uniform(.38, .55)), .004, 'skin'))
    finish(L, D_, x, y, z, s, rz)
    n = Net(5)
    for q in (-1, 1):
        for i in range(7):
            n.tube(np.array([(-1.27+q*.05, -.53, .83-.012*i), (-1.30+q*(.24+.02*i), -.62, .80-.035*i)]), [.007, .003], '#ece6da', 'hair', 4)
    put(n.bake(), x, y, z, rz, s)


def jetliner(x, y, z, s=1.0, rz=0.0, c='#3f78a8', gear=True, seed=2):
    """여객기. 앞은 -X. gear이면 바퀴를 내려 z에 선다."""
    from zoo import fuselage, slab, WIN
    n = Net(seed)
    q, w = tame(c, .85, .74), '#d3d0c8'
    h = .50
    fuselage(n, 1.36, .215, '#ece8de', zc=h)
    U, V = np.meshgrid(LIN(-1.02, .98, 90), LIN(-.030, .012, 5), indexing='ij')
    for k in (-1, 1):
        G = np.stack([U, k*np.sqrt(np.maximum(.2165**2-V**2, 0)), h+V], -1)
        n.grid(G, q, 'glaze', flip=k > 0)                        # 옆구리의 색 띠
        slab(n, [(-.32, k*.15, h-.09), (.30, k*.15, h-.09), (.74, k*1.42, h+.07), (.54, k*1.42, h+.07)], .022, w)
        slab(n, [(.54, k*1.42, h+.07), (.74, k*1.42, h+.07), (.84, k*1.48, h+.30), (.74, k*1.48, h+.30)], .012, q)
        slab(n, [(.96, k*.08, h+.10), (1.24, k*.08, h+.10), (1.42, k*.56, h+.15), (1.30, k*.56, h+.15)], .015, w)
        n.rods([(-.26, k*.60, h-.17)], [(.12, k*.60, h-.17)], .100, q, 'glaze', 20, r2=.072)
        n.rods([(-.268, k*.60, h-.17)], [(-.248, k*.60, h-.17)], .084, '#2a2c30', 'iron', 20)
        n.box((-.04, k*.57, h-.09), (.14, .02, .05), w, 'glaze', .01)
        for i in range(22):
            n.ball((-.92+.082*i, k*.208, h+.062), (.017, .012, .026), WIN, 'glass', 7)
        for d in (-1.02, .30):
            n.box((d, k*.212, h+.02), (.034, .010, .085), mul('#ece8de', .80), 'glaze', .004)
        n.grid(np.array([[(-1.225, k*.045, h+.125), (-1.08, k*.135, h+.140)], [(-1.155, k*.040, h+.178), (-1.05, k*.110, h+.190)]]), WIN, 'glass', flip=k < 0)
    slab(n, [(.84, 0, h+.18), (1.24, 0, h+.14), (1.44, 0, h+.72), (1.24, 0, h+.72)], .022, q)
    if gear:
        for gx, gy in ((-.98, 0), (.16, -.24), (.16, .24)):
            n.rods([(gx, gy, h-.10)], [(gx, gy, .08)], .020, '#8a9096', 'iron', 8)
            for k in (-1, 1):
                n.rods([(gx, gy+k*.022, .075)], [(gx, gy+k*.062, .075)], .075, '#2a2c30', 'iron', 18)
    put(n.bake(), x, y, z, rz, s)


def handlecup(x, y, z, s=1.0, seed=4, c='#7f858a'):
    """손잡이가 달린 백제 토기 잔. 겉에 물결무늬와 돌림띠를 새겼다."""
    n = Net(seed)
    f = fuzz
    A, V = np.meshgrid(LIN(0, 2*pi, 121), LIN(0, 1, 70), indexing='ij')
    R_ = np.interp(V, [0, .04, .10, .55, .92, 1], [.40, .50, .54, .60, .66, .70])
    line = np.abs((V*7) % 1-.5) > .42
    wave = (np.abs(V-.62) < .10) & (np.abs(np.sin(A*14)*.055+.62-V) < .014)
    t = f(np.cos(A)*3, np.sin(A)*3+V*4, 1.4, 5, seed)
    T = lin(c)*(.62+.62*t)[..., None]*np.where(line | wave, .62, 1)[..., None]
    n.grid(np.stack([R_*np.cos(A), R_*np.sin(A), 1.12*V+.02], -1), np.clip(T, 0, 1), 'stone', flip=True)
    n.grid(np.stack([(R_-.07)*np.cos(A), (R_-.07)*np.sin(A), .10+1.04*V], -1), mul(c, .42), 'stone', flip=False)
    n.tube(np.array([(.665*math.cos(a), .665*math.sin(a), 1.14) for a in LIN(0, 2*pi, 73)]), .040, mul(c, .92), 'stone', 9, cap=False)
    P = smooth([(.60, -.10, .92), (.88, -.16, .96), (1.04, -.18, .70), (.92, -.16, .42), (.60, -.10, .34)], 8)
    n.tube(np.array(P), .085, mul(c, .88), 'stone', 12)
    put(n.bake(), x, y, z, 0, s)


def typeblock(x, y, z, s=1.0, t='直', rz=0.0, c='#a8803c', seed=4):
    """글자를 돋을새김한 커다란 금속활자. 글자는 앞을 본다."""
    from models6 import jamo

    def body():
        n = Net(seed)
        n.box((0, 0, .62), (.56, .34, .62), c, 'bronze', .05)
        n.box((0, -.345, .62), (.50, .012, .56), mul(c, .34), 'bronze', .02)
        for e in (-1, 1):
            n.box((e*.53, -.355, .62), (.030, .022, .59), mul(c, 1.1), 'bronze', .01)
            n.box((0, -.355, .62+e*.585), (.56, .022, .030), mul(c, 1.1), 'bronze', .01)
        n.bake()
        jamo(0, -.42, .19, t, .46, '#f0c860', 'gold', 0, .10)
    pose(body, x, y, z+.10*s, -.52, 0, rz, s)


def microscope(x, y, z, s=1.0, rz=-.5, c='#e4e6e4', seed=4):
    """커다란 현미경. 재물대에 밝은 빛이 올라온다."""
    n = Net(seed)
    k, m = '#2c3036', '#9aa2a8'
    n.box((0, .10, .09), (.52, .62, .09), k, 'glaze', .05)
    n.box((0, .02, .26), (.40, .44, .10), c, 'glaze', .05)
    P = smooth([(0, .46, .30), (0, .60, .85), (0, .50, 1.45), (0, .16, 1.78)], 8)
    n.tube(np.array(P), [.17]*len(P), c, 'glaze', 16)
    n.box((0, .02, .86), (.46, .42, .035), k, 'iron', .015)      # 재물대
    n.box((0, .30, .80), (.10, .16, .06), k, 'iron', .015)
    n.rods([(0, -.04, .36)], [(0, -.04, .82)], .10, '#fff0c0', 'glow', 18, r2=.06)
    n.rods([(0, -.04, .895)], [(0, -.04, .905)], .13, '#d8ecf0', 'glass', 24)
    a, b = np.array((0, -.02, 1.36)), np.array((0, .10, 1.80))
    n.rods([tuple(a)], [tuple(b)], .20, c, 'glaze', 24)
    for q, h in ((-.10, 1.05), (.02, .98), (.12, 1.08)):         # 대물렌즈 셋
        n.rods([(q, -.05, 1.36)], [(q*1.5, -.07, h)], .058, m, 'iron', 16, r2=.036)
        n.rods([(q*1.18, -.057, 1.26)], [(q*1.22, -.058, 1.23)], .062, ('#c8443a', '#3f78a8', '#d8a83c')[int((q+.12)*8)], 'glaze', 16)
    for q in (-1, 1):                                            # 두 눈으로 보는 접안렌즈
        n.rods([(q*.10, .06, 1.78)], [(q*.13, -.34, 2.16)], .075, c, 'glaze', 18)
        n.rods([(q*.13, -.34, 2.16)], [(q*.137, -.44, 2.255)], .092, k, 'glaze', 18)
        for j, (h, r) in enumerate(((.62, .13), (.46, .085))):
            n.rods([(q*.15, .54, h)], [(q*(.26+.05*j), .54, h)], r, k, 'iron', 24)
    put(n.bake(), x, y, z, rz, s)
