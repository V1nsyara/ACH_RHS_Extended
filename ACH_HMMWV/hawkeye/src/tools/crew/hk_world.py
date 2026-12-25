# Этап 5: что стоит вокруг расчёта Hawkeye — поля расстояний для подбора и проверки поз. numpy + scipy, без Blender.
# Манекен, поле расстояний и решатель — от M1129 (ACH_Stryker/m1129/src/tools/crew), здесь только своя машина.
# Замеры: X влево, Y вверх от земли, Z вперёд. Расчёт считается в осях орудия: при азимуте az мир повёрнут на -az.
import os, sys
sys.dont_write_bytecode = True
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, '..', '..'))
M1129 = os.path.abspath(os.path.join(SRC, '../../../ACH_Stryker/m1129/src/tools/crew'))
for p in (M1129, os.path.join(SRC, 'blender')):
    if p not in sys.path:
        sys.path.append(p)
import rig as R                      # noqa: E402
import field as FL                   # noqa: E402
import stage2_kin as K               # noqa: E402

AXIS = np.array([0.0, 0.0, -1.84])   # ось поворота орудия
DECK, CLEATS = 0.556, 0.564          # настил площадки и верх рифления: подошвы стоят на рифлении
DECK_X, DECK_Z = 0.64, (-3.49, -2.49)
ELS = (-5, 0, 10, 20, 30, 40, 50, 60, 72)
KICK = 0.2
FREE_AZ = 20                         # до этого угла расчёт ничего не задевает; дальше принято касание борта
BENCH = {'gunner': (0.72, 1.39, -0.50), 'loader': (-0.72, 1.39, -0.50)}
BENCH_YAW = {'gunner': -90.0, 'loader': 90.0}      # лицом внутрь
SWEEP = np.arange(-FREE_AZ, FREE_AZ + 0.1, 2.5)      # подкосы тонкие: шаг 5° их пропускает
GUN = set(K.GUN_BONES)


def tris(faces):
    out = []
    for f in faces:
        i = f[2]
        out += [(i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1)]
    return np.array(out)


class World:
    def __init__(self, obj, axes):
        self.m = K.Model(obj, axes)
        self.t = {n: tris(fs) for n, fs in self.m.groups.items()}

    def split(self, v):
        gun = {n: (v, t) for n, t in self.t.items() if n in GUN}
        still = {n: (v, t) for n, t in self.t.items() if n not in GUN}
        return gun, still

    def gun(self, el, kick=0.0):
        return self.split(self.m.pose(0, el, kick, 1.0, True))[0]

    def still(self, deploy=1.0, folded=True):
        return self.split(self.m.pose(0, 0, 0, deploy, folded))[1]

    @staticmethod
    def turned(meshes, az):
        """неподвижный мир в осях орудия, повёрнутого на az."""
        A = K.rot([0, 1, 0], -az, AXIS)
        return {n: (v @ A[:3, :3].T + A[:3, 3], t) for n, (v, t) in meshes.items()}

    def station(self, azs, els=ELS, kicks=(0.0, KICK), lo=(-1.25, 0.3, -3.95), hi=(1.25, 2.75, -2.0), h=0.01):
        """пост у орудия: орудие на всех возвышениях и откатах + неподвижное на всех азимутах azs."""
        sets = [self.gun(e, k) for e in els for k in kicks]
        st = near(self.still(), 2.6)
        sets += [self.turned(st, a) for a in azs]
        return FL.Field(FL.merged(*sets), lo, hi, h=h, solid=lambda n: False)

    def bed(self, extra=None, lo=(-1.3, 0.7, -1.9), hi=(1.3, 2.5, 0.5), h=0.01):
        """кузов в походе."""
        g, s = self.split(self.m.pose(0, 0, 0, 0.0, False))
        return FL.Field(FL.merged(g, s, extra or {}), lo, hi, h=h, solid=lambda n: False)


def near(meshes, r):
    out = {}
    for n, (v, t) in meshes.items():
        c = v[t]
        keep = np.hypot(c[:, :, 0] - AXIS[0], c[:, :, 2] - AXIS[2]).min(1) < r
        if keep.any():
            out[n] = (v, t[keep])
    return out
