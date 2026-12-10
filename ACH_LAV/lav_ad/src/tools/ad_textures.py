# Этап 4: текстуры своего атласа LAV-AD. Краска, зерно, блеск и рельеф краски — по замерам нашего LAV-25 (lav_paint.py);
# пятна WDL и MDC — свой рисунок в объёме; воротнику по левому борту пятно задаётся классом краски донора под ним; затенение, грязь,
# потёртости — по картам, запечённым со своей геометрии (blender/textures/bake.py). Из Broken Arrow ничего не берётся.
# python ad_textures.py <карты> <lav_ad/models> <PNG LAV> <lav25 res1.obj> <lav25 vc.obj> <paint.json> <раб. папка> <data> [--paa]
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender', 'textures'))
sys.path.insert(0, HERE)
import classes as CL
import lav_paint as LP

maps, models, png_dir, lav_obj, lav_vc, paint_json, work, data = [a for a in sys.argv[1:] if not a.startswith('--')][:8]
MAKE_PAA = '--paa' in sys.argv
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(work, exist_ok=True)
os.makedirs(data, exist_ok=True)
NAME = 'ach_lav_ad'
SCHEMES = {'des': '_des', 'wdl': '_wdl', 'mdc': '_hidf', 'oli': '_oli'}
DIRT = {'des': (116, 99, 74), 'wdl': (74, 65, 49), 'mdc': (80, 69, 50), 'oli': (74, 66, 50)}
LUM = np.array([0.299, 0.587, 0.114])
LAV_PPM = 320.0                                     # плотность краски корпуса на lavbody (замер res 1)
PAINT = json.load(open(paint_json))
FONT = 'C:/Windows/Fonts/arialbd.ttf'


def png(name, mode='RGB'):
    return np.asarray(Image.open(os.path.join(png_dir, name + '.png')).convert(mode), np.float32)


def box_blur(a, r):
    p = np.pad(a, [(r + 1, r)] * 2 + [(0, 0)] * (a.ndim - 2), mode='reflect')
    s = p.astype(np.float64).cumsum(0).cumsum(1)
    k = 2 * r + 1
    return ((s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]) / (k * k)).astype(np.float32)


smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))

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


kind = np.array([CL.ORDER.index(CL.of(x)) for x in names])[oid]
KIND = lambda k: CL.ORDER.index(k)
is_ = lambda *k: np.isin(kind, [KIND(x) for x in k])
collar = np.array([x == 'hull|collar' for x in names])[oid]


# ---------- где краска переходит в салон и в каналы труб ----------
def inside_prism(levels, q):
    """точки внутри полости половины: многоугольник [(x, z)] меняется по высоте (как turret.level)."""
    ys = [l[0] for l in levels]
    out = np.zeros(len(q), bool)
    poly = np.empty((len(q), len(levels[0][1]), 2))
    i = np.clip(np.searchsorted(ys, q[:, 1], side='right') - 1, 0, len(levels) - 2)
    for k in range(len(levels) - 1):
        m = i == k
        (y0, a), (y1, b) = levels[k], levels[k + 1]
        t = ((q[m, 1] - y0) / (y1 - y0))[:, None, None]
        poly[m] = np.array(a)[None] * (1 - t) + np.array(b)[None] * t
    for e in range(poly.shape[1]):
        a, b = poly[:, e], poly[:, e - 1]
        cross = (a[:, 1] > q[:, 2]) != (b[:, 1] > q[:, 2])
        with np.errstate(divide='ignore', invalid='ignore'):
            x = a[:, 0] + (q[:, 2] - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1])
        out ^= cross & (q[:, 0] < x)
    return out & (q[:, 1] > 2.09) & (q[:, 1] < ys[-1] - 0.0235)


def left_poly(zf, xfo, xmax, zm, zr):
    return [(0.385, zf), (xfo, zf), (xmax, zm), (xmax - 0.004, zr), (0.530, zr), (0.530, -1.300), (0.385, -0.860)]


def right_poly(zf, xfo, xmax, xr, zr):
    return [(-0.070, zf), (xfo, zf), (xmax, -0.960), (xr, zr), (-0.070, zr)]


HALVES = {'half_left': [(2.165, left_poly(0.120, 0.923, 1.250, -0.905, -1.495)), (2.200, left_poly(0.081, 0.930, 1.280, -0.920, -1.500)),
                        (2.655, left_poly(-0.430, 1.020, 1.200, -0.960, -1.430))],
          'half_right': [(2.165, right_poly(0.120, -0.607, -0.975, -0.805, -1.700)), (2.280, right_poly(-0.009, -0.630, -0.953, -0.800, -1.700)),
                         (2.655, right_poly(-0.430, -0.720, -0.870, -0.785, -1.450))]}
paint_k = KIND('paint')
for half, levels in HALVES.items():
    m = np.nonzero(named(half))[0]
    inner = m[inside_prism(levels, p[m] + n[m] * 0.006)]
    kind[inner] = KIND('salon')
    print(half, 'текселей изнанки', len(inner), 'из', len(m))
outdoors = named(r'(junction_\w+|wall_skirt_\w+|wall_top_\w)') & (p[:, 1] > 2.074)
for levels in HALVES.values():
    outdoors &= ~inside_prism(levels, p + n * 0.006)
kind[outdoors] = paint_k
print('салонных деталей снаружи, текселей', int(outdoors.sum()))
radial = p[:, [0, 2]] - np.array((0.126, -0.758))
rr = np.linalg.norm(radial, axis=1)
inward = (n[:, [0, 2]] * radial).sum(1) / np.maximum(rr, 1e-6)
kind[named('ring') & (((rr < 0.900) & (inward < -0.6)) | (n[:, 1] < -0.85))] = KIND('salon')
kind[named(r'(turret_floor|pan|cover_front|rear_shelf)') & (n[:, 1] < -0.85) & (p[:, 1] < 2.075)] = KIND('salon')


def bore(rx, cx, cy, radius, zlo=-9.0, zhi=9.0):
    m = named(rx) & (kind == paint_k) | named(rx) & (kind == KIND('gun'))
    d = p[:, :2] - np.array((cx, cy))
    r = np.linalg.norm(d, axis=1)
    toward = -(n[:, :2] * d).sum(1) / np.maximum(r, 1e-6)
    wall = (r < radius + 0.0015) & (toward > 0.6)
    bottom = (r < radius - 0.0015) & (np.abs(n[:, 2]) > 0.85) & (p[:, 2] > zlo) & (p[:, 2] < zhi)
    return m & (wall | bottom)


FWD = 0.14
inside_tube = np.zeros(N, bool)
for rx, x0, x1, y0, y1 in (('side_pod', -1.310, -0.901, 2.726, 3.175), ('st_pod', -0.031, 0.377, 2.753, 3.202)):
    cx, cy, z0, z1 = (x0 + x1) / 2, (y0 + y1) / 2, -1.560 + FWD, 0.032 + FWD
    for sx in (-1, 1):
        for sy in (-1, 1):
            inside_tube |= bore(rx, cx + sx * 0.115, cy + sy * 0.088, 0.053, z0 + 0.003, z1 - 0.003)
spots = [(0.0, 0.0)] + [(0.0755 * math.cos(math.radians(60 * i)), 0.0755 * math.sin(math.radians(60 * i))) for i in range(6)]
spots += [((0.149 if i % 2 == 0 else 0.131) * math.cos(math.radians(30 * i)), (0.149 if i % 2 == 0 else 0.131) * math.sin(math.radians(30 * i)))
          for i in range(12)]
for dx, dy in spots:
    inside_tube |= bore('hy_pod', 0.178 + dx, 3.049 + dy, 0.0335, -1.569, 0.105)
for i in range(5):
    a = math.radians(-90 + 72 * i)
    inside_tube |= bore(r'(barrel|muzzle)_%d' % i, 0.1715 + 0.0545 * math.cos(a), 2.512 + 0.0545 * math.sin(a), 0.0130, -9, 0.57)
# дымовые мортирки: внутренняя стенка трубы смотрит к своей оси
smoke_info = json.load(open(os.path.join(models, 'turret', 'axes.json'), encoding='utf-8'))['smoke_muzzles']
for m_ in smoke_info:
    e, t = np.array(m_['pos']), np.array(m_['dir'])
    rel_ = p - e
    s_ = rel_ @ t
    off = rel_ - s_[:, None] * t
    r = np.linalg.norm(off, axis=1)
    toward = -(n * off).sum(1) / np.maximum(r, 1e-6)
    inside_tube |= named(r'smoke_tube_(left|right)_\d+') & (s_ > -0.15) & (s_ < 0.002) & (((r < 0.0315) & (toward > 0.6)) | ((r < 0.029) & (n @ t > 0.85)))
kind[inside_tube] = KIND('bore')
print('текселей в каналах труб', int(inside_tube.sum()))

painted = (kind == paint_k)
glassy = is_(*CL.GLASS)
hullin = is_('hullin')
salonish = is_('salon') | hullin


# ---------- шум ----------
POOL = ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2))


def noise3(q, cell, seed):
    """гладкий объёмный шум 0..1 по мировым координатам; большие массивы считаются кусками в несколько потоков."""
    if len(q) <= 200000:
        return noise_block(q, cell, seed)
    return np.concatenate(list(POOL.map(lambda a: noise_block(q[a:a + 200000], cell, seed), range(0, len(q), 200000))))


def noise_block(q, cell, seed):
    g = q / cell
    i = np.floor(g).astype(np.int64)
    f = (g - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(q), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[:, 0] + dx) * 73856093) ^ ((i[:, 1] + dy) * 19349663) ^ ((i[:, 2] + dz) * 83492791) ^ (seed * 2654435761)
                h = (h ^ (h >> 13)) * 1274126177
                val = ((h ^ (h >> 16)) & 0xffffff).astype(np.float32) / 0xffffff
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += val * w
    return out


weights = np.abs(n) ** 4
weights /= weights.sum(1, keepdims=True)


def triplanar(patch):
    """участок краски донора (зеркально замощённый) в трёх проекциях, в масштабе донора."""
    m = patch.shape[0]
    mirror = lambda t: (m - 1 - np.abs((t % (2 * m - 2)) - (m - 1))).astype(np.int64)
    out = 0
    for axis, (a, b) in enumerate(((2, 1), (0, 2), (0, 1))):
        u = mirror(p[:, a] * LAV_PPM + 37 * axis)
        v = mirror(-p[:, b] * LAV_PPM + 91 * axis)
        s = patch[v, u]
        out = out + s * (weights[:, axis][:, None] if s.ndim == 2 else weights[:, axis])
    return out.astype(np.float32)


roofness = np.clip((n[:, 1] - 0.15) / 0.75, 0, 1).astype(np.float32)
sideness = np.clip(1 - np.abs(n[:, 1]) * 1.6, 0, 1).astype(np.float32)
fine = noise3(p, 0.012, 1) * 0.55 + noise3(p, 0.035, 2) * 0.45
mid = noise3(p, 0.09, 3) * 0.6 + noise3(p, 0.03, 4) * 0.4
big = noise3(p, 0.5, 5) * 0.65 + noise3(p, 0.17, 6) * 0.35
streak = noise3(p * np.array([1.0, 0.08, 1.0]), 0.022, 7) * 0.7 + noise3(p * np.array([1.0, 0.12, 1.0]), 0.07, 8) * 0.3

shade = 1 - 0.60 * (1 - ao) ** 1.15
shade *= 1 - 0.55 * smooth(0.30, 0.05, ao)
shade = np.where(glassy, 1 - 0.25 * (1 - ao), shade).astype(np.float32)
wear_mask = smooth(0.016, 0.085, edge) * smooth(0.34, 0.66, mid * 0.5 + fine * 0.5) * smooth(0.35, 0.75, ao)
chips = smooth(0.045, 0.13, edge) * smooth(0.63, 0.76, fine) * smooth(0.5, 0.8, ao)
rim = smooth(0.008, 0.065, edge) * smooth(0.3, 0.7, ao)
scuff = smooth(0.73, 0.86, noise3(p, 0.021, 9) * 0.6 + noise3(p, 0.007, 10) * 0.4) * smooth(0.50, 0.82, big) * smooth(0.6, 0.9, ao)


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
def text_mask(lines, width, height, ppm=2400):
    """[(строка, центр по высоте от середины, высота букв)] в прямоугольнике width x height метров -> маска."""
    img = Image.new('L', (round(width * ppm), round(height * ppm)), 0)
    d = ImageDraw.Draw(img)
    for text, y, h in lines:
        f = ImageFont.truetype(FONT, round(h * ppm * 1.35))
        w = d.textlength(text, font=f)
        d.text(((img.width - w) / 2, img.height / 2 - y * ppm), text, font=f, fill=255, anchor='lm')
        assert w <= img.width, ('надпись шире места', text, w / ppm)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255


def sample(mask, u, v):
    ok = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
    out = np.zeros(len(u), np.float32)
    out[ok] = mask[((1 - v[ok]) * (mask.shape[0] - 1)).astype(int), (u[ok] * (mask.shape[1] - 1)).astype(int)]
    return out


ink = np.zeros(N, np.float32)
STENCILS = []


def stencil(rx, centre, normal, up, width, height, lines, curve=None):
    """надпись на грани тела rx: центр, куда смотрит грань, где верх. curve = (ось x, ось y, радиус) — по цилиндру вдоль z."""
    nn, upv = np.array(normal, float), np.array(up, float)
    nn /= np.linalg.norm(nn)
    upv = upv - nn * (upv @ nn)
    upv /= np.linalg.norm(upv)
    right = np.cross(-nn, upv)
    m = np.nonzero(named(rx))[0]
    rel_ = p[m] - np.array(centre, float)
    if curve:
        cx, cy, radius = curve
        base = math.atan2(nn[1], nn[0])
        ang = np.arctan2(p[m, 1] - cy, p[m, 0] - cx) - base
        ang = (ang + math.pi) % (2 * math.pi) - math.pi
        u = (rel_ @ right) / width + 0.5
        v = ang * radius * (1 if upv[1] * math.cos(base) > 0 else -1) / height + 0.5
        keep = np.abs(np.hypot(p[m, 0] - cx, p[m, 1] - cy) - radius) < 0.004
    else:
        u = (rel_ @ right) / width + 0.5
        v = (rel_ @ upv) / height + 0.5
        keep = (n[m] @ nn > 0.9) & (np.abs(rel_ @ nn) < 0.025)
    got = sample(text_mask(lines, width, height), u, v) * keep
    ink[m] = np.maximum(ink[m], got)
    STENCILS.append({'body': rx, 'text': ' / '.join(t for t, _, _ in lines), 'texels': int((got > 0.5).sum())})


for pod, x0, x1, y0, y1, faces_, first in (('side_pod', -1.310, -0.901, 2.726, 3.175, (-1,), 1), ('st_pod', -0.031, 0.377, 2.753, 3.202, (-1, 1), 5)):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for s in faces_:
        x = x0 if s < 0 else x1
        stencil(pod, (x, cy, -0.620), (s, 0, 0), (0, 1, 0), 0.46, 0.13, [('STINGER', 0.022, 0.040), ('FIM-92   4 MSL', -0.032, 0.018)])
        stencil(pod, (x, cy, -1.265), (s, 0, 0), (0, 1, 0), 0.24, 0.10, [('DANGER', 0.018, 0.028), ('BACKBLAST AREA', -0.022, 0.015)])
    k = 0
    for sx in (-1, 1):
        for sy in (1, -1):
            for z, s in ((0.172, 1), (-1.420, -1)):
                stencil(pod, (cx + sx * 0.032, cy + sy * 0.088, z), (0, 0, s), (0, 1, 0), 0.030, 0.034, [(str(first + k), 0.0, 0.024)])
            k += 1
for s in (1, -1):
    stencil('hy_pod', (0.178 + s * 0.2015, 3.049, -0.685), (s, 0, 0), (0, 1, 0), 0.30, 0.13, [('70MM  M261', 0.022, 0.031), ('19 TUBE LAUNCHER', -0.028, 0.017)], curve=(0.178, 3.049, 0.2015))
    stencil('hy_pod', (0.178 + s * 0.2015, 3.049, -1.200), (s, 0, 0), (0, 1, 0), 0.22, 0.10, [('DANGER', 0.016, 0.028), ('BACKBLAST AREA', -0.022, 0.014)], curve=(0.178, 3.049, 0.2015))
stencil('ammo_lid', (0.140, 1.712, -0.893), (0, 1, 0), (0, 0, 1), 0.30, 0.06, [('25 MM  LINKED', 0.0, 0.024)])
stencil('ammo_lid', (0.140, 1.712, -1.082), (0, 1, 0), (0, 0, 1), 0.30, 0.05, [('APDS-T / HEI-T', 0.0, 0.019)])
stencil('ammo_box', (0.143, 1.430, -0.830), (0, 0, 1), (0, 1, 0), 0.30, 0.09, [('25MM', 0.0, 0.052)])
stencil('roof_access', (-0.430, 2.663, -1.115), (0, 1, 0), (0, 0, 1), 0.22, 0.05, [('NO STEP', 0.0, 0.028)])
stencil('rear_door_left', (0.975, 2.465, -1.465), (0, 0.152, -0.988), (0, 1, 0), 0.24, 0.10, [('DANGER', 0.018, 0.029), ('28 VOLTS DC', -0.024, 0.017)])
stencil('box_front_lid', (-0.233, 2.232, 0.272), (0, 0, 1), (0, 1, 0), 0.26, 0.06, [('B.I.I.  STOWAGE', 0.0, 0.021)])
stencil('optic_hatch_rear', (0.940, 2.800, -1.446), (0, 0, -1), (0, 1, 0), 0.22, 0.08, [('CAUTION', 0.014, 0.022), ('OPTICAL UNIT', -0.018, 0.015)])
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


# ---------- салон донора: светлая серо-зелёная краска стен кормового отсека ----------
def salon_paint():
    polys = []
    for name, mtl, P, N_, uv in LP.faces(lav_vc):
        if not mtl.startswith('lav_int_0'):
            continue
        c = P.mean(0)
        if abs(c[0]) < 1.25 and 0.8 < c[1] < 2.05 and -3.3 < c[2] < -1.7 and (N_[0] * c[0] < -0.05 or N_[1] < -0.7):
            polys.append(uv)
    m = LP.mask_of(polys, 2048)
    px = png('lav_int_0_co')[m]
    light = px[(px @ LUM) > 62]                      # тёмное на тех же гранях — нарисованные тени и приборы
    return np.median(light, 0), float((light @ LUM).std()), len(light) / max(len(px), 1)


SALON, SALON_STD, share = salon_paint()
print('салон LAV-25: медиана', SALON.round(), 'разброс %.1f, светлых пикселей %.0f%%' % (SALON_STD, share * 100))


def grain_of(source, x, y, side, blur=36):
    patch = png(source)[y:y + side, x:x + side]
    lum = patch @ LUM
    ratio = np.clip(lum / np.maximum(box_blur(lum, blur), 1), 0.6, 1.55)
    tint = box_blur(patch, 3) - box_blur(patch, blur)
    tint -= (tint @ LUM)[..., None]                                   # только цветовой сдвиг, яркость даёт ratio
    return triplanar(ratio), triplanar(tint)


# участок без деталей внутри круглой площадки погона на палубе донора
GRAIN_AT = (1117, 638, 300)

# ---------- общее для всех окрасок ----------
FIXED = {'paint': (80, 80, 70), 'salon': tuple(SALON), 'hullin': tuple(SALON), 'seat': (40, 42, 36), 'black': (27, 27, 26),
         'button': (142, 140, 130), 'radio': (72, 76, 55), 'red': (104, 30, 22), 'gun': (47, 48, 47), 'steel': (104, 102, 95),
         'missile': (35, 37, 32), 'seeker': (17, 22, 29), 'rocket': (74, 78, 49), 'screen': (13, 24, 18), 'glass': (11, 17, 21),
         'thermal': (31, 28, 19), 'lamp': (178, 172, 150), 'bore': (21, 21, 19)}
base_common = np.array([FIXED[k] for k in CL.ORDER], np.float32)[kind]
common = base_common.copy()
sg, _ = grain_of('lav_int_0_co', 905, 465, 210, 24)
variation = np.where(salonish, (big - 0.5) * 0.09 + (mid - 0.5) * 0.08 + (fine - 0.5) * 0.07 + (sg - 1) * 0.55,
                     (big - 0.5) * 0.11 + (mid - 0.5) * 0.09 + (fine - 0.5) * 0.09)
common *= (1 + variation)[:, None].astype(np.float32)
common[glassy] = base_common[glassy] * (0.94 + 0.12 * mid[glassy])[:, None]
# носы НАР: оливковые, жёлтый поясок, взрыватель
along = p[:, 2] - (0.108 - 0.168)
rkt = is_('rocket')
band = rkt & (along > 0.110) & (along < 0.127)
tip = rkt & (along > 0.1475)
common[band] = np.array((184, 150, 38), np.float32) * (0.9 + 0.2 * fine[band])[:, None]
common[tip] = np.array((106, 100, 84), np.float32) * (0.9 + 0.2 * fine[tip])[:, None]
# экраны пультов
for role, px_ in (('g', 0.625), ('c', -0.430)):
    m = np.nonzero(named('glass_screen_' + role) & (n[:, 2] < -0.9))[0]
    u, v = (px_ + 0.095 - p[m, 0]) / 0.190, (p[m, 1] - 1.682) / 0.155
    lines = [('SHORAD   RDY', 0.050, 0.0115), ('AZ 042   EL +12', 0.027, 0.0105), ('25MM  385', -0.030, 0.0105), ('STINGER  08', -0.052, 0.0105)]
    got = sample(text_mask(lines, 0.190, 0.155, 3000), u, v)
    box = ((np.abs(u - 0.5) < 0.11) & (np.abs(np.abs(v - 0.46) - 0.09) < 0.006)) | ((np.abs(v - 0.46) < 0.09) & (np.abs(np.abs(u - 0.5) - 0.11) < 0.004))
    cross = ((np.abs(u - 0.5) < 0.05) & (np.abs(v - 0.46) < 0.004)) | ((np.abs(u - 0.5) < 0.003) & (np.abs(v - 0.46) < 0.05))
    a_ = np.clip(got + box * 0.8 + cross * 0.8, 0, 1)
    common[m] += (np.array((96, 164, 108), np.float32) - common[m]) * (a_ * 0.9)[:, None]
# воротник на уровне пола: низ отсека грязнее, пол вытерт
floor = np.array([x == 'hull|floor' for x in names])[oid] | (named(r'floor_[gc]') & (n[:, 1] > 0.8))
walked = floor * smooth(0.42, 0.76, noise3(p, 0.11, 12) * 0.55 + noise3(p, 0.025, 13) * 0.3 + noise3(p, 0.008, 14) * 0.15)
low = smooth(1.30, 0.83, p[:, 1]) * salonish
c_dirt_col = np.array((70, 62, 48), np.float32) * (0.8 + 0.4 * fine)[:, None]
c_dirt = smooth(0.90, 0.38, ao) * (0.25 + 0.7 * smooth(0.3, 0.75, mid)) * 0.52 + low * smooth(0.30, 0.75, mid) * 0.34 \
    + roofness * smooth(0.52, 0.85, big) * 0.14 + floor * (0.26 + 0.26 * smooth(0.35, 0.7, big))
c_dirt *= np.where(glassy, 0.22, 1.0) * np.where(is_('gun', 'black', 'seeker', 'bore', 'missile'), 0.50, 1.0) * np.where(is_('lamp', 'screen'), 0.4, 1.0)
c_dirt = np.clip(c_dirt, 0, 0.70)
primer = np.array([52, 47, 40], np.float32)
bare_ = np.where(is_('gun')[:, None], np.array([112, 110, 104], np.float32),
                 np.where(salonish[:, None], np.minimum(common * 1.22 + 10, 205), np.minimum(common * 1.5 + 26, 232)))
c_wear_col = np.where((salonish & (chips > 0.35))[:, None], primer, bare_)
c_wear_col = np.where((walked > 0.2)[:, None], np.array([104, 102, 93], np.float32), c_wear_col)
pick = [salonish, is_('gun'), is_('steel'), is_('seat'), is_('black')]
k_mask = np.select(pick, [0.40, 0.62, 0.45, 0.30, 0.22], 0.26)
k_chip = np.select(pick, [0.72, 0.60, 0.45, 0.10, 0.15], 0.26)
k_rim = np.select(pick, [0.24, 0.40, 0.35, 0.18, 0.16], 0.14)
c_wear = np.clip(np.maximum.reduce([wear_mask * k_mask, chips * k_chip, rim * k_rim, scuff * 0.30, walked * 0.34]), 0, 0.85)
c_wear[glassy | is_('bore')] = 0
common_shaded = common * shade[:, None]
common_shaded += (c_dirt_col - common_shaded) * c_dirt[:, None]
common_shaded += (c_wear_col - common_shaded) * c_wear[:, None]
open_salon = salonish & (ao > 0.82) & (p[:, 1] > 1.2)
for _ in range(3):                                              # медиана открытой краски салона = медиане салона донора
    gain = SALON / np.maximum(np.median(common_shaded[open_salon], 0), 1)
    common_shaded[salonish] *= gain
ink_common = ink * (1 - 0.8 * c_wear) * ~painted
common_shaded += (np.array((20, 21, 18), np.float32) - common_shaded) * (ink_common * 0.88)[:, None]
common_shaded = common_shaded.astype(np.float32)
got = np.median(common_shaded[open_salon], 0)
report = {'salon': {'target': SALON.round().tolist(), 'got': got.round().tolist(),
                    'std': round(float((common_shaded[open_salon] @ LUM).std()), 1), 'donor_std': round(SALON_STD, 1)}}
is_common = ~painted
save('common', np.dstack([to_image(common_shaded, 0.0, is_common), to_image(is_common * 255.0, 0.0)]), 'RGBA')


# ---------- свой рисунок пятен ----------
def warp(q, cell, amp, seed):
    return q + np.stack([noise3(q, cell, seed + k) - 0.5 for k in range(3)], 1) * amp


def fbm(q, cell, seed):
    return noise3(q, cell, seed) * 0.72 + noise3(q, cell * 0.47, seed + 17) * 0.28


exterior = painted & ~collar
share_above = lambda field, share_: float(np.quantile(field[exterior], 1 - share_))
edge_ = lambda field, thr, w=0.006: smooth(thr - w, thr + w, field)


def camo_wdl():
    q = warp(p, 0.34, 0.22, 101)
    black = fbm(q, 0.52, 131)
    brown = fbm(warp(p, 0.31, 0.20, 151), 0.50, 171)
    k = edge_(black, share_above(black, 0.33))
    b = edge_(brown, share_above(brown, 0.31)) * (1 - k)
    return {'green': np.clip(1 - k - b, 0, 1), 'brown': b, 'black': k}


def camo_mdc():
    lf = fbm(warp(p, 0.30, 0.20, 201), 0.46, 211)
    light = edge_(lf, share_above(lf, 0.40))

    # песочные извилистые полосы: узкая полоса вдоль линии уровня плавного поля, обрывается по второму полю
    def field(q):
        return fbm(warp(q, 0.36, 0.26, 231), 0.62, 251)
    f0 = field(p)
    level = float(np.median(f0[exterior]))
    e = 0.008
    grad = np.stack([(field(p + np.eye(3)[k] * e) - f0) / e for k in range(3)], 1)
    grad -= n * (grad * n).sum(1, keepdims=True)                  # расстояние меряется по поверхности
    dist = np.abs(f0 - level) / np.maximum(np.linalg.norm(grad, axis=1), 0.35)
    gate = fbm(p, 0.75, 271)
    open_gate = smooth(share_above(gate, 0.56) - 0.02, share_above(gate, 0.56) + 0.03, gate)
    half = (0.034 + 0.040 * noise3(p, 0.16, 281)) * open_gate
    tan = smooth(half + 0.005, half - 0.005, dist) * (half > 0.006)
    # тёмные «птички»: три изогнутых луча в плоскости грани, затравки на наружной краске
    rng = np.random.default_rng(7)
    index = np.nonzero(exterior)[0]
    seeds = []
    for i in rng.permutation(index)[:40000]:
        if all(np.sum((p[i] - p[j]) ** 2) > 0.40 ** 2 for j in seeds):
            seeds.append(i)
    claw = np.zeros(N, np.float32)
    index_all = np.arange(N)
    for j in seeds:
        c, nn = p[j], n[j]
        m = index_all[np.all(np.abs(p - c) < 0.34, 1)]
        t = np.cross(nn, (0.0, 1.0, 0.0) if abs(nn[1]) < 0.9 else (1.0, 0.0, 0.0))
        t /= np.linalg.norm(t)
        u = np.cross(nn, t)
        turn = rng.uniform(0, 2 * math.pi)
        size = rng.uniform(0.95, 1.35)
        for arm, spread in enumerate((0.0, 2.25, 4.0)):
            a0 = turn + spread + rng.uniform(-0.3, 0.3)
            a1 = a0 + rng.uniform(-0.75, 0.75)
            l = size * (0.16 if arm == 0 else rng.uniform(0.09, 0.14))
            knee = c + (t * math.cos(a0) + u * math.sin(a0)) * l * 0.55
            end = knee + (t * math.cos(a1) + u * math.sin(a1)) * l * 0.55
            for a_, b_, r0, r1 in ((c, knee, 0.037, 0.024), (knee, end, 0.024, 0.004)):
                d = b_ - a_
                s = np.clip((p[m] - a_) @ d / (d @ d), 0, 1)
                off = np.linalg.norm(p[m] - a_ - s[:, None] * d, axis=1)
                r = (r0 + (r1 - r0) * s) * size + (noise3(p[m], 0.03, 291) - 0.5) * 0.014
                claw[m] = np.maximum(claw[m], smooth(r + 0.005, r - 0.005, off).astype(np.float32))
    tan = tan * (1 - claw)
    light = light * (1 - claw) * (1 - tan)
    return {'dark': np.clip(1 - light - tan - claw, 0, 1), 'light': light, 'tan': tan, 'claw': claw}


PAINT['mdc']['classes']['tan'] = [120, 102, 68]       # светлее замера с участка: на корпусе полосы читаются ярче его краёв
CAMO = {'wdl': camo_wdl(), 'mdc': camo_mdc()}
for key, w in CAMO.items():
    print(key, 'доли пятен', {k: '%.0f%%' % (v[exterior].mean() * 100) for k, v in w.items()})


# ---------- воротник: краска донора со ската под ним ----------
def donor_under():
    """для текселей воротника: атлас и UV донора в точке ската, зеркально отложенной наружу на высоту над стыком."""
    tris = []
    for name, mtl, P, N_, uv in LP.faces(lav_obj):
        a = LP.atlas_of(mtl)
        if not a or P[:, 0].max() < 0.7 or P[:, 1].max() < 1.4 or P[:, 1].min() > 2.07 or N_[1] < 0.25 or P[:, 2].min() > 0.4 or P[:, 2].max() < -2.0:
            continue
        for k in range(1, len(P) - 1):
            tris.append((a, P[[0, k, k + 1]], uv[[0, k, k + 1]]))
    m = np.nonzero(collar)[0]
    q = p[m]

    def cast(x, z):
        best = np.full(len(x), -9.0)
        who = np.full(len(x), -1)
        bary = np.zeros((len(x), 3))
        for i, (_, T_, _) in enumerate(tris):
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = T_
            d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(d) < 1e-10:
                continue
            l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d
            l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d
            l3 = 1 - l1 - l2
            y = l1 * ay + l2 * by + l3 * cy
            hit = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6) & (y > best) & (y < 2.06)
            best[hit], who[hit] = y[hit], i
            bary[hit] = np.stack([l1, l2, l3], 1)[hit]
        return best, who, bary
    skin, who, _ = cast(q[:, 0], q[:, 2])
    drop = np.where(who >= 0, np.clip(q[:, 1] - skin, 0, 0.35), 0.0)
    out_ = q[:, [0, 2]] - np.array((0.126, -0.758))
    out_ /= np.linalg.norm(out_, axis=1, keepdims=True)
    y2, who2, bary = cast(q[:, 0] + out_[:, 0] * (drop + 0.06), q[:, 2] + out_[:, 1] * (drop + 0.06))
    uv = np.zeros((len(m), 2))
    atlas = np.array(['lavbody'] * len(m), object)
    for i in np.unique(who2[who2 >= 0]):
        s = who2 == i
        uv[s] = bary[s] @ tris[i][2]
        atlas[s] = tris[i][0]
    return m, who2 >= 0, atlas, uv, skin


COLLAR = donor_under()
print('воротник: текселей %d, краска донора найдена для %.0f%%' % (len(COLLAR[0]), COLLAR[1].mean() * 100))
rise = np.where(COLLAR[4] > -1, p[COLLAR[0], 1] - COLLAR[4], 1.0)
shade[COLLAR[0]] *= (0.68 + 0.32 * smooth(-0.005, 0.075, rise)).astype(np.float32)
ao = ao.copy()
ao[COLLAR[0]] *= (0.62 + 0.38 * smooth(-0.005, 0.075, rise)).astype(ao.dtype)


def collar_classes(scheme, suf):
    """веса пятен для воротника: класс краски донора под ним (с размытием, чтобы нарисованные на атласе кромки не переносились)."""
    m, ok, atlas, uv, _ = COLLAR
    classes = {k: v for k, v in PAINT[scheme]['classes'].items() if k != 'claw'}
    rgb = np.zeros((len(m), 3), np.float32)
    for a in LP.ATLASES:
        s = ok & (atlas == a)
        if not s.any():
            continue
        img = np.asarray(Image.open(os.path.join(png_dir, a + suf + '_co.png')).convert('RGB').filter(ImageFilter.BoxBlur(11)), np.float32)
        size = img.shape[0]
        x = ((uv[s, 0] % 1) * (size - 1)).astype(int)
        y = (((1 - uv[s, 1]) % 1) * (size - 1)).astype(int)
        rgb[s] = img[y, x]
    feat = lambda c: np.stack([(c @ LUM) * 0.6, (c[..., 0] - c[..., 1]) * 2.2, (c[..., 1] - c[..., 2]) * 1.6], -1)
    centres = feat(np.array(list(classes.values())))
    d = ((feat(rgb)[:, None] - centres[None]) ** 2).sum(2)
    w = np.exp(-(d - d.min(1, keepdims=True)) / 5.0)
    w /= w.sum(1, keepdims=True)
    return m[ok], {k: w[ok, i].astype(np.float32) for i, k in enumerate(classes)}


for scheme in CAMO:
    m, w = collar_classes(scheme, SCHEMES[scheme])
    for k in CAMO[scheme]:
        CAMO[scheme][k] = np.array(CAMO[scheme][k], np.float32)
        CAMO[scheme][k][m] = w.get(k, 0.0)


# ---------- краска машины ----------
grains = {'des': grain_of('lavbody_des_co', *GRAIN_AT), 'oli': grain_of('lavbody_oli_co', *GRAIN_AT)}
for scheme, suf in SCHEMES.items():
    S_ = PAINT[scheme]
    roof, side = np.array(S_['roof'], np.float32), np.array(S_['side'], np.float32)
    target = (roof + side) / 2
    if scheme in CAMO:
        weights_ = CAMO[scheme]
        base_ = sum(np.array(S_['classes'][k], np.float32)[None] * w[:, None] for k, w in weights_.items()).astype(np.float32)
        base_ *= (1 + (side / roof - 1)[None] * (1 - roofness)[:, None] * 0.6).astype(np.float32)
    else:
        base_ = (side + (roof - side) * roofness[:, None]).astype(np.float32)
    grain, tint = grains['des' if scheme == 'des' else 'oli']
    variation = (grain - 1) * 1.45 + (big - 0.5) * 0.16 + (mid - 0.5) * 0.11 + (noise3(p, 0.006, 21) - 0.5) * 0.12
    hue = tint * 0.7

    dirt_col = np.array(DIRT[scheme], np.float32) * (0.8 + 0.4 * fine)[:, None]
    crevice = smooth(0.90, 0.38, ao) * (0.30 + 0.7 * smooth(0.3, 0.75, mid)) * 0.58
    dust = roofness * smooth(0.40, 0.82, big * 0.6 + mid * 0.4) * (0.22 if scheme == 'des' else 0.18)
    runs = sideness * smooth(0.52, 0.80, streak) * 0.24 * smooth(1.9, 2.2, p[:, 1])
    grime = smooth(0.985, 0.62, ao) * (0.35 + 0.65 * smooth(0.25, 0.75, noise3(p, 0.045, 22))) * 0.28
    splat = smooth(0.69, 0.83, noise3(p, 0.017, 23) * 0.65 + noise3(p, 0.006, 24) * 0.35) * smooth(0.42, 0.80, big) * 0.40
    speck = smooth(0.78, 0.88, noise3(p, 0.0075, 27)) * smooth(0.35, 0.70, noise3(p, 0.16, 28))   # светлая крошка, как на краске донора
    dirt_a = np.clip(crevice + dust + runs + grime + splat, 0, 0.78)

    worn = np.minimum(np.array(S_['p88'], np.float32) * 1.08 + 14, 232).astype(np.float32)
    steel = np.array([112, 108, 98], np.float32)
    boots = (roofness > 0.8) * smooth(0.60, 0.80, noise3(p, 0.07, 25) * 0.6 + noise3(p, 0.018, 26) * 0.4) * smooth(0.75, 0.95, ao)
    wear_col = np.where((chips > 0.35)[:, None], primer, np.where((boots > 0.4)[:, None], steel, worn)).astype(np.float32)
    wear_a = np.clip(np.maximum.reduce([wear_mask * 0.70, chips * 0.88, rim * 0.28, scuff * 0.45, boots * 0.34, speck * 0.55 * (ao > 0.6)]), 0, 0.9)

    def compose(colour_):
        c = colour_ * shade[:, None]
        c = c + (dirt_col - c) * dirt_a[:, None]
        return c + (wear_col - c) * wear_a[:, None]

    colour = base_ * (1 + variation)[:, None] + hue
    open_ = exterior & (ao > 0.82)
    for _ in range(4):                                          # медиана открытой краски = медиане краски корпуса донора
        gain = target / np.maximum(np.median(compose(colour)[open_], 0), 1)
        colour = colour * gain.astype(np.float32)
    colour = colour.astype(np.float32)
    d_a, w_a, sh = dirt_a, wear_a, shade
    final = compose(colour)
    ink_p = (ink * (1 - 0.85 * w_a) * painted).astype(np.float32)
    got = np.median(final[open_], 0)
    report[scheme] = {'donor_roof': roof.round().tolist(), 'donor_side': side.round().tolist(), 'target': target.round().tolist(),
                      'got': got.round().tolist(), 'donor_median_all': np.round(S_['median']).tolist(),
                      'std': round(float((final[open_] @ LUM).std()), 1), 'donor_std': round(S_['std'], 1),
                      'roof_got': np.median(final[open_ & (roofness > 0.9)], 0).round().tolist(),
                      'side_got': np.median(final[open_ & (sideness > 0.9)], 0).round().tolist()}
    final += (np.array((18, 19, 16), np.float32) - final) * (ink_p * 0.86)[:, None]
    fill = np.clip(target, 0, 255)
    save('base_' + scheme, to_image(colour, fill, painted))
    save('dirt_' + scheme, np.dstack([to_image(dirt_col, DIRT[scheme], painted), to_image((d_a * 255).astype(np.float32), 0, painted)]), 'RGBA')
    save('wear_' + scheme, np.dstack([to_image(wear_col, worn, painted), to_image((w_a * 255).astype(np.float32), 0, painted)]), 'RGBA')
    out = to_image(final.astype(np.float32), fill, painted)
    out[iy[is_common], ix[is_common]] = common_shaded[is_common]
    name = '%s_%s_co' % (NAME, scheme)
    paa(name, save(name, out))
    if scheme == 'wdl':
        paint_shade = sh
save('shade', to_image((paint_shade * 255).astype(np.float32), 255, painted))
ink_layer = (ink * painted).astype(np.float32)
save('stencil', np.dstack([to_image(np.tile(np.array((18, 19, 16), np.float32), (N, 1)), (18, 19, 16)), to_image(ink_layer * 220, 0, painted)]), 'RGBA')

# ---------- нормали, блеск, затенение, тепловизор ----------
nq = png('lavbody_NOHQ')[GRAIN_AT[1]:GRAIN_AT[1] + GRAIN_AT[2], GRAIN_AT[0]:GRAIN_AT[0] + GRAIN_AT[2], :2] / 127.5 - 1
nq -= nq.reshape(-1, 2).mean(0)
grain_n = triplanar(nq.astype(np.float32))
tn = TAN[USED] * 2 - 1
broken = tn[:, 2] < 0.45                      # на совпадающих гранях соприкасающихся тел запекание даёт «вывернутую» нормаль
tn[broken] = (0, 0, 1)
tn[glassy] = (0, 0, 1)
print('нормалей заменено ровными %.2f%%' % (broken.mean() * 100))
tn[:, :2] += grain_n * (0.85 * (painted | salonish) + 0.30 * is_('gun', 'radio', 'rocket'))[:, None]
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-4)
paa(NAME + '_nohq', save(NAME + '_nohq', to_image(((tn + 1) * 127.5).astype(np.float32), (127.5, 127.5, 255))))

# блеск: R 1, G — сила блика, B — гладкость; краска как у донора
donor_smdi = PAINT['smdi']
SMDI = {'paint': (donor_smdi[1], donor_smdi[2]), 'salon': (30, 110), 'hullin': (28, 105), 'seat': (20, 70), 'black': (32, 90),
        'button': (60, 130), 'radio': (36, 100), 'red': (80, 150), 'gun': (74, 150), 'steel': (108, 162), 'missile': (34, 120),
        'seeker': (215, 232), 'rocket': (42, 125), 'screen': (110, 195), 'glass': (205, 228), 'thermal': (170, 215),
        'lamp': (150, 180), 'bore': (8, 40)}
spec = np.array([SMDI[k][0] for k in CL.ORDER], np.float32)[kind] + (fine - 0.5) * 16
gloss = np.array([SMDI[k][1] for k in CL.ORDER], np.float32)[kind] + (mid - 0.5) * 18
dirt_any = np.clip(smooth(0.88, 0.38, ao) * 0.6 + roofness * smooth(0.45, 0.85, big) * 0.3 + walked * 0.4, 0, 1)
bright = np.where(painted, wear_mask + chips * 0.5, c_wear)
spec += bright * 42 - dirt_any * 14 * ~glassy
gloss += bright * 22 - dirt_any * 38 * ~glassy
full = np.full(N, 255, np.float32)
paa(NAME + '_smdi', save(NAME + '_smdi', to_image(np.stack([full, spec, gloss], 1).astype(np.float32), (255, donor_smdi[1], donor_smdi[2]))))
open_as = PAINT['as']['p75'][1]                  # открытая краска донора на его _as
shadow = open_as * (0.14 + 0.86 * ao ** 1.7)
paa(NAME + '_as', save(NAME + '_as', to_image(np.stack([full, shadow, full], 1).astype(np.float32), (255, open_as, 255))))
# тепловизор: R 1, G — нагрев от двигателя, B — от движения, A — от стрельбы
heat = 14 - (1 - ao) * 7
barrel = named(r'(barrel_\d|barrel_root_\d|muzzle_\d|clamp_front|clamp_mid|bolt_clamp_.*|rotor_front)')
fire = np.where(barrel, 80 + 155 * smooth(-0.55, 0.56, p[:, 2]), 0)
fire = np.where(named(r'(rotor_ring|rotor_hub|bolt_rotor_.*|receiver_nose)'), 70, fire)
fire = np.where(named(r'(receiver|receiver_rib_\d|receiver_stringer_\d|receiver_band|receiver_rear|breech_.*)'), 45, fire)
fire = np.where(named(r'(feed_chute|chute_rib_.*|eject_duct.*|link_bar)'), 22, fire)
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
    elif line.startswith('f ') and cur not in A['copy']:
        pts = [(vt[int(c.split('/')[1]) - 1][0] * SIZE, (1 - vt[int(c.split('/')[1]) - 1][1]) * SIZE) for c in line.split()[1:]]
        d.line(pts + [pts[0]], fill=(255, 40, 200, 200), width=1)
wire.save(os.path.join(work, 'uv.png'))
# класс каждого текселя — для листов и проверок
np.save(os.path.join(work, 'kind.npy'), to_image(kind.astype(np.float32), -1).astype(np.int8))
report.update({'density': A['density'], 'lav_density': LAV_PPM, 'flat_normals': float(broken.mean())})
json.dump(report, open(os.path.join(work, 'report.json'), 'w'), indent=1, ensure_ascii=False)
for k in ('salon',) + tuple(SCHEMES):
    print(k, {a: report[k][a] for a in ('target', 'got', 'std', 'donor_std') if a in report[k]})
