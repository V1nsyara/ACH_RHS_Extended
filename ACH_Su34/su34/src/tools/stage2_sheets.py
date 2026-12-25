# /// script
# dependencies = ["pillow"]
# ///
# Этап 2: листы с обеими окрасками с одинаковых ракурсов -> su34/src/renders/stage2/.
#   uv run --no-project stage2_sheets.py <рабочая папка stage2_textures.py> [номер, по умолчанию 37]
# Цифры для рендера берутся из rhs_decals (в наш PBO они не копируются: игра берёт их из RHS).
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.normpath(os.path.join(HERE, '../../../addons/ACH_Su34'))
DATA = os.path.join(ADDON, 'data')
OUT = os.path.normpath(os.path.join(HERE, '../renders/stage2'))
I2P = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
DECALS = r'D:\SteamLibrary\steamapps\common\Arma 3\!Workshop\@RHSAFRF\addons\rhs_decals.pbo'
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
font = lambda s: ImageFont.truetype('arialbd.ttf', s)

work = os.path.abspath(sys.argv[1])
number = sys.argv[2] if len(sys.argv) > 2 else '37'
png = os.path.join(work, 'png')
new = os.path.join(work, 'out')
subprocess.run(['node', os.path.join(HERE, 'stage2_obj.js'), work], check=True, stdout=subprocess.DEVNULL)


def paa(src, name):
    dst = os.path.join(png, name + '.png')
    subprocess.run([I2P, src, dst], check=True, stdout=subprocess.DEVNULL)
    return dst


decals = os.path.join(work, 'rhs_decals')
if not os.path.isdir(decals):
    subprocess.run(['hemtt', 'utils', 'pbo', 'unpack', DECALS, decals], check=True, stdout=subprocess.DEVNULL)
digits = {c: paa(os.path.join(decals, 'Data', 'Numbers', 'AviaRed', c + '_ca.paa'), 'digit_' + c) for c in set(number)}

common = {n: {'co': paa(os.path.join(DATA, n + '.paa'), n), 'alpha': n.endswith('_ca'), 'power': 40}
          for n in ('wheels_co', 'interier_co', 'alfa_ca', 'car_light_flare2_ca')}
for side in 'lr':
    for i in (1, 2):
        common[f'NUM_{side}{i}'] = {'co': digits[number[i - 1]], 'alpha': True, 'power': 30}

donor = lambda t, k: os.path.join(png, f'{t}_{k}.png')
stock = dict(common)
stock['body1_co'] = {'co': os.path.join(new, 'body1_co.png'), 'smdi': donor('body1', 'smdi'), 'nohq': donor('body1', 'nohq'), 'spec': 1.0, 'power': 160}
stock['body2_co'] = {'co': donor('body2', 'co'), 'smdi': donor('body2', 'smdi'), 'nohq': donor('body2', 'nohq'), 'spec': 1.0, 'power': 160}
grey = dict(common)
for t in ('body1', 'body2'):
    grey[t + '_co'] = {**{k: os.path.join(new, f'{t}_grey_{k}.png') for k in ('co', 'smdi', 'nohq')}, 'spec': 0.4, 'power': 60}

# sun — откуда светит; координаты: X влево, Y вверх, Z вперёд
SHOTS = [
    {'name': 'front34', 'pos': [19, 6.5, 24], 'target': [0, -0.6, 0.6], 'lens': 62, 'size': [1600, 850], 'sun': [8, 10, 7]},
    {'name': 'rear34', 'pos': [18, 8, -26], 'target': [0, -0.5, -0.8], 'lens': 62, 'size': [1600, 850], 'sun': [9, 10, -6]},
    {'name': 'top', 'pos': [0, 60, 0.4], 'target': [0, 0, 0.4], 'ortho': 26, 'size': [1600, 950], 'sun': [6, 10, 3]},
    {'name': 'bottom', 'pos': [0, -60, 0.4], 'target': [0, 0, 0.4], 'ortho': 26, 'size': [1600, 950], 'sun': [5, -10, 3]},
    {'name': 'number', 'pos': [40, -0.2, 6.4], 'target': [0, -0.2, 6.4], 'ortho': 6.0, 'size': [1600, 800], 'sun': [10, 6, 4]},
    {'name': 'number_right', 'pos': [-40, -0.2, 6.4], 'target': [0, -0.2, 6.4], 'ortho': 6.0, 'size': [1600, 800], 'sun': [-10, 6, 4]},
    {'name': 'fin', 'pos': [40, 0.9, -5.6], 'target': [0, 0.9, -5.6], 'ortho': 6.4, 'size': [1600, 900], 'sun': [10, 6, -3]},
]
TITLES = {'front34': 'Спереди-сбоку', 'rear34': 'Сзади-сбоку', 'top': 'Сверху (нос вправо)', 'bottom': 'Снизу (нос вправо)',
          'number': f'Левый борт, номер {number}', 'number_right': f'Правый борт, номер {number}', 'fin': 'Левый киль'}
os.makedirs(OUT, exist_ok=True)
tmp = os.path.join(work, 'renders')
spec = os.path.join(work, 'stage2.json')
json.dump({'obj': os.path.join(work, 'ext.obj'), 'out': tmp, 'schemes': {'stock': stock, 'grey': grey}, 'shots': SHOTS},
          open(spec, 'w', encoding='utf-8'))
log = subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1',
                      '-P', os.path.join(HERE, '..', 'blender', 'stage2_render.py'), '--', spec],
                     capture_output=True, text=True, errors='replace')
if log.returncode:
    sys.exit(log.stdout[-3000:] + log.stderr[-3000:])

for s in SHOTS:
    w, h = s['size']
    sheet = Image.new('RGBA', (w, h * 2 + 6), (255, 255, 255, 255))
    for row, (scheme, title) in enumerate((('stock', 'штатная (донор + крыльевые звёзды)'), ('grey', 'тёмно-серая'))):
        cell = Image.new('RGBA', (w, h), (176, 186, 198, 255))
        cell.alpha_composite(Image.open(os.path.join(tmp, f"{scheme}_{s['name']}.png")).convert('RGBA'))
        ImageDraw.Draw(cell).text((16, 12), f"{TITLES[s['name']]}: {title}", font=font(28), fill=(20, 22, 26, 255))
        sheet.paste(cell, (0, row * (h + 6)))
    sheet.convert('RGB').save(os.path.join(OUT, s['name'] + '.png'))
print(sorted(os.listdir(OUT)))
