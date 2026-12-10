# Этап 2: виды миномёта и створок образца по частям — только чтобы смотреть и мерить.
# Ничего из образца в мод не копируется.
# blender -b --factory-startup -P ref_mortar.py -- <образец hull.obj> <выход>
# Система замеров: X влево, Y вверх, Z вперёд (образец сдвинут на (0, -0.05, -0.10)).
import json, os, sys
import bpy
from mathutils import Matrix, Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SHIFT = (0.0, -0.05, -0.10)

v, groups, name = [], {}, None
for line in open(src, encoding='utf-8'):
    if line.startswith('v '):
        v.append([float(a) + s for a, s in zip(line.split()[1:4], SHIFT)])
    elif line.startswith('o '):
        p = line[2:].strip().split('|')
        name = None
        if p[1] == '01' and p[-1] != 'off':
            if p[2] == 'Chassis':
                name = p[3]
            elif p[2] == 'Mina':
                name = 'mina'
            elif p[2] == 'lod_0':
                name = 'crew%d' % (1 if 'crew1' in groups else 0)
                name = 'crew'
    elif line.startswith('f ') and name:
        groups.setdefault(name, []).append([int(c.split('/')[0]) - 1 for c in line.split()[1:]])

COL = {'aniim_turret_0': (0.45, 0.55, 0.75), 'anim_weapon_0': (0.75, 0.62, 0.35), 'anim_recoil_0': (0.80, 0.30, 0.25),
       'special': (0.35, 0.75, 0.40), 'special_01': (0.75, 0.40, 0.75), 'mina': (0.9, 0.85, 0.3),
       'Lhatch': (0.85, 0.65, 0.15), 'Rhatch': (0.85, 0.65, 0.15), 'crew': (0.45, 0.6, 0.45), 'body': (0.32, 0.35, 0.32)}
objs = {}
for g, faces in groups.items():
    if g not in COL:
        continue
    used = sorted({i for f in faces for i in f})
    remap = {i: k for k, i in enumerate(used)}
    me = bpy.data.meshes.new(g)
    me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[remap[i] for i in f] for f in faces])
    o = bpy.data.objects.new(g, me)
    o.color = (*COL[g], 1)
    scene.collection.objects.link(o)
    objs[g] = o

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.cavity_ridge_factor, sh.cavity_valley_factor = 1.6, 1.4
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
meta = {}


def show(names):
    for g, o in objs.items():
        o.hide_render = g not in names


def ortho(tag, names, view, centre, size, S=500, slab=None):
    fwd, up = {'left': ((-1, 0, 0), (0, 0, 1)), 'right': ((1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)),
               'front': ((0, 1, 0), (0, 0, 1)), 'rear': ((0, -1, 0), (0, 0, 1))}[view]
    show(names)
    f, u = Vector(fwd), Vector(up)
    m = Matrix((f.cross(u), u, -f)).transposed().to_4x4()
    m.translation = Vector((centre[0], -centre[2], centre[1])) - f * 25
    cam.matrix_world = m
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(size)
    cam.data.clip_start, cam.data.clip_end = (25 + slab[0], 25 + slab[1]) if slab else (0.1, 100)
    scene.render.resolution_x, scene.render.resolution_y = round(size[0] * S), round(size[1] * S)
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)
    meta[tag] = {'view': view, 'c': centre, 'w': size[0], 'h': size[1], 'S': S}


def persp(tag, names, pos, target, lens=60, size=(1400, 950)):
    show(names)
    P, T = Vector((pos[0], -pos[2], pos[1])), Vector((target[0], -target[2], target[1]))
    cam.location = P
    cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    cam.data.clip_start, cam.data.clip_end = 0.05, 100
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)


MORTAR = ['aniim_turret_0', 'anim_weapon_0', 'anim_recoil_0', 'special', 'special_01', 'mina']
C = (0, 1.85, -1.85)
for tag, names in (('all', MORTAR), ('base', ['aniim_turret_0']), ('weapon', ['anim_weapon_0', 'anim_recoil_0', 'special', 'special_01'])):
    for view in ('left', 'right', 'rear', 'front'):
        ortho('%s_%s' % (tag, view), names, view, C, (2.0, 2.2))
    ortho(tag + '_top', names, 'top', (0, 1.5, -1.83), (1.8, 1.8))
ortho('hatch_rear', ['Lhatch', 'Rhatch'], 'rear', (0, 2.5, -2.1), (3.6, 1.2), 400)
ortho('hatch_top', ['Lhatch', 'Rhatch'], 'top', (0, 2.5, -2.1), (2.6, 3.4), 400)
ortho('hatch_left', ['Lhatch'], 'left', (0, 2.5, -2.1), (2.4, 1.2), 400)
for tag, pos in (('fl', (2.0, 3.0, -0.2)), ('fr', (-2.0, 3.0, -0.2)), ('rl', (2.1, 3.0, -3.7)), ('rr', (-2.1, 3.0, -3.7)),
                 ('l', (3.2, 1.9, -1.85)), ('high', (0.6, 4.4, -3.2))):
    persp('p_' + tag, MORTAR, pos, (0, 1.55, -1.85), 65)
    persp('pc_' + tag, MORTAR + ['crew'], pos, (0, 1.85, -1.85), 52)
persp('p_hatch', ['Lhatch', 'Rhatch', 'body'], (2.6, 4.6, -5.2), (0, 2.1, -2.0), 55)
json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'))
print('groups', {g: len(f) for g, f in groups.items() if g in COL})
