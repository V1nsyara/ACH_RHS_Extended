# Этап 4: проверки развёртки и текстур LAV-AD.
# python stage4_check.py <lav_ad> <tmp> <check.json>
# В <tmp>: maps (bake.py), tex (ad_textures.py), paaback (PAA, переведённые обратно в PNG), psdcheck (слои PSD),
# base3/hull.p3d (корпус скриптами этапа 3), s4/hull.p3d (корпус с раскладкой), lavpng (PNG донора).
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

root, tmp, out = sys.argv[1:4]
sys.path.insert(0, os.path.join(root, 'src', 'blender', 'textures'))
import classes as CL

models, data, tex = os.path.join(root, 'models'), os.path.join(root, 'data'), os.path.join(tmp, 'tex')
R = {}
A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
SIZE = A['size']

# 1) у башни изменены только UV
strip = lambda t: [l if not l.startswith('f ') else 'f ' + ' '.join(c.split('/')[0] + '/' + c.split('/')[-1] for c in l.split()[1:])
                   for l in t.split('\n') if not l.startswith('vt ')]
a = open(os.path.join(models, 'turret', 'turret.obj'), encoding='utf-8').read()
b = open(os.path.join(models, 'uv', 'turret.obj'), encoding='utf-8').read()
R['turret_only_uv'] = strip(a) == strip(b)
R['turret_bodies'] = len([l for l in b.split('\n') if l.startswith('o ')])
R['atlas'] = {k: A[k] for k in ('density', 'fill', 'area_turret', 'area_hull', 'area_hidden', 'outside')}
R['atlas']['flat_uv_bodies'] = len(A['flat_uv'])
R['atlas']['copies'] = len(A['copy'])
R['copies_other_class'] = sum(A['class'][n] != A['class'][r] for n, r in A['copy'].items())
R['painted_copies'] = sum(A['class'][n] in CL.PAINTED for n in A['copy'])

# 2) ненамеренные наложения: тексели, занятые двумя разными образцами
vt, cur, faces = [], '', {}
for line in b.split('\n'):
    if line.startswith('vt '):
        vt.append([float(x) for x in line.split()[1:3]])
    elif line.startswith('o '):
        cur = line[2:].strip()
    elif line.startswith('f '):
        faces.setdefault(cur, []).append([int(c.split('/')[1]) - 1 for c in line.split()[1:]])
hidden = {n: set(v) for n, v in A['hidden'].items()}
taken = np.zeros((SIZE, SIZE), np.int32)
overlap = 0
worst = {}
for k, (name, list_) in enumerate(faces.items()):
    if name in A['copy']:
        continue
    pts = [[(vt[i][0] * SIZE, (1 - vt[i][1]) * SIZE) for i in f] for j, f in enumerate(list_) if j not in hidden.get(name, ())]
    if not pts:
        continue
    q = np.array([p for f in pts for p in f])
    x0, y0 = np.floor(q.min(0)).astype(int) - 1
    x1, y1 = np.ceil(q.max(0)).astype(int) + 1
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, SIZE), min(y1, SIZE)
    im = Image.new('L', (x1 - x0, y1 - y0), 0)
    d = ImageDraw.Draw(im)
    for f in pts:
        d.polygon([(x - x0, y - y0) for x, y in f], fill=1)
    m = np.asarray(im) > 0
    win = taken[y0:y1, x0:x1]
    hit = m & (win > 0)
    if hit.sum() > 4:
        worst[name] = int(hit.sum())
    overlap += int(hit.sum())
    win[m] = k + 1
R['overlap_texels'] = overlap
R['overlap_worst'] = dict(sorted(worst.items(), key=lambda x: -x[1])[:8])

# 3) корпус: против сборки скриптами этапа 3 изменились только UV, материал и выделение добавленных граней
sys.path.insert(0, tmp)
dumper = os.path.join(tmp, 'lodsig.js')
kit = os.path.abspath(os.path.join(root, '..', '..', '_kit', 'lib')).replace(os.sep, '/')
open(dumper, 'w', encoding='utf-8').write('''const M = require('%s/mlod.js'), G = require('%s/mlod_mesh.js');
const r = (x) => Math.round(x * 1e5);
const out = {};
for (const L of M.read(process.argv[2]).lods) {
  const mesh = G.fromLod(L);
  const P = (i) => mesh.points[i].p.map(r).join(',');
  out[L.name === undefined ? '' : L.name] = {
    points: mesh.points.map(q => q.p.map(r).join(',') + '|' + Object.keys(q.w).filter(n => !/^camo(1|_ad)$/i.test(n)).sort().join('+') + '|' + r(q.mass)).sort(),
    faces: mesh.faces.map(f => f.v.map(c => P(c.i) + ';' + c.n.map(r).join(',')).join(' ') + '|' + [...f.sel].filter(n => !/^camo(1|_ad)$/i.test(n)).sort().join('+')
      + '|' + (/ach_lav_ad/i.test(f.mat) ? 'own' : f.tex + '|' + f.mat + '|' + f.v.map(c => c.uvFace.map(r).join(',')).join(' '))).sort(),
    own: mesh.faces.filter(f => /ach_lav_ad/i.test(f.mat)).length,
    ownInCamo1: mesh.faces.filter(f => /ach_lav_ad/i.test(f.mat) && [...f.sel].some(n => /^camo1$/i.test(n))).length,
    ownNoCamo: mesh.faces.filter(f => /ach_lav_ad/i.test(f.mat) && ![...f.sel].some(n => /^camo_ad$/i.test(n))).length,
  };
}
process.stdout.write(JSON.stringify(out));
''' % (kit, kit))
sig = lambda p: json.loads(subprocess.run(['node', dumper, p], check=True, capture_output=True, encoding='utf-8').stdout)
old, new = sig(os.path.join(tmp, 'base3', 'hull.p3d')), sig(os.path.join(tmp, 's4', 'hull.p3d'))
hull = {}
for name in old:
    o, n = old[name], new[name]
    # у добавленных граней в старой сборке текстуры донора: они сравниваются только по точкам, нормалям и выделениям
    own_geo = sorted(f[:-4] for f in n['faces'] if f.endswith('|own'))
    rest_new = sorted(f for f in n['faces'] if not f.endswith('|own'))
    from collections import Counter
    left = Counter(o['faces']) - Counter(rest_new)
    left_geo = sorted(f.rsplit('|', 3)[0] for f in left.elements())
    hull[name] = {'faces': len(n['faces']), 'points_same': o['points'] == n['points'], 'faces_count_same': len(o['faces']) == len(n['faces']),
                  'new_material': n['own'], 'geometry_same': left_geo == own_geo and not (Counter(rest_new) - Counter(o['faces'])),
                  'own_in_camo1': n['ownInCamo1'], 'own_without_camo_ad': n['ownNoCamo']}
R['hull'] = {k: v for k, v in hull.items() if v['new_material'] or not (v['points_same'] and v['geometry_same'])}
R['hull_all_geometry_same'] = all(v['points_same'] and v['geometry_same'] and v['faces_count_same'] for v in hull.values())

# 4) PAA и цвет по готовым PAA против краски LAV-25
PAINT = json.load(open(os.path.join(tmp, 'paint.json')))
REP = json.load(open(os.path.join(tex, 'report.json'), encoding='utf-8'))
kind = np.load(os.path.join(tex, 'kind.npy'))
ao = np.clip(np.asarray(Image.fromarray(np.load(os.path.join(tmp, 'maps', 'ao.npy'))[..., 0].astype(np.float32), mode='F').resize((SIZE, SIZE), Image.BILINEAR)), 0, 1)
back = lambda n: np.asarray(Image.open(os.path.join(tmp, 'paaback', n + '.png')).convert('RGB'), np.float32)
salon = np.isin(kind, [CL.ORDER.index('salon'), CL.ORDER.index('hullin')])
paint = kind == CL.ORDER.index('paint')
y = np.load(os.path.join(tmp, 'maps', 'pos.npy'))[..., 2]
colour, paa = {}, {}
sheets = {}
for s in ('des', 'wdl', 'mdc', 'oli'):
    img = back('ach_lav_ad_%s_co' % s)
    sheets[s] = img
    got = np.median(img[paint & (ao > 0.82)], 0)
    target = (np.array(PAINT[s]['roof']) + np.array(PAINT[s]['side'])) / 2
    colour[s] = {'own': got.round().tolist(), 'donor_roof_side': target.round().tolist(), 'donor_all_outer': np.round(PAINT[s]['median']).tolist(),
                 'max_diff': float(np.abs(got - target).max()), 'own_std': REP[s]['std'], 'donor_std': REP[s]['donor_std']}
got = np.median(img[salon & (ao > 0.82) & (y > 1.2)], 0)
colour['salon'] = {'own': got.round().tolist(), 'donor': REP['salon']['target'], 'own_std': REP['salon']['std'], 'donor_std': REP['salon']['donor_std']}
R['colour'] = colour
same = ~paint & (kind >= 0)
R['common_areas_equal_in_co'] = float(max(np.abs(sheets[s][same] - sheets['des'][same]).mean() for s in ('wdl', 'mdc', 'oli')))
for f in sorted(os.listdir(data)):
    if f.endswith('.paa'):
        im = Image.open(os.path.join(tmp, 'paaback', f[:-4] + '.png'))
        paa[f] = {'size': list(im.size), 'kb': os.path.getsize(os.path.join(data, f)) // 1024}
R['paa'] = paa
nq = back('ach_lav_ad_nohq') / 127.5 - 1
dx, dy = np.diff(nq[..., 0], axis=1)[1:, :], -np.diff(nq[..., 1], axis=0)[:, 1:]
sel = (np.abs(dx) > 0.02) & (np.abs(dy) > 0.02)
R['nohq_green_corr'] = {'own': float(np.corrcoef(dx[sel], dy[sel])[0, 1]), 'donor': PAINT['nohq_green_corr']}
rv = {}
for f in sorted(os.listdir(data)):
    if f.endswith('.rvmat'):
        t = open(os.path.join(data, f), encoding='utf-8').read()
        em = re.search(r'emmisive\[\]=\{([^}]*)\}', t).group(1)
        own = re.findall(r'ACH_LAV\\data\\(ach_lav_ad_[\w]+\.paa)', t)
        rv[f] = {'emissive_zero': all(float(x) == 0 for x in em.split(',')[:3]), 'own_maps': own,
                 'missing': [m for m in own if not os.path.isfile(os.path.join(data, m))]}
R['rvmat'] = rv
psd = {}
for s in ('des', 'wdl', 'mdc', 'oli'):
    p = os.path.join(tmp, 'psdcheck', 'psd_%s.png' % s)
    if os.path.isfile(p):
        d = np.abs(np.asarray(Image.open(p).convert('RGB'), np.float32) - np.asarray(Image.open(os.path.join(tex, 'ach_lav_ad_%s_co.png' % s)).convert('RGB'), np.float32))
        used = kind >= 0
        psd[s] = {'mean': float(d[used].mean()), 'p999': float(np.percentile(d[used], 99.9))}
R['psd_vs_png'] = psd
R['stencils'] = REP['stencils']
R['ti_fire'] = REP['ti_fire']
R['flat_normals'] = REP['flat_normals']
json.dump(R, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: R[k] for k in R if k not in ('stencils', 'paa', 'rvmat')}, ensure_ascii=False, indent=1))
