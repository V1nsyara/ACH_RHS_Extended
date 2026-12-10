# Текстуры Arma из экспорта Broken Arrow.
# python mgs_textures.py <src/source> <addons/ACH_Stryker/data> <рабочая папка PNG>
#
# Схемы корпуса (camo1) и навесной брони (camo2): green, woodland, tan и *_dirt.
# Цвета краски приведены к эталону RHS / Lurker1011 (замер 2026-11-30 по m1126_hull_co и m1296_hull_co):
#   зелёный (70, 74, 61), песочный (148, 134, 114) в медиане окрашенных пикселей.
# _nohq: нормали игры с инвертированным зелёным. _smdi и _as — из маски (A гладкость, G затенение).
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
GREEN = np.array([70, 74, 61], float)
TAN = np.array([150, 134, 112], float)
MUD = {'green': np.array([96, 80, 58], float), 'woodland': np.array([96, 80, 58], float), 'tan': np.array([112, 91, 68], float)}

src, data, work = sys.argv[1:4]
tex = os.path.join(src, 'textures')
os.makedirs(data, exist_ok=True)
os.makedirs(work, exist_ok=True)


def load(name, mode='RGB'):
    return np.array(Image.open(os.path.join(tex, name)).convert(mode), float)


def save(name, arr):
    png = os.path.join(work, name + '.png')
    Image.fromarray(np.clip(arr + 0.5, 0, 255).astype(np.uint8)).save(png)
    out = os.path.join(data, name + '.paa')
    subprocess.run([TOOL, png, out], check=True, capture_output=True)
    print(name, os.path.getsize(out) // 1024, 'KB')


def paint_mask(base, others):
    """Окраска = пиксели, которые различаются между раскрасками игры (ржавчина, резина, стёкла, надписи общие)."""
    diff = np.zeros(base.shape[:2])
    for o in others:
        diff = np.maximum(diff, np.abs(o - base).max(2))
    m = np.clip((diff - 14) / 22, 0, 1)
    sat = base.max(2) - base.min(2)
    # потёртости внутри панелей одинаковы во всех раскрасках и выпадают из маски: на песочном они были сине-серой
    # крапинкой. Маска «закрывается» (расширение, затем сжатие); чёрное и яркие цветные метки не красятся
    closed = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(9))
    m = np.maximum(m, np.array(closed, float) / 255)
    lum = base @ [0.299, 0.587, 0.114]
    return m * np.clip((95 - sat) / 30, 0, 1) * np.clip((lum - 14) / 14, 0, 1)


def recolor(base, mask, target, contrast=0.8):
    """Краска нового цвета с сохранением деталей: цвет * (яркость пикселя / медиана краски) ^ contrast."""
    lum = base @ [0.299, 0.587, 0.114]
    med = np.median(lum[mask > 0.8])
    ratio = np.clip(lum / med, 0.35, 2.2)[..., None] ** contrast
    painted = target * ratio
    gain = np.clip((target @ [0.299, 0.587, 0.114]) / med, 1.0, 1.35)
    rest = np.clip(base * gain, 0, 255)                     # неокрашенное чуть светлее, чтобы не проваливалось
    return painted * mask[..., None] + rest * (1 - mask[..., None])


def position_maps(objects, size):
    """Высота (м) и «смотрит вверх» для каждого тексела — по треугольникам с этой текстурой."""
    height = Image.new('F', (size, size), 3.0)
    up = Image.new('F', (size, size), 0.0)
    dh, du = ImageDraw.Draw(height), ImageDraw.Draw(up)
    for obj, want in objects:
        v, vt, vn, mtl = [], [], [], ''
        for line in open(os.path.join(src, 'obj', obj), encoding='utf-8'):
            p = line.split()
            if not p:
                continue
            if p[0] == 'v':
                v.append([float(a) for a in p[1:4]])
            elif p[0] == 'vt':
                vt.append([float(a) for a in p[1:3]])
            elif p[0] == 'vn':
                vn.append([float(a) for a in p[1:4]])
            elif p[0] == 'o':
                lod = line.split('|')[1]
            elif p[0] == 'usemtl':
                mtl = p[1]
            elif p[0] == 'f' and lod == '01' and want(mtl):
                c = [[int(i) - 1 for i in a.split('/')] for a in p[1:]]
                poly = [(vt[i[1]][0] % 1 * size, (1 - vt[i[1]][1] % 1) * size) for i in c]
                dh.polygon(poly, fill=float(np.mean([v[i[0]][1] for i in c])))
                du.polygon(poly, fill=float(np.mean([vn[i[2]][1] for i in c])))
    return np.array(height), np.array(up)


def tyre_mask(size, rim=0.37):
    """Тексели шин: грани дисков колёс (кости LR00x / RR00x) дальше rim метров от оси. Резину не красить."""
    v, faces, on = [], {}, None
    vt = []
    for line in open(os.path.join(src, 'obj', 'hull.obj'), encoding='utf-8'):
        p = line.split()
        if not p:
            continue
        if p[0] == 'v':
            v.append([float(a) for a in p[1:4]])
        elif p[0] == 'vt':
            vt.append([float(a) for a in p[1:3]])
        elif p[0] == 'o':
            _, lod, _, bone = line.strip()[2:].split('|')[:4]
            on = bone if lod == '01' and bone[:2] in ('LR', 'RR') else None
        elif p[0] == 'f' and on:
            faces.setdefault(on, []).append([[int(i) - 1 for i in a.split('/')] for a in p[1:]])
    img = Image.new('L', (size, size), 0)
    dr = ImageDraw.Draw(img)
    for tris in faces.values():
        pts = np.array([v[c[0]] for f in tris for c in f])
        axle = (pts.min(0) + pts.max(0)) / 2
        for f in tris:
            centre = np.mean([v[c[0]] for c in f], 0)
            if np.hypot(*(centre - axle)[1:]) > rim:
                poly = [(vt[c[1]][0] % 1 * size, (1 - vt[c[1]][1] % 1) * size) for c in f]
                dr.polygon(poly, fill=255, outline=255)
    return np.array(img, float) / 255


def noise(size, cell, seed):
    rng = np.random.default_rng(seed)
    small = Image.fromarray((rng.random((size // cell, size // cell)) * 255).astype(np.uint8))
    return np.array(small.resize((size, size), Image.Resampling.BICUBIC), float) / 255


def dirt(img, height, up, mud):
    n = img.shape[0]
    a = noise(n, 64, 1) * 0.5 + noise(n, 16, 2) * 0.3 + noise(n, 4, 3) * 0.2
    b = noise(n, 128, 4) * 0.6 + noise(n, 8, 5) * 0.4
    low = np.clip((1.55 - height) / 0.95, 0, 1)                   # низ корпуса и брызги от колёс
    splash = np.clip((low * 1.25 + (a - 0.55) * 1.6) * (low > 0), 0, 1)
    dust = np.clip(up, 0, 1) * np.clip((b - 0.35) * 1.4, 0, 1) * 0.55
    k = np.clip(splash * 0.85 + dust + (a - 0.72).clip(0) * 0.9, 0, 0.9)[..., None]
    shade = (0.82 + 0.36 * noise(n, 8, 6))[..., None]
    return img * (1 - k) + mud * shade * k


# ---- цвет ------------------------------------------------------------------------------------------------------------
PARTS = {
    'mgs': ('US_STRYKER_MGS_%s_BaseMap.png', ['2', '3', '4.1', '4.6', '7'],
            [('hull.obj', lambda m: 'MGS' in m), ('turret_m2.obj', lambda m: 'MGS' in m)]),
    'armor': ('US_STRYKER_%s_Armor_BaseMap.png', ['2', '3', '4.1', '4.6', '7'],
              [('hull.obj', lambda m: 'Armor' in m)]),
}
for part, (pattern, variants, objs) in PARTS.items():
    green_src, wood_src = load(pattern % '1'), load(pattern % '2')
    mask = paint_mask(green_src, [load(pattern % v) for v in variants])
    Image.fromarray((mask * 255).astype(np.uint8)).save(os.path.join(work, part + '_paintmask.png'))
    lum = green_src @ [0.299, 0.587, 0.114]
    gain = (GREEN @ [0.299, 0.587, 0.114]) / np.median(lum[mask > 0.8])
    tyres = tyre_mask(green_src.shape[0])[..., None] if part == 'mgs' else 0
    if part == 'mgs':
        mask = mask * (1 - tyres[..., 0])
    schemes = {'green': recolor(green_src, mask, GREEN),
               'woodland': np.clip(wood_src * np.clip(gain, 1.0, 1.45), 0, 255),   # те же пятна, яркость как у зелёной
               'tan': recolor(green_src, mask, TAN, 0.5)}      # на светлой краске разводы износа читаются как грязь
    if part == 'mgs':                                       # резина шин во всех схемах — как в игре
        schemes = {k: img * (1 - tyres) + green_src * tyres for k, img in schemes.items()}
        print('шины: %.1f%% текстуры' % (tyres.mean() * 100))
    # 2026-11-30, тест в игре («мультяшно»): у RHS перепад яркости краски вдвое больше (Lstd 25 против 13).
    # Затенение из маски игры (G) вносится в цвет, поверх — крупные пятна выцветания; медиана краски сохраняется
    ao_file = {'mgs': 'US_STRYKER_MGS_Mask.png', 'armor': 'US_STRYKER_Armor_M_MaskMap.png'}[part]
    ao = np.array(Image.open(os.path.join(tex, ao_file)).convert('RGBA').resize(green_src.shape[1::-1]), float)[..., 1] / 255
    n = green_src.shape[0]
    blotch = 0.86 + 0.28 * (noise(n, 96, 11) * 0.65 + noise(n, 24, 12) * 0.35)
    shade = ((0.42 + 0.58 * ao ** 1.3) * blotch)[..., None]
    # тёмной краске нужен более сильный перепад, чтобы выйти на RHS (зелёный Lstd 25, песочный 24)
    strength = {'green': 1.7, 'woodland': 1.4, 'tan': 1.0}
    for k, img in schemes.items():
        graded = img * np.clip(1 + (shade - 1) * strength[k], 0.15, 1.6)
        fix = np.median(img[mask > 0.8], 0) / np.median(graded[mask > 0.8], 0)
        schemes[k] = np.clip(graded * fix, 0, 255)
    height, up = position_maps(objs, green_src.shape[0])
    for name, img in schemes.items():
        save('ach_st_%s_%s_co' % (part, name), img)
        save('ach_st_%s_%s_dirt_co' % (part, name), dirt(img, height, up, MUD[name]))
    print(part, 'окрашено %.0f%%, медиана зелёной краски' % (mask.mean() * 100),
          np.median(schemes['green'][mask > 0.8], 0).round())

# ---- нормали, блеск, затенение ---------------------------------------------------------------------------------------
MAPS = {'mgs': ('US_STRYKER_MGS_Normal.png', 'US_STRYKER_MGS_Mask.png'),
        'armor': ('US_STRYKER_Armor_M_Normal.png', 'US_STRYKER_Armor_M_MaskMap.png'),
        'm2': ('Browning_M2_Normal.png', 'Browning_M2_MaskMap.png'),
        'm240': ('m240l mmg_M240L_Normal.png', 'm240l mmg_M240L_MaskMap.png'),
        'mk19': ('mk_19_mk20_Normal.png', 'mk_19_mk20_MaskMap.png')}
for part, (nf, mf) in MAPS.items():
    n = load(nf)
    n[..., 1] = 255 - n[..., 1]                              # OpenGL -> DirectX
    save('ach_st_%s_nohq' % part, n)
    m = load(mf, 'RGBA')
    ao, smooth = m[..., 1] / 255, m[..., 3] / 255
    full = np.full(ao.shape, 255.0)
    save('ach_st_%s_smdi' % part, np.stack([full, 255 * (0.08 + 0.28 * smooth), 255 * (0.15 + 0.5 * smooth)], -1))
    # у RHS в _as среднее G около 0,63; у игры AO светлее (0,8), поэтому квадрат
    save('ach_st_%s_as' % part, np.stack([full, 255 * (0.12 + 0.88 * ao ** 2), full], -1))
for part, base in (('m2', 'Browning_M2_BaseMap.png'), ('m240', 'm240l mmg_M240L_BaseMap.png'), ('mk19', 'mk_19_mk20_BaseMap.png')):
    save('ach_st_%s_co' % part, load(base))
glass = np.zeros((64, 64, 4))
glass[:] = (28, 52, 50, 160)
save('ach_st_glass_ca', glass)
