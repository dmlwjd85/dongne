"""이야기 칸에 두루 쓰는 덩이. 자른 단면, 띠, 뱀과 용의 몸통, 닭, 말풍선 구름."""
from cities.folk import *
from cities.more import clouds, lanterns, butterflies, sunball, MAPLE
from cities.corners import firework
from charm import hanbok, moon, peak
from cities.chungju import (shift, frame_, stone_tower, vapor, cascade, punt, S_ferry, starlink, cheongsa, signstone, zelkova, banner, guard, notes, bluff, rainbow,
                            jige, paeraengi, sacks, porter, drumstand, telescope_, otter, spire)
from cities.jecheon import hangbridge, gondola, hiker, bonfire, heart, ripple, soaked, crates, ricerows, bluedragon, goral, swing, cosmos, phoenix
from cities.sejong import moonbear, bell, cloudsea, flagcloth, rays, bookstack, scrollroll, puppydog, bigtiger, archer, scientist, desk, paddle


from cities.chungju import turtle_stone, pheasant, stele4


def prism(P, y0, y1, r=.10):
    """(x, z) 다각형을 앞뒤로 늘인 덩이. 흙이나 물을 칼로 자른 단면에 쓴다."""
    P = [tuple(map(float, p)) for p in P]
    a, b = np.min(P, 0), np.max(P, 0)
    yc, h = (y0+y1)/2, (y1-y0)/2-r

    def f(p):
        d = poly(p[..., 0], p[..., 2], P)+r
        e = np.abs(p[..., 1]-yc)-h
        return np.sqrt(np.maximum(d, 0)**2+np.maximum(e, 0)**2)+np.minimum(np.maximum(d, e), 0)-r
    return f, np.array((a[0], y0, a[1]), np.float32), np.array((b[0], y1, b[1]), np.float32)


def ribbon(P, w, h, g, c, k=.01, n=8):
    """바닥에 깔린 납작한 띠. 가운데 선의 점과 방향을 돌려준다."""
    L = rounded_line(P, n, False)
    out = []
    for i in range(len(L)-1):
        a, b = np.array(L[i], float), np.array(L[i+1], float)
        d = b-a
        l = np.hypot(*d) or 1e-6
        out.append((a, d/l))
        g.add(C.brick(((a[0]+b[0])/2, (a[1]+b[1])/2, h), (l/2+w*.18, w, .05), .03, (0, 0, math.atan2(d[1], d[0]))), c, k)
    return out


def serpent(P, rs, c, belly, pat=None, seed=1, step=.032, m=None, head=None, rz=0.0, s=1.0, at_=(0, 0, 0), each=2):
    """점들을 잇는 통통한 긴 몸. P: 꼬리에서 머리까지, rs: 굵기. 등에 pat 무늬를 준다."""
    P = [np.array(p, float) for p in P]
    n = len(P)
    t = np.linspace(0, 1, n)
    T = np.linspace(0, 1, n*4)
    Q = np.stack([np.interp(T, t, [p[i] for p in P]) for i in range(3)], -1)
    ker = np.hanning(7); ker /= ker.sum()
    Q = np.stack([np.convolve(np.pad(Q[:, i], 3, 'edge'), ker, 'valid') for i in range(3)], -1)
    R_ = np.interp(T, np.linspace(0, 1, len(rs)), rs)
    g = C(.03, .004, seed)
    g.add(C.rope([tuple(q) for q in Q], [float(r) for r in R_]), c)
    for i in range(1, len(Q)-1, each):                           # 배와 등무늬
        q, r = Q[i], R_[i]
        g.dab(C.ell((q[0], q[1]-.1*r, q[2]-r*.95), (r*1.0, r*1.0, r*.55)), belly, .03)
        if pat and (i//each) % 2 == 0:
            g.dab(C.ell((q[0], q[1], q[2]+r*.85), (r*.52, r*.52, r*.50)), pat, .02)
    for sh, col, *k in head or ():
        g.add(sh, col, *k)
    return g, Q


def smileface(z, y=-.42, w=.17, c=DRK, cheek=PNK):
    """눈웃음과 볼, 입. 돌이나 나무, 해에도 얹는다."""
    L = [(R([(q*w-.10, y, z), (q*w, y-.02, z+.09), (q*w+.10, y, z)], .036), c, .006) for q in (-1, 1)]
    L += [(E((q*(w+.14), y+.04, z-.14), (.09, .06, .06)), cheek, .015) for q in (-1, 1)]
    return L+[(R([(-.13, y-.01, z-.18), (0, y-.03, z-.26), (.13, y-.01, z-.18)], .036), '#b8443c', .006)]


def rooster(x, y, z, s=1.0, rz=0.0, c=('#e8742e', '#c8402f', '#2f6f5a'), fly=True):
    """수탉. 머리는 -X, 몸을 조금 튼 옆모습."""
    L = [(E((.10, 0, .95), (.62, .46, .50), (0, -.35, 0)), c[0]), (R([(-.25, 0, 1.20), (-.50, 0, 1.65), (-.56, 0, 1.95)], [.36, .27, .24]), '#ffb53d', .08), (E((-.58, 0, 2.02), (.27, .25, .26)), c[0], .04),
         (R([(-.80, 0, 2.02), (-1.06, 0, 1.94)], [.10, .025]), '#ffc93c', .01)]
    L += [(E((-.62+.17*i, 0, 2.28+.05*(1-abs(i-1))), (.12, .07, .16)), '#e2322e', .02) for i in range(3)]
    L += [(E((-.78, q*.07, 1.78), (.07, .06, .14)), '#e2322e', .01) for q in (-1, 1)]
    for i, a in enumerate((.35, .75, 1.15, 1.55)):               # 꼬리깃
        L += [(R([(.55, 0, 1.15), (.80+.30*math.cos(a), .05*(i-1.5), 1.35+.55*math.sin(a)), (1.10+.42*math.cos(a), .10*(i-1.5), 1.45+.62*math.sin(a)-.25*(a < .8)), (1.35+.28*math.cos(a), .14*(i-1.5), 1.20+.45*math.sin(a))], [.16, .15, .13, .06]), (c[2], '#3f8f78')[i % 2], .02)]
    for q in (-1, 1):
        up = .55 if fly else -.05
        L += [(R([(-.05, q*.36, 1.12), (.22, q*(.80 if fly else .48), 1.15+up*.8), (.62, q*(1.02 if fly else .50), 1.05+up)], [.23, .24, .10]), c[1], .03)]
        L += [(R([(.05, q*.18, .55), (-.05-.22*q*fly, q*.20, .30), (-.10-.22*q*fly, q*.20, .06)], .07), '#ffc93c', .02)]
        L += [(R([(-.30-.22*q*fly, q*(.20+e*.10), .05), (-.08-.22*q*fly, q*.20, .07)], .045), '#ffc93c', .01) for e in (-1, 0, 1)]
    blob(L, x, y, z, s, rz, [(E((-.72, q*.20, 2.10), (.075, .07, .085)), DRK, .005) for q in (-1, 1)]+[(E((-.745, q*.235, 2.135), (.025, .03, .03)), WHT, .004) for q in (-1, 1)])


def hen(x, y, z, s=1.0, rz=0.0, c='#fff6e6'):
    """암탉과 같은 모양의 작은 닭."""
    L = [(E((.05, 0, .62), (.52, .42, .46)), c), (E((-.36, 0, 1.12), (.30, .28, .30)), c, .08), (E((.50, 0, .85), (.22, .15, .28), (0, .5, 0)), c, .06), (R([(-.62, 0, 1.12), (-.82, 0, 1.06)], [.08, .02]), '#ffc93c', .01), (E((-.36, 0, 1.44), (.14, .06, .11)), '#e2322e', .02), (E((-.60, 0, .94), (.05, .06, .10)), '#e2322e', .01)]
    L += [(E((.10, q*.38, .66), (.32, .10, .24)), c, .02) for q in (-1, 1)]+[(K((.05, q*.15, .25), (.02, q*.15, .04), .055), '#ffc93c', .02) for q in (-1, 1)]
    blob(L, x, y, z, s, rz, [(E((-.50, q*.21, 1.19), (.05, .06, .06)), DRK, .005) for q in (-1, 1)])


def kid(x, y, z, s=1.0, rz=0.0, coat='#4f94d0', low='#fff3dc', arms=0, hair='#4a342c', cap_=None, girl=False, **k):
    """요즘 아이. 모자나 양 갈래 머리를 한다."""
    more = list(k.pop('more', ()))
    if girl:
        more += [(E((q*.46, .16, 1.50), (.15, .15, .19)), hair, .03) for q in (-1, 1)]+[(E((q*.42, .10, 1.62), (.07, .07, .07)), '#ff6f8f', .01) for q in (-1, 1)]
    if not cap_:                                                 # 앞머리
        more += [(E((q*.17, -.20, 1.94), (.24, .20, .14), (.3, q*.35, 0)), hair, .03) for q in (-1, 1)]
    hat = (lambda h: [(E((0, .02, h+.24), (.47, .42, .24)), cap_, .01), (E((0, -.34, h+.17), (.30, .24, .05)), cap_, .02)]) if cap_ else None
    folk(x, y, z, s, rz, coat, low, arms=arms, hair=hair, hat=hat, more=more, happy=True, **k)


def thought(x, y, z, s=1.0, w=1.5, h=1.0, c='#ffffff'):
    """꿈을 담은 말풍선 구름. 가운데 앞면에 무엇이든 얹는다."""
    g = C(.10, .004, 2)
    g.add(C.ell((x, y, z), (w*s, .20*s, h*s)), c)
    for i in range(11):
        a = 2*pi*i/11
        g.add(C.ell((x+w*.92*s*math.cos(a), y, z+h*.92*s*math.sin(a)), (.42*s, .22*s, .38*s)), c)
    g.bake(.036, glaze('cloud', .6, .2, .3, felt=.3, bump=.05))


def pup(x, y, z, s=1.0, rz=0.0, c='#4fb0a0', b='#fff0c8', m='#ffb53d', up=1.0, k=0):
    """물이나 구름에서 몸을 일으킨 새끼 용. 동글동글한 머리에 작은 뿔과 수염. 앞(-Y)을 본다."""
    q = (-1) ** k
    P = [(q*.55, .55, -.25), (q*.75, .35, .35*up), (q*.30, .20, .75*up), (-q*.10, .10, 1.05*up), (0, .02, 1.45*up)]
    h = 1.72*up
    L = [(E((0, -.08, h), (.40, .38, .34)), c, .08), (E((0, -.38, h-.08), (.27, .22, .19)), c, .06), (E((0, -.40, h-.17), (.24, .20, .10)), b, .04)]
    for p in (-1, 1):
        L += [(R([(p*.18, .06, h+.26), (p*.30, .14, h+.50), (p*.24, .16, h+.68)], [.07, .06, .035]), '#ffd25c', .01), (E((p*.38, .06, h+.08), (.17, .06, .10), (0, -p*.5, 0)), m, .02),
              (R([(p*.14, -.56, h-.06), (p*.40, -.62, h-.02), (p*.52, -.58, h+.12)], [.035, .03, .02]), '#ffd25c', .01), (E((p*.11, -.55, h+.02), (.055, .05, .05)), c, .02)]
    L += [(E((0, .24, h+.22-.16*i), (.12, .16, .13)), m, .03) for i in range(3)]
    g, Q = serpent(P, [.10, .24, .29, .27, .24], c, b, m, 2, .032/max(.7, min(1.6, s)), None, L, rz, s, (x, y, z), 2)
    ob_ = []
    for p in (-1, 1):
        g.dab(E((p*.17, -.36, h+.10), (.075, .07, .095)), DRK, .005); g.dab(E((p*.17-.025, -.42, h+.135), (.03, .04, .035)), WHT, .004); g.dab(E((p*.27, -.36, h-.04), (.075, .07, .05)), PNK, .012)
    g.dab(R([(-.12, -.58, h-.14), (0, -.61, h-.18), (.12, -.58, h-.14)], .02), '#a8443c', .006)
    return put(g.bake(.030/max(.7, min(1.6, s)), TOY()), x, y, z, rz, s)


def bigbell(x, y, z, s=1.0, c='#7fa58c', d='#5b8068', g_='#e8c060'):
    """용이 고리를 문 청동 범종. 젖꼭지 무늬와 연꽃 당좌가 있다."""
    g = C(.03, .008, 4)
    g.add(C.spun((0, 0, 0), [(0, .92), (.18, .95), (.9, .92), (1.5, .84), (1.95, .62), (2.06, .20)]), c)
    g.cut(C.spun((0, 0, -.1), [(0, .78), (.5, .76)]), '#4a5f52', .02)
    for h, r in ((.10, .955), (.26, .955), (1.42, .87)):
        g.add(C.hoop((0, 0, h), r, .045), g_, .01)
    for i in range(12):
        a = 2*pi*i/12
        g.dab(C.ell((.96*math.cos(a), .96*math.sin(a), .18), (.10, .10, .05)), g_, .01)
    for q in (-1, 1):                                            # 유곽과 유두
        for i in range(3):
            for j in range(3):
                a = -pi/2+q*(.32+.20*i)
                r = .90-.03*j
                g.add(C.ell((r*math.cos(a), r*math.sin(a), 1.02+.16*j), (.055, .055, .055)), g_, .01)
    g.dab(C.ell((0, -.93, .62), (.24, .14, .24)), g_, .01)
    for i in range(8):
        g.dab(C.ell((.13*math.cos(pi*i/4), -.95, .62+.13*math.sin(pi*i/4)), (.045, .12, .045)), d, .008)
    g.add(C.rope([(-.34, 0, 2.02), (-.30, 0, 2.34), (0, 0, 2.48), (.30, 0, 2.34), (.34, 0, 2.02)], .11), d, .04)
    g.add(C.ell((-.36, -.02, 2.14), (.17, .15, .14)), d, .03)
    put(g.bake(.030/max(.7, min(1.6, s)), glaze('bronze', .30, .8, .06, bump=.05)), x, y, z, 0, s)


def birch(pts, seed=1, cols=('#a8cf5a', '#c2dd74', '#8fbd48')):
    """하얀 줄기에 검은 무늬가 있는 자작나무."""
    rr = random.Random(seed)
    g, l = C(.01, .006, seed), C(.03, .05, seed)
    for i, (x, y, z, h) in enumerate(pts):
        a = rr.uniform(-.10, .10)
        g.add(C.rope([(x, y, z), (x+a*.5, y, z+h*.5), (x+a, y, z+h*.92)], [.115, .10, .06]), '#fffaf0')
        for j in range(5):
            g.dab(C.ell((x+a*j/5+(-1)**j*.05, y-.10, z+h*(.10+.14*j)), (.075, .08, .028)), '#4a4048', .006)
        for j in range(7):
            q = rr.random()*6.3
            l.add(C.ell((x+a+.30*math.cos(q), y+.26*math.sin(q), z+h*(.66+.055*j)), (.34-.025*j, .32-.025*j, .26)), cols[(i+j) % 3], .06)
    g.bake(.030, TOY()); l.bake(.040, LEAF())
