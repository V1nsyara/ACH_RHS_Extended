# Этап 5: проверки экипажа.
# blender -b --factory-startup -P stage5_check.py -- <turret.obj> <папка s3 (res1.obj vg.obj vc.obj)> <crew5.obj> <crew5.json> <выход.json> [разделы]
# Разделы: seated sector hatch cameras. Нога наводчика и подъём прокси — stage5_raise.py, подбор камеры — stage5_options.py.
import json, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig, turret as T
from stage5_lib import *

args = sys.argv[sys.argv.index('--') + 1:]
turret_obj, s3, crew_obj, crew_json, out = args[:5]
todo = args[5:] or ['seated', 'sector', 'hatch', 'cameras']
P = rig.read_obj(turret_obj)
MAN, J = load_crew(crew_obj, crew_json)
HULL = {k: hull_seen(os.path.join(s3, f)) for k, f in (('res 1', 'res1.obj'), ('View Gunner', 'vg.obj'), ('View Cargo', 'vc.obj'))}
R = {}
ELS = [-8, 0, 10, 20, 30, 40, 50, 57, 65]


def say(*a):
    print(*a, flush=True)


# ---------- сидящие (оба кадра) и мёртвые ----------
if 'seated' in todo:
    res = {}
    for pose in ('in', 'in1', 'kia'):
        for role in ROLES:
            body = stand(MAN, J, pose, PROXY[role])['body']
            v = body[0]
            row = res['%s %s' % (pose, role)] = {'y': [round(float(v[:, 1].min()), 3), round(float(v[:, 1].max()), 3)], 'turret': {}, 'hull': {}}
            # против башни: крышки закрыты, все возвышения
            for variant in VARIANTS:
                for which, els in (('static', [0]), ('gun', ELS)):
                    for el in els:
                        W = turret_world(P, variant, el=el, lids=0, which=which)
                        for n, (cut, deep, at) in hits(body, W).items():
                            r = row['turret'].setdefault(n, {'tris': 0, 'depth': 0.0, 'elev': [], 'at': at})
                            r['tris'], r['depth'] = max(r['tris'], cut), round(max(r['depth'], deep), 3)
                            if which == 'gun':
                                r['elev'].append(el)
            for r in row['turret'].values():
                r['elev'] = ranges(r['elev'], 20)
            # против корпуса по всем азимутам башни
            for lod, h in HULL.items():
                W = World(h)
                found = {}
                for az in range(0, 360, 3):
                    for n, (cut, deep, at) in hits((rig.traverse(v, az), body[1]), W, depth=False).items():
                        found.setdefault(n.split('|')[-1], {'az': [], 'at': at})['az'].append(az)
                row['hull'][lod] = {k: {'azimuths': ranges(x['az'], 3), 'near': x['at']} for k, x in found.items()}
            # подошвы и опора: луч вниз из нижних точек каждой стопы
            if pose == 'in':
                W = turret_world(P, 'stinger', lids=0, which='static')
                feet = {}
                for side, sel in (('левая', v[:, 0] > PROXY[role][0]), ('правая', v[:, 0] <= PROXY[role][0])):
                    low = v[sel & (v[:, 1] < v[:, 1].min() + 0.012)]
                    gaps = []
                    for p in low:
                        h = W.tree.ray_cast(Vector((p[0], p[1] + 0.05, p[2])), Vector((0, -1, 0)))
                        if h[0] is not None:
                            gaps.append(float(p[1] - h[0].y))
                    feet[side] = {'sole': round(float(low[:, 1].min()), 3), 'gap': round(min(gaps), 4) if gaps else None,
                                  'under': len(gaps), 'of': len(low)}
                row['feet'] = feet
            say('seated', pose, role, 'y', row['y'], 'feet', row.get('feet'))
            say('   turret', {k: (x['depth'], x['tris'], x['elev']) for k, x in row['turret'].items()})
            say('   hull', {k: list(x) for k, x in row['hull'].items()})
    R['seated'] = res

# ---------- высунувшиеся: поворот тела с винтовкой ----------
BODY_DEEP = 0.025       # глубже — считается проходом сквозь деталь (касания этапа 3 были до 17 мм)
POSES = (('idle', 0), ('aim', 0), ('aim', 20), ('aim', -20))
YAWS = list(range(-180, 181, 4))


def sector(bad):
    """непрерывный сектор вокруг 0, где чисто."""
    if 0 in bad:
        return None
    hi = 0
    while hi + 4 <= 180 and hi + 4 not in bad:
        hi += 4
    lo = 0
    while lo - 4 >= -180 and lo - 4 not in bad:
        lo -= 4
    return [lo, hi]


if 'sector' in todo:
    res = {}
    statics = {v: turret_world(P, v, which='static') for v in VARIANTS}
    guns = {(v, el): turret_world(P, v, el=el, which='gun') for v in VARIANTS for el in ELS}
    for role in ROLES:
        for pose, aim in POSES:
            for variant in VARIANTS:
                bad = {'rifle': {}, 'body': {}}          # {возвышение орудия: {поворот: [детали]}}
                for turn in YAWS:
                    m = stand(MAN, J, pose, PROXY_OUT[role], turn, aim)
                    for kind, mesh in m.items():
                        fixed = hits(mesh, statics[variant], depth=kind == 'body')
                        for el in ELS:
                            all_ = dict(fixed)
                            all_.update(hits(mesh, guns[(variant, el)], depth=kind == 'body'))
                            parts = [(n, round(d, 3)) for n, (c, d, at) in all_.items() if kind == 'rifle' or d > BODY_DEEP]
                            if parts:
                                bad[kind].setdefault(el, {})[turn] = parts
                row = {}
                for kind in bad:
                    per = {el: sector(set(bad[kind].get(el, {}))) for el in ELS}
                    worst = set()
                    for el in ELS:
                        worst |= set(bad[kind].get(el, {}))
                    blame = {}
                    for el, t in bad[kind].items():
                        for turn, parts in t.items():
                            for n, d in parts:
                                b = blame.setdefault(n, {'yaw': [], 'elev': [], 'depth': 0.0})
                                b['yaw'].append(turn)
                                b['elev'].append(el)
                                b['depth'] = max(b['depth'], d)
                    at0 = sorted({n for el in ELS for n, d in bad[kind].get(el, {}).get(0, [])})
                    row[kind] = {'sector_by_elev': per, 'sector_all_elev': sector(worst), 'at_yaw0': at0,
                                 'bad_yaw_by_elev': {el: ranges(bad[kind].get(el, {}), 4) for el in ELS},
                                 'parts': {n: {'yaw': ranges(b['yaw'], 4), 'elev': ranges(b['elev'], 20), 'depth': b['depth']}
                                           for n, b in blame.items()}}
                res['%s %s %+d %s' % (role, pose, aim, variant)] = row
                say('sector', role, pose, aim, variant, '| винтовка при 0°:', row.get('rifle', {}).get('sector_by_elev', {}).get(0),
                    'все:', row.get('rifle', {}).get('sector_all_elev'), '| тело:', row['body']['sector_by_elev'][0],
                    'все:', row['body']['sector_all_elev'])
    R['sector'] = res

# ---------- ход крышек и подъём из сидячей позы ----------
if 'hatch' in todo:
    res = {}
    for role in ROLES:
        lid_name = 'hatch_gunner' if role == 'gunner' else 'hatch_commander'
        full = T.OPEN_G if role == 'gunner' else T.OPEN_C
        row = {}
        for pose, proxy in (('in', PROXY[role]), ('kia', PROXY[role]), ('idle', PROXY_OUT[role]), ('aim', PROXY_OUT[role])):
            m = stand(MAN, J, pose, proxy)
            found = {}
            for k in range(0, 19):
                part = k / 18
                Q = rig.posed(P, hg=T.OPEN_G * part if role == 'gunner' else 0, hc=T.OPEN_C * part if role == 'commander' else 0)
                W = World({n.split('|')[1]: x for n, x in Q.items() if n.split('|')[0] == lid_name})
                for kind, mesh in m.items():
                    h = hits(mesh, W)
                    if h:
                        found.setdefault(kind, []).append((round(full * part), round(max(d for c, d, at in h.values()), 3)))
            row[pose] = {k: {'lid_deg': ranges([a for a, d in v], 7), 'depth': max(d for a, d in v)} for k, v in found.items()}
        # подъём: смесь вершин сидячей и стоячей позы, крышка открыта; игра смешивает кости, это грубая оценка
        a, b = MAN[('in', 'body')], MAN[('idle', 'body')]
        W = turret_world(P, 'stinger', which='static')
        rise = {}
        if len(a[0]) == len(b[0]):
            for k in range(1, 10):
                t = k / 10
                mesh = (a[0] * (1 - t) + b[0] * t + PROXY[role] * (1 - t) + PROXY_OUT[role] * t, a[1])
                for n, (c, d, at) in hits(mesh, W).items():
                    if d > BODY_DEEP:
                        rise.setdefault(n, []).append((t, round(d, 3)))
        row['rise'] = {n: {'t': ranges([t for t, d in v], 0.11), 'depth': max(d for t, d in v)} for n, v in rise.items()}
        res[role] = row
        say('hatch', role, row)
    R['hatch'] = res

# ---------- камеры ----------
CAMS = json.load(open(os.path.join(HERE, '..', '..', 'models', 'crew.json'), encoding='utf-8'))['cameras']
TAN_V = 0.25                                        # самый широкий режим прицела (fov 0,25)
GRID = [(i / 12.0, j / 8.0) for i in range(-12, 13) for j in range(-8, 9)]


def cone(world, eye, az, el, tan_v=TAN_V, aspect=16 / 9):
    """доля лучей конуса, упирающихся в тела world: (всего, {тело: доля}, ближайшее расстояние)."""
    a, e = math.radians(az), math.radians(el)
    f = Vector((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)))
    r = Vector((math.cos(a), 0.0, -math.sin(a)))
    u = f.cross(r)
    if u.y < 0:
        u = -u
    n, who, near = 0, {}, 9.0
    for gx, gy in GRID:
        d = (f + r * (gx * tan_v * aspect) + u * (gy * tan_v)).normalized()
        h = world.tree.ray_cast(Vector(eye), d, 12.0)
        if h[0] is not None:
            n += 1
            name = world.owner[h[2]]
            who[name] = who.get(name, 0) + 1
            near = min(near, h[3])
    return n / len(GRID), {k: v / len(GRID) for k, v in who.items()}, near


if 'cameras' in todo:
    res = {}
    # наводчик: камера на башне, взгляд по орудию
    for name, eye in CAMS['gunner_candidates'].items():
        parts, share, near = {}, {}, 9.0
        for variant in VARIANTS:
            for el in range(-8, 66):
                Q = rig.posed(P, el=el, variant=variant)
                W = World({n.split('|', 1)[1]: x for n, x in Q.items()})
                s, who, nr = cone(W, eye, 0.0, el)
                share[el] = max(share.get(el, 0), s)
                near = min(near, nr)
                for k, v in who.items():
                    p = parts.setdefault(k, {'share': 0.0, 'elev': []})
                    p['share'] = round(max(p['share'], v), 3)
                    p['elev'].append(el)
        for p in parts.values():
            p['elev'] = ranges(p['elev'], 1)
        res['gunner ' + name] = {'eye': eye, 'blocked_max': round(max(share.values()), 3),
                                 'blocked_by_elev': {el: round(share[el], 3) for el in (-8, -4, 0, 15, 30, 45, 65)},
                                 'nearest': round(near, 3), 'parts': dict(sorted(parts.items(), key=lambda x: -x[1]['share'])[:12])}
        say('camera gunner', name, res['gunner ' + name]['blocked_max'], res['gunner ' + name]['blocked_by_elev'])
        for k, p in list(res['gunner ' + name]['parts'].items())[:8]:
            say('     ', k, p)
    # командир: панорама на мачте; корпус в кадре при взгляде вниз — норма и не считается
    eye = CAMS['commander']
    for gun_el in (-8, 0, 30, 65):
        for variant in VARIANTS:
            Q = rig.posed(P, el=gun_el, variant=variant)
            W = World({n.split('|', 1)[1]: x for n, x in Q.items()})
            rows = {}
            for el in (-10, 0, 20, 45):
                blocked, who = {}, {}
                for az in range(0, 360, 4):
                    s, w, nr = cone(W, eye, az, el, tan_v=0.07)          # узкий режим: центр кадра
                    if s > 0.15:
                        blocked[az] = s
                        for k, v in w.items():
                            who[k] = max(who.get(k, 0), v)
                rows[el] = {'azimuths': ranges(blocked, 4),
                            'by': [k for k, v in sorted(who.items(), key=lambda x: -x[1])[:5]]}
            res['commander gun %d %s' % (gun_el, variant)] = rows
            say('camera commander gun', gun_el, variant, {k: (v['azimuths'], v['by'][:3]) for k, v in rows.items()})
    R['cameras'] = res

old = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
old.update(R)
json.dump(old, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
say('written', out)
