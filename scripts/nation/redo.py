"""다시 구울 칸의 표시를 지운다."""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import sys, os, re, glob, json, zlib
sys.path.insert(0,ROOT_+'scripts/diorama')
import nation
T=nation.table(); L=WORK_+'bake/.claim/'; O=WORK_+'bake/'
new=set("flower rose lotus turtleship gem bowl bicycle gull tent helmet palm giraffe elephant swing maple star sun bench castle frog bat fan cloudsun cotton ray seaweed gimbap shark surf skewer pterosaur sweetpotato angel jujube ice gamepad baobab yacht boat gift watermelon cabbage reed rope camellia azalea blossom fountain clam grill dove ferriswheel".split())
since=os.path.getmtime(ROOT_+'scripts/diorama/nation.py')
n=0
def tag(c,i): return f"{c}-{i}-{zlib.crc32(repr((T[c]['spots'][i][0] if isinstance(i,int) else T[c]['corner'],1)).encode()):08x}"
for c in T:
    for i in T[c]['spots']:
        e=T[c]['spots'][i][0]; t=tag(c,i); f=f'{O}{c}/{c}{i}'
        if not os.path.exists(L+t): continue
        done=os.path.exists(f+'-3.dot.png') and os.path.exists(f+'.json')
        names=json.load(open(f+'.json')) if done and os.path.exists(f+'.json') else None
        s=set(re.findall(r"sig='(\w+)'",e)+re.findall(r"\('(\w+)',",e))
        if not done or (s&new and '--sig' in sys.argv) or (names and '돌고래 뛰는 바다' in names and not re.search('shore|harbor|seacliff|port|cable|bridge',e)):
            os.remove(L+t); n+=1; print('다시',c,i,e[:60])
    for k in (0,9,17,26,'pit'):
        i=f'c{k}'; t=tag(c,i); f=f'{O}corners/{c}_{k}-2.panel.npz'
        if os.path.exists(L+t) and (not os.path.exists(f) or (k==17 and T[c]['corner'].get('fest') in new and '--sig' in sys.argv) or (k==0 and T[c]['corner'].get('mark') in new and '--sig' in sys.argv)):
            os.remove(L+t); n+=1; print('다시',c,i)
print(n,'칸 다시. 도시',len(T),'명소',sum(len(v['spots']) for v in T.values()))
