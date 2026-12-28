"""python scripts/level-prices.py   모든 판의 땅값을 실거래 단가에 정비례로 매긴다.

땅값(만 원) = 10 + 0.08 × (그 동네의 ㎡당 단가 - 그 도시에서 가장 싼 동네의 단가)
가장 싼 동네는 1번 칸에 있고 어느 도시나 10만 원이다. 오르는 폭도 전국이 같아 다른 도시의 동네와 견줄 수 있다.
regional-market.py나 seoul-market.py를 돌린 다음에 돌린다. 아직 판이 없는 도시까지 전국 두 표의 값도 함께 고친다.
"""
import csv, io, json
from pathlib import Path

ROOT = Path(__file__).parents[1]
FIRST = 10                                                        # 1번 칸 값(만 원)
RISE = .08                                                        # ㎡당 1만 원 비쌀 때 오르는 값(만 원)
LAND_FACTOR = 6.054                                               # 대지 단가를 아파트 단가로 바꾸는 계수


def prices(rows):
    unit = {k: v['median']*v.get('landFactor', 1) for k, v in rows.items()}
    least = min(unit.values())
    return {k: int(FIRST+RISE*(u-least)+.5) for k, u in unit.items()}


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
        return r[4] == '땅'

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
        print(f'{path.parent.name:10} 합계 {sum(table.values()):4}', ' '.join(f'{k}{p}' for k, p in sorted(table.items(), key=lambda x: x[1])))
    tables()
