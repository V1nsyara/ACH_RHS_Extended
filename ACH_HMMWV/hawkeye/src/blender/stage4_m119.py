# Этап 4: сцена запекания для орудия из M119. Развёртка донора сохраняется; по ней запекаются положения, нормали и
# затенение, чтобы краску собрать заново (textures.py). Запекание — ACH_HMMWV/avenger/src/blender/textures/bake.py.
# blender -b --factory-startup -P stage4_m119.py -- <m119.obj от paint_dump.js> <папка: uv/atlas.json> <выход .blend>
# Атлас M119 2048x1024, запекается в квадрат 2048 и по высоте потом сжимается вдвое.
import json, os, sys
import bpy
import numpy as np

obj, out, blend = sys.argv[sys.argv.index('--') + 1:][:3]
v, vt, vn, groups, name = [], [], [], {}, ''
for line in open(obj, encoding='utf-8'):
    if line.startswith('v '):
        v.append([float(a) for a in line.split()[1:4]])
    elif line.startswith('vt '):
        vt.append([float(a) for a in line.split()[1:3]])
    elif line.startswith('vn '):
        vn.append([float(a) for a in line.split()[1:4]])
    elif line.startswith('o '):
        name = line[2:].strip()
    elif line.startswith('f '):
        groups.setdefault(name, []).append([[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]])
v, vt, vn = np.array(v), np.array(vt), np.array(vn)
B = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)

bpy.ops.wm.read_factory_settings(use_empty=True)
parts, group = [], {}
for bone, faces in groups.items():
    index, verts, polys, normals, uv = {}, [], [], [], []
    for f in faces:
        p = v[[c[0] for c in f]]
        m = vn[[c[2] for c in f]]
        order = list(range(len(f)))
        g = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1))
        if float(g @ m.sum(0)) < 0:                          # обход наружу
            order.reverse()
        poly = []
        for k in order:
            key = tuple(np.round(p[k], 5))
            if key not in index:
                index[key] = len(verts)
                verts.append(p[k])
            poly.append(index[key])
            normals.append(m[k])
            t = vt[f[k][1]]
            uv.append(t)
        # повтор текстуры (UV вне 0..1) переносится в квадрат целой гранью
        shift = np.floor(np.mean(uv[-len(order):], 0))
        uv[-len(order):] = [t - shift for t in uv[-len(order):]]
        polys.append(poly)
    part = '%s|m119' % bone
    me = bpy.data.meshes.new(part)
    me.from_pydata(B(np.array(verts)).tolist(), [], polys, shade_flat=False)
    me.shade_smooth()
    if len(me.polygons) != len(polys):
        raise RuntimeError('Blender выбросил грани: ' + part)
    me.normals_split_custom_set(B(np.array(normals)).tolist())
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    o = bpy.data.objects.new(part, me)
    bpy.context.scene.collection.objects.link(o)
    parts.append(part)
    # затеняют друг друга узлы, которые поднимаются вместе
    group[part] = 'elev' if bone in ('otochlaven', 'recoil') else 'turn'
os.makedirs(os.path.join(out, 'uv'), exist_ok=True)
json.dump({'size': 2048, 'parts': parts, 'copy': {}, 'hidden': {}, 'group': group},
          open(os.path.join(out, 'uv', 'atlas.json'), 'w', encoding='utf-8'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend), compress=True)
print('M119 SCENE DONE', len(parts))
