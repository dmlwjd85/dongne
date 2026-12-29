"""여러 도시가 함께 쓰는 작은 인형들. 모두 받침에 붙어 서는 통통한 모양이다."""
from clay import *

C = Clay
SKIN = '#ffd3b0'


def put(ob, x, y, z, rz=0.0, s=1.0):
    ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)
    return ob


def bead(pts, r, color='#2a2026'):
    """눈처럼 반짝이는 작은 구슬."""
    g = C(.0, 0)
    for p in pts:
        g.add(C.ell(p, r), color)
    return g.bake(max(.010, (r if np.isscalar(r) else max(r))/4.5), glaze('bead', .08, 1.0, 0, bump=0, dirt=0))


def gull(x, y, z, s=1.0, rz=0.0, fly=False):
    """괭이갈매기. 잿빛 등과 흰 배, 노란 부리. fly면 날개를 폈다."""
    g = C(.02, 0).of('cloth')
    w, gr, k = '#ece9e2', '#7f8b96', '#25282e'
    z0 = .20 if not fly else 0
    g.add(C.ell((0, .02, z0), (.098, .205, .092), (-.12, 0, 0)), w, .02)
    g.add(C.ell((0, -.165, z0+.085), (.062, .074, .062)), w, .05)
    g.add(C.cap((0, .16, z0-.01), (0, .30, z0-.015), .050, .026), w, .03)
    g.dab(C.ell((0, .31, z0-.015), (.05, .035, .04)), k, .01)
    if fly:
        for q in (-1, 1):
            for i in range(10):
                t = i/9
                a = (q*(.07+.066*i), -.02+.012*i+.10*max(0, t-.45), z0+.055+.12*math.sin(pi*min(1, t*1.1)*.75))
                g.add(C.rope([a, (a[0]+q*.045*t, a[1]+.125-.05*t, a[2]-.006), (a[0]+q*.10*t, a[1]+.165-.06*t, a[2]-.012)], [.026, .024, .007]), k if i > 7 else gr, .008)
            g.add(C.rope([(q*.05, -.05, z0+.045), (q*.34, -.045, z0+.150), (q*.68, .035, z0+.115)], [.030, .021, .010]), gr, .012)
    else:
        for q in (-1, 1):
            for i in range(4):
                g.add(C.ell((q*(.082+.004*i), .06+.052*i, z0+.022-.007*i), (.026, .120, .055), (-.12, 0, q*.10)), gr if i < 3 else k, .006)
            g.of('glaze').add(C.cap((q*.032, .01, .12), (q*.036, .0, .006), .009, .010), '#d08a2a', .003)
            g.add(C.ell((q*.036, -.025, .008), (.026, .036, .008)), '#d08a2a', .003).of('cloth')
    g.of('glaze').add(C.cap((0, -.225, z0+.080), (0, -.300, z0+.066), .015, .006), '#dba02c', .004)
    g.dab(C.ell((0, -.288, z0+.068), (.010, .012, .012)), '#b5382c', .002)
    for q in (-1, 1):
        g.dab(C.ell((q*.048, -.200, z0+.100), (.010, .010, .010)), '#1c1a1a', .002)
    put(g.bake(.0125/max(.6, min(1.5, s))), x, y, z, rz, s)


def pebbles(items, seed=1, k=.05):
    """빵처럼 둥근 갯바위. items: (x, y, z, r, 색)"""
    rr = random.Random(seed)
    g = C(k, .022, seed)
    for x, y, z, r, c in items:
        g.add(C.ell((x, y, z), (r*rr.uniform(.95, 1.18), r*rr.uniform(.82, 1.0), r*rr.uniform(.72, .92)), (rr.uniform(-.25, .25), rr.uniform(-.25, .25), rr.uniform(0, 3))), c)
    return g.bake(.036, glaze('stone', .42, .4, .12, bump=.22, bscale=7))

