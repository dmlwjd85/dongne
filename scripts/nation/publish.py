"""다 만들어진 도시만 게임에 등록한다.
   --life를 붙이면 지금 등록된 도시는 그대로 두고 nationLife.js만 city.json에 맞춰 다시 쓴다. 몇 도시의 그림만 바꿨을 때 쓴다."""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import os, sys, glob, json, shutil, subprocess
R=ROOT_+'src/packs/'
def life_(ok):
    life={}
    for c in ok: life.update(json.load(open(R+f'{c}/city.json'))['life'])
    open(R+'nationLife.js','w').write("/* 전국편 도시 이름과 명소마다의 작은 움직임(tile-life.js). scripts/nation/publish.py가 만든 파일이라 손으로 고치지 않는다. */\nexport const NATION_IDS = "+json.dumps(ok)+";\nexport const NATION_LIFE = {\n"+''.join(f"  {k}: {json.dumps(v)},\n" for k,v in life.items())+"};\n")
if '--life' in sys.argv:
    life_(json.loads(open(R+'nationLife.js').read().split('NATION_IDS = ')[1].split(';')[0])); sys.exit()
ok=sorted(os.path.basename(p)[:-3] for p in glob.glob(WORK_+'bake/.made/*.ok'))
if len(sys.argv)>1: ok=[c for c in ok if c in sys.argv[1:]]
import re
subprocess.run([sys.executable,WORK_+'data.py',*ok],check=True)
for p in glob.glob(R+'*/city.json'):
    c=p.split('/')[-2]
    if c not in ok: shutil.rmtree(R+c)
L=json.load(open(WORK_+'names.json'))
open(R+'nationList.ts','w').write("/* 전국편 도시 목록. scripts/nation/publish.py가 만든 파일이라 손으로 고치지 않는다. */\n"+''.join(f"import {{ {c} }} from './{c}';\nimport {c}City from './{c}/city.json';\n" for c in ok)+"import type { RegionPack } from './types';\n\nexport const NATION: Record<string, { pack: RegionPack; city: unknown }> = {\n"+''.join(f"  {c}: {{ pack: {c}, city: {c}City }},\n" for c in ok)+"};\n")
life_(ok)
print(len(ok),' '.join(ok))
