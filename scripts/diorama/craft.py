"""실제 비율과 재질로 지은 집과 나무. 기와 한 장, 창살 하나, 잎 한 장까지 따로 엮는다.

옛 부품(parts.py, land/home.py)과 이름과 자리, 크기가 같아 그대로 바꿔 끼운다.
"""
from toys import *
from net import Net, shade_, nrm, smooth

LINS = np.linspace
GRAN = ('#b9b2a6', '#a9a297', '#c6bfb2', '#9d968b')              # 화강암
OAK = ('#7b5236', '#6c4830', '#8a5f40')                          # 묵은 나무
RNG = np.random.default_rng


def mixc_(a, b, t):
    return lin(a)*(1-t)+lin(b)*t


def tilecolor(tile):
    """장면이 준 기와 빛을 실제 기와처럼 가라앉힌다."""
    t = lin(tile)
    g = float((t*(.299, .587, .114)).sum())
    grey = lin('#5b6066')*(.70+1.2*min(g, .30))
    s = t.max()-t.min()
    return grey*(.72-min(.30, s*.5))+t*(.28+min(.30, s*.5))*.80


# ------------------------------------------------------------------ 기와지붕
def sweep(n, P, prof, cols, kind='tile', part=None, up=None):
    """길 P를 따라 단면 prof(옆, 위)를 훑는다. cols는 단면 점마다의 색."""
    P = np.asarray(P, np.float32)
    T = nrm(np.gradient(P, axis=0))
    U = np.float32([[0, 0, 1]]) if up is None else np.asarray(up, np.float32)
    X = nrm(np.cross(T, U))
    Z = nrm(np.cross(X, T))
    G = P[:, None]+X[:, None]*np.float32([a for a, _ in prof])[None, :, None]+Z[:, None]*np.float32([b for _, b in prof])[None, :, None]
    c = np.stack([lin(q) for q in cols]) if isinstance(cols[0], (str, tuple)) else np.asarray(cols)
    n.grid(G, np.broadcast_to(c[None], (len(P), len(prof), 3)), kind, part)
    for e, s in ((0, -1), (len(P)-1, 1)):                        # 마구리
        V = np.concatenate([G[e].mean(0, keepdims=True), G[e]])
        i = np.arange(len(prof)-1)
        n.raw(V, np.broadcast_to(T[e]*s, V.shape), np.stack([np.zeros(len(i), int), i+1, i+2], 1), c[len(c)//2], kind, n.p if part is None else part)


def ridgeline(n, P, h=.17, w=.062, tile=None, lime=True, part=None):
    """기와를 켜켜이 쌓은 마루. 켜 사이로 흰 회 줄이 가늘게 보이고, 맨 위에 수키와를 얹는다."""
    d, l = tile*.80, tile*1.12
    m = np.array(lin('#cfcac0')) if lime else tile*1.35
    lay = [(w*1.16, 0, d), (w*1.16, h*.20, d), (w*.98, h*.21, m), (w*.98, h*.27, m), (w*1.10, h*.28, l), (w*1.10, h*.44, d), (w*.96, h*.45, m), (w*.96, h*.50, m), (w*1.05, h*.51, l), (w*1.05, h*.68, d), (w*.80, h*.70, d)]
    arc = [(w*.86*math.cos(a), h*.72+w*.86*math.sin(a), tile*(.95+.25*math.sin(a))) for a in LINS(.1, pi-.1, 7)]
    prof = lay+arc+[(-a, b, c) for a, b, c in lay[::-1]]
    sweep(n, P, [(a, b) for a, b, _ in prof], np.stack([np.clip(c, 0, 1) for *_, c in prof]), 'tile', part)


def tiled_roof(cx, cy, z, lx, ly, h, ridge, lift=.42, tile='#52779c', dark=None, cap='#fff6e6', gap=.50, r=.185, warp=None, dan=None, net=None, gable=True, pitch=.172):
    """팔작지붕. 암키와와 수키와가 줄지어 흐르고, 처마 끝에는 막새가 달리고, 추녀는 버선코처럼 들린다.

    dan이 참이면 절과 궁의 단청, 거짓이면 살림집의 나무 빛. None이면 기와 빛으로 고르지 않고 살림집으로 본다.
    """
    n = net or Net(int(lx*100+ly*37) % 97+1)
    W, D = lx, ly
    lift = lift*.80
    Lg = max(ridge, W-.62*D) if gable else ridge
    Lg = min(Lg, W-.02)
    vg = min(.62, (W-Lg)/D) if gable else 1.0
    t0 = tilecolor(tile)
    prf = lambda v: .46*v+.54*v**1.75
    plan = lambda x, y: lift*np.clip(np.abs(x)/W, 0, 1.05)**3.4*np.clip(np.abs(y)/D, 0, 1.05)**2.2
    rr = n.r

    def face(side):
        """side: 0 앞, 1 뒤, 2 왼쪽, 3 오른쪽"""
        ln, run = (W, D) if side < 2 else (D, W-Lg)
        k = max(2, int(round(2*ln/pitch)))
        p = 2*ln/k
        nx = 9
        u = (np.arange(k*nx+1)/nx)                               # 기와 줄 단위
        a = -ln+u*p
        if side < 2:
            vm = np.where(np.abs(a) <= Lg, 1.0, np.clip(vg*(W-np.abs(a))/max(W-Lg, 1e-3), 0, 1))
        else:
            vm = np.minimum(vg, 1-np.abs(a)/D)
        vm = np.maximum(vm, .004)
        L = math.hypot(run*(1 if side < 2 else 1), h*(1 if side < 2 else prf(vg)))
        m = max(6, int(L/.026))
        t = LINS(0, 1, m)
        V = vm[None]*t[:, None]                                  # 처마에서 마루로
        if side < 2:
            X = np.broadcast_to(a[None], V.shape)
            Y = -D*(1-V)*(1 if side == 0 else -1)
        else:
            Y = np.broadcast_to(a[None], V.shape)
            X = (W-(W-Lg)*V/vg)*(-1 if side == 2 else 1)
        Z = z+h*prf(V)+plan(X, Y)
        f = np.abs((u+.5) % 1-.5)                                # 0이면 수키와 줄의 가운데
        roll = np.sqrt(np.clip(1-(f/.27)**2, 0, 1))
        pan = -.022*np.clip((f-.27)/.23, 0, 1)**1.5
        S = V*L/max(1, 1)
        tl = .200
        sw, sp = (S/tl) % 1, (S/(tl*.52)+.3) % 1
        H = np.where(roll[None] > 0, .050*roll[None]+.012*(1-sw), pan[None]+.008*(1-sp))
        nz = .80
        Z = Z+H*nz
        out = H*.40
        Y = Y-out*(1 if side == 0 else -1 if side == 1 else 0)
        X = X+out*(-1 if side == 2 else 1 if side == 3 else 0)
        row = np.floor(u+.5).astype(int)
        ti = np.floor(S/tl).astype(int)
        q = np.random.default_rng(side*7+5).uniform(.80, 1.18, (k+3, ti.max()+3))
        tone = q[np.broadcast_to(row[None], ti.shape), ti]
        base = np.where(roll[None] > 0, 1.10, .74)
        edge = np.where(roll[None] > 0, 1-.34*(sw < .13), 1-.30*(sp < .16))
        c = np.clip(t0[None, None]*(tone*base*edge)[..., None], 0, 1)
        n.grid(np.stack([X, Y, Z], -1), c, 'tile', flip=side in (1, 2))
        # 막새와 처마널, 서까래 끝
        e = [(-1, 0), (1, 0)][0]
        s1 = -1 if side in (0, 2) else 1
        xs = -ln+p*np.arange(k+1)
        xs = xs[np.abs(xs) <= ln-.03]
        if side < 2:
            E_ = np.stack([xs, np.full(len(xs), s1*D), z+plan(xs, D*np.ones(len(xs)))], 1)
            d = np.float32([0, s1, 0])
        else:
            E_ = np.stack([np.full(len(xs), s1*W), xs, z+plan(W*np.ones(len(xs)), xs)], 1)
            d = np.float32([s1, 0, 0])
        if side != 1:
            n.rods(E_+d*.012+[0, 0, .020], E_+d*.058+[0, 0, .012], .058, np.clip(np.stack([t0*rr.uniform(1.15, 1.45) for _ in xs]), 0, 1), 'tile', 10, part=n.p+1)
            n.p += 1
            n.rods(E_+d*.056+[0, 0, .012], E_+d*.066+[0, 0, .010], .030, np.clip(t0*.62, 0, 1)[None].repeat(len(xs), 0), 'tile', 8, part=n.p)
            G = []
            w = LINS(-.5, .5, 7)
            for x in (xs[:-1]+xs[1:])/2:
                b = np.stack([x+w*p, np.zeros(7), np.zeros(7)], 1)
                up_ = -.012-.0*w
                lo = -.030-.050*np.cos(w*pi)
                for zz in (up_, lo):
                    if side < 2:
                        G.append(np.stack([x+w*p, np.full(7, s1*(D+.030)), z+plan(x+w*p, D*np.ones(7))+zz], 1))
                    else:
                        G.append(np.stack([np.full(7, s1*(W+.030)), x+w*p, z+plan(W*np.ones(7), x+w*p)+zz], 1))
            for i in range(0, len(G), 2):
                n.grid(np.stack(G[i:i+2]), np.clip(t0*1.05, 0, 1), 'tile', part=n.p, flip=side in (3,))
        wd = lin('#7a4a30') if not dan else lin('#7d3427')
        a2 = LINS(-ln, ln, 31)
        for dz, dy, tk in ((-.040, -.030, .045), (-.105, -.075, .030)):
            if side < 2:
                B_ = np.stack([np.stack([a2*(1-.02), np.full(31, s1*(D+dy)), z+plan(a2, D*np.ones(31))+dz+q_], 1) for q_ in (tk, -tk)])
            else:
                B_ = np.stack([np.stack([np.full(31, s1*(W+dy)), a2*(1-.02), z+plan(W*np.ones(31), a2)+dz+q_], 1) for q_ in (tk, -tk)])
            n.grid(B_, wd if dz > -.08 else (lin('#5a9678') if dan else lin('#8a5a3c')), 'wood', flip=side in (3,))
        if side != 1:
            m2 = max(3, int(2*ln*.94/.165))
            v = LINS(-ln*.94, ln*.94, m2)
            if side < 2:
                q0 = np.stack([v*.94, np.full(m2, s1*(D-.42)), z+plan(v, D*np.ones(m2))-.10+.05], 1)
                q1 = np.stack([v, np.full(m2, s1*(D-.085)), z+plan(v, D*np.ones(m2))-.165], 1)
            else:
                q0 = np.stack([np.full(m2, s1*(W-.42)), v*.94, z+plan(W*np.ones(m2), v)-.05], 1)
                q1 = np.stack([np.full(m2, s1*(W-.085)), v, z+plan(W*np.ones(m2), v)-.165], 1)
            n.rods(q0, q1, .036, '#8a5a3c' if not dan else '#8f3a2a', 'wood', 7, part=n.p+1)
            n.p += 1
            n.rods(q1, q1+(q1-q0)/np.linalg.norm(q1-q0, axis=1, keepdims=True)*.010, .037, '#c9a070' if not dan else '#4f9a84', 'wood', 7, part=n.p)
    for s in (0, 1, 2, 3):
        if s < 2 or W-Lg > .10:
            face(s)
    # 합각: 지붕 옆의 세모 벽과 박공널
    if gable and vg < .97:
        v = LINS(vg, .965, 9)
        for q in (-1, 1):
            x = q*(Lg-.09)
            y = D*(1-v)
            zz = z+h*prf(v)-.03
            G = np.stack([np.stack([np.full(9, x), -y, zz], 1), np.stack([np.full(9, x), y, zz], 1)])
            n.grid(G, '#b7ab98' if not dan else '#a8543c', 'plaster', flip=q > 0)
            for w in (-1, 1):
                P = np.stack([np.full(9, q*(Lg-.015)), w*(D*(1-v)+.0), z+h*prf(v)-.055], 1)
                sweep(n, P, [(-.020, -.075), (.020, -.075), (.020, .055), (-.020, .055), (-.020, -.075)], ['#6d4430' if not dan else '#7d3427']*5, 'wood')
    lime = True
    top = z+h
    sag = .10*h
    P = np.stack([LINS(-Lg-.02, Lg+.02, 17), np.zeros(17), top-.035+sag*np.abs(LINS(-1, 1, 17))**2.6], 1)
    hr = .24 if dan else .19
    ridgeline(n, P, hr, .070, t0, lime)
    for q in (-1, 1):
        e = np.array([q*(Lg+.02), 0, top-.035+sag])
        if dan:                                                  # 치미
            C_ = smooth([e+[-q*.05, 0, hr*.55], e+[q*.05, 0, hr*1.05], e+[q*.03, 0, hr*1.75], e+[-q*.09, 0, hr*2.15]], 5)
            n.tube(C_, np.interp(LINS(0, 1, len(C_)), [0, .4, .8, 1], [.085, .095, .060, .018]), np.clip(t0*.90, 0, 1)[None].repeat(len(C_), 0), 'tile', 8, oval=(.62, 1.15))
        else:                                                    # 망와
            n.box(e+[q*.015, 0, hr*.62], (.022, .070, .085), tuple(np.clip(t0*1.25, 0, 1)), 'tile', .01)
        for w in (-1, 1):
            if gable and vg < .97:                               # 내림마루
                v = LINS(.985, vg+.02, 12)
                P = np.stack([np.full(12, q*(Lg-.05)), w*D*(1-v), z+h*prf(v)+.028], 1)
                ridgeline(n, P, .135, .052, t0, lime)
            v = LINS(min(vg, .985), 0, 14)                       # 추녀마루
            x = W-(W-Lg)*v/max(vg, 1e-3)
            y = D*(1-v)
            P = np.stack([q*x, w*y, z+h*prf(v)+plan(x, y)+.030], 1)
            P[-1] += [q*.030, w*.030, .035]
            ridgeline(n, P, .125, .050, t0, lime)
            n.box(P[-1]+[q*.010, w*.010, .085], (.045, .020, .060), tuple(np.clip(t0*1.25, 0, 1)), 'tile', .01, rz=-q*w*pi/4)
    if net is None:
        ob = n.bake()
        ob.matrix_world = Matrix.Translation((cx, cy, 0))
        return ob
    return n


# ------------------------------------------------------------------ 돌 기단과 벽
def ashlar(n, cx, cy, z, w, d, h, seed=1, cols=GRAN, top=True, course=.17):
    """다듬은 돌을 쌓은 기단. 앞과 양옆만 돌을 나누고 뒤는 막는다."""
    r = RNG(seed)
    n.box((cx, cy, z+h/2-.02), (w-.05, d-.05, h/2), cols[1], 'granite')
    k = max(1, int(round((h-(.07 if top else 0))/course)))
    hh = (h-(.07 if top else 0))/k
    C_, H_, T_ = [], [], []
    for j in range(k):
        for side, L in ((0, w), (1, d), (2, d)):
            x = -L
            while x < L-.02:
                q = min(r.uniform(.26, .52), L-x)
                if L-x-q < .14:
                    q = L-x
                m = x+q/2
                zz = z+hh*(j+.5)
                b = r.uniform(-.006, .010)
                if side == 0:
                    C_.append((cx+m, cy-d+.03-b, zz)); H_.append((q/2-.004, .06, hh/2-.004))
                else:
                    s = -1 if side == 1 else 1
                    C_.append((cx+s*(w-.03+b), cy+m, zz)); H_.append((.06, q/2-.004, hh/2-.004))
                T_.append(tuple(np.clip(lin(cols[r.integers(len(cols))])*r.uniform(.90, 1.10), 0, 1)))
                x += q
    n.boxes(C_, H_, T_, 'granite', .014)
    if top:                                                      # 갑석
        m = max(2, int(round(2*w/.62)))
        C_, H_, T_ = [], [], []
        for i in range(m):
            for q in (-1, 1):
                C_.append((cx-w-.03+(2*w+.06)*(i+.5)/m, cy+q*(d-.13), z+h-.035)); H_.append(((w+.03)/m-.003, .17, .036)); T_.append(tuple(np.clip(lin(cols[2])*r.uniform(.92, 1.08), 0, 1)))
        for q in (-1, 1):
            C_.append((cx+q*(w-.13), cy, z+h-.035)); H_.append((.17, d-.30, .035)); T_.append(cols[2])
        n.boxes(C_, H_, T_, 'granite', .012)
        n.box((cx, cy, z+h-.045), (w-.29, d-.29, .035), '#b8a98e', 'soil')


def lattice(n, x, y, z, w, h, frame, paper='#f3e6c8', nx=5, ny=7, th=.020, glow=0.0, kind='wood', style='sal'):
    """띠살문 한 짝. 앞(-Y)을 본다."""
    n.box((x, y+.012, z), (w-.012, .008, h-.012), paper, 'glow' if glow else 'plaster', .002)
    f = .026
    n.boxes([(x-w+f/2, y, z), (x+w-f/2, y, z), (x, y, z-h+f/2), (x, y, z+h-f/2)], [(f/2, .022, h), (f/2, .022, h), (w, .022, f/2), (w, .022, f/2)], [frame], kind, .004, part=n.p+1)
    n.p += 1
    C_, H_ = [], []
    lo = -h+f+.0
    if style == 'sal':                                           # 아래는 머름널, 위는 살
        n.box((x, y+.002, z-h*.70), (w-f, .012, h*.24), frame, kind, .004)
        lo = -h*.44
        n.box((x, y-.002, z+lo), (w-f, .016, .014), frame, kind, .003)
    for i in range(nx):
        C_.append((x-w+f+(2*w-2*f)*(i+1)/(nx+1), y-.002, z+(lo+h-f)/2)); H_.append((.0075, .010, (h-f-lo)/2))
    for i in range(ny):
        v = lo+(h-f-lo)*(i+1)/(ny+1)
        if ny > 5 and i in (2, ny-3) and style == 'sal':
            continue
        C_.append((x, y-.004, z+v)); H_.append((w-f, .010, .0075))
    n.boxes(C_, H_, [frame], kind, .002, part=n.p)


def bracket(n, x, y, z, s=1.0, cols=('#3f8a70', '#a8402c', '#e9dcc0', '#d9963c')):
    """기둥머리의 공포. 짧은 나무를 층층이 넓혀 쌓는다."""
    C_, H_, T_ = [], [], []
    for j, (a, b, c, h) in enumerate(((.075, .070, 0, .030), (.155, .040, 1, .026), (.075, .115, 0, .026), (.215, .040, 1, .026), (.075, .165, 0, .026))):
        zz = z+s*(.030+.056*j)
        C_.append((x, y-(.05*s if j in (2, 4) else 0), zz)); H_.append((a*s, b*s, h*s)); T_.append(cols[c])
        if j in (1, 3):
            for q in (-1, 1):
                C_.append((x+q*(a-.02)*s, y-.012*s, zz+.004*s)); H_.append((.028*s, .046*s, .034*s)); T_.append(cols[2])
    C_.append((x, y-.19*s, z+s*.12)); H_.append((.026*s, .055*s, .022*s)); T_.append(cols[3])
    n.boxes(C_, H_, T_, 'wood', .006, part=n.p+1)
    n.p += 1


def hall(cx, cy, z, w, d, h, n, roof, seed=3, red=True, base=True, open_=False, rail=False, tile='#4d6f92', glow=True, steps=0, sides=True):
    """전각과 기와집. roof=(처마 옆, 처마 앞, 높이, 용마루 반길이, 들림). red면 단청한 절과 궁, 아니면 나무 빛 살림집."""
    r = RNG(seed)
    N = Net(seed)
    z0 = z
    if base:
        ashlar(N, cx, cy, z, w+.40, d+.38, .38, seed)
        for i in range(steps):
            q = min(.80, w*.40)
            N.box((cx, cy-d-.56-.28*i, z+.27-.13*i), (q, .20, .055), GRAN[i % 2*2], 'granite', .014)
            N.box((cx, cy-d-.56-.28*i, z+.13-.13*i), (q-.02, .18, .10), GRAN[1], 'granite', .01)
            for u in (-1, 1):
                N.box((cx+u*(q+.075), cy-d-.56-.28*i, z+.24-.13*i), (.07, .20, .13), GRAN[(i+1) % 4], 'granite', .02)
        z0 = z+.38
    if red:
        post, beam, wall, frame = '#8a3a2b', '#3d7f69', '#d8b98c', '#3f7f6c'
    else:
        post, beam, wall, frame = '#7a5238', '#6e4a32', '#e9e0cf', '#6b4731'
    pr = .082 if h > 1.3 else .068 if h > .9 else .056
    xs = [cx-w+pr+(2*w-2*pr)*i/n for i in range(n+1)]
    yf = cy-d
    if not open_:
        N.box((cx, cy, z0+h/2), (w-pr*.6, d-pr*.6, h/2), wall, 'plaster', .01)
    ps = [(x, yf) for x in xs]+[(cx+q*(w-pr), cy+d) for q in (-1, 1)]+([(x, cy+d) for x in xs[1:-1]] if open_ else [])
    if open_:
        ps += [(cx+q*(w-pr), cy) for q in (-1, 1)]
    A = np.array([(x, y, z0+.05) for x, y in ps])
    N.rods(A, A+[0, 0, h-.05], pr*1.04, post, 'wood', 12, r2=pr*.94)
    N.rods(A-[0, 0, .055], A+[0, 0, .012], pr*1.75, GRAN[2], 'granite', 12, r2=pr*1.35)
    # 도리와 창방
    for q, zz, hh in ((0, z0+h-.045, .062), (1, z0+h-.215, .038)):
        N.box((cx, yf-.006, zz), (w-.01, .052, hh), beam, 'wood', .008)
        for u in (-1, 1):
            N.box((cx+u*(w-pr), cy, zz), (.052, d, hh), beam, 'wood', .008)
            N.box((cx+u*(w-.0), yf-.006, zz), (.055, .040, hh*.9), beam, 'wood', .008)
    if red:                                                      # 단청 무늬와 공포
        C_, H_, T_ = [], [], []
        for i in range(n):
            a, b = xs[i]+pr, xs[i+1]-pr
            for x, q in ((a, 1), (b, -1)):
                for k, c in enumerate(('#c5532f', '#efe3c4', '#3a6aa0', '#efe3c4')):
                    C_.append((x+q*(.030+.036*k), yf-.060, z0+h-.045)); H_.append((.017, .004, .056)); T_.append(c)
            C_.append(((a+b)/2, yf-.060, z0+h-.045)); H_.append((min(.07, (b-a)*.14), .004, .040)); T_.append('#d98a34')
            C_.append(((a+b)/2, yf-.063, z0+h-.045)); H_.append((min(.040, (b-a)*.08), .004, .022)); T_.append('#efe3c4')
        N.boxes(C_, H_, T_, 'wood', .001, part=N.p+1)
        N.p += 1
        k = max(n, int(round(2*w/.44)))
        for i in range(k+1):
            bracket(N, cx-w+pr+(2*w-2*pr)*i/k, yf-.05, z0+h+.01, .78)
        N.box((cx, yf+.02, z0+h+.13), (w, .03, .14), '#c9a06a', 'plaster', .004)
        for u in (-1, 1):
            N.box((cx+u*(w-.02), cy, z0+h+.13), (.03, d, .14), '#c9a06a', 'plaster', .004)
            for i in range(max(2, int(d/.30))):
                N.box((cx+u*(w+.03), cy-d+2*d*(i+.5)/max(2, int(d/.30)), z0+h+.13), (.09, .035, .10), beam, 'wood', .006)
    else:
        N.box((cx, cy, z0+h+.07), (w-.02, d-.02, .10), '#8d6246', 'wood', .01)
    if open_:                                                    # 누마루
        N.box((cx, cy, z0+.03), (w+.10, d+.10, .045), '#8f6444', 'wood', .01)
        k = int((2*w+.2)/.135)
        N.boxes([(cx-w-.1+(2*w+.2)*(i+.5)/k, cy, z0+.082) for i in range(k)], [((w+.1)/k-.004, d+.09, .010)]*k, [tuple(np.clip(lin('#a5774f')*r.uniform(.86, 1.12), 0, 1)) for _ in range(k)], 'wood', .003)
    else:
        for i in range(n):
            a, b = xs[i]+pr, xs[i+1]-pr
            m, hw = (a+b)/2, (b-a)/2
            if hw < .05:
                continue
            H = (h-.25)/2
            zz = z0+.02+H
            leaf = max(1, int(round(hw*2/.30)))
            for k in range(leaf):
                lattice(N, a+(b-a)*(k+.5)/leaf, yf-.012, zz, hw/leaf-.004, H, frame, '#f6e2b4' if glow else '#efe6d2', 3 if hw/leaf < .16 else 5, 7 if H > .35 else 5, glow=.0)
        if sides:
            for q in (-1, 1):
                x = cx+q*(w-pr*.45)
                N.box((x, cy, z0+h*.50), (.02, d*.34, h*.24), frame, 'wood', .006)
                N.box((x+q*.012, cy, z0+h*.50), (.016, d*.34-.03, h*.24-.03), '#f3e6c8', 'plaster', .002)
                for u in (-.5, 0, .5):
                    N.box((x+q*.026, cy+u*d*.5, z0+h*.5), (.006, .008, h*.24), frame, 'wood', .001)
                N.box((x, cy, z0+h*.22), (.012, d-pr, .022), beam, 'wood', .004)
    if rail:                                                     # 계자난간
        y = yf-.42
        N.box((cx, yf-.20, z0+.035), (w+.14, .25, .045), '#8f6444', 'wood', .01)
        N.rods([(cx-w-.12, y, z0+.42), (cx-w-.12, y, z0+.30)], [(cx+w+.12, y, z0+.42), (cx+w+.12, y, z0+.30)], [.028, .016], post, 'wood', 8)
        k = max(4, int(2*w/.26))
        x = cx-w-.10+(2*w+.20)*np.arange(k+1)/k
        N.rods(np.stack([x, np.full(k+1, y+.03), np.full(k+1, z0+.05)], 1), np.stack([x, np.full(k+1, y), np.full(k+1, z0+.40)], 1), .022, post, 'wood', 6)
        N.box((cx, y+.03, z0+.17), (w+.10, .010, .070), frame, 'wood', .003)
    N.bake()
    ox, oy, rh, ridge, lf = roof
    tiled_roof(cx, cy+.02, z0+h+.26 if red else z0+h+.17, w+ox, d+oy, rh, ridge, lf, tile, dan=red)
    return z0


def pavilion(x, y, z, s=1.0, sides=6, tile='#4d6f92', tiers=1):
    """모임지붕 정자. tiers가 많으면 누각탑."""
    n = Net(4)
    ang = [pi/2+2*pi*k/sides+pi/sides for k in range(sides)]
    n.rods([(0, 0, 0)], [(0, 0, .16)], 1.16, GRAN[1], 'granite', sides if sides > 4 else 16)
    n.rods([(0, 0, .15)], [(0, 0, .24)], 1.06, GRAN[2], 'granite', 24)
    zz, R = .24, 1.0
    t0 = tilecolor(tile)
    for t in range(tiers):
        H = 1.12 if t == 0 else .76
        P = np.array([(R*.80*math.cos(a), R*.80*math.sin(a), zz) for a in ang])
        n.rods(P, P+[0, 0, H], .062, '#8a3a2b', 'wood', 10)
        n.rods(P-[0, 0, .03], P+[0, 0, .03], .10, GRAN[2], 'granite', 10)
        n.rods([(0, 0, zz+.02)], [(0, 0, zz+.07)], R*.78, '#95694a', 'wood', 24)
        for a, b in zip(P, np.roll(P, -1, 0)):
            m, L, q = (a+b)/2, np.linalg.norm(b-a)/2, math.atan2(*(b-a)[1::-1])
            for u, hh, c in ((H-.05, .055, '#3d7f69'), (H-.18, .026, '#a8402c')):
                n.box(m+[0, 0, u], (L, .035, hh), c, 'wood', .006, rz=q)
            if m[1] > -.5*R or tiers > 1:
                n.rods([a+[0, 0, .34], a+[0, 0, .24]], [b+[0, 0, .34], b+[0, 0, .24]], [.024, .014], '#8a3a2b', 'wood', 6)
                k = 5
                n.rods([a+(b-a)*i/k+[0, 0, .06] for i in range(1, k)], [a+(b-a)*i/k+[0, 0, .34] for i in range(1, k)], .013, '#8a3a2b', 'wood', 5)
        if tiers > 1:
            n.rods([(0, 0, zz)], [(0, 0, zz+H)], R*.56, '#e8d8b4', 'plaster', 18)
        for a in P:
            bracket(n, a[0], a[1], zz+H, .55)
        zz += H+.12
        cap = 1.34*R
        rh = .95 if t == tiers-1 else .52
        fin = .05 if t == tiers-1 else .40
        prf = lambda v: .42*v+.58*v**1.8
        for k in range(sides):                                   # 면마다 기와를 곧게 내린다
            a, b = ang[k], ang[(k+1) % sides]
            if b < a:
                b += 2*pi
            m = (a+b)/2
            dn, tn = np.array([math.cos(m), math.sin(m)]), np.array([-math.sin(m), math.cos(m)])
            half = cap*math.sin((b-a)/2)
            ap = cap*math.cos((b-a)/2)
            p = .172/s**.5
            c = max(2, int(round(2*half/p)))
            p = 2*half/c
            u = np.arange(c*7+1)/7
            q = -half+u*p
            vm = np.clip((1-np.abs(q)/half), .004, 1)*(1-fin) if fin < .2 else np.minimum(np.clip(1-np.abs(q)/half, .004, 1), 1-fin)
            L = math.hypot(ap, rh)
            tt = LINS(0, 1, max(8, int(L/.034)))
            V = vm[None]*tt[:, None]
            f = np.abs((u+.5) % 1-.5)
            roll = np.sqrt(np.clip(1-(f/.27)**2, 0, 1))
            S = V*L
            sw = (S/.20) % 1
            HH = np.where(roll[None] > 0, .046*roll[None]+.010*(1-sw), -.018*np.clip((f[None]-.27)/.23, 0, 1))
            lf = .20*cap*np.clip(np.abs(q)/half, 0, 1)[None]**3*(1-V)**2*np.ones_like(V)
            X = q[None]*np.ones_like(V)
            Y = ap*(1-V)+HH*.4
            G = np.stack([dn[0]*Y+tn[0]*X, dn[1]*Y+tn[1]*X, zz+rh*prf(V)+lf+HH*.85], -1)
            tone = RNG(k+t*7).uniform(.82, 1.16, (c+3, 40))[np.broadcast_to(np.floor(u+.5).astype(int)[None], V.shape), np.floor(S/.20).astype(int)]
            n.grid(G, np.clip(t0[None, None]*(tone*np.where(roll[None] > 0, 1.1, .74)*(1-.32*(sw < .13)))[..., None], 0, 1), 'tile', flip=True)
            e = LINS(-half, half, 17)
            le = .20*cap*(np.abs(e)/half)**3
            n.grid(np.stack([np.stack([dn[0]*(ap-.02)+tn[0]*e, dn[1]*(ap-.02)+tn[1]*e, zz+le+w_], 1) for w_ in (.02, -.075)]), '#7d3427', 'wood', flip=True)
            xs = -half+p*np.arange(c+1)
            E_ = np.stack([dn[0]*ap+tn[0]*xs, dn[1]*ap+tn[1]*xs, zz+.20*cap*(np.abs(xs)/half)**3+.018], 1)
            dd = np.array([dn[0], dn[1], 0])
            n.rods(E_+dd*.01, E_+dd*.05, .052, np.clip(t0*1.3, 0, 1)[None].repeat(len(xs), 0), 'tile', 8, part=n.p+1)
            n.p += 1
        for a in ang:
            v = LINS(1-fin, 0, 12)
            P = np.stack([cap*(1-v)*math.cos(a), cap*(1-v)*math.sin(a), zz+rh*prf(v)+.20*cap*(1-v)**5+.025], 1)
            ridgeline(n, P, .115, .046, t0)
        zz += rh*prf(1-fin)-(0 if t == tiers-1 else .06)
        R *= .84
    n.rods([(0, 0, zz-.04)], [(0, 0, zz+.10)], .11, np.clip(t0*1.1, 0, 1)[None], 'tile', 12, r2=.07)
    n.ball((0, 0, zz+.20), (.095, .095, .12), '#b08a48', 'bronze')
    put(n.bake(), x, y, z, 0, s)


def choga(cx, cy, z, w=1.5, d=.95, h=1.0, s=1.0, rz=0.0, seed=3, stone=True):
    """초가집. 짚을 겹겹이 이고 새끼로 얽었다. 흙벽에 나무 기둥, 마루와 아궁이가 있다."""
    n = Net(seed)
    r = RNG(seed)
    if stone:
        ashlar(n, 0, 0, 0, w+.26, d+.30, .17, seed, ('#a8977f', '#998a74', '#b7a68c', '#8c7d69'), False, .17)
        n.box((0, 0, .165), (w+.24, d+.28, .012), '#b49a78', 'soil')
    b = .17
    n.box((0, 0, b+h/2), (w-.03, d-.03, h/2), '#cda878', 'plaster', .02)
    k = 4
    xs = LINS(-w+.05, w-.05, k)
    P = np.array([(x, -d, b) for x in xs]+[(q*(w-.05), d, b) for q in (-1, 1)])
    n.rods(P, P+[0, 0, h], .055, '#7a5236', 'wood', 9)
    for zz in (h-.03, h*.30):
        n.box((0, -d+.005, b+zz), (w, .035, .030), '#6e4a32', 'wood', .006)
        for q in (-1, 1):
            n.box((q*(w-.03), 0, b+zz), (.035, d, .030), '#6e4a32', 'wood', .006)
    n.box((xs[1]+(xs[2]-xs[1])/2, -d-.17, b+.13), ((xs[2]-xs[1])/2+.05, .18, .035), '#8f6444', 'wood', .008)
    for i, hw in enumerate(((xs[1]-xs[0])/2, (xs[2]-xs[1])/2, (xs[3]-xs[2])/2)):
        x = (xs[i]+xs[i+1])/2
        if i == 1:
            for q in (-1, 1):
                lattice(n, x+q*hw*.44, -d-.012, b+h*.56, hw*.42, h*.38, '#6b4731', '#efe2c4', 3, 6, style='all')
        else:
            lattice(n, x, -d-.012, b+h*.58, hw*.48, h*.22, '#6b4731', '#efe2c4', 3, 4, style='all')
    zt = b+h
    lx, ly = w+.50, d+.52
    U, V = np.meshgrid(LINS(0, 1, 46), LINS(0, 2*pi, 150), indexing='ij')
    R0 = np.sin(U*pi/2)**.80
    ex = .62
    cu, su = np.cos(V), np.sin(V)
    X = lx*R0*np.sign(cu)*np.abs(cu)**ex
    Y = ly*R0*np.sign(su)*np.abs(su)**ex
    H = .88*(1-U**2.3)
    ridge_ = np.clip(1-(np.abs(X)/(lx*.74))**4, 0, 1)
    Z = zt+.05+H*(.55+.45*ridge_)
    lay = (U*7.5) % 1                                            # 겹겹이 인 짚 켜
    st = r.uniform(size=150)
    Z = Z+.035*(1-lay)*(U > .1)+.018*(st[None]-.5)-.03*(U > .97)
    c = lin('#b8955a')[None, None]*(.80+.35*r.uniform(size=U.shape)+.10*(lay < .15)-.22*(lay > .88))[..., None]
    n.grid(np.stack([X, Y, Z], -1), np.clip(c, 0, 1), 'straw', flip=False)
    rim = np.stack([np.stack([X[-1]*q, Y[-1]*q, Z[-1]+dz], 1) for q, dz in ((1, 0), (1.0, -.10), (.86, -.15))])
    n.grid(rim, np.clip(lin('#9a7a46')*(.8+.4*r.uniform(size=(3, 150, 1))), 0, 1), 'straw')
    P = np.stack([LINS(-lx*.66, lx*.66, 13), np.zeros(13), zt+.93-.05*np.abs(LINS(-1, 1, 13))**3], 1)
    n.tube(P, .085, '#a07c44', 'straw', 8, bark=.06)              # 용마름
    for t in LINS(-.62, .62, 6):                                 # 새끼줄
        v = LINS(-1, 1, 23)
        x = np.full(23, t*lx)
        u_ = np.clip(np.sqrt((x/lx)**2+(v*.96)**2*(1-(t*.9)**2)), 0, 1)
        yy = v*ly*math.sqrt(max(.1, 1-abs(t)**3.2))
        rr = np.clip((np.abs(x/lx)**(1/ex*1.0)*0+np.abs(yy/ly)), 0, 1)
        zz = np.interp(np.hypot(np.abs(x/lx)**1.6, np.abs(yy/ly)**1.6)**(1/1.6), R0[:, 0], (zt+.05+.88*(1-LINS(0, 1, 46)**2.3)*(.55+.45*np.clip(1-(abs(t)/.74)**4, 0, 1))))
        n.tube(np.stack([x, yy, zz+.045], 1), .014, '#8a6a3a', 'straw', 5, cap=False)
    put(n.bake(), cx, cy, z, rz, s)


# ------------------------------------------------------------------ 돌탑과 석등
def pagoda(x, y, z, n=3, r=1.2, h=1.0, c=('#d6c8b4', '#c2b29d', '#e4d8c6'), taper=.80, base=1.0, tip=True):
    """돌탑. 얇은 지붕돌이 네 귀를 살짝 들고, 받침이 층층이 좁아진다."""
    N = Net(n+3)
    c = [tuple(np.clip(lin(q)*.86, 0, 1)) for q in c]
    zz = 0
    box = lambda k, a, b, t: N.box((0, 0, zz+b), (a, a, b), t, 'granite', .014)
    box(0, r*1.32*base, .055, c[1]); zz += .11
    for k, q in ((1.12*base, .30 if base > .9 else .20),)+(((.92, .34),) if base > .9 else ()):
        box(0, r*k*.94, q/2, c[0])
        for u in (-1, 1):                                        # 모서리 기둥과 가운데 기둥
            for v in (-1, 1):
                N.box((u*r*k*.90, v*r*k*.90, zz+q/2), (r*.075, r*.075, q/2), c[2], 'granite', .008)
        N.box((0, -r*k*.93, zz+q/2), (r*.055, r*.03, q/2), c[2], 'granite', .006)
        N.box((-r*k*.93, 0, zz+q/2), (r*.03, r*.055, q/2), c[2], 'granite', .006)
        zz += q
        box(0, r*k*1.10, .040, c[2]); zz += .080
    q = r
    for k in range(n):
        H = h*(.60 if k else .92)*taper**(k*.5)*.92
        box(0, q*.56, H/2, c[0])
        for u in (-1, 1):
            for v in (-1, 1):
                N.box((u*q*.53, v*q*.53, zz+H/2), (q*.060, q*.060, H/2), c[2], 'granite', .008)
        zz += H
        for j in range(3 if q*.05 > .02 else 2):                 # 층급받침
            box(0, q*(.64+.085*j), .020, c[1] if j % 2 else c[0]); zz += .040
        m = 13
        a = LINS(-1, 1, m)
        A, B_ = np.meshgrid(a, a, indexing='ij')
        e = np.maximum(np.abs(A), np.abs(B_))
        lf = .13*q*(np.abs(A)*np.abs(B_))**2.6
        top = zz+.075+.20*q**.5*(1-e)**1.35*1.25+lf
        top = np.where(e < .50, np.maximum(top, zz+.075+.20*q**.5*.5**1.35*1.25), top)
        G = np.stack([A*q, B_*q, top], -1)
        N.grid(G, c[2], 'granite', flip=False)
        i_ = N.p
        for s_, ax in ((-1, 0), (1, 0), (-1, 1), (1, 1)):
            L = .13*q*np.abs(a)**2.6
            t_ = np.stack([a*q, np.full(m, s_*q)], 1)
            t_ = t_ if ax else t_[:, ::-1]
            N.grid(np.stack([np.concatenate([t_, (zz+w+L)[:, None]], 1) for w in (.075, 0.0)]), c[0], 'granite', part=i_, flip=(s_ > 0) == bool(ax) if True else False)
        N.box((0, 0, zz+.01), (q*.97, q*.97, .012), c[1], 'granite', .002)
        zz += .075+.20*q**.5*.5**1.35*1.25-.012
        q *= taper
    if tip:                                                      # 상륜부
        box(0, q*.34, .055, c[1]); zz += .10
        N.rods([(0, 0, zz)], [(0, 0, zz+.075)], q*.16, c[0], 'granite', 12, r2=q*.30)
        zz += .075
        for j in range(4):
            N.rods([(0, 0, zz)], [(0, 0, zz+.035)], q*(.22-.03*j), c[2] if j % 2 else c[0], 'granite', 14)
            zz += .055
        N.rods([(0, 0, zz-.05)], [(0, 0, zz+.10)], .022, c[1], 'granite', 8)
        N.ball((0, 0, zz+.11), (.05, .05, .065), c[2], 'granite')
    put(N.bake(), x, y, z)
    return z+zz


def lantern(x, y, z, s=1.0):
    """팔각 석등. 연꽃 받침 위 긴 기둥, 불 켠 화사석, 귀가 들린 지붕돌."""
    n = Net(6)
    c = ('#c2b8a8', '#b0a696', '#d2c9ba')
    oct_ = lambda z0, z1, a, b, t: n.rods([(0, 0, z0)], [(0, 0, z1)], a, t, 'granite', 8, r2=b)
    n.box((0, 0, .035), (.33, .33, .040), c[1], 'granite', .012)
    oct_(.07, .13, .30, .29, c[0])
    for k, (z0, up) in enumerate(((.17, 1), (.66, -1))):          # 연꽃잎 새긴 받침
        oct_(z0-.05, z0+.05, .20 if up > 0 else .10, .10 if up > 0 else .24, c[1])
        a = LINS(0, 2*pi, 9)[:-1]+pi/8
        for t in a:
            n.ball((.19*math.cos(t), .19*math.sin(t), z0), (.075, .075, .055), c[2], 'granite', 8, part=n.p+1 if t == a[0] else n.p)
    oct_(.20, .64, .092, .082, c[0])
    oct_(.71, .76, .27, .28, c[2])
    oct_(.76, 1.06, .185, .185, '#ffcf6a')
    a = LINS(0, 2*pi, 9)[:-1]+pi/8
    for i, t in enumerate(a):                                    # 창이 난 화사석
        n.box((.185*math.cos(t), .185*math.sin(t), .91), (.030, .034, .155), c[0], 'granite', .006, rz=t)
        n.box((.176*math.cos(t+pi/8), .176*math.sin(t+pi/8), .795), (.020, .075, .035), c[0], 'granite', .004, rz=t+pi/8)
        n.box((.176*math.cos(t+pi/8), .176*math.sin(t+pi/8), 1.03), (.020, .075, .030), c[0], 'granite', .004, rz=t+pi/8)
    oct_(1.06, 1.11, .36, .40, c[1])
    m, k = 9, 97
    T, U = np.meshgrid(LINS(0, 1, m), LINS(0, 2*pi, k), indexing='ij')
    f = np.abs(((U-pi/8)/(pi/4)+.5) % 1-.5)*2                    # 0 귀, 1 면의 가운데
    R_ = (.43*np.cos(pi/8)/np.cos((f-1)*pi/8*-1))*(1-T)+.06*T
    Z = 1.11+.20*T**1.6+.055*(1-f)**2.2*(1-T)**2
    n.grid(np.stack([R_*np.cos(U), R_*np.sin(U), Z], -1), c[2], 'granite')
    oct_(1.30, 1.34, .085, .10, c[0])
    n.ball((0, 0, 1.41), (.062, .062, .080), c[2], 'granite')
    ob = n.bake()
    put(ob, x, y, z, 0, s)


# ------------------------------------------------------------------ 나무
BARK = ('#5e4636', '#6d5240')
PINE_ = ('#2f5a34', '#3c6d3d', '#4b7f47', '#274d30')


def tone_(cols, k, r, dark=.0):
    """잎마다 조금씩 다른 색."""
    c = np.stack([lin(q) for q in cols])
    t = c[r.integers(len(c), size=k)]
    return t*r.uniform(.72, 1.26, (k, 1))*(1-dark)


def ripe(cols, sat=.86, val=.80):
    """장면이 준 화사한 잎 빛을 실제 잎 빛으로 가라앉힌다."""
    o = []
    for q in cols:
        c = lin(q)
        g = float((c*(.299, .587, .114)).sum())
        o.append(tuple(np.clip((g+(c-g)*sat)*val, 0, 1)))
    return o


def crown(n, blobs, cols, size=.075, dens=150, seed=1, core=.80, kind='leaf', soft=.62, under=True, wide=.55, droop=0.0):
    """잎 뭉치. blobs는 (x, y, z, rx, ry, rz). 속은 짙은 덩이로 채우고 겉을 잎으로 덮는다."""
    r = n.r
    B = np.array(blobs, np.float32)
    dark = np.clip(np.stack([lin(q) for q in cols]).mean(0)*.42, 0, 1)
    pt = n.p+1
    n.p += 1
    mid = B[:, :3].mean(0)
    for b in B:
        n.ball(b[:3], b[3:]*core, tuple(dark), kind, 12, part=pt)
    for b in B:
        k = int(dens*(b[3]*b[4]+b[4]*b[5]+b[3]*b[5])/size**2*.0062*3)
        d = nrm(r.normal(size=(k, 3)))
        d = d[(d[:, 1] < .55) & (d[:, 2] > (-.75 if under else -.2))]
        k = len(d)
        q = b[3:]*r.uniform(.84, 1.10, (k, 1))
        P = b[:3]+d*q
        inside_ = np.zeros(k, bool)
        for e in B:
            if e is not b:
                inside_ |= (((P-e[:3])/(e[3:]*.86))**2).sum(1) < 1
        P, d = P[~inside_], d[~inside_]
        if not len(P):
            continue
        o = nrm(d/b[3:]*b[3:].mean()+nrm(P-mid)*.45)
        c = tone_(cols, len(P), r)*(.62+.46*np.clip(d[:, 2:3]*.7+.45, 0, 1))
        n.leaves(P, o, size, np.clip(c, 0, 1), kind, pt, soft, wide=wide, droop=droop)


def limb(n, P, r0, r1, c=BARK[0], seg=9, bark=.07, k=5):
    C_ = smooth(P, k)
    n.tube(C_, np.interp(LINS(0, 1, len(C_)), [0, .12, 1], [r0*1.18, r0, r1]), c, 'wood', seg, bark=bark)
    return C_


def roots(n, r0, c, k=5, z=0):
    for a in LINS(0, 2*pi, k+1)[:-1]+n.r.uniform(-.2, .2, k):
        n.tube(np.array([(0, 0, z+r0*1.3), (r0*1.2*math.cos(a), r0*1.0*math.sin(a), z+r0*.35), (r0*2.3*math.cos(a), r0*2.0*math.sin(a), z-.03)]), [r0*.55, r0*.45, r0*.16], c, 'wood', 6)


def oldpine(x, y, z, h=5.2, seed=2, side=1):
    """용틀임하는 소나무. 위로 갈수록 붉은 줄기에 바늘잎 구름이 층층이 걸린다."""
    n = Net(seed)
    k, q, r = h/5.2, side, n.r
    j = lambda a=.10: float(r.uniform(-a, a))
    T = [(0, 0, -.1), (-.26+j(), .02, .95), (.22+j(), -.02, 1.95), (-.14+j(), .02, 2.95), (.34+j(), 0, 3.85), (.26, 0, 4.45)]
    C_ = smooth([(q*a*k, b*k, c*k) for a, b, c in T], 7)
    t = LINS(0, 1, len(C_))[:, None]
    n.tube(C_, np.interp(t[:, 0], [0, .06, .5, 1], [.27*k, .20*k, .135*k, .055*k]), np.clip(lin('#5a4334')*(1-t)+lin('#a2603c')*t, 0, 1), 'wood', 10, bark=.08)
    roots(n, .17*k, '#5a4334')
    tips = [((-.05, 0, 1.75), (-1.02+j(), -.18, 2.30), .74), ((.10, 0, 2.55), (1.08+j(), -.22, 3.05), .76), ((-.08, 0, 3.15), (-.92+j(), .06, 3.85), .68), ((.0, .1, 2.2), (.35, .62, 2.75), .60)]
    B_ = []
    for a, b, R_ in tips:
        a, b = np.array(a)*[q, 1, 1]*k, np.array(b)*[q, 1, 1]*k
        n.tube(smooth([a, (a+b)/2+[0, 0, -.06*k], b], 5), LINS(.085*k, .030*k, 11), '#93583a', 'wood', 7, bark=.06)
        B_.append((*b, R_*k))
    B_.append((q*.30*k, 0, 4.62*k, .88*k))
    pads_(n, B_, k)
    put(n.bake(), x, y, z)


def pads_(n, B_, k, cols=PINE_, flat=.34, dens=1.0):
    """바늘잎 구름. 납작한 가지 끝마다 바늘 다발이 위로 부챗살처럼 선다."""
    r = n.r
    pt = n.p+1
    n.p += 1
    for a, b, c, R_ in B_:
        subs = [(a, b, c, R_*.62)]+[(a+R_*.62*math.cos(t)*r.uniform(.8, 1.1), b+R_*.52*math.sin(t)*r.uniform(.8, 1.1), c+r.uniform(-.07, .05)*k-.03*k, R_*r.uniform(.36, .50)) for t in LINS(0, 2*pi, 8)[:-1]+r.uniform(0, 1)]
        for u, v, w, s in subs:
            n.ball((u, v, w-.02*k), (s*.90, s*.80, s*flat), '#1f3d26', 'leaf', 10, part=pt)
            m = max(10, int(150*dens*(s/.4)**1.6))
            d = nrm(r.normal(size=(m, 3))*[1, 1, .8]+[0, 0, .45])
            d = d[d[:, 2] > -.25]
            m = len(d)
            P = np.array((u, v, w))+d*[s*.96, s*.86, s*flat*1.05]
            L = .125*k**.5*r.uniform(.75, 1.2, m)
            for f in range(5):                                   # 바늘 다발
                e = nrm(d*.55+[0, 0, .55]+r.normal(size=(m, 3))*.62)
                w_ = nrm(np.cross(e, [0, -.6, .8]))*(.0125*k**.3)
                V = np.stack([P-w_, P+w_, P+e*L[:, None]], 1)
                N_ = nrm(d*.75+[0, -.1, .55])[:, None].repeat(3, 1)
                g = np.stack([lin(q) for q in cols])[r.integers(len(cols), size=m)]*r.uniform(.8, 1.25, (m, 1))
                c3 = np.stack([g*.55, g*.55, g*1.25+[.010, .018, .004]], 1)
                i = np.arange(m)[:, None]*3
                n.raw(V, N_, np.concatenate([i+[[0, 1, 2]], i+[[0, 2, 1]]]), np.clip(c3, 0, 1).reshape(-1, 3), 'leaf', pt)


def pine(x, y, z, h=1.7, seed=1, lean=.25):
    """작은 소나무."""
    oldpine(x, y, z, h*1.02, seed+2, 1 if lean > 0 else -1)


def conifer(pts, seed=1, cols=('#4f7f3c', '#629247', '#406b34'), trunk='#7d4c36', slim=.20, bare=.15, tiers=9, needle=.082):
    """바늘잎나무(메타세쿼이아, 전나무, 편백). 층층이 처진 가지가 뾰족한 원뿔을 이룬다. pts: (x, y, z, 키)"""
    q = ripe(cols, .92, .92)
    dark = tuple(np.stack(q).mean(0)*.34)
    for i, (x, y, z, h) in enumerate(pts):
        n = Net(seed*7+i)
        r = n.r
        limb(n, [(x, y, z-.06), (x+.01*h, y, z+h*.5), (x, y, z+h*.97)], .040*h, .006*h, trunk, 10, .10)
        for a in LINS(0, 2*pi, 6)[:-1]:                          # 밑동의 뿌리 턱
            n.tube(np.array([(x, y, z+.10*h), (x+.055*h*math.cos(a), y+.05*h*math.sin(a), z+.03*h), (x+.085*h*math.cos(a), y+.075*h*math.sin(a), z-.03)]), [.022*h, .020*h, .008*h], trunk, 'wood', 6)
        R_ = slim*h*r.uniform(.93, 1.07)
        pt = n.p+1
        n.p += 1
        lv = lambda t: z+h*(bare+(1-bare)*t)
        for j in range(tiers):
            t = j/tiers
            w = R_*(1-t)**.88+.012*h
            n.rods([(x, y, lv(t)-.02*h)], [(x, y, min(z+h, lv((j+1.5)/tiers)))], w*.74, dark, 'leaf', 12, part=pt, r2=w*.16)
        m = int(3000*(h/3)**1.15)
        t, a = 1-np.sqrt(1-r.random(m)), r.uniform(0, 2*pi, m)
        f = (t*tiers) % 1
        j = np.floor(t*tiers)
        lump = np.abs(np.cos(a*3.5+j*1.9+i))                     # 가지마다 불룩하게
        w = (R_*(1-t)**.88+.012*h)*(1.10-.46*f)*(.78+.26*lump)*r.uniform(.90, 1.08, m)
        P = np.stack([x+w*np.cos(a), y+w*.94*np.sin(a), lv(t)-.30*w*(1-f)*lump], 1)
        o = np.stack([np.cos(a), np.sin(a)*.94, .18+.55*f], 1)
        k = o[:, 1] < .55
        c = tone_([v for v in q], m, r)*(1.22-.62*f)[:, None]*(.80+.28*lump)[:, None]
        n.leaves(P[k], o[k], needle*(h/3)**.4*(1.10-.35*t[k]), np.clip(c[k], 0, 1), 'leaf', pt, .52, up=.15, wide=.30, droop=.75)
        n.bake(glaze('leaf', .55, .2, .1, bump=.2))


def pines(pts, seed=1):
    """작은 소나무 여럿. pts: (x, y, z, 키)"""
    for i, (x, y, z, h) in enumerate(pts):
        n = Net(seed+i)
        k, q, r = h/2.0, 1 if i % 2 else -1, n.r
        C_ = smooth([(0, 0, -.08*k), (q*.14*k, 0, .6*k), (-q*.09*k, 0, 1.15*k), (q*.09*k, 0, 1.7*k)], 6)
        t = LINS(0, 1, len(C_))[:, None]
        n.tube(C_, np.interp(t[:, 0], [0, .08, 1], [.13*k, .095*k, .035*k]), np.clip(lin('#5a4334')*(1-t)+lin('#a2603c')*t, 0, 1), 'wood', 8, bark=.08)
        pads_(n, [(a*k, b*k, c*k, R_*k) for a, b, c, R_ in ((-.40*q, -.05, 1.00, .42), (.40*q, -.05, 1.34, .42), (-.10*q, .28, 1.2, .34), (.06*q, 0, 1.82, .48))], k, dens=.8)
        put(n.bake(), x, y, z)


def tree(x, y, z, h=2.6, cols=('#5f9a48', '#6fae52', '#4d8840'), seed=1, wide=1.0):
    """잎이 무성한 활엽수."""
    n = Net(seed)
    k, r = h/3.0, n.r
    limb(n, [(0, 0, -.1*k), (-.05*k, 0, .55*k), (.05*k, .02, 1.1*k), (0, .02, 1.75*k)], .145*k, .06*k)
    roots(n, .125*k, BARK[0], 5)
    for q in (-1, 1):
        limb(n, [(0, 0, .85*k), (q*.32*k*wide, -.03, 1.25*k), (q*.62*k*wide, -.04, 1.62*k)], .075*k, .03*k, k=4)
    limb(n, [(0, 0, 1.0*k), (.1*k, -.2*k, 1.4*k), (.08*k, -.34*k, 1.75*k)], .06*k, .025*k, k=4)
    j = lambda a=.07: float(r.uniform(-a, a))
    B_ = [(0, .10, 2.08, .74), (-.74, 0, 1.76, .54), (.74, 0, 1.82, .56), (-.40, -.16, 2.42, .52), (.42, -.10, 2.48, .54), (.02, -.44, 1.92, .50), (-.52, -.34, 2.02, .40), (.55, -.36, 2.10, .42), (.02, .0, 2.74, .46)]
    crown(n, [((a+j())*wide*k, (b+j())*k, (c+j())*k, e*wide**.5*k*1.0, e*.92*k, e*.84*k) for a, b, c, e in B_], ripe(cols), .062*k**.45, 150, seed)
    put(n.bake(), x, y, z)


def roundtree(x, y, z, h=1.4, seed=1, c=('#6cc06a', '#7fd07a', '#58ad5c')):
    """둥글게 다듬은 정원수."""
    n = Net(seed)
    limb(n, [(0, 0, -.05), (.01, 0, h*.25), (0, 0, h*.5)], h*.055, h*.045, k=3)
    crown(n, [(0, 0, h*.66, h*.34, h*.33, h*.34)]+[(h*.16*math.cos(a), h*.15*math.sin(a), h*(.62+.10*(i % 2)), h*.22, h*.21, h*.21) for i, a in enumerate(LINS(0, 2*pi, 7)[:-1])], ripe(c), .05, 170, seed)
    put(n.bake(), x, y, z)


def grove(pts, cols=('#5f9a48', '#6fae52', '#4d8840'), seed=1, trunk='#9a5f42'):
    """멀리 선 작은 나무 여럿. pts: (x, y, z, 크기)"""
    for i, (x, y, z, s) in enumerate(pts):
        c = cols[i % len(cols)] if isinstance(cols[0], tuple) and isinstance(cols[0][0], str) else cols
        n = Net(seed+i*3)
        r = n.r
        limb(n, [(0, 0, -.1), (r.uniform(-.05, .05)*s, 0, .4*s), (0, 0, .85*s)], .068*s, .04*s, k=4)
        B_ = [(0, 0, 1.10*s, .46*s, .43*s, .46*s)]+[(.30*s*math.cos(a), .28*s*math.sin(a), (1.0+.16*(m % 3))*s, .27*s, .26*s, .25*s) for m, a in enumerate(LINS(0, 2*pi, 8)[:-1]+r.uniform(0, 1))]
        crown(n, B_, ripe(c), .055*s**.35, 140, seed+i)
        put(n.bake(), x, y, z)


def cherry(x, y, z, h=3.0, seed=2, cols=('#ffb0c8', '#ffc6d8', '#ff9dbd')):
    """벚나무. 검붉은 가지에 꽃이 구름처럼 피고 꽃잎이 바닥에 흩어진다."""
    n = Net(seed)
    k, r = h/3.0, n.r
    c = '#4a3530'
    limb(n, [(0, 0, -.1*k), (-.08*k, 0, .55*k), (.08*k, .02, 1.05*k), (.04*k, .02, 1.8*k)], .150*k, .06*k, c)
    roots(n, .13*k, c, 5)
    for a, b in (((-.02, 0, .82), (-.76, -.05, 1.62)), ((.06, 0, .98), (.78, -.06, 1.72)), ((.02, 0, 1.15), (.10, -.40, 1.80)), ((-.02, 0, 1.2), (-.35, .1, 2.2)), ((.03, 0, 1.3), (.42, .1, 2.3))):
        a, b = np.array(a)*k, np.array(b)*k
        limb(n, [a, (a+b)/2+[0, 0, -.05*k], b], .070*k, .022*k, c, k=4)
    j = lambda a=.07: float(r.uniform(-a, a))
    B_ = [(0, .10, 2.08, .66), (-.80, 0, 1.74, .48), (.80, 0, 1.82, .50), (-.40, -.14, 2.44, .48), (.44, -.08, 2.52, .50), (.06, -.46, 1.86, .44), (-.56, -.30, 2.06, .36), (.58, -.34, 2.14, .38), (.02, .02, 2.78, .42)]
    pale = [tuple(np.clip(mixc_(q, '#fff4f4', .42)*.96, 0, 1)) for q in cols]
    crown(n, [((a+j())*k, (b+j())*k, (c_+j())*k, e*k, e*.92*k, e*.80*k) for a, b, c_, e in B_], pale, .058*k**.45, 165, seed, .74, wide=.80, soft=.66)
    m = int(70*k)
    a, d = r.uniform(0, 2*pi, m), r.uniform(.2, 1.35, m)*k
    P = np.stack([d*np.cos(a), d*.85*np.sin(a)-.1, np.full(m, .035)], 1)
    n.leaves(P, np.float32([[0, 0, 1]]).repeat(m, 0), .036, np.clip(tone_(pale, m, r), 0, 1), 'leaf', None, .9, wide=.8)
    put(n.bake(), x, y, z)


def willow(x, y, z, h=3.2, seed=1, cols=('#8fb84a', '#a3c85c', '#7aa53e')):
    """늘어진 버드나무. 가는 가지마다 잎이 조르르 달려 흘러내린다."""
    n = Net(seed)
    k, r = h/3.2, n.r
    limb(n, [(0, 0, -.1*k), (.08*k, 0, .8*k), (-.04*k, 0, 1.6*k), (0, 0, 2.35*k)], .165*k, .075*k)
    roots(n, .14*k, BARK[0], 5)
    c = ripe(cols, .84, .76)
    crown(n, [(0, 0, 2.66*k, .66*k, .60*k, .40*k)]+[(.42*k*math.cos(a), .38*k*math.sin(a), 2.58*k, .38*k, .36*k, .30*k) for a in LINS(0, 2*pi, 7)[:-1]], c, .055*k**.4, 150, seed, wide=.32, droop=.6)
    pt = n.p+1
    n.p += 1
    for R_, m, L in ((1.0, 46, 1.55), (.80, 34, 1.75), (.55, 20, 1.5)):
        for a in LINS(0, 2*pi, m+1)[:-1]+r.uniform(-.06, .06, m):
            if math.sin(a) > .75:
                continue
            d, l_ = R_*r.uniform(.90, 1.08)*k, L*r.uniform(.68, 1.10)*k
            C_ = smooth([(d*q*math.cos(a), d*q*.92*math.sin(a), 2.74*k-l_*t) for q, t in ((.55, -.03), (.86, .05), (1.0, .30), (1.03, .66), (1.0, 1.0))], 5)
            n.tube(C_, .011, '#7a7a40', 'wood', 4, part=pt, cap=False)
            t = np.repeat(np.arange(3, len(C_)), 3)
            P = C_[t]+r.normal(size=(len(t), 3))*.022*k
            o = np.stack([np.full(len(t), math.cos(a)), np.full(len(t), math.sin(a)), np.full(len(t), .25)], 1)
            n.leaves(P, o, .066*k**.4, np.clip(tone_(c, len(t), r)*(1.10-.25*(t/len(C_))[:, None]), 0, 1), 'leaf', pt, .7, wide=.26, droop=1.6)
    put(n.bake(), x, y, z)


def bamboo(pts, seed=1, h=2.6):
    """대나무. 마디진 줄기와 뾰족한 잎."""
    for i, (x, y, z) in enumerate(pts):
        n = Net(seed+i*5)
        r = n.r
        pt = n.p+1
        for q in range(3):
            H = h*r.uniform(.80, 1.10)
            a = r.uniform(0, 2*pi)
            o = np.array([.13*math.cos(a+q*2.1), .11*math.sin(a+q*2.1), 0])
            l_ = r.uniform(-.14, .14)
            t = LINS(0, 1, 26)
            C_ = o+np.stack([l_*t**2.4*H, 0*t, t*H-.05], 1)
            node = np.abs((t*H/.30) % 1-.5) > .40
            n.tube(C_, .040*(1-.45*t)*(1+.18*node), np.where(node[:, None], lin('#b5bd7a'), lin('#6f9440')*(.9+.3*t[:, None])), 'glaze', 7)
            m = 46
            u = r.uniform(.38, 1.0, m)
            P = o+np.stack([l_*u**2.4*H, 0*u, u*H-.05], 1)
            d = nrm(np.stack([r.normal(size=m), r.normal(size=m), np.full(m, .15)], 1))
            P = P+d*r.uniform(.06, .30, (m, 1))
            for f in range(3):
                n.leaves(P+r.normal(size=(m, 3))*.03, d, .115, np.clip(tone_(('#5f8f3c', '#76a84c', '#4c7a34'), m, r), 0, 1), 'leaf', pt, .5, wide=.17, droop=.9)
        put(n.bake(), x, y, z)


def bigtree(x, y, z, h=5.0, cols=('#5f9a48', '#6fae52', '#4d8840'), wide=1.0, rope=False, seed=3, roots_=True, trunk='#8a5a3c', roots=None):
    """마을을 지키는 우람한 나무. 굵은 밑동이 갈라지고 잎이 넓게 퍼진다. rope면 금줄을 둘렀다."""
    n = Net(seed)
    r = n.r
    c = '#5b4535'
    limb(n, [(0, 0, -.1), (.03, 0, h*.16), (-.02, 0, h*.30), (.03, 0, h*.44)], h*.098, h*.066, c, 14, .10)
    if (roots_ if roots is None else roots):
        for a in LINS(0, 2*pi, 9)[:-1]+r.uniform(-.2, .2, 8):
            n.tube(smooth([(0, 0, h*.12), (h*.075*math.cos(a), h*.06*math.sin(a), h*.055), (h*.19*math.cos(a), h*.15*math.sin(a), -.03)], 4), LINS(h*.055, h*.014, 9), c, 'wood', 7, bark=.08)
    tips = []
    for i in range(6):
        a = pi*(.04+.184*i)
        t = np.array((math.cos(a)*h*.36*wide, -.16+.34*(i % 2), h*(.52+.17*math.sin(a))))
        n.tube(smooth([(.01, 0, h*.33), (math.cos(a)*h*.17*wide, -.04, h*.45), t], 6), LINS(h*.048, h*.012, 13), c, 'wood', 8, bark=.08)
        tips.append(t)
    if rope:
        a = LINS(0, 2*pi, 25)
        n.tube(np.stack([h*.100*np.cos(a)+.01, h*.098*np.sin(a), np.full(25, h*.20)], 1), .035, '#d9c08a', 'straw', 7, bark=.12, cap=False)
        n.boxes([(h*.075*u, -h*.104*math.sqrt(max(.1, 1-(u*.75)**2)), h*.20-.10) for u in LINS(-1, 1, 5)], [(.028, .006, .075)]*5, ['#f6f1e6'], 'cloth', .002)
    B_ = []
    for a, b, c_ in [tuple(t) for t in tips]+[(0, 0, h*.80), (-h*.20*wide, .1, h*.74), (h*.21*wide, .1, h*.73), (0, -.30, h*.62), (-h*.12*wide, -.25, h*.70), (h*.13*wide, -.25, h*.69)]:
        q = h*(.132+.030*r.random())
        B_.append((a, b, c_, q*1.12*wide, q*.95, q*.80))
        for _ in range(2):
            t = r.uniform(0, 2*pi)
            B_.append((a+q*.75*wide*math.cos(t), b+q*.55*math.sin(t), c_+q*r.uniform(-.25, .45), q*.62*wide, q*.55, q*.50))
    crown(n, B_, ripe(cols), .070, 120, seed)
    put(n.bake(), x, y, z)


def ginkgo(pts, seed=1, cols=('#d9a625', '#e8bb35', '#c89020')):
    """은행나무. 노란 잎이 원뿔 모양으로 솟는다. pts: (x, y, z, 키)"""
    for i, (x, y, z, h) in enumerate(pts):
        s = h/2.30
        n = Net(seed+i)
        r = n.r
        limb(n, [(0, 0, -.1), (.02*s, 0, .8*s), (0, 0, 1.9*s)], .085*s, .03*s, '#6b5744')
        roots(n, .075*s, '#6b5744', 4)
        B_ = []
        for j, (zz, R_, k) in enumerate(((.92, .46, 6), (1.22, .42, 6), (1.50, .34, 5), (1.76, .24, 4), (2.0, .14, 1))):
            for a in LINS(0, 2*pi, k+1)[:-1]+j:
                B_.append((R_*.62*s*math.cos(a), R_*.58*s*math.sin(a), zz*s, .27*s*(1-.10*j), .25*s*(1-.10*j), .22*s*(1-.08*j)))
        c = cols if cols[0][0] == '#' and cols[0] in ('#d9a625',) else ripe(cols, .95, .92)
        crown(n, B_, c, .055*s**.4, 150, seed+i, wide=.85)
        m = 60
        a, d = r.uniform(0, 2*pi, m), r.uniform(.1, .75, m)*s
        n.leaves(np.stack([d*np.cos(a), d*.85*np.sin(a), np.full(m, .05)], 1), np.float32([[0, 0, 1]]).repeat(m, 0), .035, np.clip(tone_(c, m, r), 0, 1), 'leaf', None, .9, wide=.9)
        put(n.bake(), x, y, z)


def bush(items, seed=1, fl=('#ff8fb4', '#ffb0c8')):
    """꽃 핀 떨기나무. items: (x, y, z, 크기[, 꽃])"""
    for i, (x, y, z, s, *q) in enumerate(items):
        n = Net(seed+i*3)
        r = n.r
        B_ = [(0, 0, .24*s, .38*s, .34*s, .27*s)]+[(.27*s*math.cos(a), .24*s*math.sin(a), .20*s, .22*s, .20*s, .19*s) for a in LINS(0, 2*pi, 7)[:-1]]
        crown(n, B_, ('#4f7f3c', '#5f9248', '#416c34'), .050*s**.4, 150, seed+i)
        if q and q[0]:
            B = np.array(B_)
            m = 46
            d = nrm(r.normal(size=(m, 3))*[1, 1, .7]+[0, -.35, .5])
            e = B[r.integers(len(B), size=m)]
            P = e[:, :3]+d*e[:, 3:]*1.12
            for f in range(5):
                n.leaves(P+r.normal(size=(m, 3))*.018*s, d, .038*s**.4, np.clip(tone_(fl, m, r)*.92, 0, 1), 'cloth', None if f == 0 else n.p, .6, wide=.8)
        put(n.bake(), x, y, z)


# ------------------------------------------------------------------ 다리
def stonebridge(x0, x1, y, z, rise=1.2, d=.62, arches=4, low=0.0, rail=False, seed=3):
    """무지개 구멍이 난 돌다리. 앞을 가로지른다. z는 양 끝의 높이, rise는 가운데가 솟은 만큼, low는 물 높이."""
    n = Net(seed)
    r = n.r
    L = x1-x0
    top = lambda t: z+rise*np.sin(pi*np.clip(t, 0, 1))
    m = int(round(L/.30))
    C_, H_, T_, A = [], [], [], []
    for i in range(m):                                           # 바닥에 깐 돌
        t = (i+.5)/m
        for v in (-1, 0, 1):
            C_.append((x0+L*t, y+v*d*.66, float(top(t)))); H_.append((L/m/2-.004, d*.33-.004, .045)); T_.append(tuple(np.clip(lin(GRAN[r.integers(4)])*r.uniform(.90, 1.10), 0, 1)))
            A.append(-math.atan(rise*pi*math.cos(pi*t)/L))
    # 상자를 y축으로 기울이려고 옆으로 눕혀 엮는다
    k = len(C_)
    V = Net(seed)
    V.boxes(np.zeros((k, 3)), H_, T_, 'granite', .012)
    P, N_ = V.V[0].reshape(k, -1, 3), V.N[0].reshape(k, -1, 3)
    a = np.array(A)[:, None]
    for q in (P, N_):
        x, w = q[..., 0].copy(), q[..., 2].copy()
        q[..., 0], q[..., 2] = x*np.cos(a)+w*np.sin(a), -x*np.sin(a)+w*np.cos(a)
    n.raw(P+np.array(C_, np.float32)[:, None], N_, V.F[0], V.T[0], 'granite', V.P[0]+n.p)
    n.p += k
    # 앞뒤 옆면: 구멍을 비우고 다듬은 돌을 쌓는다
    hw = L/arches*.37
    cs = [(x0+L*(j+.5)/arches) for j in range(arches)]
    hr = [max(.24, min(hw*1.10, float(top((c-x0)/L))-low-.30)) for c in cs]
    for side in (-1, 1):
        yy = y+side*(d-.04)
        C_, H_, T_ = [], [], []
        hh = .15
        for row in range(int((z+rise-low)/hh)+2):
            zz = low-.10+hh*(row+.5)
            x = x0+(.13 if row % 2 else 0)
            while x < x1:
                q = r.uniform(.20, .34)
                xm = x+q/2
                x += q
                if zz+hh/2 > float(top((xm-x0)/L))-.03:
                    continue
                j = min(range(arches), key=lambda j: abs(cs[j]-xm))
                e = min(((u-cs[j])/(hw+.03))**2+((v-low)/(hr[j]+.03))**2 for u in (xm-q/2, xm+q/2) for v in (zz-hh/2, zz+hh/2)) if zz > low-.05 else ((xm-cs[j])/(hw+.03))**2
                if e < 1:
                    continue
                C_.append((xm, yy, zz)); H_.append((q/2-.003, .06, hh/2-.003)); T_.append(tuple(np.clip(lin(GRAN[r.integers(4)])*r.uniform(.84, 1.04), 0, 1)))
        n.boxes(C_, H_, T_, 'granite', .012)
        for j in range(arches):                                  # 홍예돌: 구멍 둘레를 부챗살로 두른다
            m2 = 11
            for i in range(m2):
                a = LINS(pi*i/m2+.012, pi*(i+1)/m2-.012, 4)
                w_ = lambda k, yo: np.stack([cs[j]+(hw+k)*np.cos(a), np.full(4, yo), low+(hr[j]+k)*np.sin(a)], 1)
                c = tuple(np.clip(lin(GRAN[(i % 2)*2])*r.uniform(.92, 1.08), 0, 1))
                f = yy+side*.085
                n.grid(np.stack([w_(-.02, f), w_(.19, f)]), c, 'granite', flip=side > 0)
                n.grid(np.stack([w_(.19, f), w_(.19, yy)]), c, 'granite', part=n.p, flip=side > 0)
                n.grid(np.stack([w_(-.02, yy), w_(-.02, f)]), c, 'granite', part=n.p, flip=side > 0)
    for j in range(arches):                                      # 구멍 안쪽
        a = LINS(0, pi, 15)
        G = np.stack([np.stack([cs[j]+(hw-.02)*np.cos(a), np.full(15, y+q*(d-.03)), low+(hr[j]-.02)*np.sin(a)], 1) for q in (-1, 1)])
        n.grid(G, '#6e675d', 'granite')
    if rail:
        for q in (-1, 1):
            t = LINS(0, 1, 17)
            n.tube(np.stack([x0+L*t, np.full(17, y+q*d*.94), top(t)+.34], 1), .045, GRAN[2], 'granite', 8)
            t = LINS(.02, .98, max(4, int(L/.7)))
            n.rods(np.stack([x0+L*t, np.full(len(t), y+q*d*.94), top(t)], 1), np.stack([x0+L*t, np.full(len(t), y+q*d*.94), top(t)+.42], 1), .055, GRAN[2], 'granite', 8)
    n.bake()
    return lambda x: float(top((x-x0)/L))+.045


def magpie(x, y, z, s=1.0, rz=0.0, fly=False):
    """까치. 검은 머리와 흰 배, 푸른 윤이 도는 긴 꽁지."""
    g = C(.02, 0).of('cloth')
    k, w, b = '#17181f', '#e9e6df', '#24406a'
    z0 = .165 if not fly else 0
    g.add(C.ell((0, .0, z0), (.088, .150, .092), (-.25, 0, 0)), k, .02)
    g.dab(C.ell((0, -.06, z0-.05), (.10, .13, .055)), w, .012)
    g.add(C.ell((0, -.130, z0+.085), (.058, .068, .056)), k, .04)
    for i in range(5):
        a = (i-2)*.10
        g.add(C.rope([(a*.25, .12, z0+.02), (a*.6, .30, z0+.045), (a*.9, .46-.05*abs(i-2), z0+.050)], [.024, .020, .008]), (b, '#1c2f52')[i % 2], .006)
    for q in (-1, 1):
        if fly:
            for i in range(9):
                t = i/8
                a = (q*(.06+.048*i), -.03+.05*max(0, t-.4), z0+.045+.085*math.sin(pi*t*.7))
                g.add(C.rope([a, (a[0]+q*.04*t, a[1]+.11-.03*t, a[2]), (a[0]+q*.08*t, a[1]+.15-.04*t, a[2]-.008)], [.022, .021, .006]), w if 4 < i < 8 else (k, b)[i % 2], .006)
        else:
            for i in range(4):
                g.add(C.ell((q*(.078+.003*i), .02+.045*i, z0+.018-.004*i), (.022, .095, .046), (-.2, 0, q*.12)), w if i == 0 else (b, k)[i % 2], .005)
            g.of('glaze').add(C.cap((q*.030, .0, .09), (q*.034, -.005, .006), .008, .008), '#26242a', .002)
            g.add(C.cap((q*.034, -.005, .006), (q*.036, -.050, .004), .007, .004), '#26242a', .002).of('cloth')
    g.of('glaze').add(C.cap((0, -.185, z0+.080), (0, -.250, z0+.066), .013, .004), '#1c1b20', .003)
    for q in (-1, 1):
        g.dab(C.ell((q*.044, -.162, z0+.098), (.009, .009, .009)), '#f0ece4', .001)
        g.dab(C.ell((q*.046, -.165, z0+.098), (.006, .006, .006)), '#0c0b0d', .001)
    put(g.bake(.0125/max(.6, min(1.5, s))), x, y, z, rz, s)
