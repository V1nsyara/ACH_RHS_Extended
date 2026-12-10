# Этап 3: общие для проверок и рендеров загрузка и движения новых узлов (крышки люков корпуса, пулемёт RHS, детали).
# Координаты замеров: X влево, Y вверх, Z вперёд. Курс — от носа, влево положительный.
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'mortar'))
import motion as K

# крышки люков корпуса: ось (y, z) вдоль X и угол раскрытия по model.cfg RHS
LIDS = {'rhs|hatch_commander': ((2.24, -0.85), 120.0), 'rhs|hatch_front': ((2.14, -0.99), 90.0)}


def lids(path, which=None):
    """крышки: {имя: (вершины, треугольники)}; which — {имя: угол}, по умолчанию все раскрыты."""
    raw = K.read(path)
    res = {}
    for n, (v, t) in raw.items():
        (y, z), full = LIDS[n]
        deg = full if which is None else which.get(n, 0.0)
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        dy, dz = v[:, 1] - y, v[:, 2] - z
        res[n] = (np.stack([v[:, 0], y + dy * c + dz * s, z + dz * c - dy * s], 1), t)
    return res


class Details:
    def __init__(self, details_dir, gun_obj):
        self.P = json.load(open(os.path.join(details_dir, 'details.json'), encoding='utf-8'))
        self.roof = K.read(os.path.join(details_dir, 'roof.obj'))
        self.stow = K.read(os.path.join(details_dir, 'stowage.obj'))
        mg = self.P['mg']
        self.axis = np.array([mg['turret_axis']['a'][0], 0.0, mg['turret_axis']['a'][2]])
        self.pivot = np.array(mg['pivot'])
        rule = mg['gun_from_rhs']
        pin = np.array(rule['pin'])
        self.gun = {}
        for n, (v, t) in K.read(gun_obj).items():
            if n.split('|')[-1] in rule['drop']:
                continue
            q = v - pin
            self.gun['gun|' + n.split('|')[-1]] = (np.stack([self.pivot[0] + q[:, 2], self.pivot[1] + q[:, 1], self.pivot[2] - q[:, 0]], 1), t)

    def bone(self, *bones, src=None):
        src = self.roof if src is None else src
        return {n: m for n, m in src.items() if n.split('|')[0] in bones}

    def pitch(self, meshes, el):
        c, s = math.cos(math.radians(el)), math.sin(math.radians(el))
        res = {}
        for n, (v, t) in meshes.items():
            dy, dz = v[:, 1] - self.pivot[1], v[:, 2] - self.pivot[2]
            res[n] = (np.stack([v[:, 0], self.pivot[1] + dy * c + dz * s, self.pivot[2] + dz * c - dy * s], 1), t)
        return res

    def turn(self, meshes, az):
        a = math.radians(az)
        res = {}
        for n, (v, t) in meshes.items():
            q = v - self.axis
            x = q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a)
            z = q[:, 2] * math.cos(a) - q[:, 0] * math.sin(a)
            res[n] = (np.stack([x, q[:, 1], z], 1) + self.axis, t)
        return res

    def mg_moving(self, el):
        """качающееся: короб с полкой и пулемёт RHS."""
        return self.pitch({**self.bone('mg_gun'), **self.gun}, el)

    def mg(self, az, el):
        return self.turn({**self.bone('mg_turret'), **self.mg_moving(el)}, az)
