# Упрощение сетки для LOD'ов Урала. Запускает tools/audit_ural_lods.js:
#   blender -b --factory-startup -P audit_ural_decimate.py -- <jobs.json> <out.json>
# job: {name, points[[x,y,z]], faces[[i,...]], mats[face], uvs[[[u,v],...]], groups{имя: [точки]}, target}
import bpy, json, sys

src, dst = sys.argv[sys.argv.index('--') + 1:][:2]
with open(src, encoding='utf-8') as f:
    jobs = json.load(f)
out = []
for job in jobs:
    mesh = bpy.data.meshes.new(job['name'])
    mesh.from_pydata([tuple(p) for p in job['points']], [], job['faces'])
    for k in range(max(job['mats']) + 1):
        mesh.materials.append(bpy.data.materials.new(f"{job['name']}_{k}"))
    mesh.polygons.foreach_set('material_index', job['mats'])
    uv = mesh.uv_layers.new(name='uv')
    flat = [c for face in job['uvs'] for corner in face for c in corner]
    uv.uv.foreach_set('vector', flat)
    obj = bpy.data.objects.new(job['name'], mesh)
    bpy.context.collection.objects.link(obj)
    names = list(job['groups'])
    for n in names:
        obj.vertex_groups.new(name=f'g{names.index(n)}').add(job['groups'][n], 1.0, 'REPLACE')
    bpy.context.view_layer.objects.active = obj
    tris = sum(len(p) - 2 for p in job['faces'])
    mod = obj.modifiers.new('dec', 'DECIMATE')
    mod.decimate_type = 'COLLAPSE'
    mod.ratio = min(1.0, job['target'] / tris)
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    m = obj.data
    uv = m.uv_layers.active
    groups = {n: [] for n in names}
    index = {obj.vertex_groups[f'g{k}'].index: n for k, n in enumerate(names)}
    for v in m.vertices:
        for g in v.groups:
            if g.weight > 0.5:
                groups[index[g.group]].append(v.index)
    out.append({
        'name': job['name'],
        'points': [[v.co.x, v.co.y, v.co.z] for v in m.vertices],
        'faces': [list(p.vertices) for p in m.polygons],
        'mats': [p.material_index for p in m.polygons],
        'uvs': [[list(uv.uv[i].vector) for i in p.loop_indices] for p in m.polygons],
        'groups': groups,
    })
    print(job['name'], tris, '->', len(m.polygons), flush=True)
    bpy.data.objects.remove(obj)
with open(dst, 'w', encoding='utf-8') as f:
    json.dump(out, f)
