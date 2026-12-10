# Ортовиды узлов образца СДМ крупно (для замеров этапа 2). Образец только читается и в мод не идёт.
# blender -b --factory-startup -P ref_close.py -- <src/source> <выход>
# Координаты донора (X влево, Y вверх, Z вперёд). Пишет <узел>_<вид>.png и <узел>_<вид>.json (окно в метрах).
import json, os, sys
import bpy
from mathutils import Vector

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
SHIFT = (0.0, -0.04, 0.32)


def read(name, keep):
    verts, faces, obj, tags = [], [], '', []
    for line in open(os.path.join(src, 'obj', name + '.obj'), encoding='utf-8'):
        t = line.split()
        if not t:
            continue
        if t[0] == 'v':
            verts.append(tuple(float(x) + s for x, s in zip(t[1:4], SHIFT)))
        elif t[0] == 'o':
            obj = t[1]
        elif t[0] == 'f':
            p = obj.split('|')
            if len(p) > 2 and p[1] == '01' and p[2] in keep:
                faces.append([int(c.split('/')[0]) - 1 for c in t[1:]])
                tags.append(p[2])
    return verts, faces, tags


MODELS = [read('turret_sdm', ('Turret_SDM', 'BaseArmor', 'ArmoredSDM')), read('hull', ('Chassis', 'SprutSDM', 'ArmoredHull'))]
KIT = ('ArmoredSDM', 'ArmoredHull')

# узел: окно [x0,x1],[y0,y1],[z0,z1], виды, показывать ли навесную броню (None — только броню)
NODES = {
    'pano': ((-1.40, -0.45), (1.80, 3.60), (-1.50, -0.30), ('right', 'top', 'rear', 'front'), False),
    'module': ((0.10, 0.95), (2.30, 3.10), (-1.70, -0.35), ('left', 'top', 'rear', 'front'), False),
    'mortar': ((0.55, 1.40), (1.70, 2.35), (0.45, 1.60), ('left', 'top', 'front'), False),
    'mask': ((-0.55, 0.45), (1.65, 2.45), (0.90, 2.10), ('left', 'right', 'top', 'front'), False),
    'muzzle': ((-0.20, 0.20), (1.75, 2.25), (5.85, 6.80), ('left', 'top', 'front'), False),
    'antenna': ((0.70, 1.30), (2.25, 3.00), (-0.90, -0.30), ('left', 'top', 'front'), False),
    'kit_turret': ((0.00, 1.70), (1.70, 2.60), (-0.85, 1.85), ('left', 'top', 'front', 'rear'), None),
    'kit_nose': ((-0.10, 2.10), (0.40, 1.85), (2.40, 4.15), ('left', 'top', 'front'), None),
    'kit_side': ((1.30, 2.10), (0.50, 1.85), (-3.30, 4.10), ('left', 'top', 'rear'), None),
}
# вид: (ось взгляда, правая ось экрана, верхняя ось экрана) в координатах донора
VIEWS = {'left': ((-1, 0, 0), (0, 0, -1), (0, 1, 0)), 'right': ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
         'top': ((0, -1, 0), (0, 0, -1), (-1, 0, 0)),         # вид сверху: нос влево, правый борт сверху листа
         'front': ((0, 0, -1), (1, 0, 0), (0, 1, 0)), 'rear': ((0, 0, 1), (-1, 0, 0), (0, 1, 0))}


def B(p):
    return Vector((p[0], -p[2], p[1]))


scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.show_object_outline = False
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'

for node, (xr, yr, zr, views, kit) in NODES.items():
    made = []
    box = (xr, yr, zr)
    for verts, faces, tags in MODELS:
        for want_kit, colour in ((False, (0.64, 0.66, 0.68, 1)), (True, (0.86, 0.50, 0.18, 1))):
            if (kit is None and not want_kit) or (kit is False and want_kit):
                continue
            sel = [f for f, t in zip(faces, tags) if (t in KIT) == want_kit and
                   all(box[k][0] - 0.02 <= sum(verts[i][k] for i in f) / len(f) <= box[k][1] + 0.02 for k in range(3))]
            if not sel:
                continue
            ids = sorted({i for f in sel for i in f})
            back = {i: n for n, i in enumerate(ids)}
            me = bpy.data.meshes.new(node)
            me.from_pydata([B(verts[i]) for i in ids], [], [[back[i] for i in f] for f in sel])
            o = bpy.data.objects.new(node, me)
            o.color = colour
            scene.collection.objects.link(o)
            made.append(o)
    centre = [(a + b) / 2 for a, b in box]
    for view in views:
        look, right, up = VIEWS[view]
        axis = lambda v: max(range(3), key=lambda k: abs(v[k]))
        ra, ua = axis(right), axis(up)
        w, h = box[ra][1] - box[ra][0], box[ua][1] - box[ua][0]
        ppm = min(900 / w, 650 / h)
        pos = [c - d * 20 for c, d in zip(centre, look)]
        r, u, d = B(right), B(up), B(look)
        cam.location = B(pos)
        from mathutils import Matrix
        cam.rotation_euler = Matrix((r, u, -d)).transposed().to_euler()
        cam.data.ortho_scale = max(w, h)
        scene.render.resolution_x, scene.render.resolution_y = round(w * ppm), round(h * ppm)
        scene.render.filepath = os.path.join(out, '%s_%s.png' % (node, view))
        bpy.ops.render.render(write_still=True)
        meta = {'right': [ra, right[ra]], 'up': [ua, up[ua]], 'centre': centre, 'w': w, 'h': h, 'ppm': ppm}
        json.dump(meta, open(os.path.join(out, '%s_%s.json' % (node, view)), 'w'))
    for o in made:
        bpy.data.objects.remove(o)
print('готово')
