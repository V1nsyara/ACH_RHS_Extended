# Этап 4: рендеры окрасок. Avenger (корпус с текстурами RHS, своя башня и свои детали корпуса с общим атласом) рядом с
# исходной RHS M1097A2; свет один. Это рендер Blender, а не игра: карты _as и _smdi не учитываются.
# blender -b --factory-startup -P stage4_render.py -- <tmp> <avenger/models> <PNG своих текстур> <выход> [теги и окраски]
# В <tmp>: rhs_tex.obj (исходная RHS), s4/res1.obj (корпус из hull_build), rhstex/*.png.
import json, math, ntpath, os, sys
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'textures'))
import classes as CL

args = sys.argv[sys.argv.index('--') + 1:]
tmp, models, own_png, out = args[:4]
only = args[4:]
ALL = ['wdl', 'des']
SCHEMES = [c for c in only if c in ALL] or ALL
TAGS = [c for c in only if c not in ALL]
os.makedirs(out, exist_ok=True)
RHSTEX = os.path.join(tmp, 'rhstex')
# лесные замены пустынных текстур RHS (hiddenSelectionsTextures лесного M998 2D)
WOOD = {'m998_exterior_d_co': 'm998_exterior_w_co', 'm998_2drcargo_d_co': 'm998_2drcargo_w_co', 'm998_interior_d_co': 'm998_interior_w_co',
        'a2_parts_d_co': 'A2_parts_WD_co', 'wheel_wranglermt_d_co': 'wheel_wranglermt_b_co', 'gratting_d_co': 'gratting_w_co',
        'm998_interior_wood_d_co': 'm998_interior_wood_w_co'}
ROUGH = {'glass': 0.08, 'thermal': 0.14, 'seeker': 0.07, 'gun': 0.42, 'steel': 0.4, 'black': 0.55}
METAL = {'gun': 0.45, 'steel': 0.6}
EL = (2.277, -1.924)


def read(path):
    """OBJ -> v, vt, vn, {объект: [(материал, углы)]}."""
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
            groups.setdefault(name, []).append((mtl, [[int(i) - 1 if i else -1 for i in s.split('/')] for s in line.split()[1:]]))
    return np.array(v), vt, np.array(vn), groups


CACHE = {}


def material(color=None, tex=None, nohq=None, rough=0.62, alpha=None, metal=0.0, spec=0.25):
    """alpha: None — непрозрачный, 'tex' — по альфе текстуры, число — постоянная."""
    key = (color, tex, nohq, rough, alpha, metal, spec)
    if key in CACHE:
        return CACHE[key]
    m = bpy.data.materials.new('m%d' % len(CACHE))
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out_node = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if color:
        b.inputs['Base Color'].default_value = (*color, 1)
    if tex:
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(tex, check_existing=True)
        nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
        if alpha == 'tex':
            nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
    if isinstance(alpha, float):
        b.inputs['Alpha'].default_value = alpha
    if nohq and os.path.isfile(nohq):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(nohq, check_existing=True)
        t.image.colorspace_settings.name = 'Non-Color'
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        inv = nt.nodes.new('ShaderNodeMath')
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        com = nt.nodes.new('ShaderNodeCombineColor')
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = 0.8
        nt.links.new(t.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], inv.inputs[1])          # DirectX -> OpenGL
        nt.links.new(sep.outputs['Red'], com.inputs['Red'])
        nt.links.new(inv.outputs['Value'], com.inputs['Green'])
        nt.links.new(sep.outputs['Blue'], com.inputs['Blue'])
        nt.links.new(com.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    geo = nt.nodes.new('ShaderNodeNewGeometry')                    # задние грани прозрачны, как в игре
    clear = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    nt.links.new(b.outputs['BSDF'], mix.inputs[1])
    nt.links.new(clear.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out_node.inputs['Surface'])
    CACHE[key] = m
    return m


def hidden_material():
    return material(color=(0.0, 0.0, 0.001), alpha=0.0)


def own_tex(scheme):
    return os.path.join(own_png, 'ach_hmmwv_av_%s_co.png' % scheme), os.path.join(own_png, 'ach_hmmwv_av_nohq.png')


def vehicle_materials(path, scheme):
    tex = json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))

    def pick(name, mtl):
        t = tex.get(mtl, '')
        base = ntpath.splitext(ntpath.basename(t))[0]
        if t.startswith('#') or not t:
            return hidden_material()
        if base.lower().startswith('ach_hmmwv_av'):
            co, nq = own_tex(scheme)
            return material(tex=co, nohq=nq, rough=0.55)
        if scheme == 'wdl':
            base = WOOD.get(base.lower(), base)
        png = os.path.join(RHSTEX, base + '.png')
        if not os.path.isfile(png):
            return hidden_material()
        nq = os.path.join(RHSTEX, 'm998_exterior_nohq.png') if base.lower().startswith('m998_exterior') else None
        return material(tex=png, nohq=nq, rough=0.55, alpha='tex' if base.endswith('_ca') else None)
    return pick


def turret_materials(scheme):
    co, nq = own_tex(scheme)

    def pick(name, mtl):
        if CL.window(name):
            return material(tex=os.path.join(RHSTEX, 'm998_windows_ca.png'), rough=0.05, alpha='tex', spec=0.8)
        cls = CL.of(name)
        flat = cls in CL.GLASS
        return material(tex=co, nohq=None if flat else nq, rough=ROUGH.get(cls, 0.55), metal=METAL.get(cls, 0.0),
                        spec=0.6 if flat else 0.25)
    return pick


def build(data, names, material_for, place=None):
    """по объекту Blender на материал; place(имя, точки, это_нормали) -> точки в координатах замеров."""
    v, vt, vn, groups = data
    by_mat = {}
    for name in names:
        for mtl, f in groups[name]:
            if len({c[0] for c in f}) == len(f):
                by_mat.setdefault(material_for(name, mtl), []).append((name, f))
    made = []
    for mat, faces in by_mat.items():
        points, normals, polys, uvs, at = [], [], [], [], {}
        for name, f in faces:
            idx = []
            for c in f:
                key = (name, c[0])
                if key not in at:
                    q = v[c[0]]
                    if place:
                        q = place(name, q[None], False)[0]
                    at[key] = len(points)
                    points.append((q[0], -q[2], q[1]))
                idx.append(at[key])
                uvs.append(vt[c[1]] if len(c) > 1 and c[1] >= 0 else (0, 0))
                m = vn[c[2]]
                if place:
                    m = place(name, m[None], True)[0]
                normals.append((m[0], -m[2], m[1]))
            polys.append(idx)
        me = bpy.data.meshes.new('p')
        me.from_pydata(points, [], polys)
        assert len(me.loops) == len(uvs)
        uv = me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', [x for c in uvs for x in c])
        me.shade_smooth()
        me.normals_split_custom_set(normals)
        me.materials.append(mat)
        o = bpy.data.objects.new('p', me)
        bpy.context.scene.collection.objects.link(o)
        made.append(o)
    return made


OLD_P = os.path.join(tmp, 'rhs_tex.obj')
NEW_P = os.path.join(tmp, 's4', 'res1.obj')
OLD, NEW = read(OLD_P), read(NEW_P)
TUR = read(os.path.join(models, 'uv', 'turret.obj'))


def posed(el):
    def place(name, q, normal):
        bone = name.split('|')[0]
        q = np.array(q, float)
        if bone != 'otochlaven' and not bone.startswith('av_stg'):
            return q
        a = math.radians(el)
        cy, cz = (0.0, 0.0) if normal else EL
        y, z = q[:, 1] - cy, q[:, 2] - cz
        q[:, 1], q[:, 2] = cy + y * math.cos(a) + z * math.sin(a), cz + z * math.cos(a) - y * math.sin(a)
        return q
    return place


for scheme in SCHEMES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    CACHE.clear()
    rhs = build(OLD, list(OLD[3]), vehicle_materials(OLD_P, scheme))
    hull = build(NEW, list(NEW[3]), vehicle_materials(NEW_P, scheme))
    turret = build(TUR, list(TUR[3]), turret_materials(scheme))
    raised = build(TUR, list(TUR[3]), turret_materials(scheme), posed(35))
    sets = {'rhs': rhs, 'hull': hull, 'turret': turret, 'raised': raised}

    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.62, 0.67, 0.75, 1)
    bg.inputs['Strength'].default_value = 0.85
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3.4
    sun.data.angle = math.radians(2)
    scene.collection.objects.link(sun)
    lamps = []
    for pos_, power in (((0.20, 1.80, 0.35), 5.0), ((0.10, 2.20, -0.85), 5.0), ((-0.20, 2.10, -1.60), 3.0)):
        lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT'))
        lamp.data.energy, lamp.data.shadow_soft_size = power, 0.08
        lamp.location = (pos_[0], -pos_[2], pos_[1])
        scene.collection.objects.link(lamp)
        lamps.append(lamp)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.01))
    floor = bpy.context.object
    floor.data.materials.append(material(color=(0.17, 0.15, 0.12), rough=0.95))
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
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 32
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = 'Standard'
    everything = [o for s in sets.values() for o in s]

    def shot(name, pos_, target, lens, size=(1200, 860), sunrot=(48, 0, 38), show=('hull', 'turret'), rhs_at=None, indoor=False):
        if TAGS and not any(name.startswith(t) for t in TAGS):
            return
        visible = set()
        for s in show:
            visible |= set(sets[s])
        if rhs_at is not None:
            visible |= set(rhs)
            for o in rhs:
                o.location.x = rhs_at
        for o in everything:
            o.hide_render = o not in visible
        for lamp in lamps:
            lamp.hide_render = not indoor
        sun.rotation_euler = tuple(math.radians(x) for x in sunrot)
        a, b = Vector((pos_[0], -pos_[2], pos_[1])), Vector((target[0], -target[2], target[1]))
        cam.location = a
        cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        cam.data.clip_start = 0.02
        scene.render.resolution_x, scene.render.resolution_y = size
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, scheme))
        bpy.ops.render.render(write_still=True)

    # рядом с исходной RHS: Avenger в начале координат, RHS в стороне
    shot('pairf', (-4.6, 6.6, 12.4), (1.7, 1.35, -0.4), 54, (1800, 900), sunrot=(48, 0, -25), rhs_at=3.6)
    shot('pairr', (4.6, 7.2, -12.6), (-1.7, 1.35, -0.6), 54, (1800, 900), sunrot=(48, 0, 150), rhs_at=-3.6)
    shot('front', (6.6, 4.6, 7.2), (0, 1.75, -0.5), 62)
    shot('rear', (-5.4, 5.6, -7.6), (0, 1.75, -0.9), 62, sunrot=(46, 0, 215))
    shot('left', (9.5, 2.6, -1.0), (0, 1.55, -0.45), 62, sunrot=(46, 0, 75))
    shot('raised', (-6.0, 4.4, 5.6), (0, 2.2, -1.0), 60, sunrot=(46, 0, -40), show=('hull', 'raised'))
    # крупно
    shot('c_cab', (2.5, 3.2, 1.0), (0.1, 2.0, -0.9), 58, sunrot=(46, 0, 40))
    shot('c_rear', (-1.9, 3.0, -5.0), (0.0, 1.85, -2.2), 60, sunrot=(42, 0, 200))
    shot('c_weapons', (-3.4, 2.7, 0.9), (-0.75, 2.05, -1.35), 58, sunrot=(46, 0, -55))
    shot('c_pod', (3.2, 3.2, 0.3), (0.85, 2.35, -1.4), 58, sunrot=(46, 0, 60))
    shot('c_roof', (1.9, 3.7, 2.0), (0.1, 1.85, 0.1), 50, sunrot=(40, 0, 30))
    shot('c_wall', (1.7, 2.7, -3.0), (0.0, 1.40, -0.4), 45, sunrot=(50, 0, 160), show=('hull',))
    # изнутри: задняя стенка кабины машины и кабина наводчика
    shot('in_driver', (0.12, 1.62, 0.55), (-0.15, 1.45, -0.20), 15, (1100, 820), show=('hull', 'turret'), indoor=True)
    shot('in_gunner_f', (-0.02, 2.49, -1.45), (0.0, 1.95, -0.80), 15, (1100, 820), indoor=True)     # из глаз наводчика
    shot('in_gunner_b', (-0.32, 2.15, -0.78), (0.05, 1.80, -1.75), 15, (1100, 820), indoor=True)     # ниже стекла, левее пульта
    print('окраска', scheme, 'готова', flush=True)
print('RENDERS DONE')
