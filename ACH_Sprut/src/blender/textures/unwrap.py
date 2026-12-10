# Этап 4: развёртка своих деталей и навесной брони «Спрут-СДМ» в один атлас 4096. К own.obj (геометрия этапа 3,
# details.py) дописываются только UV: строки v, vn, o и порядок граней те же, поэтому геометрия, кости и имена тел
# не меняются.
# blender -b --factory-startup -P unwrap.py -- <src/models> <рабочая папка> [размер]
# Пишет models/uv/own.obj, uv/atlas.json (классы, копии) и <рабочая>/atlas.blend для запекания.
#
# Наложения только намеренные: копия берёт UV образца вершина в вершину и должна быть той же фигурой, переставленной
# без зеркала и без переворота верха, того же класса; кроме крепёжных головок — на той же высоте (пыль и грязь образца
# годятся копии). Прутья соседних секций берут два разных участка по очереди.
import json, math, os, re, sys
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as CL

args = sys.argv[sys.argv.index('--') + 1:]
models, work = args[0], args[1]
SIZE = int(args[2]) if len(args) > 2 else 4096
RESIDUAL = 1.2e-4                                # м: OBJ пишется с 5 знаками
SAME_HEIGHT = 0.03
# во сколько раз плотнее или реже средней идут острова
DENSITY = [(r'glass_', 1.5), (r'(pano_|mod_(yoke|ammo|optic|cradle)|mask_|muzzle_)', 1.25), (r'bolt_', 1.2)]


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


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
B = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)      # координаты замеров -> Blender
SOURCE, V, VN, OBJS = read(os.path.join(models, 'own.obj'))
PARTS = []
for name, faces in OBJS:
    used = sorted({c[0] for _, f in faces for c in f})
    remap = {i: k for k, i in enumerate(used)}
    pts = V[used]
    idx = [[remap[c[0]] for c in f] for _, f in faces]
    me = bpy.data.meshes.new(name)
    me.from_pydata(B(pts).tolist(), [], idx)
    assert len(me.polygons) == len(idx), name
    me.shade_smooth()
    me.normals_split_custom_set(B(VN[[c[1] for _, f in faces for c in f]]).tolist())
    me.uv_layers.new(name='UVMap')
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    PARTS.append({'name': name, 'obj': o, 'verts': pts, 'faces': idx, 'lines': [i for i, _ in faces]})
by_name = {p['name']: p for p in PARTS}
assert len(by_name) == len(PARTS), 'повторяющиеся имена тел'
bone = lambda p: p['name'].split('|')[0]
body = lambda p: p['name'].split('|')[1]
print('тел', len(PARTS))


def normal(p, f):
    q = p['verts'][f]
    n = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1))
    size = np.linalg.norm(n)
    return n / size if size > 1e-7 else n * 0


def match(a, b, R):
    """для каждого угла каждой грани b — номер угла (в общем списке петель) грани a с тем же положением и ориентацией."""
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
    """b — та же фигура, что a, после переноса и поворота без зеркала и без переворота верха -> петли a или None."""
    if len(a['verts']) != len(b['verts']) or len(a['faces']) != len(b['faces']):
        return None
    A, Q = a['verts'] - a['verts'].mean(0), b['verts'] - b['verts'].mean(0)
    u, _, vt = np.linalg.svd(A.T @ Q)
    d = np.sign(np.linalg.det(u @ vt))
    R = u @ np.diag([1, 1, d]) @ vt
    if float(np.linalg.norm(A @ R - Q, axis=1).max()) >= RESIDUAL:
        # у симметричного прутка поворот неоднозначен: сначала пробуется чистый перенос
        if float(np.linalg.norm(A - Q, axis=1).max()) >= RESIDUAL:
            return None
        R = np.eye(3)
    elif float(np.linalg.norm(A - Q, axis=1).max()) < RESIDUAL:
        R = np.eye(3)
    if R[1, 1] < 0.98:
        return None
    return match(a, b, R)


def head(p):
    """крепёжная головка (а не палец или бобышка): короткий восьми-/шестигранник."""
    if not body(p).startswith('bolt_'):
        return False
    half = len(p['verts']) // 2
    return float(np.linalg.norm(p['verts'][half:].mean(0) - p['verts'][:half].mean(0))) < 0.0135


def variant(p):
    """прутья соседних секций решётки — на двух участках по очереди; левый и правый борт делят один."""
    m = re.match(r'(slat_bar|slat_mid_bar|slat_post)_[lr](\d+)_', body(p))
    return int(m[2]) % 2 if m else 0


COPY, LOOPS, refs = {}, {}, {}
for p in PARTS:
    if not re.match(CL.SHARE, body(p)):
        continue
    cls = CL.of(p['name'])
    key = (cls, len(p['verts']), len(p['faces']), 'head' if head(p) else bone(p), variant(p))
    y = float(p['verts'][:, 1].mean())
    for r, ry in refs.setdefault(key, []):
        if (head(p) or abs(ry - y) < SAME_HEIGHT) and (loops := fit(r, p)) is not None:
            COPY[p['name']], LOOPS[p['name']] = r['name'], loops
            break
    else:
        refs[key].append((p, y))
UNIQUE = [p for p in PARTS if p['name'] not in COPY]
print('образцов %d, копий %d (из них головок %d)' % (len(UNIQUE), len(COPY), sum(head(by_name[n]) for n in COPY)))

# ---------- развёртка образцов в одну страницу ----------
for p in PARTS:
    p['obj'].select_set(p['name'] not in COPY)
bpy.context.view_layer.objects.active = UNIQUE[0]['obj']
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(48), island_margin=0.0, area_weight=0.0, correct_aspect=True)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode='OBJECT')


def uv_of(o):
    a = np.empty(len(o.data.loops) * 2, np.float32)
    o.data.uv_layers.active.data.foreach_get('uv', a)
    return a.reshape(-1, 2)


for p in UNIQUE:
    k = next((f for rx, f in DENSITY if re.match(rx, body(p))), 1.0)
    if k != 1.0:
        p['obj'].data.uv_layers.active.data.foreach_set('uv', (uv_of(p['obj']) * k).ravel())
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=0.0009, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
for name, ref in COPY.items():
    by_name[name]['obj'].data.uv_layers.active.data.foreach_set('uv', uv_of(by_name[ref]['obj'])[LOOPS[name]].ravel())


# ---------- проверки развёртки и выгрузка ----------
def tri_area(q):
    return 0.5 * np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0]))


area3 = area_uv = total3 = 0.0
flat_uv, outside, dens = [], 0, {}
for p in PARTS:
    uv = uv_of(p['obj'])
    outside += int(((uv < -1e-5) | (uv > 1 + 1e-5)).any(1).sum())
    at, a3, a2 = 0, 0.0, 0.0
    for f in p['faces']:
        n = len(f)
        q, t = p['verts'][f], uv[at:at + n].astype(np.float64)
        at += n
        s3 = sum(tri_area(q[[0, k, k + 1]]) for k in range(1, n - 1))
        s2 = abs(sum(t[k, 0] * t[(k + 1) % n, 1] - t[(k + 1) % n, 0] * t[k, 1] for k in range(n))) / 2
        if s3 > 1e-7 and s2 < 1e-12:
            flat_uv.append(p['name'])
        a3 += s3
        a2 += s2
    total3 += a3
    if p['name'] not in COPY:
        area3 += a3
        area_uv += a2
        dens[p['name']] = math.sqrt(a2 / max(a3, 1e-9)) * SIZE
density = math.sqrt(area_uv / area3) * SIZE
plain = [d for n, d in dens.items() if not any(re.match(rx, n.split('|')[1]) for rx, _ in DENSITY)]
print('площадь всех тел %.1f м2, образцов %.1f м2, заполнение атласа %.0f%%, плотность %.0f пикс/м (обычных деталей %.0f)'
      % (total3, area3, area_uv * 100, density, float(np.median(plain))))
print('тел с гранями без развёртки %d, вершин UV вне квадрата %d' % (len(set(flat_uv)), outside))

os.makedirs(os.path.join(models, 'uv'), exist_ok=True)
lines = list(SOURCE)
insert, count = {}, 0
for p in PARTS:
    uv = uv_of(p['obj'])
    at, block = 0, []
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
open(os.path.join(models, 'uv', 'own.obj'), 'w', encoding='utf-8', newline='\n').write('\n'.join(text))
keep = lambda t: [l if not l.startswith('f ') else 'f ' + ' '.join(c.split('/')[0] + '/' + c.split('/')[-1] for c in l.split()[1:])
                  for l in t if not l.startswith('vt ')]
assert keep(text) == keep(SOURCE), 'изменилось не только UV'
for name, ref in COPY.items():
    assert CL.of(name) == CL.of(ref), ('копия другого класса', name, ref)
json.dump({'size': SIZE, 'density': density, 'density_plain': float(np.median(plain)), 'fill': area_uv, 'area': total3, 'area_unique': area3,
           'flat_uv': sorted(set(flat_uv)), 'outside': outside, 'parts': [p['name'] for p in PARTS],
           'class': {p['name']: CL.of(p['name']) for p in PARTS}, 'copy': COPY, 'heads': [p['name'] for p in UNIQUE if head(p)]},
          open(os.path.join(models, 'uv', 'atlas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
os.makedirs(work, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(work, 'atlas.blend')), compress=True)
print('UNWRAP DONE')
