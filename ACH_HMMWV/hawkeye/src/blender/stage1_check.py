# Этап 1: проверки корпуса — орудие против нового корпуса, поход на опоре, манекены на сиденьях, крепление новых деталей.
# blender -b --factory-startup -P stage1_check.py -- <папка obj замеров> <папка new_*.obj> <measure.json> <выход check.json>
# Цапфы и ход отката — по решению пользователя: +0,2 м над образцом, 0,2 м.
import json, math, os, sys
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S

obj_dir, new_dir, meas, out = (os.path.abspath(a) for a in sys.argv[sys.argv.index('--') + 1:][:4])
R = json.load(open(meas, encoding='utf-8'))
LIFT, KICK, TRAVEL = 0.2, 0.2, 1.0
HINGE_Y, HINGE_Z = 1.875, 0.270                             # ось откидного верха опоры (tools/hull_build.js)
TURRET, TRUN0, MT = (np.array(R['gun'][k]) for k in ('turret_axis', 'trunnion', 'm119_trunnion'))
TRUN = TRUN0 + [0, LIFT, 0]

mv, mf = S.load(os.path.join(obj_dir, 'm119.obj'))
gun_faces = [f for f in mf if S.node(f) in ('recoil', 'otochlaven')]      # ствол с казёнником и люлька с прицелом
ids = sorted({i for f in gun_faces for i in f[2]})
remap = {i: k for k, i in enumerate(ids)}
gp = (mv - MT + TRUN)[ids]
gf = [(f[0], f[1], [remap[i] for i in f[2]]) for f in gun_faces]
moves = np.zeros(len(gp), bool)                             # откатывается только узел recoil, люлька стоит
for f in gun_faces:
    if S.node(f) == 'recoil':
        moves[[remap[i] for i in f[2]]] = True


def gun(az, elev, kick):
    return S.rot_y(S.rot_x(gp - np.outer(moves, [0, 0, kick]), TRUN, elev), TURRET, az)


hv, hf = S.load(os.path.join(new_dir, 'new_res1.obj'))
static = [f for f in hf if S.node(f) != 'rest']
rest = [f for f in hf if S.node(f) == 'rest']


def folded(v):                                              # верх опоры назад на 90°
    w = v.copy()
    i = sorted({i for f in rest for i in f[2]})
    dy, dz = v[i, 1] - HINGE_Y, v[i, 2] - HINGE_Z
    w[i, 1], w[i, 2] = HINGE_Y + dz, HINGE_Z - dy
    return w


deployed = S.bvh(folded(hv), static + rest)
travel = S.bvh(hv, static + rest)
C = {'lift': LIFT, 'recoil': KICK, 'travel_elev': TRAVEL}


def ranges(blocked):
    free, start = [], None
    for e in range(-5, 74):
        ok = e <= 72 and e not in blocked
        if ok and start is None:
            start = e
        if not ok and start is not None:
            free.append([start, e - 1])
            start = None
    return free


# ---------- наводка: опора сложена ----------
C['sweep'] = {}
for az in list(range(-45, 46, 5)) + [-3, -2, -1, 1, 2, 3]:
    blocked = {e for e in range(-5, 73) if any(S.bvh(gun(az, e, k), gf).overlap(deployed) for k in (0.0, KICK))}
    C['sweep'][az] = ranges(blocked)
print('sweep', {a: C['sweep'][a] for a in sorted(C['sweep'])}, flush=True)

# ---------- поход: ствол на опоре ----------
g = gun(0, TRAVEL, 0.0)
C['travel_hits'] = len(S.bvh(g, gf).overlap(travel))
ray = S.bvh(g, gf).ray_cast(Vector((0.0, 1.907, 0.25)), Vector((0, 1, 0)), 0.2)
C['barrel_over_saddle'] = None if ray[0] is None else round(float(ray[0].y) - 1.906, 4)
C['folded_top'] = round(float(S.used(folded(hv), rest)[:, 1].max()), 3)
print('travel', {k: C[k] for k in ('travel_hits', 'barrel_over_saddle', 'folded_top')}, flush=True)

# ---------- сидящие на скамьях: проёмы внутрь на 0,03, вниз на 0,095 и назад на 0,033 от мест этапа 0 ----------
fv, ff = S.load(os.path.join(obj_dir, 'men_fit.obj'))
base_hull = S.bvh(hv, [f for f in hf if S.node(f) == 'rhs'])
new_faces = [f for f in hf if S.node(f) == 'new']
C['seated'] = {}
for role, side in (('gunner_travel', 1), ('loader_travel', -1)):
    faces = [f for f in ff if S.node(f) == role]
    p = fv + np.array([-0.03 * side, -0.095, -0.033])
    pts = S.used(p, faces)
    t = S.bvh(p, faces)
    seat = pts[(pts[:, 0] * side > 0.70) & (pts[:, 0] * side < 1.055) & (pts[:, 2] > -0.73) & (pts[:, 2] < -0.195) & (pts[:, 1] > 1.0)]
    C['seated'][role] = {'feet_y': round(float(pts[:, 1].min()), 3), 'max_x': round(float((pts[:, 0] * side).max()), 3),
                         'hits_rhs': len(t.overlap(base_hull)), 'hits_gun': len(t.overlap(S.bvh(g, gf))),
                         'sink_into_cushion': round(float(max(0.0, 1.270 - seat[:, 1].min())), 3),
                         'verts_in_cushion': int((seat[:, 1] < 1.270).sum()), 'proxy': [round(0.72 * side, 3), 1.39, -0.50]}
print('seated', C['seated'], flush=True)


# ---------- новые детали не висят в воздухе ----------
def islands(v, faces):
    par = {}

    def find(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    key = lambda i: tuple(np.round(v[i], 4))
    for f in faces:
        for i in f[2][1:]:
            par[find(key(i))] = find(key(f[2][0]))
    comp = {}
    for f in faces:
        comp.setdefault(find(key(f[2][0])), []).append(f)
    return list(comp.values())


def touches(v, faces, tree, tol=0.006):
    if S.bvh(v, faces).overlap(tree):
        return True
    return any(tree.find_nearest(Vector(p), tol)[0] is not None for p in S.used(v, faces))


C['floating'] = {}
for name in ('res0', 'res1', 'res2', 'res3', 'pilot', 'cargo'):
    v, faces = S.load(os.path.join(new_dir, 'new_%s.obj' % name))
    base = [f for f in faces if S.node(f) == 'rhs']
    rest_of = islands(v, [f for f in faces if S.node(f) != 'rhs'])
    held = base
    while True:
        tree = S.bvh(v, held)
        ok = [c for c in rest_of if touches(v, c, tree)]
        if not ok:
            break
        held = held + [f for c in ok for f in c]
        rest_of = [c for c in rest_of if not any(c is o for o in ok)]
    C['floating'][name] = [S.box(v, c) for c in rest_of]
    print('floating', name, len(C['floating'][name]), C['floating'][name][:4], flush=True)

json.dump(C, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('CHECK done')
