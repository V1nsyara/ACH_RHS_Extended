# Этап 4: замеры краски нашего LAV-25 — по наружным граням корпуса и башни (донорская модель, res 1).
# Медианы по окраскам, цвета и доли пятен WDL и MDC, блеск, затенение, направление зелёного в картах нормалей.
# python lav_paint.py <папка PNG LAV> <lav25 res1.obj> <выход: paint.json>
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCHEMES = {'des': '_des', 'wdl': '_wdl', 'mdc': '_hidf', 'oli': '_oli'}
# цвета пятен: имя -> прямоугольники на атласе lavbody (2048), где этот цвет лежит чистым (без швов и теней)
CAMO_PATCHES = {'wdl': {'green': [(60, 830, 160, 900), (500, 1140, 560, 1200)], 'brown': [(230, 950, 340, 1060)],
                        'black': [(620, 900, 780, 1000)]},
                'mdc': {'light': [(150, 1000, 290, 1070), (250, 880, 320, 950), (560, 830, 660, 880)],
                        'dark': [(420, 1150, 560, 1200), (1060, 900, 1140, 960)], 'tan': [(690, 1150, 720, 1180)],
                        'claw': [(1236, 912, 1247, 923)]}}
ATLASES = ('lavbody', 'lavbody2')
LUM = np.array([0.299, 0.587, 0.114])


def faces(obj):
    tex = json.load(open(obj[:-4] + '.textures.json', encoding='utf-8'))
    v, vt, vn, mtl, name = [], [], [], '', ''
    for line in open(obj, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(a) for a in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(a) for a in line.split()[1:3]])
        elif k == 'vn':
            vn.append([float(a) for a in line.split()[1:4]])
        elif k == 'o ':
            name = line[2:].strip()
        elif line.startswith('usemtl '):
            mtl = tex.get(line[7:].strip(), '').replace('/', '\\').split('\\')[-1].lower()
        elif k == 'f ':
            c = [[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]]
            yield name, mtl, np.array([v[i[0]] for i in c]), np.mean([vn[i[2]] for i in c], 0), np.array([vt[i[1]] for i in c])


def atlas_of(mtl):
    if mtl.startswith('lavbody2'):
        return 'lavbody2'
    return 'lavbody' if mtl.startswith('lavbody') else None


def outer_polys(obj):
    """UV наружных граней краски: крыши и палубы, борта, нос и корма."""
    out = {a: {'roof': [], 'side': []} for a in ATLASES}
    for name, mtl, P, n, uv in faces(obj):
        a = atlas_of(mtl)
        if not a or 'wheel' in name or P[:, 1].min() < 1.15:
            continue
        c = P.mean(0)
        if n[1] > 0.9 and c[1] > 1.85:
            out[a]['roof'].append(uv)
        elif abs(n[0]) > 0.75 and n[0] * c[0] > 0 and abs(c[0]) > 0.55 and c[1] > 1.25:
            out[a]['side'].append(uv)
        elif abs(n[2]) > 0.75 and n[2] * c[2] > 0 and (abs(c[2]) > 2.6 or c[1] > 2.2):
            out[a]['side'].append(uv)
    return out


def mask_of(polys, size):
    m = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(m)
    for uv in polys:
        U = np.stack([uv[:, 0] % 1, (1 - uv[:, 1]) % 1], 1) * size
        if np.ptp(U, 0).max() <= size / 2:
            d.polygon([tuple(p) for p in U], fill=255)
    return np.asarray(m.filter(ImageFilter.MinFilter(3))) > 0


def main(png, obj, out_json):
    load = lambda n, mode='RGB': np.asarray(Image.open(os.path.join(png, n + '.png')).convert(mode), np.float32)
    polys = outer_polys(obj)
    size = 2048
    masks = {a: mask_of(polys[a]['roof'] + polys[a]['side'], size) for a in ATLASES}
    roof = {a: mask_of(polys[a]['roof'], size) for a in ATLASES}
    result = {'pixels': {a: int(masks[a].sum()) for a in ATLASES}}
    for key, suf in SCHEMES.items():
        src = {a: load('%s%s_co' % (a, suf)) for a in ATLASES}
        px = np.concatenate([src[a][masks[a]] for a in ATLASES])
        top = np.concatenate([src[a][roof[a]] for a in ATLASES])
        wall = np.concatenate([src[a][masks[a] & ~roof[a]] for a in ATLASES])
        r = {'median': np.median(px, 0).tolist(), 'roof': np.median(top, 0).tolist(), 'side': np.median(wall, 0).tolist(),
             'std': float((px @ LUM).std()), 'roof_std': float((top @ LUM).std()), 'p88': np.percentile(top, 88, 0).tolist()}
        if key in CAMO_PATCHES:
            whole = load('lavbody%s_co' % suf)
            r['classes'] = {n: np.median(np.concatenate([whole[y0:y1, x0:x1].reshape(-1, 3) for x0, y0, x1, y1 in rects]), 0).tolist()
                            for n, rects in CAMO_PATCHES[key].items()}
        result[key] = r
    # блеск, затенение, нормали донора
    smdi = {a: load(a + '_SMDI') for a in ATLASES}
    result['smdi'] = np.median(np.concatenate([smdi[a][masks[a]] for a in ATLASES]), 0).tolist()
    shade = {}
    for a in ATLASES:
        im = Image.open(os.path.join(png, a + '_AS.png')).convert('RGB')
        shade[a] = np.asarray(im.resize((size, size)), np.float32)
    px = np.concatenate([shade[a][masks[a]] for a in ATLASES])
    result['as'] = {'median': np.median(px, 0).tolist(), 'p75': np.percentile(px, 75, 0).tolist()}
    nq = load('lavbody_NOHQ') / 127.5 - 1
    x, y = nq[..., 0], nq[..., 1]
    dx = np.diff(x, axis=1)[1:, :]
    dy = -np.diff(y, axis=0)[:, 1:]                              # y вверх по картинке
    sel = (np.abs(dx) > 0.02) & (np.abs(dy) > 0.02)
    result['nohq_green_corr'] = float(np.corrcoef(dx[sel], dy[sel])[0, 1])
    json.dump(result, open(out_json, 'w'), indent=1)
    for key in SCHEMES:
        r = result[key]
        print(key, 'медиана', np.round(r['median']), 'крыша', np.round(r['roof']), 'разброс %.1f' % r['std'])
        for n, c in r.get('classes', {}).items():
            print('     пятно', n, np.round(c))
    print('SMDI', result['smdi'], 'AS', result['as'], 'зелёный нормалей %.3f' % result['nohq_green_corr'])


if __name__ == '__main__':
    main(*sys.argv[1:4])
