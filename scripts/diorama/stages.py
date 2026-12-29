"""python stages.py [--work 폴더] : 처음 열여섯 도시의 명소마다 단계 이름과 작은 움직임을 장면 파일에서 뽑아 적는다.

장면 함수가 돌려주는 이름 넷은 src/packs/<도시>/stages.json에, glow(…)가 적은 움직임은 src/packs/spotLife.js에 들어간다.
움직임의 자리는 구울 때 남긴 <그림>.grow.json(단계마다 자란 만큼)으로 셈한다. 두 파일은 손으로 고치지 않는다.
조사표가 있는 도시는 docs/소개글-출처-<도시>.md의 단서, 단계, 움직임 칸도 그림에 맞춘다.
"""
import ast, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PACKS = os.path.join(HERE, '../../src/packs')
NOTES = dict(busan='부산', samcheok='삼척', gongju='공주', gyeongju='경주', cheonan='천안', boryeong='보령', asan='아산', nonsan='논산', gyeryong='계룡')
MOTION = dict(motes='반짝임', wave='물결', window='창문 불빛', leaf='잎 날림', spray='물보라', steam='김', smoke='연기', sway='흔들림', forge='불똥', glint='햇빛')
CITIES = 'dangjin chungnam seosan cheonan asan gongju boryeong nonsan gyeryong seoul busan gyeongju daejeon suncheon pyeongtaek samcheok'.split()


def scenes():
    """장면 파일들에서 함수마다 (단계 이름 넷, 움직임, 이야기)를 읽는다. 장면을 만들지는 않는다."""
    out = {}
    for p in sorted(os.listdir(os.path.join(HERE, 'cities'))):
        if not p.startswith('spots_'):
            continue
        for f in ast.parse(open(os.path.join(HERE, 'cities', p), encoding='utf8').read()).body:
            if not isinstance(f, ast.FunctionDef):
                continue
            name = life = None
            for q in ast.walk(f):
                if isinstance(q, ast.Return) and isinstance(q.value, ast.List) and len(q.value.elts) == 4 and all(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in q.value.elts):
                    name = [e.value for e in q.value.elts]
                if isinstance(q, ast.Call) and getattr(q.func, 'id', '') == 'glow' and len(q.args) == 4:
                    life = [q.args[0].value]+[float(ast.literal_eval(a)) for a in q.args[1:]]
            if name:
                out[p[:-3], f.name] = name, life, ast.get_docstring(f).split('\n')[0].split(': ', 1)[-1].rstrip('.')
    return out


def table(city):
    """그림 이름이 어느 장면 파일의 어느 함수인지. cities/<도시>.py의 SPOTS에 적혀 있다."""
    s = open(os.path.join(HERE, 'cities', city+'.py'), encoding='utf8').read()
    t = {}
    for part, mod in re.findall(r'^SPOTS\s*=\s*(\{.*?\}).*?cities\.(spots_\w)', s, re.M | re.S):
        t.update({k: (mod, v) for k, v in ast.literal_eval(part).items()})
    return t


def note(city, spots):
    """도시 조사표에서 '구매 → 1 → 2 → 3' 칸과 그 양옆(단서, 움직임)을 고친다. spots는 {명소: (단계 이름, 움직임, 이야기)}."""
    p, left = os.path.join(HERE, f'../../docs/소개글-출처-{NOTES[city]}.md'), set(spots)
    L = open(p, encoding='utf8').read().split('\n')
    for n, l in enumerate(L):
        c = l.split(' | ')
        k = next((i for i, x in enumerate(c) if x.count(' → ') == 3), 0)
        m = re.match(r'\| \d+ \[?(.+?)(?:\]\(| · |$)', c[0])
        if not k or not m or m[1] not in spots:
            continue
        name, life, story = spots[m[1]]
        c[k], c[k+1] = ' → '.join(name), MOTION[life[0]]+' |'
        if ' · ' in c[k-1]:                                      # '구 이름 · 단서'
            c[k-1] = c[k-1].split(' · ')[0]+' · '+story
        L[n] = ' | '.join(c)
        left.discard(m[1])
    open(p, 'w', encoding='utf8').write('\n'.join(L))
    return sorted(left)


def main(work):
    import pedestal
    S, life, lost = scenes(), {}, []
    for c in CITIES:
        T, names, seen = table(c), {}, {}
        for spot, pic in json.load(open(os.path.join(PACKS, c, 'models.json'), encoding='utf8')).items():
            k = T.get(pic.replace('-', '_'))
            if k not in S:
                lost.append((c, spot, pic))
                continue
            n, g, _ = seen[spot] = S[k]
            assert len(set(n)) == 4 and all(2 <= len(x) <= 13 for x in n), (c, spot, n)
            names[spot] = n
            G = os.path.join(work, c, pic+'.grow.json')
            if g and os.path.exists(G):
                life[pic] = pedestal.track(g[0], json.load(open(G)), xyz=g[1:])
            else:
                lost.append((c, spot, '움직임'))
        if c in NOTES:
            lost += [(c, spot, '조사표') for spot in note(c, seen)]
        with open(os.path.join(PACKS, c, 'stages.json'), 'w', encoding='utf8') as f:
            f.write('{\n'+',\n'.join('  '+json.dumps(a, ensure_ascii=False)+': '+json.dumps(b, ensure_ascii=False) for a, b in names.items())+'\n}\n')
    with open(os.path.join(PACKS, 'spotLife.js'), 'w', encoding='utf8') as f:
        f.write('/* 처음 열여섯 도시의 명소마다 작은 움직임(tile-life.js). scripts/diorama/stages.py가 만든 파일이라 손으로 고치지 않는다. */\nexport const SPOT_LIFE = {\n'
                +'\n'.join('  '+json.dumps(k)+': '+json.dumps(v)+',' for k, v in life.items())+'\n};\n')
    print('단계 이름', sum(len(json.load(open(os.path.join(PACKS, c, 'stages.json'), encoding='utf8'))) for c in CITIES), '움직임', len(life), '빠진 것', lost)


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[a.index('--work')+1] if '--work' in a else os.environ.get('DIORAMA', '/home/claude/pohang/new'))
