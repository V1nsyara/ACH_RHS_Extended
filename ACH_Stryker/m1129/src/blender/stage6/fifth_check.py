# Этап 6: перепроверка «пятый номер высунут» (раздел этапа 5) с настоящим местом прокси. На этапе 5 пятый стоял на
# прокси закрытого люка (лицом вправо); анимация RHS cargoseat_1_rot при раскрытии люка переносит прокси к оси
# сиденья и разворачивает вперёд (замерено по ODOL, stage6_check.js).
# blender -b --factory-startup -P fifth_check.py -- <data.json> <poses.json> <дамп.json> <временная папка> <выход.json>
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'crew'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools', 'crew'))
import crew_scene as S
from crew_scene import Obstacle, Log, touches

data, poses, dump, tmp, out = sys.argv[sys.argv.index('--') + 1:][:5]
C = S.Crew(data, poses, dump, tmp)
rig, D, man = C.rig, C.D, C.man
OPEN = rig.P['hatch_open_deg']
check = json.load(open(out, encoding='utf-8'))
fifth = check['fifth']['люк открыт']
P5 = np.array(fifth['прокси (замеры x, y, z)'])
YAW = 0.0
res = {'прокси': P5.tolist(), 'курс, °': YAW, 'поворот прицеливания, °': [-110, 110], 'курс кронштейна: плюс — влево': True}

hull = C.hull_near((-0.6, 0.9, -2.0), (1.6, 3.4, 0.4))
W = Obstacle({**hull, **C.lids_set({'rhs|hatch_front': 90.0, 'rhs|hatch_commander': 120.0}), **D.bone('smoke'), **rig.hatches(OPEN)}, solid=lambda n: False)
guns = {(az, el): Obstacle(D.mg(az, el), solid=lambda n: False) for az in range(-105, 91, 3) for el in (-15, 0, 20)}
for name in ('tc_out', 'vt2idle', 'vt2aim'):
    five = C.body_from(man.place(man.ref(name, -1), P5, YAW))
    res[name + ': подошвы y'] = round(float(five.v[:, 1].min()), 3)
    log, rest, anyturn = Log(), Log(), Log()
    for a in range(-110, 111, 11):
        b = five.turned(np.array([P5[0], 0, P5[2]]), a)
        log.add(touches(b, W), a)
        for (az, el), ob in guns.items():
            found = touches(b, ob)
            anyturn.add(found, az)
            if a == 0:
                rest.add(found, az)
    res[name + ': против машины и открытых крышек (поворот)'] = log.out(11)
    res[name + ': M240B задевает, пятый смотрит вперёд (курс кронштейна)'] = rest.out(3)
    res[name + ': M240B задевает при каком-то повороте пятого (курс кронштейна)'] = anyturn.out(3)

# командир за M240B против высунутого пятого
body = C.body('Cmdr')
log = Log()
for name in ('tc_out', 'vt2idle', 'vt2aim'):
    five = C.body_from(man.place(man.ref(name, -1), P5, YAW))
    for a in range(-110, 111, 22):
        ob = Obstacle(five.turned(np.array([P5[0], 0, P5[2]]), a).mesh('пятый'), solid=lambda n: False)
        for az in range(-105, 91, 3):
            log.add(touches(body.turned(D.axis, az), ob), az)
res['командир против пятого (курс кронштейна)'] = log.out(3)
check['fifth_check'] = res
json.dump(check, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('FIFTH', json.dumps(res, ensure_ascii=False))
