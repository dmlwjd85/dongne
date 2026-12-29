"""python press.py <구운 폴더> <귀퉁이 좌표 geo.json> [도시 ...]   도트로 옮긴 그림을 게임이 읽는 크기와 자리로 넣는다.

명소와 집의 단계 그림, 사기 전 흑백 인쇄면, 네 귀퉁이와 무인도 구덩이(t/), 여행지 대표 그림을 만든다.
먼저 `run.py --dots`로 이름-단계.dot.png와 이름-bare.panel.npz를 만들어 둔다.
외곽선 도트 하나는 화소 두 개다. 속은 매끄러워 손실 압축으로 담고, 투명도는 그대로 지켜 외곽선이 번지지 않는다.
geo.json은 실행 중인 게임에서 뽑은 {도시: {corners, tiles:[{c,q}]}}이다.
"""
import sys, json, os
from pathlib import Path
import numpy as np, cv2
from PIL import Image
import dots, real

SRC = GEO = ONLY = None
ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT/'public/img'
DIR = dict(dangjin='dangjin/', chungnam='cn/', pyeongtaek='pt/', seosan='ss/', suncheon='sc/', gyeongju='gj/', busan='bs/', cheonan='ca/', seoul='sl/', daejeon='dj/', samcheok='sk/', gyeryong='gr/', nonsan='ns/', asan='as/', boryeong='br/', gongju='gu/')
FIRST = dict(dangjin='삽교호', chungnam='공산성', pyeongtaek='평택항', seosan='해미읍성', suncheon='순천만국가정원', gyeongju='첨성대', busan='광안대교', cheonan='천안호두과자', seoul='남산서울타워', daejeon='성심당', samcheok='죽서루', gyeryong='사계고택', nonsan='관촉사', asan='외암민속마을', boryeong='대천해수욕장', gongju='무령왕릉')
FACE = np.array([[9.25, -1.74], [1.94, 7.55]])                   # city.js placement와 같은 칸 윗면


def read(p):
    a = np.load(p).astype(np.float32) if str(p).endswith('.npy') else np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)/255
    if not str(p).endswith('.npy'):
        a = a.copy()
        a[..., :3] *= a[..., 3:4]
    return a


def save(a, p, q=88):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    a = np.clip(a, 0, 1)
    o = np.concatenate([np.clip(a[..., :3]/np.maximum(a[..., 3:4], 1e-4), 0, 1), a[..., 3:4]], -1)
    o[a[..., 3] < .004] = 0
    Image.fromarray((o*255+.5).astype(np.uint8)).save(p, quality=q, method=6)


def trim(a, pad=0):
    ys, xs = np.nonzero(a[..., 3] > .05)
    return a[max(0, ys.min()-pad):ys.max()+1+pad, max(0, xs.min()-pad):xs.max()+1+pad]


K = 4                                                            # 도트 하나를 이루는 화소 수(oven.py와 같다)
FS = 312*K/468                                                   # 판의 배율(oven.py와 같다)
UNIT = 2*K                                                       # 판의 한 눈금은 도트 두 개
UP = 2                                                           # 넣는 그림에서 도트 하나가 차지하는 화소 수
GREY = (.13, .13, .13)                                           # 인쇄면에 긋는 선


def put(o, p, q=74):
    """그림(파일 또는 0~1 RGBA)을 넣는다. 속은 매끄러우므로 손실 압축으로 담고, 투명한 곳과 가장자리는 그대로 지킨다."""
    a = dots.load(o) if isinstance(o, (str, Path)) else (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
    _, part, size, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8), connectivity=8)
    a[(size[:, 4] <= 60)[part], 3] = 0                           # 칸 밖에 떨어진 꽃잎 같은 부스러기
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(p, quality=q, method=5, alpha_quality=100)   # 6은 스무 배 느린데 크기는 거의 같다


def half(a):
    """가로세로를 반으로. 투명한 화소의 색이 섞이지 않게 줄인다."""
    a = np.pad(a, ((0, a.shape[0] % 2), (0, a.shape[1] % 2), (0, 0)))
    p = np.dstack([a[..., :3]*a[..., 3:], a[..., 3:]])
    p = (p[::2, ::2]+p[1::2, ::2]+p[::2, 1::2]+p[1::2, 1::2])/4
    return np.dstack([p[..., :3]/np.maximum(p[..., 3:], 1e-4), p[..., 3:]])


def panel(p):
    """oven.keep이 남긴 판."""
    q = np.load(p)
    f = lambda k, d: q[k].astype(np.float32)/d
    return dict(rgb=f('rgb', 255), key=q['key'].astype(np.int64), z=f('z', 1), n=f('n', 127), tint=f('tint', 255), ground=q['ground'], kind=q['kind'], emis=f('emis', 1))


def lay(q, M, w, h):
    """판을 옮겨 눕힌다. 색만 부드럽게 옮기고 나머지는 가장 가까운 값을 그대로 가져온다."""
    M = np.vstack([np.asarray(M, np.float64)[:2], (0, 0, 1)])
    x, y = np.meshgrid(np.arange(w), np.arange(h))
    V = np.linalg.inv(M)
    x, y = np.rint(V[0, 0]*x+V[0, 1]*y+V[0, 2]).astype(int), np.rint(V[1, 0]*x+V[1, 1]*y+V[1, 2]).astype(int)
    H, W = q['key'].shape
    ok = (x >= 0) & (y >= 0) & (x < W) & (y < H)
    x, y = np.where(ok, x, 0), np.where(ok, y, 0)
    o = {k: q[k][y, x] for k in ('z', 'n', 'tint', 'kind', 'emis')}
    small = np.hypot(M[0, 0], M[1, 0]) < .8                      # 많이 줄일 때는 먼저 뭉갠다
    rgb = cv2.blur(q['rgb'], (2, 2)) if small else q['rgb']
    o['rgb'] = cv2.warpAffine(rgb, M[:2], (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    o['key'] = np.where(ok, q['key'][y, x], -1)
    o['ground'] = q['ground']
    return o


def face(q, sea, seed, dark=False):
    """사기 전의 흑백 인쇄면. 칸 테두리 안에 납작하게 놓인다."""
    U = 4
    W, H = 336*U, 266*U
    c, lab = np.zeros((H, W), np.float32), np.full((H, W), -1, np.int64)

    def rounded(inset, value, n):
        r, i = int((24-inset*.6)*U), int(inset*U)
        k = np.zeros((H, W), np.uint8)
        cv2.rectangle(k, (i+r, i), (W-i-r-1, H-i-1), 1, -1)
        cv2.rectangle(k, (i, i+r), (W-i-1, H-i-r-1), 1, -1)
        for x in (i+r, W-i-r-1):
            for y in (i+r, H-i-r-1):
                cv2.circle(k, (x, y), r, 1, -1)
        c[k > 0], lab[k > 0] = value, n
    rounded(0, .20 if dark else .52, 0)
    rounded(3.5, .97, 1)
    rounded(10, .46, 2)
    rounded(12.5, 1., 3)
    inner = lab == 3
    y, x = np.linspace(-133, 133, H)[:, None], np.linspace(-168, 168, W)[None]
    bg = np.interp(y, [-122, -10, 24], [.76, .97, .93])*np.ones((1, W))
    r = np.random.default_rng(seed)
    sun = np.hypot(x+96, y+66)
    bg = np.where(sun < 24, .99, bg)
    for i, tone in enumerate((.82, .72)):
        ridge = -26+22*i+12*np.sin(x*.031+i*2.1+r.random()*6)+5*np.sin(x*.083+r.random()*6)
        bg = np.where(y > ridge, tone, bg)
    bg = np.where(y > 24, np.interp(y, [22, 130], [.55, .40] if sea else [.72, .88]), bg)
    if sea:
        for row in range(5):
            yy = 38+row*19
            d = np.abs(y-yy-4.2*np.abs(np.sin((x+row*11)*.115)))
            bg = np.where((d < 1.3) & (y > 24), bg+.24, bg)
    bg = bg*(1-.10*np.clip((y+20)/150, 0, 1))
    c[inner] = bg[inner]
    w, h = 13*12*UNIT, 16*12*UNIT                                # 칸 그림과 같은 크기의 판
    A = FACE*FS*36/np.array([[340, 270], [340, 270]])
    mid = np.array([234, 9.528*36])*FS
    T = lambda s, t: np.array([[s, 0, t[0]], [0, s, t[1]]])
    flat = np.column_stack([A/U, mid-A @ [168, 133]])
    c = cv2.warpAffine(c, flat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    lab = cv2.warpAffine(lab.astype(np.float32), flat, (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=-1).astype(np.int64)
    # 물체는 이미 칸의 기울기로 서 있으므로 크기만 줄여 인쇄면 가운데에 놓는다
    ys, xs = np.nonzero(q['key'] >= 0)
    p = np.stack([xs, ys], 1) @ np.linalg.inv(A).T
    lo, size = p.min(0), np.ptp(p, 0)
    s = min(286/size[0], 212/size[1])
    size = size*s
    spot = np.array([(336-size[0])/2, max(0, min(104-size[1], -size[1]*.53)+133)])
    a = lay(q, T(s, mid+A @ (spot-[168, 133]-s*lo)), w, h)
    on = (a['key'] >= 0) & (lab == 3)
    g = np.clip(((a['rgb']*(.299, .587, .114)).sum(-1)-.42)*1.30+.54, 0, 1)
    shade = cv2.GaussianBlur(on.astype(np.float32), (0, 0), 7)*.38*(lab == 3)
    v = np.where(on, g, c*(1-shade)).astype(np.float32)[..., None].repeat(3, -1)
    L = dict(key=np.where(on, a['key']+dots.PARTS, lab), z=np.where(on, a['z']+90, 0).astype(np.float32),
             n=np.where(on[..., None], a['n'], (0, 0, 1)).astype(np.float32), tint=np.zeros_like(v), kind=np.where(on, a['kind'], 0).astype(np.uint8), emis=np.zeros(on.shape, np.float32), ground=np.concatenate([[True], q['ground']]))
    return real.draw(v, L, K, GREY, UP)


def corner(q, city, i):
    """비스듬한 귀퉁이 자리에 맞춰 눕힌 다음 도트로 옮긴다. i는 칸 번호."""
    x, y, w, h = GEO[city]['corners'][str(i)][:4]
    t = GEO[city]['tiles'][i]
    c, (a, b, _, d) = np.array(t['c']), np.array(t['q'])
    T = lambda t: np.array([[1, 0, t[0]], [0, 1, t[1]], [0, 0, 1.]])
    L = lambda m2: np.block([[m2, np.zeros((2, 1))], [np.zeros((1, 2)), np.ones((1, 1))]])
    M = L(np.eye(2)*UNIT) @ T(c-[x, y])
    if i in (0, 27):
        M = M @ L(np.diag([.955, .91 if i == 0 else .872]))
    M = M @ L(np.stack([b-a, d-a], 1)) @ L(np.linalg.inv(FACE)) @ T([-6.5, -9.528]) @ L(np.diag([13/q['key'].shape[1], 16/q['key'].shape[0]]))
    o = lay(q, M, int(w*UNIT), int(h*UNIT))
    return real.draw(o['rgb'], o, K, up=UP)


def mini(q, w, h, up=1):
    """물체만 담은 판을 가로 w, 세로 h 눈금 안에 들어가는 그림으로 줄인다. 도트 하나가 up 화소다."""
    ys, xs = np.nonzero(q['key'] >= 0)
    lo, size = np.array([xs.min(), ys.min()]), np.array([np.ptp(xs)+1, np.ptp(ys)+1])
    s = min(w*UNIT/size[0], h*UNIT/size[1])
    e = K*2                                                      # 겉선이 들어갈 자리
    n = np.ceil((size*s+2*e)/K).astype(int)
    o = lay(q, [[s, 0, e-lo[0]*s], [0, s, e-lo[1]*s]], n[0]*K, n[1]*K)
    return real.draw(o['rgb'], o, K, up=up)


# 장면의 물이 판의 27%를 넘는 칸. 사기 전 흑백 면에도 물결을 그린다(place.land의 LIFE['sea']와 같은 기준)
SEA = set('''baedari banpo birdland boryeongho bridge cablesk daecheon daecheonbeach daechonhang dam donghaebi elephant eulsuk fort gampo ganwol gwangan haeundae
hannae harbor isabu jangho jinwi juam kkotji marina muchangpo munmu picnic port samgilpo sanghwa seohae seonam seongseong skywalk spot-10 spot-5
spot-6 spot-8 spot-9 suyeong taejong waon wolji yangnam yonggung home0 home2 home4'''.split())


def main():
    global SRC, GEO, ONLY
    SRC, GEO, ONLY = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), sys.argv[3:]
    for city, d in DIR.items():
        if ONLY and city not in ONLY:
            continue
        models = json.loads((ROOT/f'src/packs/{city}/models.json').read_text())
        for n, key in enumerate(models.values()):
            for t in range(4):
                put(SRC/city/f'{key}-{t}.dot.png', IMG/f'city/{city}/{key}-{t}.webp')
            put(face(panel(SRC/city/f'{key}-bare.panel.npz'), key in SEA, 100+n, city == 'busan'), IMG/f'city/{city}/{key}--1.webp')
        for f, i in ((0, 0), (9, 9), (17, 18), (26, 27)):
            put(corner(panel(SRC/f'corners/{city}_{f}-2.panel.npz'), city, i), IMG/f'{d}t/corner-{f}.webp')
        put(corner(panel(SRC/f'corners/{city}_pit-2.panel.npz'), city, 9), IMG/f'{d}t/corner-9-pit.webp')
        best = dots.load(SRC/city/f'{models[FIRST[city]]}-3.dot.png').astype(np.float32)/255
        put(half(trim(best)), IMG/f'destinations/{city}.webp')   # 전국 지도와 여행지 고르기에 뜨는 대표 그림
    if not ONLY or 'land' in ONLY:
        for t in range(4):
            put(SRC/f'land/land-{t}.dot.png', IMG/f'city/land-{t}.webp')
            if t:
                put(SRC/f'land/land-north-{t}.dot.png', IMG/f'city/land-north-{t}.webp')
        put(SRC/'land/foundation-4.dot.png', IMG/'city/foundation.webp')
        for k in ('chance', 'tax'):
            put(SRC/f'action/{k}-0.dot.png', IMG/f'city/{k}.webp')
            put(SRC/f'action/busan-{k}-0.dot.png', IMG/f'city/busan/{k}.webp')
        put(face(panel(SRC/'land/land-1-bare.panel.npz'), False, 7), IMG/'city/land--1.webp')
    if not ONLY or 'busan' in ONLY:
        for k in range(5):
            for t in range(4):
                put(SRC/f'busan/home{k}-{t}.dot.png', IMG/f'city/busan/home{k}-{t}.webp')
            put(face(panel(SRC/f'busan/home{k}-3-bare.panel.npz'), f'home{k}' in SEA, 40+k, True), IMG/f'city/busan/home{k}--1.webp')


if __name__ == '__main__':
    main()
