# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
# Этап 10: тепловизионные карты. Запуск (после stage1_data.js и stage2_textures.py):
#   uv run --no-project stage10_ti.py <рабочая папка>
# Пишет в addons/ACH_Su34/data body1_ti_ca.paa, body2_ti_ca.paa, wheels_ti_ca.paa и вписывает class StageTI
# в наружные материалы. Перезапускается без накопления правок.
# Каналы (замер по ванильным Plane_Fighter_01/02 и rhs T-50, Su-25):
#   R нагрев солнцем (255 везде), G нагрев двигателем, B нагрев движением (только колёса), A нагрев стрельбой (0).
import os, re, subprocess, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

from stage2_common import DATA, HERE, SIZE, dilate_maps, load_lods, raster

I2P = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
OUT_SIZE = 1024                      # карта плавная, половины разрешения достаточно
BASE_G, WHEEL_G, WHEEL_B = 40, 25, 200
AXIS_X, AXIS_Y = 1.15, -0.98         # оси двигателей (координаты рендера: X влево, Y вверх, Z вперёд)
# G вдоль мотогондолы: (z, значение); срез сопла z = -8.57
HEAT_Z = (-8.60, -7.15, -6.60, -5.00, -2.00, 1.00, 3.00)
HEAT_G = (235.0, 235.0, 195.0, 140.0, 95.0, 70.0, 50.0)
R_HOT, R_COLD = 0.70, 1.25           # расстояние от оси двигателя: полный нагрев .. без нагрева


def engine_heat(pos):
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    r = np.hypot(np.abs(x) - AXIS_X, y - AXIS_Y)
    w = np.clip((R_COLD - r) / (R_COLD - R_HOT), 0, 1)
    return BASE_G + w * np.maximum(np.interp(z, HEAT_Z, HEAT_G) - BASE_G, 0)


def detail(co):
    """Рельеф расшивки: у ванильных карт он виден на ровном фоне."""
    L = co @ (0.3, 0.59, 0.11)
    return np.clip((L - nd.gaussian_filter(L, 5)) * 0.4, -15, 15)


def wheel_texels(maps, lod):
    wheel = np.array([any(s.lower().startswith('wheel_') for s in f['sel']) for f in lod['faces']])
    return maps['mask'] & wheel[np.maximum(maps['face'], 0)]


def thermal(lods, tex, co):
    maps = dilate_maps(raster(lods, tex), 6)
    on = maps['mask']
    g = np.full((SIZE, SIZE), float(BASE_G))
    b = np.zeros((SIZE, SIZE))
    if tex == 'wheels_co':
        g[:] = WHEEL_G
        b[wheel_texels(maps, lods['res 1'])] = WHEEL_B
    else:
        g[on] = engine_heat(maps['pos'][on])
    # звёзды нарисованы краской: их кайма в тепловизоре не нужна
    red = nd.binary_dilation(co[..., 0] - co[..., 1] > 30, iterations=14)
    g = g + np.where(red & (tex != 'wheels_co'), 0, detail(co))
    img = np.zeros((SIZE, SIZE, 4))
    img[..., 0] = 255
    img[..., 1] = g
    img[..., 2] = b
    return np.clip(img + 0.5, 0, 255).astype(np.uint8), on


def save(work, name, img):
    png = os.path.join(work, 'out', name + '.png')
    os.makedirs(os.path.dirname(png), exist_ok=True)
    # по каналам: обычное уменьшение RGBA умножило бы цвет на нулевую альфу
    bands = [Image.fromarray(img[..., i]).resize((OUT_SIZE, OUT_SIZE), Image.BOX) for i in range(4)]
    Image.merge('RGBA', bands).save(png)
    paa = os.path.join(DATA, name + '.paa')
    subprocess.run([I2P, png, paa], check=True, stdout=subprocess.DEVNULL)
    # ImageToPAA меняет обработку по суффиксу — проверить, что каналы дошли как есть
    back = os.path.join(work, 'out', name + '_back.png')
    subprocess.run([I2P, paa, back], check=True, stdout=subprocess.DEVNULL)
    a = np.array(Image.open(png), np.int16)
    z = np.array(Image.open(back).convert('RGBA'), np.int16)
    err = [float(np.abs(a[..., i] - z[..., i]).mean()) for i in range(4)]
    print('  %s: расхождение после PAA по каналам %s' % (name, ['%.1f' % e for e in err]))
    if max(err) > 4:
        raise RuntimeError(name + ': ImageToPAA исказил каналы')


def material_maps():
    """Материал -> тепловая карта, по образцу rhs Su-25: цел и повреждён — своя, уничтожен — ванильная,
    стёкла — ванильная стеклянная, кабина — без карты."""
    wreck, glass = r'a3\data_f\destruct_ti_ca.paa', r'a3\data_f\default_glass_ti_ca.paa'
    out = {}
    for stem, own in (('su34_01', 'body1'), ('su34_02', 'body2'), ('su34_01_grey', 'body1'),
                      ('su34_02_grey', 'body2'), ('su34_wheels', 'wheels')):
        for state in ('', '_damage'):
            out[stem + state] = 'ACH_Su34\\data\\%s_ti_ca.paa' % own
        out[stem + '_destruct'] = wreck
    for stem in ('su34_skla', 'su34_skla_in'):
        out[stem] = out[stem + '_damage'] = glass
    return out


def add_stage_ti():
    n = 0
    for stem, tex in material_maps().items():
        path = os.path.join(DATA, stem + '.rvmat')
        with open(path, encoding='latin-1', newline='') as f:
            text = f.read()
        text = re.sub(r'class StageTI\s*\{[^}]*\};\r?\n', '', text)
        nl = '\r\n' if '\r\n' in text else '\n'
        block = nl.join(('class StageTI', '{', '\ttexture="%s";' % tex, '};', ''))
        at = text.find('class ')
        if at < 0:
            raise RuntimeError(stem + '.rvmat: нет ни одного Stage')
        with open(path, 'w', encoding='latin-1', newline='') as f:
            f.write(text[:at] + block + text[at:])
        n += 1
    print('StageTI вписан в материалы:', n)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    work = os.path.abspath(sys.argv[1])
    os.makedirs(work, exist_ok=True)
    subprocess.run(['node', os.path.join(HERE, 'stage2_obj.js'), work], check=True, stdout=subprocess.DEVNULL)
    lods = load_lods(work)
    # рельеф берётся из серой окраски: в донорской проступали бы контуры камуфляжных пятен
    for tex, source in (('body1_co', 'body1_grey_co'), ('body2_co', 'body2_grey_co'), ('wheels_co', 'wheels_co')):
        png = os.path.join(work, 'png', source + '_src.png')
        os.makedirs(os.path.dirname(png), exist_ok=True)
        subprocess.run([I2P, os.path.join(DATA, source + '.paa'), png], check=True, stdout=subprocess.DEVNULL)
        co = np.array(Image.open(png).convert('RGB').resize((SIZE, SIZE), Image.BICUBIC), np.float64)
        name = tex.replace('_co', '_ti_ca')
        img, on = thermal(lods, tex, co)
        g, b = img[..., 1][on], img[..., 2][on]
        print('%s: G медиана %d, 90 %% %d, 99 %% %d; B>0 %.1f %% занятых текселей'
              % (name, np.median(g), np.percentile(g, 90), np.percentile(g, 99), (b > 0).mean() * 100))
        save(work, name, img)
    add_stage_ti()


if __name__ == '__main__':
    main()
