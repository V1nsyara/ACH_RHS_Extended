# Этап 4: текстуры общего атласа Avenger, лес и пустыня. Цвета краски и салона — медианы краски RHS M1097A2
# (rhs_paint.py), рисунок лесных пятен свой в объёме, затенение, грязь и потёртости — по картам, запечённым со своей
# геометрии (blender/textures/bake.py). Из текстур RHS и из образца ничего не копируется.
# python textures.py <карты> <avenger/models> <paint.json> <раб. папка> <data> [--paa] [--hull=<hull_faces.json>]
import json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender', 'textures'))
import classes as CL
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', '_kit', 'py'))
from paint import LUM, nato_camo, noise3, smooth, stencil as put_stencil

maps, models, paint_json, work, data = [a for a in sys.argv[1:] if not a.startswith('--')][:5]
MAKE_PAA = '--paa' in sys.argv
HULL_FACES = next((a[len('--hull='):] for a in sys.argv if a.startswith('--hull=')), None)
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(work, exist_ok=True)
os.makedirs(data, exist_ok=True)
NAME = 'ach_hmmwv_av'
SCHEMES = {'wdl': 'w', 'des': 'd'}
DIRT = {'des': (112, 94, 68), 'wdl': (68, 60, 45)}
PAINT = json.load(open(paint_json))
BLACK_SHARE, BROWN_SHARE = 0.42, 0.18                        # лесной камуфляж: остальное зелёное; у RHS чёрного ~50%
# кабина наводчика (turret.py): полуширина изнутри, скос остекления (z, y)
CAB_X, CAB_BACK = 0.570 - 0.022, -2.068
CAB_TOP = [(-2.090, 2.737), (-1.700, 2.737), (-1.560, 2.728), (-1.460, 2.705), (-0.575, 2.190), (-0.452, 2.040), (-0.280, 2.040)]
NOSE = [(0.000, -0.300), (0.090, -0.302), (0.170, -0.310), (0.250, -0.324), (0.320, -0.340), (0.390, -0.359),
        (0.450, -0.381), (0.500, -0.403), (0.540, -0.426), (0.570, -0.450)]
TUBE_R, TUBE_DX, TUBE_DY = 0.068, 0.100, 0.125
POD_C, POD_Z = (0.885, 2.535), (-2.370, -0.640)


# ---------- карты ----------
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
names = json.load(open(os.path.join(maps, 'names.json')))
POS = np.load(os.path.join(maps, 'pos.npy'))
SIZE = POS.shape[0]
NRM = np.load(os.path.join(maps, 'nrm.npy')).astype(np.float32)
OID = np.load(os.path.join(maps, 'oid.npy')).astype(np.int64)
up_ = lambda a: np.asarray(Image.fromarray(a.astype(np.float32), mode='F').resize((SIZE, SIZE), Image.BILINEAR), np.float32)
EDGE = up_(np.load(os.path.join(maps, 'edge.npy'))[..., 0])
AO = np.clip(up_(np.load(os.path.join(maps, 'ao.npy'))[..., 0]), 0, 1)
TAN = np.load(os.path.join(maps, 'tan.npy')).astype(np.float32)
USED = np.linalg.norm(NRM, axis=2) > 0.5
# на полях островов номера соседей усредняются и дают чужой номер: берём номер ближайшего верного текселя
unique = np.array([n not in A['copy'] for n in names])
good = USED & (OID >= 0) & (OID < len(names))
good &= unique[np.clip(OID, 0, len(names) - 1)]
fixed = np.where(good, OID, -1)
for _ in range(24):
    todo = USED & (fixed < 0)
    if not todo.any():
        break
    for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
        near = np.roll(fixed, step, axis)
        take = todo & (near >= 0) & (fixed < 0)
        fixed[take] = near[take]
print('текселей с исправленным номером тела %.2f%%, без номера %d' % ((USED & ~good).sum() / USED.sum() * 100, (USED & (fixed < 0)).sum()))
USED &= fixed >= 0
iy, ix = np.nonzero(USED)
bp, bn = POS[USED], NRM[USED]
p = np.stack([bp[:, 0], bp[:, 2], -bp[:, 1]], 1).astype(np.float64)          # замеры: X влево, Y вверх, Z вперёд
n = np.stack([bn[:, 0], bn[:, 2], -bn[:, 1]], 1)
n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
ao, edge, oid = AO[USED], EDGE[USED], fixed[USED]
N = len(p)
print('текселей занято %.0f%%' % (USED.mean() * 100))

body_of = [x.split('|')[1] for x in names]
bone_of = [x.split('|')[0] for x in names]


def named(rx):
    return np.array([bool(re.fullmatch(rx, b)) for b in body_of])[oid]


def of_bone(*bones):
    return np.array([b in bones for b in bone_of])[oid]


kind = np.array([CL.ORDER.index(CL.of(x)) for x in names])[oid]
KIND = lambda k: CL.ORDER.index(k)
is_ = lambda *k: np.isin(kind, [KIND(x) for x in k])


# ---------- внутренние стороны: кабина наводчика и кабина машины ----------
def inside_gunner(q):
    """точки внутри кабины наводчика."""
    ax = np.abs(q[:, 0])
    nose = np.interp(ax, [x for x, _ in NOSE], [z for _, z in NOSE])
    top = np.interp(q[:, 2], [z for z, _ in CAB_TOP], [y for _, y in CAB_TOP])
    return (ax < CAB_X) & (q[:, 1] > 1.338) & (q[:, 1] < top - 0.004) & (q[:, 2] > CAB_BACK) & (q[:, 2] < nose - 0.012)


def inside_driver(q):
    """под своей крышей кабины машины, впереди задней стенки."""
    return (np.abs(q[:, 0]) < 1.089) & (q[:, 1] > 0.90) & (q[:, 1] < 1.842) & (q[:, 2] > -0.1395) & (q[:, 2] < 0.786)


probe = p + n * 0.006
salon_t = of_bone('otocvez') & (kind == KIND('paint')) & inside_gunner(probe)
salon_h = of_bone('hull') & inside_driver(probe)
kind[salon_t] = KIND('salon')
kind[salon_h] = KIND('hullin')
print('изнанка: кабина наводчика %d текселей, кабина машины %d' % (salon_t.sum(), salon_h.sum()))


# ---------- каналы труб и тубусы оптики ----------
def bore(rx, cx, cy, radius, zlo, zhi):
    m = named(rx)
    d = p[:, :2] - np.array((cx, cy))
    r = np.linalg.norm(d, axis=1)
    toward = -(n[:, :2] * d).sum(1) / np.maximum(r, 1e-6)
    wall = (r < radius + 0.0015) & (toward > 0.6) & (p[:, 2] > zlo) & (p[:, 2] < zhi)
    bottom = (r < radius - 0.0015) & (np.abs(n[:, 2]) > 0.85) & (p[:, 2] > zlo + 0.02) & (p[:, 2] < zhi - 0.02)
    return m & (wall | bottom)


inside_tube = np.zeros(N, bool)
for s, tag in ((1, 'l'), (-1, 'r')):
    for dx in (-TUBE_DX, TUBE_DX):
        for dy in (-TUBE_DY, TUBE_DY):
            inside_tube |= bore(r'(pod_%s|liner_%s_\d)' % (tag, tag), s * (POD_C[0] + dx), POD_C[1] + dy, TUBE_R + 0.001,
                                POD_Z[0] - 0.001, POD_Z[1] - 0.004)
inside_tube |= bore(r'optic_flir', 0.737, 2.004, 0.090, -1.545, -1.464)
inside_tube |= bore(r'optic_lrf', 0.975, 2.095, 0.060, -1.545, -1.413)
kind[inside_tube] = KIND('bore')
print('текселей в каналах труб', int(inside_tube.sum()))

painted = (kind == KIND('paint'))
salonish = is_('salon', 'hullin')
glassy = is_(*CL.GLASS)
coated = painted | salonish                                   # то, что зависит от окраски машины


# ---------- шум ----------
roofness = np.clip((n[:, 1] - 0.15) / 0.75, 0, 1).astype(np.float32)
sideness = np.clip(1 - np.abs(n[:, 1]) * 1.6, 0, 1).astype(np.float32)
fine = noise3(p, 0.012, 1) * 0.55 + noise3(p, 0.035, 2) * 0.45
mid = noise3(p, 0.09, 3) * 0.6 + noise3(p, 0.03, 4) * 0.4
big = noise3(p, 0.5, 5) * 0.65 + noise3(p, 0.17, 6) * 0.35
streak = noise3(p * np.array([1.0, 0.08, 1.0]), 0.022, 7) * 0.7 + noise3(p * np.array([1.0, 0.12, 1.0]), 0.07, 8) * 0.3

shade = 1 - 0.55 * (1 - ao) ** 1.15
shade *= 1 - 0.45 * smooth(0.30, 0.05, ao)
shade = np.where(glassy, 1 - 0.25 * (1 - ao), shade).astype(np.float32)
wear_mask = smooth(0.016, 0.085, edge) * smooth(0.34, 0.66, mid * 0.5 + fine * 0.5) * smooth(0.35, 0.75, ao)
chips = smooth(0.045, 0.13, edge) * smooth(0.63, 0.76, fine) * smooth(0.5, 0.8, ao)
rim = smooth(0.008, 0.065, edge) * smooth(0.3, 0.7, ao)
# пятна износа и брызг берутся в повёрнутых и искривлённых координатах: иначе решётка шума читается квадратами
TURN = np.linalg.qr(np.random.default_rng(5).standard_normal((3, 3)))[0]
pw = p @ TURN + np.stack([noise3(p, 0.028, 200 + k) - 0.5 for k in range(3)], 1) * 0.045
scuff = smooth(0.73, 0.86, noise3(pw, 0.021, 9) * 0.6 + noise3(pw, 0.007, 10) * 0.4) * smooth(0.50, 0.82, big) * smooth(0.6, 0.9, ao)


def thickness():
    """толщина каждого тела, м: 4 x объём / площадь — у прутков и крепежа износ слабее."""
    v, cur, acc = [], '', {}
    for line in open(os.path.join(models, 'uv', 'turret.obj'), encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            cur = line[2:].strip()
            acc[cur] = []
        elif line.startswith('f '):
            i = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            acc[cur].extend((i[0], i[k], i[k + 1]) for k in range(1, len(i) - 1))
    V = np.array(v)
    out = {}
    for name, tris in acc.items():
        t = V[np.array(tris)]
        t = t - t.reshape(-1, 3).mean(0)
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum() / 2
        volume = abs(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6)
        out[name] = 4 * volume / max(area, 1e-9)
    return np.array([out.get(x, 1.0) for x in names], np.float32)


solid = (0.22 + 0.78 * smooth(0.008, 0.034, thickness()))[oid]
wear_mask *= solid
chips *= solid
rim *= solid


# ---------- трафареты ----------
ink = np.zeros(N, np.float32)
STENCILS = []


def stencil(rx, centre, normal, up, width, height, lines):
    """надпись на грани тела rx: центр, куда смотрит грань, где верх."""
    got = put_stencil(ink, p, n, np.nonzero(named(rx))[0], centre, normal, up, width, height, lines)
    STENCILS.append({'body': rx, 'text': ' / '.join(t for t, _, _ in lines), 'texels': got})


for s in (1, -1):
    pod = r'(pod_(l|r)|pod_lid_%s_\d)' % ('l' if s > 0 else 'r')
    stencil(pod, (s * 1.138, 2.535, -2.060), (s, 0, 0), (0, 1, 0), 0.34, 0.13, [('DANGER', 0.024, 0.036), ('BACKBLAST AREA', -0.028, 0.022)])
    stencil(pod, (s * 1.138, 2.535, -1.500), (s, 0, 0), (0, 1, 0), 0.34, 0.13, [('STINGER', 0.022, 0.040), ('FIM-92   4 RDS', -0.032, 0.019)])
    stencil(r'pod_(l|r)', (s * 0.885, 2.770, -1.500), (0, 1, 0), (0, 0, 1), 0.24, 0.06, [('NO STEP', 0.0, 0.028)])
stencil('ammo_box', (-0.765, 1.545, -0.960), (-1, 0, 0), (0, 1, 0), 0.34, 0.12, [('CAL .50', 0.020, 0.046), ('LINKED  API-T', -0.033, 0.022)])
stencil(r'(low_lid_r|rear_low)', (-0.250, 1.750, -2.618), (0, 0, -1), (0, 1, 0), 0.30, 0.10, [('DANGER', 0.020, 0.030), ('28 VOLTS DC', -0.026, 0.019)])
stencil(r'optic_side', (1.127, 2.065, -1.760), (1, 0, 0), (0, 1, 0), 0.22, 0.10, [('CAUTION', 0.018, 0.026), ('LASER APERTURE', -0.024, 0.016)])
stencil(r'access_right', (-0.577, 1.970, -0.820), (-1, 0, 0), (0, 1, 0), 0.24, 0.07, [('HYD  SERVICE', 0.0, 0.024)])
stencil('roof', (0.330, 2.735, -1.890), (0, 1, 0), (0, 0, 1), 0.22, 0.06, [('NO STEP', 0.0, 0.028)])
for s in STENCILS:
    if s['texels'] < 10:
        print('ПРЕДУПРЕЖДЕНИЕ: надпись не легла', s)
print('трафаретов', len(STENCILS), 'текселей', int((ink > 0.5).sum()))


def to_image(values, fill, where=None):
    shape = (SIZE, SIZE) + np.shape(values)[1:]
    img = np.empty(shape, np.float32)
    img[...] = fill
    if where is None:
        img[iy, ix] = values
    else:
        img[iy[where], ix[where]] = values[where]
    return img


def save(name, arr, mode=None):
    path = os.path.join(work, name + '.png')
    Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8), mode).save(path)
    return path


def paa(name, path):
    if MAKE_PAA:
        out = os.path.join(data, name + '.paa')
        subprocess.run([TOOL, path, out], check=True, capture_output=True)
        print(name, os.path.getsize(out) // 1024, 'КБ')


# ---------- то, что от окраски не зависит ----------
FIXED = {'black': (27, 27, 26), 'gun': (40, 41, 40), 'steel': (92, 90, 84), 'missile': (38, 41, 30), 'seeker': (17, 22, 29),
         'glass': (11, 17, 21), 'thermal': (31, 28, 19), 'bore': (19, 19, 17)}
common_base = np.zeros((N, 3), np.float32)
for k, c in FIXED.items():
    common_base[kind == KIND(k)] = c
common = common_base * (1 + (big - 0.5) * 0.11 + (mid - 0.5) * 0.09 + (fine - 0.5) * 0.09)[:, None].astype(np.float32)
common[glassy] = common_base[glassy] * (0.94 + 0.12 * mid[glassy])[:, None]

floor = (named(r'floor') & (n[:, 1] > 0.8) & salonish)
walked = floor * smooth(0.42, 0.76, noise3(p, 0.11, 12) * 0.55 + noise3(p, 0.025, 13) * 0.3 + noise3(p, 0.008, 14) * 0.15)
c_dirt_col = np.array((70, 62, 48), np.float32) * (0.8 + 0.4 * fine)[:, None]
c_dirt = smooth(0.90, 0.38, ao) * (0.25 + 0.7 * smooth(0.3, 0.75, mid)) * 0.45 + roofness * smooth(0.52, 0.85, big) * 0.12
c_dirt *= np.where(glassy, 0.22, 1.0) * np.where(is_('gun', 'black', 'seeker', 'bore', 'missile'), 0.45, 1.0)
c_dirt = np.clip(c_dirt, 0, 0.60).astype(np.float32)
bare_ = np.where(is_('gun')[:, None], np.array([98, 96, 90], np.float32), np.minimum(common_base * 1.5 + 22, 210))
c_mask = np.select([is_('gun'), is_('steel'), is_('black'), is_('missile')], [0.55, 0.45, 0.20, 0.20], 0.0)
c_chip = np.select([is_('gun'), is_('steel'), is_('black'), is_('missile')], [0.55, 0.45, 0.12, 0.25], 0.0)
c_rim = np.select([is_('gun'), is_('steel'), is_('black'), is_('missile')], [0.35, 0.35, 0.14, 0.14], 0.0)
c_wear = np.clip(np.maximum.reduce([wear_mask * c_mask, chips * c_chip, rim * c_rim]), 0, 0.85).astype(np.float32)
common = common * shade[:, None]
common += (c_dirt_col - common) * c_dirt[:, None]
common += (bare_ - common) * c_wear[:, None]
is_common = ~coated
save('common', np.dstack([to_image(common.astype(np.float32), 0.0, is_common), to_image(is_common * 255.0, 0.0)]), 'RGBA')


# ---------- свой рисунок лесных пятен ----------
exterior = painted.copy()
CAMO = nato_camo(p, exterior, BLACK_SHARE, BROWN_SHARE)
print('доли пятен', {k: '%.0f%%' % (v[exterior].mean() * 100) for k, v in CAMO.items()})

# ---------- краска и салон по окраскам ----------
primer = np.array([52, 47, 40], np.float32)
report = {}
open_paint = painted & (ao > 0.82)
open_salon = salonish & (ao > 0.80)
dry_salon = smooth(1.60, 0.95, p[:, 1]) * salonish
for scheme, key in SCHEMES.items():
    S_ = PAINT[key]
    roof, side = np.array(S_['roof'], np.float32), np.array(S_['side'], np.float32)
    target = (roof + side) / 2
    lift = (roof / np.maximum(target, 1) - 1)[None] * roofness[:, None] + (side / np.maximum(target, 1) - 1)[None] * (1 - roofness)[:, None]
    if scheme == 'wdl':
        base_ = sum(np.array(S_['classes'][k], np.float32)[None] * w[:, None] for k, w in CAMO.items()).astype(np.float32)
        base_ *= (1 + lift * 0.5).astype(np.float32)
        variation = (big - 0.5) * 0.14 + (mid - 0.5) * 0.09 + (noise3(p, 0.006, 21) - 0.5) * 0.10
    else:
        base_ = (target[None] * (1 + lift)).astype(np.float32)
        variation = (big - 0.5) * 0.17 + (mid - 0.5) * 0.11 + (noise3(p, 0.006, 21) - 0.5) * 0.11
    salon = np.array(S_['salon'], np.float32)
    colour = base_ * (1 + variation)[:, None]
    colour[salonish] = salon[None] * (1 + variation[salonish] * 0.8)[:, None]
    colour = colour.astype(np.float32)

    dirt_col = np.array(DIRT[scheme], np.float32) * (0.8 + 0.4 * fine)[:, None]
    crevice = smooth(0.90, 0.38, ao) * (0.30 + 0.7 * smooth(0.3, 0.75, mid)) * (0.62 if scheme == 'des' else 0.55)
    dust = roofness * smooth(0.40, 0.82, big * 0.6 + mid * 0.4) * (0.24 if scheme == 'des' else 0.16)
    runs = sideness * smooth(0.52, 0.80, streak) * 0.24 * smooth(1.3, 2.0, p[:, 1])
    grime = smooth(0.985, 0.62, ao) * (0.35 + 0.65 * smooth(0.25, 0.75, noise3(p, 0.045, 22))) * 0.26
    splat = smooth(0.70, 0.83, noise3(pw, 0.017, 23) * 0.65 + noise3(pw, 0.006, 24) * 0.35) * smooth(0.42, 0.80, big) * 0.36
    dirt_a = np.where(salonish, smooth(0.90, 0.38, ao) * (0.25 + 0.7 * smooth(0.3, 0.75, mid)) * 0.50
                      + dry_salon * smooth(0.30, 0.75, mid) * 0.26 + floor * 0.30, crevice + dust + runs + grime + splat)
    dirt_a = np.clip(dirt_a, 0, 0.75).astype(np.float32)
    # тёмные брызги на пустынной краске, как у RHS
    speck_dark = smooth(0.81, 0.88, noise3(pw, 0.009, 27)) * smooth(0.48, 0.80, noise3(p, 0.19, 28)) * smooth(2.05, 1.25, p[:, 1])
    speck_k = 0.45 if scheme == 'des' else 0.0

    worn = np.minimum(np.array(S_['p88'], np.float32) * 1.10 + (16 if scheme == 'des' else 24), 215).astype(np.float32)
    # следы ног на крыше: на лесной краске светлая сталь читается пятнами, там они темнее и слабее
    steel = np.array((104, 100, 91) if scheme == 'des' else (74, 72, 62), np.float32)
    boots_k, scuff_k = (0.28, 0.35) if scheme == 'des' else (0.16, 0.22)
    boots = (roofness > 0.8) * smooth(0.62, 0.82, noise3(pw, 0.07, 25) * 0.6 + noise3(pw, 0.018, 26) * 0.4) * smooth(0.75, 0.95, ao)
    wear_col = np.where((chips > 0.35)[:, None], primer, np.where((boots > 0.4)[:, None], steel, worn)).astype(np.float32)
    wear_col = np.where((walked > 0.2)[:, None], np.array([104, 102, 93], np.float32), wear_col).astype(np.float32)
    wear_a = np.clip(np.maximum.reduce([wear_mask * 0.55, chips * 0.80, rim * 0.22, scuff * scuff_k, boots * boots_k, walked * 0.34]), 0, 0.85)
    wear_a = wear_a.astype(np.float32)

    def compose(colour_):
        c = colour_ * shade[:, None]
        c += (dirt_col - c) * dirt_a[:, None]
        c += (np.array((24, 20, 16), np.float32) - c) * (speck_dark * speck_k * ~salonish)[:, None].astype(np.float32)
        c += (wear_col - c) * wear_a[:, None]
        return c

    # подгонка по медиане RHS: пустыня — вся открытая краска, лес — каждое пятно отдельно, салон — свой
    groups_ = [(open_salon, salonish, salon)]
    if scheme == 'wdl':
        for k, w in CAMO.items():
            groups_.append((open_paint & (w > 0.95), painted & (w > 0.5), np.array(S_['classes'][k], np.float32)))
    else:
        groups_.append((open_paint, painted, target))
    for _ in range(4):
        got_ = compose(colour)
        for measure, apply_, want in groups_:
            gain = want / np.maximum(np.median(got_[measure], 0), 1)
            colour[apply_] *= gain.astype(np.float32)
    final = compose(colour)
    got = np.median(final[open_paint], 0)
    report[scheme] = {'rhs_roof': roof.round().tolist(), 'rhs_side': side.round().tolist(), 'target': target.round().tolist(),
                      'got': got.round().tolist(), 'std': round(float((final[open_paint] @ LUM).std()), 1), 'rhs_std': round(S_['std'], 1),
                      'roof_got': np.median(final[open_paint & (roofness > 0.9)], 0).round().tolist(),
                      'side_got': np.median(final[open_paint & (sideness > 0.9)], 0).round().tolist(),
                      'salon': {'target': salon.round().tolist(), 'got': np.median(final[open_salon], 0).round().tolist()}}
    if scheme == 'wdl':
        report[scheme]['classes'] = {k: {'target': np.round(S_['classes'][k]).tolist(),
                                         'got': np.median(final[open_paint & (CAMO[k] > 0.95)], 0).round().tolist()} for k in CAMO}
    ink_c = (ink * (1 - 0.85 * wear_a) * coated).astype(np.float32)
    final += (np.array((17, 18, 15), np.float32) - final) * (ink_c * 0.86)[:, None]
    fill = np.clip(target, 0, 255)
    save('base_' + scheme, to_image(colour, fill, coated))
    save('dirt_' + scheme, np.dstack([to_image(dirt_col.astype(np.float32), DIRT[scheme], coated), to_image(dirt_a * 255, 0, coated)]), 'RGBA')
    save('wear_' + scheme, np.dstack([to_image(wear_col, worn, coated), to_image(wear_a * 255, 0, coated)]), 'RGBA')
    speck_a = (speck_dark * speck_k * painted).astype(np.float32)
    save('speck_' + scheme, np.dstack([to_image(np.tile(np.array((24, 20, 16), np.float32), (N, 1)), (24, 20, 16)),
                                       to_image(speck_a * 255, 0, coated)]), 'RGBA')
    out = to_image(final.astype(np.float32), fill, coated)
    out[iy[is_common], ix[is_common]] = common[is_common]
    name = '%s_%s_co' % (NAME, scheme)
    paa(name, save(name, out))

save('shade', to_image((shade * 255).astype(np.float32), 255, coated))
ink_layer = (ink * coated).astype(np.float32)
save('stencil', np.dstack([to_image(np.tile(np.array((17, 18, 15), np.float32), (N, 1)), (17, 18, 15)),
                           to_image(ink_layer * 220, 0, coated)]), 'RGBA')

# ---------- нормали, блеск, затенение, тепловизор ----------
tn = TAN[USED] * 2 - 1
broken = tn[:, 2] < 0.45                      # на совпадающих гранях соприкасающихся тел запекание даёт «вывернутую» нормаль
tn[broken] = (0, 0, 1)
tn[glassy] = (0, 0, 1)
print('нормалей заменено ровными %.2f%%' % (broken.mean() * 100))
# лёгкая «апельсиновая корка» краски: у RHS карта нормалей краски почти ровная
peel = np.stack([noise3(p, 0.0045, 31) - 0.5, noise3(p, 0.0045, 32) - 0.5], 1).astype(np.float32)
tn[:, :2] += peel * (0.07 * coated)[:, None]
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-4)
paa(NAME + '_nohq', save(NAME + '_nohq', to_image(((tn + 1) * 127.5).astype(np.float32), (127.5, 127.5, 255))))

# блеск: R 1, G — сила блика, B — гладкость; краска как у RHS
rhs_smdi = PAINT['smdi']['median']
SMDI = {'paint': (rhs_smdi[1], rhs_smdi[2]), 'salon': (rhs_smdi[1], 130), 'hullin': (rhs_smdi[1], 130), 'black': (24, 90),
        'gun': (74, 150), 'steel': (108, 162), 'missile': (30, 120), 'seeker': (215, 232), 'glass': (205, 228),
        'thermal': (170, 215), 'bore': (8, 40)}
spec = np.array([SMDI[k][0] for k in CL.ORDER], np.float32)[kind] + (fine - 0.5) * 6
gloss = np.array([SMDI[k][1] for k in CL.ORDER], np.float32)[kind] + (mid - 0.5) * 16
dirt_any = np.clip(smooth(0.88, 0.38, ao) * 0.6 + roofness * smooth(0.45, 0.85, big) * 0.3 + walked * 0.4, 0, 1)
bright = np.where(coated, wear_mask + chips * 0.5, c_wear)
spec += bright * 30 - dirt_any * 8 * ~glassy
gloss += bright * 20 - dirt_any * 36 * ~glassy
full = np.full(N, 255, np.float32)
paa(NAME + '_smdi', save(NAME + '_smdi', to_image(np.stack([full, spec, gloss], 1).astype(np.float32), (255, rhs_smdi[1], rhs_smdi[2]))))
open_as = 240.0                                  # открытая краска RHS на _as: медиана 227, верхняя четверть 251
shadow = open_as * (0.18 + 0.82 * ao ** 1.6)
paa(NAME + '_as', save(NAME + '_as', to_image(np.stack([full, shadow, full], 1).astype(np.float32), (255, open_as, 255))))
# тепловизор: R 1, G — нагрев от двигателя, B — от движения, A — от стрельбы
heat = 14 - (1 - ao) * 7
barrel = named(r'(mg_barrel|mg_muzzle|mg_jacket)')
fire = np.where(barrel, 80 + 155 * smooth(-1.40, -0.66, p[:, 2]), 0)
fire = np.where(named(r'(mg_collar|jacket_flange|jacket_band)'), 70, fire)
fire = np.where(named(r'(mg_housing|mg_low|mg_cover)'), 40, fire)
fire = np.where(named(r'chute'), 18, fire)
ti = np.dstack([to_image(np.stack([full, heat, full * 0], 1).astype(np.float32), (255, 14, 0)), to_image(fire.astype(np.float32), 0.0)])
paa(NAME + '_ti_ca', save(NAME + '_ti_ca', ti, 'RGBA'))
report['ti_fire'] = {'texels': int((fire > 0).sum()), 'max': int(fire.max())}
report['stencils'] = STENCILS

# слой развёртки для PSD
wire = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(wire)
vt, cur = [], ''
for line in open(os.path.join(models, 'uv', 'turret.obj'), encoding='utf-8'):
    if line.startswith('vt '):
        vt.append([float(a) for a in line.split()[1:3]])
    elif line.startswith('o '):
        cur = line[2:].strip()
    elif line.startswith('f ') and cur not in A['copy'] and cur not in A['window']:
        pts = [(vt[int(c.split('/')[1]) - 1][0] * SIZE, (1 - vt[int(c.split('/')[1]) - 1][1]) * SIZE) for c in line.split()[1:]]
        d.line(pts + [pts[0]], fill=(255, 40, 200, 200), width=1)
if HULL_FACES:                                  # свои детали корпуса: грани из hull_build --dump через карты hull_uv.json
    layout = json.load(open(os.path.join(models, 'uv', 'hull_uv.json')))
    for f in json.load(open(HULL_FACES, encoding='utf-8'))['faces']:
        if f['lod'] == 'res 1':
            t = np.c_[np.array(f['ab']), np.ones(len(f['ab']))] @ np.array(layout[f['key']]).reshape(2, 3).T
            pts = [(float(u) * SIZE, (1 - float(v)) * SIZE) for u, v in t]
            d.line(pts + [pts[0]], fill=(40, 220, 255, 200), width=1)
else:
    print('ПРЕДУПРЕЖДЕНИЕ: без --hull= в слое развёртки нет деталей корпуса')
wire.save(os.path.join(work, 'uv.png'))
# класс каждого текселя — для листов и проверок
np.save(os.path.join(work, 'kind.npy'), to_image(kind.astype(np.float32), -1).astype(np.int8))
report.update({'density': A['density'], 'flat_normals': float(broken.mean()),
               'salon_texels': {'gunner': int(salon_t.sum()), 'driver': int(salon_h.sum())}})
json.dump(report, open(os.path.join(work, 'report.json'), 'w'), indent=1, ensure_ascii=False)
for k in SCHEMES:
    print(k, {a: report[k][a] for a in ('target', 'got', 'std', 'rhs_std', 'salon', 'classes') if a in report[k]})
