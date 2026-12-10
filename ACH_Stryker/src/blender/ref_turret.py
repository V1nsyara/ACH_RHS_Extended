# Виды образца башни по частям — только чтобы смотреть и мерить. Ничего из образца в мод не копируется.
# blender -b --factory-startup -P ref_turret.py -- <src/source> <выход>
# Система как в замерах: X влево, Y вверх, Z вперёд (образец сдвинут на (0, -0.05, -0.10)).
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SHIFT = (0.0, -0.05, -0.10)

v, groups, name = [], {}, ''
for line in open(os.path.join(src, 'obj', 'turret_m2.obj'), encoding='utf-8'):
    if line.startswith('v '):
        v.append([float(a) + s for a, s in zip(line.split()[1:4], SHIFT)])
    elif line.startswith('o '):
        p = line[2:].strip().split('|')
        name = None if p[1] != '01' else (p[3] if p[2] == 'Turret' else p[2])
    elif line.startswith('f ') and name:
        groups.setdefault(name, []).append([int(c.split('/')[0]) - 1 for c in line.split()[1:]])

COL = {'turret_0': (0.45, 0.55, 0.75), 'weapon_0_1': (0.6, 0.62, 0.58), 'turret_0_0': (0.85, 0.62, 0.3),
       'recoil_0_0': (0.75, 0.35, 0.3), 'M2': (0.4, 0.7, 0.4), 'box': (0.4, 0.7, 0.4), 'weapon_0': (0.4, 0.7, 0.4),
       'blast9': (0.7, 0.4, 0.75), 'scope_00': (0.9, 0.85, 0.35), 'special_0': (0.35, 0.75, 0.75), 'special_1': (0.35, 0.75, 0.75)}
objs = {}
for g, faces in groups.items():
    used = sorted({i for f in faces for i in f})
    remap = {i: k for k, i in enumerate(used)}
    me = bpy.data.meshes.new(g)
    me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[remap[i] for i in f] for f in faces])
    o = bpy.data.objects.new(g, me)
    o.color = (*COL.get(g, (0.5, 0.5, 0.5)), 1)
    scene.collection.objects.link(o)
    objs[g] = o

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.cavity_ridge_factor, sh.cavity_valley_factor = 1.6, 1.4
sh.show_object_outline = False
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
meta = {}


def ortho(tag, show, view, centre, size, S=600):
    """view: left right top front rear bottom; centre (x,y,z), size (w,h) в метрах."""
    fwd, up = {'left': ((-1, 0, 0), (0, 0, 1)), 'right': ((1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)),
               'front': ((0, 1, 0), (0, 0, 1)), 'rear': ((0, -1, 0), (0, 0, 1)), 'bottom': ((0, 0, 1), (1, 0, 0))}[view]
    for g, o in objs.items():
        o.hide_render = g not in show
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


def persp(tag, show, pos, target, lens=60, size=(1400, 950)):
    for g, o in objs.items():
        o.hide_render = g not in show
    P, T = Vector((pos[0], -pos[2], pos[1])), Vector((target[0], -target[2], target[1]))
    cam.location = P
    cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)


ALL = list(objs)
GUN = ['recoil_0_0']
UPPER = ['weapon_0_1', 'scope_00', 'special_0', 'special_1', 'blast9']
C = (0, 2.45, -1.0)
ortho('all_left', ALL, 'left', C, (3.8, 1.7))
ortho('all_right', ALL, 'right', C, (3.8, 1.7))
ortho('all_top', ALL, 'top', (0, 2.45, -1.0), (3.8, 2.6))
ortho('all_front', ALL, 'front', (0, 2.45, 0), (2.7, 1.7))
ortho('all_rear', ALL, 'rear', (0, 2.45, 0), (2.7, 1.7))
for tag, show in (('base', ['turret_0']), ('upper', UPPER), ('cupola', ['turret_0_0', 'weapon_0', 'M2', 'box'])):
    ortho(tag + '_left', show, 'left', C, (3.8, 1.7))
    ortho(tag + '_right', show, 'right', C, (3.8, 1.7))
    ortho(tag + '_top', show, 'top', (0, 2.45, -1.0), (3.8, 2.6))
    ortho(tag + '_front', show, 'front', (0, 2.45, 0), (2.7, 1.7))
    ortho(tag + '_rear', show, 'rear', (0, 2.45, 0), (2.7, 1.7))
ortho('upper_bottom', UPPER, 'bottom', (0, 2.45, -1.0), (3.8, 2.6))
ortho('gun_left', GUN + ['weapon_0_1'], 'left', (0, 2.45, 1.9), (4.4, 0.9))
ortho('gun_top', GUN + ['weapon_0_1'], 'top', (0, 2.45, 1.9), (4.4, 1.8))
t = (0, 2.35, -0.8)
for tag, pos in (('fl', (3.6, 4.3, 2.4)), ('fr', (-3.6, 4.3, 2.4)), ('rl', (3.4, 4.2, -4.2)), ('rr', (-3.4, 4.2, -4.2)),
                 ('l_low', (4.8, 2.7, -0.6)), ('r_low', (-4.8, 2.7, -0.6))):
    persp('all_' + tag, ALL, pos, t, 70)
for tag, show in (('base', ['turret_0']), ('upper', UPPER), ('cupola', ['turret_0_0', 'weapon_0', 'M2', 'box'])):
    for k, pos in (('fl', (3.2, 4.4, 2.0)), ('rr', (-3.0, 4.4, -4.0))):
        persp('%s_%s' % (tag, k), show, pos, t, 80)
json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'))
print('groups', {g: len(f) for g, f in groups.items()})
