# Башня крупно: донор, образец СДМ, СДМ с навесной бронёй.
# blender -b --factory-startup -P stage0_turret.py -- <рабочая папка (rhs_obj)> <src/source> <выход>
import os, sys
import bpy
from mathutils import Vector

work, src, out = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load(p):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=p)
    return [o for o in bpy.data.objects if o not in before]


rhs = load(os.path.join(work, 'rhs_obj', 'rhs_res1.obj'))
ba = load(os.path.join(src, 'obj', 'turret_sdm.obj'))
for o in ba:
    o.location.y -= 0.32
    o.location.z -= 0.04


def part(o, i):
    return (o.name.split('|') + ['', ''])[i].split('.0')[0]


donor = [o for o in rhs if part(o, 1) in ('camo2', 'rest')]
sdm = [o for o in ba if part(o, 1) == '01' and part(o, 2) in ('Turret_SDM', 'BaseArmor')]
kit = [o for o in ba if part(o, 1) == '01' and part(o, 2) == 'ArmoredSDM']
assert donor and sdm and kit
everything = rhs + ba
for o in everything:
    o.color = (0.62, 0.64, 0.66, 1)
for o in kit:
    o.color = (0.85, 0.47, 0.16, 1)
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'PERSP'
cam.data.lens = 85
scene.render.resolution_x, scene.render.resolution_y = 900, 640
for view, pos in (('front', (8.5, -10, 6.2)), ('rear', (-8.5, 9, 6.6))):
    cam.location = pos
    cam.rotation_euler = (Vector((0, -0.55, 2.35)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for tag, objs in (('rhs', donor), ('sdm', sdm), ('arm', sdm + kit)):
        for o in everything:
            o.hide_render = o not in objs
        scene.render.filepath = os.path.join(out, 't_%s_%s.png' % (view, tag))
        bpy.ops.render.render(write_still=True)
