"""6 부산항 컨테이너 부두: 배 위로 붐을 뻗은 붉은 안벽 크레인, 컨테이너를 가득 실은 배, 비스듬한 안벽.

부두는 칸을 비스듬히 가른다. u는 바다에서 뭍으로, v는 안벽을 따라 뒤로 가는 자리다.
"""
from fine import *

A = math.radians(33)
CA, SA = math.cos(A), math.sin(A)
QZ = .46                                                       # 안벽 높이
UE = -.10                                                      # 안벽 끝선


def uv(u, v):
    return (u*CA-v*SA, u*SA+v*CA)


def frame(u, v, z, turn=0.0, s=1.0):
    """turn 0이면 안에서 +X가 뭍 쪽(u), +Y가 안벽 뒤쪽(v)."""
    x, y = uv(u, v)
    return at(x, y, z, A+turn, s)


def inside(u, v, m=.55):
    x, y = uv(u, v)
    if not clip_xy(x, y, m):
        return False
    dx, dy = abs(x)-(W/2-1.25), abs(y)-(D/2-1.35)
    return not (dx > 0 and dy > 0 and math.hypot(dx, dy) > 1.25-m+.1)


# ------------------------------------------------------------------ 컨테이너
# 붉은 크레인이 도드라지도록 짐은 파랑, 초록, 회색을 많이 쓴다
CC = ('#2f6db4', '#2a4f8f', '#3c9163', '#2f6db4', '#d9dcd6', '#2f9aa8', '#3f7fc4', '#c9cfcc', '#5c9a4c', '#2a4f8f', '#e8b437', '#8e3a34', '#2f9aa8', '#3c9163')
CW, CH, CL = .40, .40, .98


class Boxes:
    """컨테이너를 색마다 한 덩어리로 모은다. 골이 진 옆벽, 모서리 기둥, 문짝의 빗장."""

    def __init__(self, R=None):
        self.d = {}
        self.R = R or Matrix.Identity(4)
        self.rr = random.Random(5)

    def add(self, x, y, z, c, L=CL, rz=0.0, w=CW, h=CH, R=None):
        R = (R or self.R) @ at(x, y, z, rz)
        b = Bits(0)
        m = mat(c, .5, vary=.13, scale=3.2, edge=.32, dirt=.7)
        g = mat('#c9ccc8', .4, metal=.3, vary=.05)
        n = max(5, int(L/.085))
        t = .05
        e = .013
        for s in (-1, 1):                                      # 골진 옆벽
            vs = []
            for i in range(n*2+1):
                X = -L/2+t+(L-2*t)*i/(n*2)
                Y = s*(w/2-(e*2.2 if i % 2 else e*.2))
                vs += [(X, Y, t), (X, Y, h-t*.8)]
            fs = [(2*i, 2*i+2, 2*i+3, 2*i+1) if s < 0 else (2*i+1, 2*i+3, 2*i+2, 2*i) for i in range(n*2)]
            b.put(m, vs, fs)
        b.box(0, 0, h-.03, L-.02, w-.02, .022, m)
        for i in range(n):                                     # 지붕의 골
            b.box(-L/2+t+(L-2*t)*(i+.5)/n, 0, h-.012, (L-2*t)/n*.5, w-.1, .012, m)
        b.box(0, 0, .02, L-.02, w-.03, .03, m)
        for sx in (-1, 1):
            b.box(sx*(L/2-.028), 0, .03, .03, w-.07, h-.06, m)
            for sy in (-1, 1):
                b.box(sx*(L/2-.022), sy*(w/2-.022), 0, .046, .046, h, m)
            b.box(sx*(L/2-.02), 0, h-.05, .04, w, .05, m)
            b.box(sx*(L/2-.02), 0, 0, .04, w, .045, m)
        for sy in (-1, 1):
            b.box(0, sy*(w/2-.018), h-.045, L, .036, .045, m)
            b.box(0, sy*(w/2-.018), 0, L, .036, .045, m)
        for sx in (-1, 1):                                     # 문
            X = sx*(L/2-.008)
            b.box(X, 0, .05, .012, .012, h-.1, mat('#23282c', .7, vary=0))
            for k in (-.36, -.14, .14, .36):
                b.cyl((X+sx*.008, k*w, .05), (X+sx*.008, k*w, h-.05), .008, g, n=4)
            for k in (-.25, .25):
                b.box(X+sx*.012, k*w, h*.42, .008, .07, .014, g)
        wh = mat('#f1efe6', .6, vary=.05, edge=0)
        q = self.rr.random()                                   # 글자 없는 표지
        for s in (-1, 1):
            if q < .7:
                b.box(L*.36, s*(w/2-.002), h*.66, .10, .008, .055, wh)
                b.box(L*.36, s*(w/2-.002), h*.56, .07, .008, .025, wh)
            if q < .28:
                b.box(-L*.08, s*(w/2-.002), h*.40, L*.42, .008, .03, wh)
                b.box(-L*.08, s*(w/2-.002), h*.50, L*.42, .008, .07, wh)
        for mm, (v, f) in b.d.items():
            V, F = self.d.setdefault(mm, ([], []))
            k = len(V)
            V.extend(R @ Vector(p) for p in v)
            F.extend(tuple(i+k for i in q_) for q_ in f)
        b.d = {}

    def done(self):
        for m, (v, f) in self.d.items():
            mesh(v, f, m)


# ------------------------------------------------------------------ 안벽 크레인
def lattice(b, a, c, half, m, n, r=.028, up=Vector((0, 0, .26))):
    """두 줄 보 사이를 잇는 가로대와 지그재그."""
    a, c = Vector(a), Vector(c)
    for i in range(n+1):
        p = a.lerp(c, i/n)
        b.cyl(p+Vector((0, -half, 0)), p+Vector((0, half, 0)), r, m, n=5)
        if i < n:
            q = a.lerp(c, (i+1)/n)
            s = 1 if i % 2 else -1
            b.cyl(p+Vector((0, -s*half, 0)), q+Vector((0, s*half, 0)), r*.8, m, n=5)


def girder(b, a, c, w, h, m, stripe=None, n=0):
    """상자꼴 보. stripe면 끝에서부터 흰 띠를 n번 두른다."""
    a, c = Vector(a), Vector(c)
    d = c-a
    L = d.length
    q = d.to_track_quat('X', 'Z').to_matrix().to_4x4()

    def put(m, x0, x1, k):
        R = Matrix.Translation(a) @ q
        vs = [R @ Vector((x, sy*w/2*k, sz*h/2*k)) for x in (x0, x1) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        b.put(m, vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    put(m, 0, L, 1)
    if stripe:
        for i in range(n):
            put(stripe, L-(2*i+1.0)*L/(2*n+2)-L/(2*n+2)*.5, L-(2*i+1.0)*L/(2*n+2)+L/(2*n+2)*.5, 1.03)
    return R_of(a, q)


def R_of(a, q):
    return Matrix.Translation(a) @ q


def crane(u, v, s=1.0, c='#d2405a', top=None, tip='#f7f4ec', raised=0.0, carry='#2f6db4', trolley=-1.75, drop=1.55, lamp_=False, house='#f3f2ec'):
    """안벽 크레인. 안에서 -X가 바다."""
    red = mat(c, .45, vary=.10, scale=4, edge=.5, coat=.15, dirt=.55)
    hi = mat(top, .45, vary=.08, edge=.5, coat=.15) if top else red
    wh = mat(tip, .45, vary=.05, edge=.3)
    yel = mat('#f2b41f', .5, vary=.10, edge=.45)
    blk = mat('#2a2d31', .6, vary=.08, edge=.3)
    wire = mat('#3b3f45', .5, vary=0, edge=0)
    grey = mat('#c7cbc8', .5, metal=.3, vary=.06)
    U0, U1, HV = .0, 2.15, .82                                 # 앞다리, 뒷다리, 반너비
    HB, HP = 5.05, 6.95                                        # 붐 높이, 꼭대기
    with group(frame(u, v, QZ, 0, s)):
        with Bits(.012) as b:
            # 바퀴 받침
            for x in (U0, U1):
                for y in (-HV, HV):
                    b.box(x, y, .30, .24, .74, .13, yel)
                    b.box(x, y, .42, .2, .26, .10, yel)
                    for q in (-1, 1):
                        b.box(x, y+q*.20, .12, .17, .30, .19, yel)
                        for k in (-1, 1):
                            b.cyl((x-.105, y+q*.20+k*.085, .10), (x+.105, y+q*.20+k*.085, .10), .085, blk, n=12)
                    b.box(x, y+math.copysign(.42, y), .22, .14, .07, .14, blk)
            # 다리와 문틀
            for y in (-HV, HV):
                girder(b, (U0, y, .5), (U0, y*.92, HB+.05), .20, .20, red)
                girder(b, (U1, y, .5), (U1, y*.92, HB+.05), .20, .20, red)
                girder(b, (U0, y, 1.42), (U1, y, 1.42), .17, .25, red)
                girder(b, (U0, y*.92, HB-.02), (U1, y*.92, HB-.02), .16, .2, red)
                b.cyl((U0, y*.98, 1.52), (U1, y*.95, HB-.12), .062, red, n=8)
                b.cyl((U1, y*.98, 1.52), ((U0+U1)/2+.02, y*.96, (1.52+HB)/2-.05), .05, red, n=8)
                b.box((U0+U1)/2, y*.965, 3.1, .3, .08, .34, red)
                # 문틀 보 위 난간길
                b.box((U0+U1)/2, y*1.12, 1.55, U1, .16, .02, grey)
            for x in (U0, U1):
                girder(b, (x, -HV, .62), (x, HV, .62), .15, .17, red)
                girder(b, (x, -HV, 1.42), (x, HV, 1.42), .15, .2, red)
                girder(b, (x, -HV*.92, HB-.02), (x, HV*.92, HB-.02), .15, .2, red)
            b.cyl((U1, -HV*.98, 1.5), (U1, HV*.93, HB-.15), .05, red, n=8)
            b.cyl((U1, HV*.98, 1.5), (U1, -HV*.93, HB-.15), .05, red, n=8)
            # 흰 글자판 대신 빈 판
            b.box((U0+U1)/2, -HV-.09, 1.35, .62, .015, .14, wh)
            # 꼭대기 A자 틀
            ap = Vector((U0+.10, 0, HP))
            for y in (-1, 1):
                girder(b, (U0, y*HV*.92, HB+.05), (U0+.10, y*.20, HP), .14, .14, hi)
                b.cyl((U1, y*HV*.92, HB+.08), (U0+.14, y*.18, HP-.05), .055, hi, n=8)
                b.cyl((U0+.02, y*HV*.80, HB+.55), (U1*.72, y*HV*.72, HB+.66), .035, hi, n=6)
            for k in (.32, .62):
                hv = HV*.92+(.20-HV*.92)*k
                b.cyl((U0+.10*k, -hv, HB+.05+(HP-HB)*k), (U0+.10*k, hv, HB+.05+(HP-HB)*k), .045, hi, n=6)
            b.box(U0+.10, 0, HP-.05, .34, .62, .13, hi)
            b.box(U0+.10, 0, HP+.10, .5, .74, .025, grey)
            for y in (-.13, .13):
                b.cyl((U0+.10, y-.03, HP+.22), (U0+.10, y+.03, HP+.22), .10, blk, n=14)
            # 뒷팔과 붐: 나란한 두 보
            G = .30
            back = 3.75
            for y in (-G, G):
                girder(b, (U0-.12, y, HB+.18), (back, y, HB+.18), .13, .25, red)
            girder(b, (back+.05, -G-.10, HB+.18), (back+.05, G+.10, HB+.18), .10, .24, red)
            lattice(b, (U0, 0, HB+.10), (back, 0, HB+.10), G, red, 9)
            for y in (-1, 1):
                b.cyl((U0+.14, y*.16, HP), (back-.35, y*G, HB+.32), .032, hi, n=6)
                b.cyl((U0+.14, y*.16, HP-.02), (U1+.1, y*G, HB+.32), .026, hi, n=6)
            # 난간길
            for y in (-1, 1):
                b.box((back+U0)/2, y*(G+.17), HB+.22, back-U0, .15, .018, grey)
        # 붐
        ang = raised
        BL = 3.15 if raised else 4.05
        hinge = Vector((U0-.16, 0, HB+.18))
        dv = Vector((-math.cos(ang), 0, math.sin(ang)))
        nv = Vector((math.sin(ang), 0, math.cos(ang)))
        P = lambda d, y=0.0, h=0.0: hinge+dv*d+Vector((0, y, 0))+nv*h
        with Bits(.010) as b:
            for y in (-G, G):
                girder(b, P(0, y), P(BL, y), .12, .23, red)
                for i in range(5):                             # 끝의 붉고 흰 띠
                    girder(b, P(BL-.16-i*.44, y), P(BL-.38-i*.44, y), .128, .238, wh)
            for i in range(11):
                b.cyl(P(.05+i*(BL-.1)/10, -G, -.05), P(.05+i*(BL-.1)/10, G, -.05), .028, red, n=5)
                if i < 10:
                    q = 1 if i % 2 else -1
                    b.cyl(P(.05+i*(BL-.1)/10, -q*G, -.05), P(.05+(i+1)*(BL-.1)/10, q*G, -.05), .02, red, n=5)
            girder(b, P(BL, -G-.07), P(BL, G+.07), .10, .23, red)
            for y in (-1, 1):                                  # 난간길
                q = [P(0, y*(G+.09), .1), P(BL, y*(G+.09), .1), P(BL, y*(G+.22), .1), P(0, y*(G+.22), .1)]
                b.quad(q if y < 0 else q[::-1], grey)
            # 비스듬한 당김줄: 붉고 흰 마디
            for d in (1.75, 3.45):
                for y in (-1, 1):
                    a_, c_ = Vector((U0+.02, y*.18, HP+.02)), P(d, y*G, .12)
                    if raised:
                        mid = P(d*.5, y*G*1.2, .75)
                        b.cyl(a_, mid, .026, hi, n=6)
                        b.cyl(mid, c_, .026, wh, n=6)
                        continue
                    n = 7
                    for k in range(n):
                        b.cyl(a_.lerp(c_, k/n), a_.lerp(c_, (k+1)/n), .036, wh if k % 2 else hi, n=6)
                    b.box(c_.x, c_.y, c_.z-.06, .16, .08, .16, hi)
        gr = mat('#eef0ec', .45, vary=.03, edge=.2)
        for y in (-1, 1):
            railing([tuple(P(k*BL/8, y*(G+.22), .1)) for k in range(9)], h=.17, m=red, posts=.42, r=.010)
            railing([(U0, y*(G+.25), HB+.24), (back, y*(G+.25), HB+.24)], h=.18, m=red, posts=.4, r=.010)
            railing([(U0, y*1.19*HV, 1.57), (U1, y*1.19*HV, 1.57)], h=.2, m=gr, posts=.36, r=.010)
        with Bits(.012) as b:
            # 기계실
            x0 = U1+.55
            hm = mat(house, .5, vary=.06, scale=5, edge=.3)
            b.box(x0, 0, HB+.33, 1.25, .98, .60, hm)
            for i in range(13):
                for y in (-1, 1):
                    b.box(x0-.58+i*.097, y*.495, HB+.36, .03, .015, .53, hm)
            b.box(x0, 0, HB+.93, 1.33, 1.06, .045, mat('#d3d9d8', .55, vary=.08, edge=.4))
            for i in range(7):
                b.box(x0-.57+i*.19, 0, HB+.975, .02, 1.04, .015, mat('#eef0ec', .5, vary=.04))
            b.box(x0-.25, .1, HB+.97, .3, .3, .11, grey)
            b.box(x0+.3, -.15, HB+.97, .26, .34, .09, grey)
            b.box(x0-.35, -.505, HB+.36, .16, .02, .34, mat('#4a5b68', .5, vary=0))
            b.box(x0+.2, -.505, HB+.55, .3, .02, .16, blk)
            b.box(x0, -.60, HB+.31, 1.33, .2, .02, grey)
            # 사다리 계단: 뒷다리를 감고 오른다
            for k in range(5):
                z0 = .62+k*.88
                s_ = 1 if k % 2 else -1
                ya, yc = -HV-.22, -HV-.22
                xa, xb = U1-.12-s_*.30, U1-.12+s_*.30
                n = 7
                for i in range(n):
                    b.box(xa+(xb-xa)*(i+.5)/n, ya, z0+.88*(i+1)/n-.02, .09, .17, .018, grey)
                for y in (-.09, .09):
                    b.cyl((xa, ya+y, z0+.02), (xb, ya+y, z0+.88), .013, yel, n=4)
                    b.cyl((xa, ya+y, z0+.18), (xb, ya+y, z0+1.04), .010, yel, n=4)
                b.box(xb+s_*.09, ya, z0+.87, .2, .22, .02, grey)
            # 트롤리, 운전실, 매달린 집게와 컨테이너
            if raised:
                tr = Vector((U0+1.0, 0, HB+.18))
            else:
                tr = Vector((U0+trolley, 0, HB+.18))
            b.box(tr.x, 0, tr.z+.13, .62, .78, .08, yel)
            for sx in (-1, 1):
                for y in (-1, 1):
                    b.cyl((tr.x+sx*.2, y*.33, tr.z+.2), (tr.x+sx*.2, y*.27, tr.z+.2), .07, blk, n=10)
            cab = Vector((tr.x+.52, -.02, tr.z-.72))
            b.box(cab.x, cab.y, cab.z, .34, .44, .40, hm)
            b.box(cab.x-.02, cab.y, cab.z+.08, .345, .38, .24, glass('#9fd3e6', '#3a7390', z0=2, z1=6))
            b.box(cab.x-.02, cab.y, cab.z+.08, .24, .455, .24, glass('#9fd3e6', '#3a7390', z0=2, z1=6))
            b.box(cab.x-.01, cab.y, cab.z-.012, .36, .46, .03, red)
            b.box(cab.x, cab.y, cab.z+.40, .38, .48, .03, red)
            for y in (-.15, .15):
                b.cyl((cab.x, cab.y+y, cab.z+.4), (cab.x, cab.y+y, tr.z), .02, red, n=5)
            zs = tr.z-drop
            for sx in (-.16, .16):
                for y in (-.26, .26):
                    b.cyl((tr.x+sx, y, tr.z), (tr.x+sx*.6, y, zs+.16), .010, wire, n=4)
            b.box(tr.x, 0, zs+.09, .26, .62, .09, yel)
            for y in (-.2, .2):
                b.cyl((tr.x-.05, y, zs+.21), (tr.x+.05, y, zs+.21), .07, blk, n=10)
            b.box(tr.x, 0, zs, .12, .98, .08, yel)
            for y in (-.47, .47):
                b.box(tr.x, y, zs-.02, .40, .06, .09, yel)
                for sx in (-.19, .19):
                    b.box(tr.x+sx, y, zs-.09, .03, .05, .1, blk)
        if carry:
            bx = Boxes()
            bx.add(tr.x, 0, zs-.05-CH, carry, rz=pi/2)
            bx.done()
        if lamp_:
            g = mat('#fff0b8', .3, vary=0, glow=6)
            for q in ((U0-.02, -HV, 1.75), (U0-.02, HV, 1.75), (U1, -HV, 1.75), (U0-.6, 0, HB-.02), (U1-.6, 0, HB-.02)):
                box(*q, .1, .16, .06, g, 0)
            ball(U0+.10, 0, HP+.36, .055, mat('#ff4a3a', .3, vary=0, glow=6), sub=2)


# ------------------------------------------------------------------ 배
def wake(pts, w0, w1, n, seed=1, s=1.0):
    """배 뒤로 흩어지는 물거품 조각."""
    rr = random.Random(seed)
    P = [Vector((*p, 0)) for p in pts]
    vs, fs = [], []
    for e in range(n*3):
        t = rr.random()**1.3*(len(P)-1.001)
        i = int(t)
        d = (P[i+1]-P[i]).normalized()
        nrm = Vector((-d.y, d.x, 0))
        w = w0+(w1-w0)*t/(len(P)-1)
        c = P[i].lerp(P[i+1], t-i)+nrm*rr.uniform(-w, w)
        r = rr.uniform(.02, .06)*s*(1.2-.6*t/(len(P)-1))
        if not clip_xy(c.x, c.y, .45):
            continue
        k = len(vs)
        m = 7
        for j in range(m):
            a = 2*pi*j/m
            q = r*rr.uniform(.6, 1.2)
            vs.append(c+d*q*math.cos(a)*1.7+nrm*q*math.sin(a)*.8+Vector((0, 0, .012+.0006*e)))
        fs.append(tuple(range(k, k+m)))
    mesh(vs, fs, mat('#f4fdfb', .6, vary=0, edge=0, dirt=0))


def big_ship(t):
    """컨테이너선. 안에서 +X가 뱃머리, -Y가 바다 쪽."""
    L, B, H = 8.7, 2.22, 1.12
    hullc = mat('#1f4f96', .42, vary=.12, scale=2.2, edge=.45, coat=.25, dirt=.5)
    boot = mat('#c23a30', .5, vary=.12, edge=.3)
    white = mat('#f6f5ef', .45, vary=.05, edge=.25)
    deck = mat('#9c4a3c', .75, vary=.15, scale=4)
    steel = mat('#5f7f78', .55, vary=.12, edge=.45)
    rail_ = mat('#eef0ec', .45, vary=.03, edge=.2)
    blk = mat('#2a2d31', .6, vary=.08, edge=.3)

    def half(x, z):                                            # 물높이 z에서의 반너비
        s = (x+L/2)/L
        k = max(0, min(1, z/H))
        bow = max(0, (s-.74+.05*k)/(.26-.02*k)) if s > .74-.05*k else 0
        w = 1-min(1, bow)**(1.55+1.15*k)
        aft = max(0, (.10-s)/.10)
        return B/2*max(0, w)*(1-(.30-.24*k)*aft**1.6)*(1 if z < H*1.0 else 1.01)

    def xend(z):                                               # 앞으로 쏠린 이물
        k = max(-.2, z/H)
        return L/2-.62+.62*k**1.2 if k > 0 else L/2-.62

    def pt(s, z, side):
        x = -L/2+.25*(1-min(1, max(0, z)/H))+s*(xend(z)-(-L/2+.25*(1-min(1, max(0, z)/H))))
        xs = -L/2+(L)*(s if s < .74 else .74+(s-.74))
        return (x, side*half(-L/2+s*L, z), z+(.30*max(0, (s-.80)/.2)**1.3 if z > H*.55 else .30*max(0, (s-.80)/.2)**1.3*max(0, z)/(H*.55)))
    ss = [i/22*.74 for i in range(23)]+[.74+.26*(i/16)**.85 for i in range(1, 17)]

    def strip(z0, z1, m, nz=3, o=0.0):
        for side in (-1, 1):
            vs, fs = [], []
            for s in ss:
                for j in range(nz+1):
                    p = Vector(pt(s, z0+(z1-z0)*j/nz, side))
                    p.y += side*o
                    vs.append(p)
            n = nz+1
            for i in range(len(ss)-1):
                for j in range(nz):
                    q = (i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1)
                    fs.append(q if side < 0 else q[::-1])
            mesh(vs, fs, m, smooth=True)
    strip(-.1, .26, boot, 2)
    strip(.26, .285, white, 1, .004)
    strip(.285, H, hullc, 6)
    strip(H, H+.10, white, 1)
    ga = Vector(pt(0, 0, -1))
    vs = [pt(0, z, sd) for z in (-.1, .26, H, H+.10) for sd in (-1, 1)]
    mesh(vs, [(1, 0, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], hullc)
    rim = [pt(s, H-.02, -1) for s in ss]+[pt(s, H-.02, 1) for s in ss[::-1]]
    mesh(rim, [tuple(range(len(rim)))], deck)
    ball(L/2-.55, 0, .0, .20, boot, 2.0, .95, .95, sub=4)      # 구상선수
    # 앞갑판
    with Bits(.01) as b:
        for y in (-.35, .35):
            b.cyl((3.35, y-.13, 1.42), (3.35, y+.13, 1.42), .12, steel, n=12)
            b.box(3.35, y, 1.22, .3, .34, .12, steel)
            b.cyl((3.72, y*.8, 1.30), (3.72, y*.8, 1.48), .05, blk, n=8)
        b.box(2.95, 0, 1.12, .07, 1.72, .42, white)             # 파도막이
        for y in (-.6, -.2, .2, .6):
            b.box(2.98+.08, y, 1.12, .16, .03, .34, white)
        b.cyl((3.52, 0, 1.2), (3.52, 0, 2.55), .045, white, .028, 8)
        b.box(3.52, 0, 2.15, .05, .5, .035, white)
        b.box(3.52, 0, 2.55, .07, .07, .07, mat('#ffd98a', .4, vary=0, glow=3))
        for sd in (-1, 1):                                     # 닻
            q = pt(.90, .82, sd)
            b.box(q[0], q[1]+sd*.02, q[2]-.16, .05, .05, .24, blk, rz=-sd*.5)
            b.box(q[0], q[1]+sd*.03, q[2]-.20, .2, .05, .06, blk, rz=-sd*.5)
    # 창구 덮개와 컨테이너
    rr = random.Random(11)
    bays = [-3.62]+[-1.62+i*1.07 for i in range(5)]
    HT = {0: (3, 3, 2, 3, 2), 1: (5, 5, 5, 4, 5), 2: (5, 4, 5, 5, 4), 3: (2, 3, 2, 2, 3), 4: (4, 5, 4, 5, 4), 5: (3, 4, 4, 4, 3)}
    bx = Boxes()
    z0 = H+.16
    with Bits(.010) as b:
        for i, x in enumerate(bays):
            nr = 5
            b.box(x, 0, H-.02, .99, 2.0, .17, steel)
            for j in range(nr):
                y = (j-(nr-1)/2)*(CW+.012)
                h = HT[i][j]
                for k in range(h):
                    hid = 0 < j < nr-1 and k < h-1 and k < min(HT[i][j-1], HT[i][j+1])-1 and False
                    bx.add(x, y, z0+k*(CH+.006), rr.choice(CC))
            if i:                                              # 고박대: 칸 사이의 철탑
                X = x-.535
                for y in (-1.03, -.62, -.21, .21, .62, 1.03):
                    b.box(X, y, H, .05, .05, 1.02, steel)
                for zz in (.5, .95):
                    b.box(X, 0, H+zz, .09, 2.12, .035, steel)
                for y in (-1.03, 1.03):
                    b.cyl((X, y, H+1.0), (X, y, H+1.2), .012, rail_, n=4)
    bx.done()
    # 선교
    X = -2.62
    pane = glass('#9ccbe0', '#2a566f', .08, 1, 5)
    lit = mat('#ffe39c', .4, vary=0, glow=2.4)
    with Bits(.014) as b:
        lv = .47
        n = 6
        for k in range(n):
            w = 1.92 if k < 5 else 1.7
            z = H+k*lv
            b.box(X, 0, z, .80, w, lv, white)
            b.box(X, 0, z+lv-.03, .92, w+.10, .035, white)
            if k < 5:
                for j in range(6):
                    b.box(X+.402, -w/2+.22+j*(w-.44)/5, z+.17, .02, .13, .15, lit if (t == 3 and rr.random() < .5) else pane)
                for j in range(3):
                    b.box(X-.22+j*.22, -w/2-.002, z+.17, .11, .02, .15, pane)
        zt = H+(n-1)*lv
        b.box(X+.05, 0, zt+.12, .84, 2.6, .05, white)            # 선교 날개
        b.box(X+.06, 0, zt+.17, .80, 1.74, .22, pane)
        for j in range(9):
            b.box(X+.462, -.84+j*.21, zt+.17, .02, .03, .22, white)
        b.box(X+.06, 0, zt+.39, .92, 1.90, .06, white)
        b.box(X+.0, 0, zt+.472, .74, 1.62, .012, mat('#4f9a82', .7, vary=.12, scale=5))
        for sd in (-1, 1):
            b.box(X+.05, sd*1.17, zt+.17, .5, .28, .16, white)
            b.box(X-.1, sd*.9, H+.95, .5, .18, .18, mat('#f07a2a', .45, vary=.05, coat=.3))   # 구명정
        zz = zt+.45
        b.cyl((X, 0, zz), (X, 0, zz+.75), .05, white, .03, 8)
        b.box(X, 0, zz+.34, .06, .85, .035, white)
        b.box(X+.06, 0, zz+.52, .05, .55, .06, white, rz=.35)
        for y in (-.4, .4):
            b.cyl((X, y, zz+.34), (X, y, zz+.62), .01, blk, n=4)
            ball(X-.05, y*1.5, zz+.10, .11, white, sub=3)
        # 연돌
        fx = X-.62
        b.box(fx, .1, H, .36, .95, 1.95, white)
        b.box(fx, .1, H+1.95, .40, 1.0, .55, mat('#3aa35f', .45, vary=.06, edge=.4), taper=.92)
        for y in (-.12, .12, .32):
            b.cyl((fx, y, H+2.45), (fx, y, H+2.72), .055, blk, n=10)
        for k in range(4):
            b.box(fx+.0, -.40, H+2.05+k*.09, .24, .02, .04, blk)
    for z in (H+5*lv+.02,):
        for sd in (-1, 1):
            railing([(X-.42, sd*1.30, z+.12), (X+.47, sd*1.30, z+.12)], h=.18, m=rail_, posts=.2, r=.010)
    P = [pt(s, H+.10, -1) for s in ss[::2]]
    railing([tuple(p) for p in P], h=.16, m=rail_, posts=.3, r=.009, rails=2)
    P = [pt(s, H+.10, 1) for s in ss[::2]]
    railing([tuple(p) for p in P], h=.16, m=rail_, posts=.3, r=.009, rails=2)
    if t >= 3:                                                 # 만선식 깃발
        fl = [mat(c, .7, vary=.04, edge=0, dirt=.2) for c in ('#e4483a', '#ffd34d', '#ffffff', '#2f8fd0', '#3fae6e', '#ff8a3c')]
        P0, P1 = Vector((3.52, 0, 2.55)), Vector((X, -1.15, zz+.35))
        q = lambda k: P0.lerp(P1, k)+Vector((0, 0, 1.5*4*k*(1-k)*.42))
        tube([tuple(q(i/14)) for i in range(15)], .010, mat('#efe6cf', .7, vary=0, edge=0), smooth=False)
        with Bits(0) as b:
            for i in range(17):
                p = q((i+.6)/17.4)
                c, n = fl[(i*5) % 6], Vector((.35, 1, 0)).normalized()*.30
                b.quad((p-n*.5, p+n*.5, p+n*.42-Vector((0, 0, .21)), p-n*.42-Vector((0, 0, .21))), c)


# ------------------------------------------------------------------ 부두의 탈것
def tractor(u, v, turn=0.0, box_='#2f6db4', seed=1):
    """노란 야드 트랙터와 파란 트레일러. 앞이 +X."""
    y = mat('#f4b21c', .45, vary=.07, edge=.45, coat=.2)
    k = mat('#26292d', .7, vary=.08, edge=.25)
    bl = mat('#2f7fc4', .5, vary=.08, edge=.4)
    g = glass('#a9d8ea', '#34657f', z0=.4, z1=1.6)
    with group(frame(u, v, QZ, turn, .92)):
        with Bits(.012) as b:
            b.box(.62, 0, .12, .62, .36, .12, k)
            b.box(.70, -.06, .24, .34, .26, .36, y)
            b.box(.705, -.06, .36, .35, .22, .18, g)
            b.box(.70, -.065, .37, .24, .268, .16, g)
            b.box(.70, -.06, .60, .38, .30, .035, y)
            b.box(.90, .06, .22, .14, .36, .12, y)
            b.box(.42, .0, .24, .16, .3, .05, y)
            b.cyl((.50, .13, .24), (.50, .13, .68), .022, k, n=6)
            b.box(.70, -.06, .635, .06, .06, .05, mat('#ff8a2a', .3, vary=0, glow=2))
            b.box(-.25, 0, .24, 1.20, .30, .05, bl)
            for i in range(4):
                b.box(-.78+i*.36, 0, .26, .05, .42, .05, bl)
            b.box(-.25, -.12, .19, 1.2, .04, .08, bl)
            b.box(-.25, .12, .19, 1.2, .04, .08, bl)
            for x in (-.68, -.48, .45, .84):
                for s in (-1, 1):
                    b.cyl((x, s*.12, .10), (x, s*.21, .10), .098, k, n=14)
                    b.cyl((x, s*.205, .10), (x, s*.215, .10), .045, mat('#b9bdbb', .4, metal=.4, vary=0), n=10)
        if box_:
            q = Boxes()
            q.add(-.26, 0, .31, box_)
            q.done()


def reach_stacker(u, v, turn, c='#e4572e'):
    """팔을 뻗어 컨테이너를 든 리치스태커."""
    o = mat(c, .45, vary=.07, edge=.45, coat=.2)
    k = mat('#26292d', .7, vary=.08, edge=.25)
    g = glass('#a9d8ea', '#34657f', z0=.4, z1=1.6)
    yel = mat('#f2b41f', .5, vary=.10, edge=.45)
    with group(frame(u, v, QZ, turn, .95)):
        with Bits(.014) as b:
            b.box(0, 0, .16, 1.15, .46, .20, o)
            b.box(-.46, 0, .30, .34, .50, .24, o)
            b.box(-.02, .0, .36, .28, .26, .30, o)
            b.box(.0, 0, .42, .29, .24, .2, g)
            for x, r in ((-.36, .13), (.40, .17)):
                for s in (-1, 1):
                    b.cyl((x, s*.18, r), (x, s*.32, r), r, k, n=16)
                    b.cyl((x, s*.31, r), (x, s*.33, r), r*.5, yel, n=12)
            girder(b, (-.42, .0, .72), (.72, .0, 1.42), .15, .17, o)
            girder(b, (.5, .0, 1.29), (.95, .0, 1.56), .11, .12, yel)
            b.cyl((.18, .1, .36), (.40, .06, 1.15), .035, mat('#c9ccc8', .3, metal=.6, vary=0), n=8)
            b.box(.95, 0, 1.28, .12, .16, .24, yel)
            b.box(.95, 0, 1.20, .16, 1.0, .08, yel)
        q = Boxes()
        q.add(.95, 0, .78, '#3c9163', rz=pi/2)
        q.done()


def yard_crane(u, v, s=1.0, c='#f2b41f'):
    """야적장을 가로지른 문형 크레인."""
    y = mat(c, .45, vary=.08, edge=.5, coat=.2)
    k = mat('#26292d', .7, vary=.08, edge=.25)
    wh = mat('#f3f2ec', .5, vary=.05)
    with group(frame(u, v, QZ, 0, s)):
        W2, HH = .78, 2.75
        with Bits(.012) as b:
            for x in (-W2, W2):
                for yy in (-.42, .42):
                    girder(b, (x, yy, .3), (x*.96, yy*.8, HH), .13, .15, y)
                    for q in (-1, 1):
                        b.cyl((x-.07, yy+q*.11, .11), (x+.07, yy+q*.11, .11), .11, k, n=14)
                b.box(x, 0, .22, .16, 1.15, .13, y)
                b.cyl((x*.99, -.38, .9), (x*.97, .36, 1.9), .035, y, n=6)
            for yy in (-.3, .3):
                girder(b, (-W2-.1, yy, HH+.05), (W2+.1, yy, HH+.05), .12, .19, y)
            b.box(.1, 0, HH+.12, .5, .8, .16, wh)
            b.box(.1, 0, HH+.28, .3, .4, .16, wh)
            b.box(-.32, -.1, HH-.35, .26, .3, .3, wh)
            b.box(-.33, -.11, HH-.27, .265, .31, .17, glass('#9fd3e6', '#3a7390', z0=2, z1=6))
            for yy in (-.2, .2):
                b.cyl((.1, yy, HH), (.1, yy, 2.12), .010, k, n=4)
            b.box(.1, 0, 2.05, .3, .9, .07, y)


def light_mast(u, v, h, lit):
    p = mat('#dfe3e2', .4, metal=.3, vary=.04)
    x, y = uv(u, v)
    cyl(x, y, QZ, .06, h, p, r2=.03, n=10)
    cyl(x, y, QZ, .13, .1, mat('#f2b41f', .5, vary=.05), n=12)
    g = mat('#fff0b8' if lit else '#f4f4ec', .3, vary=0, glow=3 if lit else 0)
    cyl(x, y, QZ+h, .20, .04, p, n=12)
    with Bits(0) as b:
        for k in range(6):
            a = k*pi/3
            b.box(x+.17*math.cos(a), y+.17*math.sin(a), QZ+h-.05, .08, .05, .08, g, a+pi/2)


def tug(x, y, rz, s=1.0, c='#e4572e', jet=False):
    """예인선: 높은 이물, 타이어 두른 뱃전, 뒤로 이는 물살."""
    with group(at(x, y, 0, rz, s)):
        L, B = 1.75, .66
        hm, wh, k = mat(c, .45, vary=.08, edge=.4, coat=.25), mat('#f6f5ef', .45, vary=.05, edge=.25), mat('#26292d', .75, vary=.08)

        def side(u, v):
            a = 2*pi*u
            cx, sy = math.cos(a), math.sin(a)
            w = B/2*(1-.55*max(0, cx)**3)
            X = L/2*math.copysign(abs(cx)**.75, cx)
            zt = .30+.20*max(0, cx)**2
            return (X*(.86+.14*v), w*math.copysign(abs(sy)**.7, sy)*(.8+.2*v), -.08+(zt+.08)*v)
        surface(side, 40, 4, hm)
        top = [side(i/40, 1) for i in range(40)]
        mesh([(p[0]*.96, p[1]*.92, p[2]-.07) for p in top], [tuple(range(40))], mat('#a85a3c', .8, vary=.15))
        tube(top, .035, k, closed=True, smooth=False)
        with Bits(.012) as b:
            for i in range(9):                                 # 방현재 타이어
                for q in (i+.5,):
                    p = Vector(side(.55+.4*i/8, .62))
                    b.cyl(p+Vector((0, .02, 0)), p+Vector((0, -.05, 0)), .075, k, n=10)
            b.box(-.02, 0, .22, .72, .42, .24, wh)
            b.box(.08, 0, .46, .42, .36, .24, wh)
            b.box(.10, 0, .52, .40, .37, .13, glass('#9fd3e6', '#2c5f7a', z0=.3, z1=1))
            b.box(.08, 0, .70, .48, .42, .035, hm)
            b.cyl((-.24, .0, .46), (-.24, .0, .82), .08, mat('#f2b41f', .5, vary=.05), n=12)
            b.cyl((-.24, .0, .76), (-.24, .0, .86), .083, k, n=12)
            b.cyl((.05, 0, .72), (.05, 0, 1.15), .016, wh, n=6)
            b.box(.05, 0, .98, .03, .22, .02, wh)
            b.cyl((-.58, -.1, .24), (-.58, .1, .24), .09, k, n=12)
            for i in range(4):
                b.box(-.26+i*.16, -.212, .29, .09, .01, .09, glass('#9fd3e6', '#2c5f7a', z0=.3, z1=1))
        cs, sn = math.cos(rz), math.sin(rz)
    W_ = lambda a, q: (x+s*(a*cs-q*sn), y+s*(a*sn+q*cs))
    wake([W_(-.8-i*.2, 0) for i in range(10)], .10*s, .34*s, 60, 3)
    for q in (-1, 1):
        wake([W_(.8-i*.24, q*(.16+i*.115)) for i in range(11)], .02, .06*s, 46, 5+q, .7)


def fire_jets(x, y, z):
    """소방정의 물줄기: 포물선으로 솟아 흩어진다."""
    m = mat('#eefcff', .3, vary=0, edge=0, dirt=.1)
    rr = random.Random(3)
    with Bits(0) as b:
        for (dx, dy, h) in ((-.75, -1.0, 1.5), (.55, -1.25, 1.7), (-.35, 1.15, 1.5)):
            P = lambda k: Vector((x+dx*k, y+dy*k, z+h*4*k*(1-k)*.8-z*k*k))
            for i in range(26):
                k, q = i/26, (i+1)/26
                b.cyl(P(k), P(q), .020+.030*k, m, .020+.030*q, 6)
            for _ in range(70):
                k = rr.uniform(.35, 1)
                p = P(k)+Vector((rr.gauss(0, .05*k), rr.gauss(0, .05*k), rr.gauss(0, .05*k)-.03*k))
                s = rr.uniform(.008, .022)
                if p.z > .02 and clip_xy(p.x, p.y, .4):
                    b.box(p.x, p.y, p.z, s, s, s*1.6, m)


def pickup(u, v, turn, c='#f4f3ee'):
    """부두 안을 도는 흰 짐차."""
    m, k = mat(c, .4, vary=.04, coat=.3, edge=.35), mat('#26292d', .7, vary=.08)
    g = glass('#a9d8ea', '#34657f', z0=.4, z1=1.6)
    with group(frame(u, v, QZ, turn, .9)):
        with Bits(.012) as b:
            b.box(0, 0, .09, .74, .28, .10, m)
            b.box(.22, 0, .18, .26, .27, .20, m)
            b.box(.225, 0, .25, .265, .24, .10, g)
            b.box(.22, 0, .26, .18, .275, .09, g)
            for y in (-.125, .125):
                b.box(-.15, y, .18, .46, .02, .08, m)
            b.box(-.37, 0, .18, .02, .27, .08, m)
            b.box(-.18, 0, .19, .18, .16, .10, mat('#3c9163', .6, vary=.08))
            for x in (-.22, .24):
                for y in (-.13, .13):
                    b.cyl((x, y-.02, .075), (x, y+.02, .075), .075, k, n=12)


def cones(P):
    o, w = mat('#f2682a', .5, vary=.05), mat('#ffffff', .5, vary=0)
    with Bits(0) as b:
        for u, v in P:
            x, y = uv(u, v)
            b.box(x, y, QZ+.01, .11, .11, .015, o, A)
            b.cyl((x, y, QZ+.02), (x, y, QZ+.17), .042, o, .010, 10)
            b.cyl((x, y, QZ+.08), (x, y, QZ+.11), .031, w, .024, 10)


def quay_poly():
    """안벽 끝선 뒤쪽만 남긴 칸 윤곽."""
    P = rounded(W-2*.38, D-2*.38*1.28, .85, 12)
    out = []
    U = lambda p: p[0]*CA+p[1]*SA-UE
    for i in range(len(P)):
        a, b = P[i], P[(i+1) % len(P)]
        if U(a) >= 0:
            out.append(a)
        if U(a)*U(b) < 0:
            k = U(a)/(U(a)-U(b))
            out.append((a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k))
    return out


def build(t):
    floor(sea('#0b4f88', '#1c8ab4', '#4dbcc8', crest=.45, reach=1.1, foam=.86))
    conc = mat('#c3beb1', .92, vary=.16, scale=2.2, bump=.35, bscale=18)
    asph = mat('#8d9296', .92, vary=.14, scale=2.0, bump=.3, bscale=30)
    prism(quay_poly(), -.1, QZ+.1, mat('#a9a497', **STONE), .02, asph)
    vr = [v/20 for v in range(-120, 121) if inside(UE+.35, v/20, .42)]
    v0, v1 = min(vr), max(vr)
    yel, whi = mat('#f2bd2a', .7, vary=.08, edge=.1), mat('#f3f2ea', .75, vary=.06, edge=.1)
    rub, stl = mat('#24272b', .8, vary=.1, edge=.3), mat('#7d8488', .45, metal=.5, vary=.08)

    def strip(b, u0, u1, a, c, m, z=0.0, h=.012):
        """뭍 위에 v 쪽으로 긴 띠. 칸 밖은 잘라 낸다."""
        n = 60
        vs = [a+(c-a)*(i+.5)/n for i in range(n)]
        run = []
        for v in vs+[99]:
            if v != 99 and inside(u0, v, .45) and inside(u1, v, .45):
                run.append(v)
            elif run:
                e = (c-a)/n/2
                x, y = uv((u0+u1)/2, (run[0]+run[-1])/2)
                b.box(x, y, QZ+z, u1-u0, run[-1]-run[0]+2*e, h, m, A)
                run = []
    with Bits(.004) as b:
        strip(b, UE, UE+.30, -6, 6, conc, 0, .03)               # 안벽 갓돌
        strip(b, UE+.02, UE+.09, -6, 6, yel, .03)
        for u in (.42, 2.70):                                   # 크레인 레일
            strip(b, u-.12, u+.12, -6, 6, conc)
            strip(b, u-.05, u-.03, -6, 6, stl, .012, .03)
            strip(b, u+.03, u+.05, -6, 6, stl, .012, .03)
        for u in (.95, 2.20):
            strip(b, u-.02, u+.02, -6, 6, whi)
        for i in range(22):                                     # 차선의 점선
            v = -5.2+i*.5
            if inside(1.57, v, .6):
                x, y = uv(1.57, v)
                b.box(x, y, QZ, .035, .26, .012, whi, A)
        strip(b, 3.06, 3.10, -6, 6, yel)
        for i in range(24):                                     # 콘크리트 이음새
            v = -5.4+i*.48
            if inside(UE+.15, v, .5):
                x, y = uv(UE+.15, v)
                b.box(x, y, QZ+.025, .30, .015, .008, stl, A)
    with Bits(.010) as b:
        for i in range(24):
            v = v0+.12+i*.52
            if v > v1:
                break
            x, y = uv(UE-.07, v)
            b.box(x, y, .10, .10, .20, .34, rub, A)              # 방현재
            x, y = uv(UE-.13, v)
            b.box(x, y, .13, .03, .16, .28, yel if i % 3 == 0 else rub, A)
            if i % 2 == 0:                                      # 계선주
                x, y = uv(UE+.19, v+.2)
                b.cyl((x, y, QZ+.03), (x, y, QZ+.15), .05, yel, .042, 10)
                b.cyl((x, y, QZ+.15), (x, y, QZ+.19), .075, yel, .06, 10)
    # 배
    SU, SV = -1.38, .42
    with group(frame(SU, SV, 0, -pi/2)):
        big_ship(t)
    line = mat('#efe6cf', .7, vary=0, edge=0)
    for (lx, ly, lz), bv in (((3.9, .45, 1.35), -4.75), ((3.55, .75, 1.32), -2.9), ((-4.1, .95, 1.15), 5.0), ((-3.9, 1.0, 1.15), 3.3)):
        p = frame(SU, SV, 0, -pi/2) @ Vector((lx, ly, lz))
        q = Vector((*uv(UE+.19, bv), QZ+.12))
        if not inside(UE+.19, bv, .3):
            continue
        tube([tuple(p.lerp(q, k/8)-Vector((0, 0, .16*4*(k/8)*(1-k/8)))) for k in range(9)], .016, line, res=1)
    # 야적장
    rr = random.Random(23)
    bx = Boxes(Matrix.Translation((0, 0, QZ)) @ Matrix.Rotation(A, 4, 'Z'))
    for i in range(-6, 8):
        for j in range(6):
            v, u = i*1.02+.35, 3.42+j*.44
            if not (inside(u-.2, v-.5, .5) and inside(u+.2, v+.5, .5) and inside(u-.2, v+.5, .5) and inside(u+.2, v-.5, .5)):
                continue
            if (t < 1 and (i+j) % 3 == 0 or t < 2 and j == 0) and j < 2:
                continue
            h = rr.choice((2, 3, 3, 4))-(1 if j == 0 else 0)-(1 if t < 1 else 0)
            if i < -1:
                h = min(h, 2)
            for k in range(max(1, h)):
                bx.add(u, v, k*(CH+.006), rr.choice(CC), rz=pi/2)
    bx.done()
    crane(.42, -.55, 1.06, lamp_=t >= 3)
    if t >= 1:
        tractor(1.25, -3.35, -pi/2, '#e07b35')
        tractor(1.90, 2.2, pi/2, '#d9dcd6')
        if not kit.NOFLOOR:                                     # 바닥 없는 그림에는 물 위의 것을 뺀다
            tug(-2.75, -3.35, -.85, .95)
            seabird(-3.9, -3.9, 1.3, .55, .4)
            seabird(-1.0, -4.3, .9, .5, 2.0)
        for (u, v, c, f) in ((.75, -2.1, '#f2842a', 2.6), (2.95, -2.35, '#f2842a', 1.2), (.72, 1.35, '#c8e04a', 3)):
            x, y = uv(u, v)
            folk(x, y, QZ+.01, .52, c, '#2c3f63', int(u*10), face=f, hat='#f7f4ec')
    if t >= 2:
        crane(.42, 3.45, .80, '#27508f', top='#ee8a3c', raised=math.radians(78), carry=None)
        reach_stacker(2.55, -3.05, pi*.5, '#e4572e')
        light_mast(3.02, .9, 3.0, t >= 3)
    if t >= 3:
        tractor(1.25, .75, -pi/2, '#3c9163')
        yard_crane(3.86, 1.55, .98)
        light_mast(3.0, -2.0, 2.8, True)
        tug(-3.75, -1.0, -1.15, .75, '#d8352f')
        fire_jets(-3.72, -1.05, .62)
        pickup(2.0, -1.45, pi/2)
        cones([(2.35, -3.9), (2.35, -3.6), (.80, -4.6), (.80, -4.3), (.80, -4.0)])
        for (u, v, c, f) in ((2.0, -4.1, '#f2842a', 2.2), (2.15, -4.3, '#c8e04a', 1.0), (1.0, -5.0, '#f2842a', 2.8)):
            x, y = uv(u, v)
            folk(x, y, QZ+.01, .52, c, '#2c3f63', int(u*10)+3, face=f, hat='#ffd34d', pose='work' if c == '#c8e04a' else 'stand')
        seabird(-3.7, -.4, 4.6, .55, 1.4)
