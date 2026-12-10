# Этап 2: серые рендеры своей башни рядом с образцом (одни ракурсы), виды для наложения и машина целиком.
# blender -b --factory-startup -P stage2_render.py -- <src/source> <turret.obj> <корпус res1.obj> <выход>
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--') + 1:]
src, turret_obj, hull_obj, out = args[:4]
m2 = args[4:8]                                      # необязательно: M2.obj dx dy dz
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SHIFT = (0.0, -0.05, -0.10)
AXIS = Vector((-0.005, 0.866, 0))          # ось погона в координатах Blender (x, -z)


def read(path, keep, shift=(0, 0, 0)):
    v, faces, name = [], [], ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) + s for a, s in zip(line.split()[1:4], shift)])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f ') and keep(name):
            faces.append([int(c.split('/')[0]) - 1 for c in line.split()[1:]])
    return v, faces


def mesh(tag, v, faces, color):
    used = sorted({i for f in faces for i in f})
    remap = {i: k for k, i in enumerate(used)}
    me = bpy.data.meshes.new(tag)
    me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[remap[i] for i in f] for f in faces])
    o = bpy.data.objects.new(tag, me)
    o.color = (*color, 1)
    scene.collection.objects.link(o)
    return o


GREY, HULL = (0.62, 0.64, 0.60), (0.20, 0.24, 0.20)
ref_t = [mesh('ref', *read(os.path.join(src, 'obj', 'turret_m2.obj'), lambda n: n.split('|')[1] == '01', SHIFT), GREY)]
our_t = [mesh('our', *read(turret_obj, lambda n: not n.split('|')[1].startswith('glass')), GREY),
         mesh('glass', *read(turret_obj, lambda n: n.split('|')[1].startswith('glass')), (0.10, 0.16, 0.22))]
if m2:
    our_t.append(mesh('m2', *read(m2[0], lambda n: True, tuple(float(a) for a in m2[1:4])), (0.40, 0.42, 0.40)))
hull = [mesh('hull', *read(hull_obj, lambda n: 'muzzleflash' not in n), HULL)]

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.cavity_ridge_factor, sh.cavity_valley_factor = 1.5, 1.4
sh.show_shadows, sh.shadow_intensity = True, 0.28
scene.display.light_direction = (0.35, -0.45, 0.82)
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
meta = {}


def show(objs):
    for o in ref_t + our_t + hull:
        o.hide_render = o not in objs


def persp(tag, objs, pos, target, lens, size):
    show(objs)
    P, T = Vector((pos[0], -pos[2], pos[1])), Vector((target[0], -target[2], target[1]))
    cam.location = P
    cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)


def ortho(tag, objs, view, centre, size, S):
    fwd, up = {'left': ((-1, 0, 0), (0, 0, 1)), 'right': ((1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)),
               'front': ((0, 1, 0), (0, 0, 1)), 'rear': ((0, -1, 0), (0, 0, 1))}[view]
    show(objs)
    f, u = Vector(fwd), Vector(up)
    m = Matrix((f.cross(u), u, -f)).transposed().to_4x4()
    m.translation = Vector((centre[0], -centre[2], centre[1])) - f * 25
    cam.matrix_world = m
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(size)
    scene.render.resolution_x, scene.render.resolution_y = round(size[0] * S), round(size[1] * S)
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)
    meta[tag] = {'view': view, 'c': centre, 'w': size[0], 'h': size[1], 'S': S}


# 1. башня рядом с образцом
T = (0, 2.35, -0.8)
for tag, pos in (('fl', (4.2, 4.6, 3.0)), ('fr', (-4.2, 4.6, 3.0)), ('rl', (4.0, 4.4, -5.0)), ('rr', (-4.0, 4.4, -5.0)),
                 ('left', (6.0, 2.8, -0.5)), ('right', (-6.0, 2.8, -0.5))):
    for who, objs in (('ref', ref_t), ('our', our_t)):
        persp('turret_%s_%s' % (tag, who), objs, pos, T, 66, (1300, 880))

# 2. виды для наложения (с запасом на ствол)
for view, c, size in (('left', (0, 2.5, 0.55), (7.2, 1.9)), ('right', (0, 2.5, 0.55), (7.2, 1.9)),
                      ('top', (0, 2.5, 0.55), (7.2, 2.5)), ('front', (0, 2.45, 0), (2.7, 1.9)), ('rear', (0, 2.45, 0), (2.7, 1.9))):
    S = 260 if view in ('left', 'right', 'top') else 420
    for who, objs in (('ref', ref_t), ('our', our_t)):
        ortho('ortho_%s_%s' % (view, who), objs, view, c, size, S)
json.dump({k: v for k, v in meta.items()}, open(os.path.join(out, 'meta.json'), 'w'))

# 3. машина целиком
V = (0, 1.55, 0.1)
for tag, pos, lens in (('front', (7.6, 5.0, 8.8), 62), ('rear', (-7.0, 5.2, -9.0), 62), ('side', (14.0, 2.4, 0.2), 70),
                       ('low', (6.5, 1.7, 6.5), 55)):
    for who, objs in (('ref', ref_t), ('our', our_t)):
        persp('vehicle_%s_%s' % (tag, who), hull + objs, pos, V, lens, (1500, 900))

# 4. повороты башни на нашем корпусе
base_matrices = [o.matrix_world.copy() for o in our_t]
for az in (60, 135, 260):
    R = Matrix.Translation(AXIS) @ Matrix.Rotation(math.radians(az), 4, 'Z') @ Matrix.Translation(-AXIS)
    for o, m in zip(our_t, base_matrices):
        o.matrix_world = R @ m
    persp('turn_%03d' % az, hull + our_t, (7.6, 6.0, 8.0), V, 62, (1200, 760))
print('renders done')
