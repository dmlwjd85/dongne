"""python run.py [--dots] <출력 폴더> [-j 2] 도시/이름 ...   도시만 적으면 그 도시의 명소를 모두 굽는다.

이름은 cities/<도시>.py의 함수 이름이다. 그림 이름의 '-'는 함수에서 '_'로 적는다.
"""
import os, re, sys, json, importlib, subprocess, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


REDOT = '--dots' in sys.argv                                      # 찍어 둔 그림을 도트로만 옮긴다
QUICK = '--quick' in sys.argv                                     # 찍지 않고 판에서 빛을 셈해 바로 도트로 굽는다. 새 도시는 이 길로 만든다
for k in ('--dots', '--quick'):
    if k in sys.argv:
        sys.argv.remove(k)


def names(city):
    if city == 'corners':
        return [n for f in ('corners', 'festas') for n in re.findall(r'^def ((?:[a-z]+_\d+|blank))\(', open(os.path.join(HERE, f'cities/{f}.py'), encoding='utf8').read(), re.M)]
    if city == 'pits':
        return [c+'_pit' for c in ('dangjin', 'chungnam', 'pyeongtaek', 'seosan', 'suncheon', 'gyeongju', 'busan', 'cheonan', 'seoul', 'daejeon', 'samcheok', 'gyeryong', 'nonsan', 'asan', 'boryeong', 'gongju')]
    if city == 'action':
        return ['chance', 'tax', 'busan-chance', 'busan-tax']
    if city == 'homes':
        return [f'home{k}-{t}' for k in range(5) for t in range(4)]
    if city == 'towns':
        return [f't{i}' for i in range(12)]
    if city == 'land':
        return ['land-0', 'land-1', 'land-2', 'land-3', 'land-north-1', 'land-north-2', 'land-north-3', 'foundation-4']
    m = json.load(open(os.path.join(HERE, '../../src/packs', city, 'models.json')))
    return list(m.values())


def work(out, jobs):
    import oven
    from oven import FINE, lifted
    bake = oven.redot if REDOT else oven.quick if QUICK else oven.bake
    FINE[0] = float(os.environ.get('FINE', 1.6 if QUICK else 1.2))
    for j in jobs:
        city, n = j.split('/')
        try:
            if city == 'land':
                from land import home
                t = int(n[-1])
                bake(os.path.join(out, 'land'), n[:-2], lambda: home.build(t, 'north' in n), 'land', (t,), 0)
            elif city == 'action':
                from land import action
                bake(os.path.join(out, 'action'), n, getattr(action, n.split('-')[-1]), 'busan' if 'busan' in n else 'land', (0,), 0)
            elif city == 'towns':                                # 옛 그림 지도의 동네
                from cities import towns
                bake(os.path.join(out, 'towns'), n, getattr(towns, n), 'land', (0,), 0)
            elif city == 'homes':
                from cities import busan
                t = int(n[-1])
                bake(os.path.join(out, 'busan'), n[:-2], lambda: getattr(busan, n[:-2])(t), 'busan', (t,), 0)
            elif city in ('corners', 'pits'):
                from cities import corners, festas
                hole = n.endswith('_pit')
                bake(os.path.join(out, 'corners'), n, (lambda: corners.pit(getattr(corners, n[:-3]+'9'))) if hole else getattr(festas if n.endswith('_17') else corners, n), 'busan' if n.startswith('busan') else 'land', (2,), lifted(2), hole=hole)
            else:
                mod = importlib.import_module('cities.'+city)
                bake(os.path.join(out, city), n, getattr(mod, n.replace('-', '_')), 'spot')
        except Exception:
            print('FAIL', j, flush=True)
            traceback.print_exc()


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--work':
        work(a[1], a[2:])
        os._exit(0)
    out, k = a.pop(0), 2
    if a[0] == '-j':
        k = int(a[1])
        a = a[2:]
    J = [q for p in a for q in ([p] if '/' in p else [p+'/'+n for n in names(p)])]
    P = [subprocess.Popen([sys.executable, __file__, *['--dots']*REDOT, *['--quick']*QUICK, '--work', out, *J[i::k]]) for i in range(k) if J[i::k]]
    for p in P:
        p.wait()
