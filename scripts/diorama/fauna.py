"""짐승과 새, 물고기. 실제 뼈대와 비율을 따르고 털과 깃은 재질로 살린다.

옛 소품(sigs.py, place.py, charm.py)과 이름과 자리, 크기가 같다. 네 발 짐승은 머리가 -X, 앉은 짐승과 새는 얼굴이 -Y를 본다.
"""
from toys import *
from net import fuzz
from figures import bend, moved, scaled, mul, mixt

E, K, R, S, H, O = C.ell, C.cap, C.rope, C.spun, C.hoop, C.disc
LIN = np.linspace


def spun_(sh, rot, c=(0, 0, 0)):
    """점 c를 축으로 모양을 돌린다. rot은 (rx, ry, rz)."""
    f, lo, hi = sh
    M = np.array(Matrix.Rotation(rot[2], 3, 'Z') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[0], 3, 'X'), np.float32)
    c = np.array(c, np.float32)
    q = np.array([(a, b, d) for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for d in (lo[2], hi[2])], np.float32)-c
    q = q @ M.T
    return (lambda p: f((p-c) @ M+c)), q.min(0)+c, q.max(0)+c


def squash(sh, ky, y=0.0):
    """옆(y)으로 납작하게."""
    f, lo, hi = sh
    k = np.array((1, 1/ky, 1), np.float32)
    o = np.array((0, y, 0), np.float32)
    return (lambda p: f((p-o)*k+o)*ky), (lo-o)*(1, ky, 1)+o, (hi-o)*(1, ky, 1)+o


def eye_(D_, x, y, z, r=.022, iris='#3a2414', ring=None, rk=1.0):
    """번들거리는 눈."""
    for q in (-1, 1):
        if ring:
            D_.append((E((q*x*(1+.10*(rk-1)), y, z-r*.45*(rk-1)), (r*1.5*rk, r*2.2*rk, r*1.35*rk*1.12)), ring, .004, None))
        D_ += [(E((q*x, y, z), (r, r*2.2, r)), iris, .002, 'bead'), (E((q*x, y, z), (r*.62, r*2.2, r*.72)), '#0e0b0c', .002, 'bead'), (E((q*x-r*.30, y, z+r*.42), (r*.26, r*2.4, r*.26)), '#ffffff', .001, None)]


def mug(sp):
    """짐승의 머리. 가운데가 원점, 얼굴은 -Y."""
    c, b, mz = sp['c'], sp.get('belly', '#efe6d8'), sp.get('muz') or sp.get('belly', '#efe6d8')
    a, d, h = sp['skull']
    ml, m0, m1 = sp['muzzle']
    f = sp.get('kind', 'fur')
    L, D_ = [(E((0, 0, 0), (a, d, h)), c, .02, f)], []
    y1 = -d*.55-ml
    L.append((squash(K((0, -d*.40, -h*.20), (0, y1, -h*sp.get('dip', .42)), m0, m1), 1.0), c, .05, f))
    L.append((E((0, y1+m1*.25, -h*sp.get('dip', .42)-m1*.18), (m1*.98, m1*1.05, m1*.82)), mz, .035, f))
    if sp.get('cheek'):
        L += [(E((q*a*.62, -d*.28, -h*.30), (a*.50, d*.50, h*.50)), sp['cheek'] if isinstance(sp['cheek'], str) else c, .05, f) for q in (-1, 1)]
    ny = y1-m1*.80
    nz = -h*sp.get('dip', .42)+m1*.22
    if sp.get('snout') == 'disc':                                # 돼지 코
        L.append((O((0, y1-m1*.75, nz-m1*.25), m1*.90, m1*.20, m1*.12, 1), sp.get('nose', '#c88a80'), .008, 'skin'))
        D_ += [(E((q*m1*.36, y1-m1*1.0, nz-m1*.25), (m1*.17, m1*.4, m1*.24)), '#4a2a28', .004, None) for q in (-1, 1)]
    elif sp.get('snout') == 'hoof':                              # 소, 말, 사슴의 넓은 코
        D_ += [(E((q*m1*.52, y1-m1*.62, nz-m1*.02), (m1*.17, m1*.6, m1*.20)), sp.get('nose', '#3a2a28'), .008, None) for q in (-1, 1)]
        D_ += [(R([(-m1*.70, y1-m1*.4, nz-m1*.80), (0, y1-m1*.9, nz-m1*.72), (m1*.70, y1-m1*.4, nz-m1*.80)], m1*.05), mul(mz, .45), .005, None)]
        if sp.get('wet'):
            D_ = [(E((0, y1-m1*.70, nz-m1*.10), (m1*.80, m1*.5, m1*.46)), sp['wet'], .015, 'glaze')]+D_
    else:
        L.append((E((0, ny, nz), (m1*.42, m1*.26, m1*.30)), sp.get('nose', '#241a1c'), .004, 'glaze'))
        D_ += [(bend([(0, ny-.01, nz-m1*.25), (0, ny-.01, nz-m1*.72)], m1*.06, 2), '#3a2624', .003, None)]+[(bend([(0, ny-.01, nz-m1*.72), (q*m1*.38, ny+m1*.1, nz-m1*.98), (q*m1*.72, ny+m1*.5, nz-m1*.80)], m1*.06, 4), '#3a2624', .003, None) for q in (-1, 1)]
    ex, ey, ez = sp.get('eye', (a*.52, -d*.80, h*.16))
    eye_(D_, ex, ey, ez, sp.get('er', a*.135), sp.get('iris', '#3a2414'), sp.get('ring'), sp.get('rk', 1.0))
    k, es = sp['ear']
    ec = sp.get('earc', c)
    for q in (-1, 1):
        if k == 'point':
            L += [(squash(K((q*a*.60, d*.10, h*.62), (q*a*.78, d*.06, h*.62+es), es*.46, es*.07), .55, d*.08), ec, .02, f)]
            D_ += [(K((q*a*.62, -d*.16, h*.70), (q*a*.76, -d*.10, h*.62+es*.70), es*.20, es*.04), sp.get('inear', '#c99a8c'), .010, None)]
        elif k == 'round':
            L += [(squash(E((q*a*.80, d*.08, h*.78), (es, es, es)), .45, d*.08), ec, .02, f)]
            D_ += [(E((q*a*.82, -d*.05, h*.78), (es*.58, es*.6, es*.58)), sp.get('inear', '#c99a8c'), .012, None)]
        elif k == 'long':                                        # 토끼
            L += [(squash(bend([(q*a*.34, d*.12, h*.70), (q*a*.52, d*.22, h*.70+es*.55), (q*a*.66, d*.16, h*.70+es)], [es*.12, es*.165, es*.06], 5), .55, d*.16), ec, .015, f)]
            D_ += [(bend([(q*a*.36, -d*.05, h*.90), (q*a*.52, d*.05, h*.70+es*.55), (q*a*.62, d*.02, h*.70+es*.90)], [es*.05, es*.085, es*.02], 5), sp.get('inear', '#d8a79c'), .012, None)]
        elif k == 'side':                                        # 소, 사슴, 양의 옆으로 뻗은 귀
            L += [(spun_(squash(E((q*(a*.80+es*.55), d*.18, h*.36), (es*.62, es*.36, es*.34)), .55, d*.18), (0, q*.25, 0), (q*a, d*.18, h*.36)), ec, .015, f)]
            D_ += [(E((q*(a*.80+es*.60), -d*.02, h*.33), (es*.40, es*.3, es*.16)), sp.get('inear', '#c99a8c'), .012, None)]
        elif k == 'flop':
            L += [(squash(bend([(q*a*.72, d*.05, h*.70), (q*a*1.10, d*.0, h*.50), (q*a*1.14, -d*.05, h*.70-es)], [es*.22, es*.27, es*.16], 5), .5, 0), ec, .015, f)]
        elif k == 'up':                                          # 말의 쫑긋한 귀
            L += [(squash(K((q*a*.55, d*.30, h*.72), (q*a*.66, d*.24, h*.72+es), es*.34, es*.06), .6, d*.27), ec, .012, f)]
    L += [(x[0], x[1], x[2], x[3]) for x in sp.get('add', ())]
    D_ += list(sp.get('dab', ()))
    return L, D_


def finish(L, D_, x, y, z, s, rz, step=.0135, fx=(), m=None, tilt=None):
    g = C(.03, .003, 3)
    for sh, c, k, kd in L:
        g.of(kd).add(sh, c, k)
    for sh, c, k, kd in D_:
        g.of(kd).dab(sh, c, k)
    g.fx = list(fx)
    ob = g.bake(step/max(.55, min(1.7, s)), m or glaze('toy', .34, .5, .18, bump=.07), edge=.010)
    if tilt:
        nod(ob, *tilt)
    return put(ob, x, y, z, rz, s)


# ------------------------------------------------------------------ 네 발로 선 짐승
def standing(sp, x, y, z, s=1.0, rz=0.0, yaw=.85, down=False, run=False, extra=(), fx=()):
    """머리는 -X 쪽이고 얼굴을 앞으로 yaw만큼 돌린다."""
    c, b, f = sp['c'], sp.get('belly', '#efe6d8'), sp.get('kind', 'fur')
    hs, L_ = sp['hs'], sp['L']
    rc, rb, rr = sp['body']
    ky, w = sp.get('ky', .74), sp['w']
    l0, l1, l2 = sp['leg']
    foot = sp.get('foot', '#3a2c28')
    zc = hs-rc*.92
    L, D_ = [], []
    L.append((squash(bend([(-L_, 0, zc), (-L_*.35, 0, zc-.03*hs), (L_*.35, 0, zc-.01*hs), (L_, 0, zc+.03*hs)], [rc, rb, rb*1.02, rr], 7), ky), c, .02, f))
    L.append((squash(E((0, 0, zc-rb*.62), (L_*.95, rb*.62, rb*.42)), ky), b, .05, f))
    for q in (-1, 1):
        r_ = (.22*q if run else .035*q)*hs
        L.append((bend([(-L_+.02, q*w*.72, zc-.02), (-L_-.01-r_*.3, q*w, hs*.50), (-L_+.01-r_, q*w, hs*.27), (-L_-.0-r_*1.5, q*w, .07*hs)], [l0, l1*1.12, l1*.86, l2], 6), c, .035, f))
        L.append((bend([(L_-.02, q*w*.70, zc+.02), (L_-.06+r_*.3, q*w, hs*.56), (L_+.10*hs+r_, q*w, hs*.30), (L_+.03*hs+r_*1.4, q*w, .07*hs)], [l0*1.30, l1*1.45, l1*.84, l2], 6), c, .035, f))
        for u in (-L_-r_*1.5, L_+.03*hs+r_*1.4):
            if sp.get('paw'):
                L.append((E((u-.05*hs, q*w, .035*hs), (l2*1.75, l2*1.35, .042*hs)), foot, .012, f))
            else:
                L.append((K((u, q*w, .060*hs), (u-.015*hs, q*w, .018*hs), l2*1.08, l2*1.28), foot, .006, 'glaze'))
    n0, n1, nr0, nr1 = sp['neck']                                # 앞으로, 위로, 굵기
    if down:
        n1 = -hs*.42
        n0 = n0*1.25
    hy = -math.sin(yaw)*sp['skull'][1]*.8
    hc = np.array((-L_-n0, hy, zc+rc*.35+n1))
    L.append((squash(bend([(-L_*.80, 0, zc+.02), (-L_-n0*.45, hy*.25, zc+rc*.25+n1*.50), (hc[0]+.03, hy*.8, hc[2]-.02)], [nr0, (nr0+nr1)/2, nr1], 6), sp.get('nk', .82)), sp.get('neckc', c), .05, f))
    rot = (sp.get('pitch', .30) if not down else .95, 0, yaw-pi/2)
    hl, hd = mug(sp)
    T = lambda sh: moved(spun_(sh, rot), hc)
    L += [(T(a), c_, k, kd) for a, c_, k, kd in hl]
    D_ += [(T(a), c_, k, kd) for a, c_, k, kd in hd]
    kind, tl = sp['tail']
    tc = sp.get('tailc', c)
    tz = zc+rr*.55
    if kind == 'tuft':
        L += [(bend([(L_+rr*.80, 0, tz), (L_+rr*1.15, .03, tz-tl*.40), (L_+rr*1.05, .05, tz-tl*.80)], [.030, .020, .016], 5), c, .02, f), (E((L_+rr*1.04, .05, tz-tl*.95), (.035, .035, .085)), tc, .02, f)]
    elif kind == 'hair':
        for i in range(5):
            a = (i-2)*.035
            L.append((bend([(L_+rr*.75, a*.3, tz+.04), (L_+rr*1.30, a, tz-.04), (L_+rr*1.42, a*1.4, tz-tl*.55), (L_+rr*1.25, a*1.6, tz-tl)], [.035, .045, .042, .012], 5), (tc, mul(tc, .8))[i % 2], .010, 'hair'))
    elif kind == 'short':
        L.append((bend([(L_+rr*.80, 0, tz-.02), (L_+rr*1.05, 0, tz+tl*.3), (L_+rr*1.10, 0, tz-tl*.4)], [.050, .055, .020], 4), tc, .02, f))
    elif kind == 'long':
        L.append((bend([(L_+rr*.75, 0, tz-.03), (L_+rr*1.25, .02, tz-tl*.35), (L_+rr*1.70, -.02, tz-tl*.42), (L_+rr*2.0, -.04, tz-tl*.10)], [.050, .042, .038, .030], 6), tc, .02, f))
    elif kind == 'curl':
        L.append((bend([(L_+rr*.55, 0, tz), (L_+rr*.95, 0, tz+tl*.55), (L_+rr*.60, .02, tz+tl*.95), (L_+rr*.25, .03, tz+tl*.72)], [.060, .072, .064, .024], 6), tc, .02, f))
    elif kind == 'bush':
        L.append((bend([(L_+rr*.70, 0, tz-.05), (L_+rr*1.45, .02, tz-tl*.35), (L_+rr*2.15, 0, tz-tl*.45), (L_+rr*2.75, 0, tz-tl*.25)], [.050, .100, .110, .020], 6), tc, .02, f))
    L += [(a, c_, k, kd) for a, c_, k, kd in extra]
    return finish(L, D_, x, y, z, s, rz, .0150, fx)


HOOF = dict(foot='#2f2624', snout='hoof', kind='fur')


def cowspec(c='#a5622e', face='#d8a878', calf=False, spots=False):
    k = .86 if calf else 1
    horn = [] if calf else [(bend([(q*.105, .02, .135), (q*.200, -.01, .185), (q*.225, -.04, .270), (q*.180, -.06, .325)], [.038, .032, .022, .008], 5), '#cfc0a2', .008, 'glaze') for q in (-1, 1)]
    return dict(HOOF, c=c, belly=mixt(c, '#e8d2b0', .35), muz=face, hs=1.02*k, L=.46*k, body=(.31*k, .335*k, .30*k), w=.17*k, leg=(.115*k, .062*k, .046*k), neck=(.24*k, .10*k, .235*k, .165*k), skull=(.150, .185, .165), muzzle=(.185, .125, .100), dip=.62, wet=mixt(face, '#4a3430', .35),
                nose='#2a1c1c', ear=('side', .175), inear=mixt(c, '#e8c8a8', .5), er=.024, tail=('tuft', .62*k), tailc=mul(c, .45), add=horn, pitch=.42)


def animal(x, y, z, s=1.0, rz=0.0, c='#c98a4a', belly_='#f3d9a4', horn=False, spots=False, neck=.0, down=False):
    """소를 닮은 네 발 짐승. 머리는 -X."""
    s = s*1.32                                                 # 옛 부품과 같은 크기
    sp = cowspec(mixt(c, '#a5622e', .35), belly_, not horn)
    fx = []
    if spots:                                                    # 얼룩소
        fx = [lambda v, t, p: np.where(((fuzz(v[:, 0]+v[:, 1]*.6, v[:, 2], 2.2, 5) > .54) & (v[:, 2] > .30))[:, None], lin('#26211f'), t)]
        sp['c'], sp['belly'] = '#e6e0d6', '#e6e0d6'
    standing(sp, x, y, z, s*1.12, rz, .75, down, fx=fx)


def hanu(x, y, z, s=1.0, rz=0.0, c='#c98242', face='#f6dcae', calf=False, down=False):
    """누런 털의 한우. 몸은 옆으로, 얼굴은 앞을 본다."""
    s = s*1.12                                                 # 옛 부품과 같은 크기
    standing(cowspec(mixt(c, '#9a5626', .6), mixt(face, '#c99a68', .35), calf), x, y, z, s*1.42, rz, 1.05, down)


def deerspec(c='#a8683a', horn=True):
    an = []
    if horn:
        for q in (-1, 1):
            an += [(bend([(q*.050, .03, .100), (q*.105, .06, .250), (q*.165, .04, .400), (q*.140, .02, .520)], [.018, .016, .013, .005], 5), '#8a6a48', .004, 'wood'), (bend([(q*.075, .05, .170), (q*.085, -.04, .240), (q*.080, -.09, .310)], [.013, .011, .004], 4), '#8a6a48', .004, 'wood'), (bend([(q*.140, .05, .330), (q*.215, .05, .390), (q*.240, .03, .460)], [.013, .010, .004], 4), '#8a6a48', .004, 'wood')]
    return dict(HOOF, c=c, belly='#e8d8bc', muz='#d8bc98', hs=1.10, L=.36, body=(.225, .205, .220), w=.105, ky=.72, leg=(.085, .040, .027), neck=(.24, .42, .150, .085), nk=.9, skull=(.098, .130, .105), muzzle=(.115, .068, .046), dip=.50, nose='#2a1e1c', ear=('side', .165),
                er=.021, tail=('short', .12), tailc='#efe6d6', add=an, pitch=.30)


def deer(x, y, z, s=1.0, rz=0.0, horn=False, c='#d08a4a', dots=True):
    """흰 점이 박힌 꽃사슴. 목이 길고 다리가 가늘다. 머리는 -X. 노루와 고라니는 dots를 끈다."""
    s = s*1.28                                                 # 옛 부품과 같은 크기
    def dots_(v, t, p):
        u = np.stack([v[:, 0]*9.5+(np.floor(v[:, 2]*9.0) % 2)*.5, v[:, 2]*9.0], 1)
        e = np.hypot(*((u-np.floor(u)-.5).T))
        return np.where(((e < .20) & (v[:, 2] > .86) & (v[:, 2] < 1.14) & (np.abs(v[:, 0]) < .56))[:, None], lin('#e8dcc4'), t)
    standing(deerspec(mixt(c, '#94562c', .55), horn), x, y, z, s*1.16, rz, .80, fx=[dots_] if dots else [])


def horsespec(c='#a8683f', mane='#5a3a2a'):
    ad = [(bend([(0, .10, .16-.02*i), (.02*(-1)**i, .02-.09*i*.4, .185-.02*i), (.01, -.10-.02*i, .10-.05*i)], [.030, .034, .008], 4), mane, .008, 'hair') for i in range(4)]
    return dict(HOOF, c=c, belly=mul(c, .92), muz=mul(c, .55), hs=1.16, L=.44, body=(.275, .262, .280), w=.135, ky=.74, leg=(.110, .052, .036), neck=(.30, .46, .210, .130), nk=.70, skull=(.108, .175, .130), muzzle=(.250, .098, .068), dip=.66, nose='#1c1414', ear=('up', .130),
                er=.024, tail=('hair', .80), tailc=mane, add=ad, pitch=.55)


def horsemane(sp, c):
    """목을 따라 넘어간 갈기."""
    hs, L_, (n0, n1, *_), rc = sp['hs'], sp['L'], sp['neck'], sp['body'][0]
    zc = hs-rc*.92
    o = []
    for i in range(12):
        t = i/11
        a = np.array((-L_*.55-(n0+L_*.42)*t, .02, zc+rc*.80+(n1+.04)*t+.05*math.sin(pi*t)))
        o.append((bend([tuple(a), tuple(a+(.045, -.060, .010)), tuple(a+(.060, -.120, -.110)), tuple(a+(.050, -.125, -.210))], [.026, .036, .032, .008], 5), (c, mul(c, 1.25))[i % 2], .008, 'hair'))
    return o


def pony(x, y, z, s=1.0, rz=0.0, c='#a8683f', mane='#5a3a2a', rider=None, armor=None, run=False, saddle='#d8453a'):
    """말. 머리는 -X 쪽이고 얼굴을 앞으로 돌린다. rider는 char에 넘길 값."""
    white = lin(c).min() > .55
    sp = horsespec(mul(c, .90) if white else mixt(c, '#6a3c20', .35), mul(mane, .8))
    if white:
        sp['muz'], sp['belly'] = '#b8aca4', mul(c, .80)
    k = 1.24
    X = horsemane(sp, sp['tailc'])
    hs, rc = sp['hs'], sp['body'][0]
    top = hs+.015
    if saddle:                                                   # 안장과 다래, 고삐
        X += [(squash(E((.02, 0, top-.10), (.215, .275, .150)), 1.0), saddle, .010, 'cloth'), (E((.02, 0, top+.030), (.150, .125, .045)), '#5a3322', .012, 'glaze'), (E((-.11, 0, top+.060), (.035, .090, .050)), '#5a3322', .012, 'glaze'), (E((.16, 0, top+.055), (.035, .105, .050)), '#5a3322', .012, 'glaze')]
        X += [(squash(H((-.20, 0, hs-.27), .275, .016, (0, pi/2, 0)), .76), '#4a2c1e', .004, 'glaze')]
    if armor:
        for i in range(5):
            X.append((squash(H((-.36+.17*i, 0, hs-.26), .300, .060, (0, pi/2, 0)), .80), (armor, mul(armor, .82))[i % 2], .010, 'iron'))
    standing(sp, x, y, z, s*k, rz, .80, False, run, X)
    if rider:
        import figures
        q = dict(rider)
        q.setdefault('hands', ((-.44, -.44, .80), (.40, -.44, .82)))
        q.setdefault('robe', '#c8402f')
        M = Matrix.Rotation(rz, 3, 'Z')
        o = M @ Vector((.02*k*s, -.02*s, 0))
        figures.char(x+o.x, y+o.y, z+(top+.02)*k*s-.16*s, s*1.02, rz-.35, sit=True, **{a: b for a, b in q.items() if a not in ('sit',)})


def sheepish(x, y, z, s=1.0, rz=0.0, goat=False, c='#e8e2d6'):
    """양과 염소."""
    k = '#3a302c' if not goat else c
    sp = dict(HOOF, c=k, belly=k, muz=mul(k, 1.3) if not goat else '#e8dcc8', hs=.72, L=.27, body=(.175, .180, .180), w=.095, ky=.85, leg=(.070, .036, .026), neck=(.15, .20, .125, .085), skull=(.090, .115, .100), muzzle=(.090, .064, .046), dip=.52, nose='#1c1414', ear=('side', .120), er=.019,
              tail=('short', .09), pitch=.35)
    X = []
    if goat:
        sp['add'] = [(bend([(q*.040, .03, .085), (q*.070, .10, .190), (q*.110, .20, .225), (q*.135, .27, .180)], [.024, .020, .015, .005], 5), '#8a7a62', .006, 'glaze') for q in (-1, 1)]+[(bend([(0, -.12, -.110), (0, -.135, -.180), (0, -.120, -.245)], [.022, .018, .005], 4), mul(c, .9), .01, 'fur')]
    else:                                                        # 곱슬곱슬한 양털
        r = random.Random(4)
        for i in range(120):
            v, t = 1-2*(i+.5)/120, 2.39996*i
            w = math.sqrt(1-v*v)
            p = (.355*w*math.cos(t), .215*w*math.sin(t), .505+.205*v)
            X.append((E(p, (.060+r.uniform(-.008, .010),)*3), (c, mul(c, .92))[i % 2], .012, 'fur'))
        X.append((E((0, 0, .50), (.33, .19, .19)), c, .02, 'fur'))
        for i in range(9):
            X.append((E((-.40+.03*(i % 3), -.04+.035*(i//3)-.02, .74+.03*(i % 2)), (.045, .045, .042)), c, .010, 'fur'))
    standing(sp, x, y, z, s*1.55, rz, .85, extra=X)


def elephant(x, y, z, s=1.0, rz=0.0, c='#8f8a88', tusk=True, wool=False):
    """코끼리. 큰 귀와 주름진 코."""
    c = '#6a4a34' if wool else c
    f = 'fur' if wool else 'skin'
    L = [(squash(bend([(-.42, 0, .98), (0, 0, 1.0), (.42, 0, .92)], [.40, .43, .38], 7), .86), c, .02, f)]
    for q in (-1, 1):
        for u, d in ((-.44, -.03*q), (.42, .04*q)):
            L += [(bend([(u, q*.17, .80), (u+d*.5, q*.19, .42), (u+d, q*.19, .07)], [.190, .125, .115], 6), c, .04, f), (E((u+d-.01, q*.19, .045), (.130, .125, .050)), mul(c, .92), .015, f)]
            L += [(E((u+d-.115, q*.19+.045*i, .035), (.020, .020, .020)), '#d8cbb8', .004, 'glaze') for i in (-1, 0, 1)]
    hc = np.array((-.86, -.12, 1.22))
    HL = [(E((0, 0, 0), (.250, .255, .275)), c, .03, f), (E((0, .04, .17), (.200, .200, .150)), c, .06, f)]
    HL += [(bend([(0, -.17, -.05), (0, -.33, -.24), (0, -.36, -.55), (.02, -.33, -.86), (.05, -.42, -1.02)], [.150, .115, .088, .062, .046], 7), c, .05, f)]
    for q in (-1, 1):
        HL += [(squash(E((q*.36, .10, -.02), (.215, .30, .290)), .16, .10), c, .025, f), (E((q*.36, .06, -.02), (.150, .02, .210)), mixt(c, '#c09a8c', .4), .03, f)]
        if tusk:
            HL += [(bend([(q*.115, -.20, -.16), (q*.150, -.36, -.30), (q*.130, -.52, -.28)] if not wool else [(q*.115, -.20, -.16), (q*.210, -.42, -.42), (q*.150, -.66, -.36), (q*.06, -.70, -.18)], [.034, .028, .010] if not wool else [.044, .040, .030, .010], 6), '#e6dcc4', .006, 'glaze')]
    HD = []
    eye_(HD, .155, -.205, .03, .022)
    for i in range(9):                                           # 코의 주름
        h = -.16-.085*i
        HD.append((bend([(-.10, -.45, h+.02), (0, -.50, h), (.10, -.45, h+.02)], .007, 3), mul(c, .60), .008, None))
    T = lambda sh: moved(spun_(sh, (.05, 0, .75-pi/2)), hc)
    L += [(T(a), b, k, kd) for a, b, k, kd in HL]
    L += [(bend([(.76, 0, 1.0), (.88, .02, .72), (.86, .03, .46)], [.030, .018, .014], 5), c, .02, f), (E((.86, .03, .42), (.024, .024, .060)), '#2a2422', .01, 'hair'), (squash(bend([(-.55, 0, 1.05), (-.75, -.06, 1.16)], [.30, .24], 4), .85), c, .06, f)]
    finish(L, [(T(a), b, k, kd) for a, b, k, kd in HD], x, y, z, s*1.05, rz, .0165)


def giraffe(x, y, z, s=1.0, rz=0.0):
    """그물무늬 기린."""
    c = '#d8ab62'
    sp = dict(HOOF, c=c, belly='#e8d2a4', muz='#e2c79a', hs=1.02, L=.27, body=(.205, .185, .180), w=.095, ky=.74, leg=(.078, .040, .028), neck=(.26, .84, .150, .070), nk=.9, skull=(.085, .115, .090), muzzle=(.130, .062, .044), dip=.50, nose='#4a3428', ear=('side', .120), er=.019, tail=('tuft', .46), tailc='#4a3020', pitch=.25,
              add=[(K((q*.035, .02, .07), (q*.045, .03, .165), .014, .013), c, .006, 'fur') for q in (-1, 1)]+[(E((q*.046, .03, .175), (.020, .020, .020)), '#4a3020', .004, 'fur') for q in (-1, 1)])

    def net_(v, t, p):
        a, b = v[:, 0]*6.0+v[:, 1]*3.0, v[:, 2]*6.0
        i, j = np.floor(a), np.floor(b)
        d1, d2 = np.full(len(v), 9.0), np.full(len(v), 9.0)
        for u in (-1, 0, 1):
            for w in (-1, 0, 1):
                h = np.modf(np.abs(np.sin((i+u)*12.9898+(j+w)*78.233)*43758.5))[0]
                g = np.modf(np.abs(np.sin((i+u)*39.346+(j+w)*11.135)*24634.6))[0]
                e = np.hypot(i+u+.2+.6*h-a, j+w+.2+.6*g-b)
                d2 = np.where(e < d1, d1, np.minimum(d2, e))
                d1 = np.minimum(d1, e)
        on = (d2-d1 > .16) & (v[:, 2] > .42) & (v[:, 2] < 1.86)
        return np.where(on[:, None], lin('#8a4f26'), t)
    standing(sp, x, y, z, s*1.22, rz, .80, fx=[net_])


# ------------------------------------------------------------------ 앉은 짐승
def sitting(sp, x, y, z, s=1.0, rz=0.0, fx=()):
    """앞발을 세우고 앉은 짐승. 얼굴은 -Y를 보고 몸은 비스듬히 돌아앉는다."""
    c, b, f = sp['c'], sp.get('belly', '#efe6d8'), sp.get('kind', 'fur')
    k, foot = sp.get('bulk', 1.0), sp.get('foot', c)
    a = sp.get('turn', .55)
    L, D_ = [], []
    L += [(bend([(0, .20, .24), (0, .10, .46), (0, .0, .70), (0, -.045, .84)], [.215*k, .195*k, .155*k, .115*k], 7), c, .02, f), (E((0, -.075*k, .60), (.105*k, .110*k, .20)), b, .05, f)]
    for q in (-1, 1):
        L += [(E((q*.150*k, .12, .205), (.115*k, .215, .195)), c, .04, f), (E((q*.185*k, -.115, .042), (.058*k, .130, .042)), foot, .02, f)]
        L += [(bend([(q*.095*k, -.050, .660), (q*.100*k, -.130, .400), (q*.092*k, -.150, .070)], [.080*k, .052*k, .043*k], 6), c, .03, f), (E((q*.092*k, -.190, .036), (.054*k, .078, .038)), foot, .016, f)]
        D_ += [(bend([(q*.092*k+o, -.255, .050), (q*.092*k+o, -.245, .026)], .005, 2), mul(foot, .45), .004, None) for o in (-.018, .018)]
    kind = sp['tail'][0]
    tc = sp.get('tailc', c)
    if kind == 'long':
        L.append((bend([(.06, .36, .10), (.32*k, .34, .055), (.40*k, .06, .050), (.30*k, -.14, .048)], [.048, .045, .043, .034], 7), tc, .015, f))
    elif kind == 'bush':
        L += [(bend([(.06, .36, .12), (.36*k, .34, .105), (.46*k, .04, .105), (.30*k, -.17, .070)], [.060, .105, .115, .030], 7), tc, .015, f)]
        if sp.get('tip'):
            L.append((bend([(.42*k, -.03, .10), (.30*k, -.19, .065)], [.095, .024], 5), sp['tip'], .03, f))
    elif kind == 'curl':
        L.append((bend([(0, .38, .20), (.06, .50, .40), (.05, .40, .55), (.02, .30, .48)], [.055, .070, .062, .024], 6), tc, .015, f))
    elif kind == 'puff':
        L.append((E((0, .40, .16), (.075, .070, .075)), sp.get('tip', b), .02, f))
    hc = np.array((0, -.100, .98))
    hl, hd = mug(sp)
    kh = sp.get('hk', 1.0)
    T = lambda sh: moved(spun_(scaled(sh, (0, 0, 0), kh), (.12, 0, -a*.72)), hc)
    if sp.get('mane'):                                           # 얼굴을 두른 갈기
        for i in range(66):
            t = 2*pi*i/22+.14*(i//22)
            k_ = i//22
            u, v = math.cos(t), math.sin(t)
            hl.append((bend([(u*.15, .02+.06*k_, v*.15), (u*(.25+.02*k_), .01+.08*k_, v*.24-.01), (u*(.33+.015*(i % 3)), .05+.10*k_, v*.31-.05)], [.052, .046, .012], 4), sp['mane'][(i+k_) % len(sp['mane'])], .012, f))
    L += [(T(p), c_, q*kh, kd) for p, c_, q, kd in hl]
    D_ += [(T(p), c_, q, kd) for p, c_, q, kd in hd]
    return finish(L, D_, x, y, z, s*1.42, rz+a, .0125, fx, tilt=(.84, .26, .10))


def stripes(freq=26, thr=.42, col='#2a1c16', z0=.05, z1=1.4, side=.10):
    """등에서 배로 흐르는 호랑이 줄무늬."""
    def f(v, t, p):
        w = np.sin(v[:, 2]*freq+6.0*fuzz(v[:, 0], v[:, 1], 3.0, 2)+3.2*np.abs(v[:, 0])*6)
        g = fuzz(np.arctan2(v[:, 1]-.05, v[:, 0])*2.2, v[:, 2]*3.0, 1.6, 9)
        on = (w > thr) & (g > .40) & (v[:, 2] > z0) & (v[:, 2] < z1) & ((np.abs(v[:, 0]) > side*.8) | (v[:, 1] > .0)) & (t.max(1)-t.min(1) > .16)
        return np.where(on[:, None], lin(col), t)
    return f


PET = dict(
    cat=dict(c='#c08a52', belly='#ece2d2', skull=(.158, .150, .138), muzzle=(.030, .062, .048), dip=.30, ear=('point', .125), er=.026, iris='#8a9a3a', tail=('long', 0), cheek=True, bulk=.92),
    dog=dict(c='#d2a468', belly='#ece2d0', skull=(.148, .160, .138), muzzle=(.105, .072, .050), dip=.36, ear=('point', .105), er=.021, tail=('curl', 0), cheek='#e6d6bc', bulk=1.0),
    fox=dict(c='#b8602c', belly='#ece4d8', skull=(.140, .150, .125), muzzle=(.115, .058, .034), dip=.34, ear=('point', .145), earc='#8a4422', inear='#3a2a26', er=.020, iris='#9a6a2a', tail=('bush', 0), tip='#ece4d8', cheek='#ece4d8', foot='#3a2a26', bulk=.92),
    tiger=dict(c='#c9782e', belly='#ece2d0', skull=(.205, .195, .178), muzzle=(.055, .092, .072), dip=.34, ear=('round', .062), er=.026, iris='#a8892a', tail=('long', 0), cheek='#e2c8a0', bulk=1.22, nose='#b87468'),
    bear=dict(c='#5a3d2a', belly='#5f4230', muz='#a8845c', skull=(.190, .180, .165), muzzle=(.080, .082, .058), dip=.36, ear=('round', .068), inear='#8a6a50', er=.019, tail=('none', 0), cheek=True, bulk=1.25),
    moonbear=dict(c='#2c2523', belly='#2c2523', muz='#8a6c4e', skull=(.190, .180, .165), muzzle=(.080, .082, .058), dip=.36, ear=('round', .068), inear='#4a3a32', er=.019, tail=('none', 0), cheek=True, bulk=1.25),
    panda=dict(c='#ebe6dc', belly='#ebe6dc', skull=(.195, .180, .170), muzzle=(.060, .078, .058), dip=.36, ear=('round', .068), earc='#26211f', inear='#26211f', er=.020, ring='#26211f', rk=2.1, tail=('none', 0), cheek=True, bulk=1.25, foot='#26211f'),
    mouse=dict(c='#9a928e', belly='#e2dad2', skull=(.140, .150, .125), muzzle=(.085, .052, .026), dip=.34, ear=('round', .100), inear='#d8a79c', er=.022, nose='#c98a80', tail=('long', 0), tailc='#c8a094', bulk=.90),
    otter=dict(c='#6a4a34', belly='#c9ab88', skull=(.150, .155, .125), muzzle=(.050, .070, .055), dip=.32, ear=('round', .036), er=.021, tail=('long', 0), cheek='#c9ab88', bulk=.98),
    monkey=dict(c='#8a6040', belly='#d8b890', muz='#d8a888', skull=(.158, .150, .150), muzzle=(.030, .072, .058), dip=.36, ear=('round', .060), inear='#d8a888', er=.022, tail=('long', 0), nose='#8a5a48', bulk=.95),
    raccoon=dict(c='#8a8078', belly='#c9bfb2', skull=(.155, .150, .130), muzzle=(.080, .056, .036), dip=.34, ear=('round', .060), er=.020, ring='#2a2422', tail=('bush', 0), cheek='#d8cfc2', bulk=1.0),
    capybara=dict(c='#8a6240', belly='#9a7450', skull=(.150, .190, .140), muzzle=(.110, .098, .086), dip=.30, ear=('round', .040), er=.018, tail=('none', 0), bulk=1.15),
    seal=dict(c='#8d9198', belly='#b8bcc0', skull=(.160, .160, .140), muzzle=(.030, .070, .056), dip=.32, ear=('round', .010), er=.028, tail=('none', 0), bulk=1.1),
)


def pet(name):
    def fn(x, y, z, s=1.0, rz=0.0):
        sp = PET[name]
        fx = []
        if name == 'tiger':
            fx = [stripes()]
        elif name == 'cat':
            fx = [stripes(24, .30, '#7a4a26', .10, 1.3)]
        elif name == 'raccoon':
            fx = [lambda v, t, p: np.where(((np.hypot(v[:, 0]*.8, v[:, 1]) > .28) & (v[:, 2] < .24) & (np.sin(np.arctan2(v[:, 1], v[:, 0])*9) > .2))[:, None], lin('#2f2825'), t)]
        elif name == 'moonbear':                                 # 가슴의 흰 반달
            fx = [lambda v, t, p: np.where(((v[:, 1] < -.08) & (v[:, 2] > .53) & (v[:, 2] < .76) & (np.abs(np.abs(v[:, 0])-(v[:, 2]-.55)*.62) < .026))[:, None], lin('#e4d8c4'), t)]
        elif name == 'panda':                                    # 검은 팔다리와 어깨띠
            fx = [lambda v, t, p: np.where((((v[:, 2] < .22) | ((v[:, 2] > .60) & (v[:, 2] < .80)) | ((v[:, 1] < -.10) & (v[:, 2] < .70) & (np.abs(v[:, 0]) > .04))) & (v[:, 1] < .30))[:, None], lin('#26211f'), t)]
        return sitting(sp, x, y, z, s, rz, fx)
    return fn


def rabbit(x, y, z, s=1.0, rz=0.0, c='#e8e0d4'):
    """웅크리고 앉은 토끼."""
    a, f = .85, 'fur'
    L = [(bend([(0, .22, .235), (0, .02, .25), (0, -.17, .26)], [.225, .215, .150], 6), c, .02, f), (E((0, .47, .17), (.070, .062, .070)), '#f2ece2', .015, f)]
    for q in (-1, 1):
        L += [(E((q*.135, .20, .175), (.105, .190, .160)), c, .03, f), (E((q*.150, .06, .034), (.052, .150, .036)), c, .02, f), (bend([(q*.070, -.17, .24), (q*.072, -.24, .12), (q*.072, -.27, .035)], [.062, .042, .036], 5), c, .02, f), (E((q*.072, -.300, .028), (.040, .060, .028)), c, .012, f)]
    sp = dict(c=c, belly='#f2ece2', skull=(.115, .140, .115), muzzle=(.035, .066, .046), dip=.32, ear=('long', .36), er=.022, iris='#4a2a20', nose='#c98a80', cheek=True)
    hl, hd = mug(sp)
    T = lambda sh: moved(spun_(sh, (.05, 0, -a*.65)), (0, -.27, .42))
    L += [(T(p), c_, q, kd) for p, c_, q, kd in hl]
    return finish(L, [(T(p), c_, q, kd) for p, c_, q, kd in hd], x, y, z, s*1.75, rz+a, .0115)


def squirrel(x, y, z, s=1.0, rz=0.0, c='#a5582a'):
    """도토리를 쥔 다람쥐. 등에 줄무늬가 있고 꼬리가 등 뒤로 말려 오른다."""
    a, f = .70, 'fur'
    L = [(bend([(0, .10, .17), (0, .05, .36), (0, -.02, .53)], [.150, .125, .085], 6), c, .02, f), (E((0, -.055, .30), (.078, .082, .165)), '#e8dcc6', .04, f)]
    for q in (-1, 1):
        L += [(E((q*.105, .06, .135), (.070, .135, .115)), c, .03, f), (E((q*.105, -.085, .026), (.034, .092, .026)), mul(c, .85), .012, f), (bend([(q*.075, -.03, .46), (q*.095, -.11, .38), (q*.030, -.165, .400)], [.036, .026, .020], 5), c, .012, f)]
    L += [(E((0, -.185, .400), (.040, .040, .046)), '#b0763a', .004, 'glaze'), (E((0, -.185, .440), (.044, .044, .022)), '#6a4326', .006, 'wood'), (K((0, -.185, .455), (0, -.185, .485), .007), '#6a4326', .002, 'wood')]
    L += [(bend([(0, .20, .10), (0, .40, .22), (0, .42, .50), (0, .26, .70), (0, .28, .86), (0, .44, .84)], [.050, .105, .120, .110, .085, .030], 8), mul(c, .92), .015, f), (bend([(0, .32, .14), (0, .50, .28), (0, .52, .52), (0, .38, .72)], [.030, .060, .070, .050], 7), mul(c, .62), .03, f)]
    sp = dict(c=c, belly='#e8dcc6', skull=(.092, .108, .088), muzzle=(.045, .046, .028), dip=.30, ear=('point', .070), er=.022, nose='#3a2422', cheek='#e2cfae')
    hl, hd = mug(sp)
    T = lambda sh: moved(spun_(sh, (.05, 0, -a*.7)), (0, -.060, .625))
    L += [(T(p), c_, q, kd) for p, c_, q, kd in hl]
    D_ = [(T(p), c_, q, kd) for p, c_, q, kd in hd]
    D_ += [(bend([(u, .215-.02*abs(u)*10, .16), (u*.9, .170, .38), (u*.5, .070, .56)], .013, 6), k_, .006, None) for u, k_ in ((-.055, '#2c1c14'), (0, '#2c1c14'), (.055, '#2c1c14'), (-.028, '#e2cfae'), (.028, '#e2cfae'))]
    return finish(L, D_, x, y, z, s*1.9, rz+a, .0105)


# ------------------------------------------------------------------ 새
def smooth_(P, m=8):
    """점들을 지나는 매끈한 곡선 (Catmull-Rom)."""
    P = [np.array(p, float) for p in P]
    Q = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
    o = []
    for i in range(1, len(Q)-2):
        a, b, c, d = Q[i-1:i+3]
        for t in np.linspace(0, 1, m, endpoint=False):
            o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]


def waterfowl(x, y, z, s=1.0, rz=0.0, kind='duck', c=None, wide=False):
    """물에 뜬 오리, 거위, 백조. 얼굴은 -Y 쪽이고 비스듬히 떠 있다. wide면 날개를 활짝 편다."""
    f = 'cloth'
    W_, a = '#ebe6da', .85
    if kind == 'swan':
        body, wing, head, beak, neck = W_, (W_, '#dcd6c8'), W_, '#d8772a', [(0, -.26, .26), (0, -.42, .46), (0, -.34, .74), (0, -.33, .96), (0, -.42, 1.06)]
        nr, hr, bl = [.120, .068, .050, .050, .056], .066, .15
    elif kind == 'mallard':
        body, wing, head, beak, neck = '#8a7d70', ('#6a5a4c', '#8a7a68', '#5a4c40'), '#1f4a34', '#c8a23a', [(0, -.24, .26), (0, -.32, .38), (0, -.33, .52)]
        nr, hr, bl = [.120, .080, .072], .090, .13
    else:
        k = c or '#e6b93a'
        body, wing, head, beak, neck = k, (k, mul(k, .90)), k, '#d8772a', [(0, -.20, .26), (0, -.28, .38), (0, -.30, .50)]
        nr, hr, bl = [.120, .088, .080], .108, .10
    hz = neck[-1]
    L = [(bend([(0, -.24, .16), (0, .02, .15), (0, .30, .17)], [.165, .215, .120], 7), body, .02, f), (bend([(0, .32, .20), (0, .46, .27), (0, .54, .33)], [.085, .050, .012], 5), body, .03, f)]
    L += [(bend(neck, nr, 7), head if kind != 'mallard' else head, .05, f), (E((0, hz[1]-.015, hz[2]+.02), (hr*.92, hr*1.12, hr*.96)), head, .02, f)]
    for q in (-1, 1):
        if wide:                                                 # 어깨에서 치켜든 두 날개
            arm = np.array(smooth_([(.10, -.02, .30), (.34, .02, .56), (.62, .06, .74), (.92, .10, .80)], 9))
            m = len(arm)-1
            for lay, (k, r0, sh, col) in enumerate(((19, .050, 1.0, wing[1 % len(wing)]), (17, .046, .62, wing[0]))):
                for i in range(k):
                    t = i/(k-1)
                    b = arm[int(round(t*m))]
                    e = math.radians(-86+118*t**1.15)
                    n_ = (.40+.30*t-.10*t*t)*sh
                    d = np.array((math.cos(e), .10+.12*(1-t), math.sin(e)))
                    y0 = .035-.045*lay
                    pt = [tuple((b+np.array((0, y0, 0))+d*n_*u+np.array((0, .05*u*u, -.05*u*u*t)))*(q, 1, 1)) for u in (0, .5, 1.0)]
                    L.append((bend(pt, [r0*.8, r0*1.15, r0*.42], 5), col, .006, f))
            L.append((bend([tuple(p*(q, 1, 1)) for p in arm[::9]], [.085, .075, .060, .035], 7), wing[0], .02, f))
            continue
        for i in range(6):
            L.append((bend([(q*(.165+.004*i), -.10+.05*i, .24-.012*i), (q*(.200+.002*i), .10+.05*i, .235-.012*i), (q*(.130-.012*i), .30+.035*i, .265)], [.052, .058, .014], 5), wing[i % len(wing)], .010, f))
    b0 = (0, hz[1]-hr*.95, hz[2]+.005)
    L += [(squash(bend([b0, (0, b0[1]-bl*.55, b0[2]-.014), (0, b0[1]-bl, b0[2]-.020)], [.034, .032, .026], 5), 1.0), beak, .010, 'glaze')]
    D_ = []
    if kind == 'swan':
        L.append((E((0, b0[1]+.005, b0[2]+.028), (.026, .034, .022)), '#1c1a1a', .008, 'glaze'))
    if kind == 'mallard':
        L.append((H((0, -.315, .425), .074, .013), W_, .004, f))
        D_.append((E((0, -.33, .16), (.15, .15, .13)), '#6a3f2c', .03, None))
    eye_(D_, hr*.80, hz[1]-hr*.45, hz[2]+hr*.32, .013 if kind != 'duck' else .017)
    return finish(L, D_, x, y, z, s*1.35, rz+a, .0120)


def duck(x, y, z, s=1.0, rz=0.0, c=None):
    """오리. 색을 따로 주지 않으면 노란 새끼 오리와 청둥오리를 자리에 따라 섞는다."""
    big = s >= .55 and (c is None or lin(c).max() > .4)
    waterfowl(x, y, z, s*(1.0 if big else 1.1), rz, 'mallard' if big and int(abs(x*7+y*13)) % 2 else 'duck', None if c is None else mixt(c, '#d8ac3a', .5) if lin(c).min() < .35 else c)


def swan(x, y, z, s=1.0, rz=0.0, wide=False):
    waterfowl(x, y, z, s*1.12, rz, 'swan', None, wide)


def fowl(x, y, z, s=1.0, rz=0.0, cock=True, c='#a8562a', tail='#1f4a40'):
    """닭. 머리는 -X. 수탉은 볏이 크고 꽁지깃이 둥글게 휜다."""
    f = 'cloth'
    b = mixt(c, '#8a4420', .5) if cock else c
    L = [(bend([(-.20, 0, .52), (.02, 0, .50), (.24, 0, .60)], [.170, .205, .110], 7), b, .02, f), (bend([(-.24, 0, .60), (-.34, 0, .80), (-.36, 0, .98)], [.140, .088, .066], 6), '#c98a2e' if cock else b, .04, f), (E((-.385, 0, 1.035), (.080, .064, .070)), '#c98a2e' if cock else b, .02, f)]
    if cock:
        for i in range(14):                                      # 목깃
            t = 2*pi*i/14
            L.append((bend([(-.35+.05*math.cos(t), .055*math.sin(t), .95), (-.30+.10*math.cos(t), .115*math.sin(t), .74), (-.22+.13*math.cos(t), .165*math.sin(t), .58)], [.022, .030, .008], 4), ('#d89a34', '#b8742a')[i % 2], .006, f))
    L += [(K((-.455, 0, 1.030), (-.545, 0, 1.005), .026, .006), '#d8a83a', .006, 'glaze')]
    h = 1.0 if cock else .45
    L += [(E((-.44+.048*i, 0, 1.115+(.030-.014*abs(i-1.5))*h), (.030, .013, .050*h+.012)), '#b8302a', .010, 'skin') for i in range(4)]+[(E((-.445, q*.022, .945), (.024, .014, .042*h+.012)), '#b8302a', .008, 'skin') for q in (-1, 1)]
    for q in (-1, 1):
        for i in range(5):
            L.append((bend([(-.12+.045*i, q*(.180+.004*i), .60-.022*i), (.04+.05*i, q*.215, .555-.018*i), (.24+.03*i, q*(.150-.01*i), .600-.02*i)], [.050, .054, .012], 5), (mul(b, .75), tail if cock and i > 2 else mul(b, 1.15))[i % 2], .008, f))
        L += [(bend([(q*0+.02, q*.075, .36), (.05, q*.080, .20), (.02, q*.080, .035)], [.052, .020, .018], 5), '#d8a83a', .010, 'glaze')]+[(K((.02, q*.080, .020), (.02+u, q*.080+v, .010), .014, .007), '#d8a83a', .004, 'glaze') for u, v in ((-.105, 0), (-.085, .055), (-.085, -.055), (.060, 0))]
    if cock:
        for i in range(9):
            t = (i-4)*.045
            u = i/8
            L.append((bend([(.22, t*.4, .62), (.42+.05*u, t, 1.02-.05*u), (.66, t*1.3, 1.00-.16*u), (.80-.05*u, t*1.5, .70-.18*u)], [.036, .040, .030, .008], 7), (tail, mul(tail, 1.6), '#26405a')[i % 3], .006, f))
    else:
        for i in range(6):
            L.append((bend([(.22, (i-2.5)*.018, .62), (.40, (i-2.5)*.034, .78-.02*abs(i-2.5))], [.045, .016], 4), (b, mul(b, .7))[i % 2], .008, f))
    D_ = []
    for q in (-1, 1):
        D_ += [(E((-.415, q*.062, 1.050), (.017, .012, .017)), '#b8601e', .002, 'bead'), (E((-.415, q*.066, 1.050), (.009, .010, .009)), '#0e0b0c', .001, 'bead')]
    return finish(L, D_, x, y, z, s*1.25, rz+.35, .0125)


def rooster(x, y, z, s=1.0, rz=0.0, c='#d9683a', tail='#2f6f5f'):
    s = s*1.1                                                 # 옛 부품과 같은 크기
    fowl(x, y, z, s*1.08, rz, True, c, mixt(tail, '#16382f', .5))


def owl(x, y, z, s=1.0, rz=0.0, c='#8a6844'):
    """부엉이. 커다란 눈과 귀깃, 겹겹의 깃."""
    f = 'cloth'
    L = [(bend([(0, .03, .18), (0, 0, .42), (0, -.02, .66)], [.175, .215, .170], 7), c, .02, f), (E((0, -.02, .80), (.190, .165, .150)), c, .04, f)]
    for h in range(5):                                           # 가슴의 비늘깃
        for i in range(5-(h % 2)):
            u = (i-(2-.5*(h % 2)))*.068
            L.append((E((u, -.205+.55*u*u*3-(.03 if 1 < h < 4 else 0), .24+.085*h), (.036, .024, .050)), ('#d8c4a0', '#c2a878')[(i+h) % 2], .008, f))
    for q in (-1, 1):
        L += [(E((q*.080, -.150, .815), (.082, .036, .082)), '#d8c4a0', .01, f), (K((q*.110, -.05, .915), (q*.165, -.08, 1.045), .046, .008), mul(c, .8), .02, f)]
        for i in range(5):
            L.append((bend([(q*(.200+.004*i), -.05+.035*i, .60-.02*i), (q*(.225+.002*i), .03+.03*i, .40-.03*i), (q*.150, .11+.012*i, .17-.02*i)], [.050, .050, .012], 5), (mul(c, .72), c)[i % 2], .008, f))
        L += [(E((q*.075, -.115, .030), (.046, .070, .030)), '#c9a23a', .010, 'glaze')]
    L += [(K((0, -.180, .800), (0, -.225, .745), .022, .006), '#3a322c', .005, 'glaze')]
    D_ = []
    for q in (-1, 1):
        D_ += [(E((q*.080, -.185, .820), (.050, .04, .050)), '#d89a2a', .003, 'bead'), (E((q*.080, -.190, .820), (.028, .05, .028)), '#0e0b0c', .002, 'bead'), (E((q*.080-.012, -.19, .834), (.009, .05, .009)), '#ffffff', .001, None)]
    return finish(L, D_, x, y, z, s*1.35, rz, .0120)


def eagle(x, y, z, s=1.0, rz=0.0, fly=True, c='#4a3526', white=False):
    """날개를 편 독수리(매). 얼굴은 -Y."""
    f = 'cloth'
    hd_ = '#e8e2d6' if white else mixt(c, '#a8845c', .35)
    L = [(bend([(0, -.16, 0), (0, .06, -.01), (0, .28, -.02)], [.095, .120, .060], 6), c, .02, f), (E((0, -.255, .035), (.070, .088, .066)), hd_, .04, f), (bend([(0, -.33, .035), (0, -.395, .030), (0, -.410, -.005)], [.030, .020, .006], 4), '#d8a83a', .006, 'glaze')]
    for i in range(7):
        t = (i-3)*.055
        L.append((bend([(t*.4, .24, -.01), (t*1.2, .42, -.01), (t*1.8, .56-.02*abs(i-3), -.02)], [.038, .038, .014], 4), (hd_ if white else mul(c, 1.25), c)[i % 2], .006, f))
    for q in (-1, 1):
        for i in range(15):
            t = i/14
            a = np.array((.08+.62*t, -.10+.06*abs(t-.4), .035+.17*math.sin(pi*min(1, t*1.15)*.62)))
            L.append((bend([tuple(a*(q, 1, 1)), tuple((a+(.03+.10*t*t, .19-.05*t, -.01))*(q, 1, 1)), tuple((a+(.05+.22*t*t, .30-.12*t, .0))*(q, 1, 1))], [.040, .038, .010], 4), (c, mul(c, .72), mul(c, 1.25))[i % 3], .006, f))
        L.append((bend([(q*.06, -.10, .035), (q*.36, -.13, .16), (q*.72, -.03, .19)], [.052, .040, .020], 6), mul(c, 1.2), .015, f))
    D_ = []
    eye_(D_, .056, -.300, .052, .012, '#d8a83a')
    return finish(L, D_, x, y, z, s*1.5, rz, .0125)


def dove(x, y, z, s=1.0, rz=0.0, c='#ebe6da'):
    """흰 비둘기. 날개를 반쯤 폈다."""
    s = s*0.68                                                 # 옛 부품과 같은 크기
    f = 'cloth'
    L = [(bend([(0, -.12, .03), (0, .04, 0), (0, .20, 0)], [.085, .100, .050], 6), c, .02, f), (E((0, -.195, .095), (.056, .064, .054)), c, .05, f), (K((0, -.250, .090), (0, -.295, .078), .013, .005), '#8a6a5a', .004, 'glaze')]
    for i in range(6):
        t = (i-2.5)*.055
        L.append((bend([(t*.4, .18, 0), (t*1.5, .34, .01)], [.030, .024], 4), (c, mul(c, .9))[i % 2], .006, f))
    for q in (-1, 1):
        for i in range(10):
            t = i/9
            a = np.array((.06+.34*t, -.06+.05*t, .06+.24*math.sin(pi*t*.55)))
            L.append((bend([tuple(a*(q, 1, 1)), tuple((a+(.05*t, .15, .02))*(q, 1, 1)), tuple((a+(.10*t, .22-.05*t, .03))*(q, 1, 1))], [.028, .027, .008], 4), (c, mul(c, .92))[i % 2], .006, f))
    D_ = []
    eye_(D_, .046, -.215, .110, .010)
    return finish(L, D_, x, y, z, s*1.6, rz, .0110)


def swallow(x, y, z, s=1.0, rz=0.0, d=1):
    """제비. 긴 날개와 두 갈래 꽁지. d는 날아가는 쪽."""
    s = s*1.1                                                 # 옛 부품과 같은 크기
    k, w, f = '#1f2a44', '#ebe4d8', 'cloth'
    L = [(bend([(0, -.16, 0), (0, .02, 0), (0, .18, 0)], [.060, .078, .036], 6), k, .02, f), (E((0, -.02, -.035), (.058, .150, .052)), w, .02, f), (E((0, -.205, .012), (.052, .056, .050)), k, .03, f), (E((0, -.235, -.012), (.032, .030, .028)), '#9a4226', .01, f), (K((0, -.255, .008), (0, -.290, .002), .010, .003), '#1c1a1a', .003, 'glaze')]
    for q in (-1, 1):
        L += [(bend([(q*.015, .17, 0), (q*.050, .32, 0), (q*.105, .50, .01)], [.024, .018, .005], 5), k, .006, f)]
        for i in range(8):
            t = i/7
            a = np.array((.05+.36*t, -.08+.05*t, .02+.12*math.sin(pi*t*.6)))
            L.append((bend([tuple(a*(q, 1, 1)), tuple((a+(.06*t, .11, 0))*(q, 1, 1)), tuple((a+(.14*t, .16+.06*t, .0))*(q, 1, 1))], [.024, .021, .005], 4), (k, '#2b3a5c')[i % 2], .005, f))
    D_ = []
    eye_(D_, .044, -.225, .022, .009)
    return finish(L, D_, x, y, z, s*1.7, rz+(.9 if d > 0 else -.9), .0110)


def penguin(x, y, z, s=1.0, rz=0.0):
    f = 'cloth'
    k, w = '#22252e', '#ebe6dc'
    L = [(bend([(0, .02, .20), (0, 0, .48), (0, -.01, .74)], [.180, .200, .125], 7), k, .02, f), (E((0, -.075, .44), (.150, .150, .300)), w, .02, f), (E((0, -.02, .90), (.120, .125, .115)), k, .05, f), (K((0, -.130, .895), (0, -.225, .875), .024, .008), '#d8772a', .006, 'glaze')]
    for q in (-1, 1):
        L += [(E((q*.085, -.095, .855), (.050, .045, .040)), '#d8a23a', .015, f), (squash(bend([(q*.165, .0, .70), (q*.250, .0, .50), (q*.265, -.02, .30)], [.050, .060, .020], 6), .5), k, .015, f), (E((q*.085, -.09, .028), (.062, .100, .028)), '#c8762a', .012, 'glaze')]
    D_ = []
    eye_(D_, .070, -.105, .930, .014)
    return finish(L, D_, x, y, z, s*1.35, rz, .0120)


def parrot(x, y, z, s=1.0, rz=0.0, c='#b8302a'):
    """횃대에 앉은 앵무새."""
    f = 'cloth'
    L = [(bend([(0, .06, .34), (0, .0, .54), (0, -.03, .72)], [.100, .125, .090], 7), c, .02, f), (E((0, -.045, .82), (.090, .100, .088)), c, .05, f), (bend([(0, -.130, .835), (0, -.185, .820), (0, -.185, .765)], [.034, .026, .007], 5), '#2a2422', .006, 'glaze')]
    for q in (-1, 1):
        L.append((E((q*.055, -.112, .825), (.036, .026, .036)), '#ece6dc', .01, f))
        for i in range(6):
            L.append((bend([(q*(.110+.004*i), .0+.018*i, .66-.03*i), (q*(.135-.004*i), .06+.02*i, .46-.05*i), (q*.060, .12+.012*i, .24-.05*i)], [.036, .036, .008], 5), ('#c8a02a', '#2f7a52', '#2a5590')[i//2], .006, f))
        L.append((E((q*.045, -.05, .245), (.024, .040, .022)), '#5a5048', .008, 'glaze'))
    for i in range(4):
        L.append((bend([((i-1.5)*.02, .10, .28), ((i-1.5)*.03, .17, .04), ((i-1.5)*.03, .19, -.20+.05*abs(i-1.5))], [.030, .026, .008], 5), (c, '#2a5590')[i % 2], .006, f))
    L += [(K((-.34, -.04, .215), (.34, -.04, .215), .026), '#6a4a30', .004, 'wood'), (K((.0, .02, .0), (0, .0, .21), .030), '#6a4a30', .004, 'wood')]
    D_ = []
    eye_(D_, .066, -.120, .840, .012, '#d8c04a')
    return finish(L, D_, x, y, z, s*1.4, rz+.45, .0115)


# ------------------------------------------------------------------ 물에 사는 것
def fish(x, y, z, s=1.0, rz=0.0, c='#4f86b0', b='#e6e2d8', koi=False, shape=1.0, spots=None):
    """물고기. 머리는 -X. 비늘이 비치고 지느러미가 얇다."""
    f = 'glaze'
    L = [(squash(bend([(-.52, 0, .42), (-.34, 0, .44), (-.02, 0, .44), (.30, 0, .43), (.52, 0, .43)], [.105, .185*shape, .215*shape, .115, .050], 8), .52), c, .02, f), (squash(E((-.08, 0, .34), (.42, .20, .125)), .5), b, .05, f)]
    fin = mixt(c, '#e8e0d0', .25)
    for t in LIN(-1, 1, 9):                                      # 꼬리지느러미
        L.append((squash(bend([(.50, 0, .43+.03*t), (.66, 0, .43+.13*t), (.82-.05*(1-abs(t)), 0, .43+.23*t)], [.034, .028, .010], 4), .35), (fin, mul(fin, .85))[int(abs(t*4)) % 2], .012, f))
    for i in range(7):                                           # 등지느러미
        u = -.22+.075*i
        L.append((squash(bend([(u, 0, .60-.012*i), (u+.05, 0, .72-.022*i), (u+.11, 0, .76-.036*i)], [.026, .020, .007], 4), .35), (fin, mul(fin, .85))[i % 2], .012, f))
    for q in (-1, 1):
        L += [(bend([(-.22, q*.100, .38), (-.10, q*.190, .33), (.0, q*.215, .29)], [.030, .026, .008], 5), fin, .010, f)]
    L += [(squash(bend([(.05, 0, .26), (.13, 0, .18), (.20, 0, .15)], [.030, .024, .008], 4), .4), fin, .010, f)]
    D_ = [(squash(bend([(-.30, 0, .60), (-.255, 0, .44), (-.30, 0, .29)], .012, 5), 3.0), mul(c, .60), .008, None)]
    for q in (-1, 1):
        D_ += [(E((-.445, q*.09, .475), (.040, .06, .040)), '#e8e2d0', .003, 'bead'), (E((-.445, q*.10, .475), (.024, .06, .024)), '#0e0b0c', .002, 'bead')]
    D_ += [(bend([(-.640, -.05, .40), (-.600, 0, .385), (-.640, .05, .40)], .009, 3), mul(c, .4), .004, None)]

    def scale(v, t, p):
        a, w = v[:, 0]*17, v[:, 2]*19
        u = np.modf(a+(np.floor(w) % 2)*.5+40)[0]
        g = np.hypot(u-.5, np.modf(w+40)[0]-.15)
        on = (v[:, 0] > -.26) & (v[:, 0] < .46) & (np.abs(v[:, 1]) > .02)
        t = np.where((on & (g > .62))[:, None], t*.74, t)
        if koi:
            m = fuzz(v[:, 0]+v[:, 1]*.4, v[:, 2], 2.6, 3) > .52
            t = np.where((m & (v[:, 2] > .33))[:, None], lin('#b8421e')*np.where(on & (g > .62), .74, 1)[:, None], t)
        if spots:
            m = fuzz(v[:, 0], v[:, 2], 9.0, 6, 1) > .80
            t = np.where((m & (v[:, 2] > .42) & on)[:, None], lin(spots), t)
        return t
    return finish(L, D_, x, y, z-.10*s, s*1.10, rz, .0125, [scale])


def carp(x, y, z, s=1.0, rz=0.0):
    """비단잉어."""
    fish(x, y, z, s, rz, '#e6ded0', '#ebe6dc', True)


def turtle(x, y, z, s=1.0, rz=0.0, c='#5f7040', sh='#4a4a2c'):
    """거북. 얼굴은 -Y를 본다. 등딱지에 육각 무늬가 있다."""
    c, sh = mixt(c, '#5f6a3c', .5), mixt(sh, '#4a3f24', .5)
    L = [(E((0, .06, .24), (.400, .470, .235)), sh, .02, 'glaze'), (E((0, .06, .155), (.425, .500, .075)), mixt(sh, '#b8a468', .45), .02, 'glaze'), (E((0, .06, .12), (.36, .43, .08)), '#c9b884', .02, 'skin')]
    for q in (-1, 1):
        L += [(bend([(q*.26, -.24, .13), (q*.44, -.36, .11), (q*.53, -.30, .045)], [.092, .078, .046], 5), c, .02, 'skin'), (bend([(q*.27, .38, .12), (q*.41, .49, .09), (q*.45, .55, .035)], [.080, .066, .042], 5), c, .02, 'skin')]
        L += [(E((q*(.53-.03*i), -.335-.012*i, .025), (.013, .026, .013)), '#c9b884', .003, 'glaze') for i in range(3)]
    L += [(bend([(0, -.34, .17), (0, -.50, .22), (0, -.60, .285)], [.092, .078, .082], 5), c, .02, 'skin'), (E((0, -.655, .295), (.088, .115, .078)), c, .03, 'skin'), (K((0, .52, .12), (0, .66, .07), .040, .010), c, .02, 'skin')]
    D_ = [(R([(-.050, -.755, .270), (0, -.775, .262), (.050, -.755, .270)], .007), '#2f3320', .003, None)]
    eye_(D_, .066, -.705, .322, .017)

    def shell_(v, t, p):
        a, b = v[:, 0]*3.4, (v[:, 1]-.06)*3.4/.866
        q = np.round(b)
        d = np.full(len(v), 9.0)
        e2 = np.full(len(v), 9.0)
        for j in (-1, 0, 1):
            r_ = q+j
            o = (np.mod(r_, 2))*.5
            u = np.round(a-o)+o
            for k in (-1, 0, 1):
                e = np.hypot(a-(u+k), (b-r_)*.866)
                e2 = np.where(e < d, d, np.minimum(e2, e))
                d = np.minimum(d, e)
        on = (v[:, 2] > .20) & (np.hypot(v[:, 0]/.42, (v[:, 1]-.06)/.49) < .97)
        g = np.clip((e2-d)/.13, 0, 1)
        return np.where(on[:, None], (lin('#c2ad66')*(1-g[:, None])+(t*(1.25-.7*d[:, None]))*g[:, None]), t)
    return finish(L, D_, x, y, z, s*1.05, rz, .0130, [shell_])


def crab(x, y, z, s=1.0, rz=0.0, c='#b8442a'):
    """꽃게. 얼굴은 -Y를 본다."""
    c = mixt(c, '#a83a20', .5)
    d, f = mul(c, .75), 'glaze'
    L = [(squash(E((0, .02, .22), (.360, .26, .135)), 1.0), c, .02, f)]+[(K((q*(.09*i), -.215+.030*i*i*.35, .215), (q*(.095*i), -.265+.030*i*i*.35, .225), .026, .006), c, .01, f) for q in (-1, 1) for i in range(4)]
    for q in (-1, 1):
        L += [(bend([(q*.28, -.13, .19), (q*.46, -.27, .22), (q*.44, -.40, .24)], [.055, .058, .050], 5), c, .015, f), (E((q*.42, -.46, .255), (.075, .110, .075)), c, .02, f)]
        L += [(bend([(q*.44, -.52, .27), (q*.43, -.62, .29), (q*.37, -.68, .27)], [.040, .032, .008], 5), c, .012, f), (bend([(q*.39, -.52, .235), (q*.36, -.60, .235), (q*.35, -.665, .245)], [.030, .022, .006], 5), '#e2c8b0', .010, f)]
        for i in range(4):
            a = .05+.36*i
            L.append((bend([(q*.30, .02+.05*i, .19), (q*(.52+.02*i), -.02+.12*i, .27), (q*(.68+.01*i), .02+.17*i, .02)], [.040, .032, .009], 6), (c, d)[i % 2], .010, f))
        L += [(K((q*.075, -.200, .270), (q*.085, -.235, .345), .012, .014), c, .005, f), (E((q*.087, -.240, .360), (.024, .024, .026)), '#141012', .003, 'bead')]

    def mott(v, t, p):
        return t*(1+.35*(fuzz(v[:, 0], v[:, 1], 11, 3)-.5))[:, None]+(fuzz(v[:, 0], v[:, 1], 20, 7, 1) > .86)[:, None]*.18
    return finish(L, [], x, y, z, s*1.15, rz, .0125, [mott])


def cetacean(x, y, z, s=1.0, rz=0.0, kind='dolphin', c='#5f7888', spout=False):
    """돌고래, 고래, 상어. 머리는 -X."""
    f = 'glaze'
    D_ = []
    if kind == 'dolphin':
        b = '#d8dcdc'
        L = [(squash(bend([(-.62, 0, .50), (-.40, 0, .62), (0, 0, .64), (.40, 0, .46), (.74, 0, .26)], [.120, .180, .205, .120, .040], 9), .92), c, .02, f), (bend([(-.55, 0, .44), (-.25, 0, .50), (.15, 0, .48), (.45, 0, .34)], [.070, .110, .120, .040], 8), b, .06, f), (bend([(-.68, 0, .455), (-.82, 0, .425), (-.93, 0, .420)], [.062, .044, .028], 5), c, .04, f)]
        L += [(squash(bend([(0, 0, .80), (.10, 0, .94), (.22, 0, .98)], [.075, .045, .010], 5), .4), mul(c, .85), .03, f)]
        D_ += [(bend([(-.92, -.03, .415), (-.76, -.05, .420), (-.62, -.115, .455)], .008, 4), mul(c, .4), .004, None)]
        ey = (-.56, .120, .525)
        fl, tz = (-.28, .15, .50), (.74, .26)
    elif kind == 'shark':
        b = '#dcdedc'
        L = [(squash(bend([(-.78, 0, .46), (-.45, 0, .47), (0, 0, .46), (.45, 0, .44), (.80, 0, .46)], [.050, .180, .205, .110, .036], 9), .92), c, .02, f), (bend([(-.62, 0, .38), (-.25, 0, .34), (.20, 0, .35)], [.070, .110, .070], 7), b, .05, f)]
        L += [(squash(bend([(-.06, 0, .62), (.05, 0, .82), (.16, 0, .90)], [.095, .055, .010], 5), .35), mul(c, .85), .03, f)]
        for t, n in ((1, .32), (-1, .20)):
            L.append((squash(bend([(.80, 0, .46), (.92, 0, .46+t*n*.6), (1.02, 0, .46+t*n)], [.040, .040, .008], 5), .4), c, .02, f))
        D_ += [(squash(bend([(-.34+.055*i, 0, .56), (-.36+.055*i, 0, .42)], .006, 3), 4), mul(c, .45), .003, None) for i in range(4)]
        ey = (-.56, .125, .50)
        fl, tz = (-.20, .16, .36), None
    else:
        b = '#d2d4d0'
        L = [(squash(bend([(-.70, 0, .50), (-.38, 0, .52), (0, 0, .50), (.42, 0, .42), (.82, 0, .46)], [.210, .330, .335, .180, .050], 9), .95), c, .02, f), (squash(bend([(-.68, 0, .36), (-.30, 0, .30), (.15, 0, .32)], [.130, .215, .150], 7), .95), b, .05, f)]
        D_ += [(squash(bend([(-.86, 0, .30+.040*i), (-.40, 0, .19+.038*i), (.05, 0, .22+.030*i)], .006, 5), 6), mul(b, .62), .004, None) for i in range(5)]
        ey = (-.52, .285, .46)
        fl, tz = (-.18, .27, .30), (.82, .46)
        if spout:
            for i in range(7):
                a = 2*pi*i/7
                L.append((bend([(-.22, 0, .84), (-.22+.05*math.cos(a), .05*math.sin(a), 1.10), (-.22+.20*math.cos(a), .20*math.sin(a), 1.20), (-.22+.26*math.cos(a), .26*math.sin(a), 1.05)], [.030, .032, .030, .010], 6), '#dfeaee', .02, 'snow'))
    for q in (-1, 1):
        L.append((spun_(squash(bend([(fl[0], q*fl[1], fl[2]), (fl[0]+.14, q*(fl[1]+.18), fl[2]-.10), (fl[0]+.26, q*(fl[1]+.28), fl[2]-.16)], [.060, .052, .012], 5), 1.0), (0, 0, 0)), mul(c, .85), .02, f))
        if tz:
            L.append((bend([(tz[0], 0, tz[1]), (tz[0]+.10, q*.14, tz[1]+.03), (tz[0]+.20, q*.27, tz[1]+.05)], [.045, .044, .010], 5), mul(c, .85), .02, f))
        D_ += [(E((ey[0], q*ey[1], ey[2]), (.020, .040, .020)), '#0e0b0c', .003, 'bead'), (E((ey[0]-.006, q*(ey[1]+.01), ey[2]+.008), (.006, .040, .006)), '#ffffff', .001, None)]
    return finish(L, D_, x, y, z, s*(1.12 if kind != 'whale' else 1.18), rz, .0145)


def dolphin(x, y, z, s=1.0, rz=0.0, c='#6f9fc8'):
    cetacean(x, y, z, s, rz, 'dolphin', mixt(c, '#56707f', .55))


def whale(x, y, z, s=1.0, rz=0.0, c='#4a7fb8', spout=True):
    cetacean(x, y, z, s, rz, 'whale', mixt(c, '#33485a', .55), spout)


def shark(x, y, z, s=1.0, rz=0.0):
    cetacean(x, y, z, s, rz, 'shark', '#66747c')


def octopus(x, y, z, s=1.0, c=('#e8564a', '#f47a63', '#ffd9c4'), rz=0.0):
    """문어. 다리 여덟에 빨판이 줄지어 있다. 얼굴은 -Y."""
    s = s*1.5                                                 # 옛 부품과 같은 크기
    k = mixt(c[0], '#a8402c', .55)
    f = 'glaze'
    L = [(bend([(0, .0, .42), (0, .06, .72), (0, .16, .98)], [.215, .260, .215], 7), k, .02, f), (E((0, -.02, .34), (.245, .235, .150)), k, .06, f)]
    r = random.Random(4)
    for i in range(8):
        a = 2*pi*i/8+.39
        w = r.uniform(-.35, .35)
        P = [(.14*math.cos(a), .13*math.sin(a), .28), (.40*math.cos(a), .37*math.sin(a), .16), (.66*math.cos(a+w*.5), .60*math.sin(a+w*.5), .07), (.82*math.cos(a+w), .75*math.sin(a+w), .10), (.86*math.cos(a+w*1.5), .78*math.sin(a+w*1.5), .20)]
        L.append((bend(P, [.105, .080, .058, .036, .014], 7), k, .03, f))
        for j in range(8):                                       # 빨판
            t = .22+.09*j
            p = np.array(P[0])*(1-t)+np.array(P[3])*t
            u = np.array((math.cos(a+pi/2), math.sin(a+pi/2), 0))
            if math.sin(a) < .5:
                L.append((E(tuple(p*(1, 1, 0)+u*.05*(1-.5*t)*(1 if i % 2 else -1)+(0, 0, .075*(1-t)+.050)), (.017*(1.2-t),)*3), '#e2b8a4', .003, f))
    D_ = []
    for q in (-1, 1):
        L.append((E((q*.135, -.150, .500), (.068, .062, .066)), k, .02, f))
        D_ += [(E((q*.140, -.205, .505), (.040, .04, .036)), '#d8b45a', .003, 'bead'), (E((q*.140, -.210, .505), (.030, .05, .012)), '#0e0b0c', .002, 'bead')]

    def mott(v, t, p):
        return t*(1+.40*(fuzz(v[:, 0]*1.0+v[:, 1], v[:, 2], 7, 3)-.5))[:, None]
    return finish(L, D_, x, y, z, s*1.05, rz, .0140, [mott])


def frog(x, y, z, s=1.0, rz=0.0, c='#6fc04a'):
    """앉은 개구리. 얼굴은 -Y."""
    c = mixt(c, '#4f7a2c', .5)
    f = 'glaze'
    L = [(bend([(0, .20, .15), (0, .02, .24), (0, -.17, .33)], [.165, .185, .145], 6), c, .02, f), (E((0, -.12, .20), (.145, .150, .120)), '#d8d6a8', .04, f), (E((0, -.22, .37), (.165, .135, .092)), c, .04, f)]
    for q in (-1, 1):
        L += [(bend([(q*.11, .20, .15), (q*.27, .10, .22), (q*.21, .27, .08), (q*.26, .02, .035)], [.095, .078, .050, .030], 6), c, .02, f), (bend([(q*.12, -.14, .21), (q*.18, -.19, .11), (q*.16, -.24, .03)], [.046, .036, .026], 5), c, .015, f)]
        L += [(K((q*.16, -.24, .018), (q*.16+u, -.24+v, .012), .015, .012), c, .004, f) for u, v in ((-.05, -.06), (0, -.075), (.05, -.06))]+[(K((q*.27, .02, .018), (q*.27+q*u, .02+v, .012), .016, .012), c, .004, f) for u, v in ((-.03, -.12), (.03, -.13), (.085, -.10))]
        L += [(E((q*.095, -.215, .455), (.050, .050, .048)), c, .015, f)]
    D_ = [(bend([(-.150, -.26, .355), (0, -.36, .335), (.150, -.26, .355)], .008, 5), '#26361a', .003, None)]
    for q in (-1, 1):
        D_ += [(E((q*.105, -.245, .465), (.034, .04, .034)), '#c9a23a', .003, 'bead'), (E((q*.108, -.250, .465), (.024, .05, .012)), '#0e0b0c', .002, 'bead')]

    def mott(v, t, p):
        return np.where(((fuzz(v[:, 0], v[:, 1]+v[:, 2], 6.5, 4) > .62) & (v[:, 2] > .16) & (t[:, 1] > t[:, 0]))[:, None], t*.55, t)
    return finish(L, D_, x, y, z, s*1.7, rz+.35, .0115, [mott])


def goose(x, y, z, s=1.0, rz=0.0, eat=False, c='#7a6450'):
    """논에 내려앉은 큰기러기. 부리 끝에 주황 띠가 있다. 머리는 -X, eat면 고개를 숙여 낟알을 줍는다."""
    f = 'cloth'
    L = [(bend([(-.24, 0, .50), (.02, 0, .47), (.30, 0, .52)], [.165, .215, .105], 7), c, .02, f), (bend([(.28, 0, .54), (.44, 0, .58), (.54, 0, .59)], [.085, .055, .016], 5), '#e8e0d2', .03, f), (E((-.05, 0, .36), (.24, .16, .13)), mul(c, 1.35), .05, f)]
    N = [(-.26, 0, .56), (-.42, 0, .62), (-.56, 0, .40), (-.62, 0, .20)] if eat else [(-.26, 0, .56), (-.38, 0, .74), (-.36, 0, .94), (-.40, 0, 1.06)]
    L.append((bend(N, [.120, .076, .060, .062], 7), mul(c, .82), .05, f))
    h = np.array(N[-1])
    d = np.array((-.35, 0, -.94)) if eat else np.array((-1., 0, -.10))
    d = d/np.linalg.norm(d)
    L.append((E(tuple(h+d*.02), (.086, .066, .070)), mul(c, .80), .02, f))
    b = h+d*.075
    L.append((bend([tuple(b), tuple(b+d*.075), tuple(b+d*.145)], [.040, .032, .018], 5), '#2a2524', .010, 'glaze'))
    L.append((H(tuple(b+d*.085), .026, .012, (0, pi/2-(1.2 if eat else 0), 0)), '#d8782a', .004, 'glaze'))
    for q in (-1, 1):
        for i in range(7):
            L.append((bend([(-.16+.055*i, q*(.175+.004*i), .56-.020*i), (.04+.055*i, q*(.212-.004*i), .525-.016*i), (.26+.040*i, q*(.140-.014*i), .560-.008*i)], [.050, .056, .013], 5), (c, mul(c, .70), mul(c, 1.25))[i % 3], .008, f))
        L += [(bend([(.02, q*.075, .32), (.05, q*.080, .17), (.02, q*.080, .03)], [.046, .018, .016], 5), '#d8782a', .010, 'glaze')]+[(K((.02, q*.080, .018), (.02+u, q*.080+v, .012), .013), '#d8782a', .006, 'glaze') for u, v in ((-.10, 0), (-.08, -.055), (-.08, .055))]
    D_ = []
    n_ = np.array((0, 1., 0))
    e = h+d*.03+np.array((0, 0, .018))
    for q in (-1, 1):
        D_.append((E(tuple(e+n_*q*.058), (.014, .010, .014)), '#0e0b0c', .001, 'bead'))
    return finish(L, D_, x, y, z, s*1.35, rz, .0125)
