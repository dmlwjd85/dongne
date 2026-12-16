"""Build Seoul's offline price table from the public trade snapshot in img/sl/source.txt.

python scripts/seoul-market.py pipeline.db > src/packs/seoul/market.json
Only the 15 named districts set prices. Board illustrations also cover neighbouring wards.
"""
import json
import sqlite3
import statistics
import sys
from pathlib import Path

districts = {
    '11110': '종로구', '11140': '중구', '11170': '용산구', '11200': '성동구',
    '11290': '성북구', '11350': '노원구', '11380': '은평구', '11410': '서대문구',
    '11440': '마포구', '11500': '강서구', '11530': '구로구', '11560': '영등포구',
    '11650': '서초구', '11680': '강남구', '11710': '송파구',
}
slots = [1, 3, 4, 6, 8, 11, 16, 17, 20, 21, 24, 26, 29, 31, 34]
budget = 333  # original total, in units of 10,000 won

db = sqlite3.connect(Path(sys.argv[1]).resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
db.execute('PRAGMA trusted_schema=OFF')
samples = {name: [] for name in districts.values()}
for code, price, area in db.execute("""
    SELECT sgg_cd, price, area FROM trades
    WHERE canceled = 0 AND area > 0 AND price > 0
      AND deal_ym BETWEEN '202511' AND '202610'
"""):
    if code in districts:
        samples[districts[code]].append(price / area)
db.close()

median = {k: round(statistics.median(values)) for k, values in samples.items()}
ordered = sorted(median, key=median.get)
total = sum(median.values())
# Largest remainders keep the sum exact after rounding to playable units.
prices = {k: budget * median[k] // total for k in ordered}
for k in sorted(ordered, key=lambda k: budget * median[k] % total, reverse=True)[:budget - sum(prices.values())]:
    prices[k] += 1
result = {k: dict(tile=i, sales=len(samples[k]), median=median[k], price=prices[k])
          for i, k in zip(slots, ordered, strict=True)}
print(json.dumps(result, ensure_ascii=False, indent=2))
