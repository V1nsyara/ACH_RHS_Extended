# Этап 4: рендеры окрасок. M1129 (корпус этапов 1–3 с текстурами RHS, свои узлы со своим атласом, M240B с текстурами
# RHS) рядом с M1126 RHS; свет один. Это рендер Blender, а не игра: карты _as и _smdi учитываются приблизительно.
# blender -b --factory-startup -P stage4_render.py -- <tmp> <папка PNG своих текстур> <src/models> <выход> [теги или окраски]
import json, math, ntpath, os, sys
import bpy
import numpy as np
from mathutils import Vector

tmp, own_png, models, out = sys.argv[sys.argv.index('--') + 1:][:4]
only = sys.argv[sys.argv.index('--') + 5:]
rhs_png = os.path.join(tmp, 'rhspng')
os.makedirs(out, exist_ok=True)
CAMOS = [c for c in only if c in ('wd', 'd', 'od')] or ['wd', 'd', 'od']
TAGS = [c for c in only if c not in ('wd', 'd', 'od')]
SUF = {'wd': '', 'd': '_d', 'od': '_od'}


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


def build(tag, data, names, material_for, move=None, own=False):
    """один объект Blender на материал; move(точки, это_нормали) -> точки в координатах замеров."""
    v, vt, vn, groups = data
    if move is not None:
        v, vn = move(v, False), move(vn, True)
    by_mat = {}
    for name in names:
        for mtl, f in groups[name]:
            if len({c[0] for c in f}) == len(f):
                by_mat.setdefault(material_for(name, mtl), []).append(f)
    made = []
    for mat, faces in by_mat.items():
        used = sorted({c[0] for f in faces for c in f})
        remap = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(tag)
        me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[remap[c[0]] for c in f] for f in faces])
        uv = me.uv_layers.new(name='UVMap')
        loops = [c for f in faces for c in f]
        assert len(loops) == len(me.loops)
        uv.data.foreach_set('uv', [x for c in loops for x in (vt[c[1]] if len(c) > 1 and c[1] >= 0 else (0, 0))])
        me.shade_smooth()
        if own:
            me.normals_split_custom_set([(vn[c[2]][0], -vn[c[2]][2], vn[c[2]][1]) for c in loops])
        else:                                       # модели RHS: нормали по углу, свои нормали тут роняли Blender
            me.set_sharp_from_angle(angle=math.radians(40))
        me.materials.append(mat)
        o = bpy.data.objects.new(tag, me)
        scene.collection.objects.link(o)
        made.append(o)
    return made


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


def rhs_materials(path, camo):
    tex = json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))

    def pick(name, mtl):
        t = tex.get(mtl, '')
        if t.startswith('#'):
            return material(color=(0.02, 0.03, 0.03), rough=0.25)
        base = ntpath.splitext(ntpath.basename(t))[0].lower()
        if base.startswith('rhsusf_m1126_') and base.endswith(('_co', '_ca')):
            png = os.path.join(rhs_png, base[:-3] + SUF[camo] + base[-3:] + '.png')
            if not os.path.isfile(png):
                png = os.path.join(rhs_png, base + '.png')
            if os.path.isfile(png):
                nq = os.path.join(rhs_png, 'rhsusf_m1126_hull_nohq.png') if '_hull_' in base else None
                return material(tex=png, nohq=nq, alpha_clip=base.endswith('_ca'))
        png = os.path.join(rhs_png, base + '.png')
        if os.path.isfile(png):
            return material(tex=png, alpha_clip=base.endswith('_ca'), rough=0.45 if base.startswith('m240') else 0.62)
        if base.endswith('_ca'):
            m = material(color=(0.0, 0.0, 0.001))
            next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = 0.0
            return m
        return material(color={'wd': (0.05, 0.06, 0.035), 'd': (0.25, 0.19, 0.12), 'od': (0.09, 0.08, 0.05)}[camo])
    return pick


P = json.load(open(os.path.join(models, 'mortar', 'pivots.json'), encoding='utf-8'))
DT = json.load(open(os.path.join(models, 'details', 'details.json'), encoding='utf-8'))
ATLAS = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
rhs_obj = os.path.join(tmp, 's1', 'rhs', 'res1.obj')
hull_obj = os.path.join(tmp, 's1', 'new', 'res1.obj')
vc_obj = os.path.join(tmp, 's1', 'new', 'vc.obj')
gun_obj = os.path.join(tmp, 'm240', 'pintle.obj')
RHS, HULL, VC, GUN = read(rhs_obj), read(hull_obj), read(vc_obj), read(gun_obj)
OWN = {f: read(os.path.join(models, 'uv', f + '.obj')) for f in ('mortar', 'roof', 'stowage')}


def hatch_move(side, deg):
    h = P['hatch_%s_axis' % ('l' if side > 0 else 'r')]['a']
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def move(v, normal):
        o = (0.0, 0.0) if normal else (h[0], h[1])
        inward, up = (o[0] - v[:, 0]) * side, v[:, 1] - o[1]
        i2, u2 = inward * c - up * s, up * c + inward * s
        return np.stack([o[0] - i2 * side, u2 + o[1], v[:, 2]], 1)
    return move


def gun_move(v, normal):
    rule = DT['mg']['gun_from_rhs']
    pin, pivot = np.array(rule['pin']), np.array(DT['mg']['pivot'])
    q = v if normal else v - pin
    r = np.stack([q[:, 2], q[:, 1], -q[:, 0]], 1)
    return r if normal else r + pivot


def shift(dx):
    return lambda v, normal: v if normal else v + np.array([dx, 0, 0])


LIVE = ('mortar_base', 'otocvez', 'otochlaven', 'recoil', 'strut_low', 'strut_up')
MORTAR_BONES = {}
for n in OWN['mortar'][3]:
    MORTAR_BONES.setdefault(n.split('|')[0], []).append(n)

for camo in CAMOS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    CACHE.clear()
    co = os.path.join(own_png, 'ach_m1129_%s_co.png' % camo)
    nq = os.path.join(own_png, 'ach_m1129_nohq.png')

    def own_material(file):
        def pick(name, mtl):
            cls = ATLAS['class'][name]
            if cls in ('glass', 'vial', 'lamp'):
                return material(tex=co, rough=0.07)
            if cls == 'screen':
                return material(tex=co, rough=0.22)
            if cls.startswith('mine_'):
                return material(tex=co, nohq=nq, rough=0.42, metal=0.7 if cls in ('mine_fuze', 'mine_primer') else 0.0)
            if cls in ('gun', 'steel'):
                return material(tex=co, nohq=nq, rough=0.45, metal=0.45)
            if cls == 'brass':
                return material(tex=co, nohq=nq, rough=0.35, metal=0.75)
            return material(tex=co, nohq=nq)
        return pick

    def own(file, names, move=None):
        return build(file, OWN[file], names, own_material(file), move, own=True)

    rhs_set = build('rhs', RHS, [n for n in RHS[3] if 'muzzleflash' not in n], rhs_materials(rhs_obj, camo))
    hull = build('hull', HULL, [n for n in HULL[3] if 'muzzleflash' not in n], rhs_materials(hull_obj, camo))
    vc = build('vc', VC, [n for n in VC[3] if 'muzzleflash' not in n], rhs_materials(vc_obj, camo))
    drop = set(DT['mg']['gun_from_rhs']['drop'])
    gun = build('gun', GUN, [n for n in GUN[3] if n.split('|')[-1] not in drop], rhs_materials(gun_obj, camo), gun_move)
    fixed = own('roof', list(OWN['roof'][3])) + own('stowage', list(OWN['stowage'][3])) \
        + own('mortar', MORTAR_BONES['mortar_base'] + MORTAR_BONES['hinge_base'])
    live = own('mortar', [n for b in LIVE[1:] for n in MORTAR_BONES[b]])
    stowed = own('mortar', MORTAR_BONES['stowed'])
    opened = own('mortar', MORTAR_BONES['hatch_l'], hatch_move(1, P['hatch_open_deg'])) \
        + own('mortar', MORTAR_BONES['hatch_r'], hatch_move(-1, P['hatch_open_deg']))
    closed = own('mortar', MORTAR_BONES['hatch_l']) + own('mortar', MORTAR_BONES['hatch_r'])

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
    for pos_, power in (((0.55, 1.98, -1.35), 9.0), ((-0.6, 1.95, -2.7), 7.0)):
        lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'AREA'))
        lamp.data.energy, lamp.data.size = power, 0.35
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
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 32
    scene.view_settings.view_transform = 'Standard'
    everything = rhs_set + hull + vc + gun + fixed + live + stowed + opened + closed
    STATE = {'open': hull + gun + fixed + live + opened, 'closed': hull + gun + fixed + stowed + closed,
             'inside': vc + fixed + stowed + closed}

    def shot(name, pos_, target, lens, size=(1500, 900), sunrot=(48, 0, 38), state='open', rhs_at=None, inside=False):
        if TAGS and not any(name.startswith(t) for t in TAGS):
            return
        visible = set(STATE[state])
        if rhs_at is not None:
            visible |= set(rhs_set)
            for o in rhs_set:
                o.location.x = rhs_at
        for o in everything:
            o.hide_render = o not in visible
        for lamp in lamps:
            lamp.hide_render = not inside
        bg.inputs['Strength'].default_value = 0.85
        sun.rotation_euler = tuple(math.radians(x) for x in sunrot)
        a, b = Vector((pos_[0], -pos_[2], pos_[1])), Vector((target[0], -target[2], target[1]))
        cam.location = a
        cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        cam.data.clip_start = 0.02
        scene.render.resolution_x, scene.render.resolution_y = size
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, camo))
        bpy.ops.render.render(write_still=True)

    # рядом с RHS
    shot('pairf', (2.3, 6.6, 13.6), (2.3, 1.35, -0.5), 56, (1900, 900), rhs_at=4.6)
    shot('pairr', (-2.3, 8.0, -13.8), (-2.3, 1.35, -0.7), 56, (1900, 900), sunrot=(48, 0, 215), rhs_at=-4.6)
    shot('front', (8.2, 5.4, 9.0), (0, 1.75, -0.4), 62)
    shot('rear', (-5.6, 6.8, -8.2), (0, 1.75, -1.1), 62, sunrot=(46, 0, 215))
    shot('shut', (-5.6, 6.8, -8.2), (0, 1.75, -1.1), 62, sunrot=(46, 0, 215), state='closed')
    # крупно
    shot('mortar', (-1.9, 3.75, -0.05), (0.0, 1.55, -1.98), 42, (1100, 880), sunrot=(30, 0, -35))
    shot('mortar_b', (1.75, 3.6, -3.95), (-0.02, 1.5, -1.95), 45, (1100, 880), sunrot=(30, 0, 160))
    shot('mg', (-2.05, 3.45, 1.05), (-0.45, 2.56, -0.18), 55, (1100, 880), sunrot=(48, 0, -50))
    shot('mg_back', (0.85, 3.35, -1.35), (-0.45, 2.6, -0.12), 55, (1100, 880), sunrot=(40, 0, 120))
    shot('smoke', (2.15, 3.05, 1.15), (1.13, 2.18, 0.03), 62, (1100, 880), sunrot=(48, 0, 50))
    shot('under', (-1.25, 3.95, -2.12), (1.15, 2.45, -2.15), 45, (1100, 880), sunrot=(35, 0, -75))
    shot('sight', (-0.98, 2.55, -1.02), (-0.08, 1.80, -1.86), 60, (1100, 880), sunrot=(35, 0, -20), inside=True)
    shot('screen', (-0.30, 2.30, -1.22), (-0.075, 1.915, -1.80), 80, (1100, 880), sunrot=(35, 0, -20), inside=True)
    shot('rack', (-0.08, 2.30, -1.65), (0.57, 1.14, -2.90), 44, (1100, 880), sunrot=(25, 0, -20), inside=True)
    shot('tubes', (-0.05, 2.08, -1.05), (1.04, 1.45, -2.12), 40, (1100, 880), sunrot=(25, 0, -60), inside=True)
    shot('mine', (0.30, 1.62, -2.08), (0.55, 1.17, -2.85), 66, (1100, 880), sunrot=(25, 0, 0), inside=True)
    shot('bay', (-0.25, 3.8, -0.35), (0.05, 1.15, -2.45), 31, (1100, 880), sunrot=(22, 0, -15), inside=True)
    shot('stowed', (0.62, 1.40, -0.90), (-0.25, 1.78, -2.45), 19, (1100, 880), state='inside', inside=True)
    print('окраска', camo, 'готова', flush=True)
print('RENDERS DONE')
