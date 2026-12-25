# Этап 4: развёртка своих деталей Hawkeye в один атлас и сцена для запекания.
# blender -b --factory-startup -P stage4_unwrap.py -- <own.json> <hawkeye/src/models/uv> <выход atlas.blend> [размер]
#
# У каждого тела свои оси (по его крупным граням), грани проецируются на эти оси: «карта» = тело + сторона. У выпуклого
# тела такая проекция без наложений, а грани дальних LOD (этап 6) лягут в те же места по тем же осям и картам.
# Наложения только намеренные:
#   - одинаковые тела делят участок, если они мелкие (крепёж) или их цвет не зависит от окраски машины;
#     копия — поворот и перенос, без зеркала;
#   - грани, целиком спрятанные внутри других тел той же кости, сложены в один маленький участок.
# Пишет uv/own_uv.json (UV по граням для res 1, оси и карты тел) и uv/atlas.json (для bake.py и textures.py).
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
own_path, out_dir, blend_path = args[:3]
SIZE = int(args[3]) if len(args) > 3 else 2048
PAD = 0.0016                                                  # поле между островами, доля атласа
BODIES = json.load(open(own_path, encoding='utf-8'))['bodies']
B = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)      # координаты замеров -> Blender


def area_vec(q):
    return sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(q) - 1)) / 2


def area2(t):
    n = len(t)
    return abs(sum(t[k][0] * t[(k + 1) % n][1] - t[(k + 1) % n][0] * t[k][1] for k in range(n))) / 2


# ---------- тела: обход наружу, оси, класс ----------
def dims(b):
    return np.array(b['hi']) - np.array(b['lo'])


def klass(b):
    """paint | ground (пяты и лемехи) | deck (настилы) | vinyl (подушки) | chrome (штоки) | pin (оси и пальцы).
    У боеукладки (ammo_build.js, этап 5) класс задан сборщиком: paint | case | shell | fuze."""
    if 'cls' in b:
        return b['cls']
    bone, d = b['bone'], dims(b)
    s = np.sort(d)
    c = (np.array(b['lo']) + np.array(b['hi'])) / 2
    if bone == 'ach_hull' and abs(s[0] - 0.058) < 0.004 and s[2] > 0.5:
        return 'vinyl'
    if bone == 'cyl_rod' and s[2] > 0.2:
        return 'chrome'
    if bone in ('spade_l', 'spade_r') and c[1] > 2.2 and s[2] > 0.12:      # пята, лемех и косынки (в походе наверху)
        return 'ground'
    if bone.startswith('jack_leg') and s[0] < 0.035 and s[2] > 0.2:        # пята домкрата
        return 'ground'
    if bone == 'platform_legs' and s[0] < 0.035:
        return 'ground'
    if bone == 'platform' or bone.startswith('step_plate'):
        return 'deck'
    if s[1] <= 0.038 and s[1] - s[0] <= 0.0025 and s[2] >= 1.45 * s[1]:
        return 'pin'
    return 'paint'


for b in BODIES:
    faces = []
    for f in b['faces']:
        p, n = np.array(f['pts'], float), np.array(f['n'], float)
        order = list(range(len(p)))
        if float(area_vec(p) @ n.sum(0)) < 0:                 # обход наружу
            order.reverse()
        faces.append({'p': p, 'n': n, 'order': order})
    b['F'] = faces
    b['cls'] = klass(b)
    # оси: нормаль самой крупной грани, потом самой крупной поперёк неё; у повторов порядок граней тот же
    vec = [area_vec(f['p'][f['order']]) for f in faces]
    size = [np.linalg.norm(v) for v in vec]
    unit = [v / max(s, 1e-12) for v, s in zip(vec, size)]
    ranked = sorted(range(len(faces)), key=lambda i: (-round(size[i], 6), i))
    a1 = unit[ranked[0]]
    a2 = next((unit[i] for i in ranked if abs(float(unit[i] @ a1)) < 0.2), None)
    assert a2 is not None, b['id']
    snap = lambda a: a * (1 if a[np.argmax(np.abs(a) > 0.3)] >= 0 else -1)
    a1 = snap(a1)
    a2 = snap(a2 - a1 * float(a2 @ a1))
    a2 /= np.linalg.norm(a2)
    R = np.stack([a1, a2, np.cross(a1, a2)])
    b['R'] = R
    b['c'] = (np.array(b['lo']) + np.array(b['hi'])) / 2
    b['unit'] = unit
    all_pts = np.concatenate([f['p'][f['order']] for f in faces])
    b['verts'], inv = np.unique(np.round(all_pts, 5), axis=0, return_inverse=True)
    at, b['polys'] = 0, []
    for f in faces:
        b['polys'].append([int(x) for x in inv.ravel()[at:at + len(f['p'])]])
        at += len(f['p'])

# ---------- грани, спрятанные внутри других тел той же кости ----------
RAY = Vector((0.5773, 0.5771, 0.5777)).normalized()
for b in BODIES:
    b['tree'] = BVHTree.FromPolygons([Vector(q) for q in b['verts']], b['polys'])


def inside(tree, point):
    n, at = 0, Vector(point)
    for _ in range(64):
        hit = tree.ray_cast(at, RAY)[0]
        if hit is None:
            break
        n += 1
        at = hit + RAY * 2e-6
    return n & 1 == 1


def samples(q):
    c = q.mean(0)
    out = [c] + [c + (v - c) * 0.94 for v in q] + [c + ((q[k] + q[(k + 1) % len(q)]) / 2 - c) * 0.94 for k in range(len(q))]
    for k in range(1, len(q) - 1):
        a, b_, d = q[0], q[k], q[k + 1]
        m = int(min(24, math.ceil(max(np.linalg.norm(b_ - a), np.linalg.norm(d - a), np.linalg.norm(d - b_)) / 0.02)))
        out += [a + (b_ - a) * ((i + 0.33) / (m + 0.01)) + (d - a) * ((j + 0.33) / (m + 0.01)) for i in range(m) for j in range(m - i)]
    return out


groups = {}
for b in BODIES:
    groups.setdefault(b['bone'], []).append(b)
for b in BODIES:
    others = [o for o in groups[b['bone']] if o is not b and (np.array(o['lo']) < np.array(b['hi']) + 0.002).all()
              and (np.array(o['hi']) > np.array(b['lo']) - 0.002).all()]
    b['hidden'] = [False] * len(b['F'])
    if not others:
        continue
    for i, f in enumerate(b['F']):
        n = b['unit'][i]
        for s in samples(f['p'][f['order']]):
            s = s + n * 0.0006
            if not any((np.array(o['lo']) <= s).all() and (s <= np.array(o['hi'])).all() and inside(o['tree'], s) for o in others):
                break
        else:
            b['hidden'][i] = True


# ---------- копии: та же фигура после поворота и переноса ----------
def corners(b):
    return np.concatenate([f['p'][f['order']] for f in b['F']])


def fit(a, b):
    """b — та же фигура, что a, с вершинами в том же порядке -> поворот или None."""
    if [len(f['p']) for f in a['F']] != [len(f['p']) for f in b['F']]:
        return None
    A, Q = corners(a), corners(b)
    A, Q = A - A.mean(0), Q - Q.mean(0)
    u, _, vt = np.linalg.svd(A.T @ Q)
    d = np.sign(np.linalg.det(u @ vt))
    R = u @ np.diag([1, 1, d]) @ vt
    return R if float(np.linalg.norm(A @ R - Q, axis=1).max()) < 2e-4 else None


refs = []
for b in BODIES:
    b['copy'] = None
    if not (dims(b).max() < 0.12 or b['cls'] in ('vinyl', 'chrome', 'pin', 'case', 'shell', 'fuze')):
        continue
    for r in refs:
        if r['cls'] == b['cls'] and fit(r, b) is not None:
            b['copy'] = r['id']
            break
    else:
        refs.append(b)
for b in BODIES:                                              # грань образца видна, если видна хотя бы у одной копии
    if b['copy'] is not None:
        r = BODIES[b['copy']]
        r['hidden'] = [x and y for x, y in zip(r['hidden'], b['hidden'])]
for b in BODIES:
    if b['copy'] is not None:
        b['hidden'] = list(BODIES[b['copy']]['hidden'])


# ---------- карты ----------
AXES = [lambda p, s: (-s * p[:, 2], p[:, 1]), lambda p, s: (p[:, 0], -s * p[:, 2]), lambda p, s: (s * p[:, 0], p[:, 1])]


def project(b, i):
    """-> ключ стороны и (a, b) вершин грани в осях тела; a × b = наружу, то есть без зеркала."""
    n = b['R'] @ b['unit'][i]
    m = np.abs(n)
    ax = 0 if m[0] >= m[1] - 1e-4 and m[0] >= m[2] - 1e-4 else (1 if m[1] >= m[2] - 1e-4 else 2)
    s = -1 if n[ax] < 0 else 1
    q = (b['F'][i]['p'] - b['c']) @ b['R'].T
    a_, b_ = AXES[ax](q, s)
    return ('-' if s < 0 else '+') + 'xyz'[ax], np.stack([a_, b_], 1)


charts = {}                                                   # (тело, ключ) -> [(грань, ab)]
for b in BODIES:
    if b['copy'] is not None:
        continue
    for i in range(len(b['F'])):
        if not b['hidden'][i]:
            k, ab = project(b, i)
            charts.setdefault((b['id'], k), []).append((i, ab))
# одна карта = один связный кусок (иначе упаковщик разложит куски порознь и аффинного преобразования не будет)
pieces = {}
for (bid, k), faces in charts.items():
    poly = BODIES[bid]['polys']
    left, n = list(faces), 0
    while left:
        part, seen = [left.pop(0)], set()
        seen |= set(poly[part[0][0]])
        grew = True
        while grew:
            grew = False
            for f in list(left):
                if len(seen & set(poly[f[0]])) >= 2:
                    part.append(f)
                    seen |= set(poly[f[0]])
                    left.remove(f)
                    grew = True
        pieces[(bid, k + ('' if not n else '/%d' % n))] = part
        n += 1

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
total = sum(area_vec(BODIES[bid]['F'][i]['p']).__abs__().sum() and np.linalg.norm(area_vec(BODIES[bid]['F'][i]['p']))
            for (bid, _), faces in pieces.items() for i, _ in faces)
unit = math.sqrt(0.62 / total)                                # начальный масштаб, единиц UV на метр
objs = {}


def chart_object(name, polys_ab, index):
    verts = [(0.0, 0.0, 0.0)] * len(index)
    faces, uvs = [], []
    for ids, ab in polys_ab:
        face = []
        for v, q in zip(ids, ab):
            verts[index[v]] = (float(q[0]), float(q[1]), 0.0)
            face.append(index[v])
        order = list(range(len(face)))
        if sum(ab[k][0] * ab[(k + 1) % len(ab)][1] - ab[(k + 1) % len(ab)][0] * ab[k][1] for k in range(len(ab))) < 0:
            order.reverse()
        faces.append([face[k] for k in order])
        uvs += [ab[k] * unit for k in order]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    assert len(me.polygons) == len(faces), name
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uvs, np.float32).ravel())
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def uv_of(o):
    a = np.empty(len(o.data.loops) * 2, np.float32)
    o.data.uv_layers.active.data.foreach_get('uv', a)
    return a.reshape(-1, 2).astype(np.float64)


for key, faces in pieces.items():
    ids = [BODIES[key[0]]['polys'][i] for i, _ in faces]
    index = {v: k for k, v in enumerate(sorted({v for p in ids for v in p}))}
    objs[key] = chart_object('c%d_%s' % key, list(zip(ids, [ab for _, ab in faces])), index)
hidden_obj = chart_object('hidden', [([0, 1, 2, 3], np.array([(0, 0), (0.04, 0), (0.04, 0.04), (0, 0.04)], float))], {0: 0, 1: 1, 2: 2, 3: 3})
everything = list(objs.values()) + [hidden_obj]
for o in scene.collection.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = everything[0]
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', margin_method='FRACTION', margin=PAD / 2, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')

# аффинное преобразование каждой карты: (a, b) -> (u, v)
affine, density = {}, []
for key, faces in pieces.items():
    got = uv_of(objs[key])
    src, at = [], 0
    for i, ab in faces:
        n = len(ab)
        order = list(range(n))
        if sum(ab[k][0] * ab[(k + 1) % n][1] - ab[(k + 1) % n][0] * ab[k][1] for k in range(n)) < 0:
            order.reverse()
        src += [ab[k] for k in order]
    X = np.c_[np.array(src), np.ones(len(src))]
    m = np.linalg.lstsq(X, got, rcond=None)[0].T
    assert np.abs(X @ m.T - got).max() < 2e-4, ('карта разорвана', key)
    affine[key] = m
    density.append(math.sqrt(abs(np.linalg.det(m[:, :2]))) * SIZE)
density = float(np.median(density))
h = uv_of(hidden_obj)
h_lo, h_hi = h.min(0), h.max(0)
h_mid, h_r = (h_lo + h_hi) / 2, (h_hi - h_lo).min() * 0.35
circle = lambda n: h_mid + h_r * np.array([(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)])

# UV каждой грани в порядке вершин MLOD (v снизу вверх)
of_face = {(bid, i): key for key, faces in pieces.items() for bid in (key[0],) for i, _ in faces}
for b in BODIES:
    src = b if b['copy'] is None else BODIES[b['copy']]
    if b['copy'] is not None:
        rot = fit(src, b)
    b['uv'] = []
    for i in range(len(b['F'])):
        n = len(b['F'][i]['p'])
        if b['hidden'][i]:
            b['uv'].append(circle(n))
            continue
        key = of_face[(src['id'], i)]
        if b is src:
            ab = project(b, i)[1]
        else:
            # положение вершины копии переносится на образец и проецируется в его осях
            A, Q = corners(src), corners(b)
            back = (b['F'][i]['p'] - Q.mean(0)) @ rot.T + A.mean(0)
            q = (back - src['c']) @ src['R'].T
            side = key[1].split('/')[0]
            a_, b_ = AXES['xyz'.index(side[1])](q, -1 if side[0] == '-' else 1)
            ab = np.stack([a_, b_], 1)
        b['uv'].append(np.c_[ab, np.ones(n)] @ affine[key].T)

# ---------- проверки и выгрузка ----------
flat = outside = 0
area_vis = 0.0
for b in BODIES:
    for i, f in enumerate(b['F']):
        t = b['uv'][i]
        outside += int(((t < -1e-5) | (t > 1 + 1e-5)).any(1).sum())
        s3 = float(np.linalg.norm(area_vec(f['p'][f['order']])))
        if s3 > 1e-8 and area2(t) < 1e-11:
            flat += 1
        if b['copy'] is None and not b['hidden'][i]:
            area_vis += s3
area_all = sum(float(np.linalg.norm(area_vec(f['p'][f['order']]))) for b in BODIES for f in b['F'])
name_of = lambda b: '%s|%03d' % (b['bone'], b['id'])
# кто кого затеняет: неподвижное — вместе, каждая подвижная часть — сама (в игре они двигаются друг относительно друга)
group_of = lambda b: 'static' if b['bone'] in ('ach_mount', 'ach_hull') else b['bone'].replace('jack_leg', 'jack').replace('brace_rod', 'brace')
print('тел %d, копий %d; площадь всего %.1f м2, в атласе %.1f м2; занято %.0f%%; плотность %.0f пикс/м'
      % (len(BODIES), sum(b['copy'] is not None for b in BODIES), area_all, area_vis, area_vis * (density / SIZE) ** 2 * 100, density))
print('граней без развёртки %d, вершин UV вне квадрата %d' % (flat, outside))

os.makedirs(out_dir, exist_ok=True)
r = lambda a, n=8: [round(float(x), n) for x in np.asarray(a).ravel()]
json.dump({'size': SIZE, 'hidden_box': [r(h_lo), r(h_hi)],
           'bodies': [{'id': b['id'], 'bone': b['bone'], 'class': b['cls'], 'center': r(b['c'], 5), 'dims': r(dims(b), 5),
                       'copy': b['copy'], 'axes': r(b['R'], 6), 'hidden': [i for i, x in enumerate(b['hidden']) if x],
                       'charts': {k: r(m) for (bid, k), m in affine.items() if bid == b['id']},
                       'uv': [[r(q) for q in t] for t in b['uv']]} for b in BODIES]},
          open(os.path.join(out_dir, 'own_uv.json'), 'w', encoding='utf-8'), separators=(',', ':'))
json.dump({'size': SIZE, 'parts': [name_of(b) for b in BODIES], 'class': {name_of(b): b['cls'] for b in BODIES},
           'copy': {name_of(b): name_of(BODIES[b['copy']]) for b in BODIES if b['copy'] is not None},
           'group': {name_of(b): group_of(b) for b in BODIES},
           'hidden': {name_of(b): [i for i, x in enumerate(b['hidden']) if x] for b in BODIES if any(b['hidden'])},
           'center': {name_of(b): r(b['c'], 5) for b in BODIES}, 'dims': {name_of(b): r(dims(b), 5) for b in BODIES},
           'density': density, 'area_all': area_all, 'area_atlas': area_vis, 'flat_uv': flat, 'outside': outside},
          open(os.path.join(out_dir, 'atlas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- сцена для запекания ----------
for o in list(scene.collection.objects):
    bpy.data.objects.remove(o)
for b in BODIES:
    index, verts, polys, normals, uv = {}, [], [], [], []
    for i, f in enumerate(b['F']):
        face = []
        for k in f['order']:
            key = tuple(np.round(f['p'][k], 5))
            if key not in index:
                index[key] = len(verts)
                verts.append(f['p'][k])
            face.append(index[key])
            normals.append(f['n'][k])
            uv.append(b['uv'][i][k])
        polys.append(face)
    me = bpy.data.meshes.new(name_of(b))
    me.from_pydata(B(np.array(verts)).tolist(), [], polys)
    assert len(me.polygons) == len(polys), name_of(b)
    me.shade_smooth()
    me.normals_split_custom_set(B(np.array(normals)).tolist())
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    o = bpy.data.objects.new(name_of(b), me)
    assert o.name == name_of(b)
    scene.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path), compress=True)
print('UNWRAP DONE')
