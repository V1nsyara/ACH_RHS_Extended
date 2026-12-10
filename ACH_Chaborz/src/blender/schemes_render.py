# Preview of the paint schemes (matte, Standard view transform: colour check only, not the Arma look) on the work model (00_src.blend): the RU_Chaborz base colour image is swapped for each
# <png dir>/ach_chaborz_m6_<scheme>_co.png, 2 views per scheme, one contact sheet per view.
# usage: blender -b 00_src.blend -P schemes_render.py -- <png dir> <out dir> <scheme> [<scheme> ...]
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
PNG, OUT = map(os.path.abspath, a[:2]); SCHEMES = a[2:]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = 900, 600
sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.6, 0.66, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.5; sun.rotation_euler = (0.75, 0.15, -0.6); sc.collection.objects.link(sun)
mat = bpy.data.materials['RU_Chaborz']; nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for k in ('Alpha', 'Metallic', 'Roughness'):
    for l in list(bsdf.inputs[k].links): nt.links.remove(l)
bsdf.inputs['Metallic'].default_value = 0.0; bsdf.inputs['Roughness'].default_value = 0.75
tex = bsdf.inputs['Base Color'].links[0].from_node
while tex.type != 'TEX_IMAGE': tex = tex.inputs[0].links[0].from_node
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
VIEWS = {'fr': Vector((5.2, -6.2, 2.6)), 'rl': Vector((-5.6, 6.0, 3.0))}
for s in SCHEMES:
    tex.image = bpy.data.images.load(os.path.join(PNG, 'ach_chaborz_m6_%s_co.png' % s))
    for v, p in VIEWS.items():
        cam.location = p; cam.rotation_euler = (Vector((0, 0, 0.9)) - p).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, '%s_%s.png' % (s, v)); bpy.ops.render.render(write_still=True)
