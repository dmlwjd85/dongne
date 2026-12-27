"""35 호미곶 해맞이광장: 1908년에 불을 켠 여덟모 벽돌 등대, 물 위로 드러난 갯바위, 바다에서 떠오르는 해.

해맞이광장 앞바다의 손 조각은 작가가 있는 작품이라 짓지 않는다. 그 자리는 등대와 해돋이로 보여 준다.
"""
from base import *

SX, SY = 2.85, -3.2                                             # 해가 뜨는 자리


def LIGHT(t):
    if t < 3:
        return dict(sun=3.7, sky=1.18, warm='#fff1dc', skycol=('#bfe3f5', '#fdf6e8'))
    return dict(sun=3.5, sky=1.0, warm='#ffd9a8', skycol=('#c4cdf0', '#ffdcbc'))


def octa(x, y, r, a0=pi/8):
    return [(x+r*math.cos(a0+k*pi/4), y+r*math.sin(a0+k*pi/4)) for k in range(8)]


def lighthouse(x, y, z, h, lit=False):
    """밑이 넓고 위로 갈수록 가늘어지는 흰 여덟모 탑. 창마다 세모 머릿돌을 얹었다."""
    wt = plaster('#f4f2ec', '#b3b0a4', .16, .6)
    tr = mat('#ffffff', .5, vary=.03, edge=.45, dirt=.4)
    dk = mat('#35474f', .3, vary=.08, edge=.2)
    pane = mat('#ffdf8c', .4, vary=0, glow=3, edge=0) if lit else glass('#a9cfdc', '#2f5f73', .1, z, z+h)
    prof = [(0, 1.02), (.10, 1.02), (.12, .93), (.34, .90), (.62, .80), (1.0, .735), (h*.5, .63), (h-.30, .535), (h-.28, .60), (h-.16, .62), (h-.10, .72), (h, .74)]

    def rad(zz):
        for (a, r), (b, q) in zip(prof, prof[1:]):
            if a <= zz <= b:
                return r+(q-r)*(zz-a)/(b-a or 1)
        return prof[-1][1]
    vs = [(*p, z+zz) for zz, r in prof for p in octa(x, y, r)]
    n = len(prof)
    ob = mesh(vs, [(j*8+k, j*8+(k+1) % 8, (j+1)*8+(k+1) % 8, (j+1)*8+k) for j in range(n-1) for k in range(8)]+[tuple((n-1)*8+k for k in range(8))], wt)
    bevel(ob, .018, 2)
    ap = math.cos(pi/8)
    for f in (4, 5, 6, 7):                                       # 보이는 네 면
        a = f*pi/4
        d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        rows = [(.30, .62, .36)] if f == 6 else [(.62, .34, .22)]
        rows += [(1.45, .36, .21), (2.25, .34, .20), (3.02, .32, .19), (h-.86, .28, .17)]
        for i, (zz, wh, ww) in enumerate(rows):
            if zz+wh > h-.4:
                continue
            c = lambda u, v, o: Vector((x, y, z+zz+v))+d*((rad(zz+v)*ap)+o)+s*u
            door = f == 6 and i == 0
            with Bits(.004) as b:
                b.quad((c(-ww/2, 0, .012), c(ww/2, 0, .012), c(ww/2, wh, .014), c(-ww/2, wh, .014)), mat('#6b4a35', .6, vary=.1) if door else pane)
                for u in (-ww/2, ww/2):
                    b.cyl(c(u, -.02, .012), c(u, wh+.02, .014), .026, tr, n=6)
                b.cyl(c(-ww/2-.05, -.02, .03), c(ww/2+.05, -.02, .03), .034, tr, n=6)
                b.cyl(c(-ww/2-.07, wh+.03, .03), c(ww/2+.07, wh+.03, .03), .032, tr, n=6)
                b.cyl(c(-ww/2-.08, wh+.04, .03), c(0, wh+.17, .03), .026, tr, n=6)          # 세모 머릿돌
                b.cyl(c(ww/2+.08, wh+.04, .03), c(0, wh+.17, .03), .026, tr, n=6)
                if not door:
                    b.cyl(c(0, 0, .018), c(0, wh, .018), .010, dk, n=4)
                    b.cyl(c(-ww/2, wh*.5, .018), c(ww/2, wh*.5, .018), .010, dk, n=4)
    zt = z+h
    prism(octa(x, y, .80), zt, .07, tr, .015)
    railing([(*p, zt+.07) for p in octa(x, y, .74)+octa(x, y, .74)[:1]], 0, .24, tr, .16, .012, 2)
    prism(octa(x, y, .46), zt+.07, .26, wt, .015)
    z1 = zt+.33
    gl = mat('#ffe9a6', .3, vary=0, glow=5, edge=0) if lit else glass('#c3e6e6', '#3f7f8c', .06, z1, z1+.52)
    prism(octa(x, y, .37), z1, .50, gl, 0)
    with Bits(0) as b:
        for p in octa(x, y, .385):
            b.cyl((*p, z1), (*p, z1+.50), .020, tr, n=6)
        q = octa(x, y, .385)
        for zz in (.17, .34):
            for i in range(8):
                b.cyl((*q[i], z1+zz), (*q[(i+1) % 8], z1+zz), .010, tr, n=4)
    cyl(x, y, z1+.05, .16, .40, mat('#fff3c4', .2, vary=0, glow=8 if lit else .4, edge=0), n=16)
    prism(octa(x, y, .50), z1+.50, .07, tr, .015)
    surface(lambda u, v: (x+.46*math.cos(v*pi/2)*math.cos(2*pi*u), y+.46*math.cos(v*pi/2)*math.sin(2*pi*u), z1+.57+.32*math.sin(v*pi/2)), 32, 10, tr)
    ball(x, y, z1+.93, .075, tr, sub=2)
    beam((x, y, z1+.95), (x, y, z1+1.38), .014, mat('#8b979c', .4, metal=.5, vary=0))
    return z1


def shore(x):
    """뭍의 앞 가장자리. 오른쪽으로 갈수록 바다가 깊이 들어온다."""
    return -1.55+.42*math.sin(x*1.15+.6)+.20*math.sin(x*2.9)+max(0, x-1.6)*.62


def reef(seed, xs):
    """호미곶 앞바다처럼 물 위로 낮게 드러난 넓적한 갯바위."""
    rr = random.Random(seed)
    for x0, x1 in xs:
        x = x0
        while x < x1:
            r = rr.uniform(.20, .52)
            y = shore(x)-rr.uniform(.05, .55)
            if clip_xy(x, y, .5) and y < 2.6:
                crag(x, y, -.02, r, rr.randrange(99), ('#6b6259', '#8f8272', '#544c45'), rr.uniform(.42, .7), rr.uniform(1.0, 1.5))
            x += r*rr.uniform(.9, 1.5)


def canola(x0, x1, y0, y1, z, seed=2):
    """이랑을 지어 핀 유채꽃."""
    rr = random.Random(seed)
    P, S = [], []
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            a, b = x+rr.uniform(-.05, .05), y+rr.uniform(-.05, .05)
            S.append((a, b, z))
            for _ in range(9):
                P.append((a+rr.gauss(0, .07), b+rr.gauss(0, .07), z+rr.uniform(.20, .36)))
            x += .12
        y += .19
    tufts(S, .24, ('#5f9a38', '#77ad43', '#8fbf4f'), seed, 5, .02)
    blossoms(P, ('#ffd21f', '#ffe04d', '#f7bf12'), .055, seed)


def museum(x, y, z):
    """등대 곁의 낮은 등대박물관. 실제 건물을 옮기지 않고 규모만 맞춘 게임용 모습."""
    wt, gy = plaster('#eef0ee', '#a9ada6', .18), mat('#c6ced0', .5, vary=.06, edge=.4)
    gl, fr = glass('#b9e0ea', '#2f6b80', .08, z, z+1.2), mat('#4b5a61', .5, vary=.05, edge=.3)
    with Bits(.012) as b:
        b.box(x, y, z-.05, 2.5, 1.15, 1.0, wt)
        b.box(x, y, z+.95, 2.64, 1.29, .08, gy)
        b.box(x-.55, y+.05, z+1.03, 1.2, .85, .42, wt)
        b.box(x-.55, y+.05, z+1.45, 1.32, .97, .07, gy)
        window(b, x-.62, y-.59, z+.22, 1.0, .52, fr, gl, 5, 1, .06)
        window(b, x+.72, y-.59, z+.08, .52, .70, fr, gl, 2, 1, .06)
        window(b, x-.55, y-.39, z+1.13, .95, .24, fr, gl, 5, 1, .05)
        b.box(x+.72, y-.78, z+.82, .84, .42, .06, gy)
        for u in (.36, 1.08):
            b.cyl((x+u, y-.94, z), (x+u, y-.94, z+.82), .025, gy, n=8)


def sunrise():
    """물마루에 걸린 붉은 해와 물 위의 빛길."""
    m, nt, b = blank_mat('sunball', .6, .1)
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(coords(nt), sp.inputs[0])
    col = ramp(nt, sp.outputs[2], (.05, '#ff3d14'), (.42, '#ff7a22'), (.95, '#ffc65a'))
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(col, b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.35
    ball(SX, SY, .06, 1.12, m, 1, 1, .80, sub=5)
    for r, w in ((1.32, .035), (1.58, .025)):                    # 해 둘레에 번지는 물결
        tube([(SX+r*math.cos(k*pi/24), SY+r*.9*math.sin(k*pi/24), .035) for k in range(48) if clip_xy(SX+r*math.cos(k*pi/24), SY+r*.9*math.sin(k*pi/24), .35)], w, mat('#ff9d4a', .4, vary=0, glow=1.5, edge=0, dirt=0))
    rr = random.Random(8)
    vs, fs = [], []
    for i in range(150):                                         # 뭍 쪽으로 부서지는 빛
        d = rr.random()**.8
        px, py = SX-1.0-d*4.2, SY+d*.95+rr.gauss(0, .10+.34*d)
        if not clip_xy(px, py, .45) or py > shore(px)-.25:
            continue
        w, h = rr.uniform(.08, .30)*(1.15-.6*d), rr.uniform(.012, .028)
        n = len(vs)
        zz = .035+rr.uniform(0, .012)
        vs += [(px-w, py, zz), (px, py-h, zz), (px+w, py, zz), (px, py+h, zz)]
        fs.append((n, n+1, n+2, n+3))
    mesh(vs, fs, mat('#ff9a3c', .4, vary=0, glow=1.5, edge=0, dirt=0))


def build(t):
    dawn = t >= 3
    floor(sea('#1c4a86', '#3f8db4', '#86d2cc', 1.0, 1.0, .5, 1.4) if dawn else sea('#07507c', '#1486a0', '#58cdc6', 1.0, 1.0, .5, 1.5))
    z = .62
    N = 60
    front = [(-4.72+8.9*i/N, 0) for i in range(N+1)]
    line = [(x, max(-4.7, min(4.2, shore(x)))) for x, _ in front if shore(x) < 3.2]
    out = line+[(4.35, 3.4), (4.45, 4.66), (-4.72, 4.66)]
    bluff(out, -.2, z, 5, ('#776d62', '#9d8e7a', '#5a5149'), .12, .10, .10, mat('#86ab52', **GRASS), .22)
    reef(4, ((-4.4, 4.2),))
    for i, (x, y, r) in enumerate(((-3.6, -3.1, .42), (-2.9, -3.35, .24), (-.9, -3.0, .30), (.1, -3.7, .46), (.75, -3.4, .22), (-1.9, -4.1, .28))):
        if not (dawn and x > -1.2):
            crag(x, y, -.03, r, 50+i, ('#6b6259', '#8f8272', '#544c45'), .5, 1.35)
    # 광장의 돌바닥과 난간
    stone = mat('#ddd3c0', .85, vary=.12, scale=4, bump=.3, edge=.3)
    ms = brick('#cfc3ae', '#b6a78e', '#857762', .26, .11, .014)
    yard = [(-4.35, .55), (-4.2, -.62), (-2.6, -.86), (-.9, -.62), (.6, -.72), (1.9, -.30), (2.75, .45), (2.95, 1.35), (.2, 1.45), (-4.35, 1.45)]
    prism(yard, z-.30, .34, ms, .02, top=stone)
    railing([(-4.15, -.54, z+.04), (-2.6, -.78, z+.04), (-.9, -.54, z+.04), (.6, -.64, z+.04), (1.86, -.23, z+.04), (2.68, .50, z+.04), (2.86, 1.30, z+.04)], 0, .30, mat('#f1f1ec', .5, vary=.04, edge=.3), .42, .020)
    lx, ly = 1.55, 2.35
    prism(octa(lx, ly, 1.42), z-.1, .20, ms, .02, top=stone)
    prism([(lx-.36, 1.0), (lx+.36, 1.0), (lx+.36, 1.8), (lx-.36, 1.8)], z-.1, .145, stone, .01)
    lighthouse(lx, ly, z+.10, 4.25, dawn)
    inn = lambda x, y: y > max(1.55, shore(x)+.55) and math.hypot(x-lx, y-ly) > 1.5 and x < 4.1
    beds = ((-4.35, -.15, 1.75, 2.75),) if t else ()
    lawn(lambda x, y: inn(x, y) and not any(a-.05 < x < b+.05 and c-.05 < y < d+.05 for a, b, c, d in beds), lambda x, y: z, 1700, .12, 3, flowers=None, box_=(-4.55, 4.1, 1.5, 4.5))
    bl = {'broad': [], 'dark': []}
    rr = random.Random(6)
    for i in range(12):                                          # 뒤쪽 솔숲
        x = -4.2+i*.72
        if 0.35 < x < 2.8 and t < 0:
            continue
        q = rr.uniform(.36, .50)
        bl[('broad', 'dark')[i % 2]].append((x, 4.22+rr.uniform(-.08, .05), z+.34+rr.uniform(0, .2), q, q*.8, q))
    for k, v in bl.items():
        leaves(v, k, .12, 170, len(k))
    haesong(3.55, 3.55, z, 2.0, 2, pads=5)
    if t >= 1:
        canola(-4.35, -.15, 1.75, 2.75, z)
        haesong(-3.9, 3.45, z, 1.9, 4, pads=5)
        folk(-1.7, .25, z+.04, .56, '#e9654f', '#3f5f8f', 3)
        folk(-1.15, .15, z+.04, .54, '#4aa3c8', '#5c4a3a', 5, pose='wave')
        seabird(-2.6, -2.5, 1.5, .62, .4)
    if t >= 2:
        museum(-1.85, 3.48, z)
        for i, (x, y, c, p) in enumerate(((.35, .2, '#f2b632', 'walk'), (2.1, .75, '#6ab04c', 'stand'), (-3.1, .1, '#ef6a9e', 'stand'), (.95, .95, '#f6f2e6', 'walk'))):
            folk(x, y, z+.04, .55, c, ('#2f4f86', '#3b3f58', '#7a5a3e', '#c0553f')[i], 20+i, pose=p, face=(-.4, -1.0, -pi/2, 1.2)[i])
        for x, y in ((-3.6, .95), (-.6, .85), (2.3, 1.15)):
            lamp_post(x, y, z+.04, .85, lit=dawn)
        boat(-2.9, -4.0, .02, 1.7, .25, '#f6f7f3', '#e4572e')
        seabird(.6, -2.3, 1.7, .55, 1.2)
    if t >= 3:
        sunrise()
        cols = ('#d8432f', '#f2b632', '#4aa3c8', '#ef6a9e', '#6ab04c', '#8a63c9', '#f28c3a')
        for i in range(13):                                      # 해를 맞으러 온 사람들
            x = -3.75+i*.44
            folk(x, -.30+.12*math.sin(i*2.1)-(.05 if x < -1 else 0), z+.04, .52+.03*(i % 3), cols[i % 7], ('#2f4f86', '#3b3f58', '#5c4a3a')[i % 3], 40+i, pose='wave' if i % 4 == 1 else 'stand', face=-.75)
        paper_lamps((-4.0, 1.35, z+1.0), (-.6, .85, z+.95), 11, .16, r=.10)
        paper_lamps((-.6, .85, z+.95), (2.3, 1.15, z+.95), 10, .14, r=.10)
        seabird(1.1, -1.7, 2.3, .55, .2)
