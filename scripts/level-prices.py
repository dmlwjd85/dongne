"""python scripts/level-prices.py   모든 판의 땅값을 전국 실거래 단가에 정비례로 매긴다.

땅값(만 원) = ㎡당 단가(만 원) ÷ 10.534, 최소 3만 원
10.534는 2026년 하반기에 전국에서 가장 쌌던 삼척 하장면의 단가다. 자료를 새로 받아도 눈금이 흔들리지 않게 고정한다.
regional-market.py나 seoul-market.py를 돌린 다음에 돌린다. 아직 판이 없는 도시까지 전국 두 표의 값도 함께 고친다.
"""
import csv, io, json
from pathlib import Path

ROOT = Path(__file__).parents[1]
UNIT = 10.534                                                     # 1만 원이 되는 ㎡당 단가(만 원)
LEAST = 3                                                         # 통행료가 0원이 되지 않는 가장 싼 땅
SPOT = 25                                                         # 물가 1배인 도시의 명소 값
LAND_FACTOR = 6.054                                               # 대지 단가를 아파트 단가로 바꾸는 계수


def prices(rows):
    return {k: max(LEAST, int(v['median']*v.get('landFactor', 1)/UNIT+.5)) for k, v in rows.items()}


def inflation(prices):
    """땅값 평균이 21만 원인 도시를 1배로 놓은 물가. 지역팩의 inflation과 같아야 한다."""
    return max(1, int(sum(prices.values())/len(prices)/21*5+.5)/5)


def rewrite(name, change):
    """표에서 바뀐 줄만 다시 쓴다. 줄바꿈과 다른 칸은 그대로 둔다."""
    path = ROOT/'docs'/name
    lines = path.read_text(encoding='utf8').split('\n')
    for i, line in enumerate(lines[1:], 1):
        if line:
            row = next(csv.reader([line]))
            if change(row):
                out = io.StringIO()
                csv.writer(out, lineterminator='').writerow(row)
                lines[i] = out.getvalue()
    path.write_text('\n'.join(lines), encoding='utf8')


def tables():
    plan = {}
    rewrite('전국-칸별-최종안.csv', lambda r: plan.setdefault(r[2], {}).update(
        {r[5]: dict(median=float(r[14]), **({'landFactor': LAND_FACTOR} if '대지' in r[16] else {}))}) if r[4] == '땅' else None)
    plan = {id: prices(rows) for id, rows in plan.items()}

    def cell(r):
        if r[4] == '땅':
            r[7] = str(plan[r[2]][r[5]])
        elif r[4] == '명소':
            r[7] = str(int(SPOT*inflation(plan[r[2]])+.5))
        return r[4] in ('땅', '명소')

    def city(r):
        for i in range(6, 42):
            name = r[i].rsplit(' (', 1)[0]
            if name in plan[r[2]] and r[i].endswith(')'):
                r[i] = f'{name} ({plan[r[2]][name]})'
        return True
    rewrite('전국-칸별-최종안.csv', cell)
    rewrite('전국-36칸-최종안.csv', city)
    print('표', len(plan), '도시')


if __name__ == '__main__':
    for path in sorted((ROOT/'src/packs').glob('*/market.json')):
        rows = json.loads(path.read_text(encoding='utf8'))
        table = prices(rows)
        for k, p in table.items():
            rows[k]['price'] = p
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
        print(f'{path.parent.name:10} 합계 {sum(table.values()):4} 물가 {inflation(table):.1f}배', ' '.join(f'{k}{p}' for k, p in sorted(table.items(), key=lambda x: x[1])))
    tables()
