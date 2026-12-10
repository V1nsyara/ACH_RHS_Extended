# Этап 4: развёртка башни и запекание карт для текстур (всё — по своей геометрии).
# blender -b --factory-startup -P unwrap_bake.py -- <turret.blend> <папка модели> <папка карт> [размер] [turret|interior]
# interior (этап 5): то же для своего салона, пишет interior.obj и interior_uv.blend; класс материала — по префиксу имени.
# Пишет: turret.obj с UV (в папку модели), turret_uv.blend, карты *.npy (в папку карт):
#   pos, nrm (мир, координаты замеров), cls (класс материала), edge (кромки), ao, tan (касательные нормали).
import json, math, os, sys
import bpy, bmesh
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
blend, model_dir, maps_dir = args[:3]
SIZE = int(args[3]) if len(args) > 3 else 4096
KIND = args[4] if len(args) > 4 else 'turret'
INTERIOR = 'pkmobgtrwy'             # порядок классов — как в tools/interior_textures.py
os.makedirs(maps_dir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
objs = [o for o in scene.collection.objects if o.type == 'MESH']

# модификаторы -> настоящая геометрия (нормали по углам сохраняются)
dg = bpy.context.evaluated_depsgraph_get()
meshes = {o.name: bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg) for o in objs}
for o in objs:
    o.modifiers.clear()
    o.data = meshes[o.name]
    if not o.data.uv_layers:
        o.data.uv_layers.new(name='UVMap')

GLASS = [o for o in objs if o.name.split('|')[1].startswith('glass')]
PAINTED = [o for o in objs if o not in GLASS]
# класс материала: 0 краска, 1 оружейная сталь
GUN_METAL = ('coax_barrel',)
cls_of = {o.name: (1 if o.name.split('|')[1].startswith(GUN_METAL) else 0) for o in PAINTED}
if KIND == 'interior':
    cls_of = {o.name: INTERIOR.index(o.name.split('|')[1].split('_')[0]) for o in PAINTED}

# ---------- развёртка: одна атласная страница на все окрашенные тела ----------
for o in scene.collection.objects:
    o.select_set(o in PAINTED)
bpy.context.view_layer.objects.active = PAINTED[0]
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(48), island_margin=0.0, area_weight=0.0, correct_aspect=True)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=0.0016, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
for o in GLASS:                                  # стёкла идут со своим материалом, в атласе им место не нужно
    for d in o.data.uv_layers.active.data:
        d.uv = (0.999, 0.001)

area3d = area_uv = 0.0
for o in PAINTED:
    uv = o.data.uv_layers.active.data
    for p in o.data.polygons:
        area3d += p.area
        pts = [uv[i].uv for i in p.loop_indices]
        area_uv += abs(sum(pts[k].x * pts[(k + 1) % len(pts)].y - pts[(k + 1) % len(pts)].x * pts[k].y for k in range(len(pts)))) / 2
density = math.sqrt(area_uv / area3d) * SIZE
print('площадь %.1f м2, заполнение атласа %.0f%%, плотность %.0f пикс/м' % (area3d, area_uv * 100, density))


# ---------- OBJ с UV ----------
def export(path):
    out, bv, bt, bn = ['# ACH_Stryker: %s с развёрткой (blender/turret/unwrap_bake.py)' % KIND], 0, 0, 0
    for o in objs:
        me = o.data
        bone, name = o.name.split('|')
        out.append('o %s|%s' % (bone, name))
        for v in me.vertices:
            out.append('v %.5f %.5f %.5f' % (v.co.x, v.co.z, -v.co.y))
        uv = me.uv_layers.active.data
        normals, index, faces, uvs = [], {}, [], []
        for p in me.polygons:
            corners = []
            for li in p.loop_indices:
                n = me.corner_normals[li].vector
                key = (round(n.x, 4), round(n.z, 4), round(-n.y, 4))
                if key not in index:
                    index[key] = len(normals)
                    normals.append(key)
                uvs.append((uv[li].uv.x, uv[li].uv.y))
                corners.append('%d/%d/%d' % (bv + me.loops[li].vertex_index + 1, bt + len(uvs), bn + index[key] + 1))
            faces.append('f ' + ' '.join(corners))
        out.extend('vt %.6f %.6f' % t for t in uvs)
        out.extend('vn %.4f %.4f %.4f' % n for n in normals)
        out.extend(faces)
        bv += len(me.vertices)
        bt += len(uvs)
        bn += len(normals)
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')


export(os.path.join(model_dir, KIND + '.obj'))
# треугольники развёртки для слоя UV в PSD
tris = []
for o in PAINTED:
    uv = o.data.uv_layers.active.data
    for p in o.data.polygons:
        tris.append([[round(uv[i].uv.x, 5), round(1 - uv[i].uv.y, 5)] for i in p.loop_indices])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(model_dir, KIND + '_uv.blend'))

# ---------- запекание ----------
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
scene.render.bake.margin = 12
scene.render.bake.margin_type = 'EXTEND'
for o in GLASS:
    o.hide_render = False

mat = bpy.data.materials.new('bake')
mat.use_nodes = True
nt = mat.node_tree
for o in objs:
    o.data.materials.clear()
    o.data.materials.append(mat)
# класс материала — атрибутом вершин, затем всё окрашенное в одну сетку: по одной детали запекание идёт часами
for o in PAINTED:
    a = o.data.attributes.new('cls', 'FLOAT', 'POINT')
    for d in a.data:
        d.value = cls_of[o.name]
for o in scene.collection.objects:
    o.select_set(o in PAINTED)
bpy.context.view_layer.objects.active = PAINTED[0]
bpy.ops.object.join()
body = bpy.context.view_layer.objects.active


def bake(name, build, kind='EMIT', samples=1, size=SIZE, **kw):
    nt.nodes.clear()
    out_n = nt.nodes.new('ShaderNodeOutputMaterial')
    build(nt, out_n)
    img = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.nodes.active = tex
    scene.cycles.samples = samples
    bpy.ops.object.bake(type=kind, use_clear=True, **kw)
    a = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(size, size, 4)[::-1]                    # строки сверху вниз
    np.save(os.path.join(maps_dir, name + '.npy'), a[..., :3].astype(np.float16) if name != 'pos' else a[..., :3])
    print('карта', name, size, flush=True)
    bpy.data.images.remove(img)


def emit(nt, out_n, socket):
    e = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(socket, e.inputs['Color'])
    nt.links.new(e.outputs['Emission'], out_n.inputs['Surface'])


def vec(nt, op, a, b=None):
    n = nt.nodes.new('ShaderNodeVectorMath')
    n.operation = op
    for i, s in enumerate((a, b)):
        if s is None:
            continue
        if isinstance(s, tuple):
            n.inputs[i].default_value = s
        else:
            nt.links.new(s, n.inputs[i])
    return n


def pos(nt, out_n):
    g = nt.nodes.new('ShaderNodeNewGeometry')
    emit(nt, out_n, g.outputs['Position'])


def nrm(nt, out_n):
    g = nt.nodes.new('ShaderNodeNewGeometry')
    emit(nt, out_n, g.outputs['True Normal'])


def cls(nt, out_n):
    i = nt.nodes.new('ShaderNodeAttribute')
    i.attribute_name = 'cls'
    emit(nt, out_n, i.outputs['Color'])


def edge(nt, out_n):
    bev = nt.nodes.new('ShaderNodeBevel')
    bev.samples = 16
    bev.inputs['Radius'].default_value = 0.014
    g = nt.nodes.new('ShaderNodeNewGeometry')
    d = vec(nt, 'DOT_PRODUCT', bev.outputs['Normal'], g.outputs['Normal'])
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
    bev.inputs['Radius'].default_value = 0.005
    b = nt.nodes.new('ShaderNodeBsdfDiffuse')
    nt.links.new(bev.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(b.outputs['BSDF'], out_n.inputs['Surface'])


bake('pos', pos)
bake('nrm', nrm)
bake('cls', cls, size=SIZE)
bake('edge', edge, samples=8, size=SIZE // 2)
bake('ao', ao, samples=24, size=SIZE // 2)
bake('tan', tan, kind='NORMAL', samples=8, normal_space='TANGENT', normal_g='NEG_Y')

json.dump({'faces': tris, 'density': density, 'fill': area_uv}, open(os.path.join(maps_dir, 'uv.json'), 'w'))
print('готово')
