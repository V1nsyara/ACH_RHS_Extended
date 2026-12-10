# Этап 4: проверки развёртки, текстур, материалов и PSD.
# python stage4_check.py <src/models> <карты> <PNG слоёв> <../addons/ACH_Stryker/data> <PNG RHS> <проверочные PNG из PSD>
#   <временная папка для PNG из PAA> <выход check.json>
import glob, json, os, re, subprocess, sys
import numpy as np
from PIL import Image

models, maps, tex, data, rhs, psd, work, out = sys.argv[1:9]
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender', 'textures'))
import classes as CL

LUM = np.array([0.299, 0.587, 0.114])
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
SIZE = A['size']
SOURCE = {'mortar': 'mortar/mortar.obj', 'roof': 'details/roof.obj', 'stowage': 'details/stowage.obj'}
R = {'ok': True}


def verdict(key, ok, value):
    R[key] = {'ok': bool(ok), 'value': value}
    R['ok'] = R['ok'] and bool(ok)
    print('%-22s %s  %s' % (key, 'ok' if ok else 'НЕ ПРОЙДЕНО', json.dumps(value, ensure_ascii=False)[:400]))


def read(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    v, vt, vn, objs = [], [], [], {}
    cur = None
    for line in lines:
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('vt '):
            vt.append([float(a) for a in line.split()[1:3]])
        elif line.startswith('vn '):
            vn.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            cur = line[2:].strip()
            objs[cur] = []
        elif line.startswith('f '):
            objs[cur].append([c.split('/') for c in line.split()[1:]])
    return lines, np.array(v), np.array(vt), np.array(vn), objs


# ---------- геометрия не менялась, кости и имена те же ----------
changed, names_src, names_uv = [], [], []
strip = lambda lines: [' '.join(['f'] + [c.split('/')[0] + '//' + c.split('/')[-1] for c in l.split()[1:]]) if l.startswith('f ') else l
                       for l in lines if l and not l.startswith('vt ')]
UV = {}
for f, rel in SOURCE.items():
    src = open(os.path.join(models, rel), encoding='utf-8').read().split('\n')
    UV[f] = read(os.path.join(models, 'uv', f + '.obj'))
    if strip(src) != strip(UV[f][0]):
        changed.append(f)
    names_src += [l[2:].strip() for l in src if l.startswith('o ')]
    names_uv += list(UV[f][4])
verdict('geometry_unchanged', not changed and names_src == names_uv, {'changed': changed, 'bodies': len(names_uv)})

# ---------- все грани развёрнуты, нормали не вывернуты ----------
no_uv, flat_uv, inverted, edge_on, faces_total, outside = 0, [], [], [], 0, 0
FACES = []                                            # (тело, uv Nx2, площадь 3D)
for f, (_, v, vt, vn, objs) in UV.items():
    for name, faces in objs.items():
        for face in faces:
            faces_total += 1
            if any(len(c) < 3 or not c[1] for c in face):
                no_uv += 1
                continue
            p = v[[int(c[0]) - 1 for c in face]]
            t = vt[[int(c[1]) - 1 for c in face]]
            n = vn[[int(c[2]) - 1 for c in face]].mean(0)
            g = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(p) - 1))
            area = np.linalg.norm(g) / 2
            s = abs(sum(t[k, 0] * t[(k + 1) % len(t), 1] - t[(k + 1) % len(t), 0] * t[k, 1] for k in range(len(t)))) / 2
            if area > 1e-8 and s < 1e-11:
                flat_uv.append(name)
            outside += int(((t < -1e-5) | (t > 1 + 1e-5)).any())
            cos = float(g @ n) / max(np.linalg.norm(g) * np.linalg.norm(n), 1e-12)
            if area > 1e-7 and cos < -0.3:
                inverted.append(name)
            elif area > 1e-7 and cos < 0:
                edge_on.append(name)
            FACES.append((name, t, area))
verdict('all_faces_unwrapped', not no_uv and not flat_uv and not outside,
        {'faces': faces_total, 'without_uv': no_uv, 'zero_uv_area': len(flat_uv), 'outside_square': outside})
# тела замкнуты: у вывернутого целиком тела объём со знаком был бы отрицательным
negative = []
for f, (_, v, vt, vn, objs) in UV.items():
    for name, faces in objs.items():
        q = v[[int(c[0]) - 1 for face in faces for c in face]].mean(0)
        volume = 0.0
        for face in faces:
            p = v[[int(c[0]) - 1 for c in face]] - q
            volume += sum(float(p[0] @ np.cross(p[k], p[k + 1])) for k in range(1, len(p) - 1)) / 6
        if volume < -1e-10:
            negative.append(name)
verdict('normals_not_inverted', not inverted and not negative,
        {'faces_reversed': len(inverted), 'bodies_inside_out': negative[:5], 'edge_strips_with_normal_past_90': sorted(set(edge_on))})


# ---------- наложения островов ----------
def raster(t):
    """тексели, центры которых строго внутри треугольника (общие рёбра соседей не считаются)."""
    q = np.stack([t[:, 0] * SIZE, (1 - t[:, 1]) * SIZE], 1)
    lo = np.floor(q.min(0)).astype(int)
    hi = np.ceil(q.max(0)).astype(int)
    d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])
    if abs(d) < 1e-9:
        return None
    x, y = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
    w = []
    for i in range(3):
        a, b = q[i], q[(i + 1) % 3]
        e = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
        w.append(e * np.sign(d) / max(np.linalg.norm(b - a), 1e-9))      # расстояние до ребра, тексели
    inside = np.minimum.reduce(w) > 0.35
    return (y[inside].astype(int).clip(0, SIZE - 1), x[inside].astype(int).clip(0, SIZE - 1))


index = {n: i for i, (_, n) in enumerate(A['parts'])}
owner = np.full((SIZE, SIZE), -1, np.int32)
clash = {}
covered = 0
for name, t, _ in FACES:
    if name in A['copy']:
        continue
    for k in range(1, len(t) - 1):
        px = raster(t[[0, k, k + 1]])
        if px is None or not len(px[0]):
            continue
        before = owner[px]
        hit = before >= 0
        if hit.any():
            for o in np.unique(before[hit]):
                key = tuple(sorted((A['parts'][o][1], name)))
                clash[key] = clash.get(key, 0) + int((before == o).sum())
        owner[px] = index[name]
covered = int((owner >= 0).sum())
total_clash = sum(clash.values())
worst = sorted(clash.items(), key=lambda kv: -kv[1])[:8]
verdict('unintended_overlaps', total_clash <= covered * 0.0005,
        {'texels': total_clash, 'share_of_covered': round(total_clash / covered, 6), 'pairs': len(clash),
         'worst': [['%s + %s' % k, v] for k, v in worst]})

# намеренные наложения: каждый угол копии стоит на угле образца того же класса, плотность та же
uv_of_body, dens = {}, {}
for name, t, area in FACES:
    uv_of_body.setdefault(name, []).append(t)
    s_ = abs(sum(t[k, 0] * t[(k + 1) % len(t), 1] - t[(k + 1) % len(t), 0] * t[k, 1] for k in range(len(t)))) / 2
    d = dens.setdefault(name, [0.0, 0.0])
    d[0] += s_
    d[1] += area
off, wrong_class, ratios, checked = 0, 0, [], 0
for name, ref in A['copy'].items():
    wrong_class += A['class'][name] != A['class'][ref]
    have = np.concatenate(uv_of_body[ref])
    for t in uv_of_body[name]:
        for q in t:
            checked += 1
            off += bool(np.abs(have - q).max(1).min() > 3e-6)
for name, ref in A['copy'].items():
    a, b = dens[name], dens[ref]
    ratios.append((a[0] / max(a[1], 1e-12)) / (b[0] / max(b[1], 1e-12)))
kinds = {'мины': sum('round_' in k for k in A['copy']), 'крепёж': sum('bolt_' in k for k in A['copy']),
         'походная копия': sum(k.startswith('stowed|') and 'bolt_' not in k for k in A['copy'])}
verdict('intended_overlaps', not wrong_class and not off and 0.98 < min(ratios) and max(ratios) < 1.02,
        {'copies': kinds, 'other_class': wrong_class, 'corners_off_reference': off, 'of': checked,
         'density_ratio': [round(min(ratios), 3), round(max(ratios), 3)]})

# ---------- PAA: размеры, цвет против RHS ----------
os.makedirs(work, exist_ok=True)
sizes, back = {}, {}
for f in sorted(glob.glob(os.path.join(data, 'ach_m1129*.paa'))):
    n = os.path.splitext(os.path.basename(f))[0]
    q = os.path.join(work, n + '.png')
    subprocess.run([TOOL, f, q], check=True, capture_output=True)
    back[n] = np.asarray(Image.open(q).convert('RGBA'))
    sizes[n] = list(back[n].shape[1::-1])
pow2 = lambda x: x > 0 and x & (x - 1) == 0
verdict('paa_power_of_two', all(pow2(a) and pow2(b) for a, b in sizes.values()), sizes)

NRM = np.load(os.path.join(maps, 'nrm.npy'))
OID = np.load(os.path.join(maps, 'oid.npy')).astype(np.int64)
AO = np.asarray(Image.fromarray(np.load(os.path.join(maps, 'ao.npy'))[..., 0].astype(np.float32), mode='F').resize((SIZE, SIZE), Image.BILINEAR))
used = np.linalg.norm(NRM.astype(np.float32), axis=2) > 0.5
names = [n for _, n in A['parts']]
unique = np.array([n not in A['copy'] for n in names])
good = used & (OID >= 0) & (OID < len(names))
good &= unique[np.clip(OID, 0, len(names) - 1)]
cls = np.array([A['class'][n] for n in names])
of = lambda c: good & np.isin(OID, np.nonzero(cls == c)[0]) & (AO > 0.82)
report = json.load(open(os.path.join(tex, 'report.json')))
colour, worst_delta = {}, 0.0
for camo in ('wd', 'd', 'od'):
    img = back['ach_m1129_%s_co' % camo][..., :3].astype(np.float32)
    row = {}
    for c, target in (('paint', report[camo]['target']), ('salon', report['salon']['target'])):
        px = img[of(c)]
        med = np.median(px, 0)
        delta = float(np.abs(med - target).max())
        worst_delta = max(worst_delta, delta)
        row[c] = {'rhs': target, 'paa': med.round().tolist(), 'delta': round(delta, 1), 'std': round(float((px @ LUM).std()), 1),
                  'rhs_std': report[camo if c == 'paint' else 'salon']['rhs_std']}
    colour[camo] = row
verdict('colour_vs_rhs', worst_delta <= 3.0, colour)

# части, не зависящие от окраски, одинаковы в трёх co (с поправкой на сжатие DXT)
fixed = good & np.isin(OID, np.nonzero(~np.isin(cls, CL.PAINTED))[0])
a, b, c = (back['ach_m1129_%s_co' % k][..., :3].astype(np.int16) for k in ('wd', 'd', 'od'))
inner = fixed.copy()
for ax in (0, 1):
    for s in range(-4, 5):
        inner &= np.roll(fixed, s, ax)
diff = max(float(np.abs(a[inner] - b[inner]).mean()), float(np.abs(a[inner] - c[inner]).mean()))
verdict('common_parts_same', diff < 2.0, {'mean_difference': round(diff, 2), 'texels': int(inner.sum())})


# ---------- нормали: зелёный канал DirectX ----------
def green_test(img):
    """корреляция d(nx)/dx и d(ny)/dy (y вверх по картинке): плюс — OpenGL, минус — DirectX (вики, [Chaborz])."""
    n = img[..., :2].astype(np.float32) / 127.5 - 1
    k = (n.shape[0] // 1024) or 1
    n = n[: n.shape[0] // k * k, : n.shape[1] // k * k].reshape(n.shape[0] // k, k, n.shape[1] // k, k, 2).mean((1, 3))
    dx = n[1:-1, 2:, 0] - n[1:-1, :-2, 0]
    dy = n[:-2, 1:-1, 1] - n[2:, 1:-1, 1]
    s = (np.abs(dx) + np.abs(dy)) > 0.08
    return float(np.corrcoef(dx[s], dy[s])[0, 1])


ours = green_test(back['ach_m1129_nohq'])
ref = green_test(np.asarray(Image.open(os.path.join(rhs, 'rhsusf_m1126_hull_nohq.png')).convert('RGB')))
z = back['ach_m1129_nohq'][..., 2][good].astype(np.float32) / 127.5 - 1
verdict('nohq_directx', ours < -0.02 and ref < 0, {'ours': round(ours, 3), 'rhs_hull': round(ref, 3), 'min_z': round(float(z.min()), 2)})

# ---------- тепловизор ----------
ti = back['ach_m1129_ti_ca']
big = np.asarray(Image.fromarray(good.astype(np.uint8) * 255).resize(ti.shape[1::-1], Image.NEAREST)) > 0
oid_ = np.asarray(Image.fromarray(OID.astype(np.int32), mode='I').resize(ti.shape[1::-1], Image.NEAREST))
heat = {}
for key in ('recoil|muzzle_bell', 'recoil|barrel_tube', 'otochlaven|breech', 'otochlaven|cradle_sleeve', 'otocvez|disc', 'hatch_l|panel_l'):
    s = big & (oid_ == names.index(key))
    heat[key] = [int(np.median(ti[..., 1][s])), int(np.median(ti[..., 3][s]))]
verdict('thermal', heat['recoil|muzzle_bell'][1] > 150 and heat['otocvez|disc'][1] < 5 and heat['hatch_l|panel_l'][1] < 5,
        {'part: [G engine, A fire]': heat, 'R_median': int(np.median(ti[..., 0][big]))})

# ---------- материалы не светятся, ссылки на файлы на месте ----------
glow, missing = [], []
for f in glob.glob(os.path.join(data, 'ach_m1129*.rvmat')):
    t = open(f, encoding='utf-8').read()
    if not re.search(r'emmisive\[\]=\{0,0,0,1\}', t):
        glow.append(os.path.basename(f))
    for p in re.findall(r'texture="(ACH_Stryker\\[^"]+)"', t):
        if not os.path.isfile(os.path.join(data, os.path.basename(p.replace('\\', '/')))):
            missing.append(p)
verdict('materials', not glow and not missing, {'rvmat': len(glob.glob(os.path.join(data, 'ach_m1129*.rvmat'))), 'glowing': glow, 'missing': missing})

# ---------- сборка из PSD совпадает с PNG ----------
psd_diff = {}
for camo in ('wd', 'd', 'od'):
    x = np.asarray(Image.open(os.path.join(psd, 'psd_%s.png' % camo)).convert('RGB'), np.int16)
    y = np.asarray(Image.open(os.path.join(tex, 'ach_m1129_%s_co.png' % camo)).convert('RGB'), np.int16)
    d = np.abs(x - y)[good]
    psd_diff[camo] = {'mean': round(float(d.mean()), 2), 'p999': int(np.percentile(d, 99.9)), 'max': int(d.max())}
verdict('psd_matches', all(v['mean'] < 1.5 and v['p999'] <= 7 for v in psd_diff.values()), psd_diff)

json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ИТОГ:', 'все проверки пройдены' if R['ok'] else 'есть непройденные')
