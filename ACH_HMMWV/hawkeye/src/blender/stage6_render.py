# Этап 6: рендеры модели, прочитанной обратно из ODOL: LOD, виды экипажа, тени, коллизии, точки, движение.
# blender -b --factory-startup -P stage6_render.py -- <s6> <s5> <PNG своих, этап 4> <PNG RHS> <axes.json> <выход> flat|lods|views
# Нужны s6/obj/<LOD>.obj, s6/dec/{model.cfg,memory.json}, s5/{data.json,dump.json,tex}. Положение частей — по model.cfg из ODOL.
import json, math, os, sys
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage0_scene as S
import stage2_kin as K
import stage5_crew as C5
import stage6_kin as K6

s6, s5, own_png, rhs_png, axes, out, part = sys.argv[sys.argv.index('--') + 1:][:7]
s6, s5, own_png, rhs_png, out = (os.path.abspath(p) for p in (s6, s5, own_png, rhs_png, out))
os.makedirs(out, exist_ok=True)
CFG, MEM = (os.path.join(s6, 'dec', n) for n in ('model.cfg', 'memory.json'))
objf = lambda lod: os.path.join(s6, 'obj', lod.replace(' ', '_') + '.obj')
model = lambda lod: K6.OdolModel(objf(lod), axes, CFG, MEM)
CREW = C5.Crew(os.path.join(s5, 'data.json'), os.path.join(s5, 'dump.json'), axes)
MEN = {'gunner': (.36, .52, .28), 'loader': (.28, .42, .66), 'driver': (.62, .45, .30), 'commander': (.58, .34, .50)}
SIT, STAND = {'gunner': 'sit', 'loader': 'sit', 'driver': 'live', 'commander': 'live'}, {'gunner': 'stand', 'loader': 'stand', 'driver': 'live', 'commander': 'live'}
Q = (1200, 800)
TRAVEL, FIRE = (0, 1, 0, 0), (0, 30, 0, 1)                    # азимут, возвышение, откат, ход


def flat():
    scene, cam = S.setup()
    wide = {'l': ((5.6, 3.6, -6.4), (0, 1.15, -.6), 46, Q), 'side': ((11, 1.6, -.7), (0, 1.35, -.7), 60, Q)}
    for lod in ('Shadow 10000', 'Geometry', 'Geometry PhysX', 'Fire Geometry', 'res 1'):
        m = model(lod)
        for tag, pose in (('travel', TRAVEL), ('fire', FIRE)):
            v = m.pose(*pose)
            obs = [S.mesh_obj(scene, n, v, f, (.60, .62, .60) if n == 'rhs' else K.color(n)) for n, f in m.groups.items()]
            for name, (pos, target, lens, size) in wide.items():
                S.shot(scene, cam, obs, os.path.join(out, '%s_%s_%s.png' % (lod.replace(' ', '_'), tag, name)), obs, pos, target, size, lens=lens)
            for o in obs:
                bpy.data.objects.remove(o)
    # движение: возвышения и откат крупно, сбоку
    m = model('res 1')
    for el, kick in ((-5, 0), (20, 0), (20, .2), (45, 0), (72, 0), (72, .2)):
        v = m.pose(0, el, kick, 1)
        near = {'otocvez', 'otochlaven', 'recoil', 'cyl_body', 'cyl_rod', 'ach_mount', 'platform', 'platform_legs'}
        obs = [S.mesh_obj(scene, n, v, f if n != 'rhs' else [q for q in f if v[q[2]][:, 2].max() < -.2], (.60, .62, .60) if n == 'rhs' else K.color(n)) for n, f in m.groups.items()]
        S.shot(scene, cam, obs, os.path.join(out, 'kin_%+d_%d.png' % (el, bool(kick))), obs, (4.6, 2.3, -3.1), (0, 1.75, -1.75), (900, 760), lens=50)
        for o in obs:
            bpy.data.objects.remove(o)
    # точки: res 3 и шарики
    mem = {k.lower(): [np.array([p[0], p[1] + 1.66, -p[2]]) for p in v] for k, v in json.load(open(MEM, encoding='utf-8')).items()}
    m = model('res 3')
    show = {'usti hlavne': 'otochlaven', 'konec hlavne': 'otochlaven', 'gunnerview': 'otocvez', 'ejector_pos': 'otochlaven', 'ejector_dir': 'otochlaven', 'pos_gunner': None, 'pos_loader': None,
            'pos driver': None, 'pos codriver': None}
    pose = (0, 15, 0, 1)
    W = m.E.world(*pose)
    v = m.pose(*pose)
    base = [S.mesh_obj(scene, n, v, f, (.60, .62, .60) if n in ('rhs', 'new') else tuple(.5 * c + .3 for c in K.color(n))) for n, f in m.groups.items()]
    for o in base:
        o.color = (*o.color[:3], 1)
    marks = {}
    for n, bone in show.items():
        p = mem[n][0]
        if bone:
            p = W[bone][:3, :3] @ p + W[bone][:3, 3]
        bpy.ops.mesh.primitive_ico_sphere_add(radius=.05, subdivisions=2, location=(p[0], -p[2], p[1]))
        o = bpy.context.object
        o.color = (1, .1, .1, 1)
        base.append(o)
        marks[n] = p
    labels = {}
    for name, (pos, target, lens, size) in {'left': ((6.4, 3.4, -5.6), (0, 1.1, -.9), 40, Q), 'top': ((0, 11, -1.0), (0, 0, -1.0), 50, Q)}.items():
        S.shot(scene, cam, base, os.path.join(out, 'points_%s.png' % name), base, pos, target, size, lens=lens)
        bpy.context.view_layer.update()
        labels[name] = {n: [c for c in world_to_camera_view(scene, cam, Vector((p[0], -p[2], p[1])))][:2] for n, p in marks.items()}
    json.dump(labels, open(os.path.join(out, 'points.json'), 'w'))


def people(P, cache, scene, states, deploy, az, skip=()):
    r = []
    for w, st in states.items():
        if w in skip:
            continue
        p = CREW.pose(w, st, deploy, az)[1]
        me = bpy.data.meshes.new(w)
        me.from_pydata([(q[0], -q[2], q[1]) for q in p.tolist()], [], [f[2] for f in CREW.faces])
        me.shade_smooth()
        me.materials.append(P.material(cache, color=tuple(c * .55 for c in MEN[w]), rough=.85))
        o = bpy.data.objects.new(w, me)
        scene.collection.objects.link(o)
        r.append(o)
    return r


def eye(who, state, deploy, az):
    """глаза манекена: середина головы и 9 см вперёд по курсу лица (для кабины — по носу)."""
    p = CREW.pose(who, state, deploy, az)[1]
    head = p[[i for i in range(len(p)) if CREW.group(i) == 'голова']]
    yaw = math.radians(CREW.place(who, deploy, az)[1]) if who in MEN and who not in C5.CAB else 0.0
    c = head.mean(0)
    c[1] = head[:, 1].max() - .13
    return c + .09 * np.array([math.sin(yaw), 0, math.cos(yaw)])


def painted(which):
    import paint_scene as P
    P.use(rhs_png, own_png, os.path.join(s5, 'tex'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, cache = bpy.context.scene, {}
    sun, cam = P.studio(scene, cache, 24 if which == 'lods' else 32)
    keep = set(bpy.data.objects)

    def scene_of(lod, pose, scheme='wdl', states=None, skip=()):
        for o in [o for o in bpy.data.objects if o not in keep]:
            bpy.data.objects.remove(o)
        data, kin = P.read(objf(lod)), model(lod)
        az, el, kick, dep = pose
        verts, posed = P.posed(kin, data, az, el, dep)
        P.build(posed, scheme, cache, verts)
        people(P, cache, scene, states or {}, dep, az, skip)
        return kin

    shot = lambda name, pos, target, lens, size, rot: P.aim(scene, sun, cam, pos, target, lens, size, rot, os.path.join(out, name + '.png'))
    if which == 'lods':
        for lod in ('res 0', 'res 1', 'res 2', 'res 3'):
            t = lod.replace(' ', '_')
            scene_of(lod, FIRE)
            shot(t + '_near', (5.2, 3.2, -7.0), (0, 1.35, -1.7), 55, Q, (46, 0, 130))
            shot(t + '_front', (-5.6, 2.9, 5.6), (0, 1.25, -.4), 50, Q, (46, 0, 300))
        scene_of('res 1', TRAVEL, 'des')
        shot('res_1_travel_des', (5.2, 3.6, -6.4), (0, 1.25, -.8), 52, Q, (46, 0, 120))
        scene_of('res 3', TRAVEL, 'des')
        shot('res_3_travel_des', (5.2, 3.6, -6.4), (0, 1.25, -.8), 52, Q, (46, 0, 120))
    else:
        look = lambda e, d: tuple(np.array(e) + np.array(d))
        V = (1200, 750)
        for tag, pose, states in (('travel', TRAVEL, SIT), ('fire', FIRE, STAND)):
            e = eye('driver', 'live', 0, 0)
            scene_of('View Pilot', pose, states=states, skip=('driver',))
            shot('driver_fwd_' + tag, e, look(e, (0, -.05, 1)), 22, V, (46, 0, 200))
            shot('driver_back_' + tag, e, look(e, (-.62, .02, -1)), 22, V, (46, 0, 120))
        e = eye('commander', 'live', 0, 0)
        shot('commander_back_fire', e, look(e, (.62, .02, -1)), 22, V, (46, 0, 220))
        az, el, _, dep = FIRE
        for who, d, tag in (('gunner', (-.05, -.12, 1), 'fwd'), ('gunner', (-.75, -.35, 1), 'gun'), ('loader', (.25, -.35, 1), 'gun'), ('loader', (-.55, -.25, 1), 'fwd')):
            e = eye(who, 'stand', dep, az)
            scene_of('View Gunner', FIRE, states=STAND, skip=(who,))
            shot('%s_%s' % (who, tag), e, look(e, d), 22, V, (46, 0, 150))
        e = eye('gunner', 'sit', 0, 0)
        scene_of('View Gunner', TRAVEL, states=SIT, skip=('gunner',))
        shot('gunner_seat', e, look(e, (-1, -.15, -.25)), 22, V, (46, 0, 150))
        # прицел: точка gunnerview крутится вокруг цапф по источнику camElev, а не по стволу
        mem = json.load(open(MEM, encoding='utf-8'))['gunnerview'][0]
        p0 = np.array([mem[0], mem[1] + 1.66, -mem[2]])
        for az, el, cam_el in ((0, 1, 0), (0, 30, 10), (30, 30, 5)):
            kin = scene_of('res 0', (az, el, 0, 1), states=STAND)
            T = kin.E.world(az, 0, 0, 1)['otocvez']
            piv = np.array([0, 1.90, -2.24])
            R = K.rot([1, 0, 0], -cam_el, piv)
            p = T[:3, :3] @ (R[:3, :3] @ p0 + R[:3, 3]) + T[:3, 3]
            d = T[:3, :3] @ R[:3, :3] @ np.array([0, 0, 1.0])
            shot('optic_%d_%d' % (az, cam_el), p, look(p, d), 45, V, (46, 0, 150))
    print('нет PNG (грани скрыты):', sorted(P.MISSING))


flat() if part == 'flat' else painted(part)
print('RENDERS DONE')
