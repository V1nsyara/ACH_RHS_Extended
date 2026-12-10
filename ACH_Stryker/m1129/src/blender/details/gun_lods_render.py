# Сравнение LOD'ов пулемёта M240B из RHS на нашем кронштейне: полный (res 0), вариант для стрелка (View Gunner), res 2.
# blender -b --factory-startup -P gun_lods_render.py -- <папка details> <корпус без крышек.obj> <крышки.obj> <выход> <имя=пулемёт.obj> ...
import math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene as C
K = C.K

args = sys.argv[sys.argv.index('--') + 1:]
details_dir, nolid_obj, lids_obj, out = args[:4]
guns = [a.split('=', 1) for a in args[4:]]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
NOLID = K.read(nolid_obj)
hull = {}
for n, (v, t) in NOLID.items():
    keep = [x for x in t if v[list(x), 1].min() > 1.2 and abs(v[list(x), 0]).min() < 2.0]
    hull[n] = (v, keep)
lid = C.lids(lids_obj, {'rhs|hatch_commander': 120.0})

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.cavity_ridge_factor, sh.cavity_valley_factor = 1.5, 1.4
sh.show_shadows, sh.shadow_intensity = True, 0.25
scene.display.light_direction = (0.35, -0.45, 0.82)
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_start, cam.data.clip_end = 0.03, 100
B = lambda p: Vector((p[0], -p[2], p[1]))


def render(tag, layers, pos, target, lens, size):
    objs = []
    for meshes, color in layers:
        for v, t in meshes.values():
            if not t:
                continue
            me = bpy.data.meshes.new('m')
            me.from_pydata([B(p) for p in v], [], [list(x) for x in t])
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(40))
            o = bpy.data.objects.new('o', me)
            o.color = (*color, 1)
            scene.collection.objects.link(o)
            objs.append(o)
    cam.location = B(pos)
    cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)


for name, path in guns:
    D = C.Details(details_dir, path)
    tris = sum(len(t) for _, t in D.gun.values())
    print('GUN', name, tris)
    layers = [(hull, (0.17, 0.21, 0.17)), (lid, (0.24, 0.29, 0.23)), (D.turn(D.bone('mg_turret'), 0), (0.62, 0.64, 0.60)),
              (D.bone('mg_gun'), (0.62, 0.64, 0.60)), (D.gun, (0.30, 0.31, 0.34)), (D.bone('mg_rail'), (0.48, 0.50, 0.47))]
    render(name + '_right', layers, (-1.55, 2.95, 0.15), (-0.45, 2.78, 0.15), 50, (1000, 560))
    render(name + '_left', layers, (0.55, 3.05, 0.55), (-0.45, 2.76, 0.05), 50, (1000, 640))
    render(name + '_eye', layers, (-0.4536, 3.02, -0.72), (-0.4536, 2.80, 0.30), 32, (1000, 640))
    render(name + '_far', layers, (-4.6, 4.0, 4.2), (-0.45, 2.55, -0.1), 60, (1000, 640))
print('GUNS DONE')
