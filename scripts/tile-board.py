"""큰 판 그림을 조각 그림으로 나눈다 (2026-12-12, 휴대폰 확대 버벅임).

휴대폰은 확대가 시작될 때 판 그림(2048×2048)·거실 그림·흑백 층을 더 큰 크기로 '다시 풀어(decode)' 그리느라
한 번에 0.1~0.3초씩 멈췄다. 조각으로 나눠 두면 화면에 보이는 조각 몇 개만 풀면 된다.
조각끼리 2px씩 겹쳐 확대해도 이음매가 안 보이게 한다. 나누는 칸 수·겹침은 app.js의 TILESETS와 같아야 한다.

실행: python3 scripts/tile-board.py   (scripts/bake-board.mjs로 계절 그림을 만든 뒤)
"""
import os
from PIL import Image

OV = 2

def cut(src, out_prefix, cols, rows, q):
    im = Image.open(src)
    W, H = im.size
    tw, th = W // cols, H // rows
    for r in range(rows):
        for c in range(cols):
            x0, y0 = max(0, c * tw - OV), max(0, r * th - OV)
            x1, y1 = min(W, (c + 1) * tw + OV), min(H, (r + 1) * th + OV)
            im.crop((x0, y0, x1, y1)).save(f'{out_prefix}-{r}{c}.webp', 'WEBP', quality=q, method=6)

for d in ['public/img', 'public/img/cn']:
    os.makedirs(f'{d}/tiles', exist_ok=True)
    cut(f'{d}/base.webp', f'{d}/tiles/base', 4, 4, 88)
    for s in ['spring', 'summer', 'autumn', 'winter']:
        f = f'{d}/base-{s}.webp'
        if os.path.exists(f):
            cut(f, f'{d}/tiles/base-{s}', 4, 4, 88)
            os.remove(f)  # 통째 그림은 더 쓰지 않는다
    f = f'{d}/base-gray.webp'
    if os.path.exists(f):
        cut(f, f'{d}/tiles/gray', 4, 4, 90)
        os.remove(f)
os.makedirs('public/img/tiles', exist_ok=True)
cut('public/img/room.webp', 'public/img/tiles/room', 4, 2, 86)
os.remove('public/img/room.webp')
