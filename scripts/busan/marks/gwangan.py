"""32 광안대교: 앞 오른쪽에서 뒤 왼쪽으로 비스듬히 건너는 하얀 현수교.
주탑은 곧은 두 다리를 위쪽의 굽은 이음보 하나가 잇는다(윗면은 U자로 패이고 아랫면은 무지개 모양).
두 층 트러스, 갈비뼈처럼 층진 앵커리지, 요트와 백사장, 마린시티. 네째 단계는 불꽃놀이 밤."""
from fine import *
from kit import MATS

AX = -math.atan2(.54, .84)                 # 다리의 방향
C0 = (.12, .95)
HW = .66                                   # 트러스 중심에서 옆면까지
ZD, ZB = 2.14, 1.40                        # 윗길, 트러스 밑
T1, T2 = -2.28, 1.62                       # 두 주탑
TOP = 5.45
E1, E2 = -3.92, 3.18                       # 케이블이 닿는 앵커리지


def P(s, l, z=0.0):
    """다리 좌표(s 길이, l 폭) → 칸 좌표"""
    c, n = math.cos(AX), math.sin(AX)
    return (C0[0]+s*c-l*n, C0[1]+s*n+l*c, z)


# ------------------------------------------------------------------ 빛: 점마다 색과 짙기를 적어 두는 그물
def aura():
    """점 속성 GC(색)·GA(짙기)대로 빛나는 재질."""
    if 'aura' in MATS:
        return MATS['aura']
    m = bpy.data.materials.new('aura')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    mx = nt.nodes.new('ShaderNodeMixShader')
    e = nt.nodes.new('ShaderNodeEmission')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    c = nt.nodes.new('ShaderNodeAttribute')
    c.attribute_name = 'GC'
    a = nt.nodes.new('ShaderNodeAttribute')
    a.attribute_name = 'GA'
    L = nt.links.new
    L(c.outputs['Color'], e.inputs['Color'])
    L(a.outputs['Fac'], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(e.outputs[0], mx.inputs[2])
    L(mx.outputs[0], o.inputs['Surface'])
    MATS['aura'] = m
    return m


class Glow:
    def __init__(self):
        self.v, self.f, self.c, self.a = [], [], [], []

    def add(self, vs, fs, cols, als):
        n = len(self.v)
        self.v.extend(vs)
        self.f.extend(tuple(i+n for i in q) for q in fs)
        self.c.extend(cols)
        self.a.extend(als)

    def done(self):
        if not self.v:
            return
        ob = mesh(self.v, self.f, aura())
        me = ob.data
        me.attributes.new('GC', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', [k for c in self.c for k in (*c[:3], 1.0)])
        me.attributes.new('GA', 'FLOAT', 'POINT').data.foreach_set('value', self.a)

    def disc(self, p, r, col, a, flat=False, n=18, sy=1.0, k=(1, .42, .12, 0)):
        """가운데가 밝고 가로 갈수록 사라지는 빛무리. flat이면 물 위에 눕는다."""
        p = Vector(p)
        if flat:
            ux, uy = Vector((1, 0, 0)), Vector((0, 1, 0))
        else:                                            # 카메라를 바라보게(기울이기 전 좌표)
            ux = Vector((.98, .20, 0))
            uy = Vector((0, .70, .55))
        vs, cs, al = [p], [col], [a*k[0]]
        for j, q in enumerate((.33, .66, 1.0)):
            for i in range(n):
                t = 2*pi*i/n
                vs.append(p+ux*r*q*math.cos(t)+uy*r*q*sy*math.sin(t))
                cs.append(col)
                al.append(a*k[j+1])
        fs = [(0, 1+i, 1+(i+1) % n) for i in range(n)]
        for j in range(2):
            fs += [(1+j*n+i, 1+(j+1)*n+i, 1+(j+1)*n+(i+1) % n, 1+j*n+(i+1) % n) for i in range(n)]
        self.add(vs, fs, cs, al)

    def trail(self, pts, r, cols, als):
        """pts를 따라가는 가는 세모기둥. r, cols, als는 점마다."""
        n = len(pts)
        vs, cs, al, fs = [], [], [], []
        for i, p in enumerate(pts):
            t = (pts[min(n-1, i+1)]-pts[max(0, i-1)]).normalized()
            s = t.cross(Vector((0, -.62, .78))).normalized()
            vs += [p-s*r[i], p+s*r[i]]
            cs += [cols[i]]*2
            al += [als[i]]*2
        for i in range(n-1):
            fs.append((2*i, 2*i+1, 2*i+3, 2*i+2))
        self.add(vs, fs, cs, al)


def lin(c, k=1.0):
    return tuple(v*k for v in hexc(c)[:3])


def lerp3(a, b, t):
    return tuple(p+(q-p)*t for p, q in zip(a, b))


# ------------------------------------------------------------------ 재질
def neon(kind, base='#dfe6f2'):
    """밤의 흰 강철: 주탑은 아래에서 위로, 트러스는 길이를 따라 빛깔이 흐른다."""
    key = ('neon', kind)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat('neon', .45, .35)
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(coords(nt), sp.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    if kind == 'tower':
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0, TOP
        nt.links.new(sp.outputs[2], mr.inputs['Value'])
        col = ramp(nt, mr.outputs[0], (0, '#1fb4ff'), (.34, '#38c6ff'), (.42, '#5f7bff'), (.7, '#b45cff'), (1, '#ff5fc4'))
        k = .62
    elif kind == 'wedge':
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0, 2.4
        nt.links.new(sp.outputs[2], mr.inputs['Value'])
        col = ramp(nt, mr.outputs[0], (0, '#ff9a3c'), (.5, '#e2559a'), (1, '#5a4fd8'))
        k = .34
    else:
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -4.6, 4.6
        nt.links.new(sp.outputs[0], mr.inputs['Value'])
        col = ramp(nt, mr.outputs[0], (0, '#19c8ff'), (.2, '#3f7dff'), (.36, '#a24dff'), (.5, '#ff4fa8'), (.64, '#ff8a3c'), (.8, '#ffd23c'), (1, '#4fe08a'))
        k = .78
    nt.links.new(mixc(nt, .35, base, col), b.inputs['Base Color'])
    nt.links.new(aged(nt, col, 0, .55, .3), b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = k
    MATS[key] = m
    return m


# ------------------------------------------------------------------ 다리
def cable_z(s):
    if T1 <= s <= T2:
        m, h = (T1+T2)/2, (T2-T1)/2
        lo = ZD+.24
        return lo+(TOP-.08-lo)*((s-m)/h)**2
    u = (s-T2)/(E2-T2) if s > T2 else (T1-s)/(T1-E1)
    return TOP-.08+(ZD+.22-TOP+.08)*u-.34*math.sin(pi*min(1, u))


def main_tower(s, m, slab, night):
    lx, ly = .30, .27                                    # 다리 굵기
    Y = HW+.20
    with group(at(*P(s, 0), AX)):
        for k in (-1, 1):
            # 위로 갈수록 조금 가늘어지는 다리와 모서리 홈
            with Bits(.03) as b:
                b.box(0, k*Y, .24, lx*1.12, ly*1.1, ZB-.24, m)
                b.box(0, k*Y, ZB, lx, ly, TOP-ZB, m, taper=.86)
                b.box(0, k*Y, TOP, lx*.96, ly*.96, .06, m)
                b.box(0, k*Y, TOP+.06, lx*.6, ly*.7, .07, m)
            with Bits(0) as b:                            # 마디 이음줄, 점검문, 꼭대기 난간
                g = mat('#a9b2bb' if not night else '#3b4a80', .6, vary=.05, edge=0)
                for i in range(1, 9):
                    z = ZD+.12+i*(TOP-ZD-.2)/9
                    b.box(0, k*Y, z, lx*(1.012-.14*(z-ZB)/(TOP-ZB)), ly*(1.012-.14*(z-ZB)/(TOP-ZB)), .012, g)
                b.box(0, k*Y-ly*.51, ZD+.1, .09, .012, .2, g)
                rl = mat('#e8ecef', .5, vary=0)
                for a in (-1, 1):
                    for c in (-1, 1):
                        b.cyl((a*lx*.42, k*Y+c*ly*.42, TOP+.05), (a*lx*.42, k*Y+c*ly*.42, TOP+.2), .008, rl, n=4)
                    b.cyl((a*lx*.42, k*Y-ly*.42, TOP+.19), (a*lx*.42, k*Y+ly*.42, TOP+.19), .008, rl, n=4)
                    b.cyl((-lx*.42, k*Y+a*ly*.42, TOP+.19), (lx*.42, k*Y+a*ly*.42, TOP+.19), .008, rl, n=4)
            ball(0, k*Y, TOP+.2, .05, mat('#ff4a3c', .3, vary=0, glow=4), sub=2)
        w = Y-ly*.38                                      # 다리 안쪽 면까지

        def brace(top, bot, th, n=22):
            """top(q), bot(q): q -1..1 에서의 위·아래 높이. 두께 th의 굽은 판."""
            vs, fs = [], []
            for i in range(n+1):
                q = -1+2*i/n
                y = q*w
                for x, z in ((-th/2, bot(q)), (th/2, bot(q)), (th/2, top(q)), (-th/2, top(q))):
                    vs.append((x, y, z))
            for i in range(n):
                a, b_ = i*4, i*4+4
                fs += [(a+j, a+(j+1) % 4, b_+(j+1) % 4, b_+j) for j in range(4)]
            fs += [(0, 1, 2, 3), tuple(4*n+j for j in (3, 2, 1, 0))]
            bevel(mesh(vs, fs, m), .02, 1)
        circ = lambda q: 1-math.sqrt(max(0, 1-(q*.995)**2))
        # 위: 큰 U자로 패인 윗면과 무지개꼴 아랫면
        brace(lambda q: 4.44+.78*circ(q)**.9, lambda q: 4.16-1.0*circ(q)**1.05, .21)
        # 길 아래: 낮은 무지개
        brace(lambda q: ZB+.02, lambda q: ZB-.16-.62*circ(q), .24)
        # 물막이 받침
        box(0, 0, -.12, 1.36, 2*Y+.86, .24, slab, .05)
        with Bits(.02) as b:
            for k in (-1, 1):
                b.box(0, k*Y, .12, .56, .52, .16, slab)
            y2 = mat('#f3b63a', .5, vary=.05)
            for i in range(9):                             # 배가 부딪지 않게 두른 노란 띠
                b.box(-.6+i*.15, -(Y+.435), .0, .075, .02, .09, y2)
            for i in range(-3, 4):
                b.cyl((-.62, i*.28, .1), (-.62, i*.28, .24), .014, mat('#e8ecef', .5, vary=0), n=5)
                b.cyl((.62, i*.28, .1), (.62, i*.28, .24), .014, mat('#e8ecef', .5, vary=0), n=5)


def truss(s0, s1, m, road, night, glow=None):
    """두 층 길을 품은 트러스. 세모가 되풀이된다."""
    n = max(1, round((s1-s0)/.31))
    with group(at(*P(0, 0), AX)):
        with Bits(0) as b:
            r = .026
            for k in (-1, 1):
                Y = k*HW
                for z, rr in ((ZB, .040), (ZD-.10, .040), (ZB+.18, .018)):
                    b.box((s0+s1)/2, Y, z-rr, s1-s0, rr*2, rr*2, m)
                for i in range(n+1):
                    x = s0+(s1-s0)*i/n
                    b.box(x, Y, ZB, .036, .042, ZD-.10-ZB, m)
                    if i < n:
                        x2 = s0+(s1-s0)*(i+1)/n
                        a, c = (ZB, ZD-.1) if i % 2 else (ZD-.1, ZB)
                        b.cyl((x, Y, a), (x2, Y, c), r, m, n=4)
                        b.box((x+x2)/2, Y, ZD-.10-.07, .07, .05, .05, m) if i % 2 else b.box((x+x2)/2, Y, ZB, .07, .05, .05, m)
            for i in range(n+1):                            # 가로보
                x = s0+(s1-s0)*i/n
                b.box(x, 0, ZB-.03, .04, 2*HW, .05, m)
            # 윗길: 턱, 갓길, 가운데 띠
            b.box((s0+s1)/2, 0, ZD-.06, s1-s0, 2*HW+.12, .07, m)
            b.box((s0+s1)/2, 0, ZD+.01, s1-s0, 2*HW-.08, .012, road)
            b.box((s0+s1)/2, 0, ZB+.03, s1-s0, 2*HW-.10, .03, road)
            ln = mat('#f4f1e2', .6, vary=0, edge=0, dirt=0) if not night else mat('#cdd6ee', .6, vary=0, edge=0, dirt=0)
            b.box((s0+s1)/2, 0, ZD+.02, s1-s0, .05, .035, m)
            for l in (-.32, .32):
                x = s0+.1
                while x < s1-.1:
                    b.box(x, l, ZD+.021, .12, .016, .004, ln)
                    x += .26
            for k in (-1, 1):                               # 난간
                b.box((s0+s1)/2, k*(HW+.02), ZD+.01, s1-s0, .035, .05, m)
                b.box((s0+s1)/2, k*(HW+.02), ZD+.11, s1-s0, .02, .018, m)
                for i in range(2*n+1):
                    b.box(s0+(s1-s0)*i/(2*n), k*(HW+.02), ZD+.01, .014, .014, .11, m)


def anchorage(s, d, m, rib, slab):
    """앵커리지: 케이블을 붙드는 큰 쐐기 둘. d는 뭍 쪽(+1/-1). 가로 골이 층층이 있고 뒤는 비스듬히 내려온다."""
    H = ZD+.40
    run = .92 if d > 0 else .60
    with group(at(*P(s, 0), AX if d > 0 else AX+pi)):
        x1 = 1.36 if d > 0 else .92
        box((x1-.42)/2, 0, -.12, x1+.42, 2.62, .24, slab, .05)
        N = 12
        for k in (-1, 1):
            y0, y1 = k*(HW+.10), k*(HW+.50)
            yc, th = (y0+y1)/2, .40
            with Bits(.012) as b:
                for i in range(N):
                    z0, z1 = .12+(H-.12)*i/N, .12+(H-.12)*(i+1)/N
                    f = lambda z: -.10-.09*(1-z/H)             # 물쪽 면은 거의 곧다
                    g = lambda z: .28+run*(1-z/H)**.92          # 뭍쪽 면은 길게 내려온다
                    q = .9 if i % 2 else 1.0
                    for a0, a1, o in ((z0, z1-.052, .034), (z1-.052, z1, 0)):
                        xs = [f(a0)-o, g(a0)+o, g(a1)+o, f(a1)-o]
                        zs = [a0, a0, a1, a1]
                        vs = [Vector((x, yc+s_*(th/2+o), z)) for s_ in (-1, 1) for x, z in zip(xs, zs)]
                        b.put(m if o else rib, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
                b.box(.10, yc, H, .44, .46, .05, m)
            with Bits(.01) as b:                                # 비탈면을 따라 오르는 점검 계단
                for i in range(15):
                    z = .2+(H-.2)*i/15
                    b.box(.315+run*(1-z/H)**.92, yc, z, .1, .13, .03, m)
        # 두 쐐기 사이의 벽과 뒤쪽 기둥
        box(.18, 0, .1, .45, 2*HW+.2, ZB-.2, m, .02)
        for k in (-1, 1):
            box(x1-.22, k*.5, .1, .2, .24, ZB-.25, m, .03)
        box(x1-.22, 0, ZB-.2, .24, 1.5, .16, m, .03)


def bridge(night):
    if night:
        m, tw, wd = neon('truss'), neon('tower'), neon('wedge')
        slab, rib, road = mat('#8fa0c8', .7, vary=.1), mat('#4a58a0', .7, vary=.05, edge=0), mat('#3b4468', .8, vary=.12)
    else:
        m = tw = wd = mat('#eef2f6', .45, vary=.05, edge=.45, dirt=.72)
        slab, rib, road = mat('#c9ccc8', .85, vary=.16, scale=2.5, bump=.3, bscale=12), mat('#7f8d99', .7, vary=.08, edge=0), mat('#6c747e', .9, vary=.14, scale=2)
    truss(-4.92, 4.72, m, road, night)
    main_tower(T1, tw, slab, night)
    main_tower(T2, tw, slab, night)
    anchorage(E2+.02, 1, wd, rib, slab)
    anchorage(E1-.02, -1, wd, rib, slab)
    # 케이블과 행어
    if night:
        cb = mat('#ffdc98', .4, vary=0, glow=3)
    else:
        cb = mat('#fbfcfd', .4, vary=.02, edge=.1, dirt=.25)
    hg = cb if not night else mat('#b9c8ff', .4, vary=0, glow=.2)
    for l in (-HW-.20, HW+.20):
        n = 64
        tube([P(E1+(E2-E1)*i/n, l*(1 if abs(cable_z(E1+(E2-E1)*i/n)) > 0 else 1), cable_z(E1+(E2-E1)*i/n)) for i in range(n+1)], .040, cb, smooth=False)
        with Bits(0) as b:
            s = E1+.18
            while s < E2-.1:
                if min(abs(s-T1), abs(s-T2)) > .12:
                    q = P(s, l, cable_z(s))
                    for e in (-.014, .014):
                        b.cyl(P(s+e, l*.90, ZD+.02), P(s+e, l, q[2]), .0085, hg, n=4)
                    b.box(*P(s, l, q[2]-.045), .05, .07, .09, cb if not night else hg, rz=AX)
                s += .172
    # 가로등
    pole = mat('#dfe5ea' if not night else '#7e8cc0', .5, vary=0)
    lit = mat('#fff0c0' if night else '#fdfbf0', .3, vary=0, glow=6 if night else 0)
    with Bits(0) as b:
        for i in range(12):
            s = -4.75+i*.86
            for k in (-1, 1):
                a, c = P(s, k*(HW-.02), ZD), P(s, k*(HW-.02), ZD+.40)
                e = P(s, k*(HW-.20), ZD+.44)
                b.cyl(a, c, .011, pole, n=5)
                b.cyl(c, e, .009, pole, n=5)
                b.box(e[0], e[1], e[2]-.015, .08, .05, .028, lit, rz=AX)


CARS = ('#e8483a', '#f4bd2e', '#ffffff', '#2f86d2', '#38b07a', '#f07f3a', '#2c3442', '#d8dde2')


def car(b, s, l, z, col, d=1, kind=0, night=False):
    """b는 Bits. kind 0 승용차 1 버스 2 짐차"""
    m = mat(col, .3, vary=.02, coat=.5, edge=.3, dirt=.4)
    gl = mat('#22323f', .12, vary=.05, edge=0, dirt=.2)
    tyre = mat('#20242a', .8, vary=0, edge=0)
    head, tail = mat('#fff6d2', .3, vary=0, glow=6 if night else 1), mat('#ff3a2c', .3, vary=0, glow=4 if night else 1)
    rz = AX+(0 if d > 0 else pi)
    R = Matrix.Translation(P(s, l, z)) @ Matrix.Rotation(rz, 4, 'Z')

    def bx(x, y, zz, w, dd, h, mm, taper=1.0):
        p = R @ Vector((x, y, zz))
        b.box(p.x, p.y, p.z, w, dd, h, mm, rz=rz, taper=taper)
    if kind == 0:
        L, W_ = .33, .165
        bx(0, 0, .035, L, W_, .065, m)
        bx(-.015, 0, .10, .20, W_*.92, .06, gl, .82)
        bx(-.015, 0, .16, .155, W_*.74, .012, m)
    elif kind == 1:
        L, W_ = .56, .185
        bx(0, 0, .035, L, W_, .20, m)
        bx(0, 0, .125, L*1.004, W_*1.03, .07, gl)
        bx(0, 0, .235, L*.9, W_*.85, .018, mat('#f4f4f0', .5, vary=0))
    else:
        L, W_ = .60, .185
        bx(-.09, 0, .06, .40, W_, .22, mat('#f3f3ee', .5, vary=.03))
        bx(-.09, 0, .13, .404, W_*1.02, .05, m)
        bx(.21, 0, .04, .15, W_*.95, .16, m)
        bx(.25, 0, .115, .075, W_*.97, .065, gl)
    for x in (-L*.30, L*.30):
        bx(x, 0, .0, .075, W_*1.04, .07, tyre)
    for y in (-W_*.33, W_*.33):
        bx(L/2, y, .065, .012, .035, .028, head)
        bx(-L/2, y, .07, .012, .035, .028, tail)


def traffic(n, night, seed=3):
    rr = random.Random(seed)
    lanes = [(-.47, 1), (-.17, 1), (.17, -1), (.47, -1)]
    with Bits(.008) as b:
        for li, (l, d) in enumerate(lanes):
            s = -4.7+rr.uniform(0, .6)
            while s < 4.7:
                kd = rr.choices((0, 1, 2), (7, 1.3, 1.4))[0]
                if rr.random() < n:
                    car(b, s, l, ZD+.022, rr.choice(CARS), d, kd, night)
                s += rr.uniform(.62, 1.15)
        s = -4.5
        while s < 4.6:                                    # 아랫길. 트러스 사이로 보인다
            if rr.random() < n:
                car(b, s, -.42, ZB+.06, rr.choice(CARS[:5]), 1, 0, night)
            s += rr.uniform(.6, 1.0)


# ------------------------------------------------------------------ 물 위
def foam_patch(pts, m=None):
    if kit.NOFLOOR or not pts:
        return
    m = m or isles(('#ffffff', '#e8fbfb', '#f6fffd', '#d2f3f3'), .5, .3)
    vs, fs = [], []
    rr = random.Random(int(abs(pts[0][0]*1000)))
    for x, y, r in pts:
        n = len(vs)
        a0 = rr.uniform(0, 6)
        k = 7
        for i in range(k):
            a = a0+2*pi*i/k
            q = r*rr.uniform(.6, 1.2)
            vs.append((x+q*1.5*math.cos(a), y+q*.8*math.sin(a), .012+rr.uniform(0, .01)))
        fs.append(tuple(range(n, n+k)))
    mesh(vs, fs, m)


def wake(x, y, rz, L, seed=1, spread=.30, n=150):
    """뱃자취: 배 뒤에서 벌어지며 옅어지는 두 갈래 물결과 가운데의 거품길."""
    if kit.NOFLOOR:
        return
    rr = random.Random(seed)
    c, s = math.cos(rz), math.sin(rz)
    W_ = lambda u, v, z=.014: (x+u*c-v*s, y+u*s+v*c, z)
    vs, fs = [], []

    def streak(u, v, ln, w, slope):
        p = W_(u, v)
        if not clip_xy(p[0], p[1], .42):
            return
        k = len(vs)
        z = .012+rr.uniform(0, .008)
        a, b = ln*rr.uniform(.35, .5), ln*rr.uniform(.35, .5)
        for du, dv in ((-a, -slope*a), (-a*.3, -slope*a*.3-w), (b*.4, slope*b*.4-w*.8), (b, slope*b), (b*.3, slope*b*.3+w), (-a*.4, -slope*a*.4+w*.8)):
            vs.append(W_(u+du, v+dv, z))
        fs.append(tuple(range(k, k+6)))
    for k in (-1, 1):
        for _ in range(int(n*.42)):                       # 양 갈래
            t = rr.random()**1.5
            streak(-L*(.05+t*1.05), k*(L*.12+t*L*spread)+rr.gauss(0, .015+.02*t), L*.13*(1-t*.5), .013*(1-t*.6), -k*spread)
        for i in range(18):                                # 뱃머리가 가른 물
            t = i/17
            streak(L*(.5-t*.6), k*(L*.02+L*.16*t**.6), L*.08, .018, -k*.35)
    for _ in range(int(n*.45)):
        t = rr.random()**1.4
        streak(-L*(.46+t*.8), rr.gauss(0, L*(.045+.03*t)), L*.10*(1-t*.5), .015*(1-t*.6), rr.gauss(0, .1))
    mesh(vs, fs, isles(('#ffffff', '#e8fbfb', '#f6fffd', '#d2f3f3'), .5, .3))


def yacht(x, y, L=1.5, rz=0.0, stripe='#1c67b5', main='#ffffff', jib='#ffffff', seed=1, night=False, crew=True, band=None, motion=True):
    """돛단배: 곡선 선체, 널 갑판, 선실, 부푼 돛과 활대, 버팀줄."""
    white = mat('#fbfcfb', .32, vary=.02, coat=.5, edge=.2, dirt=.4)
    if motion:
        wake(x, y, rz, L, seed)
    with group(at(x, y, .02, rz, L)):
        B = .30

        def half(t):                                       # t 0 고물 → 1 이물
            return B/2*(.72+.28*math.sin(min(1, t/.55)*pi/2))*(1-max(0, (t-.5)/.5)**2.3)
        sheer = lambda t: .105+.045*t*t+.012*(1-t)

        def hull(u, v):
            a = (v-.5)*pi
            w = half(u)
            z = sheer(u)-(sheer(u)+.05)*math.cos(a)**.75
            return (-.5+u*(1.0+.02*(z/.15)), w*math.sin(a)*(1 if abs(math.sin(a)) > .98 else 1), z)
        surface(hull, 26, 14, white)
        for k in (0, 1):                                    # 옆줄무늬
            surface(lambda u, v, k=k: (-.5+u*(1.0+.02*.6), (1.012*half(u)*math.sin((.06+.05*v)*0+pi/2*.985)+.002)*(1 if k else -1), sheer(u)-.022-.034*v), 26, 1, mat(stripe, .4, vary=0, edge=0))
        n = 26
        P_ = [(-.5+i/n*1.02, half(i/n)*.97, sheer(i/n)) for i in range(n+1)]
        vs = [p for p in P_]+[(p[0], -p[1], p[2]) for p in P_]
        mesh(vs, [(i, i+n+1, i+n+2, i+1) for i in range(n)], planks('#d9a868', '#8d6238', .035, 'x'))
        mesh([(-.5, half(0)*.97, sheer(0)), (-.5, -half(0)*.97, sheer(0)), (-.49, -half(0)*.6, -.02), (-.49, half(0)*.6, -.02)], [(0, 1, 2, 3)], white)
        for k in (-1, 1):
            tube([(p[0], k*(p[1]+.004), p[2]+.006) for p in P_], .009, white, smooth=False)
        with Bits(.006) as b:
            b.box(-.02, 0, .10, .36, .16, .075, white, taper=.86)
            gl = mat('#28485c' if not night else '#ffd98a', .15, vary=.05, edge=0, dirt=.2, glow=2.5 if night else 0)
            for i in range(3):
                for k in (-1, 1):
                    b.box(-.12+i*.11, k*.079, .128, .07, .012, .026, gl)
            b.box(.155, 0, .128, .012, .10, .026, gl)
            b.box(-.33, 0, .10, .2, .13, .012, mat('#7a5230', .8, vary=.1))    # 조종석
            for k in (-1, 1):
                b.box(-.33, k*.083, .10, .22, .035, .035, white)
            b.cyl((-.40, 0, .1), (-.40, 0, .18), .008, white, n=6)
            st = mat('#cfd6da', .35, metal=.5, vary=0)
            for i in range(6):                                                   # 뱃전 난간
                t = .08+i*.165
                for k in (-1, 1):
                    b.cyl((-.5+t, k*half(t)*.93, sheer(t)), (-.5+t, k*half(t)*.93, sheer(t)+.07), .0045, st, n=4)
                    if i < 5:
                        t2 = t+.165
                        b.cyl((-.5+t, k*half(t)*.93, sheer(t)+.068), (-.5+t2, k*half(t2)*.93, sheer(t2)+.068), .0035, st, n=4)
        tube([(-.40+.045*math.cos(a*pi/6), 0, .19+.045*math.sin(a*pi/6)) for a in range(13)], .006, mat('#5b3b22', .6, vary=0), smooth=False)
        H = 1.22
        mast = mat('#f1efe6', .4, vary=0, edge=.2)
        beam((.10, 0, .12), (.10, 0, H), .013, mast, r2=.008)
        beam((.09, 0, .27), (-.42, -.05, .26), .011, mast)
        ln = mat('#eef1f2', .5, vary=0, edge=0, dirt=0)
        with Bits(0) as b:
            for q in ((.50, 0, .155), (-.48, 0, .12)):
                b.cyl(q, (.10, 0, H-.02), .0032, ln, n=4)
            for k in (-1, 1):
                b.cyl((.06, k*.135, .12), (.10, k*.075, H*.62), .0032, ln, n=4)
                b.cyl((.10, k*.075, H*.62), (.10, 0, H-.06), .0032, ln, n=4)
                b.cyl((.10, 0, H*.62), (.10, k*.075, H*.62), .006, mast, n=4)
        sm = mat(main, .6, vary=.03, edge=0, dirt=.25) if not night else mat('#fff3e0', .6, vary=.03, glow=2)

        def ms(u, v):                                       # 큰돛: 뒷전이 둥글게 부푼다
            w = .50*(1-u)**.85+.045*math.sin(pi*u)
            q = math.sin(pi*v)*.075*(1-u*.7)+.05*v*(1-u)
            return (.085-w*v, -q, .29+(H-.33)*u)
        surface(ms, 16, 10, sm, .005)

        def jb(u, v):
            a, c = Vector((.485, 0, .17)), Vector((.115, 0, H*.88))
            f = a.lerp(c, u)
            w = .40*(1-u)**1.05
            return (f.x-w*v, -(math.sin(pi*v)*.075*(1-u)+.07*v*(1-u)), f.z+.02*v*(1-u))
        surface(jb, 14, 8, mat(jib, .6, vary=.03, edge=0, dirt=.25) if not night else mat('#fff3e0', .6, vary=.03, glow=2), .005)
        seam = mat('#c9d3d8', .6, vary=0, edge=0, dirt=0)
        for u in (.16, .33, .5, .67, .83):
            tube([tuple(Vector(ms(u, v/6))+Vector((0, -.006, 0))) for v in range(7)], .0035, seam, smooth=False, res=0)
        for u in (.25, .5, .72):
            tube([tuple(Vector(jb(u, v/6))+Vector((0, -.006, 0))) for v in range(7)], .003, seam, smooth=False, res=0)
        if band:                                            # 돛의 색띠
            surface(lambda u, v: tuple(Vector(ms(.02+.15*u, v))+Vector((0, -.008, 0))), 3, 8, mat(band, .6, vary=.02, edge=0, dirt=.2))
            surface(lambda u, v: tuple(Vector(ms(.20+.05*u, v))+Vector((0, -.008, 0))), 2, 8, mat(band, .6, vary=.02, edge=0, dirt=.2))
        mesh([(.10, 0, H), (.10, 0, H-.055), (-.01, -.03, H-.03)], [(0, 1, 2)], mat(stripe, .6, vary=0, edge=0))
    if night:                                               # 돛대를 따라 단 꼬마등
        c, s = math.cos(rz), math.sin(rz)
        for (u0, z0), (u1, z1) in (((.50, .17), (.10, 1.2)), ((-.48, .13), (.10, 1.2))):
            for i in range(9):
                q = (i+.5)/9
                u = u0+(u1-u0)*q
                ball(x+u*L*c, y+u*L*s-.02, .02+L*(z0+(z1-z0)*q), .021, mat(('#ffd98a', '#ff9ac0', '#9fe0ff')[i % 3], .4, vary=0, glow=4), sub=1)
    if crew:
        c, s = math.cos(rz), math.sin(rz)
        for u, col in ((-.31, '#ef5d4c'), (-.22, '#2f86d2')):
            folk(x+u*L*c-.05*L*s, y+u*L*s+.05*L*c, .02+.10*L, .30, col, '#33507e', seed+int(u*10), pose='sit', face=rz)


def cruiser(x, y, rz=0.0, L=1.3, night=False):
    """불 밝힌 유람선"""
    w = mat('#fbfcfb', .35, vary=.02, coat=.4)
    gl = mat('#2a4a60' if not night else '#ffd27a', .2, vary=.05, edge=0, glow=3 if night else 0)
    wake(x, y, rz, L, 77, .3, 170)
    with group(at(x, y, 0, rz, L)):
        pts = [(-.5, -.13), (.22, -.14), (.42, -.08), (.54, 0), (.42, .08), (.22, .14), (-.5, .13)]
        prism([(a*.94, b_*.8) for a, b_ in pts], -.03, .06, mat('#c9382c', .5, vary=.04), 0)
        prism(pts, .02, .11, w, .01)
        prism([(a*1.004, b_*1.02) for a, b_ in pts], .085, .02, mat('#1c67b5', .4, vary=0), 0)
        with Bits(.006) as b:
            b.box(-.08, 0, .13, .72, .22, .11, w)
            b.box(-.12, 0, .25, .58, .19, .10, w)
            b.box(.10, 0, .36, .16, .14, .08, w)
            for i in range(9):
                for k in (-1, 1):
                    b.box(-.39+i*.075, k*.111, .16, .048, .01, .05, gl)
                    if i < 7:
                        b.box(-.36+i*.075, k*.096, .275, .048, .01, .045, gl)
            b.box(.183, 0, .385, .01, .11, .035, gl)
            b.box(-.08, 0, .24, .76, .25, .012, w)
            b.box(-.12, 0, .35, .62, .22, .012, w)
            b.cyl((.05, 0, .44), (.05, 0, .60), .006, w, n=5)
            b.box(-.28, 0, .36, .08, .07, .10, mat('#f2b632', .5, vary=0))


# ------------------------------------------------------------------ 백사장과 테트라포드
def tetrapod(b, x, y, z, r, seed, m):
    rr = random.Random(seed)
    q = Matrix.Rotation(rr.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(rr.choice((0, 0, 1.0, 1.9))+rr.uniform(-.2, .2), 3, 'X')
    c = Vector((x, y, z+r*.45))
    for d in ((0, 0, 1), (.943, 0, -.333), (-.471, .816, -.333), (-.471, -.816, -.333)):
        e = q @ Vector(d)
        b.cyl(c-e*r*.08, c+e*r*.88, r*.34, m, r2=r*.235, n=10)
        b.cyl(c+e*r*.88, c+e*r*.95, r*.235, m, r2=r*.17, n=10)


BEACH = [(-4.62, -2.35), (-4.05, -2.55), (-3.3, -3.05), (-2.55, -3.35), (-1.75, -3.75), (-1.15, -4.25), (-.95, -4.75), (-3.8, -4.75), (-4.62, -4.0)]


def on_beach(x, y, e=.0):
    ins = False
    for i in range(len(BEACH)):
        (x0, y0), (x1, y1) = BEACH[i], BEACH[i-1]
        if (y0 > y) != (y1 > y) and x < (x1-x0)*(y-y0)/(y1-y0)+x0:
            ins = not ins
    return ins


def beach(t, night):
    sand = mat('#e2c59a' if not night else '#d9b98c', **SAND)
    # 모래밭: 물가로 낮아진다
    cx, cy = -3.7, -4.4

    def f(u, v):
        n = len(BEACH)
        k = u*(n-1e-6)
        i = int(k)
        p = Vector(BEACH[i % n]).lerp(Vector(BEACH[(i+1) % n]), k-i)
        x, y = cx+(p.x-cx)*v, cy+(p.y-cy)*v
        edge = 1 if y > -4.6 else 0
        return (x, y, .11-.14*(v**4)*edge+.015*noise.noise(Vector((x*2.2, y*2.2, 0))))
    surface(f, 72, 16, sand)
    # 젖은 물가의 거품 두 겹
    rr = random.Random(4)
    pts = []
    for i in range(5):
        a, b = Vector(BEACH[i]), Vector(BEACH[i+1])
        for k in range(46):
            q = a.lerp(b, rr.random())
            d = Vector((.45, .85))
            for o, w_ in ((.03, .05), (.24, .035)):
                e = o+rr.gauss(0, .028)+.05*math.sin(q.x*7)
                if clip_xy(q.x+d.x*e, q.y+d.y*e, .36):
                    pts.append((q.x+d.x*e, q.y+d.y*e, w_*rr.uniform(.5, 1.25)))
    foam_patch(pts)
    con = mat('#cfc6b2' if not night else '#aab0c8', .95, vary=.24, scale=5, bump=.7, bscale=20, edge=.35)
    with Bits(0) as b:                                       # 물가 끝의 테트라포드
        for i, (x, y, z) in enumerate([(-1.15, -4.42, .0), (-.72, -4.58, -.04), (-.78, -4.18, -.05), (-1.3, -4.02, .0), (-.36, -4.38, -.08), (-.98, -4.32, .34), (-.62, -4.46, .30), (-1.62, -4.4, .06), (-1.38, -4.55, .3), (-.42, -4.66, .02)]):
            tetrapod(b, x, y, z, .33, i+3, con)
    if t >= 1:
        spots = [(-3.95, -3.35, .52, '#ffffff', '#ef5d4c'), (-3.1, -3.95, .5, '#ffffff', '#2f8fd0'), (-4.0, -4.3, .46, '#fff4d0', '#f2b632')]
        for x, y, r, c1, c2 in spots:
            parasol(x, y, .1, r, c1, c2, h=.95)
            with Bits(.01) as b:
                for k in (-1, 1):                            # 줄무늬 돗자리
                    for j in range(5):
                        b.box(x+k*.2, y-.12+(j-2)*.09, .11, .24, .085, .018, mat((c2, '#fffaf0')[j % 2], .8, vary=.05))
        folk(-3.45, -3.6, .1, .55, '#ffcf3f', '#2f86d2', 3, pose='walk')
        folk(-2.5, -4.05, .1, .55, '#ef5d4c', '#ffffff', 5, pose='wave', face=pi/2)
        folk(-2.2, -4.15, .1, .4, '#38b07a', '#33507e', 6, pose='walk', face=pi/2)
        folk(-3.45, -4.45, .1, .52, '#ffffff', '#ef5d4c', 9, dress=True, long=True, face=pi/2)
        with Bits(.01) as b:                                 # 모래성
            for a, c, h in ((-2.75, -4.45, .12), (-2.62, -4.48, .16), (-2.7, -4.34, .09)):
                b.cyl((a, c, .1), (a, c, .1+h), .06, sand, .045)
                b.cyl((a, c, .1+h), (a, c, .16+h), .05, sand, .0)
        ball(-1.95, -4.35, .19, .085, mat('#ff6f5e', .4, vary=0, coat=.4), sub=3)


# ------------------------------------------------------------------ 마린시티
def crystal(x, y, z, w, d, h, slope, seed, night, top='#bfe6f2', low='#2c6f96', nf=20, na=22, twist=.0, lean=.0, power=2.4, rz=0.0):
    """돛처럼 휜 유리탑. slope(q): q(-1 왼쪽 ~ 1 오른쪽)에서 꼭대기 높이의 비율. 판유리마다 비침이 다르다."""
    rr = random.Random(seed)
    g = glass(top if not night else '#4a6fc0', low if not night else '#1b2c66', .10, z, z+h, glow=0)
    warm = [mat(c, .4, vary=0, glow=3) for c in ('#ffd98a', '#fff0c4', '#ffb765')]
    fr = mat('#e9eef1' if not night else '#7f92cc', .4, vary=.03, edge=.3)
    core = mat('#3b6c88' if not night else '#1a2550', .4, vary=0, edge=0)

    def at_(a, q):                                           # 둘레 a, 높이비율 q
        c, s = math.cos(a), math.sin(a)
        X = abs(c)**(2/power)*(1 if c > 0 else -1)
        Y = abs(s)**(2/power)*(1 if s > 0 else -1)
        k = 1-.16*q*q+.05*math.sin(pi*q)                    # 배가 살짝 부른 돛
        return X*k, Y*k

    def pt(a, zf, out=1.0):
        X, Y = at_(a, zf)
        H = slope(X)
        z_ = min(zf, H)
        X, Y = at_(a, z_)
        return Vector((X*w/2*out+lean*z_*z_, Y*d/2*out, z_*h))
    with group(at(x, y, z, rz)):
        with Bits(0) as b:
            for j in range(nf):
                z0, z1 = j/nf, (j+1)/nf
                for i in range(na):
                    a0, a1 = 2*pi*i/na, 2*pi*(i+1)/na
                    am = (a0+a1)/2
                    if math.sin(am) > .45:                    # 뒷면은 생략
                        continue
                    if z0 >= slope(at_(am, z0)[0])-.004:
                        continue
                    q = .84
                    A = am+(a0-am)*q
                    B = am+(a1-am)*q
                    m = rr.choice(warm) if night and rr.random() < .34 else g
                    b.quad((pt(A, z0+.10/nf), pt(B, z0+.10/nf), pt(B, z1-.12/nf), pt(A, z1-.12/nf)), m)
            for j in range(1, nf+1):                          # 층마다 도는 흰 띠
                zz = j/nf
                for i in range(na):
                    a0, a1 = 2*pi*i/na, 2*pi*(i+1)/na
                    if math.sin((a0+a1)/2) > .45 or zz > slope(at_(a0, zz)[0]) or zz > slope(at_(a1, zz)[0]):
                        continue
                    if j % 2 == 0:
                        b.cyl(pt(a0, zz, 1.012), pt(a1, zz, 1.012), .009, fr, n=4)
        # 속과 꼭대기
        N = 40
        vs = [pt(2*pi*i/N, v/8*1.0, .975) for v in range(9) for i in range(N)]
        fs = [(v*N+i, v*N+(i+1) % N, (v+1)*N+(i+1) % N, (v+1)*N+i) for v in range(8) for i in range(N)]
        mesh(vs, fs, core)
        rim = [pt(2*pi*i/N, 1.0, 1.0) for i in range(N)]
        c = sum(rim, Vector())/N
        mesh(rim+[c], [(i, (i+1) % N, N) for i in range(N)], mat('#dfe7ea' if not night else '#5a6cab', .5, vary=.05))
        tube([tuple(p+Vector((0, 0, .01))) for p in rim], .022, fr if not night else mat('#7fe3ff', .4, vary=0, glow=2.5), closed=True, smooth=False)
        with Bits(0) as b:                                    # 모서리의 곧은 살
            for a in (pi, 1.25*pi, 1.5*pi, 1.75*pi, 2*pi):
                pr = None
                for k in range(13):
                    p = pt(a, k/12, 1.02)
                    if pr is not None and (p-pr).length > .01:
                        b.cyl(pr, p, .014, fr, n=5)
                    pr = p


def marine_city(t, night):
    land = [(1.25, 4.62), (1.25, 3.3), (1.75, 2.72), (2.6, 2.35), (3.5, 2.05), (4.62, 1.9), (4.62, 3.9), (4.0, 4.62)]
    st = brick('#cfc8ba' if not night else '#8b93b8', '#b3ab9b' if not night else '#6f78a4', '#8d8678' if not night else '#4a5284', .34, .12, .014)
    prism(land, -.1, .38, st, .03, mat('#d9d3c4' if not night else '#8f97bb', .85, vary=.1, scale=4, bump=.3))
    railing([(1.33, 4.4), (1.33, 3.36), (1.82, 2.80), (2.64, 2.43), (3.53, 2.13), (4.5, 1.98)], .28, .15, posts=.2, r=.011)
    q = '#9fb0d8' if night else None
    z = .28
    crystal(1.95, 3.72, z, .82, .8, 3.5, lambda X: .80+.20*max(-1, min(1, X))-.10*(1-X)**2*.5, 1, night, '#a9dcec', '#246a94', 22, 24)
    crystal(2.92, 3.62, z, .95, .85, 4.3, lambda X: .86-.14*X-.09*(1+X)**2*.5+.0, 2, night, '#c3e9f3', '#2f7da6', 26, 24)
    crystal(3.98, 3.42, z, .86, .8, 3.7, lambda X: .82+.18*X-.05*(1-X)**2, 3, night, '#a4d3ea', '#2a6592', 23, 24)
    crystal(3.35, 2.72, z, .74, .55, 1.75, lambda X: 1-.26*(X+.2)**2, 4, night, '#bfeef0', '#2b8c9c', 11, 20)
    # 아래층 가게와 가로수
    with Bits(.012) as b:
        wl = mat('#f3efe6' if not night else '#8f9ac6', .6, vary=.05)
        gl = mat('#8fd0e0' if not night else '#ffd68a', .2, vary=.08, edge=0, glow=0 if not night else 3)
        for x, y, w in ((2.3, 2.95, .8), (4.15, 2.55, .75)):
            b.box(x, y, z, w, .42, .30, wl)
            b.box(x, y, z+.30, w+.08, .5, .04, mat('#ffffff' if not night else '#aab6e0', .6, vary=0))
            for i in range(4):
                b.box(x-w/2+(i+.5)*w/4, y-.213, z+.05, w/4-.05, .012, .18, gl)
    for i, (x, y) in enumerate(((1.62, 3.1), (2.0, 2.78), (2.85, 2.5), (3.78, 2.2), (4.3, 2.12))):
        leaves([(x, y, z+.24, .13, .13, .14)], 'dark', .06, 200, i)
        cyl(x, y, z, .018, .16, mat('#7a5a3e', .9, vary=.2), n=6)


def dongbaek():
    """뒤쪽의 동백섬: 바위를 두르고 솔숲을 인 나지막한 섬(첫 두 단계)."""
    C = ('#978c7a', '#c4b192', '#756b5c')
    for x, y, r, sz, k in ((2.45, 3.35, .55, .62, 4), (3.0, 2.95, .58, .58, 8), (3.65, 2.85, .60, .60, 9), (4.1, 3.2, .48, .7, 11), (3.3, 3.5, 1.0, .42, 12), (2.7, 3.85, .6, .6, 13), (2.05, 3.6, .30, .5, 14), (2.55, 2.75, .20, .6, 15)):
        crag(x, y, -.06, r, k, C, sz, 1.1, .9)
    ball(3.3, 3.55, .22, 1, mat('#86ab54', **GRASS), .98, .62, .34, sub=4, rough=.14, seed=2)
    leaves([(2.75, 3.25, .42, .22, .18, .16), (3.75, 3.15, .42, .26, .18, .17), (3.2, 3.1, .46, .20, .15, .14)], ('#4f8d3a', '#6da646', '#8fbf55', '#aed36c'), .08, 190, 5)
    rr = random.Random(6)
    for i in range(7):
        a = i*.9
        haesong(3.3+.72*math.cos(a)*rr.uniform(.4, 1), 3.68+.34*math.sin(a), .42+.08*rr.random(), rr.uniform(.8, 1.15), i+2, pads=5)
    X, Y, Z = 3.95, 2.78, .28                                 # 하얀 등대
    cyl(X, Y, Z-.05, .16, .08, mat('#d6d2c6', .9, vary=.1), n=18)
    cyl(X, Y, Z, .115, .66, mat('#f2f4f3', .45, vary=.03), r2=.082, n=20)
    for z in (.18, .42):
        cyl(X, Y, Z+z, .112-.05*z, .07, mat('#e4483a', .45, vary=.03), r2=.108-.05*z, n=20)
    cyl(X, Y, Z+.66, .13, .03, mat('#e9ecec', .5, vary=0), n=18)
    railing([(X+.12*math.cos(a*pi/5), Y+.12*math.sin(a*pi/5)) for a in range(11)], Z+.69, .07, posts=.08, r=.006)
    cyl(X, Y, Z+.69, .055, .11, mat('#ffe9a0', .3, vary=0, glow=3), n=12)
    cyl(X, Y, Z+.80, .085, .08, mat('#e4483a', .4, vary=0), r2=.01, n=14)


# ------------------------------------------------------------------ 불꽃
def burst(g, c, R, cols, seed, n=80, inner=None, droop=.16, thick=.019, core=True):
    """한 송이: 안쪽은 흐리고 끝은 밝은 가는 꼬리들. 중력으로 조금 처진다."""
    rr = random.Random(seed)
    c = Vector(c)
    ga = pi*(3-math.sqrt(5))
    A, B = lin(cols[0], 1.05), lin(cols[1], 1.15)
    white = lerp3(B, (1.2, 1.15, 1.0), .45)
    for i in range(n):
        zz = 1-2*(i+.5)/n
        rad = math.sqrt(1-zz*zz)
        a = ga*i+rr.uniform(-.12, .12)
        d = Vector((rad*math.cos(a), rad*math.sin(a), zz))
        L = R*rr.uniform(.86, 1.05)
        pts, rs, cs, al = [], [], [], []
        K = 7
        for k in range(K):
            q = .16+.84*k/(K-1)
            p = c+d*L*(1-(1-q)**1.7)-Vector((0, 0, droop*R*q*q))
            pts.append(p)
            rs.append(thick*(.25+.75*q))
            cs.append(lerp3(A, B, min(1, q*1.15)) if k < K-1 else white)
            al.append(max(0, min(1, (q-.10)*1.25))**1.1)
        g.trail(pts, rs, cs, al)
        tip = pts[-1]
        g.disc(tip, thick*2.6, white, 1.0, n=6, k=(1, 1, .8, 0))
        if rr.random() < .6:                                 # 끝에서 흩어지는 불티
            for _ in range(2):
                p = tip+d*rr.uniform(.02, .16)*R+Vector((rr.gauss(0, .03), rr.gauss(0, .03), rr.gauss(-.03, .03)))*R
                g.disc(p, thick*rr.uniform(.7, 1.5), B, rr.uniform(.5, .95), n=5, k=(1, 1, .7, 0))
    if inner:
        burst(g, c, R*.52, inner, seed+50, int(n*.42), None, droop, thick*.85, False)
    if core:
        g.disc(c, R*.30, (1.2, 1.12, .95), .75)
        g.disc(c+Vector((0, .3, 0)), R*1.12, A, .09, k=(1, .7, .3, 0))


def willow(g, c, R, seed, n=46):
    """금빛 수양버들 불꽃"""
    rr = random.Random(seed)
    c = Vector(c)
    G1, G2 = lin('#f08a10', 1.0), lin('#ffc23c', 1.15)
    for i in range(n):
        a = 2*pi*i/n+rr.uniform(-.1, .1)
        e = rr.uniform(.05, 1.25)
        d = Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)))
        L = R*rr.uniform(.8, 1.05)
        K = 12
        pts, rs, cs, al = [], [], [], []
        for k in range(K):
            q = k/(K-1)
            pts.append(c+d*L*(1-(1-q)**1.8)-Vector((0, 0, R*.85*q**2.3)))
            rs.append(.014*(1-.55*q))
            cs.append(lerp3(G2, G1, q))
            al.append((1-q)**.55*.92 if k else .3)
        g.trail(pts, rs, cs, al)
        for k in range(4, K, 2):
            if rr.random() < .7:
                g.disc(pts[k]+Vector((rr.gauss(0, .02), 0, rr.gauss(0, .03))), .022, G2, .9, n=5, k=(1, 1, .7, 0))
    g.disc(c, R*.28, (1.2, 1.1, .8), .7)


def riser(g, x, y, z0, z1, col, sx=.0):
    pts = [Vector((x+sx*(1-k/9)**2, y, z0+(z1-z0)*k/9)) for k in range(10)]
    g.trail(pts, [.006+.010*k/9 for k in range(10)], [lin(col, 1.1)]*10, [.05+.75*(k/9)**1.6 for k in range(10)])


def shimmer(g, x, y, col, L, w, n, seed, a=.8):
    """물에 비친 불빛: 앞쪽으로 길게, 잔물결에 끊긴 조각들."""
    rr = random.Random(seed)
    for _ in range(n):
        t = rr.random()**1.25
        px = x-.20*t*L+rr.gauss(0, w*(.35+.65*t))
        py = y-t*L
        if not clip_xy(px, py, .38) or on_beach(px, py-.12):
            continue
        ww, hh = w*rr.uniform(.35, .95), rr.uniform(.010, .022)
        q = a*(1-t)**.7*rr.uniform(.55, 1)
        z = .02+rr.uniform(0, .006)
        g.add([Vector((px-ww, py, z)), Vector((px, py-hh, z)), Vector((px+ww, py, z)), Vector((px, py+hh, z))], [(0, 1, 2, 3)], [col]*4, [0, q, 0, q])


def night_lights():
    g = Glow()
    # 케이블의 등 알갱이
    pal = ('#ffd36a', '#ff8fd0', '#8fd8ff', '#fff2c8')
    n = 74
    for l in (-HW-.20, HW+.20):
        for i in range(n+1):
            s = E1+(E2-E1)*i/n
            g.disc(Vector(P(s, l, cable_z(s)+.03))+Vector((0, -.05, .02)), .062, lin(pal[i % 4], 1.25), 1.0, n=8, k=(1, .85, .2, 0))
    stops = [(0, '#19c8ff'), (.2, '#3f7dff'), (.36, '#a24dff'), (.5, '#ff4fa8'), (.64, '#ff8a3c'), (.8, '#ffd23c'), (1, '#4fe08a')]

    def led(x):
        u = max(0, min(1, (x+4.6)/9.2))
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if u <= b:
                return lerp3(lin(ca), lin(cb), (u-a)/(b-a))
    for i in range(46):                                      # 트러스 아래의 색등과 물그림자
        s = -4.6+i*.205
        p = P(s, -HW-.05, ZB)
        c = led(p[0])
        g.disc(Vector(p)+Vector((0, -.06, 0)), .075, tuple(k*1.3 for k in c), 1.0, n=8, k=(1, .8, .15, 0))
        shimmer(g, p[0]+.05, p[1]-.25, c, 2.0, .085, 15, i, .85)
    for i in range(12):                                      # 가로등 무리
        for k in (-1, 1):
            g.disc(Vector(P(-4.75+i*.86, k*(HW-.20), ZD+.44))+Vector((0, -.08, 0)), .15, lin('#ffd890'), .85, n=10)
    for s in (T1, T2):                                       # 주탑을 비추는 빛과 물그림자
        for k in (-1, 1):
            p = P(s, k*(HW+.2), 0)
            shimmer(g, p[0], p[1]-.7, lin('#4fc8ff'), 2.5, .13, 46, int(s*9+k), .95)
            shimmer(g, p[0], p[1]-1.2, lin('#d06cff'), 2.2, .11, 26, int(s*9+k)+40, .8)
        q = P(s, 0, 1.0)
        g.disc(q, .9, lin('#4aa8ff'), .16, k=(1, .6, .2, 0))
    for x, y, c in ((-2.6, -1.0, '#ff5f8f'), (.4, -2.6, '#ffb03c'), (2.9, -3.0, '#9a7cff'), (-3.5, .9, '#58d0ff')):   # 불꽃의 물비늘
        shimmer(g, x, y+.7, lin(c, 1.2), 1.7, .15, 44, int(x*10), .85)
    # 하늘
    burst(g, (.35, 3.9, 4.9), 1.5, ('#e0126e', '#ff4f9c'), 11, 100, ('#f59a00', '#ffc928'))
    burst(g, (3.0, 4.1, 5.9), 1.12, ('#0b62e0', '#2fb0ff'), 12, 80, ('#7a3cff', '#b07aff'))
    burst(g, (-2.5, 4.1, 4.85), .98, ('#0c9a4a', '#46d86a'), 13, 76, ('#f05a14', '#ff9a3c'))
    willow(g, (1.75, 4.3, 5.7), 1.1, 14)
    burst(g, (-1.2, 4.2, 5.35), .52, ('#7a22e0', '#b46cff'), 15, 46, thick=.015)
    burst(g, (4.25, 4.0, 5.35), .46, ('#f0641a', '#ffb02e'), 16, 36, thick=.014)
    riser(g, .35, 3.9, 2.0, 4.5, '#ffb03c', .1)
    riser(g, 3.0, 4.1, 4.4, 5.4, '#4fb8ff', -.05)
    riser(g, -2.5, 4.1, 2.9, 4.4, '#6fe07c', .08)
    g.done()

    def pl(p, col, e, r=.25):                                # 진짜 빛도 몇 개. 기울인 자리에 놓는다
        li = bpy.data.lights.new('p', 'POINT')
        li.energy, li.color, li.shadow_soft_size = e, hexc(col)[:3], r
        ob = bpy.data.objects.new('p', li)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = SKEW @ Vector(p)
    for s in (T1, T2):
        p = P(s, -1.5, .7)
        pl(p, '#46b8ff', 45)
    pl(P(3.0, -1.9, 1.2), '#ffa060', 55)
    pl((-3.2, -3.9, 1.6), '#ffc878', 38)


def night_sea():
    """밤바다: 불꽃과 다리 빛이 번진 자리를 바다 재질에 스스로 빛나게 넣는다."""
    m = sea('#0b2a72', '#1b55b0', '#3f8fe0', crest=.22, foam=.8)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    L = nt.links.new
    pc = coords(nt)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.3, 4.2, 1)
    L(pc, mp.inputs['Vector'])
    rip = ramp(nt, noise_node(nt, mp.outputs[0], 2.4, 5, .8), (.40, (.10, .10, .10)), (.56, (.55, .55, .55)), (.66, (1.5, 1.5, 1.5)))
    tot = None
    for x, y, r, sy, c, k in ((-2.7, -.9, 1.5, .8, '#ff3f86', .75), (.2, -2.9, 1.9, .7, '#ff9a2e', .62), (3.0, -3.2, 1.5, .8, '#7a5cff', .8), (-3.6, .6, 1.3, .8, '#28c0ff', .7),
                              (.4, 3.4, 1.7, .7, '#ff4f9a', .6), (-.9, -1.3, 1.2, .6, '#b45cff', .7), (1.2, 1.9, 1.4, .7, '#38a8ff', .5)):
        a = nt.nodes.new('ShaderNodeVectorMath')
        a.operation = 'SUBTRACT'
        a.inputs[1].default_value = (x, y, 0)
        L(pc, a.inputs[0])
        s = nt.nodes.new('ShaderNodeVectorMath')
        s.operation = 'MULTIPLY'
        s.inputs[1].default_value = (1/r, 1/(r*sy), 0)
        L(a.outputs[0], s.inputs[0])
        d = nt.nodes.new('ShaderNodeVectorMath')
        d.operation = 'LENGTH'
        L(s.outputs[0], d.inputs[0])
        q = lin(c, k)
        g = ramp(nt, d.outputs['Value'], (0, q), (.35, tuple(v*.6 for v in q)), (.7, tuple(v*.18 for v in q)), (1, (0, 0, 0)))
        tot = g if tot is None else mixc(nt, 1.0, tot, g, 'ADD')
    L(mixc(nt, 1.0, tot, rip, 'MULTIPLY'), b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.0
    return m


def build(t):
    night = t >= 3
    floor(night_sea() if night else sea('#0b5b98', '#1f97c0', '#6fdcd6', reach=1.1))
    bridge(night)
    traffic((.35, .5, .62, .72)[t], night)
    beach(t, night)
    yacht(1.15, -3.25, 1.5, .14, '#1c67b5', seed=3, night=night, band='#2f86d2')
    if t < 2:
        dongbaek()
    else:
        marine_city(t, night)
    if t >= 1:
        yacht(-1.55, -1.75, 1.22, .30, '#e4572e', seed=5, night=night, band='#ff8f5c')
        yacht(3.35, -4.0, 1.12, -.12, '#f2b632', seed=8, night=night, band='#ffd34d', crew=False)
        if not kit.NOFLOOR:
            seabird(-3.25, -1.75, .9, .55, .5)
    if t >= 2:
        cruiser(-3.5, .15, .22, 1.35, night)
        yacht(.35, 3.3, .8, .3, '#38b07a', seed=12, night=night, crew=False)
        buoyc = mat('#ee4d3a', .35, vary=.03, coat=.4)
        for x, y in ((-2.6, -2.4), (-1.6, -2.95), (-.6, -3.7)):
            ball(x, y, .05, .09, buoyc, sub=3)
    if t >= 3:
        night_lights()
        for i, (x, y) in enumerate(((-4.15, -2.95), (-3.75, -2.88), (-3.0, -3.35), (-2.75, -3.62), (-2.05, -3.95), (-1.7, -4.05))):
            folk(x, y, .08, (.54, .56, .4, .55, .52, .56)[i], ('#ffd34d', '#ff8fb8', '#8fe0ff', '#ffffff', '#ff8a5c', '#b8f0a0')[i], '#4a5c98', 20+i, face=pi/2, pose='wave' if i % 3 == 1 else 'stand')
