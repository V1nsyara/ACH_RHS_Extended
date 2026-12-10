# Построитель своей геометрии башни: замкнутые тела в координатах замеров
# (X влево, Y вверх от земли, Z вперёд, метры). Каждое тело принадлежит кости.
import math, os, re
import bpy, bmesh
from mathutils import Matrix, Vector

PARTS = []          # (кость, имя, объект)

# Число граней круглых тел (2026-12-04, жалоба на гранёность): не меньше заданного радиусом. При пороге острых рёбер
# SHARP = 40° тело с 10 и более гранями затенено гладко, а силуэт зависит только от числа граней.
# ACH_LOWSEG=1 — прежнее число граней: только для сборки теневых объёмов (lods.py), в видимое не идёт.
LOW = os.environ.get('ACH_LOWSEG') == '1'
ROUND = ((0.012, 10), (0.030, 12), (0.050, 20), (0.080, 28), (0.130, 36), (0.300, 48), (0.500, 56))   # (радиус до, граней)


def segs(r, seg):
    if LOW:
        return seg
    return max(seg, next((n for lim, n in ROUND if r <= lim), 72))


def hi(low, high):
    """явное число граней: high в видимой модели, low в тени."""
    return low if LOW else high


def fillet(outline, size=0.045, steps=4, only=None):
    """скруглить углы многоугольника [(x, z)]: вместо вершины — дуга (кривая Безье), касательные длиной size
    (не больше 45 % соседней стороны). only — номера скругляемых вершин."""
    out, n = [], len(outline)
    for i, p in enumerate(outline):
        if only is not None and i not in only:
            out.append(tuple(p))
            continue
        p = Vector(p)
        a, b = Vector(outline[i - 1]) - p, Vector(outline[(i + 1) % n]) - p
        ta, tb = p + a.normalized() * min(size, 0.45 * a.length), p + b.normalized() * min(size, 0.45 * b.length)
        for k in range(steps + 1):
            t = k / steps
            q = ta * (1 - t) ** 2 + p * (2 * t * (1 - t)) + tb * t ** 2
            out.append((q.x, q.y))
    return out


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PARTS.clear()


def B(p):
    """точка (x, y, z) -> Blender."""
    return Vector((p[0], -p[2], p[1]))


def solid(bone, name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([B(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # recalc может вывернуть тело целиком: объём должен быть положительным
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('%s|%s' % (bone, name), me)
    bpy.context.scene.collection.objects.link(o)
    PARTS.append((bone, name, o))
    return o


def loft(bone, name, rings):
    """кольца с равным числом точек, соединённые по порядку; торцы закрыты."""
    n = len(rings[0])
    assert all(len(r) == n for r in rings), name
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i])
    faces.append(list(range(n))[::-1])
    faces.append(list(range((len(rings) - 1) * n, len(rings) * n)))
    return solid(bone, name, verts, faces)


def side(bone, name, profile, x0, x1):
    """боковой профиль [(z, y)], выдавленный по X от x0 до x1."""
    return loft(bone, name, [[(x0, y, z) for z, y in profile], [(x1, y, z) for z, y in profile]])


def plan(bone, name, outline, y0, y1):
    """вид сверху [(x, z)], выдавленный по высоте."""
    return loft(bone, name, [[(x, y0, z) for x, z in outline], [(x, y1, z) for x, z in outline]])


def section(bone, name, profile, z0, z1):
    """поперечное сечение [(x, y)], выдавленное вдоль Z."""
    return loft(bone, name, [[(x, y, z0) for x, y in profile], [(x, y, z1) for x, y in profile]])


def torus(bone, name, rings):
    """замкнутое кольцо: каждое кольцо точек соединено со следующим, последнее — с первым (обечайки, окантовки)."""
    n = len(rings[0])
    assert all(len(r) == n for r in rings), name
    verts = [p for r in rings for p in r]
    faces = []
    for k in range(len(rings)):
        m = (k + 1) % len(rings)
        for i in range(n):
            j = (i + 1) % n
            faces.append([k * n + i, k * n + j, m * n + j, m * n + i])
    return solid(bone, name, verts, faces)


def cut(names, outline, y0=1.60, y1=2.40):
    """вырезать из тел вертикальную призму с контуром [(x, z)]."""
    tool = plan('tool', 'cutter', outline, y0, y1)
    for bone, name, o in PARTS:
        if name in names:
            mod = o.modifiers.new('cut', 'BOOLEAN')
            mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', tool
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            o.modifiers.remove(mod)
            o.data = me
    PARTS.pop()
    bpy.data.objects.remove(tool)


def box(bone, name, x, y, z):
    """параллелепипед по диапазонам."""
    return side(bone, name, [(z[0], y[0]), (z[1], y[0]), (z[1], y[1]), (z[0], y[1])], x[0], x[1])


def rbox(bone, name, centre, size, yaw=0.0, pitch=0.0):
    """параллелепипед size=(по X, по Y, по Z), повёрнутый: yaw вокруг вертикали (+ — нос влево), pitch (+ — нос вверх)."""
    m = Matrix.Rotation(math.radians(yaw), 3, 'Y') @ Matrix.Rotation(math.radians(-pitch), 3, 'X')
    pts = []
    for dx in (-0.5, 0.5):
        for dy in (-0.5, 0.5):
            for dz in (-0.5, 0.5):
                p = m @ Vector((dx * size[0], dy * size[1], dz * size[2]))
                pts.append(tuple(Vector(centre) + p))
    faces = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    return solid(bone, name, pts, faces)


def _frame(a, b):
    d = (Vector(b) - Vector(a)).normalized()
    u = d.orthogonal().normalized()
    return d, u, d.cross(u)


def cyl(bone, name, a, b, r0, r1=None, seg=16, phase=0.5, exact=False):
    """цилиндр или усечённый конус от точки a к точке b; exact — гранёная деталь, число граней как задано."""
    r1 = r0 if r1 is None else r1
    if not exact:
        seg = segs(max(r0, r1), seg)
    _, u, v = _frame(a, b)
    ring = lambda c, r: [tuple(Vector(c) + (u * math.cos(t) + v * math.sin(t)) * r)
                         for t in (2 * math.pi * (i + phase) / seg for i in range(seg))]
    return loft(bone, name, [ring(a, r0), ring(b, r1)])


def stack(bone, name, a, axis, steps, seg=20, exact=False):
    """тело вращения вдоль оси: steps = [(расстояние от a, радиус)]."""
    if not exact:
        seg = segs(max(r for _, r in steps), seg)
    d = Vector(axis).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    rings = []
    for s, r in steps:
        c = Vector(a) + d * s
        rings.append([tuple(c + (u * math.cos(t) + v * math.sin(t)) * r)
                      for t in (2 * math.pi * (i + 0.5) / seg for i in range(seg))])
    return loft(bone, name, rings)


def tube(bone, name, a, b, ro, ri, depth, seg=12):
    """труба, открытая со стороны b на глубину depth (стволы мортирок, дульный срез)."""
    seg = segs(ro, seg)
    d = (Vector(b) - Vector(a)).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    ring = lambda c, r: [tuple(c + (u * math.cos(t) + v * math.sin(t)) * r)
                         for t in (2 * math.pi * (i + 0.5) / seg for i in range(seg))]
    A, E = Vector(a), Vector(b)
    return loft(bone, name, [ring(A, ro), ring(E, ro), ring(E, ri), ring(E - d * depth, ri)])


def bar(bone, name, points, r, seg=8):
    """пруток по точкам (поручни, скобы): отдельный цилиндр на каждый отрезок."""
    for k in range(len(points) - 1):
        a, b = Vector(points[k]), Vector(points[k + 1])
        d = (b - a).normalized() * r * 0.6
        cyl(bone, '%s_%d' % (name, k), tuple(a - d), tuple(b + d), r, seg=seg)


def bolt(bone, name, centre, normal, r=0.028, h=0.008):
    """восьмигранная шляпка на поверхности."""
    n = Vector(normal).normalized()
    c = Vector(centre)
    return cyl(bone, 'bolt_' + name, tuple(c - n * 0.004), tuple(c + n * h), r, seg=8, exact=True)


def strip(bone, name, centre, yaw, length=0.22, height=0.034, width=0.045, th=0.007):
    """изогнутая плоская скоба на крыше: yaw 0 — вдоль машины."""
    a = math.radians(yaw)
    along, across = Vector((math.sin(a), 0, math.cos(a))), Vector((math.cos(a), 0, -math.sin(a)))
    path = ((-0.5, 0.0), (-0.30, 0.0), (-0.13, 0.92), (0.0, 1.0), (0.14, 0.90), (0.31, 0.0), (0.5, 0.0))
    rings = []
    for w, h in path:
        c = Vector(centre) + along * (w * length) + Vector((0, h * height - 0.002, 0))
        rings.append([tuple(c + across * (u * width) + Vector((0, v * th, 0))) for u, v in ((-0.5, 0), (0.5, 0), (0.5, 1), (-0.5, 1))])
    return loft(bone, 'strip_' + name, rings)


def periscope(bone, name, centre, yaw, around, y0, y1, length=0.198):
    """смотровой прибор: клиновидный корпус, рамка и стекло наружу (от точки around = (x, z))."""
    a = math.radians(yaw)
    ex, ez = Vector((math.cos(a), 0, -math.sin(a))), Vector((math.sin(a), 0, math.cos(a)))
    c = Vector((centre[0], 0, centre[1]))
    if ex.dot(c - Vector((around[0], 0, around[1]))) < 0:
        ex = -ex
    P = lambda u, y, w: tuple(c + ex * u + ez * w + Vector((0, y, 0)))

    def prism(tag, profile, w0, w1):
        loft(bone, tag, [[P(u, y, w0) for u, y in profile], [P(u, y, w1) for u, y in profile]])
    h = length / 2
    prism(name, [(-0.046, y0), (0.022, y0), (0.022, y1), (-0.016, y1)], -h, h)
    rect = lambda u0, u1, a_, b_: [(u0, a_), (u1, a_), (u1, b_), (u0, b_)]
    prism(name + '_frame_b', rect(0.020, 0.033, y0, y0 + 0.019), -h, h)
    prism(name + '_frame_t', rect(0.020, 0.033, y1 - 0.017, y1 + 0.001), -h, h)
    prism(name + '_frame_l', rect(0.020, 0.0325, y0 + 0.017, y1 - 0.015), -h, -h + 0.017)
    prism(name + '_frame_r', rect(0.020, 0.0325, y0 + 0.017, y1 - 0.015), h - 0.017, h)
    prism('glass_' + name, rect(0.021, 0.0245, y0 + 0.016, y1 - 0.014), -h + 0.014, h - 0.014)


# имена, у которых фаска не нужна: тонкое, круглое или уже мелкое
NO_BEVEL = re.compile(r'bolt_|strip_|glass_|_frame_|rail|bar|handle|strut|wire|tube|lens|smoke_|vent|_arm_|link', re.I)
BEVEL, SHARP = 0.006, 40.0


def finalize():
    """фаски, сглаживание по углу и разбиение многоугольников — модификаторами."""
    for bone, name, o in PARTS:
        me = o.data
        dims = o.dimensions
        me.shade_smooth()
        round_ = any(len(p.vertices) >= 8 for p in me.polygons) and sum(len(p.vertices) == 4 for p in me.polygons) >= 7
        if not NO_BEVEL.search(name) and min(dims) >= 0.028 and not round_:
            m = o.modifiers.new('bevel', 'BEVEL')
            m.width, m.segments, m.limit_method, m.angle_limit = BEVEL, 1, 'ANGLE', math.radians(35)
            m.use_clamp_overlap, m.harden_normals = True, True
        else:
            me.set_sharp_from_angle(angle=math.radians(SHARP))
        t = o.modifiers.new('tri', 'TRIANGULATE')
        t.min_vertices = 5


def evaluated(o):
    dg = bpy.context.evaluated_depsgraph_get()
    return o.evaluated_get(dg).to_mesh()


def export_obj(path):
    """OBJ в координатах замеров; объект = «кость|имя»; грани треугольники и четырёхугольники, нормали по углам."""
    out, bv, bn = ['# ACH_Stryker: своя башня (blender/turret/turret.py)'], 0, 0
    for bone, name, o in PARTS:
        me = evaluated(o)
        out.append('o %s|%s' % (bone, name))
        for v in me.vertices:
            out.append('v %.5f %.5f %.5f' % (v.co.x, v.co.z, -v.co.y))
        normals, index = [], {}
        cn = me.corner_normals
        faces = []
        for p in me.polygons:
            corners = []
            for li in p.loop_indices:
                n = cn[li].vector
                key = (round(n.x, 4), round(n.z, 4), round(-n.y, 4))
                if key not in index:
                    index[key] = len(normals)
                    normals.append(key)
                corners.append('%d//%d' % (bv + me.loops[li].vertex_index + 1, bn + index[key] + 1))
            faces.append('f ' + ' '.join(corners))
        out.extend('vn %.4f %.4f %.4f' % n for n in normals)
        out.extend(faces)
        bv += len(me.vertices)
        bn += len(normals)
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')


def stats():
    bad, tris, bones = [], 0, {}
    for bone, name, o in PARTS:
        bm = bmesh.new()
        bm.from_mesh(evaluated(o))
        if any(not e.is_manifold for e in bm.edges):
            bad.append(name)
        t = sum(len(f.verts) - 2 for f in bm.faces)
        tris += t
        bones[bone] = bones.get(bone, 0) + t
        bm.free()
    return {'parts': len(PARTS), 'triangles': tris, 'bones': bones, 'open': bad}
