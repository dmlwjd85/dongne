import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import json,gzip,urllib.request,collections,sys,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(_P(__file__).resolve().parent)); from lands import *
REV='7d3af70214e43bc8d19fe921539ed953017fb92a'; C=WORK_+'cache/'; os.makedirs(C,exist_ok=True)
def get(kind,code):
    p=C+f'{kind}{code}.gz'
    if not os.path.exists(p):
        for t in range(3):
            try:
                raw=urllib.request.urlopen(f'https://raw.githubusercontent.com/IEBKK/budongsan/{REV}/web/public/data/{kind}/{code}.json',timeout=60).read(); open(p,'wb').write(gzip.compress(raw)); break
            except Exception as e: err=e
        else: print('못 받음',kind,code,err); return []
    return json.loads(gzip.decompress(open(p,'rb').read()))['items']
need={}
for c in CODES:
    L,W,own,miss=lands(c); have=set(own.values()); lost=[r[5] for r in L if r[5] not in have]
    if lost: need[c]=lost
jobs=[(k,s) for c in need for s in CODES[c] for k in ('apt','land')]
with ThreadPoolExecutor(8) as ex: list(ex.map(lambda j:get(*j),jobs))
out={}
for c,ls in need.items():
    P=collections.defaultdict(list)
    for s in CODES[c]:
        for k in ('apt','land'):
            for it in get(k,s):
                if it.get('lng'): P[it['umd']].append((it['lng'],it['lat'])); [P[t].append((it['lng'],it['lat'])) for t in it['umd'].split() if t!=it['umd']]
    for n in ls:
        t=n.split()[-1]
        q=P.get(n) or P.get(t)
        if q: a=np.median(np.array(q),0); out.setdefault(c,{})[n]=[round(float(a[0]),4),round(float(a[1]),4)]
        else: print('좌표 없음',c,n,'|',[r[8][:40] for r in ROWS[c] if r[5]==n][0])
json.dump(out,open(WORK_+'coords.json','w'),ensure_ascii=False)
