# Этап 2: пересечения новых узлов в движении (BVH-перекрытие треугольников, без запаса).
# blender -b --factory-startup -P stage2_check.py -- <donor.obj> <donor.json> <new.obj> <new.json> <tubes.obj> <выход.json>
# Координаты замеров: X влево, Y вверх, Z вперёд. Азимут и поворот модуля — от носа влево, возвышение — вверх.
# В отчёт идут только пары, где участвует хотя бы одна своя деталь (donor с donor — как у RHS).
import json, math, re, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

donor_obj, donor_json, new_obj, new_json, tubes_obj, out = sys.argv[sys.argv.index('--') + 1:][:6]
D = json.load(open(donor_json, encoding='utf-8'))
N = json.load(open(new_json, encoding='utf-8'))
PT = {k: np.array(v) for k, v in D['points'].items()}
PIV = {k: np.array(v) for k, v in N['pivots'].items()}


def read(path):
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f '):
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            objs.setdefault(name, []).extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
    V = np.array(v)
    res = {}
    for n, tris in objs.items():
        used = sorted({i for t in tris for i in t})
        back = {i: k for k, i in enumerate(used)}
        res[n] = (V[used], [tuple(back[i] for i in t) for t in tris])
    return res


donor = read(donor_obj)
own = dict(read(new_obj))
for extra in tubes_obj.split(','):                     # трубы мортирок и, с этапа 3, пулемёт RHS
    own.update(read(extra))
ALL = {**donor, **own}


def bones(*names, src=None):
    return [n for n in (src or ALL) if n.split('|')[1 if n.startswith('dn|') else 0] in names]


HULL = bones('hull') + bones('ach_armor')
DRIVER = bones('poklop_driver')
TURRET = bones('otocvez', 'damagevez', 'ejectport', 'antena1', 'smokecap1', 'smokecap2', 'smokecap3', 'smokecap4', 'smokecap5', 'smokecap6', 'ach_armor_turret') + bones('antena2', src=own)
HATCH = {'gunner': bones('poklop_gunner'), 'commander': bones('poklop_commander'), 'driver': DRIVER}
COM = bones('commander_turret')
GUN = bones('autoloader', 'recoilhlaven')
PANO = bones('ach_pano_turret')
MODY = bones('ach_mod_turret')
MODG = bones('ach_mod_gun')


def label(n):
    """имя без номеров экземпляра: slat_bar_l3_lo2 -> slat_bar."""
    if n.startswith('dn|'):
        return 'донор ' + n[3:]
    b, name = n.split('|')
    if name.startswith('rhs_tube'):
        return 'труба RHS'
    return re.sub(r'(_[lr]?-?\d+)+(_(lo|up)\d*)?$|_[lr](\d+)?(_\w+)?$', '', name) or name


def yaw(v, centre, deg):
    a = math.radians(deg)
    q = v - centre
    out_ = q.copy()
    out_[:, 0] = q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a)
    out_[:, 2] = q[:, 2] * math.cos(a) - q[:, 0] * math.sin(a)
    return out_ + centre


def pitch(v, centre, deg):
    a = math.radians(deg)
    q = v - centre
    out_ = q.copy()
    out_[:, 2] = q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)
    out_[:, 1] = q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a)
    return out_ + centre


def rotate(v, p0, p1, deg):
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    a = math.radians(deg)
    q = v - p0
    return p0 + q * math.cos(a) + np.cross(d, q) * math.sin(a) + np.outer(q @ d, d) * (1 - math.cos(a))


class Group:
    """набор объектов с общим BVH."""
    def __init__(self, names, move=None):
        verts, tris, owner = [], [], []
        for n in names:
            v, t = ALL[n]
            if move:
                v = move(n, v)
            b = len(verts)
            verts.extend(Vector(p) for p in v)
            tris.extend(tuple(b + i for i in x) for x in t)
            owner.extend([n] * len(t))
        self.owner = owner
        self.tree = BVHTree.FromPolygons(verts, tris, epsilon=0.0) if tris else None

    def hits(self, other, skip=None):
        if not self.tree or not other.tree:
            return set()
        res = set()
        for i, j in self.tree.overlap(other.tree):
            a, b = self.owner[i], other.owner[j]
            if a == b or (a.startswith('dn|') and b.startswith('dn|')) or (skip and skip(a, b)):
                continue
            res.add((label(a), label(b)))
        return res


# крышки люков: знак поворота — тот, при котором крышка поднимается
HATCH_AXIS = {'gunner': ('osa_poklop_gunner', 90), 'commander': ('osa_poklop_commander', 90), 'driver': ('osa_poklop_driver', 120)}
OPEN = {}
for k, (axis, ang) in HATCH_AXIS.items():
    p0, p1 = PT[axis][0], PT[axis][1]
    v = np.concatenate([ALL[n][0] for n in HATCH[k]])
    sign = max((1, -1), key=lambda s: rotate(v, p0, p1, s * ang)[:, 1].mean())
    OPEN[k] = lambda n, w, p0=p0, p1=p1, a=sign * ang: rotate(w, p0, p1, a)

report = {}


def note(test, pairs, where):
    for p in pairs:
        report.setdefault(test, {}).setdefault(' × '.join(p), []).append(where)


AX = PT['osaveze'][0]
TR = PT['osahlavne'][0]
PX = PIV['pano_axis']
MA = PIV['module_axis']
MT = PIV['module_trunnion']


def turret_state(az, el, mod=0.0, melev=0.0):
    def move(n, v):
        if n in GUN:
            v = pitch(v, TR, el)
        elif n in MODG:
            v = yaw(pitch(v, MT, melev), MA, mod)
        elif n in MODY:
            v = yaw(v, MA, mod)
        elif n in PANO:
            v = yaw(v, PX, mod)
        return yaw(v, AX, az)
    return move


# 1. башня по кругу против корпуса и корпусной брони (орудие -5…+16°, люки закрыты)
hull = Group(HULL + DRIVER)
turret_names = TURRET + HATCH['gunner'] + HATCH['commander'] + COM + PANO + MODY + MODG
for az in range(0, 360, 5):
    note('башня против корпуса', Group(turret_names, turret_state(az, 0)).hits(hull), az)
    for el in (-5, -3, -1, 0, 4, 8, 12, 16):
        note('орудие против корпуса', Group(GUN, turret_state(az, el)).hits(hull), (az, el))
# 1б. открытый люк водителя
dopen = Group(DRIVER, OPEN['driver'])
for az in range(0, 360, 5):
    for el in (-5, 0, 8, 16):
        note('открытый люк водителя', Group(GUN + TURRET, turret_state(az, el)).hits(dopen, skip=lambda a, b: False), (az, el))

# 1в. для сравнения: где ствол самого донора пересекает корпус самого донора (без своих деталей)
dhull = Group(bones('hull', src=donor))
dgun = bones('recoilhlaven', src=donor)
for az in range(0, 360, 5):
    for el in (-5, -3, -1):
        g = Group(dgun, turret_state(az, el))
        if g.tree.overlap(dhull.tree):
            report.setdefault('для сравнения: ствол донора в корпус донора', {}).setdefault('донор recoilhlaven × донор hull', []).append((az, el))

# 2. орудие против башни
static = Group(TURRET + HATCH['gunner'] + HATCH['commander'] + COM + PANO + MODY + MODG)
for el in range(-5, 17):
    note('орудие против башни', Group(GUN, lambda n, v: pitch(v, TR, el)).hits(static), el)

# 3. модуль против башни, панорамы и люков (панорама повёрнута вместе с модулем)
own_post = re.compile(r'mod_flange|mod_column|mod_bracket')
for state in ('люки закрыты', 'люки открыты'):
    hatches = HATCH['gunner'] + HATCH['commander']
    base = Group(TURRET + COM + hatches + GUN, lambda n, v: OPEN['gunner' if n in HATCH['gunner'] else 'commander'](n, v) if state == 'люки открыты' and n in hatches else v)
    for mod in range(0, 360, 5):
        pano = Group(PANO, lambda n, v: yaw(v, PX, mod))
        for el in range(-10, 61, 5):
            g = Group(MODY + MODG, turret_state(0, 0, mod, el))
            note('модуль, ' + state, g.hits(base, skip=lambda a, b: bool(own_post.search(b))), (mod, el))
            note('модуль, ' + state, g.hits(pano), (mod, el))

# 3б. качающаяся часть (люлька, ПКТ, короб, рукав) против вилки; палец цапфы в проушине не в счёт
yoke = Group(MODY)
bearing = re.compile(r'trunnion|bearing|yoke_arm|yoke_sight')
for el in range(-10, 61, 2):
    g = Group(MODG, lambda n, v: pitch(v, MT, el))
    note('качающаяся часть против вилки', g.hits(yoke, skip=lambda a, b: bool(re.search('trunnion', a) and bearing.search(b))), el)

# 4. головка панорамы против башни
base = Group(TURRET + COM + HATCH['gunner'] + HATCH['commander'] + GUN)
for mod in range(0, 360, 5):
    note('панорама', Group(PANO, lambda n, v: yaw(v, PX, mod)).hits(base), mod)

# 5. открытые люки против своих неподвижных деталей
for k in ('gunner', 'commander'):
    h = Group(HATCH[k], OPEN[k])
    note('открытый люк: ' + k, h.hits(Group([n for n in TURRET + PANO + MODY + MODG if n in own])), 0)

# 6. свои неподвижные детали против донора в покое (кроме опор и распорок, которые входят в него нарочно)
EMBED = re.compile(r'_arm|foot|_leg|seat|bracket|mount|flange|housing|post|band|sensor_base|neck|race|ring')
mine_static = [n for n in own if not EMBED.search(n)]
note('в покое против донора', Group(mine_static).hits(Group(list(donor))), 0)

# 7. что видит камера панорамы и куда бьёт ПКТМ (луч 15 м; модуль и панорама повёрнуты вместе, люки закрыты)
CAM = PIV['pano_camera']
MUZ = PIV['module_muzzle']
body = TURRET + COM + HATCH['gunner'] + HATCH['commander'] + HULL + DRIVER + GUN
sight = {'камера панорамы': {}, 'ствол ПКТМ': {}}
for el in (-5, 0, 5, 10, 20):
    for mod in range(0, 360, 2):
        for who, origin, centre, movers in (('камера панорамы', CAM, PX, PANO + MODY + MODG), ('ствол ПКТМ', MUZ, MA, MODY + MODG + PANO)):
            def move(n, v, mod=mod, el=el):
                if n in MODG:
                    return yaw(pitch(v, MT, el), MA, mod)
                if n in MODY:
                    return yaw(v, MA, mod)
                if n in PANO:
                    return yaw(v, PX, mod)
                return v
            exclude = set(PANO) if who == 'камера панорамы' else set(MODG)
            scene_ = Group([n for n in body + movers if n not in exclude], move)
            a, e = math.radians(mod), math.radians(el)
            direction = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
            if who == 'камера панорамы':
                start = yaw(CAM[None, :], PX, mod)[0]
            else:
                start = yaw(pitch(MUZ[None, :], MT, el), MA, mod)[0]
            hit = scene_.tree.ray_cast(Vector(start + direction * 0.015), Vector(direction), 15.0)
            if hit[0] is not None:
                sight[who].setdefault(el, []).append([mod, label(scene_.owner[hit[2]]), round(hit[3], 2)])
json.dump(sight, open(out.replace('.json', '_sight.json'), 'w', encoding='utf-8'), ensure_ascii=False)


def sectors(angles):
    runs = []
    for a in sorted(angles):
        if runs and a - runs[-1][1] <= 2:
            runs[-1][1] = a
        else:
            runs.append([a, a])
    return ', '.join('%d…%d' % tuple(r) for r in runs)


for who, by in sight.items():
    print('== помехи:', who, '(азимут от носа влево)')
    for el in sorted(by):
        what = {}
        for mod, name, dist in by[el]:
            what.setdefault(name, []).append(mod)
        for name, angles in sorted(what.items(), key=lambda x: -len(x[1])):
            print('   возвышение %3d: %-28s %s' % (el, name, sectors(angles)))

summary = {}
for test, pairs in report.items():
    summary[test] = {k: {'n': len(v), 'where': v[:400]} for k, v in sorted(pairs.items(), key=lambda x: -len(x[1]))}
json.dump(summary, open(out, 'w', encoding='utf-8'), ensure_ascii=False)


def span(w):
    if not isinstance(w[0], (list, tuple)):
        return '%s…%s' % (min(w), max(w))
    a, e = [x[0] for x in w], [x[1] for x in w]
    return 'угол %d…%d (%d значений), возвышение %d…%d' % (min(a), max(a), len(set(a)), min(e), max(e))


for test, pairs in summary.items():
    print('==', test, '— пар', len(pairs))
    for k, v in list(pairs.items())[:25]:
        print('   %-55s %4d  %s' % (k, v['n'], span(v['where'])))
for t in ('башня против корпуса', 'орудие против корпуса', 'открытый люк водителя', 'орудие против башни', 'модуль, люки закрыты', 'модуль, люки открыты', 'качающаяся часть против вилки', 'панорама', 'открытый люк: gunner', 'открытый люк: commander', 'в покое против донора'):
    if t not in summary:
        print('==', t, '— чисто')
