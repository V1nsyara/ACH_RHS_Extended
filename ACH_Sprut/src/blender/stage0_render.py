# Этап 0 «Спрут-СДМ»: ортогональные и 3/4 виды донора RHS и образца в одних координатах.
# blender -b --factory-startup -P stage0_render.py -- <src/source> <rhs res1.obj> <выход> <сдвиг_Z образца> <сдвиг_Y>
import os, sys
import bpy
from mathutils import Vector

src, rhs, out, dz, dy = sys.argv[sys.argv.index("--") + 1:][:5]
dz, dy = float(dz), float(dy)
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def mesh_of(o):
    p = o.name.split('|')
    return (p[1], p[2]) if len(p) > 2 else ('', '')


ba = {k: load(os.path.join(src, 'obj', k + '.obj')) for k in ('hull', 'turret_sd', 'turret_sdm')}


def pick(key, *meshes):
    got = [o for o in ba[key] if mesh_of(o)[0] == '01' and mesh_of(o)[1].split('.0')[0] in meshes]
    assert got, (key, meshes)
    return got


for objs in ba.values():
    for o in objs:
        o.location.y -= dz                      # +Z OBJ = -Y Blender
        o.location.z += dy
sd = pick('hull', 'Chassis') + pick('hull', 'SprutSD') + pick('hull', 'RU_TanktrakLSD') + pick('hull', 'RU_TanktrakRSD') \
    + pick('turret_sd', 'Turret_SD') + pick('turret_sd', 'BaseArmor')
sdm = pick('hull', 'Chassis') + pick('hull', 'SprutSDM') + pick('hull', 'RU_TanktrakLSDM') + pick('hull', 'RU_TanktrakRSDM') \
    + pick('turret_sdm', 'Turret_SDM') + pick('turret_sdm', 'BaseArmor')
kit_h = pick('hull', 'ArmoredHull')
kit_t = pick('turret_sdm', 'ArmoredSDM')
ref = load(rhs)
everything = [o for v in ba.values() for o in v] + ref

SETS = {'rhs': ref, 'sd': sd, 'sdm': sdm, 'sdm_arm': sdm + kit_h + kit_t, 'kit': kit_h + kit_t}


def only(objs):
    keep = set(objs)
    for o in everything:
        o.hide_render = o not in keep


# цвета: донор серый, образец серый, комплект брони оранжевый
def paint(o, c):
    o.color = (*c, 1)


for o in everything:
    paint(o, (0.62, 0.64, 0.66))
for o in kit_h + kit_t:
    paint(o, (0.85, 0.47, 0.16))

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.color_type = 'OBJECT'
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.show_object_outline = False
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam

PPM = 150
VIEWS = {'side': ((30, -1.2, 1.9), (0, -1.2, 1.9), (11.2, 4.6)),      # слева, нос влево
         'top': ((0, -1.2, 30), (0, -1.2, 0), (4.4, 11.2)),           # нос вниз
         'front': ((0, -30, 1.9), (0, 0, 1.9), (4.4, 4.6)),
         'rear': ((0, 30, 1.9), (0, 0, 1.9), (4.4, 4.6))}
cam.data.type = 'ORTHO'
for name, (pos, target, (w, h)) in VIEWS.items():
    cam.location = pos
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = max(w, h)
    scene.render.resolution_x, scene.render.resolution_y = int(w * PPM), int(h * PPM)
    for tag, objs in SETS.items():
        only(objs)
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, tag))
        bpy.ops.render.render(write_still=True)

cam.data.type = 'PERSP'
cam.data.lens = 70
for name, pos in (('q_front', (13, -15, 8)), ('q_rear', (-13, 15, 8)), ('q_top', (9, -7, 16))):
    cam.location = pos
    target = Vector((0, -0.9, 1.3))
    cam.rotation_euler = (target - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 1100, 700
    for tag in ('rhs', 'sd', 'sdm', 'sdm_arm'):
        only(SETS[tag])
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (name, tag))
        bpy.ops.render.render(write_still=True)
print('готово')
