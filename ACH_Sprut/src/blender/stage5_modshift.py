# Этап 5, вариант «сдвинуть ось модуля назад»: что станет с пересечениями модуля с башней, панорамой, крышками, бронёй и экипажем.
# Геометрия модуля НЕ меняется в файлах: здесь только расчёт со сдвигом.
# blender -b --factory-startup -P stage5_modshift.py -- <donor.obj> <donor.json> <new.obj> <new.json> <tubes.obj,gun.obj> <crew5.obj> <crew5.json> <выход.json>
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
OWN = set(own)


def bones(*names):
    return [n for n in ALL if n.split('|')[1 if n.startswith('dn|') else 0] in names]


def items(ns):
    return [(n, ALL[n]) for n in ns]


TURRET = bones('otocvez', 'damagevez', 'ejectport', 'antena1', 'smokecap1', 'smokecap2', 'smokecap3', 'smokecap4', 'smokecap5', 'smokecap6', 'ach_armor_turret', 'commander_turret', 'autoloader', 'recoilhlaven') + [n for n in bones('antena2') if n in OWN]
HATCH = {'gunner': bones('poklop_gunner'), 'commander': bones('poklop_commander')}
MODY, MODG, PANO = bones('ach_mod_turret'), bones('ach_mod_gun'), bones('ach_pano_turret')
MA, MT, PX = PIV['module_axis'], PIV['module_trunnion'], PIV['pano_axis']
embed = re.compile(r'mod_flange|mod_column|mod_bracket')
res = {}
OPEN = {}
for k, ax in (('gunner', 'osa_poklop_gunner'), ('commander', 'osa_poklop_commander')):
    p0, p1 = PT[ax][0], PT[ax][1]
    v = np.concatenate([ALL[n][0] for n in HATCH[k]])
    s = max((1, -1), key=lambda s: rotate(v, p0, p1, s * 90)[:, 1].mean())
    OPEN[k] = (p0, p1, s * 90)
LIDS = {o: Group(items(HATCH['gunner'] + HATCH['commander']), (lambda n, w: rotate(w, *OPEN['gunner' if n in HATCH['gunner'] else 'commander'][:2], OPEN['gunner' if n in HATCH['gunner'] else 'commander'][2])) if o else None) for o in (False, True)}
STATIC = Group(items(TURRET))
GROUND = np.array((0.0, 0.0, 0.0))
for dz in (0.0, -0.10, -0.15, -0.20):
    sh = np.array((0.0, 0.0, dz))
    found = {}
    for mod in range(0, 360, 5):
        for el in (-10, 0, 15, 30, 45, 60):
            def mv(n, v, m=mod, e=el):
                if n in MODG:
                    return yaw(pitch(v + sh, MT + sh, e), MA + sh, m)
                return yaw(v + sh, MA + sh, m)
            mg = Group(items(MODY + MODG), mv)
            pano = Group(items(PANO), lambda n, v, m=mod: yaw(v, PX, m))
            for name, grp in (('башня и броня', STATIC), ('панорама', pano), ('крышки закрыты', LIDS[False]), ('крышки открыты', LIDS[True])):
                for i, j in mg.tree.overlap(grp.tree):
                    a, b = mg.owner[i], grp.owner[j]
                    if name == 'башня и броня' and embed.search(a):
                        continue
                    if name == 'башня и броня' and embed.search(b.split('|')[-1]):
                        continue
                    key = name + ': ' + a.split('|')[-1].rstrip('0123456789_') + ' × ' + b.split('|')[-1].rstrip('0123456789_')
                    found.setdefault(key, set()).add((mod, el))
    res['ось модуля z %+.2f' % dz] = {k: len(v) for k, v in sorted(found.items(), key=lambda x: -len(x[1]))[:14]}
    # дальняя точка от центра башни (свес за корму)
    vm = np.concatenate([yaw(ALL[n][0] + sh, MA + sh, 0) for n in MODY + MODG])
    res['ось модуля z %+.2f' % dz]['самая задняя точка, z'] = round(float(vm[:, 2].min()), 3)
    res['ось модуля z %+.2f' % dz]['самая задняя точка круга качания, z'] = round(float(MA[2] + dz - 0.56), 3)
tv = np.concatenate([ALL[n][0] for n in bones('otocvez', 'damagevez') if n.startswith('dn|')])
res['корма башни RHS, z (мин)'] = round(float(tv[:, 2].min()), 3)
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
