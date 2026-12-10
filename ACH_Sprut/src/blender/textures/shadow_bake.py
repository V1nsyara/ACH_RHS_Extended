# Этап 4: затенение граней донора на sprut_turret_co с убранными узлами и без них — по разнице видно, где RHS нарисовал
# тени мортирок и правого ящика.
# blender -b --factory-startup -P shadow_bake.py -- <shadow.obj (tools/shadow_obj.js)> <папка карт>
# Пишет npy: sh_with, sh_without (затенение), sh_rule_<узел> (затенение только с этим узлом), sh_pos, sh_nrm, sh_isle.
import os, sys
import bpy
import numpy as np

obj_file, maps = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(maps, exist_ok=True)
SIZE, ATLAS = 2048, 'sprut_turret_co'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
V, VT, objs, mtl = [], [], [], 'none'
for line in open(obj_file, encoding='utf-8'):
    if line.startswith('v '):
        x, y, z = (float(a) for a in line.split()[1:4])
        V.append((x, -z, y))
    elif line.startswith('vt '):
        VT.append((float(line.split()[1]), float(line.split()[2])))
    elif line.startswith('o '):
        objs.append((line[2:].strip(), []))
    elif line.startswith('usemtl '):
        mtl = line[7:].strip()
    elif line.startswith('f '):
        c = [a.split('/') for a in line.split()[1:]]
        objs[-1][1].append((mtl, [int(a[0]) - 1 for a in c], [int(a[1]) - 1 for a in c]))


def make(name, faces, isle=0.0):
    used = sorted({i for f in faces for i in f[1]})
    back = {i: k for k, i in enumerate(used)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([V[i] for i in used], [], [[back[i] for i in f[1]] for f in faces])
    assert len(me.polygons) == len(faces), name
    uv = me.uv_layers.new(name='UVMap')
    flat = [c for f in faces for t in f[2] for c in VT[t]]
    uv.data.foreach_set('uv', flat)
    a = me.attributes.new('isle', 'FLOAT', 'POINT')
    a.data.foreach_set('value', np.full(len(used), isle, np.float32))
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


targets, others, gone = [], [], {}
for name, faces in objs:
    if not faces:
        continue
    if name.startswith('gone|'):
        gone.setdefault(name.split('|')[1], []).append(make(name, faces))
        continue
    isle = float(name.split('|')[1]) + 1
    on = [f for f in faces if f[0] == ATLAS]
    rest = [f for f in faces if f[0] != ATLAS]
    if on:
        targets.append(make(name, on, isle))
    if rest:
        others.append(make(name + '_rest', rest))
for o in scene.collection.objects:
    o.select_set(o in targets)
bpy.context.view_layer.objects.active = targets[0]
bpy.ops.object.join()
target = bpy.context.view_layer.objects.active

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
for o in scene.collection.objects:
    o.data.materials.clear()
    o.data.materials.append(mat)


def bake(name, kind, samples=1, distance=0.4):
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(e.outputs['Emission'], out.inputs['Surface'])
    if kind == 'ao':
        n = nt.nodes.new('ShaderNodeAmbientOcclusion')
        n.samples = 16
        n.inputs['Distance'].default_value = distance
        src = n.outputs['AO']
    elif kind == 'isle':
        n = nt.nodes.new('ShaderNodeAttribute')
        n.attribute_name = 'isle'
        src = n.outputs['Fac']
    else:
        src = nt.nodes.new('ShaderNodeNewGeometry').outputs['Position' if kind == 'pos' else 'True Normal']
    nt.links.new(src, e.inputs['Color'])
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=True, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.nodes.active = tex
    for o in scene.collection.objects:
        o.select_set(o is target)
    bpy.context.view_layer.objects.active = target
    scene.cycles.samples = samples
    bpy.ops.object.bake(type='EMIT', use_clear=True)
    a = np.empty(SIZE * SIZE * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(SIZE, SIZE, 4)[::-1]
    np.save(os.path.join(maps, name + '.npy'), a[..., :3] if kind in ('pos', 'nrm') else a[..., 0].astype(np.float32 if kind == 'isle' else np.float16))
    print('карта', name, flush=True)
    bpy.data.images.remove(img)


bake('sh_pos', 'pos')
bake('sh_nrm', 'nrm')
bake('sh_isle', 'isle')


def show(rules):
    for k, group in gone.items():
        for o in group:
            o.hide_render = k not in rules


show(list(gone))
bake('sh_with', 'ao', 48)
show([])
bake('sh_without', 'ao', 48)
for k in gone:
    show([k])
    bake('sh_rule_' + k, 'ao', 32)
print('SHADOW DONE')
