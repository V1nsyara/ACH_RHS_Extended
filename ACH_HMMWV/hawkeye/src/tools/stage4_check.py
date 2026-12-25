# Этап 4: проверки текстур — нахлёсты развёртки, плотность против RHS, медианы краски в готовых PAA, PSD против _co.
# python stage4_check.py <папка s4> <paint.json> <hawkeye/data> <rhs.obj> <PNG RHS> <ImageToPAA.exe> <выход.json>
# rhs.obj — res 1 донора из paint_obj.js (рядом rhs.textures.json). Код выхода 1, если хоть одна проверка не прошла.
import json, ntpath, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.stdout.reconfigure(encoding='utf-8')
s4, paint, data, rhs_obj, rhstex, tool, out = sys.argv[1:8]
Image.MAX_IMAGE_PIXELS = None
CHECKS, REPORT = [], {}


def check(name, ok, detail):
    CHECKS.append({'name': name, 'ok': bool(ok), 'detail': detail})
    print(('PASS ' if ok else 'FAIL ') + name + ': ' + detail)


def load(path):
    return json.load(open(path, encoding='utf-8'))


# ---------- нахлёсты развёртки ----------
U = load(os.path.join(s4, 'uv', 'own_uv.json'))
A = load(os.path.join(s4, 'uv', 'atlas.json'))
size = U['size']
used = np.zeros((size, size), np.uint8)
# общий клочок для невидимых граней (прижатых к другой детали той же кости): видимые на него попадать не должны
(u0, v0), (u1, v1) = U['hidden_box']
box = [int(np.floor(u0 * size)), int(np.floor((1 - v1) * size)), int(np.ceil(u1 * size)), int(np.ceil((1 - v0) * size))]
used[box[1]:box[3], box[0]:box[2]] = 1
hidden_faces = stray = 0
unique = copies = 0
bad_copy = []
for i, b in enumerate(U['bodies']):
    if b['copy'] is not None:
        copies += 1
        src = U['bodies'][b['copy']]
        if src['copy'] is not None or src['class'] != b['class'] or np.abs(np.subtract(sorted(src['dims']), sorted(b['dims']))).max() > 2e-3:
            bad_copy.append(i)
        continue
    unique += 1
    mask = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(mask)
    hidden = set(b['hidden'])
    for k, face in enumerate(b['uv']):
        if k in hidden:
            hidden_faces += 1
            stray += any(not (u0 - 1e-6 <= u <= u1 + 1e-6 and v0 - 1e-6 <= v <= v1 + 1e-6) for u, v in face)
        else:
            draw.polygon([(u * size, (1 - v) * size) for u, v in face], fill=1)
    box = mask.getbbox()
    if box:
        crop = mask.crop((box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1)).filter(ImageFilter.MinFilter(3))   # без кромки в тексель
        m = np.array(crop)[1:-1, 1:-1]
        used[box[1]:box[3], box[0]:box[2]] += m
overlap = int((used > 1).sum())
check('чужие тела не делят тексели', overlap == 0 and not bad_copy and not stray,
      'тел %d и %d копий; общих текселей %d; копий не того тела %d; невидимых граней %d на общем клочке, мимо %d'
      % (unique, copies, overlap, len(bad_copy), hidden_faces, stray))

# ---------- плотность ----------


def donor_density():
    """px/м RHS по каждому атласу кузова: корень из отношения площади в текселях к площади в метрах."""
    textures = load(rhs_obj[:-4] + '.textures.json')
    v, vt, mtl, area = [], [], '', {}
    for line in open(rhs_obj, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('vt '):
            vt.append([float(x) for x in line.split()[1:3]])
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif line.startswith('f '):
            base = os.path.splitext(ntpath.basename(textures[mtl]))[0].lower()
            if base not in ('rhsusf_m1151_ext_d_co', 'rhsusf_m1152m1165_d_co'):
                continue
            ids = [[int(i) - 1 for i in c.split('/')] for c in line.split()[1:]]
            p = np.array([v[c[0]] for c in ids])
            t = np.array([vt[c[1]] for c in ids])
            a = sum(np.linalg.norm(np.cross(p[k] - p[0], p[k + 1] - p[0])) / 2 for k in range(1, len(p) - 1))
            e = t[1:] - t[0]
            q = sum(abs(e[k][0] * e[k + 1][1] - e[k][1] * e[k + 1][0]) / 2 for k in range(len(e) - 1))
            r = area.setdefault(base, [0.0, 0.0])
            r[0] += a
            r[1] += q
    files = {os.path.splitext(f)[0].lower(): os.path.join(rhstex, f) for f in os.listdir(rhstex) if f.lower().endswith('.png')}
    result = {}
    for base, (a, q) in area.items():
        w, h = Image.open(files[base]).size
        result[base] = (q * w * h / a) ** 0.5
    return result


rhs_density = donor_density()
top = max(rhs_density.values())
REPORT['density'] = {'own': A['density'], 'rhs': rhs_density}
check('плотность не ниже RHS', A['density'] >= top,
      'своя %.0f px/м; RHS: %s' % (A['density'], ', '.join('%s %.0f' % (k, v) for k, v in sorted(rhs_density.items()))))

# ---------- цвет краски в готовых PAA ----------
P = load(paint)
tex = os.path.join(s4, 'tex')
decoded = os.path.join(s4, 'decoded')
os.makedirs(decoded, exist_ok=True)


def from_paa(name):
    png = os.path.join(decoded, name + '.png')
    if os.path.exists(png):
        os.remove(png)
    subprocess.run([tool, os.path.join(data, name + '.paa'), png], check=True, capture_output=True)
    return np.asarray(Image.open(png).convert('RGB'), np.float32)


REPORT['colour'] = []
worst = 0.0
for tag, who in (('', 'свои детали'), ('m119_', 'орудие M119')):
    zone = np.load(os.path.join(tex, tag + 'open.npy'))
    for scheme, key in (('wdl', 'w'), ('des', 'd')):
        img = from_paa('ach_hmmwv_hk_%s%s_co' % (tag, scheme))
        for code, z in ((1, 'bed'), (2, 'cab')):
            m = zone == code
            if m.sum() <= 200:
                continue
            got, want = np.median(img[m], 0), np.array(P['zones'][z][key]['median'], np.float32)
            diff = float(np.abs(got - want).max())
            worst = max(worst, diff)
            REPORT['colour'].append({'who': who, 'zone': z, 'scheme': scheme, 'rhs': want.round().tolist(),
                                     'got': got.round().tolist(), 'diff': round(diff, 1), 'texels': int(m.sum())})
check('медиана краски в PAA против RHS (до 3 уровней)', worst <= 3,
      'замеров %d, наибольшее расхождение %.1f' % (len(REPORT['colour']), worst))

# ---------- PSD ----------
worst_mean = 0.0
details = []
psd = os.path.isdir(os.path.join(s4, 'psd_check'))                  # с NOPSD=1 слои в Photoshop не собираются
for tag in ('', 'm119_') if psd else ():
    kind = np.load(os.path.join(tex, tag + 'kind.npy')) >= 0
    for scheme in ('wdl', 'des'):
        a = np.asarray(Image.open(os.path.join(s4, 'psd_check', tag + 'psd_%s.png' % scheme)).convert('RGB'), np.float32)
        b = np.asarray(Image.open(os.path.join(tex, 'ach_hmmwv_hk_%s%s_co.png' % (tag, scheme))).convert('RGB'), np.float32)
        d = np.abs(a - b).max(2)[kind]
        worst_mean = max(worst_mean, float(d.mean()))
        details.append('%s%s %.2f / %.0f' % (tag, scheme, d.mean(), np.percentile(d, 99.5)))
if psd:
    check('композиция PSD = _co', worst_mean <= 1.5, 'средняя разница / 99,5%: ' + ', '.join(details))
else:
    print('PSD не собирались: композиция не проверялась')

# ---------- кости, оси, анимации и проверки этапов 2–3 ----------
models = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')
same = [open(os.path.join(s4, '..', 's3', n), 'rb').read() == open(os.path.join(models, n), 'rb').read() for n in ('axes.json', 'model.cfg')]
check('axes.json и model.cfg пересобираются в те же', all(same), 'axes.json %s, model.cfg %s' % tuple('совпал' if x else 'расходится' for x in same))
for stage in (2, 3):
    a, b = (load(os.path.join(s4, 'prev', 'st%d_%s.json' % (stage, w))) for w in ('before', 'after'))
    check('проверки этапа %d: результат тот же' % stage, a == b, 'check.json модели без краски и с краской ' + ('совпали' if a == b else 'расходятся'))
O = load(os.path.join(s4, 'check', 'odol', 'odol.json'))
check('позы после бинаризации', O['max_mm'] <= 1 and not O['parents_differ'],
      'костей %d из %d, анимаций %d из %d, расхождение поз %.3f мм' % (O['bones'][1], O['bones'][0], O['anims'][1], O['anims'][0], O['max_mm']))

json.dump({'checks': CHECKS, 'report': REPORT}, open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
sys.exit(0 if all(c['ok'] for c in CHECKS) else 1)
