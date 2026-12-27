"""포항 35 호미곶: 한반도 호랑이의 꼬리 끝. 1908년 여덟모 등대와 아기 호랑이, 바다에서 떠오르는 해.

광장 앞바다의 손 조각은 작가의 작품이라 빚지 않는다. 호랑이와 해의 얼굴은 이 게임에서 지어낸 것이다.
"""
from toys import *

LAND = rounded_line([(-5.6, 5.6), (-5.6, .2), (-4.4, -1.0), (-3.0, -1.55), (-1.3, -1.35), (.2, -1.75), (1.7, -1.35), (2.7, -.2), (3.35, 1.3), (3.7, 2.9), (4.1, 5.6)], 7)
WAY = rounded_line([(-4.9, .35), (-3.2, .25), (-1.6, .75), (.2, .55), (1.25, 1.05)], 8, False)
TOP = .98
LX, LY = 1.55, 1.95
SUN = (2.75, -2.72)
BASE = dict(name='포항')


def land(x, y):
    return poly(x, y, LAND).astype(np.float32)


def top(x, y):
    d = np.asarray(land(x, y))
    t = np.clip(-d/.85, 0, 1)
    h = TOP*(1-(1-t)**2.6)**(1/2.2)
    h = h+.10*np.exp(-((x-LX)**2+(y-LY)**2)/2.2)+.05*waves2(x, y, .9, 2)*t
    h = h+.012*np.maximum(0, waves2(x, y, 9, 1)*waves2(y, x, 8, 4))*t
    return h-.045*np.exp(-(near(x, y, WAY)[0]/.30)**4)*t


def ztop(x, y):
    return float(top(np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])


def cape():
    g0, g1, g2, sand, path = lin('#8fd06a'), lin('#6dbb5c'), lin('#b4e07f'), lin('#ffe2a8'), lin('#ffe9c4')

    def col(x, y, z):
        d = land(x, y)
        c = blend(np.broadcast_to(g0, (*x.shape, 3)), g1, .5+.6*waves2(x, y, 1.1, 1))
        c = blend(c, g2, .9*waves2(x, y, 1.9, 5)-.15)
        c = blend(c, sand, (d+.34+.05*waves2(x, y, 3, 1))/.10)
        w, a = near(x, y, WAY)
        c = blend(c, lin('#d8b98a'), (.43+.03*np.sin(a*5)-w)/.03)
        c = blend(c, path, (.36+.03*np.sin(a*5)-w)/.04)
        return c
    field(top, col, glaze('grass', .62, .12, .18, felt=.5, bump=.55, bscale=17), .042, .20, lambda x, y: land(x, y) < .12)
    # 길에 박힌 동글납작한 디딤돌
    rr = random.Random(4)
    g = C(.02, .008, 6)
    L = near(np.array([WAY[-1][0]]), np.array([WAY[-1][1]]), WAY)[1][0]
    a = .25
    while a < L-.1:
        i, t = 0, a
        for i in range(len(WAY)-1):
            q = math.dist(WAY[i], WAY[i+1])
            if t < q:
                break
            t -= q
        x = WAY[i][0]+(WAY[i+1][0]-WAY[i][0])*t/q
        y = WAY[i][1]+(WAY[i+1][1]-WAY[i][1])*t/q+rr.uniform(-.05, .05)
        r = rr.uniform(.15, .20)
        if x > -4.4:
            g.add(C.ell((x, y, ztop(x, y)+.005), (r*1.15, r*.95, .055)), ('#f6cfa0', '#eab98a', '#ffdcb0')[rr.randrange(3)])
        a += .43
    g.bake(.030, glaze('stone', .42, .4, .12, bump=.22, bscale=7))


def ocean(dawn):
    deep, mid, mint = (lin('#2f86b8'), lin('#45b3cb'), lin('#a5ebdc')) if not dawn else (lin('#3f7fc0'), lin('#5fb0d0'), lin('#c4ecd8'))
    gold = lin('#ffc46b')

    def lace(x, y):
        """양수면 거품. 끝이 조개껍데기처럼 둥글게 말린다."""
        d = land(x, y)
        s = near(x, y, LAND, True)[1]
        a = .47+.13*np.abs(np.sin(s*2.3))**.7+.05*np.sin(s*.9)-d
        w = .13*np.clip((np.sin(s*.62+.6)+.30)*1.8, -2, 1)         # 한 발 앞선 물결 줄. 양 끝이 뾰족하게 사라진다
        b = w-np.abs(d-(.98+.10*np.sin(s*1.15+1)+.05*np.sin(s*2.3)))
        e = np.maximum(a, b*.75)
        if dawn:
            r, t = np.hypot(x-SUN[0], y-SUN[1]), np.arctan2(y-SUN[1], x-SUN[0])
            e = np.maximum(e, 1.50+.10*np.abs(np.sin(t*6))**.7-r)
        return e

    def z(x, y):
        d = land(x, y)
        r = .055*np.sin(4.2*d-1.2*waves2(x, y, .8, 3))*np.clip(d/.8, 0, 1)
        rim = np.clip((-inside(x, y, .30)-.05)/.45, 0, 1)      # 테두리 곁은 잔잔하게
        return (r+.03*waves2(x, y, 1.8, 7))*rim-.03+.10*np.clip(lace(x, y)/.10, 0, 1)**.6*np.clip(rim*3, .25, 1)

    def col(x, y, h):
        d = land(x, y)
        c = blend(np.broadcast_to(mid, (*x.shape, 3)), deep, (d-1.0)/1.7+.25*waves2(x, y, .9, 4))
        c = blend(c, mint, 1.15-d/.75+.18*waves2(x, y, 2, 2))
        if dawn:
            u, v = SUN[0]-x, y-SUN[1]
            c = blend(c, gold, 1.05-np.hypot(u, v)/1.9)
        c = blend(c, lin('#ffffff'), (h-.045)/.05*.35)
        return blend(c, lin('#ffffff'), lace(x, y)/.035+.5)
    field(z, col, glaze('sea', .10, 1.0, .10, bump=.05, bscale=3, dirt=.25), .040, .20, lambda x, y: land(x, y) > -.7)
    # 짧고 도톰한 물마루
    g = C(.05, .006, 4)
    for x, y, w in ((-3.65, -2.75, .50), (-1.75, -3.05, .56), (-3.3, -4.05, .52), (-.1, -3.55, .54), (-1.6, -4.25, .46), (.75, -4.35, .50)):
        if dawn and math.hypot(x-SUN[0], y-SUN[1]) < 2.0:
            continue
        P = [(x+w*(t*2-1), y+.26*math.sin(pi*t)-.10, .03+.04*math.sin(pi*t)) for t in np.linspace(0, 1, 9)]
        g.add(C.rope(P, [.030+.085*math.sin(pi*t) for t in np.linspace(0, 1, 9)]), '#ffffff')
        P = [(x+w*.6*(t*2-1)+.05, y-.30+.16*math.sin(pi*t)-.06, .02) for t in np.linspace(0, 1, 7)]
        g.add(C.rope(P, [.02+.045*math.sin(pi*t) for t in np.linspace(0, 1, 7)]), '#c9f4ea')
    g.bake(.032, glaze('cream', .32, .6, .3, bump=.05))


def shoreline(seed=5):
    """바닷가를 두른 둥근 바위와 곁돌."""
    rr = random.Random(seed)
    cols = ('#a58b86', '#8f7a80', '#bda193', '#7d6d78', '#c9b1a0')
    line = [p for p in LAND]
    items = []
    acc, step = 0, .30
    for i in range(len(line)-1):
        (ax, ay), (bx, by) = line[i], line[i+1]
        L = math.hypot(bx-ax, by-ay)
        acc += L
        if acc < step:
            continue
        acc, step = 0, rr.uniform(.42, .64)
        nx, ny = (by-ay)/L, -(bx-ax)/L
        if land(np.array([[ax+nx*.2]]), np.array([[ay+ny*.2]]))[0, 0] < 0:
            nx, ny = -nx, -ny
        r = rr.uniform(.32, .50)
        x, y = ax+nx*.02, ay+ny*.02
        if inside(np.array(x), np.array(y), .36) > -r*.75:
            continue
        items.append((x, y, .22+rr.uniform(0, .12), r, cols[rr.randrange(5)]))
        if rr.random() < .55:
            q = r*rr.uniform(.5, .7)
            u, v = x+nx*.33+rr.uniform(-.15, .15), y+ny*.33+rr.uniform(-.1, .1)
            if inside(np.array(u), np.array(v), .36) < -q:
                items.append((u, v, .08, q, cols[rr.randrange(5)]))
    pebbles(items, seed)


def lighthouse(x, y, z, lit=False):
    """찻주전자처럼 배가 통통한 여덟모 등대."""
    white, shade, butter = '#fffaf0', '#dfeaf2', '#ffd76a'
    g = C(.05, .006, 3)
    H = 4.15
    body = [(0, 1.34), (.18, 1.36), (.30, 1.22), (.95, 1.10), (2.1, .92), (3.3, .80), (3.78, .79), (3.98, .88), (H, .97)]
    g.add(C.spun((x, y, z), body, 8, .42, pi/8), white)
    g.dab(C.brick((x, y, z+.10), (2, 2, .13), .02), '#9ccfd8', .015)
    R = lambda h: np.interp(h, [b[0] for b in body], [b[1] for b in body])*.965
    for f in (5, 6, 7):                                          # 앞의 세 면
        a = f*pi/4
        dx, dy = math.cos(a), math.sin(a)
        sx, sy = -dy, dx
        for h, w, t in (((.68, .33, .46),) if f == 6 else ((1.15, .20, .26),))+((2.10, .20, .26), (3.12, .18, .23)):
            r = R(h)
            P = lambda u, v, o: (x+dx*(r+o)+sx*u, y+dy*(r+o)+sy*u, z+h+v)
            rot = (0, 0, a+pi/2)
            door = f == 6 and h < 1
            g.add(C.brick(P(0, 0, .0), (w+.075, .07, t+.06), .06, rot), '#cfe2ec' if not door else '#ffcf8a', .025)
            g.dab(C.brick(P(0, -.01, .05), (w, .10, t), min(w, .13), rot), '#c9774a' if door else butter if lit else '#6fc3d6', .012)
            g.add(C.rope([P(-w-.13, t+.05, .02), P(0, t+.23, .05), P(w+.13, t+.05, .02)], [.05, .075, .05]), '#ff9470' if door else '#a9cfe0', .03)
            if door:
                g.add(C.ell(P(.14, -.02, .09), .035), butter, .01)
            else:
                g.add(C.cap(P(-w-.08, -t-.06, .06), P(w+.08, -t-.06, .06), .045), white, .02)
    # 난간: 구슬을 꿴 듯한 고리
    g.add(C.hoop((x, y, z+H+.02), .95, .105), '#ff8463', .03)
    n = 14
    for k in range(n):
        a = 2*pi*k/n
        g.add(C.cap((x+.95*math.cos(a), y+.95*math.sin(a), z+H), (x+.95*math.cos(a), y+.95*math.sin(a), z+H+.30), .052), white, .03)
    g.add(C.hoop((x, y, z+H+.35), .95, .070), white, .03)
    g.add(C.spun((x, y, z+H-.02), [(0, .68), (.16, .66), (.20, .60)]), white)
    # 지붕과 꼭지
    zt = z+H+.78
    g.add(C.spun((x, y, zt), [(0, .72), (.08, .74), (.24, .68), (.48, .48), (.64, .20), (.70, .05)]), '#fff6ea', .03)
    g.dab(C.brick((x, y, zt+.40), (1, 1, .07), .02), '#ff8463', .015)
    g.add(C.hoop((x, y, zt+.03), .70, .075), '#ff8463', .02)
    g.add(C.ell((x, y, zt+.78), .155), butter, .03)
    g.bake(.030, glaze('toy', .34, .5, .18, bump=.06))
    l = C(.02, .0)
    l.add(C.spun((x, y, z+H+.14), [(0, .52), (.66, .52)]), '#fff0b0' if lit else '#bfeaf0')
    l.bake(.03, glaze('lamp' if lit else 'glass', .06, 1, .1, bump=0, glow=1.6 if lit else .12, dirt=.1))
    f = C(.02, .0)
    for k in range(8):
        a = pi/8+k*pi/4
        f.add(C.cap((x+.535*math.cos(a), y+.535*math.sin(a), z+H+.15), (x+.535*math.cos(a), y+.535*math.sin(a), z+H+.80), .045), white)
    f.bake(.024)


def cottage(x, y, z, rz=0.0, s=1.0):
    """등대지기의 버섯 같은 집. 실제 건물이 아니라 게임에서 지어낸 모습."""
    g = C(.05, .008, 7)
    g.add(C.brick((0, 0, .42), (.80, .58, .50), .20), '#fff1d6')
    g.add(C.ell((0, 0, .92), (1.06, .84, .52)), '#5aa9c4', .03)
    rr = random.Random(2)
    for j, (h, k) in enumerate(((1.10, .95), (1.27, .76), (1.39, .50))):        # 물고기 비늘 같은 기와
        n = (15, 12, 8)[j]
        for i in range(n):
            a = 2*pi*(i+.5*(j % 2))/n
            g.add(C.ell((1.04*k*math.cos(a), .82*k*math.sin(a), h-.04), (.21, .18, .10)), ('#4c9cb9', '#68b7cf', '#5aa9c4')[rr.randrange(3)], .02)
    g.add(C.cap((.42, .16, 1.15), (.44, .16, 1.62), .13, .14), '#ff9a76', .04)
    g.add(C.hoop((.44, .16, 1.66), .12, .05), '#fff1d6', .02)
    g.add(C.brick((-.28, -.57, .32), (.19, .07, .32), .15), '#c9774a', .02)
    g.add(C.ell((-.17, -.655, .32), .032), '#ffd76a', .01)
    g.add(C.brick((.34, -.57, .46), (.22, .06, .19), .10), '#fffaf0', .02)
    g.dab(C.brick((.34, -.61, .46), (.16, .08, .135), .07), '#ffd76a', .012)
    g.add(C.ell((-.28, -.70, .02), (.30, .16, .06)), '#e7c9a0', .02)
    put(g.bake(.030, glaze('toy', .34, .5, .18, bump=.06)), x, y, z, rz, s)


def rising(x, y):
    """바다에서 얼굴을 내민 해. 얼굴은 내려다보는 사람을 향한다."""
    g = C(.06, .006, 8)
    R, zc, e = 1.22, .22, .80
    g.add(C.ell((x, y, zc), R), '#ffb937')
    F = np.array((0, -math.cos(e), math.sin(e)))                 # 얼굴이 보는 쪽
    U = np.array((0, math.sin(e), math.cos(e)))
    S = np.array((1, 0, 0))
    c = np.array((x, y, zc))

    def on(a, b, k=1.0):
        """얼굴 위의 자리: a 오른쪽, b 위쪽(각도)."""
        v = F*math.cos(a)*math.cos(b)+S*math.sin(a)*math.cos(b)+U*math.sin(b)
        return c+v*R*k
    n = 14
    for k in range(n):                                           # 꽃잎 같은 햇살
        a = 2*pi*(k+.5)/n
        d = S*math.cos(a)+U*math.sin(a)
        p, q = c-F*.10+d*(R+.02), c-F*.10+d*(R+(.50 if k % 2 else .38))
        if q[2] > .0:
            g.add(C.cap(p, q, .235, .12), '#ff8449' if k % 2 else '#ffd763', .05)
    for q in (-1, 1):
        g.dab(C.ell(on(q*.62, -.16), (.23, .23, .20)), '#ff7a58', .04)
        g.dab(C.rope([on(q*u, -.30+1.9*u*u) for u in np.linspace(0, .19, 7)], .036), '#8a3d2a', .012)
    g.bake(.034, glaze('sunny', .30, .6, .25, bump=.05, glow=.22))
    bead([on(-.33, .10, .985), on(.33, .10, .985)], (.105, .10, .135))
    bead([on(-.295, .175, 1.062), on(.365, .175, 1.062)], .036, '#ffffff')


LIGHT = lambda t: dict(sun=3.1, sky=1.02, warm='#fff0d8', skycol=('#cfe9f8', '#fff4e6')) if t < 3 else dict(sun=3.1, sky=1.0, warm='#ffdcae', skycol=('#d9dcf6', '#ffe6cf'))


def build(t):
    dawn = t >= 3
    ocean(dawn)
    cape()
    shoreline()
    rr = random.Random(9)
    P = []
    while len(P) < (12, 16, 18, 14)[t]:
        x, y = rr.uniform(-4.3, 3.4), rr.uniform(-1.0, 4.4)
        if land(np.array([[x]]), np.array([[y]]))[0, 0] < -.62 and near(np.array([[x]]), np.array([[y]]), WAY)[0][0, 0] > .62 and math.hypot(x-LX, y-LY) > 1.65 and all(math.dist((x, y), q[:2]) > .7 for q in P) and not (-3.2 < x < .3 and .9 < y < 4.3) and not (t and -2.1 < x < .2 and y < .6):
            P.append((x, y, ztop(x, y)))
    daisies(P)
    lighthouse(LX, LY, ztop(LX, LY)-.05, dawn)
    pine(-3.75, 2.55, ztop(-3.75, 2.55)-.03, 2.5, 2, .20)
    if t >= 1:
        tiger(-1.25, -.30, ztop(-1.25, -.30)-.02, 1.55, .10)
        puffs([(x+.14*math.sin(y*7), y, ztop(x, y)) for y in (1.35, 1.88) for x in np.arange(-2.75, -.2, .56)], 3)
    if t >= 2:
        pine(3.15, 3.55, ztop(3.15, 3.55)-.03, 1.75, 5, -.16)
        cottage(-1.45, 3.35, ztop(-1.45, 3.35)-.05, .06, 1.15)
        boat(-3.05, -3.25, .0, 1.18, .16)
        gull(3.12, .35, .70, 1.45, .35)
    if t >= 3:
        rising(*SUN)
        for i, (x, y, c, h, s, w, k) in enumerate(((-3.62, -.30, '#ff7f62', '#fff3dc', '#5ec2c9', 0, 1.15), (-2.78, -.52, '#ffd25c', '#ff7f62', '#fffaf0', 1, .88), (.42, -.62, '#5a9fd4', '#ffd25c', '#ff7f62', -1, 1.18), (1.28, -.42, '#c98fd4', '#fff3dc', '#ffd25c', 0, .90))):
            doll(x, y, ztop(x, y)-.03, k, c, h, s, rz=.18, wave=w, seed=i+1)
