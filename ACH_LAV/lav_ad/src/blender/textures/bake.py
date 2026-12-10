# Этап 4: запекание карт атласа LAV-AD.
# blender -b --factory-startup <tmp>/atlas.blend -P bake.py -- <lav_ad/models> <папка карт>
# Пишет *.npy: pos, nrm, oid (номер тела) — в настоящих положениях; edge, ao, tan — с разнесёнными узлами.
#
# Кто кого затеняет (в игре узлы двигаются друг относительно друга):
#   - неподвижная башня с салоном — только себя;
#   - орудие, люлька, рамка, тяги и правая пусковая — себя;
#   - верхний блок Stinger и блок НАР — себя и орудие (друг друга не затеняют: это разные комплектации);
#   - каждая крышка люка, каждая труба Stinger, носы НАР, штыри антенн — только себя;
#   - добавленные грани корпуса — только друг друга: наружная обшивка донора проходит внутри объёма отделения (изнутри
#     она отсекается), и с ней на стенках запекаются чёрные прямоугольники. Двусторонние стенки на время запекания
#     раздвигаются по нормалям на 0,5 мм, иначе одна сторона затеняет другую.
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as CL

models, maps = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(maps, exist_ok=True)
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
SIZE = A['size']
scene = bpy.context.scene
hull_names = sorted(o.name for o in scene.collection.objects if o.name.startswith('hull|'))
names = A['parts'] + hull_names
objs = {n: bpy.data.objects[n] for n in names}
COPY = A['copy']
HIDDEN = {n: set(v) for n, v in A['hidden'].items()}
bone = lambda n: n.split('|')[0]

for i, n in enumerate(names):
    a = objs[n].data.attributes.new('oid', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.full(len(objs[n].data.vertices), i, np.float32))
json.dump(names, open(os.path.join(maps, 'names.json'), 'w'))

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
scene.render.bake.margin = 6
scene.render.bake.margin_type = 'EXTEND'
mat = bpy.data.materials.new('bake')
mat.use_nodes = True
nt = mat.node_tree
for o in objs.values():
    o.data.materials.clear()
    o.data.materials.append(mat)


def link(me, name, offset=(0, 0, 0)):
    o = bpy.data.objects.new(name, me.copy())
    scene.collection.objects.link(o)
    o.data.transform(Matrix.Translation(offset))
    return o


def without_faces(me, drop):
    """копия сетки без граней drop (скрытые грани в атлас не пишутся)."""
    import bmesh
    me = me.copy()
    if drop:
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context='FACES')
        bm.to_mesh(me)
        bm.free()
    return me


def join(parts):
    for o in scene.collection.objects:
        o.select_set(False)
    for o in parts:
        o.hide_render = False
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


# в атлас пишутся только образцы и только видимые грани
targets_me = {n: without_faces(objs[n].data, HIDDEN.get(n, ())) for n in names if n not in COPY}
targets_me = {n: m for n, m in targets_me.items() if len(m.polygons)}
for o in objs.values():
    o.hide_render = True

# 1) положение, нормаль и номер тела — на своих местах
first = join([link(m, 'a_' + n) for n, m in targets_me.items()])
bake(first, 'pos', pos)
bake(first, 'nrm', nrm)
bake(first, 'oid', oid)
bpy.data.objects.remove(first)


# 2) расстановка для затенения
for n in hull_names:
    me = targets_me[n]
    normals = [Vector(c.vector) for c in me.corner_normals]
    shift = {}
    for poly in me.polygons:
        for li in poly.loop_indices:
            shift[me.loops[li].vertex_index] = normals[li] * 0.0005
    for i, d in shift.items():
        me.vertices[i].co += d
    objs[n].data = me


def group(n):
    b = bone(n)
    if b == 'hull':
        return 'hull'
    v = CL.variant(n)
    if b in ('otochlaven', 'ad_barrels', 'ad_link', 'ad_rod'):
        return {'stinger': 'top_stinger', 'hydra': 'top_hydra', None: 'gun'}[v]
    return b                                                 # otocvez, крышки, трубы, носы НАР, антенны


order = sorted({group(n) for n in names})
OFFSET = {g: (40 * i, 0, 0) for i, g in enumerate(order)}
targets, shades = [], []
for n in names:
    g = group(n)
    if n in targets_me:
        targets.append(link(targets_me[n], 't_' + n, OFFSET[g]))
    # заслоняет тело целиком (со скрытыми гранями и копии)
    drop = set(HIDDEN.get(n, ())) if n in targets_me else None
    if drop is None:
        shades.append(link(objs[n].data, 's_' + n, OFFSET[g]))
    elif drop:
        import bmesh
        keep = [i for i in range(len(objs[n].data.polygons)) if i not in drop]
        shades.append(link(without_faces(objs[n].data, keep), 's_' + n, OFFSET[g]))
    if g == 'gun':
        for top in ('top_stinger', 'top_hydra'):
            shades.append(link(objs[n].data, 'g_%s_%s' % (top, n), OFFSET[top]))

for o in shades:
    o.hide_render = False

body_all = join(targets)
print('в атлас пишется %d тел, групп затенения %d' % (len(targets_me), len(order)))
bake(body_all, 'edge', edge, samples=8, size=SIZE // 2)
bake(body_all, 'ao', ao, samples=24, size=SIZE // 2)
bake(body_all, 'tan', tan, kind='NORMAL', samples=8, normal_space='TANGENT', normal_g='NEG_Y')
print('BAKE DONE')
