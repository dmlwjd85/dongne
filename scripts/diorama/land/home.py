"""모든 도시가 함께 쓰는 동네 칸: 빈 땅, 한옥, 복도식 아파트, 신도시.

집들은 특정 건물을 옮긴 것이 아니라 시대마다의 특징을 실제 비율로 작게 지어낸 것이다. 명소가 돋보이도록 명소보다 낮고 작게 짓는다.
"""
from toys import *
from craft import (tiled_roof, cherry, lantern, oldpine, pine, roundtree, bush)
from scenery import palm, fountain, puffs, daisies
from zoo import s_car as car

BASE = dict(side=('#3f9c8c', '#86cfb6'), wave='#fff6e6', deco='flower')
LIFT = 0
LIGHT = lambda t: dict(sun=3.1, sky=1.02, warm='#fff0d8', skycol=('#cfe9f8', '#fff4e6'))

WAY = {0: [(0, -5.2), (.1, -3.7), (0, -2.5)], 1: [(.35, -5.2), (.15, -4.1), (.45, -3.1), (.3, -2.2)], 2: None, 3: None}


def yard(path=None, wide=.62, tone=('#8fd06a', '#6dbb5c', '#b4e07f'), h=.16, bare=None):
    """폭신한 잔디밭. bare는 (x, y, 반지름x, 반지름y) 흙마당."""
    a, b, c = (lin(q) for q in tone)
    P = rounded_line(path, 8, False) if path else None

    def z(x, y):
        e = np.clip((-inside(x, y, .30))/.55, 0, 1)
        v = h*(1-(1-e)**2.4)+.035*waves2(x, y, 1.1, 2)*e+.012*np.maximum(0, waves2(x, y, 9, 1)*waves2(y, x, 8, 4))*e
        if P:
            v = v-.05*np.exp(-(near(x, y, P)[0]/wide)**6)
        return v

    def col(x, y, _):
        k = blend(np.broadcast_to(a, (*x.shape, 3)), b, .5+.6*waves2(x, y, 1.1, 1))
        k = blend(k, c, .9*waves2(x, y, 1.9, 5)-.15)
        if bare:
            q = np.hypot((x-bare[0])/bare[2], (y-bare[1])/bare[3])**1.0+.03*waves2(x, y, 3, 2)
            q = (np.abs((x-bare[0])/bare[2])**4+np.abs((y-bare[1])/bare[3])**4)**.25+.025*waves2(x, y, 3, 2)
            k = blend(k, lin('#d9b98c'), (1.0-q)/.03)
            k = blend(k, lin('#f3dcb2'), (.955-q)/.04)
        if P:
            w = near(x, y, P)[0]+.03*waves2(x, y, 3, 3)
            k = blend(k, lin('#d9b98c'), (wide-w)/.03)
            k = blend(k, lin('#f6e2bd'), (wide-.07-w)/.04)
        return k
    field(z, col, glaze('grass', .62, .12, .18, felt=.5, bump=.55, bscale=17), .042, .20)
    return lambda x, y: float(z(np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])


def slabs(pts, cols=('#e9ddc8', '#d8c9b2', '#f4ead8'), r=.36, seed=3):
    rr = random.Random(seed)
    g = C(.02, .010, seed)
    for x, y, z in pts:
        g.add(C.ell((x, y, z), (r*rr.uniform(1.0, 1.2), r*rr.uniform(.62, .76), .10), (0, 0, rr.uniform(-.2, .2))), cols[rr.randrange(3)])
    g.bake(.030, glaze('stone', .42, .4, .12, bump=.22, bscale=7))


# ------------------------------------------------------------------ 기와지붕
def puppy(x, y, z, s=1.0, rz=0.0):
    """꼬리를 만 하얀 강아지."""
    g = C(.08, .005, 4)
    g.add(C.ell((0, .12, .30), (.27, .32, .28)), '#fffaf0')
    for q in (-1, 1):
        g.add(C.cap((q*.14, -.08, .26), (q*.13, -.16, .06), .10, .085), '#fffaf0', .05)
        g.add(C.ell((q*.20, .28, .11), (.13, .19, .11)), '#fffaf0', .05)
        g.add(C.cap((q*.19, -.04, .86), (q*.235, -.03, 1.03), .11, .055), '#f3cfa2', .04)
        g.dab(C.ell((q*.20, -.30, .60), (.075, .09, .05)), '#ff9f92', .025)
    g.add(C.ell((0, -.08, .68), (.32, .29, .27)), '#fffaf0', .05)
    g.add(C.ell((0, -.31, .60), (.135, .12, .10)), '#ffffff', .04)
    g.add(C.rope([(0, .40, .42), (.03, .50, .58), (.05, .38, .70), (.05, .27, .62)], [.10, .11, .10, .075]), '#f3cfa2', .04)
    g.add(C.hoop((0, -.02, .47), .20, .055), '#e8504a', .015)
    o = [g.bake(.022, glaze('toy', .34, .5, .18, bump=.06)), bead([(-.125, -.335, .71), (.125, -.335, .71)], (.038, .03, .046)), bead([(0, -.425, .645)], (.048, .035, .036))]
    for a in o:
        put(nod(a, .48, .48), x, y, z, rz, s)


def belly(cx, cy, z0, H, a=.05, lean=0.0, flare=0.0):
    """벽이 자로 그은 듯하지 않게: 허리가 살짝 부르고 위가 조금 벌어지거나 기운다."""
    def f(v):
        t = np.clip((v[:, 2]-z0)/H, 0, 1.3)
        k = 1+a*np.sin(pi*np.clip(t, 0, 1))+flare*t*t
        o = v.copy()
        o[:, 0] = cx+(v[:, 0]-cx)*k+lean*np.sin(t*pi*.5)
        o[:, 1] = cy+(v[:, 1]-cy)*k
        return o
    return f


def house(cx, cy, z, w, d, h, n, roof, seed=3, rail=True):
    """기단, 배부른 기둥, 창호지 문, 기와지붕."""
    rr = random.Random(seed)
    st = C(.04, .014, seed)
    st.add(C.brick((cx, cy, z+.14), (w+.42, d+.42, .28), .22), '#cdbfae')
    for q, L in ((0, w+.40), (1, d+.40), (2, d+.40)):
        m = max(4, int(L*2/.42))
        for i in range(m):
            t = -L+2*L*(i+.5)/m
            p = (cx+t, cy-d-.42, z+.12) if q == 0 else (cx+(-1 if q == 1 else 1)*(w+.42), cy+t, z+.12)
            r = L/m*rr.uniform(.98, 1.18)
            st.add(C.ell(p, (r, .17, rr.uniform(.20, .27)) if q == 0 else (.17, r, rr.uniform(.20, .27))), ('#e6dac8', '#cbbca9', '#d8cab8', '#bfb0a2')[rr.randrange(4)], .025)
    st.bake(.036, glaze('stone', .42, .4, .12, bump=.22, bscale=7))
    b = C(.035, .008, seed+2)
    z0 = z+.38
    b.add(C.brick((cx, cy, z0+h/2), (w, d, h/2+.10), .16), '#fff1d2')
    wood, wd = '#c0703f', '#9a5230'
    xs = [cx-w+.04+(2*w-.08)*i/n for i in range(n+1)]
    for x in xs:
        b.add(C.rope([(x, cy-d-.04, z0), (x, cy-d-.09, z0+h*.45), (x, cy-d-.04, z0+h)], [.165, .195, .155]), wood, .02)
    for q in (-1, 1):
        for u in (-.0, 1.0):
            b.add(C.cap((cx+q*(w+.03), cy-d+2*d*u, z0), (cx+q*(w+.03), cy-d+2*d*u, z0+h), .165), wood, .02)
        b.add(C.cap((cx+q*(w+.03), cy-d, z0+h), (cx+q*(w+.03), cy+d, z0+h), .15), wood, .02)
        b.add(C.brick((cx+q*(w+.03), cy, z0+h*.52), (.08, .36, .40), .14), wood, .02)
        b.dab(C.brick((cx+q*(w+.10), cy, z0+h*.52), (.10, .27, .31), .10), '#ffe29a', .015)
    b.add(C.cap((cx-w, cy-d-.05, z0+h), (cx+w, cy-d-.05, z0+h), .16), wood, .02)
    if rail:
        b.add(C.brick((cx, cy-d-.36, z0+.08), (w+.20, .44, .12), .10), '#dd935a', .02)
    for i in range(n):                                           # 불 켜진 창호지 문
        x, hw = (xs[i]+xs[i+1])/2, (xs[i+1]-xs[i])/2-.17
        b.add(C.brick((x, cy-d-.06, z0+h*.50), (hw, .08, h*.40), .11), wood, .015)
        for q in (-1, 1):
            c = x+q*hw*.47
            b.add(C.brick((c, cy-d-.12, z0+h*.50), (hw*.40, .07, h*.335), .09), '#ffe7a6', .012)
            for v in (-.36, 0, .36):
                b.dab(C.brick((c, cy-d-.18, z0+h*(.50+v*.55)), (hw*.42, .08, .020), .006), wood, .010)
            b.dab(C.brick((c, cy-d-.18, z0+h*.50), (.020, .08, h*.34), .006), wood, .010)
    W0 = belly(cx, cy, z0, h, .045)
    b.bake(.032, glaze('toy', .34, .5, .18, bump=.08), warp=W0)
    tiled_roof(cx, cy+.05, z0+h+.16, w+roof[0], d+roof[1], roof[2], roof[3], roof[4])
    return z0


# ------------------------------------------------------------------ 나무와 탈것
def paving(x, y, bw, bh, off=.5, gap=.055, turn=0.0):
    """벽돌처럼 어긋나게 놓은 돌. (볼록한 정도 0~1, 돌마다 다른 값 0~1)"""
    if turn:
        x, y = x*math.cos(turn)+y*math.sin(turn), -x*math.sin(turn)+y*math.cos(turn)
    j = np.floor(y/bh)
    u = x/bw+off*(j % 2)
    i = np.floor(u)
    a = np.minimum(u-i, 1-(u-i))*bw
    b = np.minimum(y/bh-j, 1-(y/bh-j))*bh
    r = .15
    e = np.maximum(r-a, 0)**2+np.maximum(r-b, 0)**2
    d = r-np.sqrt(e)
    d = np.where((a > r) & (b > r), np.minimum(a, b), d)
    t = np.clip((d-gap)/.09, 0, 1)
    v = np.mod(np.sin(i*12.99+j*78.2)*43758.5, 1.0)
    return t*(2-t), v


# ------------------------------------------------------------------ 복도식 아파트
def street():
    """뒤는 잔디, 가운데는 벽돌길, 앞은 찻길과 건널목."""
    Y1, Y2, Y3 = -1.05, -2.35, -4.42
    g1, g2, g3 = lin('#8fd06a'), lin('#6dbb5c'), lin('#b4e07f')

    def edge(x, y):
        return y+.05*waves2(x, y, 1.6, 2)

    def z(x, y):
        e = np.clip((-inside(x, y, .30))/.55, 0, 1)
        dome = 1-(1-e)**2.4
        lawn = .20+.035*waves2(x, y, 1.1, 2)+.012*np.maximum(0, waves2(x, y, 9, 1)*waves2(y, x, 8, 4))
        t, v = paving(x, y, .82, .435)
        brick = .11+.055*t+.012*v
        roadz = .02+.010*waves2(x, y, 2.0, 3)
        q = np.where(edge(x, y) > Y1, lawn, np.where((y > Y2) | (y < Y3), brick, roadz))
        for k in (Y2, Y3):                                       # 볼록한 연석
            q = np.maximum(q, .20*np.sqrt(np.clip(1-((y-k)/.15)**2, 0, 1)))
        return q*dome

    def col(x, y, _):
        k = blend(np.broadcast_to(g1, (*x.shape, 3)), g2, .5+.6*waves2(x, y, 1.1, 1))
        k = blend(k, g3, .9*waves2(x, y, 1.9, 5)-.15)
        t, v = paving(x, y, .82, .435)
        b = blend(np.broadcast_to(lin('#e39a80'), (*x.shape, 3)), lin('#f3b79b'), v)
        b = blend(np.broadcast_to(lin('#c9846f'), (*x.shape, 3)), b, t*1.6)
        r = blend(np.broadcast_to(lin('#85829a'), (*x.shape, 3)), lin('#7a778f'), .5+.5*waves2(x, y, 1.4, 6))
        ym = (Y2+Y3)/2
        u = np.mod(x+.25, 1.18)-.59                              # 도톰한 점선
        dash = np.hypot(np.maximum(np.abs(u)-.24, 0), y-ym)
        r = blend(r, lin('#ffe9a8'), np.where(np.abs(x-2.12) < .95, 0, (.075-dash)/.02))
        c = np.mod(y-Y3-.13, .372)-.186                          # 건널목
        bar = np.hypot(np.maximum(np.abs(x-2.12)-.42, 0), np.maximum(np.abs(c)-.035, 0))
        r = blend(r, lin('#fffaf0'), np.where((y < Y2-.12) & (y > Y3+.12), (.078-bar)/.02, 0))
        k = np.where((edge(x, y) > Y1)[..., None], k, np.where(((y > Y2) | (y < Y3))[..., None], b, r))
        for q in (Y2, Y3):
            k = blend(k, lin('#fff1dc'), (.15-np.abs(y-q))/.02)
        return k
    field(z, col, glaze('street', .55, .22, .14, felt=.25, bump=.28, bscale=15), .036, .20)
    return lambda x, y: float(z(np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])


# ------------------------------------------------------------------ 신도시
def plaza(pools):
    """하늘빛 조약돌 광장과 연못."""
    def pd(x, y):
        d = np.full(x.shape, 9.0)
        for a, b, rx, ry in pools:
            q = np.hypot((x-a)/rx, (y-b)/ry)
            d = np.minimum(d, (q-1)*min(rx, ry))
        return d

    def z(x, y):
        e = np.clip((-inside(x, y, .30))/.55, 0, 1)
        t, v = paving(x, y, 1.18, .74, .5, .05)
        p = .10+.075*t+.012*v
        d = pd(x, y)
        p = np.where(d < 0, .02+.012*waves2(x, y, 5, 2), p)
        p = np.maximum(p, .25*np.sqrt(np.clip(1-(d/.17)**2, 0, 1)))
        return p*(1-(1-e)**2.4)

    def col(x, y, _):
        t, v = paving(x, y, 1.18, .74, .5, .05)
        k = blend(np.broadcast_to(lin('#c9dfea'), (*x.shape, 3)), lin('#e3eef0'), v)
        k = blend(k, lin('#f3dcc8'), np.where(v > .78, .9, 0))
        k = blend(k, lin('#d9d3ec'), np.where(v < .16, .9, 0))
        k = blend(np.broadcast_to(lin('#a9c3d0'), (*x.shape, 3)), k, t*1.8)
        d = pd(x, y)
        w = blend(np.broadcast_to(lin('#3fc0e2'), (*x.shape, 3)), lin('#8fe6f2'), .5+.9*waves2(x, y, 3.2, 1))
        k = np.where((d < 0)[..., None], w, k)
        return blend(k, lin('#fff6e6'), (.165-np.abs(d))/.02)
    field(z, col, glaze('plaza', .30, .6, .14, bump=.08, bscale=9), .036, .20)
    return lambda x, y: float(z(np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])


def sail(cx, cy, z, H=8.3):
    """바람을 안은 돛 모양 탑: 왼쪽은 누비이불처럼 부푼 흰 돛, 오른쪽은 파란 유리."""
    R0, L0 = 1.30, 2.0

    def left(t):
        t = np.clip(t, 0, 1)
        return R0+.02-(R0+L0)*(1-.08*(1-t)**2)*np.clip(1-t**1.75, 0, 1)**.72

    def right(t):
        t = np.clip(t, 0, 1)
        return R0+.12*np.sin(t*pi)-.06*t

    def thick(t):
        return 1.15*(1-.66*np.clip(t, 0, 1)**1.5)

    def f(p):
        q = p-np.array((cx, cy, z), np.float32)
        t = q[..., 2]/H
        a, b = left(t), right(t)
        m, r = (a+b)/2, np.maximum((b-a)/2, .10)
        th = thick(t)
        e = ((np.abs((q[..., 0]-m)/r)**2.5+np.abs(q[..., 1]/th)**2.5)**(1/2.5)-1)*np.minimum(r, th)*.80
        v = np.maximum(-q[..., 2], q[..., 2]-H*.99)*.9
        k = .10
        return np.sqrt(np.maximum(e+k, 0)**2+np.maximum(v+k, 0)**2)+np.minimum(np.maximum(e, v)+k, 0)-k

    def mid(p):
        t = (p[..., 2]-z)/H
        return p[..., 0]-cx-(left(t)*.52+right(t)*.48)
    white, shade, glass, pane = '#fff8ee', '#ffe9d2', '#74bfec', '#ffe08a'
    lo, hi = (cx-L0-.3, cy-1.3, z), (cx+R0+.3, cy+1.3, z+H)
    g = C(.04, .008, 3)
    g._add(lambda p: np.maximum(f(p), mid(p)), lo, hi, '#ffcf80', 0)
    g._add(lambda p: np.maximum(f(p), -mid(p)), lo, hi, glass, 0)

    def skin(x, t, out=.0):
        """앞쪽 겉면의 점. x는 왼쪽 0 ~ 오른쪽 1"""
        a, b, th = float(left(t)), float(right(t)), float(thick(t))
        u = -1+2*x
        return (cx+(a+b)/2+(b-a)/2*u, cy-th*(max(0, 1-abs(u)**2.5))**(1/2.5)-out, z+H*t)
    n = 11
    for j in range(n):                                           # 부푼 흰 돛 누빔. 사이사이로 불빛이 샌다
        t = (j+.62)/(n+1.25)
        r = .275-.09*t
        P = [skin(x, t, -.05) for x in (.0, .012, .04, .10, .19, .30, .40, .47)]
        g.add(C.rope(P, [r*.8, r*.92, r, r, r, r, r, r*.9]), white if j % 2 else shade, .05)
    for j in range(11):                                          # 유리 쪽 불 켜진 둥근 창
        t = (j+.75)/13.2
        wd = float(right(t)-left(t))
        for i, x in enumerate((.61, .74, .87)):
            p = skin(x, t)
            g.dab(C.brick(p, (.052*wd, .32, .165), min(.09, .045*wd)), pane if (i*2+j*3) % 5 < 2 else '#b5e4f8', .014)
    bow = [skin(.51, t, .10) for t in np.linspace(.0, .97, 18)]                                    # 앞으로 휜 흰 뼈대
    g.add(C.rope(bow, [.25-.07*i/17 for i in range(18)]), white, .02)
    mast = [(cx+float(right(t))+.02, cy-.30*float(thick(t)), z+H*t) for t in np.linspace(0, 1, 12)]
    g.add(C.rope(mast, [.25-.05*i/11 for i in range(12)]), white, .03)
    for t0, t1 in ((.10, .27), (.32, .47), (.51, .64)):          # 사선 버팀대
        a, b, m = skin(.54, t1, .10), skin(.95, t0, .10), skin(.76, (t0+t1)/2, .12)
        g.add(C.rope([a, m, b], .115), white, .03)
    tp = mast[-1]
    g.add(C.rope([tp, (tp[0]+.02, cy-.08, z+H+.8), (tp[0]+.03, cy-.05, z+H+1.7)], [.21, .15, .10]), white, .08)
    g.add(C.ell((tp[0]+.03, cy-.05, z+H+1.85), .20), '#ffcf4d', .01)
    g.add(C.spun((cx-.4, cy, z-.02), [(0, 2.05), (.16, 2.0), (.26, 1.85)]), '#fff1dc', .06)
    # 동글납작한 헬기장
    hx, hy, hz = cx-1.35, cy-.75, z+H*.74
    g.add(C.rope([(cx-.55, cy-.35, hz-1.15), (hx+.15, hy+.1, hz-.62), (hx, hy, hz-.24)], [.22, .24, .32]), white, .10)
    g.add(C.spun((hx, hy, hz-.08), [(0, .70), (.12, 1.00), (.28, 1.00)]), white, .05)
    g.dab(C.ell((hx, hy, hz+.22), (.84, .84, .14)), '#46ab8d', .02)
    g.dab(C.hoop((hx, hy, hz+.20), .68, .055), '#ffe08a', .012)
    for q in (-1, 1):
        g.dab(C.cap((hx+q*.23, hy-.30, hz+.20), (hx+q*.23, hy+.30, hz+.20), .085), '#fffaf0', .012)
    g.dab(C.cap((hx-.23, hy, hz+.20), (hx+.23, hy, hz+.20), .080), '#fffaf0', .012)
    g.bake(.036, glaze('toy', .34, .5, .18, bump=.07))


def steps(cx, cy, z, H, s=1.0, seed=1):
    """층층이 물러나는 유리탑. 크레파스 묶음처럼 둥근 기둥마다 옥상 정원이 있다."""
    rr = random.Random(seed)
    g, l = C(.06, .010, seed), C(.05, .014, seed)
    gold, white = '#ffcf62', '#fff8ee'
    parts = ((.05, .10, 1.0, .66, '#8fcff0'), (-.62, -.10, .72, .54, '#a9dff3'), (.60, -.12, .55, .54, '#a9dff3'), (-.06, -.62, .40, .56, '#8fcff0'))
    for i, (a, b, t, r, c) in enumerate(parts):
        x, y, h, r = cx+a*s, cy+b*s, H*t, r*s
        g.add(C.spun((x, y, z), [(0, r*1.03), (h*.5, r*1.0), (h-.30, r*.95), (h-.08, r*.80), (h, r*.60)]), c, .05)
        m = max(2, int(round(h/.70)))
        for j in range(m):
            zz = z+(j+.42)*(h-.30)/m
            for u in range(8):                                   # 둥근 창
                an = -pi+.15+u*(pi+.5)/7
                q = (x+r*math.cos(an), y+r*math.sin(an), zz)
                g.dab(C.brick(q, (.12*s, .16, .155), .08, (0, 0, an+pi/2)), '#ffe9a0' if rr.random() < .5 else '#e6f8ff', .014)
            g.add(C.hoop((x, y, z+(j+.95)*(h-.30)/m), r*.965, .072), gold if j % 2 else white, .03)
        if i:
            for k in range(7):                                   # 옥상 정원
                q = 2*pi*k/6
                d = 0 if k == 6 else r*.52
                l.add(C.ell((x+d*math.cos(q), y+d*math.sin(q), z+h+(.22 if k == 6 else .06)), (.29*s, .28*s, .24*s)), ('#66c477', '#4fb06a', '#7fd287')[k % 3])
    x, y = cx+.05*s, cy+.10*s
    g.add(C.ell((x, y, z+H+.06), (.50*s, .50*s, .32*s)), gold, .04)
    g.add(C.cap((x, y, z+H+.2), (x, y, z+H+.92), .10, .07), white, .05)
    g.add(C.ell((x, y, z+H+1.0), .15), '#ff8a6b', .01)
    W0 = belly(cx, cy, z, H, .05, .05, -.05)
    g.bake(.034, glaze('toy', .34, .5, .18, bump=.07), warp=W0)
    l.bake(.034, glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13), warp=W0)


# ------------------------------------------------------------------ 한옥
def hanok():
    """돌담을 두른 작은 기와집."""
    from parts import ground, oval, trail, fence, urns, person, magpie, tree
    from place import giwa
    z = ground(tone='spring', way=trail([(.2, -5.2), (.1, -3.4), (.3, -1.5)], .40), bare=oval(.2, -.2, 2.6, 1.7))
    f = lambda x, y: float(np.asarray(z(x, y)))
    giwa(.45, 1.20, f(.45, 1.2), 1.48, .64, .92, '#5d6470', steps=2)
    giwa(-2.15, .35, f(-2.1, .3), .62, .50, .66, '#646b76', n=2)
    for P in ([(-3.15, -1.85), (-3.15, -.6)], [(3.25, -1.85), (3.25, .9)], [(3.25, -1.85), (1.05, -1.85)], [(-.55, -1.85), (-3.15, -1.85)]):
        fence(P, f(0, 0), .24, '#5d6470')
    oldpine(-3.95, 3.3, f(-3.95, 3.3)-.03, 2.4, 6, 1)
    cherry(3.05, 1.75, f(3.0, 1.7), 2.1, 3)
    tree(4.05, 3.3, f(4, 3.3), 2.0, ('#5f9a48', '#6fae52', '#4d8840'), 4)
    urns([(-3.0, 1.75, f(-3.0, 1.7), .46), (-2.6, 1.95, f(-2.6, 1.9), .38), (-2.8, 1.45, f(-2.8, 1.4), .32), (-2.35, 1.6, f(-2.3, 1.6), .28)], 3)
    lantern(-1.5, -1.05, f(-1.5, -1), .72)
    slabs([(.15, -3.9, f(.15, -3.9)+.02), (.10, -3.2, f(.1, -3.2)+.02), (.18, -2.5, f(.2, -2.5)+.02)], r=.30)
    bush([(2.2, -2.7, f(2.2, -2.7)-.03, .55, 1), (2.8, -2.9, f(2.8, -2.9)-.03, .45, 1), (-2.3, -2.8, f(-2.3, -2.8)-.03, .5, 1)], 5, ('#ffffff', '#f0a0b4'))
    person(1.6, -.75, f(1.6, -.7), .92, 4); person(.85, -.95, f(.8, -1), .72, 6)
    puppy(2.25, -1.05, f(2.2, -1), .62, .3)


# ------------------------------------------------------------------ 복도식 아파트
def apartment():
    """키 낮은 복도식 아파트 두 동과 놀이터."""
    from parts import ground, person, tree
    import houses as H
    from net import Net
    z = ground(tone='spring', pave=lambda x, y: np.maximum(np.abs(x+.3)-3.5, np.abs(y+1.0)-.62), pave_col=('#c8bfb2', '#d2cabd', '#bdb4a7', '#dad3c7'))
    f = lambda x, y: float(np.asarray(z(x, y)))
    n = Net(3)
    H.road(n, [(-4.42, -2.75), (-1.6, -2.65), (1.8, -2.85), (4.42, -2.70)], .52, .20)
    for i in range(7):                                           # 주차선
        n.box((-3.0+.62*i, -1.10, .215), (.014, .34, .010), '#f0ece2', 'plaster', .001)
    n.bake()
    a = Net(4)
    H.slabhome(a, -1.70, 1.15, f(-1.6, 1.0), 1.50, .44, 5, .46, '#ece5d8', '#c4694c', '#4f7f78', 3, 1, '101')
    H.slabhome(a, 1.95, 2.55, f(1.8, 2.3), 1.22, .42, 7, .46, '#e4e6e2', '#5b86a8', '#7a6a58', 5, -1, '102')
    a.bake()
    car(-2.65, -1.12, .21, .52, pi/2, '#b8402f'); car(-1.42, -1.12, .21, .52, pi/2, '#e8e4da'); car(1.05, -1.12, .21, .52, pi/2, '#4f7f9a')
    car(-1.5, -2.92, .22, .62, 0, '#d9a63c')
    playground(2.75, .25, f(2.7, .2), .78)
    for i, (x, y, h) in enumerate(((-4.0, .4, 1.9), (-3.95, 2.6, 2.2), (.35, 3.6, 2.1), (4.0, 3.2, 2.2), (4.15, 1.2, 1.8), (-3.9, -3.95, 1.7), (3.8, -4.0, 1.6))):
        tree(x, y, f(x, y), h, ('#5f9a48', '#6fae52', '#4d8840'), i+2)
    bush([(-.05, .05, f(0, 0)-.03, .42, 1), (.5, .1, f(.5, .1)-.03, .38, 0), (-2.6, -4.1, f(-2.6, -4.1)-.03, .5, 1), (2.6, -4.05, f(2.6, -4)-.03, .5, 1)], 5, ('#ffffff', '#f0a0b4'))
    person(1.9, -.55, f(1.9, -.5), .78, 1); person(2.6, -.75, f(2.6, -.7), .66, 6); person(-.4, -3.95, f(-.4, -3.9), .80, 0)


def playground(x, y, z, s=1.0):
    """미끄럼틀과 그네."""
    from net import Net
    n = Net(5)
    n.rods([(0, 0, .0)], [(0, 0, .03)], 1.05, '#c9a87c', 'soil', 36)
    for u in (-.22, .22):
        for v in (-.18, .18):
            n.rods([(-.35+u, v, 0)], [(-.35+u, v, .98)], .030, '#c4503c', 'glaze', 8)
    n.box((-.35, 0, .55), (.25, .22, .025), '#4f8fa0', 'glaze', .01)
    for q in (-1, 1):                                            # 지붕
        n.box((-.35+q*.13, 0, 1.06), (.19, .27, .018), '#d9a63c', 'glaze', .006, tilt=0)
    U = np.linspace(0, 1, 14)
    G = np.stack([np.stack([-.10+.85*U, np.full(14, v), .56*(1-U)**1.15+.05+abs(v)*.5], 1) for v in (-.13, -.09, 0, .09, .13)])
    n.grid(G, lin('#4f8fa0'), 'glaze', flip=True)
    for q in (-1, 1):
        n.rods([(.45+q*.40, .55, 0), (.45+q*.40, .85, 0)], [(.45+q*.32, .70, .86), (.45+q*.32, .70, .86)], .026, '#6f9a52', 'glaze', 7)
    n.rods([(.10, .70, .86)], [(.80, .70, .86)], .028, '#6f9a52', 'glaze', 8)
    for u in (.30, .60):
        n.rods([(u-.06, .70, .86), (u+.06, .70, .86)], [(u-.06, .66, .30), (u+.06, .66, .30)], .007, '#8f9498', 'iron', 4)
        n.box((u, .66, .29), (.085, .05, .012), '#b8402f', 'glaze', .004)
    put(n.bake(), x, y, z, 0, s)


# ------------------------------------------------------------------ 신도시
def newtown():
    """물가 공원을 앞에 둔 유리 고층 마을."""
    from parts import ground, oval, person, tree
    import houses as H
    from net import Net
    z = ground(water=oval(1.75, -2.55, 1.9, 1.05), sea='pond', pave=lambda x, y: -(y+.55), pave_col=('#c4c9cb', '#d2d6d6', '#b6bcc0', '#dcdedb'), tone='spring', foam=.10, waves=.3)
    f = lambda x, y: float(np.asarray(z(x, y)))
    n = Net(6)
    h0 = f(0, 2.0)
    H.podium(n, -1.7, 1.75, h0, 1.15, .72, .40, '#ddd6c9', '#c4694c', 3)
    H.podium(n, 1.75, 2.05, h0, 1.15, .66, .36, '#d4d8d8', '#5b86a8', 4)
    top = H.tower_(n, -2.15, 1.90, h0+.40, .52, .48, 3.45, '#4f86a8', '#eef1f1', 3, taper=.10, slope=.30, fins=5)
    H.roofgarden(n, -1.00, 1.70, h0+.42, .36, .46, 4)
    top = H.tower_(n, .05, 2.75, h0, .58, .54, 5.0, '#5f9aa8', '#f0f2ef', 5, twist=.85, taper=.22, roundness=.55)
    H.mast(n, .05, 2.75, top, .42)
    a = H.tower_(n, 1.33, 2.15, h0+.36, .40, .44, 3.35, '#6a92b8', '#e8ebe8', 7, fins=4)
    b = H.tower_(n, 2.47, 2.15, h0+.36, .40, .44, 2.75, '#6a92b8', '#e8ebe8', 9, fins=4)
    H.roofgarden(n, 1.33, 2.15, a, .34, .38, 5); H.roofgarden(n, 2.47, 2.15, b, .34, .38, 7)
    n.box((1.90, 2.15, h0+2.35), (.18, .13, .085), '#7fa0b4', 'glass', .01)
    for q in (-1, 1):
        n.box((1.90, 2.15, h0+2.35+q*.09), (.18, .14, .016), '#e8ebe8', 'plaster', .004)
    n.bake()
    n = Net(7)
    H.road(n, [(-4.42, -.30), (-1.8, -.18), (1.2, -.42), (4.42, -.22)], .40, .20)
    H.tram(n, -.2, -.30, .225, .92)
    n.bake()
    car(2.7, -.42, .22, .50, 0, '#d9a63c'); car(-3.1, -.38, .22, .50, pi, '#b8402f')
    fountain(-1.95, -2.55, f(-1.95, -2.5), .62)
    for i, (x, y, h) in enumerate(((-4.05, 2.6, 2.1), (-3.85, 1.0, 1.8), (3.95, 2.7, 2.1), (4.1, 1.1, 1.7), (-3.9, -1.9, 1.6), (-3.8, -3.7, 1.7), (.05, -3.7, 1.5), (4.1, -1.35, 1.6), (.0, .75, 1.2), (3.45, .85, 1.3))):
        tree(x, y, f(x, y), h, ('#5f9a48', '#6fae52', '#4d8840'), i+2)
    bush([(-2.8, -3.9, f(-2.8, -3.9)-.03, .5, 1), (-1.1, -4.0, f(-1.1, -4)-.03, .45, 1), (.55, -1.35, f(.5, -1.3)-.03, .4, 1)], 5, ('#ffffff', '#f0a0b4'))
    person(-.7, -2.3, f(-.7, -2.3), .76, 1); person(-1.0, -3.2, f(-1, -3.2), .74, 3); person(-3.0, -2.6, f(-3, -2.6), .76, 0)


def lot():
    """새끼줄을 두른 빈 땅."""
    from parts import ground, oval, trail, tree
    import houses as H, models as M
    from net import Net
    z = ground(tone='spring', way=trail([(0, -5.2), (.1, -3.8), (0, -2.6)], .42), bare=oval(0, .2, 3.35, 2.45))
    f = lambda x, y: float(np.asarray(z(x, y)))
    n = Net(4)
    H.stakes(n, [(-3.0, -2.0), (3.0, -2.0), (3.0, 2.5), (-3.0, 2.5)], f, gate=(.36, .64))
    n.bake()
    signpost(0, 1.35, f(0, 1.3))
    oldpine(-3.95, 3.3, f(-3.95, 3.3)-.03, 2.4, 6, 1)
    tree(4.05, 3.3, f(4, 3.3), 2.0, ('#5f9a48', '#6fae52', '#4d8840'), 4)
    slabs([(.05, -4.2, f(.05, -4.2)+.02), (.10, -3.5, f(.1, -3.5)+.02), (.04, -2.85, f(0, -2.8)+.02)], r=.30)
    bush([(-3.2, -3.3, f(-3.2, -3.3)-.03, .55, 1), (3.2, -3.4, f(3.2, -3.4)-.03, .55, 1), (3.8, -3.1, f(3.8, -3.1)-.03, .42, 0)], 5, ('#ffffff', '#f0a0b4'))
    pebbles([(-1.9, 1.5, f(-1.9, 1.5), .20, '#b9ac9a'), (-1.55, 1.35, f(-1.5, 1.3), .13, '#a99a8c'), (2.0, .1, f(2, .1), .17, '#bcab98')], 3)


def signpost(x, y, z, text='빈 땅', s=1.0):
    """터를 알리는 나무 팻말."""
    import models as M
    M.board(x, y, z, 1.25*s, .62*s, lambda p, w, h: p.text((w*.5, h*.48), text, font=M.ink(h*.62), fill='#4a3324', anchor='mm'), '#8a5a34', 0, .50*s, '#e9d6ae')


def foundation():
    """집을 새로 지을 때 잠깐 보이는 터파기 마당."""
    from parts import ground, oval
    import houses as H
    from net import Net
    z = ground(tone='spring', bare=oval(0, .1, 4.0, 3.5))
    f = lambda x, y: float(np.asarray(z(x, y)))
    n = Net(5)
    h = f(0, 0)
    H.stakes(n, [(-3.1, -2.3), (3.1, -2.3), (3.1, 2.7), (-3.1, 2.7)], f)
    for a, b in (((-2.3, -1.5), (2.3, -1.5)), ((-2.3, .2), (2.3, .2)), ((-2.3, 1.9), (2.3, 1.9)), ((-2.3, -1.5), (-2.3, 1.9)), ((0, -1.5), (0, 1.9)), ((2.3, -1.5), (2.3, 1.9))):   # 기초 도랑에 부은 돌띠
        c, e = np.array(a, float), np.array(b, float)
        m, L = (c+e)/2, np.abs(e-c)/2
        n.box((m[0], m[1], h+.03), (max(L[0], 0)+.17, max(L[1], 0)+.17, .06), '#a89e90', 'granite', .02)
    H.bricks(n, -1.75, .75, h+.02, 5, 4); H.timbers(n, 1.15, .72, h+.02, 1.5, 4); H.barrow(n, 1.2, -.75, h+.02, 1.1)
    n.ball((-1.15, -.75, h-.02), (.62, .50, .34), '#c9a878', 'soil', 20)
    n.rods([(-.75, -.55, h+.10)], [(-.45, -.35, h+.95)], .022, '#a8773f', 'wood', 7)
    n.box((-.78, -.57, h+.08), (.08, .02, .12), '#8f979c', 'iron', .01, rz=.6)
    n.bake()


def WOOD_():
    return glaze('wood', .5, .25, .1, bump=.25, bscale=9)


def build(t, north=False):
    n = {o.name for o in bpy.data.objects}
    (lot, hanok, apartment, newtown, foundation)[t]()
    if north and t > 1:                                          # 윗줄은 이름표를 가리지 않게 키를 낮춘다
        for o in bpy.data.objects:
            if o.name in n or o.type != 'MESH' or o['ground']:
                continue
            v = np.empty(len(o.data.vertices)*3, np.float32)
            o.data.vertices.foreach_get('co', v)
            v = v.reshape(-1, 3)
            if v[:, 2].max()*o.scale[2] > 3.2:
                o.data.transform(Matrix.Diagonal((.86, .86, .70, 1)))
