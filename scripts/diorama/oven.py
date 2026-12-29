"""빚은 칸을 찍는 가마. 한 명소의 네 단계를 한 번에 굽는다.

땅과 큰 물체는 한 번만 찍고, 단계마다 새로 놓인 소품 둘레만 다시 찍어 붙인다. 받침은 미리 구워 둔 것을 쓴다.
"""
import os, ctypes, time, json
import cv2
from clay import *
import dots, real

S = 1.25                                                         # 찍는 배율. 저장할 때 468×576으로 줄인다
PAD = 16                                                         # 높은 물체를 위한 위쪽 여유(화소)
SUN = (-.62, -.42, .82)
LOOK = dict(sun=2.75, sky=.60, warm='#fff0d8', skycol=('#c3e0f4', '#fff1e0'))
EXPO = -.34
LIB = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fast.so'))
SHM = '/dev/shm/clay-%d.png' % os.getpid()
STYLE = {                                                        # 받침: 옆면(아래, 위), 테두리, 무늬
    'land': dict(side=('#0a322c', '#14574a'), lip='#8d5531', wave='#e9dcc0', deco='flower'),
    'busan': dict(side=('#0a1734', '#183468'), lip='#a35a2a', wave='#e9e2d2', deco='wave'),
}


def lifted(t):
    return 18+4*t


def settle():
    """위치를 점에 새기고 판의 기울기로 옮긴다."""
    bpy.context.view_layer.update()
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or ob.get('done'):
            continue
        me = ob.data
        me.transform(ob.matrix_world)
        n = len(me.vertices)
        co = np.empty(n*3, np.float32)
        me.vertices.foreach_get('co', co)
        me.attributes.new('P0', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
        me.transform(SKEW)
        if 'nrm' in me.attributes:                               # 직접 적은 방향도 함께 돌린다
            q = np.empty(n*3, np.float32)
            me.attributes['nrm'].data.foreach_get('vector', q)
            q = q.reshape(-1, 3) @ np.array((SKEW.to_3x3() @ ob.matrix_world.to_3x3()).inverted(), np.float32)
            q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
            me.attributes['nrm'].data.foreach_set('vector', q.ravel())
        me.update()
        ob.matrix_world = Matrix()
        ob['done'] = True


def camera(cy, h=576+PAD, w=468, samples=16):
    sc = bpy.context.scene
    cam = bpy.data.cameras.new('c')
    cam.type = 'ORTHO'
    ob = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(ob)
    sc.camera = ob
    sc.render.resolution_x, sc.render.resolution_y = int(w*S), int(h*S)
    cam.ortho_scale = max(w, h)/PX
    el = kit.EL
    ob.rotation_euler = (pi/2-el, 0, 0)
    c = Vector((1, 0, 0))*((w/2-234.0)/PX)+Vector((0, math.sin(el), math.cos(el)))*(-(h/2-cy)/PX)
    ob.location = c+Vector((0, -math.cos(el), math.sin(el)))*120
    cam.clip_end = 600
    r = sc.render
    r.engine = 'CYCLES'
    r.film_transparent = True
    r.use_persistent_data = True
    y = sc.cycles
    y.samples, y.use_denoising, y.denoiser = samples, True, 'OPENIMAGEDENOISE'
    y.max_bounces, y.transparent_max_bounces = 4, 4
    y.use_adaptive_sampling, y.adaptive_threshold = True, .04
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'Medium High Contrast'
    sc.view_settings.exposure = EXPO
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.compression = 'PNG', 'RGBA', 0


def snap(box=None):
    """찍어서 미리 곱한 RGBA(0~1)로 돌려준다. box=(x0,y0,x1,y1) 화소만 찍을 수 있다."""
    sc = bpy.context.scene
    W_, H_ = sc.render.resolution_x, sc.render.resolution_y
    sc.render.use_border = box is not None
    sc.render.use_crop_to_border = False
    if box is not None:
        x0, y0, x1, y1 = box
        sc.render.border_min_x, sc.render.border_max_x = x0/W_, x1/W_
        sc.render.border_min_y, sc.render.border_max_y = 1-y1/H_, 1-y0/H_
    sc.render.filepath = SHM
    bpy.ops.render.render(write_still=True)
    a = cv2.imread(SHM, cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    a = a[..., [2, 1, 0, 3]].copy()
    a[..., :3] *= a[..., 3:4]
    return a


def flat(co, cy):
    """판 위 좌표를 화소로. 셋째 값은 눈에 가까운 정도."""
    el = kit.EL
    co = np.asarray(co, np.float32).reshape(-1, 3)
    return np.stack([(co[:, 0]*PX+234)*S, (cy-(co[:, 1]*math.sin(el)+co[:, 2]*math.cos(el))*PX)*S, -co[:, 1]*math.cos(el)+co[:, 2]*math.sin(el)], 1).astype(np.float32)


def verts(ob):
    me = ob.data
    v = np.empty(len(me.vertices)*3, np.float32)
    me.vertices.foreach_get('co', v)
    return v.reshape(-1, 3)


def tris(ob):
    me = ob.data
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles)*3, np.int32)
    me.loop_triangles.foreach_get('vertices', t)
    return t


class Seen:
    """물체가 화면의 어느 화소를 얼마나 덮는지 센다."""

    def __init__(self, cy, h=576+PAD, k=3):
        self.k, self.cy = k, cy
        self.w, self.h = int(468*S), int(h*S)
        self.z = np.full((self.h*k, self.w*k), -1e9, np.float32)
        self.m = np.zeros((self.h*k, self.w*k), np.uint8)

    def add(self, ob, i):
        p = flat(verts(ob), self.cy)
        p[:, :2] *= self.k
        t = tris(ob)
        P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
        z = verts(ob)[:, 2]
        t = t.reshape(-1, 3)
        up = z[t].mean(1) > .30 if i == 2 else np.zeros(len(t), bool)       # 솟은 언덕은 뒤 테두리를 넘어 보이게 물체로 친다
        for q, j in ((t[~up], i), (t[up], 1)):
            q = np.ascontiguousarray(q)
            if len(q):
                LIB.raster(P(p), P(q), len(q), ctypes.c_uint8(j), P(self.z), P(self.m), self.w*self.k, self.h*self.k)

    def mask(self):
        return cv2.resize((self.m == 1).astype(np.float32), (self.w, self.h), interpolation=cv2.INTER_AREA)


def ringmask(cy, h, ins, z):
    """테두리 안쪽 면을 채운 가림판."""
    ring = kit.rounded(W-2*ins, D-2*ins*1.28, max(.3, 1.0-ins*.5), 60)
    p = np.array([SKEW @ Vector((x, y, z)) for x, y in ring], np.float32)
    q = flat(p, cy)[:, :2]*4
    m = np.zeros((int(h*S)*4, int(468*S)*4), np.uint8)
    cv2.fillPoly(m, [np.round(q*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.resize(m.astype(np.float32)/255, (int(468*S), int(h*S)), interpolation=cv2.INTER_AREA)


def over(a, b):
    return a*(1-b[..., 3:4])+b


def begin():
    reset(7)
    studio(sun=LOOK['sun'], sky=LOOK['sky'], warm=LOOK['warm'], sundir=SUN, skycol=LOOK['skycol'])


def rim(style, lift, crown, cache):
    """받침만 구운 그림(있으면 꺼내 쓴다)."""
    p = os.path.join(cache, f'{style}-{lift}-{int(crown)}.npy')
    if not os.path.exists(p):
        STAGE[0] = 0
        begin()
        base(43+lift, crown, **STYLE[style])
        field(lambda x, y: 0*x, lambda x, y, z: np.broadcast_to(lin('#7fae62'), (*x.shape, 3)), glaze('floor', .6, .1), .10, .20)
        settle()
        camera(343-lift, 576, samples=48)
        os.makedirs(cache, exist_ok=True)
        np.save(p+f'.{os.getpid()}.npy', snap())
        os.replace(p+f'.{os.getpid()}.npy', p)
    return np.load(p)


# ------------------------------------------------------------------ 도트
K = 4                                                            # 도트 하나를 이루는 화소 수
PANELS = os.environ.get('PANELS')                                # 주면 판을 이 폴더에 남긴다. 도트 규칙만 바꿔 볼 때 쓴다
DOTS = (312, 384)                                                # 한 칸 그림의 도트 수. 판의 한 눈금에 두 개다
FS = DOTS[0]*K/468                                               # 도트용 판의 배율


def panel(cy, h):
    """도트용 판과, 물체를 거기에 올리는 함수."""
    b = dots.Buffer(DOTS[0]*K, int(h*FS))

    def put_(ob, f=None):
        near = float(ob.get('air', 0))                           # 하늘에 걸린 줄등, 나비, 연은 눈 쪽으로 당겨 지붕에 파묻히지 않게 한다. 화면의 자리는 그대로다
        b.add(ob, lambda v: flat(v if f is None else f(v), cy)*np.array([FS/S, FS/S, 1], np.float32)+np.array([0, 0, near], np.float32), *real.kind_of(ob))
    return b, put_


def rimpanel(style, lift, crown, cache, level=None):
    """받침만 담은 판(있으면 꺼내 쓴다). level이 있으면 명소의 단계 받침이다."""
    p = os.path.join(cache, f'{style}-{lift}-{int(crown)}-real.npz' if level is None else f'grand{level}-{lift}-real.npz')
    if not os.path.exists(p):
        STAGE[0] = 0
        reset(7)
        if level is None:
            base(43+lift, crown, **STYLE[style])
        else:
            import pedestal
            pedestal.pedestal(level, 43+lift)
        field(lambda x, y: 0*x, lambda x, y, z: np.broadcast_to(lin('#7fae62'), (*x.shape, 3)), glaze('floor', .6, .1), .10, .20)
        settle()
        b, put_ = panel(343-lift, 576)
        for o in bpy.context.scene.objects:
            if o.type == 'MESH':
                put_(o)
        os.makedirs(cache, exist_ok=True)
        np.savez_compressed(p+f'.{os.getpid()}.npz', **b.layers())
        os.replace(p+f'.{os.getpid()}.npz', p)
    return dict(np.load(p))


EYE = np.array((0, -math.cos(kit.EL), math.sin(kit.EL)), np.float32)


def paint(rgba, L):
    """찍은 그림(미리 곱한 RGBA)을 판의 크기로. 받침 옆면에 비친 하늘빛은 걷어 낸다."""
    w, h = DOTS[0]*K, DOTS[1]*K
    a = cv2.resize(rgba, (w, h), interpolation=cv2.INTER_CUBIC if rgba.shape[1] < w else cv2.INTER_AREA)
    rgb = np.clip(a[..., :3]/np.maximum(a[..., 3:4], 1e-3), 0, 1)
    rgb[a[..., 3] < .02] = 0
    side = (L['key'] >= 0) & (L['key']//dots.PARTS == 0) & (L['n'][..., 2] < .45)
    q = np.clip((.62-(L['n']*EYE).sum(-1))/.40, 0, 1)[..., None]*side[..., None]
    return rgb*(1-q)+dots.srgb(L['tint'])**1.25*.86*q


def shade(L, lift=18):
    """판에서 바로 빛을 셈한다. 재질마다의 결, 부드러운 그림자, 되비친 빛은 real.c가 맡는다."""
    return real.shade(L, FS*PX, 234*FS, (343-lift)*FS, math.sin(kit.EL), math.cos(kit.EL), np.array(SKEW.inverted().to_3x3(), np.float32))


def keep(path, rgb, L):
    """도트로 옮기기 바로 앞의 판. dotpress.py가 읽는다."""
    np.savez_compressed(path, rgb=(np.clip(rgb, 0, 1)*255+.5).astype(np.uint8), key=L['key'].astype(np.int32), z=L['z'].astype(np.float16), n=(L['n']*127).astype(np.int8),
                        tint=(np.clip(L['tint'], 0, 1)*255+.5).astype(np.uint8), ground=L['ground'], kind=L['kind'], emis=L['emis'].astype(np.float16))


def savedots(o, path):
    cv2.imwrite(path, (np.clip(o[..., [2, 1, 0, 3]], 0, 1)*255+.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 6])


def save(a, path):
    a = np.clip(a, 0, 1)
    a = cv2.resize(a, (468, 576), interpolation=cv2.INTER_AREA)
    rgb = np.clip(a[..., :3]/np.maximum(a[..., 3:4], 1e-4), 0, 1)
    o = np.concatenate([rgb[..., ::-1], a[..., 3:4]], -1)
    cv2.imwrite(path, (o*255+.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 3])


def boxes(obs, cy):
    """새로 놓인 물체와 그 그림자가 닿는 화소 상자들."""
    B = []
    for ob in obs:
        v = verts(ob)
        v = v[::max(1, len(v)//400)]
        g = v+np.array(SUN, np.float32)[None]*(-np.maximum(v[:, 2:3], 0)/SUN[2])
        p = np.concatenate([flat(v, cy), flat(g, cy)])[:, :2]
        B.append([p[:, 0].min()-12, p[:, 1].min()-12, p[:, 0].max()+12, p[:, 1].max()+12])
    go = True
    while go:                                                    # 겹치는 상자는 합친다
        go = False
        for i in range(len(B)):
            for j in range(i+1, len(B)):
                a, b = B[i], B[j]
                u = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                A = lambda q: (q[2]-q[0])*(q[3]-q[1])
                if A(u) < 1.25*(A(a)+A(b)):
                    B[i] = u
                    del B[j]
                    go = True
                    break
            if go:
                break
    W_, H_ = int(468*S), int((576+PAD)*S)
    return [(max(0, int(a)), max(0, int(b)), min(W_, int(c)), min(H_, int(d))) for a, b, c, d in B]


def bake(out, name, build, style='land', tiers=(0, 1, 2, 3), lift=None, samples=16, log=print, hole=False):
    """build()가 빚은 것을 구워 이름-단계.png와 이름-bare.png로 남긴다."""
    t0 = time.time()
    cache = os.path.join(os.path.dirname(out.rstrip('/')), '.rim')
    os.makedirs(out, exist_ok=True)
    rims = [rim(style, lifted(t) if lift is None else lift, t == 3, cache) for t in tiers]
    STAGE[0] = 0
    begin()
    build()
    STAGE[0] = 0
    L0 = lifted(0) if lift is None else lift
    base(43+L0, False, **STYLE[style])
    t1 = time.time()
    settle()
    cy = 343-L0+PAD
    camera(cy, samples=samples)
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    inner = ringmask(cy, 576+PAD, .27, -.02)
    seen = Seen(cy)
    img = None
    for k, t in enumerate(tiers):
        lv = t if len(tiers) > 1 else 3
        now = [o for o in obs if o['st'] == lv or (img is None and o['st'] <= lv)]
        for o in obs:
            o.hide_render = o['st'] > lv
        for o in now:
            seen.add(o, 2 if o['ground'] else 1)
        if img is None:
            img = snap()
        elif now:
            for b in boxes(now, cy):
                p = snap(b)
                f = np.zeros(img.shape[:2], np.float32)
                x0, y0, x1, y1 = b
                f[y0:y1, x0:x1] = 1
                f = np.minimum(f, cv2.GaussianBlur(cv2.erode(f, np.ones((9, 9))), (0, 0), 2.5))[..., None]
                img = img*(1-f)+p*f
        O = seen.mask()
        cut = img*(inner if hole else np.maximum(O, inner))[..., None]
        up = int(round(((lifted(t) if lift is None else lift)-L0)*S))
        sh = np.zeros((int(576*S), int(468*S), 4), np.float32)
        off = int(PAD*S)+up                                      # 올라간 만큼 아래에서 당겨 온다
        part = cut[off:off+sh.shape[0]]
        sh[:len(part)] = part
        save(over(rims[k], sh), os.path.join(out, f'{name}-{t}.png'))
        if k == 0:                                               # 소품 없는 첫 단계의 물체만 오려 둔다(사기 전 인쇄면, 지도 그림)
            np.save(os.path.join(out, f'{name}-{t}-bare0.npy' if len(tiers) == 1 else f'{name}-bare0.npy'), (img*np.minimum(1, O)[..., None]).astype(np.float16))
    bare = img*np.minimum(1, O)[..., None]
    np.save(os.path.join(out, f'{name}-bare.npy'), bare.astype(np.float16))
    log(f'done {name} 빚기 {t1-t0:.0f}초, 찍기 {time.time()-t1:.0f}초', flush=True)


def quick(*a, **k):
    """새 명소를 바로 도트로 굽는다. 빚는 시간까지 한 곳에 몇 초면 된다."""
    os.makedirs(a[0], exist_ok=True)
    redot(*a, quick=True, **k)


def turned(path, build, yaw=0.0, tier=0, fill=.96):
    """지도에 세울 모형. 바닥은 빼고 물체만 yaw(도)만큼 돌려, 판에 꽉 차는 크기로 담는다."""
    STAGE[0] = 0
    reset(7)
    build()
    STAGE[0] = 0
    settle()
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o['ground'] and o['st'] <= tier and not o.get('ray')]
    P = np.concatenate([verts(o) for o in obs])
    c = (P.min(0)+P.max(0))/2
    M = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Translation((-float(c[0]), -float(c[1]), 0))
    for o in obs:
        o.data.transform(M)
    h, cy = 576+PAD, 343.0
    q = np.concatenate([flat(verts(o), cy) for o in obs])[:, :2]/S
    lo, hi = q.min(0), q.max(0)
    k = min(468*fill/(hi[0]-lo[0]), h*fill/(hi[1]-lo[1]))
    for o in obs:
        o.data.transform(Matrix.Scale(k, 4))
    q = np.concatenate([flat(verts(o), cy) for o in obs])[:, :2]/S
    cy += h/2-(q[:, 1].min()+q[:, 1].max())/2
    b, put_ = panel(cy, h)
    for o in obs:
        put_(o)
    L = b.layers()
    keep(path, shade(L), L)


def redot(out, name, build, style='land', tiers=(0, 1, 2, 3), lift=None, samples=16, log=print, hole=False, quick=True, grand=None):
    """물체를 빚어 판을 만들고 도트 그림으로 옮긴다. quick이면 빛도 판에서 셈한다.

    이름-단계.dot.png와, 소품 없는 첫 단계의 물체만 담은 이름-bare.panel.npz를 남긴다.
    grand면 명소다. 단계마다 받침이 높고 화려해지고 주인공도 함께 자란다(pedestal.py).
    """
    import pedestal
    t0 = time.time()
    grand = len(tiers) > 1 and style == 'spot' if grand is None else grand
    look = 'land' if style == 'spot' else style
    rise = (lambda t: pedestal.LIFT[t]) if grand else (lambda t: lifted(t) if lift is None else lift)
    cache = os.path.join(os.path.dirname(out.rstrip('/')), '.rim')
    rims = [rimpanel(look, rise(t), t == 3, cache, t if grand else None) for t in tiers]
    STAGE[0] = 0
    reset(7)
    build()
    STAGE[0] = 0
    if grand:
        pedestal.lamps()
    L0 = rise(tiers[0])
    base(43+L0, False, **STYLE[look])
    settle()
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    H = pedestal.hero(obs) if grand else None
    big = cv2.resize(ringmask(343-L0+PAD, 576+PAD, .27, -.02), (DOTS[0]*K, int((576+PAD)*FS)), interpolation=cv2.INTER_LINEAR) > .5
    b, put_ = panel(343-L0+PAD, 576+PAD)
    done = set()
    for k, t in enumerate(tiers):
        lv = t if len(tiers) > 1 else 3
        if H:                                                    # 주인공이 자라므로 단계마다 판을 새로 만든다
            b, put_ = panel(343-L0+PAD, 576+PAD)
            done = set()
        for o in obs:
            if o['st'] <= lv and o.name not in done and not o.get('ray'):
                put_(o, pedestal.grow(H, o.name, t))
                done.add(o.name)
        L = b.layers()
        G = np.append(L['ground'], True)[np.where(L['key'] >= 0, L['key']//dots.PARTS, -1)]
        solid = (L['key'] >= 0) & (~G | (L['up'] > .30))          # 솟은 언덕은 뒤 테두리를 넘어 보이게 물체로 친다
        on = big if hole else solid | big
        up = int(round((rise(t)-L0)*FS))
        off = int(PAD*FS)+up
        n = DOTS[1]*K
        cut = lambda v, z=0: np.concatenate([v[off:off+n], np.full((max(0, n-len(v[off:off+n])), *v.shape[1:]), z, v.dtype)])
        top = {q: (v if q == 'ground' else cut(v, -1 if q == 'key' else 0)) for q, v in L.items()}
        F = dots.stack(rims[k], top, cut(on, False))
        if quick:
            c = shade(F, rise(t))
            if grand:
                c = c*np.array(pedestal.TONE[t], np.float32)
        else:
            a = cv2.imread(os.path.join(out, f'{name}-{t}.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)/255
            a = a[..., [2, 1, 0, 3]].copy()
            a[..., :3] *= a[..., 3:4]
            c = paint(a, F)
        if os.path.basename(out.rstrip('/')) == 'corners':       # 귀퉁이는 자리에 맞춰 눕힌 다음 도트로 옮긴다
            keep(os.path.join(out, f'{name}-{t}.panel.npz'), c, F)
        else:
            if PANELS:
                os.makedirs(os.path.join(PANELS, os.path.basename(out.rstrip('/'))), exist_ok=True)
                keep(os.path.join(PANELS, os.path.basename(out.rstrip('/')), f'{name}-{t}.npz'), c, F)
            o = real.draw(c, F, K)
            if grand and t == 3:
                o = real.halo(o)
            ray = [(q, pedestal.grow(H, q.name, t)) for q in obs if q.get('ray') and q['st'] <= lv]
            if ray:                                              # 등대 불빛처럼 비치는 빛줄기
                o = real.rays(o, [(flat(verts(q) if f is None else f(verts(q)), 343-L0+PAD)[:, :2]*FS/S-(0, off))/K for q, f in ray])
            savedots(o, os.path.join(out, f'{name}-{t}.dot.png'))
        if k == 0:
            s_ = cut(solid, False)
            if not quick:
                w = cv2.resize(a, (DOTS[0]*K, n), interpolation=cv2.INTER_CUBIC)
                c = np.clip(w[..., :3]/np.maximum(w[..., 3:4], 1e-3), 0, 1)
            top['key'] = np.where(s_, top['key'], -1)
            keep(os.path.join(out, f'{name}{"-"+str(t) if len(tiers) == 1 else ""}-bare.panel.npz'), c, top)
    if grand:
        json.dump(pedestal.record(H), open(os.path.join(out, f'{name}.grow.json'), 'w'))
    log(f'dots {name} {time.time()-t0:.0f}초', flush=True)
    return H
