# Этап 5: рендеры салона с экипажем. Свет внутри — плафоны; задние грани прозрачны, как в игре.
# blender -b --factory-startup -P stage5_render.py -- <описание.json> <выход> [имена кадров через запятую]
# Описание: {"hull": obj, "turret": obj, "interior": obj, "m2": obj, "m2_offset": [..], "men_in": obj, "men_out": obj,
#            "rhs_png": папка, "turret_png": папка, "interior_png": папка или "", "pivots": json}
import json, math, ntpath, os, sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(args[0], encoding='utf-8'))
out = args[1]
only = args[2].split(',') if len(args) > 2 else None
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
B = lambda p: Vector((p[0], -p[2], p[1]))
PIV = json.load(open(cfg['pivots'], encoding='utf-8'))


def read(path):
    v, vt, vn, groups, name, mtl = [], [], [], {}, '', ''
    for line in open(path, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(x) for x in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(x) for x in line.split()[1:3]])
        elif k == 'vn':
            vn.append([float(x) for x in line.split()[1:4]])
        elif k == 'o ':
            name = line[2:].strip()
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif k == 'f ':
            groups.setdefault((name, mtl), []).append([[int(i) - 1 if i else -1 for i in s.split('/')] for s in line.split()[1:]])
    return v, vt, vn, groups


CACHE = {}


def material(color=None, tex=None, rough=0.7, alpha_clip=False, emit=None, metal=0.0):
    key = (color, tex, rough, alpha_clip, emit, metal)
    if key in CACHE:
        return CACHE[key]
    m = bpy.data.materials.new('m%d' % len(CACHE))
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    outn = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = 0.3
    if color:
        b.inputs['Base Color'].default_value = (*color, 1)
    if tex:
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(tex, check_existing=True)
        nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
        if alpha_clip:
            nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
        if emit:
            nt.links.new(n.outputs['Color'], b.inputs['Emission Color'])
    if emit:
        b.inputs['Emission Strength'].default_value = emit
        if color:
            b.inputs['Emission Color'].default_value = (*color, 1)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    path = nt.nodes.new('ShaderNodeLightPath')
    both = nt.nodes.new('ShaderNodeMath')                         # прозрачны только для камеры: свет сквозь корпус не проходит
    both.operation = 'MULTIPLY'
    nt.links.new(geo.outputs['Backfacing'], both.inputs[0])
    nt.links.new(path.outputs['Is Camera Ray'], both.inputs[1])
    nt.links.new(both.outputs[0], mix.inputs['Fac'])
    nt.links.new(b.outputs['BSDF'], mix.inputs[1])
    nt.links.new(clear.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], outn.inputs['Surface'])
    CACHE[key] = m
    return m


def build(tag, path, pick, offset=(0, 0, 0), smooth=None, skip=lambda n: False):
    v, vt, vn, groups = read(path)
    by = {}
    for (name, mtl), faces in groups.items():
        if skip(name):
            continue
        m = pick(name, mtl)
        if m is not None:
            by.setdefault(m, []).extend(faces)
    made = []
    for m, faces in by.items():
        faces = [f for f in faces if len({c[0] for c in f}) == len(f)]
        used = sorted({c[0] for f in faces for c in f})
        remap = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(tag)
        me.from_pydata([B([v[i][k] + offset[k] for k in range(3)]) for i in used], [], [[remap[c[0]] for c in f] for f in faces])
        loops = [c for f in faces for c in f]
        if len(loops) == len(me.loops):
            if all(len(c) > 1 and c[1] >= 0 for c in loops):
                uv = me.uv_layers.new(name='UVMap')
                uv.data.foreach_set('uv', [x for c in loops for x in vt[c[1]]])
            me.shade_smooth()
            if smooth == 'normals':
                me.normals_split_custom_set([tuple(B(vn[c[-1]])) for c in loops])
            else:
                me.set_sharp_from_angle(angle=math.radians(40))
        me.materials.append(m)
        o = bpy.data.objects.new(tag, me)
        scene.collection.objects.link(o)
        made.append(o)
    return made


hull_tex = json.load(open(cfg['hull'][:-4] + '.textures.json', encoding='utf-8'))
if cfg.get('hull_out'):                                       # основной вид — для кадров снаружи
    hull_tex.update(json.load(open(cfg['hull_out'][:-4] + '.textures.json', encoding='utf-8')))


def hull_pick(name, mtl):
    t = hull_tex.get(mtl, '')
    low = t.lower()
    if 'r2t(' in low:
        return material(color=(0.02, 0.10, 0.07), rough=0.25, emit=0.6)
    if t.startswith('#') or not t:
        return material(color=(0.02, 0.025, 0.025), rough=0.4)
    base = ntpath.splitext(ntpath.basename(t))[0]
    png = os.path.join(cfg['rhs_png'], base + '.png')
    if os.path.isfile(png):
        return material(tex=png, alpha_clip=base.lower().endswith('_ca'), emit=0.5 if 'screen' in low or 'stryker_interior' in low else None)
    if base.lower().endswith('_ca'):
        return None
    if 'commkit' in low:
        return material(color=(0.09, 0.10, 0.07))
    if 'bft' in low:
        return material(color=(0.03, 0.12, 0.10), emit=0.5)
    return material(color=(0.16, 0.17, 0.15))


# цвета классов своего салона (пока нет атласа)
CLASS = {'p': ((0.50, 0.51, 0.46), 0.7, 0), 'k': ((0.018, 0.018, 0.018), 0.85, 0), 'm': ((0.07, 0.072, 0.068), 0.5, 0.4),
         'o': ((0.075, 0.085, 0.050), 0.6, 0), 'b': ((0.45, 0.30, 0.08), 0.35, 0.9), 'g': ((0.085, 0.095, 0.035), 0.55, 0),
         't': ((0.015, 0.016, 0.015), 0.5, 0), 'r': ((0.35, 0.012, 0.008), 0.4, 0), 'w': ((0.75, 0.72, 0.55), 0.4, 0),
         'y': ((0.55, 0.36, 0.01), 0.5, 0)}
GLASS = material(color=(0.012, 0.022, 0.03), rough=0.08)


def interior_pick(name, mtl):
    part = name.split('|')[1]
    if part.startswith('glass'):
        return GLASS
    if cfg.get('interior_png'):
        cls = part.split('_')[0]
        rough, metal = {'b': (0.36, 0.75), 'm': (0.5, 0.25), 'k': (0.85, 0)}.get(cls, (0.65, 0))
        return material(tex=os.path.join(cfg['interior_png'], 'ach_st_interior_co.png'), rough=rough, metal=metal)
    c, r, metal = CLASS[part.split('_')[0]]
    return material(color=c, rough=r, metal=metal)


def turret_pick(name, mtl):
    if name.split('|')[1].startswith('glass'):
        return GLASS
    return material(tex=os.path.join(cfg['turret_png'], 'ach_st_turret_wd_co.png'), rough=0.62)


hull = build('hull', cfg['hull'], hull_pick, skip=lambda n: 'muzzleflash' in n)
turret = build('turret', cfg['turret'], turret_pick, smooth='normals')
m2 = build('m2', cfg['m2'], lambda n, m: material(tex=os.path.join(cfg['rhs_png'], 'm2_co.png'), rough=0.45),
           offset=PIV['m2_rhs']['offset'], smooth='normals')
inner = build('interior', cfg['interior'], interior_pick, smooth='normals')

COL = {'driver': (0.85, 0.32, 0.02), 'commander': (0.03, 0.25, 0.80), 'gunner': (0.04, 0.50, 0.08)}
men = {s: build('men_' + s, cfg['men_' + s], lambda n, m: material(color=COL[n], rough=0.6)) for s in ('in', 'out')}

world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.62, 0.67, 0.75, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.angle = math.radians(3)
scene.collection.objects.link(sun)
LAMPS = []
for k, (p, w) in enumerate((((-0.45, 1.76, -1.52), 9), ((0.05, 1.76, -0.30), 7), ((0.55, 1.74, -1.45), 5),
                            ((0.0, 1.55, -2.45), 5), ((-0.35, 1.60, 0.0), 3), ((0.42, 1.55, 1.45), 5), ((-0.55, 1.30, -0.85), 2.5))):
    l = bpy.data.objects.new('lamp%d' % k, bpy.data.lights.new('lamp%d' % k, 'POINT'))
    l.data.energy = w
    l.data.shadow_soft_size = 0.08
    l.location = B(p)
    scene.collection.objects.link(l)
    LAMPS.append(l)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'OPTIX'
    scene.cycles.device = 'GPU'
except Exception:
    pass
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 48
scene.view_settings.view_transform = 'Standard'
hull_out = build('hull_out', cfg['hull_out'], hull_pick, skip=lambda n: 'muzzleflash' in n or 'acc_exhaustdiffuser' in n)
everything = hull + hull_out + turret + m2 + inner + men['in'] + men['out']


def cut(objs, keep):
    """копии объектов без граней, центр которых не проходит keep(x, y, z)."""
    import bmesh
    made = []
    for o in objs:
        me = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(me)
        dead = []
        for f in bm.faces:
            c = o.matrix_world @ f.calc_center_median()
            if not keep(c.x, c.z, -c.y):
                dead.append(f)
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        bm.to_mesh(me)
        bm.free()
        n = bpy.data.objects.new(o.name + '_cut', me)
        n.matrix_world = o.matrix_world.copy()
        scene.collection.objects.link(n)
        made.append(n)
    return made


# проверка щелей: всё, что видно сквозь модель, пурпурное (свет сцены не меняется)
magenta = bpy.data.worlds.new('gaps')
magenta.use_nodes = True
nt = magenta.node_tree
dim = nt.nodes['Background']
dim.inputs['Color'].default_value = (0.62, 0.67, 0.75, 1)
dim.inputs['Strength'].default_value = 0.35
pink = nt.nodes.new('ShaderNodeBackground')
pink.inputs['Color'].default_value = (1.0, 0.0, 0.8, 1)
mix = nt.nodes.new('ShaderNodeMixShader')
path = nt.nodes.new('ShaderNodeLightPath')
nt.links.new(path.outputs['Is Camera Ray'], mix.inputs['Fac'])
nt.links.new(dim.outputs['Background'], mix.inputs[1])
nt.links.new(pink.outputs['Background'], mix.inputs[2])
nt.links.new(mix.outputs['Shader'], next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD').inputs['Surface'])


def shot(name, pos, target, lens=24, size=(1280, 860), state='in', clip=None, ortho=None, sky=0.35, gaps=False, power=1.0, sunE=2.0,
         sunrot=(40, 0, 35), exposure=0.0, outside=False):
    if only and name not in only:
        return
    parts = (hull_out if outside else hull) + turret + m2 + inner
    crew = [] if gaps else men[state]
    scene.world = magenta if gaps else world
    temp = []
    if clip:                                     # разрез: манекены остаются целыми
        temp = cut(parts, clip)
        parts = temp
    parts = parts + crew
    for o in everything:
        o.hide_render = o not in parts
    P, Tg = B(pos), B(target)
    cam.location = P
    cam.rotation_euler = (Tg - P).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    cam.data.lens = lens
    cam.data.clip_start = 0.03
    bg.inputs['Strength'].default_value = sky
    sun.data.energy = sunE
    sun.rotation_euler = tuple(math.radians(a) for a in sunrot)
    for l, w in zip(LAMPS, (9, 7, 5, 5, 3, 5, 2.5)):
        l.data.energy = w * power
    scene.view_settings.exposure = exposure
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)
    for o in temp:
        bpy.data.objects.remove(o)


# ---------- разрезы ----------
shot('cut_left', (8, 1.75, -0.9), (0, 1.75, -0.9), ortho=4.9, size=(1700, 1000), sky=0.9, sunrot=(55, 0, 80),
     clip=lambda x, y, z: x < 0.80 and -3.5 < z < 2.3)
shot('cut_right', (-8, 1.75, -0.9), (0, 1.75, -0.9), ortho=4.9, size=(1700, 1000), sky=0.9, sunrot=(55, 0, -80),
     clip=lambda x, y, z: x > -0.80 and -3.5 < z < 2.3)
shot('cut_top', (0.0, 9, -1.15), (0.0, 0, -1.151), ortho=4.6, size=(1100, 1500), sky=0.9, sunrot=(25, 0, 40),
     clip=lambda x, y, z: y < 1.78 and z < 0.9)
shot('cut_rear', (0, 1.75, -7), (0, 1.75, 0), ortho=3.4, size=(1200, 1000), sky=0.9, sunrot=(60, 0, 10),
     clip=lambda x, y, z: -1.35 < z < -0.55)
shot('cut_front', (0, 1.75, 7), (0, 1.75, 0), ortho=3.4, size=(1200, 1000), sky=0.9, sunrot=(60, 0, 190),
     clip=lambda x, y, z: -1.35 < z < -0.55)
# ---------- изнутри ----------
# 2026-12-01: поза Gunner_in — голова на 0,2 м дальше назад (z −1,03), камера и вырез около неё сдвинуты
shot('gunner_view', (0.51, 1.723, -1.08), (0.45, 1.36, -0.40), lens=16, state='in', power=1.0,
     clip=lambda x, y, z: not (0.30 < x < 0.70 and 1.50 < y < 1.90 and -1.30 < z < -0.85))
shot('gunner_side', (-0.12, 1.55, -1.45), (0.62, 1.34, -0.72), lens=18)
shot('gunner_back', (0.05, 1.72, -0.15), (0.62, 1.25, -1.10), lens=17)
shot('commander_in', (-0.05, 1.45, -1.55), (-0.75, 1.50, -0.75), lens=17)
shot('commander_front', (-0.35, 1.50, -0.05), (-0.65, 1.45, -1.05), lens=16)
shot('commander_hatch', (-0.70, 3.35, -1.65), (-0.70, 2.05, -0.78), lens=34, sky=0.8, sunE=2.5)
shot('rear_to_front', (0.0, 1.62, -3.02), (0.0, 1.32, -1.0), lens=18)
shot('rack', (0.06, 1.74, -1.92), (0.52, 0.98, -2.75), lens=17)
shot('ceiling', (-0.05, 0.95, -2.10), (0.0, 1.85, -0.80), lens=15)
shot('ceiling_front', (0.10, 1.00, -0.15), (-0.20, 1.85, -1.30), lens=15)
# ---------- снаружи: башня после правок этапа 5 ----------
shot('ext_cmdr', (-3.1, 4.5, -3.5), (-0.45, 2.38, -0.75), lens=55, size=(1500, 950), outside=True, sky=0.85, sunE=3.4, power=0, sunrot=(45, 0, 225))
shot('ext_right', (-8.5, 4.2, 6.5), (0.0, 1.80, -0.35), lens=62, size=(1500, 950), outside=True, sky=0.85, sunE=3.4, power=0, sunrot=(48, 0, 300))
shot('ext_top', (-0.70, 6.2, -2.3), (-0.62, 2.20, -0.85), lens=75, size=(1500, 950), outside=True, sky=0.85, sunE=3.0, power=0, sunrot=(30, 0, 210))

# ---------- окончательная v1: поза наводчика (разрез по его середине) и веер дымовых труб ----------
shot('gunner_cut', (8, 1.30, -0.95), (0, 1.30, -0.95), ortho=1.75, size=(1000, 1100), sky=0.9, sunrot=(55, 0, 80),
     clip=lambda x, y, z: x < 0.47 and -3.5 < z < 2.3)
shot('smoke_top', (0.0, 9, 0.15), (0.0, 0, 0.149), ortho=1.9, size=(1300, 1000), outside=True, sky=0.85, sunE=3.0, power=0, sunrot=(30, 0, 40))
shot('smoke_front', (1.9, 3.35, 2.6), (0.05, 2.38, 0.25), lens=55, size=(1300, 900), outside=True, sky=0.85, sunE=3.4, power=0, sunrot=(45, 0, 150))

# ---------- щели ----------
for name, pos, target in (('gaps_rear', (0.0, 1.45, -1.30), (0.0, 1.20, -3.2)), ('gaps_front', (0.0, 1.45, -2.10), (0.0, 1.20, 0.2)),
                          ('gaps_left', (-0.45, 1.55, -1.20), (0.9, 0.95, -0.85)), ('gaps_right', (0.45, 1.55, -1.20), (-0.9, 0.95, -0.85)),
                          ('gaps_floor', (0.05, 1.78, -1.55), (0.0, 0.75, -0.75)), ('gaps_up', (0.05, 0.95, -1.95), (-0.05, 1.85, -0.70))):
    shot(name, pos, target, lens=14, size=(960, 660), gaps=True)
