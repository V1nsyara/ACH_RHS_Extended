# Этап 3 «Спрут-СДМ»: детали. Запускает формы этапа 2 (new_parts.py), заменяет заготовки (рамки кронштейнов с
# окнами, люлька под ПКТ RHS, головка панорамы) и добавляет крепёж, шарниры решёток, оптику, рукав ленты и мелочь.
# Своя геометрия по размерам образца (замеры — ref_outline.js, ref_bars.js); вершины образца не используются.
# Сам ПКТ и лента — геометрия RHS (src/tools/gun.js), здесь только их люлька и рукав.
# blender -b --factory-startup -P details.py -- <donor.obj> <tubes.json> <выход.obj> <выход.json> <gun.json>
import json, math, os, re, runpy, sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
GUN = json.load(open(sys.argv[sys.argv.index('--') + 1:][4], encoding='utf-8'))


def add(g):
    S, ground, bar, mx, flat = g['S'], g['ground'], g['bar'], g['mx'], g['flat']
    TURRET, MANTLET, HULL, PIVOTS = g['TURRET'], g['MANTLET'], g['HULL'], g['PIVOTS']

    # ---------- общие построители ----------
    def drop(pattern):
        """убрать заготовки этапа 2."""
        rx, gone = re.compile(pattern), 0
        for item in list(S.PARTS):
            if rx.search(item[1]):
                S.PARTS.remove(item)
                bpy.data.objects.remove(item[2])
                gone += 1
        assert gone, 'нет заготовки ' + pattern
        return gone

    def holed(bone, name, loops, normal, thick):
        """плоская пластина: loops = [внешний контур, окна...] — точки средней плоскости; толщина вдоль normal."""
        n = Vector(normal).normalized()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        flatloops = [[Vector((Vector(p).dot(u), Vector(p).dot(v), 0.0)) for p in loop] for loop in loops]
        tris = tessellate_polygon(flatloops)
        pts = [Vector(p) for loop in loops for p in loop]
        count = len(pts)
        verts = [tuple(p + n * thick / 2) for p in pts] + [tuple(p - n * thick / 2) for p in pts]
        faces = [list(t) for t in tris] + [[i + count for i in t][::-1] for t in tris]
        base = 0
        for loop in loops:
            k = len(loop)
            for i in range(k):
                a, b = base + i, base + (i + 1) % k
                faces.append([a, b, b + count, a + count])
            base += k
        return S.solid(bone, name, verts, faces)

    def frame(bone, name, origin, uaxis, outer, window, thick=0.018):
        """рамка кронштейна с окном: контуры в (u, v) мм; u — вдоль uaxis, v — вверх."""
        o, ua = Vector(origin), Vector(uaxis).normalized()
        at = lambda q: tuple(o + ua * (q[0] / 1000.0) + Vector((0, q[1] / 1000.0, 0)))
        return holed(bone, name, [[at(q) for q in outer], [at(q) for q in window]], tuple(ua.cross(Vector((0, 1, 0)))), thick)

    def hexbolt(bone, name, centre, normal, r=0.012, h=0.008):
        """шестигранная головка болта на поверхности."""
        n, c = Vector(normal).normalized(), Vector(centre)
        return S.cyl(bone, 'bolt_' + name, tuple(c - n * 0.003), tuple(c + n * h), r, seg=6, exact=True)

    def tree_of(pattern):
        """BVH своих тел по имени (в координатах замеров)."""
        rx, verts, polys = re.compile(pattern), [], []
        for bone, name, o in S.PARTS:
            if rx.search(name):
                base = len(verts)
                verts.extend(Vector((v.co.x, v.co.z, -v.co.y)) for v in o.data.vertices)
                polys.extend([base + i for i in p.vertices] for p in o.data.polygons)
        assert polys, pattern
        return BVHTree.FromPolygons(verts, polys, epsilon=0.0)

    def on(tree, p, normal, reach=0.10):
        """точка поверхности под p (луч против normal) или None."""
        n = Vector(normal).normalized()
        return tree.ray_cast(Vector(p) + n * reach, -n, reach * 2.5)[0]

    def ring_bolts(bone, name, centre, axis, radius, count, r=0.007, h=0.006, phase=0.5):
        a = Vector(axis).normalized()
        u = a.orthogonal().normalized()
        v = a.cross(u)
        for i in range(count):
            t = 2 * math.pi * (i + phase) / count
            hexbolt(bone, '%s_%d' % (name, i), tuple(Vector(centre) + (u * math.cos(t) + v * math.sin(t)) * radius), tuple(a), r, h)

    def wire(bone, name, points, r=0.005, seg=6):
        """кабель или прутковая скоба по точкам."""
        for k in range(len(points) - 1):
            a, b = Vector(points[k]), Vector(points[k + 1])
            d = (b - a).normalized() * r * 0.7
            S.cyl(bone, 'wire_%s_%d' % (name, k), tuple(a - d), tuple(b + d), r, seg=seg, exact=True)

    # ================= модуль: люлька под ПКТ RHS, рукав ленты, короб, оптика =================
    G = 'ach_mod_gun'
    drop(r'^mod_receiver|^mod_barrel_|^mod_grip_arm_|^mod_trunnion$|^mod_ammo_arm_link$')
    # люлька: левая щека сплошная (под рукавом — вырез), правая из двух частей, снизу поддоны и скоба под рукавом
    S.side(G, 'mod_cradle_cheek_l', [(-1.505, 2.862), (-1.505, 2.915), (-0.930, 2.915), (-0.930, 2.870), (-0.950, 2.862), (-1.100, 2.862),
                                     (-1.100, 2.889), (-1.240, 2.889), (-1.240, 2.862)], 0.428, 0.438)
    S.side(G, 'mod_cradle_cheek_r_rear', [(-1.505, 2.862), (-1.505, 2.910), (-1.235, 2.905), (-1.235, 2.862)], 0.374, 0.384)
    S.side(G, 'mod_cradle_cheek_r_front', [(-1.105, 2.862), (-1.105, 2.905), (-0.930, 2.902), (-0.950, 2.862)], 0.374, 0.384)
    S.box(G, 'mod_cradle_tray_rear', (0.374, 0.438), (2.851, 2.864), (-1.505, -1.236))
    S.box(G, 'mod_cradle_tray_front', (0.374, 0.438), (2.851, 2.864), (-1.104, -0.950))
    S.box(G, 'mod_cradle_strap_link', (0.384, 0.428), (2.820, 2.832), (-1.252, -1.088))
    for n, z in enumerate((-1.246, -1.094)):
        S.box(G, 'mod_cradle_strap_post_%d' % n, (0.384, 0.428), (2.826, 2.856), (z - 0.006, z + 0.006))
    S.box(G, 'mod_cradle_saddle_mount', (0.366, 0.446), (2.866, 2.897), (-0.948, -0.922))
    S.box(G, 'mod_cradle_backplate', (0.366, 0.446), (2.851, 2.897), (-1.522, -1.504))
    for s, x in enumerate((0.336, 0.478)):
        S.box(G, 'mod_grip_arm_%d' % s, (min(x, 0.406) - 0.004, max(x, 0.406) + 0.004), (2.882, 2.894), (-1.563, -1.520))
        S.cyl(G, 'mod_grip_handle_cap_%d' % s, (x, 2.988, -1.558), (x, 3.000, -1.558), 0.013, seg=8, exact=True)
    S.cyl(G, 'mod_grip_bar', (0.336, 2.936, -1.558), (0.478, 2.936, -1.558), 0.0075, seg=8)
    # короб на двух лапах от левой щеки: обе позади цапфы, дальше радиуса стойки вилки
    for n, z in enumerate((-1.325, -1.262)):
        S.box(G, 'mod_ammo_arm_%d' % n, (0.436, 0.540), (2.893, 2.912), (z - 0.011, z + 0.011))
    # опоры цапф. Стойка этапа 2 стояла прямо на пути рукава и короба при возвышении, а до оси цапф не доставала.
    # Новая левая стойка идёт спереди от рукава (z не ближе -1,054), назад к цапфе — только выше неё
    drop(r'^mod_yoke_arm$')
    S.side('ach_mod_turret', 'mod_yoke_arm', [(-1.054, 2.770), (-0.930, 2.770), (-1.050, 2.975), (-1.150, 2.968), (-1.178, 2.950), (-1.178, 2.931), (-1.054, 2.929)], 0.496, 0.522)
    S.side('ach_mod_turret', 'mod_yoke_bearing_mount_r', [(-1.100, 2.895), (-1.150, 2.898), (-1.178, 2.915), (-1.178, 2.945), (-1.150, 2.964), (-1.100, 2.964)], 0.284, 0.306)
    # левая цапфа: проушина на щеке и палец в стойку вилки
    S.box(G, 'mod_trunnion_lug', (0.427, 0.442), (2.906, 2.948), (-1.174, -1.126))
    S.cyl(G, 'mod_trunnion_pin', (0.436, 2.930, -1.150), (0.503, 2.930, -1.150), 0.019, seg=14)
    for n, (y, z) in enumerate(((2.878, -1.470), (2.878, -1.290), (2.878, -1.060), (2.878, -0.975))):
        hexbolt(G, 'mod_cradle_l_%d' % n, (0.438, y, z), (1, 0, 0), 0.007, 0.005)
        hexbolt(G, 'mod_cradle_r_%d' % n, (0.374, y, z), (-1, 0, 0), 0.007, 0.005)

    # рукав ленты: гофр от горловины у приёмного окна под пулемётом к коробу
    ch = GUN['chute']
    path = [Vector((x, y, ch['z'])) for x, y in ch['path']]
    tang = [((path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()) for i in range(len(path))]

    def section(i_point, t, thick, depth):
        nrm = Vector((-t.y, t.x, 0))
        return [tuple(i_point + nrm * a * thick / 2 + Vector((0, 0, b * depth / 2))) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    S.loft(G, 'mod_chute_sleeve', [section(p, t, ch['thick'], ch['depth']) for p, t in zip(path, tang)])
    ribs = 0
    for i in range(len(path) - 1):
        d = path[i + 1] - path[i]
        count = max(1, round(d.length / 0.022))
        for k in range(count):
            c, t = path[i] + d * ((k + 0.5) / count), d.normalized()
            S.loft(G, 'mod_chute_rib_link_%d' % ribs, [section(c - t * 0.0045, t, ch['thick'] + 0.007, ch['depth'] + 0.007), section(c + t * 0.0045, t, ch['thick'] + 0.007, ch['depth'] + 0.007)])
            ribs += 1
    mouth, tm = path[-1], tang[-1]
    S.loft(G, 'mod_chute_mouth_frame', [section(mouth - tm * 0.010, tm, ch['thick'] + 0.010, ch['depth'] + 0.012), section(mouth - tm * 0.001, tm, ch['thick'] + 0.010, ch['depth'] + 0.012)])
    S.box(G, 'mod_chute_flange', (0.528, 0.536), (2.846, 2.900), (-1.222, -1.118))

    # короб ленты: крышка на петле, замки, ручка, проволочная скоба, лючок
    S.cyl(G, 'mod_ammo_hinge_bar', (0.572, 2.992, -1.343), (0.694, 2.992, -1.343), 0.008, seg=8)
    for n, x in enumerate((0.590, 0.676)):
        S.box(G, 'mod_ammo_hinge_foot_%d' % n, (x - 0.012, x + 0.012), (2.960, 2.990), (-1.350, -1.336))
    S.cyl(G, 'mod_ammo_latch_hex', (0.668, 2.692, -1.359), (0.668, 2.692, -1.372), 0.045, seg=6, exact=True)
    S.cyl(G, 'mod_ammo_latch_knob', (0.668, 2.692, -1.370), (0.668, 2.692, -1.382), 0.012, seg=10)
    wire(G, 'ammo_bail', [(0.571, 2.864, -1.364), (0.571, 2.842, -1.373), (0.655, 2.724, -1.375), (0.682, 2.724, -1.375), (0.766, 2.842, -1.373), (0.766, 2.864, -1.364)], 0.0045)
    for n, (x, y) in enumerate(((0.575, 2.620), (0.775, 2.620), (0.575, 2.860), (0.775, 2.860))):
        hexbolt(G, 'ammo_lid_%d' % n, (x, y, -1.362), (0, 0, -1), 0.008, 0.005)
    S.box(G, 'mod_ammo_front_plate', (0.565, 0.795), (2.615, 2.885), (-1.108, -1.098))
    for n, (x, y) in enumerate(((0.580, 2.630), (0.780, 2.630), (0.580, 2.870), (0.780, 2.870))):
        hexbolt(G, 'ammo_front_%d' % n, (x, y, -1.098), (0, 0, 1), 0.008, 0.005)
    for n, z in enumerate((-1.285, -1.165)):
        S.box(G, 'mod_ammo_clasp_%d' % n, (0.818, 0.831), (2.842, 2.896), (z - 0.016, z + 0.016))
        S.box(G, 'mod_ammo_clasp_tongue_%d' % n, (0.820, 0.836), (2.818, 2.850), (z - 0.007, z + 0.007))
    wire(G, 'ammo_handle', [(0.706, 2.985, -1.282), (0.706, 3.016, -1.270), (0.706, 3.016, -1.176), (0.706, 2.985, -1.164)], 0.0055, 8)
    for n, y in enumerate((2.640, 2.760)):
        S.box(G, 'mod_ammo_rib_link_%d' % n, (0.820, 0.826), (y - 0.008, y + 0.008), (-1.322, -1.122))

    # вилка: оптика прицела модуля на передней стенке (дневная камера, тепловизор, дальномер) под козырьком
    Y = 'ach_mod_turret'
    S.box(Y, 'mod_optic_case', (0.196, 0.302), (2.626, 2.744), (-0.838, -0.808))
    S.tube(Y, 'mod_optic_day_tube', (0.228, 2.690, -0.810), (0.228, 2.690, -0.788), 0.029, 0.022, 0.015, seg=16)
    S.cyl(Y, 'glass_mod_day', (0.228, 2.690, -0.8040), (0.228, 2.690, -0.8015), 0.0225, seg=16)
    holed(Y, 'mod_optic_thermal_frame_', [[(x, y, -0.800) for x, y in ((0.260, 2.660), (0.298, 2.660), (0.298, 2.722), (0.260, 2.722))],
                                          [(x, y, -0.800) for x, y in ((0.267, 2.667), (0.291, 2.667), (0.291, 2.715), (0.267, 2.715))]], (0, 0, 1), 0.017)
    S.box(Y, 'glass_mod_thermal', (0.2665, 0.2915), (2.6665, 2.7155), (-0.809, -0.804))
    S.tube(Y, 'mod_optic_range_tube', (0.279, 2.642, -0.810), (0.279, 2.642, -0.796), 0.013, 0.009, 0.008, seg=10)
    S.cyl(Y, 'glass_mod_range', (0.279, 2.642, -0.8045), (0.279, 2.642, -0.8030), 0.0095, seg=10)
    S.side(Y, 'mod_optic_visor', [(-0.838, 2.744), (-0.772, 2.738), (-0.772, 2.745), (-0.838, 2.756)], 0.190, 0.308)
    PIVOTS['module_camera'] = [0.228, 2.690, -0.785]
    for n, (x, y) in enumerate(((0.202, 2.632), (0.202, 2.738), (0.250, 2.632), (0.250, 2.738))):
        hexbolt(Y, 'optic_%d' % n, (x, y, -0.808), (0, 0, 1), 0.0055, 0.004)
    # боковая крышка стойки прицела и крышки цапф
    S.box(Y, 'mod_yoke_cover', (0.186, 0.194), (2.636, 2.768), (-1.082, -0.872))
    for n, (y, z) in enumerate(((2.650, -1.068), (2.650, -0.886), (2.754, -1.068), (2.754, -0.886))):
        hexbolt(Y, 'yoke_cover_%d' % n, (0.186, y, z), (-1, 0, 0), 0.007, 0.005)
    S.cyl(Y, 'mod_yoke_trunnion_cap_r', (0.194, 2.930, -1.065), (0.180, 2.930, -1.065), 0.030, seg=14)
    S.cyl(Y, 'mod_yoke_trunnion_cap_l', (0.520, 2.944, -1.150), (0.532, 2.944, -1.150), 0.019, seg=12)
    ring_bolts(Y, 'yoke_trunnion_r', (0.180, 2.930, -1.065), (-1, 0, 0), 0.020, 4, 0.0045, 0.004)
    ring_bolts(Y, 'yoke_neck', (0.402, 2.598, -1.030), (0, -1, 0), 0.085, 6, 0.007, 0.005)

    # опора модуля на башне: болты фланца, косынки клина, кабель в кормовую стенку
    ring_bolts('otocvez', 'mod_flange', (0.402, 2.470, -1.030), (0, 1, 0), 0.091, 8, 0.0085, 0.008)
    for n, x in enumerate((0.318, 0.486)):
        S.side('otocvez', 'mod_bracket_gusset_%d' % n, [(-0.945, 2.205), (-1.118, 2.292), (-1.118, 2.425), (-1.104, 2.425), (-1.104, 2.303), (-0.945, 2.226)], x - 0.007, x + 0.007)
        for k, (y, z) in enumerate(((2.404, -1.075), (2.330, -1.075))):
            hexbolt('otocvez', 'mod_bracket_%d_%d' % (n, k), (x + (0.007 if n else -0.007), y, z), (1 if n else -1, 0, 0), 0.008, 0.005)
    wall = ground(TURRET, (0.355, 2.120, -1.50), (0, 0, 1), default=(0.355, 2.120, -0.96))
    wire('otocvez', 'module_post_cable', [(0.355, 2.270, -1.050), (0.355, 2.200, wall.z - 0.055), (0.355, 2.120, wall.z - 0.006)], 0.011, 8)
    S.cyl('otocvez', 'mod_cable_gland_mount', (0.355, 2.120, wall.z + 0.006), (0.355, 2.120, wall.z - 0.022), 0.020, seg=10)

    # ================= панорама: головка с нишей окна, крыша на болтах, тумба с лючком =================
    P = 'ach_pano_turret'
    PX, PZ = -0.964, -1.070
    drop(r'^pano_body$|^pano_window_frame$|^glass_pano$|^pano_roof$')
    S.plan(P, 'pano_body', [(-1.128, -1.012), (-0.806, -1.012), (-0.806, -1.170), (-0.862, -1.228), (-1.072, -1.228), (-1.128, -1.170)], 2.642, 2.915)
    window = [(-1.093, 2.652), (-0.839, 2.652), (-0.839, 2.903), (-1.093, 2.903)]
    glass = [(-1.060, 2.674), (-0.870, 2.674), (-0.870, 2.884), (-1.060, 2.884)]
    holed(P, 'pano_window_frame_', [[(x, y, -1.004) for x, y in window], [(x, y, -1.004) for x, y in glass]], (0, 0, 1), 0.018)
    S.box(P, 'glass_pano', (-1.061, -0.869), (2.673, 2.885), (-1.013, -1.007))
    S.side(P, 'pano_sill', [(-1.014, 2.636), (-0.893, 2.636), (-0.893, 2.649), (-0.997, 2.673), (-1.014, 2.673)], -1.093, -0.839)
    S.box(P, 'pano_visor_lip', (-1.092, -0.840), (2.899, 2.914), (-0.998, -0.962))
    S.plan(P, 'pano_roof', [(-1.095, -0.930), (-0.838, -0.930), (-0.838, -1.185), (-0.882, -1.250), (-1.052, -1.250), (-1.095, -1.185)], 2.912, 2.940)
    for n, (x, z) in enumerate(((-1.103, -1.025), (-1.103, -1.155), (-0.830, -1.025), (-0.830, -1.155))):
        S.box(P, 'pano_roof_lug_foot_%d' % n, (x - 0.012, x + 0.012), (2.916, 2.934), (z - 0.016, z + 0.016))
        hexbolt(P, 'pano_roof_%d' % n, (x, 2.934, z), (0, 1, 0), 0.0085, 0.009)
    for s, x in enumerate((-1.130, -0.802)):                     # болты боковых козырьков
        for k, (y, z) in enumerate(((2.690, -0.945), (2.800, -0.975))):
            hexbolt(P, 'pano_hood_%d_%d' % (s, k), (x, y, z), (-1 if s == 0 else 1, 0, 0), 0.006, 0.004)
    S.box(P, 'pano_back_cover', (-1.045, -0.890), (2.690, 2.870), (-1.236, -1.226))
    for n, (x, y) in enumerate(((-1.032, 2.704), (-0.903, 2.704), (-1.032, 2.856), (-0.903, 2.856))):
        hexbolt(P, 'pano_back_%d' % n, (x, y, -1.236), (0, 0, -1), 0.0065, 0.004)
    ring_bolts('otocvez', 'pano_flange', (PX, 2.420, PZ), (0, 1, 0), 0.224, 12, 0.0075, 0.007)

    def facet(p, q, y0, y1, name, inset=0.014, thick=0.008):
        """крышка на грани тумбы между вертикальными рёбрами p и q (x, z) с четырьмя болтами."""
        a, b = Vector((p[0], 0, p[1])), Vector((q[0], 0, q[1]))
        e = (b - a).normalized()
        n = Vector((e.z, 0, -e.x))
        if n.dot((a + b) / 2 - Vector((PX, 0, PZ))) < 0:
            n = -n
        a, b = a + e * inset, b - e * inset
        pts = [c + Vector((0, y, 0)) for c, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
        S.loft('otocvez', 'pano_%s_mount' % name, [[tuple(p_ - n * 0.004) for p_ in pts], [tuple(p_ + n * thick) for p_ in pts]])
        L = (b - a).length
        for k, (u, y) in enumerate(((0.014, y0 + 0.016), (L - 0.014, y0 + 0.016), (0.014, y1 - 0.016), (L - 0.014, y1 - 0.016))):
            hexbolt('otocvez', 'pano_%s_%d' % (name, k), tuple(a + e * u + Vector((0, y, 0)) + n * thick), tuple(n), 0.0065, 0.004)
        return a, e, n

    a, e, n = facet((-0.99, -1.32), (-0.87, -1.31), 2.130, 2.330, 'hatch', inset=0.008)
    wire('otocvez', 'pano_hatch_handle', [tuple(a + e * u + Vector((0, y, 0)) + n * k) for u, y, k in ((0.030, 2.200, 0.006), (0.030, 2.200, 0.028), (0.030, 2.262, 0.028), (0.030, 2.262, 0.006))], 0.0045)
    a, e, n = facet((-1.17, -1.20), (-1.10, -1.28), 2.150, 2.320, 'cover', inset=0.010)
    a, b = Vector((-1.10, 0, -1.28)), Vector((-0.99, 0, -1.32))
    mid, out = (a + b) / 2, Vector((-0.34, 0, -0.94)).normalized()
    S.cyl('otocvez', 'pano_gland_mount', tuple(mid + Vector((0, 2.165, 0)) - out * 0.006), tuple(mid + Vector((0, 2.165, 0)) + out * 0.030), 0.019, seg=10)
    wire('otocvez', 'pano_cable', [tuple(mid + Vector((0, 2.165, 0)) + out * 0.026), tuple(mid + Vector((0, 2.205, 0)) + out * 0.052), tuple(mid + Vector((0, 2.330, 0)) + out * 0.045),
                                   tuple(mid + Vector((0, 2.395, 0)) + out * 0.006)], 0.0095, 8)

    # ================= антенна, блок на маске, датчик на дуле, мортирки =================
    A0, A1 = Vector((-1.095, 2.395, -0.545)), Vector((-1.172, 3.560, -0.495))
    ax = (A1 - A0).normalized()
    foot = ground(TURRET, (A0.x, 2.8, A0.z))
    fy = foot.y if foot else 2.37
    S.stack('otocvez', 'antenna_mount_flange', (A0.x, fy - 0.012, A0.z), (0, 1, 0), [(0, 0.078), (0.022, 0.078)], seg=8, exact=True)
    ring_bolts('otocvez', 'antenna_mount', (A0.x, fy + 0.010, A0.z), (0, 1, 0), 0.068, 6, 0.007, 0.006)
    S.stack('antena2', 'antenna_base_flange', tuple(A0 - ax * 0.002), tuple(ax), [(0, 0.062), (0.014, 0.062)], seg=8, exact=True)
    for n, d in enumerate((0.092, 0.118, 0.144)):
        r = 0.0345 - (d - 0.075) / 0.175 * 0.019 + 0.006
        S.stack('antena2', 'antenna_coil_ring_%d' % n, tuple(A0 + ax * d), tuple(ax), [(0, r), (0.012, r)], seg=14)

    top = max((ground(MANTLET, (x, 2.6, z)) or Vector((0, 2.17, 0))).y for x in (-0.02, 0.06) for z in (1.62, 1.75))
    BY = max(2.212, top + 0.012)
    S.box('autoloader', 'mask_block_lid', (-0.022, 0.080), (BY + 0.093, BY + 0.103), (1.600, 1.852))
    for n, (x, z) in enumerate(((-0.012, 1.612), (0.070, 1.612), (-0.012, 1.840), (0.070, 1.840), (-0.012, 1.716), (0.070, 1.716))):
        hexbolt('autoloader', 'mask_lid_%d' % n, (x, BY + 0.103, z), (0, 1, 0), 0.0065, 0.004)
    S.tube('autoloader', 'mask_lens_tube', (0.029, BY + 0.047, 1.903), (0.029, BY + 0.047, 1.925), 0.030, 0.022, 0.014, seg=16)
    S.cyl('autoloader', 'glass_mask_lens', (0.029, BY + 0.047, 1.9105), (0.029, BY + 0.047, 1.9130), 0.0225, seg=16)
    for s, x in enumerate((-0.032, 0.090)):
        S.box('autoloader', 'mask_block_rib_link_%d' % s, (x - 0.004, x + 0.004), (BY + 0.018, BY + 0.032), (1.598, 1.852))
    # кабель из хвоста блока в переднюю лапу: ниже и позади него — башня, блок качается с орудием
    wire('autoloader', 'mask_cable', [(0.022, BY + 0.030, 1.556), (0.022, BY + 0.004, 1.585), (0.022, BY - 0.006, 1.648)], 0.007, 8)

    AXIS_Y, CZ, R0 = 2.010, 6.240, 0.108
    S.box('recoilhlaven', 'glass_muzzle_sensor', (-0.032, 0.012), (AXIS_Y + R0 + 0.031, AXIS_Y + R0 + 0.049), (CZ - 0.0425, CZ - 0.0385))
    holed('recoilhlaven', 'muzzle_sensor_window_frame_', [[(x, y, CZ - 0.041) for x, y in ((-0.040, AXIS_Y + R0 + 0.025), (0.020, AXIS_Y + R0 + 0.025), (0.020, AXIS_Y + R0 + 0.055), (-0.040, AXIS_Y + R0 + 0.055))],
                                                        [(x, y, CZ - 0.041) for x, y in ((-0.032, AXIS_Y + R0 + 0.031), (0.012, AXIS_Y + R0 + 0.031), (0.012, AXIS_Y + R0 + 0.049), (-0.032, AXIS_Y + R0 + 0.049))]], (0, 0, 1), 0.006)
    for s, sx in enumerate((-1, 1)):                              # стяжные проушины пояска
        x = sx * 0.112 - 0.01
        for k, y in enumerate((AXIS_Y + 0.016, AXIS_Y - 0.016)):
            S.box('recoilhlaven', 'muzzle_band_lug_%d_%d' % (s, k), (x - 0.012, x + 0.012), (y - 0.008, y + 0.008), (CZ - 0.022, CZ + 0.022))
        S.cyl('recoilhlaven', 'bolt_muzzle_band_pin_%d' % s, (x, AXIS_Y - 0.034, CZ), (x, AXIS_Y + 0.034, CZ), 0.0075, seg=6, exact=True)

    tubes = g['tubes']
    junction = {1: Vector((1.0, 0, 0)), -1: Vector((-1.0, 0, 0))}
    NCHEEK = g['NCHEEK']
    ends = {1: [], -1: []}
    for k, t in tubes.items():
        mouth, axis, r = Vector(t['mouth']), Vector(t['axis']).normalized(), t['radius']
        s = 1 if mouth.x > 0 else -1
        low_ = mouth - axis * (t['length'] - 0.004)
        ring_bolts('otocvez', 'mortar%s_seat' % k, tuple(low_ + axis * 0.004), tuple(axis), min(0.056, r + 0.006), 4, 0.0065, 0.006, phase=0.5)
        S.stack('otocvez', 'mortar%s_clamp_band' % k, tuple(low_ + axis * 0.092), tuple(axis), [(0, r + 0.005), (0.016, r + 0.005)], seg=20)
        ear = Vector((s, 0, 0)) - axis * Vector((s, 0, 0)).dot(axis)
        c = low_ + axis * 0.100 + ear.normalized() * (r + 0.008)
        S.rbox('otocvez', 'mortar%s_clamp_foot' % k, tuple(c), (0.016, 0.020, 0.020))
        ends[s].append(low_)
    for s in (1, -1):                                             # кабели мортирок: от каждого сиденья по скуле в общую коробку
        n = Vector((NCHEEK.x * s, NCHEEK.y, NCHEEK.z)).normalized()
        lows = sorted(ends[s], key=lambda v: -v.z)
        seatpt = []
        for p in lows:
            q = p - Vector((0, 0.020, 0.055))
            hit = on(TURRET, tuple(q), tuple(n), 0.20)
            seatpt.append((hit + n * 0.008) if hit else q)
        last = lows[-1] - Vector((0, 0.015, 0.175))
        hit = on(TURRET, tuple(last), tuple(n), 0.25)
        box_c = (hit + n * 0.020) if hit else last
        S.box('otocvez', 'mortar_box_mount_%d' % (s > 0), (box_c.x - 0.036, box_c.x + 0.036), (box_c.y - 0.030, box_c.y + 0.030), (box_c.z - 0.040, box_c.z + 0.040))
        hexbolt('otocvez', 'mortar_box_%d' % (s > 0), (box_c.x, box_c.y + 0.030, box_c.z), (0, 1, 0), 0.010, 0.006)
        for i, (p, q) in enumerate(zip(lows, seatpt)):
            end = seatpt[i + 1] if i + 1 < len(seatpt) else box_c
            wire('otocvez', 'mortar_cable_%d_%d' % (s > 0, i), [tuple(p - Vector((0, 0.020, 0.012))), tuple(q), tuple(end)], 0.0065, 6)

    # ================= навесная броня корпуса =================
    H = 'ach_armor'
    Z_REAR = g['Z_REAR']
    JOINTS = g['JOINTS']
    drop(r'^slat_arm_|^slat_front_arm_[lr][01]$|^skirt_arm_|^nose_arm_')
    SIDE_ARM = ((0, 0), (30, 0), (160, 143), (206, 143), (206, 285), (0, 285))
    SIDE_WIN = ((30, 62), (146, 205), (146, 222), (30, 222))
    FRONT_ARM = ((0, 0), (30, 0), (169, 105), (221, 105), (221, 217), (0, 217))
    FRONT_WIN = ((30, 36), (158, 150), (158, 183), (30, 183))
    PARTNER = (1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, -1)    # сторона второй стойки пары (у крайних — внутрь)
    assert len(PARTNER) == len(JOINTS)
    LUG = ((1.968, 1.424), (1.966, 1.397), (1.947, 1.383), (1.888, 1.386), (1.891, 1.443), (1.950, 1.440))
    for s, side in ((1, 'l'), (-1, 'r')):
        for n, (z, d) in enumerate(zip(JOINTS, PARTNER)):
            high = z < -1.8 and not -1.84 < z < -1.80
            y0 = 1.360 if high else 1.200
            frame(H, 'slat_arm_%s%d' % (side, n), (s * 1.712, y0, z), (s, 0, 0), SIDE_ARM, SIDE_WIN)
            for k, y in enumerate((y0 + 0.030, y0 + 0.255)):          # болты кронштейна на листе
                hexbolt(H, 'skirt_arm_%s%d_%d' % (side, n, k), (s * 1.718, y, z - d * 0.027), (s, 0, 0), 0.012, 0.008)
            zc = z + d * 0.0095                                       # стык верхней и нижней решёток
            S.box(H, 'slat_joint_strip_bar_%s%d' % (side, n), sorted((s * 1.878, s * 1.917)), (1.199, 1.690), (zc - 0.0045, zc + 0.0045))
            S.box(H, 'slat_joint_tab_link_%s%d' % (side, n), sorted((s * 1.878, s * 1.990)), (1.204, 1.261), (zc - 0.0040, zc + 0.0040))
            S.cyl(H, 'bolt_joint_%s%d' % (side, n), (s * 1.971, 1.2335, zc - 0.0175), (s * 1.971, 1.2335, zc + 0.0175), 0.018, seg=6, exact=True)
            S.loft(H, 'slat_joint_ear_link_%s%d' % (side, n), [[(s * x, y, z + d * 0.007 + dz) for x, y in LUG] for dz in (-0.003, 0.003)])
        for n, (y0, win) in enumerate(((0.688, FRONT_WIN), (1.063, FRONT_WIN))):
            frame(H, 'slat_front_arm_%s%d' % (side, n), (s * 1.712, y0, 3.164), (s * 0.937, 0, 0.349), FRONT_ARM, win, 0.020)
        # вилки листа к борту: пятка на корпусе, две щеки, палец
        for i, (z, y) in enumerate(((-2.918, 1.622), (-1.537, 1.622), (-0.890, 1.622), (0.563, 1.622), (1.440, 1.622), (2.355, 1.622), (2.945, 1.502), (-2.918, 1.492))):
            wall = ground(HULL, (s * 1.699, y, z), (-s, 0, 0), default=(s * 1.50, y, z))
            w = abs(wall.x)
            S.box(H, 'skirt_arm_pad_%s%d' % (side, i), sorted((s * (w - 0.008), s * (w + 0.026))), (y - 0.034, y + 0.034), (z - 0.067, z + 0.067))
            for k, dz in enumerate((-0.0225, 0.0225)):
                S.box(H, 'skirt_arm_%s%d_%d' % (side, i, k), sorted((s * (w + 0.020), s * 1.704)), (y - 0.029, y + 0.029), (z + dz - 0.009, z + dz + 0.009))
                hexbolt(H, 'skirt_pad_%s%d_%d' % (side, i, k), (s * (w + 0.026), y, z + dz * 2.25), (s, 0, 0), 0.012, 0.008)
            S.cyl(H, 'bolt_skirt_pin_%s%d' % (side, i), (s * 1.668, y, z - 0.044), (s * 1.668, y, z + 0.044), 0.011, seg=6, exact=True)
        # нижние распорки листа к полке корпуса
        for i, (z0, z1) in enumerate(((-1.273, -1.139), (-0.630, -0.495), (0.830, 0.960), (1.712, 1.842))):
            wall = ground(HULL, (s * 1.699, 1.358, (z0 + z1) / 2), (-s, 0, 0), default=(s * 1.55, 1.358, z0))
            S.box(H, 'skirt_arm_low_%s%d' % (side, i), sorted((s * (abs(wall.x) - 0.008), s * 1.704)), (1.326, 1.390), (z0, z1))
        # прутья в кормовом вырезе листа
        for i, z in enumerate((-2.875, -2.730, -2.580, -2.430)):
            S.box(H, 'skirt_rear_slat_bar_%s%d' % (side, i), sorted((s * 1.704, s * 1.737)), (0.690, 1.065), (z - 0.0065, z + 0.0065))
        # болты по верхней кромке листа
        for i, z in enumerate((-2.720, -2.180, -1.230, -0.420, 0.370, 1.200, 2.080)):
            hexbolt(H, 'skirt_top_%s%d' % (side, i), (s * 1.718, 1.664, z), (s, 0, 0), 0.011, 0.007)
        # стык загнутого носа: стяжка к нижней и верхней кромке носового листа
        for i, y in enumerate((1.258, 1.292)):
            bar(H, 'nose_side_arm_%s%d' % (side, i), (s * 1.352, y, 3.585 + i * 0.050), (s * 1.610, y, 3.585 + i * 0.050), 0.012, 0.045, up=(0, 0, 1))
        S.rbox(H, 'nose_side_foot_%s' % side, (s * 1.385, 1.275, 3.610), (0.050, 0.070, 0.135))
        # носовая решётка: пятки на листе, серьги и пальцы к стойкам
        for i, x in enumerate((0.355, 1.063)):
            for j, (dy, dz) in enumerate(((0.0, 0.0), (0.359, 0.241))):
                tag = '%s%d%d' % (side, i, j)
                P_ = lambda pts: [(z_ + dz, y_ + dy) for y_, z_ in pts]
                S.side(H, 'nose_pad_foot_' + tag, P_(((0.871, 3.630), (0.814, 3.592), (0.805, 3.624), (0.862, 3.662))), *sorted((s * (x - 0.061), s * (x + 0.061))))
                S.side(H, 'nose_eye_link_' + tag, P_(((0.783, 3.697), (0.806, 3.712), (0.828, 3.705), (0.866, 3.650), (0.819, 3.619), (0.781, 3.673))), *sorted((s * (x - 0.003), s * (x + 0.003))))
                for k, dx in enumerate((-0.011, 0.011)):
                    S.side(H, 'nose_ear_link_%s_%d' % (tag, k), P_(((0.829, 3.673), (0.806, 3.659), (0.784, 3.668), (0.754, 3.719), (0.803, 3.756), (0.833, 3.696))),
                           *sorted((s * (x + dx - 0.003), s * (x + dx + 0.003))))
                S.cyl(H, 'bolt_nose_pin_' + tag, (s * (x - 0.022), 0.806 + dy, 3.688 + dz), (s * (x + 0.022), 0.806 + dy, 3.688 + dz), 0.011, seg=6, exact=True)
    # накладной лист на лобовой: приливы крепления по кромке и болты листа
    glacis = tree_of(r'^glacis_plate_')
    TABS = ((1.445, 2.560), (0.750, 2.722), (0.655, 2.742), (1.445, 2.968), (1.115, 3.052), (1.062, 3.212), (1.006, 3.465), (0.882, 3.512))
    BOLTS = ((0.120, 3.140), (0.120, 3.490), (0.450, 3.495), (0.780, 3.490), (1.060, 3.120), (1.360, 2.600), (1.360, 2.940), (0.720, 2.780), (0.470, 2.960), (0.260, 3.110))
    for s, side in ((1, 'l'), (-1, 'r')):
        for i, (x, z) in enumerate(TABS):
            low_ = ground(HULL, (s * x, 2.2, z), default=(s * x, 1.55, z))
            up_ = ground(glacis, (s * x, 2.2, z))
            top = (up_.y if up_ else low_.y + 0.016) + 0.001
            S.box(H, 'glacis_tab_mount_%s%d' % (side, i), (s * x - 0.022, s * x + 0.022), (top - 0.009, top), (z - 0.026, z + 0.026))
            S.cyl(H, 'glacis_stud_foot_%s%d' % (side, i), (s * x, min(low_.y, top - 0.012) - 0.006, z), (s * x, top - 0.006, z), 0.013, seg=6, exact=True)
            hexbolt(H, 'glacis_tab_%s%d' % (side, i), (s * x, top, z), (0, 0.957, 0.290), 0.012, 0.004)
        for i, (x, z) in enumerate(BOLTS):
            p = ground(glacis, (s * x, 2.2, z))
            if p:
                hexbolt(H, 'glacis_%s%d' % (side, i), tuple(p), (0, 0.957, 0.290), 0.013, 0.005)
    # стойки носовой решётки длиннее вниз: нижний прут этапа 2 до них не доставал
    drop(r'^nose_post_bar_')
    back = Vector((0.0, 0.557, -0.830)) * 0.018
    for i, (x, y0, z0) in enumerate([(x, 0.578, 3.630) for x in (-1.070, -0.710, -0.355, 0.000, 0.355, 0.710, 1.070)] + [(x, 0.995, 3.890) for x in (-1.290, 1.290)]):
        bar(H, 'nose_post_bar_%d' % i, tuple(Vector((x, y0, z0)) + back), tuple(Vector((x, 1.235, 4.045)) + back), 0.012, 0.030, up=(0, -0.557, 0.830))
    nose_n = (0.0, -0.557, 0.830)
    # распорки носового листа к корпусу (позади листа)
    for i, (x, y) in enumerate(((-0.900, 0.860), (-0.300, 0.860), (0.300, 0.860), (0.900, 0.860), (-0.900, 1.250), (-0.300, 1.250), (0.300, 1.250), (0.900, 1.250))):
        z = 3.570 + (y - 0.780) * 0.671
        start = Vector((x, y, z)) - Vector(nose_n) * 0.006
        hit = HULL.ray_cast(start, -Vector(nose_n), 0.6)[0]
        end = hit - Vector(nose_n) * 0.012 if hit else start - Vector(nose_n) * 0.15
        S.cyl(H, 'nose_stay_arm_%d' % i, tuple(start), tuple(end), 0.022, seg=8, exact=True)
        print('распорка носа %d: до корпуса %.3f' % (i, (hit - start).length if hit else -1))
    for s, side in ((1, 'l'), (-1, 'r')):
        for i, (x, y) in enumerate(((0.100, 0.830), (0.100, 1.285), (0.640, 0.830), (0.640, 1.285), (0.880, 1.285), (1.255, 1.255), (0.880, 0.830))):
            z = 3.570 + (y - 0.780) * 0.671
            hexbolt(H, 'nose_plate_%s%d' % (side, i), (s * x, y, z + 0.001), nose_n, 0.013, 0.008)

    # ================= навесная броня башни =================
    T = 'ach_armor_turret'
    drop(r'^side_strut_|^cheek_arm_|^fence_arm_|^cheek_plate_')
    CHEEK = g['CHEEK']
    WINDOW = ((0.500, 2.055, 1.336), (0.547, 2.051, 1.276), (0.604, 1.985, 1.323), (0.557, 1.989, 1.383))
    for s, side in ((1, 'l'), (-1, 'r')):
        n = Vector((s * 0.55, 0.74, 0.38)).normalized()
        outline = flat([mx(p, s) for p in CHEEK[s]], n)
        d0 = sum(n.dot(Vector(p)) for p in outline) / len(outline)
        hole = [tuple(Vector(mx(p, s)) - n * (n.dot(Vector(mx(p, s))) - d0)) for p in WINDOW]
        off = lambda loop: [tuple(Vector(p) - n * 0.009) for p in loop]            # лист этапа 2: от наружной плоскости на 18 мм внутрь
        holed(T, 'cheek_plate_%s' % side, [off(outline), off(hole)], tuple(n), 0.018)
        # рамки бокового экрана
        frame(T, 'side_strut_%s0' % side, (s * 1.236, 1.961, -0.482), (s, 0, 0), ((47, 0), (77, 0), (172, 146), (232, 146), (232, 287), (0, 287)), ((67, 62), (172, 205), (172, 222), (42, 222)), 0.021)
        frame(T, 'side_strut_%s1' % side, (s * 1.262, 1.812, -0.040), (s, 0, 0), ((0, 287), (30, 287), (147, 141), (207, 141), (207, 0), (49, 0)), ((42, 222), (147, 79), (147, 62), (70, 62)), 0.021)
        # рамки верхней решётки скулы
        frame(T, 'cheek_arm_%s0' % side, (s * 1.008, 1.995, 0.4175), (s * 0.810, 0, 0.587), ((0, 146), (136, 307), (243, 216), (204, 170), (189, 22), (175, 0)), ((52, 127), (145, 221), (157, 209), (147, 63)), 0.021)
        frame(T, 'cheek_arm_%s1' % side, (s * 0.536, 2.000, 1.0685), (s * 0.810, 0, 0.587), ((0, 146), (130, 304), (238, 213), (199, 167), (189, 20), (173, 0)), ((52, 127), (139, 218), (152, 207), (142, 60)), 0.021)
        # рамки нижней ограды
        for i, (x, z) in enumerate(((1.147, 0.628), (0.657, 1.340))):
            frame(T, 'fence_arm_%s%d' % (side, i), (s * x, 1.816, z), (s * 0.815, 0, 0.579), ((0, 0), (314, 0), (314, 141), (0, 141)), ((34, 34), (272, 34), (272, 107), (34, 107)), 0.018)
        # пятки на палубе и на борту башни
        for i, (x, y, z, w) in enumerate(((1.230, 1.815, 0.640, 0.075), (0.605, 1.805, 1.555, 0.075), (1.130, 2.345, -0.240, 0.070))):
            S.rbox(T, 'fence_pad_foot_%s%d' % (side, i), (s * x, y, z), (w, 0.080, 0.062), yaw=s * 36.2 if i < 2 else 0.0)
            hexbolt(T, 'fence_pad_%s%d' % (side, i), (s * x, y + 0.040, z), (0, 1, 0), 0.017, 0.009)
        for i, (x, y, z) in enumerate(((1.286, 1.832, -0.620), (1.286, 1.832, 0.335), (1.200, 2.320, -0.415))):
            nx = Vector((s * 0.985, 0.174, 0))
            S.cyl(T, 'bolt_side_boss_%s%d' % (side, i), tuple(Vector((s * x, y, z)) - nx * 0.025), tuple(Vector((s * x, y, z)) + nx * 0.022), 0.028, seg=6, exact=True)
        # болты по кромкам накладки скулы
        plate = tree_of(r'^cheek_plate_%s$' % side)
        EDGE = ((0.640, 1.870, 1.545), (0.520, 2.150, 1.330), (0.370, 2.330, 1.130), (0.745, 1.870, 1.375), (1.215, 1.870, 0.640), (1.235, 2.060, 0.340),
                (1.210, 2.250, -0.050), (1.160, 2.370, -0.280), (0.990, 2.345, -0.030), (0.560, 2.340, 0.760))
        for i, p in enumerate(EDGE):
            hit = on(plate, mx(p, s), tuple(n), 0.12)
            if hit:
                hexbolt(T, 'cheek_%s%d' % (side, i), tuple(hit), tuple(n), 0.013, 0.008)


sys.path.insert(0, HERE)
args = sys.argv[sys.argv.index('--') + 1:]
runpy.run_path(os.path.join(HERE, 'new_parts.py'), init_globals={'DETAILS': add}, run_name='__main__')
