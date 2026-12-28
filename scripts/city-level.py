"""python scripts/city-level.py <수집본 폴더>   전국 도시별 아파트 실거래 시세를 뽑아 src/living/estate.json에 쓴다.

수집본은 docs/regional-market.md의 네 시점이고 <폴더>/<커밋>/web/public/data/apt/<시군구>.json 자리에 푼다.
도시 이름은 src/living/places.ts에서 읽는다. 도시를 더하면 다시 돌린다.
unit: 전용면적 1㎡당 값의 중앙값(만 원). home: 전용 80~86㎡(국민평형) 집 한 채 값의 중앙값(만 원).
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).parents[1]
SOURCES = {
    '2cf44bc47e9afedaffb078c9b3b153f46e4eb9c4': ['202607'],
    'da11052b1bfc85cca5baaa7515cd9ff0f4c7d2d7': ['202608'],
    '84c56f01c456191d5e49e559b3cf02228a1b2a6b': ['202609'],
    '7d3af70214e43bc8d19fe921539ed953017fb92a': ['202610', '202611', '202612'],
}
WIDE = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천',
        '대전광역시': '대전', '울산광역시': '울산', '세종특별자치시': '세종'}
GWANGJU = {'동구', '서구', '남구', '북구', '광산구'}
src = (ROOT/'src/living/places.ts').read_text(encoding='utf8')
city = {name: id for id, name in re.findall(r"\['(\w+)', '([^']+)', [\d.]+, [\d.]+, [\d_]+, '", src)}
unit, home, seen = defaultdict(list), defaultdict(list), set()


def places(full):
    """시군구 이름 → 시세를 더할 도시들. 충남은 도 전체다."""
    sido, _, sgg = full.partition(' ')
    if sido in WIDE:
        return [city[WIDE[sido]]]
    name = '광주' if sgg in GWANGJU else re.match(r'.+?[시군]', sgg)[0].removesuffix('시')
    if name == '광주' and sido.startswith('경기'):
        name = '광주(경기)'
    return [city[n] for n in ([name] if name in city else [])+(['충남'] if sido == '충청남도' else [])]


total = 0
for rev, months in SOURCES.items():
    for path in sorted((Path(sys.argv[1])/rev/'web/public/data/apt').glob('*.json')):
        data = json.loads(path.read_text(encoding='utf8'))
        ids = places(data['name'])
        assert set(months) <= set(data['months'])
        for item in data['items']:
            for tx in item['deals']:
                if tx['ym'] not in months or tx['area'] <= 0 or tx['amount'] <= 0 or tx.get('share'):
                    continue
                total += 1
                for id in ids+['korea']:
                    unit[id].append(tx['amount']/tx['area'])
                    if 80 <= tx['area'] <= 86:
                        home[id].append(tx['amount'])
missing = set(city.values())-set(unit)
assert not missing, missing
rows = {}
for id in [*city.values(), 'korea']:
    u = median(unit[id])
    few = len(home[id]) < 5
    rows[id] = dict(unit=round(u), home=round(u*84 if few else median(home[id]), -2 if u > 60 else -1), sales=len(unit[id]))
    rows[id]['home'] = int(rows[id]['home'])
rank = sorted((i for i in rows if i not in ('korea', 'chungnam')), key=lambda i: -rows[i]['home'])
print(total, 'korea', rows['korea'], 'cities', len(rank))
for i in rank:
    print(i, rows[i], len(home[i]))
(ROOT/'src/living/estate.json').write_text('{\n'+',\n'.join(f'  "{k}": {json.dumps(v)}' for k, v in rows.items())+'\n}\n', encoding='utf8')
