# Этап 2: срезы кормового отсека корпуса этапа 1 — что стоит там, где будут круг и расчёт.
# blender -b --factory-startup -P bay.py -- <корпус View Cargo .obj> <выход>
# Система замеров: X влево, Y вверх, Z вперёд (OBJ из mlod_obj.js уже в ней).
import json, os, sys
import bpy
from mathutils import Matrix, Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

v, faces = [], []
for line in open(src, encoding='utf-8'):
    if line.startswith('v '):
        v.append([float(a) for a in line.split()[1:4]])
    elif line.startswith('f '):
        faces.append([int(c.split('/')[0]) - 1 for c in line.split()[1:]])


def clip_axis(poly, axis, lo, hi):
    """обрезать многоугольник слоем lo <= p[axis] <= hi (сечения без дыр от камеры)."""
    for sign, lim in ((1, lo), (-1, -hi)):
        res = []
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            da, db = sign * a[axis] - lim, sign * b[axis] - lim
            if da >= 0:
                res.append(a)
            if (da < 0) != (db < 0) and da != db:
                t = da / (da - db)
                res.append([a[k] + (b[k] - a[k]) * t for k in range(3)])
        poly = res
        if len(poly) < 3:
            return []
    return poly


scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.show_backface_culling = False
scene.display.render_aa = '8'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
meta = {}


def slab(tag, axis, lo, hi, view, centre, size, S=420):
    pts, fs = [], []
    for f in faces:
        poly = clip_axis([v[i] for i in f], axis, lo, hi)
        if not poly:
            continue
        b = len(pts)
        pts.extend((p[0], -p[2], p[1]) for p in poly)
        fs.append(list(range(b, len(pts))))
    me = bpy.data.meshes.new(tag)
    me.from_pydata(pts, [], fs)
    o = bpy.data.objects.new(tag, me)
    o.color = (0.62, 0.64, 0.60, 1)
    scene.collection.objects.link(o)
    fwd, up = {'left': ((-1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)), 'rear': ((0, -1, 0), (0, 0, 1))}[view]
    f, u = Vector(fwd), Vector(up)
    m = Matrix((f.cross(u), u, -f)).transposed().to_4x4()
    m.translation = Vector((centre[0], -centre[2], centre[1])) - f * 25
    cam.matrix_world = m
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(size)
    scene.render.resolution_x, scene.render.resolution_y = round(size[0] * S), round(size[1] * S)
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o)
    meta[tag] = {'view': view, 'c': centre, 'w': size[0], 'h': size[1], 'S': S}


C, SZ = (0, 1.5, -1.8), (3.4, 2.9)
for tag, lo, hi in (('floor', 0.5, 0.97), ('knee', 0.97, 1.25), ('waist', 1.25, 1.6), ('chest', 1.6, 1.98), ('roof', 1.98, 2.5)):
    slab('top_' + tag, 1, lo, hi, 'top', C, SZ)
slab('side_mid', 0, -0.15, 0.15, 'left', (0, 1.45, -1.8), (3.4, 1.9))
slab('side_left', 0, 0.45, 0.75, 'left', (0, 1.45, -1.8), (3.4, 1.9))
slab('rear_mid', 2, -1.95, -1.75, 'rear', (0, 1.45, 0), (3.0, 1.9))
slab('rear_front', 2, -1.35, -1.1, 'rear', (0, 1.45, 0), (3.0, 1.9))
slab('rear_back', 2, -2.7, -2.4, 'rear', (0, 1.45, 0), (3.0, 1.9))
json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'))
print('ok')
