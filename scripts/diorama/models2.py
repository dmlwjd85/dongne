"""models2.py  실제 비율과 재질로 빚은 물건들(둘째 묶음). models.py 끝에서 함께 불러오므로 장면에서는 M.이름 으로 쓴다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, ripe
from figures import mul, char
from goods import tame, window, UPV, TOV, rock_cols, facet, STONE_, moss_, crackle

LIN = np.linspace
E, K, R, B, S, H, O = C.ell, C.cap, C.rope, C.brick, C.spun, C.hoop, C.disc
XV = np.array((1., 0, 0))


def G_(X, Y, Z):
    return np.stack(np.broadcast_arrays(X, Y, Z), -1).astype(float)


def shade(c, t):
    """색 하나를 점마다 다른 밝기로."""
    return np.clip(lin(c)*np.asarray(t)[..., None], 0, 1)


def lathe_(n, prof, c, kind='plaster', o=(0, 0, 0), seg=48, k=40, wob=0.0, tint=None, seed=1, sq=1.0):
    """(반지름, 높이) 목록을 돌려 깎은 몸. 아래에서 위로 적는다."""
    P = np.array(prof, float)
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = np.unique(np.r_[LIN(0, t[-1], k), t])
    r_, h_ = np.interp(q, t, P[:, 0]), np.interp(q, t, P[:, 1])
    a = LIN(0, 2*pi, seg+1)
    R_ = r_[:, None]*(1+(wob*(fuzz(a[None]*3*np.ones_like(h_[:, None]), h_[:, None]*3*np.ones_like(a), 1.5, seed, 4)-.5) if wob else 0))*np.ones_like(a)
    if wob:
        R_[:, -1] = R_[:, 0]
    T = shade(c, np.ones(R_.shape)) if tint is None else np.clip(tint(a[None]*np.ones_like(R_), h_[:, None]*np.ones_like(R_)), 0, 1)
    n.grid(G_(o[0]+R_*np.cos(a), o[1]+R_*sq*np.sin(a), o[2]+h_[:, None]), T, kind, flip=True)


# ------------------------------------------------------------------ 배추, 삼엽충, 목화
def cabbage(x, y, z, s=1.0, seed=3, detail=True):
    """속이 꽉 찬 고랭지 배추. 흰 잎줄기와 쪼글쪼글한 푸른 잎이 겹겹이 벌어진다."""
    n = Net(seed)
    r = n.r
    cabbage_(n, 0, 0, 0, 1.0, r, detail)
    put(n.bake(), x, y, z, 0, s)


def cabbage_(n, x, y, z, s, r, detail=True):
    m, k = (21, 22) if detail else (9, 9)
    U, V = np.meshgrid(LIN(-1, 1, m), LIN(0, 1, k), indexing='ij')
    rows = ((5, .30, .10, .98, .62, '#d8d68a', '#e8e4c0'), (6, .42, .34, .92, .74, '#a8bd5c', '#e4e2c4'), (7, .55, .70, .82, .86, '#6f9440', '#dcdcc0'), (8, .62, 1.12, .66, .95, '#4f7a30', '#d0d4b4')) if detail else ((5, .50, .34, .95, .80, '#9ab54e', '#d8dcb4'), (6, .62, .80, .86, 1.0, '#6f9a40', '#d0d6ac'), (7, .70, 1.15, .66, 1.12, '#4f7a30', '#b8c890'))
    if detail:
        lathe_(n, [(.05, .02), (.34, .12), (.44, .42), (.34, .80), (.10, .96), (0, .98)], '#d8dc9a', 'leaf', (x, y, z), 30, 20)
    else:
        n.ball((x, y, z+.42*s), (.46*s, .46*s, .44*s), '#a9bd62', 'leaf', 12)
    for j, (c, w, open_, h, L, edge, rib) in enumerate(rows):
        for i in range(c):
            a = 2*pi*(i+.5*(j % 2))/c+r.uniform(-.12, .12)
            b = open_*r.uniform(.88, 1.12)
            t = V*b
            rad = .16+.05*j+L*(np.sin(t)*.62+.10*V)
            H_ = .04+h*(np.sin(np.clip(V*1.35, 0, 1.45))*np.cos(t*.62))
            half = w*np.interp(V, [0, .15, .55, .85, 1], [.34, .55, 1.0, .92, .52])
            ruf = (np.abs(U)**2.2)*(.075*np.sin(V*21+i)+.055*np.sin(V*37+U*5+j))*np.clip(V*2.2, 0, 1)
            cup = -.20*U*U*half*(1.1-V)
            d, e = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
            R_ = rad+cup*-1*.6+ruf
            X, Y = d[0]*R_+e[0]*U*half, d[1]*R_+e[1]*U*half
            G = np.stack([x+s*X, y+s*Y, z+s*(H_+ruf*.9)], -1)
            vein = np.exp(-(U/(.17*(1.15-V)))**2)
            side = np.clip(1-np.abs(((V*7+np.abs(U)*2.3) % 1)-.5)*5, 0, 1)*(np.abs(U) > .12)*.35
            k_ = np.clip(vein+side, 0, 1)[..., None]
            leaf = lin(edge)*(.72+.42*fuzz(U*4+i*3, V*5+j, 1.6, 4, 5))[..., None]
            T = np.clip(leaf*(1-k_)+lin(rib)*k_, 0, 1)
            n.grid(G, T, 'leaf', part=n.p+1, flip=True)
            n.grid(G, T*.72, 'leaf', part=n.p, flip=False)


def cabbages(z, pts, s=.30, seed=5):
    """밭에 줄지은 배추."""
    n = Net(seed)
    for x, y in pts:
        cabbage_(n, x, y, z(x, y), s*n.r.uniform(.85, 1.15), n.r, False)
    n.bake()


def trilobite(x, y, z, s=1.0, rz=0.0, c='#7a5238'):
    """삼엽충. 머리, 마디마디 갈라진 몸통, 꼬리까지 등껍질을 한 장의 높낮이로 빚었다. 머리가 -x 쪽."""
    n = Net(5)
    m, k = 300, 190
    U, V = np.meshgrid(LIN(-1, 1, m), LIN(-1, 1, k), indexing='ij')       # U 길이, V 너비
    L, W = 1.55, 1.0
    hw = np.interp(U, [-1, -.94, -.80, -.55, -.42, 0, .45, .72, .90, 1], [.02, .42, .84, 1.0, .97, .93, .74, .52, .30, .02])
    X, Y = U*L, V*hw*W
    ax = .34*np.interp(U, [-1, -.85, -.6, -.42, .5, 1], [.55, .95, 1.12, .95, .72, .35])
    q = np.abs(Y)/np.maximum(ax, .01)
    axial = np.clip(1-q**2.4, 0, None)*.20
    dome_ = .46*np.sqrt(np.clip(1-(np.abs(V))**2.3, 0, 1))*np.interp(U, [-1, -.9, -.55, 0, .6, 1], [.05, .55, 1.0, .96, .66, .10])
    head, tail = U < -.42, U > .62
    seg = (U+.42)/1.04*11-.55*np.clip(np.abs(Y)-ax*.6, 0, None)
    ridge = np.where(~head & ~tail, .055*np.abs(np.sin(seg*pi))**.45-.045, 0)
    ridge = np.where(tail, .030*np.abs(np.sin(U*34-np.abs(Y)*4))**.6-.02, ridge)
    groove = -.045*np.exp(-((q-1)/.10)**2)-.06*np.exp(-((U+.42)/.020)**2)-.045*np.exp(-((U-.62)/.018)**2)
    gl = .10*np.exp(-((U+.68)/.17)**4)*np.exp(-(Y/.27)**4)
    furrow = np.where(head, -.030*np.exp(-(((U+.60)+.25*np.abs(Y))/.022)**2)*(q < 1), 0)
    pit = .016*(fuzz(U*30, V*24, 2, 3, 5)-.5)
    H_ = dome_+axial*(dome_ > .02)+ridge+groove+gl+furrow+pit
    scal = np.where(~head & ~tail, 1+.05*np.abs(np.sin(seg*pi))*np.clip(np.abs(V)*3-2, 0, 1), 1)
    t = (.62+.50*fuzz(U*5, V*4, 1.8, 9, 4)+1.5*np.clip(ridge+groove+gl, -.12, .12))
    n.grid(G_(X, Y*scal, np.maximum(H_, 0)+.05), shade(c, t), 'glaze', flip=False)
    for e in (-1, 1):                                            # 겹눈과 뺨 가시, 더듬이
        a, b = LIN(0, 2*pi, 41), LIN(-.2, pi/2, 18)
        B_ = G_(np.outer(np.cos(b), np.cos(a)), np.outer(np.cos(b), np.sin(a)), np.sin(b)[:, None])
        f = .80+.45*(np.abs(np.sin(a*9))*np.abs(np.sin(b[:, None]*12)))
        n.grid(B_*(.135, .115, .15)+np.array((-.60*L, e*.50, .47)), shade('#2c2420', f), 'glaze', part=n.p+1, flip=True)
        n.tube(np.array(smooth([(-.52*L, e*.93, .10), (-.30*L, e*1.10, .09), (.05*L, e*1.08, .08)], 6)), [.070-.0035*i for i in range(len(smooth([(0, 0, 0)]*3, 6)))], mul(c, .9), 'glaze', 9)
        P = np.array(smooth([(-.96*L, e*.22, .14), (-1.18*L, e*.46, .22), (-1.36*L, e*.86, .12)], 8))
        n.tube(P, LIN(.028, .010, len(P)), mul(c, .8), 'glaze', 7)
        for i in range(9):                                       # 옆으로 삐죽한 다리
            u = -.30+.11*i
            hw_ = np.interp(u, [-.42, 0, .45, .72], [.97, .93, .74, .52])
            n.tube(np.array([(u*L, e*hw_*.9, .10), (u*L+.05, e*(hw_+.13), .09), (u*L+.09, e*(hw_+.20), .01)]), [.030, .022, .010], mul(c, .75), 'glaze', 6)
    put(n.bake(), x, y, z, rz, s)


def cotton(x, y, z, s=1.0, h=2.6, m=13, seed=4, spread=1.0):
    """활짝 벌어진 솜이 달린 목화 한 그루."""
    n = Net(seed)
    r = n.r
    n.tube(np.array(smooth([(0, 0, 0), (.05, .02, h*.5), (-.02, 0, h)], 9)), LIN(.075, .025, len(smooth([(0, 0, 0)]*3, 9))), '#6a4a32', 'wood', 9)
    ends = []
    for i in range(m):
        t = .28+.70*i/(m-1)
        a = i*2.4+.4
        L = spread*(1.05-.75*t)*r.uniform(.8, 1.15)+.12
        p0 = np.array((.05*math.sin(t*3), .01, h*t))
        p1 = p0+np.array((L*math.cos(a), L*.72*math.sin(a), .22+.18*L))
        n.tube(np.array(smooth([p0, (p0+p1)/2+(0, 0, .06), p1], 5)), .022, '#7a5a3a', 'wood', 6)
        ends.append((p1, i % 4 != 3))
        for k in range(2):                                       # 손바닥 모양 잎
            q = p0+(p1-p0)*(.35+.3*k)
            leaf5(n, q, a+(-1)**k*.9, .24*r.uniform(.8, 1.2), ('#5f8a42', '#74994a')[k])
    for p, ripe_ in ends:
        boll(n, p, .24*r.uniform(.85, 1.12), r) if ripe_ else n.ball(tuple(p+(0, 0, .05)), (.085, .085, .11), '#6f8f4a', 'leaf', 12)
    put(n.bake(), x, y, z, 0, s)


def leaf5(n, p, a, s, c):
    """세 갈래로 갈라진 넓은 잎."""
    t, v = LIN(0, 2*pi, 43), LIN(0, 1, 5)
    R_ = s*(.62+.38*np.abs(np.cos((t-a)*1.5))**1.4)
    d = nrm(np.array((math.cos(a)*.35, math.sin(a)*.35-.35, 1.)))
    e = nrm(np.cross(d, (math.cos(a), math.sin(a), 0)))
    f = np.cross(e, d)
    G = np.asarray(p)+(math.cos(a)*s*.8, math.sin(a)*s*.8, 0)+np.outer(v, R_*np.cos(t-a))[..., None]*f+np.outer(v, R_*np.sin(t-a))[..., None]*e-(v[:, None]**2*s*.18)[..., None]*d
    n.grid(G, shade(c, (.75+.35*v[:, None])*np.ones_like(t)), 'leaf', part=n.p+1, flip=False)
    n.grid(G-d*.006, mul(c, .65), 'leaf', part=n.p, flip=True)


def boll(n, p, s, r):
    """다래가 벌어져 솜이 부푼 모습."""
    x, y, z = p
    pt = n.p+1
    for i in range(4):
        a = pi/4+i*pi/2
        u, v = LIN(0, 2*pi, 23), LIN(-pi/2, pi/2, 15)
        B_ = G_(np.outer(np.cos(v), np.cos(u)), np.outer(np.cos(v), np.sin(u)), np.sin(v)[:, None])
        w = 1+.26*(fuzz(B_[..., 0]*3+i*5, B_[..., 2]*3+B_[..., 1]*2, 2, 4, 5)-.5)
        G = B_*w[..., None]*(s*.60, s*.60, s*.62)+(x+s*.40*math.cos(a), y+s*.40*math.sin(a), z+s*.55)
        n.grid(G, shade('#efece4', .84+.22*w), 'snow', part=pt, flip=False)
    for i in range(5):                                           # 말라 벌어진 받침
        a = 2*pi*i/5+.3
        d = np.array((math.cos(a), math.sin(a), 0))
        U, V = np.meshgrid(LIN(-1, 1, 5), LIN(0, 1, 7), indexing='ij')
        e = np.array((-d[1], d[0], 0))
        G = np.array(p)+(d*s*(.15+.72*V)[..., None])+e*(U*s*.26*np.sin(np.clip(V*.95+.08, 0, 1)*pi))[..., None]+np.stack([0*V, 0*V, s*(.02+.10*V*V)], -1)
        n.grid(G, shade('#7a5a3a', .8+.3*V), 'leaf', part=pt+1, flip=False)
        n.grid(G-(0, 0, .008), mul('#7a5a3a', .6), 'leaf', part=pt+1, flip=True)
    n.p = pt+1


# ------------------------------------------------------------------ 바위와 땅
def granitewall(x0, x1, y, z, h=4.2, m=12, seed=5, c=('#b9b1a3', '#a39b8e', '#c9c1b2'), d=.75):
    """세로로 갈라진 화강암 봉우리들이 병풍처럼 늘어선 바위."""
    n = Net(seed)
    r = n.r
    X = LIN(x0, x1, m)
    for row in (1, 0):
        for i, x in enumerate(X):
            u = (i+.5*row)/(m-1)*2-1
            H_ = h*(.52+.48*math.cos(min(1, abs(u))*1.35))*r.uniform(.78, 1.12)*(.80 if row else 1)
            w = (x1-x0)/m*r.uniform(.62, .84)
            a, v = LIN(0, 2*pi, 57), LIN(0, 1, 60)
            sq = 1/(np.abs(np.cos(a))**3.2+np.abs(np.sin(a))**3.2)**(1/3.2)                # 네모지게 깎인 기둥
            taper = np.interp(v, [0, .5, .82, .93, 1], [1.12, 1.0, .80, .52, .04])
            f = fuzz(a[None]*3*np.ones((60, 1))+i*7, v[:, None]*H_*1.1*np.ones(57)+row*5, 1.5, seed+i, 5)
            crack = np.exp(-(((fuzz(a[None]*2.2*np.ones((60, 1))+i, v[:, None]*.6*np.ones(57), 1.3, seed+i+40, 3)*9) % 1-.5)/.10)**2)
            R_ = w*sq*taper[:, None]*(1+.26*(f-.5))-.055*crack
            R_[:, -1] = R_[:, 0]
            lean = r.uniform(-.10, .10)*H_
            G = G_(x+(x1-x0)/m*.5*row+R_*np.cos(a)+lean*v[:, None], y+(.75*d if row else 0)+R_*np.sin(a)*d+.18*H_*v[:, None]*.4, z(x, y)-.15+H_*v[:, None])
            t = (.62+.58*f)*(1-.50*crack)*(1-.10*np.abs(np.sin(v*H_*4))[:, None])
            T = shade(c[(i+row) % 3], t)
            stain = np.clip((fuzz(a[None]*5*np.ones((60, 1)), v[:, None]*1.2*np.ones(57), 1.6, seed+i+9, 4)-.60)*5, 0, 1)[..., None]
            T = T*(1-stain*.4)+lin('#5f5a50')*stain*.3
            n.grid(G, np.clip(T, 0, 1), 'granite', flip=False)
    n.bake()


def rockarch(z, cx=0, cy=1.4, w=4.3, h=4.4, ow=1.55, oh=2.6, d=1.15, seed=5, cols=('#a89a8a', '#94877a', '#b8aa98')):
    """강물이 뚫고 지나간 바위 문. 모난 바위가 켜켜이 쌓이고 가운데가 둥글게 뚫렸다."""
    q = rock_cols(cols)
    g, r = C(.05, 0, seed), random.Random(seed)
    b = z(cx, cy)
    for a in LIN(0, pi, 15):                                     # 무지개 꼴로 뼈대를 잇는다
        g.add(E((cx+(w*.80+ow*.18)*.98*math.cos(a), cy, b+(h*.80)*math.sin(a)), (w*.24, d, h*.24)), q[0], .10)
    for i in range(70):
        a, k = r.uniform(.02, pi-.02), r.uniform(.60, 1.02)
        p = (cx+w*k*math.cos(a), cy-d*.75*math.sqrt(max(.05, 1-(k-.8)**2*9))*r.uniform(.5, 1.05), b+h*k*math.sin(a))
        g.add(facet(p, (r.uniform(.34, .62), r.uniform(.30, .52), r.uniform(.26, .50)), seed*31+i, 12), q[i % len(q)], .04)
    g.cut(E((cx, cy, b-.1), (ow, d*3, oh)), mul(cols[1], .45), .05)
    g.fx = [moss_(q, '#5f7d3a')]
    g.bake(.046, STONE_(), edge=.04, warp=crackle(.050, 2.0, seed))


def hatrock(x, y, z, s=1.0, seed=3, c='#b5a084'):
    """바닷바람이 깎아 갓을 쓴 사람처럼 보이는 바위. 얼굴은 없고 벌집처럼 파인 자국이 남아 있다."""
    n = Net(seed)
    a, v = LIN(0, 2*pi, 121), LIN(0, 1, 170)
    H = 3.3
    prof = np.array([(0, .92), (.14, .96), (.38, .82), (.52, .60), (.60, .40), (.68, .46), (.735, .54), (.76, .60), (.775, 1.10), (.80, 1.22), (.835, 1.14), (.88, .74), (.93, .58), (.98, .34), (1, .02)])
    R0 = np.interp(v, prof[:, 0], prof[:, 1])
    f = fuzz(a[None]*2.2*np.ones((170, 1)), v[:, None]*5*np.ones(121), 1.5, seed, 5)
    f2 = fuzz(a[None]*9*np.ones((170, 1)), v[:, None]*26*np.ones(121), 1.6, seed+4, 3)
    pit = np.clip((f2-.60)*4.5, 0, 1)*(v[:, None] < .74)         # 벌집처럼 팬 자국
    band = .5+.5*np.sin(v*H*13+4*f[:, 0])
    R_ = R0[:, None]*(1+.30*(f-.5))-.075*pit+.018*band[:, None]
    R_[:, -1] = R_[:, 0]
    lean = .16*np.sin(v*2.2)                                     # 앞모습이 보이게 뒤로 젖히고 갓은 앞을 살짝 든다
    G = G_(R_*np.cos(a)*1.04+lean[:, None], R_*np.sin(a)*.86+.78*v[:, None]**1.2, H*v[:, None]-np.clip((v[:, None]-.70)*9, 0, 1)*.40*R_*np.sin(a))
    t = (.62+.55*f)*(1-.42*pit)*(.90+.16*band[:, None])
    T = shade(c, t)
    dark = np.clip((v[:, None]-.76)*6, 0, 1)*np.ones_like(f)*np.clip(f*1.6-.45, 0, 1)
    T = T*(1-.45*dark[..., None])+lin('#4f483e')*(.30*dark)[..., None]
    n.grid(G, np.clip(T, 0, 1), 'stone', flip=True)
    put(n.bake(), x, y, z, 0, s)


def breaker(x0, x1, y, z=0.05, h=1.05, seed=4, deep='#1f6f8c', light='#7fc8c4'):
    """말려 오르며 부서지는 파도. 등은 짙고 마루는 햇빛이 비쳐 옅으며 물거품이 인다."""
    n = Net(seed)
    m, k = 150, 46
    U, V = np.meshgrid(LIN(0, 1, m), LIN(0, 1, k), indexing='ij')
    f = fuzz(U*9, V*0+2, 1.4, seed, 4)
    env = np.sin(np.clip(U*1.05, 0, 1)*pi)**.55*(.78+.44*f)
    P = np.array([(1.55, 0), (1.05, .16), (.62, .52), (.34, .86), (.06, 1.02), (-.26, .98), (-.46, .80), (-.42, .62)])     # 옆에서 본 말린 물결
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    a, b = np.interp(V*t[-1], t, P[:, 0]), np.interp(V*t[-1], t, P[:, 1])
    rip = .05*(fuzz(U*26, V*7, 1.8, seed+2, 4)-.5)
    G = G_(x0+(x1-x0)*U, y+a*env*h+.18*np.sin(U*7), z+(b*env*h)+rip*env)
    streak = np.clip(fuzz(U*34, V*3.2, 1.6, seed+3, 4)*2.2-1.05, 0, 1)
    T = lin(deep)*(1-V)[..., None]**1.2+lin(light)*(1-(1-V)**1.2)[..., None]
    T = T*(1-.75*streak[..., None]*np.clip(V*1.6-.3, 0, 1)[..., None])+.88*streak[..., None]*np.clip(V*1.6-.3, 0, 1)[..., None]*.75
    n.grid(G, np.clip(T, 0, 1), 'water', flip=False)
    n.grid(G-(0, 0, .012), np.clip(T*.75, 0, 1), 'water', part=n.p, flip=True)
    r = n.r
    e = G[:, -8]
    for i in range(640):                                         # 마루와 발치의 물거품
        j = int(r.integers(0, m))
        q = float(env[j, 0])
        if r.uniform() < .52:
            p = e[j]+(r.normal(0, .04), r.normal(-.02, .07), r.normal(.03, .06))
            s = r.uniform(.022, .070)*q
        else:
            p = np.array((G[j, 0, 0]+r.normal(0, .05), y-.52*h*q+r.normal(-.08, .15), z+.03+abs(r.normal(0, .04))))
            s = r.uniform(.020, .075)*q
        n.ball(tuple(p), (s*1.2, s, s*.8), tuple(np.clip(np.array((.86, .90, .90))*r.uniform(.85, 1.08), 0, 1)), 'snow', 6)
    n.bake()


def waterjets(pts, seed=4):
    """솟구치는 분수 줄기. pts: (x, y, z, 높이, 기울기, 빛깔)."""
    n = Net(seed)
    r = n.r
    for x, y, z, h, lean, c in pts:
        k = lin(c)
        n.ball((x, y, z+.04), (.085, .085, .06), c, 'glow', 9)
        P = np.array([(x+lean*t*h, y, z+h*(1-(1-t)**2)) for t in LIN(0, 1, 16)])
        w = np.clip(np.array((.80, .88, .92))*.82+k*.55, 0, 1)
        n.tube(P, [.050*(1-.35*t) for t in LIN(0, 1, 16)], tuple(w), 'water', 9)
        for i in range(44):
            t = r.uniform(.12, 1.12)
            q = (x+lean*t*h, y, z+h*(1-(1-min(t, 1.12))**2))
            s = r.uniform(.016, .040)*(1.5 if t > .9 else 1)
            sp = .035+.10*max(0, t-.7)
            n.ball((q[0]+r.normal(0, sp), q[1]+r.normal(0, sp), q[2]+r.normal(0, .05)), s, tuple(np.clip(w*r.uniform(.9, 1.15), 0, 1)), 'snow', 5)
        for i in range(16):                                      # 떨어지며 흩어지는 물방울
            t = r.uniform(0, 1)
            q = (x+lean*h*(1+.35*t)+r.normal(0, .09), y-.05-.12*t, z+h*(1-t*t*.8))
            s = r.uniform(.014, .030)
            n.ball(q, (s*.8, s*.8, s*1.8), tuple(w), 'snow', 5)
    n.bake()


def strawstack(x, y, z, r=1.9, h=3.6, seed=4, c=('#c9a24e', '#b48a3a', '#d8b562', '#a87c32')):
    """짚 이엉을 켜켜이 두르고 새끼줄로 동여맨 커다란 노적가리."""
    n = Net(seed)
    q = n.r
    prof = lambda t: r*np.interp(t, [0, .45, .75, .92, 1], [1.0, .86, .58, .26, .03])
    lathe_(n, [(float(prof(t))*.95, h*t) for t in LIN(0, 1, 14)], '#8a682c', 'straw', (x, y, z), 60, 40, .06)
    rows = 8
    p = n.p+1
    for k in range(rows):                                        # 아래 켜부터 덮어 올라간다. 짚은 모두 아래로 흐른다
        t0, t1 = k/rows*.96, min(1, (k+1.75)/rows)
        m = int(210*float(prof(t0))/r*(r/1.3))+50
        a = q.uniform(0, 2*pi, m)
        w = q.uniform(-.05, .05, m)
        r0, r1 = float(prof(t0))+.12+w, np.maximum(float(prof(t1))+.03+w*.5, .02)
        A = np.stack([x+r0*np.cos(a), y+r0*np.sin(a), z+h*t0+q.uniform(-.07, .05, m)+.05], 1)
        B_ = np.stack([x+r1*np.cos(a+w*.5), y+r1*np.sin(a+w*.5), np.full(m, z+h*t1)], 1)
        T = np.stack([lin(v) for v in c])[q.integers(len(c), size=m)]*q.uniform(.80, 1.15, m)[:, None]
        n.rods(A, B_, .030, np.clip(T, 0, 1), 'straw', 4, part=p+k, r2=.020)
    n.p = p+rows
    for t in (.17, .38, .58, .76):
        R_ = float(prof(t))+.17
        b = LIN(0, 2*pi, 61)
        n.tube(np.stack([x+R_*np.cos(b), y+R_*np.sin(b), z+h*t+.05*np.sin(b*3)], 1), .036, '#6f5226', 'straw', 7, cap=False)
    n.ball((x, y, z+h+.02), (.13, .13, .16), '#a87c32', 'straw', 14)
    n.bake()


# ------------------------------------------------------------------ 탑과 등대, 공장
def lattice_(n, base, top, h0, h1, k, c, r=.045, o=(0, 0), brace=True):
    """네 기둥과 가새로 엮은 철탑. base, top은 (반너비 x, 반너비 y)."""
    at_ = lambda t, u, v: (o[0]+u*(base[0]+(top[0]-base[0])*t), o[1]+v*(base[1]+(top[1]-base[1])*t), h0+(h1-h0)*t)
    Q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for u, v in Q:
        n.rods([at_(0, u, v)], [at_(1, u, v)], r*1.35, c, 'iron', 8)
    for i in range(k):
        t0, t1 = i/k, (i+1)/k
        for (a, b), (d, e) in zip(Q, Q[1:]+Q[:1]):
            n.rods([at_(t1, a, b)], [at_(t1, d, e)], r*.80, c, 'iron', 6)
            if brace:
                n.rods([at_(t0, a, b), at_(t0, d, e)], [at_(t1, d, e), at_(t1, a, b)], r*.55, c, 'iron', 5)


def lighthouse(x, y, z, s=1.0, c='#e8e2d4', cap='#a8382c', band=None, h=3.4, r=.62, beam=None):
    """돌아가는 등롱과 난간, 문과 창이 있는 등대."""
    n = Net(5)
    n.rods([(0, 0, -.05)], [(0, 0, .16)], r*1.45, '#a59b8d', 'granite', 40)
    f = lambda a, H_: lin(c)*((.86+.16*fuzz(a*2, H_*3, 1.5, 4, 3))*(1-.10*(np.abs((H_/.24) % 1-.5) > .46)))[..., None] if band is None else np.where((np.floor(H_/(h/5)) % 2 > 0)[..., None], lin(band), lin(c))*(.86+.16*fuzz(a*2, H_*3, 1.5, 4, 3))[..., None]
    lathe_(n, [(r*1.08, .14), (r*1.0, .30), (r*.80, h*.62), (r*.70, h*.92), (r*.74, h)], c, 'plaster', tint=f, seg=60, k=60)
    lathe_(n, [(r*.74, h), (r*1.10, h+.06), (r*1.14, h+.12), (r*.4, h+.13)], '#d0c8b8', 'granite', seg=50, k=14)
    for i in range(18):                                          # 난간
        a = 2*pi*i/18
        n.rods([(r*1.06*math.cos(a), r*1.06*math.sin(a), h+.12)], [(r*1.06*math.cos(a), r*1.06*math.sin(a), h+.38)], .014, '#4f5558', 'iron', 5)
    for q in (.25, .38):
        n.tube(np.array([(r*1.06*math.cos(a), r*1.06*math.sin(a), h+q) for a in LIN(0, 2*pi, 49)]), .015, '#4f5558', 'iron', 5, cap=False)
    n.rods([(0, 0, h+.12)], [(0, 0, h+.26)], r*.62, c, 'plaster', 30)
    n.rods([(0, 0, h+.26)], [(0, 0, h+.80)], r*.52, '#a8c4c8', 'glass', 30)
    n.ball((0, 0, h+.52), (r*.24, r*.24, r*.32), '#f4d88a', 'glow', 18)
    for i in range(10):
        a = 2*pi*i/10
        n.rods([(r*.54*math.cos(a), r*.54*math.sin(a), h+.26)], [(r*.54*math.cos(a), r*.54*math.sin(a), h+.80)], .016, '#3f4548', 'iron', 5)
    for q in (.44, .62):
        n.tube(np.array([(r*.545*math.cos(a), r*.545*math.sin(a), h+q) for a in LIN(0, 2*pi, 41)]), .011, '#3f4548', 'iron', 5, cap=False)
    lathe_(n, [(r*.72, h+.78), (r*.70, h+.84), (r*.44, h+1.06), (r*.14, h+1.22), (r*.06, h+1.24)], cap, 'glaze', seg=44, k=20)
    n.ball((0, 0, h+1.28), .065, '#c9a03c', 'gold', 12)
    n.rods([(0, 0, h+1.28)], [(0, 0, h+1.58)], .014, '#4f5558', 'iron', 5)
    y0 = -r*1.0
    n.box((0, y0-.02, .46), (.15, .05, .30), '#5a3a28', 'wood', .012)
    n.tube(np.array([(-.17, y0-.06, .16), (-.17, y0-.05, .70)]+[(-.17*math.cos(t), y0-.05, .70+.15*math.sin(t)) for t in LIN(0, pi, 11)]+[(.17, y0-.06, .16)]), .032, '#d8d0be', 'granite', 7)
    for q in (.42, .70):
        w = r*np.interp(q*h, [.30, h*.62, h*.92], [1.0, .80, .70])
        n.box((0, -w-.004, q*h+.12), (.075, .02, .12), '#5f7f88', 'glass', .004)
        n.tube(np.array([(-.09, -w-.02, q*h), (-.09, -w-.02, q*h+.24), (.09, -w-.02, q*h+.24), (.09, -w-.02, q*h), (-.09, -w-.02, q*h)]), .016, '#d8d0be', 'granite', 5, cap=False)
    put(n.bake(), x, y, z, 0, s)
    if beam:                                                     # 바다로 뻗는 불빛
        b = Net(3)
        d = nrm(np.array(beam, float))
        e = nrm(np.cross(d, (0, 0, 1)))
        f_ = np.cross(e, d)
        L = float(np.linalg.norm(beam))
        a, v = LIN(0, 2*pi, 33), LIN(0, 1, 12)
        R_ = .10+.42*v
        G = np.array((0, 0, h+.52))+(v*L)[:, None, None]*d+np.outer(R_, np.cos(a))[..., None]*e+np.outer(R_, np.sin(a))[..., None]*f_
        b.grid(G, shade('#f4e6b0', (1.05-.35*v)[:, None]*np.ones_like(a)), 'glow', flip=True)
        ob = b.bake()
        ob['air'] = .3
        put(ob, x, y, z, 0, s)


def headframe(x, y, z, s=1.0, c='#9a4a34'):
    """탄광의 수직갱 권양탑. 도르래 바퀴 두 개와 쇠밧줄이 달렸다."""
    n = Net(5)
    lattice_(n, (.62, .55), (.34, .30), 0, 3.6, 5, c, .042)
    n.box((0, 0, 3.66), (.62, .46, .05), '#5f5a55', 'iron', .008)
    for q in (-.18, .18):                                        # 바퀴살이 있는 도르래
        o = np.array((0, q, 4.10))
        n.tube(np.array([o+(.46*math.cos(a), 0, .46*math.sin(a)) for a in LIN(0, 2*pi, 49)]), .036, '#4f5558', 'iron', 7, cap=False)
        for i in range(8):
            a = pi*i/4
            n.rods([tuple(o)], [tuple(o+(.45*math.cos(a), 0, .45*math.sin(a)))], .018, '#6f757a', 'iron', 5)
        n.rods([tuple(o-(0, .06, 0))], [tuple(o+(0, .06, 0))], .075, '#3f4548', 'iron', 14)
        n.rods([tuple(o+(-.46, 0, .02))], [(-.46, q, .4)], .012, '#3f4548', 'iron', 4)
        n.rods([tuple(o+(.33, 0, .33))], [(2.1, q*.6, .55)], .012, '#3f4548', 'iron', 4)
    for q in (-.42, .42):
        n.rods([(-.52, q, 3.70), (.52, q, 3.70)], [(0, q, 4.10), (0, q, 4.10)], .032, c, 'iron', 6)
    for u in (-1, 1):                                            # 뒤에서 버티는 다리
        n.rods([(1.75, u*.50, 0)], [(.36, u*.26, 3.55)], .062, c, 'iron', 8)
    for i in range(5):
        t = .12+.19*i
        a = np.array((1.75-1.39*t, .50-.24*t, 3.55*t))
        n.rods([tuple(a)], [(a[0], -a[1], a[2])], .032, c, 'iron', 6)
    n.box((2.3, 0, .38), (.42, .40, .36), '#b0a692', 'plaster', .02)
    n.box((2.3, 0, .77), (.48, .46, .04), '#5f5a55', 'iron', .01)
    n.box((-.05, 0, .50), (.28, .26, .44), '#5f6468', 'iron', .02)
    for i in range(6):
        n.rods([(-.26+.10*i, -.27, .10)], [(-.26+.10*i, -.27, .90)], .010, '#8f9498', 'iron', 4)
    for u in (-1, 1):
        n.rods([(u*.10-.05, -.70, .02)], [(u*.10-.05, .4, .02)], .016, '#8f9498', 'iron', 5)
    put(n.bake(), x, y, z, 0, s)


def flaketower(x, y, z, s=1.0, c='#5f7f98'):
    """꼭대기에 커다란 눈 결정을 세운 전망대."""
    n = Net(6)
    lattice_(n, (.92, .78), (.46, .40), 0, 3.0, 4, c, .050)
    for i in range(3):                                           # 안쪽 계단
        n.rods([(-.5+.1*i, .1*(-1)**i, .1+.95*i)], [(.5-.1*i, .1*(-1)**i, 1.0+.95*i)], .05, '#8f9aa0', 'iron', 6)
    lathe_(n, [(.35, 2.86), (.86, 3.02), (1.02, 3.10), (1.02, 3.20), (.05, 3.21)], '#c9c4b8', 'plaster', seg=54, k=24)
    for i in range(24):
        a = 2*pi*i/24
        n.rods([(.97*math.cos(a), .97*math.sin(a), 3.2)], [(.97*math.cos(a), .97*math.sin(a), 3.52)], .014, '#d8dcdc', 'iron', 5)
    for h in (3.36, 3.52):
        n.tube(np.array([(.97*math.cos(a), .97*math.sin(a), h) for a in LIN(0, 2*pi, 57)]), .017, '#d8dcdc', 'iron', 5, cap=False)
    o = np.array((0, .28, 4.36))
    n.rods([(0, .28, 3.2)], [tuple(o)], .05, '#8f9aa0', 'iron', 8)
    flake(n, o, 1.05)
    put(n.bake(), x, y, z, 0, s)


def flake(n, o, R_, c='#c4dce4'):
    """여섯 갈래 눈 결정. 얼음처럼 비친다."""
    X_, Y_, T = XV, np.array(UPV, float), np.array(TOV, float)
    for i in range(6):
        a = pi/6+i*pi/3
        d, e = X_*math.cos(a)+Y_*math.sin(a), -X_*math.sin(a)+Y_*math.cos(a)
        n.rods([tuple(o)], [tuple(o+d*R_)], R_*.052, c, 'glass', 6, r2=R_*.036)
        for t, L in ((.34, .20), (.58, .34), (.80, .20)):
            for q in (-1, 1):
                p = o+d*R_*t
                n.rods([tuple(p)], [tuple(p+(d*.62+e*q*.78)*R_*L)], R_*.036, mul(c, 1.05), 'glass', 6, r2=R_*.018)
        n.ball(tuple(o+d*R_), R_*.055, '#e4f0f4', 'glass', 8)
    n.ball(tuple(o), (R_*.13, R_*.13, R_*.13), '#e4f0f4', 'glass', 6)


def refinery(x, y, z, s=1.0, seed=3):
    """정유 공장: 사다리와 발판이 달린 증류탑, 둥근 가스 탱크, 배관 다리."""
    n = Net(seed)
    for i, (a, b, r, h) in enumerate(((-3.0, .2, .32, 4.0), (-2.2, .5, .25, 4.9), (2.4, .4, .28, 4.4), (3.2, .1, .34, 3.4))):
        lathe_(n, [(r*1.15, 0), (r*1.12, .20), (r, .24), (r, h*.62), (r*.86, h*.66), (r*.86, h*.96), (r*.50, h*1.02), (0, h*1.04)], ('#c4c7c4', '#b4b9b8', '#cfcfc8', '#bcc0be')[i], 'iron', (a, b, 0), 40, 50,
                tint=lambda t, H_: lin('#c0c4c2')*(.80+.22*fuzz(t*2, H_*2, 1.6, i+3, 4)-.16*(np.abs((H_/.62) % 1-.5) > .47))[..., None])
        for j in range(3):                                       # 둥근 발판
            q = h*(.30+.27*j)
            R_ = r*1.0 if q < h*.62 else r*.86
            t = LIN(0, 2*pi, 41)
            n.grid(G_(a+np.outer((R_, R_+.17), np.cos(t)), b+np.outer((R_, R_+.17), np.sin(t)), q), '#7a7f80', 'iron', flip=False)
            for k in (0, .10, .20):
                n.tube(np.stack([a+(R_+.17)*np.cos(t), b+(R_+.17)*np.sin(t), np.full(41, q+k)], 1), .013, '#c8a03c', 'iron', 5, cap=False)
            for k in range(12):
                g = 2*pi*k/12
                n.rods([(a+(R_+.17)*math.cos(g), b+(R_+.17)*math.sin(g), q)], [(a+(R_+.17)*math.cos(g), b+(R_+.17)*math.sin(g), q+.20)], .010, '#c8a03c', 'iron', 4)
        for k in (-.05, .05):
            n.rods([(a+k, b-r*1.10-.02, .1)], [(a+k, b-r*1.10-.02, h*.94)], .011, '#5f6466', 'iron', 4)
        n.rods([(a+r*.5, b-r*.9, h*.95)], [(a+r*.5, b-r*.9, .4)], .045, '#a8a49a', 'iron', 8)
        n.rods([(a, b, h)], [(a, b, h+.35)], .03, '#5f6466', 'iron', 6)
        n.ball((a, b, h+.38), .045, '#d85a3a', 'glow', 8)
    for a, r in ((-.75, .72), (.85, .66)):                       # 구슬 모양 가스 탱크
        c = (a, .5, .62+r)
        A, B_ = LIN(0, 2*pi, 61), LIN(-pi/2, pi/2, 31)
        n.grid(G_(c[0]+r*np.outer(np.cos(B_), np.cos(A)), c[1]+r*np.outer(np.cos(B_), np.sin(A)), c[2]+r*np.sin(B_)[:, None]), shade('#d4d2c8', .84+.16*fuzz(A[None]*2*np.ones((31, 1)), B_[:, None]*2*np.ones(61), 1.6, 7, 4)), 'iron', flip=False)
        n.tube(np.stack([c[0]+(r+.02)*np.cos(A), c[1]+(r+.02)*np.sin(A), np.full(61, c[2])], 1), .026, '#a8564a', 'iron', 6, cap=False)
        for i in range(8):
            g = 2*pi*i/8
            n.rods([(c[0]+r*.99*math.cos(g), c[1]+r*.99*math.sin(g), 0)], [(c[0]+r*.98*math.cos(g), c[1]+r*.98*math.sin(g), c[2])], .036, '#b0aea4', 'iron', 7)
        n.rods([(c[0], c[1], c[2]+r)], [(c[0], c[1], c[2]+r+.12)], .06, '#7a7f80', 'iron', 10)
    for u in LIN(-3.4, 3.4, 8):                                  # 배관 다리
        for q in (-.52, -.20):
            n.rods([(u, q-.45, 0)], [(u, q-.45, .92)], .030, '#5f6466', 'iron', 6)
        n.rods([(u, -1.02, .92)], [(u, -.60, .92)], .030, '#5f6466', 'iron', 6)
    for i, (c, r) in enumerate((('#b8b4a8', .055), ('#8a5a44', .042), ('#c0a24a', .035), ('#6f8a94', .050))):
        n.rods([(-3.6, -1.0+.115*i, .92+r)], [(3.6, -1.0+.115*i, .92+r)], r, c, 'iron', 10)
    put(n.bake(), x, y, z, 0, s)


def expotower(x, y, z, s=1.0, glass='#5f8f9c'):
    """강철 기둥이 감아 오르고 꼭대기에 둥근 전망대를 인 탑."""
    n = Net(6)
    n.rods([(0, 0, 0)], [(0, 0, .16)], 1.05, '#b0a692', 'granite', 48)
    n.rods([(0, 0, .1)], [(0, 0, 4.0)], .24, '#cfcac0', 'plaster', 30)
    for i in range(8):                                           # 안으로 휘었다 벌어지는 바깥 기둥
        a0 = 2*pi*i/8
        for w in (1, -1):
            P = [((.86-.52*math.sin(t*pi))*math.cos(a0+w*t*1.5), (.86-.52*math.sin(t*pi))*math.sin(a0+w*t*1.5), .12+3.75*t) for t in LIN(0, 1, 22)]
            n.tube(np.array(P), .034, '#d4d6d2', 'iron', 7)
    for h in (.9, 1.7, 2.5, 3.2):
        R_ = .86-.52*math.sin((h-.12)/3.75*pi)
        n.tube(np.array([(R_*math.cos(a), R_*math.sin(a), h) for a in LIN(0, 2*pi, 49)]), .026, '#a8aeae', 'iron', 6, cap=False)
    deck_(n, 3.86, 1.02, glass)
    put(n.bake(), x, y, z, 0, s)


def deck_(n, h, r, glass='#5f8f9c', wall='#d8d4ca', roof='#c9c4b8'):
    """유리창을 두른 둥근 전망대."""
    lathe_(n, [(r*.30, h-.05), (r*.80, h+.10), (r, h+.24), (r, h+.32)], wall, 'plaster', seg=60, k=20)
    n.rods([(0, 0, h+.32)], [(0, 0, h+.66)], r*.955, glass, 'glass', 60)
    for i in range(30):
        a = 2*pi*i/30
        n.rods([(r*.965*math.cos(a), r*.965*math.sin(a), h+.32)], [(r*.965*math.cos(a), r*.965*math.sin(a), h+.66)], .013, '#5a6468', 'iron', 4)
        if i % 3 == 0:
            n.box((r*.962*math.cos(a+.10), r*.962*math.sin(a+.10), h+.48), (.05, .012, .11), '#f0d090', 'glow', .002, a+pi/2)
    lathe_(n, [(r*.96, h+.66), (r*1.04, h+.68), (r*1.04, h+.76), (r*.72, h+.92), (r*.20, h+1.02), (r*.05, h+1.03)], roof, 'plaster', seg=60, k=24)
    n.rods([(0, 0, h+1.0)], [(0, 0, h+1.75)], .030, '#8f9498', 'iron', 7, r2=.010)
    n.ball((0, 0, h+1.76), .035, '#d85a3a', 'glow', 8)
    for i in range(6):
        a = 2*pi*i/6
        n.box((r*.6*math.cos(a), r*.6*math.sin(a), h+.93), (.09, .06, .035), '#9a968c', 'plaster', .008, a)


def viewtower(x, y, z, s=1.0, slide=True):
    """언덕 위 원통 기둥에 얹은 둥근 전망대와 돌아 내려오는 미끄럼틀."""
    n = Net(6)
    n.rods([(0, 0, -.1)], [(0, 0, .14)], .95, '#b0a692', 'granite', 44)
    lathe_(n, [(.44, .1), (.40, 1.2), (.42, 2.3)], '#cfcac0', 'plaster', seg=40, k=30, tint=lambda a, h: lin('#cfcac0')*(.88+.14*fuzz(a*2, h*2, 1.6, 4, 4)-.10*(np.abs((h/.40) % 1-.5) > .47))[..., None])
    for i in range(5):
        n.box((0, -.415, .5+.38*i), (.09, .02, .12), '#5f7f88', 'glass', .004)
    deck_(n, 2.30, 1.15)
    if slide:                                                    # 지붕을 씌운 미끄럼틀
        P = np.array([(.42+(.62+.10*t)*math.cos(-1.0+t*7.2), .10+(.62+.10*t)*math.sin(-1.0+t*7.2), 2.18-2.0*t) for t in LIN(0, 1, 60)])
        P[:, 0] += .35
        n.tube(P, .135, '#a8463a', 'glaze', 14)
        for i in range(4, 60, 6):
            d = nrm(P[i]-P[i-1])
            n.rods([tuple(P[i]-d*.02)], [tuple(P[i]+d*.02)], .150, '#d8d4ca', 'iron', 16)
        for i in (12, 28, 44):
            n.rods([(P[i][0], P[i][1], 0)], [tuple(P[i])], .026, '#8f9498', 'iron', 6)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 탈것
def railcars(z, x0, y, m=3, c='#2f5f8c', band='#d8d2c4', snow=False, s=1.0, L=2.35, engine=True):
    """창이 늘어선 객차 여러 칸. 눈 오는 날에는 지붕에 눈이 쌓인다."""
    n = Net(5)
    r = n.r
    for i in range(m):
        cx = (L/2+.06)*(2*i+1)
        h0 = .34
        eng = engine and i == 0
        for w, d, a, b, k in ((L/2-.03, .42, .34, .98, c),):
            n.box((cx, 0, (a+b)/2+.02), (w, d, (b-a)/2), k, 'glaze', .035)
        n.box((cx, 0, .56), (L/2-.028, .424, .050), band, 'glaze', .012)
        U, V = np.meshgrid(LIN(-L/2+.05, L/2-.05, 20), LIN(0, pi, 22), indexing='ij')    # 둥근 지붕
        e = np.clip((L/2-.05-np.abs(U))/.10, 0, 1)**.5
        n.grid(G_(cx+U, -.435*np.cos(V)*(.92+.08*e), .985+.20*np.sin(V)**.8*e), shade('#7f8686', .84+.22*(np.abs((U*5) % 1-.5) < .44)), 'iron', flip=False)
        if snow:
            f = fuzz(U*3+i*5, V*2, 1.6, 7+i, 4)
            n.grid(G_(cx+U*.99, -.36*np.cos(V)*(.9+.2*f), 1.02+(.20*np.sin(V)**.8+.055+.07*f)*e), shade('#e6eaec', .86+.18*f), 'snow', flip=False)
        g = LIN(-L/2+.30, L/2-.30, 7 if not eng else 4)
        for u in g:
            for q in (-1, 1):
                lit_ = r.uniform() < .45
                n.box((cx+u+(.18 if eng else 0), q*.424, .80), (.105, .012, .095), '#f0d090' if lit_ else '#5f7f88', 'glow' if lit_ else 'glass', .006)
                n.box((cx+u+(.18 if eng else 0), q*.428, .69), (.115, .012, .010), '#c4c0b4', 'iron', .002)
        if eng:                                                  # 기관차 머리: 앞유리와 전조등, 배기구
            n.box((cx-L/2+.02, 0, .82), (.018, .30, .10), '#3f5f6a', 'glass', .006)
            for q in (-.24, .24):
                n.ball((cx-L/2+.015, q, .50), (.03, .055, .055), '#f4e0a0', 'glow', 12)
            n.box((cx+.1, 0, 1.20), (.32, .18, .05), '#4f5558', 'iron', .01)
            n.box((cx-L/2+.01, 0, .40), (.03, .40, .06), '#c8a03c', 'glaze', .008)
        else:
            for u in (-L/2+.12, L/2-.12):
                n.box((cx+u, -.424, .70), (.075, .012, .25), mul(c, .72), 'glaze', .005)
        for u in (-L/2+.48, L/2-.48):                            # 대차와 바퀴
            n.box((cx+u, 0, .22), (.34, .30, .055), '#3f4346', 'iron', .01)
            for w in (-.20, .20):
                for q in (-.28, .28):
                    n.rods([(cx+u+w, q-.03, .155)], [(cx+u+w, q+.03, .155)], .135, '#55595c', 'iron', 18)
                    n.rods([(cx+u+w, q-.04, .155)], [(cx+u+w, q+.04, .155)], .05, '#8f9498', 'iron', 10)
        if i:
            n.box((cx-L/2-.03, 0, .62), (.06, .30, .26), '#2f3134', 'cloth', .01)
    put(n.bake(), x0, y, z(x0, y)+.10, 0, s)


def firetruck(x, y, z, s=1.0, rz=0.0, c='#a8241f'):
    """사다리를 실은 소방차."""
    from zoo import tyre
    n = Net(5)
    n.box((-.20, 0, .52), (1.10, .43, .10), '#4a4d50', 'iron', .02)
    n.box((-.40, 0, .88), (.92, .44, .32), c, 'glaze', .04)
    n.box((.88, 0, .86), (.36, .44, .42), c, 'glaze', .06)
    n.box((1.13, 0, 1.02), (.125, .39, .18), '#4a6a74', 'glass', .03)
    for q in (-1, 1):
        n.box((.88, q*.436, 1.04), (.24, .02, .15), '#4a6a74', 'glass', .02)
        n.box((.88, q*.446, .70), (.27, .008, .13), mul(c, .82), 'glaze', .004)
        for i in range(4):                                       # 옆면 셔터
            n.box((-1.10+.44*i, q*.446, .90), (.19, .012, .22), '#b4b8b8', 'iron', .008)
            for k in range(6):
                n.box((-1.10+.44*i, q*.460, .72+.072*k), (.185, .004, .006), '#7f8486', 'iron', .001)
        n.box((-.20, q*.448, .60), (1.30, .008, .045), '#e8dcc0', 'glaze', .003)
        n.ball((1.245, q*.30, .62), (.03, .07, .06), '#f4e4b0', 'glow', 12)
        n.box((1.24, q*.30, .74), (.03, .06, .03), '#d87a2a', 'glow', .008)
        for u in (-.98, -.42, .86):
            tyre(n, u, q*.38, .24, .24, .10)
    n.box((1.25, 0, .46), (.04, .42, .07), '#d8d4c8', 'iron', .015)
    n.box((.95, 0, 1.32), (.09, .32, .05), '#3f6fb0', 'glow', .02)
    for q in (-.16, .16):                                        # 접은 사다리
        n.rods([(-1.35, q, 1.42)], [(.66, q, 1.34)], .024, '#c4c8c8', 'iron', 7)
    for i in range(14):
        t = i/13
        n.rods([(-1.35+2.01*t, -.16, 1.42-.08*t)], [(-1.35+2.01*t, .16, 1.42-.08*t)], .015, '#a8aeae', 'iron', 5)
    n.rods([(-.90, 0, 1.16)], [(-.90, 0, 1.36)], .20, '#5f6468', 'iron', 22)
    n.box((-.35, 0, 1.24), (.34, .30, .05), '#5a5d60', 'iron', .01)
    put(n.bake(), x, y, z, rz, s)


def hosewater(P, r=.07, seed=3):
    """소방 호스에서 뿜는 물줄기."""
    n = Net(seed)
    q = n.r
    P = np.array(smooth([tuple(p) for p in P], 9))
    n.tube(P, LIN(r*.6, r*1.6, len(P)), '#cfe2e8', 'water', 12)
    for i in range(150):
        t = q.uniform(.15, 1)
        p = P[min(len(P)-1, int(t*len(P)))]
        s = q.uniform(.014, .036)
        n.ball(tuple(p+q.normal(0, .03+.13*t*t, 3)), s, '#e4eef0', 'snow', 5)
    for i in range(70):
        p = P[-1]+q.normal(0, .20, 3)*(1, .8, 1.2)
        n.ball(tuple(p), q.uniform(.02, .05), '#e4eef0', 'snow', 5)
    ob = n.bake()
    ob['air'] = .3


def containership(x, y, z, s=1.0, rz=0.0, seed=4, hull='#a8372c'):
    """컨테이너를 층층이 실은 배."""
    n = Net(seed)
    r = n.r
    L = 3.1
    U, V = np.meshgrid(LIN(-1, 1, 90), LIN(0, 1, 16), indexing='ij')
    w = .62*np.interp(U, [-1, -.93, -.75, .55, .84, .96, 1], [.55, .82, 1, 1, .72, .30, .02])
    f = np.interp(V, [0, .35, 1], [.72, .95, 1.0])
    bow = .22*np.clip(U-.6, 0, 1)*V
    top = .62+.16*np.clip((U-.62)/.38, 0, 1)**1.5+.05*np.clip((-U-.8)/.2, 0, 1)
    for q in (-1, 1):
        G = G_(U*L+bow*2, q*w*f, V*top)
        T = np.where((V < .30)[..., None], lin(hull), lin('#2f3a44'))*(.86+.18*fuzz(U*8, V*4, 1.6, seed+2, 4))[..., None]
        T = np.where((np.abs(V-.31) < .03)[..., None], lin('#d8d4c8'), T)
        n.grid(G, np.clip(T, 0, 1), 'glaze', flip=q > 0)
    n.grid(G_(U[:, :2]*L+bow[:, -1:]*2, np.concatenate([-w[:, :1], w[:, :1]], 1), top[:, :2]-.04), '#7a5a4a', 'iron', flip=False)
    n.box((-L+.01, 0, .36), (.03, .36, .28), '#2f3a44', 'glaze', .01)
    cols = ('#a8443a', '#3f6a94', '#c08a34', '#4f8060', '#8f8c84', '#6a5078', '#b86a3a', '#d0ccc0')
    for i in range(9):                                           # 상자마다 골이 진 옆면
        for j in range(4):
            for k in range(int(r.integers(3, 6))):
                c = cols[int(r.integers(len(cols)))]
                a, b, h = -1.72+.445*i, -.42+.28*j, .72+.215*k
                n.box((a, b, h), (.208, .128, .098), c, 'glaze', .008)
                if j == 0 or k == 0 or True:
                    for g in range(7):
                        n.box((a-.174+.058*g, b-.130, h), (.010, .004, .082), mul(c, .72), 'glaze', .001)
                n.box((a-.0, b-.0, h+.099), (.200, .120, .002), mul(c, 1.12), 'glaze', .001)
    n.box((-2.42, 0, 1.18), (.26, .50, .58), '#e0dcd0', 'plaster', .02)       # 선교
    for h in (.92, 1.14, 1.36):
        n.box((-2.15, 0, h), (.012, .42, .045), '#4f6f78', 'glass', .003)
        n.box((-2.42, -.505, h), (.20, .008, .045), '#4f6f78', 'glass', .003)
    n.box((-2.36, 0, 1.68), (.24, .74, .13), '#e0dcd0', 'plaster', .02)
    n.box((-2.11, 0, 1.70), (.012, .68, .07), '#3f5f6a', 'glass', .004)
    n.rods([(-2.72, 0, 1.2)], [(-2.72, 0, 2.02)], .13, '#a8372c', 'glaze', 18)
    n.rods([(-2.72, 0, 1.92)], [(-2.72, 0, 2.05)], .135, '#2f3134', 'iron', 18)
    n.rods([(-2.36, 0, 1.8)], [(-2.36, 0, 2.35)], .022, '#8f9498', 'iron', 6)
    n.rods([(2.75, 0, .74)], [(2.75, 0, 1.35)], .022, '#8f9498', 'iron', 6)
    put(n.bake(), x, y, z, rz, s)


def suspension(z0, x0, x1, y, h=1.0, top=3.4, c='#c8c4b8', cable='#d8d2c4', cars=True, seed=3):
    """두 주탑에 줄을 늘어뜨린 현수교."""
    n = Net(seed)
    L = x1-x0
    a, b = x0+L*.25, x1-L*.25
    road = lambda x: z0+h+.10*math.sin((x-x0)/L*pi)
    X = LIN(x0, x1, 40)
    for u, v in zip(X[:-1], X[1:]):
        m = (u+v)/2
        n.box((m, y, road(m)), ((v-u)/2+.01, .34, .045), '#7a7d7e', 'plaster', .006)
        n.box((m, y, road(m)+.047), ((v-u)/2*.55, .012, .003), '#e0dac8', 'plaster', .001)
        for q in (-1, 1):
            n.box((m, y+q*.34, road(m)+.02), ((v-u)/2+.01, .022, .055), c, 'iron', .004)
    for t in (a, b):                                             # 주탑
        for q in (-1, 1):
            n.rods([(t, y+q*.46, z0-.2)], [(t, y+q*.30, z0+top)], .085, c, 'plaster', 14, r2=.060)
            n.box((t, y+q*.46, z0), (.22, .18, .10), '#a59b8d', 'granite', .015)
        for k in (.42, .74, .97):
            n.rods([(t, y-.42+.10*k, z0+top*k)], [(t, y+.42-.10*k, z0+top*k)], .05, c, 'plaster', 10)
        n.ball((t, y-.30, z0+top+.05), .045, '#d85a3a', 'glow', 8)
    sag = lambda x: z0+top-.06-(top-h-.36)*(1-((x-(a+b)/2)/((b-a)/2))**2)
    for q in (-1, 1):
        yy = y+q*.32
        n.tube(np.array([(x, yy, sag(x)) for x in LIN(a, b, 30)]), .030, cable, 'iron', 8)
        for e, t in ((x0, a), (x1, b)):
            n.tube(np.array([(t+(e-t)*k, yy, z0+top-.06+(road(e)+.03-z0-top+.06)*(k**.9)) for k in LIN(0, 1, 12)]), .030, cable, 'iron', 8)
        for x in LIN(a, b, 21)[1:-1]:
            n.rods([(x, yy, road(x)+.04)], [(x, yy, sag(x))], .009, cable, 'iron', 4)
        for e, t in ((x0, a), (x1, b)):
            for k in LIN(.15, .85, 7):
                x = t+(e-t)*k
                n.rods([(x, yy, road(x)+.04)], [(x, yy, z0+top-.06+(road(e)+.03-z0-top+.06)*(k**.9))], .009, cable, 'iron', 4)
    if cars:
        for i, c_ in enumerate(('#a8382c', '#d0ccc0', '#3f6a94', '#c08a34')):
            u = x0+L*(.16+.22*i)
            d = -.14 if i % 2 else .14
            n.box((u, y+d, road(u)+.11), (.13, .07, .035), c_, 'glaze', .015)
            n.box((u-.01, y+d, road(u)+.165), (.075, .060, .030), '#4f6f78', 'glass', .012)
    n.bake()


# ------------------------------------------------------------------ 먹을거리
def tempura(x, y, z, s=1.0, m=3):
    """바삭한 튀김옷을 입은 왕새우튀김 접시."""
    n = Net(6)
    r = n.r
    lathe_(n, [(.02, .03), (1.20, .04), (1.46, .13), (1.50, .15), (1.44, .11), (1.1, .0), (0, .0)][::-1], '#e4ded0', 'glaze', seg=70, k=30, sq=.66)
    n.grid(G_(np.outer(LIN(0, 1.24, 6), np.cos(LIN(0, 2*pi, 61))), .66*np.outer(LIN(0, 1.24, 6), np.sin(LIN(0, 2*pi, 61))), .062), '#e4ded0', 'glaze', flip=False)
    for i in range(m):
        o = np.array(((i-(m-1)/2)*.62, .06*(-1)**i, .10))
        a = .55+.10*i
        P = [o+np.array((-.62*math.cos(a)*(1-2*t)+.10, -.30*(1-2*t), .20+.72*math.sin(t*pi)**.8)) for t in LIN(0, 1, 26)]
        P = np.array(P)
        q, t = LIN(0, 2*pi, 45), LIN(0, 1, 26)
        R_ = np.interp(t, [0, .08, .4, .85, 1], [.10, .20, .235, .17, .10])
        f = fuzz(q[None]*4*np.ones((26, 1))+i*7, t[:, None]*16*np.ones(45), 1.5, 4+i, 5)
        T = nrm(np.gradient(P, axis=0))
        A = nrm(np.cross(T, np.array((.2, 1., .1))))
        B_ = np.cross(T, A)
        rr = R_[:, None]*(1+.75*np.clip(f-.42, 0, 1)*1.3)        # 울퉁불퉁한 튀김옷
        rr[:, -1] = rr[:, 0]
        G = P[:, None]+(rr*np.cos(q))[..., None]*A[:, None]+(rr*np.sin(q))[..., None]*B_[:, None]
        k = lin('#b8742a')*(.60+.85*f)[..., None]+lin('#e8c070')*(np.clip(f-.58, 0, 1)*1.4)[..., None]
        n.grid(G, np.clip(k, 0, 1), 'straw', part=n.p+1, flip=True)
        for j in range(60):                                      # 튀김 부스러기
            c = int(r.integers(2, 24))
            g = r.uniform(0, 2*pi)
            p = P[c]+(A[c]*math.cos(g)+B_[c]*math.sin(g))*R_[c]*1.18
            n.ball(tuple(p), r.uniform(.018, .042), tuple(np.clip(lin('#c98a38')*r.uniform(.8, 1.5), 0, 1)), 'straw', 5)
        e = P[-1]
        for d in (-.5, -.15, .2, .55):                           # 붉은 꼬리
            v = nrm(T[-1]*1.0+A[-1]*d)
            n.tube(np.array([e, e+v*.16, e+v*.34]), [.050, .062, .012], '#b8402c', 'glaze', 8)
    for i in range(9):
        g = r.uniform(0, 2*pi)
        n.ball((1.05*math.cos(g), .60*math.sin(g), .09), r.uniform(.03, .05), '#b8742a', 'straw', 6)
    put(n.bake(), x, y, z, 0, s)


def squidroll(x, y, z, s=1.0, m=7):
    """속을 꽉 채워 썰어 놓은 오징어순대."""
    n = Net(6)
    r = n.r
    lathe_(n, [(1.40, .0), (1.92, .12), (1.98, .15), (1.86, .13), (1.50, .10), (0, .10)], '#dcd6c8', 'glaze', seg=70, k=30, sq=.52)
    for i in range(m):
        o = np.array((-1.35+.40*i, 0, .50+.02*(i % 2)))
        a, v = LIN(0, 2*pi, 45), LIN(0, 1, 6)
        rad = .40*(1+.03*np.sin(a*5+i))*np.interp(i, [0, m-1], [.86, 1.04])
        d, e, f = nrm(np.array((.94, -.05, -.32))), np.array((0, 1., 0)), None
        f = np.cross(d, e)
        side = o+(np.cos(a)*rad)[:, None]*e+(np.sin(a)*rad)[:, None]*f
        n.grid(np.stack([side-d*.13, side-d*.10, side+d*.10, side+d*.13], 0)*1.0, shade('#c08a84', .80+.25*fuzz(LIN(0, 1, 4)[:, None]*3*np.ones(45)+i, a[None]*3*np.ones((4, 1)), 1.5, i, 3)), 'glaze', part=n.p+1, flip=False)
        q = LIN(0, 1, 12)
        for sg in (1, -1):
            G = o+d*sg*.125+np.outer(q, rad*np.cos(a))[..., None]*e+np.outer(q, rad*np.sin(a))[..., None]*f
            w = fuzz(np.outer(q, np.cos(a))*7+i*3, np.outer(q, np.sin(a))*7, 1.4, 4, 5)
            T = np.where((q[:, None] > .86)[..., None], lin('#e4d4cc'), lin('#c8a878')*(.6+.7*w)[..., None])
            n.grid(G, np.clip(T, 0, 1), 'glaze', part=n.p, flip=sg > 0)
        for j in range(30):                                      # 찹쌀과 당근, 부추, 당면
            g, u = r.uniform(0, 2*pi), .82*math.sqrt(r.uniform())
            for sg in (-1, 1):
                p = o+d*sg*.135+e*(.40*u*math.cos(g))+f*(.40*u*math.sin(g))
                c = ('#ece4d0', '#ece4d0', '#c8642a', '#4f7a3a', '#8a5a3a')[int(r.integers(5))]
                n.ball(tuple(p), (.030, .030, .022), c, 'glaze', 6)
    o = np.array((1.72, -.02, .42))                              # 다리
    for i in range(8):
        a = -1.2+.34*i
        P = smooth([tuple(o-(.10, 0, 0)), tuple(o+(.22, .30*math.sin(a), .16+.10*math.cos(a))), tuple(o+(.46, .52*math.sin(a), .06+.20*math.cos(a*2))), tuple(o+(.62, .60*math.sin(a), .26*math.cos(a)))], 6)
        n.tube(np.array(P), LIN(.070, .022, len(P)), '#a8645e', 'glaze', 8)
    put(n.bake(), x, y, z, 0, s)


def skatefish(x, y, z, s=1.0, rz=0.0, plate=False, up=False):
    """홍어. 마름모꼴 몸에 뾰족한 주둥이, 가시 돋은 긴 꼬리."""
    n = Net(5)
    m, k = 120, 120
    U, V = np.meshgrid(LIN(-1, 1, m), LIN(0, 1, k), indexing='ij')       # V 주둥이에서 꼬리로
    w = np.interp(V, [0, .06, .20, .46, .56, .70, .84, 1], [.03, .16, .52, 1.10, 1.06, .62, .24, .10])
    X, Y = U*w, 1.0-1.85*V
    b = np.clip(1-np.abs(U)**1.7, 0, 1)
    H_ = .20*b*np.sin(np.clip(V*1.12, 0, 1)*pi)**.8+.10*np.exp(-(X/.20)**2)*np.interp(V, [0, .2, .7, 1], [.2, 1, .8, .3])
    H_ += .06*np.sin(np.abs(U)*7-V*3)*np.abs(U)*b+.10*np.abs(U)**3*np.sin(V*9)*.6
    t = .62+.60*fuzz(X*5+3, Y*5, 1.6, 5, 4)-.18*(fuzz(X*11, Y*11, 1.6, 8, 3) > .66)
    T = shade('#7a5a44', t)
    ring = np.minimum(np.abs(np.hypot(X-.42, Y-.10)-.12), np.abs(np.hypot(X+.42, Y-.10)-.12))
    T = np.where((ring < .025)[..., None], T*.5, T)
    n.grid(G_(X, Y, H_+.05), np.clip(T, 0, 1), 'glaze', flip=False)
    n.grid(G_(X, Y, .02+0*X), '#d8ccc0', 'glaze', part=n.p, flip=True)
    for q in (-1, 1):
        n.ball((q*.15, .52, .27), (.055, .06, .05), '#4a3a2c', 'glaze', 12)
        n.ball((q*.165, .55, .295), (.030, .032, .026), '#e0b84a', 'glaze', 9)
        n.ball((q*.170, .565, .305), (.014, .016, .013), '#161210', 'glaze', 7)
        U2, V2 = np.meshgrid(LIN(-1, 1, 14), LIN(0, 1, 14), indexing='ij')               # 배지느러미
        n.grid(G_(q*(.12+.30*V2)+U2*.12*np.sin(V2*pi*.9+.2), -.62-.34*V2*.8, .07+.04*np.sin(V2*pi)), shade('#6a4c38', .8+.3*V2), 'glaze', flip=q < 0)
    P = np.array(smooth([(0, -.80, .14), (.03, -1.25, .13), (-.05, -1.70, .10), (.05, -2.10, .07)], 8))
    n.tube(P, LIN(.085, .018, len(P)), '#6a4c38', 'glaze', 9)
    for i in range(2, len(P)-2, 2):
        n.rods([tuple(P[i])], [tuple(P[i]+(0, -.05, .10))], .018, '#d0c0a8', 'glaze', 5, r2=.002)
    if plate:
        lathe_(n, [(0, -.08), (1.5, -.08), (1.86, .03), (1.92, .06), (1.80, .03), (1.45, -.02), (0, -.02)], '#dcd6c8', 'glaze', (0, -.35, 0), seg=70, k=30, sq=.86)
    ob = n.bake()
    if up:                                                       # 두 손으로 들어 보이는 모습: 등을 보는 이에게
        ob.rotation_euler = (.95, 0, rz)
        ob.location = (x, y, z)
        ob.scale = (s, s, s)
        return
    put(ob, x, y, z, rz, s)


def flowercake(x, y, z, s=1.0, m=5):
    """진달래 꽃잎을 얹어 지지는 화전과 무쇠 번철."""
    n = Net(6)
    a = LIN(0, 2*pi, 81)
    lathe_(n, [(0, .10), (1.20, .10), (1.36, .16), (1.46, .34), (1.52, .36), (1.50, .30), (1.40, .10), (1.2, .02), (0, .02)][::-1], '#3a3634', 'iron', seg=80, k=36, sq=.72)
    n.grid(G_(np.outer(LIN(0, 1.30, 8), np.cos(a)), .72*np.outer(LIN(0, 1.30, 8), np.sin(a)), .135), '#33302e', 'iron', flip=False)
    for q in (-1, 1):
        n.tube(np.array([(q*1.42, -.22, .30), (q*1.70, -.18, .38), (q*1.70, .18, .38), (q*1.42, .22, .30)]), .055, '#3a3634', 'iron', 9)
    S_ = [(0, 0)]+[(.76*math.cos(2*pi*i/(m-1)+.4), .50*math.sin(2*pi*i/(m-1)+.4)) for i in range(m-1)]
    for i, (u, v) in enumerate(S_):
        r_ = .36
        t, q = LIN(0, 2*pi, 51), LIN(0, 1, 14)
        e = 1+.05*np.sin(t*5+i)
        H_ = .15+.085*np.sqrt(np.clip(1-q**6, 0, 1))
        f = fuzz(np.outer(q, np.cos(t))*5+i*3, np.outer(q, np.sin(t))*5, 1.6, 4, 4)
        T = lin('#efe6d2')*(.86+.18*f)[..., None]*(1-.0*q)[:, None, None]
        T = T*(1-.45*np.clip((q-.80)*5, 0, 1)*f.max(1)*.9)[:, None, None]+lin('#c98a3c')*(np.clip((q-.80)*5, 0, 1)[:, None]*f)[..., None]*.6
        n.grid(G_(u+np.outer(q*r_, np.cos(t)*e), v+.78*np.outer(q*r_, np.sin(t)*e), H_[:, None]), np.clip(T, 0, 1), 'glaze', part=n.p+1, flip=False)
        for k in range(5):                                       # 진달래 꽃잎 다섯 장
            g = 2*pi*k/5+i*.4
            d, w = np.array((math.cos(g), .78*math.sin(g), 0)), np.array((-math.sin(g), .78*math.cos(g), 0))
            U, V = np.meshgrid(LIN(-1, 1, 7), LIN(0, 1, 8), indexing='ij')
            G = np.array((u, v, .242))+d*(.03+.21*V)[..., None]+w*(U*.085*np.sin(np.clip(V*1.02+.10, 0, 1)*pi)**.7)[..., None]+np.stack([0*V, 0*V, .02*np.sin(V*pi)], -1)
            n.grid(G, shade('#c8508c', .78+.4*V-.2*np.abs(U)), 'cloth', part=n.p+1 if k == 0 else n.p, flip=False)
        n.ball((u, v, .262), (.030, .024, .014), '#d8b04a', 'cloth', 7)
    put(n.bake(), x, y, z, 0, s)


def mustardkimchi(x, y, z, s=1.0, seed=4):
    """갓김치를 수북이 담은 항아리 뚜껑 접시. 보랏빛 도는 갓잎에 고춧가루가 묻었다."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(0, .0), (.9, .0), (1.20, .14), (1.26, .20), (1.16, .16), (.86, .06), (0, .05)], '#4a3226', 'glaze', seg=64, k=30, sq=.80)
    for i in range(38):
        a, d = r.uniform(0, 2*pi), .80*math.sqrt(r.uniform())
        b = r.uniform(-.4, .4)+(0 if i % 2 else pi)
        o = np.array((d*math.cos(a), .74*d*math.sin(a), .12+.42*(1-(d/.9)**2)*r.uniform(.5, 1.05)))
        U, V = np.meshgrid(LIN(-1, 1, 9), LIN(0, 1, 14), indexing='ij')
        L = r.uniform(.42, .66)
        dv, wv = np.array((math.cos(b), .8*math.sin(b), 0)), np.array((-math.sin(b), .8*math.cos(b), 0))
        w = .13*np.interp(V, [0, .3, .5, .85, 1], [.35, .40, 1.0, .9, .2])
        ruf = .035*np.sin(V*24+i)*np.abs(U)*(V > .4)
        G = o+dv*((V-.5)*L)[..., None]+wv*(U*w)[..., None]+np.stack([0*V, 0*V, .10*np.sin(V*pi)+ruf], -1)
        stem = np.clip((.44-V)*8, 0, 1)[..., None]
        T = lin('#5a6a34' if i % 3 else '#6a3f52')*(.7+.5*fuzz(U*4+i, V*5, 1.6, 4, 5))[..., None]*(1-stem)+lin('#b8ae7c')*stem
        red = np.clip((fuzz(U*9+i*3, V*13, 1.4, 7, 4)-.50)*5, 0, 1)[..., None]
        T = T*(1-.72*red)+lin('#a8301c')*.72*red
        n.grid(G, np.clip(T, 0, 1), 'glaze', part=n.p+1, flip=False)
        n.grid(G-(0, 0, .010), np.clip(T*.7, 0, 1), 'glaze', part=n.p, flip=True)
    for i in range(26):
        a, d = r.uniform(0, 2*pi), .8*math.sqrt(r.uniform())
        n.ball((d*math.cos(a), .74*d*math.sin(a), .18+.44*(1-(d/.9)**2)), (.030, .024, .012), '#e8dcb8', 'glaze', 6)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 꽃과 새, 조각
def petals_(n, o, X_, Y_, T, rows, c, mid=None, veins=.10, kind='cloth', part=None):
    """꽃잎을 겹겹이 두른 꽃. rows: (장수, 안쪽 반지름, 바깥 반지름, 너비, 솟음, 어긋남)."""
    q = lin(c)
    for j, (m, r0, r1, w, up_, off) in enumerate(rows):
        for i in range(m):
            a = 2*pi*(i+off)/m
            d, e = X_*math.cos(a)+Y_*math.sin(a), -X_*math.sin(a)+Y_*math.cos(a)
            U, V = np.meshgrid(LIN(-1, 1, 15), LIN(0, 1, 18), indexing='ij')
            half = w*np.interp(V, [0, .25, .70, .92, 1], [.28, .74, 1.0, .74, .20])
            notch = .10*np.exp(-(U/.22)**2)*np.clip((V-.8)*5, 0, 1)
            ruf = .035*np.sin(U*7+i*2)*V**2
            G = o+d*(r0+(r1-r0)*(V-notch))[..., None]+e*(U*half)[..., None]+T*(up_*np.sin(V*pi*.62)+.10*U*U*V+ruf)[..., None]
            vein = np.exp(-((((U*5) % 1)-.5)/.13)**2)*veins
            k = q*(.66+.38*V-.10*np.abs(U)-vein)[..., None]
            if mid is not None:
                k = k*(1-np.clip(.45-V, 0, 1)[..., None]*1.6)+lin(mid)*(np.clip(.45-V, 0, 1)*1.6)[..., None]
            n.grid(G, np.clip(k, 0, 1), kind, part=n.p+1 if part is None else part, flip=False)
            n.grid(G-T*.012, np.clip(k*.7, 0, 1), kind, part=n.p if part is None else part, flip=True)


def bigcamellia(x, y, z, s=1.0, c='#b8242c', leaf=True, up=.35):
    """붉은 동백 한 송이. 겹친 꽃잎 가운데 노란 꽃술이 다발로 섰다."""
    n = Net(5)
    r = n.r
    X_, Y_, T = XV, nrm(np.array((0, 1., up))), None
    T = np.cross(X_, Y_)
    o = np.array((0, 0, .42))
    if leaf:
        for a in (.3, 1.9, 3.3, 4.6, 5.6):                       # 윤나는 두꺼운 잎
            d, e = X_*math.cos(a)+Y_*math.sin(a), -X_*math.sin(a)+Y_*math.cos(a)
            U, V = np.meshgrid(LIN(-1, 1, 15), LIN(0, 1, 26), indexing='ij')
            w = .30*np.sin(np.clip(V*.98+.02, 0, 1)*pi)**.75*(1+.05*np.sign(np.sin(V*60)))
            G = o+d*(.55+1.05*V)[..., None]+e*(U*w)[..., None]+T*(-.10+.10*np.abs(U)-.12*V*V+.10*V)[..., None]
            k = lin('#2f5a30')*(.72+.35*(1-np.abs(U))+.35*np.exp(-(U/.07)**2)-.12*(np.abs(((V*9-np.abs(U)*1.6) % 1)-.5) < .06))[..., None]
            n.grid(G, np.clip(k, 0, 1), 'glaze', part=n.p+1, flip=False)
            n.grid(G-T*.014, np.clip(k*.7, 0, 1), 'leaf', part=n.p, flip=True)
    petals_(n, o, X_, Y_, T, ((6, .12, 1.12, .54, .24, 0), (5, .10, .92, .46, .44, .5)), c)
    for i in range(64):                                          # 꽃술
        a, d = r.uniform(0, 2*pi), .20*math.sqrt(r.uniform())
        v = X_*math.cos(a)*d+Y_*math.sin(a)*d
        h = r.uniform(.34, .46)
        n.rods([tuple(o+v*.65)], [tuple(o+v+T*h)], .013, '#ece0c0', 'cloth', 5)
        n.ball(tuple(o+v+T*(h+.02)), (.030, .030, .034), '#d8a024', 'cloth', 7)
    put(n.bake(), x, y, z, 0, s)


def smallbird(x, y, z, s=1.0, rz=0.0, back='#6f8a3a', belly='#d8d4b0', ring='#f0ece0', d=1, up=0.0):
    """동박새. 연둣빛 등과 흰 눈테."""
    n = Net(5)
    a, v = LIN(0, 2*pi, 61), LIN(0, 1, 50)
    X = np.interp(v, [0, .5, 1], [-.62, 0, .60])                 # 꼬리에서 부리 쪽으로
    R_ = np.interp(v, [0, .10, .30, .55, .72, .82, .93, 1], [.03, .14, .30, .345, .27, .255, .19, .02])
    Zc = np.interp(v, [0, .3, .6, .8, 1], [-.10, .0, .06, .26, .28])
    G = G_(X[:, None], R_[:, None]*np.cos(a)*.92, Zc[:, None]+R_[:, None]*np.sin(a))
    f = fuzz(np.broadcast_to(a[None]*6, (50, 61)), np.broadcast_to(v[:, None]*30, (50, 61)), 1.5, 4, 4)
    low = np.clip(.35-np.sin(a[None])*1.0, 0, 1)*np.ones((50, 1))
    T = lin(back)*(1-low)[..., None]+lin(belly)*low[..., None]
    n.grid(G, np.clip(T*(.74+.48*f)[..., None], 0, 1), 'cloth', flip=True)
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(-1, 1, 13), LIN(0, 1, 26), indexing='ij')                # 접은 날개
        w = .155*np.sin(np.clip(V*.92+.08, 0, 1)*pi)**.6
        P = G_(.18-.80*V, q*(.30-.06*V+.02*(1-U*U)), .10-.10*V+U*w)
        k = lin(mul(back, .82))*(.62+.55*(np.abs(((V*8+U*.9) % 1)-.5) < .36))[..., None]
        n.grid(P, np.clip(k, 0, 1), 'cloth', part=n.p+1, flip=q > 0)
        e = np.array((.42, q*.215, .34))
        n.tube(np.array([e+(.062*math.cos(t), q*.012, .062*math.sin(t)) for t in LIN(0, 2*pi, 21)]), .020, ring, 'cloth', 7, cap=False)
        n.ball(tuple(e+(0, q*.012, 0)), (.042, .026, .042), '#141010', 'glaze', 12)
        n.rods([(-.02, q*.10, -.28)], [(.02, q*.11, -.48)], .018, '#5a4a42', 'glaze', 6)
        for g in (-.5, 0, .5):
            n.rods([(.02, q*.11, -.48)], [(.02+.10*math.cos(g), q*.11+.08*math.sin(g), -.50)], .012, '#5a4a42', 'glaze', 5)
    n.tube(np.array([(.56, 0, .29), (.70, 0, .275), (.86, 0, .235)]), [.050, .032, .006], '#3a3634', 'glaze', 9)
    for g in (-.07, 0, .07):
        n.box((-.80, g, -.13), (.25, .045, .012), mul(back, .75), 'cloth', .006, g*1.4)
    ob = n.bake()
    ob.scale = (s*d, s, s) if d > 0 else (s, s, s)
    ob.rotation_euler = (0, -up, rz if d > 0 else rz+pi)       # up: 머리를 치켜든 만큼
    ob.location = (x, y, z+.50*s if up else z)


def bronzeflower(x, y, z, s=1.0, c='#a87a3c'):
    """돌단 위에서 활짝 핀 매화 모양 청동 조형물."""
    n = Net(5)
    r = n.r
    for k in range(9):                                           # 층층이 쌓은 돌단
        R_ = 1.25-.075*k
        m = int(2*pi*R_/.34)
        for i in range(m):
            a = 2*pi*(i+.5*(k % 2))/m
            n.ball((R_*math.cos(a), R_*math.sin(a), .12+.19*k), (.20*r.uniform(.85, 1.1), .20*r.uniform(.85, 1.1), .115), tuple(np.clip(lin('#a59b8b')*r.uniform(.72, 1.2), 0, 1)), 'stone', 9)
        n.rods([(0, 0, .19*k)], [(0, 0, .19*k+.2)], R_, '#7d7466', 'stone', 30)
    o = np.array((0, 0, 2.75))
    X_, Y_, T = XV, np.array(UPV, float), np.array(TOV, float)
    n.rods([(0, 0, 1.75)], [tuple(o-T*.2)], .16, c, 'bronze', 18, r2=.11)
    petals_(n, o, X_, Y_, T, ((5, .10, 1.10, .56, .30, .25),), c, veins=.16, kind='bronze')
    for i in range(22):
        a = 2*pi*i/22
        d = X_*math.cos(a)+Y_*math.sin(a)
        h, q = r.uniform(.34, .46), r.uniform(.22, .40)
        n.rods([tuple(o)], [tuple(o+d*q+T*h)], .020, '#c9a03c', 'gold', 6)
        n.ball(tuple(o+d*q+T*(h+.02)), .050, '#d8b04a', 'gold', 9)
    n.ball(tuple(o+T*.12), .15, '#c9a03c', 'gold', 14)
    put(n.bake(), x, y, z, 0, s)


def aurora(x0, x1, y, z, h=1.3, cols=('#5fc09a', '#6fa0d0', '#a07fc8'), seed=3):
    """하늘에 드리운 오로라 빛의 장막."""
    n = Net(seed)
    for i, c in enumerate(cols):
        U, V = np.meshgrid(LIN(0, 1, 110), LIN(0, 1, 16), indexing='ij')
        w = .34*np.sin(U*9+i*1.7)+.16*np.sin(U*21+i)
        ray = fuzz(U*46, V*0+i, 1.5, seed+i, 4)
        L = h*(.55+.75*ray)*np.sin(np.clip(U*1.0, .02, .98)*pi)**.35
        G = G_(x0+(x1-x0)*U, y-.35*i, z-.42*i+w+V*L)
        k = lin(c)*(1.0-.72*V)[..., None]*(.70+.55*ray)[..., None]+lin('#e8e0c8')*(.28*V)[..., None]
        n.grid(G, np.clip(k, 0, 1), 'glow', part=n.p+1, flip=False)
        n.grid(G+(0, .01, 0), np.clip(k, 0, 1), 'glow', part=n.p, flip=True)
    ob = n.bake()
    ob['air'] = .5


# ------------------------------------------------------------------ 건물과 무대
def brickhall(x, y, z, s=1.0, w=2.1, c='#8f4434', stone='#d8cdb8'):
    """붉은 벽돌에 흰 돌띠를 두른 근대 건물. 가파른 지붕창과 돌 현관이 있다."""
    from models import slate, brickskin
    n = Net(6)
    d, h = .92, 1.70
    n.box((0, 0, .10), (w+.10, d+.10, .12), '#a59b8d', 'granite', .015)
    n.box((0, 0, .20+h/2), (w, d, h/2), c, 'plaster', .012)
    r = n.r
    for i in range(int(h/.085)):                                 # 벽돌 켜
        o = -.09*(i % 2)
        z_ = .24+.085*i
        for k in range(int(2*w/.18)+1):
            a = -w+.09+.18*k+o
            if a < w-.04:
                n.box((a, -d-.004, z_), (.082, .008, .035), mul(c, r.uniform(.78, 1.16)), 'plaster', .004)
        for k in range(int(2*d/.18)):
            n.box((w+.004, -d+.09+.18*k+o*.5, z_), (.008, .082, .035), mul(c, r.uniform(.78, 1.16)), 'plaster', .004)
    for q in (.24, .20+h*.52, .20+h-.03):
        n.box((0, 0, q), (w+.03, d+.03, .040), stone, 'granite', .010)
    for u in (-w, -.62, .62, w):                                 # 모서리의 흰 돌
        for i in range(10):
            n.box((u*(1 if abs(u) < w else .995), -d-.010, .30+.17*i), (.075 if i % 2 else .11, .018, .055), stone, 'granite', .008)
    for f in range(2):
        for u in (-1.72, -1.05, 1.05, 1.72) if f == 0 else (-1.72, -1.05, 0, 1.05, 1.72):
            a, b = u*w/2.1, .34+.90*f
            lit_ = (f+int(u*3)) % 3 == 0
            n.box((a, -d-.012, b+.26), (.155, .014, .25), '#f0d090' if lit_ else '#5f7f88', 'glow' if lit_ else 'glass', .004)
            n.tube(np.array([(a-.175, -d-.022, b), (a-.175, -d-.022, b+.50)]+[(a-.175*math.cos(t), -d-.022, b+.50+.09*math.sin(t)) for t in LIN(0, pi, 9)]+[(a+.175, -d-.022, b)]), .026, stone, 'granite', 6)
            n.box((a, -d-.030, b-.01), (.21, .030, .025), stone, 'granite', .006)
            n.box((a, -d-.026, b+.26), (.009, .006, .25), '#e8e0d0', 'plaster', .001)
            n.box((a, -d-.026, b+.30), (.155, .006, .008), '#e8e0d0', 'plaster', .001)
    slate(n, 0, 0, .20+h, w, d, .95, '#5a5f66', .16, 'x', c)
    for u in (-1.15, 1.15):                                      # 지붕창
        n.box((u*w/2.1, -.62, .20+h+.42), (.22, .20, .20), stone, 'plaster', .01)
        n.box((u*w/2.1, -.826, .20+h+.42), (.13, .012, .13), '#5f7f88', 'glass', .003)
        slate(n, u*w/2.1, -.60, .20+h+.62, .22, .20, .24, '#5a5f66', .06, 'y', stone)
    n.box((0, -d-.22, .60), (.40, .20, .46), stone, 'granite', .014)          # 돌 현관
    n.box((0, -d-.425, .50), (.21, .012, .36), '#4a2f20', 'wood', .006)
    n.box((0, -d-.22, 1.09), (.48, .27, .045), stone, 'granite', .010)
    for i in range(4):
        n.box((0, -d-.50-.09*i, .17-.04*i), (.46+.05*i, .055, .035), '#b0a694', 'granite', .006)
    for u in (-w*.55, w*.55):
        n.box((u, .30, .20+h+1.02), (.11, .11, .24), c, 'plaster', .01)
        n.box((u, .30, .20+h+1.27), (.14, .14, .03), stone, 'granite', .006)
    put(n.bake(), x, y, z, 0, s)


def sciencehall(x, y, z, s=1.0, glass='#5f8ea0', shell='#d4d8d8'):
    """배처럼 휜 은빛 지붕을 얹은 과학관."""
    n = Net(5)
    n.box((0, .1, .05), (3.1, 1.15, .06), '#b0a99c', 'granite', .012)
    n.box((0, .2, .62), (2.55, .82, .52), glass, 'glass', .02)
    for i in range(27):
        n.box((-2.52+.194*i, -.632, .62), (.012, .014, .52), '#d8dcdc', 'iron', .002)
        if i % 4 == 1:
            n.box((-2.42+.194*i, -.630, .55), (.08, .010, .34), '#f0d090', 'glow', .002)
    for q in (.42, .80):
        n.box((0, -.636, q), (2.55, .014, .010), '#d8dcdc', 'iron', .002)
    U, V = np.meshgrid(LIN(-1, 1, 120), LIN(-1, 1, 40), indexing='ij')
    H_ = 1.20+.95*(1-(U*.92+.12)**2)*(1-.30*V*V)+.30*np.clip(U, 0, 1)**2
    seam = (np.abs(((U*17) % 1)-.5) > .46) | (np.abs(((V*5) % 1)-.5) > .47)
    T = shade(shell, (.80+.20*fuzz(U*3, V*3, 1.5, 4, 4))*np.where(seam, .72, 1))
    w = 1.30*(1-.30*U**4)
    n.grid(G_(U*3.15, .15+V*w, H_), T, 'iron', flip=False)
    n.grid(G_(U*3.15, .15+V*w, H_-.06), mul(shell, .55), 'plaster', part=n.p, flip=True)
    for q in (-1, 1):
        n.grid(G_(U[:, :2]*3.15, .15+q*w[:, :2], np.stack([H_[:, 0], H_[:, 0]-.06], 1)), mul(shell, 1.05), 'iron', part=n.p, flip=q < 0)
    for u in (-2.2, -1.1, 0, 1.1, 2.2):
        n.rods([(u, -.86, .05)], [(u, -.86, 1.20+.95*(1-(u/3.15*.92+.12)**2)*.72)], .035, '#d8dcdc', 'iron', 8)
    put(n.bake(), x, y, z, 0, s)


def bigo(x, y, z, s=1.0):
    """바다 위에 선 커다란 둥근 고리. 물줄기를 뿜고 빛을 비추는 공연장이다."""
    n = Net(5)
    o = np.array((0, 0, 2.05))
    X_, Y_, T = XV, nrm(np.array((0, .34, 1.))), None
    T = np.cross(X_, Y_)
    A = LIN(0, 2*pi, 97)
    for r_, k in ((1.95, .055), (1.62, .055)):
        for q in (-.17, .17):
            n.tube(np.array([o+X_*r_*math.cos(a)+Y_*r_*math.sin(a)+T*q for a in A]), k, '#d0d4d2', 'iron', 9, cap=False)
    for i in range(40):                                          # 고리를 잇는 살대
        a, b = 2*pi*i/40, 2*pi*(i+1)/40
        p = lambda t, r_, q: tuple(o+X_*r_*math.cos(t)+Y_*r_*math.sin(t)+T*q)
        for q in (-.17, .17):
            n.rods([p(a, 1.62, q)], [p(b, 1.95, q)], .022, '#a8aeae', 'iron', 5)
            n.rods([p(a, 1.95, q)], [p(a, 1.62, q)], .022, '#a8aeae', 'iron', 5)
        n.rods([p(a, 1.95, -.17)], [p(a, 1.95, .17)], .022, '#a8aeae', 'iron', 5)
        if i % 2 == 0:
            n.ball(p(a, 1.60, -.20), .050, ('#e8b04a', '#d85a7a', '#5fb0c8', '#8fc06a')[i//2 % 4], 'glow', 9)
    n.box((0, .1, .08), (2.7, .52, .10), '#b8b4aa', 'plaster', .02)
    for q in (-1, 1):
        n.tube(np.array(smooth([(q*2.55, .1, .1), (q*2.10, .1, .75), (q*1.72, .16, 1.30)], 6)), .15, '#d0d4d2', 'plaster', 14)
    put(n.bake(), x, y, z, 0, s)


def furnace(x, y, z, s=1.0):
    """용광로와 쇳물을 붓는 커다란 쇳물통, 천장 기중기."""
    n = Net(6)
    r = n.r
    for a, b, k in ((-2.7, 1.7, 1.0), (2.9, 1.9, .82)):          # 고로: 배가 부른 몸과 굵은 관
        rust = lambda t, H_: lin('#7a5a4c')*(.62+.62*fuzz(t*2+a, H_*2.4, 1.6, 4, 5))[..., None]
        lathe_(n, [(.95*k, 0), (.92*k, .5*k), (.78*k, .9*k), (.86*k, 1.6*k), (.62*k, 2.8*k), (.40*k, 3.3*k), (.40*k, 3.6*k)], '#7a5a4c', 'iron', (a, b, 0), 54, 70, tint=rust)
        for h in (.5, .95, 1.6, 2.2, 2.8):
            R_ = float(np.interp(h, [0, .5, .9, 1.6, 2.8, 3.3], [.95, .92, .78, .86, .62, .40]))*k+.05
            t = LIN(0, 2*pi, 49)
            n.tube(np.stack([a+R_*np.cos(t), b+R_*np.sin(t), np.full(49, h*k)], 1), .040*k, '#5f5a58', 'iron', 8, cap=False)
        n.tube(np.array([(a+.98*k*math.cos(t), b+.98*k*math.sin(t), .74*k) for t in LIN(0, 2*pi, 49)]), .085*k, '#8f8a84', 'iron', 10, cap=False)
        for i in range(10):
            t = 2*pi*i/10
            n.rods([(a+.98*k*math.cos(t), b+.98*k*math.sin(t), .74*k)], [(a+.84*k*math.cos(t), b+.84*k*math.sin(t), .52*k)], .032*k, '#8f8a84', 'iron', 7)
        n.tube(np.array(smooth([(a, b, 3.5*k), (a, b, 4.1*k), (a+.55*k, b+.1, 4.3*k), (a+1.05*k, b+.1, 3.7*k), (a+1.15*k, b+.1, 1.2*k), (a+1.15*k, b+.1, 0)], 7)), .15*k, '#8a8680', 'iron', 14)
    for q in (-1, 1):                                            # 기중기 다리와 보
        for v in (-.32, .32):
            n.rods([(q*3.2, v+.2, 0)], [(q*3.2, v+.2, 3.35)], .075, '#c09a3a', 'iron', 10)
    n.box((0, -.12, 3.42), (3.45, .085, .15), '#c09a3a', 'iron', .015)
    n.box((0, .52, 3.42), (3.45, .085, .15), '#c09a3a', 'iron', .015)
    for i in range(16):
        n.box((-3.2+.42*i, -.21, 3.42), (.012, .006, .14), '#8a6c28', 'iron', .001)
    n.box((-.55, .2, 3.66), (.42, .46, .14), '#4f5558', 'iron', .02)
    for u in (-.95, -.10):
        n.rods([(u, .2, 3.55)], [(u, .2, 2.90)], .022, '#3f4346', 'iron', 6)
    put(n.bake(), x, y, z, 0, s)
    m = Net(4)                                                   # 기울어진 쇳물통
    lathe_(m, [(.02, .0), (.52, .02), (.60, .10), (.74, 1.12), (.80, 1.16), (.80, 1.24), (.68, 1.24), (.56, .30)], '#5a5450', 'iron', seg=60, k=50, tint=lambda t, H_: lin('#5f5a56')*(.66+.5*fuzz(t*3, H_*4, 1.6, 4, 4))[..., None])
    t = LIN(0, 2*pi, 61)
    m.grid(G_(np.outer(LIN(0, .68, 8), np.cos(t)), np.outer(LIN(0, .68, 8), np.sin(t)), 1.10), np.clip(lin('#f0862a')*(.85+.5*fuzz(np.outer(LIN(0, 1, 8), np.cos(t))*4, np.outer(LIN(0, 1, 8), np.sin(t))*4, 1.6, 4, 4))[..., None], 0, 1), 'glow', flip=False)
    for h in (.35, .80):
        m.tube(np.array([((.66+.10*h)*math.cos(a), (.66+.10*h)*math.sin(a), h) for a in LIN(0, 2*pi, 45)]), .040, '#3f3c3a', 'iron', 7, cap=False)
    for q in (-1, 1):
        m.rods([(q*.70, 0, .85)], [(q*.98, 0, .85)], .085, '#3f3c3a', 'iron', 14)
        m.tube(np.array([(q*.92, 0, .85), (q*.92, 0, 1.75), (q*.30, 0, 2.0)]), .040, '#3f3c3a', 'iron', 8)
    ob = m.bake()
    ob.rotation_euler = (0, .80, 0)
    ob.location = (x-1.05*s, y+.2*s, z+1.50*s)
    ob.scale = (s, s, s)
    f = Net(3)                                                   # 쏟아지는 쇳물과 불꽃
    P = np.array(smooth([(.28, .14, 1.92), (.62, .10, 1.70), (.80, .02, 1.05), (.86, -.06, .20)], 9))
    f.tube(P, LIN(.17, .11, len(P)), '#f08a24', 'glow', 14)
    f.tube(P-(0, .05, 0), LIN(.10, .05, len(P)), '#fbd87a', 'glow', 10)
    q = LIN(0, 1, 40)
    U, V = np.meshgrid(q, LIN(-1, 1, 14), indexing='ij')
    f.grid(G_(.70+2.6*U, -.10-.95*U+V*(.24+.05*np.sin(U*13)), .15+.03*(1-V*V)), np.clip(lin('#e8701f')*(.75+.6*fuzz(U*12, V*3, 1.6, 4, 4))[..., None], 0, 1), 'glow', flip=False)
    for i in range(60):
        a, d = r.uniform(0, 2*pi), r.uniform(.15, 1.0)
        f.ball((.86+d*math.cos(a), -.06+.7*d*math.sin(a), .25+r.uniform(0, 1.0)*(1.1-d)), r.uniform(.018, .040), ('#fbd87a', '#f0a03c')[i % 2], 'glow', 5)
    put(f.bake(), x, y, z, 0, s)


def jarcoffin(x, y, z, s=1.0, rz=0.0, c='#9a6a48'):
    """큰 독 두 개를 맞댄 영산강의 독널. 두드린 무늬와 돌린 띠가 남아 있다."""
    n = Net(5)
    prof = [(.02, -1.95), (.26, -1.90), (.52, -1.55), (.70, -1.05), (.76, -.45), (.70, -.10), (.80, .0), (.82, .04), (.72, .08), (.72, .12), (.66, .16), (.70, .5), (.60, 1.0), (.40, 1.40), (.18, 1.62), (.02, 1.66)]
    P = np.array(prof)
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = LIN(0, t[-1], 110)
    r_, u = np.interp(q, t, P[:, 0]), np.interp(q, t, P[:, 1])
    a = LIN(0, 2*pi, 91)
    f = fuzz(np.broadcast_to(a[None]*3, (110, 91)), np.broadcast_to(u[:, None]*3, (110, 91)), 1.5, 4, 5)
    beat = ((np.abs(((a[None]*16+u[:, None]*9) % 1)-.5) < .12) | (np.abs(((a[None]*16-u[:, None]*9) % 1)-.5) < .12))*1.0      # 두드린 무늬
    band = np.exp(-(((u[:, None]*2.6) % 1-.5)/.06)**2)
    R_ = r_[:, None]*(1+.03*(f-.5))+.014*band-.008*beat
    G = G_(u[:, None], R_*np.cos(a), .82+R_*np.sin(a))
    k = lin(c)*((.62+.62*f)*(1-.14*beat)*(1+.12*band))[..., None]
    soot = np.clip((fuzz(np.broadcast_to(a[None]*1.4, (110, 91)), np.broadcast_to(u[:, None]*1.1, (110, 91)), 1.5, 9, 4)-.56)*5, 0, 1)[..., None]
    n.grid(G, np.clip(k*(1-.45*soot), 0, 1), 'soil', flip=True)
    for i, h in enumerate((-1.2, -.3, .7)):                      # 나무 받침
        n.box((h, 0, .10), (.09, .74, .11), '#6a4a34', 'wood', .012)
        for e in (-1, 1):
            n.box((h, e*.62, .26), (.09, .11, .10), '#6a4a34', 'wood', .012)
    put(n.bake(), x, y, z, rz, s)


# ------------------------------------------------------------------ 탄광과 산골 역의 살림
def lightring(z, rings, seed=3):
    """굴 앞에 이어 세운 빛의 고리. 가는 쇠테에 작은 전구를 촘촘히 달았다. rings: (y, 반지름, 빛깔)."""
    n = Net(seed)
    for y, r, c in rings:
        A = LIN(-.04, pi+.04, 41)
        P = np.array([(r*math.cos(a), y, z(0, y)+r*1.20*math.sin(a)) for a in A])
        n.tube(P, .034, '#4f5558', 'iron', 7)
        for i in range(1, 40):
            p = P[i]
            n.ball((p[0], p[1]-.05, p[2]), .052, c, 'glow', 7)
        for q in (-1, 1):
            n.box((q*r, y, z(q*r, y)+.05), (.10, .12, .06), '#5f5a55', 'plaster', .012)
    n.bake()


def minecart(x, y, z, s=1.0, rz=0.0, seed=4):
    """석탄을 가득 실은 광차."""
    n = Net(seed)
    r = n.r
    for q in (-1, 1):
        n.box((0, q*.40, .60), (.58, .022, .24), '#6a4a3c', 'iron', .008)
        n.box((q*.58, 0, .60), (.022, .40, .24), '#6a4a3c', 'iron', .008)
        for u in LIN(-.5, .5, 5):
            n.box((u, q*.425, .60), (.022, .012, .24), '#4f4540', 'iron', .004)
        n.box((0, q*.41, .85), (.62, .035, .025), '#4f4540', 'iron', .006)
        n.box((q*.59, 0, .85), (.035, .43, .025), '#4f4540', 'iron', .006)
        for u in (-.34, .34):
            n.rods([(u, q*.30-.03, .17)], [(u, q*.30+.03, .17)], .165, '#4a4d50', 'iron', 20)
            n.rods([(u, q*.30-.05, .17)], [(u, q*.30+.05, .17)], .05, '#8f9498', 'iron', 10)
    n.box((0, 0, .36), (.60, .36, .04), '#4f4540', 'iron', .008)
    for i in range(70):
        a, b = r.uniform(-.50, .50), r.uniform(-.33, .33)
        k = r.uniform(.05, .11)
        n.box((a, b, .80+.20*(1-(a/.6)**2)*(1-(b/.4)**2)), (k, k*.85, k*.75), mul('#2a282c', r.uniform(.8, 1.5)), 'glaze', k*.3, r.uniform(0, 3), r.uniform(-.6, .6))
    put(n.bake(), x, y, z, rz, s)


def coalheap(x, y, z, w=1.8, d=1.1, h=1.7, m=330, seed=3):
    """모난 석탄 덩어리를 쌓은 더미."""
    n2 = Net(seed)
    r = n2.r
    for i in range(m):
        a, q = r.uniform(0, 2*pi), math.sqrt(r.uniform())
        k = r.uniform(.07, .17)*(1.15-.35*(1-q))
        n2.box((w*q*math.cos(a), d*q*math.sin(a), h*(1-q)**.9+r.uniform(-.05, .05)), (k, k*r.uniform(.6, .95), k*r.uniform(.55, .9)), tuple(np.clip(lin('#2a282d')*r.uniform(.7, 1.7), 0, 1)), 'glaze', k*.28, r.uniform(0, 3), r.uniform(-.7, .7))
    U = LIN(0, 2*pi, 41)
    q = LIN(0, 1, 12)
    n2.grid(G_(w*.96*np.outer(q, np.cos(U)), d*.96*np.outer(q, np.sin(U)), h*.92*(1-q[:, None])**.9), '#17161a', 'glaze', flip=False)
    put(n2.bake(), x, y, z, 0, 1)


def briquettes(x, y, z, rows=(3, 2), s=1.0):
    """구멍이 숭숭 뚫린 연탄."""
    n = Net(3)
    for k, m in enumerate(rows):
        for i in range(m):
            cx, h = (i-(m-1)/2)*.60, .44*k
            n.rods([(cx, 0, h)], [(cx, 0, h+.40)], .28, '#2c2a2e', 'soil', 34)
            for r_, c in ((0, 1), (.11, 6), (.20, 12)):
                for j in range(c):
                    a = 2*pi*j/c+.2
                    n.rods([(cx+r_*math.cos(a), r_*math.sin(a), h+.395)], [(cx+r_*math.cos(a), r_*math.sin(a), h+.405)], .026, '#0f0e10', 'cloth', 10)
            n.tube(np.array([(cx+.272*math.cos(a), .272*math.sin(a), h+.40) for a in LIN(0, 2*pi, 33)]), .012, '#3a383c', 'soil', 5, cap=False)
    put(n.bake(), x, y, z, 0, s)


def desk(x, y, z, s=1.0, rz=0.0, c='#a87c50', w=.85, d=.52, h=.74):
    """나무 책상."""
    n = Net(3)
    n.box((0, 0, h), (w, d, .035), c, 'wood', .012)
    n.box((0, 0, h-.08), (w*.90, d*.86, .05), mul(c, .85), 'wood', .008)
    for u in (-1, 1):
        for v in (-1, 1):
            n.box((u*w*.88, v*d*.82, h/2-.03), (.045, .045, h/2-.03), mul(c, .8), 'wood', .010)
        n.box((u*w*.88, 0, .16), (.030, d*.80, .025), mul(c, .75), 'wood', .006)
    put(n.bake(), x, y, z, rz, s)


def extinguisher(x, y, z, s=1.0):
    """빨간 소화기."""
    n = Net(3)
    lathe_(n, [(.02, .0), (.17, .0), (.185, .04), (.185, .56), (.14, .66), (.06, .72), (.05, .76)], '#a8241f', 'glaze', seg=36, k=30)
    n.box((0, -.185, .34), (.09, .008, .12), '#e8dcc0', 'cloth', .003)
    n.rods([(0, 0, .74)], [(0, 0, .84)], .045, '#4f5558', 'iron', 12)
    n.box((.07, 0, .87), (.13, .025, .016), '#2f3134', 'iron', .005, 0, .15)
    n.box((.07, 0, .93), (.13, .025, .016), '#2f3134', 'iron', .005, 0, -.12)
    n.tube(np.array(smooth([(-.03, 0, .80), (-.20, -.06, .78), (-.27, -.08, .55), (-.24, -.08, .28)], 6)), .024, '#232326', 'cloth', 8)
    n.rods([(-.24, -.08, .28)], [(-.24, -.08, .16)], .020, '#232326', 'iron', 10, r2=.045)
    put(n.bake(), x, y, z, 0, s)


def sled(x, y, z, s=1.0, rz=0.0):
    """나무 눈썰매."""
    n = Net(3)
    for i in range(4):
        n.box((0, -.24+.16*i, .24), (.62, .068, .018), mul('#a8583a', 1+.10*(i % 2)), 'wood', .006)
    for q in (-1, 1):
        n.tube(np.array(smooth([(-.66, q*.27, .035), (.40, q*.27, .035), (.66, q*.27, .10), (.80, q*.27, .30), (.70, q*.27, .42)], 6)), .026, '#6a4428', 'wood', 7)
        for u in (-.45, 0, .42):
            n.rods([(u, q*.27, .04)], [(u, q*.25, .23)], .022, '#6a4428', 'wood', 6)
    n.tube(np.array(smooth([(.70, -.27, .42), (1.05, -.10, .30), (1.05, .10, .30), (.70, .27, .42)], 6)), .012, '#d8c8a0', 'cloth', 5)
    put(n.bake(), x, y, z, rz, s)


def stationsign(x, y, z, name, s=1.0, sub='', rz=0.0):
    """두 기둥에 건 역 이름판."""
    import houses
    n = Net(4)
    for q in (-1, 1):
        n.rods([(q*.82, 0, 0)], [(q*.82, 0, 1.72)], .045, '#6a4a34', 'wood', 9)
        n.ball((q*.82, 0, 1.76), .06, '#6a4a34', 'wood', 10)
    n.box((0, 0, 1.30), (.90, .035, .32), '#e8e2d4', 'plaster', .012)
    n.box((0, -.038, 1.075), (.88, .004, .045), '#2f5f8c', 'glaze', .001)
    houses.label(n, name, 0, -.042, 1.36, .62, '#e8e2d4', '#2a2624')
    put(n.bake(), x, y, z, rz, s)


def snowroof(x, y, z, w, d, h=.18, seed=4):
    """지붕 위에 쌓인 눈. 처마 끝이 둥글게 흘러내린다."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(-1, 1, 70), LIN(-1, 1, 30), indexing='ij')
    f = fuzz(U*w*2, V*d*2, 1.5, seed, 4)
    e = np.clip((1-np.abs(U))*w/.14, 0, 1)**.5*np.clip((1-np.abs(V))*d/.14, 0, 1)**.5
    drip = .10*np.clip(fuzz(U*w*5, V*0+1, 1.6, seed+2, 3)-.45, 0, 1)*2*(V < -.93)
    n.grid(G_(x+U*w, y+V*d, z+(h*(.75+.5*f)*e)-drip), shade('#e6eaec', .84+.20*f), 'snow', flip=False)
    n.bake()


def icicles(P, seed=3, c='#cfe2ea'):
    """고드름. P: (x, y, 꼭대기 높이, 길이, 굵기)."""
    n = Net(seed)
    for i, (x, y, h, L, w) in enumerate(P):
        a, v = LIN(0, 2*pi, 21), LIN(0, 1, 22)
        f = 1+.22*np.sin(v*15+i)*(1-v)
        R_ = w*(1-v)**.85*f
        n.grid(G_(x+np.outer(R_, np.cos(a)), y+np.outer(R_, np.sin(a)), (h-L*v)[:, None]), shade(c, .86+.20*np.abs(np.sin(v*9+i))[:, None]*np.ones_like(a)), 'glass', part=n.p+1, flip=False)
    n.bake()


def icepillars(P, seed=4, c='#bcd4de'):
    """바닥에서 솟은 얼음 기둥. P: (x, y, 바닥 높이, 높이, 굵기)."""
    n = Net(seed)
    for i, (x, y, z, h, w) in enumerate(P):
        a, v = LIN(0, 2*pi, 23), LIN(0, 1, 26)
        R_ = w*(1-v)**.6*(1+.20*np.sin(v*17+i))
        n.grid(G_(x+np.outer(R_, np.cos(a)), y+np.outer(R_, np.sin(a)), (z+h*v)[:, None]), shade(c, .82+.24*np.abs(np.sin(v*11+i))[:, None]*np.ones_like(a)), 'glass', part=n.p+1, flip=True)
    n.bake()


def flowerlamp(z, pts):
    """어둠 속에서 은은히 빛나는 꽃 등불. pts: (x, y, 빛깔)."""
    n = Net(4)
    for i, (x, y, c) in enumerate(pts):
        h = z(x, y)
        n.tube(np.array(smooth([(x, y, h), (x+.04, y, h+.35), (x, y, h+.66)], 5)), .024, '#4f6f3c', 'leaf', 6)
        o = np.array((x, y, h+.70))
        petals_(n, o, XV, np.array(UPV, float), np.array(TOV, float), ((7, .06, .30, .13, .10, i*.2),), c, kind='glow')
        n.ball(tuple(o+np.array(TOV)*.05), .07, '#f4ecd0', 'glow', 10)
    n.bake()


# ------------------------------------------------------------------ 자잘한 살림(셋째 묶음)
def sleeper(x, y, z, w=.62, along='y'):
    """침목 하나. along은 철길이 뻗은 쪽."""
    n = Net(int(abs(y*10))+3)
    n.box((x, y, z+.05), (w, .085, .040) if along == 'y' else (.085, w, .040), mul('#5f4634', n.r.uniform(.8, 1.15)), 'wood', .010)
    n.bake()


def steelrail(A, B_, z):
    """땅을 따라 놓인 쇠 레일. A, B_는 양 끝 (x, y)."""
    n = Net(3)
    for a, b in zip(A, B_):
        P = np.array([(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for t in LIN(0, 1, 30)])
        n.tube(np.array([(p[0], p[1], z(p[0], p[1])+.125) for p in P]), .026, '#7d8488', 'iron', 6)
    n.bake()


def pickaxe(x, y, z, s=1.0, rz=0.0, tilt=.25):
    """손때 묻은 곡괭이."""
    n = Net(3)
    n.rods([(0, 0, -.72)], [(0, 0, .34)], .030, '#8a6240', 'wood', 9)
    P = np.array(smooth([(-.44, 0, .20), (-.20, 0, .32), (0, 0, .35), (.20, 0, .32), (.42, 0, .19)], 7))
    n.tube(P, [.010+.036*math.sin(pi*(.06+.88*i/(len(P)-1))) for i in range(len(P))], '#6f757a', 'iron', 8)
    n.box((0, 0, .34), (.05, .045, .055), '#5a5f64', 'iron', .01)
    ob = n.bake()
    ob.rotation_euler = (0, tilt, rz)
    ob.location = (x, y, z)
    ob.scale = (s, s, s)
    ob['air'] = .3


def yew(x, y, z, s=1.0, d=1):
    """살아 천 년 죽어 천 년 주목. 줄기가 뒤틀리고 붉은 껍질이 갈라졌으며 가지 끝에만 잎이 남았다."""
    from craft import limb
    n = Net(int(abs(x*10))+4)
    r = n.r
    P = [(0, 0, 0), (.16*d, .02, .55), (-.08*d, 0, 1.10), (.20*d, .02, 1.70), (.12*d, 0, 2.35)]
    limb(n, P, .30, .085, '#8f5a44', 12, .16)
    for a in range(5):                                           # 뿌리
        t = 2*pi*a/5+.4
        limb(n, [(.10*math.cos(t), .10*math.sin(t), .18), (.34*math.cos(t), .30*math.sin(t), .05), (.54*math.cos(t), .46*math.sin(t), -.04)], .12, .03, '#8f5a44', 8, .12)
    ends = []
    for i, (h, L, up_) in enumerate(((1.0, -.95, .50), (1.35, .85, .42), (1.75, -.80, .40), (1.95, .72, .45), (2.35, .20, .38), (2.25, -.35, .45))):
        p0 = np.array((np.interp(h, [q[2] for q in P], [q[0] for q in P]), 0, h))
        p1 = p0+np.array((L*d*.55, -.10+.12*(i % 3), up_*.55))
        p2 = p0+np.array((L*d, -.06+.16*(i % 3), up_))
        limb(n, [tuple(p0), tuple(p1), tuple(p2)], .085, .030, '#9a6a52', 7, .12)
        ends += [p2, p1+(0, 0, .16)] if i % 2 else [p2]
    for a in (.3, 2.0):                                          # 벼락 맞은 듯 마른 가지
        limb(n, [(0, 0, 1.4), (.45*math.cos(a)*d, .2, 1.75), (.60*math.cos(a)*d, .22, 2.15)], .05, .010, '#c4b49c', 6, .08)
    for p in ends:
        k = 190
        u = nrm(r.normal(0, 1, (k, 3)))
        q = p+u*np.array((.40, .32, .17))*r.uniform(.55, 1.05, k)[:, None]+(0, 0, .06)
        n.leaves(q, u+(0, 0, .5), .115, np.clip(tone_(('#35603a', '#2a4f30', '#4a7844'), k, r)*(.70+.40*np.clip(u[:, 2:3]+.4, 0, 1)), 0, 1), 'leaf', n.p+1, .55, wide=.22)
        n.ball(tuple(p+(0, 0, .04)), (.30, .24, .11), '#223f28', 'leaf', 12)
    put(n.bake(), x, y, z, 0, s)


def coral(x, y, z, s=1.0, c='#c8604a', seed=3):
    """가지를 벌린 산호."""
    n = Net(seed)
    r = n.r

    def grow(p, d, w, k):
        q = p+d*r.uniform(.22, .34)*(1.05-.12*k)
        n.tube(np.array([p, (p+q)/2+r.normal(0, .02, 3), q]), [w, w*.88, w*.74], mul(c, r.uniform(.85, 1.15)), 'soil', 9)
        if k < 4:
            for j in range(2 if k else 3):
                a = d+np.array((r.normal(0, .55), r.normal(0, .30), r.uniform(-.05, .30)))
                grow(q, nrm(a), w*.74, k+1)
        else:
            n.ball(tuple(q), w*1.05, tuple(np.clip(lin(c)*1.35+.05, 0, 1)), 'soil', 8)
    grow(np.array((0., 0, 0)), np.array((0, 0, 1.)), .105, 0)
    put(n.bake(), x, y, z, 0, s)


def ammonite(x, y, z, s=1.0, c='#9a7a58', stone=True):
    """바위에 박힌 암모나이트. 골이 진 껍데기가 소용돌이친다."""
    n = Net(4)
    X_, Y_, T = XV, np.array(UPV, float), np.array(TOV, float)
    t = LIN(0, 1, 260)
    a = t*2*pi*3.2
    R_ = .10*np.exp(a/8.4)
    w = R_*.30
    q = LIN(0, 2*pi, 21)
    rib = 1+.10*np.abs(np.sin(a*9))
    o = np.array((0, 0, .5))
    c0 = o+(R_*np.cos(a))[:, None]*X_+(R_*np.sin(a))[:, None]*Y_
    d = np.cos(a)[:, None]*X_+np.sin(a)[:, None]*Y_
    G = c0[:, None]+(w*rib)[:, None, None]*(np.cos(q)[None, :, None]*d[:, None]+np.sin(q)[None, :, None]*T*.9)
    n.grid(G, shade(c, (.62+.48*np.abs(np.sin(a*9)))[:, None]*np.ones_like(q)), 'stone', flip=False)
    if stone:
        n.ball(tuple(o-T*.10), (.62, .16, .56), mul(c, .72), 'stone', 16)
    ob = n.bake()
    put(ob, x, y, z, 0, s)


def flames(pts, seed=4):
    """창밖으로 널름거리는 불길. pts: (x, y, z, 크기)."""
    n = Net(seed)
    r = n.r
    for x, y, z, s in pts:
        for i in range(9):
            a, h, w = r.uniform(-.38, .38)*s, s*r.uniform(.55, 1.25), s*r.uniform(.10, .19)
            for k, (c, q, dy) in enumerate((('#c84a1c', 1.0, 0), ('#ea8a28', .68, -.05), ('#f8d070', .36, -.09))):
                P = np.array([(x+a+.10*s*math.sin(t*5+i)*t, y+dy-.02*i, z+h*q**.6*t) for t in LIN(0, 1, 12)])
                n.tube(P, [w*q*math.sin(pi*min(1, .16+.84*t))**.8+.004 for t in LIN(0, 1, 12)], c, 'glow', 10)
        for i in range(8):
            n.ball((x+r.normal(0, .28)*s, y-.1, z+s*r.uniform(1.0, 1.7)), .022, '#f8c050', 'glow', 5)
    n.bake()


def nozzle(a, b, c='#8f9498'):
    """소방 호스와 노즐. a에서 b로 물을 뿜는다."""
    n = Net(3)
    a, b = np.array(a, float), np.array(b, float)
    P = np.array(smooth([tuple(a+(-.7, .9, -a[2]+.12)), tuple(a+(-.5, .3, -a[2]*.55)), tuple(a), tuple(a+(b-a)*.35)], 9))
    n.tube(P, .070, '#d8cba0', 'cloth', 10)
    n.rods([tuple(a+(b-a)*.30)], [tuple(b)], .085, '#a8241f', 'glaze', 14, r2=.050)
    n.rods([tuple(a+(b-a)*.86)], [tuple(a+(b-a)*1.02)], .062, c, 'iron', 14)
    n.rods([tuple(a+(b-a)*.22)], [tuple(a+(b-a)*.32)], .095, c, 'iron', 14)
    ob = n.bake()
    ob['air'] = .4


def snowfall(xs, ys, zs, m=60, seed=4):
    """내리는 눈송이."""
    n = Net(seed)
    r = n.r
    for i in range(m):
        s = r.uniform(.035, .075)
        n.ball((r.uniform(*xs), r.uniform(*ys), r.uniform(*zs)), s, '#eef2f4', 'snow', 6)
    ob = n.bake()
    ob['air'] = .6


def mossy(P, seed=5, c=('#5f8f3a', '#74a548', '#4a7830')):
    """바위 등에 덮인 이끼. P는 rocks에 준 (x, y, z, 크기)."""
    n = Net(seed)
    r = n.r
    for x, y, z, s in P:
        m = 130
        a, d = r.uniform(0, 2*pi, m), .62*s*np.sqrt(r.uniform(0, 1, m))
        q = np.stack([x+d*np.cos(a), y+d*.8*np.sin(a), z+.20*s+.60*s*np.sqrt(np.clip(1-(d/(.86*s))**2, 0, 1))+.02], 1)
        n.leaves(q, np.stack([np.cos(a)*d/s, np.sin(a)*d/s, np.ones(m)], 1), .10, np.clip(tone_(c, m, r), 0, 1), 'leaf', None, .6, wide=.7)
    n.bake()


def kelpline(x0, x1, y, z, seed=4):
    """줄에 널어 말리거나 물에 드리운 미역."""
    n = Net(seed)
    r = n.r
    n.tube(np.array([(x0, y, z+.05), ((x0+x1)/2, y, z), (x1, y, z+.05)]), .022, '#d8c8a0', 'cloth', 5)
    for x in LIN(x0+.1, x1-.1, 9):
        U, V = np.meshgrid(LIN(-1, 1, 5), LIN(0, 1, 16), indexing='ij')
        G = G_(x+U*.075*(1-.5*V)+.05*np.sin(V*7+x*3), y-.02-.32*V, z+.03+.02*np.sin(V*9+U*2))
        n.grid(G, shade('#4a4a2a', .7+.5*fuzz(U*3+x*5, V*7, 1.6, 4, 4)), 'glaze', part=n.p+1, flip=False)
    n.bake()


def surfboard(x, y, z, s=1.0, rz=0.0, c='#e0c890', band='#b8402f', tilt=.12):
    """서핑보드."""
    n = Net(3)
    U, V = np.meshgrid(LIN(-1, 1, 60), LIN(-1, 1, 20), indexing='ij')
    w = .30*(1-np.abs(U)**2.6)**.62*np.where(U > 0, 1-.18*U, 1)
    H_ = .055*np.sqrt(np.clip(1-V**2, 0, 1))+.22*np.clip(U-.55, 0, 1)**1.6
    T = np.where((np.abs(V*w) < .022)[..., None], lin('#7a5a3a'), lin(c)*np.ones(U.shape+(3,)))
    T = np.where((np.abs(np.abs(V)*w-.13) < .022)[..., None], lin(band), T)
    n.grid(G_(U*1.35, V*w, H_), np.clip(T, 0, 1), 'glaze', flip=False)
    n.grid(G_(U*1.35, V*w, -.04+.22*np.clip(U-.55, 0, 1)**1.6-.02*np.sqrt(np.clip(1-V**2, 0, 1))), mul(c, .8), 'glaze', part=n.p, flip=True)
    for q in (-.14, 0, .14):
        n.box((-1.10, q, -.10), (.09, .010, .07), '#4f5558', 'glaze', .004)
    ob = n.bake()
    ob.rotation_euler = (tilt, 0, rz)
    ob.location = (x, y, z)
    ob.scale = (s, s, s)


def tigerrock(x, y, z, s=1.0):
    """웅크린 범을 닮은 바위. 둥근 등과 치켜든 머리의 윤곽만 있다."""
    q = rock_cols(('#a89c8c', '#948879', '#b8ad9c'))
    g = C(.10, .02, 5)
    for c, r in (((.2, .1, .55), (1.25, .80, .85)), ((-.75, -.15, 1.15), (.62, .55, .60)), ((1.1, .2, .40), (.62, .55, .55)), ((-.95, -.45, .40), (.45, .40, .45)), ((.1, -.50, .30), (.55, .40, .35))):
        g.add(E(c, r), q[0], .12)
    for u in (-1.05, -.52):
        g.add(E((u, -.05, 1.72), (.15, .13, .20)), q[1], .06)
    r = random.Random(4)
    for i in range(16):
        a = r.uniform(0, 2*pi)
        g.add(facet((.1+1.15*math.cos(a), .1+.70*math.sin(a), r.uniform(.2, .8)), (r.uniform(.24, .42),)*3, i+3, 12), q[i % 3], .05)
    g.fx = [moss_(q, '#5f7d3a')]
    put(g.bake(.044, STONE_(), edge=.03, warp=crackle(.040, 2.4, 5)), x, y, z, 0, s)


def snackbox(x, y, z, s=1.0, c='#c8963a', seed=3):
    """닭강정을 수북이 담은 종이 상자."""
    n = Net(seed)
    r = n.r
    for u, v, a, b in ((0, -.46, .72, .02), (0, .46, .72, .02), (-.72, 0, .02, .46), (.72, 0, .02, .46)):
        n.box((u, v, .22), (a, b, .22), c, 'plaster', .006)
    n.box((0, -.485, .24), (.40, .004, .10), '#a8382c', 'cloth', .001)
    n.box((0, .78, .62), (.74, .02, .34), mul(c, 1.08), 'plaster', .006, 0, 0)
    n.box((0, 0, .02), (.72, .46, .02), c, 'plaster', .004)
    for i in range(46):
        a, b = r.uniform(-.60, .60), r.uniform(-.36, .36)
        h = .34+.22*(1-(a/.75)**2)*(1-(b/.5)**2)*r.uniform(.3, 1.1)
        k = r.uniform(.10, .15)
        n.ball((a, b, h), (k*1.1, k*.95, k*.85), tuple(np.clip(lin(('#8a3418', '#a8481e', '#7a2c16')[i % 3])*r.uniform(.8, 1.35), 0, 1)), 'glaze', 8)
        for j in range(3):
            n.ball((a+r.uniform(-.08, .08), b+r.uniform(-.08, .08), h+k*.8), .013, '#ece0c0', 'glaze', 5)
    put(n.bake(), x, y, z, 0, s)


def geomungo(x, y, z, s=1.0, rz=0.0):
    """여섯 줄 거문고."""
    n = Net(3)
    U, V = np.meshgrid(LIN(-1, 1, 50), LIN(-1, 1, 14), indexing='ij')
    w = .155*(1-.12*U)
    n.grid(G_(U*1.25, V*w, .06*np.sqrt(np.clip(1-V**2*.9, 0, 1))+.03), shade('#6a3f28', .72+.5*fuzz(U*3, V*14, 1.5, 4, 4)), 'glaze', flip=False)
    n.box((0, 0, .0), (1.25, .15, .035), '#4a2c1c', 'wood', .01)
    for i in range(6):
        v = -.10+.04*i
        n.tube(np.array([(-1.15, v, .10), (-.85, v, .155), (.9, v, .150), (1.18, v, .09)]), .006, '#e8dcb8', 'cloth', 4)
    for i in range(9):                                           # 괘
        n.box((-.62+.14*i, .02, .125), (.010, .075, .030-.0016*i), '#c8a878', 'wood', .003)
    for v in (-.09, .0, .09):
        n.box((.55, v, .11), (.012, .020, .045), '#c8a878', 'wood', .003)
    ob = n.bake()
    ob.rotation_euler = (.42, 0, rz)
    ob.location = (x, y, z)
    ob.scale = (s, s, s)


def pebblekid(x, y, z, s=1.0):
    """봇짐을 멘 아기 바위. 동글동글한 돌을 얹어 만든 돌사람이라 얼굴은 없다."""
    n = Net(5)
    r = n.r

    def stone(c, q, k):
        a, b = LIN(0, 2*pi, 45), LIN(-pi/2, pi/2, 25)
        B_ = G_(np.outer(np.cos(b), np.cos(a)), np.outer(np.cos(b), np.sin(a)), np.sin(b)[:, None])
        f = fuzz(B_[..., 0]*2+c[0]*5+k, B_[..., 1]*2+B_[..., 2]*2+k, 1.5, 4, 4)
        f[:, -1] = f[:, 0]
        n.grid(B_*np.array(q)*(1+.16*(f-.5))[..., None]+np.array(c), shade('#a89f92', .66+.56*f), 'granite', part=n.p+1, flip=False)
    stone((0, 0, .34), (.50, .42, .36), 1)
    stone((.02, 0, .84), (.36, .32, .26), 2)
    stone((-.02, -.02, 1.22), (.25, .23, .20), 3)
    for q in (-1, 1):
        stone((q*.44, -.12, .16), (.18, .16, .13), 4+q)
    n.ball((.36, .22, 1.02), (.27, .24, .23), '#a8443a', 'cloth', 20)          # 봇짐
    n.tube(np.array(smooth([(.30, .06, 1.20), (.05, -.30, 1.02), (-.30, -.12, .74)], 7)), .040, '#a8443a', 'cloth', 8)
    for a in (-.5, .6):
        n.tube(np.array([(.36, .20, 1.24), (.36+.16*a, .20, 1.36), (.36+.30*a, .20, 1.30)]), [.05, .055, .02], '#a8443a', 'cloth', 8)
    put(n.bake(), x, y, z, 0, s)


def hutframe(x, y, z, s=1.0):
    """이엉을 얹기 전의 움집 뼈대."""
    n = Net(4)
    top = np.array((0, 0, 1.95))
    A = [2*pi*i/11 for i in range(11)]
    for a in A:
        p = np.array((1.25*math.cos(a), 1.10*math.sin(a), -.04))
        d = nrm(top-p)
        n.tube(np.array([p, (p+top)/2+(0, 0, .05), top+d*.16]), [.060, .052, .040], mul('#7d5636', n.r.uniform(.85, 1.15)), 'wood', 8)
    for k in (.30, .56, .80):
        n.tube(np.array([(1.25*(1-k)*1.03*math.cos(a), 1.10*(1-k)*1.03*math.sin(a), 1.95*k) for a in LIN(0, 2*pi, 45)]), .032, '#8a6240', 'wood', 7, cap=False)
    n.tube(np.array([(.12*math.cos(a), .12*math.sin(a), 1.86) for a in LIN(0, 2*pi, 21)]), .030, '#b08a4a', 'straw', 6, cap=False)
    n.rods([(0, 0, 0)], [(0, 0, 1.9)], .07, '#6a4a30', 'wood', 10)
    put(n.bake(), x, y, z, 0, s)


def strawbundle(x, y, z, s=1.0):
    """어깨 위로 들어 올린 억새 묶음."""
    n = Net(5)
    r = n.r
    m = 260
    a, d = r.uniform(0, 2*pi, m), .17*np.sqrt(r.uniform(0, 1, m))
    L = r.uniform(.62, .84, m)
    A = np.stack([-L, d*np.cos(a), d*np.sin(a)], 1)
    B_ = np.stack([L*r.uniform(.8, 1.1, m), d*1.7*np.cos(a+.2), d*1.7*np.sin(a+.2)], 1)
    n.rods(A, B_, .014, np.clip(tone_(('#c09a4e', '#a07a38', '#d0ac62'), m, r), 0, 1), 'straw', 4)
    for u in (-.32, .22):
        n.tube(np.array([(u, .20*math.cos(t), .20*math.sin(t)) for t in LIN(0, 2*pi, 21)]), .026, '#6f5226', 'straw', 6, cap=False)
    put(n.bake(), x, y, z, 0, s)


def harpoon(x, y, z, s=1.0, rz=0.0):
    """뼈로 깎은 미늘을 단 작살."""
    n = Net(3)
    n.rods([(0, 0, 0)], [(0, 0, 2.05)], .026, '#7d5636', 'wood', 8)
    n.tube(np.array([(0, 0, 2.0), (0, 0, 2.25), (0, 0, 2.52)]), [.034, .030, .004], '#d8ccb0', 'glaze', 8)
    for h, q in ((2.12, 1), (2.22, -1), (2.32, 1)):
        n.rods([(0, 0, h+.10)], [(q*.085, 0, h)], .016, '#d8ccb0', 'glaze', 5, r2=.004)
    for h in (1.92, 1.97, 2.02):
        n.tube(np.array([(.034*math.cos(t), .034*math.sin(t), h) for t in LIN(0, 2*pi, 15)]), .010, '#a8885a', 'straw', 5, cap=False)
    put(n.bake(), x, y, z, rz, s)


def fishrack(x, y, z, s=1.0, m=6, c=('#8fa0a4', '#a8948a')):
    """잡은 물고기를 말리는 나무 덕."""
    n = Net(4)
    r = n.r
    for u in (-1, 1):
        for q in (-1, 1):
            n.rods([(u*1.05+.10*q, q*.30, 0)], [(u*1.05-.02*q, 0, 1.42)], .034, '#6a4a30', 'wood', 7)
    n.rods([(-1.22, 0, 1.36)], [(1.22, 0, 1.36)], .034, '#7d5636', 'wood', 8)
    for i in range(m):
        cx = -.85+1.70*i/(m-1)
        U, V = np.meshgrid(LIN(-1, 1, 11), LIN(0, 1, 26), indexing='ij')
        w = np.interp(V, [0, .12, .30, .62, .82, .88, 1], [.03, .10, .15, .115, .035, .04, .13])
        k = lin(c[i % 2])*(.66+.5*fuzz(U*5+i, V*16, 1.5, 4, 4))[..., None]
        for sg in (1, -1):
            G = G_(cx+U*w*.78, -.04*0+sg*.055*np.sqrt(np.clip(1-U**2, 0, 1))*np.clip((.95-V)*4, 0, 1), 1.30-.72*V)
            n.grid(G, np.clip(k*(1.12 if sg < 0 else .8), 0, 1), 'glaze', part=n.p+1 if sg > 0 else n.p, flip=sg < 0)
        n.ball((cx+.02, -.05, 1.22), .016, '#1a1614', 'glaze', 6)
        n.rods([(cx, 0, 1.36)], [(cx, 0, 1.28)], .010, '#a8885a', 'straw', 4)
    put(n.bake(), x, y, z, 0, s)


def tubs(x, y, z, s=1.0, c='#a8382c'):
    """시장의 큼직한 고무 대야와 물."""
    n = Net(3)
    lathe_(n, [(.70, 0), (.74, .06), (.90, .52), (.98, .56), (1.0, .60), (.94, .60), (.88, .54), (.84, .46)], c, 'glaze', seg=56, k=30)
    t = LIN(0, 2*pi, 57)
    q = LIN(0, .86, 9)
    n.grid(G_(np.outer(q, np.cos(t)), np.outer(q, np.sin(t)), .47+.012*np.sin(np.outer(q, np.cos(t))*14)), '#5f98a4', 'water', flip=False)
    put(n.bake(), x, y, z, 0, s)


def boatribs(x, y, z, s=1.0, L=2.3, m=11):
    """갈빗대가 드러난, 짓는 중인 나무배."""
    n = Net(4)
    r = n.r
    X = LIN(-L, L, 24)
    keel = lambda u: .38+.95*np.abs(u/L)**3.2
    n.tube(np.array([(u, 0, keel(u)) for u in X]+[(L+.18, 0, 1.75)]), .085, '#6a4428', 'wood', 10)
    n.tube(np.array([(-L, 0, keel(-L)), (-L-.22, 0, 1.85)]), .080, '#6a4428', 'wood', 10)
    W = lambda u: .98*np.sqrt(np.clip(1-(np.abs(u)/(L+.25))**2.4, 0, 1))
    for i in range(m):
        u = -L*.84+2*L*.84*i/(m-1)
        w = float(W(u))
        P = smooth([(u, -w, 1.62), (u, -w*.92, .98), (u, -w*.45, keel(u)+.06), (u, 0, keel(u)+.02), (u, w*.45, keel(u)+.06), (u, w*.92, .98), (u, w, 1.62)], 5)
        n.tube(np.array(P), .046, mul('#9a6e44', r.uniform(.85, 1.15)), 'wood', 8)
    for k, h in enumerate((.72, .98, 1.24, 1.56)):
        for q in (-1, 1):
            if k in (1, 2) and q < 0:
                continue
            f = (.62, .86, .96, 1.02)[k]
            n.tube(np.array([(u, q*float(W(u))*f+q*.03, h+.16*np.abs(u/L)**2.5) for u in LIN(-L*.97, L*.97, 26)]), .042, mul('#b08050', r.uniform(.9, 1.1)), 'wood', 7)
    for u in (-1.3, 0, 1.3):                                     # 배를 괸 받침
        n.box((u, 0, .17), (.10, .62, .17), '#5f4430', 'wood', .015)
        for q in (-1, 1):
            n.rods([(u, q*1.35, 0)], [(u, q*.95, 1.05)], .040, '#7d5636', 'wood', 7)
    for i in range(5):                                           # 쌓아 둔 널빤지
        n.box((-.2+.06*i, -1.75, .05+.055*(i//2)), (1.1, .10, .022), mul('#b08050', r.uniform(.85, 1.15)), 'wood', .006, .04*(i-2))
    put(n.bake(), x, y, z, 0, s)


def dinonest(x, y, z, s=1.0, seed=3):
    """공룡알 둥지. 하나는 막 깨지고 있다."""
    n = Net(seed)
    r = n.r
    for i in range(170):
        a, h = r.uniform(0, 2*pi), r.uniform(.04, .34)
        q = 1.72+r.normal(0, .10)-.25*h
        b = a+r.uniform(.25, .55)
        n.tube(np.array([(q*math.cos(a), q*.76*math.sin(a), h), (q*1.03*math.cos((a+b)/2), q*.78*math.sin((a+b)/2), h+.05), (q*math.cos(b), q*.76*math.sin(b), h+r.uniform(-.06, .06))]), r.uniform(.018, .040), mul(('#8a6240', '#a87c50', '#6f4e32')[i % 3], r.uniform(.8, 1.15)), 'wood', 6)
    A, B_ = LIN(0, 2*pi, 49), LIN(-pi/2, pi/2, 31)
    for u, v, k, open_ in ((-1.0, .10, 1.0, False), (.98, .12, .96, False), (.42, -.58, .82, False), (-.12, -.05, 1.12, True), (-.62, -.62, .80, False)):
        S_ = G_(np.outer(np.cos(B_), np.cos(A)), np.outer(np.cos(B_), np.sin(A)), np.sin(B_)[:, None])
        f = fuzz(S_[..., 0]*5+u*9, S_[..., 1]*5+S_[..., 2]*5, 1.6, 4, 4)
        T = lin('#d8ccb0')*(.78+.28*f)[..., None]
        T = np.where((fuzz(S_[..., 0]*9+u*5, S_[..., 2]*9+S_[..., 1]*7, 1.5, 9, 3) > .70)[..., None], T*.60, T)
        H_ = .52*k
        G = S_*np.array((.40*k, .38*k, H_))+np.array((u, v, H_*.88))
        if open_:                                                # 윗부분이 톱니처럼 깨졌다
            cut_ = int(31*.62)
            jag = .10*np.abs(((A/(2*pi)*13) % 1)-.5)
            G = G[:cut_]
            G[-1, :, 2] += jag*2
            n.grid(G, np.clip(T[:cut_], 0, 1), 'glaze', part=n.p+1, flip=False)
            n.grid(G*np.array((1, 1, 1.))-0*G, np.clip(T[:cut_]*.7, 0, 1), 'glaze', part=n.p, flip=True)
        else:
            n.grid(G, np.clip(T, 0, 1), 'glaze', part=n.p+1, flip=False)
    put(n.bake(), x, y, z, 0, s)


def lionlantern(x, y, z, s=1.0):
    """가슴을 맞댄 두 사자가 앞발로 등을 받쳐 든 돌등."""
    import fauna
    n = Net(5)
    c = '#aea594'
    f = lambda k: (lambda a, h: lin(c)*(.66+.56*fuzz(a*2+k, h*4, 1.6, 4, 5))[..., None])
    for r0, r1, h0, h1 in ((1.05, .98, 0, .22), (.86, .62, .22, .55)):
        lathe_(n, [(r0, h0), (r0, h0+.05), (r1, h1)], c, 'granite', seg=8*6, k=16, tint=f(h0))
    for i in range(8):                                           # 연꽃잎
        a = 2*pi*i/8
        n.ball((.72*math.cos(a), .72*math.sin(a), .36), (.20, .20, .13), c, 'granite', 12)
        n.ball((.62*math.cos(a), .62*math.sin(a), 2.62), (.19, .19, .12), c, 'granite', 12)
    lathe_(n, [(.30, 2.42), (.74, 2.62), (.80, 2.74), (.62, 2.78)], c, 'granite', seg=48, k=16, tint=f(3))
    for i in range(8):                                           # 불집: 여덟 모
        a = 2*pi*(i+.5)/8
        if i % 2:
            n.box((.40*math.cos(a), .40*math.sin(a), 3.06), (.16, .05, .28), c, 'granite', .01, a+pi/2)
        else:
            n.box((.40*math.cos(a), .40*math.sin(a), 3.06), (.15, .02, .24), '#f0cf86', 'glow', .004, a+pi/2)
        b = 2*pi*i/8
        n.rods([(.43*math.cos(b), .43*math.sin(b), 2.78)], [(.43*math.cos(b), .43*math.sin(b), 3.34)], .050, c, 'granite', 8)
    lathe_(n, [(.50, 3.32), (.98, 3.36), (1.0, 3.44), (.62, 3.66), (.30, 3.80), (.14, 3.84), (.20, 3.94), (.10, 4.06), (.02, 4.20)], c, 'granite', seg=48, k=40, tint=f(7))
    put(n.bake(), x, y, z, 0, s)

    def pair():
        for q in (-1, 1):                                        # 뒷발로 서서 가슴을 맞댄 사자
            L = []
            sp = dict(c=c)
            m = C(.03, .004, 4).of('granite')
            m.add(R([(q*.62, .02, .66), (q*.56, 0, 1.15), (q*.36, -.02, 1.65), (q*.34, -.04, 2.0)], [.27, .30, .27, .22]), c)
            for u in (-1, 1):
                m.add(R([(q*.66, u*.20, .95), (q*.80, u*.22, .75), (q*.62, u*.22, .60)], [.17, .12, .10]), c, .06)
                m.add(R([(q*.36, u*.20, 1.72), (q*.24, u*.24, 2.05), (q*.20, u*.18, 2.44)], [.11, .09, .085]), c, .05)
            m.add(E((q*.40, -.14, 2.14), (.27, .26, .26)), c, .06)
            m.add(E((q*.36, -.38, 2.06), (.15, .13, .12)), c, .05)
            for i in range(11):                                  # 갈기
                a = pi*(.05+.9*i/10)
                m.add(E((q*.42+.27*math.cos(a), .02, 2.14+.27*math.sin(a)), (.085, .12, .085)), c, .03)
            m.add(R([(q*.78, .12, .95), (q*1.0, .16, 1.2), (q*.94, .14, 1.5)], [.08, .07, .05]), c, .04)
            for u in (-1, 1):
                m.dab(E((q*.36+u*.095, -.395, 2.19), (.040, .03, .035)), mul(c, .35), .01)
            m.dab(R([(q*.36-.09, -.50, 2.00), (q*.36, -.52, 1.97), (q*.36+.09, -.50, 2.00)], .018), mul(c, .4), .01)
            m.dab(E((q*.36, -.51, 2.10), (.045, .03, .03)), mul(c, .4), .01)
            put(m.bake(.022), x, y, z, 0, s)
    pair()


def pellets(x, y, z, s=1.0, seed=4):
    """굵은 관에서 쏟아져 쌓인 플라스틱 알갱이."""
    n = Net(seed)
    r = n.r
    cols = ('#a8382c', '#d0a23c', '#3f6a94', '#4f8a60', '#c87a90', '#c8703a', '#dcd6c8')
    n.tube(np.array(smooth([(0, 1.9, 2.6), (0, 1.25, 3.05), (0, .55, 2.95), (0, .20, 2.45)], 8)), .30, '#8fa0a6', 'iron', 26)
    n.rods([(0, .24, 2.52)], [(0, .14, 2.34)], .36, '#6f7d82', 'iron', 28)
    n.rods([(0, 1.15, 0)], [(0, 1.15, 2.8)], .06, '#6f757a', 'iron', 8)
    for i in range(900):
        if i < 90:                                               # 떨어지는 알갱이
            p = (r.normal(0, .13), .12+r.normal(0, .10), r.uniform(.9, 2.35))
        else:
            a, q = r.uniform(0, 2*pi), 1.55*math.sqrt(r.uniform())
            p = (q*math.cos(a), q*.74*math.sin(a), .06+1.10*(1-q/1.62)*r.uniform(.72, 1.02))
        n.ball(p, (.072, .072, .058), tuple(np.clip(lin(cols[int(r.integers(7))])*r.uniform(.8, 1.2), 0, 1)), 'glaze', 6)
    n.grid(G_(np.outer(LIN(0, 1.5, 8), np.cos(LIN(0, 2*pi, 41))), .74*np.outer(LIN(0, 1.5, 8), np.sin(LIN(0, 2*pi, 41))), (1.02*(1-LIN(0, 1.5, 8)/1.62)).clip(0)[:, None]), '#8a7a6a', 'plaster', flip=False)
    put(n.bake(), x, y, z, 0, s)


def peninsula(x, y, z, s=1.0, seed=5):
    """강물이 휘돌아 만든 한반도 모양 땅. 숲으로 덮이고 가장자리에 모래톱이 있다."""
    import shapely as sh
    from shapely.geometry import Polygon, Point
    P = Polygon([(-.62, 1.55), (-.10, 1.40), (.45, 1.70), (1.0, 1.62), (1.10, 1.30), (.62, .98), (.42, .62), (.60, .20), (.86, -.45), (.92, -1.05), (.62, -1.40), (.10, -1.30), (-.42, -1.48), (-.72, -1.22), (-.58, -.78), (-.70, -.30), (-.46, .02), (-.40, .34), (-.78, .52), (-.92, .92), (-.72, 1.22)]).buffer(.12).buffer(-.06)
    n = Net(seed)
    r = n.r
    X, Y = np.meshgrid(LIN(-1.3, 1.5, 150), LIN(-1.8, 2.0, 200), indexing='ij')
    pts = sh.points(X, Y)
    d = np.where(sh.contains(P, pts), 1, -1)*sh.distance(P.exterior, pts)
    f = fuzz(X*2, Y*2, 1.4, 4, 4)
    H_ = .30*np.clip((d+.10)/.22, 0, 1)**.8+.42*np.clip(d/.55, 0, 1)*(.5+f)
    sand = np.clip((.10-d)/.10, 0, 1)[..., None]
    T = lin('#5f8a3c')*(.66+.6*f)[..., None]*(1-sand)+lin('#cbb68a')*sand
    G = G_(X, Y, H_-.12)
    G[d < -.12] = np.nan
    i, j = np.meshgrid(np.arange(149), np.arange(199), indexing='ij')
    idx = lambda a, b: a*200+b
    ok = (d[:-1, :-1] > -.12) & (d[1:, :-1] > -.12) & (d[:-1, 1:] > -.12) & (d[1:, 1:] > -.12)
    a, b, c_, e = idx(i, j)[ok], idx(i+1, j)[ok], idx(i+1, j+1)[ok], idx(i, j+1)[ok]
    V = np.nan_to_num(G).reshape(-1, 3)
    gx, gy = np.gradient(np.where(d > -.12, H_, 0), X[1, 0]-X[0, 0], Y[0, 1]-Y[0, 0])
    N_ = nrm(np.stack([-gx, -gy, np.ones_like(gx)], -1)).reshape(-1, 3)
    n.raw(V, N_, np.concatenate([np.stack([a, b, c_], 1), np.stack([a, c_, e], 1)]), np.clip(T, 0, 1).reshape(-1, 3), 'soil')
    for k in range(150):                                         # 우거진 나무
        u, v = r.uniform(-.9, 1.1), r.uniform(-1.5, 1.7)
        q = float(P.exterior.distance(Point(u, v)))
        if not P.contains(Point(u, v)) or q < .10:
            continue
        h = .30+.42*min(1, q/.55)*.9-.12
        w = r.uniform(.085, .15)
        c = ('#4a7434', '#5c8a3e', '#3f6a30', '#7a9a48')[int(r.integers(4))]
        n.ball((u, v, h+w*.6), (w, w, w*.85), mul(c, .7), 'leaf', 8)
        g = nrm(r.normal(0, 1, (26, 3))+(0, 0, .5))
        n.leaves(np.array((u, v, h+w*.6))+g*w*1.02, g, .06, np.clip(tone_((c, mul(c, 1.2)), 26, r), 0, 1), 'leaf', None, .6, wide=.7)
    put(n.bake(), x, y, z, 0, s)


def lightbeam(a, b, r0=.10, r1=.52):
    """등대에서 뻗는 불빛 줄기. 그림을 다 그린 뒤 비치는 빛으로 얹는다(real.rays)."""
    n = Net(3)
    a, b = np.array(a, float), np.array(b, float)
    e = nrm(np.cross(nrm(b-a), np.array(TOV, float)))
    V = np.array([a-e*r0, a+e*r0, b+e*r1, b-e*r1])
    n.raw(V, np.tile(np.array(TOV, float), (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), '#fff0b0', 'glow')
    ob = n.bake()
    ob['ray'] = 1


def prismlamp(x, y, z, s=1.0):
    """필라멘트가 빛나는 커다란 유리 전구와 프리즘. 빛이 무지개로 갈라진다."""
    n = Net(5)
    lathe_(n, [(.50, 0), (.56, .06), (.52, .30), (.46, .62)], '#8f9498', 'iron', seg=50, k=40, tint=lambda a, h: lin('#9aa0a2')*(.72+.42*np.abs(np.sin(h*26)))[..., None])
    lathe_(n, [(.44, .60), (.52, .82), (.86, 1.32), (1.06, 1.85), (1.02, 2.35), (.76, 2.78), (.36, 3.0), (.02, 3.06)], '#dfe4d8', 'glass', seg=64, k=60, tint=lambda a, h: lin('#e8dfae')*(1.02-.22*np.abs(h-1.9))[..., None])
    X_, Y_, T = XV, np.array(UPV, float), np.array(TOV, float)
    o = np.array((0, -.55, 1.72))
    P = [o+X_*(-.55+.11*i)+Y_*(.42+.16*(-1)**i) for i in range(11)]
    n.tube(np.array(P)+T*.62, .030, '#f0963c', 'glow', 7)
    for q in (-1, 1):
        n.tube(np.array([o+X_*q*.55+Y_*.40+T*.62, o+X_*q*.40-Y_*.10+T*.60, o+X_*q*.16-Y_*.70+T*.40]), .022, '#6f757a', 'iron', 6)
    n.box((1.72, -.72, .30), (.10, .34, .28), '#cfe0e4', 'glass', .06, .3)
    for i, c in enumerate(('#c83a3a', '#e0842c', '#e8c83c', '#4fa05a', '#3f7ab8', '#4a4a9a', '#8a5aa8')):
        a, b = np.array((1.78, -.75, .30)), np.array((3.0+.05*i, -2.55+.23*i, .06))
        n.tube(np.array([a, (a+b)/2+(0, 0, .02), b]), [.030, .062, .090], c, 'glow', 7)
    n.tube(np.array([(.75, -.55, 1.55), (1.20, -.64, .90), (1.66, -.72, .34)]), [.05, .045, .04], '#f4ecc8', 'glow', 8)
    put(n.bake(), x, y, z, 0, s)


def blossomtree(x, y, z, s=1.0, c=('#f0ede4', '#e4e4d8', '#f4f0e8'), h=4.2):
    """하얀 꽃이 눈처럼 덮인 이팝나무."""
    from craft import bigtree
    bigtree(x, y, z, h*s, c, 1.05, seed=5, trunk='#6a5040')


def fermentjars(x, y, z, s=1.0):
    """홍어를 삭히는 항아리와 짚."""
    from scenery import urns
    urns([(x-.45*s, y, z, s), (x+.42*s, y+.1, z, .92*s), (x, y-.5*s, z, .8*s)], 3)


def steelcoil(x, y, z, s=1.0, rz=0.0):
    """둥글게 만 철판."""
    n = Net(4)
    a = LIN(0, 2*pi, 81)
    for sg in (-1, 1):
        q = LIN(.24, .66, 34)
        n.grid(G_(np.outer(q, np.cos(a)), sg*.42+.010*np.sin(q*120)[:, None]*np.ones_like(a), .68+np.outer(q, np.sin(a))), shade('#a8b0b4', (.62+.42*np.abs(np.sin(q*74)))[:, None]*np.ones_like(a)), 'iron', flip=sg < 0)
    for r_, k in ((.66, 1), (.24, 0)):
        n.grid(G_(np.stack([r_*np.cos(a)]*2), np.array((-.42, .42))[:, None], np.stack([.68+r_*np.sin(a)]*2)), '#b8c0c4', 'iron', flip=bool(k))
    for h in (-.22, .22):
        n.tube(np.array([(.67*math.cos(t), h, .68+.67*math.sin(t)) for t in LIN(0, 2*pi, 49)]), .018, '#5f6468', 'iron', 5, cap=False)
    for u in (-.42, .42):
        n.box((u, 0, .06), (.07, .50, .06), '#7d5636', 'wood', .01)
    put(n.bake(), x, y, z, rz, s)


def mossrock(x, y, z, s=.3, c='#8f8a80', seed=3):
    """물가의 작은 바위."""
    n = Net(seed)
    a, b = LIN(0, 2*pi, 33), LIN(-pi/2, pi/2, 19)
    B_ = G_(np.outer(np.cos(b), np.cos(a)), np.outer(np.cos(b), np.sin(a)), np.sin(b)[:, None])
    f = fuzz(B_[..., 0]*2.4+seed, B_[..., 1]*2.4+B_[..., 2]*2, 1.6, 4, 4)
    f[:, -1] = f[:, 0]
    t = np.clip((B_[..., 2]-.25)*2+f-.5, 0, 1)[..., None]
    n.grid(B_*np.array((1.1, .85, .7))*s*(1+.34*(f-.5))[..., None]+(x, y, z+.22*s), np.clip(lin(c)*(.66+.55*f)[..., None]*(1-t)+lin('#6a8a44')*t*(.7+.5*f)[..., None], 0, 1), 'stone', flip=False)
    n.bake()


def handcart(x, y, z, s=1.0, rz=0.0):
    """나무 바퀴가 달린 수레."""
    n = Net(4)
    for i in range(5):
        n.box((0, -.42+.21*i, .62), (.95, .095, .030), mul('#8a6240', .9+.06*i), 'wood', .008)
    for q in (-1, 1):
        n.box((0, q*.52, .68), (.98, .035, .06), '#6a4a30', 'wood', .010)
        n.tube(np.array([(-.95, q*.42, .60), (-1.45, q*.36, .62), (-1.85, q*.34, .80)]), .036, '#6a4a30', 'wood', 8)
        o = np.array((.12, q*.62, .44))
        n.tube(np.array([o+(.42*math.cos(a), 0, .42*math.sin(a)) for a in LIN(0, 2*pi, 49)]), .046, '#5f4430', 'wood', 9, cap=False)
        n.tube(np.array([o+(.465*math.cos(a), 0, .465*math.sin(a)) for a in LIN(0, 2*pi, 49)]), .016, '#55595c', 'iron', 6, cap=False)
        for i in range(10):
            a = 2*pi*i/10
            n.rods([tuple(o)], [tuple(o+(.41*math.cos(a), 0, .41*math.sin(a)))], .020, '#7d5636', 'wood', 6)
        n.rods([tuple(o-(0, .06, 0))], [tuple(o+(0, .06, 0))], .085, '#5f4430', 'wood', 14)
    n.rods([(.12, -.66, .44)], [(.12, .66, .44)], .035, '#55595c', 'iron', 9)
    put(n.bake(), x, y, z, rz, s)


def ricebowl(x, y, z, s=1.0):
    """고봉으로 담은 쌀밥 한 그릇."""
    n = Net(4)
    r = n.r
    lathe_(n, [(.24, 0), (.27, .05), (.24, .08), (.52, .34), (.60, .56), (.62, .60), (.57, .58)], '#dcd8cc', 'glaze', seg=54, k=30)
    n.ball((0, 0, .55), (.55, .55, .50), '#e8e4d8', 'glaze', 24)
    for i in range(520):
        a, h = r.uniform(0, 2*pi), r.uniform(0, 1)
        q = math.sqrt(1-h*h)
        p = np.array((.555*q*math.cos(a), .555*q*math.sin(a), .55+.51*h))
        n.ball(tuple(p), (.030, .018, .016), tuple(np.clip(lin('#f0ede4')*r.uniform(.85, 1.1), 0, 1)), 'glaze', 5)
    put(n.bake(), x, y, z, 0, s)


from models3 import *                                            # 셋째 묶음
