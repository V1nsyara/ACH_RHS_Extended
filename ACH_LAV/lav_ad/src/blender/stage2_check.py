# Этап 2: расчётные проверки своей башни.
# blender -b --factory-startup -P stage2_check.py -- <turret.obj> <hull res1.obj> <hull view gunner.obj> <crew.obj> <выход.json> [разделы]
# Разделы: closed hull rule inside self hatch crew (по умолчанию все). Система координат замеров.
import json, math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, turret as T

args = sys.argv[sys.argv.index('--') + 1:]
turret_obj, hull_obj, vg_obj, crew_obj, out = args[:5]
todo = args[5:] or ['closed', 'hull', 'rule', 'inside', 'self', 'hatch', 'crew']
P = rig.read_obj(turret_obj)
CREW = rig.read_obj(crew_obj)
AX = np.array((T.AXIS[0], 0.0, T.AXIS[1]))
VARIANTS = ('stinger', 'hydra')
ELS = [-8, -4, 0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 53, 56, 59, 62, 65]
GUN = ('otochlaven', 'ad_barrels', 'ad_link', 'ad_rod')
STATIC = ('otocvez',)
R = {}


def tris(f):
    return [(a[0], a[i], a[i + 1]) for a in f for i in range(1, len(a) - 1)]


def bvh(v, f):
    return BVHTree.FromPolygons([Vector(p) for p in v], tris(f))


def merge(items):
    V, F, owner, base = [], [], [], 0
    for name, (v, f) in items:
        t = tris(f)
        V.append(v)
        F += [tuple(i + base for i in x) for x in t]
        owner += [name] * len(t)
        base += len(v)
    V = np.concatenate(V)
    return V, F, owner, BVHTree.FromPolygons([Vector(p) for p in V], F)


def bone(n):
    return n.split('|')[0]


def short(n):
    return n.split('|', 1)[1]


def ranges(vals, step):
    vals = sorted(set(vals))
    out = []
    for a in vals:
        if out and a - out[-1][1] <= step:
            out[-1][1] = a
        else:
            out.append([a, a])
    return ', '.join('%g' % a if a == b else '%g..%g' % (a, b) for a, b in out)


# ---------- замкнутость ----------
if 'closed' in todo:
    bad = []
    for n, (v, f) in P.items():
        edges = {}
        for a in f:
            for i in range(len(a)):
                e = (min(a[i], a[(i + 1) % len(a)]), max(a[i], a[(i + 1) % len(a)]))
                edges[e] = edges.get(e, 0) + 1
        if any(c != 2 for c in edges.values()):
            bad.append(n)
    R['closed'] = {'bodies': len(P), 'triangles': sum(len(tris(f)) for _, f in P.values()), 'open': bad}
    print('closed', R['closed'])

# ---------- корпус ----------
def split(a, b, c, out_, edge=0.04):
    """разбить треугольник до сторон не длиннее edge."""
    sides = [(np.linalg.norm(a - b), 0), (np.linalg.norm(b - c), 1), (np.linalg.norm(c - a), 2)]
    longest, k = max(sides)
    if longest <= edge:
        out_.append((a, b, c))
        return
    p = [a, b, c]
    i, j, o = p[k], p[(k + 1) % 3], p[(k + 2) % 3]
    m = (i + j) / 2
    split(i, m, o, out_, edge)
    split(m, j, o, out_, edge)


# корпус этапа 1 выше палубы; площадка погона и всё внутри будущего выреза палубы отброшены
hull = rig.read_obj(hull_obj)
H = []
for n, (v, f) in hull.items():
    g = n.split('|')[1]
    keep = []
    for t in tris(f):
        p = v[list(t)]
        if p[:, 1].max() < 2.02:
            continue
        rad = np.hypot(p[:, 0] - AX[0], p[:, 2] - AX[2])
        near = g == 'hull' and p[:, 1].min() < 2.13 and (rad.min() < 1.3 or np.ptp(p[:, 0]) > 0.5 or np.ptp(p[:, 2]) > 0.5)
        if not near:
            keep.append(p)
            continue
        small = []
        split(p[0], p[1], p[2], small)
        for s_ in small:
            s_ = np.array(s_)
            c = s_.mean(0)
            r_ = np.hypot(s_[:, 0] - AX[0], s_[:, 2] - AX[2])
            if c[1] < 2.13 and r_.min() < T.DECK_HOLE + 0.004:
                continue                            # палуба внутри выреза
            keep.append(s_)
    if keep:
        V = np.concatenate(keep)
        H.append((g, (V, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(keep))])))
HV, HF, HO, HT = merge(H)

if 'hull' in todo:
    # вращающиеся части выше палубы против корпуса и навесного: все азимуты и возвышения, крышки закрыты и открыты
    res = {}
    for variant in VARIANTS:
        for lids in (0, 1):
            els = ELS if not lids else [-8, 0, 30, 65]
            for el in els:
                Q = rig.posed(P, el=el, hg=T.OPEN_G * lids, hc=T.OPEN_C * lids, variant=variant)
                items = [(n, (v, f)) for n, (v, f) in Q.items() if v[:, 1].max() > 2.05 and (not lids or bone(n).startswith('hatch'))]
                if lids and el != 0:
                    continue
                for az in range(0, 360, 3):
                    V, F, O, tree = merge([(n, (rig.traverse(v, az), f)) for n, (v, f) in items])
                    for i, j in tree.overlap(HT):
                        # куски ниже палубы (подвесы, пол) к этой проверке не относятся
                        if max(V[k][1] for k in F[i]) < 2.052:
                            continue
                        res.setdefault((variant, lids, short(O[i]), HO[j]), {}).setdefault(el, set()).add(az)
        print('hull', variant, 'done', flush=True)
    R['hull'] = [{'variant': k[0], 'lids_open': k[1], 'part': k[2], 'hull': k[3],
                  'elev': ranges(list(d), 6), 'azimuths': ranges([a for s in d.values() for a in s], 3)} for k, d in res.items()]
    for r in R['hull']:
        print('  HIT', r)

# ---------- правило «вне круга погона выше 2,16» ----------
if 'rule' in todo:
    worst = {}
    for variant in VARIANTS:
        for el in range(-8, 66):
            Q = rig.posed(P, el=el, variant=variant)
            for n, (v, f) in Q.items():
                out_ = np.hypot(v[:, 0] - AX[0], v[:, 2] - AX[2]) > 1.0
                if out_.any():
                    y = float(v[out_, 1].min())
                    if y < worst.get(bone(n), (9,))[0]:
                        worst[bone(n)] = (y, short(n), el)
    R['rule'] = {k: {'y_min': round(v[0], 3), 'part': v[1], 'elev': v[2]} for k, v in worst.items()}
    R['rule']['radius_max'] = round(float(max(np.hypot(v[:, 0] - AX[0], v[:, 2] - AX[2]).max()
                                              for el in range(-8, 66, 4) for variant in VARIANTS
                                              for v, _ in rig.posed(P, el=el, variant=variant).values())), 3)
    print('rule', json.dumps(R['rule'], ensure_ascii=False))

# ---------- внутренние стенки корпуса (View Gunner) ----------
vg = rig.read_obj(vg_obj)
VGV, VGF, VGO, VGT = merge([(n, x) for n, x in vg.items()])
_cache = {}
RIB = (-0.70, -0.37, 1.28)          # узкое ребро на внутренних бортах (z от, z до, ниже y): на этапе 6 подрезать вместе с вырезом палубы
SKIP_RIB = False


def wall(y, z, side):
    if SKIP_RIB and RIB[0] < z < RIB[1] and y < RIB[2]:
        z = -0.80
    k = (round(y / 0.02), round(z / 0.05), side)
    if k not in _cache:
        h = VGT.ray_cast(Vector((0.0, k[0] * 0.02, k[1] * 0.05)), Vector((side, 0, 0)))[0]
        _cache[k] = 9.0 if h is None else abs(h.x)
    return _cache[k]


def outside_hull(V, ymax=2.0):
    """наибольший выход точек за внутренние борта корпуса по всем азимутам: (м, азимут, точка)."""
    sel = V[(V[:, 1] < ymax)]
    sel = sel[np.hypot(sel[:, 0] - AX[0], sel[:, 2] - AX[2]) > 0.70]
    best = (0.0, None, None)
    if not len(sel):
        return best
    for az in range(0, 360, 5):
        q = rig.traverse(sel, az)
        for p in q:
            side = 1 if p[0] > 0 else -1
            d = abs(p[0]) - wall(p[1], p[2], side)
            if d > best[0]:
                best = (float(d), az, [round(float(a), 3) for a in p])
    return best


if 'inside' in todo:
    for SKIP_RIB, key in ((False, 'inside_hull'), (True, 'inside_hull_rib_trimmed')):
      below = {}
      for variant in VARIANTS:
        for el in (-8, 0, 30, 45, 65):
            for n, (v, f) in rig.posed(P, el=el, variant=variant).items():
                if v[:, 1].min() < 2.0:
                    d, az, p = outside_hull(v)
                    if d > below.get(short(n), (0,))[0]:
                        below[short(n)] = (d, az, p, el)
      R[key] = {k: {'through_m': round(v[0], 3), 'az': v[1], 'at': v[2], 'elev': v[3]} for k, v in below.items() if v[0] > 0.005}
      print(key, json.dumps(R[key], ensure_ascii=False), flush=True)
    SKIP_RIB = False

# ---------- подвижное против неподвижного внутри башни ----------
# соосные соединения: касание задумано
ALLOWED = [('pivot_trunnion', ('half_left', 'half_right', 'wall_g', 'wall_c', 'pan', 'cover_front')),
           ('pivot_drum', ('pivot_disc', 'half_right')),
           ('pivot_disc', ('pivot_drum',)),
           ('pivot_link_r', ('half_right', 'wall_c', 'cover_front')),
           ('pivot_link_l', ('half_left', 'wall_g', 'cover_front')),
           ('pivot_rod_pin', ('rod_r', 'rod_l'))]


def allowed(a, b):
    for k, others in ALLOWED:
        if (a == k and b in others) or (b == k and a in others):
            return True
    return a.startswith('pivot_') and b.startswith('pivot_')


def cross(A, B, store, el, key):
    """пересечения поверхностей двух наборов."""
    Va, Fa, Oa, Ta = merge(A)
    Vb, Fb, Ob, Tb = merge(B)
    for i, j in Ta.overlap(Tb):
        a, b = short(Oa[i]), short(Ob[j])
        if not allowed(a, b):
            store.setdefault(key + (a, b), set()).add(el)


if 'self' in todo:
    st = {}
    for variant in VARIANTS:
        for el in range(-8, 66):
            Q = rig.posed(P, el=el, variant=variant)
            gun = [(n, x) for n, x in Q.items() if bone(n) in GUN]
            static = [(n, x) for n, x in Q.items() if bone(n) in STATIC]
            cross(gun, static, st, el, (variant, 'static'))
            # рамка и тяги против люльки и пусковых: движутся по-разному
            cross([(n, x) for n, x in gun if bone(n) == 'ad_link'], [(n, x) for n, x in gun if bone(n) in ('otochlaven', 'ad_barrels')],
                  st, el, (variant, 'link'))
            cross([(n, x) for n, x in gun if bone(n) == 'ad_rod'], [(n, x) for n, x in gun if bone(n) in ('otochlaven', 'ad_barrels')],
                  st, el, (variant, 'rod'))
        print('self', variant, 'done', flush=True)
    R['self'] = [{'variant': k[0], 'group': k[1], 'moving': k[2], 'against': k[3], 'elev': ranges(v, 1)} for k, v in sorted(st.items())]
    for r in R['self']:
        print('  HIT', r['variant'], r['group'], r['moving'], 'x', r['against'], 'el', r['elev'])

if 'hatch' in todo:
    st = {}
    for variant in VARIANTS:
        for lid, full in (('hatch_gunner', T.OPEN_G), ('hatch_commander', T.OPEN_C)):
            for k in range(0, 21):
                a = full * k / 20
                Q = rig.posed(P, hg=a if lid == 'hatch_gunner' else 0, hc=a if lid == 'hatch_commander' else 0, variant=variant)
                L = [(n, x) for n, x in Q.items() if bone(n) == lid]
                static = [(n, x) for n, x in Q.items() if bone(n) in STATIC and not short(n).startswith(('pivot_hinge', 'coaming'))]
                cross(L, static, st, round(a), (variant, lid, 'static'))
            L = [(n, x) for n, x in rig.posed(P, hg=T.OPEN_G, hc=T.OPEN_C, variant=variant).items() if bone(n) == lid]
            Lc = [(n, x) for n, x in rig.posed(P, variant=variant).items() if bone(n) == lid]
            for el in range(-8, 66):
                gun = [(n, x) for n, x in rig.posed(P, el=el, variant=variant).items() if bone(n) in GUN]
                cross(L, gun, st, el, (variant, lid, 'gun, open'))
                cross(Lc, gun, st, el, (variant, lid, 'gun, closed'))
        print('hatch', variant, 'done', flush=True)
    R['hatch'] = [{'variant': k[0], 'lid': k[1], 'group': k[2], 'part': k[3], 'against': k[4], 'at_deg': ranges(v, 6)} for k, v in sorted(st.items())]
    for r in R['hatch']:
        print('  HIT', r)
    # наименьший боковой зазор открытой крышки наводчика до верхнего блока
    lid = rig.posed(P, hg=T.OPEN_G)['hatch_gunner|lid_gunner'][0]
    R['gaps'] = {}
    for variant, name in (('stinger', 'otochlaven|st_pod'), ('hydra', 'otochlaven|hy_pod')):
        R['gaps']['lid_gunner_to_' + name.split('|')[1]] = round(float(lid[:, 0].min() - P[name][0][:, 0].max()), 3)
    print('gaps', R['gaps'])

# ---------- манекены ----------
RAYS = (Vector((0.5774, 0.5775, 0.5771)), Vector((-0.6123, 0.3536, 0.7071)))


def inside_body(tree, p):
    votes = 0
    for d in RAYS:
        o, n = Vector(p), 0
        for _ in range(64):
            h = tree.ray_cast(o, d)[0]
            if h is None:
                break
            n += 1
            o = h + d * 1e-5
        votes += n & 1
    return votes == len(RAYS)


def crew_hits(man, body_items):
    """{тело: (точек внутри, глубина)} + тела, чьи грани пересекают кожу манекена."""
    mv, mf = man
    mt = bvh(mv, mf)
    out = {}
    for n, (v, f) in body_items:
        lo, hi = v.min(0), v.max(0)
        pts = mv[np.all((mv > lo - 0.002) & (mv < hi + 0.002), axis=1)]
        t = bvh(v, f)
        deep, cnt = 0.0, 0
        for p in pts:
            if inside_body(t, p):
                cnt += 1
                deep = max(deep, t.find_nearest(Vector(p))[3])
        cut = len(mt.overlap(t))
        if cnt or cut:
            out[short(n)] = (cnt, deep, cut)
    return out


if 'crew' in todo:
    res = {}

    def add(key, hits, el):
        for part, (cnt, deep, cut) in hits.items():
            r = res.setdefault(key + (part,), {'verts': 0, 'depth': 0.0, 'cut_tris': 0, 'elev': set()})
            r['verts'], r['depth'], r['cut_tris'] = max(r['verts'], cnt), max(r['depth'], deep), max(r['cut_tris'], cut)
            r['elev'].add(el)
    heads = {}
    for name, man in CREW.items():
        pose, role = name.split('|')
        heads[name] = round(float(man[0][:, 1].max()), 3)
        out_pose = pose != 'in'
        for variant in VARIANTS:
            Q = rig.posed(P, hg=T.OPEN_G if out_pose else 0, hc=T.OPEN_C if out_pose else 0, variant=variant)
            add((pose, role, variant), crew_hits(man, [(n, x) for n, x in Q.items() if bone(n) not in GUN]), 0)
            for el in (-8, 0, 15, 30, 45, 55, 65):
                G = rig.posed(P, el=el, variant=variant)
                add((pose, role, variant), crew_hits(man, [(n, x) for n, x in G.items() if bone(n) in GUN]), el)
        print('crew', name, 'done', flush=True)
    R['crew'] = [{'pose': k[0], 'role': k[1], 'variant': k[2], 'part': k[3], 'verts_inside': v['verts'], 'depth_m': round(v['depth'], 3),
                  'cut_tris': v['cut_tris'], 'elev': ranges(v['elev'], 20)} for k, v in sorted(res.items())]
    for r in R['crew']:
        if r['variant'] == 'stinger' or not r['part'].startswith(('half', 'floor', 'seat', 'panel', 'wall', 'lid', 'handle')):
            print('  CREW', r['pose'], r['role'], r['variant'], r['part'], 'v', r['verts_inside'], 'd', r['depth_m'], 'cut', r['cut_tris'], 'el', r['elev'])
    R['head_top'] = heads
    print('head top', heads)
    # сидящие против внутренних бортов по всем азимутам
    R['crew_walls'] = {}
    for name, man in CREW.items():
        if name.startswith('in|'):
            R['crew_walls'][name] = {}
            for SKIP_RIB, key in ((False, 'as_is'), (True, 'rib_trimmed')):
                d, az, p = outside_hull(man[0])
                R['crew_walls'][name][key] = {'through_m': round(d, 3), 'az': az, 'at': p}
            SKIP_RIB = False
    print('crew vs hull walls', R['crew_walls'])

old = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
old.update(R)
json.dump(old, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('written', out)
