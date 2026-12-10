# Этап 9: виды решёток до и после выбивания секций.
# blender -b --factory-startup -P stage9_render.py -- <целая.json> <выбитая.json> <папка png текстур> <папка выхода>
import json, math, os, sys

import bpy
from mathutils import Vector

whole, broken, texdir, out = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(out, exist_ok=True)
MATS = {}


def material(name):
    if name not in MATS:
        m = bpy.data.materials.new(name or 'none')
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes['Principled BSDF']
        bsdf.inputs['Roughness'].default_value = 0.75
        p = os.path.join(texdir, name + '.png')
        if name and os.path.exists(p):
            tex = nt.nodes.new('ShaderNodeTexImage')
            tex.image = bpy.data.images.load(p)
            nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        else:
            bsdf.inputs['Base Color'].default_value = (0.08, 0.09, 0.07, 1)
        MATS[name] = m
    return MATS[name]


def build(path):
    d = json.load(open(path, encoding='utf-8'))
    # MLOD: нос -Z, лево +X, верх +Y -> Blender: (-x, z, y)
    verts = [(-p[0], p[2], p[1]) for p in d['points']]
    names = sorted({f['tex'] for f in d['faces']})
    me = bpy.data.meshes.new('m')
    me.from_pydata(verts, [], [f['v'] for f in d['faces']])
    for n in names:
        me.materials.append(material(n))
    uvl = me.uv_layers.new(name='uv')
    for poly, f in zip(me.polygons, d['faces']):
        poly.material_index = names.index(f['tex'])
        for k, li in enumerate(poly.loop_indices):
            u, v = f['uv'][k % len(f['uv'])]
            uvl.data[li].uv = (u, 1 - v)
    ob = bpy.data.objects.new('veh', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


scene = bpy.context.scene
for o in list(scene.collection.objects):
    bpy.data.objects.remove(o)
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1100, 700
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.42, 0.45, 0.48, 1)
bg.inputs['Strength'].default_value = 1.5
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 5.0
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
scene.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam

# камера: (куда смотрим, откуда) в координатах Blender (лево борта машины = -X, нос = -Y)
VIEWS = {
    'side': ((-1.8, -0.4, 1.2), (-7.5, -2.6, 2.2), 40),
    'nose': ((0.0, -3.5, 1.1), (-3.4, -8.0, 2.4), 45),
    'turret': ((-0.9, 0.4, 2.0), (-4.6, -2.4, 3.6), 55),
}


def shot(name, view):
    target, pos, lens = view
    cam.location = Vector(pos)
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)


for state, path in (('whole', whole), ('broken', broken)):
    ob = build(path)
    for vname, view in VIEWS.items():
        shot(vname + '_' + state, view)
    bpy.data.objects.remove(ob)
