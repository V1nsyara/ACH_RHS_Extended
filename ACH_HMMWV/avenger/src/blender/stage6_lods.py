# Этап 6: дальние LOD'ы башни Avenger (res 2–4), теневые объёмы и выпуклые тела геометрии.
# Res 1 и View Gunner не трогаются: их stage6_build.js берёт прямо из models/uv/turret.obj.
# blender -b --factory-startup -P stage6_lods.py -- <models/uv/turret.obj> <turret_low.obj (ACH_LOWSEG=1)> <выход>
# Выход: lod2..lod4.obj (с UV), shadow0.obj, shadow1.obj (без UV), geo.json (тела), report.json.
# Система координат — замеров (X влево, Y вверх, Z вперёд), как в turret.obj.
import json, math, os, re, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
OBJ, LOW, OUT = args
os.makedirs(OUT, exist_ok=True)


def read_obj(path):
    v, vt, objs, cur = [], [], {}, None
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append(tuple(float(a) for a in line.split()[1:4]))
        elif line.startswith('vt'):
            vt.append(tuple(float(a) for a in line.split()[1:3]))
        elif line.startswith('o '):
            cur = objs.setdefault(line[2:].strip(), [])
        elif line.startswith('f '):
            cur.append([tuple((int(x) - 1 if x else -1) for x in (c.split('/') + [''])[:2]) for c in line.split()[1:]])
    return v, vt, objs


def features(V, objs):
    out = {}
    for n, faces in objs.items():
        pts = [V[i] for i in {c[0] for f in faces for c in f}]
        lo = [min(p[k] for p in pts) for k in range(3)]
        hi = [max(p[k] for p in pts) for k in range(3)]
        out[n] = (lo, hi, math.dist(lo, hi), sum(len(f) - 2 for f in faces))
    return out


def make_mesh(V, VT, name, faces, uv):
    idx = sorted({c[0] for f in faces for c in f})
    m = {i: k for k, i in enumerate(idx)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([V[i] for i in idx], [], [[m[c[0]] for c in f] for f in faces])
    if uv:
        layer = me.uv_layers.new(name='uv')
        k = 0
        for f in faces:
            for c in f:
                layer.data[k].uv = VT[c[1]] if c[1] >= 0 else (0, 0)
                k += 1
    me.update()
    return me


def triangulated(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()


def decimate(me, ratio, name):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    triangulated(me)
    if ratio < 0.999 and len(me.polygons) > 12:
        md = ob.modifiers.new('d', 'DECIMATE')
        md.decimate_type = 'COLLAPSE'
        md.ratio = ratio
        md.use_collapse_triangulate = True
        md.delimit = {'UV'}
        bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def surface(me):
    """Треугольники поверхности и точки на них: для меры отклонения упрощённого тела."""
    me.calc_loop_triangles()
    co = [v.co.copy() for v in me.vertices]
    tris = [tuple(t.vertices) for t in me.loop_triangles]
    pts = []
    for t in tris:
        a, b, c = (co[i] for i in t)
        for i in range(5):
            for j in range(5 - i):
                pts.append(a + (b - a) * (i / 4) + (c - a) * (j / 4))
    return BVHTree.FromPolygons(co, tris), pts


def deviation(a, b):
    """Двустороннее расстояние: дыры ловятся от оригинала, отогнутые грани — от упрощённого."""
    worst = 0.0
    for src, dst in ((a, b), (b, a)):
        for p in src[1]:
            hit = dst[0].find_nearest(p)
            worst = max(worst, hit[3] if hit[0] is not None else 1e9)
    return worst


def simplify(n, faces, ratio, tol):
    """Упростить деталь не сильнее, чем позволяет допуск tol (м)."""
    ref = make_mesh(V, VT, n, faces, True)
    triangulated(ref)
    ref_s = surface(ref)
    for r in (ratio, ratio * 2, ratio * 3.5, ratio * 5):
        if r >= 0.999:
            break
        cand = decimate(make_mesh(V, VT, n, faces, True), r, n)
        if len(cand.polygons) and deviation(ref_s, surface(cand)) <= tol:
            bpy.data.meshes.remove(ref)
            return cand
        bpy.data.meshes.remove(cand)
    return ref


def write_obj(path, items, uv):
    """items: [(имя, mesh)] -> OBJ; нормали по углу 40°, как в игре."""
    lines, nv, nvt, nvn, tris = [], 0, 0, 0, 0
    for name, me in items:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(40))
        me.calc_loop_triangles()
        lines.append('o ' + name)
        for p in me.vertices:
            lines.append('v %.5f %.5f %.5f' % tuple(p.co))
        uvl = me.uv_layers.active if uv and me.uv_layers else None
        if uvl:
            for l in me.loops:
                lines.append('vt %.5f %.5f' % tuple(uvl.data[l.index].uv))
        nrm = me.corner_normals
        for l in me.loops:
            lines.append('vn %.4f %.4f %.4f' % tuple(nrm[l.index].vector))
        for poly in me.polygons:
            c = []
            for l in poly.loop_indices:
                vi = me.loops[l].vertex_index + 1 + nv
                c.append('%d/%s/%d' % (vi, (str(l + 1 + nvt) if uvl else ''), l + 1 + nvn))
            lines.append('f ' + ' '.join(c))
            tris += len(poly.loop_indices) - 2
        nv += len(me.vertices)
        nvt += len(me.loops) if uvl else 0
        nvn += len(me.loops)
    open(path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    return tris


V, VT, OBJS = read_obj(OBJ)
FEAT = features(V, OBJS)
report = {'res1': sum(f[3] for f in FEAT.values())}

# ---------- видимые LOD'ы ----------
# силуэт: остаётся в любом LOD независимо от размера
PROTECT = re.compile(r'\|(ring_drum|floor|skirt_|wall_|nose_wall|nose_cap|rear_wall|roof|frame_|glass_canopy|axle|pod_[lr]$|mg_housing|mg_barrel|optic_body|sensor_box|rear_low|ammo_box|ant_base|ant_post)|^aerial_')
# уровень: (минимальная диагональ тела, доля треугольников, допуск отклонения, м)
LODS = {2: (0.09, 0.40, 0.015), 3: (0.20, 0.22, 0.03), 4: (0.45, 0.12, 0.06)}
for lod, (dmin, ratio, tol) in LODS.items():
    items = []
    for n, faces in OBJS.items():
        lo, hi, diag, tri = FEAT[n]
        part = n.split('|', 1)[1]
        keep = bool(PROTECT.search(n))
        if lod >= 3 and part.startswith(('int_', 'handle_int_', 'bolt_int_')):
            continue                                        # салон: издалека за стеклом не виден
        if part.startswith('bolt_') or re.search(r'(^|_)bolt(_|$)', part):
            continue
        if lod >= 4 and n.startswith('aerial_'):
            continue
        if diag < dmin and not keep:
            continue
        items.append((n, simplify(n, faces, 1.0 if tri <= 44 else ratio, tol)))
    report['res%d' % lod] = write_obj(os.path.join(OUT, 'lod%d.obj' % lod), items, True)
    for _, me in items:
        bpy.data.meshes.remove(me)

# ---------- теневые объёмы: из сборки с малым числом граней, без мелочи, на 5 мм внутрь ----------
LV, LVT, LOBJS = read_obj(LOW)
LF = features(LV, LOBJS)
SKIP = re.compile(r'\|(int_|handle_int_|glass_|bolt_|wire_|av_|chute)|^(aerial_|av_stg)')


def closed(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    ok = all(len(e.link_faces) == 2 for e in bm.edges)
    bm.free()
    return ok


for k, (dmin, ratio) in enumerate(((0.22, 0.55), (0.55, 0.25))):
    items, open_bodies = [], []
    for n, faces in LOBJS.items():
        lo, hi, diag, tri = LF[n]
        if SKIP.search(n) or diag < dmin and not PROTECT.search(n):
            continue
        if re.search(r'(^|_)bolt(_|$)', n.split('|', 1)[1]):
            continue
        me = make_mesh(LV, LVT, n, faces, False)
        triangulated(me)
        if tri > 60:                                        # упрощение только пока тело остаётся замкнутым
            cand = decimate(me.copy(), ratio, n)
            if closed(cand):
                bpy.data.meshes.remove(me)
                me = cand
            else:
                bpy.data.meshes.remove(cand)
        if min(hi[i] - lo[i] for i in range(3)) > 0.025:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            bm.normal_update()
            move = [(v, v.normal.copy()) for v in bm.verts]
            for v, nrm in move:
                v.co -= nrm * 0.005
            bm.to_mesh(me)
            bm.free()
        # вырожденные треугольники убрать схлопыванием ребра (тело остаётся замкнутым): сборщик их всё равно выбросит
        bm = bmesh.new()
        bm.from_mesh(me)
        for _ in range(200):
            bm.faces.ensure_lookup_table()
            flat = next((f for f in bm.faces if f.calc_area() < 1e-6), None)
            if flat is None:
                break
            bmesh.ops.collapse(bm, edges=[min(flat.edges, key=lambda e: e.calc_length())])
            bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        if not closed(me):
            open_bodies.append(n)
        items.append((n, me))
    report['shadow%d' % k] = write_obj(os.path.join(OUT, 'shadow%d.obj' % k), items, False)
    report['shadow%d_open' % k] = open_bodies
    for _, me in items:
        bpy.data.meshes.remove(me)

# ---------- выпуклые тела геометрии ----------
# имя тела -> (кость, шаблон имён деталей, материал Fire Geometry, в каких LOD'ах)
# G — Geometry, P — Geometry PhysX, V — View Geometry, F — Fire Geometry
PLATE, METAL, GUN, GLASS = 'armour_plate_7mm', 'metal_plate', 'iron_cast_plate', 'glass_plate'
BODIES = []


def body(name, parts, mat, lods, ndir=26):
    rx = re.compile(parts)
    ns = [n for n in OBJS if rx.search(n)]
    if not ns:
        raise SystemExit('нет деталей для тела ' + name)
    BODIES.append((name, ns, mat, lods, ndir))


# кабина наводчика: для пуль и взгляда ИИ — тонкими листами (внутри сидит человек), для столкновений — целиком
body('cab', r'^otocvez\|(floor|wall_[lr]|nose_wall|nose_cap|rear_wall|roof|frame_(side_[lr]|bottom|top)|glass_canopy)$', PLATE, 'GP', 32)
body('floor', r'^otocvez\|(floor|skirt_[lr])$', PLATE, 'FV')
body('wall_l', r'^otocvez\|wall_l$', PLATE, 'FV')
body('wall_r', r'^otocvez\|wall_r$', PLATE, 'FV')
body('nose_wall', r'^otocvez\|nose_wall$', PLATE, 'FV')
body('nose_cap', r'^otocvez\|nose_cap$', PLATE, 'FV')
body('rear_wall', r'^otocvez\|rear_wall$', PLATE, 'FV')
body('roof', r'^otocvez\|roof$', PLATE, 'FV')
body('canopy', r'^otocvez\|glass_canopy$', GLASS, 'F')
body('ring', r'^otocvez\|ring_(drum|collar)$', PLATE, 'GF', 20)
body('pod_l', r'^otochlaven\|pod_l$', METAL, 'GPVF')
body('pod_r', r'^otochlaven\|pod_r$', METAL, 'GPVF')
body('gun', r'^otochlaven\|mg_(housing|low)$', GUN, 'GVF')
body('barrel', r'^otochlaven\|mg_barrel$', GUN, 'F', 14)
body('optic', r'^otochlaven\|optic_(body|tray)$', METAL, 'GVF')
body('axle', r'^otochlaven\|axle$', GUN, 'F', 16)
body('rear_low', r'^otocvez\|rear_low$', METAL, 'GVF')
body('rear_top', r'^otocvez\|(rear_box_(l|r|mid)|sensor_box|rear_shelf)$', METAL, 'GVF')
body('ammo', r'^otocvez\|ammo_(box|lid)$', METAL, 'GF')

fib = []
for i in range(48):
    z = 1 - 2 * (i + 0.5) / 48
    r = math.sqrt(max(0.0, 1 - z * z))
    a = i * math.pi * (3 - math.sqrt(5))
    fib.append(Vector((r * math.cos(a), r * math.sin(a), z)))
axes6 = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]

geo = []
for name, ns, mat, lods, ndir in BODIES:
    pts = [Vector(V[c[0]]) for n in ns for f in OBJS[n] for c in f]
    dirs = fib[::max(1, 48 // (ndir - 6))] + axes6
    pick = {}
    for d in dirs:
        best = max(range(len(pts)), key=lambda i: pts[i].dot(d))
        pick[tuple(round(x, 5) for x in pts[best])] = pts[best]
    # углы габарита, которые реально есть на теле: у ящиков опорные точки иначе пропускают углы
    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]
    for p in pts:
        if all(min(abs(p[k] - lo[k]), abs(p[k] - hi[k])) < 0.012 for k in range(3)):
            pick[tuple(round(x, 2) for x in p)] = p
    bm = bmesh.new()
    for p in pick.values():
        bm.verts.new(p)
    bm.verts.ensure_lookup_table()
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:], use_existing_faces=False)
    bmesh.ops.delete(bm, geom=list(set(res['geom_interior'] + res['geom_unused'])), context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.verts.index_update()
    verts = [list(v.co) for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bones = {n.split('|')[0] for n in ns}
    if len(bones) != 1:
        raise SystemExit('тело %s на нескольких костях: %s' % (name, bones))
    geo.append({'name': name, 'bone': bones.pop(), 'mat': mat, 'lods': lods, 'volume': bm.calc_volume(),
                'verts': verts, 'faces': faces})
    bm.free()

json.dump(geo, open(os.path.join(OUT, 'geo.json'), 'w'))
report['bodies'] = [(b['name'], b['bone'], b['lods'], len(b['verts']), round(b['volume'], 4)) for b in geo]
json.dump(report, open(os.path.join(OUT, 'report.json'), 'w'), indent=1, ensure_ascii=False)
print('LODS', json.dumps({k: v for k, v in report.items() if k != 'bodies'}, ensure_ascii=False))
for b in report['bodies']:
    print('BODY', b)
