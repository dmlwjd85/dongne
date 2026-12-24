"""5 을숙도: 갈대밭에 둘러싸인 얕은 물에 고니가 내려앉는다. 나무다리와 탐조대, 물가 뒤로 떠 있는 상자 같은 에코센터."""
from fine import *


# ------------------------------------------------------------------ 깃털과 고니
def tuck(x, y, inset=.27):
    """둥근 모서리 칸 안으로 밀어 넣는다."""
    a, b, r = W/2-inset, D/2-inset*1.28, 1.0-inset*.5
    x, y = max(-a, min(a, x)), max(-b, min(b, y))
    dx, dy = abs(x)-(a-r), abs(y)-(b-r)
    if dx > 0 and dy > 0:
        q = math.hypot(dx, dy)
        if q > r:
            x, y = math.copysign(a-r+dx*r/q, x), math.copysign(b-r+dy*r/q, y)
    return x, y


def loft(pts, radii, m, n=14, flat=1.0, res=5):
    """점을 부드럽게 잇는, 굵기가 바뀌는 관."""
    P = [Vector(p) for p in pts]
    C, R = [], []
    for i in range(len(P)-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
        for k in range(res):
            t = k/res
            C.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
            R.append(radii[i]+(radii[i+1]-radii[i])*t)
    C.append(P[-1])
    R.append(radii[-1])
    vs = []
    for i, p in enumerate(C):
        t = (C[min(len(C)-1, i+1)]-C[max(0, i-1)]).normalized()
        s = Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))
        s = (s-t*s.dot(t)).normalized()
        u = t.cross(s)
        vs.extend(p+(s*math.cos(2*pi*k/n)*flat+u*math.sin(2*pi*k/n))*R[i] for k in range(n))
    N = len(C)
    fs = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(N-1) for k in range(n)]
    fs += [tuple(range(n-1, -1, -1)), tuple((N-1)*n+k for k in range(n))]
    return mesh(vs, fs, m, smooth=True)


class Quills:
    """깃털 여럿을 한 그물로."""

    def __init__(self):
        self.v, self.f = [], []

    def add(self, p, d, nrm, L, w, curl=.06):
        p, d = Vector(p), Vector(d).normalized()
        nrm = Vector(nrm)
        nrm = (nrm-d*nrm.dot(d)).normalized()
        s = d.cross(nrm)
        n = len(self.v)
        for t, k in ((0, .45), (.35, .92), (.7, 1.0), (.9, .66), (1.0, .16)):
            c = p+d*L*t+nrm*(curl*L*(t-.2)*t)
            for q in (-1, 0, 1):
                self.v.append(c+s*q*w*.5*k+nrm*(.09*w if not q else 0))
        for i in range(4):
            for q in (0, 1):
                a = n+i*3+q
                self.f.append((a, a+1, a+4, a+3))

    def done(self, m):
        return mesh(self.v, self.f, m)


def feather_mats(young=False):
    c = '#e2e3df' if not young else '#b9b0a6'
    return mat(c, .6, vary=.025, edge=.12, dirt=.42 if not young else .5), (isles(('#eceeea', '#d3d8d8', '#e6e6de', '#dcdfdb', '#f0f0ea'), .6, .2, name='quill') if not young else isles(('#b3a99f', '#9b9188', '#c2b9af'), .7, .2, name='quill'))


def swan_head(p, up, fwd, s, young, w):
    """머리와 부리: 노란 밑동에 검은 끝."""
    p, f = Vector(p), Vector(fwd).normalized()
    ball(p.x, p.y, p.z, .098*s, w, 1.28, .86, .92, sub=3, rot=(0, -math.asin(f.z), math.atan2(f.y, f.x)))
    yel, blk = mat('#f6b51d' if not young else '#d9a79b', .45, vary=.03, edge=.15, dirt=.3), mat('#23262a', .4, vary=0, edge=.1)
    b0, b1, b2 = p+f*.07*s, p+f*.17*s-Vector((0, 0, .012*s)), p+f*.285*s-Vector((0, 0, .035*s))
    loft([b0, b1], [.066*s, .050*s], yel, 10, 1.0, 3)
    loft([b1-f*.004*s, (b1+b2)/2, b2], [.0505*s, .042*s, .022*s], blk, 10, 1.12, 3)
    side = f.cross(Vector((0, 0, 1))).normalized()
    for q in (-1, 1):
        e = p+f*.055*s+side*q*.072*s+Vector((0, 0, .028*s))
        ball(e.x, e.y, e.z, .014*s, blk, sub=1)


def swan(x, y, z, s=1.0, rz=0.0, young=False, pose='swim'):
    """물에 뜬 고니. 길이 약 1.4s. pose: swim, look(고개를 돌림), feed(부리를 물에)"""
    w, w2 = feather_mats(young)
    with group(at(x, y, z, rz, s)):
        prof = [(-.70, .015, .30, .27), (-.60, .10, .33, .16), (-.45, .19, .37, .02), (-.25, .265, .40, -.06), (0, .30, .40, -.08), (.22, .275, .37, -.08), (.40, .20, .33, -.04), (.50, .10, .27, .04), (.53, .02, .2, .14)]
        N = 18
        vs = []
        for px, hw, zt, zb in prof:
            for k in range(N):
                a = 2*pi*k/N
                vs.append((px, hw*math.cos(a), (zt+zb)/2+(zt-zb)/2*math.sin(a)))
        M = len(prof)
        ob = mesh(vs, [(i*N+k, (i+1)*N+k, (i+1)*N+(k+1) % N, i*N+(k+1) % N) for i in range(M-1) for k in range(N)]+[tuple(range(N)), tuple((M-1)*N+k for k in range(N-1, -1, -1))], w, smooth=True)
        ss = ob.modifiers.new('s', 'SUBSURF')
        ss.levels = 1
        q1 = Quills()
        # 접은 날개: 어깨에서 꼬리 쪽으로 켜켜이
        def W(a, b, sd):                                         # a 앞(0)→뒤(1), b 아래(0)→위(1)
            px = .34-.92*a
            hw = .335*math.sin(pi*min(1, (a*.78+.20)))**.75
            ang = -.12+(1.40+.22*a)*b
            return Vector((px, sd*(hw*math.cos(ang)+.012), .175+.07*a+.262*math.sin(ang)*(1-.05*a))), Vector((-.12+.1*a, sd*math.cos(ang), math.sin(ang)+.10))
        rq = random.Random(5)
        ROW = ((.80, 5, .33, .095, .38, .98), (.68, 6, .31, .10, .26, .98), (.55, 7, .28, .10, .12, 1), (.43, 8, .24, .095, .04, 1), (.32, 8, .20, .09, .0, 1), (.21, 8, .17, .085, .0, 1), (.11, 8, .15, .08, .02, 1), (.02, 7, .13, .075, .08, 1), (-.05, 6, .12, .07, .16, .95))
        for sd in (-1, 1):
            for row, (a0, n, L, wd, b0, b1) in enumerate(ROW):
                for k in range(n):
                    b = min(1, b0+(b1-b0)*(k+.5*(row % 2))/(n-1))
                    a_ = a0+.10*(b-.5)*(1-a0)+rq.uniform(-.015, .015)
                    p, nr = W(a_, b, sd)
                    e, _ = W(min(1.02, a_+L/.92), b, sd)
                    q1.add(p+nr.normalized()*(.006+.0035*(9-row)), (e-p)+Vector((0, 0, .03*a0)), nr, L, wd, .015)
        for i in range(8):                                       # 등 가운데의 깃
            for q in (-2, -1, 0, 1, 2):
                bx = .24-.11*i
                q1.add((bx, q*.058+(.02 if i % 2 else -.02), .452-.010*q*q+.010*i-.0028*i*i*(i > 5)-.62*max(0, bx-.06)), (-1, q*.04, .03+1.1*max(0, bx-.06)), (0, q*.25, 1), .20, .11, .01)
        for k in range(5):                                       # 꼬리깃
            q1.add((-.52, (k-2)*.045, .30), (-1, (k-2)*.16, .24), (.2, 0, 1), .27, .09)
        q1.done(w2)
        ball(-.14, 0, .23, .20, w, 2.2, 1.12, 1.04, sub=3)
        ball(.07, 0, .22, .225, w, 1.22, 1.16, 1.0, sub=3)
        if pose == 'feed':
            nk = [(.36, 0, .20), (.56, 0, .36), (.74, 0, .44), (.88, 0, .34), (.93, 0, .14)]
            hd, fw = (.94, 0, .10), (.25, 0, -1)
        elif pose == 'look':
            nk = [(.34, 0, .20), (.55, 0, .36), (.60, -.01, .62), (.52, -.03, .88), (.52, -.08, 1.06)]
            hd, fw = (.52, -.14, 1.12), (.25, -1, -.10)
        else:
            nk = [(.34, 0, .20), (.57, 0, .36), (.63, 0, .62), (.53, 0, .88), (.56, 0, 1.08), (.63, 0, 1.13)]
            hd, fw = (.665, 0, 1.13), (1, 0, -.18)
        loft(nk, ([.17, .115, .082, .070, .066, .064])[:len(nk)], w, 14)
        swan_head(hd, None, fw, 1.0, young, w)


def spread_wing(P, up, side, n=11, L=(.30, .62), w2=None, w=None):
    """펼친 날개. P(u,v): u 어깨→끝, v 앞전→뒷전"""
    surface(lambda u, v: P(u, v*.55), 16, 4, w, .035)
    q = Quills()
    for row, (v0, nn, ln, wd) in enumerate(((.10, 13, .22, .15), (.30, 12, .26, .16))):                 # 덮깃
        for i in range(nn):
            u = .04+.90*(i+.5*row)/nn
            p, e = P(u, v0), P(u, v0+.4)
            nr = (P(min(1, u+.03), v0)-P(u-.03, v0)).cross(P(u, v0+.05)-P(u, v0))*side
            q.add(p+nr.normalized()*.03, e-p, nr, ln, wd*.8, -.03)
    N = n+8
    for i in range(N):                                           # 둘째날개깃과 부챗살 같은 첫째날개깃
        u = .04+.96*i/(N-1)
        p = P(min(.985, u), .42)
        tip = P(min(1.0, u), 1.05+.35*max(0, u-.55))
        if u > .72:
            tip = tip+(P(1, .3)-P(.8, .3)).normalized()*(u-.72)*1.5
        nr = (P(min(1, u+.03), .4)-P(max(0, u-.03), .4)).cross(P(u, .5)-P(u, .4))*side
        d = tip-p
        q.add(p-nr.normalized()*.004, d, nr, d.length, .115, .02)
    q.done(w2)


def swan_flap(x, y, z, s=1.0, rz=0.0, lift=.95):
    """몸을 세우고 두 날개를 활짝 편 고니."""
    w, w2 = feather_mats()
    with group(at(x, y, z, rz, s)):
        loft([(-.62, 0, .10), (-.40, 0, .14), (-.10, 0, .30), (.14, 0, .52), (.27, 0, .74)], [.06, .20, .285, .25, .13], w, 18, 1.0)
        q = Quills()
        for k in range(7):
            q.add((-.46, (k-3)*.045, .20), (-1, (k-3)*.17, .16), (.2, 0, 1), .36, .10)
        q.done(w2)
        loft([(.16, 0, .56), (.32, 0, .78), (.40, 0, 1.02), (.36, 0, 1.28), (.40, 0, 1.48), (.47, 0, 1.54)], [.17, .105, .080, .070, .066, .064], w, 14)
        swan_head((.50, 0, 1.545), None, (1, 0, -.12), 1.0, False, w)
        for sd in (-1, 1):
            def P(u, v, sd=sd):
                c = 1.0*u
                yy = sd*(.15+1.30*c-.16*c*c)
                zz = .74+lift*1.12*math.sin(min(1, c*1.02)*pi*.52)+.12*math.sin(c*pi)-v*(.44+.10*math.sin(c*pi)-.10*c)
                xx = -.02+.10*math.sin(c*pi*.9)-.16*c*c+v*(.02+.34*min(1, c*2.2))
                return Vector((xx, yy, zz))
            spread_wing(P, None, -sd, 11, w2=w2, w=w)


def swan_fly(x, y, z, s=1.0, rz=0.0, beat=.4):
    """목을 쭉 뻗고 나는 고니."""
    w, w2 = feather_mats()
    with group(at(x, y, z, rz, s)):
        loft([(-.62, 0, .02), (-.42, 0, .0), (-.10, 0, -.02), (.22, 0, 0), (.42, 0, .04), (.66, 0, .09), (.92, 0, .12), (1.06, 0, .13)], [.03, .13, .20, .18, .10, .066, .056, .055], w, 14)
        swan_head((1.10, 0, .135), None, (1, 0, -.05), .95, False, w)
        q = Quills()
        for k in range(5):
            q.add((-.48, (k-2)*.05, .04), (-1, (k-2)*.22, .02), (0, 0, 1), .30, .10)
        q.done(w2)
        blk = mat('#2b2c30', .5, vary=0)
        for k in (-1, 1):
            beam((-.45, k*.06, -.06), (-.72, k*.05, -.05), .022, blk)
        for sd in (-1, 1):
            def P(u, v, sd=sd):
                yy = sd*(.10+1.35*u-.12*u*u)
                zz = .08+beat*(math.sin(u*pi*.55))+.04*math.sin(u*pi)-.03*v
                xx = .20+.16*math.sin(u*pi)-.32*u*u-v*(.46-.16*u)
                return Vector((xx, yy, zz))
            spread_wing(P, None, sd, 9, w2=w2, w=w)


def duck(x, y, z, s=.45, rz=0.0, male=True):
    """청둥오리."""
    bd = mat('#a99a88' if male else '#a57f54', .7, vary=.2, scale=9, edge=.25)
    hd = mat('#1f7a53' if male else '#8a6a45', .4, vary=.1, edge=.4)
    wg = mat('#7d6d5e' if male else '#86643f', .7, vary=.25, scale=8)
    with group(at(x, y, z, rz, s)):
        loft([(-.62, 0, .26), (-.42, 0, .18), (-.05, 0, .13), (.28, 0, .15), (.42, 0, .20)], [.03, .17, .27, .22, .10], bd, 14)
        if male:
            ball(.30, 0, .17, .20, mat('#6d3f2a', .7, vary=.1), .8, 1, .95, sub=3)
            cyl(.42, 0, .44, .098, .035, mat('#fbfbf6', .6, vary=0), n=14)
        for k in (-1, 1):
            ball(-.10, k*.19, .24, .22, wg, 1.75, .45, .72, sub=3, rot=(0, .1, 0))
            ball(-.30, k*.235, .22, .07, mat('#3c67b8', .4, vary=0), 1.6, .4, .7, sub=2)
        loft([(.34, 0, .24), (.43, 0, .40), (.44, 0, .52)], [.13, .09, .09], hd if male else bd, 12)
        ball(.46, 0, .57, .125, hd, 1.1, .9, .95, sub=3)
        ball(.63, 0, .54, .075, mat('#e8b93a' if male else '#c98a3e', .5, vary=0), 1.7, .95, .38, sub=2, rot=(0, .15, 0))
        for k in (-1, 1):
            ball(.52, k*.10, .60, .02, mat('#17181a', .4, vary=0), sub=1)


def heron(x, y, z, s=1.0, rz=0.0):
    """긴 다리로 선 왜가리."""
    g, w, k_ = mat('#8fa0ae', .7, vary=.1, edge=.3), mat('#f4f4ef', .6, vary=.04), mat('#23272d', .5, vary=0)
    with group(at(x, y, z, rz, s)):
        lg = mat('#a98a52', .7, vary=.1)
        for q in (-1, 1):
            beam((.0, q*.05, 0), (-.02, q*.05, .32), .013, lg)
            beam((-.02, q*.05, .32), (.02, q*.05, .62), .016, lg)
            for a in (-.5, 0, .5):
                beam((0, q*.05, .01), (.12*math.cos(a), q*.05+.12*math.sin(a), .01), .009, lg)
        loft([(-.40, 0, .56), (-.2, 0, .64), (.05, 0, .74), (.2, 0, .82)], [.03, .11, .145, .08], g, 14)
        Q = Quills()
        for sd in (-1, 1):
            for r in range(3):
                for i in range(4):
                    Q.add((.10-.12*r, sd*(.12+.012*r), .82-.05*i-.04*r), (-1, -sd*.12, -.45), (0, sd, .3), .30, .075)
        Q.done(g)
        loft([(.16, 0, .82), (.27, 0, .92), (.22, 0, 1.08), (.14, 0, 1.22), (.20, 0, 1.36)], [.065, .045, .036, .034, .034], w, 10)
        ball(.24, 0, 1.39, .055, w, 1.35, .85, .9, sub=2)
        beam((.18, 0, 1.43), (-.02, 0, 1.40), .014, k_, r2=.004)
        beam((.29, 0, 1.385), (.56, 0, 1.34), .024, mat('#e2a63a', .5, vary=0), r2=.004)


def ripples(x, y, r, n=3, seed=1, rx=1.0, z=.03, a0=0):
    """물 위에 번지는 동그라미. 군데군데 끊긴다."""
    rr = random.Random(seed)
    vs, fs = [], []
    z += (seed % 17)*.0021
    for k in range(n):
        R = r*(1+.36*k)
        z += .0005
        w = .025*(1-.18*k)
        N = 56
        ph = rr.uniform(0, 6)
        for i in range(N):
            a, b = 2*pi*i/N, 2*pi*(i+1)/N
            am = noise.noise(Vector((math.cos(a)*1.2+k*5, math.sin(a)*1.2, seed)))+.34-.14*k
            bm_ = noise.noise(Vector((math.cos(b)*1.2+k*5, math.sin(b)*1.2, seed)))+.34-.14*k
            if am <= 0 and bm_ <= 0:
                continue
            wa, wb = w*max(0, min(1, am*3)), w*max(0, min(1, bm_*3))
            m = len(vs)
            q = [(x+(R+wa)*rx*math.cos(a), y+(R+wa)*math.sin(a), z), (x+(R+wb)*rx*math.cos(b), y+(R+wb)*math.sin(b), z), (x+(R-wb)*rx*math.cos(b), y+(R-wb)*math.sin(b), z), (x+(R-wa)*rx*math.cos(a), y+(R-wa)*math.sin(a), z)]
            if all(clip_xy(p[0], p[1], .3) for p in q):
                vs.extend(q)
                fs.append((m, m+1, m+2, m+3))
    if vs:
        mesh(vs, fs, mat('#e6fbf6', .4, vary=.03, edge=0, dirt=.1))


# ------------------------------------------------------------------ 갈대
def reedbed(spots, h=1.3, seed=1):
    """spots: (x, y, z). 마디 있는 줄기, 휘어진 긴 잎, 한쪽으로 숙인 부푼 이삭."""
    rr = random.Random(seed)
    S, L, P = ([], []), ([], []), ([], [])

    def tri(B, *q):
        n = len(B[0])
        B[0].extend(q)
        B[1].append(tuple(range(n, n+len(q))))
    for x, y, z in spots:
        H = h*rr.uniform(.72, 1.18)
        lean = Vector((rr.uniform(.04, .20)*H, rr.uniform(-.08, .06)*H, 0))
        base = Vector((x, y, z-.03))
        C = lambda t: base+lean*t*t+Vector((0, 0, H*t))
        r = .017
        for a in (0, 2.1, 4.2):
            d1, d2 = Vector((math.cos(a), math.sin(a), 0))*r, Vector((math.cos(a+2.1), math.sin(a+2.1), 0))*r
            for t0, t1 in ((0, .5), (.5, 1)):
                tri(S, C(t0)+d1, C(t0)+d2, C(t1)+d2*(1-t1*.5), C(t1)+d1*(1-t1*.5))
        for k in range(4):                                       # 잎: 두 번 꺾여 처진다
            t = rr.uniform(.08, .72)
            a = rr.uniform(0, 2*pi)
            d = Vector((math.cos(a), math.sin(a)*.8, 0))
            s = Vector((-d.y, d.x, 0))*.024
            q = H*rr.uniform(.22, .40)
            p0 = C(t)
            p1 = p0+d*q*.45+Vector((0, 0, q*.62))
            p2 = p0+d*q*1.0+Vector((0, 0, q*.66))
            p3 = p0+d*q*1.35+Vector((0, 0, q*.40))
            tri(L, p0-s*.6, p0+s*.6, p1+s, p1-s)
            tri(L, p1-s, p1+s, p2+s*.8, p2-s*.8)
            tri(L, p2-s*.8, p2+s*.8, p3)
        if rr.random() < .80:                                    # 이삭
            top = C(.97)
            PL = H*rr.uniform(.26, .36)
            bend = Vector((rr.uniform(.30, .75), rr.uniform(-.45, .10), 0))
            AX = lambda t: top+Vector((0, 0, PL*(t-.22*t*t)))+bend*PL*t*t*.75
            for k in range(42):
                t = rr.uniform(0, .97)
                c = AX(t)
                a = rr.uniform(0, 2*pi)
                rad = PL*.27*math.sin(pi*min(1, t*.80+.16))*rr.uniform(.6, 1.1)
                d = (AX(t+.03)-c).normalized()*rad*.95+Vector((math.cos(a), math.sin(a), 0))*rad*.62+bend*rad*.35
                sv = Vector((-math.sin(a), math.cos(a), .4))*.017
                tri(P, c-sv*.7, c+sv*.7, c+d*.6+sv*1.3, c+d, c+d*.6-sv*1.3)
    mesh(*S, isles(('#a98f4e', '#c2a45c', '#8c9448'), .8, .2, name='stem'))
    mesh(*L, isles(('#7f9a42', '#a3ad4f', '#c9b45e', '#b99a4c', '#93a848'), .7, .2, name='blade'))
    mesh(*P, isles(('#ffefc4', '#fbe0a8', '#f0cb8c', '#fff8e4'), .9, .1, .30, name='plume'))


def bed(inside, zf, n, h, seed, box_=(-4.6, 4.6, -4.7, 4.6), gap=.085):
    rr = random.Random(seed)
    P = []
    for _ in range(n*6):
        x, y = rr.uniform(*box_[:2]), rr.uniform(*box_[2:])
        if tuck(x, y, .52) == (x, y) and inside(x, y) and all((x-a)**2+(y-b)**2 > gap*gap for a, b, _ in P[-140:]):
            P.append((x, y, zf(x, y)))
        if len(P) >= n:
            break
    reedbed(P, h, seed)


def lilies(spots, seed=1, flowers=True):
    rr = random.Random(seed)
    vs, fs, F = [], [], []
    for x, y, r in spots:
        a0, n, tl = rr.uniform(0, 6), len(vs), rr.uniform(-.02, .03)
        vs.append((x, y, .045))
        for k in range(15):
            a = a0+.24+(2*pi-.48)*k/14
            vs.append((x+r*math.cos(a), y+r*math.sin(a), .05+.018*math.sin(a*3+a0)+tl))
        fs.extend((n, n+1+k, n+2+k) for k in range(14))
        if flowers and rr.random() < .30:
            F.append((x+r*.3, y, .08))
    mesh(vs, fs, isles(('#5c9a48', '#79b152', '#4d8a48', '#9abf5a'), .5, .4, name='pad'))
    if F:
        q = Quills()
        for x, y, z in F:
            for ring_, (e, L) in enumerate(((.35, .15), (.95, .12))):
                for k in range(8):
                    a = k*pi/4+ring_*.39
                    q.add((x, y, z), (math.cos(a), math.sin(a), e), (-math.cos(a)*e, -math.sin(a)*e, 1), L, .07, .25)
        q.done(mat('#fbd3e0', .5, vary=.05, edge=.1, dirt=.4))
        for x, y, z in F:
            ball(x, y, z+.05, .035, mat('#f6c23c', .6, vary=0), sub=1)


# ------------------------------------------------------------------ 땅
def bank(pts, h, top, seed=1, mud='#b59a6e', w=.34, beach=.05):
    """갯가: 물에 잠기는 완만한 뻘, 그 위의 풀 둔덕. pts는 윤곽."""
    n = len(pts)
    P = []
    for i in range(n):                                           # 모서리를 둥글린다
        a, b, c, d = (Vector(pts[(i+k) % n]) for k in (-1, 0, 1, 2))
        for k in range(8):
            t = k/8
            P.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    N = len(P)
    ar = sum(P[i].x*P[(i+1) % N].y-P[(i+1) % N].x*P[i].y for i in range(N))
    sg = 1 if ar > 0 else -1
    nor = []
    for i in range(N):
        t = (P[(i+1) % N]-P[i-1]).normalized()
        nor.append(Vector((t.y, -t.x))*sg)
    X = lambda v: tuck(v[0], v[1])
    rings = [(w, -.12), (w*.55, .015), (w*.25, beach), (0, beach+.05), (-.06, h*.75), (-.20, h)]
    vs = []
    for d, z in rings:
        for i in range(N):
            j = .16*noise.noise(Vector((P[i].x*1.4, P[i].y*1.4, seed)))
            vs.append((*X(P[i]+nor[i]*(d+j*(1 if d >= 0 else .8))), z))
    fs = lambda a, b: [(j*N+i, j*N+(i+1) % N, (j+1)*N+(i+1) % N, (j+1)*N+i) for j in range(a, b) for i in range(N)]
    mesh(vs, fs(0, 3), mat(mud, .75, vary=.22, scale=4, bump=.6, bscale=22, edge=.1), smooth=True)
    mesh(vs, fs(3, 5)+[tuple(5*N+i for i in range(N))], top, smooth=False)
    return [tuple(p) for p in P]


def inpoly(P, m=0.0):
    def f(x, y):
        c = False
        for i in range(len(P)):
            a, b = P[i-1], P[i]
            if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:
                c = not c
        return c and (not m or all((x-p[0])**2+(y-p[1])**2 > m*m for p in P[::2]))
    return f


# ------------------------------------------------------------------ 나무다리와 탐조대
def boardwalk(way, z=.42, w=.62):
    """말뚝 위에 널을 가로로 깐 다리."""
    wd = [mat(c, .8, vary=.18, scale=9, bump=.3, edge=.4) for c in ('#c08a55', '#b07a47', '#cb9a66', '#a87343')]
    dk = mat('#7a5232', .8, vary=.15, edge=.35)
    P = [Vector(p) for p in way]
    rr = random.Random(4)
    with Bits(.008) as b:
        for a, c in zip(P, P[1:]):
            d = c-a
            L = d.length
            rz = math.atan2(d.y, d.x)
            s = Vector((-d.y, d.x)).normalized()
            n = int(L/.125)
            for i in range(n+1):
                p = a.lerp(c, i/n)
                b.box(p.x, p.y, z+rr.uniform(-.006, .006), .108, w+rr.uniform(-.03, .03), .05, wd[rr.randrange(4)], rz=rz+rr.uniform(-.02, .02))
            for q in (-1, 1):
                m = (a+c)/2+s*q*(w/2-.10)
                b.box(m.x, m.y, z-.10, L, .07, .10, dk, rz=rz)
                k = max(1, round(L/.62))
                for i in range(k+1):
                    p = a.lerp(c, i/k)+s*q*(w/2-.02)
                    b.cyl((p.x, p.y, -.12), (p.x, p.y, z+.40), .034, dk, .030, 7)
                    b.box(p.x, p.y, z+.40, .085, .085, .02, wd[2], rz=rz)
                for zz, r in ((.34, .024), (.19, .015)):
                    e, f = a+s*q*(w/2-.02), c+s*q*(w/2-.02)
                    b.cyl((e.x, e.y, z+zz), (f.x, f.y, z+zz), r, wd[0], n=6)


def blind(x, y, z, rz=0.0, s=1.0):
    """탐조대: 널벽에 가로로 길게 뚫린 구멍, 갈대로 이은 지붕."""
    pl = planks('#b98350', '#6c4324', .13, 'x')
    pz = mat('#7a5232', .8, vary=.15, edge=.4)
    dk = mat('#2a211b', .8, vary=.1, edge=0)
    with group(at(x, y, z, rz, s)):
        with Bits(.012) as b:
            for px in (-.85, .85):
                for py in (-.5, .5):
                    b.box(px, py, -.6, .11, .11, 2.0, pz)
            b.box(0, 0, -.08, 1.95, 1.25, .08, pl)
            b.box(0, -.44, .0, 1.62, .04, 1.3, dk)
            for zz, h in ((0, .46), (.72, .11), (1.05, .30)):     # 앞벽: 두 줄 구멍
                b.box(0, -.50, zz, 1.72, .07, h, pl)
            for px in (-.85, -.28, .28, .85):
                b.box(px, -.52, 0, .08, .10, 1.34, pz)
            for q in (-1, 1):
                b.box(q*.86, 0, 0, .06, 1.0, 1.2, planks('#b98350', '#6c4324', .13, 'z'))
            b.box(0, -.60, .47, 1.72, .22, .04, pz)              # 팔꿈치 받침
            for px, c in ((-.5, '#e9654f'), (.05, '#4aa3c8')):   # 구멍 너머로 내다보는 이
                b.box(px, -.475, .50, .16, .03, .16, mat('#f2c39b', .6, vary=0, edge=0))
                b.box(px, -.475, .64, .17, .03, .05, mat('#3a2a22', .6, vary=0, edge=0))
                b.box(px, -.53, .56, .12, .09, .045, mat('#23282c', .4, vary=0))
        # 띠지붕
        th = isles(('#c9a45c', '#b48c48', '#dcbf7d', '#a37d3f'), .9, .1, name='thatch')
        rr = random.Random(3)
        vs, fs = [], []
        for sd in (-1, 1):
            for row in range(7):
                for i in range(120):
                    u = -1.10+2.20*(i+rr.random())/120
                    v0 = (row+rr.uniform(-.25, .25))/7
                    p = Vector((u, sd*.74*(1-v0), 1.36+.46*v0+.05+rr.uniform(0, .02)))
                    d = Vector((rr.uniform(-.03, .03), sd*.21, -.135-rr.uniform(0, .02)))
                    st = Vector((.012, 0, 0))
                    n = len(vs)
                    vs.extend((p-st, p+st, p+d*1.1+st*.8, p+d*1.1-st*.8))
                    fs.append((n, n+1, n+2, n+3))
        for sd in (-1, 1):
            q = len(vs)
            vs.extend(((-1.08, sd*.72, 1.36), (1.08, sd*.72, 1.36), (1.08, 0, 1.82), (-1.08, 0, 1.82)))
            fs.append((q, q+1, q+2, q+3))
        mesh(vs, fs, th)
        beam((-1.14, 0, 1.86), (1.14, 0, 1.86), .055, mat('#a37d3f', .9, vary=.2))
        for i in range(9):
            tube([(-1.05+i*.26, -.12, 1.80), (-1.05+i*.26, 0, 1.94), (-1.05+i*.26, .12, 1.80)], .014, pz)


# ------------------------------------------------------------------ 낙동강하구에코센터
def ecocentre(x, y, z, lit=False):
    """작은 아래층 위에 얹힌 긴 상자. 굵은 테 안에 물러난 띠창, 불규칙한 창살, 초록 평지붕."""
    pan = brick('#7c8995', '#6d7a87', '#434c55', .44, .27, .012, off=0.0, bump=.4, rough=.45, dirt=.5)
    pan2 = brick('#7b8792', '#6c7883', '#454e57', .30, .17, .010, off=0.0, bump=.4, rough=.45, dirt=.45)
    wall = brick('#b7a78f', '#a99a82', '#8b7d69', .52, .22, .008, off=0.0, bump=.25, rough=.8, dirt=.5)
    ln = mat('#26333a', .4, vary=.05, edge=.2)
    gl = glass('#a5e0dc', '#3b9aa0', .06, z+1.2, z+2.6, .45 if lit else .06)
    W, D_, hl, hu = 6.15, 2.2, 1.06, 1.72
    zu = z+hl
    yf = y-D_/2                                                  # 위층 앞면
    with Bits(.012) as b:
        # 아래층
        b.box(x-.05, y+.10, z, W-1.35, D_-.65, hl+.02, wall)
        lf = y+.10-(D_-.65)/2
        rr = random.Random(9)
        for px, pz in ((-2.15, .22), (-2.02, .55), (-1.55, .38), (-1.18, .20), (-1.10, .62), (-.55, .30), (-.40, .60), (.0, .22), (.32, .52), (.85, .30), (1.12, .60)):
            b.box(x+px, lf-.004, z+pz, .115, .03, .115, mat('#cfc3ae', .7, vary=.05))
            b.box(x+px, lf-.012, z+pz+.018, .08, .03, .08, ln if (px*10) % 3 < 1.6 else gl)
        window(b, x+1.78, lf-.02, z+.03, .78, hl-.10, ln, gl, 3, 1, .07)         # 유리문
        b.box(x+1.78, lf-.02, z+.62, .78, .05, .03, ln)
        b.box(x+1.78, lf-.22, z+.70, .95, .40, .04, mat('#dfe4e4', .4, vary=.03, edge=.4))
        b.box(x+1.78, lf-.35, z, 1.0, .55, .03, mat('#cfc8ba', .8, vary=.1))
        # 위층 뒤쪽 몸체와 앞의 굵은 테
        rec = .20
        ft, fb, fs_ = .44, .36, .34
        b.box(x, y+rec/2, zu, W, D_-rec, hu, pan)
        b.box(x, yf+rec/2, zu+hu-ft, W, rec, ft, pan)
        b.box(x, yf+rec/2, zu, W, rec, fb, pan)
        for q in (-1, 1):
            b.box(x+q*(W/2-fs_/2), yf+rec/2, zu, fs_, rec, hu, pan)
        gx0, gx1, gz0, gz1 = x-W/2+fs_, x+W/2-fs_, zu+fb, zu+hu-ft
        gy = yf+rec-.03
        # 몬드리안 같은 창살
        R = []

        def split(a, c, e, f, dep):
            w, h = c-a, f-e
            if dep == 0 or (w < .5 and h < .4) or (dep < 4 and rr.random() < .12):
                R.append((a, c, e, f))
                return
            if w > h*1.05 or h < .36:
                m = a+w*rr.choice((.36, .5, .62))
                split(a, m, e, f, dep-1)
                split(m, c, e, f, dep-1)
            else:
                m = e+h*rr.choice((.28, .36, .64, .72))
                split(a, c, e, m, dep-1)
                split(a, c, m, f, dep-1)
        nb = 6
        for i in range(nb):
            split(gx0+(gx1-gx0)*i/nb, gx0+(gx1-gx0)*(i+1)/nb, gz0, gz1, 4)
        for a, c, e, f in R:
            b.quad(((a+.012, gy, e+.012), (c-.012, gy, e+.012), (c-.012, gy, f-.012), (a+.012, gy, f-.012)), gl)
        b.box((gx0+gx1)/2, gy+.03, gz0, gx1-gx0, .02, gz1-gz0, ln)
        for a, c, e, f in R:
            b.box((a+c)/2, gy-.02, e-.012, c-a, .05, .024, ln)
            b.box(a, gy-.02, e, .024, .05, f-e, ln)
        b.box((gx0+gx1)/2, gy-.04, gz0-.015, gx1-gx0+.03, .10, .035, ln)
        b.box((gx0+gx1)/2, gy-.04, gz1-.015, gx1-gx0+.03, .10, .035, ln)
        # 오른쪽 옆면의 창
        for k in range(3):
            window(b, x+W/2+.005, y-.55+k*.55, zu+fb+.1, .40, .62, ln, gl, 1, 2, .05, 'x')
        # 초록 평지붕
        rt = zu+hu
        grn = mat('#46a08b', .75, vary=.12, scale=2.5, bump=.2, edge=.1, dirt=.45)
        cp = mat('#8b97a1', .45, vary=.05, edge=.45)
        b.box(x, y, rt-.02, W-.16, D_-.16, .05, grn)
        for q in (-1, 1):
            b.box(x, y+q*(D_/2-.05), rt, W, .10, .12, cp)
            b.box(x+q*(W/2-.05), y, rt, .10, D_-.20, .12, cp)
        sm = mat('#378472', .7, vary=.05, edge=0)
        for i in range(1, 9):
            b.box(x-W/2+i*W/9, y, rt+.03, .025, D_-.22, .012, sm)
        b.box(x, y+.1, rt+.03, W-.22, .025, .012, sm)
        wh = mat('#f1f4f2', .45, vary=.04, edge=.35)
        gy_ = mat('#8b9499', .6, vary=.08)
        # 옥탑과 설비
        ox, ow, oh = x+1.05, 1.95, .62
        b.box(ox, y+.38, rt+.02, ow, 1.0, oh, pan2)
        b.box(ox, y+.38, rt+oh+.02, ow+.08, 1.08, .06, mat('#a9b6bd', .45, vary=.05, edge=.45))
        b.box(ox, y+.38, rt+oh+.07, ow-.10, .88, .02, grn)
        b.box(ox, y+.38-.51, rt+.34, ow-.12, .03, .20, mat('#a9d8da', .15, vary=.06, edge=.1))
        for i in range(9):
            b.box(ox-ow/2+.08+i*(ow-.16)/8, y+.38-.525, rt+.34, .018, .03, .20, ln)
        for px, py, w_, d_, h_ in ((-2.35, .35, .52, .62, .26), (-1.68, .35, .52, .62, .26), (-.62, .5, .42, .42, .34), (2.55, -.1, .40, .74, .22), (-1.1, -.55, .72, .26, .16)):
            b.box(x+px, y+py, rt+.03, w_, d_, h_, wh)
            b.box(x+px, y+py, rt+.03+h_, w_*.8, d_*.8, .02, gy_)
            for i in range(4):
                b.box(x+px, y+py-d_/2-.008, rt+.07+i*h_*.2, w_*.8, .012, .018, gy_)
        for py in (-.30, -.38):
            b.cyl((x-2.7, y+py, rt+.09), (x+2.2, y+py, rt+.09), .028, wh, n=8)
        for i in range(8):
            b.box(x-2.5+i*.65, y-.34, rt+.03, .05, .18, .04, gy_)
    for px in (-2.35, -1.68):                                    # 환풍기
        cyl(x+px, y+.35, rt+.31, .18, .05, mat('#6b767c', .5, vary=.05), n=20)
        for k in range(4):
            a = k*pi/4
            beam((x+px-.16*math.cos(a), y+.35-.16*math.sin(a), rt+.365), (x+px+.16*math.cos(a), y+.35+.16*math.sin(a), rt+.365), .010, mat('#e6eaea', .5, vary=0), n=4)
    beam((ox+.6, y+.4, rt+oh), (ox+.6, y+.4, rt+oh+.5), .014, mat('#dfe4e4', .4, vary=0))
    railing([(x-W/2+.12, yf+.12), (x+W/2-.12, yf+.12)], rt+.10, .13, mat('#e9eeee', .4, vary=0), .5, .008, 1)


def twin_discs(x, y, z, s=1.0):
    """맞기댄 두 원판 조각과 타원 회양목 울타리."""
    pg = mat('#c2f0de', .55, vary=.14, scale=5, bump=.25, edge=.45)
    dk = mat('#74ae9b', .6, vary=.1)
    prism([(x+1.02*s*math.cos(a), y+.62*s*math.sin(a)) for a in [k*pi/16 for k in range(32)]], z, .07, mat('#8fb552', **GRASS), .02)
    tufts([(x+rr_*math.cos(a), y+rr_*.58*math.sin(a), z+.06) for rr_, a in [(.75*s*math.sqrt(random.Random(i).random()), i*2.4) for i in range(150)]], .08, seed=4, n=4)
    leaves([(x+1.02*s*math.cos(a), y+.62*s*math.sin(a), z+.11, .13, .13, .13) for a in [k*pi/18 for k in range(36)]], ('#8fae3a', '#a9c44a', '#c0d45c', '#7a9a34'), .06, 200, 5)
    with group(at(x, y, z+.05, 0, s)):
        for sx, tilt, r, yy in ((-.23, .56, .58, -.02), (.27, -.62, .47, .05)):
            with group(Matrix.Translation((sx, yy, r*math.cos(tilt)*.96)) @ Matrix.Rotation(.35 if sx < 0 else -.35, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Rotation(pi/2, 4, 'Y')):
                cyl(0, 0, -.05, r, .10, pg, n=48, b=.012, smooth=False)
                with Bits(0) as b:
                    rr = random.Random(int(r*100))
                    for q in (-1, 1):
                        for i in range(-3, 4):
                            c = i*r/3.6
                            L = math.sqrt(max(.01, r*r-c*c))*1.86
                            b.box(c, 0, q*.052-.004, .012, L, .008, dk)
                        for _ in range(11):
                            i, v = rr.randrange(-3, 3), rr.uniform(-.75, .75)
                            c = (i+.5)*r/3.6
                            if abs(v)*r < math.sqrt(max(0, r*r-(abs(c)+.09)**2)):
                                b.box(c, v*r, q*.052-.004, r/3.6, .012, .008, dk)


def telescope(x, y, z, face=-pi/2):
    with group(at(x, y, z, face)):
        m = mat('#2f6f8f', .4, metal=.3, vary=.04, edge=.4)
        cyl(0, 0, 0, .10, .04, m, n=12)
        cyl(0, 0, .03, .03, .50, m, n=8)
        beam((-.16, 0, .56), (.20, 0, .62), .055, m, n=12, r2=.07)
        beam((.20, 0, .62), (.21, 0, .622), .058, mat('#bfe6ee', .1, vary=0), n=12)


# ------------------------------------------------------------------ 짜임
def build(t):
    floor(sea('#237f95', '#46a8b2', '#a8dcbf', .8, .30, .22, 1.7, name='lagoon', crest=.22))
    gr = mat('#a5b356', **GRASS)
    land = bank([(-5.2, 5.2), (-5.2, .75), (-3.9, .55), (-2.7, 1.15), (-1.2, 1.0), (.4, .85), (2.0, 1.15), (3.4, .60), (5.2, .95), (5.2, 5.2)], .30, gr, 1)
    spit = bank([(-5.2, -.35), (-4.2, -.45), (-3.65, -1.05), (-3.75, -1.75), (-4.3, -2.2), (-5.2, -2.1)], .20, gr, 2)
    isl = bank([(1.95, -3.65), (2.6, -3.10), (3.6, -2.85), (5.2, -3.1), (5.2, -5.2), (3.0, -5.2), (1.9, -4.35)], .22, gr, 3)
    isl2 = bank([(-3.9, -4.35), (-3.0, -3.95), (-2.0, -4.05), (-1.65, -4.4), (-2.3, -5.0), (-3.6, -5.0)], .12, gr, 4, w=.26)
    mud = bank([(2.45, -1.15), (3.3, -.85), (4.0, -1.05), (3.9, -1.6), (3.0, -1.75)], .06, mat('#b59a6e', .75, vary=.22, scale=4, bump=.6, bscale=22), 5, beach=.02, w=.3)
    L, Sp, I1, I2 = inpoly(land, .16), inpoly(spit, .12), inpoly(isl, .16), inpoly(isl2, .10)
    built = t >= 2
    # 다리: 왼쪽 뭍에서 물 위로 꺾여 탐조대까지
    way = [(-4.35, 1.15), (-3.1, .15), (-.9, .30), (.9, -.50), (2.35, -.18)]
    boardwalk(way)
    blind(3.35, .02, .42, .0, 1.0)

    def offway(x, y, d=.48):
        for a, b in zip(way, way[1:]):
            a, b = Vector(a), Vector(b)
            p = Vector((x, y))
            q = max(0, min(1, (p-a).dot(b-a)/(b-a).length_squared))
            if (p-a.lerp(b, q)).length < d:
                return False
        return not (2.2 < x < 4.5 and -.95 < y < .95)
    plaza = lambda x, y: built and -2.75 < x < 4.6 and 1.15 < y < 4.6
    # 갈대
    if built:
        bed(lambda x, y: L(x, y) and offway(x, y) and not plaza(x, y) and x < -2.4, lambda x, y: .28, 330, 1.45, 1, (-4.6, -2.4, .6, 4.5))
        bed(lambda x, y: L(x, y) and offway(x, y) and y < 1.45 and (x < -1.0 or x > 1.2), lambda x, y: .22, 110, .62, 7, (-2.6, 4.6, .6, 1.45))
    else:
        path = lambda x, y: abs(x-(-.6+.9*math.sin(y*1.3))) < .34
        bed(lambda x, y: L(x, y) and offway(x, y) and not path(x, y), lambda x, y: .28, 880, 1.5, 1, (-4.6, 4.6, .7, 4.5), .09)
    bed(lambda x, y: Sp(x, y) and offway(x, y), lambda x, y: .18, 85, 1.15, 2, (-4.6, -3.4, -2.2, -.3))
    bed(lambda x, y: I1(x, y), lambda x, y: .20, 170, 1.05, 3, (1.8, 4.6, -4.7, -2.9))
    bed(lambda x, y: I2(x, y), lambda x, y: .10, 55, .75, 4, (-3.9, -1.6, -4.7, -3.9))
    lawn(lambda x, y: (L(x, y) and not plaza(x, y)) or Sp(x, y) or I1(x, y) or I2(x, y), lambda x, y: .27 if y > .5 else .18, 1500, .15, 3, cols=('#8fa54a', '#a9b850', '#c3c766', '#768f3e'), flowers=('#ffffff', '#ffd95a', '#f08aa8'))
    rr = random.Random(6)
    P = []                                                       # 연잎
    for cx, cy, n, r in ((1.05, -3.75, 13, .50), (-3.75, -3.25, 9, .36), (4.15, -2.25, 9, .38), (-1.7, -.55, 8, .40)):
        for _ in range(n*5):
            if n <= 0:
                break
            a, d = rr.uniform(0, 6.3), r*math.sqrt(rr.random())
            q = (cx+d*1.35*math.cos(a), cy+d*math.sin(a), rr.uniform(.10, .17))
            if clip_xy(q[0], q[1], .5) and all((q[0]-p[0])**2+(q[1]-p[1])**2 > (q[2]+p[2])**2*.8 for p in P) and not I1(q[0], q[1]):
                P.append(q)
                n -= 1
    lilies(P, 5)
    # 고니
    swan_flap(-.75, -2.10, .0, 1.25, -1.30, .62)
    ripples(-.80, -2.10, .62, 4, 3, 1.3)
    drops = random.Random(2)
    for _ in range(34):
        a, d = drops.uniform(0, 6.3), drops.uniform(.55, .85)
        ball(-.80+d*1.15*math.cos(a), -2.10+d*.8*math.sin(a), drops.uniform(.03, .34), drops.uniform(.014, .034), mat('#f4fffd', .3, vary=0, edge=0, dirt=0), sub=1)
    swan(-3.0, -1.20, .0, 1.12, .12)
    ripples(-3.0, -1.20, .57, 3, 5, 1.35)
    if t >= 1:
        swan(2.12, -2.15, .0, 1.08, pi-.25, pose='look')
        ripples(2.12, -2.15, .56, 3, 8, 1.35)
        swan(-2.40, -2.72, .0, .66, .15, True)
        ripples(-2.40, -2.72, .36, 2, 9, 1.35)
        swan(-3.22, -2.72, .0, .60, .30, True)
        ripples(-3.22, -2.72, .33, 2, 10, 1.35)
        heron(3.35, -1.30, .05, 1.0, pi+.5)
        ripples(3.05, -1.35, .16, 2, 11)
        duck(.75, -4.35, .0, .52, .2)
        duck(.95, -3.0, .0, .48, .0, False)
        ripples(.75, -4.35, .27, 2, 12, 1.3)
        ripples(.95, -3.0, .25, 2, 13, 1.3)
        folk(-2.0, .25, .47, .56, '#f2b632', '#3f5f8f', 4, pose='work', hat='#e8dcc0')
        folk(-1.62, .27, .47, .42, '#e9654f', '#5c4a3a', 5, pose='wave')
    if built:
        br = brick('#c9765a', '#b4634a', '#dcb9a0', .24, .12, .012, flat=True)
        prism([(-2.6, 1.35), (-1.2, 1.18), (.6, 1.12), (2.2, 1.38), (3.2, 1.25), (4.45, 1.35), (4.45, 4.3), (-2.6, 4.3)], .22, .10, br, .02)
        with Bits(0) as b:
            lt = mat('#e6dccb', .8, vary=.06, edge=0)
            for px in (-1.5, .05, 1.6, 3.15):
                b.box(px, 1.75, .322, .05, .95, .006, lt)
            b.box(.9, 1.80, .322, 6.6, .05, .007, lt)
        ecocentre(.95, 3.30, .32, t >= 3)
        for x, y, h, sd, c in ((-3.55, 4.0, 2.2, 3, 'light'), (4.35, 1.75, 1.3, 8, 'light')):
            leafy(x, y, .3, h, sd, c, size=.12)
        folk(3.55, 1.55, .32, .52, '#4aa3c8', '#e7dcc4', 21, pose='walk', face=pi)
        folk(2.45, 1.62, .32, .52, '#ef6a9e', '#3b3f58', 22)
        for i in range(3):
            shrub(-2.35+i*.40, 1.55+.03*i, .3, .19, 40+i, 'light', flowers=('#ff8fb0', '#ffffff'), size=.06)
        twin_discs(.05, 1.62, .32, .80)
        swan(-.35, -3.55, .0, .90, .25, pose='feed')
        ripples(-.15, -3.5, .52, 3, 21, 1.3)
    else:
        for x, y, h, sd in ((-3.7, 4.0, 2.3, 3), (3.9, 4.0, 2.0, 5), (1.2, 4.1, 1.7, 8)):
            leafy(x, y, .28, h, sd, 'light', size=.13)
    if t >= 3:
        for i, (dx, dy, dz) in enumerate(((0, 0, 0), (-1.25, .55, .10), (-2.35, 1.1, .1), (.85, 1.05, .42), (1.75, 2.1, .85))):
            swan_fly(-1.85+dx, 1.0+dy, 5.62+dz, .62, -.98, (.30, .08, .36, .18, .32)[i])
        for i, (x, y, c, p) in enumerate(((-.55, .18, '#6ab04c', 'work'), (.25, -.20, '#4aa3c8', 'stand'), (1.45, -.34, '#e9654f', 'walk'), (-3.35, .38, '#ef6a9e', 'walk'))):
            folk(x, y, .47, .55, c, ('#2f4f86', '#5c4a3a')[i % 2], 50+i, pose=p, face=-pi/2 if i < 2 else .3)
        telescope(-.35, .02, .47)
        lp = mat('#7a5232', .8, vary=.15, edge=.4)               # 다리를 따라 매단 등
        for x, y in ((-3.62, .98), (-2.55, .60), (-1.45, .64), (-.35, .42), (.62, .02), (1.62, .02)):
            beam((x, y, .45), (x, y, 1.42), .024, lp, n=6)
            beam((x, y, 1.38), (x+.16, y-.10, 1.38), .016, lp, n=5)
            ball(x+.16, y-.10, 1.24, .095, mat('#ffcf7a', .5, vary=0, glow=3), 1, 1, 1.15, sub=3)
            for q in (-1, 1):
                cyl(x+.16, y-.10, 1.24+q*.10-.012, .045, .024, lp, n=10)
        kx, ky, kz = 3.55, 2.7, 5.15                             # 가오리연
        kv = [(kx-.42, ky, kz), (kx, ky-.05, kz-.52), (kx+.42, ky, kz), (kx, ky+.02, kz+.42), (kx, ky-.03, kz)]
        for i, c in enumerate(('#ef5a45', '#ffd166', '#3aa7c9', '#f7f4ea')):
            mesh([kv[4], kv[i], kv[(i+1) % 4]], [(0, 1, 2)], mat(c, .6, vary=.04, edge=0, dirt=.2))
        tube([(kx, ky, kz-.50), (kx+.10, ky, kz-.80), (kx-.08, ky, kz-1.08), (kx+.10, ky, kz-1.38)], .022, mat('#ef5a45', .6, vary=0))
        tube([(3.62, 1.35, .32+.52), (3.75, 1.9, 2.6), (kx, ky, kz)], .006, mat('#f3efe4', .6, vary=0))
        folk(3.70, 1.30, .32, .54, '#ef6a9e', '#2f4f86', 91, pose='wave', face=pi/2)
        for x, y, c in ((-1.45, 1.75, '#f2b632'), (1.35, 1.72, '#d8432f'), (1.62, 1.74, '#4aa3c8')):
            folk(x, y, .32, .50, c, '#3b3f58', int(x*30)+70, pose='walk', face=0)
        duck(2.95, -2.35, .0, .46, 2.8)
        duck(-1.05, -.75, .0, .44, .4)
        duck(-.45, -.95, .0, .42, .2, False)
        ripples(2.95, -2.35, .25, 2, 31, 1.3)
        ripples(-.8, -.85, .42, 2, 32, 1.5)
