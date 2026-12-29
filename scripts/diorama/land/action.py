"""찬스 칸과 세금 칸. 모든 도시가 함께 쓰고 자라지 않는다."""
import cv2
from parts import *
from net import Net, nrm, smooth
from goods import tame
from models import ink

PAVE = ('#b9b2a6', '#c9c2b5', '#a9a296', '#d3ccbf')
LIN = np.linspace


def lean(ob, back, turn, x, y, z):
    """세워 빚은 것(앞이 -Y)을 turn만큼 갸웃하고 뒤로 기대어 (x, y, z)에 세운다."""
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = (Matrix.Rotation(-back, 3, 'X') @ Matrix.Rotation(turn, 3, 'Y')).to_quaternion()
    ob.location = (x, y, z)


def picture(draw, w, h, n=420):
    """PIL 붓으로 그린 그림(선형 색)."""
    from PIL import Image, ImageDraw
    W, H = int(n*w/max(w, h)), int(n*h/max(w, h))
    im = Image.new('RGB', (W*2, H*2))
    draw(ImageDraw.Draw(im), W*2, H*2)
    a = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)/255
    return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)


def card(x, y, z, back, turn, c, edge, face):
    """금박 테를 두른 두꺼운 카드."""
    w, h, r, t = 1.72, 2.42, .30, .13
    gold, deep = '#d9b25a', edge

    def draw(p, W, H):
        p.rectangle([0, 0, W, H], fill=c)
        u = W/(2*w)
        for i in range(0, H, 6):                                 # 종이의 결
            p.line([(0, i), (W, i)], fill=deep, width=1)
        for e, k in ((.17, .045), (.27, .018)):
            p.rounded_rectangle([e*u, e*u, W-e*u, H-e*u], (r-.06)*u, outline=gold, width=max(2, int(k*u)))
        for sx in (0, 1):                                        # 네 귀의 구름무늬
            for sy in (0, 1):
                for dx, dy, q in ((.62, .58, .17), (.86, .54, .12), (.58, .82, .12)):
                    a, b = (dx*u if not sx else W-dx*u), (dy*u if not sy else H-dy*u)
                    p.ellipse([a-q*u, b-q*u, a+q*u, b+q*u], outline=gold, width=max(2, int(.022*u)))
        if not face:
            for q in (.95, .80, .28):
                p.ellipse([W/2-q*u, H/2-q*u, W/2+q*u, H/2+q*u], outline=gold, width=max(2, int(.03*u)))
            for i in range(12):
                a = 2*pi*i/12
                p.line([(W/2+.32*u*math.cos(a), H/2+.32*u*math.sin(a)), (W/2+.78*u*math.cos(a), H/2+.78*u*math.sin(a))], fill=gold, width=max(2, int(.022*u)))
    A = picture(draw, w, h)
    n = Net(4)
    U, V = np.meshgrid(LIN(-1, 1, 150), LIN(-1, 1, 210), indexing='ij')
    q = np.maximum(np.abs(V)*h-(h-r), 0)
    X = U*(w-(r-np.sqrt(np.maximum(r*r-q*q, 0))))
    col = A[np.clip(((1-V)/2*(A.shape[0]-1)).round().astype(int), 0, A.shape[0]-1), np.clip(((X/w+1)/2*(A.shape[1]-1)).round().astype(int), 0, A.shape[1]-1)]
    n.grid(np.stack([X, np.full_like(X, -t), V*h], -1), col, 'plaster', flip=False)
    P = []
    for a in LIN(0, 2*pi, 73):                                   # 카드의 두께
        cx, cz = math.copysign(w-r, math.cos(a)), math.copysign(h-r, math.sin(a))
        P.append((cx+r*math.cos(a), cz+r*math.sin(a)))
    P = np.array(P+P[:1])
    G = np.stack([np.stack([P[:, 0], np.full(len(P), k), P[:, 1]], 1) for k in (-t, -.02, t)])
    n.grid(G, lin('#efe6d2'), 'plaster', flip=True)
    if face:                                                     # 도톰한 금빛 물음표
        Q = smooth([(-.80, -t-.05, .92), (-.62, -t-.05, 1.42), (-.05, -t-.05, 1.66), (.58, -t-.05, 1.44), (.80, -t-.05, .92), (.56, -t-.05, .42), (.16, -t-.05, .10), (.02, -t-.05, -.28), (.0, -t-.05, -.62)], 14)
        for _ in range(40):
            Q[1:-1] = (Q[:-2]+2*Q[1:-1]+Q[2:])/4
        n.tube(Q, np.interp(LIN(0, 1, len(Q)), [0, .12, .5, .85, 1], [.15, .22, .25, .20, .17]), '#e2bd62', 'gold', 14)
        n.ball((0, -t-.05, -1.28), .25, '#e2bd62', 'gold', 20)
    ob = n.bake()
    lean(ob, back, turn, x, y, z)


def pouch(x, y, z, s=1.0, c='#b8322c'):
    """복주머니. 주름 잡힌 비단에 매듭 끈이 달렸다."""
    n = Net(5)
    b, v = LIN(0, 2*pi, 97), LIN(0, 1, 40)
    w = np.interp(v, [0, .06, .30, .52, .70, .77, .86, 1], [.30, .52, .86, .78, .40, .28, .40, .50])
    f = 1+.055*np.sin(b*17)*np.interp(v, [0, .45, .75, 1], [0, .25, 1.5, 2.2])[:, None]
    G = np.stack([w[:, None]*f*np.cos(b), w[:, None]*f*.78*np.sin(b), 1.72*v[:, None]*np.ones_like(b)], -1)
    k = lin(tame(c, .95, .95))*(.86+.22*np.sin(b*17)*np.interp(v, [0, .5, .8, 1], [0, .2, .8, 1])[:, None])[..., None]
    n.grid(G, np.clip(k, 0, 1), 'cloth', flip=True)
    n.tube(np.array([(.31*math.cos(a), .25*math.sin(a), 1.32) for a in LIN(0, 2*pi, 33)]), .045, '#d9a93a', 'cloth', 8, cap=False)
    for q in (-1, 1):
        P = smooth([(q*.10, -.28, 1.30), (q*.42, -.52, 1.16), (q*.60, -.62, .80), (q*.52, -.68, .46)], 7)
        n.tube(P, .034, '#d9a93a', 'cloth', 7)
        n.ball((q*.52, -.68, .44), .07, '#d9a93a', 'cloth', 9)
        for i in range(7):
            a = 2*pi*i/7
            n.rods([(q*.52+.03*math.cos(a), -.68+.03*math.sin(a), .40)], [(q*.52+.09*math.cos(a), -.68+.07*math.sin(a), .10)], .014, '#d9a93a', 'cloth', 4)
    # 앞의 금박 꽃
    for i in range(6):
        a = 2*pi*i/6
        n.ball((.17*math.cos(a), -.685+.02*abs(math.sin(a)), .72+.17*math.sin(a)), (.085, .02, .085), '#dcb65c', 'gold', 10)
    n.ball((0, -.70, .72), (.06, .025, .06), '#dcb65c', 'gold', 10)
    put(n.bake(), x, y, z, 0, s)


def goldstar(x, y, z, s, turn=0.0):
    """금빛 별 조각."""
    n = Net(3)
    P = []
    for i in range(10):
        a = pi/2+turn+pi*i/5
        r = 1 if i % 2 == 0 else .46
        P.append((r*math.cos(a), r*math.sin(a)))
    for sg in (1,):
        for i in range(10):
            a, b = P[i], P[(i+1) % 10]
            V = np.array([(0, 0, .30), (*a, .06), (*b, .06)])
            m = nrm(np.cross(V[1]-V[0], V[2]-V[0]))
            n.raw(V, np.broadcast_to(m, (3, 3)), [[0, 1, 2]], lin('#d9ab45'), 'gold', part=n.p+1 if i == 0 else n.p)
            W = np.array([(*a, .06), (*a, 0), (*b, 0), (*b, .06)])
            m = nrm(np.array((a[0]+b[0], a[1]+b[1], 0)))
            n.raw(W, np.broadcast_to(m, (4, 3)), [[0, 1, 2], [0, 2, 3]], lin('#b98a30'), 'gold', part=n.p)
    ob = n.bake()
    ob.rotation_euler = (.35, 0, 0)
    ob.location, ob.scale = (x, y, z), (s, s, s)


def petals(seed, n_, clear):
    """바닥에 흩날린 종이 꽃가루."""
    r = random.Random(seed)
    n = Net(seed)
    k = 0
    while k < n_:
        x, y = r.uniform(-4.2, 4.2), r.uniform(-4.2, 4.2)
        if clear(x, y):
            a = r.uniform(0, pi)
            n.box((x, y, .24+.02*(k % 3)), (.075, .05, .006), ('#b8402f', '#d9a63c', '#4f8f9a', '#6f9a52', '#c98aa0')[k % 5], 'cloth', .002, rz=a, tilt=r.uniform(-.5, .5))
            k += 1
    n.bake()


def chance():
    """물음표 카드와 복주머니."""
    ground(pave=lambda x, y: np.full(np.shape(x), -9, np.float32), pave_col=PAVE)
    card(-1.35, 1.35, 2.42, .52, -.24, '#8f2a26', '#7d2320', False)
    card(.45, .35, 2.40, .52, .12, '#1f5a68', '#1a4d5a', True)
    pouch(-2.75, -2.55, .18, 1.12)
    goldstar(2.95, -2.35, .24, .62, .2); goldstar(3.85, -3.35, .22, .40, -.3); goldstar(3.75, 2.6, .24, .48, .1); goldstar(-3.95, .1, .22, .38, .4)
    petals(4, 34, lambda x, y: y < -2.2 or abs(x) > 3.2)


def coinface(n, R, h, sym=True, seg=120, flat=False):
    """돋을새김한 동전 앞면(-Y)과 톱니 옆면."""
    def draw(p, W, H):
        p.rectangle([0, 0, W, H], fill='#000000')
        if sym:
            p.text((W*.5, H*.485), '₩', font=ink(H*.72), fill='#ffffff', anchor='mm')
        q = .455*W
        for i in range(60):
            a = 2*pi*i/60
            p.ellipse([W/2+q*math.cos(a)-W*.008, H/2+q*math.sin(a)-W*.008, W/2+q*math.cos(a)+W*.008, H/2+q*math.sin(a)+W*.008], fill='#ffffff')
    M = cv2.GaussianBlur(picture(draw, 1, 1, 360)[..., 0], (0, 0), 1.6)
    q, a = LIN(0, 1, 90), LIN(0, 2*pi, 361)
    u, v = np.outer(q, np.cos(a)), np.outer(q, np.sin(a))
    m = M[np.clip(((1-v)/2*359).round().astype(int), 0, 359), np.clip(((u+1)/2*359).round().astype(int), 0, 359)]
    rim = np.clip((q-.925)/.02, 0, 1)*np.clip((1.0-q)/.012, 0, 1)
    H_ = .085*m+.10*rim[:, None]
    c = lin('#d8a53a')*(.74+.34*np.clip(m*1.2+rim[:, None], 0, 1))[..., None]
    n.grid(np.stack([u*R, -h-H_*R*.42, v*R], -1), np.clip(c, 0, 1), 'gold', flip=False)
    E_ = np.stack([np.stack([R*(1-.006*(np.floor(a*60/pi) % 2))*np.cos(a), np.full(361, y), R*(1-.006*(np.floor(a*60/pi) % 2))*np.sin(a)], 1) for y in (-h, 0, h)])
    k = np.where((np.floor(a*60/pi) % 2 == 0)[None, :, None], lin('#cf9a30'), lin('#8f6a1e'))*np.ones((3, 361, 1))
    n.grid(E_, k, 'gold', part=n.p, flip=True)


def stack(n, x, y, k, r=.62, seed=1):
    """쌓아 놓은 동전."""
    g = random.Random(seed)
    for i in range(k):
        u, v = x+g.uniform(-.05, .05), y+g.uniform(-.05, .05)
        z = .20+.135*i
        n.rods([(u, v, z)], [(u, v, z+.10)], r, '#c9952e', 'gold', 40)
        n.tube(np.array([(u+r*.96*math.cos(a), v+r*.96*math.sin(a), z+.115) for a in LIN(0, 2*pi, 41)]), .022, '#dcae48', 'gold', 6, cap=False)
    n.tube(np.array([(u+r*.62*math.cos(a), v+r*.62*math.sin(a), z+.112) for a in LIN(0, 2*pi, 33)]), .016, '#a87a22', 'gold', 5, cap=False)


def tax():
    """세금 도장이 찍힌 고지서와 커다란 동전."""
    ground(pave=lambda x, y: np.full(np.shape(x), -9, np.float32), pave_col=PAVE)
    n = Net(4)
    coinface(n, 2.35, .20)
    lean(n.bake(), .50, .10, .35, .95, 2.35)
    n = Net(6)
    for x, y, k, r in ((-3.2, -.2, 6, .62), (-2.35, 2.2, 4, .60), (3.35, 1.6, 7, .60), (3.3, -1.2, 4, .62), (2.35, -2.05, 2, .60)):
        stack(n, x, y, k, r, int(x*10) % 7)
    n.bake()

    def bill(p, W, H):
        p.rectangle([0, 0, W, H], fill='#f3ead6')
        p.text((W*.5, H*.13), '세 금', font=ink(H*.13), fill='#3a2c24', anchor='mm')
        for i in range(6):
            p.line([(W*.10, H*(.30+.09*i)), (W*(.90 if i % 2 else .70), H*(.30+.09*i))], fill='#a89a86', width=max(2, W//70))
        p.ellipse([W*.52, H*.62, W*.90, H*.92], outline='#b8322c', width=max(4, W//28))
        p.text((W*.71, H*.77), '도장', font=ink(H*.10), fill='#b8322c', anchor='mm')
    A = picture(bill, 1.0, 1.25)
    n = Net(5)
    U, V = np.meshgrid(LIN(-1, 1, 70), LIN(-1, 1, 90), indexing='ij')
    Z = .38+.05*np.sin(U*2+V*1.6)+.24*np.clip((-V-.62)/.38, 0, 1)**2
    Rz = np.array(((math.cos(.16), -math.sin(.16)), (math.sin(.16), math.cos(.16))))
    XY = np.stack([U*1.12, V*1.40], -1) @ Rz.T
    n.grid(np.stack([XY[..., 0]-.95, XY[..., 1]-2.55, Z], -1), A[np.clip(((1-V)/2*(A.shape[0]-1)).round().astype(int), 0, A.shape[0]-1), np.clip(((U+1)/2*(A.shape[1]-1)).round().astype(int), 0, A.shape[1]-1)], 'plaster', flip=False)
    n.rods([(.95, -3.15, .22)], [(.95, -3.15, .62)], .20, '#8a4a30', 'wood', 20, r2=.17)              # 나무 도장
    n.ball((.95, -3.15, .74), (.20, .20, .17), '#8a4a30', 'wood', 16)
    n.rods([(.95, -3.15, .18)], [(.95, -3.15, .24)], .22, '#b8322c', 'glaze', 20)
    n.bake()
