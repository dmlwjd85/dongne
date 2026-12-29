"""python amb.py [도시 …] : 가운데 지도 위의 작은 움직임을 src/living/<도시>/map.json에 적는다. 지도를 새로 그릴 때마다 돌린다.

바다와 큰 호수에는 오가는 배와 튀어 오르는 물고기를, 명소에는 물결(물가 칸)이나 반짝임을 둔다.
물 자리는 그려 둔 지도(base.webp)의 색에서, 물가 칸인지는 구울 때 남긴 <칸>.life.json의 sea에서 읽는다.
"""
import json, os, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R/'scripts/diorama'))
import nation
BAKE = Path(os.environ.get('NATION', '/tmp/nation'))/'bake'
O, T = json.loads((R/'scripts/diorama/nation/old.json').read_text()), nation.table()
QUAD = np.array([[637, 319.4], [1724.8, 527.6], [1520.6, 1642.2], [346.4, 1387.6]])


def wet(c, k):
    p = BAKE/c/f'{c}{k}.life.json'
    return p.exists() and bool(json.loads(p.read_text()).get('sea'))


def boats(img, busy):
    """물 위에서 배가 오갈 가장 넓은 길 셋까지. busy는 집이 선 자리."""
    b, g, r = [img[..., k].astype(int) for k in (2, 1, 0)]
    sea = ((b > r+45) & (b > g+8) & (b > 105)).astype(np.uint8)
    box, mid = np.zeros_like(sea), QUAD.mean(0)
    cv2.fillPoly(box, [np.round(mid+(QUAD-mid)*.93).astype(np.int32)], 1)
    sea = cv2.morphologyEx(cv2.morphologyEx(sea*box, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((21, 21), np.uint8))
    for x, y in busy:
        cv2.circle(sea, (int(x), int(y)), 58, 0, -1)
    out = []
    for _ in range(3):
        d = cv2.distanceTransform(sea, cv2.DIST_L2, 5)
        y, x = np.unravel_index(int(d.argmax()), d.shape)
        if d[y, x] < 38:
            break
        best = None
        for a in np.linspace(-.45, .75, 9):
            c, s, e = np.cos(a), np.sin(a), [0, 0]
            for k, sg in enumerate((-1, 1)):
                while e[k] < 130:
                    X, Y = int(x+sg*c*(e[k]+8)), int(y+sg*s*(e[k]+8))
                    if not (0 <= X < 2048 and 0 <= Y < 2048) or d[Y, X] < 24:
                        break
                    e[k] += 8
            if best is None or sum(e) > sum(best[1]):
                best = (c, s), e
        (c, s), e = best
        if sum(e) < 90:
            break
        A, B = [round(float(x-c*e[0])), round(float(y-s*e[0]))], [round(float(x+c*e[1])), round(float(y+s*e[1]))]
        if len(out) % 2:
            A, B = B, A
        out.append(dict(t='boat', a=A, b=B, fish=[round(float(x+14)), round(float(y+30))], always=True))
        cv2.line(sea, tuple(A), tuple(B), 0, 90)
    return out


for c in sys.argv[1:] or [*O, *T]:
    code = O[c]['code'] if c in O else c
    p = R/f'src/living/{code}/map.json'
    d = json.loads(p.read_text())
    g = d['regions']
    B = boats(np.array(Image.open(R/f'public/img/{code}/base.webp').convert('RGB')), [r['c'] for r in g.values()])
    for r in g.values():
        r.pop('amb', None)
    for k, b in zip(('9', '27', '18'), B):
        g[k]['amb'] = b
    for k, r in g.items():
        if 'img' in r:
            r['amb'] = dict(t='ripple' if wet(c, k) else 'glow')
    p.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':'))+'\n')
    print(c, len(B), end=' ', flush=True)
print()
