"""12 용두산공원: 부조 벽 건물의 옥상 마당에 선 부산타워, 여덟모 정자, 충무공 동상과 꽃시계."""
from fine import *


def cream(name='#f7f4ea', stain='#b7ae98', amt=.14):
    return plaster(name, stain, amt, .6)


def octa(x, y, r, n=8, off=pi/8):
    return [(x+r*math.cos(off+k*2*pi/n), y+r*math.sin(off+k*2*pi/n)) for k in range(n)]


def frustum(x, y, z, r0, r1, h, m, n=8, off=pi/8, b=.012):
    a, c = octa(x, y, r0, n, off), octa(x, y, r1, n, off)
    vs = [(*p, z) for p in a]+[(*p, z+h) for p in c]
    return bevel(mesh(vs, [tuple(range(n-1, -1, -1)), tuple(range(n, 2*n))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)], m), b, 1)


# ------------------------------------------------------------------ 부산타워
def tower_(x, y, z, top, lit=False):
    """네모 받침집, 매끈한 흰 기둥, 여덟모 갓을 쓴 둥근 전망대. top은 전망대 지붕의 높이."""
    wt = cream('#ece9de', '#b9b19e', .14)
    sm = mat('#e4e1d6', .5, vary=.04, edge=.45, dirt=.6)
    iv = mat('#ded3b4', .6, vary=.06, edge=.35)
    pale = brick('#dcd9cf', '#cfccc2', '#a5a196', .30, .17, .008, off=0.0, bump=.2, rough=.7)
    dkf = mat('#3d4a50', .4, vary=.05, edge=.2)
    gl = glass('#a9d6dc', '#2f6f7c', .08, z, z+1.1)
    hb = 1.06                                                    # 받침집
    with Bits(.012) as b:
        b.box(x, y, z, 1.86, 1.86, .07, mat('#d6cfbd', .8, vary=.1))
        for i in range(3):
            b.box(x, y-.96-.09*i, z, .80, .12, .07-.02*i, mat('#dcd6c6', .8, vary=.08))
        b.box(x, y, z+.06, 1.40, 1.40, hb-.30, pale)
        for q in (-1, 1):                                        # 앞벽 양쪽의 두툼한 벽기둥
            b.box(x+q*.50, y-.71, z+.06, .42, .10, hb-.30, pale)
            window(b, x+q*.50, y-.77, z+.34, .22, .15, dkf, gl, 1, 1, .04)
            b.box(x+.71, y+q*.50, z+.06, .10, .42, hb-.30, pale)
        b.box(x, y-.71, z+.07, .52, .05, .62, gl)                # 유리 문
        for i in range(5):
            b.box(x-.26+i*.13, y-.735, z+.07, .018, .03, .62, dkf)
        b.box(x, y-.735, z+.46, .52, .03, .02, dkf)
        b.box(x, y-.74, z+.67, .54, .05, .07, mat('#e4b25a', .6, vary=.05))
        for px in (-.60, -.30, .30, .60):                        # 처마 밑 받침 토막
            b.box(x+px, y-.86, z+hb-.36, .15, .36, .17, iv)
            b.box(x+px, y-.80, z+hb-.46, .15, .20, .11, iv)
            b.box(x+.86, y+px, z+hb-.36, .36, .15, .17, iv)
            b.box(x+.80, y+px, z+hb-.46, .20, .15, .11, iv)
        # 벌어진 얇은 지붕판
    zr = z+hb-.20
    vs = [(x+sx*w, y+sy*w, zz) for w, zz in ((.90, zr), (1.16, zr+.13), (1.16, zr+.20), (1.10, zr+.21)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bevel(mesh(vs, [(3, 2, 1, 0), (12, 13, 14, 15)]+[(j*4+i, j*4+(i+1) % 4, j*4+4+(i+1) % 4, j*4+4+i) for j in range(3) for i in range(4)], iv), .012, 1)
    zr += .21
    rl = mat('#efece2', .5, vary=.02, edge=.35, dirt=.5)

    def block_rail(pts, zz, h, n):
        with Bits(.006) as b:
            P = [Vector(p) for p in pts]
            for p, q in zip(P, P[1:]+P[:1]):
                d = q-p
                rz = math.atan2(d.y, d.x)
                m = (p+q)/2
                b.box(m.x, m.y, zz+h*.70, d.length+.05, .055, h*.30, rl, rz=rz)
                b.box(m.x, m.y, zz+h*.18, d.length, .035, h*.20, rl, rz=rz)
                for i in range(n):
                    c = p.lerp(q, i/n)
                    b.box(c.x, c.y, zz, .075, .075, h*1.08, rl, rz=rz)
    block_rail([(x+sx*.98, y+sy*.98) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], zr, .24, 5)
    frustum(x, y, zr, .82, .78, .17, sm)
    zr += .17
    block_rail(octa(x, y, .70), zr, .20, 2)
    cyl(x, y, zr, .52, .12, sm, r2=.46, n=56)
    # 기둥
    zs = top-1.74
    r0, r1 = .435, .355
    cyl(x, y, zr+.08, r0, zs-zr-.08, wt, r2=r1, n=64)
    ln = mat('#dedacd', .7, vary=.04, edge=0)
    for k in range(1, 9):
        t = k/9
        cyl(x, y, zr+.08+(zs-zr-.08)*t, r0+(r1-r0)*t+.003, .010, ln, n=56)
    # 골이 난 목: 줄기에서 벌어지는 둥근 깃
    prof = [(r1+.01, 0), (r1+.055, .02), (r1+.055, .09), (r1+.02, .10), (r1+.12, .17), (r1+.29, .27), (r1+.42, .36), (r1+.47, .42)]

    def neck(u, v):
        i = min(len(prof)-2, int(v*(len(prof)-1)))
        f = v*(len(prof)-1)-i
        r, q = prof[i][0]+(prof[i+1][0]-prof[i][0])*f, prof[i][1]+(prof[i+1][1]-prof[i][1])*f
        k = 1+(.022*(1 if int(u*96) % 2 else -1) if q > .13 else 0)
        return (x+r*k*math.cos(2*pi*u), y+r*k*math.sin(2*pi*u), zs+q)
    surface(neck, 96, 28, sm, smooth=False)
    z1 = zs+.42
    rd = r1+.50
    cyl(x, y, z1-.01, rd-.01, .07, sm, r2=rd+.03, n=64, b=.01)
    cyl(x, y, z1+.05, rd+.05, .06, sm, n=64, b=.015)
    # 창 띠: 유리, 붉은 띠, 유리
    z2, gh = z1+.11, .80
    g2 = glass('#8fc9d4', '#1c4d5e', .06, z2, z2+gh, .10)
    g3 = glass('#ffe9a6', '#f0b650', .06, z2, z2+gh, .75) if lit else g2      # 불 켜진 창
    red = mat('#c5322b', .45, vary=.06, edge=.15)
    N = 40
    with Bits(0) as b:
        for k in range(N):
            a0, a1 = 2*pi*(k+.06)/N, 2*pi*(k+.94)/N
            P = lambda a, zz: (x+(rd-.02+.10*(zz-z2)/gh)*math.cos(a), y+(rd-.02+.10*(zz-z2)/gh)*math.sin(a), zz)
            for f0, f1, m in ((0, .30, g2), (.32, .56, red), (.58, 1, g3 if k % 5 in (1, 2) else g2)):
                b.quad((P(a0, z2+gh*f0), P(a1, z2+gh*f0), P(a1, z2+gh*f1), P(a0, z2+gh*f1)), m)
        for k in range(16):
            a = 2*pi*(k+.5)/16
            r = .030 if k % 2 else .040
            b.cyl((x+rd*math.cos(a), y+rd*math.sin(a), z2-.01), (x+(rd+.10)*math.cos(a), y+(rd+.10)*math.sin(a), z2+gh), r*.8, sm, n=6)
    cyl(x, y, z2, rd-.05, gh, mat('#26343a', .6, vary=.05, edge=0), r2=rd+.04, n=48)
    # 여덟모 갓
    z3 = z2+gh
    R = 1.10
    frustum(x, y, z3-.02, R-.10, R, .10, sm)
    frustum(x, y, z3+.08, R, R*1.0, .17, sm)
    frustum(x, y, z3+.25, R*.97, R*.60, .15, sm)
    seam = mat('#c3bdab', .6, vary=.05, edge=.2)
    for px, py in octa(x, y, 1):
        dx, dy = px-x, py-y
        beam((x+dx*R*.985, y+dy*R*.985, z3+.255), (x+dx*R*.60, y+dy*R*.60, z3+.405), .024, seam, n=6)
    frustum(x, y, z3+.40, R*.60, R*.58, .05, seam)
    cyl(x, y, z3+.44, .34, .15, sm, n=32, b=.012)
    cyl(x, y, z3+.59, .37, .03, seam, n=32)
    with Bits(.006) as b:                                        # 옥상 설비
        b.box(x-.44, y-.18, z3+.44, .18, .15, .11, mat('#c4c9c6', .5, vary=.05, edge=.4))
        b.box(x+.42, y+.10, z3+.44, .14, .22, .09, mat('#c4c9c6', .5, vary=.05, edge=.4))
        for k in range(8):
            a = pi/8+k*pi/4
            b.box(x+R*.93*math.cos(a), y+R*.93*math.sin(a), z3+.255, .06, .06, .05, mat('#e23b2e' if lit else '#b9b4a6', .4, vary=0, glow=3 if lit else 0), rz=a)
    beam((x, y, z3+.6), (x, y, z3+1.12), .028, mat('#e9e6dc', .4, vary=0), r2=.012)
    for k in range(3):
        beam((x, y, z3+.78+.1*k), (x+.12-.03*k, y-.02, z3+.80+.1*k), .008, seam, n=4)
    ball(x, y, z3+1.13, .035, mat('#e4402f', .4, vary=0, glow=3 if lit else 0), sub=2)
    if lit:
        for k in range(8):                                       # 갓 둘레의 등
            p, q = Vector(octa(x, y, R+.012)[k]), Vector(octa(x, y, R+.012)[(k+1) % 8])
            for i in range(7):
                c = p.lerp(q, (i+.5)/7)
                ball(c.x, c.y, z3+.165, .034, mat('#ffe9a8', .3, vary=0, glow=5), sub=1)


# ------------------------------------------------------------------ 부조 벽 건물
def relief_house(x0, x1, y0, y1, h):
    """갈색 기둥과 처마 사이에 크림색 부조판을 끼운 긴 건물. 옥상이 마당이다."""
    br = mat('#8a4a30', .65, vary=.14, edge=.35)
    bk = mat('#6b3623', .7, vary=.12, edge=.3)
    cr = mat('#efe3c6', .8, vary=.08, edge=.2, dirt=.6)
    tones = [mat(c, .8, vary=.1, edge=.35, dirt=.6) for c in ('#d9c39d', '#c99a80', '#e8d7b2', '#b98468', '#cfb48c', '#dba98f')]
    gl = glass('#9fd2d8', '#2a5a66', .08, 0, .5)
    dk = mat('#2b2622', .6, vary=.1, edge=.1)
    n = 9
    w = (x1-x0)/n
    rr = random.Random(12)
    with Bits(.010) as b:
        b.box((x0+x1)/2, (y0+y1)/2+.05, 0, x1-x0-.06, y1-y0-.1, h-.04, bk)
        b.box((x0+x1)/2, y0-.04, h-.17, x1-x0+.12, .24, .15, br)
        b.box((x0+x1)/2, y0-.05, h*.31, x1-x0, .16, .07, br)
        b.box((x0+x1)/2, y0-.20, 0, x1-x0, .30, .05, mat('#cfc6b4', .85, vary=.1))
        for i in range(n+1):
            px = x0+i*w
            b.box(px, y0-.09, .04, .13, .17, h-.12, br)
            b.box(px, y0-.10, h-.27, .19, .21, .10, br)
        for i in range(n):
            cx = x0+(i+.5)*w
            pw, ph = w-.19, h*.68-.20
            z = h*.31+.09
            b.box(cx, y0-.03, z, pw, .07, ph, cr)
            for s in (-1, 1):
                b.box(cx+s*(pw/2-.015), y0-.065, z, .035, .05, ph, cr)
                b.box(cx, y0-.065, z+(ph-.03 if s > 0 else 0), pw, .05, .03, cr)
            # 부조: 크기가 제각각인 네모들이 나왔다 들어갔다
            x_ = cx-pw/2+.055
            while x_ < cx+pw/2-.07:
                cw = min(rr.choice((.09, .13, .17, .21)), cx+pw/2-.05-x_)
                zz = z+.05
                while zz < z+ph-.07:
                    ch = min(rr.choice((.05, .08, .11)), z+ph-.045-zz)
                    d = rr.uniform(.015, .055)
                    b.box(x_+cw/2, y0-.065-d/2, zz, cw-.014, d, ch-.014, rr.choice(tones))
                    zz += ch
                x_ += cw
            k = i % 9
            if k in (4, 5):                                      # 안으로 드는 어귀와 계단
                b.box(cx, y0-.02, .04, w-.13, .05, h*.31-.04, dk)
                for s in range(3):
                    b.box(cx, y0-.09+.02*s, .04+.07*s, w-.16, .10, .05, tones[0])
            else:
                window(b, cx, y0-.06, .07, w-.17, h*.31-.10, bk, gl, 4, 1, .05)
                if k in (1, 7):
                    b.box(cx+.05, y0-.10, .10, .22, .02, .17, mat('#e2574a', .6, vary=.05))
        # 옥상 처마 테
        b.box((x0+x1)/2, y0-.13, h-.02, x1-x0+.14, .07, .09, br)
        for s in (0, 1):
            b.box((x0, x1)[s]+(.03 if s else -.03), (y0+y1)/2, h-.12, .10, y1-y0+.2, .19, br)
            for i in range(3):
                window(b, x1+.01, y0+.7+i*.95, .30, .55, .42, bk, gl, 2, 1, .05, 'x')


# ------------------------------------------------------------------ 여덟모 정자
def octagon_hall(x, y, z, s=1.0, lit=False):
    """붉은 기둥과 난간을 두른 두 층, 초록 기와에 흰 마루, 흰 꼭지."""
    red, rd2 = mat('#c2382b', .55, vary=.08, edge=.35), mat('#9c2a21', .6, vary=.08, edge=.3)
    gl = glass('#c4dcd2' if not lit else '#ffe9ae', '#4a6a66' if not lit else '#e2a34a', .1, z, z+1.6, .7 if lit else 0)
    wh = mat('#f8f6ee', .55, vary=.03, edge=.25, dirt=.45)
    grn = mat('#3a7d6a', .65, vary=.1, edge=.4)
    st = mat('#d5cdbb', .8, vary=.1, edge=.3)
    with group(at(x, y, z, 0, s)):
        frustum(0, 0, 0, 1.16, 1.16, .08, st)
        frustum(0, 0, .08, .80, .80, 1.52, mat('#5a2d24', .7, vary=.1))
        for fl, zz in enumerate((.08, .80)):
            H = .66
            O = octa(0, 0, .92)
            with Bits(.008) as b:
                for k in range(8):
                    p, q = Vector(O[k]), Vector(O[(k+1) % 8])
                    b.cyl((*p, zz), (*p, zz+H+.02), .062, red, n=10)
                    d = q-p
                    rz = math.atan2(d.y, d.x)
                    m = (p+q)/2*.93
                    b.box(m.x, m.y, zz+.10, d.length*.84, .03, .44, gl, rz=rz)
                    for i in range(5):
                        c = (p*.93).lerp(q*.93, .10+.20*i)
                        b.box(c.x*1.012, c.y*1.012, zz+.10, .022, .03, .44, rd2, rz=rz)
                    for f in (.08, .30, .53):
                        b.box(m.x*1.012, m.y*1.012, zz+f, d.length*.86, .03, .030, rd2, rz=rz)
                    m = (p+q)/2
                    b.box(m.x, m.y, zz+H-.09, d.length*.96, .05, .10, grn, rz=rz)
                    b.box(m.x*1.02, m.y*1.02, zz+H-.03, d.length*.96, .06, .05, mat('#e0a63c', .6, vary=.05), rz=rz)
            if fl == 0:                                          # 위층 마루가 두른다
                frustum(0, 0, zz+H-.02, 1.08, 1.20, .09, red)
        for r, zz, h in ((1.13, .08, .17), (1.16, .81, .20)):    # 난간 두 켜
            O = octa(0, 0, r)
            with Bits(.004) as b:
                for k in range(8):
                    p, q = Vector(O[k]), Vector(O[(k+1) % 8])
                    d = q-p
                    rz = math.atan2(d.y, d.x)
                    m = (p+q)/2
                    b.box(m.x, m.y, zz+h, d.length+.02, .04, .035, red, rz=rz)
                    b.box(m.x, m.y, zz+h*.45, d.length, .025, .025, red, rz=rz)
                    for i in range(6):
                        c = p.lerp(q, i/6)
                        b.box(c.x, c.y, zz, .05 if not i else .025, .05 if not i else .025, h+(.09 if not i else 0), red, rz=rz)
                        if not i:
                            b.box(c.x, c.y, zz+h+.09, .06, .06, .035, wh, rz=rz)
        # 지붕
        zr, H, R = 1.56, .86, 1.62
        ap = math.cos(pi/8)
        hm = R*math.sin(pi/8)
        for k in range(8):
            a = pi/4*k+pi/4
            ca, sa = math.cos(a), math.sin(a)

            def f(u, v, ca=ca, sa=sa):                           # u -1..1 모서리, v 처마→꼭대기
                r = R*ap*(1-v)+.10*v
                w = u*(hm*(1-v)+.04*v)
                zz = zr+H*(.45*v+.55*v**2.1)+.20*abs(u)**2.6*(1-v)**1.6
                r += .07*abs(u)**2.6*(1-v)
                return (r*ca-w*sa, r*sa+w*ca, zz)
            surface(f, 10, 9, mat('#235548', .8, vary=.2, edge=.1), .03, uv=(-1, 1, 0, 1))
            nn = 9
            hw = lambda v: hm*(1-v)+.04*v
            tiled(lambda X, v, f=f: f(max(-1, min(1, X/hw(v))), v), [(-1+2*(i+.5)/nn)*hm for i in range(nn)], 8, .046, '#3b8a76', disc='#bfe0cf', vmax=lambda X: min(1, (1-abs(X)/hm)*1.03))
            ridge_line([Vector(f(1, v))+Vector((0, 0, .035)) for v in (0, .12, .28, .45, .62, .8, .96)], .046, '#fbfaf4', '#e8e6dd')
            e = Vector(f(1, 0))
            ball(e.x*1.01, e.y*1.01, e.z+.12, .05, wh, 1, 1, 1.3, sub=2)
            with Bits(0) as b:                                   # 서까래 끝
                for i in range(8):
                    p = Vector(f(-.88+1.76*i/7, 0))
                    q = p*.86
                    b.cyl((p.x, p.y, p.z-.07), (q.x, q.y, p.z-.02), .026, grn, n=6)
                    b.cyl((p.x, p.y, p.z-.07), (p.x*1.008, p.y*1.008, p.z-.071), .019, wh, n=6)
        for r, zz, h, r2 in ((.17, .82, .08, .17), (.13, .90, .07, .09), (.10, .97, .10, .12), (.085, 1.07, .06, .05), (.05, 1.13, .34, .008)):
            cyl(0, 0, zr+zz, r, h, wh, r2=r2, n=16)
        ball(0, 0, zr+1.02, .115, wh, 1, 1, .7, sub=3)


# ------------------------------------------------------------------ 충무공 동상
def admiral(x, y, z, h=1.5):
    """투구와 긴 갑옷, 허리에 얹은 손, 비스듬히 내려 찬 긴 칼."""
    br = mat('#6a8078', .42, metal=.3, vary=.22, scale=5, edge=.6, dirt=.75)
    dk = mat('#46584f', .45, metal=.3, vary=.2, scale=6, edge=.5, dirt=.7)
    with group(at(x, y, z, .06, h/1.72)):
        cyl(0, 0, 0, .34, .05, dk, n=28)
        for s in (-1, 1):                                        # 신과 다리
            ball(s*.13, -.12, .09, .10, br, .85, 1.6, .7, sub=2)
            beam((s*.13, 0, .08), (s*.12, 0, .55), .10, br, n=12)
        # 갑옷 자락: 앞이 갈라진 두 겹 치마
        def skirt(r0, r1, z0, z1, sq, slit, fold):
            def f(u, v):
                a = -pi/2+slit+u*(2*pi-2*slit)
                r = r0+(r1-r0)*v
                r *= 1+fold*math.sin(u*2*pi*9)*(1-v)
                return (r*math.cos(a), r*sq*math.sin(a), z0+(z1-z0)*v)
            return f
        surface(skirt(.36, .25, .14, .92, .82, .07, .05), 72, 8, dk, .03)
        f = skirt(.355, .255, .40, .98, .84, .05, .0)
        surface(f, 48, 8, br, .03)
        vs, fs = [], []                                          # 비늘 갑옷
        for j in range(9):
            for i in range(34):
                u = (i+.5+.5*(j % 2))/35
                p = Vector(f(min(.985, u), j/9.0))
                nrm = Vector((p.x, p.y, 0)).normalized()
                s = Vector((-nrm.y, nrm.x, 0))
                c = p+nrm*.022
                n = len(vs)
                vs.extend((c-s*.028+Vector((0, 0, .062))-nrm*.012, c+s*.028+Vector((0, 0, .062))-nrm*.012, c+s*.026+nrm*.008, c+nrm*.012-Vector((0, 0, .016)), c-s*.026+nrm*.008))
                fs.append((n, n+4, n+3, n+2, n+1))
        mesh(vs, fs, br)
        cyl(0, 0, .93, .265, .10, dk, n=28)                      # 허리띠
        ball(0, -.235, .985, .06, br, 1, .5, 1, sub=2)
        # 가슴과 어깨
        def torso(u, v):
            a = 2*pi*u
            r = .245+.075*math.sin(pi*min(1, v*1.05))*1.0-.10*max(0, v-.72)/.28
            return (r*1.10*math.cos(a), r*.80*math.sin(a), 1.0+.46*v)
        surface(torso, 32, 10, br)
        for j in range(4):                                       # 가슴받이 띠
            tube([(torso(u, .16+.2*j)[0]*1.03, torso(u, .16+.2*j)[1]*1.03, torso(u, .16+.2*j)[2]) for u in [.56+.38*k/8 for k in range(9)]], .010, dk)
        beam((-.10, -.235, 1.40), (-.12, -.265, 1.12), .028, dk)  # 드리운 매듭
        for s in (-1, 1):                                        # 넓은 소매와 어깨받이
            ball(s*.27, .0, 1.33, .13, br, 1, .95, .80, sub=3)
            loft_ = [(s*.30, 0, 1.36), (s*.42, .01, 1.16), (s*.40, -.08, 1.02)]
            tube(loft_, .090, br)
            for k in range(3):
                tube([(s*(.30+.045*k)+.096*math.cos(a), .096*math.sin(a), 1.32-.075*k+.02*math.cos(a)*-s) for a in [i*pi/5 for i in range(10)]], .012, dk, closed=True)
            beam((s*.41, -.07, 1.03), (s*.20, -.27, 1.03), .062, br, n=10, r2=.05)
            ball(s*.17, -.285, 1.035, .055, br, 1.2, .9, .9, sub=2)
        with group(Matrix.Translation((0, -.02, -.62)) @ Matrix.Scale(1.40, 4)):
            # 목가리개와 얼굴, 투구
            cyl(0, .01, 1.43, .15, .13, dk, r2=.105, n=20)
            ball(0, -.035, 1.60, .110, br, .98, .98, 1.10, sub=3)
            for q in (-1, 1):                                    # 눈썹과 콧수염
                beam((q*.018, -.146, 1.632), (q*.060, -.128, 1.640), .010, dk, n=5)
                beam((q*.008, -.150, 1.572), (q*.062, -.135, 1.545), .011, dk, n=5, r2=.004)
            ball(0, -.105, 1.53, .06, dk, 1, .6, 1.2, sub=2)          # 수염
            beam((0, -.135, 1.625), (0, -.158, 1.585), .016, br)

            def drape(u, v):                                          # 투구 드림
                a = -pi/2+.95+u*(2*pi-1.90)
                r = .118+.080*v
                return (r*math.cos(a), r*math.sin(a)+.01, 1.66-.20*v)
            surface(drape, 24, 5, br, .018)
            cyl(0, -.005, 1.655, .185, .022, dk, r2=.17, n=28)
            ball(0, 0, 1.665, .128, br, 1, 1, 1.12, sub=3)
            cyl(0, 0, 1.79, .035, .05, dk, n=10)
            cyl(0, 0, 1.83, .018, .14, br, r2=.004, n=8)
            ball(0, 0, 1.87, .028, br, sub=2)
        # 칼
        beam((.21, -.24, 1.08), (.66, -.12, .03), .034, dk, n=8, r2=.024)
        for f in (.25, .55, .97):
            c = Vector((.21, -.24, 1.08)).lerp(Vector((.66, -.12, .03)), f)
            ball(c.x, c.y, c.z, .042, br, sub=2)
        beam((.21, -.24, 1.08), (.13, -.27, 1.27), .036, br, n=8)
        cyl(.205, -.24, 1.09, .066, .024, br, n=14, rot=(0, -.28, 0))


def pedestal(x, y, z=0.0):
    """층진 화강암 대좌: 기단, 네 귀기둥, 짙은 동판, 갓돌. 윗면 높이를 돌려준다."""
    gr = mat('#d3cbbb', .85, vary=.16, scale=5, bump=.4, bscale=30, edge=.4)
    g2 = brick('#d6cebd', '#c9c0ae', '#a29a88', .42, .20, .007, off=.5, bump=.25)
    pq = mat('#2d4a45', .4, metal=.3, vary=.12, edge=.4)
    with Bits(.014) as b:
        for w, zz, h in ((2.02, 0, .11), (1.76, .11, .11), (1.50, .22, .11)):
            b.box(x, y, z+zz, w, w*.90, h, g2)
        b.box(x, y, z+.33, 1.26, 1.10, .16, gr)
        for i in range(5):                                       # 아랫단의 다듬돌
            b.box(x-.66+i*.33, y-.72, z+.22, .22, .14, .17, gr)
        b.box(x, y, z+.49, .92, .78, .78, g2)
        b.box(x, y-.40, z+.60, .54, .03, .54, gr)
        b.box(x, y-.415, z+.63, .46, .03, .48, pq)
        for i in range(6):
            b.box(x, y-.433, z+.68+i*.066, .34, .006, .014, mat('#8fae9f', .5, vary=0, edge=0))
        for sx in (-1, 1):
            for sy in (-1, 1):
                px, py = x+sx*.50, y+sy*.42
                b.box(px, py, z+.47, .24, .22, .07, gr)
                b.cyl((px, py, z+.53), (px, py, z+1.20), .088, gr, .078, 14)
                b.box(px, py, z+1.18, .22, .20, .07, gr)
        b.box(x, y, z+1.24, 1.34, 1.18, .07, gr)
        b.box(x, y, z+1.31, 1.42, 1.26, .07, gr)
        b.box(x, y, z+1.38, 1.16, 1.02, .07, gr)
        b.box(x, y, z+1.45, .90, .78, .46, g2, taper=.95)
        b.box(x, y-.385, z+1.53, .11, .02, .30, pq)
        b.box(x, y, z+1.90, .98, .86, .08, gr)
        b.box(x, y, z+1.98, .80, .70, .07, gr)
    return z+2.05


def chain_fence(x, y, w, d, n=3):
    st = mat('#ddd6c8', .85, vary=.1, edge=.4)
    ch = mat('#4a4f52', .4, metal=.5, vary=.05, edge=.4)
    C = [(x-w/2, y-d/2), (x+w/2, y-d/2), (x+w/2, y+d/2), (x-w/2, y+d/2)]
    P = [Vector(a).lerp(Vector(b), i/n) for a, b in zip(C, C[1:]+C[:1]) for i in range(n)]
    with Bits(.012) as b:
        for p in P:
            b.box(p.x, p.y, 0, .13, .13, .34, st)
            b.box(p.x, p.y, .34, .11, .11, .05, st, taper=.4)
        for p, q in zip(P, P[1:]+P[:1]):
            pts = [(*p.lerp(q, t), .27-.13*4*t*(1-t)) for t in [k/8 for k in range(9)]]
            for a, c in zip(pts, pts[1:]):
                b.cyl(a, c, .015, ch, n=5)


# ------------------------------------------------------------------ 꽃시계
def flower_clock(x, y, s=1.0, dial=True):
    """다듬은 회양목 둔덕에 앞으로 기운 꽃판, 빛깔 부채꼴 넷, 붉은 바늘, 고리 무늬 난간."""
    st = brick('#cdc6b8', '#bab2a2', '#8b8474', .22, .12, .014)
    R = 1.72*s
    ey = .80
    ring_ = lambda r, zz, n=48: [(x+r*math.cos(2*pi*k/n), y+r*ey*math.sin(2*pi*k/n), zz) for k in range(n)]
    prism([p[:2] for p in ring_(R, 0)], 0, .16, st, .02, top=mat('#b7c471', **GRASS))
    tl = .30                                                     # 꽃판의 기울기
    zb = .52
    rx, ry = 1.02*s, .86*s
    pt = lambda r, a, h=0: (x+rx*r*math.cos(a), y+.03+ry*r*math.sin(a)*math.cos(tl)-h*math.sin(tl), zb+ry*r*math.sin(a)*math.sin(tl)+h*math.cos(tl))
    # 회양목 둔덕: 바깥으로 부드럽게 내려앉은 고리
    hedge = []
    for k in range(30):
        a = 2*pi*k/30
        for r, dz, q in ((1.16, -.02, .15), (1.36, -.17, .17), (1.54, -.32, .13)):
            px, py, pz = pt(r, a)
            hedge.append((px, y+(py-y)*(1 if r < 1.3 else .97), max(.20, pz+dz), q*s*1.15, q*s*1.05, q*s))
    leaves(hedge, ('#4f7d2c', '#6a9a38', '#88b548', '#a5c95a'), .055, 175, 7)
    n = 48
    mesh([pt(1.04, 2*pi*k/n, .0) for k in range(n)], [tuple(range(n))], mat('#7d9a45', .95, vary=.25, bump=.6))
    rr = random.Random(3)
    sect = (('#7a3fb0', '#9a5fd0', '#5e2f98'), ('#ffffff', '#fbf6e8', '#fdfdfa'), ('#ffd034', '#ffbf1f', '#ffe06a'), ('#ee3f3a', '#ff6a55', '#e02f45'))
    for i, cols in enumerate(sect):
        P, T = [], []
        a0 = pi/4+.62+i*pi/2
        mesh([pt(0, 0, .035)]+[pt(1.0, a0+pi/2*k/12, .035) for k in range(13)], [tuple(range(14))], mat(('#6a3f96', '#d8d6c4', '#dba62c', '#c43a38')[i], .9, vary=.3, scale=9, edge=0, dirt=.4))
        for _ in range(300):
            a = pi/4+.62+i*pi/2+rr.random()*pi/2
            r = math.sqrt(rr.random())*.98
            P.append(pt(r, a, rr.uniform(.05, .085)))
        blossoms(P, cols, .052*s, 5+i)
    tufts([pt(math.sqrt(rr.random())*.98, rr.uniform(0, 6.28), 0) for _ in range(260)], .06, seed=6, n=4)
    tube([pt(1.03, 2*pi*k/40, .06) for k in range(40)], .035*s, mat('#f4f1e6', .6, vary=.03), closed=True)
    if not dial:
        return
    rd = mat('#ea3a55', .4, vary=.04, edge=.3, coat=.2)
    for a, L, w in ((pi*.70, .86, .070), (pi*.12, .62, .085), (-pi*.34, .74, .035)):
        p0, p1 = Vector(pt(-.18, a, .15)), Vector(pt(L, a, .15))
        sd = (Vector(pt(.5, a+pi/2, .15))-Vector(pt(0, 0, .15))).normalized()*w*s
        up = (Vector(pt(0, 0, .2))-Vector(pt(0, 0, .15))).normalized()*.035
        vs = [p0-sd*.7, p0+sd*.7, p1+sd*.45, p1-sd*.45]
        vs = [v-up for v in vs]+[v+up for v in vs]
        bevel(mesh(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], rd), .008, 1)
    q = pt(0, 0, .19)
    ball(*q, .10*s, rd, 1, 1, .6, sub=3)
    for k in range(12):                                          # 시각 표시
        p = pt(.90, k*pi/6, .10)
        ball(*p, .060*s if k % 3 == 0 else .038*s, mat('#fffdf2', .5, vary=0, edge=.1), 1, 1, .6, sub=2)
    # 난간
    m = mat('#dfe5e7', .3, metal=.35, vary=.03, edge=.4)
    P = ring_(R*.97, .16, 30)
    railing(P+P[:1], 0, .30, m, .45, .014, 1)
    tube([(a, b, c+.09) for a, b, c in P], .010, m, closed=True)
    hoop = [mat(c, .4, vary=.03, edge=.2) for c in ('#f0b429', '#2f7fc4', '#38a86b', '#e8584a')]
    for k in range(60):
        a = 2*pi*(k+.5)/60
        if math.sin(a) > .35:
            continue
        c = Vector((x+R*.97*math.cos(a), y+R*.97*ey*math.sin(a), .345))
        t = Vector((-math.sin(a), ey*math.cos(a), 0)).normalized()
        tube([tuple(c+t*.055*math.cos(j*pi/5)+Vector((0, 0, .055*math.sin(j*pi/5)))) for j in range(10)], .013, hoop[k % 4], closed=True, res=1)


# ------------------------------------------------------------------ 소품
def bench(x, y, z=0.0, rz=0.0):
    wd, ir = planks('#b77a48', '#6c4324', .06, 'x'), mat('#3a4346', .5, metal=.3, vary=.05, edge=.4)
    with group(at(x, y, z, rz)):
        with Bits(.006) as b:
            for i in range(3):
                b.box(0, -.09+i*.08, .19, .72, .065, .03, wd)
            for i in range(2):
                b.box(0, .14, .28+i*.09, .72, .03, .07, wd)
            for s in (-.28, .28):
                b.box(s, 0, 0, .04, .26, .19, ir)
                b.box(s, .155, .19, .04, .03, .26, ir)


def pigeon(x, y, z, rz, c='#8c98a8'):
    m = mat(c, .6, vary=.12, edge=.3)
    with group(at(x, y, z, rz, .22)):
        ball(0, 0, .30, .24, m, 1.5, .85, .8, sub=2)
        ball(.32, 0, .56, .13, mat('#5d7a86' if c != '#f4f3ee' else c, .5, vary=.05), sub=2)
        beam((-.25, 0, .32), (-.62, 0, .26), .12, m, n=6, r2=.05)
        beam((.42, 0, .55), (.54, 0, .52), .035, mat('#e08a5a', .5, vary=0), r2=.005)
        for s in (-1, 1):
            beam((.02, s*.07, 0), (.0, s*.07, .16), .025, mat('#d5604a', .5, vary=0), n=5)


def balloons(x, y, z, cols, seed=1):
    rr = random.Random(seed)
    for i, c in enumerate(cols):
        a = i*2.4
        px, py, pz = x+.13*math.cos(a), y+.10*math.sin(a), z+.62+.12*(i % 3)
        ball(px, py, pz, .12, mat(c, .25, vary=0, coat=.5, edge=0, dirt=.2), 1, 1, 1.18, sub=3)
        beam((x, y, z), (px, py, pz-.14), .006, mat('#f3efe4', .5, vary=0), n=4)


# ------------------------------------------------------------------ 짜임
def build(t):
    pv = brick('#e0c9a6', '#d2b78f', '#b39a78', .34, .17, .010, flat=True, bump=.25)
    floor(pv)
    grass = mat('#86b04f', **GRASS)
    h = 1.24
    relief_house(-4.45, 4.45, .98, 4.62, h)
    # 옥상 마당
    pave(-4.42, 4.42, .98, 4.55, h, ('#d8c9ae', '#c9b797', '#dfd3bd', '#cdbfa6'), .30, joint='#b5a58b', jitter=.25)
    rl = mat('#eef1f0', .4, vary=.03, edge=.3)
    railing([(-4.40, 4.4), (-4.40, .84), (4.40, .84), (4.40, 4.4)], h+.07, .30, rl, .42, .016)
    tx, ty = -1.35, 2.16
    tower_(tx, ty, h+.03, 7.42, t >= 3)
    # 옥상의 화분 울타리와 초록 차양
    for x0_, x1_ in ((-4.1, -2.75), (.05, 1.35), (3.95, 4.2)):
        n = max(1, int((x1_-x0_)/.24))
        box((x0_+x1_)/2, 4.28, h, x1_-x0_+.2, .30, .14, mat('#b9ab92', .85, vary=.12), .02)
        leaves([(x0_+k*(x1_-x0_)/n, 4.28, h+.24, .17, .15, .16) for k in range(n+1)], 'light', .06, 180, 4+n)
    for px, py, q in ((-3.45, 2.35, 'light'), (.72, 1.75, 'broad')):   # 옥상의 둥근 화분
        cyl(px, py, h+.03, .36, .16, mat('#c3b59b', .85, vary=.12, edge=.4), r2=.40, n=28, b=.02)
        shrub(px, py, h+.16, .30, int(px*7)+40, q, flowers=('#ff8fb0', '#ffffff', '#ffd34d'), size=.06)
    aw = mat('#2f9a80', .6, vary=.06, edge=.3)
    aw2 = mat('#f3efe2', .6, vary=.04, edge=.2)
    for i in range(8):
        surface(lambda u, v, i=i: (.02+.165*(i+u), 2.55+.72*v, h+.62+.20*math.sin(v*pi*.5)), 1, 6, aw if i % 2 else aw2, .02)
        box(.10+.165*i, 2.54, h+.55, .16, .02, .09, aw if i % 2 else aw2, .004)
    with Bits(.005) as b:
        for px in (.06, 1.30):
            for py in (2.58, 3.22):
                b.cyl((px, py, h), (px, py, h+.68), .020, rl, n=6)
        for px in (.38, .96):                                    # 탁자와 걸상
            b.cyl((px, 2.75, h), (px, 2.75, h+.24), .025, rl, n=6)
            b.cyl((px, 2.75, h+.24), (px, 2.75, h+.27), .16, mat('#e9d9b8', .6, vary=.05), n=14)
            for q in (-1, 1):
                b.box(px+q*.21, 2.72, h+.03, .11, .11, .12, mat('#e2574a', .6, vary=.05))
    for px in (-3.3, 1.75, 3.95) if t else ():                   # 전망 망원경
        cyl(px, 1.08, h+.03, .05, .22, mat('#3a7fa8', .4, metal=.2, vary=.04, edge=.4), r2=.03, n=10)
        beam((px, 1.16, h+.30), (px+.02, .98, h+.27), .045, mat('#3a7fa8', .4, metal=.2, vary=.04, edge=.4), n=10)
    # 앞마당: 화강암 띠와 잔디밭
    lt = mat('#cbb08a', .85, vary=.08, edge=0)
    if not kit.NOFLOOR:                                          # 바닥 없는 인쇄면에서는 줄눈 띠도 뺀다
        with Bits(0) as b:
            for px in (-.95, .15):
                b.box(px, -2.0, .0, .07, 5.3, .008, lt)
            for py in (-4.3, -.05, .55):
                b.box(0, py, .0, 8.9, .07, .009, lt)
            for i in range(6):
                b.box(-.40, -4.0+i*.75, .0, 1.03, .05, .008, lt)
    crb = mat('#cfc7b7', .85, vary=.12, edge=.35)

    def plot(pts, hh=.10):
        n = len(pts)
        cx, cy = sum(p[0] for p in pts)/n, sum(p[1] for p in pts)/n
        prism(pts, 0, hh, crb, .02)
        prism([(cx+(a-cx)*.93, cy+(b-cy)*.93) for a, b in pts], .02, hh+.02, grass, .015)
    left = rounded(3.1, 1.75, .45, 6, -2.75, -3.55)
    plot(left)
    if t < 1:
        plot(rounded(2.5, 2.2, .5, 6, -2.75, -1.15))
    lawn(lambda x, y: ((abs(x+2.75) < 1.42 and abs(y+3.55) < .76) or (t < 1 and abs(x+2.75) < 1.1 and abs(y+1.15) < .95)), lambda x, y: .11, 1500, .09, 5, flowers=('#ffffff', '#ffd95a', '#f3a6c0'))
    flower_clock(2.05, -2.35, 1.0, t >= 2)
    plot(rounded(1.75, .62, .28, 6, 3.35, -4.36), .09)
    shrub(3.88, -4.33, .09, .25, 13, 'light', size=.06)
    shrub(2.85, -4.36, .09, .20, 14, 'broad', flowers=('#ff7f9a', '#ffd34d'), size=.055)
    # 건물 앞 화단
    for i, (x, w) in enumerate(((-3.4, 1.7), (-1.55, 1.3), (2.35, 1.4), (3.85, .95))):
        with Bits(.01) as b:
            b.box(x, .40, 0, w, .34, .10, crb)
        leaves([(x-w/2+.16+k*.23, .40, .16, .16, .14, .13) for k in range(int((w-.1)/.23))], ('#4f7d2c', '#6a9a38', '#88b548'), .055, 190, i+3, flowers=('#ff7f9a', '#ffffff', '#ffb3c7') if i % 2 else None, fsize=.045)
    if t < 1:
        for x, y in ((-3.5, -1.15), (-2.0, -1.15)):
            shrub(x, y, .1, .48, 7+int(x), 'broad', size=.07)
        flowerbed(-2.75, -1.15, .11, .42, ('#ff7f9a', '#ffd34d', '#ffffff'), 3)
    if t >= 1:
        sx, sy = -2.85, -1.10
        zt = pedestal(sx, sy)
        admiral(sx, sy, zt, 1.80)
        chain_fence(sx, sy, 2.55, 2.25)
        shrub(-4.0, -3.7, .1, .36, 11, 'broad', size=.065)
        shrub(-1.55, -3.75, .1, .33, 12, 'broad', size=.065, flowers=('#ff8fb0', '#ffffff'))
        leafy(-3.05, -3.35, .1, 1.55, 5, 'cherry', size=.085)
        leafy(-3.95, 3.95, h, 1.7, 8, 'cherry', size=.095)
        folk(-.45, -2.4, .01, .56, '#e9654f', '#3f5f8f', 3, pose='walk')
        folk(-.12, -2.55, .01, .40, '#4aa3c8', '#5c4a3a', 4, pose='walk')
        folk(-.62, -.55, .01, .55, '#f2b632', '#3b3f58', 5, face=pi*.75, pose='wave')
        for i, (x, y) in enumerate(((-.7, -3.45), (-.35, -3.62), (-.05, -3.40))):
            pigeon(x, y, .01, i*1.9, ('#8c98a8', '#f4f3ee', '#76828f')[i])
    if t < 2:                                                    # 정자가 서기 전의 옥상 꽃밭
        q = rounded(2.3, 1.6, .5, 6, 2.75, 2.75)
        prism(q, h, .15, crb, .02)
        prism([(2.75+(a-2.75)*.92, 2.75+(b-2.75)*.92) for a, b in q], h+.03, .14, grass, .015)
        for i, (x, y, r_) in enumerate(((2.05, 2.85, .30), (3.45, 2.80, .32), (2.75, 3.15, .36))):
            shrub(x, y, h+.16, r_, 70+i, ('broad', 'light', 'dark')[i], size=.065)
        flowerbed(2.75, 2.42, h+.16, .42, ('#ff7f9a', '#ffd34d', '#ffffff'), 5, 60)
    if t >= 2:
        octagon_hall(2.75, 2.75, h+.03, 1.0, t >= 3)
        bench(-2.75, -4.50+.02, 0, 0)
        folk(.90, 1.35, h+.03, .50, '#ef6a9e', '#2f4f86', 14, pose='wave')
        folk(1.20, 1.38, h+.03, .50, '#6ab04c', '#5c4a3a', 15)
        folk(.35, -4.25, .01, .55, '#6ab04c', '#e7dcc4', 16, face=.6)
        leafy(4.15, .10, 0, 1.45, 6, 'light', size=.09)
    if t >= 3:
        leafy(.62, 3.95, h, 1.5, 9, 'cherry', size=.09)
        for x, y in ((-.95, -4.35), (.15, -4.35), (-.95, -.35), (.15, -.35)):
            lamp_post(x, y, 0, .95)
        paper_lamps((-.95, -4.35, 1.02), (-.95, -.35, 1.02), 8, .18, r=.085)
        paper_lamps((.15, -4.35, 1.02), (.15, -.35, 1.02), 8, .18, r=.085)
        folk(-.50, -4.10, .01, .58, '#4aa3c8', '#3b3f58', 21)
        balloons(-.30, -4.16, .42, ('#ff5d6c', '#ffd34d', '#5fc3f0', '#8fe08f', '#ff9fd0'), 2)
        folk(-.42, -1.35, .01, .55, '#f3efe4', '#c0553f', 22, dress=True)
        folk(-.12, -1.42, .01, .55, '#7f6ab8', '#2f4f86', 23, pose='wave')
        folk(-2.75, -4.46, .02, .55, '#ef6a4e', '#2f4f86', 24, pose='sit')
        folk(-3.75, 1.45, h+.03, .5, '#f2b632', '#3b3f58', 25)
        folk(-2.95, 3.1, h+.03, .5, '#ef6a9e', '#5c4a3a', 27, pose='walk', face=0)
        folk(3.75, -.75, .01, .55, '#e9654f', '#2f4f86', 28, pose='walk', face=pi)
        folk(3.45, -.62, .01, .40, '#f2b632', '#3b3f58', 29, pose='walk', face=pi)
        folk(.62, -1.0, .01, .55, '#f3efe4', '#6a7c4a', 31, face=-.8, pose='wave')
        folk(3.9, 1.25, h+.03, .5, '#4aa3c8', '#5c4a3a', 26, pose='wave')
        rr = random.Random(4)
        P = []
        for _ in range(170):                                     # 흩날린 벚꽃잎
            a, d = rr.uniform(0, 6.3), abs(rr.gauss(0, .8))
            p = (-2.4+d*1.2*math.cos(a), -3.9+d*.5*math.sin(a))
            if clip_xy(*p, .4):
                P.append((*p, .125 if abs(p[0]+2.75) < 1.45 and abs(p[1]+3.55) < .8 else .02))
        blossoms(P, ('#fbd3e0', '#f7b9cf'), .03, 4)
        for i in range(4):
            pigeon(-.6+i*.22, -3.0-.13*(i % 2), .01, i*1.3, ('#8c98a8', '#76828f', '#f4f3ee', '#8c98a8')[i])
