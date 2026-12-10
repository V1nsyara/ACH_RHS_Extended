# Этап 6: упрощённая башня для res 2 / 3 и сетка для теней.
# blender -b --factory-startup -P lods.py -- <папка models/turret>
# Берёт turret_uv.blend (с развёрткой) и turret.blend (с модификаторами); пишет turret_lod2.obj, turret_lod3.obj
# (развёртка того же атласа) и turret_shadow.obj (замкнутые тела без фасок, утопленные внутрь).
import json, math, os, shutil, subprocess, sys, tempfile
import bpy, bmesh
from mathutils import Vector

folder = sys.argv[sys.argv.index('--') + 1]
report = {}


def export(path, objs, uv=True):
    """OBJ в координатах замеров; объект «кость|имя»; треугольники и четырёхугольники."""
    out, bv, bt, bn, tris = ['# ACH_Stryker: башня этапа 6 (blender/turret/lods.py)'], 0, 0, 0, 0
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
            tris += len(p.loop_indices) - 2
        out.extend('vt %.6f %.6f' % t for t in uvs)
        out.extend('vn %.4f %.4f %.4f' % n for n in normals)
        out.extend(faces)
        bv += len(me.vertices)
        bt += len(uvs)
        bn += len(normals)
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    return {'parts': len(objs), 'triangles': tris}


def size(me):
    lo = [min(v.co[k] for v in me.vertices) for k in range(3)]
    hi = [max(v.co[k] for v in me.vertices) for k in range(3)]
    return [hi[k] - lo[k] for k in range(3)]


def simplify(me, weld, ratio=None):
    """сварка по расстоянию схлопывает фаски в острые рёбра (развёртка по углам сохраняется), круглое — прореживание."""
    bm = bmesh.new()
    bm.from_mesh(me)
    # не шире половины самой тонкой стороны: иначе пластина схлопывается в две совпадающие грани (тёмные пятна)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=min(weld, 0.45 * max(min(size(me)), 1e-3)))
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    out = me.copy()
    bm.to_mesh(out)
    bm.free()
    out.shade_smooth()
    out.set_sharp_from_angle(angle=math.radians(38))
    if ratio and len(out.polygons) > 60:
        o = bpy.data.objects.new('tmp', out)
        bpy.context.scene.collection.objects.link(o)
        m = o.modifiers.new('dec', 'DECIMATE')
        m.ratio = ratio
        m.use_collapse_triangulate = True
        res = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        res.shade_smooth()
        res.set_sharp_from_angle(angle=math.radians(38))
        return res
    return out


# ---------- видимые LOD'ы ----------
SMALL = ('bolt_', 'handle_', 'wire_', 'rail_gunner', 'strip_')
for tag, least, weld, ratio, drop in (('lod2', 0.075, 0.012, None, ('bolt_', 'wire_')), ('lod3', 0.18, 0.020, 0.55, SMALL + ('tube_',))):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(folder, 'turret_uv.blend'))
    objs = []
    for o in [o for o in bpy.context.scene.collection.objects if o.type == 'MESH']:
        part = o.name.split('|')[1]
        barrel = o.name.startswith('recoil|')
        if not barrel and (max(size(o.data)) < least or part.startswith(drop) or (tag == 'lod3' and part.startswith('glass'))):
            continue
        me = simplify(o.data, weld if not barrel else weld * 0.5, ratio)
        if len(me.polygons) >= 4:
            objs.append((o.name, me))
    report[tag] = export(os.path.join(folder, 'turret_%s.obj' % tag), objs)

# ---------- тени ----------
# тень строится по прежнему числу граней (turret.py с ACH_LOWSEG=1 во временную папку): объём остаётся дешёвым
# и лежит внутри более круглой видимой поверхности
low = tempfile.mkdtemp(prefix='ach_lowseg_')
subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '1', '-P', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'turret.py'), '--', low],
               check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, ACH_LOWSEG='1'))
bpy.ops.wm.open_mainfile(filepath=os.path.join(low, 'turret.blend'))
objs, bad = [], []
for o in [o for o in bpy.context.scene.collection.objects if o.type == 'MESH']:
    part = o.name.split('|')[1]
    barrel = o.name.startswith('recoil|')
    for m in list(o.modifiers):
        if m.type == 'BEVEL':
            o.modifiers.remove(m)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    dims = size(me)
    big = sorted(dims)[1]                       # тонкие прутки и мелочь тень не дают
    if part.startswith(('glass', 'bolt_', 'handle_', 'wire_', 'strip_', 'periscope')) or (not barrel and (max(dims) < 0.12 or big < 0.05)):
        continue
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    # утопить на 6 мм внутрь, чтобы объём не лежал на видимой поверхности (тонкие пластины — не трогать)
    inset = 0.006 if min(dims) > 0.045 else 0.0
    if inset:
        bm.normal_update()
        moves = [(v, v.normal.copy() * (v.calc_shell_factor() if v.link_faces else 1.0)) for v in bm.verts]
        for v, d in moves:
            v.co -= d * inset
    if any(not e.is_manifold for e in bm.edges) or any(f.calc_area() < 1e-8 for f in bm.faces):
        bad.append(part)
        bm.free()
        continue
    bm.to_mesh(me)
    bm.free()
    me.shade_flat()
    objs.append((o.name, me))
shutil.rmtree(low, ignore_errors=True)
report['shadow'] = dict(export(os.path.join(folder, 'turret_shadow.obj'), objs, uv=False), skipped=bad)
print('lods', json.dumps(report, ensure_ascii=False))
