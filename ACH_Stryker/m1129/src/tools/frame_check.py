# Рамка проёма на атласах RHS: какие пиксели видны на её гранях в каждом видимом LOD и во всех окрасках.
# Сравнение с наружной крышей исходной модели RHS на том же атласе: медиана краски близка, разброс яркости и наклон
# нормали не больше, чем у самой крыши.
# python frame_check.py <tmp> <выход frame.json>   (нужны <tmp>/s1/hull.p3d, <tmp>/s1/rhs/res1.obj, PNG RHS в <tmp>/rhspng)
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

tmp, out = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
MLOD_OBJ = os.path.join(HERE, '..', '..', '..', 'src', 'tools', 'mlod_obj.js')
IMAGE_TO_PAA = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
LODS = ('res 1', 'res 2', 'res 3', 'View Gunner', 'View Pilot', 'View Cargo')
HEIGHTS = (2.128, 2.095, 2.075, 2.035)
CAMOS = (('wd', ''), ('d', '_d'), ('od', '_od'))
LUM = np.array([0.299, 0.587, 0.114])
IMG = {}


def image(name):
    if name not in IMG:
        IMG[name] = np.asarray(Image.open(os.path.join(tmp, 'rhspng', name + '.png')).convert('RGB'), np.float32)
    return IMG[name]


def normal_map(stem):
    path = os.path.join(tmp, 'rhspng', stem + '_nohq.png')
    if not os.path.isfile(path):
        subprocess.run([IMAGE_TO_PAA, os.path.join(tmp, 'pbo_stryker', 'data', stem + '_nohq.paa'), path], check=True, capture_output=True)
    return image(stem + '_nohq')


def parse(obj):
    """грани OBJ из mlod_obj.js: (путь текстуры, вершины, нормаль, UV)."""
    textures = json.load(open(obj[:-4] + '.textures.json', encoding='utf-8'))
    v, vt, vn, mtl = [], [], [], ''
    for line in open(obj, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('vt'):
            vt.append([float(a) for a in line.split()[1:3]])
        elif line.startswith('vn'):
            vn.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('usemtl '):
            mtl = textures.get(line[7:].strip(), '').lower()
        elif line.startswith('f '):
            c = [[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]]
            yield mtl, np.array([v[i[0]] for i in c]), np.mean([vn[i[2]] for i in c], 0), np.array([vt[i[1]] for i in c])


def measure(path, polys):
    base = os.path.splitext(path.replace(chr(92), '/').split('/')[-1])[0]
    stem = base[:-3]                                       # без _co
    m = Image.new('L', (4096, 4096), 0)
    d = ImageDraw.Draw(m)
    for uv in polys:
        U = np.stack([uv[:, 0] % 1, (1 - uv[:, 1]) % 1], 1) * 4096
        if np.ptp(U, 0).max() <= 2048:
            d.polygon([tuple(q) for q in U], fill=255)
    m = np.asarray(m) > 0
    row = {'faces': len(polys), 'texels': int(m.sum())}
    for camo, suf in CAMOS:
        px = image(stem + suf + '_co')[m]
        row[camo] = {'median': np.median(px, 0).round().tolist(), 'std': round(float((px @ LUM).std()), 1)}
    tilt = np.hypot(*(normal_map(stem)[m][:, :2] / 127.5 - 1).T)
    row['nohq_tilt_p99'] = round(float(np.percentile(tilt, 99)), 3)
    return base, row


roof = {}
for path, P, N, uv in parse(os.path.join(tmp, 's1', 'rhs', 'res1.obj')):
    if (('m1126_hull_co' in path or 'm1126_slat_co' in path) and N[1] > 0.9 and P[:, 1].min() > 1.80 and P[:, 1].max() < 2.25
            and P[:, 2].max() < 0.6 and abs(P[:, 0]).max() < 1.30):
        roof.setdefault(path, []).append(uv)
ROOF = dict(measure(path, polys) for path, polys in roof.items())

R = {'ok': True, 'roof_rhs': ROOF, 'lods': {}}
for lod in LODS:
    obj = os.path.join(tmp, 'frame_lods', lod.replace(' ', '_') + '.obj')
    subprocess.run(['node', MLOD_OBJ, os.path.join(tmp, 's1', 'hull.p3d'), lod, obj], check=True, capture_output=True)
    faces = {}
    for path, P, N, uv in parse(obj):
        if all(min(abs(y - h) for h in HEIGHTS) < 1e-4 for y in P[:, 1]):
            faces.setdefault(path, []).append(uv)
    rows = {}
    for path, polys in faces.items():
        base, row = measure(path, polys)
        ref = ROOF[base]
        row['delta_to_roof'] = {c: int(np.abs(np.subtract(row[c]['median'], ref[c]['median'])).max()) for c, _ in CAMOS}
        row['ok'] = (max(row['delta_to_roof'].values()) <= 10 and all(row[c]['std'] <= ref[c]['std'] for c, _ in CAMOS)
                     and row['nohq_tilt_p99'] <= ref['nohq_tilt_p99'] + 0.02)
        R['ok'] = R['ok'] and row['ok']
        rows[base] = row
        print('%-12s %-20s %s | нормаль %.3f (крыша %.3f) %s' % (lod, base, ' | '.join(
            '%s %s Δ%d разброс %.1f/%.1f' % (c, [int(x) for x in row[c]['median']], row['delta_to_roof'][c], row[c]['std'], ref[c]['std'])
            for c, _ in CAMOS), row['nohq_tilt_p99'], ref['nohq_tilt_p99'], 'ok' if row['ok'] else 'НЕТ'))
    R['lods'][lod] = rows
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ИТОГ:', 'рамка ровная во всех LOD' if R['ok'] else 'есть неровные участки')
