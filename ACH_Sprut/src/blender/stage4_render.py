# Этап 4: рендеры с текстурами. Донор и пулемёт — на текстурах RHS, свои детали и броня — на своём атласе, краска
# башни — прежняя («было») или без нарисованных теней.
# blender -b --factory-startup -P stage4_render.py -- <рабочая папка stage4_run.sh> <src/models> <выход> [regex кадров]
# Цвет удваивается, как белая detail-текстура донора; _as не показывается, блик приближённый — игровой свет будет другим.
import json, math, os, re, sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
work, models, out = args[:3]
only = re.compile(args[3]) if len(args) > 3 else None
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
W = lambda *a: os.path.join(work, *a).replace('\\', '/')


def to_bl(v):                      # OBJ (Y вверх, Z вперёд) -> Blender после импорта
    return Vector((v[0], -v[2], v[1]))


def image(path, data=False):
    img = bpy.data.images.load(path, check_existing=True)
    if data:
        img.colorspace_settings.name = 'Non-Color'
    return img


def material(name, co, nohq=None, smdi=None, glass=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    N, L = nt.nodes.new, nt.links.new
    bsdf = nt.nodes['Principled BSDF']
    t = N('ShaderNodeTexImage')
    t.image = image(co)
    mix = N('ShaderNodeVectorMath')
    mix.operation = 'SCALE'
    L(t.outputs['Color'], mix.inputs[0])
    mix.inputs['Scale'].default_value = 2.0
    L(mix.outputs['Vector'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.55
    bsdf.inputs['Specular IOR Level'].default_value = 0.22
    if smdi and not glass:
        s = N('ShaderNodeTexImage')
        s.image = image(smdi, True)
        sep = N('ShaderNodeSeparateColor')
        L(s.outputs['Color'], sep.inputs['Color'])
        spec = N('ShaderNodeMath')
        spec.operation = 'MULTIPLY'
        spec.inputs[1].default_value = 7.0
        L(sep.outputs['Green'], spec.inputs[0])
        L(spec.outputs['Value'], bsdf.inputs['Specular IOR Level'])
        rough = N('ShaderNodeMath')
        rough.operation = 'MULTIPLY_ADD'
        rough.inputs[1].default_value = -0.38
        rough.inputs[2].default_value = 0.85
        L(sep.outputs['Blue'], rough.inputs[0])
        L(rough.outputs['Value'], bsdf.inputs['Roughness'])
    if glass:
        bsdf.inputs['Roughness'].default_value = 0.07
        bsdf.inputs['Specular IOR Level'].default_value = 0.9
    if nohq:                                                  # карты Arma — зелёный вниз, Blender ждёт вверх
        t2 = N('ShaderNodeTexImage')
        t2.image = image(nohq, True)
        sep = N('ShaderNodeSeparateColor')
        L(t2.outputs['Color'], sep.inputs['Color'])
        inv = N('ShaderNodeMath')
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        L(sep.outputs['Green'], inv.inputs[1])
        comb = N('ShaderNodeCombineColor')
        L(sep.outputs['Red'], comb.inputs['Red'])
        L(inv.outputs['Value'], comb.inputs['Green'])
        L(sep.outputs['Blue'], comb.inputs['Blue'])
        nm = N('ShaderNodeNormalMap')
        nm.uv_map = 'UVMap'
        L(comb.outputs['Color'], nm.inputs['Color'])
        L(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def find(*paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None


rhs = lambda n: find(W('rhs', n + '.png'), W('png', n + '.png'))
made = {}


def rhs_material(key, co=None):
    base = re.sub(r'_paa$', '', key.lower())
    path = co or rhs(base) or find(W('png', base + '.png'))
    if not path:
        return None
    stem = re.sub(r'_(co|ca)$', '', base)
    tag = base + ('' if not co else '_' + os.path.basename(co))
    if tag not in made:
        made[tag] = material(tag, path, rhs(stem + '_nohq'), rhs(stem + '_smdi'))
    return made[tag]


OLD, NEW = rhs('sprut_turret_co'), W('tex', 'sprut_turret_clean.png')
SCENE = {}                                           # имя набора -> объекты


def dress(objs, turret):
    drop = []
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for i, slot in enumerate(o.material_slots):
            key = re.sub(r'\.\d+$', '', slot.material.name)
            m = rhs_material(key, turret if 'sprut_turret_co' in key.lower() else None)
            if m:
                slot.material = m
            else:
                drop.append((o, i))
    for o, i in drop:                                 # грани без текстуры (бортовые знаки RHS) не показываются
        mesh = o.data
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == i], context='FACES')
        bm.to_mesh(mesh)
        bm.free()


for tag, turret in (('donor_old', OLD), ('donor_new', NEW)):
    SCENE[tag] = load(W('donor_tex.obj'))
    dress(SCENE[tag], turret)
SCENE['tubes'] = load(W('tubes.obj'))
dress(SCENE['tubes'], NEW)
SCENE['gun'] = load(W('gun.obj'))
dress(SCENE['gun'], NEW)
own_mat = material('own', W('tex', 'ach_sprut_co.png'), W('tex', 'ach_sprut_nohq.png'), W('tex', 'ach_sprut_smdi.png'))
own_glass = material('own_glass', W('tex', 'ach_sprut_co.png'), glass=True)
own = load(os.path.join(models, 'uv', 'own.obj'))
for o in own:
    o.data.materials.clear()
    o.data.materials.append(own_glass if o.name.split('|')[-1].startswith('glass_') else own_mat)
SCENE['own'] = [o for o in own if not o.name.startswith('ach_armor')]
SCENE['armour'] = [o for o in own if o.name.startswith('ach_armor')]
print('объектов', {k: len(v) for k, v in SCENE.items()})

SETS = {'arm': ('donor_new', 'tubes', 'gun', 'own', 'armour'), 'bare': ('donor_new', 'tubes', 'gun', 'own'),
        'old': ('donor_old',), 'clean': ('donor_new',)}

# ---------- свет ----------
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try:
        prefs.compute_device_type = kind
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = 'GPU'
            break
    except Exception:
        pass
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = 0.55
world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.55, 0.62, 0.72, 1)
bg.inputs['Strength'].default_value = 1.05


def sun(name, direction, strength, colour):
    l = bpy.data.lights.new(name, 'SUN')
    l.energy, l.color, l.angle = strength, colour, math.radians(3)
    o = bpy.data.objects.new(name, l)
    scene.collection.objects.link(o)
    return o, direction


suns = [sun('key', (0.55, 0.75, 0.40), 4.2, (1.0, 0.95, 0.86)), sun('fill', (-0.6, 0.35, -0.7), 1.3, (0.8, 0.86, 1.0))]
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam


def shot(name, sets, w, h, pos, target, lens=None, ortho=None, key=None):
    if only and not only.search(name):
        return
    p, t = to_bl(pos), to_bl(target)
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam.data.type, cam.data.ortho_scale = 'ORTHO', ortho
    else:
        cam.data.type, cam.data.lens = 'PERSP', lens
    cam.data.clip_start = 0.01
    # солнце — со стороны камеры, сверху и чуть сбоку: так читаются и борта, и корма
    view = (Vector(pos) - Vector(target))
    view = Vector((view.x, 0, view.z)).normalized()
    side = Vector((view.z, 0, -view.x))
    k = Vector(key) if key else view * 0.55 + side * 0.60 + Vector((0, 0.80, 0))
    f = -side * 0.9 + view * 0.35 + Vector((0, 0.30, 0))
    for (o, _), d in zip(suns, (k, f)):
        o.rotation_euler = to_bl(d.normalized()).to_track_quat('Z', 'Y').to_euler()
    scene.render.resolution_x, scene.render.resolution_y = w, h
    for tag in sets:
        for s, objs in SCENE.items():
            for o in objs:
                o.hide_render = s not in SETS[tag]
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, tag))
        bpy.ops.render.render(write_still=True)


shot('fl', ('arm', 'bare'), 1100, 680, [9.3, 4.5, 10.4], [0, 1.25, 0.5], lens=62)
shot('rr', ('arm', 'bare'), 1100, 680, [-8.8, 5.2, -10.0], [0, 1.35, -0.2], lens=62)
shot('fr', ('arm',), 1100, 680, [-9.6, 3.6, 8.6], [0, 1.3, 0.4], lens=62)
shot('rl', ('arm',), 1100, 680, [9.4, 4.0, -9.2], [0, 1.3, -0.2], lens=62)
shot('side', ('arm', 'bare'), 1700, 620, [20, 1.65, 0.9], [0, 1.65, 0.9], ortho=10.6, key=(0.8, 0.6, 0.35))
shot('turret_rr', ('arm', 'bare'), 900, 620, [-3.6, 4.5, -4.8], [-0.25, 2.35, -0.8], lens=62)
shot('turret_rl', ('arm', 'bare'), 900, 620, [3.8, 4.4, -4.6], [0.25, 2.35, -0.7], lens=62)
shot('turret_fl', ('arm',), 900, 620, [3.9, 3.9, 5.0], [0.4, 2.1, 0.2], lens=62)
shot('turret_fr', ('arm',), 900, 620, [-3.9, 3.9, 5.0], [-0.4, 2.1, 0.2], lens=62)
shot('module', ('bare',), 900, 640, [2.35, 3.55, -2.6], [0.45, 2.72, -1.1], lens=70)
shot('module_f', ('bare',), 900, 640, [1.55, 3.30, 1.15], [0.40, 2.75, -1.1], lens=75)
shot('pano', ('bare',), 900, 640, [-2.95, 3.55, 0.75], [-0.95, 2.60, -1.0], lens=75)
shot('pano_r', ('bare',), 900, 640, [-2.7, 3.2, -3.1], [-0.9, 2.45, -1.1], lens=70)
shot('mortars', ('bare', 'arm'), 900, 640, [-3.1, 3.5, 3.3], [-0.95, 2.05, 1.1], lens=75)
shot('muzzle', ('bare',), 900, 640, [-1.55, 2.75, 7.35], [0.0, 2.06, 6.1], lens=75)
shot('mask', ('bare',), 900, 640, [1.65, 3.15, 3.35], [0.0, 2.2, 1.7], lens=75)
shot('side_close', ('arm',), 900, 640, [5.6, 2.35, 2.9], [1.75, 1.2, 0.2], lens=65)
shot('nose', ('arm', 'clean'), 900, 640, [4.4, 2.1, 8.2], [0.35, 1.05, 3.4], lens=62)
shot('glacis', ('arm',), 900, 640, [2.4, 5.0, 6.4], [0.1, 1.35, 2.9], lens=55)
shot('rear_side', ('arm',), 900, 640, [4.4, 2.5, -5.8], [1.5, 1.2, -2.2], lens=65)
shot('armour_rear', ('arm',), 900, 640, [-4.1, 3.4, -2.3], [-1.2, 2.0, -0.1], lens=70)
for name, pos, target, lens in (('sh_rr', [-3.4, 4.2, -4.6], [-0.25, 2.15, -0.8], 68), ('sh_rear', [0.0, 3.7, -6.4], [0, 2.12, -0.9], 85),
                                ('sh_box', [-4.2, 3.3, -1.9], [-0.7, 2.15, -0.8], 80), ('sh_left', [2.6, 4.4, -3.9], [0.45, 2.2, -0.8], 75)):
    shot(name, ('old', 'clean', 'bare'), 760, 520, pos, target, lens=lens)
# маска орудия справа: там стояли блок и его кабели (их нарисованные следы в этом этапе не убирались)
shot('sh_mask', ('clean', 'bare'), 760, 520, [-2.5, 3.2, 4.4], [-0.3, 2.0, 1.4], lens=72)
print('RENDER DONE')
