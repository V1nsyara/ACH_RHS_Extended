# Ходовая сбоку и 3/4: донор «Спрут-СД», RHS БМД-4М, образец СДМ. Один масштаб.
# blender -b --factory-startup -P stage0_wheels.py -- <рабочая папка (rhs_obj)> <src/source> <выход>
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


sprut = load(os.path.join(work, 'rhs_obj', 'rhs_res1.obj'))
bmd = load(os.path.join(work, 'rhs_obj', 'bmd4m_res1.obj'))
ba = load(os.path.join(src, 'obj', 'hull.obj'))


def part(o, i):
    return (o.name.split('|') + ['', ''])[i].split('.0')[0]


SETS = {
    'sprut': [o for o in sprut if part(o, 1) in ('camo3', 'pasoffsetp', 'pasoffsetl')],
    'bmd4m': [o for o in bmd if part(o, 1) in ('camo4', 'pasoffsetp', 'pasoffsetl')],
    'sdm': [o for o in ba if part(o, 1) == '01' and part(o, 2) in ('SprutSDM', 'RU_TanktrakLSDM', 'RU_TanktrakRSDM')],
}
for o in ba:
    o.location.y -= 0.32
    o.location.z -= 0.04
everything = sprut + bmd + ba
for o in everything:
    o.color = (0.65, 0.67, 0.7, 1)
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
scene.collection.objects.link(cam)
scene.camera = cam
for k, objs in SETS.items():
    assert objs, k
    for o in everything:
        o.hide_render = o not in objs
    cam.data.type = 'ORTHO'
    cam.location = (30, -0.2, 0.65)
    cam.rotation_euler = Vector((-1, 0, 0)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = 7.4
    scene.render.resolution_x, scene.render.resolution_y = 1480, 300
    scene.render.filepath = os.path.join(out, 'run_%s.png' % k)
    bpy.ops.render.render(write_still=True)
    cam.data.type = 'PERSP'
    cam.data.lens = 85
    cam.location = (7.5, -8.5, 2.6)
    cam.rotation_euler = (Vector((1.3, -1.4, 0.55)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 740, 420
    scene.render.filepath = os.path.join(out, 'runq_%s.png' % k)
    bpy.ops.render.render(write_still=True)
