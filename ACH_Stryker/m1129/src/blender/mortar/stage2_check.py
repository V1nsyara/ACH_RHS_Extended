# Этап 2: пересечения миномёта, круга, расчёта и створок M1129 в движении (BVH по треугольникам, без запаса).
# blender -b --factory-startup -P stage2_check.py -- <mortar.obj> <pivots.json> <корпус .obj> <образец hull.obj> <выход.json>
# Курс — направление ствола от носа, влево положительный (180 = назад).
import json, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motion as K

mortar_obj, pivots_json, hull_obj, ba_obj, out = sys.argv[sys.argv.index('--') + 1:][:5]
rig = K.Rig(mortar_obj, pivots_json)
P, M = rig.P, rig.M
part = lambda n: n.split('|')[-1]
pick = lambda *b: {n: M[n] for n in rig.bone(*b)}

raw = K.read(hull_obj, lambda n: 'muzzleflash' not in n)
hull = {}
for n, (v, t) in raw.items():                         # только то, что рядом с отсеком
    T = np.array(t)
    c = v[T]
    near = ((c[:, :, 0].min(1) < 2.2) & (c[:, :, 0].max(1) > -2.2) & (c[:, :, 1].max(1) > 0.6)
            & (c[:, :, 2].min(1) < 0.4) & (c[:, :, 2].max(1) > -4.2))
    if near.any():
        hull['корпус:' + n] = (v, [tuple(x) for x in T[near]])


def tree(meshes):
    verts, tris, owner = [], [], []
    for name, (v, t) in meshes.items():
        b = len(verts)
        verts.extend(Vector(p) for p in v)
        tris.extend(tuple(b + i for i in x) for x in t)
        owner.extend([name] * len(t))
    return BVHTree.FromPolygons(verts, tris, epsilon=0.0), owner, verts, tris


def hits(a, B):
    """пары (имя из a, имя из B); B — готовое дерево."""
    ta = tree(a)
    res = {}
    for i, j in ta[0].overlap(B[0]):
        res.setdefault((ta[1][i], B[1][j]), []).append(j)
    return res


def where(found, B):
    """для отчёта: центр задетых треугольников второй стороны по каждой паре."""
    res = {}
    for (a, b), js in found.items():
        pts = np.array([B[2][k] for j in set(js) for k in B[3][j]])
        res['%s / %s' % (part(a), part(b))] = [round(float(x), 2) for x in pts.mean(0)]
    return res


def spans(angles, step):
    """[0,3,6,30] -> '0–6, 30'."""
    a = sorted(angles)
    if not a:
        return ''
    res, s, p = [], a[0], a[0]
    for x in a[1:] + [None]:
        if x is not None and abs(x - p - step) < 1e-6:
            p = x
            continue
        res.append('%g' % s if s == p else '%g–%g' % (s, p))
        if x is not None:
            s = p = x
    return ', '.join(res)


R = {}
HEAD = list(range(0, 360, 3))
base = pick('mortar_base', 'hinge_base')
OPEN = P['hatch_open_deg']
world_open = tree({**hull, **base, **rig.hatches(OPEN)})
crew = rig.crew(ba_obj)
LO, HI = P['elevation_range']


def merge(store, found, B, angle):
    w = where(found, B)
    for k, c in w.items():
        e = store.setdefault(k, {'angles': [], 'at': c})
        e['angles'].append(angle)


def fold(store, step):
    return {k: {'углы': spans(e['angles'], step), 'место': e['at']} for k, e in sorted(store.items())}


# 1. круг (без качающейся части) против корпуса и раскрытых створок
st = {}
disc = pick('otocvez')
for h in HEAD:
    merge(st, hits(rig.turned(disc, h), world_open), world_open, h)
R['1_круг_против_корпуса'] = fold(st, 3)

# 2. ствол, люлька, прицел и опора против корпуса и раскрытых створок, по всем курсам
need, first, high = {}, {}, {}
ELS = [float(x) for x in range(40, 89)]
moving = {el: [rig.elevated(el), rig.elevated(el, P['recoil_travel'])] for el in ELS}
for h in HEAD:
    clear = None
    for el in sorted([e for e in ELS if e <= 70], reverse=True):
        m = rig.turned(moving[el][0], h)
        found = hits(m, world_open)
        if found:
            first[h] = {'возвышение': el, 'что': where(found, world_open)}
            break
        clear = el
    need[h] = clear
    for el in ELS:
        if el <= 70:
            continue
        found = hits(rig.turned(moving[el][0], h), world_open)
        if found:
            merge(high.setdefault(el, {}), found, world_open, h)
    for el in (LO, 55.0, 64.0, 75.0, HI):
        found = hits(rig.turned(moving[el][1], h), world_open)
        if found:
            merge(high.setdefault('откат %g' % el, {}), found, world_open, h)
worst = max(need.values())
R['2_ствол_против_корпуса'] = {
    'свободно по всему кругу с, град': worst,
    'нижняя свободная граница по курсам': {str(h): need[h] for h in range(0, 360, 15)},
    'что задевает первым': {str(h): first[h] for h in range(0, 360, 30) if h in first},
    'касания выше 70 и в откате': {str(k): fold(v, 3) for k, v in high.items()},
}
dist = {}
for el in (LO, 55.0, 64.0):
    best = (9.0, None, None)
    for h in HEAD:
        m = rig.turned({n: v for n, v in moving[el][0].items() if n.split('|')[0] in ('otochlaven', 'recoil')}, h)
        for n, (v, t) in m.items():
            for p in v:
                r = world_open[0].find_nearest(Vector(p), 0.5)
                if r[0] is not None and r[3] < best[0]:
                    best = (r[3], h, '%s / %s' % (part(n), part(world_open[1][r[2]])))
    dist['%g' % el] = {'зазор, м': round(best[0], 3), 'курс': best[1], 'пара': best[2]}
R['2_ствол_наименьший_зазор'] = dist

# 3. качающаяся часть против круга: постоянные пары — это шарниры, остальные — помехи
T = tree(disc)
pairs = {}
ELR = [float(x) for x in range(int(LO), int(HI) + 1)]
for el in ELR:
    for k in where(hits(moving[el][0], T), T):
        pairs.setdefault(k, []).append(el)
    for k in where(hits(moving[el][1], T), T):
        pairs.setdefault('откат: ' + k, []).append(el)
R['3_ствол_против_круга'] = {
    'постоянные (шарниры и посадки)': sorted(k for k, v in pairs.items() if len(v) == len(ELR)),
    'только в части диапазона': {k: spans(v, 1) for k, v in sorted(pairs.items()) if len(v) < len(ELR)},
}

# 4. створки на всём ходу
st = {}
solid = {**hull, **base}
S_ = tree(solid)
for deg in range(0, int(OPEN) + 1, 3):
    for side in ('hatch_l', 'hatch_r'):
        found = hits(rig.hatches(deg, (side,)), S_)
        # втулки на оси петель — посадка, не помеха
        found = {k: v for k, v in found.items() if not (part(k[0]).startswith(('hinge_', 'bracket', 'panel')) and part(k[1]).startswith(('hinge_rod', 'bracket')) and part(k[0]).startswith('hinge_'))}
        merge(st, found, S_, deg)
R['4_створки_против_корпуса'] = fold(st, 3)
a, b = rig.hatches(0, ('hatch_l',)), tree(rig.hatches(0, ('hatch_r',)))
R['4_створки_друг_о_друга_закрытые'] = sorted(where(hits(a, b), b))

# 5. походная копия: против корпуса и против створок на всём ходу
stow = pick('stowed')
R['5_походная_против_корпуса'] = where(hits(stow, S_), S_)
SW = tree(stow)
st = {}
for deg in range(0, int(OPEN) + 1, 3):
    merge(st, hits(rig.hatches(deg), SW), SW, deg)
R['5_створки_против_походной'] = fold(st, 3)
top = max(float(M[n][0][:, 1].max()) for n in stow)
R['5_походная_верх'] = {'y': round(top, 3), 'низ закрытой створки': 2.131}
R['5_походная_вылет'] = {'z_min': round(min(float(M[n][0][:, 2].min()) for n in stow), 3)}

# 6. стоящий расчёт (фигуры образца, увеличенные до роста Армы)
for who, mesh in crew.items():
    st = {}
    for h in HEAD:
        merge(st, hits(rig.turned({who: mesh}, h), world_open), world_open, h)
    R['6_%s_против_корпуса' % who] = fold(st, 3)
    v = mesh[0]
    r = np.hypot(v[:, 0] - rig.axis[0], v[:, 2] - rig.axis[2])
    R['6_%s_размеры' % who] = {'макушка y': round(float(v[:, 1].max()), 3), 'над рамкой, м': round(float(v[:, 1].max()) - 2.128, 3),
                              'радиус до y 2,13': round(float(r[v[:, 1] < 2.13].max()), 3), 'радиус всего': round(float(r.max()), 3)}
    C = tree({who: mesh})
    st = {}
    for el in ELR:
        merge(st, hits(moving[el][0], C), C, el)
    R['6_%s_против_ствола' % who] = {k: v_['углы'] for k, v_ in fold(st, 1).items()}
    body = (mesh[0], [t for t in mesh[1] if mesh[0][list(t), 1].min() > (P['disc_top'] if who == 'gunner' else P['step_top']) + 0.06])
    R['6_%s_против_круга_выше_щиколоток' % who] = sorted(where(hits({who: body}, T), T))
# туловище и ноги без рук: руки позируются на этапе 5, а корпус тела должен помещаться уже сейчас
for who, mesh in rig.crew(ba_obj, skip='Hand|ForeArm').items():
    C = tree({who: mesh})
    st = {}
    for el in ELR:
        merge(st, hits(moving[el][0], C), C, el)
    R['6_%s_туловище_и_ноги_против_ствола' % who] = {k: v_['углы'] for k, v_ in fold(st, 1).items()}
g, l = crew['gunner'], tree({'loader': crew['loader']})
R['6_наводчик_против_заряжающего'] = sorted(where(hits({'gunner': g}, l), l))

json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1))
print('CHECK DONE')
