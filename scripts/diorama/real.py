"""실제에 가까운 재질과 빛으로 칠하고, 외곽선만 도트로 긋는다.

판 한 장(G-buffer)에서 해와 그늘, 되비친 빛, 재질의 결을 셈한다. 속은 도트로 끊지 않고 매끄럽게 두고
바깥 테두리와 물체의 윤곽만 도트 하나 굵기의 계단진 선으로 두른다. 도트 하나는 넣을 그림의 화소 두 개다.
"""
import ctypes, os, math
import cv2
import numpy as np
import dots
from clay import KINDS

LIB = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reallight.so'))
KIND = {k: i for i, k in enumerate(KINDS)}
# 옛 재질 이름을 실제 재질로
NAME = dict(toy='resin', stone='stone', statue='stone', statue2='stone', wood='wood', leaf='leaf', pool='water', sea='water', glass='glass', cream='snow', icing='glaze', roof='tile', straw='straw', gold='gold',
            golden='gold', steel='iron', iron='iron', bronze='bronze', bronze2='bronze', grass='grass', turf='grass', turf2='grass', floor='grass', plaza='pave', street='pave', sand='soil', sandy='soil', base='glaze',
            bead='bead', brick='stone', silk='cloth', cloth='cloth', fur='fur', felt='cloth', jar='glaze', pot='glaze', coal='iron', nacre='glaze', pearl='glaze', shell='stone', oyster='glaze', bear='fur', car='glaze', enamel='glaze')
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
SUN = np.array((-.62, -.42, .82), np.float32)
SUN /= np.linalg.norm(SUN)
EXPO = .80


def kind_of(ob):
    """물체의 재질 번호와 스스로 내는 빛."""
    m = ob.data.materials[0] if ob.data.materials else None
    n = m.name.split('.')[0] if m else 'toy'
    g = 0.0
    if m is not None and m.use_nodes:
        for b in m.node_tree.nodes:
            if b.type == 'BSDF_PRINCIPLED':
                g = float(b.inputs['Emission Strength'].default_value) if b.inputs['Emission Color'].is_linked else 0.0
    return KIND['glow'] if g > 0 else KIND[NAME.get(n, 'resin')], g


def shade(L, P, cx, cy, se, ce, inv, rays=3):
    """L은 dots.Buffer.layers()가 준 판. P는 한 눈금의 화소, cx·cy는 판의 원점이 놓인 화소."""
    h, w = L['key'].shape
    o = np.empty((h, w, 3), np.float32)
    c = lambda a, t: np.ascontiguousarray(a, t)
    key, z, n, t, k, e, iv = c(L['key'], np.int64), c(L['z'], np.float32), c(L['n'], np.float32), c(L['tint'], np.float32), c(L['kind'], np.uint8), c(L['emis'], np.float32), c(inv, np.float32)
    f = ctypes.c_float
    LIB.render(_p(key), _p(z), _p(n), _p(t), _p(k), _p(e), w, h, f(P), f(cx), f(cy), _p(SUN), f(se), f(ce), _p(iv), rays, f(EXPO), _p(o))
    return o


def mist_(rgb, L, k):
    """김과 연기는 뒤가 비치게 섞는다. 뒤에 있는 것의 빛깔과 자리를 가장 가까운 곳에서 빌려 온다."""
    m = (L['kind'] == KIND['snow']) & (L['emis'] > .04) & (L['key'] >= 0)
    if not m.any():
        return rgb, L
    _, lab = cv2.distanceTransformWithLabels(m.astype(np.uint8), cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL)
    at = np.zeros(lab.max()+1, np.int64)
    at[lab[~m]] = np.flatnonzero(~m)
    src = at[lab]
    q = m & (L['key'].ravel()[src] >= 0)                         # 뒤에 그림이 있는 김만 비친다
    if not q.any():
        return rgb, L
    w = q.astype(np.float32)
    s = k*1.1
    dens = cv2.GaussianBlur(w, (0, 0), s)
    fog = cv2.GaussianBlur(rgb*w[..., None], (0, 0), s)/np.maximum(dens, 1e-3)[..., None]
    bg = np.where(q[..., None], rgb.reshape(-1, 3)[src], rgb)
    soft = cv2.GaussianBlur(bg, (0, 0), k*.9)
    bg = np.where(q[..., None], soft, bg)
    a = (np.clip(dens*1.05, 0, 1)**1.6*.80*(L['key'] >= 0))[..., None]
    L = dict(L)
    for n, v in L.items():
        if isinstance(v, np.ndarray) and v.shape[:2] == m.shape:
            f = v.reshape(-1, *v.shape[2:])
            L[n] = np.where(q.reshape(q.shape+(1,)*(v.ndim-2)), f[src], v)
    return (bg*(1-a)+fog*a).astype(np.float32), L


def draw(rgb, L, k, ink=(.13, .075, .07), up=2, busy=.30, line=(.20, .46, .74), ring=True):
    """속은 매끄럽게, 윤곽선은 도트로. 미리 곱하지 않은 RGBA를 도트마다 up×up 화소로 돌려준다."""
    rgb, L = mist_(rgb, L, k)
    d = dots.shrink(rgb, L, k)
    kind, _ = dots.lines(d, busy=busy)
    # 살갗과 잎, 풀, 천 주름 안에는 선을 긋지 않는다. 결과 그늘만으로 충분하다
    H, W = d['key'].shape
    m = L['kind'][k//2:H*k:k, k//2:W*k:k][:H, :W]
    soft = np.isin(m, [KIND[q] for q in ('skin', 'fur', 'leaf', 'grass', 'water', 'hair', 'straw', 'soil', 'snow')])
    kind[soft & (kind > 1)] = 0
    kind[kind == 3] = 0
    glow = m == KIND['glow']
    hot = (L['emis'][k//2:H*k:k, k//2:W*k:k][:H, :W] >= .8) & (d['key'] >= 0)
    X = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    near = cv2.dilate(hot.astype(np.uint8), X).astype(bool)      # 불꽃과 별빛 둘레에는 먹선 대신 번진 빛을 두른다
    kind[near] = 0
    mist = (m == KIND['snow']) & (L['emis'][k//2:H*k:k, k//2:W*k:k][:H, :W] > 0) & (d['key'] >= 0)
    kind[cv2.dilate(mist.astype(np.uint8), X).astype(bool)] = 0  # 김과 연기는 테두리 없이 보드랍게 둔다
    on = d['key'] >= 0
    H, W = on.shape
    m = k//up
    a = (L['key'][:H*k, :W*k] >= 0).astype(np.float32)[..., None]
    s = (rgb[:H*k, :W*k]*a).reshape(H*up, m, W*up, m, 3).sum((1, 3))
    c = a.reshape(H*up, m, W*up, m, 1).sum((1, 3))
    R = lambda v: v.repeat(up, 0).repeat(up, 1)
    o = np.zeros((H*up, W*up, 4), np.float32)
    o[..., :3] = np.where(c > .5, s/np.maximum(c, 1), R(d['rgb']))
    o[..., 3] = R(on)
    ink = np.array(ink, np.float32)
    for q, keep in ((1, line[0]), (2, line[1])):                 # 물체 선, 부품 선
        w = R(kind == q)
        o[w, :3] = o[w, :3]*keep+ink*(1-keep)*(.75 if q > 1 else 1)
    if ring:
        e = cv2.dilate(on.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))).astype(bool) & ~on
        o[R(e)] = (*ink, 1)
        for q, w, t, al in ((glow & ~hot, .50, .30, 1.0), (hot, .85, 0, .42), (mist, .80, .06, 1.0)):  # 빛나는 것의 테두리는 제 빛깔을 띤다
            if not (q & on).any():
                continue
            c = cv2.dilate(np.where((q & on)[..., None], d['rgb'], 0).astype(np.float32), X)
            r = e & cv2.dilate((q & on).astype(np.uint8), X).astype(bool)
            v = R(r)
            o[v, :3] = R(np.clip(c*w+ink*t, 0, 1))[v]
            o[v, 3] = al
    return o


def rays(o, P, col=(1.0, .93, .62), a=.86):
    """불빛 줄기를 그림 위에 비치게 얹는다. P는 줄기마다 (처음 두 귀, 끝 두 귀)의 도트 자리. 도트마다 여섯 밝기로 나눈다."""
    H, W = o.shape[0]//2, o.shape[1]//2
    Y, X = np.mgrid[0:H, 0:W]+.5
    k = np.zeros((H, W), np.float32)
    for p in P:
        p = np.asarray(p, np.float32)
        A, B = (p[0]+p[1])/2, (p[2]+p[3])/2
        d = B-A
        L = max(1e-3, float(np.hypot(*d)))
        t = ((X-A[0])*d[0]+(Y-A[1])*d[1])/L**2
        u = np.abs((X-A[0])*d[1]-(Y-A[1])*d[0])/L
        w0, w1 = float(np.hypot(*(p[1]-p[0])))/2, float(np.hypot(*(p[2]-p[3])))/2
        w = np.maximum(w0+(w1-w0)*t, .5)
        q = np.where((t > 0) & (t < 1) & (u < w), np.clip(1-t, 0, 1)**.75*np.clip(1-(u/w)**2, 0, 1)**.45, 0)
        k = np.maximum(k, q)
    k = (np.ceil(k*6-.35)/6*a).clip(0, a).repeat(2, 0).repeat(2, 1)[..., None].astype(np.float32)
    out = o.copy()
    c = np.array(col, np.float32)
    on = o[..., 3:4]
    out[..., :3] = np.where(on > .5, o[..., :3]*(1-k)+c*k, np.where(k > 0, c, o[..., :3]))
    out[..., 3:4] = np.maximum(on, k)
    return out


def halo(o, r=17, a=.62, col=(1.0, .80, .34)):
    """다 지은 명소의 둘레에 번지는 금빛. 투명한 자리에만 옅게 깐다."""
    m = (o[..., 3] > .5).astype(np.uint8)
    d = cv2.distanceTransform(1-m, cv2.DIST_L2, 5)
    h = o.shape[0]
    y = np.linspace(1.0, 0, h)[:, None]                          # 위쪽일수록 밝고 받침 아래로는 사라진다
    k = np.clip(1-d/r, 0, 1)**1.7*a*np.clip(y*2.6-.55, 0, 1)
    up = 2
    k = k[::up, ::up].repeat(up, 0).repeat(up, 1)                 # 도트 결을 지킨다
    k = np.round(k*7)/7
    out = o.copy()
    w = m == 0
    out[w, :3] = col
    out[w, 3] = np.maximum(o[..., 3], k)[w]
    return out
