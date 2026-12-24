"""python render.py <출력 폴더> [--fast] 이름-단계 ...   예) python render.py out gwangan-3 home0-2 corner-start"""
import sys, os, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import *
import kit
import spots

CORNERS = ('start', 'island', 'festival', 'travel', 'blank')   # blank: 빈 받침. 무인도 구덩이의 테두리


def lift_of(name, tier):
    return 18+tier*4 if name in spots.SPOTS else 0


def one(out, name, tier, fast=False, bare=False):
    reset(7)
    fn = None
    if name in spots.SPOTS:
        fn = importlib.import_module('marks.'+name).build if os.path.exists(os.path.join(HERE, 'marks', name+'.py')) else spots.SPOTS[name][0]
    elif name == 'blank':
        fn = lambda t: floor(water('#0a5f8c', '#2fc3c9', 1.0, foam=.2))
    else:
        import homes
        fn = homes.ALL[name]
    night = name == 'gwangan' and tier == 3
    studio(sun=2.0 if night else 3.7, sky=.62 if night else 1.18, warm='#dfe6ff' if night else '#fff1dc',
           skycol=('#8aa8ea', '#d8c4dc') if night else ('#bfe3f5', '#fdf6e8'))
    lift = lift_of(name, tier)
    kit.NOFLOOR = bare
    if not bare:
        plinth(43+lift, tier == 3 and name not in CORNERS)
    fn(tier)
    finish()
    shoot(os.path.join(out, f'{name}-{tier}{"-bare" if bare else ""}.png'), cy=343-lift, scale=1 if fast else 2 if name in CORNERS else 1.5, samples=24 if fast else 40)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    fast = '--fast' in sys.argv
    for a in sys.argv[2:]:
        if a.startswith('--'):
            continue
        n, t = a.rsplit('-', 1)
        t0 = time.time()
        if '--skip' in sys.argv and os.path.exists(os.path.join(out, a+('-bare' if '--bare' in sys.argv else '')+'.png')):
            continue
        one(out, n, int(t), fast, '--bare' in sys.argv)
        print('done', a, round(time.time()-t0, 1), flush=True)
