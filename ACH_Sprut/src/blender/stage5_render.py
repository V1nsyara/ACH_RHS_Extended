# Этап 5: рендеры экипажа — манекены в люках среди новых узлов, сверху, в разрезах и из глаз. Workbench, серо-синие, голова красная.
# blender -b --factory-startup -P stage5_render.py -- <donor.obj> <donor.json> <new.obj> <new.json> <tubes.obj,gun.obj> <crew5.obj> <crew5.json> <выход>
# Пишет <вид>.png. VIEWS=a,b — только эти виды. Координаты замеров: X влево, Y вверх, Z вперёд.
import json, math, os, re, sys
import numpy as np
import bpy, bmesh
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage5_lib import *

donor_obj, donor_json, new_obj, new_json, extra_objs, crew_obj, crew_json, out = sys.argv[sys.argv.index('--') + 1:][:8]
os.makedirs(out, exist_ok=True)
D = json.load(open(donor_json, encoding='utf-8'))
N = json.load(open(new_json, encoding='utf-8'))
PT = {k: np.array(v) for k, v in D['points'].items()}
PIV = {k: np.array(v) for k, v in N['pivots'].items()}
donor = {k: v for k, v in read_obj(donor_obj).items() if k != 'dn|antena2'}      # правый штырь донора заменён толстой антенной
own = dict(read_obj(new_obj))
for e in extra_objs.split(','):
    own.update(read_obj(e))
ALL = {**donor, **own}


def bone(n):
    return n.split('|')[1 if n.startswith('dn|') else 0]


def names(*bs):
    return [n for n in ALL if bone(n) in bs]


TURRET = names('otocvez', 'damagevez', 'ejectport', 'antena1', 'smokecap1', 'smokecap2', 'smokecap3', 'smokecap4', 'smokecap5', 'smokecap6', 'antena2')
GROUPS = {
    'hull': names('hull') + [n for n in names(*[bone(n) for n in donor]) if bone(n) not in ('otocvez', 'damagevez', 'ejectport', 'antena1', 'poklop_driver', 'poklop_gunner', 'poklop_commander', 'autoloader', 'recoilhlaven', 'commander_turret') and not bone(n).startswith('smokecap')],
    'hullarm': names('ach_armor'),
    'turret': TURRET, 'turretarm': names('ach_armor_turret'),
    'gun': names('autoloader', 'recoilhlaven'), 'pano': names('ach_pano_turret'), 'mody': names('ach_mod_turret'), 'modg': names('ach_mod_gun'),
    'com': names('commander_turret'), 'lid_g': names('poklop_gunner'), 'lid_c': names('poklop_commander'), 'lid_d': names('poklop_driver'),
}
GROUPS['hull'] = [n for n in dict.fromkeys(GROUPS['hull']) if n.startswith('dn|')]
OWNSET = set(own)
HATCH_AXIS = {'g': ('osa_poklop_gunner', 90, 'lid_g'), 'c': ('osa_poklop_commander', 90, 'lid_c'), 'd': ('osa_poklop_driver', 120, 'lid_d')}
OPEN = {}
for k, (axis, ang, grp) in HATCH_AXIS.items():
    p0, p1 = PT[axis][0], PT[axis][1]
    v = np.concatenate([ALL[n][0] for n in GROUPS[grp]])
    sign = max((1, -1), key=lambda s: rotate(v, p0, p1, s * ang)[:, 1].mean())
    OPEN[k] = (p0, p1, sign * ang)
AX, TR, PX, MA, MT, CX = PT['osaveze'][0], PT['osahlavne'][0], PIV['pano_axis'], PIV['module_axis'], PIV['module_trunnion'], PT['commander_turret_axis'][0]
PROXY = {'gunner': np.array((0.594, 2.256, -0.373)), 'commander': np.array((-0.588, 2.250, -0.377)), 'driver': np.array((-0.014, 1.059, 2.477))}
ROLE = {'gun': 'gunner', 'cmd': 'commander', 'drv': 'driver'}
CREW = {p: Crew(crew_obj, crew_json, p) for p in ('gun_in', 'cmd_in', 'drv_in', 'gun_out_t', 'gun_out_r', 'cmd_out_t', 'cmd_out_r', 'drv_out')}

GREY, NEW, ARM, GUNC = (0.66, 0.68, 0.70, 1), (0.36, 0.58, 0.82, 1), (0.88, 0.52, 0.20, 1), (0.14, 0.15, 0.17, 1)
BRASS, GLASS = (0.72, 0.58, 0.24, 1), (0.08, 0.20, 0.28, 1)
PART = {'head': (0.92, 0.12, 0.12, 1), 'hand': (0.98, 0.84, 0.10, 1), 'arm': (0.95, 0.62, 0.10, 1), 'torso': (0.22, 0.62, 0.30, 1), 'leg': (0.14, 0.42, 0.22, 1), 'rifle': (0.05, 0.05, 0.05, 1)}


def B(p):
    return Vector((p[0], -p[2], p[1]))


def clip(v, t, axis, val, keep):
    """обрезка плоскостью axis=val: keep = '<' оставляет часть с меньшими значениями, '>' с большими."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in v]
    for a, b, c in t:
        try:
            bm.faces.new((vs[a], vs[b], vs[c]))
        except ValueError:
            pass
    no = [0, 0, 0]
    no[axis] = 1
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=[val if i == axis else 0 for i in range(3)], plane_no=no,
                                 clear_outer=(keep == '>'), clear_inner=(keep == '<'))
    bm.verts.index_update()
    nv = np.array([tuple(x.co) for x in bm.verts])
    nt = []
    for f in bm.faces:
        ids = [x.index for x in f.verts]
        nt.extend((ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1))
    bm.free()
    return nv, nt


def bl_obj(name, v, t, colour):
    me = bpy.data.meshes.new(name)
    me.from_pydata([B(p) for p in v], [], [tuple(x) for x in t])
    me.shade_flat()
    o = bpy.data.objects.new(name, me)
    o.color = colour
    bpy.context.scene.collection.objects.link(o)
    return o


def colour_of(n, grp):
    if n.startswith('dn|'):
        return GREY
    name = n.split('|')[-1]
    if name.startswith('glass_'):
        return GLASS
    if name == 'rhs_pkt':
        return GUNC
    if name.startswith('rhs_belt'):
        return BRASS
    return ARM if grp in ('hullarm', 'turretarm') else NEW


def transform(grp, v, S):
    """положение узла в состоянии S: az, el (орудие), mod (панорама и модуль), mel (пулемёт модуля), lids {g, c, d}."""
    if grp in ('lid_g', 'lid_c', 'lid_d'):
        k = grp[-1]
        if S['lids'].get(k):
            p0, p1, a = OPEN[k]
            v = rotate(v, p0, p1, a)
    if grp == 'gun':
        v = pitch(v, TR, S['el'])
    elif grp == 'pano':
        v = yaw(v, PX, S['mod'])
    elif grp == 'mody':
        v = yaw(v, MA, S['mod'])
    elif grp == 'modg':
        v = yaw(pitch(v, MT, S['mel']), MA, S['mod'])
    elif grp == 'com':
        v = yaw(v, CX, S['mod'])
    if grp in ('turret', 'turretarm', 'gun', 'pano', 'mody', 'modg', 'com', 'lid_g', 'lid_c'):
        v = yaw(v, AX, S['az'])
    return v


def build(S, roi=None, cut=None, hide=()):
    """объекты состояния S; roi — (lo, hi) только тела, чья рамка пересекает область; cut = (ось 0/1/2, значение, сторона)."""
    objs = []
    for grp, ns in GROUPS.items():
        if grp in hide:
            continue
        for n in ns:
            v, t = ALL[n]
            w = transform(grp, v, S)
            if roi is not None and (w.max(0) < roi[0]).any() or roi is not None and (w.min(0) > roi[1]).any():
                continue
            if cut:
                if (cut[2] == '<' and w[:, cut[0]].min() >= cut[1]) or (cut[2] == '>' and w[:, cut[0]].max() <= cut[1]):
                    continue
                if w[:, cut[0]].min() < cut[1] < w[:, cut[0]].max():
                    w, tt = clip(w, t, cut[0], cut[1], cut[2])
                    t = tt
            objs.append(bl_obj(n, w, t, colour_of(n, grp)))
    for pose, turn in S.get('crew', []):
        role = ROLE[pose.split('_')[0]]
        c = CREW[pose]
        for part, (v, t) in c.place(PROXY[role], turn).items():
            w = yaw(v, AX, S['az']) if role != 'driver' else v
            if cut:
                if (cut[2] == '<' and w[:, cut[0]].min() >= cut[1]) or (cut[2] == '>' and w[:, cut[0]].max() <= cut[1]):
                    continue
                if w[:, cut[0]].min() < cut[1] < w[:, cut[0]].max():
                    w, t = clip(w, t, cut[0], cut[1], cut[2])
            objs.append(bl_obj(pose + '|' + part, w, t, PART[part]))
    return objs


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.cavity_type, sh.show_object_outline = 'STUDIO', 'OBJECT', True, 'BOTH', False
sh.show_backface_culling = False
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new('w')
scene.world.color = (0.93, 0.94, 0.95)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
scene.collection.objects.link(cam)
scene.camera = cam


def shoot(name, pos, target, lens, w, h, objs):
    cam.location = B(pos)
    cam.rotation_euler = (B(target) - B(pos)).to_track_quat('-Z', 'Y').to_euler()
    if isinstance(lens, tuple):
        cam.data.type, cam.data.ortho_scale = 'ORTHO', lens[1]
    else:
        cam.data.type, cam.data.lens = 'PERSP', lens
    cam.data.clip_start = 0.02
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)


def drop(objs):
    for o in objs:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)


L0 = {'az': 0, 'el': 0, 'mod': 0, 'mel': 0, 'lids': {}}
ALL_OPEN = {'g': True, 'c': True, 'd': True}
ROI_TURRET = (np.array((-2.2, 0.0, -2.4)), np.array((2.2, 4.5, 3.4)))
only = os.environ.get('VIEWS')
JOBS = []


def job(name, S, view, roi=None, cut=None, hide=()):
    if only and name not in only.split(','):
        return
    objs = build(S, roi, cut, hide)
    pos, target, lens, w, h = view
    shoot(name, pos, target, lens, w, h, objs)
    drop(objs)


TOP = lambda cx, cz, size, y=9.0: ((cx, y, cz + 0.0001), (cx, 2.0, cz), ('ortho', size), 760, 760)
OUT3 = [('gun_out_t', 0), ('cmd_out_t', 0), ('drv_out', 0)]

# 1. сверху: все высунуты, люки открыты, панорама и модуль на 0 / 90 / 180 / 270° (орудие 0°)
for m in (0, 90, 180, 235, 270):
    job('top_out_mod%03d' % m, {**L0, 'mod': m, 'mel': 10, 'lids': ALL_OPEN, 'crew': OUT3}, TOP(0.0, 0.4, 4.8), ROI_TURRET)
# 2. сверху: личное оружие, тело повёрнуто на -90 / 0 / +90°
for turn in (-90, 0, 90):
    job('top_rifle_turn%+04d' % turn, {**L0, 'lids': ALL_OPEN, 'crew': [('gun_out_r', turn), ('cmd_out_r', turn), ('drv_out', 0)]}, TOP(0.0, 0.4, 4.8), ROI_TURRET)
# 3. разрез по командиру (x = -0.588): остаётся правая половина (x меньше), смотрим с левого борта
for pose, lids, tag in (('cmd_out_t', {'c': True, 'g': True}, 'out'), ('cmd_in', {}, 'in')):
    for m in (0, 180):
        job('cut_cmd_%s_mod%03d' % (tag, m), {**L0, 'mod': m, 'mel': 10, 'lids': lids, 'crew': [(pose, 0)]}, ((6.0, 2.7, -0.7), (-0.59, 2.7, -0.7), ('ortho', 3.4), 760, 560),
            ROI_TURRET, cut=(0, -0.588, '<'))
# 4. разрез по наводчику (x = +0.594): остаётся часть с меньшими x (модуль за ним), смотрим с левого борта
for pose, lids, tag in (('gun_out_t', {'c': True, 'g': True}, 'out'), ('gun_in', {}, 'in')):
    for m in (0, 235):
        job('cut_gun_%s_mod%03d' % (tag, m), {**L0, 'mod': m, 'mel': 10, 'lids': lids, 'crew': [(pose, 0)]}, ((6.0, 2.7, -0.7), (0.59, 2.7, -0.7), ('ortho', 3.4), 760, 560),
            ROI_TURRET, cut=(0, 0.594, '<'))
# 5. разрез по водителю (x = -0.014), вид справа (-x → смотрим в +x)
for pose, lids, tag in (('drv_out', {'d': True}, 'out'), ('drv_in', {}, 'in')):
    for el in (-5, 16):
        job('cut_drv_%s_el%+03d' % (tag, el), {**L0, 'el': el, 'lids': lids, 'crew': [(pose, 0)]}, ((-6.0, 2.0, 2.8), (-0.014, 2.0, 2.8), ('ortho', 3.6), 760, 560),
            (np.array((-2, 0, -1)), np.array((2, 4, 7))), cut=(0, -0.014, '>'))
# 6. изнутри: срез палубы по y = 2.12, смотрим сверху вниз — закрытые люки, сидящие
for m in (0, 90, 180, 270):
    job('inside_mod%03d' % m, {**L0, 'mod': m, 'mel': 10, 'crew': [('gun_in', 0), ('cmd_in', 0), ('drv_in', 0)]}, TOP(0.0, 0.6, 4.4, 6.0), ROI_TURRET, cut=(1, 2.12, '<'), hide=('hullarm',))
# 7. у водителя при башне 0 / ±40°, орудие −5°: сверху, срез y 1.45
for az in (0, 40, -40):
    job('driver_az%+04d' % az, {**L0, 'az': az, 'el': -5, 'lids': {'d': True}, 'crew': [('drv_out', 0)]}, ((-0.0, 6.0, 2.8), (0.0, 1.5, 2.8), ('ortho', 3.2), 760, 560),
        (np.array((-2.2, 0, 0.0)), np.array((2.2, 4.5, 7.5))))
# 8. глазами высунувшегося командира (тело вперёд или вправо на предел): смотрит назад и в стороны, панорама и модуль на разных углах; широкий объектив, взгляд вниз на 24°
eye = CREW['cmd_out_t'].eyes
for turn, mod, look in ((0, 0, 180), (0, 150, -135), (0, 200, 150), (-90, 0, 180), (-90, 150, 120)):
    e = CREW['cmd_out_t'].point(eye, PROXY['commander'], turn)
    a = math.radians(look)
    d = np.array((math.sin(a), -0.45, math.cos(a)))
    job('eye_cmd_turn%+04d_look%+04d_mod%03d' % (turn, look, mod), {**L0, 'mod': mod, 'mel': 10, 'lids': ALL_OPEN, 'crew': []},
        (tuple(e), tuple(e + d), 20, 640, 400), ROI_TURRET)

# 9. крупно: наводчик высунут, пулемёт модуля в опасных положениях (угол модуля, возвышение, поза, поворот тела)
ZOOM = lambda cx, cz, size: ((cx, 9.0, cz + 0.0001), (cx, 2.0, cz), ('ortho', size), 640, 640)
for name, m, el, pose, turn in (('close_gun_barrel_head', 20, -10, 'gun_out_r', 0), ('close_gun_grips_head', 200, 0, 'gun_out_r', 0),
                                 ('close_gun_box_arms', 245, 0, 'gun_out_r', 0), ('close_gun_pkt_arm', 5, 0, 'gun_out_t', 0)):
    job(name + '_top', {**L0, 'mod': m, 'mel': el, 'lids': ALL_OPEN, 'crew': [(pose, turn)]}, ZOOM(0.35, -0.75, 1.9), ROI_TURRET, hide=('hullarm', 'turretarm'))
    job(name + '_side', {**L0, 'mod': m, 'mel': el, 'lids': ALL_OPEN, 'crew': [(pose, turn)]}, ((7.0, 3.0, -0.8), (0.4, 3.0, -0.8), ('ortho', 2.2), 640, 640), ROI_TURRET, hide=('hullarm', 'turretarm'))
# 10. командир повёрнут вправо на предел -90 (ноги у основания антенны) и на -75
for turn in (-90, -75):
    job('close_cmd_antenna_turn%+04d' % turn, {**L0, 'lids': ALL_OPEN, 'crew': [('cmd_out_t', turn)]}, ZOOM(-0.85, -0.5, 1.6), ROI_TURRET, hide=('hullarm', 'turretarm'))
# 11. водитель и башня на 130 / 135°: сверху у люка водителя
for az in (130, 135):
    job('close_driver_az%03d' % az, {**L0, 'az': az, 'el': -5, 'lids': {'d': True}, 'crew': [('drv_out', 0)]}, ZOOM(0.0, 2.2, 2.2), (np.array((-2.2, 0, 0.5)), np.array((2.2, 4.5, 7.5))))
print('готово')
