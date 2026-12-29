"""models6.py  실제 비율과 재질로 빚은 물건들(여섯째 묶음, 인천과 경기). models5.py 끝에서 함께 불러온다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, ripe, limb, GRAN
from figures import mul, mixt, char
from goods import tame, UPV, TOV
from models2 import G_, shade, lathe_, petals_, lattice_, deck_, XV, LIN, E, K, R, B, S, H, O
from models5 import rocky


def course(n, a, b, z, h, d, cols=GRAN, w=.36, out=(0, -1), jut=.03):
    """a에서 b까지 막돌 한 줄. out은 바깥쪽, d는 두께."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b-a)
    e = (b-a)/max(L, 1e-6)
    o = np.array(out, float)
    rz = math.atan2(e[1], e[0])
    u = 0
    while u < L-.02:
        q = min(w*n.r.uniform(.7, 1.35), L-u)
        if L-u-q < w*.35:
            q = L-u
        p = a+e*(u+q/2)-o*(d/2-n.r.uniform(0, jut))
        n.box((p[0], p[1], z+h/2), (q/2-.008, d/2, h/2-.006), shade(cols[int(n.r.integers(len(cols)))], np.float32(n.r.uniform(.78, 1.12))), 'stone', .022, rz)
        u += q


def ring(n, cx, cy, r, z, h, d, cols=GRAN, w=.36, a0=0., a1=2*pi):
    """둥글게 두른 막돌 한 줄."""
    m = max(6, int(round((a1-a0)*r/w)))
    for i in range(m):
        t = a0+(a1-a0)*(i+.5)/m+n.r.uniform(-.1, .1)*(a1-a0)/m
        q = r-d/2+n.r.uniform(-.02, .02)
        n.box((cx+q*math.cos(t), cy+q*math.sin(t), z+h/2), ((a1-a0)*r/m/2*.96, d/2, h/2-.006), shade(cols[int(n.r.integers(len(cols)))], np.float32(n.r.uniform(.78, 1.12))), 'stone', .024, t+pi/2)


def stonealtar(x, y, z, s=1.0, seed=4):
    """둥근 밑단 위에 네모난 제단을 올린 참성단. 앞에 돌계단이 있다."""
    n = Net(seed)
    c = ('#a39a86', '#8f8674', '#b3aa96', '#857c6a')
    for k in range(5):
        ring(n, 0, 0, 2.05-.03*k, .20*k, .20, .42, c, .38, -pi/2+.30, 3*pi/2-.30)
    n.grid(G_(*[f(LIN(0, 2*pi, 61)[None]*np.ones((9, 1)))*LIN(0, 1.72, 9)[:, None] for f in (np.cos, np.sin)], np.full((9, 61), .16)), '#9a8a68', 'soil', flip=False)
    for k in range(9):
        w = .98-.012*k
        for a, b, o in (((-w, .55-w), (w, .55-w), (0, -1)), ((w, .55-w), (w, .55+w), (1, 0)), ((w, .55+w), (-w, .55+w), (0, 1)), ((-w, .55+w), (-w, .55-w), (-1, 0))):
            course(n, a, b, .16+.205*k, .205, .34, c, .36, o)
    n.box((0, .55, 1.04), (.80, .80, .90), '#8a806c', 'stone', .01)
    n.box((0, .55, 2.02), (.94, .94, .04), '#a89e8a', 'stone', .02)
    for k in range(9):
        n.box((-.02, -.44-.11*(8-k), .16+.103*(2*k+1)), (.34, .12, .103), shade(c[k % 4], np.float32(1.05)), 'stone', .02)
    put(n.bake(), x, y, z, 0, s)


def cauldronfire(x, y, z, s=1.0):
    """향로처럼 생긴 청동 화로. 불은 따로 피운다."""
    n = Net(3)
    lathe_(n, [(.16, .0), (.30, .04), (.12, .16), (.10, .30), (.34, .42), (.44, .60), (.42, .66), (.36, .64), (.30, .52)], '#7a5a34', 'bronze', seg=36, k=30)
    put(n.bake(), x, y, z, 0, s)


def cablestay(x0, x1, y, z, h=1.2, top=4.4, c='#d4d8d8', cable='#e8e6de', seed=3, two=(.30, .70)):
    """바다 위로 길게 뻗은 사장교. 두 주탑에서 줄이 부챗살처럼 내려온다."""
    n = Net(seed)
    L = x1-x0
    f = lambda u: z+h+.30*math.sin(pi*u)
    U = LIN(0, 1, 41)
    P = np.array([(x0+L*u, y, f(u)) for u in U])
    for q, w, k in ((0, .40, .07),):
        G = np.stack([P+np.array((0, a, b)) for a, b in ((-w, k), (w, k), (w, -k), (-w, -k), (-w, k))], 1)
        n.grid(G, '#b8bcbc', 'plaster', flip=False, flat=True)
        n.grid(np.stack([P+np.array((0, a, k+.006)) for a in (-w*.86, w*.86)], 1), '#4a4e54', 'pave', flip=False)
    for a in (-.38, .38):
        n.tube(P+np.array((0, a, .20)), .018, '#e4e2da', 'iron', 5)
        for u in LIN(.02, .98, 34):
            n.rods([(x0+L*u, y+a, f(u)+.05)], [(x0+L*u, y+a, f(u)+.20)], .012, '#e4e2da', 'iron', 4)
    for u in LIN(.03, .97, 26):
        n.box((x0+L*u, y, f(u)+.080), (.05, .012, .004), '#f0ead8', 'plaster', .002)
    for t in two:
        X = x0+L*t
        g = f(t)
        T = z+top
        for q in (-1, 1):
            n.tube(smooth([(X, y+q*.34, z-.3), (X, y+q*.52, g-.05), (X, y+q*.30, g+(T-g)*.45), (X, y+q*.05, g+(T-g)*.72)], 8), [.125]*4+[.10]*(len(smooth([(0, 0, 0)]*4, 8))-4), c, 'plaster', 12)
        n.tube(np.array([(X, y, g+(T-g)*.70), (X, y, T)]), .105, c, 'plaster', 12)
        n.box((X, y, g-.14), (.10, .50, .07), c, 'plaster', .02)
        n.box((X, y, z-.05), (.34, .56, .16), '#a8a498', 'plaster', .05)
        for k in range(1, 6):
            for q in (-1, 1):
                u = t+q*.0375*k*(5.0/L if L > 5 else 1)*1.25
                if 0 <= u <= 1:
                    for a in (-.34, .34):
                        n.rods([(X, y, T-.10-.12*(5-k))], [(x0+L*u, y+a, f(u)+.07)], .021, cable, 'glow', 5)
        n.ball((X, y, T+.04), .05, '#e8503a', 'glow', 8)
    for u in LIN(.06, .94, 5):
        if min(abs(u-t) for t in two) > .10:
            n.tube(np.array([(x0+L*u, y, z-.3), (x0+L*u, y, f(u)-.05)]), .11, '#b4b0a4', 'plaster', 12)
    n.bake()


def ferris(x, y, z, s=1.0, m=16, a=.1, seed=3, cols=('#b8443a', '#d8a83c', '#4a7a9a', '#5f8f5a', '#c87a9a')):
    """바퀴살이 가는 커다란 관람차. 유리 칸마다 사람이 탄다."""
    n = Net(seed)
    c = np.array((0, 0, 2.55))
    A = LIN(0, 2*pi, 81)
    for q in (-.17, .17):
        for r_, w in ((1.98, .038), (1.62, .024)):
            n.tube(np.stack([r_*np.cos(A), np.full(81, q), 2.55+r_*np.sin(A)], 1), w, '#e4e2da', 'iron', 7, cap=False)
    for i in range(m*2):
        t = a+pi*i/m
        d = np.array((math.cos(t), 0, math.sin(t)))
        e = np.array((math.cos(t+pi/m), 0, math.sin(t+pi/m)))
        for q in (-.17, .17):
            o = np.array((0, q, 0))
            n.rods([c+o*.5], [c+d*1.98+o], .013, '#d0ccc2', 'iron', 4)
            n.rods([c+d*1.98+o], [c+e*1.62+o], .010, '#d0ccc2', 'iron', 4)
        n.rods([c+d*1.98+(0, -.17, 0)], [c+d*1.98+(0, .17, 0)], .016, '#c8c4b8', 'iron', 5)
        n.ball(tuple(c+d*1.98+(0, -.20, 0)), .030, '#ffe2a0', 'glow', 7)
    for i in range(m):
        t = a+2*pi*i/m
        p = c+np.array((math.cos(t), 0, math.sin(t)))*2.0
        k = cols[i % len(cols)]
        n.rods([tuple(p)], [tuple(p-(0, 0, .12))], .014, '#7a7a78', 'iron', 5)
        lathe_(n, [(.02, 0), (.15, -.02), (.175, -.07), (.16, -.09)], k, 'glaze', o=tuple(p-(0, 0, .10)), seg=18, k=10)
        lathe_(n, [(.135, 0), (.150, .10), (.140, .20)], '#a4c0c8', 'glass', o=tuple(p-(0, 0, .40)), seg=18, k=8)
        lathe_(n, [(.0, 0), (.12, .01), (.165, .06), (.165, .12), (.150, .13)], k, 'glaze', o=tuple(p-(0, 0, .52)), seg=18, k=10)
        n.ball(tuple(p+(-.045, -.07, -.30)), .050, '#e4bc98', 'skin', 8)
        n.ball(tuple(p+(-.045, -.06, -.285)), .054, '#3a2c28', 'hair', 8)
    n.rods([(0, -.42, 2.55)], [(0, .42, 2.55)], .10, '#8a8f92', 'iron', 14)
    lathe_(n, [(0, .30), (.24, .28), (.26, .22), (.0, .20)], '#b8443a', 'glaze', seg=30, k=10)
    for q in (-.38, .38):
        for e in (-1, 1):
            n.tube(np.array([(e*1.15, q*1.35, 0), (0, q, 2.58)]), .062, '#e4e2da', 'iron', 9)
        n.rods([(-.66, q*1.16, 1.10)], [(.66, q*1.16, 1.10)], .035, '#d0ccc2', 'iron', 7)
    n.box((0, -.05, .06), (1.35, .78, .06), '#a49a88', 'pave', .02)
    n.box((.95, -.62, .32), (.26, .20, .24), '#b8443a', 'glaze', .02)
    n.box((.95, -.83, .36), (.18, .02, .12), '#a4c0c8', 'glass', .006)
    n.box((.95, -.62, .58), (.32, .26, .03), '#efe8d8', 'glaze', .01)
    put(n.bake(), x, y, z, 0, s)


def vikingride(x, y, z, s=1.0, a=.42, seed=4):
    """높이 올라간 바이킹 놀이배. 아이들이 두 팔을 들고 소리친다."""
    n = Net(seed)
    c = np.array((0, 0, 3.05))
    M_ = np.array(((math.cos(a), 0, -math.sin(a)), (0, 1, 0), (math.sin(a), 0, math.cos(a))))
    w = lambda p: tuple(M_ @ np.array(p, float)+c)
    W = lambda G: (np.asarray(G) @ M_.T)+c
    U, V = np.meshgrid(LIN(-1, 1, 41), LIN(-1, 1, 17), indexing='ij')
    k = np.sqrt(np.clip(1-np.abs(U)**2.6, 0, 1))
    X = 1.75*U
    Y = .46*k*np.sin(V*pi/2)*1.0
    Z = -2.42+.60*np.abs(U)**2.4-.42*k*np.cos(V*pi/2)
    t = shade('#7a4a2c', .78+.42*(np.abs(((V*6) % 1)-.5) > .10)*fuzz(U*14, V*3, 1.2, 4, 3))
    n.grid(W(np.stack([X, Y, Z], -1)), t, 'wood', flip=True)
    n.grid(W(np.stack([X*.985, Y*.93, Z*0-2.46+.60*np.abs(U)**2.4], -1)), '#a8754a', 'wood', flip=False)
    for q in (-1, 1):
        P = [w((1.75*u, q*.47*math.sqrt(max(0, 1-abs(u)**2.6)), -2.40+.60*abs(u)**2.4)) for u in LIN(-1, 1, 41)]
        n.tube(np.array(P), .045, '#c8a03c', 'gold', 8)
        for i in range(9):
            u = -.72+.18*i
            p = np.array(w((1.75*u, q*.50*math.sqrt(1-abs(u)**2.6), -2.62+.60*abs(u)**2.4)))
            n.ball(tuple(p+(0, q*.01, 0)), (.115, .035, .115), ('#a8322a', '#34507a', '#d8d0bc')[i % 3], 'glaze', 14)
            n.ball(tuple(p+(0, q*.045, 0)), .035, '#c8a03c', 'gold', 8)
        n.tube(np.array([w((-1.15, q*.30, -2.36)), w((0, q*.30, 0))]), .036, '#d8d4c8', 'iron', 8)
        n.tube(np.array([w((1.15, q*.30, -2.36)), w((0, q*.30, 0))]), .036, '#d8d4c8', 'iron', 8)
    for e in (-1, 1):                                            # 용머리 뱃머리
        P = smooth([(e*1.66, 0, -2.0), (e*1.98, 0, -1.55), (e*2.00, 0, -1.10), (e*1.80, 0, -.82), (e*2.02, 0, -.72), (e*2.24, 0, -.80)], 6)
        n.tube(np.array([w(p) for p in P]), list(np.interp(LIN(0, 1, len(P)), LIN(0, 1, 6), [.17, .14, .12, .12, .11, .05])), '#8a5432', 'wood', 12)
        n.ball(w((e*1.94, -.10, -.66)), .035, '#f0dc9a', 'glaze', 8)
        for h in (.2, .45, .7):
            p = np.array((e*(2.0+.02), 0, -1.65+h))
            n.ball(w(p-(e*.17, 0, 0)), (.05, .03, .06), '#c8a03c', 'gold', 8)
    r = random.Random(4)
    for i in range(6):                                           # 신난 아이들
        for q in (-1, 1):
            u = -.60+.24*i
            p = np.array((1.75*u, q*.17, -2.42+.60*abs(u)**2.4))
            col = ('#a8382c', '#4a6f94', '#c9a24a', '#5f8a5a', '#b8748a', '#d8d0bc')[(i*2+(q > 0)) % 6]
            n.ball(w(p+(0, 0, .13)), (.105, .085, .15), col, 'cloth', 10)
            n.ball(w(p+(0, 0, .37)), .105, '#e8c09c', 'skin', 12)
            n.ball(w(p+(.01, .025, .40)), .110, ('#2c2426', '#4a3226')[(i+(q > 0)) % 2], 'hair', 12)
            for j in (-1, 1):
                n.rods([w(p+(j*.09, 0, .20))], [w(p+(j*.18, -.02, .54+.05*r.random()))], .030, col, 'cloth', 7)
                n.ball(w(p+(j*.185, -.02, .60)), .036, '#e8c09c', 'skin', 7)
        n.rods([w((1.75*(-.60+.24*i)+.17, -.36, -2.18+.60*abs(-.60+.24*i)**2.4))], [w((1.75*(-.60+.24*i)+.17, .36, -2.18+.60*abs(-.60+.24*i)**2.4))], .022, '#c8a03c', 'gold', 6)
    for q in (-.72, .72):                                        # 받침 기둥
        for e in (-1, 1):
            n.tube(np.array([(e*1.55, q*1.1, 0), (0, q, 3.10)]), .085, '#a8382c', 'iron', 10)
        n.rods([(-.93, q*1.06, 1.25)], [(.93, q*1.06, 1.25)], .045, '#c8a03c', 'gold', 8)
        for u in LIN(.12, .92, 8):
            for e in (-1, 1):
                n.ball((e*1.55*(1-u), q*(1.1-.1*u)-.09, 3.10*u), .032, '#ffe2a0', 'glow', 7)
    n.rods([(0, -.80, 3.05)], [(0, .80, 3.05)], .12, '#8a8f92', 'iron', 14)
    lathe_(n, [(0, 3.62), (.10, 3.52), (.03, 3.40), (.16, 3.30), (.16, 3.16)], '#c8a03c', 'gold', seg=20, k=14)
    n.box((0, 0, .05), (1.85, .98, .05), '#8f8674', 'pave', .02)
    put(n.bake(), x, y, z, 0, s)


def paifang(x, y, z, s=1.0, seed=4):
    """붉은 기둥 넷에 세 겹 지붕을 인 중국식 문."""
    n = Net(seed)
    for X, h in ((-1.95, 1.95), (-.82, 2.75), (.82, 2.75), (1.95, 1.95)):
        n.box((X, 0, .20), (.21, .26, .20), '#a89e8c', 'stone', .04)
        n.box((X, 0, .43), (.17, .21, .04), '#bdb4a2', 'stone', .02)
        n.rods([(X, 0, .45)], [(X, 0, h)], .118, '#a8241c', 'glaze', 18)
        for k in (.55, h-.10):
            n.rods([(X, 0, k)], [(X, 0, k+.06)], .128, '#c8a03c', 'gold', 18)

    def roof(cx, w, h, d=.40, up=.24):
        U, V = np.meshgrid(LIN(-1, 1, 61), LIN(0, 1, 15), indexing='ij')
        for q in (-1, 1):
            k = np.abs(U)**3.2*up
            G = np.stack([cx+(w*(.86+.14*V))*U, q*(.03+d*V), h+.34*(1-V)**1.6+k*(.35+.65*V)], -1)
            t = shade('#3f6a54', .70+.42*(np.cos(U*w*pi/.085) > -.2)+.16*(np.abs(((V*7) % 1)-.5) > .42))
            n.grid(G, t, 'tile', flip=q > 0)
            n.grid(G-np.array((0, 0, .035)), '#a8241c', 'wood', flip=q < 0)
            P = G[:, -1]
            n.tube(P, .030, '#c8a03c', 'gold', 7)
        t = LIN(-1, 1, 41)
        n.tube(np.stack([cx+w*.86*t, 0*t, h+.36+.35*up*np.abs(t)**3.2], 1), .050, '#c8a03c', 'gold', 9)
        for q in (-1, 1):
            n.tube(smooth([(cx+q*w*.86, 0, h+.38+.35*up), (cx+q*w*.95, 0, h+.52+.35*up), (cx+q*w*.86, 0, h+.62+.35*up)], 6), .034, '#c8a03c', 'gold', 7)
        for i in range(int(w*2/.17)):
            X = cx-w*.80+.17*i+.05
            n.box((X, -.13, h-.07), (.045, .10, .06), ('#3f7a8a', '#c8a03c', '#5f8f5a')[i % 3], 'glaze', .012)
    n.box((0, 0, 2.42), (.98, .11, .13), '#a8241c', 'glaze', .02)
    n.box((0, 0, 2.80), (1.02, .13, .10), '#34607a', 'glaze', .02)
    for q in (-1, 1):
        n.box((q*1.40, 0, 1.62), (.60, .10, .12), '#a8241c', 'glaze', .02)
        n.box((q*1.40, 0, 1.96), (.64, .12, .10), '#34607a', 'glaze', .02)
    n.box((0, -.13, 2.42), (.62, .03, .16), '#26343f', 'glaze', .02)
    for i in range(4):
        n.box((-.42+.28*i, -.17, 2.42), (.085, .012, .085), '#e0bc5a', 'gold', .006)
    for k in range(9):                                           # 단청 물결무늬
        n.ball((-.88+.22*k, -.14, 2.80), (.07, .02, .055), ('#c8a03c', '#e4dcc8')[k % 2], 'glaze', 9)
    for q in (-1, 1):
        for k in range(5):
            n.ball((q*1.40-.44+.22*k, -.13, 1.96), (.07, .02, .055), ('#c8a03c', '#e4dcc8')[k % 2], 'glaze', 9)
    roof(0, 1.22, 2.98, .46, .30)
    roof(-1.42, .78, 2.12, .38, .22)
    roof(1.42, .78, 2.12, .38, .22)
    for q in (-1, 1):                                            # 돌사자
        for a, b, c in (((q*2.55, -.25, .32), (.17, .22, .30), 1), ((q*2.55, -.38, .68), (.17, .17, .17), 1), ((q*2.55, -.50, .62), (.10, .09, .08), 1.1), ((q*2.45, -.42, .16), (.06, .07, .16), 1), ((q*2.65, -.42, .16), (.06, .07, .16), 1)):
            n.ball(a, b, shade('#a89e8c', np.float32(c)), 'stone', 14)
        for i in range(12):
            t = 2*pi*i/12
            n.ball((q*2.55+.17*math.cos(t), -.33, .70+.17*math.sin(t)), .055, '#968c7a', 'stone', 8)
        n.box((q*2.55, -.28, .05), (.26, .34, .06), '#8f8674', 'stone', .02)
    put(n.bake(), x, y, z, 0, s)


def toilethouse(x, y, z, s=1.0, seed=3):
    """변기 모양으로 지은 하얀 집. 뒤에 물통이 서 있고 앞에 유리문이 났다."""
    n = Net(seed)
    c = '#e6e2d8'
    A, V = np.meshgrid(LIN(0, 2*pi, 81), LIN(0, 1, 46), indexing='ij')
    prof = np.array([(.92, 0), (.98, .10), (.94, .30), (.98, .60), (1.22, 1.05), (1.55, 1.50), (1.70, 1.80), (1.72, 1.92), (1.66, 2.00)])
    t = LIN(0, 1, len(prof))
    r_ = np.interp(V, t, prof[:, 0])
    h = np.interp(V, t, prof[:, 1])
    lo = 1+.18*np.clip(-np.sin(A), 0, 1)*(.35+.65*V)
    n.grid(G_(r_*.86*np.cos(A), r_*lo*np.sin(A), h), shade(c, .86+.20*fuzz(A*2, h*2, 1.2, 4, 3)), 'glaze', flip=False)
    B_, W = np.meshgrid(LIN(0, 2*pi, 81), LIN(0, 1, 9), indexing='ij')      # 둥근 자리
    rr = 1.70-.46*W
    lo = 1+.18*np.clip(-np.sin(B_), 0, 1)
    n.grid(G_(rr*.86*np.cos(B_), rr*lo*np.sin(B_), 2.02+.12*np.sin(W*pi)), '#f0ece2', 'glaze', flip=False)
    D, W = np.meshgrid(LIN(0, 2*pi, 81), LIN(0, 1, 14), indexing='ij')      # 속의 물
    rr = 1.24*(1-W)
    lo = 1+.18*np.clip(-np.sin(D), 0, 1)
    n.grid(G_(rr*.86*np.cos(D), rr*lo*np.sin(D), 2.0-.42*np.minimum(1, W*4)), shade('#5f9fb4', .85+.3*fuzz(np.cos(D)*rr*3, np.sin(D)*rr*3, 1.4, 3, 3)), 'water', flip=False)
    n.box((0, 1.72, 1.85), (1.22, .36, 1.05), c, 'glaze', .12)               # 물통
    n.box((0, 1.70, 2.96), (1.32, .46, .09), '#f0ece2', 'glaze', .05)
    n.rods([(.62, 1.30, 2.62)], [(.62, 1.20, 2.62)], .07, '#c8ccd0', 'gold', 12)
    n.rods([(.62, 1.20, 2.62)], [(.95, 1.18, 2.52)], .035, '#c8ccd0', 'iron', 8)
    n.box((0, 1.30, 1.0), (.80, .50, 1.0), c, 'glaze', .10)
    for i in range(7):                                                       # 창
        t = -pi/2+(-1.15+.383*i)
        if abs(t+pi/2) > .2:
            q = np.array((1.00*.86*math.cos(t), 1.00*1.16*math.sin(t), .56))
            n.box(tuple(q), (.135, .05, .20), '#5f8494', 'glass', .012, t+pi/2)
    n.box((0, -1.12, .42), (.30, .06, .42), '#5f8494', 'glass', .012)
    n.box((0, -1.16, .42), (.016, .05, .42), '#8a8f92', 'iron', .004)
    n.box((0, -1.20, .88), (.42, .16, .035), '#a8382c', 'glaze', .012)
    for i in range(6):
        n.box((-.95+.38*i, 1.34, 2.05), (.12, .02, .20), '#5f8494', 'glass', .008)
    put(n.bake(), x, y, z, 0, s)


def coilpine(x, y, z, s=1.0, seed=5, turns=1.35, h=2.15, r=1.25, cols=('#3f6a34', '#4f7a3c', '#35592e', '#5f8a46'), bark='#8a5a3c', wide=2.3):
    """용이 똬리를 튼 듯 휘감아 자란 늙은 나무. 넓은 잎 지붕을 편다."""
    from craft import crown, roots
    n = Net(seed)
    R_ = n.r
    m = 46
    t = LIN(0, 1, m)
    a = -pi*.55+2*pi*turns*t
    q = r*(.30+.70*np.sin(pi*np.minimum(1, t*1.05))**.8)*(1-.45*t)
    P = np.stack([q*np.cos(a), .62*q*np.sin(a), .02+h*t**1.15+.10*np.sin(t*15)], 1)
    w = .30*(1-.62*t)+.05
    V = np.array(smooth([tuple(p) for p in P], 4))
    W = np.interp(LIN(0, 1, len(V)), t, w)
    B_, U = np.meshgrid(LIN(0, 2*pi, 25), np.arange(len(V)), indexing='xy')
    d = nrm(np.gradient(V, axis=0))
    e = nrm(np.cross(d, (.1, .2, 1.)))
    f = np.cross(d, e)
    f_ = fuzz(U*.11, B_*2.2, 1.6, 4, 4)
    S_ = W[:, None]*(1+.42*(f_-.5))
    G = V[:, None]+(S_*np.cos(B_))[..., None]*e[:, None]+(S_*np.sin(B_))[..., None]*f[:, None]
    n.grid(G, shade(bark, .55+.75*f_-.22*(np.abs(((U*.16+f_*1.4) % 1)-.5) > .40)), 'wood', flip=True)
    top = V[-1]
    C_ = []
    for i in range(11):                                          # 휘어 뻗은 가지
        g = 2*pi*i/11+R_.uniform(-.2, .2)
        k = V[int(len(V)*R_.uniform(.78, .98))]
        L = wide*R_.uniform(.55, .95)
        E_ = np.array((L*math.cos(g), .62*L*math.sin(g)+.25, h+R_.uniform(.20, .70)))
        M_ = (k+E_)/2+np.array((R_.uniform(-.2, .2), R_.uniform(-.2, .2), R_.uniform(.05, .30)))
        Q = smooth([tuple(k), tuple(M_), tuple(E_)], 8)
        n.tube(np.array(Q), list(LIN(.10, .035, len(Q))), bark, 'wood', 8, bark=.10)
        C_ += [(tuple(E_+(0, 0, .10)), (.58, .42, .20))]+([(tuple(M_+(R_.uniform(-.2, .2), .25, .30)), (.50, .36, .18))] if math.sin(g) > -.2 else [])
    C_.append((tuple(top+(0, 0, .55)), (.75, .55, .26)))
    crown(n, [(*map(float, c), *rr) for c, rr in C_], cols, .060, 230, seed, .8, "leaf", .55, True, .30)
    put(n.bake(), x, y, z, 0, s)


def bookroof(x, y, z, s=1.0, seed=3, wall='#c4ccce', roof='#e0ded4'):
    """펼친 책장처럼 휘어 오른 지붕의 도서관. 유리벽 안에 책장이 보인다."""
    n = Net(seed)
    r = n.r
    W = 2.35
    U = LIN(-1, 1, 61)
    f = lambda u: 1.02+1.15*np.abs(u)**2.1
    for q, d in ((-1, -1.05), (1, 1.05)):                        # 앞뒤 유리벽
        for i in range(24):
            u = -0.97+1.94*(i+.5)/24
            h = float(f(u))-.10
            n.box((W*u, d, h/2), (W/24*.93, .03, h/2), '#6f95a4', 'glass', .008)
            n.box((W*(u+1/24*.97), d-.03 if q < 0 else d+.03, h/2), (.020, .035, h/2), '#e4e2da', 'iron', .004)
            if q < 0:
                for k in range(int(h/.34)):                      # 책장
                    n.box((W*u, d+.16, .20+.34*k), (W/24*.80, .05, .11), ('#a8382c', '#34507a', '#c8a03c', '#4f7a5a', '#8a5a7a')[int(r.integers(5))], 'cloth', .01)
    for q in (-1, 1):
        for i in range(8):
            v = -1.0+2.0*(i+.5)/8
            n.box((q*W*.985, v, float(f(1))/2-.05), (.03, .115, float(f(1))/2-.05), '#6f95a4', 'glass', .008)
    for k, off, c in ((0, 0, roof), (1, .075, '#f0ece0'), (2, .15, roof), (3, .225, '#f0ece0')):   # 책장처럼 겹친 지붕
        e = 1.10-.018*k
        V = LIN(-1, 1, 9)
        A, C_ = np.meshgrid(U*e, V, indexing='ij')
        G = np.stack([W*A, 1.28*C_, f(A)+off+.02*np.abs(A)*k], -1)
        t = shade(c, .92+.12*(np.abs(((A*26) % 1)-.5) < .44))
        n.grid(G+np.array((0, 0, .055)), t, 'plaster', flip=False)
        n.grid(G, mul(c, .8), 'plaster', flip=True)
        for q in (0, -1):
            n.grid(np.stack([G[:, q], G[:, q]+np.array((0, 0, .055))], 1), c, 'plaster', flip=q == 0)
        for q in (0, -1):
            n.grid(np.stack([G[q], G[q]+np.array((0, 0, .055))], 1), c, 'plaster', flip=q == -1)
    n.box((0, -1.22, .40), (.42, .20, .40), '#5f8494', 'glass', .012)
    n.box((0, -1.30, .84), (.62, .34, .04), '#e4e2da', 'plaster', .012)
    n.box((0, 0, .03), (W*1.12, 1.50, .05), '#b8b0a0', 'pave', .02)
    put(n.bake(), x, y, z, 0, s)


def glassvault(x, y, z, s=1.0, seed=3):
    """유리 상자 속에 단단한 돌 상자를 품은 기록관."""
    n = Net(seed)
    n.box((0, 0, .10), (2.10, 1.35, .10), '#b8b0a0', 'pave', .03)
    r = n.r
    for k in range(6):                                           # 속의 돌 상자
        for q, a, b, o in ((0, (-1.45, -.80), (1.45, -.80), (0, -1)), (1, (1.45, -.80), (1.45, .80), (1, 0)), (2, (1.45, .80), (-1.45, .80), (0, 1)), (3, (-1.45, .80), (-1.45, -.80), (-1, 0))):
            course(n, a, b, .20+.27*k, .27, .20, ('#b89a78', '#a88a68', '#c4a888'), .58, o, .008)
    n.box((0, 0, 1.84), (1.42, .78, .04), '#c4a888', 'stone', .01)
    for i in range(5):
        n.box((-1.12+.56*i, -.83, 1.16), (.15, .03, .20), '#f0d89a', 'glow', .008)
    n.box((0, -.84, .52), (.26, .04, .34), '#6a4a34', 'wood', .012)
    H_ = 2.45                                                    # 바깥 유리 상자
    for i in range(12):
        X = -1.95+3.9*i/11
        for Y in (-1.22, 1.22):
            n.box((X, Y, .20+H_/2), (.020, .020, H_/2), '#e4e2da', 'iron', .004)
    for i in range(8):
        Y = -1.22+2.44*i/7
        for X in (-1.95, 1.95):
            n.box((X, Y, .20+H_/2), (.020, .020, H_/2), '#e4e2da', 'iron', .004)
    for h in (.20, .82, 1.44, 2.04, 2.65):
        for Y in (-1.22, 1.22):
            n.box((0, Y, h), (1.97, .022, .020), '#e4e2da', 'iron', .004)
        for X in (-1.95, 1.95):
            n.box((X, 0, h), (.022, 1.24, .020), '#e4e2da', 'iron', .004)
    for i in range(12):
        n.box((-1.95+3.9*i/11, 0, 2.65), (.020, 1.24, .020), '#e4e2da', 'iron', .004)
    for i in range(8):
        n.box((0, -1.22+2.44*i/7, 2.65), (1.97, .020, .020), '#e4e2da', 'iron', .004)
    n.box((0, 1.245, .20+H_/2), (1.95, .006, H_/2), '#8fabb4', 'glass', .002)     # 뒷벽 유리
    n.box((1.965, 0, .20+H_/2), (.006, 1.22, H_/2), '#86a2ac', 'glass', .002)
    for i in range(11):                                          # 군데군데 비치는 유리
        for k in range(4):
            if (i*3+k*5) % 4 == 0:
                n.box((-1.95+3.9*(i+.5)/11, -1.215, .51+.61*k), (.165, .006, .29), '#a8c8d0', 'glass', .002)
    put(n.bake(), x, y, z, 0, s)


def irisglass(x, y, z, s=1.0, seed=4):
    """붓꽃 세 꽃잎처럼 둥글게 벌어진 유리 온실. 가운데에 바오바브나무가 산다."""
    n = Net(seed)
    ms = []
    for i, (a, w, l, h) in enumerate(((pi*.5, 1.05, 1.45, 1.35), (pi*1.18, 1.18, 1.75, 1.60), (pi*1.82, 1.18, 1.75, 1.60))):
        d, e = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        o = d*l*.78
        U, V = np.meshgrid(LIN(0, 2*pi, 49), LIN(0, 1, 15), indexing='ij')
        q = np.cos(V*pi/2)
        G = o+(l*q*np.cos(U))[..., None]*d+(w*q*np.sin(U)*(1-.18*np.cos(U)))[..., None]*e+np.stack([0*U, 0*U, h*np.sin(V*pi/2)**.9], -1)
        n.grid(G, shade('#9cc0c4', .80+.34*fuzz(U*2, V*3, 1.4, i+3, 3)), 'glass', flip=False)
        for j in range(0, 49, 3):
            n.tube(G[j]+nrm(G[j]-o)*.012, .014, '#ece8de', 'iron', 5, cap=False)
        for k in range(0, 13, 3):
            n.tube(G[:, k]+nrm(G[:, k]-o)*.012, .014, '#ece8de', 'iron', 5, cap=False)
        n.tube(G[:, 0], .045, '#c4bcac', 'stone', 8, cap=False)
    lathe_(n, [(.55, 0), (.58, 1.55), (.62, 1.75), (.40, 1.95), (0, 2.05)], '#ece8de', 'plaster', seg=40, k=20)
    n.box((0, -1.62, .36), (.34, .16, .36), '#5f8494', 'glass', .012)
    n.box((0, -1.74, .76), (.48, .24, .035), '#ece8de', 'plaster', .012)
    put(n.bake(), x, y, z, 0, s)


def baobab(x, y, z, s=1.0, seed=4, h=2.5):
    """물통처럼 불룩한 바오바브나무."""
    from craft import crown
    n = Net(seed)
    R_ = n.r
    A, V = np.meshgrid(LIN(0, 2*pi, 61), LIN(0, 1, 40), indexing='ij')
    q = np.interp(V, [0, .08, .30, .55, .80, 1], [.66, .56, .62, .56, .42, .30])*(1+.05*np.sin(A*7+V*3))
    f = fuzz(A*2.5, V*3, 1.6, 4, 4)
    n.grid(G_(q*np.cos(A), q*np.sin(A)*.92, h*V), shade('#a08a72', .62+.62*f-.12*(np.abs(((A*3+f) % 1)-.5) > .42)), 'wood', flip=False)
    C_ = []
    for i in range(13):
        g = 2*pi*i/13+R_.uniform(-.2, .2)
        L = R_.uniform(.65, 1.25)
        P = smooth([(.18*math.cos(g), .18*math.sin(g), h*.94), (L*.55*math.cos(g), L*.5*math.sin(g), h+.18), (L*math.cos(g), L*.85*math.sin(g), h+R_.uniform(.30, .75))], 7)
        n.tube(np.array(P), list(LIN(.12, .025, len(P))), '#98826a', 'wood', 8, bark=.08)
        C_.append(((P[-1][0], P[-1][1], P[-1][2]+.05), (.32, .28, .15)))
    crown(n, [(*map(float, c), *rr) for c, rr in C_], ("#4f7a34", "#5f8a3e", "#6f9a48"), .075, 150, seed, .7, "leaf", .6)
    put(n.bake(), x, y, z, 0, s)


def roofoffice(P, z, s=1.0, h=1.05, w=.55, seed=4):
    """옥상 정원이 구불구불 이어지는 긴 청사."""
    n = Net(seed)
    r = n.r
    P = np.array(smooth([(a, b, 0) for a, b in P], 10))
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m = int(L[-1]/.34)
    Q = np.stack([np.interp(LIN(0, L[-1], m+1), L, P[:, i]) for i in range(2)], 1)
    g = nrm(np.gradient(Q, axis=0))
    o = np.stack([-g[:, 1], g[:, 0]], 1)
    Z = np.array([float(z(a, b)) for a, b in Q])
    H_ = Z.max()+h+.10*np.sin(LIN(0, 1, m+1)*9)
    for i in range(m):
        a, b = Q[i], Q[i+1]
        c = (a+b)/2
        t = math.atan2(b[1]-a[1], b[0]-a[0])
        hh = (H_[i]+H_[i+1])/2-Z[i]
        n.box((c[0], c[1], Z[i]+hh/2-.05), (np.linalg.norm(b-a)/2+.02, w, hh/2+.05), '#d4cdbd', 'plaster', .01, t)
        for q in (-1, 1):
            u = np.array((-math.sin(t), math.cos(t)))*q
            for k in range(3):
                p = c+u*(w+.012)
                n.box((p[0], p[1], Z[i]+.20+.32*k), (.125, .022, .105), '#5f8494' if r.random() < .8 else '#f0d89a', 'glass' if r.random() < .9 else 'glow', .008, t)
            p = c+u*(w+.02)
            n.box((p[0], p[1], Z[i]+hh-.02), (np.linalg.norm(b-a)/2+.02, .05, .05), '#e8e2d4', 'plaster', .012, t)
    for q in (1,):                                               # 풀 지붕과 산책길
        T = LIN(-1, 1, 9)
        G = np.stack([np.stack([Q[:, 0]+o[:, 0]*w*.93*v, Q[:, 1]+o[:, 1]*w*.93*v, H_+.035+.05*(1-v*v)], 1) for v in T], 1)
        n.grid(G, shade('#6f9a48', .70+.55*fuzz(G[..., 0]*3, G[..., 1]*3, 1.4, 4, 4)), 'grass', flip=True)
        G = np.stack([np.stack([Q[:, 0]+o[:, 0]*(w*.22*v+.08*np.sin(np.arange(m+1)*.9)), Q[:, 1]+o[:, 1]*(w*.22*v+.08*np.sin(np.arange(m+1)*.9)), H_+.095], 1) for v in LIN(-1, 1, 5)], 1)
        n.grid(G, '#c8b490', 'soil', flip=True)
    n.bake()
    return lambda t: (float(np.interp(t, LIN(0, 1, m+1), Q[:, 0])), float(np.interp(t, LIN(0, 1, m+1), Q[:, 1])), float(np.interp(t, LIN(0, 1, m+1), H_))+.08)


def geojunggi(x, y, z, s=1.0, rz=0.0, seed=4):
    """도르래로 큰 돌을 드는 거중기. 양쪽에서 얼레를 돌린다."""
    n = Net(seed)
    w = '#8a6240'
    for q in (-.36, .36):
        for e in (-1, 1):
            n.tube(np.array([(e*1.42, q*1.3, 0), (e*.88, q, 3.05)]), .078, w, 'wood', 10)
        n.rods([(-1.12, q*1.14, 1.55)], [(1.12, q*1.14, 1.55)], .055, '#7a5638', 'wood', 9)
        n.box((0, q, 3.10), (1.12, .085, .10), '#9a7048', 'wood', .02)
    for e in (-1, 1):
        n.rods([(e*.88, -.42, 3.10)], [(e*.88, .42, 3.10)], .060, '#7a5638', 'wood', 9)
        n.rods([(e*1.42, -.50, .30)], [(e*1.42, .50, .30)], .055, '#7a5638', 'wood', 9)

    def pulley(X, Z, r=.17, y0=0):
        n.rods([(X, y0-.06, Z)], [(X, y0+.06, Z)], r, '#6a4a30', 'wood', 22)
        for q in (-.07, .07):
            n.rods([(X, y0+q-.012, Z)], [(X, y0+q+.012, Z)], r*1.12, '#a87c50', 'wood', 22)
        n.rods([(X, y0-.14, Z)], [(X, y0+.14, Z)], .035, '#5a5a58', 'iron', 9)
    for X in (-.60, -.20, .20, .60):
        pulley(X, 2.78)
        n.box((X, -.13, 2.92), (.03, .02, .18), '#5a5a58', 'iron', .006)
        n.box((X, .13, 2.92), (.03, .02, .18), '#5a5a58', 'iron', .006)
        pulley(X, 1.95, .15)
    n.box((0, -.15, 1.90), (.82, .03, .09), '#9a7048', 'wood', .014)
    n.box((0, .15, 1.90), (.82, .03, .09), '#9a7048', 'wood', .014)
    rope = '#c8b080'
    for X in (-.60, -.20, .20, .60):
        for q in (-1, 1):
            n.rods([(X+q*.155, 0, 1.95)], [(X+q*.165, 0, 2.78)], .020, rope, 'cloth', 6)
    for e in (-1, 1):                                            # 얼레
        n.tube(np.array(smooth([(e*.76, 0, 2.80), (e*1.18, 0, 1.75), (e*1.42, 0, .98)], 6)), .020, rope, 'cloth', 6)
        n.rods([(e*1.42, -.34, .86)], [(e*1.42, .34, .86)], .14, '#7a5638', 'wood', 16)
        for k in range(8):
            n.rods([(e*1.42, -.27+.075*k, .86)], [(e*1.42, -.27+.075*k+.05, .86)], .165, rope, 'cloth', 16)
        for q in (-.38, .38):
            for j in range(4):
                t = pi*j/2+.4
                n.rods([(e*1.42, q, .86)], [(e*1.42+.36*math.cos(t), q, .86+.36*math.sin(t))], .026, '#9a7048', 'wood', 7)
            n.box((e*1.42, q*.92, .42), (.05, .04, .44), '#7a5638', 'wood', .012)
    f = fuzz(*np.meshgrid(LIN(0, 3, 9), LIN(0, 3, 9)), 1.0, 3, 3)
    n.box((0, 0, .98), (.72, .42, .42), '#b4aa98', 'stone', .05)
    for X in (-.40, .40):
        n.tube(np.array([(X, -.46, .54), (X, -.46, 1.42), (X*.8, 0, 1.84), (X, .46, 1.42), (X, .46, .54), (X, -.46, .54)]), .028, rope, 'cloth', 6)
    put(n.bake(), x, y, z, rz, s)


def gongsimdon(x, y, z, s=1.0, seed=4):
    """돌 위에 벽돌로 높이 쌓은 망루. 총구멍이 줄지어 있고 꼭대기에 누각이 있다."""
    n = Net(seed)
    r = n.r
    g = ('#a89e8c', '#978d7b', '#b8ae9c', '#8a8070')
    for k in range(4):
        w = 1.02-.03*k
        for a, b, o in (((-w, -w), (w, -w), (0, -1)), ((w, -w), (w, w), (1, 0)), ((w, w), (-w, w), (0, 1)), ((-w, w), (-w, -w), (-1, 0))):
            course(n, a, b, .30*k, .30, .3, g, .50, o)
    n.box((0, 0, .60), (.80, .80, .60), '#7a7264', 'stone', .01)
    U, V = np.meshgrid(LIN(-1, 1, 85), LIN(0, 1, 90), indexing='ij')
    c = lin('#6f6a62')
    for d, e in (((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1))):
        w = .90-.12*V
        G = np.stack([d[0]*w+e[0]*U*w, d[1]*w+e[1]*U*w, 1.20+1.95*V], -1)
        row = np.floor(V*22)
        mort = (np.abs(((V*22) % 1)-.5) > .40) | (np.abs(((U*7+row*.5) % 1)-.5) > .455)
        q = fuzz(np.floor(U*7+row*.5)*1.7, row*1.3, 1.0, 3, 1)
        n.grid(G, np.where(mort[..., None], lin('#a89e90'), c*(.72+.55*q)[..., None]), 'plaster', flip=False)
        for i, u in enumerate((-.62, -.21, .21, .62)):
            for h in (1.62, 2.28, 2.86):
                ww = .90-.12*(h-1.2)/1.95
                n.box((d[0]*(ww+.004)+e[0]*u*ww, d[1]*(ww+.004)+e[1]*u*ww, h), (.075, .02, .10), '#26241f', 'stone', .01, math.atan2(e[1], e[0]))
    for d, e in (((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1))):
        for i in range(4):
            u = -.60+.40*i
            n.box((d[0]*.76+e[0]*u, d[1]*.76+e[1]*u, 3.30), (.155, .06, .15), '#6f6a62', 'plaster', .012, math.atan2(e[1], e[0]))
            n.box((d[0]*.76+e[0]*u, d[1]*.76+e[1]*u, 3.47), (.17, .08, .03), '#57534c', 'tile', .01, math.atan2(e[1], e[0]))
    n.box((0, 0, 3.15), (.72, .72, .04), '#8a8070', 'stone', .01)
    ob = n.bake()
    put(ob, x, y, z, 0, s)
    from craft import hall
    from place import wrap
    wrap(lambda: hall(0, 0, 0, .62, .46, .62, 3, (.40, .38, .62, .42, .26), 4, True, False, True, tile='#4a525c'), x, y, z+3.18*s, 0, s)


def wingstadium(x, y, z, s=1.0, seed=4, c='#34609a', wing='#e6e2d8'):
    """새 날개 같은 지붕을 활짝 편 축구장."""
    n = Net(seed)
    r = n.r
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 20), indexing='ij')
    oy = 1.42
    q = 1.25+.72*V
    k = np.floor(V*11)/11
    cc = np.where((np.abs(((A*9/pi) % 1)-.5) > .46)[..., None], lin('#d8d4c8'), shade(c, .72+.35*fuzz(A*20, V*18, 1.0, 3, 1)))
    n.grid(G_(q*1.28*np.cos(A), q*oy*.86*np.sin(A), .12+1.02*k), cc, 'plaster', flip=False)
    B_, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 9), indexing='ij')
    q = 1.98+.10*np.sin(V*pi)
    n.grid(G_(q*1.28*np.cos(B_), q*oy*.86*np.sin(B_), 1.12*V), shade('#c8c0b0', .80+.25*(np.abs(((B_*24/pi) % 1)-.5) < .34)), 'plaster', flip=False)
    U, W = np.meshgrid(LIN(-1, 1, 61), LIN(-1, 1, 41), indexing='ij')
    i_ = np.hypot(U, W)
    g = shade('#4f8f3f', .80+.30*(np.floor((U+1)*6) % 2)+.2*fuzz(U*8, W*8, 1.4, 3, 3))
    n.grid(G_(U*1.56*np.sqrt(1-W*W/2), W*1.50*np.sqrt(1-U*U/2), .13+0*U), g, 'grass', flip=False)
    ln = '#f0eee6'
    for a, b, w, d in ((0, 0, .012, .92), (0, .92, 1.24, .012), (0, -.92, 1.24, .012), (-1.24, 0, .012, .92), (1.24, 0, .012, .92)):
        n.box((a, b, .145), (w, d, .006), ln, 'plaster', .002)
    n.tube(np.array([(.26*math.cos(t), .26*math.sin(t), .15) for t in LIN(0, 2*pi, 31)]), .012, ln, 'plaster', 5, cap=False)
    for q in (-1, 1):
        n.box((q*1.10, .34, .145), (.14, .010, .006), ln, 'plaster', .002)
        n.box((q*1.10, -.34, .145), (.14, .010, .006), ln, 'plaster', .002)
        n.box((q*.96, 0, .145), (.010, .34, .006), ln, 'plaster', .002)
        n.tube(np.array([(q*1.24, -.17, .14), (q*1.24, -.17, .30), (q*1.24, .17, .30), (q*1.24, .17, .14)]), .014, ln, 'iron', 6)
    for q in (-1, 1):                                            # 날개 지붕
        U, V = np.meshgrid(LIN(-1, 1, 61), LIN(0, 1, 15), indexing='ij')
        X = 2.75*U
        Y = q*(1.10+1.12*V-.42*np.abs(U)**1.8)
        Z = 1.72+.75*np.abs(U)**1.7+.30*V-.25*V**2
        G = np.stack([X, Y, Z], -1)
        t = shade(wing, .84+.18*(np.abs(((U*13) % 1)-.5) < .42))
        n.grid(G, t, 'cloth', flip=q > 0)
        n.grid(G-np.array((0, 0, .035)), mul(wing, .75), 'cloth', flip=q < 0)
        for k in (0, -1):
            n.tube(G[:, k], .034, '#f0ece2', 'iron', 7)
        for i in range(0, 61, 5):
            n.tube(G[i]+np.array((0, 0, .02)), .016, '#c8ccd0', 'iron', 5)
        for u in (-.62, -.2, .2, .62):
            k = int(round((u+1)*30))
            p = G[k, -1]
            n.rods([(p[0], q*2.42, 0)], [(p[0]*1.02, q*2.30, 3.05)], .050, '#e6e2d8', 'iron', 9)
            for j in (0, 7, 14):
                n.rods([(p[0]*1.02, q*2.30, 3.0)], [tuple(G[k, j])], .012, '#d8d4c8', 'iron', 4)
    put(n.bake(), x, y, z, 0, s)


def archbridge(x0, x1, y, z, m=7, h=1.05, d=.62, seed=4, cols=('#b0a592', '#9c917e', '#c0b5a2', '#8f8572')):
    """무지개 모양 물길이 줄지어 난 긴 돌다리."""
    n = Net(seed)
    r = n.r
    L = x1-x0
    w = L/m
    R_ = w*.41
    zz = z+h-R_-.17
    for i in range(m):
        c = x0+w*(i+.5)
        for q in (-1, 1):                                        # 홍예돌
            K_ = 11
            for k in range(K_):
                t = pi*(k+.5)/K_
                p = (c+(R_+.085)*math.cos(t), y+q*(d-.05), zz-.12+(R_+.085)*math.sin(t))
                a = (c+R_*math.cos(t), zz-.12+R_*math.sin(t))
                e = np.array((-math.sin(t), math.cos(t)))
                o = np.array((math.cos(t), math.sin(t)))
                u = R_*pi/K_/2*.95
                V = [np.array(a)-e*u, np.array(a)+e*u, np.array(a)+e*u*1.2+o*.17, np.array(a)-e*u*1.2+o*.17]
                Q = [(v[0], y+q*d, v[1]) for v in V]
                P_ = [(v[0], y+q*(d-.16), v[1]) for v in V]
                cc = shade(cols[int(r.integers(4))], np.float32(r.uniform(.85, 1.15)))
                nn = np.array((0, q, 0.))
                n.raw(np.array(Q), np.tile(nn, (4, 1)), [(0, 1, 2), (0, 2, 3)] if q < 0 else [(0, 2, 1), (0, 3, 2)], cc, 'stone')
        T, W = np.meshgrid(LIN(0, pi, 25), LIN(-1, 1, 5), indexing='ij')
        n.grid(G_(c+R_*np.cos(T), y+d*W, zz-.12+R_*np.sin(T)), '#6f6656', 'stone', flip=False)
        n.grid(G_(c+R_*np.cos(T), y+d*W, zz-.12+R_*np.sin(T)), '#6f6656', 'stone', flip=True)
    top = lambda X: z+h+.12*math.sin(pi*(X-x0)/L)
    for q in (-1, 1):                                            # 막돌 벽
        for k in range(5):
            hz = z+.02+k*(h/5)
            X = x0
            while X < x1-.02:
                b = min(r.uniform(.16, .34), x1-X)
                c = X+b/2
                i = min(m-1, int((c-x0)/w))
                dx, dz = c-(x0+w*(i+.5)), hz+h/10-(zz-.12)
                lim = R_+.14
                if not (abs(dx) < lim and (dz < 0 or math.hypot(dx, dz) < lim)):
                    n.box((c, y+q*(d-.07), hz+h/10+(top(c)-z-h)*(k/5)), (b/2-.006, .09, h/10-.005), shade(cols[int(r.integers(4))], np.float32(r.uniform(.8, 1.1))), 'stone', .016)
                X += b
    P = np.array([(x0+L*u, y, top(x0+L*u)) for u in LIN(0, 1, 41)])
    n.grid(np.stack([P+np.array((0, a, 0)) for a in LIN(-d, d, 7)], 1), shade('#b8ad9a', .78+.4*fuzz(*np.meshgrid(LIN(0, 20, 41), LIN(0, 3, 7), indexing='ij'), 1.4, 3, 4)), 'stone', flip=False)
    for q in (-1, 1):
        for i in range(int(L/.40)):
            X = x0+.2+.40*i
            n.box((X, y+q*(d-.05), top(X)+.05), (.19, .10, .055), shade(cols[i % 4], np.float32(1.08)), 'stone', .015)
    n.bake()


def organ(x, y, z, s=1.0, seed=4):
    """은빛 파이프가 하늘로 솟은 커다란 파이프오르간."""
    n = Net(seed)
    w = '#8a5c38'
    n.box((0, .30, .60), (2.05, .42, .60), w, 'wood', .03)
    for i in range(9):
        n.box((-1.76+.44*i, -.13, .60), (.17, .02, .44), '#6f4728', 'wood', .01)
        n.box((-1.76+.44*i, -.15, .60), (.12, .015, .38), '#a87c50', 'wood', .008)
    n.box((0, .28, 1.24), (2.12, .50, .05), '#a87c50', 'wood', .02)
    T = [(-1.62, .36, 2.5), (-.82, .42, 1.9), (0, .46, 3.2), (.82, .42, 1.9), (1.62, .36, 2.5)]
    for c, b, top in T:
        for k in range(7):
            u = (k-3)/3
            h = top*(1-.30*abs(u))*(1.0 if top > 2 else .9+.25*abs(u))
            r_ = b/7*.95
            X, Y = c+u*b*.86, .10-.20*(1-u*u)*(top > 2)
            lathe_(n, [(.02, 0), (r_, .22), (r_, h-.02), (r_*1.06, h), (r_*.8, h)], '#c9ccca', 'iron', o=(X, Y, 1.28), seg=18, k=26, tint=None)
            n.box((X, Y-r_*.96, 1.28+.34), (r_*.42, .012, .045), '#3a3a38', 'iron', .004)
            n.ball((X, Y-r_*.8, 1.28+.27), (r_*.45, .02, .03), '#e4e2da', 'iron', 7)
        for q in (-1, 1):
            n.box((c+q*b*1.08, .22, 1.28+top*.42), (.050, .16, top*.42), w, 'wood', .015)
        n.box((c, .16, 1.28+top*.60), (b*1.12, .035, .035), '#c8a03c', 'gold', .012)
        t = LIN(-1, 1, 25)
        n.tube(np.stack([c+b*1.12*t, 0*t+.24, 1.28+top*(1.02-.22*np.abs(t)**1.6)+.10], 1), .055, '#a87c50', 'wood', 9)
        n.ball((c, .24, 1.28+top*1.02+.22), .085, '#c8a03c', 'gold', 12)
    n.box((0, -.42, .42), (.62, .24, .42), w, 'wood', .02)       # 건반
    for k in range(3):
        n.box((0, -.60+.13*k, .84+.10*k), (.52, .10, .030), '#ece6d8', 'glaze', .006)
        for i in range(17):
            if i % 7 not in (2, 6):
                n.box((-.47+.059*i, -.58+.13*k, .875+.10*k), (.014, .055, .012), '#26221f', 'glaze', .003)
    n.box((0, -.30, 1.26), (.40, .02, .20), '#e8dcc0', 'cloth', .01, 0, .2)
    put(n.bake(), x, y, z, 0, s)


def bigrobot(x, y, z, s=1.0, rz=0.0, c='#c8562f', c2='#d8d4c8', wave=True, seed=4):
    """둥근 몸에 눈이 환한 어린이 로봇. 관절마다 나사와 전선이 보인다."""
    n = Net(seed)
    dk = '#3f474c'
    lathe_(n, [(.30, .92), (.50, 1.00), (.62, 1.25), (.64, 1.55), (.54, 1.86), (.34, 1.98), (.16, 2.02)], c, 'glaze', seg=48, k=40, sq=.82)
    n.tube(np.array([(.625*math.cos(t), .625*.82*math.sin(t), 1.40) for t in LIN(0, 2*pi, 49)]), .026, c2, 'iron', 7, cap=False)
    n.box((0, -.50, 1.52), (.24, .05, .17), dk, 'glaze', .03)
    for i, k in enumerate(('#e8503a', '#f0c04a', '#6fc07a')):
        n.ball((-.13+.13*i, -.555, 1.60), .036, k, 'glow', 9)
    for i in range(4):
        n.box((-.12+.08*i, -.555, 1.46), (.026, .008, .03+.012*(i % 3)), '#8fd0d8', 'glow', .004)
    n.rods([(0, 0, 1.98)], [(0, 0, 2.16)], .10, dk, 'iron', 14)
    n.box((0, 0, 2.52), (.46, .38, .36), c2, 'glaze', .14)       # 머리
    n.box((0, -.37, 2.54), (.37, .04, .23), '#1f2a30', 'glaze', .05)
    for q in (-1, 1):
        n.ball((q*.16, -.41, 2.58), (.075, .02, .090), '#9fe4ea', 'glow', 14)
        n.rods([(q*.44, 0, 2.52)], [(q*.58, 0, 2.52)], .13, c, 'glaze', 16)
        n.rods([(q*.58, 0, 2.52)], [(q*.61, 0, 2.52)], .08, dk, 'iron', 12)
    n.tube(np.array([(-.09+.18*u, -.415, 2.42-.035*math.sin(pi*u)) for u in LIN(0, 1, 11)]), .012, '#9fe4ea', 'glow', 5)
    n.tube(np.array(smooth([(0, 0, 2.86), (.02, .02, 3.05), (0, 0, 3.18)], 5)), .022, dk, 'iron', 7)
    n.ball((0, 0, 3.22), .060, '#f0c04a', 'glow', 12)

    def arm(q, up):
        S_ = np.array((q*.64, 0, 1.74))
        E_ = S_+np.array((q*.36, -.10, .28 if up else -.36))
        H_ = E_+np.array((q*.10, -.18, .50) if up else (q*.02, -.28, -.26))
        n.ball(tuple(S_), .150, dk, 'iron', 14)
        for a, b in ((S_, E_), (E_, H_)):
            d = (b-a)/np.linalg.norm(b-a)
            for k in range(6):
                p = a+(b-a)*(k+.5)/6
                n.rods([tuple(p-d*.030)], [tuple(p+d*.030)], .080, ('#8a9094', '#6f777c')[k % 2], 'iron', 12)
        n.ball(tuple(E_), .115, c, 'glaze', 14)
        n.ball(tuple(H_), .135, c, 'glaze', 14)
        d = nrm(H_-E_)
        sd = nrm(np.cross(d, (0, 1., .1)))
        for j in (-1, 0, 1):
            p = H_+d*.08+sd*.085*j
            n.tube(np.array(smooth([tuple(p), tuple(p+d*.12+sd*.05*j), tuple(p+d*.22+sd*.01*j)], 4)), .035, c2, 'iron', 8)
    arm(-1, wave)
    arm(1, False)
    for q in (-1, 1):                                            # 다리
        n.ball((q*.24, 0, .90), .130, dk, 'iron', 12)
        for k in range(7):
            n.rods([(q*.25, 0, .30+.085*k)], [(q*.25, 0, .355+.085*k)], .100, ('#8a9094', '#6f777c')[k % 2], 'iron', 14)
        n.box((q*.26, -.07, .14), (.19, .29, .14), c, 'glaze', .06)
        n.box((q*.26, -.07, .03), (.20, .31, .035), dk, 'iron', .02)
    put(n.bake(), x, y, z, rz, s)


def gamepad(x, y, z, s=1.0, seed=3, c='#d8d4ca'):
    """커다란 게임 조종기."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 15), indexing='ij')
    X = 1.55*np.sign(np.cos(U))*np.abs(np.cos(U))**.72
    Y = .92*np.sign(np.sin(U))*np.abs(np.sin(U))**.80
    Y = Y-.62*np.clip(np.abs(X)/1.55, 0, 1)**2.4*(np.sin(U) < .2)*np.clip(-np.sin(U)*1.6+.3, 0, 1)
    P = np.sin(V*pi/2)
    h = .22+.30*np.cos(V*pi/2)**.5
    k = 1-.0*V
    n.grid(G_(X*P[::, ::], Y*P, .10+.42*np.cos(V*pi/2)**.42), c, 'glaze', flip=True)
    n.grid(G_(X, Y, .10-.16*V), mul(c, .8), 'glaze', flip=False)
    dk = '#3a4046'
    n.box((-.84, .14, .54), (.26, .085, .045), dk, 'glaze', .02)
    n.box((-.84, .14, .54), (.085, .26, .045), dk, 'glaze', .02)
    for i, k in enumerate(('#c8443a', '#d8a83c', '#4f8f5a', '#3f78a8')):
        t = pi/2*i
        lathe_(n, [(.105, 0), (.105, .06), (.08, .085), (0, .09)], k, 'glaze', o=(.86+.21*math.cos(t), .14+.21*math.sin(t), .50), seg=20, k=10)
    for q in (-1, 1):
        lathe_(n, [(.20, 0), (.21, .03), (.10, .06), (.09, .14), (.17, .19), (.18, .24), (.13, .25), (0, .22)], dk, 'glaze', o=(q*.40, -.24, .47), seg=26, k=22)
    for q in (-.12, .12):
        n.box((q, .24, .54), (.075, .032, .02), dk, 'glaze', .01, .3)
    n.ball((0, .02, .53), (.06, .06, .03), '#8fd0d8', 'glow', 12)
    n.tube(np.array(smooth([(0, .86, .22), (.1, 1.2, .10), (.6, 1.45, .06), (1.2, 1.35, .06)], 7)), .045, dk, 'glaze', 8)
    put(n.bake(), x, y, z, 0, s)


def turntable(x, y, z, s=1.0, seed=3):
    """검은 음반이 도는 커다란 전축."""
    n = Net(seed)
    n.box((0, 0, .22), (1.55, 1.12, .20), '#8a5c38', 'wood', .04)
    n.box((0, 0, .43), (1.50, 1.07, .025), '#3a3f44', 'glaze', .015)
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(.10, 1, 60), indexing='ij')
    g = .55+.55*(np.abs(((V*26) % 1)-.5) > .30)+.75*np.clip(np.cos(2*(A-.9)), 0, 1)**10
    c = np.where((V < .36)[..., None], shade('#b8402f', .9+.15*(np.abs(((V*18) % 1)-.5) > .4)), shade('#2a2a2e', g))
    n.grid(G_(-.30+.98*V*np.cos(A), .98*V*np.sin(A), .50+0*V), c, 'glaze', flip=False)
    n.tube(np.array([(-.30+.98*math.cos(t), .98*math.sin(t), .485) for t in LIN(0, 2*pi, 61)]), .020, '#1f1f22', 'glaze', 7, cap=False)
    n.ball((-.30, 0, .52), (.045, .045, .07), '#d8d4c8', 'iron', 10)
    lathe_(n, [(.17, 0), (.17, .10), (.10, .16), (.09, .30), (0, .32)], '#c8ccd0', 'iron', o=(1.10, .66, .45), seg=22, k=16)
    P = smooth([(1.10, .66, .70), (1.08, .10, .72), (.92, -.40, .66), (.55, -.58, .60)], 7)
    n.tube(np.array(P), .036, '#d8d4c8', 'iron', 9)
    n.box((.50, -.60, .58), (.13, .07, .05), '#3a3f44', 'glaze', .012, .3)
    for i in range(3):
        lathe_(n, [(.09, 0), (.09, .08), (0, .09)], '#c8a03c', 'gold', o=(1.24, -.20-.30*i, .45), seg=16, k=8)
    put(n.bake(), x, y, z, 0, s)


def spiralshelf(x, y, z, s=1.0, seed=4, steps=20):
    """책장을 따라 빙 둘러 오르는 하얀 나선 계단."""
    n = Net(seed)
    r = n.r
    cols = ('#a8382c', '#34507a', '#c8a03c', '#4f7a5a', '#8a5a7a', '#d8cdb0', '#c8743c', '#3f7f88')
    for k in range(7):                                           # 가운데 둥근 책장
        lathe_(n, [(.60, 0), (.64, .02), (.64, .04), (.60, .05)], '#e4d8c0', 'wood', o=(0, 0, .42*k), seg=40, k=8)
        if k == 6:
            break
        for i in range(34):
            t = 2*pi*i/34
            h = r.uniform(.22, .34)
            n.box((.55*math.cos(t), .55*math.sin(t), .42*k+.05+h/2), (.048, .10, h/2), cols[int(r.integers(8))], 'cloth', .008, t+pi/2)
    n.rods([(0, 0, 0)], [(0, 0, 2.6)], .46, '#c4b498', 'wood', 30)
    a0 = -pi*.62
    Pi, Po = [], []
    for i in range(steps):                                       # 계단
        t = a0+2*pi*1.12*i/steps
        h = .12+2.35*i/steps
        c = np.array((1.02*math.cos(t), 1.02*math.sin(t), h))
        n.box(tuple(c), (.36, .175, .035), '#f0ece2', 'plaster', .01, t)
        n.box((1.02*math.cos(t), 1.02*math.sin(t), h-.055), (.34, .15, .025), '#c8a878', 'wood', .008, t)
        for q in (.70, 1.36):
            n.rods([(q*math.cos(t), q*math.sin(t), h)], [(q*math.cos(t), q*math.sin(t), h+.40)], .012, '#c8ccd0', 'iron', 5)
        Pi.append((.70*math.cos(t), .70*math.sin(t), h+.42))
        Po.append((1.36*math.cos(t), 1.36*math.sin(t), h+.42))
    for P in (Pi, Po):
        n.tube(np.array(smooth(P, 3)), .026, '#a87c50', 'wood', 8)
        n.tube(np.array(smooth([(a, b, c-.54) for a, b, c in P], 3)), .055, '#f0ece2', 'plaster', 8)
    put(n.bake(), x, y, z, 0, s)


def budaestew(x, y, z, s=1.0, seed=4):
    """햄과 라면, 김치와 콩이 보글보글 끓는 넓은 냄비."""
    n = Net(seed)
    r = n.r
    n.box((0, .02, .16), (1.62, 1.15, .16), '#5a6064', 'iron', .05)          # 불판
    n.box((0, -1.14, .16), (1.0, .03, .08), '#d8d4c8', 'iron', .01)
    n.rods([(1.18, -1.18, .16)], [(1.18, -1.26, .16)], .11, '#2f3338', 'glaze', 16)
    for i in range(26):
        t = 2*pi*i/26
        n.ball((1.10*math.cos(t), .96*math.sin(t), .36), (.045, .045, .085), '#5a9ae0' if i % 3 else '#f0b45a', 'glow', 8)
    lathe_(n, [(.95, .44), (1.30, .48), (1.46, .72), (1.52, .98), (1.55, 1.0), (1.50, 1.0), (1.42, .80)], '#c9ccca', 'iron', seg=72, k=44)
    for q in (-1, 1):
        n.tube(np.array(smooth([(q*1.52, -.20, .90), (q*1.74, -.12, .96), (q*1.74, .12, .96), (q*1.52, .20, .90)], 5)), .045, '#3a3a3a', 'glaze', 8)
    A, V = np.meshgrid(LIN(0, 2*pi, 73), LIN(0, 1, 24), indexing='ij')
    f = fuzz(np.cos(A)*V*5, np.sin(A)*V*5, 1.4, 5, 4)
    n.grid(G_(1.44*V*np.cos(A), 1.44*V*np.sin(A), .84+.03*f), shade('#c8481f', .60+.85*f), 'glaze', flip=False)

    def spot(R0, R1, a0, a1):
        t, q = r.uniform(a0, a1), r.uniform(R0, R1)
        return np.array((q*math.cos(t), q*math.sin(t)*.98))
    for k in range(46):                                          # 라면
        c = np.array((-.10, .10))+r.normal(size=2)*(.26, .20)
        t = LIN(0, 1, 18)
        a = r.uniform(0, 2*pi)
        P = np.stack([c[0]+(t-.5)*.75*math.cos(a)+.05*np.sin(t*34+k), c[1]+(t-.5)*.75*math.sin(a)+.05*np.cos(t*34+k), .92+.10*np.sin(pi*t)+.05*r.random()+0*t], 1)
        n.tube(P, .024, ('#e8c878', '#dcb868', '#f0d48a')[k % 3], 'glaze', 6)
    for k in range(22):                                          # 햄
        p = spot(.55, 1.22, pi*.75, pi*1.65)
        t = r.uniform(0, pi)
        n.box((p[0], p[1], .93+.03*r.random()), (.17, .115, .045), ('#d8867a', '#c8746a', '#e09a8c')[k % 3], 'glaze', .02, t, r.uniform(-.25, .25))
    for k in range(17):                                          # 소시지
        p = spot(.5, 1.20, -pi*.30, pi*.22)
        t = r.uniform(0, 2*pi)
        n.rods([(p[0], p[1], .90)], [(p[0]+.03*math.cos(t), p[1]+.03*math.sin(t), .985)], .095, '#b04a38', 'glaze', 14)
        n.rods([(p[0]+.03*math.cos(t), p[1]+.03*math.sin(t), .985)], [(p[0]+.032*math.cos(t), p[1]+.032*math.sin(t), .992)], .080, '#d88a74', 'glaze', 14)
    for k in range(15):                                          # 김치와 파
        p = spot(.6, 1.25, pi*.28, pi*.70)
        U, W = np.meshgrid(LIN(-1, 1, 9), LIN(-1, 1, 7), indexing='ij')
        t = r.uniform(0, pi)
        X, Y = .20*U, .11*W
        G = G_(p[0]+X*math.cos(t)-Y*math.sin(t), p[1]+X*math.sin(t)+Y*math.cos(t), .93+.05*np.sin(U*4+k)+.03*W)
        n.grid(G, shade(('#c83a24', '#d8d0a0', '#b83020')[k % 3], .75+.4*fuzz(U*4+k, W*4, 1.4, 3, 3)), 'leaf', flip=False)
        n.grid(G-np.array((0, 0, .008)), '#a82c1c', 'leaf', flip=True)
    for k in range(30):
        p = spot(.2, 1.30, 0, 2*pi)
        t = r.uniform(0, 2*pi)
        n.tube(np.array([(p[0]+.045*math.cos(a), p[1]+.045*math.sin(a), .97+.02*math.sin(t)) for a in LIN(0, 2*pi, 11)]), .012, '#6fa04a', 'leaf', 5, cap=False)
    for k in range(26):
        p = spot(.2, .7, -pi*.75, -pi*.25)
        n.ball((p[0], p[1], .93), (.045, .034, .034), '#c8783c', 'glaze', 8)
    n.box((.42, .62, .97), (.20, .16, .035), '#f0d060', 'glaze', .012, .4)      # 치즈
    n.box((.95, .55, .96), (.18, .12, .06), '#ece6d4', 'glaze', .02, -.3)
    P = smooth([(.55, -.55, .95), (.80, -.95, 1.30), (1.15, -1.45, 1.85)], 6)     # 국자
    n.tube(np.array(P), .045, '#d0d4d4', 'iron', 9)
    lathe_(n, [(.0, -.02), (.16, .02), (.24, .12), (.22, .13), (.0, .04)], '#d0d4d4', 'iron', o=(.48, -.46, .84), seg=24, k=14)
    put(n.bake(), x, y, z, 0, s)


def saltfield(z, cx, cy, w, d, nx=3, ny=2, seed=4, dry=.5):
    """바닷물을 가둔 네모난 소금밭. 마른 칸에는 하얀 소금이 핀다."""
    n = Net(seed)
    r = n.r
    a, b = 2*w/nx, 2*d/ny
    for i in range(nx):
        for j in range(ny):
            X, Y = cx-w+a*(i+.5), cy-d+b*(j+.5)
            h = float(z(X, Y))+.03
            k = (i*2+j*3+seed) % 5/4 < dry
            U, V = np.meshgrid(LIN(-1, 1, 41), LIN(-1, 1, 33), indexing='ij')
            f = fuzz(U*a*2.2+i*7, V*b*2.2+j*5, 1.5, 4, 5)
            c = shade('#7f98a0', .74+.5*f) if not k else None
            if k:
                t = np.clip((f-.38)*4.5, 0, 1)[..., None]
                c = lin('#6f868c')*(1-t)*(.8+.4*f)[..., None]+lin('#eeeae2')*t
            n.grid(G_(X+U*(a/2-.07), Y+V*(b/2-.07), h+.012*f), np.clip(c, 0, 1), 'glaze' if not k else 'snow', flip=False)
    for i in range(nx+1):                                        # 나무 둑
        X = cx-w+a*i
        for j in range(ny*4):
            Y = cy-d+b*(j+.5)/4
            n.box((X, Y, float(z(X, Y))+.06), (.055, b/8*.98, .075), shade('#7a5a40', np.float32(r.uniform(.75, 1.15))), 'wood', .015)
    for j in range(ny+1):
        Y = cy-d+b*j
        for i in range(nx*4):
            X = cx-w+a*(i+.5)/4
            n.box((X, Y, float(z(X, Y))+.065), (a/8*.98, .055, .075), shade('#7a5a40', np.float32(r.uniform(.75, 1.15))), 'wood', .015)
    n.bake()


def saltheap(x, y, z, s=1.0, seed=4, m=420):
    """반짝이는 하얀 소금 산."""
    n = Net(seed)
    r = n.r
    A, V = np.meshgrid(LIN(0, 2*pi, 61), LIN(0, 1, 24), indexing='ij')
    q = V**.85
    f = fuzz(np.cos(A)*V*4, np.sin(A)*V*4, 1.6, 4, 5)
    n.grid(G_(q*np.cos(A)*(1+.08*f), q*np.sin(A)*.85*(1+.08*f), 1.02*(1-V)**.92+.10*(f-.5)*V), shade('#eae6de', .80+.34*f), 'snow', flip=False)
    t, u = r.uniform(0, 2*pi, m), r.uniform(0, 1.12, m)**.6
    for a, b, k in zip(t, u, r.uniform(.012, .034, m)):
        n.box((b*math.cos(a), b*math.sin(a)*.85, max(.01, 1.02*(1-min(1, b))**.92+.015)), (k, k, k), '#f2efe8', 'glass' if k > .028 else 'snow', .004, a*3, a)
    put(n.bake(), x, y, z, 0, s)


def saltwheel(x, y, z, s=1.0, rz=0.0, seed=3):
    """발로 밟아 바닷물을 퍼 올리는 나무 물자새."""
    n = Net(seed)
    c = np.array((0, 0, .98))
    m = 14
    for q in (-.20, .20):
        a = LIN(0, 2*pi, 49)
        n.tube(np.stack([.62*np.cos(a), 0*a+q, .98+.62*np.sin(a)], 1), .032, '#7a5638', 'wood', 7, cap=False)
        for i in range(m//2):
            t = 2*pi*i/(m//2)
            n.rods([tuple(c+(0, q, 0))], [(.92*math.cos(t), q, .98+.92*math.sin(t))], .028, '#8a6240', 'wood', 6)
    for i in range(m):
        t = 2*pi*i/m
        d = np.array((math.cos(t), 0, math.sin(t)))
        e = np.array((-math.sin(t), 0, math.cos(t)))
        P = [c+d*.60+(0, -.26, 0), c+d*.98+(0, -.26, 0), c+d*.98+(0, .26, 0), c+d*.60+(0, .26, 0)]
        n.grid(np.array([[P[0], P[3]], [P[1], P[2]]]), shade('#a87c50', np.full((2, 2), n.r.uniform(.8, 1.15))), 'wood', flip=False)
        n.grid(np.array([[P[0], P[3]], [P[1], P[2]]])-e*.02, '#8a6240', 'wood', flip=True)
    n.rods([(0, -.44, .98)], [(0, .44, .98)], .06, '#5a3d28', 'wood', 10)
    for q in (-.42, .42):
        n.tube(np.array([(-.30, q, 0), (0, q, 1.02)]), .042, '#6a4a30', 'wood', 7)
        n.tube(np.array([(.30, q, 0), (0, q, 1.02)]), .042, '#6a4a30', 'wood', 7)
    put(n.bake(), x, y, z, rz, s)


def tidegates(x0, x1, y, z, m=6, h=1.5, seed=4):
    """바닷물이 드나들며 전기를 만드는 조력발전소의 수문들."""
    n = Net(seed)
    w = (x1-x0)/m
    n.box(((x0+x1)/2, y+.55, z+h/2-.2), ((x1-x0)/2, .30, h/2+.2), '#a8a498', 'plaster', .02)
    n.box(((x0+x1)/2, y+.10, z+h+.06), ((x1-x0)/2+.05, .80, .07), '#c4c0b4', 'plaster', .02)
    n.box(((x0+x1)/2, y+.05, z+h+.14), ((x1-x0)/2, .42, .012), '#4a4e54', 'pave', .004)
    for i in range(int((x1-x0)/.42)):
        n.box((x0+.2+.42*i, y+.05, z+h+.155), (.09, .012, .004), '#f0ead8', 'plaster', .002)
    for q in (-.66, .84):
        for i in range(int((x1-x0)/.22)+1):
            n.rods([(x0+.22*i, y+q, z+h+.12)], [(x0+.22*i, y+q, z+h+.38)], .012, '#e4e2da', 'iron', 4)
        n.rods([(x0, y+q, z+h+.38)], [(x1, y+q, z+h+.38)], .018, '#e4e2da', 'iron', 6)
    for i in range(m+1):
        X = x0+w*i
        n.box((X, y-.10, z+h/2-.2), (.12, .52, h/2+.24), '#b8b4a8', 'plaster', .03)
        n.box((X, y-.10, z+h+.34), (.15, .20, .22), ('#3f78a8', '#d8d4c8')[i % 2], 'glaze', .03)
    for i in range(m):
        X = x0+w*(i+.5)
        n.box((X, y+.22, z+h*.70), (w/2-.12, .04, h*.30), '#3f6f94', 'glaze', .012)
        for k in range(3):
            n.box((X, y+.17, z+h*.52+.22*k), (w/2-.13, .02, .022), '#7fa8c0', 'iron', .006)
        U, V = np.meshgrid(LIN(-1, 1, 15), LIN(0, 1, 26), indexing='ij')      # 쏟아지는 물
        f = fuzz(U*4+i*3, V*3, 1.6, 4, 4)
        Y = y+.16-.95*V**.8
        Z = z+h*.40*(1-V**1.7)+.05*f
        n.grid(G_(X+U*(w/2-.13)*(1+.12*V), Y, Z), np.clip(lin('#4f94a8')*(1-(.35+.6*V)*f)[..., None]*1.1+lin('#f0f4f2')*((.35+.65*V)*f)[..., None], 0, 1), 'water', flip=True)
        for k in range(26):
            n.ball((X+n.r.uniform(-1, 1)*w*.45, y-.80-.45*n.r.random(), z+.04+.13*n.r.random()), n.r.uniform(.03, .09), '#eef2f0', 'snow', 7)
    n.bake()


def mooneye(x, y, z, s=1.0, h=4.2, seed=3):
    """가는 기둥 위에 둥근 전망대를 얹은 탑."""
    n = Net(seed)
    lathe_(n, [(.62, 0), (.40, .14), (.30, .50), (.25, h*.60), (.28, h*.80), (.62, h*.88), (.98, h*.93)], '#dcd8ce', 'plaster', seg=40, k=40)
    lathe_(n, [(.98, h*.93), (1.04, h*.96), (1.00, h*1.05), (.90, h*1.10)], '#5f8fa4', 'glass', seg=48, k=14)
    for i in range(24):
        t = 2*pi*i/24
        n.tube(np.array([(1.0*math.cos(t), 1.0*math.sin(t), h*.93), (1.055*math.cos(t), 1.055*math.sin(t), h*.96), (.92*math.cos(t), .92*math.sin(t), h*1.10)]), .016, '#e8e4da', 'iron', 5)
    lathe_(n, [(.94, h*1.095), (.96, h*1.12), (.60, h*1.17), (.12, h*1.19), (.03, h*1.34), (0, h*1.35)], '#e4e0d6', 'plaster', seg=48, k=20)
    n.ball((0, 0, h*1.36), .05, '#e8503a', 'glow', 8)
    put(n.bake(), x, y, z, 0, s)


def walrus(x, y, z, s=1.0, rz=0.0, c='#8a5f48'):
    """긴 엄니와 뻣뻣한 수염이 난 커다란 바다코끼리."""
    from fauna import finish, bend, squash
    d = mul(c, .72)
    L = [(squash(bend([(.95, .55, .20), (.62, .30, .42), (.18, .05, .60), (-.12, -.12, .92), (-.16, -.22, 1.20)], [.16, .36, .50, .42, .30], 9), 1.0), c, .02, 'skin'),
         (E((-.17, -.28, 1.38), (.265, .255, .245)), c, .05, 'skin'), (E((-.25, -.48, 1.27), (.135, .11, .115)), '#b08a70', .02, 'skin'), (E((-.07, -.49, 1.27), (.135, .11, .115)), '#b08a70', .02, 'skin'), (E((-.16, -.54, 1.36), (.055, .045, .035)), '#3a2a26', .01, 'skin')]
    for q in (-1, 1):
        L += [(bend([(-.16+q*.105, -.52, 1.24), (-.16+q*.135, -.66, .98), (-.16+q*.12, -.70, .62)], [.052, .046, .014], 6), '#ece2c8', .006, 'glaze'),
              (bend([(-.14+q*.34, -.16, .62), (-.14+q*.54, -.38, .30), (-.14+q*.66, -.56, .07)], [.15, .12, .08], 6), d, .03, 'skin'), (E((-.14+q*.70, -.66, .045), (.17, .20, .040)), d, .02, 'skin'),
              (E((.98+q*.13, .72+.06*q, .10), (.11, .26, .045)), d, .02, 'skin')]
    D_ = [(E((-.16+q*.13, -.505, 1.45), (.026, .018, .026)), '#1f1816', .004, None) for q in (-1, 1)]
    finish(L, D_, x, y, z, s, rz)
    n = Net(5)
    for q in (-1, 1):
        for i in range(16):
            a = n.r.uniform(-.09, .09)
            b = n.r.uniform(-.07, .05)
            n.tube(np.array([(-.16+q*.09+a, -.565, 1.26+b), (-.16+q*.11+a*1.9, -.66, 1.21+b*1.4)]), [.008, .004], '#e4d8b8', 'hair', 4)
    put(n.bake(), x, y, z, rz, s)


def lion(x, y, z, s=1.0, rz=0.0):
    """갈기가 풍성한 수사자가 앉아 있다."""
    from fauna import sitting
    sitting(dict(c='#c89a58', belly='#e0c494', skull=(.195, .195, .180), muzzle=(.075, .090, .070), dip=.34, ear=('round', .055), er=.024, iris='#9a6a2a', tail=('long', 0), cheek='#e0c494', bulk=1.22, nose='#5a3a30', mane=('#7a4a24', '#8a5a2c', '#6a3c1e')), x, y, z, s, rz)


def buddhahead(x, y, z, s=1.0, seed=4, c='#c89a4a'):
    """돌무더기 위에 놓인 커다란 부처님 머리."""
    from figures import buddha
    n = Net(seed)
    r = n.r
    for i in range(150):
        a, u = r.uniform(0, 2*pi), r.uniform(.2, 1)
        q = 1.7*u
        n.ball((q*math.cos(a), q*.8*math.sin(a), .62*(1-u)**.8*r.uniform(.6, 1.1)+.06), (r.uniform(.14, .30), r.uniform(.12, .24), r.uniform(.08, .16)), ('#8f8674', '#a09684', '#7d7464')[i % 3], 'stone', 10)
    put(n.bake(), x, y, z, 0, s)
    n = Net(seed+1)
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 70), indexing='ij')
    R_ = np.interp(V, [0, .08, .22, .40, .55, .72, .88, 1], [.52, .62, .82, .93, .95, .86, .52, .02])
    H_ = np.interp(V, [0, .08, .22, .40, .55, .72, .88, 1], [.40, .48, .72, 1.18, 1.62, 2.10, 2.46, 2.58])
    X, Y = R_*np.cos(A)*.94, R_*np.sin(A)*.98
    f = np.clip(-np.sin(A), 0, 1)
    X0 = X
    nose = np.exp(-(X0/.13)**2)*np.exp(-((H_-1.30)/.26)**2)*.20*f+np.exp(-(X0/.17)**2)*np.exp(-((H_-1.14)/.09)**2)*.10*f
    lip = (np.exp(-(X0/.24)**2)*np.exp(-((H_-.92)/.055)**2)+.8*np.exp(-(X0/.18)**2)*np.exp(-((H_-.80)/.055)**2))*.075*f
    eye = sum(np.exp(-((X0-q*.34)/.22)**2)*np.exp(-((H_-1.42)/.085)**2) for q in (-1, 1))*.075*f
    soc = sum(np.exp(-((X0-q*.33)/.26)**2)*np.exp(-((H_-1.56)/.10)**2) for q in (-1, 1))*.055*f
    chin = np.exp(-(X0/.25)**2)*np.exp(-((H_-.62)/.11)**2)*.06*f
    Y = Y-nose-lip-eye-chin+soc
    cc = shade(c, .80+.28*fuzz(X*3+3, H_*3, 1.4, 4, 4))
    slit = sum((np.abs(X0-q*.34) < .20)*np.exp(-((H_-(1.385+.05*((X0-q*.34)/.2)**2))/.014)**2) for q in (-1, 1))*(f > .1)
    brow = sum(np.exp(-((H_-(1.68-.10*((X0-q*.30)/.26)**2))/.020)**2)*(np.abs(X0-q*.30) < .28) for q in (-1, 1))*(f > .1)
    mouth = np.exp(-((H_-(.862+.05*(X0/.24)**2))/.012)**2)*(np.abs(X0) < .26)*(f > .1)
    cc = cc*(1-.72*np.clip(slit+.7*brow+mouth, 0, 1))[..., None]
    n.grid(G_(X, Y, H_), np.clip(cc, 0, 1), 'gold', flip=False)
    for i in range(430):                                         # 나발
        u = i/430
        t = i*2.39996
        v = .60+.40*u
        q = float(np.interp(v, [0, .08, .22, .40, .55, .72, .88, 1], [.52, .62, .82, .93, .95, .86, .52, .02]))
        h = float(np.interp(v, [0, .08, .22, .40, .55, .72, .88, 1], [.40, .48, .72, 1.18, 1.62, 2.10, 2.46, 2.58]))
        if -math.sin(t) > .10 and h < 2.10-.22*(q*math.cos(t))**2:
            continue
        n.ball((q*math.cos(t)*.95, q*math.sin(t)*.99, h), .062, '#5a4632', 'bronze', 8)
    n.ball((0, 0, 2.60), (.27, .27, .22), '#5a4632', 'bronze', 16)
    for q in (-1, 1):
        n.tube(np.array(smooth([(q*.90, -.05, 1.66), (q*1.02, -.02, 1.45), (q*.98, -.05, 1.05), (q*.90, -.10, .72)], 6)), list(LIN(.10, .085, len(smooth([(0, 0, 0)]*4, 6)))), c, 'gold', 10)
    n.ball((0, -.97, 1.84), .045, '#e8d8a0', 'glow', 8)
    from mathutils import Matrix
    ob = n.bake()
    ob.matrix_world = Matrix.Translation((x, y-.12*s, z+.20*s)) @ Matrix.Rotation(-.52, 4, 'X') @ Matrix.Scale(s, 4)


# ------------------------------------------------------------------ 글자, 하늘 재는 기구, 놋그릇, 줄타기
_FONT = {}


def _glyph(t, font='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'):
    """글자를 점 그림으로 그려 테두리를 뽑는다. (가로 -1~1, 세로 -1~1)"""
    import cv2
    from PIL import Image, ImageDraw, ImageFont
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    if t in _FONT:
        return _FONT[t]
    N_ = 400
    im = Image.new('L', (N_, N_), 0)
    f = ImageFont.truetype(font, 300, index=1)
    b = f.getbbox(t)
    ImageDraw.Draw(im).text((N_/2-(b[0]+b[2])/2, N_/2-(b[1]+b[3])/2), t, fill=255, font=f)
    cs, hi = cv2.findContours((np.array(im) > 128).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    P = []
    k = max(b[2]-b[0], b[3]-b[1])/2
    for i, c in enumerate(cs):
        if hi[0][i][3] >= 0 or len(c) < 8:
            continue
        g = lambda q: ((q[:, 0]-N_/2)/k, -(q[:, 1]-N_/2)/k)
        holes = [np.stack(g(cs[j][:, 0].astype(float)), 1) for j in range(len(cs)) if hi[0][j][3] == i and len(cs[j]) > 8]
        P.append(Polygon(np.stack(g(c[:, 0].astype(float)), 1), holes).simplify(.012).buffer(0))
    _FONT[t] = P
    return P


def jamo(x, y, z, t, s=1.0, c='#c8a03c', kind='gold', rz=0.0, d=.22, lean=0.0, seed=3):
    """세워 놓은 큰 글자. 모서리를 둥글렸다. 바닥에 닿게 놓는다."""
    from shapely.ops import triangulate
    from shapely.geometry import Point
    n = Net(seed)
    lo = min(p.bounds[1] for p in _glyph(t))
    for p in _glyph(t):
        for g in (p.geoms if hasattr(p, 'geoms') else [p]):
            e = .045
            q = g.buffer(-e)
            q = [w for w in (q.geoms if hasattr(q, 'geoms') else [q]) if w.area > 1e-4]
            for w in q:
                V, F = [], []
                for tr in triangulate(w.simplify(.006)):
                    if w.contains(Point(tr.centroid)):
                        k = len(V)
                        cc = list(tr.exterior.coords)[:3]
                        if (cc[1][0]-cc[0][0])*(cc[2][1]-cc[0][1])-(cc[1][1]-cc[0][1])*(cc[2][0]-cc[0][0]) < 0:
                            cc = cc[::-1]
                        V += cc
                        F.append((k, k+1, k+2))
                if V:
                    V = np.array(V)
                    for q_, fl in ((-1, F), (1, [(a, c_, b) for a, b, c_ in F])):
                        n.raw(np.stack([V[:, 0], np.full(len(V), q_*(d+e)), V[:, 1]-lo], 1), np.tile((0, q_, 0.), (len(V), 1)), fl, c, kind)
            for R_ in [g.exterior]+list(g.interiors):
                C_ = np.array(R_.coords)
                L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))])
                m = max(12, int(L[-1]/.05))
                Q = np.stack([np.interp(LIN(0, L[-1], m), L, C_[:, i]) for i in (0, 1)], 1)
                T = np.gradient(Q, axis=0)
                T[0] = T[-1] = (Q[1]-Q[-2])/2
                N_ = nrm(np.stack([T[:, 1], -T[:, 0]], 1))
                if g.contains(Point(Q[3]+N_[3]*.01)):
                    N_ = -N_
                rows, nn = [], []
                for a, yy in ((pi/2, -1), (pi/4, -1), (0, -1), (0, 1), (pi/4, 1), (pi/2, 1)):
                    o = Q-N_*(e*(1-math.cos(a)))
                    rows.append(np.stack([o[:, 0], np.full(m, yy*(d+e*math.sin(a))), o[:, 1]-lo], 1))
                    nn.append(np.stack([N_[:, 0]*math.cos(a), np.full(m, yy*math.sin(a)), N_[:, 1]*math.cos(a)], 1))
                G, M_ = np.stack(rows, 0), np.stack(nn, 0)
                i = np.arange(6*m).reshape(6, m)
                a, b, c_, d_ = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
                F = np.concatenate([np.stack([a, b, c_], 1), np.stack([a, c_, d_], 1)])
                fn = np.cross(G.reshape(-1, 3)[F[:, 1]]-G.reshape(-1, 3)[F[:, 0]], G.reshape(-1, 3)[F[:, 2]]-G.reshape(-1, 3)[F[:, 0]])
                if (fn*M_.reshape(-1, 3)[F[:, 0]]).sum() < 0:
                    F = F[:, ::-1]
                f_ = fuzz(G[..., 0]*3, G[..., 2]*3, 1.4, 4, 3)
                n.raw(G, M_, F, shade(c, .82+.32*f_).reshape(-1, 3), kind)
    ob = n.bake()
    from mathutils import Matrix
    ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(-lean, 4, 'X') @ Matrix.Scale(s, 4)
    return ob


def armillary(x, y, z, s=1.0, seed=3, c='#a87a3c'):
    """별의 움직임을 재던 혼천의. 용 네 마리가 둥근 고리들을 받친다."""
    n = Net(seed)
    k = 'bronze'
    lathe_(n, [(1.02, 0), (1.05, .10), (.92, .16), (.90, .24)], '#8a5c38', 'wood', seg=48, k=12)
    o = np.array((0, 0, 1.62))
    a = LIN(0, 2*pi, 81)

    def hoop(r, w, rx, ry, rz_, cc=c, flat=.05):
        U = np.stack([r*np.cos(a), r*np.sin(a), 0*a], 1)
        for A, i, j in ((rx, 1, 2), (ry, 2, 0), (rz_, 0, 1)):
            q = U.copy()
            q[:, i] = U[:, i]*math.cos(A)-U[:, j]*math.sin(A)
            q[:, j] = U[:, i]*math.sin(A)+U[:, j]*math.cos(A)
            U = q
        n.tube(U+o, w, cc, k, 9, cap=False)
        return U+o
    P = hoop(1.05, .050, 0, 0, 0)
    hoop(1.05, .050, pi/2, 0, 0)
    hoop(1.05, .042, 0, pi/2, 0)
    hoop(.86, .034, .62, 0, 0, '#c89a4a')
    hoop(.86, .034, .62, .42, 0, '#c89a4a')
    hoop(.70, .028, pi/2, .5, 0, '#c89a4a')
    hoop(.70, .028, pi/2, .5, pi/2, '#c89a4a')
    for i in range(24):
        t = 2*pi*i/24
        n.ball((1.05*math.cos(t), 1.05*math.sin(t), 1.67), .030, '#e0c070', 'gold', 7)
    n.rods([(.35, 0, .95)], [(-.35, 0, 2.29)], .030, c, k, 8)
    n.ball(tuple(o), .20, '#d8a83c', 'gold', 20)
    for i in range(4):                                           # 용 다리
        t = pi/4+pi/2*i
        u = lambda r, h: (r*math.cos(t), r*math.sin(t), h)
        Q = smooth([u(.82, .22), u(1.08, .55), u(.82, .95), u(1.02, 1.32), u(1.12, 1.60)], 7)
        n.tube(np.array(Q), list(np.interp(LIN(0, 1, len(Q)), LIN(0, 1, 5), [.115, .120, .100, .085, .060])), c, k, 11, bark=.12)
        n.ball(u(1.16, 1.62), (.12, .12, .10), c, k, 10)
        for e in (-1, 1):
            q = np.array(u(1.16, 1.68))+np.array((-math.sin(t), math.cos(t), 0))*e*.06
            n.tube(np.array([q, q+np.array((0, 0, .12))]), [.022, .006], '#c89a4a', k, 5)
        for h in LIN(.35, 1.4, 9):
            i_ = int((h-.22)/1.38*(len(Q)-1))
            n.ball(tuple(np.array(Q[i_])+np.array((math.cos(t), math.sin(t), 0))*.10), .036, '#c89a4a', k, 6)
    put(n.bake(), x, y, z, 0, s)


def angbuilgu(x, y, z, s=1.0, seed=3):
    """하늘을 우러르는 가마솥 모양 해시계. 뾰족한 바늘 그림자로 때를 안다."""
    n = Net(seed)
    c, k = '#7a6238', 'bronze'
    lathe_(n, [(.02, .32), (.45, .36), (.82, .58), (1.05, .95), (1.10, 1.22)], c, k, seg=64, k=30)
    lathe_(n, [(1.10, 1.22), (1.28, 1.22), (1.30, 1.28), (1.28, 1.32), (.98, 1.32)], '#8f7444', k, seg=64, k=16)
    A, V = np.meshgrid(LIN(0, 2*pi, 73), LIN(0, 1, 24), indexing='ij')
    h = 1.30-.86*np.cos(V*pi/2)
    r_ = .98*np.sin(V*pi/2)
    g = .62+.35*(np.abs(((A*14/pi) % 1)-.5) > .42)+.35*(np.abs(((V*7) % 1)-.5) > .42)
    n.grid(G_(r_*np.cos(A), r_*np.sin(A), h), shade('#4a4234', g*1.1), k, flip=True)
    for i in range(24):
        t = 2*pi*i/24
        n.box((1.13*math.cos(t), 1.13*math.sin(t), 1.325), (.012, .06, .006), '#e0c070', 'gold', .002, t-pi/2)
    n.tube(np.array([(0, .92, .92), (0, .35, 1.12), (0, .02, 1.26)]), [.05, .035, .006], '#e0c070', 'gold', 8)
    for i in range(4):
        t = pi/4+pi/2*i
        P = smooth([(.70*math.cos(t), .70*math.sin(t), .55), (1.02*math.cos(t), 1.02*math.sin(t), .50), (.95*math.cos(t), .95*math.sin(t), .22), (1.08*math.cos(t), 1.08*math.sin(t), .03)], 6)
        n.tube(np.array(P), list(np.interp(LIN(0, 1, len(P)), [0, .3, .7, 1], [.10, .13, .09, .12])), c, k, 10)
    for q in (0, pi/2):
        n.box((0, 0, .06), (1.10, .10, .06), '#8f7444', k, .02, q+pi/4)
    put(n.bake(), x, y, z, 0, s)


def brassware(x, y, z, s=1.0, seed=3, parts=(0, 1, 2)):
    """반짝이는 놋그릇: 밥그릇과 뚜껑, 대접, 수저."""
    n = Net(seed)
    c = '#d8a83c'
    if 0 in parts:
        lathe_(n, [(.30, 0), (.34, .05), (.52, .16), (.68, .44), (.70, .72), (.72, .74)], c, 'gold', seg=60, k=34)
        lathe_(n, [(.76, .73), (.77, .78), (.62, .92), (.30, 1.02), (.10, 1.05), (.10, 1.12), (.20, 1.16), (.20, 1.20), (0, 1.22)], c, 'gold', seg=60, k=34)
    if 1 in parts:
        lathe_(n, [(.24, 0), (.27, .05), (.50, .14), (.66, .36), (.70, .44), (.66, .43), (.46, .20), (0, .13)], c, 'gold', o=(1.25, -.35, 0), seg=54, k=40)
    if 2 in parts:
        n.tube(np.array([(-1.05, -.95, .06), (-1.05, .30, .09)]), [.040, .030], c, 'gold', 8)
        n.ball((-1.05, -1.08, .07), (.16, .20, .045), c, 'gold', 16)
        for q in (0, .11):
            n.tube(np.array([(-1.38-q, -1.15, .05), (-1.38-q, .30, .07)]), [.022, .034], c, 'gold', 7)
    put(n.bake(), x, y, z, 0, s)


def ropewalk(x0, x1, y, z, h=2.1, seed=3):
    """양쪽 버팀목에 팽팽히 맨 줄. 줄광대는 따로 세운다."""
    n = Net(seed)
    for q, X in ((-1, x0), (1, x1)):
        for e in (-1, 1):
            n.tube(np.array([(X+q*.10, y+e*.62, z), (X, y-e*.08, z+h+.22)]), .058, '#8a6240', 'wood', 9)
        n.tube(np.array([(X+q*.02, y, z+h), (X+q*1.0, y, z+.05)]), .030, '#c8b080', 'cloth', 7)
        n.box((X+q*1.0, y, z+.08), (.05, .05, .14), '#6a4a30', 'wood', .012)
        n.tube(np.array([(X-.08, y, z+h-.02), (X+.08, y, z+h-.02)]), .075, '#c8b080', 'cloth', 10)
    P = np.array([(x0+(x1-x0)*u, y, z+h-.10*math.sin(pi*u)) for u in LIN(0, 1, 31)])
    n.tube(P, .034, '#d8c090', 'cloth', 8)
    n.bake()
    return z+h-.08


def wafer(x, y, z, s=1.0, tilt_=1.05, seed=3):
    """무지갯빛이 도는 둥근 반도체 판."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 50), indexing='ij')
    X, Y = V*np.cos(U), V*np.sin(U)
    t = X*.55+Y*.75
    w = np.stack([.5+.45*np.sin(5.2*t+0), .5+.45*np.sin(5.2*t+2.1), .55+.42*np.sin(5.2*t+4.2)], -1)
    l = (np.abs(((X*6.5) % 1)-.5) > .43) | (np.abs(((Y*6.5) % 1)-.5) > .43)
    b = lin('#8f9ab0')*.55+w*.42
    c = np.where((V > .955)[..., None], lin('#b8bcc0'), np.where(l[..., None], b*.55, b))
    n.grid(G_(X, Y, .03+0*X), np.clip(c, 0, 1), 'iron', flip=False)
    n.grid(G_(X, Y, -.03+0*X), '#8a9094', 'iron', flip=True)
    n.tube(np.array([(math.cos(t), math.sin(t), 0) for t in LIN(0, 2*pi, 81)]), .032, '#d0d4d4', 'iron', 7, cap=False)
    ob = n.bake()
    from mathutils import Matrix
    ob.matrix_world = Matrix.Translation((x, y, z+s*math.sin(tilt_))) @ Matrix.Rotation(tilt_, 4, 'X') @ Matrix.Scale(s, 4)


def microchip(x, y, z, s=1.0, seed=3, c='#23282c'):
    """금빛 다리가 난 반도체 칩."""
    n = Net(seed)
    n.box((0, 0, .02), (1.75, 1.45, .035), '#2f6a4a', 'glaze', .02)
    for i in range(34):
        X, Y = n.r.uniform(-1.65, 1.65), n.r.uniform(-1.35, 1.35)
        if abs(X) > 1.02 or abs(Y) > 1.02:
            n.box((X, Y, .06), (.05, .03, .03), ('#c8a03c', '#d8d4c8', '#3a3f44')[i % 3], 'gold' if i % 3 == 0 else 'glaze', .008)
    n.box((0, 0, .22), (.82, .82, .12), c, 'glaze', .05)
    n.box((0, 0, .345), (.52, .52, .012), '#c4c8c8', 'iron', .01)
    n.ball((-.66, -.66, .345), (.06, .06, .008), '#d8d4c8', 'glaze', 10)
    for i in range(9):
        u = -.68+.17*i
        for a, b, w, d, r_ in ((u, -.90, .05, .12, 0), (u, .90, .05, .12, 0), (-.90, u, .12, .05, 0), (.90, u, .12, .05, 0)):
            n.box((a, b, .18), (w, d, .025), '#d8b45a', 'gold', .008)
            n.box((a+(.09 if a > .85 else -.09 if a < -.85 else 0), b+(.09 if b > .85 else -.09 if b < -.85 else 0), .10), (.05, .05, .07), '#d8b45a', 'gold', .008)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 강과 성, 탈것, 무덤
def pillowlava(x, y, z, w=3.2, d=1.0, h=2.3, seed=5, s=1.0):
    """물속에서 굳어 베개처럼 둥글둥글한 용암 벽. 단면마다 부챗살 금이 있다."""
    n = Net(seed)
    r = n.r
    n.box((0, d*.5, h*.45), (w*.94, d*.42, h*.45), '#3a3634', 'stone', .05)
    rows = 5
    for k in range(rows):
        X = -w+r.uniform(0, .2)
        hh = h/rows
        while X < w:
            b = r.uniform(.30, .52)
            Z = hh*(k+.5)+r.uniform(-.05, .05)
            Y = -.05+.10*k+r.uniform(-.08, .08)
            A, V = np.meshgrid(LIN(0, 2*pi, 45), LIN(0, 1, 18), indexing='ij')
            f = fuzz(np.cos(A)*2+k*5+X, np.sin(A)*2+V*2, 1.5, 4, 3)
            q = np.sin(V*pi/2)*(1+.12*(f-.5))
            G = G_(X+b/2+b*.54*q*np.cos(A), Y-.34*np.cos(V*pi/2)**.8-.03*f, Z+hh*.62*q*np.sin(A))
            rad = .55+.55*(np.abs(((A*13/(2*pi)+.4*f) % 1)-.5) < .36)
            c = np.where((V > .80)[..., None], shade('#2f2c2a', .7+.7*f), np.where((V < .16)[..., None], shade('#8a7f74', .8+.5*f), shade('#6a625a', rad*(.7+.6*f))))
            n.grid(G, np.clip(c, 0, 1), 'stone', flip=True)
            X += b*.98
    for i in range(90):                                          # 위에 덮인 풀
        n.ball((r.uniform(-w, w), r.uniform(.1, d*.9), h*.96+r.uniform(-.03, .06)), (r.uniform(.12, .3), r.uniform(.1, .2), .07), ('#5f8a3e', '#4f7a34', '#6f9a48')[i % 3], 'leaf', 8)
    put(n.bake(), x, y, z, 0, s)


def dovecave(x, y, z, s=1.0, seed=5, water='#2f9a8c'):
    """동굴처럼 깊이 파인 절벽에서 폭포가 비취빛 못으로 떨어진다."""
    n = Net(seed)
    r = n.r
    for i in range(29):                                          # 반달 모양으로 선 돌기둥
        t = -.18+(pi+.36)*i/28
        for k in range(2):
            q = 2.45+.42*k
            a, b = q*math.cos(t), .95*q*math.sin(t)*.92
            h = r.uniform(2.5, 2.95)+.12*k
            w = r.uniform(.16, .24)
            P = [(a, b, -.1), (a, b, h)]
            n.rods([P[0]], [P[1]], w, mul(('#5a5450', '#6a625c', '#4a4542', '#766e66')[int(r.integers(4))], float(r.uniform(.8, 1.2))), 'stone', 6)
            for g in np.arange(.3, h, .42):
                n.rods([(a, b, g)], [(a, b, g+.02)], w*1.04, '#35302e', 'stone', 6)
    A, V = np.meshgrid(LIN(-.22, pi+.22, 49), LIN(0, 1, 12), indexing='ij')      # 지붕처럼 덮은 바위와 풀
    f = fuzz(A*4, V*4, 1.5, 4, 5)
    q = 2.05+1.25*V
    n.grid(G_(q*np.cos(A), .90*q*np.sin(A), 2.95+.20*f+.22*np.sin(V*pi)), shade('#5f8a3e', .55+.75*f), 'grass', flip=False)
    n.grid(np.stack([np.stack([2.05*np.cos(A[:, 0]), .90*2.05*np.sin(A[:, 0]), 2.95+.20*f[:, 0]-.55*u], -1) for u in LIN(0, 1, 6)], 1), shade('#5a5450', .7+.6*fuzz(A[:, :6]*5, V[:, :6]*5, 1.5, 4, 4)), 'stone', flip=True)
    U, W = np.meshgrid(LIN(0, 2*pi, 73), LIN(0, 1, 26), indexing='ij')           # 못
    X, Y = 2.2*W*np.cos(U), .15+1.55*W*np.sin(U)
    f = fuzz(X*2.2, Y*2.2, 1.5, 4, 7)
    n.grid(G_(X, Y, .13+.03*f), shade(water, .62+.75*f), "water", flip=False)
    for i in range(34):
        t = r.uniform(pi*1.02, pi*1.98)
        n.ball((2.25*math.cos(t), .15+1.60*math.sin(t), .06), (r.uniform(.12, .28), r.uniform(.10, .2), r.uniform(.08, .17)), ('#6a625c', '#7a7168', '#575049')[i % 3], 'stone', 9)
    put(n.bake(), x, y, z, 0, s)
    from scenery import fall
    fall(x+.10*s, y+1.72*s, z+.08, z+3.02*s, .62*s, .22)


def eggweir(x0, x1, y, z, m=6, h=1.0, seed=4, c='#e8e2d4'):
    """백로의 알처럼 둥근 장식을 얹은 강물 보."""
    n = Net(seed)
    w = (x1-x0)/m
    for i in range(m+1):
        X = x0+w*i
        lathe_(n, [(.30, 0), (.26, .12), (.21, h*.6), (.24, h)], '#c4beb0', 'plaster', o=(X, y, z), seg=26, k=16)
        lathe_(n, [(.02, 0), (.20, .05), (.36, .26), (.40, .52), (.33, .80), (.18, .98), (0, 1.03)], c, 'glaze', o=(X, y-.02, z+h+.10), seg=36, k=30)
        n.tube(np.array([(X+.36*math.cos(t), y-.02+.36*math.sin(t), z+h+.36) for t in LIN(0, 2*pi, 31)]), .024, '#8a9aa0', 'iron', 6, cap=False)
    n.box(((x0+x1)/2, y+.22, z+h+.04), ((x1-x0)/2, .26, .05), '#b4ae9e', 'plaster', .015)
    for q in (0, .46):
        n.rods([(x0, y+q, z+h+.34)], [(x1, y+q, z+h+.34)], .016, '#e4e2da', 'iron', 6)
        for i in range(m*5+1):
            n.rods([(x0+w/5*i, y+q, z+h+.08)], [(x0+w/5*i, y+q, z+h+.34)], .010, '#e4e2da', 'iron', 4)
    for i in range(m):
        X = x0+w*(i+.5)
        n.box((X, y+.05, z+h*.42), (w/2-.22, .03, h*.36), '#6f8f9c', 'iron', .01)
        U, V = np.meshgrid(LIN(-1, 1, 13), LIN(0, 1, 24), indexing='ij')
        f = fuzz(U*4+i*3, V*3, 1.6, 4, 4)
        n.grid(G_(X+U*(w/2-.22), y+.02-.75*V**.8, z+h*.72*(1-V**1.8)+.04*f), np.clip(lin('#5f9aa8')*(1.1-(.3+.6*V)*f)[..., None]+lin('#f0f4f2')*((.3+.65*V)*f)[..., None], 0, 1), 'water', flip=True)
        for k in range(18):
            n.ball((X+n.r.uniform(-1, 1)*(w/2-.2), y-.62-.40*n.r.random(), z+.04+.10*n.r.random()), n.r.uniform(.03, .08), '#eef2f0', 'snow', 7)
    n.bake()


def sailweir(x0, x1, y, z, m=5, h=1.0, seed=4):
    """돛단배의 돛을 닮은 기둥이 늘어선 강물 보."""
    n = Net(seed)
    w = (x1-x0)/m
    for i in range(m+1):
        X = x0+w*i
        lathe_(n, [(.28, 0), (.24, .12), (.20, h*.6), (.24, h)], '#c4beb0', 'plaster', o=(X, y, z), seg=26, k=16)
        n.tube(np.array([(X, y, z+h), (X, y, z+h+2.0)]), [.050, .022], '#8a6240', 'wood', 9)
        U, V = np.meshgrid(LIN(0, 1, 15), LIN(0, 1, 22), indexing='ij')
        b = (1-V)**.75*.78
        G = G_(X+.05+U*b, y-.10-.24*np.sin(U*pi)*(1-.5*V), z+h+.22+1.68*V)
        t = shade('#e4d2a8', .84+.18*(np.abs(((V*6) % 1)-.5) < .40))
        n.grid(G, t, 'cloth', flip=False)
        n.grid(G+np.array((0, .012, 0)), '#c8b488', 'cloth', flip=True)
        for v in LIN(.02, .85, 6):
            n.tube(np.array([(X+.05+u*(1-v)**.75*.78, y-.11-.24*math.sin(u*pi)*(1-.5*v), z+h+.22+1.68*v) for u in LIN(0, 1, 9)]), .013, '#8a6240', 'wood', 5)
    n.box(((x0+x1)/2, y+.24, z+h+.04), ((x1-x0)/2+.1, .24, .05), '#b4ae9e', 'plaster', .015)
    for i in range(m):
        X = x0+w*(i+.5)
        U, V = np.meshgrid(LIN(-1, 1, 13), LIN(0, 1, 24), indexing='ij')
        f = fuzz(U*4+i*3, V*3, 1.6, 4, 4)
        n.box((X, y+.08, z+h*.42), (w/2-.20, .03, h*.40), '#6f8f9c', 'iron', .01)
        n.grid(G_(X+U*(w/2-.20), y+.02-.75*V**.8, z+h*.72*(1-V**1.8)+.04*f), np.clip(lin('#5f9aa8')*(1.1-(.3+.6*V)*f)[..., None]+lin('#f0f4f2')*((.3+.65*V)*f)[..., None], 0, 1), 'water', flip=True)
        for k in range(18):
            n.ball((X+n.r.uniform(-1, 1)*(w/2-.2), y-.62-.40*n.r.random(), z+.04+.10*n.r.random()), n.r.uniform(.03, .08), '#eef2f0', 'snow', 7)
    n.bake()


def brickpagoda(x, y, z, s=1.0, seed=4, m=6):
    """강가 바위에 벽돌을 층층이 쌓은 높은 탑."""
    n = Net(seed)
    r = n.r
    Z = 0
    for k in range(3):
        w = 1.05-.10*k
        n.box((0, 0, Z+.09), (w, w, .09), ('#a89e8c', '#988e7c')[k % 2], 'granite', .02)
        Z += .18
    c = lin('#8a4f3c')

    def wall(w, h, z0):
        U, V = np.meshgrid(LIN(-1, 1, max(25, int(w*70))), LIN(0, 1, max(9, int(h*46))), indexing='ij')
        row = np.floor(V*h/.062)
        j = (np.abs(((V*h/.062) % 1)-.5) > .38) | (np.abs(((U*w/.16+row*.5) % 1)-.5) > .44)
        f = fuzz(np.floor(U*w/.16+row*.5)*1.7+z0, row*1.3, 1.0, 3, 1)
        t = np.where(j[..., None], lin('#b8a890'), c*(.68+.62*f)[..., None])
        for d, e in (((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1))):
            n.grid(np.stack([d[0]*w+e[0]*U*w, d[1]*w+e[1]*U*w, z0+V*h], -1), t, 'plaster', flip=False)
    for k in range(m):
        w = .74*(1-.105*k)
        h = .56*(1-.09*k) if k else .72
        wall(w, h, Z)
        Z += h
        for q, o in ((.05, .055), (.10, .055), (.15, .05), (.08, .05), (.0, .05)):
            n.box((0, 0, Z+o/2), (w+q, w+q, o/2), '#7a4636', 'plaster', .008)
            Z += o
    n.box((0, 0, Z+.08), (.18, .18, .08), '#a89e8c', 'granite', .02)
    lathe_(n, [(.10, 0), (.16, .10), (.06, .20), (.12, .30), (0, .46)], '#a89e8c', 'granite', o=(0, 0, Z+.16), seg=20, k=16)
    put(n.bake(), x, y, z, 0, s)


def moonboat(x, y, z, s=1.0, rz=0.0, c='#f0d070', seed=3):
    """노란 초승달 모양 배. 아이 둘이 가운데에 앉아 있다."""
    n = Net(seed)
    A = LIN(-1.28, 1.28, 41)
    P = np.stack([1.15*np.sin(A), 0*A, 1.12-1.05*np.cos(A)], 1)
    w = .06+.40*np.cos(A/1.28*pi/2)**1.15
    n.tube(P, w, c, 'glow', 22, oval=None)
    n.box((0, 0, .46), (.46, .30, .05), '#a87c50', 'wood', .02)
    for q in (-1, 1):
        n.box((0, q*.30, .58), (.46, .03, .10), '#c89a5a', 'wood', .012)
    ob = n.bake()
    from mathutils import Matrix
    ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    from figures import person
    person(x-.20*s*math.cos(rz), y-.02, z+.48*s, .72*s, 1, rz)
    person(x+.22*s*math.cos(rz), y+.02, z+.48*s, .72*s, 0, rz)


def robotarm(x, y, z, s=1.0, rz=0.0, pose_=(.55, -1.25, -.75), c='#d8742c', seed=3, spark=False):
    """공장에서 일하는 커다란 로봇 팔."""
    n = Net(seed)
    dk = '#3a4046'
    lathe_(n, [(.55, 0), (.55, .12), (.40, .18), (.36, .42), (.42, .50), (.42, .58), (0, .60)], dk, 'iron', seg=32, k=22)
    lathe_(n, [(.38, .56), (.38, .80), (.30, .92), (0, .94)], c, 'glaze', seg=32, k=14)
    p = np.array((0, 0, .98))
    a = pi/2
    L = (1.25, 1.05, .42)
    for k, (l, t) in enumerate(zip(L, pose_)):
        a += t
        d = np.array((math.cos(a), 0, math.sin(a)))
        e = np.array((-math.sin(a), 0, math.cos(a)))
        q = p+d*l
        n.rods([tuple(p-(0, .26-.04*k, 0))], [tuple(p+(0, .26-.04*k, 0))], .24-.05*k, dk, 'iron', 20)
        n.rods([tuple(p-(0, .28-.04*k, 0))], [tuple(p-(0, .265-.04*k, 0))], .15-.03*k, '#d8d4c8', 'iron', 16)
        W = [.20-.03*k, .16-.03*k, .15-.03*k]
        n.tube(np.array(smooth([tuple(p), tuple((p+q)/2+e*.05), tuple(q)], 6)), list(np.interp(LIN(0, 1, len(smooth([(0, 0, 0)]*3, 6))), [0, .5, 1], W)), c, 'glaze', 14)
        n.tube(np.array(smooth([tuple(p+e*.22+(0, .1, 0)), tuple((p+q)/2+e*.32+(0, .1, 0)), tuple(q+e*.16+(0, .1, 0))], 6)), .030, '#26282c', 'glaze', 6)
        p = q
    n.rods([tuple(p-(0, .10, 0))], [tuple(p+(0, .10, 0))], .10, dk, 'iron', 14)
    for j in (-1, 1):
        n.tube(np.array([tuple(p), tuple(p+d*.14+(0, j*.12, 0)), tuple(p+d*.34+(0, j*.07, 0))]), .036, '#8a9094', 'iron', 8)
    put(n.bake(), x, y, z, rz, s)
    p = p+d*.36
    X = (x+s*(p[0]*math.cos(rz)-p[1]*math.sin(rz)), y+s*(p[0]*math.sin(rz)+p[1]*math.cos(rz)), z+s*p[2])
    if spark:
        from models5 import sparks
        sparks([X], 4, 60)
    return X


def railbike(x, y, z, s=1.0, rz=0.0, c='#c8443a', seed=3, shade_=True):
    """발로 굴러 철길을 달리는 네 바퀴 자전거. 지붕 아래 가족이 탔다."""
    from figures import person
    n = Net(seed)
    for X in (-.62, .62):
        for Y in (-.38, .38):
            n.rods([(X, Y-.04, .15)], [(X, Y+.04, .15)], .15, '#4a5054', 'iron', 18)
            n.rods([(X, Y-.05, .15)], [(X, Y+.05, .15)], .05, '#c8ccd0', 'iron', 10)
    n.box((0, 0, .28), (.92, .42, .05), '#6a7074', 'iron', .02)
    for X in (-.22, .46):
        n.box((X, 0, .52), (.17, .38, .035), '#26282c', 'cloth', .02)
        n.box((X+.18, 0, .72), (.03, .38, .20), '#26282c', 'cloth', .02)
        n.box((X, 0, .40), (.05, .30, .12), '#6a7074', 'iron', .01)
    if shade_:                                                   # 햇볕 가리개
        for X in (-.88, .88):
            for Y in (-.40, .40):
                n.rods([(X, Y, .28)], [(X*.96, Y, 1.62)], .026, '#d8d4c8', 'iron', 7)
        U, V = np.meshgrid(LIN(-1, 1, 25), LIN(-1, 1, 15), indexing='ij')
        G = G_(U*1.0, V*.50, 1.66+.10*np.cos(V*pi/2))
        n.grid(G, np.where((np.abs(((U*5) % 2)-1) > .5)[..., None], lin(c), lin('#ece6d8')), 'cloth', flip=False)
        n.grid(G-np.array((0, 0, .02)), mul(c, .7), 'cloth', flip=True)
    n.tube(np.array([(-.66, -.30, .50), (-.76, -.30, .92), (-.70, 0, .95), (-.76, .30, .92), (-.66, .30, .50)]), .022, '#c8ccd0', 'iron', 7)
    n.box((-.98, 0, .32), (.05, .40, .08), c, 'glaze', .02)
    put(n.bake(), x, y, z, rz, s)
    for i, (a, b) in enumerate(((-.24, -.17), (-.24, .17), (.44, -.17), (.44, .17))):
        X, Y = a*math.cos(rz)-b*math.sin(rz), a*math.sin(rz)+b*math.cos(rz)
        person(x+X*s, y+Y*s, z+.38*s, (.74 if shade_ else .86)*s, i, rz-(.7 if shade_ else .35))


def royaltomb(x, y, z, s=1.0, seed=4, reed=False, r=1.35, guards=True):
    """둘레돌과 돌난간을 두른 조선 임금의 무덤. 앞에 상돌과 장명등, 돌로 만든 신하와 말이 선다."""
    from scenery import silvergrass
    n = Net(seed)
    R_ = n.r
    A, V = np.meshgrid(LIN(0, 2*pi, 73), LIN(0, 1, 26), indexing='ij')
    q = r*np.sin(V*pi/2)
    f = fuzz(q*np.cos(A)*2.4, q*np.sin(A)*2.4, 1.6, 5, seed)
    n.grid(G_(q*np.cos(A), q*np.sin(A), .30+r*.78*np.cos(V*pi/2)), shade('#6f9a48' if not reed else '#a8985a', .60+.66*f), 'grass', flip=False)
    c = ('#b0a694', '#a09684', '#bdb3a1')
    for i in range(12):                                          # 둘레돌
        t = 2*pi*(i+.5)/12
        n.box((r*1.02*math.cos(t), r*1.02*math.sin(t), .17), (r*.262, .06, .17), c[i % 3], 'granite', .015, t+pi/2)
        t = 2*pi*i/12
        n.box((r*1.10*math.cos(t), r*1.10*math.sin(t), .19), (.065, .07, .20), c[(i+1) % 3], 'granite', .015, t+pi/2)
        a = 1.42*r
        n.rods([(a*math.cos(t), a*math.sin(t), 0)], [(a*math.cos(t), a*math.sin(t), .40)], .055, '#bdb3a1', 'granite', 8)
        n.ball((a*math.cos(t), a*math.sin(t), .45), .070, '#bdb3a1', 'granite', 10)
        u = 2*pi*(i+1)/12
        n.rods([(a*math.cos(t), a*math.sin(t), .28)], [(a*math.cos(u), a*math.sin(u), .28)], .030, '#b0a694', 'granite', 7)
    n.box((0, -r*1.95, .20), (.55, .32, .07), '#b8ae9c', 'granite', .02)      # 상돌
    for a in (-.40, .40):
        for b in (-.20, .20):
            n.ball((a, -r*1.95+b, .09), (.09, .09, .09), '#a09684', 'granite', 10)
    Y = -r*2.55                                                  # 장명등
    n.box((0, Y, .10), (.20, .20, .10), '#a89e8c', 'granite', .03)
    n.rods([(0, Y, .18)], [(0, Y, .46)], .09, '#b0a694', 'granite', 8)
    n.box((0, Y, .60), (.15, .15, .14), '#bdb3a1', 'granite', .02)
    n.box((0, Y-.152, .60), (.06, .004, .07), '#f4d890', 'glow', .002)
    lathe_(n, [(.28, 0), (.24, .06), (.10, .15), (.05, .18), (.07, .24), (0, .28)], '#a09684', 'granite', o=(0, Y, .74), seg=8, k=12)
    put(n.bake(), x, y, z, 0, s)
    if reed:
        P = []
        for i in range(70):
            a, u = R_.uniform(0, 2*pi), R_.uniform(.05, .92)
            P.append((x+s*r*u*math.cos(a), y+s*r*u*math.sin(a), z+s*(.26+r*.78*math.sqrt(1-u*u)), .52*s))
        silvergrass(P, 4, ('#e4dcc8', '#d8c8a0', '#ece6d8'))
    if guards:
        for q in (-1, 1):
            stoneofficial(x+q*r*1.35*s, y-r*2.0*s, z, 1.0*s, k=0)
            stoneofficial(x+q*r*1.75*s, y-r*2.65*s, z, 1.0*s, k=1)


def stoneofficial(x, y, z, s=1.0, rz=0.0, k=0, c='#b4aa98'):
    """무덤을 지키는 돌 문인(k=0)과 돌 무인(k=1)."""
    n = Net(3+k)
    lathe_(n, [(.24, 0), (.27, .05), (.24, .45), (.25, .85), (.20, 1.04), (.10, 1.10)], c, 'granite', seg=32, k=26, sq=.80)
    n.ball((0, -.02, 1.24), (.17, .165, .19), c, 'granite', 18)
    n.ball((0, -.19, 1.22), (.035, .035, .045), mul(c, 1.05), 'granite', 8)
    for q in (-1, 1):
        n.ball((q*.065, -.165, 1.28), (.026, .014, .016), '#5a5348', 'granite', 7)
        n.tube(np.array(smooth([(q*.24, 0, .92), (q*.29, -.14, .70), (q*.06, -.25, .72)], 5)), .070, mul(c, .97), 'granite', 9)
    if k == 0:
        n.box((0, .0, 1.42), (.16, .13, .07), mul(c, .95), 'granite', .02)
        n.box((0, .05, 1.52), (.13, .07, .08), mul(c, .95), 'granite', .02)
        n.box((0, -.28, .92), (.045, .016, .22), mul(c, 1.10), 'granite', .008)
    else:
        lathe_(n, [(.20, 1.28), (.19, 1.40), (.10, 1.52), (.03, 1.60), (0, 1.66)], mul(c, .93), 'granite', seg=20, k=14)
        n.box((0, -.28, .42), (.045, .022, .38), mul(c, 1.10), 'granite', .008)
        n.box((0, -.28, .82), (.12, .03, .025), mul(c, 1.05), 'granite', .008)
    n.box((0, 0, .02), (.30, .26, .04), '#9a907e', 'granite', .015)
    put(n.bake(), x, y, z, rz, s)


def coaster(P, z, s=1.0, c='#b8443a', post='#e4e2da', seed=3, cars=5, at_=.42):
    """구불구불 솟았다 떨어지는 롤러코스터. P는 (x, y, 높이)들."""
    n = Net(seed)
    Q = np.array(smooth([tuple(p) for p in P], 14), float)
    d = nrm(np.gradient(Q, axis=0))
    sd = nrm(np.cross(d, (0, 0, 1.)))
    up = np.cross(sd, d)
    for q in (-1, 1):
        n.tube(Q+sd*.13*q*s, .034*s, c, 'iron', 8)
    n.tube(Q-up*.12*s, .055*s, mul(c, .85), 'iron', 9)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    for u in np.arange(0, L[-1], .20*s):
        i = min(len(Q)-1, int(np.searchsorted(L, u)))
        n.rods([tuple(Q[i]-sd[i]*.13*s)], [tuple(Q[i]+sd[i]*.13*s)], .020*s, '#d8d4c8', 'iron', 5)
        n.rods([tuple(Q[i]-up[i]*.12*s)], [tuple(Q[i])], .018*s, '#d8d4c8', 'iron', 5)
    for u in np.arange(.35, L[-1], .85*s):
        i = min(len(Q)-1, int(np.searchsorted(L, u)))
        g = float(z(Q[i][0], Q[i][1]))
        if Q[i][2]-g > .35:
            for e in (-1, 1):
                n.tube(np.array([(Q[i][0]+e*.22*sd[i][0], Q[i][1]+e*.22*sd[i][1], g), tuple(Q[i]-up[i]*.14*s)]), .032*s, post, 'iron', 7)
    r = random.Random(seed)
    for k in range(cars):
        u = L[-1]*at_+.46*s*k
        i = min(len(Q)-1, int(np.searchsorted(L, u)))
        o, D, S_, U_ = Q[i], d[i], sd[i], up[i]
        W = lambda a, b, h: tuple(o+(D*a+S_*b+U_*h)*s)
        cc = ('#34609a', '#d8a83c', '#c8443a', '#4f8f5a', '#34609a')[k % 5]
        V = [W(a, b, h) for a, b, h in ((-.20, -.17, .06), (.20, -.17, .06), (.20, .17, .06), (-.20, .17, .06), (-.20, -.17, .26), (.20, -.17, .22), (.20, .17, .22), (-.20, .17, .26))]
        for F_ in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
            G = np.array([[V[F_[0]], V[F_[3]]], [V[F_[1]], V[F_[2]]]])
            n.grid(G, cc, 'glaze', flip=False)
            n.grid(G, cc, 'glaze', flip=True)
        for b in (-.08, .08):
            n.ball(W(0, b, .30), .070*s, ('#a8382c', '#4a6f94', '#c9a24a')[(k+(b > 0)) % 3], 'cloth', 8)
            n.ball(W(0, b, .43), .070*s, '#e8c09c', 'skin', 10)
            n.ball(W(-.01, b, .455), .074*s, ('#2c2426', '#4a3226')[k % 2], 'hair', 10)
            for e in (-1, 1):
                n.rods([W(0, b+e*.05, .33)], [W(.03, b+e*.09, .60)], .020*s, '#e8c09c', 'skin', 6)
    n.bake()


def snail(x, y, z, s=1.0, rz=0.0, c='#6a4e34', body='#b8a47a', seed=3):
    """껍데기를 진 우렁이."""
    n = Net(seed)
    t = LIN(0, 1, 90)
    a = t*2*pi*3.1
    q = .60*(1-t)**1.05+.02
    P = np.stack([.10+q*np.cos(a)*1.0, -.05-.42*t, .62+q*np.sin(a)*.95], 1)
    w = .30*(1-t)**.92+.02
    B_, U = np.meshgrid(LIN(0, 2*pi, 25), np.arange(90), indexing='xy')
    d = nrm(np.gradient(P, axis=0))
    e = nrm(np.cross(d, (.05, 1., .1)))
    f = np.cross(d, e)
    g = fuzz(U*.4, B_, 1.5, 3, 3)
    n.grid(P[:, None]+(w[:, None]*np.cos(B_))[..., None]*e[:, None]+(w[:, None]*np.sin(B_))[..., None]*f[:, None], shade(c, .65+.5*g+.18*(np.abs(((U*.22) % 1)-.5) > .38)), 'glaze', flip=True)
    P = smooth([(.95, .05, .05), (.45, .02, .13), (-.15, 0, .16), (-.62, -.02, .24), (-.86, -.04, .42)], 7)
    n.tube(np.array(P), list(np.interp(LIN(0, 1, len(P)), LIN(0, 1, 5), [.04, .17, .21, .19, .15])), body, 'skin', 16)
    n.ball((-.92, -.05, .48), (.17, .17, .16), body, 'skin', 14)
    for q in (-1, 1):
        n.tube(np.array(smooth([(-.95, -.05+q*.08, .58), (-1.05, -.08+q*.17, .78), (-1.08, -.10+q*.20, .92)], 4)), [.030]*3+[.024]*(len(smooth([(0, 0, 0)]*3, 4))-3), body, 'skin', 7)
        n.ball((-1.08, -.10+q*.20, .95), .050, '#1f1a18', 'glaze', 9)
    put(n.bake(), x, y, z, rz, s)


def woodpecker(x, y, z, s=1.0, rz=0.0, c='#22242a'):
    """빨간 볏을 쓴 크낙새. 나무를 붙잡고 쪼아 댄다."""
    from fauna import finish, bend, squash
    L = [(bend([(.04, 0, .10), (.10, 0, .42), (.06, 0, .76)], [.10, .19, .14], 7), c, .02, 'cloth'), (E((-.02, 0, .40), (.13, .15, .24)), '#e8e4da', .03, 'cloth'),
         (E((-.02, 0, .92), (.15, .13, .14)), c, .03, 'cloth'), (bend([(.0, 0, 1.0), (.10, 0, 1.10), (.24, 0, 1.06)], [.10, .09, .03], 5), '#b8241c', .02, 'cloth'),
         (K((-.14, 0, .92), (-.46, 0, .90), .040, .010), '#d8d0b8', .006, 'glaze'), (bend([(.08, 0, .12), (.0, 0, -.18), (-.10, 0, -.46)], [.09, .07, .03], 5), c, .02, 'cloth')]
    for q in (-1, 1):
        L += [(squash(bend([(.14, q*.14, .64), (.20, q*.17, .36), (.10, q*.12, .04)], [.10, .12, .04], 6), 1.0), mul(c, 1.25), .015, 'cloth'), (bend([(-.04, q*.09, .24), (-.18, q*.10, .20)], [.028, .024], 3), '#8a8478', .008, 'skin')]
    D_ = [(E((-.10, q*.11, .97), (.026, .026, .026)), '#f0e4a0', .003, None) for q in (-1, 1)]+[(E((-.105, q*.125, .97), (.014, .014, .014)), '#1a1614', .002, None) for q in (-1, 1)]
    finish(L, D_, x, y, z, s, rz)


# ------------------------------------------------------------------ 책과 놀이, 굴, 새활용, 도자기
def comicbook(x, y, z, s=1.0, seed=4):
    """펼친 만화책. 칸마다 그림이 있고 말풍선이 튀어나온다."""
    n = Net(seed)
    n.box((0, 0, .04), (1.95, 1.30, .04), '#a8382c', 'cloth', .02)
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(0, 1, 40), LIN(-1, 1, 40), indexing='ij')
        G = G_(q*1.88*U, 1.22*V, .10+.30*np.sin(np.clip(U*pi, 0, pi))**.8*(1-U)**.35)
        px, py = np.floor(U*2), np.floor((V+1)*1.5)
        fx, fy = (U*2) % 1, ((V+1)*1.5) % 1
        edge = (np.abs(fx-.5) > .455) | (np.abs(fy-.5) > .455)
        gut = (np.abs(fx-.5) > .475) | (np.abs(fy-.5) > .475)
        pal = [lin(c) for c in ('#7fb4c8', '#e8c45a', '#d88a6a', '#8fb86a', '#c8a4c8', '#e4dcc4')]
        c = np.zeros(U.shape+(3,))
        for a in range(2):
            for b in range(3):
                m = (px == a) & (py == b)
                k = pal[(a*3+b+(q > 0)*2) % 6]
                d = np.hypot(fx-.45, (fy-.42)*.8)
                sun = np.hypot(fx-.80, fy-.80)
                face = d < .20
                hair = (d < .25) & (fy > .46)
                cc = np.broadcast_to(k, c.shape).copy()
                cc = np.where((fy < .20)[..., None], k*.55, cc)
                cc = np.where((sun < .10)[..., None], lin('#f4ecd8'), cc)
                cc = np.where(face[..., None], lin('#e8c09c'), cc)
                cc = np.where(hair[..., None], lin('#2c2426'), cc)
                c = np.where(m[..., None], cc, c)
        c = np.where(edge[..., None], lin('#26221f'), c)
        c = np.where(gut[..., None], lin('#f0eade'), c)
        n.grid(G, c, 'cloth', flip=q < 0)
        for k in range(5):
            W = LIN(0, 1, 15)
            n.grid(np.stack([np.stack([q*1.88*W, 0*W-1.22-.004*k, .10+.30*np.sin(np.clip(W*pi, 0, pi))**.8*(1-W)**.35-.012*k-h], 1) for h in (0, .010)], 1), '#e4dcc8', 'cloth', flip=q > 0)
    for (a, b, h, w, d), t in (((-1.05, .35, 1.55, .52, .30), -1), ((1.15, .75, 1.85, .42, .25), 1)):      # 말풍선
        n.ball((a, b, h), (w, .12, d), '#f4f0e6', 'glaze', 26)
        n.tube(np.array([(a+t*.10, b, h-d*.7), (a+t*.05, b, h-d*1.15), (a-t*.10, b, h-d*1.55)]), [.11, .06, .005], '#f4f0e6', 'glaze', 8)
        for i in (-1, 0, 1):
            n.ball((a+.15*i*w/.5, b-.115, h), (.045, .025, .045), '#26221f', 'glaze', 9)
    put(n.bake(), x, y, z, 0, s)


def bigpencil(a, b, r=.10, c='#e0b040'):
    """비스듬히 선 커다란 연필."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b-a)/np.linalg.norm(b-a)
    n = Net(3)
    n.rods([tuple(a+d*r*2.6)], [tuple(b-d*r*2.2)], r, c, 'glaze', 6)
    n.tube(np.array([a, a+d*r*.75]), [.004, r*.30], '#2a2624', 'stone', 8)
    n.tube(np.array([a+d*r*.72, a+d*r*2.62]), [r*.30, r*.98], '#e8cfa0', 'wood', 12)
    n.rods([tuple(b-d*r*2.2)], [tuple(b-d*r*1.0)], r*1.05, '#c8ccd0', 'iron', 14)
    n.rods([tuple(b-d*r*1.0)], [tuple(b)], r*.98, '#d88a8a', 'cloth', 14)
    n.bake()


def junkbot(x, y, z, s=1.0, seed=5):
    """깡통과 톱니, 자전거 바퀴와 주전자로 만든 새활용 로봇."""
    n = Net(seed)
    r = n.r

    def can(p, q, w, c, k='iron'):
        p, q = np.array(p, float), np.array(q, float)
        d = (q-p)/np.linalg.norm(q-p)
        n.rods([tuple(p)], [tuple(q)], w, c, k, 26)
        for u in (0, .06, .32, .50, .68, .94, 1):
            o = p+(q-p)*u
            n.rods([tuple(o-d*.012)], [tuple(o+d*.012)], w*1.045, '#b8bcbc' if u in (0, 1) else mul(c, .85), 'iron', 26)

    def gear(c, w, m, col, ax=(0, -1, 0), t=.05):
        c = np.array(c, float)
        e1 = nrm(np.cross(ax, (0, 0, 1.)) if abs(ax[2]) < .9 else np.array((1., 0, 0)))
        e2 = np.cross(ax, e1)
        a = np.array(ax, float)
        n.rods([tuple(c-a*t)], [tuple(c+a*t)], w*.84, col, 'bronze', 28)
        for i in range(m):
            u = 2*pi*i/m
            o = e1*math.cos(u)+e2*math.sin(u)
            n.rods([tuple(c+o*w*.80-a*t*.8)], [tuple(c+o*w*.80+a*t*.8)], w*.20, col, 'bronze', 4)
        n.rods([tuple(c-a*t*1.3)], [tuple(c+a*t*1.3)], w*.22, '#3a3632', 'iron', 12)
    can((0, .02, .95), (0, .02, 1.95), .52, '#3f7f88')           # 드럼통 몸
    gear((-.16, -.54, 1.55), .22, 12, '#b88a4a')
    gear((.17, -.54, 1.32), .16, 10, '#8a6a3c')
    for i, c in enumerate(('#c8443a', '#d8a83c', '#5f9a5a')):
        n.ball((.12+.12*i-.04, -.50, 1.76), .040, c, 'glow', 9)
    n.rods([(0, 0, 1.95)], [(0, 0, 2.12)], .13, '#8a9094', 'iron', 14)
    lathe_(n, [(.30, 0), (.42, .06), (.44, .30), (.36, .48), (.20, .56), (.06, .58), (.05, .64), (.09, .68), (0, .72)], '#c89a4a', 'bronze', o=(0, 0, 2.10), seg=38, k=26)       # 주전자 머리
    n.tube(np.array(smooth([(.40, 0, 2.26), (.62, 0, 2.36), (.72, 0, 2.58)], 6)), list(LIN(.085, .045, len(smooth([(0, 0, 0)]*3, 6)))), '#c89a4a', 'bronze', 10)
    n.tube(np.array(smooth([(-.40, 0, 2.60), (-.68, 0, 2.52), (-.66, 0, 2.26), (-.42, 0, 2.20)], 6)), .036, '#6a4a30', 'wood', 8)
    for q in (-1, 1):                                            # 눈은 손전등
        n.rods([(q*.17, -.36, 2.40)], [(q*.17, -.52, 2.40)], .115, '#8a9094', 'iron', 18)
        n.ball((q*.17, -.52, 2.40), (.095, .03, .095), '#ffe8a8', 'glow', 14)
    n.tube(np.array(smooth([(-.16, -.44, 2.20), (0, -.47, 2.15), (.16, -.44, 2.20)], 5)), .020, '#3a3632', 'iron', 6)
    for q in (-1, 1):
        P = [np.array((q*.54, 0, 1.78)), np.array((q*.95, -.10, 1.72 if q > 0 else 2.02)), np.array((q*1.05, -.30, 1.30 if q > 0 else 2.52))]
        gear(tuple(P[0]), .18, 10, '#8a6a3c', (1, 0, 0), .06)
        n.tube(np.array(smooth([tuple(p) for p in P], 7)), .060, '#7a8084', 'iron', 9, bark=.25)
        n.ball(tuple(P[1]), .10, '#b88a4a', 'bronze', 12)
        h = P[2]
        d = (P[2]-P[1])/np.linalg.norm(P[2]-P[1])                # 스패너 손
        for j in (-1, 1):
            n.tube(np.array(smooth([tuple(h), tuple(h+d*.10+np.array((j*.12, 0, 0))), tuple(h+d*.26+np.array((j*.10, 0, 0)))], 4)), .046, '#c8ccd0', 'iron', 8)
    for q in (-1, 1):                                            # 자전거 바퀴 다리
        a = LIN(0, 2*pi, 41)
        c = np.array((q*.42, 0, .46))
        n.tube(np.stack([0*a+c[0], c[1]+.43*np.cos(a), c[2]+.43*np.sin(a)], 1), .042, '#2a2a2c', 'glaze', 8, cap=False)
        n.tube(np.stack([0*a+c[0], c[1]+.385*np.cos(a), c[2]+.385*np.sin(a)], 1), .016, '#c8ccd0', 'iron', 6, cap=False)
        for i in range(12):
            u = 2*pi*i/12
            n.rods([tuple(c)], [(c[0], c[1]+.385*math.cos(u), c[2]+.385*math.sin(u))], .007, '#c8ccd0', 'iron', 4)
        n.rods([(c[0]-.08, 0, .46)], [(c[0]+.08, 0, .46)], .05, '#8a9094', 'iron', 10)
        n.tube(np.array([(c[0]-q*.06, 0, .46), (q*.26, 0, .96)]), .050, '#7a8084', 'iron', 8)
    put(n.bake(), x, y, z, 0, s)


def minegallery(x, y, z, s=1.0, seed=5, w=1.55, h=2.2, gold=True):
    """산속으로 뚫린 광산 굴. 나무 버팀목 사이로 금빛과 전깃불이 비친다."""
    n = Net(seed)
    r = n.r
    A, V = np.meshgrid(LIN(-.12, pi+.12, 61), LIN(0, 1, 26), indexing='ij')
    f = fuzz(A*5, V*8, 1.6, 5, 5)
    k = 1+.16*(f-.5)
    G = G_(w*k*np.cos(A)*(1-.20*V), -.6+1.75*V, h*(1-.30*V)*np.maximum(np.sin(A), 0)**.72*k)
    c = shade('#5f544a', .60+.85*f)
    if gold:
        g = fuzz(A*7+3, V*11, 1.8, 4, 9)
        c = np.where((g > .66)[..., None], lin('#e0b448')*(.7+.6*f)[..., None], c)
    n.grid(G, np.clip(c, 0, 1), 'stone', flip=False)
    n.grid(np.stack([G[:, -1], G[:, -1]*np.array((.1, 1, .5))+np.array((0, 0, .1))], 1), '#2a2420', 'stone', flip=True)
    U, V = np.meshgrid(LIN(-.12, pi+.12, 61), LIN(0, 1, 14), indexing='ij')      # 겉 바위와 풀
    f = fuzz(U*4, V*5, 1.5, 5, 8)
    q = 1+.95*V
    G = G_(w*q*np.cos(U)*(1+.06*(f-.5)), -.6-.10*np.sin(V*pi)+1.7*V**2.2, h*(1+.42*V)*np.maximum(np.sin(U), 0)**.72*(1+.08*(f-.5)))
    t = np.clip((V-.32)*3+.9*(f-.5), 0, 1)[..., None]
    n.grid(G, np.clip(lin('#7a7064')*(.6+.8*f)[..., None]*(1-t)+lin('#5f8a3e')*(.6+.8*f)[..., None]*t, 0, 1), 'stone', flip=False)
    for i, Y in enumerate((-.72, .25, 1.15)):                    # 버팀목
        b = w*(.97-.02*i)
        for q in (-1, 1):
            n.tube(np.array([(q*b, Y, 0), (q*b*.80, Y, h*.80)]), .105, '#7a5638', 'wood', 9, bark=.12)
        n.tube(np.array([(-b*.98, Y, h*.82), (b*.98, Y, h*.82)]), .115, '#8a6240', 'wood', 9, bark=.12)
        for e in (-.45, .45):
            n.ball((e*w, Y-.12, h*.68), .070, '#ffe2a0', 'glow', 10)
    A, V = np.meshgrid(LIN(0, 2*pi, 61), LIN(0, 1, 26), indexing='ij')
    X, Y = w*1.02*V*np.cos(A), .55+1.55*V*np.sin(A)
    f = fuzz(X*3, Y*3, 1.6, 5, 6)
    c = shade('#4a423a', .55+.9*f)
    if gold:
        c = np.where((fuzz(X*5, Y*5, 1.4, 3, 12) > .70)[..., None], lin('#e8bc4c'), c)
    n.grid(G_(X, Y, .015+.02*f), np.clip(c, 0, 1), 'stone', flip=False)
    for q in (-.26, .26):                                        # 광차 길
        n.box((q, .4, .05), (.022, 1.9, .03), '#8a9094', 'iron', .006)
    for i in range(11):
        n.box((0, -1.4+.36*i, .02), (.44, .07, .025), '#6a4a30', 'wood', .01)
    put(n.bake(), x, y, z, 0, s)


def riceseed(x, y, z, s=1.0, seed=3, tilt_=.35):
    """오천 년 묵은 커다란 볍씨. 까끄라기와 세로줄이 보인다."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 73), LIN(0, 1, 50), indexing='ij')
    q = np.sin(V*pi)**.72*(.62-.10*V)
    f = fuzz(A*4, V*16, 1.5, 4, 5)
    g = .5+.5*np.cos(A*9)
    n.grid(G_(q*np.cos(A)*1.05, q*np.sin(A)*.82, 2.35*V), shade('#c89a4c', .58+.40*g+.40*(f-.4)), 'straw', flip=False)
    n.tube(np.array(smooth([(0, 0, 2.30), (.05, .02, 2.62), (.18, .04, 3.05)], 6)), list(LIN(.045, .006, len(smooth([(0, 0, 0)]*3, 6)))), '#d8b468', 'straw', 7)
    for q_ in (-1, 1):
        n.tube(np.array(smooth([(q_*.18, 0, .06), (q_*.34, -.06, .34), (q_*.38, -.08, .62)], 5)), list(LIN(.07, .012, len(smooth([(0, 0, 0)]*3, 5)))), '#b88a44', 'straw', 8)
    r = n.r
    for i in range(170):
        a, v = r.uniform(0, 2*pi), r.uniform(.10, .92)
        w = math.sin(v*pi)**.72*(.62-.10*v)
        p = np.array((w*math.cos(a)*1.05, w*math.sin(a)*.82, 2.35*v))
        o = nrm(np.array((math.cos(a), math.sin(a), .5)))
        n.tube(np.array([p, p+o*.075]), [.007, .002], '#ecd8a0', 'straw', 4)
    ob = n.bake()
    from mathutils import Matrix
    ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(-tilt_, 4, 'X') @ Matrix.Rotation(.18, 4, 'Y') @ Matrix.Scale(s, 4)


def sunmask(x, y, z, s=1.0, seed=3, c='#c8743c', lean=.45):
    """햇살이 둘러 핀 커다란 해님 가면. 옛 중남미 도자기처럼 빚었다."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 60), indexing='ij')
    X, Z = V*np.cos(U), V*np.sin(U)
    Y = -.42*np.sqrt(np.clip(1-V*V, 0, 1))
    Y = Y-.22*np.exp(-(X/.10)**2-((Z-.02)/.24)**2)-.10*np.exp(-(X/.17)**2-((Z+.16)/.09)**2)
    for q in (-1, 1):
        Y = Y-.08*np.exp(-((X-q*.46)/.20)**2-((Z+.22)/.18)**2)+.07*np.exp(-((X-q*.36)/.17)**2-((Z-.20)/.10)**2)
    Y = Y-.07*np.exp(-(X/.26)**2-((Z+.42)/.055)**2)-.06*np.exp(-(X/.20)**2-((Z+.54)/.05)**2)
    f = fuzz(X*3, Z*3, 1.4, 4, 5)
    cc = shade(c, .72+.5*f)
    for q in (-1, 1):
        d = np.hypot((X-q*.36)/.18, (Z-.19)/.10)
        cc = np.where((d < 1)[..., None], lin('#efe4c8'), cc)
        cc = np.where((np.hypot(X-q*.36, Z-.19) < .075)[..., None], lin('#26221f'), cc)
        cc = np.where((np.hypot(X-q*.55, Z+.20) < .11)[..., None], lin('#d8a83c'), cc)
        cc = np.where((np.abs(np.hypot(X-q*.55, Z+.20)-.14) < .02)[..., None], lin('#3f7f88'), cc)
    cc = np.where(((np.abs(Z+.48) < .018) & (np.abs(X) < .30))[..., None], lin('#4a241a'), cc)
    cc = np.where(((np.abs(Z-.62) < .05) & (np.abs(X) < .55))[..., None], lin('#3f7f88'), cc)
    n.grid(G_(X, Y, Z), np.clip(cc, 0, 1), 'glaze', flip=True)
    for i in range(16):                                          # 햇살
        t = 2*pi*i/16
        d, e = np.array((math.cos(t), 0, math.sin(t))), np.array((-math.sin(t), 0, math.cos(t)))
        L = .62 if i % 2 == 0 else .42
        col = ('#d8a83c', '#3f7f88', '#b8443a', '#d8a83c')[i % 4]
        W = LIN(0, 1, 13)
        P = np.array([d*(.94+L*u)+e*(.09*math.sin(u*pi*1.6) if i % 2 == 0 else 0)+np.array((0, -.05, 0)) for u in W])
        n.tube(P, list(.145*(1-W**1.4)+.012), col, 'glaze', 12, oval=None)
    a = LIN(0, 2*pi, 61)
    n.tube(np.stack([.97*np.cos(a), 0*a-.06, .97*np.sin(a)], 1), .060, '#8a3a24', 'glaze', 9, cap=False)
    for i in range(32):
        t = 2*pi*i/32
        n.ball((.97*math.cos(t), -.115, .97*math.sin(t)), .034, '#ecdcb0', 'glaze', 7)
    ob = n.bake()
    from mathutils import Matrix
    ob.matrix_world = Matrix.Translation((x, y, z+1.45*s)) @ Matrix.Rotation(-lean, 4, 'X') @ Matrix.Scale(s, 4)


def cannonrack(x, y, z, s=1.0, rz=0.0, seed=3, m=(5, 9), fly=True):
    """화살 수십 대를 한꺼번에 쏘는 화차."""
    n = Net(seed)
    for q in (-1, 1):
        a = LIN(0, 2*pi, 49)
        n.tube(np.stack([.52*np.cos(a), 0*a+q*.62, .52+.52*np.sin(a)], 1), .055, '#6a4a30', 'wood', 8, cap=False)
        for i in range(8):
            t = 2*pi*i/8
            n.rods([(0, q*.62, .52)], [(.50*math.cos(t), q*.62, .52+.50*math.sin(t))], .034, '#8a6240', 'wood', 6)
        n.rods([(0, q*.52, .52)], [(0, q*.74, .52)], .10, '#5a3d28', 'wood', 12)
        n.tube(np.array([(.10, q*.36, .60), (1.25, q*.30, .44)]), .050, '#7a5638', 'wood', 8)
    n.box((0, 0, .66), (.46, .46, .06), '#8a6240', 'wood', .015)
    d = np.array((-math.cos(.55), 0, math.sin(.55)))
    e = np.array((math.sin(.55), 0, math.cos(.55)))
    o = np.array((-.02, 0, 1.12))
    R_, C_ = m
    for k in (-.26, .26):
        for j in range(-3, 4):
            pass
    for i in range(R_):
        for j in range(C_):
            p = o+e*(i-(R_-1)/2)*.135+np.array((0, (j-(C_-1)/2)*.115, 0))
            n.rods([tuple(p-d*.30)], [tuple(p+d*.26)], .048, '#a87c50', 'wood', 8)
            n.rods([tuple(p+d*.26)], [tuple(p+d*.262)], .034, '#2a221c', 'stone', 8)
            n.rods([tuple(p+d*.20)], [tuple(p+d*.62)], .011, '#d8c090', 'wood', 5)
            n.tube(np.array([p+d*.60, p+d*.72]), [.024, .003], '#8a9094', 'iron', 5)
    for q in (-1, 1):
        n.box((-.02, q*(C_/2*.115+.05), 1.10), (.42, .035, .42), '#7a5638', 'wood', .012)
    put(n.bake(), x, y, z, rz, s)
    if fly:
        n = Net(5)
        c, w = math.cos(rz), math.sin(rz)
        for i in range(17):
            u = .95+.072*i+n.r.uniform(0, .35)
            v = n.r.uniform(-.7, .7)
            h = 1.2+u*.50-.045*u*u+n.r.uniform(-.2, .4)
            p = np.array((-u, v, h))
            t = nrm(np.array((-1., .05*v, .50-.09*u)))
            q = lambda a: (x+s*(a[0]*c-a[1]*w), y+s*(a[0]*w+a[1]*c), z+s*a[2])
            n.rods([q(p)], [q(p+t*.46)], .012*s, '#d8c090', 'wood', 5)
            n.tube(np.array([q(p+t*.44), q(p+t*.56)]), [.026*s, .003*s], '#8a9094', 'iron', 5)
            for g in (-1, 1):
                n.box(q(p+t*.05), (.05*s, .006*s, .028*s), '#d8d4c8' if g > 0 else '#a8382c', 'cloth', .002)
            n.ball(q(p-t*.08), .045*s, '#ffc860', 'glow', 7)
        n.bake()


def bigstele(x, y, z, s=1.0, seed=5, c='#8a8478', rows=8, cols_=5):
    """높이 솟은 네모난 바위에 글자를 빼곡히 새긴 큰 비석."""
    n = Net(seed)
    H_ = 3.3
    for d, e, W, D in (((0, -1), (1, 0), .62, .46), ((1, 0), (0, 1), .46, .62), ((0, 1), (-1, 0), .62, .46), ((-1, 0), (0, -1), .46, .62)):
        U, V = np.meshgrid(LIN(-1, 1, 60), LIN(0, 1, 120), indexing='ij')
        k = 1.06-.20*V+.05*np.sin(V*6+seed)
        f = fuzz(U*W*3+d[0]*5+d[1]*3, V*H_*1.6, 1.6, 5, seed)
        cx, cy = (U+1)/2*cols_*(W/.62), V*rows*1.0
        ink = ((np.abs((cx % 1)-.5) < .26) & (np.abs((cy % 1)-.5) < .28) & (fuzz(cx*5.1, cy*5.3, 1.0, 1, 7) > .50) & (V > .10) & (V < .92))
        q = D*k+.05*(f-.5)-.018*ink
        ee = W*k
        n.grid(np.stack([d[0]*q+e[0]*U*ee, d[1]*q+e[1]*U*ee, H_*V], -1), np.where(ink[..., None], shade(c, .34+0*f), shade(c, .58+.80*f)), 'stone', flip=False)
    A = LIN(-1, 1, 21)
    U, V = np.meshgrid(A, A, indexing='ij')
    f = fuzz(U*2, V*2, 1.6, 4, 5)
    n.grid(G_(U*.62*.90, V*.46*.90, H_-.02+.14*(1-U*U)*(1-V*V)+.03*f), shade(c, .7+.6*f), 'stone', flip=False)
    r = n.r
    for i in range(24):
        t = 2*pi*i/24
        n.ball((.92*math.cos(t), .74*math.sin(t), .06), (r.uniform(.16, .30), r.uniform(.14, .24), r.uniform(.08, .16)), ('#7d7768', '#8f897a')[i % 2], 'stone', 9)
    put(n.bake(), x, y, z, 0, s)


def viaduct(x0, x1, y, z, h=1.5, seed=3, c='#c4beb0'):
    """다리 기둥 위로 놓인 전철 길."""
    n = Net(seed)
    L = x1-x0
    for i in range(int(L/1.9)+1):
        X = x0+.6+1.9*i
        if X > x1:
            break
        lathe_(n, [(.24, 0), (.20, .10), (.18, h-.42), (.26, h-.24), (.44, h-.12)], c, 'plaster', o=(X, y, z), seg=26, k=20)
    n.box(((x0+x1)/2, y, z+h-.04), (L/2, .52, .08), c, 'plaster', .02)
    for q in (-.52, .52):
        n.box(((x0+x1)/2, y+q, z+h+.10), (L/2, .035, .12), '#d8d2c4', 'plaster', .012)
    for q in (-.17, .17):
        n.box(((x0+x1)/2, y+q, z+h+.065), (L/2, .022, .025), '#8a9094', 'iron', .006)
    for i in range(int(L/.24)):
        n.box((x0+.12+.24*i, y, z+h+.045), (.045, .30, .012), '#7d7768', 'plaster', .004)
    n.bake()
    return z+h+.09


def lightrail(x, y, z, s=1.0, cars=2, c='#e4e0d6', band='#c87a2c', seed=3, front=True):
    """운전석이 없어 앞 창으로 밖이 훤히 보이는 작은 전철. 앞은 -X."""
    n = Net(seed)
    for k in range(cars):
        o = 2.05*k
        U, V = np.meshgrid(LIN(0, 1, 41), LIN(0, 2*pi, 61), indexing='ij')
        w = .42*np.sign(np.cos(V))*np.abs(np.cos(V))**.45
        h = .50*np.sign(np.sin(V))*np.abs(np.sin(V))**.45
        e = np.ones(41)
        if k == 0:
            e = np.clip(.72+.28*np.sin(np.clip(LIN(0, 1, 41)*5, 0, 1)*pi/2), 0, 1)
        X = o+1.92*U
        t = np.where(((h > -.32) & (h < -.20))[..., None], lin(band), shade(c, .92+.10*(np.abs(((U*8) % 1)-.5) < .46)))
        n.grid(np.stack([X+(.10*(1-np.abs(h)/.5)*0), w*e[:, None], .66+h*e[:, None]], -1), t, 'glaze', flip=False)
        for q, ee in ((0, e[0]), (-1, 1.0)):
            n.grid(np.stack([np.stack([X[q], w[q]*ee*u, .66+h[q]*ee*u], -1) for u in LIN(.02, 1, 7)], 0), c, 'glaze', flip=q == -1)
        for i in range(5):
            for q in (-1, 1):
                if i == 2:
                    n.box((o+.96, q*.425, .58), (.15, .012, .36), '#b8c4c8', 'glass', .008)
                    n.box((o+.96, q*.430, .58), (.008, .012, .36), '#4a5054', 'iron', .002)
                else:
                    n.box((o+.28+.34*i+(.02 if i > 2 else -.02), q*.425, .80), (.135, .012, .16), '#4f6f7f', 'glass', .02)
        n.box((o+.96, 0, 1.18), (.62, .24, .045), '#b8b4a8', 'iron', .015)
        for q in (.35, 1.55):
            for e_ in (-.17, .17):
                n.rods([(o+q, e_-.03, .13)], [(o+q, e_+.03, .13)], .12, '#3a4046', 'iron', 14)
    n.box((-.012, 0, .80), (.012, .27, .18), '#a4c4cc', 'glass', .02)
    for q in (-1, 1):
        n.ball((-.02, q*.22, .44), (.02, .045, .035), '#ffe8a8', 'glow', 9)
    put(n.bake(), x, y, z, 0, s)


def moonjar(x, y, z, s=1.0, seed=4, c='#e6e2d8'):
    """보름달을 닮은 커다란 백자 항아리."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 60), indexing='ij')
    q = np.interp(V, [0, .04, .10, .25, .45, .52, .70, .88, .95, 1], [.44, .46, .60, .95, 1.17, 1.18, 1.03, .62, .54, .56])
    h = np.interp(V, [0, .04, .10, .25, .45, .52, .70, .88, .95, 1], [0, .06, .16, .52, 1.02, 1.20, 1.66, 2.06, 2.14, 2.26])
    f = fuzz(A*1.3, V*3, 1.3, 4, 5)
    n.grid(G_(q*np.cos(A)*(1+.012*np.sin(A*2+1)), q*np.sin(A), h), shade(c, .86+.24*f), 'glaze', flip=False)
    lathe_(n, [(.56, 2.26), (.53, 2.27), (.49, 2.20), (.46, 2.05)], mul(c, .8), 'glaze', seg=60, k=10)
    put(n.bake(), x, y, z, 0, s)


def potter(x, y, z, s=1.0, rz=0.0, robe='#c8b48a', pot='#b88a68', hat='band', hatc='#a8382c', jar=True, seed=3):
    """물레 앞에 앉아 흙을 빚는 도공."""
    from place import wrap

    def f():
        n = Net(seed)
        lathe_(n, [(.52, 0), (.55, .06), (.10, .10), (.10, .40), (.42, .44), (.44, .50), (0, .52)], '#8a6240', 'wood', seg=44, k=24, o=(0, -.55, 0))
        if jar:
            lathe_(n, [(.20, .52), (.24, .58), (.40, .82), (.38, 1.04), (.24, 1.18), (.26, 1.24), (.20, 1.22)], pot, 'skin', seg=48, k=36, o=(0, -.55, 0), tint=lambda a, h: lin(pot)*(.82+.25*(np.abs(((h*16) % 1)-.5) < .30))[..., None])
        else:
            lathe_(n, [(.18, .52), (.24, .56), (.44, .74), (.54, .92), (.52, .93), (.40, .76), (.0, .62)], pot, 'skin', seg=48, k=36, o=(0, -.55, 0))
        n.box((0, .30, .18), (.42, .28, .18), '#7a5638', 'wood', .03)
        for i in range(3):
            n.ball((.85+.05*i, -.35+.28*i, .12), (.16, .15, .12), pot, 'skin', 12)
        n.bake()
        char(0, .22, .30, 1.45, 0, robe, hat, hatc, hands=((-.32, -.52, .52), (.32, -.52, .52)), sit=True, belt='#8a5a3c')
    wrap(f, x, y, z, rz, s)


def crookedhall(x, y, z, s=1.0, seed=4):
    """구불구불한 나무를 다듬지 않고 그대로 기둥으로 세운 절집."""
    from craft import tiled_roof, ashlar
    from place import wrap

    def f():
        n = Net(seed)
        ashlar(n, 0, 0, 0, 2.1, 1.05, .34, seed, GRAN, True, .17)
        n.box((0, .08, .95), (1.62, .62, .62), '#b89a72', 'plaster', .01)
        for i in range(5):
            X = -1.72+.86*i
            for Y in (-.78, .78):
                k = (i*7+(Y > 0)*3) % 5
                P = smooth([(X, Y, .34), (X+.13*math.sin(k*2.1+1), Y, .66), (X-.12*math.sin(k*1.7+.6), Y, 1.02), (X+.05*math.sin(k), Y, 1.36), (X, Y, 1.62)], 6)
                n.tube(np.array(P), list(np.interp(LIN(0, 1, len(P)), LIN(0, 1, 5), [.135, .115, .125, .098, .092])), '#8a5a3a', 'wood', 12, bark=.16)
        for i in range(4):
            X = -1.29+.86*i
            n.box((X, -.56, .92), (.34, .02, .52), '#5f8a7a', 'wood', .01)
            for j in range(5):
                n.box((X-.24+.12*j, -.59, .98), (.012, .012, .42), '#c8b48a', 'wood', .003)
            for j in range(6):
                n.box((X, -.59, .62+.14*j), (.30, .012, .010), '#c8b48a', 'wood', .003)
        n.box((0, -.78, 1.62), (1.95, .075, .085), '#a8382c', 'wood', .015)
        n.box((0, .78, 1.62), (1.95, .075, .085), '#a8382c', 'wood', .015)
        for i in range(18):
            n.box((-1.87+.22*i, -.86, 1.72), (.07, .09, .06), ('#3f7a6a', '#a8382c')[i % 2], 'wood', .012)
        n.bake()
        tiled_roof(0, 0, 1.70, 2.35, 1.32, .95, 1.45, .32, tile='#4a525c')
    wrap(f, x, y, z, 0, s)


# ------------------------------------------------------------------ 고인돌, 무대, 전화기, 피아노, 높은 건물
def slabrock(n, c, size, col, seed=1, rx=0.0, ry=0.0, rz=0.0, bump=.10):
    """울퉁불퉁한 널돌 한 장."""
    a, b, h = size
    U, V = np.meshgrid(LIN(-pi, pi, 81), LIN(-pi/2, pi/2, 41), indexing='ij')
    p = lambda t, e: np.sign(t)*np.abs(t)**e
    X = a*p(np.cos(V), .32)*p(np.cos(U), .38)
    Y = b*p(np.cos(V), .32)*p(np.sin(U), .38)
    Z = h*p(np.sin(V), .42)
    f = fuzz(X*1.5+seed*3, Y*1.5+Z*2+seed, 1.6, 5, seed)
    k = 1+bump*2*(f-.5)
    X, Y, Z = X*k, Y*k, Z*(1+bump*3*(f-.5))
    G = np.stack([X, Y, Z], -1)
    for A, i, j in ((rx, 1, 2), (ry, 2, 0), (rz, 0, 1)):
        q = G.copy()
        q[..., i] = G[..., i]*math.cos(A)-G[..., j]*math.sin(A)
        q[..., j] = G[..., i]*math.sin(A)+G[..., j]*math.cos(A)
        G = q
    n.grid(G+np.array(c, float), shade(col, .50+.95*f), 'stone', flip=False)


def tabledolmen(x, y, z, s=1.0, seed=4, c='#8f897c'):
    """두 굄돌 위에 거대한 덮개돌을 얹은 탁자 모양 고인돌."""
    n = Net(seed)
    slabrock(n, (-1.15, .0, .98), (.20, .74, 1.14), mul(c, .92), 3, 0, .08, .06)
    slabrock(n, (1.15, .05, .96), (.21, .70, 1.12), mul(c, 1.02), 5, 0, -.07, -.08)
    slabrock(n, (0, .05, 2.34), (2.35, 1.02, .30), c, 7, .04, -.05, .05, .13)
    for i in range(22):
        t = 2*pi*i/22
        n.ball((2.0*math.cos(t)*n.r.uniform(.8, 1.1), 1.3*math.sin(t)*n.r.uniform(.8, 1.1), .05), (n.r.uniform(.10, .24), n.r.uniform(.08, .18), n.r.uniform(.05, .12)), mul(c, float(n.r.uniform(.8, 1.1))), 'stone', 9)
    for i in range(16):
        n.ball((n.r.uniform(-1.9, 1.9), n.r.uniform(-.7, .8), 2.63), (n.r.uniform(.12, .32), n.r.uniform(.08, .2), .03), '#6f8f44', 'grass', 8)
    put(n.bake(), x, y, z, 0, s)


def lakestage(x, y, z, s=1.0, seed=3, c='#e6e2d8'):
    """둥근 지붕이 조개처럼 열린 물 위의 무대."""
    n = Net(seed)
    lathe_(n, [(1.75, -.10), (1.80, .06), (1.78, .16), (0, .17)], '#a87c50', 'wood', seg=64, k=12, tint=lambda a, h: lin('#a87c50')*(.75+.35*(np.abs(((a*20/pi) % 1)-.5) < .45))[..., None])
    U, V = np.meshgrid(LIN(.06, pi-.06, 49), LIN(0, 1, 16), indexing='ij')
    for k, off in ((c, 0), (mul(c, .82), -.05)):
        R_ = 1.70+off-.10*V
        G = G_(R_*np.cos(U), .30+1.25*np.sin(U)*.55-.95*V*np.sin(U)**.6, .16+(1.95+off)*np.sin(U)**.8*(.55+.45*V))
        n.grid(G, shade(k, .85+.2*(np.abs(((U*10/pi) % 1)-.5) < .44)), 'plaster', flip=off == 0)
    for i in range(0, 49, 4):
        n.ball(tuple(G[i, -1]+np.array((0, -.05, .04))), .045, '#ffe2a0', 'glow', 8)
    for q in (-1, 1):
        n.box((q*1.25, .10, .52), (.17, .15, .36), '#26282c', 'glaze', .03)
        for h in (.36, .66):
            n.ball((q*1.25, -.04, h), (.10, .03, .10), '#5a6064', 'iron', 12)
    put(n.bake(), x, y, z, 0, s)


def bigphone(x, y, z, s=1.0, seed=3, lean=.42):
    """사람보다 큰 전화기. 화면에 알록달록한 그림 단추가 켜져 있다."""
    n = Net(seed)
    n.box((0, 0, 1.35), (.72, .075, 1.35), '#2a2f36', 'glaze', .06)
    U, V = np.meshgrid(LIN(-1, 1, 60), LIN(-1, 1, 110), indexing='ij')
    c = lin('#2f5f8a')*(1-(V+1)/2*.6)[..., None]+lin('#c8785a')*((V+1)/2*.6)[..., None]
    pal = ('#d85a4a', '#e8b84a', '#5fa86a', '#4a8fc8', '#a86ab8', '#e4e0d4', '#d8804a', '#4fb0b0')
    for i in range(4):
        for j in range(5):
            a, b = -.66+.44*i, .62-.34*j
            m = (np.abs(U-a) < .15)*(np.abs(V-b)*1.9 < .15*1.0)
            c = np.where((m > 0)[..., None], lin(pal[(i*3+j*2) % 8]), c)
    c = np.where(((np.abs(U) < .22) & (np.abs(V-.945) < .018))[..., None], lin('#15181c'), c)
    c = np.where(((np.abs(U) < .75) & (np.abs(V+.86) < .065))[..., None], lin('#e4e8ea')*.75, c)
    n.grid(G_(U*.655, -.078+0*U, 1.35+V*1.28), np.clip(c, 0, 1), 'glow', flip=False)
    for h, l in ((1.95, .12), (1.62, .20)):
        n.box((.73, 0, h), (.012, .03, l), '#8a9094', 'iron', .004)
    ob = n.bake()
    from mathutils import Matrix
    ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(-lean, 4, 'X') @ Matrix.Scale(s, 4)


def grandpiano(x, y, z, s=1.0, rz=0.0, c='#1f1f23', seed=3):
    """뚜껑을 연 까만 그랜드 피아노."""
    n = Net(seed)
    from shapely.geometry import Polygon
    P = np.array(smooth([(-1.0, -.55, 0), (1.0, -.55, 0), (1.0, .35, 0), (.72, .95, 0), (.20, 1.15, 0), (-.10, 1.75, 0), (-.55, 2.05, 0), (-.95, 1.85, 0), (-1.0, 1.2, 0)], 8))
    P = np.vstack([P, P[:1]])
    c0 = P.mean(0)
    for a, b, k in ((.78, 1.10, c),):
        n.grid(np.stack([P+np.array((0, 0, a)), P+np.array((0, 0, b))], 1), k, 'glaze', flip=False)
    n.grid(np.stack([c0+(P-c0)*u+np.array((0, 0, 1.02)) for u in LIN(0, .96, 6)], 1), '#a8743c', 'wood', flip=False)
    n.grid(np.stack([P+np.array((0, 0, 1.10)), c0+(P-c0)*.955+np.array((0, 0, 1.10))], 1), c, 'glaze', flip=True)
    for i in range(20):
        u = -.9+.092*i
        n.rods([(u, -.35, 1.05)], [(u*.6-.25, 1.55-.45*(u+.9)/1.8, 1.05)], .007, '#e0c070', 'gold', 4)
    a = 1.05                                                     # 세운 뚜껑
    L = c0+(P-c0)*1.02
    G = np.stack([np.stack([-1.0+(L[:, 0]+1.0)*u*math.cos(a), L[:, 1], 1.13+(L[:, 0]+1.0)*u*math.sin(a)], 1) for u in LIN(0, 1, 6)], 1)
    n.grid(G, c, 'glaze', flip=False)
    n.grid(G+np.array((.02, 0, -.01)), '#2c2c32', 'glaze', flip=True)
    n.box((0, -.74, .90), (1.0, .20, .09), c, 'glaze', .02)
    n.box((0, -.78, 1.005), (.88, .13, .018), '#ece6d8', 'glaze', .004)
    for i in range(35):
        if i % 7 not in (2, 6):
            n.box((-.85+.05*i+.025, -.745, 1.03), (.014, .085, .016), '#17171a', 'glaze', .003)
    n.box((0, -.52, 1.26), (.45, .02, .16), c, 'glaze', .01, 0, -.3)
    n.box((0, -.55, 1.28), (.30, .008, .12), '#ece6d8', 'cloth', .003, 0, -.3)
    for a, b in ((-.82, -.45), (.82, -.45), (-.62, 1.65)):
        lathe_(n, [(.05, 0), (.07, .05), (.05, .12), (.09, .60), (.10, .80)], c, 'glaze', o=(a, b, 0), seg=16, k=14)
    n.box((0, -1.42, .46), (.42, .20, .05), '#26262b', 'cloth', .03)
    for a in (-.34, .34):
        for b in (-1.55, -1.29):
            n.rods([(a, b, 0)], [(a, b, .44)], .03, c, 'glaze', 8)
    put(n.bake(), x, y, z, rz, s)


def skyline(P, seed=3):
    """높은 유리 건물들. (x, y, z, 가로, 세로, 높이, 비틀림)"""
    from houses import tower_
    n = Net(seed)
    G = ('#4f86a8', '#5f94a0', '#46789a', '#6f9aa8')
    for i, (x, y, z, w, d, h, *q) in enumerate(P):
        tower_(n, x, y, z, w, d, h, G[i % 4], ('#e6ebee', '#d8d2c4')[i % 2], seed+i, twist=q[0] if q else 0.0, taper=.12*(i % 3), roundness=.3*(i % 2), lit=.12)
    n.bake()


def pullnoodle(x, y, z, s=1.0, rz=0.0, seed=4):
    """밀가루 반죽을 죽죽 늘여 국수를 뽑는 요리사."""
    from place import wrap

    def f():
        char(0, 0, 0, 1.75, 0, '#ece8de', 'cap', '#ece8de', hands=((-.92, -.34, 1.26), (.92, -.34, 1.26)), pants='#3a4046', vest='#ece8de', beard=None, collar='#a8382c')
        n = Net(seed)
        for k in range(26):
            a = .035*(k % 6)-.09
            b = .30+.030*(k//2)+n.r.uniform(-.03, .03)
            P = [(-1.62+2*1.62*u, -.66+a*math.sin(pi*u)+.02*math.sin(u*12+k), 2.22-4*b*u*(1-u)*1.5) for u in LIN(0, 1, 23)]
            n.tube(np.array(P), .024, ('#f0e0b4', '#e8d49c')[k % 2], 'glaze', 6)
        for q in (-1, 1):
            n.ball((q*1.66, -.62, 2.26), (.13, .12, .14), '#f0e0b4', 'glaze', 12)
        n.bake()
    wrap(f, x, y, z, rz, s)


from models7 import *                                            # noqa: E402  일곱째 묶음
