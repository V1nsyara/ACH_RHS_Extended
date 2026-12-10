# Этап 3: общая мелочь для своих узлов M1129 — крепёж, ручки, накатанные барабаны, принудительные фаски.
# Координаты замеров (X влево, Y вверх, Z вперёд). Все тела замкнутые (shapes.py из ACH_Stryker).
import math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'src', 'blender', 'turret'))
import shapes as S

BOLT, HEAD = 0.009, 0.006


def bolt(bone, name, centre, normal, r=BOLT, h=HEAD):
    """головка болта на поверхности; под крупные — шайба."""
    S.bolt(bone, name, centre, normal, r=r, h=h)
    if r >= 0.011:
        n = Vector(normal).normalized()
        S.cyl(bone, 'bolt_washer_' + name, tuple(Vector(centre) - n * 0.003), tuple(Vector(centre) + n * 0.002), r * 1.4, seg=12, exact=True)


def bolt_ring(bone, name, centre, normal, radius, count, start=0.0, r=BOLT, h=HEAD, skip=None):
    """болты по окружности на плоскости с нормалью normal; skip(точка) — пропустить."""
    n = Vector(normal).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)
    for k in range(count):
        a = math.radians(start) + 2 * math.pi * k / count
        p = Vector(centre) + (u * math.cos(a) + v * math.sin(a)) * radius
        if skip and skip(p):
            continue
        bolt(bone, '%s_%02d' % (name, k), tuple(p), n, r, h)


def knurl(bone, name, a, b, r, seg=18):
    """накатанный барабан: гранёный цилиндр (грани видны как накатка) с двумя гладкими буртами."""
    A, B = Vector(a), Vector(b)
    d = (B - A)
    S.cyl(bone, name + '_grip', tuple(A + d * 0.18), tuple(B - d * 0.18), r, seg=seg, exact=True)
    S.cyl(bone, name + '_lip_a', a, tuple(A + d * 0.22), r * 0.86, seg=14)
    S.cyl(bone, name + '_lip_b', tuple(B - d * 0.22), b, r * 0.86, seg=14)


def knob(bone, name, base, direction, length=0.045, r=0.010):
    """ручка штурвала: ось и бочонок на ней."""
    d = Vector(direction).normalized()
    B = Vector(base)
    S.cyl(bone, name + '_pin', tuple(B - d * 0.006), tuple(B + d * length * 0.45), r * 0.45, seg=8)
    S.stack(bone, name + '_grip', tuple(B + d * length * 0.35), d,
            [(0.0, r * 0.75), (length * 0.14, r), (length * 0.52, r * 1.05), (length * 0.65, r * 0.7)], seg=12)


def ball(bone, name, centre, r):
    S.stack(bone, name, tuple(Vector(centre) - Vector((0, r, 0))), (0, 1, 0),
            [(0.0, r * 0.35), (r * 0.35, r * 0.82), (r, r), (r * 1.65, r * 0.82), (r * 2.0, r * 0.35)], seg=12)


def plain(pattern):
    """снять фаску, которую shapes.finalize поставил на тонкие кольца: на глаз её не видно, а треугольников вдвое больше.
    Вызывать после S.finalize()."""
    import re
    n = 0
    for bone, name, o in S.PARTS:
        m = o.modifiers.get('bevel')
        if m and re.search(pattern, name):
            o.modifiers.remove(m)
            o.data.set_sharp_from_angle(angle=math.radians(S.SHARP))
            n += 1
    return n


def drop(bone, pattern):
    """убрать из кости тела с подходящими именами (облегчение копий, видных только изнутри)."""
    import re
    import bpy
    gone = [p for p in S.PARTS if p[0] == bone and re.search(pattern, p[1])]
    for p in gone:
        S.PARTS.remove(p)
        bpy.data.objects.remove(p[2])
    return len(gone)


def chamfer(widths):
    """фаски там, где shapes.finalize их не ставит (тела с многоугольными торцами принимаются за круглые,
    тонкие пластины пропускаются). widths: [(регулярное выражение имени, ширина)]. Вызывать до S.finalize()."""
    import re
    for bone, name, o in S.PARTS:
        for pattern, w in widths:
            if re.fullmatch(pattern, name):
                m = o.modifiers.new('chamfer', 'BEVEL')
                m.width, m.segments, m.limit_method, m.angle_limit = w, 1, 'ANGLE', math.radians(35)
                m.use_clamp_overlap, m.harden_normals = True, True
                break
