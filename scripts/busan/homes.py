"""부산편의 땅 그림(생활권 다섯 곳 × 네 단계)과 네 모서리.

단계 이름은 게임 공통(땅 · 한옥 · 아파트 · 신도시)이고, 생활권마다 터와 이웃 풍경이 다르다.
0 서부산(강가 갈대) 1 원도심(산복도로) 2 서면·북항(항구 도심) 3 동래(온천과 돌담) 4 해운대·기장(모래밭)
"""
from spots import *

GROUND = {0: '#93ab5c', 1: '#c9b595', 2: '#c9c4b8', 3: '#8cab5a', 4: '#efd6a0'}


def ground(g, t):
    if g == 4:
        floor(mat(GROUND[4], **SAND))
    elif g in (0, 3):
        floor(mat(GROUND[g], **GRASS))
    else:
        floor(mat(GROUND[g], **STONE))
    if g == 0:                                   # 낙동강 물길
        prism([(-4.75, -2.6), (-2.2, -3.0), (.4, -2.75), (2.6, -3.3), (4.75, -3.0), (4.75, -4.2), (4.2, -4.85), (-4.2, -4.85), (-4.75, -4.2)], -.02, .05, water('#2a7f95', '#7fcfc0', 1.2, bump=.2), 0)
        foam_line([(-4.5, -2.55), (-2.2, -2.95), (.4, -2.7), (2.6, -3.25), (4.5, -2.95)], .03, .04)
        reeds(-3.4, -2.5, 1.0, 26, 3, .85)
        reeds(3.8, -2.7, .8, 20, 5, .8)
    if g == 1:                                   # 산복도로 축대와 뒤쪽 색색의 집
        wall = mat('#b3a68f', .95, vary=.25, scale=4, bump=.7, bscale=10)
        box(0, 3.75, 0, 8.9, 1.55, .9, wall, .04)
        rr = random.Random(11+t)
        x = -4.2
        while x < 3.9:
            w = rr.uniform(.95, 1.25)
            if x+w > 4.35:
                break
            cube_house(x+w/2, 3.75, .9, w*.94, .95, rr.uniform(.7, .95), PASTEL[int((x+5)*2.3) % 10], rr)
            x += w+.05
    if g == 2:                                   # 북항 안벽
        prism([(-4.75, -3.3), (4.75, -3.3), (4.75, -4.2), (4.2, -4.85), (-4.2, -4.85), (-4.75, -4.2)], -.02, .05, water('#0c5b86', '#35b4c0', 1.2, bump=.3), 0)
        for i in range(9):
            cyl(-4.1+i*1.02, -3.3, 0, .12, .16, mat('#2a2f36', .8, vary=.1), n=10, rot=(pi/2, 0, 0))
        paving(-4.6, 4.6, -3.2, 4.6, .02, .82, ('#cfc8ba', '#c2bbad', '#d9d3c6'))
    if g == 3:
        for x in (-4.3, 4.3):
            box(x, 1.4, 0, .4, 5.8, .5, mat('#b9ad97', **STONE), .06)
        box(0, 4.35, 0, 9.0, .4, .5, mat('#b9ad97', **STONE), .06)
    if g == 4:
        prism([(-4.75, -3.1), (-2.4, -3.5), (0, -3.1), (2.4, -3.45), (4.75, -3.0), (4.75, -4.2), (4.2, -4.85), (-4.2, -4.85), (-4.75, -4.2)], -.02, .05, water('#0878ae', '#4fd6d6', 1.2, foam=.4, bump=.4), 0)
        foam_line([(-4.5, -3.0), (-2.4, -3.42), (0, -3.02), (2.4, -3.37), (4.5, -2.95)], .06, .05)


def props(g, t):
    """생활권마다 앞마당에 놓이는 것."""
    if g == 0:
        swan(-1.0, -3.7, .03, .55, .2)
        bush(3.7, .2, 0, .5, 3)
        if t >= 1:
            boat(1.7, -3.95, .08, 1.4, .1, cabin=None, hull='#c08650', stripe='#7a4c2c')
        if t >= 2:
            tree(-3.9, 3.4, 0, 2.0, 2)
    if g == 1:
        lamp(-3.9, -2.5, 0, 1.4)
        for i in range(3):
            bush(2.9+i*.55, -3.9, 0, .28, i+20, flowers='#ff7f9a')
        if t >= 1:
            person(3.3, -2.7, 0, .55, '#f2b632')
    if g == 2:
        container(3.4, -2.55, .03, 1.1, '#e4572e')
        if t >= 1:
            container(3.4, -2.55, .48, 1.1, '#1f6fc0')
            boat(-2.2, -4.05, .08, 1.6, .05, hull='#2f6db0', stripe='#f7f8f4')
        gull(-3.6, -3.1, .5, .5, .5, fly=False)
    if g == 3:
        pine(-3.4, 3.2, 0, 2.2, 5)
        st = mat('#b7ab96', **STONE)                # 김이 오르는 온천 발담그기
        cyl(3.0, -2.9, 0, .95, .28, st, n=22, b=.05)
        cyl(3.0, -2.9, .2, .76, .1, water('#3f9fb0', '#a8ebe0', 2.0, bump=.1), n=22)
        for i in range(4 if t else 3):
            ball(2.8+i*.14, -2.9+.1*i, .55+i*.3, .13+.035*i, mat('#ffffff', .9, vary=0, alpha=.5), sub=2)
        lantern(-3.5, -3.1, 0, .85, t > 0)
    if g == 4:
        parasol(-3.3, -2.1, 0, .72, '#ffffff', ('#ef5d4c', '#2f8fd0', '#f5b731', '#3fae6e')[t])
        if t >= 1:
            palm(3.8, -1.8, 0, 1.9, 4)
        if t >= 2:
            boat(1.8, -4.1, .08, 1.5, .1, sail='#ffffff')
        gull(.2, -3.9, 1.3, .55, .5)


def lot(g):
    """빈 땅: 말뚝과 줄, 팻말."""
    plot = {0: '#d3bb85', 1: '#dcc7a0', 2: '#ddd6c6', 3: '#d3bb85', 4: '#f8e6ba'}[g]
    prism(rounded(6.6, 4.6, .3, 5, 0, .35), 0, .06, mat(plot, **SAND), .02)
    wood = mat('#b0703e', .8, vary=.2)
    cap = mat('#fbf6ea', .7, vary=0)
    c = [(-3.2, -1.8), (3.2, -1.8), (3.2, 2.5), (-3.2, 2.5)]
    for x, y in c:
        cyl(x, y, 0, .13, .95, wood, n=10)
        cyl(x, y, .95, .15, .1, cap, n=10)
    rope = mat(('#4f9140', '#e4572e', '#1f6fc0', '#8e3b27', '#1d9fb4')[g], .7, vary=0)
    for a, b in zip(c, c[1:]+c[:1]):
        tube([(*a, .78), ((a[0]+b[0])/2, (a[1]+b[1])/2, .6), (*b, .78)], .045, rope)
    cyl(0, 1.0, 0, .07, 1.3, wood, n=8)
    box(0, .93, .85, 1.9, .1, .85, mat('#fbf6ea', .7, vary=.05), .04)
    box(0, .87, .95, 1.6, .04, .65, mat(('#7fae4e', '#f58a93', '#58b4e0', '#c98a5a', '#ffd166')[g], .7, vary=.04), .02)
    # 팻말 속 작은 집
    prism_ = [(-.28, 1.02), (.28, 1.02), (.28, 1.25), (0, 1.5), (-.28, 1.25)]
    with group(Matrix.Translation((0, .84, 0)) @ Matrix.Rotation(pi/2, 4, 'X')):
        prism(prism_, 0, .03, mat('#fbf6ea', .7, vary=0), 0)


def slab(x, y, z, w, d, h, c, accent, nx, nz, seed=1, lit=.22):
    """복도와 발코니가 보이는 바닷가 아파트."""
    tower(x, y, z, w, d, h, c, '#3a7aa0', nx, nz, 3, lit, roof='#f7f4ea', frame=.17, seed=seed, balcony='#fbf6ea')
    m = mat(accent, .6, vary=.05)
    box(x-w/2+.02, y-d/2-.02, z, .22, .26, h, m, .01)
    box(x+w/2-.02, y-d/2-.02, z, .22, .26, h, m, .01)
    box(x, y-d/2-.02, z+h-.05, w+.1, .24, .24, m, .02)
    box(x+w*.22, y+.1, z+h+.08, w*.3, d*.5, .5, mat('#f0e9da', .7, vary=.06), .03)
    for k in (-.3, -.12):
        cyl(x+w*k, y+.15, z+h+.08, .2, .42, mat('#2c79c4', .4, vary=.05), n=14, b=.02)
    box(x, y-d/2-.3, z, w*.26, .55, .62, mat('#fbf6ea', .7, vary=.04), .02)
    box(x, y-d/2-.58, z+.05, w*.17, .05, .48, mat('#234b6b', .2, vary=0), 0)


def home(g):
    def build(t):
        ground(g, t)
        if t == 0:
            lot(g)
        if t == 1:
            y = .55
            tile = ('#4c5661', '#4c5661', '#46525e', '#4a4f57', '#3f5a66')[g]
            hanok(.1, y, 0, 5.2, 2.7, 1.35, bays=4, roof=1.5, tile=tile, door='#f0cf8c')
            steps(.1, y-2.15, 0, 1.3, 2, .13, .24, mat('#cfc6b4', **STONE))
            jar = mat('#7a4630', .5, vary=.15, coat=.3)
            for i in range(4):
                ball(-3.55+(i % 2)*.42, .2+(i//2)*.45, .22, .24, jar, 1, 1, 1.05, sub=3)
                cyl(-3.55+(i % 2)*.42, .2+(i//2)*.45, .42, .17, .06, jar, n=14)
            if g != 1:
                pine(3.9 if g != 3 else 3.6, 3.3, 0, 2.3, 8)
        if t == 2:
            c, a = (('#f3efe2', '#4aa66a'), ('#f8d9b8', '#e4572e'), ('#eef2f3', '#1f6fc0'), ('#f0e2c6', '#a8452f'), ('#fbfaf4', '#1d9fb4'))[g]
            if g == 1:                          # 산비탈을 따라 계단처럼 낮아지는 아파트
                slab(-1.9, 1.4, 0, 2.7, 1.9, 5.0, c, a, 3, 8, 3)
                slab(1.25, 1.1, 0, 2.6, 1.9, 3.6, '#bfe3ea', '#1f6fc0', 3, 6, 5)
            else:
                slab(-.2, 1.2, 0, 5.4, 2.0, 5.2, c, a, 6, 8, 3+g)
            box(0, -2.0, .0, 8.6, 1.0, .03, mat('#5d646c', .9, vary=.08), 0) if g in (2, 1) else None
            car(-1.6, -2.0, .03, '#ef5d4c' if g != 1 else '#2f8fd0')
            for i in range(4):
                bush(-3.0+i*1.9, -.55, 0, .32, i+g*4, flowers=('#ffd34d', '#ff7f9a', None, '#ffffff')[i])
        if t == 3:
            if g == 0:                          # 물가의 새 도시
                tower(-1.9, 1.7, 0, 1.8, 1.7, 6.6, '#dfe9e6', '#2f8f96', 4, 16, 4, .16, frame=.08, seed=2)
                tower(.6, 2.2, 0, 1.7, 1.6, 8.0, '#eef3f0', '#3aa39c', 4, 19, 4, .16, frame=.08, seed=4)
                tower(2.6, 1.4, 0, 1.4, 1.4, 5.2, '#dfe9e6', '#2f8f96', 3, 12, 3, .16, frame=.08, seed=6)
                for x, y, h in ((-1.9, 1.7, 6.7), (.6, 2.2, 8.1), (2.6, 1.4, 5.3)):
                    bush(x, y, h, .55, 2)
                    bush(x-.4, y-.3, h, .35, 5, flowers='#ffd34d')
            if g == 1:                          # 항구가 내려다보이는 층층 신도시
                tower(-2.1, 1.3, 0, 1.9, 1.7, 5.6, '#fbf3df', '#2f7fa8', 4, 13, 4, .22, frame=.1, seed=2)
                tower(.2, 1.7, 0, 1.8, 1.7, 7.8, '#f6b98f', '#2f7fa8', 4, 18, 4, .22, frame=.1, seed=3)
                tower(2.4, 1.1, 0, 1.8, 1.6, 4.4, '#bfe3ea', '#2f7fa8', 4, 10, 4, .22, frame=.1, seed=5)
                box(-.95, 1.3, 3.6, 1.0, .7, .35, mat('#e4572e', .5, vary=.05), .03)
                box(1.35, 1.3, 2.9, .9, .7, .35, mat('#f2b632', .5, vary=.05), .03)
                cyl(.2, 1.7, 7.9, .75, .1, mat('#2f8f6e', .6, vary=.05), n=30)
                tube([(.2+.55*math.cos(k*pi/12), 1.7+.55*math.sin(k*pi/12), 8.02) for k in range(24)], .03, mat('#ffffff', .6, vary=0), closed=True)
            if g == 2:                          # 북항 국제금융센터를 닮은 높은 유리 탑
                bifc(-.3, 1.7, 0, 1.25, 8.8)
                tower(-2.7, 1.3, 0, 1.6, 1.5, 5.0, '#dbe6ee', '#1f6fa8', 4, 12, 4, .25, frame=.08, seed=2)
                tower(2.3, 1.4, 0, 1.6, 1.5, 6.0, '#e8eef2', '#2c86b8', 4, 14, 4, .25, frame=.08, seed=6)
            if g == 3:                          # 옛 고을 돌담 안의 뜰 넓은 새 도시
                tower(-1.9, 1.7, .25, 1.8, 1.6, 6.2, '#ead9bd', '#4a7f96', 4, 14, 4, .3, frame=.13, seed=2)
                tower(1.0, 2.0, .25, 1.9, 1.7, 7.6, '#f0e4cc', '#4a7f96', 4, 17, 4, .3, frame=.13, seed=4)
                box(-.4, 1.6, 0, 7.0, 3.6, .28, mat('#c6bca8', **STONE), .05)
                for x, y, zz, w in ((-1.9, 1.7, 6.55, 1.9), (1.0, 2.0, 7.95, 2.0)):
                    hanok_roof(x, y, zz, w, 1.7, .75, over=.25, lift=.16)
                hanok(-.4, -.9, 0, 2.4, 1.0, .75, bays=3, roof=.7, base=.15)
            if g == 4:                          # 마린시티의 휘어진 유리 탑
                glass_tower(-2.0, 1.7, 0, 1.05, 7.0, .45, '#3f93c2', 3, .55)
                glass_tower(.5, 2.0, 0, 1.0, 8.6, -.3, '#58b2cf', 5, .45)
                glass_tower(2.6, 1.3, 0, .8, 5.4, .3, '#6fbfd6', 7, .4)
                box(.2, .5, 0, 6.4, 1.1, .7, mat('#f7f8f4', .5, vary=.04), .05)
                box(.2, -.08, .12, 6.0, .06, .42, mat('#ffe6b0', .3, vary=.05, glow=1), .01)
            for i in range(5):
                (palm(-3.6+i*1.8, -1.5+.15*(i % 2), 0, 1.35, i+2) if g in (2, 4) else tree(-3.6+i*1.8, -1.4+.15*(i % 2), 0, 1.15, i+g))
        props(g, t)
    return build


def car(x, y, z, c, s=1.0, rz=0.0):
    with group(at(x, y, z, rz, s)):
        m = mat(c, .3, vary=.03, coat=.5)
        box(0, 0, .12, 1.15, .52, .24, m, .07)
        box(-.05, 0, .34, .66, .46, .22, mat('#234b6b', .12, vary=0), .07)
        box(-.05, 0, .53, .52, .42, .05, m, .02)
        for a in (-.36, .36):
            for b in (-.24, .24):
                cyl(a, b+.04, .13, .13, .08, mat('#23262b', .7, vary=0), n=14, rot=(pi/2, 0, 0))
        for b in (-.16, .16):
            ball(.57, b, .25, .05, mat('#fff3b8', .3, vary=0, glow=2), sub=1)


def bifc(x, y, z, r, h):
    """사선으로 접힌 면이 번갈아 도는 파란 유리 탑."""
    g = [mat(c, .1, vary=.1, coat=.3) for c in ('#1f6fa8', '#3f97c8', '#69b6dc', '#2a80b6')]
    w = mat('#eaf3f7', .4, vary=0)
    n = 9
    for k in range(n):
        z0, z1 = z+h*k/n, z+h*(k+1)/n
        r0, r1 = r*(1-.22*k/n), r*(1-.22*(k+1)/n)
        a0, a1 = (0 if k % 2 == 0 else pi/8), (pi/8 if k % 2 == 0 else 0)
        A = [(x+r0*math.cos(a0+i*pi/4), y+r0*.85*math.sin(a0+i*pi/4), z0) for i in range(8)]
        B = [(x+r1*math.cos(a1+i*pi/4), y+r1*.85*math.sin(a1+i*pi/4), z1) for i in range(8)]
        for i in range(8):
            j = (i+1) % 8
            tri = ((A[i], A[j], B[i]), (A[j], B[j], B[i])) if k % 2 == 0 else ((A[i], B[j], B[i]), (A[i], A[j], B[j]))
            for q, t3 in enumerate(tri):
                bm = bmesh.new()
                bm.faces.new([bm.verts.new(p) for p in t3])
                from_bm(bm, g[(i+k+q*2) % 4])
        tube(A, .025, w, closed=True, smooth=False, res=1)
    cyl(x, y, z+h, r*.78, .12, w, n=8, smooth=False)
    beam((x, y, z+h), (x, y, z+h+1.0), .04, w)
    ball(x, y, z+h+1.0, .07, mat('#ff5d4c', .3, vary=0, glow=4), sub=2)
    rr = random.Random(4)
    L = mat('#ffe1a0', .4, vary=0, glow=2.4)
    for _ in range(26):
        a, v = rr.uniform(pi, 2*pi), rr.random()
        rr_ = r*(1-.22*v)*.99
        ball(x+rr_*math.cos(a), y+rr_*.85*math.sin(a), z+h*v, .045, L, 1.4, 1, .8, sub=1)


# ------------------------------------------------------------------ 네 모서리
def start(t):
    """부산시청: 높은 본관과 둥근 의사당, 시민광장."""
    floor(mat('#cfc8b8', **STONE))
    paving(-4.6, 4.6, -4.6, 4.6, .01, .84, ('#d6cfc0', '#c8c0b0', '#e2dccf'))
    prism(rounded(9.0, 2.6, .5, 6, 0, 3.2), 0, .06, mat('#7fa851', **GRASS), .02)
    w = '#ece7da'
    box(0, 2.0, 0, 7.4, 2.4, 1.5, mat(w, .6, vary=.06), .04)
    for i in range(14):
        box(-3.45+i*.53, .78, .15, .36, .06, 1.15, mat('#2f7fa8', .12, vary=.1), .01)
    # 칸 그림의 위쪽 여백 안에 꼭대기까지 들어오게 실제보다 낮춘다
    tower(-.6, 2.2, 1.5, 2.5, 1.9, 3.35, w, '#2f7fa8', 6, 9, 5, .12, frame=.1, seed=3)
    tower(1.35, 2.3, 1.5, 1.4, 1.7, 2.6, w, '#3f97b8', 3, 7, 4, .12, frame=.1, seed=5)
    box(-.6, 1.18, 1.5, .5, .2, 3.6, mat('#1f6fc0', .4, vary=.06), .02)
    box(-.6, 2.2, 4.95, 1.5, 1.1, .32, mat('#ffffff', .6, vary=.04), .04)
    cyl(2.75, 1.0, 0, 1.25, 1.35, mat(w, .6, vary=.05), n=36, b=.04)
    ball(2.75, 1.0, 1.35, 1.15, mat('#3f97b8', .18, vary=.12, coat=.3), 1, 1, .55, sub=4)
    for k in range(12):
        a = pi+k*pi/11
        box(2.75+1.24*math.cos(a), 1.0+1.24*math.sin(a), .25, .16, .16, .85, mat('#2f7fa8', .12, vary=.1), .01, rz=a)
    # 갈매기 분수
    cyl(0, -2.5, 0, 1.55, .24, mat('#f0ebde', .7, vary=.08), n=40, b=.05)
    cyl(0, -2.5, .14, 1.35, .12, water('#1a8cb5', '#6fdfe0', 1.6, bump=.3), n=40)
    for k in range(10):
        a = k*pi/5
        tube([(1.0*math.cos(a), -2.5+1.0*math.sin(a), .25), (.6*math.cos(a), -2.5+.6*math.sin(a), 1.0), (.15*math.cos(a), -2.5+.15*math.sin(a), .5)], .035, mat('#e9fbff', .3, vary=0))
    gull(0, -2.5, 1.5, 1.25, .5)
    for i, (x, c) in enumerate(((-3.9, '#ffffff'), (-3.3, '#1f6fc0'), (-2.7, '#f2b632'))):
        beam((x, -.6, 0), (x, -.6, 2.4), .03, mat('#e9ecec', .4, vary=0))
        surface(lambda u, v, x=x: (x+.5*u, -.6+.05*math.sin(u*6), 1.9+.42*v), 8, 2, mat(c, .7, vary=0), .02)
    for x, y, s in ((-4.0, 3.5, 2), (3.9, 3.6, 5), (-3.6, -3.4, 7), (3.6, -3.4, 4)):
        tree(x, y, .02, 1.6, s, flowers='#ffb3c7' if y < 0 else None)
    person(-1.9, -3.7, .02, .62, '#ef5d4c')
    person(2.1, -3.7, .02, .62, '#4aa3c8')


def island(t):
    """오륙도: 나란히 솟은 바위섬과 끝섬의 흰 등대."""
    floor(water('#054a83', '#22a4c4', 1.0, foam=.8, bump=.55))
    rk = ('#8d8069', '#786c58', '#a09276', '#6a5f4e')
    data = [(-3.3, 2.6, 1.0, .9, 5), (-1.55, 1.7, 1.15, 1.5, 6), (.35, 1.0, 1.2, 2.0, 7), (2.2, .1, 1.05, 1.6, 8), (3.5, 1.6, .7, .8, 9), (-.9, -1.9, 1.35, 1.0, 10)]
    for x, y, r, h, s in data:
        rr = random.Random(s)
        ol = [(x+r*1.12*math.cos(a*pi/5)*rr.uniform(.82, 1.12), y+r*.95*math.sin(a*pi/5)*rr.uniform(.82, 1.1)) for a in range(10)]
        z = -.1
        n = max(3, int(h/.24))
        for i in range(n):
            k = 1-.62*(i/n)**1.5+rr.uniform(-.03, .03)
            prism([(x+(p-x)*k*rr.uniform(.95, 1.05), y+(q-y)*k*rr.uniform(.95, 1.05)) for p, q in ol], z, h/n+.04, mat(rk[(i+s) % 4], .95, vary=.28, scale=3, bump=1, bscale=7), .05)
            z += h/n
        for i in range(3):
            bush(x+rr.uniform(-.3, .3)*r, y+rr.uniform(-.25, .25)*r, z-.05, .22*r+.08, s*3+i, '#4c7f3d')
        foam_line([(x+r*1.22*math.cos(a), y-.04+r*1.02*math.sin(a)) for a in [pi*(1.0+k*.11) for k in range(10)]], .06)
        if s == 10:
            box(x, y, z-.05, 1.1, .9, .16, mat('#e4dccb', .8, vary=.08), .03)
            lighthouse(x, y, z+.1, 3.6, roof='#f4f1e6')
    gull(-3.0, -1.2, 2.3, .85, .4)
    gull(1.6, -2.6, 1.9, .95, 2.4)
    gull(3.1, -1.6, 2.7, .7, 1.2)
    boat(2.6, -3.5, .1, 2.0, .2, hull='#ffffff', stripe='#e4572e')


def festival(t):
    """부산국제영화제: 영화의전당의 떠 있는 큰 지붕과 붉은 길."""
    floor(mat('#c9c4bb', **STONE))
    paving(-4.6, 4.6, -4.6, 4.6, .01, .84, ('#cfc9be', '#c1bab0', '#dad5cb'))
    dark = mat('#26394f', .5, vary=.06)
    # 더블콘
    cyl(1.9, 1.6, 0, 1.35, 1.4, mat('#8ea1b1', .35, metal=.3, vary=.1), r2=.62, n=32)
    cyl(1.9, 1.6, 1.4, .62, 1.5, mat('#8ea1b1', .35, metal=.3, vary=.1), r2=1.1, n=32)
    for k in range(18):
        a = k*pi/9
        beam((1.9+1.36*math.cos(a), 1.6+1.36*math.sin(a), 0), (1.9+.63*math.cos(a), 1.6+.63*math.sin(a), 1.4), .025, mat('#e8eef2', .4, vary=0))
        beam((1.9+.63*math.cos(a), 1.6+.63*math.sin(a), 1.4), (1.9+1.11*math.cos(a), 1.6+1.11*math.sin(a), 2.9), .025, mat('#e8eef2', .4, vary=0))
    tower(-2.5, 2.9, 0, 3.4, 2.2, 2.2, '#dfe5ea', '#2f6f96', 5, 4, 3, .4, frame=.1, seed=3)
    # 큰 지붕: 물결치는 빛의 천장. 앞이 들려 아랫면의 빛띠가 보인다
    zc = 2.95                                           # 뒤쪽 처마까지 칸 그림 안에 들어오는 높이

    def roof(u, v, dz=0.0):
        X = -4.55+9.1*u
        Y = -1.35+4.45*v
        Z = zc+.42*math.sin(u*pi*1.35+.5)+.55*(1-v)+dz
        return (X, Y, Z)
    surface(lambda u, v: roof(u, v, .3), 26, 12, mat('#eef3f6', .35, vary=.05, coat=.2), .06)
    surface(lambda u, v: roof(u, v, 0), 26, 12, dark, .05)
    cols = ('#ff4d86', '#ff8a3d', '#ffd23f', '#3ddc97', '#35b6ff', '#8d6bff')
    for i in range(6):                                  # 앞턱과 윗면에 흐르는 LED 띠
        for j in range(26):
            u0, u1 = j/26, (j+1)/26
            c = mat(cols[(i+j//4) % 6], .4, vary=0, glow=3)
            y0 = .05+i*.16
            f = lambda u, k: y0+.045*math.sin(u*11+i)+k
            pts = [roof(u0, f(u0, 0), .345), roof(u1, f(u1, 0), .345), roof(u1, f(u1, .07), .345), roof(u0, f(u0, .07), .345)]
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(p) for p in pts])
            from_bm(bm, c)
    for j in range(40):
        u0, u1 = j/40, (j+1)/40
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in (Vector(roof(u0, 0, .02))+Vector((0, -.04, 0)), Vector(roof(u1, 0, .02))+Vector((0, -.04, 0)), Vector(roof(u1, 0, .3))+Vector((0, -.04, 0)), Vector(roof(u0, 0, .3))+Vector((0, -.04, 0)))])
        from_bm(bm, mat(cols[(j//5) % 6], .4, vary=0, glow=3))
    # 붉은 길과 사람들
    red = mat('#cf2f3c', .85, vary=.08)
    prism([(-.95, -4.55), (.95, -4.55), (.8, -.2), (-.8, -.2)], .03, .06, red, .01)
    steps(0, -.4, 0, 1.7, 3, .14, .26, red)
    for i in range(5):
        for s in (-1, 1):
            cyl(s*1.25, -4.2+i*.85, 0, .06, .6, mat('#f2b83f', .3, metal=.5, vary=0), n=10)
            ball(s*1.25, -4.2+i*.85, .64, .08, mat('#f2b83f', .3, metal=.5, vary=0), sub=2)
    person(-.25, -2.9, .09, .78, '#23262b', pants='#23262b')
    person(.35, -3.0, .09, .74, '#ff4d86', pants='#ff4d86')
    for i, (x, y) in enumerate(((-2.0, -3.4), (-2.6, -2.8), (-2.2, -2.2), (2.1, -3.5), (2.7, -2.9), (2.2, -2.3))):
        person(x, y, .02, .6, ('#4aa3c8', '#f2b632', '#6aa84b')[i % 3])
    # 영화 카메라와 딱따기
    with group(at(-3.55, -3.55, 0, .5)):
        k = mat('#2b3442', .45, vary=.05, coat=.3)
        for a in (0, 2.1, 4.2):
            beam((0, 0, 1.0), (.55*math.cos(a), .55*math.sin(a), 0), .045, k)
        box(0, 0, 1.0, .85, .42, .6, k, .05)
        for a in (-.24, .24):
            cyl(a, .1, 1.82, .3, .2, mat('#3f4d60', .45, vary=.05), n=24, rot=(pi/2, 0, 0))
            cyl(a, -.0, 1.82, .1, .12, mat('#f2b83f', .3, metal=.4, vary=0), n=16, rot=(pi/2, 0, 0))
        cyl(.42, 0, 1.3, .16, .4, k, r2=.24, n=18, rot=(0, pi/2, 0))
    with group(at(3.4, -3.6, .1, -.35)):
        box(0, 0, 0, 1.5, .14, 1.0, mat('#23262b', .6, vary=.05), .03)
        for z, r in ((1.02, 0), (1.12, -.28)):
            with group(Matrix.Translation((-.75, 0, z)) @ Matrix.Rotation(r, 4, 'Y')):
                for i in range(6):
                    box(.125+i*.25, 0, 0, .25, .15, .2, mat('#fdfdf8' if i % 2 else '#23262b', .6, vary=0), .005)
        for i in range(3):
            box(0, -.08, .2+i*.25, 1.2, .02, .04, mat('#fdfdf8', .6, vary=0), 0)
    for x in (-4.1, 4.1):
        c = mat('#fff3b8', .5, vary=0, glow=1.0, alpha=.22)
        cyl(x, -.6, .2, .1, 2.5, c, r2=.38, n=18, rot=(-.25, .25 if x < 0 else -.25, 0), cap=False)
        cyl(x, -.6, 0, .22, .3, mat('#2b3442', .5, vary=0), n=16)


def travel(t):
    """부산역: 물결치는 유리 지붕과 KTX."""
    floor(mat('#c9c4b8', **STONE))
    paving(-4.6, 4.6, -4.6, 4.6, .01, .84, ('#d6d0c3', '#c8c1b3', '#e1dccf'))
    gl = mat('#3f97c0', .1, vary=.14, scale=1.4, coat=.2)
    white = mat('#f5f5f0', .45, vary=.03)

    def front(x):
        return -.1-.55*math.cos(x/4.3*pi/2)
    n = 26
    for i in range(n):                                  # 활처럼 휜 유리 앞면
        x0, x1 = -4.2+8.4*i/n, -4.2+8.4*(i+1)/n
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in ((x0, front(x0), .1), (x1, front(x1), .1), (x1, front(x1)-.25, 3.1), (x0, front(x0)-.25, 3.1))])
        from_bm(bm, gl)
        beam((x0, front(x0), .1), (x0, front(x0)-.25, 3.1), .035, white)
    for z in (.9, 1.7, 2.5):
        tube([(-4.2+8.4*k/20, front(-4.2+8.4*k/20)-.25*z/3.1-.02, z) for k in range(21)], .03, white, smooth=False)
    box(0, 2.0, 0, 8.4, 3.6, 2.9, mat('#e9e6dc', .6, vary=.05), .03)

    def rf(u, v):
        X = -4.6+9.2*u
        return (X, -1.15-.5*math.cos(X/4.6*pi/2)*(1-v)+5.0*v, 3.15+.55*math.sin(u*pi)+.4*(1-v)**2+.12*math.sin(u*pi*4))
    surface(rf, 30, 10, white, .14)
    for k in range(1, 12):
        tube([rf(k/12, j/8)[:2]+(rf(k/12, j/8)[2]+.09,) for j in range(9)], .035, mat('#9fb4c2', .4, vary=0), smooth=False)
    box(0, -.92, 2.55, 3.2, .1, .5, mat('#1f4f8f', .4, vary=.04), .03)
    for i in range(3):                                  # 역 이름판의 흰 띠
        box(-.75+i*.75, -.99, 2.68, .5, .04, .26, mat('#ffffff', .5, vary=0, glow=.6), .02)
    for i in range(5):
        box(-2.4+i*1.2, front(-2.4+i*1.2)-.06, .1, .7, .08, .75, mat('#ffe6b0', .4, vary=0, glow=.8), .01)
    # 선로와 KTX
    box(0, -3.05, .0, 9.2, 1.7, .08, mat('#8d857a', .95, vary=.3, scale=9, bump=.8, bscale=30), .02)
    for i in range(24):
        box(-4.5+i*.39, -3.05, .07, .16, 1.3, .05, mat('#6d5238', .9, vary=.15), .01)
    for s in (-.42, .42):
        beam((-4.6, -3.05+s, .15), (4.6, -3.05+s, .15), .035, mat('#b9c2c8', .3, metal=.7, vary=0))
    blue = mat('#1c4fa0', .3, vary=.04, coat=.4)
    body = mat('#f3f5f4', .3, vary=.03, coat=.4)

    def train(u, v):                                    # 앞코가 낮아지는 몸통
        x = -4.5+7.9*u
        k = max(0, (u-.72)/.28)
        a = pi*v
        hh = 1.12*(1-.62*k**1.7)
        ww = .56*(1-.45*k**2.2)
        return (x, -3.05-ww*math.cos(a)*(1.0), .2+hh*max(0, math.sin(a))**.55)
    surface(train, 40, 18, body, .03)
    for s in (0, 1):
        surface(lambda u, v, s=s: tuple(Vector(train(u, (.0+.13*v) if s == 0 else 1-(.13*v)))+Vector((0, -.012 if s == 0 else .012, 0))), 40, 2, blue, .02)
    for i in range(13):
        u = .04+i*.053
        p = Vector(train(u, .19))
        box(p.x, p.y-.0, p.z-.12, .3, .05, .26, mat('#20384f', .12, vary=0), .02)
    surface(lambda u, v: tuple(Vector(train(.80+.09*u, .3+.4*v))+Vector((.015, 0, .02))), 6, 8, mat('#20384f', .1, vary=0), .02)
    for s in (.12, .88):
        p = train(.955, s)
        ball(p[0], p[1], p[2], .08, mat('#fff3b8', .3, vary=0, glow=3), sub=2)
    for x in (-3.6, -.2, 3.0):
        lamp(x, -4.25, 0, 1.3)
    person(-2.2, -1.6, .02, .62, '#ef5d4c')
    person(-1.6, -1.7, .02, .62, '#4aa3c8')
    box(-1.25, -1.65, .02, .22, .16, .32, mat('#f2b632', .5, vary=0), .03)
    person(2.0, -1.65, .02, .55, '#6aa84b')
    palm(-4.0, -1.4, 0, 1.6, 3)
    palm(4.0, -1.4, 0, 1.6, 6)


ALL = {f'home{g}': home(g) for g in range(5)}
ALL.update(start=start, island=island, festival=festival, travel=travel)
