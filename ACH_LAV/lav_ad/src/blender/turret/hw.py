# Этап 3: помощники деталей башни LAV-AD. Координаты замеров (X влево, Y вверх, Z вперёд).
# Тела замкнутые, строятся shapes.py из ACH_Stryker.
import math, re
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import shapes as S


def bolt(bone, name, centre, normal, r=0.009, h=0.006):
    """шестигранная головка на поверхности (20 треугольников, тело замкнуто)."""
    n, c = Vector(normal).normalized(), Vector(centre)
    S.cyl(bone, 'bolt_' + name, tuple(c - n * 0.004), tuple(c + n * h), r, seg=6, exact=True)


def sweep(bone, name, points, r, seg=10):
    """пруток по точкам одним замкнутым телом: кольца в изломах общие (ручки, провода, скобы)."""
    pts = [Vector(p) for p in points]
    dirs = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    tangents = [dirs[0]] + [(a + b).normalized() for a, b in zip(dirs, dirs[1:])] + [dirs[-1]]
    u = tangents[0].orthogonal().normalized()
    rings, prev = [], tangents[0]
    for p, t in zip(pts, tangents):
        u = prev.rotation_difference(t) @ u
        prev = t
        v = t.cross(u)
        rings.append([tuple(p + (u * math.cos(a) + v * math.sin(a)) * r) for a in (2 * math.pi * (i + 0.5) / seg for i in range(seg))])
    return S.loft(bone, name, rings)


def bolts(bone, name, points, normal, **k):
    for i, p in enumerate(points):
        bolt(bone, '%s_%02d' % (name, i), tuple(p), normal, **k)


def bolt_ring(bone, name, centre, normal, radius, count, start=0.0, **k):
    n = Vector(normal).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)
    for i in range(count):
        a = math.radians(start) + 2 * math.pi * i / count
        bolt(bone, '%s_%02d' % (name, i), tuple(Vector(centre) + (u * math.cos(a) + v * math.sin(a)) * radius), n, **k)


def ring(bone, name, centre, axis, ro, ri, h, seg=None):
    """плоское кольцо (шайба с отверстием) толщиной h вдоль оси от centre; seg — явное число граней."""
    seg = seg or S.segs(ro, 12)
    d = Vector(axis).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    loop = lambda s, r: [tuple(Vector(centre) + d * s + (u * math.cos(t) + v * math.sin(t)) * r)
                         for t in (2 * math.pi * (i + 0.5) / seg for i in range(seg))]
    return S.torus(bone, name, [loop(0.0, ro), loop(h, ro), loop(h, ri), loop(0.0, ri)])


def densify(loop, step):
    """замкнутая ломаная с точками не реже step; вершины сохраняются."""
    out = []
    for i, p in enumerate(loop):
        q = loop[(i + 1) % len(loop)]
        n = max(1, int(math.ceil(math.dist(p, q) / step)))
        out += [tuple(a + (b - a) * k / n for a, b in zip(p, q)) for k in range(n)]
    return out


def shrink_loop(loop, t):
    """многоугольник [(a, b)], сдвинутый внутрь на t (наружу при t < 0)."""
    n = len(loop)
    area = sum(loop[i][0] * loop[(i + 1) % n][1] - loop[(i + 1) % n][0] * loop[i][1] for i in range(n))
    s = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        a, b = Vector(loop[i]), Vector(loop[(i + 1) % n])
        d = (b - a).normalized()
        lines.append((a + Vector((-d.y, d.x)) * s * t, d))
    out = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        den = d.x * e.y - d.y * e.x
        if abs(den) < 1e-6:
            out.append((q.x, q.y))
            continue
        k = ((q - p).x * e.y - (q - p).y * e.x) / den
        r = p + d * k
        out.append((r.x, r.y))
    return out


class Surface:
    """плоская или составная поверхность детали: point(a, b, h) — точка на высоте h над ней."""

    def __init__(self, project):
        self.project = project

    def point(self, a, b, h):
        p, n = self.project(a, b)
        return tuple(p + n * h)

    def plate(self, bone, name, loop, h0, h1):
        """плита по контуру на поверхности (грани по контуру, без промежуточных точек внутри)."""
        return S.loft(bone, name, [[self.point(a, b, h0) for a, b in loop], [self.point(a, b, h1) for a, b in loop]])

    def frame(self, bone, name, loop, width, h0, h1, step=0.12):
        """окантовка шириной width по контуру; контур дробится, чтобы лечь на неплоскую поверхность."""
        outer, inner = loop, shrink_loop(loop, width)
        o, i = [], []
        for k in range(len(outer)):
            m = (k + 1) % len(outer)
            n = max(1, int(math.ceil(math.dist(outer[k], outer[m]) / step)))
            for s in range(n):
                t = s / n
                o.append(tuple(a + (b - a) * t for a, b in zip(outer[k], outer[m])))
                i.append(tuple(a + (b - a) * t for a, b in zip(inner[k], inner[m])))
        r = lambda pts, h: [self.point(a, b, h) for a, b in pts]
        return S.torus(bone, name, [r(o, h0), r(o, h1), r(i, h1), r(i, h0)])

    def bolts(self, bone, name, spots, h=0.0, **k):
        for j, (a, b) in enumerate(spots):
            p, n = self.project(a, b)
            bolt(bone, '%s_%02d' % (name, j), tuple(p + n * h), tuple(n), **k)


def ray_surface(obj, origin_of, direction):
    """поверхность готового тела, найденная лучом: origin_of(a, b) -> точка в замерах, direction — куда луч."""
    me = obj.data
    verts = [Vector((v.co.x, v.co.z, -v.co.y)) for v in me.vertices]
    tree = BVHTree.FromPolygons(verts, [list(p.vertices) for p in me.polygons])
    d = Vector(direction).normalized()

    def project(a, b):
        hit, nrm, _, _ = tree.ray_cast(Vector(origin_of(a, b)), d)
        if hit is None:
            raise ValueError('луч мимо %s в точке %.3f, %.3f' % (obj.name, a, b))
        nrm = nrm.normalized()
        if nrm.dot(d) > 0:
            nrm = -nrm
        return hit, nrm
    return Surface(project)


def periscope(bone, name, front, yaw, width=0.15, depth=0.062, height=0.066):
    """низкий смотровой прибор: front — середина нижней передней кромки, yaw от носа влево (градусы)."""
    a = math.radians(yaw)
    f, r = Vector((math.sin(a), 0, math.cos(a))), Vector((math.cos(a), 0, -math.sin(a)))
    P = lambda u, y, d: tuple(Vector(front) + r * u + f * d + Vector((0, y, 0)))

    def prism(tag, profile, u0, u1):
        S.loft(bone, tag, [[P(u0, y, d) for d, y in profile], [P(u1, y, d) for d, y in profile]])
    w = width / 2
    prism(name + '_body', [(-depth, -0.004), (-0.004, -0.004), (-0.004, height * 0.86), (-0.018, height), (-depth * 0.72, height),
                           (-depth, height * 0.55)], -w, w)
    rect = lambda y0, y1: [(-0.008, y0), (0.007, y0), (0.007, y1), (-0.008, y1)]
    prism(name + '_frame_b', rect(0.004, 0.016), -w, w)
    prism(name + '_frame_t', rect(height * 0.70, height * 0.84), -w, w)
    for s, tag in ((-1, 'l'), (1, 'r')):
        prism(name + '_frame_' + tag, rect(0.014, height * 0.72), s * w - 0.007 * (s + 1), s * w + 0.007 * (1 - s))
    prism('glass_' + name, [(-0.007, 0.017), (0.0015, 0.017), (0.0015, height * 0.69), (-0.007, height * 0.69)], -w + 0.013, w - 0.013)
    for s in (-1, 1):
        bolt(bone, '%s_%d' % (name, (s + 1) // 2), P(s * (w - 0.020), height - 0.001, -depth * 0.46), (0, 1, 0), r=0.0065, h=0.0045)


def lug(bone, name, centre, normal, along, r=0.026, th=0.012):
    """проушина: кольцо на ребре, плоскость кольца — along и normal."""
    n, a = Vector(normal).normalized(), Vector(along).normalized()
    side = n.cross(a).normalized()
    c = Vector(centre) + n * r * 0.75
    seg = 14
    loop = lambda rad, s: [tuple(c + a * math.cos(t) * rad + n * math.sin(t) * rad + side * s)
                           for t in (2 * math.pi * i / seg for i in range(seg))]
    return S.torus(bone, name, [loop(r, -th / 2), loop(r, th / 2), loop(r * 0.52, th / 2), loop(r * 0.52, -th / 2)])


def handle(bone, name, a, b, rise, r=0.008, up=(0, 1, 0)):
    """П-образная ручка между точками крепления a и b с гнутыми углами."""
    A, B, u = Vector(a), Vector(b), Vector(up).normalized()
    d = (B - A).normalized() * min(0.022, (B - A).length * 0.25)
    pts = [A - u * 0.004, A + u * (rise - 0.016), A + u * rise + d, B + u * rise - d, B + u * (rise - 0.016), B - u * 0.004]
    sweep(bone, 'handle_' + name, [tuple(p) for p in pts], r)


def chamfer(widths):
    """фаски там, где shapes.finalize их не ставит (вики [M1129]). widths: [(регулярное выражение имени, ширина)]."""
    done = set()
    for bone, name, o in S.PARTS:
        for pattern, w in widths:
            if re.fullmatch(pattern, name):
                m = o.modifiers.new('chamfer', 'BEVEL')
                m.width, m.segments, m.limit_method, m.angle_limit = w, 1, 'ANGLE', math.radians(35)
                m.use_clamp_overlap, m.harden_normals = True, True
                done.add(name)
                break
    return done


def finalize(widths, plain):
    """фаски по списку, затем shapes.finalize для остальных; plain — имена, которым фаска не нужна."""
    mine = chamfer(widths)
    keep = [p for p in S.PARTS if p[1] not in mine and not re.fullmatch(plain, p[1])]
    rest = [p for p in S.PARTS if p not in keep]
    order = list(S.PARTS)
    S.PARTS[:] = keep
    S.finalize()
    S.PARTS[:] = order
    for bone, name, o in rest:
        me = o.data
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(S.SHARP))
        t = o.modifiers.new('tri', 'TRIANGULATE')
        t.min_vertices = 5
