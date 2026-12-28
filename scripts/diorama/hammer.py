"""python hammer.py <작업 폴더> [미리보기]   집을 지을 때 내려치는 나무 메를 빚고, 휘두르는 동작을 도트로 옮긴다.

손잡이 끝을 축으로 돌아가는 메를 각도마다 3D로 찍은 뒤 화소 격자에 맞춰 줄이고, 색 수를 줄이고, 짙은 외곽선을 두른다.
그림을 돌려 쓰지 않으므로 어느 각도에서도 도트가 반듯하고 빛의 방향이 그대로다.
결과는 public/img/city/의 hammer.webp(가로로 10칸)와 hit.webp(때릴 때 튀는 불꽃 6칸)다. 칸의 크기와 손잡이 끝의 자리는 construction.js와 같아야 한다.
"""
import sys
import cv2
from clay import *

C = Clay
DOT, CELL, N = 96, 6, 10                                         # 한 칸의 도트 수, 찍을 때의 배율, 동작 수
SPAN = 5.0                                                       # 한 칸에 담는 넓이
PIVOT = (.80, .74)                                               # 손잡이 끝이 놓이는 자리(칸의 비율)
ROOT = __import__('pathlib').Path(__file__).resolve().parents[2]
WOOD, DARK, GOLD, RED, IRON, TEAL = '#bb7440', '#7d4522', '#ffc23a', '#dc3a30', '#93a2ba', '#1f8f86'
INK = (.20, .09, .13)
L = -2.45                                                        # 머리의 자리


def model():
    """손잡이 끝이 원점, 머리는 왼쪽(-X), 때리는 면은 아래(-Z)."""
    wood = glaze('wood', .42, .5, .1, bump=.35, bscale=7)
    shiny = glaze('gold', .20, .9, .0, bump=.05, metal=.5, dirt=.3)
    steel = glaze('steel', .24, .8, .0, bump=.14, bscale=6, metal=.45, dirt=.35)
    cloth = glaze('cloth', .7, .1, .1, felt=.5, bump=.3, bscale=14)
    # 머리: 허리가 잘록하고 두 끝이 나팔처럼 벌어진 통나무 메
    g = C(.05, .020, 4)
    g.add(C.spun((L, 0, 0), [(-.86, .60), (-.62, .56), (-.34, .52), (0, .555), (.34, .52), (.62, .56), (.86, .60)]), WOOD)
    for i in range(10):                                          # 나뭇결
        a = i*2*pi/10+.2
        g.dab(C.rope([(L+.56*math.cos(a+.12*math.sin(3*z+i)), .56*math.sin(a+.12*math.sin(3*z+i)), z) for z in np.linspace(-.4, .4, 7)], .028), DARK, .035)
    for z in (-.64, .64):                                        # 청록 단청 띠
        g.dab(C.brick((L, 0, z), (.8, .8, .15), .02), TEAL, .02)
    g.bake(.026, wood)
    # 쇠를 씌운 두 끝: 모서리가 닳아 둥글다
    for q in (-1, 1):
        s = C(.06, .022, 5+q)
        s.add(C.spun((L, 0, q*.98-.20), [(0, .55), (.06, .66), (.20, .70), (.34, .66), (.40, .52)]), IRON)
        for r, c, w in ((.60, '#6d7d9a', .022), (.655, '#e6eefa', .030)):  # 닳아서 반짝이는 가장자리와 안쪽 홈
            s.dab(C.hoop((L, 0, q*(1.15 if r < .62 else 1.06)), r, w+.03), c, .03)
        for k in range(6):                                       # 두드린 자국
            a = k*2.4+q
            s.dab(C.ell((L+.69*math.cos(a), .69*math.sin(a), q*(.93+.05*math.sin(5*a))), (.10, .10, .05)), '#74859f', .04)
        s.bake(.028, steel)
        # 때리는 면에 돋을새김한 소용돌이 구름
        w = C(.03, .004, 15+q)
        for m in range(3):
            o = m*2*pi/3+.5
            cx, cy = .23*math.cos(o), .23*math.sin(o)
            w.add(C.rope([(L+cx+(.04+.028*j)*math.cos(o+pi+j*.62), cy+(.04+.028*j)*math.sin(o+pi+j*.62), q*1.175) for j in range(8)], .045), GOLD)
        w.add(C.ell((L, 0, q*1.17), (.09, .09, .06)), '#ffd968', .02)
        w.bake(.020, shiny)
    b = C(.035, .008, 7)
    for z in (-.80, -.49, .49, .80):                             # 금테
        b.add(C.hoop((L, 0, z), .625 if abs(z) > .7 else .545, .072 if abs(z) > .7 else .055), GOLD)
    for z in (-.645, .645):                                      # 단청 띠 위의 금 구슬
        for k in range(9):
            a = k*2*pi/9+.35
            b.add(C.ell((L+.575*math.cos(a), .575*math.sin(a), z), .062), '#ffd968', .01)
    # 머리 끝의 불꽃 모양 금장식
    b.add(C.ell((L-.60, 0, 0), (.16, .24, .24)), GOLD)
    b.add(C.rope([(L-.66, 0, 0), (L-.86, 0, .07), (L-1.03, 0, .02), (L-1.16, 0, .10)], [.18, .15, .09, .03]), '#ffd152', .06)
    for q in (-1, 1):
        b.add(C.rope([(L-.62, 0, q*.10), (L-.80, 0, q*.27), (L-.93, 0, q*.27)], [.12, .085, .03]), GOLD, .05)
    # 앞면의 연꽃 장식
    for k in range(8):
        a = pi/2+k*pi/4
        b.add(C.ell((L+.03+.235*math.cos(a), -.545, .235*math.sin(a)), (.115, .08, .115)), GOLD, .02)
    b.add(C.hoop((L+.03, -.60, 0), .155, .045, (pi/2, 0, 0)), '#ffe08a', .01)
    # 손잡이 끝의 금 뭉치와 고리
    b.add(C.ell((.03, 0, 0), (.19, .205, .205)), GOLD)
    b.add(C.hoop((-.18, 0, 0), .12, .058, (0, pi/2, 0)), '#ffd968', .02)
    b.add(C.hoop((-1.42, 0, .045), .155, .062, (0, pi/2, 0)), '#ffd968', .02)
    b.bake(.022, shiny)
    e = C(.02, 0)
    e.add(C.ell((L+.03, -.625, 0), (.135, .085, .135)), '#ff3636')
    e.bake(.016, glaze('gem', .06, 1.0, .2, bump=0, dirt=0, glow=.35))
    # 살짝 휜 손잡이와 붉은 가죽끈
    bend = lambda x: .07*math.sin(x/L*pi)
    h = C(.05, .012, 8)
    h.add(C.rope([(x, 0, bend(x)) for x in np.linspace(L+.3, -.05, 10)], [.165, .150, .140, .132, .126, .124, .126, .132, .138, .142]), '#a9622f')
    h.bake(.024, wood)
    t = C(.03, .004, 9)
    t.add(C.rope([(-.26-1.08*u, .139*math.cos(u*2*pi*7), bend(-.26-1.08*u)+.139*math.sin(u*2*pi*7)) for u in np.linspace(0, 1, 90)], .054), RED)
    t.bake(.020, cloth)


def tassel(a):
    """손잡이 끝에 매단 붉은 술. 메가 움직이는 동안 뒤로 흩날린다."""
    cloth = glaze('cloth', .7, .1, .1, felt=.5, bump=.3, bscale=14)
    g = C(.05, .006, 12)
    s = .55*math.sin(a*pi)
    x0, z0 = .16, -.12
    g.add(C.rope([(x0, 0, z0), (x0+.10+.10*s, 0, z0-.16)], .035), '#ffd968')
    x, z = x0+.10+.10*s, z0-.22
    g.add(C.ell((x, 0, z), .105), '#ffc23a', .02)
    for k in range(5):
        q = (k-2)*.055
        g.add(C.rope([(x+q*.6, 0, z-.05), (x+q*1.5+.20*s, 0, z-.26), (x+q*2.0+.46*s, 0, z-.46+.12*s)], [.055, .060, .038]), ('#b3202a', RED, '#ff6a58', RED, '#b3202a')[k], .01)
    return g.bake(.022, cloth)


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


def burst(n=64, frames=6):
    """메가 닿을 때 터지는 불꽃. 삐죽한 별이 부풀었다가 고리로 흩어진다."""
    rr = random.Random(5)
    y, x = np.mgrid[0:n, 0:n]+.5-n/2
    r, th = np.hypot(x, y*1.12)/(n/2), np.arctan2(y, x)
    pts = 11
    k = [rr.uniform(.62, 1) for _ in range(pts)]
    u = (th/(2*pi)+.5)*pts
    i = np.floor(u).astype(int) % pts
    f = np.abs(u-np.floor(u)-.5)*2                               # 0은 뾰족한 끝, 1은 골
    tip = np.array(k)[i]
    out = []
    cols = [(1, .99, .90), (1, .86, .36), (.98, .55, .16), (.80, .27, .16)]
    for q in range(frames):
        t = q/(frames-1)
        R = .34+.62*(1-(1-t)**2.4)
        edge = R*(tip*(1-f)**1.35+.40*f+.06)
        hole = max(0, (t-.30)/.70)**.8*R*.86*(tip*.55+.40)
        o = np.zeros((n, n, 4), np.float32)
        e = r/np.maximum(edge, 1e-3)
        body = (e < 1) & (r > hole)
        lvl = np.clip((e-(.42-.30*t))/(.58+.2*t)*3.4, 0, 3).astype(int)
        for c in range(4):
            o[body & (lvl == c)] = (*cols[c], 1)
        for j in range(12):                                      # 튀는 부스러기
            a, w = rr.uniform(0, 2*pi), rr.uniform(.55, 1.0)
            px, py = n/2+math.cos(a)*w*n*.47*(.35+.65*t), n/2+math.sin(a)*w*n*.42*(.35+.65*t)+t*t*n*.07
            z = 1 if t > .6 else 2
            if t > .12:
                o[int(py):int(py)+z, int(px):int(px)+z] = (*cols[1+j % 2], 1)
        out.append(o)
    return np.concatenate(out, 1)


def write(sheet, path):
    o = (sheet[..., [2, 1, 0, 3]]*255+.5).astype(np.uint8)
    cv2.imwrite(str(path), o, [cv2.IMWRITE_WEBP_QUALITY, 101] if str(path).endswith('webp') else [])


def main():
    out = __import__('pathlib').Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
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
    sc.cycles.samples, sc.cycles.use_denoising = 24, True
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
    px = np.clip((px-.5)*1.12+.52, 0, 1).astype(np.float32)
    cv2.setRNGSeed(3)
    _, _, pal = cv2.kmeans(px, 34, None, (3, 60, 1e-4), 4, cv2.KMEANS_PP_CENTERS)
    sheet = np.concatenate([dots(a, pal) for a in raw], 1)
    write(sheet, out/'hammer.png')
    write(sheet, ROOT/'public/img/city/hammer.webp')
    write(burst(), out/'hit.png')
    write(burst(), ROOT/'public/img/city/hit.webp')


if __name__ == '__main__':
    main()
