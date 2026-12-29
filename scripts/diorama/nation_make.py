"""python nation_make.py <구운 폴더> <geo.json> [도시 ...]   다 구운 도시를 골라 게임에 넣을 그림을 만든다.

단계 그림과 흑백 인쇄면, 귀퉁이와 구덩이, 여행지 대표 그림, 가운데 지도, 꾸며 놓은 판까지 한 번에 쓴다.
여러 개를 동시에 켜면 남은 도시를 나누어 만든다. 끝난 도시는 <구운 폴더>/.made에 남는다.
"""
import sys, os, json, time, traceback, zlib
from pathlib import Path
import numpy as np
import press, dots, nation, nation_map
from atlas import SPOT_IDS

SOURCE = """동네방네 {name}편 지도

땅 모양 · 통계청 SGIS 행정동 경계, vuski/admdongkor 가공(CC BY 4.0)
높낮이와 물길 · AWS Terrain Tiles(Mapzen) 공개 표고에서 셈함
집의 종류와 수 · 행정안전부 주민등록 인구통계 2026년 7월 읍면동 인구를 권역마다 모음
등고선 · {gap}m 간격을 기본으로, 낮은 곳은 사이 선을 더 넣음({cuts}m)
게임용으로 {name}의 행정구역을 권역으로 묶어 경계선을 단순화했습니다.
칸이 몰린 곳을 넓히고 빈 곳을 줄인 그림 지도라 실제 거리와 다릅니다. 명소의 자리는 읍면동이나 마을을 기준으로 놓았습니다.
높이는 층이 보이도록 키웠습니다. 집, 나무, 길, 배의 수와 자리는 각색했습니다.
"""


def ready(src, c, T):
    return all((src/c/f'{c}{i}-3.dot.png').exists() and (src/c/f'{c}{i}.json').exists() for i in SPOT_IDS) and all((src/f'corners/{c}_{n}-2.panel.npz').exists() for n in (0, 9, 17, 26, 'pit'))


def city(src, c, geo, name):
    g = json.loads(Path(geo).read_text())
    press.GEO = {c: g['gyeongju']}
    img = press.IMG
    T = nation.table()[c]
    new = lambda out, src_: not out.exists() or out.stat().st_mtime < src_.stat().st_mtime
    for n, i in enumerate(SPOT_IDS):
        key = f'{c}{i}'
        if not new(img/f'city/{c}/{key}--1.webp', src/c/f'{key}-bare.panel.npz'):
            continue
        for t in range(4):
            press.put(src/c/f'{key}-{t}.dot.png', img/f'city/{c}/{key}-{t}.webp')
        e = T['spots'][i][0]
        sea = any(w in e for w in ('shore', 'harbor', 'seacliff', 'port(', 'bridge', 'lake', 'damsite', 'shipyard', "cablecar('sea", 'cliffhouse', 'wetland', 'sea=True'))
        press.put(press.face(press.panel(src/c/f'{key}-bare.panel.npz'), sea, 100+n), img/f'city/{c}/{key}--1.webp')
    for f, i in ((0, 0), (9, 9), (17, 18), (26, 27)):
        if new(img/f'{c}/t/corner-{f}.webp', src/f'corners/{c}_{f}-2.panel.npz'):
            press.put(press.corner(press.panel(src/f'corners/{c}_{f}-2.panel.npz'), c, i), img/f'{c}/t/corner-{f}.webp')
    if new(img/f'{c}/t/corner-9-pit.webp', src/f'corners/{c}_pit-2.panel.npz'):
        press.put(press.corner(press.panel(src/f'corners/{c}_pit-2.panel.npz'), c, 9), img/f'{c}/t/corner-9-pit.webp')
    best = dots.load(src/c/f'{c}35-3.dot.png').astype(np.float32)/255
    press.put(press.half(press.trim(best)), img/f'destinations/{c}.webp')
    m = nation_map.main(c, src)
    (img/c/'source.txt').write_text(SOURCE.format(name=name, gap=m.gap, cuts=', '.join(str(round(v)) for v in m.cuts[:m.top])))


if __name__ == '__main__':
    a = [v for v in sys.argv[1:] if not v.startswith('--')]
    src, geo, only = Path(a[0]), a[1], a[2:]
    names = json.loads((nation_map.WORK/'names.json').read_text())
    made = src/'.made'
    made.mkdir(exist_ok=True)
    while True:
        T = nation.table()
        did = False
        for c in (only or T):
            tag = made/c
            if tag.exists() or not ready(src, c, T):
                continue
            try:
                os.close(os.open(tag, os.O_CREAT | os.O_EXCL))
            except FileExistsError:
                continue
            t = time.time()
            try:
                city(src, c, geo, names[c])
                (src/'.made'/f'{c}.ok').write_text('ok')
                print(c, round(time.time()-t, 1), '초', flush=True)
            except Exception:
                print('FAIL', c, flush=True)
                traceback.print_exc()
            did = True
            break
        if not did:
            if '--once' in sys.argv or (src/'.stop').exists():
                break
            time.sleep(4)
