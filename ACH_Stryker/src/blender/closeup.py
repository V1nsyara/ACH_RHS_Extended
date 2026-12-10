# Крупный план участка корпуса BA с метровой сеткой — для разметки крышек люков.
# blender -b --factory-startup -P closeup.py -- <src/source> <выход.png> cx cz размер [y_отсечения_снизу]
import math, os, sys
import bpy, bmesh
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
src, out, cx, cz, size = a[0], a[1], float(a[2]), float(a[3]), float(a[4])
ymin = float(a[5]) if len(a) > 5 else 1.5
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.wm.obj_import(filepath=os.path.join(src, 'obj', 'hull.obj'))
img = bpy.data.images.load(os.path.join(src, 'textures', 'US_STRYKER_MGS_2_BaseMap.png'))
m = bpy.data.materials.new('m')
m.use_nodes = True
nt = m.node_tree
t = nt.nodes.new('ShaderNodeTexImage')
t.image = img
b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
for o in list(scene.collection.all_objects):
    _, lod, mesh = (o.name.split('|') + ['', ''])[:3]
    if lod != '01' or mesh.startswith('Armor'):
        bpy.data.objects.remove(o)
        continue
    o.data.materials.clear()
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.material_index = 0
    bm = bmesh.new()
    bm.from_mesh(o.data)
    dead = [f for f in bm.faces if (o.matrix_world @ f.calc_center_median()).z < ymin]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    bm.to_mesh(o.data)
    bm.free()
    w = o.copy()                                   # каркас поверх — видно границы деталей
    w.data = o.data.copy()
    scene.collection.objects.link(w)
    wm = bpy.data.materials.new('wire')
    wm.use_nodes = True
    e = wm.node_tree.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (1, 0.55, 0, 1)
    wm.node_tree.links.new(e.outputs[0], next(n for n in wm.node_tree.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    w.data.materials.clear()
    w.data.materials.append(wm)
    md = w.modifiers.new('w', 'WIREFRAME')
    md.thickness = 0.0025
    md.use_even_offset = False
# сетка 0,2 м с подписями координат BA (x влево, z вперёд)
gm = bpy.data.materials.new('grid')
gm.use_nodes = True
e = gm.node_tree.nodes.new('ShaderNodeEmission')
e.inputs['Color'].default_value = (0.1, 0.6, 1, 1)
gm.node_tree.links.new(e.outputs[0], next(n for n in gm.node_tree.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
for i in range(-20, 21):
    v = i * 0.2
    for vertical in (True, False):
        c = cx if vertical else cz
        if abs(v - c) > size / 2:
            continue
        loc = (v, -cz, 3.0) if vertical else (cx, -v, 3.0)
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.object
        o.scale = (0.002, size, 0.001) if vertical else (size, 0.002, 0.001)
        o.data.materials.append(gm)
        bpy.ops.object.text_add(location=(v + 0.005, -(cz - size / 2 + 0.03), 3.01) if vertical
                                else (cx + size / 2 - 0.12, -v + 0.005, 3.01))
        tx = bpy.context.object
        tx.data.body = ('x %.1f' if vertical else 'z %.1f') % v
        tx.data.size = 0.03
        tx.data.materials.append(gm)
world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.8, 0.8, 0.85, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy = 3
sun.rotation_euler = (math.radians(35), math.radians(20), 0)
scene.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = size
cam.location = (cx, -cz, 20)
cam.rotation_euler = (0, 0, 0)                      # нос внизу, левый борт справа
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x = scene.render.resolution_y = 1100
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
