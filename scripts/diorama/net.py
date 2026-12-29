"""얇고 반복되는 것(기와, 잎, 창살, 난간, 돌담)을 그물로 엮는 공구함.

찰흙(clay.Clay)은 둥글게 녹아 붙는 덩어리에 쓰고, 각이 살아야 하는 집과 셀 수 없이 많은 잎은 여기서 엮는다.
점마다 방향을 직접 적어 두므로 모서리는 또렷하고 잎 뭉치는 부드럽게 빛난다.
"""
from clay import *
import clay

KI = {k: i for i, k in enumerate(clay.KINDS)}


def nrm(v):
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def shade_(c, k):
    return np.clip(lin(c)*k, 0, 1)


class Net:
    """점과 세모를 모아 한 물체로 만든다. 부품마다 색과 재질을 따로 준다."""

    def __init__(self, seed=1):
        self.r = np.random.default_rng(seed)
        self.V, self.N, self.F, self.T, self.P, self.K, self.n, self.p = [], [], [], [], [], [], 0, 0

    def raw(self, V, N, F, tint, kind='resin', part=None):
        """V, N은 점과 방향(n×3), F는 세모(m×3), tint는 색 하나 또는 점마다."""
        V = np.asarray(V, np.float32).reshape(-1, 3)
        n = len(V)
        t = lin(tint) if isinstance(tint, (str, tuple)) else np.asarray(tint, np.float32)
        self.V.append(V)
        self.N.append(np.asarray(N, np.float32).reshape(-1, 3))
        self.F.append(np.asarray(F, np.int32).reshape(-1, 3)+self.n)
        self.T.append(np.broadcast_to(t, (n, 3)).astype(np.float32))
        if part is None:
            self.p += 1
            part = self.p
        self.P.append(np.broadcast_to(np.asarray(part, np.int32), (n,)))
        self.K.append(np.full(n, KI[kind], np.int32))
        self.n += n
        return self

    def grid(self, G, tint, kind='resin', part=None, flip=False, flat=False, loop=False):
        """줄 맞춘 점들(m×n×3)로 된 면. 방향은 점 사이의 기울기로 잡는다."""
        G = np.asarray(G, np.float32)
        m, n = G.shape[:2]
        if loop:                                                 # 둘째 방향으로 둥글게 이어진 면(관)
            H = np.concatenate([G[:, -2:-1], G, G[:, 1:2]], 1)
            du, dv = np.gradient(H, axis=0)[:, 1:-1], np.gradient(H, axis=1)[:, 1:-1]
        else:
            du, dv = np.gradient(G, axis=0), np.gradient(G, axis=1)
        N = nrm(np.cross(du, dv))
        if flip:
            N = -N
        i = np.arange(m*n).reshape(m, n)
        a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
        F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        t = tint
        if not isinstance(tint, (str, tuple)):
            t = np.broadcast_to(np.asarray(tint, np.float32), (m, n, 3)).reshape(-1, 3)
        if part is not None and np.ndim(part):
            part = np.broadcast_to(part, (m, n)).ravel()
        return self.raw(G, N, F, t, kind, part)

    def box(self, c, h, tint, kind='resin', ch=.012, rz=0.0, tilt=0.0, part=None):
        """모서리를 살짝 깎은 상자. h는 반너비."""
        return self.boxes([c], [h], [tint], kind, ch, [rz], [tilt], part)

    def boxes(self, C_, H_, T_, kind='resin', ch=.012, rz=None, tilt=None, part=None):
        """상자 여럿을 한꺼번에. T_는 색 목록."""
        C_, H_ = np.asarray(C_, np.float32).reshape(-1, 3), np.asarray(H_, np.float32).reshape(-1, 3)
        k = len(C_)
        ch = np.minimum(ch, H_.min(1)*.6)[:, None, None]
        V, N, F = _CUBE
        P = V[None]*H_[:, None]+(-np.sign(V)[None]*(1-_FACE[None]))*ch
        Q = np.broadcast_to(N[None], P.shape).copy()
        if tilt is not None and np.any(tilt):
            t = np.asarray(tilt, np.float32).reshape(-1, 1)
            for A in (P, Q):
                y, z = A[..., 1].copy(), A[..., 2].copy()
                A[..., 1], A[..., 2] = y*np.cos(t)-z*np.sin(t), y*np.sin(t)+z*np.cos(t)
        if rz is not None and np.any(rz):
            t = np.asarray(rz, np.float32).reshape(-1, 1)
            for A in (P, Q):
                x, y = A[..., 0].copy(), A[..., 1].copy()
                A[..., 0], A[..., 1] = x*np.cos(t)-y*np.sin(t), x*np.sin(t)+y*np.cos(t)
        P = P+C_[:, None]
        m = len(V)
        f = (F[None]+np.arange(k)[:, None, None]*m).reshape(-1, 3)
        t = np.repeat(np.stack([lin(q) for q in T_]) if len(T_) == k else np.stack([lin(T_[i % len(T_)]) for i in range(k)]), m, 0)
        if part is None:
            part = np.repeat(np.arange(k)+self.p+1, m)
            self.p += k
        return self.raw(P, Q, f, t, kind, part)

    def tube(self, pts, r, tint, kind='resin', seg=8, part=None, bark=0.0, cap=True, oval=None):
        """점을 따라 흐르는 관. r은 굵기(하나 또는 점마다), bark는 껍질의 울퉁불퉁함."""
        P = np.asarray(pts, np.float32)
        n = len(P)
        r = np.broadcast_to(np.asarray(r, np.float32), (n,)).copy()
        T = nrm(np.gradient(P, axis=0))
        up = np.where(np.abs(T[:, 2:3]) > .9, np.float32([[0, 1, 0]]), np.float32([[0, 0, 1]]))
        A = nrm(np.cross(T, up))
        B = np.cross(A, T)
        a = np.linspace(0, 2*pi, seg+1)
        rr = np.broadcast_to(r[:, None], (n, seg+1)).copy()
        if bark:
            q = self.r.normal(size=(n, seg))*bark
            rr[:, :-1] *= 1+q
            rr[:, -1] = rr[:, 0]
        ox, oy = oval or (1, 1)
        G = P[:, None]+(A[:, None]*(np.cos(a)*ox)[None, :, None]+B[:, None]*(np.sin(a)*oy)[None, :, None])*rr[..., None]
        self.grid(G, tint if isinstance(tint, (str, tuple)) else np.asarray(tint)[:, None], kind, part, flip=False, loop=True)
        if cap:
            for e, s in ((0, -1), (n-1, 1)):
                V = np.concatenate([P[e:e+1]+T[e:e+1]*s*r[e]*.35, G[e, :-1]])
                i = np.arange(seg)
                F = np.stack([np.zeros(seg, int), i+1, (i+1) % seg+1], 1)
                self.raw(V, np.concatenate([T[e:e+1]*s, nrm(G[e, :-1]-P[e]+T[e]*s*r[e])]), F, tint if isinstance(tint, (str, tuple)) else np.asarray(tint)[e], kind, self.p if part is None else part)
        return self

    def rods(self, A, B, r, tint, kind='resin', seg=6, part=None, r2=None):
        """곧은 막대 여럿(서까래, 창살, 말뚝)."""
        A, B = np.asarray(A, np.float32).reshape(-1, 3), np.asarray(B, np.float32).reshape(-1, 3)
        k = len(A)
        T = nrm(B-A)
        up = np.where(np.abs(T[:, 2:3]) > .9, np.float32([[0, 1, 0]]), np.float32([[0, 0, 1]]))
        X = nrm(np.cross(T, up))
        Y = np.cross(X, T)
        a = np.arange(seg)*2*pi/seg
        r = np.broadcast_to(np.asarray(r, np.float32), (k,))
        r2 = r if r2 is None else np.broadcast_to(np.asarray(r2, np.float32), (k,))
        D_ = X[:, None]*np.cos(a)[None, :, None]+Y[:, None]*np.sin(a)[None, :, None]
        V = np.concatenate([A[:, None]+D_*r[:, None, None], B[:, None]+D_*r2[:, None, None], A[:, None], B[:, None], A[:, None]+D_*r[:, None, None], B[:, None]+D_*r2[:, None, None]], 1)
        N = np.concatenate([D_, D_, -T[:, None], T[:, None], np.broadcast_to(-T[:, None], D_.shape), np.broadcast_to(T[:, None], D_.shape)], 1)
        i = np.arange(seg)
        j = (i+1) % seg
        F = np.concatenate([np.stack([i, j, seg+j], 1), np.stack([i, seg+j, seg+i], 1), np.stack([np.full(seg, 2*seg), 2*seg+2+j, 2*seg+2+i], 1), np.stack([np.full(seg, 2*seg+1), 3*seg+2+i, 3*seg+2+j], 1)])
        m = 4*seg+2
        f = (F[None]+np.arange(k)[:, None, None]*m).reshape(-1, 3)
        t = lin(tint) if isinstance(tint, (str, tuple)) else np.repeat(np.stack([lin(q) for q in tint]), m, 0) if not isinstance(tint, np.ndarray) else np.repeat(tint, m, 0)
        if part is None:
            part = np.repeat(np.arange(k)+self.p+1, m)
            self.p += k
        return self.raw(V, N, f, t, kind, part)

    def leaves(self, P, out, size, tint, kind='leaf', part=None, soft=.6, up=.25, wide=.55, droop=0.0):
        """잎 한 장 한 장. P는 자리, out은 뭉치의 바깥 방향. soft가 클수록 뭉치 전체가 한 덩이처럼 부드럽게 빛난다."""
        P, out = np.asarray(P, np.float32), nrm(np.asarray(out, np.float32))
        k = len(P)
        r = self.r
        n = nrm(out+r.normal(size=(k, 3))*.62+np.float32([0, 0, up]))
        t = nrm(np.cross(n, r.normal(size=(k, 3))))
        t = nrm(t+np.float32([0, 0, -droop])+out*.35)
        t = nrm(t-n*(t*n).sum(1, keepdims=True))
        b = np.cross(n, t)
        s = (np.asarray(size, np.float32)*r.uniform(.72, 1.28, k))[:, None] if np.isscalar(size) else np.asarray(size, np.float32)[:, None]
        V = np.stack([P-t*s, P+b*s*wide-t*s*.1, P+t*s-n*s*.25, P-b*s*wide-t*s*.1], 1)
        N = nrm(n*(1-soft)+out*soft)[:, None].repeat(4, 1)
        i = np.arange(k)[:, None]*4
        F = np.concatenate([i+np.array([[0, 1, 2]]), i+np.array([[0, 2, 3]])])
        c = lin(tint) if isinstance(tint, (str, tuple)) else np.asarray(tint, np.float32)
        c = np.repeat(np.broadcast_to(c, (k, 3)), 4, 0)
        if part is None:
            self.p += 1
            part = self.p
        elif np.ndim(part):
            part = np.repeat(part, 4)
        return self.raw(V, N, F, c, kind, part)

    def ball(self, c, r, tint, kind='resin', seg=12, part=None):
        """둥근 덩이(잎 뭉치의 속)."""
        a, b = np.linspace(-pi/2, pi/2, seg//2+2), np.linspace(0, 2*pi, seg+1)
        r = np.broadcast_to(np.asarray(r, np.float32), (3,))
        U = np.stack([np.cos(a)[:, None]*np.cos(b), np.cos(a)[:, None]*np.sin(b), np.sin(a)[:, None]*np.ones_like(b)], -1)
        G = np.asarray(c, np.float32)+U*r
        m, n = G.shape[:2]
        i = np.arange(m*n).reshape(m, n)
        q, w, e, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
        return self.raw(G, nrm(U/r), np.concatenate([np.stack([q, d, e], 1), np.stack([q, e, w], 1)]), tint, kind, part)

    def bake(self, m=None):
        if clay.ONLY0[0] and clay.STAGE[0] > 0 or not self.V:
            return shell(np.zeros((3, 3), np.float32), np.array([[0, 1, 2]]), np.zeros((3, 3), np.float32), glaze())
        return shell(np.concatenate(self.V), np.concatenate(self.F), np.concatenate(self.T), m or glaze('toy', .34, .5, .18, bump=.07), np.concatenate(self.P), np.concatenate(self.K), np.concatenate(self.N))


def _cube():
    """모서리를 깎은 상자의 점, 방향, 세모와, 그 점이 어느 면에 붙었는지."""
    V, N, F, A = [], [], [], []

    def poly_(pts, n):
        i = len(V)
        for p, a in pts:
            V.append(p)
            N.append(n)
            A.append(a)
        for k in range(1, len(pts)-1):
            F.append((i, i+k, i+k+1))
    for ax in range(3):
        for s in (-1, 1):
            u, v = (ax+1) % 3, (ax+2) % 3
            pts = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = [0, 0, 0]
                p[ax], p[u], p[v] = s, a, b
                f = [0, 0, 0]
                f[ax] = 1
                pts.append((p, f))
            n = [0, 0, 0]
            n[ax] = s
            poly_(pts if s > 0 else pts[::-1], n)
    for ax in range(3):                                          # 깎인 모서리 열둘
        u, v = (ax+1) % 3, (ax+2) % 3
        for a in (-1, 1):
            for b in (-1, 1):
                pts = []
                for s, w in ((-1, u), (1, u), (1, v), (-1, v)):
                    p = [0, 0, 0]
                    p[ax], p[u], p[v] = s, a, b
                    f = [0, 0, 0]
                    f[w] = 1
                    pts.append((p, f))
                n = [0, 0, 0]
                n[u], n[v] = a*.7071, b*.7071
                poly_(pts if a*b > 0 else pts[::-1], n)
    for a in (-1, 1):                                            # 귀 여덟
        for b in (-1, 1):
            for c in (-1, 1):
                pts = [((a, b, c), tuple(1 if i == w else 0 for i in range(3))) for w in range(3)]
                poly_(pts if a*b*c > 0 else pts[::-1], (a*.577, b*.577, c*.577))
    return (np.array(V, np.float32), np.array(N, np.float32), np.array(F, np.int32)), np.array(A, np.float32)


_CUBE, _FACE = _cube()


def smooth(P, n=6):
    """점들을 지나는 매끈한 곡선."""
    P = [np.array(p, float) for p in P]
    X = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
    Q = []
    for i in range(1, len(X)-2):
        a, b, c, d = X[i-1:i+3]
        for t in np.linspace(0, 1, n, endpoint=False):
            Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(Q+[P[-1]], np.float32)


def _hash(i, j, s):
    h = (i.astype(np.int64)*73856093) ^ (j.astype(np.int64)*19349663) ^ (int(s)*83492791)
    h = (h ^ (h >> 13))*1274126177
    return ((h ^ (h >> 16)) & 0xffff)/65535.0


def fuzz(x, y, f=1.0, seed=0, octaves=3):
    """되풀이되지 않는 얼룩, 0~1. 물거품, 흙길 가장자리, 이끼에 쓴다."""
    o, a, t = 0.0, .5, 0.0
    for k in range(octaves):
        u, v = np.asarray(x)*f*2**k+seed*7.3+k*3.1, np.asarray(y)*f*2**k+seed*3.7-k*1.7
        i, j = np.floor(u), np.floor(v)
        p, q = u-i, v-j
        p, q = p*p*(3-2*p), q*q*(3-2*q)
        n = (_hash(i, j, seed+k)*(1-p)+_hash(i+1, j, seed+k)*p)*(1-q)+(_hash(i, j+1, seed+k)*(1-p)+_hash(i+1, j+1, seed+k)*p)*q
        o, t, a = o+n*a, t+a, a*.5
    return o/t
