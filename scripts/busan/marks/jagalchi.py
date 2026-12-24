"""자갈치시장: 활공하는 갈매기 날개처럼 겹친 흰 지붕, 청록 유리의 긴 건물, 그 앞 부두를 메운 파라솔과 좌판, 어선과 유람선."""
from fine import *

QZ = .5                                               # 부두 윗면
QF = -1.95                                            # 부두 앞 끝
GY, RY = .85, 1.88                                    # 앞 유리, 뒤 유리
BX0, BX1 = -4.35, 3.72


def arc(p, q, bow, skew=1.0):
    def f(x):
        t = max(0, min(1, (x-p[0])/(q[0]-p[0])))
        t2 = t**skew
        return p[1]+(q[1]-p[1])*t+bow*4*t2*(1-t2)
    return f


V1, V2, V3 = -2.35, 2.35, -1.55
F1 = arc((-4.62, 4.05), (V1, 2.45), .38, .9)
F2 = arc((V1, 2.45), (V2, 3.12), .80, .85)
F3 = arc((V2, 3.12), (4.66, 4.0), .30, .8)
R1 = arc((-4.1, 5.30), (V3, 4.22), .34, .85)
R2 = arc((V3, 4.22), (4.70, 5.10), .95, .8)
front = lambda x: F1(x) if x < V1 else F2(x) if x < V2 else F3(x)
rear = lambda x: R1(x) if x < V3 else R2(x)


# ------------------------------------------------------------------ 지붕 날개
def wing_mat():
    """흰 금속판: 판마다 조금씩 다른 흰빛, 물매를 따라 흐른 옅은 빗물 자국."""
    if 'wing' in MATS:
        return MATS['wing']
    m, nt, b = blank_mat('wing', .42, .45)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    col = ramp(nt, geo.outputs['Random Per Island'], (0, '#c9c4b7'), (.5, '#d3cec2'), (1, '#dbd6ca'))
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (9, .7, 1.2)
    nt.links.new(coords(nt), mp.inputs['Vector'])
    s = ramp(nt, noise_node(nt, mp.outputs[0], 1.1, 5), (.42, (1.03, 1.03, 1.02)), (.75, (.80, .81, .80)))
    col = mixc(nt, 1.0, col, s, 'MULTIPLY')
    g = ramp(nt, noise_node(nt, coords(nt), .8, 3), (.3, (.92, .93, .94)), (.7, (1.04, 1.03, 1.0)))
    nt.links.new(aged(nt, mixc(nt, 1.0, col, g, 'MULTIPLY'), .2, .5, .6), b.inputs['Base Color'])
    MATS['wing'] = m
    return m


def blade(z, x0, x1, ya, yb, n, rise=.22, th=.10, ribs=5, rows=2):
    """얇은 날개판. ya(x)는 앞 끝, yb(x)는 뒤 끝. 판금 이음새와 앞 테의 잔살이 있다."""
    m = wing_mat()
    un = mat('#c9c3b5', .8, vary=.05, edge=0, dirt=.2)
    lip = mat('#f4f1e8', .45, vary=.04, edge=.35, dirt=.45)

    def P(x, v, d=0.0):
        a, b = ya(x), yb(x)
        return Vector((x, a+(b-a)*v, z(x)+rise*v+.03*math.sin(pi*v)-d))
    surface(lambda u, v: P(x0+(x1-x0)*u, v, .03), n*3, 5, un)
    surface(lambda u, v: P(x0+(x1-x0)*u, v, .035+th), n*3, 5, mat('#cfcabd', .7, vary=.1, edge=0))
    vs, fs = [], []
    g = .009
    for i in range(n):
        a, b = x0+(x1-x0)*i/n+g, x0+(x1-x0)*(i+1)/n-g
        for j in range(rows):
            c, d = j/rows+(.004 if j else 0), (j+1)/rows-(.004 if j+1 < rows else 0)
            q = len(vs)
            for k in range(5):
                e = c+(d-c)*k/4
                vs.extend(P(a+(b-a)*h/3, e) for h in range(4))
            fs += [(q+4*k+h, q+4*k+h+1, q+4*k+h+5, q+4*k+h+4) for k in range(4) for h in range(3)]
    mesh(vs, fs, m, smooth=True)
    # 앞 테: 도톰한 흰 띠와 잔살
    vs, fs = [], []
    N = n*3
    for i in range(N+1):
        x = x0+(x1-x0)*i/N
        p = P(x, 0)
        for dy, dz in ((.02, .012), (-.03, .0), (-.045, -.06), (-.02, -th-.045), (.05, -th-.03)):
            vs.append(p+Vector((0, dy, dz)))
    for i in range(N):
        for k in range(4):
            a, b = i*5+k, i*5+5+k
            fs.append((a, b, b+1, a+1))
    fs += [tuple(range(5)), tuple(range(N*5+4, N*5-1, -1))]
    mesh(vs, fs, lip)
    dk = mat('#c2bdb0', .6, vary=.05, edge=0)
    with Bits(0) as b:
        k = n*ribs
        for i in range(1, k):
            p = P(x0+(x1-x0)*i/k, 0)
            b.box(p.x, p.y-.043, p.z-th-.02, .012, .02, th-.01, dk)
        # 양 끝막이
        for x in (x0, x1):
            q = [P(x, v) for v in (0, .5, 1)]
            for a, c in zip(q, q[1:]):
                b.quad((a+Vector((0, 0, .012)), c+Vector((0, 0, .012)), c-Vector((0, 0, th)), a-Vector((0, 0, th))), lip)
    return P


def gutter(P, Q, x):
    """두 날개가 만나는 골."""
    m = mat('#8f8b80', .6, vary=.1)
    tube([tuple(P(x, v)+Vector((0, 0, .012))) for v in (0, .5, 1)], .028, m, res=1)


# ------------------------------------------------------------------ 유리벽
def curtain(y, x0, x1, z0, top, lit, seed=1, w=.20, floors=.46):
    """층마다 투명 유리와 짙은 띠가 번갈아 도는 유리벽."""
    rr = random.Random(seed)
    clear = glass('#62afa3', '#134b47', .08, 1.2, 5.4)
    spand = glass('#93cfbf', '#3f887c', .16, z0, z0+4.2)
    warm = mat('#ffc067', .4, vary=.25, scale=6, glow=.6)
    fr = mat('#b9ddd2', .5, vary=.05, edge=0, dirt=.4)
    n = round((x1-x0)/w)
    w = (x1-x0)/n
    G = {}

    def pane(m, a, b, c, d):                          # 위쪽은 지붕선에 맞춰 자른다
        ta, tb = top(a), top(b)
        if min(ta, tb) <= c+.02:
            return
        v, f = G.setdefault(m, ([], []))
        k = len(v)
        v += [(a, y, c), (b, y, c), (b, y, min(d, tb)), (a, y, min(d, ta))]
        f.append((k, k+1, k+2, k+3))
    back, bf = [], []
    for i in range(n):
        a, b = x0+i*w, x0+(i+1)*w
        k = len(back)
        back += [(a, y+.02, z0), (b, y+.02, z0), (b, y+.02, top(b)), (a, y+.02, top(a))]
        bf.append((k, k+1, k+2, k+3))
        z = z0
        fl = 0
        while z < max(top(a), top(b)):
            pane(spand, a+.007, b-.007, z+.014, z+.12)
            m = warm if lit and noise.noise(Vector((i*.33+seed*7, fl*1.9, seed))) > .22 else clear
            pane(m, a+.006, b-.006, z+.15, z+floors-.004)
            z += floors
            fl += 1
    mesh(back, bf, fr)
    for m, (v, f) in G.items():
        mesh(v, f, m)
    wh = mat('#e9f1ec', .5, vary=.05, edge=.3)
    with Bits(0) as b:                                # 층 사이 흰 띠와 굵은 세로살
        z = z0
        while z < 5:
            xs = [x0+i*w for i in range(n+1) if top(x0+i*w) > z+.05]
            run = []
            for x in xs+[99]:
                if run and x-run[-1] > w*1.5:
                    b.box((run[0]+run[-1])/2, y-.02, z-.006, run[-1]-run[0], .035, .022, wh)
                    run = []
                run.append(x)
            z += floors
        for i in range(0, n+1, 5):
            x = x0+i*w
            if top(x) > z0+.1:
                b.box(x, y-.02, z0, .02, .035, top(x)-z0, wh)
    with Bits(.004) as b:                             # 열어 둔 창 묶음
        for k in range(6):
            x = x0+w*(3+k*6)
            if x < x1-.5 and top(x) > z0+1:
                for q in range(3):
                    b.box(x+q*w*.8, y-.045, z0+.17, w*.7, .05, .13, wh)
                    b.box(x+q*w*.8, y-.075, z0+.19, w*.5, .01, .09, mat('#2f4a4a', .3, vary=.1))


# ------------------------------------------------------------------ 건물
def building(lit):
    beige = brick('#dccfb6', '#cbbda2', '#a3957c', .52, .13, .012, dirt=.5)
    white = mat('#efece2', .6, vary=.07, edge=.35)
    dark = mat('#26302f', .8, vary=.1, edge=0)
    z0 = QZ
    zg = z0+.98                                       # 일층 상가 높이
    with Bits(.012) as b:
        b.box((BX0+BX1)/2, (GY+3.2)/2+.05, z0, BX1-BX0-.05, 3.2-GY-.1, 1.75, dark)
        # 양 끝 돌벽
        b.box(-4.47, 1.75, z0, .34, 2.0, 2.75, beige)
        b.box(4.12, 2.2, z0, .82, 2.1, 2.72, beige)
        b.box(.35, 2.6, z0+1.7, 8.0, 1.2, 2.1, mat('#8fa39c', .7, vary=.1))
        for k in range(7):                            # 왼벽의 가로 홈
            b.box(-4.47, .745, z0+.55+k*.32, .22, .03, .11, mat('#5e6a66', .6, vary=.1))
        for k in range(4):
            for q in range(3):
                b.box(4.545, 1.45+q*.65, z0+.35+k*.58, .03, .42, .34, mat('#8d8776', .6, vary=.1))
        # 일층: 흰 기둥과 가게
        b.box((BX0+BX1)/2, GY-.12, zg-.02, BX1-BX0+.1, .62, .10, white)
        b.box((BX0+BX1)/2, GY-.44, zg-.05, BX1-BX0+.1, .03, .16, mat('#f7f4ec', .5, vary=.04, edge=.3))
        n = 11
        s = (BX1-BX0)/n
        for i in range(n+1):
            b.box(BX0+i*s, GY-.30, z0, .11, .13, .96, white)
        for i in range(n):
            x = BX0+(i+.5)*s
            c = ('#1f6fb8', None, None, '#1f6fb8', None, None, None, '#1f6fb8', None, None, None)[i]
            if c:
                b.box(x, GY-.03, z0, s*.8, .05, .82, mat(c, .5, vary=.1))
                for k in range(6):
                    b.box(x, GY-.06, z0+.1+k*.12, s*.8, .02, .02, mat('#17558f', .5, vary=0))
            else:
                b.box(x, GY-.03, z0+.25, s*.82, .04, .56, mat('#ffbe6a' if lit else '#8fb3ad', .4, vary=.25, scale=6, glow=.7 if lit else .0))
                for k in range(9):
                    c = ('#e8503c', '#f2c230', '#2f86cf', '#f4f4ee', '#3fa58c')[(k*3+i) % 5]
                    b.box(x-s*.32+(k % 5)*s*.16, GY-.055, z0+.27+(k//5)*.22, s*.12, .03, .10+.04*((k*7+i) % 3), mat(c, .55, vary=.06))
                b.box(x, GY-.05, z0+.46, s*.8, .04, .02, white)
                b.box(x, GY-.03, z0, s*.82, .05, .25, mat('#dcd6c8', .6, vary=.05))
                for q in (-1, 0, 1):
                    b.box(x+q*s*.27, GY-.06, z0, .025, .03, .82, white)
                b.box(x, GY-.06, z0+.25, s*.82, .03, .025, white)
    curtain(GY, BX0, BX1, zg+.06, lambda x: front(x)-.02, lit, 3)
    curtain(RY, -3.7, 4.35, 3.0, lambda x: rear(x)-.03, lit, 5, .2, .42)
    # 바깥 계단: 오른쪽 돌벽 앞을 갈지자로 오른다
    st = mat('#d8cdb6', .85, vary=.12, edge=.4)
    rl = mat('#f1eee4', .5, vary=.03, edge=.3)
    with Bits(.006) as b:
        y = .98
        for k in range(4):
            a, c = (3.80, 4.46) if k % 2 == 0 else (4.46, 3.80)
            za, zb = z0+k*.62, z0+(k+1)*.62
            for i in range(7):
                t = (i+.5)/7
                b.box(a+(c-a)*t, y, za+(zb-za)*t-.05, .12, .22, .09, st)
            b.cyl((a, y-.12, za+.32), (c, y-.12, zb+.32), .016, rl, n=5)
            for i in range(5):
                t = i/4
                p = (a+(c-a)*t, y-.12, za+(zb-za)*t)
                b.cyl(p, (p[0], p[1], p[2]+.32), .010, rl, n=4)
            b.box(c, y+.03, zb-.05, .2, .3, .06, st)
    # 지붕: 뒤 윗날개 둘, 앞 아랫날개 셋, 유리 앞에 늘어진 작은 날개
    tip = lambda x, a, b: max(0, min(1, (x-a)/(b-a)))
    ryb = lambda x: 3.35-.75*(1-tip(x, -4.1, -2.0))**2-.35*tip(x, 2.6, 4.7)**2
    rya = lambda x: RY-.45+.80*(1-tip(x, -4.1, -1.9))**1.7+.55*tip(x, 2.8, 4.7)**2
    A = blade(R1, -4.1, V3, rya, ryb, 7, .26)
    B = blade(R2, V3, 4.70, rya, ryb, 17, .26)
    gutter(A, B, V3)
    fya = lambda x: GY-.62+.62*(1-tip(x, -4.62, -2.9))**1.6+.45*tip(x, 3.0, 4.66)**2
    fyb = lambda x: RY-.10-.70*(1-tip(x, -4.62, -3.2))**2
    C = blade(F1, -4.62, V1, fya, fyb, 7, .18)
    D = blade(F2, V1, V2, fya, fyb, 14, .18)
    E = blade(F3, V2, 4.66, fya, fyb, 7, .18)
    gutter(C, D, V1)
    gutter(D, E, V2)
    S = arc((-2.62, 1.98), (.98, 1.92), .42, .7)
    sya = lambda x: GY-.88+.30*abs((x+.8)/1.8)**2.2
    blade(S, -2.62, .98, sya, lambda x: GY-.16, 11, .06, .07, 3)
    blade(arc((-3.05, 1.78), (-2.35, 2.36), .04), -3.05, -2.4, lambda x: GY-.80, lambda x: GY-.3, 3, .05, .07, 3, 1)
    with Bits(0) as b:                                # 가는 흰 기둥
        for x in (-1.75, -.95, -.1):
            b.cyl((x, GY-.55, S(x)+.03), (x, GY-.55, front(x)-.1), .022, white)
        for x in (1.35, 2.35, 3.3):
            b.cyl((x, GY-.5, zg+.06), (x, GY-.5, front(x)-.1), .022, white)
        for x in (-4.3, -3.6, -3.0):
            b.cyl((x, GY-.3, zg+.06), (x, GY-.3, front(x)-.1), .022, white)
    # 물고기 그림 간판(글씨 없음)
    with Bits(.01) as b:
        b.box(1.95, GY-.12, 1.98, 1.35, .05, .50, mat('#1c5fa8', .45, vary=.06, edge=.4))
        b.box(1.95, GY-.15, 2.02, 1.27, .02, .42, mat('#2a78c8', .45, vary=.05, edge=0))
        for x in (1.62, 2.28):
            sign_fish(b, x, GY-.17, 2.23, .42, mat('#fdfaf0', .5, vary=0, edge=0, dirt=0), 1)
        sign_fish(b, 1.95, GY-.17, 2.23, .3, mat('#ffd34d', .5, vary=0, edge=0, dirt=0), 1)


def sign_fish(b, x, y, z, L, m, d=1):
    """앞을 보는 납작한 물고기 그림."""
    pts = [(x+d*L*(.5-t)*.8, y, z+L*.24*math.sin(pi*t**.8)) for t in [i/8 for i in range(9)]]
    pts += [(x-d*L*.5, y, z+L*.2), (x-d*L*.44, y, z), (x-d*L*.5, y, z-L*.2)]
    pts += [(x+d*L*(.5-t)*.8, y, z-L*.24*math.sin(pi*t**.8)) for t in [i/8 for i in range(8, 0, -1)]]
    b.quad(pts, m)
    e = mat('#17324f', .5, vary=0, edge=0, dirt=0)
    b.quad([(x+d*L*.24+.03*L*math.cos(a), y-.006, z+.05*L+.03*L*math.sin(a)) for a in [2*pi*i/8 for i in range(8)]], e)


# ------------------------------------------------------------------ 해산물
def blob(b, x, y, z, rx, ry, rz, m, n=8, k=4, a0=0.0):
    vs = [(x+rx*math.sin(pi*j/k)*math.cos(2*pi*i/n+a0), y+ry*math.sin(pi*j/k)*math.sin(2*pi*i/n+a0), z+rz*math.cos(pi*j/k)) for j in range(1, k) for i in range(n)]
    vs += [(x, y, z+rz), (x, y, z-rz)]
    T, B = len(vs)-2, len(vs)-1
    fs = [(j*n+(i+1) % n, j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n) for j in range(k-2) for i in range(n)]
    fs += [(T, i, (i+1) % n) for i in range(n)]+[(B, (k-2)*n+(i+1) % n, (k-2)*n+i) for i in range(n)]
    b.put(m, vs, [f[::-1] if len(f) == 4 else f for f in fs])


def lay_fish(b, x, y, z, L, a=0.0, back='#35688c', belly='#dfe8ec', fat=.27, tail=None):
    """얼음 위에 누운 물고기: 등은 짙고 배는 은빛."""
    bk, bl = mat(back, .22, vary=.2, scale=20, coat=.6, edge=.3), mat(belly, .16, metal=.35, vary=.08, coat=.5, edge=.3)
    tl = mat(tail or back, .4, vary=.1)
    c, s = math.cos(a), math.sin(a)
    P = lambda u, v, h: (x+u*c-v*s, y+u*s+v*c, z+h)
    N = 7
    for m, sg in ((bk, 1), (bl, -1)):
        vs, fs = [], []
        for i in range(N+1):
            t = i/N
            w = L*fat*.5*math.sin(pi*min(1, t*.93+.05))**.75
            u = L*(.5-t*.82)
            vs += [P(u, sg*w, 0), P(u, sg*w*.62, w*.62), P(u, sg*-.12*w, w*.8)]
        for i in range(N):
            for k in range(2):
                q = (i*3+k, i*3+3+k, i*3+4+k, i*3+1+k)
                fs.append(q if sg < 0 else q[::-1])
        b.put(m, vs, fs)
    b.quad([P(-L*.30, 0, L*.03), P(-L*.52, L*.15, .012), P(-L*.44, 0, .02), P(-L*.52, -L*.13, .012)][::-1], tl)
    ex = P(L*.40, L*.03, L*fat*.36)
    b.box(ex[0], ex[1], ex[2]-.01, L*.05, L*.05, .012, mat('#1a1d20', .3, vary=0, edge=0, dirt=0))


def hairtail(b, x, y, z, L, a=0.0, seed=1):
    """은갈치: 길고 납작한 은빛 띠."""
    m, d = mat('#f4f9fb', .16, metal=.3, vary=.06, scale=12, coat=.6), mat('#3f7fa6', .3, vary=.1)
    c, s = math.cos(a), math.sin(a)
    vs, v2, fs = [], [], []
    N = 14
    for i in range(N+1):
        t = i/N
        u, w = L*(.5-t), .062*(1-t**2.2)*(.55+.45*min(1, t*8))
        o = .035*math.sin(t*5+seed)
        for v, h in ((-w, .0), (0, .03), (w, .0)):
            vs.append((x+u*c-(v+o)*s, y+u*s+(v+o)*c, z+h))
        for v, h in ((w*.8, .012), (w*1.25, .02)):
            v2.append((x+u*c-(v+o)*s, y+u*s+(v+o)*c, z+h))
    for i in range(N):
        fs += [(i*3+k, i*3+1+k, i*3+4+k, i*3+3+k) for k in range(2)]
    b.put(m, vs, [f[::-1] for f in fs])
    b.put(d, v2, [(i*2+2, i*2+3, i*2+1, i*2) for i in range(N)])


def octopus(x, y, z, s=.16, seed=1, c='#b8402f'):
    rr = random.Random(seed)
    m = mat(c, .3, vary=.25, scale=14, coat=.5, edge=.4)
    ball(x, y+s*.35, z+s*.55, s*.62, m, .95, 1.15, .95, sub=3)
    ball(x, y, z+s*.35, s*.42, m, sub=2)
    for q in (-1, 1):
        ball(x+q*s*.27, y-s*.02, z+s*.68, s*.13, mat('#f7e9b0', .3, vary=0), sub=2)
        ball(x+q*s*.29, y-s*.12, z+s*.70, s*.07, mat('#1c1a1a', .3, vary=0), sub=1)
    for k in range(8):
        a = k*pi/4+rr.uniform(-.2, .2)-pi/2
        L = s*rr.uniform(1.2, 1.7)
        w = rr.choice((-1, 1))
        pts = [(x+s*.25*math.cos(a), y+s*.25*math.sin(a), z+s*.35), (x+L*.6*math.cos(a), y+L*.6*math.sin(a), z+s*.16),
               (x+L*math.cos(a+.2*w), y+L*math.sin(a+.2*w), z+s*.12), (x+L*1.05*math.cos(a+.55*w), y+L*1.05*math.sin(a+.55*w), z+s*.18), (x+L*.8*math.cos(a+.6*w), y+L*.8*math.sin(a+.6*w), z+s*.26)]
        tube(pts, s*.105, m, res=1)


def crab(b, x, y, z, s=.10, a=0.0, c='#e0562f'):
    m, d = mat(c, .35, vary=.2, scale=12, coat=.4, edge=.4), mat('#f2b48c', .5, vary=.1)
    P = lambda u, v, h: (x+s*(u*math.cos(a)-v*math.sin(a)), y+s*(u*math.sin(a)+v*math.cos(a)), z+s*h)
    p = P(0, 0, .45)
    blob(b, *p, s*.92, s*.68, s*.40, m, 10, 5)
    for q in (-1, 1):
        for k in range(4):
            v = .38-.25*k
            b.cyl(P(q*.7, v, .45), P(q*1.25, v*1.5, .75), s*.09, m, n=5)
            b.cyl(P(q*1.25, v*1.5, .75), P(q*1.6, v*1.9, .05), s*.07, m, s*.03, n=5)
        b.cyl(P(q*.6, -.45, .45), P(q*1.0, -1.0, .5), s*.13, m, n=6)
        c_ = P(q*.80, -1.3, .5)
        blob(b, *c_, s*.24, s*.34, s*.2, m, 7, 4)
        b.box(*P(q*.18, -.62, .62), s*.1, s*.1, s*.16, mat('#1d1b1a', .3, vary=0))


def mound(b, x, y, z, rx, ry, h, item, n, seed=1):
    """그릇에 소복이 쌓기."""
    rr = random.Random(seed)
    for _ in range(n):
        a, d = rr.uniform(0, 2*pi), math.sqrt(rr.random())
        item(b, x+rx*d*math.cos(a), y+ry*d*math.sin(a), z+h*(1-d*d)*rr.uniform(.8, 1.05), rr)


def clam(b, x, y, z, rr):
    c = rr.choice(('#c9b48f', '#a98c66', '#e4d6ba', '#8d7a63', '#d9c39c'))
    blob(b, x, y, z, .042, .034, .024, mat(c, .4, vary=.25, scale=30, coat=.2, edge=.4), 7, 4, rr.uniform(0, 6))


def squirt(b, x, y, z, rr):
    """멍게: 돌기 난 주홍 공."""
    m = mat(rr.choice(('#ee6a2c', '#f4823a', '#e2532a')), .35, vary=.15, coat=.4, edge=.45)
    blob(b, x, y, z, .058, .055, .062, m, 8, 5)
    for k in range(6):
        a = k*1.05
        b.cyl((x+.04*math.cos(a), y+.04*math.sin(a), z+.02), (x+.075*math.cos(a), y+.075*math.sin(a), z+.045), .016, mat('#ffb15c', .4, vary=0), .004, n=5)
    b.cyl((x, y, z+.05), (x, y, z+.10), .016, mat('#ffb15c', .4, vary=0), .010, n=5)


def shrimp(b, x, y, z, rr):
    a = rr.uniform(0, 6.28)
    m = mat(rr.choice(('#f58f6a', '#f9ab88')), .35, vary=.1, coat=.3)
    P = [(x+.045*math.cos(a+q), y+.045*math.sin(a+q), z) for q in (0, .8, 1.6, 2.4)]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        b.cyl(p, q, .019-.004*i, m, .015-.004*i, n=6)


# ------------------------------------------------------------------ 그릇과 짐
def ice(b, x, y, z, w, d, seed=1, n=46):
    """으깬 얼음."""
    rr = random.Random(seed)
    ms = [mat(c, .12, vary=.05, coat=.5, edge=.3, dirt=.3) for c in ('#bcdcea', '#a5cde0', '#dcedf4')]
    b.box(x, y, z-.03, w, d, .035, ms[0])
    for _ in range(n):
        s = rr.uniform(.025, .05)
        b.box(x+rr.uniform(-.5, .5)*(w-s), y+rr.uniform(-.5, .5)*(d-s), z-.01, s, s, s*.8, rr.choice(ms), rz=rr.uniform(0, 1.5), rx=rr.uniform(-.4, .4))


def tray(b, x, y, z, w, d, c='#f4f4ee', h=.10):
    """스티로폼·플라스틱 상자(열린 윗면)."""
    m = mat(c, .55, vary=.06, edge=.4)
    t = .028
    b.box(x, y, z, w, d, .03, m)
    for s in (-1, 1):
        b.box(x+s*(w-t)/2, y, z, t, d, h, m)
        b.box(x, y+s*(d-t)/2, z, w, t, h, m)


def tub(x, y, z, r, h, c='#1f73c4', fill=None, n=20):
    """둥근 고무 대야."""
    m = mat(c, .4, vary=.08, coat=.2, edge=.45)
    cyl(x, y, z, r*.82, h, m, r2=r, n=n, cap=True)
    tube([(x+r*math.cos(a), y+r*math.sin(a), z+h) for a in [2*pi*i/18 for i in range(18)]], .022, m, closed=True, res=1, smooth=False)
    cyl(x, y, z+h-.012, r*.93, .018, mat(fill or '#8fc6d8', .08, vary=.15, scale=6, coat=.5, edge=0), n=n)


def basket(b, x, y, z, r, h=.10, c='#d8382c'):
    """구멍 뚫린 빨간 소쿠리."""
    m = mat(c, .45, vary=.06, coat=.2, edge=.45)
    n = 16
    for i in range(n):
        a = 2*pi*i/n
        p, q = (x+r*.8*math.cos(a), y+r*.8*math.sin(a), z), (x+r*math.cos(a), y+r*math.sin(a), z+h)
        a2 = 2*pi*(i+1)/n
        p2, q2 = (x+r*.8*math.cos(a2), y+r*.8*math.sin(a2), z), (x+r*math.cos(a2), y+r*math.sin(a2), z+h)
        b.quad((p, p2, q2, q), m) if i % 1 == 0 else None
        b.cyl(q, q2, .016, m, n=5)
        b.cyl(((p[0]+q[0])/2*1, (p[1]+q[1])/2, z+h*.5), ((p2[0]+q2[0])/2, (p2[1]+q2[1])/2, z+h*.5), .011, mat('#f05a48', .45, vary=0), n=4)
    b.quad([(x+r*.8*math.cos(2*pi*i/n), y+r*.8*math.sin(2*pi*i/n), z+.012) for i in range(n)], m)


def crates(b, x, y, z, seed=1, stack=((0, 0, 3), (1, 0, 2)), s=.40):
    """흰 스티로폼 상자 더미: 뚜껑 턱과 파란 띠."""
    rr = random.Random(seed)
    w = mat('#f5f6f2', .75, vary=.05, edge=.4)
    for i, j, k in stack:
        for q in range(k):
            a = rr.uniform(-.16, .16)
            px, py, pz = x+i*s*1.12+rr.uniform(-.035, .035), y+j*s*.8, z+q*.20
            b.box(px, py, pz, s*.94, s*.64, .13, w, rz=a)
            if q == k-1:             # 맨 위 상자는 열려 있다
                tray(b, px, py, pz+.10, s, s*.72, '#f5f6f2', .10)
                ice(b, px, py, pz+.16, s*.88, s*.6, seed, 16)
                for f in range(3):
                    lay_fish(b, px, py-s*.18+f*s*.18, pz+.18, s*.72, .05, '#2a6e9a')
            else:
                b.box(px, py, pz+.135, s*1.04, s*.74, .055, mat('#a9cfe0' if q % 2 else '#fbfbf6', .75, vary=.05, edge=.4), rz=a)
            if (i+q+seed) % 2:
                b.box(px, py-s*.345, pz+.04, s*.5, .012, .07, mat('#2f86cf' if q % 2 else '#e8503c', .6, vary=0), rz=a)


def cart(x, y, z, rz=0.0):
    """짐수레: 파란 통을 실은 두 바퀴 손수레."""
    st = mat('#3a4046', .4, metal=.5, vary=.05, edge=.45)
    with group(at(x, y, z, rz)):
        with Bits(0) as b:
            for q in (-1, 1):
                b.cyl((-.26, q*.16, .12), (.50, q*.16, .12), .016, st)
                b.cyl((.50, q*.16, .12), (.74, q*.16, .52), .016, st)
            b.cyl((.74, -.16, .52), (.74, .16, .52), .018, st)
            for k in range(5):
                b.cyl((-.24+k*.18, -.16, .12), (-.24+k*.18, .16, .12), .012, st)
        for q in (-1, 1):
            cyl(-.02, q*.18-.025*q, .10, .10, .05, mat('#23262a', .8, vary=.05), n=16, rot=(-q*pi/2, 0, 0))
            cyl(-.02, q*.20-.02*q, .10, .05, .05, mat('#d7dade', .4, metal=.4, vary=0), n=12, rot=(-q*pi/2, 0, 0))
        tub(-.05, 0, .14, .17, .3, '#1f78cc', '#a5d4e2')
        tub(.28, 0, .14, .14, .24, '#1f78cc', '#a5d4e2')


# ------------------------------------------------------------------ 파라솔
def umbrella(x, y, z, r=.62, h=1.35, c1='#fbf8f0', c2='#e2402f', tx=.0, ty=.0, n=12):
    """줄무늬 파라솔: 살 사이가 처진 천, 물결 드림, 살과 꼭지."""
    pole = mat('#eef0ee', .4, metal=.2, vary=0, edge=.3)
    cyl(x, y, z, .13, .07, mat('#8d9398', .8, vary=.1), n=12)
    beam((x, y, z), (x, y, z+h), .022, pole)
    R = Matrix.Translation((x, y, z+h)) @ Matrix.Rotation(ty, 4, 'X') @ Matrix.Rotation(tx, 4, 'Y')
    rise = r*.42

    def P(u, a):
        k = (a*n/(2*pi)) % 1
        dip = .035*r*math.sin(pi*k)*u
        return Vector((r*u*math.cos(a), r*u*math.sin(a), rise*(1-u**1.5)-dip))
    for m, pick in ((mat(c1, .7, vary=.05, edge=.15, dirt=.35), 0), (mat(c2, .65, vary=.06, edge=.15, dirt=.35), 1)):
        vs, fs = [], []
        for i in range(n):
            if i % 2 != pick:
                continue
            for q in range(4):
                a0, a1 = 2*pi*(i+q/4)/n, 2*pi*(i+(q+1)/4)/n
                for j in range(5):
                    k = len(vs)
                    vs += [R @ P(j/5, a0), R @ P((j+1)/5, a0), R @ P((j+1)/5, a1), R @ P(j/5, a1)]
                    fs.append((k, k+1, k+2, k+3))
                e0, e1 = P(1, a0), P(1, a1)
                d = lambda f: Vector((0, 0, -.075*r*(1+.9*math.sin(pi*f))))
                k = len(vs)
                vs += [R @ e0, R @ (e0+d(q/4)), R @ (e1+d((q+1)/4)), R @ e1]
                fs.append((k, k+1, k+2, k+3))
        mesh(vs, fs, m)
    for i in range(n):
        a = 2*pi*i/n
        tube([tuple(R @ (P(u, a)+Vector((0, 0, .004)))) for u in (0, .4, .7, 1)], .007, mat('#d9d5c8', .5, vary=0), res=1, smooth=False)
    p = R @ Vector((0, 0, rise))
    ball(p.x, p.y, p.z+.02, .04, mat(c2, .4, vary=0), 1, 1, 1.4, sub=2)


# ------------------------------------------------------------------ 자갈치 아지매와 손님
def ajimae(x, y, z, face=-pi/2, scarf='#e8437a', top='#7b4bb0', apron='#f6c92e', seed=1, pose='work', h=.84):
    """머릿수건을 쓰고 고무 앞치마와 장화, 고무장갑을 낀 시장 사람."""
    folk(x, y, z, h, top, '#4a4f5c', seed, face, pose, apron=apron, hair='#2b211c')
    s = h/1.6
    with group(at(x, y, z, face+pi/2, s)):
        m = mat(scarf, .7, vary=.12, scale=16, edge=.25)
        ball(0, .075, 1.545, .222, m, 1.0, 1.0, .88, sub=3)
        for k in range(9):
            a, u = k*2.4, .35+.075*k
            sn = math.sqrt(1-u*u)
            ball(.224*sn*math.cos(a), .075+.22*sn*math.sin(a), 1.545+.195*u, .028, mat('#fff6e4', .6, vary=0), 1, 1, .6, sub=1)
        beam((-.05, .24, 1.42), (-.13, .33, 1.24), .05, m, r2=.09)
        beam((.05, .24, 1.42), (.12, .34, 1.26), .05, m, r2=.09)
        with Bits(.01) as b:
            ap, bt = mat(apron, .3, vary=.08, coat=.5, edge=.4), mat(apron, .35, vary=.05, coat=.3, edge=.4)
            b.box(0, -.205, .98, .24, .03, .2, ap)
            for q in (-1, 1):
                b.cyl((q*.1, -.01, .05), (q*.095, 0, .42), .105, bt, .115, n=10)
                b.box(q*.1, -.07, 0, .15, .28, .11, bt)
                b.cyl((q*.11, -.2, 1.16), (q*.13, .0, 1.24), .02, ap, n=5)
            if pose == 'work':
                for q in (-1, 1):
                    b.cyl((q*.18, -.24, .87), (q*.165, -.40, .80), .058, mat('#ef4e4a', .4, vary=.05), .062, n=7)


def number(b, x, y, z, n=1, w=.15):
    """노란 번호판: 숫자 대신 점."""
    b.cyl((x, y, z), (x, y, z+.34), .010, mat('#5a5f63', .5, vary=0), n=5)
    b.box(x, y-.01, z+.30, w, .02, .17, mat('#ffd22e', .5, vary=.03, edge=.3))
    for k in range(n):
        b.box(x+(k-(n-1)/2)*.042, y-.026, z+.365, .026, .01, .045, mat('#1d2a3a', .5, vary=0, edge=0, dirt=0))


# ------------------------------------------------------------------ 좌판
def table(b, x, w, d=.80, y=-1.32, c='#2a7bc4', skirt=None):
    """앞으로 기운 좌판 다리와 천막천 치마."""
    m = mat(c, .5, vary=.08, edge=.4)
    b.box(x, y, QZ, w, d*.9, .30, m)
    b.box(x, y, QZ+.30, w+.06, d, .04, mat('#d9dcdb', .3, metal=.3, vary=.08, edge=.4))
    k = int(w/.12)
    for i in range(k):
        b.box(x-w/2+(i+.5)*w/k, y-d*.45-.012, QZ+.02, w/k*.5, .02, .27, mat(skirt or '#f4f6f4', .6, vary=.04))
    return QZ+.34


def stall_fish(x, y=-1.32):
    """고등어와 갈치: 얼음 위에 가지런히."""
    with Bits(.004) as b:
        z = table(b, x, 1.42, y=y)
        tray(b, x-.36, y, z, .70, .74, '#2f86cf')
        ice(b, x-.36, y, z+.07, .64, .68, 1, 60)
        for i in range(5):
            lay_fish(b, x-.36+(i % 2)*.03, y-.26+i*.13, z+.09, .58, .05*(-1)**i, ('#235f8c', '#2a6e9a')[i % 2], '#f2f7f8', .25)
        tray(b, x+.38, y, z, .72, .74)
        ice(b, x+.38, y, z+.07, .66, .68, 2, 60)
        for i in range(5):
            hairtail(b, x+.38, y-.26+i*.13, z+.095, .66, .02*(-1)**i, i)
        number(b, x-.02, y+.36, z, 2)


def stall_tank(x, y=-1.32):
    """활어 수조: 맑은 물과 돔, 파란 호스."""
    gl = mat('#cfeef4', .05, vary=.03, alpha=.26, spec=.6, edge=.2, dirt=0)
    wt = mat('#a8e4ee', .05, vary=.08, scale=5, alpha=.20, edge=0, dirt=0)
    al = mat('#dfe4e6', .35, metal=.4, vary=.04, edge=.4)
    with Bits(.004) as b:
        z = table(b, x, 1.36, y=y, c='#2a7bc4', skirt='#8fc9e6')-.06
        for s, cs in ((-1, (('#ee5a44', '#ffc9b4'), ('#ee5a44', '#ffc9b4'), ('#4d5f6c', '#eef4f4'))), (1, (('#43545c', '#e6eee0'), ('#f0a83a', '#fff0cf'), ('#43545c', '#e6eee0')))):
            cx = x+s*.34
            b.box(cx, y, z, .64, .68, .20, mat('#7fcfe0', .4, vary=.1))
            for q in (-1, 1):
                for r in (-1, 1):
                    b.box(cx+q*.315, y+r*.335, z, .025, .025, .40, al)
                b.box(cx, y+q*.335, z+.385, .65, .025, .022, al)
                b.box(cx+q*.315, y, z+.385, .025, .69, .022, al)
            for k, (bk, bl) in enumerate(cs):
                lay_fish(b, cx+(-.05, .05, -.02)[k], y-.21+k*.20, z+.285, .46, (.25, 2.95, -.2)[k], bk, bl, .42)
        number(b, x, y+.29, z+.28, 1)
    for s in (-1, 1):
        box(x+s*.34, y, z+.20, .61, .65, .145, wt, 0)
        box(x+s*.34, y-.33, z+.03, .62, .008, .35, gl, 0)
        hs = mat('#1f6fd0', .35, vary=.05, coat=.3, edge=.4)
        tube([(x+s*.34, y+.05, z+.28), (x+s*.36, y+.10, z+.52), (x+s*.55, y+.28, z+.46), (x+s*.66, y+.34, z+.1), (x+s*.6, y+.3, QZ+.03)], .022, hs)
        for k in range(5):                            # 물거품
            ball(x+s*.34+.05*math.cos(k*2.4), y+.05+.05*math.sin(k*2.4), z+.35, .024, mat('#ffffff', .3, vary=0), sub=1)


def stall_octo(x, y=-1.32):
    """문어와 꽃게."""
    with Bits(.004) as b:
        z = table(b, x, 1.40, y=y, c='#d2412f', skirt='#fff4e4')
        tray(b, x-.36, y, z, .70, .74, '#f4f4ee')
        ice(b, x-.36, y, z+.05, .64, .68, 4, 50)
        tray(b, x+.37, y, z, .70, .74, '#f2c230')
        ice(b, x+.37, y, z+.05, .64, .68, 5, 50)
        for i in range(5):
            crab(b, x+(.21, .53, .37, .21, .53)[i], y+(-.17, -.19, .05, .24, .24)[i], z+.07, .098, .25*(-1)**i, '#e4602f' if i % 3 else '#cf4527')
        number(b, x, y+.37, z, 3)
    octopus(x-.44, y+.10, z+.06, .19, 3, '#c23a2c')
    octopus(x-.24, y-.18, z+.06, .15, 5, '#d85a42')


def stall_shell(x, y=-1.32):
    """멍게와 조개와 새우: 빨간 소쿠리."""
    with Bits(.003) as b:
        z = table(b, x, 1.42, y=y, c='#2f9c86', skirt='#fff4e4')
        for i, (it, n) in enumerate(((squirt, 17), (clam, 50), (shrimp, 44))):
            cx = x-.47+i*.47
            basket(b, cx, y-.10, z, .245, .11, '#d8382c' if i != 1 else '#2f7fd0')
            mound(b, cx, y-.10, z+.07, .19, .19, .10, it, n, i+3)
        number(b, x+.24, y+.32, z, 2)
        number(b, x-.24, y+.32, z, 1)
        for k in range(3):                            # 뒷줄의 작은 그릇
            tray(b, x-.50+k*.5, y+.28, z, .36, .18, '#f4f4ee', .07)
            for q in range(3):
                lay_fish(b, x-.60+k*.5+q*.10, y+.28, z+.05, .17, 1.45, ('#e07a5a', '#5b6b7c', '#d9a441')[k], '#fbe9dc', .4)


def dry_rack(x, y=-1.32):
    """마른 생선 걸대와 오징어."""
    wd = mat('#b98650', .75, vary=.2, edge=.4)
    with Bits(.003) as b:
        for s in (-1, 1):
            b.cyl((x+s*.5, y, QZ), (x+s*.5, y+.1, QZ+1.0), .025, wd)
        for k in (.62, .96):
            b.cyl((x-.55, y+.06+k*.04, QZ+k), (x+.55, y+.06+k*.04, QZ+k), .014, wd)
            for i in range(7):
                xx = x-.44+i*.147
                if k > .8:
                    m = mat('#e9b184', .6, vary=.15, edge=.3)
                    b.quad([(xx-.045, y+.05, QZ+k-.02), (xx-.05, y+.04, QZ+k-.17), (xx+.05, y+.04, QZ+k-.17), (xx+.045, y+.05, QZ+k-.02), (xx, y+.06, QZ+k+.04)], m)
                    for q in range(4):
                        b.cyl((xx-.035+q*.023, y+.04, QZ+k-.17), (xx-.045+q*.03, y+.03, QZ+k-.28), .008, m, n=4)
                else:
                    m = mat('#c9a468' if i % 2 else '#d9bd84', .5, vary=.2, edge=.3)
                    b.quad([(xx, y+.04, QZ+k), (xx-.045, y+.03, QZ+k-.12), (xx-.02, y+.03, QZ+k-.27), (xx-.04, y+.03, QZ+k-.34), (xx+.04, y+.03, QZ+k-.34), (xx+.02, y+.03, QZ+k-.27), (xx+.045, y+.03, QZ+k-.12)], m)


# ------------------------------------------------------------------ 배
def hull(L, B, H, bands, deck='#c99a63', sheer=.45, rail='#ffffff', dz=.66):
    """뱃머리가 들린 선체. bands: 아래부터 (v0, v1, 색). 원점은 물 높이, +X가 뱃머리."""
    def W_(u):
        return B/2*(1-max(0, (u-.45)/.55)**2.3)*(.86+.14*min(1, u/.2))

    def T(u):
        return H*(1+sheer*max(0, (u-.45)/.55)**2+.10*max(0, .25-u)*4)

    def S(s, inn=0.0):
        def f(u, v):                                  # v 0 물밑 ~ 1 뱃전
            w = max(0, W_(u)*(.72+.28*v**.8)-inn)
            X = -L/2+L*u*(1+.0)+(.10*L*(v-.4)*max(0, (u-.6)/.4)**1.5)
            return (X, s*w, -.10+(T(u)+.10)*v)
        return f
    for s in (-1, 1):
        for v0, v1, c in bands:
            surface(S(s), 26, 4, mat(c, .32, vary=.07, coat=.35, edge=.4), uv=(0, 1, v0, v1))
        surface(lambda u, v, s=s: S(s, .03)(u, .72+.28*v), 26, 2, mat('#d9d3c4', .6, vary=.08))
    N = 26
    top = [S(-1)(i/N, 1) for i in range(N+1)]+[S(1)(i/N, 1) for i in range(N, -1, -1)]
    tube(top, .026, mat(rail, .4, vary=.04, edge=.4), closed=True, res=1, smooth=False)
    st = [S(-1)(0, v/4) for v in range(5)]+[S(1)(0, v/4) for v in range(4, -1, -1)]
    mesh(st, [tuple(range(10))], mat(bands[1][2] if len(bands) > 1 else bands[0][2], .35, vary=.07, coat=.3))
    dk = [S(-1, .03)(i/N, .74 if dz < .8 else .9) for i in range(N+1)]+[S(1, .03)(i/N, .74 if dz < .8 else .9) for i in range(N, -1, -1)]
    zd = H*dz
    mesh([(a, b, max(zd, zd+(c-zd)*.6)) for a, b, c in dk], [(i, i+1, 2*N-i, 2*N+1-i) for i in range(N)], planks(deck, '#7a5230', .07, 'x'))
    return zd, S


def tyre(x, y, z, r=.10, rot=(pi/2, 0, 0)):
    with group(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[0], 4, 'X')):
        tube([(r*.72*math.cos(a), r*.72*math.sin(a), 0) for a in [2*pi*i/16 for i in range(16)]], r*.32, mat('#2c3036', .8, vary=.15, edge=.45), closed=True, res=2, smooth=False)


def fishing_boat(x, y, L=2.5, rz=0.0, body='#2f78b8', stripe='#ffffff', roof='#e8503c', lit=False, seed=1, net='#3fa58c'):
    """오징어잡이 어선: 집어등 줄, 조타실, 돛대, 그물과 부표, 옆구리의 타이어."""
    B, H = L*.33, L*.15
    wh, st = mat('#f6f4ec', .45, vary=.05, edge=.4), mat('#d9dee0', .35, metal=.3, vary=.03, edge=.35)
    dkgl = mat('#29495a', .1, vary=.1, coat=.4)
    rr = random.Random(seed)
    with group(at(x, y, .0, rz)):
        zd, S = hull(L, B, H, ((0, .34, '#a83a2c'), (.34, .80, body), (.80, 1, stripe)))
        hx = -L*.20
        with Bits(.012) as b:
            b.box(hx, 0, zd, L*.26, B*.60, L*.15, wh)
            b.box(hx+L*.03, 0, zd+L*.15, L*.17, B*.52, L*.13, wh)
            for q in (-1, 1):
                for k in range(3):
                    b.box(hx-L*.02+k*L*.05, q*B*.262, zd+L*.19, L*.038, .012, L*.06, dkgl)
                for k in range(2):
                    b.box(hx-L*.05+k*L*.1, q*B*.302, zd+L*.05, L*.05, .012, L*.05, dkgl)
                b.box(hx+L*.117, q*B*.13, zd+L*.19, .012, B*.2, L*.07, dkgl)
            b.box(hx+L*.03, 0, zd+L*.28, L*.21, B*.62, .035, mat(roof, .45, vary=.06, edge=.45))
            b.box(hx-L*.10, 0, zd+L*.15, L*.07, B*.62, .03, mat(roof, .45, vary=.06, edge=.45))
            b.box(hx-L*.02, B*.12, zd+L*.29, L*.05, L*.05, L*.06, wh)
            # 고기 상자
            for k in range(3):
                b.box(L*.06+k*.02, -B*.16+k*.14, zd, .24, .16, .09, mat(('#f2c230', '#e8503c', '#2f86cf')[k], .5, vary=.06, edge=.4))
            for a in (-L*.40, L*.30):                 # 돛대
                b.cyl((a, 0, zd), (a, 0, zd+L*.44), .022, st, .016)
                b.box(a, 0, zd+L*.40, .03, B*.7, .03, st)
            for q in (-1, 1):
                b.cyl((-L*.40, q*B*.33, zd+L*.41), (L*.30, q*B*.33, zd+L*.41), .010, st, n=5)
            b.cyl((L*.30, 0, zd+L*.44), (L*.49, 0, H*1.45), .006, st, n=4)
            b.cyl((-L*.40, 0, zd+L*.44), (L*.30, 0, zd+L*.44), .006, st, n=4)
        bulb = mat('#fff3c4' if lit else '#eef4f2', .12, vary=0, glow=3.4 if lit else 0, coat=.5, edge=.2, dirt=.3)
        cap = mat('#5f686d', .5, vary=.05)
        for q in (-1, 1):
            for i in range(9):
                px = -L*.37+i*L*.64/8
                ball(px, q*B*.33, zd+L*.41-.085, .046, bulb, .85, .85, 1.25, sub=2)
                cyl(px, q*B*.33, zd+L*.41-.045, .024, .04, cap, n=7)
        # 그물 더미와 부표
        nm = mat(net, .9, vary=.4, scale=16, bump=1, bscale=40, edge=.3)
        ball(L*.19, B*.1, zd+.03, .20, nm, 1.25, 1, .55, sub=4, rough=.35, seed=seed, freq=4)
        ball(-L*.36, -B*.08, zd+.02, .14, nm, 1, 1.3, .6, sub=4, rough=.35, seed=seed+2, freq=4)
        for k in range(5):
            ball(L*.13+k*.07, B*.1+.09*math.sin(k*2.2), zd+.14, .042, mat(('#ff7a2e', '#ffd34d')[k % 2], .4, vary=.03, coat=.3), sub=2)
        for k in range(4):
            u = .16+k*.17
            p = S(-1)(u, .72)
            tyre(p[0], p[1]-.02, p[2]-.02, .085)
        ball(L*.42, 0, H*1.18, .05, mat('#ff7a2e', .4, vary=0), sub=2)
        cyl(-L*.40, 0, zd+L*.44, .012, .12, st, n=5)
        mesh([(-L*.40, 0, zd+L*.5), (-L*.40, 0, zd+L*.44), (-L*.40-.16, .02, zd+L*.475)], [(0, 1, 2)], mat('#ffd34d', .6, vary=0))


def cruise(x, y, L=3.7, rz=0.0, lit=False):
    """남색과 흰색의 유람선: 물결 띠, 창 줄, 흰 천막이 늘어선 윗갑판, 앞쪽 조타실."""
    B, H = L*.235, L*.145
    wh, nv = mat('#f7f7f2', .4, vary=.04, edge=.4, coat=.2), mat('#1a2f57', .3, vary=.06, coat=.4)
    gl = mat('#ffb75a' if lit else '#3b6f86', .1, vary=.2, scale=6, glow=.6 if lit else 0, coat=.3)
    rl = mat('#e8ecec', .4, vary=0, edge=.3)
    with group(at(x, y, 0, rz)):
        zd, S = hull(L, B, H, ((0, .22, '#2a62a8'), (.22, .62, '#1a2f57'), (.62, .76, '#3fb4d8'), (.76, 1, '#f7f7f2')), deck='#e6cf9f', sheer=.30, dz=.86)
        for s in (-1, 1):                             # 뱃전에 흐르는 흰 물결 띠
            f = S(s, -.008)
            surface(lambda u, v: f(.04+.80*u, .34+.16*math.sin(u*2.6)+(.02+.09*math.sin(pi*u))*v), 24, 2, wh)
        z1 = zd+.02
        with Bits(.012) as b:
            b.box(-L*.08, 0, z1, L*.66, B*.80, L*.085, wh)
            b.box(-L*.08, 0, z1+L*.085, L*.70, B*.90, .028, wh)
            for q in (-1, 1):
                for i in range(13):
                    b.box(-L*.385+i*L*.051, q*B*.402, z1+L*.022, L*.036, .012, L*.044, gl)
                b.box(-L*.08, q*B*.403, z1+L*.002, L*.62, .012, .02, mat('#3fb4d8', .4, vary=0))
            z2 = z1+L*.085+.028
            # 조타실
            b.box(L*.215, 0, z2, L*.12, B*.70, L*.075, wh)
            b.box(L*.212, 0, z2+L*.075, L*.15, B*.82, .03, wh)
            for i in range(4):
                b.box(L*.277, -B*.24+i*B*.16, z2+L*.032, .012, B*.12, L*.032, gl)
            for q in (-1, 1):
                for i in range(3):
                    b.box(L*.18+i*L*.036, q*B*.352, z2+L*.032, L*.026, .012, L*.032, gl)
            # 뒤쪽 아치 돛대
            for q in (-1, 1):
                b.box(-L*.385, q*B*.36, z2, L*.03, .05, L*.12, wh, ry=.25)
            b.box(-L*.352, 0, z2+L*.115, L*.05, B*.80, .035, wh)
            b.cyl((L*.21, 0, z2+L*.08), (L*.21, 0, z2+L*.17), .012, rl)
            b.box(L*.21, 0, z2+L*.13, .02, .2, .03, wh)
        # 천막 여섯: 뾰족한 흰 지붕
        cv = mat('#fffdf6', .7, vary=.04, edge=.2, dirt=.4)
        for i in range(6):
            cx, w, d = -L*.30+i*L*.078, L*.036, B*.36
            zt = z2+L*.065
            vs = [(cx-w, -d, zt), (cx+w, -d, zt), (cx+w, d, zt), (cx-w, d, zt), (cx, -d*.5, zt+.15), (cx, d*.5, zt+.15)]
            mesh(vs, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], cv)
            with Bits(0) as b:
                for q in (-1, 1):
                    b.cyl((cx, q*d*.95, z2), (cx, q*d*.95, zt), .009, rl, n=5)
                b.box(cx, -d*.4, z2, .08, .1, .06, mat('#e8703c', .5, vary=.05))
                b.box(cx, d*.3, z2, .08, .1, .06, mat('#e8703c', .5, vary=.05))
        railing([(-L*.42, -B*.43), (L*.14, -B*.43)], z2, .11, rl, .13, .007)
        railing([(-L*.42, B*.43), (L*.14, B*.43)], z2, .11, rl, .13, .007)
        P = [S(-1, .02)(u, 1) for u in (.72, .8, .88, .95, .995)]
        railing([(p[0], p[1], p[2]) for p in P], 0, .12, rl, .13, .007)
        P = [S(1, .02)(u, 1) for u in (.72, .8, .88, .95, .995)]
        railing([(p[0], p[1], p[2]) for p in P], 0, .12, rl, .13, .007)
        for u in (.2, .4, .6):
            p = S(-1)(u, .45)
            tyre(p[0], p[1]-.02, p[2], .07)


# ------------------------------------------------------------------ 부두
def wet():
    """물 뿌린 시장 바닥: 큰 판, 젖어 번들거리는 얼룩."""
    m, nt, b = blank_mat('wet', .7, .5)
    L = nt.links.new
    P = coords(nt)
    t = nt.nodes.new('ShaderNodeTexBrick')
    t.offset = .5
    for k, v in (('Scale', 1), ('Brick Width', .8), ('Row Height', .52), ('Mortar Size', .012), ('Mortar Smooth', .2), ('Bias', 0)):
        t.inputs[k].default_value = v
    t.inputs['Color1'].default_value = hexc('#d6cab2')
    t.inputs['Color2'].default_value = hexc('#c5b89f')
    t.inputs['Mortar'].default_value = hexc('#8f8570')
    L(P, t.inputs['Vector'])
    col = mixc(nt, 1.0, t.outputs['Color'], ramp(nt, noise_node(nt, P, 2.6, 6), (.3, (.78, .77, .74)), (.7, (1.1, 1.08, 1.05))), 'MULTIPLY')
    pud = ramp(nt, noise_node(nt, P, 1.15, 4, .5), (.50, (0, 0, 0)), (.56, (1, 1, 1)))
    col = mixc(nt, pud, col, mixc(nt, .55, col, '#7d959a'))
    L(aged(nt, col, .2, .55), b.inputs['Base Color'])
    r = nt.nodes.new('ShaderNodeMapRange')
    r.inputs['To Min'].default_value = .72
    r.inputs['To Max'].default_value = .06
    L(pud, r.inputs['Value'])
    L(r.outputs[0], b.inputs['Roughness'])
    return m


def quay():
    out = [(-4.68, QF+.12), (-4.56, QF), (4.56, QF), (4.68, QF+.12)]
    out += [p for p in rounded(9.36, 9.5, .85, 8) if p[1] > 0][:9]
    out += [p for p in rounded(9.36, 9.5, .85, 8) if p[1] > 0][9:]
    conc = brick('#b9b0a0', '#a89e8d', '#7b7365', .9, .3, .012, dirt=.6)
    prism(out, -.2, QZ+.2, conc, .02, top=wet())
    with Bits(.012) as b:
        cp = mat('#dcd3c0', .85, vary=.15, scale=5, edge=.4)
        for i in range(15):                           # 앞 갓돌: 노란 줄 둘레
            b.box(-4.35+i*.6215, QF+.06, QZ-.05, .60, .20, .075, cp if i % 2 else mat('#f0c03a', .7, vary=.12, edge=.4))
        fd = mat('#2c3137', .8, vary=.1, edge=.4)
        for i in range(8):
            b.box(-3.9+i*1.11, QF-.05, .02, .12, .10, .42, fd)
        for x in (-1.0, 3.2):                         # 쇠사다리
            for q in (-.09, .09):
                b.cyl((x+q, QF-.04, -.05), (x+q, QF-.04, QZ+.1), .012, mat('#e0862e', .5, vary=.1))
            for k in range(4):
                b.cyl((x-.09, QF-.04, .06+k*.12), (x+.09, QF-.04, .06+k*.12), .010, mat('#e0862e', .5, vary=.1))
    for x in (-3.35, -1.68, 0, 1.65):
        tyre(x, QF-.05, .24, .16)


def bollard(x, y):
    m = mat('#30363d', .5, metal=.3, vary=.1, edge=.45)
    cyl(x, y, QZ, .085, .14, m, r2=.06, n=14)
    ball(x, y, QZ+.16, .09, m, 1, 1, .55, sub=2)


def rope(a, b, sag=.16):
    A, B = Vector(a), Vector(b)
    tube([tuple(A.lerp(B, t)-Vector((0, 0, sag*4*t*(1-t)))) for t in (0, .25, .5, .75, 1)], .015, mat('#e8d6a6', .8, vary=.1), res=1)


def bulbs(a, b, n, sag=.22, lit=True):
    A, B = Vector(a), Vector(b)
    P = lambda t: A.lerp(B, t)-Vector((0, 0, sag*4*t*(1-t)))
    tube([tuple(P(k/12)) for k in range(13)], .010, mat('#4a443e', .7, vary=0), res=1, smooth=False)
    m = mat('#ffdf96', .3, vary=0, glow=3.2)
    for i in range(n):
        p = P((i+.5)/n)
        cyl(p.x, p.y, p.z-.05, .02, .05, mat('#3b4046', .6, vary=0), n=6)
        ball(p.x, p.y, p.z-.085, .045, m, sub=2)


def bag(b, x, y, z, c='#1d1f24'):
    m = mat(c, .3, vary=.1, coat=.4, edge=.4)
    b.box(x, y, z, .11, .08, .13, m, taper=.75)


def build(t):
    floor(sea('#0b5550', '#17837a', '#62c4b0', foam=.72, crest=.42, reach=1.1))
    quay()
    building(t >= 3)
    for x, y in ((-3.95, QF+.22), (-.95, QF+.22), (.72, QF+.22), (3.85, QF+.22)):
        bollard(x, y)
    # ---- 0단계: 좌판 셋과 어선 하나
    red, blue, wh = '#e2402f', '#2478c8', '#fbf8f0'
    stall_fish(-3.25)
    umbrella(-3.45, -.42, QZ, .66, 1.42, wh, red, -.10, .10)
    ajimae(-3.05, -.80, QZ, scarf='#e8437a', top='#7b4bb0', apron='#f6c92e', seed=1)
    stall_octo(-1.05)
    umbrella(-.98, -.42, QZ, .60, 1.36, wh, blue, .08, .12)
    ajimae(-1.25, -.80, QZ, scarf='#ffd34d', top='#d9483c', apron='#f58ab0', seed=2)
    stall_shell(.95)
    umbrella(1.05, -.42, QZ, .58, 1.32, '#ffe9a8', '#f0a02e', -.06, .14)
    ajimae(.72,  -.80, QZ, scarf='#5fc2e6', top='#3f8f6a', apron='#f6c92e', seed=3)
    fishing_boat(-2.75, -3.35, 2.75, .10, lit=t >= 3, seed=1)
    rope((-1.55, -3.15, .5), (-.95, QF+.22, QZ+.13))
    with Bits(.006) as b:
        crates(b, 4.05, -.55, QZ, 3, ((0, 0, 3),))
    if t >= 1:
        stall_tank(2.95)
        umbrella(3.05, -.42, QZ, .66, 1.45, wh, red, .10, .08)
        ajimae(2.75, -.80, QZ, scarf='#f28a3c', top='#4a78c4', apron='#f58ab0', seed=4)
        folk(-2.12, -1.35, QZ, .84, '#3f9c8a', '#d9cdb4', 11, face=pi/2+.5, bag='#f2b632')
        folk(1.98, -1.30, QZ, .84, '#f4f1e6', '#3b5c94', 12, face=pi/2-.4, long=True)
        seabird(-.55, -4.15, 1.0, .62, 1.3)
        with Bits(.006) as b:
            bag(b, -2.32, -1.42, QZ+.12)
            bag(b, 2.17, -1.36, QZ+.12, '#e8503c')
        buoy(-4.35, -2.75, .06, .11, '#ff7a2e')
        buoy(-4.1, -4.35, .06, .10, '#ffd34d')
        tub(-4.28, -.95, QZ, .20, .24)
    if t >= 2:
        cruise(1.95, -3.62, 3.9, -.03, t >= 3)
        rope((3.2, -3.2, .55), (3.85, QF+.22, QZ+.13))
        cart(-4.15, -1.62, QZ, .2)
        with Bits(.006) as b:
            crates(b, -2.35, -.35, QZ, 5, ((0, 0, 2), (.2, -1, 1)), .36)
            crates(b, .02, -.42, QZ, 6, ((0, 0, 3),), .34)
        folk(-.12, -1.42, QZ, .84, '#e9654f', '#4a4f5c', 13, face=pi/2+.2, hat='#f4efe2')
        folk(.12, -1.62, QZ, .60, '#ffd34d', '#3b5c94', 14, face=pi/2+.1)
        tub(4.2, -1.15, QZ, .18, .18, '#d8382c', '#d7e6ea') if t < 3 else None
    if t >= 3:
        for a, c in (((-4.45, -1.72), (-2.1, -1.72)), ((-2.1, -1.72), (.1, -1.72)), ((.1, -1.72), (2.05, -1.72)), ((2.05, -1.72), (4.45, -1.72))):
            bulbs((*a, QZ+1.62), (*c, QZ+1.62), 7)
        for x in (-4.45, -2.1, .1, 2.05, 4.45):
            beam((x, -1.72, QZ), (x, -1.72, QZ+1.66), .018, mat('#3f5a5e', .4, vary=0, edge=.3))
        dry_rack(4.02, -1.15)
        folk(1.75, -.72, QZ, .84, '#8f6bc0', '#3f434d', 16, face=-pi/2+.6, pose='wave')
        folk(-2.0, -.9, QZ, .84, '#5d8fd0', '#4a4038', 17, face=-pi/2-.5, hat='#c9a46a')
        folk(-2.75, .28, QZ, .84, '#f2efe6', '#5b6b8c', 21, face=-.4, pose='walk', bag='#e8503c')
        folk(1.62, .22, QZ, .84, '#ef8f5a', '#3c4660', 22, face=pi-.3, pose='walk', long=True)
        folk(.05, .12, QZ, .80, '#6fb3d8', '#d9cdb4', 23, face=-pi/2+.3, hat='#f4efe2')
        folk(3.62, -1.72, QZ, .84, '#e8d9b8', '#4a5f86', 24, face=pi/2+.8)
        with Bits(.003) as b:
            for i, (it, n) in enumerate(((clam, 34), (squirt, 12))):
                basket(b, (2.02, -2.18)[i], (-1.62, -1.70)[i], QZ, .19, .10, ('#2f7fd0', '#d8382c')[i])
                mound(b, (2.02, -2.18)[i], (-1.62, -1.70)[i], QZ+.05, .14, .14, .09, it, n, 9+i)
        umbrella(-2.2, .02, QZ, .42, 1.25, wh, '#2f9c86', .0, .12)
        umbrella(2.02, .02, QZ, .42, 1.25, wh, blue, .0, .12)
        with Bits(.003) as b:                         # 고기를 물고 달아나는 갈매기
            lay_fish(b, -.26, -4.47, 1.0, .36, .72, '#2f6f98')
        seabird(-3.95, .3, 5.7, .55, .8)
