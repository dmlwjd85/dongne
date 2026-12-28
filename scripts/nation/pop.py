"""읍면동 주민등록 인구(행정안전부 주민등록 인구통계 2026년 7월, spica07/dot-density-map이 경계와 함께 정리)를 판의 권역에 나눠 담는다.
   python -I pop.py <자료 폴더>  → pop.pkl [(시군구 코드, 이름, 인구, 도형 wkb)]"""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import sys,re,json,glob,pickle
import numpy as np, shapely as s
src=sys.argv[1]; out=[]
for f in sorted(glob.glob(src+'/assets/js/dong/*.js')):
    t=open(f,encoding='utf8').read(); d=json.loads(t[t.index('= [')+2:].rstrip().rstrip(';'))
    for r in d:
        P=[]
        for ring in r['rings']:
            a=np.array(ring,float).reshape(-1,2).cumsum(0)/1e5
            if len(a)>3: P.append(s.Polygon(a).buffer(0))
        g=s.union_all(P) if P else None
        if g is not None and not g.is_empty: out.append((r['sgg'],r['name'],int(r['pop']),s.to_wkb(g)))
pickle.dump(out,open(WORK_+'pop.pkl','wb'))
print(len(out),sum(o[2] for o in out)); print([(o[1],o[2],[round(v,3) for v in s.from_wkb(o[3]).centroid.coords[0]]) for o in out if o[0]=='44270'])
