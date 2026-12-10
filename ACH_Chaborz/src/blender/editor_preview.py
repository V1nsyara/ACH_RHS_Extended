# Eden editor preview (455x256 JPG like the vanilla EditorPreviews) of a model exported with ACH_Typhoon export_obj.js.
# Simple material: base colour texture only (texture alpha ignored), Cycles, front-right three-quarter view.
# usage: blender -b --factory-startup -P editor_preview.py -- <model.obj> <out.jpg> [samples=64]
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
OBJ, OUT = a[:2]; SAMPLES = int(a[2]) if len(a) > 2 else 64
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 455, 256; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.58, 0.62, 0.66, 1); bg.inputs[1].default_value = 1.1
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 4; sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(50), 0, math.radians(-40)); sc.collection.objects.link(sun)
bpy.ops.wm.obj_import(filepath=OBJ, forward_axis='Y', up_axis='Z')
for o in [o for o in sc.objects if o.type == 'MESH']:
    for s in o.material_slots:
        m = s.material
        if not m or not m.use_nodes: continue
        b = m.node_tree.nodes.get('Principled BSDF')
        for l in list(b.inputs['Alpha'].links): m.node_tree.links.remove(l)
        b.inputs['Alpha'].default_value = 0.35 if 'glass' in m.name else 1.0
        b.inputs['Roughness'].default_value = 0.6; b.inputs['Metallic'].default_value = 0.0
        tex = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'), None)
        if tex and tex.image and 'glass' not in m.name: tex.image.alpha_mode = 'NONE'
bpy.ops.mesh.primitive_plane_add(size=40)
g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.36, 0.34, 0.30, 1)
bpy.context.object.data.materials.append(g)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.location = (-5.6, -7.2, 3.2)
cam.rotation_euler = (Vector((0, 0.1, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
print('preview', OUT)
