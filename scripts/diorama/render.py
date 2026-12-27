"""python render.py <출력 폴더> [--fast] 도시/이름-단계 ...   예) python render.py out pohang/homigot-3"""
import os, sys, time, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clay import *


def one(out, city, name, tier, fast=False):
    reset(7)
    mod = importlib.import_module(city+'.'+name)
    studio(**mod.LIGHT(tier))
    lift = getattr(mod, 'LIFT', 18+tier*4)
    base(43+lift, tier == 3, **getattr(mod, 'BASE', {}))
    mod.build(tier)
    done(os.path.join(out, f'{name}-{tier}.png'), lift, fast)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for a in sys.argv[2:]:
        if not a.startswith('--'):
            city, n = a.split('/')
            n, t = n.rsplit('-', 1)
            t0 = time.time()
            one(out, city, n, int(t), '--fast' in sys.argv)
            print('done', a, round(time.time()-t0, 1), flush=True)
