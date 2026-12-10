# Этап 4: рендеры окрасок. Слева на кадре M1128 (корпус этапа 1, своя башня, M2), справа M1126 RHS; свет один.
# blender -b --factory-startup -P stage4_render.py -- <RHS res1.obj> <корпус res1.obj> <turret.obj> <M2.obj> dx dy dz
#         <PNG RHS> <PNG своих текстур> <выход> [окраски через запятую]
import json, math, ntpath, os, sys
import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
rhs_obj, hull_obj, turret_obj, m2_obj = a[:4]
M2_OFF = [float(x) for x in a[4:7]]
rhs_png, own_png, out = a[7:10]
CAMOS = a[10].split(',') if len(a) > 10 else ['wd', 'd', 'od']
SUF = {'wd': '', 'd': '_d', 'od': '_od'}
os.makedirs(out, exist_ok=True)


def read(path):
    """OBJ с v/vt/vn -> {(объект, материал): грани} и массивы."""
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


def build(tag, data, offset, material_for, skip=lambda n: False):
    v, vt, vn, groups = data
    made = []
    by_mat = {}
    for (name, mtl), faces in groups.items():
        if skip(name):
            continue
        by_mat.setdefault(material_for(name, mtl), []).extend(faces)
    for mat, faces in by_mat.items():
        faces = [f for f in faces if len({c[0] for c in f}) == len(f)]       # вырожденные грани Blender не переносит
        used = sorted({c[0] for f in faces for c in f})
        remap = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(tag)
        me.from_pydata([(v[i][0] + offset[0], -(v[i][2] + offset[2]), v[i][1] + offset[1]) for i in used], [], [[remap[c[0]] for c in f] for f in faces])
        uv = me.uv_layers.new(name='UVMap')
        loops = [c for f in faces for c in f]
        if len(loops) == len(me.loops):
            uv.data.foreach_set('uv', [x for c in loops for x in (vt[c[1]] if len(c) > 1 and c[1] >= 0 else (0, 0))])
            me.shade_smooth()
            if tag in ('turret', 'm2'):
                me.normals_split_custom_set([(vn[c[2]][0], -vn[c[2]][2], vn[c[2]][1]) for c in loops])
            else:                                   # корпус RHS: нормали по углу, свои нормали тут роняли Blender
                me.set_sharp_from_angle(angle=math.radians(40))
        me.materials.append(mat)
        o = bpy.data.objects.new(tag, me)
        scene.collection.objects.link(o)
        made.append(o)
    return made


CACHE = {}


def material(color=None, tex=None, nohq=None, rough=0.62, alpha_clip=False):
    key = (color, tex, nohq, rough, alpha_clip)
    if key in CACHE:
        return CACHE[key]
    m = bpy.data.materials.new('m%d' % len(CACHE))
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out_node = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value = rough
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
        base = ntpath.splitext(ntpath.basename(t))[0]
        if base.startswith('rhsusf_m1126_') and base.endswith(('_co', '_ca')):
            variant = base[:-3] + SUF[camo] + base[-3:]
            png = os.path.join(rhs_png, variant + '.png')
            if not os.path.isfile(png):
                png = os.path.join(rhs_png, base + '.png')
            if os.path.isfile(png):
                nq = os.path.join(rhs_png, 'rhsusf_m1126_hull_nohq.png') if '_hull_' in base else None
                return material(tex=png, nohq=nq, alpha_clip=base.endswith('_ca'))
        png = os.path.join(rhs_png, base + '.png')
        if os.path.isfile(png):
            return material(tex=png, alpha_clip=base.endswith('_ca'))
        if base.endswith('_ca'):
            m = material(color=(0.0, 0.0, 0.0))
            m.node_tree.nodes[next(n.name for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')].inputs['Alpha'].default_value = 0.0
            return m
        return material(color={'wd': (0.05, 0.06, 0.035), 'd': (0.25, 0.19, 0.12), 'od': (0.09, 0.08, 0.05)}[camo])
    return pick


rhs_data, hull_data, tur_data, m2_data = read(rhs_obj), read(hull_obj), read(turret_obj), read(m2_obj)
for camo in CAMOS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    CACHE.clear()
    own = material(tex=os.path.join(own_png, 'ach_st_turret_%s_co.png' % camo), nohq=os.path.join(own_png, 'ach_st_turret_nohq.png'))
    glass = material(color=(0.012, 0.022, 0.03), rough=0.08)
    rhs_vehicle = build('rhs', rhs_data, (4.6, 0, 0), rhs_materials(rhs_obj, camo), skip=lambda n: 'muzzleflash' in n)
    ours = build('hull', hull_data, (0, 0, 0), rhs_materials(hull_obj, camo), skip=lambda n: 'muzzleflash' in n)
    ours += build('turret', tur_data, (0, 0, 0), lambda n, m: glass if n.split('|')[1].startswith('glass') else own)
    ours += build('m2', m2_data, M2_OFF, lambda n, m: material(tex=os.path.join(rhs_png, 'm2_co.png'), rough=0.45))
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

    def shot(name, pos, target, lens, size, sunrot=(48, 0, 38), hide=()):
        for o in rhs_vehicle + ours:
            o.hide_render = o in hide
        sun.rotation_euler = tuple(math.radians(x) for x in sunrot)
        P, T = Vector((pos[0], -pos[2], pos[1])), Vector((target[0], -target[2], target[1]))
        cam.location = P
        cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        scene.render.resolution_x, scene.render.resolution_y = size
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, camo))
        bpy.ops.render.render(write_still=True)

    shot('pair', (2.3, 5.4, 15.0), (2.3, 1.35, 0.0), 58, (1800, 900))
    shot('front', (8.2, 4.9, 9.0), (0, 1.65, -0.1), 62, (1500, 900), hide=rhs_vehicle)
    shot('rear', (-7.6, 5.4, -9.0), (0, 1.65, -0.5), 62, (1500, 900), sunrot=(48, 0, 215), hide=rhs_vehicle)
    shot('seam', (3.4, 3.6, 1.7), (0.15, 2.15, -0.75), 62, (1500, 900), hide=rhs_vehicle)
    shot('turret', (-3.8, 4.2, -2.4), (-0.2, 2.45, -1.0), 55, (1500, 900), sunrot=(48, 0, 235), hide=rhs_vehicle)
    print('окраска', camo, 'готова', flush=True)
