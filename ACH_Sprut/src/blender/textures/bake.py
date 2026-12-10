# Этап 4: запекание карт атласа своих деталей «Спрут-СДМ».
# blender -b --factory-startup <рабочая>/atlas.blend -P bake.py -- <src/models> <donor.obj> <tubes.obj> <gun.obj> <карты>
# donor.obj — донор этапа 1 по костям (tools/stage2_donor.js). Пишет *.npy: pos, nrm, oid (номер тела из atlas.json) —
# в настоящих положениях; edge, ao, tan — с разнесёнными узлами.
#
# Кто кого затеняет (в игре узлы двигаются, а броню можно снять):
#   - навесная броня корпуса — сама себя и корпус;
#   - неподвижное на башне — само себя, корпус, башня с маской и трубы RHS, без брони башни;
#   - броня башни — вместе со всем неподвижным на башне;
#   - головка панорамы, вилка модуля, качающаяся часть (с ПКТ), антенна, блок на маске, датчик на дуле — каждый узел
#     сам и то, на чём он сидит;
#   - образец крепёжной головки — только площадка под ней.
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

models, donor_obj, tubes_obj, gun_obj, maps = sys.argv[sys.argv.index('--') + 1:][:5]
os.makedirs(maps, exist_ok=True)
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
SIZE = A['size']
scene = bpy.context.scene
names = A['parts']
objs = {n: bpy.data.objects[n] for n in names}
COPY, HEADS = A['copy'], set(A['heads'])
bake_names = [n for n in names if n not in COPY]
bone = lambda n: n.split('|')[0]

for i, n in enumerate(names):
    a = objs[n].data.attributes.new('oid', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.full(len(objs[n].data.vertices), i, np.float32))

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
scene.render.bake.margin = 6
scene.render.bake.margin_type = 'EXTEND'
mat = bpy.data.materials.new('bake')
mat.use_nodes = True
nt = mat.node_tree
for o in objs.values():
    o.data.materials.clear()
    o.data.materials.append(mat)


def read_obj(path):
    """OBJ в координатах замеров -> {объект: (вершины Blender, грани)}."""
    v, objs_, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            x, y, z = (float(a) for a in line.split()[1:4])
            v.append((x, -z, y))
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            f = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            if len(set(f)) == len(f):
                objs_.setdefault(name, []).append(f)
    out = {}
    for n, faces in objs_.items():
        ids = sorted({i for f in faces for i in f})
        back = {i: k for k, i in enumerate(ids)}
        out[n] = ([v[i] for i in ids], [[back[i] for i in f] for f in faces])
    return out


DONOR, TUBES, GUN = read_obj(donor_obj), read_obj(tubes_obj), read_obj(gun_obj)
donor_bones = lambda *b: [d for n, d in DONOR.items() if n.split('|')[1] in b]
turret = donor_bones('otocvez', 'damagevez', 'antena1', 'ejectport', 'poklop_gunner', 'poklop_commander', 'commander_turret')
hull = donor_bones('hull', 'poklop_driver')
mantlet = donor_bones('autoloader', 'otochlaven', 'recoil')
barrel = donor_bones('recoilhlaven')
assert turret and hull and mantlet and barrel, sorted(n.split('|')[1] for n in DONOR)
print('донор: башня %d кусков, корпус %d, маска %d, ствол %d' % (len(turret), len(hull), len(mantlet), len(barrel)))


def mesh(data, offset, name):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(Vector(p) + Vector(offset)) for p in data[0]], [], data[1])
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def link(src, offset, name):
    o = bpy.data.objects.new(name, src.data.copy())
    o.data.transform(Matrix.Translation(offset))
    scene.collection.objects.link(o)
    return o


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
    bev.inputs['Radius'].default_value = 0.009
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
    n.inputs['Distance'].default_value = 0.25
    emit(nt, out_n, n.outputs['AO'])


def tan(nt, out_n):
    bev = nt.nodes.new('ShaderNodeBevel')
    bev.samples = 16
    bev.inputs['Radius'].default_value = 0.004
    b = nt.nodes.new('ShaderNodeBsdfDiffuse')
    nt.links.new(bev.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs['BSDF'], out_n.inputs['Surface'])


# 1) положение, нормаль и номер тела — на местах (только образцы)
copies = [link(objs[n], (0, 0, 0), 'b_' + n) for n in bake_names]
first = join(copies)
for o in objs.values():
    o.hide_render = True
bake(first, 'pos', pos)
bake(first, 'nrm', nrm)
bake(first, 'oid', oid)
bpy.data.objects.remove(first)
for o in objs.values():
    o.hide_render = False

# 2) расстановка для затенения: узел -> (какие свои кости заслоняют, какие куски донора и RHS)
GROUPS = {
    'ach_armor': ((), hull),
    'otocvez': (('antena2',), hull + turret + mantlet + list(TUBES.values())),
    'ach_armor_turret': (('otocvez',), hull + turret + mantlet + list(TUBES.values())),
    'ach_pano_turret': (('otocvez',), turret),
    'ach_mod_turret': (('otocvez', 'ach_mod_gun'), turret + list(GUN.values())),
    'ach_mod_gun': (('ach_mod_turret',), list(GUN.values())),
    'antena2': (('otocvez',), turret),
    'autoloader': ((), mantlet + barrel + turret),
    'recoilhlaven': ((), barrel),
}
by_bone = {}
for n in names:
    by_bone.setdefault(bone(n), []).append(n)
assert set(by_bone) == set(GROUPS), sorted(set(by_bone) ^ set(GROUPS))
targets, shades = [], []
for k, (g, (own, donor)) in enumerate(GROUPS.items()):
    offset = (k * 25.0, 0.0, 0.0)
    for b in own:                                                # соседние свои узлы — только заслонки
        shades += [link(objs[n], offset, 's%d_%s' % (k, n)) for n in by_bone.get(b, [])]
    shades += [mesh(d, offset, 'd%d_%d' % (k, i)) for i, d in enumerate(donor)]
    for n in by_bone[g]:
        if n in HEADS:
            shades.append(link(objs[n], offset, 'stay%d_%s' % (k, n)))   # на своём месте остаётся заслонка
        else:
            if n in COPY:
                shades.append(objs[n])
            else:
                targets.append(objs[n])
            objs[n].data.transform(Matrix.Translation(offset))

# образцы крепёжных головок: каждый отдельно, под ним площадка
for k, n in enumerate(sorted(HEADS)):
    o = objs[n]
    v = np.array([tuple(p.co) for p in o.data.vertices])
    half = len(v) // 2
    a, b = v[:half].mean(0), v[half:].mean(0)               # у цилиндра shapes: сначала кольцо основания, потом верха
    axis = Vector(tuple(b - a)).normalized()
    radius = float(np.linalg.norm(v[:half] - a, axis=1).max())
    offset = Vector((0.0 + (k % 12) * 0.5, 60.0 + (k // 12) * 0.5, 0.0))
    o.data.transform(Matrix.Translation(offset))
    targets.append(o)
    base = Vector(tuple(a)) + axis * 0.0032 + offset
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    ring = [tuple(base + (u * math.cos(t) + w * math.sin(t)) * radius * 4) for t in (2 * math.pi * i / 24 for i in range(24))]
    shades.append(mesh((ring, [list(range(24))]), (0, 0, 0), 'plate%d' % k))

# копии, не попавшие в расстановку (головки-копии), убрать с глаз: они на месте уже заменены заслонками
assert sorted(o.name for o in targets) == sorted(bake_names), 'в атлас должны писаться ровно образцы'
body_all = join(targets)
print('в атлас пишется %d тел, заслоняют %d' % (len(bake_names), len(shades)))
bake(body_all, 'edge', edge, samples=8, size=SIZE // 2)
bake(body_all, 'ao', ao, samples=24, size=SIZE // 2)
bake(body_all, 'tan', tan, kind='NORMAL', samples=8, normal_space='TANGENT', normal_g='NEG_Y')
print('BAKE DONE')
