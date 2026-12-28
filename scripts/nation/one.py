"""먼저 나온 도시의 지도를 새 틀로 다시 그린다: one.py <도시 ...>"""
import os as _os
from pathlib import Path as _P
ROOT_ = str(_P(__file__).resolve().parents[2])+'/'          # 저장소
WORK_ = _os.environ.get('NATION', '/tmp/nation').rstrip('/')+'/'   # 표고, 경계, 구운 그림을 두는 작업 폴더
import nation_map as M, sys, time, shutil, traceback
from pathlib import Path
import nation_make
for c in sys.argv[1:]:
    t=time.time()
    try:
        code=M.json.loads((M.HERE/'nation/old.json').read_text())[c]['code']; r=M.ROOT/f'public/img/{code}/r'
        shutil.rmtree(r, ignore_errors=True)
        m=M.main(c,WORK_+'bake')
        (r.parent/'source.txt').write_text(nation_make.SOURCE.format(name=m.D['title'], gap=m.gap, cuts=', '.join(str(round(v)) for v in m.cuts[:m.top])))
        print(c,'끝',round(time.time()-t,1),flush=True)
    except BaseException: print('FAIL',c,flush=True); traceback.print_exc()
