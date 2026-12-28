import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import json,sys,collections,numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(_P(__file__).resolve().parent))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from lands import *
import importlib.util
src=open(WORK_+'coords.py').read().split('need={}')[0]; exec(src)
jobs=[(k,s) for c in CODES for s in CODES[c] for k in ('apt','land')]
with ThreadPoolExecutor(12) as ex: list(ex.map(lambda j:get(*j),jobs))
G={}
for c in CODES:
    P=collections.defaultdict(list)
    for s in CODES[c]:
        for k in ('apt','land'):
            for it in get(k,s):
                if it.get('lng'): P[it['umd']].append((it['lng'],it['lat']))
    q={}
    for u,v in P.items():
        a=np.median(np.array(v),0); q[u]=[round(float(a[0]),4),round(float(a[1]),4),len(v)]
    G[c]=q
json.dump(G,open(WORK_+'gaz.json','w'),ensure_ascii=False)
print({c:len(v) for c,v in G.items()})
