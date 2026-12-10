# Этап 4: рендеры окрасок. LAV-AD (корпус этапа 3 с текстурами донора, своя башня и добавленные грани со своим атласом)
# рядом с нашим LAV-25; свет один. Это рендер Blender, а не игра: карты _as и _smdi учитываются приблизительно.
# blender -b --factory-startup -P stage4_render.py -- <tmp> <PNG донора> <PNG своих текстур> <lav_ad/models> <выход> [теги и окраски]
# В <tmp>: lav25/res1.obj (наш LAV-25), s4/res1.obj, s4/vg.obj (корпус LAV-AD из hull_build с раскладкой).
import json, math, ntpath, os, sys
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'textures'))
import rig, turret as T
import classes as CL
import stage3_views as V

args = sys.argv[sys.argv.index('--') + 1:]
tmp, donor_png, own_png, models, out = args[:5]
only = args[5:]
ALL = ['des', 'wdl', 'mdc', 'oli']
SCHEMES = [c for c in only if c in ALL] or ALL
TAGS = [c for c in only if c not in ALL]
os.makedirs(out, exist_ok=True)
SUF = {'des': '_des', 'wdl': '_wdl', 'mdc': '_hidf', 'oli': '_oli'}
BAGS = {'des': 'us_des_backpacks_co', 'wdl': 'us_backpacks_co', 'mdc': 'hidf_backpacks_co', 'oli': 'us_backpacks_co'}
DOME = {'des': 'cied_dome_des_co', 'wdl': 'cied_dome_wdl_co', 'mdc': 'cied_dome_hidf_g_co', 'oli': 'cied_dome_wdl_co'}
FLAT = {'des': (0.23, 0.17, 0.11), 'wdl': (0.03, 0.033, 0.022), 'mdc': (0.045, 0.043, 0.025), 'oli': (0.027, 0.036, 0.023)}
ROUGH = {'glass': 0.06, 'thermal': 0.12, 'seeker': 0.07, 'screen': 0.2, 'lamp': 0.3, 'gun': 0.45, 'steel': 0.4, 'seat': 0.75}
METAL = {'gun': 0.45, 'steel': 0.6}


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


def material(color=None, tex=None, nohq=None, rough=0.62, alpha_clip=False, metal=0.0):
    key = (color, tex, nohq, rough, alpha_clip, metal)
    if key in CACHE:
        return CACHE[key]
    m = bpy.data.materials.new('m%d' % len(CACHE))
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out_node = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = 0.35
    if color:
        b.inputs['Base Color'].default_value = (*color, 1)
    if tex:
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(tex, check_existing=True)
        nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
        if alpha_clip:
            nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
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


def vehicle_materials(path, scheme):
    tex = json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))

    def pick(name, mtl):
        t = tex.get(mtl, '')
        if t.startswith('#'):
            return material(color=(0.02, 0.03, 0.03), rough=0.25)
        base = ntpath.splitext(ntpath.basename(t))[0].lower()
        if base in ('', 'bis_klan', 'clear_empty'):               # эмблема клана и пустышки: в игре не видны
            m = material(color=(0.0, 0.0, 0.002))
            next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = 0.0
            return m
        if base.startswith('ach_lav_ad_'):
            return material(tex=os.path.join(own_png, 'ach_lav_ad_%s_co.png' % scheme), nohq=os.path.join(own_png, 'ach_lav_ad_nohq.png'))
        nq = None
        if base.startswith(('lavbody_', 'lavbody2_')):
            head = base.split('_')[0]
            base, nq = head + SUF[scheme] + '_co', os.path.join(donor_png, head + '_NOHQ.png')
        elif base.startswith('lavalfa'):
            base = 'lavalfa' + SUF[scheme] + '_ca'
        elif base.endswith('backpacks_co'):
            base = BAGS[scheme]
        elif base.startswith('cied_dome'):
            base = DOME[scheme]
        png = os.path.join(donor_png, base + '.png')
        if os.path.isfile(png):
            return material(tex=png, nohq=nq, alpha_clip=base.endswith('_ca'))
        if base.endswith('_ca'):
            m = material(color=(0.0, 0.0, 0.001))
            next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = 0.0
            return m
        return material(color=FLAT[scheme])
    return pick


def turret_materials(scheme):
    co, nq = os.path.join(own_png, 'ach_lav_ad_%s_co.png' % scheme), os.path.join(own_png, 'ach_lav_ad_nohq.png')

    def pick(name, mtl):
        cls = CL.of(name)
        flat = cls in CL.GLASS
        return material(tex=co, nohq=None if flat else nq, rough=ROUGH.get(cls, 0.62), metal=METAL.get(cls, 0.0))
    return pick


def build(data, names, material_for, own=False, place=None):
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
                if own:
                    m = vn[c[2]]
                    if place:
                        m = place(name, v[c[0]][None] + m[None], False)[0] - place(name, v[c[0]][None], False)[0]
                    normals.append((m[0], -m[2], m[1]))
            polys.append(idx)
        me = bpy.data.meshes.new('p')
        me.from_pydata(points, [], polys)
        assert len(me.loops) == len(uvs)
        uv = me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', [x for c in uvs for x in c])
        me.shade_smooth()
        if own:
            me.normals_split_custom_set(normals)
        else:
            me.set_sharp_from_angle(angle=math.radians(40))
        me.materials.append(mat)
        o = bpy.data.objects.new('p', me)
        bpy.context.scene.collection.objects.link(o)
        made.append(o)
    return made


OLD_P = os.path.join(tmp, 'lav25', 'res1.obj')
NEW_P = os.path.join(tmp, 's4', 'res1.obj')
VG_P = os.path.join(tmp, 's4', 'vg.obj')
OLD, NEW, VG = read(OLD_P), read(NEW_P), read(VG_P)


def apart(data):
    """двусторонние стенки отделения совпадают по плоскости: Cycles после прозрачной задней грани теряет переднюю
    (в игре задняя просто отсекается). Свои грани корпуса раздвигаются по нормалям на 0,4 мм — только в рендере."""
    v, vt, vn, groups = data
    done = set()
    for faces in groups.values():
        for mtl, f in faces:
            if mtl.startswith('ach_lav_ad'):
                for c in f:
                    if c[0] not in done:
                        v[c[0]] += vn[c[2]] * 0.0004
                        done.add(c[0])
    return data


NEW, VG = apart(NEW), apart(VG)
TUR = read(os.path.join(models, 'uv', 'turret.obj'))
visible_hull = lambda data: [n for n in data[3] if 'zasleh' not in n]


def turret_names(variant):
    return [n for n in TUR[3] if CL.variant(n) in (None, variant)]


def posed(el=0.0, lids=0.0):
    def place(name, q, normal):
        return rig.pose_bone(np.asarray(q, float), name.split('|')[0], el, T.OPEN_G * lids, T.OPEN_C * lids)
    return place


# детали, за которыми не видно салона
HIDE = ('half_', 'slope_', 'side_sheet', 'side_frame', 'coaming', 'lid_', 'optic', 'glass_optic', 'glass_frame', 'mast', 'antenna', 'rear_',
        'pivot_hinge', 'pivot_knuckle', 'bolt_', 'smoke', 'peri', 'glass_peri', 'handle_lid', 'handle_slope', 'handle_rear', 'handle_roof',
        'handle_gunner', 'strut_gas', 'strut_flat', 'strut_plate', 'strut_pin', 'strut_clevis', 'post', 'eye', 'roof', 'strip_', 'rail_',
        'wire_antenna', 'wire_mast', 'wire_optic', 'tube_', 'box_front', 'front_box', 'drum', 'hatch_stop')

for scheme in SCHEMES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    CACHE.clear()
    lav25 = build(OLD, visible_hull(OLD), vehicle_materials(OLD_P, scheme), True)      # свои нормали донора
    hull = build(NEW, visible_hull(NEW), vehicle_materials(NEW_P, scheme), True)
    inner = build(VG, visible_hull(VG), vehicle_materials(VG_P, scheme), True)
    own = lambda names, place=None: build(TUR, names, turret_materials(scheme), True, place)
    sets = {'stinger': own(turret_names('stinger')), 'hydra': own(turret_names('hydra')),
            'open': own(turret_names('stinger'), posed(35, 1)),
            'salon': own([n for n in turret_names('stinger') if not n.split('|')[1].startswith(HIDE) and n.split('|')[0] == 'otocvez'])}

    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.62, 0.67, 0.75, 1)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3.4
    sun.data.angle = math.radians(2)
    scene.collection.objects.link(sun)
    lamps = []
    for pos_, power in (((0.62, 1.96, -0.45), 5.0), ((-0.40, 1.96, -0.52), 5.0)):
        lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'AREA'))
        lamp.data.energy, lamp.data.size = power, 0.3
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
    everything = lav25 + hull + inner + [o for s in sets.values() for o in s]
    # изнутри: обшивка донора лежит в паре миллиметров перед стенками отделения и отсекается как задняя грань, но тень
    # в Cycles всё равно даёт (в игре тени — по теневым LOD'ам), поэтому в видах салона корпус View Gunner теней не бросает
    skin = [o for o in inner + hull if 'ach_lav_ad' not in str([n.image.filepath for n in o.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image])]

    def shot(name, pos_, target, lens, size=(1400, 900), sunrot=(48, 0, 38), show=('hull', 'stinger'), old_at=None, indoor=False,
             only_scheme=None):
        if (TAGS and not any(name.startswith(t) for t in TAGS)) or (only_scheme and scheme not in only_scheme):
            return
        visible = set()
        for s in show:
            visible |= set({'hull': hull, 'inner': inner}.get(s, sets.get(s, ())))
        if old_at is not None:
            visible |= set(lav25)
            for o in lav25:
                o.location.x = old_at
        for o in everything:
            o.hide_render = o not in visible
        for lamp in lamps:
            lamp.hide_render = not indoor
        for o in skin:
            o.visible_shadow = not indoor
        bg.inputs['Strength'].default_value = 0.85
        sun.rotation_euler = tuple(math.radians(x) for x in sunrot)
        a, b = Vector((pos_[0], -pos_[2], pos_[1])), Vector((target[0], -target[2], target[1]))
        cam.location = a
        cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        cam.data.clip_start = 0.02
        scene.render.resolution_x, scene.render.resolution_y = size
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, scheme))
        bpy.ops.render.render(write_still=True)

    # рядом с LAV-25: LAV-AD в начале координат, LAV-25 в стороне
    shot('pairf', (-5.4, 7.4, 13.2), (2.0, 1.45, -0.5), 54, (1900, 950), sunrot=(48, 0, -25), old_at=4.4)
    shot('pairr', (5.4, 8.2, -13.4), (-2.0, 1.45, -0.7), 54, (1900, 950), sunrot=(48, 0, 150), old_at=-4.4)
    shot('front', (7.6, 5.0, 8.4), (0, 1.9, -0.4), 62)
    shot('rear', (-5.8, 6.6, -8.0), (0, 1.9, -0.9), 62, sunrot=(46, 0, 215))
    shot('hydra', (-8.4, 5.2, 6.4), (0, 2.0, -0.5), 66, (1200, 900), sunrot=(46, 0, -55), show=('hull', 'hydra'))
    # крупно: те же ракурсы, что в этапе 3
    for key, sunrot, variant in (('front_l', (48, 0, 45), 'stinger'), ('side_r', (46, 0, -70), 'stinger'), ('rear', (46, 0, 200), 'stinger'),
                                 ('roof', (35, 0, 20), 'stinger'), ('optic', (45, 0, 25), 'stinger'), ('front_r', (45, 0, -35), 'hydra'),
                                 ('cradle', (46, 0, -55), 'stinger')):
        d, t, lens, size = V.CLOSE[key]
        shot('c_' + key, tuple(a + b for a, b in zip(t, d)), t, lens, size, sunrot=sunrot, show=('hull', variant))
    # воротник по левому борту: башня повёрнута вперёд
    shot('collar', (V.CX + 3.0, 2.75, V.CZ + 1.25), (0.95, 1.93, V.CZ), 72, (1200, 900), sunrot=(48, 0, 70))
    shot('collar_bare', (V.CX + 2.7, 3.3, V.CZ + 1.0), (0.85, 1.9, V.CZ), 62, (1200, 900), sunrot=(48, 0, 70), show=('hull',), indoor=True)
    shot('hatches', (3.0, 5.4, 2.6), (0.1, 2.6, -0.75), 58, (1200, 900), sunrot=(35, 0, 30), show=('hull', 'open'))
    shot('salon_r', (V.CX + 2.3, 3.7, V.CZ - 2.9), (V.CX, 1.6, V.CZ), 55, (1200, 900), sunrot=(25, 0, 200), show=('salon',), indoor=True,
         only_scheme=('wdl',))
    shot('salon_f', (V.CX - 2.2, 3.6, V.CZ + 2.8), (V.CX, 1.55, V.CZ), 55, (1200, 900), sunrot=(25, 0, -30), show=('salon',), indoor=True,
         only_scheme=('wdl',))
    shot('room', (0.05, 3.9, V.CZ - 0.05), (0.1, 0.9, V.CZ - 0.04), 24, (1100, 900), sunrot=(18, 0, 30), show=('inner',), indoor=True,
         only_scheme=('wdl',))
    shot('eye_g', (0.64, 1.90, -0.98), (0.55, 1.62, 0.10), 16, (1100, 880), show=('inner', 'stinger'), indoor=True, only_scheme=('wdl',))
    shot('eye_c', (-0.42, 1.90, -0.98), (-0.35, 1.62, 0.10), 16, (1100, 880), show=('inner', 'stinger'), indoor=True, only_scheme=('wdl',))
    shot('eye_room', (0.74, 1.80, -1.60), (-0.35, 1.02, -0.20), 14, (1100, 880), show=('inner', 'salon'), indoor=True, only_scheme=('wdl',))
    print('окраска', scheme, 'готова', flush=True)
print('RENDERS DONE')
