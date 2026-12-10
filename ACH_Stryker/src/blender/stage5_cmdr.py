# Этап 5: место командира. Варианты «сдвинуть пулемёт вперёд» / «сдвинуть башенку назад»: что пересекается.
# blender -b --factory-startup -P stage5_cmdr.py -- <turret.obj> <pivots.json> <корпус res1.obj без антенн> <M2.obj>
#         <командир.obj (pose.js при нынешних рукоятках)> <выход.json>
# Пересечения треугольников (BVH) без запаса. Поворот: + влево.
import json, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

turret_obj, pivots_json, hull_obj, m2_obj, man_obj, out = sys.argv[sys.argv.index('--') + 1:][:6]
P = json.load(open(pivots_json, encoding='utf-8'))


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


def yaw(v, centre, deg):
    a = math.radians(deg)
    q = v - centre
    return np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], q[:, 2] * math.cos(a) - q[:, 0] * math.sin(a)], 1) + centre


def pitch(v, centre, deg):
    """вокруг поперечной оси: + дульная часть вверх."""
    a = math.radians(deg)
    q = v - centre
    return np.stack([q[:, 0], q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)], 1) + centre


T = read(turret_obj)
for n, (v, t) in read(m2_obj).items():
    T['cmdr_gun|m2_rhs'] = (v + np.array(P['m2_rhs']['offset']), t)
bone = lambda n: n.split('|')[0]
part = lambda n: n.split('|')[1]
AX, TR = np.array(P['turret_axis']), np.array(P['trunnion'])
HULL = read(hull_obj, lambda n: 'muzzleflash' not in n)
HT, _ = tree(HULL.items())
MAN = read(man_obj)['commander']
# неподвижные части башенки командира (переносятся вместе с люком в варианте «назад»)
CUPOLA = lambda n: bone(n) == 'hatch_commander' or part(n).startswith(('cupola_', 'cmdr_scope_', 'visor_', 'cmdr_hatch', 'cmdr_hinge', 'tube_cmdr'))
# в этих телах будет вырезан проём
CUT = ('deck', 'cupola_plate', 'basket_ring')


def variant(forward, back):
    """forward: пулемёт и вертлюг вперёд, м; back: башенка с люком и осью назад, м."""
    S = {}
    for n, (v, t) in T.items():
        d = forward if bone(n) in ('cmdr_turret', 'cmdr_gun') else (-back if CUPOLA(n) else 0.0)
        S[n] = (v + np.array([0, 0, d]), t)
    CM = np.array(P['cmdr_axis']) + np.array([0, 0, -back])
    pivot = np.array(P['m2_pivot']) + np.array([0, 0, forward])
    man = (MAN[0] + np.array([0, 0, forward]), MAN[1])
    R = {'axis': CM.round(3).tolist()}
    cmdr = [n for n in S if bone(n) in ('cmdr_turret', 'cmdr_gun')]
    cup = [n for n in S if CUPOLA(n) and bone(n) != 'hatch_commander']
    base = [n for n in S if bone(n) in ('otocvez', 'hatch_gunner', 'hatch_commander')]
    elev = [n for n in S if bone(n) in ('otochlaven', 'recoil')]

    def pairs(a, b_tree, b_owner):
        ta, oa = tree(a)
        return {(part(oa[i]), part(b_owner[j]) if b_owner else 'корпус') for i, j in ta.overlap(b_tree)}

    # 1. поворот M2 при разных углах орудия
    limits = {}
    for th in (-5, 0, 7):
        ot, oo = tree([(n, (pitch(S[n][0], TR, th) if n in elev else S[n][0], S[n][1])) for n in base + elev])
        turn = lambda az: pairs([(n, (yaw(S[n][0], CM, az), S[n][1])) for n in cmdr], ot, oo)
        zero = turn(0)
        lim = {'at_zero': sorted('%s / %s' % p for p in zero)[:8]}
        for sign, key in ((1, 'left'), (-1, 'right')):
            lim[key] = 180
            for az in range(3, 181, 3):
                new = turn(sign * az) - zero
                if new:
                    lim[key] = az - 3
                    lim[key + '_hit'] = sorted('%s / %s' % p for p in new)[:4]
                    break
        limits[str(th)] = lim
    R['m2_turn'] = limits
    # 2. вертлюг против корпуса во всём диапазоне, при всех углах башни он вращается вместе с ней: проверка при 0
    hit = {}
    for az in range(-150, 10, 3):
        h = pairs([(n, (yaw(S[n][0], CM, az), S[n][1])) for n in cmdr], HT, None)
        for a, _ in h:
            hit.setdefault(a, []).append(az)
    R['mount_vs_hull'] = {k: [min(v), max(v)] for k, v in hit.items()}
    # 3. тело командира: против неподвижной башни (без тел с проёмом и крышки люка) и против качающегося блока
    static = [n for n in base if bone(n) != 'hatch_commander' and part(n) not in CUT]
    st, so = tree([(n, S[n]) for n in static + elev])
    body = {}
    for az in range(-150, 10, 3):
        for a, b in pairs([('man|man', (yaw(man[0], CM, az), man[1]))], st, so):
            body.setdefault(b, []).append(az)
    R['body'] = {k: [min(v), max(v), len(v)] for k, v in body.items()}
    # 4. вертикальный угол M2
    gun = [n for n in cmdr if bone(n) == 'cmdr_gun' and part(n) in ('m2_rhs', 'm2_ammo_box', 'm2_ammo_tray')]
    fix = [n for n in base] + [n for n in cmdr if n not in gun]
    ft, fo = tree([(n, S[n]) for n in fix])
    at = lambda th: pairs([(n, (pitch(S[n][0], pivot, th), S[n][1])) for n in gun], ft, fo)
    zero = at(0)
    el = {}
    for sign, key in ((1, 'up'), (-1, 'down')):
        el[key] = 40
        for th in range(1, 41):
            new = at(sign * th) - zero
            if new:
                el[key] = th - 1
                el[key + '_hit'] = sorted('%s / %s' % p for p in new)[:4]
                break
    R['m2_elev'] = el
    # 5. какой проём нужен: наибольшее удаление тела от оси на высоте палубы
    v = man[0]
    s = v[(v[:, 1] > 1.84) & (v[:, 1] < 2.16)]
    R['hole_radius'] = round(float(np.hypot(s[:, 0] - CM[0], s[:, 2] - CM[2]).max()), 3)
    return R


res = {}
for name, args in (('now', (0, 0)), ('forward_17', (0.17, 0)), ('forward_14', (0.14, 0)), ('back_17', (0, 0.17))):
    res[name] = variant(*args)
    print(name, json.dumps(res[name], ensure_ascii=False), flush=True)
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
