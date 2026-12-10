# Этап 4: развёртка своих узлов M1129. Читает OBJ этапа 3 и дописывает только UV: строки v, vn, o и порядок граней
# остаются теми же, поэтому геометрия, кости и имена тел не меняются.
# blender -b --factory-startup -P unwrap.py -- <src/models> [размер] [--stowed-own]
# Пишет <src/models>/uv/{mortar,roof,stowage}.obj, uv/atlas.json (имена тел, кто чью развёртку повторяет) и uv/atlas.blend.
#
# Наложения островов только намеренные, копия берёт UV образца вершина в вершину и должна быть той же фигурой,
# переставленной без зеркала (проверяется подгонкой поворота и переноса):
#   - мины одного вида (18 стоячих, 16 торцов в тубусах);
#   - головки крепежа одного размера и одного класса материала;
#   - тела походной копии, совпадающие с боевыми (без --stowed-own).
import json, math, os, re, sys
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as CL

args = sys.argv[sys.argv.index('--') + 1:]
STOWED_OWN = '--stowed-own' in args
args = [a for a in args if not a.startswith('--')]
models = args[0]
SIZE = int(args[1]) if len(args) > 1 else 4096
FILES = {'mortar': 'mortar/mortar.obj', 'roof': 'details/roof.obj', 'stowage': 'details/stowage.obj'}
# во сколько раз плотнее или реже средней идут острова: (регулярное выражение имени тела, множитель)
DENSITY = [(r'sight_|glass_', 1.6), (r'round_', 1.35), (r'^st_', 0.75)]
RESIDUAL = 1e-4                                   # м: OBJ пишется с 5 знаками; больше — головки соседних размеров склеиваются


def read(path):
    """OBJ -> (строки файла, вершины, [(имя объекта, [(номер строки, [(v, vn)])])])."""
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

PARTS = []        # dict: file, name (кость|тело), obj, verts, faces, lines
SOURCE = {}
for tag, rel in FILES.items():
    lines, v, vn, objs = read(os.path.join(models, rel))
    SOURCE[tag] = lines
    for name, faces in objs:
        used = sorted({c[0] for _, f in faces for c in f})
        remap = {i: k for k, i in enumerate(used)}
        pts = v[used]
        idx = [[remap[c[0]] for c in f] for _, f in faces]
        me = bpy.data.meshes.new(name)
        me.from_pydata(B(pts).tolist(), [], idx)
        assert len(me.polygons) == len(idx), name
        me.shade_smooth()
        normals = B(vn[[c[1] for _, f in faces for c in f]])
        me.normals_split_custom_set(normals.tolist())
        me.uv_layers.new(name='UVMap')
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        PARTS.append({'file': tag, 'name': name, 'obj': o, 'verts': pts, 'faces': idx, 'lines': [i for i, _ in faces]})
print('тел', len(PARTS))

by_name = {p['name']: p for p in PARTS}
body = lambda p: p['name'].split('|')[1]


def normal(p, f):
    """нормаль грани; у щепок от фасок на тонких деталях (площадь меньше 0,05 мм2) — нулевая."""
    q = p['verts'][f]
    n = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1))
    size = np.linalg.norm(n)
    return n / size if size > 1e-7 else n * 0


def fit(a, b):
    """b — та же фигура, что a, после поворота и переноса (без зеркала): вершины идут в том же порядке.
    Крышки многоугольных торцов Blender у копий режет на треугольники по-разному, поэтому грани сравниваются не списком,
    а множеством рёбер: у каждой грани b все вершины лежат в гранях a той же ориентации.
    -> (расхождение, поворот) или None."""
    if len(a['verts']) != len(b['verts']) or len(a['faces']) != len(b['faces']):
        return None
    A, Q = a['verts'] - a['verts'].mean(0), b['verts'] - b['verts'].mean(0)
    u, _, vt = np.linalg.svd(A.T @ Q)
    d = np.sign(np.linalg.det(u @ vt))
    R = u @ np.diag([1, 1, d]) @ vt
    r = float(np.linalg.norm(A @ R - Q, axis=1).max())
    if r >= RESIDUAL:
        return None
    return (r, R) if match(a, b, R) is not None else None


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
        n = R @ normal(b, f)                     # нормаль грани b в осях a
        for v in f:
            best = max(corners.get(v, ()), default=None,
                       key=lambda c: (round(float(na[c[0]] @ n), 3), len(set(a['faces'][c[0]]) & set(f))))
            if best is None or (n.any() and float(na[best[0]] @ n) < 0.99):
                return None
            out.append(best[1])
    return out


# ---------- кто чью развёртку повторяет ----------
COPY = {}         # имя копии -> имя образца
KIND = {}         # имя образца -> 'mine' | 'bolt' | 'stowed'
# мины: вид (стоячая / торец) и часть
mines = {}
for p in PARTS:
    m = re.fullmatch(r'round_([cs])([lr]\d+)_(\w+)', body(p))
    if m:
        mines.setdefault((m[1], m[3]), []).append(p)
for key, group in mines.items():
    ref = group[0]
    KIND[ref['name']] = 'mine'
    for p in group[1:]:
        assert fit(ref, p), ('мина не совпала', p['name'])
        COPY[p['name']] = ref['name']
# крепёж: головки и шайбы
bolt_refs = []
for p in PARTS:
    if p['name'] in COPY or not re.match(r'(st_)?bolt_', body(p)):
        continue
    for ref in bolt_refs:
        if CL.of(ref['file'], ref['name']) == CL.of(p['file'], p['name']) and fit(ref, p):
            COPY[p['name']] = ref['name']
            break
    else:
        bolt_refs.append(p)
        KIND[p['name']] = 'bolt'
# походная копия
own_stowed = []
if not STOWED_OWN:
    live = [p for p in PARTS if p['file'] == 'mortar' and p['name'].split('|')[0] != 'stowed']
    named = {body(p): p for p in live}
    for p in PARTS:
        if p['name'].split('|')[0] != 'stowed' or p['name'] in COPY:
            continue
        twin = named.get(re.sub(r'^(bolt_(washer_)?)?st_', r'\1', body(p)))
        if twin and twin['name'] not in COPY and fit(twin, p):
            COPY[p['name']] = twin['name']
        else:
            own_stowed.append(body(p))
    if own_stowed:
        print('тела походной копии со своей развёрткой (%d): %s' % (len(own_stowed), ', '.join(sorted(own_stowed))))
UNIQUE = [p for p in PARTS if p['name'] not in COPY]
print('образцов %d, копий %d (мины %d, крепёж %d, походная копия %d)' % (
    len(UNIQUE), len(COPY), sum('round_' in k for k in COPY), sum('bolt_' in k for k in COPY),
    sum(k.startswith('stowed|') and 'bolt_' not in k for k in COPY)))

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
    k = next((f for rx, f in DENSITY if re.search(rx, body(p))), 1.0)
    if k != 1.0:
        p['obj'].data.uv_layers.active.data.foreach_set('uv', (uv_of(p['obj']) * k).ravel())
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=0.0015, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
for name, ref in COPY.items():
    a, b = by_name[ref], by_name[name]
    R = fit(a, b)[1]
    b['obj'].data.uv_layers.active.data.foreach_set('uv', uv_of(a['obj'])[match(a, b, R)].ravel())


# ---------- проверки развёртки и выгрузка ----------
def tri_area(p):
    return 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))


area3 = area_uv = 0.0
flat_uv, flipped, outside = [], [], 0
dens = []
for p in PARTS:
    uv = uv_of(p['obj'])
    outside += int(((uv < -1e-5) | (uv > 1 + 1e-5)).any(1).sum())
    at = 0
    a3p = auv = 0.0
    for f in p['faces']:
        n = len(f)
        q, t = p['verts'][f], uv[at:at + n].astype(np.float64)
        at += n
        s3 = sum(tri_area(q[[0, k, k + 1]]) for k in range(1, n - 1))
        s2 = abs(sum(t[k, 0] * t[(k + 1) % n, 1] - t[(k + 1) % n, 0] * t[k, 1] for k in range(n))) / 2
        if s3 > 1e-8 and s2 < 1e-11:
            flat_uv.append(p['name'])
        a3p += s3
        auv += s2
    if p['name'] not in COPY:
        area3 += a3p
        area_uv += auv
        dens.append((body(p), math.sqrt(auv / max(a3p, 1e-9)) * SIZE))
density = math.sqrt(area_uv / area3) * SIZE
print('площадь образцов %.1f м2, заполнение атласа %.0f%%, плотность %.0f пикс/м' % (area3, area_uv * 100, density))
print('граней без развёртки %d, вершин UV вне квадрата %d' % (len(flat_uv), outside))

os.makedirs(os.path.join(models, 'uv'), exist_ok=True)
for tag in FILES:
    lines = list(SOURCE[tag])
    insert, count = {}, 0
    for p in (p for p in PARTS if p['file'] == tag):
        uv = uv_of(p['obj'])
        at, block = 0, []
        for line_no, f in zip(p['lines'], p['faces']):
            corners = lines[line_no].split()[1:]
            out = []
            for c in corners:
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
    path = os.path.join(models, 'uv', tag + '.obj')
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(text))
    # всё, кроме UV, должно совпасть с исходником
    keep = lambda t: [l if not l.startswith('f ') else 'f ' + ' '.join(c.split('/')[0] + '/' + c.split('/')[-1] for c in l.split()[1:])
                      for l in t if not l.startswith('vt ')]
    assert keep(text) == keep(SOURCE[tag]), tag + ': изменилось не только UV'

for name, ref in COPY.items():
    assert CL.of(by_name[name]['file'], name) == CL.of(by_name[ref]['file'], ref), ('копия другого класса', name, ref)
json.dump({'size': SIZE, 'class': {p['name']: CL.of(p['file'], p['name']) for p in PARTS}, 'density': density, 'fill': area_uv, 'area': area3, 'flat_uv': sorted(set(flat_uv)), 'outside': outside,
           'stowed_own': own_stowed, 'parts': [[p['file'], p['name']] for p in PARTS], 'copy': COPY, 'kind': KIND},
          open(os.path.join(models, 'uv', 'atlas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(models, 'uv', 'atlas.blend')), compress=True)
print('UNWRAP DONE')
