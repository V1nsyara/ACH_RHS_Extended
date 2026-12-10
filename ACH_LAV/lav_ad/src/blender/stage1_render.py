# Этап 1: рендеры корпуса до и после, поиск дыр в крыше и проверка вращения башни образца.
# blender -b --factory-startup -P stage1_render.py -- <до res1.obj> <после res1.obj> <до vg.obj> <после vg.obj> <после shadow.obj> <папка ba obj> <выход>
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

old1, new1, oldvg, newvg, newsh, ba_dir, out = sys.argv[sys.argv.index('--') + 1:][:7]
os.makedirs(out, exist_ok=True)


def load(path):
    v, faces, name = [], [], ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            faces.append((name, [int(c.split('/')[0]) - 1 for c in line.split()[1:]]))
    return np.array(v), faces


part = lambda f: f[0].split('|')
M = {k: load(p) for k, p in (('old1', old1), ('new1', new1), ('oldvg', oldvg), ('newvg', newvg), ('newsh', newsh))}


def tris(faces):
    return [(f[1][0], f[1][i], f[1][i + 1]) for f in faces for i in range(1, len(f[1]) - 1)]


def bvh(v, faces):
    return BVHTree.FromPolygons([Vector(p) for p in v], tris(faces))


R = {}
# ---------- дыры в крыше: луч сверху по сетке кормовой палубы и места под башней ----------
for key in ('new1', 'newvg', 'newsh'):
    v, f = M[key]
    t = bvh(v, f)
    holes = {}
    for title, xs, zs in (('lid_left', (0.12, 0.74), (-3.08, -2.50)), ('lid_right', (-0.74, -0.12), (-3.08, -2.50)),
                          ('ring', (-0.55, 0.80), (-1.45, -0.05))):
        n = bad = 0
        low = 9.0
        for x in np.arange(xs[0], xs[1] + 1e-9, 0.02):
            for z in np.arange(zs[0], zs[1] + 1e-9, 0.02):
                h = t.ray_cast(Vector((x, 5.0, z)), Vector((0, -1, 0)))[0]
                n += 1
                if h is None or h.y < 1.9:
                    bad += 1
                    low = min(low, -1 if h is None else h.y)
        holes[title] = {'rays': n, 'below_roof': bad, 'lowest': None if not bad else round(float(low), 3)}
    R['holes_' + key] = holes

# ---------- вращение башни образца ----------
tv, tf = load(os.path.join(ba_dir, 'turret_stinger.obj'))
tf = [x for x in tf if part(x)[1] == '01' and part(x)[-1] != 'off' and part(x)[2] in ('Turret', '8Stinger')]
nodes = json.load(open(os.path.join(ba_dir, 'turret_stinger.json'), encoding='utf-8'))['nodes']
ax = np.array(next(n for n in nodes if n['path'].endswith('/root/body/turret_0'))['pos'])
axis = np.array([0.126, 0.0, -0.758])
off = np.array([axis[0] - ax[0], 0.022 + 0.071, axis[2] - ax[2]])
tv = tv + off
rot = [x for x in tf if min(tv[i][1] for i in x[1]) > 2.07]
v, f = M['new1']
roof = {}
for x in f:
    g = part(x)[1]
    if min(v[i][1] for i in x[1]) > (2.09 if g == 'hull' else 2.02):
        roof.setdefault(g, []).append(x)
trees = {g: bvh(v, fs) for g, fs in roof.items()}
hits = {}
for deg in range(0, 360, 5):
    a = math.radians(deg)
    p = tv - axis
    q = np.stack([p[:, 0] * math.cos(a) + p[:, 2] * math.sin(a), p[:, 1],
                  -p[:, 0] * math.sin(a) + p[:, 2] * math.cos(a)], 1) + axis
    t = bvh(q, rot)
    for g, tree in trees.items():
        pairs = t.overlap(tree)
        if pairs:
            ids = {i for _, k in pairs for i in tris(roof[g])[k]}
            hits.setdefault(g, {'angles': [], 'pts': set()})
            hits[g]['angles'].append(deg)
            hits[g]['pts'] |= ids
R['sweep'] = {g: {'angles': len(h['angles']), 'min': [round(float(a), 3) for a in v[list(h['pts'])].min(0)],
                  'max': [round(float(a), 3) for a in v[list(h['pts'])].max(0)]} for g, h in hits.items()}
print(json.dumps(R, ensure_ascii=False, indent=1))
json.dump(R, open(os.path.join(out, 'check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- рендеры ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mesh_obj(name, v, faces, color):
    me = bpy.data.meshes.new(name)
    used = sorted({i for f in faces for i in f[1]})
    remap = {i: k for k, i in enumerate(used)}
    me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[remap[i] for i in f[1]] for f in faces])
    o = bpy.data.objects.new(name, me)
    o.color = (*color, 1)
    scene.collection.objects.link(o)
    return o


GREY, ORANGE, RED = (0.52, 0.55, 0.52), (0.9, 0.55, 0.08), (0.8, 0.2, 0.12)
objs = {}
for key, (v, f) in M.items():
    f = [x for x in f if not part(x)[1].startswith('zasleh')]
    movedset = ('tow_rope', 'tools', 'sparewheel_1')
    objs[key] = [mesh_obj(key, v, [x for x in f if part(x)[1] not in movedset], GREY)]
    mv = [x for x in f if part(x)[1] in movedset]
    if mv:
        objs[key].append(mesh_obj(key + '_mv', v, mv, ORANGE if key.startswith('new') else GREY))
ghost = mesh_obj('turret', tv, tf, RED)
every = [o for os_ in objs.values() for o in os_] + [ghost]
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam


def shot(name, show, pos, target, size, ortho=None, lens=60):
    for o in every:
        o.hide_render = o not in show
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = lens
    fwd = (Vector(target) - Vector(pos)).normalized()
    upv = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((-1, 0, 0))
    rgt = fwd.cross(upv).normalized()
    upv = rgt.cross(fwd)
    m = Matrix((rgt, upv, -fwd)).transposed().to_4x4()
    m.translation = Vector(pos)
    cam.matrix_world = m
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)


for tag, key in (('old', 'old1'), ('new', 'new1')):
    shot(tag + '_q_front', objs[key], (8.5, -10.5, 7.0), (0, 0.1, 1.6), (1400, 950))
    shot(tag + '_q_rear', objs[key], (-6.0, 9.5, 8.0), (0, 0.8, 1.7), (1400, 950))
    shot(tag + '_top', objs[key], (0, 0, 25), (0, 0, 2.0), (1500, 760), ortho=7.2)
for tag, key in (('old', 'oldvg'), ('new', 'newvg')):
    shot(tag + '_vg', objs[key], (-6.0, 9.5, 8.0), (0, 0.8, 1.7), (1400, 950))
shot('new_shadow', objs['newsh'], (-6.0, 9.5, 8.0), (0, 0.8, 1.7), (1400, 950))
shot('new_fit', objs['new1'] + [ghost], (-6.0, 9.5, 8.0), (0, 0.6, 2.0), (1400, 950))
shot('new_roof', objs['new1'], (-2.2, 6.2, 6.0), (0, 2.2, 2.0), (1400, 950), lens=70)
print('renders done')
