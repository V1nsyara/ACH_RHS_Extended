# Этап 5: что даёт подъём прокси высунувшегося (только расчёт), и дыры из глаз сидящих.
# blender -b --factory-startup -P stage5_raise.py -- <turret.obj> <папка s3> <crew5.obj> <crew5.json> <выход.json>
# Нога «видна», если выходит за щиток воротника (R 0,930, ниже палубы) или за погон (R 0,945, 2,052…2,165):
# радиус выреза 0,890 сам по себе не виден.
import json, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig, turret as T
from stage5_lib import *

turret_obj, s3, crew_obj, crew_json, out = sys.argv[sys.argv.index('--') + 1:][:5]
P = rig.read_obj(turret_obj)
MAN, J = load_crew(crew_obj, crew_json)
ELS = [-8, 0, 15, 30, 45, 65]
statics = {v: turret_world(P, v, which='static') for v in VARIANTS}
guns = {(v, el): turret_world(P, v, el=el, which='gun') for v in VARIANTS for el in ELS}
R = {}
for role, dys in (('gunner', (0.0, 0.08, 0.18)), ('commander', (0.0, 0.05, 0.08))):
    lim = (-12, 112) if role == 'gunner' else (-16, 32)
    for dy in dys:
        proxy = PROXY_OUT_STAGE2[role] + np.array((0.0, dy, 0.0))
        row = R['%s dy %.2f' % (role, dy)] = {}
        for pose in ('idle', 'aim'):                                   # касания лицом вперёд, орудие по всем углам
            for kind, mesh in stand(MAN, J, pose, proxy).items():
                t = {}
                for v in VARIANTS:
                    for W in [statics[v]] + [guns[(v, el)] for el in ELS]:
                        for n, (c, d, at) in hits(mesh, W, depth=kind == 'body').items():
                            if kind == 'rifle' or d > 0.008:
                                t[n] = max(t.get(n, 0), round(d, 3))
                row['%s %s при 0°' % (pose, kind)] = t
        per = {}
        for turn in range(-100, 113, 4):
            worst = -9.0
            for pose in ('idle', 'aim'):
                v = stand(MAN, J, pose, proxy, turn)['body'][0]
                low = v[v[:, 1] < 2.165]
                if len(low):
                    r = np.hypot(low[:, 0] - AX[0], low[:, 2] - AX[2])
                    worst = max(worst, float((r - np.where(low[:, 1] >= 2.052, 0.945, 0.930)).max()))
            per[turn] = round(worst, 3)
        row['leg_over_visible'] = per
        sect = {t: x for t, x in per.items() if lim[0] <= t <= lim[1]}
        row['leg'] = {'yaw0': per[0], 'max_in_sector': max(sect.values()),
                      'seen_at': ranges([t for t, x in sect.items() if x > 0.003], 4)}
        top = float(stand(MAN, J, 'idle', proxy)['body'][0][:, 1].max())
        row['head_top'], row['pelvis_y'] = round(top, 3), round(float(proxy[1] + J['idle']['pelvis'][1]), 3)
        print(role, dy, 'макушка', row['head_top'], 'таз', row['pelvis_y'], 'нога', row['leg'], flush=True)
        for k, v in row.items():
            if k.endswith('при 0°'):
                print('    ', k, v)

# ---------- дыры из глаз сидящих: луч должен упереться в лицевую грань ----------
cfg = json.load(open(os.path.join(HERE, '..', '..', 'models', 'crew.json'), encoding='utf-8'))
R['holes'] = {}
for lod, f in (('View Gunner', 'vg.obj'), ('View Cargo', 'vc.obj')):
    items = {'h_' + n: x for n, x in rig.read_obj(os.path.join(s3, f)).items() if 'zasleh' not in n}
    items.update(rig.posed(P))
    W = World(items)
    normals = [Vector(np.cross(W.v[b] - W.v[a], W.v[c] - W.v[a])) for a, b, c in W.f]
    for who, eye in cfg['eyes'].items():
        N, holes = 20000, 0
        for i in range(N):
            y = 1 - 2 * (i + 0.5) / N
            d = Vector((math.sqrt(1 - y * y) * math.cos(i * 2.399963), y, math.sqrt(1 - y * y) * math.sin(i * 2.399963)))
            o = Vector(eye)
            for _ in range(200):
                h = W.tree.ray_cast(o, d)
                if h[0] is None:
                    holes += 1
                    break
                # двусторонние стенки отделения лежат в одной плоскости: рядом может быть лицевая грань
                if normals[h[2]].dot(d) < 0 or any(normals[k].dot(d) < 0 for co, n, k, dist in W.tree.find_nearest_range(h[0], 2e-5)):
                    break
                o = h[0] + d * 1e-5
        R['holes']['%s %s' % (lod, who)] = '%d из %d' % (holes, N)
        print('holes', lod, who, holes, flush=True)
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('written', out)
