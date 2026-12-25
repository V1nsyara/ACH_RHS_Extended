# Этап 2: проверки орудийной установки и опор. Кинематика — stage2_kin.py по models/axes.json.
# blender -b --factory-startup -P stage2_check.py -- <gun_res1.obj> <axes.json> <men_fit.obj> <выход check.json>
import json, math, os, sys
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S
import stage2_kin as K
from stage2_hits import tri_owner, tris_of, contact, hits, near_line, ranges, pairs, floating

obj, axes, men_obj, out = (os.path.abspath(a) for a in sys.argv[sys.argv.index('--') + 1:][:4])
m = K.Model(obj, axes)
C = {}
gunF = m.of(*K.GUN_BONES)
hullF = m.of('rhs', 'new', 'rest', 'ach_mount')
supF = m.of(*m.support)
TRUN = np.array(m.A['gun']['otochlaven']['pivot'])


# ---------- 1. наводка: опоры разложены, опора ствола сложена ----------
still = m.pose(deploy=1.0, folded=True)
obstacles = hullF + supF
tree, target = S.bvh(still, obstacles), (still, obstacles)
AZ = sorted(set(range(-45, 46, 5)) | {-3, -2, -1, 1, 2, 3})
C['sweep'], C['sweep_hits'] = {}, {}
for az in AZ:
    blocked = set()
    for e in range(-5, 73):
        for k in (0.0, 0.2):
            h = hits(m.pose(az, e, k, 1.0, True), gunF, tree, target)
            if h:
                blocked.add(e)
                for key, val in pairs(h).items():
                    C['sweep_hits'].setdefault(key, [az, e, val[1]])
                break
    C['sweep'][az] = ranges(blocked)
print('sweep', C['sweep'], flush=True)
print('sweep_hits', C['sweep_hits'], flush=True)

# ---------- 2. качающаяся часть против своей поворотной, цилиндры против всего ----------
own = {}
cylF = m.of('cyl_body', 'cyl_rod')
upF = m.of('otochlaven', 'recoil')
turnF = m.of('otocvez', 'handleelev', 'handleelevw')
low, up0 = np.array(m.A['gun']['cyl_body']['pivot']), np.array(m.A['gun']['cyl_rod']['pivot'])
for e in range(-5, 73):
    for k in (0.0, 0.2):
        v = m.pose(0, e, k, 1.0, True)
        M = m.matrices(0, e)
        up = M['otochlaven'][:3, :3] @ up0 + M['otochlaven'][:3, 3]
        X = np.array([1.0, 0, 0])
        a = hits(v, upF, S.bvh(v, turnF), (v, turnF), skip=lambda i, j, c: near_line(c, TRUN, X, 0.13))     # цапфы в щеках
        b = hits(v, cylF, S.bvh(v, upF + turnF), (v, upF + turnF),                                             # серьги в проушинах
                 skip=lambda i, j, c: near_line(c, np.array([0, low[1], low[2]]), X, 0.06) or near_line(c, np.array([0, up[1], up[2]]), X, 0.06))
        for key, val in pairs(a + b).items():
            r = own.setdefault(key, {'e': [e, e], 'n': 0, 'at': val[1]})
            r['e'] = [min(r['e'][0], e), max(r['e'][1], e)]
            r['n'] = max(r['n'], val[0])
C['own'] = own
print('own', own, flush=True)

# соосность и перекрытие половин цилиндра
T = m.A['cylinder']
off, gap = 0.0, []
for e in range(-5, 73):
    M = m.matrices(0, e)
    U = M['otochlaven'][:3, :3] @ up0 + M['otochlaven'][:3, 3]
    d = M['cyl_body'][:3, :3] @ (up0 - low)
    d /= np.linalg.norm(d)
    L = M['cyl_body'][:3, :3] @ low + M['cyl_body'][:3, 3]
    off = max(off, float(np.linalg.norm(np.cross(U - L, d))))
    gap.append(m.A['gun']['cyl_body']['body'] + m.A['gun']['cyl_rod']['rod'] - float(np.linalg.norm(U - L)))
C['cylinder'] = {'length': T['length'], 'off_axis_mm': round(off * 1000, 2), 'min_overlap_mm': round(min(gap) * 1000, 1)}
print('cylinder', C['cylinder'], flush=True)


# ---------- 3. поход и разложенное положение опор ----------
# скользящие пары: балка домкрата внутри поперечины, стойка подножки в направляющей, половины подкосов
SLIDES = [((-0.96, 0.96), (0.62, 0.74), (2.33, 2.49))] + [((x0, x0 + 0.11), (0.83, 1.19), (z - 0.04, z + 0.04))
                                                        for x0 in (-1.185, 1.075) for z in (-2.14, -1.04)]


def joint_skip(deploy):
    lines = m.joints(deploy)

    def skip(i, j, c):
        if {i, j} in ({'brace_l', 'brace_rod_l'}, {'brace_r', 'brace_rod_r'}):
            return True
        if any(all(lo <= c[k] <= hi for k, (lo, hi) in enumerate(box)) for box in SLIDES):
            return True
        return any(near_line(c, p, ax, 0.065) for p, ax in lines)

    return skip


def support_hits(deploy):
    v = m.pose(0, 0, 0, deploy)
    skip = joint_skip(deploy)
    body = m.of('rhs', 'new', 'ach_mount')
    res = hits(v, supF, S.bvh(v, body), (v, body), skip=skip)
    for i, a in enumerate(m.support):
        for b in m.support[i + 1:]:
            if m.A['deploy'][a]['parent'] == b or m.A['deploy'][b]['parent'] == a:
                continue
            res += hits(v, m.of(a), S.bvh(v, m.of(b)), (v, m.of(b)), skip=skip)
    return pairs(res)


C['support_travel'] = support_hits(0.0)
C['support_deployed'] = support_hits(1.0)
C['support_mid'] = {d: support_hits(d) for d in (0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9)}
print('support_mid', C['support_mid'], flush=True)
print('support_travel', C['support_travel'], flush=True)
print('support_deployed', C['support_deployed'], flush=True)
dep = m.pose(deploy=1.0)
C['ground'] = {n: round(float(dep[m.ids[n], 1].min()), 3) for n in ('jack_leg_l', 'jack_leg_r', 'spade_l', 'spade_r', 'platform_legs')}
trav = m.pose(0, 1, 0, 0.0)
tb = hullF + supF
C['travel_hits'] = pairs(hits(trav, gunF, S.bvh(trav, tb), (trav, tb)))
ray = S.bvh(trav, m.of('recoil')).ray_cast(Vector((0.0, 1.907, 0.25)), Vector((0, 1, 0)), 0.2)
C['barrel_over_saddle_mm'] = None if ray[0] is None else round((float(ray[0].y) - 1.906) * 1000, 1)
C['height_travel'] = round(float(S.used(trav, supF)[:, 1].max()), 3)
print('ground', C['ground'], 'travel_hits', C['travel_hits'], 'saddle_mm', C['barrel_over_saddle_mm'], 'height', C['height_travel'], flush=True)

# ---------- 4. колёса: задние — ход подвески 0,12, передние — поворот 38° (объём вокруг шкворня) ----------
C['wheels'] = {}
for deploy in (0.0, 0.5, 1.0):
    p = S.used(m.pose(deploy=deploy), supF)
    rear = (np.abs(p[:, 0]) > 0.72) & (np.abs(p[:, 0]) < 1.135) & (np.hypot(p[:, 1] - 0.439, p[:, 2] + 1.581) < 0.438 + 0.02) & (p[:, 1] < 0.439 + 0.438 + 0.12)
    front = (np.hypot(np.abs(p[:, 0]) - 0.93, p[:, 2] - 1.631) < 0.52) & (p[:, 1] < 1.0)
    C['wheels'][deploy] = {'rear': int(rear.sum()), 'front': int(front.sum())}
print('wheels', C['wheels'], flush=True)

# ---------- 5. расчёт ----------
mv, mf = S.load(men_obj)
C['seated'] = {}
for role, side in (('gunner_travel', 1), ('loader_travel', -1)):
    faces = [f for f in mf if S.node(f) == role]
    p = mv + np.array([-0.03 * side, -0.095, -0.033])
    near = gunF + supF + m.of('ach_mount')
    C['seated'][role] = pairs([(role, b, c) for _, b, c in hits(p, faces, S.bvh(trav, near), (trav, near))])
print('seated', C['seated'], flush=True)

# стоящие на площадке поворачиваются вместе с орудием; касание подошв и настила не считается
STAND = {'gunner': (-0.03, 0.0, 0.0), 'loader': (0.0, 0.0, -0.05)}
C['standing'] = {}
base = m.of('rhs', 'new', 'rest', 'ach_mount') + supF
axis0 = np.array(m.A['gun']['otocvez']['pivot'])


def stand(role, shift, az):
    R = K.rotm([0, 1, 0], az)
    return (mv + np.array(shift) - axis0) @ R.T + axis0, [f for f in mf if S.node(f) == role]


def gun_free(p, faces, az, step=1):
    blocked, what = set(), set()
    for e in range(-5, 73, step):
        for k in (0.2, 0.0):
            v = m.pose(az, e, k, 1.0, True)
            h = hits(p, faces, S.bvh(v, gunF), (v, gunF))
            if h:
                blocked.add(e)
                what |= {b for _, b, _ in h}
                break
    return blocked, sorted(what)


for role, shift in STAND.items():
    res = {}
    for az in range(-20, 21, 5):
        p, faces = stand(role, shift, az)
        h0 = hits(p, faces, S.bvh(still, base), (still, base), skip=lambda i, j, c: c[1] < 0.62)
        blocked, what = gun_free(p, faces, az)
        res[az] = {'free': ranges(blocked), 'gun_parts': what, 'fixed': sorted({b for _, b, _ in h0})}
    C['standing'][role] = res
    print('standing', role, res, flush=True)


# объёмы боеукладки этапа 0 (blender/stage0_fit.py): тумба и орудие в них не заходят
def cuboid(lo, hi):
    v = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float)
    return v, [('box|ammo', '', q) for q in ([0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3])]


BOXES = {'centre': ((-0.47, 0.92, -1.32), (0.47, 1.40, -0.90)), 'side_l': ((0.72, 1.227, -1.66), (1.04, 1.527, -0.86)),
         'side_r': ((-1.04, 1.227, -1.66), (-0.72, 1.527, -0.86))}
C['ammo'] = {}
boxes = {n: S.bvh(*cuboid(*b)) for n, b in BOXES.items()}
mountF = gunF + m.of('ach_mount')
for az in range(-45, 46, 5):
    for e in range(-5, 73):
        t = S.bvh(m.pose(az, e, 0.2, 1.0, True), mountF)
        for n, box in boxes.items():
            if t.overlap(box):
                C['ammo'].setdefault(n, []).append([az, e])
t = S.bvh(trav, mountF + supF)
C['ammo_travel'] = sorted(n for n, box in boxes.items() if t.overlap(box))
C['ammo'] = {n: {'az': sorted({a for a, _ in v}), 'e': [min(e for _, e in v), max(e for _, e in v)]} for n, v in C['ammo'].items()}
print('ammo', C['ammo'], 'travel', C['ammo_travel'], flush=True)

C['floating'] = {name: floating(m, m.pose(0, 0, 0, d)) for name, d in (('travel', 0.0), ('deployed', 1.0))}
print('floating', {k: (len(v), v[:8]) for k, v in C['floating'].items()}, flush=True)

json.dump(C, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CHECK done')
