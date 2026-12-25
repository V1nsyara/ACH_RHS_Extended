# Этап 9: фаска на отдельных деталях. blender -b --factory-startup -P bevel.py -- <вход.json> <выход.json>
# вход: {"width","parts":[{"v":[[x,y,z]],"faces":[{"v":[номера],"uv":[[u,v]]}]}]}
# вход части ещё несёт "hard":[[i,j]] — рёбра, с которых снимать фаску.
# выход: {"parts":[{"v":[...],"faces":[{"v","uv","src"}]}]}; src — номер исходной грани (для фаски — соседней).
# Обход граней на входе и выходе — наружу. Нормали считает stage9_bevel.js по исходным.
import json, sys
import bpy

src, dst = sys.argv[sys.argv.index('--') + 1:]
spec = json.load(open(src, encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
out = []
for part in spec['parts']:
    faces = part['faces']
    me = bpy.data.meshes.new('p')
    me.from_pydata(part['v'], [], [f['v'] for f in faces])
    assert len(me.polygons) == len(faces), 'Blender выбросил грани'
    for _ in faces:
        me.materials.append(None)          # номер материала несёт номер исходной грани
    uv = me.uv_layers.new()
    for i, (poly, f) in enumerate(zip(me.polygons, faces)):
        poly.material_index = i
        for li, t in zip(poly.loop_indices, f['uv']):
            uv.data[li].uv = t
    hard = {frozenset(e) for e in part['hard']}
    weight = me.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
    for e in me.edges:
        weight.data[e.index].value = 1.0 if frozenset(e.vertices) in hard else 0.0
    o = bpy.data.objects.new('p', me)
    scene.collection.objects.link(o)
    m = o.modifiers.new('b', 'BEVEL')
    m.width, m.segments, m.limit_method = spec['width'], 1, 'WEIGHT'
    m.use_clamp_overlap, m.miter_outer = True, 'MITER_SHARP'
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    res = ev.to_mesh()
    layer = res.uv_layers[0].data
    out.append({
        'v': [list(v.co) for v in res.vertices],
        'faces': [{'v': list(p.vertices), 'src': p.material_index,
                   'uv': [list(layer[li].uv) for li in p.loop_indices]} for p in res.polygons],
    })
    ev.to_mesh_clear()
    scene.collection.objects.unlink(o)
json.dump({'parts': out}, open(dst, 'w'))
