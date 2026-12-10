# Этап 3: треугольники по группам деталей для обоих наборов вооружения.
# blender -b --factory-startup -P stage3_count.py -- <turret.obj> <выход.json> [heavy]
import collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig

args = sys.argv[sys.argv.index('--') + 1:]
P = rig.read_obj(args[0])

# порядок важен: имя идёт в первую подошедшую группу
GROUPS = [
    ('крепёж (болты и шайбы)', lambda b, n: n.startswith(('bolt_',))),
    ('труб Stinger содержимое', lambda b, n: b.startswith('ad_stg')),
    ('ракеты НАР', lambda b, n: b.startswith('ad_rkt')),
    ('антенны', lambda b, n: b.startswith('aerial') or n.startswith(('antenna', 'wire_antenna'))),
    ('люки: крышки, петли, ручки, изнанка', lambda b, n: b.startswith('hatch') or n.startswith(('coaming', 'pivot_hinge', 'hatch_stop', 'handle_foot_lid'))),
    ('перископы и окуляры', lambda b, n: 'peri' in n or 'eyepiece' in n),
    ('дымовые мортирки', lambda b, n: 'smoke' in n),
    ('передние крышки, ручки, подкосы', lambda b, n: n.startswith(('slope', 'handle_slope', 'rail_slope', 'rail_foot', 'strut_plate', 'strut_gas', 'strut_flat', 'strut_pin', 'strut_clevis', 'tube_slope'))),
    ('боковые панели', lambda b, n: n.startswith('side_') and n.split('_')[1] in ('sheet', 'frame')),
    ('пусковая Stinger правая', lambda b, n: n.startswith(('side_pod', 'side_rail', 'side_clip', 'side_collar', 'side_plug', 'side_access', 'side_band', 'side_arm', 'side_saddle', 'pivot_disc'))),
    ('пусковая Stinger верхняя', lambda b, n: n.startswith('st_')),
    ('блок НАР', lambda b, n: n.startswith('hy_') or n.startswith('wire_hydra')),
    ('орудие и люлька', lambda b, n: b in ('ad_barrels',) or n.startswith(('breech', 'receiver', 'motor', 'drive', 'feed', 'chute', 'cradle', 'pivot_trunnion', 'pivot_rod_pin', 'wire_hose'))),
    ('передняя рамка и тяги', lambda b, n: b in ('ad_link', 'ad_rod')),
    ('блок оптики', lambda b, n: 'optic' in n),
    ('мачта и кормовая стенка', lambda b, n: n.startswith(('mast', 'wire_mast', 'rail_mast', 'rear_', 'tube_rear', 'handle_rear'))),
    ('салон', lambda b, n: n.startswith(('floor_', 'lip_', 'wall_', 'strut_', 'seat', 'handle_seat', 'panel', 'glass_screen', 'screen', 'button', 'knob', 'handle_g', 'handle_c', 'handle_arm', 'handle_cap', 'handle_trigger',
                                         'box_wall', 'switch', 'radio', 'intercom', 'wire_', 'extinguisher', 'ammo', 'handle_ammo', 'handle_foot_ammo', 'junction', 'dome', 'glass_dome', 'hatch_padding', 'glass_eye'))),
    ('половины, погон, пол, поддон', lambda b, n: n.startswith(('half_', 'ring', 'turret_floor', 'pan', 'cover_front', 'pivot_drum', 'drum', 'pivot_housing'))),
    ('нос: упор, рым, ящик, крыша', lambda b, n: True),
]


def tris(f):
    return sum(len(x) - 2 for x in f)


def group(name):
    b, n = name.split('|', 1)
    for g, test in GROUPS:
        if test(b, n):
            return g


out = {}
for variant in ('stinger', 'hydra'):
    c = collections.Counter()
    for name, (v, f) in P.items():
        if rig.in_variant(name, variant):
            c[group(name)] += tris(f)
    out[variant] = {g: c[g] for g, _ in GROUPS if c[g]}
    out[variant]['всего'] = sum(c.values())
out['общие_и_оба_набора'] = sum(tris(f) for _, f in P.values())
out['тел'] = len(P)
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open(args[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if len(args) > 2:
    c = collections.defaultdict(lambda: [0, 0])
    for name, (v, f) in P.items():
        k = re.sub(r'(_-?\d+)+$', '', name.split('|', 1)[1])
        c[k][0] += tris(f)
        c[k][1] += 1
    for k, (t, n) in sorted(c.items(), key=lambda x: -x[1][0])[:60]:
        print('%6d %3d %s' % (t, n, k))
