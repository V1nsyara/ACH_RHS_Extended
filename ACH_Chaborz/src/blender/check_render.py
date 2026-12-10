# Check render: final model OBJ + posed mannequins OBJ (tools/layout.js), views from args. Optional: the DShKM gunner
# mannequin (points within 0.55 m of his pelvis, above the floor) turned by ROT degrees about the ring axis, to see where
# he goes when the turret turns.  usage: blender -b --factory-startup -P check_render.py -- <model.obj> <men.obj> <layout.json> <out dir> [rot deg]
import bpy, sys, math, os, json
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
OBJ, MEN, LAY, OUT = a[:4]; ROT = float(a[4]) if len(a) > 4 else 0
J = json.load(open(LAY)); os.makedirs(OUT, exist_ok=True)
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
man = bpy.data.materials.new('man'); man.use_nodes = True; man.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.75, 0.45, 0.25, 1)
g = J['seats']['gunner']['pelvis']; P = Vector((g[0], g[2], g[1]))           # MLOD -> work
AX = Vector((0, 0.677 * J['scale'], 0))
for o in imp(MEN):
    o.data.materials.clear(); o.data.materials.append(man)
    if ROT:
        R = Matrix.Rotation(math.radians(ROT), 3, 'Z')
        for v in o.data.vertices:
            if (Vector((v.co.x, v.co.y)) - Vector((P.x, P.y))).length < 0.55 and v.co.z > 0.85:
                d = v.co - Vector((AX.x, AX.y, v.co.z)); v.co = Vector((AX.x, AX.y, v.co.z)) + R @ d
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
V = {'top': ((0, 0.5, 7), (0, 0.5, 0), 'ORTHO'), 'rear': ((2.5, 5.0, 3.4), (0, 0.6, 1.5), 'PERSP'), 'side': ((6.5, 0.6, 1.6), (0, 0.6, 1.4), 'PERSP')}
for k, (loc, t, typ) in V.items():
    cam.data.type = typ; cam.data.ortho_scale = 5.2; cam.data.lens = 35
    cam.location = loc; cam.rotation_euler = (Vector(t) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, '%s_rot%d.png' % (k, ROT)); bpy.ops.render.render(write_still=True)
