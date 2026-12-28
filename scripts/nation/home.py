"""첫 화면의 '게임판 보기'에 쓰는, 칸 그림까지 올린 판. home.py [도시 …]   칸 자리는 tiles.json"""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import sys, os, json
import numpy as np, cv2
from PIL import Image
R=ROOT_+''; I=R+'public/img/'
O=json.load(open(R+'scripts/diorama/nation/old.json')); G=json.load(open(R+'scripts/nation/tiles.json'))
S=1280; K=S/2048
def read(p):
    a=np.array(Image.open(p).convert('RGBA'),np.float32)/255; a[...,:3]*=a[...,3:]; return a
cache={}
def art(p,w,h):
    k=(p,w,h)
    if k not in cache:
        a=cv2.resize(read(p),(w,h),interpolation=cv2.INTER_AREA)
        if '/land' not in p and '/chance' not in p and '/tax' not in p: return a
        cache[k]=a
    return cache[k]
def make(c):
    if c in O:
        d=O[c]; code=d['code']; kinds={**{int(i):('spot',n) for i,n in d['names'].items()},**{i:('chance','') for i in d['chance']},**{i:('tax','') for i in d['tax']}}
    else:
        code=c; T=json.load(open(R+f'src/packs/{c}/city.json'))['tiles']; kinds={i:(t['kind'],t.get('name','')) for i,t in enumerate(T) if t['kind'] in ('spot','chance','tax')}
    M=json.load(open(R+f'src/packs/{c}/models.json')); out=cv2.resize(read(I+f'{code}/base.webp'),(S,S),interpolation=cv2.INTER_AREA); L=[]
    for i,f in ((0,0),(9,9),(18,17),(27,26)):
        x,y,w,h=G['corners'][G['like'].get(c,'nation')][str(i)]; L.append((y+100,I+f'{code}/t/corner-{f}.webp',x,y,w,h))
    for i,(x,y) in enumerate(G['tiles']):
        if i in (0,9,18,27): continue
        w=148 if 9<i<18 else 157; k,n=kinds.get(i,('land',''))
        p=f'city/{c}/{M[n]}-2' if k=='spot' else f'city/{k}' if k in('chance','tax') else (f'city/busan/home-{1+i%3}' if c=='busan' and os.path.exists(I+f'city/busan/home-{1+i%3}.webp') else f'city/land-{"north-" if 9<i<18 else ""}{1+i%3}')
        L.append((y,I+p+'.webp',x-w/2,y-w*.73,w,w*16/13))
    for _,p,x,y,w,h in sorted(L,key=lambda q:q[0]):
        a=art(p,round(w*K),round(h*K)); x,y=round(x*K),round(y*K); v=out[y:y+a.shape[0],x:x+a.shape[1]]; a=a[:v.shape[0],:v.shape[1]]; v[:]=v*(1-a[...,3:4])+a
    q=out.copy(); q[...,:3]/=np.maximum(q[...,3:],1e-4); Image.fromarray((np.clip(q,0,1)*255+.5).astype(np.uint8)).save(I+f'{code}/home.webp',quality=80,method=4)
if __name__=='__main__':
    ids=sys.argv[1:] or sorted(d for d in os.listdir(R+'src/packs') if os.path.exists(R+f'src/packs/{d}/models.json'))
    for c in ids: make(c)
    print(len(ids),'곳')
