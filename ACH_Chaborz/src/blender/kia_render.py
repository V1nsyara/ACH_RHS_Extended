# Crew pose check render (2026-11-17): final model OBJ + placed mannequin OBJs (export_obj.js of posed Male.p3d moved to
# their proxy). Each mannequin arg = <obj>:<r,g,b>. Views: right side (PKP seat), left-rear 3/4 (DShKM gunner), top.
# usage: blender -b --factory-startup -P kia_render.py -- <model.obj> <out png prefix> <men.obj:r,g,b> [...]
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
OBJ, OUT, MEN = a[0], a[1], a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 1400, 900
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.66, 0.7, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.5; sun.rotation_euler = (0.8, 0, -0.5); sc.collection.objects.link(sun)
def imp(p):
    b = set(bpy.data.objects); bpy.ops.wm.obj_import(filepath=p, forward_axis='Y', up_axis='Z'); return list(set(bpy.data.objects) - b)
for o in imp(OBJ):
    for s in o.material_slots:
        m = s.material; b = m.node_tree.nodes.get('Principled BSDF')
        for l in list(b.inputs['Alpha'].links): m.node_tree.links.remove(l)
for i, spec in enumerate(MEN):
    f, col = spec.rsplit(':', 1); c = [float(x) for x in col.split(',')]
    mat = bpy.data.materials.new('man%d' % i); mat.use_nodes = True; mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1)
    for o in imp(f):
        o.data.materials.clear(); o.data.materials.append(mat)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
V = {'right': ((-4.2, -0.4, 1.3), (-0.3, -0.4, 1.1), 'PERSP'), 'rearleft': ((2.6, 3.6, 3.0), (0, 0.9, 1.7), 'PERSP'),
     'side_l': ((4.6, 0.6, 1.6), (0, 0.6, 1.5), 'PERSP'), 'top': ((0, 0.3, 7), (0, 0.3, 0), 'ORTHO')}
for k, (loc, t, typ) in V.items():
    cam.data.type = typ; cam.data.ortho_scale = 5.2; cam.data.lens = 35
    cam.location = loc; cam.rotation_euler = (Vector(t) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = '%s_%s.png' % (OUT, k); bpy.ops.render.render(write_still=True)
