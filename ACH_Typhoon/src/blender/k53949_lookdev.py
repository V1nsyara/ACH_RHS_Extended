# Preview the FBX with a chosen body texture (lookdev for k53949_textures.py output).
# usage: blender -b -P k53949_lookdev.py -- <fbx> <src tex dir> <body png> <out png prefix>
import bpy, sys, math, os
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
fbx, texdir, body, out = argv
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
for img in list(bpy.data.images):
    p = os.path.join(texdir, os.path.basename(img.filepath))
    if os.path.exists(p): img.filepath = p; img.reload()
    if os.path.basename(img.filepath).startswith('body_albedo'): img.filepath = body; img.reload()
for m in bpy.data.materials:
    if m.name == 'Material.002' and m.node_tree:  # glass
        bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
        for l in list(bs.inputs['Base Color'].links): m.node_tree.links.remove(l)
        bs.inputs['Base Color'].default_value = (0.05, 0.06, 0.06, 1); bs.inputs['Roughness'].default_value = 0.05
s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = 1400; s.render.resolution_y = 800
s.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.62, 0.72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sd = bpy.data.lights.new('S', 'SUN'); sd.energy = 4; so = bpy.data.objects.new('S', sd); s.collection.objects.link(so)
so.rotation_euler = (math.radians(45), 0, math.radians(30))
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -0.212))
cd = bpy.data.cameras.new('C'); cd.lens = 50; cam = bpy.data.objects.new('C', cd); s.collection.objects.link(cam); s.camera = cam
for name, az, el in (('fl', 215, 18), ('rr', 35, 22)):
    a, e = math.radians(az), math.radians(el); d = 5.2
    cam.location = Vector((d * math.sin(a) * math.cos(e), d * math.cos(a) * math.cos(e), d * math.sin(e) + 0.2))
    cam.rotation_euler = (Vector((0, 0, 0.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.filepath = out + '_' + name + '.png'; bpy.ops.render.render(write_still=True)
