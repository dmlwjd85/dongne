"""models8.py  서울, 부산, 경주, 대전, 순천, 평택, 삼척의 이름난 건물과 물건들. models7.py 끝에서 함께 불러온다."""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from craft import tone_, ripe, limb, crown, GRAN, tiled_roof
from figures import mul, mixt, char, person
from goods import tame, UPV, TOV
from models2 import G_, shade, lathe_, petals_, lattice_, deck_, XV, LIN, E, K, R, B, S, H, O
from models5 import rocky
from models6 import course, ring


def skytower(x, y, z, s=1.0, h=5.6, glass='#8fb0c4', seed=4):
    """붓끝처럼 위로 갈수록 가늘어지는 아주 높은 유리 탑. 꼭대기가 두 갈래로 갈라진다."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 145), LIN(0, 1, 170), indexing='ij')
    w = .92-.10*V-.46*V**2.4
    sq = (np.abs(np.cos(A))**3.4+np.abs(np.sin(A))**3.4)**(-1/3.4)
    R_ = w*sq
    cut = np.exp(-((np.abs(np.sin(A))-1)/.10)**2)                 # 앞뒤로 난 이음 줄
    top = h*(1+.0*V)-1.05*cut*np.clip((V-.62)/.38, 0, 1)**1.6
    Z = np.minimum(V*h, V*top)
    f = fuzz(np.cos(A)*3, V*9, 1.4, 4, seed)
    fl = np.abs(((V*62) % 1)-.5) > .36
    ml = np.abs(((A*26/pi) % 1)-.5) > .40
    lit = (fuzz(np.floor(A*13/pi)*2.7, np.floor(V*62)*1.9, 1, 1, 3) > .72) & ~fl & ~ml
    c = lin(glass)*(.70+.42*f+.16*np.cos(A+.9))[..., None]
    c = np.where((fl | ml)[..., None], lin('#dfe6ea')*(.86+.12*f)[..., None], c)
    c = np.where(lit[..., None], lin('#f4e2ae'), c)
    c = np.where((cut > .62)[..., None], lin('#5f7f94')*(.8+.4*f)[..., None], c)
    n.grid(np.stack([R_*np.cos(A), .92*R_*np.sin(A), Z], -1), np.clip(c, 0, 1), 'glaze', flip=False)
    E_ = np.stack([np.stack([.985*R_[:, -1]*u*np.cos(A[:, 0]), .985*.92*R_[:, -1]*u*np.sin(A[:, 0]), Z[:, -1]-.10-.35*(1-u)], 1) for u in LIN(0, 1, 7)], 1)
    n.grid(E_, '#8a9aa4', 'iron', flip=False)
    lathe_(n, [(1.45, 0), (1.45, .30), (1.36, .36), (1.10, .38)], '#c8ccca', 'plaster', seg=60, k=18)
    for i in range(20):
        t = 2*pi*i/20
        n.box((1.44*math.cos(t), 1.44*math.sin(t), .17), (.02, .14, .11), '#5f8494' if i % 3 else '#f0dc9a', 'glass' if i % 3 else 'glow', .01, t)
    put(n.bake(), x, y, z, 0, s)


def silverhall(x, y, z, s=1.0, seed=4):
    """물이 흐르듯 구부러진 은빛 건물. 크기가 다른 네모 판을 이어 붙였다."""
    n = Net(seed)
    for (P, W_, H_) in (([(-3.2, -.55, 0), (-2.0, .15, 0), (-.4, .35, 0), (1.3, -.05, 0), (2.9, -.75, 0)], (.55, 1.05, 1.15, .95, .42), (.62, 1.25, 1.60, 1.20, .48)),
                        ([(-1.6, 1.15, 0), (-.2, 1.25, 0), (1.4, .95, 0), (3.1, .75, 0)], (.40, .85, .95, .45), (.55, 1.35, 1.75, .60))):
        C_ = np.array(smooth(P, 34))
        m = len(C_)
        T = LIN(0, 1, m)
        w = np.interp(T, LIN(0, 1, len(W_)), W_)
        h = np.interp(T, LIN(0, 1, len(H_)), H_)
        for _ in range(60):
            w[1:-1] = (w[:-2]+2*w[1:-1]+w[2:])/4
            h[1:-1] = (h[:-2]+2*h[1:-1]+h[2:])/4
        d = np.gradient(C_, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        q = np.stack([-d[:, 1], d[:, 0], 0*d[:, 0]], 1)
        A = LIN(-.12, pi+.12, 62)
        TT, AA = np.meshgrid(T, A, indexing='ij')
        sk = .16*np.sin(TT*7)
        U = np.cos(AA)*(1+.10*np.sin(AA*2))
        V = np.clip(np.sin(AA), -.1, 1)**1.0
        V = np.sign(V)*np.abs(V)**.82
        G = C_[:, None, :]+q[:, None, :]*(w[:, None]*U)[..., None]
        G[..., 2] = h[:, None]*V*(1+sk*np.cos(AA))+.02
        L = np.linalg.norm(np.diff(C_, axis=0), axis=1).sum()
        a, b = TT*L*3.4, AA*8.5
        seam = (np.abs((a % 1)-.5) > .465) | (np.abs((b % 1)-.5) > .455)
        f = fuzz(TT*9, AA*2.2, 1.6, 4, seed)
        k = fuzz(np.floor(a)*3.1, np.floor(b)*2.3, 1, 1, 3)
        c = lin('#a8b2ba')*(.62+.40*f+.20*k)[..., None]
        c = np.where(seam[..., None], c*.60, c)
        lit = (k > .84) & ~seam & (AA < pi*.42)
        c = np.where(lit[..., None], lin('#f4e2ae'), c)
        n.grid(G, np.clip(c, 0, 1), 'iron', flip=False)
        for e, sg in ((0, 1), (m-1, -1)):                        # 불 켜진 양쪽 입구
            E_ = np.stack([C_[e]+(G[e]-C_[e])*t for t in LIN(0, .97, 6)], 1)
            n.grid(E_-d[e]*sg*-.05, '#f0dca0', 'glow', flip=sg > 0)
    put(n.bake(), x, y, z, 0, s)


def kitestadium(x, y, z, s=1.0, seed=4):
    """방패연을 닮은 흰 지붕을 얹은 축구 경기장."""
    n = Net(seed)
    m = 160
    t = LIN(0, 2*pi, m+1)
    def sq(a, b, p=5.0):
        r = (np.abs(np.cos(t)/a)**p+np.abs(np.sin(t)/b)**p)**(-1/p)
        return np.stack([r*np.cos(t), r*np.sin(t)], 1)
    O_, I_, P_, W_ = sq(3.15, 2.30), sq(1.75, 1.05), sq(1.55, .92), sq(2.75, 1.98)
    peak = np.abs(np.sin(t*4))**.7
    rows = LIN(0, 1, 26)
    G = np.stack([np.concatenate([O_*(1-u)+I_*u, (1.55+.42*np.sin(u*pi*.62)+.36*peak*np.sin(pi*np.clip(u*1.1, 0, 1)))[:, None]], 1) for u in rows], 1)
    T, U = np.meshgrid(t, rows, indexing='ij')
    f = fuzz(np.cos(T)*3, U*3+np.sin(T)*3, 1.4, 4, seed)
    c = lin('#ece8e0')*(.82+.24*f)[..., None]
    c = np.where((np.abs(((T*8/pi) % 1)-.5) > .47)[..., None], c*.72, c)
    c = np.where((U < .06)[..., None], lin('#a8382c'), c)
    c = np.where((U > .93)[..., None], lin('#34507a'), c)
    n.grid(G, np.clip(c, 0, 1), 'cloth', flip=False)
    n.grid(G-np.array((0, 0, .03)), '#b8b4ac', 'cloth', flip=True)
    D_ = np.stack([np.concatenate([W_*(1-u)+P_*u, np.full((m+1, 1), 1.25*(1-u)+.12)], 1) for u in LIN(0, 1, 22)], 1)
    T2, U2 = np.meshgrid(t, LIN(0, 1, 22), indexing='ij')
    k = fuzz(np.floor(T2*50/pi)*1.7, np.floor(U2*21)*2.9, 1, 1, 3)
    cc = np.where((k > .5)[..., None], lin('#c8382c'), np.where((k > .25)[..., None], lin('#a82c24'), lin('#e8c8b8')))
    n.grid(D_, cc, 'cloth', flip=False)
    w = np.stack([np.concatenate([W_, np.full((m+1, 1), h)], 1) for h in LIN(0, 1.42, 10)], 1)
    n.grid(w, shade('#c8c0b0', .82+.24*(np.abs(((T[:, :1]*20/pi) % 1)-.5) < .30)*np.ones((1, 10))), 'plaster', flip=False)
    X_, Y_ = np.meshgrid(LIN(-1.5, 1.5, 90), LIN(-.88, .88, 54), indexing='ij')
    g = np.where((((X_+9)*2.4).astype(int) % 2 == 0)[..., None], lin('#5f9a3e'), lin('#4f8a34'))
    ln = (np.abs(np.abs(X_)-1.36) < .022) | (np.abs(np.abs(Y_)-.76) < .022) | (np.abs(X_) < .018) | (np.abs(np.hypot(X_, Y_)-.24) < .018) | ((np.abs(np.abs(X_)-1.06) < .018) & (np.abs(Y_) < .36))
    ln &= (np.abs(X_) < 1.38) & (np.abs(Y_) < .78)
    n.grid(np.stack([X_, Y_, 0*X_+.14], -1), np.where(ln[..., None], lin('#f0ece2'), g), 'grass', flip=False)
    for i in range(16):
        a = 2*pi*(i+.5)/16
        r1 = (abs(math.cos(a)/3.15)**5+abs(math.sin(a)/2.30)**5)**(-.2)
        p = np.array((r1*math.cos(a), r1*math.sin(a)))
        n.tube(np.array([(p[0]*1.05, p[1]*1.05, 0), (p[0]*1.02, p[1]*1.02, 2.35)]), [.075, .035], '#e4e6e4', 'iron', 10)
        q = p*.80
        n.tube(np.array([(p[0]*1.02, p[1]*1.02, 2.32), (q[0], q[1], 1.98)]), .014, '#c8ccd0', 'iron', 4)
    put(n.bake(), x, y, z, 0, s)


def flowerglass(x, y, z, s=1.0, seed=4, glass='#a4c8c4'):
    """가장자리가 꽃잎처럼 치솟은 둥근 유리 온실."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 193), LIN(0, 1, 40), indexing='ij')
    pet = np.abs(np.cos(A*4))**.6
    R0 = 2.15+.22*pet
    X, Y = R0*V*np.cos(A), .82*R0*V*np.sin(A)
    Z = .95+1.05*V**2.2*(.72+.38*pet)
    tri = (np.abs(((A*16/pi+V*5) % 1)-.5) > .455) | (np.abs(((A*16/pi-V*5) % 1)-.5) > .455) | (np.abs(((V*10) % 1)-.5) > .46)
    f = fuzz(X*1.4, Y*1.4, 1.5, 4, seed)
    c = np.where(tri[..., None], lin('#ece8de')*(.86+.14*f)[..., None], lin(glass)*(.72+.44*f)[..., None])
    n.grid(np.stack([X, Y, Z], -1), np.clip(c, 0, 1), 'glaze', flip=False)
    W_ = np.stack([np.stack([R0[:, 0]*(.86+.14*v)*np.cos(A[:, 0]), .82*R0[:, 0]*(.86+.14*v)*np.sin(A[:, 0]), v*(.95+1.05*(.72+.38*pet[:, 0]))], 1) for v in LIN(0, 1, 26)], 1)
    T, U = np.meshgrid(A[:, 0], LIN(0, 1, 26), indexing='ij')
    m = (np.abs(((T*20/pi) % 1)-.5) > .43) | (np.abs(((U*4) % 1)-.5) > .46)
    g = np.where(m[..., None], lin('#ece8de'), lin(glass)*(.62+.30*fuzz(T*3, U*3, 1.4, 4, 3))[..., None])
    n.grid(W_, np.clip(g, 0, 1), 'glass', flip=False)
    n.tube(np.array([(R0[i, 0]*math.cos(A[i, 0]), .82*R0[i, 0]*math.sin(A[i, 0]), .95+1.05*(.72+.38*pet[i, 0])) for i in range(193)]), .055, '#ece8de', 'plaster', 9)
    n.ball((0, 0, .98), (.35, .30, .06), '#c8ccc8', 'iron', 18)
    put(n.bake(), x, y, z, 0, s)


def parliament(x, y, z, s=1.0, seed=4):
    """스물네 기둥이 둘러싼 의사당. 가운데에 커다란 옥빛 돔을 얹었다."""
    n = Net(seed)
    st = '#d4cab8'
    n.box((0, 0, .16), (3.35, 1.55, .16), mul(st, .9), 'granite', .03)
    n.box((0, 0, 1.08), (2.72, 1.05, .78), '#b8ae9c', 'granite', .03)
    for q in (-1, 1):
        for i in range(8):
            X = -2.75+.786*i
            n.box((X, q*1.26, 1.06), (.105, .105, .78), st, 'granite', .035)
            n.box((X, q*1.26, .36), (.15, .15, .05), st, 'granite', .015)
        for j in (-.42, .42):
            n.box((q*2.98, j, 1.06), (.105, .105, .78), st, 'granite', .035)
    for i in range(15):
        n.box((-2.35+.336*i, -1.06, 1.06), (.09, .02, .56), '#5f7a88' if i % 4 else '#f0dc9a', 'glass' if i % 4 else 'glow', .01)
    n.box((0, 0, 1.95), (3.22, 1.50, .11), st, 'granite', .03)
    n.box((0, 0, 2.10), (3.05, 1.34, .06), mul(st, .94), 'granite', .02)
    lathe_(n, [(1.32, 0), (1.32, .18), (1.24, .20), (1.24, .42)], st, 'granite', o=(0, 0, 2.14), seg=64, k=16)
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 40), indexing='ij')
    f = fuzz(np.cos(A)*2, np.sin(A)*2+V*3, 1.6, 5, seed)
    q = 1.27*np.cos(V*pi/2)**.72
    rib = np.abs(((A*16/pi) % 1)-.5) > .44
    c = lin('#6f9488')*(.66+.55*f)[..., None]*np.where(rib, 1.22, 1.0)[..., None]
    n.grid(np.stack([q*np.cos(A), q*np.sin(A), 2.54+1.02*np.sin(V*pi/2)], -1), np.clip(c, 0, 1), 'bronze', flip=False)
    n.ball((0, 0, 3.58), (.10, .10, .07), '#8aa89c', 'bronze', 12)
    for k in range(5):
        n.box((0, -1.62-.13*(4-k), .032+.064*k), (1.15, .13, .034), mul(st, .92+.03*(k % 2)), 'granite', .01)
    put(n.bake(), x, y, z, 0, s)


def pensive(x, y, z, s=1.0, c='#a8803c'):
    """한쪽 다리를 올리고 뺨에 손을 댄 채 생각에 잠긴 금동 보살. 신라 때 빚은 보물을 본떴다."""
    n = Net(5)
    k = 'bronze'
    T = lambda P, w, m=8, sg=16: n.tube(np.array(smooth(P, m)), list(np.interp(LIN(0, 1, len(smooth(P, m))), LIN(0, 1, len(w)), w)), c, k, sg)
    lathe_(n, [(.62, 0), (.64, .06), (.52, .12), (.44, .20), (.42, .92), (.50, 1.00), (.56, 1.06), (.54, 1.12), (0, 1.13)], mul(c, .92), k, seg=48, k=40)
    for i in range(16):                                          # 돈 모양 의자에 흘러내린 옷 주름
        t = pi*1.02+pi*.96*i/15
        n.tube(np.array(smooth([(.50*math.cos(t), .50*math.sin(t), 1.08), (.56*math.cos(t), .56*math.sin(t), .72+.10*math.sin(i*2)), (.52*math.cos(t), .52*math.sin(t), .42)], 5)), .036, (c, mul(c, .8))[i % 2], k, 7)
    T([(0, .10, 1.10), (0, .06, 1.50), (0, -.04, 1.92), (.02, -.14, 2.22)], [.36, .26, .31, .20])
    T([(-.18, .0, 1.18), (-.30, -.36, 1.22), (-.30, -.58, .92), (-.28, -.60, .30)], [.21, .20, .15, .11])     # 늘어뜨린 왼 다리
    n.ball((-.28, -.70, .16), (.13, .24, .09), c, k, 16)
    n.box((-.28, -.72, .05), (.22, .28, .05), mul(c, .9), k, .04)
    T([(.18, .02, 1.18), (.46, -.34, 1.30), (.30, -.56, 1.30), (-.18, -.58, 1.30)], [.21, .21, .16, .12])     # 올린 오른 다리
    n.ball((-.34, -.60, 1.34), (.19, .10, .085), c, k, 15)
    T([(-.30, -.02, 2.02), (-.46, -.12, 1.72), (-.34, -.42, 1.48), (-.16, -.58, 1.46)], [.115, .095, .080, .060])
    n.ball((-.14, -.60, 1.45), (.11, .07, .05), c, k, 12)
    T([(.32, -.04, 2.02), (.52, -.22, 1.72), (.42, -.44, 1.52)], [.115, .095, .085])
    o, a, g = np.array((.02, -.20, 2.62)), .62, 1.34           # 고개를 들어 얼굴이 보이게
    def H_(p):
        dx, dy, dz = (np.array(p, float)-(.02, -.22, 2.56))*g
        return (o[0]+dx, o[1]+dy*math.cos(a)+dz*math.sin(a), o[2]-dy*math.sin(a)+dz*math.cos(a))
    hb = lambda p, r, cc, sg: n.ball(H_(p), tuple(q*g for q in r), cc, k, sg)
    ht = lambda P, w, cc, sg=6: n.tube(np.array([H_(p) for p in P]), w*g if not isinstance(w, list) else [q*g for q in w], cc, k, sg)
    hb((.02, -.22, 2.56), (.228, .250, .272), c, 30)
    hb((.02, -.455, 2.50), (.028, .028, .050), mul(c, 1.12), 10)
    for q in (-1, 1):
        ht([(.02+q*(.045+.080*u), -.462+.040*u, 2.560-.014*math.sin(pi*u)) for u in LIN(0, 1, 9)], .016, mul(c, .18))
        ht([(.02+q*(.030+.110*u), -.468+.045*u, 2.622+.026*math.sin(pi*u)) for u in LIN(0, 1, 9)], .012, mul(c, .40))
        ht(smooth([(.02+q*.225, -.18, 2.62), (.02+q*.250, -.18, 2.46), (.02+q*.228, -.19, 2.32)], 5), .032, c, 8)
        ht(smooth([(.02+q*.20, -.10, 2.72), (.02+q*.31, -.06, 2.44), (.02+q*.32, -.02, 2.12)], 6), .030, mul(c, .9), 7)
    ht([(.02+.115*(u-.5), -.452+.03*abs(u-.5)*2, 2.422+.018*(2*(u-.5))**2) for u in LIN(0, 1, 9)], .014, mul(c, .22))
    ht([(.02+.232*math.cos(t), -.205+.245*math.sin(t), 2.725) for t in LIN(0, 2*pi, 41)], .036, mul(c, 1.2), 9)
    for b, w in ((-.95, .13), (0, .16), (.95, .13)):             # 세 꽃잎 관
        U, V = np.meshgrid(LIN(-1, 1, 15), LIN(0, 1, 13), indexing='ij')
        wd = w*np.sin(np.clip(.22+V*.78, 0, 1)*pi)**.6
        t = b+U*wd/.24
        L_ = np.stack([.02+.245*np.sin(t), -.205-.255*np.cos(t), 2.735+.26*V], -1).reshape(-1, 3)
        G = np.array([H_(p) for p in L_]).reshape(15, 13, 3)
        n.grid(G, mul(c, 1.22), k, flip=False)
        n.grid(G, mul(c, .8), k, flip=True)
        hb((.02+.250*math.sin(b), -.205-.262*math.cos(b), 2.84), (.045, .030, .050), mul(c, 1.35), 10)
    T([(.42, -.44, 1.52), (.40, -.60, 1.86), (.27, -.62, 2.28)], [.085, .070, .050])
    for b in (-.03, .03):
        T([(.27, -.62, 2.28), (.23+b, -.66, 2.42), (.20+b, -.64, 2.52)], [.032, .028, .020], 4, 8)
    n.tube(np.array([(.30*math.cos(t), -.06+.24*math.sin(t), 2.08-.06*math.cos(t+pi/2)) for t in LIN(pi*1.0, pi*2.0, 21)]), .026, mul(c, 1.25), k, 7)
    put(n.bake(), x, y, z, 0, s)


def seoultower(x, y, z, s=1.0, seed=4):
    """산꼭대기에 선 전망 탑. 흰 기둥 위에 둥근 전망대, 그 위에 붉고 흰 안테나."""
    n = Net(seed)
    lathe_(n, [(1.05, 0), (1.05, .42), (1.15, .46), (1.15, .56), (.95, .60), (.52, .64)], '#d4d0c6', 'plaster', seg=56, k=26)
    for i in range(18):
        t = 2*pi*i/18
        n.box((1.05*math.cos(t), 1.05*math.sin(t), .24), (.02, .12, .13), '#5f8494' if i % 3 else '#f0dc9a', 'glass' if i % 3 else 'glow', .01, t)
    lathe_(n, [(.46, .60), (.33, 1.1), (.27, 2.6), (.30, 2.85)], '#e4e0d6', 'plaster', seg=48, k=34)
    for h, r_ in ((1.3, .335), (1.8, .31), (2.3, .295)):
        n.tube(np.array([(r_*math.cos(t), r_*math.sin(t), h) for t in LIN(0, 2*pi, 41)]), .016, '#b8b4aa', 'plaster', 6)
    lathe_(n, [(.30, 2.80), (.72, 2.98), (.80, 3.06), (.80, 3.14)], '#c8c4ba', 'plaster', seg=56, k=18)
    A, V = np.meshgrid(LIN(0, 2*pi, 121), LIN(0, 1, 10), indexing='ij')
    n.grid(np.stack([.79*np.cos(A), .79*np.sin(A), 3.14+.30*V], -1), np.where((np.abs(((A*18/pi) % 1)-.5) > .40)[..., None], lin('#e4e0d6'), np.where((np.floor(A*18/pi) % 4 == 0)[..., None], lin('#f4e2ae'), lin('#5f8a9c'))), 'glass', flip=False)
    lathe_(n, [(.84, 3.44), (.86, 3.50), (.80, 3.56), (.60, 3.60), (.62, 3.86), (.66, 3.90), (.60, 3.98), (.34, 4.06), (.24, 4.12)], '#e0dcd2', 'plaster', seg=56, k=34)
    for i in range(14):
        t = 2*pi*i/14
        n.box((.615*math.cos(t), .615*math.sin(t), 3.73), (.012, .10, .08), '#5f8a9c', 'glass', .006, t)
    H_ = 4.10
    for i, (w, g) in enumerate(((.20, .42), (.15, .40), (.105, .38), (.065, .36), (.035, .34))):
        n.rods([(0, 0, H_)], [(0, 0, H_+g)], w, ('#c8382c', '#ece8e0')[i % 2], 'iron', 16)
        n.rods([(0, 0, H_+g-.02)], [(0, 0, H_+g+.02)], w*1.5, '#8a8f94', 'iron', 16)
        H_ += g
    n.ball((0, 0, H_+.05), .06, '#f0503c', 'glow', 10)
    put(n.bake(), x, y, z, 0, s)


def pastelhouses(pts, seed=4, skirt=.15, cols=('#e0a8a0', '#a8c4d8', '#e4d08a', '#a8ccb0', '#d8b4cc', '#e8c0a0', '#b8b8dc')):
    """산비탈에 층층이 앉은 알록달록한 네모 집. pts: (x, y, z, 폭)."""
    n = Net(seed)
    r = n.r
    for i, (x, y, z, w) in enumerate(pts):
        h, d = r.uniform(.72, .98), .52
        c = cols[(i*3+i//5) % len(cols)]
        n.box((x, y, z+h/2-skirt/2), (w, d, h/2+skirt/2), c, 'plaster', .025)
        if i % 5 == 2:                                           # 물매 지붕을 인 집
            t = ('#3f7898', '#b8583c', '#4f8a6a')[i // 5 % 3]
            for q in (-1, 1):
                U, V = np.meshgrid(LIN(-1, 1, 41), LIN(0, 1, 9), indexing='ij')
                G = np.stack([x+(w+.08)*U, y+q*(d+.12)*V, z+h+.42-.42*V], -1)
                cc = np.where((np.abs(((U*9) % 1)-.5) > .30)[..., None], lin(t)*.72, lin(t)*1.08)
                n.grid(G, np.clip(cc, 0, 1), 'tile', flip=q > 0)
                n.grid(G-np.array((0, 0, .05)), mul(t, .5), 'tile', flip=q < 0)
                n.raw(np.array([(x+q*w, y-d, z+h), (x+q*w, y+d, z+h), (x+q*w, y, z+h+.36)]), np.tile((q, 0, 0), (3, 1)).astype(float), [(0, 1, 2), (0, 2, 1)], c, 'plaster')
            n.tube(np.array([(x-w-.08, y, z+h+.43), (x+w+.08, y, z+h+.43)]), .035, mul(t, .8), 'tile', 7)
        else:
            n.box((x, y, z+h+.03), (w+.05, d+.05, .035), '#d8d2c4', 'plaster', .012)
            n.box((x, y, z+h+.07), (w-.03, d-.03, .012), mul(c, .78), 'plaster', .004)
        for q in (-1, 1):
            n.box((x+q*w*.48, y-d-.012, z+h*.52), (w*.24, .016, .15), '#4f7484' if r.random() > .35 else '#f4dfa0', 'glass' if r.random() > .35 else 'glow', .008)
            n.box((x+q*w*.48, y-d-.026, z+h*.52), (w*.27, .010, .018), '#ece8de', 'wood', .004)
        n.box((x, y-d-.014, z+.24), (.095, .018, .24), ('#8a4a3a', '#3f6a7a', '#6a8a4a', '#c89a3c')[i % 4], 'wood', .008)
        if i % 3 == 0 and i % 5 != 2:                            # 옥상 물통
            n.rods([(x+w*.45, y+.12, z+h+.06)], [(x+w*.45, y+.12, z+h+.34)], .15, '#4f86a8', 'glaze', 20)
            n.ball((x+w*.45, y+.12, z+h+.34), (.15, .15, .05), '#5f96b8', 'glaze', 16)
        if i % 4 == 1 and i % 5 != 2:
            n.tube(np.array([(x-w*.7, y-.1, z+h+.06), (x-w*.7, y-.1, z+h+.42)]), .014, '#8a6240', 'wood', 5)
            n.tube(np.array([(x+w*.7, y-.1, z+h+.06), (x+w*.7, y-.1, z+h+.42)]), .014, '#8a6240', 'wood', 5)
            n.tube(np.array([(x-w*.7, y-.1, z+h+.40), (x, y-.1, z+h+.36), (x+w*.7, y-.1, z+h+.40)]), .008, '#c8c0b0', 'cloth', 4)
            for k in range(4):
                n.box((x-w*.5+w*.33*k, y-.1, z+h+.27), (w*.12, .010, .10), ('#c8443a', '#ece6d8', '#3f78a8', '#e0b03c')[k], 'cloth', .004)
    n.bake()


def wingmarket(x, y, z, s=1.0, seed=4):
    """날개를 편 갈매기 세 마리를 얹은 듯한 바닷가 시장 건물."""
    n = Net(seed)
    n.box((0, 0, .95), (3.0, .95, .95), '#d8d4c8', 'plaster', .03)
    for k in range(3):
        n.box((0, -.96, .42+.58*k), (2.9, .03, .19), '#4f7f94', 'glass', .01)
        for i in range(17):
            n.box((-2.8+.35*i, -.985, .42+.58*k), (.018, .014, .20), '#ece8de', 'iron', .004)
        n.box((0, -.985, .70+.58*k), (3.0, .05, .05), '#c8c4b8', 'plaster', .01)
    n.box((0, 0, 1.93), (3.08, 1.03, .05), '#ece8de', 'plaster', .02)
    for j, (cx, cy, w, h, zz) in enumerate(((-1.95, .10, 1.55, .72, 2.10), (1.95, .10, 1.55, .72, 2.10), (0, -.15, 1.95, .92, 2.42))):
        for q in (-1, 1):                                        # 몸에서 날개 끝으로 갈수록 좁아진다
            U, V = np.meshgrid(LIN(0, 1, 60), LIN(-1, 1, 21), indexing='ij')
            ch = .60*(1-U)**.55+.05
            Z = zz+h*np.sin(U*2.45)-.10*V**2*(1-U)
            Y = cy+.62*U**1.7+ch*V
            f = fuzz(U*3+j, V*2, 1.4, 4, seed+j)
            c = lin('#f0ece4')*(.86+.18*f)[..., None]
            c = np.where((np.abs(((V+1)*3.5+U*1.2) % 1-.5) > .43)[..., None] & (U > .30)[..., None], c*.86, c)
            c = np.where((U > .86)[..., None], lin('#4f555c')*(.8+.3*f)[..., None], c)
            G = np.stack([cx+q*w*U, Y, Z], -1)
            n.grid(G, np.clip(c, 0, 1), 'plaster', flip=q < 0)
            n.grid(G-np.array((0, 0, .10)), '#b0aca4', 'plaster', flip=q > 0)
            n.tube(np.stack([cx+q*w*U[:, 0], Y[:, 0], Z[:, 0]-.05], 1), list(LIN(.085, .035, 60)), '#f4f0e8', 'plaster', 9)
        T = LIN(0, 1, 26)
        n.tube(np.stack([cx+0*T, cy-1.05+2.05*T, zz+.10+.16*np.sin(T*pi)], 1), list(np.interp(T, [0, .10, .25, .55, .85, 1], [.05, .17, .19, .24, .15, .04])), '#f4f0e8', 'plaster', 18)
    put(n.bake(), x, y, z, 0, s)


def busantower(x, y, z, s=1.0, seed=4):
    """다보탑 지붕을 본뜬 머리를 인 흰 탑."""
    n = Net(seed)
    lathe_(n, [(1.05, 0), (1.05, .16), (.92, .20), (.92, .52), (1.02, .56), (1.02, .64), (.50, .68)], '#d8d2c6', 'plaster', seg=48, k=26)
    lathe_(n, [(.44, .62), (.34, .95), (.30, 3.6), (.33, 3.78)], '#ece8e0', 'plaster', seg=44, k=40)
    for i in range(8):
        t = 2*pi*i/8
        n.tube(np.array([(.345*math.cos(t), .345*math.sin(t), 1.0), (.305*math.cos(t), .305*math.sin(t), 3.6)]), .022, '#d4d0c6', 'plaster', 6)
    def octa(r0, r1, h0, h1, c, lift=.0, kind='plaster', m=8):
        t = np.linspace(0, 2*pi, m*9+1)+pi/8
        e = np.cos(pi/m)/np.cos(((t-pi/8) % (2*pi/m))-pi/m)
        cn = np.abs(((t-pi/8)/(2*pi/m)) % 1-.5)*2
        G = np.stack([np.stack([(r0*(1-u)+r1*u)*e*np.cos(t), (r0*(1-u)+r1*u)*e*np.sin(t), h0+(h1-h0)*u+lift*(1-u)**3*(1-cn)**4*0+lift*(1-u)**2*cn**6*0+0*t], 1) for u in LIN(0, 1, 9)], 1)
        n.grid(G, c, kind, flip=False)
    octa(.34, .86, 3.72, 3.92, '#c8c2b4')
    octa(.86, .86, 3.92, 4.02, '#a8382c')
    A, V = np.meshgrid(LIN(0, 2*pi, 97), LIN(0, 1, 8), indexing='ij')
    n.grid(np.stack([.74*np.cos(A), .74*np.sin(A), 4.02+.36*V], -1), np.where((np.abs(((A*8/pi) % 1)-.5) > .42)[..., None], lin('#8a3a2c'), np.where((np.floor(A*8/pi) % 3 == 0)[..., None], lin('#f4e2ae'), lin('#5f8494'))), 'glass', flip=False)
    octa(1.06, .52, 4.36, 4.66, '#4f7a6a', 0, 'tile')
    for i in range(24):
        t = 2*pi*i/24
        n.tube(np.array([(1.05*math.cos(t), 1.05*math.sin(t), 4.39), (.54*math.cos(t), .54*math.sin(t), 4.68)]), .030, '#5f8a78', 'tile', 6)
    lathe_(n, [(.50, 4.62), (.42, 4.80), (.62, 4.86), (.40, 5.02), (.20, 5.08), (.16, 5.24), (.24, 5.28), (.14, 5.36), (.10, 5.52), (.15, 5.56), (.05, 5.66), (.02, 5.98)], '#d8b45a', 'gold', seg=36, k=60)
    put(n.bake(), x, y, z, 0, s)


def budai(x, y, z, s=1.0, c='#d8a83c'):
    """배를 드러내고 껄껄 웃는 금빛 포대화상. 큰 자루에 기대앉았다."""
    n = Net(4)
    k = 'gold'
    n.ball((0, .10, .82), (.86, .72, .84), c, k, 34)
    n.ball((0, -.22, .72), (.72, .60, .66), mul(c, 1.10), k, 32)
    n.ball((0, -.815, .66), (.045, .02, .045), mul(c, .45), k, 9)
    for q in (-1, 1):
        n.ball((q*.36, -.44, 1.18), (.27, .22, .20), mul(c, 1.08), k, 18)
        n.tube(np.array(smooth([(q*.62, 0, 1.40), (q*.98, -.18, 1.02), (q*.78, -.62, .74)], 7)), [.24, .24, .23, .22, .21, .20, .19, .18, .17, .16, .15, .14, .13, .12, .11], c, k, 14)
        n.ball((q*.70, -.70, .68), (.15, .14, .12), mul(c, 1.1), k, 14)
        n.tube(np.array(smooth([(q*.40, -.10, .30), (q*.98, -.46, .26), (q*.62, -.92, .20)], 7)), [.30]*5+[.26]*5+[.20]*5, c, k, 14)
        n.ball((q*.50, -1.02, .17), (.22, .16, .13), mul(c, 1.1), k, 14)
        n.tube(np.array(smooth([(q*.70, .05, 1.44), (q*.62, -.42, 1.24), (q*.80, -.62, .92)], 7)), .060, mul(c, .80), k, 9)
        n.ball((q*.46, -.02, 1.98), (.10, .12, .28), mul(c, 1.06), k, 14)
        n.ball((q*.24, -.40, 1.90), (.17, .13, .13), mul(c, 1.14), k, 16)
        n.tube(np.array([(q*(.08+.20*u), -.44+.05*u, 2.09+.055*math.sin(pi*u)) for u in LIN(0, 1, 9)]), .020, mul(c, .32), k, 6)
        n.tube(np.array([(q*(.06+.24*u), -.44+.08*u, 2.21+.05*math.sin(pi*u)) for u in LIN(0, 1, 9)]), .022, mul(c, .9), k, 6)
    n.ball((0, -.05, 2.02), (.46, .42, .43), c, k, 30)
    n.ball((0, -.45, 2.00), (.075, .07, .075), mul(c, 1.14), k, 12)
    n.ball((0, -.43, 1.80), (.17, .06, .075), '#7a2f1c', k, 14)
    n.box((0, -.475, 1.838), (.12, .02, .018), '#f4ecd8', 'glaze', .006)
    n.ball((.78, .62, .72), (.62, .52, .74), mul(c, .82), k, 26)
    n.tube(np.array(smooth([(.80, .52, 1.36), (.86, .40, 1.58), (.62, .12, 1.52)], 6)), [.17]*4+[.12]*4+[.10]*5, mul(c, .82), k, 10)
    for i in range(18):
        t = 2*pi*i/18
        n.ball((.52*math.cos(t)*1.0, -.34+.10*math.sin(t)-.28*abs(math.sin(t/2+pi/2*0)), 1.42-.34*(1-abs(math.cos(t)))), .060, '#8a4a2c', k, 9)
    put(n.bake(), x, y, z, 0, s)


def doubledeck(x0, x1, y, z, h=1.15, top=3.6, c='#d8dcdc', cable='#e8e6de', seed=3):
    """위아래 두 층 길을 매단 큰 다리."""
    n = Net(seed)
    L = x1-x0
    xm = (x0+x1)/2
    for q, hh in ((0, h), (1, h+.52)):
        n.box((xm, y, z+hh), (L/2, .40, .045), c, 'iron', .01)
        n.box((xm, y, z+hh+.050), (L/2, .34, .008), '#5a5e62', 'pave', .003)
        for i in range(int(L/.42)):
            n.box((x0+.21+.42*i, y, z+hh+.062), (.10, .014, .003), '#e8d890', 'plaster', .001)
        for p in (-1, 1):
            n.tube(np.array([(x0, y+p*.40, z+hh+.17), (x1, y+p*.40, z+hh+.17)]), .020, c, 'iron', 6)
    m = int(L/.36)
    for p in (-1, 1):
        for i in range(m):
            a, b = x0+L*i/m, x0+L*(i+1)/m
            n.rods([(a, y+p*.40, z+h)], [((a+b)/2, y+p*.40, z+h+.52)], .022, c, 'iron', 5)
            n.rods([((a+b)/2, y+p*.40, z+h+.52)], [(b, y+p*.40, z+h)], .022, c, 'iron', 5)
    T = (xm-L*.26, xm+L*.26)
    for a in T:
        for p in (-1, 1):
            n.box((a, y+p*.52, z+top/2-.1), (.12, .11, top/2+.1), c, 'iron', .03)
        for hh in (h-.15, top*.62, top*.92):
            n.box((a, y, z+hh), (.10, .52, .09), c, 'iron', .02)
        n.box((a, y, z+.02), (.36, .80, .22), '#a8a296', 'plaster', .05)
    f = lambda a: z+top-.06-(top-h-.80)*(1-((a-xm)/(L*.26))**2) if abs(a-xm) <= L*.26 else z+top-.06-(top-h-.62)*((abs(a-xm)-L*.26)/(L*.24))**.86
    for p in (-1, 1):
        P = np.array([(a, y+p*.48, f(a)) for a in LIN(x0, x1, 90)])
        n.tube(P, .036, cable, 'iron', 8)
        for a in LIN(x0+.3, x1-.3, int(L/.26)):
            if min(abs(a-t) for t in T) > .1:
                n.rods([(a, y+p*.46, f(a))], [(a, y+p*.42, z+h+.55)], .009, cable, 'iron', 4)
    n.bake()
    return [(a, y, z+top) for a in T]


def basaltfan(x, y, z, s=1.0, seed=5, c=('#6f6a6c', '#5f5a5e', '#7f7a7a')):
    """한 점에서 부채살처럼 퍼진 여섯 모 돌기둥."""
    n = Net(seed)
    r = n.r
    o = np.array((0, .85, .30))
    for k, (rad, m, lo) in enumerate(((3.05, 27, .15), (2.70, 25, .42), (2.32, 21, .70), (1.90, 17, .95), (1.45, 13, 1.18), (1.0, 9, 1.36))):
        for i in range(m):
            t = pi*1.02+pi*.96*(i+.5*(k % 2))/(m-1)
            if t > 2*pi*.995:
                continue
            d = np.array((math.cos(t), .74*math.sin(t), 0))
            L = rad*r.uniform(.94, 1.05)
            a = o+np.array((0, 0, lo+.55))+d*.12
            b = o+d*L+np.array((0, 0, lo-.30))
            w = .165*r.uniform(.9, 1.08)*(.72+.28*rad/3)
            e = nrm(b-a)
            u = nrm(np.cross(e, (0, 0, 1.)))
            v = np.cross(u, e)
            q = float(r.uniform(.78, 1.16))
            cc = mul(c[(i+k) % 3], q)
            H_ = [2*pi*j/6+.2 for j in range(7)]
            P0 = np.array([a+(u*math.cos(g)+v*math.sin(g))*w*.45 for g in H_])
            P1 = np.array([b+(u*math.cos(g)+v*math.sin(g))*w for g in H_])
            for j in range(6):
                U, V = np.meshgrid(LIN(0, 1, 5), LIN(0, 1, 26), indexing='ij')
                G = (P0[j]*(1-U)[..., None]+P0[j+1]*U[..., None])*(1-V)[..., None]+(P1[j]*(1-U)[..., None]+P1[j+1]*U[..., None])*V[..., None]
                f = fuzz(U*1.2+j+i, V*L*2.6, 1.6, 4, seed+k)
                crack = np.abs(((V*L*3.1+.3*np.sin(i)) % 1)-.5) > .465
                n.grid(G, np.clip(lin(cc)*(.60+.72*f)[..., None]*np.where(crack, .62, 1.0)[..., None], 0, 1), 'stone', flip=True)
            C_ = b+e*.02
            G = np.stack([np.stack([C_*(1-t_)+P1[j]*t_ for t_ in LIN(0, 1, 5)]) for j in range(7)])
            n.grid(G, mul(cc, 1.18), 'stone', flip=False)
    lathe_(n, [(.62, 0), (.58, .22), (.40, .36), (0, .40)], c[0], 'stone', o=(0, .85, 1.65), seg=22, k=14)
    put(n.bake(), x, y, z, 0, s)


def dice14(x, y, z, s=1.0, rot=(.5, .3, .2), c='#a8703c'):
    """신라 사람들이 던지며 놀던 열네 면 주사위. 면마다 벌칙이 적혔다."""
    n = Net(4)
    # 깎은 정팔면체: (0, ±1, ±2)의 모든 순열
    V = sorted({p for a in ((0, sx*1, sy*2) for sx in (-1, 1) for sy in (-1, 1)) for p in ((a[0], a[1], a[2]), (a[0], a[2], a[1]), (a[1], a[0], a[2]), (a[1], a[2], a[0]), (a[2], a[0], a[1]), (a[2], a[1], a[0]))})
    V = np.array(V, float)/math.sqrt(5)
    ax, ay, az = rot
    Rx = np.array(((1, 0, 0), (0, math.cos(ax), -math.sin(ax)), (0, math.sin(ax), math.cos(ax))))
    Ry = np.array(((math.cos(ay), 0, math.sin(ay)), (0, 1, 0), (-math.sin(ay), 0, math.cos(ay))))
    Rz = np.array(((math.cos(az), -math.sin(az), 0), (math.sin(az), math.cos(az), 0), (0, 0, 1)))
    M_ = Rz@Ry@Rx
    N_ = [np.array(p, float) for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]+[nrm(np.array((a, b, d), float)) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    for i, q in enumerate(N_):
        dv = V@q
        F_ = V[dv > dv.max()-1e-6]
        o = F_.mean(0)
        u = nrm(F_[0]-o)
        w = np.cross(q, u)
        F_ = F_[np.argsort(np.arctan2((F_-o)@w, (F_-o)@u))]
        m = len(F_)
        cc = c if m == 4 else mul(c, .86)
        for j in range(m):
            a, b = F_[j], F_[(j+1) % m]
            G = np.stack([np.stack([o+(a-o)*t_*(1-v)+(b-o)*t_*v for v in LIN(0, 1, 9)]) for t_ in LIN(0, .985, 12)])
            f = fuzz(G@u*3+i, G@w*3, 1.5, 4, 4)
            n.grid(G@M_.T, np.clip(lin(cc)*(.70+.5*f)[..., None], 0, 1), 'wood', flip=False)
            n.tube(np.array([a@M_.T, b@M_.T]), .022, mul(c, 1.25), 'wood', 7)
        for k in range(4 if m == 4 else 3):                       # 붓글씨처럼 새긴 획
            p = o*1.006+w*(.24-.16*k)
            for g in range(3):
                e = p+u*(-.14+.14*g)
                n.tube(np.array([(e-u*.045)@M_.T, (e+u*.045+w*.02*(g-1))@M_.T]), .016, '#2a1c12', 'wood', 5)
                n.tube(np.array([(e-w*.045)@M_.T, (e+w*.035)@M_.T]), .012, '#2a1c12', 'wood', 5)
    put(n.bake(), x, y, z+.92*s, 0, s)


def woodpagoda(x, y, z, s=1.0, m=9, w=1.35, seed=4, tile='#4a525c', wall='#a8382c'):
    """층층이 올라간 나무 탑. m은 층수."""
    n = Net(seed)
    n.box((0, 0, .16), (w*1.35, w*1.35, .16), '#a89e8c', 'granite', .04)
    n.box((0, 0, .36), (w*1.18, w*1.18, .06), '#b8ae9c', 'granite', .02)
    h = .42
    for i in range(m):
        q = w*(1-.72*i/m)
        t = .62*(1-.32*i/m)
        n.box((0, 0, h+t/2), (q*.80, q*.80, t/2), '#e4d8c0', 'plaster', .01)
        for a in (-1, -.34, .34, 1):
            for b in (-1, 1):
                n.rods([(a*q*.80, b*q*.80, h)], [(a*q*.80, b*q*.80, h+t)], .045*(1-.4*i/m), wall, 'wood', 10)
                n.rods([(b*q*.80, a*q*.80, h)], [(b*q*.80, a*q*.80, h+t)], .045*(1-.4*i/m), wall, 'wood', 10)
        n.box((0, -q*.81, h+t*.46), (q*.24, .02, t*.40), '#4f7a5a', 'wood', .008)
        n.box((0, 0, h+t+.02), (q*.92, q*.92, .04), '#3f7a5a', 'wood', .01)
        U, V = np.meshgrid(LIN(-1, 1, 49), LIN(0, 1, 14), indexing='ij')
        for k in range(4):
            c0, s0 = math.cos(pi/2*k), math.sin(pi/2*k)
            R_ = q*(1.17-.50*V)
            lift = .20*q*np.abs(U)**4*(1-V)**1.6
            X, Y, Z = U*R_, -R_, h+t+.05+.34*(1-.3*i/m)*V**.82+lift
            rib = np.abs(((U*R_*5.2+.5) % 1)-.5) < .30
            G = np.stack([X*c0-Y*s0, X*s0+Y*c0, Z+.028*rib], -1)
            n.grid(G, shade(tile, np.where(rib, 1.12, .62)*(.85+.3*fuzz(X*3, Z*4, 1.4, 4, seed+i))), 'tile', flip=False)
            n.grid(np.stack([(U*q*1.17)*c0+q*1.17*(1-.35*V)*s0, (U*q*1.17)*s0-q*1.17*(1-.35*V)*c0, h+t+.02+.20*q*np.abs(U)**4*(1-V)], -1), '#8a4a34', 'wood', flip=True)
        h += t+.34*(1-.3*i/m)+.02
    lathe_(n, [(.14, 0), (.16, .06), (.07, .12), (.11, .22), (.05, .28), (.10, .40), (.045, .46), (.08, .58), (.035, .64), (.055, .74), (.02, .82), (.012, 1.05)], '#d8a83c', 'gold', o=(0, 0, h), seg=22, k=50)
    put(n.bake(), x, y, z, 0, s)
    return z+(h+1.05)*s


def dabotap(x, y, z, s=1.0, c='#c8bea8', seed=4):
    """돌을 나무처럼 깎아 짜 맞춘 다보탑. 네 계단과 난간, 연꽃 지붕이 있다."""
    n = Net(seed)
    k = 'granite'
    n.box((0, 0, .10), (1.55, 1.55, .10), mul(c, .86), k, .03)
    n.box((0, 0, .46), (1.22, 1.22, .28), c, k, .03)
    n.box((0, 0, .78), (1.32, 1.32, .055), mul(c, 1.05), k, .02)
    for g in range(4):                                           # 사방 계단
        c0, s0 = math.cos(pi/2*g), math.sin(pi/2*g)
        for j in range(6):
            d = 1.26+.125*(5-j)
            n.box((d*s0, -d*c0, .12+.115*j), (.34 if g % 2 == 0 else .07, .07 if g % 2 == 0 else .34, .06), mul(c, .94+.03*(j % 2)), k, .01)
        for q in (-1, 1):
            a = np.array((q*.42, -1.26, .80))
            b = np.array((q*.42, -1.98, .16))
            Q = [np.array((p[0]*c0-p[1]*s0, p[0]*s0+p[1]*c0, p[2])) for p in (a, b)]
            n.tube(np.array(Q), .065, c, k, 8)
    for a in (-1, 1):
        for b in (-1, 1):
            n.box((a*.86, b*.86, 1.30), (.17, .17, .48), c, k, .03)
    n.box((0, 0, 1.30), (.24, .24, .48), mul(c, .92), k, .03)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            n.box((a*.86, b*.86, 1.80), (.30, .30, .05), c, k, .015)
    U, V = np.meshgrid(LIN(-1, 1, 33), LIN(-1, 1, 33), indexing='ij')
    lift = .13*(np.abs(U)*np.abs(V))**3
    n.grid(np.stack([1.42*U, 1.42*V, 1.98+.16*(1-np.maximum(np.abs(U), np.abs(V)))+lift], -1), shade(c, .82+.3*fuzz(U*3, V*3, 1.5, 4, seed)), k, flip=False)
    for g in range(4):
        c0, s0 = math.cos(pi/2*g), math.sin(pi/2*g)
        u = LIN(-1, 1, 33)
        G = np.stack([np.stack([1.42*u*c0+1.42*s0, 1.42*u*s0-1.42*c0, h_+.13*np.abs(u)**3], 1) for h_ in (1.84, 1.98)], 1)
        n.grid(G, mul(c, .92), k, flip=False)
        for q in LIN(-1, 1, 6):                                  # 네모 난간
            p = np.array((.92*q, -.92))
            P = (p[0]*c0-p[1]*s0, p[0]*s0+p[1]*c0)
            n.box((P[0], P[1], 2.27), (.055, .055, .14), c, k, .012)
        a, b = (-.98*c0+.92*s0, -.98*s0-.92*c0), (.98*c0+.92*s0, .98*s0-.92*c0)
        n.tube(np.array([(a[0], a[1], 2.43), (b[0], b[1], 2.43)]), .050, c, k, 8)
    n.grid(np.stack([.98*U, .98*V, 0*U+1.86], -1), mul(c, .8), k, flip=True)
    def octa(r_, h0, t, cc=c, bev=.0):
        for i in range(8):
            a, b = 2*pi*(i-.5)/8, 2*pi*(i+.5)/8
            P = np.array([[(r_*math.cos(g), r_*math.sin(g), h0), (r_*(1-bev)*math.cos(g), r_*(1-bev)*math.sin(g), h0+t)] for g in (a, b)])
            n.grid(P, cc, k, flip=False)
            n.raw(np.array([(0, 0, h0+t)]+[(r_*(1-bev)*math.cos(g), r_*(1-bev)*math.sin(g), h0+t) for g in (a, b)]), np.tile((0, 0, 1.), (3, 1)), [(0, 1, 2)], mul(cc, 1.05), k)
    octa(.62, 2.08, .42)
    octa(.84, 2.50, .08)
    for i in range(8):
        t = 2*pi*i/8+pi/8
        n.rods([(.72*math.cos(t), .72*math.sin(t), 2.58)], [(.72*math.cos(t), .72*math.sin(t), 2.80)], .042, c, k, 8)
        n.tube(np.array([(.74*math.cos(t), .74*math.sin(t), 2.82), (.74*math.cos(t+pi/4), .74*math.sin(t+pi/4), 2.82)]), .038, c, k, 7)
        n.tube(np.array(smooth([(.40*math.cos(t), .40*math.sin(t), 2.84), (.46*math.cos(t), .46*math.sin(t), 3.02), (.58*math.cos(t), .58*math.sin(t), 3.22)], 5)), .055, c, k, 8)
    octa(.40, 2.58, .30)
    for i in range(16):
        t = 2*pi*i/16
        n.ball((.62*math.cos(t), .62*math.sin(t), 2.90), (.14, .10, .06), mul(c, 1.06), k, 10)
    octa(.58, 2.86, .06)
    octa(1.02, 3.22, .10)
    octa(.98, 3.32, .16, mul(c, 1.04), .35)
    lathe_(n, [(.30, 0), (.26, .12), (.34, .18), (.20, .26), (.16, .34), (.24, .40), (.14, .48), (.10, .60), (.17, .66), (.08, .74), (.05, .92), (0, .96)], c, k, o=(0, 0, 3.46), seg=26, k=48)
    put(n.bake(), x, y, z, 0, s)


def faucet(x, y, z, s=1.0, c='#b8bec4'):
    """물이 콸콸 쏟아지는 커다란 수도꼭지."""
    n = Net(4)
    n.rods([(0, .95, 1.75)], [(0, .55, 1.75)], .46, c, 'iron', 32)
    n.rods([(0, .60, 1.75)], [(0, .50, 1.75)], .54, mul(c, .85), 'iron', 6)
    P = np.array(smooth([(0, .55, 1.75), (0, .0, 1.80), (0, -.55, 1.72), (0, -.72, 1.40), (0, -.74, 1.18)], 9))
    n.tube(P, list(np.interp(LIN(0, 1, len(P)), [0, .5, .85, 1], [.34, .33, .30, .33])), c, 'iron', 24)
    n.tube(np.array([(.33*math.cos(t), -.74+.33*math.sin(t), 1.17) for t in LIN(0, 2*pi, 37)]), .045, mul(c, 1.1), 'iron', 9)
    n.rods([(0, 0, 2.05)], [(0, 0, 2.52)], .17, c, 'iron', 20)
    for i in range(4):
        t = pi/4+pi/2*i
        n.tube(np.array([(0, 0, 2.56), (.52*math.cos(t), .52*math.sin(t), 2.60)]), [.095, .085], '#3f78a8', 'glaze', 12)
        n.ball((.56*math.cos(t), .56*math.sin(t), 2.61), (.14, .14, .10), '#4f8ab8', 'glaze', 14)
    n.ball((0, 0, 2.62), (.19, .19, .10), '#ece6d8', 'glaze', 16)
    V = LIN(0, 1, 34)
    A = LIN(0, 2*pi, 37)
    G = np.stack([np.stack([(.27+.06*v+.018*np.sin(A*7+v*9))*np.cos(A), -.74+(.27+.06*v+.018*np.sin(A*7+v*9))*np.sin(A), 0*A+1.18-1.16*v], 1) for v in V], 1)
    n.grid(G, shade('#7fb8d0', .72+.44*fuzz(np.outer(np.cos(A)*3, 0*V+1), np.outer(0*A+1, V*3), 1.5, 4, 3)), 'water', flip=True)
    r = n.r
    for _ in range(60):
        t, q = r.uniform(0, 2*pi), r.uniform(.30, .75)
        n.ball((q*math.cos(t), -.74+q*.8*math.sin(t), r.uniform(.02, .30)), r.uniform(.03, .07), '#dce8ec', 'snow', 7)
    put(n.bake(), x, y, z, 0, s)


def footprints(z, pts, s=1.0, c='#7a3418'):
    """붉은 흙에 꾹 찍힌 발자국. pts: (x, y, 방향, 왼발이면 -1)."""
    n = Net(3)
    for x, y, rz, q in pts:
        c0, s0 = math.cos(rz), math.sin(rz)
        P = lambda a, b: (x+(a*c0-b*s0)*s, y+(a*s0+b*c0)*s)
        L = [((0, -.17), .085, .115), ((0, .09), .110, .130)]+[((q*(-.085+.045*i), .245+.018*(2-abs(i-1))), .026-.002*i, .032-.002*i) for i in range(5)]
        for (a, b), u, v in L:
            px, py = P(a, b)
            n.ball((px, py, float(z(px, py))+.012), (u*s, v*s, .018), c, 'soil', 12)
    n.bake()


def twinarch(x0, x1, y, z, h=2.6, seed=3, a='#c8342c', b='#3468a8'):
    """빨강과 파랑 두 아치가 엇갈려 솟은 다리. 하얀 길 위로 사람이 걷는다."""
    n = Net(seed)
    L = x1-x0
    n.box(((x0+x1)/2, y, z+.62), (L/2, .62, .055), '#e4e2da', 'iron', .012)
    n.box(((x0+x1)/2, y, z+.682), (L/2, .54, .010), '#c8b898', 'wood', .003)
    for p in (-1, 1):
        n.tube(np.array([(x0, y+p*.60, z+1.02), (x1, y+p*.60, z+1.02)]), .030, '#ece8e0', 'iron', 7)
        for i in range(int(L/.30)+1):
            n.rods([(x0+.30*i, y+p*.60, z+.66)], [(x0+.30*i, y+p*.60, z+1.02)], .016, '#ece8e0', 'iron', 5)
    for col, u0, u1, y0, y1, hh in ((a, .04, .62, -.62, .62, h), (b, .38, .96, .62, -.62, h*1.06)):
        T = LIN(0, 1, 60)
        P = np.stack([x0+L*(u0+(u1-u0)*T), y+y0+(y1-y0)*T, z-.15+(hh+.15)*np.sin(pi*T)], 1)
        n.tube(P, .165, col, 'glaze', 18)
        for i in range(8, 53, 4):
            n.rods([tuple(P[i])], [(P[i][0], y+(P[i][1]-y)*.96, z+.70)], .012, '#d8dcdc', 'iron', 4)
        for e in (P[1], P[-2]):
            n.box((e[0], e[1], z-.05), (.30, .26, .20), '#b8b2a6', 'granite', .05)
    for i in (1, 2, 3):
        n.box((x0+L*i/4, y, z+.25), (.10, .42, .38), '#c8c2b6', 'plaster', .03)
    n.bake()


def lighttower(x, y, z, s=1.0, seed=4):
    """첨성대의 곡선에 빛살을 더한 흰 탑. 허리에 우주선 같은 전망대를 둘렀다."""
    n = Net(seed)
    A, V = np.meshgrid(LIN(0, 2*pi, 121), LIN(0, 1, 90), indexing='ij')
    q = np.interp(V, [0, .10, .30, .60, .85, 1.0], [1.35, 1.02, .58, .36, .26, .20])
    fin = .16*np.clip(np.cos(A*8), 0, 1)**1.5*np.clip(1-V*1.15, 0, 1)
    f = fuzz(np.cos(A)*2, V*6, 1.5, 4, seed)
    c = lin('#ece8e0')*(.80+.24*f)[..., None]
    c = np.where((np.cos(A*8) < -.55)[..., None], lin('#8fb0bc')*(.75+.4*f)[..., None], c)
    n.grid(np.stack([(q+fin)*np.cos(A), (q+fin)*np.sin(A), 5.0*V], -1), np.clip(c, 0, 1), 'plaster', flip=False)
    lathe_(n, [(.42, 2.12), (1.05, 2.30), (1.32, 2.44), (1.36, 2.52)], '#c8ccd0', 'iron', seg=64, k=22)
    B_, W_ = np.meshgrid(LIN(0, 2*pi, 145), LIN(0, 1, 9), indexing='ij')
    n.grid(np.stack([(1.34-.06*W_)*np.cos(B_), (1.34-.06*W_)*np.sin(B_), 2.52+.26*W_], -1), np.where((np.abs(((B_*20/pi) % 1)-.5) > .42)[..., None], lin('#ece8e0'), np.where((np.floor(B_*20/pi) % 4 == 0)[..., None], lin('#f8e4a8'), lin('#4f7f94'))), 'glass', flip=False)
    lathe_(n, [(1.34, 2.78), (1.38, 2.84), (1.18, 2.96), (.62, 3.10), (.44, 3.14)], '#d8dcdc', 'iron', seg=64, k=22)
    for i in range(16):
        t = 2*pi*i/16
        n.ball((1.36*math.cos(t), 1.36*math.sin(t), 2.50), .040, '#f8e09a', 'glow', 8)
    lathe_(n, [(.26, 5.0), (.30, 5.08), (.14, 5.18), (.07, 5.5), (.03, 6.0), (.012, 6.3)], '#d8a83c', 'gold', seg=24, k=36)
    put(n.bake(), x, y, z, 0, s)


def crumbbun(x, y, z, s=1.0, half=False, seed=4):
    """바삭한 껍질을 두른 튀김빵. half면 반으로 갈라 팥이 보인다."""
    n = Net(seed)
    r = n.r
    def bun(ox, oy, a0, a1):
        A, V = np.meshgrid(LIN(a0, a1, 110), LIN(0, 1, 46), indexing='ij')
        f = fuzz(np.cos(A)*3*V, np.sin(A)*3*V, 1.7, 5, seed)
        q = 1.0*np.sin(V*pi/2)**.9
        h = .70*np.cos(V*pi/2)**.72
        lump = .10*(fuzz(np.cos(A)*V*7, np.sin(A)*V*7, 2.0, 5, seed+2)-.45)*np.clip(1.15-V, 0, 1)
        n.grid(np.stack([ox+(q+lump*.6)*np.cos(A), oy+(q+lump*.6)*np.sin(A)*.94, .14+h+lump], -1), np.clip(lin('#c8843a')*(.55+.80*f)[..., None], 0, 1), 'soil', flip=False)
        n.grid(np.stack([ox+q*np.cos(A), oy+q*np.sin(A)*.94, .14-.12*np.cos(V*pi/2)], -1), '#a86a2c', 'soil', flip=True)
        for _ in range(int(150*(a1-a0)/(2*pi))):
            t, v = r.uniform(a0, a1), r.uniform(0, .88)
            n.ball((ox+math.sin(v*pi/2)**.9*math.cos(t), oy+.94*math.sin(v*pi/2)**.9*math.sin(t), .17+.70*math.cos(v*pi/2)**.72), (r.uniform(.05, .11), r.uniform(.05, .10), r.uniform(.035, .06)), ('#e0a850', '#d0943f', '#b8742c')[int(r.integers(3))], 'soil', 8)
    if not half:
        bun(0, 0, 0, 2*pi)
    else:
        for q in (-1, 1):
            o = q*1.06
            bun(o, 0, 0, pi)
            U, V = np.meshgrid(LIN(-1, 1, 60), LIN(0, 1, 26), indexing='ij')
            H_ = .70*np.sqrt(np.clip(1-U**2, 0, 1))**.9
            G = np.stack([o+U, 0*U, .06+(.08+H_)*V], -1)
            d = np.hypot(U*1.25, (G[..., 2]-.42)/.34)
            f = fuzz(U*7, V*5, 1.6, 4, seed)
            n.grid(G, np.where((d < .82)[..., None], lin('#4a1c1c')*(.65+.8*f)[..., None], lin('#f0dcae')*(.80+.26*f)[..., None]), 'soil', flip=True)
            for _ in range(30):
                a, b = r.uniform(-.55, .55), r.uniform(.22, .60)
                n.ball((o+a, -.02, b), (.075, .04, .055), '#5f2424', 'glaze', 8)
    put(n.bake(), x, y, z, 0, s)


def redbus(x, y, z, s=1.0, rz=0.0, c='#e0b03c', stripe='#26262b'):
    """창이 큰 사파리 버스."""
    n = Net(4)
    n.box((0, 0, .86), (1.55, .58, .52), c, 'glaze', .13)
    n.box((0, 0, 1.36), (1.46, .52, .07), mul(c, .9), 'glaze', .04)
    for q in (-1, 1):
        n.box((0, q*.585, 1.02), (1.32, .012, .22), '#4f7484', 'glass', .02)
        for i in range(6):
            n.box((-1.12+.45*i, q*.595, 1.02), (.022, .012, .24), c, 'glaze', .004)
        for i in range(9):
            a = -1.35+.34*i
            n.tube(np.array(smooth([(a, q*.592, .72), (a+.09, q*.594, .60), (a+.03, q*.592, .46)], 4)), [.018, .034, .038, .036, .034, .030, .026, .020, .014], stripe, 'glaze', 6)
        for a in (-.98, .98):
            n.rods([(a, q*.46, .30)], [(a, q*.62, .30)], .29, '#26282b', 'cloth', 28)
            n.rods([(a, q*.60, .30)], [(a, q*.635, .30)], .15, '#c8ccd0', 'iron', 20)
    n.box((-1.56, 0, 1.02), (.012, .46, .24), '#4f7484', 'glass', .02)
    for q in (-1, 1):
        n.ball((-1.55, q*.40, .60), (.04, .10, .10), '#f8e8b0', 'glow', 12)
    n.box((-1.60, 0, .44), (.05, .54, .07), '#8a8f94', 'iron', .02)
    put(n.bake(), x, y, z, rz, s)


def spoonbill(x, y, z, s=1.0, rz=0.0):
    """저어새. 넓적한 부리로 물을 휘휘 젓는다."""
    from parts import crane_bird
    crane_bird(x, y, z, s, rz, False, False)
    n = Net(3)
    P = np.array(smooth([(0, -.34, 1.45), (0, -.50, 1.36), (0, -.68, 1.24)], 6))
    n.tube(P, list(np.interp(LIN(0, 1, len(P)), [0, .5, 1], [.030, .022, .030])), '#26282b', 'glaze', 9)
    n.ball((0, -.74, 1.20), (.085, .095, .022), '#26282b', 'glaze', 16)
    n.ball((0, -.775, 1.185), (.055, .045, .022), '#d8b04a', 'glaze', 12)
    n.ball((0, -.345, 1.45), (.050, .040, .045), '#26282b', 'cloth', 10)
    for i in range(7):
        t = (i-3)*.25
        n.tube(np.array(smooth([(.02*(i-3), -.24, 1.48), (.05*(i-3), -.12, 1.52), (.07*(i-3), -.02, 1.40)], 4)), [.018, .020, .020, .018, .016, .014, .010, .006, .004], '#e8dcb0', 'cloth', 6)
    put(n.bake(), x, y, z, rz, s)


def heavenhorse(x, y, z, s=1.0, rz=0.0):
    """무덤 속 말다래에 그려진 하늘 말. 흰 몸에 갈기와 꼬리가 불꽃처럼 날린다."""
    from fauna import pony
    pony(x, y, z, s, rz, '#ece6da', '#c8843a', None, None, True, '#a8382c')
    n = Net(4)
    r = n.r
    for i in range(9):
        t = i/8
        a = np.array((-.98+.62*t, .04, 2.32-.62*t))
        P = smooth([tuple(a), tuple(a+np.array((.28, .12, .26))), tuple(a+np.array((.62, .16, .20))), tuple(a+np.array((.95, .12, .42)))], 6)
        n.tube(np.array(P), list(np.interp(LIN(0, 1, len(P)), [0, .4, 1], [.075, .085, .008])), ('#c8843a', '#e0a850', '#a85a2c')[i % 3], 'hair', 8)
    for i in range(5):
        a = np.array((1.02, .0, 1.42))
        P = smooth([tuple(a), tuple(a+np.array((.38, .10*(i-2), .38+.10*i))), tuple(a+np.array((.85, .14*(i-2), .30+.16*i))), tuple(a+np.array((1.25, .10*(i-2), .55+.20*i)))], 6)
        n.tube(np.array(P), list(np.interp(LIN(0, 1, len(P)), [0, .4, 1], [.09, .10, .010])), ('#c8843a', '#e0a850')[i % 2], 'hair', 9)
    for q in (-1, 1):
        for i, (a, b) in enumerate(((-.55, .45), (.55, .55))):
            P = smooth([(a, q*.28, b+.42), (a+.30, q*.36, b+.58), (a+.55, q*.34, b+.86)], 5)
            n.tube(np.array(P), list(LIN(.060, .008, len(P))), '#e0a850', 'hair', 7)
    put(n.bake(), x, y, z, rz, s)


def paintedcloud(x, y, z, s=1.0, cols=('#d8687a', '#e8b84a', '#5f9a8a', '#5f86b8', '#a87ab0'), seed=4):
    """다섯 빛깔 뭉게구름."""
    n = Net(seed)
    r = n.r
    for i, c in enumerate(cols):
        t = 2*pi*i/len(cols)
        for k in range(4):
            a = t+.35*(k-1.5)
            q = .95+.22*(k % 2)
            P = [(q*math.cos(a+.22*j)*(1-.09*j), q*.62*math.sin(a+.22*j)*(1-.09*j), .16+.10*math.sin(j*1.1+k)) for j in range(5)]
            n.tube(np.array(smooth(P, 5)), list(LIN(.20, .06, 21)), c, 'cloth', 13)
            n.ball((q*math.cos(a), q*.62*math.sin(a), .20), (.25, .22, .18), mul(c, 1.1), 'cloth', 15)
    n.ball((0, 0, .14), (.95, .60, .16), '#ece6dc', 'cloth', 22)
    put(n.bake(), x, y, z, 0, s)


def sweep(n, P, W, paint, kind='cloth', sq=1.0, m=41):
    """길을 따라 굵기가 변하는 몸. paint(u, v)는 빛깔(배열)을 준다."""
    P = np.array(P, float)
    L = len(P)
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    u = np.zeros_like(P)
    u[0] = nrm(np.cross(d[0], (0, 0, 1.)))
    for i in range(1, L):
        q = u[i-1]-d[i]*(u[i-1]@d[i])
        u[i] = q/max(np.linalg.norm(q), 1e-6)
    v = np.cross(u, d)
    T, A = np.meshgrid(LIN(0, 1, L), LIN(0, 2*pi, m), indexing='ij')
    w = np.interp(LIN(0, 1, L), LIN(0, 1, len(W)), W)[:, None]
    G = P[:, None, :]+u[:, None, :]*(w*np.cos(A))[..., None]+v[:, None, :]*(w*sq*np.sin(A))[..., None]
    n.grid(G, np.clip(paint(T, A), 0, 1), kind, flip=True)
    return P, d, u, v


def mermaid(x, y, z, s=1.0, rz=0.0, tail='#c8943c', hair='#1f1a1c'):
    """바위에 앉아 빛나는 구슬을 안은 인어."""
    char(x, y, z-.60*s, s, rz, '#ece0c8', 'long', hands=((-.24, -.44, 1.05), (.24, -.44, 1.05)), hair=hair, trad=False, pants=tail, extra=[(E((0, -.52, 1.10), (.15, .15, .15)), '#f8d878', .004, 'glow')])
    n = Net(4)
    P = np.array(smooth([(0, .02, .41), (.03, -.10, .24), (.26, -.30, .15), (.70, -.38, .15), (1.10, -.26, .17), (1.38, -.02, .30)], 9))
    def paint(T, A):
        a, b = A*7/pi, T*26
        r_ = np.floor(b)
        e = np.hypot(((a+.5*(r_ % 2)) % 1-.5)*1.1, (b-r_)-1.0)
        return lin(tail)[None, None]*(np.where(e < .86, .72+.62*np.clip(1-e, 0, 1), .42)+.10*np.cos(A))[..., None]
    sweep(n, P, [.245, .265, .25, .20, .14, .075], paint, 'glaze')
    o, d = P[-1], nrm(P[-1]-P[-4])
    up = nrm(np.cross(d, (1, 0, 0.2)))
    for q in (-1, 1):                                            # 꼬리지느러미
        U, V = np.meshgrid(LIN(0, 1, 24), LIN(-1, 1, 13), indexing='ij')
        ax = nrm(d*.72+np.array((q*.42, q*.10, .62)))
        sd = nrm(np.cross(ax, (0, -1., .3)))
        w = .20*np.sin(np.clip(.10+U*.9, 0, 1)*pi)**.7
        G = o+ax*(U*.62)[..., None]+sd*(V*w)[..., None]+np.array((0, -.03, 0))*np.sin(U*pi)[..., None]
        c = lin(tail)*(1.05+.35*U+.25*(np.abs(((V*4) % 1)-.5) < .2))[..., None]
        n.grid(G, np.clip(c, 0, 1), 'glaze', flip=False)
        n.grid(G, np.clip(c*.8, 0, 1), 'glaze', flip=True)
    n.tube(np.array([(.250*math.cos(t), .02+.190*math.sin(t), .42) for t in LIN(0, 2*pi, 33)]), .032, '#e0c060', 'gold', 8)
    put(n.bake(), x, y, z, rz, s)


def pagodatower(x, y, z, s=1.0, seed=4):
    """가운데가 구층탑 모양으로 비어 있는 유리 탑."""
    n = Net(seed)
    W_, D_, H_ = 1.35, .62, 5.0
    U, V = np.meshgrid(LIN(-1, 1, 150), LIN(0, 1, 280), indexing='ij')
    lev = np.clip(np.floor(V/.82*9), 0, 8)
    fr = (V/.82*9) % 1
    w = (.80-.072*lev)*np.where(fr > .62, 1.12, .78)*np.where(V > .82, 0, 1)
    w = np.where((V > .82) & (V < .92), .045, w)
    hole = np.abs(U) < w
    grid_ = (np.abs(((U*7) % 1)-.5) > .44) | (np.abs(((V*30) % 1)-.5) > .43)
    f = fuzz(U*2, V*7, 1.5, 4, seed)
    c = np.where(grid_[..., None], lin('#dfe8ea')*(.84+.16*f)[..., None], lin('#7fb0c4')*(.66+.5*f)[..., None])
    c = np.where(hole[..., None], lin('#f4d88a')*(.80+.34*np.abs(np.sin(V*60)))[..., None], c)
    G = np.stack([W_*U, np.where(hole, -D_+.16, -D_), H_*V], -1)
    n.grid(G, np.clip(c, 0, 1), 'glaze', flip=True)
    for q in (-1, 1):
        U2, V2 = np.meshgrid(LIN(-1, 1, 60), LIN(0, 1, 140), indexing='ij')
        g2 = (np.abs(((U2*3) % 1)-.5) > .44) | (np.abs(((V2*30) % 1)-.5) > .43)
        n.grid(np.stack([0*U2+q*W_, D_*U2, H_*V2], -1), np.where(g2[..., None], lin('#dfe8ea'), lin('#6f9fb4')), 'glaze', flip=q > 0)
    n.box((0, 0, H_+.05), (W_+.04, D_+.04, .06), '#e4eaec', 'plaster', .02)
    for i in range(5):
        n.box((-1.05+.525*i, 0, H_+.13), (.20, D_*.72, .02), '#8fb8c8', 'glass', .01)
    n.box((0, 0, .06), (W_+.35, D_+.35, .07), '#c8c0b0', 'granite', .03)
    put(n.bake(), x, y, z, 0, s)


def stonegrotto(x, y, z, s=1.0, seed=5, c=('#c8bca4', '#b8ac94', '#d6cab2')):
    """둥글게 다듬은 돌을 짜 올린 석굴. 앞은 열려 있고 위는 풀이 덮였다."""
    n = Net(seed)
    r = n.r
    for k, (R_, y0, d) in enumerate(((2.25, -.55, .36), (2.10, -.12, .34), (1.98, .30, .34))):
        for i in range(15):
            a, b = pi*i/15, pi*(i+1)/15
            g = .5*(a+b)
            U, V = np.meshgrid(LIN(a+.012, b-.012, 9), LIN(0, 1, 7), indexing='ij')
            f = fuzz(U*4+k, V*2, 1.5, 4, seed+i)
            cc = lin(c[(i+k) % 3])*(.62+.6*f)[..., None]
            q = R_*(1-.30*V)
            n.grid(np.stack([q*np.cos(U), 0*U+y0, q*np.sin(U)], -1), np.clip(cc, 0, 1), 'stone', flip=False)
            W_ = LIN(0, 1, 6)
            U2, V2 = np.meshgrid(LIN(a+.012, b-.012, 9), W_, indexing='ij')
            for Q, fl in ((R_, False), (R_*.70, True)):
                n.grid(np.stack([Q*np.cos(U2), y0+d*V2, Q*np.sin(U2)], -1), mul(c[(i+k) % 3], .92 if fl else 1.0), 'stone', flip=fl)
    A, V = np.meshgrid(LIN(0, pi, 90), LIN(0, 1, 26), indexing='ij')
    f = fuzz(np.cos(A)*3, V*3, 1.6, 5, seed)
    q = 1.55*(1-.18*V**2)
    pan = (np.abs(((A*11/pi) % 1)-.5) > .465)
    n.grid(np.stack([q*np.cos(A), .30+1.05*V, q*np.sin(A)], -1), np.clip(lin('#b8ac94')*(.46+.42*f)[..., None]*np.where(pan, .7, 1)[..., None], 0, 1), 'stone', flip=True)
    U, V = np.meshgrid(LIN(-1, 1, 50), LIN(0, 1, 30), indexing='ij')
    n.grid(np.stack([1.32*U, 0*U+1.32, 1.35*V*np.sqrt(np.clip(1-U**2*.9, 0, 1))], -1), shade('#a89c86', .55+.35*fuzz(U*3, V*3, 1.5, 4, 3)), 'stone', flip=True)
    A, V = np.meshgrid(LIN(-.10, pi+.10, 110), LIN(0, 1, 34), indexing='ij')
    f = fuzz(np.cos(A)*3, V*4+np.sin(A)*2, 1.7, 5, seed+2)
    q = 2.36+.30*np.sin(V*pi)*np.clip(np.sin(A), 0, 1)+.12*(f-.5)
    n.grid(np.stack([q*1.06*np.cos(A), -.15+1.95*V, np.maximum(q*np.sin(A)*(1-.42*V**3), -.1)], -1), shade('#6f9a48', .60+.62*f), 'grass', flip=False)
    put(n.bake(), x, y, z, 0, s)


def bluestair(x, y, z, s=1.0, seed=4, c=('#c8bca4', '#b8ac94', '#d6cab2')):
    """무지개다리를 품은 돌계단과 높은 돌단, 그 위의 문. 불국사 앞마당을 본떴다."""
    n = Net(seed)
    for k in range(7):
        course(n, (-3.6, 0), (-.62, 0), .28*k, .28, .5, c, .46, (0, -1))
        course(n, (.62, 0), (3.6, 0), .28*k, .28, .5, c, .46, (0, -1))
    n.box((0, .85, .98), (3.6, .62, .98), mul(c[0], .9), 'stone', .02)
    n.box((0, .85, 2.0), (3.66, .74, .06), mul(c[2], 1.0), 'granite', .02)
    for i in range(10):
        a = -3.4+.755*i
        if abs(a) > .7:
            n.box((a, .16, 2.24), (.055, .055, .20), c[1], 'granite', .012)
    for q in (-1, 1):
        n.tube(np.array([(q*.72, .16, 2.42), (q*3.5, .16, 2.42)]), .048, c[2], 'granite', 8)
    m = 16
    for i in range(m):                                           # 두 토막 돌계단
        t = i/(m-1)
        Y = -1.95+1.95*t
        h = 2.0*(i+1)/m
        gap = .42 < t < .60
        n.box((0, Y, h-.065), (.60, .075, .065), mul(c[i % 3], 1.05), 'granite', .012)
        if t > .60 or t < .42:
            n.box((0, Y, (h-.13)/2), (.56, .068, max(.01, (h-.13)/2)), mul(c[(i+1) % 3], .85), 'stone', .01)
    for q in (-1, 1):
        n.tube(np.array([(q*.66, -2.0, .22), (q*.66, -.02, 2.22)]), .070, c[2], 'granite', 9)
        T = LIN(0, pi, 17)
        n.tube(np.array([(q*.60, -.95+.36*math.cos(t), .52+.36*math.sin(t)) for t in T]), .075, c[2], 'granite', 9)
        n.ball((q*.66, -2.05, .30), (.11, .11, .16), c[2], 'granite', 12)
    put(n.bake(), x, y, z, 0, s)


def twindam(x0, x1, y, z, h=2.3, m=5, seed=4, c='#c8c2b4'):
    """수문마다 물이 쏟아지는 큰 콘크리트 둑. 위에는 길과 난간이 있다."""
    n = Net(seed)
    L = (x1-x0)/m
    n.box(((x0+x1)/2, y+.30, z+h/2), ((x1-x0)/2, .30, h/2), c, 'plaster', .02)
    n.box(((x0+x1)/2, y+.12, z+h+.06), ((x1-x0)/2+.05, .52, .07), mul(c, 1.05), 'plaster', .02)
    for i in range(m+1):
        a = x0+L*i
        n.box((a, y-.22, z+h/2+.05), (.17, .42, h/2+.05), mul(c, 1.04), 'plaster', .04)
        n.box((a, y+.05, z+h+.42), (.20, .24, .30), mul(c, .96), 'plaster', .03)
        n.box((a, y+.05, z+h+.75), (.27, .32, .05), '#4f7a94', 'tile', .02)
    for i in range(m):
        a = x0+L*(i+.5)
        n.box((a, y+.02, z+h-.18), (L/2-.18, .05, .20), '#c8482c', 'iron', .02)
        U, V = np.meshgrid(LIN(-1, 1, 25), LIN(0, 1, 34), indexing='ij')
        f = fuzz(U*4+i*3, V*5, 1.8, 4, seed+i)
        Y = y-.10-.30*V**.6-.55*np.clip(V-.55, 0, 1)**1.5*2
        n.grid(np.stack([a+U*(L/2-.17), Y-.05*(f-.5), z+(h-.42)*(1-V)+.02], -1), np.clip(lin('#b8d8e4')*(.62+.62*f)[..., None]+np.clip(V-.7, 0, 1)[..., None]*.35, 0, 1), 'water', flip=True)
        for _ in range(26):
            n.ball((a+n.r.uniform(-L/2+.15, L/2-.15), y-.95+n.r.uniform(-.25, .18), z+n.r.uniform(.03, .22)), n.r.uniform(.07, .15), '#eef2f4', 'snow', 9)
    for p in (-.36, .60):
        n.tube(np.array([(x0, y+p, z+h+.40), (x1, y+p, z+h+.40)]), .022, '#ece8e0', 'iron', 6)
        for i in range(int((x1-x0)/.30)+1):
            n.rods([(x0+.30*i, y+p, z+h+.10)], [(x0+.30*i, y+p, z+h+.40)], .013, '#ece8e0', 'iron', 4)
    n.bake()


def contbox(n, x, y, z, L=.92, w=.36, h=.36, c='#c8443a'):
    """골이 진 쇠 짐 상자(컨테이너)."""
    n.box((x, y, z+h), (L, w, h), c, 'glaze', .015)
    m = int(L*18)
    for q in (-1, 1):
        for i in range(m):
            n.box((x-L+.05+(2*L-.10)*i/(m-1), y+q*(w+.006), z+h), (.018, .010, h-.05), mul(c, .70 if i % 2 else 1.12), 'glaze', .004)
        n.box((x, y+q*w, z+.03), (L, .02, .03), mul(c, .6), 'iron', .006)
        n.box((x, y+q*w, z+2*h-.03), (L, .02, .03), mul(c, .8), 'iron', .006)
    for i in range(m):
        n.box((x-L+.05+(2*L-.10)*i/(m-1), y, z+2*h+.004), (.016, w-.04, .006), mul(c, 1.18), 'glaze', .003)
    for q in (-1, 1):
        n.box((x+q*(L+.008), y, z+h), (.010, w-.03, h-.03), mul(c, .86), 'glaze', .006)
        for k in (-.5, -.12, .12, .5):
            n.rods([(x+q*(L+.024), y+k*w*1.2, z+.05)], [(x+q*(L+.024), y+k*w*1.2, z+2*h-.05)], .013, '#c8ccd0', 'iron', 5)


def contstack(x, y, z, s=1.0, rz=0.0, cols=('#c8443a', '#3f78a8', '#d8a03c')):
    """부두에 쌓아 둔 짐 상자."""
    n = Net(4)
    for i, c in enumerate(cols):
        contbox(n, .10*(i % 2)-.05, (0, .82, .40)[i % 3], (0, 0, .73)[i % 3], .92, .36, .36, c)
    put(n.bake(), x, y, z, rz, s)


def conttruck(x, y, z, s=1.0, rz=0.0, cab='#3f78a8', box='#c8803a'):
    """짐 상자를 실은 화물차. 앞은 -X."""
    from zoo import truck
    truck(x, y, z, s, rz, cab)
    n = Net(5)
    contbox(n, .40, 0, .46, .76, .36, .30, box)
    put(n.bake(), x, y, z, rz, s)


def rainbowjet(x0, x1, y, z, h, seed=4, L=1.35):
    """다리 난간에서 활처럼 떨어지는 일곱 빛깔 물줄기."""
    n = Net(seed)
    r = n.r
    C = np.stack([lin(c) for c in ('#e8504a', '#f0953a', '#f0d850', '#5fc070', '#4fa0e0', '#7a68d0', '#c868c0')])
    U, T = np.meshgrid(LIN(0, 1, 420), LIN(0, 1, 44), indexing='ij')
    X = x0+(x1-x0)*U
    st = fuzz(X*7, T*.5, 1.0, 3, seed)
    wob = .5+.5*np.sin(X*26+st*3)
    a = np.clip(U*7-.5, 0, 6)
    i0 = np.clip(a.astype(int), 0, 5)
    c = C[i0]*(1-(a-i0))[..., None]+C[i0+1]*(a-i0)[..., None]
    reach = L*(1+.10*np.sin(X*3.1)+.16*(st-.5))
    Y = y-reach*T
    Z = z+(h-z)*(1+.16*np.sin(np.clip(T/.42, 0, 1)*pi)*1.0-T**2.1)
    G = np.stack([X, Y-.035*wob, np.maximum(Z, z)], -1)
    lum = (.70+.55*wob)*(1+.25*np.sin(T*pi))
    col = c*lum[..., None]
    col = col+np.clip((T-.72)/.28, 0, 1)[..., None]**1.5*.55+np.clip(wob-.86, 0, 1)[..., None]*1.6
    n.grid(G, np.clip(col, 0, 1), 'water', flip=True)
    for k in range(int((x1-x0)*52)):
        q = r.random()
        i = int(np.clip(q*7, 0, 6))
        n.ball((x0+(x1-x0)*q, y-L+r.uniform(-.38, .10), z+r.uniform(.0, .16)), (r.uniform(.05, .11),)*3, np.clip(C[i]*.35+.62, 0, 1), 'snow', 8)
    n.bake()


def leafup(x, y, z, s=1.0, rz=0.0, c='#4f8f3a', seed=4):
    """줄기를 쥐고 드는 아이 키만 한 잎. (x, y, z)는 손의 자리."""
    n = Net(seed)
    n.tube(np.array(smooth([(.06, -.02, -.85), (.02, 0, 0), (0, .06, .55)], 8)), list(LIN(.040, .055, 17)), '#7fa04a', 'leaf', 9)
    U, V = np.meshgrid(LIN(-1, 1, 81), LIN(0, 1, 70), indexing='ij')
    w = .98*np.sin(np.clip(V*.94+.06, 0, 1)**.72*pi)**.75
    lobe = 1+.05*np.abs(np.sin(V*16))
    X = w*lobe*U
    B = V*1.95-.25*(1-np.abs(U))*0-.34*np.abs(U)**1.6*(1-V)**2
    lift = .22*np.abs(U)**2*w-.28*V**2
    d, up = np.array((0, .62, .785)), np.array((0, -.785, .62))
    G = np.array((0, .06, .50))+np.stack([X, 0*X, 0*X], -1)+d*B[..., None]+up*lift[..., None]
    f = fuzz(U*4, V*5, 1.4, 4, seed)
    mid = np.abs(U)*w < .045
    vein = np.abs(((V*9+np.abs(U)*2.6*w) % 1)-.5) < .045
    t = lin(c)*(.62+.55*f)[..., None]
    t = np.where((mid | vein)[..., None], lin('#b8d088')*(.9+.2*f)[..., None], t)
    n.grid(G, np.clip(t, 0, 1), 'leaf', flip=False)
    n.grid(G-up*.03, mul(c, .75), 'leaf', flip=True)
    put(n.bake(), x, y, z, rz, s)


def heartlock(x, y, z, s=1.0, rz=0.0, c='#c8283c'):
    """사랑을 적어 거는 하트 모양 자물쇠."""
    n = Net(4)
    t = LIN(0, 2*pi, 90)
    hx, hz = .62*np.sin(t)**3, .62*(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))/16
    for sgn in (-1, 1):
        q = LIN(0, 1, 16)
        G = np.stack([np.outer(q, hx), sgn*(.06+.12*np.sqrt(np.clip(1-q[:, None]**2.4, 0, 1)))*np.ones((1, 90)), .72+np.outer(q, hz)], -1)
        n.grid(G, c, 'glaze', flip=sgn < 0)
    n.grid(np.stack([np.stack([hx, 0*hx+a, .72+hz], 1) for a in LIN(-.06, .06, 3)], 0), mul(c, .8), 'glaze', flip=False)
    n.tube(np.array(smooth([(-.30, 0, 1.20), (-.32, 0, 1.62), (0, 0, 1.92), (.32, 0, 1.62), (.30, 0, 1.20)], 8)), .070, '#c8ccd0', 'iron', 12)
    n.ball((0, -.19, .80), (.075, .02, .075), '#f0d070', 'gold', 14)
    n.box((0, -.19, .68), (.030, .02, .09), '#f0d070', 'gold', .01)
    put(n.bake(), x, y, z, rz, s)


def apsara(x, y, z, s=1.0, rz=0.0, top='#ece6d8', skirt='#8fc0b4', scarf='#e8c878', seed=4):
    """긴 천 자락을 날리며 하늘을 나는 선녀(비천). 머리는 왼쪽 위, 발은 오른쪽으로 흐른다."""
    from figures import hanbok
    from models import pose
    d = 1 if rz >= 0 else -1
    pose(lambda: hanbok(0, 0, -1.05, 1.0, 0, top, skirt, 2, '#c8443a', False, True), x, y, z, 0, -d*.92, 0, s)
    n = Net(seed)
    for k, (P, w) in enumerate((([(-1.15, -.25, .15), (-1.05, .02, .95), (-.20, .10, 1.42), (.75, .12, 1.10), (1.55, .10, 1.30), (2.35, .08, .95)], .15), ([(-.30, -.32, -.45), (.45, -.25, -.62), (1.10, -.05, -.35), (1.75, .02, -.62), (2.45, .05, -.30)], .13), ([(-.85, .10, .55), (.10, .16, .92), (.95, .16, .60), (1.70, .14, .82), (2.20, .12, .52)], .10))):
        Q = np.array(smooth([(d*a, b, c) for a, b, c in P], 10))
        T = LIN(0, 1, len(Q))
        nr = np.gradient(Q, axis=0)
        nr /= np.linalg.norm(nr, axis=1)[:, None]
        sd = np.cross(nr, (0, -1., 0))
        ww = w*np.interp(T, [0, .08, .8, 1], [.25, 1, .9, .08])*(1+.18*np.sin(T*20))
        V = LIN(-1, 1, 7)
        G = Q[:, None, :]+sd[:, None, :]*(ww[:, None]*V[None])[..., None]+np.array((0, .05, 0))*np.sin(T*16)[:, None, None]*V[None, :, None]
        c = lin((scarf, '#e8a0a8', '#a8c8e0')[k])*(.82+.28*np.sin(T*18))[:, None, None]*np.ones((1, 7, 1))
        n.grid(G, np.clip(c, 0, 1), 'cloth', flip=True)
        n.grid(G+np.array((0, .02, 0)), np.clip(c*.7, 0, 1), 'cloth', flip=False)
    put(n.bake(), x, y, z, 0, s)


def magnolia(x, y, z, h=3.0, seed=4, c=('#f4efe6', '#ece4da', '#f0dfe0')):
    """잎보다 먼저 하얀 꽃을 가득 피운 목련."""
    n = Net(seed)
    r = n.r
    k = h/3.0
    limb(n, [(0, 0, -.1*k), (-.05*k, 0, .5*k), (.04*k, .02, 1.0*k)], .15*k, .09*k, '#8a7a6a')
    tips = []
    for i in range(8):
        a = 2*pi*i/8+r.uniform(-.2, .2)
        e = np.array((1.25*math.cos(a)*k, .80*math.sin(a)*k, r.uniform(1.65, 2.25)*k))
        limb(n, [(.02*k, .02, .85*k), tuple(e*(.42, .42, .62)), tuple(e)], .070*k, .024*k, '#8a7a6a', k=4)
        tips.append(e)
        for _ in range(3):
            b = e*r.uniform(.45, .85)+(0, 0, .55*k*(1-r.random()*.3))*np.array((0, 0, .6))
            f = b+np.array((r.uniform(-.60, .60), r.uniform(-.50, .35), r.uniform(.25, .85)))*k
            limb(n, [tuple(b), tuple((b+f)/2+(0, 0, .05*k)), tuple(f)], .030*k, .014*k, '#8a7a6a', k=3)
            tips.append(f)
    limb(n, [(.04*k, .02, 1.0*k), (.10*k, 0, 1.7*k), (.02*k, 0, 2.7*k)], .085*k, .026*k, '#8a7a6a', k=4)
    tips.append(np.array((.02, 0, 2.72))*k)
    for t in tips:
        q = r.uniform(1.35, 1.75)*k
        cc = lin(c[int(r.integers(3))])
        for j in range(6):
            a = 2*pi*j/6+r.random()
            o = np.array(t)+np.array((.075*math.cos(a), .075*math.sin(a), .075))*q
            n.ball(tuple(o), (.055*q, .050*q, .105*q), np.clip(cc*(.90+.14*(j % 2)), 0, 1), 'cloth', 8)
        n.ball(tuple(np.array(t)+np.array((0, 0, -.02))*q), (.05*q, .05*q, .05*q), '#a87a8a', 'cloth', 7)
    put(n.bake(), x, y, z)


def mangrove(x, y, z, s=1.0, seed=4):
    """물속으로 활처럼 뿌리를 내린 맹그로브 나무."""
    n = Net(seed)
    r = n.r
    limb(n, [(0, 0, .75), (.04, 0, 1.15), (-.03, .02, 1.65)], .15, .10, '#8a6a4c')
    for i in range(17):
        a = 2*pi*i/17+r.uniform(-.12, .12)
        R_, h = r.uniform(.72, 1.18), r.uniform(.62, 1.05)
        P = [(.06*math.cos(a), .06*math.sin(a), h), (R_*.42*math.cos(a), R_*.36*math.sin(a), h*.90), (R_*.80*math.cos(a), R_*.68*math.sin(a), h*.45), (R_*math.cos(a), R_*.85*math.sin(a), -.06)]
        n.tube(np.array(smooth(P, 6)), list(LIN(.062, .040, 19)), ('#8a6a4c', '#9a7a5a', '#7a5a3e')[i % 3], 'wood', 8, bark=.10)
    for i in range(7):
        a = 2*pi*i/7+.3
        limb(n, [(0, 0, 1.35), (.45*math.cos(a), .35*math.sin(a), 1.75), (.80*math.cos(a), .60*math.sin(a), 1.98)], .060, .025, '#8a6a4c', k=4)
    B_ = [(0, .1, 2.38, .52), (-.66, 0, 2.08, .44), (.66, 0, 2.12, .46), (-.30, -.42, 2.12, .42), (.36, -.40, 2.16, .42), (-.35, .42, 2.22, .42), (.38, .42, 2.22, .42)]
    crown(n, [(a, b, c, e, e*.9, e*.74) for a, b, c, e in B_], ('#4f8a3a', '#6fa84a', '#3f7a34', '#86b85a'), .085, 150, seed, .75, 'leaf', .55)
    put(n.bake(), x, y, z, 0, s)


def starlamp(x, y, z, s=1.0, c='#f8d860'):
    """장대 끝에 단 별 등불."""
    n = Net(3)
    t = LIN(0, 2*pi, 11)
    q = np.where(np.arange(11) % 2 == 0, .62, .27)
    P = np.stack([q*np.sin(t), 0*t, .0+q*np.cos(t)], 1)
    for sg in (-1, 1):
        G = np.stack([np.tile(np.array((0, sg*.17, 0)), (11, 1)), P*(.55, 1, .55)+(0, sg*.10, 0), P], 0)
        n.grid(G, np.stack([np.tile(np.clip(lin(c)*k, 0, 1), (11, 1)) for k in (1.25, 1.05, .82)], 0), 'glow', flip=sg < 0)
    n.rods([(0, 0, -.35)], [(0, 0, -1.6)], .026, '#8a6240', 'wood', 7)
    n.tube(np.array([(0, 0, -.35), (0, 0, -.25)]), .06, '#c8a03c', 'gold', 9)
    put(n.bake(), x, y, z, 0, s)


from models9 import *  # noqa
