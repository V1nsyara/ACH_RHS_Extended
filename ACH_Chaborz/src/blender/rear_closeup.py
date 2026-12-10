# Close-up render of the rear (find candidate lamps for the reverse lights). usage: blender -b -P rear_closeup.py -- <model.obj> <out.png>
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 1400, 900
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.6
bpy.ops.wm.obj_import(filepath=a[0], forward_axis='Y', up_axis='Z')
for o in sc.objects:
    for s in getattr(o, 'material_slots', []):
        m = s.material; b = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
        if b:
            for l in list(b.inputs['Alpha'].links): m.node_tree.links.remove(l)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 45
cam.location = (1.2, 4.6, 1.6); cam.rotation_euler = (Vector((0, 2.2, 1.1)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
