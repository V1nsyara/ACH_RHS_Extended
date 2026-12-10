# Этап 3: все проверки этапа 2 уже с деталями и на корпусе этапа 3 (с настоящим вырезом, без отбрасывания палубы расчётом).
# blender -b --factory-startup -P stage3_check.py -- <turret.obj> <hull res1.obj> <hull view gunner.obj> <crew.obj> <выход.json> [разделы]
# Разделы: closed hull rule self hatch crew compartment coverage (последнему нужен ещё LAV_BA=<папка ba>).
import json, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
import rig, turret as T

args = sys.argv[sys.argv.index('--') + 1:]
turret_obj, hull_obj, vg_obj, crew_obj, out = args[:5]
todo = args[5:] or ['closed', 'hull', 'rule', 'self', 'hatch', 'crew', 'compartment']
P = rig.read_obj(turret_obj)
CREW = rig.read_obj(crew_obj)
AX = np.array((T.AXIS[0], 0.0, T.AXIS[1]))
VARIANTS = ('stinger', 'hydra')
ELS = [-8, -4, 0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 53, 56, 59, 62, 65]
LIDS = ('hatch_gunner', 'hatch_commander')
R = {}


def bone(n):
    return n.split('|')[0]


def short(n):
    return n.split('|', 1)[1]


def is_gun(b):
    return b in ('otochlaven', 'ad_barrels', 'ad_link', 'ad_rod') or rig.is_gun_tube(b)


def is_static(b):
    return b == 'otocvez' or b.startswith('aerial')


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


def ranges(vals, step):
    vals = sorted(set(vals))
    o = []
    for a in vals:
        if o and a - o[-1][1] <= step:
            o[-1][1] = a
        else:
            o.append([a, a])
    return ', '.join('%g' % a if a == b else '%g..%g' % (a, b) for a, b in o)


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



def seen_from_turret(path):
    """грани корпуса, которые видны вместе с башней: всё выше палубы и внутренняя обшивка (текстуры lav_int).
    Наружная обшивка ниже палубы изнутри не видна (изнутри отсекается) и лежит за стенками отделения."""
    v, faces, name, mat = [], {}, '', ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('usemtl '):
            mat = line.split()[1].lower()
        elif line.startswith('f '):
            fc = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            if 'int' in mat or max(v[i][1] for i in fc) > 2.03:
                faces.setdefault(name, []).append(fc)
    v = np.array(v)
    return {n: (v, f) for n, f in faces.items()}


hull = rig.read_obj(hull_obj)
HV, HF, HO, HT = merge(list(seen_from_turret(hull_obj).items()))

# ---------- вращающееся против корпуса: все азимуты и возвышения, крышки закрыты и открыты, выше и ниже палубы ----------
if 'hull' in todo:
    res, where = {}, {}

    def sweep(items, key, el):
        for az in range(0, 360, 3):
            V, F, O, tree = merge([(n, (rig.traverse(v, az), f)) for n, (v, f) in items])
            for i, j in tree.overlap(HT):
                res.setdefault(key + (short(O[i]), HO[j]), {}).setdefault(el, set()).add(az)
                where.setdefault(short(O[i]), np.round(HV[list(HF[j])].mean(0), 3).tolist())

    for variant in VARIANTS:
        Q = rig.posed(P, variant=variant)
        sweep([(n, x) for n, x in Q.items() if not is_gun(bone(n))], (variant, 'closed'), 0)
        for el in ELS:
            Q = rig.posed(P, el=el, variant=variant)
            sweep([(n, x) for n, x in Q.items() if is_gun(bone(n))], (variant, 'closed'), el)
        Q = rig.posed(P, hg=T.OPEN_G, hc=T.OPEN_C, variant=variant)
        sweep([(n, x) for n, x in Q.items() if bone(n) in LIDS], (variant, 'open'), 0)
        print('hull', variant, 'done', flush=True)
    R['hull'] = [{'variant': k[0], 'lids': k[1], 'part': k[2], 'hull': k[3], 'elev': ranges(list(d), 6),
                  'azimuths': ranges([a for s in d.values() for a in s], 3)} for k, d in res.items()]
    for r in R['hull']:
        r['near'] = where.get(r['part'])
    print('hull hits', len(R['hull']))
    for r in R['hull'][:80]:
        print('  HIT', r)

# ---------- правило «вне круга погона выше 2,16» ----------
if 'rule' in todo:
    worst = {}
    radius = 0.0
    for variant in VARIANTS:
        for el in range(-8, 66):
            Q = rig.posed(P, el=el, variant=variant)
            for n, (v, f) in Q.items():
                rad = np.hypot(v[:, 0] - AX[0], v[:, 2] - AX[2])
                radius = max(radius, float(rad.max()))
                far = rad > 1.0
                if far.any():
                    y = float(v[far, 1].min())
                    if y < worst.get(bone(n), (9,))[0]:
                        worst[bone(n)] = (y, short(n), el)
    R['rule'] = {k: {'y_min': round(v[0], 3), 'part': v[1], 'elev': v[2]} for k, v in sorted(worst.items(), key=lambda x: x[1][0])}
    R['rule_min'] = min(v[0] for v in worst.values())
    R['radius_max'] = round(radius, 3)
    print('rule min', R['rule_min'], 'radius', R['radius_max'])
    for k, v in list(R['rule'].items())[:6]:
        print('  ', k, v)

# ---------- подвижное против неподвижного внутри башни ----------
# соосные соединения: касание задумано
ALLOWED = [('pivot_trunnion', ('half_left', 'half_right', 'wall_g', 'wall_c', 'pan', 'cover_front', 'pivot_housing_r', 'wall_top_g', 'wall_top_c')),
           ('pivot_drum', ('pivot_disc', 'half_right')),
           ('pivot_disc', ('pivot_drum',)),
           ('pivot_link_r', ('half_right', 'wall_c', 'cover_front', 'wall_top_c')),
           ('pivot_link_l', ('half_left', 'wall_g', 'cover_front', 'wall_top_g')),
           ('pivot_rod_pin', ('rod_r', 'rod_l'))]


def allowed(a, b):
    for k, others in ALLOWED:
        if (a == k and b in others) or (b == k and a in others):
            return True
    return a.startswith('pivot_') and b.startswith('pivot_')


def cross(A, B, store, el, key):
    if not A or not B:
        return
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
            gun = [(n, x) for n, x in Q.items() if is_gun(bone(n))]
            static = [(n, x) for n, x in Q.items() if is_static(bone(n))]
            cross(gun, static, st, el, (variant, 'static'))
            body = [(n, x) for n, x in gun if bone(n) not in ('ad_link', 'ad_rod')]
            cross([(n, x) for n, x in gun if bone(n) == 'ad_link'], body, st, el, (variant, 'link'))
            cross([(n, x) for n, x in gun if bone(n) == 'ad_rod'], body, st, el, (variant, 'rod'))
        print('self', variant, 'done', flush=True)
    R['self'] = [{'variant': k[0], 'group': k[1], 'moving': k[2], 'against': k[3], 'elev': ranges(v, 1)} for k, v in sorted(st.items())]
    print('self hits', len(R['self']))
    for r in R['self'][:80]:
        print('  HIT', r['variant'], r['group'], r['moving'], 'x', r['against'], 'el', r['elev'])

if 'hatch' in todo:
    st = {}
    for variant in VARIANTS:
        for lid, full in (('hatch_gunner', T.OPEN_G), ('hatch_commander', T.OPEN_C)):
            for k in range(0, 31):
                a = full * k / 30
                Q = rig.posed(P, hg=a if lid == 'hatch_gunner' else 0, hc=a if lid == 'hatch_commander' else 0, variant=variant)
                L = [(n, x) for n, x in Q.items() if bone(n) == lid]
                static = [(n, x) for n, x in Q.items() if is_static(bone(n)) and not short(n).startswith(('pivot_hinge', 'coaming'))]
                cross(L, static, st, round(a), (variant, lid, 'static'))
            opened = [(n, x) for n, x in rig.posed(P, hg=T.OPEN_G, hc=T.OPEN_C, variant=variant).items() if bone(n) == lid]
            closed = [(n, x) for n, x in rig.posed(P, variant=variant).items() if bone(n) == lid]
            for el in range(-8, 66):
                gun = [(n, x) for n, x in rig.posed(P, el=el, variant=variant).items() if is_gun(bone(n))]
                cross(opened, gun, st, el, (variant, lid, 'gun, open'))
                cross(closed, gun, st, el, (variant, lid, 'gun, closed'))
        print('hatch', variant, 'done', flush=True)
    R['hatch'] = [{'variant': k[0], 'lid': k[1], 'group': k[2], 'part': k[3], 'against': k[4], 'at_deg': ranges(v, 4)} for k, v in sorted(st.items())]
    print('hatch hits', len(R['hatch']))
    for r in R['hatch'][:60]:
        print('  HIT', r)
    lid = rig.posed(P, hg=T.OPEN_G)['hatch_gunner|lid_gunner'][0]
    R['gaps'] = {}
    for variant in VARIANTS:
        Q = rig.posed(P, hg=T.OPEN_G, variant=variant)
        L = np.concatenate([v for n, (v, f) in Q.items() if bone(n) == 'hatch_gunner'])
        pre = 'st_' if variant == 'stinger' else 'hy_'
        top = np.concatenate([v for n, (v, f) in Q.items() if short(n).startswith(pre) and is_gun(bone(n))])
        R['gaps']['открытая крышка наводчика до верхнего блока, ' + variant] = round(float(L[:, 0].min() - top[:, 0].max()), 3)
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
    mv, mf = man
    mt = bvh(mv, mf)
    o = {}
    for n, (v, f) in body_items:
        lo, hi = v.min(0), v.max(0)
        if np.any(lo > mv.max(0) + 0.002) or np.any(hi < mv.min(0) - 0.002):
            continue
        pts = mv[np.all((mv > lo - 0.002) & (mv < hi + 0.002), axis=1)]
        t = bvh(v, f)
        deep, cnt = 0.0, 0
        for p in pts:
            if inside_body(t, p):
                cnt += 1
                deep = max(deep, t.find_nearest(Vector(p))[3])
        cut = len(mt.overlap(t))
        if cnt or cut:
            o[short(n)] = (cnt, deep, cut)
    return o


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
            add((pose, role, variant), crew_hits(man, [(n, x) for n, x in Q.items() if not is_gun(bone(n))]), 0)
            for el in (-8, 0, 15, 30, 45, 55, 65):
                G = rig.posed(P, el=el, variant=variant)
                add((pose, role, variant), crew_hits(man, [(n, x) for n, x in G.items() if is_gun(bone(n))]), el)
        print('crew', name, 'done', flush=True)
    R['crew'] = [{'pose': k[0], 'role': k[1], 'variant': k[2], 'part': k[3], 'verts_inside': v['verts'], 'depth_m': round(v['depth'], 3),
                  'cut_tris': v['cut_tris'], 'elev': ranges(v['elev'], 20)} for k, v in sorted(res.items())]
    for r in R['crew']:
        if r['variant'] == 'stinger':
            print('  CREW', r['pose'], r['role'], r['part'], 'v', r['verts_inside'], 'd', r['depth_m'], 'cut', r['cut_tris'])
    R['crew_max_depth_m'] = max((r['depth_m'] for r in R['crew']), default=0)
    R['head_top'] = heads
    print('max depth', R['crew_max_depth_m'], 'head top', heads)

# ---------- сидящие и корзины против отделения корпуса по всем азимутам ----------
if 'compartment' in todo:
    R['compartment'] = {}
    below = [(n, x) for n, x in rig.posed(P, variant='stinger').items() if x[0][:, 1].min() < 2.04 and not is_gun(bone(n))]
    sets = {'башня (неподвижные относительно неё части)': below,
            'сидящие': [(n, CREW[n]) for n in CREW if n.startswith('in|')],
            'высунувшиеся': [(n, CREW[n]) for n in CREW if not n.startswith('in|')]}
    for el in (-8, 65):
        sets['орудие и пусковые, %d°' % el] = [(n, x) for n, x in rig.posed(P, el=el, variant='stinger').items()
                                               if x[0][:, 1].min() < 2.3 and is_gun(bone(n))]
    for lod, path in (('res 1', hull_obj), ('View Gunner', vg_obj)):
        V2, F2, O2, T2 = merge(list(seen_from_turret(path).items()))
        for label, items in sets.items():
            if not items:
                continue
            hits, spot = {}, {}
            for az in range(0, 360, 3):
                V, F, O, tree = merge([(n, (rig.traverse(v, az), f)) for n, (v, f) in items])
                for i, j in tree.overlap(T2):
                    hits.setdefault(O[i], set()).add(az)
                    spot.setdefault(O[i], np.round(V2[list(F2[j])].mean(0), 3).tolist())
            R['compartment']['%s: %s' % (lod, label)] = {k.split('|', 1)[1] if k.startswith('o') else k: ranges(v, 3) for k, v in hits.items()}
            print('compartment', lod, label, 'hits', len(hits), [(k, spot[k]) for k in list(hits)[:14]], flush=True)

# ---------- ничего ли не пропущено: точки поверхности образца без нашей геометрии рядом ----------
if 'coverage' in todo:
    import ref_ba as ref
    ba = os.environ['LAV_BA']
    rng = np.random.default_rng(1)
    R['coverage'] = {}
    for variant in VARIANTS:
        Q = rig.posed(P, variant=variant)
        V, F, O, tree = merge(list(Q.items()))
        v, objs = ref.load(ba, 'turret_' + variant)
        rows = []
        for (m, b), f in objs.items():
            if m.startswith('lod'):
                continue
            launcher = b in ('Stinger', 'M261') or m == '8Stinger'                    # пусковые у нас на FWD впереди образца
            vv = v + np.array((0.0, 0.0, T.FWD)) if launcher else v
            for k, c in enumerate(ref.components(v, f)):
                pts = []
                for t in tris(c):
                    a, bb, cc = vv[list(t)]
                    area = np.linalg.norm(np.cross(bb - a, cc - a)) / 2
                    for _ in range(max(1, int(area / 0.0006))):
                        r1, r2 = math.sqrt(rng.random()), rng.random()
                        pts.append(a * (1 - r1) + bb * (r1 * (1 - r2)) + cc * (r1 * r2))
                pts = np.array(pts)
                d = np.array([tree.find_nearest(Vector(p))[3] for p in pts])
                used = sorted({i for x in c for i in x})
                lo, hi = vv[used].min(0), vv[used].max(0)
                far = float((d > 0.045).mean())
                if far > 0.35:
                    rows.append({'mesh': b, 'piece': k, 'uncovered': round(far, 2), 'median_m': round(float(np.median(d)), 3),
                                 'x': [round(float(lo[0]), 3), round(float(hi[0]), 3)], 'y': [round(float(lo[1]), 3), round(float(hi[1]), 3)],
                                 'z': [round(float(lo[2]), 3), round(float(hi[2]), 3)]})
        rows.sort(key=lambda r: -r['median_m'])
        R['coverage'][variant] = rows
        print('coverage', variant, 'pieces with >35% far:', len(rows))
        for r in rows:
            print('  ', r)

old = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
old.update(R)
json.dump(old, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('written', out)
