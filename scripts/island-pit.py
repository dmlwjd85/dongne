#!/usr/bin/env python3
"""무인도 구덩이: 도시마다 있는 무인도 귀퉁이 그림(t/corner-9.webp)을 깊은 구덩이로 다시 그린다.

  python3 scripts/island-pit.py            # 모든 도시
  python3 scripts/island-pit.py cheonan    # 한 도시

결과는 같은 크기의 t/corner-9-pit.webp. 게임은 이 그림이 없는 도시에서는 원래 그림을 그대로 쓴다.
새 도시는 CITIES에 한 줄을 넣는다. blank는 빈 받침 그림이다(있으면 테두리를 이어 그리지 않고 그대로 쓴다). isle은 물 위에 솟은 섬의 윤곽(원래 그림 좌표)이다.
None이면 물까지 통째로 바닥에 깔고, crown은 뒤 테두리 위로 넘어온 나무만 따로 살릴 때 쓴다.
필요한 것: Pillow, numpy, opencv-python-headless
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / 'public/img'
SS = 2            # 두 배로 그려서 줄인다
FLOOR = .52       # 바닥이 입구보다 얼마나 작아 보이나
DROP = 58         # 바닥이 아래로 내려앉은 거리(그림 좌표)

WOOD = dict(hole=[(120, 138), (488, 207), (423, 521), (62, 447)], outer=[(111, 117), (524, 195), (453, 533), (49, 459)])
LACQUER = dict(hole=[(112, 136), (494, 208), (450, 516), (70, 455)], outer=[(98, 120), (506, 194)], cut=False, rim='sl')
LIGHTHOUSE = [(236, 100), (250, 82), (300, 82), (320, 104), (320, 190), (312, 215), (380, 230), (430, 290), (434, 360),
              (380, 405), (250, 412), (150, 370), (130, 330), (130, 280), (170, 235), (172, 180), (195, 165), (232, 172)]
CITIES = {
    'dangjin': dict(dir='', hole=[(92, 112), (432, 176), (372, 466), (38, 398)], outer=[(84, 92), (466, 164), (400, 476), (26, 408)],
                    isle=[(188, 46), (286, 46), (288, 186), (345, 190), (386, 264), (386, 345), (300, 375), (180, 372), (95, 330),
                          (95, 266), (136, 212), (140, 158), (162, 140), (188, 146)]),
    'chungnam': dict(dir='cn/', **WOOD, isle=LIGHTHOUSE),
    'pyeongtaek': dict(dir='pt/', **WOOD, isle=LIGHTHOUSE),
    'seosan': dict(dir='ss/', **WOOD, isle=[(165, 200), (175, 130), (215, 80), (262, 88), (300, 150), (322, 180), (330, 162), (382, 160),
                   (405, 205), (394, 235), (430, 285), (442, 330), (420, 388), (378, 388), (375, 440), (340, 458), (283, 443),
                   (283, 398), (170, 385), (130, 345), (115, 290), (150, 255), (195, 228)]),
    'suncheon': dict(dir='sc/', **WOOD, isle=[(182, 130), (200, 98), (235, 92), (260, 68), (302, 68), (342, 110), (376, 160), (376, 192),
                     (398, 215), (400, 265), (425, 300), (430, 350), (390, 405), (250, 412), (150, 372), (125, 330), (130, 290),
                     (180, 240), (200, 215), (190, 170)]),
    'daejeon': dict(dir='dj/', **LACQUER, isle=None, crown=[(118, 215), (150, 140), (240, 84), (300, 84), (360, 108), (428, 142),
                    (428, 178), (380, 200), (360, 240), (140, 240)]),
    'seoul': dict(dir='sl/', **LACQUER, isle=None, crown=None),
    'cheonan': dict(dir='ca/', **LACQUER, isle=None, crown=[(158, 250), (160, 100), (225, 40), (295, 34), (345, 62), (408, 120),
                    (430, 190), (430, 270)]),
    'busan': dict(dir='bs/', hole=[(106, 126), (506, 197), (453, 528), (61, 462)], isle=None, blank='scripts/busan/corner-blank.webp'),
    'gyeongju': dict(dir='gj/', **LACQUER, isle=None, crown=[(104, 250), (100, 130), (140, 84), (180, 46), (262, 52), (330, 66),
                     (395, 104), (450, 146), (458, 196), (410, 222)]),
}


def load(path):
    a = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32) / 255
    a = a.copy()
    a[..., :3] *= a[..., 3:4]
    return cv2.resize(a, None, fx=SS, fy=SS, interpolation=cv2.INTER_CUBIC).clip(0, 1)


def rounded(quad, r, n=12):
    q, out = np.array(quad, float), []
    for i in range(4):
        p, a, b = q[i], q[i - 1], q[(i + 1) % 4]
        s, e = p + (a - p) * r, p + (b - p) * r
        for t in np.linspace(0, 1, n):
            out.append((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e)
    return np.array(out)


def mask(shape, pts):
    m = np.zeros(shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts) * SS * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def blur(m, r):
    return cv2.GaussianBlur(m, (0, 0), r * SS)


def over(base, top):
    return base * (1 - top[..., 3:4]) + top


def shade(base, m, col, op):
    m = (m * op)[..., None]
    base[..., :3] = base[..., :3] * (1 - m) + np.array(col, np.float32) * m * base[..., 3:4]


def shift(m, x, y):
    return cv2.warpAffine(m, np.float32([[1, 0, x * SS], [0, 1, y * SS]]), (m.shape[1], m.shape[0]))


def stones(w=1200, h=760, seed=2):
    """이끼 낀 돌벽 결"""
    rng = np.random.default_rng(seed)
    im, hm, y = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32), 0
    while y < h:
        rh, x = int(rng.integers(84, 124)), -int(rng.integers(0, 120))
        while x < w:
            rw = int(rng.integers(130, 250))
            x0, y0, x1, y1 = max(x + 4, 0), max(y + 4, 0), min(x + rw - 4, w), min(y + rh - 4, h)
            if x1 > x0 and y1 > y0:
                yy, xx = np.mgrid[y0:y1, x0:x1]
                e = np.clip(np.minimum(np.minimum(xx - x - 4, x + rw - 5 - xx), np.minimum(yy - y - 4, y + rh - 5 - yy)) / 18, 0, 1) ** .6
                im[y0:y1, x0:x1] = np.array([.62, .58, .52]) * rng.uniform(.74, 1.12)
                hm[y0:y1, x0:x1] = e + rng.uniform(0, .25)
            x += rw
        y += rh
    n = sum(cv2.resize(rng.random((max(2, h // s), max(2, w // s))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * a
            for s, a in ((90, .5), (30, .3), (8, .22), (2, .1)))
    relief = cv2.GaussianBlur(hm, (0, 0), 2.2) + .36 * n
    im = np.where(hm[..., None] > 0, im, np.float32([.17, .15, .14]))
    im *= np.clip(1 + .55 * cv2.Sobel(relief, cv2.CV_32F, 0, 1) + .38 * cv2.Sobel(relief, cv2.CV_32F, 1, 0), .35, 1.7)[..., None]
    im *= (.78 + .36 * n)[..., None]
    moss = np.clip((n - .6) * 4 + (.5 - np.linspace(0, 1, h)[:, None]) * 1.3, 0, 1)[..., None] * .55
    return (im * (1 - moss) + np.float32([.32, .46, .18]) * (.5 + .8 * n[..., None]) * moss).clip(0, 1)


def warp(tex, dst, shape):
    h, w = tex.shape[:2]
    m = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(dst) * SS)
    rgba = np.dstack([tex, np.ones((h, w), np.float32)]) if tex.shape[2] == 3 else tex
    return cv2.warpPerspective(rgba, m, (shape[1], shape[0]), flags=cv2.INTER_AREA).clip(0, 1)


def clean_rim(art, city):
    """섬과 새가 걸친 뒤쪽 테두리를 왼쪽 테두리 무늬로 이어 그린다"""
    outer = 1
    if city.get('cut', True):
        ring = rounded(city['outer'], .17)
        outer = mask(art.shape, cv2.convexHull(np.float32(np.concatenate([ring, ring + [0, 52]])))[:, 0])[..., None]
    h, w = art.shape[:2]
    xs, ys = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    (ax, ay), (bx, by) = city['outer'][0], city['outer'][1]
    x0, slope = (ax + (bx - ax) * .12) * SS, (by - ay) / (bx - ax)
    wob = 6 * SS * np.abs(((xs - x0) / (12 * SS)) % 2 - 1)
    moved = cv2.remap(art, x0 - 6 * SS + wob, ys - (xs - x0 + 6 * SS - wob) * slope, cv2.INTER_LINEAR)
    limit = (ay + (by - ay) + 34) * SS
    k = np.clip(np.minimum((xs - x0) / 16, ((ax + (bx - ax) * .88) * SS - xs) / 16), 0, 1) * np.clip((limit - ys) / 16, 0, 1)
    return (art * (1 - k[..., None]) + moved * k[..., None]) * outer


def draw(name):
    city = CITIES[name]
    folder = ROOT / city['dir'] / 't'
    art = load(folder / 'corner-9.webp')
    # 칠기 테두리는 나무가 걸치지 않은 서울 그림에서 가져온다
    tile = load(ROOT.parent.parent / city['blank']) if city.get('blank') else clean_rim(load(ROOT / city['rim'] / 't/corner-9.webp') if city.get('rim') else art, city)
    q = np.array(city['hole'], float)
    hole = mask(art.shape, rounded(q, .15))
    ctr = q.mean(0)
    f = ctr + (q - ctr) * FLOOR + [0, DROP]
    pit = np.zeros_like(art)
    pit[...] = (.03, .04, .05, 1)
    # 바닥
    water = np.zeros((300, 300, 3), np.float32)
    n = cv2.resize(np.random.default_rng(4).random((30, 14)).astype(np.float32), (300, 300), interpolation=cv2.INTER_CUBIC)
    water[:] = np.float32([.10, .50, .56]) * (.72 + .6 * n[..., None])
    pit = over(pit, warp(water, f, art.shape))
    # 벽: 뒤, 오른쪽, 앞, 왼쪽
    rock = stones()
    yv = np.linspace(0, 1, rock.shape[0])[:, None, None]
    for k, light in enumerate((1.12, .74, .6, .98)):
        a, b, c, d = q[k], q[(k + 1) % 4], f[(k + 1) % 4], f[k]
        e1, e3 = b - a, d - a
        if e1[0] * e3[1] - e1[1] * e3[0] <= 0:
            continue
        tex = (rock[:, ::-1] if k % 2 else rock) * np.clip(1.22 - .78 * yv ** .8, .2, 1.3) * light
        pit = over(pit, warp(tex.clip(0, 1).astype(np.float32), [a, b, c, d], art.shape))
    # 섬
    scene_c = np.array(city['hole'], float).mean(0)
    m = np.float32([[FLOOR, 0, (f.mean(0)[0] - scene_c[0] * FLOOR) * SS], [0, FLOOR, (f.mean(0)[1] - scene_c[1] * FLOOR) * SS]])
    if city['isle']:
        keep = mask(art.shape, city['isle'])
    else:
        keep = mask(art.shape, rounded(q, .15))
        if city.get('crown'):
            keep = np.maximum(keep, mask(art.shape, city['crown']))
    isle = cv2.warpAffine(art * blur(keep, .8)[..., None], m, (art.shape[1], art.shape[0]), flags=cv2.INTER_AREA)
    shade(pit, blur(shift(isle[..., 3], 7, 5), 4), (.02, .04, .08), .5)
    pit = over(pit, isle)
    foot = mask(art.shape, f)
    if not city['isle']:
        shade(pit, np.clip((1 - blur(foot, 6)) * 2, 0, 1) * foot, (.02, .04, .08), .55)
    # 밧줄 사다리 (뒤 벽)
    ta, tb = q[0] + (q[1] - q[0]) * .70, q[0] + (q[1] - q[0]) * .83
    ba, bb = f[0] + (f[1] - f[0]) * .70, f[0] + (f[1] - f[0]) * .83
    at = lambda u, v: (1 - v) * (ta + (tb - ta) * u) + v * (ba + (bb - ba) * u)
    ink, cover = np.zeros(art.shape[:2] + (3,), np.uint8), np.zeros(art.shape[:2], np.uint8)
    def stroke(p, r, wd, col):
        for target, value in ((ink, tuple(int(c * 255) for c in col)), (cover, 255)):
            cv2.line(target, tuple(np.int32(p * SS * 16)), tuple(np.int32(r * SS * 16)), value, max(1, round(wd * SS)), cv2.LINE_AA, 4)
    steps = [(1 - 1 / (1 + (1 / FLOOR - 1) * j / 9)) / (1 - FLOOR) for j in range(10)]
    for a, b in zip(steps, steps[1:]):
        z, lum = 1 - (1 - FLOOR) * a, 1.08 - .5 * a
        for u in (0, 1):
            stroke(at(u, a), at(u, b), 5 * z, np.array([.84, .68, .42]) * lum)
        if a:
            stroke(at(-.12, a), at(1.12, a), 7 * z, np.array([.68, .45, .25]) * lum)
    k = cover.astype(np.float32) / 255
    shade(pit, blur(shift(k, 6, 5), 2.4), (.02, .02, .02), .6)
    col = np.where(k[..., None] > .02, ink.astype(np.float32) / 255 / np.maximum(k[..., None], .2), 0).clip(0, 1)
    pit = over(pit, np.dstack([col * k[..., None], k]))
    # 입구 그늘
    shade(pit, blur(1 - shift(hole, 13, 17), 9), (.01, .02, .05), .55)
    shade(pit, blur(1 - hole, 5), (.01, .02, .05), .5)
    out = tile * (1 - hole[..., None]) + pit * hole[..., None]
    edge = np.zeros(art.shape[:2], np.uint8)
    cv2.polylines(edge, [np.int32(rounded(q, .15) * SS * 16)], True, 255, round(3.4 * SS), cv2.LINE_AA, 4)
    e = (edge.astype(np.float32) / 255 * .92)[..., None]
    out = out * (1 - e) + np.float32([.99, .85, .52, 1]) * e
    out = cv2.resize(out, None, fx=1 / SS, fy=1 / SS, interpolation=cv2.INTER_AREA).clip(0, 1)
    out[..., :3] = np.where(out[..., 3:4] > 1e-3, out[..., :3] / np.maximum(out[..., 3:4], 1e-3), 0).clip(0, 1)
    target = folder / 'corner-9-pit.webp'
    Image.fromarray((out * 255 + .5).astype(np.uint8), 'RGBA').save(target, quality=88, method=6)
    print(name, target.stat().st_size)


for city_name in sys.argv[1:] or CITIES:
    draw(city_name)
