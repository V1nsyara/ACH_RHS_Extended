# Этап 5: пересечения салона. Корзина против корпуса по кругу, экипаж против салона и башни, лоток орудия.
# blender -b --factory-startup -P stage5_check.py -- <turret.obj> <pivots.json> <interior.obj> <салон View Cargo.obj>
#         <men_in.obj> <men_out.obj> <M2.obj> <выход.json>
# Пересечения треугольников (BVH) без запаса. Углы: + влево / вверх.
import json, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

turret_obj, pivots_json, int_obj, hull_obj, men_in, men_out, m2_obj, out = sys.argv[sys.argv.index('--') + 1:][:8]
P = json.load(open(pivots_json, encoding='utf-8'))
AX, TR, CM = (np.array(P[k]) for k in ('turret_axis', 'trunnion', 'cmdr_axis'))


def read(path, keep=lambda n: True):
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f ') and keep(name):
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            objs.setdefault(name, []).extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
    V = np.array(v)
    res = {}
    for n, tris in objs.items():
        used = sorted({i for t in tris for i in t})
        remap = {i: k for k, i in enumerate(used)}
        res[n] = (V[used], [tuple(remap[i] for i in t) for t in tris])
    return res


def tree(meshes):
    verts, tris, owner = [], [], []
    for name, (v, t) in meshes:
        b = len(verts)
        verts.extend(Vector(p) for p in v)
        tris.extend(tuple(b + i for i in x) for x in t)
        owner.extend([name] * len(t))
    return BVHTree.FromPolygons(verts, tris, epsilon=0.0), owner


def yaw(v, c, deg):
    a = math.radians(deg)
    q = v - c
    return np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], q[:, 2] * math.cos(a) - q[:, 0] * math.sin(a)], 1) + c


def pitch(v, c, deg):
    a = math.radians(deg)
    q = v - c
    return np.stack([q[:, 0], q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)], 1) + c


T = read(turret_obj)
for n, (v, t) in read(m2_obj).items():
    T['cmdr_gun|m2_rhs'] = (v + np.array(P['m2_rhs']['offset']), t)
I = read(int_obj)
H = read(hull_obj, lambda n: 'muzzleflash' not in n)
moved = {n: m for n, m in H.items() if n.endswith('|otocvez')}            # перенесённые детали RHS
static = {n: m for n, m in H.items() if n not in moved}
static.update({n: m for n, m in I.items() if n.startswith('korba|')})
ROT = {n: m for n, m in I.items() if n.startswith('otocvez|')}
ROT.update({'otocvez|rhs': m for m in moved.values()})
MI, MO = read(men_in), read(men_out)
bone = lambda n: n.split('|')[0]
part = lambda n: n.split('|')[-1]
R = {}


def pairs(a, b, where=None):
    ta, oa = tree(a)
    tb, ob = b
    res = {}
    for i, j in ta.overlap(tb):
        key = '%s / %s' % (part(oa[i]), part(ob[j]))
        res[key] = res.get(key, 0) + 1
        if where is not None and key not in where:
            where[key] = [round(float(c), 2) for c in STC[j]] if tb is ST[0] else None
    return res


ST = tree(static.items())
STC = [np.mean([m[0][list(t)] for t in [tri]][0], 0) for _, m in static.items() for tri in m[1]]       # центры граней неподвижного
# 1. корзина башни (вращающийся салон) против неподвижного салона и корпуса по кругу
where = {}
hit = {}
for az in range(0, 360, 5):
    for k in pairs([(n, (yaw(v, AX, az), t)) for n, (v, t) in ROT.items()], ST, where):
        hit.setdefault(k, []).append(az)
R['basket_vs_hull'] = {k: [v[0], v[-1], len(v), where[k]] for k, v in sorted(hit.items())}
# 2. наводчик и командир против неподвижного, пока башня вращается
for state, men in (('in', MI), ('out', MO)):
    for who in ('gunner', 'commander'):
        hit = {}
        v, t = men[who]
        loc = {}
        for az in range(0, 360, 5):
            for k in pairs([(who, (yaw(v, AX, az), t))], ST, loc):
                hit.setdefault(k.split(' / ')[1], []).append(az)
        R['%s_%s_vs_hull' % (who, state)] = {k: [x[0], x[-1], len(x), [w for n, w in loc.items() if n.endswith('/ ' + k)][:6]] for k, x in sorted(hit.items())}
# 3. экипаж против вращающегося салона и своей башни (при нуле), крышки люков — отдельно
turret_still = {n: m for n, m in T.items() if bone(n) in ('otocvez', 'otochlaven', 'recoil')}
near = tree(list(ROT.items()) + list(turret_still.items()))
for state, men in (('in', MI), ('out', MO)):
    for who in ('gunner', 'commander'):
        R['%s_%s_vs_own' % (who, state)] = pairs([(who, men[who])], near)
R['driver_in_vs_hull'] = pairs([('driver', MI['driver'])], ST)
# 4. командир поворачивается с пулемётом относительно корзины и башни
v, t = MI['commander']
hit = {}
for az in range(-150, 10, 3):
    for k in pairs([('commander', (yaw(v, CM, az), t))], near):
        hit.setdefault(k.split(' / ')[1], []).append(az)
R['commander_turn'] = {k: [x[0], x[-1], len(x)] for k, x in sorted(hit.items())}
# 5. лоток и качающийся блок против салона по углам орудия, гости — экипаж
gun = [(n, m) for n, m in T.items() if bone(n) in ('otochlaven', 'recoil') and part(n) == 'chute']
crew = tree([('gunner_in', MI['gunner']), ('commander', MI['commander']), ('gunner_out', MO['gunner'])])
fixed = tree(list(ROT.items()))
chute = {}
for th in (-5, -2.5, 0, 3.5, 7):
    moved_gun = [(n, (pitch(v, TR, th), t)) for n, (v, t) in gun]
    chute[str(th)] = {'салон': pairs(moved_gun, fixed), 'экипаж': pairs(moved_gun, crew),
                      'корпус': pairs(moved_gun, ST), 'низ': round(float(min(m[0][:, 1].min() for _, m in moved_gun)), 3)}
R['chute'] = chute
# 6. M2 по вертикали: сам пулемёт против неподвижного и корзины, и кисти за рукоятками
M2 = T['cmdr_gun|m2_rhs']
piv = np.array(P['m2_pivot'])
rest = tree([(n, m) for n, m in T.items() if bone(n) in ('otocvez', 'otochlaven', 'recoil', 'cmdr_turret')] + [('man', MI['commander'])])
zero = set(pairs([('m2', M2)], rest))
el = {}
for sign, key in ((1, 'up'), (-1, 'down')):
    el[key] = 30
    for th in range(1, 31):
        new = {k for k in set(pairs([('m2', (pitch(M2[0], piv, sign * th), M2[1]))], rest)) - zero if not k.endswith('/ man')}
        if new:
            el[key], el[key + '_hit'] = th - 1, sorted(new)[:5]
            break
el['grips_y'] = {str(th): round(float(pitch(np.array([P['m2_grips']]), piv, th)[0, 1]), 3) for th in (-9, 0, 10, 15, 20, 30)}
R['m2_elev'] = el
# 7. открытая крышка командира: тело и пулемёт с вертлюгом по всему повороту
LID = tree([(n, m) for n, m in T.items() if bone(n) == 'hatch_commander'])
lid = {'gun': [], 'body': []}
for az in range(-150, 10, 3):
    if pairs([(n, (yaw(m[0], CM, az), m[1])) for n, m in T.items() if bone(n) in ('cmdr_turret', 'cmdr_gun')], LID):
        lid['gun'].append(az)
    if pairs([('man', (yaw(MI['commander'][0], CM, az), MI['commander'][1]))], LID):
        lid['body'].append(az)
R['lid'] = {k: [len(v)] + v[:1] + v[-1:] for k, v in lid.items()}
# запасы по высоте
R['head_top'] = {s: {w: round(float(m[w][0][:, 1].max()), 3) for w in ('gunner', 'commander', 'driver')} for s, m in (('in', MI), ('out', MO))}
R['feet'] = {w: round(float(MI[w][0][:, 1].min()), 3) for w in ('gunner', 'commander')}
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in R.items():
    print(k, json.dumps(v, ensure_ascii=False))
