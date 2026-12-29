"""models7.py  실제 비율과 재질로 빚은 물건들(일곱째 묶음, 경기 남쪽과 북쪽). models6.py 끝에서 함께 불러온다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, ripe, limb, crown, GRAN
from figures import mul, mixt, char, person
from goods import tame, UPV, TOV
from models2 import G_, shade, lathe_, petals_, lattice_, deck_, XV, LIN, E, K, R, B, S, H, O
from models5 import rocky


def _place(ob, x, y, z, s=1.0, rz=0.0, rx=0.0, ry=0.0):
    from mathutils import Matrix
    ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Scale(s, 4)
    return ob


def grabclaw(x, y, z, s=1.0, h=2.9, seed=3, c='#d8742c'):
    """천장에서 내려온 커다란 집게. 알록달록한 물감 통을 움켜쥐었다."""
    n = Net(seed)
    for q in (-1, 1):
        n.tube(np.array([(q*.22, 0, h+1.6), (q*.22, 0, h+.42)]), .035, '#3a4046', 'iron', 7)
    n.box((0, 0, h+.30), (.42, .30, .16), c, 'glaze', .05)
    n.rods([(0, 0, h-.05)], [(0, 0, h+.16)], .22, '#3a4046', 'iron', 18)
    for i in range(6):
        t = 2*pi*i/6+.3
        d = np.array((math.cos(t), math.sin(t), 0))
        P = [d*.26+(0, 0, h), d*.92+(0, 0, h-.22), d*1.02+(0, 0, h-.85), d*.66+(0, 0, h-1.32), d*.30+(0, 0, h-1.48)]
        Q = np.array(smooth([tuple(p) for p in P], 6))
        n.tube(Q, list(np.interp(LIN(0, 1, len(Q)), LIN(0, 1, 5), [.11, .15, .14, .10, .035])), c if i % 2 else mul(c, .85), 'glaze', 10)
        n.tube(np.array([tuple(d*.20+(0, 0, h+.12)), tuple(d*.78+(0, 0, h-.10))]), .045, '#c8ccd0', 'iron', 8)
        n.ball(tuple(P[1]), .13, '#3a4046', 'iron', 12)
    cols = ('#d85a4a', '#e8b84a', '#4a8fc8', '#5fa86a', '#a86ab8', '#e4e0d4')
    r = n.r
    for i in range(9):
        a, q = 2*pi*i/9, (.0 if i == 0 else .46)
        p = np.array((q*math.cos(a), q*math.sin(a), h-1.0+.10*(i % 3)))
        n.rods([tuple(p-(0, 0, .20))], [tuple(p+(0, 0, .20))], .20, cols[i % 6], 'glaze', 22)
        n.rods([tuple(p+(0, 0, .20))], [tuple(p+(0, 0, .225))], .21, '#c8ccd0', 'iron', 22)
        n.rods([tuple(p+(0, 0, .222))], [tuple(p+(0, 0, .23))], .17, cols[(i+2) % 6], 'glaze', 22)
    _place(n.bake(), x, y, z, s)


def paintsplash(z, pts, seed=3):
    """바닥에 튄 물감. (x, y, 크기, 빛깔)"""
    n = Net(seed)
    r = n.r
    for x, y, s, c in pts:
        A, V = np.meshgrid(LIN(0, 2*pi, 61), LIN(0, 1, 8), indexing='ij')
        f = fuzz(np.cos(A)*2+x*3, np.sin(A)*2+y*3, 1.8, 4, 4)
        q = s*(.62+.75*f*(.4+.6*V))*V
        n.grid(G_(x+q*np.cos(A), y+q*np.sin(A), float(z(x, y))+.05*(1-V**3)+.012), c, 'glaze', flip=False)
        for _ in range(7):
            t, d = r.uniform(0, 2*pi), s*r.uniform(1.05, 1.7)
            n.ball((x+d*math.cos(t), y+d*math.sin(t), float(z(x, y))+.015), (s*.09, s*.09, .025), c, 'glaze', 9)
    n.bake()


def ybridge(x, y, z, arms, s=1.0, h=1.7, c='#a8382c', seed=3):
    """세 갈래로 갈라지는 출렁다리. arms는 갈래 끝 (x, y, z)."""
    n = Net(seed)
    o = np.array((x, y, z+h))
    A = LIN(0, 2*pi, 37)
    n.grid(np.stack([o+np.stack([.52*u*np.cos(A), .52*u*np.sin(A), 0*A], 1) for u in LIN(0, 1, 5)], 1), '#a87c50', 'wood', flip=False)
    n.tube(o+np.stack([.54*np.cos(A), .54*np.sin(A), 0*A], 1), .040, c, 'iron', 8, cap=False)
    for e in arms:
        e = np.array(e, float)
        d = e-o
        L = np.linalg.norm(d[:2])
        t = d[:2]/L
        sd = np.array((-t[1], t[0], 0))
        U = LIN(0, 1, 40)
        P = np.array([o+np.array((*(t*(.45+(L-.45)*u)), d[2]*u-.38*math.sin(pi*u))) for u in U])
        for i in range(39):
            n.box(tuple(P[i]), (.26, L/39*.42, .022), ('#a87c50', '#96703f')[i % 2], 'wood', .006, math.atan2(sd[1], sd[0]))
        for q in (-1, 1):
            B_ = P+sd*.27*q
            T_ = B_+np.array((0, 0, .46))
            n.tube(B_, .026, c, 'iron', 6)
            n.tube(T_, .032, c, 'iron', 7)
            for i in range(0, 40, 3):
                n.rods([tuple(B_[i])], [tuple(T_[i])], .013, c, 'iron', 5)
    for k in range(3):
        a = 2*pi*k/3+.5
        for q in (-1, 1):
            pass
    n.bake()


def sewingmachine(x, y, z, s=1.0, seed=3, c='#23252b'):
    """발로 밟아 돌리는 옛 재봉틀. 꽃무늬 천을 박고 있다."""
    n = Net(seed)
    n.box((0, 0, 1.12), (1.15, .52, .06), '#8a5a36', 'wood', .02)
    for q in (-1, 1):                                            # 무쇠 다리
        X = q*.86
        n.tube(np.array(smooth([(X, -.40, 0), (X, -.10, .45), (X, -.36, 1.06)], 6)), .045, c, 'iron', 8)
        n.tube(np.array(smooth([(X, .40, 0), (X, .10, .45), (X, .36, 1.06)], 6)), .045, c, 'iron', 8)
        n.tube(np.array(smooth([(X, -.30, .82), (X, 0, .66), (X, .30, .82)], 6)), .030, c, 'iron', 7)
    n.box((0, .02, .18), (.42, .26, .035), c, 'iron', .015)
    a = LIN(0, 2*pi, 49)
    n.tube(np.stack([.74+0*a, .02+.34*np.cos(a), .52+.34*np.sin(a)], 1), .032, c, 'iron', 8, cap=False)
    for i in range(6):
        t = pi*i/6
        n.rods([(.74, .02-.34*math.cos(t), .52-.34*math.sin(t))], [(.74, .02+.34*math.cos(t), .52+.34*math.sin(t))], .014, c, 'iron', 5)
    for q in (-.10, .10):
        n.tube(np.array([(.80, .02+q*3.2, .55), (.80, q*.8+.10, 1.58)]), .012, '#7a5638', 'cloth', 5)
    n.box((-.05, .10, 1.23), (.66, .24, .055), c, 'glaze', .02)
    P = smooth([(.42, .10, 1.28), (.44, .10, 1.72), (.20, .10, 1.92), (-.30, .10, 1.92), (-.52, .10, 1.80)], 7)
    n.tube(np.array(P), list(np.interp(LIN(0, 1, len(P)), LIN(0, 1, 5), [.20, .165, .150, .130, .125])), c, 'glaze', 18)
    n.rods([(-.54, .10, 1.86)], [(-.54, .10, 1.42)], .075, c, 'glaze', 14)
    n.rods([(-.54, .10, 1.42)], [(-.54, .10, 1.28)], .018, '#d0d4d8', 'iron', 7)
    n.rods([(.60, .10, 1.62)], [(.68, .10, 1.62)], .22, '#c8a03c', 'gold', 24)
    for i in range(7):                                           # 금박 무늬
        n.ball((-.24+.10*i, -.045, 1.95+.018*(i % 2)), (.035, .012, .024), '#d8b45a', 'gold', 8)
    n.rods([(.10, .10, 2.06)], [(.10, .10, 2.26)], .055, '#c23a48', 'cloth', 12)
    U, V = np.meshgrid(LIN(0, 1, 40), LIN(-1, 1, 24), indexing='ij')      # 천
    Y = .30-1.25*U
    Z = np.where(Y > -.50, 1.295, 1.295-1.9*np.maximum(-.50-Y, 0)**1.1)+.02*np.sin(V*7+U*6)
    f = (np.hypot(((U*7) % 1)-.5, ((V*3.4+np.floor(U*7)*.5) % 1)-.5) < .26)
    g = (np.hypot(((U*7) % 1)-.5, ((V*3.4+np.floor(U*7)*.5) % 1)-.5) < .10)
    n.grid(G_(-.54+.34*V, np.maximum(Y, -.62-.10*U), Z), np.where(g[..., None], lin('#e8c04a'), np.where(f[..., None], lin('#d8687a'), lin('#e4dcc8'))), 'cloth', flip=True)
    _place(n.bake(), x, y, z, s)


def fountainpen(a, b, r=.16, c='#26343f', seed=3):
    """비스듬히 선 커다란 만년필."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b-a)
    d = (b-a)/L
    n = Net(seed)
    e = nrm(np.cross(d, (0, 0, 1.)))
    f = np.cross(e, d)
    U, V = np.meshgrid(LIN(0, 1, 16), LIN(-1, 1, 11), indexing='ij')      # 금촉
    w = r*.86*U**.75
    G = a+(d*(U[..., None]*r*3.0))+e*(V*w)[..., None]+f*((1-V*V)*w*.55)[..., None]
    n.grid(G, np.where(((np.abs(V) < .05) & (U < .62))[..., None], lin('#3a2c1a'), lin('#d8ac48')), 'gold', flip=False)
    n.grid(G-f*.01, '#a8843a', 'gold', flip=True)
    P = [a+d*r*q for q in (2.7, 3.4, 5.0)]
    n.tube(np.array(P), [r*.62, r*.82, r*.95], '#1f2429', 'glaze', 20)
    n.rods([tuple(a+d*r*5.0)], [tuple(a+d*r*5.35)], r*1.04, '#d8ac48', 'gold', 22)
    n.tube(np.array([a+d*r*5.3, a+d*L*.6, b-d*r*.6, b]), [r*.98, r*1.06, r*.92, r*.55], c, 'glaze', 22)
    n.rods([tuple(b-d*r*.75)], [tuple(b-d*r*.55)], r*.95, '#d8ac48', 'gold', 22)
    n.bake()


def hammock(x, y, z, w=1.7, h=1.35, c='#c8643a', c2='#ecdfc0', seed=3, s=1.0):
    """두 나무 사이에 건 그물 침대."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(-1, 1, 60), LIN(-1, 1, 20), indexing='ij')
    k = (1-U**2)**.5
    G = G_(w*.78*U, V*.44*k, h-.72*(1-U*U)+.22*np.abs(V)**2*k)
    t = np.where((np.floor((V+1)*4) % 2 > 0)[..., None], lin(c), lin(c2))
    n.grid(G, t, 'cloth', flip=False)
    n.grid(G-np.array((0, 0, .02)), t*.8, 'cloth', flip=True)
    for q in (-1, 1):
        for v in LIN(-.9, .9, 7):
            n.tube(np.array([(q*w*.70, v*.44*.45, h-.72*(1-.9**2)+.05), (q*w, 0, h+.10)]), .012, '#c8b080', 'cloth', 4)
    _place(n.bake(), x, y, z, s)


def treehouse(x, y, z, s=1.0, seed=4):
    """굵은 나무 위에 지은 오두막. 사다리와 미끄럼틀, 그네가 달렸다."""
    n = Net(seed)
    r = n.r
    P = smooth([(0, .1, 0), (.06, .1, .7), (-.04, .12, 1.4), (.02, .15, 2.2)], 7)
    n.tube(np.array(P), list(np.interp(LIN(0, 1, len(P)), LIN(0, 1, 4), [.55, .42, .38, .34])), '#7a5638', 'wood', 18, bark=.16)
    for a, b, c_ in ((-1.0, -.4, 1.9), (1.0, -.4, 1.9), (-1.0, .9, 1.9), (1.0, .9, 1.9)):
        n.tube(np.array(smooth([(0, .1, 1.05), (a*.6, b*.6, 1.45), (a, b, c_)], 5)), .085, '#7a5638', 'wood', 9, bark=.12)
    for i in range(15):
        n.box((-1.35+.193*i, .25, 1.96), (.088, .98, .035), shade('#a87c50', np.float32(r.uniform(.8, 1.15))), 'wood', .01)
    for q in (-1, 1):
        for b in LIN(-.70, 1.20, 7):
            n.rods([(q*1.36, b, 1.98)], [(q*1.36, b, 2.42)], .026, '#8a6240', 'wood', 6)
        n.rods([(q*1.36, -.70, 2.42)], [(q*1.36, 1.20, 2.42)], .032, '#8a6240', 'wood', 7)
    n.box((.10, .55, 2.48), (.85, .55, .52), '#b89062', 'wood', .02)
    for i in range(9):
        n.box((-.70+.20*i, -.005, 2.48), (.012, .01, .50), '#7a5638', 'wood', .003)
    n.box((-.25, -.02, 2.36), (.20, .03, .38), '#6a4a30', 'wood', .012)
    n.box((.52, -.02, 2.56), (.19, .03, .17), '#f4d890', 'glow', .01)
    n.box((.52, -.05, 2.56), (.015, .03, .18), '#ece6d8', 'wood', .003)
    n.box((.52, -.05, 2.56), (.20, .03, .015), '#ece6d8', 'wood', .003)
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(0, 1, 14), LIN(-1, 1, 20), indexing='ij')
        G = G_(.10+q*(1.12*U), .55+V*.78, 3.62-.68*U+.0*V)
        n.grid(G, shade('#8a3a2c', .72+.4*((np.floor(U*7)+np.floor((V+1)*8)) % 2)*.6+.25*fuzz(U*7, V*9, 1.3, 3, 3)), 'wood', flip=q > 0)
        n.grid(G-np.array((0, 0, .04)), '#5a2a20', 'wood', flip=q < 0)
    n.box((.10, .0, 3.12), (.42, .03, .22), '#b89062', 'wood', .01)
    for q in (-.17, .17):                                        # 사다리
        n.tube(np.array([(-1.15+q, -1.45, 0), (-1.05+q, -.72, 1.98)]), .035, '#8a6240', 'wood', 7)
    for i in range(7):
        u = (i+.6)/7
        n.rods([(-1.15+.10*u-.17, -1.45+.73*u, 1.98*u)], [(-1.15+.10*u+.17, -1.45+.73*u, 1.98*u)], .024, '#a87c50', 'wood', 6)
    U, V = np.meshgrid(LIN(0, 1, 34), LIN(-1, 1, 11), indexing='ij')      # 미끄럼틀
    X, Y, Z = .85+1.15*U**1.0, -.68-1.35*U, 1.98*(1-U)**1.15+.10+.06*np.cos(U*pi)
    G = G_(X+V*.18, Y+V*.10, Z+.13*np.abs(V)**3)
    n.grid(G, '#d85a4a', 'glaze', flip=True)
    n.grid(G-np.array((0, 0, .025)), '#a8403a', 'glaze', flip=False)
    C_ = [(math.cos(t)*1.35, .55+.75*math.sin(t), 3.75+.25*math.cos(t*2+1)) for t in LIN(0, 2*pi, 8)[:-1]]+[(0, .7, 4.35), (.6, .9, 4.2), (-.6, .9, 4.2)]
    n.tube(np.array(smooth([(0, .15, 2.2), (-.1, .9, 3.0), (0, .9, 3.9)], 5)), .20, '#7a5638', 'wood', 12, bark=.14)
    crown(n, [(a, b+.35, c_, .72, .60, .52) for a, b, c_ in C_], ('#5f8a3e', '#6f9a48', '#4f7a34', '#7fa84a'), .070, 150, seed, .8)
    _place(n.bake(), x, y, z, s)


def ropenet(P, nx=12, ny=9, c='#c8b080', r=.020, seed=3, rim='#a8382c'):
    """밧줄 그물. P는 네 귀 (왼아래, 오른아래, 오른위, 왼위)."""
    n = Net(seed)
    P = [np.array(p, float) for p in P]
    f = lambda u, v: (P[0]*(1-u)+P[1]*u)*(1-v)+(P[3]*(1-u)+P[2]*u)*v
    for i in range(nx+1):
        n.tube(np.array([f(i/nx, v)+np.array((0, .10*math.sin(pi*v), 0)) for v in LIN(0, 1, 15)]), r, c, 'cloth', 6)
    for j in range(ny+1):
        n.tube(np.array([f(u, j/ny)+np.array((0, .10*math.sin(pi*j/ny), 0)) for u in LIN(0, 1, 19)]), r, c, 'cloth', 6)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        n.tube(np.array([P[a], P[b]]), r*2.2, rim, 'cloth', 8)
    n.bake()


def mugunghwa(x, y, z, s=1.0, c='#d8a4bc', stem=1.1, seed=4, turn=0.0, up=.85):
    """커다란 무궁화 한 송이. 붉은 속에서 노란 꽃술이 길게 나온다."""
    n = Net(seed)
    o = np.array((0, 0, stem))
    d = nrm(np.array((math.sin(turn)*.6, -1.0, up)))
    e1 = nrm(np.cross(d, (0, 0, 1.)))
    e2 = np.cross(e1, d)
    for i in range(5):
        t = 2*pi*i/5+.3
        a = e1*math.cos(t)+e2*math.sin(t)
        b = np.cross(d, a)
        U, V = np.meshgrid(LIN(0, 1, 26), LIN(-1, 1, 25), indexing='ij')
        w = .52*np.sin(np.clip(U*.92+.06, 0, 1)*pi)**.62*(U > 0)
        L = 1.22*U*(1-.08*V*V)
        h = .30*U**.8-.34*U**3+.045*np.sin(V*7+i)*U**2+.05*V
        G = o+a*L[..., None]+b*(V*w)[..., None]+d*h[..., None]
        k = np.clip(1.35-U/.40+.10*np.cos(V*18), 0, 1)
        f = .86+.18*np.abs(np.sin(V*15))**.5*U
        n.grid(G, np.clip(lin('#a81f3a')*k[..., None]+lin(c)*(1-k)[..., None]*f[..., None], 0, 1), 'cloth', flip=False)
        n.grid(G-d*.015, np.clip(lin(mul(c, .85))*f[..., None], 0, 1), 'cloth', flip=True)
    Q = np.array([o+d*.06, o+d*.45+e2*.03, o+d*.92+e2*.10])
    n.tube(np.array(smooth([tuple(q) for q in Q], 6)), .050, '#ecdca0', 'cloth', 9)
    r = n.r
    for i in range(110):
        u, t = r.uniform(.25, 1.0), r.uniform(0, 2*pi)
        p = o+d*(.92*u)+e2*.10*u*u+(e1*math.cos(t)+e2*math.sin(t))*.10
        n.ball(tuple(p), .030, ('#e8c04a', '#f0d478')[i % 2], 'cloth', 6)
    n.tube(np.array(smooth([(0, .12, 0), (.03, .10, stem*.5), tuple(o-d*.05)], 6)), .055, '#5f8a42', 'leaf', 9)
    for i in range(7):
        t = r.uniform(0, 2*pi)
        h = stem*r.uniform(.15, .85)
        U, V = np.meshgrid(LIN(0, 1, 13), LIN(-1, 1, 9), indexing='ij')
        w = .22*np.sin(U*pi)**.7*(1+.12*np.sin(U*22))
        a = np.array((math.cos(t), math.sin(t), .35))
        b = np.array((-math.sin(t), math.cos(t), 0))
        G = np.array((0, .1, h))+a*(U*.75)[..., None]+b*(V*w)[..., None]+np.array((0, 0, 1.))*(-.25*U**2)[..., None]
        n.grid(G, shade('#5f8a3e', .80+.3*(np.abs(V) < .10)), 'leaf', flip=False)
        n.grid(G-np.array((0, 0, .008)), '#4f7a34', 'leaf', flip=True)
    _place(n.bake(), x, y, z, s)


def llama(x, y, z, s=1.0, rz=0.0, c='#e4d8c0'):
    """목이 길고 털이 복슬복슬한 라마. 알록달록한 담요를 덮었다."""
    from fauna import finish, bend, squash
    k = 'fur'
    L = [(bend([(-.46, 0, .98), (0, 0, 1.0), (.46, 0, .95)], [.30, .34, .29], 7), c, .05, k), (bend([(-.52, 0, 1.08), (-.72, 0, 1.45), (-.76, 0, 1.92)], [.23, .165, .135], 7), c, .05, k),
         (E((-.80, -.03, 2.06), (.17, .145, .155)), c, .04, k), (bend([(-.86, -.05, 2.05), (-1.10, -.08, 2.00)], [.095, .070], 4), mul(c, 1.03), .03, k), (E((-1.15, -.09, 2.01), (.045, .055, .040)), '#4a3a30', .012, 'skin'),
         (E((.72, 0, 1.08), (.13, .11, .16)), c, .05, k), (E((-.78, 0, 2.21), (.13, .13, .09)), mul(c, .9), .04, k)]
    for q in (-1, 1):
        L += [(bend([(-.78+.0, q*.10, 2.16), (-.74, q*.13, 2.34), (-.80, q*.10, 2.46)], [.045, .040, .012], 5), c, .012, k)]
        for u in (-.40, .42):
            L += [(bend([(u, q*.17, .82), (u-.02, q*.18, .46), (u, q*.18, .10)], [.135, .085, .060], 6), c, .03, k), (E((u-.03, q*.18, .05), (.080, .065, .050)), '#4a3a30', .01, 'skin')]
    D_ = [(E((-.90, q*.125-.03, 2.11), (.028, .022, .032)), '#1a1412', .003, 'bead') for q in (-1, 1)]
    finish(L, D_, x, y, z, s, rz)
    n = Net(4)                                                   # 담요와 방울
    U, V = np.meshgrid(LIN(-1, 1, 30), LIN(-1, 1, 40), indexing='ij')
    a = V*1.75
    G = G_(.02+.34*U, .375*np.sin(a), 1.0+.40*np.cos(a))
    cols = [lin(q) for q in ('#b8382c', '#d8a83c', '#3f7f88', '#e4dcc8', '#7a3a6a')]
    i = np.floor((U+1)*5).astype(int) % 5
    t = np.stack([np.take(np.array(cols), i, 0)[..., j] for j in range(3)], -1)
    z_ = (np.abs(((V*9+np.abs(((U*5) % 1)-.5)*2) % 1)-.5) < .16)
    n.grid(G, np.where(z_[..., None], lin('#f0e8d4'), t), 'cloth', flip=False)
    for q in (-1, 1):
        for j in range(8):
            p = (-.30+.086*j, q*.372, 1.0+.40*math.cos(1.75))
            n.tube(np.array([p, (p[0], p[1]+q*.01, p[2]-.10)]), [.020, .026], ('#b8382c', '#d8a83c', '#3f7f88')[j % 3], 'cloth', 5)
    for j in range(9):
        t = -1.2+.3*j
        n.ball((-.70-.02*math.cos(t), .19*math.sin(t), 1.40-.12*math.cos(t)), .042, ('#b8382c', '#d8a83c', '#3f7f88')[j % 3], 'cloth', 8)
    _place(n.bake(), x, y, z, s, rz)


def painttubes(x, y, z, s=1.0, seed=4):
    """길게 누운 커다란 물감 튜브 셋. 물감이 길처럼 흘러나온다."""
    n = Net(seed)
    for i, (c, a, ox, oy) in enumerate((('#c8443a', .28, -1.35, .30), ('#e0b03c', 0, 0, .62), ('#3f78a8', -.28, 1.35, .30))):
        d, e = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        o = np.array((ox, oy, .40))
        V, U = np.meshgrid(LIN(0, 1, 26), LIN(0, 2*pi, 41), indexing='ij')      # 몸: 뒤는 납작하게 접힘
        w = .46+.16*(1-V)**2
        h = .44*np.clip(V*1.5, .05, 1)**.8
        f = .03*np.sin(V*22+U*2)*(1-V)
        G = o+d*(1.7*(V-.5))[..., None]+e*((w+f)*np.cos(U))[..., None]+np.array((0, 0, 1.))*((h+f)*np.sin(U)-.0)[..., None]
        band = (V > .30) & (V < .78)
        n.grid(G, np.where(band[..., None], lin(c), lin('#dcdad2')), 'glaze', flip=False)
        q = o+d*.85
        n.tube(np.array([q, q+d*.16, q+d*.17, q+d*.40]), [.42, .20, .15, .15], '#dcdad2', 'iron', 26)
        n.tube(np.array(smooth([tuple(q+d*.38), tuple(q+d*.72+(0, 0, -.12)), tuple(q+d*1.10+e*.12*(-1)**i+(0, 0, -.28)), tuple(q+d*1.65-e*.10*(-1)**i+(0, 0, -.30)), tuple(q+d*2.05+e*.18*(-1)**i+(0, 0, -.31))], 7)), list(np.interp(LIN(0, 1, len(smooth([(0, 0, 0)]*5, 7))), LIN(0, 1, 5), [.13, .17, .20, .19, .05])), c, 'glaze', 16)
        n.box(tuple(o-d*.86), (.62, .05, .07), '#c4c2ba', 'iron', .015, math.atan2(e[1], e[0]))
        n.ball(tuple(o+d*.10+(0, 0, .43)), (.20, .20, .02), '#ece8dc', 'glaze', 18)
    _place(n.bake(), x, y, z, s)


def dropglass(x, y, z, s=1.0, seed=3):
    """물방울을 엎어 놓은 듯한 유리 온실. 안에 열대 나무가 보인다."""
    from scenery import palm
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 73), LIN(0, 1, 30), indexing='ij')
    P = np.array([(1.55, 0), (1.72, .38), (1.66, .90), (1.35, 1.48), (.82, 2.05), (.36, 2.55), (.10, 2.98), (0, 3.10)])
    t = LIN(0, 1, 8)
    q, h = np.interp(V, t, P[:, 0]), np.interp(V, t, P[:, 1])
    G = G_(q*np.cos(A), q*np.sin(A), h)
    for i in range(0, 73, 4):
        n.tube(G[i], .026, '#e8e4da', 'iron', 6, cap=False)
    for k in range(0, 30, 4):
        n.tube(G[:, k], .020, '#e8e4da', 'iron', 5, cap=False)
    for i in range(18):                                          # 군데군데 유리
        for k in range(7):
            if (i*5+k*3) % 7 < 3 or math.sin(2*pi*(i+.5)/18) > .1:
                a = slice(i*4, i*4+5)
                b = slice(k*4, k*4+5)
                n.grid(G[a, b]*np.array((.995, .995, 1)), shade('#a4cad0', .9+.12*np.ones(G[a, b].shape[:2])), 'glass', flip=False)
    n.ball((0, 0, 3.12), .09, '#e8e4da', 'iron', 10)
    n.tube(G[:, 0], .075, '#c4bcac', 'stone', 8, cap=False)
    r = n.r
    for i in range(38):
        a, u = r.uniform(0, 2*pi), r.uniform(.2, 1.3)
        n.ball((u*math.cos(a), u*math.sin(a), .16+.2*r.random()), (r.uniform(.14, .28), r.uniform(.12, .22), r.uniform(.12, .26)), ('#4f7a34', '#5f8a3e', '#7fa84a', '#d8788a')[i % 4], 'leaf', 9)
    n.box((0, -1.68, .42), (.34, .10, .42), '#6f95a4', 'glass', .012)
    n.box((0, -1.72, .88), (.46, .22, .04), '#e8e4da', 'plaster', .012)
    _place(n.bake(), x, y, z, s)
    palm(x-.35*s, y-.1*s, z+.05, 1.75*s, 4)
    palm(x+.50*s, y+.2*s, z+.05, 1.45*s, 6)


def bigcarrot(x, y, z, s=1.0, seed=3, tilt_=.35):
    """흙에서 갓 뽑은 커다란 당근."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 61), LIN(0, 1, 60), indexing='ij')
    q = (.05+.55*V**.62)*(1-.35*np.clip((V-.92)/.08, 0, 1))
    f = fuzz(A*2, V*9, 1.5, 4, 5)
    r_ = 1+.05*(f-.5)-.035*(np.abs(((V*17+.4*np.sin(A*2)) % 1)-.5) > .44)
    n.grid(G_(q*r_*np.cos(A), q*r_*np.sin(A), 2.35*V), shade('#d8702c', .68+.55*f-.18*(np.abs(((V*17+.4*np.sin(A*2)) % 1)-.5) > .44)), 'skin', flip=False)
    n.grid(np.stack([np.stack([.39*u*np.cos(A[:, 0]), .39*u*np.sin(A[:, 0]), 0*A[:, 0]+2.36-.05*u], 1) for u in LIN(0, 1, 5)], 1), '#9a6a34', 'skin', flip=False)
    r = n.r
    for i in range(30):
        t = r.uniform(0, 2*pi)
        L = r.uniform(.8, 1.35)
        k = r.uniform(.15, .55)
        P = smooth([(.10*math.cos(t), .10*math.sin(t), 2.30), (k*.6*math.cos(t), k*.6*math.sin(t), 2.30+L*.6), (k*1.5*math.cos(t), k*1.5*math.sin(t), 2.30+L)], 6)
        n.tube(np.array(P), list(LIN(.034, .012, len(P))), '#7fa84a', 'leaf', 6)
        Q = np.array(P)[5:]
        for p in Q:
            m = 9
            o = nrm(r.normal(size=(m, 3))*np.array((1, 1, .5)))
            n.leaves(np.repeat(p[None], m, 0)+o*.05, o, .13, ('#5f9a3e', '#6fa848', '#4f8a34')[i % 3], 'leaf')
    for i in range(16):                                          # 잔뿌리
        t, v = r.uniform(0, 2*pi), r.uniform(.05, .7)
        w = .05+.55*v**.62
        p = np.array((w*math.cos(t), w*math.sin(t), 2.35*v))
        n.tube(np.array([p, p+np.array((math.cos(t)*.14, math.sin(t)*.14, -.05))]), [.010, .003], '#c8804a', 'skin', 4)
    _place(n.bake(), x, y, z, s, 0, -tilt_, .20)


def fishnet(x, y, z, s=1.0, seed=4, w=1.5, d=1.0, catch=True):
    """바닥에 펼친 그물. 속에 물고기와 꽃게가 펄떡인다."""
    from fauna import fish, crab
    n = Net(seed)
    f = lambda a, b: .06+.34*np.exp(-(a/.8)**2-(b/.55)**2)+.05*np.sin(a*5+b*3)
    for i in range(23):
        a = -w+2*w*i/22
        n.tube(np.array([(a+.12*math.sin(b*4+i), b, f(a, b)) for b in LIN(-d*math.sqrt(max(0, 1-(a/w)**2)), d*math.sqrt(max(0, 1-(a/w)**2)), 17)]), .011, '#5f8a8a', 'cloth', 4)
    for i in range(17):
        b = -d+2*d*i/16
        n.tube(np.array([(a, b+.12*math.sin(a*4+i), f(a, b)) for a in LIN(-w*math.sqrt(max(0, 1-(b/d)**2)), w*math.sqrt(max(0, 1-(b/d)**2)), 23)]), .011, '#5f8a8a', 'cloth', 4)
    for i in range(22):
        t = 2*pi*i/22
        n.ball((w*math.cos(t), d*math.sin(t), .08), (.085, .085, .075), ('#c8643a', '#e8dcc0')[i % 2], 'glaze', 9)
    _place(n.bake(), x, y, z, s)
    if catch:
        fish(x-.45*s, y+.05*s, z+.30*s, .55*s, .3, '#5f7f94')
        fish(x+.30*s, y+.22*s, z+.34*s, .50*s, -.5, '#8a8f94')
        crab(x+.25*s, y-.30*s, z+.26*s, .55*s, .2)


def giantchair(x, y, z, s=1.0, c='#a87848', seed=3):
    """어른보다 몇 배 큰 나무 의자. 사다리로 올라간다."""
    n = Net(seed)
    for a in (-1, 1):
        n.box((a*.80, -.72, .85), (.095, .095, .85), c, 'wood', .02)
        n.box((a*.80, .72, 1.70), (.095, .095, 1.70), c, 'wood', .02)
        n.box((a*.80, 0, .75), (.05, .66, .06), mul(c, .85), 'wood', .012)
        n.box((a*.80, 0, 1.22), (.05, .66, .06), mul(c, .85), 'wood', .012)
    n.box((0, -.72, .75), (.72, .05, .06), mul(c, .85), 'wood', .012)
    for i in range(6):
        n.box((0, -.68+.272*i, 1.76), (.95, .125, .055), shade(c, np.float32(n.r.uniform(.88, 1.15))), 'wood', .015)
    for h, k in ((3.22, .15), (2.76, .11), (2.36, .11)):
        n.box((0, .72, h), (.74, .055, k), mul(c, 1.05), 'wood', .018)
    _place(n.bake(), x, y, z, s)
    return z+1.82*s


def chimneytower(x, y, z, s=1.0, h=4.9, seed=3, bands=('#d8d2c4', '#5f8fa8')):
    """높은 굴뚝 허리에 둥근 전망대를 단 탑."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 61), LIN(0, 1, 90), indexing='ij')
    q = .56-.20*V
    k = np.floor(V*9).astype(int)
    c = np.where((k % 2 == 0)[..., None], lin(bands[0]), lin(bands[1]))*(.90+.18*fuzz(A*2, V*14, 1.4, 3, 3))[..., None]
    n.grid(G_(q*np.cos(A), q*np.sin(A), h*V), np.clip(c, 0, 1), 'plaster', flip=False)
    n.rods([(0, 0, h-.02)], [(0, 0, h)], .30, '#3a3632', 'stone', 24)
    H_ = h*.66
    lathe_(n, [(.42, H_-.42), (1.02, H_-.10), (1.08, H_), (1.06, H_+.06)], '#d8d2c4', 'plaster', seg=54, k=18)
    lathe_(n, [(1.04, H_+.06), (1.10, H_+.34), (1.04, H_+.60)], '#5f8494', 'glass', seg=54, k=12)
    for i in range(20):
        t = 2*pi*i/20
        n.tube(np.array([(1.05*math.cos(t), 1.05*math.sin(t), H_+.05), (1.115*math.cos(t), 1.115*math.sin(t), H_+.34), (1.05*math.cos(t), 1.05*math.sin(t), H_+.61)]), .020, '#ece8de', 'iron', 5)
    lathe_(n, [(1.08, H_+.60), (1.12, H_+.66), (.70, H_+.80), (.44, H_+.86)], '#d8d2c4', 'plaster', seg=54, k=14)
    n.box((0, -.78, .35), (.52, .42, .35), '#c8b8a0', 'plaster', .03)
    n.box((0, -1.21, .30), (.20, .02, .28), '#5f8494', 'glass', .008)
    _place(n.bake(), x, y, z, s)


def hugegear(x, y, z, r=1.0, m=14, c='#8a9094', kind='iron', rz=0.0, t=.16, seed=3, hub='#c8743c'):
    """이가 뚜렷한 커다란 톱니바퀴. 세워 둔다."""
    n = Net(seed)
    A = LIN(0, 2*pi, m*12+1)
    u = (A*m/(2*pi)) % 1
    q = np.where((u > .22) & (u < .62), 1.0, .84)
    q = (np.roll(q, 1)+q*2+np.roll(q, -1))/4
    O_ = np.stack([r*q*np.cos(A), 0*A, r*q*np.sin(A)], 1)
    I_ = np.stack([r*.56*np.cos(A), 0*A, r*.56*np.sin(A)], 1)
    for s_, fl in ((-1, True), (1, False)):
        n.grid(np.stack([I_+np.array((0, s_*t, 0)), (I_+O_)/2+np.array((0, s_*t, 0)), O_+np.array((0, s_*t, 0))], 1), shade(c, .9+.15*np.ones((len(A), 3))), kind, flip=not fl)
    n.grid(np.stack([O_+np.array((0, -t, 0)), O_+np.array((0, t, 0))], 1), mul(c, .85), kind, flip=True)
    n.grid(np.stack([I_+np.array((0, -t, 0)), I_+np.array((0, t, 0))], 1), mul(c, .7), kind, flip=False)
    for i in range(5):
        a = 2*pi*i/5+.3
        n.tube(np.array([(r*.16*math.cos(a), 0, r*.16*math.sin(a)), (r*.60*math.cos(a), 0, r*.60*math.sin(a))]), r*.085, c, kind, 10)
    n.rods([(0, -t*1.35, 0)], [(0, t*1.35, 0)], r*.23, hub, 'glaze', 28)
    n.rods([(0, -t*1.6, 0)], [(0, t*1.6, 0)], r*.10, '#3a4046', 'iron', 18)
    for i in range(6):
        a = 2*pi*i/6
        n.ball((r*.165*math.cos(a), -t*1.36, r*.165*math.sin(a)), r*.030, '#3a4046', 'iron', 7)
    _place(n.bake(), x, y, z+r, 1.0, rz)


def bigflower(x, y, z, s=1.0, c='#d8687a', mid='#e8c04a', m=8, stem=2.2, seed=3, tip=None, up=.7, turn=0.0, notch=True):
    """꽃잎 끝이 톱니 같은 커다란 코스모스."""
    n = Net(seed)
    o = np.array((0, 0, stem))
    d = nrm(np.array((math.sin(turn), -1.0, up)))
    e1 = nrm(np.cross(d, (0, 0, 1.)))
    e2 = np.cross(e1, d)
    for i in range(m):
        t = 2*pi*i/m
        a = e1*math.cos(t)+e2*math.sin(t)
        b = np.cross(d, a)
        U, V = np.meshgrid(LIN(0, 1, 20), LIN(-1, 1, 21), indexing='ij')
        L = .92*U*(1-(.10*np.abs(np.sin(V*pi*1.5))*(U > .85) if notch else .15*V*V))
        w = .300*np.sin(np.clip(U*.80+.05, 0, 1)*pi*.62)**.8*(8/m)**.8
        G = o+a*(.12+L)[..., None]+b*(V*w)[..., None]+d*(.10*np.sin(U*pi)-.04*np.cos(V*9)*U)[..., None]
        f = .80+.24*np.abs(np.sin(V*9))
        k = lin(c)*f[..., None]
        if tip:
            q = np.clip((U-.45)*2, 0, 1)[..., None]
            k = k*(1-q)+lin(tip)*f[..., None]*q
        n.grid(G, np.clip(k, 0, 1), 'cloth', flip=False)
        n.grid(G-d*.012, mul(c, .8), 'cloth', flip=True)
    r = n.r
    for i in range(90):
        t = i*2.39996
        q = .17*math.sqrt(i/90)
        n.ball(tuple(o+d*(.10+.03*(1-i/90))+(e1*math.cos(t)+e2*math.sin(t))*q), .024, (mid, mul(mid, .75))[i % 2], 'cloth', 6)
    n.tube(np.array(smooth([(0, .15, 0), (.05, .10, stem*.5), tuple(o)], 7)), .035, '#5f8a42', 'leaf', 8)
    for i in range(20):
        h = stem*r.uniform(.1, .85)
        t = r.uniform(0, 2*pi)
        p = np.array((.03, .12, h))
        v = np.array((math.cos(t), math.sin(t), .5))
        n.tube(np.array([p, p+v*.30, p+v*.55-np.array((0, 0, .1))]), [.014, .010, .003], '#6f9a48', 'leaf', 4)
    _place(n.bake(), x, y, z, s)


def moonrabbitpad(x, y, z, r=.9, c='#5f8f3e', seed=3):
    """가장자리가 선 둥근 연잎."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(0, 2*pi, 73), LIN(0, 1, 18), indexing='ij')
    h = .05+.10*V**3*np.sin(U*5)*.4+.05*V
    f = fuzz(V*3*np.cos(U)+x, V*3*np.sin(U)+y, 1.4, 4, 5)
    n.grid(np.stack([x+r*V*np.cos(U), y+r*V*np.sin(U)*.9, z+h], -1), np.clip(lin(c)*(.74+.4*f-.16*(np.abs(((U*9/pi) % 1)-.5) > .44))[..., None], 0, 1), 'leaf', flip=False)
    n.bake()


def mounted(x, y, z, s, rz, rider, c='#6a4a34', bow=True, run=True, saddle='#a8382c'):
    """말을 달리며 활을 쏘는 장수."""
    from fauna import pony
    pony(x, y, z, s, rz, c, '#2a201c', rider=dict(rider, hands=((-.92, -.16, 1.30), (.30, -.40, 1.24))), run=run, saddle=saddle)
    if bow:
        n = Net(4)
        k = 1.0
        o = np.array((-.72, -.34, 1.98))
        P = smooth([tuple(o+(.10, 0, .78)), tuple(o+(-.10, 0, .46)), tuple(o+(-.16, 0, 0)), tuple(o+(-.10, 0, -.46)), tuple(o+(.10, 0, -.78))], 7)
        n.tube(np.array(P), .034, '#6a4a30', 'wood', 7)
        n.tube(np.array([o+(.10, 0, .78), o+(.62, .02, 0), o+(.10, 0, -.78)]), .008, '#e4dcc8', 'cloth', 4)
        n.rods([tuple(o+(.60, .02, 0))], [tuple(o+(-.62, -.02, .02))], .013, '#d8c090', 'wood', 5)
        n.tube(np.array([o+(-.60, -.02, .02), o+(-.78, -.02, .02)]), [.032, .003], '#8a9094', 'iron', 6)
        _place(n.bake(), x, y, z, s, rz)


# ------------------------------------------------------------------ 씨름꾼, 큰 바위 부부, 소금 미는 사람, 춤추는 사람
def wrestlers(x, y, z, s=1.0, rz=0.0, seed=3):
    """허리샅바를 맞잡고 힘을 겨루는 씨름꾼. 한 사람이 번쩍 들린다."""
    from models import pose
    from place import wrap

    def f():
        pose(lambda: char(0, 0, 0, 1.75, .55, '#e4b894', 'bun', hands=((.30, -.52, 1.02), (.62, -.40, .92)), pants='#ece6d8', trad=False, belt='#a8382c', beard='#3a2c24'), -.55, 0, 0, 0, .30, 0)
        pose(lambda: char(0, 0, 0, 1.75, -.55, '#d8a884', 'bun', hands=((-.62, -.40, .92), (-.30, -.52, 1.02)), pants='#ece6d8', trad=False, belt='#34507a'), .62, .02, .30, 0, -.42, 0)
        n = Net(seed)
        r = n.r
        for i in range(60):                                      # 튀는 모래
            t, q = r.uniform(0, 2*pi), r.uniform(.5, 1.5)
            n.ball((q*math.cos(t), .7*q*math.sin(t)-.1, .05+.30*r.random()**2), .035*r.uniform(.6, 1.4), '#d8c090', 'soil', 6)
        n.bake()
    wrap(f, x, y, z, rz, s)


def rockpair(x, y, z, s=1.0, seed=5, c='#a08a74'):
    """바다를 보고 나란히 선 할아버지 바위와 할머니 바위."""
    n = Net(seed)
    rocky(n, c, [(-.75, 0, -.2), (-.80, 0, .9), (-.70, 0, 2.0), (-.78, 0, 2.9), (-.76, 0, 3.5)], [.70, .60, .55, .42, .03], 0, seed, .85, '#7f9a54', .30, 4)
    rocky(n, mul(c, 1.06), [(-.72, -.10, 2.45), (-.72, -.42, 2.38), (-.72, -.58, 2.25)], [.30, .20, .09], 1, seed+1, .9, None, .2, 3)
    rocky(n, mul(c, .94), [(.70, 0, -.2), (.72, 0, .6), (.66, 0, 1.4), (.72, 0, 2.1), (.70, .05, 2.55)], [.62, .60, .56, .44, .03], 2, seed+2, .88, '#7f9a54', .30, 4)
    rocky(n, mul(c, .92), [(.70, .12, 2.25), (.72, .34, 2.42), (.72, .40, 2.62)], [.26, .22, .10], 3, seed+3, .9, None, .2, 3)
    r = n.r
    for i in range(26):
        t = r.uniform(0, 2*pi)
        n.ball((1.55*math.cos(t), .85*math.sin(t), .02), (r.uniform(.14, .32), r.uniform(.12, .24), r.uniform(.08, .2)), mul(c, float(r.uniform(.75, 1.1))), 'stone', 9)
    _place(n.bake(), x, y, z, s)


def ballerina(x, y, z, s=1.0, rz=0.0, c='#ecdde4', lean=.0, seed=3):
    """한 발끝으로 서서 팔을 올린 무용수."""
    from models import pose
    n = Net(seed)
    U, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 12), indexing='ij')
    for k in range(3):
        q = .17+(.44-.05*k)*V
        n.grid(G_(q*np.cos(U), q*np.sin(U)*.9, .96-.03*k-.26*V**1.6+.035*np.sin(U*14+k)*V), shade(c, .88+.16*(.5+.5*np.sin(U*14+k))), 'cloth', flip=False)
        n.grid(G_(q*np.cos(U), q*np.sin(U)*.9, .95-.03*k-.26*V**1.6+.035*np.sin(U*14+k)*V), mul(c, .86), 'cloth', flip=True)
    _place(n.bake(), x, y, z, s, rz)
    char(x, y, z, s, rz, c, 'jjok', hands=((-.34, -.16, 1.98), (.34, -.16, 1.98)), pants=c, trad=False, hair='#3a2620', lash=True)


def soymilkpot(x, y, z, s=1.0, soup='#8a5a3a', seed=3):
    """장작불 위에서 콩죽이 끓는 큰 가마솥."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(.62, .30), (1.02, .52), (1.22, .92), (1.18, 1.12), (1.34, 1.14), (1.34, 1.20), (1.12, 1.22), (1.08, 1.0)], '#2c2e32', 'iron', seg=64, k=40)
    U, V = np.meshgrid(LIN(0, 2*pi, 61), LIN(0, 1, 16), indexing='ij')
    f = fuzz(V*4*np.cos(U), V*4*np.sin(U), 1.5, 4, 5)
    n.grid(G_(1.12*V*np.cos(U), 1.12*V*np.sin(U), 1.06+.03*f), shade(soup, .68+.7*f), 'glaze', flip=False)
    for i in range(60):
        t, q = r.uniform(0, 2*pi), 1.0*math.sqrt(r.random())
        n.ball((q*math.cos(t), q*math.sin(t), 1.09), (.055, .045, .035), ('#d8b878', '#c8a060', '#7a3a2c')[i % 3], 'glaze', 7)
    for q in (-1, 1):
        n.tube(np.array(smooth([(q*1.30, -.18, 1.12), (q*1.52, -.10, 1.10), (q*1.52, .10, 1.10), (q*1.30, .18, 1.12)], 5)), .055, '#2c2e32', 'iron', 8)
    for i in range(15):                                          # 돌 아궁이
        t = pi*.80+2*pi*.92*i/15
        if abs(((t+pi/2) % (2*pi))-pi*0) < .35 or abs(((t+pi/2) % (2*pi))-2*pi) < .35:
            continue
        n.ball((1.12*math.cos(t), 1.12*math.sin(t), .22), (.26, .22, .26), ('#8f8574', '#a09684', '#7d7464')[i % 3], 'stone', 11)
    for i in range(5):
        n.rods([(-.35+.17*i, -1.55, .10+.05*(i % 2))], [(-.20+.10*i, -.2, .16)], .070, '#7a5638', 'wood', 9)
    _place(n.bake(), x, y, z, s)
    from scenery import fire
    fire(x, y-.95*s, z, .55*s)


def cars_expo(x, y, z, s=1.0, c='#a8382c', seed=3):
    """빙글 도는 동그란 받침 위의 반짝이는 새 자동차."""
    n = Net(seed)
    lathe_(n, [(2.0, 0), (2.02, .10), (1.92, .22), (0, .23)], '#d8dadb', 'glaze', seg=80, k=12)
    for i in range(36):
        t = 2*pi*i/36
        n.ball((1.98*math.cos(t), 1.98*math.sin(t), .17), .045, '#ffe2a0', 'glow', 7)
    _place(n.bake(), x, y, z, s)
    from sigs import sig
    sig('car', x, y, z+.23*s, 1.75*s)


def peakset(z, pts, seed=5, cols=('#b4aca0', '#a49c90', '#c4bcb0')):
    """소나무 사이로 솟은 하얀 바위 봉우리들. (x, y, 너비, 높이)"""
    n = Net(seed)
    for i, (x, y, w, h) in enumerate(pts):
        A, V = np.meshgrid(LIN(0, 2*pi, 73), LIN(0, 1, 40), indexing='ij')
        f = fuzz(np.cos(A)*1.6+i*5, np.sin(A)*1.6+V*2.4, 1.7, 5, seed+i)
        g = fuzz(A*4, V*1.2+i, 1.6, 4, seed+9+i)
        q = w*(1-V**1.35)**.62*(1+.34*(f-.5))*(1+.10*np.abs(np.sin(A*3.5+i)))
        G = G_(x+q*np.cos(A), y+q*np.sin(A)*.72, float(z(x, y))-.3+h*V)
        n.grid(G, np.clip(lin(cols[i % 3])*(.55+.55*f+.35*g)[..., None], 0, 1), 'stone', flip=False)
        r = n.r
        for _ in range(16):
            t, v = r.uniform(-pi*.95, -.05), r.uniform(.12, .72)
            qq = w*(1-v**1.35)**.62
            n.ball((x+qq*math.cos(t), y+qq*math.sin(t)*.72, float(z(x, y))-.3+h*v), (.15, .12, .10), ('#4f7a3c', '#5f8a46')[_ % 2], 'leaf', 8)
    n.bake()


def combpot(x, y, z, s=1.0, seed=4, c='#a87848'):
    """빗살무늬가 새겨진 뾰족 밑 토기."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 121), LIN(0, 1, 90), indexing='ij')
    q = np.interp(V, [0, .06, .30, .60, .88, 1], [.03, .16, .56, .86, 1.0, 1.02])
    h = 2.2*V
    f = fuzz(A*2, V*4, 1.5, 4, 5)
    row = np.floor(V*9)
    u = (A*18/pi+(row % 2)*0) % 1
    v = (V*9) % 1
    zig = np.abs(((A*14/pi+np.where(row % 2 == 0, v, 1-v)*1.3) % 1)-.5) > .34
    dot = (np.abs(v-.5) > .44)
    t = shade(c, .62+.55*f)*np.where((zig | dot) & (V > .12) & (V < .95), .55, 1.0)[..., None]
    n.grid(G_(q*np.cos(A), q*np.sin(A), h), np.clip(t, 0, 1), 'skin', flip=False)
    n.grid(np.stack([np.stack([(1.02-.10*u)*np.cos(A[:, 0]), (1.02-.10*u)*np.sin(A[:, 0]), 0*A[:, 0]+2.2-.5*u*u], 1) for u in LIN(0, 1, 6)], 1), mul(c, .6), 'skin', flip=False)
    r = n.r
    for i in range(16):
        t = 2*pi*i/16
        n.ball((.62*math.cos(t), .62*math.sin(t), .12), (.20, .17, .16), ('#8f8574', '#a09684')[i % 2], 'stone', 9)
    _place(n.bake(), x, y, z, s)


def minicity(x, y, z, w=3.6, d=1.7, s=1.0, seed=5):
    """손톱만 한 집과 탑이 늘어선 작은 도시 모형."""
    from houses import tower_
    n = Net(seed)
    r = n.r
    n.box((0, 0, .10), (w, d, .10), '#8a5a38', 'wood', .03)
    n.box((0, 0, .21), (w-.08, d-.08, .015), '#6f8f5a', 'grass', .005)
    for a in LIN(-w+.5, w-.5, 6):
        n.box((a, 0, .228), (.07, d-.1, .004), '#5a5e64', 'pave', .001)
    for b in LIN(-d+.4, d-.4, 4):
        n.box((0, b, .230), (w-.1, .06, .004), '#5a5e64', 'pave', .001)
    G = ('#4f86a8', '#5f94a0', '#46789a')
    W = ('#d8c8a8', '#c87a5a', '#b8b0a0', '#d8b06a', '#8aa0a8', '#c8a0a0')
    for i, a in enumerate(LIN(-w+.95, w-.95, 5)):
        for j, b in enumerate(LIN(-d+.68, d-.68, 3)):
            for k in range(3):
                X, Y = a+r.uniform(-.34, .34), b+r.uniform(-.18, .18)
                h = r.uniform(.22, .62)*(1.6 if j == 2 else 1.0)
                if (i+j+k) % 5 == 0:
                    tower_(n, X, Y, .22, .11, .10, h*1.35, G[k], '#e6ebee', i*5+k, lit=.2)
                else:
                    n.box((X, Y, .22+h/2), (.12, .10, h/2), W[(i*3+j+k*2) % 6], 'plaster', .01)
                    n.box((X, Y, .23+h), (.14, .12, .02), ('#a8382c', '#5a6470')[k % 2], 'tile', .006)
                    for g in np.arange(.32, .16+h, .11):
                        n.box((X, Y-.102, g), (.08, .004, .028), '#f0dc9a' if r.random() < .3 else '#4a6070', 'glass', .002)
    lattice_(n, (.36, .36), (.05, .05), .22, 1.95, 7, '#9a6a4a', .018, (-w+.62, .55), True)      # 철탑
    n.rods([(-w+.62, .55, 1.95)], [(-w+.62, .55, 2.25)], .014, '#9a6a4a', 'iron', 5)
    for i in range(24):
        n.ball((r.uniform(-w+.2, w-.2), r.uniform(-d+.2, d-.2), .27), r.uniform(.05, .09), ('#5f8a3e', '#4f7a34')[i % 2], 'leaf', 8)
    a = LIN(0, 2*pi, 61)
    n.tube(np.stack([(w-.22)*np.sign(np.cos(a))*np.abs(np.cos(a))**.4, (d-.20)*np.sign(np.sin(a))*np.abs(np.sin(a))**.4, 0*a+.25], 1), .018, '#8a9094', 'iron', 5, cap=False)
    for i in range(4):
        n.box((-1.2+.36*i, -d+.20, .33), (.16, .06, .065), ('#a8382c', '#ece6d8', '#ece6d8', '#ece6d8')[i], 'glaze', .015)
    _place(n.bake(), x, y, z, s)


def ribbonpath(P, z, w=.62, cols=('#c8443a', '#d8a83c', '#ece6d8', '#3f6a94', '#5f9a5a')):
    """다섯 빛깔 띠로 이어지는 산길."""
    n = Net(3)
    Q = np.array(smooth([(a, b, 0) for a, b in P], 10))
    d = nrm(np.gradient(Q, axis=0))
    sd = np.stack([-d[:, 1], d[:, 0], 0*d[:, 0]], 1)
    k = len(cols)
    for i, c in enumerate(cols):
        G = []
        for u in LIN(i/k, (i+1)/k, 3):
            p = Q+sd*(u-.5)*2*w
            G.append(np.stack([p[:, 0], p[:, 1], np.array([float(z(a, b)) for a, b in p[:, :2]])+.055], 1))
        n.grid(np.stack(G, 1), c, 'cloth', flip=True)
        n.grid(np.stack(G, 1), c, 'cloth', flip=False)
    n.bake()


def churchrails(x, y, z, s=1.0, seed=3):
    """통째로 들어 올려 나무 굴림대 위에 얹은 옛 벽돌 성당 받침."""
    n = Net(seed)
    for q in (-1, 1):
        n.box((0, q*.62, .12), (3.1, .12, .06), '#8a9094', 'iron', .012)
    for i in range(13):
        n.rods([(-2.85+.475*i, -.95, .27)], [(-2.85+.475*i, .95, .27)], .10, '#a87c50', 'wood', 12)
    for q in (-1, 1):
        n.box((0, q*.72, .46), (2.0, .13, .09), '#c8743c', 'iron', .02)
    for a in (-1.7, -.6, .6, 1.7):
        n.box((a, 0, .60), (.13, .98, .07), '#c8743c', 'iron', .02)
    _place(n.bake(), x, y, z, s)
    return z+.68*s


def bandagedtree(x, y, z, s=1.0, seed=4, h=4.2):
    """줄기에 붕대를 감고 버팀목을 댄 나무."""
    from craft import bigtree
    bigtree(x, y, z, h*s, ('#6f9a48', '#7fa84a', '#5f8a3e'), 1.0, False, seed)
    n = Net(seed)
    for k in range(5):
        n.tube(np.array([(.36*math.cos(t), .33*math.sin(t), .82+.13*k+.05*math.sin(t)) for t in LIN(0, 2*pi, 33)]), .085, ('#ece6d8', '#e0d8c4')[k % 2], 'cloth', 8, cap=False)
    n.box((0, -.40, 1.10), (.10, .02, .035), '#c8342a', 'cloth', .004)
    n.box((0, -.40, 1.10), (.035, .02, .10), '#c8342a', 'cloth', .004)
    for t in (-.5, 1.4, 3.4):
        n.tube(np.array([(1.35*math.cos(t), 1.1*math.sin(t), 0), (.25*math.cos(t), .22*math.sin(t), 1.75)]), .065, '#a87c50', 'wood', 9)
    n.tube(np.array([(.40*math.cos(t), .37*math.sin(t), 1.72) for t in LIN(0, 2*pi, 25)]), .055, '#8a6a44', 'cloth', 8, cap=False)
    _place(n.bake(), x, y, z, s)


def bookpile(x, y, z, k=14, s=1.0, seed=4, w=.56, old=True):
    """책을 아무렇게나 쌓아 올린 탑. 옛 책이면 노란 표지에 붉은 실로 꿰맸다."""
    n = Net(seed)
    r = n.r
    C = ('#c8a86a', '#b8925a', '#4a6a8a', '#8a4a3a', '#d8bc84', '#5f7a5a', '#a87a4a') if old else ('#8a3a34', '#34507a', '#c8a03c', '#5f7a4a', '#6a4a6a', '#a8704a')
    h = 0.0
    a = r.uniform(-.2, .2)
    cx = cy = 0.0
    for i in range(k):
        t = r.uniform(.055, .095)
        q = w*r.uniform(.82, 1.05)
        a += r.uniform(-.22, .22)
        a *= .8
        cx = cx*.7+r.uniform(-.05, .05)
        cy = cy*.7+r.uniform(-.04, .04)
        c = C[int(r.integers(len(C)))]
        n.box((cx, cy, h+t), (q*.97, q*.70, t*.80), '#e8dcc0', 'cloth', .012, a)
        n.box((cx, cy, h+t*.12), (q, q*.74, t*.14), c, 'cloth', .010, a)
        n.box((cx, cy, h+t*1.88), (q, q*.74, t*.14), c, 'cloth', .010, a)
        sa, ca = math.sin(a), math.cos(a)
        n.box((cx-q*.99*ca, cy-q*.99*sa, h+t), (.018, q*.74, t), mul(c, .82), 'cloth', .008, a)
        if old:
            for v in (-.55, -.18, .18, .55):
                n.box((cx-q*.90*ca-v*q*.74*(-sa), cy-q*.90*sa+v*q*.74*ca*1.0, h+t*2.02), (q*.10, .010, .006), '#a83a2c', 'cloth', .003, a)
        h += 2*t
    put(n.bake(), x, y, z, 0, s)
    return z+h*s


def oldtrunk(x, y, z, s=1.0, h=4.6, seed=5, r0=1.0, c='#8a6a4c', leaf=('#5f8f3e', '#4f7f36', '#74a048')):
    """몇백 년 묵은 아름드리나무 밑동과 줄기. 위쪽 가지에 잎이 달린다."""
    n = Net(seed)
    r = n.r
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 70), indexing='ij')
    f = fuzz(np.cos(A)*2.2, V*6+np.sin(A), 1.7, 5, seed)
    q = r0*(.86-.30*V+.62*(1-V)**6)*(1+.10*np.abs(np.sin(A*6+V*2))+.05*(f-.5))
    q = q*np.clip((1.0-V)/.035, 0, 1)**.5
    lean = .18*V**2
    n.grid(np.stack([q*np.cos(A)+lean, q*.92*np.sin(A), -.1+h*V], -1), shade(c, .46+.80*f-.20*(np.abs(((A*7+f*2) % 1)-.5) > .40)), 'wood', flip=False)
    for t in (-.35, -1.2, -2.1, -2.8, .5, 3.6):
        P = np.array(smooth([(.82*r0*math.cos(t), .76*r0*math.sin(t), .75), (1.45*r0*math.cos(t), 1.25*r0*math.sin(t), .28), (2.05*r0*math.cos(t+.1), 1.75*r0*math.sin(t+.1), .02)], 7))
        n.tube(P, list(LIN(.32*r0, .05, len(P))), mul(c, .92), 'wood', 11, bark=.14)
    B = []
    for t, u, L in ((2.9, .72, 1.5), (.2, .80, 1.6), (-.7, .90, 1.0), (2.2, .93, 1.2), (1.2, .86, 1.3), (-2.4, .95, .9)):
        b = np.array((lean[0, -1]*u**2+.3*r0*math.cos(t), .3*r0*math.sin(t), h*u))
        e = b+np.array((L*math.cos(t), .7*L*math.sin(t), .75+.25*L))
        P = np.array(smooth([tuple(b), tuple((b+e)/2+np.array((0, 0, -.06))), tuple(e)], 6))
        n.tube(P, list(LIN(.17*r0, .06, len(P))), mul(c, .9), 'wood', 9, bark=.12)
        B += [(e[0], e[1], e[2]+.10, .58*L*.8, .50*L*.8, .40*L*.8), (e[0]-.25*L*math.cos(t), e[1], e[2]+.30, .44*L*.8, .40*L*.8, .30*L*.8)]
    B += [(lean[0, -1], .1, h+.35, .85*r0, .72*r0, .48*r0), (lean[0, -1]-.5*r0, .2, h+.12, .55*r0, .5*r0, .36*r0), (lean[0, -1]+.55*r0, .15, h+.15, .58*r0, .5*r0, .38*r0)]
    crown(n, B, leaf, .085, 150, seed, .55)
    put(n.bake(), x, y, z, 0, s)


def caterpillar(x, y, z, s=1.0, rz=0.0, c='#6f8a3a', d='#c8803a', m=9):
    """솔잎을 갉아 먹는 송충이. 마디마다 털이 났다. 머리는 -X."""
    n = Net(4)
    r = n.r
    for i in range(m):
        t = i/(m-1)
        o = np.array((-.55+1.1*t, 0, .13+.20*math.sin(pi*t*2.0+.4)**2))
        q = .15*(.82+.35*math.sin(pi*min(1, t*1.1)))
        n.ball(tuple(o), (q*.92, q, q), (c, mul(c, .84))[i % 2], 'fur', 15)
        n.ball(tuple(o+np.array((0, 0, q*.86))), (q*.34, q*.42, q*.22), d, 'fur', 9)
        for k in range(12):
            a = r.uniform(-.2, pi+.2)
            e = np.array((r.uniform(-.3, .3), math.cos(a), math.sin(a)))
            n.tube(np.array([o+e*q*.9, o+e*q*1.65]), [.010, .003], '#3a3226', 'hair', 4)
    h = np.array((-.72, 0, .24))
    n.ball(tuple(h), (.155, .165, .155), '#8a5a34', 'skin', 17)
    for q in (-1, 1):
        n.ball(tuple(h+np.array((-.115, q*.075, .045))), .030, '#141012', 'bead', 9)
        n.tube(np.array(smooth([tuple(h+np.array((-.03, q*.06, .13))), tuple(h+np.array((-.12, q*.11, .27))), tuple(h+np.array((-.21, q*.12, .28)))], 5)), .010, '#3a2a1c', 'hair', 5)
        n.ball(tuple(h+np.array((-.10, q*.115, -.030))), (.030, .022, .020), '#c8705a', 'skin', 8)
    n.tube(np.array([tuple(h+np.array((-.150, -.030+.012*i, -.045-.012*math.sin(pi*i/5)))) for i in range(6)]), .008, '#3a1c14', 'skin', 5)
    put(n.bake(), x, y, z, rz, s)


def balance(x, y, z, s=1.0, rz=0.0, c='#c89a44'):
    """좌우가 똑같이 수평인 놋쇠 저울. 접시마다 흰 쌀밥이 담겼다."""
    n = Net(4)
    lathe_(n, [(.62, 0), (.64, .05), (.50, .12), (.18, .20), (.10, .34), (.085, 1.1), (.12, 1.2), (.085, 1.3), (.075, 2.35), (.13, 2.45), (.05, 2.56), (.10, 2.66), (0, 2.76)], c, 'gold', seg=40, k=46)
    A = np.array(smooth([(-1.35, 0, 2.30), (-.7, 0, 2.44), (0, 0, 2.38), (.7, 0, 2.44), (1.35, 0, 2.30)], 8))
    n.tube(A, .062, c, 'gold', 11)
    for q in (-1, 1):
        o = np.array((q*1.35, 0, 1.02))
        n.ball((q*1.35, 0, 2.27), .085, c, 'gold', 12)
        for k in range(4):
            t = pi/4+pi/2*k
            n.tube(np.array([(q*1.35, 0, 2.24), tuple(o+np.array((.52*math.cos(t), .52*math.sin(t), .10)))]), .014, mul(c, .8), 'gold', 5)
        lathe_(n, [(0, -.03), (.36, .0), (.56, .10), (.58, .12), (.54, .12), (.34, .04), (0, .02)], c, 'gold', o=tuple(o), seg=38, k=26)
        for i in range(46):
            a, u = n.r.uniform(0, 2*pi), math.sqrt(n.r.random())
            n.ball(tuple(o+np.array((.40*u*math.cos(a), .40*u*math.sin(a), .07+.28*(1-u*u)))), (.055, .040, .038), '#f2ede2', 'glaze', 7)
        n.ball(tuple(o+np.array((0, 0, .10))), (.42, .42, .24), '#f0ebe0', 'snow', 18)
    put(n.bake(), x, y, z, rz, s)


def globeflower(z, pts, cols=('#8a2f7a', '#b84a94', '#d88aae', '#ece0e4'), s=.8, seed=4, m=5):
    """천일홍. 동글동글한 꽃이 가지 끝마다 달린다. pts: (x, y)."""
    n = Net(seed)
    r = n.r
    for j, (x, y) in enumerate(pts):
        c = cols[j % len(cols)]
        for i in range(m):
            a, q = r.uniform(0, 2*pi), .26*s*math.sqrt(r.random())
            px, py = x+q*math.cos(a), y+q*math.sin(a)
            g = float(z(px, py))
            h = s*r.uniform(.45, .85)
            n.tube(np.array([(px, py, g), (px+.03, py, g+h)]), .016*s+.004, '#4f7a3a', 'leaf', 5)
            n.leaves([(px+.01, py, g+h*.45)]*2, [(1, .2, .5), (-1, -.2, .5)], .22*s, '#5f8a44', 'leaf')
            R_ = .115*s*r.uniform(.85, 1.15)
            n.ball((px+.03, py, g+h+R_*.6), (R_, R_, R_*1.05), c, 'cloth', 13)
            for k in range(26):
                e = np.array((r.normal(), r.normal(), r.normal()+.25))
                e = e/np.linalg.norm(e)
                n.ball(tuple(np.array((px+.03, py, g+h+R_*.6))+e*R_*.98), R_*.20, mul(c, r.uniform(.85, 1.3)), 'cloth', 6)
    n.bake()


def twinbasilica(x, y, z, s=1.0, c='#a85a42', d='#8f4632'):
    """붉은 벽돌로 쌓은 높은 쌍둥이 원탑 성당. 두 탑 사이로 하늘빛이 든다."""
    n = Net(5)
    def wall(P, h0, h1, top=None, kk=1.0):
        P = np.array(P, float)
        L_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        V = LIN(0, 1, 60)
        H = h1 if top is None else np.array([top(p) for p in P])
        G = np.stack([np.stack([P[:, 0], P[:, 1], h0+(H-h0)*v], 1) for v in V], 1)
        A, Z = np.meshgrid(L_, V, indexing='ij')
        row = np.floor(G[..., 2]/.085)
        jn = (np.abs(((G[..., 2]/.085) % 1)-.5) > .42) | (np.abs(((A/.22+.5*(row % 2)) % 1)-.5) > .46)
        t = .88+.26*fuzz(np.floor(A/.22+.5*(row % 2))*1.7, row*2.3, 1, 1, 3)
        n.grid(G, shade(c, t*np.where(jn, .62, 1.0)*kk), 'stone', flip=False)
    for q in (-1, 1):
        o = np.array((q*.92, .35))
        T = LIN(0, 2*pi, 73)
        P = np.stack([o[0]+.74*np.cos(T), o[1]+.74*np.sin(T)], 1)
        top = lambda p, q=q: 4.6+.55*q*(p[0]-q*.92)*-1.0
        wall(P, 0, 4.6, top)
        E_ = np.array([[(o[0]+.74*u*math.cos(t), o[1]+.74*u*math.sin(t), 4.6-.55*q*(.74*u*math.cos(t))-.02) for u in LIN(0, 1.03, 6)] for t in T])
        n.grid(E_, '#c8bfb0', 'plaster', flip=False)
        for k in range(9):
            n.box((o[0]-q*.0, o[1]-.755, .75+.42*k), (.13, .02, .13), '#f2d890' if k % 2 else '#6f97a4', 'glow' if k % 2 else 'glass', .01)
        n.box((q*2.35, .75, .62), (.78, .85, .62), d, 'stone', .03)
        n.box((q*2.35, .75, 1.27), (.84, .91, .05), '#c8bfb0', 'plaster', .02)
        for k in range(5):
            n.box((q*2.35-.55+.275*k, -.12, .62), (.045, .03, .42), '#e8dcc0', 'glow', .008)
    n.box((0, .55, 1.85), (.20, .12, 1.85), '#a8c8d4', 'glass', .02)
    n.box((0, .05, .42), (.30, .05, .42), '#5a3a28', 'wood', .02)
    n.box((0, .42, 3.95), (.035, .035, .42), '#e8dcc0', 'gold', .01)
    n.box((0, .42, 4.08), (.20, .035, .035), '#e8dcc0', 'gold', .01)
    put(n.bake(), x, y, z, 0, s)


def crocrock(x, y, z, s=1.0, rz=0.0, c='#a89a84', seed=5):
    """바위를 기어오르는 악어를 닮은 바위. 등에 비늘 같은 골이 파였다."""
    n = Net(seed)
    P = smooth([(1.75, 0, .20), (1.05, .05, .42), (.25, 0, .72), (-.55, -.05, 1.02), (-1.25, 0, 1.42), (-1.95, -.02, 1.62)], 7)
    W = list(np.interp(LIN(0, 1, len(P)), [0, .15, .42, .62, .78, 1], [.10, .24, .46, .44, .36, .16]))
    rocky(n, c, P, W, 0, seed, .72, None, .20, 6)
    for i in range(30):
        t = .10+.62*i/29
        p = P[int(t*(len(P)-1))]
        w = W[int(t*(len(P)-1))]
        for q in (-.42, 0, .42):
            n.ball((p[0], p[1]+q*w, p[2]+w*.72*math.cos(q*1.6)), (.075, .060, .055), mul(c, .92 if i % 2 else 1.08), 'stone', 8)
    for q in (-1, 1):
        n.ball((-1.38, q*.20, 1.80), (.13, .10, .11), mul(c, 1.05), 'stone', 12)
        n.ball((-1.46, q*.25, 1.82), .040, '#2c2822', 'stone', 8)
        for a, b in ((.55, -.30), (-.85, .10)):
            Q = smooth([(a, q*.36, .72-b*.6), (a-.18, q*.68, .50-b*.6), (a-.42, q*.74, .28-b*.9)], 5)
            rocky(n, mul(c, .96), Q, list(LIN(.17, .10, len(Q))), 0, seed+3, .8, None, .16, 5)
    n.tube(np.array(smooth([(-1.35, -.36, 1.38), (-1.75, -.24, 1.46), (-2.12, -.06, 1.52)], 6)), .022, '#4a4238', 'stone', 6)
    for i in range(6):
        n.ball((-1.55-.09*i, -.30+.04*i, 1.40+.018*i), (.022, .022, .045), '#d8d0bc', 'stone', 6)
    put(n.bake(), x, y, z, rz, s)


def redskirt(x, y, z, s=1.0, c='#b8302c', band='#ece6d8', seed=4):
    """바위 위에 활짝 펼쳐 넌 붉은 치마. 주름이 바위를 따라 흘러내린다."""
    n = Net(seed)
    rocky(n, '#a89a86', smooth([(-1.25, .1, .35), (-.4, .15, .75), (.5, .1, .80), (1.3, .05, .40)], 6), list(np.interp(LIN(0, 1, 19), [0, .3, .7, 1], [.55, .85, .85, .55])), 0, seed, .8, '#6f8f44', .22, 6)
    U, V = np.meshgrid(LIN(-1, 1, 121), LIN(0, 1, 40), indexing='ij')
    w = .30+.95*V**.8
    X = w*U*1.12
    Y = .45-1.45*V-.10*np.cos(U*2)
    fold = .055*np.sin(U*34+V*2)*(.35+.65*V)
    Z = 1.92-.05*V-1.62*V**3.0-.42*np.abs(U)**2.2*(.3+.7*V)+fold
    n.grid(np.stack([X, Y, Z], -1), shade(c, .66+.55*(.5+.5*np.sin(U*34+V*2))), 'cloth', flip=True)
    n.grid(np.stack([X, Y+.02, Z-.03], -1), mul(c, .5), 'cloth', flip=False)
    n.tube(np.array([(.32*u*1.12, .46-.10*math.cos(u*2), 1.94-.12*u*u) for u in LIN(-1.05, 1.05, 21)]), .075, band, 'cloth', 9)
    for q in (-1, 1):
        n.tube(np.array(smooth([(q*.34, .42, 1.88), (q*.80, .30, 1.62), (q*1.25, .05, 1.15)], 6)), .035, band, 'cloth', 7)
    put(n.bake(), x, y, z, 0, s)


def gavel(x, y, z, s=1.0, rz=0.0, c='#7a4a2c'):
    """땅땅 두드리는 의사봉과 받침."""
    n = Net(3)
    lathe_(n, [(.42, 0), (.44, .04), (.42, .11), (.34, .15), (0, .16)], c, 'wood', seg=36, k=18)
    n.rods([(-.30, 0, .46)], [(.30, 0, .46)], .17, mul(c, 1.1), 'wood', 26)
    for q in (-1, 1):
        n.rods([(q*.24, 0, .46)], [(q*.33, 0, .46)], .19, '#c8a03c', 'gold', 26)
    n.tube(np.array([(0, -.05, .46), (0, -.95, .74)]), [.050, .062], mul(c, 1.15), 'wood', 11)
    put(n.bake(), x, y, z, rz, s)


def rooftile(x, y, z, s=1.0, c='#9a8a78', seed=4):
    """용마루 끝에 얹던 용머리 기와. 눈을 부릅뜨고 입을 크게 벌렸다."""
    from scenery import dragon
    from models import petrify
    n = Net(seed)
    n.box((0, .35, .28), (.95, .62, .28), mul(c, .86), 'stone', .05)
    for i in range(5):
        n.tube(np.array([(-.76+.38*i, -.30, .30), (-.76+.38*i, .96, .30)]), .17, mul(c, .95), 'stone', 13)
        n.ball((-.76+.38*i, -.31, .30), (.16, .06, .16), mul(c, 1.08), 'stone', 13)
    put(n.bake(), x, y, z, 0, s)
    petrify(lambda: dragon([(x+.05*s, y+.95*s, z+.30*s), (x+.10*s, y+.70*s, z+.85*s), (x+.02*s, y+.38*s, z+1.25*s), (x-.05*s, y-.02*s, z+1.45*s)], .50*s, c, c, look=.12, mane=c, horn=c), c, 'stone', .75)


def bigyacht(x, y, z, s=1.0, rz=0.0, c='#e8e6e0', band='#34507a', sail='#f2efe8', mark='#3f78a8'):
    """돛을 활짝 편 하얀 요트. 큰 돛과 앞돛이 바람에 부푼다. 뱃머리는 -X."""
    n = Net(5)
    U, V = np.meshgrid(LIN(-1, 1, 61), LIN(-1, 1, 25), indexing='ij')
    w = np.where(U < 0, np.sqrt(np.clip(1-np.abs(U)**2.4, 0, 1)), 1-.22*np.clip(U, 0, 1)**2)
    top = .52+.24*np.clip(-U, 0, 1)**1.8
    G = np.stack([2.25*U-.22*(top-.2)*(U < 0), .66*w*np.sin(V*pi/2)*(1-.20*(1-np.abs(np.sin(V*pi/2)))), top-(.78+.10*(1-U**2))*np.cos(V*pi/2)**.8], -1)
    b = np.abs(np.abs(G[..., 2]-top+.13)) < .045
    n.grid(G, np.where(b[..., None], lin(band), lin(c)), 'glaze', flip=True)
    n.grid(np.stack([np.stack([G[:, 0, 0], G[:, 0, 1]*(1-t)+G[:, -1, 1]*t, G[:, 0, 2]*.985], 1) for t in LIN(0, 1, 9)], 1), shade('#b88a5a', .80+.32*(np.abs(((np.arange(9)[None, :]*.5) % 1)-.5) < .3)*np.ones((61, 1))), 'wood', flip=False)
    n.box((.35, 0, .72), (.75, .34, .17), c, 'glaze', .07)
    for q in (-1, 1):
        n.box((.35, q*.345, .74), (.52, .01, .065), '#2f4a5a', 'glass', .01)
    n.tube(np.array([(-.15, 0, .5), (-.12, 0, 4.75)]), [.055, .032], '#c8ccd0', 'iron', 11)
    n.tube(np.array([(-.12, 0, 1.12), (1.85, -.10, 1.05)]), .042, '#c8ccd0', 'iron', 9)
    def cloth(P0, P1, P2, bow, stripes):
        A, B, C_ = map(np.array, (P0, P1, P2))
        S, T = np.meshgrid(LIN(0, 1, 40), LIN(0, 1, 60), indexing='ij')
        E_ = A*(1-T)[..., None]+C_*T[..., None]
        F_ = B*(1-T)[..., None]+C_*T[..., None]
        Q = E_*(1-S)[..., None]+F_*S[..., None]
        Q = Q+np.array((0, -1., 0))*(bow*np.sin(pi*S**.8)*np.sin(pi*np.clip(T*1.0+.10, 0, 1))**.7)[..., None]
        seam = np.abs(((T*7+.12*S) % 1)-.5) > .465
        cc = np.where(seam[..., None], lin(sail)*.72, lin(sail)*(.90+.12*fuzz(S*3, T*5, 1.4, 3, 4))[..., None])
        if stripes:
            cc = np.where(((T > .16) & (T < .24))[..., None], lin(mark), cc)
            cc = np.where(((T > .28) & (T < .32))[..., None], lin('#c8443a'), cc)
        n.grid(Q, np.clip(cc, 0, 1), 'cloth', flip=True)
        n.grid(Q+np.array((0, .02, 0)), np.clip(cc*.86, 0, 1), 'cloth', flip=False)
    cloth((-.06, 0, 1.18), (1.82, -.10, 1.10), (-.10, 0, 4.62), .42, True)
    cloth((-2.20, 0, .92), (-.28, -.12, 1.05), (-.16, 0, 4.15), .34, False)
    for P in ([(-2.30, 0, .80), (-.12, 0, 4.72)], [(1.95, 0, .60), (-.12, 0, 4.72)]):
        n.tube(np.array(P), .012, '#a8acb0', 'iron', 4)
    for i in range(9):
        t = -1.9+.45*i
        for q in (-1, 1):
            wy = .60*math.sqrt(max(0, 1-abs(min(0, t/2.25))**2.4))*q
            n.rods([(t, wy, .56)], [(t, wy, .82)], .012, '#c8ccd0', 'iron', 5)
    put(n.bake(), x, y, z+.10*s, rz, s)


def greatbell(x, y, z, s=1.0, roof=False, c='#5f7a68', seed=4):
    """기둥 사이에 매단 큰 범종. 어깨와 배에 연꽃무늬 띠가 돌고 위에 용고리가 달렸다."""
    n = Net(seed)
    n.box((0, 0, .10), (1.45, 1.05, .10), '#a89e8c', 'granite', .04)
    n.box((0, 0, .26), (1.30, .92, .07), '#b8ae9c', 'granite', .03)
    P = [(0, 2.18), (.40, 2.16), (.58, 2.05), (.66, 1.85), (.71, 1.45), (.76, 1.00), (.80, .62), (.79, .50), (.74, .49), (.70, .60)]
    lathe_(n, P, c, 'bronze', o=(0, 0, .30), seg=72, k=64)
    for h, r_ in ((.60, .812), (.70, .806), (1.78, .690), (1.90, .665)):
        n.tube(np.array([(r_*math.cos(t), r_*math.sin(t), .30+h) for t in LIN(0, 2*pi, 73)]), .020, mul(c, 1.35), 'bronze', 7)
    for i in range(24):
        t = 2*pi*i/24
        n.ball((.806*math.cos(t), .806*math.sin(t), .95), (.040, .040, .032), mul(c, 1.45), 'bronze', 8)
    for k in range(4):
        t0 = -pi/2+pi/2*k+pi/4*0
        for a in range(3):
            for b in range(3):
                t = t0+(a-1)*.16+pi/4
                h = 1.42+.13*b
                r_ = .725-.05*b*.4
                n.ball((r_*math.cos(t), r_*math.sin(t), .30+h), .034, mul(c, 1.5), 'bronze', 9)
        for j in range(8):
            u = 2*pi*j/8
            n.ball((.775*math.cos(t0+.085*math.cos(u)), .775*math.sin(t0+.085*math.cos(u)), .30+1.02+.075*math.sin(u)), (.030, .030, .036), mul(c, 1.5), 'bronze', 8)
        n.ball((.785*math.cos(t0), .785*math.sin(t0), .30+1.02), .034, mul(c, 1.6), 'bronze', 8)
    n.tube(np.array(smooth([(-.24, 0, 2.46), (-.22, 0, 2.72), (0, 0, 2.84), (.22, 0, 2.72), (.24, 0, 2.46)], 7)), .070, mul(c, 1.1), 'bronze', 12)
    for q in (-1, 1):
        n.rods([(q*1.12, 0, .30)], [(q*1.12, 0, 3.10)], .115, '#8a3a2c', 'wood', 20)
        n.rods([(q*1.12, 0, .30)], [(q*1.12, 0, .44)], .17, '#a89e8c', 'granite', 20)
    n.box((0, 0, 3.02), (1.42, .13, .13), '#8a3a2c', 'wood', .03)
    n.rods([(0, 0, 2.80)], [(0, 0, 3.00)], .045, '#4a4640', 'iron', 9)
    put(n.bake(), x, y, z, 0, s)
    if roof:
        from craft import tiled_roof
        tiled_roof(x, y, z+3.12*s, 1.85*s, 1.25*s, .72*s, 1.15, .20)


def peacebell(x, y, z, s=1.0, seed=4):
    """둥근 틀에 매단 평화의 종. 틀 위에 평화를 바라는 새가 앉았다."""
    greatbell(x, y, z, s, False, '#8a7a48', seed)
    n = Net(seed)
    for q in (-1, 1):
        n.tube(np.array([(1.45*math.cos(t), q*.34, .25+1.9*math.sin(t)*1.62) for t in LIN(0, pi, 41)]), .075, '#b8b4a8', 'granite', 11)
    for t in LIN(.25, pi-.25, 9):
        n.rods([(1.45*math.cos(t), -.34, .25+3.08*math.sin(t))], [(1.45*math.cos(t), .34, .25+3.08*math.sin(t))], .040, '#a8a498', 'granite', 8)
    put(n.bake(), x, y, z, 0, s)


def wheelstack(x, y, z, s=1.0, m=3):
    """차곡차곡 쌓은 새 자동차 바퀴."""
    n = Net(3)
    for i in range(m):
        h = .16+.31*i
        o = .04*math.sin(i*2.1)
        n.tube(np.array([(o+.44*math.cos(t), .44*math.sin(t), h) for t in LIN(0, 2*pi, 49)]), .155, '#26282b', 'cloth', 16)
        for k in range(30):
            t = 2*pi*k/30
            n.box((o+.595*math.cos(t), .595*math.sin(t), h), (.016, .030, .11), '#1a1c1e', 'cloth', .006, t)
        n.rods([(o, 0, h-.10)], [(o, 0, h+.10)], .30, '#b8bcc0', 'iron', 30)
        for k in range(5):
            t = 2*pi*k/5
            n.box((o+.15*math.cos(t), .15*math.sin(t), h+.11), (.13, .035, .02), '#d8dcde', 'iron', .008, t)
        n.ball((o, 0, h+.12), (.06, .06, .03), '#8a9094', 'iron', 10)
    put(n.bake(), x, y, z, 0, s)


def lilybig(x, y, z, s=1.0, c='#d8682c', seed=4):
    """주홍빛 나리꽃. 꽃잎이 뒤로 말리고 까만 점이 박혔다."""
    n = Net(seed)
    H_ = 1.95
    P = np.array(smooth([(0, .1, 0), (.06, .10, .8), (0, .06, 1.5), (-.08, -.12, H_)], 8))
    n.tube(P, list(LIN(.060, .038, len(P))), '#5f8a3e', 'leaf', 9)
    for i in range(13):
        t = i*2.4
        h = .22+.105*i
        n.leaves([(.05, .1, h)], [(math.cos(t), math.sin(t), .35)], .55, ('#5f8a3e', '#4f7a34', '#74a048')[i % 3], 'leaf')
    o = np.array((-.10, -.18, H_+.02))
    ax = np.array((-.10, -.86, .20))
    ax = ax/np.linalg.norm(ax)
    u0 = nrm(np.cross(ax, (0, 0, 1.)))
    v0 = np.cross(u0, ax)
    A, B = np.meshgrid(LIN(0, 1, 34), LIN(-1, 1, 19), indexing='ij')
    for k in range(6):
        t = 2*pi*k/6+(.0 if k % 2 else .0)+pi/6
        e = u0*math.cos(t)+v0*math.sin(t)
        w = np.cross(ax, e)
        r_ = .06+.80*A**.85
        f = .42*np.sin(np.clip(A*1.12, 0, 1)*pi*.62)-.52*np.clip(A-.52, 0, 1)**1.35*2.1
        wd = (.20 if k % 2 else .165)*np.sin(np.clip(.06+A*.94, 0, 1)*pi)**.65
        G = o+e*r_[..., None]+ax*f[..., None]+w*(B*wd)[..., None]+ax*(.05*B**2)[..., None]
        sp = np.zeros(A.shape, bool)
        for a, b in ((.30, -.45), (.30, .45), (.40, 0), (.46, -.55), (.46, .55), (.54, -.2), (.54, .25), (.62, .5), (.62, -.5), (.70, 0)):
            sp |= np.hypot((A-a)*.86, (B-b)*wd) < .017
        cc = np.where(sp[..., None], lin('#4a1c14'), lin(c)*(.80+.36*A-.14*np.abs(B)**2)[..., None])
        n.grid(G, np.clip(cc, 0, 1), 'cloth', flip=False)
        n.grid(G-ax*.012, mul(c, .72), 'cloth', flip=True)
        q = o+e*.26+ax*.72
        n.tube(np.array(smooth([tuple(o), tuple(o+e*.12+ax*.42), tuple(q)], 5)), .016, '#e8c890', 'cloth', 6)
        n.ball(tuple(q), (.075, .030, .030), '#8a3a1c', 'cloth', 9)
    n.tube(np.array([o, o+ax*.82]), .022, '#d8a050', 'cloth', 7)
    n.ball(tuple(o+ax*.84), .042, '#8a4a2a', 'cloth', 10)
    for q, h in ((.42, 1.42), (-.44, 1.28)):
        n.tube(np.array(smooth([(.03, .1, h-.2), (q*.6, .05, h+.02), (q, -.02, h-.12)], 5)), .028, '#5f8a3e', 'leaf', 7)
        n.ball((q, -.03, h-.32), (.095, .095, .22), mul(c, .92), 'cloth', 15)
    put(n.bake(), x, y, z, 0, s)


def pasque(x, y, z, s=1.0, c='#6a2a5a', seed=4):
    """고개 숙인 할미꽃. 온몸에 하얀 솜털이 났다."""
    n = Net(seed)
    r = n.r
    for (dx, dy, H_, b, k) in ((-.42, -.05, 1.55, -.52, 1.0), (.36, .12, 1.85, .46, 1.05), (0, -.38, 1.10, -.18, .82)):
        P = np.array(smooth([(dx*.3, dy*.3, .1), (dx*.7, dy*.7, H_*.62), (dx+b*.35, dy, H_), (dx+b*.85, dy-.18, H_-.10), (dx+b, dy-.28, H_-.34)], 8))
        n.tube(P, list(LIN(.055, .042, len(P))), '#8a9a78', 'leaf', 9)
        for i in range(90):
            p = P[int(r.integers(len(P)))]
            e = nrm(r.normal(size=3))
            n.tube(np.array([p+e*.045, p+e*(.09+.05*r.random())]), [.006, .002], '#e8e4dc', 'hair', 3)
        o = P[-1]
        ax = nrm(np.array((b*.25, -.42, -.86)))
        u0 = nrm(np.cross(ax, (1., .2, 0)))
        v0 = np.cross(u0, ax)
        A, B = np.meshgrid(LIN(0, 1, 26), LIN(-1, 1, 15), indexing='ij')
        for j in range(6):
            t = 2*pi*j/6
            e = u0*math.cos(t)+v0*math.sin(t)
            w = np.cross(ax, e)
            r_ = k*(.05+.34*np.sin(np.clip(A*1.05, 0, 1)*pi*.55)+.16*np.clip(A-.75, 0, 1)**1.5*4)
            wd = k*.21*np.sin(np.clip(.10+A*.90, 0, 1)*pi)**.55
            G = o+e*r_[..., None]+ax*(k*.80*A)[..., None]+w*(B*wd)[..., None]
            n.grid(G, shade(c, .74+.50*A), 'cloth', flip=True)
            n.grid(G+e*.012, shade('#8a5478', .72+.40*fuzz(A*6, B*4, 1.3, 3, 4)+.18*A), 'fur', flip=False)
        for j in range(26):
            t, q = r.uniform(0, 2*pi), .11*k*math.sqrt(r.random())
            n.ball(tuple(o+ax*(k*(.42+.10*r.random()))+u0*q*math.cos(t)+v0*q*math.sin(t)), .026*k, '#e8c04a', 'cloth', 7)
    for i in range(16):
        t = 2*pi*i/16
        n.leaves([(.05*math.cos(t), .05*math.sin(t), .06)]*2, [(math.cos(t), math.sin(t), .5), (math.cos(t+.2), math.sin(t+.2), .28)], .62, ('#7f9a6a', '#6f8a5c')[i % 2], 'leaf')
    put(n.bake(), x, y, z, 0, s)


def goldarmor(x, y, z, s=1.0, c='#d8a83c', red='#a8282a'):
    """받침에 세운 임금님의 황금 갑옷. 비늘 조각을 엮은 겉옷과 붉은 술이 달린 투구."""
    n = Net(3)
    n.box((0, 0, .12), (.82, .58, .12), '#6a4630', 'wood', .04)
    n.box((0, 0, .28), (.66, .46, .06), '#8a5a3a', 'wood', .03)
    n.rods([(0, .05, .3)], [(0, .05, 2.4)], .07, '#7a5236', 'wood', 12)
    def scale(u, v, k=1.0):
        """물고기 비늘처럼 겹친 쇳조각 무늬."""
        r_ = np.floor(v)
        a, b = (u+.5*(r_ % 2)) % 1-.5, v-r_
        d = np.hypot(a*1.05, (b-1.0)*.92)
        t = np.where(d < .86, .62+.62*np.clip(1-d, 0, 1)+.10*b, .30)
        return shade(c, t*k)
    A, V = np.meshgrid(LIN(-pi/2, 3*pi/2, 193), LIN(0, 1, 120), indexing='ij')
    H_ = .36+1.86*V
    R_ = np.interp(H_, [.36, .75, 1.10, 1.32, 1.62, 1.90, 2.08, 2.22], [.86, .74, .60, .53, .60, .58, .42, .20])
    fold = 1+.035*np.sin(A*9)*np.clip((1.2-H_)/.8, 0, 1)
    cc = scale(A*15/pi, H_*9.5)
    mid = np.abs(((A+pi/2+pi) % (2*pi))-pi)
    cc = np.where((mid < .075)[..., None], lin(red), cc)
    cc = np.where(((np.abs(mid-.10) < .022) | (H_ < .43))[..., None], lin('#e8c87a'), cc)
    G = np.stack([R_*fold*np.cos(A), R_*fold*.74*np.sin(A), H_], -1)
    n.grid(G, np.clip(cc, 0, 1), 'gold', flip=False)
    n.grid(np.stack([.84*V*np.cos(A), .62*V*np.sin(A), 0*A+.38], -1), '#3a1c18', 'cloth', flip=True)
    n.tube(np.array([(.555*math.cos(t), .555*.76*math.sin(t), 1.30) for t in LIN(0, 2*pi, 61)]), .055, red, 'cloth', 9)
    n.box((0, -.44, 1.30), (.13, .04, .09), '#f0d48a', 'gold', .02)
    n.ball((0, -.47, 1.72), (.17, .05, .17), '#f0d48a', 'gold', 18)
    n.ball((0, -.51, 1.72), (.10, .03, .10), red, 'glaze', 14)
    for q in (-1, 1):
        P = np.array(smooth([(q*.40, 0, 1.96), (q*.72, -.03, 1.80), (q*.95, -.08, 1.45), (q*1.05, -.12, 1.12)], 9))
        T, W = np.meshgrid(LIN(0, 1, len(P)), LIN(0, 2*pi, 49), indexing='ij')
        d = np.gradient(P, axis=0)
        d = d/np.linalg.norm(d, axis=1)[:, None]
        u = np.array([nrm(np.cross(e, (0, 1., 0))) for e in d])
        v = np.cross(d, u)
        w = np.interp(LIN(0, 1, len(P)), [0, .3, 1], [.24, .27, .31])
        G = P[:, None, :]+(u[:, None, :]*np.cos(W)[..., None]+v[:, None, :]*np.sin(W)[..., None])*w[:, None, None]
        n.grid(G, np.clip(np.where((T > .93)[..., None], lin('#e8c87a'), scale(W*8/pi, T*8.5)), 0, 1), 'gold', flip=q > 0)
        n.grid(np.stack([P[-1]+(u[-1]*np.cos(W[0])[:, None]+v[-1]*np.sin(W[0])[:, None])*w[-1]*k for k in LIN(0, 1, 5)], 1), '#3a1c18', 'cloth', flip=q < 0)
        n.ball((q*.56, -.02, 2.00), (.30, .24, .14), '#e8c060', 'gold', 20)
        for i in range(5):
            n.ball((q*(.36+.10*i), -.20+.02*abs(i-2), 2.03-.02*i), .040, '#f4dca0', 'gold', 9)
    o = (0, 0, 2.28)
    n.ball((0, .02, 2.42), (.30, .26, .26), '#1f1614', 'cloth', 20)
    lathe_(n, [(.39, .16), (.40, .20), (.37, .34), (.29, .52), (.15, .66), (.07, .71), (.05, .90), (.075, .93), (.03, .99), (0, 1.0)], c, 'gold', o=o, seg=48, k=40)
    n.tube(np.array([(.395*math.cos(t), .395*math.sin(t), 2.46) for t in LIN(0, 2*pi, 49)]), .035, '#e8c87a', 'gold', 8)
    n.box((0, -.42, 2.52), (.24, .055, .030), '#e8c87a', 'gold', .012, 0, .3)
    for i in range(8):
        t = 2*pi*i/8
        n.tube(np.array([(.385*math.cos(t), .385*math.sin(t), 2.50), (.30*math.cos(t), .30*math.sin(t), 2.78), (.10*math.cos(t), .10*math.sin(t), 2.97)]), .014, '#f4dca0', 'gold', 6)
    for i in range(26):
        t = n.r.uniform(0, 2*pi)
        e = n.r.uniform(.10, .20)
        n.tube(np.array(smooth([(0, 0, 3.24), (e*.7*math.cos(t), e*.7*math.sin(t), 3.24), (e*1.3*math.cos(t), e*1.3*math.sin(t), 3.02)], 4)), .013, red, 'hair', 4)
    for q, a in ((-1, pi), (1, 0), (0, pi/2)):
        U, V = np.meshgrid(LIN(-.62, .62, 26), LIN(0, 1, 26), indexing='ij')
        t = a+U
        r_ = .385+.10*V
        n.grid(np.stack([r_*np.cos(t), r_*np.sin(t), 2.46-.50*V], -1), np.clip(np.where(((np.abs(U) > .56) | (V > .92))[..., None], lin(red), scale(U*9, V*5)), 0, 1), 'gold', flip=False)
        n.grid(np.stack([(r_-.02)*np.cos(t), (r_-.02)*np.sin(t), 2.46-.50*V], -1), mul(red, .6), 'cloth', flip=True)
    put(n.bake(), x, y, z, 0, s)


def sheafrock(x, y, z, s=1.0, c='#a89a86', seed=5):
    """강물 위로 볏단처럼 비스듬히 솟은 바위. 세로로 결이 패었다."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 150), LIN(0, 1, 100), indexing='ij')
    f = fuzz(np.cos(A)*3, V*4+np.sin(A)*2, 1.7, 5, seed)
    r_ = np.interp(V, [0, .10, .30, .48, .62, .78, .92, 1.0], [1.22, 1.12, .92, .74, .78, .74, .52, .05])
    rib = .055*np.sin(A*17+f*5)+.035*np.sin(A*31+f*8)
    band = np.exp(-((V-.50)/.035)**2)*.05
    R_ = r_*(1+rib+.10*(f-.5))-band
    lean = .85*V**1.35
    G = np.stack([R_*np.cos(A)+lean, R_*.82*np.sin(A)-.15*V, -.1+3.5*V+.10*np.sin(A*3)*V], -1)
    t = (.42+.86*f)*(1+.9*rib/.09*.18)*np.where(np.abs(rib+.03) < .012, .7, 1)
    n.grid(G, shade(c, np.clip(t, .25, 1.35)), 'stone', flip=False)
    r = n.r
    for i in range(16):
        a, h = r.uniform(pi*1.05, pi*1.95), r.uniform(.25, .92)
        q = np.interp(h, [0, .10, .30, .48, .62, .78, .92, 1.0], [1.22, 1.12, .92, .74, .78, .74, .52, .05])
        n.ball((q*math.cos(a)+.85*h**1.35, q*.82*math.sin(a)-.15*h, 3.5*h), (r.uniform(.12, .22), .07, r.uniform(.08, .14)), '#6f8f44', 'grass', 9)
    for a, b, w in ((-1.5, -.45, .42), (-1.15, .45, .36), (1.55, -.25, .38), (1.25, .55, .3), (.35, -1.05, .32)):
        rocky(n, mul(c, .92), [(a-w*.5, b, .05), (a, b, .16), (a+w*.6, b+.05, .04)], [w*.5, w*.72, w*.4], 0, seed+int(a*9), .7, '#6f8f44', .24, 5)
    put(n.bake(), x, y, z, 0, s)


def longhorn(x, y, z, s=1.0, rz=0.0, c='#6a4a30'):
    """광릉숲에 사는 장수하늘소. 큰 턱과 아주 긴 더듬이. 머리는 -X."""
    n = Net(4)
    A, V = np.meshgrid(LIN(0, 2*pi, 81), LIN(0, 1, 60), indexing='ij')
    w = .46*np.sin(np.clip(.12+V*.86, 0, 1)*pi)**.55
    f = fuzz(V*9, A*3, 1.5, 4, 4)
    X = -.35+1.75*V
    for k in (1,):
        top = np.clip(np.sin(A), 0, 1)
        seam = (np.abs(np.cos(A)) < .035) & (np.sin(A) > 0)
        n.grid(np.stack([X, w*np.cos(A), .34+w*.72*np.sin(A)], -1), np.clip(lin(c)*(.62+.55*f)[..., None]*np.where(seam, .45, 1.0)[..., None], 0, 1), 'glaze', flip=True)
    n.ball((-.52, 0, .36), (.30, .40, .27), mul(c, .86), 'glaze', 24)
    for q in (-1, 1):
        n.ball((-.50, q*.30, .50), (.07, .06, .05), '#d8a03c', 'cloth', 10)
        n.tube(np.array([(-.52, q*.36, .36), (-.56, q*.52, .40)]), [.05, .006], mul(c, .7), 'glaze', 7)
    n.ball((-.88, 0, .34), (.22, .24, .20), mul(c, .8), 'glaze', 20)
    for q in (-1, 1):
        n.ball((-.92, q*.18, .42), (.075, .06, .075), '#1a1210', 'bead', 12)
        n.tube(np.array(smooth([(-1.02, q*.10, .30), (-1.28, q*.18, .28), (-1.42, q*.05, .28)], 6)), list(LIN(.060, .012, 13)), '#2a1a12', 'glaze', 9)
        P = np.array(smooth([(-.98, q*.14, .48), (-1.35, q*.42, .85), (-1.30, q*.95, 1.10), (-.80, q*1.45, 1.05), (0, q*1.75, .82), (.80, q*1.80, .58)], 9))
        n.tube(P, list(LIN(.040, .014, len(P))), '#3a261a', 'glaze', 8)
        for i in range(2, len(P)-1, 5):
            n.ball(tuple(P[i]), .045*(1-.5*i/len(P)), '#2a1a12', 'glaze', 8)
        for a, u, v in ((-.60, -.55, .85), (-.05, .05, 1.0), (.45, .70, .95)):
            n.tube(np.array(smooth([(a, q*.28, .26), (a+u*.45, q*.72, .52), (a+u*.80, q*v*1.02, .06), (a+u*1.05, q*(v*1.02+.12), .02)], 6)), list(LIN(.055, .018, 19)), '#3a261a', 'glaze', 8)
    put(n.bake(), x, y, z, rz, s)


def kingfisher(x, y, z, s=1.0, rz=0.0, catch=True):
    """긴 부리로 물고기를 문 물총새. 파란 등과 주황 가슴. 머리는 -X."""
    from fauna import finish, fish, bend
    f = 'cloth'
    b, o = '#2f7fae', '#d8803a'
    L = [(bend([(-.06, 0, .78), (.05, 0, .52), (.22, 0, .30)], [.170, .205, .120], 7), b, .02, f), (E((-.09, 0, .50), (.150, .150, .22)), o, .05, f)]
    L += [(E((-.12, 0, .98), (.185, .165, .165)), b, .05, f), (E((-.20, 0, .90), (.10, .10, .075)), '#f0ece2', .04, f)]
    for q in (-1, 1):
        L.append((E((-.14, q*.135, .93), (.075, .040, .055)), o, .02, f))
        L.append((E((-.02, q*.135, .90), (.055, .040, .050)), '#f0ece2', .015, f))
        for i in range(6):
            L.append((bend([(.00+.030*i, q*(.165+.003*i), .72-.045*i), (.10+.035*i, q*.195, .54-.05*i), (.26+.030*i, q*(.12-.008*i), .34-.045*i)], [.046, .050, .012], 5), (b, mul(b, .72), '#5fb0c8')[i % 3], .008, f))
        L += [(bend([(.02, q*.06, .30), (-.02, q*.07, .14)], [.036, .026], 5), '#c8503a', .010, 'glaze')]+[(K((-.02, q*.07, .12), (-.02+u, q*.07+v, .10), .016), '#c8503a', .006, 'glaze') for u, v in ((-.09, 0), (-.07, .04), (-.07, -.04))]
    for i in range(4):
        L.append((bend([(.20, (i-1.5)*.035, .32), (.36, (i-1.5)*.055, .16)], [.038, .018], 4), (b, mul(b, .7))[i % 2], .006, f))
    L += [(K((-.28, 0, .985), (-.66, 0, .950), .042, .010), '#26282b', .006, 'glaze'), (K((-.27, 0, .950), (-.58, 0, .925), .034, .008), '#c8503a', .006, 'glaze')]
    r = random.Random(4)
    for i in range(16):
        t = r.uniform(-1.2, 1.2)
        L.append((E((-.12+r.uniform(-.10, .12), .10*math.sin(t), 1.10+.03*math.cos(t)), (.016, .016, .010)), '#8fd0e0', .002, f))
    D_ = []
    for q in (-1, 1):
        D_ += [(E((-.225, q*.105, 1.01), (.030, .022, .032)), '#0e0b0c', .002, 'bead'), (E((-.243, q*.118, 1.022), (.008, .006, .009)), '#ffffff', .001, 'bead')]
    finish(L, D_, x, y, z, s*1.35, rz, .0120)
    if catch:
        c, d = math.cos(rz), math.sin(rz)
        h = -.52*1.35*s
        fish(x+h*c, y+h*d, z+.93*1.35*s, .42*s, rz+1.35, '#a8b4b8')


def foldscreen(x, y, z, s=1.0, m=8, w=.92, h=2.9, c=('#a89a88', '#988a78', '#b8aa98'), seed=5):
    """병풍처럼 접힌 바위 절벽. 폭마다 다른 빛깔이고 아래로 이끼가 낀다."""
    n = Net(seed)
    r = n.r
    X = -m*w*.40
    for i in range(m):
        a = .42*(1 if i % 2 else -1)
        hh = h*(.86+.20*math.sin(pi*(i+.5)/m)+r.uniform(-.05, .05))
        U, V = np.meshgrid(LIN(-w/2, w/2, 44), LIN(0, 1, 90), indexing='ij')
        f = fuzz(U*2.4+i*7, V*hh*1.7, 1.7, 5, seed+i)
        crack = (np.abs(((V*hh*1.35+.18*np.sin(U*5+i)) % 1)-.5) > .465) | (np.abs(((U*2.2+.10*np.sin(V*9+i)) % 1)-.5) > .475)
        D_ = .20*(f-.5)-.06*crack
        ca, sa = math.cos(a), math.sin(a)
        cx = X+w*.80*(i+.5)
        G = np.stack([cx+U*ca+D_*sa, U*sa-D_*ca, -.05+hh*V], -1)
        moss = np.clip((.30-V)/.25, 0, 1)*(f > .46)
        cc = lin(c[i % 3])*((.50+.85*f)*np.where(crack, .62, 1.0))[..., None]
        cc = cc*(1-moss[..., None]*.8)+lin('#6f8f44')*(moss*.8)[..., None]
        n.grid(G, np.clip(cc, 0, 1), 'stone', flip=True)
        T_ = np.stack([np.stack([cx+U[:, 0]*ca-v*sa, U[:, 0]*sa+v*ca, 0*U[:, 0]-.05+hh+.05*np.sin(U[:, 0]*9+v*5)], 1) for v in LIN(-.05, .95, 9)], 1)
        n.grid(T_, shade('#7f9a4a', .75+.4*fuzz(T_[..., 0]*2, T_[..., 1]*2, 1.5, 4, 3)), 'grass', flip=False)
        for q in range(3):
            n.ball((cx+r.uniform(-.3, .3), r.uniform(.15, .6), -.05+hh+.06), (r.uniform(.12, .22), .14, r.uniform(.07, .14)), ('#5f8f3e', '#74a048')[q % 2], 'leaf', 9)
    put(n.bake(), x, y, z, 0, s)


def bigframe(x, y, z, s=1.0, w=2.4, h=2.2, c='#8a5a38'):
    """풀밭에 세운 커다란 창틀. 틀 안으로 진짜 풍경이 보인다."""
    n = Net(3)
    for q in (-1, 1):
        n.box((q*w, 0, h/2+.10), (.13, .13, h/2+.13), c, 'wood', .03)
        n.box((q*w, -.14, h/2+.10), (.05, .02, h/2+.05), '#d8a83c', 'gold', .01)
        n.box((0, 0, .10+h*(q+1)/2), (w+.13, .13, .13), c, 'wood', .03)
        n.box((0, -.14, .10+h*(q+1)/2), (w+.05, .02, .05), '#d8a83c', 'gold', .01)
        for p in (0, 1):
            n.ball((q*w, -.10, .10+h*p), (.21, .10, .21), '#d8a83c', 'gold', 16)
        n.tube(np.array([(q*w*.9, .1, .9), (q*w*.9, .95, -.05)]), .055, mul(c, .85), 'wood', 8)
    put(n.bake(), x, y, z, 0, s)


def mountaineagle(x, y, z, s=1.0, c='#8f8674', seed=5):
    """날개를 편 독수리 모양 바위산."""
    n = Net(seed)
    rocky(n, c, smooth([(0, .5, .2), (0, .25, 1.1), (0, -.05, 1.9), (0, -.28, 2.4)], 7), list(np.interp(LIN(0, 1, 22), [0, .4, .75, 1], [1.05, .85, .52, .40])), 0, seed, .8, '#6f8f44', .18, 6)
    n.ball((0, -.42, 2.52), (.36, .38, .32), mul(c, 1.10), 'stone', 22)
    rocky(n, '#c8a860', [(0, -.72, 2.50), (0, -.98, 2.40), (0, -1.08, 2.18)], [.17, .13, .03], 0, 3, .9, None, .05, 4)
    for q in (-1, 1):
        n.ball((q*.18, -.68, 2.62), (.075, .06, .06), '#2a2622', 'stone', 11)
        n.tube(np.array([(q*.05, -.76, 2.70), (q*.32, -.62, 2.76)]), .050, mul(c, .8), 'stone', 8)
        for i in range(9):
            t = i/8
            a = np.array((q*(.45+2.55*t), .35+.10*t, 1.95+.55*math.sin(t*2.2)-.10*t))
            e = a+np.array((q*(.10+.40*t), -.25+.10*t, -1.55+.45*t))
            P = smooth([tuple(a), tuple((a+e)/2+np.array((q*.10, -.10, 0))), tuple(e)], 5)
            rocky(n, mul(c, (.92, 1.06)[i % 2]), P, list(np.interp(LIN(0, 1, len(P)), [0, .5, 1], [.27, .26, .10])), 0, seed+i, .6, '#6f8f44' if i % 3 == 0 else None, .18, 6)
        rocky(n, mul(c, 1.05), smooth([(q*.25, .3, 2.0), (q*1.3, .3, 2.45), (q*2.5, .4, 2.35), (q*3.1, .45, 1.95)], 7), list(np.interp(LIN(0, 1, 22), [0, .5, 1], [.34, .28, .14])), 0, seed+2, .8, '#6f8f44', .16, 6)
    put(n.bake(), x, y, z, 0, s)


def crescent(x, y, z, r=1.0, c='#f0d88a', rz=0.0, a0=.62, a1=2*pi-.62):
    """도톰한 초승달."""
    z = clay.sky(x, y, z, r)
    n = Net(3)
    T = LIN(a0, a1, 70)
    w = .30*r*np.sin(np.clip((T-a0)/(a1-a0), 0, 1)*pi)**.9+.004
    P = np.stack([r*.72*np.cos(T), 0*T, r*.86*np.sin(T)], 1)
    n.tube(P, list(w), c, 'glow', 20)
    put(n.bake(), x, y, z, rz, 1.0)


def narrowtoad(x, y, z, s=1.0, rz=0.0, c='#8a7a48', d='#5f5230'):
    """맹꽁이. 몸이 공처럼 둥글고 주둥이가 짧다. 얼굴은 -Y."""
    n = Net(4)
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, pi, 60), indexing='ij')
    f = fuzz(np.cos(A)*np.sin(V)*2.4, np.sin(A)*np.sin(V)*2.4+np.cos(V)*2, 1.7, 5, 4)
    X, Y, Z = .82*np.sin(V)*np.cos(A), .74*np.sin(V)*np.sin(A), .60+.62*np.cos(V)
    belly = np.clip((.52-Z)/.25, 0, 1)*np.clip(-np.sin(A)+.4, 0, 1)
    spot = np.clip((f-.52)*6, 0, 1)
    cc = lin(c)*(.72+.5*f)[..., None]
    cc = cc*(1-spot[..., None]*.7)+lin(d)*(spot*.7)[..., None]
    cc = cc*(1-belly[..., None])+lin('#e8dcb0')*belly[..., None]
    n.grid(np.stack([X, Y, Z], -1), np.clip(cc, 0, 1), 'skin', flip=True)
    n.ball((0, -.58, .80), (.40, .28, .26), mul(c, 1.08), 'skin', 26)
    n.ball((0, -.62, .56), (.36, .27, .20), '#e8dcb0', 'skin', 24)
    n.tube(np.array([(.38*math.sin(t), -.62-.24*math.cos(t), .70+.03*math.cos(t*2)) for t in LIN(-1.15, 1.15, 23)]), .018, '#3a2a18', 'skin', 6)
    r = n.r
    for q in (-1, 1):
        n.ball((q*.25, -.60, 1.02), (.12, .12, .12), mul(c, 1.15), 'skin', 16)
        n.ball((q*.27, -.69, 1.05), (.075, .055, .080), '#14100c', 'bead', 14)
        n.ball((q*.25, -.735, 1.085), .018, '#ffffff', 'bead', 7)
        n.ball((q*.11, -.86, .82), .022, '#4a3a22', 'skin', 7)
        n.tube(np.array(smooth([(q*.52, -.30, .42), (q*.78, -.52, .30), (q*.70, -.74, .06)], 6)), list(LIN(.16, .09, 13)), mul(c, .95), 'skin', 12)
        for k in range(4):
            a = -.9+.45*k
            n.tube(np.array([(q*.70, -.74, .06), (q*(.70+.20*math.sin(a+.3)), -.74-.20*math.cos(a), .035)]), [.045, .028], mul(c, .95), 'skin', 8)
        n.ball((q*.70, .20, .30), (.32, .42, .26), mul(c, .92), 'skin', 20)
        n.tube(np.array(smooth([(q*.86, .10, .16), (q*.98, -.20, .08), (q*.92, -.42, .05)], 6)), list(LIN(.13, .06, 13)), mul(c, .9), 'skin', 10)
        for k in range(4):
            a = -.7+.45*k
            n.tube(np.array([(q*.92, -.42, .05), (q*.92+.18*math.sin(a), -.42-.20*math.cos(a), .03)]), [.045, .025], mul(c, .9), 'skin', 8)
    for i in range(70):
        a, v = r.uniform(0, 2*pi), r.uniform(.1, 1.25)
        n.ball((.82*math.sin(v)*math.cos(a), .74*math.sin(v)*math.sin(a), .60+.62*math.cos(v)), r.uniform(.022, .045), mul(c, r.uniform(.8, 1.3)), 'skin', 8)
    n.ball((0, -.78, .40), (.30, .22, .22), '#f0e6c0', 'skin', 22)
    put(n.bake(), x, y, z, rz, s)


def sandcastle(x, y, z, s=1.0, c='#e0c078', c2='#e4e4dc', seed=4):
    """금모래와 은모래로 쌓은 모래성. 조개와 깃발로 꾸몄다."""
    n = Net(seed)
    r = n.r
    def lump(P, cc, o, seg=48, k=26, teeth=0):
        lathe_(n, P, cc, 'soil', o=o, seg=seg, k=k)
        rr, h = max(p[0] for p in P[-3:]), P[-1][1]
        for i in range(teeth):
            t = 2*pi*i/teeth
            n.box((o[0]+rr*.88*math.cos(t), o[1]+rr*.88*math.sin(t), o[2]+h+.045), (.055, .040, .060), cc, 'soil', .02, t+pi/2)
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 22), indexing='ij')
    f = fuzz(np.cos(A)*3*V, np.sin(A)*3*V, 1.6, 5, seed)
    q = 2.05*V
    n.grid(np.stack([q*np.cos(A), .82*q*np.sin(A), .42*(1-V**3)+.05*f-.02], -1), shade(c, .72+.45*f), 'soil', flip=False)
    lump([(.80, 0), (.78, .35), (.72, .95), (.74, 1.0), (.74, 1.12), (.60, 1.12), (0, 1.10)], c, (0, .25, .32), 60, 36, 13)
    lump([(.46, 0), (.44, .40), (.40, .78), (.43, .82), (.43, .92), (0, .92)], c2, (0, .25, 1.40), 48, 30, 9)
    lathe_(n, [(.40, 0), (.30, .24), (.14, .60), (0, .86)], c, 'soil', o=(0, .25, 2.32), seg=40, k=30)
    for a, b, h, cc in ((-1.25, -.35, 1.05, c2), (1.25, -.35, 1.05, c2), (-1.0, .95, 1.35, c), (1.0, .95, 1.35, c)):
        lump([(.36, 0), (.34, h*.5), (.30, h), (.33, h+.04), (.33, h+.12), (0, h+.12)], cc, (a, b, .20), 40, 26, 8)
        lathe_(n, [(.29, 0), (.20, .20), (.08, .46), (0, .60)], c if cc == c2 else c2, 'soil', o=(a, b, .20+h+.12), seg=32, k=22)
    for i in range(9):
        a = -.95+.24*i
        n.box((a, -.55, .55), (.125, .10, .30), c if i % 2 else mul(c, .96), 'soil', .03)
        if i % 2 == 0:
            n.box((a, -.55, .90), (.075, .10, .07), c, 'soil', .02)
    n.ball((0, -.66, .42), (.20, .05, .28), '#6a4f2c', 'soil', 18)
    for a, h in ((-.30, 1.75), (.0, 1.85), (.30, 1.75)):
        n.ball((a, -.16-.0*abs(a), h), (.06, .04, .11), '#6a4f2c', 'soil', 11)
    for i in range(15):
        t = pi*1.05+pi*.9*i/14
        n.ball((1.62*math.cos(t), .30+1.18*math.sin(t), .33), (.085, .070, .055), ('#ece4d8', '#e0a890', '#d8c8a8')[i % 3], 'glaze', 10)
    for (a, b, h), cc in zip(((0, .25, 3.12), (-1.25, -.35, 1.92), (1.25, -.35, 1.92)), ('#c8443a', '#3f78a8', '#5f9a5a')):
        n.tube(np.array([(a, b, h), (a, b, h+.52)]), .016, '#8a6240', 'wood', 6)
        U, W = np.meshgrid(LIN(0, 1, 14), LIN(0, 1, 6), indexing='ij')
        G = np.stack([a+.40*U, b-.03*np.sin(U*6), h+.50-.24*W*(1-U*.0)*(1-U)-.12*U], -1)
        n.grid(G, cc, 'cloth', flip=True)
        n.grid(G+np.array((0, .006, 0)), mul(cc, .8), 'cloth', flip=False)
    put(n.bake(), x, y, z, 0, s)
from models8 import *
