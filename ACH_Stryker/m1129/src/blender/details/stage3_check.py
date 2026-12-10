# Этап 3: проверки новых деталей (BVH по треугольникам, без запаса): замкнутость, боеукладка, дымы, кронштейн M240B
# на всём повороте против корпуса, крышек люков, створок, расчёта и миномёта. Проверки миномёта и створок — stage2_check.py.
# blender -b --factory-startup -P stage3_check.py -- <mortar.obj> <pivots.json> <папка details> <корпус без крышек.obj>
#   <крышки.obj> <пулемёт RHS.obj> <образец hull.obj> <выход.json>
import math, os, sys
import json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene as C
K = C.K

mortar_obj, pivots_json, details_dir, hull_obj, lids_obj, gun_obj, ba_obj, out = sys.argv[sys.argv.index('--') + 1:][:8]
rig = K.Rig(mortar_obj, pivots_json)
P, M = rig.P, rig.M
D = C.Details(details_dir, gun_obj)
part = lambda n: n.split('|')[-1]
OPEN = P['hatch_open_deg']
LO, HI = P['elevation_range']
R = {}


def pick(*b):
    return {n: M[n] for n in rig.bone(*b)}


def near(meshes, lo, hi, prefix=''):
    res = {}
    for n, (v, t) in meshes.items():
        T = np.array(t)
        c = v[T]
        ok = np.ones(len(T), bool)
        for k in range(3):
            ok &= (c[:, :, k].max(1) > lo[k]) & (c[:, :, k].min(1) < hi[k])
        if ok.any():
            res[prefix + n] = (v, [tuple(x) for x in T[ok]])
    return res


def tree(meshes):
    verts, tris, owner = [], [], []
    for name, (v, t) in meshes.items():
        b = len(verts)
        verts.extend(Vector(p) for p in v)
        tris.extend(tuple(b + i for i in x) for x in t)
        owner.extend([name] * len(t))
    return BVHTree.FromPolygons(verts, tris, epsilon=0.0), owner, verts, tris


def hits(a, B):
    if not a:
        return {}
    ta = tree(a)
    res = {}
    for i, j in ta[0].overlap(B[0]):
        res.setdefault((ta[1][i], B[1][j]), []).append(j)
    return res


def where(found, B):
    res = {}
    for (a, b), js in found.items():
        pts = np.array([B[2][k] for j in set(js) for k in B[3][j]])
        res['%s / %s' % (part(a), part(b))] = [round(float(x), 2) for x in pts.mean(0)]
    return res


def spans(angles, step):
    a = sorted(set(angles))
    if not a:
        return ''
    res, s, p = [], a[0], a[0]
    for x in a[1:] + [None]:
        if x is not None and abs(x - p - step) < 1e-6:
            p = x
            continue
        res.append('%g' % s if s == p else '%g…%g' % (s, p))
        if x is not None:
            s = p = x
    return ', '.join(res)


# ---------- 1. замкнутость: каждое ребро ровно у двух граней ----------
def open_objects(meshes):
    bad = []
    for n, (v, t) in meshes.items():
        key, ids = {}, []
        for p in np.round(v, 5):
            ids.append(key.setdefault(tuple(p), len(key)))
        edges = {}
        for tri in t:
            q = [ids[i] for i in tri]
            if len(set(q)) < 3:
                continue
            for i in range(3):
                e = (q[i], q[(i + 1) % 3])
                edges[e] = edges.get(e, 0) + 1
        if any(edges.get((b, a), 0) != c for (a, b), c in edges.items()):
            bad.append(n)
    return bad


R['1_замкнутость'] = {k: {'тел': len(v), 'незамкнутых': open_objects(v)} for k, v in (('миномёт', M), ('крыша', D.roof), ('боеукладка', D.stow))}

# ---------- общее окружение ----------
hull_all = K.read(hull_obj)
hull = near(hull_all, (-2.3, 0.5, -4.2), (2.3, 4.2, 2.8), 'корпус:')
HT = tree(hull)
crew = rig.crew(ba_obj)
HEAD = list(range(0, 360, 3))

# ---------- 2. неподвижные новые узлы: на чём стоят ----------
statics = {**D.stow, **D.bone('smoke'), **D.bone('mg_rail')}
found = hits(statics, HT)
touch = {}
for (a, b), js in found.items():
    pts = np.array([HT[2][k] for j in set(js) for k in HT[3][j]])
    touch.setdefault(part(a), []).append([round(float(x), 2) for x in pts.mean(0)])
R['2_касания_с_корпусом'] = {k: v[0] for k, v in sorted(touch.items())}

# мины: ни друг с другом, ни с чужими деталями, ни с корпусом
groups = {}
for n, m in D.stow.items():
    p = part(n)
    if p.startswith('round_'):
        groups.setdefault(p.split('_')[0] + '_' + p.split('_')[1], {})[n] = m
other = {n: m for n, m in D.stow.items() if not part(n).startswith('round_')}
OT = tree(other)
bad = {}
names = sorted(groups)
trees = {k: tree(groups[k]) for k in names}
for i, k in enumerate(names):
    for kk, v in where(hits(groups[k], OT), OT).items():
        bad[kk] = v
    for kk, v in where(hits(groups[k], HT), HT).items():
        bad[kk] = v
    for l in names[i + 1:]:
        for kk, v in where(hits(groups[k], trees[l]), trees[l]).items():
            bad[kk] = v
R['3_мины'] = {'всего': len(names), 'пересечения': bad}

# ---------- 4. боеукладка в движениях ----------
ST = tree(D.stow)
res = {}
res['походная копия'] = where(hits(pick('stowed'), ST), ST)
st = []
for deg in range(0, int(OPEN) + 1, 3):
    if hits(rig.hatches(deg), ST):
        st.append(deg)
res['створки 0…135'] = spans(st, 3)
st = []
for h in HEAD:
    if hits(rig.turned(pick('otocvez'), h), ST):
        st.append(h)
res['круг, все курсы'] = spans(st, 3)
st = {}
for el in (LO, 55.0, 64.0, 75.0, HI):
    for rec in (0.0, P['recoil_travel']):
        m = rig.elevated(el, rec)
        a = [h for h in HEAD if hits(rig.turned(m, h), ST)]
        if a:
            st['%g%s' % (el, ' откат' if rec else '')] = spans(a, 3)
res['ствол, люлька, прицел, опора'] = st
for who, mesh in crew.items():
    a = [h for h in HEAD if hits(rig.turned({who: mesh}, h), ST)]
    res['расчёт стоя: ' + who] = spans(a, 3)
res['основание круга'] = where(hits(pick('mortar_base'), ST), ST)
v = np.vstack([m[0] for m in D.stow.values()])
rad = np.hypot(v[:, 0] - rig.axis[0], v[:, 2] - rig.axis[2])
res['запас'] = {'ближайшая точка до оси круга, м': round(float(rad.min()), 3), 'круг R': 0.68, 'расчёт стоя до': 0.707,
                'передний край (скамьи начинаются с z -1,30)': round(float(v[:, 2].max()), 3), 'верх, y': round(float(v[:, 1].max()), 3)}
R['4_боеукладка'] = res

# ---------- 5. неподвижные узлы крыши против створок ----------
SR = tree({**D.bone('smoke'), **D.bone('mg_rail')})
st = [deg for deg in range(0, int(OPEN) + 1, 3) if hits(rig.hatches(deg), SR)]
R['5_створки_против_рельса_и_дымов'] = spans(st, 3)

# ---------- 6. кронштейн M240B ----------
AZ = list(range(-180, 181, 3))
ELS = list(range(-20, 41, 5))
cmd_open = C.lids(lids_obj, {'rhs|hatch_commander': 120.0})
cmd_lid = {k: v for k, v in cmd_open.items() if 'commander' in k}
front_open = {k: v for k, v in C.lids(lids_obj, {'rhs|hatch_front': 90.0}).items() if 'front' in k}
front_shut = {k: v for k, v in C.lids(lids_obj, {}).items() if 'front' in k}
flaps_moving = {}
for deg in range(0, int(OPEN) + 1, 9):
    for n, m in rig.hatches(deg).items():
        flaps_moving['%s@%d' % (n, deg)] = m
crew_any = {}
for h in range(0, 360, 12):
    for who, m in rig.turned(crew, h).items():
        crew_any['%s@%d' % (who, h)] = m
barrel_any = {}
for el in (LO, 55.0, 64.0, 75.0, HI):
    mm = {n: m for n, m in rig.elevated(el).items() if n.split('|')[0] in ('otochlaven', 'recoil')}
    for h in range(0, 360, 12):
        for n, m in rig.turned(mm, h).items():
            barrel_any['%s@%d/%g' % (n, h, el)] = m
mg_hull = near(hull_all, (-2.3, 1.9, -2.6), (1.3, 3.8, 1.2), 'корпус:')
TARGETS = {
    'корпус': tree(mg_hull),
    'крышка командира открыта': tree(cmd_lid),
    'левый люк закрыт': tree(front_shut),
    'левый люк открыт': tree(front_open),
    'створки раскрыты': tree({**rig.hatches(OPEN), **pick('hinge_base')}),
    'створки в ходу': tree(flaps_moving),
    'расчёт, миномёт назад': tree(rig.turned(crew, 180)),
    'расчёт, любой курс': tree(crew_any),
    'ствол и люлька, любой курс': tree(barrel_any),
    'дымы и рельс': tree({**D.bone('smoke'), **D.bone('mg_rail')}),
}
# башмак ездит по рельсу и верху подковы: эти пары — посадка
seat = lambda a, b: part(a).startswith('shoe') and (b.startswith('корпус:') or part(b).startswith(('ring_', 'bolt_rail')))
hit = {k: {el: [] for el in ELS} for k in TARGETS}
what = {k: {} for k in TARGETS}
turret = D.bone('mg_turret')


def names_of(T):
    """имена целей без пометки положения и номер имени у каждого треугольника — чтобы не перебирать пары в Python."""
    short = [part(n).split('@')[0] if not n.startswith('корпус:') else n for n in T[1]]
    names = sorted(set(short))
    index = {n: i for i, n in enumerate(names)}
    return names, np.array([index[n] for n in short])


TN = {k: names_of(T) for k, T in TARGETS.items()}


def pairs(ta, k):
    """пары имён (своё, цель) для готового дерева ta против цели k."""
    ov = ta[0].overlap(TARGETS[k][0])
    if not ov:
        return set()
    names, ids = TN[k]
    a, an = ta[1]
    ij = np.array(ov)
    codes = np.unique(an[ij[:, 0]] * len(names) + ids[ij[:, 1]])
    return {(a[c // len(names)], names[c % len(names)]) for c in codes}


def moving_tree(meshes):
    t = tree(meshes)
    short = [part(n) for n in t[1]]
    names = sorted(set(short))
    index = {n: i for i, n in enumerate(names)}
    return t[0], (names, np.array([index[n] for n in short]))


rest = {el: D.mg_moving(el) for el in ELS}
for az in AZ:
    ta = moving_tree(D.turn(turret, az))
    still = {k: {p for p in pairs(ta, k) if not (seat(*p) and abs(az) <= 108)} for k in TARGETS}
    for el in ELS:
        mv = moving_tree(D.turn(rest[el], az))
        for k in TARGETS:
            found = still[k] | pairs(mv, k)
            if found:
                hit[k][el].append(az)
                for a, b in found:
                    what[k].setdefault('%s / %s' % (a, b.split(':')[-1].split('|')[-1]), set()).add(az)
    if az % 30 == 0:
        print('mg az', az, flush=True)
R['6_пулемёт_задевает_курсы'] = {k: {str(el): spans(v[el], 3) for el in ELS if v[el]} for k, v in hit.items()}
R['6_пулемёт_что_задевает'] = {k: {p: spans(a, 3) for p, a in sorted(v.items())} for k, v in what.items() if v}


def arc(keys, el):
    """свободная дуга вокруг курса 0."""
    busy = set()
    for k in keys:
        busy |= set(hit[k][el])
    if 0 in busy:
        return None
    lo = 0
    while lo - 3 >= -180 and lo - 3 not in busy:
        lo -= 3
    hi = 0
    while hi + 3 <= 180 and hi + 3 not in busy:
        hi += 3
    return [lo, hi]


SCEN = {
    'расчёт стоя на любом курсе, левый люк закрыт': ['корпус', 'крышка командира открыта', 'левый люк закрыт', 'створки раскрыты', 'расчёт, любой курс', 'ствол и люлька, любой курс', 'дымы и рельс'],
    'то же, левый люк открыт': ['корпус', 'крышка командира открыта', 'левый люк открыт', 'створки раскрыты', 'расчёт, любой курс', 'ствол и люлька, любой курс', 'дымы и рельс'],
    'только машина (без расчёта и миномёта)': ['корпус', 'крышка командира открыта', 'левый люк закрыт', 'створки раскрыты', 'дымы и рельс'],
}
R['6_пулемёт_свободная_дуга'] = {s: {str(el): arc(keys, el) for el in ELS} for s, keys in SCEN.items()}

# качающееся против своего кронштейна (кроме штифта и посадки в вилке)
self_hits = {}
TB = tree(turret)
for el in range(-25, 46):
    f = {p: j for p, j in hits(D.mg_moving(el), TB).items() if not part(p[1]).startswith('yoke_pin')}
    for p in f:
        self_hits.setdefault('%s / %s' % (part(p[0]), part(p[1])), []).append(el)
R['6_качающееся_против_кронштейна_углы'] = {k: spans(v, 1) for k, v in sorted(self_hits.items())}

# ---------- 7. дымы: лучи из труб ----------
solid = {**near(hull_all, (-3, 1.0, -4.5), (3, 6, 5), 'корпус:'), **D.bone('smoke', 'mg_rail')}
variants = {
    'всё закрыто': {**solid, **C.lids(lids_obj, {}), **rig.hatches(0)},
    'всё открыто': {**solid, **C.lids(lids_obj), **rig.hatches(OPEN)},
}
VT = {k: tree(v) for k, v in variants.items()}
mg_az = {az: tree(D.mg(az, 0)) for az in range(-108, 109, 4)}
rows = []
for s in D.P['smoke']:
    d = Vector(s['dir'])
    u = d.orthogonal().normalized()
    w = d.cross(u)
    m = Vector(s['muzzle'])
    rays = [m + d * 0.004] + [m + d * 0.004 + (u * math.cos(a) + w * math.sin(a)) * 0.033 for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    row = {'труба': '%s%d' % (s['side'], s['n'])}
    for k, T in VT.items():
        blocked = []
        for o in rays:
            r = T[0].ray_cast(o, d, 40.0)
            if r[0] is not None:
                blocked.append('%s %.2f м' % (part(T[1][r[2]]), r[3]))
        row[k] = blocked[:2]
    row['пулемёт на пути при курсах'] = spans([az for az, T in mg_az.items() if any(T[0].ray_cast(o, d, 8.0)[0] is not None for o in rays)], 4)
    rows.append(row)
R['7_дымы'] = rows

json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1)[:20000])
print('CHECK3 DONE')
