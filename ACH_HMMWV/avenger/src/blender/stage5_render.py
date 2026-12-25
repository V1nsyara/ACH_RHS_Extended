# Этап 5: рендеры экипажа. Машина с текстурами этапа 4, манекены — плоским цветом. Задние грани прозрачны, как в игре.
# blender -b --factory-startup -P stage5_render.py -- <tmp> <avenger/models> <PNG своих текстур> <выход> [начала имён видов]
# В <tmp>: то же, что для stage4_render.py, и s5/men.obj (tools/crew_obj.js). Материалы и сборка — из stage4_render.py
# (выполняется его верхняя часть, до чтения моделей).
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'stage4_render.py'), encoding='utf-8').read().split('\nOLD_P = ')[0])

NEW_P = os.path.join(tmp, 's4', 'res1.obj')
NEW = read(NEW_P)
TUR = read(os.path.join(models, 'uv', 'turret.obj'))
MEN = read(os.path.join(tmp, 's5', 'men.obj'))
MAN_COLOR = {'gunner': (0.80, 0.30, 0.06), 'driver': (0.08, 0.25, 0.65), 'commander': (0.55, 0.08, 0.10)}
SIGHT = json.load(open(os.path.join(models, 'turret', 'axes.json'), encoding='utf-8'))['sights']['gunnerview']


def posed(el):
    def place(name, q, normal):
        bone = name.split('|')[0]
        q = np.array(q, float)
        if bone != 'otochlaven' and not bone.startswith('av_stg'):
            return q
        a = math.radians(el)
        cy, cz = (0.0, 0.0) if normal else EL
        y, z = q[:, 1] - cy, q[:, 2] - cz
        q[:, 1], q[:, 2] = cy + y * math.cos(a) + z * math.sin(a), cz + z * math.cos(a) - y * math.sin(a)
        return q
    return place


def cut(data, drop):
    """копия сцены без граней, чей центр попадает под drop(x, y, z)."""
    v, vt, vn, groups = data
    out_ = {}
    for name, faces in groups.items():
        kept = [(m, f) for m, f in faces if not drop(*v[[c[0] for c in f]].mean(0))]
        if kept:
            out_[name] = kept
    return v, vt, vn, out_




def build_men(names):
    """манекены без своих нормалей: гранями."""
    v, _, _, groups = MEN
    made = []
    for n in names:
        faces = groups['man|' + n]
        used = sorted({c[0] for _, f in faces for c in f})
        at = {i: k for k, i in enumerate(used)}
        me = bpy.data.meshes.new('man')
        me.from_pydata([(v[i][0], -v[i][2], v[i][1]) for i in used], [], [[at[c[0]] for c in f] for _, f in faces])
        me.materials.append(material(color=MAN_COLOR[n.split('_')[0]], rough=0.7))
        o = bpy.data.objects.new('man', me)
        bpy.context.scene.collection.objects.link(o)
        made.append(o)
    return made


def scene_setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    CACHE.clear()
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.62, 0.67, 0.75, 1)
    bg.inputs['Strength'].default_value = 1.0
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.data.angle = 3.0, math.radians(3)
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == 'OPTIX'
        scene.cycles.device = 'GPU'
    except Exception:
        pass
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 32
    scene.view_settings.view_transform = 'Standard'
    return scene, sun, cam


def shot(name, pos_, target, size=(900, 780), lens=50, ortho=None, sunrot=(46, 0, 40), crew=(), drop=None, el=0,
         hull=True, turret=True, lamps=False, scheme='wdl'):
    if TAGS and not any(name.startswith(t) for t in TAGS):
        return
    scene, sun, cam = scene_setup()
    keep = lambda d: cut(d, drop) if drop else d
    if hull:
        H = keep(NEW)
        build(H, list(H[3]), vehicle_materials(NEW_P, scheme))
    if turret:
        T_ = keep(TUR)
        build(T_, list(T_[3]), turret_materials(scheme), posed(el) if el else None)
    build_men(crew)
    if lamps:
        for p_, power in (((0.15, 2.45, -1.10), 5.0), ((-0.30, 2.30, -1.75), 4.0), ((0.35, 1.90, -1.30), 3.0), ((0.20, 1.60, 0.50), 4.0)):
            lamp = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT'))
            lamp.data.energy, lamp.data.shadow_soft_size = power, 0.08
            lamp.location = (p_[0], -p_[2], p_[1])
            scene.collection.objects.link(lamp)
    sun.rotation_euler = tuple(math.radians(x) for x in sunrot)
    a, b = Vector((pos_[0], -pos_[2], pos_[1])), Vector((target[0], -target[2], target[1]))
    cam.location = a
    cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_start = 0.02
    if ortho:
        cam.data.type, cam.data.ortho_scale = 'ORTHO', ortho
    else:
        cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('вид', name, flush=True)


G = ('gunner',)
# виды кабины — в пустынной окраске: лесной салон так тёмен, что пульт и ручки на нём не читаются
IN = dict(scheme='des', lamps=True)
# ---------- наводчик: разрезы кабины ----------
shot('g_side', (8, 2.0, -1.35), (0, 2.0, -1.35), ortho=2.25, crew=G, drop=lambda x, y, z: x > 0.30, hull=False, sunrot=(50, 0, 75), **IN)
shot('g_front', (0, 2.0, 6), (0, 2.0, -1.5), ortho=1.75, crew=G, drop=lambda x, y, z: z > -1.03 or y > 2.90, hull=False, sunrot=(50, 0, 15), **IN)
shot('g_top', (0, 8, -1.35), (0, 1.5, -1.35001), ortho=2.0, crew=G, drop=lambda x, y, z: y > 2.34 or abs(x) > 0.66, hull=False, sunrot=(30, 0, 30), **IN)
shot('g_out', (1.9, 3.7, 0.9), (0.0, 2.25, -1.3), lens=55, crew=G, hull=False)
shot('g_cut34', (2.6, 3.1, 0.3), (0.0, 1.95, -1.35), lens=55, crew=G, hull=False,
     drop=lambda x, y, z: x > 0.53 or (y > 2.20 and x > 0.30), sunrot=(46, 0, 60), **IN)
shot('g_kia', (8, 2.0, -1.35), (0, 2.0, -1.35), ortho=2.25, crew=('gunner_kia',), drop=lambda x, y, z: x > 0.30, hull=False,
     sunrot=(50, 0, 75), **IN)
# ---------- салон: из глаз наводчика и без манекена ----------
EYE = (-0.02, 2.49, -1.45)
shot('i_fwd', EYE, (0.0, 2.30, -0.45), lens=15, size=(900, 700), **IN)
shot('i_left', EYE, (0.22, 1.90, -0.95), lens=16, size=(900, 700), **IN)
shot('i_right', EYE, (-0.40, 1.70, -1.15), lens=16, size=(900, 700), **IN)
open_top = lambda x, y, z: (y > 2.52 and abs(x) < 0.60 and z > -2.10) or x > 0.56
shot('i_seat', (1.35, 3.25, -0.55), (-0.05, 1.75, -1.45), lens=55, drop=open_top, hull=False, size=(900, 700), **IN)
shot('i_console', (0.55, 3.05, -2.05), (0.0, 1.80, -1.05), lens=32,
     drop=lambda x, y, z: y > 2.60 and z < -1.35, hull=False, size=(900, 700), **IN)
shot('i_plan', (0, 7, -1.35), (0, 1.5, -1.35001), ortho=1.75, drop=lambda x, y, z: y > 2.34 or abs(x) > 0.66, hull=False,
     size=(900, 700), sunrot=(30, 0, 30), **IN)
# ---------- экипаж в машине ----------
ALL3 = ('driver', 'commander', 'gunner')
shot('c_vehicle', (5.2, 4.2, 4.6), (0, 1.6, -0.5), lens=62, crew=ALL3, size=(1200, 800))
shot('c_commander', (-8, 1.55, -0.55), (0, 1.55, -0.55), ortho=3.1, crew=('commander', 'gunner'),
     drop=lambda x, y, z: x < -0.95, sunrot=(50, 0, -75), size=(1200, 800))
shot('c_driver', (8, 1.55, -0.55), (0, 1.55, -0.55), ortho=3.1, crew=('driver', 'gunner'),
     drop=lambda x, y, z: x > 0.95, sunrot=(50, 0, 75), size=(1200, 800))
shot('c_plan', (0, 9, -0.55), (0, 1.0, -0.55001), ortho=3.6, crew=ALL3, drop=lambda x, y, z: y > 1.72, sunrot=(30, 0, 30), size=(1200, 800))
shot('c_cab', (0.15, 1.72, 1.05), (-0.45, 1.25, -0.15), lens=17, crew=('commander', 'driver'), lamps=True, size=(1200, 800))
shot('c_front', (0.0, 1.75, 4.6), (0.0, 1.45, 0.0), lens=65, crew=('commander', 'driver'), size=(1200, 800), sunrot=(45, 0, 10))
# ---------- камера прицела (точка gunnerview из axes.json, кость орудия): поле 73° по горизонтали, в игре будет уже ----------
for el in (-10, 0, 35, 70):
    a = math.radians(el)
    y, z = SIGHT[1] - EL[0], SIGHT[2] - EL[1]
    pos_ = (SIGHT[0], EL[0] + y * math.cos(a) + z * math.sin(a), EL[1] + z * math.cos(a) - y * math.sin(a))
    shot('s_%d' % el, pos_, (pos_[0], pos_[1] + math.sin(a), pos_[2] + math.cos(a)), lens=24, el=el, crew=G, size=(900, 600))
print('RENDERS DONE')
