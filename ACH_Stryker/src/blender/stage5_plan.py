# Этап 5, рабочие разрезы салона с сеткой: вид сверху по высотам, сбоку по половинам, поперёк по z.
# blender -b --factory-startup -P stage5_plan.py -- <салон.obj> <PNG RHS> <выход> [манекены.obj ...]
# Рядом с салоном должен лежать <салон>.textures.json (mlod_obj.js).
import json, math, ntpath, os, sys
import bpy, bmesh
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
src, png, out = a[:3]
extra = a[3:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

B = lambda p: Vector((p[0], -p[2], p[1]))            # (x влево, y вверх, z вперёд) -> Blender


def emit(name, color=None, tex=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.85
    if color:
        b.inputs['Base Color'].default_value = (*color, 1)
    if tex and os.path.isfile(tex):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(tex, check_existing=True)
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m


def read(path):
    v, vt, groups, name, mtl = [], [], {}, '', ''
    for line in open(path, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(x) for x in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(x) for x in line.split()[1:3]])
        elif k == 'o ':
            name = line[2:].strip()
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif k == 'f ':
            groups.setdefault((name, mtl), []).append([[int(i) - 1 if i else -1 for i in s.split('/')] for s in line.split()[1:]])
    return v, vt, groups


v, vt, groups = read(src)
tex = json.load(open(src[:-4] + '.textures.json', encoding='utf-8'))
mats = {}
faces_all = []                                        # (материал, углы)
for (name, mtl), faces in groups.items():
    if 'muzzleflash' in name:
        continue
    t = tex.get(mtl, '')
    if t.startswith('#') or not t:
        key, args = 'proc', {'color': (0.10, 0.11, 0.10)}
    else:
        key = ntpath.splitext(ntpath.basename(t))[0].lower()
        args = {'color': (0.20, 0.21, 0.19), 'tex': os.path.join(png, key + '.png')}
    if key.endswith('_ca'):
        continue
    if key not in mats:
        mats[key] = emit(key, **args)
    faces_all.extend((key, f) for f in faces)

COL = [(0.9, 0.35, 0.03), (0.05, 0.35, 0.9), (0.1, 0.65, 0.15), (0.7, 0.05, 0.5)]
men = []
for k, path in enumerate(extra):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path, forward_axis='NEGATIVE_Z', up_axis='Y')
    for o in set(bpy.data.objects) - before:
        # OBJ в (x, y, z вперёд): импорт «Y вверх, -Z вперёд» даёт Blender (x, -z, y)
        o.data.materials.clear()
        o.data.materials.append(emit(o.name, color=COL[len(men) % len(COL)]))
        men.append(o)


def build(keep):
    by = {}
    for key, f in faces_all:
        pts = [v[c[0]] for c in f]
        c = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
        if keep(c) and len({c_[0] for c_ in f}) == len(f):
            by.setdefault(key, []).append(f)
    made = []
    for key, faces in by.items():
        used = sorted({c[0] for f in faces for c in f})
        remap = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(key)
        me.from_pydata([B(v[i]) for i in used], [], [[remap[c[0]] for c in f] for f in faces])
        loops = [c for f in faces for c in f]
        if len(loops) == len(me.loops):
            uv = me.uv_layers.new(name='UVMap')
            uv.data.foreach_set('uv', [x for c in loops for x in vt[c[1]]])
        me.materials.append(mats[key])
        o = bpy.data.objects.new(key, me)
        scene.collection.objects.link(o)
        made.append(o)
    return made


def line_obj(name, segs, color, r=0.004):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    for p, q in segs:
        s = cu.splines.new('POLY')
        s.points.add(1)
        s.points[0].co = (*B(p), 1)
        s.points[1].co = (*B(q), 1)
    o = bpy.data.objects.new(name, cu)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*color, 1)
    nt.links.new(e.outputs['Emission'], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    cu.materials.append(m)
    scene.collection.objects.link(o)
    return o


def label(text, p, rot, size=0.08):
    cu = bpy.data.curves.new(text, 'FONT')
    cu.body, cu.size, cu.align_x, cu.align_y = text, size, 'CENTER', 'CENTER'
    o = bpy.data.objects.new(text, cu)
    o.location = B(p)
    o.rotation_euler = rot
    m = bpy.data.materials.new(text)
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (0, 0, 0, 1)
    nt.links.new(e.outputs['Emission'], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    cu.materials.append(m)
    scene.collection.objects.link(o)
    return o


world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.75, 0.78, 0.82, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 2.0
scene.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'

AX = (-0.005, -0.866)


def shot(name, keep, view, scale, size, centre):
    made = build(keep)
    for o in men:
        o.hide_render = False
    marks = []
    steps = [round(-4 + 0.5 * i, 2) for i in range(17)]
    if view == 'top':
        Y = 3.0
        for z in steps:
            if abs(z - centre[2]) < scale / 2:
                marks.append(label('z %g' % z, (-1.58, Y, z), (0, 0, math.radians(90)), 0.07))
                marks.append(line_obj('g', [((-1.45, Y, z), (-1.25, Y, z)), ((1.25, Y, z), (1.45, Y, z))], (0, 0, 0)))
        for x in (-1.0, -0.5, 0, 0.5, 1.0):
            marks.append(label('x %g' % x, (x, Y, centre[2] + scale / 2 - 0.12), (0, 0, math.radians(90)), 0.07))
        ring = [(AX[0] + 0.97 * math.cos(2 * math.pi * i / 64), Y, AX[1] + 0.97 * math.sin(2 * math.pi * i / 64)) for i in range(65)]
        marks.append(line_obj('basket', list(zip(ring, ring[1:])), (1, 0, 0)))
        cam.location = B((centre[0], 8, centre[2]))
        cam.rotation_euler = (0, 0, math.radians(90))      # нос вверх кадра
        sun.rotation_euler = (math.radians(25), 0, math.radians(40))
        # нос (+z) -> -Y Blender; камера повёрнута так, чтобы он был вверху
        cam.rotation_euler = (0, 0, math.radians(180))
    elif view in ('left', 'right'):
        s = 1 if view == 'left' else -1
        X = s * 3.0
        for y in (0.5, 1.0, 1.5, 2.0, 2.5):
            marks.append(line_obj('g', [((X, y, -3.9), (X, y, -3.6))], (0, 0, 0)))
            marks.append(label('y %g' % y, (X, y + 0.06, -3.75), (math.radians(90), 0, math.radians(90 * s))))
        for z in steps:
            if abs(z - centre[2]) < scale / 2:
                marks.append(label('z %g' % z, (X, 0.25, z), (math.radians(90), 0, math.radians(90 * s))))
                marks.append(line_obj('g', [((X, 0.32, z), (X, 0.45, z))], (0, 0, 0)))
        marks.append(line_obj('b', [((X, 0.5, AX[1] + k), (X, 1.85, AX[1] + k)) for k in (-0.97, 0.97)], (1, 0, 0)))
        cam.location = B((s * 8, centre[1], centre[2]))
        cam.rotation_euler = (math.radians(90), 0, math.radians(90 * s))
        sun.rotation_euler = (math.radians(55), 0, math.radians(60 * s + 20))
    else:                                                  # поперёк: смотрим вперёд (+z)
        Z = centre[2] - 1.2
        for y in (0.5, 1.0, 1.5, 2.0, 2.5):
            marks.append(line_obj('g', [((1.5, y, Z), (1.75, y, Z)), ((-1.75, y, Z), (-1.5, y, Z))], (0, 0, 0)))
            marks.append(label('y %g' % y, (1.66, y + 0.06, Z), (math.radians(90), 0, math.radians(180)), 0.07))
        for x in (-1.0, -0.5, 0, 0.5, 1.0):
            marks.append(line_obj('g', [((x, 0.25, Z), (x, 0.34, Z))], (0, 0, 0)))
            marks.append(label('x %g' % x, (x, 0.18, Z), (math.radians(90), 0, math.radians(180)), 0.07))
        cam.location = B((centre[0], centre[1], -9))
        cam.rotation_euler = (B((0, 0, 1))).to_track_quat('-Z', 'Y').to_euler()
        sun.rotation_euler = (math.radians(60), 0, math.radians(180 + 25))
    cam.data.ortho_scale = scale
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)
    for o in made + marks:
        bpy.data.objects.remove(o)


# сверху: нос вверху, левый борт слева
for tag, cut in (('top_high', 1.78), ('top_mid', 1.40), ('top_low', 1.05)):
    shot(tag, lambda c, cut=cut: c[1] < cut and c[2] < 0.9, 'top', 4.6, (1000, 1500), (0, 0, -1.25))
shot('side_left', lambda c: 0.05 < c[0] < 0.97, 'left', 4.6, (1600, 900), (0, 1.35, -1.25))
shot('side_mid', lambda c: -0.3 < c[0] < 0.3, 'left', 4.6, (1600, 900), (0, 1.35, -1.25))
shot('side_right', lambda c: -0.97 < c[0] < -0.05, 'right', 4.6, (1600, 900), (0, 1.35, -1.25))
for z in (-0.3, -0.9, -1.5, -2.3):
    shot('cross_%02d' % int(-z * 10), lambda c, z=z: z - 0.05 < c[2] < z + 0.35, 'front', 3.8, (1200, 900), (0, 1.35, z))
