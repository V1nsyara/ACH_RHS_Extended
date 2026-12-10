# Этап 4: текстуры своей башни. Краска — по цвету и зерну крыши и бортов корпуса RHS (разрешение RHS есть),
# затенение, грязь и потёртости — по картам, запечённым со своей геометрии. Из Broken Arrow ничего не берётся.
# python turret_textures.py <карты> <PNG RHS> <корпус res1.obj> <рабочая папка> <addons/ACH_Stryker/data> [--paa]
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

maps, rhs, hull_obj, work, data = sys.argv[1:6]
MAKE_PAA = '--paa' in sys.argv
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(work, exist_ok=True)
os.makedirs(data, exist_ok=True)
CAMOS = {'wd': '', 'd': '_d', 'od': '_od'}          # раскраски RHS: Olive, Tan, Olive (Dirty)
DIRT = {'wd': (58, 52, 40), 'd': (108, 92, 70), 'od': (112, 94, 72)}
LUM = np.array([0.299, 0.587, 0.114])


def png(name, mode='RGB'):
    return np.asarray(Image.open(os.path.join(rhs, name + '.png')).convert(mode), np.float32)


def box_blur(a, r):
    """среднее по квадрату (2r+1), края отражаются."""
    p = np.pad(a, [(r + 1, r)] * 2 + [(0, 0)] * (a.ndim - 2), mode='reflect')
    s = p.cumsum(0).cumsum(1)
    k = 2 * r + 1
    return (s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]) / (k * k)


# ---------- где у RHS краска на крыше и бортах ----------
def hull_samples():
    tex = json.load(open(hull_obj[:-4] + '.textures.json', encoding='utf-8'))
    v, vt, vn, mtl = [], [], [], ''
    masks = {(t, c): Image.new('L', (4096, 4096), 0) for t in ('hull', 'slat') for c in ('roof', 'side')}
    area3, areauv = 0.0, 0.0
    for line in open(hull_obj, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(a) for a in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(a) for a in line.split()[1:3]])
        elif k == 'vn':
            vn.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('usemtl '):
            mtl = tex.get(line[7:].strip(), '').lower()
        elif k == 'f ':
            t = 'hull' if 'm1126_hull_co' in mtl else 'slat' if 'm1126_slat_co' in mtl else None
            if not t:
                continue
            c = [[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]]
            P = np.array([v[i[0]] for i in c])
            N = np.mean([vn[i[2]] for i in c], 0)
            if N[1] > 0.9 and P[:, 1].min() > 1.84 and P[:, 1].max() < 1.93 and P[:, 2].max() < 0.2 and abs(P[:, 0]).max() < 1.25:
                cls = 'roof'
            elif (abs(N[0]) > 0.8 and N[0] * P[:, 0].mean() > 0 and abs(P[:, 0]).min() > 1.17      # только наружные борта
                  and P[:, 1].min() > 1.25 and P[:, 1].max() < 1.83 and P[:, 2].max() < 0.2):
                cls = 'side'
            else:
                continue
            U = np.array([[vt[i[1]][0] % 1 * 4096, (1 - vt[i[1]][1]) % 1 * 4096] for i in c])
            if np.ptp(U, 0).max() > 2048:
                continue
            ImageDraw.Draw(masks[(t, cls)]).polygon([tuple(p) for p in U], fill=255)
            if t == 'hull':
                for j in range(1, len(c) - 1):
                    area3 += np.linalg.norm(np.cross(P[j] - P[0], P[j + 1] - P[0])) / 2
                    e1, e2 = U[j] - U[0], U[j + 1] - U[0]
                    areauv += abs(e1[0] * e2[1] - e1[1] * e2[0]) / 2
    return {k: np.asarray(m) > 0 for k, m in masks.items()}, float(np.sqrt(areauv / area3))


masks, RHS_PPM = hull_samples()
stats = {}
for camo, suf in CAMOS.items():
    tex = {t: png('rhsusf_m1126_%s%s_co' % (t, suf)) for t in ('hull', 'slat')}
    for cls in ('roof', 'side'):
        px = np.concatenate([tex[t][masks[(t, cls)]] for t in tex])
        stats[(camo, cls)] = {'median': np.median(px, 0), 'p88': np.percentile(px, 88, 0), 'std': float((px @ LUM).std()), 'n': len(px)}
        print(camo, cls, 'медиана', stats[(camo, cls)]['median'].round(), 'разброс %.1f' % stats[(camo, cls)]['std'])
print('плотность краски RHS %.0f пикс/м' % RHS_PPM)

# участок без швов и деталей внутри краски крыши и бортов (один и тот же для всех раскрасок)
inside = np.asarray(Image.fromarray(((masks[('hull', 'roof')] | masks[('hull', 'side')]) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 0
base = png('rhsusf_m1126_hull_co') @ LUM
gy, gx = np.gradient(box_blur(base, 2))
busy = np.hypot(gx, gy)
for SIDE in (384, 320, 256, 192, 128):
    ii = np.pad(inside.astype(np.float64).cumsum(0).cumsum(1), [(1, 0), (1, 0)])
    bb = np.pad(busy.astype(np.float64).cumsum(0).cumsum(1), [(1, 0), (1, 0)])
    win = lambda s: s[SIDE:, SIDE:] - s[:-SIDE, SIDE:] - s[SIDE:, :-SIDE] + s[:-SIDE, :-SIDE]
    full = win(ii) >= SIDE * SIDE - 0.5
    if full.any():
        score = np.where(full, win(bb), np.inf)
        py, px_ = np.unravel_index(int(np.argmin(score)), score.shape)
        break
else:
    raise SystemExit('нет чистого участка краски')
print('участок краски %d пикс в точке (%d, %d)' % (SIDE, px_, py))
crop = lambda a: a[py:py + SIDE, px_:px_ + SIDE]

# ---------- карты своей башни ----------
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
p, n, ao, edge, metal = POS[USED], NRM[USED], AO[USED], EDGE[USED], CLS[USED] > 0.5
print('текселей занято %.0f%%' % (USED.mean() * 100))


def noise3(q, cell, seed):
    """гладкий объёмный шум 0..1 по мировым координатам."""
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


def triplanar(patch, scale=1.0):
    """участок краски (зеркально замощённый) в трёх проекциях, в масштабе RHS."""
    m = patch.shape[0]
    mirror = lambda t: (m - 1 - np.abs((t % (2 * m - 2)) - (m - 1))).astype(np.int64)
    out = 0
    for axis, (a, b) in enumerate(((2, 1), (0, 2), (0, 1))):
        u = mirror(p[:, a] * RHS_PPM * scale + 37 * axis)
        v = mirror(-p[:, b] * RHS_PPM * scale + 91 * axis)
        s = patch[v, u]
        out = out + s * (weights[:, axis][:, None] if s.ndim == 2 else weights[:, axis])
    return out


smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
roofness = np.clip((n[:, 1] - 0.15) / 0.75, 0, 1)
sideness = np.clip(1 - np.abs(n[:, 1]) * 1.6, 0, 1)
fine = noise3(p, 0.012, 1) * 0.55 + noise3(p, 0.035, 2) * 0.45
mid = noise3(p, 0.09, 3) * 0.6 + noise3(p, 0.03, 4) * 0.4
big = noise3(p, 0.5, 5) * 0.65 + noise3(p, 0.17, 6) * 0.35
streak = noise3(p * np.array([1.0, 0.08, 1.0]), 0.022, 7) * 0.7 + noise3(p * np.array([1.0, 0.12, 1.0]), 0.07, 8) * 0.3

# слои, общие для раскрасок
shade = 1 - 0.62 * (1 - ao) ** 1.15
shade *= 1 - 0.55 * smooth(0.30, 0.05, ao)          # глубина стволов и щелей
wear_mask = smooth(0.012, 0.075, edge) * smooth(0.30, 0.62, mid * 0.5 + fine * 0.5) * smooth(0.35, 0.75, ao)
chips = smooth(0.035, 0.11, edge) * smooth(0.66, 0.78, fine) * smooth(0.5, 0.8, ao)
rim = smooth(0.006, 0.055, edge) * smooth(0.3, 0.7, ao)          # ровная светлая кромка, как запечённая у RHS
scuff = smooth(0.74, 0.86, noise3(p, 0.021, 9) * 0.6 + noise3(p, 0.007, 10) * 0.4) * smooth(0.55, 0.85, big) * smooth(0.6, 0.9, ao)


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


report = {}
for camo, suf in CAMOS.items():
    src = png('rhsusf_m1126_hull%s_co' % suf)
    patch = crop(src)
    lum = patch @ LUM
    blur = box_blur(lum, 14)
    grain = np.clip(lum / np.maximum(blur, 1), 0.6, 1.5)
    tint = box_blur(patch, 14)
    tint -= tint.reshape(-1, 3).mean(0)
    roof, side = stats[(camo, 'roof')], stats[(camo, 'side')]
    paint = side['median'] + (roof['median'] - side['median']) * roofness[:, None]
    wanted = (roof['std'] + side['std']) / 2
    amp = np.clip(wanted / roof['median'].mean() * 1.5, 0.08, 0.30)
    color = paint * (triplanar(grain) ** 1.0)[:, None] + triplanar(tint) * 0.75
    color *= (1 + (big - 0.5) * 2 * amp + (mid - 0.5) * amp)[:, None]
    gun = np.array([50, 51, 48], np.float32) * (0.8 + 0.4 * mid)[:, None]
    color = np.where(metal[:, None], gun, color)

    dirt_col = np.array(DIRT[camo], np.float32) * (0.8 + 0.4 * fine)[:, None]
    heavy = 1.0 if camo != 'od' else 1.55
    crevice = smooth(0.86, 0.35, ao) * (0.25 + 0.75 * smooth(0.3, 0.75, mid)) * 0.55
    dust = roofness * smooth(0.45, 0.85, big * 0.6 + mid * 0.4) * (0.16 if camo != 'od' else 0.42)
    runs = sideness * smooth(0.52, 0.80, streak) * (0.24 if camo != 'od' else 0.36)
    dirt_a = np.clip((crevice + dust + runs) * heavy, 0, 0.78)

    worn = np.minimum(roof['p88'] * 1.06 + 8, 235).astype(np.float32)
    primer = np.array([52, 46, 38], np.float32)
    wear_col = np.where(chips[:, None] > 0.35, primer, np.where(metal[:, None], np.array([112, 110, 104], np.float32), worn))
    wear_a = np.clip(np.maximum.reduce([wear_mask * 0.80, chips * 0.9, rim * 0.34, scuff * 0.45]), 0, 0.9)

    def compose(base_):
        c = base_ * shade[:, None]
        c = c + (dirt_col - c) * dirt_a[:, None]
        return c + (wear_col - c) * wear_a[:, None]

    # медиана открытой краски подгоняется под медиану краски RHS
    open_ = (ao > 0.82) & ~metal
    target = (roof['median'] + side['median']) / 2
    for _ in range(2):
        gain = target / np.maximum(np.median(compose(color)[open_], 0), 1)
        color = np.where(metal[:, None], color, color * gain)
    final = compose(color)
    got = np.median(final[open_], 0)
    report[camo] = {'target': target.round().tolist(), 'got': got.round().tolist(), 'std': round(float((final[open_] @ LUM).std()), 1),
                    'rhs_std': round(wanted, 1)}
    fill = np.clip(target, 0, 255)
    save('base_' + camo, to_image(color, fill))
    save('dirt_' + camo, np.dstack([to_image(dirt_col, DIRT[camo]), to_image(dirt_a * 255, 0)]), 'RGBA')
    save('wear_' + camo, np.dstack([to_image(wear_col, worn), to_image(wear_a * 255, 0)]), 'RGBA')
    name = 'ach_st_turret_%s_co' % camo
    paa(name, save(name, to_image(final, fill)))
save('shade', to_image(shade * 255, 255))

# ---------- нормали, блеск, затенение, тепловизор ----------
nq = crop(png('rhsusf_m1126_hull_nohq'))[..., :2] / 127.5 - 1
nq -= nq.reshape(-1, 2).mean(0)
grain_n = triplanar(nq.astype(np.float32))
tn = TAN[USED] * 2 - 1
# на совпадающих гранях соприкасающихся тел запекание даёт «вывернутую» нормаль — там ровная
broken = tn[:, 2] < 0.45
tn[broken] = (0, 0, 1)
print('нормалей заменено ровными %.2f%%' % (broken.mean() * 100))
tn[:, :2] += grain_n * 0.7
tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-4)
paa('ach_st_turret_nohq', save('ach_st_turret_nohq', to_image((tn + 1) * 127.5, (127.5, 127.5, 255))))
dirt_any = np.clip(smooth(0.86, 0.35, ao) * 0.6 + roofness * smooth(0.45, 0.85, big) * 0.3, 0, 1)
spec = np.where(metal, 95, 52 + (fine - 0.5) * 26) + wear_mask * 55 - dirt_any * 26
gloss = np.where(metal, 108, 78 + (mid - 0.5) * 10) + wear_mask * 14 - dirt_any * 10
full = np.full(len(p), 255, np.float32)
paa('ach_st_turret_smdi', save('ach_st_turret_smdi', to_image(np.stack([full, spec, gloss], 1), (255, 55, 78))))
shadow = 255 * (0.14 + 0.86 * ao ** 1.8)
paa('ach_st_turret_as', save('ach_st_turret_as', to_image(np.stack([full, shadow, full], 1), (255, 200, 255))))
heat = 27 - (1 - ao) * 10
ti = np.dstack([to_image(np.stack([full, heat, full * 0], 1), (255, 27, 0)), np.zeros((SIZE, SIZE))])
paa('ach_st_turret_ti_ca', save('ach_st_turret_ti_ca', ti, 'RGBA'))

# слой развёртки для PSD
uv = json.load(open(os.path.join(maps, 'uv.json')))
wire = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(wire)
for f in uv['faces']:
    pts = [(u * SIZE, v * SIZE) for u, v in f]
    d.line(pts + [pts[0]], fill=(255, 40, 200, 200), width=1)
wire.save(os.path.join(work, 'uv.png'))
report['density'] = uv['density']
report['rhs_density'] = RHS_PPM
json.dump(report, open(os.path.join(work, 'report.json'), 'w'), indent=1)
print(json.dumps(report, ensure_ascii=False))
