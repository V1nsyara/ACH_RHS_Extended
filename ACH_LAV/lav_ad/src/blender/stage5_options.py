# Этап 5: подбор — камера наводчика и положение прокси в люке (только расчёт, в модель не пишется).
# blender -b --factory-startup -P stage5_options.py -- <turret.obj> <crew5.obj> <crew5.json> <выход.json> [camera proxy]
# Только один случай прокси: переменная окружения LAV_CASE="gunner 0.775 0.18". Видимый выход ноги — stage5_raise.py.
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig, turret as T
from stage5_lib import *
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
turret_obj, crew_obj, crew_json, out = args[:4]
todo = args[4:] or ['camera', 'proxy']
P = rig.read_obj(turret_obj)
MAN, J = load_crew(crew_obj, crew_json)
R = {}
GRID = [(i / 12.0, j / 8.0) for i in range(-12, 13) for j in range(-8, 9)]
THIN = ('post_0', 'post_1')            # прутки перед люками: узкая полоса, считается отдельно


def blocked(world, eye, el, tan_v, aspect=16 / 9):
    e = math.radians(el)
    f, r = Vector((0, math.sin(e), math.cos(e))), Vector((1, 0, 0))
    u = Vector((0, math.cos(e), -math.sin(e)))
    n, who = 0, {}
    for gx, gy in GRID:
        h = world.tree.ray_cast(Vector(eye), (f + r * (gx * tan_v * aspect) + u * (gy * tan_v)).normalized(), 12.0)
        if h[0] is not None:
            n += 1
            who[world.owner[h[2]]] = who.get(world.owner[h[2]], 0) + 1
    return n / len(GRID), who


if 'camera' in todo:
    worlds = {}
    for variant in VARIANTS:
        for el in (-8, -5, -2, 0, 5, 15, 30, 45, 65):
            worlds[(variant, el)] = World({n.split('|', 1)[1]: x for n, x in rig.posed(P, el=el, variant=variant).items()})
    rows = []
    eyes = [(x, y, -0.985) for x in (0.80, 0.90, 1.03, 1.10, 1.15) for y in (2.795, 2.85, 2.885)]
    eyes += [(x, 2.885, -0.280) for x in (0.90, 1.03, 1.10)]          # перед прутком у люка
    for eye in eyes:
        row = {'eye': eye}
        for tag, tan_v in (('low', 0.2), ('high', 0.05)):
            per, who = {}, {}
            for (variant, el), W in worlds.items():
                s, w = blocked(W, eye, el, tan_v)
                per[el] = round(max(per.get(el, 0), s), 3)
                for k, v in w.items():
                    who[k] = max(who.get(k, 0), v)
            row[tag] = {'by_elev': per, 'parts': [k for k, v in sorted(who.items(), key=lambda a: -a[1])[:5]]}
        rows.append(row)
        print('cam', eye, 'low', row['low']['by_elev'], row['low']['parts'][:3], '| high', row['high']['by_elev'], row['high']['parts'][:3], flush=True)
    R['camera'] = rows

if 'proxy' in todo:
    ELS = [-8, 0, 10, 20, 30, 40, 50, 57, 65]
    YAWS = list(range(-180, 181, 4))
    statics = {v: turret_world(P, v, which='static') for v in VARIANTS}
    guns = {(v, el): turret_world(P, v, el=el, which='gun') for v in VARIANTS for el in ELS}

    def span(bad):
        if 0 in bad:
            return None
        lo = hi = 0
        while hi < 180 and hi + 4 not in bad:
            hi += 4
        while lo > -180 and lo - 4 not in bad:
            lo -= 4
        return [lo, hi]

    res = {}
    cases = [('gunner', x, dy) for x in (0.775, 0.745) for dy in (0.0, 0.08)] + [('commander', -0.43, dy) for dy in (0.0, 0.08)]
    cases += [('gunner', 0.775, 0.18)]
    only = os.environ.get('LAV_CASE')
    for role, x, dy in [c for c in cases if not only or only == '%s %.3f %.2f' % c]:
        proxy = PROXY_OUT_STAGE2[role].copy()
        proxy[0], proxy[1] = x, proxy[1] + dy
        row = {}
        for pose, aim in (('idle', 0), ('aim', 0), ('aim', 20), ('aim', -20)):
            bad = {'rifle': set(), 'rifle0': set(), 'body': set(), 'body0': set()}   # 0 — орудие на 0°
            thin = {}
            for turn in YAWS:
                m = stand(MAN, J, pose, proxy, turn, aim)
                for kind, mesh in m.items():
                    fixed = {v: hits(mesh, statics[v], depth=kind == 'body') for v in VARIANTS}
                    for el in ELS:
                        for v in VARIANTS:
                            all_ = dict(fixed[v])
                            all_.update(hits(mesh, guns[(v, el)], depth=kind == 'body'))
                            for n, (c, d, at) in all_.items():
                                if kind == 'body' and (d <= 0.03):
                                    continue
                                if n in THIN:
                                    thin.setdefault(n, set()).add(turn)
                                    continue
                                bad[kind].add(turn)
                                if el == 0:
                                    bad[kind + '0'].add(turn)
            row['%s %+d' % (pose, aim)] = {k: span(v) for k, v in bad.items()}
            row['%s %+d' % (pose, aim)]['thin'] = {k: ranges(v, 4) for k, v in thin.items()}
        res['%s x %.3f dy %.2f' % (role, x, dy)] = row
        print('proxy', role, x, dy, flush=True)
        for k, v in row.items():
            print('    ', k, v)
    R['proxy'] = res

old = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
old.update(R)
json.dump(old, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('written', out)
