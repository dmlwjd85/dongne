"""python bare.py <출력 폴더> 도시/이름 ...   이미 구운 첫 단계 그림에서 땅을 뺀 물체만 오려 이름-bare0.npy로 남긴다."""
import sys, importlib
from run import names
from oven import *
import clay

out, k, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
J = [q for p in sys.argv[4:] for q in ([p] if '/' in p else [p+'/'+x for x in names(p)])][k::n]
FINE[0], clay.ONLY0[0] = 1.5, True
for j in J:
    city, name = j.split('/')
    p = os.path.join(out, city, name)
    STAGE[0] = 0
    begin()
    getattr(importlib.import_module('cities.'+city), name.replace('-', '_'))()
    settle()
    s = Seen(343-lifted(0)+PAD)
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and o['st'] == 0:
            s.add(o, 2 if o['ground'] else 1)
    m = cv2.resize(s.mask(), (468, 576+PAD), interpolation=cv2.INTER_AREA)[PAD:]
    a = cv2.imread(p+'-0.png', cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    a = a[..., [2, 1, 0, 3]].copy()
    a[..., :3] *= a[..., 3:4]
    np.save(p+'-bare0.npy', (a*m[..., None]).astype(np.float16))
    print('bare', j, flush=True)
os._exit(0)
