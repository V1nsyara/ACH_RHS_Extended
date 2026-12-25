# Проверки этапа 4 по файлам. python -I stage4_check.py <avenger> <tmp> -> <tmp>/s4/check.json
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

avenger, tmp = sys.argv[1:3]
models, data = os.path.join(avenger, 'models'), os.path.join(avenger, 'data')
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
SIZE = A['size']
Image.MAX_IMAGE_PIXELS = None


def read(path):
    """OBJ -> vt, {объект: [(материал, [(v, vt, vn)])]}, строки геометрии без UV."""
    vt, groups, name, mtl, geom = [], {}, '', '', []
    for line in open(path, encoding='utf-8').read().split('\n'):
        if line.startswith('vt '):
            vt.append([float(a) for a in line.split()[1:3]])
            continue
        if line.startswith('o '):
            name = line[2:].strip()
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif line.startswith('f '):
            c = [[int(i) - 1 if i else -1 for i in s.split('/')] for s in line.split()[1:]]
            groups.setdefault(name, []).append((mtl, c))
            geom.append(' '.join('%d/%d' % (x[0], x[-1]) for x in c))
            continue
        geom.append(line)
    return np.array(vt), groups, geom


R = {}
_, _, source = read(os.path.join(models, 'turret', 'turret.obj'))
vt, own, mine = read(os.path.join(models, 'uv', 'turret.obj'))
R['геометрия башни не изменилась (добавлены только UV)'] = source == mine
R['граней башни без UV'] = sum(any(c[1] < 0 for c in f) for faces in own.values() for _, f in faces)
R['вершин UV башни вне квадрата'] = int(((vt < -1e-5) | (vt > 1 + 1e-5)).any(1).sum())

hvt, hull, _ = read(os.path.join(tmp, 's4', 'res1.obj'))
ours = [f for faces in hull.values() for mtl, f in faces if mtl.startswith('ach_hmmwv_av')]
R['своих граней корпуса (res 1)'] = len(ours)
R['своих граней корпуса без UV или вне квадрата'] = sum(
    any(c[1] < 0 or (hvt[c[1]] < -1e-5).any() or (hvt[c[1]] > 1 + 1e-5).any() for c in f) for f in ours)

# наложения: тела башни (кроме копий, фонаря и скрытых граней) и карты корпуса не должны занимать одни тексели
count = np.zeros((SIZE, SIZE), np.uint8)


def claim(polys):
    if not polys:
        return
    pts = np.array([q for p in polys for q in p])
    lo = np.maximum(np.floor(pts.min(0)).astype(int) - 2, 0)
    hi = np.minimum(np.ceil(pts.max(0)).astype(int) + 3, SIZE)
    img = Image.new('L', (int(hi[0] - lo[0]), int(hi[1] - lo[1])), 0)
    d = ImageDraw.Draw(img)
    for p in polys:
        d.polygon([(x - lo[0], y - lo[1]) for x, y in p], fill=1, outline=1)
    count[lo[1]:hi[1], lo[0]:hi[0]] += np.asarray(img.filter(ImageFilter.MinFilter(3)), np.uint8)   # без кромки в 1 тексель


px = lambda uv: (float(uv[0]) * SIZE, (1 - float(uv[1])) * SIZE)
for name, faces in own.items():
    if name in A['copy'] or name in A['window']:
        continue
    hidden = set(A['hidden'].get(name, ()))
    claim([[px(vt[c[1]]) for c in f] for i, (_, f) in enumerate(faces) if i not in hidden])
layout = json.load(open(os.path.join(models, 'uv', 'hull_uv.json')))
charts = {}
for f in json.load(open(os.path.join(tmp, 'hull_faces.json'), encoding='utf-8'))['faces']:
    t = np.c_[np.array(f['ab']), np.ones(len(f['ab']))] @ np.array(layout[f['key']]).reshape(2, 3).T
    charts.setdefault(f['key'], []).append([px(q) for q in t])
for polys in charts.values():
    claim(polys)
R['тексели под двумя телами, % занятых'] = round(float((count > 1).sum() / max((count > 0).sum(), 1) * 100), 3)
R['занято атласа по треугольникам, %'] = round(float((count > 0).mean() * 100), 1)

sizes = {}
for n in ('wdl_co', 'des_co', 'nohq', 'smdi', 'as', 'ti_ca'):
    head = open(os.path.join(data, 'ach_hmmwv_av_%s.paa' % n), 'rb').read(2)
    png = Image.open(os.path.join(tmp, 'tex', 'ach_hmmwv_av_%s.png' % n))
    sizes[n] = '%dx%d %s' % (png.size[0], png.size[1], {b'\x01\xff': 'DXT1', b'\x05\xff': 'DXT5'}.get(head, head.hex()))
R['PAA'] = sizes
missing = []
for n in ('', '_damage', '_destruct', '_glass', '_glass_damage', '_glass_destruct'):
    text = open(os.path.join(data, 'ach_hmmwv_av%s.rvmat' % n), encoding='utf-8').read()
    for ref in text.split('"'):
        if ref.lower().startswith('ach_hmmwv\\data\\') and not os.path.isfile(os.path.join(data, ref.split('\\')[-1])):
            missing.append(ref)
R['ссылки rvmat на отсутствующие свои файлы'] = sorted(set(missing))
psd = os.path.join(tmp, 'psdcheck')
if os.path.isdir(psd):
    for s in ('wdl', 'des'):
        a = np.asarray(Image.open(os.path.join(psd, 'psd_%s.png' % s)).convert('RGB'), np.int16)
        b = np.asarray(Image.open(os.path.join(tmp, 'tex', 'ach_hmmwv_av_%s_co.png' % s)).convert('RGB'), np.int16)
        R['PSD против PNG %s: среднее / макс' % s] = [round(float(np.abs(a - b).mean()), 3), int(np.abs(a - b).max())]
R['цвет (цель RHS / получено)'] = json.load(open(os.path.join(tmp, 'tex', 'report.json'), encoding='utf-8'))
json.dump(R, open(os.path.join(tmp, 's4', 'check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in R.items():
    if k != 'цвет (цель RHS / получено)':
        print('%s: %s' % (k, v))
