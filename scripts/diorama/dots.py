"""찍은 그림을 도트로 옮긴다. 메와 집, 명소가 모두 이 규칙을 쓴다.

판의 한 눈금이 도트 두 개다. 한 도트에 화소 k×k개를 찍어 두고, 거기서 가장 많이 보이는 부품의 색만 남긴다.
색이 이웃과 섞이지 않으니 가장자리가 또렷하다. 선은 세 군데에 긋는다.
  겉선      그림 바깥. 짙은 먹색
  물체 선   앞의 물체가 뒤를 가리는 자리와 바닥에 닿는 자리
  부품 선   기와 한 장, 돌 한 덩이, 잎 한 뭉치처럼 같은 물체 안에서 나뉘는 자리. 제 색을 짙게 한 선
음영은 물감마다 몇 단계로 끊고, 단계가 바뀌는 자리는 바둑판 무늬로 섞어 찍는다.
"""
import ctypes, os
import cv2
import numpy as np

LIB = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fast.so'))
INK = np.array((.20, .09, .13), np.float32)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32)+.5)/16
PARTS = 1 << 14
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p)


class Buffer:
    """화소마다 어느 물체의 어느 부품이 보이는지, 그 색과 방향과 깊이."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.z = np.full((h, w), -1e9, np.float32)
        self.o = np.full((h, w), -1, np.int32)
        self.f = np.zeros((h, w), np.int32)
        self.u, self.s = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
        self.T, self.tint, self.nrm, self.part, self.up, self.kd, self.nv, self.nt = [], [], [], [], [], [], 0, 0
        self.ground, self.mat, self.emit = [], [], []

    def add(self, ob, flat, mat=0, emit=0.0):
        """flat(점들)은 화소 자리와 눈에 가까운 정도를 돌려준다. mat은 재질 번호, emit은 스스로 내는 빛."""
        me = ob.data
        n = len(me.vertices)
        v = np.empty(n*3, np.float32)
        me.vertices.foreach_get('co', v)
        nr = np.empty(n*3, np.float32)
        if 'nrm' in me.attributes:
            me.attributes['nrm'].data.foreach_get('vector', nr)
        else:
            me.vertices.foreach_get('normal', nr)
        me.calc_loop_triangles()
        t = np.empty(len(me.loop_triangles)*3, np.int32)
        me.loop_triangles.foreach_get('vertices', t)
        c = np.empty(n*4, np.float32)
        me.attributes['tint'].data.foreach_get('color', c)
        k = np.zeros(n, np.int32)
        if 'part' in me.attributes:
            me.attributes['part'].data.foreach_get('value', k)
        q = np.full(n, -1, np.int32)
        if 'kind' in me.attributes:
            me.attributes['kind'].data.foreach_get('value', q)
        self.kd.append(q)
        M = np.array(ob.matrix_world, np.float32)
        v = v.reshape(-1, 3) @ M[:3, :3].T+M[:3, 3]
        nr = nr.reshape(-1, 3) @ np.linalg.inv(M[:3, :3])
        nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-6)
        p = np.ascontiguousarray(flat(v).astype(np.float32))
        LIB.gbuf(_p(p), _p(t), len(t)//3, len(self.ground), self.nt, _p(self.z), _p(self.o), _p(self.f), _p(self.u), _p(self.s), self.w, self.h)
        self.T.append(t.reshape(-1, 3)+self.nv)
        self.tint.append(c.reshape(-1, 4)[:, :3])
        self.nrm.append(nr)
        self.part.append(k)
        self.up.append(v[:, 2])
        self.nv += n
        self.nt += len(t)//3
        self.ground.append(bool(ob.get('ground')))
        self.mat.append(mat)
        self.emit.append(emit)

    def layers(self):
        """화소마다 (물체, 부품, 깊이, 방향, 물감)."""
        on = self.o >= 0
        T, tint, nrm, part, up, kd = (np.concatenate(q) for q in (self.T, self.tint, self.nrm, self.part, self.up, self.kd))
        q = T[self.f[on]]
        u, s = self.u[on], self.s[on]
        w = np.stack([1-u-s, u, s], 1)
        key = np.full((self.h, self.w), -1, np.int64)
        at = q[np.arange(len(q)), w.argmax(1)]
        key[on] = self.o[on].astype(np.int64)*PARTS+np.minimum(part[at], PARTS-1)
        mat, emit = np.array(self.mat, np.int32)[self.o[on]], np.array(self.emit, np.float32)[self.o[on]]
        kind, emis = np.zeros((self.h, self.w), np.uint8), np.zeros((self.h, self.w), np.float32)
        kind[on] = np.where(kd[at] >= 0, kd[at], mat)            # 부품에 적힌 재질이 먼저다
        emis[on] = emit
        N, C = np.zeros((self.h, self.w, 3), np.float32), np.zeros((self.h, self.w, 3), np.float32)
        N[on] = (nrm[q]*w[..., None]).sum(1)
        C[on] = (tint[q]*w[..., None]).sum(1)
        up_ = np.full((self.h, self.w), -9, np.float32)
        up_[on] = (up[q]*w).sum(1)
        return dict(kind=kind, emis=emis, up=up_, key=key, z=np.where(on, self.z, 0).astype(np.float32), n=N, tint=C, ground=np.array(self.ground, bool))


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055).astype(np.float32)


def shrink(rgb, L, k):
    """화소를 도트로. rgb는 배경과 섞지 않은 색."""
    H, W = L['key'].shape[0]//k, L['key'].shape[1]//k
    a = np.concatenate([rgb[..., :3], L['z'][..., None], L['n'], srgb(L['tint'])], -1).astype(np.float32)[:H*k, :W*k]
    a = np.ascontiguousarray(a)
    key = np.ascontiguousarray(L['key'][:H*k, :W*k])
    ok, oa, cv = np.empty((H, W), np.int64), np.empty((H, W, 10), np.float32), np.empty((H, W), np.float32)
    LIB.vote(_p(key), _p(a), 10, k, W, H, _p(ok), _p(oa), _p(cv))
    return dict(key=ok, rgb=oa[..., :3], z=oa[..., 3], n=oa[..., 4:7], tint=oa[..., 7:], ground=L['ground'])


def areas(lab):
    """이어진 덩어리마다의 넓이를 도트마다 적는다."""
    from skimage.measure import label
    q = label(lab+1, connectivity=1, background=0)
    return np.bincount(q.ravel())[q]*(q > 0)


def lines(d, scale=1.0, busy=.34):
    """안쪽 선. 0 없음, 1 물체 선, 2 부품 선, 3 옅은 틈. 선이 놓인 자리와 그 앞 물체의 색을 돌려준다."""
    K, Z, N = d['key'], d['z'], d['n']
    H, W = K.shape
    O = np.where(K >= 0, K//PARTS, -1)
    G = np.append(d['ground'], False)[O]
    Ao, Ap = areas(O), areas(K)
    kind, step = np.zeros((H, W), np.uint8), np.zeros((H, W), np.float32)
    col = np.zeros((H, W, 3), np.float32)

    def mark(at, front, k, s):
        """at에 선을 놓는다. 이미 더 센 선이 있으면 둔다."""
        y, x = at
        old = kind[y, x]
        w = (old == 0) | (old > k) | ((old == k) & (step[y, x] < s))
        y, x, k_, s_ = y[w], x[w], k[w] if np.ndim(k) else k, s[w]
        kind[y, x], step[y, x] = k_, s_
        col[y, x] = d['rgb'][front[0][w], front[1][w]]
    yy, xx = np.mgrid[0:H, 0:W]
    for dy, dx in ((0, 1), (1, 0)):
        a = (slice(0, H-dy), slice(0, W-dx))
        b = (slice(dy, H), slice(dx, W))
        ok = (K[a] >= 0) & (K[b] >= 0)
        dz = (Z[a]-Z[b])*scale
        dn = (N[a]*N[b]).sum(-1)
        obj, par = ok & (O[a] != O[b]), ok & (O[a] == O[b]) & (K[a] != K[b])
        same = ok & (K[a] == K[b])
        ya, xa, yb, xb = yy[a], xx[a], yy[b], xx[b]

        def put(m, k, s, side):
            """side: 1이면 a가 앞(b에 긋는다), 0이면 b가 앞."""
            for q in (0, 1):
                w = m & (side == q)
                if w.any():
                    at, fr = ((yb[w], xb[w]), (ya[w], xa[w])) if q else ((ya[w], xa[w]), (yb[w], xb[w]))
                    mark(at, fr, k, s[w])
        near = dz > 0
        big = np.minimum(Ao[a], Ao[b]) >= 9
        put(obj & big & (np.abs(dz) > .10), 1, np.abs(dz), near)
        low = obj & big & (np.abs(dz) <= .10)                    # 바닥에 닿는 자리: 바닥 쪽에 긋는다
        side = np.where(G[a] & ~G[b], False, np.where(G[b] & ~G[a], True, near))
        put(low & ~(G[a] & G[b]), 1, np.full(dz.shape, .09, np.float32), side)
        mid = np.minimum(Ap[a], Ap[b]) >= 9
        put(par & mid & (np.abs(dz) > .085), 2, np.abs(dz), near)
        put(par & mid & (np.abs(dz) <= .085) & (dn < .86), 3, np.maximum(0, 1-dn)*.05, np.ones(dz.shape, bool))
        put(same & (np.abs(dz) > .42) & ~(G[a] & G[b]), 2, np.abs(dz), near)
    # 선이 너무 몰린 곳은 약한 선부터 지우고, 토막 난 선도 지운다
    for k, lim in ((3, busy), (2, busy*1.35)):
        on = (kind > 0).astype(np.float32)
        den = cv2.blur(on, (9, 9))
        weak = (kind == k) & (den > lim)
        if k == 2:
            weak &= step < .30
        kind[weak] = 0
    from skimage.measure import label
    q = label(kind > 0, connectivity=2)
    n = np.bincount(q.ravel())
    kind[(n[q] < 5) & (kind > 1)] = 0
    return kind, col


def tone(d, step=.088, mix=.62, colors=30, con=1.12, sat=1.10):
    """물감마다 밝기를 몇 단계로 끊고 사이를 바둑판 무늬로 섞는다. colors=1이면 흑백 한 줄로만 끊는다."""
    K = d['key']
    on = K >= 0
    rgb = np.clip((d['rgb']-.5)*con+.5, 0, 1)
    g = (rgb*(.299, .587, .114)).sum(-1, keepdims=True)
    rgb = np.clip(g+(rgb-g)*sat, 0, 1).astype(np.float32)
    px = np.concatenate([d['tint'][on], (rgb-g)[on]*.55], 1).astype(np.float32)
    n = min(colors, max(4, len(px)//60))
    cls = np.zeros(len(px), int)
    if n > 1:
        cv2.setRNGSeed(3)
        _, _, cen = cv2.kmeans(px[::max(1, len(px)//24000)], n, None, (3, 30, 1e-4), 2, cv2.KMEANS_PP_CENTERS)
        cls = np.concatenate([((px[i:i+20000, None]-cen[None])**2).sum(-1).argmin(-1) for i in range(0, len(px), 20000)])
    H, W = K.shape
    by = np.tile(BAYER, (H//4+1, W//4+1))[:H, :W][on]
    Y = (rgb[on]*(.299, .587, .114)).sum(-1)
    lev = np.clip(np.floor(Y/step+(by-.5)*mix), 0, 15).astype(int)
    code = cls*16+lev
    m = n*16
    cnt = np.bincount(code, minlength=m)
    pal = np.stack([np.bincount(code, rgb[on][:, c], m) for c in range(3)], 1)/np.maximum(cnt, 1)[:, None]
    # 도트가 몇 개뿐인 색은 같은 물감의 이웃 단계에 붙인다
    for c in np.nonzero((cnt > 0) & (cnt < 6))[0]:
        o = [q for q in range(c//16*16, c//16*16+16) if cnt[q] >= 6]
        if o:
            pal[c] = pal[min(o, key=lambda q: abs(q-c))]
    out = np.zeros((H, W, 4), np.float32)
    out[on, :3], out[on, 3] = pal[code], 1
    return out


def draw(d, outline=True, ink=INK, **kw):
    """도트 그림 한 장. 미리 곱하지 않은 RGBA."""
    kind, col = lines(d, kw.pop('scale', 1.0), kw.pop('busy', .34))
    o = tone(d, **kw)
    for k, dark, m in ((1, .34, .42), (2, .50, .24), (3, .68, .10)):
        w = (kind == k) & (o[..., 3] > 0)
        o[w, :3] = np.clip((col[w] if k < 3 else o[w, :3])*dark*(1-m)+ink*m, 0, 1)
    if outline:
        on = o[..., 3] > 0
        ring = cv2.dilate(on.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))).astype(bool) & ~on
        o[ring] = (*ink, 1)
    return o


def load(path):
    """저장한 도트 그림을 RGBA 바이트로 읽는다."""
    return cv2.cvtColor(cv2.imread(str(path), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)


def stack(low, top, on):
    """low 위에 top을 on인 화소만 덮는다. 물체 번호는 겹치지 않게 민다."""
    n = len(low['ground'])
    key = np.where(on, np.where(top['key'] >= 0, top['key']+n*PARTS, -1), low['key'])
    pick = lambda k: np.where(on[..., None] if low[k].ndim == 3 else on, top[k], low[k]).astype(np.float32)
    return dict(key=key, z=pick('z'), n=pick('n'), tint=pick('tint'), up=pick('up'), emis=pick('emis'), kind=np.where(on, top['kind'], low['kind']).astype(np.uint8), ground=np.concatenate([low['ground'], top['ground']]))


def shift(L, dy):
    """그림을 dy 화소 위로 올린다."""
    if not dy:
        return L
    out = dict(L)
    for k, v in L.items():
        if k != 'ground':
            q = np.full_like(v, -1 if k == 'key' else 0)
            q[:-dy] = v[dy:]
            out[k] = q
    return out
