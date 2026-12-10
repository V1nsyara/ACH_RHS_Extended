# Этап 2: чтение OBJ и движения узлов M1129 — общие для проверки пересечений и рендеров.
# Система замеров: X влево, Y вверх, Z вперёд. Курс — направление ствола от носа, влево положительный.
import json, math, re
import numpy as np

BA_SHIFT = (0.0, -0.05, -0.10)
ARMA_SCALE = 1.06            # манекены образца ростом 1,70 м, человек Армы со шлемом — около 1,80
FEET = {'gunner': 1.035, 'loader': 1.519}     # подошвы фигур образца (после сдвига)
SPINE = {'gunner': (-0.42, -1.55), 'loader': (0.33, -2.10)}
# сдвиг фигур образца (x, z) от переноса на наш узел: подобран так, что туловище и ноги не в стволе,
# не в щёках лафета и не в рамке проёма; руки позируются на этапе 5
OFFSET = {'gunner': (0.08, 0.06), 'loader': (-0.02, 0.02)}


def read(path, keep=lambda n: True, shift=(0, 0, 0)):
    """OBJ -> {объект: (вершины Nx3, треугольники)}."""
    v, objs, name = [], {}, ''
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('f ') and keep(name):
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            objs.setdefault(name, []).extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
    V = np.array(v) + np.array(shift)
    res = {}
    for n, tris in objs.items():
        used = sorted({i for t in tris for i in t})
        remap = {i: k for k, i in enumerate(used)}
        res[n] = (V[used], [tuple(remap[i] for i in t) for t in tris])
    return res


class Rig:
    def __init__(self, mortar_obj, pivots_json):
        self.P = json.load(open(pivots_json, encoding='utf-8'))
        self.M = read(mortar_obj)
        a = self.P['turret_axis']['a']
        self.axis = np.array([a[0], 0.0, a[2]])
        self.TR = np.array(self.P['trunnion'])
        self.LOW = (np.array(self.P['strut_low_axis']['a']) + np.array(self.P['strut_low_axis']['b'])) / 2
        self.UP = (np.array(self.P['strut_up_axis']['a']) + np.array(self.P['strut_up_axis']['b'])) / 2
        self.rest = self.P['rest']['elevation']

    def bone(self, *bones):
        return [n for n in self.M if n.split('|')[0] in bones]

    # поворот в плоскости (назад, вверх) вокруг оси, параллельной X
    @staticmethod
    def _rot(v, centre, deg):
        a = math.radians(deg)
        back, up = -(v[:, 2] - centre[2]), v[:, 1] - centre[1]
        b = back * math.cos(a) - up * math.sin(a)
        u = up * math.cos(a) + back * math.sin(a)
        return np.stack([v[:, 0], u + centre[1], centre[2] - b], 1)

    def pitch(self, v, el):
        """качающаяся часть (ствол назад): из возвышения rest в el."""
        return self._rot(v, self.TR, el - self.rest)

    def up_point(self, el):
        return self._rot(self.UP[None, :], self.TR, el - self.rest)[0]

    def elevated(self, el, recoil=0.0):
        """все детали, зависящие от возвышения: {имя: (вершины, треугольники)}."""
        res = {}
        up = self.up_point(el)
        ang = lambda p: math.degrees(math.atan2(-(p[2] - self.LOW[2]), p[1] - self.LOW[1]))
        turn = ang(up) - ang(self.UP)          # + : верх опоры уходит назад
        d = np.array([0.0, math.sin(math.radians(el)), -math.cos(math.radians(el))])
        for n in self.bone('otochlaven'):
            res[n] = (self.pitch(self.M[n][0], el), self.M[n][1])
        for n in self.bone('recoil'):
            res[n] = (self.pitch(self.M[n][0], el) - d * recoil, self.M[n][1])
        # поворот опоры: знак обратный повороту возвышения (угол считается от вертикали)
        for n in self.bone('strut_low'):
            res[n] = (self._rot(self.M[n][0], self.LOW, -turn), self.M[n][1])
        for n in self.bone('strut_up'):
            res[n] = (self._rot(self.M[n][0] + (up - self.UP), up, -turn), self.M[n][1])
        return res

    def turned(self, meshes, heading):
        """повернуть вместе с кругом: курс ствола от носа (180 = назад, как построено)."""
        a = math.radians(heading - 180.0)
        res = {}
        for n, (v, t) in meshes.items():
            q = v - self.axis
            x = q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a)
            z = q[:, 2] * math.cos(a) - q[:, 0] * math.sin(a)
            res[n] = (np.stack([x, q[:, 1], z], 1) + self.axis, t)
        return res

    def hatches(self, deg, names=('hatch_l', 'hatch_r')):
        """створки, раскрытые на deg от закрытого положения."""
        res = {}
        for bone in names:
            side = 1.0 if bone == 'hatch_l' else -1.0
            h = self.P[bone + '_axis']['a']
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            for n in self.bone(bone):
                v = self.M[n][0]
                inward, up = (h[0] - v[:, 0]) * side, v[:, 1] - h[1]
                i2 = inward * c - up * s
                u2 = up * c + inward * s
                res[n] = (np.stack([h[0] - i2 * side, u2 + h[1], v[:, 2]], 1), self.M[n][1])
        return res

    def crew(self, ba_obj, scale=ARMA_SCALE, skip=None):
        """две фигуры образца, поставленные на наш круг и ступень: {'gunner'|'loader': (v, t)}."""
        raw = read(ba_obj, lambda n: n.split('|')[1] == '01' and n.split('|')[2] == 'lod_0', BA_SHIFT)
        verts, tris = [], []
        for n, (v, t) in raw.items():
            if skip and re.search(skip, n.split('|')[-1]):
                continue
            b = len(verts)
            verts.extend(v)
            tris.extend(tuple(b + i for i in x) for x in t)
        V = np.array(verts)
        # связные куски (сварка по положению) относятся к ближайшей фигуре
        key, ids = {}, []
        for p in np.round(V, 4):
            ids.append(key.setdefault(tuple(p), len(key)))
        par = list(range(len(key)))

        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        for x in tris:
            for i in x[1:]:
                par[find(ids[i])] = find(ids[x[0]])
        groups = {}
        for x in tris:
            groups.setdefault(find(ids[x[0]]), []).append(x)
        figs = {'gunner': [], 'loader': []}
        for g in groups.values():
            q = V[sorted({i for x in g for i in x})].mean(0)
            who = min(SPINE, key=lambda k: math.hypot(q[0] - SPINE[k][0], q[2] - SPINE[k][1]))
            figs[who].extend(g)
        res = {}
        stand = {'gunner': self.P['disc_top'], 'loader': self.P['step_top']}
        for who, g in figs.items():
            used = sorted({i for x in g for i in x})
            remap = {i: k for k, i in enumerate(used)}
            v = V[used].copy()
            foot = np.array([SPINE[who][0], FEET[who], SPINE[who][1]])
            v = (v - foot) * scale + foot
            v[:, 1] += stand[who] - FEET[who]
            v[:, 2] += self.P['shift'][2]
            v += np.array([OFFSET[who][0], 0.0, OFFSET[who][1]])
            res[who] = (v, [tuple(remap[i] for i in x) for x in g])
        return res
