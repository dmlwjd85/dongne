import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import math,urllib.request,numpy as np,cv2,json,ctypes,time,pickle,glob
from concurrent.futures import ThreadPoolExecutor
z=10; n=2**z
tx=lambda lon:(lon+180)/360*n; ty=lambda lat:(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
X0,X1=int(tx(125.9)),int(tx(130.0)); Y0,Y1=int(ty(38.75)),int(ty(33.0)); print(X0,X1,Y0,Y1)
H=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32); t=time.time()
def get(a):
    x,y=a
    for k in range(4):
        try: b=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=40).read(); break
        except Exception as e: err=e
    else: print('못 받음',a,err); return
    q=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR).astype(np.float32)
    H[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=q[...,2]*256+q[...,1]+q[...,0]/256-32768
with ThreadPoolExecutor(16) as ex: list(ex.map(get,[(x,y) for x in range(X0,X1+1) for y in range(Y0,Y1+1)]))
print('표고',H.shape,round(time.time()-t,1))
# 육지: 행정동 경계(남한)와 표고(북쪽 이웃)
M=np.zeros(H.shape,np.uint8)
P=lambda c:np.round(np.array([[(tx(p[0])-X0)*256*16,(ty(p[1])-Y0)*256*16] for p in c])).astype(np.int32)
for f in glob.glob(WORK_+'sgg/*.pkl'):
    for _,g in pickle.load(open(f,'rb')):
        for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
            cv2.fillPoly(M,[P(poly[0])],1,cv2.LINE_8,4)
yy=np.arange(H.shape[0])/256+Y0; lat=np.degrees(np.arctan(np.sinh(math.pi*(1-2*yy/n))))
lon=(np.arange(H.shape[1])/256+X0)/n*360-180; mdl=np.interp(lon,[125.9,126.62,126.70,126.95,127.10,127.6,128.05,128.30,128.37],[37.70,37.76,37.93,38.10,38.27,38.32,38.32,38.50,38.60])
north=(H>1.5)&(lat[:,None]>mdl[None]-.015); M=np.maximum(M,north.astype(np.uint8))
L=ctypes.CDLL(WORK_+'flow.so'); acc=np.empty(H.shape,np.float32); p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
S=cv2.GaussianBlur(H,(0,0),1.0); t=time.time(); L.flow(p(S),p(M),H.shape[1],H.shape[0],p(acc)); print('물길',round(time.time()-t,1),acc.max())
np.savez(WORK_+'korea.npz',h=H.astype(np.float16),land=M,acc=acc,x0=X0,y0=Y0,z=z)
print('끝')
