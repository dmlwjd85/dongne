"""찬스 칸과 세금 칸. 모든 도시가 함께 쓰고 자라지 않는다."""
from parts import *

CREAM = ('#e9d5ae', '#f6e8c8', '#dcc59a', '#fbf1d8')


def stand(ob_lean, turn, x, y, z):
    """세워 빚은 것(앞이 -Y)을 turn만큼 갸웃하고 뒤로 기대어 (x, y, z)에 세운다."""
    M = np.array(Matrix.Rotation(-ob_lean, 3, 'X') @ Matrix.Rotation(turn, 3, 'Y'))
    return lambda p: p @ M.T+np.array((x, y, z))


def frame(w, h, r=.4, n=6):
    P = []
    for cx, cz, a0 in ((w-r, h-r, 0), (-w+r, h-r, pi/2), (-w+r, -h+r, pi), (w-r, -h+r, 1.5*pi)):
        P += [(cx+r*math.cos(a0+a), 0, cz+r*math.sin(a0+a)) for a in np.linspace(0, pi/2, n)]
    return P+P[:1]


def star(x, y, z, s, color, turn=0.0):
    g = C(.10, .004, 3)
    for k in range(5):
        a = pi/2+turn+2*pi*k/5
        g.add(C.cap((0, 0, 0), (.62*s*math.cos(a), 0, .62*s*math.sin(a)), .26*s, .11*s), color, .10*s)
    g.bake(.03, TOY(), warp=stand(.55, 0, x, y, z))


def confetti(seed, n, clear):
    rr = random.Random(seed)
    g = C(.0, 0)
    k = 0
    while k < n:
        x, y = rr.uniform(-4.3, 4.3), rr.uniform(-4.3, 4.3)
        if clear(x, y):
            g.add(C.ell((x, y, .22), (.13, .13, .09)), ('#ff6f59', '#ffc531', '#4fb7c5', '#8fcf6a', '#e88fc0')[k % 5])
            k += 1
    g.bake(.03, TOY())


def chance():
    ground(pave=lambda x, y: np.full(np.shape(x), -9, np.float32), pave_col=CREAM)
    for x, y, turn, c, edge, face in ((-1.2, .95, -.30, '#cf463a', '#8f2b2a', False), (.8, -.1, .15, '#218aa1', '#14586a', True)):
        up = stand(.62, turn, x, y, 2.55)
        g = C(.03, .008, 5)
        g.add(C.brick((0, 0, 0), (2.15, .22, 2.9), .21), edge)
        g.dab(C.brick((0, -.2, 0), (2.02, .14, 2.77), .10), c, .02)
        g.bake(.036, TOY(), warp=up)
        g = C(.03, .006, 5)
        g.add(C.rope([(a, -.22, b) for a, _, b in frame(1.74, 2.49)], .085), '#ffcf62', .02)
        if face:
            g.add(C.rope([(.98*math.cos(a), -.26, .86+.90*math.sin(a)) for a in np.linspace(pi*.98, -pi*.30, 16)]+[(.07, -.26, -.32), (0, -.26, -.86)], .35), '#fff6da', .03)
            g.add(C.ell((0, -.26, -1.66), .41), '#fff6da', .02)
        g.bake(.036, TOY(), warp=up)
    star(-3.35, -2.35, .75, 1.35, '#ffc531', .2)
    star(3.45, -3.05, .62, 1.05, '#ff7f62', -.2)
    star(3.75, 2.9, .62, .95, '#ffc531', .1)
    confetti(4, 22, lambda x, y: y < -2.6 and abs(x) < 4.2 or abs(x) > 3.6)


def coin(warp=None, R=2.6, h=.28):
    g = C(.03, .008, 2)
    g.add(C.disc((0, 0, 0), R, h, .16), '#e08a1e')
    g.dab(C.disc((0, -h, 0), R*.985, .13, .02), '#ffc32e', .03)
    g.add(C.hoop((0, -h-.01, 0), R*.86, .10, (pi/2, 0, 0)), '#ffe07a', .03)
    g.add(C.hoop((0, 0, 0), R, .20, (pi/2, 0, 0)), '#f5a524', .06)
    y, ink = -h-.04, '#9a4a12'
    g.add(C.rope([(-1.38, y, 1.12), (-.72, y, -1.12), (0, y, .80), (.72, y, -1.12), (1.38, y, 1.12)], .24), ink, .03)
    for z in (.36, -.30):
        g.add(C.cap((-1.68, y, z), (1.68, y, z), .15), ink, .03)
    g.bake(.036, glaze('coin', .24, .9, .10, bump=.06), warp=warp)


def tax():
    ground(pave=lambda x, y: np.full(np.shape(x), -9, np.float32), pave_col=CREAM)
    coin(stand(.62, .10, .15, .6, 2.55))
    g = C(.02, .006, 4)
    rr = random.Random(3)
    for x, y, n in ((-3.05, -2.35, 5), (-1.55, -3.15, 3), (3.15, -2.55, 4), (3.55, 2.7, 6), (-3.75, 1.9, 4)):
        for k in range(n):
            u, v = x+rr.uniform(-.09, .09), y+rr.uniform(-.09, .09)
            g.add(C.disc((u, v, .36+.33*k), .78, .155, .10, 2), ('#ffc32e', '#f2a51f')[k % 2], .015)
        g.add(C.hoop((u, v, .36+.33*k+.16), .52, .06), '#ffe588', .02)
    g.bake(.034, glaze('coin', .24, .9, .10, bump=.06))
    confetti(8, 12, lambda x, y: -2.6 > y and -.4 < x < 2.2 or abs(x) > 4.0 and abs(y) < 1.2)
