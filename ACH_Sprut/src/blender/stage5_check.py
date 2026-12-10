# Этап 5: экипаж против новых узлов, брони и корпуса. Манекены донора в люках и FFV, башня 360°, орудие -5…+16°, модуль и панорама по кругу.
# blender -b --factory-startup -P stage5_check.py -- <donor.obj> <donor.json> <new.obj> <new.json> <tubes.obj,gun.obj> <crew5.obj> <crew5.json> <выход.json>
# Координаты замеров: X влево, Y вверх, Z вперёд. Преобразования обратные: вместо поворота узла поворачивается манекен, дерево узла строится один раз.
import json, math, re, sys, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage5_lib import *

donor_obj, donor_json, new_obj, new_json, extra_objs, crew_obj, crew_json, out = sys.argv[sys.argv.index('--') + 1:][:8]
D = json.load(open(donor_json, encoding='utf-8'))
N = json.load(open(new_json, encoding='utf-8'))
PT = {k: np.array(v) for k, v in D['points'].items()}
PIV = {k: np.array(v) for k, v in N['pivots'].items()}

donor = read_obj(donor_obj)
own = dict(read_obj(new_obj))
for e in extra_objs.split(','):
    own.update(read_obj(e))
ALL = {**donor, **own}


def bones(*names, src=None):
    return [n for n in (src or ALL) if n.split('|')[1 if n.startswith('dn|') else 0] in names]


HULL = bones('hull') + bones('ach_armor')
DRIVER = bones('poklop_driver')
TURRET = bones('otocvez', 'damagevez', 'ejectport', 'antena1', 'smokecap1', 'smokecap2', 'smokecap3', 'smokecap4', 'smokecap5', 'smokecap6', 'ach_armor_turret') + bones('antena2', src=own)
HATCH = {'gunner': bones('poklop_gunner'), 'commander': bones('poklop_commander'), 'driver': DRIVER}
COM = bones('commander_turret')
GUN = bones('autoloader', 'recoilhlaven')
PANO, MODY, MODG = bones('ach_pano_turret'), bones('ach_mod_turret'), bones('ach_mod_gun')
OWN = set(own)


def is_own(n):
    return n in OWN


def label(n):
    if n.startswith('dn|'):
        return 'донор ' + n[3:]
    b, name = n.split('|')
    if name.startswith('rhs_tube'):
        return 'труба RHS'
    return b + ': ' + (re.sub(r'(_[lr]?-?\d+)+(_(lo|up)\d*)?$|_[lr](\d+)?(_\w+)?$', '', name) or name)


def items(names):
    return [(n, ALL[n]) for n in names]


HATCH_AXIS = {'gunner': ('osa_poklop_gunner', 90), 'commander': ('osa_poklop_commander', 90), 'driver': ('osa_poklop_driver', 120)}
OPEN = {}
for k, (axis, ang) in HATCH_AXIS.items():
    p0, p1 = PT[axis][0], PT[axis][1]
    v = np.concatenate([ALL[n][0] for n in HATCH[k]])
    sign = max((1, -1), key=lambda s: rotate(v, p0, p1, s * ang)[:, 1].mean())
    OPEN[k] = (p0, p1, sign * ang)


def lid(k, opened):
    if not opened:
        return Group(items(HATCH[k]))
    p0, p1, a = OPEN[k]
    return Group(items(HATCH[k]), lambda n, w: rotate(w, p0, p1, a))


AX = PT['osaveze'][0]
TR = PT['osahlavne'][0]
PX, MA, MT = PIV['pano_axis'], PIV['module_axis'], PIV['module_trunnion']
CX = PT['commander_turret_axis'][0]
PROXY = {'gunner': np.array((0.594, 2.256, -0.373)), 'commander': np.array((-0.588, 2.250, -0.377)), 'driver': np.array((-0.014, 1.059, 2.477))}

# ---- деревья неподвижных частей в своей системе отсчёта
G = {
    'башня': Group(items(TURRET)),
    'орудие': Group(items(GUN)),
    'панорама': Group(items(PANO)),
    'вилка модуля': Group(items(MODY)),
    'пулемёт модуля': Group(items(MODG)),
    'горб командира RHS': Group(items(COM)),
    'корпус': Group(items(HULL)),
}
LID = {(k, o): lid(k, o) for k in HATCH for o in (False, True)}

POSES = {
    'gun_in': ('gunner', 'in'), 'cmd_in': ('commander', 'in'), 'drv_in': ('driver', 'in'),
    'gun_out_t': ('gunner', 'out'), 'gun_out_r': ('gunner', 'out'), 'cmd_out_t': ('commander', 'out'), 'cmd_out_r': ('commander', 'out'), 'drv_out': ('driver', 'out'),
}
CREW = {p: Crew(crew_obj, crew_json, p) for p in POSES}
PARTS_HEAD = ('head',)

report = {}
depth_rep = {}


def hit(test, pose, lidstate, crew_g, grp, where):
    """пересечения треугольников манекена с деревом grp -> report; для своих замкнутых тел ещё глубина вершин внутри (по частям манекена)."""
    if not grp.tree:
        return
    pairs = crew_g.tree.overlap(grp.tree)
    if not pairs:
        return
    seen = {}
    for i, j in pairs:
        seen[(crew_g.owner[i], grp.owner[j])] = seen.get((crew_g.owner[i], grp.owner[j]), 0) + 1
    for (part, obst), c in seen.items():
        key = (pose, lidstate, ('СВОЁ ' if is_own(obst) else 'донор ') + label(obst), part)
        report.setdefault(test, {}).setdefault(key, []).append((where, c))
    own_hit = sorted({o for (_, o) in seen if is_own(o)})
    if own_hit:
        for (n, part), (cnt, dep) in depth_inside(crew_g, [(n, ALL[n]) for n in own_hit]).items():
            key = (pose, lidstate, label(n), part)
            cur = depth_rep.setdefault(test, {}).get(key)
            if not cur or dep > cur[1]:
                depth_rep[test][key] = (cnt, dep, where)


def owners_hit(crew_g, grp):
    if not grp.tree:
        return set()
    return {grp.owner[j] for i, j in crew_g.tree.overlap(grp.tree)}


def placed_group(pose, turn=0.0, extra=None, skip=()):
    c = CREW[pose]
    role = POSES[pose][0]
    return crew_group(c.place(PROXY[role], turn, extra, skip)), c


STATES = {'in': (False, True), 'out': (True,)}       # у закрытой позы люк закрыт и (как переходное состояние) открыт; высунувшийся — только с открытым
TURNS = list(range(-90, 91, 15))
LIDNAME = {False: 'люк закрыт', True: 'люк открыт'}

# ---- 1. покой: манекен против всего неподвижного, орудие и пулемёт модуля на 0°, панорама на 0°
for pose, (role, kind) in POSES.items():
    if role == 'driver':
        continue
    for opened in STATES[kind]:
        for turn in ([0] if kind == 'in' else TURNS):
            cg, c = placed_group(pose, turn)
            lids = LID[('gunner', opened)], LID[('commander', opened)]
            for name, grp in [('башня', G['башня']), ('орудие', G['орудие']), ('панорама', G['панорама']), ('вилка модуля', G['вилка модуля']),
                              ('пулемёт модуля', G['пулемёт модуля']), ('горб командира RHS', G['горб командира RHS'])] + [('люки', l) for l in lids]:
                hit('покой', pose, LIDNAME[opened] + (f', тело {turn:+d}°' if kind == 'out' else ''), cg, grp, turn)

# ---- 2. панорама, вилка и пулемёт модуля, горб RHS по кругу (возвышение пулемёта -10…+60); манекен вместо узла поворачивается обратно
MODS = list(range(0, 360, 5))
ELS = (-10, 0, 15, 30, 45, 60)
for pose, (role, kind) in POSES.items():
    if role == 'driver':
        continue
    for opened in STATES[kind]:
        lids = LID[('gunner', opened)], LID[('commander', opened)]
        for turn in ([0] if kind == 'in' else (-90, -60, -30, 0, 30, 60, 90)):
            cg0, c = placed_group(pose, turn)
            base = lid  # noqa
            for mod in MODS:
                cgp, _ = placed_group(pose, turn, lambda w, m=mod: yaw(w, PX, -m))
                hit('панорама по кругу', pose, LIDNAME[opened] + (f', тело {turn:+d}°' if kind == 'out' else ''), cgp, G['панорама'], mod)
                cgv, _ = placed_group(pose, turn, lambda w, m=mod: yaw(w, MA, -m))
                hit('вилка модуля по кругу', pose, LIDNAME[opened] + (f', тело {turn:+d}°' if kind == 'out' else ''), cgv, G['вилка модуля'], mod)
                cgh, _ = placed_group(pose, turn, lambda w, m=mod: yaw(w, CX, -m))
                hit('горб RHS по кругу', pose, LIDNAME[opened] + (f', тело {turn:+d}°' if kind == 'out' else ''), cgh, G['горб командира RHS'], mod)
                for el in ELS:
                    cgm, _ = placed_group(pose, turn, lambda w, m=mod, e=el: pitch(yaw(w, MA, -m), MT, -e))
                    hit('пулемёт модуля по кругу', pose, LIDNAME[opened] + (f', тело {turn:+d}°' if kind == 'out' else ''), cgm, G['пулемёт модуля'], (mod, el))

# ---- 3. орудие -5…+16° против экипажа башни
for pose, (role, kind) in POSES.items():
    if role == 'driver':
        continue
    for opened in STATES[kind]:
        for turn in ([0] if kind == 'in' else TURNS):
            for el in (-5, -2, 0, 4, 8, 12, 16):
                cg, _ = placed_group(pose, turn, lambda w, e=el: pitch(w, TR, -e))
                hit('орудие', pose, LIDNAME[opened] + (f', тело {turn:+d}°' if kind == 'out' else ''), cg, G['орудие'], el)

# ---- 4. башня по кругу: экипаж башни против корпуса, брони корпуса и открытого люка водителя
for pose, (role, kind) in POSES.items():
    if role == 'driver':
        continue
    for opened in STATES[kind]:
        for turn in ([0] if kind == 'in' else (-90, 0, 90)):
            for az in range(0, 360, 5):
                cg, _ = placed_group(pose, turn, lambda w, a=az: yaw(w, AX, a))
                tag = LIDNAME[opened] + (f', тело {turn:+d}°' if kind == 'out' else '')
                hit('башня по кругу', pose, tag, cg, G['корпус'], az)
                hit('башня по кругу', pose, tag + ', люк водителя открыт', cg, LID[('driver', True)], az)

# ---- 5. водитель (система корпуса) против башни по кругу и орудия -5…+16°
for pose in ('drv_in', 'drv_out'):
    kind = POSES[pose][1]
    for opened in STATES[kind]:
        cg, _ = placed_group(pose)
        tag = LIDNAME[opened]
        hit('водитель в покое', pose, tag, cg, G['корпус'], 0)
        hit('водитель в покое', pose, tag, cg, LID[('driver', opened)], 0)
        for az in range(0, 360, 5):
            for el in (-5, 0, 8, 16):
                cgt, _ = placed_group(pose, 0, lambda w, a=az, e=el: yaw(w, AX, -a))      # в систему башни
                hit('водитель: башня', pose, tag, cgt, G['башня'], (az, el))
                hit('водитель: люки башни', pose, tag, cgt, LID[('gunner', False)], (az, el))
                hit('водитель: люки башни', pose, tag, cgt, LID[('commander', False)], (az, el))
                hit('водитель: горб RHS', pose, tag, cgt, G['горб командира RHS'], (az, el))
                cgg, _ = placed_group(pose, 0, lambda w, a=az, e=el: pitch(yaw(w, AX, -a), TR, -e))
                hit('водитель: орудие', pose, tag, cgg, G['орудие'], (az, el))

# ---- 6. камеры: глаза высунувшегося, камера панорамы и камера модуля; внутри ли они своих тел, и ближайшая поверхность
cam = {}
OWN_TREE = Group(items([n for n in own if n.split('|')[0] in ('ach_pano_turret', 'ach_mod_turret', 'ach_mod_gun', 'otocvez', 'antena2', 'ach_armor_turret')]))
ALL_TREE = Group(items(list(ALL)))
for pose, (role, kind) in POSES.items():
    c = CREW[pose]
    if c.eyes is None:
        continue
    for opened in STATES[kind]:
        res = {'внутри своего тела': [], 'ближайшая своя, м': 9.0, 'ближайшая любая, м': 9.0}
        worst = {}
        for turn in ([0] if kind == 'in' else TURNS):
            for mod in MODS if role == 'commander' else [0]:
                for el in (0, 30, 60):
                    # глаза в системе башни; панорама и модуль поворачиваются вместе -> глаза в системе панорамы / модуля обратным поворотом
                    e0 = c.point(c.eyes, PROXY[role], turn)
                    for nm, grp, f in (('панорама', G['панорама'], lambda p, m=mod: yaw(p[None], PX, -m)[0]),
                                       ('вилка модуля', G['вилка модуля'], lambda p, m=mod: yaw(p[None], MA, -m)[0]),
                                       ('пулемёт модуля', G['пулемёт модуля'], lambda p, m=mod, e=el: pitch(yaw(p[None], MA, -m), MT, -e)[0])):
                        if not grp.tree:
                            continue
                        pe = f(e0)
                        near = grp.tree.find_nearest(Vector(pe))
                        if near[0] is not None and near[3] < res['ближайшая своя, м']:
                            res['ближайшая своя, м'] = round(near[3], 3)
                            worst['ближайшая своя'] = (nm, turn, mod, el)
                        if inside(grp.tree, pe):
                            res['внутри своего тела'].append((nm, turn, mod, el))
        # неподвижные части башни и остальное
        for turn in ([0] if kind == 'in' else TURNS):
            e0 = c.point(c.eyes, PROXY[role], turn)
            for nm, grp in (('башня', G['башня']), ('горб RHS', G['горб командира RHS']), ('орудие', G['орудие'])):
                if not grp.tree:
                    continue
                near = grp.tree.find_nearest(Vector(e0))
                if near[0] is not None:
                    key = 'ближайшая, ' + nm
                    res[key] = min(res.get(key, 9.0), round(near[3], 3))
                if inside(grp.tree, e0):
                    res['внутри своего тела'].append((nm, turn, 0, 0))
        cam.setdefault(pose, {})[LIDNAME[opened]] = {**res, 'худшее положение': {k: list(v) for k, v in worst.items()}, 'глаза': [round(float(x), 3) for x in c.point(c.eyes, PROXY[role], 0)]}

optics = {}
for nm, p in (('камера панорамы', PIV['pano_camera']), ('камера модуля', PIV['module_camera'])):
    r = {}
    for gname in ('панорама', 'вилка модуля', 'пулемёт модуля', 'башня'):
        grp = G[gname]
        if nm == 'камера панорамы' and gname in ('вилка модуля', 'пулемёт модуля'):
            pass
        near = grp.tree.find_nearest(Vector(p))
        r[gname] = {'внутри': bool(inside(grp.tree, p)), 'ближайшая, м': round(near[3], 3)}
    optics[nm] = r

summary = {k: {' | '.join(map(str, key)): {'n': len(v), 'where': v[:40]} for key, v in sorted(d.items(), key=lambda x: -len(x[1]))} for k, d in report.items()}
dsum = {k: {' | '.join(map(str, key)): {'вершин': v[0], 'глубина, мм': round(v[1] * 1000, 1), 'где': v[2]} for key, v in sorted(d.items(), key=lambda x: -x[1][1])} for k, d in depth_rep.items()}
json.dump({'hits': summary, 'depth': dsum, 'cameras': cam, 'optics': optics}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('готово', out)
