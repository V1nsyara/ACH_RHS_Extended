# Orthographic reference views of STL files (Workbench, fast). Units as in the STL.
# usage: blender -b -P render_stl_ref.py -- <outDir> <a.stl> [b.stl ...]
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
out_dir, files = argv[0], argv[1:]
os.makedirs(out_dir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'BLENDER_WORKBENCH'
s.display.shading.light = 'STUDIO'; s.display.shading.color_type = 'SINGLE'
s.display.shading.single_color = (0.55, 0.57, 0.5); s.display.shading.show_cavity = True
s.display.shading.show_shadows = False
s.render.resolution_x = 1400; s.render.resolution_y = 1000
s.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('W'); s.world = w; w.color = (0.24, 0.25, 0.23)
for f in files:
    bpy.ops.wm.stl_import(filepath=f)
objs = [o for o in s.objects if o.type == 'MESH']
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in objs:
    for v in o.bound_box:
        p = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
c = (mn + mx) / 2; size = (mx - mn)
print('BBOX', tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx))
cd = bpy.data.cameras.new('C'); cd.type = 'ORTHO'; cd.clip_end = 10000
cam = bpy.data.objects.new('C', cd); s.collection.objects.link(cam); s.camera = cam
R = size.length
views = {'top': (0, 0, 1), 'front': (0, -1, 0), 'back': (0, 1, 0), 'left': (-1, 0, 0), 'right': (1, 0, 0), 'iso': (-1, -1, 0.8), 'iso2': (1, 1, 0.8)}
for name, d in views.items():
    d = Vector(d).normalized(); cam.location = c + d * R * 2
    up = 'Y' if name != 'top' else 'Y'
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y' if name != 'top' else 'Y').to_euler()
    cd.ortho_scale = max(size.x, size.y, size.z) * 1.15
    s.render.filepath = os.path.join(out_dir, f'stl_{name}.png'); bpy.ops.render.render(write_still=True)
print('done')
