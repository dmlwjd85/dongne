"""python render.py <출력 폴더> [--fast] [--bare] 이름-단계 ...   예) python render.py out homigot-3"""
import os, sys, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from base import *


def one(out, name, tier, fast=False, bare=False):
    reset(7)
    mod = importlib.import_module('marks.'+name)
    studio(**(mod.LIGHT(tier) if hasattr(mod, 'LIGHT') else dict(sun=3.7, sky=1.18, warm='#fff1dc', skycol=('#bfe3f5', '#fdf6e8'))))
    lift = 18+tier*4
    kit.NOFLOOR = bare
    if not bare:
        plinth(43+lift, tier == 3)
    mod.build(tier)
    finish()
    shoot(os.path.join(out, f'{name}-{tier}{"-bare" if bare else ""}.png'), cy=343-lift, scale=1 if fast else 1.5, samples=24 if fast else 40)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for a in sys.argv[2:]:
        if a.startswith('--'):
            continue
        n, t = a.rsplit('-', 1)
        t0 = time.time()
        one(out, n, int(t), '--fast' in sys.argv, '--bare' in sys.argv)
        print('done', a, round(time.time()-t0, 1), flush=True)
