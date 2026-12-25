# /// script
# dependencies = ["numpy", "pillow", "scipy"]
# ///
# Листы этапа 10: тепловые карты на модели (яркость = G, колёса — G + B/2) и балки пилонов в обеих окрасках.
#   uv run --no-project ti_sheets.py <рабочая папка>
# Выход: su34/src/renders/stage10/{thermal,pylons}.png. Нужен Blender.
import json, os, subprocess, sys
import numpy as np
from PIL import Image

from stage2_common import DATA, HERE

I2P = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
OUT = os.path.normpath(os.path.join(HERE, '../renders/stage10'))


def texture(folder, name, source):
    os.makedirs(folder, exist_ok=True)
    png = os.path.join(folder, name + '.png')
    subprocess.run([I2P, os.path.join(DATA, source + '.paa'), png], check=True, stdout=subprocess.DEVNULL)
    return png


def sheet(work, tag, tex, views, light, size, columns, out, back):
    folder = os.path.join(work, tag)
    os.makedirs(folder, exist_ok=True)
    shots = [{'name': k, 'pos': p, 'target': t, 'lens': l, 'size': size} for k, (p, t, l) in views.items()]
    spec = os.path.join(folder, 'spec.json')
    with open(spec, 'w', encoding='utf-8') as f:
        json.dump({'out': folder, 'tex': tex, 'shots': shots, 'cavity': False, 'light': light,
                   'objs': [{'file': os.path.join(work, 'ext.obj')}]}, f)
    subprocess.run([BLENDER, '-b', '--factory-startup', '-P', os.path.join(HERE, '../blender/render.py'), '--', spec],
                   check=True, stdout=subprocess.DEVNULL)
    rows = (len(views) + columns - 1) // columns
    img = out or Image.new('RGB', (size[0] * columns, size[1] * rows), back)
    for i, k in enumerate(views):
        shot = Image.open(os.path.join(folder, k + '.png')).convert('RGBA')
        img.paste(shot, (size[0] * (i % columns), size[1] * (i // columns)), shot)
    return img


def main():
    work = os.path.abspath(sys.argv[1])
    subprocess.run(['node', os.path.join(HERE, 'stage2_obj.js'), work], check=True, stdout=subprocess.DEVNULL)
    os.makedirs(OUT, exist_ok=True)

    heat = os.path.join(work, 'tex_ti')
    for t in ('body1', 'body2', 'wheels'):
        png = texture(heat, t + '_co', t + '_ti_ca')
        a = np.array(Image.open(png).convert('RGBA'), np.float64)
        Image.fromarray(np.clip(a[..., 1] + a[..., 2] / 2, 0, 255).astype(np.uint8)).convert('RGB').save(png)
    views = {'rear34': ([-14, 7, -20], [0, -0.8, -3], 60), 'front34': ([15, 4, 19], [0, -0.8, 0], 60),
             'below': ([0.1, -30, 0], [0, -1, -0.5], 60), 'side': ([30, -0.5, -0.5], [0, -1.2, -0.5], 70)}
    sheet(work, 'thermal', heat, views, 'FLAT', [900, 600], 2, None, (0, 0, 60)).save(os.path.join(OUT, 'thermal.png'))

    views = {'wing': ([9, -4.5, 2.5], [4.6, -0.8, -3.0], 55), 'belly': ([2.5, -6, 6], [0, -1.2, -2.0], 45)}
    size = [900, 560]
    img = Image.new('RGB', (1800, 1120), (105, 112, 122))
    for row, suffix in enumerate(('', '_grey')):
        tex = os.path.join(work, 'tex' + suffix)
        for t in ('body1', 'body2'):
            texture(tex, t + '_co', t + suffix + '_co')
        texture(tex, 'wheels_co', 'wheels_co')
        part = sheet(work, 'pylons' + suffix, tex, views, 'STUDIO', size, 2, None, (105, 112, 122))
        img.paste(part, (0, row * size[1]))
    img.save(os.path.join(OUT, 'pylons.png'))
    print('листы:', OUT)


if __name__ == '__main__':
    main()
