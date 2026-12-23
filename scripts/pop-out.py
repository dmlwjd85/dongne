#!/usr/bin/env python3
"""필살기 때 화면 앞으로 튀어나오는 인물 그림을 만든다: public/img/pop/<인물>.webp 와 그림자 <인물>-s.webp

  python3 scripts/pop-out.py            # 모두
  python3 scripts/pop-out.py sejong     # 한 명

위에서 내려다본 각도라 머리와 손은 보는 사람 쪽으로 크게, 발은 멀리 작게 그린다.
큰 원화(public/chars/<인물>-wave.webp, 높이 720)가 있으면 그것을, 없으면 말 그림의 기쁜 자세
(img/<인물>-cheer-body.webp, 높이 약 360)를 만화 선을 살려 키워 쓴다.
새 원화를 받으면 public/chars/에 같은 이름으로 넣고 다시 실행하면 된다. 앱 코드는 고칠 것이 없다.
필요한 것: Pillow, numpy, opencv-python-headless
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

PUBLIC = Path(__file__).resolve().parent.parent / 'public'
CAST = ['sejong', 'sunsin', 'yeongsil', 'heojun', 'jeongho', 'kimgu', 'gwansun', 'saimdang', 'seondeok']
HEIGHT = 1000        # 만들어 둘 그림 높이
HEAD, FEET = 1.34, .56   # 위쪽과 아래쪽 폭의 비율
HAT = {'sejong': (170 / 720, .62)}   # 내려다보면 짧아 보이는 높은 모자: (모자 높이, 줄일 비율)


def crisp(img, sigma):
    """만화 그림용 선명하게 하기: 번진 경계를 가까운 색 쪽으로 밀어 선을 또렷하게 한다"""
    for _ in range(4):
        g = cv2.GaussianBlur(cv2.cvtColor(img[..., :3], cv2.COLOR_RGB2GRAY), (0, 0), sigma)
        gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
        gxx, gxy, gyy = cv2.Sobel(g, cv2.CV_32F, 2, 0), cv2.Sobel(g, cv2.CV_32F, 1, 1), cv2.Sobel(g, cv2.CV_32F, 0, 2)
        # 경계 가운데에서는 0이 되는 부드러운 부호라 계단이 생기지 않는다
        side = np.tanh((gx * gx * gxx + 2 * gx * gy * gxy + gy * gy * gyy) / (gx * gx + gy * gy + 1e-6) * 60)[..., None]
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        weight = .42 * np.abs(side) * np.clip(np.hypot(gx, gy) * 6, 0, 1)[..., None]
        img = img * (1 - weight) + np.where(side < 0, cv2.dilate(img, k), cv2.erode(img, k)) * weight
        img = cv2.GaussianBlur(img, (0, 0), .5)
    return img


def enlarge(img, height):
    f = height / img.shape[0]
    img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC).clip(0, 1).astype(np.float32)
    img = crisp(img, .75 * f)
    img[..., :3] = np.minimum(img[..., :3], img[..., 3:4])
    return img


def draw(name):
    big = PUBLIC / 'chars' / f'{name}-wave.webp'
    src = big if big.exists() else PUBLIC / 'img' / f'{name}-cheer-body.webp'
    a = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32) / 255
    a = a.copy()
    a[..., :3] *= a[..., 3:4]
    if name in HAT and src == big:
        part, squeeze = HAT[name]
        h, w = a.shape[:2]
        steps = np.r_[0, np.where(np.arange(h) < h * part, squeeze, 1.0)].cumsum()
        rows = np.interp(np.linspace(0, steps[-2], int(steps[-1])), steps[:-1], np.arange(h)).astype(np.float32)
        a = cv2.remap(a, np.tile(np.arange(w, dtype=np.float32), (len(rows), 1)), np.repeat(rows[:, None], w, 1), cv2.INTER_CUBIC).clip(0, 1)
    a = enlarge(a, 1240)
    # 테두리 톱니를 다듬는다: 색은 바깥으로 조금 번지게 채우고, 모양만 부드럽게 다시 자른다
    alpha = a[..., 3]
    near = cv2.GaussianBlur(a, (0, 0), 2.2)
    solid = np.where(alpha[..., None] > .9, a[..., :3], near[..., :3] / np.maximum(near[..., 3:4], .05))
    cut = np.clip((cv2.GaussianBlur(alpha, (0, 0), 2.4) - .36) / .28, 0, 1)
    a = np.dstack([solid.clip(0, 1) * cut[..., None], cut]).astype(np.float32)
    h, w = a.shape[:2]
    pad = 10
    k = (HEIGHT - 2 * pad) / h
    top, low = w * k * HEAD, w * k * FEET
    W = int(top + 2 * pad)
    dst = np.float32([[pad, pad], [pad + top, pad], [W / 2 + low / 2, HEIGHT - pad], [W / 2 - low / 2, HEIGHT - pad]])
    m = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), dst)
    out = cv2.warpPerspective(a, m, (W, HEIGHT), flags=cv2.INTER_LANCZOS4).clip(0, 1)
    light = np.linspace(1.06, .74, HEIGHT)[:, None, None]      # 머리는 빛 속에, 발은 그늘에
    out[..., :3] = np.minimum(out[..., :3] * light, out[..., 3:4])
    alpha = out[..., 3]
    ys, xs = np.where(alpha > .02)
    out = out[:, max(xs.min() - 6, 0):xs.max() + 7]
    alpha = out[..., 3]
    rgb = np.where(alpha[..., None] > 1e-3, out[..., :3] / np.maximum(alpha[..., None], 1e-3), 0).clip(0, 1)
    folder = PUBLIC / 'img/pop'
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.dstack([rgb, alpha]) * 255 + .5).astype(np.uint8), 'RGBA').save(folder / f'{name}.webp', quality=86, method=6)
    # 번진 그림자는 작게 만들어 늘려 쓴다 (실시간 blur 없이)
    s = 160 / HEIGHT
    soft = cv2.resize(np.pad(alpha, 120), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    soft = cv2.GaussianBlur(soft, (0, 0), 4.5) * .62
    shadow = np.zeros(soft.shape + (4,), np.uint8)
    shadow[..., :3], shadow[..., 3] = (10, 12, 26), (soft * 255).astype(np.uint8)
    Image.fromarray(shadow, 'RGBA').save(folder / f'{name}-s.webp', quality=70, method=6)
    print(name, src.name, out.shape[1::-1], (folder / f'{name}.webp').stat().st_size, (folder / f'{name}-s.webp').stat().st_size)


for who in sys.argv[1:] or CAST:
    draw(who)
