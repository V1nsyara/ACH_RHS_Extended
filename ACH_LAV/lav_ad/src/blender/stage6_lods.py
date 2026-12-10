# Этап 6: LOD'ы башни LAV-AD для res 2–6, теневые тела и выпуклые тела геометрии. Геометрия res 1 не трогается (её читает stage6_build.js прямо из models/uv/turret.obj).
# blender -b --factory-startup -P stage6_lods.py -- <models/uv/turret.obj> <models/uv/atlas.json> <models/turret/axes.json> <выход>
# Выход (на каждый набор stinger / hydra): lod2..lod6.obj, shadow0.obj, shadow1.obj (без UV), geo.json (выпуклые тела), report.json.
# Система координат — замеров (X влево, Y вверх, Z вперёд), как в turret.obj; никаких поворотов осей.
import json, math, os, re, sys
import bpy, bmesh
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
OBJ, ATLAS, AXES, OUT = args
os.makedirs(OUT, exist_ok=True)
ATL = json.load(open(ATLAS, encoding='utf-8'))
CLASS = ATL['class']
AX = json.load(open(AXES, encoding='utf-8'))
AXIS_X = AX['turret']['axis'][0][0]

INTERIOR = {'salon', 'seat', 'screen', 'button', 'radio', 'red', 'lamp'}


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
            cur.append([tuple((int(x) - 1 if x else -1) for x in c.split('/')[:2]) for c in line.split()[1:]])
    return v, vt, objs


V, VT, OBJS = read_obj(OBJ)


def in_variant(name, variant):
    part = name.split('|', 1)[1]
    if re.search(r'(^|_)st_', part):
        return variant == 'stinger'
    if re.search(r'(^|_)hy_|hydra', part):
        return variant == 'hydra'
    return True


def feat(name, faces):
    idx = {c[0] for f in faces for c in f}
    pts = [V[i] for i in idx]
    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]
    return lo, hi, math.dist(lo, hi), sum(len(f) - 2 for f in faces)


FEAT = {n: feat(n, f) for n, f in OBJS.items()}

# защищённые детали: остаются в любом LOD независимо от размера (то, что двигается или даёт силуэт)
PROTECT = re.compile(r'^(hatch_(gunner|commander)\|lid_|ad_barrels\|barrel_|otocvez\|half_|otocvez\|ring|otocvez\|coaming|otochlaven\|(side_pod|st_pod|hy_pod|receiver$|cradle_cheek)|otocvez\|mast_tube|otocvez\|optic_body)')

# параметры LOD: (минимальная диагональ тела, доля треугольников, внутренность оставлять, delimit по UV)
LODS = {2: (0.060, 0.60, False, True), 3: (0.12, 0.38, False, True), 4: (0.25, 0.22, False, False),
        5: (0.45, 0.13, False, False), 6: (0.75, 0.08, False, False)}


def make_mesh(name, faces, uv=True):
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


def decimate(me, ratio, delimit, name, shrink=0.0):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    triangulated(me)
    if ratio < 0.999 and len(me.polygons) > 12:
        md = ob.modifiers.new('d', 'DECIMATE')
        md.decimate_type = 'COLLAPSE'
        md.ratio = ratio
        md.use_collapse_triangulate = True
        if delimit:
            md.delimit = {'UV'}
        bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def write_obj(path, items, uv=True):
    """items: [(name, mesh)] -> OBJ с UV и нормалями по углу 40°."""
    lines, nv, nvt, nvn = [], 0, 0, 0
    tris = 0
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


def is_interior(n):
    # салон и всё целиком ниже верха палубы (в res 2+ палуба цела: снаружи не видно)
    return CLASS.get(n) in INTERIOR or FEAT[n][1][1] < 2.10


report = {}
for variant in ('stinger', 'hydra'):
    names = [n for n in OBJS if in_variant(n, variant)]
    out = os.path.join(OUT, variant)
    os.makedirs(out, exist_ok=True)
    rep = {'res1': sum(FEAT[n][3] for n in names)}
    # ---------- видимые LOD'ы ----------
    for lod, (dmin, ratio, keep_in, delim) in LODS.items():
        items = []
        for n in names:
            lo, hi, diag, tri = FEAT[n]
            if is_interior(n) and not keep_in and not PROTECT.match(n):
                continue
            if n.startswith(('aerial_',)) and lod >= 4:
                continue
            if diag < dmin and not PROTECT.match(n):
                continue
            if re.search(r'\|bolt_', n) and lod >= 2:
                continue
            items.append((n, decimate(make_mesh(n, OBJS[n]), 1.0 if tri < 40 and lod < 5 else ratio, delim, n)))
        rep['res%d' % lod] = write_obj(os.path.join(out, 'lod%d.obj' % lod), items)
        for _, me in items:
            bpy.data.meshes.remove(me)
    # ---------- тени: замкнутые тела без UV, вжатые внутрь на 5 мм ----------
    for k, (dmin, ratio, tag) in enumerate(((0.10, 0.30, 'shadow0'), (0.35, 0.12, 'shadow1'))):
        items = []
        for n in names:
            lo, hi, diag, tri = FEAT[n]
            if is_interior(n) or re.search(r'\|(bolt_|wire_|glass_|aerial_)', n) or n.startswith('aerial_'):
                continue
            if diag < dmin and not PROTECT.match(n):
                continue
            me = make_mesh(n, OBJS[n], uv=False)
            me = decimate(me, ratio, False, n)
            if min(hi[i] - lo[i] for i in range(3)) > 0.03:
                bm = bmesh.new()
                bm.from_mesh(me)
                c = sum((v.co for v in bm.verts), Vector()) / max(1, len(bm.verts))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                bm.verts.ensure_lookup_table()
                for v in bm.verts:
                    v.co -= v.normal * 0.005
                bm.to_mesh(me)
                bm.free()
            items.append((n, me))
        rep[tag] = write_obj(os.path.join(out, tag + '.obj'), items, uv=False)
        for _, me in items:
            bpy.data.meshes.remove(me)

    # ---------- выпуклые тела геометрии ----------
    def group(n):
        bone, part = n.split('|', 1)
        lo, hi, diag, tri = FEAT[n]
        c = [(lo[i] + hi[i]) / 2 for i in range(3)]
        if bone.startswith('aerial_') or bone in ('ad_rod',) or is_interior(n):
            return None
        if re.search(r'(^|_)(wire|bolt)', part) or re.match(r'(antenna_(flange|body|base|arm|nut|disc)|glass_dome)', part):
            return None
        if bone.startswith(('hatch_',)):
            return bone
        if bone == 'ad_barrels':
            return 'barrels'
        if bone == 'ad_link':
            return 'link'
        if bone.startswith('ad_rkt'):
            return 'pod_top'
        if bone.startswith('ad_stg'):
            k = int(bone[6:])
            return 'pod_right' if k <= 4 else 'pod_top'
        if bone == 'otochlaven':
            if re.match(r'(side_|bolt_side)', part) and 'bolt' not in part.split('_')[0]:
                return 'pod_right'
            if re.search(r'(^|_)(st|hy)_', part) or part.startswith('bolt_st') or part.startswith('bolt_hy'):
                return 'pod_top'
            return 'gun'
        # otocvez
        if re.match(r'smoke', part):
            return 'smoke_L' if c[0] > AXIS_X else 'smoke_R'
        if part.startswith('antenna_can'):
            return 'can'
        if re.match(r'(mast_(tube|collar|cap|clamp|post_cap)|antenna)', part):
            return 'mast_tube'
        if part.startswith('mast'):
            return 'mast_base'
        if re.match(r'(rear|ammo_lid|extinguisher|box_|lock)', part):
            return 'rear_L' if c[0] > AXIS_X else 'rear_R'
        if re.match(r'(optic|pivot_(drum|housing)|drum|eye|sight|glass_(optic|frame_tv|eyepiece))', part):
            return 'optic_L' if c[0] > AXIS_X else 'optic_R'
        if re.match(r'(ring|pan|turret_floor|cover_front|front_box|bolt_ring)', part) or hi[1] < 2.20:
            return 'ring'
        return 'half_L' if c[0] > AXIS_X else 'half_R'

    members = {}
    for n in names:
        g = group(n)
        if g:
            members.setdefault(g, []).append(n)
    bodies = []
    DIRS = 40                                         # направлений для опорных точек: тело получается выпуклой оболочкой самых дальних точек
    fib = []
    for i in range(DIRS):
        z = 1 - 2 * (i + 0.5) / DIRS
        r = math.sqrt(max(0.0, 1 - z * z))
        a = i * math.pi * (3 - math.sqrt(5))
        fib.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    fib += [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    for g, ns in sorted(members.items()):
        pts = []
        bones = {}
        for n in ns:
            for f in OBJS[n]:
                for c in f:
                    pts.append(Vector(V[c[0]]))
            bones[n.split('|')[0]] = bones.get(n.split('|')[0], 0) + FEAT[n][3]
        ndir = 16 if g.startswith('hatch_') else (24 if g.startswith(('smoke', 'barrels', 'link')) else DIRS + 6)
        pick = {}
        for d in (fib if ndir > 30 else fib[:ndir - 6] + fib[-6:]):
            best = max(range(len(pts)), key=lambda i: pts[i].dot(d))
            pick[tuple(round(x, 5) for x in pts[best])] = pts[best]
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
        vol = bm.calc_volume()
        verts = [list(v.co) for v in bm.verts]
        faces = [[v.index for v in f.verts] for f in bm.faces]
        lo = [min(p[k] for p in verts) for k in range(3)]
        hi = [max(p[k] for p in verts) for k in range(3)]
        bone = max(bones, key=bones.get)
        bodies.append({'name': g, 'bone': bone, 'bones': sorted(bones), 'names': ns, 'members': len(ns), 'volume': vol,
                       'verts': verts, 'faces': faces, 'bbox': [lo, hi]})
        bm.free()
    rep['bodies'] = [(b['name'], b['bone'], len(b['verts']), len(b['faces']), round(b['volume'], 4)) for b in bodies]
    json.dump(bodies, open(os.path.join(out, 'geo.json'), 'w'))
    report[variant] = rep

json.dump(report, open(os.path.join(OUT, 'report.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'bodies'} for k, v in report.items()}, ensure_ascii=False))
for k, v in report.items():
    print(k)
    for b in v['bodies']:
        print('  ', b)
