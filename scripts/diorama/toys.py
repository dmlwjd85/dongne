"""여러 도시가 함께 쓰는 작은 인형들. 모두 받침에 붙어 서는 통통한 모양이다."""
from clay import *

C = Clay
SKIN = '#ffd3b0'


def put(ob, x, y, z, rz=0.0, s=1.0):
    ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    return ob


def bead(pts, r, color='#2a2026'):
    """눈처럼 반짝이는 작은 구슬."""
    g = C(.0, 0)
    for p in pts:
        g.add(C.ell(p, r), color)
    return g.bake(max(.010, (r if np.isscalar(r) else max(r))/4.5), glaze('bead', .08, 1.0, 0, bump=0, dirt=0))


def doll(x, y, z, s=1.0, coat='#e8604c', hat='#fff3dc', scarf='#ffd25c', hair='#5b3a2a', rz=0.0, wave=0, seed=1):
    """목도리를 두른 못난이 인형. 키는 1에 맞춘다. 얼굴은 -Y를 본다."""
    g = C(.05, .004, seed)
    g.add(C.spun((0, 0, 0), [(0, .27), (.12, .29), (.34, .22), (.50, .15)]), coat)
    for q in (-1, 1):
        up = wave == q or wave == 2
        g.add(C.cap((q*.15, 0, .40), (q*(.36 if up else .27), -.06, .62 if up else .22), .075, .06), coat, .05)
        g.add(C.ell((q*(.385 if up else .275), -.07, .665 if up else .17), .062), SKIN, .02)
        g.add(C.ell((q*.12, -.09, .02), (.10, .13, .06)), '#6a4a3a', .02)
    g.add(C.ell((0, 0, .70), (.245, .225, .225)), SKIN, .02)
    g.add(C.ell((0, .05, .745), (.262, .225, .225)), hair, .01)
    g.add(C.ell((0, .02, .84), (.255, .235, .165)), hat, .02)
    g.add(C.hoop((0, .015, .785), .225, .055, (-.18, 0, 0)), hat, .02)
    g.add(C.ell((0, .03, 1.015), .075), scarf, .02)
    g.add(C.hoop((0, 0, .50), .165, .072), scarf, .02)
    g.add(C.cap((.07, -.19, .47), (.10, -.23, .27), .05, .06), scarf, .03)
    for q in (-1, 1):
        g.dab(C.ell((q*.135, -.20, .645), (.055, .07, .036)), '#ff9b8f', .02)
    a = g.bake(.026)
    b = bead([(-.082, -.219, .695), (.082, -.219, .695)], .025)
    for o in (a, b):
        put(nod(o, .52, .52), x, y, z, rz, s)


def daisies(pts, seed=1):
    """풀밭에 박힌 작은 꽃과 토끼풀."""
    rr = random.Random(seed)
    g = C(.02, 0, seed)
    for x, y, z in pts:
        k = rr.randrange(3)
        c = ('#fffdf4', '#ffc2cf', '#fffdf4')[k]
        for j in range(5):
            b = j*2*pi/5+x
            g.add(C.ell((x+.075*math.cos(b), y+.075*math.sin(b), z+.035), (.062, .062, .04)), c)
        g.add(C.ell((x, y, z+.06), .048), '#ffc531', .005)
    g.bake(.024)


def gull(x, y, z, s=1.0, rz=0.0):
    """동글납작 앉아 있는 갈매기."""
    g = C(.06, .004)
    g.add(C.ell((0, .05, .22), (.21, .29, .20)), '#fffdf6')
    g.add(C.ell((0, -.13, .42), .155), '#fffdf6')
    for q in (-1, 1):
        g.add(C.ell((q*.17, .10, .25), (.07, .25, .14), (0, 0, q*.12)), '#aebfcd', .02)
        g.dab(C.ell((q*.19, .33, .25), (.12, .09, .14)), '#4a5563', .02)
        g.add(C.cap((q*.07, 0, .06), (q*.07, -.03, .0), .03, .045), '#ff9d3d', .02)
    g.add(C.cap((0, -.26, .40), (0, -.36, .375), .045, .022), '#ffb53d', .02)
    for o in (g.bake(.024), bead([(-.085, -.255, .455), (.085, -.255, .455)], .026)):
        put(nod(o, .32, .35), x, y, z, rz, s)


def pine(x, y, z, h=1.7, seed=1, lean=.25):
    """몽글몽글한 소나무. 뭉게구름 같은 잎덩이가 층층이 얹힌다."""
    rr = random.Random(seed)
    top = (lean*h*.62, 0, h*.66)
    g = C(.10, .012, seed)
    g.add(C.rope([(0, 0, -.1), (lean*.10*h, .02, h*.22), (lean*.42*h, -.02, h*.46), top], [.15, .115, .10, .08]), '#a9694a')
    g.add(C.cap((lean*.30*h, 0, h*.38), (-.24*h, -.03, h*.50), .07, .05), '#a9694a')
    for a in range(5):
        an = a*2*pi/5+.3
        g.add(C.cap((0, 0, .02), (.20*math.cos(an), .20*math.sin(an), -.03), .07, .045), '#955a40', .08)
    g.bake(.034, glaze('wood', .5, .25, .1, bump=.25, bscale=9))
    f = C(.07, .014, seed+3)
    pads = [(top[0], top[1], h*.80, .46, .30), (-.24*h, -.04, h*.60, .34, .22), (top[0]+.30*h*.6, .03, h*.66, .30, .20)]
    cols = ('#4fa567', '#5fb873', '#439a5e')
    for i, (a, b, c, r, t) in enumerate(pads):
        r, t = r*h/1.7, t*h/1.7
        f.add(C.ell((a, b, c), (r, r*.86, t)), cols[i], .10)
        n = 9 if i == 0 else 7
        for k in range(n):
            an = 2*pi*k/n+rr.uniform(-.1, .1)
            f.add(C.ell((a+r*.80*math.cos(an), b+r*.68*math.sin(an), c-t*.18+rr.uniform(-.02, .03)), r*rr.uniform(.34, .42)), cols[(i+k) % 3], .05)
        for k in range(4):
            an = 2*pi*k/4+.6
            f.add(C.ell((a+r*.36*math.cos(an), b+r*.32*math.sin(an), c+t*.55), r*.36), '#74c983', .06)
    f.bake(.034, glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13))
    for o in list(bpy.context.scene.objects)[-2:]:
        put(o, x, y, z)


def puffs(pts, seed=1, cols=('#ffd83d', '#ffe467', '#ffc928'), stem='#58a84f', r=.15):
    """유채꽃: 초록 방석 위에 얹힌 노란 꽃송이."""
    rr = random.Random(seed)
    g, f = C(.06, .01, seed), C(.035, .004, seed)
    for x, y, z in pts:
        g.add(C.ell((x, y, z+.05), (.27, .27, .21)), stem)
        for k in range(3):
            a = 2*pi*k/3+rr.uniform(-.4, .4)
            q = (x+.15*math.cos(a), y+.13*math.sin(a), z+.25+rr.uniform(0, .07))
            c = cols[rr.randrange(len(cols))]
            f.add(C.ell(q, r*.62), c)
            for j in range(5):
                b = a+j*2*pi/5
                f.add(C.ell((q[0]+r*.62*math.cos(b), q[1]+r*.62*math.sin(b), q[2]+.01), r*.50), c)
            f.add(C.ell((q[0], q[1], q[2]+r*.48), r*.34), '#ff9a2b', .006)
    g.bake(.04, glaze('leaf', .55, .22, .2, felt=.35, bump=.35, bscale=13))
    f.bake(.026)


def pebbles(items, seed=1, k=.05):
    """빵처럼 둥근 갯바위. items: (x, y, z, r, 색)"""
    rr = random.Random(seed)
    g = C(k, .022, seed)
    for x, y, z, r, c in items:
        g.add(C.ell((x, y, z), (r*rr.uniform(.95, 1.18), r*rr.uniform(.82, 1.0), r*rr.uniform(.72, .92)), (rr.uniform(-.25, .25), rr.uniform(-.25, .25), rr.uniform(0, 3))), c)
    return g.bake(.036, glaze('stone', .42, .4, .12, bump=.22, bscale=7))


def boat(x, y, z, s=1.0, rz=0.0, hull='#ff7a5c', trim='#fff6e6', cabin='#fff6e6', roof='#4fb7c5'):
    """바가지처럼 통통한 고깃배."""
    g = C(.05, .006, 2)
    hullf, lo, hi = C.ell((0, 0, .26), (.95, .46, .40))

    def cup(p):
        return np.maximum(hullf(p), p[..., 2]-.36-.16*np.clip(p[..., 0], -1, 1)**2)
    g.add((cup, lo, hi), hull)
    g.cut(C.ell((-.05, 0, .47), (.74, .33, .24)), None, .05)
    g.dab(C.brick((0, 0, .50), (1.2, .8, .115), .02), trim, .02)
    g.dab(C.ell((-.05, 0, .40), (.72, .315, .20)), '#d99a62', .03)
    g.add(C.brick((-.28, 0, .47), (.23, .21, .24), .07), cabin, .03)
    g.add(C.brick((-.28, 0, .74), (.30, .28, .065), .06), roof, .02)
    for q in (-1, 1):
        g.dab(C.brick((-.28, q*.22, .56), (.11, .06, .075), .03), '#6fd0dc', .012)
    g.dab(C.brick((-.05, 0, .56), (.06, .11, .075), .03), '#6fd0dc', .012)
    g.add(C.cap((.38, 0, .28), (.38, 0, .98), .045, .035), '#c98a55', .03)
    g.add(C.cap((.40, 0, .92), (.62, 0, .84), .075, .012), '#ffd25c', .02)
    for i, c in enumerate(('#ffd25c', '#fff6e6', '#ffd25c')):
        g.add(C.ell((.10+i*.24, -.415+.035*i, .34+.02*i), .075), c, .015)
    put(g.bake(.030), x, y, z, rz, s)


def tiger(x, y, z, s=1.0, rz=0.0, scarf='#e8504a'):
    """호랑이 꼬리 땅의 아기 호랑이. 앞발을 모으고 앉아 긴 꼬리를 앞으로 말았다."""
    O, W_, K = '#ffa63f', '#fff3df', '#5a3426'
    g = C(.10, .005, 4)
    g.add(C.ell((0, .10, .36), (.36, .33, .38)), O)
    g.add(C.ell((0, -.10, .36), (.24, .20, .27)), W_, .08)
    for q in (-1, 1):
        g.add(C.ell((q*.29, -.02, .17), (.17, .24, .17)), O, .06)
        g.add(C.ell((q*.13, -.27, .09), (.115, .13, .09)), W_, .05)
        g.add(C.cap((q*.15, -.10, .42), (q*.13, -.24, .12), .10, .095), O, .06)
    g.add(C.ell((0, -.05, .92), (.43, .37, .35)), O, .05)
    g.add(C.ell((0, -.30, .81), (.23, .15, .145)), W_, .06)
    for q in (-1, 1):
        g.add(C.ell((q*.30, .02, 1.22), (.135, .085, .135)), O, .05)
        g.add(C.ell((q*.30, -.045, 1.215), (.080, .05, .080)), '#ffc7b8', .02)
        g.dab(C.ell((q*.295, -.33, .80), (.085, .12, .055)), '#ff9080', .025)
        for i, (a, b, c) in enumerate(((.40, .92, .05), (.415, .82, .045), (.36, 1.03, .045))):      # 볼 줄무늬
            g.dab(C.cap((q*(a-.09), -.22, b), (q*(a+.06), .02, b+.02), .012, c*.8), K, .012)
        for i, (b, c) in enumerate(((.50, .04), (.36, .045), (.22, .04))):                          # 등줄무늬
            g.dab(C.cap((q*.24, .02, b), (q*.42, .20, b+.04), .012, c), K, .012)
        g.dab(C.cap((q*.085, -.32, 1.12), (q*.10, -.16, 1.27), .010, .035), K, .012)
    g.dab(C.cap((0, -.36, 1.08), (0, -.12, 1.32), .012, .042), K, .012)
    g.add(C.ell((0, -.445, .865), (.055, .035, .038)), '#ff8a8a', .01)
    for q in (-1, 1):
        g.dab(C.rope([(0, -.45, .81), (q*.045, -.45, .765), (q*.10, -.43, .785)], .013), K, .008)
    t = C.rope([(.10, .40, .14), (.42, .34, .12), (.60, .06, .12), (.50, -.26, .12), (.24, -.43, .13), (.02, -.47, .19)], [.09, .09, .09, .088, .085, .092])
    g.add(t, O, .03)
    for p, q in (((.55, .20, .12), .075), ((.585, -.08, .12), .07), ((.40, -.34, .13), .065), ((.21, -.44, .14), .06)):
        g.dab(C.ell(p, (q*.55 if p[0] < .5 else .14, q*.55 if p[0] > .5 else .14, .16)), K, .012)
    g.dab(C.ell((.02, -.47, .19), .105), K, .02)
    g.add(C.hoop((0, -.03, .60), .245, .085, (-.10, 0, 0)), scarf, .015)
    g.add(C.cap((-.13, -.27, .56), (-.19, -.33, .33), .065, .08), scarf, .03)
    a = g.bake(.022, glaze('toy', .34, .5, .18, bump=.06))
    b = bead([(-.155, -.398, .925), (.155, -.398, .925)], (.045, .03, .056))
    c = bead([(-.142, -.432, .948), (.168, -.432, .948)], .014, '#ffffff')
    for o in (a, b, c):
        put(nod(o, .64, .50), x, y, z, rz, s)
