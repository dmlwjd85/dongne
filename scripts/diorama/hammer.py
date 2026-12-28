"""python hammer.py <작업 폴더> [hit]   집을 지을 때 내려치는 나무 메를 빚고, 휘두르는 동작을 도트로 옮긴다.

손잡이 끝을 축으로 돌아가는 메를 각도마다 3D로 찍은 뒤 화소 격자에 맞춰 줄이고, 색 수를 줄이고, 짙은 외곽선을 두른다.
그림을 돌려 쓰지 않으므로 어느 각도에서도 도트가 반듯하고 빛의 방향이 그대로다.
결과는 public/img/city/의 hammer.webp(가로로 14칸)와 hit.webp(때릴 때 튀는 불꽃 7칸)다. 칸의 크기와 손잡이 끝의 자리는 construction.js와 같아야 한다.
"""
import sys
import cv2
from clay import *

C = Clay
DOT, CELL, N = 288, 4, 14                                        # 한 칸의 도트 수, 찍을 때의 배율, 동작 수
SPAN = 5.0                                                       # 한 칸에 담는 넓이
PIVOT = (.80, .74)                                               # 손잡이 끝이 놓이는 자리(칸의 비율)
ROOT = __import__('pathlib').Path(__file__).resolve().parents[2]
WOOD, DARK, GOLD, RED, IRON, TEAL = '#bb7440', '#7d4522', '#ffc23a', '#dc3a30', '#93a2ba', '#1f8f86'
INK = (.20, .09, .13)
L = -2.45                                                        # 머리의 자리


def model():
    """손잡이 끝이 원점, 머리는 왼쪽(-X), 때리는 면은 아래(-Z)."""
    wood = glaze('wood', .40, .5, .1, bump=.30, bscale=9)
    shiny = glaze('gold', .20, .9, .0, bump=.05, metal=.5, dirt=.3)
    steel = glaze('steel', .24, .8, .0, bump=.12, bscale=8, metal=.45, dirt=.35)
    cloth = glaze('cloth', .7, .1, .1, felt=.5, bump=.3, bscale=14)
    turn = lambda r, a, z: (L+r*math.cos(a), r*math.sin(a), z)
    waist = lambda z: float(np.interp(z, (-.86, -.62, -.34, 0, .34, .62, .86), (.60, .56, .52, .555, .52, .56, .60)))
    # 머리: 허리가 잘록하고 두 끝이 나팔처럼 벌어진 통나무 메
    g = C(.05, .014, 4)
    g.add(C.spun((L, 0, 0), [(-.86, .60), (-.62, .56), (-.34, .52), (0, .555), (.34, .52), (.62, .56), (.86, .60)]), WOOD)
    rr = random.Random(6)
    for i in range(26):                                          # 굵기와 짙기가 다른 나뭇결
        a, u, v = i*2*pi/26+rr.uniform(-.06, .06), rr.uniform(-.46, -.15), rr.uniform(.12, .46)
        w = lambda z: a+.10*math.sin(3*z+i)+.05*math.sin(7*z+2*i)
        g.dab(C.rope([turn(waist(z)+.012, w(z), z) for z in np.linspace(u, v, 9)], [.006, .012, .017, .021, .022, .021, .017, .012, .006]), (DARK, '#9a5a30', '#6d3a1c')[i % 3], .012)
    for a, z in ((-2.35, .17), (-.95, -.24), (.4, .1), (2.2, -.12)):  # 옹이
        for r, c in ((.095, '#8d5028'), (.060, '#c98450'), (.032, '#6d3a1c')):
            g.dab(C.ell(turn(waist(z), a, z), (r, r, r*1.35)), c, .012)
    for z in (-.64, .64):                                        # 청록 단청 띠
        g.dab(C.brick((L, 0, z), (.8, .8, .15), .02), TEAL, .015)
    g.bake(.018, wood)
    f = C(.012, .002, 21)                                        # 단청 띠의 꽃 조각과 줄무늬
    for z in (-.645, .645):
        for k in range(9):
            a = k*2*pi/9+.35+pi/9
            for m in range(4):
                t = m*pi/2+pi/4
                f.add(C.ell(turn(waist(z)+.018, a+.075*math.cos(t), z+.042*math.sin(t)), (.036, .036, .030)), ('#ffe9d2', '#ff9f8a')[k % 2])
            f.add(C.ell(turn(waist(z)+.034, a, z), .024), '#ffd968', .004)
        for q in (-1, 1):
            f.add(C.hoop((L, 0, z+q*.112), waist(z+q*.112)+.006, .013), '#8fe0cc', .004)
    f.bake(.013, glaze('enamel', .22, .8, .1, bump=.03, dirt=.25))
    # 쇠를 씌운 두 끝: 모서리가 닳아 둥글고 금줄 덩굴무늬를 박아 넣었다
    for q in (-1, 1):
        s = C(.05, .016, 5+q)
        s.add(C.spun((L, 0, q*.98-.20), [(0, .55), (.06, .66), (.20, .70), (.34, .66), (.40, .52)]), IRON)
        for r, c, w in ((.60, '#6d7d9a', .022), (.655, '#e6eefa', .030)):  # 닳아서 반짝이는 가장자리와 안쪽 홈
            s.dab(C.hoop((L, 0, q*(1.15 if r < .62 else 1.06)), r, w+.03), c, .02)
        s.bake(.018, steel)
        side = lambda z: float(np.interp(z, (-1.18, -1.12, -.98, -.84, -.78, .78, .84, .98, 1.12, 1.18), (.55, .66, .70, .66, .52, .55, .66, .70, .66, .52)))
        v = C(.006, .001, 25+q)                                  # 옆면을 도는 덩굴
        zz = lambda a: q*(.945+.034*math.sin(8*a))
        v.add(C.rope([turn(side(zz(a))+.013, a, zz(a)) for a in np.linspace(0, 2*pi, 129)], .0145), GOLD)
        for k in range(16):                                      # 마디마다 말린 잎
            a, u = (k+.5)*pi/8, 1 if k % 2 else -1
            P = [(a+.075*math.cos(t), .945-u*.012+u*.030*math.sin(t)) for t in np.linspace(-.6, 3.6, 9)]
            v.add(C.rope([turn(side(q*c)+.013, b_, q*c) for b_, c in P], [.006, .010, .012, .013, .013, .013, .013, .014, .017]), '#ffd968', .003)
        v.bake(.010, shiny)
        # 때리는 면에 돋을새김한 소용돌이 구름
        w = C(.02, .002, 15+q)
        for m in range(3):
            o = m*2*pi/3+.5
            cx, cy = .245*math.cos(o), .245*math.sin(o)
            P = [(L+cx+(.030+.0098*j)*math.cos(o+pi+j*.235), cy+(.030+.0098*j)*math.sin(o+pi+j*.235), q*1.178) for j in range(23)]
            w.add(C.rope(P, [.030+.020*math.sin(pi*min(1, j/20)) for j in range(23)]), GOLD)
            w.add(C.ell(P[0], (.052, .052, .042)), '#ffe08a', .01)
        for k in range(8):                                       # 가운데 꽃
            a = k*pi/4
            w.add(C.ell((L+.075*math.cos(a), .075*math.sin(a), q*1.175), (.042, .042, .036)), '#ffd968', .006)
        w.add(C.ell((L, 0, q*1.19), (.046, .046, .034)), '#e8453a', .004)
        w.add(C.hoop((L, 0, q*1.190), .468, .020), GOLD, .004)
        w.bake(.014, shiny)
    b = C(.022, .005, 7)
    for z in (-.80, .80):                                        # 홈을 판 굵은 금테
        b.add(C.hoop((L, 0, z), .625, .068), GOLD)
        for q in (-1, 1):
            b.dab(C.hoop((L, 0, z+q*.036), .672, .012), '#ffe9a6', .006)
        b.dab(C.hoop((L, 0, z), .692, .010), '#b9701a', .005)
    for z in (-.49, .49):                                        # 꼬아 만든 금줄
        b.add(C.hoop((L, 0, z), .540, .040), '#e0962a')
        for k in range(36):
            a = k*2*pi/36
            b.add(C.rope([turn(.565, a-.075, z-.042), turn(.592, a, z), turn(.565, a+.075, z+.042)], [.018, .031, .018]), '#ffd968', .008)
    for z in (-.645, .645):                                      # 단청 띠 위의 금 구슬
        for k in range(9):
            a = k*2*pi/9+.35
            b.add(C.ell(turn(.572, a, z), .060), '#ffd968', .008)
            b.add(C.hoop(turn(.566, a, z), .064, .014, (0, pi/2, a)), GOLD, .005)
    # 머리 끝의 불꽃 모양 금장식: 갈래마다 끝이 말려 올라간다
    b.add(C.ell((L-.58, 0, 0), (.13, .24, .25)), GOLD)
    b.add(C.hoop((L-.60, 0, 0), .22, .032, (0, pi/2, 0)), '#ffe08a', .01)
    F = lambda q, P, R, c: b.add(C.rope([(L-u, 0, q*v) for u, v in P], R), c, .035)
    F(1, ((.62, .0), (.80, .02), (.96, -.03), (1.10, .04), (1.24, .16), (1.24, .25)), [.16, .155, .125, .090, .050, .018], '#ffd152')
    for q in (-1, 1):
        F(q, ((.60, .10), (.76, .20), (.90, .21), (1.00, .30), (.97, .40)), [.13, .105, .080, .048, .016], GOLD)
        F(q, ((.56, .18), (.66, .32), (.78, .37), (.81, .47)), [.09, .068, .044, .014], '#ffd968')
    for P, R in ((((.72, .02), (.92, -.01), (1.06, .05)), [.030, .034, .014]), (((.70, .16), (.86, .20)), [.022, .012]), (((.70, -.16), (.86, -.20)), [.022, .012])):  # 불꽃의 결
        for v in (-1, 1):
            b.dab(C.rope([(L-u, v*(.150-.10*(u-.6)), w) for u, w in P], [r+.03 for r in R]), '#fff0b0', .02)
    # 앞면의 겹연꽃 장식
    for k in range(10):
        a = pi/2+k*pi/5
        x, z = math.cos(a), math.sin(a)
        b.add(C.ell((L+.03+.262*x, -.535, .262*z), (.098, .060, .118), (0, pi/2-a, 0)), GOLD, .010)
        b.dab(C.rope([(L+.03+.20*x, -.60, .20*z), (L+.03+.325*x, -.585, .325*z)], [.020, .008]), '#fff0b0', .010)
    for k in range(8):
        a = pi/2+pi/8+k*pi/4
        b.add(C.ell((L+.03+.175*math.cos(a), -.588, .175*math.sin(a)), (.060, .050, .080), (0, pi/2-a, 0)), '#ffd968', .010)
    b.add(C.hoop((L+.03, -.625, 0), .135, .030, (pi/2, 0, 0)), '#ffe9a6', .006)
    # 손잡이 끝의 금 뭉치와 고리
    b.add(C.ell((.03, 0, 0), (.19, .205, .205)), GOLD)
    for k in range(8):                                           # 금 뭉치를 받친 꽃잎
        a = k*pi/4
        b.add(C.ell((-.050, .138*math.cos(a), .138*math.sin(a)), (.110, .080, .080)), '#ffd968', .012)
        b.dab(C.rope([(-.13, .205*math.cos(a), .205*math.sin(a)), (.03, .215*math.cos(a), .215*math.sin(a))], .013), '#fff0b0', .008)
    b.add(C.hoop((.09, 0, 0), .186, .018, (0, pi/2, 0)), '#ffe9a6', .006)
    b.add(C.hoop((-.18, 0, 0), .125, .052, (0, pi/2, 0)), '#ffd968', .012)
    for x, r in ((-1.42, .155), (-1.52, .150)):
        b.add(C.hoop((x, 0, .045), r, .048 if x > -1.5 else .032, (0, pi/2, 0)), '#ffd968' if x > -1.5 else GOLD, .012)
    b.bake(.016, shiny)
    e = C(.02, 0)
    e.add(C.ell((L+.03, -.645, 0), (.108, .080, .108)), '#ff3030')
    e.bake(.013, glaze('gem', .06, 1.0, .2, bump=0, dirt=0, glow=.35))
    # 살짝 휜 손잡이와 붉은 가죽끈
    bend = lambda x: .07*math.sin(x/L*pi)
    h = C(.05, .010, 8)
    h.add(C.rope([(x, 0, bend(x)) for x in np.linspace(L+.3, -.05, 10)], [.165, .150, .140, .132, .126, .124, .126, .132, .138, .142]), '#a9622f')
    for i in range(9):
        a = i*2*pi/9
        h.dab(C.rope([(x, .150*math.cos(a+.2*math.sin(4*x+i)), bend(x)+.150*math.sin(a+.2*math.sin(4*x+i))) for x in np.linspace(L+.62, -1.55, 6)], [.006, .014, .017, .017, .013, .006]), '#74411f', .010)
    h.bake(.017, wood)
    t = C(.018, .003, 9)
    N_ = 9
    t.add(C.rope([(-.25-1.09*u, .139*math.cos(u*2*pi*N_), bend(-.25-1.09*u)+.139*math.sin(u*2*pi*N_)) for u in np.linspace(0, 1, 150)], .048), RED)
    t.dab(C.rope([(-.25-1.09*u, .176*math.cos(u*2*pi*N_), bend(-.25-1.09*u)+.176*math.sin(u*2*pi*N_)) for u in np.linspace(0, 1, 150)], .013), '#ff8a6a', .008)
    t.bake(.015, cloth)


def tassel(a):
    """손잡이 끝에 매단 매듭과 붉은 술. 메가 움직이는 동안 뒤로 흩날린다."""
    cloth = glaze('cloth', .7, .1, .1, felt=.5, bump=.3, bscale=14)
    g = C(.018, .004, 12)
    s = .55*math.sin(a*pi)
    x0, z0 = .16, -.12
    g.add(C.rope([(x0, 0, z0), (x0+.05+.05*s, 0, z0-.08), (x0+.10+.10*s, 0, z0-.16)], .030), '#ffd968')
    x, z = x0+.10+.10*s, z0-.24
    for q in (-1, 1):                                            # 나비 모양 매듭
        g.add(C.rope([(x+q*(.085-.085*math.cos(t)), 0, z+.03+.062*math.sin(t)+.035*(1-math.cos(t))/2) for t in np.linspace(0, 2*pi, 15)], .021), '#e8362f', .006)
    g.add(C.ell((x, 0, z+.02), (.052, .055, .062)), '#ffd968', .008)
    z -= .09
    g.add(C.spun((x, 0, z-.05), [(0, .078), (.05, .092), (.10, .055)]), '#ffc23a', .010)
    g.add(C.hoop((x, 0, z-.045), .080, .017), '#ffe9a6', .005)
    for k in range(11):
        q = (k-5)*.026
        y = .045*math.cos(k*2.1)
        g.add(C.rope([(x+q*.6, y*.7, z-.04), (x+q*1.3+.14*s, y, z-.20), (x+q*1.9+.32*s, y, z-.33+.05*s), (x+q*2.2+.50*s, y, z-.45+.12*s+.03*(k % 2))], [.028, .032, .028, .012]), ('#a81c26', RED, '#ff6a58', '#c42a2c')[k % 4], .006)
    return g.bake(.014, cloth)


def pose(root, a):
    """a는 들어 올린 정도(0~1). 들수록 머리가 뒤로 넘어가고 몸통이 살짝 비틀린다."""
    root.rotation_mode = 'XYZ'
    root.matrix_world = Matrix.Rotation(math.radians(-30), 4, 'Z') @ Matrix.Rotation(math.radians(6+66*a), 4, 'Y') @ Matrix.Rotation(math.radians(-7+20*a), 4, 'X')


def dots(a, pal, n=DOT):
    """찍은 그림을 도트로. 색 수를 줄이고 외곽선을 두른다."""
    al = cv2.resize(a[..., 3], (n, n), interpolation=cv2.INTER_AREA)
    rgb = cv2.resize(a[..., :3], (n, n), interpolation=cv2.INTER_AREA)/np.maximum(al, 1e-4)[..., None]
    rgb = np.clip((rgb-.5)*1.12+.52, 0, 1)
    on = al > .5
    d = ((rgb[..., None, :]-pal[None, None])**2*np.array([.9, 1.2, .8], np.float32)).sum(-1)
    out = np.zeros((n, n, 4), np.float32)
    out[on, :3], out[on, 3] = pal[d.argmin(-1)][on], 1
    ring = cv2.dilate(on.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))).astype(bool) & ~on
    out[ring] = (*INK, 1)
    return out


def burst(n=192, frames=7):
    """메가 닿을 때 터지는 불꽃. 뜨거운 가운데가 부풀었다가 꼬리 달린 불똥으로 흩어진다."""
    S = n*4                                                      # 네 배로 그려 도트로 줄인다
    thick = lambda v: max(2, int(v*S/512))
    y, x = (np.mgrid[0:S, 0:S].astype(np.float32)+.5)/S*2-1
    rr = random.Random(11)
    pal = np.array([lin(c) for c in ('#fffdf0', '#fff3b0', '#ffe06a', '#ffc13c', '#ff9a2a', '#f56f22', '#d9481f', '#a62d1c')], np.float32)
    pal = np.where(pal <= .0031308, pal*12.92, 1.055*pal**(1/2.4)-.055).astype(np.float32)
    seed = np.random.default_rng(4)
    wob = sum(cv2.resize(seed.random((c, c)).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC)*w for c, w in ((7, .5), (15, .3), (31, .2)))-.5
    rays = [(2*pi*i/17+rr.uniform(-.13, .13), rr.uniform(.45, 1), rr.uniform(.75, 1.25), rr.uniform(-.25, .25)) for i in range(17)]
    sparks = [(rr.uniform(0, 2*pi), rr.uniform(.50, .96), rr.uniform(.6, 1.3)) for _ in range(34)]
    out = []
    for q in range(frames):
        t = q/frames
        go = 1-(1-t)**2.6
        heat = np.full((S, S), -1.0, np.float32)
        fire = max(0, 1-t/.62)
        for a, L, w, bend in rays:                               # 살짝 휘고 굵기가 고르지 않은 불꽃 혀
            u, v = x*math.cos(a)+y*1.10*math.sin(a), -x*math.sin(a)+y*1.10*math.cos(a)
            v = v+bend*u*u+.10*wob*u
            r1, r0 = (.20+.80*go)*L, max(0, (t-.16)/.6)*.95*L
            s_ = np.clip((u-r0)/max(r1-r0, 1e-3), 0, 1)
            wide = .105*w*(1-.55*t)*np.maximum(0, np.sin(pi*np.clip(s_*.86+.14, 0, 1)))**.8*(1-s_*.55)
            h = 1-np.abs(v)/np.maximum(wide, 1e-4)
            h = np.where((u > r0) & (u < r1) & (t < .82), h*(1.25-.75*s_)*(1.1-.7*t)+.25*wob, -1)
            heat = np.maximum(heat, h)
        core = (.30+.16*go)*fire**.7
        if core > .03:
            rad = np.hypot(x, y*1.15)+.16*wob
            heat = np.maximum(heat, np.where(rad > max(0, (t-.22)*1.2), 1.7*(1-rad/core), -1))
        im = np.zeros((S, S, 4), np.float32)
        lvl = np.clip((1-heat)*len(pal)*.92, 0, len(pal)-1).astype(int)
        g = heat > .04
        im[g, :3], im[g, 3] = pal[lvl][g], 1
        for a, d, w in sparks:                                   # 꼬리를 끌며 튀는 불똥
            if t < .08 or t > .55+.45*w/1.3:
                continue
            f = lambda z: (int(((d*z*math.cos(a))+1)/2*S), int(((d*z*.84*math.sin(a)+.16*z*z*t)+1)/2*S))
            tail = max(0, go-.16*(1-.5*t))
            pts = [f(tail+(go-tail)*i/6) for i in range(7)]
            for i in range(6):
                cv2.line(im, pts[i], pts[i+1], (*[float(c) for c in pal[min(7, 6-i+int(3*t))]], 1), thick((2+7*(i+1)/6)*w*(1-.55*t)), cv2.LINE_8)
            cv2.circle(im, pts[-1], thick(5.2*w*(1-.5*t)), (*[float(c) for c in pal[min(3, int(4*t))]], 1), -1)
        im[..., :3] *= im[..., 3:]
        al = cv2.resize(im[..., 3], (n, n), interpolation=cv2.INTER_AREA)
        rgb = cv2.resize(im[..., :3], (n, n), interpolation=cv2.INTER_AREA)/np.maximum(al, 1e-4)[..., None]
        al = np.where(al > .42, 1, 0).astype(np.float32)
        o = np.zeros((n, n, 4), np.float32)
        c = pal[((rgb[..., None, :]-pal[None, None])**2).sum(-1).argmin(-1)]
        o[..., :3], o[..., 3] = c*al[..., None], al
        out.append(o)
    return np.concatenate(out, 1)


def write(sheet, path):
    o = (sheet[..., [2, 1, 0, 3]]*255+.5).astype(np.uint8)
    cv2.imwrite(str(path), o, [cv2.IMWRITE_WEBP_QUALITY, 101] if str(path).endswith('webp') else [])


def main():
    out = __import__('pathlib').Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    write(burst(), out/'hit.png')
    write(burst(), ROOT/'public/img/city/hit.webp')
    if 'hit' in sys.argv:
        return
    reset(3)
    studio(sun=3.1, sky=.55, warm='#fff0d8', sundir=(-.55, -.55, .80), skycol=('#c3e0f4', '#fff1e0'))
    model()
    root = bpy.data.objects.new('축', None)
    bpy.context.scene.collection.objects.link(root)
    for ob in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        n = len(ob.data.vertices)
        co = np.empty(n*3, np.float32)
        ob.data.vertices.foreach_get('co', co)
        ob.data.attributes.new('P0', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
        ob.parent = root
    sc = bpy.context.scene
    cam = bpy.data.cameras.new('c')
    cam.type, cam.ortho_scale, cam.clip_end = 'ORTHO', SPAN, 200
    ob = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(ob)
    sc.camera = ob
    el = math.radians(24)
    ob.rotation_euler = (pi/2-el, 0, 0)
    c = Vector((1, 0, 0))*(.5-PIVOT[0])*SPAN+Vector((0, math.sin(el), math.cos(el)))*(PIVOT[1]-.5)*SPAN
    ob.location = c+Vector((0, -math.cos(el), math.sin(el)))*60
    r = sc.render
    r.engine, r.film_transparent = 'CYCLES', True
    r.resolution_x = r.resolution_y = DOT*CELL
    sc.cycles.samples, sc.cycles.use_denoising = 14, True
    sc.cycles.max_bounces = 4
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = 'Standard', 'Medium High Contrast', -.12
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'
    raw, cord = [], None
    for i in range(N):
        if cord:
            bpy.data.objects.remove(cord)
        cord = tassel(i/(N-1))
        cord.parent = root
        pose(root, i/(N-1))
        r.filepath = str(out/f'raw-{i}.png')
        bpy.ops.render.render(write_still=True)
        a = cv2.imread(r.filepath, cv2.IMREAD_UNCHANGED).astype(np.float32)[..., [2, 1, 0, 3]]/255
        a[..., :3] *= a[..., 3:4]
        raw.append(a)
    # 모든 동작이 함께 쓰는 색
    px = np.concatenate([cv2.resize(a, (DOT, DOT), interpolation=cv2.INTER_AREA).reshape(-1, 4) for a in raw])
    px = px[px[:, 3] > .95][:, :3]
    px = np.clip((px-.5)*1.12+.52, 0, 1).astype(np.float32)[::max(1, len(px)//90000)]
    cv2.setRNGSeed(3)
    _, _, pal = cv2.kmeans(px, 96, None, (3, 60, 1e-4), 4, cv2.KMEANS_PP_CENTERS)
    sheet = np.concatenate([dots(a, pal) for a in raw], 1)
    write(sheet, out/'hammer.png')
    write(sheet, ROOT/'public/img/city/hammer.webp')


if __name__ == '__main__':
    main()
