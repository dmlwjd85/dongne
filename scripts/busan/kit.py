"""부산편 미니어처 공구함 (Blender, `pip install bpy`).

장면은 칸 윗면을 기준으로 X 오른쪽 · Y 안쪽 · Z 위로 짓는다. 한 칸은 X -5~5, Y -5.18~5.18.
finish()가 모든 점을 판의 기울기에 맞춰 옮기므로, 여기서 바로 세운 건물은 게임 칸 위에서도 바로 선다.
"""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector, noise

TH = math.atan(.21)
EL = math.asin(.777)          # 내려다보는 각도 약 51도
PX = 35.0                     # 스프라이트(468x576)에서 1단위
CE, SE = math.cos(EL), math.sin(EL)
UP = 1.28                     # 앞모습이 잘 보이게 키를 조금 더 세운다
SKEW = Matrix(((math.cos(TH), SE*math.sin(TH), 0, 0),
               (-math.sin(TH)/SE, math.cos(TH), 0, 0),
               (0, 0, UP, 0), (0, 0, 0, 1)))
rng = random.Random(7)


def reset(seed=7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    rng.seed(seed)


# ------------------------------------------------------------------ 재질
MATS = {}


def hexc(h, a=1.0):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c*2 for c in h)
    v = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in v) + (a,)


def coords(nt):
    """기울이기 전의 자리. finish()가 점마다 적어 둔다. 벽돌과 널의 결을 곧게 입힐 때 쓴다."""
    n = nt.nodes.new('ShaderNodeAttribute')
    n.attribute_name = 'P0'
    return n.outputs['Vector']


def aged(nt, col, edge=.32, dirt=.62, dist=.42):
    """틈은 짙게, 모서리는 밝게. 작은 그림에서도 부품이 또렷이 갈라져 보이게 한다."""
    L = nt.links.new
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.samples = 6
    ao.inputs['Distance'].default_value = dist
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = .30
    r.color_ramp.elements[1].position = .86
    r.color_ramp.elements[0].color = (1-dirt, 1-dirt*1.06, 1-dirt*.98, 1)
    r.color_ramp.elements[1].color = (1, 1, 1, 1)
    L(ao.outputs['AO'], r.inputs['Fac'])
    mu = nt.nodes.new('ShaderNodeMix')
    mu.data_type = 'RGBA'
    mu.blend_type = 'MULTIPLY'
    mu.inputs[0].default_value = 1
    L(col, mu.inputs[6])
    L(r.outputs['Color'], mu.inputs[7])
    if not edge:
        return mu.outputs[2]
    bv = nt.nodes.new('ShaderNodeBevel')
    bv.samples = 4
    bv.inputs['Radius'].default_value = .035
    ge = nt.nodes.new('ShaderNodeNewGeometry')
    dt = nt.nodes.new('ShaderNodeVectorMath')
    dt.operation = 'DOT_PRODUCT'
    L(bv.outputs['Normal'], dt.inputs[0])
    L(ge.outputs['Normal'], dt.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = .985
    mr.inputs['From Max'].default_value = .86
    mr.inputs['To Max'].default_value = edge
    L(dt.outputs['Value'], mr.inputs['Value'])
    gate = nt.nodes.new('ShaderNodeMath')      # 안쪽 구석은 밝히지 않는다
    gate.operation = 'MULTIPLY'
    L(mr.outputs[0], gate.inputs[0])
    L(ao.outputs['AO'], gate.inputs[1])
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = 'SCREEN'
    L(gate.outputs[0], mx.inputs[0])
    L(mu.outputs[2], mx.inputs[6])
    mx.inputs[7].default_value = (.75, .72, .66, 1)
    return mx.outputs[2]


def bumped(nt, b, fac, strength=.4, distance=.05):
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = distance
    nt.links.new(fac, bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])


def noise_node(nt, vec, scale, detail=5, distortion=0.0):
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Distortion'].default_value = distortion
    if vec:
        nt.links.new(vec, n.inputs['Vector'])
    return n.outputs['Fac']


def ramp(nt, fac, *stops):
    r = nt.nodes.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for k, (p, c) in zip(e, stops):
        k.position = p
        k.color = hexc(c) if isinstance(c, str) else (*c[:3], 1)
    nt.links.new(fac, r.inputs['Fac'])
    return r.outputs['Color']


def mixc(nt, fac, a, b, kind='MIX'):
    m = nt.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    m.blend_type = kind
    for sock, v in ((0, fac), (6, a), (7, b)):
        if hasattr(v, 'is_output'):
            nt.links.new(v, m.inputs[sock])
        else:
            m.inputs[sock].default_value = v if sock == 0 else (hexc(v) if isinstance(v, str) else v)
    return m.outputs[2]


def blank_mat(name, rough=.7, spec=.35, coat=0.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Metallic'].default_value = metal
    return m, m.node_tree, b


def mat(color, rough=.62, metal=0.0, vary=.16, scale=3.0, bump=0.0, bscale=18.0, glow=0.0, coat=0.0, name=None, alpha=1.0, spec=.4, edge=.3, dirt=.6):
    if scale == 3 and bscale == 40:      # 잔디: 형광빛이 돌지 않게 살짝 가라앉힌다
        r, g, b = (int(color[i:i+2], 16) for i in (1, 3, 5))
        m = (r+g+b)/3
        color = '#%02x%02x%02x' % tuple(int((c+(m-c)*.08)*1.0) for c in (r, g, b))
    key = (color, rough, metal, vary, scale, bump, bscale, glow, coat, alpha, name, edge, dirt)
    if key in MATS:
        return MATS[key]
    m, nt, b = blank_mat(name or color, rough, spec, coat, metal)
    base = tuple(min(c, .80) for c in hexc(color)[:3]) + (1,)   # 흰색이 날아가지 않게
    co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    if vary:
        col = ramp(nt, noise_node(nt, co, scale), (.32, tuple(c*(1-vary) for c in base[:3])), (.68, tuple(min(1, c*(1+vary)+vary*.02) for c in base[:3])))
    else:
        n = nt.nodes.new('ShaderNodeRGB')
        n.outputs[0].default_value = base
        col = n.outputs[0]
    if bump:
        bumped(nt, b, noise_node(nt, co, bscale, 4), bump, .06)
    if glow:
        b.inputs['Emission Color'].default_value = base
        b.inputs['Emission Strength'].default_value = min(glow, .55+glow*.12)
    else:
        col = aged(nt, col, edge, dirt)
    nt.links.new(col, b.inputs['Base Color'])
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    MATS[key] = m
    return m


def water(deep='#0a5f8c', shallow='#2fc3c9', scale=1.0, name='sea', foam=.0, bump=.35):
    key = ('water', deep, shallow, scale, foam, bump)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = .16
    b.inputs['Specular IOR Level'].default_value = .5
    co = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.7*scale, 1.5*scale, 1*scale)
    L(co.outputs['Object'], mp.inputs['Vector'])
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = .55
    n.inputs['Detail'].default_value = 6
    n.inputs['Distortion'].default_value = .5
    L(mp.outputs['Vector'], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position = .34
    r.color_ramp.elements[1].position = .66
    r.color_ramp.elements[0].color = hexc(deep)
    r.color_ramp.elements[1].color = hexc(shallow)
    L(n.outputs['Fac'], r.inputs['Fac'])
    w = nt.nodes.new('ShaderNodeTexNoise')
    w.inputs['Scale'].default_value = 3.4
    w.inputs['Detail'].default_value = 5
    w.inputs['Distortion'].default_value = 1.1
    L(mp.outputs['Vector'], w.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = .25
    L(w.outputs['Fac'], bp.inputs['Height'])
    L(bp.outputs['Normal'], b.inputs['Normal'])
    # 잔물결 마루의 밝은 줄
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = .60 - foam*.12
    cr.color_ramp.elements[1].position = .68 - foam*.10
    L(w.outputs['Fac'], cr.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    L(cr.outputs['Color'], mx.inputs[0])
    L(r.outputs['Color'], mx.inputs[6])
    mx.inputs[7].default_value = hexc('#d8fbf6') if foam else hexc('#7fe0dd')
    L(mx.outputs[2], b.inputs['Base Color'])
    MATS[key] = m
    return m


# ------------------------------------------------------------------ 기본 도형
def link(me, material=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    if material:
        me.materials.append(material)
    ob.location = loc
    ob.rotation_euler = rot
    if smooth:
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    return ob


def from_bm(bm, material, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new('m')
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return link(me, material, loc, rot, smooth)


def bevel(ob, w=.03, seg=2):
    if w > 0:
        m = ob.modifiers.new('b', 'BEVEL')
        m.width = w
        m.segments = seg
        m.limit_method = 'ANGLE'
        m.angle_limit = .7
    return ob


def box(x, y, z, w, d, h, m, b=.03, rz=0.0, rx=0.0, ry=0.0):
    """바닥 한가운데가 (x,y,z)인 상자."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((w, d, h, 1)) , verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, h/2), verts=bm.verts)
    return bevel(from_bm(bm, m, (x, y, z), (rx, ry, rz)), min(b, w*.3, d*.3, h*.3))


def cyl(x, y, z, r, h, m, r2=None, n=24, rot=(0, 0, 0), b=0.0, smooth=True, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h/2), verts=bm.verts)
    ob = from_bm(bm, m, (x, y, z), rot)
    for p in ob.data.polygons:
        p.use_smooth = smooth and abs(p.normal.z) < .95
    return bevel(ob, b)


def ball(x, y, z, r, m, sx=1, sy=1, sz=1, sub=3, rough=0.0, seed=0, freq=1.6, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    if rough:
        off = Vector((seed*3.1, seed*1.7, seed*.9))
        for v in bm.verts:
            v.co *= 1 + rough*(noise.noise(v.co*freq+off) + .5*noise.noise(v.co*freq*2.7+off))
    bmesh.ops.transform(bm, matrix=Matrix.Diagonal((r*sx, r*sy, r*sz, 1)), verts=bm.verts)
    return from_bm(bm, m, (x, y, z), rot, smooth=sub > 2 or not rough)


def beam(a, b, r, m, n=8, r2=None):
    a, b = Vector(a), Vector(b)
    v = b-a
    q = v.to_track_quat('Z', 'Y').to_euler()
    return cyl(a.x, a.y, a.z, r, v.length, m, r2=r2, n=n, rot=q)


def tube(points, r, m, closed=False, res=2, smooth=True, flat=None):
    cu = bpy.data.curves.new('t', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = res
    s = cu.splines.new('NURBS' if smooth else 'POLY')
    s.points.add(len(points)-1)
    for p, q in zip(s.points, points):
        p.co = (*q, 1)
    s.use_cyclic_u = closed
    if smooth:
        s.order_u = 3
        s.use_endpoint_u = True
        s.resolution_u = 6
    ob = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(m)
    return ob


def prism(pts, z, h, m, b=.03, top=None):
    """(x,y) 윤곽을 위로 뽑는다. top은 윗면 재질."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, y in pts]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.z > 0:
        f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    up = [v for v in ext['geom'] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, h), verts=up)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = from_bm(bm, m)
    if top:
        ob.data.materials.append(top)
        for p in ob.data.polygons:
            if p.normal.z > .9:
                p.material_index = 1
    return bevel(ob, b)


def surface(fn, nu, nv, m, thick=0.0, smooth=True, uv=(0, 1, 0, 1)):
    """fn(u,v)->(x,y,z) 격자 면."""
    bm = bmesh.new()
    g = [[bm.verts.new(fn(uv[0]+(uv[1]-uv[0])*i/nu, uv[2]+(uv[3]-uv[2])*j/nv)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = from_bm(bm, m, smooth=smooth)
    if thick:
        s = ob.modifiers.new('s', 'SOLIDIFY')
        s.thickness = thick
        s.offset = 0
    return ob


def rounded(w, d, r, n=8, ox=0, oy=0):
    out = []
    for cx, cy, a0 in ((w/2-r, d/2-r, 0), (-w/2+r, d/2-r, 90), (-w/2+r, -d/2+r, 180), (w/2-r, -d/2+r, 270)):
        for i in range(n+1):
            a = math.radians(a0+90*i/n)
            out.append((ox+cx+r*math.cos(a), oy+cy+r*math.sin(a)))
    return out


# ------------------------------------------------------------------ 칸 받침
W, D = 10.0, 282/(PX*SE)
ZP = PX*CE*UP                 # 높이 1단위의 화소


def plate(z0, z1, inset, m, b=.04):
    return prism(rounded(W-2*inset, D-2*inset*1.28, 1.0-inset*.5, 12), z0, z1-z0, m, b)


def ring(z, inset, width, h, m, b=.04):
    """윗면 테두리 고리."""
    a = rounded(W-2*inset, D-2*inset*1.28, 1.0-inset*.5, 12)
    c = rounded(W-2*(inset+width), D-2*(inset+width)*1.28, max(.2, 1.0-(inset+width)*.5), 12)
    bm = bmesh.new()
    n = len(a)
    rows = [[bm.verts.new((*p, zz)) for p in pts] for pts, zz in ((a, z), (a, z+h), (c, z+h), (c, z))]
    for k in range(4):
        r0, r1 = rows[k], rows[(k+1) % 4]
        for i in range(n):
            bm.faces.new((r0[i], r0[(i+1) % n], r1[(i+1) % n], r1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bevel(from_bm(bm, m), b, 3)


def plinth(depth_px=43, crown=False):
    """남색 뱃전에 흰 파도 띠를 두른 부산 받침. 윗면 테두리는 다른 고장과 같은 자리."""
    H = depth_px/ZP
    navy = mat('#0b2350', .42, vary=.1, coat=.15)
    white = mat('#f4f7f5', .35, vary=.04, coat=.4)
    gold = mat('#f2b83f', .32, metal=.45, vary=.05, coat=.3)
    aqua = mat('#0f96b5', .4, vary=.08, coat=.15)
    coral = mat('#ee5438', .4, vary=.06, coat=.15)
    plate(-H, -H+.16, 0, navy)
    plate(-H+.16, -H+.27, -.03, gold, .03)
    plate(-H+.27, -.52, 0.02, navy)
    plate(-.52, -.43, -.03, white, .03)
    plate(-.43, -.2, .0, coral if crown else aqua)
    ring(-.2, -.03, .19, .26, gold if crown else white, .05)
    ring(-.2, .16, .12, .22, navy, .03)
    # 앞면의 파도 무늬
    band = (-H+.27+-.52)/2
    amp = min(.2, (H-.79)*.42)
    y = -D/2-.02
    n = 9
    for i in range(n):
        x0 = -4.15+i*8.3/n
        w = 8.3/n
        pts = [(x0+w*t, y, band+amp*math.sin(t*math.pi)*1.0-amp*.45) for t in (0, .15, .3, .5, .7, .85, 1)]
        tube(pts, .045, white, smooth=True)
        pts = [(x0+w*(.25+.5*t), y, band+amp*math.sin(t*math.pi)*.55-amp*.5) for t in (0, .25, .5, .75, 1)]
        tube(pts, .035, aqua, smooth=True)


NOFLOOR = False                 # 인쇄면과 지도 그림에는 바닥 없이 건물만


def floor(m, z=0.0, h=.4, inset=.2):
    if NOFLOOR:
        return None
    return plate(z-h, z, inset, m, 0)


def clip_xy(x, y, inset=.5):
    return abs(x) < W/2-inset and abs(y) < D/2-inset*1.28


# ------------------------------------------------------------------ 식물 · 바위 · 소품
def rock(x, y, z, r, seed=1, m=None, sz=.7):
    return ball(x, y, z, r, m or mat('#8b8478', .9, vary=.28, scale=2.2, bump=.8, bscale=5), 1, .85, sz, sub=3, rough=.42, seed=seed, freq=1.3)


GREENS = ('#3f7a3a', '#4f9140', '#6aa84b', '#2f6636')


def bush(x, y, z, r, seed=1, color=None, flowers=None):
    c = color or GREENS[seed % 4]
    ball(x, y, z+r*.4, r, mat(c, .85, vary=.3, scale=6, bump=1, bscale=14), 1, 1, .75, sub=4, rough=.3, seed=seed, freq=3.2)
    if flowers:
        rr = random.Random(seed)
        for _ in range(int(16*r+8)):
            a, e = rr.uniform(0, 6.28), rr.uniform(.25, 1.4)
            ball(x+r*.98*math.cos(a)*math.cos(e), y+r*.98*math.sin(a)*math.cos(e), z+r*.4+r*.76*math.sin(e), .055+r*.03, mat(flowers, .6, vary=.08), sub=1)


def tree(x, y, z, h, seed=1, color=None, flowers=None):
    trunk = mat('#7a5537', .9, vary=.25, bump=.6)
    cyl(x, y, z, h*.06, h*.55, trunk, r2=h*.04, n=8)
    c = color or GREENS[seed % 3]
    m = mat(c, .85, vary=.32, scale=5, bump=1, bscale=11)
    rr = random.Random(seed)
    for k in range(6):
        a = k*1.05+rr.random()
        rad = h*.17 if k else 0
        ball(x+rad*math.cos(a), y+rad*math.sin(a), z+h*(.62+.09*rr.random()+(.12 if not k else 0)), h*(.2+.05*rr.random()), m, 1, 1, .85, sub=4, rough=.28, seed=seed*7+k, freq=3)
    if flowers:
        for _ in range(46):
            a, e = rr.uniform(0, 6.28), rr.uniform(-.2, 1.5)
            ball(x+h*.33*math.cos(a)*math.cos(e), y+h*.33*math.sin(a)*math.cos(e), z+h*.68+h*.27*math.sin(e), h*.032, mat(flowers, .6, vary=.05), sub=1)


def pine(x, y, z, h, seed=1, lean=.18):
    """바닷가 해송: 휜 줄기에 납작한 솔 구름."""
    trunk = mat('#8a5a3c', .9, vary=.3, bump=.8, bscale=10)
    rr = random.Random(seed)
    s = 1 if rr.random() < .5 else -1
    pts = [(x, y, z), (x+s*lean*h*.5, y+.02*h, z+h*.32), (x+s*lean*h*.3, y+.05*h, z+h*.62), (x+s*lean*h*.9, y+.05*h, z+h*.92)]
    tube(pts, h*.045, trunk)
    m = mat('#2f6d45', .88, vary=.34, scale=6, bump=1, bscale=16)
    m2 = mat('#4a8a4d', .88, vary=.3, scale=6, bump=1, bscale=16)
    for k, (dx, dy, dz, r) in enumerate([(lean*s*.8, .05, .98, .3), (-s*.3, -.02, .70, .25), (s*.42, .02, .74, .24), (s*.05, .12, .84, .24), (-s*.06, -.16, .52, .2)]):
        if dz < .9:
            beam((x+s*lean*h*.35, y, z+h*(dz-.12)), (x+dx*h, y+dy*h, z+h*dz), h*.022, trunk)
        ball(x+dx*h, y+dy*h, z+dz*h, r*h, m if k % 2 else m2, 1.15, 1, .3, sub=4, rough=.34, seed=seed*5+k, freq=3.6)


def palm(x, y, z, h, seed=1):
    trunk = mat('#a07a52', .9, vary=.3, bump=.8, bscale=20)
    rr = random.Random(seed)
    lx = rr.uniform(-.12, .12)*h
    tube([(x, y, z), (x+lx*.3, y, z+h*.5), (x+lx, y, z+h)], h*.035, trunk)
    leaf = mat('#3c8f46', .6, vary=.25, scale=4)
    for k in range(11):
        a = k*2*math.pi/11+rr.random()*.3
        L = h*.42*(1 if k % 2 else .86)
        up = .16 if k % 2 else .3

        def fn(u, v, a=a, L=L, up=up):
            r = u*L
            w = (v-.5)*h*.13*math.sin(math.pi*min(1, u*.92+.1))
            zz = z+h+h*(up*u-.62*u*u)-abs(v-.5)*h*.05
            return (x+lx+r*math.cos(a)-w*math.sin(a), y+r*math.sin(a)+w*math.cos(a), zz)
        surface(fn, 8, 2, leaf, .012)


def parasol(x, y, z, r, c1='#ffffff', c2='#ef5d4c', tilt=0.0, h=None):
    h = h or r*1.55
    beam((x, y, z), (x+tilt*.4, y, z+h), r*.045, mat('#f3efe4', .5, vary=0))
    n = 8
    for k in range(n):
        a0, a1 = 2*math.pi*k/n, 2*math.pi*(k+1)/n
        m = mat(c1 if k % 2 else c2, .6, vary=.05)

        def fn(u, v, a0=a0, a1=a1):
            a = a0+(a1-a0)*v
            rr = r*u
            dz = -r*.46*u**1.7 - r*.05*math.sin(math.pi*v)*0
            return (x+tilt*.4+rr*math.cos(a), y+rr*math.sin(a), z+h+r*.12+dz)
        surface(fn, 6, 4, m, .02)
    ball(x+tilt*.4, y, z+h+r*.15, r*.07, mat('#f3efe4', .4, vary=0), sub=2)


def person(x, y, z, s=.42, shirt='#ef6a4e', pants='#2f4f86', skin='#f2c39b', hair='#3a2a22', hat=None):
    cyl(x, y, z, s*.17, s*.42, mat(pants, .7, vary=.05), r2=s*.2, n=10)
    cyl(x, y, z+s*.4, s*.24, s*.48, mat(shirt, .7, vary=.05), r2=s*.14, n=10)
    ball(x, y, z+s*1.06, s*.21, mat(skin, .6, vary=.02), sub=2)
    ball(x, y+s*.05, z+s*1.13, s*.21, mat(hat or hair, .7, vary=.05), sub=2)


def gull(x, y, z, s=.5, rz=0.0, fly=True):
    if fly:
        rz = -1.25+.3*rz           # 날개가 화면에서 양옆으로 펼쳐지게
    w, g, o = mat('#fbfcfa', .6, vary=.03), mat('#9aa7b1', .6, vary=.05), mat('#f2a33a', .5, vary=0)
    c, sn = math.cos(rz), math.sin(rz)

    def P(a, b, h):
        return (x+a*c-b*sn, y+a*sn+b*c, z+h)
    ball(*P(0, 0, 0), s*.2, w, 2.1, 1, .95, sub=2, rot=(0, 0, rz))
    ball(*P(s*.42, 0, s*.1), s*.15, w, sub=2)
    beam(P(s*.52, 0, s*.09), P(s*.7, 0, s*.04), s*.05, o, r2=.005)
    for side in (1, -1):
        if fly:
            def fn(u, v, side=side):
                b = side*u*s*1.25
                a = (v-.5)*s*.34*(1-u*.75)-u*u*s*.28
                h = s*(.5*math.sin(u*math.pi*.62))
                return P(a, b, h+s*.06)
            surface(fn, 8, 2, g, s*.035)
            ball(*fn(1, .5), s*.05, mat('#26313a', .6, vary=0), sub=1)
        else:
            ball(*P(-s*.06, side*s*.13, s*.05), s*.17, g, 1.9, .5, .7, sub=2, rot=(0, 0, rz))
            beam(P(0, side*s*.06, -s*.12), P(0, side*s*.06, -s*.34), s*.02, o)


def lamp(x, y, z, h=1.0, color='#ffd98a', glow=6):
    beam((x, y, z), (x, y, z+h), h*.03, mat('#25425f', .4, metal=.4, vary=0))
    ball(x, y, z+h+h*.06, h*.09, mat(color, .4, vary=0, glow=glow), sub=2)


def buoy(x, y, z, r=.16, c='#ee4d3a'):
    ball(x, y, z, r, mat(c, .35, vary=.03, coat=.4), sub=3)
    cyl(x, y, z+r*.7, r*.25, r*.6, mat('#fff7df', .4, vary=0), n=10)


def boat(x, y, z, L=1.8, rz=0.0, hull='#f6f7f3', stripe='#1c67b5', cabin='#ffffff', mast=False, sail=None):
    R = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    before = set(bpy.data.objects)
    B = L*.3

    def side(u, v):
        t = u*2-1
        w = B/2*(1-max(0, t)**2.6)*(1-.12*max(0, -t))
        a = (v-.5)*math.pi
        return (t*L/2*(1+.1*math.cos(a)*(t > 0)), w*math.sin(a)*(1.0), -L*.12*math.cos(a)+L*.03*max(0, t)**2)
    surface(side, 14, 8, mat(hull, .35, vary=.04, coat=.4), .02)
    pts = [(side(i/14, 0)[0], side(i/14, 0)[1], side(i/14, 0)[2]) for i in range(15)] + [(side(i/14, 1)[0], side(i/14, 1)[1], side(i/14, 1)[2]) for i in range(14, -1, -1)]
    tube(pts, L*.022, mat(stripe, .4, vary=0), closed=True, smooth=False)
    prism([(p[0]*.95, p[1]*.9) for p in pts], L*-.02, .02, mat('#c99a63', .7, vary=.15, scale=9), 0)
    if cabin:
        box(-L*.1, 0, 0, L*.3, B*.55, L*.17, mat(cabin, .45, vary=.03), .03)
        box(-L*.1, 0, L*.085, L*.31, B*.57, L*.045, mat('#234b6b', .2, vary=0), .01)
        box(-L*.1, 0, L*.17, L*.36, B*.68, L*.025, mat(stripe, .5, vary=0), .01)
    if mast:
        beam((L*.08, 0, 0), (L*.08, 0, L*.8 if sail else L*.45), L*.014, mat('#f0ead8', .5, vary=0))
    if sail:
        def fn(u, v):
            return (L*.06-(1-u)*L*.42*v - .0, L*.07*math.sin(math.pi*v)*(1-u), L*(.1+.68*u))
        surface(fn, 8, 6, mat(sail, .6, vary=.03), .012)

        def jib(u, v):
            return (L*.1+(1-u)*L*.36*v, L*.05*math.sin(math.pi*v)*(1-u), L*(.08+.55*u))
        surface(jib, 8, 6, mat('#ffffff', .6, vary=.03), .012)
    for ob in set(bpy.data.objects)-before:
        ob.matrix_world = R @ ob.matrix_basis


def container(x, y, z, L=1.0, c='#e4572e', rz=0.0, w=.42, h=.44):
    m = mat(c, .5, vary=.08, scale=5)
    before = set(bpy.data.objects)
    box(0, 0, 0, L, w, h, m, .015)
    n = int(L/.09)
    dark = mat(c, .6, vary=.3, scale=2)
    for i in range(1, n):
        for s in (-1, 1):
            box(-L/2+i*L/n, s*w/2, h*.08, L/n*.45, .025, h*.84, dark, 0)
    for i in (-1, 1):
        for s in (-1, 1):
            box(i*(L/2-.03), s*(w/2-.02), 0, .06, .06, h+.01, m, 0)
    R = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    for ob in set(bpy.data.objects)-before:
        ob.matrix_world = R @ ob.matrix_basis


def group(R):
    """with group(행렬): 안에서 지은 것을 한꺼번에 옮긴다."""
    class G:
        def __enter__(self):
            self.before = set(bpy.data.objects)

        def __exit__(self, *a):
            bpy.context.view_layer.update()
            for ob in set(bpy.data.objects)-self.before:
                ob.matrix_world = R @ ob.matrix_basis
    return G()


def at(x, y, z=0, rz=0.0, s=1.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4)


# ------------------------------------------------------------------ 기와지붕
def hanok_roof(x, y, z, w, d, h, tile='#4c5661', ridge='#dfe3e0', gable=.55, lift=.16, over=.3, under='#a8452f', rows=None):
    """팔작지붕. w는 X, d는 Y 방향 처마 길이."""
    m = mat(tile, .7, vary=.2, scale=4, bump=.4, bscale=12)
    md = mat(tile, .75, vary=.35, scale=3)
    rd = mat(ridge, .7, vary=.08)
    un = mat(under, .7, vary=.1)
    W2, D2 = w/2+over, d/2+over
    g = W2-gable*D2*.9            # 합각까지의 X

    def eave(t):                  # 처마 끝이 들리는 정도
        return lift*abs(t)**3

    def front(s):
        def fn(u, v):             # u: -1..1 X, v: 0 처마 ~ 1 용마루
            half = W2+(g-W2)*min(1, v/.55)
            X = u*half
            Y = -s*D2*(1-v)
            Z = h*(v**1.22) + eave(u)*(1-v)
            return (x+X, y+Y, z+Z)
        return fn
    for s in (1, -1):
        surface(front(s), 22, 10, m, .07, uv=(-1, 1, 0, 1))
        n = rows or max(8, int(2*W2/.2))
        for i in range(n+1):
            u = -1+2*i/n
            f = front(s)
            X = u*W2
            pts = []
            for k in range(9):
                v = k/8
                half = W2+(g-W2)*min(1, v/.55)
                if abs(X) > half+.001:
                    vv = .55*(W2-abs(X))/(W2-g)
                    pts.append(f(X/max(.01, W2+(g-W2)*min(1, vv/.55)), vv))
                    break
                pts.append(f(X/half, v))
            if len(pts) > 1:
                tube([(a, b, c+.04) for a, b, c in pts], .035, md, smooth=False, res=1)

    def side(s):
        def fn(u, v):             # 합각 아래 측면
            t = v*.55
            Y = u*D2*(1-t)
            X = W2+(g-W2)*(t/.55)
            Z = h*(t**1.22)+eave(u)*(1-t)
            return (x+s*X, y+Y, z+Z)
        return fn
    for s in (1, -1):
        surface(side(s), 14, 6, m, .07, uv=(-1, 1, 0, 1))
        n = max(5, int(2*D2/.2))
        for i in range(1, n):
            Y = -D2+2*D2*i/n
            pts = []
            for k in range(7):
                v = k/6
                half = D2*(1-v*.55)
                if abs(Y) > half:
                    break
                pts.append(side(s)(Y/half, v))
            if len(pts) > 1:
                tube([(a, b, c+.04) for a, b, c in pts], .035, md, smooth=False, res=1)
        # 합각 벽
        zz = h*.55**1.22
        bm = bmesh.new()
        q = [bm.verts.new((x+s*(g-.06), y-D2*.45, z+zz)), bm.verts.new((x+s*(g-.06), y+D2*.45, z+zz)), bm.verts.new((x+s*(g-.06), y, z+h*.97))]
        bm.faces.new(q)
        from_bm(bm, un)
        # 내림마루 · 추녀마루
        for t in (1, -1):
            f = front(t)
            tube([tuple(Vector(f(s, v))+Vector((0, 0, .09))) for v in (0, .15, .3, .45, .55)], .06, rd)
            tube([tuple(Vector(f(s, v))+Vector((0, 0, .09))) for v in (.55, .7, .85, 1)], .06, rd)
    tube([(x-g-.04, y, z+h+.16), (x-g*.5, y, z+h+.1), (x, y, z+h+.09), (x+g*.5, y, z+h+.1), (x+g+.04, y, z+h+.16)], .085, rd)
    for s in (1, -1):
        ball(x+s*g, y, z+h+.2, .1, md, sub=2)
    # 처마 밑
    box(x, y, z-.12, w+over*1.1, d+over*1.1, .12, un, .02)


def hanok(x, y, z, w, d, h=1.0, bays=3, roof=1.1, wall='#f1e4c8', post='#8e3b27', door='#e9cf97', base=.28, tile='#4c5661', **k):
    stone = mat('#b9b0a0', .9, vary=.2, bump=.6, bscale=8)
    box(x, y, z, w+.55, d+.55, base, stone, .05)
    z += base
    box(x, y, z, w-.1, d-.1, h, mat(wall, .8, vary=.06), .02)
    pm = mat(post, .6, vary=.12)
    for i in range(bays+1):
        for s in (-1, 1):
            cyl(x-w/2+i*w/bays, y+s*d/2, z, .075, h, pm, n=10)
    dm = mat(door, .6, vary=.05, glow=.25)
    lat = mat('#6d4325', .7, vary=.1)
    for i in range(bays):
        cx = x-w/2+(i+.5)*w/bays
        ww = w/bays*.72
        box(cx, y-d/2-.0, z+.1, ww, .08, h*.74, dm, .01)
        for j in range(5):
            box(cx-ww/2+j*ww/4, y-d/2-.045, z+.1, .028, .03, h*.74, lat, 0)
        for j in range(5):
            box(cx, y-d/2-.045, z+.1+j*h*.74/4, ww, .03, .028, lat, 0)
    box(x, y-d/2, z+h*.86, w, .1, h*.12, pm, .01)
    hanok_roof(x, y, z+h+.1, w, d, roof, tile=tile, **k)


# ------------------------------------------------------------------ 창문이 있는 건물
def tower(x, y, z, w, d, h, wall, glass='#3d7fa6', nx=4, nz=8, ny=3, lit=.25, roof=None, frame=.16, seed=1, b=.04, rz=0.0, balcony=None):
    rr = random.Random(seed)
    with group(at(x, y, z, rz)):
        box(0, 0, 0, w, d, h, mat(wall, .6, vary=.07), b)
        g = mat(glass, .12, vary=.12, scale=2)
        L = mat('#ffe1a0', .4, vary=0, glow=2.2)
        fh = h/nz
        for k in range(nz):
            for i in range(nx):
                ww = w/nx
                box(-w/2+(i+.5)*ww, -d/2, k*fh+fh*frame, ww*(1-2*frame), .05, fh*(1-1.7*frame), L if rr.random() < lit else g, 0)
            for j in range(ny):
                dd = d/ny
                box(w/2, -d/2+(j+.5)*dd, k*fh+fh*frame, .05, dd*(1-2*frame), fh*(1-1.7*frame), L if rr.random() < lit*.6 else g, 0)
            if balcony:
                box(0, -d/2-.09, k*fh+fh*.02, w*.96, .2, fh*.3, mat(balcony, .6, vary=.04), .01)
        box(0, 0, h, w+.06, d+.06, .1, mat(roof or wall, .6, vary=.05), .02)


# ------------------------------------------------------------------ 빛 · 카메라 · 렌더
def studio(sun=3.6, sky=1.0, warm='#fff1dc', sundir=(-.62, -.42, .82), skycol=('#bfe3f5', '#fdf6e8'), bake=True):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    co = nt.nodes.new('ShaderNodeTexCoord')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    rp = nt.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = .0
    rp.color_ramp.elements[1].position = .75
    rp.color_ramp.elements[0].color = hexc(skycol[1])
    rp.color_ramp.elements[1].color = hexc(skycol[0])
    nt.links.new(co.outputs['Generated'], sp.inputs[0])
    nt.links.new(sp.outputs['Z'], rp.inputs['Fac'])
    nt.links.new(rp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = sky
    li = bpy.data.lights.new('sun', 'SUN')
    li.energy = sun
    li.color = hexc(warm)[:3]
    li.angle = math.radians(5)
    ob = bpy.data.objects.new('sun', li)
    sc.collection.objects.link(ob)
    ob.rotation_euler = Vector(sundir).to_track_quat('Z', 'Y').to_euler()


def finish(M=SKEW):
    """모디파이어와 위치를 점에 새기고 판의 기울기로 옮긴 뒤 하나로 합친다."""
    vl = bpy.context.view_layer
    vl.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for ob in list(bpy.context.scene.objects):
        if ob.type not in ('MESH', 'CURVE', 'FONT'):
            continue
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
        me.transform(ob.matrix_world)
        co = [0.0]*(3*len(me.vertices))
        me.vertices.foreach_get('co', co)
        me.attributes.new('P0', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co)
        me.transform(M)
        out.append((me, ob))
    new = []
    for me, ob in out:
        bpy.data.objects.remove(ob)
        n = bpy.data.objects.new('s', me)
        bpy.context.scene.collection.objects.link(n)
        new.append(n)
    return new


def shoot(path, w=468, h=576, cx=234.0, cy=343.0, px=PX, scale=2, samples=96, transparent=True, el=EL, threads=0, exposure=-.3, look='Medium High Contrast', view='Standard'):
    """(cx,cy)는 원점이 놓일 화소, px는 1단위 화소. 정사영."""
    sc = bpy.context.scene
    cam = bpy.data.cameras.new('c')
    cam.type = 'ORTHO'
    ob = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(ob)
    sc.camera = ob
    sc.render.resolution_x = int(w*scale)
    sc.render.resolution_y = int(h*scale)
    sc.render.resolution_percentage = 100
    cam.ortho_scale = max(w, h)/px
    ob.rotation_euler = (math.pi/2-el, 0, 0)
    right = Vector((1, 0, 0))
    up = Vector((0, math.sin(el), math.cos(el)))
    back = Vector((0, -math.cos(el), math.sin(el)))
    c = right*((w/2-cx)/px) + up*(-(h/2-cy)/px)
    ob.location = c + back*120
    cam.clip_end = 600
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 5
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .03
    sc.render.film_transparent = transparent
    if threads:
        sc.render.threads_mode = 'FIXED'
        sc.render.threads = threads
    sc.view_settings.view_transform = view
    if look:
        sc.view_settings.look = look
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
