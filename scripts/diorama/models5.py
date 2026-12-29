"""models5.py  실제 비율과 재질로 빚은 물건들(다섯째 묶음, 밀양·거제·양산·울산·제주). models4.py 끝에서 함께 불러온다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, ripe, limb
from figures import mul, char
from goods import tame, UPV, TOV
from models2 import G_, shade, lathe_, petals_, lattice_, deck_, XV, LIN, E, K, R, B, S, H, O


def rocky(n, c, P, W, k=0, seed=5, flat=.8, moss=None, bump=.34, fr=7, kind='stone', seg=61):
    """등뼈 P를 따라 울퉁불퉁한 바위 덩이를 더한다. W는 굵기들."""
    P = np.array(smooth(P, 14), float)
    m = len(P)
    t = LIN(0, 1, m)
    w = np.interp(t, LIN(0, 1, len(W)), W)
    d = nrm(np.gradient(P, axis=0))
    e = nrm(np.cross(d, np.array((.1, 1., .15))))
    f = np.cross(d, e)
    a = LIN(0, 2*pi, seg)
    q = fuzz(np.outer(t*fr, np.ones(seg))+k*3, np.cos(a)[None]*2+np.sin(a)[None]*1.3, 1.55, seed+k, 5)
    q[:, -1] = q[:, 0]
    R_ = w[:, None]*(1+bump*(q-.5))
    G = P[:, None]+(R_*np.cos(a))[..., None]*e[:, None]+(R_*flat*np.sin(a))[..., None]*f[:, None]
    T = lin(c)*(.56+.88*q)[..., None]
    if moss:
        g = np.clip((nrm(G-P[:, None])[..., 2]-.35)*2.2*(q > .47), 0, 1)
        T = T*(1-g[..., None])+lin(moss)*g[..., None]*(.7+.6*q)[..., None]
    n.grid(G, np.clip(T, 0, 1), kind, flip=True)


def drops(pts, r=.035, c='#cfe4ea'):
    """방울방울 맺힌 물."""
    n = Net(3)
    for x, y, z in pts:
        n.ball((x, y, z), (r, r, r*1.35), c, 'glass', 8)
    n.bake()


def stonefish(z, pts, seed=4, cols=('#5f625f', '#6f726c', '#525654')):
    """머리를 치켜들고 돌이 된 물고기 떼. 뾰족한 주둥이와 아가미 자국이 있다."""
    n = Net(seed)
    r = n.r
    for i, (x, y, s, a) in enumerate(pts):
        c = cols[i % len(cols)]
        o = np.array((x, y, float(z(x, y))-.05))
        d = np.array((math.cos(a), math.sin(a)*.9, 1.05))
        d /= np.linalg.norm(d)
        P = [o-d*.10*s, o+d*.30*s, o+d*.75*s, o+d*1.12*s, o+d*1.30*s]
        rocky(n, c, [tuple(p) for p in P], [.30*s, .40*s, .34*s, .19*s, .05*s], i, seed+i, .72, None, .22, 3, 'stone', 37)
        side = nrm(np.cross(d, (0, 0, 1.)))
        f = np.cross(side, d)
        for q in (-1, 1):
            n.ball(tuple(o+d*.98*s+side*q*.16*s+f*.10*s), .035*s, '#2a2a28', 'stone', 8)
            n.tube(np.array([o+d*(.72+.05*math.cos(v))*s+side*q*.30*s+f*.20*s*math.sin(v) for v in LIN(-1.4, 1.4, 9)]), .018*s, '#3a3c38', 'stone', 5)
    n.bake()


def mortarpool(x, y, z, s=1.0, seed=4, c='#c4bfb2'):
    """하얀 바위가 절구처럼 파인 못. 위에서 물이 떨어진다."""
    n = Net(seed)
    a, q = LIN(0, 2*pi, 121), LIN(0, 1, 40)
    prof = np.interp(q, [0, .40, .48, .62, .80, 1], [-.55, -.35, .25, .62, .50, -.05])
    f = fuzz(np.outer(q, np.cos(a))*3+4, np.outer(q, np.sin(a))*3, 1.5, seed, 5)
    back = np.clip(np.sin(a), 0, 1)
    R_ = 2.45*q[:, None]*(1+.10*(f-.5))
    Zz = prof[:, None]*(1+.95*back*np.clip((q[:, None]-.40)*3, 0, 1))+.16*(f-.5)*np.clip(q[:, None]*3-1, 0, 1)
    T = lin(c)*(.62+.72*f)[..., None]
    T = np.where((q[:, None] < .47)[..., None], T*lin('#9ab8b4')*1.1, T)
    n.grid(G_(R_*np.cos(a), .80*R_*np.sin(a), Zz), np.clip(T, 0, 1), 'granite', flip=False)
    p = LIN(0, 1.06, 14)
    n.grid(G_(np.outer(p, np.cos(a)), .80*np.outer(p, np.sin(a)), .10+.012*np.sin(np.outer(p, np.cos(a))*12)), shade('#2f7a80', .62+.85*fuzz(np.outer(p, np.cos(a))*2, np.outer(p, np.sin(a))*2, 1.5, 6, 4)), 'water', flip=False)
    put(n.bake(), x, y, z, 0, s)


def shades(x, y, z, s=1.0, c='#1f1d22'):
    """까만 안경."""
    n = Net(2)
    for q in (-1, 1):
        n.ball((q*.17, 0, 0), (.145, .035, .115), c, 'glass', 18)
    n.rods([(-.05, -.01, .03)], [(.05, -.01, .03)], .022, c, 'glaze', 7)
    for q in (-1, 1):
        n.rods([(q*.31, 0, .03)], [(q*.40, .22, .05)], .018, c, 'glaze', 6)
    put(n.bake(), x, y, z, 0, s)


def windmill(x, y, z, s=1.0, a=.35, seed=4, wall='#d8d2c4', cap='#8a4a3a', sail='#e4dcc8'):
    """바람을 받아 도는 네덜란드식 풍차."""
    n = Net(seed)
    r = n.r
    A, V = np.meshgrid(LIN(0, 2*pi, 81), LIN(0, 1, 40), indexing='ij')
    k = np.cos(pi/8)/np.cos(np.mod(A, pi/4)-pi/8)
    w = (1.0-.40*V)*k
    f = fuzz(A*3, V*6, 1.5, 4, 5)
    n.grid(G_(w*np.cos(A), w*np.sin(A), 2.6*V), shade(wall, .74+.42*f-.10*(np.abs(((V*13) % 1)-.5) > .44)), 'plaster', flip=False)
    n.tube(np.array([(1.06*math.cos(t), 1.06*math.sin(t), 1.0) for t in LIN(0, 2*pi, 41)]), .045, '#8a6240', 'wood', 8, cap=False)
    for i in range(20):
        t = 2*pi*i/20
        n.rods([(1.10*math.cos(t), 1.10*math.sin(t), 1.0)], [(1.10*math.cos(t), 1.10*math.sin(t), 1.30)], .020, '#a8805a', 'wood', 5)
    n.tube(np.array([(1.10*math.cos(t), 1.10*math.sin(t), 1.30) for t in LIN(0, 2*pi, 41)]), .026, '#a8805a', 'wood', 6, cap=False)
    lathe_(n, [(.70, 2.56), (.74, 2.64), (.66, 2.92), (.42, 3.20), (.06, 3.34), (0, 3.36)], cap, 'tile', seg=50, k=30, tint=lambda a, h: lin(cap)*(.72+.42*(np.abs(((h*15) % 1)-.5) < .33))[..., None])
    n.box((0, -.99, .42), (.24, .05, .42), '#6a4a34', 'wood', .012)
    for h, q in ((1.72, .0), (2.18, .0)):
        w_ = 1.0-.40*h/2.6
        n.box((0, -w_*.985, h), (.13, .035, .16), '#5f7f88', 'glass', .008)
        n.box((0, -w_*1.01, h), (.16, .02, .020), '#e4dcc8', 'wood', .003)
        n.box((0, -w_*1.01, h), (.018, .02, .18), '#e4dcc8', 'wood', .003)
    o = np.array((0, -.86, 2.90))
    n.rods([(0, -.45, 2.88)], [tuple(o-(0, .06, 0))], .085, '#6a4a34', 'wood', 12)
    for i in range(4):
        t = a+i*pi/2
        d, e = np.array((math.cos(t), 0, math.sin(t))), np.array((-math.sin(t), 0, math.cos(t)))
        n.rods([tuple(o)], [tuple(o+d*1.85)], .040, '#6a4a34', 'wood', 8)
        for u in LIN(.35, 1.80, 9):
            n.rods([tuple(o+d*u)], [tuple(o+d*u+e*.40)], .014, '#8a6240', 'wood', 5)
        n.rods([tuple(o+d*.35+e*.40)], [tuple(o+d*1.80+e*.40)], .016, '#8a6240', 'wood', 5)
        U, V = np.meshgrid(LIN(.42, 1.76, 16), LIN(.04, .38, 8), indexing='ij')
        n.grid(o+d*U[..., None]+e*V[..., None]+np.stack([0*U, .02+.05*np.sin((V-.04)/.34*pi), 0*U], -1), shade(sail, .84+.2*np.sin(U*14)), 'cloth', flip=False)
        n.grid(o+d*U[..., None]+e*V[..., None]+np.stack([0*U, .01+.05*np.sin((V-.04)/.34*pi), 0*U], -1), shade(sail, .9), 'cloth', part=n.p, flip=True)
    n.ball(tuple(o-(0, .06, 0)), .10, '#4a3a2e', 'wood', 12)
    put(n.bake(), x, y, z, 0, s)


def geodome(x, y, z, s=1.0, seed=4, open_=True):
    """세모 유리 수천 장을 이어 붙인 커다란 온실. 앞을 열어 속의 정글이 보인다."""
    import bpy, bmesh
    n = Net(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    ed = []
    for e in bm.edges:
        p, q = (np.array(v.co) for v in e.verts)
        if min(p[2], q[2]) > -.10:
            ed.append((p, q))
    for f in bm.faces:
        P = [np.array(v.co) for v in f.verts]
        c = sum(P)/3
        if c[2] < -.05 or (open_ and c[1] < -.05 and c[2] < .78 and abs(c[0]) < .92):
            continue
        G = np.array(P)*np.array((2.7, 2.1, 2.45))
        w = lin('#7fb0b4')*(.72+.45*random.Random(int(c[0]*999+c[2]*77)).random())
        n.raw(G, nrm(G), np.array([[0, 1, 2]]), tuple(np.clip(w, 0, 1)), 'glass', n.p+1)
    bm.free()
    k = np.array((2.72, 2.12, 2.47))
    n.rods([tuple(p*k) for p, q in ed], [tuple(q*k) for p, q in ed], .026, '#d4d8d8', 'iron', 5)
    n.tube(np.array([(2.74*math.cos(t), 2.14*math.sin(t), .03) for t in LIN(0, 2*pi, 61)]), .10, '#b8b2a4', 'granite', 8, cap=False)
    put(n.bake(), x, y, z, 0, s)


def goliath(x, y, z, s=1.0, c='#c8792c', w=2.9, h=4.0):
    """조선소의 문처럼 생긴 큰 기중기."""
    n = Net(4)
    n.box((0, 0, h), (w+.35, .30, .22), c, 'glaze', .03)
    n.box((0, -.31, h), (w*.9, .012, .10), '#e4dcc8', 'glaze', .003)
    for q in (-1, 1):
        for a, b in ((-.55, -.12), (.55, .12)):
            n.rods([(q*w, a*1.15, .1)], [(q*w, b*1.2, h-.2)], .10, c, 'glaze', 11)
        n.box((q*w, 0, .12), (.18, .85, .11), '#4a5054', 'iron', .03)
        for i in range(4):
            n.rods([(q*w-.12, -.6+.4*i, .06)], [(q*w+.12, -.6+.4*i, .06)], .085, '#2f3236', 'iron', 12)
        for t in (.35, .65):
            n.rods([(q*w, -.63*(1-t)-.14*t, .1+t*(h-.3))], [(q*w, .63*(1-t)+.14*t, .1+t*(h-.3))], .05, c, 'glaze', 8)
    n.box((.35, 0, h+.30), (.45, .34, .13), '#5f6468', 'iron', .02)
    for u in (-.15, .15):
        n.rods([(.35+u, 0, h-.2)], [(.35+u, 0, 1.95)], .014, '#4a5054', 'iron', 5)
    n.box((.35, 0, 1.90), (.26, .12, .08), '#d0a23c', 'glaze', .02)
    n.tube(np.array([(.35+.12*math.sin(t), 0, 1.70-.12*math.cos(t)) for t in LIN(-.6, 3.6, 16)]), .035, '#5f6468', 'iron', 8)
    put(n.bake(), x, y, z, 0, s)


def shipbuild(x, y, z, s=1.0, seed=4, c='#7a3428'):
    """짓는 중인 큰 배. 뒤쪽은 갈비뼈처럼 뼈대가 드러나 있고 앞쪽은 철판을 붙였다."""
    n = Net(seed)
    r = n.r
    L = 2.9
    sec = lambda u: .80*np.interp(u, [-1, -.9, -.6, .5, .82, 1], [.50, .80, 1, 1, .62, .04])
    A = LIN(-pi/2, pi/2, 25)
    for i in range(15):                                          # 늑골
        u = -1+1.05*i/14
        w = float(sec(u))
        P = np.array([(u*L, w*math.sin(a), .20+1.35*(1-math.cos(a))**.55) for a in A])
        n.tube(P, .045, '#8f4a34', 'iron', 7)
    for h in (.55, .95, 1.35):
        for q in (-1, 1):
            n.tube(np.array([(u*L, q*float(sec(u))*min(1, (h/1.55)**.25), .2+h) for u in LIN(-1, .05, 16)]), .030, '#8f4a34', 'iron', 6)
    U, V = np.meshgrid(LIN(-.02, 1, 60), LIN(0, 1, 20), indexing='ij')
    for q in (-1, 1):
        w = sec(U)*np.sin(V*pi/2)**.55
        plate = (np.abs(((U*9) % 1)-.5) > .465) | (np.abs(((V*5) % 1)-.5) > .465)
        T = np.where((V < .34)[..., None], lin(c), lin('#34507a'))*(.80+.35*fuzz(U*7, V*4, 1.5, 4, 4))[..., None]
        T = np.where(plate[..., None], T*.60, T)
        n.grid(G_(U*L*(1+.06*V*np.clip(U-.6, 0, 1)*2.5), q*w, .20+1.55*V+.22*np.clip(U-.6, 0, 1)*V), np.clip(T, 0, 1), 'glaze', flip=q > 0)
    n.grid(G_(U[:, :2]*L, np.concatenate([-sec(U[:, :1]), sec(U[:, :1])], 1), 1.72+.22*np.clip(U[:, :2]-.6, 0, 1)), '#6f7a80', 'iron', flip=False)
    n.box((.55, 0, 2.05), (.42, .55, .36), '#d8d4c8', 'glaze', .02)
    for i in range(4):
        n.box((.28+.18*i, -.56, 2.16), (.055, .012, .07), '#5f7f88', 'glass', .006)
    for i in range(9):                                           # 받침목
        n.box((-L*.9+L*1.8*i/8, 0, .10), (.12, .55, .11), '#8a6240', 'wood', .02)
    for u in (-1.02, -.55, -.08):                                # 비계
        for q in (-1, 1):
            n.rods([(u*L, q*1.02, 0)], [(u*L, q*1.02, 2.0)], .028, '#c8a03c', 'iron', 6)
    for h in (.8, 1.5):
        n.box((-.55*L, -1.02, h), (.52*L, .16, .025), '#a8804e', 'wood', .006)
    put(n.bake(), x, y, z, 0, s)


def sparks(pts, seed=4, m=70, c='#fbd98a'):
    """튀는 불꽃."""
    n = Net(seed)
    r = n.r
    for x, y, z in pts:
        n.ball((x, y, z), .075, '#fdf4d0', 'glow', 10)
        for i in range(m):
            d = nrm(r.normal(0, 1, 3)+(0, -.4, .3))
            L = abs(r.normal(0, .42))
            p = np.array((x, y, z))+d*L-(0, 0, .55*L*L)
            n.rods([tuple(p)], [tuple(p+d*.05)], .012, c if i % 3 else '#f0a040', 'glow', 4)
    n.bake()


def stonefort(x, y, z, s=1.0, seed=4):
    """네모난 돌을 하나씩 쌓아 올린 바닷가 성. 층마다 난간과 창이 다르다."""
    n = Net(seed)
    r = n.r

    def bricks(cx, cy, w, d, h0, h1, notch=True):
        n.box((cx, cy, (h0+h1)/2), (w-.03, d-.03, (h1-h0)/2), '#7d7466', 'stone', .01)
        q = .185
        for j in range(int((h1-h0)/q)):
            for face in ((0, -1), (1, 0), (-1, 0)):
                L = w if face[1] else d
                u = -L+(.10 if j % 2 else 0)
                while u < L-.05:
                    k = min(r.uniform(.24, .40), L-u)
                    a = (cx+u+k/2, cy-d) if face[1] else (cx+face[0]*w, cy+u+k/2)
                    g = (k/2-.010, .055) if face[1] else (.055, k/2-.010)
                    n.box((a[0], a[1], h0+q*(j+.5)), (g[0], g[1], q/2-.010), tuple(np.clip(lin(('#b8ab94', '#a89a82', '#c4b8a2', '#9a8c76')[int(r.integers(4))])*r.uniform(.82, 1.15), 0, 1)), 'stone', .018)
                    u += k
        if notch:
            m = int(2*w/.42)
            for i in range(m):
                n.box((cx-w+.21+.42*i, cy-d, h1+.11), (.13, .10, .12), '#b0a28a', 'stone', .02)
    bricks(0, 0, 2.2, .95, 0, 1.3)
    bricks(-1.15, .15, .80, .80, 1.3, 2.5)
    bricks(.95, .25, .95, .65, 1.3, 1.95)
    bricks(-1.35, .30, .50, .50, 2.5, 3.3)
    for a, h, w in ((-.15, .0, .30), (1.35, .0, .24)):
        A = LIN(0, pi, 15)
        n.box((a, -1.01, h+.34), (w, .02, .34), '#2f2822', 'stone', .01)
        n.ball((a, -1.0, h+.68), (w, .025, w*.9), '#2f2822', 'stone', 16)
        for i in range(9):
            t = pi*(i+.5)/9
            n.box((a+(w+.07)*math.cos(t), -1.04, h+.68+(w*.9+.07)*math.sin(t)), (.075, .05, .055), '#c4b8a2', 'stone', .015, 0, -t+pi/2)
    for a, b, h in ((-1.15, -.67, 1.95), (.95, -.42, 1.62)):
        n.box((a, b, h), (.13, .02, .20), '#2f2822', 'stone', .01)
    put(n.bake(), x, y, z, 0, s)


def bigpebbles(z, pts, seed=4):
    """파도에 닳아 반들반들한 까만 몽돌."""
    n = Net(seed)
    r = n.r
    for i, (x, y, s) in enumerate(pts):
        U, A = np.meshgrid(LIN(-pi/2, pi/2, 24), LIN(0, 2*pi, 41), indexing='ij')
        f = fuzz(A*1.4+i, U*2, 1.5, seed+i, 3)
        f[:, -1] = f[:, 0]
        k = s*(1+.10*(f-.5))
        a = r.uniform(0, pi)
        X, Y = k*np.cos(U)*np.cos(A), .74*k*np.cos(U)*np.sin(A)
        c = ('#3a3c42', '#4a4c50', '#2f3238', '#5a5c5e')[i % 4]
        T = lin(c)*(.75+.5*f)[..., None]
        if i % 3 == 0:                                           # 하얀 줄무늬
            T = np.where((np.abs(X*.8+U*.4*s-.1*s) < .045*s)[..., None], lin('#b8b4a8'), T)
        n.grid(G_(x+X*math.cos(a)-Y*math.sin(a), y+X*math.sin(a)+Y*math.cos(a), float(z(x, y))+.42*s+.50*k*np.sin(U)), np.clip(T, 0, 1), 'glaze', flip=True)
    n.bake()


def dragstone(x, y, z, s=1.0, seed=4):
    """통나무를 깔고 밧줄로 끄는 큰 돌."""
    n = Net(seed)
    rocky(n, '#a89c88', [(-1.15, 0, .86), (-.4, 0, .92), (.4, 0, .90), (1.15, 0, .84)], [.45, .60, .62, .44], 0, 5, .74, None, .20, 4)
    for i in range(7):
        u = -1.5+.5*i
        n.rods([(u, -.80, .16)], [(u, .80, .16)], .155, ('#8f6c48', '#7d5c3c', '#a07a50')[i % 3], 'wood', 14)
        for q in (-.80, .80):
            n.rods([(u, q*.995, .16)], [(u, q*1.01, .16)], .13, '#c8a474', 'wood', 14)
    for q in (-.30, .30):
        P = np.array(smooth([(-1.05, q, .95), (-2.0, q*1.1, .82), (-3.0, q*1.2, .95)], 9))
        n.tube(P, .040, '#c8b890', 'straw', 7)
        n.tube(np.array([(.1+q, .62*math.cos(t), .92+.50*math.sin(t)) for t in LIN(0, 2*pi, 25)]), .040, '#c8b890', 'straw', 7, cap=False)
    put(n.bake(), x, y, z, 0, s)


def cabin(x, y, z, s=1.0, seed=4, star=True):
    """통나무를 귀 맞춰 쌓은 숲속 집. 다락 창에서 별을 본다."""
    n = Net(seed)
    r = n.r
    for j in range(9):
        for q in (-1, 1):
            n.rods([(-1.30, q*.82, .12+.165*j)], [(1.30, q*.82, .12+.165*j)], .088, ('#9a7448', '#86633e', '#a8804e')[(j+(q > 0)) % 3], 'wood', 11)
            n.rods([(q*1.16, -.98, .20+.165*j)], [(q*1.16, .98, .20+.165*j)], .088, ('#86633e', '#a8804e', '#9a7448')[j % 3], 'wood', 11)
    for j in range(6):                                           # 박공
        w = 1.12*(1-j/6)
        for q in (-1, 1):
            n.rods([(q*1.16, -.80*(1-j/6.4), 1.70+.155*j)], [(q*1.16, .80*(1-j/6.4), 1.70+.155*j)], .080, ('#9a7448', '#86633e')[j % 2], 'wood', 10)
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(-1.48, 1.48, 50), LIN(0, 1, 24), indexing='ij')
        G = G_(U, q*1.12*V, 2.72-1.05*V)
        T = lin('#6a4a3a')*(.70+.40*(np.abs(((V*8+.0) % 1)-.5) < .40)+.22*fuzz(U*9, V*8, 1.5, 4, 3))[..., None]
        n.grid(G, np.clip(T, 0, 1), 'wood', flip=q > 0)
        n.grid(G-(0, 0, .07), '#4a3428', 'wood', part=n.p, flip=q < 0)
    n.box((-.35, -.93, .52), (.27, .05, .48), '#6a4a34', 'wood', .015)
    n.ball((-.18, -.99, .52), .03, '#c9a03c', 'gold', 8)
    n.box((.55, -.92, .82), (.30, .05, .25), '#f0d090', 'glow', .012)
    for a, b in ((.30, .022), (.022, .25)):
        n.box((.55, -.975, .82), (a, .015, b), '#d8ccb0', 'wood', .004)
    n.box((.25, -.50, 2.42), (.30, .22, .24), '#8a6240', 'wood', .02)
    n.box((.25, -.73, 2.42), (.20, .015, .15), '#f0d090', 'glow', .006)
    n.box((-.85, .35, 2.75), (.14, .14, .42), '#8f7f70', 'stone', .02)
    for i in range(3):
        n.box((-.35, -1.10-.13*i, .12-.04*i), (.42, .08, .035), '#a8804e', 'wood', .01)
    put(n.bake(), x, y, z, 0, s)


def horncup(x, y, z, s=1.0, seed=4):
    """수레바퀴가 달린 뿔 모양 토기 잔."""
    n = Net(seed)
    c = '#6f6a64'
    for q in (-1, 1):
        P = np.array(smooth([(q*.10, 0, .92), (q*.55, 0, 1.0), (q*1.05, 0, 1.35), (q*1.35, 0, 1.95)], 14))
        m = len(P)
        w = LIN(.13, .36, m)
        d = nrm(np.gradient(P, axis=0))
        e = np.array((0, 1., 0))
        f = np.cross(d, e)
        a = LIN(0, 2*pi, 41)
        t = LIN(0, 1, m)
        G = P[:, None]+(w[:, None]*np.cos(a))[..., None]*e+(w[:, None]*np.sin(a))[..., None]*f[:, None]
        T = lin(c)*(.68+.55*fuzz(np.outer(t*7, np.ones(41)), np.cos(a)[None]*2, 1.5, 4+q, 5))[..., None]
        T = np.where((np.abs(((t*11) % 1)-.5) < .13)[:, None, None], T*.65, T)
        n.grid(G, np.clip(T, 0, 1), 'stone', flip=q < 0)
        n.grid(P[-1]+(np.outer(LIN(0, w[-1]*.9, 6), np.cos(a)))[..., None]*e+(np.outer(LIN(0, w[-1]*.9, 6), np.sin(a)))[..., None]*f[-1]-d[-1]*.06, '#2f2c28', 'stone', flip=q > 0)
        n.tube(P[-1]+(w[-1]*np.cos(a))[:, None]*e+(w[-1]*np.sin(a))[:, None]*f[-1], .035, c, 'stone', 7, cap=False)
    lathe_(n, [(.50, 0), (.42, .22), (.20, .62), (.16, .80), (.22, .92), (0, .98)], c, 'stone', seg=44, k=36, tint=lambda a, h: lin(c)*(.72+.5*fuzz(a*3, h*5, 1.5, 5, 4))[..., None])
    for q in (-1, 1):
        o = np.array((0, q*.52, .50))
        n.tube(np.array([o+(.48*math.cos(t), 0, .48*math.sin(t)) for t in LIN(0, 2*pi, 41)]), .075, mul(c, .9), 'stone', 9, cap=False)
        for i in range(6):
            t = pi*i/3
            n.rods([tuple(o)], [tuple(o+(.45*math.cos(t), 0, .45*math.sin(t)))], .038, mul(c, .9), 'stone', 7)
        n.ball(tuple(o), .10, mul(c, .8), 'stone', 11)
    n.rods([(0, -.62, .50)], [(0, .62, .50)], .06, mul(c, .8), 'stone', 9)
    put(n.bake(), x, y, z, 0, s)


def skier(x, y, z, s=1.0, rz=0.0, coat='#a8382c', hat='cap', hc='#e0d8c4', lean=.28, pants='#34507a', snowboard=False):
    """눈비탈을 미끄러져 내려오는 사람."""
    import models as M
    n = Net(3)
    if snowboard:
        U, V = np.meshgrid(LIN(-.95, .95, 40), LIN(-1, 1, 8), indexing='ij')
        n.grid(G_(U, V*.17*(1-.35*np.abs(U)**6), .05+.16*np.clip(np.abs(U)-.68, 0, 1)**1.3*3), shade('#c8a03c', .9+.15*(np.abs(((U*4) % 1)-.5) < .2)), 'glaze', flip=False)
    else:
        for q in (-1, 1):
            U, V = np.meshgrid(LIN(-1.15, .95, 40), LIN(-1, 1, 6), indexing='ij')
            n.grid(G_(U, q*.17+V*.065, .04+.30*np.clip(-U-.80, 0, 1)**1.2*2.2), '#c8a03c', 'glaze', flip=False)
            n.grid(G_(U, q*.17+V*.065, .015+.30*np.clip(-U-.80, 0, 1)**1.2*2.2), '#7a5a24', 'glaze', part=n.p, flip=True)
        for q in (-1, 1):
            n.rods([(-.30, q*.62, .88)], [(.62, q*.72, .02)], .020, '#4a5054', 'iron', 6)
            n.tube(np.array([(.56+.07*math.cos(t), q*.71+.07*math.sin(t), .09) for t in LIN(0, 2*pi, 17)]), .010, '#c8a03c', 'iron', 4, cap=False)
    put(n.bake(), x, y, z, rz, s)
    M.pose(lambda: char(0, 0, 0, 1.0, 0, coat, hat, hc, hands=((-.58, -.42, .88), (.58, -.42, .88)), pants=pants), x, y, z+.06*s, rx=lean, rz=rz-.6, s=s)


def chairlift(a, b, z, n_=4, c='#a8382c'):
    """눈밭 위로 의자가 줄지어 오르는 승강기."""
    a, b = np.array(a, float), np.array(b, float)
    n = Net(3)
    for t in (.0, .5, 1.0):
        p = a+(b-a)*t
        n.rods([(p[0], p[1], float(z(p[0], p[1]))-.1)], [tuple(p+(0, 0, .1))], .075, '#8a9094', 'iron', 11)
        n.box(tuple(p+(0, 0, .08)), (.10, .42, .04), '#8a9094', 'iron', .01)
    for q in (-.36, .36):
        n.tube(np.array([a+(b-a)*t+(0, q, .12-.14*math.sin(2*pi*t)**2) for t in LIN(0, 1, 40)]), .018, '#4a5054', 'iron', 5)
    for i in range(n_):
        t = (i+.6)/n_
        for q in (-.36, .36):
            o = a+(b-a)*((t+(.12 if q > 0 else 0)) % 1)+(0, q, .06)
            n.tube(np.array([o, o-(0, 0, .45), o-(-.10, 0, .62)]), .016, '#5f666a', 'iron', 5)
            n.box(tuple(o-(0, 0, .72)), (.13, .20, .025), c, 'glaze', .008)
            n.box(tuple(o-(-.13, 0, .57)), (.02, .20, .13), c, 'glaze', .008)
    n.bake()


def booktower(x, y, z, s=1.0, seed=4):
    """굴뚝을 바꾼 아주 높은 전망 탑. 둘레를 책장이 감싸고 올라간다."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(.62, 0), (.50, 1.4), (.42, 3.6)], '#c9c4b8', 'plaster', seg=60, k=30)
    for j in range(6):
        for i in range(26):
            t = 2*pi*i/26+j*.4
            if math.sin(t) > .35:
                continue
            h = .28+.52*j
            w = .62-.20*min(1, h/3.6)**.8
            c = ('#8a3a34', '#34507a', '#c8a03c', '#5f7a4a', '#6a4a6a', '#a8704a')[int(r.integers(6))]
            hh = r.uniform(.13, .20)
            n.box(((w+.07)*math.cos(t), (w+.07)*math.sin(t), h+hh), (.055, .075, hh), tuple(np.clip(lin(c)*r.uniform(.8, 1.2), 0, 1)), 'cloth', .008, t+pi/2)
        h = .26+.52*j
        w = .62-.20*min(1, h/3.6)**.8
        n.tube(np.array([((w+.09)*math.cos(t), (w+.09)*math.sin(t), h) for t in LIN(0, 2*pi, 41)]), .035, '#8a6240', 'wood', 7, cap=False)
    deck_(n, 3.55, .95, roof='#5f7f98')
    put(n.bake(), x, y, z, 0, s)


def kochia(z, pts, seed=4, cols=('#a8384a', '#c04a5c', '#8f2f44')):
    """가을이면 붉게 물드는 동그란 댑싸리."""
    n = Net(seed)
    r = n.r
    for i, (x, y, k) in enumerate(pts):
        o = np.array((x, y, float(z(x, y))+.42*k))
        n.ball(tuple(o), (.44*k, .42*k, .46*k), mul(cols[2], .7), 'leaf', 20)
        m = int(1300*k*k)
        d = nrm(r.normal(0, 1, (m, 3)))
        d = d[d[:, 2] > -.75]
        n.leaves(o+d*(.45, .43, .48)*k, nrm(d+(0, 0, .7)), .17*k**.5, np.clip(tone_(cols, len(d), r), 0, 1), 'leaf', None, .5, wide=.10)
    n.bake()


def stupa(x, y, z, s=1.0, c='#bcb29e', seed=4):
    """층층의 돌단 위에 종 모양 사리탑을 모신 금강계단."""
    n = Net(seed)
    r = n.r
    for w, h0, h1 in ((2.1, 0, .34), (1.45, .34, .66)):
        n.box((0, 0, (h0+h1)/2), (w, w*.80, (h1-h0)/2), c, 'granite', .02)
        m = int(w/.33)*2
        for i in range(m):
            a = -w+w*2*(i+.5)/m
            n.box((a, -w*.80-.012, (h0+h1)/2), (w/m*.80, .016, (h1-h0)*.30), mul(c, .82), 'granite', .01)
        n.box((0, 0, h1+.02), (w+.06, w*.80+.06, .035), mul(c, 1.05), 'granite', .012)
        for i in range(m//2+1):
            for q in (-1,):
                a = -w+2*w*i/(m//2)
                n.box((a, q*w*.80, h1+.20), (.045, .045, .17), mul(c, 1.02), 'granite', .01)
        n.rods([(-w, -w*.80, h1+.28)], [(w, -w*.80, h1+.28)], .035, mul(c, 1.02), 'granite', 7)
    lathe_(n, [(.56, .66), (.62, .72), (.50, .80), (.52, .86), (.50, 1.30), (.40, 1.62), (.20, 1.80), (.10, 1.86), (.17, 1.92), (.10, 2.00), (.13, 2.06), (.02, 2.24), (0, 2.25)], c, 'granite', seg=60, k=70, tint=lambda a, h: lin(c)*(.72+.45*fuzz(a*3, h*5, 1.5, 4, 5)-.16*((np.abs(h-1.12) < .02) | (np.abs(h-1.20) < .02)))[..., None])
    for i in range(12):
        t = 2*pi*i/12
        n.ball((.55*math.cos(t), .55*math.sin(t), .76), (.12, .07, .10), mul(c, 1.06), 'granite', 10)
    put(n.bake(), x, y, z, 0, s)


def bigonggi(x, y, z, s=1.0, seed=4, c='#5f3422', lid=True):
    """사람보다 큰 옹기. 잿물이 흐르고 손으로 훑은 무늬가 있다."""
    n = Net(seed)
    swirl = lambda a, h: np.abs(np.sin(a*5+1.6*np.sin(a*2))*.10+1.55-h) < .045
    lathe_(n, [(.62, 0), (.70, .05), (1.02, .60), (1.20, 1.20), (1.12, 1.78), (.86, 2.20), (.80, 2.30), (.94, 2.36), (.96, 2.44), (.84, 2.45)], c, 'glaze', seg=90, k=80,
           tint=lambda a, h: np.where((swirl(a, h) | swirl(a+.3, h+.16))[..., None], lin('#8a5a38'), lin(c)*(.72+.55*fuzz(a*3, h*3, 1.5, 4, 5)+.10*np.sin(h*46))[..., None]))
    if lid:
        lathe_(n, [(1.02, 2.42), (1.04, 2.48), (.80, 2.62), (.30, 2.74), (.16, 2.78), (.20, 2.90), (0, 2.94)], mul(c, .9), 'glaze', seg=70, k=30)
    for q in (-1, 1):
        n.tube(np.array([(q*(1.12+.12*math.sin(t)), -.30+.30*math.cos(t)*.0-.12*math.cos(t), 1.70+.0*t+.03*math.cos(t)) for t in LIN(0, pi, 12)]), .06, mul(c, .9), 'glaze', 8)
    put(n.bake(), x, y, z, 0, s)


def whalerock(x, y, z, s=1.0, seed=4, c='#a08a72'):
    """고래와 사람, 사냥배를 쪼아 새긴 바위 절벽."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(-1, 1, 150), LIN(0, 1, 90), indexing='ij')
    f = fuzz(U*4, V*4, 1.55, seed, 6)
    W, H_ = 2.7*(1-.06*V)+.0, 2.75
    top = H_*(1+.10*(fuzz(U[:, :1]*2.5, U[:, :1]*0, 1.5, 9, 4)-.5)*2-.10*np.abs(U[:, :1])**3)
    X, Z_ = U*W, V*top
    mask = np.zeros(U.shape, bool)

    def whale(cx, cz, L, a, k=1):
        ca, sa = math.cos(a), math.sin(a)
        u, v = ((X-cx)*ca+(Z_-cz)*sa)/L*k, (-(X-cx)*sa+(Z_-cz)*ca)/L
        body = np.abs(v) < .17*np.sqrt(np.clip(1-((u+.10)/.72)**2, 0, 1))*(1-.35*u)
        tail = (u > .50) & (u < .84) & (np.abs(v) < (u-.46)*.95) & (np.abs(v) > (u-.70)*1.1)
        fin = (np.abs(u+.15+v*.7) < .055) & (v > -.34) & (v < -.12)
        return body | tail | fin

    def man(cx, cz, h):
        u, v = (X-cx)/h, (Z_-cz)/h
        return (np.hypot(u, v-.42) < .10) | ((np.abs(u) < .055) & (v > -.10) & (v < .34)) | ((np.abs(v-.22) < .035) & (np.abs(u) < .26)) | ((np.abs(np.abs(u)-(.02-.45*v)) < .045) & (v > -.45) & (v < -.05))
    for q in ((-1.35, 1.75, .95, .55, 1), (-.10, 1.50, 1.10, -.35, 1), (1.35, 1.80, .85, .30, -1), (-1.55, .85, .70, .0, -1), (1.60, .80, .75, .15, 1)):
        mask |= whale(*q)
    for q in ((-.55, .75, .62), (.55, .62, .55), (2.15, 1.45, .50), (-2.2, 1.55, .50)):
        mask |= man(*q)
    boat_ = (np.abs(Z_-.42-.18*((X-.05)/.62)**2) < .055) & (np.abs(X-.05) < .62)
    for k in range(6):
        boat_ |= (np.abs(X-(-.38+.17*k)) < .028) & (Z_ > .45) & (Z_ < .66)
    mask |= boat_
    crack = np.abs(fuzz(U*3.2+2, V*3.2, 1.6, 12, 4)-.5) < .010
    T = lin(c)*(.60+.78*f)[..., None]
    T = np.where(crack[..., None], T*.55, T)
    T = np.where(mask[..., None], lin('#e0d2ba')*(.86+.25*f)[..., None], T)
    Y = -.30+.18*(f-.5)+.28*V**2+.05*mask+.16*np.abs(U)**4
    n.grid(G_(X, Y, Z_), np.clip(T, 0, 1), 'stone', flip=False)
    q = LIN(0, 1, 14)
    U2, Q = np.meshgrid(LIN(-1, 1, 150), q, indexing='ij')
    f2 = fuzz(U2*4, Q*2, 1.5, 7, 5)
    n.grid(np.stack([X[:, -1:]+0*Q, Y[:, -1:]+1.15*Q, top+.10*(f2-.5)+.12*np.sin(Q*pi)], -1), shade('#7a8f4a', .60+.8*f2), 'grass', flip=False)
    for k, fl in ((0, False), (-1, True)):
        n.grid(np.stack([X[k][:, None]+0*LIN(0, 1, 6), Y[k][:, None]+1.15*LIN(0, 1, 6)[None], Z_[k][:, None]+0*LIN(0, 1, 6)], -1), shade(c, .72), 'stone', flip=fl)
    put(n.bake(), x, y, z, 0, s)


def archer(x, y, z, s=1.0, rz=0.0, coat='#34507a', hat='plume', d=1, hatc='#3a3742', beard=None):
    """활시위를 당긴 군사."""
    char(x, y, z, s, rz, coat, hat, hatc, hands=((-.92*d, -.22, 1.32), (.30*d, -.40, 1.38)), belt='#c8a03c', pants='#d8d0bc', beard=beard)
    n = Net(3)
    o = np.array((-.98*d, -.24, 1.32))
    P = np.array(smooth([o+(.22*d, 0, .78), o+(.02*d, 0, .52), o, o+(.02*d, 0, -.52), o+(.22*d, 0, -.78)], 9))
    n.tube(P, LIN(.030, .030, len(P)), '#6a3a24', 'wood', 8)
    h = np.array((.30*d, -.42, 1.38))
    n.rods([tuple(P[0])], [tuple(h)], .009, '#e0d8c4', 'cloth', 4)
    n.rods([tuple(P[-1])], [tuple(h)], .009, '#e0d8c4', 'cloth', 4)
    n.rods([tuple(h)], [tuple(o+(-.35*d, 0, 0))], .014, '#a8804a', 'wood', 5)
    n.ball(tuple(o+(-.38*d, 0, 0)), (.06, .022, .022), '#5f666a', 'iron', 7)
    put(n.bake(), x, y, z, rz, s)


def target(x, y, z, s=1.0, rz=0.0):
    """과녁과 꽂힌 화살."""
    n = Net(3)
    q, a = LIN(0, 1, 20), LIN(0, 2*pi, 49)
    c = np.stack([lin(k) for k in ('#a8281f', '#e4dcc8', '#a8281f', '#e4dcc8', '#34507a')])[np.clip((q*5).astype(int), 0, 4)]
    n.grid(G_(np.outer(q, np.cos(a))*.72, -.06, 1.15+np.outer(q, np.sin(a))*.72), c[:, None]*np.ones((1, 49, 1)), 'cloth', flip=False)
    n.rods([(0, .10, 1.15)], [(0, -.055, 1.15)], .74, '#b8924e', 'straw', 40)
    for u in (-.5, .5):
        n.rods([(u, .15, -.05)], [(u*.7, .10, 1.7)], .05, '#8a6240', 'wood', 8)
    for u, v in ((.06, 1.20), (-.18, 1.05), (.25, 1.35)):
        n.rods([(u, -.05, v)], [(u+.05, -.62, v+.06)], .013, '#a8804a', 'wood', 5)
        for k in range(3):
            n.box((u+.05, -.58, v+.06), (.045, .06, .006), '#e0d8c4', 'cloth', .002, 0, pi*k/3)
    put(n.bake(), x, y, z, rz, s)


def crows(pts, seed=3, c='#23232c'):
    """떼 지어 나는 까마귀. pts는 (x, y, z, 크기)."""
    n = Net(seed)
    r = n.r
    for x, y, z, k in pts:
        a = r.uniform(-.5, .5)
        up = r.uniform(-.2, .75)
        o = np.array((x, y, z))
        e, f = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        n.ball(tuple(o), (.17*k, .10*k, .085*k), c, 'glaze', 11, part=n.p+1)
        n.ball(tuple(o-e*.17*k+(0, 0, .03*k)), .070*k, c, 'glaze', 10, part=n.p)
        n.tube(np.array([o-e*.22*k+(0, 0, .03*k), o-e*.33*k+(0, 0, .01*k)]), [.030*k, .006*k], '#14141a', 'glaze', 6, n.p)
        for q in (-1, 1):
            U, V = np.meshgrid(LIN(0, 1, 9), LIN(0, 1, 6), indexing='ij')
            G = o+e*((-.10+.05*U+.24*V*(1-.55*U))*k)[..., None]+f*(q*(.06+.58*U)*k)[..., None]+np.stack([0*U, 0*U, (up*np.sin(U*1.9)*.36-.10*U*U)*k], -1)
            n.grid(G, shade(c, .8+.5*V), 'glaze', part=n.p, flip=q > 0)
            n.grid(G-(0, 0, .008), shade(c, .7), 'glaze', part=n.p, flip=q < 0)
        n.grid(o+np.array([[e*.14*k+f*.05*k*j+(0, 0, 0), e*.36*k+f*.11*k*j] for j in (-1, 0, 1)]), c, 'glaze', part=n.p, flip=True)
        n.grid(o+np.array([[e*.14*k+f*.05*k*j+(0, 0, -.006), e*.36*k+f*.11*k*j] for j in (-1, 0, 1)]), c, 'glaze', part=n.p, flip=False)
    ob = n.bake()
    ob['air'] = .6


def canola(z, pts, seed=4, k=150):
    """노란 유채꽃밭. pts는 (x, y, 넓이)."""
    n = Net(seed)
    r = n.r
    for x, y, w in pts:
        m = int(k*w*w)
        a, d = r.uniform(0, 2*pi, m), w*np.sqrt(r.uniform(0, 1, m))
        P = np.stack([x+d*np.cos(a), y+.72*d*np.sin(a), np.zeros(m)], 1)
        P[:, 2] = [float(z(p[0], p[1])) for p in P]
        h = r.uniform(.30, .48, m)
        Q = P+np.stack([r.normal(0, .03, m), r.normal(0, .03, m), h], 1)
        n.rods([tuple(p) for p in P], [tuple(p) for p in Q], .012, '#6f8f3a', 'leaf', 4)
        n.leaves(np.repeat(P+(0, 0, .12), 2, 0), nrm(r.normal(0, 1, (2*m, 3))*(1, 1, .4)+(0, 0, .5)), .16, np.clip(tone_(('#5f8a3a', '#7a9f4a'), 2*m, r), 0, 1), 'leaf', None, .4, wide=.35)
        for q in Q:
            for j in range(5):
                n.ball(tuple(q+r.normal(0, .035, 3)), .032, ('#d8b02c', '#e4c040', '#c89a20')[j % 3], 'cloth', 6)
    n.bake()


def icecream(x, y, z, s=1.0, c='#d8b888', seed=4):
    """땅콩을 뿌린 아이스크림."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(.02, 0), (.10, .10), (.42, 1.15), (.46, 1.20)], '#c08a4a', 'soil', seg=50, k=40, tint=lambda a, h: lin('#c08a4a')*(.72+.40*((np.abs(((a*4+h*9) % 1)-.5) < .38) & (np.abs(((a*4-h*9) % 1)-.5) < .38)))[..., None])
    t = LIN(0, 1, 90)
    P = np.stack([.33*(1-t)**.75*np.cos(t*22), .33*(1-t)**.75*np.sin(t*22), 1.24+.88*t], 1)
    n.tube(P, .19*(1-t)**.62+.035, c, 'glaze', 14)
    n.ball((0, 0, 1.30), (.42, .42, .16), c, 'glaze', 20)
    for i in range(46):
        u = r.uniform(.02, .85)
        a = r.uniform(0, 2*pi)
        w = .33*(1-u)**.75+.19*(1-u)**.62
        n.ball((w*math.cos(a), w*math.sin(a), 1.26+.88*u), (.040, .030, .030), ('#a8743a', '#8f5f2c')[i % 2], 'soil', 6)
    put(n.bake(), x, y, z, 0, s)


def cowisland(x, y, s=1.0, seed=4):
    """소가 누운 모양의 푸른 섬."""
    n = Net(seed)
    rocky(n, '#7f8a5a', [(-1.9, 0, .10), (-1.3, 0, .55), (-.4, .1, .60), (.7, .1, .75), (1.6, .05, .50), (2.1, 0, .05)], [.42, .62, .80, .98, .72, .34], 0, 4, .62, '#6f9a48', .16, 4, 'grass')
    rocky(n, '#7a7468', [(-1.95, -.1, .35), (-2.25, -.15, .75), (-2.45, -.2, .62)], [.45, .46, .22], 1, 5, .8, '#6f9a48', .2, 3)
    for q in (-1, 1):
        n.tube(np.array([(-2.20, q*.28-.12, 1.02), (-2.24, q*.48-.12, 1.18), (-2.30, q*.44-.12, 1.42)]), [.09, .07, .02], '#8f8678', 'stone', 8)
    for i in range(26):
        a = 2*pi*i/26
        n.ball((-.1+2.25*math.cos(a), .92*math.sin(a), .02), (n.r.uniform(.12, .24), .14, .12), ('#4a4a4c', '#5a5854')[i % 2], 'stone', 8)
    put(n.bake(), x, y, 0, 0, s)


def tangerines(x, y, z, s=1.0, seed=4, basket=True, m=46):
    """바구니 가득 담긴 귤. 꼭지에 잎이 달린 것도 있다."""
    n = Net(seed)
    r = n.r
    if basket:
        lathe_(n, [(.70, 0), (.78, .06), (.98, .52), (1.02, .58), (.92, .56), (.80, .40), (0, .40)], '#a8804a', 'straw', seg=54, k=30, tint=lambda a, h: lin('#a8804a')*(.70+.38*(np.abs(((a*9+np.floor(h*9)*.5) % 1)-.5) < .32))[..., None])
    for i in range(m):
        d = .82*math.sqrt((i+.5)/m)
        a = i*2.39996
        h = (.55 if basket else .10)+.75*(1-(d/.86)**1.8)*r.uniform(.82, 1.0)
        c = np.clip(lin(('#d8781c', '#e08a24', '#c86a18')[i % 3])*r.uniform(.88, 1.12), 0, 1)
        o = np.array((d*math.cos(a), d*math.sin(a), h))
        n.ball(tuple(o), (.165, .165, .140), tuple(c), 'glaze', 16)
        n.ball(tuple(o+(0, 0, .135)), (.030, .030, .014), '#5f7a3a', 'leaf', 7)
        if i % 5 == 0:
            n.leaves(np.array([o+(0, 0, .14)]), nrm(np.array([[r.normal(0, 1), r.normal(-.4, 1), .5]])), .26, np.array([lin('#4f7f3a')]), 'leaf', None, .3, wide=.45)
    put(n.bake(), x, y, z, 0, s)


def tangerinetree(x, y, z, s=1.0, seed=4, m=60):
    """주렁주렁 열린 귤나무."""
    from craft import bigtree
    bigtree(x, y, z, 2.7*s, ('#3f6f34', '#558544', '#2f5a28'), .92, False, seed, False)
    n = Net(seed)
    r = n.r
    for i in range(m):
        d = nrm(np.array((r.normal(0, 1), -abs(r.normal(0, 1)), r.normal(.1, .8))))
        o = np.array((x, y, z+1.86*s))+d*np.array((1.02, .86, .70))*s*r.uniform(.86, 1.02)
        n.ball(tuple(o), (.115*s, .115*s, .10*s), tuple(np.clip(lin('#d8781c')*r.uniform(.85, 1.2), 0, 1)), 'glaze', 12)
    n.bake()


def oldcomputer(x, y, z, s=1.0, rz=0.0, seed=4, c='#cfc4a8', screen='#1f3a2a', ink='#7fe09a'):
    """초록 글씨가 켜진 옛날 컴퓨터. 두툼한 화면과 자판이 있다."""
    n = Net(seed)
    r = n.r
    n.box((0, .15, .22), (.86, .62, .20), c, 'glaze', .04)
    for i in range(9):
        n.box((-.62+.085*i, -.475, .20), (.022, .012, .10), mul(c, .6), 'glaze', .003)
    n.box((.42, -.475, .24), (.26, .012, .045), '#3a3632', 'glaze', .006)
    n.box((.42, -.475, .13), (.26, .012, .030), '#3a3632', 'glaze', .006)
    n.box((0, .22, 1.02), (.74, .55, .56), c, 'glaze', .07)
    n.box((0, .55, 1.00), (.56, .38, .42), mul(c, .9), 'glaze', .08)
    U, V = np.meshgrid(LIN(-1, 1, 70), LIN(-1, 1, 50), indexing='ij')
    k = 1-(U**6+V**6)
    row = np.floor((V+1)*5.5)
    txt = (np.abs((((V+1)*5.5) % 1)-.5) < .24) & (((np.floor((U+1)*15)*7+row*5) % 9) < 6) & (U < -.75+1.4*(((row*37) % 10)/10)) & (np.abs(U) < .84) & (np.abs(V) < .82)
    T = np.where(txt[..., None], lin(ink), lin(screen)*(.8+.6*k)[..., None])
    n.grid(G_(U*.56, -.36-.05*(1-U*U)*(1-V*V), 1.04+V*.40), np.clip(T, 0, 1), 'glow', flip=False)
    for q in ((0, .42, .59, .030), (0, -.42, .59, .030)):
        n.box((q[0], -.35, 1.04+q[1]), (q[2], .035, q[3]), mul(c, .88), 'glaze', .01)
    for q in (-1, 1):
        n.box((q*.59, -.35, 1.04), (.030, .035, .44), mul(c, .88), 'glaze', .01)
    n.box((0, -.92, .07), (.84, .30, .06), c, 'glaze', .02, 0, 0)
    for j in range(5):
        for i in range(14 if j else 13):
            n.box((-.72+.111*i, -.74-.095*j, .145), (.046, .038, .022), ('#e4dcc8' if (i*3+j) % 11 else '#a8604a'), 'glaze', .008)
    n.box((0, -1.14, .145), (.34, .035, .022), '#e4dcc8', 'glaze', .008)
    put(n.bake(), x, y, z, rz, s)


def teu(x, y, z=.02, s=1.0, rz=0.0, seed=4):
    """통나무를 나란히 엮은 제주 뗏목 테우."""
    n = Net(seed)
    r = n.r
    for i in range(9):
        b = -.72+.18*i
        L = 1.75-.10*abs(i-4)
        n.rods([(-L, b, .13)], [(L*.92, b, .13)], .098, ('#9a7448', '#86633e', '#a8804e')[i % 3], 'wood', 12)
        n.rods([(-L*1.001, b, .13)], [(-L*1.004, b, .13)], .08, '#c8a474', 'wood', 12)
    for a in (-1.1, 0, 1.0):
        n.rods([(a, -.86, .26)], [(a, .86, .26)], .060, '#7d5c3c', 'wood', 9)
        for i in range(9):
            n.tube(np.array([(a-.08, -.72+.18*i, .22), (a, -.72+.18*i, .33), (a+.08, -.72+.18*i, .22)]), .022, '#c8b890', 'straw', 5)
    for i in range(6):
        n.box((.15, -.52+.21*i, .42), (.60, .09, .03), ('#a8804e', '#8f6c48')[i % 2], 'wood', .01)
    n.rods([(-.75, 0, .2)], [(-.75, 0, 2.55)], .055, '#7d5c3c', 'wood', 9)
    U, V = np.meshgrid(LIN(-1, 1, 30), LIN(0, 1, 34), indexing='ij')
    rib = np.abs(((V*7) % 1)-.5) > .45
    bulge = .26*np.cos(U*pi/2)*np.sin(np.clip(V*.9+.08, 0, 1)*pi)**.6
    T = np.where(rib[..., None], lin('#8a6240'), lin('#c8a870')*(.75+.40*fuzz(U*2, V*5, 1.5, 5, 4))[..., None])
    n.grid(G_(-.72+U*.66, -.08-bulge, .85+1.62*V), np.clip(T, 0, 1), 'cloth', flip=False)
    n.grid(G_(-.72+U*.66, -.06-bulge, .85+1.62*V), np.clip(T*.7, 0, 1), 'cloth', part=n.p, flip=True)
    n.rods([(1.45, .1, .3)], [(2.35, .15, -.05)], .040, '#8a6240', 'wood', 7)
    put(n.bake(), x, y, z, rz, s)


def threeholes(z, pts=((-1.25, .15), (0, .85), (1.25, .15)), r0=.62, seed=4):
    """땅에서 세 신인이 솟아난 구멍 셋. 속에서 빛이 올라온다."""
    n = Net(seed)
    r = n.r
    a = LIN(0, 2*pi, 61)
    for i, (x, y) in enumerate(pts):
        h = float(z(x, y))
        q = LIN(0, 1, 14)
        w = r0*np.interp(q, [0, .55, .80, 1], [.80, .84, 1.02, 1.55])
        d = np.interp(q, [0, .55, .80, 1], [-.02, .10, .24, .02])
        f = fuzz(np.outer(q, np.cos(a))*3+i, np.outer(q, np.sin(a))*3, 1.5, seed+i, 5)
        n.grid(G_(x+w[:, None]*np.cos(a)*(1+.10*(f-.5)), y+.80*w[:, None]*np.sin(a)*(1+.10*(f-.5)), h+d[:, None]+.07*(f-.5)), shade('#7f8f4a', .55+.8*f), 'grass', flip=False)
        p = LIN(0, .84*r0, 10)
        n.grid(G_(x+np.outer(p, np.cos(a)), y+.80*np.outer(p, np.sin(a)), h+.10), np.clip(lin('#f8e8a8')*np.interp(p/(.84*r0), [0, .6, 1], [1.1, .85, .35])[:, None, None]*np.ones((1, 61, 1)), 0, 1), 'glow', flip=False)
        for k in range(15):
            t = 2*pi*k/15
            n.ball((x+r0*1.35*math.cos(t), y+1.08*r0*math.sin(t), h+.10), (r.uniform(.09, .15), .10, r.uniform(.07, .11)), ('#4a4a4c', '#5c5a56', '#3c3c40')[k % 3], 'stone', 9)
    n.bake()


def dragonrock(x, y, z, s=1.0, seed=6, c='#5a5456'):
    """하늘로 오르려다 굳은 까만 용머리 바위."""
    n = Net(seed)
    rocky(n, c, [(1.15, .1, -.2), (1.10, .1, .75), (.85, .05, 1.65), (.35, 0, 2.40), (-.30, 0, 2.78)], [.92, .66, .50, .46, .50], 0, seed, .84, None, .52, 9)
    rocky(n, c, [(-.15, 0, 2.86), (-.80, -.02, 3.08), (-1.40, -.04, 3.12), (-1.78, -.04, 3.00)], [.50, .42, .30, .17], 1, seed, .80, None, .42, 5)      # 윗턱
    rocky(n, c, [(-.10, 0, 2.42), (-.70, -.02, 2.20), (-1.20, -.04, 2.06), (-1.48, -.04, 2.14)], [.38, .27, .19, .10], 2, seed, .80, None, .42, 5)      # 아랫턱
    for q in (-1, 1):
        rocky(n, c, [(.10, q*.28, 3.10), (.50, q*.40, 3.62), (1.15, q*.44, 3.92)], [.20, .13, .04], 3+q, seed, .9, None, .3, 4, 'stone', 25)
        n.ball((-.55, q*.40-.02, 3.22), (.10, .07, .08), '#1f1c1e', 'stone', 10)
    for i in range(7):                                           # 등지느러미 같은 돌기
        t = i/6
        rocky(n, c, [(.85+.85*t**.7, .05, 2.65-1.95*t), (1.20+.95*t**.7, .05, 3.00-1.95*t)], [.18, .04], 10+i, seed, .8, None, .4, 3, 'stone', 21)
    for i in range(34):
        a, d = n.r.uniform(0, 2*pi), n.r.uniform(.45, 1.25)
        n.ball((.95+1.35*d*math.cos(a), .05+.80*d*math.sin(a), .02), (n.r.uniform(.12, .36), n.r.uniform(.12, .26), n.r.uniform(.08, .26)), mul(c, n.r.uniform(.75, 1.2)), 'stone', 10)
    put(n.bake(), x, y, z, 0, s)


def oreum(x, y, z, s=1.0, seed=4, fire=True):
    """밤하늘 아래 들불이 타오르는 오름."""
    n = Net(seed)
    r = n.r
    a, q = LIN(0, 2*pi, 121), LIN(0, 1, 40)
    prof = 1.75*np.interp(q, [0, .16, .24, .5, 1], [.78, .90, 1.0, .62, 0])
    f = fuzz(np.outer(q, np.cos(a))*3+3, np.outer(q, np.sin(a))*3, 1.5, seed, 5)
    R_ = 2.9*q[:, None]*(1+.05*(f-.5))
    n.grid(G_(R_*np.cos(a), .72*R_*np.sin(a), prof[:, None]+.10*(f-.5)), np.clip(lin('#8f7a3c')*(.60+.7*f)[..., None], 0, 1), 'grass', flip=False)
    if fire:
        for k in range(210):                                     # 비탈을 따라 번지는 불길
            t = r.uniform(pi*1.02, 1.98*pi)
            band = r.choice((.42, .60, .78))+r.normal(0, .028)
            h = float(np.interp(band, q, prof))
            p = np.array((2.9*band*math.cos(t), .72*2.9*band*math.sin(t), h))
            L = r.uniform(.16, .42)
            P = np.array([p, p+(r.normal(0, .04), 0, L*.55), p+(r.normal(0, .07), 0, L)])
            n.tube(P, [.070, .055, .006], ('#f07a1c', '#f8b838', '#e0501a')[k % 3], 'glow', 6)
    put(n.bake(), x, y, z, 0, s)


def jjajang(x, y, z, s=1.0, seed=4):
    """윤기 도는 까만 짜장면 한 그릇. 오이채와 달걀을 얹었다."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(.55, 0), (.60, .10), (.58, .14), (1.20, .52), (1.50, .88), (1.54, .92), (1.46, .90), (1.0, .50)], '#dcd8cc', 'glaze', seg=80, k=44, tint=lambda a, h: np.where((np.abs(h-.78) < .035)[..., None], lin('#a8281f'), lin('#dcd8cc'))*np.ones(a.shape+(1,)))
    a, q = LIN(0, 2*pi, 73), LIN(0, 1.40, 12)
    n.grid(G_(np.outer(q, np.cos(a)), np.outer(q, np.sin(a)), .74+.22*(1-(q[:, None]/1.40)**2)), '#2f1c14', 'glaze', flip=False)
    for i in range(46):                                          # 면발
        o = r.normal(0, .52, 2)
        w = r.uniform(.25, .62)
        t0, t1 = r.uniform(0, 2*pi), r.uniform(2.4, 5.0)
        P = []
        for v in LIN(0, 1, 26):
            u = o+w*np.array((math.cos(t0+t1*v), math.sin(t0+t1*v)))
            d = min(1.34, float(np.hypot(*u)))
            u = u/max(1e-6, np.hypot(*u))*d
            P.append((u[0], u[1], .78+.24*(1-(d/1.40)**2)+.035*math.sin(v*9+i)))
        n.tube(np.array(P), .040, tuple(np.clip(lin(('#8a5a30', '#5f3820', '#a87440')[i % 3])*r.uniform(.85, 1.15), 0, 1)), 'glaze', 7)
    for i in range(60):                                          # 양파와 고기, 감자
        t, d = r.uniform(0, 2*pi), 1.15*math.sqrt(r.uniform())
        n.box((d*math.cos(t), d*math.sin(t), .86+.22*(1-(d/1.4)**2)), (r.uniform(.04, .08), r.uniform(.03, .06), .035), ('#3f241a', '#5a3524', '#c8a468')[i % 3], 'glaze', .012, r.uniform(0, 3), r.uniform(-.3, .3))
    for i in range(42):
        g = r.uniform(-.5, .5)
        p = np.array((.10+r.normal(0, .15), -.10+r.normal(0, .10), 1.06+r.uniform(0, .16)))
        d = np.array((math.cos(g), math.sin(g), r.uniform(-.1, .1)))*.24
        n.rods([tuple(p-d)], [tuple(p+d)], .018, ('#8fae5a', '#5f8a3c', '#c8d49a')[i % 3], 'glaze', 5)
    n.ball((-.62, .22, 1.03), (.28, .22, .15), '#e8e2d2', 'glaze', 20)
    n.ball((-.60, .14, 1.12), (.15, .11, .085), '#d89a24', 'glaze', 16)
    for q in (0, .13):
        n.rods([(.55+q, .55, .98)], [(2.05+q, -.65, 1.45)], .040, '#7d5636', 'wood', 8)
    put(n.bake(), x, y, z, 0, s)


def bellmount(x, y, z, s=1.0, seed=5, c='#8f8674'):
    """종을 엎어 놓은 듯한 바위산. 세로로 갈라진 벼랑과 중턱의 굴이 있다."""
    n = Net(seed)
    a, v = LIN(0, 2*pi, 161), LIN(0, 1, 70)
    prof = np.interp(v, [0, .10, .30, .60, .82, .94, 1], [1.18, 1.04, .94, .82, .60, .34, .0])
    f = fuzz(np.broadcast_to(np.cos(a)[None]*3, (70, 161)), np.broadcast_to(np.sin(a)[None]*3+v[:, None]*1.2, (70, 161)), 1.6, seed, 5)
    col = np.abs(np.sin(a*19+2.2*np.sin(a*5)))
    R_ = 2.05*prof[:, None]*(1+.12*(f-.5)-.050*(1-col)[None]*(v[:, None] < .84))
    G = G_(R_*np.cos(a), .82*R_*np.sin(a), 3.4*v[:, None]*np.ones(161))
    T = lin(c)*(.58+.62*f+.26*col[None]-.10)[..., None]
    g = np.clip((v[:, None]-.80)*5+(f-.5)*2.4, 0, 1)*np.ones((70, 161))
    low = np.clip((.16-v[:, None])*7+(f-.5)*2, 0, 1)*np.ones((70, 161))
    k = np.maximum(g, low)[..., None]
    T = T*(1-k)+lin('#6f8f44')*k*(.65+.7*f)[..., None]
    n.grid(G, np.clip(T, 0, 1), 'stone', flip=True)
    m = 900
    r = n.r
    t, w = r.uniform(0, 2*pi, m), r.uniform(.0, .19, m)
    i = np.clip((w*69).astype(int), 0, 69)
    P = np.stack([2.08*prof[i]*np.cos(t), .82*2.08*prof[i]*np.sin(t), 3.4*w+.03], 1)
    n.leaves(P, nrm(np.stack([np.cos(t)*.5, np.sin(t)*.5, np.ones(m)], 1)), .20, np.clip(tone_(('#5f8a3c', '#7a9f4a', '#4a7030'), m, r), 0, 1), 'leaf', None, .4, wide=.5)
    n.ball((-.35, -1.55, 1.35), (.36, .16, .30), '#2f2822', 'stone', 18)
    n.box((-.35, -1.72, 1.10), (.42, .16, .05), '#b0a28a', 'stone', .015)
    put(n.bake(), x, y, z, 0, s)


def cactus(x, y, z, s=1.0, k=0, seed=4, bloom_='#c84a6a'):
    """가시와 골이 있는 선인장. k=0은 팔 벌린 기둥, 1은 둥근 것, 2는 부채."""
    n = Net(seed+k)
    r = n.r
    c = ('#5f8a4a', '#6f9a54', '#5a8a58')[k % 3]

    def rib(P, w, m=13):
        P = np.array(smooth(P, 10), float)
        q = len(P)
        t = LIN(0, 1, q)
        W = w*np.interp(t, [0, .06, .85, .96, 1], [.88, 1, 1, .62, .04])
        a = LIN(0, 2*pi, 8*m+1)
        d = nrm(np.gradient(P, axis=0))
        e = nrm(np.cross(d, np.array((.1, 1., .1))))
        f = np.cross(d, e)
        g = 1+.13*np.cos(a*m)
        G = P[:, None]+((W[:, None]*g)*np.cos(a))[..., None]*e[:, None]+((W[:, None]*g)*np.sin(a))[..., None]*f[:, None]
        n.grid(G, shade(c, (.72+.30*(np.cos(a*m)*.5+.5))[None]*np.ones((q, 1))), 'leaf', flip=True)
        for i in range(m):
            b = 2*pi*i/m
            for j in range(1, q-1, 2):
                p = P[j]+(e[j]*math.cos(b)+f[j]*math.sin(b))*W[j]*1.13
                o = nrm(p-P[j])
                for h in (-1, 0, 1):
                    n.rods([tuple(p)], [tuple(p+(o+d[j]*h*.7)*.055)], .006, '#e8dcb8', 'straw', 3)
    if k % 3 == 0:
        rib([(0, 0, 0), (0, 0, 1.1), (.02, 0, 2.3)], .34)
        rib([(.25, 0, .95), (.72, -.02, 1.0), (.86, -.02, 1.35), (.86, -.02, 1.85)], .19, 9)
        rib([(-.25, 0, 1.25), (-.66, -.02, 1.30), (-.78, -.02, 1.58), (-.78, -.02, 1.98)], .17, 9)
        top = [(0, 0, 2.32), (.86, -.02, 1.88)]
    elif k % 3 == 1:
        U, A = np.meshgrid(LIN(-pi/2, pi/2, 36), LIN(0, 2*pi, 145), indexing='ij')
        g = 1+.10*np.cos(A*18)*np.cos(U)
        n.grid(G_(.62*g*np.cos(U)*np.cos(A), .62*g*np.cos(U)*np.sin(A), .55+.55*np.sin(U)), shade(c, .72+.30*(np.cos(A*18)*.5+.5)), 'leaf', flip=True)
        for i in range(18):
            b = 2*pi*i/18
            for u in LIN(-.5, 1.3, 9):
                p = np.array((.68*math.cos(u)*math.cos(b), .68*math.cos(u)*math.sin(b), .55+.55*math.sin(u)))
                n.rods([tuple(p)], [tuple(p*(1.08, 1.08, 1.0)+(0, 0, .05))], .008, '#e8dcb8', 'straw', 3)
        top = [(0, 0, 1.10)]
    else:
        top = []
        for a, b, w, t in ((0, .42, .42, 0), (-.38, .98, .33, .5), (.36, 1.02, .35, -.45), (-.62, 1.50, .24, .7), (.10, 1.48, .27, .0), (.66, 1.55, .24, -.6)):
            n.ball((a, 0, b), (w*.86, .11, w), c, 'leaf', 22, part=n.p+1)
            for i in range(18):
                u, v = r.uniform(-.7, .7), r.uniform(-.8, .8)
                if u*u+v*v < .7:
                    p = np.array((a+u*w*.86, -.11, b+v*w))
                    n.rods([tuple(p)], [tuple(p+(0, -.05, .01))], .007, '#e8dcb8', 'straw', 3)
            top.append((a, 0, b+w))
        top = top[3:]
    for p in top:
        for i in range(9):
            t = 2*pi*i/9
            n.ball((p[0]+.08*math.cos(t), p[1]+.08*math.sin(t), p[2]+.05), (.06, .06, .045), bloom_, 'cloth', 8)
        n.ball((p[0], p[1], p[2]+.08), .04, '#e0b83c', 'cloth', 8)
    put(n.bake(), x, y, z, 0, s)


def bigeel(P, w=.22, c='#5a5a42', belly='#c8bc8c'):
    """얼룩무늬가 있는 굵은 무태장어. P의 끝이 머리다."""
    n = Net(5)
    Q = np.array(smooth([tuple(p) for p in P], 18), float)
    m = len(Q)
    t = LIN(0, 1, m)
    R_ = w*np.interp(t, [0, .12, .5, .88, .95, 1], [.08, .55, 1, .92, .80, .42])
    d = nrm(np.gradient(Q, axis=0))
    e = nrm(np.cross(d, np.array((.05, .2, 1.))))
    f = np.cross(e, d)
    a = LIN(0, 2*pi, 33)
    G = Q[:, None]+(R_[:, None]*np.cos(a))[..., None]*e[:, None]+(R_[:, None]*np.sin(a)*1.08)[..., None]*f[:, None]
    q = fuzz(np.outer(t*26, np.ones(33)), np.cos(a)[None]*2, 1.7, 6, 4)
    T = np.where((q > .54)[..., None], lin('#8f8a5a'), lin(c))*(.82+.3*q)[..., None]
    T = np.where((np.sin(a)[None] < -.35)[..., None]*np.ones((m, 1, 1), bool), lin(belly), T)
    n.grid(G, np.clip(T, 0, 1), 'glaze', part=1, flip=False)
    for sgn, i0 in ((1, int(m*.10)), (-1, int(m*.10))):          # 등과 배의 긴 지느러미
        i1 = int(m*.72)
        K_ = np.arange(i0, i1)
        h = w*.62*np.sin((K_-i0)/(i1-i0)*pi)**.5
        A_ = Q[K_]+f[K_]*(R_[K_]*sgn*.95)[:, None]
        B_ = A_+f[K_]*(h*sgn)[:, None]
        g = np.stack([A_, (A_+B_)/2, B_], 1)
        n.grid(g, shade(c, (.8+.3*np.abs(np.sin(K_*1.3)))[:, None]*np.ones(3)), 'glaze', part=2, flip=False)
        n.grid(g+e[K_][:, None]*.01, shade(c, .7), 'glaze', part=2, flip=True)
    h, g = Q[-1], d[-1]
    n.ball(tuple(h+g*w*.25), (w*.50, w*.46, w*.38), c, 'glaze', 14, part=1)
    for s_ in (-1, 1):
        n.ball(tuple(h-g*w*.30+e[-1]*s_*w*.46+f[-1]*w*.40), w*.17, '#d8b83a', 'glaze', 9)
        n.ball(tuple(h-g*w*.24+e[-1]*s_*w*.54+f[-1]*w*.46), w*.085, '#14120f', 'glaze', 6)
    n.bake()


def tuffcone(x, y, z, s=1.0, seed=5):
    """바다에서 솟은 왕관 모양 분화구. 봉우리들이 풀밭을 빙 둘러선다."""
    n = Net(seed)
    a, q = LIN(0, 2*pi, 201), LIN(0, 1, 60)
    crown_ = .72+.36*np.abs(np.sin(a*11+1.3*np.sin(a*3)))**.8+.20*np.sin(a*2+1)
    crown_[-1] = crown_[0]
    f = fuzz(np.outer(q, np.cos(a))*4+3, np.outer(q, np.sin(a))*4, 1.55, seed, 6)
    H_ = np.interp(q, [0, .40, .56, .66, .74, .86, 1], [.42, .46, .80, 1.0, .86, .30, 0])
    Zz = 2.25*H_[:, None]*np.where((q > .44)[:, None] & (q < .92)[:, None], crown_[None], 1)
    R_ = 2.75*q[:, None]*(1+.07*(f-.5))
    rib = np.abs(np.sin(a*46+3*np.sin(a*7)))
    T = lin('#8f7f66')*(.52+.62*f+.28*rib[None]*(q > .68)[:, None])[..., None]
    grass = np.clip((.60-q[:, None])*9+(f-.5)*1.2, 0, 1)*np.ones((60, 201))
    top = np.clip((f-.45)*3.2, 0, 1)*((q > .58) & (q < .72))[:, None]
    k = np.maximum(grass, top*.85)[..., None]
    T = T*(1-k)+lin('#7f9a48')*k*(.62+.7*f)[..., None]
    n.grid(G_(R_*np.cos(a), .80*R_*np.sin(a), Zz+.13*(f-.5)), np.clip(T, 0, 1), 'stone', flip=False)
    put(n.bake(), x, y, z, 0, s)


def craterlake(x, y, z, s=1.0, seed=5):
    """눈 덮인 봉우리 꼭대기의 파란 호수."""
    n = Net(seed)
    a, q = LIN(0, 2*pi, 201), LIN(0, 1, 70)
    f = fuzz(np.outer(q, np.cos(a))*4+3, np.outer(q, np.sin(a))*4, 1.55, seed, 6)
    rim_ = 1+.13*np.sin(a*5+1)+.10*np.sin(a*9)+.10*np.sin(a*2)
    rim_[-1] = rim_[0]
    H_ = np.interp(q, [0, .24, .36, .42, .55, .78, 1], [.70, .72, .96, 1.0, .70, .30, 0])
    Zz = 3.2*H_[:, None]*np.where((q > .28)[:, None] & (q < .60)[:, None], rim_[None], 1)
    R_ = 3.6*q[:, None]*(1+.06*(f-.5))
    snow = np.clip((Zz/3.2-.60)*4.2+(f-.5)*3.2, 0, 1)
    rock_ = lin('#6f6a62')*(.55+.85*f)[..., None]
    green = lin('#6f8a48')*(.60+.75*f)[..., None]
    g = np.clip((.52-Zz/3.2)*4+(f-.5)*2, 0, 1)[..., None]
    T = rock_*(1-g)+green*g
    T = T*(1-snow[..., None])+lin('#e8e8e4')*snow[..., None]*(.92+.14*f)[..., None]
    n.grid(G_(R_*np.cos(a), .72*R_*np.sin(a), Zz+.16*(f-.5)*np.clip(q*4-1, 0, 1)[:, None]), np.clip(T, 0, 1), 'stone', flip=False)
    p = LIN(0, 1.06, 12)
    n.grid(G_(np.outer(p, np.cos(a)), .72*np.outer(p, np.sin(a)), 2.42+.01*np.sin(np.outer(p, np.cos(a))*11)), shade('#2f7aa0', .70+.7*fuzz(np.outer(p, np.cos(a))*2, np.outer(p, np.sin(a))*2, 1.5, 7, 4)), 'water', flip=False)
    put(n.bake(), x, y, z, 0, s)


def lavatube(x, y, z, s=1.0, seed=4):
    """겹겹의 밧줄 무늬 용암이 굳은 긴 굴."""
    n = Net(seed)
    r = n.r
    m = 9
    A = LIN(-.10, pi+.10, 73)
    for i in range(m):                                           # 안으로 갈수록 작아지는 고리
        t = i/(m-1)
        y0, w, h = -.95+3.1*t, 2.55-1.15*t, 2.75-1.15*t
        f = fuzz(A*2.4+i*2.3, A*0+i, 1.6, seed+i, 5)
        P = np.stack([w*np.cos(A)*(1+.10*(f-.5)), np.full(73, y0), h*np.sin(A)*(1+.10*(f-.5))], 1)
        n.tube(P, .42*(1-.35*t)*(1+.30*(f-.5)), tuple(np.clip(lin('#5a4e48')*(1.10-.62*t), 0, 1)), 'stone', 16)
    U, V = np.meshgrid(LIN(-1, 1, 70), LIN(0, 1, 60), indexing='ij')
    f = fuzz(U*4, V*5, 1.5, 9, 5)
    rope = np.sin(V*46+7*U*U+2.4*f)
    n.grid(G_(U*(2.5-1.15*V), -1.2+3.5*V, .10+.05*rope+.07*f), np.clip(lin('#4f4440')*(.72+.26*rope+.42*f)[..., None]*(1.12-.55*V)[..., None], 0, 1), 'stone', flip=False)
    n.ball((0, 2.35, 1.0), (1.2, .1, 1.15), '#e8a050', 'glow', 20)
    n.ball((0, 2.20, .95), (1.02, .1, .98), '#2a201c', 'stone', 20)
    for i in range(12):                                          # 용암 고드름
        t = r.uniform(.3, pi-.3)
        k = r.uniform(0, .6)
        w, h, y0 = 2.55-1.15*k, 2.75-1.15*k, -.95+3.1*k
        p = np.array((w*.86*math.cos(t), y0, h*.86*math.sin(t)))
        n.tube(np.array([p, p-(0, 0, .20), p-(0, 0, r.uniform(.32, .55))]), [.10, .06, .012], '#4a403c', 'stone', 8)
    put(n.bake(), x, y, z, 0, s)


def haenyeo(x, y, z, s=1.0, rz=0.0):
    """전복을 번쩍 든 해녀. 물안경을 이마에 올리고 허리에 납덩이 띠와 빗창을 찼다."""
    char(x, y, z, 1.28*s, rz, '#2c3136', 'hood', '#ece6da', ((-.60, -.32, .74), (.72, -.16, 1.58)), pants='#2c3136', trad=False, sleeve='#2c3136', collar='#4a5258', hair='#1f1a1c',
         extra=[(H((0, -.400, 1.80), .200, .040, (pi/2-.42, 0, 0), .72), '#1f2124', .004, 'glaze'), (E((0, -.410, 1.80), (.180, .040, .115), (-.42, 0, 0)), '#7fa8b4', .003, 'glass'),
                (E((.74, -.28, 1.74), (.20, .055, .150)), '#7a6a4c', .006, 'glaze'), (E((.735, -.325, 1.735), (.150, .030, .105)), '#c4d0c8', .004, 'glaze'), (E((.71, -.352, 1.72), (.085, .018, .060)), '#d8b890', .004, 'glaze')]
         +[(B((.35*math.cos(a), -.02+.30*math.sin(a), .80), (.050, .040, .045), .012, (0, 0, a+pi/2)), '#9aa0a4', .004, 'iron') for a in LIN(pi*1.05, pi*1.95, 8)]
         +[(K((-.60, -.40, .50), (-.62, -.50, 1.00), .030), '#8d959b', .004, 'iron')])


from models6 import *                                            # noqa: E402  여섯째 묶음
