"""looks.py [도시…] : 구워 둔 전국편 명소에서 단계 이름, 이야기, 움직임 자리를 뽑아 looks.json과 city.json에 적는다.

NATION 폴더의 bake/<도시>/<칸>.json(단계 이름), .life.json(움직임), .grow.json(단계마다 자란 만큼)을 읽는다.
이야기는 장면 함수의 첫 줄 '장소: 이야기'에서 온다. 적어 둔 근거 주소(ref)와 말(note)은 그대로 둔다.
도시를 적지 않으면 모두 새로 쓴다. 끝나면 publish.py --life와 같은 일을 하므로 따로 돌리지 않아도 된다.
"""
import importlib, json, os, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R/'scripts/diorama'))
import nation, pedestal
BAKE = Path(os.environ['NATION'])/'bake'
F = R/'scripts/diorama/nation/looks.json'
T, old = nation.table(), json.loads(F.read_text(encoding='utf8'))


def look(c, i):
    """한 칸의 이야기, 단계 이름, 움직임. 아직 굽지 않았으면 None."""
    k, m = f'{c}{i}', re.match(r"mod\('(\w+)','(\w+)'", T[c]['spots'][i][0])
    p = BAKE/c/f'{k}.json'
    if not m or not p.exists():
        return None
    fn = getattr(importlib.import_module('cities.'+m[1]), m[2])
    names = json.loads(p.read_text(encoding='utf8'))
    assert len(names) == 4 and len(set(names)) == 4 and all(2 <= len(x) <= 13 for x in names), (k, names)
    story = (fn.__doc__ or '').strip().split('\n')[0].split(': ', 1)[-1].rstrip('.')
    o = dict(scene=story, stages=names)
    q, g = BAKE/c/f'{k}.life.json', BAKE/c/f'{k}.grow.json'
    spot = json.loads(q.read_text()).get('spot') if q.exists() else None
    if spot:
        o['life'] = pedestal.track(spot[0], json.loads(g.read_text()), xyz=spot[1:])
    for a in ('note', 'ref'):
        if a in old.get(k, {}):
            o[a] = old[k][a]
    return o


def main(cities):
    n = 0
    for c in cities:
        p = R/f'src/packs/{c}/city.json'
        raw = p.read_text(encoding='utf8')
        d = json.loads(raw)
        for i in nation.SPOT:
            o = look(c, i)
            if not o:
                print('굽지 않은 칸', f'{c}{i}')
                continue
            old[f'{c}{i}'] = o
            assert d['tiles'][i]['kind'] == 'spot'
            d['tiles'][i]['stages'] = o['stages']
            if 'life' in o:
                d['life'][f'{c}{i}'] = o['life']
            n += 1
        w = re.search(r'\n( +)"', raw)
        out = json.dumps(d, ensure_ascii=False, indent=len(w[1]) if w else None, separators=None if w else (',', ':'))
        p.write_text(out+('\n' if raw.endswith('\n') else ''), encoding='utf8')
    order = [f'{c}{i}' for c in T for i in nation.SPOT]
    F.write_text('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(old[k], ensure_ascii=False)}' for k in order if k in old)+'\n}\n', encoding='utf8')
    print('적은 칸', n, '모두', len(old))


main(sys.argv[1:] or list(T))
sys.argv = ['publish.py', '--life']
exec(compile((R/'scripts/nation/publish.py').read_text(encoding='utf8'), 'publish.py', 'exec'), {'__name__': '__main__', '__file__': str(R/'scripts/nation/publish.py')})
