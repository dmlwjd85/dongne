"""Offline price build. See docs/regional-market.md. Needs shapely 2 and SGIS boundaries."""
import gzip
import json
import statistics
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

import shapely

# Pull each contract month from just one snapshot. No stacking rolling windows.
sources = {
    '2cf44bc47e9afedaffb078c9b3b153f46e4eb9c4': ['202607'],
    'da11052b1bfc85cca5baaa7515cd9ff0f4c7d2d7': ['202608'],
    '84c56f01c456191d5e49e559b3cf02228a1b2a6b': ['202609'],
    '7d3af70214e43bc8d19fe921539ed953017fb92a': ['202610', '202611', '202612'],
}
provinces = dict(zip('44131 44133 44150 44180 44200 44210 44230 44250 44270 44710 44760 44770 44790 44800 44810 44825'.split(),
                     '천안시 천안시 공주시 보령시 아산시 서산시 논산시 계룡시 당진시 금산군 부여군 서천군 청양군 홍성군 예산군 태안군'.split(), strict=True))
# Use the named neighbourhood. Numbered administrative wards with one label
# on the board share a sample. Keep Dongmun 1 and 2 separate.
boards = {
    'gyeongju': (['47130'], '양남면 문무대왕면 감포읍 안강읍 강동면 천북면 외동읍 불국동 월성동 선도동 현곡면 건천읍 황오동 황성동 용강동'),
    'dangjin': (['44270'], '대호지면 정미면 우강면 순성면 면천면 고대면 송산면 석문면 합덕읍 신평면 송악읍 당진3동 당진1동 당진2동'),
    'seosan': (['44210'], '팔봉면 지곡면 대산읍 부석면 인지면 고북면 운산면 해미면 음암면 성연면 동문1동 수석동 석남동 부춘동 동문2동'),
    'suncheon': (['12150'], '주암면 송광면 외서면 낙안면 상사면 별량면 승주읍 월등면 황전면 서면 향동 왕조동 도사동 해룡면 장천동'),
    'pyeongtaek': (['41220'], '현덕면 포승읍 안중읍 청북읍 오성면 팽성읍 서탄면 진위면 고덕면 송북동 서정동 신장동 세교동 비전동 고덕동'),
    'cheonan': (['44131','44133'], '광덕면 풍세면 신방동 목천읍 병천면 북면 직산읍 성거읍 성환읍 백석동 불당동 쌍용동 성정동 신안동 봉명동'),
    'samcheok': (['51230'], '하장면 노곡면 미로면 도계읍 근덕면 원덕읍 조비동 남양동 정라동 원당동 당저동 건지동 마달동 교동 갈천동'),
    'gongju': (['44150'], '탄천면 이인면 계룡면 정안면 우성면 의당면 신풍면 사곡면 유구읍 옥룡동 웅진동 중학동 신관동 금학동 월송동'),
    'boryeong': (['44180'], '주산면 웅천읍 남포면 성주면 미산면 청라면 오천면 청소면 천북면 대천동 죽정동 신흑동 명천동 동대동 궁촌동'),
    'asan': (['44200'], '선장면 송악면 영인면 인주면 음봉면 둔포면 염치읍 신창면 도고면 방축동 온양2동 온양6동 온양1동 배방읍 탕정면'),
    'nonsan': (['44230'], '광석면 상월면 노성면 양촌면 벌곡면 연산면 성동면 채운면 강경읍 은진면 부적면 연무읍 부창동 취암동 내동'),
    'gyeryong': (['44250'], '왕대마을 은동마을 구로실 엄사리 엄사지구 엄사사거리 유동리 소라실 광수마을 배골 동금암 서금암 팥거리 농소리 대실지구'),
    'daejeon': (['30110','30140','30170','30200','30230'], '대청동 용운동 산내동 신탄진동 회덕동 송촌동 구즉동 노은동 온천동 관저동 도마동 둔산동 산성동 문화동 은행동'),
}
aliases = {'은행선화동': '은행동'}
for name in '불당동 쌍용동 성정동 왕조동 신장동 비전동 노은동 온천동 관저동 도마동 둔산동 문화동'.split():
    for n in '123':
        aliases[name[:-1] + n + '동'] = name

# 삼척은 네 행정동이 넓어 신고된 법정동으로 나눈다. 정상동과 정하동은 정라동, 사직동은 남양동 칸이다.
# 보령 시내와 논산 시내도 신고된 법정동으로 나눈다. 아산은 방축동만 따로 떼고 나머지는 행정동 경계를 쓴다.
legal = {'samcheok': {'정상동': '정라동', '정하동': '정라동', '사직동': '남양동'},
         'boryeong': {},
         'asan': {'방축동': '방축동'},
         'nonsan': {**dict.fromkeys('화지동 반월동 관촉동 덕지동 지산동'.split(), '취암동'), **dict.fromkeys('강산동 대교동 등화동'.split(), '부창동')}}
by_ward = {'asan'}

def gyeryong(item, kind):
    """계룡은 법정 단위가 적어 단지로 한 번 더 나눈다. 단지 묶음은 게임 칸을 나누려고 정한 것이고 동네 경계가 아니다."""
    place, name = item['umd'].split()[-1], item['name']
    if kind == 'land':
        return {'왕대리': ['왕대마을', '은동마을'], '두계리': ['구로실'], '농소리': ['농소리']}.get(place, [])
    if place == '금암동':
        return ['광수마을', '배골', '동금암' if '2차' in name or '주공' in name else '서금암']
    if place == '엄사리':
        return ['엄사리' if name in ('성원', '경남무궁화') else '엄사사거리' if name == '삼진' else '엄사지구']
    return {'두계리': ['팥거리'], '농소리': ['대실지구'], '유동리': ['유동리', '소라실']}.get(place, [])

shared = {'gyeryong': '왕대마을 은동마을 유동리 소라실 광수마을 배골'.split()}

cache = Path(sys.argv[2])
cache.mkdir(exist_ok=True, parents=True)
features = json.loads(Path(sys.argv[1]).read_text())['features']
samples = defaultdict(list)

def records(code, kind):
    for rev, months in sources.items():
        path = cache / (rev[:5] + kind + code + '.gz')
        if not path.exists():
            url = f'https://raw.githubusercontent.com/IEBKK/budongsan/{rev}/web/public/data/{kind}/{code}.json'
            raw = urllib.request.urlopen(url, timeout=40).read()
            path.write_bytes(gzip.compress(raw))
        data = json.loads(gzip.decompress(path.read_bytes()))
        assert data['kind'] == kind and data['code'] == code and set(months) <= set(data['months'])
        for item in data['items']:
            if kind == 'land' and item['extra']['jimok'] != '대':
                continue
            for tx in item['deals']:
                if (tx['ym'] in months and tx['area'] > 0 and tx['amount'] > 0
                        and not tx.get('share')):
                    yield item, tx['amount'] / tx['area']

for board, (codes, names) in boards.items():
    for code in codes:
        shapes = {}
        for f in features:
            a = f['properties']
            if a['sgg'] == ('46150' if code == '12150' else code):
                name = a['adm_nm'].split()[-1]
                geometry = shapely.geometry.shape(f['geometry'])
                shapely.prepare(geometry)
                shapes[name] = geometry
        for kind in ('apt','land'):
            for item, unit in records(code,kind):
                if board == 'gyeryong':
                    for name in gyeryong(item, kind):
                        samples[board, name, kind].append(unit)
                    continue
                locality = item["umd"].split()[0]
                # The 2025 boundary cuts through the new Yonggang complex.
                # Keep the reported legal dong, and merge the old Jungbu ward below.
                if board == 'gyeongju' and locality == '용강동':
                    samples[board, locality, kind].append(unit)
                    continue
                if board in legal and locality.endswith('동') and (board not in by_ward or locality in legal[board]):
                    samples[board, legal[board].get(locality, locality), kind].append(unit)
                    continue
                if locality.endswith(("읍","면")) and locality in shapes:
                    samples[board,locality,kind].append(unit)
                    continue
                if item['geo'] != 'exact':
                    continue
                for ward, polygon in shapes.items():
                    if shapely.contains_xy(polygon, item['lng'], item['lat']):
                        if board == 'gyeongju' and ward == '중부동':
                            ward = '황오동'
                        samples[board,aliases.get(ward,ward),kind].append(unit)
                        break
for code, city in provinces.items():
    for _, unit in records(code,'apt'):
        samples['chungnam',city,'apt'].append(unit)
boards['chungnam'] = ([], ' '.join(dict.fromkeys(provinces.values())))

median = statistics.median
# Matched wards give an empirical apartment/lot unit price conversion for
# rural cells without an apartment market. Do not mix raw units across types.
pairs = []
# Freeze the original calibration cohort so adding a board cannot reprice old ones.
for city in ('dangjin','seosan','suncheon','pyeongtaek','daejeon','chungnam'):
    _, names = boards[city]
    for name in names.split():
        apt, lot = (samples[city,name,k] for k in ('apt','land'))
        if min(len(apt), len(lot)) >= 5:
            pairs.append(median(apt)/median(lot))
factor = round(median(pairs), 3)
print('Matched districts',len(pairs),'factor',factor)
for city, (_, names) in boards.items():
    rows = {}
    for name in names.split():
        apt, lot = (samples[city,name,k] for k in ('apt','land'))
        fallback = len(apt) < 3
        values = lot if fallback else apt
        if not values:
            raise ValueError(f'No comparable trades in {city} {name}')
        unit = round(median(values),2)
        rows[name] = dict(sales=len(values), median=unit, **({'landFactor':factor} if fallback else {}),
                          **({'shared':True} if name in shared.get(city, ()) else {}))
    values = {k:round(v['median'] * v.get('landFactor',1) * 100) for k,v in rows.items()}
    total = sum(values.values())
    budget = 338 if city=='chungnam' else 302 if city=="dangjin" else 333
    prices = {name: value*budget//total for name,value in values.items()}
    left = budget - sum(prices.values())
    for name in sorted(prices, key=lambda k: values[k]*budget%total, reverse=True)[:left]:
        prices[name] += 1
    # At 2 units a 20% toll rounds to zero. Preserve the map budget.
    for name in prices:
        while prices[name] < 3:
            donor = max(prices, key=lambda n: prices[n]*total - values[n]*budget if prices[n]>3 else -10**15)
            prices[donor] -= 1
            prices[name] += 1
    for name, p in prices.items():
        rows[name]['price'] = p
    print(city,' '.join(f'{k}{v}'+('*' if 'landFactor' in rows[k] else '') for k,v in prices.items()))
    Path('src/packs', city, 'market.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n')
