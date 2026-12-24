"""python scripts/busan/bake.py <렌더 폴더> [sprites|prints|icons|corners|board|room|home|thumb ...]

블렌더로 만든 그림을 게임이 읽는 크기와 자리로 굽는다. 렌더 폴더에는 다음이 있어야 한다.
  full/<이름>-<단계>.png     render.py 로 만든 칸 그림
  bare/<이름>-<단계>-bare.png  render.py --bare 로 만든 받침 없는 그림
  map-full.png, room-full.png  relief.py, room.py
  geo/tiles.json             칸 자리 (src/living/geo.js와 cn/art.js에서 뽑은 값)
"""
import sys, json, math
from pathlib import Path
import numpy as np, cv2
from PIL import Image

SRC = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / 'public/img'
DEST = PUB / 'bs'
CITY = PUB / 'city/busan'
MODELS = json.loads((ROOT / 'src/packs/busan/models.json').read_text())
SPOTS = [5, 7, 10, 12, 13, 14, 19, 22, 25, 28, 32, 35]
CORNER = {0: 'start', 9: 'island', 17: 'festival', 26: 'travel'}
GEO = json.loads((SRC / 'geo/tiles.json').read_text())
FACE = np.array([[9.25, -1.74], [1.94, 7.55]])      # city.js placement와 같은 칸 윗면


def read(p):
    a = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32) / 255
    a = a.copy(); a[..., :3] *= a[..., 3:4]; return a
def save(a, p, q=90, alpha=True):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    a = np.clip(a, 0, 1); rgb = a[..., :3] / np.maximum(a[..., 3:4], 1e-4) if a.shape[2] == 4 else a
    out = np.concatenate([rgb, a[..., 3:4]], -1) if alpha and a.shape[2] == 4 else rgb
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(p, quality=q, method=6)
def small(a, w, h): return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
def over(base, top): return base * (1 - top[..., 3:4]) + top
def ink(h, a=1.0):
    h = h.lstrip('#'); v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([*(c * a for c in v), a], np.float32)
def trim(a, pad=0):
    ys, xs = np.nonzero(a[..., 3] > .03)
    return a[max(0, ys.min() - pad):ys.max() + 1 + pad, max(0, xs.min() - pad):xs.max() + 1 + pad]
def warp(src, M, w, h, interp=cv2.INTER_AREA):
    return cv2.warpAffine(src, np.asarray(M, np.float64)[:2], (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
def grey(a, contrast=1.0):
    g = a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114
    if contrast != 1:
        g = np.clip((g - .5 * a[..., 3]) * contrast + .5 * a[..., 3], 0, a[..., 3])
    return np.dstack([g, g, g, a[..., 3]]).astype(np.float32)


# ------------------------------------------------------------------ 칸 그림
def sprites():
    for p in sorted((SRC / 'full').glob('*.png')):
        name = p.stem
        if name.rsplit('-', 1)[0] in (*CORNER.values(), 'blank'): continue
        save(small(read(p), 468, 576), CITY / (name + '.webp'), 90)


def card(art, sea):
    """사기 전의 흑백 인쇄면. 칸 테두리 안에 납작하게 놓인다"""
    U = 4; W, H = 336 * U, 266 * U
    P = lambda x, y: (int((x + 168) * U), int((y + 133) * U))
    c = np.zeros((H, W), np.float32); m = np.zeros((H, W), np.float32)
    def rounded(inset, value, target):
        r = int((24 - inset * .6) * U); i = int(inset * U)
        q = np.zeros((H, W), np.uint8)
        cv2.rectangle(q, (i + r, i), (W - i - r - 1, H - i - 1), 255, -1); cv2.rectangle(q, (i, i + r), (W - i - 1, H - i - r - 1), 255, -1)
        for x in (i + r, W - i - r - 1):
            for y in (i + r, H - i - r - 1): cv2.circle(q, (x, y), r, 255, -1, cv2.LINE_AA)
        k = q.astype(np.float32) / 255; target[:] = target * (1 - k) + value * k; return k
    rounded(0, 1., m)
    rounded(0, .20, c); rounded(4, .97, c); rounded(9, .42, c)
    face = np.zeros((H, W), np.float32); inner = rounded(12, 1., face)
    y = np.linspace(-133, 133, H)[:, None]; x = np.linspace(-168, 168, W)[None]
    # 구름 낀 하늘 → 수평선 → 물결
    bg = np.interp(y, [-122, -10, 24], [.74, .97, .93]) * np.ones((1, W))
    r = np.random.default_rng(int(art[..., 3].sum()) % 9973)
    for i, tone in enumerate((.80, .70)):
        ridge = -26 + 22 * i + 12 * np.sin(x * .031 + i * 2.1 + r.random() * 6) + 5 * np.sin(x * .083 + r.random() * 6)
        bg = np.where(y > ridge, tone, bg)
    ground = np.interp(y, [22, 130], [.50, .36] if sea else [.70, .90])
    bg = np.where(y > 24, ground, bg)
    for row in range(5):
        yy = 38 + row * 19
        d = np.abs(y - yy - 4.2 * np.abs(np.sin((x + row * 11) * .115)))
        bg = np.where((d < 1.1) & (y > 24), bg + (.26 if sea else -.10), bg)
    c = c * (1 - inner) + bg.astype(np.float32) * inner
    # 그림은 이미 칸의 기울기로 서 있다. 판에 놓일 때 두 번 기울지 않게 먼저 되돌린다
    back = np.linalg.inv(FACE / np.array([[340, 270], [340, 270]]) * 36)
    h0, w0 = art.shape[:2]; box = np.array([(0, 0), (w0, 0), (w0, h0), (0, h0)]) @ back.T; lo, hi = box.min(0), box.max(0)
    a = trim(warp(art, np.block([[back, -lo[:, None]], [np.zeros((1, 2)), np.ones((1, 1))]]), int(hi[0] - lo[0]) + 1, int(hi[1] - lo[1]) + 1))
    k = min(276 / a.shape[1], 206 / a.shape[0]) * U
    w, h = int(a.shape[1] * k), int(a.shape[0] * k)
    a = grey(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA), 1.12)
    top = int((min(101 - h / U, -h / U * .53) + 133) * U); left = (W - w) // 2
    top = max(0, top)
    sh = cv2.GaussianBlur(cv2.copyMakeBorder(a[..., 3], 40, 40, 40, 40, cv2.BORDER_CONSTANT), (0, 0), 12)[40:-40, 40:-40] * .35
    region = c[top:top + h, left:left + w]; k_ = inner[top:top + h, left:left + w]
    region[:] = region * (1 - sh * k_)
    region[:] = region * (1 - a[..., 3] * k_) + a[..., 0] * k_
    c *= 1 - .13 * np.clip((y + 20) / 150, 0, 1) * inner
    flat = np.dstack([c * m, c * m, c * m, m]).astype(np.float32)
    S = 2; M = np.eye(3); A = FACE * 36 / np.array([[340, 270], [340, 270]])
    M[:2, :2] = A / U * S; M[:2, 2] = np.array([234, 9.528 * 36]) * S - (A @ [168, 133]) * S
    return small(warp(flat, M, 468 * S, 576 * S), 468, 576)


def prints():
    for name, key in MODELS.items():
        save(card(read(SRC / f'bare/{key}-1-bare.png'), key in ('eulsuk', 'taejong', 'harbor', 'yonggung', 'gwangan', 'haeundae', 'jagalchi')), CITY / f'{key}--1.webp', 90)
    for g in range(5):
        save(card(read(SRC / f'bare/home{g}-3-bare.png'), g in (0, 2, 4)), CITY / f'home{g}--1.webp', 90)


def icons():
    """지도 위에 솟는 명소 그림. 판에 그리는 크기를 map.json의 box에도 적는다"""
    p = ROOT / 'src/living/bs/map.json'; m = json.loads(p.read_text())
    for i, key in zip(SPOTS, MODELS.values()):
        a = trim(read(SRC / f'bare/{key}-1-bare.png'), 2)
        k = min(252 / a.shape[1], 224 / a.shape[0])
        w, h = round(a.shape[1] * k), round(a.shape[0] * k)
        save(small(a, w, h), DEST / f'r/{key}.webp', 92)
        k = min(116 / w, 104 / h); w, h = round(w * k), round(h * k)
        x, y = m['regions'][str(i)]['c']
        m['regions'][str(i)].update(img=f'img/bs/r/{key}.webp', box=[x - w // 2, y + 38 - h, w, h], lift=12)
    p.write_text(json.dumps(m, ensure_ascii=False, separators=(',', ':')) + '\n')


# ------------------------------------------------------------------ 모서리
def corners():
    for i, key in (*CORNER.items(), (9, 'blank')):
        x, y, w, h = GEO['corners'][str(i)][:4]
        c, q = np.array(GEO['tiles'][i]['c']), np.array(GEO['tiles'][i]['q'])
        a, b, _, d = q
        T = lambda t: np.array([[1, 0, t[0]], [0, 1, t[1]], [0, 0, 1.]])
        L = lambda m2: np.block([[m2, np.zeros((2, 1))], [np.zeros((1, 2)), np.ones((1, 1))]])
        S = 3 * 2
        M = L(np.eye(2) * S) @ T(c - [x, y])
        if i in (0, 26): M = M @ L(np.diag([.955, .91 if i == 0 else .872]))
        M = M @ L(np.stack([b - a, d - a], 1)) @ L(np.linalg.inv(FACE)) @ T([-6.5, -9.528])
        art = read(SRC / f'full/{key}-2.png')
        M = M @ L(np.diag([13 / art.shape[1], 16 / art.shape[0]]))
        out = warp(art, M, int(w * S), int(h * S))
        save(small(out, int(w * 3), int(h * 3)), ROOT / 'scripts/busan/corner-blank.webp' if key == 'blank' else DEST / f't/corner-{i}.webp', 93)


# ------------------------------------------------------------------ 판 바탕
OUTER = np.array([(503.5, 137.5), (1946.5, 410.5), (1697.5, 1901), (84.5, 1551.5)], np.float64)
NAVY, WHITE, AQUA, CORAL, GOLD, SKY = '#0b2350', '#f6f8f4', '#1f9fb8', '#ee5438', '#f2b83f', '#8fdcdc'


def cv(h): return tuple(float(c) for c in ink(h))
def rim_square(N=3000, R=96):
    """네모 판 하나: 남색 테두리에 흰 파도와 컨테이너, 안쪽은 얕은 바다"""
    a = np.zeros((N, N, 4), np.float32); a[:] = ink(NAVY)
    I = N - 2 * R; n = 48; s = I / n
    band = np.zeros((R, I, 4), np.float32); band[:] = ink(NAVY)
    # 겹물결(파도 비늘) 두 줄
    for row, base in ((0, 58), (1, 84)):
        for i in range(-1, n + 1):
            cx = (i + .5 + .5 * row) * s
            for rad, col in ((s * .56, WHITE), (s * .46, NAVY), (s * .36, AQUA), (s * .26, NAVY), (s * .15, WHITE)):
                cv2.circle(band, (int(cx * 16), int(base * 16)), int(rad * 16), cv(col), -1, cv2.LINE_AA, 4)
        cv2.rectangle(band, (0, base + 1), (I, R), cv(NAVY), -1)
    # 사이사이에 놓인 컨테이너
    colours = (CORAL, GOLD, AQUA, WHITE, '#2f6fc4')
    for j, u in enumerate((1 / 8, 3 / 8, 5 / 8, 7 / 8)):
        x0 = int(I * u - s * 2.6); w = int(s * 5.2)
        cv2.rectangle(band, (x0 - 10, 8), (x0 + w + 10, R - 4), cv(NAVY), -1)
        cell = w / 4
        for q in range(4):
            c = colours[(j * 2 + q) % 5]; x = int(x0 + q * cell)
            cv2.rectangle(band, (x + 3, 25), (int(x + cell) - 3, 70), cv(c), -1)
            dark = tuple(v * .8 for v in cv(c)[:3]) + (1.,)
            for z in range(1, 6): cv2.line(band, (int(x + 3 + z * (cell - 6) / 6), 28), (int(x + 3 + z * (cell - 6) / 6), 67), dark, 3)
    cv2.rectangle(band, (0, 0), (I, 11), cv(WHITE), -1); cv2.rectangle(band, (0, 15), (I, 19), cv(AQUA), -1)
    cv2.rectangle(band, (0, R - 13), (I, R - 9), cv(GOLD), -1); cv2.rectangle(band, (0, R - 6), (I, R), cv(WHITE), -1)
    for k in range(4):
        side = np.rot90(a, k)
        side[:R, R:R + I] = band
    # 모서리: 구명 튜브
    for x, y in ((0, 0), (N - R, 0), (0, N - R), (N - R, N - R)):
        box = np.zeros((R, R, 4), np.float32); box[:] = ink(WHITE)
        cv2.rectangle(box, (8, 8), (R - 9, R - 9), cv(NAVY), -1)
        o = (R // 2, R // 2)
        cv2.circle(box, o, 34, cv(WHITE), -1, cv2.LINE_AA)
        for t in range(4): cv2.ellipse(box, o, (34, 34), t * 90 + 22, 0, 46, cv(CORAL), -1, cv2.LINE_AA)
        cv2.circle(box, o, 18, cv(AQUA), -1, cv2.LINE_AA)
        cv2.circle(box, o, 34, cv(NAVY), 2, cv2.LINE_AA); cv2.circle(box, o, 18, cv(NAVY), 2, cv2.LINE_AA)
        a[y:y + R, x:x + R] = box
    # 안쪽: 햇살 그물이 어른거리는 얕은 물
    def noise(cell, seed, oct_=3):
        r = np.random.default_rng(seed); out = 0; amp = 1; tot = 0
        for _ in range(oct_):
            g = r.random((int(I / cell) + 3,) * 2).astype(np.float32)
            out = out + cv2.resize(g, (I, I), interpolation=cv2.INTER_CUBIC) * amp; tot += amp; amp *= .5; cell /= 2
        return out / tot
    water = np.zeros((I, I, 3), np.float32)
    base = noise(420, 2)[..., None]
    water[:] = ink('#8ed9dc')[:3] * (1 - base) + ink('#b9ece6')[:3] * base
    net = np.clip(np.exp(-(np.abs(noise(120, 7) - .5) / .02) ** 1.2) + np.exp(-(np.abs(noise(96, 8) - .5) / .018) ** 1.2), 0, 1)[..., None] * .55
    water = water * (1 - net) + net * ink('#f2fffb')[:3]
    # 테두리 그늘
    g = np.minimum.outer(np.arange(I), np.arange(I)); far = np.minimum.outer(np.arange(I)[::-1], np.arange(I)[::-1])
    sh = np.exp(-np.maximum(g, 0) / 34.) * .42 + np.exp(-far / 16.) * .12
    water = water * (1 - np.clip(sh, 0, .5)[..., None]) + np.clip(sh, 0, .5)[..., None] * ink('#0b3a63')[:3]
    a[R:N - R, R:N - R, :3] = water
    return a


def board_art(drawmap=True):
    S = 2; Z = 2048 * S; N = 3000
    H = cv2.getPerspectiveTransform(np.array([(0, 0), (N, 0), (N, N), (0, N)], np.float32), (OUTER * S).astype(np.float32))
    top = cv2.warpPerspective(rim_square(N), H, (Z, Z), flags=cv2.INTER_AREA)
    m = np.zeros((Z, Z), np.uint8); cv2.fillPoly(m, [np.round(OUTER * S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    mask = (m / 255.).astype(np.float32)[..., None]
    top[..., :3] *= mask; top[..., 3:4] = mask
    # 물에 뜬 두께와 흰 물거품
    out = np.zeros((Z, Z, 4), np.float32); T = 20 * S
    hull = np.zeros((Z, Z), np.uint8)
    for d in range(0, T, 2): cv2.fillPoly(hull, [np.round((OUTER * S + [0, d]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    far = cv2.distanceTransform((hull < 128).astype(np.uint8), cv2.DIST_L2, 5) / S
    yy, xx = np.mgrid[0:Z, 0:Z].astype(np.float32) / S
    wob = 5 + 2.6 * np.sin(xx / 17 + np.sin(yy / 31) * 2) + 2 * np.sin(yy / 13 + 1)
    foam = np.clip(1.2 - np.abs(far - wob) / 2.4, 0, 1) * .85 + np.clip(1 - far / 5, 0, 1) * .75
    foam += np.clip(1 - np.abs(far - wob - 9) / 1.6, 0, 1) * .34 * (np.sin(xx / 23 + yy / 19) > -.2)
    foam = np.clip(foam, 0, .92)[..., None]
    out = np.concatenate([foam, foam, foam, foam], -1).astype(np.float32)
    h = (hull / 255.).astype(np.float32)[..., None]
    edge = np.zeros((Z, Z, 4), np.float32); edge[:] = ink('#081a3c')
    out = out * (1 - h) + edge * h
    strip = np.zeros((Z, Z), np.uint8)
    for d in range(T - 14, T - 6): cv2.fillPoly(strip, [np.round((OUTER * S + [0, d]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    tmp = np.zeros((Z, Z), np.uint8)
    for d in range(0, T - 14): cv2.fillPoly(tmp, [np.round((OUTER * S + [0, d]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    s_ = np.clip(strip.astype(np.float32) - tmp, 0, 255)[..., None] / 255
    out = out * (1 - s_) + ink(CORAL) * s_
    out = over(out, top)
    if not drawmap: return out
    # ---- 가운데 지도
    A = np.array([[1, -.2, 200], [.2, 1, -204.8], [0, 0, 1]])
    pic = read(SRC / 'map-full.png'); k = 1170 / pic.shape[0]
    M = np.diag([S, S, 1.]) @ A @ np.array([[k, 0, 448], [0, k, 393], [0, 0, 1.]])
    img = warp(pic, M, Z, Z)
    clip = np.array([(521, 420), (1607, 411), (1625, 1522), (447, 1503)], float) @ A[:2, :2].T + A[:2, 2]
    m = np.zeros((Z, Z), np.uint8); cv2.fillPoly(m, [np.round(clip * S * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    out = over(out, img * (m / 255.).astype(np.float32)[..., None])
    data = json.loads((ROOT / 'src/living/bs/map.json').read_text()); regs = data['regions']
    def rings(d): return [np.array([[float(v) for v in p.split(',')] for p in r.split('L')]) for r in d.strip('M').rstrip('Z').split('ZM')]
    seam = np.zeros((Z, Z), np.uint8)
    for i, r in regs.items():
        if int(i) in SPOTS or int(i) in (0, 9, 18, 27): continue
        for q in rings(r['zone']): cv2.polylines(seam, [np.round(q * S * 16).astype(np.int32)], True, 255, 3, cv2.LINE_AA, 4)
    for i in (*SPOTS, 0, 9, 18, 27):
        for q in rings(regs[str(i)]['zone']): cv2.fillPoly(seam, [np.round(q * S * 16).astype(np.int32)], 0)
    seam = cv2.GaussianBlur(seam, (0, 0), .7).astype(np.float32)[..., None] / 255 * .62
    out[..., :3] = out[..., :3] * (1 - seam) + seam
    # ---- 명소 그림: 흰 빛무리와 그림자
    draw = []
    for i, key in zip(SPOTS, MODELS.values()):
        draw.append((regs[str(i)]['box'], trim(read(SRC / f'bare/{key}-1-bare.png'), 2)))
    for i, key in ((0, 'start'), (9, 'island'), (18, 'festival'), (27, 'travel')):
        a = trim(read(SRC / f'bare/{key}-2-bare.png'), 2); q = min(96 / a.shape[1], 84 / a.shape[0])
        w, h = round(a.shape[1] * q), round(a.shape[0] * q); x, y = regs[str(i)]['c']
        draw.append(([x - w // 2, y + 32 - h, w, h], a))
    for (x, y, w, h), a in sorted(draw, key=lambda d: d[0][1] + d[0][3]):
        P = 24; g = cv2.copyMakeBorder(small(a, w * S, h * S), P, P, P, P, cv2.BORDER_CONSTANT)
        y0, x0 = y * S - P, x * S - P; view = out[y0:y0 + g.shape[0], x0:x0 + g.shape[1]]
        halo = np.clip(cv2.GaussianBlur(g[..., 3], (0, 0), 5) * 1.5, 0, 1)[..., None] * .92
        view[:] = view * (1 - halo) + ink('#fdfdf2') * halo
        sh = np.roll(cv2.GaussianBlur(g[..., 3], (0, 0), 3), (5, 4), (0, 1))[..., None] * .55
        view[:] = view * (1 - sh) + ink('#0a2036') * sh
        view[:] = over(view, g)
    return out


# CSS filter와 같은 계산 (scripts/pt-board.mjs의 계절 값)
def css(a, steps):
    rgb = a[..., :3] / np.maximum(a[..., 3:4], 1e-4)
    for kind, v in steps:
        if kind == 'bright': rgb = rgb * v
        elif kind == 'contrast': rgb = (rgb - .5) * v + .5
        else:
            if kind == 'sat':
                M = [[.213 + .787 * v, .715 - .715 * v, .072 - .072 * v], [.213 - .213 * v, .715 + .285 * v, .072 - .072 * v], [.213 - .213 * v, .715 - .715 * v, .072 + .928 * v]]
            elif kind == 'gray':
                g = 1 - v; M = [[.2126 + .7874 * g, .7152 - .7152 * g, .0722 - .0722 * g], [.2126 - .2126 * g, .7152 + .2848 * g, .0722 - .0722 * g], [.2126 - .2126 * g, .7152 - .7152 * g, .0722 + .9278 * g]]
            elif kind == 'sepia':
                g = 1 - v; M = [[.393 + .607 * g, .769 - .769 * g, .189 - .189 * g], [.349 - .349 * g, .686 + .314 * g, .168 - .168 * g], [.272 - .272 * g, .534 - .534 * g, .131 + .869 * g]]
            else:
                c, s = math.cos(math.radians(v)), math.sin(math.radians(v))
                M = [[.213 + c * .787 - s * .213, .715 - c * .715 - s * .715, .072 - c * .072 + s * .928], [.213 - c * .213 + s * .143, .715 + c * .285 + s * .140, .072 - c * .072 - s * .283], [.213 - c * .213 - s * .787, .715 - c * .715 + s * .715, .072 + c * .928 + s * .072]]
            rgb = rgb @ np.array(M, np.float32).T
        rgb = np.clip(rgb, 0, 1)
    return np.concatenate([rgb * a[..., 3:4], a[..., 3:4]], -1).astype(np.float32)
# 바다가 잿빛이나 보랏빛으로 돌지 않게 다른 판보다 색조를 덜 돌린다
SEASONS = {'base': [], 'gray': [('gray', .95), ('bright', .98)],
           'base-spring': [('sat', 1.08), ('bright', 1.04)], 'base-summer': [('sat', 1.22), ('contrast', 1.05), ('bright', 1.02)],
           'base-autumn': [('sepia', .24), ('sat', 1.25), ('hue', -8)], 'base-winter': [('sat', .66), ('bright', 1.10), ('contrast', .95)]}
def cut(a, W, H, cols, rows, name, q):
    tw, th = W // cols, H // rows
    for r in range(rows):
        for c in range(cols):
            x, y = max(0, c * tw - 2), max(0, r * th - 2)
            save(a[y:min(H, (r + 1) * th + 2), x:min(W, (c + 1) * tw + 2)], DEST / f'{name}-{r}{c}.webp', q)


def board():
    art = small(board_art(), 2048, 2048)
    save(art, DEST / 'base.webp', 86); save(small(art, 1024, 1024), DEST / 'base-s.webp', 86)
    for season, steps in SEASONS.items():
        cut(css(art, steps) if steps else art, 2048, 2048, 4, 4, 'tiles/' + season, 86)


def room():
    a = np.asarray(Image.open(SRC / 'room-full.png').convert('RGB')).astype(np.float32) / 255
    cut(cv2.resize(a, (2720, 1530), interpolation=cv2.INTER_AREA), 2720, 1530, 4, 2, 'tiles/room', 84)


def home():
    """첫 화면의 꾸며 놓은 판"""
    out = small(board_art(), 2048, 2048)
    t = [np.array(v['c']) for v in GEO['tiles']]; t.insert(13, t[13])
    ang = math.atan2(161.9, 849.2)
    for i in range(10, 18): t[i] = np.array([1198.3 + math.cos(ang) * (13.5 - i) * 126, 374.9 + math.sin(ang) * (13.5 - i) * 126])
    def put(a, x, y, w, h):
        g = small(a, round(w), round(h)); x, y = round(x), round(y)
        out[y:y + g.shape[0], x:x + g.shape[1]] = over(out[y:y + g.shape[0], x:x + g.shape[1]], g)
    items = [(GEO['corners'][str(i)][1] + 100, read(DEST / f't/corner-{i}.webp'), GEO['corners'][str(i)][:4]) for i in CORNER]
    group = {n: g for g, ids in enumerate(((1, 3, 4), (6, 8, 11), (16, 17, 20), (21, 24, 26), (29, 31, 34))) for n in ids}
    names = dict(zip(SPOTS, MODELS.values()))
    for i in range(1, 36):
        if i in (9, 18, 27, 2, 15, 23, 30, 33): continue
        x, y = t[i]; w = 148 if 9 < i < 18 else 157
        key = f'{names[i]}-2' if i in names else f'home{group[i]}-{1 + i % 3}'
        items.append((y, read(CITY / (key + '.webp')), [x - w / 2, y - w * .73, w, w * 16 / 13]))
    for _, a, r in sorted(items, key=lambda q: q[0]): put(a, *r)
    save(out, DEST / 'home.webp', 88)


def thumb():
    a = trim(read(SRC / 'bare/gwangan-1-bare.png')); k = 96 / max(a.shape[:2]); g = small(a, round(a.shape[1] * k), round(a.shape[0] * k))
    out = np.zeros((100, 100, 4), np.float32); y, x = (100 - g.shape[0]) // 2, (100 - g.shape[1]) // 2
    out[y:y + g.shape[0], x:x + g.shape[1]] = g; save(out, PUB / 'destinations/busan.webp', 94)


if __name__ == '__main__':
    for job in sys.argv[2:] or ('sprites', 'prints', 'icons', 'corners', 'board', 'room', 'home', 'thumb'):
        globals()[job](); print(job, flush=True)
