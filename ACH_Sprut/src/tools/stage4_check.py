# Этап 4: проверки развёртки, текстур, материалов и PSD.
# python stage4_check.py <ACH_Sprut> <рабочая папка stage4_run.sh> <выход.json>
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

root, work, out = sys.argv[1:4]
J = lambda *a: os.path.join(*a)
models, data = J(root, 'src', 'models'), J(root, 'addons', 'ACH_Sprut', 'data')
rhs, tex, back = J(work, 'rhs'), J(work, 'tex'), J(work, 'paaback')
os.makedirs(back, exist_ok=True)
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
LUM = np.array([0.299, 0.587, 0.114], np.float32)
R, bad = {}, []


def check(name, ok, value):
    R[name] = {'ok': bool(ok), 'value': value}
    print('%-4s %-34s %s' % ('ok' if ok else 'НЕТ', name, json.dumps(value, ensure_ascii=False)))
    if not ok:
        bad.append(name)


load = lambda p, mode='RGB': np.asarray(Image.open(p).convert(mode), np.float32)

# ---------- геометрия и развёртка ----------
geometry = lambda p: [l if not l.startswith('f ') else 'f ' + ' '.join(c.split('/')[0] + '/' + c.split('/')[-1] for c in l.split()[1:])
                      for l in open(p, encoding='utf-8').read().split('\n') if not l.startswith('vt ')]
source, unwrapped = J(models, 'own.obj'), J(models, 'uv', 'own.obj')
check('к геометрии добавлены только UV', geometry(source) == geometry(unwrapped), {'строк': len(geometry(source))})
check('геометрия = этап 3 (details.py)', geometry(source) == geometry(J(work, 'new.obj')), {})
A = json.load(open(J(models, 'uv', 'atlas.json'), encoding='utf-8'))
check('граней без развёртки и вне квадрата', not A['flat_uv'] and not A['outside'], {'тел': len(A['flat_uv']), 'вершин': A['outside']})
check('копии одного класса', all(A['class'][a] == A['class'][b] for a, b in A['copy'].items()), {'копий': len(A['copy'])})

vt, cur, faces = [], '', {}
for line in open(unwrapped, encoding='utf-8'):
    if line.startswith('vt '):
        vt.append([float(a) for a in line.split()[1:3]])
    elif line.startswith('o '):
        cur = line[2:].strip()
    elif line.startswith('f '):
        faces.setdefault(cur, []).append([int(c.split('/')[1]) - 1 for c in line.split()[1:]])
SIZE = A['size']
count = np.zeros((SIZE, SIZE), np.uint8)
for name, fs in faces.items():
    if name in A['copy']:
        continue
    pts = [[(vt[i][0] * SIZE, (1 - vt[i][1]) * SIZE) for i in f] for f in fs]
    xy = np.array([p for f in pts for p in f])
    x0, y0 = np.floor(xy.min(0)).astype(int) - 1
    x1, y1 = np.ceil(xy.max(0)).astype(int) + 2
    im = Image.new('L', (x1 - x0, y1 - y0), 0)
    d = ImageDraw.Draw(im)
    for f in pts:
        d.polygon([(x - x0, y - y0) for x, y in f], fill=1)
    m = ndimage.binary_erosion(np.asarray(im) > 0)               # общие кромки соседних тел не считаются
    yy, xx = np.nonzero(m)
    yy, xx = yy + y0, xx + x0
    keep = (yy >= 0) & (yy < SIZE) & (xx >= 0) & (xx < SIZE)
    count[yy[keep], xx[keep]] += 1
over = int((count > 1).sum())
check('ненамеренные наложения островов', over <= 40, {'текселей': over})
R['развёртка'] = {'плотность пикс/м': round(A['density_plain']), 'все тела м2': round(A['area'], 1), 'образцы м2': round(A['area_unique'], 1),
                  'заполнение %': round(A['fill'] * 100)}

# ---------- PAA ----------
sizes = {}
for suffix in ('co', 'nohq', 'smdi', 'as', 'ti_ca', 'turret_co'):
    name = 'ach_sprut_' + suffix
    png = J(back, name + '.png')
    subprocess.run([TOOL, J(data, name + '.paa'), png], check=True, capture_output=True)
    sizes[suffix] = list(Image.open(png).size)
check('PAA и размеры', all(v == ([2048, 2048] if k == 'turret_co' else [SIZE, SIZE]) for k, v in sizes.items()), sizes)

report = json.load(open(J(tex, 'report.json')))
POS_N = np.linalg.norm(np.load(J(work, 'maps', 'nrm.npy')).astype(np.float32), axis=2) > 0.5
ao = np.asarray(Image.fromarray(np.load(J(work, 'maps', 'ao.npy'))[..., 0].astype(np.float32), mode='F').resize((SIZE, SIZE), Image.BILINEAR))
oid = np.load(J(work, 'maps', 'oid.npy')).astype(int)
painted = np.array([A['class'][n] == 'paint' for n in A['parts']])
open_ = POS_N & (ao > 0.80) & painted[np.clip(oid, 0, len(painted) - 1)]
got = np.median(load(J(back, 'ach_sprut_co.png'))[open_], 0)
target = np.array(report['paint']['target'])
check('цвет краски = медиана краски донора', np.abs(got - target).max() <= 2.5,
      {'своё (PAA)': got.round(1).tolist(), 'донор': target.tolist(), 'разброс яркости своё/донор': [report['paint']['std'], report['paint']['donor_std']]})

orig, mine = load(J(rhs, 'sprut_turret_co.png')), load(J(back, 'ach_sprut_turret_co.png'))
cover = np.asarray(Image.open(J(tex, 'sprut_turret_patch.png')))[..., 3] > 0
away = ~ndimage.binary_dilation(cover, iterations=6)
diff = np.abs(mine - orig)[away]
check('краска башни вне заплаток = RHS', diff.mean() < 1.5, {'среднее расхождение': round(float(diff.mean()), 2), 'p99': round(float(np.percentile(diff, 99)), 1),
                                                              'заплатки % площади': round(float(cover.mean()) * 100, 2)})
clean = json.load(open(J(tex, 'turret_clean.json')))
R['тени донора'] = {k: clean[k] for k in ('mortars', 'box') if k in clean}


def green(p, mask=None):
    """зелёный вниз (DirectX): производные nx по x и ny по y вверх коррелируют отрицательно."""
    a = load(p)[..., :2] / 127.5 - 1
    nx, ny = ndimage.gaussian_filter(a[..., 0], 1), ndimage.gaussian_filter(a[..., 1], 1)
    dx, dy = np.gradient(nx, axis=1), -np.gradient(ny, axis=0)
    m = (np.abs(dx) > 0.03) & (np.abs(dy) > 0.03) & (np.abs(dx) < 0.5) & (np.abs(dy) < 0.5)   # только скругления в обе стороны
    if mask is not None:
        m &= ndimage.binary_erosion(mask, iterations=3)
    return float(np.corrcoef(dx[m], dy[m])[0, 1])


mine_g, donor_g = green(J(back, 'ach_sprut_nohq.png'), POS_N), green(J(rhs, 'sprut_hull_nohq.png'))
check('_nohq: зелёный вниз, как у донора', mine_g < -0.08 and donor_g < -0.08, {'своя': round(mine_g, 3), 'донор': round(donor_g, 3)})

# ---------- материалы ----------
missing, glow = [], []
rvmats = sorted(f for f in os.listdir(data) if f.endswith('.rvmat'))
for f in rvmats:
    t = open(J(data, f), encoding='utf-8').read()
    for ref in re.findall(r'texture = "([^"]+)"', t):
        if ref.lower().startswith('ach_sprut\\') and not os.path.exists(J(root, 'addons', ref)):
            missing.append((f, ref))
    if not re.search(r'emmisive\[\] = \{0, 0, 0,', t):
        glow.append(f)
check('материалы: файлы на месте, свечения нет', not missing and not glow and len(rvmats) == 6, {'rvmat': rvmats, 'нет файлов': missing, 'светятся': glow})
M = json.load(open(J(models, 'uv', 'materials.json'), encoding='utf-8'))
check('материал назначен каждому телу', set(M['body']) == set(faces), {'тел': len(faces)})

# ---------- PSD ----------
for tag, ref in (('atlas', J(tex, 'ach_sprut_co.png')), ('turret', J(tex, 'sprut_turret_clean.png'))):
    d = np.abs(load(J(work, 'psdcheck', 'psd_%s.png' % tag)) - load(ref))
    if tag == 'atlas':
        d = d[POS_N]
    check('PSD сведён = PNG (%s)' % tag, d.mean() < 1.0, {'среднее': round(float(d.mean()), 2), 'p99': round(float(np.percentile(d, 99)), 1)})

# ---------- ничего из образца ----------
src = J(root, 'src', 'source', 'textures')
used = {os.path.getsize(J(data, f)) for f in os.listdir(data)}
check('в data нет файлов образца', not any(os.path.getsize(J(src, f)) in used for f in os.listdir(src)), {'файлов в data': len(os.listdir(data))})
R['тепловизор'] = report['ti']
R['блеск'] = report['smdi']
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('не прошло:', bad if bad else 'ничего')
sys.exit(1 if bad else 0)
