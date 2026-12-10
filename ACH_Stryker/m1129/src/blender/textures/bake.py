# Этап 4: запекание карт атласа своих узлов M1129.
# blender -b --factory-startup <src/models/uv/atlas.blend> -P bake.py -- <src/models> <корпус без крышек.obj> <папка карт>
# Пишет *.npy: pos, nrm, oid (номер тела из atlas.json) — в настоящих положениях; edge, ao, tan — с разнесёнными узлами.
#
# Кто кого затеняет:
#   - боевой миномёт, походная копия и каждая створка — только сами себя (в игре они двигаются);
#   - крыша и боеукладка — сами себя и корпус (мины — вместе с тенью на стойках);
#   - образец мины — только своя обойма и поддон или свой тубус (они круглые, годятся всем копиям);
#   - образец головки крепежа — только площадка под ней.
import json, math, os, re, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

models, hull_obj, maps = sys.argv[sys.argv.index('--') + 1:][:3]
os.makedirs(maps, exist_ok=True)
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
SIZE = A['size']
scene = bpy.context.scene
names = [n for _, n in A['parts']]
objs = {n: bpy.data.objects[n] for n in names}
COPY, KIND = A['copy'], A['kind']
bake_names = [n for n in names if n not in COPY]
bone = lambda n: n.split('|')[0]
body = lambda n: n.split('|')[1]

for i, n in enumerate(names):
    a = objs[n].data.attributes.new('oid', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.full(len(objs[n].data.vertices), i, np.float32))

# ---------- видеокарта ----------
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
            print('запекание на видеокарте', kind)
            break
    except Exception:
        pass
scene.render.bake.margin = 8
scene.render.bake.margin_type = 'EXTEND'
mat = bpy.data.materials.new('bake')
mat.use_nodes = True
nt = mat.node_tree
for o in objs.values():
    o.data.materials.clear()
    o.data.materials.append(mat)


def link(src, name):
    """копия тела-заслонки (в атлас не пишется)."""
    o = bpy.data.objects.new(name, src.data.copy())
    o.matrix_world = src.matrix_world.copy()
    scene.collection.objects.link(o)
    return o


def move(o, offset):
    o.data.transform(Matrix.Translation(offset))


def join(parts):
    for o in scene.collection.objects:
        o.select_set(False)
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


def bake(target, name, build, kind='EMIT', samples=1, size=SIZE, **kw):
    nt.nodes.clear()
    out_n = nt.nodes.new('ShaderNodeOutputMaterial')
    build(nt, out_n)
    img = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.nodes.active = tex
    for o in scene.collection.objects:
        o.select_set(o is target)
    bpy.context.view_layer.objects.active = target
    scene.cycles.samples = samples
    bpy.ops.object.bake(type=kind, use_clear=True, **kw)
    a = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(size, size, 4)[::-1]                    # строки сверху вниз
    if name == 'oid':
        np.save(os.path.join(maps, name + '.npy'), np.rint(a[..., 0]).astype(np.int16))
    else:
        np.save(os.path.join(maps, name + '.npy'), a[..., :3] if name == 'pos' else a[..., :3].astype(np.float16))
    print('карта', name, size, flush=True)
    bpy.data.images.remove(img)


def emit(nt, out_n, socket):
    e = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(socket, e.inputs['Color'])
    nt.links.new(e.outputs['Emission'], out_n.inputs['Surface'])


def pos(nt, out_n):
    emit(nt, out_n, nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'])


def nrm(nt, out_n):
    emit(nt, out_n, nt.nodes.new('ShaderNodeNewGeometry').outputs['True Normal'])


def oid(nt, out_n):
    i = nt.nodes.new('ShaderNodeAttribute')
    i.attribute_name = 'oid'
    emit(nt, out_n, i.outputs['Fac'])


def edge(nt, out_n):
    bev = nt.nodes.new('ShaderNodeBevel')
    bev.samples = 16
    bev.inputs['Radius'].default_value = 0.010
    g = nt.nodes.new('ShaderNodeNewGeometry')
    d = nt.nodes.new('ShaderNodeVectorMath')
    d.operation = 'DOT_PRODUCT'
    nt.links.new(bev.outputs['Normal'], d.inputs[0])
    nt.links.new(g.outputs['Normal'], d.inputs[1])
    m = nt.nodes.new('ShaderNodeMath')
    m.operation = 'SUBTRACT'
    m.inputs[0].default_value = 1.0
    nt.links.new(d.outputs['Value'], m.inputs[1])
    emit(nt, out_n, m.outputs['Value'])


def ao(nt, out_n):
    n = nt.nodes.new('ShaderNodeAmbientOcclusion')
    n.samples = 16
    n.inputs['Distance'].default_value = 0.22
    emit(nt, out_n, n.outputs['AO'])


def tan(nt, out_n):
    bev = nt.nodes.new('ShaderNodeBevel')
    bev.samples = 16
    bev.inputs['Radius'].default_value = 0.004
    b = nt.nodes.new('ShaderNodeBsdfDiffuse')
    nt.links.new(bev.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs['BSDF'], out_n.inputs['Surface'])


# ---------- кто где запекается ----------
LIVE = ('mortar_base', 'otocvez', 'otochlaven', 'recoil', 'strut_low', 'strut_up')


def group(n):
    if bone(n) in LIVE:
        return 'live'
    if bone(n) == 'stowed':
        return 'stowed'
    if bone(n) in ('hatch_l', 'hatch_r'):
        return bone(n)
    if bone(n) == 'hinge_base':
        return 'hatch_' + n[-1]
    return 'static'                                          # крыша и боеукладка


OFFSET = {'live': (30, 0, 0), 'stowed': (60, 0, 0), 'hatch_l': (90, 0, 0), 'hatch_r': (120, 0, 0), 'static': (0, 0, 0)}


def bounds(parts):
    v = np.array([tuple(o.matrix_world @ p.co) for o in parts for p in o.data.vertices])
    return v.min(0), v.max(0)


# 1) положение, нормаль и номер тела — пока всё на местах (только образцы)
copies_for_bake = [link(objs[n], 'b_' + n) for n in bake_names]
first = join(copies_for_bake)
for o in objs.values():
    o.hide_render = True
bake(first, 'pos', pos)
bake(first, 'nrm', nrm)
bake(first, 'oid', oid)
bpy.data.objects.remove(first)
for o in objs.values():
    o.hide_render = False

# 2) расстановка для затенения
targets, shades = [], []                                      # что пишется в атлас и что только заслоняет
mine_reps = [n for n in bake_names if KIND.get(n) == 'mine']
bolt_reps = [n for n in bake_names if KIND.get(n) == 'bolt']
special = set(mine_reps) | set(bolt_reps)
for n in names:
    if group(n) == 'stowed':
        move(objs[n], OFFSET['stowed'])
        (targets if n in bake_names and n not in special else shades).append(objs[n])
    elif n in bake_names and n not in special:
        targets.append(objs[n])
        move(objs[n], OFFSET[group(n)])
    elif n in special:
        s = link(objs[n], 'stay_' + n)                       # на своём месте остаётся заслонка
        move(s, OFFSET[group(n)])
        shades.append(s)
    else:
        shades.append(objs[n])
        move(objs[n], OFFSET[group(n)])
# копии тел боевого миномёта и створок двигаются вместе со своими группами (сделано выше по group)

# образцы мин: стоячая (cl00) в своей обойме и поддоне, торец (sl0) в своём тубусе
for tag, ids, around, offset in (('c', 'cl00', ('corner_socket_l00', 'corner_clip_l00', 'corner_base_l'), (150, 0, 0)),
                                 ('s', 'sl0', ('ammo_tube_l0', 'ammo_collar_l0'), (180, 0, 0))):
    group_names = [n for n in mine_reps if body(n).startswith('round_' + tag)]
    assert group_names and all(body(n).startswith('round_%s_' % ids) for n in group_names), group_names
    for n in group_names:
        move(objs[n], offset)
        targets.append(objs[n])
    for a in around:
        s = link(bpy.data.objects.get('stay_stow|' + a) or objs['stow|' + a], 'around_' + a)
        move(s, offset)
        shades.append(s)

# образцы крепежа: каждый отдельно, под ним площадка
for k, n in enumerate(bolt_reps):
    o = objs[n]
    v = np.array([tuple(p.co) for p in o.data.vertices])
    half = len(v) // 2
    a, b = v[:half].mean(0), v[half:].mean(0)               # у цилиндра shapes: сначала кольцо основания, потом верха
    axis = Vector(tuple(b - a)).normalized()
    height = float(np.linalg.norm(b - a))
    sink = 0.004 if 'washer' not in n else 0.003
    radius = float(np.linalg.norm(v[:half] - a, axis=1).max())
    offset = Vector((200 + (k % 10) * 0.6, (k // 10) * 0.6, 0))
    move(o, offset)
    targets.append(o)
    base = Vector(tuple(a)) + axis * sink + offset
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    ring = [base + (u * math.cos(t) + w * math.sin(t)) * radius * 4 for t in (2 * math.pi * i / 24 for i in range(24))]
    me = bpy.data.meshes.new('plate')
    me.from_pydata(ring, [], [list(range(24))])
    s = bpy.data.objects.new('plate_%d' % k, me)
    scene.collection.objects.link(s)
    shades.append(s)

# корпус RHS: заслонка для неподвижного
v, faces = [], []
for line in open(hull_obj, encoding='utf-8'):
    if line.startswith('v '):
        x, y, z = (float(a) for a in line.split()[1:4])
        v.append((x, -z, y))
    elif line.startswith('f '):
        f = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
        if len(set(f)) == len(f):
            faces.append(f)
me = bpy.data.meshes.new('hull')
me.from_pydata(v, [], faces)
hull = bpy.data.objects.new('hull', me)
scene.collection.objects.link(hull)
shades.append(hull)

assert sorted(o.name for o in targets) == sorted(bake_names), 'в атлас должны писаться ровно образцы'
for o in targets:
    o.hide_render = False
body_all = join(targets)
print('в атлас пишется %d тел, заслоняют %d' % (len(bake_names), len(shades)))
bake(body_all, 'edge', edge, samples=8, size=SIZE // 2)
bake(body_all, 'ao', ao, samples=24, size=SIZE // 2)
bake(body_all, 'tan', tan, kind='NORMAL', samples=8, normal_space='TANGENT', normal_g='NEG_Y')
print('BAKE DONE')
