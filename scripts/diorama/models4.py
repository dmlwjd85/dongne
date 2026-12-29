"""models4.py  실제 비율과 재질로 빚은 물건들(넷째 묶음, 경남). models3.py 끝에서 함께 불러온다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, ripe, limb
from figures import mul, char
from goods import tame, UPV, TOV
from models2 import G_, shade, lathe_, petals_, lattice_, deck_, XV, LIN, E, K, R, B, S, H, O


def teafield(z, cx, cy, w, d, rows=6, seed=4, cols=('#6f9a44', '#8fb458', '#4f7a38')):
    """둥글게 다듬은 차나무 이랑."""
    n = Net(seed)
    r = n.r
    for i in range(rows):
        y = cy-d+2*d*(i+.5)/rows
        P = np.array([(u, y+.10*math.sin(u*1.1+i), float(z(u, y))) for u in LIN(cx-w, cx+w, 40)])
        A = LIN(0, pi, 13)
        h, b = .62*d/rows*1.15, .78*d/rows
        f = fuzz(np.outer(np.ones(40), A)*2, np.outer(LIN(0, 12, 40), np.ones(13))+i*3, 1.6, seed, 4)
        k = 1+.22*(f-.5)
        G = np.stack([np.repeat(P[:, :1], 13, 1), P[:, 1:2]-b*np.cos(A)*k, P[:, 2:3]+h*np.sin(A)*k-.02], -1)
        n.grid(G, shade(cols[2], .7+.6*f), 'leaf', flip=False)
        m = int(150*w)
        a, t = r.uniform(.15, pi-.15, m), r.integers(0, 40, m)
        q = np.stack([P[t, 0]+r.normal(0, .03, m), P[t, 1]-b*np.cos(a), P[t, 2]+h*np.sin(a)], 1)
        n.leaves(q, nrm(np.stack([r.normal(0, .5, m), -np.cos(a), np.sin(a)+.3], 1)), .105, np.clip(tone_(ripe(cols), m, r), 0, 1), 'leaf', None, .4, wide=.5)
    n.bake()


def stilts(x, y, z, s=1.0, rz=0.0, coat='#c9a24a', hair='short', pants='#4f6f94', h=1.5, hat=None):
    """긴 대나무 죽마를 탄 아이."""
    n = Net(3)
    for q in (-1, 1):
        a, b = np.array((q*.30, -.10+.10*q, 0)), np.array((q*.34, -.16, h+1.35))
        n.rods([tuple(a)], [tuple(b)], .055, '#a89a4e', 'wood', 10)
        for t in LIN(.08, .95, 8):
            p = a+(b-a)*t
            n.rods([tuple(p-(0, 0, .015))], [tuple(p+(0, 0, .015))], .066, '#7f7434', 'wood', 10)
        n.box((q*.30, -.20, h), (.10, .15, .04), '#8a6240', 'wood', .01)
    put(n.bake(), x, y, z, rz, s)
    char(x, y+.0, z+h*s, 1.25*s, rz, coat, hair, hat, hands=((-.30, -.24, 1.05), (.30, -.24, 1.05)), pants=pants)


def palanquin(x, y, z, s=1.0, rz=0.0, c='#a8322a', roof='#3a4a54'):
    """귀한 항아리를 모시고 가는 작은 가마. 금빛 장식과 술이 달렸다."""
    n = Net(4)
    n.box((0, 0, .62), (.62, .50, .06), '#6a2c22', 'wood', .012)
    for a in (-.54, .54):
        for b in (-.42, .42):
            n.box((a, b, 1.10), (.040, .040, .46), c, 'wood', .008)
    for b in (-.42, .42):
        for i in range(9):
            n.box((-.44+.11*i, b, .80), (.014, .014, .13), '#c9a03c', 'gold', .003)
        n.box((0, b, .94), (.52, .022, .020), c, 'wood', .004)
        n.box((0, b, 1.52), (.60, .030, .050), '#3f7a5a', 'wood', .006)
        for i in range(7):
            n.box((-.48+.16*i, b-.032*np.sign(b)*-1, 1.52), (.035, .008, .030), '#d0a23c', 'gold', .003)
    U, V = np.meshgrid(LIN(-1, 1, 24), LIN(-1, 1, 24), indexing='ij')
    r_ = np.maximum(np.abs(U), np.abs(V))
    H_ = 1.58+.52*(1-r_)**1.0+.13*r_**6*(np.abs(U*V))
    n.grid(G_(U*.82, V*.70, H_), shade(roof, .72+.42*(np.abs(((np.where(np.abs(U) > np.abs(V), V, U)*9) % 1)-.5) < .30)), 'tile', flip=False)
    n.ball((0, 0, 2.16), (.10, .10, .13), '#c9a03c', 'gold', 14)
    for a in (-1, 1):
        for b in (-1, 1):
            n.tube(np.array([(a*.80, b*.68, 1.70), (a*.84, b*.72, 1.55), (a*.84, b*.72, 1.28)]), [.022, .018, .030], '#c9a03c', 'cloth', 6)
    for b in (-.52, .52):
        n.rods([(-1.75, b, .58)], [(1.75, b, .58)], .045, '#8a5a34', 'wood', 10)
    lathe_(n, [(.16, 0), (.27, .12), (.33, .34), (.30, .52), (.18, .60), (.19, .64), (.24, .68), (.10, .76), (0, .78)], '#d8d4c4', 'glaze', (0, 0, .68), 40, 36)
    put(n.bake(), x, y, z, rz, s)


def jukbang(x, y, s=1.0, rz=0.0, seed=3):
    """물살에 갇힌 멸치를 잡는 죽방렴. 참나무 말뚝을 V자로 박고 대나무 발을 둘렀다."""
    n = Net(seed)
    r = n.r
    for q in (-1, 1):
        for i in range(19):
            t = i/18
            a, b = q*(.42+2.3*t), .35-2.6*t*.62
            h = r.uniform(.62, .90)
            n.rods([(a, b, -.15)], [(a+r.normal(0, .02), b+r.normal(0, .02), h)], .045, ('#7d5c3c', '#8f6c48', '#6a4c32')[i % 3], 'wood', 8)
        for h in (.28, .52):
            n.tube(np.array([(q*(.42+2.3*t), .35-2.6*t*.62, h) for t in LIN(0, 1, 12)]), .024, '#a08450', 'wood', 6)
        for i in range(120):
            t = r.uniform()
            a, b = q*(.42+2.3*t), .35-2.6*t*.62
            n.rods([(a, b-.02, -.1)], [(a, b-.02, r.uniform(.34, .48))], .010, '#b89c60', 'straw', 4)
    for i in range(26):                                          # 둥근 통발
        t = 2*pi*i/26
        if abs(math.sin(t)+1) < .12:
            continue
        a, b = .78*math.cos(t), .95+.62*math.sin(t)
        n.rods([(a, b, -.15)], [(a, b, .95)], .042, ('#7d5c3c', '#8f6c48')[i % 2], 'wood', 8)
    for h in (.30, .60, .86):
        n.tube(np.array([(.78*math.cos(t), .95+.62*math.sin(t), h) for t in LIN(-pi/2+.2, 1.5*pi-.2, 40)]), .022, '#a08450', 'wood', 6)
    for i in range(26):                                          # 갇힌 멸치 떼
        t, d = r.uniform(0, 2*pi), .55*math.sqrt(r.uniform())
        n.ball((d*math.cos(t), .95+.75*d*math.sin(t), .06), (.075, .018, .018), '#c4ccd0', 'iron', 8)
    put(n.bake(), x, y, 0, rz, s)


def elephantrock(x, y, z, s=1.0, seed=5, c='#8f8374'):
    """코로 바닷물을 마시는 코끼리를 닮은 바위. 겹겹의 바위 결과 이끼, 구멍이 있다."""
    n = Net(seed)

    def lump(P, W, k):
        P = np.array(smooth(P, 14), float)
        m = len(P)
        t = LIN(0, 1, m)
        w = np.interp(t, LIN(0, 1, len(W)), W)
        d = nrm(np.gradient(P, axis=0))
        e = nrm(np.cross(d, np.array((.1, 1., .15))))
        f = np.cross(d, e)
        a = LIN(0, 2*pi, 61)
        q = fuzz(np.outer(t*7, np.ones(61))+k*3, np.cos(a)[None]*2+np.sin(a)[None]*1.3, 1.55, seed+k, 5)
        q[:, -1] = q[:, 0]
        R_ = w[:, None]*(1+.34*(q-.5))
        G = P[:, None]+(R_*np.cos(a))[..., None]*e[:, None]+(R_*.80*np.sin(a))[..., None]*f[:, None]
        band = np.abs(((G[..., 2]*3.4+.9*q) % 1)-.5) < .10
        T = lin(c)*(.58+.85*q)[..., None]
        T = np.where(band[..., None], T*.68, T)
        moss = np.clip((nrm(G-P[:, None])[..., 2]-.35)*2.2*(q > .47), 0, 1)
        T = T*(1-moss[..., None])+lin('#6f8f44')*moss[..., None]*(.7+.6*q)[..., None]
        n.grid(G, np.clip(T, 0, 1), 'stone', flip=True)
    lump([(1.9, .1, -.2), (1.7, .1, 1.0), (.9, .1, 1.95), (0, 0, 2.15), (-.75, 0, 1.95)], [.70, 1.05, 1.10, 1.0, .72], 0)      # 몸과 머리
    lump([(-.55, 0, 2.0), (-1.35, -.05, 1.60), (-1.75, -.08, .85), (-1.72, -.10, .1), (-1.70, -.10, -.3)], [.72, .52, .38, .34, .40], 1)      # 코
    lump([(.35, 0, 1.4), (.42, -.05, .6), (.40, -.05, -.3)], [.72, .58, .62], 2)
    lump([(-.15, -.62, 2.25), (-.02, -.86, 1.75), (.20, -.86, 1.20)], [.30, .50, .22], 3)      # 귀
    n.ball((-.86, -.60, 2.02), (.085, .05, .075), '#2a221c', 'stone', 10)
    put(n.bake(), x, y, z, 0, s)


def tilehouse(x, y, z, s=1.0, seed=7, cols=('#34507a', '#3f7a94', '#c8a03c', '#b0503a', '#e0d8c4', '#5f8a6a', '#8a5a7a')):
    """벽마다 색 타일을 촘촘히 붙인 아담한 삼층 미술관."""
    n = Net(seed)
    r = n.r
    q = .115

    def wall(o, u, w, h, seed_):
        nu, nv = int(w/q), int(h/q)
        o, u = np.array(o, float), np.array(u, float)
        nn = np.array((u[1], -u[0], 0))
        F_ = fuzz(np.arange(nu)[:, None]*.13+seed_, np.arange(nv)[None]*.13, 1.6, seed_, 3)
        for i in range(nu):
            for j in range(nv):
                a, b = (i+.5)*w/nu, (j+.5)*h/nv
                v = F_[i, j]*2.4+.5*math.sin(a*2.4+seed_)+.5*math.cos(b*2.9)
                c = cols[int(abs(v*3.1)) % len(cols)]
                n.box(tuple(o+u*a+(0, 0, b)+nn*.012), (w/nu*.46, .014, h/nv*.46), tuple(np.clip(lin(c)*r.uniform(.8, 1.2), 0, 1)), 'glaze', .006, math.atan2(u[1], u[0]))
    for cx, cy, w, d, h0, h1, k in ((0, 0, 1.55, .85, 0, 1.15, 2), (-.25, .10, 1.20, .72, 1.15, 2.15, 5), (.10, .15, .72, .60, 2.15, 2.95, 8)):
        n.box((cx, cy, (h0+h1)/2), (w, d, (h1-h0)/2), '#cfc8b8', 'plaster', .01)
        wall((cx-w, cy-d, h0+.03), (1, 0, 0), 2*w, h1-h0-.06, k)
        wall((cx+w, cy-d, h0+.03), (0, 1, 0), 2*d, h1-h0-.06, k+1)
        n.box((cx, cy, h1+.03), (w+.07, d+.07, .045), '#d8d2c4', 'plaster', .012)
    n.box((0, -.90, .40), (.26, .05, .40), '#5a3d2a', 'wood', .01)
    for a in (-.95, .95):
        n.box((a, -.90, .62), (.24, .045, .24), '#e8d8b0', 'glow', .01)
        n.box((a, -.93, .62), (.25, .012, .018), '#cfc8b8', 'plaster', .003)
        n.box((a, -.93, .62), (.018, .012, .25), '#cfc8b8', 'plaster', .003)
    n.box((-.25, -.67, 1.65), (.55, .045, .22), '#5f7f88', 'glass', .01)
    put(n.bake(), x, y, z, 0, s)


def seatunnel(z0, x0=-4.2, x1=4.2, y=-.35, seed=4):
    """바다 밑을 지나는 길을 잘라 본 모습. 앞은 둥근 굴, 뒤는 모래와 바닷물, 맨 위는 물낯이다."""
    n = Net(seed)
    r = n.r
    W, H_ = 1.05, 1.62                                           # 굴의 반너비와 높이
    U, V = np.meshgrid(LIN(x0, x1, 110), LIN(0, 1, 26), indexing='ij')
    n.grid(G_(U, y-W+2*W*V, z0+.10), shade('#8a8478', (.76+.4*fuzz(U*3, V*4, 1.4, 5, 3))*np.where(np.abs(((U*1.6) % 1)-.5) > .47, .7, 1)), 'granite', flip=False)
    n.box(((x0+x1)/2, y-W-.05, z0+.14), ((x1-x0)/2, .07, .15), '#a59b8d', 'granite', .02)
    A = V*pi*.62                                                 # 뒤쪽 벽에서 천장으로 휘어 오른다
    n.grid(G_(U, y+W*np.cos(A), z0+.10+H_*np.sin(A)), shade('#cfc6b0', (.70+.30*(np.abs(((U*2.2) % 1)-.5) < .46))*(.84+.30*fuzz(U*2, V*3, 1.4, 5, 4))), 'plaster', flip=True)
    for a in LIN(x0+.2, x1-.2, 11):                              # 무지개 모양 살
        P = np.array([(a, y+W*math.cos(t), z0+.10+H_*math.sin(t)) for t in LIN(0, pi, 30)])
        n.tube(P, .045, '#8a8f92', 'iron', 7)
    for a in LIN(x0+.6, x1-.6, 9):
        n.ball((a, y+.30, z0+H_-.02), (.10, .07, .06), '#f6e6b0', 'glow', 10)
    ed = y-.42                                                   # 굴 위에 쌓인 모래
    q = fuzz(U*2, V*3, 1.5, 6, 4)
    n.grid(G_(U, ed+(3.0-ed)*V, z0+H_+.22+.26*q+.10*V), shade('#b89c6c', .55+.80*fuzz(U*7, V*9, 1.4, 7, 4)), 'soil', flip=False)
    n.grid(G_(U, ed, z0+H_-.12+(.34+.26*q[:, :1])*V), shade('#94784f', .55+.75*fuzz(U*5, V*2, 1.5, 8, 4)), 'soil', flip=False)
    top = z0+4.15
    B_ = 3.0
    deep = lin('#1f6a80')*(.42+.95*V)[..., None]*(.84+.30*fuzz(U*.9, V*4, 1.5, 4, 5))[..., None]+lin('#bfe0d8')*(np.clip(V-.55, 0, 1)*np.abs(np.sin(U*2.2+V*3))*.55)[..., None]
    n.grid(G_(U, B_, z0+H_+.3+(top-z0-H_-.3)*V), np.clip(deep, 0, 1), 'plaster', flip=False)
    n.grid(G_(U, B_-.02+1.0*V, top+.035*np.sin(U*4+V*3)), np.clip(lin('#2f8aa0')*(.75+.5*fuzz(U*2, V*3, 1.5, 9, 4))[..., None]+lin('#e0efe8')*(np.abs(np.sin(U*5+V*7)) > .93)[..., None]*.4, 0, 1), 'water', flip=False)
    for a in (x0, x1):
        n.box((a, (y-W+B_)/2+.3, z0+.95), (.09, (B_-y+W)/2+.3, .95), '#a59b8d', 'granite', .03)
        n.box((a, B_+.45, (z0+top)/2), (.09, .55, (top-z0)/2), '#a59b8d', 'granite', .03)
    for i in range(16):                                          # 물풀
        a, b, L = r.uniform(x0+.3, x1-.3), r.uniform(.6, 2.6), r.uniform(.4, .95)
        h = z0+H_+.38
        P = np.array(smooth([(a, b, h), (a+.08, b, h+L*.5), (a-.05, b, h+L)], 6))
        n.tube(P, LIN(.022, .006, len(P)), '#4f7a3a', 'leaf', 5)
        m = 16
        n.leaves(P[r.integers(0, len(P), m)], nrm(r.normal(0, 1, (m, 3))*(1, .3, .5)+(0, -.3, .4)), .17, np.clip(tone_(('#4f8a3e', '#6fa04c', '#3f7034'), m, r), 0, 1), 'leaf', None, .4, wide=.26)
    n.bake()


def galaxy(P, w=.55, seed=5, m=420):
    """쪽빛 물길에 별이 총총 흐르는 은하수."""
    n = Net(seed)
    r = n.r
    Q = np.array(smooth([tuple(p) for p in P], 20), float)
    Q[:, 2] -= max(0, max(q[2]-clay.sky(*q, w) for q in Q))      # 위로 잘리지 않게 통째로 내린다
    k = len(Q)
    d = nrm(np.gradient(Q, axis=0))
    e = nrm(np.cross(d, np.array(TOV, float)))
    V = LIN(-1, 1, 25)
    t = LIN(0, 1, k)
    W = w*np.interp(t, [0, .08, .9, 1], [.35, .9, 1.05, .75])
    G = Q[:, None]+e[:, None]*(V[None]*W[:, None])[..., None]+np.array(TOV)*(.05*np.cos(V*pi/2)+.03*np.sin(t*40)[:, None]*(1-V**2)[None])[..., None]
    f = fuzz(np.outer(t*9, np.ones(25)), V[None]*1.4+np.sin(t*14)[:, None], 1.6, seed, 5)
    core = np.exp(-(V/.42)**2)[None]
    T = lin('#22306a')*(.65+.7*f)[..., None]+lin('#8a78c0')*(core*np.clip(f-.30, 0, 1)*1.5)[..., None]+lin('#c8d4ec')*(core*np.clip(f-.55, 0, 1)*1.7)[..., None]
    n.grid(G, np.clip(T, 0, 1), 'cloth', flip=False)
    n.grid(G-np.array(TOV)*.03, '#1a2452', 'cloth', part=n.p, flip=True)
    for i in range(m):
        j, v = int(r.integers(1, k-1)), float(np.clip(r.normal(0, .45), -1.15, 1.15))
        p = Q[j]+e[j]*v*W[j]+np.array(TOV)*.08
        n.ball(tuple(p), r.choice((.014, .022, .034, .050), p=(.42, .33, .18, .07)), ('#f8f2d8', '#d8e4f8', '#f0d8e8')[i % 3], 'glow', 6)
    n.bake()


def wingwall(x, y, z, s=1.0, wall='#5f8fa4', seed=4):
    """깃털 하나하나를 그려 넣은 날개 담벼락. 가운데 서면 날개 단 사람이 된다."""
    n = Net(seed)
    r = n.r
    W, H_ = 2.05, 2.75
    U, V = np.meshgrid(LIN(-W, W, 120), LIN(0, H_, 80), indexing='ij')
    f = fuzz(U*1.4, V*1.4, 1.5, 4, 5)
    T = lin(wall)*(.80+.38*f)[..., None]
    peel = (fuzz(U*2.2+4, V*2.2, 1.6, 9, 4) > .70) & (V < .8)
    T = np.where(peel[..., None], lin('#a89c88')*(.8+.4*f)[..., None], T)
    n.grid(G_(U, 0, V), np.clip(T, 0, 1), 'plaster', flip=False)
    n.box((0, .10, H_/2), (W, .09, H_/2), mul(wall, .7), 'plaster', .01)
    m = int(2*W/.20)
    for i in range(m):                                           # 기왓장
        a = -W+.10+.20*i
        n.tube(np.array([(a, -.16, H_+.02), (a, .10, H_+.16), (a, .32, H_+.03)]), .075, '#4a525c', 'tile', 9)

    def plume(p, d, L, w, c):
        d = np.array(d, float)/np.linalg.norm(d)
        e = np.array((-d[1], d[0]))
        a, b = np.meshgrid(LIN(-1, 1, 7), LIN(0, 1, 10), indexing='ij')
        k = w*np.sin(np.clip(b*.86+.14, 0, 1)*pi)**.5
        X = p[0]+d[0]*L*b+e[0]*a*k
        Z = p[1]+d[1]*L*b+e[1]*a*k
        t = lin(c)*(.80+.28*(1-np.abs(a))+.22*np.exp(-(a/.15)**2)-.18*(np.abs(((b*9+np.abs(a)*2) % 1)-.5) < .13))[..., None]
        n.grid(G_(X, -.022-.010*(1-a*a), Z), np.clip(t, 0, 1), 'plaster', part=n.p+1, flip=False)
    for q in (-1, 1):
        for row, (m, L, w, c) in enumerate(((11, 1.25, .115, '#e8e4d8'), (9, .82, .11, '#d8c8a8'), (7, .50, .10, '#e0b8a0'))):
            for i in range(m):
                t = i/(m-1)
                p = (q*(.30+1.15*t*(1-.2*row)), 1.35+.85*math.sin(t*2.0)*(1-.12*row)-.10*row*0)
                a = -1.55+1.75*t
                plume(p, (q*math.cos(a), math.sin(a)), L*(.70+.45*math.sin(pi*(.15+.75*t))), w, c)
        P = np.array(smooth([(q*.28, -.035, 1.30), (q*.55, -.035, 1.95), (q*1.05, -.035, 2.28), (q*1.42, -.035, 2.20)], 8))
        n.tube(P, LIN(.075, .045, len(P)), '#e8e4d8', 'plaster', 9)
    put(n.bake(), x, y, z, 0, s)


def oysters(x, y, z, s=1.0, m=7, seed=4):
    """얼음 위에 올린 싱싱한 굴. 울퉁불퉁한 껍데기 속에 뽀얀 굴이 있다."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(1.0, 0), (1.35, .04), (1.52, .16), (1.55, .20), (1.44, .18), (0, .10)], '#8a9aa0', 'iron', seg=70, k=30)
    for i in range(170):
        t, d = r.uniform(0, 2*pi), 1.38*math.sqrt(r.uniform())
        n.box((d*math.cos(t), d*math.sin(t), .20), (r.uniform(.05, .10),)*2+(r.uniform(.04, .08),), '#cfe0e4', 'glass', .015, r.uniform(0, 1.5), r.uniform(-.4, .4))
    P = [(0, 0)]+[(.88*math.cos(2*pi*i/(m-1)), .88*math.sin(2*pi*i/(m-1))) for i in range(m-1)]
    for k, (a, b) in enumerate(P):
        g = r.uniform(0, 2*pi) if k == 0 else math.atan2(b, a)
        e, f = np.array((math.cos(g), math.sin(g), 0)), np.array((-math.sin(g), math.cos(g), 0))
        o = np.array((a, b, .30))
        t = LIN(0, 2*pi, 49)
        q = LIN(0, 1, 12)
        rim = (1+.13*np.sin(t*5+k)+.10*np.sin(t*9+k*2))*(1+.35*np.cos(t))
        rim[-1] = rim[0]
        A_, B_ = np.outer(q, np.cos(t)*rim)*.36, np.outer(q, np.sin(t)*rim)*.26
        Zh = .02+.12*q[:, None]**2+.025*np.sin(np.outer(q*9, np.ones(49))+rim*4)*q[:, None]
        G = o+A_[..., None]*e+B_[..., None]*f+np.stack([0*A_, 0*A_, Zh*np.ones_like(A_)], -1)
        c = np.where((q[:, None] > .84)[..., None], lin('#6f685c'), lin('#d8d4c8'))*(.80+.35*fuzz(A_*9, B_*9, 1.5, 4+k, 4))[..., None]
        n.grid(G, np.clip(c, 0, 1), 'glaze', flip=False)
        n.grid(G-(0, 0, .05), shade('#6a6256', .7+.6*fuzz(A_*8, B_*8, 1.5, k, 4)), 'stone', part=n.p, flip=True)
        n.ball(tuple(o+e*.05+(0, 0, .085)), (.20, .15, .060), '#d8cfb8', 'glaze', 16)
        n.ball(tuple(o+e*.02+f*.03+(0, 0, .115)), (.10, .075, .035), '#e4dcc8', 'glaze', 12)
        n.tube(np.array([o+e*.23*math.cos(v)+f*.17*math.sin(v)+(0, 0, .075+.012*math.sin(v*9)) for v in LIN(-1.8, 1.8, 24)]), .017, '#5f574c', 'glaze', 5)
    put(n.bake(), x, y, z, 0, s)


def seasquirt(x, y, z, s=1.0, seed=4, c='#b8431f'):
    """겉이 오돌토돌한 붉은 멍게."""
    n = Net(seed)
    r = n.r
    U, A = np.meshgrid(LIN(-pi/2, pi/2, 40), LIN(0, 2*pi, 61), indexing='ij')
    f = fuzz(A*1.5, U*2.5, 1.6, seed, 5)
    f[:, -1] = f[:, 0]
    k = 1+.14*(f-.5)
    n.grid(G_(.40*k*np.cos(U)*np.cos(A), .36*k*np.cos(U)*np.sin(A), .50+.50*k*np.sin(U)), shade(c, .62+.75*f), 'glaze', flip=True)
    m = 90
    for i in range(m):
        t = math.acos(1-1.75*(i+.5)/m)
        a = i*2.39996
        d = np.array((math.sin(t)*math.cos(a), math.sin(t)*math.sin(a), math.cos(t)))
        p = d*(.40, .36, .50)*1.0+(0, 0, .50)
        n.ball(tuple(p), r.uniform(.035, .062), tuple(np.clip(lin('#d8692c')*r.uniform(.8, 1.25), 0, 1)), 'glaze', 8)
    for q, a in ((-.15, -.35), (.15, .35)):
        P = np.array([(q, 0, .90), (q*1.4, 0, 1.08), (q*1.7+a*.05, 0, 1.20)])
        n.tube(P, [.11, .085, .080], c, 'glaze', 12)
        n.ball(tuple(P[-1]+(0, 0, .02)), (.055, .055, .02), '#5a1f12', 'glaze', 9)
    for i in range(9):
        a = 2*pi*i/9
        n.tube(np.array([(.18*math.cos(a), .16*math.sin(a), .06), (.32*math.cos(a), .28*math.sin(a), .02)]), [.03, .012], '#7a4a30', 'leaf', 5)
    put(n.bake(), x, y, z, 0, s)


def clayarch(x, y, z, s=1.0, seed=6):
    """색 타일 수천 장을 두른 둥근 도자 미술관. 위에는 유리 돔이 얹혔다."""
    n = Net(seed)
    r = n.r
    cols = ('#b8a07a', '#a8553a', '#5f7f8a', '#c8b48a', '#7a8a5f', '#c88a4a', '#8a6a7a', '#d8cba8')
    lathe_(n, [(1.95, 0), (1.95, 1.75)], '#a89c88', 'plaster', seg=90, k=8)
    m = 58
    for j in range(9):
        for i in range(m):
            t = 2*pi*(i+.5*(j % 2))/m
            if math.sin(t) > .55:
                continue
            if abs(math.atan2(math.cos(t), -math.sin(t))) < .19 and j < 5:
                continue
            c = cols[int((fuzz(np.array([math.cos(t)*2.2+3]), np.array([math.sin(t)*2.2+j*.42]), 1.6, 5, 3)[0]*23)) % 8]
            n.box((1.965*math.cos(t), 1.965*math.sin(t), .13+.185*j), (.098, .016, .083), tuple(np.clip(lin(c)*r.uniform(.8, 1.2), 0, 1)), 'glaze', .008, t+pi/2)
    lathe_(n, [(2.08, 1.72), (2.12, 1.80), (2.08, 1.90), (1.62, 1.92)], '#c4bca8', 'plaster', seg=90, k=20)
    A, B_ = np.meshgrid(LIN(0, 2*pi, 121), LIN(0, pi/2, 30), indexing='ij')
    seam = (np.abs(((A/(2*pi)*18) % 1)-.5) > .465) | (np.abs(((B_/(pi/2)*5) % 1)-.5) > .465)
    n.grid(G_(1.60*np.cos(A)*np.cos(B_), 1.60*np.sin(A)*np.cos(B_), 1.90+1.02*np.sin(B_)), np.clip(np.where(seam[..., None], lin('#d4d8d8'), lin('#7fa4ac')*(.80+.35*fuzz(A*1.5, B_*3, 1.4, 4, 3))[..., None]), 0, 1), 'glass', flip=False)
    n.box((0, -2.02, .46), (.32, .10, .46), '#5a4434', 'wood', .012)
    n.box((0, -2.10, .98), (.52, .26, .045), '#8a8478', 'iron', .01)
    put(n.bake(), x, y, z, 0, s)


def tulip(n, x, y, z, s, c, r):
    """n에 튤립 한 송이를 더한다."""
    lean = np.array((r.normal(0, .06), r.normal(0, .05)))
    P = np.array(smooth([(x, y, z), (x+lean[0]*.5, y+lean[1]*.5, z+.45*s), (x+lean[0], y+lean[1], z+.90*s)], 6))
    n.tube(P, .030*s, '#6f8f44', 'leaf', 7)
    for q in (-1, 1):
        d = np.array((q*r.uniform(.6, 1.0), r.uniform(-.8, .2), 1.5))
        blade(n, (x, y, z+.02), d, .62*s, .085*s, '#5f8a44')
    o = P[-1]
    q = lin(c)*r.uniform(.88, 1.12)
    for k in range(6):
        a = pi*k/3+(k % 2)*.0+.2
        R_ = (.165 if k % 2 else .185)*s
        U, V = np.meshgrid(LIN(-1, 1, 7), LIN(0, 1, 9), indexing='ij')
        w = .60*np.sin(np.clip(V*.90+.10, 0, 1)*pi)**.55
        t = a+U*w
        rr = R_*np.sin(np.clip(V*.72+.12, 0, 1)*pi)**.7*(1.02 if k % 2 else .96)
        G = o+G_(rr*np.cos(t), rr*np.sin(t), .46*s*V-.02)
        T = q*(.72+.38*V+.14*np.cos(U*3))[..., None]
        n.grid(G, np.clip(T, 0, 1), 'cloth', part=n.p+1, flip=False)
        n.grid(G-np.stack([np.cos(t), np.sin(t), 0*t], -1)*.008, np.clip(T*.7, 0, 1), 'cloth', part=n.p, flip=True)


def blade(n, p, d, L, w, c):
    """길쭉한 잎."""
    p, d = np.asarray(p, float), nrm(np.asarray(d, float))
    e = nrm(np.cross(d, (0, 0, 1.)))
    f = np.cross(e, d)
    U, V = np.meshgrid(LIN(-1, 1, 5), LIN(0, 1, 9), indexing='ij')
    half = w*np.sin(np.clip(V*.92+.08, 0, 1)*pi)**.6
    G = p+d*(L*V)[..., None]+e*(U*half)[..., None]+f*(.35*np.abs(U)*half)[..., None]-np.stack([0*V, 0*V, .22*L*V*V], -1)
    k = lin(c)*(.72+.36*V+.2*np.exp(-(U/.2)**2))[..., None]
    n.grid(G, np.clip(k, 0, 1), 'leaf', part=n.p+1, flip=False)
    n.grid(G-f*.006, np.clip(k*.7, 0, 1), 'leaf', part=n.p, flip=True)


def tulips(z, pts, cols=('#b8303a', '#d8a02c', '#d8788a', '#e8e0d0', '#7a4a8a'), s=.8, seed=4, k=9):
    """튤립 꽃밭. pts마다 k송이씩 모아 심는다."""
    n = Net(seed)
    r = n.r
    for i, (x, y) in enumerate(pts):
        c = cols[i % len(cols)]
        for j in range(k):
            a, d = j*2.4, .10+.105*math.sqrt(j)*1.2
            u, v = x+d*math.cos(a), y+.75*d*math.sin(a)
            tulip(n, u, v, float(z(u, v)), s*r.uniform(.85, 1.12), c, r)
    n.bake()


def bigtulips(x, y, z, s=1.0, cols=('#b8303a', '#d8a02c', '#c86a86'), seed=5):
    """사람 키보다 큰 튤립 세 송이."""
    n = Net(seed)
    for i, (a, b, k) in enumerate(((0, 0, 1.0), (-.78, .22, .84), (.80, .18, .88))):
        tulip(n, a, b, 0, 3.0*k, cols[i % len(cols)], n.r)
    put(n.bake(), x, y, z, 0, s)


def goldeneggs(x, y, z, s=1.0, m=6, seed=4):
    """붉은 보자기를 깐 상자에 담겨 하늘에서 내려온 금빛 알 여섯 개."""
    n = Net(seed)
    r = n.r
    n.box((0, 0, .26), (1.05, .78, .24), '#c9a03c', 'gold', .03)
    for i in range(12):
        n.box((-.92+.168*i, -.79, .26), (.012, .012, .20), '#8a6420', 'gold', .002)
    U, V = np.meshgrid(LIN(-1, 1, 60), LIN(-1, 1, 50), indexing='ij')
    q = np.maximum(np.abs(U), np.abs(V))
    fold = .06*np.sin(U*13+V*5)*np.clip(q-.35, 0, 1)
    Zc = .46+fold-.42*np.clip(q-.80, 0, 1)*2.0
    n.grid(G_(U*1.22+.04*np.sin(V*9), V*.96+.04*np.sin(U*9), Zc), shade('#9a2a24', .74+.42*(fold*8+.5)), 'cloth', flip=False)
    P = [(-.55, .22), (0, .30), (.55, .22), (-.32, -.24), (.28, -.26), (0, .02)]
    for i, (a, b) in enumerate(P[:m]):
        h = .50 if i < 5 else .98
        U, A = np.meshgrid(LIN(-pi/2, pi/2, 40), LIN(0, 2*pi, 49), indexing='ij')
        w = .275*np.cos(U)*(1-.16*np.sin(U))
        n.grid(G_(a+w*np.cos(A), b+w*np.sin(A), h+.36+.38*np.sin(U)), shade('#d8a834', .86+.22*fuzz(A*2, U*3, 1.5, i, 4)), 'gold', flip=True)
    put(n.bake(), x, y, z, 0, s)


def blackmuseum(x, y, z, s=1.0, seed=5):
    """검은 벽돌로 쌓은 네모난 박물관과 둥근 담."""
    n = Net(seed)
    r = n.r
    for cx, cy, w, d, h in ((0, .55, 1.45, .90, 2.05),):
        n.box((cx, cy, h/2), (w, d, h/2), '#3a3634', 'stone', .01)
        for j in range(int(h/.135)):
            for i in range(int(2*w/.30)+1):
                a = -w+.30*(i+.5*(j % 2))
                if abs(a) < w-.05:
                    n.box((cx+a, cy-d-.006, .07+.135*j), (.140, .012, .058), tuple(np.clip(lin('#45403c')*r.uniform(.65, 1.35), 0, 1)), 'stone', .006)
        n.box((cx, cy, h+.03), (w+.06, d+.06, .045), '#5a5450', 'stone', .01)
        n.box((cx, cy, h+.30), (w*.45, d*.45, .26), '#6f8a92', 'glass', .02)
    a = LIN(pi*1.08, pi*1.92, 40)
    for j in range(7):
        for i in range(36):
            t = pi*1.06+(pi*.88)*(i+.5*(j % 2))/36
            if abs(t-1.5*pi) < .20:
                continue
            n.box((2.35*math.cos(t), .55+1.70*math.sin(t), .07+.135*j), (.092, .055, .058), tuple(np.clip(lin('#4a4440')*r.uniform(.65, 1.35), 0, 1)), 'stone', .006, math.atan2(1.70*math.cos(t), -2.35*math.sin(t)))
    n.box((0, -.37, .42), (.34, .04, .42), '#6f8a92', 'glass', .008)
    for q in (-.34, 0, .34):
        n.box((q, -.41, .42), (.014, .012, .42), '#c9c4b8', 'iron', .002)
    n.box((0, -.52, .90), (.55, .22, .035), '#7f7a74', 'iron', .008)
    put(n.bake(), x, y, z, 0, s)


def gayaarmor(x, y, z, s=1.0, seed=4):
    """철판을 못으로 이어 만든 가야 갑옷과 투구. 나무 걸이에 걸려 있다."""
    n = Net(seed)
    r = n.r
    n.rods([(0, .05, 0)], [(0, .05, 2.5)], .055, '#7d5636', 'wood', 10)
    n.box((0, .05, .05), (.42, .34, .06), '#7d5636', 'wood', .015)
    v = LIN(0, 1, 40)
    A = LIN(0, 2*pi, 73)
    W = np.interp(v, [0, .25, .55, .80, .92, 1], [.66, .58, .64, .72, .62, .34])
    G = G_(W[:, None]*np.cos(A), .62*W[:, None]*np.sin(A), .85+1.05*v[:, None]*np.ones_like(A))
    f = fuzz(np.broadcast_to(A[None]*3, (40, 73)), np.broadcast_to(v[:, None]*5, (40, 73)), 1.5, 4, 5)
    rows, cols = np.floor(v*5)[:, None], np.floor(((A/(2*pi)*14)[None]+.5*(np.floor(v*5)[:, None] % 2)))
    edge = (np.abs(((v*5) % 1)-.5)[:, None] > .44) | (np.abs((((A/(2*pi)*14)[None]+.5*(rows % 2)) % 1)-.5) > .46)
    T = lin('#5a5652')*(.62+.75*f)[..., None]*(1+.10*((rows+cols) % 2))[..., None]+lin('#8a4a2c')*(np.clip(f-.58, 0, 1)*.9)[..., None]
    T = np.where(edge[..., None], T*.48, T)
    n.grid(G, np.clip(T, 0, 1), 'iron', flip=True)
    for j in range(6):
        for i in range(28):
            a = 2*pi*i/28
            w = float(np.interp(j/5.0*.98+.01, v, W))
            if math.sin(a) < .3:
                n.ball((w*1.02*math.cos(a), .62*w*1.02*math.sin(a), .85+1.05*(j/5.0*.98+.01)), .020, '#8f8a84', 'iron', 6)
    U, B_ = np.meshgrid(LIN(0, pi/2, 20), A, indexing='ij')      # 투구
    f = fuzz(B_*3, U*4, 1.5, 7, 4)
    k = (np.abs(((B_/(2*pi)*16) % 1)-.5) > .44)
    n.grid(G_(.36*np.cos(U)*np.cos(B_), .36*np.cos(U)*np.sin(B_), 2.42+.44*np.sin(U)), np.clip(np.where(k[..., None], lin('#4a4642')*.6, lin('#625d58')*(.65+.7*f)[..., None]), 0, 1), 'iron', flip=False)
    n.ball((0, 0, 2.90), (.07, .07, .08), '#8a6a34', 'gold', 10)
    n.tube(np.array([(.37*math.cos(a), .37*math.sin(a), 2.42) for a in A]), .030, '#6f6a64', 'iron', 8, cap=False)
    for i in range(11):
        a = pi+.15+(pi-.3)*i/10
        n.box((.35*math.cos(a), .35*math.sin(a)+.02, 2.27), (.045, .016, .13), '#5a5652', 'iron', .005, a+pi/2)
    for q in (-1, 1):                                            # 어깨 가리개
        for j in range(5):
            n.box((q*(.66+.05*j), 0, 1.72-.14*j), (.15, .25-.01*j, .065), tuple(np.clip(lin('#5a5652')*r.uniform(.8, 1.25), 0, 1)), 'iron', .012, 0, q*.55)
    put(n.bake(), x, y, z, 0, s)


def eggdome(x, y, z, s=1.0, seed=4):
    """알을 닮은 산꼭대기 천문대. 천장이 열려 망원경이 나와 있다."""
    n = Net(seed)
    r = n.r
    U, A = np.meshgrid(LIN(-.55, pi/2, 60), LIN(0, 2*pi, 121), indexing='ij')
    w = 1.35*np.cos(U)*(1-.14*np.sin(U))
    G = G_(w*np.cos(A), w*np.sin(A), 1.12+1.70*np.sin(U))
    front = np.angle(np.exp(1j*(A+pi/2-.35)))
    slit = (np.abs(front) < .19) & (U > .55)
    seam = (np.abs(((A/(2*pi)*16) % 1)-.5) > .475) | (np.abs(((U*3.1) % 1)-.5) > .475)
    T = np.where(seam[..., None], lin('#a8a498'), lin('#d8d4c8')*(.90+.14*fuzz(A*2, U*3, 1.5, 4, 4))[..., None])
    T = np.where(slit[..., None], lin('#22262c'), T)
    n.grid(G, np.clip(T, 0, 1), 'plaster', flip=False)
    lathe_(n, [(1.30, 0), (1.30, .30), (1.42, .34), (1.42, .44), (1.2, .46)], '#a8a090', 'granite', seg=70, k=24)
    for i in range(14):
        a = 2*pi*i/14
        n.box((1.34*math.cos(a)*1.0, 1.34*math.sin(a), .86), (.11, .03, .15), '#e8c87a' if i % 3 == 0 else '#5f7f88', 'glow' if i % 3 == 0 else 'glass', .006, a+pi/2)
    a, b = np.array((.10, -.42, 2.15)), np.array((.62, -1.55, 3.05))
    n.rods([tuple(a)], [tuple(b)], .16, '#d4d6d2', 'glaze', 22)
    n.rods([tuple(a+(b-a)*.82)], [tuple(b)], .20, '#4f5f6a', 'glaze', 22)
    n.ball(tuple(b), (.17, .17, .17), '#8fb4bc', 'glass', 16)
    n.box((0, -1.36, .40), (.22, .06, .40), '#6a4a34', 'wood', .01)
    put(n.bake(), x, y, z, 0, s)


def skybike(a, b, s=1.0, c='#a8382c', coat='#4f7a9a', hair='short', t=.5):
    """하늘에 맨 줄 위를 달리는 자전거."""
    from goods import wheel
    a, b = np.array(a, float), np.array(b, float)
    n = Net(3)
    P = np.array([a+(b-a)*u-(0, 0, .22*math.sin(pi*u)) for u in LIN(0, 1, 40)])
    n.tube(P, .034, '#5f666a', 'iron', 7)
    for q in (a, b):
        n.box((q[0], q[1], q[2]/2), (.16, .16, q[2]/2+.05), '#a8382c', 'iron', .02)
        n.box((q[0], q[1], q[2]+.10), (.42, .42, .05), '#8a6240', 'wood', .012)
    o = a+(b-a)*t-(0, 0, .22*math.sin(pi*t))+(0, 0, .02)
    for q in (-.52, .52):
        w = o+np.array((q*s, 0, .36*s))
        n.tube(np.array([w+np.array((.36*s*math.cos(v), 0, .36*s*math.sin(v))) for v in LIN(0, 2*pi, 33)]), .030*s, '#2f3236', 'iron', 7, cap=False)
        for i in range(9):
            v = 2*pi*i/9
            n.rods([tuple(w)], [tuple(w+np.array((.35*s*math.cos(v), 0, .35*s*math.sin(v))))], .007, '#c4c8c8', 'iron', 4)
    J = lambda u, h: tuple(o+np.array((u*s, 0, h*s)))
    for p, q in (((-.52, .36), (-.10, .36)), ((-.10, .36), (.30, .86)), ((-.52, .36), (-.22, .84)), ((-.22, .84), (.30, .86)), ((-.10, .36), (-.24, .92)), ((.30, .86), (.52, .36)), ((.30, .86), (.28, 1.02))):
        n.rods([J(*p)], [J(*q)], .030*s, c, 'glaze', 8)
    n.box(J(-.26, .95), (.13*s, .06*s, .03*s), '#2f2a28', 'cloth', .01)
    n.rods([tuple(o+np.array((.28*s, -.20*s, 1.03*s)))], [tuple(o+np.array((.28*s, .20*s, 1.03*s)))], .020*s, '#2f3236', 'iron', 7)
    n.box(tuple(o+np.array((0, 0, -.75*s))), (.10*s, .10*s, .16*s), '#c9a03c', 'iron', .02)       # 균형추
    n.rods([tuple(o+np.array((0, 0, -.60*s)))], [J(-.10, .36)], .014*s, '#5f666a', 'iron', 5)
    n.bake()
    char(float(o[0]-.24*s), float(o[1]), float(o[2]+.44*s), .98*s, -pi/2+.35, coat, hair, hands=((-.18, -.52, .98), (.18, -.52, .98)), pants='#4a5266', sit=True)


def sailship(x, y, z, s=1.0, rz=0.0, sail='#a03228', hull='#7d5636', seed=4, mark=None):
    """돛을 활짝 편 옛 나무배. 널판 결과 밧줄이 보인다."""
    n = Net(seed)
    r = n.r
    L = 2.0
    U, V = np.meshgrid(LIN(-1, 1, 60), LIN(0, 1, 14), indexing='ij')
    w = .62*np.interp(U, [-1, -.85, -.4, .4, .85, 1], [.40, .74, 1, 1, .62, .16])
    f = np.interp(V, [0, .4, 1], [.45, .84, 1.0])
    top = .62+.34*np.abs(U)**2.4
    for q in (-1, 1):
        plank = .74+.36*(np.abs(((V*5) % 1)-.5) < .42)
        n.grid(G_(U*L*(.90+.10*V), q*w*f, V*top), shade(hull, plank*(.82+.40*fuzz(U*7, V*5, 1.6, 4, 4))), 'wood', flip=q > 0)
    n.grid(G_(U[:, :2]*L, np.concatenate([-w[:, :1], w[:, :1]], 1), top[:, :2]-.10), shade('#a8804e', .8+.3*(np.abs(((U[:, :2]*9) % 1)-.5) < .43)), 'wood', flip=False)
    for q in (-1, 1):
        n.tube(np.array([(u*L, q*float(np.interp(u, U[:, 0], w[:, 0])), .62+.34*abs(u)**2.4+.02) for u in LIN(-1, 1, 40)]), .040, mul(hull, .7), 'wood', 7)
    n.box((L*.985, 0, .62), (.05, .20, .34), mul(hull, .8), 'wood', .02)
    for mx, h, sw in ((-.45, 3.1, 1.0), (.85, 2.5, .80)):
        n.rods([(mx, 0, .3)], [(mx, 0, h)], .055, '#6a4a32', 'wood', 10)
        a, b = np.meshgrid(LIN(-1, 1, 30), LIN(0, 1, 40), indexing='ij')
        bulge = .34*sw*np.cos(a*pi/2)*np.sin(np.clip(b*.9+.1, 0, 1)*pi)**.6
        X, Z_ = mx+a*.72*sw*(1-.12*b)+.04, 1.05+(h-1.25)*b
        rib = np.abs(((b*7) % 1)-.5) > .45
        T = np.where(rib[..., None], lin('#8a6240'), lin(sail)*(.74+.40*fuzz(a*2, b*5, 1.5, 5, 4)+.10*np.cos(b*44))[..., None])
        n.grid(G_(X, -.10-bulge, Z_), np.clip(T, 0, 1), 'cloth', flip=False)
        n.grid(G_(X, -.08-bulge, Z_), np.clip(T*.7, 0, 1), 'cloth', part=n.p, flip=True)
        for q in (-1, 1):
            n.rods([(mx+q*.70*sw, -.08, 1.05)], [(q*L*.8, 0, .85)], .010, '#c8b890', 'straw', 4)
    n.rods([(-.45, 0, 3.1)], [(-.45, 0, 3.45)], .02, '#6a4a32', 'wood', 6)
    a, b = np.meshgrid(LIN(0, 1, 14), LIN(-1, 1, 6), indexing='ij')
    n.grid(G_(-.45+.62*a, .05*np.sin(a*9), 3.32+.13*b*(1-a*.8)), '#c9a03c', 'cloth', flip=False)
    put(n.bake(), x, y, z, rz, s)


def stilthouse(x, y, z, s=1.0, seed=4):
    """다락처럼 높이 지은 가야 창고. 통나무 기둥과 사다리, 볏짚 지붕이 있다."""
    n = Net(seed)
    r = n.r
    for a in (-.85, 0, .85):
        for b in (-.52, .52):
            n.rods([(a, b, -.05)], [(a, b, 1.55)], .095, ('#7d5c3c', '#8f6c48')[int(a*2+b) % 2], 'wood', 11)
    for i in range(16):
        n.rods([(-1.12+.15*i, -.72, 1.60)], [(-1.12+.15*i, .72, 1.60)], .070, ('#9a7448', '#86633e', '#a8804e')[i % 3], 'wood', 9)
    for j in range(7):                                           # 통나무 벽
        for b in (-.50, .50):
            n.rods([(-.92, b, 1.74+.13*j)], [(.92, b, 1.74+.13*j)], .066, ('#9a7448', '#86633e', '#a8804e')[(j+(b > 0)) % 3], 'wood', 9)
        for a in (-.86, .86):
            n.rods([(a, -.56, 1.74+.13*j)], [(a, .56, 1.74+.13*j)], .066, ('#86633e', '#a8804e', '#9a7448')[j % 3], 'wood', 9)
    n.box((-.20, -.585, 2.02), (.23, .03, .30), '#4a3222', 'wood', .01)
    U, V = np.meshgrid(LIN(-1.25, 1.25, 50), LIN(-1, 1, 40), indexing='ij')
    sag = .10*(1-np.abs(U/1.25)**2)
    f = fuzz(U*3, V*8, 1.6, 4, 5)
    Zr = 3.42-1.05*np.abs(V)**1.15-sag+.05*(f-.5)
    n.grid(G_(U, V*.98, Zr), shade('#b8924e', .55+.85*fuzz(U*16, V*3, 1.4, 6, 3)), 'straw', flip=False)
    n.grid(G_(U, V*.98, Zr-.13), '#7a5c30', 'straw', part=n.p, flip=True)
    m = 900
    a, b = r.uniform(-1.25, 1.25, m), r.uniform(-1, 1, m)
    P = np.stack([a, b*.98, 3.44-1.05*np.abs(b)**1.15-.10*(1-np.abs(a/1.25)**2)], 1)
    n.leaves(P, nrm(np.stack([r.normal(0, .1, m), np.sign(b)*.9, -.75*np.ones(m)], 1)), .24, np.clip(tone_(('#b8924e', '#cfa95f', '#9a7638'), m, r), 0, 1), 'straw', None, .3, wide=.10)
    n.rods([(-1.32, 0, 3.40)], [(1.32, 0, 3.40)], .08, '#8a6a3a', 'straw', 9)
    for q in (-1, 1):                                            # 사다리
        n.rods([(-.20+q*.20, -1.45, -.02)], [(-.20+q*.17, -.66, 1.68)], .040, '#8a6240', 'wood', 8)
    for i in range(7):
        t = (i+.6)/7
        n.rods([(-.40+.03*t, -1.45+.79*t, 1.70*t)], [(.0-.03*t, -1.45+.79*t, 1.70*t)], .030, '#a07a50', 'wood', 7)
    put(n.bake(), x, y, z, 0, s)


def goldpagoda(x, y, z, s=1.0, seed=4, c='#8a5a4a'):
    """파도를 잠재웠다는 붉은 무늬 돌을 차곡차곡 쌓은 작은 탑."""
    n = Net(seed)
    r = n.r
    h = 0
    for i, (w, t) in enumerate(((.62, .26), (.50, .20), (.56, .16), (.42, .20), (.48, .15), (.34, .18), (.40, .13), (.26, .16), (.30, .11), (.17, .15))):
        q = 41
        a = LIN(0, 2*pi, q)
        rr = w*(1+.10*(fuzz(np.cos(a)*1.6+i*3, np.sin(a)*1.6, 1.5, seed+i, 4)-.5)*2)*(np.abs(np.cos(a))**4+np.abs(np.sin(a))**4)**-.25
        rr[-1] = rr[0]
        v = np.array((0, .15, .85, 1.0))
        k = np.array((.93, 1.0, 1.0, .92))
        G = G_(np.outer(k, rr*np.cos(a)), np.outer(k, rr*np.sin(a)), h+t*v[:, None]*np.ones(q))
        f = fuzz(np.broadcast_to(a[None]*3+i, (4, q)), np.broadcast_to(v[:, None]*2, (4, q)), 1.5, i, 4)
        T = lin(c)*(.65+.7*f)[..., None]+lin('#c8a898')*(np.clip(f-.62, 0, 1)*1.4)[..., None]
        n.grid(G, np.clip(T, 0, 1), 'granite', flip=True)
        e = LIN(0, 1, 5)
        n.grid(G_(np.outer(e, .92*rr*np.cos(a)), np.outer(e, .92*rr*np.sin(a)), h+t), shade(c, .85+.2*fuzz(np.outer(e, np.cos(a))*4, np.outer(e, np.sin(a))*4, 1.4, i, 3)), 'granite', part=n.p, flip=False)
        h += t
    put(n.bake(), x, y, z, 0, s)


def propplane(x, y, z, s=1.0, rz=0.0, c='#c8b87a', stripe='#34507a', seed=4, wheels=True, up=0.0):
    """프로펠러가 달린 작은 비행기. 이어 붙인 판과 못, 조종석 유리가 보인다. 머리는 -X."""
    n = Net(seed)
    U, A = np.meshgrid(LIN(0, 1, 80), LIN(0, 2*pi, 49), indexing='ij')
    X = -1.55+3.25*U
    w = np.interp(U, [0, .04, .16, .42, .75, 1], [.26, .32, .36, .34, .20, .07])
    h = np.interp(U, [0, .04, .16, .42, .75, 1], [.28, .34, .40, .42, .25, .13])
    zc = .92+.10*U
    G = G_(X, w*np.cos(A), zc+h*np.sin(A))
    T = lin(c)*(.88+.16*fuzz(U*5, A*2, 1.5, 4, 4))[..., None]
    T = np.where((np.abs(((U*11) % 1)-.5) > .475)[..., None], T*.72, T)
    T = np.where((np.abs(np.sin(A)*h+.02) < .055)[..., None], lin(stripe), T)
    T = np.where((U < .115)[..., None], lin(stripe), T)
    n.grid(G, np.clip(T, 0, 1), 'glaze', flip=False)
    n.grid(np.stack([G[0], np.broadcast_to(np.array((-1.55, 0, .92)), G[0].shape)], 0), '#4a4d50', 'iron', flip=True)
    for i in range(7):                                           # 별 모양 엔진
        t = 2*pi*i/7
        n.rods([(-1.57, .09*math.cos(t), .92+.09*math.sin(t))], [(-1.57, .22*math.cos(t), .92+.22*math.sin(t))], .045, '#6f7478', 'iron', 8)
    n.ball((-1.66, 0, .92), (.16, .10, .10), stripe, 'glaze', 16)
    for q in (.5, .5+pi):
        d = np.array((0, math.cos(q), math.sin(q)))
        for u in LIN(.10, .74, 9):
            n.box(tuple(np.array((-1.68, 0, .92))+d*u), (.014, .075-.03*abs(u-.45), .05), '#7d5636' if u < .62 else '#d0a23c', 'wood', .006, 0, 0)
        n.rods([tuple(np.array((-1.68, 0, .92))+d*.05)], [tuple(np.array((-1.68, 0, .92))+d*.80)], .034, '#7d5636', 'wood', 7)
    for z0, L, x0, ch in ((1.44, 2.25, -.62, .62),):             # 높은 날개
        U, V = np.meshgrid(LIN(-1, 1, 90), LIN(0, 1, 16), indexing='ij')
        k = ch*np.sqrt(np.clip(1-np.abs(U)**7, 0, 1))
        for sg in (1, -1):
            t = .055*np.sin(np.clip(V, .001, 1)**.55*pi)*sg+.02*np.sin(V*pi)
            C_ = np.where((np.abs(((U*8) % 1)-.5) > .46)[..., None], lin(c)*.75, lin(c))
            C_ = np.where((np.abs(np.abs(U)-.80) < .045)[..., None], lin(stripe), C_)
            n.grid(G_(x0+.02*np.abs(U)+k*V, U*L, z0+t+.10*np.abs(U)), np.clip(C_*(1 if sg > 0 else .7), 0, 1), 'glaze', part=n.p+(sg > 0), flip=sg < 0)
    for q in (-1, 1):
        n.rods([(-.42, q*.30, .74), (-.10, q*.30, .74)], [(-.42, q*1.35, 1.48), (-.10, q*1.35, 1.48)], .026, mul(c, .8), 'glaze', 7)
        for a in (-.52, .02):
            n.rods([(a, q*.20, 1.24)], [(a, q*.24, 1.44)], .022, mul(c, .8), 'glaze', 6)
    n.box((-.72, 0, 1.24), (.10, .23, .14), '#6f98a4', 'glass', .04, 0, -.5)
    n.box((-.20, 0, 1.26), (.36, .245, .10), '#6f98a4', 'glass', .03)
    for q in (-1, 1):                                            # 꼬리 날개
        U, V = np.meshgrid(LIN(0, 1, 14), LIN(0, 1, 8), indexing='ij')
        n.grid(G_(1.28+.12*U+(.44-.16*U)*V, q*(.06+.72*U), 1.03), c, 'glaze', flip=q > 0)
        n.grid(G_(1.28+.12*U+(.44-.16*U)*V, q*(.06+.72*U), 1.00), mul(c, .75), 'glaze', part=n.p, flip=q < 0)
    U, V = np.meshgrid(LIN(0, 1, 14), LIN(0, 1, 8), indexing='ij')
    for q in (-.014, .014):
        n.grid(G_(1.22+.26*U+(.50-.22*U)*V, q, 1.05+.66*U), shade(stripe, .9+.2*(np.abs(U-.6) < .1)), 'glaze', part=n.p+(q < 0), flip=q > 0)
    if wheels:
        for q in (-1, 1):
            n.rods([(-.78, q*.20, .62)], [(-.88, q*.48, .22)], .030, '#6f7478', 'iron', 7)
            n.rods([(-.88, q*.44, .20)], [(-.88, q*.56, .20)], .19, '#2a2a2c', 'glaze', 22)
            n.rods([(-.88, q*.565, .20)], [(-.88, q*.57, .20)], .09, '#a8acae', 'iron', 14)
        n.rods([(1.50, 0, .88)], [(1.62, 0, .74)], .022, '#6f7478', 'iron', 6)
        n.rods([(1.62, -.03, .70)], [(1.62, .03, .70)], .07, '#2a2a2c', 'glaze', 14)
    ob = n.bake()
    ob.rotation_euler = (0, up, rz)
    ob.location = (x, y, z)
    ob.scale = (s, s, s)


from models5 import *                                            # 다섯째 묶음
