# Этап 5: проверки поз расчёта по записанным RTM (дамп write_rtm.js): касания манекена Армы с машиной в движении,
# друг с другом и со своим телом, с глубиной; ступни, таз, глаз у окуляра, руки на штурвалах и M240B.
# blender -b --factory-startup -P stage5_check.py -- <data.json> <poses.json> <дамп.json> <временная папка> <выход check.json> [разделы]
# Координаты — замеры (X влево, Y вверх, Z вперёд). Курс круга — направление ствола от носа (180 = назад, как построено).
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools', 'crew'))
sys.path.insert(0, HERE)
import crew_scene as S
from crew_scene import Obstacle, Log, touches, label

argv = sys.argv[sys.argv.index('--') + 1:]
data, poses, dump, tmp, out = argv[:5]
only = argv[5:]
C = S.Crew(data, poses, dump, tmp)
rig, D, man = C.rig, C.D, C.man
P = rig.P
part = lambda n: n.split('|')[-1]
R = json.load(open(out, encoding='utf-8')) if only and os.path.exists(out) else {}
OPEN = P['hatch_open_deg']
ELS = (47.0, 55.0, 64.0, 75.0, 85.0)
HEAD = list(range(0, 360, 3))


SUPPORT = ('disc', 'deck_tread', 'step_deck', 'bolt_disc')


def on_support(bp, n, depth):
    return bp.startswith('ступня') and n.startswith(SUPPORT) and depth < 0.035


def run(key, fn):
    if only and key not in only:
        return
    print('---', key, flush=True)
    R[key] = fn()
    json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


# ================= стоящие на круге =================
def stand_static_world():
    hull = C.hull_near((-2.3, 0.9, -4.2), (2.3, 4.2, 0.6))
    return {**hull, **C.lids_set(), **D.stow, **rig_bone('hinge_base', 'mortar_base')}


def rig_bone(*b):
    return {n: rig.M[n] for n in rig.bone(*b)}


def standing():
    res = {}
    world = Obstacle({**stand_static_world(), **rig.hatches(OPEN)}, solid=lambda n: not n.startswith('корпус') and not n.startswith('rhs'))
    for who in ('Gunner', 'Loader'):
        body = C.body(who)
        # 1. по всему кругу против корпуса, боеукладки, раскрытых створок
        log = Log()
        for h in HEAD:
            log.add(touches(body.turned(rig.axis, h - 180.0), world), h)
        res[who + ': по кругу против машины (створки раскрыты)'] = log.out(3)
        # 2. створки в ходу
        log = Log()
        for deg in range(0, int(OPEN), 9):
            fl = Obstacle(rig.hatches(deg))
            for h in range(0, 360, 12):
                log.add(touches(body.turned(rig.axis, h - 180.0), fl), deg)
        res[who + ': створки в ходу (угол раскрытия, любой курс)'] = log.out()
        # 3. миномёт: круг, и качающаяся часть на всех возвышениях и в откате (в осях круга)
        res[who + ': против круга (кроме подошв на опоре)'] = (lambda l: (l.add(touches(body, Obstacle(rig_bone('otocvez'))), 'всегда', on_support), l.out())[1])(Log())
        log = Log()
        for el in range(47, 86):
            log.add(touches(body, Obstacle(rig.elevated(float(el)))), el)
        res[who + ': против ствола, люльки, прицела, опоры (возвышение)'] = log.out(1)
        log = Log()
        for el in range(47, 86, 2):
            log.add(touches(body, Obstacle(rig.elevated(float(el), P['recoil_travel']))), el)
        res[who + ': то же в откате 0,12 м (возвышение)'] = log.out(2)
    g, l = C.body('Gunner'), C.body('Loader')
    res['наводчик против заряжающего'] = (lambda x: (x.add(touches(g, Obstacle(l.mesh('Loader'), solid=lambda n: False)), 'всегда'), x.out())[1])(Log())
    return res


def standing_dead():
    res = {}
    world = Obstacle({**stand_static_world(), **rig.hatches(OPEN)}, solid=lambda n: not n.startswith('корпус') and not n.startswith('rhs'))
    for who in ('Gunner_Dead', 'Loader_Dead'):
        body = C.body(who)
        log = Log()
        for h in range(0, 360, 6):
            log.add(touches(body.turned(rig.axis, h - 180.0), world), h)
        res[who + ': по кругу против машины'] = log.out(6)
        log = Log()
        log.add(touches(body, Obstacle(rig_bone('otocvez'))), 'круг', on_support)
        for el in range(47, 86):
            log.add(touches(body, Obstacle(rig.elevated(float(el)))), el)
        res[who + ': против миномёта (возвышение)'] = log.out()
        other = 'Loader' if who.startswith('Gunner') else 'Gunner'
        log = Log()
        for o in (other, other + '_Dead'):
            log.add(touches(body, Obstacle(C.body(o).mesh(o), solid=lambda n: False)), o)
        res[who + ': против соседа'] = log.out()
    return res


def ffv():
    """ванильная FFV vehicle_turnout_2 на прокси заряжающего: поворот прицеливания вокруг прокси, круг и машина."""
    res = {}
    proxy = C.poses['loader_out']['proxy']
    world = Obstacle({**rig_bone('otocvez'), **rig.elevated(64.0)})
    for name in ('vt2idle', 'vt2aim'):
        G = man.place(man.ref(name), proxy, C.poses['loader_out']['yaw'])
        base = C.body_from(G)
        res[name + ': подошвы y'] = round(float(base.v[:, 1].min()), 3)
        log = Log()
        for a in range(0, 360, 15):
            b = base.turned(np.array([proxy[0], 0, proxy[2]]), a)
            for el in (47.0, 64.0, 85.0):
                log.add(touches(b, Obstacle({**rig_bone('otocvez'), **rig.elevated(el)})), a)
            log.add(touches(b, Obstacle(C.body('Gunner').mesh('Gunner'), solid=lambda n: False)), a)
        res[name + ': против миномёта и наводчика (поворот от своей позы)'] = log.out(15)
        ws = Obstacle(stand_static_world(), solid=lambda n: not n.startswith('корпус') and not n.startswith('rhs'))
        log = Log()
        for h in range(0, 360, 12):
            for a in range(0, 360, 45):
                log.add(touches(base.turned(np.array([proxy[0], 0, proxy[2]]), a).turned(rig.axis, h - 180.0), ws), h)
        res[name + ': против машины (курс круга, любой поворот)'] = log.out(12)
    return res


# ================= сидящие под закрытыми створками =================
SEATED = ('Gunner_In', 'Loader_In', 'Cmdr_In', 'Cargo5_In')


def seat_world():
    hull = C.hull_near((-1.6, 0.6, -2.4), (1.6, 2.5, 0.6))
    return {**hull, **C.lids_set({}), **rig_bone('stowed', 'mortar_base', 'hinge_base'), **rig.hatches(0), **D.stow}


def seated(dead):
    res = {}
    W = Obstacle(seat_world(), solid=lambda n: not n.startswith('корпус') and not n.startswith('rhs'))
    names = [n + ('_Dead' if dead else '') for n in SEATED]
    for n in names:
        body = C.body(n)
        log = Log()
        log.add(touches(body, W), 'всегда')
        res[n + ': против машины'] = log.out()
        ids = body.v[:, 1]
        res[n + ': макушка y'] = round(float(ids.max()), 3)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            log = Log()
            log.add(touches(C.body(a), Obstacle(C.body(b).mesh(b), solid=lambda n: False)), 'всегда')
            if log.d:
                res['%s против %s' % (a, b)] = log.out()
    flaps = Log()
    for deg in range(0, int(OPEN) + 1, 9):
        fl = Obstacle(rig.hatches(deg))
        for n in names:
            flaps.add({(n + ' ' + bp, name): d for (bp, name), d in touches(C.body(n), fl).items()}, deg)
    res['створки в ходу против сидящих (угол раскрытия)'] = flaps.out()
    return res


def rhs_seat_compare():
    """сидячие позы RHS на тех же местах в немодифицированном салоне: какие касания — сама посадка."""
    res = {}
    rhs = C.rhs_hull((-1.6, 0.6, -2.4), (1.6, 2.5, 0.6))
    W = Obstacle(rhs, solid=lambda n: False)
    for name, ref, proxy, yaw in (('RHS TC_in (пятый номер, своё место)', 'tc_in', (0.6, 1.921, -0.631), -90.0),
                                  ('RHS Gunner_in (командир)', 'cmd_in', (-0.461, 1.942, -0.616), 0.0)):
        log = Log()
        log.add(touches(C.body_from(man.place(man.ref(ref), proxy, yaw)), W), 'всегда')
        res[name] = log.out()
    W2 = Obstacle(C.rhs_hull((-0.6, 0.9, -2.0), (1.6, 3.4, 0.4)), solid=lambda n: False)
    for ref in ('tc_out', 'vt2idle'):
        log = Log()
        log.add(touches(C.body_from(man.place(man.ref(ref, -1), (0.6, 1.921, -0.631), -90.0)), W2), 'всегда')
        res['RHS %s (пятый номер высунут, своё место)' % ref] = log.out()
    for ref in ('tc_in', 'cmd_in', 'm240', 'vt2idle'):
        res['RHS/ваниль %s: своё тело' % ref] = S.self_touch(C.body_from(man.place(man.ref(ref), (0, 0, 0), 0.0)))
    return res


# ================= командир =================
MG_AZ = list(range(-105, 91, 3))


def commander():
    res = {}
    hull = C.hull_near((-1.6, 0.9, -2.4), (0.9, 3.8, 0.9))
    for who in ('Cmdr', 'Cmdr_Dead'):
        body = C.body(who)
        high, low = {}, {}
        for n, (v, t) in hull.items():
            T = np.array(t)
            up = v[T][:, :, 1].mean(1) > 2.08
            high[n] = (v, [tuple(x) for x in T[up]])
            low[n] = (v, [tuple(x) for x in T[~up]])
        log = Log()
        log.add(touches(body, Obstacle(low, solid=lambda n: False)), 0)
        res[who + ': салон под крышей при курсе 0'] = log.out()
        targets = {
            'крыша и всё выше y 2,08': Obstacle(high, solid=lambda n: False),
            'салон под крышей (снаружи не видно)': Obstacle(low, solid=lambda n: False),
            'крышка командира открыта': Obstacle({k: v for k, v in C.lids_set({'rhs|hatch_commander': 120.0}).items() if 'commander' in k}, solid=lambda n: False),
            'левый люк открыт': Obstacle({k: v for k, v in C.lids_set({'rhs|hatch_front': 90.0}).items() if 'front' in k}, solid=lambda n: False),
            'левый люк закрыт': Obstacle({k: v for k, v in C.lids_set({}).items() if 'front' in k}, solid=lambda n: False),
            'дымы и рельс': Obstacle(D.bone('smoke', 'mg_rail')),
            'створки раскрыты': Obstacle({**rig.hatches(OPEN), **rig_bone('hinge_base')}),
            'боеукладка': Obstacle(D.stow),
        }
        logs = {k: Log() for k in targets}
        for az in MG_AZ:
            b = body.turned(D.axis, az)
            for k, ob in targets.items():
                logs[k].add(touches(b, ob), az)
        for k, l in logs.items():
            res['%s: %s (курс кронштейна)' % (who, k)] = l.out(3)
        log = Log()
        for deg in range(0, int(OPEN), 9):
            fl = Obstacle(rig.hatches(deg))
            for az in range(-105, 91, 15):
                log.add(touches(body.turned(D.axis, az), fl), deg)
        res[who + ': створки в ходу (угол раскрытия)'] = log.out()
        # пулемёт и кронштейн (в осях кронштейна, поза поворачивается вместе)
        log = Log()
        for el in range(-15, 21, 5):
            log.add(touches(body, Obstacle({**D.bone('mg_turret'), **D.mg_moving(float(el))}, solid=lambda n: not n.startswith('gun|'))), el)
        res[who + ': пулемёт и кронштейн (возвышение)'] = log.out(5)
        # пятый номер высунут (его прицеливание вокруг прокси) и расчёт на круге
        log = Log()
        p5 = C.poses['cargo_in']['proxy']
        for name in ('vt2idle', 'vt2aim', 'tc_out'):
            G = man.place(man.ref(name, -1), p5, -90.0)
            five = C.body_from(G)
            for a in range(-110, 111, 22):
                ob = Obstacle(five.turned(np.array([p5[0], 0, p5[2]]), a).mesh('пятый'), solid=lambda n: False)
                for az in range(-105, 91, 15):
                    log.add({(bp, n): d for (bp, n), d in touches(body.turned(D.axis, az), ob).items()}, az)
        res[who + ': пятый номер высунут (курс кронштейна)'] = log.out(15)
        crew = {}
        for h in range(0, 360, 12):
            for n in ('Gunner', 'Loader'):
                crew['%s@%d' % (n, h)] = (C.body(n).turned(rig.axis, h - 180.0).v, [tuple(t) for t in C.body(n).tris])
        ob = Obstacle(crew, solid=lambda n: False)
        log = Log()
        for az in MG_AZ:
            log.add(touches(body.turned(D.axis, az), ob), az)
        res[who + ': расчёт на круге, любой курс (курс кронштейна)'] = log.out(3)
    return res


def fifth_out():
    res = {}
    p5 = C.poses['cargo_in']['proxy']
    hull = C.hull_near((-0.6, 0.9, -2.0), (1.6, 3.4, 0.4))
    W = Obstacle({**hull, **{k: v for k, v in C.lids_set({'rhs|hatch_front': 90.0, 'rhs|hatch_commander': 120.0}).items()},
                  **D.bone('smoke'), **rig.hatches(OPEN)}, solid=lambda n: False)
    guns = {az: Obstacle(D.mg(az, 0), solid=lambda n: False) for az in range(-105, 91, 3)}
    for name in ('tc_out', 'vt2idle', 'vt2aim'):
        five = C.body_from(man.place(man.ref(name, -1), p5, -90.0))
        res[name + ': подошвы y'] = round(float(five.v[:, 1].min()), 3)
        log, rest, anyturn = Log(), Log(), Log()
        for a in range(-110, 111, 11):
            b = five.turned(np.array([p5[0], 0, p5[2]]), a)
            log.add(touches(b, W), a)
            for az, ob in guns.items():
                found = touches(b, ob)
                anyturn.add(found, az)
                if a == 0:
                    rest.add(found, az)
        res[name + ': против машины и открытых крышек (поворот)'] = log.out(11)
        res[name + ': M240B задевает, пятый номер смотрит прямо (курс кронштейна)'] = rest.out(3)
        res[name + ': M240B задевает при каком-то повороте пятого (курс кронштейна)'] = anyturn.out(3)
    return res


# ================= своё тело =================
def self_check():
    res = {}
    for n in C.names():
        found = S.self_touch(C.body(n))
        if found:
            res[n] = found
    return res


def transitions():
    res = {}
    W = Obstacle(seat_world(), solid=lambda n: not n.startswith('корпус') and not n.startswith('rhs'))
    Wo = Obstacle({**stand_static_world(), **rig_bone('otocvez'), **rig.elevated(64.0), **rig.hatches(OPEN)},
                  solid=lambda n: not n.startswith('корпус') and not n.startswith('rhs'))
    for n in ('Gunner_TurnOut', 'Loader_TurnOut', 'Cmdr_TurnOut', 'Cargo5_TurnOut'):
        worst = {}
        count = C.frames(n)
        for f in range(count):
            b = C.body(n, f)
            ob = Wo if n[0] in 'GL' else Obstacle({**C.hull_near((-1.6, 0.6, -2.0), (1.6, 3.4, 0.6)), **C.lids_set(), **D.stow}, solid=lambda x: False)
            for (bp, nm), d in touches(b, ob).items():
                k = '%s / %s' % (bp, label(nm))
                if d > worst.get(k, (0, 0))[0]:
                    worst[k] = (d, f)
        res[n] = [{'пара': k, 'глубина, см': round(d * 100, 1), 'кадр': '%d из %d' % (f, count - 1)} for k, (d, f) in sorted(worst.items(), key=lambda kv: -kv[1][0])[:8]]
    return res


run('контроль', C.control)
run('стоящие', standing)
run('стоящие_мёртвые', standing_dead)
run('FFV заряжающего', ffv)
run('сидящие', lambda: seated(False))
run('сидящие_мёртвые', lambda: seated(True))
run('посадка RHS для сравнения', rhs_seat_compare)
run('командир', commander)
run('пятый номер высунут', fifth_out)
run('своё тело', self_check)
run('переходы', transitions)
print('CHECK5 DONE')
