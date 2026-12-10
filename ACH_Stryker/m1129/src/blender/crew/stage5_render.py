# Этап 5: серые рендеры расчёта (манекен Армы в записанных позах) в машине.
# blender -b --factory-startup -P stage5_render.py -- <data.json> <poses.json> <дамп.json> <временная папка> <выход> [теги...]
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import crew_scene as S

argv = sys.argv[sys.argv.index('--') + 1:]
data, poses, dump, tmp, out = argv[:5]
only = argv[5:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
C = S.Crew(data, poses, dump, tmp)
rig, D, man = C.rig, C.D, C.man
P = rig.P
OPEN = P['hatch_open_deg']
HULL = C.hull

BODY, BODY_IN = (0.17, 0.21, 0.17), (0.46, 0.49, 0.43)
STEEL, DISC, HATCH = (0.66, 0.68, 0.64), (0.48, 0.50, 0.47), (0.55, 0.57, 0.52)
ROUND, GUN, MOUNT, LID = (0.52, 0.50, 0.24), (0.20, 0.21, 0.23), (0.62, 0.64, 0.60), (0.24, 0.29, 0.23)
COL = {'Gunner': (0.28, 0.45, 0.70), 'Loader': (0.33, 0.56, 0.34), 'Cmdr': (0.80, 0.46, 0.16), 'Cargo5': (0.55, 0.36, 0.64), 'FFV': (0.70, 0.66, 0.30)}


def pick(*b):
    return {n: rig.M[n] for n in rig.bone(*b)}


def clip(meshes, lo=(-99, -99, -99), hi=(99, 99, 99)):
    res = {}
    for name, (v, t) in meshes.items():
        pts, tris = [], []
        for tri in t:
            poly = [v[i] for i in tri]
            for axis in range(3):
                for sign, lim in ((1, lo[axis]), (-1, -hi[axis])):
                    if not poly:
                        break
                    new = []
                    for i, a in enumerate(poly):
                        b = poly[(i + 1) % len(poly)]
                        da, db = sign * a[axis] - lim, sign * b[axis] - lim
                        if da >= 0:
                            new.append(a)
                        if (da < 0) != (db < 0) and da != db:
                            new.append(a + (b - a) * (da / (da - db)))
                    poly = new
            if len(poly) >= 3:
                b0 = len(pts)
                pts.extend(poly)
                tris.append(tuple(range(b0, len(pts))))
        if tris:
            res[name] = (pts, tris)
    return res


scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type = 'STUDIO', 'OBJECT', True, 'BOTH'
sh.cavity_ridge_factor, sh.cavity_valley_factor = 1.5, 1.4
sh.show_shadows, sh.shadow_intensity = True, 0.25
scene.display.light_direction = (0.35, -0.45, 0.82)
scene.display.render_aa = '16'
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 100
B = lambda p: Vector((p[0], -p[2], p[1]))


def want(tag):
    return not only or any(tag.startswith(t) for t in only)


def render(tag, layers, size):
    objs = []
    flat = []
    for item in layers:
        flat.extend(item if isinstance(item, list) else [item])
    for item in flat:
        meshes, color = item[:2]
        smooth = len(item) > 2
        pts, faces = [], []
        for v, t in meshes.values():
            b = len(pts)
            pts.extend(B(p) for p in v)
            faces.extend([b + i for i in x] for x in t)
        if not faces:
            continue
        me = bpy.data.meshes.new('m')
        me.from_pydata(pts, [], faces)
        me.shade_smooth()
        if not smooth:
            me.set_sharp_from_angle(angle=math.radians(40))
        o = bpy.data.objects.new('o', me)
        o.color = (*color, 1)
        scene.collection.objects.link(o)
        objs.append(o)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, tag + '.png')
    bpy.ops.render.render(write_still=True)
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)


def persp(tag, layers, pos, target, lens=60, size=(1000, 760), near=0.03):
    if not want(tag):
        return
    cam.location = B(pos)
    cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    cam.data.clip_start = near
    render(tag, layers, size)


def ortho(tag, layers, view, centre, size, S_=360):
    if not want(tag):
        return
    fwd, up = {'left': ((-1, 0, 0), (0, 0, 1)), 'right': ((1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)),
               'front': ((0, 1, 0), (0, 0, 1)), 'rear': ((0, -1, 0), (0, 0, 1))}[view]
    f, u = Vector(fwd), Vector(up)
    m = Matrix((f.cross(u), u, -f)).transposed().to_4x4()
    m.translation = B(centre) - f * 25
    cam.matrix_world = m
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(size)
    cam.data.clip_start = 0.1
    render(tag, layers, (round(size[0] * S_), round(size[1] * S_)))


SKIN = (0.88, 0.72, 0.56)


def man_layer(body, who):
    """манекен двумя слоями: кисти отдельным цветом, чтобы было видно, на чём лежат."""
    hands = [t for t, p in zip(body.tris, body.part) if p.startswith('кисть')]
    rest = [t for t, p in zip(body.tris, body.part) if not p.startswith('кисть')]
    return [({who: (body.v, rest)}, COL[who], True), ({who + 'h': (body.v, hands)}, SKIN, True)]


def circle(heading=180.0, el=64.0, recoil=0.0):
    return [(pick('mortar_base'), DISC), (rig.turned(pick('otocvez'), heading), DISC), (rig.turned(rig.elevated(el, recoil), heading), STEEL)]


def crew_circle(heading=180.0, state=''):
    return [man_layer(C.body(w + state).turned(rig.axis, heading - 180.0), w) for w in ('Gunner', 'Loader')]


def mg(az=0.0, el=0.0):
    return [(D.turn(D.bone('mg_turret'), az), MOUNT), (D.turn(D.pitch(D.bone('mg_gun'), el), az), MOUNT), (D.turn(D.pitch(D.gun, el), az), GUN), (D.bone('mg_rail'), DISC)]


def cmdr(az=0.0, state=''):
    return [man_layer(C.body('Cmdr' + state).turned(D.axis, az), 'Cmdr')]


def five(ref=None, turn=0.0, state=''):
    if ref:
        p = C.poses['cargo_in']['proxy']
        b = C.body_from(man.place(man.ref(ref, -1), p, -90.0)).turned(np.array([p[0], 0, p[2]]), turn)
    else:
        b = C.body('Cargo5_In' + state)
    return [man_layer(b, 'Cargo5')]


def lids(which=None):
    return (C.lids_set(which), LID)


OPENED = {'rhs|hatch_commander': 120.0, 'rhs|hatch_front': 90.0}
roof_open = [(HULL, BODY), lids(OPENED), (rig.hatches(OPEN), HATCH), (pick('hinge_base'), DISC), (D.bone('smoke'), MOUNT)]
stow = [(D.stow, MOUNT)]
# отсек в разрезе: без крыши выше y 2,0 и без правого/левого борта
bay = clip(HULL, lo=(-1.5, 0.6, -3.6), hi=(1.5, 2.0, 0.35))
bay_nol = clip(HULL, lo=(-1.5, 0.6, -3.6), hi=(0.9, 2.0, 0.35))
bay_nor = clip(HULL, lo=(-0.9, 0.6, -3.6), hi=(1.5, 2.0, 0.35))

# ---------- 1. сверху ----------
for h in (180, 90, 0, 270):
    ortho('top_%d' % h, roof_open + circle(h) + stow + crew_circle(h) + mg(0, 0) + cmdr(0) + five('vt2idle'), 'top', (0, 2.3, -1.4), (3.3, 3.7), 230)
# ---------- 2. снаружи по курсам ----------
for h in (180, 90, 0, 270):
    persp('head_%d' % h, roof_open + circle(h) + stow + crew_circle(h) + mg() + cmdr() + five('tc_out'), (-3.3, 5.0, -5.6), (0, 2.15, -1.45), 50, (1000, 760))
persp('all_front', roof_open + circle() + stow + crew_circle() + mg() + cmdr() + five('tc_out'), (3.6, 4.6, 3.4), (0, 2.2, -1.2), 52, (1200, 800))
persp('all_rear', roof_open + circle() + stow + crew_circle() + mg() + cmdr() + five('tc_out'), (-3.0, 4.8, -6.2), (0, 2.1, -1.5), 52, (1200, 800))
# ---------- 3. изнутри: наводчик ----------
inner = [(bay, BODY_IN)] + circle() + stow
persp('gun_sight', circle() + crew_circle(), (0.35, 2.55, -0.75), (-0.30, 1.78, -1.80), 55, (1000, 800))
persp('gun_front', [(clip(bay, hi=(1.5, 1.5, 0.35)), BODY_IN)] + circle() + crew_circle(), (-0.95, 2.95, -0.55), (-0.30, 1.62, -1.85), 40, (1000, 800))
persp('gun_wheels', circle() + crew_circle()[:1], (-0.30, 2.75, -2.55), (-0.33, 1.60, -1.80), 50, (900, 800))
ortho('gun_side', circle() + crew_circle()[:1], 'front', (-0.25, 1.85, -1.8), (1.7, 1.8), 430)
ortho('gun_top', circle() + crew_circle()[:1], 'top', (-0.30, 1.8, -1.80), (1.5, 1.5), 430)
# ---------- 4. заряжающий ----------
persp('load_a', inner + crew_circle(), (-1.5, 3.5, -3.55), (0.2, 2.15, -2.1), 42, (1000, 800))
persp('load_b', circle() + crew_circle()[1:], (-0.65, 2.85, -0.85), (0.25, 2.05, -2.15), 40, (900, 800))
ortho('load_rear', circle(180, 85) + crew_circle()[1:], 'rear', (0.1, 2.05, -2.1), (1.7, 2.0), 400)
ortho('load_feet', [(pick('otocvez'), DISC)] + crew_circle()[1:], 'top', (0.35, 1.3, -2.02), (1.1, 1.2), 450)
# ---------- 5. крайние возвышения и откат ----------
for el in (47, 64, 85):
    ortho('el_%d' % el, [(clip(HULL, lo=(-1.5, 0.6, -3.6), hi=(-0.9, 2.13, -0.3)), BODY_IN)] + circle(180, el) + crew_circle(), 'left', (0, 2.05, -1.95), (2.1, 2.2), 330)
    ortho('elr_%d' % el, circle(180, el) + crew_circle(), 'rear', (0, 2.05, -1.9), (2.0, 2.2), 330)
ortho('el_47_recoil', circle(180, 47, P['recoil_travel']) + crew_circle(), 'rear', (0, 2.05, -1.9), (2.0, 2.2), 330)
# ---------- 6. сидящие под закрытыми створками ----------
shut = [(pick('mortar_base', 'stowed'), STEEL), lids({})] + stow
seated = [man_layer(C.body(n), w) for n, w in (('Gunner_In', 'Gunner'), ('Loader_In', 'Loader'), ('Cmdr_In', 'Cmdr'), ('Cargo5_In', 'Cargo5'))]
ortho('seat_top', [(clip(HULL, lo=(-1.5, 0.6, -3.6), hi=(1.5, 1.95, 0.6)), BODY_IN)] + [(pick('mortar_base', 'stowed'), STEEL)] + stow + seated, 'top', (0, 1.5, -1.1), (2.6, 2.4), 320)
persp('seat_rear', [(clip(HULL, lo=(-1.5, 0.6, -3.0), hi=(1.5, 2.13, 0.35)), BODY_IN), (pick('mortar_base', 'stowed'), STEEL)] + stow + seated, (0.7, 2.45, -2.55), (-0.1, 1.3, -0.85), 24, (1200, 760))
persp('seat_a', [(bay, BODY_IN), (pick('mortar_base', 'stowed'), STEEL)] + stow + seated, (-1.7, 3.5, -2.4), (0.1, 1.2, -0.85), 38, (1000, 760))
persp('seat_b', [(bay, BODY_IN), (pick('mortar_base', 'stowed'), STEEL)] + stow + seated, (1.7, 3.5, -2.4), (-0.1, 1.2, -0.85), 38, (1000, 760))
ortho('seat_sec_l', [(clip(HULL, lo=(0.06, 0.6, -3.4), hi=(1.5, 2.25, 0.35)), BODY_IN), (rig.hatches(0, ('hatch_l',)), HATCH)] + [seated[1], seated[3]], 'right', (0, 1.5, -1.0), (2.2, 1.7), 380)
ortho('seat_sec_r', [(clip(HULL, lo=(-1.5, 0.6, -3.4), hi=(-0.12, 2.25, 0.35)), BODY_IN), (rig.hatches(0, ('hatch_r',)), HATCH)] + [seated[0], seated[2]], 'left', (0, 1.5, -1.0), (2.2, 1.7), 380)
ortho('seat_front', [(clip(HULL, lo=(-1.5, 0.6, -1.45), hi=(1.5, 2.3, -0.1)), BODY_IN)] + seated, 'rear', (0, 1.5, -1.0), (2.4, 1.8), 360)
# ---------- 7. командир ----------
cm_roof = [(clip(HULL, lo=(-1.5, 1.9, -1.4), hi=(0.55, 2.45, 0.9)), BODY), lids({'rhs|hatch_commander': 120.0}), (D.bone('smoke'), MOUNT)]
for az in (-105, 0, 90):
    persp('cmd_az%d' % az, roof_open + circle() + mg(az, 0) + cmdr(az) + five('tc_out'), (-2.6, 4.2, 1.9), (-0.3, 2.5, -0.65), 55, (1000, 760))
    ortho('cmd_top%d' % az, roof_open + mg(az, 0) + cmdr(az), 'top', (-0.45, 2.5, -0.6), (1.9, 1.9), 330)
for el in (-15, 0, 20):
    ortho('cmd_el%d' % el, cm_roof + mg(0, el) + cmdr(0), 'left', (-0.45, 2.65, -0.35), (1.7, 1.25), 460)
persp('cmd_hands', cm_roof + mg(0, 0) + cmdr(0), (0.5, 3.35, 0.25), (-0.45, 2.68, -0.35), 55, (900, 760))
persp('cmd_back', cm_roof + mg(0, 0) + cmdr(0), (-1.55, 3.35, -1.55), (-0.42, 2.6, -0.4), 50, (900, 760))
ortho('cmd_inside', [(clip(HULL, lo=(-0.5, 0.6, -1.6), hi=(1.5, 3.2, 0.2)), BODY_IN)] + mg(0, 0) + cmdr(0), 'left', (-0.45, 1.9, -0.65), (1.6, 2.5), 330)
# ---------- 8. пятый номер ----------
persp('five_out', roof_open + circle() + mg(0, 0) + cmdr(0) + five('tc_out') + crew_circle(), (2.9, 4.2, 1.3), (0.15, 2.4, -0.9), 52, (1000, 760))
persp('five_ffv', roof_open + circle() + mg(-45, 0) + cmdr(-45) + five('vt2aim', -40) + crew_circle(), (2.2, 4.4, 1.9), (0.1, 2.4, -0.9), 52, (1000, 760))
persp('ffv_loader', roof_open + circle() + stow + crew_circle()[:1] + [man_layer(C.body_from(man.place(man.ref('vt2aim'), C.poses['loader_out']['proxy'], C.poses['loader_out']['yaw'])).turned(np.array([0.42, 0, -2.0]), 180), 'FFV')] + mg() + cmdr(),
      (-2.8, 4.6, -4.6), (0.1, 2.3, -1.8), 50, (1000, 760))
# ---------- 9. позы смерти ----------
dead = lambda n, w: man_layer(C.body(n), w)
persp('dead_circle', circle() + [dead('Gunner_Dead', 'Gunner'), dead('Loader_Dead', 'Loader')], (-1.6, 3.7, -3.4), (-0.05, 1.7, -1.95), 45, (1000, 760))
persp('dead_circle_f', circle() + [dead('Gunner_Dead', 'Gunner'), dead('Loader_Dead', 'Loader')], (0.9, 3.5, -0.35), (-0.05, 1.6, -1.95), 40, (1000, 760))
persp('dead_seat', [(bay, BODY_IN), (pick('mortar_base', 'stowed'), STEEL)] + stow + [dead(n + '_In_Dead', n) for n in ('Gunner', 'Loader', 'Cmdr', 'Cargo5')], (-1.5, 3.4, -2.5), (0.05, 1.15, -0.85), 36, (1000, 760))
persp('dead_cmd', cm_roof + mg(0, 0) + [dead('Cmdr_Dead', 'Cmdr')], (-1.7, 3.6, -1.7), (-0.42, 2.4, -0.55), 48, (900, 760))
ortho('dead_cmd_side', cm_roof + mg(0, 0) + [dead('Cmdr_Dead', 'Cmdr')], 'left', (-0.45, 2.45, -0.45), (1.8, 1.6), 380)
# ---------- 10. переходы ----------
for n, w in (('Gunner_TurnOut', 'Gunner'), ('Loader_TurnOut', 'Loader'), ('Cmdr_TurnOut', 'Cmdr'), ('Cargo5_TurnOut', 'Cargo5')):
    for k in (0, 1, 2, 3, 4):
        f = round(k * (C.frames(n) - 1) / 4)
        persp('tr_%s_%d' % (w, k), [(clip(HULL, lo=(-1.5, 0.6, -3.0), hi=(1.5, 2.0, 0.35)), BODY_IN)] + circle() + [man_layer(C.body(n, f), w)],
              (-1.9 if w in ('Loader', 'Cargo5') else 1.9, 3.7, -2.9), (0.4 if w in ('Loader', 'Cargo5') else -0.45, 1.75, -1.2 if w in ('Gunner', 'Loader') else -0.7), 40, (440, 470))
print('RENDERS DONE')
