"""도시의 땅 열다섯 곳을 행정동 경계와 잇는다. 남은 행정동은 가장 가까운 칸에 붙인다."""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import csv, json, pickle, re, collections, sys
import numpy as np, shapely
from shapely.geometry import shape
CODES=json.load(open(WORK_+'codes0.json')); CODES['gwangju']=['29110','29140','29155','29170','29200']
ROWS=collections.OrderedDict()
for r in list(csv.reader(open(ROOT_+'docs/전국-칸별-최종안.csv',encoding='utf8')))[1:]: ROWS.setdefault(r[2],[]).append(r)
LAND=[1,3,4,6,8,11,16,17,20,21,24,26,29,31,34]; SPOT=[5,7,10,12,13,14,19,22,25,28,32,35]
def wards(city):
    out={}
    for s in CODES[city]:
        for nm,g in pickle.load(open(WORK_+f'sgg/{s}.pkl','rb')):
            k=nm.split()[-1]; k=k if k not in out else k+'·'+nm.split()[-2]
            out[k]=(nm,shape(g).buffer(0))
    return out
norm=lambda s: re.sub(r'제?\d+(\.\d+)?동$','동',re.sub(r'[·,.]','',s))
def lands(city):
    L=[r for r in ROWS[city] if r[4]=='땅']; W=wards(city); own={}; miss=[]
    ks=list(W)
    for r in L:
        n=r[5].split('(')[0].strip(); alt=re.search(r'묶은 동네: ?(.*)',r[8]); alt=re.split(r'[·,]\s*',alt.group(1)) if alt else []
        hit=[k for k in ks if k==n or k in alt or k.split('·')[0]==n]
        if not hit: hit=[k for k in ks if norm(k.split('·')[0])==norm(n)]
        if not hit: hit=[k for k in ks if W[k][0].split()[-2]==n]                       # 구·군 이름
        if not hit: hit=[k for k in ks if any(norm(k.split('·')[0])==norm(a) for a in alt)]
        if not hit and n.endswith('동'): hit=[k for k in ks if n[:-1] in k and len(n)>2 or k[:-1].rstrip('0123456789') in n and len(k)>2][:2]
        for k in hit: own.setdefault(k,r[5])
        if not hit: miss.append(n)
    return L,W,own,miss
if __name__=='__main__':
    for c in CODES:
        L,W,own,miss=lands(c)
        have=set(own.values()); lost=[r[5] for r in L if r[5] not in have]
        if lost: print(c,len(W),'없음',lost)
