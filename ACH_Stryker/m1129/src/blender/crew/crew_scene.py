# Этап 5: общие для проверок и рендеров манекены расчёта из записанных RTM (дамп write_rtm.js).
# Координаты — замеры (X влево, Y вверх, Z вперёд).
import json, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (('..', '..', 'tools', 'crew'), ('..', 'mortar'), ('..', 'details')):
    sys.path.insert(0, os.path.join(HERE, *p))
import rig as R
import motion as K
import scene as Sc

SRC = os.path.abspath(os.path.join(HERE, '..', '..'))
FILE = {('gunner', 'out'): 'Gunner', ('gunner', 'out_kia'): 'Gunner_Dead', ('gunner', 'in'): 'Gunner_In', ('gunner', 'in_kia'): 'Gunner_In_Dead',
        ('loader', 'out'): 'Loader', ('loader', 'out_kia'): 'Loader_Dead', ('loader', 'in'): 'Loader_In', ('loader', 'in_kia'): 'Loader_In_Dead',
        ('commander', 'out'): 'Cmdr', ('commander', 'out_kia'): 'Cmdr_Dead', ('commander', 'in'): 'Cmdr_In', ('commander', 'in_kia'): 'Cmdr_In_Dead',
        ('cargo5', 'in'): 'Cargo5_In', ('cargo5', 'in_kia'): 'Cargo5_In_Dead'}
EYEPIECE = np.array([-0.235, 1.9027, -1.739])
WHEELS = {'правая на горизонтальном': (np.array([-0.283, 1.68, -1.65]), np.array([0.0, 1.0, 0.0]), 0.055, 'right'),
          'левая на боковом': (np.array([-0.255, 1.515, -1.995]), np.array([1.0, 0.0, 0.0]), 0.060, 'left')}
GRIPS = {'right': np.array([-0.476, 2.70, -0.163]), 'left': np.array([-0.4536, 2.787, -0.29])}


def part_name(b):
    s = ' л' if b.startswith('left') else ' п' if b.startswith('right') else ''
    t = b.replace('left', '').replace('right', '')
    if t.startswith('hand'):
        return 'кисть' + s
    if t.startswith('forearm'):
        return 'предплечье' + s
    if t.startswith('arm'):
        return 'плечо' + s
    if t.startswith('upleg'):
        return 'бедро' + s
    if t.startswith('leg'):
        return 'голень' + s
    if t.startswith(('foot', 'toe')):
        return 'ступня' + s
    if b in ('head', 'neck', 'neck1'):
        return 'голова'
    if b == 'pelvis':
        return 'таз'
    return 'туловище'


def spans(conds, step=None):
    """[0,3,6,30] -> '0–6, 30'; строки — перечислением."""
    if not conds:
        return ''
    if any(isinstance(c, str) for c in conds):
        return ', '.join(dict.fromkeys(str(c) for c in conds))
    a = sorted(set(conds))
    if step is None:
        step = min((y - x for x, y in zip(a, a[1:])), default=1)
    res, s, p = [], a[0], a[0]
    for x in a[1:] + [None]:
        if x is not None and x - p <= step + 1e-6:
            p = x
            continue
        res.append('%g' % s if s == p else '%g…%g' % (s, p))
        if x is not None:
            s = p = x
    return ', '.join(res)


class Body:
    def __init__(self, man, G):
        """G — поза в пространстве S."""
        self.man, self.G = man, G
        v = man.skin(G)
        self.v = v * R.FLIP
        self.tris = [tuple(int(i) for i in t) for t in man.tris]
        vp = [part_name(b) for b in man.bone]
        self.vpart = vp
        self.part = [vp[t[0]] for t in self.tris]
        self.part_verts = {p: np.array([i for i, q in enumerate(vp) if q == p]) for p in set(vp)}
        self.axis = man.axis(G) * R.FLIP

    def turned(self, centre, deg):
        """повернуть вокруг вертикали через centre (как motion.Rig.turned: + — влево)."""
        a = math.radians(deg)
        b = object.__new__(Body)
        b.__dict__.update(self.__dict__)

        def f(v):
            q = v - np.array([centre[0], 0.0, centre[2]])
            x = q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a)
            z = q[:, 2] * math.cos(a) - q[:, 0] * math.sin(a)
            return np.stack([x, q[:, 1], z], 1) + np.array([centre[0], 0.0, centre[2]])
        b.v, b.axis = f(self.v), f(self.axis)
        return b

    def mesh(self, name):
        return {name + '|' + p: (self.v, [t for t, q in zip(self.tris, self.part) if q == p]) for p in set(self.part)}


def tree(meshes):
    v, t, owner = [], [], []
    for name, (a, tr) in meshes.items():
        b = len(v)
        v.extend(Vector(p) for p in a)
        t.extend(tuple(b + i for i in x) for x in tr)
        owner.extend([name] * len(tr))
    return BVHTree.FromPolygons(v, t, epsilon=0.0), owner, v, t


class Obstacle:
    """геометрия, против которой проверяется манекен; solid(имя) — замкнутое тело (можно проверить «внутри»)."""

    def __init__(self, meshes, solid=lambda n: True):
        self.meshes = meshes
        self.T = tree(meshes)
        self.solid = solid
        self.cache = {}

    def part_tree(self, name):
        if name not in self.cache:
            self.cache[name] = tree({name: self.meshes[name]})[0]
        return self.cache[name]

    def inside(self, name, p):
        t = self.part_tree(name)
        votes = 0
        for d in ((0.5773, 0.5774, 0.5775), (-0.71, 0.13, 0.69), (0.11, -0.93, 0.35)):
            d = Vector(d).normalized()
            o, n = Vector(p), 0
            for _ in range(40):
                hit = t.ray_cast(o, d, 20.0)
                if hit[0] is None:
                    break
                n += 1
                o = hit[0] + d * 1e-5
            votes += n & 1
        return votes >= 2


def touches(body, ob):
    """касания манекена body (Body) с ob: {(часть тела, деталь): глубина, м}. Глубина — на сколько деталь вошла
    в тело: луч от оси кости к вершине кожи; для замкнутых тел — ещё расстояние вершины внутри тела до поверхности."""
    mt = BVHTree.FromPolygons([Vector(p) for p in body.v], body.tris, epsilon=0.0)
    pairs = mt.overlap(ob.T[0])
    if not pairs:
        return {}
    found = {}
    for i, j in pairs:
        found.setdefault((body.part[i], ob.T[1][j]), (set(), set()))
        found[(body.part[i], ob.T[1][j])][0].update(body.tris[i])
        found[(body.part[i], ob.T[1][j])][1].add(j)
    res = {}
    for (bp, name), (verts, tris) in found.items():
        pt = ob.part_tree(name)
        # вершины этой части тела рядом с задетыми треугольниками
        pts = np.array([ob.T[2][k] for j in tris for k in ob.T[3][j]])
        lo, hi = pts.min(0) - 0.08, pts.max(0) + 0.08
        cand = set(verts)
        ids = body.part_verts[bp]
        near = ids[np.all((body.v[ids] > lo) & (body.v[ids] < hi), axis=1)]
        cand.update(int(k) for k in near)
        depth = 0.0
        for k in cand:
            v, a = Vector(body.v[k]), Vector(body.axis[k])
            d = v - a
            L = d.length
            if L < 1e-4:
                continue
            hit = pt.ray_cast(a, d / L, L)
            if hit[0] is not None:
                depth = max(depth, L - hit[3])
            if ob.solid(name) and ob.inside(name, v):
                near_ = pt.find_nearest(v)
                if near_[0] is not None:
                    depth = max(depth, near_[3])
        res[(bp, name)] = depth
    return res


def label(name):
    n = name.split('|')[-1]
    if name.startswith('корпус'):
        return 'корпус'
    return n.split('@')[0]


class Log:
    """сводка: (часть тела, деталь) -> наибольшая глубина и условия, при которых касание есть."""

    def __init__(self):
        self.d = {}

    def add(self, found, cond, skip=lambda bp, n, d: False):
        for (bp, n), depth in found.items():
            key = (bp, label(n))
            if skip(bp, key[1], depth):
                continue
            e = self.d.setdefault(key, [0.0, []])
            e[0] = max(e[0], depth)
            e[1].append(cond)

    def out(self, step=None):
        res = []
        for (bp, n), (depth, cond) in sorted(self.d.items(), key=lambda kv: -kv[1][0]):
            res.append({'часть тела': bp, 'деталь': n, 'глубина, см': round(depth * 100, 1), 'когда': spans(cond, step)})
        return res


class Crew:
    def __init__(self, data, poses, dump, tmp):
        self.man = R.Man(data)
        self.poses = {k: v for k, v in json.load(open(poses, encoding='utf-8')).items() if not k.startswith('_') and v['state'] != 'mid'}
        self.dump = json.load(open(dump, encoding='utf-8'))
        self.tmp = tmp
        self.rig = K.Rig(os.path.join(SRC, 'models', 'mortar', 'mortar.obj'), os.path.join(SRC, 'models', 'mortar', 'pivots.json'))
        self.D = Sc.Details(os.path.join(SRC, 'models', 'details'), os.path.join(tmp, 'm240', 'pintle.obj'))
        self.hull = K.read(os.path.join(tmp, 's1', 'hull_nolid.obj'), lambda n: 'muzzleflash' not in n)
        self.cache = {}
        self.place = {}
        for p in self.poses.values():
            self.place[FILE[(p['role'], p['state'])]] = (p['proxy'], p['yaw'])
        for base in ('Gunner', 'Loader', 'Cmdr', 'Cargo5'):
            for s in ('_TurnOut', '_TurnIn'):
                self.place[base + s] = self.place[base + '_In']

    def names(self):
        return [n for n in FILE.values() if n in self.dump]

    def frames(self, name):
        return len(self.dump[name])

    def pose(self, name, frame=0):
        G = {b: (np.array(m[0], float), np.array(m[1], float)) for b, m in self.dump[name][frame].items()}
        proxy, yaw = self.place[name]
        return self.man.place(G, proxy, yaw)

    def body(self, name, frame=0):
        if (name, frame) not in self.cache:
            self.cache[(name, frame)] = Body(self.man, self.pose(name, frame))
        return self.cache[(name, frame)]

    def body_from(self, G):
        return Body(self.man, G)

    # ---------- машина ----------
    def cut(self, meshes, lo, hi, prefix):
        res = {}
        for n, (v, t) in meshes.items():
            T = np.array(t)
            c = v[T]
            ok = np.all((c.max(1) > np.array(lo)) & (c.min(1) < np.array(hi)), axis=1)
            if ok.any():
                res[prefix + n] = (v, [tuple(x) for x in T[ok]])
        return res

    def hull_near(self, lo, hi):
        return self.cut(self.hull, lo, hi, 'корпус:')

    def rhs_hull(self, lo, hi):
        return self.cut(K.read(os.path.join(self.tmp, 's1', 'rhs', 'res1.obj'), lambda n: 'muzzleflash' not in n), lo, hi, 'корпус:')

    def lids_set(self, which=None):
        return Sc.lids(os.path.join(self.tmp, 's1', 'lids.obj'), which)

    # ---------- контрольные числа ----------
    def palm(self, G, s):
        f, n = self.man.hand_bind[s]
        return R.app(G[s + 'hand'], self.man.P[s + 'hand'] + f * R.PALM_F + n * R.PALM_N) * R.FLIP

    def control(self):
        man, rig, D = self.man, self.rig, self.D
        P = rig.P
        res = {}
        feet = {}
        for name, floor, what in (('Gunner', P['disc_top'], 'круг'), ('Gunner_Dead', P['disc_top'], 'круг'), ('Loader', P['step_top'], 'ступень'),
                                  ('Loader_Dead', P['step_top'], 'ступень'), ('Cmdr', 1.11, 'сиденье командира'), ('Cmdr_Dead', 1.11, 'сиденье командира'),
                                  ('Gunner_In', 0.815, 'пол'), ('Loader_In', 0.815, 'пол'), ('Cmdr_In', 0.815, 'пол'), ('Cargo5_In', 0.815, 'пол'),
                                  ('Gunner_In_Dead', 0.815, 'пол'), ('Loader_In_Dead', 0.815, 'пол'), ('Cargo5_In_Dead', 0.815, 'пол')):
            b = self.body(name)
            row = {'опора': '%s y %.3f' % (what, floor)}
            for s, t in (('л', 'ступня л'), ('п', 'ступня п')):
                v = b.v[b.part_verts[t]]
                row['низ ступни %s, мм' % s] = round(float(v[:, 1].min() - floor) * 1000, 1)
                if name.startswith('Gunner') and not name.startswith('Gunner_In'):
                    row['дальняя точка ступни %s от оси круга, м' % s] = round(float(np.hypot(v[:, 0] - rig.axis[0], v[:, 2] - rig.axis[2]).max()), 3)
                if name.startswith('Loader') and not name.startswith('Loader_In'):
                    row['ступня %s x, z' % s] = [[round(float(v[:, 0].min()), 3), round(float(v[:, 0].max()), 3)], [round(float(v[:, 2].min()), 3), round(float(v[:, 2].max()), 3)]]
            feet[name] = row
        res['ступни'] = feet
        seat = {}
        for name, top in (('Gunner_In', 1.08), ('Loader_In', 1.08), ('Cmdr_In', 1.11), ('Cargo5_In', 1.08), ('Gunner_In_Dead', 1.08),
                          ('Loader_In_Dead', 1.08), ('Cmdr_In_Dead', 1.11), ('Cargo5_In_Dead', 1.08)):
            b = self.body(name)
            pel = man.joint(b.G, 'pelvis') * R.FLIP
            low = b.v[np.concatenate([b.part_verts['таз'], b.part_verts['бедро л'], b.part_verts['бедро п']])]
            near = low[np.hypot(low[:, 0] - pel[0], low[:, 2] - pel[2]) < 0.16]
            seat[name] = {'таз (сустав) y': round(float(pel[1]), 3), 'x, z': [round(float(pel[0]), 2), round(float(pel[2]), 2)],
                          'низ таза над сиденьем, мм': round(float(near[:, 1].min() - top) * 1000, 1),
                          'макушка y': round(float(b.v[:, 1].max()), 3), 'до изнанки створок 2,082, мм': round((2.082 - float(b.v[:, 1].max())) * 1000)}
        res['сидящие'] = seat
        # наводчик: глаз и штурвалы
        G = self.body('Gunner').G
        eye = man.eye(G) * R.FLIP
        res['глаз наводчика'] = {'y, x, z': [round(float(eye[1]), 3), round(float(eye[0]), 3), round(float(eye[2]), 3)],
                                 'от окуляра, см (возвышение)': {'%g' % el: round(float(np.linalg.norm(rig._rot(EYEPIECE[None], rig.TR, el - rig.rest)[0] - eye)) * 100, 1)
                                                                 for el in (47, 55, 60, 64, 70, 75, 85)}}
        w = {}
        for k, (c, n, r, s) in WHEELS.items():
            p = self.palm(G, s) - c
            h = p @ n
            rad = np.linalg.norm(p - n * h)
            w[k] = {'центр ладони от обода, см': round(float(math.hypot(rad - r, h)) * 100, 1)}
        res['руки наводчика'] = w
        res['руки заряжающего'] = {s: {'центр ладони x, y, z': np.round(self.palm(self.body('Loader').G, s), 3).tolist()} for s in ('left', 'right')}
        # командир: кисти на M240B по возвышению
        G = self.body('Cmdr').G
        cm = {'при 0°: центр ладони от точки хвата, см': {s: round(float(np.linalg.norm(self.palm(G, s) - GRIPS[s])) * 100, 1) for s in GRIPS}}
        stat, ik = {}, {}
        for el in (-15, -10, -5, 0, 5, 10, 15, 20):
            stat[str(el)] = {}
            ik[str(el)] = {}
            for s in GRIPS:
                g2 = D.pitch({'p': (GRIPS[s][None], [])}, el)['p'][0][0]
                stat[str(el)][s] = round(float(np.linalg.norm(self.palm(G, s) - g2)) * 100, 1)
                wrist = (man.joint(G, s + 'hand') * R.FLIP)
                w2 = D.pitch({'p': (wrist[None], [])}, el)['p'][0][0]
                sh = man.joint(G, s + 'arm') * R.FLIP
                L = np.linalg.norm(man.P[s + 'forearm'] - man.P[s + 'arm']) + np.linalg.norm(man.P[s + 'hand'] - man.P[s + 'forearm'])
                d = float(np.linalg.norm(w2 - sh))
                ik[str(el)][s] = {'не дотягивается, см': round(max(0.0, d - L) * 100, 1), 'рука вытянута, %': round(d / L * 100)}
        cm['статичная поза: ладонь от хвата, см (возвышение)'] = stat
        cm['с IK кистей за mg_gun (расчёт двух звеньев)'] = ik
        res['руки командира'] = cm
        res['глаз командира y, x, z'] = np.round(man.eye(G) * R.FLIP, 3)[[1, 0, 2]].tolist()
        return res


def self_touch(body):
    """своё тело: руки против туловища, головы и ног; нога против ноги; рука против руки."""
    pairs = []
    for s, o in (('л', 'п'), ('п', 'л')):
        for a in ('кисть ', 'предплечье '):
            pairs.append((a + s, ['туловище', 'таз', 'голова', 'бедро л', 'бедро п', 'голень л', 'голень п']))
    pairs += [('кисть л', ['кисть п', 'предплечье п']), ('кисть п', ['предплечье л']), ('предплечье л', ['предплечье п']),
              ('голень л', ['голень п', 'бедро п', 'ступня п']), ('голень п', ['бедро л', 'ступня л']), ('ступня л', ['ступня п'])]
    res = []
    for a, others in pairs:
        only = [i for i, p in enumerate(body.part) if p == a]
        sub = object.__new__(Body)
        sub.__dict__.update(body.__dict__)
        sub.tris = [body.tris[i] for i in only]
        sub.part = [a] * len(only)
        ob = Obstacle({k: m for k, m in body.mesh('сам').items() if k.split('|')[1] in others}, solid=lambda n: False)
        for (bp, n), d in touches(sub, ob).items():
            res.append({'часть': bp, 'против': n.split('|')[1], 'глубина, см': round(d * 100, 1)})
    return sorted(res, key=lambda r: -r['глубина, см'])
