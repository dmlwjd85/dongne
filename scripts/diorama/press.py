"""python press.py <구운 폴더> <귀퉁이 좌표 geo.json> [도시 ...]   구운 그림을 게임이 읽는 크기와 자리로 넣는다.

명소와 집의 단계 그림, 사기 전 흑백 인쇄면, 네 귀퉁이와 무인도 구덩이(t/), 여행지 대표 그림을 만든다.
geo.json은 실행 중인 게임에서 뽑은 {도시: {corners, tiles:[{c,q}]}}이다.
"""
import sys, json, os
from pathlib import Path
import numpy as np, cv2
from PIL import Image

SRC = GEO = ONLY = None
ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT/'public/img'
DIR = dict(dangjin='', chungnam='cn/', pyeongtaek='pt/', seosan='ss/', suncheon='sc/', gyeongju='gj/', busan='bs/', cheonan='ca/', seoul='sl/', daejeon='dj/', samcheok='sk/', gyeryong='gr/', nonsan='ns/', asan='as/', boryeong='br/', gongju='gu/')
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


def warp(a, M, w, h):
    return cv2.warpAffine(a, np.asarray(M, np.float64)[:2], (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def grey(a, k=1.0):
    g = a[..., 0]*.299+a[..., 1]*.587+a[..., 2]*.114
    g = np.clip((g-.42*a[..., 3])*k+.54*a[..., 3], 0, a[..., 3])
    return np.dstack([g, g, g, a[..., 3]]).astype(np.float32)


def face(art, sea, seed, dark=False):
    """사기 전의 흑백 인쇄면. 칸 테두리 안에 납작하게 놓인다."""
    U = 4
    W, H = 336*U, 266*U
    c, m = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)

    def rounded(inset, value, target):
        r, i = int((24-inset*.6)*U), int(inset*U)
        q = np.zeros((H, W), np.uint8)
        cv2.rectangle(q, (i+r, i), (W-i-r-1, H-i-1), 255, -1)
        cv2.rectangle(q, (i, i+r), (W-i-1, H-i-r-1), 255, -1)
        for x in (i+r, W-i-r-1):
            for y in (i+r, H-i-r-1):
                cv2.circle(q, (x, y), r, 255, -1, cv2.LINE_AA)
        k = q.astype(np.float32)/255
        target[:] = target*(1-k)+value*k
        return k
    rounded(0, 1., m)
    rounded(0, .20 if dark else .52, c)
    rounded(3.5, .97, c)
    rounded(10, .46, c)
    f = np.zeros((H, W), np.float32)
    inner = rounded(12.5, 1., f)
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
            bg = np.where((d < 1.1) & (y > 24), bg+.24, bg)
    c = c*(1-inner)+bg.astype(np.float32)*inner
    # 그림은 이미 칸의 기울기로 서 있다. 판에 놓일 때 두 번 기울지 않게 먼저 되돌린다
    back = np.linalg.inv(FACE/np.array([[340, 270], [340, 270]])*36)
    h0, w0 = art.shape[:2]
    box = np.array([(0, 0), (w0, 0), (w0, h0), (0, h0)]) @ back.T
    lo, hi = box.min(0), box.max(0)
    a = trim(warp(art, np.block([[back, -lo[:, None]], [np.zeros((1, 2)), np.ones((1, 1))]]), int(hi[0]-lo[0])+1, int(hi[1]-lo[1])+1))
    k = min(286/a.shape[1], 212/a.shape[0])*U
    w, h = int(a.shape[1]*k), int(a.shape[0]*k)
    a = grey(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA), 1.30)
    top = max(0, int((min(104-h/U, -h/U*.53)+133)*U))
    left = (W-w)//2
    sh = cv2.GaussianBlur(cv2.copyMakeBorder(a[..., 3], 40, 40, 40, 40, cv2.BORDER_CONSTANT), (0, 0), 12)[40:-40, 40:-40]*.35
    reg, k_ = c[top:top+h, left:left+w], inner[top:top+h, left:left+w]
    n = reg.shape[0]
    reg[:] = reg*(1-sh[:n]*k_)
    reg[:] = reg*(1-a[:n, :, 3]*k_)+a[:n, :, 0]*k_
    c *= 1-.10*np.clip((y+20)/150, 0, 1)*inner
    flat = np.dstack([c*m, c*m, c*m, m]).astype(np.float32)
    S = 2
    M = np.eye(3)
    A = FACE*36/np.array([[340, 270], [340, 270]])
    M[:2, :2] = A/U*S
    M[:2, 2] = np.array([234, 9.528*36])*S-(A @ [168, 133])*S
    return cv2.resize(warp(flat, M, 468*S, 576*S), (468, 576), interpolation=cv2.INTER_AREA)


def corner(art, city, i):
    """비스듬한 귀퉁이 자리에 맞춰 눕힌다. i는 칸 번호."""
    x, y, w, h = GEO[city]['corners'][str(i)][:4]
    t = GEO[city]['tiles'][i]
    c, (a, b, _, d) = np.array(t['c']), np.array(t['q'])
    T = lambda t: np.array([[1, 0, t[0]], [0, 1, t[1]], [0, 0, 1.]])
    L = lambda m2: np.block([[m2, np.zeros((2, 1))], [np.zeros((1, 2)), np.ones((1, 1))]])
    S = 6
    M = L(np.eye(2)*S) @ T(c-[x, y])
    if i in (0, 27):
        M = M @ L(np.diag([.955, .91 if i == 0 else .872]))
    M = M @ L(np.stack([b-a, d-a], 1)) @ L(np.linalg.inv(FACE)) @ T([-6.5, -9.528]) @ L(np.diag([13/art.shape[1], 16/art.shape[0]]))
    return cv2.resize(warp(art, M, int(w*S), int(h*S)), (int(w*3), int(h*3)), interpolation=cv2.INTER_AREA)


SEA = set('''spot-5 spot-6 spot-10 daecheon kkotji seohae gampo munmu wolji yangnam elephant ganwol samgilpo juam waon marina port seongseong bridge dam banpo
eulsuk taejong jeongan goma muchangpo sanghwa daechonhang tunnel daecheonbeach gokgyo oknyeo amyong dugye haneulsori harbor cablesk jangho skywalk isabu donghaebi yonggung gwangan haeundae jagalchi home0 home2 home4'''.split())


def main():
    global SRC, GEO, ONLY
    SRC, GEO, ONLY = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), sys.argv[3:]
    for city, d in DIR.items():
        if ONLY and city not in ONLY:
            continue
        models = json.loads((ROOT/f'src/packs/{city}/models.json').read_text())
        for n, key in enumerate(models.values()):
            for t in range(4):
                save(read(SRC/city/f'{key}-{t}.png'), IMG/f'city/{city}/{key}-{t}.webp')
            bare = read(SRC/city/f'{key}-bare0.npy')
            save(face(bare, key in SEA, 100+n, city == 'busan'), IMG/f'city/{city}/{key}--1.webp', 86)
        for f, i in ((0, 0), (9, 9), (17, 18), (26, 27)):
            p = SRC/f'corners/{city}_{f}-2.png'
            if p.exists():
                save(corner(read(p), city, i), IMG/f'{d}t/corner-{f}.webp', 90)
        p = SRC/f'corners/{city}_pit-2.png'
        if p.exists():
            save(corner(read(p), city, 9), IMG/f'{d}t/corner-9-pit.webp', 90)
        best = trim(read(SRC/city/f'{models[FIRST[city]]}-3.png'), 1)      # 전국 지도와 여행지 고르기에 뜨는 대표 그림
        k = 200/best.shape[0]
        save(cv2.resize(best, (round(best.shape[1]*k), 200), interpolation=cv2.INTER_AREA), IMG/f'destinations/{city}.webp', 86)
    if not ONLY or 'land' in ONLY:
        for t in range(4):
            save(read(SRC/f'land/land-{t}.png'), IMG/f'city/land-{t}.webp')
            if t:
                save(read(SRC/f'land/land-north-{t}.png'), IMG/f'city/land-north-{t}.webp')
        save(read(SRC/'land/foundation-4.png'), IMG/'city/foundation.webp')
        for k in ('chance', 'tax'):
            save(read(SRC/f'action/{k}-0.png'), IMG/f'city/{k}.webp')
            save(read(SRC/f'action/busan-{k}-0.png'), IMG/f'city/busan/{k}.webp')
        save(face(read(SRC/'land/land-1-bare0.npy'), False, 7), IMG/'city/land--1.webp', 86)
    if not ONLY or 'busan' in ONLY:
        for k in range(5):
            for t in range(4):
                save(read(SRC/f'busan/home{k}-{t}.png'), IMG/f'city/busan/home{k}-{t}.webp')
            save(face(read(SRC/f'busan/home{k}-3-bare0.npy'), f'home{k}' in SEA, 40+k, True), IMG/f'city/busan/home{k}--1.webp', 86)


if __name__ == '__main__':
    main()
