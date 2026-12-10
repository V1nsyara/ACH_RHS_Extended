# Этап 3: крупные планы своих деталей рядом с образцом (серые рендеры), боеукладка, кронштейн M240B, дымы,
# контуры для наложения (ov_*). Образец только рисуется, в мод ничего из него не идёт.
# blender -b --factory-startup -P stage3_render.py -- <mortar.obj> <pivots.json> <папка details> <корпус res1.obj>
#   <корпус View Cargo .obj> <корпус без крышек.obj> <крышки.obj> <пулемёт RHS.obj> <образец hull.obj> <выход> [теги...]
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scene as C
K = C.K

args = sys.argv[sys.argv.index('--') + 1:]
mortar_obj, pivots_json, details_dir, hull_obj, vc_obj, nolid_obj, lids_obj, gun_obj, ba_obj, out = args[:10]
only = args[10:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = K.Rig(mortar_obj, pivots_json)
P, M = rig.P, rig.M
D = C.Details(details_dir, gun_obj)
DZ = P['shift'][2]
OPEN = P['hatch_open_deg']
keep = lambda n: 'muzzleflash' not in n and 'zasleh' not in n
HULL = K.read(hull_obj, keep)
VC = K.read(vc_obj, keep)
NOLID = K.read(nolid_obj)
BA = K.read(ba_obj, lambda n: n.split('|')[1] == '01' and n.split('|')[-1] != 'off', K.BA_SHIFT)


def ba_part(n):
    p = n.split('|')
    return p[3] if p[2] == 'Chassis' else p[2]


ba = lambda *names: {n: v for n, v in BA.items() if ba_part(n) in names}
pick = lambda *b: {n: M[n] for n in rig.bone(*b)}

BODY, BODY_IN = (0.17, 0.21, 0.17), (0.46, 0.49, 0.43)
STEEL, DISC, HATCH, MAN = (0.66, 0.68, 0.64), (0.48, 0.50, 0.47), (0.55, 0.57, 0.52), (0.30, 0.42, 0.34)
ROUND, RACK, GUN, MOUNT = (0.52, 0.50, 0.24), (0.62, 0.64, 0.60), (0.26, 0.27, 0.29), (0.62, 0.64, 0.60)
LID = (0.24, 0.29, 0.23)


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
META = {}


def want(tag):
    return not only or any(tag.startswith(t) for t in only)


def render(tag, layers, size):
    objs = []
    for meshes, color in layers:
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


def ortho(tag, layers, view, centre, size, S=360):
    if not want(tag):
        return
    fwd, up = {'left': ((-1, 0, 0), (0, 0, 1)), 'top': ((0, 0, -1), (-1, 0, 0)),
               'front': ((0, 1, 0), (0, 0, 1)), 'rear': ((0, -1, 0), (0, 0, 1))}[view]
    f, u = Vector(fwd), Vector(up)
    m = Matrix((f.cross(u), u, -f)).transposed().to_4x4()
    m.translation = B(centre) - f * 25
    cam.matrix_world = m
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(size)
    cam.data.clip_start = 0.1
    render(tag, layers, (round(size[0] * S), round(size[1] * S)))
    META[tag] = {'view': view, 'c': list(centre), 'w': size[0], 'h': size[1], 'S': S}


def pair(tag, ref, our, pos, target, lens, shift=(0, 0, 0), **kw):
    """образец и своё одним ракурсом; shift — на сколько наш узел сдвинут относительно образца."""
    persp(tag + '_ref', ref, pos, target, lens, **kw)
    persp(tag + '_our', our, [a + s for a, s in zip(pos, shift)], [a + s for a, s in zip(target, shift)], lens, **kw)


# ---------- 1. миномёт ----------
ref_m = [(ba('aniim_turret_0'), DISC), (ba('anim_weapon_0', 'anim_recoil_0', 'special', 'special_01'), STEEL)]
our_m = [(pick('mortar_base'), DISC), (pick('otocvez'), DISC), (rig.elevated(rig.rest), STEEL)]
S_ = (0, 0, DZ)
pair('sight_a', ref_m, our_m, (-0.78, 2.48, -1.08), (-0.10, 1.90, -1.80), 66, S_)
pair('sight_b', ref_m, our_m, (-0.28, 2.80, -1.22), (-0.06, 1.88, -1.84), 66, S_)
pair('drive_a', ref_m, our_m, (-1.18, 1.98, -1.22), (-0.20, 1.58, -1.78), 66, S_)
pair('drive_b', ref_m, our_m, (-1.10, 2.05, -2.68), (-0.18, 1.54, -1.88), 66, S_)
pair('breech', ref_m, our_m, (0.62, 2.30, -0.95), (-0.02, 1.76, -1.88), 62, S_)
pair('strut', ref_m, our_m, (0.75, 1.80, -3.45), (-0.05, 1.45, -2.20), 52, S_)
pair('deck', ref_m, our_m, (1.55, 2.15, -0.95), (0.30, 1.18, -1.95), 50, S_)
pair('right', ref_m, our_m, (-2.05, 2.35, -1.70), (-0.15, 1.45, -1.85), 55, S_)
pair('whole', ref_m, our_m, (-2.0, 3.0, -0.2), (0, 1.85, -1.9), 43, S_, size=(900, 900))
pair('whole_r', ref_m, our_m, (2.1, 3.0, -3.7), (0, 1.85, -1.9), 43, S_, size=(900, 900))

# ---------- 2. изнанка створок (раскрыты на 45° выше горизонта, как в образце) ----------
for side, ref_name, our_name in ((1, 'Lhatch', 'hatch_l'), (-1, 'Rhatch', 'hatch_r')):
    ref_h = [(ba(ref_name), HATCH)]
    our_h = [(rig.hatches(OPEN, (our_name,)), HATCH), ({n: v for n, v in pick('hinge_base').items() if n.endswith('_' + our_name[-1])}, DISC)]
    pair('under_' + our_name[-1], ref_h, our_h, (-side * 1.15, 3.85, -2.12), (side * 1.20, 2.50, -2.12), 43, (0, -0.04, 0), size=(1200, 720))
    pair('under_%s_near' % our_name[-1], ref_h, our_h, (-side * 0.05, 3.35, -1.35), (side * 1.20, 2.50, -2.25), 48, (0, -0.04, 0))
persp('under_in', [(clip(VC, lo=(-1.5, 0.6, -3.6), hi=(1.5, 2.13, -0.7)), BODY_IN), (rig.hatches(0), HATCH), (pick('stowed'), STEEL),
                   (pick('mortar_base'), DISC), (D.stow, RACK)], (0.62, 1.38, -0.92), (-0.25, 2.02, -2.45), 19, size=(1200, 760))

# ---------- 3. боеукладка ----------
rounds = {n: v for n, v in D.stow.items() if n.split('|')[-1].startswith('round_')}
racks = {n: v for n, v in D.stow.items() if n not in rounds}
stow = [(rounds, ROUND), (racks, RACK)]
ref_bay = [(clip(ba('body'), lo=(-1.5, 0.6, -3.6), hi=(1.5, 2.05, -0.8)), BODY_IN)]
ref_full = ref_bay + [(ba('aniim_turret_0'), DISC), (ba('anim_weapon_0', 'anim_recoil_0', 'special', 'special_01'), STEEL)]
cut = clip(VC, lo=(-1.5, 0.6, -3.6), hi=(1.5, 2.05, -0.8))
our_bay = [(cut, BODY_IN)] + stow
our_full = our_bay + [(pick('mortar_base'), DISC), (pick('otocvez'), DISC), (rig.elevated(rig.rest), STEEL)]
pair('bay_rl', ref_bay, our_bay, (-0.9, 3.5, -3.9), (0.45, 1.2, -2.0), 30, size=(1100, 820))
pair('bay_rr', ref_bay, our_bay, (0.9, 3.5, -3.9), (-0.45, 1.2, -2.0), 30, size=(1100, 820))
pair('bay_f', ref_full, our_full, (-0.25, 3.7, -0.35), (0.05, 1.1, -2.45), 30, size=(1100, 820))
ortho('bay_top_our', our_full, 'top', (0, 1.5, -2.15), (2.5, 2.9), 320)
ortho('bay_top_crew', our_full + [(rig.crew(ba_obj), MAN)], 'top', (0, 1.5, -2.15), (2.5, 2.9), 320)
mina = {n: v for n, v in rounds.items() if '|round_cl00_' in n}
persp('mina_our', [(mina, ROUND)], (2.236, 1.555, -1.911), (0.455, 1.17, -2.975), 100, (620, 800))
persp('mina_ref', [(ba('Mina'), ROUND)], (1.751, 3.124, -1.386), (-0.03, 2.74, -2.45), 100, (620, 800))
persp('rack_corner', our_bay, (-0.02, 2.05, -1.75), (0.55, 1.12, -2.92), 38, (1000, 760))
persp('rack_side', our_bay, (0.02, 2.02, -1.12), (1.05, 1.40, -2.12), 34, (1000, 760))
persp('rack_side_r', our_bay, (0.10, 1.85, -2.85), (-1.05, 1.38, -1.85), 30, (1000, 760))
persp('rack_ramp', our_bay + [(pick('mortar_base'), DISC), (pick('otocvez'), DISC)], (0.0, 2.35, -1.45), (0.0, 1.0, -3.0), 24, (1200, 760))

# ---------- 4. кронштейн M240B ----------
cmd = {'rhs|hatch_commander': 120.0}
lid_open = C.lids(lids_obj, cmd)
mg0 = lambda az=0.0, el=0.0: [(D.turn(D.bone('mg_turret'), az), MOUNT), (D.turn(D.pitch(D.bone('mg_gun'), el), az), MOUNT),
                              (D.turn(D.pitch(D.gun, el), az), GUN), (D.bone('mg_rail'), DISC)]
ref_mg = lambda: [(ba('turret_1'), MOUNT), (ba('blast7'), GUN)]
roof_ref = clip(ba('body'), lo=(-1.45, 1.9, -1.25), hi=(0.55, 2.45, 0.9))
roof_our = clip(NOLID, lo=(-1.45, 1.9, -1.25), hi=(0.55, 2.45, 0.9))
lids_shut = C.lids(lids_obj, {})
base_our = [(roof_our, BODY), (lids_shut, LID)]
base_ref = [(roof_ref, BODY)]
SH = (0.046, -0.025, -0.025)
for tag, pos, lens in (('mg_left', (2.05, 3.05, 0.05), 60), ('mg_right', (-2.9, 3.05, 0.05), 60), ('mg_rear', (-1.45, 3.5, -1.85), 52), ('mg_front', (-1.35, 3.1, 1.85), 55)):
    pair(tag, base_ref + ref_mg(), base_our + mg0(), pos, (-0.48, 2.55, 0.02), lens, SH)
persp('mg_detail_a', [(roof_our, BODY), (lid_open, LID)] + mg0(), (0.55, 2.98, 0.45), (-0.45, 2.55, -0.28), 55)
persp('mg_detail_b', [(roof_our, BODY), (lid_open, LID)] + mg0(), (-1.35, 2.72, -0.15), (-0.45, 2.52, -0.22), 55)

# вся крыша: раскрытые створки, расчёт, пулемёт на пределах дуги
wide = [(NOLID, BODY), ({k: v for k, v in C.lids(lids_obj, cmd).items()}, LID), (rig.hatches(OPEN), HATCH), (pick('hinge_base'), DISC),
        (D.bone('smoke'), MOUNT), (pick('mortar_base'), DISC)]
live = lambda h=180.0, el=64.0: [(rig.turned(pick('otocvez'), h), DISC), (rig.turned(rig.elevated(el), h), STEEL), (rig.turned(rig.crew(ba_obj), h), MAN)]
arc = json.load(open(os.path.join(details_dir, 'details.json'), encoding='utf-8'))['mg'].get('traverse', [-105, 93])
for tag, az in (('lim_r', arc[0]), ('lim_0', 0), ('lim_l', arc[1])):
    persp(tag + '_p', wide + live() + mg0(az, 0), (-3.4, 4.9, 2.6), (-0.2, 2.3, -1.15), 52, (1000, 760))
    ortho(tag + '_t', wide + live() + mg0(az, 0), 'top', (0, 2.4, -0.9), (3.6, 4.0), 250)
for el in (-15, 0, 20):
    ortho('el_%d' % el, [(clip(NOLID, lo=(-1.5, 1.9, -1.4), hi=(-0.35, 2.45, 1.0)), BODY), (lid_open, LID)] + mg0(0, el), 'left', (-0.45, 2.58, -0.1), (2.1, 1.0), 420)

# ---------- 5. дымы ----------
front = [(HULL, BODY), (D.bone('smoke'), MOUNT), (rig.hatches(0), HATCH)] + mg0()
persp('smoke_front', front, (1.2, 3.6, 3.9), (0, 2.1, 0.1), 45, (1200, 700))
persp('smoke_l', [(HULL, BODY), (D.bone('smoke'), MOUNT)], (2.0, 2.85, 0.95), (1.07, 2.17, 0.02), 60)
persp('smoke_r', [(HULL, BODY), (D.bone('smoke'), MOUNT)] + mg0(), (-2.05, 2.9, 1.0), (-1.07, 2.17, 0.02), 58)
persp('smoke_back', [(HULL, BODY), (D.bone('smoke'), MOUNT)], (0.35, 2.75, -0.75), (1.1, 2.16, 0.05), 55)
ortho('smoke_top', [(HULL, BODY), (D.bone('smoke'), MOUNT)] + mg0(), 'top', (0, 2.2, 0.1), (2.8, 2.9), 250)

# ---------- 6. машина целиком ----------
ref_v = [(ba('body', 'apparel', 'LR001', 'LR002', 'LR003', 'LR004', 'RR001', 'RR002', 'RR003', 'RR004'), BODY), (ba('aniim_turret_0'), DISC),
         (ba('anim_weapon_0', 'anim_recoil_0', 'special', 'special_01'), STEEL), (ba('Lhatch', 'Rhatch'), HATCH), (ba('lod_0'), MAN), (ba('turret_1'), MOUNT), (ba('blast7'), GUN)]
our_v = wide + live() + mg0() + stow
pair('veh_rear', ref_v, our_v, (-3.6, 5.4, -7.2), (0, 2.0, -1.5), 52, size=(1200, 820))
pair('veh_front', ref_v, our_v, (4.8, 5.2, 3.6), (0, 2.0, -1.2), 52, size=(1200, 820))

# ---------- 7. контуры миномёта для наложения ----------
for view, c, size in (('left', (0, 1.8, -1.9), (2.2, 2.1)), ('rear', (0, 1.8, -1.9), (1.8, 2.1)), ('top', (0, 1.8, -1.9), (2.2, 1.7))):
    mm = [(pick('mortar_base'), DISC), (pick('otocvez'), DISC), (rig.elevated(rig.rest), STEEL)]
    ortho('ov_%s_ref' % view, ref_m, view, (c[0], c[1], c[2] - DZ), size, 420)
    ortho('ov_%s_our' % view, mm, view, c, size, 420)
# наложение кронштейна и пулемёта (наш узел относительно образца сдвинут на SH)
for view, c, size in (('left', (-0.46, 2.6, 0.12), (1.7, 0.9)), ('top', (-0.46, 2.6, 0.12), (1.7, 0.7))):
    ortho('mgov_%s_ref' % view, ref_mg(), view, [a - s for a, s in zip(c, SH)], size, 600)
    ortho('mgov_%s_our' % view, mg0()[:3], view, c, size, 600)

path = os.path.join(out, 'meta.json')
if os.path.isfile(path):
    META = {**json.load(open(path)), **META}
json.dump(META, open(path, 'w'))
print('RENDERS DONE')
