# Этап 5: варианты для высунувшегося наводчика (он стоит в 0,7 м от оси модуля) — сдвиг прокси и поворот тела; а также предел поворота тела командира.
# blender -b --factory-startup -P stage5_options.py -- <donor.obj> <donor.json> <new.obj> <new.json> <tubes.obj,gun.obj> <crew5.obj> <crew5.json> <выход.json>
import json, math, os, re, sys
import numpy as np
from mathutils import Vector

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


def bones(*names):
    return [n for n in ALL if n.split('|')[1 if n.startswith('dn|') else 0] in names]


def items(ns):
    return [(n, ALL[n]) for n in ns]


MODY, MODG, PANO = Group(items(bones('ach_mod_turret'))), Group(items(bones('ach_mod_gun'))), Group(items(bones('ach_pano_turret')))
MA, MT = PIV['module_axis'], PIV['module_trunnion']
PROXY = {'gunner': np.array((0.594, 2.256, -0.373)), 'commander': np.array((-0.588, 2.250, -0.377))}
res = {}

# 0. дальность модуля от оси по высоте (вершины над палубой): сколько занимает круг качания
vm = np.concatenate([ALL[n][0] for n in bones('ach_mod_turret', 'ach_mod_gun')])
r = np.hypot(vm[:, 0] - MA[0], vm[:, 2] - MA[2])
res['радиус модуля от оси, м (y>2.7)'] = {'max': round(float(r[vm[:, 1] > 2.7].max()), 3), 'p95': round(float(np.percentile(r[vm[:, 1] > 2.7], 95)), 3)}
res['расстояние оси модуля до прокси наводчика, м'] = round(float(np.hypot(*(PROXY['gunner'][[0, 2]] - MA[[0, 2]]))), 3)
res['расстояние оси модуля до прокси командира, м'] = round(float(np.hypot(*(PROXY['commander'][[0, 2]] - MA[[0, 2]]))), 3)

CAT = {'head': 'голова', 'hand': 'руки', 'arm': 'руки', 'rifle': 'винтовка', 'torso': 'торс', 'leg': 'ноги'}
YAWS = list(range(0, 360, 10))
ELS = (-10, 15, 45)


def sweep(pose, shift, turn):
    c = Crew(crew_obj, crew_json, pose)
    prox = PROXY['gunner'] + np.array(shift)
    blocked = {'голова': set(), 'руки': set(), 'винтовка': set(), 'торс': set(), 'ноги': set()}
    for m in YAWS:
        for el in ELS:
            cg = crew_group(c.place(prox, turn, lambda w, m=m, e=el: pitch(yaw(w, MA, -m), MT, -e)))
            for grp in (MODG,):
                for i, j in cg.tree.overlap(grp.tree):
                    blocked[CAT[cg.owner[i]]].add((m, el))
            cy = crew_group(c.place(prox, turn, lambda w, m=m: yaw(w, MA, -m)))
            for i, j in cy.tree.overlap(MODY.tree):
                blocked[CAT[cy.owner[i]]].add((m, el))
    return {k: len(v) for k, v in blocked.items()}, {k: sorted({a for a, _ in v}) for k, v in blocked.items() if k in ('голова', 'руки')}


total = len(YAWS) * len(ELS)
res['состояний модуля (угол × возвышение)'] = total
opt = {}
for pose in ('gun_out_t', 'gun_out_r'):
    for turn in (-60, 0, 60):
        for dz in (0.0, 0.10, 0.20):
            for dx in (-0.10, 0.0, 0.10):
                cnt, sect = sweep(pose, (dx, 0.0, dz), turn)
                opt['%s | тело %+d° | сдвиг x %+.2f z %+.2f' % (pose, turn, dx, dz)] = {'заблокировано состояний': cnt, 'углы модуля (голова, руки)': {k: [v[0], v[-1], len(v)] if v else [] for k, v in sect.items()}}
res['сдвиг прокси наводчика'] = opt

# командир: с какого поворота тела вправо ноги задевают основание антенны (с шагом 5°)
antenna = Group(items([n for n in own if n.split('|')[1].startswith('antenna_mount')]))
cmd = {}
for pose in ('cmd_out_t', 'cmd_out_r'):
    c = Crew(crew_obj, crew_json, pose)
    hits = []
    for turn in range(0, -96, -5):
        cg = crew_group(c.place(PROXY['commander'], turn))
        if cg.tree.overlap(antenna.tree):
            hits.append(turn)
    cmd[pose] = hits
res['командир: повороты тела вправо, где ноги задевают основание антенны'] = cmd
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'сдвиг прокси наводчика'}, ensure_ascii=False, indent=1))

# ---- побочные эффекты сдвига прокси наводчика вперёд: касания донорской башни и крыши в позах «в люке», голова сквозь крышу в закрытой позе
TURRET_D = Group(items([n for n in bones('otocvez', 'damagevez', 'ejectport', 'poklop_gunner', 'commander_turret') if n.startswith('dn|')]))
CHEEK = Group(items(bones('ach_armor_turret')))
OPENS = {}
p0, p1 = PT['osa_poklop_gunner'][0], PT['osa_poklop_gunner'][1]
lidv = np.concatenate([ALL[n][0] for n in bones('poklop_gunner')])
sgn = max((1, -1), key=lambda s: rotate(lidv, p0, p1, s * 90)[:, 1].mean())
TURRET_O = Group(items([n for n in bones('otocvez', 'damagevez', 'ejectport', 'commander_turret') if n.startswith('dn|')]))
LID_O = Group(items(bones('poklop_gunner')), lambda n, w: rotate(w, p0, p1, sgn * 90))
side = {}
for dz in (0.0, 0.05, 0.10, 0.15, 0.20):
    r = {}
    for pose in ('gun_out_t', 'gun_out_r'):
        c = Crew(crew_obj, crew_json, pose)
        for turn in (0, -60, 60):
            cg = crew_group(c.place(PROXY['gunner'] + np.array((0, 0, dz)), turn))
            cnt = {}
            for g, name in ((TURRET_O, 'донор: башня'), (LID_O, 'донор: открытая крышка'), (CHEEK, 'своё: накладки башни')):
                for i, j in cg.tree.overlap(g.tree):
                    k = name + ' | ' + CAT[cg.owner[i]]
                    cnt[k] = cnt.get(k, 0) + 1
            r['%s тело %+d' % (pose, turn)] = cnt
    # сидячая поза: вершины головы выше крыши (луч вверх не упирается в донорскую башню с закрытой крышкой)
    c = Crew(crew_obj, crew_json, 'gun_in')
    cg = crew_group(c.place(PROXY['gunner'] + np.array((0, 0, dz))))
    closed = Group(items([n for n in bones('otocvez', 'damagevez', 'ejectport', 'poklop_gunner', 'commander_turret') if n.startswith('dn|')]))
    exposed = 0
    for p in cg.v[cg.vowner == 'head']:
        if closed.tree.ray_cast(Vector(p), Vector((0, 1, 0)))[0] is None:
            exposed += 1
    r['сидя: вершин головы видно сверху'] = [exposed, int((cg.vowner == 'head').sum())]
    side['dz %+.2f' % dz] = r
res['побочные эффекты сдвига наводчика'] = side
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in side.items():
    print(k)
    for a, b in v.items():
        print('   ', a, json.dumps(b, ensure_ascii=False))
