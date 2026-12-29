"""명소의 받침. 단계가 오를수록 높고 화려해진다.

0 나무 받침, 1 돌을 쌓은 받침, 2 기둥을 세운 돌 받침과 등불, 3 금장식을 두른 대리석 받침과 깃발.
주인공도 단계마다 함께 자란다(grow). 어느 도시의 명소든 같은 규칙으로 웅장해진다.
"""
from toys import *
import clay, kit
from net import Net, fuzz, nrm, smooth

LIN = np.linspace
LIFT = (6, 18, 32, 48)                                           # 단계마다 윗면이 올라간 높이(화소 눈금)
NAMES = ('나무 받침', '돌 받침', '등불 단 돌 받침', '금장식 대리석 받침')


def ring(ins, n=48):
    """모서리가 둥근 네모 테. 한 바퀴의 길이도 함께 준다."""
    p = np.array(kit.rounded(W-2*ins, D-2*ins*1.28, max(.3, 1.0-ins*.5), n))
    return np.concatenate([p, p[:1]])


def dense(ins, m=14):
    """곧은 변에도 점을 촘촘히 넣은 테. 무늬를 그리려면 점이 많아야 한다."""
    p = ring(ins, 24)
    o = []
    for a, b in zip(p, p[1:]):
        k = max(1, int(np.hypot(*(b-a))*m))
        o += [a+(b-a)*t for t in LIN(0, 1, k, endpoint=False)]
    return np.array(o+[p[-1]])


BASE = dense(0)
S_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(BASE, axis=0).T))])     # 테를 따라 잰 길이
_f = BASE[:, 1] < -D/2+.02
FRONT = S_[_f].mean()                                            # 앞면 가운데의 자리


def wall(n, prof, col, kind, rows=None):
    """prof는 (높이, 안으로 들어간 만큼) 점들. col은 색이나 f(길이, 높이)→색."""
    h = np.concatenate([[0], np.cumsum([math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(prof, prof[1:])])])
    m = rows or max(2, int(h[-1]/.035))
    t = np.unique(np.concatenate([LIN(0, h[-1], m), h]))
    Z, I = np.interp(t, h, [p[0] for p in prof]), np.interp(t, h, [p[1] for p in prof])
    G = np.empty((len(t), len(BASE), 3), np.float32)
    for j, (z, i) in enumerate(zip(Z, I)):
        k = np.array([1-2*i/W, 1-2*i*1.28/D])
        G[j] = np.concatenate([BASE*k, np.full((len(BASE), 1), z)], 1)
    c = col
    if callable(col):
        s, zz = np.meshgrid(S_-FRONT, Z)
        c = np.clip(col(s, zz), 0, 1)
    n.grid(G, c, kind, flip=True, loop=True)


def lin3(m, a, b):
    return np.where(np.asarray(m)[..., None], a if isinstance(a, np.ndarray) and a.ndim > 1 else lin(a), b if isinstance(b, np.ndarray) and b.ndim > 1 else lin(b))


def rnd(i, j=0, s=3):
    return ((np.sin(np.asarray(i)*127.1+np.asarray(j)*311.7+s*74.7)*43758.5453) % 1)


def planks(s, z):
    i = np.floor(s/.56)
    c = lin('#6f4a30')*(.80+.42*rnd(i))[..., None]*(.84+.34*fuzz(s*9, z*1.1, 1.4, 4, 3))[..., None]
    c = np.where((np.abs(s/.56-i-.5) > .462)[..., None], c*.38, c)
    nail = np.hypot((s/.56-i-.5)*.56, np.minimum(np.abs(z+.62), np.abs(z+1.75))) < .05
    return lin3(nail, '#3a3634', c)


def ashlar(s, z, z0, h=.62, w=1.12, c0='#a39a8b'):
    j = np.floor((z-z0)/h)
    u = s/w+.5*(j % 2)
    i = np.floor(u)
    c = lin(c0)*(.80+.36*rnd(i, j))[..., None]*(.86+.28*fuzz(s*2.4, z*2.4, 1.7, 5, 4))[..., None]
    seam = (np.abs(u-i-.5) > .5-.030/w) | (np.abs((z-z0)/h-j-.5) > .5-.030/h)
    return np.where(seam[..., None], c*.42, c)


def marble(s, z, c0='#e2ddd2', vein='#a9a49c', seed=5):
    f = fuzz(s*.9+z*.6, z*1.3-s*.35, 1.5, seed, 5)
    v = np.exp(-(np.abs(f-.5)/.018)**1.2)*.55+np.exp(-(np.abs(fuzz(s*.6, z*.9+s*.5, 1.8, seed+4, 4)-.52)/.012)**1.2)*.35
    return lin(c0)*(1-v[..., None])*(.94+.10*f)[..., None]+lin(vein)*v[..., None]


GOLD = '#c2933a'


def medal(n, x, z, y, r=.40):
    """금테를 두른 쪽빛 메달과 별."""
    n.rods([(x, y+.06, z), (x, y+.06, z)], [(x, y-.02, z), (x, y-.035, z)], [r, r*.80], [GOLD, '#1f3f5c'], 'gold', 40)
    a = LIN(0, 2*pi, 33)
    n.tube(np.stack([x+r*.90*np.cos(a), np.full(33, y-.03), z+r*.90*np.sin(a)], 1), r*.10, '#d2a448', 'gold', 7, cap=False)
    t = pi/2+LIN(0, 2*pi, 11)
    R_ = np.where(np.arange(11) % 2 == 0, r*.72, r*.30)
    P = np.stack([x+R_*np.cos(t), np.full(11, y-.04), z+R_*np.sin(t)], 1)
    top = np.array((x, y-.14, z))
    for j in range(10):
        V = np.stack([top, P[j], P[j+1]])
        m = np.cross(V[1]-V[0], V[2]-V[0])
        m = m/np.linalg.norm(m)
        m = m if m[1] < 0 else -m
        n.raw(V, np.broadcast_to(m, (3, 3)), [[0, 1, 2]], lin('#e0b558' if j % 2 else '#b98c36'), 'gold', part=n.p+1 if j == 0 else n.p)


def pedestal(level, depth_px):
    """단계에 맞는 받침을 빚는다. 윗면 테두리의 자리와 크기는 어느 단계나 같다."""
    H = depth_px/ZP
    n = Net(level+3)
    fy = -D/2
    inner = [(-.02, .28), (-.16, .33)]
    if level == 0:
        wall(n, [(-H, .16), (-H+.10, .08), (-.34, .03)], planks, 'wood')
        wall(n, [(-.34, .03), (-.33, -.01), (-.06, -.01), (-.01, .04), (0, .10), (-.02, .28)], '#8a5c3a', 'wood')
        wall(n, inner, '#6a452c', 'wood')
    elif level == 1:
        g = lambda s, z: ashlar(s, z, -H+.42, .60, 1.16, '#9c9384')
        wall(n, [(-H, 0), (-H+.36, .0), (-H+.42, .06), (-H+.42, .15)], lambda s, z: ashlar(s, z, -H-.30, 1.0, 1.9, '#8a8276'), 'stone')
        wall(n, [(-H+.42, .15), (-.40, .13)], g, 'stone')
        wall(n, [(-.40, .13), (-.38, .0), (-.08, -.01), (-.02, .04), (0, .10), (-.02, .28)], lambda s, z: ashlar(s, z, -2.0, 2.4, 1.7, '#b5ac9d'), 'granite')
        wall(n, inner, '#8f8678', 'granite')
    elif level == 2:
        br = '#a8823c'
        wall(n, [(-H, 0), (-H+.32, 0), (-H+.34, .05), (-H+.34, .16)], lambda s, z: ashlar(s, z, -H-.30, 1.0, 1.9, '#7d776c'), 'granite')
        wall(n, [(-H+.34, .16), (-H+.62, .16), (-H+.64, .20), (-H+.64, .28)], lambda s, z: ashlar(s, z, -H, 1.2, 1.5, '#8f887c'), 'granite')

        def panel(s, z):
            w = 1.62
            u = np.abs((s/w) % 1-.5)*w                           # 기둥 사이 가운데에서 잰 거리
            v = (z+H-.64)/(H-.64-.74)
            stone = lin('#35564c')*(.72+.60*fuzz(s*1.4+z, z*1.8, 1.8, 6, 5))[..., None]
            p = lin('#b8b0a2')*(.88+.22*fuzz(s*3, z*3, 1.7, 4, 3))[..., None]
            c = lin3(u > w/2-.20, p, stone)
            fr = (np.abs(u-(w/2-.29)) < .020) & (v > .10) & (v < .90) | ((np.abs(v-.10) < .020) | (np.abs(v-.90) < .020)) & (u < w/2-.27)
            return lin3(fr, br, c)
        wall(n, [(-H+.64, .28), (-.74, .26)], panel, 'glaze')
        wall(n, [(-.74, .26), (-.73, .15), (-.62, .15), (-.60, .20), (-.46, .20)], lambda s, z: lin3((np.abs((s/.27) % 1-.5) < .27) & (z > -.60), '#c5bdae', '#8f887c'), 'granite')
        wall(n, [(-.46, .20), (-.45, .02), (-.36, .0), (-.34, .0)], br, 'gold')
        wall(n, [(-.34, .0), (-.08, -.01), (-.02, .04), (0, .10), (-.02, .28)], lambda s, z: ashlar(s, z, -2.0, 2.4, 1.62, '#c0b8a9'), 'granite')
        wall(n, inner, '#8f8678', 'granite')
        for i in range(-3, 3):                                   # 기둥마다 걸린 등
            x = 1.62*(i+.5)
            y = fy+.20
            n.rods([(x, y+.06, -.92)], [(x, y-.16, -.92)], .022, br, 'gold', 7)
            n.rods([(x, y-.15, -1.22)], [(x, y-.15, -1.0)], .085, '#ffd98c', 'glow', 10, r2=.105)
            n.rods([(x, y-.15, -1.00)], [(x, y-.15, -.90)], .125, br, 'gold', 10, r2=.03)
            n.rods([(x, y-.15, -1.27)], [(x, y-.15, -1.22)], .07, br, 'gold', 10, r2=.095)
    else:
        dark = lambda s, z: lin('#1f3a34')*(.70+.75*fuzz(s*1.3+z, z*1.8, 1.8, 6, 5))[..., None]
        z = -H
        for k in range(3):                                       # 세 단 디딤돌, 단마다 금줄
            i0 = .13*k
            wall(n, [(z, i0), (z+.24, i0)], dark, 'glaze')
            wall(n, [(z+.24, i0), (z+.27, i0-.01), (z+.31, i0+.01), (z+.31, i0+.14)], GOLD, 'gold')
            z += .31
        top = -.98
        wall(n, [(z, .40), (z+.06, .30), (z+.14, .30), (z+.20, .38)], '#d8d2c6', 'plaster')
        wall(n, [(z+.18, .37), (top, .35)], marble, 'glaze')
        wall(n, [(top, .35), (top+.02, .24), (top+.10, .24), (top+.12, .29), (top+.30, .29)], lambda s, v: lin3((np.abs((s/.235) % 1-.5) < .26) & (v > top+.12), '#d8ad54', '#7a5a24'), 'gold')
        wall(n, [(top+.30, .29), (top+.32, .12), (top+.42, .10), (top+.46, .02), (top+.56, -.01), (-.30, -.01), (-.26, .02), (-.22, -.01), (-.08, -.01), (-.01, .05), (.01, .12), (-.02, .28)], GOLD, 'gold')
        wall(n, inner, '#8a6426', 'gold')
        w = 1.62
        h0, h1 = z+.16, top+.02
        for i in range(-3, 4):                                   # 금빛 기둥
            x = w*i
            if abs(x) > 4.5:
                continue
            y = fy+.44
            n.rods([(x, y, h0+.16)], [(x, y, h1-.16)], .115, '#e6e1d6', 'plaster', 18, r2=.10)
            for a, r in ((h0+.05, .19), (h0+.12, .155), (h1-.12, .15), (h1-.05, .19)):
                n.box((x, y, a), (r, r*.8, .045), GOLD, 'gold', .015)
        for i in range(-3, 3):
            x = w*(i+.5)
            if abs(x) < 4.4:
                medal(n, x, (h0+h1)/2, fy+.42, min(.42, (h1-h0)*.42))
        # 왼쪽 옆면은 비스듬히 조금 보인다
        for v in (-1.62, 0, 1.62):
            y = v
            n.rods([(-W/2+.34, y, h0+.1)], [(-W/2+.34, y, h1-.1)], .11, '#e6e1d6', 'plaster', 14)
    ob = n.bake(glaze('base', .28, .7, .1, bump=.05, bscale=2.4, dirt=.3))
    return ob


def lamps():
    """받침 모서리에 서는 등불과 깃발. 장면과 함께 빚는다."""
    old = clay.STAGE[0]
    x0, y0 = W/2-.62, D/2-.74
    k, au = '#2f3a38', '#b98f3e'

    def post(n, x, y, h, gold):
        c, m = (au, 'gold') if gold else (k, 'iron')
        n.rods([(x, y, .0), (x, y, .10)], [(x, y, .10), (x, y, h)], [.17, .050], c, m, 14, r2=[.13, .036])
        n.rods([(x, y, h)], [(x, y, h+.05)], .10, c, m, 12, r2=.13)
        n.rods([(x, y, h+.05)], [(x, y, h+.30)], .105, '#ffe2a0', 'glow', 12, r2=.135)
        n.rods([(x, y, h+.30)], [(x, y, h+.44)], .175, c, m, 12, r2=.03)
        n.ball((x, y, h+.47), .035, c, m, 8)
    clay.STAGE[0] = 2
    n = Net(5)
    for q in (-1, 1):
        post(n, q*x0, -y0, .92, False)
    n.bake()
    clay.STAGE[0] = 3
    n = Net(6)
    for q in (-1, 1):                                            # 뒤쪽 모서리의 높은 깃대와 긴 깃발
        x, y, h = q*x0, y0-.10, 2.9
        n.rods([(x, y, 0), (x, y, .12)], [(x, y, .12), (x, y, h)], [.17, .042], au, 'gold', 12, r2=[.12, .030])
        n.ball((x, y, h+.07), (.075, .075, .10), au, 'gold', 10)
        n.rods([(x-q*.03, y-.02, h-.10)], [(x-q*.74, y-.02, h-.10)], .022, au, 'gold', 7)
        U, V = np.meshgrid(LIN(0, 1, 17), LIN(0, 1, 33), indexing='ij')
        wv = .05*np.sin(V*6+U*1.5+q)*V
        tail = 1.75-.28*(1-np.abs(U*2-1))*(V > .80)*((V-.80)/.20)
        G = np.stack([x-q*(.08+.62*U), y-.04-wv, h-.12-tail*V], -1)
        e = (U < .10) | (U > .90) | (V < .045)
        d = np.hypot((U-.5)*.62, (V-.42)*1.75)
        c = lin3(e | ((d > .165) & (d < .20)) | (d < .10), '#d2a448', '#8f1f24')*(1+.30*np.cos(V*6+U*1.5+q)*V)[..., None]
        n.grid(G, np.clip(c, 0, 1), 'cloth', flip=q < 0)
        n.grid(G+[0, .012, 0], np.clip(c*.8, 0, 1), 'cloth', part=n.p, flip=q > 0)
    n.bake()
    clay.STAGE[0] = old


# ------------------------------------------------------------------ 자라는 주인공
GROW = dict(house=((.84, .78), (.93, .90), (1.02, 1.05), (1.10, 1.22)), alive=((.82, .82), (.92, .92), (1.04, 1.04), (1.17, 1.17)),
            calm=((.90, .86), (.96, .94), (1.02, 1.03), (1.07, 1.08)))
LIVE = [clay.KINDS.index(k) for k in ('skin', 'fur')]
INV = np.array(SKEW.inverted().to_3x3(), np.float32)


def bounds(ob):
    m = len(ob.data.vertices)
    co = np.empty(m*3, np.float32)
    ob.data.vertices.foreach_get('co', co)
    v = co.reshape(-1, 3) @ INV.T
    return v.min(0), v.max(0)


def alive(ob):
    a = ob.data.attributes.get('kind')
    if a is None:
        return False
    k = np.empty(len(ob.data.vertices), np.int32)
    a.data.foreach_get('value', k)
    return np.isin(k, LIVE).mean() > .16


SIDE = dict(house=((.92, .88), (.96, .95), (1.01, 1.04), (1.05, 1.13)), alive=((.90, .90), (.96, .96), (1.02, 1.02), (1.08, 1.08)), calm=((.94, .92), (.97, .96), (1.01, 1.02), (1.04, 1.05)))   # 곁에 선 두 번째 주인공은 조금만 자란다


def piles(S):
    """포개지거나 맞닿은 것들을 한 무리로 묶는다. (물체들, 아래 귀, 위 귀) 작은 것부터 제 임자를 찾아 붙는다."""
    G = [[[o], a.copy(), b.copy()] for o, a, b in S]
    vol = lambda g: float(np.prod(np.maximum(g[2]-g[1], .05)))
    while True:
        best = None
        for i, a in enumerate(G):
            for j, b in enumerate(G):
                if i == j or vol(b) > vol(a):
                    continue
                c = (b[1]+b[2])/2                                # b의 가운데가 a 안에 들고, a보다 훨씬 넓지 않으며, 위아래로 떨어져 있지 않다
                if np.all(c[:2] > a[1][:2]-.05) and np.all(c[:2] < a[2][:2]+.05) and np.all((b[2]-b[1])[:2] < (a[2]-a[1])[:2]*1.30+.5) and b[1][2] < a[2][2]+.25 and b[2][2] > a[1][2]-.25:
                    if max((np.maximum(a[2], b[2])-np.minimum(a[1], b[1]))[:2]) > 7.6:
                        continue
                    if best is None or vol(a) < best[0]:
                        best = (vol(a), i, j)
        if best is None:
            return G
        _, i, j = best
        a, b = G[i], G[j]
        G[i] = [a[0]+b[0], np.minimum(a[1], b[1]), np.maximum(a[2], b[2])]
        del G[j]


def hero(obs):
    """장면의 주인공을 고른다. 처음부터 서 있는 것 가운데 가장 크고 가운데에 있는 무리다. 두세 번째로 큰 무리도 조금 자란다."""
    A = [(o, *bounds(o)) for o in obs if not o['ground'] and len(o.data.vertices) > 8]
    G = piles([q for q in A if q[0]['st'] == 0 and q[1][2] < 6 and max((q[2]-q[1])[:2]) < 7.4])

    def score(g):
        w, d, h = np.maximum(g[2]-g[1], .05)
        if h < .45 or g[1][2] > 2.0:
            return 0
        cx, cy = (g[1]+g[2])[:2]/2
        return h**1.25*math.sqrt(w*d)*math.exp(-(cx*cx+(cy-.6)**2)/(2*2.7**2))
    G = sorted(((score(g), g) for g in G), key=lambda q: -q[0])
    out, took = [], set()
    for v, (mine, lo, hi) in G[:4]:
        if v <= 0 or out and (v < .36*out[0]['v'] or hi[2]-lo[2] < .42*out[0]['size'][2]):
            continue
        own = {o.name for o in mine}
        for o, a, b in A:
            if o.name in took or o.name in own or o.get('sky'):
                continue
            c = (a+b)/2
            fit = np.all(b[:2]-a[:2] < (hi-lo)[:2]*1.35+.6)
            into = np.all(c[:2] > lo[:2]-.05) and np.all(c[:2] < hi[:2]+.05) and fit and a[2] < hi[2]+.6
            # 나중에 처마나 몸에 다는 것(등, 깃발, 꽃줄)도 함께 자라야 지붕 속에 묻히지 않는다
            hung = o['st'] > 0 and a[2] > lo[2]+.30*(hi[2]-lo[2]) and b[2] < hi[2]+.6 and min(b[0], hi[0])-max(a[0], lo[0]) > .45*(b[0]-a[0]) and a[1] < hi[1] and b[1] > lo[1]-(1.1 if a[2] > lo[2]+.42*(hi[2]-lo[2]) else .45)
            if (into and o['st'] > 0) or hung:
                own.add(o.name)
        took |= own
        base = np.array(((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, max(0, lo[2])), np.float32)
        big = max(mine, key=lambda o: len(o.data.vertices))
        out.append(dict(own=own, c=np.array(SKEW.to_3x3(), np.float32) @ base, kind='alive' if alive(big) else 'calm' if big.get('calm') else 'house', size=hi-lo, lo=lo, hi=hi, v=v, main=not out))
        if len(out) == 3:
            break
    return out


def grow(H, name, t):
    """t단계에서 그 물체의 점을 옮기는 함수. 주인공이 아니면 None."""
    for h in H or ():
        if name in h['own']:
            a, b = (GROW if h['main'] else SIDE)[h['kind']][t]
            k, c = np.array((a, a, b), np.float32), h['c']
            return lambda v: c+(v-c)*k
    return None


def record(H):
    """자란 것들을 적어 둔다. 창문 불빛이나 연기 같은 움직임이 주인공을 따라가게 하는 데 쓴다."""
    r = lambda v: [round(float(q), 3) for q in v]
    return [dict(c=r(h['c']), lo=r(h['lo']), hi=r(h['hi']), k=(GROW if h['main'] else SIDE)[h['kind']]) for h in H or ()]


SAME = dict(spray='foam', steam='smoke', sway='leaf', forge='motes', fire='motes', signal='beacon')  # 게임이 그릴 줄 아는 움직임으로


def track(kind, G, xyz=None, xy=None):
    """움직임의 자리를 단계마다 117×144 그림 위 좌표로. xyz는 장면 속 자리, xy는 예전 마지막 단계 그림에서 잰 자리다."""
    se, ce = math.sin(kit.EL), math.cos(kit.EL)
    M = np.array(SKEW.to_3x3(), np.float64)
    if xyz is None:                                              # 깊이를 모르므로 주인공의 앞면에 있다고 본다
        X, V = (4*xy[0]-234)/PX, (313-4*xy[1])/PX
        y = G[0]['lo'][1]+.35*(G[0]['hi'][1]-G[0]['lo'][1]) if G else 0
        q = np.array((X, 0, 0))
        for _ in range(3):
            q = np.array((X, M[1, 0]*q[0]+M[1, 1]*y, 0))
        q[2] = (V-q[1]*se)/ce
        if q[2] < -.3:                                           # 앞마당이나 물 위
            q = np.array((X, V/se, 0))
        xyz = np.linalg.inv(M) @ q
    q = M @ np.array(xyz, float)
    o = [SAME.get(kind, kind)]
    for t in range(4):
        p = q
        for g in G:
            lo, hi = np.array(g['lo']), np.array(g['hi'])
            if np.all(np.array(xyz)[:2] > lo[:2]-.45) and np.all(np.array(xyz)[:2] < hi[:2]+.45) and lo[2]+.25 < xyz[2] < hi[2]+1.6:
                a, b = g['k'][t]
                c = np.array(g['c'])
                p = c+(q-c)*(a, a, b)
                break
        o += [max(5, min(112, round((234+p[0]*PX)/4))), max(6, min(138, round((343-LIFT[t]-(p[1]*se+p[2]*ce)*PX)/4)))]
    return o


TONE = ((.93, .955, 1.0), (.985, .995, 1.0), (1.035, 1.015, .985), (1.085, 1.035, .955))        # 단계마다의 햇빛
