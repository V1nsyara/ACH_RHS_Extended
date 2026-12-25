# Этап 5: проверки расчёта и боеукладки точными сетками (пересечения треугольников манекена и машины).
# blender -b --factory-startup -P stage5_check.py -- <hk.obj> <axes.json> <model.cfg> <memory.json> <data.json> <dump.json> <rhs.obj> <выход.json> <часть>
# части (независимы, идут параллельно): stand | seat | move | ammo
import json, os, sys
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S
import stage2_kin as K
import stage3_kin as K3
import stage5_crew as C5
from stage2_hits import bvh

R = C5.R
obj, axes, cfg, mem, data, dump, rhs_obj, out, part = sys.argv[sys.argv.index('--') + 1:][:9]
m, crew = K.Model(obj, axes), C5.Crew(data, dump, axes)
GUN = m.of(*K.GUN_BONES)
SUP = m.of(*m.support)
HULL = m.of('rhs', 'new', 'rest')
MOUNT, AMMO = m.of('ach_mount'), m.of('ach_ammo')
AZ = sorted(set(range(-45, 46, 5)) | {k * 2.5 for k in range(-8, 9)}, key=float)      # внутри ±20° — через 2,5°
AZ = [int(a) if a == int(a) else a for a in AZ]
EL = (-5, 0, 10, 20, 30, 40, 50, 60, 72)
AXIS = np.array([0, 0, -1.84])
O = {}


def owner(faces):
    return [f for f in faces for _ in range(1, len(f[2]) - 1)]


class Body:
    """кожа манекена деревом; треугольник -> часть тела."""
    def __init__(self, p):
        self.p = p
        self.t = bvh(p, crew.faces)
        self.v = np.asarray(p)[np.unique(crew.man.tris)]


class Target:
    def __init__(self, v, faces):
        self.v, self.f, self.t, self.o = v, faces, bvh(v, faces), owner(faces)


GROUP = [crew.group(int(t[0])) for t in crew.man.tris]


def touch(body, target, skip=None):
    """-> {'часть тела / узел': число пар}."""
    r = {}
    for i, j in body.t.overlap(target.t):
        node = S.node(target.o[j])
        if skip and skip(i, node, j):
            continue
        k = '%s / %s' % (GROUP[i], node)
        r[k] = r.get(k, 0) + 1
    return r


def turned(p, az):
    M = K.rot([0, 1, 0], az, AXIS)
    return p @ M[:3, :3].T + M[:3, 3]


def merge(store, r, tag):
    for k, n in r.items():
        s = store.setdefault(k, {'n': 0, 'at': []})
        s['n'] = max(s['n'], n)
        s['at'].append(tag)


SOLE = lambda p, i: p[crew.man.tris[i]][:, 1].min() < 0.60          # подошва на настиле 0,556…0,574


def stand():
    J = lambda G, b: crew.man.joint(G, b) * R.FLIP
    base = m.pose(0, 0, 0, 1.0, True)
    still = {k: Target(base, f) for k, f in (('корпус', HULL), ('тумба', MOUNT), ('опоры', SUP), ('боеукладка', AMMO))}
    poses = {(w, s): crew.pose(w, s) for w in C5.ROLES for s in ('stand', 'stand_dead')}
    bodies = {k: Body(p) for k, (_, p) in poses.items()}
    # 1. орудие: поза поворачивается с ним, поэтому азимут не важен
    O['gun'] = {'%s %s' % k: {} for k in poses}
    for e in EL:
        for kick in (0.0, 0.2):
            g = Target(m.pose(0, e, kick, 1.0, True), GUN)
            for k, b in bodies.items():
                merge(O['gun']['%s %s' % k], touch(b, g), '%d°/%.1f' % (e, kick))
    # 2. неподвижное: азимуты
    O['still'] = {}
    O['deck'] = {}
    foot = np.array(['foot' in b or 'toe' in b for b in crew.bone])
    for k, (G, p) in poses.items():
        name = '%s %s' % k
        O['still'][name], sup, zone = {}, [], []
        for az in AZ:
            q = turned(p, az)
            b = Body(q)
            for t in still.values():
                merge(O['still'][name], touch(b, t, lambda i, node, j: node.startswith('platform') and (k[1] == 'stand_dead' or (GROUP[i] == 'ступня' and SOLE(q, i)))), az)
            on = q[foot & (q[:, 1] < 0.60)] if k[1] == 'stand' else q[q[:, 1] < 0.60]
            sup.append(float(np.mean((np.abs(on[:, 0]) <= 0.64) & (on[:, 2] >= -3.49) & (on[:, 2] <= -2.49))))
        O['deck'][name] = {str(a): round(s * 100) for a, s in zip(AZ, sup)}
    # 3. друг друга
    O['mates'] = {}
    for a in ('stand', 'stand_dead'):
        for b in ('stand', 'stand_dead'):
            O['mates']['наводчик %s — заряжающий %s' % (a, b)] = len(bodies['gunner', a].t.overlap(bodies['loader', b].t))
    # 4. руки и глаз наводчика (одинаковы во всём секторе: штурвалы и прицел на той же кости)
    G, p = poses['gunner', 'stand']
    wheel = {'правая — поворот': ('right', np.array([0.4029, 1.7939, -2.5301]), np.array([0, 0, 1.0])),
             'левая — подъём': ('left', np.array([0.5202, 1.5740, -2.2599]), np.array([0.968, 0.205, -0.145]))}
    O['hands'] = {}
    gt = Target(base, m.of('otocvez', 'handleelevw', 'handleelev'))
    for what, (s, c, n) in wheel.items():
        n = n / np.linalg.norm(n)
        f, nb = crew.man.hand_bind[s]
        palm = R.app(G[s + 'hand'], crew.man.P[s + 'hand'] + f * R.PALM_F + nb * R.PALM_N) * R.FLIP
        d = palm - c
        ax = float(d @ n)
        rad = float(np.linalg.norm(d - n * ax))
        ids = [i for i, b in enumerate(crew.bone) if b.startswith(s + 'hand')]
        near = min(gt.t.find_nearest(Vector(p[i]))[3] for i in ids)
        O['hands'][what] = {'до обода_мм': round(float(np.hypot(rad - 0.100, ax)) * 1000), 'кожа до металла_мм': round(near * 1000, 1)}
    eye = crew.man.eye(G) * R.FLIP
    look = G['head'][0] @ np.array([0, 0, -1.0]) * R.FLIP
    O['eye'] = {'глаз': np.round(eye, 4).tolist(), 'до торца окуляра_мм': round((-2.5648 - eye[2]) * 1000, 1),
                'мимо оси_мм': round(float(np.hypot(eye[0] - 0.5808, eye[1] - 2.0203)) * 1000, 1), 'взгляд от оси_°': round(float(np.degrees(np.arccos(min(1, look[2] / np.linalg.norm(look))))), 1)}
    O['height'] = {'%s %s' % k: [round(float(p[:, 1].min()), 3), round(float(p[:, 1].max()), 3)] for k, (_, p) in poses.items()}
    # запас заряжающего до отката
    lb = bodies['loader', 'stand'].v
    O['recoil_gap_mm'] = round(min(min(t.t.find_nearest(Vector(q))[3] for q in lb[::3]) for t in
                                   (Target(m.pose(0, e, 0.2, 1.0, True), m.of('recoil', 'otochlaven')) for e in EL)) * 1000)


def seat():
    trav = m.pose(0, 1, 0, 0.0, False)
    T = {'орудие': GUN, 'опоры': SUP, 'тумба': MOUNT, 'боеукладка': AMMO, 'корпус': HULL}
    T = {k: Target(trav, f) for k, f in T.items()}
    O['seated'] = {}
    bodies = {}
    cases = [(w, 'sit', None) for w in C5.ROLES] + [(w, 'sit_dead', None) for w in C5.ROLES]
    cases += [(w, s, None) for w in C5.CAB for s in ('live', 'dead')]
    for w, s, n in cases:
        G, p = crew.pose(w, s, 0.0, 0.0, n)
        b = bodies[w, s] = Body(p)
        O['seated']['%s %s' % (w, s)] = {k: touch(b, t) for k, t in T.items()}
        O['seated']['%s %s' % (w, s)]['ниже подушки_мм'] = round((1.270 - float(p[[i for i, x in enumerate(crew.bone) if x in ('pelvis',) or 'upleg' in x], 1].min())) * 1000) if w in C5.ROLES else None
    # то же у самой RHS: свои места кузова M1152 (прокси cargo.002, cargo.003) в её неизменённом корпусе
    r = K.Model(rhs_obj, axes)
    rt = Target(r.v, r.of(*r.groups))
    O['rhs'] = {}
    for w, at, yaw in (('gunner', (0.750, 1.485, -0.467), -90), ('loader', (-0.703, 1.481, -0.506), 90)):
        for s, n in (('sit', C5.SEAT), ('sit_dead', C5.SEAT_DEAD)):
            p = crew.man.skin(crew.man.place(crew.rtm(n), at, yaw)) * R.FLIP
            O['rhs']['%s %s' % (w, s)] = touch(Body(p), rt)
    for w in C5.CAB:
        for s in ('live', 'dead'):
            O['rhs']['%s %s' % (w, s)] = touch(bodies[w, s], rt)
    # кабина против орудия и опор в бою: весь сектор
    O['cab_fire'] = {}
    for az in AZ:
        for e in EL:
            g = Target(m.pose(az, e, 0.2, 1.0, True), GUN)
            for (w, s), b in bodies.items():
                if w in C5.CAB:
                    merge(O['cab_fire'].setdefault('%s %s' % (w, s), {}), touch(b, g), '%g/%d' % (az, e))
    st = Target(m.pose(0, 0, 0, 1.0, True), SUP + MOUNT)
    for (w, s), b in bodies.items():
        if w in C5.CAB:
            merge(O['cab_fire'].setdefault('%s %s' % (w, s), {}), touch(b, st), 'опоры')
    O['seat_mates'] = {'%s — %s' % (a, b): len(bodies['gunner', a].t.overlap(bodies['loader', b].t)) for a in ('sit', 'sit_dead') for b in ('sit', 'sit_dead')}


def move():
    E = K3.Engine(cfg, mem)
    worst, jump, last = 0.0, 0.0, {}
    n = 400
    for k in range(n + 1):
        d = k / n
        M = E.matrices(d)
        for w in C5.ROLES:
            at0 = np.array(crew.A['crew'][w]['bench'])
            A = M['crew_' + w]
            p = A[:3, :3] @ at0 + A[:3, 3]
            y0 = np.radians(crew.A['crew'][w]['bench_yaw'])
            f = A[:3, :3] @ np.array([np.sin(y0), 0, np.cos(y0)])
            q, yaw = crew.place(w, d, 0.0)
            y = np.radians(yaw)
            worst = max(worst, float(np.linalg.norm(p - q)), float(np.linalg.norm(f - [np.sin(y), 0, np.cos(y)])))
            if w in last:
                jump = max(jump, float(np.linalg.norm(p - last[w])))
            last[w] = p
    O['engine_vs_axes_mm'] = round(worst * 1000, 2)
    O['max_step_mm'] = round(jump * 1000, 1)
    O['step_time_ms'] = 12000 / n
    O['track'] = []
    for d in (0.0, 0.4, 0.8, 0.82, 0.84, 0.86, 0.88, 0.9, 0.92, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99, 1.0):
        v = m.pose(0, 0, 0, d, None)
        T = Target(v, GUN + SUP + MOUNT + AMMO + HULL)
        row = {'ход': d}
        for w in C5.ROLES:
            at, yaw = crew.place(w, d, 0.0)
            row[w] = {'прокси': np.round(at, 2).tolist(), 'курс': round(yaw), 'сидя': touch(Body(crew.pose(w, 'sit', d)[1]), T), 'стоя': touch(Body(crew.pose(w, 'stand', d)[1]), T, lambda i, node, j: node.startswith('platform') and GROUP[i] == 'ступня')}
        O['track'].append(row)


def ammo():
    v = m.pose(0, 0, 0, 0.0, False)
    A = Target(v, AMMO)
    O['ammo_gun'] = {}
    for az in AZ:
        for e in EL:
            for kick in (0.0, 0.2):
                for i, j in A.t.overlap(bvh(m.pose(az, e, kick, 1.0, True), GUN)):
                    O['ammo_gun'].setdefault('%d/%d' % (az, e), 0)
                    O['ammo_gun']['%d/%d' % (az, e)] += 1
    O['ammo_supports'] = {}
    for d in np.linspace(0, 1, 21):
        n = len(A.t.overlap(bvh(m.pose(0, 1, 0, d, None), SUP)))
        if n:
            O['ammo_supports'][str(round(float(d), 2))] = n
    hull = Target(v, HULL + MOUNT)
    r = {}
    lo = {}
    for i, j in A.t.overlap(hull.t):
        k = S.node(hull.o[j])
        r[k] = r.get(k, 0) + 1
    O['ammo_hull'] = r
    # каждая стойка опирается: расстояние от низа полозьев до корпуса
    ids = np.unique([i for f in AMMO for i in f[2]])
    q = v[ids]
    O['rest_gap_mm'] = {}
    for name, sel in (('передний', np.abs(q[:, 0]) < 0.6), ('арка левая', q[:, 0] > 0.7), ('арка правая', q[:, 0] < -0.7)):
        low = q[sel][q[sel][:, 1] < q[sel][:, 1].min() + 0.001]
        g = [hull.t.ray_cast(Vector(p) + Vector((0, 0.02, 0)), Vector((0, -1, 0)), 0.2)[3] for p in low]
        g = [x - 0.02 for x in g if x is not None]
        O['rest_gap_mm'][name] = [round(min(g) * 1000, 1), round(max(g) * 1000, 1)] if g else None
        O.setdefault('box', {})[name] = [np.round(q[sel].min(0), 3).tolist(), np.round(q[sel].max(0), 3).tolist()]


{'stand': stand, 'seat': seat, 'move': move, 'ammo': ammo}[part]()
json.dump(O, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CHECK done', part)
