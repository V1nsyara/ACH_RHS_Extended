# Этап 4: развёртка башни Avenger и своих деталей корпуса в один атлас 4096. К turret.obj дописываются только UV:
# строки v, vn, o и порядок граней те же, поэтому геометрия, кости и имена тел не меняются.
# blender -b --factory-startup -P unwrap.py -- <avenger/models> <hull_faces.json> <выход atlas.blend> [размер]
# Пишет models/uv/turret.obj, uv/atlas.json (классы, копии, скрытые грани), uv/hull_uv.json (карты корпуса) и сцену
# для запекания.
#
# Наложения только намеренные:
#   - копия берёт UV образца вершина в вершину (та же фигура после поворота и переноса, без зеркала), и только для
#     тел, цвет которых не зависит от окраски машины;
#   - грани, целиком спрятанные внутри других тел той же кости, сложены в один маленький участок;
#   - карты деталей корпуса одни на все LOD (hull_uv.js).
# Фонарь кабины (classes.WINDOW) в атлас не идёт: его UV — чистый участок окна RHS (m998_windows_ca).
import json, math, os, re, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as CL

args = sys.argv[sys.argv.index('--') + 1:]
models, hull_path, blend_path = args[:3]
SIZE = int(args[3]) if len(args) > 3 else 4096
RESIDUAL = 1e-4
# участок чистого стекла на m998_windows_ca (доли, v сверху вниз): u0, u1, v0, v1
WINDOW_UV = (0.19, 0.93, 0.36, 0.62)
# во сколько раз плотнее или реже средней идут острова
DENSITY = [(r'glass_.*', 1.4), (r'ring_.*', 0.8), (r'floor|skirt_.*', 0.8)]
CLASS_DENSITY = {'missile': 0.8}
# карты корпуса: первое совпадение по ключу «деталь#номер|сторона»
HULL_DENSITY = [(r'plinth.*', 0.35), (r'(deck|stowage)#1\|-y', 0.30), (r'ring#1\|-y', 0.30), (r'.*\|in', 0.80), (r'.*', 1.0)]


def read(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    v, vn, objs = [], [], []
    for i, line in enumerate(lines):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('vn '):
            vn.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            objs.append((line[2:].strip(), []))
        elif line.startswith('f '):
            corners = [c.split('/') for c in line.split()[1:]]
            objs[-1][1].append((i, [(int(c[0]) - 1, int(c[-1]) - 1) for c in corners]))
    return lines, np.array(v), np.array(vn), objs


B = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)      # координаты замеров -> Blender
SOURCE, V, VN, OBJS = read(os.path.join(models, 'turret', 'turret.obj'))
ALL = []
for name, faces in OBJS:
    used = sorted({c[0] for _, f in faces for c in f})
    remap = {i: k for k, i in enumerate(used)}
    ALL.append({'name': name, 'verts': V[used], 'faces': [[remap[c[0]] for c in f] for _, f in faces],
                'normals': VN[[c[1] for _, f in faces for c in f]], 'lines': [i for i, _ in faces]})
PARTS = [p for p in ALL if not CL.window(p['name'])]
WINDOWS = [p for p in ALL if CL.window(p['name'])]
by_name = {p['name']: p for p in PARTS}
bone = lambda p: p['name'].split('|')[0]
body = lambda p: p['name'].split('|')[1]
print('тел', len(ALL), 'из них фонарь', len(WINDOWS))

# ---------- грани, спрятанные внутри других тел ----------
RAY = Vector((0.5773, 0.5771, 0.5777)).normalized()
for p in PARTS:
    p['lo'], p['hi'] = p['verts'].min(0), p['verts'].max(0)
    p['tree'] = BVHTree.FromPolygons([Vector(q) for q in p['verts']], p['faces'])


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
    """точки грани: у углов и равномерно по площади (шаг около 2 см)."""
    c = q.mean(0)
    out = [c] + [c + (v - c) * 0.94 for v in q] + [c + ((q[k] + q[(k + 1) % len(q)]) / 2 - c) * 0.94 for k in range(len(q))]
    for k in range(1, len(q) - 1):
        a, b, d = q[0], q[k], q[k + 1]
        m = int(min(24, math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(d - a), np.linalg.norm(d - b)) / 0.02)))
        out += [a + (b - a) * ((i + 0.33) / (m + 0.01)) + (d - a) * ((j + 0.33) / (m + 0.01)) for i in range(m) for j in range(m - i)]
    return out


def area_of(q):
    return sum(np.linalg.norm(np.cross(q[k] - q[0], q[k + 1] - q[0])) for k in range(1, len(q) - 1)) / 2


groups = {}
for p in PARTS:
    groups.setdefault(bone(p), []).append(p)
for p in PARTS:
    others = [o for o in groups[bone(p)] if o is not p and (o['lo'] < p['hi'] + 0.002).all() and (o['hi'] > p['lo'] - 0.002).all()]
    p['hidden'] = [False] * len(p['faces'])
    if not others:
        continue
    for i, f in enumerate(p['faces']):
        q = p['verts'][f]
        n = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1))
        size = np.linalg.norm(n)
        if size < 1e-9:
            continue
        n = n / size
        for s in samples(q):
            s = s + n * 0.0006
            if not any((o['lo'] <= s).all() and (s <= o['hi']).all() and inside(o['tree'], s) for o in others):
                break
        else:
            p['hidden'][i] = True


# ---------- копии ----------
def normal(p, f):
    q = p['verts'][f]
    n = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1))
    size = np.linalg.norm(n)
    return n / size if size > 1e-7 else n * 0


def match(a, b, R):
    """для каждого угла каждой грани b — номер петли a с тем же положением."""
    corners, start = {}, 0
    na = [normal(a, f) for f in a['faces']]
    for i, f in enumerate(a['faces']):
        for k, v in enumerate(f):
            corners.setdefault(v, []).append((i, start + k))
        start += len(f)
    out = []
    for f in b['faces']:
        n = R @ normal(b, f)
        for v in f:
            best = max(corners.get(v, ()), default=None,
                       key=lambda c: (round(float(na[c[0]] @ n), 3), len(set(a['faces'][c[0]]) & set(f))))
            if best is None or (n.any() and float(na[best[0]] @ n) < 0.99):
                return None
            out.append(best[1])
    return out


def fit(a, b):
    """b — та же фигура, что a, после поворота и переноса (без зеркала), вершины в том же порядке -> петли a или None."""
    if len(a['verts']) != len(b['verts']) or len(a['faces']) != len(b['faces']):
        return None
    A, Q = a['verts'] - a['verts'].mean(0), b['verts'] - b['verts'].mean(0)
    u, _, vt = np.linalg.svd(A.T @ Q)
    d = np.sign(np.linalg.det(u @ vt))
    R = u @ np.diag([1, 1, d]) @ vt
    if float(np.linalg.norm(A @ R - Q, axis=1).max()) >= RESIDUAL:
        return None
    return match(a, b, R)


COPY, LOOPS, refs = {}, {}, []
for p in PARTS:
    cls = CL.of(p['name'])
    if cls not in CL.SHARE:
        continue
    for r in refs:
        if CL.of(r['name']) == cls and (loops := fit(r, p)) is not None:
            COPY[p['name']], LOOPS[p['name']] = r['name'], loops
            break
    else:
        refs.append(p)


def face_of_loop(p):
    return [i for i, f in enumerate(p['faces']) for _ in f]


# грань образца видна, если видна хотя бы у одной копии
for name, ref in COPY.items():
    a, b = by_name[ref], by_name[name]
    owner, at = face_of_loop(a), 0
    for i, f in enumerate(b['faces']):
        if not b['hidden'][i]:
            for li in LOOPS[name][at:at + len(f)]:
                a['hidden'][owner[li]] = False
        at += len(f)
UNIQUE = [p for p in PARTS if p['name'] not in COPY]
hidden_area = sum(area_of(p['verts'][f]) for p in UNIQUE for i, f in enumerate(p['faces']) if p['hidden'][i])
print('образцов %d, копий %d; скрытых граней у образцов %.1f м2' % (len(UNIQUE), len(COPY), hidden_area))

# ---------- развёртка ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mesh_object(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(B(np.asarray(verts, float)).tolist(), [], faces)
    assert len(me.polygons) == len(faces), name
    me.uv_layers.new(name='UVMap')
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def uv_of(o):
    a = np.empty(len(o.data.loops) * 2, np.float32)
    o.data.uv_layers.active.data.foreach_get('uv', a)
    return a.reshape(-1, 2).astype(np.float64)


def set_uv(o, a):
    o.data.uv_layers.active.data.foreach_set('uv', np.asarray(a, np.float32).ravel())


def select(objs):
    for o in scene.collection.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def edit_all(op):
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    op()
    bpy.ops.object.mode_set(mode='OBJECT')


# временные объекты только из видимых граней
shown = {}
for p in UNIQUE:
    idx = [i for i in range(len(p['faces'])) if not p['hidden'][i]]
    if not idx:
        continue
    used = sorted({v for i in idx for v in p['faces'][i]})
    remap = {v: k for k, v in enumerate(used)}
    shown[p['name']] = (mesh_object('w_' + p['name'], p['verts'][used], [[remap[v] for v in p['faces'][i]] for i in idx]), idx)
works = [o for o, _ in shown.values()]
select(works)
edit_all(lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(48), island_margin=0.0, area_weight=0.0, correct_aspect=True))
select(works)
edit_all(lambda: (bpy.ops.uv.select_all(action='SELECT'), bpy.ops.uv.average_islands_scale()))


def uv_area(t):
    n = len(t)
    return abs(sum(t[k, 0] * t[(k + 1) % n, 1] - t[(k + 1) % n, 0] * t[k, 1] for k in range(n))) / 2


a3 = a2 = 0.0
for name, (o, idx) in shown.items():
    uv, at = uv_of(o), 0
    for i in idx:
        f = by_name[name]['faces'][i]
        a3 += area_of(by_name[name]['verts'][f])
        a2 += uv_area(uv[at:at + len(f)])
        at += len(f)
unit = math.sqrt(a2 / a3)                                   # единиц UV на метр после выравнивания
for name, (o, idx) in shown.items():
    k = next((f for rx, f in DENSITY if re.fullmatch(rx, name.split('|')[1])), CLASS_DENSITY.get(CL.of(name), 1.0))
    if k != 1.0:
        set_uv(o, uv_of(o) * k)

# прямоугольники под карты корпуса (габарит по всем LOD) и участок скрытых граней
HULL = json.load(open(hull_path, encoding='utf-8'))['faces']
charts = {}
for f in HULL:
    charts.setdefault(f['key'], []).append(f)
PAD = 0.012
proxies, density_of = {}, {}
for key, faces in list(charts.items()) + [('hidden', None)]:
    if faces:
        ab = np.array([q for f in faces for q in f['ab']])
        lo, hi = ab.min(0) - PAD, ab.max(0) + PAD
        k = next(v for rx, v in HULL_DENSITY if re.fullmatch(rx, key))
    else:
        lo, hi, k = np.zeros(2), np.array((0.10, 0.10)), 1.0
    d = hi - lo
    o = mesh_object('p_' + key, [(0, 0, 0), (d[0], 0, 0), (d[0], d[1], 0), (0, d[1], 0)], [[0, 1, 2, 3]])
    corners = np.array([(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])])
    set_uv(o, (corners - lo) * unit * k)
    proxies[key] = (o, corners)
    density_of[key] = k

everything = works + [o for o, _ in proxies.values()]
select(everything)
edit_all(lambda: (bpy.ops.uv.select_all(action='SELECT'),
                  bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', margin_method='FRACTION', margin=0.0007, shape_method='CONCAVE')))

LAYOUT = {}
for key, (o, corners) in proxies.items():
    uv = uv_of(o)
    X = np.c_[corners, np.ones(4)]
    m = np.linalg.lstsq(X, uv, rcond=None)[0].T            # 2 x 3
    assert np.abs(X @ m.T - uv).max() < 1e-4, key
    assert np.linalg.det(m[:, :2]) > 0, ('карта отражена', key)
    LAYOUT[key] = m
hidden_box = uv_of(proxies['hidden'][0])
h_lo, h_hi = hidden_box.min(0), hidden_box.max(0)
h_mid, h_r = (h_lo + h_hi) / 2, (h_hi - h_lo).min() * 0.35
circle = lambda n: h_mid + h_r * np.array([(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)])

UV = {}
for p in UNIQUE:
    out, at_shown = [], 0
    work = shown.get(p['name'])
    got = uv_of(work[0]) if work else None
    for i, f in enumerate(p['faces']):
        n = len(f)
        if p['hidden'][i]:
            out.extend(circle(n))
        else:
            out.extend(got[at_shown:at_shown + n])
            at_shown += n
    UV[p['name']] = np.array(out)
for name, ref in COPY.items():
    UV[name] = UV[ref][LOOPS[name]]
    a, b = by_name[ref], by_name[name]
    owner, at = face_of_loop(a), 0
    for i, f in enumerate(b['faces']):
        b['hidden'][i] = any(a['hidden'][owner[li]] for li in LOOPS[name][at:at + len(f)])
        if b['hidden'][i]:                                   # грани разных треугольников образца дали бы щель вместо UV
            UV[name][at:at + len(f)] = circle(len(f))
        at += len(f)
for p in WINDOWS:                                            # окна: вдоль X — по ширине участка, вдоль Z — по высоте
    q = p['verts']
    lo, hi = q.min(0), q.max(0)
    u0, u1, v0, v1 = WINDOW_UV
    k = 2 if hi[2] - lo[2] > hi[1] - lo[1] else 1          # фонарь лежит, прицельное стекло стоит
    uv = np.stack([u0 + (u1 - u0) * (q[:, 0] - lo[0]) / (hi[0] - lo[0]),
                   1 - (v0 + (v1 - v0) * (hi[k] - q[:, k]) / (hi[k] - lo[k]))], 1)
    UV[p['name']] = np.array([uv[v] for f in p['faces'] for v in f])

# ---------- проверки и выгрузка ----------
area_vis = area_uv = 0.0
flat, outside = [], 0
for p in PARTS:
    uv, at = UV[p['name']], 0
    outside += int(((uv < -1e-5) | (uv > 1 + 1e-5)).any(1).sum())
    for i, f in enumerate(p['faces']):
        t = uv[at:at + len(f)]
        at += len(f)
        s3, s2 = area_of(p['verts'][f]), uv_area(t)
        if s3 > 1e-8 and s2 < 1e-11:
            flat.append(p['name'])
        if p['name'] not in COPY and not p['hidden'][i]:
            area_vis += s3
            area_uv += s2
density = unit and math.hypot(LAYOUT['roof#1|+y'][0, 0], LAYOUT['roof#1|+y'][1, 0]) * SIZE     # крыша идёт без поправки
hull_area, chart_fill = 0.0, 0.0
for key, faces in charts.items():
    for f in faces:
        t = np.c_[np.array(f['ab']), np.ones(len(f['ab']))] @ LAYOUT[key].T
        outside += int(((t < -1e-5) | (t > 1 + 1e-5)).any(1).sum())
        if f['lod'] == 'res 1':
            hull_area += area_of(np.array(f['pts']))
            chart_fill += uv_area(t)
area_uv += chart_fill
print('видимая площадь башни %.1f м2, корпуса %.1f м2; занято островами %.0f%%; плотность краски %.0f пикс/м'
      % (area_vis, hull_area, area_uv * 100, density))
print('граней без развёртки %d, вершин UV вне квадрата %d' % (len(flat), outside))

out_dir = os.path.join(models, 'uv')
os.makedirs(out_dir, exist_ok=True)
lines = list(SOURCE)
insert, count = {}, 0
for p in ALL:
    uv, at, block = UV[p['name']], 0, []
    for line_no, f in zip(p['lines'], p['faces']):
        out = []
        for c in lines[line_no].split()[1:]:
            a = c.split('/')
            block.append('vt %.8f %.8f' % tuple(uv[at]))
            at += 1
            count += 1
            out.append('%s/%d/%s' % (a[0], count, a[-1]))
        lines[line_no] = 'f ' + ' '.join(out)
    insert[p['lines'][0]] = block
text = []
for i, line in enumerate(lines):
    text.extend(insert.get(i, ()))
    text.append(line)
open(os.path.join(out_dir, 'turret.obj'), 'w', encoding='utf-8', newline='\n').write('\n'.join(text))
keep = lambda t: [l if not l.startswith('f ') else 'f ' + ' '.join(c.split('/')[0] + '/' + c.split('/')[-1] for c in l.split()[1:])
                  for l in t if not l.startswith('vt ')]
assert keep(text) == keep(SOURCE), 'изменилось не только UV'

json.dump({k: [round(float(x), 9) for x in m.ravel()] for k, m in LAYOUT.items() if k != 'hidden'},
          open(os.path.join(out_dir, 'hull_uv.json'), 'w'), indent=1)
names = [p['name'] for p in PARTS]
json.dump({'size': SIZE, 'parts': names, 'window': [p['name'] for p in WINDOWS], 'class': {n: CL.of(n) for n in names}, 'copy': COPY,
           'hidden': {p['name']: [i for i, h in enumerate(p['hidden']) if h] for p in PARTS if any(p['hidden'])},
           'hidden_box': [h_lo.tolist(), h_hi.tolist()], 'density': density, 'fill': area_uv, 'area_turret': area_vis,
           'area_hull': hull_area, 'area_hidden': hidden_area, 'flat_uv': sorted(set(flat)), 'outside': outside},
          open(os.path.join(out_dir, 'atlas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- сцена для запекания: тела с UV и свои детали корпуса (res 1) ----------
for o in list(scene.collection.objects):
    bpy.data.objects.remove(o)


def finish(o, normals, uv):
    me = o.data
    me.shade_smooth()
    me.normals_split_custom_set(B(np.asarray(normals, float)).tolist())
    set_uv(o, uv)


for p in PARTS:
    finish(mesh_object(p['name'], p['verts'], p['faces']), p['normals'], UV[p['name']])
hull_parts = {}
for f in HULL:
    if f['lod'] == 'res 1':
        hull_parts.setdefault(f['key'].split('|')[0], []).append(f)
for part, faces in hull_parts.items():
    index, verts, polys, normals, uv = {}, [], [], [], []
    for f in faces:
        q, n = np.array(f['pts']), np.array(f['n'])
        t = np.c_[np.array(f['ab']), np.ones(len(f['ab']))] @ LAYOUT[f['key']].T
        order = list(range(len(q)))
        g = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(q) - 1))
        if float(g @ n.sum(0)) < 0:                          # обход наружу
            order.reverse()
        poly = []
        for k in order:
            key = tuple(np.round(q[k], 4))
            if key not in index:
                index[key] = len(verts)
                verts.append(q[k])
            poly.append(index[key])
        polys.append(poly)
        normals += [n[k] for k in order]
        uv += [t[k] for k in order]
    finish(mesh_object('hull|' + part, verts, polys), normals, uv)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path), compress=True)
print('UNWRAP DONE')
