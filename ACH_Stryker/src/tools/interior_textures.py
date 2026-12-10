# Этап 5: текстуры своего салона. Белая краска — по цвету салона RHS (медиана его граней внутри корпуса),
# остальные материалы процедурные; затенение, потёртости и грязь — по картам, запечённым со своей геометрии.
# python interior_textures.py <карты> <PNG RHS> <салон View Cargo.obj> <рабочая папка> <addons/ACH_Stryker/data> [--paa]
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

maps, rhs, hull_obj, work, data = sys.argv[1:6]
MAKE_PAA = '--paa' in sys.argv
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(work, exist_ok=True)
os.makedirs(data, exist_ok=True)
LUM = np.array([0.299, 0.587, 0.114])
# классы в порядке unwrap_bake.py (interior): цвет sRGB, блеск (smdi G), гладкость (smdi B)
CLASSES = {'p': (None, 48, 80), 'k': ((27, 27, 26), 16, 40), 'm': ((63, 64, 60), 92, 105), 'o': ((70, 76, 55), 45, 75),
           'b': ((158, 121, 55), 175, 150), 'g': ((72, 78, 45), 55, 85), 't': ((31, 32, 31), 70, 95), 'r': ((132, 27, 20), 85, 120),
           'w': ((214, 210, 188), 110, 140), 'y': ((186, 152, 38), 50, 80)}


# ---------- цвет белой краски салона RHS ----------
def rhs_paint():
    tex = json.load(open(hull_obj[:-4] + '.textures.json', encoding='utf-8'))
    v, vt, mtl = [], [], ''
    mask = Image.new('L', (4096, 4096), 0)
    for line in open(hull_obj, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(a) for a in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(a) for a in line.split()[1:3]])
        elif line.startswith('usemtl '):
            mtl = tex.get(line[7:].strip(), '').lower()
        elif k == 'f ' and 'm1126_hull_co' in mtl:
            c = [[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]]
            P = np.array([v[i[0]] for i in c])
            if not (abs(P[:, 0]).max() < 1.16 and P[:, 1].min() > 0.80 and P[:, 1].max() < 1.84 and -3.0 < P[:, 2].min() and P[:, 2].max() < 0.1):
                continue
            U = np.array([[vt[i[1]][0] % 1 * 4096, (1 - vt[i[1]][1]) % 1 * 4096] for i in c])
            if np.ptp(U, 0).max() < 2048:
                ImageDraw.Draw(mask).polygon([tuple(p) for p in U], fill=255)
    img = np.asarray(Image.open(os.path.join(rhs, 'rhsusf_m1126_hull_co.png')).convert('RGB'), np.float32)
    px = img[np.asarray(mask) > 0]
    light = px[(px @ LUM) > 110]                      # светлая краска салона; тёмное на тех же гранях — резина и швы
    print('краска салона RHS: медиана', np.median(light, 0).round(), 'пикселей', len(light), 'из', len(px))
    return np.median(light, 0)


PAINT = rhs_paint()
POS = np.load(os.path.join(maps, 'pos.npy'))
SIZE = POS.shape[0]
NRM = np.load(os.path.join(maps, 'nrm.npy')).astype(np.float32)
CLS = np.load(os.path.join(maps, 'cls.npy'))[..., 0].astype(np.float32)
up_ = lambda a: np.asarray(Image.fromarray(a.astype(np.float32), mode='F').resize((SIZE, SIZE), Image.BILINEAR), np.float32)
EDGE = up_(np.load(os.path.join(maps, 'edge.npy'))[..., 0])
AO = np.clip(up_(np.load(os.path.join(maps, 'ao.npy'))[..., 0]), 0, 1)
TAN = np.load(os.path.join(maps, 'tan.npy')).astype(np.float32)
USED = np.linalg.norm(NRM, axis=2) > 0.5
iy, ix = np.nonzero(USED)
p, n, ao, edge = POS[USED], NRM[USED], AO[USED], EDGE[USED]
cls = np.clip(np.rint(CLS[USED]), 0, len(CLASSES) - 1).astype(np.int64)
print('текселей занято %.0f%%' % (USED.mean() * 100))


def noise3(q, cell, seed):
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


smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
fine = noise3(p, 0.008, 1) * 0.5 + noise3(p, 0.025, 2) * 0.5
mid = noise3(p, 0.08, 3) * 0.6 + noise3(p, 0.03, 4) * 0.4
big = noise3(p, 0.45, 5) * 0.65 + noise3(p, 0.16, 6) * 0.35

names = list(CLASSES)
base = np.array([PAINT if CLASSES[k][0] is None else CLASSES[k][0] for k in names], np.float32)[cls]
spec0 = np.array([CLASSES[k][1] for k in names], np.float32)[cls]
gloss0 = np.array([CLASSES[k][2] for k in names], np.float32)[cls]
is_ = lambda k: cls == names.index(k)

color = base * (1 + (fine - 0.5) * 0.10 + (mid - 0.5) * 0.10 + (big - 0.5) * 0.12)[:, None]
shade = 1 - 0.55 * (1 - ao) ** 1.2
color *= shade[:, None]
# грязь: в щелях, снизу (у пола) и пятнами на горизонтальных полках
low = smooth(1.05, 0.76, p[:, 1])
dirt_a = np.clip(smooth(0.85, 0.35, ao) * (0.2 + 0.6 * smooth(0.3, 0.75, mid)) * 0.5 + low * smooth(0.35, 0.75, mid) * 0.35
                 + np.clip(n[:, 1], 0, 1) * smooth(0.55, 0.85, big) * 0.18, 0, 0.65)
dirt_a[is_('b') | is_('w')] *= 0.4
dirt = np.array([66, 58, 44], np.float32) * (0.8 + 0.4 * fine)[:, None]
color += (dirt - color) * dirt_a[:, None]
# потёртости кромок: краска — до тёмного грунта, металл и резина светлеют
chips = smooth(0.030, 0.095, edge) * smooth(0.56, 0.74, fine) * smooth(0.45, 0.8, ao)
rim = smooth(0.008, 0.055, edge) * smooth(0.35, 0.75, mid) * smooth(0.35, 0.75, ao)
painted = is_('p') | is_('o') | is_('g') | is_('r') | is_('y')
primer = np.array([52, 47, 40], np.float32)
color += np.where(painted[:, None], primer - color, np.minimum(color * 1.55 + 26, 235) - color) * np.where(painted, chips * 0.85, rim * 0.55)[:, None]
# дно корзины и накладки: вытертый металл на гранях под ногами
tread = is_('m') & (p[:, 1] < 0.80) & (n[:, 1] > 0.8)
scuff = tread * smooth(0.45, 0.80, noise3(p, 0.05, 9) * 0.6 + noise3(p, 0.012, 10) * 0.4)
color += (np.array([112, 108, 98], np.float32) - color) * (scuff * 0.5)[:, None]


def to_image(values, fill):
    shape = (SIZE, SIZE) + np.shape(values)[1:]
    img = np.empty(shape, np.float32)
    img[...] = fill
    img[iy, ix] = values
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


paa('ach_st_interior_co', save('ach_st_interior_co', to_image(color, PAINT * 0.7)))
tn = TAN[USED] * 2 - 1
broken = tn[:, 2] < 0.45
tn[broken] = (0, 0, 1)
tn[:, :2] += np.stack([noise3(p, 0.006, 11) - 0.5, noise3(p, 0.006, 12) - 0.5], 1) * 0.10 * painted[:, None]
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-4)
paa('ach_st_interior_nohq', save('ach_st_interior_nohq', to_image((tn + 1) * 127.5, (127.5, 127.5, 255))))
full = np.full(len(p), 255, np.float32)
spec = spec0 + chips * 40 + scuff * 50 - dirt_a * 30
gloss = gloss0 + (mid - 0.5) * 10 - dirt_a * 20
paa('ach_st_interior_smdi', save('ach_st_interior_smdi', to_image(np.stack([full, spec, gloss], 1), (255, 48, 80))))
shadow = 255 * (0.16 + 0.84 * ao ** 1.8)
paa('ach_st_interior_as', save('ach_st_interior_as', to_image(np.stack([full, shadow, full], 1), (255, 200, 255))))
print('медиана краски салона', np.median(color[is_('p') & (ao > 0.8)], 0).round(), 'цель', PAINT.round())
