"""장면 여러 곳에 쓰는 큰 모형. 실제 비율과 재질을 살린다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, limb, crown, ripe
from figures import bend, mul, mixt, cloth_, char
from goods import tame, window, UPV, TOV, facing, emblem, rocks

LIN = np.linspace
pi = math.pi


def masonry(a, h, w=.42, t=.24, c='#d8cfbe', seed=2, dark=.62):
    """돌 쌓은 벽의 빛깔. a는 벽을 따라, h는 높이."""
    r = np.floor(h/t)
    u = a/w+(r % 2)*.5+.18*np.sin(r*2.3+seed)
    k = np.floor(u)
    e = np.minimum(np.minimum(u-k, 1-(u-k))*w, np.minimum(h/t-r, 1-(h/t-r))*t)
    g = .80+.26*np.abs(np.sin(k*12.9+r*78.2+seed)*43758.5 % 1)
    q = np.clip(e/.020, 0, 1)
    return lin(c)*(g*(dark+(1-dark)*q)*(.92+.14*fuzz(a*2, h*2, 2.0, seed, 5)))[..., None]


def tower(n, x, y, z, r, h, c='#ded5c6', roof='#a8505c', rh=None, teeth=False, lights=2, flag=None, seg=49):
    """둥근 탑. 돌을 쌓은 몸, 불 켜진 창, 비늘 기와 고깔 지붕."""
    b = LIN(0, 2*pi, seg)
    v = LIN(0, 1, 26)
    R_ = r*(1.06-.10*v)[:, None]*np.ones_like(b)
    G = np.stack([x+R_*np.cos(b), y+R_*np.sin(b), z+h*v[:, None]*np.ones_like(b)], -1)
    n.grid(G, np.clip(masonry(b[None]*r*np.ones_like(v)[:, None], h*v[:, None]*np.ones_like(b), .36, .22, c), 0, 1), 'stone', flip=True)
    n.rods([(x, y, z+h-.14), (x, y, z+h-.02)], [(x, y, z+h-.02), (x, y, z+h+.06)], [r*1.02, r*1.16], mul(c, .92), 'stone', 32, r2=[r*1.16, r*1.16])
    if teeth or not roof:
        for i in range(11):
            a = 2*pi*i/11
            n.box((x+r*1.06*math.cos(a), y+r*1.06*math.sin(a), z+h+.15), (.075, .11, .10), mul(c, 1.02), 'stone', .012, rz=a)
    if roof:
        rh = rh or r*2.5
        q = LIN(0, 1, 44)
        W = (r*1.32*(1-q)**1.12+.015)[:, None]*np.ones_like(b)
        G = np.stack([x+W*np.cos(b), y+W*np.sin(b), z+h+.05+rh*q[:, None]*np.ones_like(b)-.05*r*np.sin(q*pi)[:, None]*0], -1)
        row = np.floor(q*rh/.115)
        m = np.maximum(7, np.round(2*pi*W/.15))
        f = np.abs(((b/(2*pi)*m+.5*(row[:, None] % 2)) % 1)-.5)*2
        s = (q*rh/.115) % 1
        k = (.70+.42*s)[:, None]*(1-.36*(f > .86))*(.86+.24*np.abs(np.sin(np.floor(b/(2*pi)*m)*7.1+row[:, None]*3.3)))
        n.grid(G, np.clip(lin(tame(roof, .86, .80))*k[..., None], 0, 1), 'tile', flip=True)
        n.rods([(x, y, z+h+rh)], [(x, y, z+h+rh+.24)], .020, '#c99a3e', 'gold', 7)
        n.ball((x, y, z+h+rh+.06), .055, '#c99a3e', 'gold', 10)
        if flag:
            U, V = np.meshgrid(LIN(0, 1, 13), LIN(-1, 1, 7), indexing='ij')
            n.grid(np.stack([x+.03+.42*U, y+.05*np.sin(U*7), z+h+rh+.40+.13*V*(1-U*.85)], -1), lin(cloth_(flag)), 'cloth', flip=True)
            n.rods([(x, y, z+h+rh)], [(x, y, z+h+rh+.56)], .014, '#8a7a5a', 'iron', 6)
    for i in range(lights):
        arched(n, x, y-r*1.02, z+h*(.80-.38*i), min(.12, r*.26), min(.21, h*.11))


def arched(n, x, y, z, w, h, lit=True, frame='#efe6d4'):
    """위가 둥근 창."""
    a = LIN(0, pi, 11)
    P = [(x-w, y-.012, z-h)]+[(x-w*math.cos(t), y-.012, z+h*.35+w*math.sin(t)) for t in a]+[(x+w, y-.012, z-h)]
    P = np.array(P)
    c = np.array((x, y-.012, z))
    V = np.concatenate([[c], P])
    F = [(0, i+1, i) for i in range(1, len(P))]+[(0, 1, len(P))]
    n.raw(V, np.broadcast_to((0, -1, 0), V.shape), F, lin('#ffd98a' if lit else '#4a6474'), 'glow' if lit else 'glass')
    n.tube(P+[0, -.012, 0], .020, frame, 'plaster', 6, cap=False)
    n.rods([(x, y-.026, z-h)], [(x, y-.026, z+h*.35+w)], .008, frame, 'plaster', 4)
    n.box((x, y-.03, z-h-.02), (w+.05, .045, .022), frame, 'plaster', .006)


def castle(x, y, z, s=1.0, rz=0.0, wall='#e2dacb', roofs=('#b85a68', '#5f7fa8'), flags_=('#d8403a', '#e8b43c')):
    """돌을 쌓아 올린 성. 고깔 지붕 탑 다섯과 불 켜진 창, 나무 성문이 있다."""
    n = Net(5)
    w, d, h = 1.35, .72, 1.35
    for q in (-1, 1):                                            # 바깥벽
        U, V = np.meshgrid(LIN(-1, 1, 60), LIN(0, 1, 30), indexing='ij')
        G = np.stack([w*U, np.full_like(U, q*d), h*V], -1)
        n.grid(G, np.clip(masonry(w*U+3, h*V, .36, .22, wall), 0, 1), 'stone', flip=q > 0)
        U, V = np.meshgrid(LIN(-1, 1, 30), LIN(0, 1, 30), indexing='ij')
        n.grid(np.stack([np.full_like(U, q*w), d*U, h*V], -1), np.clip(masonry(d*U+7, h*V, .36, .22, wall), 0, 1), 'stone', flip=q < 0)
    n.box((0, 0, h-.02), (w+.03, d+.03, .05), mul(wall, .94), 'stone', .01)
    for i in range(9):
        for q in (-1, 1):
            n.box((-w+.10+(2*w-.20)*i/8, q*(d-.05), h+.12), (.085, .075, .10), mul(wall, 1.02), 'stone', .012)
    n.box((0, .15, h+.50), (.78, .42, .52), mul(wall, .98), 'stone', .02)
    a, b, f = roofs[0], roofs[-1], flags_
    tower(n, -1.55, -.45, 0, .42, 1.95, wall, a, 1.05, lights=2, flag=f[0])
    tower(n, 1.55, -.45, 0, .42, 1.95, wall, a, 1.05, lights=2, flag=f[-1])
    tower(n, -.82, .42, 0, .36, 3.0, wall, b, 1.05, lights=1)
    tower(n, .82, .42, 0, .36, 3.0, wall, b, 1.05, lights=1)
    tower(n, 0, .55, 0, .50, 3.75, wall, a, 1.45, lights=1, flag=f[0])
    for i in (-1, 0, 1):
        arched(n, i*.46, -d-.0 if abs(i) else -.28, .96 if i else h+.52, .10, .19)
    P = [(-.30*math.cos(t), 0, .55+.30*math.sin(t)) for t in LIN(0, pi, 13)]   # 성문
    V = np.array([(0, -d-.02, .4)]+[(-.30, -d-.02, 0)]+[(p[0], -d-.02, p[2]) for p in P]+[(.30, -d-.02, 0)])
    n.raw(V, np.broadcast_to((0, -1, 0), V.shape), [(0, i+1, i) for i in range(1, len(V)-1)]+[(0, 1, len(V)-1)], lin('#6a4128'), 'wood')
    n.tube(np.array([(-.32, -d-.05, 0)]+[(p[0]*1.08, -d-.05, .55+(p[2]-.55)*1.08) for p in P]+[(.32, -d-.05, 0)]), .055, mul(wall, .86), 'stone', 7, cap=False)
    n.rods([(-.30, -d-.045, .22), (-.30, -d-.045, .52)], [(.30, -d-.045, .22), (.30, -d-.045, .52)], .014, '#3a3632', 'iron', 5)
    n.rods([(0, -d-.04, 0)], [(0, -d-.04, .84)], .010, '#2f2018', 'wood', 4)
    put(n.bake(), x, y, z, rz, s)
    r = random.Random(3)
    rocks([(x+s*2.35*math.cos(t), y-.1+s*1.25*math.sin(t), z-.06, r.uniform(.22, .40)*s) for t in LIN(pi*.95, 2.05*pi, 11)], 5, ('#b5aa98', '#a2978a', '#c6bba8'))


def sunny(x, y, z, r=1.0, c=('#ee7f1e', '#ffb93a')):
    """햇살을 두른 해. 보는 사람을 향해 떠 있다."""
    z = clay.sky(x, y, z, r*1.62)
    n = Net(3)
    o = np.array((x, y, z), float)
    X_, Y_, T = np.array((1., 0, 0)), np.array(UPV, float), np.array(TOV, float)
    for i in range(16):
        a = 2*pi*i/16
        L = r*(1.62 if i % 2 == 0 else 1.36)
        d = X_*math.cos(a)+Y_*math.sin(a)
        e = X_*-math.sin(a)+Y_*math.cos(a)
        k = r*(.150 if i % 2 == 0 else .110)
        V = np.array([o+d*r*1.06+e*k-T*.02, o+d*L, o+d*r*1.06-e*k-T*.02, o+d*r*1.10+T*.07])
        for f in ((0, 1, 3), (1, 2, 3)):
            m = np.cross(V[f[1]]-V[f[0]], V[f[2]]-V[f[0]])
            m = nrm(m if m @ T > 0 else -m)
            n.raw(V[list(f)], np.broadcast_to(m, (3, 3)), [[0, 1, 2]], lin(c[1]) if f[0] else lin(mixt(c[1], c[0], .5)), 'glow', part=n.p+1 if f[0] == 0 else n.p)
    n.bake(glaze('sunlight', .6, .1, 0, bump=0, glow=.55))['air'] = .4
    a, b = lin(c[0]), lin(c[1])
    f = lambda u, v: a+(b-a)*np.clip(.62+.42*v-.55*(u*u+v*v)+.16*(fuzz(u*1.5, v*1.5, 2.2, 5, 4)-.5), 0, 1)[..., None]
    facing(x, y, z, r, f, 'glow', .34, m=glaze('sunlight', .6, .1, 0, bump=0, glow=.55))


def sheaf(pts, seed=1):
    """세워 묶은 볏단. (x, y, z, 크기)"""
    for i, (x, y, z, s) in enumerate(pts):
        n = Net(seed+i)
        r = n.r
        m = 150
        a, q = r.uniform(0, 2*pi, m), np.sqrt(r.random(m))
        A = np.stack([.30*q*np.cos(a), .30*q*np.sin(a), r.uniform(0, .04, m)], 1)
        B = np.stack([.115*q*np.cos(a), .115*q*np.sin(a), np.full(m, .56)], 1)
        D_ = np.stack([.40*q*np.cos(a), .40*q*np.sin(a), .98-.22*q+r.uniform(-.05, .05, m)], 1)
        c = tone_(('#c9a24a', '#b88f3c', '#d9b861'), m, r)
        p = n.p+1
        for k in range(m):
            n.tube(np.array([A[k], B[k], D_[k]]), [.014, .012, .008], tuple(np.clip(c[k], 0, 1)), 'straw', 4, part=p)
        k = nrm(D_-B)
        n.leaves(D_+k*.02, k*.7+[0, 0, .1], .052, np.clip(tone_(('#d9a83a', '#c08a2c', '#e6c05a'), m, r), 0, 1), 'straw', p, .3, wide=.34, droop=.9)
        n.tube(np.array([(.15*math.cos(t), .15*math.sin(t), .55) for t in LIN(0, 2*pi, 17)]), .026, '#a47a34', 'straw', 6, cap=False)
        put(n.bake(), x, y, z, r.uniform(0, 3), s*1.05)


def paddy(z, cx, cy, w, d, ripe_=False, seed=1, gap=.24):
    """논. 줄 맞춰 심은 벼 포기와 낮은 논두렁."""
    from scenery import blades
    n = Net(seed)
    r = n.r
    h = z(cx, cy)
    n.box((cx, cy, h+.02), (w, d, .05), '#5f6a48' if not ripe_ else '#8a7440', 'soil', .03)
    c = ('#c99a34', '#dcb04a', '#b5872c') if ripe_ else ('#6f9a3c', '#86b048', '#5a8432')
    p = n.p+1
    for i in range(int(2*w/gap)):
        for j in range(int(2*d/gap)):
            x, y = cx-w+gap*(i+.5), cy-d+gap*(j+.5)
            blades(n, x, y, h+.05, 9, .34 if ripe_ else .27, .055, c, .017, .30, part=p)
    n.p = p
    n.bake()
    e = Net(seed+4)
    for a, b in (((-w, -d), (w, -d)), ((w, -d), (w, d)), ((w, d), (-w, d)), ((-w, d), (-w, -d))):
        P = np.array([(cx+a[0]+(b[0]-a[0])*t, cy+a[1]+(b[1]-a[1])*t, z(cx+a[0]+(b[0]-a[0])*t, cy+a[1]+(b[1]-a[1])*t)+.02) for t in LIN(0, 1, 14)])
        e.tube(P, .075, '#6f8a40', 'grass', 8)
    e.bake()


def scarecrow(x, y, z, s=1.0, rz=0.0, shirt='#b8453a', patch='#e0b04a'):
    """논을 지키는 허수아비. 짚으로 속을 채운 저고리와 밀짚모자."""
    n = Net(6)
    r = n.r
    n.rods([(0, .06, 0)], [(0, .06, 1.72)], .045, '#8a6238', 'wood', 9)
    n.rods([(-.92, .04, 1.18)], [(.92, .04, 1.20)], .032, '#8a6238', 'wood', 8)
    b, v = LIN(0, 2*pi, 41), LIN(0, 1, 24)
    w = np.interp(v, [0, .12, .5, .86, 1], [.36, .33, .26, .25, .10])
    f = 1+.10*np.sin(b*6+v[:, None]*3)*(1-v[:, None])
    G = np.stack([w[:, None]*f*np.cos(b), w[:, None]*f*.66*np.sin(b), .58+.74*v[:, None]*np.ones_like(b)+.03*np.sin(b*5)*(v[:, None] < .05)], -1)
    c = lin(cloth_(shirt))*(.84+.26*np.sin(b*6+v[:, None]*3))[..., None]
    ck = ((np.floor(b/(2*pi)*18) % 3 == 0) | (np.floor(v[:, None]*9) % 3 == 0))[..., None]
    n.grid(G, np.clip(np.where(ck, c*.62, c), 0, 1), 'cloth', flip=True)
    for q in (-1, 1):                                            # 축 늘어진 소매
        P = smooth([(q*.16, 0, 1.24), (q*.42, .0, 1.22), (q*.76, .0, 1.17)], 5)
        n.tube(P, LIN(.125, .150, len(P)), tuple(lin(cloth_(shirt))*.9), 'cloth', 14, bark=.05)
        m = 26
        a = r.uniform(0, 2*pi, m)
        A = np.stack([np.full(m, q*.74), .10*np.cos(a), 1.17+.10*np.sin(a)], 1)
        n.rods(A, A+np.stack([q*r.uniform(.12, .26, m), .10*np.cos(a), .10*np.sin(a)-.05], 1), .009, '#d2ac54', 'straw', 4, r2=.004)
    m = 40                                                       # 아래로 삐져나온 짚
    a = r.uniform(0, 2*pi, m)
    A = np.stack([.27*np.cos(a), .18*np.sin(a), np.full(m, .62)], 1)
    n.rods(A, A+np.stack([.05*np.cos(a), .05*np.sin(a), -r.uniform(.14, .28, m)], 1), .010, '#cfa64c', 'straw', 4, r2=.004)
    n.box((-.12, -.235, .84), (.075, .012, .075), patch, 'cloth', .004, rz=.1)
    n.ball((0, -.02, 1.56), (.215, .20, .235), '#d8c39a', 'cloth', 26)
    for q in (-1, 1):
        n.ball((q*.080, -.205, 1.60), (.024, .014, .030), '#2a2220', 'bead', 8)
    P = np.array([(-.085+.17*t, -.206-.012*math.sin(pi*t), 1.488-.030*math.sin(pi*t)) for t in LIN(0, 1, 9)])
    n.tube(P, .009, '#8a3a2c', 'cloth', 5)
    n.tube(np.array([(.21*math.cos(t), -.02+.19*math.sin(t), 1.345) for t in LIN(0, 2*pi, 25)]), .040, '#c8a040', 'cloth', 7, cap=False)
    q, t = LIN(0, 1, 26), LIN(0, 2*pi, 49)                       # 밀짚모자
    R_ = np.interp(q, [0, .34, .40, 1], [.02, .21, .235, .44])
    Z_ = np.interp(q, [0, .10, .34, .42, 1], [2.02, 2.015, 1.82, 1.785, 1.735])
    tip = lambda P: np.stack([P[..., 0], .06+(P[..., 1])*math.cos(.42)-(P[..., 2]-1.78)*math.sin(-.42)*1.0, 1.78+(P[..., 2]-1.78)*math.cos(.42)-P[..., 1]*math.sin(.42)], -1)   # 뒤로 젖혀 얼굴이 보인다
    G = tip(np.stack([R_[:, None]*np.cos(t), R_[:, None]*np.sin(t), Z_[:, None]+.018*np.sin(t*5)*(q[:, None] > .5)], -1))
    k = .78+.30*(np.abs((q*15) % 1-.5)*2)[:, None]*(.85+.2*np.sin(t*46))
    n.grid(G, np.clip(lin('#c9a24a')*k[..., None], 0, 1), 'straw', flip=False)
    n.grid(G-[0, 0, .015], np.clip(lin('#c9a24a')*k[..., None]*.6, 0, 1), 'straw', part=n.p, flip=True)
    n.tube(tip(np.array([(.24*math.cos(a), .24*math.sin(a), 1.80) for a in LIN(0, 2*pi, 33)])), .024, '#a8342c', 'cloth', 6, cap=False)
    put(n.bake(), x, y, z, rz, s*1.05)


def rhino(x, y, z, s=1.0, rz=0.0, c='#7a4f34', wool=True):
    """털코뿔이. 어깨가 높고 긴 뿔을 앞세웠다."""
    from fauna import standing, HOOF, squash
    E, K = C.ell, C.cap
    d = mul(c, .72)
    horns = [(bend([(0, -.265, -.02), (0, -.345, .10), (0, -.355, .26), (0, -.315, .40)], [.062, .050, .032, .008], 7), '#b9a98a', .010, 'glaze'), (bend([(0, -.110, .10), (0, -.140, .19), (0, -.130, .27)], [.044, .030, .008], 5), '#b9a98a', .010, 'glaze')]
    sp = dict(HOOF, c=c, belly=d, muz=mixt(c, '#a88a74', .35), hs=1.16, L=.50, body=(.39, .37, .36), w=.20, ky=.80, leg=(.150, .105, .088), neck=(.26, -.12, .30, .22), nk=.86, skull=(.150, .215, .150), muzzle=(.250, .130, .115), dip=.55, wet='#5a4238',
              nose='#3a2a26', ear=('side', .13), inear='#a88a74', er=.030, tail=('tuft', .42), tailc=d, add=horns, pitch=.62, foot='#4a3c34')
    X = [(squash(E((-.32, 0, 1.06), (.34, .30, .22)), .86), c, .22, 'fur')]
    r = random.Random(4)
    if wool:
        for i in range(110):                                      # 배와 목에 늘어진 긴 털
            u = r.uniform(-.66, .60)
            q = -1 if i % 4 else 1
            v = .30*math.sqrt(max(.1, 1-(u/.86)**2))
            h = r.uniform(.56, .80)
            X.append((bend([(u, q*v, h), (u+.02, q*(v+.045), h-.13), (u+.03, q*(v+.02), h-r.uniform(.19, .27))], [.034, .022, .004], 4), (c, d, mul(c, .86))[i % 3], .012, 'fur'))
    standing(sp, x, y, z, s*1.32, rz, .75, extra=X)


# ------------------------------------------------------------------ 돌거북 비석
def stele(x, y, z, s=1.0, rz=0.0, c='#c9bda9', body='#a8a492', cap=True, dark=False, ivy=False):
    """돌거북이 등에 진 비석. 등딱지에 육각 무늬, 몸돌에 새긴 글씨, 구름과 용을 새긴 머릿돌."""
    n = Net(6)
    a, b = LIN(0, pi/2, 30), LIN(0, 2*pi, 81)
    X, Y = 1.12*np.cos(a)[:, None]*np.cos(b), .92*np.cos(a)[:, None]*np.sin(b)
    q = .30                                                      # 육각 무늬
    hx, hy = X/q, Y/q
    best = np.full(X.shape, 9.0)
    sec = np.full(X.shape, 9.0)
    for i in range(-5, 6):
        for j in range(-5, 6):
            u, v = (i+.5*(j % 2))*1.0, j*.866
            e = np.hypot(hx-u, hy-v)
            sec = np.where(e < best, best, np.minimum(sec, e))
            best = np.minimum(best, e)
    line = np.clip((sec-best)/.17, 0, 1)
    Z = .34+.62*np.sin(a)[:, None]**.85+.055*line
    t = lin(body)*(.34+.66*line+.16*(fuzz(X*2, Y*2, 2.0, 5, 3)-.5))[..., None]
    n.grid(np.stack([X, Y, Z], -1), np.clip(t, 0, 1), 'granite', flip=False)
    n.tube(np.stack([1.13*np.cos(b), .93*np.sin(b), .34+0*b], 1), .075, mul(body, .9), 'granite', 9, cap=False)
    n.box((0, 0, .07), (1.32, 1.12, .09), mul(c, .82), 'granite', .03)
    n.box((0, .04, .99), (.60, .34, .10), mul(body, 1.05), 'granite', .03)
    k = '#3f434a' if dark else c
    w, h = .47, 1.12
    U, V = np.meshgrid(LIN(-1, 1, 81), LIN(0, 1, 161), indexing='ij')
    gx, gy = (U*w/.115) % 1, (V*2*h/.135) % 1
    cell = np.floor(U*w/.115)*7.3+np.floor(V*2*h/.135)*3.1
    ink = ((np.abs(gy-.32) < .07) & (np.abs(gx-.5) < .30) | (np.abs(gx-.5) < .07) & (np.abs(gy-.5) < .32) | (np.abs(gy-.68) < .07) & (np.abs(gx-.5) < .22+.1*np.sin(cell))) & (np.abs(U) < .80) & (V > .08) & (V < .92)
    col = np.where(ink[..., None], lin(k)*(1.9 if dark else .45), lin(k)*(.90+.18*fuzz(U*3, V*5, 2.0, 5, 4))[..., None])
    n.grid(np.stack([w*U, np.full_like(U, -.10), 1.05+2*h*V], -1), np.clip(col, 0, 1), 'granite', flip=False)
    n.box((0, .04, 1.05+h), (w, .13, h), mul(k, .95), 'granite', .015)
    if cap:
        top = 1.05+2*h
        n.box((0, .04, top+.07), (.60, .24, .08), mul(c, .92), 'granite', .03)
        n.box((0, .04, top+.34), (.56, .21, .24), c, 'granite', .09)
        for q_ in (-1, 1):                                       # 서로 엉킨 두 마리 용
            P = smooth([(q_*.60, -.14, top+.10), (q_*.62, -.20, top+.42), (q_*.36, -.24, top+.58), (q_*.10, -.23, top+.44), (q_*.20, -.22, top+.26), (q_*.40, -.21, top+.30)], 7)
            n.tube(P, LIN(.085, .035, len(P)), mul(c, 1.02), 'granite', 9)
            n.ball((q_*.55, -.26, top+.60), (.10, .11, .085), c, 'granite', 12)
        n.ball((0, -.22, top+.36), .085, '#c99a3e', 'gold', 12)
        n.ball((0, .02, top+.64), (.40, .18, .13), mul(c, .98), 'granite', 16)
    put(n.bake(), x, y, z, rz, s)
    E, K, R = C.ell, C.cap, C.rope                               # 머리와 발
    g = C(.05, .010, 4).of('granite')
    g.add(bend([(0, -.70, .42), (0, -1.05, .62), (0, -1.24, .92)], [.25, .20, .185], 6), body)
    g.add(E((0, -1.34, 1.06), (.215, .27, .19)), mul(body, 1.04), .06)
    g.add(E((0, -1.55, .99), (.150, .13, .11)), mul(body, 1.04), .05)
    for q_ in (-1, 1):
        g.add(E((q_*.115, -1.42, 1.19), (.075, .085, .050)), body, .03)
        g.add(E((q_*.19, -1.22, 1.16), (.030, .11, .075)), body, .02)
        for v in (-.62, .60):
            g.add(E((q_*.96, v, .20), (.27, .25, .15)), body, .05)
            for i in range(3):
                g.add(K((q_*(1.06+.05*i), v-.20+.10*i, .13), (q_*(1.18+.03*i), v-.25+.11*i, .09), .055, .035), mul(body, .92), .02)
        g.dab(E((q_*.120, -1.485, 1.12), (.040, .045, .040)), '#38342e', .006)
        g.dab(E((q_*.05, -1.67, 1.03), (.020, .03, .018)), '#38342e', .006)
    g.dab(R([(-.12, -1.62, .945), (0, -1.70, .925), (.12, -1.62, .945)], .014), '#4a453c', .006)
    g.add(K((0, .88, .36), (.05, 1.16, .22), .10, .03), body, .05)
    put(g.bake(.020, glaze('stone', .8, .1, .1, bump=.3)), x, y, z, rz, s)


# ------------------------------------------------------------------ 꽃과 나무
def rosearch(x, y, z, w=1.75, h=2.8, rows=(1.1, 0, -1.0), cols=('#d23a48', '#ef8fa6', '#f0cf6a', '#f6efe4'), seed=3):
    """장미 덩굴 터널. 쇠 아치를 잎과 꽃이 감싼다."""
    from scenery import blooms
    n = Net(seed)
    r = n.r
    for v in rows:
        A = [(x-w, y+v, z)]+[(x-w*math.cos(t), y+v, z+h-w+w*math.sin(t)) for t in LIN(0, pi, 21)]+[(x+w, y+v, z)]
        for q in (-.16, .16):
            n.tube(np.array(A)+[0, q, 0], .035, '#4a5a4a', 'iron', 7)
        P = np.array(A)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        m = 900
        t = r.uniform(0, L[-1], m)
        c = np.stack([np.interp(t, L, P[:, i]) for i in range(3)], 1)
        mid = np.array((x, y+v, z+h-w))
        o = c-mid
        o[:, 2] = np.maximum(o[:, 2], 0)
        o[:, 1] = 0
        o = nrm(o)
        th = r.uniform(0, 2*pi, m)
        d = o*np.cos(th)[:, None]+np.array((0, 1., 0))*np.sin(th)[:, None]
        R_ = r.uniform(.20, .36, m)
        k = d[:, 1] < .7
        n.leaves((c+d*R_[:, None])[k], d[k], .085, np.clip(tone_(ripe(('#4f8f42', '#5fa04c', '#3f7a38')), m, r)[k]*(.75+.35*np.clip(d[k][:, 2:3]+.3, 0, 1)), 0, 1), 'leaf', None, .5, wide=.6)
        for i in range(24):
            n.ball(c[i*30], (.20, .18, .20), '#2c4a28', 'leaf', 8)
        m = 46
        t = LIN(.02, .98, m)*L[-1]
        c = np.stack([np.interp(t, L, P[:, i]) for i in range(3)], 1)
        o = c-mid
        o[:, 2] = np.maximum(o[:, 2], 0)
        o[:, 1] = 0
        o = nrm(o)
        th = np.where(np.arange(m) % 2 == 0, -.35, -1.15)+r.uniform(-.3, .3, m)
        d = nrm(o*np.cos(th)[:, None]+np.array((0, 1., 0))*np.sin(th)[:, None])
        for i in range(m):
            rosehead(n, c[i]+d[i]*.36, d[i], r.uniform(.115, .155), cols[int(r.integers(len(cols)))])
    n.bake()


def rosehead(n, p, d, r, c):
    """겹꽃 한 송이. d를 향해 핀다."""
    d = nrm(np.array(d, float))
    u = nrm(np.cross(d, (.3, .2, 1.)))
    v = np.cross(d, u)
    q = lin(tame(c, .92, .92))
    pt = n.p+1
    for k, (R_, h, m, f) in enumerate(((1.0, .10, 6, .82), (.74, .34, 5, .98), (.48, .56, 4, 1.10))):
        for i in range(m):
            a = 2*pi*i/m+k*.6
            U, V = np.meshgrid(LIN(-1, 1, 5), LIN(0, 1, 5), indexing='ij')
            w = 1.25*pi/m*np.sin(np.clip(V*1.15+.12, 0, 1)*pi/2)
            an = a+U*w
            rr = r*R_*(.25+.75*V)
            G = p+(np.cos(an)*rr)[..., None]*u+(np.sin(an)*rr)[..., None]*v+(r*(h+.55*V**1.6-.28*V**4*(k == 0)))[..., None]*d
            n.grid(G, np.clip(q*(f*(.62+.42*V))[..., None], 0, 1), 'cloth', part=pt, flip=False)
    n.ball(p+d*r*.75, r*.24, tuple(q*.72), 'cloth', 8, part=pt)
    n.p = pt


def bigrose(x, y, z, s=1.0, c='#d23a48', stem=1.2, rz=0.0):
    """잎이 달린 커다란 장미 한 송이."""
    n = Net(4)
    P = smooth([(.10, .10, 0), (.02, .08, stem*.5), (0, 0, stem)], 7)
    n.tube(P, LIN(.085, .06, len(P)), '#4d7a3a', 'leaf', 10)
    for i, (t, q, L) in enumerate(((.38, -1, .78), (.62, 1, .70), (.80, -1, .46))):
        a = np.array(P[int(t*(len(P)-1))])
        U, V = np.meshgrid(LIN(-1, 1, 9), LIN(0, 1, 15), indexing='ij')
        w = .27*L*np.sin(np.clip(V, 0, 1)**.72*pi)*(1+.09*np.sin(V*60))
        G = np.stack([a[0]+q*L*V, a[1]-.10*V+w*U*.55, a[2]+.36*L*np.sin(V*pi*.72)-.10*V+w*U*.80-.10*np.abs(U)*w], -1)
        k = lin('#4f8a3c')*(.72+.34*(1-np.abs(U))+.18*(np.abs((V*9+np.abs(U)*2) % 1-.5) < .12))[..., None]
        n.grid(G, np.clip(k, 0, 1), 'leaf', flip=q > 0)
        n.grid(G-[0, 0, .01], np.clip(k*.6, 0, 1), 'leaf', part=n.p, flip=q < 0)
    q = lin(tame(c, .95, .95))
    for i in range(5):                                           # 꽃받침
        a = 2*pi*i/5
        n.tube(np.array([(0, 0, stem-.02), (.24*math.cos(a), .24*math.sin(a), stem+.02), (.44*math.cos(a), .42*math.sin(a), stem-.10)]), [.09, .06, .012], '#4d7a3a', 'leaf', 7)
    for k, (m, R0, R1, z0, z1, curl, f) in enumerate(((6, .30, .78, .02, .46, .16, .80), (6, .27, .64, .08, .66, .12, .92), (5, .22, .48, .16, .80, .08, 1.02), (4, .15, .32, .26, .86, .04, 1.10), (3, .07, .17, .34, .88, .0, 1.16))):
        for i in range(m):
            a = 2*pi*i/m+k*.55
            U, V = np.meshgrid(LIN(-1, 1, 15), LIN(0, 1, 15), indexing='ij')
            w = 1.30*pi/m*np.sin(np.clip(V*1.2+.10, 0, 1)*pi/2)*(1-.10*np.abs(U)**3*V)
            an = a+U*w
            rr = R0+(R1-R0)*np.sin(V*pi/2)+curl*np.clip(V-.72, 0, 1)*3.0*.5
            zz = stem+z0+(z1-z0)*V**1.15-curl*np.clip(V-.74, 0, 1)**1.5*4.5-.05*np.abs(U)**2*V
            G = np.stack([rr*np.cos(an), rr*np.sin(an)*.97, zz], -1)
            t = q*(f*(.58+.50*V)+.05*np.sin(U*9+i))[..., None]
            n.grid(G, np.clip(t, 0, 1), 'cloth', flip=False)
            n.grid(G+np.stack([.014*np.cos(an), .014*np.sin(an), 0*an], -1), np.clip(t*.86, 0, 1), 'cloth', part=n.p, flip=True)
    put(n.bake(), x, y, z, rz, s)


# ------------------------------------------------------------------ 새
def pheasant(x, y, z, s=1.0, rz=0.0, hen=False):
    """꿩. 장끼는 푸른 머리와 흰 목띠, 구릿빛 몸, 줄무늬 긴 꽁지를 가졌다."""
    from fauna import finish
    E, K = C.ell, C.cap
    f = 'cloth'
    b, d = ('#a8562a', '#7a3a1e') if not hen else ('#a5845c', '#7a5c3a')
    hd = '#1f4f48' if not hen else '#a08058'
    L = [(bend([(-.20, 0, .42), (.02, 0, .40), (.26, 0, .44)], [.150, .185, .110], 7), b, .02, f), (bend([(-.24, 0, .48), (-.34, 0, .66), (-.36, 0, .80)], [.120, .070, .056], 6), hd, .03, f), (E((-.385, 0, .845), (.078, .060, .062)), hd, .02, f), (K((-.45, 0, .84), (-.54, 0, .81), .024, .006), '#cfc6a8', .006, 'glaze')]
    if not hen:
        L += [(squash_((-.325, 0, .625), .078, .022), '#efe8da', .006, f)]+[(E((-.405, q*.050, .848), (.040, .018, .036)), '#b8281e', .006, 'skin') for q in (-1, 1)]
        L += [(K((-.35, q*.03, .89), (-.29, q*.05, .97), .016, .004), hd, .008, f) for q in (-1, 1)]
    for q in (-1, 1):
        for i in range(6):
            L.append((bend([(-.14+.05*i, q*(.160+.004*i), .50-.018*i), (.04+.05*i, q*.195, .450-.014*i), (.24+.035*i, q*(.130-.01*i), .460-.016*i)], [.044, .050, .010], 5), (d, '#c98a4a', '#5a7a6a' if not hen else d)[i % 3], .008, f))
        L += [(bend([(.02, q*.070, .27), (.05, q*.075, .14), (.02, q*.075, .025)], [.046, .017, .015], 5), '#a89a7a', .010, 'glaze')]+[(K((.02, q*.075, .015), (.02+u, q*.075+v, .008), .012, .006), '#a89a7a', .004, 'glaze') for u, v in ((-.09, 0), (-.07, .045), (-.07, -.045), (.05, 0))]
    n_ = 7 if not hen else 4
    LEN = 1.35 if not hen else .55
    for i in range(n_):
        t = (i-(n_-1)/2)*.030
        u = 1-abs(i-(n_-1)/2)/n_*1.1
        L.append((bend([(.26, t*.5, .48), (.26+LEN*.45*u, t*1.4, .56+.05*u), (.26+LEN*u, t*2.2, .52+.14*u)], [.040, .032, .008], 9), ('#c08a4c', '#a8703a')[i % 2], .006, f))
    D_ = []
    for q in (-1, 1):
        D_ += [(E((-.415, q*.066, .855), (.014, .010, .014)), '#d8a030', .002, 'bead'), (E((-.415, q*.069, .855), (.008, .009, .008)), '#0e0b0c', .001, 'bead')]

    def bars(v, tint, part):                                     # 꽁지의 검은 가로띠
        k = (v[:, 0] > .42) & (((v[:, 0]*9.5) % 1) < .30)
        w = (np.abs(v[:, 0]) < .34) & (v[:, 2] < .56) & (np.sin(v[:, 0]*46)*np.sin(v[:, 2]*46+v[:, 1]*30) > .55)
        tint = np.where(k[:, None], tint*.16, tint)
        return np.where(w[:, None], tint*.45, tint)
    return finish(L, D_, x, y, z, s*1.35, rz+.30, .0125, (bars,))


def squash_(c, R_, r):
    """목띠처럼 납작한 고리."""
    return C.hoop(c, R_, r)


def chick(x, y, z, s=1.0, rz=0.0, c='#e8c257', stripe=None):
    """병아리."""
    from fauna import finish
    E, K = C.ell, C.cap
    f = 'fur'
    L = [(E((.02, 0, .20), (.150, .125, .125)), c, .02, f), (E((-.105, 0, .345), (.088, .080, .080)), c, .05, f), (E((.155, 0, .245), (.055, .050, .035)), c, .04, f), (K((-.185, 0, .340), (-.235, 0, .325), .020, .005), '#d8842c', .004, 'glaze')]
    for q in (-1, 1):
        L += [(E((.03, q*.115, .215), (.080, .025, .055)), mul(c, .86), .015, f), (bend([(.02, q*.045, .10), (.03, q*.048, .05), (.02, q*.048, .012)], [.018, .010, .009], 4), '#d8842c', .006, 'glaze')]+[(K((.02, q*.048, .010), (.02+u, q*.048+v, .006), .008, .004), '#d8842c', .003, 'glaze') for u, v in ((-.055, 0), (-.042, .028), (-.042, -.028))]
    D_ = [(E((-.150, q*.062, .365), (.013, .012, .013)), '#15100f', .001, 'bead') for q in (-1, 1)]
    fx = ()
    if stripe:
        def bar(v, tint, part):
            k = np.clip((.030-np.abs(np.abs(v[:, 1])-.035))/.012, 0, 1)*(v[:, 2] > .25)
            return tint+(lin(stripe)-tint)*k[:, None]
        fx = (bar,)
    return finish(L, D_, x, y, z, s*1.9, rz+.3, .0100, fx)


def ostrich(x, y, z, s=1.0, rz=0.0, c='#2f2a2e'):
    """타조. 검은 몸깃과 흰 날개 끝, 분홍빛 긴 목과 다리."""
    from fauna import finish, squash
    E, K = C.ell, C.cap
    f, sk = 'cloth', '#c9987c'
    L = [(squash(E((.02, 0, 1.22), (.44, .36, .30)), .92), c, .03, f)]
    L += [(bend([(-.30, 0, 1.30), (-.46, -.02, 1.52), (-.44, -.03, 1.84), (-.47, -.05, 2.14)], [.135, .072, .052, .050], 9), sk, .05, 'skin'), (E((-.50, -.055, 2.20), (.090, .078, .070)), sk, .03, 'skin'), (squash(E((-.60, -.07, 2.175), (.070, .055, .024)), 1), '#b8785a', .015, 'glaze')]
    r = random.Random(3)
    for i in range(130):                                         # 겹겹이 늘어진 깃
        a, v = r.uniform(-pi, pi), r.uniform(-.55, 1.0)
        q = math.sqrt(1-v*v)
        p = np.array((.02+.44*q*math.cos(a), .335*q*math.sin(a), 1.22+.30*v))
        d = np.array((.16, .05*math.sin(a), -.10))
        w = p[0] > .20 and v < .45
        L.append((bend([tuple(p), tuple(p+d*.5+[0, .03*math.sin(a), .01]), tuple(p+d)], [.052, .046, .010], 4), ('#e8e2d6' if w else (c, mul(c, 1.8), mul(c, .7))[i % 3]), .008, f))
    for i in range(9):                                           # 북슬북슬한 흰 꽁지
        t = (i-4)*.05
        L.append((bend([(.38, t*.5, 1.28), (.54, t, 1.30-.02*abs(i-4)), (.62, t*1.4, 1.14)], [.065, .070, .020], 5), ('#e8e2d6', '#d8cfc0')[i % 2], .012, f))
    for q in (-1, 1):
        u = .10*q
        L += [(bend([(.02, q*.17, 1.06), (.04-u*.4, q*.18, .78)], [.150, .075], 5), sk, .05, 'skin'), (bend([(.04-u*.4, q*.18, .78), (.10+u, q*.18, .44), (.02+u, q*.18, .08)], [.070, .036, .032], 7), sk, .02, 'skin'), (K((.03+u, q*.18, .05), (-.16+u, q*.18, .02), .045, .024), '#a87a62', .015, 'glaze'), (K((.02+u, q*.18, .05), (-.08+u, q*.26, .02), .030, .014), '#a87a62', .010, 'glaze')]
    for i in range(7):
        a = -1.2+.4*i
        L.append((K((-.47+.04*math.sin(a), -.05, 2.25), (-.46+.07*math.sin(a), -.03+.03*math.cos(a), 2.36), .008, .003), c, .003, 'hair'))
    D_ = []
    for q in (-1, 1):
        D_ += [(E((-.535, -.06+q*.070, 2.225), (.020, .014, .021)), '#efe8da', .002, 'bead'), (E((-.540, -.06+q*.074, 2.225), (.015, .013, .017)), '#120d0c', .001, 'bead')]
    return finish(L, D_, x, y, z, s*1.22, rz, .0150)


def climber(x, y, z, s=1.0, c='#e8a03c', hat='#d8402f', rope=1.6):
    """바위에 매달려 오르는 사람."""
    char(x, y, z, s, pi, c, 'hard', hat, hands=((-.46, -.42, 1.62), (.52, -.40, 1.30)), pants='#4a5568', extra=[(C.cap((0, -.30, .90), (.05, -.26, .90+rope), .016), '#e8e2d4', .003, 'cloth'), (C.hoop((0, 0, .86), .215, .026), '#3a3f48', .006, 'cloth')])


# ------------------------------------------------------------------ 물가의 큰 시설
def rockdam(z, x0=-3.9, x1=3.9, y0=-1.9, y1=1.35, h=3.25, seed=4):
    """흙과 돌을 쌓은 댐. 비탈은 큰 돌로 덮이고 마루에는 길과 난간, 옆에는 물길 수문이 있다."""
    n = Net(seed)
    U, V = np.meshgrid(LIN(x0, x1, 120), LIN(0, 1, 70), indexing='ij')
    Y, Z = y0+(y1-y0)*V, .02+(h-.02)*V
    w = fuzz(U*1.3, V*4, 1.6, seed, 5)
    k = np.floor(U/.34+.5*(np.floor(V*13) % 2)+.3*np.sin(np.floor(V*13)*5.1))*3.7+np.floor(V*13)*11.3
    g = .78+.34*np.abs(np.sin(k)*43758.5 % 1)
    e = np.minimum(np.abs((U/.34+.5*(np.floor(V*13) % 2)+.3*np.sin(np.floor(V*13)*5.1)) % 1-.5), 9)
    f = np.abs((V*13) % 1-.5)
    q = np.clip((.5-np.maximum(e, f)*1.0)/.09, 0, 1)
    n.grid(np.stack([U, Y-.05*q-.03*w, Z+.07*q+.03*w], -1), np.clip(lin('#a99d8c')*(g*(.45+.55*q)*(.86+.28*w))[..., None], 0, 1), 'stone', flip=False)
    n.box(((x0+x1)/2, y1+.26, h-.02), ((x1-x0)/2, .30, .07), '#b9b2a4', 'pave', .02)
    for v in (y1-.01, y1+.52):
        n.box(((x0+x1)/2, v, h+.17), ((x1-x0)/2, .025, .030), '#e4ddcf', 'plaster', .008)
        X = np.arange(x0+.1, x1, .30)
        n.rods(np.stack([X, 0*X+v, 0*X+h+.02], 1), np.stack([X, 0*X+v, 0*X+h+.17], 1), .022, '#e4ddcf', 'plaster', 6)
    n.bake()


def spillway(x, y, z, h, w=1.35, n_=3, gate='#b8402f', d=1.0):
    """콘크리트 물길과 붉은 수문."""
    n = Net(3)
    c = '#cfc8ba'
    for i in range(n_+1):
        u = x-w/2+w*i/n_
        n.box((u, y+.10, z+h+.18), (.055, .40, .62), c, 'plaster', .02)
        V = LIN(0, 1, 14)
        for q in (-1, 1):
            G = np.stack([np.stack([np.full(14, u+q*.045), y-.28-d*V, z+h*(1-V)+a], 1) for a in (-.10, .26)])
            n.grid(G, lin(c)*np.ones((2, 14, 3)), 'plaster', flip=q > 0)
        G = np.stack([np.stack([np.full(14, u+q*.045), y-.28-d*V, z+h*(1-V)+.26], 1) for q in (-1, 1)])
        n.grid(G, lin(c)*1.05*np.ones((2, 14, 3)), 'plaster', flip=True)
    for i in range(n_):
        u = x-w/2+w*(i+.5)/n_
        n.box((u, y+.02, z+h+.42), (w/n_/2-.06, .05, .26), gate, 'iron', .01)
        n.rods([(u-w/n_/2+.07, y-.04, z+h+q) for q in (.28, .42, .56)], [(u+w/n_/2-.07, y-.04, z+h+q) for q in (.28, .42, .56)], .018, mul(gate, .7), 'iron', 5)
    n.box((x, y+.10, z+h+.88), (w/2+.14, .46, .10), '#dcd5c8', 'plaster', .02)
    n.box((x, y+.10, z+h+1.10), (w/2+.02, .30, .14), '#8fa0a8', 'plaster', .02)
    n.bake()


# ------------------------------------------------------------------ 바닷가와 하늘
def driedsquid(pts, seed=2):
    """줄에 널어 말리는 오징어. (x, y, z, 크기). z는 줄의 높이다."""
    n = Net(seed)
    r = n.r
    for i, (x, y, z, s) in enumerate(pts):
        c = lin(('#e3c4a0', '#d9b48c', '#ead0b0')[i % 3])
        a = r.uniform(-.10, .10)
        U, V = np.meshgrid(LIN(-1, 1, 11), LIN(0, 1, 15), indexing='ij')
        w = np.interp(V, [0, .10, .30, .34, .90, 1.0], [.02, .20, .28, .15, .165, .12])*s
        G = np.stack([x+U*w+a*V*.3, y-.03*np.cos(U*pi/2)*s+.012*np.sin(V*9), z-.05*s-.62*V*s], -1)
        k = c*(.86+.20*(1-np.abs(U))+.10*np.sin(V*30))[..., None]
        n.grid(G, np.clip(k, 0, 1), 'skin', flip=False)
        n.grid(G+[0, .02, 0], np.clip(k*.8, 0, 1), 'skin', part=n.p, flip=True)
        b = np.array((x+a*.3, y, z-.67*s))
        n.ball(b+[0, 0, -.02], (.085*s, .04*s, .075*s), tuple(c*.92), 'skin', 10)
        for j in range(7):
            u = (j-3)/3
            P = np.array([b+[u*.07*s, 0, -.05*s], b+[u*.11*s, -.02, -.22*s], b+[u*.16*s+.02*math.sin(j*2), .0, (-.40-.06*(j % 2))*s]])
            n.tube(P, [.018*s, .015*s, .006*s], tuple(np.clip(c*.94, 0, 1)), 'skin', 5, part=n.p+1 if j == 0 else n.p)
    n.bake()


def beam(a, b, r0=.10, r1=.46, c='#fff0b0'):
    """등대가 비추는 빛줄기. 뒤가 비쳐 보인다."""
    n = Net(3)
    a, b = np.array(a, float), np.array(b, float)
    d = nrm(b-a)
    u = nrm(np.cross(d, np.array(TOV, float)))
    v = np.cross(d, u)
    t, q = LIN(0, 1, 26), LIN(0, 2*pi, 25)
    R_ = (r0+(r1-r0)*t)[:, None]
    G = a+(b-a)*t[:, None, None]+(R_*np.cos(q))[..., None]*u+(R_*np.sin(q))[..., None]*v
    n.grid(G, lin(c)*np.ones((26, 25, 3)), 'snow', flip=True)
    ob = n.bake(glaze('mist', .9, .1, .0, bump=0, glow=.10))
    ob['air'] = .6


def foams(pts, seed=3):
    """바위에 부서지는 흰 물거품. (x, y, z, 반지름)"""
    n = Net(seed)
    for i, (x, y, z, R_) in enumerate(pts):
        q, a = LIN(0, 1, 9), LIN(0, 2*pi, 97)
        w = fuzz(np.cos(a)*2.2+i*3, np.sin(a)*2.2, 1.6, seed+i, 4)
        for k, (r0, wd, h) in enumerate(((1.0, .30, .055), (1.34, .10, .020))):
            r = R_*(r0+.22*(w-.5)+wd*(q[:, None]-.5)*(.45+1.2*w))
            Z = z+h*np.sin(q*pi)[:, None]*(.5+w)
            n.grid(np.stack([x+r*np.cos(a), y+r*.92*np.sin(a), Z], -1), '#f1f6f5', 'snow', flip=False)
        g = n.r
        m = 26
        t, e = g.uniform(0, 2*pi, m), g.uniform(.85, 1.25, m)*R_
        for j in range(m):
            n.ball((x+e[j]*math.cos(t[j]), y+.92*e[j]*math.sin(t[j]), z+g.uniform(.03, .13)), g.uniform(.022, .060), '#f7fbfa', 'snow', 7, part=n.p+1 if j == 0 else n.p)
    n.bake()


def bat(x, y, z, s=1.0, rz=0.0, c='#c98a2c'):
    """날개를 활짝 편 박쥐. 손가락뼈 사이로 얇은 막이 팽팽하다."""
    n = Net(4)
    X_, Y_, T = np.array((math.cos(rz), 0, 0))+np.array(UPV)*math.sin(rz), np.array(UPV)*math.cos(rz)-np.array((math.sin(rz), 0, 0)), np.array(TOV, float)
    P = lambda u, v, w=0.0: X_*u+Y_*v+T*w
    d = lin(tame(c, .9, .60))
    for q in (-1, 1):
        sh, wr = np.array((.10, .10)), np.array((.52, .40))
        tips = np.array([(1.18, .30), (1.02, -.14), (.66, -.30), (.20, -.26)])
        ribs = [np.stack([wr+(t-wr)*k+np.array((0, .05))*math.sin(k*pi) for k in LIN(0, 1, 9)]) for t in tips]
        for i in range(len(ribs)-1):                             # 막. 가장자리는 안으로 휜다
            a, b = ribs[i], ribs[i+1]
            K_ = LIN(0, 1, 9)
            G = np.stack([a+(b-a)*k for k in K_], 1)
            G = G+(np.array((wr+.0))-G)*(.24*np.sin(K_*pi)[None, :, None]*(LIN(0, 1, 9)**3)[:, None, None])
            W_ = -.05*np.sin(K_*pi)[None]*LIN(0, 1, 9)[:, None]
            g3 = np.array([[P(q*G[u, v, 0], G[u, v, 1], W_[u, v]) for v in range(9)] for u in range(9)])
            n.grid(g3, np.clip(d*(1+.25*(1-np.sin(K_*pi)))[None, :, None]*np.ones((9, 9, 3)), 0, 1), 'skin', flip=q > 0, part=n.p+1 if i == 0 else n.p)
        root = np.array([(.07, .16), (.09, .04), (.10, -.10), (.08, -.22)])
        a = np.stack([root[0]+(wr-root[0])*k for k in LIN(0, 1, 9)])
        b = np.stack([root[-1]+(tips[-1]-root[-1])*k for k in LIN(0, 1, 9)])
        c2 = np.stack([tips[-1]+(wr-tips[-1])*k for k in LIN(0, 1, 9)])
        G = np.stack([a+(np.stack([b[0]+(tips[-1]-b[0])*k for k in LIN(0, 1, 9)])-a)*k for k in LIN(0, 1, 9)], 1)
        g3 = np.array([[P(q*G[u, v, 0], G[u, v, 1], -.02) for v in range(9)] for u in range(9)])
        n.grid(g3, np.clip(d*.96*np.ones((9, 9, 3)), 0, 1), 'skin', flip=q > 0, part=n.p)
        for t in ribs:
            n.tube(np.array([P(q*e[0], e[1], .012) for e in t]), LIN(.017, .006, 9), tuple(np.clip(d*1.5, 0, 1)), 'skin', 5)
        n.tube(np.array([P(q*.06, .12, .02), P(q*.28, .20, .03), P(q*wr[0], wr[1], .02)]), [.045, .032, .024], tuple(np.clip(d*1.5, 0, 1)), 'fur', 7)
        n.tube(np.array([P(q*wr[0], wr[1], .02), P(q*(wr[0]+.02), wr[1]+.09, .03)]), [.014, .004], '#2a2220', 'glaze', 5)
        n.tube(np.array([P(q*.055, -.18, .02), P(q*.075, -.32, .03)]), [.022, .010], tuple(np.clip(d*1.4, 0, 1)), 'skin', 5)
    ob = n.bake()
    put(ob, x, y, z, 0, s)
    ob['air'] = 1.0
    E, K = C.ell, C.cap                                          # 털이 북슬한 몸과 얼굴
    g = C(.05, .010, 4).of('fur')
    e = lambda u, v, w=0.0: tuple(P(u, v, w))
    g.add(bend([e(0, -.18, .02), e(0, -.02, .05), e(0, .12, .05)], [.085, .125, .11], 6), c)
    g.add(E(e(0, .24, .08), (.105, .105, .100)), mul(c, 1.08), .04)
    g.add(E(e(0, .205, .17), (.045, .045, .038)), mul(c, .70), .02)
    for q in (-1, 1):
        g.of('skin').add(bend([e(q*.065, .31, .05), e(q*.105, .41, .04), e(q*.115, .48, .03)], [.042, .036, .006], 4), mul(c, .62), .015)
        g.of('bead').dab(E(e(q*.048, .262, .165), (.017, .017, .017)), '#120d0c', .002)
    o2 = g.bake(.0125, glaze('fur', .8, .1, .1, bump=.2))
    put(o2, x, y, z, 0, s)
    o2['air'] = 1.0


# ------------------------------------------------------------------ 사람과 이야기
def dokkaebi(x, y, z, s=1.0, rz=0.0, c='#5f86a0', hair='#a8341f', hands=((-.66, -.30, 1.05), (.66, -.24, 1.42)), club=True, pants='#c98a3a'):
    """뿔 달린 도깨비. 더벅머리에 호랑이 무늬 바지, 돌기 박힌 방망이를 들었다."""
    E, K = C.ell, C.cap
    X = []
    for q in (-1, 1):
        X.append((bend([(q*.13, -.10, 2.02), (q*.18, -.14, 2.20), (q*.17, -.17, 2.36)], [.070, .050, .010], 5), '#e2d2a8', .010, 'glaze'))
    r = random.Random(5)
    for i in range(30):
        a = 2*pi*i/30
        X.append((bend([(.20*math.cos(a), .02+.20*math.sin(a), 1.98), (.34*math.cos(a), .02+.32*math.sin(a), 2.02+r.uniform(-.02, .08)), (.42*math.cos(a), .02+.40*math.sin(a), 1.86+r.uniform(-.12, .10))], [.075, .050, .008], 4), (hair, mul(hair, .7))[i % 2], .012, 'hair'))
    if club:
        h = hands[1]
        A, B_ = (h[0]-.02, h[1]-.06, h[2]-.18), (h[0]+.16, h[1]-.10, h[2]+.95)
        X.append((bend([A, tuple((np.array(A)+B_)/2), B_], [.050, .095, .150], 7), '#7a5230', .006, 'wood'))
        for i in range(18):
            t = .42+.55*(i % 6)/5
            a = 2*pi*(i//6)/3+(i % 6)*1.1
            p = np.array(A)+(np.array(B_)-A)*t
            w = .055+.105*t
            X.append((K(tuple(p+[w*.8*math.cos(a), w*.8*math.sin(a), 0]), tuple(p+[w*1.55*math.cos(a), w*1.55*math.sin(a), .02]), .034, .008), '#c9ced2', .003, 'iron'))
    char(x, y, z, s, rz, c, None, hands=hands, pants=pants, hair=hair, extra=X, dabs=[(E((q*.12, -.18, .16+.13*k), (.055, .06, .022)), '#2a1c16', .008) for q in (-1, 1) for k in range(3)], belt='#6a4128')


def skater(x, y, z, s=1.0, c='#d8402f', rz=0.0, flip_=1):
    """두 팔을 저으며 얼음을 지치는 선수."""
    char(x, y, z+.06*s, s, rz, c, 'cap', mul(c, .8), hands=((-.72, -.34, 1.14), (.62, .18, .92)) if flip_ > 0 else ((-.62, .18, .92), (.72, -.34, 1.14)), pants=mul(c, .75))
    n = Net(3)
    for q in (-1, 1):
        n.box((q*.075, -.03, -.02), (.012, .15, .014), '#c4ccd2', 'iron', .003)
    n.tube(np.array([(-.5, .5, -.055), (0, .1, -.055), (.35, -.25, -.055)]), [.004, .010, .004], '#ffffff', 'snow', 4)
    put(n.bake(), x, y, z+.06*s, rz, s)


def board(x, y, z, w, h, draw, frame='#8a5a34', rz=0.0, legs=.0, bg='#f6f1e4', n_=300, thick=.05):
    """그림이나 글씨를 붙인 네모난 판. draw(붓, 너비, 높이)로 그린다. z는 판의 아래 높이."""
    from PIL import Image, ImageDraw
    W_, H_ = int(n_*w/max(w, h))*2, int(n_*h/max(w, h))*2
    im = Image.new('RGB', (W_, H_), bg)
    draw(ImageDraw.Draw(im), W_, H_)
    a = np.asarray(im.resize((W_//2, H_//2), Image.LANCZOS), np.float32)/255
    a = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
    n = Net(3)
    k = 110
    m = max(20, int(k*h/max(w, h)))
    k = max(20, int(k*w/max(w, h)))
    U, V = np.meshgrid(LIN(0, 1, k), LIN(0, 1, m), indexing='ij')
    col = a[np.clip(((1-V)*(a.shape[0]-1)).round().astype(int), 0, a.shape[0]-1), np.clip((U*(a.shape[1]-1)).round().astype(int), 0, a.shape[1]-1)]
    n.grid(np.stack([(U-.5)*w, np.full_like(U, -thick-.006), legs+V*h], -1), col, 'plaster', flip=False)
    n.box((0, 0, legs+h/2), (w/2, thick, h/2), bg, 'plaster', .01)
    if frame:
        t = .045
        for c_, s_ in (((0, -.01, legs-t*.4), (w/2+t, thick+.02, t)), ((0, -.01, legs+h+t*.4), (w/2+t, thick+.02, t)), ((-w/2-t*.4, -.01, legs+h/2), (t, thick+.02, h/2+t)), ((w/2+t*.4, -.01, legs+h/2), (t, thick+.02, h/2+t))):
            n.box(c_, s_, frame, 'wood', .012)
        if legs > .05:
            for q in (-1, 1):
                n.box((q*(w/2-.10), .02, legs/2), (.05, .05, legs/2), frame, 'wood', .012)
    put(n.bake(), x, y, z, rz, 1)


def ink(size, bold=True):
    from PIL import ImageFont
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc' % ('Bold' if bold else 'Regular'), int(size))


# ------------------------------------------------------------------ 지붕이 둥근 큰 집
def arena(x, y, z, w=1.8, d=1.2, h=1.5, roof='#e9edf0', wall='#8fb0c4', band='#3f74a8', rz=0.0):
    """둥근 지붕을 얹은 경기장. 지붕에는 골이 지고 벽은 유리다."""
    n = Net(4)
    b = LIN(0, 2*pi, 97)
    e = lambda t: np.sign(np.cos(t))*np.abs(np.cos(t))**.80, lambda t: np.sign(np.sin(t))*np.abs(np.sin(t))**.80
    cx, cy = e[0](b), e[1](b)
    v = LIN(0, 1, 9)
    G = np.stack([w*.92*np.outer(np.ones(9), cx), d*.92*np.outer(np.ones(9), cy), h*.46*np.outer(v, np.ones(97))], -1)
    k = np.where((((b/(2*pi)*44) % 1) < .14)[None, :, None], lin('#e6e2d8'), lin(wall)*(.55+.6*v[:, None, None]))
    n.grid(G, np.clip(k, 0, 1), 'glass', flip=True)
    n.tube(np.stack([w*.97*cx, d*.97*cy, 0*b+h*.47], 1), .055, band, 'glaze', 8, cap=False)
    q = LIN(0, 1, 34)
    R_ = 1.06*np.cos(q*pi/2)**.62
    Z = h*.48+h*.52*np.sin(q*pi/2)
    G = np.stack([w*R_[:, None]*cx, d*R_[:, None]*cy, Z[:, None]+.018*np.cos(b*36)*np.cos(q*pi/2)[:, None]], -1)
    t = lin(roof)*(.86+.12*(np.cos(b*36) > -.6))[None, :, None]*np.ones((34, 97, 1))
    n.grid(G, np.clip(t, 0, 1), 'glaze', flip=True)
    n.ball((0, 0, h+.02), (w*.10, d*.10, .05), band, 'glaze', 16)
    n.box((0, -d*.98, h*.16), (.34, .10, h*.16), '#e6e2d8', 'plaster', .02)
    n.box((0, -d*.98-.10, h*.13), (.24, .012, h*.13), '#5f7f92', 'glass', .004)
    n.box((0, -d*1.05, h*.35), (.44, .20, .03), band, 'glaze', .01)
    put(n.bake(), x, y, z, rz, 1)


def lngship(x, y, z=-.02, s=1.0, rz=.08, hull_='#b8402f'):
    """둥근 가스 탱크를 실은 배."""
    from goods import hull as HULL
    n = Net(5)
    HULL(n, 1.95, .52, .42, hull_, '#8f9a8c', .16, .80, 2.8, .16, '#e8e2d6', '#e8e2d6')
    for i in range(3):
        u = -.42+.72*i
        n.rods([(u, 0, .34)], [(u, 0, .54)], .345, '#d8d2c4', 'plaster', 30)
        a, b = LIN(0, pi/2, 18), LIN(0, 2*pi, 41)
        G = np.stack([u+.335*np.cos(a)[:, None]*np.cos(b), .335*np.cos(a)[:, None]*np.sin(b), .54+.335*np.sin(a)[:, None]*np.ones_like(b)], -1)
        n.grid(G, np.clip(lin('#eef0ee')*(1-.10*(np.abs((b/(2*pi)*12) % 1-.5) < .03))[None, :, None]*np.ones((18, 41, 3)), 0, 1), 'glaze', flip=False)
        n.rods([(u-.36, 0, .92)], [(u+.36, 0, .92)], .020, '#c9a23e', 'iron', 6)
    n.rods([(-.9, .12, .92)], [(1.45, .12, .92)], .018, '#c9a23e', 'iron', 6)
    n.box((-1.38, 0, .74), (.24, .40, .36), '#eeeae0', 'glaze', .02)
    n.box((-1.36, 0, 1.16), (.20, .48, .08), '#e6e2d8', 'glaze', .015)
    for i in range(6):
        n.box((-1.14, -.30+.12*i, .92), (.008, .04, .05), '#4f6a7c', 'glass', .002)
        n.box((-1.50+.055*i, -.402, .70), (.018, .006, .04), '#4f6a7c', 'glass', .001)
    for i in range(5):
        n.box((-1.52+.075*i, -.482, 1.17), (.026, .006, .04), '#4f6a7c', 'glass', .001)
    n.rods([(-1.46, 0, 1.24)], [(-1.46, 0, 1.60)], .10, '#3f74a8', 'glaze', 14, r2=.085)
    n.rods([(-1.28, 0, 1.24)], [(-1.28, 0, 1.78)], .016, '#d8d2c4', 'iron', 5)
    put(n.bake(), x, y, z, rz, s*1.12)


def tofu(x, y, z, s=1.0, rz=0.0):
    """나무 판에 갓 뒤집어 놓은 두부. 칼금이 나 있고 한 모는 썰어 놓았다."""
    n = Net(5)
    n.box((0, 0, .07), (1.28, .92, .07), '#a8713a', 'wood', .03)
    for q in (-1, 1):
        n.box((q*.98, 0, -.02), (.10, .80, .06), '#8a5a2c', 'wood', .02)
    r = n.r

    def cube(c, h, seed):
        for ax in range(3):
            for sg in (-1, 1):
                if ax == 2 and sg < 0:
                    continue
                u, v = [(1, 2), (0, 2), (0, 1)][ax]
                U, V = np.meshgrid(LIN(-1, 1, 26), LIN(-1, 1, 26), indexing='ij')
                P = np.zeros((26, 26, 3))
                P[..., ax] = sg
                P[..., u], P[..., v] = U, V
                L = np.linalg.norm(np.maximum(np.abs(P)-.88, 0), axis=-1, keepdims=True)
                P = np.where(L > .12, np.clip(P, -.88, .88)+np.sign(P)*np.maximum(np.abs(P)-.88, 0)*.12/np.maximum(L, 1e-6), P)
                w = fuzz(U*2.4+ax*3+seed, V*2.4+sg, 2.0, 5, 5)
                pit = np.clip(fuzz(U*7+seed, V*7+ax, 3.0, 9, 3)-.70, 0, 1)
                G = c+P*h
                G[..., ax] -= sg*(.022*pit+.010*w)
                n.grid(G, np.clip(lin('#efe6d2')*(.90+.12*w-1.1*pit)[..., None], 0, 1), 'plaster', part=n.p+1 if ax == 0 and sg < 0 else n.p, flip=(sg > 0) == (ax == 1))
    for i in range(3):
        for j in range(2):
            cube(np.array((-.62+.47*i, .30-.52*j, .14+.34)), np.array((.225, .25, .34)), i*3+j)
    cube(np.array((.80, .34, .14+.24)), np.array((.24, .22, .24)), 11)
    for k in range(4):                                           # 썬 조각
        n.box((.66+.10*k, -.38, .14+.20-.035*k), (.035, .24, .20), '#f0e8d6', 'plaster', .02, tilt=0)
    put(n.bake(), x, y, z, rz, s)


# ------------------------------------------------------------------ 벽돌 성당과 옛 서양식 건물
def brickskin(a, h, c='#a4553f', w=.17, t=.072, seed=2, mortar='#c4b3a0'):
    """벽돌 줄눈이 보이는 벽의 빛깔."""
    r = np.floor(h/t)
    u = a/w+.5*(r % 2)
    k = np.floor(u)
    e = np.minimum(np.minimum(u-k, 1-(u-k))*w, np.minimum(h/t-r, 1-(h/t-r))*t)
    v = np.abs(np.sin(k*12.9898+r*78.233+seed)*43758.5453) % 1
    g = lin(c)*(.72+.46*v)[..., None]*(.90+.20*fuzz(a*1.4, h*1.4, 1.6, seed, 4))[..., None]
    return np.where((e < .0065)[..., None], lin(mortar)*.72, g)


def brickbox(n, x, y, z, w, d, h, c='#a4553f', band='#d8cdbb', seed=2, cap=True):
    """벽돌로 쌓은 네모난 몸통. 위아래에 돌띠를 두른다."""
    for ax, sg in ((1, -1), (0, 1), (0, -1), (1, 1)):
        L = w if ax == 1 else d
        U, V = np.meshgrid(LIN(-L, L, max(24, int(L*70))), LIN(0, h, max(20, int(h*46))), indexing='ij')
        G = np.stack([x+U, np.full_like(U, y+sg*d), z+V], -1) if ax == 1 else np.stack([np.full_like(U, x+sg*w), y+U, z+V], -1)
        n.grid(G, np.clip(brickskin(U+3+ax*5, V, c, seed=seed+ax), 0, 1), 'plaster', flip=(sg > 0) == (ax == 1))
    n.box((x, y, z+.05), (w+.03, d+.03, .06), mul(band, .82), 'granite', .012)
    if cap:
        n.box((x, y, z+h), (w+.045, d+.045, .045), band, 'plaster', .012)


def drum(n, x, y, z, r, h, c='#a4553f', band='#d8cdbb', seed=2):
    """벽돌 원통."""
    b, v = LIN(0, 2*pi, 65), LIN(0, h, max(14, int(h*46)))
    U, V = np.meshgrid(b, v, indexing='ij')
    n.grid(np.stack([x+r*np.cos(U), y+r*np.sin(U), z+V], -1), np.clip(brickskin(U*r, V, c, seed=seed), 0, 1), 'plaster', flip=False)
    for q in (z, z+h):
        n.rods([(x, y, q-.03)], [(x, y, q+.04)], r+.045, band, 'plaster', 40)


def cupola(n, x, y, z, r, h, c='#6d837c', cross=True, ribs=8, bulge=1.06):
    """동판을 씌운 둥근 지붕과 십자가."""
    q, b = LIN(0, 1, 34), LIN(0, 2*pi, 73)
    w = r*np.where(q < .16, 1+(bulge-1)*np.sin(q/.16*pi/2), bulge*np.sqrt(np.clip(1-((q-.16)/.86)**2, 0, 1)))
    G = np.stack([x+w[:, None]*np.cos(b), y+w[:, None]*np.sin(b), z+h*q[:, None]*np.ones_like(b)], -1)
    k = .74+.30*fuzz(np.cos(b)*2*np.ones_like(q)[:, None], np.sin(b)*2+q[:, None]*3, 2, 4, 3)
    k = k*np.where(np.abs(((b/(2*pi)*ribs) % 1)-.5) > .465, .62, 1)
    n.grid(G, np.clip(lin(c)*k[..., None], 0, 1), 'bronze', flip=True)
    n.rods([(x, y, z+h*.97)], [(x, y, z+h*1.12)], r*.16, mul(c, .9), 'bronze', 14, r2=r*.12)
    if cross:
        s = max(.16, r*.42)
        n.ball((x, y, z+h*1.14), s*.20, '#c99a3e', 'gold', 10)
        n.box((x, y, z+h*1.14+s*.75), (s*.085, s*.085, s*.62), '#c99a3e', 'gold', .006)
        n.box((x, y, z+h*1.14+s*.98), (s*.40, s*.085, s*.085), '#c99a3e', 'gold', .006)


def spire(n, x, y, z, r, h, c='#4f5a62', cross=True, sides=8):
    """뾰족한 첨탑. 비늘처럼 슬레이트를 이었다."""
    b, q = LIN(0, 2*pi, 73), LIN(0, 1, 50)
    a = np.mod(b+pi/sides, 2*pi/sides)-pi/sides
    f = math.cos(pi/sides)/np.cos(a)
    w = (r*(1-q)**1.04+.012)[:, None]*f
    row = np.floor(q*h/.10)
    m = np.abs((b/(2*pi)*30+.5*(row[:, None] % 2)) % 1-.5)*2
    k = (.70+.40*((q*h/.10) % 1))[:, None]*(1-.30*(m > .86))
    n.grid(np.stack([x+w*np.cos(b), y+w*np.sin(b), z+h*q[:, None]*np.ones_like(b)], -1), np.clip(lin(c)*k[..., None], 0, 1), 'tile', flip=True)
    if cross:
        s = max(.18, r*.55)
        n.ball((x, y, z+h), s*.16, '#c99a3e', 'gold', 10)
        n.box((x, y, z+h+s*.62), (s*.075, s*.075, s*.60), '#c99a3e', 'gold', .006)
        n.box((x, y, z+h+s*.82), (s*.36, s*.075, s*.075), '#c99a3e', 'gold', .006)


def slate(n, x, y, z, w, d, h, c='#55606a', over=.14, axis='y', wall=None, seed=3):
    """슬레이트를 인 맞배지붕. axis는 용마루 방향."""
    a, b = (w, d) if axis == 'y' else (d, w)
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(-(b+over), b+over, 90), LIN(0, 1, 46), indexing='ij')
        S = math.hypot(a+over, h)
        row = np.floor(V*S/.12)
        k = (.72+.38*((V*S/.12) % 1))*(1-.32*(np.abs((U/.17+.5*(row % 2)) % 1-.5) > .43))*(.86+.24*np.abs(np.sin(np.floor(U/.17+.5*(row % 2))*7.7+row*3.1)))
        p = q*(a+over)*(1-V)
        Z = z+h*V-.06*(1-V)
        G = np.stack([x+p, y+U, Z], -1) if axis == 'y' else np.stack([x+U, y+p, Z], -1)
        n.grid(G, np.clip(lin(c)*k[..., None], 0, 1), 'tile', flip=(q > 0) != (axis == 'y'))
    e = b+over
    A, B = ((x, y-e, z+h), (x, y+e, z+h)) if axis == 'y' else ((x-e, y, z+h), (x+e, y, z+h))
    n.rods([A], [B], .045, mul(c, .8), 'tile', 10)
    if wall:                                                     # 박공벽
        for q in (-1, 1):
            T = [(x-a, y+q*b, z), (x+a, y+q*b, z), (x, y+q*b, z+h)] if axis == 'y' else [(x+q*b, y-a, z), (x+q*b, y+a, z), (x+q*b, y, z+h)]
            m = (0, q, 0) if axis == 'y' else (q, 0, 0)
            K = 14
            for i in range(K):
                t0, t1 = i/K, (i+1)/K
                L = lambda s_, t: np.array(T[0])*(1-t)*(1-s_)+np.array(T[1])*(1-t)*s_+np.array(T[2])*t
                n.raw([L(0, t0), L(1, t0), L(1, t1), L(0, t1)], np.broadcast_to(m, (4, 3)), [[0, 1, 2], [0, 2, 3]] if (q < 0) == (axis == 'y') else [[0, 2, 1], [0, 3, 2]], lin(wall)*(.86 if i % 2 else 1.0), 'plaster', part=n.p+1 if i == 0 else n.p)


def rosewindow(n, x, y, z, r, frame='#e2d8c6'):
    """색유리 둥근 창."""
    b = LIN(0, 2*pi, 25)
    cols = ('#c8503a', '#3f74a8', '#d8a83a', '#4f8f62', '#8a5a9a', '#3f8f9a')
    for i in range(12):
        a0, a1 = 2*pi*i/12, 2*pi*(i+1)/12
        for r0, r1, c in ((0, .42*r, cols[(i+1) % 6]), (.42*r, .92*r, cols[i % 6])):
            P = [(x+r_*math.cos(a), y-.012, z+r_*math.sin(a)) for r_, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
            n.raw(P, np.broadcast_to((0, -1, 0), (4, 3)), [[0, 1, 2], [0, 2, 3]], np.clip(lin(c)*1.5+.05, 0, 1), 'glow', part=n.p+1 if i == 0 and r0 == 0 else n.p)
    for r_, t in ((r, .045), (.44*r, .018)):
        n.tube(np.stack([x+r_*np.cos(b), y-.03+0*b, z+r_*np.sin(b)], 1), t, frame, 'plaster', 6, cap=False)
    for i in range(12):
        a = 2*pi*i/12
        n.rods([(x, y-.03, z)], [(x+r*math.cos(a), y-.03, z+r*math.sin(a))], .011, frame, 'plaster', 4)


def portal(n, x, y, z, w, h, frame='#e2d8c6', wood='#5f3a24'):
    """아치문. 겹겹의 테두리 안에 나무 문짝이 있다."""
    a = LIN(0, pi, 15)
    P = np.array([(x-w, y, z)]+[(x-w*math.cos(t), y, z+h-w+w*math.sin(t)) for t in a]+[(x+w, y, z)])
    V = np.concatenate([[(x, y, z+h*.5)], P])-[0, .010, 0]
    n.raw(V, np.broadcast_to((0, -1, 0), V.shape), [(0, i+1, i) for i in range(1, len(P))]+[(0, 1, len(P))], lin(wood), 'wood')
    for k, (g, t) in enumerate(((1.0, .040), (1.22, .045), (1.46, .035))):
        Q = np.array([(x-w*g, y, z)]+[(x-w*g*math.cos(t_), y, z+h-w+w*g*math.sin(t_)) for t_ in a]+[(x+w*g, y, z)])
        n.tube(Q-[0, .055-.015*k, 0], t, mul(frame, 1-.07*k), 'plaster', 7, cap=False)
    n.rods([(x, y-.022, z)], [(x, y-.022, z+h*.95)], .010, mul(wood, .5), 'wood', 4)
    for q in (-1, 1):
        for v in (.25, .55):
            n.rods([(x+q*w*.92, y-.024, z+h*v)], [(x+q*w*.30, y-.024, z+h*v)], .012, '#3a3632', 'iron', 4)


def cathedral(x, y, z, s=1.0, style='dome', brick='#a4553f', roof='#5f6d6c', copper='#6d837c', stone='#ddd2c0', depth=1.7):
    """붉은 벽돌 성당. dome은 둥근 동판 지붕, spire는 뾰족한 첨탑이다."""
    n = Net(6)
    w = .98
    brickbox(n, 0, depth*.55, 0, w, depth, 1.55, brick, stone, 3)                          # 신랑
    slate(n, 0, depth*.55, 1.58, w, depth, .92, roof, .12, 'y', brick)
    for q in (-1, 1):                                            # 옆 칸과 부벽
        brickbox(n, q*1.30, depth*.62, 0, .34, depth*.92, .92, brick, stone, 5+q)
        U, V = np.meshgrid(LIN(-depth*.95, depth*.95, 60), LIN(0, 1, 16), indexing='ij')
        k = (.74+.36*((V*4) % 1))*(1-.3*(np.abs((U/.17) % 1-.5) > .43))
        n.grid(np.stack([q*(1.70-.72*V), depth*.62+U, .94+.46*V], -1), np.clip(lin(roof)*k[..., None], 0, 1), 'tile', flip=q > 0)
        for i in range(4):
            v = depth*.62-depth*.72+depth*.48*i
            n.box((q*1.66, v, .46), (.05, .07, .46), mul(brick, .9), 'plaster', .01)
            if q > 0:
                window(n, 1.645, v+depth*.24, .50, .10, .20, '#6a8a9a', stone, 1, i % 2 == 0, True, 1)
    yf = depth*.55-depth
    brickbox(n, 0, yf-.10, 0, 1.02, .24, 1.95, brick, stone, 7)                            # 앞면
    T = np.array([(-1.02, yf-.34, 1.98), (1.02, yf-.34, 1.98), (0, yf-.34, 2.62)])
    n.raw(T, np.broadcast_to((0, -1, 0), (3, 3)), [[0, 1, 2]], lin(brick)*.92, 'plaster')
    portal(n, 0, yf-.36, .06, .25, .92, stone)
    for q in (-1, 1):
        portal(n, q*.66, yf-.36, .06, .15, .66, stone)
        arched(n, q*.66, yf-.35, 1.42, .11, .20, True, stone)
    n.box((0, yf-.62, .03), (.62, .24, .04), '#a89f94', 'granite', .01)
    if style == 'dome':
        brickbox(n, 0, yf+.02, 1.95, .52, .46, .90, brick, stone, 9)                        # 가운데 종탑
        rosewindow(n, 0, yf-.45, 2.42, .27, stone)
        drum(n, 0, yf+.02, 2.88, .46, .52, brick, stone, 4)
        for i in range(-2, 3):
            a = -pi/2+i*.52
            n.box((.47*math.cos(a), yf+.02+.47*math.sin(a), 3.14), (.055, .055, .15), '#4a6474', 'glass', .01, rz=a+pi/2)
        cupola(n, 0, yf+.02, 3.44, .52, .74, copper)
        for q in (-1, 1):
            drum(n, q*1.02, yf-.02, 0, .30, 2.30, brick, stone, 6+q)
            arched(n, q*1.02, yf-.335, 1.78, .08, .17, True, stone)
            arched(n, q*1.02, yf-.335, 1.05, .07, .15, False, stone)
            cupola(n, q*1.02, yf-.02, 2.34, .34, .50, copper)
    else:
        rosewindow(n, 0, yf-.36, 1.62, .27, stone)
        brickbox(n, 0, yf+.06, 1.95, .46, .42, 1.30, brick, stone, 9)
        for v in (2.34, 2.86):
            for q in (-.18, .18):
                arched(n, q, yf-.365, v, .085, .17, v > 2.5, stone)
        spire(n, 0, yf+.06, 3.28, .60, 1.75, roof)
        for q in (-1, 1):
            for v in (-1, 1):
                n.rods([(q*.44, yf+.06+v*.40, 3.24)], [(q*.44, yf+.06+v*.40, 3.62)], .07, stone, 'plaster', 6, r2=.01)
            brickbox(n, q*1.04, yf-.04, 0, .20, .30, 2.05, brick, stone, 6+q)
            spire(n, q*1.04, yf-.04, 2.08, .28, .82, roof, False)
    put(n.bake(), x, y, z, rz=0.0, s=s)


def belltower(x, y, z, s=1.0, h=2.6, brick='#a4553f', roof='#4f5a62', stone='#ddd2c0', style='spire'):
    """벽돌 종탑 하나."""
    n = Net(5)
    brickbox(n, 0, 0, 0, .50, .48, h, brick, stone, 3)
    portal(n, 0, -.50, .05, .20, .78, stone)
    n.box((0, 0, h*.52), (.54, .52, .035), stone, 'plaster', .01)
    for q in (-.19, .19):
        arched(n, q, -.49, h*.78, .10, .22, True, stone)
    if style == 'spire':
        spire(n, 0, 0, h+.04, .66, 1.45, roof)
    else:
        cupola(n, 0, 0, h+.04, .52, .72, '#6d837c')
    put(n.bake(), x, y, z, 0, s)


def customs(x, y, z, s=1.0, w=2.6, brick='#a34a38', roof='#4f5860', stone='#e4dac8', towers=3):
    """뾰족탑을 얹은 붉은 벽돌 관청."""
    n = Net(6)
    brickbox(n, 0, 0, 0, w, .80, 1.50, brick, stone, 3)
    slate(n, 0, 0, 1.52, w, .80, .80, roof, .12, 'x', brick)
    k = int(w/.42)
    for i in range(k):
        a = -w+.34+(2*w-.68)*i/(k-1)
        if abs(a) < .55:
            continue
        arched(n, a, -.815, .92, .14, .27, i % 3 == 0, stone)
        n.box((a, -.83, .30), (.15, .02, .10), stone, 'plaster', .006)
    brickbox(n, 0, -.34, 0, .52, .62, 1.78, brick, stone, 7)
    portal(n, 0, -.98, .05, .26, 1.0, stone)
    rosewindow(n, 0, -.975, 1.40, .17, stone)
    for i in range(towers):
        a = 0 if towers == 1 else -w*.62+w*1.24*i/(towers-1)
        big = i == towers//2
        y_, z_ = (-.34, 1.80) if big else (-.40, 1.52)
        r = .46 if big else .32
        if not big:
            brickbox(n, a, -.52, 1.30, .28, .28, .56, brick, stone, 9+i)
            arched(n, a, -.805, 1.60, .09, .15, True, stone)
            spire(n, a, -.52, 1.90, .42, .86, roof, False)
        else:
            brickbox(n, a, y_, z_, .40, .40, .48, brick, stone, 9+i)
            for q in (-.15, .15):
                arched(n, a+q, y_-.405, z_+.24, .07, .13, True, stone)
            spire(n, a, y_, z_+.52, .58, 1.20, roof, False)
        t = (1.90+.86, z_+.52+1.20)[big]
        n.rods([(a, -.52 if not big else y_, t-.05)], [(a, -.52 if not big else y_, t+.34)], .016, '#c99a3e', 'gold', 6)
        n.ball((a, -.52 if not big else y_, t+.05), .045, '#c99a3e', 'gold', 9)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 동물과 보물
def hippo(x, y, z, s=1.0, rz=0.0, c='#8a7478', wet=False):
    """물가에 배를 깐 하마."""
    from fauna import finish, squash
    E, K = C.ell, C.cap
    b = mixt(c, '#d8a8a0', .45)
    k = 'skin'
    L = [(squash(bend([(-.42, 0, .42), (0, 0, .46), (.42, 0, .42)], [.34, .42, .34], 8), .88), c, .03, k), (squash(E((0, 0, .24), (.62, .34, .20)), .9), b, .06, k)]
    for u in (-.40, .42):
        for q in (-1, 1):
            L.append((K((u, q*.24, .28), (u-.02, q*.26, .06), .125, .105), c, .05, k))
            L.append((E((u-.05, q*.26, .035), (.12, .10, .04)), mul(c, .8), .02, k))
    L += [(bend([(-.50, 0, .52), (-.78, -.05, .58), (-1.02, -.10, .52)], [.27, .22, .19], 7), c, .06, k), (squash(E((-1.12, -.12, .44), (.23, .235, .165)), .95), mixt(c, b, .5), .08, k)]
    for q in (-1, 1):
        L += [(E((-1.20, -.13+q*.105, .575), (.055, .045, .035)), mul(c, .92), .03, k), (E((-.80, -.06+q*.125, .775), (.060, .050, .050)), c, .03, k), (E((-.62, -.02+q*.155, .80), (.032, .050, .060)), b, .02, k)]
    L.append((bend([(.74, 0, .50), (.84, 0, .40), (.85, 0, .26)], [.045, .030, .016], 5), c, .03, k))
    D_ = []
    for q in (-1, 1):
        D_ += [(E((-.845, -.06+q*.160, .795), (.022, .018, .022)), '#120d0c', .002, 'bead'), (E((-1.245, -.13+q*.100, .590), (.022, .020, .014)), '#3a2628', .003, k)]
    return finish(L, D_, x, y, z, s*1.25, rz+.2, .0150)


def reliquary(x, y, z, s=1.0):
    """금으로 빚은 사리항아리. 연꽃잎과 넝쿨무늬를 새기고 옥구슬을 박았다."""
    n = Net(6)
    au, dk = '#cf9e36', '#8a6420'
    prof = [(0, .02), (0, .62), (.08, .66), (.14, .60), (.22, .46), (.34, .54), (.52, .86), (.78, 1.04), (1.02, 1.02), (1.22, .84), (1.36, .56), (1.44, .46), (1.52, .47), (1.56, .62), (1.62, .64), (1.72, .56), (1.90, .40), (2.02, .22), (2.10, .16), (2.20, .20), (2.32, .22), (2.44, .15), (2.56, .02)]
    P = np.array(smooth([(r, 0, h) for h, r in prof], 6))
    b = LIN(0, 2*pi, 121)
    H_, R_ = P[:, 2], np.maximum(P[:, 0], .005)
    pat = .5+.5*np.sin(b*9+6*np.sin(H_*7)[:, None])*np.sin(H_*22)[:, None]
    pet = np.abs(np.sin(b*6))
    low, top = (H_ > .34) & (H_ < .62), (H_ > 1.60) & (H_ < 1.96)
    bump = np.where(low[:, None] | top[:, None], .030*pet, .014*(pat > .62))*np.minimum(1, R_*2)[:, None]
    G = np.stack([(R_[:, None]+bump)*np.cos(b), (R_[:, None]+bump)*np.sin(b), H_[:, None]*np.ones_like(b)], -1)
    c = lin(dk)+(lin(au)-lin(dk))*np.clip(np.where(low[:, None] | top[:, None], .35+.75*pet, .30+.85*(pat > .55)), 0, 1)[..., None]
    n.grid(G, np.clip(c, 0, 1), 'gold', flip=False)
    for h, r, m in ((1.10, 1.02, 22), (.68, .97, 22)):
        for i in range(m):
            a = 2*pi*i/m
            n.ball((r*math.cos(a), r*math.sin(a), h), .045, ('#5f9a8a', '#e4dcc8')[i % 2], 'bead', 9, part=n.p+1 if i == 0 else n.p)
    n.rods([(0, 0, -.30), (0, 0, -.16)], [(0, 0, -.16), (0, 0, .0)], [1.06, .84], '#5a2f2a', 'wood', 48, r2=[1.02, .80])
    put(n.bake(), x, y, z+.30*s, 0, s)


def seawall(P, z=.02, w=.62, h=.62, seed=3):
    """바다를 가로지르는 둑길. 양옆은 큰 돌, 위는 찻길이다."""
    n = Net(seed)
    Q = np.array(smooth([(*p, 0) for p in P], 14))[:, :2]
    T = np.gradient(Q, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N_ = np.stack([-T[:, 1], T[:, 0]], 1)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    prof = [(-w-.62, -.12), (-w-.10, h*.86), (-w, h), (w, h), (w+.10, h*.86), (w+.62, -.12)]
    for i, (k, c) in enumerate((('stone', '#a39a8c'), ('plaster', '#d6cfc2'), ('pave', '#5f6068'), ('plaster', '#d6cfc2'), ('stone', '#a39a8c'))):
        (a, za), (b, zb) = prof[i], prof[i+1]
        V = LIN(0, 1, 16 if k == 'stone' else 5)
        G = np.stack([np.concatenate([Q+N_*(a+(b-a)*t), np.full((len(Q), 1), z+za+(zb-za)*t)], 1) for t in V], 1)
        if k == 'stone':
            S = math.hypot(b-a, zb-za)
            t = masonry(L[:, None]*np.ones(16), V[None]*S*np.ones((len(Q), 1)), .26, .20, c, seed+i, .45)
        else:
            t = lin(c)*np.ones((len(Q), len(V), 3))
        n.grid(G, np.clip(t, 0, 1), k, flip=False)
    for i in range(3, len(Q)-3, 6):
        n.tube(np.array([(*Q[i], z+h+.012), (*Q[i+2], z+h+.012)]), .018, '#e8d9a0', 'plaster', 4)
    for q in (-1, 1):
        E_ = np.concatenate([Q+N_*q*(w-.05), np.full((len(Q), 1), z+h+.17)], 1)
        n.tube(E_, .022, '#dfe2e0', 'iron', 6)
        for i in range(0, len(Q), 4):
            n.rods([(*E_[i][:2], z+h)], [tuple(E_[i])], .018, '#dfe2e0', 'iron', 5)
    n.bake()
    return lambda t: (*[float(np.interp(t*L[-1], L, Q[:, k])) for k in (0, 1)], z+h+.01, float(math.atan2(np.interp(t*L[-1], L, T[:, 1]), np.interp(t*L[-1], L, T[:, 0]))))


def portrait(p, W, H):
    """옥좌에 앉은 임금의 초상(푸른 곤룡포, 익선관)."""
    X, Y = lambda a: a*W, lambda b: b*H
    p.rectangle([0, 0, W, H], fill='#e6d6b4')
    p.rectangle([X(.05), Y(.03), X(.95), Y(.97)], outline='#b8923e', width=max(2, W//60))
    p.polygon([(X(.20), Y(.30)), (X(.80), Y(.30)), (X(.88), Y(.92)), (X(.12), Y(.92))], fill='#8f2f28')
    p.rectangle([X(.20), Y(.27), X(.80), Y(.31)], fill='#c99a3e')
    p.polygon([(X(.38), Y(.42)), (X(.62), Y(.42)), (X(.82), Y(.60)), (X(.86), Y(.90)), (X(.14), Y(.90)), (X(.18), Y(.60))], fill='#2f5f8f')
    for a in (.24, .33, .67, .76):
        p.line([(X(a), Y(.62)), (X(a+(.02 if a > .5 else -.02)), Y(.89))], fill='#234a72', width=max(2, W//90))
    p.ellipse([X(.40), Y(.50), X(.60), Y(.66)], fill='#d8a83e'); p.ellipse([X(.44), Y(.53), X(.56), Y(.63)], fill='#a8772a')
    p.rectangle([X(.30), Y(.665), X(.70), Y(.70)], fill='#8f2f28')
    p.polygon([(X(.44), Y(.385)), (X(.56), Y(.385)), (X(.60), Y(.44)), (X(.50), Y(.47)), (X(.40), Y(.44))], fill='#f1e7d2')
    p.ellipse([X(.405), Y(.225), X(.595), Y(.415)], fill='#dcb08a')
    p.pieslice([X(.385), Y(.175), X(.615), Y(.375)], 180, 360, fill='#231d20'); p.ellipse([X(.43), Y(.13), X(.57), Y(.27)], fill='#231d20')
    for q in (-1, 1):
        p.ellipse([X(.5+q*.10-.035), Y(.12), X(.5+q*.10+.035), Y(.22)], fill='#2f282a')
        p.line([(X(.5+q*.060), Y(.300)), (X(.5+q*.022), Y(.303))], fill='#2a1f1c', width=max(2, W//75))
        p.ellipse([X(.5+q*.042)-W/130, Y(.318)-W/130, X(.5+q*.042)+W/130, Y(.318)+W/130], fill='#1a1414')
    p.line([(X(.5), Y(.32)), (X(.495), Y(.355))], fill='#a87a5a', width=max(1, W//140))
    p.polygon([(X(.452), Y(.372)), (X(.548), Y(.372)), (X(.52), Y(.425)), (X(.50), Y(.465)), (X(.48), Y(.425))], fill='#3a3030')
    p.line([(X(.478), Y(.378)), (X(.522), Y(.378))], fill='#a8483a', width=max(2, W//110))


# ------------------------------------------------------------------ 자세와 작은 것들
def pose(fn, x, y, z, rx=0.0, ry=0.0, rz=0.0, s=1.0, c=(0, 0, 0)):
    """fn이 빚은 것을 통째로 눕히거나 기울여 (x, y, z)에 둔다. c는 돌리는 축의 자리다."""
    import bpy
    old = {o.name for o in bpy.data.objects}
    fn()
    bpy.context.view_layer.update()
    M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Scale(s, 4) @ Matrix.Translation((-c[0], -c[1], -c[2]))
    for o in [o for o in bpy.data.objects if o.name not in old and o.parent is None]:
        o.rotation_mode = 'QUATERNION'
        W = M_ @ o.matrix_world
        o.location, o.rotation_quaternion, o.scale = W.to_translation(), W.to_quaternion(), W.to_scale()


def turbine(x, y, z, h=3.0, a=.3, s=1.0):
    """바람개비 발전기. 날개는 보는 사람을 향한다."""
    n = Net(3)
    n.rods([(0, 0, -.1)], [(0, 0, h)], .11, '#eceeec', 'glaze', 20, r2=.055)
    n.rods([(0, 0, -.02)], [(0, 0, .07)], .24, '#b8b0a2', 'granite', 20)
    n.box((0, .10, h+.05), (.075, .20, .075), '#e4e8e8', 'glaze', .03)
    X_, Y_, T = np.array((1., 0, 0)), np.array(UPV, float), np.array(TOV, float)
    o = np.array((0, 0, h+.05))+T*.20
    n.ball(tuple(o), .085, '#e4e8e8', 'glaze', 14)
    L = h*.52
    for k in range(3):
        t = a+2*pi*k/3
        d, e = X_*math.cos(t)+Y_*math.sin(t), -X_*math.sin(t)+Y_*math.cos(t)
        q = LIN(0, 1, 18)
        w = np.interp(q, [0, .10, .24, 1], [.035, .050, .095, .018])*h/3
        G = np.stack([o+d*(L*q)[:, None]+e*(w*u)[:, None]+T*(.02*(1-abs(u)))+0 for u in (-.35, 0, .65)], 1)
        n.grid(G, '#f2f4f2', 'glaze', flip=False)
        n.grid(G-T*.012, '#d4d8d8', 'glaze', part=n.p, flip=True)
    put(n.bake(), x, y, z, 0, s)


def gemstone(x, y, z, s=1.0, c='#cfe4f2', rz=.2, tilt_=0.0):
    """깎은 보석. 면마다 빛을 달리 받는다."""
    n = Net(5)
    r = n.r
    m = 8
    q = lin(c)
    P = lambda R_, h, o: [np.array((R_*math.cos(2*pi*(i+o)/m), R_*math.sin(2*pi*(i+o)/m), h)) for i in range(m)]
    T_, C1, G_, B_ = P(.56, 1.62, 0), P(.82, 1.42, .5), P(1.0, 1.18, 0), np.array((0, 0, .02))
    M1 = P(.52, .56, .5)
    F = [[(0, 0, 1.63), T_[i], T_[(i+1) % m]] for i in range(m)]
    for i in range(m):
        j = (i+1) % m
        F += [[T_[i], C1[i], T_[j]], [T_[i], G_[i], C1[i]], [T_[j], C1[i], G_[j]], [C1[i], G_[i], G_[j]], [G_[i], M1[i], G_[j]], [G_[i], M1[i-1], M1[i]], [M1[i-1], B_, M1[i]]]
    for k, f in enumerate(F):
        V = np.array(f, float)
        o = np.cross(V[1]-V[0], V[2]-V[0])
        mid = V.mean(0)-np.array((0, 0, 1.0))
        o = nrm(o if o @ mid > 0 else -o)
        g = r.uniform(.42, 1.0) if k >= m else .86
        t = np.clip(q*(.45+.85*g)+(.30*(g > .86)), 0, 1)
        n.raw(V, np.broadcast_to(o, (3, 3)), [[0, 1, 2]], t, 'glass', part=n.p+1 if k in (0, m) else n.p)
    ob = n.bake()
    ob.rotation_euler = (tilt_, 0, rz)
    ob.location, ob.scale = (x, y, z), (s, s, s)


def bus(x, y, z, s=1.0, rz=0.0, c='#c8503a', c2='#efe9dc'):
    """둥글둥글한 시내버스."""
    n = Net(4)
    n.box((0, 0, .46), (1.02, .34, .34), c, 'glaze', .07)
    n.box((0, 0, .58), (1.026, .346, .15), '#46606e', 'glass', .05)
    n.box((0, 0, .83), (.98, .32, .045), c2, 'glaze', .03)
    n.box((0, 0, .26), (1.03, .348, .05), c2, 'glaze', .02)
    for i in range(6):
        n.box((-.80+.30*i, -.348, .58), (.018, .012, .15), c, 'glaze', .004)
    n.box((.74, -.352, .47), (.12, .010, .27), '#5f7f8e', 'glass', .006)
    for u in (-.62, .58):
        for v in (-.31, .31):
            n.rods([(u, v-.055, .16)], [(u, v+.055, .16)], .155, '#2a2a2c', 'glaze', 22)
            n.rods([(u, v-.062 if v < 0 else v+.05, .16)], [(u, v-.05 if v < 0 else v+.062, .16)], .075, '#b9bfc2', 'iron', 16)
    for v in (-.22, .22):
        n.ball((1.02, v, .36), (.03, .06, .05), '#fff2c0', 'glow', 10)
    put(n.bake(), x, y, z, rz, s)


def petrify(fn, c='#b8b0a0', kind='stone', keep=.62):
    """fn이 빚은 사람이나 동물을 통째로 돌이나 청동 조각상으로 바꾼다."""
    import bpy
    old = {o.name for o in bpy.data.objects}
    fn()
    k = lin(c)
    for o in [o for o in bpy.data.objects if o.name not in old and o.type == 'MESH' and len(o.data.vertices) > 8]:
        m = len(o.data.vertices)
        a = o.data.attributes.get('tint')
        if a is None:
            continue
        t = np.empty(m*4, np.float32)
        a.data.foreach_get('color', t)
        t = t.reshape(-1, 4)
        y = (t[:, :3] @ np.array((.30, .59, .11), np.float32))**.45
        y = y/max(1e-4, float(np.percentile(y, 70)))
        t[:, :3] = np.clip(k*((1-keep)+keep*np.clip(y, .25, 1.35))[:, None], 0, 1)
        a.data.foreach_set('color', t.ravel())
        b = o.data.attributes.get('kind')
        if b is None:
            b = o.data.attributes.new('kind', 'INT', 'POINT')
        b.data.foreach_set('value', np.full(m, clay.KINDS.index(kind), np.int32))


def ghostkid(x, y, z, s=1.0, rz=0.0, c='#eeeae0', wave=0):
    """흰 홑이불을 뒤집어쓴 꼬마 귀신. 눈구멍만 뚫려 있고 발이 보인다."""
    n = Net(5)
    b, v = LIN(0, 2*pi, 121), LIN(0, 1, 50)
    w = np.interp(v, [0, .30, .62, .74, .86, .95, 1], [.62, .50, .40, .30, .29, .19, .02])
    fold = 1+(.10*np.sin(b*9+1.3*np.sin(b*2))+.05*np.sin(b*17+2))*np.interp(v, [0, .5, .75, 1], [1.0, .55, .08, 0])[:, None]
    H_ = 1.42*v[:, None]*np.ones_like(b)+.10+.07*np.sin(b*4.5)*(1-v[:, None])**3
    arm = .30*np.exp(-((v[:, None]-.60)/.075)**2)*(np.exp(-((b-.25)/.34)**2)+np.exp(-((b-(pi-.25))/.34)**2)+np.exp(-((b-.25-2*pi)/.34)**2))
    R_ = w[:, None]*fold+arm
    G = np.stack([R_*np.cos(b), R_*np.sin(b)*.86-.12*arm, H_+(.16 if wave else .02)*arm*3*(np.cos(b) > 0)], -1)
    t = lin(c)*(.88+.16*np.sin(b*9+1.3*np.sin(b*2))*np.interp(v, [0, .5, .8, 1], [1, .6, .1, 0])[:, None])[..., None]
    n.grid(G, np.clip(t, 0, 1), 'cloth', flip=True)
    for q in (-1, 1):                                            # 눈구멍
        n.ball((q*.095, -.232, 1.265), (.050, .022, .062), '#2a2422', 'cloth', 14)
        n.ball((q*.16, -.12, .06), (.10, .15, .06), '#5a3a2a', 'cloth', 12)
        n.rods([(q*.16, -.04, .06)], [(q*.16, -.02, .26)], .055, '#d8b090', 'skin', 9)
    P = np.array([(-.06, -.250, 1.150), (0, -.262, 1.132), (.06, -.250, 1.150)])
    n.tube(P, .010, '#2a2422', 'cloth', 5)
    put(n.bake(), x, y, z, rz, s)


def sacks(x, y, z, rows=(4, 3, 2), s=1.0, seed=2):
    """차곡차곡 쌓은 쌀가마니. 새끼줄로 동여맨 짚섬이다."""
    n = Net(seed)
    r = n.r
    for k, m in enumerate(rows):
        for i in range(m):
            cx, h = (i-(m-1)/2)*.60, .27+.47*k
            a, v = LIN(0, 2*pi, 45), LIN(-1, 1, 30)
            R_ = .285*(1-.10*np.abs(v)**6)*(1-.05*np.cos(v*pi*3))
            U, V = np.meshgrid(v, a, indexing='ij')
            jx = r.uniform(-.02, .02)
            G = np.stack([cx+jx+R_[:, None]*np.cos(a), .52*U, h+R_[:, None]*np.sin(a)*.92], -1)
            t = lin('#c8a45a')*(.72+.42*np.abs(np.sin(V*38+np.sin(U*9)*1.5)))[..., None]*(.86+.24*fuzz(U*3+i, V*2+k, 2, seed, 4))[..., None]
            n.grid(G, np.clip(t, 0, 1), 'straw', flip=False, part=n.p+1)
            for q in (-1, 1):                                    # 둥근 마구리
                e, b2 = LIN(0, 1, 9), LIN(0, 2*pi, 45)
                D_ = np.stack([cx+jx+.265*np.outer(e, np.cos(b2)), np.full((9, 45), q*(.52))-q*0+q*.03*(1-e[:, None]**2), h+.265*np.outer(e, np.sin(b2))*.92], -1)
                n.grid(D_, np.clip(lin('#b8924a')*(.70+.4*np.abs(np.sin(b2*12+e[:, None]*8)))[..., None], 0, 1), 'straw', part=n.p, flip=q > 0)
            for q in (-.34, 0, .34):
                n.tube(np.array([(cx+jx+.300*math.cos(t_), q, h+.278*math.sin(t_)) for t_ in LIN(0, 2*pi, 33)]), .020, '#8a6a34', 'straw', 6, cap=False)
    put(n.bake(), x, y, z, 0, s*1.25)


def arbor(z, x0, x1, ys, h=2.7, bunch=((-3.1, 0), (-2.2, 0), (2.2, 0), (3.1, 0)), leaf=('#5f9a42', '#77ad52', '#4d8638'), berry='#5a3a78', seed=4):
    """포도 덩굴 시렁. 잎이 덮인 나무 틀 아래로 포도송이가 늘어진다."""
    n = Net(seed)
    r = n.r
    X = LIN(x0, x1, 4)
    for x in X:
        for y in ys:
            n.rods([(x, y, z(x, y)-.05)], [(x, y, z(x, y)+h)], .085, '#7d5636', 'wood', 9)
    for y in ys:
        n.rods([(x0-.3, y, h+z(0, y))], [(x1+.3, y, h+z(0, y))], .070, '#8a6240', 'wood', 9)
    for x in LIN(x0-.1, x1+.1, 9):
        n.rods([(x, ys[0]+.25, h+z(0, ys[0])+.09)], [(x, ys[-1]-.25, h+z(0, ys[-1])+.09)], .042, '#8a6240', 'wood', 7)
    m = 1500
    P = np.stack([r.uniform(x0-.4, x1+.4, m), r.uniform(min(ys)-.30, max(ys)+.35, m), np.zeros(m)], 1)
    w = fuzz(P[:, 0]*1.3, P[:, 1]*1.3, 1.6, seed, 4)
    P = P[w > .36]
    w = w[w > .36]
    P[:, 2] = z(0, ys[0])+h+.14+.22*(w-.36)*2+r.uniform(-.05, .10, len(P))
    d = nrm(np.stack([r.normal(0, .5, len(P)), r.normal(-.35, .4, len(P)), np.full(len(P), 1.)], 1))
    n.leaves(P, d, .125, np.clip(tone_(ripe(leaf), len(P), r), 0, 1), 'leaf', None, .45, wide=.80)
    for i in range(40):
        a, y = r.uniform(x0-.2, x1+.2), min(ys)-.05
        n.tube(np.array([(a, y-.05, h+z(0, y)+.10), (a+r.uniform(-.1, .1), y-.16, h+z(0, y)-.12), (a+r.uniform(-.15, .15), y-.12, h+z(0, y)-r.uniform(.25, .55))]), [.016, .012, .006], '#6a8a3c', 'leaf', 4)
    for i, (a, dy) in enumerate(bunch):
        grapes(n, a, min(ys)-.14+dy, h+z(0, min(ys))-.10, .34, berry, 5)
    n.bake()


def grapes(n, x, y, z, s, c='#5a3a78', rows=6):
    """포도송이. (x, y, z)는 꼭지 자리."""
    r = n.r
    for k in range(rows):
        t = k/(rows-1)
        R_ = s*np.interp(t, [0, .25, .6, 1], [.55, .80, .55, .08])
        m = max(1, int(round(2*pi*R_/(s*.36))))
        for i in range(m):
            a = 2*pi*i/m+k*.6
            q = lin(c)*r.uniform(.75, 1.35)+lin('#8a78a8')*.10
            n.ball((x+R_*math.cos(a), y+R_*.85*math.sin(a), z-s*(.18+2.1*t)+r.uniform(-.03, .03)*s), s*.215, tuple(np.clip(q, 0, 1)), 'glaze', 12, part=n.p+1 if k == 0 and i == 0 else n.p)
    n.ball((x, y, z-s*1.05), (s*.55, s*.46, s*.90), mul(c, .5), 'glaze', 12)


def bigdaisy(x, y, z, s=1.0, stem=1.7, c='#f4f1ea', mid='#d8a02c', turn=0.0, m=21):
    """활짝 핀 큰 꽃 한 송이(구절초, 데이지). 꽃은 보는 사람을 향한다."""
    n = Net(5)
    P = np.array(smooth([(.10, .14, 0), (.02, .10, stem*.5), (0, 0, stem)], 7))
    n.tube(P, LIN(.060, .042, len(P)), '#5f8a42', 'leaf', 9)
    for t, q, L in ((.30, 1, .62), (.52, -1, .50)):              # 깊게 갈라진 잎
        a = P[int(t*(len(P)-1))]
        for i, (u, w) in enumerate(((0, .11), (.55, .07), (-.55, .07))):
            d = np.array((q*math.cos(u*.9), -.22, .30+u*.55))
            d /= np.linalg.norm(d)
            U, V = np.meshgrid(LIN(-1, 1, 7), LIN(0, 1, 11), indexing='ij')
            e = np.cross(d, np.array((0, -.4, .9)))
            e /= np.linalg.norm(e)
            G = a+d*(L*(1 if i == 0 else .72)*V)[..., None]+e*(U*w*np.sin(np.clip(V*1.05, 0, 1)**.7*pi))[..., None]
            n.grid(G, np.clip(lin('#5f8a42')*(.75+.4*(1-np.abs(U)))[..., None], 0, 1), 'leaf', flip=True)
            n.grid(G-[0, 0, .008], lin('#44682f'), 'leaf', part=n.p, flip=False)
    X_, Y_, T = np.array((math.cos(turn), 0, 0))+np.array(UPV)*math.sin(turn), np.array(UPV)*math.cos(turn)-np.array((math.sin(turn), 0, 0)), np.array(TOV, float)
    o = np.array((0, 0, stem))+T*.06
    pt = n.p+1
    for k, (R_, w, h) in enumerate(((.92, .115, .0), (.84, .105, .05))):
        for i in range(m):
            a = 2*pi*(i+.5*k)/m
            d, e = X_*math.cos(a)+Y_*math.sin(a), -X_*math.sin(a)+Y_*math.cos(a)
            U, V = np.meshgrid(LIN(-1, 1, 7), LIN(0, 1, 15), indexing='ij')
            wd = w*np.interp(V, [0, .3, .8, .95, 1], [.45, .85, 1.0, .72, .18])
            G = o+d*(.20+(R_-.20)*V)[..., None]+e*(U*wd)[..., None]+T*(h+.10*np.sin(V*pi*.8)-.05*U*U)[..., None]
            t = lin(c)*(.80+.20*V-.07*(np.abs(np.abs(U)-.4) < .12)+.05*k)[..., None]
            n.grid(G, np.clip(t, 0, 1), 'cloth', part=pt+i % 2+2*k, flip=False)
    n.p = pt+5
    q, b = LIN(0, 1, 12), LIN(0, 2*pi, 41)
    G = o+(np.outer(q, np.cos(b))*.25)[..., None]*X_+(np.outer(q, np.sin(b))*.25)[..., None]*Y_+(T*(.10+.10*(1-q*q))[:, None])[:, None, :]
    n.grid(G, np.clip(lin(mid)*(.72+.45*fuzz(np.outer(q, np.cos(b))*16, np.outer(q, np.sin(b))*16, 2.0, 3, 4))[..., None], 0, 1), 'cloth', flip=False)
    put(n.bake(), x, y, z, 0, s)


def mapleleaf(x, y, z, s=1.0, c='#c8371f', turn=0.0, stem=.9):
    """잎맥까지 살린 커다란 단풍잎. 일곱 갈래가 손바닥처럼 이어진다."""
    n = Net(4)
    tips = [(-38, .58), (6, .88), (46, 1.0), (90, 1.10), (134, 1.0), (174, .88), (218, .58)]
    X_, Y_, T = np.array((math.cos(turn), 0, 0))+np.array(UPV)*math.sin(turn), np.array(UPV)*math.cos(turn)-np.array((math.sin(turn), 0, 0)), np.array(TOV, float)
    o = np.array((0, 0, stem+.45))
    a = LIN(math.radians(-90), math.radians(270), 361)
    D = np.degrees(a)
    R_ = np.full(a.shape, .16)
    for t, L in tips:                                            # 갈래마다 부푼 창끝 모양, 가장자리는 톱니
        d = np.abs((D-t+180) % 360-180)
        half = 27.0
        u = np.clip(d/half, 0, 1)
        r_ = .42+(L-.42)*(1-u)**1.15
        saw = .045*L*(np.abs(((u*4.2) % 1)-.5)*2)*(u > .08)*(u < .98)
        R_ = np.maximum(R_, np.where(d < half, r_+saw, .16))
    R_ = np.where(np.abs((D+90+180) % 360-180) < 26, .16+.012*np.abs((D+90+180) % 360-180), R_)
    q = LIN(0, 1, 30)
    X, Y = np.outer(q, R_*np.cos(a)), np.outer(q, R_*np.sin(a))
    vein = np.full(X.shape, 9.0)
    for t, L in tips:
        d = np.array((math.cos(math.radians(t)), math.sin(math.radians(t))))
        al, ac = X*d[0]+Y*d[1], np.abs(-X*d[1]+Y*d[0])
        vein = np.where((al > 0) & (al < L*.97), np.minimum(vein, ac/(.026*(1-al/L*.7))), vein)
        k = (al-ac*.9)/.15                                       # 잎맥에서 비스듬히 갈라진 잔맥
        vein = np.where((al > .20) & (al < L*.92) & (ac < .20), np.minimum(vein, np.abs(k-np.round(k))*.15/.013), vein)
    rr = X*X+Y*Y
    lift = .07*np.cos(X*3.1)*np.sin(Y*2.6+.6)+.035*np.clip(1-vein, 0, 1)-.10*rr
    G = o+X[..., None]*X_+Y[..., None]*Y_+lift[..., None]*T
    k = lin(c)*(.78+.36*fuzz(X*2.6+3, Y*2.6, 2, 4, 5))[..., None]+lin('#e0912c')*(.26*np.clip(.9-rr*1.4, 0, 1))[..., None]
    k = np.where((vein < 1)[..., None], k*.50+lin('#f0b05a')*.38, k)
    n.grid(G, np.clip(k, 0, 1), 'leaf', flip=False)
    n.grid(G-T*.012, np.clip(k*.7, 0, 1), 'leaf', part=n.p, flip=True)
    Q = smooth([tuple(o+T*.02), tuple(o-Y_*.55+X_*.04), tuple(o-Y_*1.05+X_*.16)], 6)
    n.tube(np.array(Q), LIN(.040, .030, len(Q)), '#9a2f1c', 'leaf', 8)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 옛 역과 대학 본관
def station(x, y, z, s=1.0, w=2.0, wall='#e6decd', roof='#a8503a', wood='#6a4832', name=None):
    """박공이 솟은 작은 옛 기차역."""
    n = Net(4)
    n.box((0, 0, .05), (w+.12, .92, .07), '#a59b8d', 'granite', .012)
    n.box((0, 0, .62), (w, .80, .56), wall, 'plaster', .015)
    n.box((0, 0, .28), (w+.012, .812, .20), wood, 'wood', .008)
    for i in range(int(w*2/.16)):
        n.box((-w+.08+.16*i, -.814, .28), (.006, .006, .20), mul(wood, .7), 'wood', .001)
    slate(n, 0, 0, 1.18, w, .80, .82, roof, .20, 'x', wall)
    n.box((0, -.86, .72), (.55, .22, .66), wall, 'plaster', .012)                          # 앞으로 나온 현관
    slate(n, 0, -.80, 1.38, .55, .34, .52, roof, .14, 'y', wall)
    n.box((0, -1.09, .40), (.24, .015, .36), wood, 'wood', .006)
    n.box((0, -1.10, .50), (.19, .012, .22), '#6f8f9c', 'glass', .003)
    for q in (-.10, .10):
        n.box((q, -1.114, .50), (.010, .008, .22), '#e8e0d0', 'plaster', .001)
    rosewindow_ = [(.13*math.cos(a), -1.10, 1.52+.13*math.sin(a)) for a in LIN(0, 2*pi, 21)]
    n.tube(np.array(rosewindow_), .022, wood, 'wood', 6, cap=False)
    n.ball((0, -1.09, 1.52), (.12, .012, .12), '#6f8f9c', 'glass', 14)
    for q in (-1, 1):
        for i in range(2):
            window(n, q*(.92+.58*i), -.806, .74, .17, .22, '#6f8f9c', '#efe8da', 0, (i+q) % 3 == 0, True, 2)
    if name:
        import houses
        houses.label(n, name, 0, -1.115, 1.16, .72, '#f6f0e2', '#2f4f6f')
    n.box((w*.62, .22, 1.95), (.13, .13, .26), '#9a5a44', 'plaster', .01)                 # 굴뚝
    n.box((w*.62, .22, 2.22), (.16, .16, .035), '#c8bca8', 'plaster', .01)
    put(n.bake(), x, y, z, 0, s)


def classic(x, y, z, s=1.0, w=2.4, wall='#ddd4c4', roof='#7f8a86', dome=True, cols=6, copper='#6f938a', floors=2):
    """돌기둥과 박공, 둥근 동판 지붕을 갖춘 고전 양식 건물."""
    n = Net(5)
    d, h = .85, .78*floors
    n.box((0, 0, .08), (w+.14, d+.16, .10), mul(wall, .82), 'granite', .015)
    n.box((0, 0, .16+h/2), (w, d, h/2), wall, 'plaster', .015)
    for i in range(int(h/.13)):                                  # 돌쌓기 줄눈
        n.box((0, 0, .16+.13*i), (w+.004, d+.004, .005), mul(wall, .80), 'plaster', .001)
    n.box((0, 0, .18+h), (w+.10, d+.10, .055), mul(wall, 1.03), 'plaster', .012)
    n.box((0, 0, .28+h), (w-.02, d-.02, .06), mul(wall, .97), 'plaster', .012)
    n.box((0, 0, .345+h), (w-.10, d-.10, .012), roof, 'plaster', .004)
    pw = min(1.15, w*.48)
    for f in range(floors):
        for q in (-1, 1):
            k = max(1, int((w-pw)/.44))
            for i in range(k):
                a = q*(pw+.10+(w-pw-.16)*(i+.5)/k)
                window(n, a, -d-.004, .16+.78*(f+.52), .115, .22, '#6f8f9c', '#efe8da', 0, (i+f) % 3 == 1, True, 1)
        for q in (-.45, .05, .5):
            window(n, w+.004, q*d, .16+.78*(f+.52), .10, .20, '#6f8f9c', '#efe8da', 1, f == 1, True, 1)
    y0 = -d-.34
    n.box((0, y0+.12, .10), (pw+.10, .36, .10), mul(wall, .92), 'granite', .012)
    for i in range(3):
        n.box((0, y0-.26-.10*i, .15-.05*i), (pw*.72, .07, .05), mul(wall, .88-.03*i), 'granite', .008)
    for i in range(cols):                                        # 세로 골이 진 돌기둥
        a = -pw+2*pw*i/(cols-1)
        b, v = LIN(0, 2*pi, 49), LIN(0, 1, 12)
        R_ = .078*(1-.14*v)[:, None]*(1-.06*np.abs(np.sin(b*8)))
        n.grid(np.stack([a+R_*np.cos(b), y0+R_*np.sin(b), .26+(h-.16)*v[:, None]*np.ones_like(b)], -1), mul(wall, 1.05), 'plaster', flip=True)
        n.box((a, y0, .23), (.105, .105, .035), mul(wall, 1.0), 'plaster', .008)
        n.box((a, y0, .12+h), (.115, .105, .035), mul(wall, 1.05), 'plaster', .010)
    n.box((0, y0+.16, .20+h), (pw+.14, .32, .06), mul(wall, 1.04), 'plaster', .012)
    T = np.array([(-pw-.14, y0-.16, .26+h), (pw+.14, y0-.16, .26+h), (0, y0-.16, .26+h+.46)])
    n.raw(T, np.broadcast_to((0, -1, 0), (3, 3)), [[0, 1, 2]], lin(wall)*.95, 'plaster')
    for q in (-1, 1):
        U, V = np.meshgrid(LIN(0, 1, 9), LIN(y0-.22, -d*.2, 14), indexing='ij')
        n.grid(np.stack([q*(pw+.20)*(1-U), V, .25+h+.50*U], -1), roof, 'plaster', flip=q < 0)
        n.rods([(q*(pw+.20), y0-.20, .26+h)], [(0, y0-.20, .26+h+.50)], .035, mul(wall, 1.05), 'plaster', 7)
    n.box((0, -d-.02, .50), (.22, .03, .34), '#5f3a24', 'wood', .008)
    if dome:
        drum_h = .26+h+.10
        n.box((0, .05, drum_h+.10), (.72, .62, .16), wall, 'plaster', .015)
        b = LIN(0, 2*pi, 13)[:-1]
        n.rods([(0, .05, drum_h+.26)], [(0, .05, drum_h+.60)], .50, mul(wall, .98), 'plaster', 40)
        for a in b:
            n.rods([(.53*math.cos(a), .05+.53*math.sin(a), drum_h+.26)], [(.53*math.cos(a), .05+.53*math.sin(a), drum_h+.60)], .035, mul(wall, 1.05), 'plaster', 8)
        n.rods([(0, .05, drum_h+.60)], [(0, .05, drum_h+.66)], .60, mul(wall, 1.03), 'plaster', 44)
        cupola(n, 0, .05, drum_h+.66, .55, .66, copper, False, 12, 1.02)
        n.rods([(0, .05, drum_h+1.30)], [(0, .05, drum_h+1.52)], .10, wall, 'plaster', 14)
        n.ball((0, .05, drum_h+1.56), (.10, .10, .08), copper, 'bronze', 12)
    put(n.bake(), x, y, z, 0, s)


def windvane(x, y, z, s=1.0):
    """바람의 방향과 빠르기를 재는 기구."""
    n = Net(4)
    n.rods([(0, 0, 0)], [(0, 0, 1.9)], .045, '#dfe3e2', 'iron', 10)
    n.rods([(-.42, 0, 1.72)], [(.42, 0, 1.72)], .024, '#dfe3e2', 'iron', 8)
    n.rods([(-.42, 0, 1.72)], [(-.42, 0, 1.98)], .018, '#dfe3e2', 'iron', 7)
    for k in range(3):                                           # 바람개비 컵
        a = 2*pi*k/3+.3
        p = (-.42+.24*math.cos(a), .24*math.sin(a), 1.98)
        n.rods([(-.42, 0, 1.98)], [p], .010, '#8f9498', 'iron', 5)
        n.ball(p, (.075, .075, .075), ('#c8402f', '#e8e4da')[k % 2], 'glaze', 12)
    n.rods([(.42, 0, 1.72)], [(.42, 0, 1.96)], .018, '#dfe3e2', 'iron', 7)
    n.rods([(.20, 0, 2.0)], [(.78, 0, 2.0)], .018, '#3f74a8', 'iron', 7)
    n.box((.26, 0, 2.0), (.10, .008, .11), '#3f74a8', 'glaze', .004)
    n.ball((.80, 0, 2.0), (.06, .03, .03), '#3f74a8', 'glaze', 9)
    n.box((0, -.05, .85), (.13, .09, .17), '#e8e4da', 'glaze', .02)
    n.box((0, -.145, .88), (.085, .006, .085), '#3f4f58', 'glass', .003)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 들꽃, 라벤더, 흙성, 돌장승
def wildflowers(z, pts, c=('#f4f1ea', '#ece4ee'), mid='#d8a02c', r=.13, seed=3, tall=.30, k=3, petals=11, leaf='#5f8a42'):
    """한 포기에 두세 송이씩 핀 작은 들꽃."""
    n = Net(seed)
    q = n.r
    P, D_ = [], []
    for i, (x, y) in enumerate(pts):
        h = z(x, y)
        for j in range(k):
            a, d = q.uniform(0, 2*pi), q.uniform(.02, .16)
            p = np.array((x+d*math.cos(a), y+d*math.sin(a), h+tall*q.uniform(.75, 1.2)))
            n.rods([(x+d*.3*math.cos(a), y+d*.3*math.sin(a), h-.02)], [p], .012, leaf, 'leaf', 4)
            R_ = r*q.uniform(.8, 1.15)
            b, v = LIN(0, 2*pi, petals*4+1), LIN(0, 1, 4)
            w = R_*(.80+.20*np.abs(np.cos(b*petals/2))**.6)
            t = nrm(np.array((q.normal(0, .25), -.55+q.normal(0, .2), .85)))
            e1 = nrm(np.cross(t, (0, 1, .2)))
            e2 = np.cross(t, e1)
            G = p+np.outer(v, w*np.cos(b))[..., None]*e1+np.outer(v, w*np.sin(b))[..., None]*e2+(.10*R_*np.sin(v*pi))[:, None, None]*t
            n.grid(G, np.clip(lin(c[(i+j) % len(c)])*(.78+.22*v[:, None]*np.ones_like(b))[..., None], 0, 1), 'cloth', part=n.p+1 if j == 0 else n.p, flip=False)
            n.grid(G, lin(c[0])*.7, 'cloth', part=n.p, flip=True)
            n.ball(tuple(p+t*.012), R_*.30, mid, 'cloth', 8)
        for j in range(5):
            a = q.uniform(0, 2*pi)
            P.append((x+.10*math.cos(a), y+.10*math.sin(a), h+q.uniform(.03, .16)))
            D_.append((math.cos(a), math.sin(a)-.3, .9))
    n.leaves(np.array(P), nrm(np.array(D_)), .085, np.clip(tone_(ripe((leaf, '#6f9a4c')), len(P), q), 0, 1), 'leaf', None, .4, wide=.5)
    n.bake()


def lavender(z, pts, seed=4, h=.52, cols=('#7a5ab0', '#8d6cc4', '#6a4a9c')):
    """은빛 잎 사이로 꽃대가 솟은 라벤더 포기."""
    n = Net(seed)
    q = n.r
    P, D_ = [], []
    A, B_, F_, G_, C_ = [], [], [], [], []
    for i, (x, y) in enumerate(pts):
        g = z(x, y)
        for j in range(9):
            a, d = q.uniform(0, 2*pi), q.uniform(.05, .20)
            p0 = (x+.05*math.cos(a), y+.05*math.sin(a), g)
            t = np.array((x+d*math.cos(a), y+d*.8*math.sin(a), g+h*q.uniform(.72, 1.08)))
            A.append(p0)
            B_.append(t)
            u = nrm(t-np.array(p0))
            for k in range(5):                                   # 층층이 붙은 꽃
                F_.append(t+u*(.052*k))
                G_.append(.042*(1-.13*k)*q.uniform(.85, 1.15))
                C_.append(np.clip(lin(cols[(i+j) % len(cols)])*q.uniform(.75, 1.35)*(1+.10*k), 0, 1))
        for j in range(10):
            a = q.uniform(0, 2*pi)
            P.append((x+.12*math.cos(a), y+.12*math.sin(a), g+q.uniform(.04, .20)))
            D_.append((math.cos(a)*.6, math.sin(a)*.6-.2, 1.))
    n.rods(A, B_, .010, '#7f9468', 'leaf', 4)
    n.p += 1
    for p, r_, c in zip(F_, G_, C_):
        n.ball(tuple(p), (r_, r_, r_*.92), tuple(c), 'cloth', 7)
    n.leaves(np.array(P), nrm(np.array(D_)), .12, np.clip(tone_(('#7f9468', '#92a67c', '#6c8258'), len(P), q), 0, 1), 'leaf', None, .35, wide=.26)
    n.bake()


def earthwall(z, cx, cy, rx, ry, h=.8, w=.52, gap=(1.5*pi, .20), seed=4):
    """흙을 켜켜이 다져 두른 성벽. 켜가 보이고 위에는 잔디가 덮였다."""
    n = Net(seed)
    g0, g1 = gap[0]+gap[1], gap[0]-gap[1]+2*pi
    a = LIN(g0, g1, 260)
    s = LIN(0, 1, 34)
    prof = np.array([np.interp(s, [0, .10, .34, .44, .56, .66, .90, 1], [w*1.15, w*1.02, w*.62, w*.46, -w*.46, -w*.62, -w*1.02, -w*1.15]),
                     np.interp(s, [0, .10, .34, .44, .56, .66, .90, 1], [-.12, .06, .82, 1.0, 1.0, .82, .06, -.12])])
    end = np.clip(np.minimum((a-g0), (g1-a))/.10, 0, 1)**.6      # 끊긴 자리는 둥글게 내려간다
    bump = fuzz(a[None, :]*7, s[:, None]*6, 1.5, seed, 4)
    off, up = prof[0][:, None]*(1+.12*(bump-.5)), prof[1][:, None]*h*(.45+.55*end)*(1+.10*(bump-.5))
    X, Y = cx+(rx+off)*np.cos(a), cy+(ry+off)*np.sin(a)
    gz = np.vectorize(z)(cx+rx*np.cos(a), cy+ry*np.sin(a))
    band = np.floor(up/h*8+.5*fuzz(a[None, :]*5, s[:, None]*2, 1, 9, 3))
    earth = np.array([lin('#a87a4a'), lin('#8f6238'), lin('#b98d5c'), lin('#9a6e42')])[(band.astype(int)) % 4]
    line = np.abs((up/h*8+.5*fuzz(a[None, :]*5, s[:, None]*2, 1, 9, 3)) % 1)
    earth = earth*(.78+.30*bump)[..., None]*np.where(line < .12, .70, 1)[..., None]
    grass = lin('#6d9440')*(.70+.55*fuzz(a[None, :]*30, s[:, None]*20, 2, 3, 5))[..., None]
    t = np.clip((prof[1][:, None]-.80+.30*(bump-.5))/.12, 0, 1)[..., None]
    n.grid(np.stack([X, Y, gz+up], -1), np.clip(earth*(1-t)+grass*t, 0, 1), 'soil', flip=False)
    m = 900
    i = n.r.uniform(g0+.05, g1-.05, m)
    o = n.r.uniform(-w*.5, w*.5, m)
    P = np.stack([cx+(rx+o)*np.cos(i), cy+(ry+o)*np.sin(i), np.interp(i, a, gz)+h*.97], 1)
    n.leaves(P, nrm(np.stack([n.r.normal(0, .4, m), n.r.normal(-.1, .4, m), np.ones(m)], 1)), .13, np.clip(tone_(('#6d9440', '#81a84e', '#5a8036'), m, n.r), 0, 1), 'grass', None, .4, wide=.18)
    n.bake()


def stonejang(x, y, z, s=1.0, rz=0.0, k=0):
    """벙거지를 쓴 돌장승. 통돌에 퉁방울눈과 주먹코를 돋을새김했다."""
    n = Net(6+k)
    b, v = LIN(0, 2*pi, 181), LIN(0, 1, 150)
    H = 2.6
    Z = v[:, None]*H*np.ones_like(b)
    u = np.arctan2(np.cos(b), -np.sin(b))*np.ones_like(Z)        # 앞(-y)에서 잰 각
    w = np.interp(v, [0, .12, .55, .80, .93, 1], [.78, .73, .69, .67, .58, .38])
    X_ = np.sin(u)*w[:, None]/1.32                               # 앞면에 펼친 가로 자리
    Zr, Z = Z, (Z-1.62)/1.22+1.62                                # 얼굴을 큼직하게
    f = np.cos(u) > .05
    bump = lambda cx, cz, rx, rz_, d: d*np.sqrt(np.clip(1-((X_-cx)/rx)**2-((Z-cz)/rz_)**2, 0, 1))*f
    line = lambda D, r_, d: -d*np.exp(-(D/r_)**2)*f
    R_ = np.zeros_like(Z)
    e = 1.86
    for q in (-1, 1):
        R_ = np.maximum(R_, bump(q*.185, e, .145, .125, .115))                              # 퉁방울눈
        ring = np.hypot((X_-q*.185)/.145, (Z-e)/.125)
        R_ += line(ring-.62, .07, .035)+line(ring-1.12, .10, .035)
        brow = (Z-(e+.20+.10*np.abs(X_-q*.02)-.35*(X_-q*.185)**2))
        R_ += .055*np.exp(-(brow/.045)**2)*(np.abs(X_-q*.19) < .20)*f
        R_ = np.maximum(R_, bump(q*.46, 1.72, .07, .22, .07))                               # 귀
        R_ += .030*np.exp(-((Z-(1.52-.55*np.abs(X_)))/.03)**2)*(np.abs(X_) > .12)*(np.abs(X_) < .34)*f
    R_ = np.maximum(R_, bump(0, 1.62, .115, .13, .165))                                     # 주먹코
    R_ = np.maximum(R_, bump(0, 1.76, .055, .16, .09))
    m = Z-(1.40+(.05 if k else -.10)*(X_/.24)**2)
    R_ += line(m, .022, .055)*(np.abs(X_) < .26)
    for q in (-.09, .09):                                        # 송곳니
        R_ = np.maximum(R_, bump(q, 1.355, .032, .06, .035))
    for i in range(7):                                           # 턱수염
        c = (i-3)*.065
        R_ += .022*np.cos((X_-c)/.032*pi)*np.exp(-((X_-c)/.034)**2)*(Z < 1.30)*(Z > .98-.05*abs(i-3))*f
    for q in (-1, 1):                                            # 창을 쥔 손
        hand = (Z-(.72+q*.05+.10*(X_*q-.05)))
        R_ += .05*np.exp(-(hand/.075)**2)*(X_*q > .02)*(X_*q < .40)*f
    rough = .030*(fuzz(b[None, :]*5*np.ones_like(Z), Z*4, 1.5, 3+k, 5)-.5)+.016*(fuzz(b[None, :]*22*np.ones_like(Z), Z*16, 2, 8, 3)-.5)
    Z = Zr
    lean = .62*(v[:, None])**1.25                                # 얼굴이 보이게 뒤로 살짝 젖힌다
    G = np.stack([(w[:, None]+rough)*np.sin(u), -(w[:, None]*.86+rough)*np.cos(u)-R_*1.5+lean, Z], -1)
    t = lin('#b3a893')*(.72+.44*fuzz(b[None, :]*7*np.ones_like(Z), Z*5, 2, 4, 5))[..., None]
    t = np.where((fuzz(b[None, :]*4*np.ones_like(Z)+9, Z*2.6, 1.6, 12, 4) > .60)[..., None], t*.66+lin('#7f8a58')*.22, t)
    n.grid(G, np.clip(t, 0, 1), 'granite', flip=False)
    q, a = LIN(0, 1, 20), LIN(0, 2*pi, 121)                      # 벙거지: 넓은 챙과 둥근 갓통
    for prof in ([(0, .10), (.80, .10), (.86, .05), (.80, -.02), (.30, -.05)], [(0, .56), (.24, .54), (.46, .38), (.54, .12), (.54, 0)]):
        pr = np.array(prof)
        tt = LIN(0, len(pr)-1, 34)
        rr, zz = np.interp(tt, range(len(pr)), pr[:, 0]), np.interp(tt, range(len(pr)), pr[:, 1])
        ro = 1+.05*(fuzz(a[None, :]*4*np.ones((34, 1)), tt[:, None]*np.ones(121)*1.4, 1.5, 7+k, 4)-.5)
        n.grid(np.stack([rr[:, None]*np.cos(a)*ro, rr[:, None]*np.sin(a)*ro*.94+.80+.35*zz[:, None], H-.10+zz[:, None]*ro-.42*rr[:, None]*np.sin(a)], -1),
               np.clip(lin('#a39884')*(.74+.42*fuzz(a[None, :]*7*np.ones((34, 1)), tt[:, None]*np.ones(121)*3, 2, 5+k, 4))[..., None], 0, 1), 'granite', flip=True)
    n.rods([(0, 0, -.05)], [(0, 0, .10)], .92, '#a59a86', 'granite', 40)
    put(n.bake(), x, y, z, rz, s)


def gradcap(x, y, z, s=1.0, rz=0.0, tilt=(.3, .2), c='#26262e'):
    """공중에 뜬 학사모."""
    n = Net(3)
    a, v = LIN(0, 2*pi, 41), LIN(0, 1, 8)
    n.grid(np.stack([np.outer(.215+.015*(1-v), np.cos(a)), np.outer(.215+.015*(1-v), np.sin(a)), -.16+.19*v[:, None]*np.ones_like(a)], -1), c, 'cloth', flip=True)
    n.box((0, 0, .045), (.40, .40, .016), c, 'cloth', .006, math.pi/4)
    n.ball((0, 0, .070), (.030, .030, .016), '#c9a03c', 'cloth', 9)
    n.tube(np.array(smooth([(0, 0, .075), (.22, -.10, .082), (.36, -.16, .03), (.37, -.17, -.12)], 6)), .013, '#d8a83c', 'cloth', 6)
    for i in range(9):
        b = 2*pi*i/9
        n.rods([(.37+.012*math.cos(b), -.17+.012*math.sin(b), -.12)], [(.37+.030*math.cos(b), -.17+.030*math.sin(b), -.29)], .009, '#d8a83c', 'cloth', 4)
    ob = n.bake()
    ob.rotation_euler = (tilt[0], tilt[1], rz)
    ob.location = (x, y, z)
    ob.scale = (s, s, s)
    ob['air'] = 1.2
    return ob


def penstock(z, xs, y0=4.2, y1=.1, end=.75, r=.30, c='#8f9ea2'):
    """산비탈을 타고 내려오는 굵은 쇠관. 이음쇠와 콘크리트 받침이 있다."""
    n = Net(5)
    for x in xs:
        Y = LIN(y0, y1, 40)
        P = np.array([(x+.12*(y0-y)/(y0-y1), y, max(z(x, y)+r+.10, end)) for y in Y])
        P[:, 2] = np.convolve(np.pad(P[:, 2], 4, 'edge'), np.ones(9)/9, 'valid')
        n.tube(P, r, c, 'iron', 28)
        for i in range(2, 40, 5):                                # 이음쇠
            d = nrm(P[min(39, i+1)]-P[i-1])
            n.rods([P[i]-d*.055], [P[i]+d*.055], r*1.13, '#6f7d82', 'iron', 28)
        for i in range(5, 38, 10):
            p = P[i]
            g = z(p[0], p[1])
            n.box((p[0], p[1], (g+p[2]-r*.3)/2-.05), (r*1.25, .14, max(.08, (p[2]-r*.3-g)/2+.05)), '#b3aa9c', 'plaster', .02)
    n.bake()


def gallery(x, y, z, s=1.0, wall='#dcd9d2', glass='#7f9ea8'):
    """물가에 놓인 노출 콘크리트 미술관. 어긋나게 포갠 네모 덩어리와 긴 유리창."""
    n = Net(4)

    def mass(cx, cy, cz, w, d, h, c=wall):
        n.box((cx, cy, cz), (w, d, h), c, 'plaster', .012)
        for k in range(1, int(w*2/.62)):                         # 거푸집 줄과 구멍
            a = cx-w+.62*k
            n.box((a, cy-d-.001, cz), (.005, .004, h), mul(c, .78), 'plaster', .001)
        for k in range(1, int(h*2/.40)):
            n.box((cx, cy, cz-h+.40*k), (w+.002, d+.002, .005), mul(c, .78), 'plaster', .001)
        for i in range(int(w*2/.62)):
            for j in range(int(h*2/.40)):
                for q in (.13, .49):
                    if cx-w+.62*i+q < cx+w-.05:
                        n.ball((cx-w+.62*i+q, cy-d-.002, cz-h+.40*j+.20), (.016, .006, .016), mul(c, .52), 'plaster', 6)
        n.box((cx, cy, cz+h+.012), (w-.06, d-.06, .012), '#a8a59d', 'plaster', .004)
        for q in (-1, 1):
            n.box((cx, cy+q*(d-.03), cz+h+.02), (w, .03, .035), mul(c, 1.03), 'plaster', .006)
            n.box((cx+q*(w-.03), cy, cz+h+.02), (.03, d, .035), mul(c, 1.03), 'plaster', .006)

    def pane(cx, cy, cz, w, h, k=8):
        n.box((cx, cy, cz), (w, .03, h), glass, 'glass', .004)
        for i in range(k+1):
            n.box((cx-w+2*w*i/k, cy-.035, cz), (.012, .015, h), '#4f5a5e', 'iron', .002)
        for q in (-1, 1):
            n.box((cx, cy-.035, cz+q*h), (w, .018, .016), '#4f5a5e', 'iron', .002)
        for i in range(0, k, 3):
            n.box((cx-w+2*w*(i+.5)/k, cy+.0, cz-.02), (w/k*.8, .032, h*.86), '#e8c98a', 'glow', .002)

    n.box((0, 0, .04), (3.3, 1.35, .06), '#bdb8ae', 'granite', .012)
    mass(-1.15, .15, .62, 1.75, .85, .52)
    mass(1.55, .25, .95, 1.10, .95, .85, mul(wall, .97))
    mass(-.25, -.10, 1.52, 1.95, .90, .36, mul(wall, 1.03))      # 앞으로 내민 위층
    pane(-1.15, -.72, .52, 1.45, .34, 9)
    pane(-.55, -1.01, 1.52, 1.25, .20, 9)
    pane(1.75, -.71, .55, .62, .34, 4)
    n.box((.42, -.66, .52), (.03, .25, .40), mul(wall, .92), 'plaster', .006)
    for i in range(6):
        n.box((.70, -.80-.085*i, .22-.035*i), (.34, .045, .035), '#c4bfb5', 'granite', .005)
    put(n.bake(), x, y, z, 0, s)


def raincloud(x, y, z, s=1.0, c='#8a93a3', bolt=True, seed=3):
    """비와 번개를 쏟는 먹구름."""
    import goods
    goods.puffs_([(x+s*a, y+s*b, z+s*c_, s*r_) for a, b, c_, r_ in ((-.55, 0, 0, .40), (-.12, -.05, .20, .50), (.38, 0, .16, .46), (.74, .02, -.02, .34), (.10, -.12, -.06, .42))], seed, c, sky=True)
    n = Net(seed)
    for i in range(22):
        a, h = n.r.uniform(-.75, .85), n.r.uniform(-1.35, -.35)
        n.rods([(a, -.10, h)], [(a-.05, -.10, h-.20)], .012, '#8fb4cc', 'glass', 5)
    if bolt:
        P = np.array([(.05, 0, -.28), (-.20, 0, -.78), (.02, 0, -.76), (-.16, 0, -1.30), (.30, 0, -.62), (.10, 0, -.64), (.28, 0, -.28)])
        X, Zz = P[:, 0], P[:, 2]
        for q, f_ in ((-.05, False), (.05, True)):
            V = np.stack([X, np.full(7, q-.22), Zz], 1)
            T = [[0, 1, 2], [0, 2, 5], [0, 5, 6], [2, 3, 4], [2, 4, 5]]
            n.raw(V, np.broadcast_to((0, -1 if q < 0 else 1, 0), (7, 3)), [t[::-1] if f_ else t for t in T], lin('#f0b52c'), 'glow')
        for i in range(7):
            j = (i+1) % 7
            V = np.array([(X[i], -.27, Zz[i]), (X[j], -.27, Zz[j]), (X[j], -.17, Zz[j]), (X[i], -.17, Zz[i])])
            nn = nrm(np.cross(V[1]-V[0], V[2]-V[0]))
            n.raw(V, np.broadcast_to(nn, (4, 3)), [[0, 1, 2], [0, 2, 3]], lin('#d8952a'), 'glow')
    ob = put(n.bake(), x, y, z, 0, s) or None
    return ob


# ------------------------------------------------------------------ 철길, 물레, 발전소, 작은 성당 같은 것
def rail(z, x0, x1, y, gauge=.28, seed=2):
    """자갈 위 침목과 쇠 레일."""
    n = Net(seed)
    r = n.r
    X = LIN(x0, x1, int((x1-x0)/.26)+1)
    for x in X:
        n.box((x, y, z(x, y)+.055), (.075, gauge+.20, .040), mul('#5f4634', r.uniform(.82, 1.15)), 'wood', .010)
    for q in (-1, 1):
        P = np.array([(x, y+q*gauge, z(x, y)+.125) for x in LIN(x0, x1, 40)])
        for a, b in zip(P[:-1], P[1:]):
            m = (a+b)/2
            n.box(tuple(m), ((b-a)[0]/2+.004, .020, .030), '#7d8488', 'iron', .004)
            n.box(tuple(m+(0, 0, -.034)), ((b-a)[0]/2+.004, .042, .008), '#6a5f57', 'iron', .002)
    for i in range(int((x1-x0)*95)):                             # 자갈
        x, o = r.uniform(x0, x1), r.normal(0, gauge*.95)
        s = r.uniform(.022, .046)
        n.ball((x, y+o, z(x, y)+.012), (s, s*.9, s*.7), mul('#9d9588', r.uniform(.72, 1.2)), 'stone', 5)
    n.bake()


def handbell(x, y, z, s=1.0):
    """역장이 흔드는 놋쇠 손종."""
    n = Net(3)
    a, v = LIN(0, 2*pi, 61), LIN(0, 1, 26)
    R_ = np.interp(v, [0, .08, .20, .55, .80, .93, 1], [.225, .220, .175, .130, .110, .075, .0])
    n.grid(np.stack([np.outer(R_, np.cos(a)), np.outer(R_, np.sin(a)), .34*v[:, None]*np.ones_like(a)], -1), '#c9a03c', 'gold', flip=True)
    n.ball((0, 0, .01), .045, '#6a5a3a', 'iron', 10)
    n.rods([(0, 0, .33)], [(0, 0, .62)], .040, '#6a4428', 'wood', 12)
    n.ball((0, 0, .64), .055, '#6a4428', 'wood', 12)
    ob = n.bake()
    ob.rotation_euler = (0, .42, 0)
    ob.location = (x, y, z)
    ob.scale = (s, s, s)
    return ob


def confetti(xs, ys, zs, m=40, cols=('#b8402f', '#d8a83c', '#3f7098', '#d88aa0', '#ece8e0'), seed=3):
    """흩날리는 색종이."""
    n = Net(seed)
    r = n.r
    for i in range(m):
        p = np.array((r.uniform(*xs), r.uniform(*ys), r.uniform(*zs)))
        a, b = nrm(r.normal(0, 1, 3)), None
        b = nrm(np.cross(a, r.normal(0, 1, 3)))
        w, h = r.uniform(.05, .085), r.uniform(.03, .05)
        U, V = np.meshgrid(LIN(-1, 1, 4), LIN(-1, 1, 3), indexing='ij')
        G = p+(U*w)[..., None]*a+(V*h)[..., None]*b+(.018*np.cos(U*2.2))[..., None]*np.cross(a, b)
        c = lin(cols[i % len(cols)])
        n.grid(G, c, 'cloth', part=n.p+1, flip=False)
        n.grid(G, c*.8, 'cloth', part=n.p, flip=True)
    ob = n.bake()
    ob['air'] = .5
    return ob


def flutter(xs, ys, zs, m=40, cols=('#c8371f', '#d8692a', '#e0a03c'), seed=5, s=.13):
    """바람에 날리는 단풍잎."""
    return fallen_(None, m, cols, xs, ys, zs, seed, s)


def fallen(z, m, cols, xs, ys, seed=6, s=.12):
    """땅에 떨어진 잎."""
    return fallen_(z, m, cols, xs, ys, None, seed, s)


def fallen_(z, m, cols, xs, ys, zs, seed, s):
    n = Net(seed)
    r = n.r
    a = LIN(0, 2*pi, 43)
    R_ = .42+.58*np.abs(np.cos(a*2.5))**1.6                      # 다섯 갈래 잎
    for i in range(m):
        x, y = r.uniform(*xs), r.uniform(*ys)
        q = s*r.uniform(.75, 1.2)
        if zs is None:
            p, t = np.array((x, y, z(x, y)+.030)), nrm(np.array((r.normal(0, .16), r.normal(-.1, .16), 1.)))
        else:
            p, t = np.array((x, y, r.uniform(*zs))), nrm(np.array((r.normal(0, .7), r.normal(-.6, .5), r.normal(.6, .5))))
        e = nrm(np.cross(t, r.normal(0, 1, 3)))
        f = np.cross(t, e)
        G = p+np.outer((0, .55, 1), R_*np.cos(a))[..., None]*q*e+np.outer((0, .55, 1), R_*np.sin(a))[..., None]*q*f+np.array((0, .12, 0))[:, None, None]*q*t
        c = lin(cols[int(r.integers(len(cols)))])*r.uniform(.8, 1.2)
        k = np.clip(c*np.array((.72, 1.0, .9))[:, None, None]*np.ones((3, 43, 3)), 0, 1)
        n.grid(G, k, 'leaf', part=n.p+1 if zs else n.p, flip=False)
        if zs:
            n.grid(G, k*.8, 'leaf', part=n.p, flip=True)
    ob = n.bake()
    if zs:
        ob['air'] = .5
    return ob


def banner(x, y, z, s=1.0, c='#c9a03c', mark='#a8382c', h=3.1):
    """장대에 단 네모 군기."""
    n = Net(4)
    n.rods([(0, 0, 0)], [(0, 0, h)], .032, '#6a4428', 'wood', 9)
    n.ball((0, 0, h+.04), (.05, .05, .09), '#c9a03c', 'gold', 10)
    U, V = np.meshgrid(LIN(0, 1, 36), LIN(0, 1, 22), indexing='ij')
    fold = .07*np.sin(U*7+V*1.6)*U
    G = np.stack([.04+.82*U, fold, h-.12-.78*V-.05*U*np.sin(V*3)], -1)
    edge = np.minimum(np.minimum(U, 1-U)*1.05, np.minimum(V, 1-V))
    k = np.where((edge < .07)[..., None], lin(mark), lin(c))
    k = np.where((np.hypot((U-.5)*1.05, V-.5) < .20)[..., None], lin(mark), k)*(.84+.22*np.cos(U*7+V*1.6))[..., None]
    n.grid(G, np.clip(k, 0, 1), 'cloth', flip=False)
    n.grid(G, np.clip(k*.8, 0, 1), 'cloth', part=n.p, flip=True)
    put(n.bake(), x, y, z, 0, s)


def rammer(x, y, z, s=1.0):
    """흙을 다지는 나무 달구."""
    n = Net(3)
    n.rods([(0, 0, .02)], [(0, 0, .30)], .17, '#7d5636', 'wood', 26)
    for h in (.07, .25):
        n.tube(np.array([(.172*math.cos(a), .172*math.sin(a), h) for a in LIN(0, 2*pi, 33)]), .012, '#4f4a46', 'iron', 6, cap=False)
    n.rods([(0, 0, .30)], [(0, 0, 1.20)], .036, '#8a6240', 'wood', 9)
    n.rods([(-.20, 0, .98)], [(.20, 0, .98)], .030, '#8a6240', 'wood', 9)
    put(n.bake(), x, y, z, 0, s)


def torches(pts, s=1.0):
    """긴 자루 끝에서 타오르는 횃불."""
    n = Net(4)
    for i, (x, y, z) in enumerate(pts):
        n.p += 1
        n.rods([(x, y, z-.1)], [(x, y, z+.58*s)], .030*s, '#6a4428', 'wood', 8)
        n.rods([(x, y, z+.52*s)], [(x, y, z+.68*s)], .062*s, '#3f342c', 'iron', 14)
        a, v = LIN(0, 2*pi, 31), LIN(0, 1, 18)
        for q, c, k in ((1.0, '#d8641f', .0), (.66, '#f0a02c', .012), (.36, '#fbe08a', .024)):
            R_ = q*.105*s*np.sin(np.clip(v, 0, 1)**.72*pi)**.85
            H = z+s*(.64+.40*q**.5*v)
            wob = .03*s*np.sin(v*5+i)*v
            n.grid(np.stack([x+wob[:, None]+R_[:, None]*np.cos(a), y-k+R_[:, None]*np.sin(a), H[:, None]*np.ones_like(a)], -1), c, 'glow', part=n.p, flip=True)
    n.bake()


def memorial(x, y, z, s=1.0, wall='#cfc4b0', roof='#5f5650'):
    """돌벽과 낮은 납작한 지붕을 이은 기념관."""
    n = Net(5)
    n.box((0, 0, .06), (3.3, 1.05, .08), '#b0a694', 'granite', .012)
    for cx, w, d, h in ((-1.95, 1.05, .78, .52), (1.95, 1.05, .78, .52), (0, 1.0, .92, .80)):
        n.box((cx, 0, .14+h), (w, d, h), wall, 'plaster', .012)
        r = n.r
        for i in range(int(h*2/.12)):                            # 켜마다 어긋나는 돌
            o = 0.
            while o < w*2-.02:
                k = min(r.uniform(.16, .34), w*2-o)
                n.box((cx-w+o+k/2, -d-.006, .20+.12*i), (k/2-.006, .012, .053), mul(wall, r.uniform(.78, 1.12)), 'stone', .006)
                o += k
        top = .14+2*h
        n.box((cx, 0, top+.03), (w+.16, d+.18, .035), roof, 'plaster', .010)
        U, V = np.meshgrid(LIN(-1, 1, 40), LIN(-1, 1, 24), indexing='ij')
        z_ = top+.07+.30*np.clip(1-np.maximum(np.abs(U)*1.0, np.abs(V)*1.0), 0, 1)*1.5
        t = lin(roof)*(.85+.24*(np.abs((U*(w+.16)/.14) % 1-.5) < .42))[..., None]
        n.grid(np.stack([cx+U*(w+.14), V*(d+.16), z_], -1), np.clip(t, 0, 1), 'plaster', flip=False)
    n.box((0, -.935, .66), (.62, .02, .50), '#5f7f88', 'glass', .004)
    for i in range(6):
        n.box((-.62+.248*i, -.965, .66), (.018, .02, .52), '#4f4a44', 'iron', .003)
    n.box((0, -.965, .72), (.64, .02, .016), '#4f4a44', 'iron', .003)
    for q in (-1, 1):
        for i in range(3):
            n.box((q*(1.35+.52*i), -.80, .62), (.11, .02, .26), '#5f7f88', 'glass', .004)
            n.box((q*(1.35+.52*i), -.805, .34), (.14, .03, .02), '#8f8674', 'granite', .004)
    for i in range(3):
        n.box((0, -1.02-.10*i, .10-.03*i), (.85, .06, .035), '#b8ae9c', 'granite', .006)
    put(n.bake(), x, y, z, 0, s)


def roundscript(x, y, z, s=1.0):
    """사발통문: 둥근 원을 따라 이름을 돌려 적은 한지. 나무 틀에 세웠다."""
    import houses
    n = Net(4)
    X_, Y_, T = np.array((1., 0, 0)), np.array(UPV, float), np.array(TOV, float)
    o = np.array((0, 0, 1.25))

    def paint(d, w, h):
        from PIL import ImageFont, Image, ImageDraw
        d.rectangle((0, 0, w, h), fill=(232, 220, 190))
        c = w/2
        d.ellipse((c-w*.16, c-w*.16, c+w*.16, c+w*.16), outline=(60, 46, 38), width=max(2, w//110))
        for i in range(20):                                      # 가운데 원에서 뻗어 나간 이름. 읽히지 않는 붓자국이다
            a = 2*pi*i/20
            for k in range(3):
                r_ = w*(.215+.075*k)
                px, py = c+r_*math.cos(a), c+r_*math.sin(a)
                for j in range(4):
                    b = a+(j*1.3+i*.7+k)
                    L = w*.022
                    d.line((px-L*math.cos(b), py-L*math.sin(b), px+L*math.cos(b+.4), py+L*math.sin(b+.4)), fill=(46, 36, 32), width=max(2, w//120))
    from PIL import Image, ImageDraw
    m = 220
    im = Image.new('RGB', (m, m))
    paint(ImageDraw.Draw(im), m, m)
    A = lin_img(im)
    U, V = np.meshgrid(LIN(-1, 1, m), LIN(1, -1, m), indexing='ij')
    wav = .018*np.sin(U*5)*np.cos(V*4)
    G = o+U[..., None]*.98*X_+V[..., None]*.98*Y_+wav[..., None]*T
    n.grid(G, A.transpose(1, 0, 2), 'cloth', flip=True)
    for q in (-1, 1):
        n.rods([o+X_*q*1.06-Y_*1.10], [o+X_*q*1.06+Y_*1.16], .055, '#6a4428', 'wood', 10)
        n.rods([o+Y_*q*1.04-X_*1.14], [o+Y_*q*1.04+X_*1.14], .050, '#6a4428', 'wood', 10)
        p = o+X_*q*1.06-Y_*1.10
        n.rods([p], [(p[0], p[1]+.05, 0)], .055, '#6a4428', 'wood', 10)
        n.rods([o+X_*q*1.06+Y_*.5], [(q*1.06, 1.35, 0)], .045, '#5a3a24', 'wood', 9)
        n.box((q*1.06, .35, .04), (.10, .95, .045), '#5a3a24', 'wood', .012)
    put(n.bake(), x, y, z, 0, s)


def lin_img(im):
    """그림의 색을 빛 셈에 쓰는 값으로 바꾼다."""
    a = np.asarray(im.convert('RGB'), np.float32)/255
    return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)


def powerhouse(x, y, z, s=1.0, wall='#d0c6b4'):
    """둥근 창이 줄지은 옛 발전소."""
    n = Net(5)
    n.box((0, 0, .07), (1.85, .92, .09), '#a59b8d', 'granite', .012)
    n.box((0, 0, .85), (1.75, .82, .72), wall, 'plaster', .014)
    slate(n, 0, 0, 1.57, 1.75, .82, .62, '#6a6660', .16, 'x', wall)
    for i in range(6):
        a = -1.44+.576*i
        n.box((a, -.835, .86), (.065, .030, .70), mul(wall, .90), 'plaster', .006)
        if i < 5:
            c = a+.288
            n.box((c, -.826, .80), (.17, .012, .34), '#e8c98a' if i % 2 else '#5f7f88', 'glow' if i % 2 else 'glass', .003)
            P = [(c+.17*math.cos(t), -.826, 1.14+.17*math.sin(t)) for t in LIN(0, pi, 17)]
            for t0, t1 in zip(P[:-1], P[1:]):
                n.raw(np.array([(c, -.838, 1.14), t0[:1]+(-.838,)+t0[2:], t1[:1]+(-.838,)+t1[2:]]), np.broadcast_to((0, -1, 0), (3, 3)), [[0, 1, 2], [0, 2, 1]], lin('#e8c98a' if i % 2 else '#5f7f88'), 'glow' if i % 2 else 'glass')
            n.tube(np.array([(c-.17, -.845, .46)]+P[::-1]+[(c+.17, -.845, .46)]), .018, '#f0ebe0', 'plaster', 6)
            for v in (.62, .80, .98, 1.14):
                n.box((c, -.846, v), (.17, .008, .010), '#4f5a5e', 'iron', .002)
            n.box((c, -.846, .86), (.010, .008, .40), '#4f5a5e', 'iron', .002)
    n.ball((0, -.86, 1.44), (.10, .02, .10), '#e8e0cc', 'plaster', 14)
    put(n.bake(), x, y, z, 0, s)


def waterwheel(x, y, z, s=1.0, R=1.55, w=.38, m=18):
    """물을 받아 도는 커다란 나무 물레. 바퀴살과 물받이, 쇠테가 있다."""
    n = Net(5)
    cz = R+.22
    for q in (-1, 1):
        for rr, t, c in ((R, .055, '#7d5636'), (R*.80, .045, '#8a6240')):
            n.tube(np.array([(rr*math.cos(a), q*w, cz+rr*math.sin(a)) for a in LIN(0, 2*pi, 81)]), t, c, 'wood', 9, cap=False)
        n.tube(np.array([((R+.06)*math.cos(a), q*w, cz+(R+.06)*math.sin(a)) for a in LIN(0, 2*pi, 81)]), .020, '#5a5a5c', 'iron', 6, cap=False)
        for i in range(8):
            a = 2*pi*i/8+.2
            n.rods([(.12*math.cos(a), q*w, cz+.12*math.sin(a))], [(R*math.cos(a), q*w, cz+R*math.sin(a))], .048, '#8a6240', 'wood', 8)
        n.rods([(0, q*(w-.05), cz)], [(0, q*(w+.09), cz)], .17, '#6a4a34', 'wood', 24)
        for u in (-1, 1):                                        # 받침 다리
            n.rods([(u*.62, q*(w+.22), 0)], [(u*.06, q*(w+.20), cz)], .070, '#5f4430', 'wood', 9)
        n.box((0, q*(w+.21), .06), (.80, .09, .06), '#a59b8d', 'granite', .012)
    n.rods([(0, -w-.30, cz)], [(0, w+.30, cz)], .065, '#5a5a5c', 'iron', 16)
    for i in range(m):                                           # 물받이 널
        a = 2*pi*i/m
        d, t = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        U, V = np.meshgrid(LIN(-w, w, 3), LIN(0, 1, 5), indexing='ij')
        G = np.array((0, 0, cz))+d*(R*(.78+.27*V))[..., None]+t*(.16*V**1.6)[..., None]+np.stack([U*0, U, U*0], -1)
        c = lin('#8a6240')*n.r.uniform(.8, 1.15)
        n.grid(G, c, 'wood', part=n.p+1, flip=False)
        n.grid(G-t*.028, c*.85, 'wood', part=n.p, flip=True)
    put(n.bake(), x, y, z, 0, s)


def herbbasket(x, y, z, s=1.0):
    """라벤더를 가득 담은 바구니."""
    n = Net(4)
    a, v = LIN(0, 2*pi, 61), LIN(0, 1, 16)
    R_ = .22+.09*v
    k = lin('#a8784a')*(.70+.42*np.abs(np.sin(a*10+(np.floor(v[:, None]*8) % 2)*pi/2)))[..., None]
    n.grid(np.stack([np.outer(R_, np.cos(a)), np.outer(R_, np.sin(a)), .26*v[:, None]*np.ones_like(a)], -1), np.clip(k, 0, 1), 'straw', flip=True)
    n.tube(np.array([(.31*math.cos(t), .31*math.sin(t), .26) for t in LIN(0, 2*pi, 45)]), .022, '#b98a58', 'straw', 7, cap=False)
    n.tube(np.array([(.31*math.cos(t), 0, .26+.34*math.sin(t)) for t in LIN(0, pi, 21)]), .018, '#a8784a', 'straw', 7)
    r = n.r
    for i in range(90):
        t, d = r.uniform(0, 2*pi), .27*r.uniform(0, 1)**.5
        h = r.uniform(.30, .46)
        n.ball((d*math.cos(t), d*math.sin(t), h), (.026, .026, .055), tuple(np.clip(lin('#7a5ab0')*r.uniform(.75, 1.5), 0, 1)), 'cloth', 6)
    put(n.bake(), x, y, z, 0, s)


def bottle(x, y, z, s=1.0, c='#d8b45a'):
    """코르크 마개를 한 향기 기름병."""
    n = Net(3)
    a, v = LIN(0, 2*pi, 49), LIN(0, 1, 36)
    R_ = np.interp(v, [0, .03, .60, .72, .78, .97, 1], [.20, .235, .235, .12, .085, .085, .10])
    t = np.where((v[:, None]*np.ones_like(a) > .16) & (v[:, None]*np.ones_like(a) < .48) & (np.abs(((a+pi/2+pi) % (2*pi))-pi) < 1.1), 1., 0.)[..., None]
    k = lin(c)*(1-t)+lin('#ece4d0')*t
    n.grid(np.stack([np.outer(R_, np.cos(a)), np.outer(R_, np.sin(a)), .78*v[:, None]*np.ones_like(a)], -1), np.clip(k, 0, 1), 'glass', flip=True)
    n.rods([(0, 0, .76)], [(0, 0, .90)], .075, '#a87c50', 'wood', 14)
    n.tube(np.array([(.10*math.cos(t), .10*math.sin(t), .72) for t in LIN(0, 2*pi, 21)]), .014, '#8a6a4a', 'cloth', 5, cap=False)
    put(n.bake(), x, y, z, 0, s)


def saturn(x, y, z, r=.6):
    """고리를 두른 토성."""
    z = clay.sky(x, y, z, r*1.35)
    n = Net(4)
    a, b = LIN(0, 2*pi, 81), LIN(-pi/2, pi/2, 41)
    band = np.interp(np.sin(b), LIN(-1, 1, 11), [.72, .86, .80, .98, .88, 1.06, .92, 1.02, .84, .92, .74])
    n.grid(np.stack([r*np.outer(np.cos(b), np.cos(a)), r*np.outer(np.cos(b), np.sin(a)), r*.94*np.sin(b)[:, None]*np.ones_like(a)], -1), np.clip(lin('#d8b47a')*band[:, None, None]*np.ones((41, 81, 3)), 0, 1), 'glaze', flip=False)
    q = LIN(1.32, 2.15, 20)
    e1, e2 = np.array((1, 0, -.22)), np.array((0, .92, .40))
    ring = np.interp(q, [1.32, 1.45, 1.6, 1.72, 1.76, 1.8, 2.0, 2.15], [.62, .95, .82, 1.0, .30, .88, .78, .55])
    G = r*(np.outer(q, np.cos(a))[..., None]*e1+np.outer(q, np.sin(a))[..., None]*e2)
    c = np.clip(lin('#c9a878')*ring[:, None, None]*np.ones((20, 81, 3)), 0, 1)
    n.grid(G, c, 'glaze', part=n.p+1, flip=False)
    n.grid(G-[0, 0, .012], c*.8, 'glaze', part=n.p, flip=True)
    ob = n.bake()
    ob.location = (x, y, z)
    ob['air'] = .6
    return ob


def sunball(x, y, z, r=.8, c='#e8942c', rays=14):
    """이글거리는 해. 불꽃 혀가 둘레를 감싼다."""
    z = clay.sky(x, y, z, r*1.62)
    n = Net(5)
    X_, Y_, T = np.array((1., 0, 0)), np.array(UPV, float), np.array(TOV, float)
    a, b = LIN(0, 2*pi, 91), LIN(-pi/2, pi/2, 45)
    f = fuzz(np.outer(np.cos(b), np.cos(a))*3+5, np.outer(np.cos(b), np.sin(a))*3+3, 1.4, 5, 3)
    n.grid(np.stack([r*np.outer(np.cos(b), np.cos(a)), r*np.outer(np.cos(b), np.sin(a)), r*np.sin(b)[:, None]*np.ones_like(a)], -1), np.clip(lin(c)*(.78+.55*f)[..., None]+lin('#fbe08a')*(np.clip(f-.55, 0, 1)*1.1)[..., None], 0, 1), 'glow', flip=False)
    for i in range(rays):
        t = 2*pi*i/rays
        L = r*(.52 if i % 2 else .34)
        P = []
        for k in range(9):
            u = k/8
            d = X_*math.cos(t+.34*u*(1 if i % 2 else -1))+Y_*math.sin(t+.34*u*(1 if i % 2 else -1))
            P.append(d*(r*.98+L*u))
        n.tube(np.array(P), [r*.13*(1-k/8)**.8+.004 for k in range(9)], ('#e8a03c', '#d8702c')[i % 2], 'glow', 10)
    ob = n.bake()
    ob.location = (x, y, z)
    ob['air'] = .8
    return ob


def deck(P, h=.16, w=.5, c='#9a7a58'):
    """물 위로 놓은 나무 널길."""
    n = Net(4)
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        d = np.array((x1-x0, y1-y0), float)
        L = np.linalg.norm(d)
        d /= L
        e = np.array((-d[1], d[0]))
        m = int((L+w)/.15)
        for i in range(m):
            q = -w*.5+(L+w)*(i+.5)/m
            p = np.array((x0, y0))+d*q
            n.box((p[0], p[1], h), ((.062, w*.5, .026) if abs(d[0]) > .5 else (w*.5, .062, .026)), mul(c, n.r.uniform(.80, 1.18)), 'wood', .008)
        for q in LIN(0, L, max(2, int(L/.7))):
            for k in (-1, 1):
                p = np.array((x0, y0))+d*q+e*k*w*.44
                n.rods([(p[0], p[1], -.05)], [(p[0], p[1], h+.02)], .035, mul(c, .7), 'wood', 8)
    n.bake()


def palette(x, y, z, s=1.0):
    """물감을 짠 나무 팔레트."""
    n = Net(3)
    X_, Y_, T = np.array((1., 0, 0)), np.array(UPV, float), np.array(TOV, float)
    a, q = LIN(0, 2*pi, 81), LIN(0, 1, 10)
    R_ = .36*(1+.16*np.cos(a-.5)-.20*np.exp(-((a-4.2)/.34)**2))
    G = np.outer(q, R_*np.cos(a)*1.15)[..., None]*X_+np.outer(q, R_*np.sin(a))[..., None]*Y_+T*.02
    n.grid(G, np.clip(lin('#a87c50')*(.82+.3*np.sin(G[..., 0:1]*50+3*np.sin(G[..., 2:3]*9))*.4), 0, 1), 'wood', flip=False)
    n.grid(G-T*.03, '#8a6240', 'wood', part=n.p, flip=True)
    for i, c in enumerate(('#b8303a', '#d8a83c', '#3f7098', '#3f7a4a', '#ece8e0', '#7a5ab0')):
        t = .1+i*.62
        n.ball(tuple(.23*math.cos(t)*1.1*X_+.23*math.sin(t)*Y_+T*.045), (.050, .050, .032), c, 'glaze', 9)
    ob = n.bake()
    ob['air'] = .4
    put(ob, x, y, z, 0, s)


def brush(x, y, z, s=1.0, c='#b8303a'):
    """물감 묻은 붓."""
    n = Net(3)
    n.rods([(-.10, 0, -.62)], [(.06, 0, .14)], .022, '#6a4428', 'wood', 9)
    n.rods([(.055, 0, .12)], [(.082, 0, .25)], .034, '#c9a03c', 'gold', 12)
    P = np.array([(.080, 0, .24), (.098, 0, .33), (.128, 0, .46)])
    n.tube(P, [.036, .046, .006], c, 'cloth', 11)
    put(n.bake(), x, y, z, 0, s)


def motherrock(x, y, z, s=1.0, c='#a89c8a'):
    """아기를 품에 안은 어머니 모습의 바위. 사람 꼴을 빚어 돌로 굳힌 것이라 결은 바위이고 윤곽은 사람이다."""
    import figures as FG
    petrify(lambda: FG.hanbok(x, y, z, s, 0, '#cfc6b6', '#b9ae9c', 0, ribbon='#bfb5a4'), c, 'granite', .75)
    a = Net(7)                                                   # 두 팔에 안긴 아기: 포대기에 싸인 머리와 몸
    U, V = LIN(0, 2*pi, 61), LIN(-pi/2, pi/2, 31)
    f = lambda q: .02*(fuzz(q[..., 0]*9+4, q[..., 1]*9+q[..., 2]*7, 1.5, 4, 5)-.5)

    def blobby(p, r, t):
        B_ = np.stack([np.outer(np.cos(V), np.cos(U)), np.outer(np.cos(V), np.sin(U)), np.sin(V)[:, None]*np.ones_like(U)], -1)
        G = B_*np.array(r)
        ca, sa = math.cos(t), math.sin(t)
        G = np.stack([G[..., 0]*ca-G[..., 2]*sa, G[..., 1], G[..., 0]*sa+G[..., 2]*ca], -1)
        G = G+B_*f(G)[..., None]*2+np.array(p)
        k = lin(c)*(.72+.5*fuzz(G[..., 0]*6, G[..., 2]*6+G[..., 1]*4, 1.6, 9, 4))[..., None]
        a.grid(G, np.clip(k, 0, 1), 'granite', flip=False)
    blobby((.10, -.46, .86), (.34, .20, .19), .20)
    blobby((-.24, -.50, .98), (.165, .150, .150), 0)
    a.tube(np.array(smooth([(.45, -.20, 1.05), (.44, -.56, .82), (.06, -.68, .74), (-.18, -.62, .80)], 6)), .085, mul(c, .95), 'granite', 14)
    put(a.bake(), x, y, z, 0, s)


def chapel(x, y, z, s=1.0, wall='#d8cdb8', roof='#8f4a34'):
    """산골의 작은 성당. 앞에 종탑이 솟고 뾰족지붕 끝에 십자가가 있다."""
    n = Net(5)
    n.box((0, .55, .06), (1.0, 1.35, .08), '#a59b8d', 'granite', .012)
    n.box((0, .65, .72), (.90, 1.20, .60), wall, 'plaster', .014)
    slate(n, 0, .65, 1.32, .90, 1.20, .82, roof, .12, 'y', wall)
    n.box((0, -.62, 1.02), (.42, .36, .92), wall, 'plaster', .012)                         # 종탑
    n.box((0, -.62, 1.98), (.48, .42, .05), mul(wall, .92), 'plaster', .010)
    n.box((0, -.62, 2.30), (.36, .30, .28), wall, 'plaster', .012)
    n.box((0, -.62, 2.60), (.42, .36, .04), mul(wall, .92), 'plaster', .010)
    a = np.array([(-.40, -.96, 2.64), (.40, -.96, 2.64), (.40, -.28, 2.64), (-.40, -.28, 2.64)])
    tip = np.array((0, -.62, 3.62))
    for i in range(4):                                           # 네모뿔 지붕, 기와 줄을 새긴다
        p, q = a[i], a[(i+1) % 4]
        U, V = np.meshgrid(LIN(0, 1, 26), LIN(0, 1, 40), indexing='ij')
        G = (p*(1-U)[..., None]+q*U[..., None])*(1-V)[..., None]+tip*V[..., None]
        k = lin(roof)*(.76+.34*((V*15) % 1)+.08*np.sin(np.floor(V*15)*2.1+np.floor(U*9)*1.7))[..., None]
        n.grid(G, np.clip(k, 0, 1), 'tile', flip=False)
    n.rods([tuple(tip-(0, 0, .05))], [tuple(tip+(0, 0, .40))], .026, '#c9a03c', 'gold', 8)
    n.rods([tuple(tip+(-.13, 0, .24))], [tuple(tip+(.13, 0, .24))], .026, '#c9a03c', 'gold', 8)
    for q in (-1, 1):
        n.box((q*.14, -.935, 2.30), (.085, .02, .18), '#3f342c', 'wood', .004)
        n.box((q*.365, -.62, 2.30), (.02, .13, .18), '#3f342c', 'wood', .004)
        for i in range(4):
            c = -.28+.52*i+.15
            n.box((q*.905, c, .80), (.014, .105, .27), '#4f7f98' if i % 2 else '#a8503a', 'glass', .003)
            n.box((q*.915, c, .50), (.022, .15, .022), '#efe6d4', 'plaster', .004)
            n.box((q*.915, c, .80), (.020, .008, .28), '#4f4a44', 'iron', .002)
    n.ball((0, -.90, 2.16), (.0, .0, .0), '#c9a03c', 'gold', 4)
    n.box((0, -.985, .48), (.20, .02, .36), '#5a3a24', 'wood', .006)                       # 문과 둥근 창
    n.tube(np.array([(-.24, -.99, .12), (-.24, -.99, .84)]+[(.24*-math.cos(t), -.99, .84+.20*math.sin(t)) for t in LIN(0, pi, 15)]+[(.24, -.99, .12)]), .034, '#efe6d4', 'plaster', 7)
    n.box((0, -1.005, .48), (.008, .01, .35), '#2f2218', 'wood', .001)
    rosewindow(n, 0, -.985, 1.44, .20, '#4f7f98')
    for i in range(3):
        n.box((0, -1.08-.10*i, .12-.035*i), (.36+.05*i, .06, .035), '#b0a694', 'granite', .006)
    put(n.bake(), x, y, z, 0, s)


def biggrapes(x, y, z, s=1.0, c='#5a3a78'):
    """사람보다 큰 포도송이와 잎."""
    n = Net(6)
    grapes(n, 0, 0, 2.28, 1.02, c, 8)
    P = np.array(smooth([(0, 0, 2.15), (.03, .02, 2.45), (.16, .02, 2.72)], 6))
    n.tube(P, LIN(.075, .055, len(P)), '#7a5a3a', 'wood', 10)
    for q in (-1, 1):
        n.tube(np.array(smooth([(.03, .02, 2.45), (q*.34, -.10, 2.62), (q*.55, -.16, 2.46), (q*.62, -.18, 2.30)], 6)), .020, '#7f9a4c', 'leaf', 6)
    put(n.bake(), x, y, z, 0, s)
    for q, t, k in ((-1, .35, .62), (1, -.30, .58)):             # 큼직한 포도잎
        mapleleaf(x+q*.50*s, y-.30*s, z+(1.42)*s, k*s, '#5f8f42', t, .9)


def crate(x, y, z, s=1.0, c='#5a3a78'):
    """포도를 담은 나무 상자."""
    n = Net(5)
    r = n.r
    for q in (-1, 1):
        for i in range(3):
            n.box((0, q*.27, .07+.115*i), (.42, .014, .045), mul('#a87c50', r.uniform(.8, 1.15)), 'wood', .006)
            n.box((q*.41, 0, .07+.115*i), (.014, .26, .045), mul('#a87c50', r.uniform(.8, 1.15)), 'wood', .006)
        for k in (-1, 1):
            n.box((q*.39, k*.25, .18), (.028, .028, .18), '#8a6240', 'wood', .006)
    n.box((0, 0, .02), (.40, .26, .015), '#8a6240', 'wood', .004)
    for i in range(95):
        a, b = r.uniform(-.36, .36), r.uniform(-.21, .21)
        n.ball((a, b, .30+.12*(1-(a/.4)**2)*(1-(b/.26)**2)*r.uniform(.2, 1)), .058, tuple(np.clip(lin(c)*r.uniform(.75, 1.4)+lin('#8a78a8')*.08, 0, 1)), 'glaze', 9)
    put(n.bake(), x, y, z, 0, s)


from models2 import *                                            # 둘째 묶음까지 M.이름 으로 쓴다
