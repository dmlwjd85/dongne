"""python scripts/level-prices.py [--check]   모든 판의 땅값에 도시별 시세 높낮이를 입힌다.

칸 사이의 비율은 그 도시의 실거래 단가(market.json의 median)를 그대로 따르고,
판의 땅값 합계는 국민평형 시세(src/living/estate.json의 home)가 처음 만든 당진 판의 몇 배인지로 정한다.
실제 차이는 열 배가 넘어 제곱근으로 줄인다. 당진 판의 값은 그대로다.
city-level.py나 regional-market.py, seoul-market.py를 돌린 다음에 돌린다. 여러 번 돌려도 결과가 같다.
"""
import csv, io, json, sys
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).parents[1]
BASE = {'dangjin': 302, 'chungnam': 338}                          # 일반 땅 수가 다른 판의 기준 합계
LEAST = 3                                                         # 통행료가 0원이 되지 않는 가장 싼 땅
estate = json.loads((ROOT/'src/living/estate.json').read_text(encoding='utf8'))


def level(id):
    return sqrt(estate[id]['home']/estate['dangjin']['home'])


def share(rows, budget):
    """합계를 단가 비율로 나눈다. 나머지는 소수점이 큰 칸부터, 너무 싼 칸은 올린 폭이 큰 칸에서 채운다."""
    values = {k: round(v['median']*v.get('landFactor', 1)*100) for k, v in rows.items()}
    total = sum(values.values())
    prices = {k: v*budget//total for k, v in values.items()}
    for k in sorted(prices, key=lambda k: values[k]*budget % total, reverse=True)[:budget-sum(prices.values())]:
        prices[k] += 1
    for k in prices:
        while prices[k] < LEAST:
            donor = max(prices, key=lambda n: prices[n]*total-values[n]*budget if prices[n] > LEAST else -10**15)
            prices[donor] -= 1
            prices[k] += 1
    return prices


def tables(prices):
    """아직 판이 없는 도시까지 전국 두 표의 값을 같은 눈금으로 맞춘다. 줄바꿈과 다른 칸은 그대로 둔다."""
    def rewrite(name, change):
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

    plan = {}
    rewrite('전국-칸별-최종안.csv', lambda r: plan.setdefault(r[2], {}).update(
        {r[5]: dict(median=float(r[14]), **({'landFactor': 6.054} if '대지' in r[16] else {}))}) if r[4] == '땅' else None)
    for id, rows in plan.items():
        plan[id] = prices.get(id) or share(rows, round(333*level(id)))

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
    check, table = '--check' in sys.argv, {}
    for path in sorted((ROOT/'src/packs').glob('*/market.json')):
        id, rows = path.parent.name, json.loads(path.read_text(encoding='utf8'))
        base = BASE.get(id, 333)
        budget = base if check else round(base*level(id))
        prices = share(rows, budget)
        old = {k: v['price'] for k, v in rows.items()}
        if check:
            print(id, 'same' if prices == old else {k: (old[k], prices[k]) for k in old if old[k] != prices[k]})
            continue
        for k, p in prices.items():
            rows[k]['price'] = p
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
        table[id] = prices
        print(f"{id:10} 시세 {estate[id]['home']/10000:.2f}억 x{level(id):.2f} 합계 {budget} 가장 싼 땅 {min(prices.values())} 비싼 땅 {max(prices.values())} 최저가 {sum(p == LEAST for p in prices.values())}칸")
    if not check:
        tables(table)
