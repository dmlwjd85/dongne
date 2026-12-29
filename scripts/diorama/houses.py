"""동네 칸과 가운데 지도에 놓는 보통 집들. 명소보다 작게 짓는다.

특정 건물을 옮긴 것이 아니라 시대마다의 특징(기와집, 복도식 아파트, 유리 고층)을 실제 비율로 지어낸 것이다.
"""
import math, random
import numpy as np
from toys import *
import clay
from net import Net, fuzz, nrm, smooth
from figures import mul, mixt
from goods import tame, window

LIN = np.linspace
pi = math.pi


def flat_(n, V, c, kind):
    """네모난 면 하나(앞에서 본 순서로 왼아래, 오른아래, 오른위, 왼위)."""
    V = np.array(V, float)
    m = nrm(np.cross(V[1]-V[0], V[3]-V[0]))
    n.raw(V, np.broadcast_to(m, V.shape), [[0, 1, 2], [0, 2, 3]], lin(c) if isinstance(c, (str, tuple)) else c, kind)


def slabhome(n, x, y, z, w=1.3, d=.40, floors=6, fh=.40, wall='#e9e2d4', line='#c9694a', door='#4f7f78', seed=1, stair=1, number='101'):
    """복도식 아파트 한 동. 층마다 긴 복도와 난간이 있고 한쪽에 계단탑이 선다."""
    r = random.Random(seed)
    h = floors*fh+.10
    wc = tame(wall, .8, .92)
    n.box((x, y, z+h/2), (w, d, h/2), wc, 'plaster', .012)
    n.box((x, y, z+.05), (w+.04, d+.06, .06), '#a59b8d', 'granite', .012)
    k = max(3, int(round(2*w/.44)))
    u = 2*w/k
    C_, H_, T_ = [], [], []
    G_, GH, GT = [], [], []
    for f in range(floors):
        b = z+.10+fh*f
        n.box((x, y-d-.075, b), (w, .085, .020), mul(wc, .93), 'plaster', .004)                       # 복도 바닥
        n.box((x, y-d-.150, b+.085), (w, .014, .070), wc if f % 2 else mixt(wc, '#ffffff', .3), 'plaster', .004)   # 난간
        if f in (floors-1, 0):
            n.box((x, y-d-.166, b+.085), (w, .004, .018), line, 'plaster', .001)
        for i in range(k):
            a = x-w+u*(i+.5)
            G_.append((a-u*.20, y-d-.006, b+.165))
            GH.append((u*.115, .008, .135))
            GT.append(door)
            on = r.random() < .20
            C_.append((a+u*.15, y-d-.006, b+.215))
            H_.append((u*.155, .008, .080))
            T_.append('#ffd98c' if on else '#5f7f92')
            n.box((a+u*.15, y-d-.012, b+.215), (.006, .008, .080), '#e8e2d6', 'plaster', .001)
        for i in range(k+1):                                     # 난간 기둥
            a = x-w+u*i
            n.rods([(a, y-d-.150, b+.02)], [(a, y-d-.150, b+fh)], .010, mul(wc, .96), 'plaster', 5)
    glass = [i for i, t in enumerate(T_) if t != '#ffd98c']
    warm = [i for i, t in enumerate(T_) if t == '#ffd98c']
    pick = lambda A, I: [A[i] for i in I]
    n.boxes(pick(C_, glass), pick(H_, glass), pick(T_, glass), 'glass', .002, part=n.p+1)
    n.p += 1
    if warm:
        n.boxes(pick(C_, warm), pick(H_, warm), pick(T_, warm), 'glow', .002, part=n.p+1)
        n.p += 1
    n.boxes(G_, GH, GT, 'glaze', .002, part=n.p+1)
    n.p += 1
    for f in range(floors):                                      # 옆벽의 작은 창
        for q in (-.35, .35):
            window(n, x+w+.004, y+q*d, z+.10+fh*(f+.55), .055, .075, '#5f7f92', '#e8e2d6', 1, r.random() < .15, True, 1)
    n.box((x+w+.006, y, z+h*.5), (.004, .035, h*.46), line, 'plaster', .001)
    s = x+stair*(w+.17)                                          # 계단탑
    sh = h+.36
    n.box((s, y-.06, z+sh/2), (.20, d*.95, sh/2), mixt(wc, line, .10), 'plaster', .012)
    n.box((s, y-.06-d*.95-.006, z+sh*.50), (.075, .008, sh*.40), '#6a8a9a', 'glass', .002)
    for i in range(int(sh/.2)):
        n.box((s, y-.06-d*.95-.012, z+.2+.2*i), (.085, .008, .010), '#e8e2d6', 'plaster', .001)
    n.box((s, y-.06, z+sh+.02), (.23, d*.95+.03, .03), line, 'plaster', .008)
    n.box((s, y-.06-d*.95-.10, z+.24), (.20, .13, .022), line, 'plaster', .006)
    top = z+h
    n.box((x, y, top+.015), (w+.05, d+.05, .030), mul(wc, .95), 'plaster', .008)
    for q in (-1, 1):
        n.box((x, y+q*(d+.02), top+.085), (w+.04, .022, .060), wc, 'plaster', .006)
        n.box((x+q*(w+.02), y, top+.085), (.022, d+.04, .060), wc, 'plaster', .006)
    n.box((x, y, top+.034), (w-.02, d-.02, .008), '#7f9a7c', 'pave', .002)
    for i, a in enumerate((-.45, -.12)):                         # 물탱크
        n.rods([(x+w*a, y+.04, top+.04)], [(x+w*a, y+.04, top+.24)], .095, '#6f97ad', 'glaze', 18)
        n.ball((x+w*a, y+.04, top+.24), (.095, .095, .030), '#7fa8bd', 'glaze', 12)
    n.rods([(x+w*.55, y, top+.04), (x+w*.47, y, top+.42), (x+w*.49, y, top+.34)], [(x+w*.55, y, top+.50), (x+w*.63, y, top+.42), (x+w*.61, y, top+.34)], .010, '#8f9498', 'iron', 5)
    label(n, number, s, y-.06-d*.95-.016, z+sh-.17, .30, '#ffffff', line)


def label(n, text, x, y, z, w, ink, bg):
    """벽에 칠한 동 번호."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 60, 28
    im = Image.new('RGB', (W*4, H*4), bg)
    ImageDraw.Draw(im).text((W*2, H*2), text, font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 84), fill=ink, anchor='mm')
    a = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)/255
    a = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
    U, V = np.meshgrid(LIN(0, 1, W), LIN(0, 1, H), indexing='ij')
    n.grid(np.stack([x+(U-.5)*w, np.full_like(U, y), z+(V-.5)*w*H/W], -1), a[((1-V)*(H-1)).round().astype(int), (U*(W-1)).round().astype(int)], 'plaster', flip=False)


# ------------------------------------------------------------------ 신도시의 고층
def skin_(U, V, w, h, glass, frame, seed, lit=.10, fw=.115, fh=.150, fat=.020):
    """유리벽의 빛깔. U, V는 벽을 따라간 길이와 높이."""
    i, j = np.floor(U/fw), np.floor(V/fh)
    a, b = (U/fw-i)*fw, (V/fh-j)*fh
    e = np.minimum(np.minimum(a, fw-a), np.minimum(b, fh-b))
    v = np.abs(np.sin(i*12.9898+j*78.233+seed)*43758.5453) % 1
    g = lin(glass)*(.55+.55*V/h+.30*v)[..., None]+lin('#cfe4ee')*(.20*np.clip(np.sin((U*.9+V*.55)*2.2+seed), 0, 1)**3)[..., None]
    on = (v > 1-lit)[..., None]
    g = np.where(on, lin('#ffd98a')*1.05, g)
    return np.where((e < fat*.5)[..., None], lin(frame)*.92, g)


def tower_(n, x, y, z, w, d, h, glass='#4f86a8', frame='#e6ebee', seed=1, twist=0.0, taper=0.0, slope=0.0, roundness=.0, crownc=None, lit=.10, fins=0):
    """유리 고층 한 채. twist는 비틀림(라디안), taper는 위로 갈수록 가늘어짐, slope는 비스듬히 잘린 꼭대기 높이."""
    m = 26
    per = []
    for k in range(4):                                           # 둘레를 따라간 점과 길이
        a, b = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))][k]
        t = LIN(0, 1, m)
        per.append(np.stack([a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t], 1))
    v = LIN(0, 1, 90)
    acc = 0.0
    for k, P in enumerate(per):
        X, Y = np.meshgrid(v, P[:, 0], indexing='ij')[1], np.meshgrid(v, P[:, 1], indexing='ij')[1]
        Vv = v[:, None]*np.ones(m)
        if roundness:
            q = np.maximum(np.abs(X)**(2/roundness)+np.abs(Y)**(2/roundness), 1e-6)**(-roundness/2)
            X, Y = X*q, Y*q
        s = 1-taper*Vv
        X, Y = X*w*s, Y*d*s
        th = twist*Vv
        X, Y = X*np.cos(th)-Y*np.sin(th), X*np.sin(th)+Y*np.cos(th)
        Z = z+Vv*(h+slope*(X/w))
        G = np.stack([x+X, y+Y, Z], -1)
        L = 2*(w if k % 2 == 0 else d)
        U = acc+LIN(0, L, m)[None]*np.ones((90, 1))
        n.grid(G, np.clip(skin_(U+.5, Vv*h, L, h, glass, frame, seed+k*3, lit), 0, 1), 'glass', flip=True)
        if k in (0, 1) and fins:                                 # 세로로 선 흰 날개
            for i in range(fins+1):
                j = int(round(i*(m-1)/fins))
                e = G[:, j]+np.array((0, -.012, 0) if k == 0 else (.012, 0, 0))
                n.tube(e[::6], .014, frame, 'plaster', 5)
        acc += L
    # 꼭대기
    c = crownc or frame
    t = 1-taper
    P = np.array([(-w*t, -d*t), (w*t, -d*t), (w*t, d*t), (-w*t, d*t)])
    if roundness:
        a = LIN(0, 2*pi, 33)[:-1]
        P = np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**roundness*w*t, np.sign(np.sin(a))*np.abs(np.sin(a))**roundness*d*t], 1)
    R_ = np.array([[math.cos(twist), -math.sin(twist)], [math.sin(twist), math.cos(twist)]])
    P = P @ R_.T
    Z = z+h+slope*(P[:, 0]/w)
    ring = np.stack([x+P[:, 0], y+P[:, 1], Z], 1)
    mid = np.array((x, y, z+h))
    V = np.concatenate([[mid], ring])
    k = len(ring)
    nr = nrm(np.array((-slope/w, 0, 1.)))
    n.raw(V-[0, 0, .01], np.broadcast_to(nr, V.shape), [(0, 1+i, 1+(i+1) % k) for i in range(k)], lin(mul(c, .80)), 'plaster')
    n.tube(np.concatenate([ring, ring[:1]])+[0, 0, .02], .030, c, 'plaster', 7, cap=False)
    return z+h


def mast(n, x, y, z, h=.5):
    n.rods([(x, y, z)], [(x, y, z+h)], .020, '#d8dde0', 'iron', 7, r2=.005)
    n.ball((x, y, z+h), .020, '#d8523f', 'glow', 8)


def roofgarden(n, x, y, z, w, d, seed=1):
    r = random.Random(seed)
    n.box((x, y, z+.02), (w, d, .02), '#6f9a52', 'grass', .01)
    for i in range(6):
        n.ball((x+r.uniform(-.8, .8)*w, y+r.uniform(-.8, .8)*d, z+.07), (r.uniform(.05, .09),)*3, ('#4f8a42', '#6aa552')[i % 2], 'leaf', 8)


def podium(n, x, y, z, w, d, h=.42, wall='#ddd6c9', sign='#c9694a', seed=1):
    """고층 발치의 상가. 앞은 유리 진열창이다."""
    r = random.Random(seed)
    n.box((x, y, z+h/2), (w, d, h/2), wall, 'plaster', .02)
    n.box((x, y, z+h+.015), (w+.05, d+.05, .025), mul(wall, 1.03), 'plaster', .01)
    k = max(3, int(round(2*w/.36)))
    for i in range(k):
        a = x-w+2*w*(i+.5)/k
        on = r.random() < .5
        n.box((a, y-d-.006, z+h*.42), (w/k*.80, .010, h*.30), '#ffdca0' if on else '#5f8296', 'glow' if on else 'glass', .003)
        n.box((a, y-d-.055, z+h*.80), (w/k*.86, .055, .020), (sign, '#4f7f9a', '#6f9a62', '#d0a040')[i % 4], 'cloth', .006)


def tram(n, x, y, z, s=1.0, c='#4f8fa0'):
    """길을 도는 작은 전차."""
    for i in range(2):
        a = x+(i-.5)*.86*s
        n.box((a, y, z+.20*s), (.40*s, .15*s, .15*s), '#eef0ec', 'glaze', .04*s)
        n.box((a, y, z+.23*s), (.375*s, .156*s, .062*s), '#4a6a7c', 'glass', .012*s)
        n.box((a, y, z+.105*s), (.402*s, .153*s, .022*s), c, 'glaze', .006*s)
        n.box((a, y, z+.045*s), (.32*s, .11*s, .035*s), '#3f4448', 'iron', .008*s)


def road(n, P, w=.42, z=.03, mark=True):
    """아스팔트 길."""
    P = np.array(smooth([(*p, 0) for p in P], 10))[:, :2]
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N_ = np.stack([-T[:, 1], T[:, 0]], 1)
    for a, b, c, h, k in ((-w-.07, w+.07, '#c9c0b0', 0, 'pave'), (-w, w, '#5f6068', .010, 'pave')):
        dip = -.16*np.clip((np.abs(P[:, 0])-4.05)/.40, 0, 1)**1.5   # 칸 가장자리는 둥글게 내려간다
        G = np.stack([np.concatenate([P+N_*(a+(b-a)*t), (z+h+dip)[:, None]], 1) for t in LIN(0, 1, 7)], 1)
        n.grid(G, np.clip(lin(c)*(.92+.14*fuzz(G[..., 0]*3, G[..., 1]*3, 2, 4, 3))[..., None], 0, 1), k, flip=False)
    if mark:
        for i in range(2, len(P)-3, 6):
            q = [np.array((*P[i+j], z+.016)) for j in (0, 2)]
            n.tube(np.array(q), .016, '#e8d9a0', 'plaster', 4)


# ------------------------------------------------------------------ 터 닦기
def stakes(n, P, z, h=.62, gate=None, flag='#c8402f'):
    """나무 말뚝을 박고 새끼줄을 두른 터. gate는 (앞줄에서 비워 둘 왼쪽, 오른쪽 비율)."""
    r = n.r
    f = z if callable(z) else (lambda x, y: z)
    top = {}
    for i, (x, y) in enumerate(P):
        a, b = r.uniform(-.03, .03, 2)
        n.rods([(x, y, f(x, y)-.1)], [(x+a, y+b, f(x, y)+h)], .062, '#8a6238', 'wood', 9, r2=.052)
        top[i] = np.array((x+a, y+b, f(x, y)+h-.10))
        if i % 2 == 0:
            U, V = np.meshgrid(LIN(0, 1, 9), LIN(0, 1, 5), indexing='ij')
            n.rods([(x+a, y+b, f(x, y)+h)], [(x+a, y+b, f(x, y)+h+.36)], .010, '#c9b48a', 'wood', 5)
            n.grid(np.stack([x+a+.26*U, y+b+.03*np.sin(U*6), f(x, y)+h+.20+.15*V*(1-U*.8)+.06*U], -1), flag, 'cloth', flip=True)
    k = len(P)
    for i in range(k):
        A, B = top[i], top[(i+1) % k]
        parts = [(0., 1.)] if i or gate is None else [(0., gate[0]), (gate[1], 1.)]
        for a, b in parts:
            Q = [A+(B-A)*(a+(b-a)*t)-np.array((0, 0, (.10 if gate is None or i else .05)*math.sin(pi*t))) for t in LIN(0, 1, 15)]
            n.tube(np.array(Q), .024, '#cdb078', 'straw', 7)
            for e in (a, b):
                if 0 < e < 1:
                    p = A+(B-A)*e
                    n.rods([(p[0], p[1], f(p[0], p[1])-.1)], [(p[0], p[1], p[2]+.10)], .052, '#8a6238', 'wood', 8, r2=.045)
    return n


def bricks(n, x, y, z, k=4, rows=4, seed=2):
    """벽돌 더미."""
    r = random.Random(seed)
    for j in range(rows):
        for i in range(k-j//2):
            for d in range(2):
                n.box((x+.21*(i+.25*(j % 2))+.10*(j//2), y+.24*d, z+.045+.092*j), (.095, .11, .042), ('#a8553c', '#b8654a', '#9a4a34')[r.randrange(3)], 'plaster', .006, rz=r.uniform(-.05, .05))


def timbers(n, x, y, z, L=1.3, k=4):
    """켜켜이 쌓은 각재."""
    for j in range(3):
        for i in range(k-j):
            n.box((x, y+.15*(i+.5*j), z+.06+.125*j), (L/2, .062, .055), ('#b98a52', '#a87842', '#c9985e')[(i+j) % 3], 'wood', .006)


def barrow(n, x, y, z, s=1.0):
    """외바퀴 손수레와 흙."""
    p = lambda a, b, c: (x+a*s, y+b*s, z+c*s)
    n.rods([p(-.42, -.05, .13)], [p(-.42, .05, .13)], .13*s, '#3a3a3c', 'iron', 18)
    for q in (-1, 1):
        n.rods([p(-.42, q*.07, .13)], [p(.52, q*.20, .34)], .018*s, '#8a5a34', 'wood', 6)
        n.rods([p(.14, q*.15, .26)], [p(.20, q*.17, 0)], .015*s, '#6a6e72', 'iron', 5)
    n.box(p(0, 0, .34), (.27*s, .19*s, .085*s), '#4f8f7a', 'iron', .02*s)
    n.ball(p(0, 0, .42), (.22*s, .15*s, .10*s), '#8a6a48', 'soil', 12)

