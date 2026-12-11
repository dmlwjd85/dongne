"""충남편 판 그림 조각 만들기. 그림은 제미나이 판 그림만 쓰고, 여기서는 자르기·투명·배치값 계산만 한다.
당진편 build_art2.py / build_stages.py / build_corners.py / slots.py 를 한 파일로 묶은 것.
쓰는 법: python3 build_cn.py <제미나이 그림 폴더> <게임 geo.js> <결과 폴더>"""
import numpy as np, cv2, json, re, os, sys, math, itertools
SRC,GEO,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
os.makedirs(OUT+'/t',exist_ok=True)
G=json.loads(re.search(r'window.GEO=(\{.*?\});',open(GEO).read()).group(1))
KIND=json.load(open(os.path.join(os.path.dirname(__file__),'kinds-cn.json')))
rd=lambda n: cv2.imread(f'{SRC}/{n}',cv2.IMREAD_UNCHANGED)[:,:,:3].astype(np.float32)
A=rd('cn-board-1.png'); B=rd('cn-board-clean.png'); H,W=B.shape[:2]
def wr(name,rgba,q=92): cv2.imwrite(f'{OUT}/{name}.webp',np.clip(rgba,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
# 제미나이 별 표시(오른쪽 아래)는 판 바깥 바닥이라 아래에서 함께 지워진다.
# ---- 판 바깥 바닥 지우기
g=A.astype(np.uint8); ff=np.zeros((H+2,W+2),np.uint8); lo=(9,9,9)
for p in [(0,0),(W-1,0),(0,H-1),(W-1,H-1),(W//2,0),(W//2,H-1),(0,H//2),(W-1,H//2)]:
    cv2.floodFill(g.copy(),ff,p,(0,0,0),lo,lo,cv2.FLOODFILL_MASK_ONLY|(255<<8)|8)
board=(ff[1:-1,1:-1]==0).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(board); board=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
board=cv2.morphologyEx(board,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
cnt,_=cv2.findContours(board,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); hull=cv2.convexHull(max(cnt,key=cv2.contourArea))
bm=np.zeros((H,W),np.float32); cv2.fillPoly(bm,[hull],1.0); bm=cv2.erode(bm,np.ones((3,3),np.uint8)); bm=cv2.GaussianBlur(bm,(5,5),1.0)
print('board poly',cv2.approxPolyDP(hull,6,True).reshape(-1,2).tolist())
def outline(q,extra):
    q=np.array(q,np.float32); c=q.mean(0); big=(q-c)*1.30+c
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[big.astype(np.int32)],1)
    if extra is not None: m=np.maximum(m,cv2.dilate(extra,np.ones((9,9),np.uint8)))
    hl=cv2.convexHull(cv2.findNonZero(m)); o=np.zeros((H,W),np.float32); cv2.fillPoly(o,[hl],1.0)
    return cv2.GaussianBlur(o,(5,5),1.2)
def hardmask(X,q,up,shrink=0.80,own=False):
    d=np.abs(X-B).max(2)
    qq=np.array(q,np.float32); c=qq.mean(0); big=(qq-c)*0.97+c
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[big.astype(np.int32)],1)
    mu=np.zeros((H,W),np.uint8); upq=(qq-c)*shrink+c; upq[0,1]-=up; upq[1,1]-=up; cv2.fillPoly(mu,[upq.astype(np.int32)],1)
    hard=(((d>26)&(m>0))|((d>70)&(mu>0))).astype(np.uint8)
    hard=cv2.morphologyEx(hard,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(hard); keep=np.zeros_like(hard)
    if n>1:
        if own:
            cand=[k for k in range(1,n) if (m[lab==k]>0).mean()>0.35]
        else: cand=list(range(1,n))
        if cand:
            k1=max(cand,key=lambda k:st[k,4]); keep[lab==k1]=1
            for k in cand:
                if k!=k1 and st[k,4]>=600: keep[lab==k]=1
    if not own:
        f=keep*255; h2=np.zeros((H+2,W+2),np.uint8); cv2.floodFill(f,h2,(0,0),128); keep[f==0]=1
    return keep,d
CORNER=('start','island','festival','travel')
meta={}; FLAT=[]; KEEP={}
for i,t in enumerate(G['tiles']):
    if KIND[i] in CORNER: continue
    keep,d=hardmask(A,t['q'],45)
    ol=outline(t['q'],keep)
    ys,xs=np.nonzero(ol>0.01); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    q=np.array(t['q']); u=((q[1]-q[0])+(q[2]-q[3]))/2; ang=float(np.arctan2(u[1],u[0])); tn=np.tan(ang)
    nrm=np.array([-u[1],u[0]])/np.linalg.norm(u); nrm=nrm if nrm[1]>0 else -nrm
    hy,hx=np.nonzero(keep); pr=hx*nrm[0]+hy*nrm[1]; kk=np.argmax(pr); bx,by=float(hx[kk]),float(hy[kk])
    soft=np.clip((d-6)/24,0,1)*(cv2.dilate(keep,np.ones((15,15),np.uint8))>0)
    a=np.maximum(cv2.erode(keep,np.ones((3,3),np.uint8)).astype(np.float32),soft); a=cv2.GaussianBlur(a,(3,3),0.7)*ol
    piece=np.dstack([A,a*255])[y0:y1,x0:x1]
    s=0.55
    Mf=np.array([[1,0,0],[(1-s)*tn,s,(1-s)*(by-tn*bx)]],np.float32)
    ka=cv2.GaussianBlur(cv2.erode(keep,np.ones((5,5),np.uint8)).astype(np.float32),(3,3),0.9)
    sh=cv2.warpAffine(np.dstack([A,ka]),Mf,(W,H),flags=cv2.INTER_CUBIC)
    col=np.clip(sh[...,:3],0,255)/255; gray=col.mean(2,keepdims=True); col=gray+(col-gray)*0.8
    mul=np.power(col,0.85); al=np.clip(sh[...,3],0,1)[...,None]*0.95
    printed=B*(1-al)+B*mul*al
    wr(f't/c{i}',np.dstack([B,ol*255])[y0:y1,x0:x1]); wr(f't/p{i}',piece); wr(f't/o{i}',np.dstack([A,ol*255])[y0:y1,x0:x1])
    FLAT.append((x0,y0,np.dstack([printed,ol*255])[y0:y1,x0:x1]))
    meta[i]=dict(x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0),ox=round(bx-x0,1),oy=round(by-y0,1),tn=round(float(tn),4),s=s)
    KEEP[i]=keep[y0:y1,x0:x1].astype(np.float32)
# ---- 판 바탕
shm=cv2.GaussianBlur(np.roll(np.roll(bm,22,0),10,1),(0,0),18)*0.62
ab=bm[...,None]; base=np.dstack([B*ab+np.array([8,6,5],np.float32)*(1-ab),(bm+shm*(1-bm))*255])
for x0,y0,f in FLAT:
    h,w=f.shape[:2]; al=f[...,3:]/255; base[y0:y0+h,x0:x0+w,:3]=f[...,:3]*al+base[y0:y0+h,x0:x0+w,:3]*(1-al)
wr('base',base,90); wr('base-s',cv2.resize(base,(1024,1024),interpolation=cv2.INTER_AREA),88)
# ---- 말 자리
PW,PH=129/360*96,96
def rect_overlap(K,ox,oy,x,y,s):
    w,h=PW*s,PH*s; x0,x1,y0,y1=int(x-w/2-ox),int(x+w/2-ox),int(y-h-oy),int(y-oy)
    Hh,Ww=K.shape; xa,xb,ya,yb=max(0,x0),min(Ww,x1),max(0,y0),min(Hh,y1)
    return 0.0 if xa>=xb or ya>=yb else K[ya:yb,xa:xb].sum()/(w*h)
for i,m in meta.items():
    K=KEEP[i]; q=np.array(G['tiles'][i]['q']); c=q.mean(0); u=((q[1]-q[0])+(q[2]-q[3]))/2; v=((q[3]-q[0])+(q[2]-q[1]))/2; s=0.78; res=[]
    for sx,sy in [(-1,-1),(1,-1),(-1,1),(1,1)]:
        cands=[]
        for a in np.linspace(0.12,0.42,10):
            for b in np.linspace(0.05,0.40,10):
                p=c+sx*a*u+sy*b*v; cands.append((rect_overlap(K,m['x'],m['y'],p[0],p[1],s)+0.02*(0.47-a),a,b,p))
        cands.sort(key=lambda z:z[0]); res.append(cands[:6])
    def pp(p1,p2):
        w,h=PW*s,PH*s; return max(0,w-abs(p1[0]-p2[0]))*max(0,h-abs(p1[1]-p2[1]))/(w*h)
    best=min(itertools.product(*res),key=lambda combo:sum(z[0] for z in combo)+0.5*sum(pp(a[3],b[3]) for a,b in itertools.combinations(combo,2)))
    m['slots']=[[round(float(r[1]),3),round(float(r[2]),3)] for r in best]
ART={'tiles':{str(k):v for k,v in meta.items()},'stages':{},'corners':{}}
# ---- 단계 그림 (땅 칸만)
for name in ('lv1','lv2','lv3'):
    X=rd(f'cn-board-{name}.png'); boxes={}
    for i,t in enumerate(G['tiles']):
        if KIND[i]!='land': continue
        keep,_=hardmask(X,t['q'],140,0.85,own=True)
        q=np.array(t['q'],np.float32); c=q.mean(0); big=(q-c)*1.30+c
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[big.astype(np.int32)],1); m=np.maximum(m,cv2.dilate(keep,np.ones((9,9),np.uint8)))
        hl=cv2.convexHull(cv2.findNonZero(m)); ol=np.zeros((H,W),np.float32); cv2.fillPoly(ol,[hl],1.0); ol=cv2.GaussianBlur(ol,(5,5),1.2)
        ys,xs=np.nonzero(ol>0.01); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        wr(f't/{name}-{i}',np.dstack([X,ol*255])[y0:y1,x0:x1]); boxes[str(i)]=[int(x0),int(y0),int(x1-x0),int(y1-y0)]
    ART['stages'][name]=boxes
# ---- 귀퉁이
X=rd('cn-board-corners.png'); d=np.abs(X-B).max(2)
for i,t in enumerate(G['tiles']):
    if KIND[i] not in CORNER: continue
    q=np.array(t['q'],np.float32); c=q.mean(0)
    area=np.zeros((H,W),np.uint8); cv2.fillPoly(area,[((q-c)*1.9+c).astype(np.int32)],1)
    tile=np.zeros((H,W),np.uint8); cv2.fillPoly(tile,[((q-c)*1.04+c).astype(np.int32)],1)
    hard=((d>30)&(area>0)).astype(np.uint8)
    hard=cv2.morphologyEx(hard,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); hard=cv2.morphologyEx(hard,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(hard); keep=np.zeros_like(hard)
    for k in range(1,n):
        if st[k,4]>=400 and (tile[lab==k]>0).any(): keep[lab==k]=1
    cnts,_=cv2.findContours(keep,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); keep=np.zeros_like(keep); cv2.drawContours(keep,cnts,-1,1,-1)
    m=np.maximum(tile,cv2.dilate(keep,np.ones((5,5),np.uint8)))
    big=cv2.resize(m.astype(np.float32),(W*4,H*4),interpolation=cv2.INTER_LINEAR); big=cv2.GaussianBlur(big,(0,0),2.2)
    a=np.clip((cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA)-0.5)*2.2+0.5,0,1)
    ys,xs=np.nonzero(a>0.01); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    wr(f't/corner-{i}',np.dstack([X,a*255])[y0:y1,x0:x1],94); ART['corners'][str(i)]=[int(x0),int(y0),int(x1-x0),int(y1-y0)]
json.dump(ART,open(f'{OUT}/art.json','w'),separators=(',',':'))
print('ok tiles',len(meta),'stages',{k:len(v) for k,v in ART['stages'].items()},'corners',ART['corners'])
