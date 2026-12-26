"""부산편 명소 12곳. 함수마다 tier 0~3을 받아 그 단계까지의 풍경을 짓는다. 자리는 다섯 상태에서 늘 같다."""
from kit import *

SAND = dict(rough=.95, vary=.14, scale=7, bump=.5, bscale=60)
GRASS = dict(rough=.95, vary=.28, scale=3, bump=.6, bscale=40)
STONE = dict(rough=.9, vary=.2, scale=3, bump=.5, bscale=14)
pi = math.pi


def foam_line(pts, r=.05, z=.03):
    """물가에 닿은 흰 포말. 살짝 끊기고 겹친 두 줄."""
    w = mat('#fbfffd', .7, vary=.05)
    tube([(x, y, z) for x, y in pts], r, w)
    rr = random.Random(len(pts)*7)
    for i in range(len(pts)*5):
        k = rr.uniform(0, len(pts)-1.001)
        a, b = pts[int(k)], pts[int(k)+1]
        t = k-int(k)
        x, y = a[0]+(b[0]-a[0])*t+rr.uniform(-.2, .2), a[1]+(b[1]-a[1])*t+rr.uniform(-.2, .2)
        if clip_xy(x, y, .4):
            ball(x, y, z-.01, rr.uniform(.03, .09), w, 1.6, 1, .35, sub=2)


def paving(x0, x1, y0, y1, z=.0, s=.62, cols=('#d9cdb6', '#cbbca1', '#e4dac6')):
    rr = random.Random(5)
    nx, ny = int((x1-x0)/s), int((y1-y0)/s)
    for i in range(nx):
        for j in range(ny):
            x, y = x0+(i+.5)*(x1-x0)/nx, y0+(j+.5)*(y1-y0)/ny
            if clip_xy(x, y, .62):
                box(x, y, z-.02, (x1-x0)/nx*.94, (y1-y0)/ny*.94, .05, mat(rr.choice(cols), .85, vary=.08), .012)


def steps(x, y, z, w, n, rise, run, m, rz=0.0):
    """앞(-Y)에서 뒤로 올라가는 계단."""
    with group(at(x, y, z, rz)):
        for i in range(n):
            box(0, i*run+run/2+(n-i-1)*run/2, 0, w, (n-i)*run, (i+1)*rise, m, .012) if False else box(0, i*run+run/2, 0, w, run*1.02, (i+1)*rise, m, .015)


# ------------------------------------------------------------------ 5 을숙도
def reeds(x, y, r, n, seed=1, h=1.0):
    rr = random.Random(seed)
    stem = [mat(c, .9, vary=.12) for c in ('#c8a45a', '#b48c43', '#8fa04a')]
    plume = [mat(c, .95, vary=.1) for c in ('#f0dcab', '#e6c98c', '#d9b273')]
    for i in range(n):
        a, d = rr.uniform(0, 6.28), r*math.sqrt(rr.random())
        px, py = x+d*math.cos(a), y+d*math.sin(a)*.75
        if not clip_xy(px, py, .55):
            continue
        hh = h*rr.uniform(.75, 1.2)
        lx = rr.uniform(.02, .22)*h
        beam((px, py, 0), (px+lx, py, hh), .016, stem[i % 3], n=5)
        ball(px+lx*1.15, py, hh+.08, .05, plume[i % 3], .75, .75, 2.6, sub=2, rot=(0, .35, 0))
        if i % 3 == 0:
            beam((px, py, hh*.2), (px+.2*h, py+rr.uniform(-.1, .1), hh*.62), .02, stem[2], n=4, r2=.003)


def swan(x, y, z, s=.6, rz=0.0, young=False):
    w = mat('#fdfdf9' if not young else '#cfc8bd', .55, vary=.03)
    with group(at(x, y, z, rz)):
        ball(0, 0, s*.18, s*.36, w, 1.5, .85, .75, sub=3)
        ball(-s*.42, 0, s*.32, s*.2, w, 1.3, .7, .7, sub=3, rot=(0, .5, 0))
        for k in (1, -1):
            ball(-s*.08, k*s*.2, s*.28, s*.3, w, 1.4, .3, .62, sub=3, rot=(0, .15, 0))
        tube([(s*.4, 0, s*.25), (s*.62, 0, s*.5), (s*.5, 0, s*.85), (s*.58, 0, s*1.06)], s*.075, w)
        ball(s*.62, 0, s*1.1, s*.115, w, 1.2, .9, .9, sub=2)
        beam((s*.7, 0, s*1.1), (s*.92, 0, s*1.03), s*.055, mat('#f3b431', .5, vary=0), r2=s*.02)
        beam((s*.88, 0, s*1.045), (s*.96, 0, s*1.02), s*.03, mat('#23262b', .5, vary=0), r2=s*.01)


def eulsuk(t):
    floor(water('#2a7f95', '#8fd3bf', 1.1, bump=.2))
    mud = mat('#b79a68', **SAND)
    gr = mat('#a9ad57', **GRASS)

    def isle(pts, h=.14, m=gr):
        prism([(x*1.1, y*1.12) for x, y in pts], -.1, .16, mud, .06)
        prism(pts, .02, h, m, .08)
    isle([(-4.6, 4.3), (-4.65, .2), (-3.5, -.6), (-2.1, .3), (-.4, 1.4), (1.2, 1.7), (3.0, 1.3), (4.5, 2.0), (4.4, 4.4), (0, 4.5)])
    isle([(1.4, -2.0), (2.5, -1.1), (4.3, -1.4), (4.4, -3.2), (3.0, -3.7), (1.7, -3.0)])
    reeds(-3.4, 2.2, 1.5, 120, 1, 1.35)
    reeds(3.3, 3.2, 1.3, 90, 2, 1.25)
    reeds(3.3, -2.2, 1.0, 60, 3, 1.05)
    swan(-1.6, -1.6, 0, .95, .25)
    swan(-.1, -2.7, 0, .85, 2.7)
    if t >= 1:
        reeds(-.6, 3.6, 1.6, 90, 4, 1.4)
        swan(-3.0, -3.0, 0, .8, .1)
        swan(-3.9, -2.1, 0, .5, .3, True)
        swan(.9, -.2, 0, .62, 2.9)
        for i, (x, y, z) in enumerate([(-1.2, 1.0, 3.9), (-.2, 1.2, 4.2), (.8, 1.0, 4.0)]):
            gull(x, y, z, .62, .3)
    if t >= 2:                                        # 나무다리와 탐조대
        wood = mat('#b77a48', .8, vary=.25, scale=8)
        dark = mat('#7a4c2c', .85, vary=.2)
        for i in range(30):
            u = i/29
            x, y = -4.3+u*5.6, -.35+1.9*math.sin(u*2.2)*.6
            box(x, y, .42, .2, .74, .06, wood, .01, rz=.25*math.cos(u*2.2))
            if i % 5 == 0:
                for s in (-.33, .33):
                    beam((x, y+s, -.1), (x, y+s, .95), .035, dark)
        for s in (-.34, .34):
            tube([(-4.3+u*5.6, -.35+1.9*math.sin(u*2.2)*.6+s, .92) for u in [k/8 for k in range(9)]], .03, dark)
        person(-1.9, .55, .47, .55, '#f2b632')
        person(-1.4, .72, .47, .42, '#4aa3c8')
    if t >= 3:                                        # 낙동강하구에코센터: 물가의 길고 둥근 유리 건물
        white = mat('#f4f3ec', .45, vary=.04)
        gl = mat('#2e7795', .1, vary=.15, scale=1.5)
        arc = lambda r0, r1, a0, a1, n=20: [(.6+r1*math.cos(a), .6+r1*.8*math.sin(a)) for a in [a0+(a1-a0)*k/n for k in range(n+1)]] + [(.6+r0*math.cos(a), .6+r0*.8*math.sin(a)) for a in [a1-(a1-a0)*k/n for k in range(n+1)]]
        prism(arc(2.35, 3.75, .55, 2.3), .12, .28, white, .03)
        prism(arc(2.5, 3.6, .58, 2.27), .4, .95, gl, .02)
        prism(arc(2.2, 3.9, .52, 2.33), 1.35, .2, white, .04)
        prism(arc(2.6, 3.5, .8, 1.9), 1.55, .6, gl, .02)
        prism(arc(2.3, 3.75, .72, 1.98), 2.15, .16, white, .04)
        for k in range(15):
            a = .62+k*.115
            beam((.6+2.42*math.cos(a), .6+2.42*.8*math.sin(a), .4), (.6+2.42*math.cos(a), .6+2.42*.8*math.sin(a), 1.36), .035, white)
        for i, (x, y, z) in enumerate([(-3.0, 2.0, 4.4), (-2.3, 2.5, 4.9), (-1.5, 2.9, 5.3), (-2.4, 1.5, 4.7), (-1.7, 1.0, 4.9)]):
            gull(x, y, z, .7, .35)


# ------------------------------------------------------------------ 7 감천문화마을
def cube_house(x, y, z, w, d, h, c, rr, tank=True, door=None):
    box(x, y, z, w, d, h, mat(c, .75, vary=.09, scale=3), .03)
    trim = mat('#fbf6ea', .7, vary=.03)
    box(x, y, z+h, w+.09, d+.09, .07, trim, .015)
    box(x, y, z+h+.045, w-.1, d-.1, .04, mat(c, .85, vary=.12), 0)
    g = mat('#2f5f82', .15, vary=.12)
    fy = y-d/2
    dw = w*.24
    side = 1 if rr.random() < .5 else -1
    box(x+side*w*.27, fy, z, dw, .05, h*.62, mat(door or rr.choice(('#7c3f2a', '#2c5f72', '#d2582f')), .6, vary=.08), .01)
    box(x-side*w*.16, fy, z+h*.36, w*.34, .05, h*.36, trim, .01)
    box(x-side*w*.16, fy-.01, z+h*.4, w*.28, .06, h*.28, g, 0)
    box(x-side*w*.16, fy-.02, z+h*.4, .03, .065, h*.28, trim, 0)
    box(x+w/2, y, z+h*.4, .05, d*.3, h*.28, g, 0)
    if tank:
        cyl(x+rr.uniform(-.2, .2)*w, y+d*.18, z+h+.08, .15, .24, mat(rr.choice(('#2c79c4', '#f2c230', '#2c79c4')), .4, vary=.05), n=14, b=.02)


PASTEL = ('#7cc7e8', '#f6b3bd', '#ffe08a', '#a5dcc0', '#f79d72', '#c5b3e6', '#fbf3df', '#5db0d8', '#f58a93', '#ffd166')


def gamcheon(t):
    rr = random.Random(21)
    floor(mat('#c8b695', **STONE))
    wall = mat('#b3a68f', .95, vary=.25, scale=4, bump=.7, bscale=10)
    rows = (4, 5, 6, 6)[t]
    y0, dy, dz = -1.9, 1.08, .6
    for r in range(rows):                              # 산비탈 축대
        yb = y0+r*dy
        box(0, (yb-.62+4.55)/2, r*dz-.02, 8.9-r*.12, 4.55-(yb-.62), dz+.02 if r else .3, wall, .03)
    top = lambda r: .28 if r == 0 else r*dz+dz
    for r in range(rows):
        x = -4.2+(.25 if r % 2 else 0)
        z = top(r)
        while x < 4.1:
            w = rr.uniform(.92, 1.3)
            if x+w > 4.35:
                break
            if not -.62 < x+w/2 < .92:                 # 가운데 골목 계단을 비워 둔다
                cube_house(x+w/2, y0+r*dy+.05, z, w*.95, .92, rr.uniform(.82, 1.08), PASTEL[(r*3+int((x+5)*1.7)) % len(PASTEL)], rr)
            x += w+.05
    st = mat('#e7dcc5', .9, vary=.12)
    paint = ('#58b4e0', '#ffd166', '#f58a93', '#8ed6b0', '#c5b3e6')
    ya, za = y0-.62-.9, 0                              # 골목 계단. 셋째 단계부터 무지개로 칠한다
    yb, zb = y0+(rows-1)*dy-.62, top(rows-1)
    n = rows*5
    for i in range(n):
        y = ya+(yb-ya)*(i+.5)/n
        box(.14, y, 0, .8, (yb-ya)/n*1.02, za+(zb-za)*(i+1)/n+.03, mat(paint[i % 5], .8, vary=.06) if t >= 2 else st, .012)
    rail = mat('#fbf6ea', .7, vary=.03)
    for s in (-.3, .58):
        beam((s, ya, .5), (s, yb, zb+.5), .025, rail)
        for i in range(0, n, 4):
            y = ya+(yb-ya)*(i+.5)/n
            beam((s, y, za+(zb-za)*(i+1)/n), (s, y, za+(zb-za)*(i+.5)/n+.5), .02, rail)
    paving(-4.6, 4.6, -4.6, -2.6, 0, .66)
    # 물고기 조형물과 난간
    if t >= 1:
        for x in (-3.2, -1.7, 1.9, 3.4):
            bush(x, -2.95, .02, .34, int(x*3+20), flowers='#ff7f9a')
        person(-.7, -3.4, .02, .62, '#f2b632')
        person(.5, -3.1, .02, .5, '#4aa3c8')
    if t >= 2:
        fish = [mat(c, .5, vary=.05) for c in ('#2f8fd0', '#ffffff', '#f7b733', '#ef5d4c')]
        with group(at(-3.1, -2.72, 1.0)):              # 골목을 지키는 나무 물고기 벽
            box(0, .1, -.98, 2.3, .16, 1.6, mat('#fffaf0', .8, vary=.04), .03)
            for i in range(9):
                fx, fz = -.8+(i % 3)*.8, -.5+(i//3)*.42
                ball(fx, -.02, fz, .15, fish[i % 4], 1.6, .4, .8, sub=2)
                box(fx+.26, -.02, fz-.09, .1, .05, .18, fish[i % 4], 0, ry=.0)
        lamp(1.2, -2.9, 0, 1.5)
        lamp(-1.25, -2.9, 0, 1.5)
    if t >= 3:                                         # 어린왕자와 여우 대신 별 조형물, 꼭대기 전망대
        z = top(rows-1)
        for x in (-2.9, 2.9):
            tree(x, 4.1, z, 1.5, int(x)+9)
        white = mat('#fbf6ea', .6, vary=.03)
        box(.14, 3.9, z, 1.7, 1.0, 1.5, mat('#4aa3c8', .7, vary=.06), .03)
        box(.14, 3.4, z+1.5, 2.1, 1.5, .12, white, .02)
        for i in range(8):
            beam((-.86+i*.29, 2.7, z+1.6), (-.86+i*.29, 2.7, z+2.0), .02, white)
        beam((-.9, 2.7, z+2.0), (1.18, 2.7, z+2.0), .03, white)
        star = mat('#ffd34d', .4, vary=0, glow=1.2)
        pts = [(.42*(1 if k % 2 == 0 else .45)*math.sin(k*pi/5), .42*(1 if k % 2 == 0 else .45)*math.cos(k*pi/5)) for k in range(10)]
        with group(at(.14, 3.9, z+2.15) @ Matrix.Rotation(pi/2, 4, 'X')):
            prism(pts, 0, .12, star, .02)
        for i in range(12):
            ball(-3.9+i*.72, y0+1.0+(i % 3)*dy, top(1+i % 3)-.03, .06, mat('#ffe7a6', .4, vary=0, glow=5), sub=2)
        tube([(-4, -2.35, 1.6), (-2, -2.4, 1.3), (0, -2.4, 1.6), (2, -2.4, 1.3), (4, -2.35, 1.6)], .015, mat('#444', .6, vary=0))
        for i in range(17):
            u = i/16
            bush_c = PASTEL[i % 6]
            box(-4+8*u, -2.38, 1.24+.3*abs(math.cos(u*2*pi)), .2, .03, .22, mat(bush_c, .7, vary=0), 0)


# ------------------------------------------------------------------ 10 태종대
def lighthouse(x, y, z, h, body='#f4f1e6', trim='#ffffff', roof='#c94a36', light='#fff2b0', glow=3, band=None):
    b = mat(body, .5, vary=.05)
    cyl(x, y, z, h*.2, h*.06, mat('#d7d2c4', .8, vary=.1), n=32)
    cyl(x, y, z+h*.06, h*.125, h*.66, b, r2=h*.085, n=32)
    if band:
        for k in (0, 1):
            cyl(x, y, z+h*(.22+k*.24), h*(.1185-k*.0145), h*.1, mat(band, .5, vary=.04), r2=h*(.112-k*.0145), n=32)
    cyl(x, y, z+h*.72, h*.135, h*.035, mat(trim, .5, vary=.03), n=32)
    for i in range(16):
        a = i*2*pi/16
        beam((x+h*.125*math.cos(a), y+h*.125*math.sin(a), z+h*.75), (x+h*.125*math.cos(a), y+h*.125*math.sin(a), z+h*.81), h*.006, mat(trim, .5, vary=0))
    tube([(x+h*.125*math.cos(i*pi/8), y+h*.125*math.sin(i*pi/8), z+h*.81) for i in range(16)], h*.007, mat(trim, .5, vary=0), closed=True)
    cyl(x, y, z+h*.75, h*.07, h*.12, mat(light, .2, vary=0, glow=glow), n=20)
    for i in range(8):
        a = i*pi/4
        beam((x+h*.07*math.cos(a), y+h*.07*math.sin(a), z+h*.75), (x+h*.07*math.cos(a), y+h*.07*math.sin(a), z+h*.88), h*.007, mat('#4b5a66', .4, vary=0))
    cyl(x, y, z+h*.87, h*.095, h*.09, mat(roof, .5, vary=.05), r2=h*.012, n=24)
    ball(x, y, z+h*.98, h*.02, mat('#e2ab4c', .3, metal=.8, vary=0), sub=2)
    for k in (0, 1, 2):
        box(x, y-h*.115+k*h*.012, z+h*(.12+k*.2), h*.05, h*.02, h*.07, mat('#315a78', .2, vary=0), .005)


def cliff(outline, z0, layers, seed=1, cols=('#9a8a72', '#83745f', '#b3a182', '#6f6352')):
    """층층이 쌓인 바위벽: 층마다 조금씩 들쭉날쭉하다."""
    rr = random.Random(seed)
    cx = sum(p[0] for p in outline)/len(outline)
    cy = sum(p[1] for p in outline)/len(outline)
    z = z0
    for i, h in enumerate(layers):
        k = 1-.035*i+(0.028 if i % 2 else 0)
        pts = []
        n = len(outline)
        for j in range(n):
            a, b = outline[j], outline[(j+1) % n]
            for u in (0, .25, .5, .75):
                x, y = a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u
                q = k+rr.uniform(-.03, .02)
                X, Y = cx+(x-cx)*q, cy+(y-cy)*q
                X = max(-4.62, min(4.62, X))
                Y = min(4.62, Y)
                pts.append((X, Y))
        prism(pts, z, h, mat(cols[i % len(cols)], .95, vary=.25, scale=2.6, bump=.9, bscale=7), .035)
        z += h
    return z


def taejong(t):
    floor(water('#07477f', '#22a4c4', 1.0, foam=.7, bump=.55))
    out = [(-4.6, 4.6), (-4.6, -.4), (-3.2, -1.3), (-1.9, -.7), (-.8, -1.5), (.6, -.6), (1.7, .5), (2.9, .9), (4.6, 1.9), (4.6, 4.6)]
    z = cliff(out, -.1, [.34, .2, .3, .22, .34, .2, .28, .2], 3)
    inner = [(x*.8-(.35 if x < 0 else -.1), y*.8+.75) for x, y in out]
    prism([(max(-4.5, min(4.5, x)), min(4.5, y)) for x, y in inner], z-.06, .16, mat('#7fae4e', **GRASS), .06)
    z += .1
    lighthouse(-1.0, 1.1, z, 4.6)
    foam_line([(-4.55, -.85), (-3.2, -1.75), (-1.9, -1.15), (-.8, -1.95), (.75, -1.0), (1.9, .05), (3.0, .45), (4.5, 1.4)], .07)
    for i, (x, y, r) in enumerate([(2.6, -1.0, .55), (3.3, -.4, .4), (-3.6, -2.4, .5)]):
        rock(x, y, 0, r, i+3, mat('#75695a', .95, vary=.3, scale=3, bump=1, bscale=6))
        foam_line([(x+r*1.15*math.cos(a), y-.05+r*.95*math.sin(a)) for a in (2.6, 3.6, 4.6, 5.6, 6.6)], .04)
    if t >= 1:
        pine(-3.5, 2.6, z, 2.7, 3)
        pine(2.2, 3.3, z, 2.4, 6)
        pine(3.7, 3.5, z, 2.0, 8)
        bush(.9, 2.2, z, .5, 2, flowers='#ff6f91')
        bush(-2.6, 1.0, z, .4, 3)
        way = [(-4.2, 1.75), (-3.0, 1.35), (-1.9, 1.0), (-1.0, .75), (-.2, .95), (.9, 1.7), (2.2, 2.45), (4.2, 2.9)]
        surface(lambda u, v: (way[min(6, int(u*7))][0]+(way[min(6, int(u*7))+1][0]-way[min(6, int(u*7))][0])*(u*7-min(6, int(u*7))),
                              way[min(6, int(u*7))][1]+(way[min(6, int(u*7))+1][1]-way[min(6, int(u*7))][1])*(u*7-min(6, int(u*7)))+(v-.5)*.38, z+.03), 28, 1, mat('#e2cda2', .9, vary=.12), .03)
    if t >= 2:
        rock(.6, -2.9, 0, .8, 11, mat('#75695a', .95, vary=.3, scale=3, bump=1, bscale=6))
        rock(1.4, -3.3, 0, .5, 12, mat('#8a7d69', .95, vary=.3, scale=3, bump=1, bscale=6))
        foam_line([(-.4, -3.0), (0, -3.75), (.9, -3.95), (1.9, -3.75), (2.1, -3.0), (1.5, -2.4)], .08)
        w = mat('#f7ffff', .6, vary=.03)
        rr = random.Random(8)
        for i in range(46):                           # 바위에 부딪혀 솟는 물보라
            a = rr.uniform(2.6, 6.4)
            d = rr.uniform(.75, 1.15)
            ball(.7+d*math.cos(a), -2.95+d*.8*math.sin(a), rr.uniform(.05, .95), rr.uniform(.04, .13), w, sub=2)
        gull(-2.2, -2.7, 1.6, .85, .4)
        gull(3.0, -2.6, 2.1, .7, 2.6)
    if t >= 3:                                         # 등대에서 바다로 내려가는 나무 계단과 불빛
        wood = mat('#c08650', .8, vary=.2)
        for i in range(17):
            u = i/16
            box(-.2+u*2.0, -.15-u*1.15, z-.05-u*(z-.35), .3, .62, .07, wood, .01, rz=-.5)
        beam((-.1, -.5, z+.45), (1.9, -1.65, .85), .03, wood)
        beam((.1, .15, z+.45), (2.1, -1.0, .85), .03, wood)
        box(2.05, -1.5, .0, 1.0, .9, .36, wood, .03)
        boat(-1.2, -3.9, .08, 1.7, .15)
        beamy = mat('#fff3b8', .5, vary=0, glow=1.2, alpha=.2)
        zz = z+4.6*.81
        for a in (-2.55, -.5):
            v = Vector((math.cos(a), math.sin(a)*.9, -.12))
            b = Vector((-1.0, 1.1, zz))
            q = v.to_track_quat('Z', 'Y').to_euler()
            cyl(b.x, b.y, b.z, .16, 3.5, beamy, r2=.6, n=20, rot=q, cap=False)
        person(2.0, -1.5, .36, .55, '#f2b632')


# ------------------------------------------------------------------ 12 자갈치시장
def gullwing(x, y, z, w, d, h, m):
    """날개를 편 갈매기 모양 지붕: 몸통에서 솟았다가 날개 끝에서 다시 내려온다."""
    def fn(u, v):
        s = abs(u-.5)*2
        Z = h*(math.sin(min(1, s*1.02)*pi*.78)*1.15 + .12)
        back = .35*s*s
        dd = d*(1-.45*s**2.2)
        return (x+(u-.5)*w, y+back*d*.4+(v-.5)*dd, z+Z)
    surface(fn, 30, 4, m, .1)
    ball(x, y-.05, z+.12, .32, m, 1, d*1.75, .85, sub=4)
    ball(x, y-d*.56, z+.34, .27, m, 1, 1.2, .95, sub=3)
    beam((x, y-d*.56-.22, z+.33), (x, y-d*.56-.72, z+.2), .12, mat('#f2a33a', .5, vary=0), r2=.015)
    for s in (-1, 1):
        ball(x+s*.17, y-d*.56-.2, z+.44, .05, mat('#23262b', .3, vary=0), sub=2)


def stall(x, y, z, c, seed=1, s=1.0):
    rr = random.Random(seed)
    with group(at(x, y, z, 0, s)):
        parasol(0, .15, 0, .85, '#ffffff', c, h=1.25)
        box(0, 0, 0, 1.05, .6, .34, mat('#3e87b8', .6, vary=.08), .02)
        box(0, 0, .34, 1.1, .66, .06, mat('#e9f2f2', .3, vary=.05), .01)
        for i in range(9):
            ball(-.4+(i % 5)*.2, -.15+(i//5)*.24, .43, .075, mat(rr.choice(('#b9cbd6', '#8fa9ba', '#ef8d6c', '#d9dfe2')), .25, vary=.1, coat=.5), 2.0, .8, .6, sub=2, rot=(0, 0, .5))
        person(.0, .52, 0, .68, '#ef5d4c' if seed % 2 else '#ffcc4d', hat='#ffffff')


def jagalchi(t):
    floor(water('#0c5b86', '#35b4c0', 1.1, foam=.3))
    quay = mat('#b9b3a6', **STONE)
    box(0, 1.35, -.1, 9.2, 6.5, .42, quay, .05)
    paving(-4.55, 4.55, -1.8, .4, .32, .6, ('#c9c2b3', '#d6cfc0', '#bdb6a7'))
    for i in range(10):
        cyl(-4.1+i*.92, -1.98, .02, .17, .24, mat('#2a2f36', .8, vary=.1), n=12, rot=(pi/2, 0, 0))
    z = .32
    glass = mat('#2f86ac', .1, vary=.18, scale=1.2)
    white = mat('#f7f8f4', .4, vary=.03)
    H = 2.6
    box(0, 2.35, z, 8.2, 3.6, H, glass, .03)
    for k in range(5):
        box(0, 2.35, z+k*H/4-.03, 8.3, 3.7, .07, white, .01)
    for i in range(19):
        box(-4.1+i*8.2/18, .55, z, .05, .08, H, white, 0)
    box(0, .5, z, 8.3, .5, .72, mat('#e8e3d6', .6, vary=.05), .02)
    for i in range(6):
        box(-3.4+i*1.36, .23, z, .95, .06, .58, mat('#ffe6b0', .4, vary=.05, glow=.8), .01)
    box(0, 2.35, z+H, 8.3, 3.7, .12, mat('#d9dfdf', .6, vary=.05), .03)
    for i, x in enumerate((-2.8, 0, 2.8)):             # 세 마리 갈매기
        gullwing(x, 2.3, z+H+.16+(.3 if i == 1 else 0), 2.75, 2.9, .85, white)
    foam_line([(-4.5, -2.15), (-2, -2.1), (0, -2.15), (2.4, -2.1), (4.5, -2.15)], .04)
    boat(-2.6, -3.35, .12, 2.6, .05, hull='#2f6db0', stripe='#f7f8f4', cabin='#fdf7e8', mast=True)
    if t >= 1:
        stall(-3.3, -.9, z, '#ef5d4c', 1)
        stall(-1.3, -.95, z, '#2f8fd0', 2)
        stall(.7, -.9, z, '#f5b731', 3)
    if t >= 2:
        stall(2.7, -.95, z, '#3fae6e', 4)
        boat(1.6, -3.6, .12, 2.4, -.12, hull='#f7f4ea', stripe='#e4572e', mast=True)
        for i in range(8):
            box(3.7+(i % 2)*.42, -1.5+(i//4)*.0, z+(i//2 % 4)*.2, .38, .34, .18, mat(('#f2c230', '#2f8fd0', '#ef5d4c')[i % 3], .5, vary=.06), .02)
        gull(-.4, -2.6, 2.4, .8, .5)
        gull(2.4, -2.2, 3.0, .7, 2.4)
    if t >= 3:
        for i in range(12):                            # 새벽 어시장 전구
            u = i/11
            ball(-4.2+8.4*u, -1.55, z+1.95-.35*math.sin((u*3 % 1)*pi), .09, mat('#ffd98a', .3, vary=0, glow=7), sub=2)
        tube([(-4.2+8.4*u, -1.55, z+2.05-.35*math.sin((u*3 % 1)*pi)) for u in [k/30 for k in range(31)]], .018, mat('#30363d', .6, vary=0), smooth=False)
        for x in (-4.2, -1.4, 1.4, 4.2):
            beam((x, -1.55, z), (x, -1.55, z+2.1), .035, mat('#30363d', .5, vary=0))
        gull(-3.6, -1.6, z+.62, .6, .4, fly=False)
        boat(4.0, -3.9, .1, 1.5, 1.2, hull='#f5b731', stripe='#2b3f5f', cabin=None)
        person(-.3, -1.5, z, .6, '#6aa84b')
        person(1.7, -1.45, z, .6, '#c86aa0')
        gull(.8, 1.2, 6.2, .9, .3)


# ------------------------------------------------------------------ 13 용두산공원 (부산타워)
def yongdu(t):
    grass = mat('#79ab4c', **GRASS)
    floor(grass)
    stone = mat('#cfc6b4', **STONE)
    for i, r in enumerate((3.5, 3.05, 2.6)):            # 언덕과 돌계단
        ball(0, 1.3, -.35+i*.42, r*1.15, mat(('#6d9f45', '#7eb04e', '#8cbb58')[i], **GRASS), 1.05, .82, .34, sub=5, rough=.04, seed=i)
    z = 1.35
    cyl(0, 1.4, z-.4, 1.75, .55, stone, n=40, b=.04)
    steps(0, -2.0, .0, 1.3, 9, .165, .24, mat('#dcd3c1', .9, vary=.12))
    paving(-.75, .75, -4.6, -2.0, .02, .5)
    z += .15
    white = mat('#f8f6ef', .5, vary=.03)
    h = 6.0
    for a in range(8):                                 # 여덟모 받침 기둥
        q = a*pi/4
        beam((1.0*math.cos(q), 1.4+1.0*math.sin(q), z), (.3*math.cos(q), 1.4+.3*math.sin(q), z+1.7), .1, white, r2=.07)
    cyl(0, 1.4, z, .36, h*.78, white, r2=.25, n=24)
    for k in range(9):
        cyl(0, 1.4, z+1.6+k*.38, .30-k*.004, .035, mat('#d6d2c6', .6, vary=0), n=24)
    zt = z+h*.72
    gl = mat('#245f86', .1, vary=.1)
    cyl(0, 1.4, zt-.1, .3, .5, white, r2=.82, n=8)
    cyl(0, 1.4, zt+.4, .84, .12, mat('#2f8fd0', .5, vary=.04), n=8)
    cyl(0, 1.4, zt+.52, .78, .78, gl if t < 3 else mat('#ffd37a', .25, vary=.05, glow=2.2), r2=.98, n=8, smooth=False)
    for k in range(8):
        q = k*pi/4
        beam((.8*math.cos(q), 1.4+.8*math.sin(q), zt+.52), (1.0*math.cos(q), 1.4+1.0*math.sin(q), zt+1.3), .04, white)
    # 다보탑 보개를 본뜬 여덟모 지붕
    red = mat('#c8bfa8', .6, vary=.08)
    cyl(0, 1.4, zt+1.3, 1.16, .12, white, n=8, smooth=False)
    cyl(0, 1.4, zt+1.42, 1.1, .34, red, r2=.36, n=8, smooth=False)
    cyl(0, 1.4, zt+1.76, .27, .14, white, n=8)
    cyl(0, 1.4, zt+1.88, .5, .2, red, r2=.16, n=8, smooth=False)
    for k in range(4):
        ball(0, 1.4, zt+2.16+k*.17, .13-.022*k, mat('#f2b83f', .3, metal=.4, vary=0), 1, 1, .7, sub=2)
    beam((0, 1.4, zt+2.7), (0, 1.4, zt+3.2), .025, mat('#e4572e', .5, vary=0))
    for x, y, h2, s in ((-3.6, 3.2, 2.1, 1), (3.6, 3.0, 2.2, 2), (-3.9, .6, 1.5, 4)):
        tree(x, y, .1, h2, s)
    rr = random.Random(9)
    for i in range(60):                                # 언덕의 들꽃
        a, d = rr.uniform(0, 6.28), rr.uniform(3.2, 4.6)
        px, py = d*math.cos(a), 1.0+d*.82*math.sin(a)
        if clip_xy(px, py, .5) and abs(px) > .9:
            ball(px, py, .1+max(0, 3.6-d)*.3, .06, mat(('#fff6d8', '#ffd34d', '#ff9fbe')[i % 3], .7, vary=0), sub=1)
    if t >= 1:                                         # 이순신 장군 동상
        x, y = -2.55, -1.7
        box(x, y, 0, 1.35, 1.2, .22, stone, .03)
        box(x, y, .22, .9, .8, 1.0, mat('#e4dccb', .7, vary=.08), .03)
        br = mat('#5b6b52', .4, metal=.55, vary=.2)
        cyl(x, y, 1.22, .3, .95, br, r2=.2, n=14)
        ball(x, y, 2.1, .25, br, 1.25, .8, .8, sub=3)
        ball(x, y, 2.42, .16, br, sub=3)
        cyl(x, y, 2.48, .2, .09, br, r2=.13, n=16)
        cyl(x, y, 2.55, .04, .2, br, r2=.01, n=8)
        beam((x+.22, y-.12, 1.95), (x+.26, y-.26, 1.55), .06, br)
        beam((x+.27, y-.27, 2.0), (x+.27, y-.27, 1.2), .03, br)
        tree(3.4, .3, .1, 1.7, 7, flowers='#ffb3c7')
        bush(-1.1, -2.7, .05, .35, 3, flowers='#ffd34d')
        bush(1.1, -2.7, .05, .35, 5, flowers='#ff7f9a')
    if t >= 2:                                         # 꽃시계
        with group(at(2.75, -2.3, .02)):
            cyl(0, 0, 0, 1.25, .16, stone, n=40, b=.03)
            cyl(0, 0, .1, 1.12, .12, mat('#4f9140', **GRASS), n=40)
            for k in range(48):
                a = k*2*pi/48
                ball(.98*math.cos(a), .98*math.sin(a), .25, .085, mat(('#ff6f91', '#ffd34d', '#ffffff')[k % 3], .7, vary=.05), sub=2)
            for k in range(12):
                a = k*pi/6
                ball(.74*math.cos(a), .74*math.sin(a), .25, .1 if k % 3 == 0 else .06, mat('#ef5d4c', .6, vary=0), sub=2)
            for a, L in ((1.25, .72), (2.7, .5)):
                beam((0, 0, .32), (L*math.cos(a), L*math.sin(a), .32), .045, mat('#fdfdf8', .4, vary=0))
            ball(0, 0, .33, .09, mat('#e2ab4c', .3, metal=.8, vary=0), sub=2)
        person(1.2, -3.7, .02, .58, '#4aa3c8')
        person(1.7, -3.9, .02, .45, '#f2b632')
    if t >= 3:
        for a in range(10):
            q = a*pi/5+.3
            lamp(2.1*math.cos(q), 1.4+1.8*math.sin(q), .75, .9)
        for i, c in enumerate(('#ff6f91', '#6fd3ff', '#ffd34d', '#9cf0b8', '#c5a4ff', '#ff9d5c', '#6fd3ff', '#ffd34d')):
            q = i*pi/4
            ball(1.14*math.cos(q), 1.4+1.14*math.sin(q), zt+1.36, .1, mat(c, .3, vary=0, glow=5), sub=2)
        for k in range(12):
            cyl(0, 1.4, z+1.75+k*.27, .33-k*.004, .05, mat(('#6fd3ff', '#ff8fb3', '#ffd34d')[k % 3], .3, vary=0, glow=3), n=24)
        for x in (-1.3, 1.3):
            bush(x, -3.7, .05, .42, int(x*7)+30, flowers='#ff9d5c')


# ------------------------------------------------------------------ 14 임시수도기념관
def imsi(t):
    floor(mat('#8cb158', **GRASS))
    stone = mat('#c8beaa', **STONE)
    brick = mat('#b2553b', .85, vary=.2, scale=9, bump=.4, bscale=30)
    cream = mat('#f3e7cd', .7, vary=.05)
    tile = '#474e58'
    box(0, 1.15, 0, 7.2, 5.0, .4, stone, .05)
    z = .4
    box(0, 1.6, z, 6.2, 3.5, 2.0, brick, .03)
    box(0, 1.6, z+1.95, 6.35, 3.65, .12, cream, .02)
    gl = mat('#ffe2a4' if t >= 3 else '#335f7a', .2, vary=.08, glow=1.6 if t >= 3 else 0)

    def win(x, y, zz, w=.62, h=.85):
        box(x, y, zz, w+.14, .1, h+.14, cream, .015)
        box(x, y-.03, zz+.07, w, .1, h, gl, .005)
        box(x, y-.05, zz+.07, .05, .1, h, cream, 0)
        box(x, y-.05, zz+.07+h*.5, w, .1, .05, cream, 0)
    for x in (-2.5, -1.55, 1.55, 2.5):
        win(x, -.16, z+.5, .66, 1.0)
    hanok_roof(0, 1.6, z+2.1, 6.3, 3.6, .5, tile=tile, ridge='#7d858c', lift=.0, over=.2, under='#6b4a35', gable=.35)
    box(0, 1.9, z+2.35, 4.6, 2.5, 1.65, cream, .03)
    for x in (-1.65, -.55, .55, 1.65):
        win(x, .64, z+2.85, .62, .82)
    for k in range(4):
        win_x = 2.32
        box(win_x, 1.1+k*.55, z+2.9, .06, .34, .7, gl, .005)
    hanok_roof(0, 1.9, z+4.05, 4.7, 2.6, 1.0, tile=tile, ridge='#7d858c', lift=.02, over=.26, under='#6b4a35')
    # 현관
    box(0, -.75, z, 2.0, 1.2, .14, stone, .02)
    for x in (-.8, .8):
        box(x, -1.18, z+.14, .24, .24, 1.15, brick, .02)
    box(0, -.75, z+1.29, 2.2, 1.35, .16, cream, .03)
    hanok_roof(0, -.75, z+1.45, 1.95, 1.1, .45, tile=tile, ridge='#7d858c', lift=.0, over=.2, under='#6b4a35')
    box(0, -.15, z+.14, .85, .12, 1.05, mat('#5e3522', .6, vary=.15), .02)
    steps(0, -1.95, 0, 1.4, 3, .13, .22, stone)
    paving(-.7, .7, -4.6, -1.95, .02, .46)
    beam((3.9, -1.6, 0), (3.9, -1.6, 3.0), .035, mat('#e9ecec', .4, vary=0))      # 태극기
    fl = lambda u, v: (3.9+1.15*u, -1.6+.09*math.sin(u*6), 2.2+.75*v)
    surface(fl, 12, 2, mat('#ffffff', .7, vary=0), .02)
    ball(4.47, -1.67, 2.62, .17, mat('#d8363c', .6, vary=0), 1, .3, .6, sub=3)
    ball(4.47, -1.67, 2.52, .17, mat('#2355a0', .6, vary=0), 1, .3, .6, sub=3)
    if t >= 1:
        pine(-4.0, 3.0, .0, 3.0, 4)
        pine(4.0, 3.2, .0, 2.7, 7)
        pine(-3.9, -.6, .0, 1.9, 9)
    if t >= 2:
        for s in (-1, 1):
            for k in range(4):
                bush(s*1.15, -4.2+k*.72, .02, .3, k+5, flowers=('#ff7f9a', '#ffd34d', '#ffffff')[k % 3])
        rock(-3.0, -2.6, 0, .45, 4)
        rock(-2.5, -2.9, 0, .3, 6)
        bush(-3.3, -3.1, 0, .45, 3, flowers='#ff9fbe')
        box(2.7, -3.0, .0, 1.3, .4, .3, mat('#a76b42', .7, vary=.15), .03)
        person(2.45, -2.95, .3, .6, '#4aa3c8')
        person(2.95, -2.95, .3, .48, '#f2b632')
    if t >= 3:                                          # 피란 시절 이야기를 보여 주는 뜰 전시: 안내판과 옛 전화기, 전등
        for i, x in enumerate((-3.6, -2.5)):
            box(x, -1.75, 0, .85, .1, 1.25, mat('#2f4f63', .6, vary=.05), .02)
            box(x, -1.81, .38, .7, .05, .72, mat('#f6e8c4', .6, vary=.1, scale=6), .01)
        for x, y in ((-1.2, -1.9), (1.2, -1.9), (-1.2, -4.3), (1.2, -4.3), (3.2, -1.0), (-3.2, -.9)):
            lamp(x, y, 0, 1.25)
        tree(4.0, .6, 0, 1.6, 7, flowers='#ffb3c7')


# ------------------------------------------------------------------ 19 부산항
def gantry(x, y, z, s=1.0, c='#1f6fc0', boom=1.0):
    m = mat(c, .45, vary=.06, coat=.3)
    w = mat('#f7f8f4', .5, vary=.03)
    with group(at(x, y, z, 0, s)):
        for a in (-.7, .7):
            for b in (-.55, .95):
                beam((a, b, 0), (a*.92, b, 3.1), .085, m, n=4)
                box(a, b, 0, .32, .3, .16, mat('#2a2f36', .6, vary=0), .03)
            beam((a*.95, -.55, 1.3), (a*.95, .95, 1.3), .06, m, n=4)
            beam((a*.95, -.55, 1.3), (a*.93, .95, 3.0), .05, m, n=4)
            beam((a*.9, -3.3*boom, 3.15), (a*.9, 1.7, 3.15), .085, m, n=4)
            beam((a*.5, .2, 4.35), (a*.9, -2.5*boom, 3.2), .025, w)
            beam((a*.5, .2, 4.35), (a*.9, 1.6, 3.2), .025, w)
            beam((a*.9, -.55, 3.1), (a*.5, .2, 4.4), .06, m, n=4)
            beam((a*.9, .95, 3.1), (a*.5, .2, 4.4), .05, m, n=4)
        for k in range(7):
            yy = -3.25*boom+k*(1.7+3.25*boom)/6
            beam((-.63, yy, 3.15), (.63, yy, 3.15), .04, m, n=4)
        beam((-.7, -.55, 1.3), (.7, -.55, 1.3), .06, m, n=4)
        beam((-.7, -.55, 3.1), (.7, -.55, 3.1), .07, m, n=4)
        beam((-.45, .2, 4.38), (.45, .2, 4.38), .06, m, n=4)
        box(0, 1.1, 3.2, .9, .8, .5, w, .04)
        box(0, -1.7*boom, 2.72, .42, .42, .34, w, .03)
        for a in (-.3, .3):
            beam((a, -1.7*boom, 2.75), (a, -1.7*boom, 1.75), .015, mat('#30363d', .5, vary=0))


CONT = ('#e4572e', '#1f6fc0', '#f2b632', '#2f9e6e', '#f4f4ee', '#c23b4a', '#3aa7c9')


def ship(x, y, z, L, rz, layers, seed=1, hull='#1d3f73'):
    rr = random.Random(seed)
    with group(at(x, y, z, rz)):
        B = 1.55

        def side(u, v):
            k = u*2-1
            w = B/2*(1-max(0, (k-.55)/.45)**2.2)
            a = (v-.5)*2
            return (k*L/2+.35*max(0, k-.5)*(1-abs(a))*0, w*(1 if a > 0 else -1)*min(1, abs(a)*3), .95+.22*max(0, (k-.6)/.4)**2 - 1.1*(1-min(1, abs(a)*1.5))*0-(0 if abs(a) > .34 else 1.05))
        pts = []
        for k in range(17):
            q = -1+2*k/16
            pts.append((q*L/2, B/2*(1-max(0, (q-.6)/.4)**2.2)))
        ol = pts+[(a, -b) for a, b in reversed(pts)][1:]
        prism(ol, -.1, .3, mat('#c23b2e', .6, vary=.05), .01)
        prism(ol, .2, .7, mat(hull, .5, vary=.06, coat=.3), .03)
        prism([(a*.985, b*.94) for a, b in ol], .88, .06, mat('#8a5b45', .8, vary=.1), 0)
        tube([(a, b, .95) for a, b in ol], .035, mat('#f7f8f4', .5, vary=0), closed=True, smooth=False)
        n = int((L-2.0)/.98)
        for i in range(n):
            for j in range(3):
                for k in range(rr.randint(max(1, layers-1), layers)):
                    container(L/2-1.25-i*.98, -.46+j*.46, .95+k*.45, .92, rr.choice(CONT))
        box(-L/2+.55, 0, .95, .7, 1.4, 1.75, mat('#f7f8f4', .5, vary=.03), .04)
        for k in range(3):
            box(-L/2+.55, 0, 1.2+k*.48, .74, 1.44, .17, mat('#234b6b', .15, vary=0), .01)
        cyl(-L/2+.35, 0, 2.7, .18, .5, mat('#e4572e', .5, vary=0), n=14)
        beam((-L/2+.7, 0, 2.7), (-L/2+.7, 0, 3.3), .025, mat('#f7f8f4', .5, vary=0))


def harbor(t):
    floor(water('#073f74', '#1a8cb5', 1.0, foam=.25))
    quay = mat('#a9a79f', **STONE)
    box(0, 2.35, -.1, 9.25, 4.55, .5, quay, .05)
    z = .4
    ym = mat('#f2c230', .7, vary=.05)
    box(0, .32, z, 9.0, .1, .012, ym, 0)
    box(0, 1.9, z, 9.0, .06, .012, mat('#f7f8f4', .7, vary=0), 0)
    foam_line([(-4.5, -.05), (-1.5, .0), (1.5, -.05), (4.5, 0)], .035)
    gantry(-1.6, .95, z, 1.22, '#1f6fc0', 1.0)
    rr = random.Random(4)
    for i in range(8):
        for k in range(1+(i % 3 > 0)):
            container(-3.95+i*1.12, 3.75, z+k*.45, 1.02, CONT[(i*2+k) % 7])
    ship(-.2, -2.3, .02, 7.6, .0, 1 if t < 2 else (2 if t == 2 else 3), 6)
    if t >= 1:
        gantry(2.2, .95, z, 1.22, '#e4572e', 1.0)
        boat(3.6, -4.0, .1, 1.3, 2.9, hull='#e4572e', stripe='#f7f8f4')
    if t >= 2:
        for i in range(8):
            for j in range(2):
                for k in range(rr.randint(2, 4)):
                    container(-3.95+i*1.12, 3.25+j*.5+.25, z+k*.45, 1.02, rr.choice(CONT))
        box(3.95, 1.3, z, .5, .9, .42, mat('#f2b632', .5, vary=0), .05)
        container(3.95, 1.95, z+.12, .9, '#2f9e6e', pi/2)
    if t >= 3:
        gantry(4.0, .95, z, 1.1, '#1f6fc0', .75) if False else None
        gantry(-4.05, 1.1, z, 1.05, '#f2b632', .8)
        for x in (-3.0, .3, 3.4):
            lamp(x, 2.6, z, 2.6, glow=8)
        boat(-3.6, -4.15, .1, 1.3, .2, hull='#f2b632', stripe='#1d3f73')
        gull(.9, -3.4, 2.6, .8, .4)
        gull(-1.4, -3.9, 1.9, .7, 2.7)
        for i in range(5):
            ball(-3.4-.12*i, -2.3, 3.3+i*.32, .16+.05*i, mat('#fbfbf6', .9, vary=.03, alpha=.75), sub=2)


# ------------------------------------------------------------------ 22 범어사 (조계문)
def pagoda(x, y, z, s=1.0, n=3):
    m = mat('#cbc3b2', **STONE)
    with group(at(x, y, z, 0, s)):
        box(0, 0, 0, 1.5, 1.5, .2, m, .03)
        box(0, 0, .2, 1.1, 1.1, .45, m, .03)
        box(0, 0, .65, 1.35, 1.35, .13, m, .03)
        zz = .78
        for i in range(n):
            w = .85-.17*i
            h = .55-.15*i if i else .55
            box(0, 0, zz, w, w, h, m, .02)
            zz += h
            for k in range(3):
                box(0, 0, zz+k*.05, w+.16+.12*k, w+.16+.12*k, .055, m, .01)
            zz += .15
            cyl(0, 0, zz, (w+.55)*.66, .16, m, r2=w*.42, n=4, rot=(0, 0, pi/4), smooth=False)
            zz += .14
        for k in range(3):
            ball(0, 0, zz+.08+k*.12, .09-.015*k, m, 1, 1, .7, sub=2)


def lantern(x, y, z, s=1.0, lit=True):
    m = mat('#c4bba8', **STONE)
    with group(at(x, y, z, 0, s)):
        cyl(0, 0, 0, .3, .14, m, n=8, smooth=False)
        cyl(0, 0, .14, .1, .55, m, n=8)
        cyl(0, 0, .69, .18, .12, m, r2=.28, n=8, smooth=False)
        box(0, 0, .81, .3, .3, .32, m, .02)
        g = mat('#ffd98a', .4, vary=0, glow=5 if lit else .4)
        box(0, 0, .87, .16, .33, .2, g, 0)
        box(0, 0, .87, .33, .16, .2, g, 0)
        cyl(0, 0, 1.13, .36, .2, m, r2=.1, n=8, smooth=False)
        ball(0, 0, 1.38, .07, m, sub=2)


def beomeo(t):
    floor(mat('#8fae5b', **GRASS))
    stone = mat('#c6bca8', **STONE)
    for i, (y, h) in enumerate(((4.0, 1.5), (3.0, .9), (2.0, .45))):       # 금정산 자락
        for k in range(5):
            x = -4+k*2+(i % 2)*.6
            if clip_xy(x, y, .7):
                ball(max(-3.7, min(3.7, x)), min(3.55, y), 0, 1.0, mat(('#4c7f3d', '#5d9447', '#76a854')[i], **GRASS), 1.3, 1, h, sub=4, rough=.16, seed=i*7+k)
    box(0, .35, 0, 8.3, 2.5, .34, stone, .05)
    steps(0, -1.9, 0, 3.6, 3, .11, .33, mat('#d8cfbc', .9, vary=.12))
    paving(-1.5, 1.5, -4.6, -1.9, .02, .5)
    z = .34
    pil = mat('#b7ab96', .95, vary=.25, scale=4, bump=.9, bscale=9)
    red = mat('#a03a28', .6, vary=.1)
    for i in range(4):                                  # 나란한 돌기둥 넷 위에 짧은 나무 기둥
        x = -2.85+i*1.9
        cyl(x, .1, z, .4, 1.75, pil, r2=.33, n=20, b=.04)
        cyl(x, .1, z+1.75, .23, .7, red, n=16)
    teal = mat('#2c8478', .6, vary=.1)
    gold = mat('#e9b44c', .5, vary=.05)
    zz = z+2.3
    box(0, .1, zz, 6.5, .34, .26, teal, .02)
    box(0, .1, zz+.26, 6.8, .5, .12, red, .02)
    for i in range(16):                                 # 단청 공포
        x = -3.15+i*.42
        for k in range(3):
            box(x, .1, zz+.38+k*.13, .1, .55+.36*k, .11, (teal, gold, red)[k], .01)
        ball(x, .1-.64, zz+.62, .06, mat('#fff3d9', .6, vary=0), sub=1)
    box(0, -.2, zz-.62, 1.5, .1, .55, mat('#1d2b2a', .5, vary=0), .02)
    box(0, -.26, zz-.54, 1.25, .06, .39, mat('#f3e4bd', .6, vary=0, glow=.2), .01)
    # 맞배지붕: 앞뒤로만 내려오는 큰 지붕
    tile = mat('#4a545e', .7, vary=.2, scale=4, bump=.4)
    dark = mat('#39424b', .75, vary=.25)
    ridge = mat('#dfe3e0', .7, vary=.06)
    zr, w2, d2, hr = zz+.76, 4.0, 1.45, 1.3

    def rf(s):
        def fn(u, v):
            return (-w2+2*w2*u, .1-s*d2*(1-v), zr+hr*v**1.25+.12*abs(2*u-1)**3)
        return fn
    for s in (1, -1):
        surface(rf(s), 24, 8, tile, .09)
        for i in range(37):
            u = i/36
            tube([tuple(Vector(rf(s)(u, v/6))+Vector((0, 0, .055))) for v in range(7)], .042, dark, smooth=False, res=1)
    tube([(-w2-.1, .1, zr+hr+.3), (-w2*.5, .1, zr+hr+.14), (w2*.5, .1, zr+hr+.14), (w2+.1, .1, zr+hr+.3)], .12, ridge)
    for s in (1, -1):                                    # 양옆 풍판
        bm = bmesh.new()
        q = [bm.verts.new((s*(w2-.12), .1-d2*.78, zr+.1)), bm.verts.new((s*(w2-.12), .1+d2*.78, zr+.1)), bm.verts.new((s*(w2-.12), .1, zr+hr*.98))]
        bm.faces.new(q)
        from_bm(bm, red)
        for e in (1, -1):
            tube([tuple(Vector(rf(e)(0 if s < 0 else 1, v/6))+Vector((0, 0, .1))) for v in range(7)], .07, ridge)
    if t >= 1:
        for x, y, h, s in ((-3.9, 2.7, 2.9, 2), (3.9, 2.8, 2.7, 5), (-3.9, -1.7, 1.9, 8), (3.7, -1.5, 1.7, 11)):
            pine(x, y, .05, h, s)
    if t >= 2:                                           # 등나무 꽃과 돌등
        lantern(-1.95, -2.7, 0, 1.0, t >= 3)
        lantern(1.95, -2.7, 0, 1.0, t >= 3)
        for x in (-3.3, 3.3):
            wood = mat('#8a5a3c', .85, vary=.2)
            for a in (-.55, .55):
                for b in (-.35, .35):
                    beam((x+a, -3.4+b, 0), (x+a, -3.4+b, 1.15), .05, wood)
            bush(x, -3.4, 1.05, .72, 4, '#5c9a48')
            rr = random.Random(int(x*3))
            for k in range(16):
                a = rr.uniform(0, 6.28)
                px, py = x+.68*math.cos(a), -3.4+.5*math.sin(a)
                for j in range(4):
                    ball(px, py, 1.15-j*.13, .085-.014*j, mat('#b48be0' if (j+k) % 2 else '#d3b6f2', .7, vary=.05), sub=2)
    if t >= 3:                                           # 삼층석탑과 등불
        pagoda(2.95, -1.2, .0, .74) if False else pagoda(-3.0, -1.0, .1, .85)
        for i in range(9):
            x = -1.6+i*.4
            c = ('#ff6f91', '#ffd34d', '#6fd3ff', '#9cf0b8', '#ff9d5c')[i % 5]
            ball(x, -1.75, 1.95-.14*math.sin(i*pi/8)*2, .13, mat(c, .5, vary=0, glow=1.6), 1, 1, .85, sub=2)
        beam((-1.75, -1.75, 0), (-1.75, -1.75, 2.15), .03, mat('#6d4325', .7, vary=0))
        beam((1.75, -1.75, 0), (1.75, -1.75, 2.15), .03, mat('#6d4325', .7, vary=0))
        tube([(-1.75, -1.75, 2.13), (0, -1.75, 1.83), (1.75, -1.75, 2.13)], .015, mat('#444', .6, vary=0))
        person(.5, -3.2, .02, .55, '#8d8f94')


# ------------------------------------------------------------------ 25 동래읍성
def fort_wall(pts, z, h, th, m, cap, crenel=True):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1-x0, y1-y0)
        a = math.atan2(y1-y0, x1-x0)
        with group(at((x0+x1)/2, (y0+y1)/2, z, a)):
            box(0, 0, 0, L+.1, th, h, m, .04)
            nr = max(2, int(h/.32))
            for r in range(nr):
                nx = max(2, int(L/.42))
                for i in range(nx):
                    x = -L/2+(i+.5+(r % 2)*.4)*L/nx
                    if abs(x) < L/2:
                        for s in (-1, 1):
                            box(x, s*th/2, r*h/nr+.02, L/nx*.9, .06, h/nr*.88, mat(('#b9ad97', '#c9bfa9', '#a89c86')[(i*3+r) % 3], .95, vary=.18, bump=.4), .02)
            if crenel:
                n = max(1, round(L/.62))
                for i in range(n):
                    box(-L/2+(i+.5)*L/n, -th*.32, h, L/n*.72, th*.3, .3, cap, .03)


def banner(x, y, z, h, c, s=1.0):
    beam((x, y, z), (x, y, z+h), .03, mat('#6d4325', .7, vary=0))
    fl = lambda u, v: (x+.62*s*u, y+.06*math.sin(u*5+v), z+h-.95*s+.9*s*v-.05*u)
    surface(fl, 8, 4, mat(c, .75, vary=.05), .02)
    ball(x, y, z+h+.04, .05, mat('#e2ab4c', .3, metal=.8, vary=0), sub=2)


def dongnae(t):
    floor(mat('#8db459', **GRASS))
    ball(0, 3.0, -.5, 3.6, mat('#76a24b', **GRASS), 1.15, .5, .55, sub=5, rough=.06, seed=2)
    stone = mat('#bcb19b', **STONE)
    cap = mat('#d9d0bd', **STONE)
    z = 0
    fort_wall([(-4.5, .9), (-1.75, .1)], z, 1.35, .75, stone, cap)
    fort_wall([(1.75, .1), (4.5, .9)], z, 1.35, .75, stone, cap)
    box(0, .1, 0, 3.6, 1.7, 1.6, stone, .05)            # 홍예문
    for r in range(5):
        for i in range(9):
            x = -1.6+i*.4+(r % 2)*.1
            if abs(x) < .78 and r < 4:
                continue
            box(x, -.76, r*.32+.02, .36, .06, .28, mat(('#b9ad97', '#c9bfa9', '#a89c86')[(i*3+r) % 3], .95, vary=.18, bump=.4), .02)
    dark = mat('#3a2a20', .8, vary=.1)
    arch = [(-.56, 0)]+[(.56*-math.cos(a), .72+.56*math.sin(a)) for a in [pi*k/14 for k in range(15)]]+[(.56, 0)]
    with group(Matrix.Translation((0, -.74, 0)) @ Matrix.Rotation(pi/2, 4, 'X')):
        prism([(x, y) for x, y in arch], 0, .08, dark, 0)
    for k in range(11):
        a = pi*k/10
        box(.68*-math.cos(a), -.8, .72+.68*math.sin(a)-.12, .24, .1, .24, cap, .02, ry=0)
    for s in (-1, 1):
        box(s*.28, -.86, .02, .5, .05, 1.1, mat('#8e4a2c', .6, vary=.15), .01)
        for a in range(3):
            for b in range(4):
                ball(s*.28-.16+a*.16, -.9, .2+b*.25, .035, mat('#e2ab4c', .3, metal=.8, vary=0), sub=1)
    box(0, .1, 1.6, 3.7, 1.8, .14, cap, .03)
    for i in range(6):
        box(-1.55+i*.62, -.72, 1.74, .42, .2, .3, cap, .03)
    # 문루
    red = mat('#9c3a28', .6, vary=.1)
    for i in range(4):
        for s in (-.5, .62):
            cyl(-1.2+i*.8, s, 1.74, .08, .95, red, n=12)
    box(0, .06, 1.78, 2.6, 1.3, .08, mat('#a76b42', .7, vary=.15), .01)
    box(0, .06, 2.55, 2.7, 1.4, .16, mat('#2c8478', .6, vary=.08), .02)
    hanok_roof(0, .06, 2.85, 2.7, 1.45, 1.0, over=.5, lift=.26)
    steps(0, -1.35, 0, .01, 1, .01, .01, cap)
    paving(-.75, .75, -4.6, -.9, .02, .46)
    tree(-3.8, 3.1, .2, 1.9, 3)
    tree(3.6, 3.2, .2, 2.0, 5)
    if t >= 1:
        cols = ('#e4572e', '#1f6fc0', '#f2b632', '#2f9e6e', '#f4f4ee')
        for i, x in enumerate((-4.1, -3.2, -2.35, 2.2, 3.1, 4.0)):
            y = .1+abs(abs(x)-1.75)*.29
            banner(x, y, 1.35, 1.75, cols[i % 5], .95)
    if t >= 2:                                           # 뒤편 언덕의 장대
        with group(at(-1.9, 3.3, 1.15, 0, .8)):
            box(0, 0, 0, 2.6, 1.9, .4, stone, .04)
            for i in range(4):
                for s in (-.6, .6):
                    cyl(-.95+i*.63, s, .4, .07, .85, red, n=10)
            box(0, 0, 1.2, 2.15, 1.45, .12, mat('#2c8478', .6, vary=.08), .02)
            hanok_roof(0, 0, 1.4, 2.1, 1.4, .8, over=.4, lift=.2)
        pine(3.0, -1.8, 0, 2.1, 4)
        pine(-3.6, -1.7, 0, 1.9, 7)
        for x in (-1.15, 1.15):
            bush(x, -2.0, 0, .36, 5, flowers='#ff7f9a')
    if t >= 3:                                           # 축제: 북과 등, 옛 옷차림의 사람들
        with group(at(-2.4, -3.2, 0)):
            wood = mat('#8e4a2c', .6, vary=.1)
            for s in (-.62, .62):
                beam((s, 0, 0), (s, 0, 1.5), .06, wood)
            beam((-.8, 0, 1.5), (.8, 0, 1.5), .07, wood)
            cyl(0, .28, .8, .52, .5, mat('#c23b2e', .5, vary=.05), n=28, rot=(pi/2, 0, 0))
            cyl(0, -.2, .8, .46, .05, mat('#f3e4c4', .7, vary=.05), n=28, rot=(pi/2, 0, 0))
            ball(0, -.26, .8, .16, mat('#1f6fc0', .5, vary=0), 1, .2, 1, sub=2)
        person(-1.55, -3.5, 0, .72, '#1f6fc0', hat='#23262b')
        person(1.7, -3.1, 0, .72, '#f4f4ee', hat='#23262b')
        person(2.4, -3.5, 0, .72, '#ef5d4c', hat='#23262b')
        person(3.1, -3.0, 0, .5, '#f2b632')
        for i in range(9):
            u = i/8
            ball(-1.7+3.4*u, -1.15, 1.75-.35*math.sin(u*pi), .12, mat(('#ff6f91', '#ffd34d', '#6fd3ff')[i % 3], .5, vary=0, glow=2.4), 1, 1, 1.25, sub=2)
        for x in (-1.0, 1.0):
            lamp(x, -3.9, 0, 1.2)


# ------------------------------------------------------------------ 28 해동용궁사
def yonggung(t):
    floor(water('#06508a', '#24a9c6', 1.0, foam=.8, bump=.5))
    out = [(-4.6, 4.6), (-4.6, -.9), (-3.4, -1.6), (-2.2, -1.1), (-1.0, -1.3), (.4, -.6), (2.2, -.7), (3.2, .1), (4.6, .3), (4.6, 4.6)]
    z = cliff(out, -.1, [.4, .26, .36, .3], 9, ('#8f8474', '#a4977f', '#776c5d', '#b2a58b'))
    foam_line([(-4.5, -1.35), (-3.4, -2.05), (-2.2, -1.55), (-1.0, -1.75), (.5, -1.05), (2.3, -1.15), (3.4, -.35), (4.5, -.1)], .08)
    fl = mat('#d8cdb8', **STONE)
    prism([(-4.2, 4.4), (-4.2, .1), (-2.5, -.2), (.3, .2), (3.0, .6), (4.3, 1.1), (4.3, 4.4)], z-.05, .16, fl, .04)
    z += .1
    hanok(.2, 2.9, z, 4.2, 1.9, 1.15, bays=5, roof=1.3, wall='#e9d9a8', post='#b13a24', door='#d9a441', tile='#3f5a56', lift=.24)
    hanok(-3.2, 1.7, z, 1.7, 1.5, .85, bays=2, roof=.85, wall='#e9d9a8', post='#b13a24', door='#d9a441', tile='#3f5a56', base=.2)
    gold = mat('#f0b93c', .28, metal=.75, vary=.08)
    # 바닷가 돌난간
    rail = mat('#e6ddcb', .85, vary=.1)
    pts = [(-4.1, .15), (-2.5, -.12), (-1.0, .02), (.3, .28), (1.6, .45), (3.0, .68), (4.2, 1.1)]
    for a, b in zip(pts, pts[1:]):
        for k in range(3):
            u = k/3
            cyl(a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u, z, .06, .46, rail, n=8)
        beam((*a, z+.4), (*b, z+.4), .045, rail)
    for i, (x, y, r) in enumerate([(-3.6, -2.7, .6), (1.6, -1.6, .55), (3.9, -1.0, .6), (.2, -1.8, .4)]):
        rock(x, y, 0, r, i+5, mat('#75695a', .95, vary=.3, scale=3, bump=1, bscale=6))
        foam_line([(x+r*1.15*math.cos(a), y-.05+r*.95*math.sin(a)) for a in (2.6, 3.6, 4.6, 5.6, 6.6)], .045)
    if t >= 1:                                            # 용문석교: 바다 위 돌다리
        def arc(u):
            return (-.6+3.9*u, -3.2+2.1*u+.0, .55+.85*math.sin(u*pi)+.75*u)
        n = 18
        for i in range(n):
            u = (i+.5)/n
            x, y, zz = arc(u)
            box(x, y, zz-.22, .32, 1.0, .24, rail, .02, rz=.49)
            if i % 3 == 0:
                for s in (-.44, .44):
                    cyl(x-s*.47, y+s*.88, zz, .055, .42, rail, n=8)
        for s in (-.44, .44):
            tube([(arc(u)[0]-s*.47, arc(u)[1]+s*.88, arc(u)[2]+.4) for u in [k/8 for k in range(9)]], .045, rail)
        for u in (.12, .5, .84):
            x, y, zz = arc(u)
            box(x, y, -.1, .5, 1.0, zz, stone_ := mat('#b5a992', **STONE), .05, rz=.49)
        box(-1.35, -3.75, -.1, 1.7, 1.4, .72, mat('#9b8d78', **STONE), .1, rz=.3)
        rock(-2.1, -3.9, 0, .6, 8)
    if t >= 2:                                            # 해돋이 바위와 소나무, 돌등
        rock(3.4, -2.9, 0, 1.0, 21, mat('#8a7d69', .95, vary=.3, scale=3, bump=1, bscale=6), .8)
        ball(3.4, -2.95, 1.2, .3, gold, .9, .8, 1.1, sub=3)
        ball(3.4, -2.95, 1.62, .17, gold, sub=3)
        foam_line([(2.2, -2.7), (2.4, -3.8), (3.5, -4.15), (4.5, -3.6)], .07)
        pine(-4.0, 3.5, z, 2.3, 4)
        pine(3.4, 3.7, z, 2.1, 7)
        lantern(-1.6, .75, z, .85, True)
        lantern(1.9, 1.2, z, .85, True)
        gull(-2.4, -3.0, 2.2, .75, .4)
    if t >= 3:                                            # 해수관음상
        w = mat('#fbfaf3', .5, vary=.03)
        x, y = 3.35, 2.2
        box(x, y, z, 1.3, 1.1, .5, fl, .05)
        for k in range(10):
            a = k*pi/5
            ball(x+.48*math.cos(a), y+.48*math.sin(a), z+.6, .22, mat('#f3b9c7', .6, vary=.05), .7, .7, 1, sub=2)
        cyl(x, y, z+.6, .5, 1.5, w, r2=.34, n=24)                       # 치맛자락
        for k in range(9):
            a = pi+k*pi/8
            beam((x+.49*math.cos(a), y+.46*math.sin(a), z+.62), (x+.3*math.cos(a), y+.28*math.sin(a), z+2.2), .045, w)
        ball(x, y, z+2.2, .42, w, 1.15, .8, 1.0, sub=4)                  # 어깨
        for s in (-1, 1):
            tube([(x+s*.42, y-.05, z+2.35), (x+s*.55, y-.22, z+1.9), (x+s*.12, y-.42, z+2.02)], .13, w)
            tube([(x+s*.5, y-.2, z+1.95), (x+s*.58, y-.18, z+1.4), (x+s*.52, y-.1, z+1.0)], .08, w)
        cyl(x, y, z+2.5, .13, .2, w, n=12)
        ball(x, y-.02, z+2.86, .25, mat('#f6efe2', .5, vary=.02), .92, .92, 1.1, sub=4)
        ball(x, y+.07, z+2.95, .29, w, 1.05, 1, 1.05, sub=4)             # 머리쓰개
        ball(x, y, z+3.25, .13, gold, 1.2, 1, .8, sub=3)
        with group(Matrix.Translation((x, y+.34, z+2.85)) @ Matrix.Rotation(pi/2, 4, 'X')):
            cyl(0, 0, 0, .47, .05, gold, n=40)
            cyl(0, 0, .01, .37, .06, mat('#ffe9a8', .4, vary=.03, glow=1), n=40)
        for i in range(8):
            ball(-3.6+i*.72, .12, z+.95-.12*math.sin(i*pi/7), .12, mat(('#ff6f91', '#ffd34d', '#6fd3ff', '#9cf0b8')[i % 4], .5, vary=0, glow=2), 1, 1, .85, sub=2)
        gull(1.0, -3.6, 2.8, .8, 2.5)


# ------------------------------------------------------------------ 32 광안대교
def gwangan(t):
    night = t >= 3
    floor(water('#0b2f6b' if night else '#075c94', '#2a7fc0' if night else '#2fbccb', 1.0, foam=.25, bump=.4))
    # 뒤쪽 황령산과 바닷가 아파트
    st = mat('#f5f4ee' if not night else '#a9b8d8', .45, vary=.03)
    cab = mat('#ffffff' if not night else '#ffe9b0', .4, vary=0, glow=2.4 if night else 0)
    A = -.12
    y0 = .6
    L = 9.3
    dz = 1.35
    with group(at(0, y0, 0, 0)):
        for k, h in ((0, dz), (1, dz-.52)):               # 두 층 도로
            box(0, 0, h, L, 1.15, .13, st, .02)
            box(0, 0, h+.13, L, 1.0, .015, mat('#5b626c', .85, vary=.08), 0)
        for s in (-.56, .56):
            for i in range(34):
                x = -L/2+(i+.5)*L/34
                b = .5*L/34*(1 if i % 2 else -1)
                beam((x-b, s, dz-.42), (x+b, s, dz), .03, st, n=4)
            beam((-L/2, s, dz+.32), (L/2, s, dz+.32), .02, st)
        tw = 5.1
        for x in (-2.35, 2.35):                            # 주탑
            for s in (-.68, .68):
                box(x, s, -.2, .34, .26, tw, st, .03)
                box(x, s, -.2, .75, .6, .6, mat('#c9c5b8', .8, vary=.1), .05)
            for zz in (dz+1.15, tw-.55):
                box(x, 0, zz, .26, 1.5, .28, st, .03)
            for s in (-1, 1):
                beam((x, -.68, dz+1.3), (x, .68, tw-.5), .04, st) if s > 0 else beam((x, .68, dz+1.3), (x, -.68, tw-.5), .04, st)
        top = tw-.25

        def cable(x):
            if abs(x) <= 2.35:
                return dz+.45+(top-dz-.45)*(x/2.35)**2
            u = (abs(x)-2.35)/(L/2-2.35)
            return top+(dz+.25-top)*(u**.8)
        for s in (-.68, .68):
            tube([(-L/2+L*i/48, s, cable(-L/2+L*i/48)) for i in range(49)], .055, cab, smooth=False)
            for i in range(1, 36):
                x = -L/2+L*i/36
                if abs(abs(x)-2.35) > .1:
                    beam((x, s, dz+.1), (x, s, cable(x)), .014, st, n=5)
        rr = random.Random(3)
        for i in range(8):
            c = rr.choice(('#ef5d4c', '#f2c230', '#ffffff', '#2f8fd0'))
            box(-4.1+i*1.15, -.28 if i % 2 else .25, dz+.145, .42, .2, .16, mat(c, .35, vary=0, coat=.4), .04)
    for x in (-2.35, 2.35):
        foam_line([(x-.6, y0-1.15), (x, y0-1.3), (x+.6, y0-1.15)], .04)
    boat(-1.4, -2.6, .1, 1.7, .25, sail='#ffffff')
    # 광안리 백사장 한 귀퉁이
    prism([(4.6, -4.7), (4.6, -2.2), (3.6, -2.7), (2.3, -3.9), (1.7, -4.7)], -.1, .16, mat('#f0d59b', **SAND), .05)
    foam_line([(4.55, -1.95), (3.45, -2.5), (2.1, -3.8), (1.45, -4.6)], .06)
    if t >= 1:
        boat(1.0, -2.0, .1, 1.45, -.2, sail='#ff8f5c', hull='#ffffff', stripe='#e4572e')
        boat(-3.4, -3.6, .1, 1.35, .35, sail='#ffd34d', stripe='#1f6fc0')
        parasol(3.9, -3.5, .06, .6)
        parasol(3.0, -4.1, .06, .55, c2='#2f8fd0')
        gull(-.2, -3.6, 1.8, .75, .4)
    if t >= 2:
        cols = ('#ff5d8f', '#ffb14d', '#ffe45c', '#6fe39b', '#58c8ff', '#b48bff')
        for i in range(40):                                # 난간을 따라 흐르는 무지개 불빛
            x = -L/2+(i+.5)*L/40
            ball(x, y0-.6, dz-.02, .07, mat(cols[(i//2) % 6], .3, vary=0, glow=4 if night else 2.4), sub=2)
            if night or i % 2:
                ball(x, y0-.68, cable(x), .055, mat(cols[(i//3) % 6], .3, vary=0, glow=4), sub=2)
        for i in range(20):                                # 물에 어린 불빛
            x = -4.3+i*.45
            ball(x, y0-1.35-(i % 3)*.25, .015, .1, mat(cols[(i//1) % 6], .3, vary=0, glow=1.4, alpha=.65), 1.7, .5, .12, sub=2)
        for x, y, h, w in ((-4.0, 3.9, 2.2, .8), (-3.0, 4.0, 2.9, .75), (-2.0, 4.0, 1.9, .8), (3.2, 4.0, 2.4, .8), (4.05, 3.9, 3.1, .75)):
            tower(x, y, -.1, w, .7, h, '#e8edf0' if not night else '#5f78a8', nx=3, nz=int(h*3.2), ny=2, lit=.3 if not night else .7, seed=int(x*9)+90, b=.03)
        prism([(-4.6, 4.6), (-4.6, 3.3), (-1.2, 3.5), (-1.0, 4.6)], -.1, .2, mat('#9aa58c', **STONE), .04)
        prism([(4.6, 4.6), (4.6, 3.3), (2.5, 3.5), (2.3, 4.6)], -.1, .2, mat('#9aa58c', **STONE), .04)
    if t >= 3:                                             # 부산불꽃축제
        rr = random.Random(12)
        for cx, cy, cz, R, c in ((-.9, 2.2, 5.7, 1.35, '#ffc63d'), (1.6, 2.2, 5.9, 1.25, '#ff4d86'), (-3.0, 2.3, 4.9, .95, '#3db8ff'), (3.7, 2.3, 4.9, .9, '#5dff96')):
            m = mat(c, .4, vary=0, glow=5)
            m2 = mat('#fff7d8', .4, vary=0, glow=6)
            for k in range(46):
                v = Vector((rr.gauss(0, 1), rr.gauss(0, .5), rr.gauss(0, 1))).normalized()
                a = Vector((cx, cy, cz))+v*R*.28
                b = Vector((cx, cy, cz))+v*R*rr.uniform(.82, 1.02)
                b.z -= R*.08
                beam(a, b, .016, m, n=5, r2=.045)
                ball(b.x, b.y, b.z, .075, m2 if k % 3 == 0 else m, sub=2)


# ------------------------------------------------------------------ 35 해운대해수욕장
def glass_tower(x, y, z, r, h, twist=.5, c='#4f9fc6', seed=1, sail=.35):
    """마린시티의 휘어진 유리 탑."""
    g = mat(c, .12, vary=.14, scale=1.2, coat=.3)
    w = mat('#f4f7f6', .4, vary=.03)
    n = int(h/.2)

    def fn(u, v):
        a = u*2*pi
        k = 1-.42*max(0, v-.55)**1.4/.45**1.4*sail*2
        R = r*(1+.12*math.cos(2*a))*k
        b = twist*v
        lean = sail*r*.7*v**2
        return (x+R*math.cos(a+b)+lean, y+R*.72*math.sin(a+b), z+h*v*(1-.1*sail*math.cos(a)*v))
    surface(fn, 28, 20, g)
    for i in range(1, n):
        v = i/n
        tube([fn(k/22, v) for k in range(22)], .02, w, closed=True, smooth=False, res=1)
    L = mat('#ffe1a0', .4, vary=0, glow=2.4)
    rr = random.Random(seed)
    for i in range(int(h*9)):
        p = fn(rr.uniform(.5, 1), (rr.randint(0, n-1)+.5)/n)
        ball(*p, .045, L, 1.3, 1, .9, sub=1)
    c0 = [fn(k/28, 1) for k in range(28)]
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in c0])
    from_bm(bm, w)


def haeundae(t):
    floor(water('#0878ae', '#4fd6d6', 1.0, foam=.5, bump=.45))
    sand = mat('#f3d9a2', **SAND)
    wet = mat('#d9b87c', .6, vary=.1, scale=6)
    line = [(-4.6, -1.7), (-3.0, -2.35), (-1.2, -2.15), (.6, -1.35), (2.4, -.75), (4.6, -.55)]
    prism(line+[(4.6, 4.6), (-4.6, 4.6)], -.1, .13, wet, .03)
    prism([(x, y+.42) for x, y in line]+[(4.6, 4.6), (-4.6, 4.6)], .0, .13, sand, .06)
    foam_line([(x*.99, y-.22) for x, y in line], .09)
    foam_line([(x*.98, y-1.0-.1*math.sin(x)) for x, y in line], .05)
    z = .13
    # 동백섬 해송 숲
    ball(3.7, 3.7, -.1, 1.1, mat('#5d9447', **GRASS), 1.15, .9, .8, sub=4, rough=.15, seed=3)
    pine(3.4, 3.5, .6, 1.9, 3)
    pine(4.1, 3.2, .4, 1.6, 6)
    rr = random.Random(5)
    cols = ('#ef5d4c', '#2f8fd0', '#f5b731', '#3fae6e')
    spots_ = [(-3.6, -.6), (-2.3, -.75), (-1.0, -.55), (.4, .1), (1.8, .5), (3.2, .75)]
    if t >= 1:
        spots_ += [(-3.1, .8), (-1.7, .75), (-.3, 1.2), (1.2, 1.6), (2.7, 1.9)]
    if t >= 2:
        spots_ += [(-3.8, 2.1), (-2.4, 2.1), (-1.0, 2.4)]
    for i, (x, y) in enumerate(spots_):                    # 줄 맞춘 파라솔
        parasol(x, y, z, .62, '#ffffff', cols[i % 4] if t >= 1 else '#ef5d4c', h=1.05)
        if i % 2 == 0:
            box(x+.52, y-.35, z, .32, .72, .05, mat(cols[(i+1) % 4], .8, vary=.1), .01, rz=.2)
    # 튜브 탄 아이
    for x, y, c in (((-2.6, -3.5, '#ef5d4c'), (1.4, -2.6, '#f5b731')) if t else ((1.4, -2.6, '#f5b731'),)):
        tube([(x+.3*math.cos(a*pi/8), y+.3*math.sin(a*pi/8), .12) for a in range(16)], .11, mat(c, .4, vary=0, coat=.4), closed=True)
        person(x, y, -.1, .5, '#f2c39b')
    if t >= 1:
        gull(-.6, -3.0, 1.7, .85, .4)
        gull(2.8, -2.9, 2.2, .75, 2.6)
        gull(-4.0, .2, z+.2, .5, .5, fly=False)
        ball(-.2, -.7, z+.17, .19, mat('#ffffff', .4, vary=0), sub=3)
        person(-.65, -.55, z, .52, '#4aa3c8')
        person(.15, -.95, z, .52, '#ff7f9a')
    if t >= 2:                                             # 모래축제: 모래성
        sm = mat('#e3bd7a', **SAND)
        with group(at(2.4, -.0, z, 0, .92) if False else at(.95, 3.0, z, 0, 1.05)):
            box(0, 0, 0, 2.3, 1.7, .5, sm, .06)
            for x, y, h in ((-.9, -.6, 1.0), (.9, -.6, 1.0), (-.9, .6, 1.25), (.9, .6, 1.25), (0, .1, 1.75)):
                cyl(x, y, .4, .3, h, sm, r2=.25, n=18)
                cyl(x, y, .4+h, .34, .4, sm, r2=.03, n=18)
                for k in range(3):
                    ball(x, y-.27, .65+k*.32, .06, mat('#8b6737', .9, vary=0), sub=1)
            box(0, -.88, .02, .5, .1, .42, mat('#8b6737', .9, vary=0), .03)
            beam((0, .1, 2.5), (0, .1, 3.0), .02, mat('#6d4325', .7, vary=0))
            surface(lambda u, v: (.45*u, .1, 2.75+.22*v*(1-u)), 4, 2, mat('#ef5d4c', .7, vary=0), .02)
        boat(-3.5, -4.0, .1, 1.4, .2, sail='#ffffff')
    if t >= 3:                                             # 마린시티 유리 탑
        glass_tower(-3.3, 3.85, .1, .72, 5.2, .5, '#3f93c2', 2, .5)
        glass_tower(-1.75, 4.05, .1, .62, 6.1, -.35, '#58b2cf', 5, .4)
        glass_tower(-4.15, 3.1, .1, .42, 3.6, .3, '#6fbfd6', 7, .3)
        palm(-.75, 3.55, z, 1.8, 3)
        palm(4.2, 1.6, z, 1.7, 5)
        boat(3.4, -3.6, .1, 1.9, 2.95, stripe='#1f6fc0')


SPOTS = {'eulsuk': (eulsuk, 1), 'gamcheon': (gamcheon, 0), 'taejong': (taejong, 1), 'jagalchi': (jagalchi, 1), 'yongdu': (yongdu, 0),
         'imsi': (imsi, 0), 'harbor': (harbor, 1), 'beomeo': (beomeo, 0), 'dongnae': (dongnae, 0), 'yonggung': (yonggung, 1),
         'gwangan': (gwangan, 1), 'haeundae': (haeundae, 1)}
