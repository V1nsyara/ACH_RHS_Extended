# Этап 6: дальние виды и теневые объёмы своих узлов M1129.
# blender -b --factory-startup -P lods.py -- <папка src/models>
# Пишет src/models/lods: mortar_lod2/3, roof_lod2/3, stowage_lod2 (развёртка того же атласа, из src/models/uv)
# и shadow.obj (замкнутые тела без фасок, с прежним числом граней, утопленные внутрь).
# Решения пользователя: res 2 — простые мины и тубусы без крепежа и рам; res 3 — только круг, ствол и створки.
import json, math, os, re, sys

os.environ['ACH_LOWSEG'] = '1'                 # тени строятся с прежним числом граней; видимые LOD берутся из OBJ
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ('mortar', 'details'):
    sys.path.insert(0, os.path.join(HERE, '..', p))

models = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
OUT = os.path.join(models, 'lods')
os.makedirs(OUT, exist_ok=True)
report = {}

B = lambda p: (p[0], -p[2], p[1])              # замеры -> Blender


def read_obj(path):
    """OBJ с развёрткой -> [(имя, вершины, грани, uv граней)]."""
    v, vt, objs = [], [], []
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('vt '):
            vt.append([float(a) for a in line.split()[1:3]])
        elif line.startswith('o '):
            objs.append((line[2:].strip(), [], []))
        elif line.startswith('f '):
            c = [x.split('/') for x in line.split()[1:]]
            objs[-1][1].append([int(x[0]) - 1 for x in c])
            objs[-1][2].append([vt[int(x[1]) - 1] for x in c])
    res = []
    for name, faces, uvs in objs:
        used = sorted({i for f in faces for i in f})
        at = {i: k for k, i in enumerate(used)}
        res.append((name, [v[i] for i in used], [[at[i] for i in f] for f in faces], uvs))
    return res


def mesh(name, verts, faces, uvs):
    me = bpy.data.meshes.new(name)
    me.from_pydata([B(p) for p in verts], [], faces)
    layer = me.uv_layers.new()
    k = 0
    for f in uvs:
        for t in f:
            layer.data[k].uv = t
            k += 1
    return me


def size(me):
    lo = [min(v.co[k] for v in me.vertices) for k in range(3)]
    hi = [max(v.co[k] for v in me.vertices) for k in range(3)]
    return [hi[k] - lo[k] for k in range(3)]


def simplify(me, weld, ratio=None):
    """сварка по расстоянию схлопывает фаски (развёртка по углам сохраняется), круглое — прореживание."""
    bm = bmesh.new()
    bm.from_mesh(me)
    # не шире половины самой тонкой стороны: иначе пластина схлопывается в две совпадающие грани
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=min(weld, 0.45 * max(min(size(me)), 1e-3)))
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me)
    bm.free()
    if ratio and len(me.polygons) > 40:
        o = bpy.data.objects.new('tmp', me)
        bpy.context.scene.collection.objects.link(o)
        m = o.modifiers.new('dec', 'DECIMATE')
        m.ratio = ratio
        m.use_collapse_triangulate = True
        res = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        me = res
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(40))
    return me


def export(path, objs, uv=True):
    """OBJ в координатах замеров; объект «кость|имя»."""
    out, bv, bt, bn, tris = ['# ACH_Stryker M1129: этап 6 (blender/lods/lods.py)'], 0, 0, 0, 0
    bones = {}
    for name, me in objs:
        out.append('o ' + name)
        for v in me.vertices:
            out.append('v %.5f %.5f %.5f' % (v.co.x, v.co.z, -v.co.y))
        layer = me.uv_layers.active.data if uv else None
        normals, index, faces, uvs = [], {}, [], []
        for p in me.polygons:
            corners = []
            for li in p.loop_indices:
                n = me.corner_normals[li].vector
                key = (round(n.x, 4), round(n.z, 4), round(-n.y, 4))
                if key not in index:
                    index[key] = len(normals)
                    normals.append(key)
                if uv:
                    uvs.append((layer[li].uv.x, layer[li].uv.y))
                    corners.append('%d/%d/%d' % (bv + me.loops[li].vertex_index + 1, bt + len(uvs), bn + index[key] + 1))
                else:
                    corners.append('%d//%d' % (bv + me.loops[li].vertex_index + 1, bn + index[key] + 1))
            faces.append('f ' + ' '.join(corners))
            t = len(p.loop_indices) - 2
            tris += t
            bone = name.split('|')[0]
            bones[bone] = bones.get(bone, 0) + t
        out.extend('vt %.6f %.6f' % t for t in uvs)
        out.extend('vn %.4f %.4f %.4f' % n for n in normals)
        out.extend(faces)
        bv += len(me.vertices)
        bt += len(uvs)
        bn += len(normals)
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    return {'parts': len(objs), 'triangles': tris, 'bones': bones}


# ================= дальние виды =================
FINE = r'bolt_|wire|knob|_nut|screw|thread|groove|tread|_lock|_pin|handle|spoke|washer|button|vial|lamp|plug|clamp'


def rule_mortar(level, bone, part, dims):
    if bone == 'stowed':                       # под закрытыми створками издалека не видна
        return None
    if level == 2:
        if re.search(FINE, part) and not re.search(r'wheel_\w+$', part):
            return None
        if max(dims) < 0.075:
            return None
        return (0.012, 0.6)
    keep = {'mortar_base': r'^pedestal$', 'otocvez': r'^(disc|cheek_[lr])$', 'otochlaven': r'^(breech|cradle_sleeve)$',
            'recoil': r'^(barrel_tube|barrel_collar|muzzle_bell)$', 'hatch_l': r'^panel_l$', 'hatch_r': r'^panel_r$'}
    if bone in keep and re.search(keep[bone], part):
        return (0.020, 0.4)
    return None


def rule_roof(level, bone, part, dims):
    if bone == 'smoke':
        if level == 2 and re.search(r'^(mortar_tube|launcher_breech|launcher_base)_', part):
            return (0.008, 0.6)
        if level == 3 and part.startswith('mortar_tube_'):
            return (0.012, 0.35)
        return None
    if level == 2:
        if re.search(FINE, part) or max(dims) < 0.075:
            return None
        return (0.010, 0.6)
    if re.search(r'^(mount_arm|swing_box|front_sleeve|ammo_box)$', part):
        return (0.020, 0.4)
    return None


def rule_stowage(level, bone, part, dims):
    if level == 3:                             # res 3 — без боеукладки
        return None
    if re.search(r'^round_[cs]\d+_(body|fuze|boom)$', part):
        return (0.006, 0.35)
    if re.search(r'^ammo_(tube|cap)_', part):
        return (0.006, 0.4)
    if part.startswith('corner_base'):
        return (0.006, None)
    return None


for src, rule, levels in (('mortar', rule_mortar, (2, 3)), ('roof', rule_roof, (2, 3)), ('stowage', rule_stowage, (2,))):
    data = read_obj(os.path.join(models, 'uv', src + '.obj'))
    for level in levels:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        objs = []
        for name, verts, faces, uvs in data:
            bone, part = name.split('|')
            me = mesh(name, verts, faces, uvs)
            r = rule(level, bone, part, size(me))
            if r is None:
                continue
            me = simplify(me, *r)
            if len(me.polygons) >= 4:
                objs.append((name, me))
        report['%s_lod%d' % (src, level)] = export(os.path.join(OUT, '%s_lod%d.obj' % (src, level)), objs)

# ================= тени =================
import hw
import mortar
import roof
import stowage
S = hw.S

SHADOW_SKIP = r'bolt_|glass|wire|strip|knob|handle|_nut|thread|groove|screw|tread|washer|spoke|_lock|wheel_|_band'


def stow_shadow():
    """боеукладка тенью — несколько брусьев вместо 34 мин и тубусов."""
    for side in (1, -1):
        t = 'l' if side > 0 else 'r'
        X = lambda a, b: tuple(sorted((side * a, side * b)))
        cx = (min(stowage.CORNER_X) - 0.055, max(stowage.CORNER_X) + 0.055)
        cz = (min(stowage.CORNER_Z) - 0.055, max(stowage.CORNER_Z) + 0.055)
        S.box('stow', 'sh_corner_' + t, X(*cx), (stowage.FLOOR + 0.02, stowage.FLOOR + 0.57), cz)
        z = (stowage.TUBE_Z[0] + 0.01, stowage.TUBE_Z[1] - 0.01)
        S.box('stow', 'sh_rack_low_' + t, X(0.820, 1.250), (stowage.SHELF + 0.016, stowage.SHELF + 0.300), z)
        S.box('stow', 'sh_rack_top_' + t, X(0.820, 1.100), (stowage.SHELF + 0.304, stowage.SHELF + 0.448), z)


def want_shadow(src, bone, part, dims):
    d = sorted(dims)
    if re.search(SHADOW_SKIP, part):
        return False
    if src == 'mortar':
        if bone in ('stowed', 'hinge_base'):
            return False
        if part in ('panel_l', 'panel_r'):
            return True
        if bone.startswith('hatch'):
            return False
        return d[2] >= 0.12 and d[1] >= 0.05
    if src == 'roof':
        if bone == 'smoke':
            return part.startswith('mortar_tube_')
        if bone == 'mg_rail':
            return part == 'ring_rail'
        if bone == 'mg_gun':
            return part == 'ammo_box'
        return d[2] >= 0.09 and d[1] >= 0.04
    return part.startswith('sh_')


shadow, skipped, counts = [], [], {}
kept_bm = []


def closed(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    ok = all(e.is_manifold for e in bm.edges) and all(f.calc_area() > 1e-8 for f in bm.faces)
    bm.free()
    return ok


def thin(part, rows, aim=72):
    """тело вращения с мелким шагом прорежается, пока остаётся замкнутым."""
    if len(rows[1]) <= aim + 16:
        return rows
    me = bpy.data.meshes.new('thin')
    me.from_pydata(rows[0], [], rows[1])
    o = bpy.data.objects.new('thin', me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('dec', 'DECIMATE')
    m.ratio = max(aim / len(rows[1]), 0.2)
    m.use_collapse_triangulate = True
    res = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    if not closed(res):
        return rows
    return ([tuple(v.co) for v in res.vertices], [list(p.vertices) for p in res.polygons])


def collect(src):
    for bone, part, o in S.PARTS:
        for m in list(o.modifiers):
            if m.type == 'BEVEL':
                o.modifiers.remove(m)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        # размеры в мировых осях
        me.transform(o.matrix_world)
        dims = size(me)
        if not want_shadow(src, bone, part, dims):
            continue
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        inset = min(0.006, 0.18 * min(dims))   # внутрь видимой поверхности
        bm.normal_update()
        moves = [(v, v.normal.copy() * min(v.calc_shell_factor() if v.link_faces else 1.0, 1.8)) for v in bm.verts]
        for v, dv in moves:
            v.co -= dv * inset
        if any(not e.is_manifold for e in bm.edges) or any(f.calc_area() < 1e-8 for f in bm.faces):
            skipped.append(bone + '|' + part)
            bm.free()
            continue
        bm.verts.index_update()
        rows = ([tuple(v.co) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        rows = thin(part, rows)
        shadow.append((bone + '|' + part, rows))
        counts[src] = counts.get(src, 0) + len(shadow[-1][1][1])


for src, mod in (('mortar', mortar), ('roof', roof), ('stowage', stowage)):
    if mod is mortar:
        mortar.build()
    else:
        S.reset()
        if mod is stowage:
            stow_shadow()
        else:
            mod.build()
            hw.chamfer(mod.CHAMFERS)
        S.finalize()
    collect(src)

bpy.ops.wm.read_factory_settings(use_empty=True)
objs = []
for name, (verts, faces) in shadow:
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.shade_flat()
    objs.append((name, me))
report['shadow'] = dict(export(os.path.join(OUT, 'shadow.obj'), objs, uv=False), skipped=skipped, by_source=counts)
json.dump(report, open(os.path.join(OUT, 'lods.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('lods', json.dumps(report, ensure_ascii=False))
