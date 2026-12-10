# Этап 3: крупные планы деталей, образец и своя башня одними камерами.
# blender -b --factory-startup -P stage3_render.py -- <src/source> <выход> <ref|our> [turret.obj] [M2.obj dx dy dz]
# M2.obj — пулемёт RHS (mlod_obj-подобный экспорт), переносится на (dx, dy, dz) в координатах замеров.
import json, math, os, sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
src, out, who = args[:3]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SHIFT = (0.0, -0.05, -0.10)
GREY, GLASS, RHS = (0.62, 0.64, 0.60), (0.10, 0.16, 0.22), (0.36, 0.38, 0.36)


def load(path, keep, shift=(0, 0, 0), color=GREY):
    """OBJ -> объекты Blender; нормали из файла (vn), если есть."""
    v, vn, objs, name = [], [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            p = [float(a) + s for a, s in zip(line.split()[1:4], shift)]
            v.append((p[0], -p[2], p[1]))
        elif line.startswith('vn '):
            n = [float(a) for a in line.split()[1:4]]
            vn.append((n[0], -n[2], n[1]))
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f ') and keep(name):
            c = [s.split('/') for s in line.split()[1:]]
            objs.setdefault(name, []).append(([int(x[0]) - 1 for x in c], [int(x[2]) - 1 for x in c if len(x) > 2]))
    made = []
    for n, faces in objs.items():
        used = sorted({i for f, _ in faces for i in f})
        remap = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new(n or 'm')
        me.from_pydata([v[i] for i in used], [], [[remap[i] for i in f] for f, _ in faces])
        if faces and faces[0][1]:
            normals = [vn[j] for _, ns in faces for j in ns]
            if len(normals) == len(me.loops):
                me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
                me.normals_split_custom_set(normals)
        o = bpy.data.objects.new(n or 'm', me)
        o.color = (*(GLASS if '|glass' in n else color), 1)
        scene.collection.objects.link(o)
        made.append(o)
    return made


if who == 'ref':
    load(os.path.join(src, 'obj', 'turret_m2.obj'), lambda n: n.split('|')[1] == '01', SHIFT)
else:
    load(args[3], lambda n: True)
    if len(args) > 4:
        load(args[4], lambda n: True, tuple(float(a) for a in args[5:8]), RHS)

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.cavity_ridge_factor, sh.cavity_valley_factor = 1.3, 1.4
sh.show_shadows, sh.shadow_intensity = True, 0.3
scene.display.light_direction = (0.35, -0.45, 0.82)
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
# имя: (камера, цель) в координатах замеров, объектив
SHOTS = {
    'gunner': ((2.4, 3.5, 0.6), (0.55, 2.18, -0.85), 70),
    'cupola': ((-2.5, 3.6, -2.0), (-0.72, 2.22, -0.65), 70),
    'm2': ((-2.4, 3.1, 0.9), (-0.74, 2.38, -0.15), 75),
    'mantlet': ((1.5, 3.3, 2.2), (0.0, 2.45, 0.05), 70),
    'smoke_r': ((-1.5, 2.9, 1.9), (-0.3, 2.48, 0.3), 75),
    'roof_front': ((1.5, 4.3, 0.4), (0.0, 2.72, -0.95), 65),
    'roof_rear': ((-1.9, 4.4, -3.9), (-0.05, 2.75, -1.9), 70),
    'left_rear': ((3.0, 3.3, -3.7), (0.45, 2.5, -2.1), 70),
    'rear': ((0.9, 3.1, -5.1), (0.0, 2.55, -2.4), 80),
    'right_side': ((-3.1, 3.2, -1.0), (-0.45, 2.5, -1.6), 70),
}
for tag, (pos, target, lens) in SHOTS.items():
    P, T = Vector((pos[0], -pos[2], pos[1])), Vector((target[0], -target[2], target[1]))
    cam.location = P
    cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = 1300, 880
    scene.render.filepath = os.path.join(out, '%s_%s.png' % (tag, who))
    bpy.ops.render.render(write_still=True)
print('done')
