# Этап 3: проверки раскладывания на всём ходу. Позы — по model.cfg и Memory (stage3_kin.py), как в движке.
# blender -b --factory-startup -P stage3_check.py -- <res1.obj> <axes.json> <model.cfg> <memory.json> <выход check.json>
import json, os, sys
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S
import stage2_kin as K
import stage3_kin as K3
from stage2_hits import bvh, hits, near_line, pairs, floating

obj, axes, cfg, mem, out = (os.path.abspath(a) for a in sys.argv[sys.argv.index('--') + 1:][:5])
m = K.Model(obj, axes)
E = K3.Engine(cfg, mem)
C = {}
MOVING = list(m.support) + ['rest']
movF = m.of(*MOVING)
supF = m.of(*m.support)
body = m.of('rhs', 'new', 'ach_mount')
gunF = m.of(*K.GUN_BONES)
STEPS = [k / 100 for k in range(101)]
node_bone = lambda n: 'gun_rest' if n == 'rest' else n

# скользящие пары: балка домкрата внутри поперечины, стойка подножки в направляющей
SLIDES = [((-0.96, 0.96), (0.62, 0.74), (2.33, 2.49))] + [((x0, x0 + 0.11), (0.83, 1.19), (z - 0.04, z + 0.04))
                                                        for x0 in (-1.185, 1.075) for z in (-2.14, -1.04)]
HINGE = np.array(m.A['deploy']['gun_rest']['pivot'])


def make_skip(phase):
    # у оси опоры ствола допуск меньше: все её детали в пределах 10 см от оси
    lines = [(p, a, 0.015 if np.allclose(p, HINGE, atol=1e-3) else 0.065) for p, a in m.joints(phase)]

    def skip(i, j, c):
        if {i, j} in ({'brace_l', 'brace_rod_l'}, {'brace_r', 'brace_rod_r'}):        # половины телескопа, проверяются отдельно
            return True
        if any(all(lo <= c[k] <= hi for k, (lo, hi) in enumerate(box)) for box in SLIDES):
            return True
        return any(near_line(c, p, a, r) for p, a, r in lines)

    return skip


def collect(store, found, phase):
    for key, val in pairs(found).items():
        r = store.setdefault(key, {'phase': [phase, phase], 'n': 0, 'at': val[1]})
        r['phase'][1] = phase
        r['n'] = max(r['n'], val[0])


# ---------- 1. движок против кинематики сборщика ----------
worst = 0.0
for p in STEPS:
    a, b = E.pose(m, p), m.pose(0, 1, 0, p, None)
    for n in MOVING:
        worst = max(worst, float(np.linalg.norm(a[m.ids[n]] - b[m.ids[n]], axis=1).max()))
C['engine_vs_axes_mm'] = round(worst * 1000, 2)
print('engine_vs_axes_mm', C['engine_vs_axes_mm'], flush=True)

# ---------- 2. пересечения на всём ходу ----------
body_hits, own_hits, gun_hits = {}, {}, {}
wheels = {'rear': 0, 'front': 0}
lowest = {}
for p in STEPS:
    v = E.pose(m, p)
    skip = make_skip(p)
    collect(body_hits, hits(v, movF, bvh(v, body), (v, body), skip=skip), p)
    box = {n: (v[m.ids[n]].min(0), v[m.ids[n]].max(0)) for n in MOVING}
    res = []
    for i, a in enumerate(MOVING):
        for b in MOVING[i + 1:]:
            pa, pb = E.parent.get(node_bone(a), ''), E.parent.get(node_bone(b), '')
            if pa == node_bone(b) or pb == node_bone(a) or (box[a][0] > box[b][1]).any() or (box[b][0] > box[a][1]).any():
                continue
            res += hits(v, m.of(a), bvh(v, m.of(b)), (v, m.of(b)), skip=skip)
    collect(own_hits, res, p)
    collect(gun_hits, hits(v, gunF, bvh(v, movF), (v, movF)), p)
    # колёса: задние — ход подвески 0,12, передние — поворот 38° (объём вокруг шкворня)
    q = S.used(v, supF)
    rear = (np.abs(q[:, 0]) > 0.72) & (np.abs(q[:, 0]) < 1.135) & (np.hypot(q[:, 1] - 0.439, q[:, 2] + 1.581) < 0.438 + 0.02) & (q[:, 1] < 0.439 + 0.438 + 0.12)
    front = (np.hypot(np.abs(q[:, 0]) - 0.93, q[:, 2] - 1.631) < 0.52) & (q[:, 1] < 1.0)
    wheels['rear'], wheels['front'] = max(wheels['rear'], int(rear.sum())), max(wheels['front'], int(front.sum()))
    for n in m.support:
        lowest[n] = min(lowest.get(n, 9.0), float(v[m.ids[n], 1].min()))
C['body'], C['own'], C['gun'], C['wheels'] = body_hits, own_hits, gun_hits, wheels
C['lowest'] = {n: round(y, 3) for n, y in lowest.items()}
print('body', body_hits, flush=True)
print('own', own_hits, flush=True)
print('gun', gun_hits, flush=True)
print('wheels', wheels, 'below_ground', {n: y for n, y in C['lowest'].items() if y < -0.002}, flush=True)

# ---------- 3. телескопы: палец штока на пальце балки, половины не расходятся ----------
pin, overlap = 0.0, {}
for side in 'lr':
    j = next(j for j in m.A['joints'] if j['parent'] == 'spade_' + side)
    Qr = np.append(j['pivot'], 1.0)
    lug = np.array(m.A['deploy']['brace_' + side]['pivot'])
    b = m.A['deploy']['brace_' + side]
    for p in STEPS:
        M = E.matrices(p)
        Q = (M['spade_' + side] @ Qr)[:3]
        pin = max(pin, float(np.linalg.norm((M['brace_rod_' + side] @ Qr)[:3] - Q)))
        overlap['brace'] = min(overlap.get('brace', 9.0), b['body'] + b['rod'] - float(np.linalg.norm(Q - lug)))
for p in STEPS:
    v = E.pose(m, p)
    for side in 'lr':
        beam, leg, step = (v[m.ids[n + side]] for n in ('jack_', 'jack_leg_', 'step_'))
        overlap['jack'] = min(overlap.get('jack', 9.0), 0.95 - float(np.abs(beam[:, 0]).min()))              # балка в поперечине
        overlap['jack_leg'] = min(overlap.get('jack_leg', 9.0), float(leg[:, 1].max() - beam[:, 1].min()))   # стойка в стакане
        overlap['step'] = min(overlap.get('step', 9.0), float(min(step[:, 1].max(), 1.18) - 0.84))           # стойка в направляющей
C['pin_mm'] = round(pin * 1000, 2)
C['overlap_mm'] = {k: round(x * 1000) for k, x in overlap.items()}
print('pin_mm', C['pin_mm'], 'overlap_mm', C['overlap_mm'], flush=True)

# ---------- 4. ничего не висит по ходу ----------
C['floating'] = {}
for k in range(21):
    f = floating(m, E.pose(m, k / 20))
    if f:
        C['floating'][k / 20] = f
print('floating', {k: (len(v), v[:6]) for k, v in C['floating'].items()}, flush=True)

json.dump(C, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CHECK done')
