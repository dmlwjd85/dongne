"""models9.py  순천, 평택, 삼척과 충남 도시들의 이름난 건물과 물건들. models8.py 끝에서 함께 불러온다."""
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
from models6 import course, ring


def watercan(x, y, z, s=1.0, rz=0.0, c='#4f94a8', tilt_=.42, seed=4):
    """기울여 물을 뿌리는 커다란 물뿌리개. 주둥이는 -X. (x, y, z)는 몸통 바닥 가운데."""
    def body():
        n = Net(seed)
        lathe_(n, [(0, 0), (.80, 0), (.84, .06), (.80, .12), (.76, 1.30), (.80, 1.36), (.78, 1.42), (.70, 1.42), (.68, 1.30)], c, 'glaze', seg=56, k=34)
        n.rods([(0, 0, 1.22)], [(0, 0, 1.25)], .69, '#7fc0d8', 'water', 40)
        for h in (.30, 1.10):
            n.tube(np.array([((.79-.028*h)*math.cos(t), (.79-.028*h)*math.sin(t), h) for t in LIN(0, 2*pi, 49)]), .030, mul(c, 1.25), 'glaze', 8)
        P = np.array(smooth([(-.70, 0, .28), (-1.15, 0, .55), (-1.55, 0, 1.12), (-1.86, 0, 1.52)], 8))
        n.tube(P, list(LIN(.20, .105, len(P))), mul(c, 1.05), 'glaze', 18)
        a = nrm(P[-1]-P[-3])
        n.rods([tuple(P[-1]-a*.02)], [tuple(P[-1]+a*.20)], .105, mul(c, 1.1), 'glaze', 24, r2=.31)
        n.rods([tuple(P[-1]+a*.20)], [tuple(P[-1]+a*.25)], .32, '#c8a03c', 'gold', 28)
        n.tube(np.array(smooth([(.72, 0, .42), (1.25, 0, .72), (1.20, 0, 1.45), (.55, 0, 1.78), (-.35, 0, 1.60), (-.62, 0, 1.38)], 8)), .075, mul(c, 1.15), 'glaze', 12)
        n.bake()
    pose(body, x, y, z, 0, -tilt_, rz, s)
    T = math.cos(tilt_), math.sin(tilt_)
    o = np.array((-2.06, 0, 1.80))
    w = np.array((o[0]*T[0]-o[2]*T[1], 0, o[0]*T[1]+o[2]*T[0]))*s
    w = np.array((w[0]*math.cos(rz), w[0]*math.sin(rz), w[2]))+(x, y, z)
    n = Net(seed+1)
    r = n.r
    for i in range(30):                                          # 물줄기
        a, q = 2*pi*i/30*2.4, .27*math.sqrt((i+.5)/30)*s
        u = np.array((-math.cos(rz), -math.sin(rz), 0))
        side = np.array((-u[1], u[0], 0))
        p0 = w+side*q*math.cos(a)+np.array((0, 0, 1))*q*math.sin(a)*.7
        Q = [p0+u*(.62*s*t+.10*s*t*math.sin(a))+side*(.55*q*math.cos(a)*t)+np.array((0, 0, -(p0[2]-.12)*t**1.7)) for t in LIN(0, 1, 12)]
        n.tube(np.array(Q), list(LIN(.018, .040, 12)*s), ('#a8d8ec', '#c8e8f4', '#8fc8e4')[i % 3], 'water', 6)
        n.ball(tuple(Q[-1]), (r.uniform(.05, .09)*s,)*3, '#e8f4f8', 'water', 7)
    n.bake()


def truckcrane(x, y, z, s=1.0, rz=0.0, c='#d8a03c', H_=3.6, reach=1.9, seed=4):
    """긴 팔을 뻗은 바퀴 달린 기중기. 팔은 -X 위로 뻗고 갈고리 끝 자리를 돌려준다."""
    from zoo import tyre
    n = Net(seed)
    n.box((0, 0, .42), (1.25, .46, .12), '#3a3e42', 'iron', .03)
    for q in (-1, 1):
        for a in (-.92, -.30, .42, .92):
            tyre(n, a, q*.42, .24)
    n.box((-.92, 0, .86), (.34, .44, .34), c, 'glaze', .06)
    n.box((-1.27, 0, .95), (.01, .36, .18), '#26343c', 'glass', .004)
    for q in (-1, 1):
        n.box((-.92, q*.445, .95), (.22, .01, .16), '#26343c', 'glass', .004)
    n.rods([(.30, 0, .54)], [(.30, 0, .68)], .40, '#2f3236', 'iron', 24)
    n.box((.45, 0, .98), (.62, .42, .30), c, 'glaze', .06)
    n.box((.95, 0, .95), (.18, .44, .26), '#4a4e52', 'iron', .04)
    n.box((.12, -.30, 1.10), (.24, .16, .26), mul(c, .9), 'glaze', .04)
    n.box((-.13, -.30, 1.15), (.01, .13, .18), '#26343c', 'glass', .004)
    a, b = np.array((.55, .05, 1.20)), np.array((-reach, .05, H_))
    d = nrm(b-a)
    u = nrm(np.cross(d, (0, 1, 0)))
    v = np.array((0, 1., 0))
    m = 13
    L = np.linalg.norm(b-a)
    C_ = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i, j in C_:
        n.tube(np.array([a+u*i*.13+v*j*.13, b+u*i*.06+v*j*.06]), .026, c, 'iron', 6)
    for k in range(m):
        t0, t1 = k/m, (k+1)/m
        w0, w1 = .13-.07*t0, .13-.07*t1
        for q in range(4):
            i, j = C_[q]
            i2, j2 = C_[(q+1) % 4]
            n.rods([tuple(a+d*L*t0+u*i*w0+v*j*w0)], [tuple(a+d*L*t1+u*i2*w1+v*j2*w1)], .013, mul(c, .92), 'iron', 4)
    n.tube(np.array([a+(-.15, 0, .10), a+d*L*.36]), .055, '#c8ccd0', 'iron', 9)
    n.tube(np.array([b, b+(0, 0, -.42)]), .012, '#2a2c2e', 'iron', 4)
    n.ball(tuple(b), (.10, .10, .10), '#3a3e42', 'iron', 12)
    n.box((b[0], b[1], b[2]-.48), (.06, .05, .08), '#c8a03c', 'iron', .02)
    for q in (-1, 1):
        for a_ in (-.70, .98):
            n.box((a_, q*.72, .30), (.06, .22, .04), '#4a4e52', 'iron', .01)
            n.rods([(a_, q*.88, .05)], [(a_, q*.88, .32)], .035, '#c8ccd0', 'iron', 7)
            n.box((a_, q*.88, .03), (.11, .11, .03), '#2f3236', 'iron', .01)
    put(n.bake(), x, y, z, rz, s)
    e = b+(0, 0, -.56)
    return (x+s*(e[0]*math.cos(rz)-e[1]*math.sin(rz)), y+s*(e[0]*math.sin(rz)+e[1]*math.cos(rz)), z+s*e[2])


def hangstone(x, y, z, top, w=1.25, h=.42, d=.75, seed=6, c='#a89c88'):
    """밧줄에 매달려 들려 가는 덮개돌. top은 갈고리 자리."""
    n = Net(seed)
    rocky(n, c, smooth([(x-w, y, z), (x-.2*w, y-.04, z+.05), (x+w, y, z)], 7), [q*d for q in (.55, .85, .96, 1.0, 1.02, 1.0, .98, .96, .94, .92, .88, .80, .70, .62, .52)][:len(smooth([(x-w, y, z), (x-.2*w, y-.04, z+.05), (x+w, y, z)], 7))], 0, seed, h/d, '#7f9a5a', .20, 7)
    for a in (-.55, .55):
        T = LIN(0, 2*pi, 33)
        n.tube(np.array([(x+a*w, y+(d+.06)*math.cos(t), z+(h+.08)*math.sin(t)) for t in T]), .045, '#c8a868', 'cloth', 8)
        n.tube(np.array([(x+a*w, y, z+h+.06), top]), .030, '#c8a868', 'cloth', 7)
    n.bake()


def mudskipper(x, y, z, s=1.0, rz=0.0, c='#6a7458'):
    """튀어나온 눈과 활짝 편 등지느러미, 푸른 점무늬의 짱뚱어. 머리는 -X."""
    n = Net(4)
    P = np.array(smooth([(-.92, 0, .30), (-.55, 0, .36), (.10, 0, .28), (.70, 0, .20), (1.15, 0, .20)], 9))
    T = LIN(0, 1, len(P))
    from models8 import sweep
    dots = lambda t, a: (np.hypot(((t*17) % 1-.5), ((a*9/pi+(np.floor(t*17) % 2)*.5) % 1-.5)*.8) < .22)
    def paint(t, a):
        k = lin(c)[None, None]*(.75+.32*np.sin(a))[..., None]
        k = np.where(dots(t, a)[..., None], lin('#7fd0e0'), k)
        return np.where((np.sin(a) < -.45)[..., None], lin('#c8c0a0'), k)
    sweep(n, P, [.17, .27, .28, .24, .17, .09, .05], paint, 'glaze', .95)
    for q in (-1, 1):                                            # 눈
        n.ball((-.72, q*.13, .62), (.115, .10, .115), mul(c, 1.1), 'glaze', 14)
        n.ball((-.77, q*.17, .64), (.075, .07, .085), '#f0ead8', 'bead', 12)
        n.ball((-.82, q*.20, .65), (.040, .040, .050), '#141212', 'bead', 9)
    n.tube(np.array([(-1.06, .16*math.cos(t), .26+.03*math.sin(t)) for t in LIN(pi, 2*pi, 9)]), .016, mul(c, .4), 'glaze', 5)
    def fin(base, tips, col, flip):
        A, C_ = np.array(smooth(base, 6)), np.array(smooth(tips, 6))
        m = min(len(A), len(C_))
        V = LIN(0, 1, 9)
        G = A[:m, None, :]*(1-V)[None, :, None]+C_[:m, None, :]*V[None, :, None]
        U = np.broadcast_to(LIN(0, 1, m)[:, None], (m, 9))
        t = np.where((np.abs(((U*10) % 1)-.5) > .36)[..., None], lin(col)*.6, lin(col)*1.05)
        t = np.where((np.hypot((U*10) % 1-.5, (V[None]*3) % 1-.5) < .20)[..., None], lin('#8fe0ec'), t)
        n.grid(G, np.clip(t, 0, 1), 'cloth', flip=flip)
        n.grid(G, np.clip(t*.8, 0, 1), 'cloth', flip=not flip)
    fin([(-.45, 0, .60), (-.25, 0, .58), (-.02, 0, .53)], [(-.42, .02, 1.22), (-.12, .03, 1.34), (.22, .02, 1.02)], '#4a6a7a', True)
    fin([(.12, 0, .50), (.45, 0, .42), (.92, 0, .30)], [(.22, .02, .92), (.66, .03, .84), (1.12, .02, .54)], '#4a6a7a', True)
    fin([(1.02, 0, .30), (1.08, 0, .20), (1.02, 0, .10)], [(1.52, .0, .52), (1.62, 0, .22), (1.50, 0, -.02)], '#5a7a86', True)
    for q in (-1, 1):
        n.tube(np.array(smooth([(-.42, q*.22, .22), (-.50, q*.40, .14), (-.62, q*.56, .02)], 5)), list(LIN(.10, .05, 11)), mul(c, .95), 'glaze', 10)
        n.ball((-.66, q*.60, .03), (.17, .11, .03), '#5a7a86', 'cloth', 12)
    put(n.bake(), x, y, z, rz, s)


def inkbrush(a, b, r=.10):
    """먹을 듬뿍 머금은 큰 붓. a는 붓끝, b는 자루 끝."""
    n = Net(3)
    a, b = np.array(a, float), np.array(b, float)
    d = nrm(b-a)
    L = np.linalg.norm(b-a)
    P = [a+d*t for t in (0, .10*L, .22*L, .30*L)]
    n.tube(np.array(smooth(P, 6)), list(np.interp(LIN(0, 1, len(smooth(P, 6))), [0, .25, .7, 1], [r*.12, r*1.25, r*1.7, r*1.15])), '#26221f', 'hair', 16)
    n.rods([tuple(a+d*.29*L)], [tuple(a+d*.34*L)], r*1.35, '#c8a03c', 'gold', 16)
    n.rods([tuple(a+d*.33*L)], [tuple(b)], r, '#a87848', 'wood', 14)
    for t in (.48, .64, .80):
        n.rods([tuple(a+d*(t-.008)*L)], [tuple(a+d*(t+.008)*L)], r*1.14, '#8a5c34', 'wood', 14)
    n.ball(tuple(b), (r*1.1,)*3, '#8a5c34', 'wood', 10)
    n.bake()


def groundpaper(z, x, y, w, h, text, rz=0.0, seed=4, font='/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc', ink='#201c1a', seal=True):
    """바닥에 펼친 긴 화선지와 붓글씨."""
    from PIL import Image, ImageDraw, ImageFont
    n = Net(seed)
    m = 260
    U, V = np.meshgrid(LIN(-1, 1, m), LIN(-1, 1, int(m*h/w)), indexing='ij')
    im = Image.new('L', (int(400*w/h), 400), 0)
    f = ImageFont.truetype(font, 300, index=1)
    b = f.getbbox(text)
    ImageDraw.Draw(im).text((im.width/2-(b[0]+b[2])/2, 200-(b[1]+b[3])/2), text, fill=255, font=f)
    A = np.array(im)/255.
    f_ = fuzz(U*6, V*6, 1.5, 4, seed)
    dx, dy = 5*np.sin(V*9+f_*3), 5*np.sin(U*11+f_*3)
    I = A[np.clip(((1-V)/2*399+dy).astype(int), 0, 399), np.clip(((U+1)/2*(im.width-1)+dx).astype(int), 0, im.width-1)]
    t = lin('#f0e8d6')*(.86+.18*f_)[..., None]
    dry = fuzz(U*16, V*3, 1.3, 4, seed+5) > .80
    t = np.where(((I > .5) & ~dry)[..., None], lin(ink), t)
    if seal:
        t = np.where(((np.abs(U-.90) < .045) & (np.abs(V+.62) < .045*w/h))[..., None], lin('#b8302a'), t)
    X, Y = w*U, h*V
    Xr, Yr = x+X*math.cos(rz)-Y*math.sin(rz), y+X*math.sin(rz)+Y*math.cos(rz)
    Z = np.vectorize(lambda a_, b_: float(z(a_, b_)))(Xr[::8, ::8], Yr[::8, ::8]).max()+.09+.018*np.sin(U*7)
    n.grid(np.stack([Xr, Yr, Z], -1), np.clip(t, 0, 1), 'cloth', flip=False)
    n.bake()
    for q in (-1, 1):
        n = Net(3)
        c0, c1 = (x+q*w*math.cos(rz)+h*math.sin(rz), y+q*w*math.sin(rz)-h*math.cos(rz)), (x+q*w*math.cos(rz)-h*math.sin(rz), y+q*w*math.sin(rz)+h*math.cos(rz))
        n.tube(np.array([(*c0, Z.max()+.04), (*c1, Z.max()+.04)]), .07, '#7a4a2c', 'wood', 12)
        n.bake()


def mudsled(x, y, z, s=1.0, rz=0.0, coat='#c86a7a'):
    """한 무릎을 널에 얹고 갯벌을 미끄러지는 뻘배와 꼬막 잡는 아주머니. 앞은 -X."""
    n = Net(4)
    U, V = np.meshgrid(LIN(0, 1, 40), LIN(-1, 1, 9), indexing='ij')
    X = -1.65+3.0*U
    Z = .10+.62*np.clip(1-U/.30, 0, 1)**2
    W_ = .27*np.interp(U, [0, .08, .25, 1], [.45, .80, 1, .95])
    f = fuzz(U*2, V*3, 1.5, 4, 4)
    c = lin('#a87848')*(.66+.55*f)[..., None]
    n.grid(np.stack([X, W_*V, Z], -1), np.clip(c, 0, 1), 'wood', flip=False)
    n.grid(np.stack([X, W_*V, Z-.06], -1), '#7a5232', 'wood', flip=True)
    for q in (-1, 1):
        n.tube(np.stack([X[:, 0], W_[:, 0]*q, Z[:, 0]-.03], 1), .042, '#8a5c38', 'wood', 7)
    n.box((-.78, 0, .34), (.30, .24, .20), '#3f78a8', 'glaze', .04)
    r = n.r
    for i in range(46):
        n.ball((-.78+r.uniform(-.25, .25), r.uniform(-.19, .19), .53+r.uniform(0, .13)), (.062, .054, .048), ('#8a6a50', '#a8886a', '#6a5040')[i % 3], 'stone', 8)
    put(n.bake(), x, y, z, rz, s)
    a, b = math.cos(rz), math.sin(rz)
    char(x+s*.32*a, y+s*.32*b, z+.10*s, s*1.0, rz-.35, coat, 'bun', hands=((-.62, -.44, .96), (.02, -.56, .92)), pants='#4a5a4a', vest='#e0b03c', hair='#3a2c28')


def spiralhill(x, y, z, R_=2.0, H_=2.1, turns=3.2, seed=4, way='#d8c49a', green='#5f9a3e'):
    """꼭대기까지 길이 빙글빙글 감아 오르는 풀 언덕."""
    n = Net(seed)
    A, Q = np.meshgrid(LIN(0, 2*pi, 260), LIN(0, 1, 170), indexing='ij')
    t = turns*Q-A/(2*pi)
    k = np.floor(t)
    f = t-k
    sm = np.clip((f-.42)/.58, 0, 1)
    sm = sm*sm*(3-2*sm)
    h = 1-np.clip((k+sm+A/(2*pi)), 0, turns)/turns
    h = np.clip(h, 0, 1)*(1-.0*Q)
    g = fuzz(np.cos(A)*Q*6, np.sin(A)*Q*6, 1.7, 5, seed)
    path = (f < .40) & (Q < .97)
    c = np.where(path[..., None], lin(way)*(.80+.3*g)[..., None], lin(green)*(.62+.6*g)[..., None])
    rim = (np.abs(f-.41) < .05) | ((f > .97))
    c = np.where((rim & ~path)[..., None], lin('#7fb050')*(.8+.3*g)[..., None], c)
    G = np.stack([x+R_*Q*np.cos(A), y+R_*Q*np.sin(A)*.92, z+H_*h-.02], -1)
    n.grid(G, np.clip(c, 0, 1), 'grass', flip=True)
    r = n.r
    for i in range(130):
        a, q = r.uniform(0, 2*pi), r.uniform(.12, .96)
        tt = turns*q-a/(2*pi)
        ff = tt-math.floor(tt)
        if ff < .46:
            continue
        s_ = np.clip((ff-.42)/.58, 0, 1)
        s_ = s_*s_*(3-2*s_)
        hh = max(0, 1-(math.floor(tt)+s_+a/(2*pi))/turns)
        n.ball((x+R_*q*math.cos(a), y+R_*q*math.sin(a)*.92, z+H_*hh+.05), (.055, .055, .050), ('#d8687a', '#e8c04a', '#ece4ee', '#a86ab8')[i % 4], 'cloth', 7)
    n.bake()


def carcarrier(x, y, z, s=1.0, rz=0.0, c='#3f7a5a', top='#ece8de', seed=4):
    """자동차 수천 대를 싣는 네모반듯한 큰 배. 옆구리 문이 부두로 내려온다. 뱃머리는 -X."""
    n = Net(seed)
    L, W_, H_ = 2.75, .78, 1.75
    U, V = np.meshgrid(LIN(-1, 1, 120), LIN(0, 1, 60), indexing='ij')
    w = W_*np.interp(U, [-1, -.97, -.90, -.74, .93, 1], [.04, .34, .66, 1, 1, .92])*np.interp(V, [0, .16, .30, 1], [.80, .94, 1, 1])
    f = fuzz(U*8, V*4, 1.5, 4, seed)
    for q in (-1, 1):
        t = np.where((V < .13)[..., None], lin('#a8382c'), np.where((V < .52)[..., None], lin(c), lin(top)))*(.86+.20*f)[..., None]
        t = np.where((np.abs(V-.52) < .010)[..., None], lin('#e0b03c'), t)
        port = (np.abs(((U*17) % 1)-.5) < .16) & (np.abs(V-.86) < .030)
        t = np.where(port[..., None], lin('#26343c'), t)
        seam = (np.abs(((U*11) % 1)-.5) > .488) & (V > .54)
        t = np.where(seam[..., None], t*.78, t)
        n.grid(np.stack([L*U-.16*np.clip(-U-.75, 0, 1)*V*4, q*w, H_*V], -1), np.clip(t, 0, 1), 'glaze', flip=q > 0)
    n.grid(np.stack([np.repeat(L*U[:, -1:]-.16*np.clip(-U[:, -1:]-.75, 0, 1)*4, 2, 1), np.concatenate([-w[:, -1:], w[:, -1:]], 1), np.full((120, 2), H_)], -1), shade(top, np.full((120, 2), .92)), 'plaster', flip=False)
    n.box((L-.02, 0, H_*.52), (.02, W_*.9, H_*.48), mul(c, .8), 'glaze', .01)
    n.box((-L*.70, 0, H_+.17), (.30, W_*.98, .17), top, 'plaster', .03)
    n.box((-L*.70-.31, 0, H_+.20), (.01, W_*.9, .07), '#26343c', 'glass', .004)
    n.box((-L*.70, -W_*.985, H_+.20), (.26, .01, .07), '#26343c', 'glass', .004)
    for i in range(9):
        n.box((-.95+.42*i, 0, H_+.05), (.10, .42, .06), '#c8c4ba', 'plaster', .02)
        n.rods([(-.95+.42*i, .30, H_+.10)], [(-.95+.42*i, .30, H_+.20)], .05, '#8a9094', 'iron', 10)
    n.rods([(L*.70, .2, H_)], [(L*.70, .2, H_+.55)], .15, c, 'glaze', 20)
    n.rods([(L*.70, .2, H_+.48)], [(L*.70, .2, H_+.57)], .16, '#2f3134', 'iron', 20)
    n.rods([(-L*.70, 0, H_+.34)], [(-L*.70, 0, H_+.95)], .025, '#8f9498', 'iron', 6)
    a0, a1 = .55, 1.45                                           # 옆구리 문과 비탈길
    n.box(((a0+a1)/2, -W_-.004, .66), ((a1-a0)/2, .02, .36), '#1f2426', 'iron', .01)
    G = np.stack(np.meshgrid(LIN(a0, a1, 8), LIN(0, 1, 14), indexing='ij'), -1)
    g = np.stack([G[..., 0], -W_-1.35*G[..., 1], .30-.24*G[..., 1]], -1)
    t = np.where((np.abs(((G[..., 1]*10) % 1)-.5) > .38)[..., None], lin('#5a5e62'), lin('#8a8f94'))
    n.grid(g, t, 'iron', flip=True)
    n.grid(g-np.array((0, 0, .05)), '#3a3e42', 'iron', flip=False)
    for q in (a0, a1):
        n.tube(np.array([(q, -W_-.02, .98), (q, -W_-1.30, .10)]), .014, '#c8ccd0', 'iron', 5)
    put(n.bake(), x, y, z, rz, s)


def windsurf(x, y, z, s=1.0, rz=0.0, cols=('#c8443a', '#e8c04a', '#3f78a8', '#ece8e0'), coat='#26282b', hair='#2c2426', hat='tails'):
    """돛을 당기며 물살을 가르는 윈드서핑."""
    n = Net(4)
    U, V = np.meshgrid(LIN(0, 1, 40), LIN(0, 2*pi, 29), indexing='ij')
    w = .34*np.sin(np.clip(.06+U*.94, 0, 1)*pi)**.45
    Z = .10+.36*np.clip(1-U/.28, 0, 1)**2
    c = np.where((np.abs(((U*5) % 1)-.5) > .30)[..., None], lin(cols[1]), lin(cols[3]))
    n.grid(np.stack([-1.6+3.1*U, w*np.cos(V), Z+.075*np.sin(V)], -1), c, 'glaze', flip=False)
    a, top, clew = np.array((.10, .02, .16)), np.array((.62, .28, 3.05)), np.array((1.72, .10, 1.12))
    mast = np.array(smooth([a, (.18, .10, 1.55), top], 12))
    n.tube(mast, list(LIN(.045, .022, len(mast))), '#26282b', 'iron', 9)
    T = LIN(0, 1, len(mast))
    edge = np.stack([a*(1-t)**2+2*t*(1-t)*(clew*1.05+np.array((.45, 0, -.10)))+top*t**2 for t in T])
    q = LIN(0, 1, 26)
    G = mast[:, None, :]*(1-q)[None, :, None]+edge[:, None, :]*q[None, :, None]
    G[..., 1] -= .30*np.sin(q*pi)[None]*np.sin(T*pi)[:, None]
    band = np.floor(T*7).astype(int) % 4
    t = np.stack([lin(k) for k in cols])[band][:, None, :]*np.ones((1, 26, 1))
    win = (np.abs(T[:, None]-.36) < .09) & (np.abs(q[None]-.5) < .32)
    t = np.where(win[..., None], lin('#a8d0dc'), t)
    t = np.where((np.abs(((T*7) % 1)-.5) > .46)[:, None, None], t*.6, t)
    n.grid(G, np.clip(t, 0, 1), 'cloth', flip=True)
    n.grid(G+np.array((0, .02, 0)), np.clip(t*.8, 0, 1), 'cloth', flip=False)
    n.tube(np.array(smooth([(.17, .04, 1.30), (.75, -.38, 1.25), (1.62, .02, 1.22)], 8)), .030, '#c8ccd0', 'iron', 7)
    put(n.bake(), x, y, z, rz, s)
    ca, sa = math.cos(rz), math.sin(rz)
    f = lambda a_, b_: (x+s*(a_*ca-b_*sa), y+s*(a_*sa+b_*ca))
    pose(lambda: char(0, 0, 0, 1.05, .35, coat, hat, hands=((-.06, -.56, 1.05), (.64, -.42, 1.10)), pants='#3f78a8', hair=hair, trad=False), *f(-.34, -.12), z+.16*s, 0, -.20, rz, s)


def glasspyramid(x, y, z, s=1.0, seed=4):
    """마름모 유리를 촘촘히 이어 붙인 뾰족한 집."""
    n = Net(seed)
    W_, H_ = 1.75, 2.75
    C_ = [(-W_, -W_*.86), (W_, -W_*.86), (W_, W_*.86), (-W_, W_*.86)]
    for i in range(4):
        a, b = np.array((*C_[i], .22)), np.array((*C_[(i+1) % 4], .22))
        o = np.array((0, 0, H_))
        U, V = np.meshgrid(LIN(0, 1, 110), LIN(0, 1, 90), indexing='ij')
        G = a[None, None]*(1-V)[..., None]*(1-U)[..., None]+b[None, None]*(1-V)[..., None]*U[..., None]+o[None, None]*V[..., None]
        q = (U-.5)*(1-V)
        m1, m2 = np.abs((((q*2+V)*7) % 1)-.5), np.abs((((q*2-V)*7) % 1)-.5)
        fr = (m1 > .455) | (m2 > .455) | (V < .02)
        cell = np.sin(np.floor((q*2+V)*7)*12.7+np.floor((q*2-V)*7)*7.3+i)
        t = np.where(fr[..., None], lin('#e4eaec'), np.where((cell > .78)[..., None], lin('#f4e2ae'), lin('#7fb0c4')*(.72+.32*(cell*.5+.5)+.25*V)[..., None]))
        n.grid(G, np.clip(t, 0, 1), 'glaze', flip=False)
        n.tube(np.array([a, o]), .035, '#e4eaec', 'iron', 7)
    n.box((0, 0, .10), (W_+.25, W_*.86+.25, .11), '#c8c0b0', 'granite', .03)
    n.box((0, -W_*.86-.06, .52), (.36, .16, .32), '#d8dee0', 'plaster', .03)
    n.box((0, -W_*.86-.23, .48), (.24, .01, .27), '#3f6a78', 'glass', .006)
    n.ball((0, 0, H_+.03), (.07, .07, .09), '#e0b03c', 'gold', 10)
    put(n.bake(), x, y, z, 0, s)


def gimbap(n, x, y, z, r=.34, h=.20, seed=4, lean=0.0):
    """위를 보게 놓은 김밥 한 알."""
    n.rods([(x, y, z)], [(x, y, z+h)], r, '#1f2a22', 'cloth', 30)
    A, Q = np.meshgrid(LIN(0, 2*pi, 49), LIN(0, 1, 26), indexing='ij')
    X, Y = Q*np.cos(A), Q*np.sin(A)
    f = fuzz(X*7+x, Y*7+y, 1.3, 4, seed)
    t = lin('#f0ece2')*(.80+.28*f)[..., None]
    t = np.where((Q > .90)[..., None], lin('#26332a'), t)
    for px, py, sx, sy, c in ((-.20, .10, .20, .17, '#e8c040'), (.18, .16, .17, .17, '#c85a4a'), (.05, -.20, .22, .13, '#d8742c'), (-.24, -.16, .13, .13, '#5f8a3e'), (.26, -.10, .11, .15, '#e8d890')):
        t = np.where((((X-px)/sx)**2+((Y-py)/sy)**2 < 1)[..., None], lin(c)*(.82+.3*f)[..., None], t)
    n.grid(np.stack([x+r*X, y+r*Y, z+h+.012-.01*Q], -1), np.clip(t, 0, 1), 'skin', flip=True)


def lunchbox(x, y, z, s=1.0, seed=4):
    """김밥과 과일, 달걀을 담은 커다란 나무 도시락."""
    n = Net(seed)
    r = n.r
    W_, D_ = 1.75, 1.05
    n.box((0, 0, .08), (W_, D_, .08), '#a87848', 'wood', .03)
    for q in (-1, 1):
        n.box((q*W_, 0, .30), (.07, D_+.07, .30), '#c08a54', 'wood', .03)
        n.box((0, q*D_, .30), (W_+.07, .07, .30), '#c08a54', 'wood', .03)
    n.box((.42, 0, .27), (.045, D_, .25), '#b07c48', 'wood', .01)
    n.box((1.08, .05, .27), (.62, .045, .25), '#b07c48', 'wood', .01)
    for i in range(3):
        for j in range(3):
            gimbap(n, -1.36+.62*i, -.66+.64*j, .16+.03*(i+j), .305, .26, seed+i*3+j)
    for i in range(3):
        for j in range(2):                                       # 유부초밥
            c = (.72+.36*i, .36+.38*j, .34)
            n.ball(c, (.17, .16, .15), '#c88a3c', 'skin', 14)
            n.ball((c[0], c[1], c[2]+.09), (.13, .12, .08), '#f0ece2', 'skin', 12)
            n.ball((c[0], c[1], c[2]+.16), (.03, .03, .02), '#2f3a30', 'skin', 6)
    for i, (a, b, c) in enumerate(((.66, -.35, '#c8283c'), (.98, -.30, '#c8283c'), (.80, -.68, '#c8283c'), (1.14, -.66, '#6a4a8a'), (1.34, -.44, '#6a4a8a'), (1.42, -.76, '#6a4a8a'), (1.52, -.26, '#e8a03c'))):
        n.ball((a, b, .34), (.155, .145, .16), c, 'glaze', 14)
        if i < 3:
            for k in range(5):
                n.ball((a+.09*math.cos(2*pi*k/5), b+.09*math.sin(2*pi*k/5), .48), (.06, .035, .015), '#5f9a3e', 'leaf', 7)
    put(n.bake(), x, y, z, 0, s)


def marionette(x, y, z, s=1.0, seed=4, coat='#c8443a'):
    """줄에 매달려 춤추는 커다란 나무 꼭두각시."""
    n = Net(seed)
    w = '#c89a68'
    n.ball((0, 0, 2.42), (.40, .37, .43), w, 'wood', 30)
    n.ball((0, -.40, 2.38), (.055, .12, .055), '#c8443a', 'glaze', 12)
    for q in (-1, 1):
        n.ball((q*.15, -.335, 2.50), (.062, .035, .080), '#1c1a1a', 'bead', 10)
        n.ball((q*.24, -.30, 2.30), (.075, .03, .055), '#d8785a', 'cloth', 10)
        n.tube(np.array([(q*.07, -.385, 2.24), (q*.07, -.38, 2.06)]), .010, mul(w, .4), 'wood', 4)
        n.ball((q*.42, 0, 2.40), (.06, .08, .10), w, 'wood', 10)
    n.tube(np.array([(.16*(u-.5)*2, -.375+.03*abs(u-.5), 2.215+.035*(2*(u-.5))**2) for u in LIN(0, 1, 9)]), .018, '#5a2a20', 'wood', 5)
    lathe_(n, [(.44, 0), (.42, .06), (.30, .30), (.16, .62), (.04, .86), (0, .88)], '#3f78a8', 'cloth', o=(0, .02, 2.66), seg=36, k=20)
    n.ball((0, .02, 3.56), (.09, .09, .09), '#e0b03c', 'cloth', 10)
    n.tube(np.array([(.43*math.cos(t), .02+.41*math.sin(t), 2.70) for t in LIN(0, 2*pi, 33)]), .045, '#e0b03c', 'cloth', 8)
    lathe_(n, [(.20, .98), (.36, 1.05), (.40, 1.40), (.36, 1.75), (.18, 1.92), (.10, 1.98)], coat, 'cloth', seg=36, k=24)
    for k in range(3):
        n.ball((0, -.385+.02*k, 1.70-.24*k), (.045, .02, .045), '#e0b03c', 'gold', 9)
    J = {'sh': [(-.42, 0, 1.76), (.42, 0, 1.76)], 'el': [(-.82, -.08, 1.98), (.86, -.10, 1.46)], 'ha': [(-.96, -.22, 2.52), (1.10, -.26, 1.86)],
         'hp': [(-.18, 0, 1.00), (.18, 0, 1.00)], 'kn': [(-.30, -.20, .55), (.46, -.32, .72)], 'ft': [(-.26, -.06, .08), (.78, -.30, .36)]}
    for i in (0, 1):
        for a, b, r_, c in (('sh', 'el', .095, coat), ('el', 'ha', .080, coat), ('hp', 'kn', .110, '#34507a'), ('kn', 'ft', .092, w)):
            p, q = np.array(J[a][i]), np.array(J[b][i])
            n.tube(np.array([p, (p+q)/2, q]), [r_*.86, r_*1.12, r_*.80], c, 'wood' if c == w else 'cloth', 14)
        for k in ('el', 'kn', 'sh', 'hp'):
            n.ball(J[k][i], (.105,)*3, '#a87848', 'wood', 12)
        n.ball(J['ha'][i], (.115, .10, .13), w, 'wood', 13)
        p = J['ft'][i]
        n.ball((p[0], p[1]-.10, p[2]), (.12, .22, .09), '#5a3a28', 'glaze', 13)
    T = 4.35                                                     # 손잡이 막대와 줄
    n.tube(np.array([(-1.05, -.10, T), (1.05, -.10, T+.10)]), .055, '#8a5c38', 'wood', 9)
    n.tube(np.array([(0, -.70, T+.02), (0, .55, T+.10)]), .055, '#8a5c38', 'wood', 9)
    for a, b in ((J['ha'][0], (-.98, -.10, T)), (J['ha'][1], (.98, -.10, T+.09)), (J['kn'][0], (-.42, -.10, T+.03)), (J['kn'][1], (.42, -.10, T+.07)), ((-.40, 0, 2.56), (0, .45, T+.09)), ((.40, 0, 2.56), (0, -.6, T+.03))):
        n.tube(np.array([a, b]), .010, '#e8e2d4', 'cloth', 4)
    put(n.bake(), x, y, z, 0, s)


def burger(x, y, z, s=1.0, seed=4):
    """층층이 쌓은 커다란 햄버거."""
    n = Net(seed)
    r = n.r
    lathe_(n, [(0, 0), (1.05, 0), (1.18, .10), (1.16, .30), (1.02, .36), (0, .37)], '#c88a48', 'skin', seg=60, k=24, wob=.02)
    A, V = np.meshgrid(LIN(0, 2*pi, 180), LIN(0, 1, 9), indexing='ij')
    for h, c, amp, R_ in ((.40, '#7fb04a', .10, 1.30), (1.10, '#8fbe58', .09, 1.28)):
        q = R_*(.55+.45*V)
        zz = h+amp*np.sin(A*13+np.sin(A*5)*2)*V**1.5
        t = lin(c)*(.72+.42*fuzz(A*4, V*4, 1.4, 4, 3))[..., None]
        n.grid(np.stack([q*np.cos(A), q*np.sin(A), zz], -1), np.clip(t, 0, 1), 'leaf', flip=False)
        n.grid(np.stack([q*np.cos(A), q*np.sin(A), zz-.04], -1), np.clip(t*.7, 0, 1), 'leaf', flip=True)
    lathe_(n, [(0, .42), (1.10, .42), (1.17, .52), (1.15, .72), (1.02, .78), (0, .79)], '#6a4028', 'soil', seg=60, k=20, wob=.05)
    G = np.array([[(-1.22, -1.22, .80), (1.22, -1.22, .80)], [(-1.22, 1.22, .80), (1.22, 1.22, .80)]], float)
    U, V = np.meshgrid(LIN(-1, 1, 41), LIN(-1, 1, 41), indexing='ij')
    q = np.hypot(U*1.02, V*1.02)*1.22
    n.grid(np.stack([1.02*U*1.05, 1.02*V*1.05, .84-.30*np.clip(q-1.02, 0, 1)], -1), '#f0b83c', 'glaze', flip=False)
    n.grid(np.stack([1.02*U*1.05, 1.02*V*1.05, .80-.30*np.clip(q-1.02, 0, 1)], -1), '#d89a2c', 'glaze', flip=True)
    for i in range(5):
        a = 2*pi*i/5+.3
        n.rods([(.56*math.cos(a), .56*math.sin(a), .88)], [(.56*math.cos(a), .56*math.sin(a), 1.02)], .50, '#c83a2c', 'glaze', 26)
    lathe_(n, [(1.02, 1.16), (1.17, 1.22), (1.20, 1.40), (1.08, 1.72), (.76, 1.98), (.36, 2.10), (0, 2.13)], '#d09450', 'skin', seg=64, k=34, wob=.015)
    for _ in range(95):
        a, v = r.uniform(0, 2*pi), r.uniform(.05, .85)
        q = 1.10*math.sin(v*pi/2)
        h = 2.12-.92*(1-math.cos(v*pi/2))**1.1*.86
        n.ball((q*math.cos(a), q*math.sin(a), h+.015), (.040, .026, .020), '#f4ecd4', 'skin', 6)
    put(n.bake(), x, y, z, 0, s)


def boatbridge(x0, x1, y, z, m=5, seed=4):
    """배를 나란히 묶고 널빤지를 깐 배다리."""
    from goods import hull
    L = (x1-x0)/m
    for i in range(m):
        n = Net(seed+i)
        hull(n, 1.15, .36, .42, ('#8a5a38', '#7a4e30', '#9a6a44')[i % 3], '#a87c50')
        put(n.bake(), x0+L*(i+.5), y, z, pi/2, 1.0)
    n = Net(seed)
    r = n.r
    k = int((x1-x0)/.17)
    for i in range(k):
        n.box((x0+(x1-x0)*(i+.5)/k, y+r.uniform(-.03, .03), z+.52), (.075, .46, .030), shade('#c09a68', np.float32(r.uniform(.8, 1.12))), 'wood', .01, r.uniform(-.03, .03))
    for q in (-1, 1):
        for i in range(m+1):
            n.rods([(x0+L*i, y+q*.44, z+.40)], [(x0+L*i, y+q*.44, z+1.05)], .035, '#7a5638', 'wood', 7)
        for h in (.78, 1.0):
            P = [(x0+(x1-x0)*t, y+q*.44, z+h-.05*abs(math.sin(pi*m*t))) for t in LIN(0, 1, 61)]
            n.tube(np.array(P), .020, '#c8a868', 'cloth', 5)
    n.bake()


def cabinbig(x, y, z, s=1.0, rz=0.0, c='#c8443a', seed=4):
    """바닥까지 유리로 된 커다란 케이블카. (x, y, z)는 바닥 가운데. 안에서 가족이 손을 흔든다."""
    n = Net(seed)
    W_, D_, H_ = 1.15, .72, 2.25
    n.box((0, 0, .02), (W_, D_, .05), '#c8ccd0', 'iron', .02)
    n.box((0, 0, .08), (W_-.12, D_-.12, .012), '#9fd0dc', 'glass', .004)
    n.box((0, 0, H_+.08), (W_+.06, D_+.06, .12), c, 'glaze', .06)
    n.box((0, 0, H_+.22), (W_*.62, D_*.55, .05), mul(c, .8), 'glaze', .03)
    for a in (-1, 1):
        for b in (-1, 1):
            n.box((a*W_, b*D_, H_/2), (.055, .055, H_/2), c, 'glaze', .02)
    for b in (-1, 1):
        n.box((0, b*D_, .40), (W_, .035, .055), c, 'glaze', .01)
        n.box((0, b*D_, .22), (W_, .020, .19), mul('#ece8de', 1), 'glaze', .01)
    for a in (-1, 1):
        n.box((a*W_, 0, .40), (.035, D_, .055), c, 'glaze', .01)
    n.tube(np.array(smooth([(0, 0, H_+.25), (0, .02, H_+.75), (0, .10, H_+1.20)], 6)), .075, '#5a5e62', 'iron', 10)
    n.box((0, .10, H_+1.28), (.52, .10, .10), '#3a3e42', 'iron', .03)
    for a in (-.34, .34):
        n.rods([(a, -.02, H_+1.42)], [(a, .22, H_+1.42)], .11, '#c8a03c', 'iron', 16)
    put(n.bake(), x, y, z, rz, s)
    a, b = math.cos(rz), math.sin(rz)
    f = lambda u, v: (x+s*(u*a-v*b), y+s*(u*b+v*a))
    for u, v, k, q, hat, hd in ((-.62, -.44, .82, '#e0b03c', 'short', ((-.72, -.14, 1.50), (.60, -.34, .74))), (.05, -.34, .92, '#5f8fa8', 'cap', ((-.60, -.34, .74), (.60, -.34, .74))), (.66, -.44, .80, '#d88aa0', 'tails', ((-.60, -.34, .74), (.72, -.14, 1.50)))):
        char(*f(u, v), z+.10*s, k*s*.95, rz, q, hat, hands=hd, pants='#4a5266', trad=False)


def clearkayak(x, y, z, s=1.0, rz=0.0, coat='#e0803a', hat='cap', seed=4):
    """속이 비치는 카누에 앉아 노를 젓는 아이. 앞은 -X."""
    n = Net(seed)
    U, A = np.meshgrid(LIN(-1, 1, 60), LIN(pi, 2*pi, 21), indexing='ij')
    w = .46*np.clip(1-np.abs(U)**2.6, 0, 1)**.62
    d = .34*np.clip(1-np.abs(U)**3.2, 0, 1)**.5
    X = 1.75*U
    Zt = .34+.16*np.abs(U)**3
    G = np.stack([X, w*np.cos(A), Zt+d*np.sin(A)], -1)
    c = lin('#b8e0ea')*(.86+.22*np.abs(np.sin(A*1.0)))[..., None]
    n.grid(G, np.clip(c, 0, 1), 'glass', flip=False)
    n.grid(G+np.array((0, 0, .02)), np.clip(c*1.05, 0, 1), 'glass', flip=True)
    for q in (0, -1):
        n.tube(G[:, q]+np.array((0, 0, .01)), .038, '#e8f4f6', 'glaze', 8)
    for a in (-.75, .05, .85):
        n.tube(np.array([(a, -.44, .36), (a, .44, .36)]), .032, '#e8f4f6', 'glaze', 7)
    P, Q = np.array((-1.05, -.85, .42)), np.array((.95, .30, 1.55))
    n.tube(np.array([P, Q]), .026, '#c8a03c', 'wood', 7)
    for o in (P, Q):
        n.ball(tuple(o+(nrm(o-(P+Q)/2)*.12)), (.17, .05, .11), '#c8443a', 'glaze', 12)
    put(n.bake(), x, y, z, rz, s)
    char(x+s*.10*math.cos(rz), y+s*.10*math.sin(rz), z+.02*s, .95*s, rz-.10, coat, hat, '#3f78a8', hands=((-.46, -.46, .82), (.46, -.42, 1.12)), sit=True, trad=False, pants='#34507a', vest='#e8d040')


def skydeck(x, y0, y1, z, w=1.15, h=2.2, seed=4):
    """벼랑에서 바다 쪽으로 뻗은 유리 바닥 하늘길. 끝은 둥글다."""
    n = Net(seed)
    m = int((y0-y1)/.36)
    for i in range(m):
        b = y0-(i+.5)*(y0-y1)/m
        n.box((x, b, z), (w-.10, (y0-y1)/m/2-.025, .022), ('#9fd4e0', '#8fc8d8')[i % 2], 'glass', .004)
        n.box((x, b-(y0-y1)/m/2, z-.03), (w, .030, .05), '#d8dcde', 'iron', .008)
    T = LIN(pi, 2*pi, 25)
    for k in range(9):
        a, b = T[k*3 if k < 8 else 21], T[min(24, k*3+3)]
        g = np.array([[(x, y1, z), (x, y1, z)], [(x+(w-.08)*math.cos(a), y1+(w-.08)*.72*math.sin(a), z), (x+(w-.08)*math.cos(b), y1+(w-.08)*.72*math.sin(b), z)]])
        n.grid(g, ('#9fd4e0', '#8fc8d8')[k % 2], 'glass', flip=False)
    edge = [(x-w, y0), (x-w, y1)]+[(x+w*math.cos(t), y1+w*.72*math.sin(t)) for t in T]+[(x+w, y1), (x+w, y0)]
    for q, r_, c in ((-.05, .055, '#c8ccd0'), (.62, .040, '#e8ecee'), (.34, .018, '#c8ccd0')):
        n.tube(np.array([(a, b, z+q) for a, b in edge]), r_, c, 'iron', 8)
    D = np.array(edge)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    for u in np.arange(0, L[-1], .42):
        a, b = np.interp(u, L, D[:, 0]), np.interp(u, L, D[:, 1])
        n.rods([(a, b, z)], [(a, b, z+.62)], .024, '#e8ecee', 'iron', 6)
    for q in (-1, 1):                                            # 받침 쇠막대
        for t in (.35, .75):
            b = y0+(y1-y0)*t
            n.tube(np.array([(x+q*w*.8, b, z-.06), (x+q*w*.55, y0+.10, z-h*(.45+.4*t))]), .045, '#a8aeb2', 'iron', 8)
    n.bake()


def fruitheap(x, y, z, s=1.0, seed=4):
    """좌판 위에 산처럼 쌓은 과일."""
    n = Net(seed)
    r = n.r
    n.box((0, 0, .32), (1.55, .80, .32), '#a87848', 'wood', .03)
    for i in range(7):
        n.box((-1.35+.45*i, -.815, .34), (.19, .02, .24), shade('#c08a54', np.float32(r.uniform(.8, 1.15))), 'wood', .01)
    n.box((0, 0, .67), (1.62, .87, .04), '#c89a68', 'wood', .02)
    for cx, c, q in ((-1.02, '#c8322c', .17), (0, '#e8882c', .175), (1.02, '#d8b84a', .18)):
        for k in range(4):
            m = 4-k
            for i in range(m):
                for j in range(m):
                    p = (cx+(i-(m-1)/2)*q*1.28, (j-(m-1)/2)*q*1.35, .71+q*.9+k*q*1.42)
                    n.ball(p, (q*.98, q*.98, q*.92), shade(c, np.float32(r.uniform(.88, 1.14))), 'glaze', 12)
                    n.rods([(p[0], p[1], p[2]+q*.85)], [(p[0]+.01, p[1], p[2]+q*1.10)], .012, '#5a4030', 'wood', 4)
    put(n.bake(), x, y, z, 0, s)


def sturgeon(x, y, z, s=1.0, rz=0.0, c='#7f858c'):
    """등에 마름모 비늘판이 줄지은 커다란 철갑상어. 머리는 -X."""
    from models8 import sweep
    n = Net(4)
    P = np.array(smooth([(-2.05, 0, .06), (-1.45, 0, .16), (-.55, 0, .26), (.55, 0, .20), (1.35, .05, .22), (1.95, .12, .52), (2.30, .16, .86)], 9))
    def paint(t, a):
        k = lin(c)[None, None]*(.62+.42*np.sin(a))[..., None]
        k = np.where((np.sin(a) < -.30)[..., None], lin('#e4dcc8')*(.8+.2*np.cos(a))[..., None], k)
        side = (np.abs(((t*19) % 1)-.5) < .24) & (np.abs(np.sin(a)-.05) < .20)
        return np.where(side[..., None], lin('#d8cfb4'), k)
    sweep(n, P, [.05, .17, .30, .37, .34, .25, .15, .08, .05], paint, 'glaze', .92)
    T = LIN(.20, .74, 10)
    L = len(P)-1
    for i, t in enumerate(T):                                    # 등판 비늘
        p = P[int(t*L)]
        r_ = np.interp(t, LIN(0, 1, 9), [.05, .17, .30, .37, .34, .25, .15, .08, .05])
        a = np.array((p[0], p[1], p[2]+r_*.92))
        k = .15*(1-.35*abs(t-.42)/.4)
        V = np.array([a+(-k, 0, 0), a+(0, -.10, -.01), a+(k*1.1, 0, .01), a+(0, .10, -.01), a+(.05, 0, k*.85)])
        n.raw(V, np.array([nrm(v-a+(0, 0, .05)) for v in V]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], '#e0d6ba', 'stone')
    def fin(a, b, c_, d, col='#6a7078'):
        q = np.array([[a, b], [d, c_]], float)
        U, V = np.meshgrid(LIN(0, 1, 9), LIN(0, 1, 9), indexing='ij')
        G = q[0, 0]*((1-U)*(1-V))[..., None]+q[0, 1]*((1-U)*V)[..., None]+q[1, 1]*(U*V)[..., None]+q[1, 0]*(U*(1-V))[..., None]
        t = lin(col)*np.where(np.abs(((V*7) % 1)-.5) > .34, .72, 1.05)[..., None]
        n.grid(G, np.clip(t, 0, 1), 'glaze', flip=True)
        n.grid(G, np.clip(t, 0, 1), 'glaze', flip=False)
    for q in (-1, 1):
        fin((-1.05, q*.24, .12), (-.70, q*.30, .10), (-.42, q*.92, -.12), (-.72, q*.86, -.10))
        fin((.70, q*.18, .06), (.98, q*.16, .06), (1.16, q*.46, -.10), (.98, q*.44, -.10))
        n.ball((-1.62, q*.135, .235), (.042, .030, .042), '#141414', 'bead', 9)
    fin((1.05, .02, .40), (1.40, .06, .36), (1.55, .08, .78), (1.34, .05, .74))
    fin((1.90, .10, .48), (2.34, .16, .90), (2.72, .18, 1.42), (2.30, .13, .96))
    fin((1.86, .10, .42), (2.02, .12, .54), (2.36, .14, .22), (2.16, .12, .14))
    for i, a in enumerate((-.07, -.025, .025, .07)):             # 수염 네 가닥
        n.tube(np.array(smooth([(-1.62, a, .06), (-1.68, a*1.4, -.10), (-1.62, a*1.7, -.22)], 4)), [.014, .012, .010, .008, .007, .006, .005, .004, .003][:len(smooth([(-1.62, a, .06), (-1.68, a*1.4, -.10), (-1.62, a*1.7, -.22)], 4))], '#c8bca4', 'glaze', 5)
    put(n.bake(), x, y, z, rz, s)


def glasstunnel(x, y, z, s=1.0, L=2.4, r=1.35, seed=4):
    """물속을 지나는 둥근 유리 굴. 앞이 열려 있다."""
    n = Net(seed)
    m = 7
    for i in range(m+1):
        b = -L/2+L*i/m
        T = LIN(0, pi, 33)
        n.tube(np.array([(r*math.cos(t), b, r*math.sin(t)) for t in T]), .075 if i in (0, m) else .040, '#ece8de' if i in (0, m) else '#c8d4d8', 'iron', 10)
    for k in range(1, 8):
        t = pi*k/8
        n.tube(np.array([(r*math.cos(t), -L/2, r*math.sin(t)), (r*math.cos(t), L/2, r*math.sin(t))]), .026, '#c8d4d8', 'iron', 7)
    U, V = np.meshgrid(LIN(0, pi, 60), LIN(-L/2, L/2, 20), indexing='ij')
    f = fuzz(U*4, V*3, 1.5, 4, seed)
    q = r*.985
    n.grid(np.stack([q*np.cos(U), V, q*np.sin(U)], -1), np.clip(lin('#7fc4dc')*(.72+.45*f)[..., None], 0, 1), 'glass', flip=True)
    n.grid(np.stack([q*.985*np.cos(U), V, q*.985*np.sin(U)], -1), np.clip(lin('#4f94b0')*(.55+.4*f)[..., None], 0, 1), 'glass', flip=False)
    n.box((0, 0, .02), (r-.06, L/2, .03), '#8a9aa0', 'pave', .01)
    U, V = np.meshgrid(LIN(0, pi, 40), LIN(0, 1, 12), indexing='ij')
    n.grid(np.stack([q*V*np.cos(U), L/2-.02+0*U, q*V*np.sin(U)], -1), shade('#2f6a86', .5+.7*fuzz(U*2, V*3, 1.4, 4, 5)), 'water', flip=True)
    put(n.bake(), x, y, z, 0, s)


def redskewers(x, y, z, s=1.0, m=6, seed=4):
    """붉은 양념을 바른 어묵 꼬치를 줄지어 놓은 네모난 철판."""
    n = Net(seed)
    r = n.r
    W_, D_ = .36*m+.20, .95
    n.box((0, 0, .36), (W_, D_, .36), '#c8b8a0', 'plaster', .04)
    n.box((0, -D_-.01, .38), (W_-.10, .02, .24), '#a8302a', 'glaze', .02)
    n.box((0, 0, .75), (W_+.06, D_+.06, .06), '#8a9094', 'iron', .02)
    n.box((0, 0, .80), (W_-.10, D_-.10, .02), '#6a2018', 'iron', .01)
    U, V = np.meshgrid(LIN(-1, 1, 60), LIN(-1, 1, 30), indexing='ij')
    f = fuzz(U*6, V*4, 1.5, 4, seed)
    n.grid(np.stack([(W_-.14)*U, (D_-.14)*V, .835+.02*f], -1), np.clip(lin('#b83420')*(.62+.7*f)[..., None], 0, 1), 'glaze', flip=False)
    for i in range(m):
        a = -W_+.42+.72*i*(2*W_-.84)/(.72*max(1, m-1))
        n.rods([(a, -D_-.42, .98)], [(a, D_-.10, .96)], .030, '#d8b888', 'wood', 7)
        P = []
        for k in range(9):
            t = -D_+.14+(2*D_-.36)*k/8
            P.append((a+(.17 if k % 2 else -.17), t, .99+.03*(k % 2)))
        Q = np.array(smooth(P, 5))
        n.tube(Q, .115, '#d8482c', 'glaze', 12)
        for _ in range(16):
            q = Q[int(r.integers(len(Q)))]
            n.ball((q[0]+r.uniform(-.06, .06), q[1], q[2]+.105), (.020, .013, .008), '#f4ecd4', 'skin', 5)
    put(n.bake(), x, y, z, 0, s)


def swingset(x, y, z, s=1.0, w=2.3, h=3.1, m=2, seed=4, c='#c08a54', a=(.42, -.34)):
    """굵은 통나무로 세운 큰 그네. 앉는 자리들의 (x, y, z)를 돌려준다."""
    n = Net(seed)
    for q in (-1, 1):
        for b in (-.75, .75):
            n.tube(np.array([(q*(w+.18), b, 0), (q*w, 0, h)]), [.135, .105], c, 'wood', 12, bark=.06)
        n.tube(np.array([(q*(w+.10), -.42, h*.44), (q*(w+.10), .42, h*.44)]), .065, mul(c, .9), 'wood', 9)
    n.tube(np.array([(-w-.35, 0, h+.04), (w+.35, 0, h+.04)]), .135, mul(c, 1.05), 'wood', 14, bark=.05)
    S_ = []
    for i in range(m):
        cx = (i-(m-1)/2)*(2*w/m)
        d = a[i % len(a)]
        L = h-.92
        y1, z1 = -L*math.sin(d), h-L*math.cos(d)
        for q in (-.36, .36):
            n.tube(np.array([(cx+q, 0, h), (cx+q, y1, z1)]), .026, '#c8b48a', 'cloth', 6)
            n.ball((cx+q, 0, h), (.055, .055, .055), '#8a9094', 'iron', 8)
        n.box((cx, y1, z1-.03), (.46, .20, .045), '#8a5c38', 'wood', .02, 0, d)
        S_.append((x+s*cx, y+s*y1, z+s*z1))
    put(n.bake(), x, y, z, 0, s)
    return S_


def plough(x, y, z, s=1.0, seed=4):
    """소가 끄는 쟁기. 소는 -X 쪽, 농부는 +X 쪽."""
    n = Net(seed)
    n.tube(np.array(smooth([(-2.0, -.02, .98), (-.9, 0, .74), (.35, 0, .42)], 6)), .050, '#8a5c38', 'wood', 8)
    n.tube(np.array(smooth([(.10, 0, .06), (.40, 0, .42), (.85, 0, .98), (1.05, 0, 1.18)], 6)), .060, '#7a5030', 'wood', 9)
    n.tube(np.array([(1.02, -.26, 1.12), (1.02, .26, 1.12)]), .035, '#7a5030', 'wood', 7)
    V = np.array([(-.30, 0, .02), (.12, -.20, .14), (.16, .20, .14), (.18, 0, .30)], float)
    n.raw(V, np.array([(-1., 0, .2), (0, -1., .2), (0, 1., .2), (0, 0, 1.)]), [(0, 1, 3), (0, 3, 2), (1, 2, 3)], '#8a9094', 'iron')
    n.tube(np.array(smooth([(-2.55, -.30, 1.02), (-2.50, 0, 1.22), (-2.55, .30, 1.02)], 6)), .055, '#8a5c38', 'wood', 8)
    put(n.bake(), x, y, z, 0, s)


def pack(x, y, z, s=1.0, rz=0.0, seed=4):
    """옹기와 천을 층층이 얹은 보부상의 지게 짐. 등에 붙는 자리가 원점."""
    n = Net(seed)
    for q in (-1, 1):
        n.tube(np.array(smooth([(q*.30, .10, .30), (q*.24, .12, 1.10), (q*.18, .10, 1.95)], 5)), .045, '#7a5232', 'wood', 8)
        n.tube(np.array(smooth([(q*.24, .12, .72), (q*.24, .55, .80), (q*.26, .80, 1.00)], 5)), .038, '#7a5232', 'wood', 7)
    for h in (.62, 1.05, 1.5):
        n.tube(np.array([(-.27, .12, h), (.27, .12, h)]), .030, '#7a5232', 'wood', 6)
    lathe_(n, [(.16, 0), (.30, .12), (.36, .30), (.30, .50), (.20, .58), (.23, .62)], '#6a4630', 'glaze', o=(-.02, .50, .84), seg=30, k=18)
    for i, c in enumerate(('#c8443a', '#3f78a8', '#e0b03c')):
        n.rods([(-.46, .42+.02*i, 1.54+.155*i)], [(.46, .42+.02*i, 1.54+.155*i)], .092, c, 'cloth', 14)
    n.ball((.02, .44, 2.12), (.34, .27, .20), '#e8dcc0', 'cloth', 18)
    n.ball((.02, .44, 2.32), (.08, .08, .07), '#e8dcc0', 'cloth', 9)
    n.ball((.42, .44, 1.12), (.14, .14, .19), '#c8a04a', 'straw', 12)
    n.tube(np.array(smooth([(-.44, .30, 1.45), (-.50, .55, 1.05), (-.30, .72, .85)], 5)), .020, '#c8b48a', 'cloth', 5)
    put(n.bake(), x, y, z, rz, s)


def furrows(z, cx, cy, w, d, seed=4, c='#7a5638', step=.34):
    """쟁기로 갈아엎은 밭. 이랑이 부드럽게 오르내리고 흙덩이가 굴러 있다."""
    n = Net(seed)
    r = n.r
    U, V = np.meshgrid(LIN(-w, w, 220), LIN(-d, d, 130), indexing='ij')
    f = fuzz(U*2.2, V*2.2, 1.7, 5, seed)
    g = fuzz(U*7, V*7, 1.5, 4, seed+3)
    e = np.minimum(np.clip((w-np.abs(U)-.14*f)/.22, 0, 1), np.clip((d-np.abs(V)-.12*f)/.20, 0, 1))
    wave = np.sin((V+.05*np.sin(U*1.7)+.05*f)*2*pi/step)
    h = np.vectorize(lambda a, b: float(z(a, b)))(cx+U[::20, ::13], cy+V[::20, ::13]).max()
    Z = h-.05+e*(.150+.036*wave+.045*(g-.5))
    t = lin(c)*(.55+.38*f+.22*g+.16*wave)[..., None]
    n.grid(np.stack([cx+U, cy+V, Z], -1), np.clip(t, 0, 1), 'soil', flip=False)
    for _ in range(90):
        a, b = r.uniform(-w*.94, w*.94), r.uniform(-d*.9, d*.9)
        n.ball((cx+a, cy+b, h+.10), (r.uniform(.03, .075), r.uniform(.03, .06), r.uniform(.03, .05)), shade(c, np.float32(r.uniform(.6, 1.05))), 'soil', 7)
    n.bake()


def stonemireuk(x, y, z, s=1.0, tiers=1, c='#cdc2ac', facec=None, bells=False, seed=4, slab=1.02):
    """넓은 돌갓을 쓰고 선 큰 돌미륵. 얼굴은 보는 사람을 향해 조금 들렸다."""
    n = Net(seed)
    k = 'stone'
    A, V = np.meshgrid(LIN(0, 2*pi, 121), LIN(0, 1, 110), indexing='ij')
    H_ = 2.62
    R_ = np.interp(V, [0, .05, .12, .55, .80, .92, 1], [.92, .94, .80, .74, .80, .70, .34])
    fold = .030*np.sin(A*13+3*np.sin(V*3))*np.clip(1-abs(V-.42)/.42, 0, 1)
    seam = np.exp(-(((V*4) % 1-.5)/.020)**2)*0
    f = fuzz(np.cos(A)*3, V*9+np.sin(A)*2, 1.7, 5, seed)
    q = R_+fold+.03*(f-.5)
    joint = (np.abs(V-.33) < .006) | (np.abs(V-.62) < .006)
    t = lin(c)*(.60+.50*f+.10*np.sin(A*13+3*np.sin(V*3)))[..., None]
    t = np.where(joint[..., None], t*.45, t)
    n.grid(np.stack([q*np.cos(A), q*.80*np.sin(A), H_*V], -1), np.clip(t, 0, 1), k, flip=False)
    n.ball((0, 0, .02), (1.12, .95, .16), mul(c, .85), k, 26)
    T = lambda P, w, cc=None, sg=14: n.tube(np.array(smooth(P, 7)), list(np.interp(LIN(0, 1, len(smooth(P, 7))), LIN(0, 1, len(w)), w)), cc or mul(c, 1.02), k, sg)
    T([(-.70, .0, 2.12), (-.90, -.18, 1.62), (-.55, -.62, 1.42), (-.20, -.70, 1.50)], [.22, .21, .18, .12])   # 배에 얹은 손
    T([(.70, .0, 2.12), (.92, -.20, 1.66), (.60, -.64, 1.62), (.26, -.72, 1.98)], [.22, .21, .17, .11])       # 가슴 앞에 든 손
    n.ball((-.10, -.72, 1.52), (.17, .09, .11), mul(c, 1.08), k, 14)
    n.ball((.22, -.74, 2.10), (.12, .08, .17), mul(c, 1.08), k, 14)
    for q_ in (-.05, .02, .09):
        n.tube(np.array([(.18+q_, -.77, 2.20), (.17+q_, -.79, 2.34)]), .030, mul(c, 1.08), k, 7)
    for i in range(6):                                           # 가슴에서 흘러내린 옷 주름
        u = .16+.10*i
        T([(-.62+.05*i, -.20-.06*i, 2.16-.02*i), (0, -.62-.012*i, 1.98-u*1.45), (.62-.05*i, -.20-.06*i, 2.16-.02*i)], [.030, .038, .030], mul(c, 1.10 if i % 2 else .86), 7)
    fc = facec or mul(c, 1.10)
    o, a, g = np.array((0, -.10, 3.08)), .50, 1.0
    def P_(p):
        dx, dy, dz = np.array(p, float)*g
        return (o[0]+dx, o[1]+dy*math.cos(a)+dz*math.sin(a), o[2]-dy*math.sin(a)+dz*math.cos(a))
    B_, L_ = np.meshgrid(LIN(-pi/2, pi/2, 50), LIN(0, 2*pi, 70), indexing='ij')
    X, Y, Z = .62*np.cos(B_)*np.cos(L_), .54*np.cos(B_)*np.sin(L_), .70*np.sin(B_)
    X = np.where(np.abs(X) > 0, np.sign(X)*np.minimum(np.abs(X), .60), X)
    ff = fuzz(X*3+2, Z*3+Y, 1.6, 4, seed+2)
    W = np.stack([o[0]+X, o[1]+Y*math.cos(a)+Z*math.sin(a), o[2]-Y*math.sin(a)+Z*math.cos(a)], -1)
    n.grid(W, np.clip(lin(fc)*(.76+.32*ff)[..., None], 0, 1), k, flip=False)
    ln = lambda p, w, cc: n.tube(np.array([P_(v) for v in smooth(p, 6)]), w, cc, k, 7)
    dk = mul(c, .30)
    for q_ in (-1, 1):
        ln([(q_*.13, -.525, .10), (q_*.27, -.500, .055), (q_*.42, -.400, .10)], .024, dk)             # 가늘게 뜬 눈
        ln([(q_*.12, -.520, .19), (q_*.27, -.500, .22), (q_*.43, -.385, .17)], .018, mul(c, .55))
        ln([(q_*.09, -.520, .30), (q_*.26, -.490, .36), (q_*.46, -.345, .27)], .026, mul(c, .48))    # 눈썹
        ear = [P_(v) for v in smooth([(q_*.60, -.02, .30), (q_*.69, -.03, .05), (q_*.65, -.05, -.46)], 6)]
        n.tube(np.array(ear), list(np.interp(LIN(0, 1, len(ear)), [0, .4, 1], [.075, .105, .085])), fc, k, 12)
    n.tube(np.array([P_(v) for v in smooth([(0, -.53, .26), (0, -.585, .02), (0, -.60, -.08)], 5)]), [.045, .048, .052, .056, .060, .066, .072, .078, .082, .086, .088][:len(smooth([(0, -.53, .26), (0, -.585, .02), (0, -.60, -.08)], 5))], fc, k, 11)
    ln([(-.075, -.60, -.13), (0, -.615, -.145), (.075, -.60, -.13)], .016, dk)
    ln([(-.20, -.505, -.315), (-.08, -.555, -.345), (.08, -.555, -.345), (.20, -.505, -.315)], .024, mul('#a8685a', .75))
    ln([(-.13, -.530, -.405), (0, -.560, -.42), (.13, -.530, -.405)], .020, mul(c, .72))
    n.ball(P_((0, -.545, .42)), (.050, .040, .050), '#e0b03c', 'gold', 12)
    top = 3.62
    lathe_(n, [(.50, 0), (.53, .10), (.47, .22), (.44, .62)], mul(c, .95), k, o=(0, .26, top-.12), seg=36, k=14)
    for t_ in range(tiers):                                      # 넓은 돌갓
        w_ = slab*(1-.24*t_)
        zz = top+.46+.80*t_
        m = 96
        T_ = LIN(0, 2*pi, m)
        sq = (np.abs(np.cos(T_))**7+np.abs(np.sin(T_))**7)**(-1/7)
        for (r0, h0), (r1, h1), cc in ((((0, -.02), (w_, -.02), .62)), ((w_, -.02), (w_*1.03, .10), .95), ((w_*1.03, .10), (w_*.97, .20), 1.06), ((w_*.97, .20), (0, .27), 1.0)):
            S_ = LIN(0, 1, 10)
            rr = r0+(r1-r0)*S_
            hh = h0+(h1-h0)*S_
            G = np.stack([np.outer(sq*np.cos(T_), rr), .42+np.outer(sq*np.sin(T_), rr)*.86, zz+np.broadcast_to(hh, (m, 10))], -1)
            fz = fuzz(G[..., 0]*3, G[..., 1]*3+t_*5, 1.6, 4, seed+7)
            n.grid(G, np.clip(lin(c)*(cc*(.70+.42*fz))[..., None], 0, 1), k, flip=False)
        lathe_(n, [(.36-.05*t_, 0), (.38-.05*t_, .16), (.32-.05*t_, .34), (0, .40)] if t_ == tiers-1 else [(.42, 0), (.44, .30), (.40, .62)], mul(c, .96), k, o=(0, .42, zz+.24), seg=34, k=14)
        if bells:
            for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                p = (u*w_*.92, .42+v*w_*.80, zz-.02)
                n.tube(np.array([p, (p[0], p[1], p[2]-.12)]), .012, '#4a4038', 'iron', 4)
                lathe_(n, [(.02, .16), (.07, .12), (.085, .02), (.10, 0)], '#8a7a3c', 'bronze', o=(p[0], p[1], p[2]-.28), seg=16, k=8)
    put(n.bake(), x, y, z, 0, s)


from models10 import *  # noqa
