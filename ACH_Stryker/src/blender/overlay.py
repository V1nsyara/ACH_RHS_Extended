# Ортогональные виды корпуса BA и модели RHS для совмещения.
# blender -b --factory-startup -P overlay.py -- <src/source> <rhs res1.obj> <выход> [сдвиг_Z сдвиг_Y]
# Пишет <вид>_ba.png и <вид>_rhs.png с прозрачным фоном; склеивает tools/overlay_sheet.py.
import os, sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
src, rhs, out = args[:3]
dz, dy = (float(a) for a in args[3:5]) if len(args) > 3 else (0.0, 0.0)
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


ba = load(os.path.join(src, 'obj', 'hull.obj')) + load(os.path.join(src, 'obj', 'turret_m2.obj'))
ba_show = []
for o in ba:
    _, lod, mesh = (o.name.split('|') + ['', ''])[:3]
    if lod == '01' and not mesh.startswith(('Armor', 'BaseArmor')):
        ba_show.append(o)
    else:
        o.hide_render = True
ref = load(rhs)
for o in ref:                      # нос в -Y после импорта: +Z OBJ = -Y Blender
    o.location.y -= dz
    o.location.z += dy

scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'SINGLE'
scene.display.shading.single_color = (0.75, 0.75, 0.75)
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = 'BOTH'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'

# 200 пикселей на метр во всех видах
VIEWS = {'side': ((20, 0, 2.0), (9.0, 4.4)),           # слева, нос влево
         'top': ((0, 0, 20), (3.8, 9.0)),              # нос вниз
         'front': ((0, -20, 2.0), (4.4, 4.4))}
for name, (pos, (w, h)) in VIEWS.items():
    cam.location = pos
    target = Vector((0, 0, 2.0)) if name != 'top' else Vector((0, 0, 0))
    cam.rotation_euler = (target - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = max(w, h)
    scene.render.resolution_x, scene.render.resolution_y = int(w * 200), int(h * 200)
    for tag, show in (('ba', ba_show), ('rhs', ref)):
        for o in ba + ref:
            o.hide_render = o not in show
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, tag))
        bpy.ops.render.render(write_still=True)
