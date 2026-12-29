"""사람과 불상을 빚는 곳. 실제 비율과 옷차림을 따르고, 손에 드는 작은 모형처럼 머리만 조금 크게 한다.

사람의 키는 머리 네 개쯤이다. 몸은 뼈대(어깨, 팔꿈치, 손, 골반, 무릎, 발)를 잡고 그 위에 옷을 입힌다.
장면은 옛 인형의 자리(어깨 z .98, 머리 가운데 z 1.42)로 손과 물건의 자리를 적어 두었다. 여기서 새 몸의 자리로 옮긴다.
"""
from toys import *

E, K, R, B, S, H, O = C.ell, C.cap, C.rope, C.brick, C.spun, C.hoop, C.disc
LIN = np.linspace
RESIN = lambda: glaze('toy', .34, .5, .18, bump=.07)
SKN, SKD, LIP = '#e9b48f', '#c98a68', '#b4564a'
WHT_, RIB = '#efe8dc', '#b8352c'
OLD = ('gat', 'samo', 'king', 'crown', 'plume', 'bun', 'jjok', 'hood', 'helmet', 'bald', 'braid')      # 한복을 입는 사람들
SMALL = .86                                                      # 옛 인형에 견준 크기


def mul(c, k):
    return tuple(np.clip(lin(c)*k, 0, 1))


def mixt(a, b, t):
    return tuple(lin(a)*(1-t)+lin(b)*t)


def cloth_(c):
    """장면이 준 화사한 옷감 빛을 실제 옷감처럼 조금 가라앉힌다."""
    c = lin(c)
    g = float((c*(.299, .587, .114)).sum())
    return tuple(np.clip((g+(c-g)*.86)*(.90 if g > .6 else .94), 0, 1))


def bend(P, r=.1, n=6):
    """점들을 매끈하게 휘어 잇는 관."""
    P = [np.array(p, float) for p in P]
    rs = [r]*len(P) if np.isscalar(r) else list(r)
    X = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
    Q, W_ = [], []
    for i in range(1, len(X)-2):
        a, b, c, d = X[i-1:i+3]
        for t in np.linspace(0, 1, n, endpoint=False):
            Q.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
            W_.append(rs[i-1]*(1-t)+rs[i]*t)
    return R(Q+[tuple(P[-1])], W_+[rs[-1]])


def moved(sh, d):
    """모양을 통째로 옮긴다."""
    f, lo, hi = sh
    d = np.array(d, np.float32)
    return (lambda p: f(p-d)), lo+d, hi+d


def scaled(sh, c, k):
    """점 c를 중심으로 k배."""
    f, lo, hi = sh
    c = np.array(c, np.float32)
    return (lambda p: f((p-c)/k+c)*k), (lo-c)*k+c, (hi-c)*k+c


def drape(c, prof, n=8, amp=.08, seed=1, oval=(1.0, .82), hem=.05, lean=(0.0, 0.0), top=.55, twist=.5, sharp=.8):
    """주름이 흘러내리는 옷자락. prof는 (높이, 반지름), n은 주름 수, amp는 밑단에서의 깊이, top 위로는 주름이 잦아든다."""
    c = np.array(c, np.float32)
    z = np.array([q[0] for q in prof], np.float32)
    r = np.array([q[1] for q in prof], np.float32)
    zs = np.linspace(z[0], z[-1], 160)
    rs = np.interp(zs, z, r)
    ker = np.hanning(11)
    rs = np.convolve(np.pad(rs, 5, 'edge'), ker/ker.sum(), 'valid')
    p1, p2, p3 = seed*1.7, seed*2.9+1, seed*.7+2

    def f(p):
        q = p-c
        t = q[..., 2]
        x, y = (q[..., 0]-lean[0]*t)/oval[0], (q[..., 1]-lean[1]*t)/oval[1]
        rho, a = np.sqrt(x*x+y*y), np.arctan2(y, x)
        u = np.clip((z[-1]-t)/(z[-1]-z[0]), 0, 1)
        w = np.clip((u-(1-top))/max(top, 1e-3), 0, 1)
        b = a+twist*.12*np.sin(3*u+p1)
        g = .60*np.sin(n*b+p1)+.40*np.sin((n*2-3)*b+p2+1.5*u)    # 굵기가 저마다 다른 주름
        g = np.sign(g)*np.abs(g)**sharp
        e = (rho-np.interp(t, zs, rs)*(1+amp*w**1.2*g))*.80*min(oval)
        v = np.maximum(z[0]-t+hem*.5*np.sin(5*a+p3)*np.clip(rho/r[0], 0, 1), t-z[-1])
        rr = .02
        return np.sqrt(np.maximum(e+rr, 0)**2+np.maximum(v+rr, 0)**2)+np.minimum(np.maximum(e, v)+rr, 0)-rr
    m = r.max()*(1+amp)*max(oval)+.05+max(abs(lean[0]), abs(lean[1]))*abs(z[-1])
    return f, c+np.array((-m, -m, z[0]-hem), np.float32), c+np.array((m, m, z[-1]), np.float32)


def front(prof, oval, y0=0.0, lean=(0, 0)):
    """옷 앞면의 y. 깃이나 고름을 붙일 자리를 찾는다."""
    zz, rr = zip(*prof)

    def f(u, h):
        r = float(np.interp(h, zz, rr))
        return y0-oval[1]*math.sqrt(max(.0004, r*r-((u-lean[0]*h)/oval[0])**2))+lean[1]*h
    return f


def tilt(ob, z0, back, side=0.0, w=.10):
    """목 위쪽을 뒤로 젖히고 옆으로 갸웃한다."""
    nod(ob, z0, back, w)
    if side:
        me = ob.data
        p = np.empty(len(me.vertices)*3, np.float32)
        me.vertices.foreach_get('co', p)
        p = p.reshape(-1, 3)
        t = np.clip((p[:, 2]-z0+w)/(2*w), 0, 1)
        t = side*t*t*(3-2*t)
        x, z = p[:, 0].copy(), p[:, 2]-z0
        p[:, 0], p[:, 2] = x*np.cos(t)+z*np.sin(t), z0-x*np.sin(t)+z*np.cos(t)
        me.vertices.foreach_set('co', p.ravel())
        me.update()
    return ob


# ------------------------------------------------------------------ 머리. 가운데가 원점이고 얼굴은 -Y를 본다
def head_(beard=None, joy=False, cheeks=True, brow='#3a2c28', lash=False, skin=SKN):
    """머리뼈, 볼, 턱, 코, 귀와 눈, 눈썹, 입."""
    sd = mixt(skin, SKD, .55)
    L = [(E((0, .015, .035), (.200, .215, .205)), skin, .02), (E((0, -.055, -.085), (.158, .150, .130)), skin, .07), (E((0, -.120, -.185), (.072, .062, .050)), skin, .05)]
    L += [(K((0, -.205, .030), (0, -.238, -.045), .016, .026), skin, .025), (E((0, -.225, -.052), (.036, .026, .020)), skin, .015)]
    L += [(E((q*.203, .030, -.010), (.026, .042, .056)), skin, .010) for q in (-1, 1)]+[(E((q*.105, -.135, -.070), (.060, .055, .050)), skin, .04) for q in (-1, 1)]
    L += [(E((0, -.198, -.118), (.050, .024, .016)), mixt(skin, LIP, .30), .02)]
    D_ = [(E((q*.216, .020, -.010), (.014, .026, .036)), sd, .012) for q in (-1, 1)]
    for q in (-1, 1):
        D_ += [(E((q*.082, -.20, .008), (.050, .08, .034)), mixt(skin, SKD, .40), .014), (E((q*.084, -.21, .004), (.038, .08, .026)), '#d8cdc2', .006), (E((q*.081, -.21, .004), (.028, .08, .030)), '#241a18', .005), (E((q*.081-.010, -.22, .015), (.0085, .08, .009)), '#ffffff', .002)]
        D_ += [(R([(q*.042, -.21, .018), (q*.066, -.21, .036), (q*.096, -.20, .036), (q*.124, -.185, .016)], .0085 if not lash else .0105), '#1f1614', .003)]
        D_ += [(R([(q*.036, -.21, .070), (q*.076, -.21, .084), (q*.126, -.18, .068)], .0095 if not lash else .0070), brow, .005)]
        if cheeks:
            D_ += [(E((q*.118, -.16, -.062), (.044, .07, .030)), mixt(skin, '#e06a58', .42), .030)]
    D_ += [(E((q*.016, -.245, -.066), (.007, .03, .005)), SKD, .004) for q in (-1, 1)]
    if joy:
        D_ += [(E((0, -.20, -.120), (.044, .08, .019)), '#6e2422', .004), (E((0, -.21, -.110), (.036, .08, .007)), '#f6f0e8', .003)]
    elif not beard:
        D_ += [(R([(-.040, -.20, -.112), (0, -.21, -.120), (.040, -.20, -.112)], .0070), '#8c3a34', .003), (E((0, -.21, -.127), (.026, .08, .008)), '#c0665a', .006)]
    if beard:                                                    # 결이 있는 수염
        b2 = mul(beard, .80)
        for i, u in enumerate((-.105, -.075, -.045, -.015, .015, .045, .075, .105)):
            z1 = -.335+.10*(abs(u)/.105)**1.5-.012*(i % 2)
            L.append((bend([(u, -.150-.05*(1-abs(u)*8), -.135), (u*.95, -.195+abs(u)*.35, -.215), (u*.45, -.200+abs(u)*.2, z1)], [.024, .026, .007], 4), (beard, b2)[i % 2], .006))
        L += [(bend([(q*.008, -.232, -.092), (q*.050, -.222, -.098), (q*.092, -.190, -.128)], [.013, .015, .005], 4), beard, .005) for q in (-1, 1)]
        L += [(bend([(q*.188, -.030, -.010), (q*.172, -.080, -.090), (q*.120, -.130, -.150)], [.014, .018, .016], 4), b2, .008) for q in (-1, 1)]
    return L, D_


def locks(hair, ends, root=(0, .05, .235), r0=.062, r1=.020, puff=.045, k=.006):
    """정수리에서 흘러내리는 머리 가닥. ends는 가닥 끝 (x, y, z[, 끝 굵기])."""
    L, a = [], np.array(root, float)
    for i, (x, y, z, *q) in enumerate(ends):
        b = np.array((x, y, z), float)
        m = a*.42+b*.58
        d = m-np.array((0, .015, .03))
        m = m+d/np.linalg.norm(d)*puff
        L.append((bend([tuple(a+np.array((x, y, 0))*.22), tuple(m), (x, y, z)], [r0*.9, r0, q[0] if q else r1], 5), (hair, mul(hair, 1.45), mul(hair, .8))[i % 3], k))
    return L


def hair_(kind, hair, seed=1):
    """머리 모양. 가닥을 얹어 덩어리로 보이지 않게 한다."""
    r = random.Random(seed*7+3)
    j = lambda q=.010: r.uniform(-q, q)
    cap = [(E((0, .035, .062), (.216, .212, .200)), mul(hair, .8), .006)]
    side_ = lambda z0: [(.206, .02, z0), (.210, .08, z0-.03), (.190, .14, z0-.05), (.13, .20, z0-.06), (.05, .225, z0-.065), (-.05, .225, z0-.065), (-.13, .20, z0-.06), (-.190, .14, z0-.05), (-.210, .08, z0-.03), (-.206, .02, z0)]
    if kind == 'short':
        fr = [(-.185+j(), -.085, .055+j()), (-.140+j(), -.165, .105+j()), (-.080+j(), -.205, .115+j(.02)), (-.015+j(), -.215, .105+j(.02)), (.055+j(), -.210, .120+j(.02)), (.120+j(), -.180, .112+j()), (.178+j(), -.100, .062+j())]
        return cap+locks(hair, fr)+locks(hair, side_(-.010))
    if kind in ('bob', 'long', 'tails', 'girl'):
        fr = [(-.160+j(), -.140, .080+j()), (-.105+j(), -.190, .100+j()), (-.045+j(), -.212, .096+j()), (.020+j(), -.215, .104+j()), (.080+j(), -.202, .098+j()), (.140+j(), -.160, .084+j())]
        L = cap+locks(hair, fr)
        if kind == 'bob':
            return L+locks(hair, [(q*x, y, z, .030) for q in (-1, 1) for x, y, z in ((.200, -.085, -.130), (.222, -.010, -.150), (.215, .080, -.160), (.150, .170, -.165), (.050, .215, -.165))], puff=.060)
        if kind == 'long':
            for q in (-1, 1):
                for i, (x, y, z) in enumerate(((.200, -.075, -.36), (.222, .000, -.42), (.215, .075, -.46), (.155, .150, -.48), (.055, .190, -.50))):
                    L.append((bend([(q*.05, .06, .23), (q*(x+.022), y+.02, .06), (q*(x+.018), y+.03, -.16), (q*x*.90, y+.01, z)], [.050, .062, .056, .016], 5), (hair, mul(hair, 1.45), mul(hair, .8))[i % 3], .006))
            return L
        L += locks(hair, side_(-.020))
        for q in (-1, 1):                                        # 양 갈래
            L += [(E((q*.222, .075, .040), (.034, .034, .036)), RIB, .004)]
            for i in range(3):
                L.append((bend([(q*.225, .075+.02*(i-1), .040), (q*(.300+.012*i), .065+.025*(i-1), -.030), (q*(.305+.010*i), .045+.02*(i-1), -.150), (q*.268, .030, -.250+.02*i)], [.028, .036, .032, .008], 5), (hair, mul(hair, 1.45), mul(hair, .8))[i], .005))
        return L
    if kind == 'perm':                                           # 곱슬곱슬한 파마머리
        L = [(E((0, .040, .075), (.205, .200, .185)), mul(hair, .8), .01)]
        for i in range(70):
            t, v = 2.4*i, -.35+1.33*i/69
            q = math.sqrt(max(0, 1-v*v))
            x, y, z = .212*q*math.cos(t), .040+.205*q*math.sin(t), .072+.190*v
            if y < -.10 and z < .125:
                continue
            L.append((E((x, y, z), (.044+j(.006),)*3), (hair, mul(hair, 1.2), mul(hair, .82))[i % 3], .004))
        return L
    if kind in ('jjok', 'braid'):                                # 가르마를 탄 머리
        L = list(cap)
        for q in (-1, 1):
            for i, (y0, x, y, z) in enumerate(((-.150, .125, -.165, .105), (-.105, .180, -.105, .060), (-.050, .205, -.030, .020), (.010, .210, .040, -.010), (.060, .195, .110, -.030))):
                L.append((bend([(q*.006, y0, .235-.25*max(0, -y0-.08)), (q*x*.66, (y0+y)/2-.015, .215), (q*x, y, z), (q*.070, .215, -.060)], [.030, .046, .046, .030], 5), (hair, mul(hair, 1.45))[i % 2], .005))
        if kind == 'jjok':
            return L+[(H((0, .235, -.090), .050, .030, (pi/2, 0, 0)), hair, .006), (E((0, .240, -.090), (.046, .036, .046)), mul(hair, 1.4), .006)]
        for i in range(10):
            L.append((bend([(.030*(-1)**i, .235, -.050-.055*i), (-.016*(-1)**i, .262, -.080-.055*i), (-.030*(-1)**i, .240, -.115-.055*i)], [.026, .036-.0015*i, .020], 3), (hair, mul(hair, 1.45))[i % 2], .004))
        return L+[(E((0, .250, -.640), (.036, .032, .030)), RIB, .004), (bend([(0, .25, -.64), (.030, .262, -.74), (.012, .255, -.86)], [.022, .036, .022], 4), RIB, .004), (bend([(0, .25, -.64), (-.036, .260, -.72), (-.040, .255, -.80)], [.020, .030, .016], 4), mul(RIB, .8), .004)]
    if kind == 'bun':                                            # 빗어 올린 상투
        L = list(cap)
        for i in range(16):
            a = 2*pi*i/16+.2
            z = .115 if math.sin(a) < -.3 else .03 if math.sin(a) < .4 else -.050
            L.append((bend([(.206*math.cos(a), .020+.206*math.sin(a), z), (.170*math.cos(a), .035+.170*math.sin(a), .185), (.030*math.cos(a), .050+.028*math.sin(a), .262)], [.022, .040, .020], 5), (hair, mul(hair, 1.45))[i % 2], .005))
        return L+[(E((0, .050, .290), (.042, .042, .036)), hair, .006), (E((.004, .050, .335), (.050, .050, .034)), mul(hair, 1.4), .005), (H((0, .050, .272), .036, .010), '#c9b48a', .002)]
    return []


def hat_(kind, c, hair, seed=1):
    """머리와 쓰개. (모양, 색, 번짐, 재질) 목록과 칠하기 목록. 머리 가운데가 원점이다."""
    q2 = (-1, 1)
    h_ = lambda L: [(*x[:3], 'hair') if len(x) > 2 else (*x, .006, 'hair') for x in L]
    under = [(E((0, .035, .055), (.214, .210, .180)), mul(hair, .8), .006, 'hair')]
    back = h_(locks(hair, [(.206, -.02, .000), (.208, .06, -.03), (.180, .14, -.05), (.10, .205, -.06), (0, .225, -.065), (-.10, .205, -.06), (-.180, .14, -.05), (-.208, .06, -.03), (-.206, -.02, .000)], puff=.02))
    if kind in ('short', 'long', 'bob', 'tails', 'girl', 'braid'):
        return h_(hair_(kind, hair, seed)), []
    if kind == 'perm':
        return h_(hair_('perm', c or ('#b5aeb0' if hair == '#1f1a1c' else hair), seed)), []
    if kind == 'jjok':                                           # 쪽 찐 머리와 비녀
        k = c or '#d9a93a'
        return h_(hair_('jjok', hair, seed))+[(K((-.135, .252, -.075), (.135, .252, -.100), .012), k, .002, 'gold'), (E((-.152, .252, -.074), (.026, .024, .026)), k, .003, 'gold'), (E((0, -.150, .218), (.020, .016, .014)), '#c8402f', .003, 'glaze')], []
    if kind == 'bun':
        k = cloth_(c or '#efe8dc')
        return h_(hair_('bun', hair, seed))+[(H((0, .010, .122), .210, .022, (-.10, 0, 0), 1.02), k, .003, 'cloth'), (E((.02, .232, .100), (.034, .026, .028)), k, .004, 'cloth'), (bend([(.02, .238, .095), (.06, .275, .02), (.05, .280, -.07)], [.018, .024, .012], 4), k, .003, 'cloth'), (bend([(.02, .238, .095), (-.025, .275, .01), (-.045, .275, -.05)], [.018, .022, .010], 4), mul(k, .88), .003, 'cloth')], []
    if kind == 'gat':                                            # 갓. 말총으로 짠 얇은 챙과 곧은 대우
        k = c or '#1d1a20'
        L = h_(hair_('bun', hair, seed)[:17])+[(H((0, .008, .112), .212, .016, (-.10, 0, 0), 1.02), '#2c2630', .003, 'cloth')]
        L += [(S((0, .055, .205), [(-.030, .430), (-.012, .445), (.004, .435), (.014, .34), (.020, .18)]), k, .006, 'cloth'), (S((0, .055, .210), [(0, .172), (.05, .162), (.20, .140), (.262, .143), (.272, .10)]), k, .006, 'cloth'), (H((0, .055, .232), .170, .011), '#4b4452', .002, 'cloth')]
        L += [(bend([(q*.205, .030, .110), (q*.208, -.030, -.040), (q*.130, -.150, -.180), (0, -.180, -.235)], .008, 5), '#1d1a20', .002, 'cloth') for q in q2]
        L += [(E((0, -.186, -.255-.026*i), (.015, .015, .014)), ('#2a2430', '#c98a3a')[i % 3 == 2], .001, 'glaze') for i in range(9)]
        return L, []
    if kind == 'samo':                                           # 사모
        k = c or '#1d1b21'
        L = under+back+[(S((0, .035, .110), [(0, .222), (.03, .228), (.10, .214), (.135, .19)]), k, .008, 'cloth'), (E((0, .095, .265), (.140, .108, .105)), k, .025, 'cloth'), (E((0, .095, .325), (.110, .086, .060)), k, .02, 'cloth'), (H((0, .028, .122), .222, .012, (-.05, 0, 0), 1.0), '#3a3540', .003, 'cloth')]
        L += [(bend([(q*.150, .150, .200), (q*.240, .160, .212), (q*.390, .150, .214), (q*.460, .135, .180)], [.013, .016, .016, .010], 4), k, .003, 'cloth') for q in q2]
        L += [(E((q*(.33+.045*i), .150-.005*i, .208-.007*i), (.058, .010, .046)), (k, '#35313c')[i % 2], .004, 'cloth') for q in q2 for i in range(3)]
        return L, []
    if kind == 'king':                                           # 익선관
        k = c or '#1d1b21'
        L = under+back+[(S((0, .035, .110), [(0, .222), (.03, .228), (.10, .214), (.135, .19)]), k, .008, 'cloth'), (E((0, .100, .272), (.142, .105, .112)), k, .025, 'cloth'), (H((0, .028, .125), .222, .015, (-.05, 0, 0), 1.0), '#c9962e', .002, 'gold'), (E((0, -.185, .175), (.030, .020, .034)), '#c9962e', .003, 'gold'), (E((0, -.202, .175), (.013, .013, .016)), '#b5302a', .002, 'glaze')]
        L += [(bend([(q*.065, .175, .255), (q*.080, .190, .370), (q*.060, .175, .490), (q*.030, .155, .520)], [.034, .042, .034, .014], 4), '#2b2831', .006, 'cloth') for q in q2]
        return L, []
    if kind == 'crown':                                          # 금관
        g = c or '#d9a62e'
        L = h_(hair_('long', hair, seed)[:1]+hair_('long', hair, seed)[7:])+[(H((0, .012, .135+.024*i), .216-.002*i, .017, (0, 0, 0), 1.0), g, .004, 'gold') for i in range(3)]
        for u, v, a in ((-.145, -.135, -.16), (0, -.200, 0), (.145, -.135, .16)):
            t = lambda w, d=0.0: (u*(1+.12*(w-.18)*2)+a*.5*(w-.18)+d, v, w)
            L += [(K(t(.180), t(.455), .015), g, .003, 'gold'), (E(t(.480), (.026, .016, .034)), g, .003, 'gold')]
            for w in (.275, .365):
                L += [(R([t(w+.055, -.062), t(w, -.062), t(w, .062), t(w+.055, .062)], .012), g, .002, 'gold')]
                L += [(bend([t(w+.050, s_*.062), t(w+.062, s_*.076), t(w+.040, s_*.084)], [.010, .014, .006], 3), '#3f8a68', .002, 'glaze') for s_ in q2]
        L += [(E((u, v, .150), (.016, .012, .016)), ('#a8322c', '#3f8a68')[i % 2], .002, 'glaze') for i, (u, v) in enumerate(((-.165, -.135), (-.085, -.190), (0, -.208), (.085, -.190), (.165, -.135)))]
        for q in q2:
            L += [(E((q*(.215+.004*i), -.050-.006*i, .100-.030*i), (.014, .012, .014)), (g, '#3f8a68')[i == 8], .001, 'gold') for i in range(9)]
        return L, []
    if kind == 'helmet':                                         # 투구
        k = c or '#4a5058'
        L = [(E((0, .030, .100), (.232, .226, .200)), k, .006, 'iron'), (S((0, .030, .235), [(0, .155), (.05, .110), (.10, .052), (.135, .026)]), k, .02, 'iron')]
        L += [(bend([(.226*math.cos(a), .030+.220*math.sin(a), .110), (.180*math.cos(a), .030+.176*math.sin(a), .235), (.030*math.cos(a), .030+.028*math.sin(a), .345)], .0095, 4), '#b8892e', .003, 'gold') for a in LIN(0, 2*pi, 9)[:-1]]
        L += [(H((0, .026, .098), .230, .018, (-.06, 0, 0), .98), '#b8892e', .003, 'gold'), (E((0, -.212, .118), (.120, .050, .014), (-.10, 0, 0)), mul(k, .8), .006, 'iron'), (E((0, -.208, .172), (.034, .020, .042)), '#c9962e', .004, 'gold')]
        for i in range(4):                                       # 목가림 비늘
            L += [(E((q*(.205+.010*i), .030+.010*i, .025-.055*i), (.030, .130, .036)), ('#7a2f28', '#8f3a30')[i % 2], .006, 'cloth') for q in q2]+[(E((0, .215+.010*i, .020-.055*i), (.165, .030, .036)), ('#7a2f28', '#8f3a30')[i % 2], .006, 'cloth')]
            L += [(E((q*(.236+.010*i), -.055+.060*j, .022-.055*i), (.009, .009, .009)), '#d9b45a', .001, 'gold') for q in q2 for j in range(4)]
        L += [(K((0, .030, .350), (0, .030, .480), .010), '#b8892e', .002, 'gold'), (E((0, .030, .490), (.024, .024, .020)), '#c9962e', .003, 'gold')]
        L += [(bend([(0, .030, .500), (.050*math.cos(a), .030+.050*math.sin(a), .520), (.078*math.cos(a), .030+.078*math.sin(a), .430)], [.020, .020, .006], 4), '#a8322a', .004, 'cloth') for a in LIN(0, 2*pi, 10)[:-1]]
        L += [(bend([(q*.205, .000, .020), (q*.180, -.080, -.120), (q*.060, -.165, -.210)], .008, 4), '#5a2a24', .002, 'cloth') for q in q2]
        return L, []
    if kind == 'plume':                                          # 깃털 꽂은 고구려 모자
        k = c or '#24212a'
        L = under+back+[(S((0, .030, .120), [(0, .205), (.05, .198), (.15, .140), (.185, .08)]), k, .01, 'cloth'), (H((0, .015, .120), .212, .018, (-.06, 0, 0), .98), '#a8322a', .003, 'cloth')]
        for q in q2:
            L += [(bend([(q*.120, .045, .190), (q*.180, .060, .340), (q*.290, .060, .500), (q*.350, .050, .580)], [.010, .030, .036, .006], 5), '#efe8dc', .003, 'cloth'), (bend([(q*.120, .035, .190), (q*.176, .042, .340), (q*.276, .040, .480)], .006, 4), '#a89880', .001, 'cloth')]
        L += [(bend([(q*.190, -.020, .105), (q*.200, -.080, -.060), (q*.080, -.170, -.200)], .009, 4), '#a8322a', .002, 'cloth') for q in q2]
        return L, []
    if kind == 'hood':                                           # 머릿수건
        k = cloth_(c or '#efe8dc')
        L = under+[(E((0, .040, .092), (.226, .222, .178)), k, .006, 'cloth')]
        L += [(bend([(.218*math.cos(a), .025+.214*math.sin(a), .095), (.170*math.cos(a), .045+.166*math.sin(a), .215), (.025*math.cos(a), .075+.025*math.sin(a), .278)], [.018, .026, .012], 4), (k, mul(k, .86))[i % 2], .008, 'cloth') for i, a in enumerate(LIN(0, 2*pi, 13)[:-1])]
        L += [(H((0, .015, .098), .216, .019, (-.08, 0, 0), 1.0), mul(k, .92), .004, 'cloth'), (E((0, .240, .070), (.046, .036, .040)), k, .006, 'cloth'), (bend([(0, .245, .060), (.070, .285, -.010), (.080, .290, -.110)], [.022, .040, .020], 4), k, .004, 'cloth'), (bend([(0, .245, .060), (-.065, .285, -.020), (-.090, .285, -.090)], [.022, .036, .018], 4), mul(k, .86), .004, 'cloth')]
        return L, []
    if kind == 'straw':                                          # 밀짚모자
        k = c or '#c9a45a'
        L = under+back+h_(locks(hair, [(-.150, -.150, .070), (-.075, -.200, .085), (0, -.212, .088), (.075, -.200, .085), (.150, -.150, .070)], puff=.02))
        L += [(S((0, .055, .175), [(-.045, .355), (-.022, .368), (.0, .345), (.022, .235), (.045, .198), (.14, .168), (.185, .10)]), k, .006, 'straw')]
        L += [(H((0, .055, .175-.036+.012*i), .350-.030*i, .008), (mul(k, .78), mul(k, 1.1))[i % 2], .002, 'straw') for i in range(5)]+[(H((0, .055, .235+.022*i), .186-.010*i, .008), (mul(k, .78), mul(k, 1.1))[i % 2], .002, 'straw') for i in range(5)]
        L += [(H((0, .055, .222), .194, .016), '#8a3a30', .002, 'cloth')]
        return L, []
    if kind == 'hard':                                           # 안전모
        k = c or '#e0a82a'
        L = under+back+[(E((0, .030, .115), (.234, .230, .185)), k, .005, 'glaze'), (H((0, .022, .100), .236, .016, (-.05, 0, 0), 1.0), mul(k, .9), .006, 'glaze'), (E((0, -.215, .112), (.150, .068, .013), (-.06, 0, 0)), k, .008, 'glaze')]
        L += [(bend([(q*.060, -.205, .160), (q*.064, -.090, .290), (q*.064, .110, .292), (q*.060, .235, .160)], .018, 5), mul(k, 1.06), .010, 'glaze') for q in (-1, 0, 1)]
        L += [(bend([(q*.212, -.010, .080), (q*.198, -.080, -.060), (q*.090, -.165, -.185)], .0075, 4), '#33343a', .001, 'cloth') for q in q2]
        return L, []
    if kind == 'cap':                                            # 야구 모자
        k = cloth_(c or '#35689a')
        L = under+back+[(E((0, .038, .135), (.222, .216, .145)), k, .006, 'cloth'), (H((0, .025, .108), .218, .011, (-.06, 0, 0), 1.0), mul(k, .8), .003, 'cloth')]
        L += [(E((0, -.225, .125), (.130, .105, .013), (-.10, 0, 0)), mul(k, .85), .010, 'cloth'), (E((0, .035, .282), (.018, .018, .010)), mul(k, .75), .002, 'cloth')]
        L += [(bend([(.218*math.cos(a), .035+.212*math.sin(a), .135), (.160*math.cos(a), .036+.155*math.sin(a), .232), (.010*math.cos(a), .036+.010*math.sin(a), .280)], .005, 4), mul(k, .72), .002, 'cloth') for a in LIN(0, 2*pi, 7)[:-1]]
        return L, [(E((0, -.190, .190), (.042, .05, .034)), WHT_, .004)]
    if kind == 'beanie':                                         # 털모자
        k = cloth_(c or '#d8c8a8')
        L = under+back+[(E((0, .038, .140), (.224, .218, .160)), k, .006, 'cloth')]+[(bend([(.224*math.cos(a), .038+.218*math.sin(a), .130), (.178*math.cos(a), .038+.172*math.sin(a), .238), (.020*math.cos(a), .038+.020*math.sin(a), .298)], .016, 4), (k, mul(k, .84))[i % 2], .006, 'cloth') for i, a in enumerate(LIN(0, 2*pi, 19)[:-1])]
        L += [(E((.224*math.cos(a), .028+.218*math.sin(a), .098), (.030, .030, .040)), (mul(k, .92), mul(k, .76))[i % 2], .006, 'cloth') for i, a in enumerate(LIN(0, 2*pi, 23)[:-1])]
        L += [(E((.040*math.cos(a)*math.cos(b), .038+.040*math.sin(a)*math.cos(b), .330+.040*math.sin(b)), (.026, .026, .026)), '#a8322a', .004, 'cloth') for a in LIN(0, 2*pi, 7)[:-1] for b in (-.4, .5)]+[(E((0, .038, .364), (.026, .026, .026)), '#a8322a', .004, 'cloth')]
        return L, []
    if kind == 'bald':
        return [], [(E((0, .02, .16), (.21, .21, .10)), mixt(SKN, '#9a8a80', .22), .05)]
    return h_(hair_('short', hair, seed)), []


# ------------------------------------------------------------------ 사람
SH, HEAD, HIP = np.array((.235, .0, 1.47)), np.array((0, -.015, 1.865)), .97


def place_(h, sit):
    """옛 인형의 손 자리를 새 몸의 자리로."""
    x, y, z = h
    if sit:
        return np.array((x*.80, y*.80-.02, .78+(z-.76)*1.02))
    return np.array((x*.82, y*.82, 1.47+(z-.98)*1.20))


def joint(a, h, q, la=.36, lb=.35):
    """어깨와 손 사이의 팔꿈치."""
    d = h-a
    D_ = max(1e-3, np.linalg.norm(d))
    if D_ > (la+lb)*.985:
        k = D_/(la+lb)*1.015
        la, lb = la*k, lb*k
    t = (la*la-lb*lb+D_*D_)/(2*D_)
    r = math.sqrt(max(1e-4, la*la-t*t))
    u = d/D_
    p = np.array((q*.75, .55, -.75))
    p = p-u*(p@u)
    p = p/max(1e-3, np.linalg.norm(p))
    return a+u*t+p*r


def hand_(L, h, e, q, skin, s=1.0):
    """손. 엄지와 네 손가락을 살짝 오므렸다."""
    d = (h-e)/max(1e-3, np.linalg.norm(h-e))
    side = np.cross(d, (0, 0, 1.0))
    n = np.linalg.norm(side)
    side = side/n if n > .2 else np.array((1.0, 0, 0))
    up = np.cross(side, d)
    c = h+d*.030*s
    L.append((K(tuple(h-d*.02), tuple(c+d*.018*s), .036*s, .040*s), skin, .008, 'skin'))
    for i in range(4):                                           # 손가락
        o = side*(.027-.018*i)*s
        a = c+o+d*.045*s
        L.append((bend([tuple(c+o+d*.012*s), tuple(a+up*.004), tuple(a+d*.030*s-up*.018*s)], [.0140*s, .0130*s, .0105*s], 3), skin, .004, 'skin'))
    L.append((K(tuple(c+side*.034*s*q-d*.010*s), tuple(c+side*.052*s*q+d*.030*s-up*.012*s), .0150*s, .0115*s), skin, .006, 'skin'))


def ringrot(d):
    """방향 d를 축으로 하는 고리의 돌림."""
    d = np.asarray(d, float)
    n = max(1e-3, np.linalg.norm(d))
    return (0, math.acos(float(np.clip(d[2]/n, -1, 1))), math.atan2(d[1], d[0]))


def char(x, y, z, s=1.0, rz=0.0, robe='#8fc4e0', hat='gat', hatc=None, hands=((-.64, -.30, .62), (.50, -.48, .74)), belt=None, pants=None, sit=False, beard=None, hair='#352d38', extra=(), dabs=(), vest=None, cheeks=True, collar=None, sleeve=None, side=None, joy=None, trad=None, lash=None, skin=SKN, big=1.0, look=None):
    """이야기 속 사람. hands는 두 손의 자리, extra는 들고 있는 것(둘 다 옛 인형의 자리로 적는다).

    trad가 참이면 한복과 갖신, 거짓이면 오늘날 옷과 운동화를 입는다. big은 머리 크기의 배율이다.
    """
    seed = 1+int(abs(x*37.3+y*91.7+s*11)*7) % 97
    r = random.Random(seed)
    trad = (hat in OLD) if trad is None else trad
    side = r.choice((-.09, -.05, .05, .09)) if side is None else side
    joy = max(h[2] for h in hands) > 1.28 and not beard and r.random() < .75 if joy is None else joy
    lash = hat in ('jjok', 'long', 'tails', 'bob', 'braid', 'girl') if lash is None else lash
    hair = '#1f1a1c' if isinstance(hair, str) and hair == '#352d38' else hair
    col = cloth_
    robe = col(robe)
    dk = mul(robe, .66)
    pc = col(pants) if pants else (col('#e6dcc8') if trad else mul(robe, .55))
    dz = -.69 if sit else 0.0
    L, D_ = [], []
    add = lambda sh, c, k=.006, m='cloth': L.append((sh, c, k, m))
    dab = lambda sh, c, k=.004, m=None: D_.append((sh, c, k, m))
    lean = (r.choice((-.030, .030)), 0.0)
    fem = hat in ('jjok', 'long', 'tails', 'bob', 'braid', 'girl', 'perm')
    if sit:                                                      # 양반다리
        lean = (0.0, 0.0)
        lc = pc if pants or not trad else robe
        for q in (-1, 1):
            add(bend([(q*.10, .05, .16), (q*.30, -.08, .17), (q*.43, -.26, .115)], [.125, .120, .088], 6), lc, .02)
        add(bend([(.42, -.27, .105), (.15, -.42, .090), (-.18, -.40, .085)], [.086, .078, .062], 6), lc, .012)
        add(bend([(-.42, -.26, .105), (-.18, -.33, .110), (.05, -.30, .10)], [.086, .080, .060], 6), lc, .012)
        for p in ((-.25, -.41, .070), (.13, -.31, .100)):
            add(E(p, (.085, .050, .046)), WHT_ if trad else '#d8d4cc', .006)
        for q in (-1, 1):
            for i in range(3):
                dab(bend([(q*(.18+.07*i), -.12-.03*i, .27-.02*i), (q*(.28+.06*i), -.24, .21-.02*i), (q*(.34+.05*i), -.33, .12)], .010, 4), mul(lc, .68), .008)
        if trad and not pants:
            add(drape((0, -.02, .03), [(0, .40), (.10, .39), (.26, .27), (.34, .22)], 9, .06, seed, (1.05, .80), .01, (0, 0), .7), robe, .03)
        prof, oval = [(.20, .235), (.34, .205), (.52, .200), (.66, .225), (.78, .205), (.835, .135), (.86, .075)], (1.0, .70)
        add(drape((0, .015, 0), prof, 6, .035, seed, oval, .01, lean, .6), robe, .012)
    elif trad and fem and not pants:                             # 치마와 짧은 저고리
        prof, oval = [(.03, .470), (.12, .465), (.45, .400), (.85, .300), (1.15, .215), (1.30, .195)], (1.0, .86)
        sk = col(vest) if vest else robe
        add(drape((0, .01, 0), prof, 17, .070, seed, oval, .02, lean, .95, .8), sk)
        dab(H((0, .01, .065), .470, .020, (0, 0, 0), .86), mul(sk, 1.35), .006)
        for q in (-1, 1):
            add(E((q*.13, -.40, .035), (.055, .10, .034)), WHT_, .004)
            add(bend([(q*.13, -.46, .035), (q*.13, -.51, .050), (q*.13, -.525, .078)], [.036, .026, .010], 3), '#b8545c', .004)
        prof, oval = [(1.17, .205), (1.26, .212), (1.40, .222), (1.485, .195), (1.535, .125), (1.56, .072)], (1.0, .72)
        add(drape((0, .01, 0), prof, 5, .02, seed+2, oval, .008, lean, .8), robe, .008)
    elif trad and not pants:                                     # 두루마기, 관복, 장삼
        prof, oval = [(.07, .365), (.16, .355), (.45, .305), (.80, .255), (1.10, .215), (1.28, .222), (1.42, .222), (1.49, .190), (1.535, .120), (1.56, .072)], (1.0, .74)
        add(drape((0, .01, 0), prof, 9, .085, seed, oval, .025, lean, .74), robe)
        for q in (-1, 1):                                        # 신
            add(E((q*.115+lean[0]*.1, -.250, .045), (.058, .115, .044)), '#241f22' if hat in ('samo', 'king', 'helmet') else WHT_ if hat != 'bald' else '#8a8078', .004)
            if hat not in ('samo', 'king', 'helmet', 'bald'):
                add(E((q*.115+lean[0]*.1, -.265, .026), (.060, .118, .026)), '#2c2628', .004)
        fx = .055                                                # 앞자락이 겹친 선
        F0 = front(prof, oval, .01, lean)
        dab(bend([(fx+.07*(1.2-h), F0(fx+.07*(1.2-h), h), h) for h in LIN(1.22, .09, 7)], .0085, 3), mul(robe, .55), .004)
    elif trad:                                                   # 저고리와 바지
        st = .5 if r.random() < .5 else -.5
        for q in (-1, 1):
            f = -.085 if q*st > 0 else .055
            kx = q*(.135+.02*(q*st > 0))
            add(bend([(q*.095, .01, HIP-.02), (kx, f*.6-.035, .56), (kx, f, .235)], [.135, .125, .098], 6), pc, .012)
            add(bend([(kx, f, .27), (kx, f, .17), (kx, f-.004, .095)], [.086, .068, .054], 4), WHT_ if hat != 'helmet' else '#3a3338', .006)
            for h in (.245, .14):
                add(H((kx, f, h), .072 if h > .2 else .060, .010), mul(pc, .55), .002)
            work = hat in ('bun', 'hood', 'straw')
            add(E((kx, f-.055, .042), (.050, .108, .038)), '#a88a5a' if work else '#2c2628', .006, 'straw' if work else 'cloth')
            for h in (.72, .58, .42):
                dab(bend([(kx-q*.09, f*.6-.10, h+.02), (kx, f*.6-.16, h-.01), (kx+q*.09, f*.6-.10, h+.03)], .009, 4), mul(pc, .68), .008)
        prof, oval = [(.84, .240), (.92, .238), (1.08, .212), (1.26, .222), (1.42, .222), (1.49, .190), (1.535, .120), (1.56, .072)], (1.0, .72)
        add(drape((0, .01, 0), prof, 8, .045, seed, oval, .012, lean, .7), robe, .008)
    elif fem and not pants:                                      # 원피스
        for q in (-1, 1):
            f = -.055 if q*lean[0] > 0 else .035
            add(bend([(q*.085, .01, .70), (q*.095, f*.6-.015, .48), (q*.095, f, .12)], [.080, .058, .040], 5), skin, .01, 'skin')
            add(bend([(q*.095, f, .19), (q*.095, f, .10)], [.047, .047], 3), WHT_, .004)
            add(E((q*.098, f-.050, .042), (.050, .100, .042)), ('#a8403a', '#4a3a5a', '#c0607a')[seed % 3], .005, 'glaze')
        prof, oval = [(.56, .345), (.62, .340), (.85, .262), (1.08, .186), (1.26, .200), (1.42, .208), (1.49, .176), (1.535, .110), (1.56, .066)], (1.0, .76)
        add(drape((0, .01, 0), prof, 11, .095, seed, oval, .015, lean, .60), robe)
        add(H((lean[0]*1.08, .01, 1.085), .190, .016, (0, 0, 0), .76), dk, .004)
    else:                                                        # 셔츠와 바지, 운동화
        st = .5 if r.random() < .5 else -.5
        shoe = ('#b8433a', '#3f6fa0', '#d8d4cc', '#3a3a42')[seed % 4]
        for q in (-1, 1):
            f = -.075 if q*st > 0 else .055
            kx = q*(.115+.015*(q*st > 0))
            add(bend([(q*.090, .01, HIP-.02), (kx*.97, f*.55-.02, .54), (kx, f, .115)], [.112, .088, .072], 6), pc, .010)
            add(E((kx, f-.045, .052), (.054, .108, .050)), shoe, .005)
            add(E((kx, f-.125, .040), (.050, .046, .036)), '#e6e2da', .008)
            add(B((kx, f-.050, .016), (.054, .120, .016), .012), '#ece8e0', .003, 'glaze')
            for h in (.62, .50, .20):
                dab(bend([(kx-q*.07, f*(1-h)-.07, h+.015), (kx, f*(1-h)-.10, h-.01), (kx+q*.07, f*(1-h)-.06, h+.02)], .008, 4), mul(pc, .66), .007)
        prof, oval = [(.86, .212), (.95, .208), (1.10, .200), (1.28, .214), (1.42, .216), (1.49, .184), (1.535, .112), (1.56, .066)], (1.0, .70)
        add(drape((0, .01, 0), prof, 7, .040, seed, oval, .008, lean, .7), robe, .008)
    F = front(prof, oval, .015 if sit else .01, lean)
    nz = 1.545+dz
    # ---- 조끼, 갑옷, 가사
    kas = vest and hat == 'bald'
    if vest and not kas and not (trad and fem):
        lo = max(prof[0][0], (.82 if not sit else .22) if hat != 'helmet' else .52)
        vp = [(lo, float(np.interp(lo, *zip(*prof)))+.016)]+[(h, w+.016) for h, w in prof if lo+.03 < h <= nz-.07]
        vc = col(vest)
        add(drape((0, .01 if not sit else .015, 0), vp, 6, .025, seed+3, oval, .008, lean, .8), vc, .004)
        G_ = front(vp, oval, .01, lean)
        top = vp[-1][0]
        dab(R([(0, G_(0, h_)-.006, h_) for h_ in LIN(lo, top-.05, 6)], .007), mul(vc, .5), .003)
        if hat == 'helmet':                                      # 두정갑: 놋 못과 단
            for h_ in LIN(lo+.05, top-.05, 9):
                for u in LIN(-.17, .17, 7):
                    if abs(u) > .012:
                        add(E((u, G_(u, h_)-.004, h_), (.0095, .008, .0095)), '#d9b45a', .001, 'gold')
            dab(H((0, .01, lo+.012), vp[0][1]+.004, .018, (0, 0, 0), oval[1]), '#7a2f28', .004)
            for q in (-1, 1):
                add(E((q*.262, .0, 1.455+dz), (.085, .105, .070)), '#4a5058', .008, 'iron')
                add(H((q*.268, 0, 1.415+dz), .078, .011, (0, q*.3, 0)), '#b8892e', .002, 'gold')
        else:
            for h_ in LIN(lo+.06, top-.12, 3):
                add(E((.022, G_(.022, h_)-.004, h_), (.012, .008, .012)), '#d8c08a', .001, 'glaze')
    # ---- 깃과 고름, 단추
    if trad and not kas:
        cb = col(collar) if collar else (robe if hat not in ('samo', 'king') else mul(robe, .8))
        if hat in ('samo', 'king'):                              # 단령의 둥근 깃과 흉배
            add(H((0, -.010, nz-.025), .098, .017, (.30, 0, 0), .95), cb, .004)
            add(H((0, -.010, nz-.005), .085, .010, (.30, 0, 0), .95), WHT_, .002)
            bz = 1.30+dz
            by = F(0, bz)
            if hat == 'samo':
                dab(B((0, by, bz), (.088, .06, .088), .01), '#2f4a78', .004)
                dab(E((0, by, bz+.004), (.052, .06, .034)), '#ddd3bd', .006)
                dab(E((-.02, by, bz-.040), (.045, .06, .012)), '#b8545c', .005)
            else:
                dab(E((0, by, bz), (.088, .06, .088)), '#c9962e', .004, 'gold')
                dab(bend([(-.045, by, bz-.03), (.02, by, bz-.045), (.04, by, bz), (-.02, by, bz+.03), (.03, by, bz+.05)], .013, 4), '#a8402c', .004)
                for q in (-1, 1):
                    dab(E((q*.235, -.075, 1.43+dz), (.055, .07, .055)), '#c9962e', .005, 'gold')
        else:
            for q, n_ in ((1, 3), (-1, 4)):                      # 여민 깃. 왼쪽이 위로 온다
                P = [(q*.092, .015, nz-.005), (q*.080, F(q*.080, nz-.075)-.004, nz-.060), (q*.012, F(0, nz-.170)-.010, nz-.165), (-q*.070, F(-.07, nz-.26)-.010, nz-.265)][:n_]
                add(bend(P, [.021, .023, .022, .020][:n_], 5), cb if collar else mul(robe, .86), .004)
                add(bend([(a-q*.017, b-.004, c_+.006) for a, b, c_ in P[:3]], .0085, 5), '#f4efe6', .002)
            if not belt and hat != 'helmet':                     # 고름
                gx, gz = -.060, nz-.235
                gy = F(gx, gz)-.014
                pale = collar and lin(collar).min() > .6
                gc = col(collar) if collar and not pale else ('#a8322a' if fem else mul(robe, .62))
                ln = (.62 if fem else .40) if not sit else .30
                yy = lambda u, h: min(F(u, max(h, prof[0][0]+.01)), -.12)-.014 if not fem or sit else -.86*float(np.interp(h, [.03, .45, .85, 1.15, 1.3], [.47, .40, .30, .215, .195]))-.012
                add(E((gx, gy, gz), (.021, .016, .019)), gc, .003)
                add(bend([(gx, gy, gz), (gx+.060, gy-.006, gz+.026), (gx+.100, gy+.004, gz+.004), (gx+.030, gy-.002, gz-.010)], [.010, .016, .014, .009], 4), gc, .003)
                add(bend([(gx, gy, gz)]+[(gx-.012-.02*t, yy(gx, gz-ln*t), gz-ln*t) for t in (.3, .65, 1.0)], [.012, .020, .020, .017], 5), gc, .003)
                add(bend([(gx, gy, gz)]+[(gx+.030+.012*t, yy(gx+.03, gz-ln*.78*t)-.004, gz-ln*.78*t) for t in (.35, .7, 1.0)], [.012, .019, .019, .015], 5), mul(gc, .8), .003)
    elif not trad:
        cc = col(collar) if collar else ('#ece6da' if not vest else mul(robe, 1.1))
        if hat == 'hard':                                        # 야광 띠
            for h_ in (1.02+dz, 1.24+dz):
                dab(H((lean[0]*h_, .01, h_), float(np.interp(h_, *zip(*prof)))+.004, .017, (0, 0, 0), oval[1]), '#e6dc9a', .003)
            for q in (-1, 1):
                dab(R([(q*.090, F(q*.09, h_), h_) for h_ in (1.24+dz, 1.36+dz, 1.46+dz)], .014), '#e6dc9a', .003)
        elif collar or vest or seed % 3 == 0:                    # 셔츠 깃
            for q in (-1, 1):
                add(bend([(q*.075, .02, nz-.002), (q*.070, F(q*.07, nz-.05)-.004, nz-.030), (q*.016, F(0, nz-.085)-.008, nz-.085)], [.017, .023, .012], 5), cc, .003)
            dab(R([(0, F(0, h_), h_) for h_ in LIN(nz-.10, prof[0][0]+.02, 6)], .004), mul(robe, .6), .003)
            for h_ in LIN(nz-.16, prof[0][0]+.10, 4):
                add(E((.0, F(0, h_)-.002, h_), (.0085, .005, .0085)), '#e8e2d6', .001, 'glaze')
        else:                                                    # 둥근 목둘레
            add(H((0, -.004, nz-.020), .086, .012, (.22, 0, 0), .92), cc, .003)
            if seed % 3 == 1 and not fem:                        # 가로줄 무늬
                for h_ in LIN(prof[0][0]+.06, 1.36+dz, 5):
                    dab(H((lean[0]*h_, .01, h_), float(np.interp(h_, *zip(*prof)))+.004, .013, (0, 0, 0), oval[1]), '#ece6da', .003)
    if kas:                                                      # 가사: 왼쪽 어깨에서 오른쪽 허리로 온몸에 두른 조각 천
        kc = col(vest)
        lo = .50 if not sit else prof[0][0]+.03
        w_ = lambda h: float(np.interp(h, *zip(*prof)))+.020
        f_, a_, b_ = drape((0, .01, 0), [(lo, w_(lo)+.02)]+[(h, w_(h)) for h in LIN(lo+.08, nz-.02, 9)], 8, .055, seed+5, oval, .02, lean, .85)
        edge = lambda p: ((p[..., 2]-(nz-.02))-(p[..., 0]-.17)*1.15)*.65      # 어깨에서 허리로 비스듬한 가장자리
        add((lambda p, f=f_, e=edge: np.maximum(f(p), e(p)), a_, b_), kc, .004)
        for i in range(1, 5):                                    # 조각을 이은 선
            o = -.095*i
            dab(bend([(u, F(u, min(max(nz-.02+(u-.17)*1.15+o, prof[0][0]), nz-.06))-.02, nz-.02+(u-.17)*1.15+o) for u in LIN(.20, -.21, 6)], .006, 3), mul(kc, .55), .003)
        dab(bend([(u, F(u, min(nz-.02+(u-.17)*1.15, nz-.06))-.02, nz-.035+(u-.17)*1.15) for u in LIN(.19, -.20, 6)], .009, 3), '#d8b46a', .003)
        add(H((.085, F(.085, nz-.15)-.036, nz-.145), .021, .0075, (pi/2, 0, 0)), '#c9962e', .002, 'gold')
    if hat == 'bald':                                            # 염주
        for a in LIN(-2.2, 2.2, 21):
            u, h_ = .135*math.sin(a), nz-.055-.135*max(-.3, math.cos(a))
            add(E((u, F(u, min(h_, nz-.04))-.018 if math.cos(a) > -.3 else .02, h_), (.0135, .0135, .0135)), '#5a3324', .001, 'glaze')
    if belt:
        bz = (1.12 if not fem else 1.20)+dz if not sit else .40
        br = float(np.interp(bz, *zip(*prof)))+(.020 if vest else .005)
        by = .01-br*oval[1]
        bc = col(belt)
        if hat in ('samo', 'king', 'crown'):                     # 각대
            add(H((0, .0, bz+.05), br+.025, .017, (-.10, 0, 0), oval[1]+.06), '#3a2420', .003, 'glaze')
            for u in LIN(-.17, .17, 5):
                add(B((u, -math.sqrt(max(.001, (br+.025)**2-u*u))*(oval[1]+.06)-.012, bz+.066), (.026, .009, .021), .006), '#c9962e', .002, 'gold')
        else:
            add(H((lean[0]*bz, .01, bz), br, .021, (0, .03, 0), oval[1]), bc, .004)
            if hat == 'helmet':
                add(B((0, by-.018, bz), (.036, .012, .030), .008), '#c9962e', .002, 'gold')
            elif trad:
                add(E((-.03, by-.010, bz), (.028, .020, .024)), bc, .003)
                add(bend([(-.03, by-.014, bz), (-.055, by-.022, bz-.10), (-.045, by-.030, bz-.23)], [.012, .019, .015], 4), bc, .003)
                add(bend([(-.03, by-.014, bz), (.015, by-.022, bz-.09), (.030, by-.030, bz-.18)], [.012, .018, .013], 4), mul(bc, .82), .003)
            else:
                add(B((0, by-.012, bz), (.024, .008, .019), .005), '#c9b48a', .002, 'gold')
    # ---- 팔과 소매, 손
    sc = col(sleeve) if sleeve else robe
    glove = '#dcd4c4' if hat == 'hard' else skin
    H2 = []
    for q, h in zip((-1, 1), hands):
        a = np.array((q*SH[0]+lean[0]*1.4, SH[1]+.005, SH[2]+dz))
        h = place_(h, sit)
        e = joint(a, h, q)
        H2.append(h)
        fa = h-e
        n_ = max(1e-3, np.linalg.norm(fa))
        w = h-fa/n_*.030
        if trad:
            wide = 1.0 if not pants and hat not in ('helmet', 'plume') else .62
            if fem and not kas:
                wide = .80
            add(bend([tuple(a+(0, 0, -.005)), tuple(a*.45+e*.55), tuple(e), tuple(e*.35+w*.65), tuple(w)], [.092, .088, .092, .090, .072 if wide > .7 else .056], 5), sc, .016)
            horiz = math.hypot(fa[0], fa[1])/n_
            drop = (.165 if wide == 1.0 else .10 if wide > .7 else .045)*(.35+.65*horiz)
            c0 = e*.38+w*.62+np.array((0, 0, -drop*.62))
            add(E(tuple(c0), (max(.07, n_*.52*horiz+.05), .052, drop+.045), (0, 0, math.atan2(fa[1], fa[0]))), sc, .030)
            add(H(tuple(w), .050 if wide > .7 else .042, .013, ringrot(fa)), '#efe8dc' if hat != 'bald' else mul(robe, .7), .004)
            for f_ in (.25, .60):
                p = e*(1-f_)+w*f_
                dab(bend([tuple(p+(0, -.085, .05)), tuple(p+(0, -.095, -.03)), tuple(p+(0, -.06, -.12))], .008, 4), mul(sc, .66), .007)
        elif not vest and not collar and hat != 'hard' and seed % 4 != 0:       # 짧은 소매와 맨팔
            m = a*.42+e*.58
            add(bend([tuple(a), tuple((a+m)/2), tuple(m)], [.088, .084, .078], 5), sc, .014)
            add(bend([tuple(m), tuple(e), tuple(e*.4+h*.6), tuple(h)], [.050, .046, .040, .031], 5), skin, .006, 'skin')
            dab(H(tuple(m), .076, .010, ringrot(e-a)), mul(sc, .72), .003)
        else:                                                    # 긴 소매
            add(bend([tuple(a), tuple(a*.45+e*.55), tuple(e), tuple(e*.4+w*.6), tuple(w)], [.090, .076, .068, .058, .046], 5), sc, .014)
            add(H(tuple(w), .040, .011, ringrot(fa)), mul(sc, .78), .003)
            for f_ in (0, .5):
                p = e*(1-f_)+w*f_
                dab(bend([tuple(p+(-.04, -.06, .03)), tuple(p+(0, -.07, .0)), tuple(p+(.04, -.055, .03))], .008, 4), mul(sc, .66), .006)
        hand_(L, h, e, q, glove, 1.15)
    add(bend([(lean[0]*1.5, .015, 1.50+dz), (lean[0]*1.3, .005, 1.62+dz), (lean[0]*1.1, -.005, 1.72+dz)], [.078, .066, .068], 4), skin, .012, 'skin')
    # ---- 얼굴과 머리
    hc = HEAD+np.array((lean[0]*1.1, 0, dz))
    grey = beard and lin(beard).mean() > .4
    fl, fd = head_(beard, joy, cheeks, '#8d8580' if hat == 'perm' or grey else '#2a201e', lash, skin)
    hl, hd = hat_(hat, hatc, hair if not grey else '#8d8784', seed)
    big = big*1.06
    M = lambda sh: moved(scaled(sh, (0, 0, -.16), big), hc)
    g = C(.03, 0, seed % 9+1)
    for sh, c, k, m in L:
        g.of(m).add(sh, c, k)
    for sh, c, k in fl:
        g.of('skin').add(M(sh), c, k*big)
    for sh, c, k, m in hl:
        g.of(m).add(M(sh), c, k*big)
    # ---- 들고 있는 것: 가장 가까운 손이나 머리를 따라 옮긴다
    old = [np.array(h, float) for h in hands]
    oh, os_ = np.array((0, -.04, 1.42+(-.22 if sit else 0))), np.array((0, 0, .72+(-.10 if sit else 0)))
    A = [(old[0], H2[0]-old[0], 1.0), (old[1], H2[1]-old[1], 1.0), ((old[0]+old[1])/2, (H2[0]+H2[1])/2-(old[0]+old[1])/2, 1.0), (oh, hc-oh, .56), (os_, np.array((0, .10, (1.12 if not sit else .52)-os_[2])), .62)]

    def carry(sh):
        lo, hi = np.array(sh[1], float), np.array(sh[2], float)
        c = (lo+hi)/2
        d = []
        for i, (p, _, _) in enumerate(A):
            d.append(np.linalg.norm(p-np.clip(p, lo, hi))+.35*np.linalg.norm(p-c)*(1 if i < 3 else 1.1)+(.10 if i in (2, 4) else 0))
        i = int(np.argmin(d))
        p, o, k = A[i]
        if i >= 3:                                               # 머리와 몸에 붙은 것은 새 비율에 맞춰 줄인다
            return moved(scaled(sh, tuple(p), k), o)
        if lo[2] < .13 and not sit:                              # 땅을 짚은 것은 그대로 세워 둔다
            o = o*np.array((1, 1, 0))
        return moved(sh, o)
    for sh, c, *q in extra:                                      # 넷째 값은 재질. 없으면 나무 빛깔만 나무로 본다
        g.of(q[1] if len(q) > 1 else 'wood' if woody(lin(c)) else 'resin').add(carry(sh), col(c), *q[:1])
    for sh, c, k, m in D_:
        g.of(m).dab(sh, c, k)
    for sh, c, *q in fd+hd:
        g.of(None).dab(M(sh), c, *(q or (.004,)))
    for sh, c, *q in dabs:
        g.of(None).dab(carry(sh), c, *(q or (.012,)))
    s2 = s*SMALL
    put(tilt(g.bake(min(.0125, .0125/max(.55, min(1.6, s2))), RESIN(), edge=.006), 1.60+dz, .34 if look is None else look, side), x, y, z, rz, s2)


# ------------------------------------------------------------------ 옛 이름으로 부르는 사람들
def hanbok(x, y, z, s=1.0, rz=0.0, top='#fff6e6', skirt='#e8604c', pose=0, ribbon='#ffd25c', flag=False, braid=True, hat=None, side=None):
    """한복 입은 아이. pose 0 두 손 모음, 1 오른손을 번쩍, 2 두 팔을 벌린 춤. hat을 주면 갓 쓴 도령."""
    A = {0: ((-.16, -.50, .80), (.16, -.50, .80)), 1: ((-.62, -.22, 1.52), (.56, -.30, .66)), 2: ((-1.02, -.18, 1.16), (1.02, -.18, 1.20))}[pose]
    X = []
    if flag:                                                     # 손에 든 태극기
        a, b, h = A[0][0]-.03, A[0][1]-.06, A[0][2]+.06
        c = (a+.38, b-.02, h+.62)
        X += [(K((a, b, h-.25), (a, b, h+.92), .018), '#b08850', .002)]+[(B((c[0]-.24+.16*i, c[1]+.02*math.sin(1.6*i), c[2]), (.10, .016, .235), .01), '#f6f2ea', .02) for i in range(4)]
        X += [(E((c[0], c[1]-.018, c[2]+.028), (.090, .012, .060)), '#b8302e', .002), (E((c[0], c[1]-.018, c[2]-.028), (.090, .012, .060)), '#2a4a86', .002)]
        X += [(B((c[0]+q*(.215+.026*(k-1)), c[1]-.018, c[2]+w*(.125-.020*(k-1))), (.007, .010, .038), .002, (0, q*w*.95, 0)), '#26242a', .001) for q in (-1, 1) for w in (-1, 1) for k in range(3)]
    if hat:
        return char(x, y, z, s*1.02, rz, top, 'gat', None if hat in ('#2b2733', '#3a3644') else hat, A, extra=X, collar=ribbon, side=side)
    char(x, y, z, s*1.02, rz, top, 'braid' if braid else 'jjok', None, A, vest=skirt, collar=ribbon, extra=X, side=side, joy=pose > 0)


def _hands(wave):
    dn, up = (.52, -.24, .60), (.62, -.24, 1.40)
    f = lambda q, on: ((q*(up if on else dn)[0]),)+(up if on else dn)[1:]
    return f(-1, wave in (-1, 2)), f(1, wave in (1, 2))


def person(x, y, z, s=1.0, k=0, rz=0.0):
    """구경 온 사람들. k마다 나이와 옷차림이 다르다."""
    k = int(k)
    V = [('#c8443a', 'short', '#3f5a80', None, '#352d38'), ('#e8b83c', 'long', None, None, '#4a3326'), ('#5b8f5c', 'bob', None, None, '#352d38'), ('#4a7fb8', 'cap', '#b8a27c', '#2f4f7a', '#352d38'),
         ('#b87aa8', 'perm', '#4f5566', None, '#352d38'), ('#e8804a', 'cap', '#5a6a4a', '#c8443a', '#352d38'), ('#8fc4b4', 'tails', None, None, '#352d38'), ('#e8e2d4', 'short', '#6a5a48', None, '#3a2a22')]
    a = (k+int(abs(x*13+y*7))*4) % 8
    c, h, p, hc, hr = V[a]
    X = []
    if a == 5:                                                   # 멘 가방
        X = [(B((0, .30, .86), (.20, .10, .22), .05), '#3f7f8f', .01)]
    char(x, y, z, s*.66, rz, c, h, hc, _hands((1, 0, -1, 2)[k % 4]), pants=p, hair=hr, extra=X, vest='#7a5a8a' if a == 4 else None, big=1.10)


def doll(x, y, z, s=1.0, coat='#e8604c', hat='#fff3dc', scarf='#ffd25c', hair='#5b3a2a', rz=0.0, wave=0, seed=1):
    """옷 빛을 골라 세우는 작은 사람. 키는 s쯤이다."""
    q = lin(hat)
    pale = q.min() > .55
    kid = ('short', 'tails', 'bob', 'long')[seed % 4]
    h = kid if pale else 'cap'
    fem = h in ('tails', 'bob', 'long')
    char(x, y, z, s*.66, rz, coat, h, None if h != 'cap' else hat, _hands(wave), pants=None if fem else ('#4a5a72', '#6a5a48', '#3f4a5a')[seed % 3], hair=hair, collar=scarf if seed % 2 else None, big=1.10)


# ------------------------------------------------------------------ 불상
def matof(c):
    """돌인지 쇠인지 금인지 빛깔로 짐작한다."""
    r, g, b = lin(c)
    if r > .5 and b < r*.45:
        return 'gold'
    if g > r*1.12 and g > b*1.02:
        return 'bronze'
    return 'iron' if max(r, g, b) < .34 and b >= r else 'stone'


def bhead(c, hair, crown=False, mat='stone'):
    """부처의 얼굴. 반쯤 감은 눈과 긴 귀, 소라처럼 말린 머리칼."""
    dk, lp = mul(c, .30), mixt(c, '#a8402c', .55 if mat == 'gold' else .22)
    L = [(E((0, .03, .05), (.375, .39, .40)), c, .02), (E((0, -.070, -.15), (.318, .315, .315)), c, .08), (E((0, -.215, -.385), (.135, .115, .095)), c, .06), (E((0, -.13, -.47), (.21, .17, .07)), c, .05)]
    L += [(K((0, -.375, .085), (0, -.455, -.110), .028, .050), c, .035), (E((0, -.425, -.125), (.072, .045, .034)), c, .02)]
    for q in (-1, 1):
        L += [(bend([(q*.310, -.235, .120), (q*.190, -.365, .175), (q*.070, -.395, .125), (q*.030, -.395, .040)], [.013, .020, .022, .018], 5), c, .016), (E((q*.158, -.318, .022), (.108, .062, .056)), c, .020), (E((q*.215, -.225, -.165), (.120, .115, .100)), c, .05)]
        L += [(bend([(q*.372, .030, .150), (q*.420, .010, .030), (q*.408, -.005, -.170), (q*.380, -.020, -.345)], [.036, .055, .044, .060], 5), c, .015)]
    L += [(bend([(-.092, -.345, -.216), (-.036, -.392, -.200), (0, -.392, -.208), (.036, -.392, -.200), (.092, -.345, -.216)], .018, 4), lp, .010), (E((0, -.372, -.243), (.058, .034, .020)), lp, .012)]
    D_ = [(bend([(q*.062, -.40, .012), (q*.155, -.40, -.012), (q*.258, -.33, .016)], .0115, 4), dk, .004) for q in (-1, 1)]+[(bend([(q*.420, -.03, .110), (q*.445, -.03, .0), (q*.425, -.03, -.14)], .018, 4), mul(c, .62), .012) for q in (-1, 1)]
    D_ += [(bend([(-.088, -.40, -.222), (0, -.42, -.222), (.088, -.40, -.222)], .0065, 4), dk, .003)]
    L += [(E((0, -.402, .215), (.026, .018, .026)), '#f4ead0', .003)]
    top = (0, .045, .52)
    L += [(E((0, .045, .115), (.392, .398, .385)), hair, .01)]
    if not crown:
        L += [(E(top, (.190, .190, .165)), hair, .02)]
        n = 210
        for i in range(n):                                       # 나발
            v, t = 1-2*(i+.5)/n, 2.39996*i
            w = math.sqrt(1-v*v)
            d = np.array((w*math.cos(t), w*math.sin(t), v))
            if d[2] < .40-.75*np.clip(d[1]+.45, 0, 1.1) or d[2] < -.42:
                continue
            p = np.array((0, .045, .115))+d*(.396, .402, .390)
            if d[2] > .86:
                continue
            L.append((E(tuple(p), (.040, .040, .040)), (hair, mul(hair, 1.18))[i % 2], .006))
        for j, (h, m) in enumerate(((.06, 11), (.115, 8), (.155, 4))):
            r_ = .190*math.sqrt(max(.02, 1-((h-.0)/.170)**2))
            L += [(E((r_*math.cos(a+j), .045+r_*math.sin(a+j), .52+h-.02), (.036, .036, .036)), (hair, mul(hair, 1.18))[i % 2], .006) for i, a in enumerate(LIN(0, 2*pi, m+1)[:-1])]
        L += [(E((0, -.145, .455), (.030, .022, .030)), '#c04a34' if mat == 'gold' else mul(c, 1.1), .004)]
    else:                                                        # 꽃무늬 보관
        L += [(E((0, .06, .50), (.20, .20, .20)), hair, .03), (H((0, .02, .270), .372, .030, (-.06, 0, 0), 1.0), c, .008)]
        for u, h, w in ((0, .56, .115), (-.215, .50, .095), (.215, .50, .095), (-.335, .42, .070), (.335, .42, .070)):
            y0 = .02-.372*math.sqrt(max(.05, 1-(u/.40)**2))
            L += [(E((u, y0+.01, h-.12), (w, .030, .150)), c, .012), (E((u, y0-.01, h+.03), (w*.45, .026, .060)), c, .012), (E((u, y0-.026, h-.12), (.026, .018, .030)), '#c04a34' if mat == 'gold' else mul(c, 1.15), .004)]
            L += [(H((u, y0-.018, h-.12), w*.62, .012, (pi/2, 0, 0)), mul(c, 1.1), .004)]
        for q in (-1, 1):                                        # 귀 뒤로 흐르는 띠
            L += [(bend([(q*.395, .04, .24), (q*.470, .02, .02), (q*.455, -.02, -.32), (q*.500, -.04, -.62)], [.022, .036, .034, .022], 5), c, .008)]
    return L, D_


def bhand(p, d, nrm_, c, s=1.0, bend_=.0):
    """부처의 손. p는 손목, d는 손가락 방향, nrm_은 손바닥이 보는 쪽."""
    p, d, m = np.array(p, float), np.array(d, float), np.array(nrm_, float)
    d /= np.linalg.norm(d)
    m = m-d*(m@d)
    m /= np.linalg.norm(m)
    t = np.cross(d, m)
    L = [(bend([tuple(p), tuple(p+d*.10*s), tuple(p+d*.20*s)], [.075*s, .098*s, .096*s], 4), c, .02)]
    for i in range(4):
        o = p+d*.24*s+t*(.075-.050*i)*s
        n = (.190, .225, .215, .165)[i]*s
        L.append((bend([tuple(o-d*.05*s), tuple(o+d*n*.5+m*bend_*.02), tuple(o+d*n+m*bend_*.09*s)], [.032*s, .029*s, .021*s], 4), c, .006))
    q = t*.095*s
    L.append((bend([tuple(p+d*.06*s+q*.8), tuple(p+d*.16*s+q*1.45+m*.02*s), tuple(p+d*.26*s+q*1.50+m*.03*s)], [.036*s, .032*s, .022*s], 4), c, .010))
    return L


def lotusseat(z0, r, h, c, oval=.80, n=15, foot=True):
    """연꽃 대좌. 위로 핀 꽃잎과 아래로 젖혀진 꽃잎이 두 겹이다."""
    L = [(C.spun((0, 0, z0), [(0, r*.96), (h*.16, r*.98), (h*.30, r*.80), (h*.44, r*.74), (h*.60, r*.86), (h*.92, r*.97), (h, r*.93)]), mul(c, .82), .01)]
    f, lo, hi = L[0][0]
    L[0] = ((lambda p: f(p*np.array((1, 1/oval, 1), np.float32))*oval, lo*(1, oval, 1), hi*(1, oval, 1)), L[0][1], .01)
    for k, (zz, up) in enumerate(((h*.70, 1), (h*.20, -1))):
        for i in range(n):
            a = 2*pi*(i+.5*k)/n
            if math.sin(a) > .55:
                continue
            p = lambda q, w: (q*r*math.cos(a), q*r*oval*math.sin(a), z0+w)
            L.append((E(p(.93, zz), (.085*r, r*pi/n*.92, h*.27), (0, -.38*up, a)), (c, mul(c, .92))[i % 2], .006))
            L.append((K(p(.99, zz+up*h*.17), p(1.07, zz+up*h*.27), .055*r, .018*r), (c, mul(c, .92))[i % 2], .02))
    return L


def halo_(z0, R_, c, y0=.50, flame=True, body=None):
    """두광. 연꽃잎과 테, 바깥의 불꽃무늬를 새겼다."""
    dk = mul(c, .70)
    L = [(O((0, y0, z0), R_, .045, .03, 1), dk, .004), (H((0, y0-.03, z0), R_*.94, .036, (pi/2, 0, 0)), c, .008), (H((0, y0-.03, z0), R_*.60, .026, (pi/2, 0, 0)), c, .008)]
    n = 14
    L += [(E((R_*.77*math.cos(a), y0-.035, z0+R_*.77*math.sin(a)), (R_*.135, .030, R_*.085), (0, -a, 0)), mul(c, 1.06), .008) for a in LIN(0, 2*pi, n+1)[:-1]]
    if flame:                                                    # 가장자리에 낮게 새긴 불꽃무늬. 위 한가운데만 뾰족하다
        L += [(E((0, y0, z0+R_*.98), (R_*.16, .04, R_*.24)), c, .05), (K((0, y0, z0+R_*1.06), (0, y0, z0+R_*1.34), R_*.10, R_*.02), c, .05)]
        for i, a in enumerate(LIN(-.2, pi+.2, 13)):
            L.append((E((R_*1.0*math.cos(a), y0, z0+R_*1.0*math.sin(a)), (R_*.13, .038, R_*.10), (0, -a+.5*(1 if a < pi/2 else -1), 0)), (c, mul(c, .92))[i % 2], .02))
    if body:
        zb, rb = body
        L += [(O((0, y0+.05, zb), rb, .045, .03, 1), dk, .004), (H((0, y0+.02, zb), rb*.95, .036, (pi/2, 0, 0)), c, .008)]
        L += [(E((rb*.84*math.cos(a), y0+.01, zb+rb*.84*math.sin(a)), (.075, .026, .050), (0, -a, 0)), mul(c, 1.05), .01) for a in LIN(-.55, pi+.55, 21)]
    return L


def buddha(x, y, z, s=1.0, c='#dcc9a9', pose=3, halo=True, rz=0.0, mat=None, seat=True, hair=None, flat=1.0, big=1.0):
    """불상. 키는 4.2쯤이다.

    pose 0 선 여래, 1 구슬을 든 선 보살, 2 반가사유상, 3 손바닥을 보인 앉은 여래, 4 땅을 짚은 앉은 여래(항마촉지인), 5 검지를 감싼 비로자나불, 6 약함을 든 약사여래.
    """
    mat = mat or matof(c)
    c = tuple(np.clip(lin(c)*(.90 if mat == 'stone' else 1.0), 0, 1))
    if mat == 'gold':
        c = tuple(lin('#cf9a45')*.75+lin(c)*.25)
    hair = hair or ('#20262e' if mat == 'gold' else mul(c, .72))
    lt, dk = mul(c, 1.06), mul(c, .66 if mat == 'stone' else .80)
    L, D_ = [], []
    fold = lambda P, r_=.024, n=6: (L.append((bend(P, r_*1.15, n), c, .030)), D_.append((bend([(a, b-.012, h-r_*1.35) for a, b, h in P], r_*.55, n), dk, .022)))
    if pose <= 1:                                                # ---- 선 모습
        z1 = 0.0
        if seat:
            L += lotusseat(0, .78, .40, c)
            z1 = .38
        for q in (-1, 1):
            L += [(E((q*.17, -.32, z1+.05), (.105, .20, .060)), lt, .01)]+[(E((q*.17+(-.062+.031*i), -.50+.012*abs(i-1.5), z1+.045), (.018, .035, .022)), lt, .004) for i in range(5)]
        prof = [(z1+.10, .50), (z1+.30, .47), (1.35, .43), (1.95, .42), (2.35, .50), (2.58, .53), (2.72, .40), (2.80, .17)]
        ov = (1.0, .60)
        L += [(drape((0, .02, 0), prof, 10, .045, 3, ov, .02, (0, 0), .7), c, .01)]
        F = front(prof, ov, .02)
        if pose == 0:                                            # 가슴에서 다리까지 흘러내린 U자 주름
            for i in range(4):
                h = 2.36-.235*i
                w = .33-.02*i
                fold([(-w, F(-w, h+.12)-.005, h+.17), (-w*.52, F(-w*.52, h-.04)-.008, h-.05), (.02*(-1)**i, F(0, h-.16)-.010, h-.16), (w*.52, F(w*.52, h-.04)-.008, h-.05), (w, F(w, h+.12)-.005, h+.17)], .019)
            for q in (-1, 1):                                    # 허벅지를 따라 갈라진 주름
                for i in range(4):
                    h = 1.36-.235*i
                    fold([(q*.045, F(q*.045, h)-.005, h+.08), (q*.17, F(q*.17, h-.09)-.010, h-.075), (q*.32, F(q*.32, h)-.005, h+.10)], .017)
            L += [(E((0, F(0, 2.52)+.05, 2.56), (.20, .10, .17)), lt, .03)]
            fold([(-.22, F(-.22, 2.66)-.01, 2.70), (-.10, F(-.1, 2.46)-.02, 2.44), (.02, F(0, 2.38)-.02, 2.38), (.14, F(.14, 2.48)-.02, 2.47), (.24, F(.24, 2.66)-.01, 2.70)], .034)
        else:                                                    # 보살의 목걸이와 천의
            L += [(E((0, F(0, 2.3)+.06, 2.40), (.33, .12, .26)), lt, .03), (H((0, -.08, 2.56), .27, .026, (.75, 0, 0), .95), mul(c, 1.12), .006)]+[(E((.24*math.sin(a), F(.24*math.sin(a), 2.42)-.015, 2.52-.19*math.cos(a)), (.024, .020, .028)), mul(c, 1.15), .004) for a in LIN(-1.2, 1.2, 9)]
            for i in range(3):
                h = 1.75-.28*i
                fold([(-.40, F(-.40, h+.25)-.01, h+.30), (-.18, F(-.18, h)-.025, h+.02), (0, F(0, h-.06)-.03, h-.06), (.18, F(.18, h)-.025, h+.02), (.40, F(.40, h+.25)-.01, h+.30)], .034)
            for q in (-1, 1):
                for i in range(3):
                    fold([(q*(.10+.10*i), F(q*(.1+.1*i), 1.3)-.012, 1.35), (q*(.11+.11*i), F(q*(.11+.1*i), .9)-.012, .90), (q*(.12+.12*i), F(q*(.12+.1*i), .6)-.012, z1+.18)], .020)
        for q in (-1, 1):                                        # 팔에 걸쳐 길게 드리운 옷자락
            L += [(E((q*.60, -.05, 1.42), (.105, .115, .66)), c, .03)]
            for i in range(3):
                fold([(q*(.545+.055*i), -.155+.02*i, 1.98), (q*(.555+.055*i), -.165+.02*i, 1.45), (q*(.560+.055*i), -.145+.02*i, .88)], .016)
        if pose == 0:
            L += [(bend([(-.47, .02, 2.55), (-.66, -.06, 2.12), (-.62, -.36, 2.02), (-.58, -.50, 2.16)], [.165, .155, .130, .085], 6), c, .02)]+bhand((-.58, -.50, 2.18), (0, -.12, 1), (0, -1, -.1), lt, .92)
            L += [(bend([(.47, .02, 2.55), (.66, -.06, 2.10), (.62, -.36, 1.86), (.58, -.46, 1.72)], [.165, .155, .130, .085], 6), c, .02)]+bhand((.58, -.46, 1.72), (0, -.10, -1), (0, -1, .1), lt, .92)
        else:
            for q in (-1, 1):
                L += [(bend([(q*.47, .02, 2.55), (q*.66, -.08, 2.12), (q*.42, -.42, 1.98), (q*.18, -.55, 2.02)], [.150, .130, .110, .075], 6), c, .02)]
            L += bhand((-.16, -.56, 1.93), (1, -.05, .10), (0, .1, 1), lt, .80)+bhand((.16, -.56, 2.26), (-1, -.05, -.10), (0, .1, -1), lt, .80)+[(E((0, -.60, 2.10), (.105, .105, .115)), '#c9a24a' if mat == 'stone' else '#efe6d0', .004)]
        neck, hz, hk = 2.76, 3.22, .80
    elif pose == 2:                                              # ---- 반가사유상
        L += [(drape((0, .05, 0), [(0, .78), (.12, .80), (.55, .64), (.95, .72), (1.06, .60)], 13, .05, 5, (1, .82), .02, (0, 0), 1.0), mul(c, .85), .01)]
        prof = [(1.0, .44), (1.35, .36), (1.80, .43), (2.08, .47), (2.22, .36), (2.30, .15)]
        L += [(drape((0, .06, 0), prof, 5, .01, 3, (1.0, .62), .01, (0, .02), .5), lt, .01)]
        L += [(bend([(-.24, .0, 1.12), (-.66, -.42, 1.24), (-.40, -.78, 1.16), (.30, -.80, 1.10)], [.24, .22, .17, .13], 6), c, .03), (bend([(.24, .0, 1.10), (.42, -.62, 1.06), (.40, -.78, .62), (.36, -.80, .20)], [.24, .21, .17, .12], 6), c, .03)]
        L += [(E((.36, -.90, .10), (.115, .21, .07)), lt, .01), (E((.44, -.86, 1.13), (.18, .085, .075)), lt, .01)]
        for i in range(5):
            fold([(-.10+.02*i, -.52-.05*i, 1.02-.13*i), (.12, -.66-.03*i, .90-.14*i), (.30, -.86, .86-.13*i)], .020)
            fold([(-.72+.09*i, -.36-.06*i, 1.28-.02*i), (-.58+.10*i, -.66-.02*i, 1.16-.02*i), (-.40+.10*i, -.80, 1.00-.02*i)], .018)
        L += [(bend([(-.42, .06, 2.05), (-.62, -.14, 1.66), (-.50, -.52, 1.36)], [.125, .110, .095], 6), lt, .02), (bend([(-.50, -.52, 1.38), (-.38, -.62, 1.80), (-.24, -.56, 2.24)], [.095, .080, .055], 6), lt, .02)]+bhand((-.24, -.55, 2.22), (.42, -.02, 1), (.2, 1, .1), lt, .66)
        L += [(bend([(.42, .06, 2.05), (.64, -.10, 1.62), (.52, -.50, 1.28), (.34, -.76, 1.22)], [.125, .110, .095, .065], 6), lt, .02)]+bhand((.36, -.74, 1.22), (-.5, -.5, -.25), (.1, .2, -1), lt, .70)
        L += [(H((0, -.02, 2.14), .24, .022, (.6, 0, 0), .9), mul(c, 1.12), .005)]
        neck, hz, hk = 2.26, 2.72, .80
    else:                                                        # ---- 앉은 모습
        L += lotusseat(0, 1.12, .60, c) if seat else []
        o = 0 if seat else -.55
        for q in (-1, 1):
            L += [(bend([(q*.24, .12, 1.00+o), (q*.72, -.06, .96+o), (q*.98, -.34, .82+o)], [.34, .30, .215], 6), c, .05)]
        L += [(bend([(-.98, -.34, .80+o), (-.45, -.58, .80+o), (.24, -.58, .82+o)], [.20, .185, .14], 6), c, .03), (bend([(.98, -.34, .80+o), (.42, -.70, .78+o), (-.30, -.72, .78+o)], [.20, .19, .145], 6), c, .03)]
        L += [(E((-.44, -.76, .92+o), (.20, .085, .085), (.3, 0, .1)), lt, .012)]+[(E((-.62-.012*abs(i-1.5), -.80+.030*i, .945+o), (.034, .018, .022)), lt, .004) for i in range(5)]
        prof = [(.95+o, .56), (1.25+o, .52), (1.65+o, .53), (2.00+o, .60), (2.20+o, .60), (2.34+o, .42), (2.42+o, .17)]
        ov = (1.0, .64)
        L += [(drape((0, .04, 0), prof, 6, .012, 3, ov, .01, (0, 0), .5), c, .02)]
        F = front(prof, ov, .04)
        L += [(E((-.04, F(0, 1.95+o)+.09, 1.98+o), (.33, .13, .33)), lt, .03)]
        for i in range(4):                                       # 왼쪽 어깨에서 흘러내린 옷주름
            d = .20*i
            P = [(.44+.05*i, F(min(.50, .40+.02*i), 2.24+o)-.012, 2.30+o-.05*i), (.30+.03*i, F(.30, 2.05+o)-.022, 2.02+o-d*.8), (.02, F(0, 1.72+o)-.022, 1.70+o-d*.9), (-.26, F(-.26, 1.46+o)-.018, 1.42+o-d*.75), (-.44, F(-.42, 1.25+o)-.0, 1.24+o-d*.5)]
            fold([p for p in P if p[2] > .98+o], .034 if i == 0 else .024)
        fold([(-.40, F(-.40, 2.24+o)-.01, 2.30+o), (-.47, F(-.45, 2.0+o)-.012, 1.98+o), (-.46, F(-.45, 1.7+o)-.012, 1.60+o)], .034)
        for q in (-1, 1):                                        # 무릎 위의 주름
            for i in range(5):
                fold([(q*(1.02-.10*i), -.04-.08*i, 1.12+o-.015*i), (q*(1.04-.17*i), -.40-.05*i, 1.02+o-.02*i), (q*(.84-.17*i), -.80-.012*i, .84+o)], .020)
        if seat:
            for i in range(3):                                   # 대좌로 흘러내린 옷자락
                fold([(-.46+.10*i, -.90, .72-.05*i), (-.20+.04*i, -.965, .58-.075*i), (0, -.98, .55-.08*i), (.20-.04*i, -.965, .58-.075*i), (.46-.10*i, -.90, .72-.05*i)], .024)
        arm = lambda q, P, rs: L.append((bend([(q*a, b, h+o) for a, b, h in P], rs, 6), c, .025))
        if pose in (3, 4, 6):
            arm(1, [(.52, .04, 2.18), (.76, -.10, 1.72), (.62, -.46, 1.34), (.34, -.66, 1.18)], [.19, .175, .150, .085])
            L += bhand((.36, -.66, 1.17+o), (-1, -.10, .02), (0, -.15, 1), lt, .88)
            fold([(.86, -.10, 1.72+o), (.80, -.36, 1.40+o), (.64, -.58, 1.16+o)], .022)
            if pose == 6:                                        # 약함
                L += [(S((.10, -.74, 1.24+o), [(0, .10), (.05, .14), (.13, .135), (.18, .09), (.21, .10), (.24, .03)]), mul(c, 1.12), .004)]
        if pose in (3, 6):
            arm(-1, [(.52, .04, 2.18), (.80, -.10, 1.74), (.78, -.44, 1.56), (.70, -.62, 1.74)], [.19, .175, .145, .085])
            L += bhand((-.70, -.62, 1.76+o), (0, -.14, 1), (0, -1, -.14), lt, .92)
            fold([(-.90, -.12, 1.72+o), (-.90, -.40, 1.42+o), (-.80, -.58, 1.46+o)], .022)
        elif pose == 4:
            arm(-1, [(.52, .04, 2.18), (.80, -.08, 1.74), (.84, -.36, 1.38), (.76, -.58, 1.20)], [.19, .175, .140, .085])
            L += bhand((-.76, -.58, 1.20+o), (.04, -.62, -.80), (0, .8, -.6), lt, .92, .3)
        elif pose == 5:                                          # 지권인
            for q in (-1, 1):
                arm(q, [(.52, .04, 2.18), (.80, -.10, 1.72), (.52, -.50, 1.52), (.10, -.66, 1.60+.12*(q < 0))], [.19, .175, .145, .085])
            L += [(E((0, -.70, 1.62+o), (.115, .100, .125)), lt, .01), (E((0, -.70, 1.84+o), (.110, .100, .115)), lt, .01), (K((0, -.72, 1.70+o), (0, -.72, 2.04+o), .032, .022), lt, .006)]+[(E((-.075+.05*i, -.79, 1.80+o+.035*(k-.5)*2+.03), (.026, .024, .030)), lt, .004) for i in range(4) for k in (0, 1)]
        neck, hz, hk = 2.36+o, 2.94+o, 1.0
    L += [(K((0, .02, neck-.10), (0, -.01, neck+.22), .20*hk, .19*hk), lt, .03)]+[(H((0, .0, neck+.06+.07*i), .195*hk, .017, (.12, 0, 0)), lt, .008) for i in range(2)]
    hl, hd = bhead(lt, hair if pose not in (1, 2) else hair, pose in (1, 2), mat)
    hc = np.array((0, -.03, hz+.06))
    k = hk*big
    L += [(moved(scaled(sh, (0, 0, 0), k), hc), col, q*k) for sh, col, q in hl]
    D_ += [(moved(scaled(sh, (0, 0, 0), k), hc), col, q*k) for sh, col, q in hd]
    HL = halo_(hc[2]+.08, .92*hk*big, c, .46, True, (1.75+(o if pose > 2 else 0), 1.12) if pose > 2 else None) if halo else []
    m = 'granite' if mat == 'stone' else mat
    g = C(.03, 0 if mat != 'stone' else .006, 3)
    for sh, col, *q in L:
        g.of(m if not (isinstance(col, str) and col in ('#20262e', '#f4ead0', '#c04a34')) and col is not hair else 'hair' if mat == 'gold' else m).add(sh, col, *q)
    for sh, col, *q in D_:
        g.of(None if mat != 'gold' else None).dab(sh, col, *(q or (.012,)))
    st = .0225/max(.6, min(1.6, s))
    P = [nod(g.bake(st, STONE_(), edge=.008), neck+.02, .30, .16)]
    if HL:
        g = C(.02, 0, 4)
        for sh, col, *q in HL:
            g.of(m).add(sh, col, *q)
        P.append(g.bake(st*1.3, STONE_(), edge=.008))
    for ob in P:
        ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((s, s*flat, s, 1))
    return P


STONE_ = lambda: glaze('stone', .42, .4, .12, bump=.22, bscale=7)


def smiling(x, y, z, s=1.0, c='#dcc9a9', pose=0, halo=True, rz=0.0, mat=None):
    """옛 이름. 0 선 여래, 1 구슬 든 보살, 2 반가상, 3 이상은 앉은 여래."""
    buddha(x, y, z, s, c, pose, halo, rz, mat)


def reliefbuddha(x, y, z, s=1.0, rz=0.0, cols=('#e2d3bd', '#b5a08a'), hands=0, pose=3):
    """바위에 도드라지게 새긴 부처. hands=1이면 한 손을 들었다."""
    buddha(x, y, z, s*.70, cols[0], pose if hands or pose != 3 else 4, True, rz, 'stone', flat=.52)


def arhat(x, y, z, s=1.0, rz=0.0, k=0, c='#c9bba6'):
    """투박한 화강암을 쪼아 만든 나한. 두건을 쓰거나 손을 모으거나 턱을 괸다."""
    c = tuple(np.clip(lin(c)*.88, 0, 1))
    lt, dk = mul(c, 1.07), mul(c, .42)
    L, D_ = [], []
    fold = lambda P, r_=.030: (L.append((bend(P, r_, 5), c, .02)), D_.append((bend([(a, b-.01, h-r_*1.2) for a, b, h in P], r_*.6, 5), dk, .02)))
    prof = [(0, .62), (.14, .64), (.45, .52), (.85, .46), (1.05, .40), (1.18, .20)]
    L += [(drape((0, .05, 0), prof, 7, .05, k+2, (1.0, .82), .03, (0, 0), .7), c, .03)]
    F = front(prof, (1.0, .82), .05)
    for i in range(3):
        fold([(-.40+.05*i, F(-.40, .9)-.0, 1.00-.20*i), (-.12, F(-.12, .7)-.02, .76-.20*i), (.18, F(.18, .62)-.02, .62-.18*i), (.42, F(.42, .55), .56-.15*i)], .026)
    lean = (-.08, .0, .09)[k % 3]
    hz = 1.52
    hc = np.array((lean, -.04, hz))
    H_ = [(E((0, .02, .03), (.300, .295, .330)), lt, .02), (E((0, -.055, -.12), (.255, .245, .235)), lt, .08), (E((0, -.15, -.285), (.11, .10, .08)), lt, .05), (K((0, -.265, .06), (0, -.330, -.075), .026, .044), lt, .04)]
    for q in (-1, 1):
        H_ += [(bend([(q*.215, -.200, .085), (q*.125, -.275, .125), (q*.035, -.285, .085)], [.018, .026, .022], 4), lt, .02), (E((q*.115, -.245, .015), (.075, .045, .040)), lt, .02), (E((q*.150, -.205, -.115), (.085, .08, .070)), lt, .04), (E((q*.300, .02, -.02), (.040, .060, .110)), lt, .01)]
    e = [(bend([(q*.045, -.33, .000), (q*.115, -.32, .022), (q*.190, -.27, -.004)], .013, 4), dk, .006) for q in (-1, 1)]+[(bend([(-.085, -.31, -.150), (0, -.33, -.182), (.085, -.31, -.150)], .013, 4), dk, .006)]
    if k % 3 == 0:                                               # 두건
        H_ += [(E((0, .060, .080), (.345, .320, .330)), c, .01), (H((0, -.030, .020), .325, .036, (pi/2-.30, 0, 0), 1.05), c, .02), (E((0, .16, -.26), (.36, .26, .16)), c, .05)]
        fold([(-.30, -.24, 1.24), (-.12, -.38, 1.12), (.12, -.38, 1.12), (.30, -.24, 1.24)], .032)
    if k % 3 == 1:                                               # 소매 속에 손을 모음
        for q in (-1, 1):
            L += [(bend([(q*.40, .02, 1.02), (q*.52, -.22, .76), (q*.14, -.50, .72)], [.15, .15, .13], 6), c, .03)]
            fold([(q*.50, -.24, .60), (q*.30, -.50, .56), (q*.08, -.60, .60)], .026)
    elif k % 3 == 2:                                             # 턱을 괸 손
        L += [(bend([(.40, .02, 1.02), (.54, -.24, .74), (.40, -.40, .92), (.27, -.36, 1.20)], [.15, .14, .10, .065], 6), c, .03)]+bhand((.27, -.36, 1.18), (-.12, .02, 1), (-1, .2, .1), lt, .55)
        L += [(bend([(-.40, .02, 1.02), (-.52, -.20, .72), (-.20, -.46, .58)], [.15, .14, .085], 6), c, .03), (E((-.12, -.50, .56), (.10, .07, .06)), lt, .02)]
    else:
        L += [(bend([(q*.40, .02, 1.02), (q*.52, -.20, .70), (q*.22, -.46, .56)], [.15, .14, .085], 6), c, .03) for q in (-1, 1)]+[(E((0, -.52, .60), (.13, .10, .12)), lt, .02)]
    g = C(.04, .010, k+3).of('granite')
    for sh, col, *q in L+[(moved(sh, hc), col, q) for sh, col, q in H_]:
        g.add(sh, col, *q)
    for sh, col, *q in D_+[(moved(sh, hc), col, q) for sh, col, q in e]:
        g.dab(sh, col, *(q or (.012,)))
    put(nod(g.bake(.0165/max(.6, min(1.5, s)), STONE_(), edge=.008), 1.14, .34, .14), x, y, z, rz, s)


def rider_(x, y, z, s, c, k=0):
    """자전거에 탄 사람. 앞은 -X. (x, y, z)는 안장 자리."""
    skin = SKN
    c, p = cloth_(c), ('#3f4f66', '#5a5044', '#4a5a4a', '#6a5a6a')[k % 4]
    g = C(.02, 0, k+1)
    L = [(bend([(.0, 0, .06), (-.10, 0, .42), (-.20, 0, .72)], [.135, .125, .115], 6), c, .02, 'cloth'), (bend([(-.21, 0, .78), (-.25, 0, .92)], [.060, .060], 3), skin, .01, 'skin')]
    for q in (-1, 1):
        d = .16*q
        L += [(bend([(.0, q*.08, .04), (-.24-d*.5, q*.10, -.02+d), (-.16+d*.3, q*.10, -.42+d*.8)], [.100, .080, .052], 6), p, .015, 'cloth'), (E((-.20+d*.3, q*.10, -.47+d*.8), (.100, .046, .042)), '#d8d4cc', .006, 'cloth')]
        L += [(bend([(-.19, q*.15, .70), (-.36, q*.23, .48), (-.62, q*.25, .20)], [.066, .052, .038], 6), c, .012, 'cloth'), (E((-.66, q*.25, .165), (.045, .036, .036)), skin, .006, 'skin')]
    hl, hd = head_(None, True, True, '#2a201e', k % 2 == 1, skin)
    hh, hx = hat_('cap' if k % 2 == 0 else 'tails', ('#b8352c', None, '#2f4f7a', None)[k % 4], '#2a201e', k+1)
    a = -pi/2*.62
    M = Matrix.Rotation(a, 3, 'Z')
    R3 = np.array(M, np.float32)

    def T(sh):
        f, lo, hi = scaled(sh, (0, 0, 0), 1.10)
        b = np.array([(u, v, w) for u in (lo[0], hi[0]) for v in (lo[1], hi[1]) for w in (lo[2], hi[2])]) @ R3.T
        o = np.array((-.27, 0, 1.13), np.float32)
        return (lambda q: f((q-o) @ R3)), b.min(0)+o, b.max(0)+o
    for sh, col, k_, m in L:
        g.of(m).add(sh, col, k_)
    for sh, col, k_ in hl:
        g.of('skin').add(T(sh), col, k_)
    for sh, col, k_, m in hh:
        g.of(m).add(T(sh), col, k_)
    for sh, col, *q in hd+hx:
        g.of(None).dab(T(sh), col, *(q or (.004,)))
    put(g.bake(.0125, RESIN(), edge=.006), x, y, z, 0, s)
