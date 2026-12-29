"""게임에 넣은 그림 검사.

python check.py [도시 ...]      도시를 적으면 그 도시만, 비우면 모두

- 외곽선: 도트 하나가 화소 두 개라 투명도는 2×2 칸마다 한 값이어야 한다. 아니면 섞어서 줄였거나 옛 그림이다. 속은 매끄러워도 된다.
- 크기: 칸 그림은 624×768이다.
- 잘림: 색이 그림 가장자리에 닿으면 지붕이나 깃발이 잘린 것이다. 귀퉁이는 위쪽 여백이 좁아 자주 걸린다.
"""
import json, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT/'public/img'


def read(p):
    return np.array(Image.open(p).convert('RGBA')).astype(np.int16)


def dotted(a):
    h, w = a.shape[0]//2, a.shape[1]//2
    b = a[:h*2, :w*2, 3].reshape(h, 2, w, 2).transpose(0, 2, 1, 3).reshape(h, w, 4)
    edge = (b.max(-1) > 8) & (cv2.erode((a[:h*2, :w*2, 3] > 8).astype(np.uint8), np.ones((5, 5), np.uint8))[::2, ::2] == 0)
    return float((np.ptp(b, -1) <= 2)[edge].mean()) if edge.any() else 1.


def cut(a):
    on = a[..., 3] > 40
    sides = dict(위=on[:2].any(0), 왼쪽=on[:, :2].any(1), 오른쪽=on[:, -2:].any(1))
    return {k: int(v.sum()) for k, v in sides.items() if v.sum() > 3}


def main():
    code = {c: d['code'] for c, d in json.loads((ROOT/'scripts/diorama/nation/old.json').read_text()).items()}
    cities = sys.argv[1:] or sorted(p.name for p in (IMG/'city').iterdir() if p.is_dir())
    seen, bad = 0, []
    for city in cities:
        tiles = sorted((IMG/'city'/city).glob('*.webp'))
        corners = sorted((IMG/code.get(city, city)/'t').glob('corner-*.webp'))
        if not tiles or len(corners) < 5:
            bad.append(f'{city}: 그림이 모자람 (칸 {len(tiles)}, 귀퉁이 {len(corners)})')
        for p in tiles+corners:
            a = read(p)
            seen += 1
            if dotted(a) < .98:
                bad.append(f'{p.relative_to(IMG)}: 외곽선이 도트가 아님')
            if p.parent.name == city and a.shape[:2] != (768, 624):
                bad.append(f'{p.relative_to(IMG)}: 크기 {a.shape[1]}×{a.shape[0]}')
            if not p.stem.endswith('--1') and (e := cut(a)):
                bad.append(f'{p.relative_to(IMG)}: 잘림 {e}')
    print(f'도시 {len(cities)}곳, 그림 {seen}장, 고칠 곳 {len(bad)}')
    print('\n'.join(bad))
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
