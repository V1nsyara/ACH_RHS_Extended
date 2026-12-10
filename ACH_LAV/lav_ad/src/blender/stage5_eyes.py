# Этап 5: салон глазами сидящих, с текстурами этапа 4 (Cycles, задние грани прозрачны, как в игре).
# blender -b --factory-startup -P stage5_eyes.py -- <папка s3 (vg_t.obj vc_t.obj)> <PNG донора> <PNG своих> <lav_ad/models> <crew5.obj> <crew5.json> <выход>
import json, math, ntpath, os, sys
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'textures'))
import rig, turret as T
import classes as CL
from stage5_lib import PROXY, load_crew, stand

s3, donor_png, own_png, models, crew_obj, crew_json, out = sys.argv[sys.argv.index('--') + 1:][:7]
os.makedirs(out, exist_ok=True)
CREWCFG = json.load(open(os.path.join(models, 'crew.json'), encoding='utf-8'))
MANQ, J = load_crew(crew_obj, crew_json)
ROUGH = {'glass': 0.06, 'thermal': 0.12, 'seeker': 0.07, 'screen': 0.2, 'lamp': 0.3, 'gun': 0.45, 'steel': 0.4, 'seat': 0.75}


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
            groups.setdefault(name, []).append((mtl, [[int(i) - 1 if i else -1 for i in s.split('/')] for s in line.split()[1:]]))
    return np.array(v), vt, np.array(vn), groups


CACHE = {}


def material(color=None, tex=None, rough=0.65, clear_all=False):
    key = (color, tex, rough, clear_all)
    if key in CACHE:
        return CACHE[key]
    m = bpy.data.materials.new('m%d' % len(CACHE))
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    end = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.35
    if color:
        b.inputs['Base Color'].default_value = (*color, 1)
    if tex:
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(tex, check_existing=True)
        nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
    if clear_all:
        b.inputs['Alpha'].default_value = 0.0
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    nt.links.new(b.outputs['BSDF'], mix.inputs[1])
    nt.links.new(clear.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], end.inputs['Surface'])
    CACHE[key] = m
    return m


def hull_pick(path):
    tex = json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))

    def pick(name, mtl):
        t = tex.get(mtl, '')
        if t.startswith('#'):
            return material(color=(0.02, 0.03, 0.03), rough=0.25)
        base = ntpath.splitext(ntpath.basename(t))[0].lower()
        if base in ('', 'bis_klan', 'clear_empty'):
            return material(color=(0.0, 0.0, 0.0), clear_all=True)
        if base.startswith('ach_lav_ad_'):
            return material(tex=os.path.join(own_png, 'ach_lav_ad_wdl_co.png'))
        png = os.path.join(donor_png, base + '.png')
        if os.path.isfile(png):
            return material(tex=png)
        return material(color=(0.04, 0.045, 0.035), clear_all=base.endswith('_ca'))
    return pick


def turret_pick(name, mtl):
    return material(tex=os.path.join(own_png, 'ach_lav_ad_wdl_co.png'), rough=ROUGH.get(CL.of(name), 0.62))


def build(data, names, pick, own_normals=True):
    v, vt, vn, groups = data
    by_mat = {}
    for name in names:
        for mtl, f in groups[name]:
            if len({c[0] for c in f}) == len(f):
                by_mat.setdefault(pick(name, mtl), []).append((name, f))
    made = []
    for mat, faces in by_mat.items():
        points, normals, polys, uvs, at = [], [], [], [], {}
        for name, f in faces:
            idx = []
            for c in f:
                key = (name, c[0])
                if key not in at:
                    q = v[c[0]]
                    at[key] = len(points)
                    points.append((q[0], -q[2], q[1]))
                idx.append(at[key])
                uvs.append(vt[c[1]] if len(c) > 1 and c[1] >= 0 else (0, 0))
                m = vn[c[2]]
                normals.append((m[0], -m[2], m[1]))
            polys.append(idx)
        me = bpy.data.meshes.new('p')
        me.from_pydata(points, [], polys)
        uv = me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', [x for c in uvs for x in c])
        me.shade_smooth()
        me.normals_split_custom_set(normals)
        me.materials.append(mat)
        o = bpy.data.objects.new('p', me)
        bpy.context.scene.collection.objects.link(o)
        made.append(o)
    return made


def apart(data):
    """двусторонние стенки отделения раздвигаются на 0,4 мм — только в рендере (wiki 03)."""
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


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
hulls = {}
skins = []
for tag in ('vg', 'vc'):
    path = os.path.join(s3, tag + '_t.obj')
    data = apart(read(path))
    hulls[tag] = build(data, [n for n in data[3] if 'zasleh' not in n], hull_pick(path))
    skins += [o for o in hulls[tag] if 'ach_lav_ad' not in str([n.image.filepath for n in o.data.materials[0].node_tree.nodes
                                                                 if n.type == 'TEX_IMAGE' and n.image])]
TUR = read(os.path.join(models, 'uv', 'turret.obj'))
turret = build(TUR, [n for n in TUR[3] if CL.variant(n) in (None, 'stinger')], turret_pick)


def body(role, color, head=True):
    r = stand(MANQ, J, 'in', PROXY[role])['body']
    v, f = r
    if not head:
        h = np.array(J['in']['head']) + PROXY[role] + np.array((0.0, 0.05, 0.0))
        near = np.linalg.norm(v - h, axis=1) < 0.20
        f = [fc for fc in f if not any(near[i] for i in fc)]
    me = bpy.data.meshes.new('man')
    me.from_pydata([(p[0], -p[2], p[1]) for p in v], [], f)
    me.materials.append(material(color=color, rough=0.9))
    o = bpy.data.objects.new('man', me)
    scene.collection.objects.link(o)
    return o


OLIVE = (0.075, 0.085, 0.045)
men = {(role, head): body(role, OLIVE, head) for role in ('gunner', 'commander') for head in (True, False)}

world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes['Background']
bg.inputs['Color'].default_value = (0.02, 0.02, 0.022, 1)              # дыры проверяются лучами (stage5_raise.py)
bg.inputs['Strength'].default_value = 0.8
for pos, power in (((0.62, 1.98, -0.45), 5.0), ((-0.40, 1.98, -0.52), 5.0), ((0.62, 2.45, -0.75), 2.5), ((-0.42, 2.45, -0.75), 2.5),
                   ((0.62, 1.55, -1.05), 1.2), ((-0.42, 1.55, -1.05), 1.2)):
    lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'AREA'))
    lamp.data.energy, lamp.data.size = power, 0.3
    lamp.location = (pos[0], -pos[2], pos[1])
    scene.collection.objects.link(lamp)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'OPTIX'
    scene.cycles.device = 'GPU'
except Exception:
    pass
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 32
scene.render.use_persistent_data = True
scene.view_settings.view_transform = 'Standard'

LOOK = {'fwd': (0, -0.22, 1), 'left': (1, -0.25, 0.02), 'right': (-1, -0.25, 0.02), 'back': (0.001, -0.25, -1),
        'up': (0.001, 0.9, 0.45), 'down': (0.001, -0.85, 0.5)}


def shot(name, lod, who, look, back=0.0):
    for tag, objs in hulls.items():
        for o in objs:
            o.hide_render = tag != lod
    for o in skins:
        o.visible_shadow = False
    for (role, head), o in men.items():
        o.hide_render = head != (role != who)                          # себя — без головы, соседа — целиком
    eye = CREWCFG['eyes'][who]
    eye = (eye[0], eye[1], eye[2] - back)
    d = LOOK[look]
    a = Vector((eye[0], -eye[2], eye[1]))
    b = a + Vector((d[0], -d[2], d[1]))
    cam.location = a
    cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 15
    cam.data.clip_start = 0.03
    scene.render.resolution_x, scene.render.resolution_y = 960, 640
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)


for who in ('gunner', 'commander'):
    for look in LOOK:
        shot('eye_%s_%s' % (who[0], look), 'vg', who, look)
    for look in ('left', 'right'):                                 # на 6 см назад: перегородка View Cargo лежит в z -0,68
        for lod in ('vc', 'vg'):
            shot('%s_%s_%s' % (lod, who[0], look), lod, who, look, back=0.06)
print('renders done')
