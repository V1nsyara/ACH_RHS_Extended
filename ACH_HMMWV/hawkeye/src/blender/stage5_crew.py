# Этап 5: манекены расчёта на местах машины — для проверок и рендеров. Кожа и скелет — rig.py M1129, места — axes.json,
# стоячие позы — из записанных RTM (дамп write_rtm.js), остальные — готовые позы RHS и ванили.
import json, os, sys
import numpy as np

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.abspath(os.path.join(HERE, '../../../../ACH_Stryker/m1129/src/tools/crew'))):
    if p not in sys.path:
        sys.path.append(p)
import rig as R
import stage2_kin as K

ROLES = ('gunner', 'loader')
CAB = {'driver': ((0.719, 0.783, 0.221), 'hmwvw_driver', 'hmwvw_kia_driver'),
       'commander': ((-0.762, 0.932, 0.130), 'rhs_m11xx_codriver', 'hmwvw_kia_cargo')}
SEAT, SEAT_DEAD, STAND_DEAD = 'hmwvw_cargo', 'hmwvw_kia_cargo', 'passenger_flatground_kia'


class Crew:
    def __init__(self, data, dump, axes):
        self.man = R.Man(data)
        self.A = json.load(open(axes, encoding='utf-8'))
        self.dump = {w: {b: (np.array(m[0]), np.array(m[1])) for b, m in g.items()} for w, g in json.load(open(dump)).items()}
        self.faces = [('man', '', [int(i) for i in t]) for t in self.man.tris]
        self.bone = np.array(self.man.bone)
        self.cache = {}

    def full(self, G):
        """кости, которых в файле нет, стоят как их родитель."""
        G = dict(G)
        for b in self.man.P:
            p = b
            while p and p not in G:
                p = self.man.parent.get(p)
            G.setdefault(b, G[p] if p else G['spine3'])
        return G

    def rtm(self, name, frame=-1):
        n = len(self.man.refs[name]['frames'])
        return self.full(self.man.ref(name, frame % n))

    def pose(self, who, state, deploy=1.0, az=0.0, name=None, frame=-1):
        """-> (матрицы костей в S, кожа в замерах). state: sit | sit_dead | stand | stand_dead | dead (кабина)."""
        key = (who, state, name, frame)
        if key not in self.cache:
            if name:
                self.cache[key] = self.rtm(name, frame)
            elif who in CAB:
                self.cache[key] = self.rtm(CAB[who][2 if state == 'dead' else 1])
            elif state == 'stand':
                self.cache[key] = self.full(self.dump[who])
            else:
                self.cache[key] = self.rtm({'sit': SEAT, 'sit_dead': SEAT_DEAD, 'stand_dead': STAND_DEAD}[state])
        at, yaw = (np.array(CAB[who][0]), 0.0) if who in CAB else self.place(who, deploy, az)
        G = self.man.place(self.cache[key], at, yaw)
        return G, self.man.skin(G) * R.FLIP

    def place(self, who, deploy, az):
        return K.Model.crew(self, who, deploy, az)

    def group(self, i):
        """часть тела по номеру точки."""
        b = self.bone[i]
        for k, v in (('hand', 'кисть'), ('forearm', 'предплечье'), ('arm', 'плечо'), ('toe', 'ступня'), ('foot', 'ступня'), ('upleg', 'бедро'), ('leg', 'голень'),
                     ('head', 'голова'), ('neck', 'голова'), ('pelvis', 'таз')):
            if k in b:
                return v
        return 'корпус'
