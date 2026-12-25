# Этап 8: прореживание граней интерьера MDE (stage8_pick.js) с сохранением UV и материалов.
# blender -b --factory-startup -P stage8_decimate.py -- <pick.json> <выход.json> <цель: число треугольников> [угол плоскостей, градусов = 4]
# По материалам: сначала растворение копланарных граней (границы материала и швы UV сохраняются), потом сворачивание рёбер
# до общей цели. Координаты — MLOD; внутри Blender оси переставлены (x, −z, y), обход граней сохраняется (определитель +1).
# Выход: faces = [{ t, m, v: [[x,y,z]*3], uv: [[u,v]*3], n: [[nx,ny,nz]*3] }] — треугольники, нормали сглажены внутри 40°, знак — по обходу, как у MLOD.
import json, math, sys
import numpy as np
import bpy, bmesh

args = sys.argv[sys.argv.index('--') + 1:]
src, out, target = args[0], args[1], int(args[2])
angle = math.radians(float(args[3]) if len(args) > 3 else 4.0)
data = json.load(open(src))['faces']

by = {}
for f in data:
    by.setdefault((f['t'], f['m']), []).append(f)
print('материалов', len(by), 'граней', len(data))

to_b = lambda p: (p[0], -p[2], p[1])
from_b = lambda p: (p[0], p[2], -p[1])


def build(name, faces):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('uv')
    vmap = {}
    for f in faces:
        vs = []
        for p in f['v']:
            k = tuple(round(c, 5) for c in p)
            if k not in vmap:
                vmap[k] = bm.verts.new(to_b(k))
            vs.append(vmap[k])
        if len(set(vs)) < 3:
            continue
        try:
            bf = bm.faces.new(vs)
        except ValueError:
            continue    # дубль грани
        for lp, uv in zip(bf.loops, f['uv']):
            lp[uvl].uv = uv
    bm.normal_update()
    return bm


objs = []
for i, ((t, m), faces) in enumerate(by.items()):
    bm = build('m%d' % i, faces)
    # растворение копланарных граней
    bmesh.ops.dissolve_limit(bm, angle_limit=angle, use_dissolve_boundaries=False, verts=list(bm.verts), edges=list(bm.edges), delimit={'MATERIAL', 'UV'})
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new('m%d' % i)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('m%d' % i, me)
    bpy.context.scene.collection.objects.link(o)
    objs.append((t, m, o, len(faces)))
total = sum(len(o.data.polygons) for _, _, o, _ in objs)
ratio = min(1.0, target / max(1, total))
print('после растворения', total, 'треугольников; коэффициент сворачивания', round(ratio, 3))
if ratio < 1.0:
    for t, m, o, _ in objs:
        if len(o.data.polygons) < 60:
            continue
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        md = o.modifiers.new('dec', 'DECIMATE')
        md.decimate_type = 'COLLAPSE'
        md.ratio = ratio
        md.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier='dec')
        o.select_set(False)

res = []
for t, m, o, _ in objs:
    me = o.data
    me.calc_loop_triangles()
    uv = me.uv_layers.active.data
    V = np.array([v.co[:] for v in me.vertices])
    tris = [tuple(lt.vertices) for lt in me.loop_triangles]
    loops = [tuple(lt.loops) for lt in me.loop_triangles]
    # нормали граней по обходу
    fn = []
    for a, b, c in tris:
        n = np.cross(V[b] - V[a], V[c] - V[a]); l = np.linalg.norm(n)
        fn.append(n / l if l > 1e-12 else np.array([0, 0, 1.0]))
    fn = np.array(fn)
    # сглаживание по вершинам: средняя нормаль соседей в пределах 40°
    inc = {}
    for ti, tri in enumerate(tris):
        for v in tri:
            inc.setdefault(v, []).append(ti)
    cos40 = math.cos(math.radians(40))
    for ti, (tri, lp) in enumerate(zip(tris, loops)):
        n_c = []
        for v in tri:
            acc = np.zeros(3)
            for tj in inc[v]:
                if np.dot(fn[tj], fn[ti]) >= cos40:
                    acc += fn[tj]
            l = np.linalg.norm(acc)
            n_c.append((acc / l if l > 1e-12 else fn[ti]))
        res.append({
            't': t, 'm': m,
            'v': [[round(c, 5) for c in from_b(V[v])] for v in tri],
            'uv': [list(uv[l].uv) for l in lp],
            'n': [[round(float(c), 4) for c in from_b(n)] for n in n_c],
        })
json.dump({'faces': res}, open(out, 'w'))
print('треугольников на выходе', len(res))
